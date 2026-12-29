"""The English build writes only where it means to: in the files (archive leaves, logged EXE writes) and on the disc.

What may change is stated from the intended edits, never from what the build did change. The disc checks read the
files out of the packed track 01.
"""

import hashlib
import json
import struct
import sys
import unicodedata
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
EXES = {"Q10/CRT.EXE", "Q10/OPEN.EXE", "Q10/Q10.EXE"}
FORMATS = (b"PADinit%d\n\0", b"PADdr%d\n\0", b"PADstop%d\n\0")


def listed_entries():
    """Names of the archive entries the build redraws."""
    return {e["asset"] for e in gfx.entries()} | set(gfx.BALLS[1:])


def files(tree):
    return {p.relative_to(tree).as_posix(): p for p in tree.rglob("*") if p.is_file()}


def permitted_files(tree):
    """The files the intended edits touch: the three EXEs, and each PAC holding a redrawn or moved sprite."""
    listed = listed_entries()
    out = set(EXES)
    for path in (tree / "Q10").glob("*.PAC"):
        if any(item.name in listed or item.name.endswith(".tdb") and sprites.patch_records(item.data) != item.data
               for item in pac.unpack(path.read_bytes())[0]):
            out.add(f"Q10/{path.name}")
    return out


def tree_errors(original, english, override=()):
    """Files that changed but shouldn't have, or should have and didn't. override: {name: English bytes}."""
    old, new, override = files(original), files(english), dict(override)
    assert old.keys() == new.keys()
    changed = {n for n in old if old[n].read_bytes() != (override[n] if n in override else new[n].read_bytes())}
    permitted = permitted_files(original)
    return ([f"{n}: changed, not an intended edit" for n in sorted(changed - permitted)]
            + [f"{n}: intended edit missing" for n in sorted(permitted - changed)])


def extents(track: bytes):
    """{path: (first sector, bytes)} from the ISO 9660 directories of a Mode 2 track."""
    out = {}

    def walk(record, path):
        lba, size = struct.unpack_from("<I4xI", record, 2)
        data = user_data(track, lba, size)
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
                    out[child] = struct.unpack_from("<I4xI", entry, 2)
            pos += length

    walk(user_data(track, 16, 2048)[156:190], "")
    return out


def sectors(size):
    return (size + 2047) // 2048


def user_data(track, first, size):
    """The 2048-byte user areas of a Form 1 file, padding of the last sector included."""
    return b"".join(track[s * SECTOR + 24:s * SECTOR + 24 + 2048] for s in range(first, first + sectors(size)))


def disc_errors(old, new, tree, permitted):
    """The packed track holds the files of the validated tree, and differs only inside the permitted files."""
    assert len(old) == len(new)
    where = extents(old)
    if where != extents(new):
        return ["the ISO directories moved"]
    errors, allowed, checked = [], [], set()
    for name, (first, size) in where.items():
        if (first + sectors(size)) * SECTOR > len(old):
            continue  # CD audio, in tracks 02-24
        checked.add(name)
        before, after = user_data(old, first, size), user_data(new, first, size)
        if after[:size] != (tree / name).read_bytes() or after[size:] != before[size:]:
            errors.append(f"{name}: the packed file differs from the validated tree")
        heads = range(first * SECTOR, (first + sectors(size)) * SECTOR, SECTOR)
        if any(old[s:s + 24] != new[s:s + 24] for s in heads):
            errors.append(f"{name}: sector headers changed")
        if name in permitted:
            allowed.append(range(first * SECTOR, (first + sectors(size)) * SECTOR))
    assert permitted <= checked
    return errors + romdiff.check(old, new, allowed, [])[0]


def exe_errors(name, old, new, writes, title):
    """Every changed EXE byte is a logged write or inside an embedded archive, and the writes do their job."""
    exe = name.split("/")[1]
    archives = [range(base, pac.unpack(old, base)[1]) for base in pac.EMBEDDED.get(exe, ())]
    errors = romdiff.check(old, new, archives, writes)[0]
    if exe not in insert.PAD:
        return errors + ([f"{name}: unexpected writes"] if writes else [])
    load = struct.unpack_from("<I", old, 0x18)[0] - 0x800
    pool, xref = insert.PAD[exe]
    for i, fmt in enumerate(FORMATS):
        low, = struct.unpack_from("<H", new, xref + 48 * i)
        at = (((load + pool) & ~0xFFFF) | low) - load
        if new[at:at + len(fmt)] != fmt:
            errors.append(f"{name}: PAD printf {i} doesn't point at its format")
    ptr = extract.TITLE_PTRS[exe]
    slot = range(ptr - 8, ptr)
    target = struct.unpack_from("<I", new, ptr)[0] - load
    field = new[target:target + 64] if 0 <= target < len(new) else b""
    if target != pool + 32 or field != insert.encode_title(title):
        errors.append(f"{name}: title pointer gives {field.rstrip(bytes(1))!r}")
    elif unicodedata.normalize("NFKC", field.split(b"\0")[0].decode("shift_jis")) != title:
        errors.append(f"{name}: title field doesn't decode to {title!r}")
    if any(struct.pack("<I", load + addr) in new for addr in slot):
        errors.append(f"{name}: a pointer to the old title slot is left")
    if any(new[slot.start:slot.stop]) or "球転界".encode("shift_jis") in new:
        errors.append(f"{name}: Japanese title left")
    twin = exe == "Q10.EXE"
    stale = [site for site, distance, _, value in sprites.code_patches()
             if struct.unpack_from("<H", new, site + distance * twin - sprites.LOAD)[0] != value]
    if stale:
        errors.append(f"{name}: {len(stale)} sprite constants not written, first {stale[0]:08X}")
    return errors


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    """The original tree and track 01, the English tree and disc, its write log and title."""
    original, english = tmp_path_factory.mktemp("original"), tmp_path_factory.mktemp("english")
    build.extract(original)
    build.extract(english)
    build.repack_archives(english / "tree")
    writes = build.translate(english / "tree")
    build.pack_disc(english, english)
    title, = json.loads((ROOT / "script/save_title.json").read_text(encoding="utf-8"))
    return {
        "original": original / "tree", "tree": english / "tree", "disc": english,
        "old": (ROOT / "rom" / build.track_name("Kyuutenkai (Japan)", 1)).read_bytes(),
        "new": (english / build.track_name(build.BUILD, 1)).read_bytes(),
        "writes": writes, "title": title["en"],
    }


def packed(built, name):
    """A file as the English disc holds it."""
    first, size = extents(built["new"])[name]
    return user_data(built["new"], first, size)[:size]


def exe_check(built, name, data=None):
    return exe_errors(name, (built["original"] / name).read_bytes(), packed(built, name) if data is None else data,
                      built["writes"].get(name, []), built["title"])


def test_only_intended_files_change(built):
    assert not tree_errors(built["original"], built["tree"])


def test_an_edit_to_another_file_is_rejected(built):
    name = "Q10/BOSS.VB"
    data = bytearray((built["tree"] / name).read_bytes())
    data[0] ^= 1
    assert tree_errors(built["original"], built["tree"], {name: bytes(data)}) == [f"{name}: changed, not an intended edit"]


@pytest.mark.parametrize("name", sorted(EXES))
def test_only_logged_exe_bytes_change(built, name):
    errors = exe_check(built, name)
    assert not errors, errors[:10]


@pytest.mark.parametrize("name", sorted(insert.PAD))
def test_a_broken_title_pointer_is_rejected(built, name):
    ptr = extract.TITLE_PTRS[name]
    data = bytearray(packed(built, f"Q10/{name}"))
    data[ptr:ptr + 4] = (built["original"] / "Q10" / name).read_bytes()[ptr:ptr + 4]
    errors = exe_check(built, f"Q10/{name}", bytes(data))
    assert any("overwritten later" in e for e in errors) and any("title pointer gives" in e for e in errors)


def test_only_listed_archive_entries_change(built):
    """Each entry is the original's bytes, or exactly the redrawn sheet or moved sprite records."""
    listed = listed_entries()
    plates = insert.pixels(next(item for _, item in extract.entries(built["original"]) if item.name == "rnkwin.psp"))
    drawn = {}

    def intended(item):
        if item.name.endswith(".tdb"):
            return sprites.patch_records(item.data)
        if item.name not in listed:
            return item.data
        if (item.name, item.data) not in drawn:
            image = insert.pixels(item)
            gfx.render(item.name, image, plates)
            drawn[item.name, item.data] = insert.encode_pixels(item, image)
        return drawn[item.name, item.data]

    archives = [(n, (0,)) for n in permitted_files(built["original"]) if n.endswith(".PAC")]
    archives += [(f"Q10/{n}", bases) for n, bases in pac.EMBEDDED.items()]
    for name, bases in archives:
        old, new = (built["original"] / name).read_bytes(), packed(built, name)
        assert len(old) == len(new)
        for base in bases:
            before, end = pac.unpack(old, base)
            after, new_end = pac.unpack(new, base)
            assert new_end <= end and [e.name for e in before] == [e.name for e in after], name
            for a, b in zip(before, after):
                assert (a.timestamp, a.asset_type, a.vram) == (b.timestamp, b.asset_type, b.vram), (name, a.name)
                assert b.data == intended(a), (name, a.name)
            if old[base:end] != new[base:end]:
                assert not any(new[new_end:end]), name
            if name.endswith(".PAC"):
                assert new[end:] == old[end:], name


def test_disc_changes_stay_in_the_intended_files(built):
    errors = disc_errors(built["old"], built["new"], built["tree"], permitted_files(built["original"]))
    assert not errors, errors[:10]


def test_an_edit_made_only_on_the_disc_is_rejected(built):
    first, _ = extents(built["old"])["Q10/OPEN.EXE"]
    new = bytearray(built["new"])
    new[(first + 2) * SECTOR + 24] ^= 1
    errors = disc_errors(built["old"], bytes(new), built["tree"], permitted_files(built["original"]))
    assert errors == ["Q10/OPEN.EXE: the packed file differs from the validated tree"]


def test_audio_tracks_are_untouched(built):
    rows = (ROOT / "rom.sha1").read_text(encoding="utf-8").splitlines()
    tracks = [row.split(None, 1) for row in rows if row.strip() and not row.startswith("#")]
    assert len(tracks) == 24
    for expected, name in tracks:
        if "(Track 01)" in name:
            continue
        path = built["disc"] / Path(name).name.replace("Kyuutenkai (Japan)", build.BUILD)
        with path.open("rb") as f:
            assert hashlib.file_digest(f, "sha1").hexdigest() == expected, path.name
