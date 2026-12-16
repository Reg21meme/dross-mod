"""
The Rotting Field: the Lord of the Flock's home (BOSS_PLAN.md, round 2, "His home: the Rotting Field"; CLAUDE.md step 20).

About 57 x 57 blocks of dead, rotting farmland in Blightwood: rows of dead corn (dross:blight_corn) with paths between,
withered patches of coarse and rooted dirt, podzol and Sporeloam, rotting pumpkins and hay bales, a broken fence round
it with gaps, a collapsed shed, a dry well, an overturned cart, Blightcaps and cobwebs, six ordinary scarecrows (a fence
post, a hay bale body, a carved pumpkin head, fence arms: decoys) and, in the middle of a cleared plaza, his post: an
upright of stripped dark oak logs and, a block in front of it, a crossbar of dark oak fences 3 blocks over the
ground, where he hangs
dormant facing the way in (the south).

  python tools/trickster/field.py            template, previews and the Java table
  python tools/trickster/field.py --no-nbt   previews only

Writes:
  src/main/resources/data/dross/structures/trickster_field/rotting_field.nbt   (the way in at the south, the ground at layer G)
  boss-previews/blightwood/trickster/home/                                     (from above, from the way in, 3D, a sheet, index.html)
  src/main/java/com/reg21meme/dross/boss/trickster/home/TricksterFieldDesigns.java   (generated: its size, post and way in)

Built on the shrine kit (tools/shrines: Grid, mc, template, render), like the knights' ruins. The template includes air
over the whole footprint (up to UP over the ground), so the game's tidy-up and the structure itself clear whatever the
world's decoration grew there.

The post is the one his animations are fitted to (trickmobs/post.py, TricksterAnims' POST_* numbers; the constants
below): change it there, then here, re-run, and the game follows through the generated table.

Checks on every build (a field that breaks one isn't written): nothing floating; every plant on soil (corn on farmland or
dirt, cobwebs and decorations anywhere); no water or lava; the post's upright and crossbar whole; his spot (the 5 x 5 of the
post and the 5 x 5 in front of it, up to the top of the template) clear; a walk from the way in to the post.
"""
import math
import os
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SHRINES = os.path.join(ROOT, "tools", "shrines")
if SHRINES not in sys.path:
    sys.path.insert(0, SHRINES)

import mc  # noqa: E402
import template  # noqa: E402
import render  # noqa: E402
from voxel import AIR, Grid, Mix, STEP  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

# ------------------------------------------------------------------ the numbers

W = D = 57                  # across and deep (odd: the post's column is the middle one)
G = 5                       # layers under the ground layer (the well's shaft needs 4)
UP = 9                      # layers over the ground layer that the template holds (air included)
H = G + UP + 1
CX = CZ = 28                # the post's column
# The post he's fitted to (trickmobs/post.py; TricksterAnims' POST_*): the crossbar's fences fill the block from 3 to 4
# over his ground (POST_CROSSBAR_Y 3.5), so they're on layer 4 over the ground layer; in the row of blocks one in front
# of the logs (towards the way in: his middle POST_BEHIND 1.8125 in front of the logs', the fences' POST_BAR_BEHIND
# 0.8125); one fence each side of the middle one (POST_HALF 1); the logs 7 blocks tall (POST_TOP_Y), a fence on top.
POST_CROSSBAR_Y = 4         # the crossbar's layer over the ground layer
POST_TOP_Y = 7              # the upright's top
CROSSBAR_HALF = 1           # the crossbar reaches this far to each side of its middle fence
CROSSBAR_DZ = 1             # the crossbar's row: this many blocks in front of the upright (south, towards the way in)
PLAZA_R = 9.5               # the cleared round round the post
GATE_X = (25, 31)           # the gap in the south fence (the way in)
FENCE_MIN, FENCE_MAX = 1, 55
PATH_X = (27, 29)           # the worn path from the gate to the plaza

SEED = 20261216

NBT_PATH = os.path.join(ROOT, "src", "main", "resources", "data", "dross", "structures", "trickster_field", "rotting_field.nbt")
PREVIEWS = os.path.join(ROOT, "boss-previews", "blightwood", "trickster", "home")
JAVA = os.path.join(ROOT, "src", "main", "java", "com", "reg21meme", "dross", "boss", "trickster", "home", "TricksterFieldDesigns.java")

CORN = "dross:blight_corn"

# the mod's blocks, for the checks and the previews
mc.MOD_BLOCKS.update({
    CORN: {"properties": {"part": ["bottom", "middle", "top"], "fleeting": ["false", "true"]},
           "default": {"part": "bottom", "fleeting": "false"}},
    "dross:sporeloam": {"properties": {}, "default": {}},
    "dross:gloomcap": {"properties": {}, "default": {}},
    "dross:sporepod": {"properties": {"burst": ["false", "true"]}, "default": {"burst": "false"}},
    **{f"dross:{n}": {"properties": {s: ["false", "true"] for s in ("north", "east", "south", "west", "up", "down")},
                      "default": {s: "true" for s in ("north", "east", "south", "west", "up", "down")}}
       for n in ("blightcap_block", "blightcap_stem", "rotting_blightcap")},
})
mc.CROSS_PLANTS.update({"gloomcap", "sporepod"})

# the mod's own models and textures, for the pictures (the villages' kit does the same: tools/huntsman/villagekit)
import json  # noqa: E402

_jar_json = mc._read_json


def _read_json(path):
    if path.startswith("assets/dross/"):
        file = os.path.join(mc.MOD_ASSETS, *path.split("/")[1:])
        if not os.path.exists(file):
            return None
        with open(file, encoding="utf-8") as fh:
            return json.load(fh)
    return _jar_json(path)


mc._read_json = _read_json

# ------------------------------------------------------------------ materials

SOIL = {"dirt", "coarse_dirt", "rooted_dirt", "podzol", "farmland", "grass_block", "mud", "moss_block", "sporeloam"}
CORN_SOIL = {"farmland", "dirt", "coarse_dirt", "rooted_dirt", "podzol"}

GROUND = Mix(("minecraft:coarse_dirt", 4), ("minecraft:dirt", 3), ("minecraft:rooted_dirt", 1), ("dross:sporeloam", 2),
             ("minecraft:podzol", 2), patch=0.55, scale=5.0)
FIELD_GROUND = Mix(("minecraft:farmland[moisture=0]", 6), ("minecraft:dirt", 3), ("minecraft:coarse_dirt", 1), patch=0.4, scale=3.0)
CLEARING = Mix(("minecraft:coarse_dirt", 5), ("minecraft:rooted_dirt", 2), ("dross:sporeloam", 2), ("minecraft:podzol", 1),
               patch=0.5, scale=4.0)
PATH = Mix(("minecraft:dirt_path", 6), ("minecraft:coarse_dirt", 3), ("minecraft:dirt", 1), patch=0.2)
FENCE = Mix(("minecraft:dark_oak_fence", 5), ("minecraft:spruce_fence", 3), ("minecraft:oak_fence", 1), patch=0.3, scale=3.0)
PLANK = Mix(("minecraft:dark_oak_planks", 4), ("minecraft:spruce_planks", 3), ("minecraft:oak_planks", 1), patch=0.35, scale=2.5)
STONE = Mix(("minecraft:cobblestone", 4), ("minecraft:mossy_cobblestone", 3), ("minecraft:stone_bricks", 2),
            ("minecraft:cracked_stone_bricks", 1), patch=0.4)


def hay(axis="y"):
    return f"minecraft:hay_block[axis={axis}]"


def carved(face):
    return f"minecraft:carved_pumpkin[facing={face}]"


def log(axis="y", stripped=False):
    return f"minecraft:{'stripped_' if stripped else ''}dark_oak_log[axis={axis}]"


# ------------------------------------------------------------------ helpers

class Field:
    def __init__(self):
        self.g = Grid(W, H, D, G=G, seed=SEED)
        self.reserved = set()       # (x, z) columns the corn must leave alone
        self.scarecrows = []
        self.notes = []

    # -- columns
    def reserve_box(self, x0, z0, x1, z1):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                self.reserved.add((x, z))

    def reserve_disc(self, cx, cz, r):
        for x in range(W):
            for z in range(D):
                if math.hypot(x - cx, z - cz) <= r:
                    self.reserved.add((x, z))

    def free(self, x, z, y=1):
        """The cell is unset or air at y and the column isn't reserved."""
        return 0 <= x < W and 0 <= z < D and (x, z) not in self.reserved and self.g.empty(x, y, z)

    def top(self, x, z):
        return self.g.top_y(x, z)


def build():
    f = Field()
    g = f.g
    rng = g.rng

    # --- the air over the footprint, the topsoil, the ground
    g.box(0, 1, 0, W - 1, UP, D - 1, AIR)
    g.box(0, -1, 0, W - 1, -1, D - 1, "minecraft:dirt")
    g.box(0, 0, 0, W - 1, 0, D - 1, GROUND)

    # --- what the corn must leave alone: the plaza, the way in, the bays
    f.reserve_disc(CX, CZ, PLAZA_R)
    f.reserve_box(PATH_X[0] - 2, CZ, PATH_X[1] + 2, D - 1)
    shed = (4, 4, 13, 12)
    well = (42, 4, 49, 11)
    pumpkins = (4, 42, 15, 51)
    cart = (40, 40, 50, 49)
    for bay in (shed, well, pumpkins, cart):
        f.reserve_box(*bay)
    for x in range(W):
        for z in (16, 40):
            f.reserved.add((x, z))
    f.reserve_box(0, 0, W - 1, 2)
    f.reserve_box(0, D - 3, W - 1, D - 1)
    f.reserve_box(0, 0, 3, D - 1)
    f.reserve_box(W - 4, 0, W - 1, D - 1)
    # the scarecrows' pockets (three by three, the corn cleared round them)
    spots = [(10, 26), (18, 36), (38, 22), (46, 34), (22, 50), (34, 10)]
    for x, z in spots:
        f.reserve_box(x - 2, z - 2, x + 2, z + 2)
    # the mushrooms' pockets
    caps = [(21, 7), (35, 49), (6, 22), (50, 22), (9, 38), (47, 14)]
    for x, z in caps:
        f.reserve_box(x - 2, z - 2, x + 2, z + 2)

    # --- the corn: rows two wide with a path between, thinned out (dead), each on soil
    corn_cells = 0
    for x in range(4, 53):
        if (x - 4) % 3 > 1:
            continue
        for z in range(3, 54):
            if (x, z) in f.reserved:
                continue
            n = g.noise3_at(4.0, x, 0, z)
            if rng.random() < 0.12 + 0.3 * max(0.0, n - 0.62):
                g.set(x, 0, z, "minecraft:coarse_dirt")      # a gap in the row
                continue
            g.set(x, 0, z, FIELD_GROUND)
            under = mc.base(g.get(x, 0, z))
            g.set(x, 1, z, f"{CORN}[part=bottom,fleeting=false]")
            g.set(x, 2, z, f"{CORN}[part=middle,fleeting=false]")
            g.set(x, 3, z, f"{CORN}[part=top,fleeting=false]")
            corn_cells += 1
            assert under in CORN_SOIL, under
    f.notes.append(f"{corn_cells} corn columns")

    # --- the clearing and the way in
    for x in range(W):
        for z in range(D):
            if math.hypot(x - CX, z - CZ) <= PLAZA_R:
                g.set(x, 0, z, CLEARING)
    for z in range(CZ, D):
        for x in range(PATH_X[0], PATH_X[1] + 1):
            g.set(x, 0, z, PATH)
        for x in (PATH_X[0] - 1, PATH_X[1] + 1):
            if rng.random() < 0.6:
                g.set(x, 0, z, "minecraft:coarse_dirt")

    post(f)
    fence(f)
    shed_(f, *shed)
    well_(f, *well)
    pumpkin_patch(f, *pumpkins)
    cart_(f, *cart)
    for x, z in spots:
        scarecrow(f, x, z)
    for i, (x, z) in enumerate(caps):
        blightcap(f, x, z, big=(i % 2 == 0))
    clutter(f)
    g.finalize()
    return f


# ------------------------------------------------------------------ his post

def post(f):
    g = f.g
    # a low mound of hay and a worn ring at its foot
    for dx, dz in ((-1, 0), (1, 0), (0, -1)):
        g.set(CX + dx, 1, CZ + dz, hay("x" if dx else "z"))
    g.set(CX - 1, 1, CZ - 1, "minecraft:pumpkin")
    g.set(CX + 1, 1, CZ - 1, carved("south"))
    # the upright and its crossbar
    for y in range(1, POST_TOP_Y + 1):
        g.set(CX, y, CZ, log("y", stripped=True), force=True)
    g.set(CX, POST_TOP_Y + 1, CZ, "minecraft:dark_oak_fence")
    # the crossbar: three fences in the row in front of the upright, the middle one joined back to it (nothing at or
    # under its ends: his sleeves lie over them and his hands hang past them)
    for dx in range(-CROSSBAR_HALF, CROSSBAR_HALF + 1):
        g.set(CX + dx, POST_CROSSBAR_Y, CZ + CROSSBAR_DZ, "minecraft:dark_oak_fence", force=True)


# ------------------------------------------------------------------ the fence round it

def fence(f):
    g = f.g
    rng = g.rng
    gaps = {("s", x) for x in range(GATE_X[0], GATE_X[1] + 1)}
    gaps |= {("w", z) for z in (30, 31, 32)} | {("e", z) for z in (12, 13)} | {("n", x) for x in (14, 15, 16)}
    posts = []
    for i in range(FENCE_MIN, FENCE_MAX + 1):
        posts += [("s", i, i, FENCE_MAX), ("n", i, i, FENCE_MIN), ("w", i, FENCE_MIN, i), ("e", i, FENCE_MAX, i)]
    for side, i, x, z in posts:
        if (side, i) in gaps:
            continue
        if rng.random() < 0.20 + 0.25 * max(0.0, g.noise3_at(3.0, x, 1, z) - 0.6):
            continue                    # broken
        g.set(x, 1, z, FENCE)
        if rng.random() < 0.07:
            g.set(x, 2, z, "minecraft:cobweb")
    # the two taller posts at the gate, a beam broken between them
    for x in (GATE_X[0] - 1, GATE_X[1] + 1):
        for y in range(1, 5):
            g.set(x, y, FENCE_MAX, "minecraft:dark_oak_fence", force=True)
    for x in (GATE_X[0] - 1, GATE_X[0], GATE_X[1], GATE_X[1] + 1):
        g.set(x, 4, FENCE_MAX, "minecraft:dark_oak_fence", force=True)
    g.set(GATE_X[0] + 1, 4, FENCE_MAX, "minecraft:cobweb")
    g.set(GATE_X[1] - 1, 4, FENCE_MAX, "minecraft:cobweb")
    # a crow's skull on one gate post
    g.set(GATE_X[1] + 1, 5, FENCE_MAX, "minecraft:skeleton_skull[rotation=8]")


# ------------------------------------------------------------------ the collapsed shed

def shed_(f, x0, z0, x1, z1):
    g = f.g
    rng = g.rng
    sx0, sx1, sz0, sz1 = x0 + 1, x1 - 1, z0 + 1, z1 - 1
    for x in range(sx0, sx1 + 1):
        for z in range(sz0, sz1 + 1):
            g.set(x, 0, z, PLANK)
    # standing wall pieces: the back (north) wall mostly, the west corner, a few stumps
    def wall(x, z, h):
        for y in range(1, h + 1):
            g.set(x, y, z, PLANK if y != 1 else "minecraft:dark_oak_planks")
    for x in range(sx0, sx1 + 1):
        wall(x, sz0, rng.choice((1, 2, 3, 3, 3)))
    for z in range(sz0 + 1, sz1 + 1):
        wall(sx0, z, rng.choice((1, 2, 2, 3)))
        if rng.random() < 0.55:
            wall(sx1, z, rng.choice((1, 1, 2)))
    for x in range(sx0 + 1, sx1, 2):
        if rng.random() < 0.5:
            wall(x, sz1, 1)
    # corner posts
    for (x, z, h) in ((sx0, sz0, 4), (sx1, sz0, 3), (sx0, sz1, 2)):
        for y in range(1, h + 1):
            g.set(x, y, z, log("y"), force=True)
    # the roof's one surviving beam sagging from the back wall down into the room (every block touches the next)
    g.line((sx0, 4, sz0), (sx1, 4, sz0), log("x"), 0.0)
    g.line((sx0 + 1, 4, sz0 + 1), (sx0 + 1, 2, sz0 + 4), log("z"), 0.0)
    # the fallen roof: slabs and planks lying in the room and over the wall's fallen side
    for _ in range(22):
        x = rng.randint(sx0 + 1, sx1)
        z = rng.randint(sz0 + 1, sz1)
        if g.empty(x, 1, z) and g.solid(x, 0, z):
            g.set(x, 1, z, rng.choice(("minecraft:spruce_slab[type=bottom]", "minecraft:dark_oak_slab[type=bottom]",
                                       "minecraft:dark_oak_planks", "minecraft:oak_slab[type=bottom]")))
            if rng.random() < 0.25 and g.empty(x, 2, z):
                g.set(x, 2, z, "minecraft:spruce_slab[type=bottom]")
    # what was in it
    g.set(sx1, 1, sz1, "minecraft:barrel[facing=up,open=false]")
    g.set(sx1 - 1, 1, sz1, hay("x"))
    g.set(sx1 - 2, 1, sz1, hay("x"))
    g.set(sx0 + 1, 1, sz1 - 1, "minecraft:barrel[facing=north,open=false]")
    for x, z in ((sx0 + 1, sz0 + 1), (sx1, sz0 + 1), (sx1 - 1, sz1 - 1), (sx0 + 2, sz0 + 2)):
        if g.empty(x, 1, z):
            g.set(x, 1, z, "minecraft:cobweb")
    for x in (sx0 + 2, sx1 - 2):
        g.set(x, 5, sz0, "minecraft:cobweb")
    # a doorway's frame at the south side (the way into the bay faces the field's heart)
    g.set(sx0 + 3, 1, sz1, "minecraft:dark_oak_fence")
    g.set(sx0 + 3, 2, sz1, "minecraft:dark_oak_fence")


# ------------------------------------------------------------------ the dry well

def well_(f, x0, z0, x1, z1):
    g = f.g
    rng = g.rng
    ox, oz = x0 + 2, z0 + 2           # the ring's north-west corner: 4 x 4, the shaft 2 x 2 in its middle
    for x in range(ox, ox + 4):
        for z in range(oz, oz + 4):
            shaft = ox + 1 <= x <= ox + 2 and oz + 1 <= z <= oz + 2
            for y in range(-4, 1):
                g.set(x, y, z, "minecraft:air" if shaft and y >= -4 else STONE)
            if shaft:
                g.set(x, -5, z, "minecraft:cobblestone")
            else:
                g.set(x, 1, z, STONE if rng.random() < 0.9 else "minecraft:mossy_cobblestone")
    # a lower piece of the rim has fallen in
    g.set(ox + 3, 1, oz + 3, "minecraft:air")
    # the windlass: two posts, a crossbar broken off after the first half, the chain hanging from it
    px0, px1 = ox, ox + 3
    for y in range(2, 5):
        g.set(px0, y, oz, "minecraft:dark_oak_fence")
        g.set(px1, y, oz, "minecraft:dark_oak_fence")
    g.set(px0, 5, oz, "minecraft:dark_oak_fence")
    g.set(px0 + 1, 5, oz, "minecraft:dark_oak_fence")
    g.set(px0 + 1, 4, oz, "minecraft:chain[axis=y]")
    g.set(px0 + 1, 3, oz, "minecraft:chain[axis=y]")
    g.set(px0 + 1, 2, oz, "minecraft:chain[axis=y]")
    g.set(px1, 5, oz, "minecraft:cobweb")
    # bones and a moulding bucket at the bottom
    g.set(ox + 1, -4, oz + 1, "minecraft:bone_block[axis=y]")
    g.set(ox + 2, -4, oz + 2, "minecraft:skeleton_skull[rotation=3]")
    # rubble round the ring
    for _ in range(7):
        x = rng.randint(x0, x1)
        z = rng.randint(z0, z1)
        if (ox - 1 <= x <= ox + 4 and oz - 1 <= z <= oz + 4) or not g.empty(x, 1, z):
            continue
        g.set(x, 1, z, rng.choice(("minecraft:cobblestone", "minecraft:mossy_cobblestone", "minecraft:cobweb")))


# ------------------------------------------------------------------ the rotting pumpkins

def pumpkin_patch(f, x0, z0, x1, z1):
    g = f.g
    rng = g.rng
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            g.set(x, 0, z, Mix(("dross:sporeloam", 4), ("minecraft:podzol", 3), ("minecraft:coarse_dirt", 2), patch=0.5, scale=3.0))
    for _ in range(50):
        x = rng.randint(x0, x1)
        z = rng.randint(z0, z1)
        if not g.empty(x, 1, z):
            continue
        r = rng.random()
        if r < 0.38:
            g.set(x, 1, z, "minecraft:pumpkin")
        elif r < 0.66:
            g.set(x, 1, z, carved(rng.choice(("north", "south", "east", "west"))))
        elif r < 0.78:
            g.set(x, 1, z, hay(rng.choice("xz")))
        elif r < 0.9:
            g.set(x, 1, z, "minecraft:brown_mushroom")
        elif mc.base(g.get(x, 0, z)) != "sporeloam":
            g.set(x, 1, z, "minecraft:dead_bush")
        else:
            g.set(x, 1, z, "minecraft:brown_mushroom")
        if rng.random() < 0.16 and g.empty(x, 2, z) and mc.base(g.get(x, 1, z)) in ("pumpkin", "carved_pumpkin", "hay_block"):
            g.set(x, 2, z, "minecraft:pumpkin" if rng.random() < 0.5 else "minecraft:cobweb")
    # a heap of hay bales in the corner
    for dx, dz, h in ((0, 0, 3), (1, 0, 2), (0, 1, 2), (2, 0, 1), (1, 1, 1)):
        for y in range(1, h + 1):
            g.set(x0 + 1 + dx, y, z1 - 1 - dz, hay("y"), force=True)
    # a rotting crate
    g.set(x1 - 1, 1, z0 + 1, "minecraft:barrel[facing=up,open=false]")


# ------------------------------------------------------------------ the overturned cart

def cart_(f, x0, z0, x1, z1):
    g = f.g
    rng = g.rng
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            g.set(x, 0, z, Mix(("minecraft:coarse_dirt", 4), ("minecraft:dirt_path", 2), ("minecraft:dirt", 2), patch=0.5, scale=3.0))
    bx, bz = x0 + 3, z0 + 3      # the hull: 6 long (x), 3 wide (z), lying on its side, its bottom turned up
    for x in range(bx, bx + 6):
        for z in range(bz, bz + 3):
            g.set(x, 3, z, "minecraft:spruce_planks")          # the cart's floor, now its roof
    for x in range(bx, bx + 6):
        if rng.random() < 0.85:
            for y in (1, 2):
                g.set(x, y, bz, "minecraft:spruce_planks")       # its side walls, now standing
        if rng.random() < 0.85:
            for y in (1, 2):
                g.set(x, y, bz + 2, "minecraft:spruce_planks" if rng.random() < 0.8 else "minecraft:spruce_slab[type=bottom]")
    # the shaft sticking out in front (west), propped on the ground, its end broken
    for i, x in enumerate(range(bx - 3, bx)):
        g.set(x, 2 if i else 1, bz + 1, "minecraft:dark_oak_fence")
    g.set(bx - 1, 3, bz + 1, "minecraft:dark_oak_fence")
    # one wheel still standing against the hull's east end: a ring of fences and a hub (in the y-z plane)
    wx = bx + 6
    for dz in (0, 2):
        g.set(wx, 1, bz + dz, "minecraft:dark_oak_fence")
        g.set(wx, 2, bz + dz, "minecraft:dark_oak_fence")
    g.set(wx, 3, bz + 1, "minecraft:dark_oak_fence")
    g.set(wx, 3, bz + 2, "minecraft:dark_oak_fence")
    g.set(wx, 2, bz + 1, "minecraft:dark_oak_trapdoor[facing=east,half=bottom,open=true]")
    # the other wheel lies flat, 3 x 3 ring, broken, at the front-right
    wxl, wzl = bx + 1, bz + 5
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            if (dx or dz) and rng.random() < 0.8:
                g.set(wxl + dx, 1, wzl + dz, "minecraft:dark_oak_fence")
    g.set(wxl, 1, wzl, "minecraft:dark_oak_planks")
    # what it carried
    for _ in range(14):
        x = rng.randint(x0 + 1, x1 - 1)
        z = rng.randint(z0 + 1, z1 - 1)
        if not g.empty(x, 1, z) or (bx - 1 <= x <= wx + 1 and bz - 1 <= z <= bz + 3):
            continue
        g.set(x, 1, z, rng.choice(("minecraft:pumpkin", hay("y"), hay("x"), "minecraft:pumpkin", "minecraft:dead_bush")))


# ------------------------------------------------------------------ an ordinary scarecrow (a decoy)

def scarecrow(f, x, z):
    g = f.g
    rng = g.rng
    for dx in range(-1, 2):
        for dz in range(-1, 2):
            g.set(x + dx, 0, z + dz, "minecraft:coarse_dirt")
    g.set(x, 0, z, "minecraft:coarse_dirt")
    for y in (1, 2):
        g.set(x, y, z, "minecraft:dark_oak_fence")
    g.set(x, 3, z, hay("y"))
    g.set(x, 4, z, carved(rng.choice(("south", "south", "east", "west"))))
    if rng.random() < 0.8:
        g.set(x - 1, 3, z, "minecraft:oak_fence")
    if rng.random() < 0.8:
        g.set(x + 1, 3, z, "minecraft:oak_fence")
    if rng.random() < 0.5:
        g.set(x, 5, z, "minecraft:dark_oak_trapdoor[facing=south,half=bottom,open=false]")
    f.scarecrows.append((x, z))


# ------------------------------------------------------------------ a small Blightcap

def blightcap(f, x, z, big=False):
    g = f.g
    for dx in range(-1, 2):
        for dz in range(-1, 2):
            g.set(x + dx, 0, z + dz, "dross:sporeloam")
    h = 4 if big else 3
    for y in range(1, h + 1):
        g.set(x, y, z, "dross:blightcap_stem")
    cy = h + 1
    for dx in range(-2 if big else -1, (2 if big else 1) + 1):
        for dz in range(-2 if big else -1, (2 if big else 1) + 1):
            if abs(dx) == 2 and abs(dz) == 2:
                continue
            g.set(x + dx, cy, z + dz, "dross:blightcap_block")
    if big:
        g.set(x, cy + 1, z, "dross:blightcap_block")
    for dx, dz in ((1, 1), (-1, -1)):
        g.set(x + dx * 2 if big else x + dx, 1, z + dz * 2 if big else z + dz, "dross:gloomcap")


# ------------------------------------------------------------------ the rest

def clutter(f):
    """Loose hay bales, a few rotting pumpkins, cobwebs and dead bushes on open ground (never in the corn)."""
    g = f.g
    rng = g.rng
    spots = [(x, z) for x in range(2, W - 2) for z in range(2, D - 2)]
    rng.shuffle(spots)
    placed = {"hay": 0, "pumpkin": 0, "bush": 0, "web": 0}
    for x, z in spots:
        if not (g.empty(x, 1, z) and g.solid(x, 0, z)):
            continue
        d = math.hypot(x - CX, z - CZ)
        if abs(x - CX) <= 2 and abs(z - CZ) <= 5 or PATH_X[0] <= x <= PATH_X[1] and z >= CZ:
            continue              # his spot and the path stay clear
        if mc.base(g.get(x, 0, z)) not in ("coarse_dirt", "rooted_dirt", "podzol", "sporeloam", "dirt"):
            continue
        near_corn = any(g.get(x + dx, 1, z + dz) and "blight_corn" in g.get(x + dx, 1, z + dz)
                        for dx in (-1, 0, 1) for dz in (-1, 0, 1))
        if near_corn and rng.random() < 0.8:
            continue
        r = rng.random()
        if d < PLAZA_R and r < 0.05 and placed["hay"] < 9:
            g.set(x, 1, z, hay(rng.choice("xyz")))
            placed["hay"] += 1
        elif d < PLAZA_R + 4 and r < 0.075 and placed["pumpkin"] < 10:
            g.set(x, 1, z, rng.choice(("minecraft:pumpkin", carved(rng.choice(("north", "south", "east", "west"))))))
            placed["pumpkin"] += 1
        elif r < 0.10 and placed["bush"] < 24 and mc.base(g.get(x, 0, z)) in ("coarse_dirt", "rooted_dirt", "podzol", "dirt"):
            g.set(x, 1, z, "minecraft:dead_bush")
            placed["bush"] += 1
        elif r < 0.12 and placed["web"] < 12:
            g.set(x, 1, z, "minecraft:cobweb")
            placed["web"] += 1


# ------------------------------------------------------------------ the checks

def walkable(g, x, y, z):
    """Floor and two cells of air over it (the corn is a plant: counted as in the way, to be careful)."""
    if not (0 <= x < W and 0 <= z < D):
        return False
    if not g.solid(x, y - 1, z):
        return False
    for dy in (0, 1):
        s = g.get(x, y + dy, z)
        if s is not None and not mc.is_air(s) and mc.kind(s) not in ("cross", "carpet"):
            return False
        if s is not None and "blight_corn" in s:
            return False
    return True


def checks(f):
    g = f.g
    problems, warnings = template.check(g)
    problems = [p for p in problems if "complete empty frame" not in p]
    bad = []
    for x, yi, z, s in g.blocks():
        y = yi - G
        b = mc.base(s)
        if b in ("water", "lava", "bubble_column"):
            bad.append(f"{b} at {x},{y},{z}")
        if b == "blight_corn":
            below = g.get(x, y - 1, z)
            below_b = mc.base(below) if below else "air"
            part = mc.props_of(s).get("part")
            if part == "bottom" and below_b not in CORN_SOIL:
                bad.append(f"corn on {below_b} at {x},{y},{z}")
            if part != "bottom" and (below is None or mc.base(below) != "blight_corn"):
                bad.append(f"corn {part} with no corn under it at {x},{y},{z}")
        if b in ("gloomcap", "brown_mushroom", "dead_bush"):
            below = g.get(x, y - 1, z)
            below_b = mc.base(below) if below else "air"
            if below_b not in SOIL | {"pumpkin", "podzol"} and b != "dead_bush":
                bad.append(f"{b} on {below_b} at {x},{y},{z}")
            if b == "dead_bush" and below_b not in SOIL:
                bad.append(f"dead bush on {below_b} at {x},{y},{z}")
    if bad:
        problems.append(f"{len(bad)} bad blocks, e.g. {bad[:6]}")
    before = g.a.copy()
    dropped = g.drop_floating()
    if dropped:
        import numpy as np
        gone = [(int(x), int(yi) - G, int(z), g.pal[before[x, yi, z]]) for x, yi, z in zip(*np.nonzero((before != 0) & (g.a == 0)))]
        problems.append(f"{dropped} floating blocks (dropped), e.g. {gone[:5]}")
    # the post
    for y in range(1, POST_TOP_Y + 1):
        s = g.get(CX, y, CZ)
        if s is None or mc.base(s) != "stripped_dark_oak_log":
            problems.append(f"the post's upright is missing at y {y}")
    bar = {(CX + dx, POST_CROSSBAR_Y, CZ + CROSSBAR_DZ) for dx in range(-CROSSBAR_HALF, CROSSBAR_HALF + 1)}
    for x, y, z in sorted(bar):
        if g.get(x, y, z) is None or mc.base(g.get(x, y, z)) != "dark_oak_fence":
            problems.append(f"the crossbar is missing at dx {x - CX}")
    # his spot: the 5 x 5 in front of the post (but the crossbar) and the hang under the crossbar must be clear
    blocked = []
    for dx in range(-2, 3):
        for dz in range(1, 5):
            for y in range(1, UP + 1):
                s = g.get(CX + dx, y, CZ + dz)
                if (CX + dx, y, CZ + dz) not in bar and s is not None and not mc.is_air(s):
                    blocked.append((CX + dx, y, CZ + dz, mc.base(s)))
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            for y in range(POST_CROSSBAR_Y + 2, UP + 1):
                s = g.get(CX + dx, y, CZ + dz)
                if (dx or dz) and s is not None and not mc.is_air(s):
                    blocked.append((CX + dx, y, CZ + dz, mc.base(s)))
    if blocked:
        problems.append(f"his spot isn't clear: {blocked[:5]}")
    # a walk from the way in to the post's front
    start = (GATE_X[0] + 3, 1, D - 1)
    goal = (CX, 1, CZ + 2)
    seen = {start}
    stack = [start]
    ok = False
    while stack:
        x, y, z = stack.pop()
        if (x, z) == (goal[0], goal[2]):
            ok = True
            break
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, nz = x + dx, z + dz
            for ny in (y, y + 1, y - 1):
                if (nx, ny, nz) not in seen and walkable(g, nx, ny, nz):
                    seen.add((nx, ny, nz))
                    stack.append((nx, ny, nz))
    if not ok:
        problems.append("no walk from the way in to the post's front")
    return problems, warnings


# ------------------------------------------------------------------ previews and the Java table

def previews(f):
    g = f.g
    os.makedirs(PREVIEWS, exist_ok=True)
    pg = __import__("copy").deepcopy(g)
    # the corn's block has no texture of its own in the kit: a dead bush stands in for it in the pictures
    for x, yi, z, s in list(pg.blocks()):
        if mc.base(s) == "blight_corn":
            pg.a[x, yi, z] = pg.id("minecraft:dead_bush")
    top = render.render_top(pg, px=14)
    front = render.render_elevation(pg, "front", px=12)
    iso = render.render_iso(pg)
    paths = []
    for name, im in (("rotting_field_top", top), ("rotting_field_front", front), ("rotting_field_3d", iso)):
        p = os.path.join(PREVIEWS, f"{name}.png")
        im.convert("RGB").save(p)
        paths.append(p)
    title = "The Rotting Field: the Lord of the Flock's home"
    sub = f"{W} x {D} blocks, {UP} over the ground; the way in at the bottom (south); his post in the middle"
    ims = [top.convert("RGBA"), front.convert("RGBA"), iso]
    scale = 0.55
    ims = [im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS) for im in ims]
    sheet = Image.new("RGBA", (sum(i.width for i in ims) + 40, max(i.height for i in ims) + 80), (24, 26, 32, 255))
    d = ImageDraw.Draw(sheet)
    d.text((14, 8), title, font=render.font(24, bold=True), fill=(226, 196, 120, 255))
    d.text((14, 40), sub, font=render.font(14), fill=(200, 204, 214, 255))
    x = 10
    for im in ims:
        sheet.alpha_composite(im, (x, 70))
        x += im.width + 10
    sheet.save(os.path.join(PREVIEWS, "rotting_field.png"))
    with open(os.path.join(PREVIEWS, "index.html"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("<!doctype html><meta charset=utf-8><title>The Rotting Field</title><body style='background:#15171c;"
                 "color:#ddd;font-family:sans-serif'><h1>The Rotting Field</h1>"
                 "<p>The Lord of the Flock's home (CLAUDE.md step 20). In the game: <code>/dross showcase trickster_field</code>."
                 " In the pictures a dead bush stands in for the dead corn (the kit has no texture for the mod's corn).</p>"
                 "<img src='rotting_field.png' style='max-width:100%'>"
                 "<h2>From above</h2><img src='rotting_field_top.png' style='max-width:100%'>"
                 "<h2>From the way in</h2><img src='rotting_field_front.png' style='max-width:100%'>"
                 "<h2>3D</h2><img src='rotting_field_3d.png' style='max-width:100%'>")
    return paths


def java():
    return f'''package com.reg21meme.dross.boss.trickster.home;

import com.reg21meme.dross.Dross;
import net.minecraft.resources.ResourceLocation;

/**
 * Generated by {{@code tools/trickster/field.py}} (do not edit by hand): the Rotting Field's template
 * ({{@code data/dross/structures/trickster_field/rotting_field.nbt}}: the way in at the south, the ground at layer
 * {{@code GROUND}}), where his post stands in it and where the way in is (the template's own coordinates, x across, z from the
 * back; y over the ground layer).
 */
public final class TricksterFieldDesigns
{{
    /** The template's size: across, layers, deep. */
    public static final int WIDTH = {W};
    public static final int LAYERS = {H};
    public static final int DEPTH = {D};
    /** The layers under the ground layer. */
    public static final int GROUND = {G};
    /** The post's upright column (template x and z) and the heights of its crossbar and top over the ground layer. */
    public static final int POST_X = {CX};
    public static final int POST_Z = {CZ};
    public static final int POST_CROSSBAR_Y = {POST_CROSSBAR_Y};
    /** The crossbar's row: this many blocks in front of the upright (towards the way in); its fences each side of its middle. */
    public static final int CROSSBAR_DZ = {CROSSBAR_DZ};
    public static final int CROSSBAR_HALF = {CROSSBAR_HALF};
    public static final int POST_TOP_Y = {POST_TOP_Y};
    /** The gap in the south fence (template x, both ends included) and the middle of the worn path from it. */
    public static final int GATE_FROM_X = {GATE_X[0]};
    public static final int GATE_TO_X = {GATE_X[1]};

    public static ResourceLocation template()
    {{
        return new ResourceLocation(Dross.MODID, "trickster_field/rotting_field");
    }}

    private TricksterFieldDesigns() {{}}
}}
'''


def main(argv):
    f = build()
    problems, warnings = checks(f)
    n = sum(1 for _ in f.g.blocks())
    print(f"The Rotting Field: {n} blocks ({'; '.join(f.notes)}), {len(f.scarecrows)} scarecrows")
    if warnings:
        print(f"  {len(warnings)} warnings, e.g. {warnings[:3]}")
    if problems:
        print("PROBLEMS: " + "; ".join(problems))
        print("NOT WRITTEN.")
        previews(f)
        return 1
    if "--no-nbt" not in argv:
        os.makedirs(os.path.dirname(NBT_PATH), exist_ok=True)
        template.write(f.g, NBT_PATH)
        os.makedirs(os.path.dirname(JAVA), exist_ok=True)
        with open(JAVA, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(java())
        print(f"Wrote {os.path.relpath(NBT_PATH, ROOT)} and the Java table")
    previews(f)
    print("Done.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
