"""Read the verified Japanese disc and print the save title or graphics inventory."""

import argparse
import hashlib
import json
import struct
import tempfile
from pathlib import Path

import build
import pac
from tbl import Table


ROOT = Path(__file__).resolve().parents[1]
TITLE_PTRS = {"OPEN.EXE": 0x47DCC, "Q10.EXE": 0xB3A34}
JP = Table.load(ROOT / "tbl/jp.tbl")

# In docs/re/graphics.md survey order. Match by name across *all* archives,
# including the short rnkfnt.psp embedded in Q10.EXE.
GRAPHICS = (
    "memory.psp rnkfnt.psp op_etc.psp rnkwin.psp paswin.psp nentry.psp "
    "wfont_1.psp menu.psp chrsel.psp boss_1.psp boss_2.psp boss_3.psp "
    "boss_4.psp lastbs.psp bswin.psp opfont.psp chrdm1.psp chrdm2.psp "
    "chrdm3.psp edfont.psp edstf0.psp edstf1.psp ednext.psp optitl.psp "
    "op_an0.psp op_an1.psp op_an2.psp op_an3.psp op_an4.psp chrdm0.psp "
    "mdball.psp fontdata.psp selct_01.tim start_01.tim start_02.tim "
    "start_03.tim check_09.tim"
).split() + [f"title_{i:02}.tim" for i in range(1, 13)] + ["title_mn.tim"]


def save_title(tree: Path, lang="en"):
    slots = []
    title = None
    for name, ptr in TITLE_PTRS.items():
        exe = (tree / "Q10" / name).read_bytes()
        load, = struct.unpack_from("<I", exe, 0x18)
        target, = struct.unpack_from("<I", exe, ptr)
        offset = target - load + 0x800
        if offset != ptr - 8:
            raise ValueError(f"{name}: unexpected title pointer {target:#x}")
        text, used = JP.decode(exe, offset, maxlen=8)
        if exe[offset + used:ptr] != bytes(8 - used):
            raise ValueError(f"{name}: nonzero title padding")
        if title is not None and text != title:
            raise ValueError(f"{name}: save titles differ")
        title = text
        slots.append({"file": f"Q10/{name}", "offset": offset, "ptr": ptr, "size": 8})
    return [{
        "id": f"OPEN_{slots[0]['offset']:06X}",
        "slots": slots,
        "jp": title.removesuffix("{end}"),
        lang: "",
        "box": "save_title",
        "max": 62,
        "status": "new",
        "notes": "Fullwidth Shift-JIS bytes before NUL in the 64-byte card header field. "
                 "Relocate both pointers for titles longer than the original 8-byte slots.",
    }]


def entries(tree: Path):
    """Yield a stable archive location and each decoded entry, including duplicates."""
    directory = tree / "Q10"
    for path in sorted(directory.glob("*.PAC")):
        items, _ = pac.unpack(path.read_bytes())
        for i, item in enumerate(items):
            yield f"{path.name}[{i}]", item
    for name, bases in pac.EMBEDDED.items():
        exe = (directory / name).read_bytes()
        for base in bases:
            items, _ = pac.unpack(exe, base)
            for i, item in enumerate(items):
                yield f"{name}@{base:#x}[{i}]", item


def dimensions(item: pac.Entry):
    if item.name.endswith(".psp"):
        width = 512 if item.name in ("edstf0.psp", "edstf1.psp") else 256
        height, extra = divmod(len(item.data), width // 2)
        if extra:
            raise ValueError(f"{item.name}: partial 4bpp row")
        return width, height, 4
    # Surveyed TIMs use either a 16-colour CLUT or direct 16-bit pixels.
    magic, flags = struct.unpack_from("<II", item.data)
    if magic != 16 or flags not in (8, 2):
        raise ValueError(f"{item.name}: unexpected TIM header")
    bpp = 4 if flags == 8 else 16
    start = 8 + (struct.unpack_from("<I", item.data, 8)[0] if flags == 8 else 0)
    size, words, height = struct.unpack_from("<I4xHH", item.data, start)
    if size != 12 + 2 * words * height or start + size != len(item.data):
        raise ValueError(f"{item.name}: inconsistent TIM block size")
    return words * 16 // bpp, height, bpp


def inventory(items):
    """One TSV row per distinct decompressed asset with all its source locations."""
    groups = {name: {} for name in GRAPHICS}
    for location, item in items:
        if item.name in groups:
            key = (*dimensions(item), hashlib.sha1(item.data).hexdigest())
            groups[item.name].setdefault(key, []).append(location)
    rows = ["survey\tname\twidth\theight\tbpp\tsha1\tcopies"]
    for number, (name, variants) in enumerate(groups.items(), 1):
        if not variants:
            raise ValueError(f"missing survey asset {number}: {name}")
        for key, copies in variants.items():
            rows.append("\t".join(map(str, (number, name, *key, " ".join(copies)))))
    return "\n".join(rows) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", choices=("title", "graphics"))
    parser.add_argument("--lang", default="en", help="empty translation field for the title")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        build.extract(Path(folder))
        tree = Path(folder) / "tree"
        if args.output == "title":
            print(json.dumps(save_title(tree, args.lang), ensure_ascii=False, indent=1))
        else:
            print(inventory(entries(tree)), end="")


if __name__ == "__main__":
    main()
