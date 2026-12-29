"""QA tour: cold-boot every row of tools/debug/tour.tsv, shoot it, and make one contact sheet per screen group.

    python -X utf8 tools/tour.py [ID ...] [--jp] [--jobs 4]

The English disc goes to work/qa/tour, the original (--jp) to work/qa/tour_jp under the same ids. Sheets are
<id>.png (two frames each, then <id>_2.png), raw frames are in run/<id>/. A run is skipped while its disc, table row,
memory card and scripts are unchanged, so an interrupted tour goes on where it stopped. A run fails unless its scene's
RAM flag (tools/debug/scenes.tsv) held and every frame was shot.
"""
import argparse
import hashlib
import subprocess
import sys
from functools import cache
from pathlib import Path

import build
from skill import SCRIPTS

sys.path.append(SCRIPTS)
from pool import run_cmd, run_pool

ROOT = Path(__file__).resolve().parents[1]
DEBUG = ROOT / "tools/debug"
OUT = {False: ROOT / "work/qa/tour", True: ROOT / "work/qa/tour_jp"}
CUE = {False: ROOT / "build" / f"{build.BUILD}.cue", True: build.ORIGINAL}
SHEET = 2  # frames per sheet
HALVES = ("0,0,640,260", "0,220,640,260")  # of a 640x480 screen; they overlap by two lines of small print


def table(path):
    for line in path.read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            yield ["" if cell == "-" else cell for cell in line.split("\t")]


def frames(spec):
    out = []
    for part in filter(None, spec.split(",")):
        span, _, step = part.partition("/")
        lo, _, hi = span.partition("-")
        out += range(int(lo), int(hi or lo) + 1, int(step or 1))
    return out


@cache
def rows():
    flags = {scene: (*flag.split("="), int(limit)) for scene, flag, limit in table(DEBUG / "scenes.tsv")}
    out = {}
    for name, scene, card, options, route, review, probe in table(DEBUG / "tour.tsv"):
        out[name] = {"scene": scene, "card": card, "options": [o for o in options.split(";") if o],
                     "route": [s.split() for s in route.split(";") if s], "review": frames(review),
                     "shots": sorted({*frames(review), *frames(probe)}), "flag": flags.get(scene)}
        if scene and scene not in flags:
            raise ValueError(f"{name}: {scene} is not in scenes.tsv")
    return out


@cache
def digest(path):
    return hashlib.sha1(path.read_bytes()).hexdigest()


def scripts(row):
    force = any(option.startswith("T_FORCE") for option in row["options"])
    return [DEBUG / name for name in ("warp.lua", *(["force.lua"] if force else []), "tour.lua")]


def key(name, jp):
    row = rows()[name]
    parts = [repr(row), digest(CUE[jp].with_name(build.track_name(CUE[jp].stem, 1))), *map(digest, scripts(row))]
    if row["card"]:
        parts.append(digest(ROOT / "work/saves" / row["card"]))
    return hashlib.sha1("|".join(parts).encode()).hexdigest()


def shot(name, frame, jp=False):
    return OUT[jp] / "run" / name / f"t{frame:05}.png"


def play(name, jp):
    row = rows()[name]
    out = OUT[jp] / "run" / name
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.png"):
        old.unlink()
    lua = {"T_SHOTS": "{" + ",".join(map(str, row["shots"])) + "}",
           "T_ROUTE": "{" + ",".join(f'{{{n},"{keys}"}}' for n, keys in row["route"]) + "}"}
    limit = 400
    if row["scene"]:
        address, value, limit = row["flag"]
        lua.update(SCENE=f"'{row['scene']}'", SCENE_FLAG="0x" + address, SCENE_VAL="0x" + value)
    options = [f"{k}={v}" for k, v in lua.items()] + row["options"]
    cmd = [sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "emu.py"), str(CUE[jp]), "--out", str(out), "--debugger",
           "--frames", str(limit + row["shots"][-1] + 100), "--timeout", "600"]
    for script in scripts(row):
        cmd += ["--script", str(script)]
    for option in options:
        cmd += ["--var", option]
    if row["card"]:
        cmd += ["--sav", str(ROOT / "work/saves" / row["card"])]
    code = run_cmd(cmd, out / "emu.log", 600)
    log = (out / "log.txt").read_text(encoding="utf-8") if (out / "log.txt").exists() else ""
    if code == 0 and ("TOUR_DONE" not in log or row["scene"] and "SCENE_OK" not in log
                      or not all(shot(name, n, jp).exists() for n in row["shots"])):
        code = 1
    print(f"{'ok  ' if code == 0 else 'FAIL'} {name}", flush=True)
    return code


def sheets(name, jp):
    """Write the row's contact sheets from its review frames, at native size: vqa.py zooms them for the reviewer.

    The video tester's small print is lost when two 640 px screens stand side by side. Its sheets are half a screen
    each, English above original, so they need the original's frames: run the --jp tour first.
    """
    review = rows()[name]["review"]
    if name.startswith("crt_"):
        if jp:
            return
        pages = [([shot(name, n), shot(name, n, True)], ["--crop", half]) for n in review for half in HALVES]
        if missing := [str(path) for paths, _ in pages for path in paths if not path.exists()]:
            sys.exit(f"{missing[0]} is missing: run tools/tour.py --jp first")
    else:
        pages = [([shot(name, n, jp) for n in review[i:i + SHEET]], []) for i in range(0, len(review), SHEET)]
    for i, (paths, options) in enumerate(pages, 1):
        subprocess.run([sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "sheet.py"), *map(str, paths), "--cols", "1",
                        "--div", "1", *options, "--out", str(OUT[jp] / (f"{name}.png" if i == 1 else f"{name}_{i}.png"))],
                       check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("ids", nargs="*")
    parser.add_argument("--jp", action="store_true")
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    names = args.ids or list(rows())
    if unknown := set(names) - set(rows()):
        sys.exit(f"not in tour.tsv: {' '.join(sorted(unknown))}")
    print(f"disc {CUE[args.jp]}", flush=True)
    results = run_pool(names, lambda n: play(n, args.jp), workers=args.jobs, key=lambda n: key(n, args.jp),
                       marker=lambda n: OUT[args.jp] / "run" / n / "done", cost=lambda n: rows()[n]["shots"][-1])
    for name, result in results.items():
        if result == "ok" or result == "skipped" and rows()[name]["review"] and not (OUT[args.jp] / f"{name}.png").exists():
            sheets(name, args.jp)
    failed = [n for n, r in results.items() if r.startswith("FAIL")]
    print(f"tour: {len(names) - len(failed)}/{len(names)} ok" + (f", failed: {' '.join(failed)}" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
