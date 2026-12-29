# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

D1-D8 come from the owner's standing answers for unattended runs. D9-D13 are the agent's defaults from phase 6, open
to the owner's change.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-29 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order (given name first). |
| D2 | 2026-12-29 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons. |
| D3 | 2026-12-29 | Credits | stay Japanese, translate | English. |
| D4 | 2026-12-29 | Abbreviations | engine work first (default), abbreviate | Skill default, not asked: full names and terms; engine work before shortening. |
| D5 | 2026-12-29 | Graphics text left in Japanese | none (default), list | Translate all of it (titles, menus, banners, cards). The Japanese logo stays only if it has no official English version. |
| D6 | 2026-12-29 | Specs and plans | need approval, pre-approved | Pre-approved: go through every checkpoint without asking. Stop at a built and verified release zip; never create the GitHub release or change the repo's visibility. |
| D7 | 2026-12-29 | Existing saves or savestates | - | None: build the debug tool as usual. |
| D8 | 2026-12-29 | Review agent for independent reviews | claude, codex, opencode, antigravity | codex, through the skill's `review_agent.py`. |
| D9 | 2026-12-30 | Exceptions to D4 (no abbreviations). Default taken in the unattended run | leave Japanese, abbreviate | The video tester's date letters (年月日時分秒) become Yr, Mo, Dy, Hr, Min, Sec: each has a one-letter cell of 19-28 px, and no screen that uses them was found. The boss countdown reads TIME n SEC. |
| D10 | 2026-12-30 | Name of 魔王ボールビン. Default taken in the unattended run | Ballbin, Borbin | Demon King Ballbin. It turns ピンボール (pinball) around, so "ball" has to show. No official or published spelling was found. |
| D11 | 2026-12-30 | Names in the April 2026 Saturn patch (Gawain, Amy Spells, Hatchley) | use them, keep the disc's names | Keep the disc's own English: SwordShield, Tonae Yuki, Midoran. D2 puts official art before earlier patches. The nameplates read "Yūki Tonae" and are re-ordered to match D1. |
| D12 | 2026-12-30 | Ranking tag パスワード使用. Default taken in the unattended run | Password Used, Password Run | Password Run. "Password Used" is 4 px too wide for the only free space on that sheet. |
| D13 | 2026-12-30 | 伝説の勇者とその子孫 (OPN_5). Default taken in the unattended run | literal, or name one hero and his allies' heirs | Literal: "the heroes of legend and their descendants". Reviewers disagreed: the story review wanted one hero, since only SwordShield is still alive; the translation review called that an addition. |
| D14 | 2026-12-30 | "Password Run" on the ranking screen (confirms D12) | ship as is, redraw or relocate the tag | Owner: ship v1.0 as is; listed under known issues. |
| D15 | 2026-12-30 | "Save failed." sits 14 px further right than "Save complete." | ship as is, patch the shared register | Owner: ship v1.0 as is; it only shows when a card write fails, and is listed under known issues. |
| D16 | 2026-12-30 | Publishing v1.0 and cleaning up (lifts the stop in D6 for v1.0) | delete everything `clean.py` lists, keep scripts and logs, also keep `build/` | Owner: publish v1.0, then run `clean.py`, first copying the `work/re/` analysis scripts and the playtest text logs to `work/review/`, which it keeps. |
