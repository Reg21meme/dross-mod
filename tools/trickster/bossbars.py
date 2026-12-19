"""
The Lord of the Flock's boss bar, one look for each of his stages (the user's picks, November 29, 2026; in the game since
December 18, 2026: "use the updated boss bars now that I have the 3 versions"):

  stage1  his head risen under his hat on the crossbar, its eyes green         (lang key boss.dross.trickster.bar.stage1)
  stage2  his crows come, one on his hat; a sicker green                       (boss.dross.trickster.bar.stage2)
  stage3  his eyes burn red, his crows' beaks red, the straw smoulders, red     (boss.dross.trickster.bar.stage3)

drawn with the Huntsman's boss bar pixel tools (tools/huntsman/barkit.py) the way the other bosses' bars were. Each look
is three canvases: the empty bar, the full bar (the same frame, its inside filled) and the decorations drawn over both.
Plague colours (blight green, rot, straw, his coat's green, his crows' black); never the Dross's blue.

    python tools/trickster/bossbars.py      (--previews-only: only the picture)

It writes:
  assets/dross/textures/gui/trickster_bar.png                       the three looks' parts: empty bar, full bar, decorations
  boss/client/TricksterBarArt.java                                  (generated) where each part is and where it's drawn
  boss-previews/blightwood/trickster/bossbars/boss_bar.png          the three at full and nearly half, drawn 3x

How the game draws a look (boss/client/DrossBossBars, like the Emberdactyl's): Minecraft's bar sits at (x, y), 182 x 5,
its name 9 pixels above. Move it down by max(0, -nameY - 9) so its name stays on the screen; draw the empty bar; the full
bar over it cut off at the health (its columns from fillLeft for round(progress * fillWidth) pixels, at the same offset);
the decorations on top; the name centred on x + 91 at nameY; then leave height pixels before the next bar. The three
looks share their name's height and the room they take, so a stage changing never moves anything.
"""
import os
import random
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "huntsman"))

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from barkit import BAR_H, BAR_W, CENTRE_X, FONT, NAME_ABOVE, Canvas, blit, ellipse, hexes, look_parts  # noqa: E402

OUT_DIR = os.path.join(ROOT, "boss-previews", "blightwood", "trickster", "bossbars")
ASSETS = os.path.join(ROOT, "src", "main", "resources", "assets", "dross")
TEX_PATH = os.path.join(ASSETS, "textures", "gui", "trickster_bar.png")
JAVA_PATH = os.path.join(ROOT, "src", "main", "java", "com", "reg21meme", "dross", "boss", "client", "TricksterBarArt.java")
NAME_GAP = 1                # pixels of air between decorations under the name and the name's shadow
BAR_GAP = 5                 # pixels between one bar's art and the next bar's name (vanilla: 5)
MAX_ART_W, MAX_ART_H = 240, 48   # every look fits in this (checked on every build; the screen is at least 320 wide)
TEX_W = 256
PART_GAP = 2
NAME = "Lord of the Flock"
NAME_COLOUR = (206, 240, 150)

FILL = hexes("#c4f27a", "#94dc48", "#64b42e", "#468a22", "#2e5e18")        # blight green, top row to bottom row
EMPTY = hexes("#20261a", "#161b12", "#0e110b")
CROW = hexes("#0c0b0f", "#18161d", "#2a2632", "#3e384a")                   # a crow: black to its sheen
BEAK, EYE, CLAW = (96, 92, 86), (63, 138, 46), (70, 64, 54)
RED_BEAK = (170, 34, 26)        # stage 3's crows' beaks (the user: "only the red beak for stage 3")
WOOD = hexes("#7a5a36", "#5c4226", "#3e2c18", "#261a0e")
STRAW = hexes("#e8d48a", "#c8b062", "#9c8442")
SACK = hexes("#c4bc9c", "#b8b293", "#8c8668", "#5f5944")
COAT = hexes("#3a5230", "#2c4026", "#1e2c1a", "#121c10")
RED = hexes("#9a2a22", "#6e1a16")
RUST = hexes("#a86a3e", "#7a4426", "#4e2a16")
BONE = hexes("#d6ccb0", "#b0a68a")
GLOW = (150, 235, 70)
OUTLINE = (8, 9, 6)


def frame(rails):
    """The empty and the full bar: a 1-px rail round it in `rails` (lit top, dark bottom), its inside empty or filled."""
    e, f = Canvas(), Canvas()
    for c in (e, f):
        c.rect(-1, -1, BAR_W, -1, rails[1])
        c.rect(-1, BAR_H, BAR_W, BAR_H, rails[-1])
        c.rect(-1, 0, -1, BAR_H - 1, rails[2])
        c.rect(BAR_W, 0, BAR_W, BAR_H - 1, rails[2])
    for y in range(BAR_H):
        e.rect(0, y, BAR_W - 1, y, EMPTY[min(y, 2)])
        f.rect(0, y, BAR_W - 1, y, FILL[y])
    return e, f


def sprite(d, rows, x, y, colours, flip=False):
    """Pixel art from text rows at (x, y), flipped left-right if asked ('.' leaves the pixel)."""
    w = max(len(r) for r in rows)
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != ".":
                d.px(x + (w - 1 - i if flip else i), y + j, colours[ch])


# a crow perched, facing right (its claws on the line under it)
CROW_PERCHED = [
    "..kk...",
    ".kkKeW.",
    "kkkKk..",
    "kkKKk..",
    ".kkkkk.",
    "kk.kk..",
    "...cc..",
]
CROW_COLOURS = {"k": CROW[1], "K": CROW[3], "e": EYE, "W": BEAK, "c": CLAW}


def crows_on(d, xs, top=-7, flips=()):
    for i, x in enumerate(xs):
        sprite(d, CROW_PERCHED, x, top, CROW_COLOURS, flip=i in flips)


def straw(d, x, y, dirn, seed):
    rnd = random.Random(seed)
    for k in range(7):
        ang = rnd.uniform(-0.9, 0.9)
        length = rnd.randint(3, 6)
        for t in range(length):
            d.px(x + dirn * t, int(round(y + ang * t)), STRAW[(k + t) % 3])


# ---------------------------------------------------------------- the designs


def d1_pole():
    """1 Scarecrow's crossbar: the bar a weathered wooden crossbar, straw bursting out of both ends, three of his
    crows perched along it."""
    e, f = frame(WOOD)
    d = Canvas()
    for x in range(-1, BAR_W + 1, 9):
        d.px(x, -1, WOOD[0])
    straw(d, -2, 2, -1, 1)
    straw(d, BAR_W + 1, 2, 1, 2)
    crows_on(d, [14, 86, 160], flips=(2,))
    d.outline(OUTLINE)
    return e, f, d


WING = [
    "......kkk",
    "....kkKKk",
    "..kkKKkk.",
    ".kKKkkk..",
    "kKkkkk...",
    "kkk.kk...",
    "k...k....",
]


def d2_wings():
    """2 Crow's wings: black feathered rails, a crow's spread wing out from each end, a crow's head on top in the
    middle with its glowing eye."""
    e, f = frame(CROW)
    d = Canvas()
    sprite(d, WING, -10, -4, CROW_COLOURS)
    sprite(d, WING, BAR_W + 1, -4, CROW_COLOURS, flip=True)
    head = ["..kkkk...", ".kkKKkk..", "kkKekKkWW", ".kkkkkk..", "...kk...."]
    sprite(d, head, int(CENTRE_X) - 4, -6, CROW_COLOURS)
    d.outline(OUTLINE)
    return e, f, d


FACE = [
    "...ssssss...",
    ".sSSSSSSSSs.",
    "sSggSSSSggSs",
    "sSSSSSSSSSSs",
    "skSSSSSSSSks",
    "sSkddddddkSs",
    ".sSkkkkkkSs.",
]
FACE_COLOURS = {"s": SACK[2], "S": SACK[1], "g": GLOW, "k": OUTLINE, "d": (46, 30, 28)}


def d3_grin():
    """3 His leer: stitched sackcloth rails, his bleached sack face in the middle over the bar (slanted green eyes, the
    wide black leer), a stitch every few pixels."""
    e, f = frame(SACK)
    d = Canvas()
    for x in range(1, BAR_W, 6):
        d.px(x, -1, SACK[3])
        d.px(x, BAR_H, SACK[3])
    sprite(d, FACE, int(CENTRE_X) - 6, -5, FACE_COLOURS)
    d.outline(OUTLINE)
    return e, f, d


BLADE = [
    "...........uuu",
    "........uuSSSu",
    "......uSSBBBu.",
    "....uSSBB.....",
    "..uSSB........",
    ".uSB..........",
    "uSG...........",
    "GG............",
]
BLADE_COLOURS = {"u": RUST[1], "S": RUST[0], "B": BONE[0], "G": GLOW}


def d4_scythe():
    """4 The scythe: the bar his scythe's snath (wood bound with rag strips), its rusted blade curving up from the
    right end, its edge glowing poison green; a crow perched on the snath."""
    e, f = frame(WOOD)
    d = Canvas()
    for x in range(10, BAR_W, 24):
        d.rect(x, -1, x + 2, -1, RED[1])
        d.rect(x, BAR_H, x + 2, BAR_H, RED[1])
    sprite(d, BLADE, BAR_W - 3, -8, BLADE_COLOURS)
    crows_on(d, [30])
    d.outline(OUTLINE)
    return e, f, d


HAT = [
    "......hhhhhhhh......",
    ".....hHHHHHHHHh.....",
    ".....hHHHHHHHHh.....",
    ".....bbbbbbbbbb.....",
    "hhHHHHHHHHHHHHHHHHhh",
]
HAT_COLOURS = {"h": WOOD[1], "H": (150, 124, 82), "b": RED[0]}


def d5_hat():
    """5 His hat: his coat's green rails with gold studs, his wide-brimmed hat in the middle over the bar, a crow at
    each end of its brim."""
    e, f = frame(COAT)
    d = Canvas()
    for x in range(4, BAR_W, 14):
        d.px(x, -1, (196, 160, 70))
    sprite(d, HAT, int(CENTRE_X) - 10, -6, HAT_COLOURS)
    crows_on(d, [int(CENTRE_X) - 16, int(CENTRE_X) + 9], top=-13, flips=(1,))
    d.outline(OUTLINE)
    return e, f, d


ROUND1 = [("1", "Scarecrow's crossbar", d1_pole), ("2", "Crow's wings", d2_wings), ("3", "His leer", d3_grin),
          ("4", "The scythe", d4_scythe), ("5", "His hat", d5_hat)]     # (round 1: "something cooler", the user)


# ---------------------------------------------------------------- round 2: the bar changes with his stages
# (the user, November 29, 2026: "we have a hat in the middle for the first stage, then after, birds come for his
# second stage, then a devil head on top for the third stage")

HAT_LIT, HAT_MID, HAT_DARK = (162, 134, 88), (124, 100, 64), (84, 66, 40)
BAND, BAND_DARK = (134, 30, 26), (92, 20, 18)
PATCH, STITCH = (112, 128, 70), (52, 40, 24)
FILL_RED = hexes("#ff7a5a", "#e0402c", "#b0241c", "#7c1612", "#4e0c0a")    # stage 3: blood red
FILL_SICK = hexes("#d8f070", "#acd83e", "#7cb026", "#56861a", "#365a12")   # stage 2: a sicker green


def frame_with(rails, fill):
    e, f = frame(rails)
    for y in range(BAR_H):
        f.rect(0, y, BAR_W - 1, y, fill[y])
    return e, f


def straw_bundle(d, x, dirn, seed, burning=False):
    """A big bundle of straw bursting out of an end of the crossbar (the user: "make the hay at the ends more
    obvious"): a dozen long strands fanning out, tied round with twine where it leaves the wood."""
    rnd = random.Random(seed)
    for k in range(14):
        ang = -1.15 + 2.3 * k / 13 + rnd.uniform(-0.08, 0.08)
        length = rnd.randint(7, 12)
        y0 = 2 + rnd.uniform(-1.5, 1.5)
        for t in range(length):
            yy = int(round(y0 + ang * t * 0.75))
            c = STRAW[0] if t < length - 3 else (STRAW[1] if t < length - 1 else STRAW[2])
            if k % 3 == 1:
                c = STRAW[1] if t < length - 2 else STRAW[2]
            if burning and t >= length - 2:
                c = (255, 140, 40) if t == length - 1 else (255, 214, 96)
            d.px(x + dirn * (t + 1), yy, c)
    for y in range(-2, BAR_H + 2):                    # the twine wrapped round it
        d.px(x + dirn * 2, y, (110, 40, 30))
        d.px(x + dirn * 3, y, (82, 28, 22) if y % 2 else (110, 40, 30))


def crossbar(d, burning=False):
    """The bar a scarecrow's crossbar: knots in its wood, a big bundle of straw bursting out of each end (its tips
    smouldering in stage 3)."""
    for x in range(3, BAR_W, 11):
        d.px(x, -1, WOOD[0])
        d.px(x + 5, BAR_H, WOOD[3])
    straw_bundle(d, -1, -1, 1, burning)
    straw_bundle(d, BAR_W, 1, 2, burning)


def hat(d, cx, base=-2):
    """His wide-brimmed straw hat sitting on the middle of the bar: a dented crown with a patch and stitches, the red
    band, the brim, straw poking out under it."""
    brim = [(x, y) for (x, y) in ellipse(cx, base - 1.2, 14.5, 2.4) if y <= base]
    for (x, y) in brim:
        d.px(x, y, HAT_LIT if x < cx - 6 else (HAT_MID if x < cx + 7 else HAT_DARK))
    for y in range(base - 12, base - 2):
        half = 6 if y > base - 11 else 5
        for x in range(cx - half, cx + half + 1):
            d.px(x, y, HAT_LIT if x < cx - 2 else (HAT_MID if x < cx + 4 else HAT_DARK))
    d.px(cx, base - 12, HAT_DARK)                     # the dent in its crown
    d.px(cx - 1, base - 11, HAT_DARK)
    for x in range(cx - 6, cx + 7):                   # the band
        d.px(x, base - 4, BAND)
        d.px(x, base - 3, BAND_DARK)
    for (x, y) in ((cx - 4, base - 9), (cx - 3, base - 9), (cx - 4, base - 8), (cx - 3, base - 8)):
        d.px(x, y, PATCH)                             # a green patch...
    for (x, y) in ((cx - 5, base - 9), (cx - 2, base - 8), (cx + 3, base - 7), (cx + 4, base - 6)):
        d.px(x, y, STITCH)                            # ...stitched on, and a stitched tear
    for (x, y) in ((cx - 15, base), (cx - 16, base + 1), (cx + 15, base), (cx + 16, base + 1)):
        d.px(x, y, STRAW[1])


CROW_BIG = [
    "....kkk...",
    "...kKKkeW.",
    "..kkKKkWW.",
    ".kkkKKkk..",
    "kkkKKKKkk.",
    "kkkKKKKkk.",
    ".kkkKKkkk.",
    "..kk..kkkk",
    "...c..c...",
]
CROW_FLYING = [
    "k.........k",
    "kk.......kk",
    ".kkk.k.kkk.",
    "...kkKkk...",
    ".....kW....",
]


def flock(d, cx, colours=None):
    """His crows come: perched along the crossbar (their claws on its top rail), two flying over it."""
    colours = colours or CROW_COLOURS
    for x, flip in ((14, False), (44, False), (128, True), (160, True)):
        sprite(d, CROW_BIG, x, -10, colours, flip=flip)
    sprite(d, CROW_FLYING, 66, -17, colours)
    sprite(d, CROW_FLYING, 104, -19, colours)


DEVIL = [
    "H......................H",
    "HH....................HH",
    ".HH..................HH.",
    ".HHh................hHH.",
    "..HHh.....rrrr.....hHH..",
    "...HHhh.rrRRRRrr.hhHH...",
    ".....hrrRRRRRRRRrrh.....",
    "......rRRRRRRRRRRr......",
    ".....rRgEERRRRREEgRr....",
    ".....rRRgERRRRRRgERRr...",
    ".....rRRRRRRrrRRRRRr....",
    "......rRkRRRRRRRRkRr....",
    "......rRkfkkkkkkfkRr....",
    ".......rRkkkkkkkkRr.....",
    "........rrRRRRRRrr......",
    "..........rrRRrr........",
    "...........rrrr.........",
    "............rr..........",
]
DEVIL_COLOURS = {"H": (54, 48, 56), "h": (96, 88, 98), "r": (96, 18, 16), "R": (164, 38, 30),
                 "g": (90, 160, 40), "E": (190, 255, 110), "k": OUTLINE, "f": BONE[0]}


HORN = [
    "kk.........",
    ".kkh.......",
    "..kkh......",
    "...kkhh....",
    "....kkkhh..",
    ".....kkkkh.",
]
HORN_COLOURS = {"k": (40, 34, 40), "h": (88, 80, 90)}
FACE3 = [
    "..sSSSSSSSSSSs..",
    ".sSSSSSSSSSSSSs.",
    "sSSggSSSSSSggSSs",
    "sSSSggSSSSggSSSs",
    "sSkSSSSSSSSSSkSs",
    "sSSkSSSSSSSSkSSs",
    ".sSSkGkGkGkGSSs.",
    "..sSSkkkkkkkSs..",
]
FACE3_COLOURS = {"s": SACK[3], "S": SACK[2], "g": GLOW, "k": OUTLINE, "G": GLOW}


RED_EYE = (255, 46, 30)
FACE3_RED = dict(FACE3_COLOURS, g=RED_EYE, G=(255, 120, 60))
SKULL3 = [
    "..sSSSSSSSSSSs..",
    ".sSSSSSSSSSSSSs.",
    "sSkkkSSSSSSkkkSs",
    "sSkgkSSSSSSkgkSs",
    "sSkkkSSkkSSkkkSs",
    ".sSSSSSkkSSSSSs.",
    "..sSfkfkfkfkSs..",
    "...sSkkkkkkSs...",
]
SKULL3_COLOURS = {"s": BONE[1], "S": BONE[0], "g": RED_EYE, "k": OUTLINE, "f": BONE[0]}


def revealed(d, cx, red=False, skull=False):
    """His head risen out of the crossbar under his hat: his bleached sack face with its leer, its eyes poison green, or
    burning red in stage 3 with embers drifting (`skull`: his face gone to a bare skull, kept for the record)."""
    if skull:
        sprite(d, SKULL3, cx - 8, -9, SKULL3_COLOURS)
    else:
        sprite(d, FACE3, cx - 8, -9, FACE3_RED if red else FACE3_COLOURS)
    hat(d, cx, base=-10)
    if red:
        for (x, y, c) in ((cx - 20, -14, (255, 140, 40)), (cx + 21, -18, (255, 214, 96)), (cx - 13, -24, RED_EYE),
                          (cx + 14, -25, (255, 140, 40))):
            d.px(x, y, c)


def stage_bar(stage):
    """The user's stages (November 29, 2026): his head risen under his hat in the middle of the crossbar, its eyes
    green (stage 1); his crows come to it, one on his hat (stage 2); the eyes burn red, the straw smoulders, the fill goes
    blood red (stage 3)."""
    cx = int(CENTRE_X)
    e, f = frame_with(WOOD, (FILL, FILL_SICK, FILL_RED)[stage - 1])
    d = Canvas()
    crossbar(d, burning=stage == 3)
    crows = dict(CROW_COLOURS, W=RED_BEAK) if stage == 3 else CROW_COLOURS
    if stage >= 2:
        flock(d, cx, crows)
    revealed(d, cx, red=stage == 3)
    if stage >= 2:
        sprite(d, CROW_BIG, cx - 4, -31, crows)                   # a crow on his hat's crown
    d.outline(OUTLINE)
    return e, f, d


DESIGNS = [("1", "Stage 1: his head under his hat", lambda: stage_bar(1)),
           ("2", "Stage 2: his crows come", lambda: stage_bar(2)),
           ("3", "Stage 3: his eyes burn red", lambda: stage_bar(3))]


# ---------------------------------------------------------------- previews


def night(w, h, seed):
    img = np.zeros((h, w, 3))
    top, bottom = np.array((20, 26, 18)), np.array((10, 14, 9))
    for y in range(h):
        img[y] = top + (bottom - top) * (y / max(1, h - 1))
    rng = random.Random(seed)
    for _ in range(w * h // 300):
        x, y = rng.randrange(w), rng.randrange(h)
        img[y, x] = rng.choice(((60, 80, 40), (90, 120, 50), (40, 50, 34)))
    return img


def render(parts, progress, seed, name_y):
    e, f, d, fl, fr = parts
    left = min(p.x for p in (e, f, d)) - 8
    right = max(p.x + p.w for p in (e, f, d)) + 8
    w = right - left
    h = (max(p.y + p.h for p in (e, f, d)) - name_y) + 12
    img = night(w, h, seed)
    ox, oy = -left, -name_y + 6
    blit(img, e, ox + e.x, oy + e.y)
    n = int(round(progress * (f.w - fl - fr)))
    blit(img, f, ox + f.x, oy + f.y, cols=(fl, fl + n))
    blit(img, d, ox + d.x, oy + d.y)
    FONT.draw(img, NAME, ox + int(CENTRE_X) - FONT.width(NAME) // 2, oy + name_y, NAME_COLOUR)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")


def _font(size):
    for name in ("segoeuib.ttf", "arialbd.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


# ---------------------------------------------------------------- the game's texture and its Java


def make_game_bars():
    """The three looks, where their (shared) name sits (above any decoration under the name) and how much room they
    take, and the one texture holding their parts."""
    looks = {label: look_parts(*fn()) for label, _title, fn in DESIGNS}
    half = FONT.width(NAME) // 2 + 2
    xs, ys, top_mid = [], [], 0
    for label, (e, f, d, fl, fr) in looks.items():
        if f.w - fl - fr != BAR_W:
            raise SystemExit(f"stage {label}: the fill is {f.w - fl - fr} wide, not {BAR_W}")
        for part in (e, f, d):
            if part.img[..., 3].any():
                rows, cols = np.nonzero(part.img[..., 3])
                xs += [part.x + int(cols.min()), part.x + int(cols.max()) + 1]
                ys += [part.y + int(rows.min()), part.y + int(rows.max()) + 1]
                for r, c in zip(rows, cols):
                    if abs(part.x + c + 0.5 - CENTRE_X) <= half:
                        top_mid = min(top_mid, part.y + int(r))
    art_w, art_h = max(xs) - min(xs), max(ys) - min(ys)
    if art_w > MAX_ART_W or art_h > MAX_ART_H:
        raise SystemExit(f"the bar's art is {art_w} x {art_h} (more than {MAX_ART_W} x {MAX_ART_H})")
    name_y = min(-NAME_ABOVE, top_mid - NAME_ABOVE - (NAME_GAP if top_mid < -1 else 0))
    height = (max(ys) - name_y) + BAR_GAP
    v = 0
    for label, _title, _fn in DESIGNS:
        for part in looks[label][:3]:
            if part.w > TEX_W:
                raise SystemExit(f"stage {label}: a part is {part.w} wide (more than {TEX_W})")
            part.u, part.v = 0, v
            v += part.h + PART_GAP
    tex_h = 16
    while tex_h < v:
        tex_h *= 2
    tex = np.zeros((tex_h, TEX_W, 4), dtype=np.uint8)
    for label, _title, _fn in DESIGNS:
        for part in looks[label][:3]:
            tex[part.v:part.v + part.h, part.u:part.u + part.w] = part.img
    return dict(looks=looks, name_y=int(name_y), height=int(height), art=(art_w, art_h)), tex


JAVA_HEAD = """package com.reg21meme.dross.boss.client;

import com.reg21meme.dross.Dross;
import net.minecraft.resources.ResourceLocation;

/**
 * The Lord of the Flock's boss bar, written by {@code tools/trickster/bossbars.py} (don't edit by hand: change the
 * drawing there and run it again). The user's picks, one look for each of his stages: his head under his hat on the
 * crossbar ({@code boss.dross.trickster.bar.stage1}), his crows come ({@code .stage2}), his eyes burn red
 * ({@code .stage3}); every one named "Lord of the Flock". The texture holds the three looks' empty bar, full bar and
 * decorations.
 * <p>
 * Every position is relative to Minecraft's boss bar position (the x, y of its 182 x 5 bar). To draw a look: move it
 * down by {@code max(0, -nameY - 9)} so its name stays on the screen; blit the empty bar; blit the full bar over it,
 * cut off at the health (its columns from {@link Look#fillLeft()} for {@code round(progress * fillWidth())} pixels, at
 * the same offset); blit the decorations on top; draw the name centred on x + 91 at {@link Look#nameY()}; and leave
 * {@link Look#height()} pixels before the next bar.
 */
public final class TricksterBarArt
{
    /** One piece of a bar: where it is in the texture (u, v), its size, and where it's drawn from the bar's x, y. */
    public record Part(int u, int v, int width, int height, int x, int y)
    {
    }

    /** One look: the empty bar, the full bar (the same size and place), the decorations, where the fill runs, where its
     * name sits and how much room it takes. */
    public record Look(Part empty, Part full, Part decorations, int fillLeft, int fillRight, int nameY, int height)
    {
        /** How many pixels wide the fill is at full health (182, like Minecraft's bar). */
        public int fillWidth()
        {
            return full.width() - fillLeft - fillRight;
        }
    }

"""


def _part(p):
    return f"new Part({p.u}, {p.v}, {p.w}, {p.h}, {p.x}, {p.y})"


def write_java(game, tex_h):
    body = [JAVA_HEAD,
            "    public static final ResourceLocation TEXTURE = new ResourceLocation(Dross.MODID, "
            "\"textures/gui/trickster_bar.png\");\n",
            f"    public static final int TEXTURE_WIDTH = {TEX_W};\n",
            f"    public static final int TEXTURE_HEIGHT = {tex_h};\n\n"]
    for label, title, _fn in DESIGNS:
        e, f, d, fl, fr = game["looks"][label]
        body.append(f"    /** {title}. */\n"
                    f"    public static final Look STAGE{label} = new Look({_part(e)},\n"
                    f"            {_part(f)},\n"
                    f"            {_part(d)}, {fl}, {fr}, {game['name_y']}, {game['height']});\n")
    cases = "".join(f"            case \"stage{label}\" -> STAGE{label};\n" for label, _t, _fn in DESIGNS)
    body.append(f"""
    /** The look a bar's key names (what follows {{@code boss.dross.trickster.bar.}}: "stage1", "stage2" or "stage3"), or
     *  null. */
    public static Look look(String key)
    {{
        return switch (key)
        {{
{cases}            default -> null;
        }};
    }}

    private TricksterBarArt() {{}}
}}
""")
    with open(JAVA_PATH, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("".join(body))


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    game, tex = make_game_bars()
    print(f"  art {game['art'][0]} x {game['art'][1]}, name at {game['name_y']}, height {game['height']}")
    if "--previews-only" not in sys.argv:
        Image.fromarray(tex, "RGBA").save(TEX_PATH)
        write_java(game, tex.shape[0])
        print(f"  texture {TEX_W} x {tex.shape[0]}: {TEX_PATH}")
    k = 3
    rows = []
    for label, title, fn in DESIGNS:
        parts = game["looks"][label]
        ims = [render(parts, p, 3 + i, game["name_y"]) for i, p in enumerate((1.0, 0.45))]
        rows.append((f"{label}  {title}", [im.resize((im.width * k, im.height * k), Image.NEAREST) for im in ims]))
    W = max(sum(im.width for im in ims) + 60 for _t, ims in rows)
    H = 60 + sum(max(im.height for im in ims) + 40 for _t, ims in rows)
    out = Image.new("RGB", (W, H), (22, 24, 20))
    dr = ImageDraw.Draw(out)
    dr.text((16, 12), "The Lord of the Flock's boss bar: the bar through his three stages (full and nearly half), 3x as the game draws them",
            font=_font(22), fill=(240, 244, 230))
    y = 56
    for title, ims in rows:
        dr.text((16, y), title, font=_font(18), fill=(200, 236, 140))
        x = 16
        for im in ims:
            out.paste(im, (x, y + 26))
            x += im.width + 20
        y += max(im.height for im in ims) + 40
    out.save(os.path.join(OUT_DIR, "boss_bar.png"))
    print("wrote", os.path.join(OUT_DIR, "boss_bar.png"))


if __name__ == "__main__":
    main()
