"""The one-command check (the pre-commit hook runs it): the dump's hashes, the text lint and every test, among them
tests/test_writes.py (the build writes only allowed ranges).

    python -X utf8 tools/check.py [--polish]     --polish (phase 7): docs/polish.md has no open item

The steps, one per test file, don't depend on each other, so four run at a time. Exit 1 if any step fails.
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SLOW = ["tests/test_writes.py", "tests/test_english.py", "tests/test_identity.py"]  # started first
TESTS = sorted((path.relative_to(ROOT).as_posix() for path in (ROOT / "tests").rglob("test_*.py")),
               key=lambda name: (name not in SLOW, name))
STEPS = [["tools/check_rom.py"], *(["-m", "pytest", "-q", "-rs", name] for name in TESTS), ["tools/batches.py", "lint"]]


def run(step):
    return subprocess.run([sys.executable, "-X", "utf8", *step], cwd=ROOT, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                          errors="replace")


def main():
    failed = []
    with ThreadPoolExecutor(4) as pool:
        for step, result in zip(STEPS, pool.map(run, STEPS)):
            print("==", " ".join(step))
            print(result.stdout, end="", flush=True)
            if result.returncode:
                failed.append(" ".join(step))
    if "--polish" in sys.argv[1:] and "- [ ]" in (ROOT / "docs/polish.md").read_text(encoding="utf-8"):
        failed.append("open items in docs/polish.md")
    print("check: " + (f"FAILED ({'; '.join(failed)})" if failed else "ok"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
