"""Phase 0 check: the skill's doctor with --guard, and a smoke boot of the original disc, at the same time.

`python -X utf8 tools/doctor_check.py`: no shell substitution in the command, so any harness can run it.
Exit 1 if either fails.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
from skill import SCRIPTS  # noqa: E402

PY = [sys.executable, "-X", "utf8"]
JOBS = {
    "doctor": [*PY, str(Path(SCRIPTS) / "doctor.py"), str(ROOT), "--guard"],
    "smoke": [*PY, str(Path(SCRIPTS) / "emu.py"), "rom/Kyuutenkai (Japan).cue", "--out", "work/qa/smoke_jp",
              "--route", "tools/routes/boot.txt", "--smoke"],
}


def main():
    # stdin=DEVNULL: a harness may start us with an invalid stdin handle, which makes emu.py's Popen fail (WinError 6)
    running = {name: subprocess.Popen(cmd, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                      stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
               for name, cmd in JOBS.items()}
    failed = []
    for name, process in running.items():
        output = process.communicate()[0]
        print(f"== {name} (exit {process.returncode})\n{output}", end="", flush=True)
        if process.returncode:
            failed.append(name)
    print("doctor_check: " + (f"FAILED ({', '.join(failed)})" if failed else "ok"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
