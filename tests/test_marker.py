"""Fast coverage for the marker engineer's codecs. No emulator required."""
from pathlib import Path
import sys

from PIL import Image
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import extract
import insert
import lettering
import marker
import marker_check
import pac


@pytest.mark.parametrize("data", [
    b"", b"x", b"xyxyxyx", b"M"*8192, bytes(range(256))*48,
    b"AB" + bytes(8190) + b"AB", b"1234567890123456"*3 + b"12345",
])
def test_fresh_parse(data):
    tokens = pac.find_matches(data)
    assert pac.decompress(pac.compress(data, tokens), len(data)) == (data, tokens)


def test_card_limit():
    assert len(insert.encode_title(marker.TITLE)) == 64
    assert insert.encode_title("A x")[:8] == "Ａ　ｘ".encode("shift_jis") + bytes(2)
    with pytest.raises(ValueError):
        insert.encode_title("x"*32)
    with pytest.raises(ValueError):
        insert.encode_title("x\0")


def test_marker_coverage():
    labels = list(marker.labels())
    assert len({code for code, _, _ in labels}) == len(labels)
    assert {f.asset for _, f, _ in labels} == set(extract.GRAPHICS) - marker.LOGOS
    assert all(len(line) == field.cells for _, field, line in labels)
    assert len(lettering.GLYPHS) == 95*5
    masks = [lettering.GLYPHS[i:i+5] for i in range(0,475,5)]
    assert masks[0] == bytes(5) and len(set(masks)) == 95
    assert marker.ASCII in "".join(line[4:] for _, f, line in labels if f.scene == "open_bio_sword")


def test_word_pixels_and_clipping():
    image = Image.new("I", (52,20), 0x1234)
    lettering.stamp(image, (12,2,36,16), "[ID] W", 32768,32767,1,2)
    assert image.crop((0,0,12,20)).getextrema() == (0x1234,0x1234)
    assert image.crop((12,2,48,18)).getextrema() == (32767,32768)
    with pytest.raises(ValueError):
        lettering.stamp(image, (12,2,35,16), "[ID] W", 1,0)
    mask = Image.new("L",(36,16))
    lettering.stamp(mask, (0,0,36,16), "[ID] W", 1,0,1,2)
    shot = mask.point([0,255]+[0]*254)
    assert marker_check.locate(shot, mask) == (1,1)
    assert marker_check.locate(shot.crop((0,0,34,16)), mask) is None
