"""Kyuutenkai PAC archives and type-3 LZ. See docs/re/pac-compression.md."""

import struct
from dataclasses import dataclass


# Offsets are relative to the beginning of the EXE file, including its header.
EMBEDDED = {
    "OPEN.EXE": (0x9A4,),
    "Q10.EXE": (0x24E0, 0x167B4, 0x17658, 0x22780),
    "CRT.EXE": (0x9A4,),
}

# LZ matches are (output offset, distance, length). Gaps are literals.
# Keep the encoder's original match choices for a byte-exact round trip.
Match = tuple[int, int, int]


def decompress(src: bytes, size: int) -> tuple[bytes, list[Match]]:
    pos = 0
    bits = 0
    data = bytearray()
    matches = []

    def reload():
        nonlocal bits, pos
        # Sentinel bit 16 reaches bit 0 when the word runs out.
        bits = 0x10000 | struct.unpack_from("<H", src, pos)[0]
        pos += 2

    def bit():
        nonlocal bits
        value = bits & 1
        bits >>= 1
        if bits == 1:
            reload()  # before the token's data, even on the EOF token
        return value

    reload()
    while True:
        if bit():
            data.append(src[pos])
            pos += 1
            continue
        if not bit():
            length = 2 + 2 * bit() + bit()
            distance = src[pos]
            pos += 1
        else:
            lo, hi = src[pos], src[pos + 1]
            pos += 2
            distance = lo | ((hi & 0xF8) << 5)
            length = (hi & 7) + 2
            if length == 2:
                extra = src[pos]
                pos += 1
                if extra == 0:
                    break
                if extra == 1:
                    matches.append((len(data), distance, 0))  # segment break
                    continue
                length = extra + 1
        if not 1 <= distance <= len(data) or len(data) + length > size:
            raise ValueError(f"invalid LZ match at {len(data):#x}")
        matches.append((len(data), distance, length))
        # A match may repeat its own output.
        start = len(data) - distance
        chunk = data[start:start + length]
        if distance < length:
            chunk = (chunk * ((length + distance - 1) // distance))[:length]
        data.extend(chunk)
    if pos != len(src) or len(data) != size:
        raise ValueError(f"LZ sizes: read {pos}/{len(src)}, wrote {len(data)}/{size}")
    return bytes(data), matches


def find_matches(data: bytes) -> list[Match]:
    """Greedy type-3 parse for edited entries. Keep original tokens for identity."""
    matches = []
    pos = 0
    while pos + 2 <= len(data):
        # A match can overlap its own output. Bound the last candidate's
        # *start* at pos-1, not its end. Double the probe on long runs.
        lo = max(0, pos - 8191)
        cap = min(256, len(data) - pos)
        length = 1
        probe = 2
        while length < cap:
            start = data.rfind(data[pos:pos + probe], lo, pos + probe - 1)
            if start < 0:
                cap = probe - 1
                probe = (length + cap + 1) // 2
            else:
                distance = pos - start
                length = probe
                probe = min(cap, 2 * length)
        if length == 1 or (length == 2 and distance > 255):
            pos += 1
        else:
            matches.append((pos, distance, length))
            pos += length
    return matches


def compress(data: bytes, matches: list[Match]) -> bytes:
    out = bytearray(2)
    word = used = pos = 0

    def bit(value):
        nonlocal word, used
        out[word + used // 8] |= value << (used % 8)
        used += 1
        if used == 16:
            word = len(out)
            out.extend(b"\0\0")
            used = 0

    def literals(end):
        for value in data[pos:end]:
            bit(1)
            out.append(value)

    for offset, distance, length in matches:
        if not pos <= offset <= len(data) - length:
            raise ValueError(f"invalid match offset {offset:#x}")
        literals(offset)
        bit(0)
        if length == 0:
            bit(1)
            out.extend(b"\x00\xf0\x01")
        else:
            start = offset - distance
            if not (1 <= distance <= min(8191, offset) and 2 <= length <= 256
                    and data[start:start + length] == data[offset:offset + length]):
                raise ValueError(f"LZ match does not fit data at {offset:#x}")
            if distance <= 255 and length <= 5:
                bit(0)
                bit((length - 2) >> 1)
                bit(length & 1)
                out.append(distance)
            else:
                if length == 2:
                    raise ValueError("long LZ match needs at least three bytes")
                bit(1)
                out.append(distance & 255)
                out.append(((distance >> 8) << 3) | (length - 2 if length <= 9 else 0))
                if length > 9:
                    out.append(length - 1)
        pos = offset + length
    literals(len(data))
    bit(0)
    bit(1)
    out.extend(b"\x00\xf0\0")
    return bytes(out)


HEADER = struct.Struct("<12sIIIHHIIII")
META_SIZE = 28  # directory offsets point past metadata to the 16-byte payload header


@dataclass
class Entry:
    name: str
    data: bytes
    matches: list[Match] | None  # None denotes an uncompressed entry
    timestamp: int
    asset_type: int
    vram: int


def unpack(src: bytes, base: int = 0) -> tuple[list[Entry], int]:
    """Return entries and the first byte after the archive, including alignment."""
    count, = struct.unpack_from("<I", src, base)
    offsets = struct.unpack_from(f"<{count}I", src, base + 4)
    end = base + 4 + 4 * count
    entries = []
    for offset in offsets:
        header = base + offset - META_SIZE
        raw, size, packed, stamp, flag, version, block, kind, asset, vram = HEADER.unpack_from(src, header)
        name = bytes((b - 0x40) & 255 for b in raw.rstrip(b"\0")).decode("ascii")
        if (header != end or flag != kind or kind not in (0, 3) or version != 2
                or block != 16 + ((packed + 3) & ~3)):
            raise ValueError(f"invalid PAC header for {name} at {header:#x}")
        start = header + HEADER.size
        end = base + offset + block
        data = src[start:start + packed]
        matches = None
        if kind == 3:
            data, matches = decompress(data, size)
        if len(data) != size or end > len(src):
            raise ValueError(f"invalid PAC payload size for {name}")
        entries.append(Entry(name, data, matches, stamp, asset, vram))
    return entries, end


def pack(entries: list[Entry]) -> bytes:
    out = bytearray(4 + 4 * len(entries))
    struct.pack_into("<I", out, 0, len(entries))
    for i, entry in enumerate(entries):
        struct.pack_into("<I", out, 4 + 4 * i, len(out) + META_SIZE)
        name = bytes(b + 0x40 for b in entry.name.encode("ascii"))
        if len(name) > 12:
            raise ValueError(f"PAC name too long: {entry.name}")
        kind = 0 if entry.matches is None else 3
        payload = entry.data if kind == 0 else compress(entry.data, entry.matches)
        # The original packer fills alignment with ASCII digits.
        padding = b"012"[:(-len(payload)) % 4]
        block = 16 + len(payload) + len(padding)
        out.extend(HEADER.pack(name, len(entry.data), len(payload), entry.timestamp,
                               kind, 2, block, kind, entry.asset_type, entry.vram))
        out.extend(payload)
        out.extend(padding)
    return bytes(out)
