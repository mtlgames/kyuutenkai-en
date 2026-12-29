# Graphics Text Survey

**Methodology (verified):**
1. Unpacked all 23 `.PAC` archives (17 disc `.PAC`s + 6 EXE-embedded `.PAC`s; 301 entries, 233 unique files).
2. Rendered all **143** unique image assets (113 `.psp` + 29 `.tim` + `sky256.img`) to PNG, including correcting `edstf0.psp`/`edstf1.psp` to 512×256 4bpp and supporting 4bpp/8bpp/16bpp/24bpp TIMs.
3. Visually inspected every single rendered PNG via contact sheets (`work/survey_sheets/`) and zoomed individual renders, cross-checked against `ocr_jp.py` (which flagged 38 of 139 frames; visual inspection caught 12 additional stylized/short-kana/4bpp-width graphics).
4. Verified all 5 EXEs outside their embedded `.PAC`s contain only code, sine/cosine tables, and data — no additional hidden tile sheets.

**Total Japanese-bearing graphics:** **50 unique asset names (51 unique pixel buffers, 60 total copies across archives)**.

[graphics.tsv](graphics.tsv) records every source by survey number, dimensions, bit depth, SHA-1 of the
complete unpacked entry and all zero-based PAC indices. An `@offset` gives the embedded PAC's file
offset in its EXE. Row 2 has separate entries for the two heights of `rnkfnt.psp`.
`python -X utf8 tools/extract.py graphics` prints the inventory from the original disc. The extraction
test compares it to the committed TSV. This verifies the surveyed assets and copies independently
of any later redraws.

---

## 1. Main Game UI, Menus, Prompts, and Boss Cards (15 unique assets, 25 copies)

| # | Asset | PAC / EXE Locations (all copies) | Format | Japanese Text | Type / Notes |
|---:|---|---|---|---|---|
| 1 | `memory.psp` | `OPEN1.PAC[5]`, `MEM.PAC[0]` (2 identical) | 256×256 4bpp (`memory.psc`) | `使用するメモリーカードを選んで` `１` `下さい` `は` `使わない` `しています` `場所` `２` `）` `しますか？` `に空きがありません` `３` `からデータを読み出し（ロード` `正常` `新しい` `にデータを記録（セーブ` `なし` `セットされていません` `・` `球転界` `あり` `に失敗しました` | **Fragment atlas with substring slicing!** (`OPEN.EXE` `0x80055E4C`–`0x80059200`, twin in `Q10.EXE`). Measure/adjust UVs in Phase 5. |
| 2 | `rnkfnt.psp` | `OPEN1.PAC[3]`, `MEM.PAC[2]`, `RANK.PAC[3]`, `NAME.PAC[0]` (4 identical 256×256) + **`Q10.EXE` `0x17658[6]`** (256×240 variant) | 256×256 & 256×240 4bpp (`rnkfnt.psc`) | `で選択` `で終了` `で進む` / `で決定` `で戻る` `でタイトルへ` / `でキャンセル` `でゲーム開始` / `でEXIT` / `で回転` | **Fragment atlas** (bottom rows `y=160..240`). Top rows are ASCII + button icons (keep intact). **All 5 copies must be updated!** |
| 3 | `op_etc.psp` | `OPEN1.PAC[14]` | 256×256 4bpp | `ゲームプレイ▶` `スコアランキング` / `ボールスピード` `データロード` / `ファースト` `パスワード` / `スロー` `スタート` `ニューゲーム` / `ゲームスタート：お待ちください` | **Fragment atlas** for title screen menu & loading text (`© 1995 Technosoft` stays). |
| 4 | `rnkwin.psp` | `OPEN1.PAC[0]`, `RANK.PAC[0]` (2 identical) | 256×256 4bpp | `パスワード使用` (lower-right tag; `RANK SCORE NAME TIME SAVE NO DATA SwordShield Yūki Tonae Midoran` already English) | Single label rect (`y=152..170, x=160..244`). |
| 5 | `paswin.psp` | `OPEN1.PAC[15]` | 256×256 4bpp | `パスワードが違います` | Single banner rect (`y=104..120, x=0..176`). |
| 6 | `nentry.psp` | `NAME.PAC[2]` | 256×256 4bpp | `カードにセーブしています` / `ハイスコアキャンペーン` / `応募用パスワード` | 3 notice lines at bottom (`y=204..256`). Alphabet grid & digits above are already English A–Z / 0–9 / `.!?`. |
| 7 | `wfont_1.psp` | `ALL.PAC[0]` | 256×256 4bpp (`wfont_1.psc`, `wfont_2.psc`) | `四天王` (`y=112..128, x=32..80`) and `スタート押してね！` (`y=176..196, x=96..190`) | In-game HUD font/sprites. ASCII, digits, `BONUS POINT`, `SCORE`, `CHANCE`, `© 1995 Technosoft` stay intact. |
| 8 | `menu.psp` | `Q10.EXE` `0x17658[0]` | 256×240 4bpp | `基準点倍率` / `賭け率×=` (`y=184..216, x=136..220`) | Bonus tally labels (rest of sheet is English: `BGM ON/OFF`, `SAVE OK`, `SAVE`, `EXIT`, `PASSWORD`, `SCORE RANKING`, `BONUS POINT`). |
| 9 | `chrsel.psp` | `Q10.EXE` `0x17658[7]` | 256×240 4bpp | `ストライクソード` `オプション` `しぇる` / `ファイアーコメット` `特殊技` `なるぜ！` / `得点が１・５倍になるデス` / `威力・３倍になるよ♥` / `使えません` / `剣士` `ソードシールド` / `魔法使い` `結城となえ` / `竜人` `ミドらん` | **Fragment atlas + character plates** on Character Select screen in `Q10.EXE`. Check UV rects in Phase 5. |
| 10 | `boss_1.psp` | `Q10.EXE` `0x17658[1]` | 256×128 4bpp | `四天王ステージ１ / ハーピーのお部屋 / ルール / 制限時間内にすべての家具をブッ壊せ！` | Whole boss intro/rule card. |
| 11 | `boss_2.psp` | `Q10.EXE` `0x17658[2]` | 256×128 4bpp | `四天王ステージ２ / 禁断！ウサ子の森 / ルール / ウサ子達に禁断の実を盗られないうちに撃ち落せ！` | Whole boss intro/rule card. |
| 12 | `boss_3.psp` | `Q10.EXE` `0x17658[3]` | 256×128 4bpp | `四天王ステージ３ / サキュバスたたき / ルール / ９匹のサキュバスを時間内に追い返せ！` | Whole boss intro/rule card. |
| 13 | `boss_4.psp` | `Q10.EXE` `0x17658[4]` | 256×128 4bpp | `四天王ステージ４ / サタンとサッカー / ルール / 制限時間内にサタンから４ポイント先取しろ！` | Whole boss intro/rule card. |
| 14 | `lastbs.psp` | `Q10.EXE` `0x17658[5]` | 256×128 4bpp | `ファイナルバトル / 時の神殿 / ルール / 魔王復活を阻止せよ！` | Whole final boss intro/rule card. |
| 15 | `bswin.psp` | `BS1[25]`, `BS2[20]`, `BS3[25]`, `BS4[20]`, `BS5[24]` (5 identical) | 256×128 4bpp (`bswin.psc`) | `あと` `秒` (top) / `タイムオーバー` (bottom) | Boss countdown (`あと [N] 秒` -> e.g. `TIME` / `SEC` or `LEFT` / `s`) and `TIME OVER`. **All 5 copies must be updated!** |

---

## 2. Opening Story, Character Bios, Ending, and Credits (8 unique assets)

| # | Asset | PAC Location | Format | Japanese Text | Type / Notes |
|---:|---|---|---|---|---|
| 16 | `opfont.psp` | `OPEN2.PAC[0]` | 256×256 4bpp (`opfont.psc`) | Opening narration (9 lines): `その昔、フリッパーフィールドを / 恐怖に陥れた「魔王ボールビン」。 / あの災厄から２５６年・・・・ / 再び不穏な空気が漂い始め、 / 人々は魔王の復活を噂し始めた。 / 事態を重く見た 時の王 / 「フリッパー３世」は、 / 伝説の勇者とその子孫を呼び寄せ、 / 真相の究明に向かわせた。` | Whole-page text texture (check line/scroll slicing in Phase 5). |
| 17 | `chrdm1.psp` | `OPEN3.PAC[5]` | 256×256 4bpp (`chrdm1.psc`) | SwordShield profile (8 lines): `剣士 ソード・シールド / ２５６と１５才（男） / ２５６年前、魔王を封印する際に / 相打ちになり、年齢をとらない呪い / をかけられた悲運の天才剣士。 / あまりの退屈さに、城の地下で / 冷凍睡眠に入っていたところ、今回 / の騒ぎでムリヤリ叩き起こされた。` | Whole-page character bio texture. |
| 18 | `chrdm2.psp` | `OPEN3.PAC[7]` | 256×256 4bpp (`chrdm2.psc`) | Yuki Tonae profile (9 lines): `魔法使い 結城となえ / １３才（女） / その昔、魔王を封印したとされる / 伝説の魔法使い「結城かなえ」。の / 子孫で料理魔法の天才「結城となえ / 」。彼女はそれゆえに、今まで料理 / でしか魔法を使った事がなく、今回 / 始めて料理以外で魔法が役に立つ事 / を知ったらしい。` | Whole-page character bio texture. |
| 19 | `chrdm3.psp` | `OPEN3.PAC[9]` | 256×256 4bpp (`chrdm3.psc`) | Midoran profile (9 lines): `竜人 ミドらん / 生後３時間 性別はない / この度の魔王の復活を予言し、自ら / も２５６年前の戦いに加わっていた / 竜人「ミドらす」。は、３日前に亡 / くなり、彼の残した卵から３時間前 / に生まれた竜人の赤ちゃん「ミドら / ん」。生後３時間で言葉が話せるあ / たり、さすが竜人である。` | Whole-page character bio texture. |
| 20 | `edfont.psp` | `END0.PAC[8]` | 256×256 4bpp (`edfont.psc`) | Ending narration (9 lines): `魔王の脅威は去った・・・・・ / 人々には笑顔が戻り フリッパー / フィールドに平和が訪れた。 / 世界を救った２人と１匹の勇者を / 人々はほめたたえ / 後の世に永く語り継いでいった。 / 伝説（レジェンド）として・・・ / フリッパー３世 著 / 球転界創伝より抜粋` | Whole-page ending text texture. |
| 21 | `edstf0.psp` | `END0.PAC[10]` | **512×256 4bpp** (`edstf0.psc`) | Credits part 1: section headers `プログラマー` and `サウンドクリエイター` (all role labels & staff handles are already English!) | Redraw the 2 Japanese headers in English (`PROGRAMMERS`, `SOUND CREATORS`, per D3). |
| 22 | `edstf1.psp` | `END0.PAC[12]` | **512×256 4bpp** (`edstf0.psc`) | Credits part 2: section headers `グラフィックデザイナー` and `プロデューサー` (all role labels & staff handles are already English!) | Redraw the 2 Japanese headers in English (`GRAPHIC DESIGNERS`, `PRODUCER`, per D3). |
| 23 | `ednext.psp` | `END2.PAC[0]` | 256×256 4bpp (`ednext.psc`) | Epilogue (3 lines): `しかしゲームは続くのであった・・ / フリッパー３世 著 / 球転界創伝 あとがき より抜粋` | Whole-page epilogue texture. |

---

## 3. Title Logo & Animated Kanji (7 unique assets — D5 ruling applies)

| # | Asset | PAC Location | Format | Japanese Text | Status under D5 |
|---:|---|---|---|---|---|
| 24 | `optitl.psp` | `OPEN1.PAC[11]` | 256×256 4bpp (`optitl.psc`) | Large 3-kanji title logo `球` `転` `界` (+ sun/ball circle) | **No official English logo exists** (Technosoft only printed the English subtitle *Fantastic Pinball* beside `球転界` on Japanese packaging). Per **D5** ("The Japanese logo stays only if it has no official English version"), keep `球転界` logo as-is (confirm in Phase 6 whether to leave untouched). |
| 25–29 | `op_an0.psp`–`op_an4.psp` | `OPEN2.PAC[4..8]` | 256×256 4bpp | Animation frames of `球`, `転`, `界` morphing into the title logo | Tied directly to `optitl.psp` (same D5 disposition). |
| 30 | `chrdm0.psp` | `OPEN3.PAC[3]` | 256×256 4bpp (`chrdm0.psc`) | Small `球転界` logo icon (beside the 3 character emblems) | Tied directly to `optitl.psp` (same D5 disposition). |

---

## 4. In-Game Ball/Nameplate Sheet (1 unique asset)

| # | Asset | PAC / EXE Location | Format | Japanese Text | Type / Notes |
|---:|---|---|---|---|---|
| 31 | `mdball.psp` | `Q10.EXE` `0x24E0[2]` | 256×64 4bpp | `ミドらん` (`y=32..44`, duplicated left/right) above English `Midoran` (`y=56..64`) | Verify in-game in Phase 2/5 whether the `ミドらん` sprites are displayed during Midoran's play/special move (replace with `Midoran` if shown; `ssball.psp` has only `SwordShield` and `ytball.psp` has only `Yuki Tonae`). |

---

## 5. Hidden `Q10\CRT.EXE` — Technosoft Video Tester V1.0 (19 unique assets)

All 19 live inside `CRT.EXE`'s embedded PAC at file offset `0x0009A4` (RAM `0x8001C1A4`), reached by holding **`L1 + L2 + R1 + SELECT`** at cold boot (verified in emulator). All are in scope under D5.

| # | Asset | Index in `EXE_CRT_9A4` | Format | Japanese Text |
|---:|---|---:|---|---|
| 32 | `fontdata.psp` | `[0]` | 256×256 4bpp | Bottom row: `年月日時分秒撮影編集` (titler date/stamp glyphs; ASCII above is already English) |
| 33 | `selct_01.tim` | `[1]` | 16bpp TIM (640×480) | Thumbnail menu labels: `カラーバー`, `RGBバー`, `バースト`, `サークル`, `クロス`, `写真`, `セーフティ`, `ドット`, `オーディオ`, `次へ` |
| 34 | `start_01.tim` | `[2]` | 4bpp TIM (640×480) | Full-page Japanese intro (`ビデオテスター V1.0 (C)1995 TechnoSoft`, license/usage notice, Technosoft Sasebo address) |
| 35 | `start_02.tim` | `[3]` | 4bpp TIM (640×480) | Full-page Japanese explanation (`制作意図について`) |
| 36 | `start_03.tim` | `[4]` | 4bpp TIM (640×480) | Full-page Japanese specs & controls (`能力について`) |
| 37 | `check_09.tim` | `[13]` | 4bpp TIM (640×480) | Audio test screen (`現在の周波数`, `注意`, `ポイント周波数巡回出力`, `スイープ巡回出力`, `次へ`) |
| 38–49 | `title_01.tim`–`title_12.tim` | `[14..25]` | 4bpp TIM (640×480) | 12 home-video title cards: `誕生`, `育児記録`, `誕生日`, `七五三`, `お遊戯会`, `運動会`, `旅行`, `入学`, `演劇会`, `お友達`, `我が家のニュース`, `卒業` |
| 50 | `title_mn.tim` | `[26]` | 4bpp TIM (640×480) | 12-card thumbnail selector grid showing all 12 titles above + `次へ` |

*(Non-Japanese `CRT.EXE` TIMs verified clean: `check_01.tim` color bars + `TechnoSoft`, `check_02.tim` RGBW bars, `check_03.tim` multiburst, `check_04.tim` convergence circles `80 90 100%`, `check_05.tim` crosshatch, `check_06.tim` reference photo, `check_07.tim` `Safety Frame / Limit Frame`, `check_08.tim` dot pattern.)*

---

## Verified Clean (Non-Japanese) Assets

All remaining 93 unique rendered graphics were visually inspected and contain **no Japanese text**:
- Main table (`MS.PAC`): `msk_1..2`, `msc0_1..4`, `msc1_1..2`, `msc3_1..3`, `msb1`, `kumos_1` (only English `Under World`, `x2 x4 x8 x16 x32`, `Let's Dance!!`).
- Boss stages (`BS1`–`BS5.PAC`): all stage tiles/sprites/portraits (only English `HARPY`, `Victory`, `GOAL`).
- Player sprites (`EXE_Q10_24E0`): `ssball` (`SwordShield`), `ytball` (`Yuki Tonae`), `sword_1..2`, `tonae_1..2`, `mido_1..2`.
- English-only UI sheets (`EXE_Q10_17658`): `bsclea.psp` (`PERFECT TIME / GET BONUS POINT`), `selfnt.psp` (`CHARACTER SELECT`), `spfont.psp` (`0-9 A-Z`).
- Opening/Ending backgrounds & portraits: `sky256.img`, `tec_1.psp`, `op_bg1.psp`, `kumo.psp`, `anun.psp`, `rnk_bg.psp`, `opmaru.psp`, `op_chr0..2.tim`, `ed_bg.psp`, `ed_gake.psp`, `bom.psp`.
