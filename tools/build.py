"""Build the split-track Kyuutenkai disc from the verified Japanese dump."""

import os
import subprocess
import tempfile
from pathlib import Path

import check_rom
import pac


ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / "rom" / "Kyuutenkai (Japan).cue"
BUILD = "kyuutenkai_en"
TRACKS = range(1, 25)
SECTOR = 2352


def run_iso(folder: Path, tool: str, *args):
    name = tool + (".exe" if os.name == "nt" else "")
    programs = list((ROOT / "tools/mkpsxiso").rglob(name))
    if len(programs) != 1:
        raise RuntimeError(f"expected one {name} under tools/mkpsxiso (install mkpsxiso v2.30)")
    subprocess.run([programs[0], "-q", *args], cwd=folder, check=True, stdin=subprocess.DEVNULL)


def extract(folder: Path):
    check_rom.check()
    if ORIGINAL.read_text(encoding="ascii") != split_cue(ORIGINAL.stem):
        raise ValueError(f"unexpected track layout in {ORIGINAL}")
    # dumpsxiso embeds the path verbatim. Keep the XML and its relative tree together.
    run_iso(folder, "dumpsxiso", "-x", "tree", "-s", "layout.xml", "-e", "pcm", ORIGINAL)


def repack_archives(tree: Path):
    directory = tree / "Q10"
    locations = {p: (0,) for p in directory.glob("*.PAC")}
    locations.update({directory / name: bases for name, bases in pac.EMBEDDED.items()})
    archives = entries = compressed = 0
    for path, bases in locations.items():
        src = path.read_bytes()
        out = bytearray()
        previous = 0
        for base in bases:
            items, end = pac.unpack(src, base)
            packed = pac.pack(items)
            if packed != src[base:end]:
                raise ValueError(f"{path.name} at {base:#x}: PAC round trip differs")
            out.extend(src[previous:base])
            out.extend(packed)
            previous = end
            archives += 1
            entries += len(items)
            compressed += sum(item.matches is not None for item in items)
        if path.suffix == ".PAC" and previous != len(src):
            raise ValueError(f"unparsed bytes in {path.name}")
        out.extend(src[previous:])
        path.write_bytes(out)
    if (archives, entries, compressed) != (23, 301, 299):
        raise ValueError(f"incomplete archive inventory: {archives=}, {entries=}, {compressed=}")
    print(f"Repacked {archives} PACs, {entries} entries ({compressed} compressed)")


def track_name(stem: str, number: int) -> str:
    return f"{stem} (Track {number:02}).bin"


def split_cue(stem: str) -> str:
    lines = []
    for n in TRACKS:
        lines.append(f'FILE "{track_name(stem, n)}" BINARY')
        if n == 1:
            lines.extend(["  TRACK 01 MODE2/2352", "    INDEX 01 00:00:00"])
        else:
            lines.extend([f"  TRACK {n:02} AUDIO", "    INDEX 00 00:00:00", "    INDEX 01 00:02:00"])
    return "\n".join(lines) + "\n"


def index_sector(line: str, number: int) -> int:
    label, index, time = line.split()
    if label != "INDEX" or index != f"{number:02}":
        raise ValueError(f"expected INDEX {number:02}, got {line}")
    m, s, f = map(int, time.split(":"))
    return (m * 60 + s) * 75 + f


def pack_disc(folder: Path, output: Path):
    run_iso(folder, "mkpsxiso", "-y", "-o", "disc.bin", "-c", "disc.cue", "layout.xml")
    image = folder / "disc.bin"
    lines = (folder / "disc.cue").read_text(encoding="ascii").splitlines()
    if lines[:3] != ['FILE "disc.bin" BINARY', "  TRACK 01 MODE2/2352", "    INDEX 01 00:00:00"]:
        raise ValueError("unexpected mkpsxiso data track")
    # Split at INDEX 00 so the 150 pregap sectors belong to the following track.
    starts = [0]
    if len(lines) != 3 * len(TRACKS) or image.stat().st_size % SECTOR:
        raise ValueError("unexpected disc size or track count")
    for n in TRACKS[1:]:
        i = (n - 1) * 3
        start = index_sector(lines[i + 1], 0)
        if lines[i].strip() != f"TRACK {n:02} AUDIO" or index_sector(lines[i + 2], 1) != start + 150:
            raise ValueError(f"unexpected audio track {n}")
        starts.append(start)
    starts.append(image.stat().st_size // SECTOR)
    output.mkdir(parents=True, exist_ok=True)
    with image.open("rb") as disc:
        for n in TRACKS:
            length = (starts[n] - starts[n - 1]) * SECTOR
            if length <= 0:
                raise ValueError(f"invalid track {n} length")
            track = output / track_name(BUILD, n)
            with track.open("wb") as dest:
                remaining = length
                while remaining:
                    chunk = disc.read(min(remaining, 1024 * 1024))
                    if not chunk:
                        raise ValueError(f"truncated track {n}")
                    dest.write(chunk)
                    remaining -= len(chunk)
    cue = output / f"{BUILD}.cue"
    cue.write_text(split_cue(BUILD), encoding="ascii", newline="\r\n")
    return cue


def build(output: Path) -> Path:
    work = ROOT / "work"
    work.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        folder = Path(tmp)
        extract(folder)
        repack_archives(folder / "tree")
        return pack_disc(folder, output)


if __name__ == "__main__":
    print(build(ROOT / "build"))
