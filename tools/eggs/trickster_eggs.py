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
    M=(150, 235, 70), m=(94, 170, 40), L=(66, 54, 42), l=(90, 200, 150))    # mist fingers, the lantern


def pal():
    return {"~": COAT, **COLOURS}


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

OPTIONS = [("B1", "Coat of Crows", B1), ("B2", "The leer", B2), ("B3", "The scythe", B3), ("B4", "Hat of crows", B4),
           ("B5", "Leer and scythe", B5)]


def compose(grid):
    return ["".join(ch if ch != "." else ("~" if eggs.inside(x, y) else ".") for x, ch in enumerate(row))
            for y, row in enumerate(grid)]


def design(label, name, grid):
    return (f"trickster_{label}", name, "", pal(), compose(grid))


def check(label, grid):
    assert len(grid) == 16 and all(len(row) == 16 for row in grid), (label, [len(r) for r in grid])
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            assert ch == "." or ch in COLOURS, (label, ch, x, y)


def main():
    os.makedirs(PREVIEW, exist_ok=True)
    big = 12
    bw = 16 * big + 12
    W = 20 + len(OPTIONS) * (bw + 24)
    out = Image.new("RGBA", (W, bw + 150), (30, 33, 40, 255))
    d = ImageDraw.Draw(out)
    d.text((16, 10), "The Lord of the Flock: spawn egg options", font=eggs.font(20), fill=(235, 238, 245))
    for i, (label, name, grid) in enumerate(OPTIONS):
        check(label, grid)
        im = eggs.draw(design(label, name, grid))
        x = 16 + i * (bw + 24)
        back = Image.new("RGBA", (bw, bw), (62, 66, 76, 255))
        back.alpha_composite(im.resize((16 * big, 16 * big), Image.NEAREST), (6, 6))
        out.alpha_composite(back, (x, 44))
        d.text((x, 44 + bw + 6), f"{label}  {name}", font=eggs.font(15), fill=(240, 240, 240))
        out.alpha_composite(eggs.slot(im, 3), (x, 44 + bw + 30))
        out.alpha_composite(eggs.slot(im, 2), (x + 66, 44 + bw + 36))
        im.save(os.path.join(PREVIEW, f"{label}.png"))
    out.save(os.path.join(PREVIEW, "options.png"))
    if PICK:
        label, name, grid = next(o for o in OPTIONS if o[0] == PICK)
        eggs.draw(design(label, name, grid)).save(os.path.join(eggs.TEXTURES, "trickster_spawn_egg.png"))
    print("wrote", PREVIEW)


if __name__ == "__main__":
    main()
