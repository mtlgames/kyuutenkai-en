"""The dump listing names every track of the one supported disc image."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_rom_sha1_lists_every_track():
    rows = [r for r in (ROOT / "rom.sha1").read_text(encoding="utf-8").splitlines() if r and not r.startswith("#")]
    assert len(rows) == 24
    for number, row in enumerate(rows, 1):
        assert re.fullmatch(rf"[0-9a-f]{{40}}  rom/Kyuutenkai \(Japan\) \(Track {number:02}\)\.bin", row), row
