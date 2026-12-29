"""Kyuutenkai (SLPS-00031) PS1 memory card save editor.

Starts from a game-written .mcd base (never zeros), edits high-score ranking entries
and/or mid-game save slots, and recomputes the PS1 memory card directory XOR checksum.

Usage:
    python -X utf8 tools/debug/save.py dump work/saves/base.mcd
    python -X utf8 tools/debug/save.py edit work/saves/base.mcd work/saves/out.mcd \\
        --slot 0 --char 2 --balls 9 --score 999999990 --bosses 0x0F --minutes 125
    python -X utf8 tools/debug/save.py stress work/saves/base.mcd work/saves
"""
import argparse
import os
import struct
import sys
from pathlib import Path

MCD_SIZE = 131072
BLOCK_SIZE = 0x2000
SAVE_FILENAME = b"BISLPS-00031Q10S"
PAYLOAD_MAGIC = b"00SQ"
CHAR_NAMES = {0: "SwordShield", 1: "Yuki Tonae", 2: "Midoran"}


def find_save_block(buf: bytes) -> tuple[int, int]:
    """Return (dir_slot_index_0_to_14, data_block_offset) for BISLPS-00031Q10S."""
    if len(buf) != MCD_SIZE or buf[:2] != b"MC":
        raise ValueError(f"Not a valid 128 KB PS1 memory card image (len={len(buf)})")
    for slot in range(15):
        dir_off = 0x80 + slot * 0x80
        state = struct.unpack_from("<I", buf, dir_off)[0]
        fname = buf[dir_off + 0x0A : dir_off + 0x1E].split(b"\x00", 1)[0]
        if state == 0x51 and fname == SAVE_FILENAME:
            blk_off = (slot + 1) * BLOCK_SIZE
            if buf[blk_off : blk_off + 2] != b"SC" or buf[blk_off + 0x200 : blk_off + 0x204] != PAYLOAD_MAGIC:
                raise ValueError(f"Slot {slot} header/magic mismatch")
            return slot, blk_off
    raise ValueError(f"{SAVE_FILENAME.decode()} not found in memory card")


def fix_dir_xor(buf: bytearray, slot: int) -> None:
    """Recompute the 1-byte XOR checksum of directory frame `slot`."""
    dir_off = 0x80 + slot * 0x80
    x = 0
    for b in buf[dir_off : dir_off + 0x7F]:
        x ^= b
    buf[dir_off + 0x7F] = x


def set_rank(buf: bytearray, blk_off: int, idx: int, *, name: str | None = None,
             score: int | None = None, minutes: int | None = None,
             char_id: int | None = None, pw_flag: int | None = None) -> None:
    if not (0 <= idx < 16):
        raise ValueError(f"Rank index must be 0..15, got {idx}")
    off = blk_off + 0x204 + idx * 24
    u0, u1, u2, u3, u4, u5, frames, sc = struct.unpack_from("<6H2I", buf, off)
    if pw_flag is not None:
        u0 = pw_flag & 0xFFFF
    if char_id is not None:
        u1 = char_id & 0xFFFF
    if minutes is not None:
        frames = (minutes * 3600) & 0xFFFFFFFF
    if score is not None:
        sc = score & 0xFFFFFFFF
    struct.pack_into("<6H2I", buf, off, u0, u1, u2, u3, u4, u5, frames, sc)
    if name is not None:
        raw = name.encode("ascii")[:3].ljust(3, b" ") + b"\x00"
        buf[off + 20 : off + 24] = raw


def set_slot(buf: bytearray, blk_off: int, slot: int, *, valid: int = 1,
             balls: int = 2, score: int = 0, bosses: int = 0,
             bonus_base: int = 1, mult1: int = 1, mult2: int = 1,
             minutes: int = 0, char_id: int = 0, pw_flag: int = 0) -> None:
    if not (0 <= slot < 3):
        raise ValueError(f"Mid-game slot must be 0..2, got {slot}")
    off = blk_off + 0x384 + slot * 32
    frames = (minutes * 3600) & 0xFFFFFFFF
    struct.pack_into(
        "<HHIB3BIHHI3BbHH",
        buf,
        off,
        valid & 0xFFFF,
        balls & 0xFFFF,
        score & 0xFFFFFFFF,
        bosses & 0xFF,
        0, 0, 0,
        bonus_base & 0xFFFFFFFF,
        mult1 & 0xFFFF,
        mult2 & 0xFFFF,
        frames,
        0, 0, 0,
        char_id,
        pw_flag & 0xFFFF,
        0,
    )


def cmd_dump(args: argparse.Namespace) -> int:
    data = Path(args.mcd).read_bytes()
    slot, blk = find_save_block(data)
    title = data[blk + 4 : blk + 68].split(b"\x00", 1)[0].decode("shift_jis", "replace")
    print(f"{args.mcd}: slot={slot} block=0x{blk:X} title={title!r}")
    print("Rankings:")
    for i in range(15):
        off = blk + 0x204 + i * 24
        pw, ch, _, _, _, _, frames, sc = struct.unpack_from("<6H2I", data, off)
        nm = data[off + 20 : off + 23].decode("ascii", "replace")
        mins = frames // 3600
        print(f"  {i+1:2d}. {nm}  {sc:10d}  {mins//60:02d}:{mins%60:02d}  {CHAR_NAMES.get(ch, ch)}  pw={pw}")
    print("Mid-game slots:")
    for i in range(3):
        off = blk + 0x384 + i * 32
        valid, balls, sc, bosses, _, _, _, bbase, m1, m2, frames, _, _, _, ch, pw, _ = struct.unpack_from(
            "<HHIB3BIHHI3BbHH", data, off
        )
        if valid:
            mins = frames // 3600
            print(f"  slot {i+1}: {CHAR_NAMES.get(ch, ch)}  score={sc}  balls={balls}  bosses=0x{bosses:02X}  time={mins//60:02d}:{mins%60:02d}  pw={pw}")
        else:
            print(f"  slot {i+1}: NO DATA")
    return 0


def cmd_edit(args: argparse.Namespace) -> int:
    buf = bytearray(Path(args.src).read_bytes())
    dir_slot, blk = find_save_block(buf)
    if args.slot is not None:
        set_slot(
            buf, blk, args.slot,
            valid=1, balls=args.balls, score=args.score, bosses=int(args.bosses, 0),
            bonus_base=args.bonus_base, mult1=args.mult1, mult2=args.mult2,
            minutes=args.minutes, char_id=args.char, pw_flag=args.pw,
        )
    if args.rank is not None:
        set_rank(
            buf, blk, args.rank,
            name=args.name, score=args.score, minutes=args.minutes,
            char_id=args.char, pw_flag=args.pw,
        )
    fix_dir_xor(buf, dir_slot)
    out = Path(args.dst)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(buf)
    print(f"wrote {out}")
    return 0


def cmd_stress(args: argparse.Namespace) -> int:
    """Generate the standard stress-save memory cards from a game-written base."""
    base = Path(args.base).read_bytes()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. stress_midgame.mcd: all 3 slots filled (SwordShield, Yuki Tonae, Midoran), max score/balls/time
    buf1 = bytearray(base)
    s1, blk1 = find_save_block(buf1)
    set_slot(buf1, blk1, 0, balls=9, score=999999990, bosses=0x0F, bonus_base=500, mult1=5, mult2=4, minutes=5999, char_id=0, pw_flag=0)
    set_slot(buf1, blk1, 1, balls=1, score=123456700, bosses=0x05, bonus_base=100, mult1=2, mult2=2, minutes=61, char_id=1, pw_flag=1)
    set_slot(buf1, blk1, 2, balls=0, score=0, bosses=0x00, bonus_base=1, mult1=1, mult2=1, minutes=0, char_id=2, pw_flag=0)
    fix_dir_xor(buf1, s1)
    (out_dir / "stress_midgame.mcd").write_bytes(buf1)

    # 2. stress_ranking.mcd: widest initials (WWW), max scores, password-used flags, all 3 characters, + slot 0 mid-game (Midoran)
    buf2 = bytearray(base)
    s2, blk2 = find_save_block(buf2)
    for i in range(15):
        set_rank(
            buf2, blk2, i,
            name="WWW" if i % 2 == 0 else "M.!",
            score=999999990 - i * 10000000,
            minutes=5999 if i == 0 else (i * 65),
            char_id=i % 3,
            pw_flag=1 if i % 2 == 0 else 0,
        )
    set_slot(buf2, blk2, 0, balls=9, score=888888880, bosses=0x07, bonus_base=200, mult1=3, mult2=2, minutes=123, char_id=2, pw_flag=1)
    fix_dir_xor(buf2, s2)
    (out_dir / "stress_ranking.mcd").write_bytes(buf2)

    # 3. full.mcd: every block belongs to some other game ("No Free Space on This Card"). Not named stress_*: it holds
    # no save of ours to load.
    buf3 = bytearray(base)
    for i in range(15):
        off = 0x80 + i * 0x80
        buf3[off : off + 0x80] = struct.pack("<IIH", 0x51, 0x2000, 0xFFFF).ljust(0x80, b"\0")
        name = b"BISLPS-99999QA%02d" % i
        buf3[off + 0x0A : off + 0x0A + len(name)] = name
        fix_dir_xor(buf3, i)
    (out_dir / "full.mcd").write_bytes(buf3)

    print(f"wrote stress_midgame.mcd, stress_ranking.mcd and full.mcd in {out_dir}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_dump = sub.add_parser("dump", help="inspect a .mcd memory card")
    p_dump.add_argument("mcd")
    p_dump.set_defaults(fn=cmd_dump)

    p_edit = sub.add_parser("edit", help="edit a mid-game slot or ranking row")
    p_edit.add_argument("src")
    p_edit.add_argument("dst")
    p_edit.add_argument("--slot", type=int, help="mid-game slot 0..2")
    p_edit.add_argument("--rank", type=int, help="ranking row 0..15")
    p_edit.add_argument("--name", help="3-char ASCII initials (for --rank)")
    p_edit.add_argument("--char", type=int, default=0, choices=[0, 1, 2])
    p_edit.add_argument("--balls", type=int, default=2)
    p_edit.add_argument("--score", type=int, default=0)
    p_edit.add_argument("--bosses", default="0x00")
    p_edit.add_argument("--bonus-base", type=int, default=1)
    p_edit.add_argument("--mult1", type=int, default=1)
    p_edit.add_argument("--mult2", type=int, default=1)
    p_edit.add_argument("--minutes", type=int, default=0)
    p_edit.add_argument("--pw", type=int, default=0, choices=[0, 1])
    p_edit.set_defaults(fn=cmd_edit)

    p_stress = sub.add_parser("stress", help="generate standard stress-test .mcd saves")
    p_stress.add_argument("base")
    p_stress.add_argument("out_dir")
    p_stress.set_defaults(fn=cmd_stress)

    a = ap.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
