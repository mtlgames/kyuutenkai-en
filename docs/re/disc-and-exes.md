# Disc Layout, Executables, and Memory Map

All addresses and offsets refer to the verified dump in `rom.sha1` (`Kyuutenkai (Japan)` / SLPS-00031, Technosoft 1995).

## Prior Work and Official Naming

- **Official Japanese title:** 球転界 (*Kyuutenkai*).
- **Official English subtitle:** *Fantastic Pinball* (printed on Technosoft's Japanese retail packaging, disc, and manual; there was no official Western release).
- **Prior fan translation:** A Sega Saturn English patch was released in April 2026 by ShivaSaturn (SegaXtreme). Like this PS1 version, the Saturn port stores virtually all prose and UI text as compressed sprite graphics rather than standard text strings. No PS1 translation patch or PS1-specific RE documentation was found.
- **In-game official English spellings (verified from `rnkwin.psp`, `ssball.psp`, `ytball.psp`, `mdball.psp`):**
  - `SwordShield` (剣士 ソード・シールド)
  - `Yūki Tonae` / `Yuki Tonae` (魔法使い 結城となえ)
  - `Midoran` (竜人 ミドらん)

## Disc Layout (verified via `dumpsxiso` v2.30)

- **Volume ID:** `SLPS00031`, Publisher/Preparer: `TECHNOSOFT`, Creation Date: `1995-02-18`.
- **Track 01 (Mode 2 / 2352):** 2,217 sectors (5,214,384 bytes) — contains all executables, `.PAC` archives, and `.VB` sound banks (24 data files total, plus 23 `.DA` directory entries pointing to CDDA tracks).
- **Identity rebuild (verified by `tests/test_identity.py`):** Run `dumpsxiso -x tree -s layout.xml -e pcm` with the original CUE in a fresh working directory. Keep the XML next to the relative tree. `mkpsxiso` emits a single BIN. Split it at each audio track's `INDEX 00`, preserving its 150-sector pregap. The resulting 24 tracks match `rom.sha1` (323,694,000 bytes total). A separate temporary rebuild checks that a marker written into the extracted `Q10/OPEN.EXE` reaches Track 01.
- **Tracks 02–24 (CDDA Audio):** 23 audio tracks (`DUMMY2.DA`, `MAIN1.DA`, `PSEL.DA`, `MAIN2.DA`, `MAIN3.DA`, `ANIKI.DA`, `ROBOT.DA`, `GYPSY.DA`, `BOSS1.DA`–`BOSS4.DA`, `BOSS5_1.DA`, `BOSS5_2.DA`, `PERFECT.DA`, `ZANNEN.DA`, `RANK.DA`, `GOVER.DA`, `OPENING1.DA`, `CHARA.DA`, `OPENING2.DA`, `ENDING.DA`, `DUMMY.DA`).
- **ISO9660 file lookup (verified via disassembly of `PSX.EXE` `0x800109C4`–`0x80010C38`):**
  - On cold boot, `PSX.EXE` walks its filename table at `0x80016D90` and calls `0x80011D44` (`CdSearchFile`) for every file on disc, caching each file's real LBA and byte size in a resident table at `0x8001ADFC`.
  - **Consequence:** There are **no hardcoded LBAs**. Rebuilding Track 01 with `mkpsxiso` automatically works even when `.PAC` or `.EXE` file sizes change.

## Executables (verified from PS-X EXE headers and disassembly)

`PSX.EXE` remains resident in low RAM (`0x80010000`–`0x8001BFFF`, including its BSS up to `0x80019A34` and shared state/file table at `0x8001A9D0`–`0x8001BFFF`). All four overlay/module EXEs under `Q10/` load at **`0x8001C000`** (`file_offset = ram_addr - 0x8001B800`, after the `0x800`-byte PS-X EXE header).

| File | File Size | RAM Load Range | Entry `pc0` | `$gp` | Role |
|---|---:|---|---|---|---|
| `PSX.EXE` | `0x08000` (32 KB) | `0x80010000`–`0x80017800` | `0x80011048` | `0x800171B0` | Resident launcher, CD file table cache (`0x8001ADFC`), EXE switcher (`0x8001AE80` holds next EXE name) |
| `Q10\OPEN.EXE` | `0x48000` (288 KB) | `0x8001C000`–`0x80063800` | `0x800306C4` | `0x800632B0` | Technosoft logo, memory card select, opening story & character demos, title screen, password entry, score ranking (`OPEN0`–`OPEN3.PAC`, `MEM.PAC`, `RANK.PAC`, `OPEN.VB`) |
| `Q10\Q10.EXE` | `0xB4000` (720 KB) | `0x8001C000`–`0x800CF800` | `0x80041378` | *(none)* | Main pinball engine, character select, pause/bonus menu, main table (`MS.PAC`), 5 boss stages (`BS1`–`BS5.PAC`), memory card save/load (`MEM.PAC`), name entry (`NAME.PAC`), ranking (`RANK.PAC`), `ALL.PAC`, `BOSS.VB` |
| `Q10\END.EXE` | `0x31800` (198 KB) | `0x8001C000`–`0x8004D000` | `0x8002872C` | `0x8004CCA0` | Ending story, staff roll, epilogue (`END0`–`END2.PAC`) |
| `Q10\CRT.EXE` | `0x85800` (534 KB) | `0x8001C000`–`0x800A1000` | `0x80095DEC` | `0x800A0AAC` | Hidden **Technosoft Video Tester V1.0** (TV calibration patterns, audio sweep generator, home-video title cards). Contains a 27-entry embedded `.PAC` at `0x8001C1A4` |

Every one of the four `Q10/*.EXE` binaries begins at `0x8001C000` (file offset `0x800`) with the exact same Technosoft LZ decompressor function (`0x8001C000`–`0x8001C1A0`).

## RAM Buffer Layouts and PAC Size Limits

### `OPEN.EXE` Fixed Buffers (verified at `0x80026170`–`0x800261FC` and `0x800260CC`)
- `0x80080000`–`0x800C0000` (256 KB): Decompression scratch buffer (`[0x80068E64]`, `[0x8006A434]`).
- `0x800C0000`–`0x800C4000` (16 KB): Work buffer (`[0x80067F94]`).
- **`0x800C4000`–`0x800DC000` (96 KB / `0x18000` B):** Fixed load slot (`[0x8006A354]`) for `OPEN1.PAC` (79,556 B), `MEM.PAC` (17,012 B), and `RANK.PAC` (35,668 B). **Important:** Recompressed `OPEN1.PAC` must stay **≤ 98,304 bytes** unless this buffer boundary is moved!
- `0x800DC000`–`0x80144000` (416 KB): Load slot for `OPEN0.PAC` / `OPEN2.PAC` / `OPEN3.PAC` / `OPEN.VB`.
- `0x80180000`–`0x801F0000` (448 KB): `InitHeap(0x80180000, 0x70000)` (`0x800260CC`).

### `Q10.EXE` Dynamic Stage Memory (verified at `0x80045600`–`0x80045640`)
- Dynamically allocates stage memory from end of `Q10.EXE` BSS up to `0x801FBFF0` (~1.1 MB free for stage `.PAC` files and decompressed data).

## Free-Space Candidates (guess — verify with write-watch before code depends on them)

Trailing zero-filled runs inside each EXE's loaded image (candidates only until confirmed unused at runtime):

| EXE | File Range | RAM Range | Size | Notes |
|---|---|---|---:|---|
| `PSX.EXE` | `0x007BC6`–`0x008000` | `0x800173C6`–`0x80017800` | 1,082 B | Tail padding before BSS |
| `OPEN.EXE` | `0x047EE4`–`0x048000` | `0x800636E4`–`0x80063800` | 284 B | Tail padding (`0x045F32`–`0x0461C4` = 658 B is likely zero-initialized data/BSS, do not assume free) |
| `Q10.EXE` | `0x01702A`–`0x017658` | `0x8003282A`–`0x80032E58` | 1,582 B | Gap immediately before embedded PAC `EXE_Q10_17658` (`boss.vh` tail) |
| `Q10.EXE` | `0x0B3BAC`–`0x0B4000` | `0x800CF3AC`–`0x800CF800` | 1,108 B | Tail padding |
| `CRT.EXE` | `0x0853FC`–`0x085800` | `0x800A0BFC`–`0x800A1000` | 1,028 B | Tail padding |

If an EXE-embedded `.PAC` (such as `EXE_Q10_17658` at `0x80032E58`, 1 xref at `0x800ADF50`, or `EXE_CRT_9A4` at `0x8001C1A4`, 4 xrefs at `0x80093CB8`/`0x80093D34`/`0x800945E0`/`0x80094670`) grows past its original slot after recompression, it can either be recompressed tighter or appended to the EXE by extending `t_size` in the PS-X EXE header and updating its pointer xrefs (to be verified against BSS/heap start if needed).

## Hidden Modes and Debug Entry Points (for Phase 2 Debug Tool)

1. **`CRT.EXE` (Technosoft Video Tester V1.0) — verified in emulator (`work/qa/crt_test/sheet.png`):**
   - At `OPEN.EXE` `0x800260F8`–`0x80026140`, `OPEN.EXE` reads both pads and checks `(pad0 | pad1) == 0x010D` (**`L1 + L2 + R1 + SELECT`**).
   - When held during boot, `OPEN.EXE` copies `"CRT.EXE"` (`0x800632B0`) into `0x8001AE80` and returns to `PSX.EXE`, which immediately loads and executes `Q10\CRT.EXE`.
2. **`Q10.EXE` Built-in `DEBUG MENU` — verified in disassembly (`0x80073090`–`0x800732D0`):**
   - Strings at `0x800CC760` (`DEBUG MENU`, `LOAD FROM VRAM`, `STORE TO VRAM`, `POLL HOST MODE`, `PITCHER MODE`, `EXIT REQUEST`, `GPU DEBUG LEV.`, `PLAYER TYPE`, `SE`, `ENEMY SYSTEM MASK`, `BACKGROUND MASK`, `PERFORMANCE DUMP`) and `0x8003EB20` (`DEBUG MENU WAKEUP!!`).
   - Triggered at `0x800730C0` when `[0x800DB4A4] & 0x100` (SELECT) fires while the debug task is active.
3. **EXE Switcher (verified at `OPEN.EXE` `0x80026134`):**
   - Writing any EXE filename (`"OPEN.EXE"`, `"Q10.EXE"`, `"END.EXE"`, `"CRT.EXE"`) to resident string `0x8001AE80` and returning to `PSX.EXE` switches modules cleanly from a cold boot.
