"""Find eSpeak NG and choose one female English voice from the installed list."""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

ROW = re.compile(r"^\s*(\d+)\s+(\S+)\s+(?:(\d+)|--)\/([MF])\s+(\S+)\s+(\S+)")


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

    def as_dict(self) -> dict:
        return {
            "binary": self.binary,
            "id": self.voice_id,
            "name": self.name,
            "gender": self.gender,
            "language": self.language,
            "file": self.file,
        }


def find_espeak() -> str | None:
    found = shutil.which("espeak-ng")
    if found:
        return found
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
        match = ROW.match(line)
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


def _run(binary: str, args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run([binary, *args], capture_output=True, text=True)


def _voices(binary: str, kind: str) -> list[VoiceRow]:
    completed = _run(binary, [f"--voices={kind}"])
    if completed.returncode != 0:
        raise RuntimeError((completed.stderr or completed.stdout or "espeak-ng could not list voices.").strip())
    return parse_voice_table(completed.stdout)


def _speaks(binary: str, voice_id: str) -> bool:
    handle = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    handle.close()
    path = Path(handle.name)
    try:
        completed = _run(binary, ["-v", voice_id, "-s", "148", "-w", str(path), "A clear English sentence."])
        return completed.returncode == 0 and path.exists() and path.stat().st_size > 1000
    finally:
        path.unlink(missing_ok=True)


def select_female_english(binary: str | None = None) -> SelectedVoice:
    program = binary or find_espeak()
    if not program:
        raise RuntimeError(
            "eSpeak NG was not found on PATH or in C:\\Program Files\\eSpeak NG. "
            "Rendering stopped. A male voice was not used."
        )
    english = _voices(program, "en")
    variants = _voices(program, "variant")
    native = [
        row
        for row in english
        if row.gender == "F" and row.language.startswith("en") and row.file.startswith("gmw/")
    ]
    native.sort(key=lambda row: (0 if row.language == "en-us" else 1, row.priority, row.name))
    for row in native:
        if _speaks(program, row.language):
            return SelectedVoice(program, row.language, row.name, "F", row.language, row.file)
    bases = [row for row in english if row.language in {"en-us", "en-gb", "en"} and row.file.startswith("gmw/")]
    bases.sort(key=lambda row: (0 if row.language == "en-us" else 1 if row.language == "en-gb" else 2, row.priority))
    base = bases[0] if bases else None
    females = [
        row
        for row in variants
        if row.gender == "F" and row.language == "variant" and row.name.lower().startswith("female") and (row.age is None or row.age < 60)
    ]
    females.sort(key=lambda row: row.name.lower())
    if base:
        for row in females:
            voice_id = f"{base.language}+{row.name}"
            if _speaks(program, voice_id):
                return SelectedVoice(program, voice_id, row.name, "F", base.language, row.file)
    tried = ", ".join(row.name for row in females) or "none"
    raise RuntimeError(
        f"eSpeak NG is at {program}, but no female English voice from its voice list could speak. "
        f"Female variants checked: {tried}. Rendering stopped. A male voice was not used."
    )


def describe_voice() -> dict:
    selected = select_female_english()
    return {
        "ok": True,
        "binary": selected.binary,
        "voice": selected.voice_id,
        "name": selected.name,
        "gender": selected.gender,
        "language": selected.language,
        "file": selected.file,
        "detail": (
            f"Female English voice {selected.name} ({selected.voice_id}) from espeak-ng --voices. "
            f"Binary: {selected.binary}"
        ),
    }


def main() -> int:
    try:
        print(json.dumps(describe_voice()))
        return 0
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc), "gender": None, "voice": None}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
