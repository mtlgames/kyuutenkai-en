"""Phase 6 check: the text lint, the batch file and drawing tests, and a current approval from both independent reviews.

    python -X utf8 tools/translate_check.py            exit 1 unless everything below holds for the current script
    python -X utf8 tools/translate_check.py prompts    write the review prompts and re-hash what they review
    python -X utf8 tools/translate_check.py verdicts   turn the reports into verdicts (Minors go to docs/polish.md)

Between the last two, run each work/qa/review/NAME.prompt.md through the review agent into NAME.md, NAME being
"translation" (every line, docs/reviewer-brief.md) or a chapter (docs/story-reviewer-brief.md):
    python -X utf8 tools/skill.py review_agent.py codex --out work/qa/review/NAME.md < work/qa/review/NAME.prompt.md
A review goes stale when a line it covers changes. The prompts, reports and verdicts stay in work/.
"""
import subprocess
import sys
from pathlib import Path

import batches

ROOT = Path(__file__).resolve().parents[1]
STORY = ROOT / "work/qa/story"
WHOLE = ROOT / "work/qa/translation"
REVIEW = ROOT / "work/qa/review"
NOTE = """
Everything you need is in this prompt; run no commands. All text is drawn into fixed-size textures, so a suggestion
must stay about as long as the current line. Limits are listed as id: pixels per line x lines.
"""


def python(*args):
    return subprocess.run([sys.executable, "-X", "utf8", *map(str, args)], cwd=ROOT, stdin=subprocess.DEVNULL).returncode


def gate(*args):
    return python("tools/skill.py", "qa_gate.py", *args)


def text(path):
    return (ROOT / path).read_text(encoding="utf-8")


def write_reviewed_text():
    """Regenerate the files the reviewers read, so an edit since the review shows as a changed hash."""
    if batches.chapters(ROOT / "docs/synopsis.md", STORY / "chapters"):
        sys.exit(1)
    chapters = sorted((STORY / "chapters").glob("*.txt"))
    pairs = WHOLE / "pairs"
    pairs.mkdir(parents=True, exist_ok=True)
    (pairs / "translation.txt").write_text("\n".join(p.read_text(encoding="utf-8") for p in chapters),
                                           encoding="utf-8", newline="\n")
    return chapters


def prompts():
    chapters = write_reviewed_text()
    REVIEW.mkdir(parents=True, exist_ok=True)
    limits = "\n".join(f"{key}: {batches.limit_label(e)}" for key, e in batches.index().items())
    shared = NOTE + "".join(f"\n\n===== {p} =====\n{text(p)}" for p in
                            ("glossary.md", "docs/style-reference.md", "docs/synopsis.md"))
    shared += f"\n\n===== limits =====\n{limits}\n\n===== text to review =====\n"
    for brief, source in [("docs/reviewer-brief.md", WHOLE / "pairs/translation.txt"),
                          *(("docs/story-reviewer-brief.md", p) for p in chapters)]:
        (REVIEW / f"{source.stem}.prompt.md").write_text(text(brief) + shared + source.read_text(encoding="utf-8"),
                                                         encoding="utf-8", newline="\n")
        print(REVIEW / f"{source.stem}.prompt.md")
    return (gate("init", STORY / "manifest.tsv", STORY / "chapters", "--glob", "*.txt")
            or gate("init", WHOLE / "manifest.tsv", WHOLE / "pairs", "--glob", "*.txt"))


def verdicts():
    failed = 0
    for folder, names in ((WHOLE, ["translation"]), (STORY, [p.stem for p in (STORY / "chapters").glob("*.txt")])):
        for name in sorted(names):
            failed |= gate("verdict", REVIEW / f"{name}.md", folder / f"verdicts/{name}.tsv", "--polish", "docs/polish.md")
    return failed


def check():
    write_reviewed_text()
    failed = [name for name, code in (
        ("lint", python("tools/batches.py", "lint")),
        ("batch file tests", python("-m", "pytest", "-q", "tests/test_batches.py")),
        ("drawing tests",python("-m", "pytest", "-q", "tests/test_english.py")),
        ("translation review", gate("check", WHOLE / "manifest.tsv", WHOLE / "verdicts")),
        ("story review", gate("check", STORY / "manifest.tsv", STORY / "verdicts")),
    ) if code]
    print("translate check: " + (f"FAILED ({', '.join(failed)})" if failed else "ok"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    commands = {(): check, ("prompts",): prompts, ("verdicts",): verdicts}
    if tuple(sys.argv[1:]) not in commands:
        sys.exit(__doc__)
    sys.exit(commands[tuple(sys.argv[1:])]())
