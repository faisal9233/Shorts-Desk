"""Assemble one 3D shadow Short from a Blender 5.3 render.

The flat renderer is never called. The only movie written is
data/samples/shadow-3d/why-shadows-grow.mp4.
"""

import argparse
import importlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path


SENTENCES = (
    "When the light is high above the post, the shadow on the ground stays short.",
    "The light then moves down toward the horizon.",
    "The post blocks a longer stretch of that light, so the shadow reaches farther.",
    "A lower light makes a longer shadow.",
)
WINDOW = 6.0
BLENDER_PATH = Path(r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def sample_dir(requested: str | None) -> Path:
    required = (repo_root() / "data" / "samples" / "shadow-3d").resolve()
    if requested:
        chosen = Path(requested)
        chosen = chosen.resolve() if chosen.is_absolute() else (Path.cwd() / chosen).resolve()
        if chosen != required:
            raise SystemExit(f"This sample can only be saved in {required}.")
    required.mkdir(parents=True, exist_ok=True)
    return required


def run(args: list[str]) -> subprocess.CompletedProcess[str]:
    completed = subprocess.run(args, capture_output=True, text=True)
    if completed.returncode != 0:
        tail = (completed.stderr or completed.stdout or "command failed")[-1800:]
        raise RuntimeError(tail)
    return completed


def blender_executable() -> Path:
    raw = os.environ.get("BLENDER_EXE") or str(BLENDER_PATH)
    path = Path(raw)
    if not path.is_file():
        raise SystemExit(f"Blender 5.3 was not found at {path}. No video was made.")
    completed = subprocess.run([str(path), "--version"], capture_output=True, text=True)
    report = f"{completed.stdout}\n{completed.stderr}"
    if completed.returncode != 0 or "Blender 5.3" not in report:
        raise SystemExit("The Blender program is not version 5.3. No video was made.")
    return path


def render_scene(blender: Path, silent: Path) -> None:
    script = Path(__file__).with_name("blender_shadow.py")
    completed = subprocess.run(
        [str(blender), "--background", "--python", str(script), "--", "--out", str(silent)],
        capture_output=True,
        text=True,
    )
    marker = "SHADOW_SAMPLE_JSON:"
    payload = next((line[len(marker) :] for line in completed.stdout.splitlines() if line.startswith(marker)), "")
    if completed.returncode != 0 or not payload or not silent.is_file():
        tail = (completed.stderr or completed.stdout or "Blender did not render.")[-1800:]
        raise SystemExit(f"Blender did not render the 3D scene. The flat renderer was not used. {tail}")
    parsed = json.loads(payload)
    if not parsed.get("ok"):
        raise SystemExit("Blender did not confirm the 3D scene. The flat renderer was not used.")


def wav_is_speech(path: Path) -> bool:
    data = path.read_bytes()
    marker = data.find(b"data")
    if data[:4] != b"RIFF" or marker < 0 or marker + 8 >= len(data):
        return False
    payload = data[marker + 8 :]
    count = len(payload) // 2
    if count < 1000:
        return False
    total = sum(abs(struct.unpack_from("<h", payload, index)[0]) for index in range(0, count * 2, 2))
    return total / count > 180


def stamp(seconds: float) -> str:
    millis = max(0, int(round(seconds * 1000)))
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def probe_duration(path: Path) -> float:
    completed = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)])
    return float(json.loads(completed.stdout)["format"]["duration"])


def fit_sentence(source: Path, destination: Path) -> None:
    duration = probe_duration(source)
    if duration > WINDOW + 0.05:
        tempo = min(duration / WINDOW, 1.8)
        run(["ffmpeg", "-y", "-i", str(source), "-ar", "22050", "-ac", "1", "-af", f"atempo={tempo:.4f},apad=whole_dur={WINDOW:.3f},atrim=0:{WINDOW:.3f}", str(destination)])
        return
    run(["ffmpeg", "-y", "-i", str(source), "-ar", "22050", "-ac", "1", "-af", f"apad=whole_dur={WINDOW:.3f},atrim=0:{WINDOW:.3f}", str(destination)])


def espeak_binary() -> str:
    found = shutil.which("espeak-ng")
    if found:
        return found
    if os.name == "nt":
        for key in ("ProgramW6432", "ProgramFiles", "ProgramFiles(x86)"):
            root = os.environ.get(key)
            if root:
                candidate = Path(root) / "eSpeak NG" / "espeak-ng.exe"
                if candidate.is_file():
                    return str(candidate)
        local = os.environ.get("LOCALAPPDATA")
        if local:
            packages = Path(local) / "Microsoft" / "WinGet" / "Packages"
            if packages.is_dir():
                for entry in packages.iterdir():
                    if not entry.name.startswith("eSpeak-NG.eSpeak-NG"):
                        continue
                    for candidate in (entry / "espeak-ng.exe", entry / "eSpeak NG" / "espeak-ng.exe"):
                        if candidate.is_file():
                            return str(candidate)
    raise SystemExit("eSpeak NG was not found. No video was made. A male voice was not used.")


def female_voice() -> dict:
    """Use voice.py when this laptop has it. Otherwise read FEMALE_VOICE from render.py.

    render.py is not imported, so the flat renderer never runs.
    """
    voice_py = Path(__file__).with_name("voice.py")
    if voice_py.is_file():
        selected = importlib.import_module("shorts_worker.voice").select_female_english()
        if selected.gender != "F" or not str(selected.language).startswith("en"):
            raise SystemExit("The voice selector did not return a female English voice. No video was made.")
        return {"binary": selected.binary, "id": selected.voice_id, "language": selected.language, "name": selected.name, "pitch": None}
    render_py = Path(__file__).with_name("render.py")
    if not render_py.is_file():
        raise SystemExit("No female English voice implementation was found. No video was made.")
    match = re.search(r'^FEMALE_VOICE\s*=\s*"([^"]+)"', render_py.read_text(encoding="utf-8"), re.M)
    if not match:
        raise SystemExit("render.py has no FEMALE_VOICE setting, and voice.py is absent. No video was made. A male voice was not used.")
    voice_id = match.group(1)
    if not voice_id.startswith("en") or "+f" not in voice_id:
        raise SystemExit(f"The renderer voice {voice_id} is not female English. No video was made.")
    binary = espeak_binary()
    variant = voice_id.split("+", 1)[1]
    listed = subprocess.run([binary, "--voices=variant"], capture_output=True, text=True)
    if listed.returncode != 0:
        raise SystemExit("eSpeak NG could not list voices. No video was made.")
    female = False
    for line in listed.stdout.splitlines():
        parts = line.split()
        if len(parts) >= 4 and parts[1] == "variant" and parts[3] == variant and parts[2].endswith("/F"):
            female = True
            break
    if not female:
        raise SystemExit(f"eSpeak NG did not list {voice_id} as a female voice. No video was made.")
    return {"binary": binary, "id": voice_id, "language": voice_id.split("+", 1)[0], "name": voice_id, "pitch": "38"}


def narrate(folder: Path, voice: dict) -> Path:
    pieces: list[Path] = []
    cues: list[str] = []
    for index, sentence in enumerate(SENTENCES):
        raw = folder / f"line-{index}.wav"
        fitted = folder / f"line-{index}-fit.wav"
        command = [voice["binary"], "-v", voice["id"], "-s", "148"]
        if voice["pitch"]:
            command.extend(["-p", voice["pitch"]])
        command.extend(["-w", str(raw), sentence])
        completed = subprocess.run(command, capture_output=True, text=True)
        if completed.returncode != 0 or not wav_is_speech(raw):
            raise SystemExit(f"The female English voice {voice['id']} did not speak. No video was made.")
        fit_sentence(raw, fitted)
        pieces.append(fitted)
        start = index * WINDOW
        cues.append(f"{index + 1}\n{stamp(start)} --> {stamp(start + WINDOW)}\n{sentence}\n")
    listing = folder / "lines.txt"
    listing.write_text("".join(f"file '{path.as_posix()}'\n" for path in pieces), encoding="utf-8")
    narration = folder / "narration.wav"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", str(narration)])
    if not wav_is_speech(narration):
        raise SystemExit("The joined narration is silent. No video was made.")
    (folder / "captions.srt").write_text("\n".join(cues), encoding="utf-8")
    (folder / "voice.json").write_text(
        json.dumps({"gender": "F", "language": voice["language"], "id": voice["id"], "name": voice["name"]}),
        encoding="utf-8",
    )
    return narration


def filter_path(path: Path) -> str:
    return path.resolve().as_posix().replace("\\", "/").replace(":", "\\:")


def font_file() -> Path:
    for candidate in (Path(r"C:\Windows\Fonts\arial.ttf"), Path(r"C:\Windows\Fonts\segoeui.ttf")):
        if candidate.is_file():
            return candidate
    found = shutil.which("fc-list")
    if found:
        listed = subprocess.run([found, ":file"], capture_output=True, text=True).stdout
        for line in listed.splitlines():
            candidate = Path(line.split(":", 1)[0].strip())
            if candidate.suffix.lower() == ".ttf" and candidate.is_file():
                return candidate
    raise SystemExit("No font was found for the Everyday Why mark. No video was made.")


def assemble(folder: Path, silent: Path, narration: Path, destination: Path) -> None:
    captions = folder / "captions.srt"
    font = font_file()
    video_filter = (
        f"subtitles='{filter_path(captions)}':force_style='FontName=Arial,FontSize=16,PrimaryColour=&H00FFFFFF,"
        "OutlineColour=&H00000000,BorderStyle=1,Outline=2,Alignment=2,MarginV=150',"
        f"drawtext=fontfile='{filter_path(font)}':text='EVERYDAY WHY':fontsize=34:fontcolor=white:"
        "borderw=3:bordercolor=black@0.65:x=(w-text_w)/2:y=h-88"
    )
    run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(silent),
            "-i",
            str(narration),
            "-vf",
            video_filter,
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-t",
            "24",
            str(destination),
        ]
    )


def accept(path: Path) -> None:
    probe = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)]).stdout)
    video = next(stream for stream in probe["streams"] if stream.get("codec_type") == "video")
    audio = next((stream for stream in probe["streams"] if stream.get("codec_type") == "audio"), None)
    duration = float(probe["format"]["duration"])
    width = int(video["width"])
    height = int(video["height"])
    if audio is None or width != 1080 or height != 1920 or not 20 <= duration <= 30:
        path.unlink(missing_ok=True)
        raise SystemExit("The finished file is not a 20 to 30 second 1080x1920 movie with audio. It was removed.")
    volume = subprocess.run(["ffmpeg", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
    if volume.returncode != 0:
        path.unlink(missing_ok=True)
        raise SystemExit("The finished audio could not be measured. The file was removed.")
    mean = next((line for line in volume.stderr.splitlines() if "mean_volume:" in line), "")
    if "mean_volume:" not in mean:
        path.unlink(missing_ok=True)
        raise SystemExit("The finished audio could not be measured. The file was removed.")
    level = float(mean.split("mean_volume:")[1].split("dB")[0].strip())
    if level < -45:
        path.unlink(missing_ok=True)
        raise SystemExit("The finished narration is too quiet. The file was removed.")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=None)
    args = parser.parse_args()
    folder = sample_dir(args.out)
    final = folder / "why-shadows-grow.mp4"
    silent = folder / "silent.mp4"
    voice = female_voice()
    render_scene(blender_executable(), silent)
    narration = narrate(folder, voice)
    assemble(folder, silent, narration, final)
    accept(final)
    print(json.dumps({"ok": True, "video": str(final), "sentences": len(SENTENCES)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
