"""
The ten elemental knights' spawn eggs, drawn (the user, November 29, 2026: "we are gonna treat them like bosses, i.e.
very custom spawn eggs ... the ruins' eggs should have some details around their egg"). Each egg keeps vanilla's egg
shape (eggs.SHAPE), painted as that knight's own head: the helm or headgear covers it, so each reads as a knight (not
an animal), with a few details round its edge.

Rounds 1-5 (colours only; A and B; helm faces; eggs from their real heads; V1-V3) are archived in
boss-previews/knights/spawn_eggs/round1_colours/ to round5/. All ten are final: Flamehand A, Rockfall Knight A and
Geode Knight A (round 2), and the other seven (label "F") from round 5's V1 with the user's changes.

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

# ================================================================ the seven, hand-drawn in the picks' style (round 5)
# (the user, November 29, 2026: the three picks "are good because they are spawn eggs that keep the OG feel of the mob
# without being just the head": a full egg, its surface the knight's own material, two or three signature details on
# it or poking just past its edge. Three versions each, V1-V3.)

# Thawed Axeman: a dark brown bear-pelt egg with the bear's ears on top, frost on the fur, a clear-ice axe blade at its side
AXE = pal([(40, 28, 20), (62, 44, 32), (88, 64, 46), (116, 88, 66)], b=(36, 24, 18), p=(160, 120, 90),
          q=(128, 98, 72), Q=(30, 20, 14), m=(196, 166, 124), n=(12, 10, 10), B=(200, 236, 248), I=(170, 226, 246),
          i=(110, 180, 224), w=(236, 250, 255), f=(232, 244, 250))
AXE_V1 = D({
    1: S(4, "bb"), 2: S(3, "bppb"), 4: r(5, "f", 10, "f"), 5: r(7, "q", 9, "q"), 6: r(4, "f", 6, "qQ", 9, "Qq"),
    7: r(5, "Q", 10, "Q", 13, "Iw"), 8: r(4, "q", 7, "Q", 11, "q", 14, "Iw"), 9: r(3, "f", 6, "q", 9, "q", 14, "Iw"),
    10: r(5, "Q", 8, "q", 11, "f", 13, "iw"), 11: r(4, "q", 7, "Q", 10, "q", 12, "iw"), 12: r(5, "f", 8, "q", 10, "Q"),
    13: r(6, "q", 9, "q")})

# Thawed Spearman: a frosted pale Rimehorn-hide egg with the clear-ice horn rising off its top, frost
SPEAR = pal([(150, 162, 176), (184, 196, 210), (214, 224, 236), (240, 248, 255)], e=(170, 180, 192),
            g=(116, 130, 148), d=(96, 108, 124), I=(170, 226, 246), i=(110, 180, 224), w=(236, 250, 255),
            f=(250, 252, 255))
SPEAR_V1 = D({
    0: r(9, "w"), 1: r(8, "iI"), 2: r(7, "iI"), 4: r(6, "f"), 5: r(3, "e", 6, "g", 9, "g", 12, "e"),
    6: r(2, "e", 5, "gg", 9, "gg", 13, "e"), 7: r(4, "g", 7, "gg", 11, "g"), 8: r(3, "g", 6, "g", 10, "g"),
    9: r(3, "f", 5, "gg", 9, "g"), 10: r(4, "g", 8, "g", 12, "g"), 11: r(6, "g", 9, "g"), 12: r(5, "f", 10, "f")})

# Blight Warden: a dark mossy egg, his pointed helm spike on top, glowing green poison dripping, Blightcaps at its foot
WARD = pal([(24, 30, 20), (40, 50, 30), (58, 72, 40), (80, 98, 54)], d=(34, 40, 30), D=(82, 98, 70), k=(8, 12, 6),
           G=(150, 235, 70), g=(94, 170, 40), c=(122, 140, 60), y=(214, 226, 120), s=(190, 184, 150),
           m=(86, 128, 44), M=(46, 78, 30), o=(170, 220, 90))
WARD_V1 = D({
    0: r(7, "dD"), 1: r(1, "cc", 7, "dD", 13, "cc"), 2: r(0, "cy", 7, "dD", 14, "yc"),
    3: r(0, "c", 2, "s", 5, "dDddDd", 13, "s", 15, "c"), 4: r(3, "sdddddddds"), 5: r(4, "dDddddDd"),
    6: r(4, "dGGGGGGd"), 7: r(5, "G", 8, "g", 10, "G"), 8: r(5, "g", 10, "g"), 9: r(3, "mm", 10, "G"),
    10: r(2, "mMm", 11, "mm"), 11: r(4, "M", 8, "g", 9, "mm"), 12: r(5, "mm", 10, "M")})
# (his Blightcaps growing up and out at an angle from the top of his sides: the user, November 29, 2026)    # his Blightcaps growing out of his sides (the user)

# Sporebound: the red, beige-spotted Blightcap on top like a hat, his dark split helm and glowing green eyes below
# it, glowing green goo dripping and spattered round the egg
SPORE = pal([(44, 34, 30), (66, 52, 44), (92, 74, 62), (118, 98, 82)], R=(176, 40, 36), r=(120, 24, 28),
            y=(232, 218, 170), e=(200, 184, 140), G=(150, 235, 70), h=(94, 170, 40), o=(150, 80, 40), d=(40, 34, 34),
            D=(110, 96, 90), k=(6, 6, 8))
SPORE_V1 = D({
    0: r(5, "rRRRRr"), 1: r(3, "rRyRRRRyRr"), 2: r(2, "rRRyRRRRyRRr"), 3: r(2, "eeeeeeeeeeee"),
    4: r(4, "G", 5, "dDddDd", 11, "G"), 5: r(4, "dddddddd"), 6: r(3, "dd", 5, "GG", 7, "kk", 9, "GG", 11, "dd"),
    7: r(2, "G", 4, "d", 7, "kk", 11, "d"), 8: r(1, "h", 3, "o", 7, "kk", 12, "o", 14, "h"), 9: r(5, "o", 7, "kk", 10, "o"),
    10: r(1, "G", 7, "kk", 14, "G"), 11: r(4, "o", 7, "kk", 11, "o"), 12: r(2, "h", 13, "h"), 13: r(5, "G", 10, "G"),
    15: r(3, "hGGGGGGGGh")})

# Cinder Knight: a blackened egg cracked with lava, his helm lava visor near the top, his horns curling out from its sides
CIND = pal([(14, 12, 12), (28, 24, 24), (46, 40, 38), (68, 60, 56)], h=(40, 24, 56), H=(96, 64, 130), d=(30, 26, 26),
           D=(66, 58, 56), k=(6, 6, 8), L=(255, 122, 30), l=(214, 70, 14), y=(255, 214, 96))
CIND_V1 = D({
    1: r(3, "H", 12, "H"), 2: r(2, "H", 13, "H"), 3: r(1, "Hh", 13, "hH"), 4: r(1, "h", 5, "dddddd", 14, "h"),
    5: r(1, "h", 5, "LyLLyL", 14, "h"), 6: r(1, "hh", 5, "dkkkkd", 13, "hh"), 7: r(2, "h", 6, "dlld", 13, "h"),
    9: r(6, "Ll"), 10: r(4, "l", 6, "L", 11, "l"), 11: r(7, "L", 9, "lL"), 12: r(8, "L"), 13: r(6, "l", 9, "l")})


# Stormblade: an electric-blue egg with lightning crackling on it and his headband and scarf across it (no eyes)
STORM = pal([(6, 22, 90), (11, 42, 158), (30, 80, 230), (70, 130, 255)], n=(8, 12, 48), s=(200, 214, 232),
            S=(240, 246, 255), E=(46, 120, 255), e=(127, 168, 255), w=(225, 240, 255), y=(255, 240, 130))
STORM_V1 = D({
    3: r(8, "w"), 4: r(7, "w"), 5: r(7, "ww"), 6: r(3, "nnnnnnnnnn"), 7: r(3, "sssSyySsss", 13, "EEe"),
    8: r(2, "nnnnnnnnnnnn", 14, "Ee"), 9: r(8, "w", 14, "eE"), 10: r(7, "w", 13, "Ee"), 11: r(7, "ww", 14, "E"),
    12: r(6, "w", 15, "e"), 13: r(6, "w")})

# --- the finals (the user, November 29, 2026: "I like the V1 ... you're doing too much" on V2/V3)
# Sporebound: V1 with V3's smaller cap
SPORE_F = ["." * 16] * 4 + SPORE_V1[4:]
SPORE_F[1] = r(6, "rRRr")
SPORE_F[2] = r(5, "rRyRRr")
SPORE_F[3] = r(5, "eeeeee")
# Cinder Knight: V1's horns, his real face: two glowing orange eyes, under them the mouth grille (vertical lava
# slits), then the dark helm going down the egg
CIND_F = D({
    1: r(3, "H", 12, "H"), 2: r(2, "H", 13, "H"), 3: r(1, "Hh", 13, "hH"), 4: r(1, "h", 5, "dddddd", 14, "h"),
    5: r(1, "h", 5, "Ly", 9, "yL", 14, "h"), 6: r(1, "hh", 5, "LL", 7, "kk", 9, "LL", 13, "hh"),
    7: r(2, "h", 5, "dddddd", 13, "h"), 8: r(6, "L", 9, "L"), 9: r(6, "L", 9, "L"), 10: r(6, "l", 9, "l"),
    11: r(5, "dddddd"), 12: r(4, "l", 11, "l"), 13: r(6, "d", 9, "d")})
WRECK_FINAL = pal([(40, 48, 64), (64, 76, 94), (92, 106, 126), (122, 138, 158)], k=(10, 18, 34), r=(28, 38, 58),
                  E=(46, 120, 255), e=(127, 168, 255), c=(112, 128, 144), C=(64, 76, 96))
# Wreck Knight: V1 in his real helmet's colours (dark blue-black steel, steel grey, the blue porthole), no brass
WRECK_F = D({
    0: r(6, "cCCc"), 1: r(7, "cC"), 4: r(4, "r", 11, "r"), 5: r(6, "kkkk"), 6: r(5, "keEEEk"),
    7: r(3, "r", 5, "kEEEEk", 12, "r"), 8: r(5, "kEEEEk"), 9: r(6, "kkkk"), 10: r(4, "r", 11, "r"),
    12: r(3, "kkkkkkkkkk"), 13: r(4, "r", 6, "r", 9, "r", 11, "r")})
# Stormblade: V1 with his one glowing eye slit on a dark mask patch under the band
STORM_F = D({
    3: r(8, "w"), 4: r(7, "w"), 5: r(7, "ww"), 6: r(3, "nnnnnnnnnn"), 7: r(3, "sssSyySsss", 13, "EEe"),
    8: r(2, "nnnnnnnnnnnn", 14, "Ee"), 9: r(4, "nnnnnnnn", 14, "eE"), 10: r(4, "neeeeeen", 13, "Ee"),
    11: r(5, "nnnnnn", 14, "E"), 12: r(15, "e")})


# --- redrawn by hand (the user, November 29, 2026: "we need to change Sporebound, Wreck Knight looks goofy, make him
# have more aura, Stormblade, Thawed Axeman and Thawed Spearman"; "there is no yellow in Stormblade"): each egg its
# knight as the game draws him, in the picks' style (a full egg, his face on it, a few details past its edge)


def with_aura(grid, ch, keep=()):
    """`ch` in every empty cell outside the egg next to the egg or a detail (a soft glow round it)."""
    def filled(x, y):
        return 0 <= x < 16 and 0 <= y < 16 and (eggs.inside(x, y) or (grid[y][x] != "." and grid[y][x] not in keep))
    rows = [list(row) for row in grid]
    for y in range(16):
        for x in range(16):
            if grid[y][x] == "." and not eggs.inside(x, y) and any(
                    filled(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                rows[y][x] = ch
    return ["".join(r) for r in rows]


# Thawed Axeman: the bear's head worn as a helm over the top (its ears, its snout and nose), his grey face with its
# glowing ice-blue eyes under it, his beard of icicles hanging down the egg and off its foot
AXE_H = pal([(46, 32, 22), (66, 46, 32), (90, 64, 44), (116, 86, 60)], b=(34, 22, 16), p=(150, 108, 78),
            m=(128, 96, 68), n=(18, 12, 10), G=(70, 78, 90), g=(112, 120, 132), E=(170, 236, 255),
            w=(236, 250, 255), I=(170, 226, 246), i=(110, 180, 224))
AXE_H_GRID = [
    "................",
    "....bb....bb....",
    "....bpb..bpb....",
    "......n..n......",
    "......mmmm......",
    ".....mmnnmm.....",
    "......mmmm......",
    "....GGGGGGGG....",
    "....gEEggEEg....",
    "....gggggggg....",
    "....wIwIIwIw....",
    "....IiwIIwiI....",
    ".....IwiiwI.....",
    "......wIIw......",
    "......IiiI......",
    "......i..i......"]

# Thawed Spearman: the Rimehorn's pale frosted head worn as a helm, its clear-ice horn rising off the top and its
# tufted ears out at the sides, his grey face and glowing eyes under it, his icicle beard
SPEAR_H = pal([(118, 124, 134), (150, 156, 166), (184, 190, 200), (214, 220, 230)], d=(84, 90, 102),
              G=(74, 82, 94), g=(104, 112, 124), E=(170, 236, 255), w=(236, 250, 255), I=(150, 214, 246),
              i=(90, 160, 220))
SPEAR_H_GRID = [
    "........w.......",
    ".......Iw.......",
    ".......iI.......",
    ".......ii.......",
    "...d........d...",
    "..dd........dd..",
    "...dddddddddd...",
    "....GGGGGGGG....",
    "....gEEggEEg....",
    "....gggggggg....",
    "....IwIwwIwI....",
    "....wIiwwiIw....",
    ".....wIiiIw.....",
    "......IwwI......",
    "......iIIi......",
    ".......ii......."]

# Sporebound: his great dark-red Blightcap with its beige spots sitting on the egg like a hat, wider than it, green goo
# dripping off its rim, under it his dark helm with its glowing green T
SPORE_H = pal([(30, 28, 26), (46, 42, 38), (62, 56, 50), (82, 74, 66)], r=(68, 16, 14), R=(112, 30, 24),
              Y=(210, 190, 146), G=(150, 235, 70), g=(92, 172, 40), m=(70, 100, 36))
SPORE_H_GRID = [
    "................",
    ".....rRRRRr.....",
    "...rRYRRRRYRr...",
    "..rRRRRRYRRRRr..",
    ".rRYRRRRRRRRYRr.",
    ".rrrrrrrrrrrrrr.",
    "..G..G......G...",
    "..g...GGGG..g...",
    "..g....GG.......",
    ".......GG.......",
    ".......gg.......",
    "....m......m....",
    ".........m......",
    "................",
    "................",
    "................"]

# Wreck Knight: his steel diving helmet, its big porthole ringed with bolts and glowing blue, the valve on top, the
# blue-lit collar at its foot, and the Dross's electric blue round him: a soft glow and sparks of lightning
WRECK_H = pal([(68, 72, 80), (94, 98, 106), (122, 126, 134), (152, 156, 164)], K=(40, 44, 52), k=(172, 176, 182),
              N=(14, 24, 64), B=(46, 120, 255), L=(150, 190, 255), W=(225, 238, 255), v=(84, 88, 96),
              C=(22, 32, 62), c=(90, 150, 255), a=(46, 120, 255), A=(170, 210, 255), h=(26, 48, 116))
WRECK_H_GRID = with_aura([
    "...A.......a....",
    ".......vv.......",
    ".......KK.......",
    "................",
    "................",
    "......KkKK......",
    ".....KNBBNK.....",
    ".a...kBWLBk.....",
    "A....KBLBBK...a.",
    ".a...kNBBNk..A..",
    "......KKkK......",
    "..............a.",
    "...CCCCCCCCCC...",
    "..a.cccccccc....",
    "......CCCC...A..",
    "....A..........."], "h", keep="aA")

# Stormblade: his dark navy hood, the silver headband across it with its scarf streaming off to the side, his mask
# with its one glowing slit, a bolt of lightning down the egg (no yellow: the user)
STORM_H = pal([(8, 16, 50), (14, 30, 90), (24, 50, 140), (38, 78, 190)], s=(160, 170, 184), S=(214, 222, 232),
              n=(6, 10, 30), L=(140, 190, 255), E=(46, 120, 255), e=(127, 168, 255), w=(205, 228, 255))
STORM_H_GRID = [
    "................",
    "................",
    "................",
    "......e.........",
    "................",
    "....sSsssssssEe.",
    "....nnnnnnnn.Ee.",
    "....nLLLLLLn..Ee",
    "....nnnnnnnn...e",
    "..........w.....",
    ".........w......",
    "........www.....",
    ".........w......",
    "........w.......",
    "................",
    "................"]


HEAD_OPTIONS = [("F", "Final", "")]
HAND = {"thawed_axe": (AXE_H, [AXE_H_GRID]), "thawed_spear": (SPEAR_H, [SPEAR_H_GRID]),
        "blight_warden": (WARD, [WARD_V1]), "sporebound": (SPORE_H, [SPORE_H_GRID]), "cinder": (CIND, [CIND_F]),
        "wreck": (WRECK_H, [WRECK_H_GRID]), "stormblade": (STORM_H, [STORM_H_GRID])}
NAMES = {"thawed_axe": "Thawed Axeman", "thawed_spear": "Thawed Spearman", "blight_warden": "Blight Warden",
         "sporebound": "Sporebound", "cinder": "Cinder Knight", "wreck": "Wreck Knight", "stormblade": "Stormblade"}


THIN = {}      # their fur and hide lines: only every third mark stays


def thinned(knight, grid):
    letters = THIN.get(knight, "")
    return ["".join("." if ch in letters and (x * 7 + y * 13) % 3 else ch for x, ch in enumerate(row))
            for y, row in enumerate(grid)]


def hand(knight):
    palette, grids = HAND[knight]
    grids = [thinned(knight, g) for g in grids]
    return (knight, NAMES[knight], [(lab, nm, note, palette, g) for (lab, nm, note), g in zip(HEAD_OPTIONS, grids)])


KNIGHTS = [hand("thawed_axe"), hand("thawed_spear"), hand("blight_warden"), hand("sporebound"), hand("cinder"),
           ("flamehand", "Flamehand", [("A", "Flames at his sides", "", FLAME_PAL, FLAME_A)]), hand("wreck"),
           hand("stormblade"),
           ("geode", "Geode Knight", [("A", "Crystals through stone", "", GEODE_PAL, GEODE_A)]),
           ("rockfall", "Rockfall Knight", [("A", "Moss and flower", "", ROCK_PAL, ROCK_A)])]


# the geometry of each knight in the game (assets/dross/geo/entity/knightmob/<model>)
MODELS_OF = {"thawed_axe": "thawedaxe", "thawed_spear": "thawedspear", "blight_warden": "warden"}
PICKS = {k[0]: "F" for k in KNIGHTS}
# the user's picks (November 29, 2026: "Flamehand is also good for A", "Rockfall Knight A is fine", "I like that
# Geode Knight"); the other seven wear V1 until the user picks
PICKS.update({"flamehand": "A", "rockfall": "A", "geode": "A"})      # the picks keep their label A; all ten are final now
PICKED = ["flamehand", "rockfall", "geode"]


def compose(overlay, palette):
    rows = []
    for y in range(16):
        row = ""
        for x in range(16):
            ch = overlay[y][x]
            row += ch if ch != "." else ("~" if eggs.inside(x, y) and "~" in palette else ".")
        rows.append(row)
    return rows


def design(knight, option):
    label, name, note, palette, overlay = option
    return (f"{knight}_{label}", name, note, palette, compose(overlay, palette))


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
            if "~" in palette and eggs.inside(x, y) and im.getpixel((x, y))[3] != 255:
                problems.append(f"{knight} {label}: a hole in the egg at {x},{y}")
    return problems


def pick_of(knight):
    options_ = dict((k[0], k[2]) for k in KNIGHTS)[knight]
    return next(o for o in options_ if o[0] == PICKS[knight])


def sheet():
    """The ten finals, each big beside its real head, then the creative tab's row."""
    font = eggs.font
    big = 7
    bw = 16 * big + 8
    cell = 2 * bw + 30
    cols = 5
    W = cols * cell + 20
    top = 50
    row_h = bw + 90
    out = Image.new("RGBA", (W, top + 2 * row_h + 110), (30, 33, 40, 255))
    d = ImageDraw.Draw(out)
    d.text((15, 10), "The elemental knights' spawn eggs: the ten finals, each beside its real head in the game",
           font=font(20), fill=(235, 238, 245))
    for i, (knight, name, _opts) in enumerate(KNIGHTS):
        x = 15 + (i % cols) * cell
        y = top + (i // cols) * row_h
        egg_im = eggs.draw(design(knight, pick_of(knight)))
        back = Image.new("RGBA", (bw, bw), (62, 66, 76, 255))
        back.alpha_composite(egg_im.resize((16 * big, 16 * big), Image.NEAREST), (4, 4))
        out.alpha_composite(back, (x, y))
        fb = Image.new("RGBA", (bw, bw), (62, 66, 76, 255))
        fb.alpha_composite(knight_face.face(MODELS_OF.get(knight, knight), 16 * big), (4, 4))
        out.alpha_composite(fb, (x + bw + 8, y))
        d.text((x, y + bw + 6), name, font=font(15), fill=(240, 240, 240))
        d.text((x + bw + 8, y + bw + 8), "in the game", font=font(12), fill=(190, 196, 208))
        out.alpha_composite(eggs.slot(egg_im, 2), (x, y + bw + 30))
    y = top + 2 * row_h
    d.text((15, y), "The creative tab", font=font(15), fill=(240, 240, 240))
    for i, (knight, _n, _o) in enumerate(KNIGHTS):
        out.alpha_composite(eggs.slot(eggs.draw(design(knight, pick_of(knight))), 3), (15 + i * 62, y + 26))
    return out.crop((0, 0, W, y + 90))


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
