from shorts_worker.render import stamp, wrap_lines, write_plate, write_srt
from pathlib import Path


def test_wrap_limits_lines():
    text = " ".join(["alpha"] * 40)
    lines = wrap_lines(text, 12, 3).splitlines()
    assert len(lines) == 3
    assert lines[-1].endswith("…")


def test_plate_is_a_generated_portrait(tmp_path: Path):
    target = tmp_path / "plate.ppm"
    write_plate(target, "kettle", 0)
    data = target.read_bytes()
    assert data.startswith(b"P6\n1280 2160\n255\n")
    assert len(data) > 1280 * 2160 * 3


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
