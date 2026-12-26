"""Original full-body pixel masters. Run with Python 3 and Pillow."""
from pathlib import Path
import json
from PIL import Image, ImageDraw

SPEC = json.loads((Path(__file__).resolve().parents[1] / "references/pixel-cast.json").read_text(encoding="utf8"))
COLORS = dict(zip("khlbcsdtfraw", (SPEC["palette"][name] for name in
    "ink hair hairLight brown brownLight skin skinShade cloth fold trim shirt accent".split())))

# Heads face right. The far eye is partly hidden by the fringe.
SHORT = """
.....kkkkkkk.....
...kkhhhhhhhkk...
..khhllhhhhhhhk..
..khllhhhlhhhhhkk
.khhhhhhlhhhhhkhk
kkhlhhhhhhkhhhhhk
.khhlhhhkkhhkhhhk
kkhhhhhkhhhkshhk.
.khhhhhkhhksskhk.
.khhhskhkkssssk..
..khksssssssssk..
..khkdssssssssk..
...kkdssssssssk..
.....ksssssssk...
......kkssdkk....
........kkk......
"""
LONG = """
.....kkkkkk......
...kkbbbbbbkk....
..kbbcccccbbbkk..
.kbccccbbbbbbbk..
.kbcbbbbbbcbbbbk.
kbbbbbccbbbbcbbk.
kbcbbbbbbbkbbbbbk
kbbbcbbbbkskbbbbk
kbbbbbbbkssskbbk.
kbbbkbbkssssskbk.
kbbbkssssssssskk.
kbbkdssssssssskbk
kbbkdssssssssskbk
kbbbksssssssskbk.
kbbbbkkdssskkbbk.
kbbbbbbkkkkbbbbk.
"""
JACKET = """
....kkkddkkk....
...kffkaakffk...
..kfttkkkkttfk..
..kfttkhhkttfk..
.kftktkhhktktfk.
.kftktkhhktktfk.
.kttkfkhhkfkttk.
kftkkfkhhkfkkttk
kttkkfkhhkfkkttk
kkkkktkkkktkkkkk
ksskkttkkttkkssk
kddkkkkkkkkkkddk
.kk.kffkkffk.kk.
....kffkkffk....
....kffkkffk....
....kffkkffk....
....kffkkffk....
....kffkkffk....
....kffkkffk....
....kffkkffk....
....kttkkttk....
...kkkkkkkkkk...
...khhhkkhhhk...
...kkkkkkkkkk...
"""
SKIRT = """
....kkkddkkk....
...kttkaakttk...
..kffktaatkffk..
..kfttkkkkttfk..
.kftktkaaktktfk.
.kftktkaaktktfk.
.kttktkaaktkttk.
kftkktkaaktkkttk
kttkktkaaktkkttk
kkkkkkkkkkkkkkkk
ksskkftfftfkkssk
kddkttfttfttkddk
.kkkttfttfttkkk.
...kkkkkkkkkk...
....ksskkssk....
....kddkkddk....
....kkkkkkkk....
....kthkkhtk....
....kthkkhtk....
....kthkkhtk....
....kttkkttk....
...kkkkkkkkkk...
...khhhkkhhhk...
...kkkkkkkkkk...
"""


def sprite(long_hair=False, reach=False, blink=False, left=False, petite=False):
    """32x48 RGBA. Both feet land on row 43. Mirror the entire pose."""
    im = Image.new("RGBA", SPEC["grid"])
    draw = ImageDraw.Draw(im)

    def tile(rows, x, y, width):
        for j, row in enumerate(rows.strip().splitlines()):
            if len(row) != width:
                raise ValueError((row, len(row), width))
            for i, ch in enumerate(row):
                if ch != ".":
                    draw.point((x+i, y+j), COLORS[ch])

    def rect(x, y, u, v, color):
        draw.rectangle((x,y,u,v), COLORS[color])

    if long_hair:
        for j in range(15):
            x = 7 - min(2,j//4)
            rect(x,18+j,30-x,18+j,"k")
            rect(x+1,18+j,29-x,18+j,"b")
            rect(x+2,18+j,x+2,18+j,"c")
            rect(28-x,18+j,28-x,18+j,"c")
        rect(7,33,10,33,"k")
        rect(20,33,23,33,"k")
    tile(SKIRT if long_hair else JACKET,8,20,16)
    tile(LONG if long_hair else SHORT,7,4,17)
    ew,eh = SPEC["eyeSize"]
    rect(12,13,20,16,'s')
    rect(13,12,14,12,'s')
    rect(18,12,19,12,'s')
    for x in (13,18):
        rect(x,13+((eh-1) if blink else 0),x+ew-1,12+eh,"k")
    rect(16,17,17,17,"d")
    if reach:
        # Repose the inner arm; keep the shoulder and the outer hand.
        draw.rectangle((21,24,23,32), fill=COLORS["b"] if long_hair else (0,0,0,0))
        rect(20,24,20,31,"k")
        rect(20,23,23,27,"k")
        rect(21,24,22,26,"f")
        rect(22,25,28,28,"k")
        rect(22,26,25,27,"t")
        rect(27,26,28,27,"s")
        rect(29,26,29,27,"k")
        if long_hair:
            rect(26,23,31,23,"k")
            rect(26,24,30,24,"w")
            rect(28,25,28,26,"s")
    if petite:
        # Remove two rows from the lower legs. Preserve the common baseline.
        top = im.crop((0, 0, 32, 37))
        draw.rectangle((0, 0, 31, 38), fill=(0,0,0,0))
        im.paste(top, (0, 2))
    return im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if left else im


def enlarge(im, scale):
    if type(scale) is not int or scale < 1:
        raise ValueError("scale must be a positive integer")
    return im.resize((im.width*scale,im.height*scale), Image.Resampling.NEAREST)


if __name__ == "__main__":
    sheet = Image.new("RGB",(104,60),"#565966")
    ImageDraw.Draw(sheet).rectangle((0,52,103,59),fill="#797b84")
    for girl, x in ((False,13),(True,59)):
        sheet.paste(a := sprite(girl,left=girl,petite=girl),(x,8),a)
    enlarge(sheet,10).save("PixelPair.png")
