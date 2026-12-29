"""The English build writes only where it means to: in the files (archive leaves, listed EXE bytes) and on the disc."""

import hashlib
import struct
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import extract  # noqa: E402
import gfx  # noqa: E402
import insert  # noqa: E402
import pac  # noqa: E402
import romdiff  # noqa: E402
import sprites  # noqa: E402

SECTOR = 2352


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    """(original tree, English tree, directory of the English disc)."""
    original, english = tmp_path_factory.mktemp("original"), tmp_path_factory.mktemp("english")
    build.extract(original)
    build.extract(english)
    build.repack_archives(english / "tree")
    build.translate(english / "tree")
    build.pack_disc(english, english)
    return original / "tree", english / "tree", english


def files(tree):
    return {p.relative_to(tree).as_posix(): p for p in tree.rglob("*") if p.is_file()}


def changed(built):
    old, new = files(built[0]), files(built[1])
    assert old.keys() == new.keys()
    return {name for name in old if old[name].read_bytes() != new[name].read_bytes()}


def exe_ranges(name, data):
    """The bytes of an EXE the build may write."""
    ranges = []
    for base in pac.EMBEDDED.get(name, ()):
        ranges.append(range(base, pac.unpack(data, base)[1]))
    if name in insert.PAD:
        pool, xref = insert.PAD[name]
        ranges.append(range(pool, pool + 96))
        ranges.extend(range(xref + 48 * i, xref + 48 * i + 2) for i in range(3))
        ptr = extract.TITLE_PTRS[name]
        ranges.append(range(ptr - 8, ptr + 4))
        twin = name == "Q10.EXE"
        for site, distance, _, _ in sprites.code_patches():
            pos = site + distance * twin - sprites.LOAD
            ranges.append(range(pos, pos + 2))
    return ranges


def test_only_listed_exe_bytes_change(built):
    old_tree, new_tree, _ = built
    exes = [n for n in changed(built) if n.endswith(".EXE")]
    assert sorted(exes) == ["Q10/CRT.EXE", "Q10/OPEN.EXE", "Q10/Q10.EXE"]
    for name in exes:
        old, new = (old_tree / name).read_bytes(), (new_tree / name).read_bytes()
        assert len(old) == len(new)
        errors, _ = romdiff.check(old, new, exe_ranges(name.split("/")[1], old), [])
        assert not errors, (name, errors[:10])


def test_only_listed_archive_entries_change(built):
    old_tree, new_tree, _ = built
    listed = {e["asset"] for e in gfx.entries()} | set(gfx.BALLS[1:])
    archives = [(n, (0,)) for n in changed(built) if n.endswith(".PAC")]
    archives += [(f"Q10/{n}", bases) for n, bases in pac.EMBEDDED.items()]
    assert any(n.endswith(".PAC") for n, _ in archives)
    for name, bases in archives:
        old, new = (old_tree / name).read_bytes(), (new_tree / name).read_bytes()
        assert len(old) == len(new)
        for base in bases:
            before, end = pac.unpack(old, base)
            after, new_end = pac.unpack(new, base)
            assert new_end <= end and [e.name for e in before] == [e.name for e in after], name
            for a, b in zip(before, after):
                assert (a.timestamp, a.asset_type, a.vram) == (b.timestamp, b.asset_type, b.vram), (name, a.name)
                assert len(a.data) == len(b.data), (name, a.name)
                assert a.data == b.data or a.name in listed or a.name.endswith(".tdb"), (name, a.name)
            if name.endswith(".PAC"):
                assert new[end:] == old[end:], name


def extents(track: bytes):
    """{path: (first sector, sectors)} from the ISO 9660 directories of a Mode 2 track."""
    def user(sector):
        return track[sector * SECTOR + 24:sector * SECTOR + 24 + 2048]

    out = {}

    def walk(record, path):
        lba, size = struct.unpack_from("<I4xI", record, 2)
        data = b"".join(user(lba + i) for i in range((size + 2047) // 2048))
        pos = 0
        while pos < len(data):
            length = data[pos]
            if not length:  # records don't cross sectors
                pos = (pos // 2048 + 1) * 2048
                continue
            entry = data[pos:pos + length]
            name = entry[33:33 + entry[32]]
            if name not in (b"\0", b"\1"):
                child = path + name.decode("ascii").split(";")[0]
                if entry[25] & 2:
                    walk(entry, child + "/")
                else:
                    first, bytes_ = struct.unpack_from("<I4xI", entry, 2)
                    out[child] = first, (bytes_ + 2047) // 2048
            pos += length

    walk(user(16)[156:190], "")
    return out


def test_disc_changes_stay_in_the_changed_files(built):
    rows = (ROOT / "rom.sha1").read_text(encoding="utf-8").splitlines()
    tracks = [row.split(None, 1) for row in rows if row.strip() and not row.startswith("#")]
    assert len(tracks) == 24
    for expected, name in tracks:
        path = built[2] / Path(name).name.replace("Kyuutenkai (Japan)", "kyuutenkai_en")
        if "(Track 01)" not in path.name:
            with path.open("rb") as f:
                assert hashlib.file_digest(f, "sha1").hexdigest() == expected, path.name
            continue
        old = (ROOT / "rom" / Path(name).name).read_bytes()
        new = path.read_bytes()
        assert len(old) == len(new)
        where = extents(old)
        assert where == extents(new)
        allowed = [range(first * SECTOR, (first + count) * SECTOR)
                   for first, count in (where[n] for n in changed(built))]
        errors, _ = romdiff.check(old, new, allowed, [])
        assert not errors, errors[:10]
