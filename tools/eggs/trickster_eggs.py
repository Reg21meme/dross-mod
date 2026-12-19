"""
The Lord of the Flock's spawn egg (Blightwood's trickster, `dross:trickster`), drawn like the other bosses' eggs
(tools/eggs/eggs.py): options for the user to pick, each on vanilla's egg shape, his coat's dark green as the egg
(gold buttons, the red sash), his bleached sack face (5G7 in 5G3's colour: poison-green eyes, a wide black leer), his
brimmed hat, his crows, his scythe.

    python tools/eggs/trickster_eggs.py        the option sheet (and the picked option's texture, once there's a pick)
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from PIL import Image, ImageDraw  # noqa: E402

import eggs  # noqa: E402

ROOT = eggs.ROOT
PREVIEW = os.path.join(ROOT, "boss-previews", "blightwood", "trickster", "spawn_eggs")
PICK = None                    # the user's pick (a label), then its texture goes to the game

COAT = [(22, 34, 22), (32, 48, 30), (44, 64, 38), (58, 82, 48)]       # his coat's dark green, dark to lit
COLOURS = dict(
    o=(196, 160, 70), O=(140, 110, 46),                                 # gold buttons
    R=(134, 30, 26), r=(92, 20, 18),                                    # the sash
    F=(184, 178, 147), f=(146, 140, 112),                               # the bleached sack face
    E=(150, 235, 70), e=(92, 172, 40),                                  # poison-green eyes, a glowing drop
    k=(12, 10, 10), d=(46, 30, 28),                                     # black lips, the dark in the grin
    H=(150, 124, 82), h=(108, 88, 56), b=(118, 28, 24),                 # the hat, its band
    c=(20, 18, 24), C=(44, 40, 52), g=(63, 138, 46), W=(128, 122, 112),  # a crow, its sheen, its Blightwood eye, beak
    S=(168, 158, 140), u=(118, 70, 40), G=(150, 235, 70), w=(92, 66, 42),   # the scythe: blade, rust, edge, snath
    M=(150, 235, 70), m=(94, 170, 40), L=(66, 54, 42), l=(90, 200, 150),    # mist fingers, the lantern
    X=(240, 60, 44), x=(150, 28, 24),                                   # blood-red eyes (his stage 3), their dark rim
    q=(214, 190, 120), Q=(120, 100, 50), j=(40, 90, 36))                # lantern glass, iron, a gourd's green mould


GOURD = [(70, 58, 26), (98, 82, 36), (126, 108, 48), (156, 138, 64)]    # a rotten gourd's skin, dark to lit


def pal(fill=None):
    return {"~": fill or COAT, **COLOURS}


# B1 Coat of Crows: the egg his coat, gold buttons down it, the sash across it, three of his crows perched on it
# (a crow: its eye and head, its beak and body, its tail; facing out)
B1 = [
    "......gc........",
    "......Wcc.......",
    "...gc..cc...cg..",
    "...Wcc.....ccW..",
    "....cc..R..cc...",
    ".......o.R......",
    "..........R.....",
    ".......o...R....",
    "............R...",
    ".......o........",
    "................",
    ".......o........",
    "................",
    ".......o........",
    "................",
    "................"]

# B2 The leer: his hat on top, his bleached sack face with its slanted green eyes and its wide black leer (one corner
# hooked higher), a black streak weeping to a glowing drop, his collar and buttons below
B2 = [
    "................",
    "......hHHh......",
    ".....hHHHHh.....",
    ".....bbbbbb.....",
    ".hHHHHHHHHHHHHh.",
    "....fFFFFFFf....",
    "...fEEfFFfEEf...",
    "..fkFFFFFFFkFf..",
    "..fFkFFFFFFeFf..",
    "..fFFkddddkFFf..",
    "..fFFFkkkkFFFf..",
    "...R.......o....",
    "....R...........",
    ".....R.....o....",
    "................",
    "................"]

# B3 The scythe: his coat egg, the sash, his scythe's snath across it and its rusted crescent of a blade hooked over the
# top, its edge glowing poison green
B3 = [
    ".....uSSSSu.....",
    "...SSGGGGGSuw...",
    "..SG.......w....",
    "..G.......w.....",
    "......R..w......",
    ".......Rw.o.....",
    "........R.......",
    ".......w.R......",
    "......w...Ro....",
    ".....w..........",
    "....w......o....",
    "...w............",
    "..w........o....",
    ".w..............",
    "................",
    "................"]

# B4 Hat of crows: his hat with a crow perched at each end of its brim, his face under it (green eyes, the leer)
B4 = [
    "......hHHh......",
    ".gc..hHHHHh..cg.",
    ".Wcc.bbbbbb.ccW.",
    "..ccHHHHHHHHcc..",
    "....fFFFFFFf....",
    "...fEEfFFfEEf...",
    "...fFFFFFFFFf...",
    "..fkFFFFFFFFkf..",
    "..fFkddddddkFf..",
    "..fFFkkkkkkFFf..",
    "................",
    "....R......o....",
    ".....R..........",
    "......R....o....",
    "................",
    "................"]

# B5 The leer and the scythe: B2's face under his hat, his scythe's blade rising behind the hat, a crow on its brim
B5 = [
    "..........uSSu..",
    "......hHHh..wGS.",
    ".....hHHHHh.w...",
    "..gc.bbbbbb.w...",
    ".hWccHHHHHHHHHh.",
    "....fFFFFFFf.w..",
    "...fEEfFFfEEf...",
    "..fkFFFFFFFkFf..",
    "..fFkFFFFFFeFf..",
    "..fFFkddddkFFf..",
    "..fFFFkkkkFFFf..",
    "...R.......o....",
    "....R...........",
    ".....R.....o....",
    "................",
    "................"]

SACK = [(112, 106, 84), (146, 140, 112), (166, 160, 130), (190, 184, 152)]    # his sack face as the egg's surface
BLOOD = [(36, 14, 14), (60, 20, 18), (88, 26, 22), (116, 34, 28)]            # his coat in stage 3, gone blood-dark

# B6 Sack face: the whole egg is his bleached sack, straw sticking out of the top, stitched brows over slanted green eyes,
# the wide black leer with stitched teeth and stitches at its corners (no hat: the face is the egg, like the Rat King's R1)
B6 = [
    "................",
    ".......hHh.H....",
    ".....hH..Hh.....",
    "................",
    "....kk....kk....",
    "....EEk..kEE....",
    ".....EEk.kEE....",
    "......k...k.....",
    "................",
    "..kkkkkkkkkkkk..",
    "..kdFdFdFdFdFk..",
    "...kkkkkkkkkk...",
    ".....f....f.....",
    "................",
    "................",
    "................"]

# B7 Under the brim: his hat's tall crown and wide brim reaching out past the egg, his face in the brim's shadow: black,
# two glowing green eyes and a thin green grin (the Huntsman's H2 idea: a hat over black, only the eyes lit)
B7 = [
    "......hHHh......",
    "......hHHh......",
    ".....hHHHHh.....",
    ".....bbbbbb.....",
    ".hHHHHHHHHHHHHh.",
    "....kkkkkkkk....",
    "...kkEEkkEEkk...",
    "...kkeekkeekk...",
    "..kkkkkkkkkkkk..",
    "..kkkkkkkkkkkk..",
    "..kkeeeeeeeekk..",
    "...kkkkkkkkkk...",
    "....R......o....",
    ".....R....o.....",
    "................",
    "................"]

# B8 Burst of crows: the egg his coat with a glowing green crack down it, a crow bursting out of each side with its wings
# spread past the egg's outline (the Emberdactyl's A11: wings outside the shape)
# the left half of the burst (cols 0-7); the right half is its mirror image, the crack drawn over the middle
_B8_LEFT = [
    "........",
    "...C....",
    "..cc....",
    ".ccC....",
    "cccC....",
    "gcccC...",
    "WcccC...",
    ".cccC...",
    "..ccc...",
    "...cc...",
    "....C..o",
    ".......R",
    "........",
    "........",
    "........",
    "........"]
_B8_CRACK = {3: 8, 4: 8, 5: 8, 6: 7, 7: 7, 8: 7, 9: 7, 10: 8, 11: 8, 12: 8, 13: 8}
B8 = []
for _y, _l in enumerate(_B8_LEFT):
    _row = list(_l + _l[::-1])
    if _y in _B8_CRACK:
        _row[_B8_CRACK[_y]] = "G"
    B8.append("".join(_row))

# B9 Gourd lantern: the egg one of his rotten gourds, a curled stem and vine on top, patches of green mould, a jack-o'-lantern
# face carved in with poison-green light inside its eyes and its jagged grin
B9 = [
    "........gg......",
    ".......ww..g....",
    "......ww..gg....",
    "................",
    "................",
    "....kE....Ek....",
    "...kEEk..kEEk...",
    ".......kk.......",
    "...j........j...",
    "..kkkkkkkkkkkk..",
    "..kEEkEEEEkEEk..",
    "...kk.kkkk.kk...",
    ".....jj.........",
    "................",
    "................",
    "................"]

# B10 Blood leer: his stage-3 look: B2's face under his hat but his eyes burning blood red, the grin's teeth red-lit,
# his coat gone blood-dark, a crow on the brim
B10 = [
    "................",
    "......hHHh......",
    ".....hHHHHh.....",
    ".....bbbbbb.gc..",
    ".hHHHHHHHHHHHWcc",
    "....fFFFFFFf.cc.",
    "...fXXfFFfXXf...",
    "...kxxFFFFxxk...",
    "..fkFFFFFFFFkf..",
    "..fFkkkkkkkkFf..",
    "..fFkXFXXFXkFf..",
    "...FkkkkkkkkF...",
    ".....R.....o....",
    "....o......R....",
    "................",
    "................"]

# B11 Crossbar: the classic scarecrow: his hat over the sack face, a crossbar running through the egg's middle with its
# ends reaching out past the egg, straw hanging from them (like the Emberdactyl's raised wings out of the shape)
B11 = [
    "......hHHh......",
    ".....hHHHHh.....",
    ".....bbbbbb.....",
    "..hHHHHHHHHHHh..",
    "....fFFFFFFf....",
    "....EEfFFfEE....",
    "...fkFFFFFFkf...",
    "...fFkddddkFf...",
    "..fFFkkkkkkFFf..",
    "HHwwwwwwwwwwwwHH",
    "hH..R.........Hh",
    "h......o.......h",
    "........o.......",
    ".....R..........",
    "................",
    "................"]

# B12 Snath and blade: his sack face peeking out of the coat under a crown of straw, his scythe lying along the egg's
# bottom with its blade rising round the right side past the egg, the edge glowing poison green
_B12_BASE = [
    ".......hHh......",
    "......hHhH......",
    "................",
    "................",
    "....fFFFFFFf....",
    "....EEfFFfEE....",
    "...fkFFFFFFkf...",
    "...fFkddddkFf...",
    "..fFFkkkkkkFFf..",
    "..R.fffffff.....",
    "...R............",
    "....o...........",
    ".....R..........",
    ".....o..........",
    "................",
    "..wwwwwwwwuS...."]
# the blade's inner (glowing) column in each row: a crescent hugging the egg's right side, heel at the snath's end
_B12_BLADE = {1: 11, 2: 11, 3: 12, 4: 12, 5: 13, 6: 13, 7: 14, 8: 14, 9: 14, 10: 14, 11: 13, 12: 13, 13: 12, 14: 10}
B12 = []
for _y, _l in enumerate(_B12_BASE):
    _row = list(_l)
    if _y in _B12_BLADE:
        _x = _B12_BLADE[_y]
        for _dx, _c in enumerate("GSu"):
            if _x + _dx < 16:
                _row[_x + _dx] = _c
    B12.append("".join(_row))

FILLS = {"B6": SACK, "B9": GOURD, "B10": BLOOD}

OPTIONS = [("B1", "Coat of Crows", B1), ("B2", "The leer", B2), ("B3", "The scythe", B3), ("B4", "Hat of crows", B4),
           ("B5", "Leer and scythe", B5), ("B6", "Sack face", B6), ("B7", "Under the brim", B7),
           ("B8", "Burst of crows", B8), ("B9", "Gourd lantern", B9), ("B10", "Blood leer", B10),
           ("B11", "Crossbar", B11), ("B12", "Snath and blade", B12)]


def compose(grid):
    return ["".join(ch if ch != "." else ("~" if eggs.inside(x, y) else ".") for x, ch in enumerate(row))
            for y, row in enumerate(grid)]


def design(label, name, grid):
    return (f"trickster_{label}", name, "", pal(FILLS.get(label)), compose(grid))


def check(label, grid):
    assert len(grid) == 16 and all(len(row) == 16 for row in grid), (label, [len(r) for r in grid])
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            assert ch == "." or ch in COLOURS, (label, ch, x, y)


def main():
    os.makedirs(PREVIEW, exist_ok=True)
    big = 12
    bw = 16 * big + 12
    per = 6
    rows = (len(OPTIONS) + per - 1) // per
    cell = bw + 90
    W = 20 + min(per, len(OPTIONS)) * (bw + 24)
    out = Image.new("RGBA", (W, 44 + rows * cell), (30, 33, 40, 255))
    d = ImageDraw.Draw(out)
    d.text((16, 10), "The Lord of the Flock: spawn egg options", font=eggs.font(20), fill=(235, 238, 245))
    for i, (label, name, grid) in enumerate(OPTIONS):
        check(label, grid)
        im = eggs.draw(design(label, name, grid))
        x = 16 + (i % per) * (bw + 24)
        y0 = 44 + (i // per) * cell
        back = Image.new("RGBA", (bw, bw), (62, 66, 76, 255))
        back.alpha_composite(im.resize((16 * big, 16 * big), Image.NEAREST), (6, 6))
        out.alpha_composite(back, (x, y0))
        d.text((x, y0 + bw + 6), f"{label}  {name}", font=eggs.font(15), fill=(240, 240, 240))
        out.alpha_composite(eggs.slot(im, 3), (x, y0 + bw + 30))
        out.alpha_composite(eggs.slot(im, 2), (x + 66, y0 + bw + 36))
        im.save(os.path.join(PREVIEW, f"{label}.png"))
    out.save(os.path.join(PREVIEW, "options.png"))
    if PICK:
        label, name, grid = next(o for o in OPTIONS if o[0] == PICK)
        eggs.draw(design(label, name, grid)).save(os.path.join(eggs.TEXTURES, "trickster_spawn_egg.png"))
    print("wrote", PREVIEW)


if __name__ == "__main__":
    main()
