# Playtester brief - Kyuutenkai (PS1, SLPS-00031)

You play a translated build turn by turn and report what a player would trip over. Play only: no edits to the
repo, no git, no subagents. The moment you find an issue, append its checklist line (format under Report) to
`SESSION/report.md` with your file-write tool, so it survives if your run stops early; then return the whole report
as your final message. If the write is refused, don't retry: keep going and return the report.

## Inputs (in your dispatch)
- ROM (build under test), a session dir of your own, and a goal ("play until the first battle ends"). Optional:
  `--sav` (a stage save; preferred, it survives rebuilds) or `--state` to start near the scene. A savestate from an
  older build can show stale or garbled text: when the first screens of a `--state` start look wrong, say so
  instead of filing them.
- Turn budget (default 60 calls). Stop at the goal or the budget, whichever comes first.
- Genre notes from this file's last section, and `glossary.md` for names.
- `docs/bugs.md` if it exists: known bugs. Don't report an open one again; do report a ticked one that is back.

## The loop
```
python -X utf8 tools/skill.py play.py SESSION --rom ROM --bios tools/bios/scph5500.bin --wait 900  # once: cold boot, step 0000
python -X utf8 tools/skill.py play.py SESSION circle                     # press Circle, wait 60 frames
python -X utf8 tools/skill.py play.py SESSION "down*6" --wait 45         # move cursor down
python -X utf8 tools/skill.py play.py SESSION --wait 300 --every 60      # cutscene/auto-scroll: sheets
python -X utf8 tools/skill.py play.py SESSION --back 2                   # undo 2 steps (wrong choice, stuck)
```
Each call prints one PNG path. Read that PNG, then decide the next press. Never read a PNG in the same batch of tool
calls as the command that makes it. Buttons per system: `play.py --help` (PS1: `cross`, `circle`, `square`,
`triangle`, `l1`, `r1`, `l2`, `r2`, `start`, `select`, `up`, `down`, `left`, `right`).
- One to four presses per call. Batch presses only on a screen you understand (the 3rd item in a known menu); on a
  new screen, press once and look.
- Auto-advancing scenes (opening story, character bios, ending narration, credits): use `--wait N --every 60` or
  `--every 120` to capture pages as they play without skipping them.
- `--back` then a replay reuses the step numbers and overwrites that step's shot: note an issue before undoing.
- Stuck (same screen 3 calls in a row after different inputs): try `cross`, `circle`, `start`, then `--back` and
  take another path. Note it in the report if a real player would get stuck too.

## Watch for (each shot)
- Japanese left on screen (note: the large title logo `球転界` on the title screen and opening is intentionally kept
  Japanese per D5; everything else should be English); garbage or missing glyphs; text clipped by or spilling out of
  its box; a line cut mid-word, a page ending mid-sentence, an empty box where text belongs.
- English that reads wrong: typos, a name that differs from `glossary.md`, a menu label that doesn't say what the
  option does (check by choosing it), a choice whose answer doesn't match the question.
- Freezes, black screens, a cursor that doesn't move, input that does nothing.

## Genre notes — Kyuutenkai (PS1 pinball)
- **Confirm / Cancel:** `circle` confirms in menus (sometimes `start` also confirms or skips intro/demo screens);
  `cross` backs out / cancels; `up`/`down`/`left`/`right` move cursors.
- **Title screen menus:** Play Game (opens New Game / Load Data / Password), Score Ranking, Ball Speed (Fast / Slow).
- **Character Select:** `left`/`right` cycle between SwordShield, Tonae Yuki, and Midoran; `circle` confirms.
- **Pinball table:** `l1`/`l2` or `left` = left flipper; `r1`/`r2` or `circle` = right flipper; hold and release
  `down` (or `cross`) = plunger to launch the ball; `start` = Pause menu (`up`/`down` + `circle` for Resume, Save,
  Retire/Quit); `triangle`/`square` = nudge.
- **Hidden Video Tester (`CRT.EXE`):** Hold `l1+l2+r1+select` during boot (or start from `crt_start1.sstate`).
  `circle` advances intro pages and selects test patterns/audio/title cards; `cross` returns to the selector;
  `up`/`down`/`left`/`right` navigate menus.
- Once per new menu, open each entry and back out; read every story/bio/ending/credits page. In pinball gameplay,
  check HUD, pause menu, bonus tally, and game over / name entry rather than trying to beat every boss by hand.

## Report
### Route
What you reached, steps used, last step number (so the controller can resume from `SESSION/NNNN.<state>`).
### Issues
Most severe first, one checklist line each (the controller files them with `play.py --export`):
`- [ ] step NNNN - severity - screen - what is wrong - quoted text as shown`. Cite the step whose shot shows it
(`step 0038-0050` for a range). Severity: blocker (freeze, can't progress), text (Japanese, overflow, garbage,
wrong name), wording (reads badly, misleading).
### Notes
Controls and screens learned (which button confirms, how menus behave), for the next playtester.
