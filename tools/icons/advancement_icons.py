"""
The bosses' advancement icons (the user, October 29, 2026: "change the advancement image of the Emberdactyl and the
Huntsman to something more creative than just their spawn eggs"). An advancement shows a 16x16 item, so each icon is a
small picture of the deed, drawn as pixel art (rows of letters, '.' empty; each design's palette says what a letter
is), shaded like vanilla's items (a dark outline, light from the top left). In the game they're icon-only items
(dross:wings_clipped_icon, dross:hunter_hunted_icon, dross:set_in_stone_icon, dross:down_the_drain_icon: not in any
creative tab) that the advancements' JSONs point at. Then (the same day): the Huntsman's eyes crossed out (H4, H5),
and the Cinder Colossus's "Set in Stone" (S1-S3; it was plain obsidian) and the Rat King's "Down the Drain" (D1-D3;
it was his spawn egg) drawn too.

  python tools/icons/advancement_icons.py   the option sheets (boss-previews/cinder_wastes/emberdactyl/
                                            advancement_icon/options.png, boss-previews/rimefall/huntsman/
                                            advancement_icon/options.png, boss-previews/cinder_wastes/
                                            cinder_colossus/advancement_icon/options.png, boss-previews/blightwood/
                                            rat_king/advancement_icon/options.png), every option's texture on its own
                                            (<that folder>/textures/<label>.png) and the picked icons' textures
                                            (src/main/resources/assets/dross/textures/item/<icon>.png)

To use another option, change PICKS and run it again.
"""
import io
import math
import os
import sys
import zipfile

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TEXTURES = os.path.join(ROOT, "src", "main", "resources", "assets", "dross", "textures", "item")
FRAME_TEXTURE = os.path.join(ROOT, "src", "main", "resources", "assets", "dross", "textures", "block",
                             "dross_portal_frame.png")         # the Dross tab's background
# Minecraft's own advancement frames (preview only: read from the game jar in the Gradle cache, never shipped)
JAR = os.path.join(os.path.expanduser("~"), ".gradle", "caches", "forge_gradle", "minecraft_repo", "versions", "1.20.1",
                   "client-extra.jar")

ICONS = {"wings_clipped": "wings_clipped_icon", "hunter_hunted": "hunter_hunted_icon",      # the item each one is
         "set_in_stone": "set_in_stone_icon", "down_the_drain": "down_the_drain_icon",
         "last_laugh": "last_laugh_icon"}                                   # (no texture is written until it's picked)
PREVIEWS = {"wings_clipped": os.path.join(ROOT, "boss-previews", "cinder_wastes", "emberdactyl", "advancement_icon"),
            "hunter_hunted": os.path.join(ROOT, "boss-previews", "rimefall", "huntsman", "advancement_icon"),
            "set_in_stone": os.path.join(ROOT, "boss-previews", "cinder_wastes", "cinder_colossus", "advancement_icon"),
            "down_the_drain": os.path.join(ROOT, "boss-previews", "blightwood", "rat_king", "advancement_icon"),
            "last_laugh": os.path.join(ROOT, "boss-previews", "blightwood", "trickster", "advancement_icon")}
TITLES = {"wings_clipped": "Wings Clipped (beat the Emberdactyl and its young reborn)",
          "hunter_hunted": "The Hunter Hunted (bring down the Huntsman and his Alpha Moose)",
          "set_in_stone": "Set in Stone (defeat the Cinder Colossus)",
          "down_the_drain": "Down the Drain (end the Rat King's reign beneath Blightwood)",
          "last_laugh": "The Last Laugh (silence the Lord of the Flock in his rotting field)"}
# not picked yet (October 29, 2026): option 1 of each stands in until the user picks, but the Huntsman's H4 (the
# user: "for the huntsman achievement make it so that like his eyes are crossed out died")
# (the user's picks, October 30: H3 with crossed-out eyes, D1; Set in Stone S4 until they pick from round 2)
PICKS = {"wings_clipped": "W1", "hunter_hunted": "H3", "set_in_stone": "S4", "down_the_drain": "D1",
         "last_laugh": "L1"}   # (L1: the user, December 19, 2026, "L1 is the best")
# (last_laugh has no pick yet: leave it out of PICKS, so no texture is written into src/ for it, until the user picks)

# ---------------------------------------------------------------- the Emberdactyl: its obsidian hide (black to violet,
# lit from the top left), its scalloped membrane, lava and embers (the Fire Necromancer's colours, never the Dross blue)
EMBER = {"k": (14, 8, 20), "o": (32, 22, 46), "O": (58, 42, 84), "V": (92, 70, 130), "v": (132, 104, 176),
         "m": (60, 34, 76), "M": (92, 54, 108), "n": (122, 80, 140),                # the membrane, lighter than bone
         "r": (130, 36, 14), "l": (214, 80, 16), "L": (255, 150, 30), "y": (255, 228, 120), "w": (255, 250, 228)}
# an iron sword (W3): its blade and crossguard, a dark leather grip
IRON = {"i": (36, 38, 44), "I": (110, 114, 124), "j": (176, 182, 194), "J": (232, 236, 242),
        "g": (60, 38, 26), "G": (104, 66, 40), "h": (146, 98, 60)}

# ---------------------------------------------------------------- the Huntsman: his wolf hood (tools/eggs/eggs.py's
# WOLF_HOOD, FACE, BONE, ANTLER), his ice-fletched arrows and spear (the Moonsilver Spear's ice), the Alpha Moose's
# frosted palm antlers (its skull's bone, icicles)
HOOD = {"1": (30, 32, 40), "2": (46, 48, 58), "3": (70, 74, 88), "4": (98, 104, 120), "f": (176, 188, 204),
        "p": (64, 54, 62), "n": (16, 16, 20), "k": (8, 8, 10), "K": (24, 24, 30), "E": (176, 236, 255),
        "e": (64, 152, 236), "d": (70, 86, 104), "a": (232, 226, 210)}
ANTLER = {"x": (84, 70, 52), "T": (150, 132, 104), "t": (196, 180, 150), "u": (228, 216, 190)}
SHAFT = {"S": (60, 43, 30), "s": (96, 70, 48), "q": (128, 96, 64)}
ICE = {"B": (70, 120, 176), "b": (112, 166, 218), "c": (168, 210, 240), "C": (232, 246, 252),
       "g": (53, 61, 82), "H": (134, 146, 173), "h": (210, 218, 234), "W": (242, 245, 252)}
BONE = {"z": (96, 90, 80), "Z": (150, 144, 132), "v": (196, 190, 176), "V": (228, 224, 214), "Y": (250, 250, 244),
        "k": (60, 56, 50)}                                                         # its eye sockets and nostrils
WOOD = {"w": (52, 34, 22), "W": (86, 58, 36), "m": (118, 82, 50), "M": (150, 108, 68), "o": (196, 160, 70)}
HUNT = {**HOOD, **ANTLER, **SHAFT, **ICE}


# ---------------------------------------------------------------- drawing helpers

def blank():
    return [["."] * 16 for _ in range(16)]


def bevel(mask, outline, dark, mid, lit):
    """A solid shape shaded like a vanilla item: `mask` is 16 rows with '#' where it is; its edge pixels are `outline`,
    the inside pixels next to its top or left edge `lit`, those next to its bottom or right edge `dark`, the rest
    `mid` (letters of the design's palette)."""
    def on(x, y):
        return 0 <= x < 16 and 0 <= y < 16 and mask[y][x] == "#"

    def edge(x, y):
        return on(x, y) and not (on(x - 1, y) and on(x + 1, y) and on(x, y - 1) and on(x, y + 1))
    out = blank()
    for y in range(16):
        for x in range(16):
            if not on(x, y):
                continue
            if edge(x, y):
                out[y][x] = outline
            elif edge(x - 1, y) or edge(x, y - 1):
                out[y][x] = lit
            elif edge(x + 1, y) or edge(x, y + 1):
                out[y][x] = dark
            else:
                out[y][x] = mid
    return ["".join(r) for r in out]


def spans(ranges):
    """A mask from {row: [(first, last), ...]}."""
    out = blank()
    for y, rs in ranges.items():
        for a, b in rs:
            for x in range(a, b + 1):
                out[y][x] = "#"
    return ["".join(r) for r in out]


def stack(*layers):
    """Layers of 16 rows each, later ones over earlier ones ('.' lets the one under it show)."""
    out = blank()
    for layer in layers:
        for y, row in enumerate(layer):
            for x, ch in enumerate(row):
                if ch != ".":
                    out[y][x] = ch
    return ["".join(r) for r in out]


def put(rows, changes):
    """Rows with single pixels changed: {(x, y): letter}."""
    out = [list(r) for r in rows]
    for (x, y), ch in changes.items():
        out[y][x] = ch
    return ["".join(r) for r in out]


# ---------------------------------------------------------------- Wings Clipped: the Emberdactyl's wing

# W1: one wing spread, its long finger sheared off on a glowing cut, the tip tumbling away, embers falling
CLIPPED_WING = [
    "................",
    "...........k....",
    "...v....kkkvL...",
    "....vkkkvvvOy...",
    "....kVvvOOOnL...",
    "....kvOOonMMy...",
    "...kvOnonooML...",
    "...kvOnonMMol..L",
    "..kvOnMMonMMr...",
    "..kvOnMMoMMl.y..",
    ".kvOnMMMoMl...kk",
    ".kvOnMMMMol..kvy",
    ".kvOnMMllo..kvOL",
    "kvOnlL......kOl.",
    "kvOl...y.....kl.",
    ".kk..........L.."]

# W2: the wing's long finger snapped, its outer half hanging at a broken angle, lava welling at the break, the membrane
# torn between them
SNAPPED_WING = [
    "................",
    "................",
    "...v....kkk.....",
    "....vkkkvvvLk...",
    "....kVvvOOOyLk..",
    "....kvOOonMLvOk.",
    "...kvOnonoo.kvO.",
    "...kvOnonM.l.kvk",
    "..kvOnMMon.L.kOk",
    "..kvOnMMoMl...kl",
    ".kvOnMMMoMl....L",
    ".kvOnMMMMol.....",
    ".kvOnMMllo...y..",
    "kvOnlL..........",
    "kvOl...y........",
    ".kk............."]

# W3: the whole wing pinned to the ground by your sword, driven through its membrane, lava welling round the blade
WING = [
    "..............kk",
    "...........kkkvv",
    "...v....kkkvvvOO",
    "....vkkkvvvOOOL.",
    "....kVvvOOOnnl..",
    "....kvOOonMMMl..",
    "...kvOnonooMMl..",
    "...kvOnonMMool..",
    "..kvOnMMonMMMo..",
    "..kvOnMMoMMl....",
    ".kvOnMMMoMl.....",
    ".kvOnMMMMol.....",
    ".kvOnMMllo......",
    "kvOnlL..........",
    "kvOl............",
    ".kk............."]
PINNING_SWORD = [
    "Ji..............",
    "ihg.............",
    ".gGg.Ji.........",
    "..gGIi..........",
    "...IJji.........",
    "..IiiJji........",
    ".....iJji.......",
    "......iJji......",
    "......LiJji.....",
    ".......yiJji....",
    ".........iJji...",
    "..........iJji..",
    "...........iJji.",
    "............iji.",
    "...........lLyLl",
    "..........l..L.."]
PINNED_WING = stack(WING, PINNING_SWORD)

WINGS = [
    ("W1", "The clipped wing", "one obsidian wing spread, its long finger sheared off on a glowing cut, the tip "
     "tumbling away in embers", EMBER, CLIPPED_WING),
    ("W2", "The broken wing", "its wing's long finger snapped, the outer half hanging at a broken angle, lava "
     "welling at the break and the membrane torn", EMBER, SNAPPED_WING),
    ("W3", "Pinned down", "its whole wing pinned to the ground by your sword, driven through the membrane, lava "
     "welling round the blade", {**EMBER, **IRON}, PINNED_WING),
]


# ---------------------------------------------------------------- The Hunter Hunted: the Huntsman

# his antlers rising out of his hood, both sides
ANTLERS = [
    "u.u..........u.u",
    "t.tu........ut.t",
    ".tTt........tTt.",
    "..Tx........xT..",
] + ["." * 16] * 12

# H1: his wolf hood (eggs.py's H2, lower, under his antlers) with an ice-fletched arrow clean through it: the
# fletching out of one side, the head out of the other
PIERCED_HOOD = stack(ANTLERS, [
    "................",
    "................",
    "....1......1....",
    "....2p....p2....",
    "c...2p2f32p2....",
    "bc..2n344fn2.H..",
    "SBss23344332sHhW",
    "bc.1234nn4321H..",
    "c..122k44k221...",
    "..12kka33akk21..",
    "..12keEkkEek21..",
    "..12kkkkkkkk21..",
    "...1kkkkkkkk1...",
    "...KkkkkkkkkK...",
    "....KkkkkkkK....",
    "......KKKK......"])

# H3: his hood mounted on a wooden plaque, a hunter's trophy: the hunter's own head on your wall, his eyes gone dark
PLAQUE = bevel(spans({3: [(3, 12)], 4: [(2, 13)], **{y: [(1, 14)] for y in range(5, 12)}, 12: [(2, 13)],
                      13: [(3, 12)], 14: [(5, 10)], 15: [(7, 8)]}), "w", "W", "m", "M")
MOUNTED_HOOD = put(stack(PLAQUE, ANTLERS, [
    "................",
    "................",
    "....1......1....",
    "....2p....p2....",
    "....2p2f32p2....",
    "....2n344fn2....",
    "....23344332....",
    "....234nn432....",
    "....2k4444k2....",
    "....kka33akk....",
    "....kdkkkkdk....",
    "....kkkkkkkk....",
    ".....kkkkkk.....",
    "................",
    "................",
    "................"]), {(7, 13): "o", (8, 13): "o"})

# H2: the Alpha Moose's skull, front on, its great palm antlers hung with icicles, and his ice spear snapped in two
# under it (the head half on the left, the butt half on the right, splinters at both broken ends)
MOOSE_SKULL = [
    "V.V.V......V.V.V",
    "vVvVvV....VvVvVv",
    "zvVVVvZ..ZvVVVvz",
    ".zvVVvvZZvvVVvz.",
    "..zZZvVVVVvZZz..",
    ".c.c.zVYYVz.c.c.",
    ".b.b.zvVVvz.b.b.",
    "...b.zkvvkz.b...",
    ".....zvVVvz.....",
    "......vVVv......",
    "......vVVZ......",
    "......zvvz......",
    "......zkkz......",
    ".......zz.......",
    "................",
    "................"]
SNAPPED_SPEAR = stack(MOOSE_SKULL, [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "W...............",
    "hW..............",
    "Hhs.............",
    ".gSss........q.q",
    "...SSsq.....qssS",
    "......q.q..qsSS.",
    "..........sSS...",
    "........ssS.....",
    ".......SS......."])

# H4, H5 (the user, October 29, 2026: "make it so that like his eyes are crossed out died"): his glowing blue eyes
# crossed out, a cartoon X of dead white for each, in his black face (rows 10-12, under the hood's fangs)
DEAD = {"X": (210, 214, 222)}
X_EYES = {(5, 10): "k", (6, 10): "k", (9, 10): "k", (10, 10): "k",
          (4, 10): "X", (6, 10): "X", (5, 11): "X", (4, 12): "X", (6, 12): "X",
          (9, 10): "X", (11, 10): "X", (10, 11): "X", (9, 12): "X", (11, 12): "X"}
# the mounted hood's (H3: its face narrower and higher on the plaque, its eyes at 5,10 and 10,10 gone dark). Its X's
# are half the size of H4's (the user, October 30: "make the X smaller for the Huntsman's dead eyes"): a 16-pixel icon
# has no smaller X than 3 x 3 pixels, so H3 is drawn at 32 x 32 (Minecraft shows it at the same size, with twice the
# detail) and each X is 3 x 3 of those finer pixels, over its eye (FINE, in 32 x 32 pixels)
MOUNTED_DEAD_EYES = {(5, 10): "k", (10, 10): "k"}
MOUNTED_FINE_X = {(x0 + dx, 20 + dy): "X" for x0 in (9, 20) for dx, dy in ((0, 0), (2, 0), (1, 1), (0, 2), (2, 2))}
# his hood and antlers alone (H1 without the arrow)
BARE_HOOD = stack(ANTLERS, [
    "................",
    "................",
    "....1......1....",
    "....2p....p2....",
    "....2p2f32p2....",
    "....2n344fn2....",
    "....23344332....",
    "...1234nn4321...",
    "...122k44k221...",
    "..12kka33akk21..",
    "..12keEkkEek21..",
    "..12kkkkkkkk21..",
    "...1kkkkkkkk1...",
    "...KkkkkkkkkK...",
    "....KkkkkkkK....",
    "......KKKK......"])

HUNTED = [
    ("H1", "Pierced hood", "his wolf hood under his antlers, an ice-fletched arrow clean through it: the fletching "
     "out of one side, the head out of the other", HUNT, PIERCED_HOOD),
    ("H2", "The Alpha's skull, the broken spear", "the Alpha Moose's bone skull front on, its great palm antlers "
     "hung with icicles, and his ice spear snapped in two under it", {**BONE, **SHAFT, **ICE}, SNAPPED_SPEAR),
    ("H3", "The hunter's trophy", "his own hood and antlers mounted on a wooden plaque like one of his trophies, his "
     "eyes crossed out: dead (the user's pick, October 30: \"use H3 ... just cross his eyes out\")",
     {**HOOD, **ANTLER, **WOOD, **DEAD}, put(MOUNTED_HOOD, MOUNTED_DEAD_EYES)),
    ("H4", "Pierced and crossed out", "H1, the arrow clean through his wolf hood, and his glowing blue eyes crossed "
     "out: dead", {**HUNT, **DEAD}, put(PIERCED_HOOD, X_EYES)),
    ("H5", "Crossed out", "his wolf hood under his antlers with no arrow, his eyes crossed out: dead",
     {**HUNT, **DEAD}, put(BARE_HOOD, X_EYES)),
]


# ---------------------------------------------------------------- Set in Stone: the Cinder Colossus (the user, October
# 29, 2026: "make custom advancement for the colossus as well not just obsidian"). Its scorched stone, obsidian
# (violet black, glossy), the last of its lava; fire colours only, never the Dross blue
COLOSSUS = {"k": (14, 10, 16), "x": (4, 2, 6), "2": (48, 42, 40), "3": (70, 62, 58), "4": (96, 86, 80),
            "5": (126, 114, 106), "o": (24, 16, 34), "O": (46, 32, 64), "V": (76, 56, 106), "g": (140, 116, 180),
            "r": (110, 30, 12), "l": (200, 72, 14), "L": (255, 150, 30), "y": (255, 226, 120),
            "s": (150, 146, 150), "S": (104, 100, 106), "t": (196, 192, 196)}

# S1: its cracked three-eyed face cooling: the brow still scorched stone, its three eyes dimming to a last red, the
# cooling front a crack of fading lava, its jaw and beard of shards gone to obsidian, its horns
COOLING_FACE = [
    ".k............k.",
    ".kO..........Ok.",
    "..kO.kkkkkk.Ok..",
    "..kOk445544kOk..",
    "..k4554rr5545k..",
    "..k4443ll3444k..",
    "..kkkkk33kkkkk..",
    "..k3krl33lrk3k..",
    "..k33l3443l33k..",
    "..kVOOlOOlOOVk..",
    "..kOkkkkkkkkOk..",
    "..kOVrOOOOrVOk..",
    "...kOgkOOkVOk...",
    "...kOkVkkOkOk...",
    "....k.kVk.k.k...",
    ".......k........"]
# S2: its fist turned to obsidian, knuckles up, a last glow in the cracks between its fingers
OBSIDIAN_FIST = [
    "................",
    "....kkk.kkk.....",
    "...kVgVkVgVkkk..",
    "..kkOVOkOVOkVgk.",
    ".kVgkOOkOOlkOVOk",
    ".kOVkOlkOOOkOOOk",
    ".kOOkOOkOrOkOOok",
    ".kOOOkOkOOokOook",
    ".kOVgVVVVgOkook.",
    ".kOOOOOOOOOOlok.",
    "..kOOOlOOOOOook.",
    "..kOOOOrOOOook..",
    "...kOOOOOOOok...",
    "....kOOOOOok....",
    "....kVOOOOOk....",
    "....kkkkkkkk...."]
# S3: its twin volcanoes gone cold, obsidian lit from the left, an ember in one crater, a wisp of smoke from the other
COLD_VOLCANOES = [
    "............t...",
    "...........s....",
    "............S...",
    "...........s....",
    "..........kxk...",
    "..krk.....kVok..",
    "..kVok...kVgook.",
    ".kVgook..kVOook.",
    ".kVOlok.kVOOoook",
    "kVgOoookVOOOlook",
    "kOOOoooVVgOOoook",
    "kOOroooVOOOOoook",
    "kOOOooVVOOOOorok",
    "kOOOooVOOOrOoook",
    "kkkkkkkkkkkkkkkk",
    "................"]

# (round 1: the user, October 30, 2026, "I don't like any of the colossus options": kept here, out of the sheet; their
# sheet and textures are in boss-previews/cinder_wastes/cinder_colossus/advancement_icon/round1/)
SET_IN_STONE_ROUND1 = [
    ("S1", "Cooling face", "its cracked three-eyed face cooling: the brow still scorched stone, its eyes dimming to a "
     "last red, a crack of fading lava, its jaw and beard of shards gone to obsidian", COLOSSUS, COOLING_FACE),
    ("S2", "Obsidian fist", "its great fist turned to obsidian, knuckles up, a last glow in the cracks", COLOSSUS,
     OBSIDIAN_FIST),
    ("S3", "Cold volcanoes", "its twin volcanoes gone cold as obsidian, an ember left in one crater, a wisp of smoke "
     "from the other", COLOSSUS, COLD_VOLCANOES),
]

# Round 2 (October 30): bolder shapes. Its obsidian and lava, with steel, gold and wood for your weapons.
COLD = {**COLOSSUS, "a": (40, 42, 50), "b": (112, 118, 130), "c": (178, 184, 196), "d": (236, 240, 246),
        "e": (58, 36, 22), "f": (98, 64, 38), "F": (140, 96, 58), "G": (232, 186, 60), "n": (150, 104, 24)}

# S4: the sword in the stone ("Set in Stone"): your sword plunged into a boulder of its obsidian, the cut glowing
# where the blade went in, the lava cracks running out from it fading
SWORD_IN_STONE = [
    ".......kk.......",
    "......kGGk......",
    "......kfek......",
    "......kfek......",
    "..kkkkkfekkkkk..",
    "..kGGGGGGGGGnnk.",
    "..kkkkkcbkkkkkk.",
    "......kcbk......",
    "....kkkdbkkk....",
    "..kkVggcbVOOkk..",
    ".kVgVOOlrOOOOok.",
    ".kgVOOrlLlOOOok.",
    "kVOOOrOOOrlOOook",
    "kVOOrOOOOOrOoook",
    "kOOOOOOOOOOooook",
    ".kkkkkkkkkkkkkk."]


# S5: the obsidian statue: the Colossus itself cooled for good, side on, hunched on its knuckles, the volcano on its
# back (a last ember in its crater), its horn, a dark red eye, on a plinth of scorched stone
def _statue():
    body = bevel(spans({1: [(5, 6)], 2: [(4, 7)], 3: [(4, 7)], 4: [(2, 9), (12, 12)], 5: [(1, 10), (12, 13)],
                        6: [(1, 14)], 7: [(1, 14)], 8: [(1, 14)], 9: [(1, 4), (8, 13)], 10: [(2, 4), (9, 12)],
                        11: [(2, 4), (9, 12)], 12: [(1, 5), (8, 13)]}), "k", "o", "O", "V")
    plinth = bevel(spans({13: [(0, 15)], 14: [(0, 15)], 15: [(0, 15)]}), "k", "3", "4", "5")
    return put(stack(plinth, body), {(5, 1): "l", (6, 1): "L", (5, 2): "r", (6, 2): "l",       # the ember in its crater
                                     (13, 7): "l", (12, 7): "r",                                   # its eye
                                     (3, 5): "g", (4, 4): "g", (5, 3): "g", (7, 5): "g",           # glints on its back
                                     (6, 7): "r", (10, 10): "r", (3, 10): "r"})                    # last cracks


# S6: its heart gone cold: the lava core it burned with, half crusted over in obsidian, the last of it glowing through
def _cold_heart():
    rows = blank()
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** 0.5
            if d > 7.3:
                continue
            if d > 6.4:
                rows[y][x] = "k"
            elif x + y + (2 if (x * 7 + y * 3) % 5 == 0 else 0) > 17:
                # still molten: hotter towards its middle, cracked by dark seams
                seam = (x - y) % 4 == 0 or (x + 2 * y) % 7 == 0
                rows[y][x] = "r" if seam else ("y" if d < 3.0 else "L" if d < 4.6 else "l")
            else:
                rows[y][x] = "V" if x + y < 7 else ("O" if x + y < 13 else "o")
    rows = ["".join(r) for r in rows]
    return put(rows, {(4, 3): "g", (3, 4): "g", (5, 2): "g", (3, 5): "V"})


# S7: the pickaxe in the shell: a plate of its shell lying cracked, your pickaxe's point buried in it, lava glowing up
# through the split (pickaxes crack its shell twice as fast)
def _pick_in_shell():
    rock = bevel(spans({10: [(1, 14)], **{y: [(0, 15)] for y in range(11, 15)}, 15: [(1, 14)]}), "k", "o", "O", "V")
    g = [list(r) for r in rock]
    handle = [(2, 1), (3, 2), (4, 3), (5, 4), (6, 5), (7, 6), (8, 7)]
    head = [(13, 4), (12, 5), (11, 6), (10, 7), (9, 8), (8, 9), (7, 10)]
    shape = set(handle) | {(x + 1, y) for x, y in handle} | set(head) | {(x, y + 1) for x, y in head[:-1]}
    for x, y in shape:                                 # its outline, over the air only
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if 0 <= x + dx < 16 and 0 <= y + dy < 16 and g[y + dy][x + dx] == "." and (x + dx, y + dy) not in shape:
                    g[y + dy][x + dx] = "k"
    for x, y in handle:
        g[y][x] = "F"
        g[y][x + 1] = "e"
    for i, (x, y) in enumerate(head):
        g[y][x] = "d" if i == 0 else "c"
        if i < len(head) - 1:
            g[y + 1][x] = "b" if i else "c"
    g[10][7] = "a"                                     # its point going in, and the split glowing round it
    for (x, y), ch in {(6, 11): "L", (7, 11): "l", (5, 11): "l", (6, 12): "l", (4, 12): "r", (8, 12): "r",
                       (9, 13): "r", (3, 13): "r", (2, 11): "g", (1, 12): "V"}.items():
        g[y][x] = ch
    return ["".join(r) for r in g]


SET_IN_STONE = [
    ("S4", "Sword in the stone", "Set in Stone: your sword plunged into a boulder of its obsidian, the cut glowing "
     "where the blade went in, lava cracks running out from it and fading", COLD, SWORD_IN_STONE),
    ("S5", "The obsidian statue", "the Colossus itself cooled for good, side on, hunched on its knuckles, the volcano on "
     "its back with a last ember, its horn and a dark red eye, on a plinth of scorched stone", COLD, _statue()),
    ("S6", "Heart gone cold", "the lava core it burned with, half crusted over in obsidian, the last of it glowing "
     "through the cracks", COLD, _cold_heart()),
    ("S7", "Pickaxe in the shell", "your pickaxe's point buried in a cracked plate of its shell, lava glowing up "
     "through the split (pickaxes crack its shell twice as fast)", COLD, _pick_in_shell()),
]


# ---------------------------------------------------------------- Down the Drain: the Rat King (the user, October 29,
# 2026: "for the rat king change it up for his"). His grey-green fur, pink ears and nose, gold crown with its green gem,
# his staff's green orb, an iron sewer grate over murky water
RAT = {"k": (16, 16, 14), "1": (40, 46, 36), "2": (60, 70, 54), "3": (86, 98, 76), "4": (116, 128, 100),
       "5": (150, 160, 132), "P": (218, 130, 146), "p": (166, 92, 106), "G": (250, 204, 70), "g": (186, 132, 30),
       "d": (120, 82, 18), "h": (130, 236, 96), "H": (70, 186, 62), "q": (196, 255, 160), "W": (176, 178, 170),
       "w": (236, 236, 228), "B": (226, 216, 186), "i": (54, 56, 60), "I": (96, 98, 104), "j": (140, 142, 148),
       "x": (6, 8, 6), "m": (60, 72, 34), "s": (60, 40, 26), "S": (96, 66, 40), "t": (132, 94, 58),
       "X": (236, 236, 228)}

# D1: his gold crown, its green gem glinting, slipping down between the bars of a sewer grate
CROWN_IN_DRAIN = [
    "...k...k...k....",
    "..kGk.kGk.kGk.q.",
    "..kGGkGhGkGGk...",
    "..kGGGGGGGGGk...",
    "..kgGgGhqGgGk...",
    ".iikGGGhGGGkii..",
    ".iIjGIgIgIGjIji.",
    ".ixIgxgxgxgIxIi.",
    ".iIjIdIdIdIjIji.",
    ".imImIxIxImImIi.",
    ".iIjIjIjIjIjIji.",
    ".ixIxImIxIxImIi.",
    ".iIjIjIjIjIjIji.",
    ".imIxIxImIxIxIi.",
    ".iiiiiiiiiiiiii.",
    "................"]
# D2: his face, belly up and dead: cartoon X eyes, tongue out, whiskers drooping, his crown knocked askew
DEAD_KING = [
    "...........G....",
    ".........GgGG...",
    "..kk....GhGg.kk.",
    ".kPPk..dgggdkPPk",
    ".kPpk3333333kpPk",
    "..k3344444443k..",
    ".k33X3X44X3X33k.",
    ".k334X4444X433k.",
    ".k33X3X44X3X33k.",
    "k3444444444444k.",
    "kWW3444PP4443WWk",
    ".k3W344PP443W3k.",
    "..k33344443333k.",
    "...k333PP333k...",
    "....kk3Pp3kk....",
    "......kkkk......"]
# D3: his staff snapped in two over a sewer grate, splinters at the break, its green orb still glowing in its claw
SNAPPED_STAFF = [
    "............hH..",
    "...........HqhH.",
    "..........HhqhH.",
    "...........HhH..",
    "..........tS....",
    ".........tS.....",
    "........BtS.....",
    "....s..B.B......",
    ".itSiiiiiiiiii..",
    ".iStIjIjIjIjIji.",
    ".ixSxIxImIxIxIi.",
    ".iIjIjIjIjIjIji.",
    ".ixIxImIxIxIxIi.",
    ".iIjIjIjIjIjIji.",
    ".iiiiiiiiiiiiii.",
    "................"]

DOWN_THE_DRAIN = [
    ("D1", "Crown down the drain", "his gold crown, its green gem glinting, slipping down between the bars of a sewer "
     "grate", RAT, CROWN_IN_DRAIN),
    ("D2", "Belly up", "his face, dead: cartoon X eyes, tongue out, whiskers drooping, his crown knocked askew", RAT,
     DEAD_KING),
    ("D3", "The broken staff", "his staff snapped in two over a sewer grate, splinters at the break, its green orb still "
     "glowing in its claw", RAT, SNAPPED_STAFF),
]
# ---------------------------------------------------------------- The Last Laugh: the Lord of the Flock (the user,
# December 19, 2026: "his hat with a crow"). His floppy, ragged straw hat with its dark red band and a crow of his flock
# on it (near-black with a purple sheen, poison-green eyes), drawn at 32 x 32 (Minecraft shows it at the same size, with
# twice the detail). The shapes are polygons filled and shaded by `paint` (a dark outline, light from the top left, the
# straw mottled) into 32 rows of 32 letters, so each take is still a design of rows like the others.
# Options only for now: not picked, so no texture is written into the game until a pick is added to PICKS.
HATCROW = {"k": (14, 11, 8),
           "1": (74, 62, 36), "2": (108, 94, 56), "3": (146, 128, 80), "4": (184, 164, 106), "5": (216, 198, 142),  # straw
           "x": (84, 16, 22), "X": (128, 28, 30), "V": (172, 48, 42), "W": (206, 84, 66),                           # red band
           "z": (8, 6, 12), "r": (34, 28, 48), "R": (58, 50, 82), "T": (94, 84, 126), "S": (134, 122, 166),          # crow
           "g": (58, 168, 48), "h": (150, 255, 100),                                                                # eyes
           "a": (66, 66, 74), "A": (116, 116, 126), "B": (160, 160, 170)}                                           # beak, feet
STRAW = ["1", "2", "3", "4", "5"]
CROW = ["z", "r", "R", "T", "S"]
SZ = 32


def _noise(x, y, seed):
    return ((x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)) % 100


class Canvas:
    def __init__(self):
        self.g = [["."] * SZ for _ in range(SZ)]

    def rows(self):
        return ["".join(r) for r in self.g]

    @staticmethod
    def mask(points, kind="poly"):
        im = Image.new("L", (SZ, SZ), 0)
        d = ImageDraw.Draw(im)
        for pts in (points if kind == "multi" else [points]):
            d.polygon([(x, y) for x, y in pts], fill=255)
        px = im.load()
        return {(x, y) for y in range(SZ) for x in range(SZ) if px[x, y]}

    def paint(self, pix, tones, outline="k", mottle=0, seed=0, keep=(), lit_edge=True):
        """Fill `pix` (a set of pixels) with `tones` (5 letters, darkest to lightest): its edge `outline`, the inside next
        to its top or left edge lighter, next to its bottom or right edge darker, a few pixels `mottle` per cent darker or
        lighter. `keep`: pixels left as they are (another shape's outline)."""
        def edge(p):
            x, y = p
            return any((x + dx, y + dy) not in pix for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        edges = {p for p in pix if edge(p)}
        for (x, y) in pix:
            if (x, y) in keep:
                continue
            if (x, y) in edges:
                self.g[y][x] = outline
                continue
            i = 2
            if (x - 1, y) in edges or (x, y - 1) in edges:
                i = 3
            elif (x + 1, y) in edges or (x, y + 1) in edges:
                i = 1
            h = _noise(x, y, seed)
            if h < mottle:
                i -= 1
            elif h >= 100 - mottle // 2:
                i += 1
            self.g[y][x] = tones[max(0, min(len(tones) - 1, i))]
        return edges

    def dots(self, d):
        for (x, y), ch in d.items():
            if 0 <= x < SZ and 0 <= y < SZ:
                self.g[int(y)][int(x)] = ch


def ellipse(cx, cy, rx, ry, n=48, rag=0.0, seed=0, droop=0.0):
    """A polygon round (cx, cy); `rag` roughens its edge, `droop` lets its sides sag."""
    pts = []
    for k in range(n):
        t = 2 * math.pi * k / n
        r = 1.0 + rag * (((_noise(k, 3, seed) % 100) / 100.0) - 0.5) * 2
        pts.append((cx + rx * r * math.cos(t), cy + ry * r * math.sin(t) + droop * abs(math.cos(t)) ** 2))
    return pts


def turn(pts, deg, ox, oy):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(ox + (x - ox) * c - (y - oy) * s, oy + (x - ox) * s + (y - oy) * c) for x, y in pts]


def hat(cv, top=9.0, tilt=0.0, shift=(0.0, 0.0)):
    """His hat: a wide ragged straw brim (a floppy ellipse, thick at its front edge, strands hanging off it), a squarish
    crown a little creased and caved in at its top, a dark red band round its foot. `top`: the crown's top edge; `tilt`:
    degrees the whole hat is turned (clockwise); `shift`: where it sits. Returns a function turning a point of the hat's
    own frame into the canvas (for the crows)."""
    ox, oy = 15.5, 23.0

    def tf1(p):
        a = math.radians(tilt)
        x, y = p[0] - ox, p[1] - oy
        return (ox + x * math.cos(a) - y * math.sin(a) + shift[0], oy + x * math.sin(a) + y * math.cos(a) + shift[1])

    def tf(pts):
        return [tf1(p) for p in pts]
    brim = ellipse(15.5, 23.0, 14.7, 4.3, rag=0.05, seed=4, droop=1.5)
    mb = Canvas.mask(tf(brim))
    mu = Canvas.mask(tf([(x, y + 1.8) for x, y in brim]))
    cv.paint(mu - mb, ["1", "1", "1", "2", "2"], mottle=10, seed=2)
    low = {}
    for (x, y) in mu:                                            # strands hanging off its lower edge
        low[x] = max(low.get(x, -1), y)
    for x in sorted(low):
        h = _noise(x, 7, 5)
        if h < 34 and 1 <= x <= 30:
            n = 1 + h % 3
            for k in range(1, n + 1):
                yy = low[x] + k
                if 0 <= yy < SZ and cv.g[yy][x] == ".":
                    cv.g[yy][x] = "1" if k == n else "2"
    cv.paint(mb, STRAW[:4], mottle=34, seed=1)
    for (x, y) in mb:                                            # the brim's front lip, a shade darker
        if (x, y + 1) not in mb and cv.g[y][x] != "k" and _noise(x, y, 9) < 60:
            cv.g[y][x] = "2"
    cb = 21.0
    arc = lambda x: cb + 2.3 * math.sqrt(max(0.0, 1 - ((x - 15.5) / 7.9) ** 2))
    xl, xr = 8.0, 23.0
    front = [(xl + 0.6, top + 0.5), (xr - 0.6, top + 0.5), (xr, cb)]
    front += [(xr - (xr - xl) * k / 14.0, arc(xr - (xr - xl) * k / 14.0)) for k in range(0, 15)]
    mf = Canvas.mask(tf(front))
    cv.paint(mf, STRAW[:4], mottle=30, seed=6)
    keep = {p for p in mf if any((p[0] + a, p[1] + b) not in mf for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    idx = {c: i for i, c in enumerate(STRAW)}
    for (x, y) in mf:                                            # the crown's right side in shadow
        c = cv.g[y][x]
        if (x, y) not in keep and c in idx:
            p = (x - tf1((0, 0))[0] + 0.0)
            if x >= tf1((xr - 3.2, cb))[0]:
                cv.g[y][x] = STRAW[max(0, idx[c] - 1)]
    for yy in range(int(top) + 3, 20):                           # a crease down the crown's front
        p = tf1((13.4 - (yy - top) * 0.05, yy))
        q = (int(p[0]), int(p[1]))
        if q in mf and cv.g[q[1]][q[0]] != "k":
            cv.g[q[1]][q[0]] = "1"
    xs = [xl + 0.2 + (xr - xl - 0.4) * k / 16.0 for k in range(17)]   # the band, following the foot's curve
    band = [(x, arc(x) - 4.4) for x in xs] + [(x, arc(x) - 1.3) for x in reversed(xs)]
    mband = Canvas.mask(tf(band)) & mf
    cv.paint(mband, ["x", "x", "X", "V", "W"], outline="x", mottle=12, seed=8, keep=keep)
    topface = [(xl + 0.6, top + 1.0), (xl + 2.0, top - 1.6), (xr - 2.0, top - 1.6), (xr - 0.6, top + 1.0)]
    mt = Canvas.mask(tf(topface))
    cv.paint(mt, STRAW[1:], mottle=26, seed=3)
    return tf1


def crow(cv, cx, cy, s=0.72, f=1, pose="perch", rot=0.0, leg=2.6):
    """One of his crows, centred on (cx, cy), `s` times the size it's drawn at (a body about 12 long at 1.0), facing right
    (`f` 1) or left (-1), the whole bird turned `rot` degrees (negative: its head up). Near-black with a purple sheen, a
    dark grey beak, a poison-green eye. `pose`: perch, land (wings raised), peck. `leg`: how far its legs reach down."""
    def R(pts):
        return turn(pts, rot, 0, 0)

    def P(pts):
        return [(cx + f * x * s, cy + y * s) for x, y in R(pts)]

    def pt(x, y):
        a, b = R([(x, y)])[0]
        return (cx + f * a * s, cy + b * s)
    mk = lambda pts: Canvas.mask(P(pts))
    body = ellipse(0, 0, 6.2, 4.7, n=36)
    tail = [(-3.8, -2.0), (-10.8, 0.6), (-11.6, 2.8), (-4.6, 3.2)]
    head_c = (5.2, -3.8)
    head = ellipse(head_c[0], head_c[1], 3.7, 3.5, n=24)
    beak = [(7.9, -5.4), (13.0, -3.2), (8.2, -1.4)]
    wing = [(-6.0, -1.4), (-0.5, -3.6), (4.0, -1.8), (3.4, 1.8), (-3.0, 3.2), (-8.4, 2.6)]
    # its legs: straight down on the canvas from under the body
    for lx in (-1.4, 1.8):
        top_p = pt(lx, 3.4)
        for k in range(int(leg * s * 2.6) + 1):
            xx, yy = int(top_p[0]), int(top_p[1] + 0.5 * s * 2 + k * 0.5 * 2)
            if 0 <= xx < SZ and 0 <= yy < SZ:
                cv.g[yy][xx] = "a"
        xx, yy = int(top_p[0]), int(top_p[1] + 1 + leg)
        for d in ((0, 1) if lx > 0 else (0,)):
            fx = xx + d * (1 if f > 0 else -1)
            if 0 <= fx < SZ and 0 <= yy < SZ:
                cv.g[yy][fx] = "a"
    if pose == "land":
        far = [(1.0, -3.0), (0.0, -9.0), (1.0, -15.0), (3.5, -17.5), (3.8, -14.0), (6.2, -15.5), (6.2, -11.5),
               (8.5, -11.5), (7.2, -7.0), (6.0, -3.5)]
        cv.paint(mk(far), ["z", "r", "r", "R", "R"], mottle=0, seed=1)
    cv.paint(mk(tail), CROW, seed=2)
    cv.paint(mk(body), CROW, seed=3)
    if pose != "land":
        mw = mk(wing) & mk(body)
        cv.paint(mw, CROW, outline="r", seed=4)
        for (x, y) in sorted(mw):
            if (x, y - 1) not in mw and cv.g[y][x] in "rR":
                cv.g[y][x] = "T"
    cv.paint(mk(head), CROW, seed=5)
    cv.paint(mk(beak), ["z", "a", "A", "B", "B"], seed=6)
    if pose == "land":
        near = [(-1.0, -2.0), (-4.0, -6.0), (-8.0, -10.5), (-12.0, -13.0), (-10.5, -10.2), (-14.0, -9.5), (-11.0, -7.2),
                (-13.0, -5.2), (-9.0, -3.6), (-4.0, 0.6)]
        mn = mk(near)
        cv.paint(mn, CROW, seed=7)
        for (x, y) in sorted(mn):
            if (x - 1, y) not in mn or (x, y - 1) not in mn:
                if cv.g[y][x] in "rR":
                    cv.g[y][x] = "T"
    e = pt(head_c[0] + 0.9, head_c[1] - 0.8)
    ex, ey = int(e[0]), int(e[1])
    dxs = 1 if f > 0 else -1
    cv.g[ey][ex] = "h"
    cv.g[ey][ex + dxs] = "g"
    cv.g[ey + 1][ex] = "g"


def feather(cv, x, y, turn_deg=0):
    pts = turn([(0, 0), (1.6, -1.6), (4.4, -2.8), (7.0, -2.4), (4.6, -0.4), (2.0, 1.2)], turn_deg, 0, 0)
    pts = [(x + a, y + b) for a, b in pts]
    m = Canvas.mask(pts)
    cv.paint(m, CROW, seed=11)
    for (px, py) in sorted(m):
        if (px, py - 1) not in m and cv.g[py][px] in "rR":
            cv.g[py][px] = "T"


def _l1():
    cv = Canvas()
    hat(cv, top=10.5, shift=(0, 0))
    crow(cv, 14, 7.4, s=0.74, f=1, rot=-12, leg=0.8)
    return cv.rows()


def _l2():
    cv = Canvas()
    hat(cv, top=10.5, tilt=-12, shift=(-1, 1))
    crow(cv, 24.5, 14.6, s=0.74, f=1, rot=-6, leg=1.2)
    return cv.rows()


def _l3():
    cv = Canvas()
    hat(cv, top=13.5, shift=(0, 1))
    crow(cv, 19.5, 11.0, s=0.66, f=1, pose="land", rot=-8, leg=1.2)
    return cv.rows()


def _l4():
    cv = Canvas()
    hat(cv, top=10.5, shift=(3, 0))
    crow(cv, 8.0, 15.4, s=0.8, f=1, pose="peck", rot=30, leg=2.4)
    feather(cv, 22, 5, -20)
    return cv.rows()


LAST_LAUGH = [
    ("L1", "The crow on the crown", "his ragged straw hat, its red band round the crown, a crow of his flock perched on top",
     HATCROW, _l1()),
    ("L2", "The crow on the brim", "his hat tipped on its side, a crow perched on the edge of its brim looking out",
     HATCROW, _l2()),
    ("L3", "Landing", "a crow with its wings half raised, landing on the crown of his hat", HATCROW, _l3()),
    ("L4", "Pecking the band", "a crow on the brim pecking at the red band of his hat, a stray feather drifting off",
     HATCROW, _l4()),
]
# Fine pixels drawn over an option at 32 x 32 (its 16 x 16 rows doubled first), by its label: {(x, y): letter}
FINE = {"H3": MOUNTED_FINE_X}
DESIGNS = {"wings_clipped": WINGS, "hunter_hunted": HUNTED, "set_in_stone": SET_IN_STONE,
           "down_the_drain": DOWN_THE_DRAIN, "last_laugh": LAST_LAUGH}


# ---------------------------------------------------------------- drawing, the sheets

def check(name, design):
    """16 rows of 16 letters, or 32 of 32; every letter in the palette."""
    label, _name, _note, pal, rows = design
    n = len(rows)
    if n not in (16, 32) or any(len(r) != n for r in rows):
        return [f"{name} {label}: not 16 x 16 or 32 x 32 ({[len(r) for r in rows]})"]
    return [f"{name} {label}: '{ch}' at {x},{y} isn't in its palette"
            for y, row in enumerate(rows) for x, ch in enumerate(row) if ch != "." and ch not in pal]


def draw(design):
    """The icon: 16 x 16, or 32 x 32 for an option drawn in 32 rows or with fine pixels (FINE)."""
    label, _name, _note, pal, rows = design
    size = len(rows)
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                px[x, y] = tuple(pal[ch]) + (255,)
    if label not in FINE or size == 32:
        return im
    im = im.resize((32, 32), Image.NEAREST)
    px = im.load()
    for (x, y), ch in FINE[label].items():
        px[x, y] = tuple(pal[ch]) + (255,)
    return im


def slot(im, scale):
    """The icon in an inventory slot at `scale` (a slot is 18 x 18)."""
    s = Image.new("RGBA", (18, 18), (139, 139, 139, 255))
    d = ImageDraw.Draw(s)
    d.line([(0, 0), (17, 0)], fill=(55, 55, 55, 255))
    d.line([(0, 0), (0, 17)], fill=(55, 55, 55, 255))
    d.line([(0, 17), (17, 17)], fill=(255, 255, 255, 255))
    d.line([(17, 0), (17, 17)], fill=(255, 255, 255, 255))
    s = s.resize((18 * scale, 18 * scale), Image.NEAREST)
    s.alpha_composite(im.resize((16 * scale, 16 * scale), Image.NEAREST), (scale, scale))
    return s


def frames():
    """Minecraft's challenge frame, got and not got yet (26 x 26 each), or None without the game jar."""
    try:
        with zipfile.ZipFile(JAR) as z:
            w = Image.open(io.BytesIO(z.read("assets/minecraft/textures/gui/advancements/widgets.png"))).convert("RGBA")
    except (OSError, KeyError):
        return None
    return w.crop((26, 128, 52, 154)), w.crop((26, 154, 52, 180))


def in_frame(im, frame, scale):
    """The icon as the advancement screen shows it: in its frame (the icon 5 in from its corner) on the Dross tab's
    background (the portal frame's texture, tiled)."""
    back = Image.new("RGBA", (34, 34), (0, 0, 0, 255))
    try:
        tile = Image.open(FRAME_TEXTURE).convert("RGBA").crop((0, 0, 16, 16))
        for ty in range(0, 34, 16):
            for tx in range(0, 34, 16):
                back.alpha_composite(tile, (tx, ty))
    except OSError:
        pass
    if frame is not None:
        back.alpha_composite(frame, (4, 4))
    back = back.resize((34 * scale, 34 * scale), Image.NEAREST)
    back.alpha_composite(im.resize((16 * scale, 16 * scale), Image.NEAREST), (9 * scale, 9 * scale))
    return back


def font(size):
    for f in ("arialbd.ttf", "arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


SHEET_PER_ROW = 8   # options a row on a sheet (more wrap onto the next row)


def sheet(name, designs):
    big, cell = 14, 16 * 14 + 130
    row_h = 16 * big + 418
    rows = -(-len(designs) // SHEET_PER_ROW)
    w, h = min(len(designs), SHEET_PER_ROW) * cell + 40, 52 + rows * row_h
    out = Image.new("RGBA", (w, h), (30, 33, 40, 255))
    d = ImageDraw.Draw(out)
    d.text((20, 14), f"{TITLES[name]}: advancement icon options", font=font(22), fill=(235, 238, 245))
    got, not_got = frames() or (None, None)
    for i, design in enumerate(designs):
        label, title, note, _pal, _rows = design
        im = draw(design)
        x0 = 20 + (i % SHEET_PER_ROW) * cell
        top = (i // SHEET_PER_ROW) * row_h                 # (its row's offset)
        bottom = 52 + top + row_h                         # (its row's bottom)
        back = Image.new("RGBA", (16 * big + 16, 16 * big + 16), (62, 66, 76, 255))
        back.alpha_composite(im.resize((16 * big, 16 * big), Image.NEAREST), (8, 8))
        out.alpha_composite(back, (x0, 52 + top))
        y = 52 + top + 16 * big + 26
        d.text((x0, y), f"{label}  {title}", font=font(17), fill=(240, 240, 240))
        if PICKS.get(name) == label:
            d.text((x0 + 16 * big + 24, 60 + top), "in the game\nnow", font=font(14), fill=(120, 220, 130))
        line, ly = "", y + 24
        for wd in note.split():
            if d.textlength(line + " " + wd, font=font(13)) > cell - 40:
                d.text((x0, ly), line.strip(), font=font(13), fill=(170, 176, 188))
                line, ly = "", ly + 17
            line += " " + wd
        d.text((x0, ly), line.strip(), font=font(13), fill=(170, 176, 188))
        ry = bottom - 34 * 3 - 18 - 18 * 3 - 30
        sx = x0                                   # in its challenge frame, got and not yet, at 1x, 2x and 3x
        for sc in (1, 2, 3):
            out.alpha_composite(in_frame(im, got, sc), (sx, ry))
            sx += 34 * sc + 10
        out.alpha_composite(in_frame(im, not_got, 2), (sx, ry))
        sx = x0                                   # in an inventory slot at 1x, 2x and 3x
        for sc in (1, 2, 3):
            out.alpha_composite(slot(im, sc), (sx, bottom - 18 * 3 - 18))
            sx += 18 * sc + 12
    return out


def main(argv):
    problems = [p for name, designs in DESIGNS.items() for design in designs for p in check(name, design)]
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    for name, label in PICKS.items():
        design = next(d for d in DESIGNS[name] if d[0] == label)
        path = os.path.join(TEXTURES, f"{ICONS[name]}.png")
        draw(design).save(path)
        print("wrote", os.path.relpath(path, ROOT), "from", label)
    for name, designs in DESIGNS.items():
        folder = PREVIEWS[name]
        os.makedirs(os.path.join(folder, "textures"), exist_ok=True)
        sheet(name, designs).save(os.path.join(folder, "options.png"))
        for design in designs:
            draw(design).save(os.path.join(folder, "textures", f"{design[0]}.png"))
        print("wrote", os.path.relpath(os.path.join(folder, "options.png"), ROOT), "and each option's texture")


if __name__ == "__main__":
    main(sys.argv[1:])
