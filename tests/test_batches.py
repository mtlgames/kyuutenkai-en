"""Batch files keep one row per id, and line breaks survive split, check, merge, overflow and fix."""
from pathlib import Path
import json
import shutil
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import batches

MULTILINE_JP = {"BIO_SWORD", "BIO_YUKI", "BIO_MIDO", "ST1_4", "AUD_POINTHZ"}
# The open lines of docs/polish.md when this broke: one Japanese line with two of English, and a multi-line pair.
POLISH = {
    "ST2_2": "Check color reproduction, display area, convergence,\n"
             "roundness of circles, horizontal resolution and sound.",
    "BIO_SWORD": "Swordsman SwordShield\n256 and 15 years old (male)\nAn ill-fated genius swordsman. As he\n"
                 "sealed the Demon King 256 years ago,\nthey struck each other down. He was\n"
                 "cursed never to age. Bored stiff, he\nlay in cryosleep under the castle\n"
                 "until they rudely woke him for this.",
}


def physical_rows(path):
    return path.read_text(encoding="utf-8").removesuffix("\n").split("\n")


def script_english(root):
    return {e["id"]: e["en"] for p in (root / "script").glob("*.json") for e in json.loads(p.read_text(encoding="utf-8"))}


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """A copy of the script the batch tool works on instead of this repo's."""
    shutil.copytree(ROOT / "script", tmp_path / "script")
    monkeypatch.setattr(batches, "ROOT", tmp_path)
    monkeypatch.setattr(batches, "SCRIPT", tmp_path / "script")
    monkeypatch.setattr(batches, "TL", tmp_path / "work/tl")
    return tmp_path


@pytest.fixture
def queued(repo):
    """Every entry untranslated and split into batches. Returns the English to hand back."""
    english = script_english(repo)
    for path in (repo / "script").glob("*.json"):
        doc = json.loads(path.read_text(encoding="utf-8"))
        for e in doc:
            e["en"] = ""
        path.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
    batches.main(["split"])
    return english


@pytest.mark.parametrize("text", ["", "a\nb", "a\\nb", "\\", "\\\n", "a\tb\r\nc", "\\\\n\n\n", "x\u2028y\x85z\x0b"])
def test_cells_round_trip(text, tmp_path):
    path = tmp_path / "cells.tsv"
    path.write_text(batches.tsv_row("id", text, "end") + "\n", encoding="utf-8", newline="\n")
    assert batches.read_tsv(path) == [["id", text, "end"]]


def test_split_writes_one_row_per_id(queued):
    entries, seen = batches.index(), []
    assert MULTILINE_JP == {k for k, e in entries.items() if "\n" in e["jp"]}
    for path in batches.existing():
        rows = batches.read_tsv(path)
        assert len(physical_rows(path)) == len(rows)
        assert all(len(r) == 5 and r[4] == entries[r[0]]["jp"] for r in rows)
        seen += [r[0] for r in rows]
    assert len(seen) == len(set(seen)) and set(seen) == set(entries)


@pytest.mark.parametrize("form", ["tsv", "json"])
def test_named_batches_check_and_merge(queued, repo, form):
    names = [p.stem for p in batches.existing()]
    assert len(names) > 1
    for name in names:
        ids = [r[0] for r in batches.read_tsv(batches.TL / f"{name}.tsv")]
        if form == "tsv":
            out = "".join(batches.tsv_row(i, queued[i]) + "\n" for i in ids)
        else:
            out = json.dumps({i: queued[i] for i in ids}, ensure_ascii=False)
        (batches.TL / f"{name}.out.{form}").write_text(out, encoding="utf-8", newline="\n")
        assert batches.main(["check", name]) == 0
    assert batches.main(["merge", *names]) == 0
    assert script_english(repo) == queued
    assert sum("\n" in en for en in queued.values()) >= 39


def test_check_still_reports_a_missing_id(queued):
    name = batches.existing()[0].stem
    ids = [r[0] for r in batches.read_tsv(batches.TL / f"{name}.tsv")]
    out = "".join(batches.tsv_row(i, queued[i]) + "\n" for i in ids[1:])
    (batches.TL / f"{name}.out.tsv").write_text(out, encoding="utf-8", newline="\n")
    assert batches.main(["check", name]) == 1


@pytest.mark.parametrize("key", sorted(POLISH))
def test_multiline_fix(repo, key):
    before = script_english(repo)
    # As typed by hand in a fix file: a backslash and an n for each line break.
    (repo / "fix.tsv").write_text(key + "\t" + POLISH[key].replace("\n", "\\n") + "\n", encoding="utf-8", newline="\n")
    assert batches.main(["fix", "fix.tsv", "--dry", "--since", "none"]) == 0
    assert script_english(repo) == before
    assert batches.main(["fix", "fix.tsv", "--since", "none"]) == 0
    assert script_english(repo) == {**before, key: POLISH[key]}


def test_overflow_writes_one_row_per_line_over_its_box(repo):
    entries = batches.index()
    wide = "W" * 200 + "\nshort"
    batches.overflow(repo / "over.tsv", [("BIO_SWORD", wide), ("ST2_2", entries["ST2_2"]["en"])], entries)
    rows = batches.read_tsv(repo / "over.tsv")
    assert len(physical_rows(repo / "over.tsv")) == len(rows) == 1
    assert (rows[0][0], rows[0][3], rows[0][4]) == ("BIO_SWORD", entries["BIO_SWORD"]["jp"], wide)


def test_fit_takes_the_batch_form(capsys):
    text = batches.index()["ST2_2"]["en"]
    assert batches.main(["fit", text.replace("\n", "\\n"), "--id", "ST2_2"]) == 0
    assert text.split("\n")[1] in capsys.readouterr().out
