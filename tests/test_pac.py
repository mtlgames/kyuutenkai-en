"""Small known-answer cases independent of the original dump."""

import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import pac  # noqa: E402


@pytest.mark.parametrize(("stream", "decoded"), [
    # One literal and a five-byte overlapping copy at distance one.
    (bytes.fromhex("59 00 41 01 00 f0 00"), b"A" * 6),
    # A segment break followed by an extended long match.
    (bytes.fromhex("55 00 42 00 f0 01 01 00 09 00 f0 00"), b"B" * 11),
    # The 16th flag bit triggers a reload before the terminator's three bytes.
    (b"\xff\xbf" + bytes(range(14)) + bytes.fromhex("00 00 00 f0 00"), bytes(range(14))),
])
def test_lz_vectors(stream, decoded):
    data, matches = pac.decompress(stream, len(decoded))
    assert data == decoded
    assert pac.compress(data, matches) == stream


def test_changed_data_cannot_silently_reuse_a_stale_match():
    with pytest.raises(ValueError, match="does not fit"):
        pac.compress(b"AAAAAB", [(1, 1, 5)])


def test_archive_offsets_follow_changed_size():
    first = pac.Entry("one.psp", b"a", None, 7, 2, 0)
    second = pac.Entry("two.psp", b"abcabc", [(3, 3, 3)], 8, 2, 123)
    before = pac.pack([first, second])
    first.data = b"abcde"
    after = pac.pack([first, second])
    assert struct.unpack_from("<I", after, 8)[0] == struct.unpack_from("<I", before, 8)[0] + 4
    assert pac.unpack(after) == ([first, second], len(after))
