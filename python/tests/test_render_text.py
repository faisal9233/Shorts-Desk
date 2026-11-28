from shorts_worker.render import stamp, wrap_lines, write_srt
from pathlib import Path


def test_wrap_limits_lines():
    text = " ".join(["alpha"] * 40)
    lines = wrap_lines(text, 12, 3).splitlines()
    assert len(lines) == 3
    assert lines[-1].endswith("…")


def test_srt_ends_on_duration(tmp_path: Path):
    target = tmp_path / "captions.srt"
    write_srt(
        [{"narration": "one two"}, {"narration": "three"}],
        10,
        target,
    )
    text = target.read_text(encoding="utf-8")
    assert "00:00:00,000" in text
    assert "00:00:10,000" in text
    assert stamp(10) == "00:00:10,000"
