# Kyuutenkai (SLPS-00031) PS1 Memory Card Save Layout

Verified from disassembly of `OPEN.EXE` (`0x80055458`–`0x800558B0`) and `Q10.EXE` (`0x800482BC`–`0x800483B0`, `0x800C4A00`–`0x800C5380`) and confirmed against a game-written card (`work/saves/base.mcd`).

## PS1 Memory Card Container (128 KB `.mcd`)

- **Block 0 (`0x0000`–`0x1FFF`)**: Header frame (`0x0000` = `MC`) + 15 directory frames (`0x0080` + `slot * 0x80`).
  - Directory frame for `BISLPS-00031Q10S` (128 bytes):
    - `+0x00` (`u32`): `0x00000051` (in-use, single-block save)
    - `+0x04` (`u32`): `0x00002000` (8,192 bytes = 1 block)
    - `+0x08` (`u16`): `0xFFFF` (end of chain)
    - `+0x0A` (`20 B`): ASCII filename `BISLPS-00031Q10S\0\0\0\0`
    - `+0x7F` (`u8`): XOR checksum of bytes `0x00..0x7E`
- **Data Block (`block * 0x2000`, size `0x2000`)**: Loaded into resident RAM `0x8001A9E4` (`0x500` bytes read on load, `0x2000` bytes written on save).

## Save Block Payload (`0x0000`–`0x04FF`, RAM `0x8001A9E4`)

No internal game checksum is checked on load; validity is checked by the PS1 memory card directory XOR and the payload magic `0x51533030` (`"00SQ"`) at `+0x200`.

| Offset | Size | Type | Field |
|---:|---:|---|---|
| `0x000` | 4 | bytes | PS1 save header magic: `53 43 13 01` (`SC`, 3 icon frames, 1 block) |
| `0x004` | 64 | Shift-JIS | Save title (original: `8B 85 93 5D 8A 45 00...` = `球転界`) |
| `0x044` | 28 | zeros | Reserved header padding |
| `0x060` | 32 | BGR555 | 16-color icon CLUT |
| `0x080` | 384 | 4bpp | 3 × 16×16 icon frames (128 bytes each) |
| `0x200` | 4 | magic | `30 30 53 51` (`0x51533030` LE = `"00SQ"`) |
| `0x204` | 384 | array[16] | 16 High-Score Ranking entries (24 bytes each; top 15 displayed on `BEST 15 PINBALLERS`) |
| `0x384` | 96 | array[3] | 3 Mid-Game Save slots (32 bytes each) |

### High-Score Ranking Entry (`0x204 + idx * 0x18`, 24 bytes)

| Offset | Size | Type | Field |
|---:|---:|---|---|
| `+0x00` | 2 | `u16` | `pw_flag` (`0` = normal, `1` = password used; displays `パスワード使用` tag) |
| `+0x02` | 2 | `u16` | `char_id` (`0` = SwordShield, `1` = Yuki Tonae, `2` = Midoran) |
| `+0x04` | 8 | `4 × u16` | Stage / boss progress counters (`u2..u5`) |
| `+0x0C` | 4 | `u32` | `play_time_frames` (`3600` frames = 1 minute; displayed as `HH:MM`) |
| `+0x10` | 4 | `u32` | `score` (e.g. `300000000`; max display `999999990`) |
| `+0x14` | 4 | `char[4]` | 3-character ASCII initials + NUL (`"BUG\0"`, `"WWW\0"`) |

### Mid-Game Save Slot (`0x384 + slot * 0x20`, 32 bytes)

Copied into `0x8001A9E0 + 0x3F6..0x412` on Data Load (`Q10.EXE` `0x800C5158`–`0x800C5230`) and applied in `Q10.EXE` `0x800482C8`–`0x800483A8`.

| Offset | Size | Type | Field |
|---:|---:|---|---|
| `+0x00` | 2 | `u16` | `valid` (`1` = occupied, `0` = empty -> shows `NO DATA`) |
| `+0x02` | 2 | `u16` | `balls` (remaining balls -> `0x800D6704`, `0..9`) |
| `+0x04` | 4 | `u32` | `score` (-> `0x800D5E74` & `0x800D9A3C`) |
| `+0x08` | 1 | `u8` | `cleared_bosses` (-> `0x800D7004`, bitmask `0x00..0x0F` for bosses 1–4) |
| `+0x09` | 3 | `3 × u8` | Reserved/extra state (`0x3FD..0x3FF`) |
| `+0x0C` | 4 | `u32` | `bonus_base` (lower u16 -> `0x800D659C`) |
| `+0x10` | 2 | `u16` | `mult1` (-> `0x800D9324`, init `1`) |
| `+0x12` | 2 | `u16` | `mult2` (-> `0x800D816C`, init `1`) |
| `+0x14` | 4 | `u32` | `play_time_frames` (-> `0x800DB4AC`, `3600` frames = 1 minute) |
| `+0x18` | 3 | `3 × u8` | Table counters (-> `0x800D736C`, `0x800D73E4`, `0x800D700C`) |
| `+0x1B` | 1 | `s8` | `char_id` (-> `0x800D7C94`: `0` = SwordShield, `1` = Yuki Tonae, `2` = Midoran) |
| `+0x1C` | 2 | `u16` | `pw_flag` (`0` = normal, `1` = password used) |
| `+0x1E` | 2 | `u16` | `extra_flag` (`0x412`) |
