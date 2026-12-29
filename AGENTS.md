# Kyuutenkai (PS1, SLPS-00031, Technosoft 1995) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json; other agents: `<SKILL_DIR>/SKILL.md`; `python tools/skill.py` prints the directory holding its SKILL.md). Read it before ROM, text or QA work.

## Commands (run from repo root)
- Once per clone: `git config core.hooksPath tools/hooks`
- Setup:    `python -X utf8 tools/doctor_check.py`  (phase 0 check, boots the original disc)
- Check:    `python -X utf8 tools/check.py`  (dump hashes, lint, tests, write ranges; the pre-commit hook runs this; `--polish` also needs docs/polish.md ticked)
- Build:    `python -X utf8 tools/build.py`  -> build/kyuutenkai_en.cue + tracks  (checks the dump first)
- Identity: `python -X utf8 -m pytest -q tests/test_identity.py`  (repack all PACs and the disc, verify all 24 tracks and test an edit in a temporary tree)
- Markers:  `python -X utf8 tools/marker_check.py`  (build/marker/, cold tour, title and pixel checks, docs/boxes.tsv)
- Text:     `python -X utf8 tools/translate_check.py`  (lint, drawing tests, review verdicts; `prompts` and `verdicts` redo the codex reviews after a text change)
- QA:       `python -X utf8 tools/qa_check.py`  (smoke, tour of every screen, every line found on screen, review verdicts; after a change: `tools/tour.py --jp`, `tools/tour.py`, `tools/shown.py --record`, `tools/qa_check.py init`, then the codex command in `docs/re/qa-tour.md`)
- Smoke:    `python -X utf8 tools/skill.py emu.py build/kyuutenkai_en.cue --out work/qa/smoke --route tools/routes/boot.txt --smoke`  (before phase 3: `"rom/Kyuutenkai (Japan).cue"`)
- States:   `python -X utf8 tools/skill.py scene_states.py regen tools/debug/scenes.tsv --rom build/kyuutenkai_en.cue --warp tools/debug/warp.lua --out work/states --jobs 4 --debugger --sav-cases "work/saves/stress_*.mcd" --sav-route "1512 -;8 circle;150 -;8 circle;240 -;8 start;300 -;8 start;120 -;8 circle;60 -;8 circle;60 -;8 down;30 -;8 down;30 -;8 circle;180 -;8 circle;1200 -" --sav-flag 800D581C=FF`  (before phase 3: `"rom/Kyuutenkai (Japan).cue"`; save editor: `tools/debug/save.py`)
- Release:  `python -X utf8 tools/release.py --version X.Y`  (written in phase 9; never publish without the user)
- Clean:    `python -X utf8 tools/skill.py clean.py`  (lists rebuildable/downloadable files; `--yes` deletes)

## Paths
- Original disc: `rom/Kyuutenkai (Japan).cue` + 24 `.bin` tracks (gitignored; SHA-1 of each in `rom.sha1`, checked by `tools/check_rom.py`). Track 01 is all the data (5 MB, Mode 2/2352); tracks 02-24 are CD audio.
- Emulator: this repo's own copy in `tools/pcsx/` (PCSX-Redux QA fork qa-3, https://github.com/mtlgames/pcsx-redux/releases/tag/qa-3), BIOS `tools/bios/scph5500.bin`. Other tools: mkpsxiso v2.30, armips v0.11.0, xdelta3 v3.1.0. All gitignored; restore with `python -X utf8 tools/skill.py fetch_emu.py pcsx|psx-bios|mkpsxiso|armips|xdelta3 [--version V]`.
- Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/`. Tables: `tbl/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose. Independent reviews: codex through the skill's `review_agent.py` (D8).
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- Run independent slow steps (emulator runs, test groups) at the same time, not one after another.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
