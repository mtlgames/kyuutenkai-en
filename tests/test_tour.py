"""The QA tour's table and the finder that proves each English line on screen (tools/tour.py, tools/shown.py)."""
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import gfx  # noqa: E402
import shown  # noqa: E402
import tour  # noqa: E402


def line(name):
    """(entry, its cell drawn on an empty sheet)."""
    e = gfx.by_id()[name]
    sheet = Image.new("L", (256, 256))
    gfx.draw(sheet, e)
    return e, sheet


def frame(sheet, e, cut=0):
    """A 320x240 screen of one colour with the cell at (100, 90), cut columns missing at its right edge."""
    x, y, w, h = e["rect"]
    out = np.full((240, 320), 0x123456)
    cell = np.array(sheet.crop((x, y, x + w - cut, y + h))).astype(int)
    out[90:90 + h, 100:100 + w - cut][cell != 0] = cell[cell != 0] * 0x111111
    return out


def write(path, screen):
    rgb = np.stack([screen >> 16 & 255, screen >> 8 & 255, screen & 255], axis=-1).astype(np.uint8)
    Image.fromarray(rgb).save(path)


def test_frame_lists():
    assert tour.frames("") == []
    assert tour.frames("20,90") == [20, 90]
    assert tour.frames("5,10-30/10") == [5, 10, 20, 30]


def test_every_scene_is_toured_and_every_sheet_searched():
    toured = {row["scene"] for row in tour.rows().values()}
    assert {row[0] for row in tour.table(tour.DEBUG / "scenes.tsv")} <= toured
    assert {e["asset"] for e in gfx.entries()} == set(shown.WHERE)


def test_a_line_is_found_where_it_is():
    e, sheet = line("MEM_NONE")
    x, y = shown.find(frame(sheet, e), shown.pattern(e, sheet))
    assert 100 <= x <= 102 and 90 <= y < 98


@pytest.mark.parametrize("name", ["MEM_NONE", "BTN_FINISH", "TTL_NEW"])
def test_a_cut_letter_is_not_found(name):
    """MEM_NONE: the sprite was 32 px wide for a 34 px word until the tour missed it."""
    e, sheet = line(name)
    x, _, w, _ = e["rect"]
    right = sheet.getbbox()[2] - 1  # without the outline
    assert shown.find(frame(sheet, e, x + w - right + 1), shown.pattern(e, sheet)) is None


def test_stray_ink_beside_a_letter_is_not_found():
    e, sheet = line("MEM_NONE")
    found = shown.pattern(e, sheet)
    screen = frame(sheet, e)
    x, y = shown.find(screen, found)
    dy, dx = found[1][0]
    screen[y + dy, x + dx] = e["ink"] * 0x111111
    assert shown.find(screen, found) is None


def test_a_word_inside_a_longer_line_does_not_count(tmp_path):
    whole, sheet = line("TTL_WAIT")
    part, other = line("TTL_START")
    patterns = {"TTL_WAIT": shown.pattern(whole, sheet), "TTL_START": shown.pattern(part, other)}
    screen = np.full((240, 320), 0x123456)
    x, y, w, h = whole["rect"]
    cell = np.array(sheet.crop((x, y, x + w, y + h))).astype(int)
    screen[90:90 + h, 40:40 + w][cell != 0] = cell[cell != 0] * 0x111111
    write(tmp_path / "a.png", screen)
    assert shown.find(screen, patterns["TTL_START"])  # "Start" is there, as part of "Starting game."
    assert set(shown.in_frame(tmp_path / "a.png", patterns)) == {"TTL_WAIT"}
