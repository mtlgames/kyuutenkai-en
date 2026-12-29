"""Cold-boot the marker disc, prove the title and glyphs, run boxes.py."""
import argparse
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
import re
import subprocess
import sys

from PIL import Image, ImageFilter

import build
from debug.save import find_save_block
import insert
from lettering import stamp
import marker
from marker import QA, ROOT

STATES = QA / "states"
BOXES = ROOT / "docs/boxes.tsv"
TEXT = QA / "markers.tsv"
VIEWS = ("memory", "buttons", "extras", "stamps", "save_title")
PAGES = {"opening": [1850,2150,2450,2750,3050], "ending": [1250,1400,1700,1850,2150,2300]}
CREDITS = {"credits21_0": 72, "credits21_144": -80, "credits22_0": 88, "credits22_176": -110}
# Test each occurrence, even when several screens crop the same texture.
REUSE = {
    "open_memcard": "00 01 02 03 04 05 06 07 08 0B 0N 0Q 0U 0X",
    "open_memcard_save": "01 02 03 04 05 06 0A 0B 0C 0D 0H 0J 0P 0Q 0R 0S 0T 0U",
    "open_memcard_load": "00 01 02 03 04 05 06 0B 0C 0D 0H 0I 0J 0K 0L 0M 0U",
    "open_password": "10 12 13 14 15",
    "q10_gameover": "10 19",
}


def run(*args):
    subprocess.run([sys.executable, "-X", "utf8", "tools/skill.py", *map(str, args)],
                   cwd=ROOT, stdin=subprocess.DEVNULL, check=True)


def tour(cue):
    def boot(out, scene, frames, *args):
        run("emu.py", cue, "--out", QA/out, "--frames", frames, "--smoke",
            "--debugger", "--script", "tools/debug/warp.lua", "--var", f"SCENE='{scene}'", *args)

    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(run, "emu.py", cue, "--out", QA/"smoke",
                            "--route", "tools/routes/boot.txt", "--smoke"),
                pool.submit(run, "scene_states.py", "regen", "tools/debug/scenes.tsv",
                            "--rom", cue, "--warp", "tools/debug/warp.lua",
                            "--out", STATES, "--debugger", "--jobs", 2)]
        for v in VIEWS:
            jobs.append(pool.submit(boot, v, "open_memcard", 1500, "--script",
                                    "tools/debug/marker.lua", "--var", f"VIEW='{v}'"))
        for page, times in PAGES.items():
            scene = "open_story" if page == "opening" else "end_story"
            jobs.append(pool.submit(boot, page, scene, times[-1]+1,
                                    "--shots", ",".join(map(str, times))))
        for scene, y in CREDITS.items():
            jobs.append(pool.submit(boot, scene, "end_credits"+scene[8], 1250,
                                    "--var", f"CREDIT_Y={y}"))
        for i in range(1, 13):
            jobs.append(pool.submit(boot, f"card{i}", "crt_title_card", 2000, "--var", f"CRT_CARD={i}"))
        for job in jobs:
            job.result()
    for v in VIEWS:
        if "VIEW_SHOWN "+v not in (QA/v/"log.txt").read_text(encoding="utf-8"):
            raise ValueError(f"viewer not reached: {v}")
    print("Smoke, 44 cold boots, fragment viewers, story pages, credits and 12 CRT cards passed")


def proof(scene):
    for name, times in PAGES.items():
        if scene.startswith(name):
            return QA/name/f"f{times[int(scene[-1])-1]:06}.png"
    if scene in VIEWS or scene in CREDITS or scene.startswith("card"):
        return QA/scene/"final.png"
    return STATES/f"{scene}.png"


def check_title():
    # Cold OPEN writes a real card. Q10's game-over boot generates the
    # same SC header independently, with no preloaded save.
    card = (QA/"smoke/memcard1.mcd").read_bytes()
    _, off = find_save_block(card)
    header = b"SC\x13\x01"+insert.encode_title(marker.TITLE)
    if card[off:off+68] != header or card[off+68:off+96] != bytes(28):
        raise ValueError("bad card title, terminator or reserved bytes")
    for scene in ("open_memcard", "q10_gameover"):
        with (STATES/f"{scene}.sstate").open("rb") as state:
            if b"PCSX-Redux SaveState v5" not in state.read(39):
                raise ValueError("update RAM offset for new state format")
            state.seek(39+0x1A9E4)
            if state.read(68) != header:
                raise ValueError(f"{scene} did not build the full card title")
    print("Both SC headers and game-written card match the 62-byte title")


def locate(shot, mask):
    """Find actual glyph pixels, allowing for different palettes and scenery.

    Pick a distinctive scanline, then require every ink pixel on every
    row at that offset, including the last character and punctuation.
    """
    mask = mask.crop(mask.getbbox())
    w,h = mask.size
    raw = mask.tobytes()
    rows = [raw[i:i+w] for i in range(0,len(raw),w)]
    # Sky or table art can be exactly as bright as the foreground through
    # transparent gaps. Compare ink and its one-pixel boundary only.
    edge = mask.filter(ImageFilter.MaxFilter(3)).tobytes()
    checks = [int.from_bytes(edge[i:i+w], "little") for i in range(0,len(edge),w)]
    want = [int.from_bytes(line, "little") for line in rows]
    spans = [(y, m.start(), line[m.start():m.end()]) for y,line in enumerate(rows)
             for m in re.finditer(b"\x01+", edge[y*w:(y+1)*w])]
    row, offset, anchor = max(spans, key=lambda s: (s[2].count(b"\0\x01"),len(s[2])))
    src = shot.convert("L")
    data = src.tobytes()
    stride = src.width
    for count, colour in sorted(src.getcolors(), reverse=True):
        if count < raw.count(1):
            break
        bits = data.translate(bytes(int(i == colour) for i in range(256)))
        at = bits.find(anchor)
        while at >= 0:
            left = at % stride - offset
            top = at // stride - row
            if top >= 0 and top+h <= shot.height and left >= 0 and left+w <= stride:
                start = top*stride+left
                if all(int.from_bytes(bits[start+y*stride:start+y*stride+w], "little") & checks[y]
                       == want[y] for y in range(h)):
                    return left, top
            at = bits.find(anchor, at+1)
    return None


def measurements():
    record, = json.loads((ROOT/"script/save_title.json").read_text(encoding="utf-8"))
    if record["max"] != len(marker.TITLE)*2 or not marker.TITLE.startswith("["+record["id"]+"]"):
        raise ValueError("title marker must fill the header")
    title = Image.new("L", (31*8,16))
    for i,c in enumerate(marker.TITLE):
        stamp(title, (i*8,0,8,16), c, 1,0,1,2)
    yield record["id"], "save_title", record["jp"], marker.TITLE, 31, "save_title", title, "fullwidth SJIS, 62 bytes"
    for code, f, line in marker.labels():
        x,y,w,h = f.rect
        mask = Image.new("L", (w,h))
        stamp(mask, (0,0,w,h), line, 1,0,f.scale,min(f.scale*2,h//7))
        group = f.asset.split(".")[0]+"_"+code
        note = f"{f.asset} u={x} v={y} {w}x{h} pitch={6*f.scale}"
        yield code, group, "", line, f.cells, f.scene, mask, note
        for scene, codes in REUSE.items():
            if code in codes.split():
                yield code+"#"+scene, group+"_"+scene, "", line, f.cells, scene, mask, note


def measure():
    rows = ["#id\tgroup\tjp\ten"]
    boxes = ["#group\twrap\tline_max\tshot\tnote"]
    misses = []
    for code, group, jp, line, limit, scene, mask, note in measurements():
        path = proof(scene)
        with Image.open(path) as im:
            xy = locate(im, mask)
        if xy is None:
            misses.append(f"{scene}:{code}")
            continue
        rel = path.relative_to(ROOT).as_posix()
        rows.append(f"{code}\t{group}\t{jp}\t{line}")
        boxes.append(f"{group}\tnone\t{limit}\t{rel}\t{note} ink at {xy[0]},{xy[1]}")
    if misses:
        raise ValueError(f"{len(misses)} missing ink matches: {' '.join(misses)}")
    TEXT.write_text("\n".join(rows)+"\n", encoding="utf-8", newline="\n")
    return "\n".join(boxes)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", action="store_true", help="record freshly verified limits in docs/boxes.tsv")
    args = parser.parse_args()
    cue = marker.make()
    tour(cue)
    check_title()
    limits = measure()
    if args.record:
        BOXES.write_text(limits, encoding="utf-8", newline="\n")
    if BOXES.read_text(encoding="utf-8") != limits:
        raise ValueError("measurements differ from docs/boxes.tsv")
    run("boxes.py", TEXT, BOXES)
    print(f"Verified {len(limits.splitlines())-1} measured fields, boxes.py passed")
    track = cue.parent/build.track_name(build.BUILD,1)
    print("Marker Track 01 SHA-1", hashlib.sha1(track.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
