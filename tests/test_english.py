"""The English draws inside its cells, covers every surveyed Japanese field and only moves the sprites it should."""
from collections import Counter
from pathlib import Path
import shutil
import struct
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build
import extract
import gfx
import insert
import marker
import sprites

BALLS = {"ytball.psp", "mdball.psp"}
# Art inside a surveyed field that isn't Japanese: slot digits 1-3, the edge of the "Rules" tab and of the
# "Unavailable" plate, and "(C)1995 TechnoSoft".
KEPT = {
    "memory.psp": [(240, 120, 16, 48)],
    "chrsel.psp": [(166, 56, 86, 16)],
    "start_01.tim": [(400, 57, 206, 32)],
    **{name: [(88, 52, 48, 3)] for name in ("boss_1.psp", "boss_2.psp", "boss_3.psp", "boss_4.psp", "lastbs.psp")},
}
FIELDS = {name: [f for _, f, _ in marker.labels() if f.asset == name] for name in extract.GRAPHICS}


@pytest.fixture(scope="module")
def tree(tmp_path_factory):
    folder = tmp_path_factory.mktemp("original")
    build.extract(folder)
    return folder / "tree"


@pytest.fixture(scope="module")
def sheets(tree):
    return {item.name: item for _, item in extract.entries(tree)}


@pytest.fixture(scope="module")
def pairs(sheets):
    """{name: (original image, English image)}. Drawing raises when a line leaves its cell."""
    plates = insert.pixels(sheets["rnkwin.psp"])
    out = {}
    for name in {e["asset"] for e in gfx.entries()} | BALLS:
        before = insert.pixels(sheets[name])
        after = before.copy()
        gfx.render(name, after, plates)
        out[name] = before, after
    return out


def test_every_survey_row_is_translated_or_the_logo():
    assert {e["asset"] for e in gfx.entries()} | {"mdball.psp"} == set(extract.GRAPHICS) - marker.LOGOS
    assert all(e["jp"] and e["en"] for e in gfx.entries())
    assert max(Counter(e["id"] for e in gfx.entries()).values()) == 1


def test_cells_do_not_overlap():
    for name in {e["asset"] for e in gfx.entries()}:
        cells = [(e["id"], *e["rect"]) for e in gfx.entries() if e["asset"] == name]
        for i, (a, ax, ay, aw, ah) in enumerate(cells):
            for b, bx, by, bw, bh in cells[i + 1:]:
                assert ax + aw <= bx or bx + bw <= ax or ay + ah <= by or by + bh <= ay, (a, b)


@pytest.mark.parametrize("name", sorted(set(extract.GRAPHICS) - marker.LOGOS - BALLS))
def test_no_japanese_left(pairs, name):
    """In each surveyed Japanese field, every pixel of its ink was cleared or lies in a cell the English repainted."""
    before, after = pairs[name]
    painted = [tuple(e["rect"]) for e in gfx.entries() if e["asset"] == name]
    painted += gfx.CLEAR.get(name, []) + KEPT.get(name, [])
    for f in FIELDS[name]:
        x, y, w, h = f.rect
        crop = before.crop((x, y, x + w, y + h))
        paper = Counter(crop.get_flattened_data()).most_common(1)[0][0]
        kept = [(px, py) for py in range(y, y + h) for px in range(x, x + w)
                if before.getpixel((px, py)) != paper and before.getpixel((px, py)) == after.getpixel((px, py))
                and not any(a <= px < a + c and b <= py < b + d for a, b, c, d in painted)]
        assert not kept, (f.rect, len(kept), kept[:5])


def test_names_on_ball_sheets(pairs):
    for name in BALLS:
        before, after = pairs[name]
        assert before.tobytes() != after.tobytes()


def test_only_listed_constants_change(tree, tmp_path):
    (tmp_path / "Q10").mkdir()
    for name in ("OPEN.EXE", "Q10.EXE"):
        shutil.copy(tree / "Q10" / name, tmp_path / "Q10" / name)
    count = sprites.patch_code(tmp_path)
    for name, twin in (("OPEN.EXE", 0), ("Q10.EXE", 1)):
        old, new = (p.read_bytes() for p in (tree / "Q10" / name, tmp_path / "Q10" / name))
        want = {site + distance * twin - sprites.LOAD for site, distance, was, now in sprites.code_patches() if was != now}
        assert len(old) == len(new)
        assert {i & ~3 for i in range(len(old)) if old[i] != new[i]} == want
        # The high halfword holds the opcode and register.
        assert all(old[i + 2:i + 4] == new[i + 2:i + 4] for i in want)
    assert count == len(sprites.code_patches())


def test_only_listed_records_change(tree):
    tables = [item for _, item in extract.entries(tree) if item.name.endswith(".tdb")]
    assert len(tables) == 6
    for item in tables:
        new = sprites.patch_records(item.data)
        first, = struct.unpack_from("<I", new, 4)
        changed = {(i - first) // 32 for i in range(len(new)) if new[i] != item.data[i]}
        assert changed <= set(sprites.record_patches())


def test_card_sprites_stay_on_the_sheet():
    for e in gfx.entries():
        if e["asset"] in {"memory.psp", "rnkfnt.psp", "chrsel.psp", "menu.psp", "rnkwin.psp"}:
            x, y, w, h = e["rect"]
            assert x + w <= 256 and y + h <= 256, e["id"]
