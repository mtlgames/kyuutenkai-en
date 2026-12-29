"""Fixed-extent disc edits shared by the marker and translation builds."""
import struct
from pathlib import Path

from PIL import Image

import extract
import pac


# Three 32-byte Psy-Q printf formats for invalid controller IDs. Keep all
# three diagnostics and their integer arguments, compact the wording to
# free 64 bytes without touching BSS, heap, or a module's loaded extent.
PAD = {"OPEN.EXE": (0x9244, 0x21AD8), "Q10.EXE": (0x22E04, 0x300BC)}
OLD = b"".join(s + b": Bad PadIdentifier %d\n\0" for s in (b"PAD_init", b"PAD_dr  ", b"StopPAD "))


def encode_title(title):
    if not title or any(not " " <= c <= "~" for c in title):
        raise ValueError("expected a printable English card title")
    wide = "".join(chr(ord(c) + 0xFEE0) if c != " " else "\u3000" for c in title)
    data = wide.encode("shift_jis")
    if len(data) > 62:
        raise ValueError("card title exceeds 31 fullwidth characters")
    return data.ljust(64, b"\0")


def put(data, log, off, old, new, writer):
    """The one way to write an EXE byte: refuse unexpected original bytes, and log the write for romdiff.check."""
    if len(old) != len(new) or data[off:off+len(old)] != old:
        raise ValueError(f"{writer}: unexpected bytes at {off:#x}")
    data[off:off+len(new)] = new
    log.append((off, bytes(old), bytes(new), writer))


def put_title(tree: Path, title: str, writes=None):
    """writes: {file: [(offset, original, new, writer)]}, filled in."""
    field = encode_title(title)
    writes = {} if writes is None else writes
    record, = extract.save_title(tree)
    japanese = extract.JP.encode(record["jp"] + "{end}")
    for slot in record["slots"]:
        path = tree / slot["file"]
        data = bytearray(path.read_bytes())
        pool, pos = PAD[path.name]
        log = writes.setdefault(slot["file"], [])
        load = struct.unpack_from("<I", data, 0x18)[0] - 0x800
        formats = bytearray()
        for i, fmt in enumerate((b"PADinit%d\n", b"PADdr%d\n", b"PADstop%d\n")):
            addr = load + pool + 32*i
            # lui a0 / addiu a0,a0,lo. No carry changes across this pool.
            site = pos + 48*i
            if struct.unpack_from("<II", data, site-4) != (
                    0x3C040000 | ((addr + 32768) >> 16), 0x24840000 | (addr & 65535)):
                raise ValueError(f"unexpected PAD xref at {site:#x}")
            put(data, log, site, struct.pack("<H", addr & 65535),
                struct.pack("<H", (load + pool + len(formats)) & 65535), f"PAD xref {i}")
            formats.extend(fmt + b"\0")
        put(data, log, pool, OLD, bytes(formats.ljust(32, b"\0")) + field, "PAD formats and title field")
        put(data, log, slot["offset"], japanese.ljust(slot["size"], b"\0"), bytes(slot["size"]), "old title slot")
        put(data, log, slot["ptr"], struct.pack("<I", load + slot["offset"]),
            struct.pack("<I", load + pool + 32), "title pointer")
        path.write_bytes(data)


def pixels(item):
    """Indexed PSP/TIM or direct BGR555 TIM. Preserve all headers and CLUTs."""
    w, h, bpp = extract.dimensions(item)
    raw = item.data[-(w*h*bpp//8):]
    if bpp == 16:
        # Masked paste on Pillow I;16 addresses bytes instead of pixels.
        return Image.frombytes("I;16", (w, h), raw).convert("I")
    unpacked = bytearray(2*len(raw))
    unpacked[::2] = raw.translate(bytes(i & 15 for i in range(256)))
    unpacked[1::2] = raw.translate(bytes(i >> 4 for i in range(256)))
    return Image.frombytes("L", (w, h), bytes(unpacked))


def encode_pixels(item, image):
    w, h, bpp = extract.dimensions(item)
    raw = image.tobytes()
    if image.size != (w, h) or image.mode != ("L" if bpp == 4 else "I"):
        raise ValueError(f"wrong pixel layout for {item.name}")
    if bpp == 4:
        if max(raw) > 15:
            raise ValueError(f"index outside CLUT for {item.name}")
        raw = bytes(a | (b << 4) for a, b in zip(raw[::2], raw[1::2]))
    else:
        raw = image.convert("I;16").tobytes()
    return item.data[:-len(raw)] + raw


def redraw(tree, render, names=extract.GRAPHICS):
    """render(name, image) edits one copy of each affected variant."""
    def edit(item):
        if item.name not in names:
            return item.data
        image = pixels(item)
        render(item.name, image)
        return encode_pixels(item, image)
    return edit_archives(tree, edit)


def edit_archives(tree, edit):
    """edit(item) returns the new bytes of a PAC entry, asked once per distinct entry. Returns the changed names."""
    directory = tree / "Q10"
    archives = {p: (0,) for p in directory.glob("*.PAC")}
    archives.update({directory / k: v for k, v in pac.EMBEDDED.items()})
    cache = {}
    changed = []
    for path, bases in archives.items():
        data = bytearray(path.read_bytes())
        for base in bases:
            items, end = pac.unpack(bytes(data), base)
            edits = []
            for i, item in enumerate(items):
                key = (item.name, item.data)
                if key not in cache:
                    payload = edit(item)
                    matches = item.matches
                    if matches is not None and payload != item.data:
                        matches = pac.find_matches(payload)
                    cache[key] = payload, matches
                item.data, item.matches = cache[key]
                if item.data != key[1]:
                    edits.append(item.name)
            if not edits:
                continue
            packed = pac.pack(items)
            if len(packed) > end - base:
                raise ValueError(f"{path.name}@{base:#x} over by {len(packed)-(end-base)}: {edits}")
            # Keep every following EXE byte and every disc LBA fixed.
            data[base:end] = packed.ljust(end-base, b"\0")
            check, got_end = pac.unpack(bytes(data), base)
            if check != items or got_end != base + len(packed):
                raise ValueError(f"PAC readback failed: {path.name}")
            changed.extend(edits)
        path.write_bytes(data)
    return changed
