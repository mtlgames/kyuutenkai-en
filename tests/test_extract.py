"""Check the translation sources against a fresh extraction of the Japanese disc."""

import json
import re
import struct
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import extract  # noqa: E402


@pytest.fixture(scope="module")
def tree(tmp_path_factory):
    folder = tmp_path_factory.mktemp("original")
    build.extract(folder)
    return folder / "tree"


@pytest.fixture(scope="module")
def items(tree):
    return list(extract.entries(tree))


def test_save_title_roundtrip(tree):
    source, = extract.save_title(tree)
    saved, = json.loads((ROOT / "script/save_title.json").read_text(encoding="utf-8"))
    # Translation, status and editorial notes may change without changing the source.
    for key in ("id", "slots", "jp", "box", "max"):
        assert saved[key] == source[key]
    assert isinstance(saved["en"], str)
    assert saved["jp"] == "球転界"
    assert len(saved["slots"]) == 2
    for slot in saved["slots"]:
        exe = (tree / slot["file"]).read_bytes()
        offset, ptr = slot["offset"], slot["ptr"]
        original = exe[offset:ptr]
        decoded, used = extract.JP.decode(original)
        assert decoded == saved["jp"] + "{end}"
        assert used == 7
        assert extract.JP.encode(decoded) == original[:used]
        assert extract.JP.encode(decoded).ljust(slot["size"], b"\0") == original

        # Check for alternate and interior pointers at any byte alignment.
        refs = [(addr, m.start()) for addr in range(offset, ptr)
                for m in re.finditer(re.escape(struct.pack("<I", 0x8001B800 + addr)), exe)]
        assert refs == [(offset, ptr)]


def test_executable_text_ranges(tree):
    # Three or more consecutive double-byte SJIS characters, optional newline, NUL.
    # Compare offsets and complete bytes independently of the pointer walk.
    strings = re.compile(rb"(?:[\x81-\x84\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]){3,}\n?\0")
    exes = list(tree.rglob("*.EXE"))
    assert len(exes) == 5
    found = {(p.name, m.start()): m.group() for p in exes for m in strings.finditer(p.read_bytes())}
    title = "球転界\0".encode("shift_jis")
    assert found == {
        ("OPEN.EXE", 0x47DC4): title,
        ("Q10.EXE", 0xB3A2C): title,
        ("Q10.EXE", 0x236B4): "アークタンジェントオーバーフロー\n\0".encode("shift_jis"),
    }


def test_unterminated_and_embedded_text(tree, items):
    # Sweep without masking archives, graphics or already extracted ranges.
    # Background pixel runs can also match the byte pattern for four kana.
    blocks = [(p.name, p.read_bytes()) for p in tree.rglob("*.EXE")]
    blocks.extend((item.name, item.data) for _, item in items)
    names = ("球転界 ソード・シールド ソードシールド 結城となえ 結城かなえ ミドらん ミドらす "
             "魔王ボールビン フリッパー３世 ハーピー ウサ子 サキュバス サタン フリッパーフィールド")
    pattern = re.compile(b"|".join(re.escape(s.encode("shift_jis")) for s in names.split()))
    hits = [(name, m.start()) for name, data in blocks for m in pattern.finditer(data)]
    assert sorted(hits) == [("OPEN.EXE", 0x47DC4), ("Q10.EXE", 0xB3A2C)]

    kana = re.compile(rb"(?:\x82[\x9f-\xf1]|\x83[\x40-\x7e\x80-\x96]|\x81\x5b){4,}")
    backgrounds = {"bs4b1_1.psp", "bs3b1_1.psp", "op_bg1.psp", "ed_bg.psp", "rnk_bg.psp"}
    matches = [(name, m.start()) for name, data in blocks for m in kana.finditer(data)]
    assert [(name, pos) for name, pos in matches if name not in backgrounds] == [
        ("Q10.EXE", 0x236B4),  # debug printf only
    ]


def test_graphics_inventory(items):
    assert len(items) == 301
    assert len({location for location, _ in items}) == 301
    expected = (ROOT / "docs/re/graphics.tsv").read_text(encoding="utf-8")
    assert extract.inventory(items) == expected
    rows = [line.split("\t") for line in expected.splitlines()[1:]]
    assert len({row[1] for row in rows}) == 50
    assert len(rows) == 51
    assert sum(len(row[-1].split()) for row in rows) == 60
