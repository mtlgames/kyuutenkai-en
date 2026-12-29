"""Phase 8 check: the English disc, played in the emulator, shows every line where it belongs and passed its review.

    python -X utf8 tools/qa_check.py          exit 1 unless everything below holds
    python -X utf8 tools/qa_check.py init     after a tour: hash its sheets for review, write the chunks to review

  build     build/ is what the current sources make
  smoke     a cold boot with a scripted route reaches the title screen
  tour      tools/tour.py: every row played on this disc, every scene of scenes.tsv among them (unchanged rows skip)
  shown     tools/shown.py: every line found in the tour's frames to the pixel; textcover.py and boxes.py on its output
  centred   inkbox.py on the text that belongs in the middle of its box
  verdicts  qa_gate.py: a current ok or fixed verdict from the independent reviewer on every sheet, no open polish item
"""
import hashlib
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import build
import tour

ROOT = Path(__file__).resolve().parents[1]
QA = ROOT / "work/qa"
TRACK = ROOT / "build" / build.track_name(build.BUILD, 1)
GATE = [str(QA / "manifest.tsv"), str(QA / "verdicts")]
CENTRED = ROOT / "tools/debug/centred.tsv"


def python(*args):
    result = subprocess.run([sys.executable, "-X", "utf8", *map(str, args)], cwd=ROOT, stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                            errors="replace")
    return result.returncode == 0, "\n".join(result.stdout.splitlines()[-25:])


def skill(*args):
    return python("tools/skill.py", *args)


def sha1(path):
    with open(path, "rb") as file:
        return hashlib.file_digest(file, "sha1").hexdigest()


def same_build():
    with tempfile.TemporaryDirectory(dir=ROOT / "work") as tmp:
        build.build(Path(tmp), english=True)
        fresh = sha1(Path(tmp) / TRACK.name)
    built = sha1(TRACK)
    return fresh == built, f"{TRACK.name} {built}" + ("" if fresh == built else f", the sources make {fresh}")


def smoke():
    return skill("emu.py", tour.CUE[False], "--out", QA / "smoke", "--route", "tools/routes/boot.txt", "--smoke")


def toured():
    scenes = {row[0] for row in tour.table(tour.DEBUG / "scenes.tsv")} - {row["scene"] for row in tour.rows().values()}
    if scenes:
        return False, f"scenes missing from tour.tsv: {' '.join(sorted(scenes))}"
    ok, text = python("tools/tour.py")
    return ok, text.splitlines()[-1]


def shown():
    """Needs the tour's frames."""
    parts = [python("tools/shown.py")]
    if parts[0][0]:
        parts += [skill("textcover.py", QA / "cover", QA / "strings.tsv", "--waive", "docs/text_unshown.tsv"),
                  skill("boxes.py", QA / "final_text.tsv", "docs/boxes_en.tsv")]
    return all(ok for ok, _ in parts), "\n".join(text for _, text in parts)


def centred():
    def one(row):
        name, frame, rects, *options = row
        ok, text = skill("inkbox.py", tour.shot(name, int(frame)), *rects.split(), *options[0].split())
        return ok, f"{name}: {text}"

    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(one, tour.table(CENTRED)))
    bad = [text for ok, text in results if not ok]
    return not bad, "\n".join(bad) or f"{len(results)} screens"


def verdicts():
    return skill("qa_gate.py", "check", *GATE, "--polish", "docs/polish.md")


def init():
    chunks = QA / "chunks"
    for args in (["init", GATE[0], tour.OUT[False], "--glob", "*.png", "--exclude", "run/*", "--build", TRACK],
                 ["todo", *GATE, "--size", "24", "--out-dir", chunks]):
        ok, text = skill("qa_gate.py", *args)
        print(text)
        if not ok:
            return 1
    return 0


def main():
    if sys.argv[1:] == ["init"]:
        return init()
    failed = []

    def report(name, result):
        ok, text = result
        print(f"== {name}: {'ok' if ok else 'FAILED'}\n{text}", flush=True)
        if not ok:
            failed.append(name)

    with ThreadPoolExecutor(4) as pool:
        first = {step.__name__: pool.submit(step) for step in (same_build, smoke, toured, verdicts)}
        for name, job in first.items():
            report(name, job.result())
        if "toured" not in failed:
            for name, job in {step.__name__: pool.submit(step) for step in (shown, centred)}.items():
                report(name, job.result())
    print("qa check: " + (f"FAILED ({', '.join(failed)})" if failed else "ok"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
