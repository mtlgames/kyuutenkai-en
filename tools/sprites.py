"""Re-cut the sprites that show the English of script/graphics.json. docs/re/english-graphics.md has the RE notes.

The memory card and ranking screens build each sprite in inlined code from `ori reg, $zero, imm` constants, so only
those 16-bit immediates change, and the register of one store (PROMPT_X). OPEN.EXE and Q10.EXE hold the same code at a
fixed distance. The pinball module's other sprites come from 32-byte records in the .tdb files.
"""
import struct
from pathlib import Path

import gfx
import insert

LOAD = 0x8001C000 - 0x800
CARD_TWIN = 0x6A1D8  # Q10.EXE address minus OPEN.EXE address
RANK_TWIN = 0x59F9C
OFFSCREEN = 320
MIDDLE = 160  # the original centres its headings, prompts and the load result on the 320 px screen
# High halfword of `sh $a3, 4($a0)`, the slot prompt's x. $a3 = 16 is its height too, so the store takes $t1 = 56, its y.
PROMPT_X = 0x80058326
PROMPT_LEFT = 56


def width(e):
    """Drawn width of an entry's widest line, outline included."""
    return max(gfx.line_width(e["font"], t, e.get("gap")) for t in e["en"].split("\n")) + 2


def code_patches():
    """(OPEN.EXE address, twin distance, old halfword, new halfword)."""
    E = gfx.by_id()

    def after(name, x):  # x of a word that follows this entry drawn at x
        return x + width(E["MEM_" + name]) + 3

    def left(*names, digit=False):  # x that centres these words on the screen; a slot digit takes 13 px more
        wide = after(names[-1], 0) - 3
        for name in names[:-1]:
            wide += after(name, 0)
        return MIDDLE - (wide + 13 * digit) // 2

    def cell(name):
        return E["MEM_" + name]["rect"]

    out = []

    def put(*rows):
        out.extend((site, CARD_TWIN, old, new) for site, old, new in rows)

    def uvw(name, u, v, w):
        """Point a sprite at an entry. Each argument is (site, old); u is None where the code stores $zero."""
        x, y, wide, _ = cell(name)
        if u is None:
            if x:
                raise ValueError(f"MEM_{name} must start at u=0")
        else:
            put((*u, x))
        put((*v, y), (*w, wide))

    # Heading, load: "Loading data from" "Memory Card" digit. The first sprite's x shares a register with its y and
    # height, so it stays 16 and the words sit at the right end of a wider cell.
    if 16 + cell("LOADING")[2] - width(E["MEM_LOADING"]) != left("LOADING", "CARD", digit=True):
        raise ValueError("MEM_LOADING's cell no longer centres the heading")
    card = after("LOADING", left("LOADING", "CARD", digit=True))
    uvw("LOADING", (0x80055C90, 64), (0x80055CC4, 120), (0x80055CEC, 112))
    uvw("CARD", None, (0x80056038, 168), (0x80056060, 160))
    put((0x80056014, 144, card), (0x80055E4C, 128, after("CARD", card) - 2), (0x80056214, 64, 0))
    # Heading, save
    x = left("SAVING", "CARD", digit=True)
    put((0x800563A0, 40, x))
    card = after("SAVING", x)
    uvw("SAVING", (0x800563A8, 64), (0x800563D8, 120), (0x80056400, 112))
    uvw("CARD", (0x80056724, 48), (0x80056750, 184), (0x80056778, 112))
    put((0x8005671C, 168, card), (0x80056560, 152, after("CARD", card) - 2), (0x80056930, 64, 0))
    put((0x80056AE8, 64, 0))  # both headings' closing verb

    # Status of the highlighted slot
    uvw("OK", (0x8005737C, 224), (0x800573A4, 168), (0x800573CC, 32))
    data = after("OK", 64) + 6
    uvw("OURDATA", (0x8005753C, 160), (0x80057564, 200), (0x8005758C, 64))
    put((0x8005752C, 96, data), (0x80057748, 48, 0))
    uvw("FOUND", (0x800578D0, 224), (0x800578F8, 200), (0x80057920, 32))
    uvw("NONE", (0x800579A4, 224), (0x800579CC, 184), (0x80057A00, 32))
    put((0x800578C0, 208, after("OURDATA", data)), (0x80057994, 208, after("OURDATA", data)))
    uvw("FULL", (0x80057A34, 128), (0x80057A5C, 120), (0x80057A8C, 48))
    put((0x80057C48, 144, 0))
    uvw("NOCARD", None, (0x80057CD4, 200), (0x80057D04, 160))

    # Result of loading the settings
    uvw("LOAD", (0x80057E88, 176), (0x80057EB0, 168), (0x80057ED8, 48))
    uvw("COMPLETE", (0x80058054, 48), (0x8005807C, 216), (0x800580A4, 64))
    uvw("FAILED", None, (0x8005814C, 216), (0x8005817C, 112))
    x = left("LOAD", "FAILED")  # as the original does: "Load complete." starts at the same x
    put((0x80057E78, 80, x), (0x80058044, 128, after("LOAD", x)), (0x80058124, 128, after("LOAD", x)))

    # Slot choice
    uvw("PROMPT", None, (0x80058344, 120), (0x80058370, 240))
    if PROMPT_LEFT + cell("PROMPT")[2] // 2 != MIDDLE:
        raise ValueError("MEM_PROMPT's cell is off centre")
    put((PROMPT_X, 0xA487, 0xA489), (0x800584E4, 48, 0))
    if cell("CARD")[1] != 120:
        raise ValueError("slot 1 shares v=120 between MEM_CARD and its digit")
    put((0x80058644, 64, cell("CARD")[0]), (0x800586A0, 112, cell("CARD")[2]), (0x800587C0, 176, after("CARD", 64) - 2))
    uvw("CARD", (0x80058978, 64), (0x800589AC, 120), (0x800589D8, 112))
    put((0x80058AF8, 176, after("CARD", 64) - 2))
    uvw("NOUSE", (0x80058C88, 64), (0x80058CB8, 120), (0x80058CE4, 112))
    put((0x80058E60, 80, 0))
    uvw("NOUSE", None, (0x80058F90, 216), (0x80058FC0, 112))

    # Save list, loading. 80059428 is the first sprite's x and the width of the second and last.
    uvw("LOADPROMPT", (0x800595D4, 32), (0x80059600, 168), (0x80059428, 48))
    put((0x800595CC, 112, left("LOADPROMPT")), (0x80059460, 64, 0), (0x8005989C, 224, OFFSCREEN))
    # Save list, saving. 800599B4 is the first sprite's x and width, and the width of the last and of the result's
    # first word. 80059BD4 is the width of the second and third.
    uvw("SAVEPROMPT", (0x80059B64, 32), (0x80059B74, 120), (0x80059BD4, 32))
    put((0x80059B5C, 96, left("SAVEPROMPT")), (0x800599B4, 48, 0), (0x80059CC4, 128, OFFSCREEN), (0x80059E98, 64, 0))
    uvw("SAVED", (0x8005A2C0, 48), (0x8005A2E8, 216), (0x8005A310, 64))
    put((0x8005A2B0, 112, 64))
    uvw("SAVEFAILED", None, (0x8005A3B8, 216), (0x8005A390, 112))  # the width is also its x
    uvw("NODATA", (0x8005A9AC, 32), (0x8005A9D4, 168), (0x8005AA04, 48))
    put((0x8005ABCC, 32, 0))

    # Ranking, "password used" under the player's panel: panel x + 20 becomes + 12 for the wider tag. It must stay
    # above v=240: palettes overwrite the bottom of this sheet in VRAM.
    x, y, w, _ = E["RNK_PASSWORD"]["rect"]
    out.extend((site, RANK_TWIN, old, new) for site, old, new in [
        (0x8005DE4C, 20, 12), (0x8005DE5C, 160, x), (0x8005DE84, 152, y), (0x8005DEB4, 80, w)])
    return out


def patch_code(tree: Path, writes=None):
    """writes: {file: [(offset, original, new, writer)]}, filled in."""
    writes = {} if writes is None else writes
    patches = code_patches()
    if len({site for site, *_ in patches}) != len(patches):
        raise ValueError("a constant is patched twice")
    for name, twin in (("OPEN.EXE", False), ("Q10.EXE", True)):
        path = tree / "Q10" / name
        data = bytearray(path.read_bytes())
        log = writes.setdefault(f"Q10/{name}", [])
        for site, distance, old, new in patches:
            pos = site + distance * twin - LOAD
            word, = struct.unpack_from("<I", data, pos & ~3)
            if site == PROMPT_X:
                known = word == old << 16 | 4
            else:  # ori reg, $zero, imm; the ranking x is addiu $v0, $s4, imm
                known = word & 0xFFFF == old and (word >> 21 == 0x34000000 >> 21 or word >> 16 == 0x2682)
            if not known:
                raise ValueError(f"{name}: unexpected instruction {word:08X} at {site + distance * twin:08X}")
            if site != PROMPT_X and not 0 <= new < 512:
                raise ValueError(f"{site:08X}: immediate {new} out of range")
            insert.put(data, log, pos, struct.pack("<H", old), struct.pack("<H", new), f"sprite {site:08X}")
        path.write_bytes(data)
    return len(patches)


def record_patches():
    """{record: (old u,v,w, new u,v,w, new origin x or None)} for the .tdb files."""
    E = gfx.by_id()

    def to(name):
        u, v, w, _ = E[name]["rect"]
        return u, v, w

    gone = (0, 0, 0)
    # The move's name follows the wider "Special Move:", which starts 56 px to its left.
    name_x = (56 - width(E["CHR_SPECIAL"]) - 3) & 0xFFFF
    out = {
        178: ((128, 128, 32), (128, 128, to("BSW_SEC")[2]), None),
        302: ((144, 16, 48), to("CHR_SPECIAL"), None),
        303: ((0, 0, 128), to("CHR_STRIKE"), name_x),
        304: ((0, 16, 144), to("CHR_COMET"), name_x),
        305: ((128, 0, 128), to("CHR_OPTION"), name_x),
        306: ((0, 48, 32), to("CHR_SWORDFX"), None),
        307: ((32, 32, 16), gone, None),
        308: ((48, 48, 48), gone, None),
        309: ((192, 16, 61), gone, None),
        310: ((0, 32, 48), to("CHR_YUKIFX"), None),
        311: ((48, 48, 112), gone, None),
        312: ((0, 48, 48), to("CHR_MIDOFX"), None),
        313: ((0, 32, 168), gone, None),
        # Bonus labels: keep the right edge, 24 px past the origin, clear of the numbers.
        331: ((136, 184, 48), to("BNS_BASE"), to("BNS_BASE")[2] - 24),
        332: ((136, 200, 48), to("BNS_ODDS"), to("BNS_ODDS")[2] - 24),
        333: ((184, 184, 32), to("BNS_MULT"), to("BNS_MULT")[2] - 24),
        336: ((0, 0, 192), (0, 0, 256), 128),
        337: ((0, 24, 192), (0, 24, 256), 128),
    }
    return out


def patch_records(data: bytes) -> bytes:
    out = bytearray(data)
    first, = struct.unpack_from("<I", data, 4)
    for index, (old, new, origin) in record_patches().items():
        pos = first + 32 * index
        w, = struct.unpack_from("<H", data, pos + 4)
        if (data[pos + 10], data[pos + 11], w) != old:
            raise ValueError(f"unexpected sprite record {index}: {data[pos + 10], data[pos + 11], w}")
        out[pos + 10], out[pos + 11] = new[:2]
        struct.pack_into("<H", out, pos + 4, new[2])
        if origin is not None:
            struct.pack_into("<H", out, pos + 20, origin)
    return bytes(out)
