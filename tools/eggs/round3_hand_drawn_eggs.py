"""
The ten elemental knights' spawn eggs, drawn (the user, November 29, 2026: "we are gonna treat them like bosses, i.e.
very custom spawn eggs ... the ruins' eggs should have some details around their egg"). Each egg keeps vanilla's egg
shape (eggs.SHAPE), painted as that knight's own head: the helm or headgear covers it, so each reads as a knight (not
an animal), with a few details round its edge.

Round 1 (colours only) and round 2 (A and B; the user: "the rest kinda suck, make it cover their head ... the Thawed
people look like they are different mobs") are archived in boss-previews/knights/spawn_eggs/round1_colours/ and round2/.
The user's picks of round 2: Flamehand A, Rockfall Knight A and Geode Knight A (kept as they are, label "A"). The other
seven have five variations each, V1-V5, all drawn as the knight's head in its helm (round 3).

Each design is an *overlay*: 16 rows of 16 letters laid over the plain egg. '.' leaves the egg's own body ('~', a
shaded fill of the knight's armour colour) or nothing outside it; any other letter is the design's palette colour there.
Details may sit outside the egg's outline anywhere on the 16 x 16 canvas (horns, ears, flames, crystals, blades).
`r(x, text, x2, text2, ...)` writes one row (text at column x), `S(x, text)` the same text mirrored on the other side,
`D({row: text})` a whole design.

Run through eggs.py (python tools/eggs/eggs.py), or alone (python tools/eggs/knight_eggs.py). It writes
  boss-previews/knights/spawn_eggs/options.png             the picks, then V1-V5 of the seven, big and in slots, then
                                                           every knight's pick or V1 side by side in slots
  boss-previews/knights/spawn_eggs/textures/<knight>_<label>.png   every option's texture on its own
  src/main/resources/assets/dross/textures/item/knight_<knight>_spawn_egg.png   the picked option's (PICKS: the
                                                           user's picks, V1 of the others until they pick)
and each knight's item model (models/item/knight_<knight>_spawn_egg.json, item/generated on that texture).
"""
import json
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import eggs  # noqa: E402
import knight_face  # noqa: E402

ROOT = eggs.ROOT
PREVIEW = os.path.join(ROOT, "boss-previews", "knights", "spawn_eggs")
MODELS = os.path.join(ROOT, "src", "main", "resources", "assets", "dross", "models", "item")


def r(*parts):
    """One row of 16: r(x, text, x2, text2, ...). '.' in a text leaves that cell as it is."""
    row = ["."] * 16
    for x, text in zip(parts[0::2], parts[1::2]):
        assert x >= 0 and x + len(text) <= 16, (x, text)
        for i, ch in enumerate(text):
            assert row[x + i] == ".", ("overlap", x, text)
            row[x + i] = ch
    return "".join(row)


def S(x, text):
    """The text at x and mirrored on the other side."""
    return r(x, text, 16 - x - len(text), text[::-1])


def D(rows):
    return [rows.get(y, "." * 16) for y in range(16)]


def pal(body, **letters):
    return {"~": body, **letters}


ICE = {"I": (170, 226, 246), "i": (110, 180, 224), "w": (236, 250, 255), "f": (232, 244, 250)}

# =========================================================================================== the picks (round 2's A)
LAVA = {"L": (255, 122, 30), "l": (214, 70, 14), "y": (255, 214, 96)}


def mirror(half):
    return [x + x[::-1] for x in half]


def merge(*layers):
    rows = [list("." * 16) for _ in range(16)]
    for layer in layers:
        for y, row in enumerate(layer):
            for x, ch in enumerate(row):
                if ch != ".":
                    rows[y][x] = ch
    return ["".join(c) for c in rows]


FLAME_PAL = pal([(22, 16, 16), (40, 30, 28), (62, 48, 42), (88, 70, 60)], **LAVA)
FLAME_A = merge(mirror([
    "........", "........", "...l....", "...L....", "...lL...", "..lL....", "..LL....", ".lLy....", ".LLy....",
    ".lLy....", "..lL....", "........", "........", "........", "........", "........"]),
    mirror([
        "........", "........", "........", "........", "........", "........", "........", "......l.", "......Ly",
        "......Ly", "......l.", "........", "........", "........", "........", "........"]))

GEODE_PAL = pal([(24, 22, 28), (42, 38, 48), (62, 56, 70), (86, 78, 96)], P=(176, 112, 232), p=(118, 66, 176),
                Q=(222, 180, 255), A=(230, 160, 60))
GEODE_A = [
    "...Q............", "...pP...........", "....pP..........", "................", "............Q...",
    "............Pp..", ".............P..", ".....A.......p..", ".....PQ.........", ".....p.....pP...",
    ".........Pp.....", "........A.......", "..p....A........", "..Pp............", "...Q............",
    "................"]

ROCK_PAL = pal([(52, 54, 46), (74, 78, 64), (98, 102, 86), (124, 128, 110)], M=(74, 118, 48), m=(110, 160, 66),
               F=(240, 140, 190), Y=(250, 220, 80), c=(60, 60, 54), o=(96, 98, 90), O=(130, 132, 120))
ROCK_A = [
    ".....F..........", "....FYF.........", ".....F.Mm.......", ".....MmMMmM.....", "....m....M.m....",
    "................", "......c.........", "...MM...........", "..MMm...........", "..mM............",
    "...........Mm...", ".........Mm.....", "................", "................", "....oO....oO....",
    "................"]

# ============================================================================================ Thawed Axeman (ice)
# the soldier inside a great bear's head worn as a hood: its ears, its pelt, its snout over his brow, his own dark face
# and glowing ice-blue eyes under it, his icicle beard
AXE = pal([(40, 28, 20), (62, 44, 32), (88, 64, 46), (116, 88, 66)], b=(36, 24, 18), p=(160, 120, 90),
          q=(120, 92, 68), m=(196, 166, 124), n=(12, 10, 10), k=(14, 12, 18), E=(170, 232, 255), a=(240, 236, 224),
          B=(200, 236, 248), **ICE)
AXE_V1 = D({
    1: S(4, "bb"), 2: S(3, "bppb"), 4: r(5, "f", 10, "f"),
    5: r(6, "mmmm"), 6: r(6, "mnnm"), 7: r(5, "kEkkEk"), 8: r(5, "kkkkkk"), 9: r(6, "kkkk"),
    10: r(6, "BBBB"), 11: r(7, "BB"), 12: r(3, "f", 7, "B")})
AXE_V2 = D({
    2: S(2, "bb"), 3: r(2, "bp", 12, "pb"), 4: r(3, "b", 12, "b"),
    5: r(5, "a.aa.a"), 6: r(5, "kkkkkk"), 7: r(4, "kEkkkkEk"), 8: r(4, "kkkkkkkk"), 9: r(5, "kkkkkk"),
    10: r(6, "kkkk"), 11: r(4, "qqqqqqqq"), 12: r(5, "qqqqqq"), 13: r(6, "qqqq")})
AXE_V3 = D({
    0: S(3, "bbb"), 1: r(3, "bppb", 9, "bppb"), 2: S(4, "bb"),
    5: r(5, "IIIIII"), 6: r(5, "kkkkkk"), 7: r(4, "kEkkkkEk"), 8: r(4, "kkkkkkkk"), 9: r(5, "kkkkkk"),
    10: r(6, "kkkk"), 11: r(5, "BBBBBB"), 12: r(4, "B", 6, "BBBB", 11, "B"), 13: r(4, "B", 7, "BB", 11, "B"),
    14: r(7, "B")})
AXE_V4 = D({
    1: S(4, "bb"), 2: S(3, "bppb"),
    5: r(5, "a.aa.a", 12, "iw"), 6: r(5, "kkkkkk", 13, "iw"), 7: r(4, "kEkkkkEk", 13, "Iw"),
    8: r(4, "kkkkkkkk", 14, "Iw"), 9: r(5, "kkkkkk", 14, "Iw"), 10: r(6, "kkkk", 13, "iw"), 11: r(4, "qqqqqqqq", 12, "iw"),
    12: r(5, "qqqqqq"), 13: r(6, "qqqq")})
AXE_V5 = D({
    1: S(5, "bb"), 2: S(4, "bpb"), 3: r(3, "i", 12, "i"), 4: r(2, "wi", 12, "iw"), 5: r(3, "I", 6, "mmmm", 12, "I"),
    6: r(4, "f", 6, "mnnm", 11, "f"), 7: r(5, "kEkkEk"), 8: r(5, "kkkkkk"), 9: r(3, "f", 6, "kkkk", 10, "f"),
    10: r(6, "ffff"), 11: r(5, "f", 7, "ff", 10, "f"), 12: r(7, "ff")})

# =========================================================================================== Thawed Spearman (ice)
# the soldier inside a Rimehorn's frosted head worn as a helm: its snout with the nostrils over his brow, the great
# horn of clear ice rising off it, hide framing his dark face and glowing eyes
SPEAR = pal([(150, 162, 176), (184, 196, 210), (214, 224, 236), (240, 248, 255)], e=(170, 180, 192),
            g=(116, 130, 148), d=(96, 108, 124), k=(18, 22, 32), E=(170, 232, 255), h=(120, 88, 56), **ICE)
SPEAR_V1 = D({
    0: r(9, "w"), 1: r(8, "iI"), 2: r(7, "iI"),
    4: r(3, "e", 6, "gggg", 12, "e"), 5: r(3, "e", 6, "gkkg", 12, "e"),
    6: r(4, "g", 5, "kkkkkk", 11, "g"), 7: r(4, "g", 5, "kEkkEk", 11, "g"), 8: r(4, "g", 5, "kkkkkk", 11, "g"),
    9: r(5, "g", 6, "kkkk", 10, "g"), 10: r(6, "iiii"), 11: r(7, "ii"), 12: r(3, "f", 7, "i", 11, "f")})
SPEAR_V2 = D({
    0: r(7, "ww"), 1: r(5, "i", 7, "iI", 10, "i"), 2: r(6, "iIIi"),
    4: r(5, "gggggg"), 5: r(5, "gkggkg"), 6: r(4, "gkkkkkkg"), 7: r(4, "gkEkkEkg"), 8: r(4, "gkkkkkkg"),
    9: r(5, "gkkkkg"), 11: r(4, "dgdgdgdg"), 12: r(4, "dgdgdgdg"), 13: r(5, "d", 7, "dd", 10, "d"), 14: r(6, "d", 9, "d")})
SPEAR_V3 = D({
    0: r(6, "w"), 1: r(6, "Ii"), 2: r(7, "Ii"),
    4: r(5, "IIIIII"), 5: r(5, "gggggg"), 6: r(4, "gkkkkkkg"), 7: r(4, "gkEkkEkg"), 8: r(4, "gkkkkkkg"),
    9: r(5, "gkkkkg"), 10: r(6, "gggg", 12, "iiw"), 11: r(11, "iIIIw"), 12: r(11, "iIhIw"), 13: r(11, "iIIIw"),
    14: r(12, "iiw")})
SPEAR_V4 = D({
    0: r(5, "w", 10, "w"), 1: r(6, "i", 9, "i"), 2: r(6, "I", 9, "I"), 3: r(3, "ee", 11, "ee"),
    4: r(3, "ee", 6, "gggg", 11, "ee"), 5: r(3, "e", 6, "gkkg", 12, "e"), 6: r(4, "gkkkkkkg"), 7: r(4, "gkEkkEkg"),
    8: r(4, "gkkkkkkg"), 9: r(5, "gkkkkg"), 10: r(6, "gggg"), 11: r(5, "f", 10, "f"), 12: r(3, "f", 12, "f")})
SPEAR_V5 = D({
    0: r(4, "w", 7, "ww", 11, "w"), 1: r(4, "I", 7, "II", 11, "I"), 2: r(5, "i", 7, "iI", 10, "i"),
    4: r(5, "dddddd"), 5: r(5, "dkddkd"), 6: r(4, "dkkkkkkd"), 7: r(4, "dkEkkEkd"), 8: r(4, "dkkkkkkd"),
    9: r(5, "dkkkkd"), 10: r(6, "dddd"), 11: r(5, "f", 7, "f", 9, "f")})

# ============================================================================================ Blight Warden (poison)
# a pointed iron helm, a visor that glows poison green and drips, Blightcaps growing on him
WARD = pal([(24, 30, 20), (40, 50, 30), (58, 72, 40), (80, 98, 54)], d=(34, 40, 30), D=(82, 98, 70), k=(8, 12, 6),
           G=(150, 235, 70), g=(94, 170, 40), c=(122, 140, 60), y=(214, 226, 120), s=(190, 184, 150),
           r=(110, 40, 36), o=(140, 170, 80), h=(78, 66, 48))
WARD_V1 = D({
    0: r(7, "dD"), 1: r(7, "dD"), 2: r(6, "dDDd"), 3: r(5, "dDddDd"), 4: r(4, "DddddddD"), 5: r(4, "dddddddd"),
    6: r(4, "dGGGGGGd"), 7: r(4, "dggggggd"), 8: r(4, "ddGkkGdd"), 9: r(5, "dgddgd"), 10: r(6, "gddg"),
    11: r(6, "g", 9, "g"), 14: r(3, "cyc", 10, "cyc"), 15: r(4, "s", 11, "s")})
WARD_V2 = D({
    1: r(3, "cyc", 7, "dD", 10, "cyc"), 2: r(4, "s", 6, "dDDd", 11, "s"), 3: r(5, "dDddDd"), 4: r(4, "DddddddD"),
    5: r(4, "dddddddd"), 6: r(4, "dddddddd"), 7: r(4, "ddGddGdd"), 8: r(4, "dddddddd"), 9: r(5, "dkdkdd"),
    11: r(4, "rrrrrrrr"), 12: r(5, "rrrrrr"), 13: r(6, "rrrr")})
WARD_V3 = D({
    0: r(7, "dD", 13, "dd"), 1: r(7, "dD", 12, "dGGd"), 2: r(6, "dDDd", 12, "dGgd"), 3: r(5, "dDddDd", 12, "dGGd"),
    4: r(4, "DddddddD", 13, "dd"), 5: r(4, "dddddddd", 14, "h"), 6: r(4, "dddddddd", 14, "h"),
    7: r(4, "dGGGGGGd", 14, "h"), 8: r(4, "dddddddd", 14, "h"), 9: r(5, "dkkkkd", 14, "h"), 10: r(6, "G", 9, "G", 14, "h"),
    11: r(14, "h"), 12: r(14, "h"), 13: r(14, "h")})
WARD_V4 = D({
    0: r(7, "dD"), 1: r(7, "dD"), 2: r(6, "dDDd"), 3: r(5, "dDddDd"), 4: r(4, "DddddddD"),
    5: r(3, "o", 4, "dddddddd", 12, "o"),
    6: r(4, "dGGGGGGd"), 7: r(4, "ddd", 7, "GG", 9, "ddd"), 8: r(4, "ddd", 7, "Gg", 9, "ddd"),
    9: r(4, "ddd", 7, "gG", 9, "ddd"), 10: r(5, "dd", 7, "G", 9, "dd"), 11: r(7, "g"),
    12: r(2, "cyc", 11, "cyc"), 13: r(3, "s", 12, "s")})
WARD_V5 = D({
    0: r(7, "dD"), 1: r(7, "dD"), 2: r(6, "dDDd"), 3: r(5, "dDddDd"), 4: r(4, "DddddddD"), 5: r(4, "dddddddd"),
    6: r(4, "d", 5, "GGGGGG", 11, "d"), 7: r(4, "gGGGGGGg"), 8: r(4, "gGkGGkGg"), 9: r(5, "gGGGGg"), 10: r(6, "gGGg"),
    11: r(5, "G", 10, "G"), 12: r(5, "g", 10, "g"), 13: r(6, "o", 9, "o")})

# ============================================================================================ Sporebound (poison)
# a split rusty helm with a great red, beige-spotted Blightcap grown over it
SPORE = pal([(44, 34, 30), (66, 52, 44), (92, 74, 62), (118, 98, 82)], R=(176, 40, 36), r=(120, 24, 28),
            y=(232, 218, 170), g=(200, 184, 140), G=(150, 235, 70), o=(150, 80, 40), d=(40, 34, 34), D=(110, 96, 90),
            k=(6, 6, 8), z=(150, 150, 140), S=(220, 220, 210))
SPORE_V1 = D({
    0: r(5, "rRRRRr"), 1: r(3, "rRyRRRRyRr"), 2: r(2, "rRRyRRRRyRRr"), 3: r(2, "gggggggggggg"),
    4: r(4, "dDdkkdDd"), 5: r(4, "dodkkddd"), 6: r(4, "dddkkddd"), 7: r(4, "ddGkkGdd"), 8: r(4, "dddkkddd"),
    9: r(5, "ddkkdd"), 10: r(6, "dkkd"), 12: r(5, "G", 10, "G"), 13: r(6, "G")})
SPORE_V2 = D({
    0: r(6, "rRRr"), 1: r(4, "rRyRRRRr"), 2: r(2, "rRRyRRRRyRRr"), 3: r(1, "rRRyRRRRRRyRRr"),
    4: r(1, "rRRRRRRRRRRRRr"), 5: r(2, "gggggggggggg"), 6: r(4, "ddGddGdd"), 7: r(3, "G", 4, "dddddddd", 12, "G"),
    8: r(5, "dkkkkd"), 9: r(6, "dkkd"), 11: r(5, "G", 10, "G")})
SPORE_V3 = D({
    1: r(6, "rRRr"), 2: r(5, "rRyRRr"), 3: r(5, "gggggg", 12, "S"), 4: r(4, "dDddkddd", 12, "zS"),
    5: r(4, "dDdkdddd", 13, "z"), 6: r(4, "dddkkddd", 13, "z"), 7: r(4, "ddGdkGdd", 13, "z"),
    8: r(4, "dddkdddd", 12, "z"), 9: r(5, "dddkdd"), 10: r(6, "dkdd"), 12: r(4, "o", 10, "o")})
SPORE_V4 = D({
    0: r(5, "rRRRRr"), 1: r(3, "rRyRRRRyRr"), 2: r(2, "rRRyRRRRyRRr"), 3: r(2, "gggggggggggg"),
    4: r(4, "y", 11, "y"), 5: r(4, "y", 5, "kkkkkk", 11, "y"), 6: r(4, "y", 5, "kGkkGk", 11, "y"),
    7: r(4, "y", 5, "kkkkkk", 11, "y"), 8: r(4, "y", 6, "kkkk", 11, "y"), 9: r(4, "y", 6, "kyyk", 11, "y"),
    10: r(3, "y", 12, "y"), 11: r(13, "gg"), 12: r(13, "gy")})
SPORE_V5 = D({
    0: r(3, "G", 6, "G", 9, "G", 12, "G"), 1: r(5, "rRRRRr"), 2: r(3, "rRyRRRRyRr"), 3: r(3, "gggggggggg"),
    4: r(4, "dDddddDd"), 5: r(4, "dddddddd", 13, "G"), 6: r(4, "dGGddGGd"), 7: r(4, "dddddddd"), 8: r(1, "G", 5, "dkkkkd", 14, "G"),
    9: r(6, "dkkd"), 10: r(2, "G", 13, "G"), 11: r(4, "G", 11, "G")})

# ============================================================================================== Cinder Knight (fire)
# a blackened, horned helm split by lava
CIND = pal([(14, 12, 12), (28, 24, 24), (46, 40, 38), (68, 60, 56)], h=(40, 24, 56), H=(96, 64, 130), d=(30, 26, 26),
           D=(66, 58, 56), k=(6, 6, 8), r=(110, 30, 26), **LAVA)
CIND_V1 = D({
    0: S(3, "H"), 1: S(4, "h"), 2: r(5, "hh", 9, "hh"), 3: r(5, "dDdLdd"), 4: r(4, "dDdlLddd"), 5: r(4, "ddddLddd"),
    6: r(4, "dddlLddd"), 7: r(4, "dLyLLyLd"), 8: r(4, "dddddddd"), 9: r(5, "dkdkdd"), 10: r(6, "dlld")})
CIND_V2 = D({
    1: S(1, "H"), 2: S(1, "h"), 3: r(1, "hh", 5, "dDddDd", 13, "hh"), 4: r(2, "hh", 4, "dDddddDd", 12, "hh"),
    5: r(4, "dddLLddd"), 6: r(4, "dLLddLLd"), 7: r(4, "dddddddd"), 8: r(5, "dkLLkd"), 9: r(5, "dkLLkd"),
    10: r(6, "dkkd"), 12: r(5, "lL", 9, "Ll")})
CIND_V3 = D({
    0: r(7, "HH"), 1: r(6, "hHHh"), 2: r(6, "hLLh"), 3: r(5, "dDddDd"), 4: r(4, "DddddddD"), 5: r(4, "dddddddd"),
    6: r(4, "dLLLLLLd"), 7: r(5, "dd", 7, "LL", 9, "dd"), 8: r(3, "l", 5, "dd", 7, "LL", 9, "dd", 12, "l"),
    9: r(3, "L", 5, "dd", 7, "LL", 9, "dd", 12, "L"), 10: r(3, "l", 6, "dLLd", 12, "l"), 11: r(4, "L", 11, "L")})
CIND_V4 = D({
    0: S(3, "yL"), 1: S(4, "h"), 2: S(5, "hh"), 3: r(5, "dDdddL"), 4: r(4, "dDdddLdd"), 5: r(4, "ddddLddd"),
    6: r(4, "dddLlddd"), 7: r(4, "ddkddLyd"), 8: r(4, "dddddddd"), 9: r(5, "dkddkd"), 10: r(6, "dlld")})
CIND_V5 = D({
    1: r(4, "y", 11, "y"), 2: r(4, "H", 6, "y", 9, "y", 11, "H"), 3: r(4, "h", 5, "dDddDd", 11, "h"), 4: r(4, "dDddddDd"),
    5: r(1, "DD", 4, "dddddddd", 13, "DD"), 6: r(1, "dD", 4, "dkkkkkkd", 13, "Dd"), 7: r(1, "dD", 4, "dLLyyLLd", 13, "Dd"),
    8: r(1, "dd", 4, "dkkkkkkd", 13, "dd"), 9: r(4, "dddddddd"), 11: r(4, "lLlLlLlL"), 12: r(5, "llllll"),
    13: r(3, "r", 12, "r"), 14: r(4, "rr", 10, "rr"), 15: r(4, "r", 11, "r")})

# ============================================================================================== Wreck Knight (thunder)
# a silver diving helm with its blue-lit porthole, over dark blue-black steel
BLUE = {"E": (46, 120, 255), "e": (127, 168, 255), "s": (200, 214, 232), "S": (240, 246, 255), "y": (255, 240, 130),
        "k": (6, 10, 24), "w": (225, 240, 255)}
WRECK = pal([(8, 12, 24), (16, 24, 42), (28, 42, 72), (44, 66, 106)], c=(110, 80, 50), T=(100, 110, 130),
            **BLUE)
WRECK_V1 = D({
    2: r(7, "ss"), 3: r(5, "sSSSSs"), 4: r(4, "sSSSSSSs"), 5: r(3, "sSSSSSSSSs"), 6: r(3, "sSSkkkkSSs"),
    7: r(3, "sSSkEekSSs"), 8: r(3, "sSSkeEkSSs"), 9: r(3, "sSSkkkkSSs"), 10: r(4, "sSSSSSSs"), 11: r(5, "ssssss"),
    12: r(6, "sSSs"), 13: r(7, "SS"), 14: r(5, "sSSSSs")})
WRECK_V2 = D({
    0: r(7, "ss"), 1: r(7, "SS"), 2: r(6, "ssss"), 3: r(5, "sSSSSs"), 4: r(4, "sSSSSSSs"), 5: r(4, "sSSSSSSs"),
    6: r(1, "ss", 3, "sSS", 6, "kkkk", 10, "SSs", 13, "ss"), 7: r(1, "sE", 3, "sSS", 6, "kEEk", 10, "SSs", 13, "Es"),
    8: r(1, "sE", 3, "sSS", 6, "kEEk", 10, "SSs", 13, "Es"), 9: r(1, "ss", 3, "sSS", 6, "kkkk", 10, "SSs", 13, "ss"),
    10: r(4, "sSSSSSSs"), 11: r(5, "ssssss"), 12: r(6, "cccc"), 13: r(5, "c", 10, "c")})
WRECK_V3 = D({
    1: r(6, "ssss"), 2: r(5, "sSSSSs"), 3: r(4, "sSSSSSSs"), 4: r(4, "sSkkkkSs"), 5: r(4, "sSkEekSs"),
    6: r(4, "sSkeEkSs"), 7: r(4, "sSkkkkSs"), 8: r(3, "ssssssssss"), 9: r(4, "c", 11, "c"), 10: r(5, "c", 10, "c"),
    11: r(6, "c", 9, "c"), 12: r(7, "cc"), 13: r(6, "e", 9, "e")})
WRECK_V4 = D({
    2: r(6, "ssss"), 3: r(3, "e", 5, "sSSSSs", 12, "e"), 4: r(2, "e", 4, "sSSSSSSs", 13, "e"),
    5: r(3, "e", 4, "sSSSSSSs", 12, "e"), 6: r(2, "e", 4, "sSEEEESs", 13, "e"), 7: r(3, "e", 4, "sSkkkkSs", 12, "e"),
    8: r(2, "e", 4, "sSEEEESs", 13, "e"), 9: r(3, "e", 4, "sSkkkkSs", 12, "e"), 10: r(5, "ssssss")})
WRECK_V5 = D({
    2: r(7, "ss"), 3: r(5, "sSSSSs"), 4: r(4, "sSSSSSSs"), 5: r(4, "sSSSSSSs"), 6: r(4, "sSkkkkSs"),
    7: r(4, "sSkEekSs"), 8: r(4, "sSkeEkSs"), 9: r(4, "sSkkkkSs"), 10: r(3, "c", 4, "sSSSSSSs", 12, "c"),
    11: r(2, "ss", 5, "ssssss", 12, "ss"), 12: r(1, "sTTs", 11, "sTTs"), 13: r(1, "sTTs", 11, "sTTs"),
    14: r(2, "ss", 12, "ss"), 0: r(3, "e", 12, "e"), 1: r(5, "w", 10, "w")})

# ================================================================================================ Stormblade (thunder)
# a dark hood and mask with one glowing slit, silver headband, an electric scarf
STORM = pal([(6, 22, 90), (11, 42, 158), (30, 80, 230), (70, 130, 255)], p=(110, 120, 150), n=(8, 12, 48), **BLUE)
STORM_DARK = pal([(4, 8, 36), (8, 16, 70), (14, 30, 120), (30, 60, 190)], p=(110, 120, 150), n=(6, 8, 30), **BLUE)
STORM_V1 = D({
    1: r(7, "nn"), 2: r(6, "nnnn"), 3: r(5, "nnnnnn"), 4: r(4, "nnnnnnnn"), 5: r(4, "sssyysss"), 6: r(4, "nnnnnnnn"),
    7: r(4, "neeeeeen"), 8: r(4, "nnnnnnnn", 12, "EEee"), 9: r(5, "nnnnnn", 11, "EEEe"), 10: r(6, "nnnn", 12, "EEe"),
    11: r(13, "eE"), 12: r(14, "e")})
STORM_V2 = D({
    0: r(2, "S", 13, "S"), 1: r(3, "s", 12, "s"), 2: r(4, "s", 11, "s"), 5: r(6, "nnnn"), 6: r(5, "nnnnnn"),
    7: r(5, "nwwwwn"), 8: r(5, "EeEeEe"), 9: r(1, "eE", 13, "Ee"), 10: r(0, "eE", 14, "Ee"), 11: r(0, "e", 15, "e")})
STORM_V3 = D({
    3: r(5, "nnnnnn"), 4: r(4, "nnnnynnn"), 5: r(4, "nnnynnnn"), 6: r(4, "nnnnnnnn"), 7: r(4, "nnnnnEwn"),
    8: r(4, "nnnnnnnn"), 9: r(5, "nnnnnn"), 10: r(3, "e", 6, "nnnn", 12, "e"), 11: r(3, "E", 12, "E"),
    12: r(2, "Ee", 12, "eE"), 13: r(2, "e", 13, "e")})
STORM_V4 = D({
    1: r(3, "w", 12, "w"), 2: r(3, "w", 6, "nnnn", 12, "w"), 3: r(5, "nnnnnn"), 4: r(4, "nEEEEEEn"), 5: r(1, "w", 4, "nnnnnnnn", 14, "w"),
    6: r(4, "nnnnnnnn"), 7: r(4, "nwwwwwwn"), 8: r(0, "w", 4, "nnnnnnnn", 15, "w"), 9: r(4, "nEEEEEEn"),
    10: r(5, "nnnnnn"), 11: r(2, "w", 13, "w"), 13: r(3, "e", 12, "e")})
STORM_V5 = D({
    0: r(13, "eE"), 1: r(11, "Ee"), 2: r(10, "Ee"), 3: r(5, "EEEEEE"), 4: r(4, "eeeeeeee"), 5: r(4, "EEEEEEEE"),
    6: r(4, "nnnnnnnn"), 7: r(4, "nwwwwwwn"), 8: r(4, "nnnnnnnn"), 9: r(4, "EEEEEEEE"), 10: r(5, "eeeeee"),
    11: r(6, "EEEE")})

# the ten knights in the order of KnightKind: (item id, name, [(label, name of the option, note, palette, overlay)])
V = "V1 V2 V3 V4 V5".split()


def options(prefix_names, palette, grids):
    return [(v, n, "", p, g) for v, (n, p, g) in zip(V, [(n, palette if not isinstance(palette, list) else palette[i], g)
                                                           for i, (n, g) in enumerate(zip(prefix_names, grids))])]


KNIGHTS = [
    ("thawed_axe", "Thawed Axeman", options(
        ["Bear hood, beard", "Wide bear head, teeth", "Ears up, icicle beard", "Bear hood and axe", "Frosted, ice shards"],
        AXE, [AXE_V1, AXE_V2, AXE_V3, AXE_V4, AXE_V5])),
    ("thawed_spear", "Thawed Spearman", options(
        ["Rimehorn helm, horn right", "Two horns, shaggy", "Horn left, brow, shield", "Twin horns, big ears", "Frost crown, dark hide"],
        SPEAR, [SPEAR_V1, SPEAR_V2, SPEAR_V3, SPEAR_V4, SPEAR_V5])),
    ("blight_warden", "Blight Warden", options(
        ["Visor drip, caps at foot", "Cap crown, red cloth", "Staff globe", "T visor, side caps", "Glowing face"],
        WARD, [WARD_V1, WARD_V2, WARD_V3, WARD_V4, WARD_V5])),
    ("sporebound", "Sporebound", options(
        ["Big cap, split helm", "Low cap, eyes under it", "Small cap, scythe", "Cap, mycelium threads", "Cap, spore burst"],
        SPORE, [SPORE_V1, SPORE_V2, SPORE_V3, SPORE_V4, SPORE_V5])),
    ("cinder", "Cinder Knight", options(
        ["Horns, lava T visor", "Wide horns, grille", "Crest, side drips", "Flaming horns, diagonal crack", "Heavy helm, cloak"],
        CIND, [CIND_V1, CIND_V2, CIND_V3, CIND_V4, CIND_V5])),
    ("flamehand", "Flamehand", [("A", "Flames at his sides", "", FLAME_PAL, FLAME_A)]),
    ("wreck", "Wreck Knight", options(
        ["Diving helm, anchor", "Side portholes, hose", "Dome, bandolier", "Grille visor, lightning", "Tanks and hoses"],
        WRECK, [WRECK_V1, WRECK_V2, WRECK_V3, WRECK_V4, WRECK_V5])),
    ("stormblade", "Stormblade", [
        (v, n, "", p, g) for v, n, p, g in [
            ("V1", "Hood, mask, scarf", STORM, STORM_V1), ("V2", "Open hood, blades", STORM, STORM_V2),
            ("V3", "Deep hood, one eye", STORM, STORM_V3), ("V4", "Dark hood, sparks", STORM_DARK, STORM_V4),
            ("V5", "Wrapped scarf", STORM, STORM_V5)]]),
    ("geode", "Geode Knight", [("A", "Crystals through stone", "", GEODE_PAL, GEODE_A)]),
    ("rockfall", "Rockfall Knight", [("A", "Moss and flower", "", ROCK_PAL, ROCK_A)]),
]
# the geometry of each knight in the game (assets/dross/geo/entity/knightmob/<model>)
MODELS_OF = {"thawed_axe": "thawedaxe", "thawed_spear": "thawedspear", "blight_warden": "warden"}
PICKS = {k[0]: "V1" for k in KNIGHTS}
# the user's picks (November 29, 2026: "Flamehand is also good for A", "Rockfall Knight A is fine", "I like that
# Geode Knight"); the other seven wear V1 until the user picks
PICKS.update({"flamehand": "A", "rockfall": "A", "geode": "A"})
PICKED = ["flamehand", "rockfall", "geode"]


def compose(overlay):
    rows = []
    for y in range(16):
        row = ""
        for x in range(16):
            ch = overlay[y][x]
            row += ch if ch != "." else ("~" if eggs.inside(x, y) else ".")
        rows.append(row)
    return rows


def design(knight, option):
    label, name, note, palette, overlay = option
    return (f"{knight}_{label}", name, note, palette, compose(overlay))


def check(knight, option):
    label, _name, _note, palette, overlay = option
    problems = []
    if len(overlay) != 16 or any(len(row) != 16 for row in overlay):
        return [f"{knight} {label}: not 16 x 16 ({[len(row) for row in overlay]})"]
    for y, row in enumerate(overlay):
        for x, ch in enumerate(row):
            if ch != "." and ch not in palette:
                problems.append(f"{knight} {label}: '{ch}' at {x},{y} isn't in its palette")
    if problems:
        return problems
    im = eggs.draw(design(knight, option))
    if im.size != (16, 16):
        problems.append(f"{knight} {label}: not 16 x 16")
    for y in range(16):
        for x in range(16):
            if eggs.inside(x, y) and im.getpixel((x, y))[3] != 255:
                problems.append(f"{knight} {label}: a hole in the egg at {x},{y}")
    return problems


def pick_of(knight):
    options_ = dict((k[0], k[2]) for k in KNIGHTS)[knight]
    return next(o for o in options_ if o[0] == PICKS[knight])


def sheet():
    font = eggs.font
    big = 7
    bw = 16 * big + 8
    cell = bw + 14
    left = 150
    W = max(left + 5 * cell + bw + 40, 1150)
    faces = {}
    rows_y = {"picked": 54, "v": 54 + bw + 70}
    H = rows_y["v"] + 7 * (bw + 70) + 150
    out = Image.new("RGBA", (W, H), (30, 33, 40, 255))
    d = ImageDraw.Draw(out)
    d.text((15, 10), "The elemental knights' spawn eggs, round 3: the picks, then five takes on the other seven",
           font=font(20), fill=(235, 238, 245))

    def put(im, x, y, label=None):
        back = Image.new("RGBA", (bw, bw), (62, 66, 76, 255))
        back.alpha_composite(im.resize((16 * big, 16 * big), Image.NEAREST), (4, 4))
        out.alpha_composite(back, (x, y))
        out.alpha_composite(eggs.slot(im, 2), (x, y + bw + 24))
        out.alpha_composite(eggs.slot(im, 1), (x + 44, y + bw + 42))
        if label:
            while d.textlength(label, font=font(12)) > cell - 8:
                label = label[:-2]
            d.text((x, y + bw + 4), label, font=font(12), fill=(190, 196, 208))

    def face_at(knight, x, y):
        if knight not in faces:
            faces[knight] = knight_face.face(MODELS_OF.get(knight, knight), 16 * big)
        back = Image.new("RGBA", (bw, bw), (62, 66, 76, 255))
        back.alpha_composite(faces[knight], (4, 4))
        out.alpha_composite(back, (x, y))
        d.text((x, y + bw + 4), "in the game", font=font(12), fill=(190, 196, 208))

    d.text((15, rows_y["picked"] - 4), "Picked", font=font(18), fill=(240, 220, 150))
    for i, k in enumerate(PICKED):
        name = dict((x[0], x[1]) for x in KNIGHTS)[k]
        x = left + i * (2 * bw + 60) - 140 * (i > 0) * 0
        put(eggs.draw(design(k, pick_of(k))), x, rows_y["picked"] + 6, name)
        face_at(k, x + bw + 8, rows_y["picked"] + 6)
    y = rows_y["v"]
    for knight, name, opts in KNIGHTS:
        if knight in PICKED:
            continue
        d.text((12, y + 40), name, font=font(16), fill=(240, 240, 240))
        for j, option in enumerate(opts):
            put(eggs.draw(design(knight, option)), left + j * cell, y, f"{option[0]} {option[1]}")
        face_at(knight, left + 5 * cell + 10, y)
        y += bw + 70
    d.text((12, y + 4), "The creative tab: every knight's pick (Flamehand, Geode, Rockfall) or V1", font=font(15),
           fill=(240, 240, 240))
    for i, (knight, _n, _o) in enumerate(KNIGHTS):
        out.alpha_composite(eggs.slot(eggs.draw(design(knight, pick_of(knight))), 3), (15 + i * 62, y + 30))
    return out.crop((0, 0, W, y + 100))


def main(argv=None):
    problems = []
    for knight, _name, opts in KNIGHTS:
        for option in opts:
            problems += check(knight, option)
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    os.makedirs(os.path.join(PREVIEW, "textures"), exist_ok=True)
    for knight, _name, opts in KNIGHTS:
        for option in opts:
            eggs.draw(design(knight, option)).save(os.path.join(PREVIEW, "textures", f"{knight}_{option[0]}.png"))
        eggs.draw(design(knight, pick_of(knight))).save(os.path.join(eggs.TEXTURES, f"knight_{knight}_spawn_egg.png"))
        with open(os.path.join(MODELS, f"knight_{knight}_spawn_egg.json"), "w", newline="\n") as f:
            json.dump({"parent": "minecraft:item/generated",
                       "textures": {"layer0": f"dross:item/knight_{knight}_spawn_egg"}}, f, indent=2)
            f.write("\n")
    sheet().save(os.path.join(PREVIEW, "options.png"))
    print("wrote the ten knights' eggs (the picks and V1 in the game) and", os.path.relpath(PREVIEW, ROOT))


if __name__ == "__main__":
    main(sys.argv[1:])
