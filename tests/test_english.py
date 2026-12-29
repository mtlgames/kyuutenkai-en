"""The English draws inside its cells, covers every surveyed Japanese field and only moves the sprites it should."""
from collections import Counter
from pathlib import Path
import shutil
import struct
import sys

import pytest
from PIL import Image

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
# What gfx.render repaints besides the cells and gfx.CLEAR: the re-ordered name, the rule cards' overhang, the balls.
REPAINTED = {
    "rnkwin.psp": [(196, 19, 60, 13)],
    "ytball.psp": [(0, 115, 64, 13)],
    "mdball.psp": [(34, 64, 62, 17)],
    **{name: [(88, 53, 48, 2), (8, 72, 208, 40)]
       for name in ("boss_1.psp", "boss_2.psp", "boss_3.psp", "boss_4.psp", "lastbs.psp")},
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


def test_no_write_outside_the_listed_rectangles(tree, sheets):
    """Every distinct copy of every redrawn sheet (rnkfnt.psp has two heights)."""
    names = {e["asset"] for e in gfx.entries()} | BALLS
    variants = {(item.name, item.data): item for _, item in extract.entries(tree) if item.name in names}
    assert len(variants) > len(names)
    plates = insert.pixels(sheets["rnkwin.psp"])
    for item in variants.values():
        name = item.name
        before = insert.pixels(item)
        after = before.copy()
        gfx.render(name, after, plates)
        allowed = [e["rect"] for e in gfx.entries() if e["asset"] == name]
        allowed += gfx.CLEAR.get(name, []) + REPAINTED.get(name, [])
        if name in BALLS:  # 128 px wide: the rectangles are in sheet pixels
            before, after = (Image.frombytes("L", (128, 128), i.tobytes()) for i in (before, after))
        ignored = Image.new("1", before.size)
        for x, y, w, h in allowed:
            ignored.paste(1, (x, y, x + w, y + h))
        outside = [(px, py) for py in range(before.height) for px in range(before.width)
                   if before.getpixel((px, py)) != after.getpixel((px, py)) and not ignored.getpixel((px, py))]
        assert not outside, (name, before.size, len(outside), outside[:5])


def ink(image, box):
    """The letters of a disc nameplate: everything but the transparent index and the outline."""
    return image.crop(box).point(lambda v: 255 * (v not in (0, 2)), "1")


def yuki_tonae(sheet, x, y):
    """The disc's two words at (x, y), without the macron over the u."""
    yuki, tonae = sheet.crop((x, y, x + 24, y + 13)), sheet.crop((x + 24, y, x + 56, y + 13))
    yuki.paste(0, (8, 3, 13, 5))
    yuki.paste(0, (7, 4, 8, 5))
    return yuki, tonae


def test_card_nameplates_use_the_disc_lettering(pairs, sheets):
    after = pairs["chrsel.psp"][1]
    plates = insert.pixels(sheets["rnkwin.psp"])
    yuki, tonae = yuki_tonae(plates, 196, 19)
    reordered = Image.new("L", (64, 13))
    reordered.paste(tonae, (0, 0))
    reordered.paste(yuki, (34, 0))
    want = {
        "CHR_NAME1": ink(plates, (192, 3, 256, 16)),
        "CHR_NAME2": ink(reordered, (0, 0, 64, 13)),
        "CHR_NAME3": ink(plates, (192, 35, 256, 48)),
    }
    for e in gfx.entries():
        if e["id"] in want:
            x, y, w, h = e["rect"]
            # The card draws the letters in its own colour on its own outline.
            got = after.crop((x, y, x + w, y + h)).point(lambda v: 255 * (v == e["ink"]), "1")
            expected = want.pop(e["id"])
            assert got.crop(got.getbbox()).tobytes() == expected.crop(expected.getbbox()).tobytes(), e["id"]
    assert not want


def test_names_on_ball_sheets(pairs):
    before, after = (Image.frombytes("L", (128, 128), i.tobytes()) for i in pairs["ytball.psp"])
    yuki, tonae = yuki_tonae(before, 0, 115)
    assert after.crop((0, 115, 31, 128)).tobytes() == tonae.crop((0, 0, 31, 13)).tobytes()
    assert after.crop((31, 115, 55, 128)).tobytes() == yuki.tobytes()
    # The HUD's sprite is as wide as the original lettering: a 58 px name lost the end of its "i".
    old, new = (i.crop((0, 115, 64, 128)).getbbox() for i in (before, after))
    assert new[2] <= old[2]
    before, after = (Image.frombytes("L", (128, 128), i.tobytes()) for i in pairs["mdball.psp"])
    assert after.crop((43, 66, 87, 79)).tobytes() == before.crop((0, 115, 44, 128)).tobytes()


def test_only_listed_constants_change(tree, tmp_path):
    (tmp_path / "Q10").mkdir()
    for name in ("OPEN.EXE", "Q10.EXE"):
        shutil.copy(tree / "Q10" / name, tmp_path / "Q10" / name)
    count = sprites.patch_code(tmp_path)
    for name, twin in (("OPEN.EXE", 0), ("Q10.EXE", 1)):
        old, new = (p.read_bytes() for p in (tree / "Q10" / name, tmp_path / "Q10" / name))
        want = {site + distance * twin - sprites.LOAD for site, distance, was, now in sprites.code_patches() if was != now}
        assert len(old) == len(new)
        # The high halfword holds the opcode and register. Only the slot prompt's store changes its register.
        assert {i & ~1 for i in range(len(old)) if old[i] != new[i]} == want
        assert [i for i in want if i & 3] == [sprites.PROMPT_X + sprites.CARD_TWIN * twin - sprites.LOAD]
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
