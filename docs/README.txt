Kyuutenkai (PS1, SLPS-00031) — English Fan Translation v{VERSION}
==================================================================

Unofficial English fan translation of Kyuutenkai (球転界, PlayStation,
Technosoft, 1995). Not affiliated with Technosoft. No pre-patched ROMs or
disc images are included or permitted.

TRANSLATION STATUS
------------------
- Opening story, character biographies, ending narration, epilogue: Translated
- Menus, HUD labels, bonus tally, password & ranking screens, memory card
  prompts, memory card save file title: Translated
- Boss intro cards & graphics with text: Translated (the large 球転界 title
  and opening logo stays in Japanese; no official English logo exists)
- Name entry: Already English (3-letter ASCII initials; button prompts
  translated)
- Staff roll / credits: Translated (role headings translated; staff handles
  were already English)
- Hidden Technosoft Video Tester V1.0 (CRT.EXE, hold L1+L2+R1+SELECT at
  boot): Translated (intro pages 1-3, pattern selector, audio test, all 12
  video title cards)

BASE DISC & PATCHED TRACK 01 HASHES
-----------------------------------
This patch applies ONLY to Track 01 of the Redump-verified Japanese disc
"Kyuutenkai (Japan)" (SLPS-00031). Tracks 02-24 are untouched CD audio.

Base Track 01 (Kyuutenkai (Japan) (Track 01).bin):
  {BASE}
  MD5 f6630fb9e61255436ccce2b584d30602

Patched Track 01 (Kyuutenkai (English) (Track 01).bin):
  {PATCHED}

HOW TO APPLY
------------
1. Copy your dump of "Kyuutenkai (Japan)" (the .cue file and all 24 .bin
   track files) into a new working folder.
2. Apply Kyuutenkai_EN_v{VERSION}.xdelta to Track 01 using xdelta3 or Delta
   Patcher:

   xdelta3 -d -s "Kyuutenkai (Japan) (Track 01).bin" Kyuutenkai_EN_v{VERSION}.xdelta "Kyuutenkai (English) (Track 01).bin"

3. Keep Tracks 02-24 as-is, and either rename the patched file back to
   "Kyuutenkai (Japan) (Track 01).bin" in your copy folder or update the
   first FILE line in your .cue sheet to point to the patched Track 01.

EMULATOR & COLD-BOOT NOTE
-------------------------
- Tested in PCSX-Redux (QA fork qa-3) with Japanese BIOS SCPH-5500.
- Always cold-boot the patched disc. Do not load savestates created on the
  Japanese disc or an earlier patch version (savestates carry old VRAM and
  code). Memory card saves (BISLPS-00031Q10S) remain compatible.

KNOWN ISSUES
------------
- The large 球転界 logo on the title screen and opening sequence stays in
  Japanese (Technosoft's official subtitle is "Fantastic Pinball", with no
  official English logo).
- On a memory card write failure, "Save failed." sits 14 px further right on
  its board than "Save complete." because its x-coordinate and width share a
  register in the original code.
- Unused titler date letters in CRT.EXE (dead code, not reachable in normal
  play) are abbreviated Yr/Mo/Dy/Hr/Min/Sec to fit their narrow glyph cells,
  and "Password Run" is used on the ranking screen where "Password Used"
  exceeds the sheet's free space.
- In the hidden CRT.EXE Video Tester, the top-right "Next" button color, its
  Audio Test return action, and X not exiting title cards (use D-pad or
  L1/L2/R1/R2) match the original Japanese disc.

CREDITS & LICENCE
-----------------
Tools and English translation: MIT.
Fonts rendered into textures: Jersey 10 / 15 / 20, Micro 5, Liberation Sans
(SIL OFL 1.1).
Character names follow the disc's own English lettering (SwordShield, Tonae
Yuki, Midoran).
Made with extensive AI assistance (Claude by Anthropic, Codex by OpenAI, and
Gemini by Google).
Source repository & bug reports: https://github.com/mtlgames/kyuutenkai-en
