"""Assemble one 3D shadow Short from a Blender 5.3 render.

The flat renderer is never called. The only movie written is
data/samples/shadow-3d/why-shadows-grow.mp4.
"""

import argparse
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
from dataclasses import dataclass
from pathlib import Path


def trace(message: str) -> None:
    """Append one line beside this file. This does not use stdout."""
    path = Path(__file__).resolve().with_name("shadow-sample-run.log")
    line = message.replace("\n", " ") + "\n"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
    try:
        os.write(fd, line.encode("utf-8", "replace"))
        os.fsync(fd)
    finally:
        os.close(fd)


trace(
    "MODULE_START file="
    + str(Path(__file__).resolve())
    + " cwd="
    + os.getcwd()
    + " argv="
    + repr(sys.argv)
    + " path0="
    + repr(sys.path[0] if sys.path else "")
)

try:
    sys.stdout.reconfigure(line_buffering=True)
    sys.stderr.reconfigure(line_buffering=True)
except (AttributeError, OSError):
    pass
trace("AFTER_RECONFIGURE")


SENTENCES = (
    "When the light is high above the post, the shadow on the ground stays short.",
    "The light then moves down toward the horizon.",
    "The post blocks a longer stretch of that light, so the shadow reaches farther.",
    "A lower light makes a longer shadow.",
)
WINDOW = 6.0
BLENDER_PATH = Path(r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
VOICE_LIST_TIMEOUT = 30
VOICE_PROBE_TIMEOUT = 20
SPEAK_TIMEOUT = 30
BLENDER_VERSION_TIMEOUT = 90
BLENDER_RENDER_TIMEOUT = 20 * 60
FFMPEG_TIMEOUT = 180
PROBE_TIMEOUT = 30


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


def note(message: str) -> None:
    print(message, flush=True)


def _tail(text: str | None) -> str:
    return (text or "").strip()[-1800:]


def run(args: list[str], stage: str, timeout: float) -> subprocess.CompletedProcess[str]:
    note(f"{stage}: starting")
    try:
        completed = subprocess.run(
            args,
            capture_output=True,
            text=True,
            timeout=timeout,
            stdin=subprocess.DEVNULL,
            errors="replace",
        )
    except subprocess.TimeoutExpired as exc:
        detail = _tail(exc.stderr if isinstance(exc.stderr, str) else None) or _tail(exc.stdout if isinstance(exc.stdout, str) else None)
        if detail:
            note(detail)
        raise SystemExit(f"{stage} timed out after {int(timeout)} seconds.") from exc
    if completed.returncode != 0:
        detail = _tail(completed.stderr) or _tail(completed.stdout) or "command failed"
        note(detail)
        raise SystemExit(f"{stage} failed.")
    note(f"{stage}: finished")
    return completed


def run_visible(args: list[str], stage: str, timeout: float, log_path: Path) -> str:
    note(f"{stage}: starting (stops after {int(timeout)} seconds)")
    process = subprocess.Popen(
        args,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        stdin=subprocess.DEVNULL,
        text=True,
        errors="replace",
        bufsize=1,
    )
    lines: list[str] = []

    def reader() -> None:
        if process.stdout is None:
            return
        for line in process.stdout:
            lines.append(line)
            print(line, end="", flush=True)

    thread = threading.Thread(target=reader, daemon=True)
    thread.start()
    timed_out = False
    try:
        code = process.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        process.kill()
        try:
            process.wait(timeout=20)
        except subprocess.TimeoutExpired:
            pass
        code = process.returncode if process.returncode is not None else 1
    thread.join(timeout=5)
    output = "".join(lines)
    log_path.write_text(output, encoding="utf-8")
    note(f"{stage}: output saved to {log_path}")
    if timed_out:
        raise SystemExit(f"{stage} timed out after {int(timeout)} seconds. Output is above and in {log_path}.")
    if code != 0:
        raise SystemExit(f"{stage} failed with exit code {code}. Output is above and in {log_path}.")
    note(f"{stage}: finished")
    return output


def blender_executable() -> Path:
    raw = os.environ.get("BLENDER_EXE") or str(BLENDER_PATH)
    path = Path(raw)
    note(f"Blender check: looking for {path}")
    if not path.is_file():
        raise SystemExit(f"Blender 5.3 was not found at {path}. No video was made.")
    completed = run([str(path), "--version"], "Blender check", BLENDER_VERSION_TIMEOUT)
    report = f"{completed.stdout}\n{completed.stderr}"
    if "Blender 5.3" not in report:
        note(report.strip())
        raise SystemExit("The Blender program is not version 5.3. No video was made.")
    note(next((line.strip() for line in report.splitlines() if "Blender 5.3" in line), "Blender 5.3"))
    return path


def render_scene(blender: Path, silent: Path) -> None:
    script = Path(__file__).with_name("blender_shadow.py")
    log_path = silent.with_name("blender.log")
    output = run_visible(
        [str(blender), "--background", "--python", str(script), "--", "--out", str(silent)],
        "Blender render",
        BLENDER_RENDER_TIMEOUT,
        log_path,
    )
    marker = "SHADOW_SAMPLE_JSON:"
    payload = next((line[len(marker) :] for line in output.splitlines() if line.startswith(marker)), "")
    if not payload or not silent.is_file():
        raise SystemExit(f"Blender did not render the 3D scene. The flat renderer was not used. See {log_path}.")
    parsed = json.loads(payload)
    if not parsed.get("ok"):
        raise SystemExit("Blender did not confirm the 3D scene. The flat renderer was not used.")
    note(f"Blender render: wrote {silent}")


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
    completed = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)], f"Measure {path.name}", PROBE_TIMEOUT)
    return float(json.loads(completed.stdout)["format"]["duration"])


def fit_sentence(source: Path, destination: Path) -> None:
    duration = probe_duration(source)
    stage = f"Fit {source.name}"
    if duration > WINDOW + 0.05:
        tempo = min(duration / WINDOW, 1.8)
        run(["ffmpeg", "-y", "-i", str(source), "-ar", "22050", "-ac", "1", "-af", f"atempo={tempo:.4f},apad=whole_dur={WINDOW:.3f},atrim=0:{WINDOW:.3f}", str(destination)], stage, FFMPEG_TIMEOUT)
        return
    run(["ffmpeg", "-y", "-i", str(source), "-ar", "22050", "-ac", "1", "-af", f"apad=whole_dur={WINDOW:.3f},atrim=0:{WINDOW:.3f}", str(destination)], stage, FFMPEG_TIMEOUT)


# Same voice table and selection as python/shorts_worker/voice.py.
# render.py calls select_female_english(), then:
# espeak-ng -v <voice_id> -s 148 -w <wav> <text>
VOICE_ROW = re.compile(r"^\s*(\d+)\s+(\S+)\s+(?:(\d+)|--)\/([MF])\s+(\S+)\s+(\S+)")


@dataclass(frozen=True)
class VoiceRow:
    priority: int
    language: str
    age: int | None
    gender: str
    name: str
    file: str


@dataclass(frozen=True)
class SelectedVoice:
    binary: str
    voice_id: str
    name: str
    gender: str
    language: str
    file: str


def find_espeak() -> str | None:
    found = shutil.which("espeak-ng")
    if found:
        note(f"Voice: eSpeak NG at {found}")
        return found
    note("Voice: eSpeak NG is not on PATH. Checking the usual Windows locations.")
    candidates: list[Path] = []
    if os.name == "nt":
        for key in ("ProgramW6432", "ProgramFiles", "ProgramFiles(x86)"):
            root = os.environ.get(key)
            if root:
                candidates.append(Path(root) / "eSpeak NG" / "espeak-ng.exe")
        local = os.environ.get("LOCALAPPDATA")
        if local:
            packages = Path(local) / "Microsoft" / "WinGet" / "Packages"
            if packages.is_dir():
                for entry in packages.iterdir():
                    if entry.name.startswith("eSpeak-NG.eSpeak-NG"):
                        candidates.append(entry / "espeak-ng.exe")
                        candidates.append(entry / "eSpeak NG" / "espeak-ng.exe")
    else:
        candidates.extend([Path("/usr/bin/espeak-ng"), Path("/usr/local/bin/espeak-ng")])
    for path in candidates:
        if path.is_file():
            return str(path)
    return None


def parse_voice_table(text: str) -> list[VoiceRow]:
    rows: list[VoiceRow] = []
    for line in text.splitlines():
        match = VOICE_ROW.match(line)
        if not match:
            continue
        rows.append(
            VoiceRow(
                priority=int(match.group(1)),
                language=match.group(2),
                age=int(match.group(3)) if match.group(3) else None,
                gender=match.group(4),
                name=match.group(5),
                file=match.group(6),
            )
        )
    return rows


def is_gmw(path: str) -> bool:
    """Windows eSpeak prints gmw\\en-US. Linux prints gmw/en-US."""
    return path.replace("\\", "/").startswith("gmw/")


def _voices(binary: str, kind: str) -> list[VoiceRow]:
    completed = run([binary, f"--voices={kind}"], f"Voice list {kind}", VOICE_LIST_TIMEOUT)
    return parse_voice_table(completed.stdout)


def _speaks(binary: str, voice_id: str) -> bool:
    note(f"Voice test: {voice_id}")
    handle = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    handle.close()
    path = Path(handle.name)
    try:
        try:
            completed = subprocess.run(
                [binary, "-v", voice_id, "-s", "148", "-w", str(path), "A clear English sentence."],
                capture_output=True,
                text=True,
                timeout=VOICE_PROBE_TIMEOUT,
                stdin=subprocess.DEVNULL,
                errors="replace",
            )
        except subprocess.TimeoutExpired:
            note(f"Voice test: {voice_id} produced no speech within {VOICE_PROBE_TIMEOUT} seconds. A male voice was not used.")
            return False
        size = path.stat().st_size if path.exists() else 0
        if completed.returncode == 0 and size > 1000:
            return True
        detail = (completed.stderr or completed.stdout or "").strip().replace("\n", " ")[:240]
        note(f"Voice test: {voice_id} did not speak (exit {completed.returncode}, {size} bytes). {detail}".rstrip())
        return False
    finally:
        path.unlink(missing_ok=True)


def select_female_english() -> SelectedVoice:
    note("Voice: looking for eSpeak NG")
    program = find_espeak()
    if not program:
        raise SystemExit(
            "eSpeak NG was not found on PATH or in C:\\Program Files\\eSpeak NG. "
            "No video was made. A male voice was not used."
        )
    english = _voices(program, "en")
    variants = _voices(program, "variant")
    native = [
        row
        for row in english
        if row.gender == "F" and row.language.lower().startswith("en") and is_gmw(row.file)
    ]
    native.sort(key=lambda row: (0 if row.language.lower() == "en-us" else 1, row.priority, row.name))
    for row in native:
        if _speaks(program, row.language):
            return SelectedVoice(program, row.language, row.name, "F", row.language, row.file)
    bases = [row for row in english if row.language.lower() in {"en-us", "en-gb", "en"} and is_gmw(row.file)]
    bases.sort(key=lambda row: (0 if row.language.lower() == "en-us" else 1 if row.language.lower() == "en-gb" else 2, row.priority))
    base = bases[0] if bases else None
    females = [
        row
        for row in variants
        if row.gender == "F" and row.language == "variant" and row.name.lower().startswith("female") and (row.age is None or row.age < 60)
    ]
    females.sort(key=lambda row: row.name.lower())
    if base is None:
        seen = ", ".join(f"{row.language} {row.file}" for row in english[:8]) or "none"
        raise SystemExit(
            "No English gmw voice was found to carry a female variant. "
            f"English rows: {seen}. No video was made. A male voice was not used."
        )
    tried: list[str] = []
    for row in females:
        voice_id = f"{base.language}+{row.name}"
        tried.append(voice_id)
        if row.gender != "F":
            continue
        if _speaks(program, voice_id):
            return SelectedVoice(program, voice_id, row.name, "F", base.language, row.file)
    raise SystemExit(
        f"eSpeak NG is at {program}, but no female English voice from its voice list could speak. "
        f"Voice ids checked: {', '.join(tried) or 'none'}. No video was made. A male voice was not used."
    )


def female_voice() -> SelectedVoice:
    selected = select_female_english()
    if selected.gender != "F" or not selected.language.lower().startswith("en"):
        raise SystemExit("Narration requires a female English voice. No video was made. A male voice was not used.")
    return selected


def prove_voice(folder: Path, voice: SelectedVoice) -> None:
    wav = folder / "voice-check.wav"
    run(
        [voice.binary, "-v", voice.voice_id, "-s", "148", "-w", str(wav), SENTENCES[0]],
        "Voice proof",
        SPEAK_TIMEOUT,
    )
    if not wav_is_speech(wav):
        wav.unlink(missing_ok=True)
        raise SystemExit(f"The female English voice {voice.voice_id} did not produce speech. The check recording was removed. A male voice was not used.")
    note(json.dumps({"ok": True, "voiceOnly": True, "gender": voice.gender, "language": voice.language, "id": voice.voice_id, "name": voice.name, "file": voice.file, "wav": str(wav), "bytes": wav.stat().st_size}))


def narrate(folder: Path, voice: SelectedVoice) -> Path:
    pieces: list[Path] = []
    cues: list[str] = []
    note(f"Narration: female English voice {voice.voice_id}")
    for index, sentence in enumerate(SENTENCES):
        raw = folder / f"line-{index}.wav"
        fitted = folder / f"line-{index}-fit.wav"
        note(f"Narration: sentence {index + 1} of {len(SENTENCES)}")
        completed = run(
            [voice.binary, "-v", voice.voice_id, "-s", "148", "-w", str(raw), sentence],
            f"Narration sentence {index + 1}",
            SPEAK_TIMEOUT,
        )
        if completed.returncode != 0 or not wav_is_speech(raw):
            raise SystemExit(f"The female English voice {voice.voice_id} did not speak. No video was made. A male voice was not used.")
        fit_sentence(raw, fitted)
        pieces.append(fitted)
        start = index * WINDOW
        cues.append(f"{index + 1}\n{stamp(start)} --> {stamp(start + WINDOW)}\n{sentence}\n")
    listing = folder / "lines.txt"
    listing.write_text("".join(f"file '{path.as_posix()}'\n" for path in pieces), encoding="utf-8")
    narration = folder / "narration.wav"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", str(narration)], "Join narration", FFMPEG_TIMEOUT)
    if not wav_is_speech(narration):
        raise SystemExit("The joined narration is silent. No video was made.")
    (folder / "captions.srt").write_text("\n".join(cues), encoding="utf-8")
    (folder / "voice.json").write_text(
        json.dumps({"gender": voice.gender, "language": voice.language, "id": voice.voice_id, "name": voice.name, "file": voice.file}),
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
        listed = run([found, ":file"], "Find a font", PROBE_TIMEOUT).stdout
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
        ],
        "Assemble movie",
        FFMPEG_TIMEOUT,
    )


def accept(path: Path) -> None:
    probe = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)], "Check movie", PROBE_TIMEOUT).stdout)
    video = next(stream for stream in probe["streams"] if stream.get("codec_type") == "video")
    audio = next((stream for stream in probe["streams"] if stream.get("codec_type") == "audio"), None)
    duration = float(probe["format"]["duration"])
    width = int(video["width"])
    height = int(video["height"])
    if audio is None or width != 1080 or height != 1920 or not 20 <= duration <= 30:
        path.unlink(missing_ok=True)
        raise SystemExit("The finished file is not a 20 to 30 second 1080x1920 movie with audio. It was removed.")
    volume = run(["ffmpeg", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"], "Measure loudness", FFMPEG_TIMEOUT)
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


def probe_female2() -> int:
    """Speak one sentence with the installed Windows eSpeak and en-us+female2.

    This does not list other voices, does not choose a male voice, and does not start Blender.
    """
    print("Probe: starting", flush=True)
    exe = Path(r"C:\Program Files\eSpeak NG\espeak-ng.EXE")
    voice_id = "en-us+female2"
    sentence = "A short shadow."
    print(f"Probe: executable {exe}", flush=True)
    print(f"Probe: executable_exists {exe.is_file()}", flush=True)
    if not exe.is_file():
        print("Probe: stopped because that executable is missing. No other voice was tried. Blender was not started.", flush=True)
        return 1
    wav = repo_root() / "data" / "samples" / "shadow-3d" / "female2-probe.wav"
    print(f"Probe: wav {wav}", flush=True)
    wav.parent.mkdir(parents=True, exist_ok=True)
    wav.unlink(missing_ok=True)
    command = [str(exe), "-v", voice_id, "-s", "148", "-w", str(wav), sentence]
    print("Probe: command " + subprocess.list2cmdline(command), flush=True)
    print("Probe: launching, limit 15 seconds", flush=True)
    process = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        stdin=subprocess.DEVNULL,
        text=True,
        errors="replace",
    )
    print(f"Probe: pid {process.pid}", flush=True)
    timed_out = False
    try:
        stdout, stderr = process.communicate(timeout=15)
    except subprocess.TimeoutExpired:
        timed_out = True
        print("Probe: timed out, stopping the process", flush=True)
        process.kill()
        stdout, stderr = process.communicate()
    code = process.returncode
    exists = wav.is_file()
    size = wav.stat().st_size if exists else 0
    print("--- stdout ---", flush=True)
    print(stdout if stdout else "(empty)", flush=True)
    print("--- stderr ---", flush=True)
    print(stderr if stderr else "(empty)", flush=True)
    print(f"Probe: exit_code {code}", flush=True)
    print(f"Probe: timed_out {timed_out}", flush=True)
    print(f"Probe: wav_exists {exists}", flush=True)
    print(f"Probe: wav_bytes {size}", flush=True)
    print(f"Probe: voice {voice_id}", flush=True)
    print("Probe: finished. Blender was not started. No male voice was used.", flush=True)
    if timed_out or not exists or size <= 0:
        return 1
    return 0


def accept_visual(path: Path) -> None:
    probe = json.loads(
        run(
            ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
            "Check visual movie",
            PROBE_TIMEOUT,
        ).stdout
    )
    video = next(stream for stream in probe["streams"] if stream.get("codec_type") == "video")
    width = int(video["width"])
    height = int(video["height"])
    duration = float(probe["format"]["duration"])
    if width != 1080 or height != 1920 or not 20 <= duration <= 30:
        path.unlink(missing_ok=True)
        raise SystemExit("The visual file is not a 20 to 30 second 1080x1920 movie. It was removed.")


def render_visual(requested: str | None) -> int:
    note("Visual: starting the 3D shadow animation. Voice and eSpeak are not used.")
    folder = sample_dir(requested)
    silent = folder / "silent.mp4"
    final = folder / "why-shadows-grow-visual.mp4"
    note(f"Visual: Blender will write {final}")
    render_scene(blender_executable(), silent)
    shutil.copyfile(silent, final)
    accept_visual(final)
    note(json.dumps({"ok": True, "visualOnly": True, "video": str(final), "audio": False, "voice": None}))
    return 0


def main() -> int:
    trace("BEFORE_PARSE")
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=None)
    parser.add_argument("--voice-only", action="store_true")
    parser.add_argument("--probe-female2", action="store_true")
    parser.add_argument("--visual-only", action="store_true")
    args = parser.parse_args()
    trace("AFTER_PARSE probe=" + str(args.probe_female2) + " visual=" + str(args.visual_only))
    if args.visual_only:
        return render_visual(args.out)
    if args.probe_female2:
        trace("BEFORE_PROBE")
        result = probe_female2()
        trace("AFTER_PROBE result=" + str(result))
        return result
    note("Sample: starting the 3D shadow short")
    folder = sample_dir(args.out)
    final = folder / "why-shadows-grow.mp4"
    silent = folder / "silent.mp4"
    note(f"Sample: output folder {folder}")
    voice = female_voice()
    note(f"Sample: voice confirmed {voice.voice_id} ({voice.gender}, {voice.language})")
    if args.voice_only:
        prove_voice(folder, voice)
        return 0
    render_scene(blender_executable(), silent)
    narration = narrate(folder, voice)
    note("Sample: assembling picture, captions, and narration")
    assemble(folder, silent, narration, final)
    note("Sample: checking the finished movie")
    accept(final)
    note(json.dumps({"ok": True, "video": str(final), "sentences": len(SENTENCES)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
