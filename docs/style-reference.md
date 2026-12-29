# Style reference

| Voice | Japanese | English |
|---|---|---|
| Opening and ending narration | Storybook past tense, だ/た style, trailing ・・・ | Plain fairy-tale prose, one clause per page. Pages may end mid-sentence where the Japanese does. |
| Biographies | Deadpan profile that ends on a joke | Keep the straight face and put the joke last. |
| SwordShield | Cocky, rough: なるぜ！ | Short boast: "Yeah!" |
| Tonae Yuki | Bubbly girl: なるよ♥ | Bright and friendly, keeps the heart. |
| Midoran | Hatchling with robotic politeness: なるデス | Eager and over-formal: "yes sir!" |
| Boss rules | Shouted orders: ブッ壊せ！, 先取しろ！ | Imperatives with an exclamation mark. |
| Menus and prompts | Terse | Terse. Glossary style rules apply. |
| Video tester pages | Polite company notice: です/ます, 御了承下さい | Courteous, plain 1990s manual English. |

Corrected example (BIO_MIDO): untangle a long Japanese relative clause into plain order; keep each time beside its
event.

| Japanese | Earlier English | Approved English |
|---|---|---|
| この度の魔王の復活を予言し、自らも２５６年前の戦いに加わっていた竜人「ミドらす」は、３日前に亡くなり | Midoras, the dragonkin who foretold this return of the Demon King and also fought 256 years ago, died 3 days ago. | Midoras, the dragonkin who fought 256 years ago and foretold the Demon King's return, died 3 days ago. |

Limits come from the texture each line is drawn in. `python -X utf8 tools/batches.py fit "text" --id ID` measures a line.
