"""Unit tests for the PS1 memory card save editor (tools/debug/save.py)."""
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "debug"))
import save as save_mod  # noqa: E402


def _make_minimal_mcd() -> bytearray:
    """Build a minimal valid 128 KB PS1 .mcd with a BISLPS-00031Q10S entry in slot 0."""
    buf = bytearray(save_mod.MCD_SIZE)
    buf[0:2] = b"MC"
    dir_off = 0x80
    struct.pack_into("<IIH", buf, dir_off, 0x51, 0x2000, 0xFFFF)
    buf[dir_off + 0x0A : dir_off + 0x0A + len(save_mod.SAVE_FILENAME)] = save_mod.SAVE_FILENAME
    save_mod.fix_dir_xor(buf, 0)
    blk = 0x2000
    buf[blk : blk + 4] = b"SC\x13\x01"
    buf[blk + 0x200 : blk + 0x204] = save_mod.PAYLOAD_MAGIC
    return buf


def test_find_and_edit_slot_and_rank(tmp_path):
    src = tmp_path / "base.mcd"
    src.write_bytes(_make_minimal_mcd())

    data = bytearray(src.read_bytes())
    slot, blk = save_mod.find_save_block(data)
    assert slot == 0 and blk == 0x2000

    save_mod.set_rank(data, blk, 0, name="WWW", score=999999990, minutes=125, char_id=2, pw_flag=1)
    save_mod.set_slot(data, blk, 1, balls=9, score=888888880, bosses=0x0F, minutes=61, char_id=1, pw_flag=1)
    save_mod.fix_dir_xor(data, slot)

    # Verify directory XOR
    x = 0
    for b in data[0x80:0xFF]:
        x ^= b
    assert data[0xFF] == x

    # Verify ranking entry 0
    pw, ch, _, _, _, _, frames, sc = struct.unpack_from("<6H2I", data, blk + 0x204)
    assert (pw, ch, frames, sc) == (1, 2, 125 * 3600, 999999990)
    assert data[blk + 0x204 + 20 : blk + 0x204 + 24] == b"WWW\x00"

    # Verify mid-game slot 1
    off = blk + 0x384 + 32
    valid, balls, sc2, bosses, _, _, _, _, _, _, frames2, _, _, _, ch2, pw2, _ = struct.unpack_from(
        "<HHIB3BIHHI3BbHH", data, off
    )
    assert (valid, balls, sc2, bosses, frames2, ch2, pw2) == (1, 9, 888888880, 0x0F, 61 * 3600, 1, 1)


def test_stress_generation(tmp_path):
    base = tmp_path / "base.mcd"
    base.write_bytes(_make_minimal_mcd())
    out_dir = tmp_path / "out"
    rc = save_mod.cmd_stress(type("A", (), {"base": str(base), "out_dir": str(out_dir)})())
    assert rc == 0
    for name in ("stress_midgame.mcd", "stress_ranking.mcd"):
        p = out_dir / name
        assert p.exists() and p.stat().st_size == save_mod.MCD_SIZE
        slot, blk = save_mod.find_save_block(p.read_bytes())
        assert slot == 0 and blk == 0x2000
