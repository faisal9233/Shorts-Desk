"""Helpers for the Windows preflight (preflight-kids-windows.ps1). Nothing here renders a full episode.

  python -m shorts_worker.kids.preflight sample <folder>
      Writes timeline.json for the bundled pilot story, timed from the script
      (about 12.4 Hindi characters a second) so a few frames can be test-rendered
      without narration.
  python -m shorts_worker.kids.preflight estimate <folder> <frames-dir> <seconds>
      Reads the test frames and the time they took, and prints the estimated time
      and disk space for a full final-quality episode.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

_PACKAGE_ROOT = Path(__file__).resolve().parents[2]
if str(_PACKAGE_ROOT) not in sys.path:
    sys.path.insert(0, str(_PACKAGE_ROOT))

from shorts_worker.kids.timeline import build_timeline  # noqa: E402
from shorts_worker.kids.visemes import devanagari_phonemes, schedule  # noqa: E402

FIXTURE = _PACKAGE_ROOT / "tests" / "fixtures" / "pilot-episode.json"
CHARS_PER_SECOND = 12.4
# A close-up in daylight, an evening close-up and a night close-up of the pilot.
SAMPLE_FRAMES = (1725, 6693, 9082)


def sample_timeline(folder: Path) -> dict:
    episode = json.loads(FIXTURE.read_text(encoding="utf-8"))
    lines = [line for scene in episode["story"]["scenes"] for line in scene["lines"]]
    durations = [max(1.2, len(line["text"]) / CHARS_PER_SECOND) for line in lines]
    timeline = build_timeline(episode, durations)
    visemes: dict = {}
    for scene in timeline["scenes"]:
        for line in scene["lines"]:
            if line["speaker"] != "narrator":
                visemes.setdefault(line["speaker"], []).extend(schedule(devanagari_phonemes(line["text"]), line["start"], line["end"] - line["start"], int(timeline["fps"])))
    timeline["visemes"] = visemes
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False), encoding="utf-8")
    return {"frames": timeline["frames"], "seconds": timeline["seconds"], "sampleFrames": [frame for frame in SAMPLE_FRAMES if frame <= timeline["frames"]]}


def estimate(folder: Path, frames_dir: Path, seconds: float) -> dict:
    timeline = json.loads((folder / "timeline.json").read_text(encoding="utf-8"))
    pngs = sorted(frames_dir.rglob("frame_*.png"))
    if not pngs:
        return {"ok": False, "detail": "No test frame was written."}
    per_frame = seconds / len(pngs)
    average_bytes = sum(path.stat().st_size for path in pngs) / len(pngs)
    total = int(timeline["frames"])
    hours = per_frame * total / 3600
    return {
        "ok": True,
        "testFrames": len(pngs),
        "secondsPerFrame": round(per_frame, 2),
        "episodeFrames": total,
        # Building the 3D set again for each chunk of 240 frames adds a little.
        "estimatedHours": round(hours * 1.05, 2),
        "framesGb": round(average_bytes * total / 1e9, 1),
        "detail": f"{len(pngs)} final-quality frames took {seconds:.0f} s ({per_frame:.1f} s a frame). A {total}-frame episode needs about {hours * 1.05:.1f} h and {average_bytes * total / 1e9:.1f} GB of frames.",
    }


def main(argv: list[str]) -> int:
    if len(argv) >= 2 and argv[0] == "sample":
        print(json.dumps(sample_timeline(Path(argv[1]))))
        return 0
    if len(argv) >= 4 and argv[0] == "estimate":
        print(json.dumps(estimate(Path(argv[1]), Path(argv[2]), float(argv[3]))))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
