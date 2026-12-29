# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon is next; phase 0 (setup) is done. No build yet.
- **Done:**
  - Phase 0: check, pre-commit hook, `rom.sha1` for all 24 tracks, emulator and tools fetched, emulator selfcheck
    (boot, scripted input, Lua), boot route to the title screen, owner's rulings recorded (D1-D8).
- **Next:** phase 1. Starting points seen during setup (not analysed yet):
  - Track 01 is only 5 MB. Files named in it: `PSX.EXE`, `CRT.EXE`, `OPEN.EXE`, `END.EXE`, `Q10.EXE`, archives
    `ALL.PAC`, `BS1`-`BS5.PAC`, `END0`-`END2.PAC`, `OPEN0`-`OPEN3.PAC`, `MEM.PAC`, `MS.PAC`, `NAME.PAC`, `RANK.PAC`.
    The `.DA` files are the CD audio tracks.
  - Cold boot: Technosoft logo, memory card choice (frame ~1400, Japanese), opening, title (frame ~2250) with
    ゲームプレイ / スコアランキング, then a ball speed choice (ファースト / スロー).
  - The logo 球界転 is Japanese: look for an official English title before redrawing it (D5).
- **Open bugs:** none.
- **Not checked:** keyboard input in the emulator's own window (needs a person at the screen; headless input works).
- **Waiting on the user:** nothing.
