"""
The Lord of the Flock's trophy candidates (the user, December 19, 2026: "make like 15 or so candidates ... they don't
have to be from the boss fight either, make unique ones that are cool, like maybe him being surrounded in a tornado of
crows"): like the Huntsman's (tools/rimefall/hunt_trophies.py) and the Emberdactyl's, a 1x1x1 decorative block holding a
miniature of him, his real model, textures and animations (and his crows', his scythe's and a gourd's) scaled down to
fit the block. PREVIEWS ONLY for now, for the user to pick from; the game's trophies come after.

A candidate is a list of layers (a model, its textures, a pose of its animations), put together in `SCENES` below:
him at a moment of one of his animations (`pose`), plus any number of extra crows (flying, perched), his scythe, gourd
bombs and simple props (dead corn, his post, hay, a pile of gourds) built here out of plain boxes. Each is drawn inside
the outline of its block, the figure turned on the block and scaled so it fills at most FIT_SIDE x FIT_HEIGHT of it.

  python tools/trickster/trophies.py --candidates [--only 3,5]

Writes boss-previews/blightwood/trickster/trophies/candidates/: trophy_<nn>_<key>.png (two views each), candidates.png
(all of them, numbered and named) and index.html.
"""
import importlib.util
import math
import os
import random
import sys
import zlib

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "golems"))
sys.path.insert(0, os.path.join(ROOT, "tools", "rimefall"))

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

from kit import geo, render  # noqa: E402
from rimekit import uvpack, view as V  # noqa: E402

ASSETS = os.path.join(ROOT, "src", "main", "resources", "assets", "dross")
TRICK = os.path.join(ASSETS, "geo", "entity", "trickmob")
TEXDIR = os.path.join(ASSETS, "textures", "entity", "trickmob")
ANIMDIR = os.path.join(ASSETS, "animations", "entity", "trickmob")
OUT = os.path.join(ROOT, "boss-previews", "blightwood", "trickster", "trophies", "candidates")

FIT_SIDE = 0.92           # the figure's width and depth fill at most this much of the block (as the other trophies)...
FIT_HEIGHT = 0.96         # ...and its height this much
TURNS = (0.0, 15.0, 30.0, 45.0, -15.0, -30.0, -45.0)
BLOCK_PIXELS = 330        # the block's side in the pictures
VIEWS = ((32.0, 14.0), (-38.0, 10.0))   # (camera yaw from the figure's front, elevation)
EDGE = (120, 150, 176)    # the block's outline (behind the figure), and its floor
FLOOR = (44, 52, 64)
FRONT_EDGE_ALPHA = 0.28


def _load_fire_trophies():
    spec = importlib.util.spec_from_file_location("fire_trophies", os.path.join(ROOT, "tools", "fire", "trophies.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # (its loaders read a GeckoLib model and animations the kit wrote)
    return mod


FT = _load_fire_trophies()


def _png(name):
    path = os.path.join(TEXDIR, name)
    return np.asarray(Image.open(path).convert("RGBA")).copy() if os.path.exists(path) else None


def textures(stem, look="green", glow=None):
    """A model's textures as the viewer wants them: base, glow, ice (see-through), iceglow. `look`: green (as designed),
    dead (his glow out, in the corn's hay beige) or red (stage 3)."""
    base = _png(f"{stem}.png")
    zero = np.zeros_like(base)

    def pick(*names):
        for n in names:
            im = _png(n)
            if im is not None:
                return im
        return zero

    if look == "dead":
        return dict(base=base, glow=pick(f"{stem}_dead.png"), ice=pick(f"{stem}_clear_dead.png", f"{stem}_clear.png"),
                    iceglow=zero)
    if look == "red":
        return dict(base=base, glow=pick(f"{stem}_glow_red.png", f"{stem}_blight_glow_red.png", f"{stem}_glow.png"),
                    ice=pick(f"{stem}_clear_red.png", f"{stem}_clear.png"), iceglow=pick(f"{stem}_clearglow.png"))
    return dict(base=base, glow=pick(f"{stem}_glow.png"), ice=pick(f"{stem}_clear.png"),
                iceglow=pick(f"{stem}_clearglow.png"))


# ---------------------------------------------------------------- the game's models

class Kit:
    """The models of his files, loaded once."""

    def __init__(self):
        g = lambda n: FT.load_geo(os.path.join(TRICK, f"{n}.geo.json"), n)
        self.trickster = g("trickster")
        self.crow = g("plague_crow")
        self.gourd = g("rot_gourd")
        self.scythe = g("trickster_scythe")
        self.anims = FT.load_anims(os.path.join(ANIMDIR, "trickster.animation.json"), "animation.trickster.")
        self.crow_anims = FT.load_anims(os.path.join(ANIMDIR, "plague_crow.animation.json"), "animation.plague_crow.")
        self.tex = {
            ("trickster", "green"): textures("trickster"),
            ("trickster", "dead"): textures("trickster", "dead"),
            ("trickster", "red"): textures("trickster", "red"),
            ("crow", "green"): textures("plague_crow_blight"),
            ("crow", "red"): textures("plague_crow_blight", "red"),
            ("gourd", "green"): textures("rot_gourd"),
            ("gourd", "red"): textures("rot_gourd", "red"),
            ("scythe", "green"): textures("trickster_scythe"),
            ("scythe", "red"): textures("trickster_scythe", "red"),
        }

    def pose(self, name, second):
        a = self.anims[name]
        return dict(a.sample(float(a.length) if second == "end" else float(second)))

    def crow_pose(self, name, second):
        a = self.crow_anims[name]
        return dict(a.sample(float(second % a.length)))


# ---------------------------------------------------------------- props made of plain boxes

class Props:
    """Plain coloured boxes as a model: one palette texture, every face of every box one texel of it (so a box is a flat
    colour, shaded by the viewer). Boxes in the model files' own units (Bedrock: 16 to a block, +x to the model's left,
    y up, +z behind it, so its front, which the camera sees at yaw 0, is -z); `put` takes (x0, y0, z0, x1, y1, z1)."""

    def __init__(self, name):
        self.model = geo.Model(name)
        self.colours = []
        self.boxes = []

    def put(self, x0, y0, z0, x1, y1, z1, colour, jitter=0):
        # (the kit's boxes are whole units, at least 1 each way)
        lo = [int(round(v)) for v in (x0, y0, z0)]
        hi = [max(int(round(b)), a + 1) for a, b in zip(lo, (x1, y1, z1))]
        self.boxes.append((tuple(lo), tuple(hi), colour, jitter))
        return self

    def finish(self):
        rng = np.random.RandomState(7)
        palette = []
        for _o, _s, colour, jitter in self.boxes:
            shades = []
            for k in range(3 if jitter else 1):
                f = 1.0 + (rng.rand() - 0.5) * 2 * jitter / 100.0
                shades.append(tuple(int(max(0, min(255, c * f))) for c in colour))
            palette.append(shades)
        n = sum(len(s) for s in palette)
        self.model.tex_w = max(8, n * 2)
        self.model.tex_h = 8
        image = np.zeros((8, self.model.tex_w, 4), dtype=np.uint8)
        bone = self.model.bone("props", (0.0, 0.0, 0.0))
        col = 0
        for (lo, hi, _c, _j), shades in zip(self.boxes, palette):
            cube = bone.add_abs((lo[0], lo[1], lo[2]), (hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]), "game")
            cube.__class__ = uvpack.FaceCube
            cube.face_uv = {}
            for face in geo.FACES:
                h = zlib.crc32(face.encode()) % len(shades)
                image[:, (col + h) * 2:(col + h) * 2 + 2] = (*shades[h], 255)
                cube.face_uv[face] = (float((col + h) * 2), 0.0, 1.0, 1.0)
            col += len(shades)
        tex = dict(base=image, glow=np.zeros_like(image), ice=np.zeros_like(image), iceglow=np.zeros_like(image))
        return self.model, tex


# ---------------------------------------------------------------- putting layers together

def root(pose=None, rot=(0.0, 0.0, 0.0), pos=(0.0, 0.0, 0.0), scale=1.0, bone="root"):
    """A pose with its top bone turned (degrees, about the bone's pivot), moved (units) and scaled."""
    pose = dict(pose or {})
    s = scale if isinstance(scale, (tuple, list)) else (scale,) * 3
    r0, p0, s0 = pose.get(bone, ((0, 0, 0), (0, 0, 0), (1, 1, 1)))
    pose[bone] = (tuple(a + b for a, b in zip(r0, rot)), tuple(a + b for a, b in zip(p0, pos)),
                  tuple(a * b for a, b in zip(s0, s)))
    return pose


def hidden(pose, *bones):
    """The pose with these bones (and what hangs on them) scaled to nothing."""
    pose = dict(pose)
    for b in bones:
        r, p, s = pose.get(b, ((0, 0, 0), (0, 0, 0), (1, 1, 1)))
        pose[b] = (r, p, (0.0, 0.0, 0.0))
    return pose


def shown(pose, *bones):
    pose = dict(pose)
    for b in bones:
        r, p, s = pose.get(b, ((0, 0, 0), (0, 0, 0), (1, 1, 1)))
        pose[b] = (r, p, (1.0, 1.0, 1.0))
    return pose


class Scene:
    """The layers of one candidate: (model, textures, pose), added in order."""

    def __init__(self, kit, look="green"):
        self.kit = kit
        self.look = look
        self.layers = []
        self.fit_from = None    # another scene whose block this one is drawn in (None: its own)

    def add(self, model, tex, pose=None):
        self.layers.append((model, tex, pose or {}))
        return self

    def lord(self, name, second, look=None, rot=(0, 0, 0), pos=(0, 0, 0), scale=1.0, hide=(), show=()):
        pose = self.kit.pose(name, second)
        pose = shown(hidden(pose, *hide), *show)
        pose = root(pose, rot, pos, scale)
        return self.add(self.kit.trickster, self.kit.tex[("trickster", look or self.look)], pose)

    def crow(self, anim="fly", second=0.1, rot=(0, 0, 0), pos=(0, 0, 0), scale=2.0, look=None):
        pose = root(self.kit.crow_pose(anim, second), rot, pos, scale)
        return self.add(self.kit.crow, self.kit.tex[("crow", look or self.look)], pose)

    def gourd(self, rot=(0, 0, 0), pos=(0, 0, 0), scale=1.0, look=None):
        pose = root(None, rot, pos, scale, bone="gourd")
        return self.add(self.kit.gourd, self.kit.tex[("gourd", look or self.look)], pose)

    def scythe(self, rot=(0, 0, 0), pos=(0, 0, 0), scale=1.0, look=None):
        pose = root(None, rot, pos, scale, bone="scythe")
        return self.add(self.kit.scythe, self.kit.tex[("scythe", look or self.look)], pose)

    def props(self, props):
        model, tex = props.finish()
        return self.add(model, tex, {})


# ---------------------------------------------------------------- the picture of a scene (the Huntsman's way)

import hunt_trophies as HT  # noqa: E402  (its fit and picture: a figure turned and scaled into a block's outline)


SIDE_ELEVATION = 15.0   # the four sides' views: looking straight at each face of the block, a little from above
SIDES = (("Front", 0.0), ("Left side", 90.0), ("Back", 180.0), ("Right side", 270.0))   # (the camera's yaw: 90 its left)


def draw_sides(scene, middle=False):
    """Its four sides: the camera straight on to each face of its block (the fit turns the scene on the block, so the
    camera turns back against it), each picture labelled."""
    models = [(m, t) for m, t, _p in scene.layers]
    poses = [p for _m, _t, p in scene.layers]
    frame = scene.fit_from or scene
    points = HT.world_points([(m, t) for m, t, _p in frame.layers], [p for _m, _t, p in frame.layers])
    turn, side, cube = HT.fit(points)
    if middle:
        lo, hi = points[:, 1].min(), points[:, 1].max()
        cube = cube.copy()
        cube[:, 1] -= side / 2.0 - (hi - lo) / 2.0
    ims = []
    for label, yaw in SIDES:
        im = HT.picture(models, poses, cube, side, -turn + yaw, SIDE_ELEVATION)
        ImageDraw.Draw(im).text((10, 8), label, font=V.font(20), fill=V.TEXT)
        ims.append(im)
    return ims


def draw_scene(scene, views, middle=False):
    """Its pictures from these views. `middle`: the scene halfway up its block, not on its floor (the fit puts the
    block's floor at the scene's lowest point)."""
    models = [(m, t) for m, t, _p in scene.layers]
    poses = [p for _m, _t, p in scene.layers]
    frame = scene.fit_from or scene
    points = HT.world_points([(m, t) for m, t, _p in frame.layers], [p for _m, _t, p in frame.layers])
    turn, side, cube = HT.fit(points)
    if middle:
        lo, hi = points[:, 1].min(), points[:, 1].max()
        cube = cube.copy()
        cube[:, 1] -= side / 2.0 - (hi - lo) / 2.0
    ims = [HT.picture(models, poses, cube, side, yaw, el) for yaw, el in views]
    return ims, turn, side


# ---------------------------------------------------------------- the candidates

def tornado(sc, count, y0, y1, r0, r1, turns, scale=2.6, phase=0.0, anim="fly"):
    """Crows on a helix round the middle (a funnel: radius r0 at y0 up to r1 at y1), each flying along it."""
    for i in range(count):
        f = i / max(1, count - 1)
        th = phase + f * turns * 360.0
        r = r0 + (r1 - r0) * f
        a = math.radians(th)
        # (a crow's front is -z: turned by ry about y; it flies along the circle's tangent, counter-clockwise from above)
        sc.crow(anim, (0.07 * i) % 0.45, rot=(-8.0, th + 90.0, 0.0), pos=(r * math.cos(a), y0 + (y1 - y0) * f,
                                                                           r * math.sin(a)), scale=scale)


def s_tornado(kit):
    sc = Scene(kit)
    sc.lord("laugh_manic", 1.6, hide=("scythe",), pos=(0, 0, 0))
    tornado(sc, 28, 22, 135, 42, 66, 3.2, scale=1.6)
    return sc


HAY = (150, 134, 84)       # dead corn: stalks, as the corn block's hay beige
HAY_DARK = (112, 98, 62)
HAY_LIGHT = (176, 158, 100)
SOIL = (46, 34, 26)
OAK = (62, 44, 26)         # dark oak (his post)
OAK_LIGHT = (80, 58, 34)


def corn_patch(props, cx, cz, rx, rz, count, hmin, hmax, seed=1, soil=True, keep=None):
    """Dead corn: a bed of soil and `count` stalks (a stem, two drooping leaves, a dry ear, a tassel) about (cx, cz),
    hmin to hmax units tall. `keep(x, z)`: False where a stalk must not stand."""
    rng = np.random.RandomState(seed)
    if soil:
        props.put(cx - rx, 0, cz - rz, cx + rx, 2.5, cz + rz, SOIL, jitter=10)
    done = 0
    while done < count:
        x, z = cx + (rng.rand() * 2 - 1) * rx, cz + (rng.rand() * 2 - 1) * rz
        if keep and not keep(x, z):
            continue
        done += 1
        h = hmin + rng.rand() * (hmax - hmin)
        props.put(x - 1.3, 2, z - 1.3, x + 1.3, h, z + 1.3, HAY, jitter=14)
        for k, (dx, dz) in enumerate(((5, 0), (-5, 0), (0, 5))[:2 + (rng.rand() > 0.5)]):
            y = h * (0.35 + 0.25 * k)
            props.put(x + min(0, dx) - (1 if dx else 0), y, z + min(0, dz) - (1 if dz else 0),
                      x + max(0, dx) + (1 if dx else 0), y + 2.2, z + max(0, dz) + (1 if dz else 0), HAY_DARK, jitter=14)
        props.put(x + 1, h * 0.55, z - 1.8, x + 3.6, h * 0.55 + 8, z + 0.8, HAY_LIGHT, jitter=10)
        props.put(x - 1.8, h, z - 1.8, x + 1.8, h + 4.5, z + 1.8, HAY_DARK, jitter=14)
    return props


def post(props, top=96, bar_y=70, bar_half=50, z=12.0):
    """His post (as home/rotting_field has it): a dark oak column with the crossbar over its top, behind him."""
    props.put(-4.5, 0, z, 4.5, top, z + 9, OAK, jitter=10)
    props.put(-5.5, top, z - 1, 5.5, top + 3, z + 10, OAK_LIGHT, jitter=8)
    props.put(-bar_half, bar_y, z - 4, bar_half, bar_y + 4, z + 0.5, OAK_LIGHT, jitter=8)
    props.put(-6, bar_y - 1, z - 5, 6, bar_y + 5, z + 1, OAK, jitter=8)
    return props


def hay_bale(props, x, z, y=0.0, size=24, rise=None):
    h = rise or size
    props.put(x - size / 2, y, z - size / 2, x + size / 2, y + h, z + size / 2, (168, 138, 52), jitter=8)
    for k in (0.28, 0.72):    # the two twines
        props.put(x - size / 2 - 0.5, y, z - size / 2 + k * size - 1, x + size / 2 + 0.5, y + h + 0.5,
                  z - size / 2 + k * size + 1, (84, 64, 34))
    return props


def s_last_laugh(kit):
    sc = Scene(kit, "red")
    sc.lord("laugh_manic", 1.1, hide=("scythe",))
    return sc


def s_torrent(kit):
    sc = Scene(kit)
    sc.lord("torrent", 1.3, hide=("scythe",))
    n = 22
    for i in range(n):
        f = (i + 0.5) / n
        ang = i * 137.5
        spread = 6 + 30 * f
        x = spread * math.cos(math.radians(ang))
        y = 66 + 46 * math.sin(math.pi * 0.85 * f) + spread * 0.55 * math.sin(math.radians(ang))
        z = -30 - 72 * f
        climb = math.degrees(math.atan2(46 * math.pi * 0.85 * math.cos(math.pi * 0.85 * f), 72))
        sc.crow("fly", (0.06 * i) % 0.45, rot=(-climb * 0.6, 10 * math.cos(i * 2), 0), pos=(x, y, z), scale=1.7 + 0.6 * f)
    return sc


def s_scythe_throw(kit):
    sc = Scene(kit)
    sc.lord("throw_scythe", 0.8)
    sc.scythe(rot=(0, 35, 0), pos=(-12, 72, -66), scale=1.0)
    return sc


def s_hanging_asleep(kit):
    sc = Scene(kit, "dead")
    pr = Props("asleep")
    post(pr, top=100, bar_y=67, bar_half=54, z=6)
    corn_patch(pr, 0, 4, 40, 34, 22, 14, 40, seed=3, keep=lambda x, z: abs(x) > 10 or z < -6)
    sc.props(pr)
    sc.lord("posted", 0.0, hide=("scythe",))
    for sx in (-1, 1):        # a crow on each end of the crossbar
        sc.crow("idle", 1.0 if sx > 0 else 2.0, rot=(0, -90 * sx + 20, 0), pos=(sx * 50, 71, 5), scale=2.0, look="green")
    return sc


def s_hat_in_the_corn(kit):
    sc = Scene(kit)
    pr = Props("field")
    keep = lambda x, z: math.hypot(x, (z + 2) * 1.2) > 8
    corn_patch(pr, 0, 0, 50, 48, 64, 38, 54, seed=11, keep=keep)
    corn_patch(pr, 0, -34, 46, 18, 16, 44, 58, seed=12, soil=False)
    sc.props(pr)
    sc.lord("stalk", 0.6, hide=("scythe",), pos=(0, 20, 0))
    return sc


def s_gourd_lob(kit):
    sc = Scene(kit)
    sc.lord("lob", 1.1, hide=("scythe",))
    sc.gourd(rot=(25, 40, 10), pos=(-6, 100, -54), scale=2.0)
    sc.gourd(rot=(-10, 10, 40), pos=(-4, 122, -96), scale=1.6)
    return sc


def s_three_bombs(kit):
    sc = Scene(kit)
    sc.lord("lob3", 1.3, hide=("scythe",))
    for k, (x, y, z) in enumerate(((-14, 98, -52), (-48, 108, -50), (22, 110, -62))):
        sc.gourd(rot=(20 * k, 30 + 70 * k, 15), pos=(x, y, z), scale=1.9)
    return sc


def s_corn_rising(kit):
    sc = Scene(kit)
    pr = Props("rising")
    keep = lambda x, z: math.hypot(x, z) > 30
    corn_patch(pr, 0, 0, 62, 62, 40, 50, 120, seed=5, keep=keep)
    sc.props(pr)
    sc.lord("raise_corn", 0.8, hide=("scythe",), pos=(0, 8, 0))
    return sc


def s_crow_line(kit):
    sc = Scene(kit)
    sc.lord("crow_line", 0.7, hide=("scythe",))
    for i in range(9):
        f = i / 8.0
        sc.crow("fly", (0.1 * i) % 0.45, rot=(0, 0, 0), pos=(-10 + 22 * f, 70 + 3 * math.sin(i), -34 - 13 * i),
                scale=1.7 + 0.5 * f)
    return sc


def s_waking(kit):
    sc = Scene(kit, "green")
    pr = Props("waking")
    post(pr, top=100, bar_y=67, bar_half=54, z=6)
    corn_patch(pr, 0, 4, 40, 34, 18, 14, 36, seed=8, keep=lambda x, z: abs(x) > 10 or z < -6)
    sc.props(pr)
    sc.lord("wake", 1.2, hide=("scythe",))
    for k, (x, y, z, ry) in enumerate(((-52, 104, -6, 70), (46, 118, 8, -60), (-20, 136, 14, 160), (30, 96, -30, 20))):
        sc.crow("fly", 0.12 * k, rot=(-25, ry, 0), pos=(x, y, z), scale=2.0)
    return sc


SPLIT_MOVES = (("laugh_manic", 1.1, True), ("laugh_rising", 2.5, True), ("swipe", 0.35, False),
               ("laugh_whisper", 1.6, True), ("send_crows", 0.6, True), ("lob", 0.45, True),
               ("hurt", 0.15, True), ("idle", 0.0, True))
SPLIT_RADIUS = 68.0     # the ring's radius in model units (16 to a block, before the scene is scaled into its block)
SPLIT_SPREAD = 0.25     # each copy's middle at the block's middle, up or down a random 0 to this much of the block
SPLIT_SEED = 12         # the roll of those heights (the same picture every build)
SPLIT_EXTREME = 0.15    # a copy this far or further from the middle: both its neighbours on its side of the middle
SPLIT_CLEARANCE = 12.0  # two copies (scythe, lanterns, crows and mist included) never nearer than this (model units:
#                         3/4 of a block at his model's size; 16 can't be kept by all eight at this radius)
SPLIT_NUDGE = 0.5       # two copies nearer than that: slid apart along the ring this many degrees a step, each
SPLIT_SAMPLE = 1.25     # the clearance test's points on every box, no further apart than this (model units)


def _figure_points(model, pose):
    """Points over every box of one figure that shows (no further apart than SPLIT_SAMPLE), in the model's units and
    axes (HT._corners')."""
    corners = HT._corners(model, pose).reshape(-1, 8, 3)
    out = []
    for c in corners:
        # (a box's corners in order: x outer, then y, then z)
        ex, ey, ez = c[4] - c[0], c[2] - c[0], c[1] - c[0]
        n = [max(2, int(math.ceil(np.linalg.norm(e) / SPLIT_SAMPLE)) + 1) for e in (ex, ey, ez)]
        u, v, w = np.meshgrid(*(np.linspace(0.0, 1.0, k) for k in n), indexing="ij")
        out.append(c[0] + u.ravel()[:, None] * ex + v.ravel()[:, None] * ey + w.ravel()[:, None] * ez)
    return np.concatenate(out)


def _turned(points, yaw, pos):
    """Points of a figure built at no turn and no move, turned `yaw` degrees and moved to `pos` (as the root bone's
    rot and pos do: checked against the real pose in s_split)."""
    a = math.radians(yaw)
    c, s_ = math.cos(a), math.sin(a)
    r = np.array([[c, 0.0, s_], [0.0, 1.0, 0.0], [-s_, 0.0, c]])
    return points @ r.T + np.asarray(pos)


def s_split(kit):
    """The Last Laugh's split, eight of him (the user, December 19, 2026: "do all 8 of him doing different animations";
    after scattered tries, "start simple, just make them in a circle", "they need to be outwards facing", "make their
    height at the middle of the box's height"; then "for each [copy] pick a random direction up or down, then a random
    amount ... if the middle is .5 then the max you can go up to is .75 and down is .25 ... if there are collisions then
    you can [move] the two in opposite directions until the collision is fixed"): one even ring, each copy in another of
    his moves, facing straight out from the middle; the block fitted to the ring at one height, then each copy's middle
    put at 0.5 of the block, up or down a random 0 to 0.25 (no two alike, no high copy beside a low one, a second copy
    under the middle near the far side from the first); any two nearer than SPLIT_CLEARANCE slid apart along the ring."""
    def spot(angle):
        a = math.radians(angle)
        x, z = SPLIT_RADIUS * math.sin(a), -SPLIT_RADIUS * math.cos(a)
        # (his front is -z at no turn; this turn points it along (x, z), straight out from the middle: checked with four
        # of him round a ring, the near one showing his grin to the camera and the far one his back)
        return x, z, math.degrees(math.atan2(-x, -z))

    angles = [i * 360.0 / len(SPLIT_MOVES) for i in range(len(SPLIT_MOVES))]
    places = SPLIT_MOVES

    def scene(heights, at=None):
        sc = Scene(kit)
        for (anim, second, no_scythe), angle, y in zip(places, at or angles, heights):
            x, z, yaw = spot(angle)
            sc.lord(anim, second, hide=("scythe",) if no_scythe else (), pos=(x, y, z), rot=(0, yaw, 0), scale=0.7)
        return sc

    # the block: the ring at one height, halfway up it (draw_scene's `middle`)
    ring = scene([0.0] * len(places))
    pts = HT.world_points([(m, t) for m, t, _p in ring.layers], [p for _m, _t, p in ring.layers])
    _turn, side, _cube = HT.fit(pts)
    block = side * 16.0                                         # its side in model units
    bottom = (pts[:, 1].min() + pts[:, 1].max()) / 2.0 * 16.0 - block / 2.0
    spans = []                                                  # each copy's own lowest and highest point, unmoved
    for model, _t, pose in ring.layers:
        ys = HT._corners(model, pose)[:, 1]
        spans.append((ys.min(), ys.max()))

    # (the user's rules, December 19, 2026: "way too big dips ... if your neighbour is that high or that low, like .15
    # higher or lower, you need to be .5 or higher" [or lower, beside a low one], "do not allow repeat numbers, force a
    # reroll": a roll breaking either is thrown away and rolled again)
    def keeps_rules(fr):
        if len(set(fr)) < len(fr):
            return False
        for i, f in enumerate(fr):
            if abs(f - 0.5) < SPLIT_EXTREME - 1e-9:
                continue
            for n in (fr[i - 1], fr[(i + 1) % len(fr)]):
                if (f > 0.5 and n < 0.5) or (f < 0.5 and n > 0.5):
                    return False
        return True

    rng = random.Random(SPLIT_SEED)
    for _roll in range(100000):
        fractions = [round(0.5 + rng.choice((-1.0, 1.0)) * rng.uniform(0.0, SPLIT_SPREAD), 2) for _ in places]
        if keeps_rules(fractions):
            break
    else:
        raise RuntimeError("The Split: no roll of heights kept the rules")
    # (then "make one of them below middle ... not the direct opposite side, but somewhat near the opposite [half] of
    # the [one] the lob is on": with only one copy under the middle, a second one goes under it beside the spot straight
    # across the ring from it, rolled again until every rule holds)
    lows = [i for i, f in enumerate(fractions) if f < 0.5]
    if len(lows) == 1:
        n = len(fractions)
        across = (lows[0] + n // 2) % n
        spots = [(across - 1) % n, (across + 1) % n]
        rng.shuffle(spots)
        for i in spots:
            tries = []
            for _try in range(1000):
                trial = list(fractions)
                trial[i] = round(0.5 - rng.uniform(0.01, SPLIT_SPREAD), 2)
                if keeps_rules(trial):
                    tries = trial
                    break
            if tries:
                fractions = tries
                break
        else:
            print("  The Split: no copy beside the spot across from the low one could go under the middle")

    def lifts(fr):
        # (each copy moved so its own middle sits at its fraction of the block, kept inside the block)
        out = []
        for (lo, hi), f in zip(spans, fr):
            y = bottom + f * block - (lo + hi) / 2.0
            y = min(max(y, bottom - lo), bottom + block - hi)
            out.append(y)
        return out

    # (then "check for collisions and move the models slightly left or right based on where the collision is, like the
    # one with the scythe": two copies nearer than SPLIT_CLEARANCE anywhere, scythe and all, slid apart along the ring
    # until none are; their heights kept)
    heights = lifts(fractions)
    local = []
    for (anim, second, no_scythe) in places:
        bare = Scene(kit).lord(anim, second, hide=("scythe",) if no_scythe else (), scale=0.7)
        local.append(_figure_points(*[(m, p) for m, _t, p in bare.layers][0]))
    x0, z0, yaw0 = spot(angles[0])
    real = _figure_points(*[(m, p) for m, _t, p in scene(heights).layers][0])
    if not np.allclose(real, _turned(local[0], yaw0, (x0, heights[0], z0)), atol=1e-3):
        raise RuntimeError("The Split: turning a copy's points doesn't match turning the copy")

    def nearest_gaps():
        placed = []
        for pts, angle, y in zip(local, angles, heights):
            x, z, yaw = spot(angle)
            placed.append(_turned(pts, yaw, (x, y, z)))
        trees = [cKDTree(q) for q in placed]
        gaps = []
        for i in range(len(placed)):
            for j in range(i + 1, len(placed)):
                d, _k = trees[j].query(placed[i], k=1, distance_upper_bound=SPLIT_CLEARANCE)
                if np.isfinite(d).any():
                    gaps.append((float(d[np.isfinite(d)].min()), i, j))
        return gaps

    for _round in range(400):
        gaps = nearest_gaps()
        if not gaps:
            break
        for _d, i, j in gaps:
            ahead = (angles[j] - angles[i] + 180.0) % 360.0 - 180.0 > 0.0     # j further round the ring than i
            angles[i] -= SPLIT_NUDGE if ahead else -SPLIT_NUDGE
            angles[j] += SPLIT_NUDGE if ahead else -SPLIT_NUDGE
    else:
        print("  The Split: copies still nearer than the clearance after 400 steps:", gaps)
    sc = scene(heights)
    print("  The Split: heights round the ring", ", ".join(f"{a} {f:.2f}" for (a, _s, _n), f in zip(SPLIT_MOVES, fractions)),
          f"(roll {_roll + 1})")
    print("  The Split: round the ring at", ", ".join(f"{a:.1f}" for a in angles), f"degrees ({_round} nudges)")
    sc.fit_from = ring
    return sc


ROPE = (150, 120, 72)
ROPE_DARK = (112, 88, 50)
SPLINTER = (156, 126, 84)       # the pale wood inside a break
COAT_RAG = (44, 64, 38)


def broken_post(pr, px=0.0, pz=30.0):
    """His post, snapped (the user, December 19, 2026: "give the post in 13 more quality"): a square dark oak column on
    a mound, its grain in planks proud of its faces, its top snapped off in splinters (pale wood in the break), one arm
    of the crossbar still lashed on with rope, a rag of his coat caught on it, the other arm broken off in the corn."""
    pr.put(px - 9, 0, pz - 9, px + 9, 3, pz + 9, SOIL, jitter=12)                      # the mound
    pr.put(px - 6, 2, pz - 6, px + 6, 5, pz + 6, (58, 44, 32), jitter=12)
    pr.put(px - 5, 2, pz - 5, px + 5, 58, pz + 5, OAK, jitter=10)                      # the column
    for x0, z0, x1, z1, y1 in ((-6, -3, -5, -1, 52), (-6, 2, -5, 4, 47), (5, -4, 6, -2, 55), (5, 1, 6, 3, 44),
                               (-3, -6, -1, -5, 50), (2, -6, 4, -5, 56), (-4, 5, -2, 6, 49), (1, 5, 3, 6, 53)):
        pr.put(px + x0, 6, pz + z0, px + x1, y1, pz + z1, OAK_LIGHT, jitter=10)          # its grain, planks proud of it
    pr.put(px - 4, 58, pz - 4, px + 4, 59, pz + 4, SPLINTER, jitter=8)                  # the break, pale inside
    for dx, dz, h, light in ((-5, -5, 67, 0), (-2, -5, 62, 1), (2, -5, 71, 0), (-5, -1, 64, 1), (-5, 3, 69, 0),
                             (0, 0, 74, 1), (3, 1, 63, 0), (3, 3, 68, 1), (-1, 3, 61, 0)):
        pr.put(px + dx, 58, pz + dz, px + dx + 2, h, pz + dz + 2, OAK_LIGHT if light else OAK, jitter=12)
        pr.put(px + dx, h, pz + dz, px + dx + 1, h + 2, pz + dz + 1, SPLINTER, jitter=8)  # each splinter's pale tip
    pr.put(px + 5, 40, pz - 2, px + 36, 45, pz + 3, OAK_LIGHT, jitter=8)                # the arm still on
    pr.put(px + 5, 39, pz - 1, px + 36, 40, pz + 2, OAK, jitter=8)
    pr.put(px + 36, 40, pz - 2, px + 39, 45, pz + 1, SPLINTER, jitter=8)                # its splintered end
    for y in (37, 41, 45):                                                               # the rope lashing it on
        pr.put(px - 5.5, y, pz - 5.5, px + 5.5, y + 1.5, pz + 5.5, ROPE, jitter=10)
    pr.put(px + 5, 37, pz - 3, px + 8, 47, pz + 4, ROPE_DARK, jitter=10)
    pr.put(px + 20, 31, pz - 3, px + 27, 40, pz - 2, COAT_RAG, jitter=12)               # a rag of his coat
    pr.put(px + 22, 28, pz - 3, px + 25, 31, pz - 2, COAT_RAG, jitter=12)
    pr.put(px - 44, 2, pz - 9, px - 8, 7, pz - 4, OAK_LIGHT, jitter=8)                  # the other arm, in the corn
    pr.put(px - 44, 2, pz - 9, px - 8, 3, pz - 4, OAK, jitter=8)
    pr.put(px - 11, 3, pz - 10, px - 8, 8, pz - 3, SPLINTER, jitter=8)
    return pr


def s_fallen_coat(kit):
    sc = Scene(kit)
    pr = Props("fallen")
    corn_patch(pr, 0, 0, 50, 40, 14, 20, 48, seed=9,
               keep=lambda x, z: (abs(z) > 24 or abs(x) > 40) and not (abs(x) < 12 and abs(z - 30) < 12))
    broken_post(pr)
    sc.props(pr)
    sc.lord("death", "end", pos=(0, 4, 0), hide=("scythe",))
    sc.crow("idle", 1.0, rot=(0, 160, 0), pos=(0, 74, 31), scale=3.0)
    sc.crow("idle", 0.4, rot=(0, -110, 0), pos=(30, 45, 31), scale=2.4)
    for k, (x, z, ry) in enumerate(((-38, -30, 40), (34, -32, -30), (-34, 22, 120))):
        sc.crow("peck", 0.12 + 0.1 * k, rot=(0, ry, 0), pos=(x, 3, z), scale=2.4)
    return sc


def planted_scythe(sc, x, z, y0=0, scale=1.2):
    """His own scythe (its model and textures, the one he throws), stuck upright in the ground: the model lies flat,
    its haft along x with the blade at +x, so it's spun about its haft (x) to sweep its blade out over the scene, then
    stood on its butt end (z), the blade at the top curving down. The user, December 22, 2026: "this scythe in the
    trickster's trophy needs way more detail, it looks so bland, give it similar detail to the real scythe" (it was a
    dozen plain boxes)."""
    half = 32.4 * scale                     # its butt end, 32.4 units from its middle along the haft
    # Stood up so, its haft is 18.5 units (at scale 1) to +x of the model's middle and 1.33 to +z: moved back by that,
    # the haft stands at (x, z).
    return sc.scythe(rot=(270, 0, -90), pos=(x - 18.5 * scale, y0 + half - 1.6, z - 1.33 * scale), scale=scale)


def s_harvest_pile(kit):
    sc = Scene(kit)
    pr = Props("harvest")
    pr.put(-40, 0, -34, 40, 3, 34, SOIL, jitter=10)
    hay_bale(pr, -22, 12, y=3, size=22, rise=14)
    sc.props(pr)
    planted_scythe(sc, 26, 12, y0=3)
    spots = [(-8, 3, -14), (12, 3, -16), (-28, 3, -22), (34, 3, -6), (4, 3, 12), (-12, 14, 2), (6, 14, -8),
             (20, 14, -4), (-24, 18, 12), (-2, 24, -3)]
    for k, (x, y, z) in enumerate(spots):
        sc.gourd(rot=(10 * k % 40, 47 * k, 8 * k % 30), pos=(x, y + 4, z), scale=2.2)
    sc.crow("idle", 1.4, rot=(0, 30, 0), pos=(-3, 46, -3), scale=2.8)
    sc.crow("idle", 2.2, rot=(0, -60, 0), pos=(26, 79.5, 12), scale=2.6)     # perched on the top of the scythe's haft
    sc.crow("peck", 0.2, rot=(0, 100, 0), pos=(-34, 20, 14), scale=2.4)
    return sc


def s_bust(kit):
    sc = Scene(kit)
    pr = Props("bust")
    hay_bale(pr, 0, 0, y=0, size=46, rise=30)
    sc.props(pr)
    gone = ("skirt", "arm_l", "arm_r", "coat_l", "coat_r", "scythe", "fringe_l", "fringe_r") + tuple(
        f"mantle_rag_{i}" for i in range(10)) + ("bomb_0", "bomb_1", "bomb_2")
    sc.lord("idle", 0.0, hide=gone, pos=(0, -74, 0), scale=1.5)
    for k, (x, y, z, ry) in enumerate(((-46, 100, -14, 100), (44, 92, 14, -80), (-6, 122, 36, 200), (30, 104, -34, 20))):
        sc.crow("fly", 0.1 * k, rot=(-10, ry, 0), pos=(x, y, z), scale=2.1)
    return sc


# Number, file key, name, what it shows, scene builder, camera views (yaw from the front, elevation).
CANDIDATES = (
    dict(number=1, key="tornado_of_crows", name="Tornado of Crows", build=s_tornado,
         blurb="Him laughing at the heart of a funnel of his own crows"),
    dict(number=2, key="the_last_laugh", name="The Last Laugh", build=s_last_laugh,
         blurb="Stage 3: head thrown back in his manic laugh, his green gone blood red"),
    dict(number=3, key="hanging_asleep", name="Hanging Asleep", build=s_hanging_asleep,
         blurb="Dormant on his post over a patch of dead corn, his glow out in the corn's hay beige"),
    dict(number=4, key="scythe_throw", name="Scythe Throw", build=s_scythe_throw,
         blurb="His arm flung out, the scythe spinning away from his hand"),
    dict(number=5, key="crow_torrent", name="The Crow Torrent", build=s_torrent, views=((80.0, 18.0), (24.0, 14.0)),
         blurb="His coat ripped open, a river of crows pouring out of it"),    dict(number=6, key="hat_in_the_corn", name="Hat in the Corn", build=s_hat_in_the_corn,
         blurb="His stalk: sunk into the dead corn, only his hat and eyes above the stalks"),
    dict(number=7, key="gourd_bomb_lob", name="Gourd Bomb Lob", build=s_gourd_lob,
         blurb="A rotten gourd in his raised hand and two more already sailing away"),
    dict(number=8, key="three_bombs", name="Three Bombs", build=s_three_bombs,
         blurb="His stage 3 volley: gourds on his coat and a trio flung out in front of him"),
    dict(number=9, key="corn_rising", name="The Corn Rises", build=s_corn_rising,
         blurb="Arms raised, dead corn thrusting up round him in a ring"),
    dict(number=10, key="the_crow_line", name="The Line of Crows", build=s_crow_line, views=((90.0, 10.0), (24.0, 14.0)),
         blurb="One straight stream of crows flung out of his sleeve"),
    dict(number=11, key="waking_up", name="Waking Up", build=s_waking,
         blurb="On his post as he wakes, his bony fingers stretching, his startled crows taking off"),
    dict(number=12, key="the_split", name="The Split", build=s_split, views=((24.0, 34.0), (0.0, 68.0)), middle=True,
         blurb="The Last Laugh: eight of him in a ring, each in another move, all facing out"),
    dict(number=13, key="fallen_coat", name="The Fallen Coat", build=s_fallen_coat,
         blurb="His death: the coat in a heap in the corn with the crows pecking at it"),
    dict(number=14, key="harvest_pile", name="The Harvest", build=s_harvest_pile,
         blurb="A scene of his own: rotten gourds heaped on the dead field, a scythe stuck upright, crows keeping watch"),
    dict(number=15, key="crowned_bust", name="The Crowned Head", build=s_bust,
         blurb="A bust: his sack face and brimmed hat rising out of a hay bale, his crows circling the hat"),
)


def main():
    only = None
    for a in sys.argv[1:]:
        if a.startswith("--only"):
            only = {int(x) for x in a.split("=", 1)[1].split(",")} if "=" in a else None
    if "--only" in sys.argv:
        only = {int(x) for x in sys.argv[sys.argv.index("--only") + 1].split(",")}
    kit = Kit()
    os.makedirs(OUT, exist_ok=True)
    if "--sides" in sys.argv:
        sides_out = os.path.join(OUT, "sides")
        os.makedirs(sides_out, exist_ok=True)
        cards = []
        for cand in CANDIDATES:
            if only and cand["number"] not in only:
                continue
            card = HT.card(cand, draw_sides(cand["build"](kit), cand.get("middle", False)))
            card.save(os.path.join(sides_out, f"trophy_{cand['number']:02d}_{cand['key']}_sides.png"))
            cards.append(card)
            print(f"  No. {cand['number']:2d} {cand['name']}: its four sides")
        if cards:
            w = max(c.width for c in cards) + 40
            sheet = Image.new("RGB", (w, sum(c.height for c in cards) + 20 * (len(cards) + 1)), V.SHEET_BG)
            y = 20
            for c in cards:
                sheet.paste(c, (20, y))
                y += c.height + 20
            sheet.save(os.path.join(sides_out, "sides.png"))
        return
    cards, rows = [], []
    for cand in CANDIDATES:
        if only and cand["number"] not in only:
            continue
        sc = cand["build"](kit)
        ims, turn, side = draw_scene(sc, cand.get("views", VIEWS), cand.get("middle", False))
        card = HT.card(cand, ims)
        name = f"trophy_{cand['number']:02d}_{cand['key']}.png"
        card.save(os.path.join(OUT, name))
        cards.append(card)
        rows.append((cand, name))
        print(f"  No. {cand['number']:2d} {cand['name']}: turned {turn:+.0f}, scaled to 1/{side:.1f}")
    if only:
        return
    per = 3
    parts = [(f"Nos. {k + 1}-{min(k + per, len(cards))}", V.grid(cards[k:k + per], per)) for k in range(0, len(cards), per)]
    V.page("The Lord of the Flock's trophy candidates",
           "Each a 1x1x1 block holding a miniature of him in one scene, drawn in the outline of its block: moments of his "
           "fight, and scenes of their own (a tornado of his crows, his post over the dead corn...). Pick the ones you'd "
           "like (any number): right-click will turn a placed trophy through them, like the other bosses' trophies.",
           parts, os.path.join(OUT, "candidates.png"), accent=(150, 214, 110))
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write("<!doctype html><meta charset=utf-8><title>Lord of the Flock trophies</title>"
                "<style>body{background:#12161c;color:#ecf2f8;font-family:Segoe UI,sans-serif;margin:24px}"
                "img{max-width:100%;display:block;margin:8px 0 28px}h2{color:#96d670;margin:0}</style>"
                "<h1>The Lord of the Flock's trophy candidates</h1>"
                "<p><a href='candidates.png' style='color:#96d670'>all of them on one sheet</a></p>")
        for cand, name in rows:
            f.write(f"<h2>No. {cand['number']} {cand['name']}</h2><div>{cand['blurb']}</div>"
                    f"<img src='{name}' alt='{cand['name']}'>")
    print(f"Wrote {len(rows)} candidates to {OUT}")


if __name__ == "__main__":
    if "--candidates" in sys.argv or len(sys.argv) == 1:
        main()
    else:
        print(__doc__)
