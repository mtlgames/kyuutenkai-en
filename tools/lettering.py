"""Small fixed-pitch Latin face for the Kyuutenkai texture renderer.

Each byte is a seven-bit column (bit zero at the top). The
sixth column separates letters. Render at integer scales in indexed art.
"""
from PIL import Image, ImageDraw


# ASCII in order, eight glyphs per row.
GLYPHS = bytes.fromhex("""
0000000000 00005f0000 0007000700 147f147f14 242a7f2a12 2313086462 3649552250 0000030000
001c224100 0041221c00 14083e0814 08083e0808 0040300000 0808080808 0000600000 4020180601
3e5149453e 00427f4000 6251494946 2241494936 1814127f10 2745454539 3e49494930 0161190701
3649494936 064949493e 0000360000 0040360000 0814224100 1414141414 0041221408 0201510906
3e415d553e 7e0909097e 7f49494936 3e41414122 7f4141221c 7f49494941 7f09090901 3e41495172
7f0808087f 00417f4100 2040413f01 7f08142241 7f40404040 7f020c027f 7f0408107f 3e4141413e
7f09090906 3e4151215e 7f09192946 2649494932 01017f0101 3f4040403f 0718601807 7f2018207f
6314081463 0304780403 6151494543 007f414100 0106182040 0041417f00 0402010204 4040404040
0001020000 2054545478 7f48444438 3844444428 384444487f 3854545418 087e090102 085454543c
7f08040478 00447d4000 2040443d00 007f102844 00417f4000 7c04180478 7c08040478 3844444438
7c14141408 081414187c 7c08040408 4854545424 043f444020 3c4040207c 0c3040300c 3c4038403c
4428102844 0c5050503c 4464544c44 0008364100 00007f0000 0041360800 0804081008
""")


def stamp(image, rect, text, ink, background, sx=1, sy=1, outline=None):
    """Clear exactly one measured field, then centre its lettering."""
    x, y, w, h = rect
    if x < 0 or y < 0 or x + w > image.width or y + h > image.height:
        raise ValueError(f"outside sheet: {rect}")
    width, height = len(text) * 6 * sx, 7 * sy
    if width > w or height > h:
        raise ValueError(f"{text!r} needs {width}x{height} in {rect}")
    mask = Image.new("1", (w, h))
    pen = ImageDraw.Draw(mask)
    for i, ch in enumerate(text):
        if not ' ' <= ch <= '~':
            raise ValueError(f"no glyph: {ch!r}")
        start = (ord(ch) - 32) * 5
        for col, bits in enumerate(GLYPHS[start:start + 5]):
            left = (w - width + sx) // 2 + (6 * i + col) * sx
            for row in range(7):
                if bits & (1 << row):
                    top = (h - height) // 2 + row * sy
                    pen.rectangle((left, top, left + sx - 1, top + sy - 1), fill=1)
    box = (x, y, x + w, y + h)
    image.paste(background, box)
    if outline is not None:
        from PIL import ImageFilter
        image.paste(outline, box, mask.filter(ImageFilter.MaxFilter(3)))
    image.paste(ink, box, mask)
