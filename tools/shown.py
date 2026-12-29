"""Find every English line in the QA tour's frames, to the pixel, and write the coverage and box evidence.

    python -X utf8 tools/shown.py [--record] [--only ID,ID]

An entry of script/graphics.json counts as shown in a frame when all its ink sits there at one position: each palette
index in a single colour, and no neighbour of the ink in an ink colour. So a cut, covered, garbled or re-coloured
letter fails the match. A hit inside a longer line's hit doesn't count ("Load" in "Loading data from").
Reads the frames of tools/tour.py and writes
  work/qa/strings.tsv, work/qa/cover/<tour id>/log.txt    for textcover.py and qa_gate.py --cover
  work/qa/final_text.tsv                                  id, group, jp, en, for boxes.py and qa_gate.py --export
  docs/boxes_en.tsv                                       cell, widest line, proof frame and position (--record)
Exit 1 if a line is missing, unless docs/text_unshown.tsv gives a reason, if a waived line does show, or if
docs/boxes_en.tsv is out of date.
"""
import argparse
import json
import re
import shutil
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

import build
import extract
import gfx
import insert
import tour
from debug.save import find_save_block

ROOT = Path(__file__).resolve().parents[1]
QA = ROOT / "work/qa"
BOXES = ROOT / "docs/boxes_en.tsv"
WAIVED = ROOT / "docs/text_unshown.tsv"
TITLE = "save_title"
TITLE_RUNS = ("memcard_new", "name_saving")  # OPEN.EXE and Q10.EXE each write the title to a card
# Tour rows that can show a sheet. The first row in the table with a match becomes the proof.
WHERE = {
    "memory.psp": "memcard|pause_save|load_game", "rnkfnt.psp": "password|name_|ranking", "op_etc.psp": "title|load_game",
    "rnkwin.psp": "ranking", "paswin.psp": "password", "nentry.psp": "name_|campaign",
    "wfont_1.psp": "q10_|charsel|pause|name_|campaign", "menu.psp": "bonus", "chrsel.psp": "charsel",
    "boss_1.psp": "boss1_card", "boss_2.psp": "boss2_card", "boss_3.psp": "boss3_card", "boss_4.psp": "boss4_card",
    "lastbs.psp": "boss5_card", "bswin.psp": "boss_", "opfont.psp": "open_story", "chrdm1.psp": "bio_sword",
    "chrdm2.psp": "bio_yuki", "chrdm3.psp": "bio_mido", "edfont.psp": "end_story", "edstf0.psp": "credits1",
    "edstf1.psp": "credits2", "ednext.psp": "epilogue", "fontdata.psp": "stamps", "selct_01.tim": "crt_select",
    "start_01.tim": "crt_start1", "start_02.tim": "crt_start2", "start_03.tim": "crt_start3",
    "check_09.tim": "crt_audio", "title_mn.tim": "crt_title_menu",
    **{f"title_{i:02}.tim": f"title_card{i:02}" for i in range(1, 13)},
}


def sheets():
    """{name: English image} drawn on the original disc's textures. tests/test_writes.py ties them to the built disc."""
    with tempfile.TemporaryDirectory(dir=ROOT / "work") as tmp:
        build.extract(Path(tmp))
        items = {item.name: item for _, item in extract.entries(Path(tmp) / "tree")}
        plates = insert.pixels(items["rnkwin.psp"])
        out = {}
        for name in {e["asset"] for e in gfx.entries()}:
            out[name] = insert.pixels(items[name])
            gfx.render(name, out[name], plates)
        return out


def pattern(e, sheet):
    """([pixel lists of each ink index], ring pixels, (width, height)), coordinates from the ink box."""
    x, y, w, h = e["rect"]
    cell = np.array(sheet.crop((x, y, x + w, y + h)))
    seam = None
    if e["ink"] == "rainbow":  # the boss titles turn: the 256 px sheet is a quad, and its two triangles meet at x = 128
        seam = 128 - x  # with one extra column, a copy of either neighbour
        cell = np.insert(cell, seam, cell[:, seam], axis=1)
    if e["bg"] == "row":
        ink = cell == e["ink"]
    else:
        ink = cell != e["bg"]
        if e["outline"] is not None:
            ink &= cell != e["outline"]
    ys, xs = np.nonzero(ink)
    box = np.s_[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    cell, ink = cell[box], ink[box]
    padded = np.pad(ink, 1)
    near = np.zeros_like(ink)
    for dy in (0, 1, 2):
        for dx in (0, 1, 2):
            near |= padded[dy:dy + ink.shape[0], dx:dx + ink.shape[1]]
    used = np.arange(ink.shape[1]) != (-1 if seam is None else seam - xs.min())
    groups = [np.argwhere(ink & used & (cell == index)) for index in np.unique(cell[ink])]
    return sorted(groups, key=len, reverse=True), np.argwhere(near & ~ink & used), ink.shape[::-1]


def find(frame, found):
    """Screen position of the ink box, or None."""
    groups, ring, (w, h) = found
    rows, cols = frame.shape[0] - h + 1, frame.shape[1] - w + 1
    if rows < 1 or cols < 1:
        return None

    def at(p):
        return frame[p[0]:p[0] + rows, p[1]:p[1] + cols]

    main = groups[0]
    samples = main[np.linspace(0, len(main) - 1, min(24, len(main))).astype(int)]
    ok = np.ones((rows, cols), bool)
    for p in samples[1:]:
        ok &= at(p) == at(samples[0])
    for p in ring[np.linspace(0, len(ring) - 1, min(12, len(ring))).astype(int)]:
        ok &= at(p) != at(samples[0])
    for y, x in np.argwhere(ok):
        colours = set()
        for group in groups:
            values = frame[group[:, 0] + y, group[:, 1] + x]
            if (values != values[0]).any():
                break
            colours.add(int(values[0]))
        else:
            if not np.isin(frame[ring[:, 0] + y, ring[:, 1] + x], list(colours)).any():
                return int(x), int(y)
    return None


def load(path):
    rgb = np.array(Image.open(path).convert("RGB")).astype(np.int32)
    return rgb[..., 0] << 16 | rgb[..., 1] << 8 | rgb[..., 2]


def in_frame(path, patterns):
    """{id: position} of the lines a frame shows."""
    frame = load(path)
    hits = {key: xy for key, found in patterns.items() if (xy := find(frame, found))}

    def inside(a, b):
        (ax, ay), (aw, ah) = hits[a], patterns[a][2]
        (bx, by), (bw, bh) = hits[b], patterns[b][2]
        return aw < bw and ax >= bx and ay >= by and ax + aw <= bx + bw and ay + ah <= by + bh

    return {a: hits[a] for a in hits if not any(inside(a, b) for b in hits)}


def in_run(name, shots, patterns):
    """{id: (tour id, frame, position)} at each line's first frame."""
    out = {}
    for n in shots:
        path = tour.shot(name, n)
        if not path.exists():
            raise FileNotFoundError(f"{path}: run tools/tour.py")
        for key, xy in in_frame(path, patterns).items():
            out.setdefault(key, (name, n, xy))
    return out


def title_shown(text):
    """The card title both modules wrote, read back from the memory cards."""
    want = insert.encode_title(text)
    for run in TITLE_RUNS:
        card = (tour.OUT[False] / "run" / run / "memcard1.mcd").read_bytes()
        _, at = find_save_block(card)
        if card[at + 4:at + 4 + len(want)] != want:
            raise ValueError(f"{run}: wrong save title on the card")
    return TITLE_RUNS


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--record", action="store_true", help="write docs/boxes_en.tsv")
    parser.add_argument("--only", help="comma-separated ids: just say where they show")
    args = parser.parse_args()
    entries = [e for e in gfx.entries() if not args.only or e["id"] in args.only.split(",")]
    drawn = sheets()
    patterns = {e["id"]: pattern(e, drawn[e["asset"]]) for e in entries}
    hits = {e["id"]: [] for e in entries}
    with ProcessPoolExecutor(4) as pool:
        jobs = []
        for name, row in tour.rows().items():
            here = {e["id"]: patterns[e["id"]] for e in entries if re.search(WHERE[e["asset"]], name)}
            if here:
                jobs.append(pool.submit(in_run, name, row["shots"], here))
        for job in jobs:
            for key, hit in job.result().items():
                hits[key].append(hit)
    if args.only:
        for key, found in hits.items():
            print(key, *found or ["not shown"])
        return 0
    waived = {r[0] for r in tour.table(WAIVED)} if WAIVED.exists() else set()
    missing = [key for key, found in hits.items() if not found]
    title, = json.loads((ROOT / "script/save_title.json").read_text(encoding="utf-8"))
    shown = {name: [] for name in tour.rows()}
    for key, found in hits.items():
        for name, *_ in found:
            shown[name].append(key)
    for name in title_shown(title["en"]):
        shown[name].append(TITLE)
    ids = [TITLE] + [e["id"] for e in entries]
    (QA / "strings.tsv").write_text("".join(f"{key}\t{i:X}\n" for i, key in enumerate(ids, 1)), encoding="utf-8",
                                    newline="\n")
    shutil.rmtree(QA / "cover", ignore_errors=True)
    for name, keys in shown.items():
        (QA / "cover" / name).mkdir(parents=True)
        (QA / "cover" / name / "log.txt").write_text("".join(f"TEXT {ids.index(k) + 1:X}\n" for k in keys),
                                                    encoding="utf-8", newline="\n")
    text = ["#id\tgroup\tjp\ten", f"{TITLE}\t{TITLE}\t{title['jp']}\t{title['en']}"]
    boxes = ["#group\twrap\tline_max\tshot\tnote",
             f"{TITLE}\tnone\t62\twork/qa/marker/save_title/final.png\t31 full-width letters; read back from both cards"]
    for e in entries:
        key = e["id"]
        if not hits[key]:
            continue  # its reason is in text_unshown.tsv
        text.append("\t".join((key, key, *(e[k].replace("\n", "\\n") for k in ("jp", "en")))))
        name, n, (x, y) = hits[key][0]
        u, v, w, h = e["rect"]
        wide = max(gfx.line_width(e["font"], t, e.get("gap")) for t in e["en"].split("\n"))
        boxes.append(f"{key}\tpx\t{gfx.max_width(e)}\t{tour.shot(name, n).relative_to(ROOT).as_posix()}\t"
                     f"{e['asset']} u={u} v={v} {w}x{h}, widest line {wide} px, ink at {x},{y}")
    (QA / "final_text.tsv").write_text("\n".join(text) + "\n", encoding="utf-8", newline="\n")
    boxes = "\n".join(boxes) + "\n"
    print(f"{len(entries) - len(missing)}/{len(entries)} lines found in the tour, and the save title on both cards")
    failed = False
    for problem, keys in (("not shown", set(missing) - waived), ("waived but shown", waived - set(missing))):
        if keys:
            print(f"{problem}: {' '.join(sorted(keys))}")
            failed = True
    if args.record:
        BOXES.write_text(boxes, encoding="utf-8", newline="\n")
    elif not BOXES.exists() or BOXES.read_text(encoding="utf-8") != boxes:
        print("docs/boxes_en.tsv is out of date: check the new positions, then run with --record")
        failed = True
    return int(failed)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
