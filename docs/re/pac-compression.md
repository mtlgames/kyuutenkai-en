# PAC Archives and Technosoft LZ Compression

All facts below are **verified** against the game's own MIPS decompressor at `0x8001C000` (present identically in `OPEN.EXE`, `Q10.EXE`, `END.EXE`, and `CRT.EXE`) and tested across **all 301 entries** (248 in 17 disc `.PAC` files + 53 in 6 EXE-embedded `.PAC` archives) with 100% exact `usize` and `csize` verification and 299/299 recompress+decompress roundtrip verification.

## `.PAC` Container Format (verified)

Little-endian binary archive:

```text
Offset 0x00:       u32 count
Offset 0x04:       u32 data_offsets[count]   // offsets from PAC start to each entry's 16-byte data header
```

Immediately preceding each `data_offsets[i]` (at `data_offsets[i] - 0x1C`) is a **28-byte (`0x1C`) entry metadata header**:

| Rel Offset | Type | Field | Notes |
|---:|---|---|---|
| `0x00` | `u8[12]` | `obf_name` | NUL-terminated 8.3 filename where every non-zero byte is shifted by **`+0x40`** (`char = (b - 0x40) & 0xFF`). E.g. `ad a5 ad af b2 b9 6e b0 b3 b0 00 00` = `"memory.psp"`. |
| `0x0C` | `u32` | `usize` | Uncompressed payload size in bytes. |
| `0x10` | `u32` | `csize` | Exact compressed bitstream length in bytes (equals `usize` when uncompressed). |
| `0x14` | `u32` | `timestamp` | 32-bit Unix epoch timestamp (Jan–Feb 1995). |
| `0x18` | `u16` | `comp_flag` | `0x0003` = Technosoft LZ compressed, `0x0000` = uncompressed. |
| `0x1A` | `u16` | `version` | Always `0x0002`. |

At `data_offsets[i]` sits a **16-byte (`0x10`) payload header**, followed immediately by `csize` bytes of payload data. Pad to a 4-byte boundary with the first 0–3 bytes of ASCII `012` (verified across all 301 entries, including the last entry of each archive).

| Rel Offset | Type | Field | Notes |
|---:|---|---|---|
| `0x00` | `u32` | `block_size` | `align4(csize + 0x10)` — total payload block size including this 16-byte header. |
| `0x04` | `u32` | `comp_type` | `3` = Technosoft LZ, `0` = raw/uncompressed. |
| `0x08` | `u32` | `asset_type` | Used by stage loader (`ALL.PAC`, `MS.PAC`, `BS1`–`BS5.PAC`): `0`=`.mpp`, `1`=`.kps`, `2`=`.psp`, `3`=`.psc`, `4`=`.tdb`, `5`=`.flp`, `6`=`.set`, `7`=`.qpl`, `8`=`.anm`, `9`=`.ban`, `0x0A`=`.sev`, `0x0C`=`.pan`, `0x8B`=`.vb`. Zero in `OPEN*`, `END*`, `MEM`, `RANK`, `NAME`, and `CRT` PACs. |
| `0x0C` | `u32` | `vram_meta` | VRAM upload destination / CLUT coords in stage PACs (`ALL`/`MS`/`BS1`–`BS5`); `0` in menu/cutscene PACs (where code passes VRAM coords explicitly). |

## Technosoft Type-3 LZ Compression (verified from `0x8001C000`–`0x8001C1A0`)

A Kosinski-family LZSS stream using **16-bit little-endian bitfields** read LSB-first:

- **Bit reader:** Starts by reading a 16-bit LE word `bits`, `cnt = 16`. Each `get_bit()` decrements `cnt`, returns `bits & 1`, shifts `bits >>= 1`, and **immediately** when `cnt == 0` reads the next 16-bit LE word and resets `cnt = 16`.
  - *Note on timing:* Reload happens *after* consuming the 16th bit (before reading literal/distance bytes for the current token), matching `0x8001C01C`–`0x8001C044`.
- **Tokens:**
  - Bit `1`: **Literal** — copy 1 byte from `src` to `dst`.
  - Bits `0, 0`: **Short back-reference**
    - Read 2 bits (`b_hi`, `b_lo`, MSB-first): `length = ((b_hi << 1) | b_lo) + 2` (range **2..5**).
    - Read 1 byte `dist` (unsigned `1..255`; note: unlike Mega Drive Kosinski, `dist` is positive and subtracted via `subu $a3, $a1, $t1`).
  - Bits `0, 1`: **Long back-reference / EOF**
    - Read 2 bytes `b0, b1`.
    - `dist = b0 + ((b1 & 0xF8) << 5)` (13-bit unsigned distance, range **1..8191**).
    - `low3 = b1 & 7`:
      - If `low3 != 0`: `length = low3 + 2` (range **3..9**).
      - If `low3 == 0`: read extra byte `v0`:
        - `v0 == 0`: **End of stream** (standard terminator bytes are `00 F0 00`).
        - `v0 == 1`: **No-op / segment break** (continue main loop without copying).
        - `v0 >= 2`: `length = v0 + 1` (range **3..256**).
- **Copy loop:** Copies `length` bytes one byte at a time from `dst - dist` to `dst` (overlapping RLE copies with `dist < length` are supported and used).
- **Recompression test (verified):** A greedy longest-nearest Python compressor passed bit-exact decompress roundtrip on **299/299** compressed entries (total 1,955,140 B vs original 1,919,918 B, 101.83%).
- **Identity build (verified):** `tools/pac.py` decodes each payload and records the original match offsets, distances, lengths and segment breaks. It regenerates literal bytes, control words, back-references, terminators, headers and offsets. `tools/build.py` compares every rebuilt archive with its original byte range before packing the disc. All 299 streams use `00 F0 00` for EOF and their 11 segment breaks use `00 F0 01`. Edited assets will need fresh match selection when the original matches no longer describe the data.

## Complete Archive Inventory (23 PACs, 301 entries, 233 unique contents)

### Disc `.PAC` Files (17 files, 248 entries)

| File | Size | Entries | Contents |
|---|---:|---:|---|
| `Q10\ALL.PAC` | 512,380 B | 6 | `wfont_1.psp`, `bom.psp`, `wfont_1.psc` (raw), `wfont_2.psc`, `qt_sound.sev`, `main.vb` (raw) |
| `Q10\MS.PAC` | 253,688 B | 25 | Main table graphics (`msk_1..2`, `msc0_1..4`, `msc1_1..2`, `msc3_1..3`, `msb1`, `kumos_1`), physics/maps/palettes |
| `Q10\BS1.PAC` | 133,508 B | 31 | Boss 1 (Harpy) graphics, portraits (`bsw1_1`, `bswp1..3_1`), timer/time-over (`bswin.psp`), maps/data |
| `Q10\BS2.PAC` | 91,104 B | 26 | Boss 2 (Usako) graphics, portraits, `bswin.psp`, maps/data |
| `Q10\BS3.PAC` | 113,508 B | 31 | Boss 3 (Succubus) graphics, portraits, `bswin.psp`, maps/data |
| `Q10\BS4.PAC` | 105,280 B | 26 | Boss 4 (Satan) graphics, portraits, `bswin.psp`, maps/data |
| `Q10\BS5.PAC` | 180,184 B | 30 | Final Boss (Demon King Borbin) graphics, portraits, `bswin.psp`, maps/data |
| `Q10\MEM.PAC` | 17,012 B | 4 | `memory.psp`, `memory.psc`, `rnkfnt.psp`, `rnkfnt.psc` |
| `Q10\RANK.PAC` | 35,668 B | 5 | `rnkwin.psp`, `rnk_bg.psp`, `rnk_bg.psc`, `rnkfnt.psp`, `rnkfnt.psc` |
| `Q10\NAME.PAC` | 15,536 B | 3 | `rnkfnt.psp`, `rnkfnt.psc`, `nentry.psp` |
| `Q10\OPEN0.PAC` | 109,048 B | 5 | `open.vh`, `tec_1.psp`, `tec.psc`, `ts.tmd`, `sky256.img` (Technosoft 3D logo) |
| `Q10\OPEN1.PAC` | 79,556 B | 16 | Ranking, memory card, title BG, `optitl.psp`, `opmaru.psp`, `op_etc.psp`, `paswin.psp` |
| `Q10\OPEN2.PAC` | 37,484 B | 10 | `opfont.psp` (opening story), `anun.psp`, `op_an0`–`op_an4.psp` (title kanji anim), palettes |
| `Q10\OPEN3.PAC` | 71,284 B | 11 | `op_chr0`–`op_chr2.tim` (portraits), `chrdm0.psp` (mini logo), `chrdm1`–`chrdm3.psp` (character bios) |
| `Q10\END0.PAC` | 60,884 B | 14 | Ending BGs, `edfont.psp` (ending story), `edstf0.psp`, `edstf1.psp` (staff roll), palettes |
| `Q10\END1.PAC` | 24,844 B | 3 | `tec_1.psp`, `tec.psc`, `ts.tmd` (ending Technosoft logo) |
| `Q10\END2.PAC` | 2,204 B | 2 | `ednext.psp`, `ednext.psc` (epilogue) |

### EXE-Embedded `.PAC` Archives (6 archives, 53 entries)

| EXE | File Offset | RAM Address | Entries | Contents |
|---|---:|---|---:|---|
| `Q10\OPEN.EXE` | `0x0009A4` | `0x8001C1A4` | 1 | `q_icon.psx` (3-frame 16×16 4bpp memory card icon + 32 B CLUT) |
| `Q10\Q10.EXE` | `0x0024E0` | `0x8001DCE0` | 12 | `ssball.psp`, `ytball.psp`, `mdball.psp`, `sword_1..2.psp`, `tonae_1..2.psp`, `mido_1..2.psp`, 3 `.anm` |
| `Q10\Q10.EXE` | `0x0167B4` | `0x80031FB4` | 1 | `boss.vh` |
| `Q10\Q10.EXE` | `0x017658` | `0x80032E58` | 11 | `menu.psp`, `boss_1..4.psp`, `lastbs.psp`, `rnkfnt.psp` (256×240!), `chrsel.psp`, `bsclea.psp`, `selfnt.psp`, `spfont.psp` |
| `Q10\Q10.EXE` | `0x022780` | `0x8003DF80` | 1 | `q_icon.psx` (identical copy) |
| `Q10\CRT.EXE` | `0x0009A4` | `0x8001C1A4` | 27 | `fontdata.psp`, `selct_01.tim`, `start_01..03.tim`, `check_01..09.tim`, `title_01..12.tim`, `title_mn.tim` |

## Critical Duplicate Assets (every copy must be patched together)

| Asset | Copies | Locations |
|---|---:|---|
| `bswin.psp` | 5 | `BS1[25]`, `BS2[20]`, `BS3[25]`, `BS4[20]`, `BS5[24]` (byte-identical) |
| `rnkfnt.psp` | 5 | `OPEN1[3]`, `MEM[2]`, `RANK[3]`, `NAME[0]` (all 256×256, byte-identical) **+ `Q10.EXE` `0x17658[6]`** (256×240 trimmed variant, same Japanese rows!) |
| `memory.psp` | 2 | `OPEN1[5]`, `MEM[0]` (byte-identical) |
| `rnkwin.psp` | 2 | `OPEN1[0]`, `RANK[0]` (byte-identical) |
| `q_icon.psx` | 2 | `OPEN.EXE` `0x9A4[0]`, `Q10.EXE` `0x22780[0]` (byte-identical; no text) |
