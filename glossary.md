# Glossary - Kyuutenkai

Binding for every translator and reviewer. Agents propose additions in reports; only the controller edits this file.

## Rulings (asked of the user once; options and reasons in docs/decisions.md)
- Honorifics: kept, hyphenated (-san, -chan). The script has none. Name order: Western (given name first).
- Romanisation source: official English names where they exist, else an earlier fan patch, else Hepburn without macrons.
- Credits: English.
- Register / flavour: light storybook narration, cheeky character lines. Voices in `docs/style-reference.md`.
- Abbreviations: full names and terms everywhere; prefer engine changes over shortening. Exceptions (D9): the one-letter date cells `STP_` (Yr, Mo, Dy, Hr, Min, Sec) and the boss countdown's SEC.

## Style rules
- Punctuation map: 「」 around a name is dropped, 『』 -> '...', ・・・ -> ..., ！？ -> !?, ♥ stays.
- American spelling (color). Numerals for ages, years, counts and times.
- Menu items and labels in title case without a period. Full sentences in prompts and results end with a period.
- Prompts after a button icon are one or two words, no "to": `Select`, `Title Screen`.
- No line ends on a stub word.

## Characters
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| ソード・シールド / ソードシールド | SwordShield | | Official in-game English (`rnkwin.psp`, `ssball.psp`) | Sword-Shield, Gawain |
| 結城となえ | Tonae Yuki / Tonae | | Official in-game English is `Yūki Tonae`; Western order and no macron per D1/D2, art harmonised | Yuki Tonae, Amy |
| 結城かなえ | Kanae Yuki | | Tonae's legendary ancestor (`chrdm2.psp`) | Yuki Kanae |
| ミドらん | Midoran | | Official in-game English (`rnkwin.psp`, `mdball.psp`) | Hatchley, Midran |
| ミドらす | Midoras | | Midoran's parent (`chrdm3.psp`) | Hatchel |
| 魔王ボールビン | Demon King Ballbin | | Reverses ピンボール (pinball): ボールピン -> ボールビン, so the "ball" must show (D10) | Borbin, Bowlbin |
| 魔王 | Demon King | | | Devil King, Dark Lord |
| フリッパー３世 | King Flipper III | | Ruler, and author of the chronicle | |
| ハーピー | Harpy | | Boss 1 (English `HARPY` in `bs1c2_2.psp`) | |
| ウサ子 | Usako | | Boss 2; ウサ子達 = the Usakos | |
| サキュバス | Succubus / succubi | | Boss 3 | |
| サタン | Satan | | Boss 4 | |

## Places
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 球転界 | Kyuutenkai | | Game title; official English subtitle *Fantastic Pinball* | Kyutenkai |
| フリッパーフィールド | Flipper Field | | World name (`opfont.psp`, `edfont.psp`) | Flipperland |
| 時の神殿 | Temple of Time | | Final boss stage (`lastbs.psp`) | |

## Items / skills / terms
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 四天王 | Four Heavenly Kings | | Boss group (`wfont_1.psp`, `boss_1..4.psp`) | Big Four |
| 剣士 | Swordsman | | SwordShield's class | |
| 魔法使い | Sorceress | | Tonae's and Kanae's class | Witch, Wizard |
| 竜人 | Dragonkin | | Midoran's and Midoras's kind | Dragonman |
| 特殊技 | Special Move | | | |
| ストライクソード | Strike Sword | | SwordShield special (`chrsel.psp`) | |
| ファイアーコメット | Fire Comet | | Tonae Yuki special (`chrsel.psp`) | |
| オプションしぇる | Option Shell | | Midoran special; しぇる in hiragana matches ミドらん | |
| ルール | Rules | | Boss cards | |
| ファイナルバトル | Final Battle | | | |
| 球転界創伝 | Chronicles of Kyuutenkai | | Book by King Flipper III (`edfont.psp`, `ednext.psp`) | |
| メモリーカード | Memory Card / card | | | |
| パスワード | Password | | | |
| スコアランキング | Score Ranking | | | |
| 基準点 | Base Points | | Bonus tally | |
| 賭け率 | Odds | | Bonus tally | |
| 倍率 | Multiplier | | Bonus tally | |
| テクノソフト | Technosoft | | The disc itself also prints TechnoSoft | |

## Decisions from earlier batches
- Phase 6: 相打ち -> "struck each other down". 匹 in ２人と１匹 -> "two humans and a dragon".
- Phase 6: 伝説の勇者とその子孫 (OPN_5) -> "the heroes of legend and their descendants" (D13). The Japanese doesn't say how many heroes come in person, so the English doesn't either.
- Phase 6: デス (Midoran's robotic です) -> "yes sir!"; ぜ (SwordShield) -> "Yeah!"; よ♥ (Tonae) keeps the heart.
