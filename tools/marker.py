"""Phase 5. Build a separate ID/ruler disc and the width-gate inputs."""
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import struct
import tempfile

from PIL import Image

import build
import extract
import insert
from lettering import stamp

ROOT = build.ROOT
QA = ROOT / "work/qa/marker"
DISC = ROOT / "build/marker"
TITLE = "[OPEN_047DC4]  THE QUICK FOX 31"
ASCII = "".join(map(chr, range(32, 127))) + "  END"
LOGOS = set(extract.GRAPHICS[23:30])


@dataclass(frozen=True)
class Field:
    asset: str
    scene: str
    rect: tuple[int, int, int, int]
    ink: int
    bg: int
    scale: int = 1
    outline: int | None = None

    @property
    def cells(self):
        return self.rect[2] // (6 * self.scale)


def fields():
    """UV rectangles in source pixels. Shared substrings split at every seam."""
    def add(n, scene, rect, ink=15, bg=0, scale=1, outline=None):
        return Field(extract.GRAPHICS[n-1], scene, rect, ink, bg, scale, outline)

    # x endpoints of reusable runs. See docs/re/marker.md for the packet trace.
    for v, cuts in [
        (120, [0,32,64,176,224,240,256]), (136, [0,48,64,128,208,240,256]),
        (152, [0,16,64,96,112,240,256]), (168, [0,32,80,160,176,224,256]),
        (184, [0,48,64,112,160,176,224,256]), (200, [0,144,160,224,256]),
        (216, [0,112]),
    ]:
        for u, end in zip(cuts, cuts[1:]):
            yield add(1, "memory", (u,v,end-u,16), 4, outline=3)
    for v, cuts in [(160,[0,48,96,144]), (176,[0,48,96,192]),
                    (192,[0,96,192]), (208,[0,72]), (224,[0,48])]:
        for u, end in zip(cuts, cuts[1:]):
            yield add(2, "buttons", (u,v,end-u,16), outline=12)
    for u,v,w,s in [(0,0,96,"open_title"),(128,0,128,"open_title"),
                    (0,16,112,"open_title_speed"),(0,32,80,"open_title_speed"),
                    (0,48,48,"open_title_speed"),(48,48,64,"extras"),
                    (128,16,96,"extras"),(128,32,80,"open_title_play"),
                    (128,48,96,"open_title_play"),(0,152,240,"extras")]:
        yield add(3, s, (u,v,w,16), outline=12)
    yield add(4, "extras", (160,152,80,16), outline=3)
    yield add(5, "extras", (0,104,176,16), 14, 10, outline=9)
    for i,w in enumerate([192,176,128]):
        yield add(6, "extras" if not i else "q10_campaign_pw", (0,208+16*i,w,16), outline=10)
    yield add(7, "q10_bonus", (32,112,48,16), 6, outline=1)
    yield add(7, "extras", (96,176,96,16), outline=5)
    for u,v,w in [(136,184,48),(184,184,32),(136,200,48)]:
        yield add(8, "q10_bonus", (u,v,w,16), 12, outline=10)

    # Gs sprites in three character-select descriptions share "power"/"score".
    for u,v,w,s in [(0,0,128,"sword"),(128,0,128,"mido"),(0,16,144,"yuki"),
                    (144,16,48,"sword"),(192,16,61,"sword"),(0,32,48,"yuki"),
                    (48,32,120,"mido"),(0,48,32,"sword"),(32,48,16,"mido"),
                    (48,48,48,"sword"),(96,48,64,"yuki")]:
        yield add(9, "q10_charsel_"+s, (u,v,w,16), outline=13)
    yield add(9, "extras", (166,56,86,16), 15, 10)
    for i,s in enumerate(["sword","yuki","mido"]):
        yield add(9, "q10_charsel_"+s, (i*72+6,148,60,20), 15,12,outline=8)
        yield add(9, "q10_charsel_"+s, (i*72+4,220,64,16), 15,10,outline=13)
    for i in range(5):
        scene = f"q10_boss{i+1}_card"
        for y in [0,24]:
            yield add(10+i, scene, (0,y,192,24), 14, 0, 2)
        yield add(10+i, scene, (88,52,48,16), 15, 1)
        for y in [72,88]:
            yield add(10+i, scene, (16,y,192,16), 15,2,outline=1)
    for u,w in [(64,64),(128,32)]:
        yield add(15, "extras", (u,0,w,32), 15,0,1,1)
    yield add(15, "q10_boss_timeover", (0,64,255,48), 15,0,3,1)

    for n, ys in [(16,[32,48,64,96,112,128,144,160,176]),
                  (20,[32,64,80,96,112,128,160,192,208])]:
        for y in ys:
            yield add(n, ("opening" if n==16 else "ending")+str(y//32), (0,y,256,16), outline=12)
    for i,s in enumerate(["sword","yuki","mido"]):
        for j in range(8 if i==0 else 9):
            y = 19*j - int(i==0 and j>0)
            yield add(17+i, "open_bio_"+s, (0,y,256,16), outline=9 if i==0 else 6)
    for n,y in [(21,0),(21,144),(22,0),(22,176)]:
        yield add(n, f"credits{n}_{y}", (0,y,320,16), outline=1)
    for y in [0,32,48]:
        yield add(23, "end_epilogue", (0,y,256,16), outline=12)
    for x in [32,160]:
        yield add(31, "extras", (x,32,64,8))
    for x, end in zip([0,25,46,65,93,121,148,175,202,229],
                      [25,46,65,93,121,148,175,202,229,256]):
        yield add(32, "stamps", (x,227,end-x,25), 14,0)

    # CRT uses native 640x480 TIMs, with dynamic selection bars and meters.
    for i in range(9):
        yield add(33,"crt_select",(52+168*(i%3),24+147*(i//3),160,18),32768,32767,2)
    yield add(33,"crt_select",(566,24,38,18),32768,32767)
    for i, rows in enumerate([
        [57,137,159,203,225,274,296,318,340,387,409],
        [43,96,118,161,183,225,247,269,291,331,353,375,397,419],
        [46,96,118,156,177,200,222,244,282,304,326,348,388,410,432],
    ]):
        for j,y in enumerate(rows):
            yield add(34+i, f"crt_start{i+1}", (36,y,570,21 if j else 32),
                      0 if j else (2 if i==2 else 1), [4,3,4][i], 2 if j else 3)
    yield add(37,"crt_audio",(574,25,38,18),14,0)
    yield add(37,"crt_audio",(26,76,140,20),2,0,2)
    for y in [81,118,140,162,217,259,281,350,398]:
        yield add(37,"crt_audio",(188,y,414,20),1 if y<200 else 0,13 if y<200 else 11,2)
    for i in range(12):
        yield add(38+i, f"card{i+1}", (20,80,600,320),1,2,8)
        yield add(50,"crt_title_menu",(24+149*(i%4),106+129*(i//4),140,80),3,5,2)
    yield add(50,"crt_title_menu",(571,25,38,18),6,0)


def labels():
    digits = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    torture = ASCII
    for i, field in enumerate(fields()):
        code = digits[i//36] + digits[i%36]
        n = field.cells
        if n < 2:
            raise ValueError(field)
        prefix = f"[{code}]" if n >= 4 else code
        content = (prefix+" The quick brown fox jumps over the lazy dog. "*3)[:n]
        if content.endswith(" "):
            content = content[:-1]+"M"
        if field.scene == "open_bio_sword" and torture:
            line = torture[:n-4]
            torture = torture[len(line):]
            content = (prefix + line).ljust(n, "M")
        yield code, field, content
    if torture:
        raise ValueError("torture line incomplete")


def render(name, image):
    for code, f, content in labels():
        if name == f.asset:
            stamp(image, f.rect, content, f.ink, f.bg, f.scale, min(f.scale*2, f.rect[3]//7), f.outline)


def viewer_pages(tree):
    """Use re-unpacked pixels, with memory.psp palette indices for the viewer."""
    sources = {}
    for _, e in extract.entries(tree):
        if e.name in extract.GRAPHICS and e.name not in LOGOS:
            sources[e.name, extract.dimensions(e)[1]] = e

    def sprite(x, y, w, h, u, v):
        return struct.pack("<IhhhhHBBHHBBB13x", 0x08000000, x,y,w,h,15,u,v,16,480,128,128,128)

    for name in ("memory", "buttons", "extras", "stamps", "save_title"):
        page = Image.new("L", (256,256))
        packets = bytearray()
        if name == "save_title":
            letters = sorted(set(TITLE))
            lookup = b"".join(insert.encode_title(c)[:2] for c in letters)
            (QA/"title_chars.bin").write_bytes(lookup)
            for i, c in enumerate(letters):
                stamp(page, (i*8,0,8,16), c, 3,0,1,2,4)
            for i in range(31):
                packets.extend(sprite(36+8*i,112,8,16,0,0))
        else:
            x = y = row_h = 0
            for f in fields():
                if f.scene != name:
                    continue
                u,v,w,h = f.rect
                if x+w > 256:
                    x,y,row_h = 0,y+row_h+2,0
                if y+h > 208:
                    raise ValueError(f"viewer overflow: {name}")
                src = sources[f.asset, 128 if f.asset == "bswin.psp" else
                              64 if f.asset == "mdball.psp" else
                              240 if f.asset == "chrsel.psp" else 256]
                tile = insert.pixels(src).crop((u,v,u+w,v+h))
                page.paste(tile.point([3 if i == f.ink else 4 if i == f.outline else 0
                                       for i in range(256)]), (x,y))
                packets.extend(sprite(32+x,18+y,w,h,x,y))
                x += w
                row_h = max(row_h,h)
        (QA/f"{name}.bin").write_bytes(insert.encode_pixels(sources["memory.psp",256], page))
        (QA/f"{name}.spr").write_bytes(packets)


def make():
    QA.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=ROOT/"work") as tmp:
        folder = Path(tmp)
        build.extract(folder)
        tree = folder / "tree"
        insert.put_title(tree, TITLE)
        changed = insert.redraw(tree, render)
        expected = Counter(e.name for _, e in extract.entries(tree)
                           if e.name in extract.GRAPHICS and e.name not in LOGOS)
        if Counter(changed) != expected:
            raise ValueError("missed a survey variant or copy")
        viewer_pages(tree)
        print(f"{len(changed)} marked textures, {len(list(fields()))} fields")
        return build.pack_disc(folder, DISC)


if __name__ == "__main__":
    print(make())
