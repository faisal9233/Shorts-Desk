import json
import shutil
import subprocess
from pathlib import Path

FONT_CANDIDATES = [
    Path("/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
    Path("/usr/share/fonts/truetype/macos/Inter-Regular.ttf"),
    Path("C:/Windows/Fonts/arial.ttf"),
    Path("C:/Windows/Fonts/segoeui.ttf"),
]


def find_font() -> Path:
    for path in FONT_CANDIDATES:
        if path.exists():
            return path
    raise FileNotFoundError("No TTF font was found for drawtext. Install Noto Sans or Arial and retry. No video was rendered.")


def wrap_lines(text: str, width: int, limit: int) -> str:
    words = text.replace("\n", " ").split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = word if not current else f"{current} {word}"
        if len(trial) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    clipped = lines[:limit]
    if len(lines) > limit and clipped:
        clipped[-1] = clipped[-1].rstrip(".") + "…"
    return "\n".join(clipped)


def stamp(seconds: float) -> str:
    millis = max(0, int(round(seconds * 1000)))
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def write_srt(scenes: list[dict], duration: float, path: Path) -> None:
    weights = [max(len(scene.get("narration") or ""), 1) for scene in scenes]
    total = sum(weights) or 1
    cursor = 0.0
    blocks: list[str] = []
    for index, scene in enumerate(scenes):
        end = duration if index == len(scenes) - 1 else cursor + duration * (weights[index] / total)
        text = (scene.get("narration") or scene.get("body") or "").strip()
        blocks.append(f"{index + 1}\n{stamp(cursor)} --> {stamp(end)}\n{text}\n")
        cursor = end
    path.write_text("\n".join(blocks), encoding="utf-8")


def ffmpeg_path(path: Path) -> str:
    return str(path).replace("\\", "/").replace(":", "\\:")


def run(args: list[str]) -> subprocess.CompletedProcess[str]:
    completed = subprocess.run(args, capture_output=True, text=True)
    if completed.returncode != 0:
        tail = (completed.stderr or completed.stdout or "ffmpeg failed")[-1800:]
        raise RuntimeError(tail)
    return completed


def probe_duration(path: Path) -> float:
    completed = run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)]
    )
    return float(json.loads(completed.stdout)["format"]["duration"])


def synthesize(text: str, wav: Path) -> None:
    if not shutil.which("espeak-ng"):
        raise RuntimeError("espeak-ng is not installed. Narration was not created and no video was rendered.")
    run(["espeak-ng", "-v", "en", "-s", "168", "-w", str(wav), text])


def fit_audio(wav: Path, outdir: Path) -> Path:
    duration = probe_duration(wav)
    fitted = outdir / "narration-fit.wav"
    if duration > 42:
        tempo = duration / 34
        filters: list[str] = []
        remaining = tempo
        while remaining > 2:
            filters.append("atempo=2.0")
            remaining /= 2
        filters.append(f"atempo={max(remaining, 0.5):.4f}")
        run(["ffmpeg", "-y", "-i", str(wav), "-af", ",".join(filters), str(fitted)])
        return fitted
    if duration < 15:
        run(["ffmpeg", "-y", "-i", str(wav), "-af", "apad=whole_dur=16", str(fitted)])
        return fitted
    return wav


def render_short(spec: dict, outdir: Path) -> dict:
    outdir.mkdir(parents=True, exist_ok=True)
    scenes = spec.get("scenes") or []
    if len(scenes) < 4:
        raise RuntimeError("A Short needs at least four scenes. Nothing was rendered.")
    narration = " ".join((scene.get("narration") or "").strip() for scene in scenes).strip()
    if len(narration) < 40:
        raise RuntimeError("Narration is too short to be a meaningful Short.")
    wav = outdir / "narration.wav"
    synthesize(narration, wav)
    fitted = fit_audio(wav, outdir)
    duration = probe_duration(fitted)
    captions = outdir / "captions.srt"
    write_srt(scenes, duration, captions)
    font = ffmpeg_path(find_font())
    filters: list[str] = []
    weights = [max(len(scene.get("narration") or ""), 1) for scene in scenes]
    total = sum(weights)
    cursor = 0.0
    colors = ["0x1c1915", "0x241f18", "0x1a2220", "0x221c18", "0x181c22"]
    for index, scene in enumerate(scenes):
        end = duration if index == len(scenes) - 1 else cursor + duration * (weights[index] / total)
        enable = f"between(t\\,{cursor:.3f}\\,{end:.3f})"
        filters.append(
            f"drawbox=x=0:y=0:w=iw:h=ih:color={colors[index % len(colors)]}:t=fill:enable='{enable}'"
        )
        kicker_file = outdir / f"kicker-{index}.txt"
        head_file = outdir / f"head-{index}.txt"
        body_file = outdir / f"body-{index}.txt"
        kicker_file.write_text((scene.get("kicker") or "")[:48], encoding="utf-8")
        head_file.write_text(wrap_lines(scene.get("heading") or "", 18, 3), encoding="utf-8")
        body_file.write_text(wrap_lines(scene.get("body") or "", 28, 8), encoding="utf-8")
        common = f"fontfile='{font}':enable='{enable}'"
        filters.append(
            f"drawtext={common}:textfile='{ffmpeg_path(kicker_file)}':fontsize=34:fontcolor=0xE2A13A:x=96:y=240"
        )
        filters.append(
            f"drawtext={common}:textfile='{ffmpeg_path(head_file)}':fontsize=64:fontcolor=0xF4EFE6:x=96:y=320:line_spacing=8"
        )
        filters.append(
            f"drawtext={common}:textfile='{ffmpeg_path(body_file)}':fontsize=40:fontcolor=0xE4DCCC:x=96:y=640:line_spacing=12"
        )
        cursor = end
    video = outdir / "video.mp4"
    run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"color=c=0x14120e:s=1080x1920:r=30:d={duration:.3f}",
            "-i",
            str(fitted),
            "-vf",
            ",".join(filters),
            "-af",
            "loudnorm=I=-18:TP=-2:LRA=11,alimiter=limit=0.71:level=disabled",
            "-c:v",
            "libx264",
            "-preset",
            "ultrafast",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            "-shortest",
            str(video),
        ]
    )
    thumb = outdir / "thumbnail.jpg"
    run(["ffmpeg", "-y", "-ss", "0.5", "-i", str(video), "-frames:v", "1", str(thumb)])
    return {
        "ok": True,
        "videoPath": str(video),
        "thumbnailPath": str(thumb),
        "captionsPath": str(captions),
        "probe": probe_video(video),
        "tools": ["ffmpeg", "ffprobe", "espeak-ng"],
        "assets": [
            {
                "kind": "generated",
                "license": "original-generated",
                "commercialUse": True,
                "source": "FFmpeg frames drawn on this computer. No stock clips and no music bed.",
            }
        ],
    }


def probe_video(path: Path) -> dict:
    completed = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration:stream=codec_type,width,height",
            "-of",
            "json",
            str(path),
        ],
        capture_output=True,
        text=True,
    )
    data = json.loads(completed.stdout or "{}")
    streams = data.get("streams") or []
    video = next((item for item in streams if item.get("codec_type") == "video"), {})
    duration = float((data.get("format") or {}).get("duration") or 0)
    volume = detect_volume(path)
    return {
        "exists": path.exists() and path.stat().st_size > 0,
        "playable": completed.returncode == 0 and duration > 0 and bool(video),
        "width": int(video.get("width") or 0),
        "height": int(video.get("height") or 0),
        "durationSec": duration,
        "hasAudio": any(item.get("codec_type") == "audio" for item in streams),
        "meanVolumeDb": volume["mean"],
        "maxVolumeDb": volume["max"],
        "captionCueCount": 0,
        "captionEndSec": 0,
    }


def detect_volume(path: Path) -> dict:
    completed = subprocess.run(
        ["ffmpeg", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    mean = maximum = None
    for line in completed.stderr.splitlines():
        if "mean_volume:" in line:
            mean = float(line.split("mean_volume:")[1].split("dB")[0].strip())
        if "max_volume:" in line:
            maximum = float(line.split("max_volume:")[1].split("dB")[0].strip())
    return {"mean": mean, "max": maximum}
