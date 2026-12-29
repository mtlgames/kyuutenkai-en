"""Draw the English of script/graphics.json into the game's textures. docs/re/english-graphics.md explains the layout.

    python -X utf8 tools/gfx.py [--out work/gfx]   PNG of every redrawn sheet, original beside English
"""
import argparse
import json
from functools import cache
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
TEXT = ROOT / "script/graphics.json"
FONTS = {  # name: file, size that puts the font's own pixels on the texture grid, line pitch
    "ui": ("Jersey10-Regular.ttf", 56 / 3, 16),
    "large": ("Jersey15-Regular.ttf", 27, 24),
    "huge": ("Jersey20-Regular.ttf", 34, 32),
    "micro": ("Micro5-Regular.ttf", 11, 7),
    "sans14": ("LiberationSans-Regular.ttf", 14, 18),
    "sans16": ("LiberationSans-Regular.ttf", 16, 18),
    "sans20": ("LiberationSans-Regular.ttf", 20, 22),
    "bold20": ("LiberationSans-Bold.ttf", 20, 26),
    "bold32": ("LiberationSans-Bold.ttf", 32, 40),
    "bold80": ("LiberationSans-Bold.ttf", 80, 104),
}
RAINBOW = (7, 10, 14, 4)  # the boss cards colour their titles letter by letter
BALLS = ("ssball.psp", "ytball.psp", "mdball.psp")  # 128 px wide, not 256
BASE = {"font": "ui", "ink": 15, "outline": None, "bg": 0, "align": "l"}
STYLE = {
    "memory.psp": {"ink": 4, "outline": 3},
    "rnkfnt.psp": {"outline": 12},
    "op_etc.psp": {"outline": 12},
    "rnkwin.psp": {"outline": 3},
    "paswin.psp": {"ink": 14, "outline": 9, "bg": 10},
    "nentry.psp": {"outline": 10},
    "wfont_1.psp": {"outline": 5},
    "menu.psp": {"ink": 12, "outline": 10},
    "chrsel.psp": {"outline": 13},
    "bswin.psp": {"outline": 1},
    "opfont.psp": {"outline": 12, "align": "c"},
    # The biographies' heading, as on the disc: the name indented, the age towards the right edge.
    "chrdm1.psp": {"outline": 9, "shift": (32, -16)},
    "chrdm2.psp": {"outline": 6, "shift": (32, -16)},
    "chrdm3.psp": {"outline": 6, "shift": (32, -16)},
    "edfont.psp": {"outline": 12, "align": "c"},
    "edstf0.psp": {"outline": 1, "align": "c"},
    "edstf1.psp": {"outline": 1, "align": "c"},
    "ednext.psp": {"outline": 12},
    "fontdata.psp": {"ink": 14, "outline": 13, "align": "c"},
    "selct_01.tim": {"font": "sans16", "ink": 32768, "bg": 32767, "align": "c"},
    "start_01.tim": {"font": "sans20", "ink": 0, "bg": 4},
    "start_02.tim": {"font": "sans20", "ink": 0, "bg": 3},
    "start_03.tim": {"font": "sans20", "ink": 0, "bg": 4},
    "check_09.tim": {"font": "sans20", "ink": 0, "bg": 11, "align": "c"},
    "title_mn.tim": {"font": "bold20", "ink": 3, "bg": 5, "align": "c"},
}
STYLE.update({f"boss_{i}.psp": {"outline": 1, "bg": 2} for i in range(1, 5)})
STYLE["lastbs.psp"] = STYLE["boss_1.psp"]
CARD = {"font": "bold80", "ink": 1, "bg": 2, "align": "c", "rect": [20, 80, 600, 320]}
STYLE.update({f"title_{i:02}.tim": CARD for i in range(1, 13)})

# Japanese outside the English rectangles. (x, y, w, h), cleared to index 0.
# BTN_FINISH starts 2 px into its sprite, where the START icon stops covering it. The STP_ rectangles leave out the
# columns that the neighbouring date letters' sprites also show.
CLEAR = {
    "memory.psp": [(0, 120, 240, 48), (0, 168, 256, 64)],
    "rnkfnt.psp": [(48, 160, 2, 16)],
    "rnkwin.psp": [(160, 152, 88, 18)],
    "menu.psp": [(136, 184, 80, 17), (136, 201, 48, 16)],
    "chrsel.psp": [(0, 0, 256, 48), (0, 48, 160, 16)],
    "bswin.psp": [(64, 0, 96, 32)],
    "opfont.psp": [(0, 32, 256, 176)],
    "edfont.psp": [(0, 32, 256, 192)],
    "ednext.psp": [(0, 0, 256, 64)],
    "fontdata.psp": [(0, 227, 256, 25)],
}
# The letters of the three class names on the character cards, drawn for this patch: (top row, rows). Unselected
# cards are shown shrunk and dimmed, so every stroke is 2 px; the 58 px field leaves no room for a wider face.
CLASS_GLYPHS = {char: (top, rows.split()) for char, top, rows in (
    ("S", 0, ".#### ##### ##... ##... ##... ####. .#### ...## ...## ...## ##### ####."),
    ("D", 0, "####. ##### ##.## ##.## ##.## ##.## ##.## ##.## ##.## ##.## ##### ####."),
    ("a", 4, ".###. ##### ...## .#### ##### ##.## ##### .####"),
    ("c", 4, ".#### ##### ##... ##... ##... ##... ##### .####"),
    ("d", 0, "...## ...## ...## ...## .#### ##### ##.## ##.## ##.## ##.## ##### .####"),
    ("e", 4, ".###. ##### ##.## ##### ##### ##... ##### .####"),
    ("g", 4, ".#### ##### ##.## ##.## ##.## ##.## ##### .#### ...## ##### ####."),
    ("i", 0, "## ## .. .. ## ## ## ## ## ## ## ##"),
    ("k", 0, "##... ##... ##... ##... ##.## ##.## ####. ###.. ###.. ####. ##.## ##.##"),
    ("m", 4, "#######. ######## ##.##.## ##.##.## ##.##.## ##.##.## ##.##.## ##.##.##"),
    ("n", 4, "####. ##### ##.## ##.## ##.## ##.## ##.## ##.##"),
    ("o", 4, ".###. ##### ##.## ##.## ##.## ##.## ##### .###."),
    ("r", 4, "##.# #### ##.. ##.. ##.. ##.. ##.. ##.."),
    ("s", 4, ".### #### ##.. ###. .### ..## #### ###."),
    ("w", 4, "##.##.## ##.##.## ##.##.## ##.##.## ##.##.## ######## ######## .##..##."),
)}
HEART = ("0110110", "1111111", "1111111", "1111111", "0111110", "0011100", "0001000")


def entries():
    for row in json.loads(TEXT.read_text(encoding="utf-8")):
        yield {**BASE, **STYLE.get(row["asset"], {}), **row}


def by_id():
    return {e["id"]: e for e in entries()}


@cache
def font(name):
    """Typeface, line pitch, and the y offset and height of a capital."""
    file, size, pitch = FONTS[name]
    face = ImageFont.truetype(ROOT / "fonts" / file, size)
    box = raster(face, "H").getbbox()
    return face, pitch, box[1], box[3] - box[1]


def raster(face, text):
    size = int(face.size)
    mask = Image.new("1", (int(face.getlength(text)) + 2 * size, 3 * size))
    draw = ImageDraw.Draw(mask)
    draw.fontmode = "1"
    draw.text((size, size), text, 1, face)
    return mask


def line_mask(name, text, gap=None):
    """Ink of one line cropped to its width, keeping the vertical origin of raster(). gap: pixels between words."""
    if name == "banner":  # doubled pixels
        mask = line_mask("large", text)
        return mask.resize((mask.width * 2, mask.height * 2), Image.Resampling.NEAREST)
    if name == "class":
        glyphs = [CLASS_GLYPHS[c] for c in text]
        out = Image.new("1", (sum(len(rows[0]) + 1 for _, rows in glyphs) - 1, 15))
        x = 0
        for top, rows in glyphs:
            for y, row in enumerate(rows):
                for i, bit in enumerate(row):
                    out.putpixel((x + i, top + y), bit == "#")
            x += len(rows[0]) + 1
        return out
    face, _, top, _ = font(name)
    if gap is not None:
        words = [line_mask(name, word) for word in text.split(" ")]
        out = Image.new("1", (sum(w.width for w in words) + gap * (len(words) - 1), words[0].height))
        x = 0
        for w in words:
            out.paste(w, (x, 0))
            x += w.width + gap
        return out
    parts = []
    for i, piece in enumerate(text.split("♥")):
        if i:
            heart = Image.new("1", (9, 3 * int(face.size)))
            for y, row in enumerate(HEART):
                for x, bit in enumerate(row):
                    heart.putpixel((1 + x, top + 1 + y), int(bit))
            parts.append(heart)
        if piece:
            word = raster(face, piece)
            left, _, right, _ = word.getbbox()
            parts.append(word.crop((left, 0, right + (piece != piece.rstrip()) * 3, word.height)))
    out = Image.new("1", (sum(p.width for p in parts), 3 * int(face.size)))
    x = 0
    for p in parts:
        out.paste(p, (x, 0))
        x += p.width
    return out


def line_width(name, text, gap=None):
    if name == "name":
        return 62 if text else 0  # drawn from the disc's own nameplates
    box = line_mask(name, text, gap).getbbox() if text.strip() else None
    return box[2] if box else 0


def metrics(e):
    """(pitch, cap top in line_mask, cap height)."""
    if e["font"] == "name":
        return 16, 0, 12
    if e["font"] == "class":
        return 16, 0, 12
    if e["font"] == "banner":
        _, _, top, height = font("large")
        return 48, 2 * top, 2 * height
    _, pitch, top, height = font(e["font"])
    return e.get("pitch", pitch), top, height


def side(e):
    """Pixels kept free left and right for the outline. bleed: the sprite's edge cuts it off instead."""
    return 1 if e["outline"] is not None and not e.get("bleed") else 0


def max_width(e):
    return e["rect"][2] - 2 * side(e)


def max_lines(e):
    pitch, _, cap = metrics(e)
    return max(1, (e["rect"][3] - cap - 4) // pitch + 1)  # 4: outline and descender


def background(image, e):
    x, y, w, h = e["rect"]
    if e["bg"] == "row":  # vertical gradient: continue the pixel at the rectangle's left edge
        for row in range(y, y + h):
            image.paste(image.getpixel((x, row)), (x, row, x + w, row + 1))
    else:
        image.paste(e["bg"], (x, y, x + w, y + h))


def draw(image, e):
    x, y, w, h = e["rect"]
    background(image, e)
    lines = e["en"].split("\n")
    pitch, cap_top, cap = metrics(e)
    edge = 1 if e["outline"] is not None else 0
    first = y + (h - pitch * (len(lines) - 1) - cap) // 2
    ink = Image.new("1", image.size)
    colours = []
    for i, text in enumerate(lines):
        mask = line_mask(e["font"], text, e.get("gap"))
        spare = max_width(e) - mask.width
        if spare < 0:
            raise ValueError(f"{e['id']}: '{text}' is {-spare} px too wide")
        left = x + side(e) + {"l": 0, "c": spare // 2, "r": spare}[e["align"]]
        if i < len(e.get("shift", ())):  # px from the left edge, or from the right edge if negative
            left = x + side(e) + e["shift"][i] + (spare if e["shift"][i] < 0 else 0)
        top = first + i * pitch - cap_top
        ink.paste(1, (left, top), mask)
        if e["ink"] == "rainbow":
            n = 0
            for j, char in enumerate(text):
                if char != " ":
                    # Right edge of the text up to here. Glyphs of these fonts never overlap.
                    colours.append((RAINBOW[n % 4], left + line_width(e["font"], text[:j]), i * pitch + y))
                    n += 1
    box = ink.getbbox()
    if box[0] < x + side(e) or box[1] < y + edge or box[2] > x + w - side(e) or box[3] > y + h - edge:
        raise ValueError(f"{e['id']}: ink {box} leaves {e['rect']}")
    if edge:
        # A one-pixel margin keeps offset() from wrapping ink around the cell.
        cell = Image.new("1", (w + 2, h + 2))
        cell.paste(ink.crop((x, y, x + w, y + h)), (1, 1))
        halo = cell.copy()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                halo = ImageChops.logical_or(halo, ImageChops.offset(cell, dx, dy))
        image.paste(e["outline"], (x, y), halo.crop((1, 1, w + 1, h + 1)))
    if e["ink"] == "rainbow":
        for index, left, _ in colours:
            part = Image.new("1", image.size)
            part.paste(ink.crop((left, y, x + w, y + h)), (left, y))
            image.paste(index, (0, 0), part)
    else:
        image.paste(e["ink"], (0, 0), ink)


def swap_yuki(image, x, y, end, second=34):
    """The disc's own 'Yūki Tonae' lettering, re-ordered to 'Tonae Yuki' and without the macron. second: x of 'Yuki'."""
    art = image.crop((x, y, end, y + 13))
    art.paste(0, (8, 3, 13, 5))
    art.paste(0, (7, 4, 8, 5))
    yuki, tonae = art.crop((0, 0, 24, 13)), art.crop((24, 0, 56, 13))
    image.paste(0, (x, y, end, y + 13))
    image.paste(tonae, (x, y))
    image.paste(yuki, (x + second, y))


def render(name, image, plates=None):
    """Edit one sheet in place. plates: the original rnkwin.psp, whose lettering the character cards reuse."""
    if name in BALLS:
        sheet = Image.frombytes("L", (128, 128), image.tobytes())
        if name == "ytball.psp":
            swap_yuki(sheet, 0, 115, 64, 31)  # the HUD shows 55 px, the original's width with its own word space
        elif name == "mdball.psp":
            # Unused katakana. Put the sheet's own English name in its place.
            plate = sheet.crop((0, 115, 44, 128))
            sheet.paste(0, (34, 64, 96, 81))
            sheet.paste(plate, (43, 66))
        image.paste(Image.frombytes("L", image.size, sheet.tobytes()))
        return
    for x, y, w, h in CLEAR.get(name, ()):
        image.paste(0, (x, y, x + w, y + h))
    if name == "rnkwin.psp":
        swap_yuki(image, 196, 19, 256)
    if name.startswith("boss_") or name == "lastbs.psp":
        image.paste(3, (88, 53, 136, 55))  # the katakana overlaps the tab's inner edge
        image.paste(2, (8, 72, 216, 112))  # and the rules hang below their two lines
    for e in entries():
        if e["asset"] != name:
            continue
        if e["font"] != "name":
            draw(image, e)
            continue
        background(image, e)
        sheet = plates.copy()
        swap_yuki(sheet, 196, 19, 256)
        row = ("SwordShield", "Tonae Yuki", "Midoran").index(e["en"])
        letters = sheet.crop((192, 3 + 16 * row, 256, 16 + 16 * row))
        left, top, right, bottom = letters.getbbox()
        letters = letters.crop((left, top, right, bottom))
        at = (e["rect"][0] + (64 - letters.width) // 2, e["rect"][1] + (16 - letters.height) // 2)
        image.paste(e["outline"], at, letters.point(lambda v: 255 * (v == 2), "1"))
        image.paste(e["ink"], at, letters.point(lambda v: 255 * (v not in (0, 2)), "1"))


def main():
    import extract
    import insert

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tree", type=Path, default=ROOT / "work/orig_tree")
    parser.add_argument("--out", type=Path, default=ROOT / "work/gfx")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    sheets = {}
    for _, item in extract.entries(args.tree):
        sheets.setdefault(item.name, item)
    plates = insert.pixels(sheets["rnkwin.psp"])
    for name in sorted({e["asset"] for e in entries()} | set(BALLS)):
        before = insert.pixels(sheets[name])
        after = before.copy()
        render(name, after, plates)
        pair = Image.new("RGB", (before.width * 2 + 4, before.height), (90, 0, 90))
        for x, im in ((0, before), (before.width + 4, after)):
            if im.mode == "I":
                rgb = Image.new("RGB", im.size)
                rgb.putdata([((v & 31) << 3, (v >> 5 & 31) << 3, (v >> 10 & 31) << 3)
                             for v in im.get_flattened_data()])
                pair.paste(rgb, (x, 0))
            else:
                pair.paste(im.point(lambda v: v * 17), (x, 0))
        pair.save(args.out / f"{name}.png")


if __name__ == "__main__":
    main()
