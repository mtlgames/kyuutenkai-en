"""Rebuild independently of build/ and verify every split track and CUE index."""

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402


def test_identity(tmp_path):
    cue = build.build(tmp_path)
    original = build.ORIGINAL.read_text(encoding="ascii")
    assert cue.name == "kyuutenkai_en.cue"
    assert cue.read_text(encoding="ascii") == original.replace("Kyuutenkai (Japan)", "kyuutenkai_en")

    rows = (ROOT / "rom.sha1").read_text(encoding="utf-8").splitlines()
    tracks = [row.split(None, 1) for row in rows if row.strip() and not row.startswith("#")]
    assert len(tracks) == 24
    for expected, name in tracks:
        path = tmp_path / Path(name).name.replace("Kyuutenkai (Japan)", "kyuutenkai_en")
        with path.open("rb") as f:
            assert hashlib.file_digest(f, "sha1").hexdigest() == expected, path.name


def test_packs_edited_tree(tmp_path):
    # A pristine-tree path in layout.xml would still pass the identity test.
    build.extract(tmp_path)
    exe = tmp_path / "tree/Q10/OPEN.EXE"
    marker = b"KYUUTENKAI_IDENTITY_PATH_TEST"
    with exe.open("r+b") as f:
        f.seek(0x800)
        f.write(marker)
    build.pack_disc(tmp_path, tmp_path)
    track = tmp_path / "kyuutenkai_en (Track 01).bin"
    assert track.read_bytes().count(marker) == 1
