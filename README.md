# Kyuutenkai English translation

Unofficial English fan translation of **Kyuutenkai** (球転界, PlayStation, Technosoft, 1995): the source text and tools
that build the patch.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a memory
card (`.mcd`) or screenshot helps most.

## Translation status

| Part | Status |
|---|---|
| Opening story, character biographies, ending narration, epilogue | Translated |
| Menus, HUD labels, bonus tally, password & ranking screens, memory card prompts, save file title | Translated |
| Boss intro cards & graphics with text | Translated (the large `球転界` title/opening logo is kept in Japanese; no official English logo exists) |
| Name entry | Already English (3-letter ASCII initials; button prompts translated) |
| Staff roll / credits | Translated (role headings translated; staff handles were already English) |
| Hidden Technosoft Video Tester V1.0 (`CRT.EXE`, hold `L1+L2+R1+SELECT` at boot) | Translated (all 3 intro pages, pattern selector, audio test, and all 12 video title cards) |

### Known issues and notes
- Always **cold-boot** the patched disc. Do not load savestates created on the Japanese disc or an earlier patch
  version (savestates carry the old VRAM and code). In-game memory card saves (`BISLPS-00031Q10S`) are compatible.
- Tested in **PCSX-Redux** (QA fork `qa-3`) with Japanese BIOS `SCPH-5500`.
- The large `球転界` logo on the title screen and opening sequence stays in Japanese (Technosoft's official subtitle is
  *Fantastic Pinball*, with no official English logo).
- On a memory card write failure, `"Save failed."` sits 14 px further right on its board than `"Save complete."`
  because its x-coordinate and width share a register in the original code.
- Unused titler date letters in `CRT.EXE` (dead code, not reachable in normal play) are abbreviated `Yr`/`Mo`/`Dy`/
  `Hr`/`Min`/`Sec` to fit their narrow glyph cells, and `"Password Run"` is used on the ranking screen where
  `"Password Used"` exceeds the sheet's free space.
- In the hidden `CRT.EXE` Video Tester, the top-right `"Next"` button color, its Audio Test return action, and `X` not
  exiting title cards (use D-pad or `L1`/`L2`/`R1`/`R2`) match the original Japanese disc.

## Supported base disc (Redump)

- **Title:** `Kyuutenkai (Japan)` (`SLPS-00031`, 24 tracks: 1 data track + 23 CD audio tracks)
- **Patched track:** Track 01 only (`Kyuutenkai (Japan) (Track 01).bin`); Tracks 02–24 are untouched CD audio
  - Size: `5,214,384` bytes
  - CRC32: `A28D5AB8`
  - MD5: `f6630fb9e61255436ccce2b584d30602`
  - SHA-1: `06653a39701020730d52e5e4b18ea3536417a178`
- SHA-1 hashes for all 24 tracks are listed in [`rom.sha1`](rom.sha1).

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, QA, release. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched disc

Needs Python 3.12+ and your own Redump-verified dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/kyuutenkai-en
cd kyuutenkai-en
# copy your dump to: rom/Kyuutenkai (Japan).cue and its 24 .bin tracks
#   (Track 01: 5,214,384 bytes, CRC32 A28D5AB8, SHA-1 06653a39701020730d52e5e4b18ea3536417a178;
#   the build refuses any other dump, see rom.sha1 for every track)
python -X utf8 tools/build.py                          # -> build/kyuutenkai_en.cue and tracks
python -X utf8 tools/check.py                          # tests + text lint
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Credits and licence

Tools and English translation: MIT. Fonts used to render English textures are licensed under SIL OFL 1.1 (Jersey 10 /
15 / 20, Micro 5, Liberation Sans; see [`docs/fonts.md`](docs/fonts.md)). The original Japanese text in `script/` is
Technosoft's and is included only so the translation can be checked against it. Character names follow the disc's own
in-game English lettering (`SwordShield`, `Tonae Yuki`, `Midoran`). Kyuutenkai is (c) 1995 Technosoft; this unofficial
project is not affiliated with them. Do not share pre-patched ROMs or disc images.

The translation was made with extensive AI assistance (Claude by Anthropic, Codex by OpenAI, and Gemini by Google).
Corrections are very welcome.
