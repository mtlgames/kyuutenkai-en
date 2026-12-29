# Text Encoding, Fonts, and Sprite-Text Architecture

## Summary

- **No Shift-JIS dialogue script exists** in any EXE or any of the 301 unpacked `.PAC` entries (verified by running `jp_left.py --sjis` across all 5 EXEs and scanning all non-image decompressed files).
- **No PS1 BIOS kanji font calls (`Krom2RawAdd`, `B0:51h`/`52h`/`53h`)** exist in any of the 5 EXEs (verified by instruction scan across `PSX.EXE`, `OPEN.EXE`, `Q10.EXE`, `END.EXE`, `CRT.EXE`).
- **Virtually all Japanese text in the game is pre-rendered into compressed 4bpp `.psp` / `.tim` graphics** (see [graphics.md](graphics.md)).
- Only **one** live user-facing Shift-JIS string exists in the entire game: the **memory card save title `"球転界"`** (stored in two EXEs).

## Text Strings in the Executables (verified)

### 1. Memory Card Shift-JIS Save Title (2 copies — MUST translate)

PS1 memory card save headers (`SC\x13\x01` + 64-byte Shift-JIS title) are built in code using a pointer to a NUL-terminated Shift-JIS string:

| EXE | File Offset | RAM Addr | Pointer Slot | Code Xref | Original Bytes | Original Text | Max Length |
|---|---:|---|---|---|---|---|---:|
| `Q10\OPEN.EXE` | `0x047DC4` | `0x800635C4` | `0x800635CC` (`file 0x047DCC`) | `0x80055508` (`strcpy` to `header+4`) | `8B 85 93 5D 8A 45 00 00` | `球転界` | 64 bytes in save header (8 bytes in-place; relocate ptr at `0x800635CC` for full Shift-JIS ASCII/fullwidth English title, e.g. `Ｆａｎｔａｓｔｉｃ　Ｐｉｎｂａｌｌ` or `Ｋｙｕｕｔｅｎｋａｉ`) |
| `Q10\Q10.EXE` | `0x0B3A2C` | `0x800CF22C` | `0x800CF234` (`file 0x0B3A34`) | `0x800BF6E0` | `8B 85 93 5D 8A 45 00 00` | `球転界` | Same (relocate ptr at `0x800CF234`) |

*Note:* The PS1 BIOS Memory Card Manager expects **fullwidth Shift-JIS** (e.g. `82 60`–`82 9A` for `Ａ`–`Ｚ` / `ａ`–`ｚ`, `81 40` for space) in save titles; half-width ASCII displays poorly or blank on JP BIOS. Verify in PCSX-Redux BIOS memory card manager or inspect the created `.mcd` header!

### Extraction and coverage

Run `python -X utf8 tools/extract.py title` to print the source for [save_title.json](../../script/save_title.json).
The extractor reads the original disc in a temporary directory and leaves existing translations alone.
The two pointers share one translation ID. Slot offsets and pointer locations are decimal file offsets
including the EXE header. The codec in `tbl/jp.tbl` consumes the first NUL as `{end}`. The JSON omits
that token and the final padding byte. The 62-byte maximum allows 31 fullwidth characters with space
for termination in the card header. Each original slot holds just three fullwidth characters plus termination.

`python -X utf8 -m pytest -q tests/test_extract.py` checks both slots byte for byte including padding
and searches for pointers into their interiors. A separate scan of all five EXEs for NUL-terminated
runs of three or more Shift-JIS double-byte characters (allowing a final newline) found only the two
titles and the diagnostic below. Searching the EXEs and all 301 unpacked entries for the glossary's
character and place names found just the two titles. Runs of four or more kana also matched the diagnostic
and pixels in five background assets. Shorter strings, mixed ASCII/Japanese strings and arbitrary pixel
text can escape those scans. The [graphics survey](graphics.md) covers the visual inspection.

### 2. Debug-Only Shift-JIS String (never displayed on screen — do not touch)

- `Q10\Q10.EXE` file `0x0236B4` (RAM `0x8003EEB4`): `アークタンジェントオーバーフロー\n` (atan2 overflow debug `printf`, surrounded by `&sfree missmatch.\n` and `flag:$%4X bx=%d by=%d fp=$%X\n`).

### 3. Built-in English ASCII Strings (already English — verified)

Rendered using the ASCII rows in `wfont_1.psp`, `rnkfnt.psp`, `nentry.psp`, and `spfont.psp`:

- `OPEN.EXE` `0x00A728` / `Q10.EXE` `0x025470`: `"BEST 15 PINBALLERS"`
- `Q10.EXE` `0x0258D8`, `0x0258E4`: `"GAME OVER "`, `"NAME ENTRY"`
- `Q10.EXE` `0x024B84`–`0x024C70` (pointer table at `0x800CE8FC`–`0x800CE928`; subset also in `OPEN.EXE` `0x00A7E4`–`0x00A830`):
  - `"  WELCOME!  "`, `"Dead? or Flip!! "`, `"Get Your Dreams!"`, `"CONGRATULATIONS!"`, `"QTENKAI PASSWORD"`, `"Get Your Dreams?"`, `"Congratulations!"`, `"Qtenkai Password"`, `"Flip!Flip!Flip!!"`, `"Fantastic&amazin"`, `"Pinball Magician"`, `"Subscription PSW"`, `"CHARACTER SELECT"`
  - Note: `"Fantastic&amazin"` is 16 chars (truncated from "amazing" to fit a 16-char fixed display/password-banner width).
- Default high-score ranking initials (`OPEN.EXE` `0x047DD0`, `Q10.EXE` `0x0B3A38`): `"   "`, `"YUN"`, `"TSK"`, `"QSV"`, `"POP"`, etc. (3-char ASCII).
- Memory card filename (`OPEN.EXE` `0x00A6B0`, `Q10.EXE` `0x0257D0`): `bu00:BISLPS-00031Q10S` / `bu10:BISLPS-00031Q10S` (**never modify** — save compatibility!).

## Font & Text Graphics Formats (verified)

### `.psp` Raw Pixel Sheets
Raw linear pixel buffers (no internal header; dimensions determined by uncompressed size and code/loader):

| Uncompressed Size | Dimensions & BPP | Examples |
|---:|---|---|
| `0x02000` (8 KB) | 256×64, 4bpp (128 B/row, low nibble = even x, high nibble = odd x) | `bom.psp`, `ssball.psp`, `ytball.psp`, `mdball.psp` |
| `0x04000` (16 KB) | 256×128, 4bpp | `bswin.psp`, `boss_1..4.psp`, `lastbs.psp`, `bsclea.psp`, `tec_1.psp` |
| `0x07800` (30 KB) | 256×240, 4bpp | `menu.psp`, `rnkfnt.psp` (in `Q10.EXE`), `chrsel.psp`, `selfnt.psp`, `spfont.psp` |
| `0x08000` (32 KB) | 256×256, 4bpp (1 PS1 TPage) | `wfont_1.psp`, `memory.psp`, `rnkfnt.psp` (in PACs), `nentry.psp`, `rnkwin.psp`, `optitl.psp`, `op_etc.psp`, `paswin.psp`, `opfont.psp`, `op_an0..4.psp`, `chrdm0..3.psp`, `edfont.psp`, `ednext.psp`, `fontdata.psp` |
| `0x10000` (64 KB) | 512×256, 4bpp **or** 256×256, 8bpp | **4bpp 512×256:** `edstf0.psp`, `edstf1.psp` (verified visually with `edstf0.psc`); **8bpp 256×256:** stage backgrounds (`bs1b1_1.psp`, `msb1.psp`, etc., `hdr16[10] == 1`) |
| `0x11800` (70 KB) | 320×224, 8bpp | Full-screen backgrounds (`op_bg1.psp`, `kumo.psp`, `anun.psp`, `rnk_bg.psp`, `ed_bg.psp`, `ed_gake.psp`) |

### `.psc` Palettes
512 bytes (`0x200`) = 256 × 16-bit little-endian PS1 BGR555 colors (`R = v&31`, `G = (v>>5)&31`, `B = (v>>10)&31`, `STP = v>>15`; value `0x0000` is transparent). Used as either one 256-color CLUT (8bpp) or up to 16 × 16-color CLUTs (4bpp).

### `.tim` Standard PlayStation TIM Images
Standard PS1 TIM (`magic = 0x00000010`). Used in `OPEN3.PAC` (`op_chr0..2.tim`, 4bpp/8bpp portraits, no text) and `CRT.EXE` (`selct_01.tim` 16bpp, `start_01..03.tim` / `check_03..05,07..09.tim` / `title_01..12,mn.tim` 4bpp, `check_01,02,06.tim` 24bpp). All CRT TIM image blocks are 640×480. The 4bpp headers specify 160 16-bit words per row, four pixels per word.

## Sprite-Blit Text Architecture (Critical Engineering Finding — verified)

Japanese text textures fall into **two categories**:

1. **Whole-card / line-by-line graphics (no code changes needed):**
   - `opfont.psp` (opening story), `edfont.psp` (ending story), `ednext.psp` (epilogue), `edstf0.psp`/`edstf1.psp` (credits), `chrdm1..3.psp` (character profiles), `boss_1..4.psp` & `lastbs.psp` (boss rule cards), `nentry.psp` (3 save/campaign notice lines at bottom), `paswin.psp` (wrong password banner), `rnkwin.psp` ("Password Used" tag), `wfont_1.psp` (`四天王`, `スタート押してね！`), `CRT.EXE` TIMs (`selct_01`, `start_01..03`, `check_09`, `title_01..12`, `title_mn`).
   - These can be redrawn directly within their original pixel bands/rects!

2. **Fragment-atlas sprite sheets driven by inline MIPS UV/width immediates:**
   - **Verified on `memory.psp` (`OPEN.EXE` `0x80055E4C`–`0x80059200` and twin code in `Q10.EXE`):**
     - The memory card UI constructs 36-byte sprite packets (`*(0x80068FBC) + idx*36`: `+4=x`, `+6=y`, `+8=w`, `+10=h`, `+12=tpage`, `+14=u`, `+15=v`, `+16=clut_x`, `+18=clut_y`).
     - Crucially, `memory.psp` **slices substrings out of longer phrases**! For example, `使用する[メモリーカード]を選んで` (`u=0, v=0x78, w=0xF0`) is ALSO sliced at `u=0x40, w=0x70` to draw `メモリーカード` before `１`/`２`/`を使わない`, and `データ`/`ロード`/`セーブ` are similarly sliced from rows at `v=0xA8`/`0xB8`.
     - **Impact for Phase 5:** Blindly replacing rows of `memory.psp` in-place would corrupt sliced substrings! However, `memory.psp` has blank space at `y=216..255` (and `x=112..255, y=216..231`), OR we can update the inline `(u, v, w, x)` immediates in `OPEN.EXE` and `Q10.EXE` (or hook the memory card sprite drawer to draw clean English phrases/ASCII via `rnkfnt.psp`).
   - **Other fragment atlases to measure UV rects in Phase 5 before redrawing:**
     - `op_etc.psp` (title menu: `ゲームプレイ▶`, `スコアランキング`, `ボールスピード`, `ファースト`, `スロー`, `スタート`, `データロード`, `パスワード`, `ニューゲーム`, `ゲームスタート：お待ちください`)
     - `rnkfnt.psp` (button prompts: `で選択`, `で終了`, `で進む`, `で決定`, `で戻る`, `でタイトルへ`, `でキャンセル`, `でゲーム開始`, `でEXIT`, `で回転`)
     - `chrsel.psp` (character select special-move descriptions + class/character names + `使えません`)
     - `bswin.psp` (`あと` + `[number]` + `秒`, `タイムオーバー` — note `あと` and `秒` sit on either side of the dynamic timer digits!)
     - `menu.psp` (`基準点倍率`, `賭け率×=` on the bonus-tally screen)
     - `fontdata.psp` (`CRT.EXE` titler font: `年月日 時分秒 撮影 編集`)
