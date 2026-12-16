"""
The Lord of the Flock's skeleton: the gallery design (trickdesigns/crowcoat_base.py with a face module, 5G1 by default)
built unchanged, then every box handed to a bone. Nothing moves at rest, so the bind pose is the statue, box for box,
except that the long cloth strips (the hem's tails, the sash's rags) are cut into two or three pieces along their length
so they can bend like cloth (each piece painted as part of the whole strip: rig_bake()).

The skeleton (Bedrock units, 16 a block; the front faces -z, its own left is +x):

  root                     the entity's feet (the game moves it; only sink, rise and death move it in an animation)
  float                    the hover: the bob and the whole coat's lean, pivoting at its middle (y 60)
    body                   the upper coat, the mantle, the epaulettes, the collar, the upper buttons and sash
      skirt                the lower coat from the waist (y 58) down: it swings under the body like a bell
        tail_<k>_<j>       the hem's tails (k 0-11: 0-3 the long back ones, 4-7 the front, 8-11 the sides), j from the
                           hem down: a chain of 2-3 pieces each
        sash_knot          the sash's knot at the hip
          sash_rag_<k>_<j> its two hanging rags, 2 pieces each
      mantle_rag_<k>       the mantle's tatters (0-5 the back, 6-9 the sides), one piece each
      fringe_l, fringe_r   the epaulettes' mouldy fringes
      head                 the face (the face module's boxes), pivoting at the neck (y 79); its painted features on
                           the face rig's bones (_face_rig; trickmobs/face.py keys them), each moving only in the
                           face's plane, so it stays on the sack and never meets another at the same depth:
        brow_l, brow_r     each painted brow: lifts (position y), tilts (rotation z), knits in (position x)
        eye_l, eye_r       each eye's smear of black paint, its rest rotation along the eye's slant (so a squint
                           or a blink, scale y, stays slanted); its pivot low in the smear (the lids close down)
          glow_l, glow_r   the eye's green glow: scaled to nothing, that eye's light is out (dormant, death)
        mouth_l, mouth_r   the leer's corners (their upper lip, the dark red and the teeth in them): rotation z turns
                           a corner up (a grin) or down (sad)
        jaw                the lower lip, the lower teeth (hidden behind the red at rest) and the dark inside
                           above the lower lip (hidden behind the upper lip at rest): drops (position y) to open
                           the mouth, the dark inside filling the gap
          jaw_l, jaw_r     the corners' lower lip (and their dark inside): turned with the corner, and turned back
                           up a little as the jaw drops so the open mouth keeps its pointed corners
        hat                the hat, on a spring over the head
          hat_rag_l, _r    the rags hanging off its brim
      arm_<s>, fore_<s>, hand_<s>      each sleeve (s l or r) from the shoulder, the elbow and the cuff
        mist_<s><k>_a, _b  its four fingers of mist (k 0-3), two pieces each
        lantern_chain      (the left hand) the lantern's chain, top half
          lantern          its lower links and the lantern: a double pendulum
        gourd              (the right hand) the rotten gourd prop, scaled to nothing but in `lob` and `lob3`
        gourd_1, gourd_2   two more heaped on it, scaled to nothing but in `lob3` (gourd_cluster)
      crow_<i>             each perched crow's feet (on the bone it sits on: body, hat, fore_l, fore_r...), with its
                           own head, wings and tail bones under it (crowkit's crow_bones)

A spring bone (Rig.springs) follows its parent with lag and overshoot (trickmobs/tkit.py bakes it); its `kind` names its
spring settings (tkit.SPRINGS).
"""
import glob
import importlib
import math
import os

import numpy as np

from kit import geo
from rimekit import shapes
from rimekit.shapes import rotate_point

HERE = os.path.dirname(os.path.abspath(__file__))
TRICK = os.path.dirname(HERE)

DEFAULT_FACE = "5G7"       # the user, November 29, 2026: "5G3's face colour and 5G7's face is the match"
NECK = np.array([0.0, 79.0, -0.5])
WAIST_Y = 58.0
HAT_PIVOT = np.array([0.0, 96.0, 0.5])
FLOAT_PIVOT = np.array([0.0, 60.0, 1.0])
BODY_PIVOT = np.array([0.0, 62.0, 1.0])
SKIRT_PIVOT = np.array([0.0, 58.0, 0.5])
# Each sleeve's shoulder, elbow and cuff (crowcoat_base.build's sh, el and cuff; checked against its boxes)
SLEEVE = dict(sh=np.array([11.0, 71.0, 1.0]), el=np.array([19.0, 66.0, -3.0]), cuff=np.array([27.0, 63.0, -9.0]))
LANTERN_TOP = np.array([27.0, 59.5, -9.0])
LANTERN_MID = np.array([27.0, 53.5, -9.0])     # (the top of its fourth link: the double pendulum's middle joint)
GOURD_RADII = (4.0, 3.4, 4.0)
CROW_MATS = ("crow", "beak", "crow_eye")

# How many pieces each kind of strip is cut into (by its length in units)
TAIL_PIECES = ((26.0, 3), (12.0, 2), (0.0, 1))


def face_module(label=DEFAULT_FACE):
    """The face module whose LABEL is `label` (5G1 ... 5G7)."""
    for path in sorted(glob.glob(os.path.join(TRICK, "trickdesigns", "t05_g*_*.py"))):
        name = os.path.splitext(os.path.basename(path))[0]
        mod = importlib.import_module(f"trickdesigns.{name}")
        if str(getattr(mod, "LABEL", "")).upper() == label.upper():
            return mod
    raise SystemExit(f"no face module with LABEL {label} in tools/trickster/trickdesigns")


# ---------------------------------------------------------------- building the design onto one bone, tagged


class TagShape(shapes.Shape):
    """A Shape that remembers, on every box it makes, which part (s.part(name)) made it and in what order."""

    def __init__(self, m, tag, cache):
        super().__init__(m, "build")
        self.tag = tag
        self.cache = cache

    def box(self, *a, **kw):
        c = super().box(*a, **kw)
        c.part = self.tag
        c.order = self.cache["#"]
        self.cache["#"] += 1
        return c

    def part(self, name):
        if name not in self.cache:
            self.cache[name] = TagShape(self.m, name, self.cache)
        return self.cache[name]


def raw_model(face):
    """The design on one bone ("build"), each box tagged with its part."""
    m = geo.Model("trickster_raw")
    m.bone("build", (0.0, 0.0, 0.0))
    cache = {"#": 0}
    s = TagShape(m, "body", cache)
    cache["body"] = s
    face.build(s)
    return m


# ---------------------------------------------------------------- the rig


class Spring:
    """A spring bone: its kind (tkit.SPRINGS), its rest axis (unit, Bedrock, from its pivot to its far end) and its
    length (units), and its place in its chain (0 the first piece)."""

    def __init__(self, bone, kind, axis, length, index=0, chain=None):
        self.bone = bone
        self.kind = kind
        self.axis = np.asarray(axis, dtype=float) / max(np.linalg.norm(axis), 1e-9)
        self.length = float(length)
        self.index = index
        self.chain = chain or bone


class Crow:
    """One perched crow: its root bone (its feet), its other bones by part ("head", "wing_l", ...), where its feet are
    at rest (Bedrock units), which way it faces (yaw degrees) and the bone it sits on."""

    def __init__(self, i, root, parts, feet, yaw, sits_on):
        self.i = i
        self.root = root
        self.parts = parts
        self.feet = np.asarray(feet, dtype=float)
        self.yaw = float(yaw)
        self.sits_on = sits_on
        self.pose = "perched"
        self.kit = None            # crowkit, for its crows (crow_euler); None: an old one-bone crow


class Rig:
    def __init__(self, m, face, springs, crows, notes):
        self.m = m
        self.face = face
        self.springs = springs          # [Spring], parents before children
        self.crows = crows              # [Crow]
        self.notes = notes
        self.spring_of = {s.bone: s for s in springs}

    def bone_names(self):
        return [b.name for b in self.m.bones]


def _ends(c):
    """A long box's two ends (Bedrock, its middle line), top first, and its length (units)."""
    ox, oy, oz = c.origin
    w, h, d = c.size
    cx, cz = ox + w / 2.0, oz + d / 2.0
    piv = c.pivot if c.pivot else c.center()
    rot = c.rotation or (0.0, 0.0, 0.0)
    a = rotate_point(np.array([cx, oy, cz]), piv, rot)
    b = rotate_point(np.array([cx, oy + h, cz]), piv, rot)
    return (a, b, False) if a[1] >= b[1] else (b, a, True)


def split_strip(c, n):
    """
    Cuts a long box into n pieces along its length (whole units each, the top piece the longest), keeping its turn and
    pivot, so the pieces fill exactly the box it was. Returns [(piece, joint point at its top (Bedrock))], top first.
    Each piece remembers the whole strip (paint_as), so it's painted as the strip was.
    """
    ox, oy, oz = c.origin
    w, h, d = c.size
    top, _bot, flipped = _ends(c)
    lengths = [h // n + (1 if k < h % n else 0) for k in range(n)]
    whole = (c.center(), tuple(c.size))
    # the pieces' y ranges in the box's own frame, from its top end down
    ranges = []
    if not flipped:            # its top is at its own y = oy
        y = oy
        for L in lengths:
            ranges.append((y, y + L, y))
            y += L
    else:                      # its top is at its own y = oy + h
        y = oy + h
        for L in lengths:
            ranges.append((y - L, y, y))
            y -= L
    out = []
    cx, cz = ox + w / 2.0, oz + d / 2.0
    piv = c.pivot if c.pivot else c.center()
    rot = c.rotation or (0.0, 0.0, 0.0)
    for k, (y0, y1, ytop) in enumerate(ranges):
        piece = geo.Cube((ox, y0, oz), (w, y1 - y0, d), c.mat, rotation=c.rotation, pivot=piv,
                         inflate=c.inflate, tag=c.tag)
        piece.paint_as = whole
        piece.part = getattr(c, "part", "")
        joint = rotate_point(np.array([cx, ytop, cz]), piv, rot)
        out.append((piece, joint))
    return out


def _pieces_for(length):
    for L, n in TAIL_PIECES:
        if length >= L:
            return n
    return 1


def _crow_clusters(cubes, gap=1.0):
    """The crow boxes in groups, one group a crow (boxes closer than `gap` units belong together)."""
    left = list(cubes)
    groups = []
    while left:
        g = [left.pop(0)]
        grew = True
        while grew:
            grew = False
            for c in list(left):
                cc = np.array(c.center())
                if any(np.linalg.norm(cc - np.array(o.center())) < gap + max(c.size) / 2.0 + max(o.size) / 2.0
                       for o in g):
                    g.append(c)
                    left.remove(c)
                    grew = True
        groups.append(g)
    return groups


def build(face_label=DEFAULT_FACE, with_gourd=True, with_scythe=True):
    """The rigged model (all its boxes, on their bones) and the Rig describing it."""
    face = face_module(face_label)
    raw = raw_model(face)
    cubes = list(raw["build"].cubes)
    notes = []
    m = geo.Model("dross_trickster")

    def bone(name, pivot, parent):
        return m.bone(name, tuple(float(v) for v in pivot), parent=parent)

    bone("root", (0.0, 0.0, 0.0), None)
    bone("float", FLOAT_PIVOT, "root")
    bone("body", BODY_PIVOT, "float")
    bone("skirt", SKIRT_PIVOT, "body")
    bone("head", NECK, "body")
    bone("hat", HAT_PIVOT, "head")
    for side, sg in (("l", 1.0), ("r", -1.0)):
        k = np.array([sg, 1.0, 1.0])
        bone(f"arm_{side}", SLEEVE["sh"] * k, "body")
        bone(f"fore_{side}", SLEEVE["el"] * k, f"arm_{side}")
        bone(f"hand_{side}", SLEEVE["cuff"] * k, f"fore_{side}")
    springs = []

    def put(c, name):
        c.bone = m[name]
        m[name].cubes.append(c)

    def sleeve_side(c):
        x = c.center()[0]
        return "l" if x > 0 else "r"

    def near_sleeve(cc, which, side):
        sg = 1.0 if side == "l" else -1.0
        return np.linalg.norm(cc - SLEEVE[which] * np.array([sg, 1.0, 1.0]))

    strips = {"tail": [], "sash_rag": [], "mantle_rag": [], "fringe": [], "hatrag": []}
    mists = {}
    bombs = {}
    crow_cubes = []
    lantern = []
    for c in cubes:
        cc = np.array(c.center())
        part = getattr(c, "part", "body")
        mat = c.mat
        if mat in CROW_MATS:
            crow_cubes.append(c)
            continue
        if part.startswith("mist_"):
            mists.setdefault(part, []).append(c)
            continue
        if part.startswith("bomb_"):
            bombs.setdefault(part, []).append(c)
            continue
        if part == "head":
            put(c, "head")
            continue
        if part.startswith("crow"):
            crow_cubes.append(c)
            continue
        if mat == "tail":
            strips["tail"].append(c)
        elif mat == "sash_rag":
            strips["sash_rag"].append(c)
        elif mat == "mantle_rag":
            strips["mantle_rag"].append(c)
        elif mat == "fringe":
            strips["fringe"].append(c)
        elif mat in ("hat", "hatband"):
            if mat == "hat" and cc[1] < HAT_PIVOT[1] - 0.6 and 2 <= c.size[1] <= 6 and max(c.size[0], c.size[2]) <= 3                     and abs(cc[2]) > 12:
                strips["hatrag"].append(c)
            else:
                put(c, "hat")
        elif mat in ("chain", "lantern", "glass", "flame"):
            lantern.append(c)
        elif mat == "mist":
            # (a finger not routed by crowcoat_base: put on the hand)
            put(c, f"hand_{sleeve_side(c)}")
        elif mat in ("coat",) and abs(cc[0]) > 9.0:
            side = sleeve_side(c)
            put(c, f"arm_{side}" if near_sleeve(cc, "sh", side) + 0.01 < near_sleeve(cc, "cuff", side) else
                f"fore_{side}")
        elif mat == "cuff" or (abs(cc[0]) > 21.0 and mat in ("void", "straw")):
            put(c, f"hand_{sleeve_side(c)}")
        elif mat == "coat":
            put(c, "skirt" if cc[1] < WAIST_Y else "body")
        elif mat == "button":
            put(c, "skirt" if cc[1] < WAIST_Y - 0.5 else "body")
        elif mat == "sash":
            if max(c.size) >= 10:
                # the long sash, shoulder to hip: cut where it crosses the waist (top half on the body, the rest on
                # the skirt)
                top, bot, _f = _ends(c)
                share = (top[1] - WAIST_Y) / max(top[1] - bot[1], 1e-6)
                n_top = int(round(c.size[1] * share))
                n_top = min(max(n_top, 1), c.size[1] - 1)
                pieces = split_strip_at(c, n_top)
                put(pieces[0], "body")
                put(pieces[1], "skirt")
            else:
                knot = c
        else:
            put(c, "body")
    # The coat's front over his chest, split into two panels that can be torn open (the crow torrent)
    _coat_front(m, notes)
    # The sash's knot and its rags
    bone("sash_knot", np.array(knot.center()) + np.array([0.0, 1.5, 0.0]), "skirt")
    put(knot, "sash_knot")
    for k, c in enumerate(sorted(strips["sash_rag"], key=lambda c: c.center()[0])):
        _chain(m, c, f"sash_rag_{k}", "sash_knot", "sash_rag", 2, springs, put)
    # The gourd bombs tied on the rope bandolier, each on its own bone (pivot where its twine ties on), riding with
    # the part of the coat it hangs on (the lob hides the one he plucks)
    for name in sorted(bombs, key=lambda n: int(n.split("_")[1])):
        cs = bombs[name]
        ctr = np.array([c.center() for c in cs])
        top = max(float(c.center()[1]) + 0.5 * max(c.size) for c in cs)
        pivot = np.array([ctr[:, 0].mean(), top, ctr[:, 2].mean()])
        if np.linalg.norm(pivot - np.array(knot.center())) < 4.0:
            parent = "sash_knot"
        else:
            parent = "body" if pivot[1] >= WAIST_Y else "skirt"
            if parent == "body" and abs(pivot[0]) < FRONT_HALF_W and pivot[2] < -4.0:
                parent = "coat_l" if pivot[0] > 0 else "coat_r"   # (tied on the rope across a front panel)
        bone(name, pivot, parent)
        for c in cs:
            put(c, name)
    # The hem's tails: back (z > 3), front (z < -3), sides
    tails = strips["tail"]
    back = sorted([c for c in tails if c.center()[2] > 3.0 and abs(c.center()[0]) < 8.0], key=lambda c: c.center()[0])
    front = sorted([c for c in tails if c.center()[2] < -3.0 and abs(c.center()[0]) < 8.0],
                   key=lambda c: c.center()[0])
    sides = sorted([c for c in tails if c not in back and c not in front],
                   key=lambda c: (c.center()[0], c.center()[2]))
    k = 0
    for group, kind in ((back, "tail_back"), (front, "tail_front"), (sides, "tail_side")):
        for c in group:
            _top, _bot, _f = _ends(c)
            _chain(m, c, f"tail_{k}", "skirt", kind, _pieces_for(c.size[1]), springs, put)
            k += 1
    # The mantle's tatters (one piece each) and the fringes (one bone a side)
    mr = strips["mantle_rag"]
    mback = sorted([c for c in mr if c.center()[2] > 5.0], key=lambda c: c.center()[0])
    mside = sorted([c for c in mr if c not in mback], key=lambda c: (c.center()[0], c.center()[2]))
    for k, c in enumerate(mback + mside):
        _chain(m, c, f"mantle_rag_{k}", "body", "mantle_rag", 1, springs, put)
    for side in ("l", "r"):
        fr = [c for c in strips["fringe"] if sleeve_side(c) == side]
        if not fr:
            continue
        tops = [_ends(c)[0] for c in fr]
        piv = np.mean(tops, axis=0)
        bone(f"fringe_{side}", piv, "body")
        for c in fr:
            put(c, f"fringe_{side}")
        springs.append(Spring(f"fringe_{side}", "fringe", (0.0, -1.0, 0.0), 6.0))
    for side in ("l", "r"):
        hr = [c for c in strips["hatrag"] if sleeve_side(c) == side]
        if not hr:
            continue
        piv = np.mean([_ends(c)[0] for c in hr], axis=0)
        bone(f"hat_rag_{side}", piv, "hat")
        for c in hr:
            put(c, f"hat_rag_{side}")
        springs.append(Spring(f"hat_rag_{side}", "hat_rag", (0.0, -1.0, 0.0), 4.0))
    # The fingers of mist: two pieces each
    for part in sorted(mists):
        side = part[5]
        fcubes = sorted(mists[part], key=lambda c: c.order)
        segs = [c for c in fcubes if max(c.size) > 2.6 * min(c.size) or c.size[1] >= 3]
        half = max(1, len(fcubes) // 2)
        # the finger's first point: the first box's top end nearest the cuff
        cuff = SLEEVE["cuff"] * np.array([1.0 if side == "l" else -1.0, 1.0, 1.0])
        a0, b0, _f = _ends(fcubes[0])
        start = a0 if np.linalg.norm(a0 - cuff) < np.linalg.norm(b0 - cuff) else b0
        mid_box = fcubes[half]
        a1, b1, _f = _ends(mid_box)
        prev_c = np.array(fcubes[half - 1].center())
        mid = a1 if np.linalg.norm(a1 - prev_c) < np.linalg.norm(b1 - prev_c) else b1
        last = fcubes[-1]
        a2, b2, _f = _ends(last)
        tip = a2 if np.linalg.norm(a2 - mid) > np.linalg.norm(b2 - mid) else b2
        name = part.replace("mist_", "mist_")
        bone(f"{name}_a", start, f"hand_{side}")
        bone(f"{name}_b", mid, f"{name}_a")
        for c in fcubes[:half]:
            put(c, f"{name}_a")
        for c in fcubes[half:]:
            put(c, f"{name}_b")
        springs.append(Spring(f"{name}_a", "mist", mid - start, np.linalg.norm(mid - start), 0, name))
        springs.append(Spring(f"{name}_b", "mist", tip - mid, np.linalg.norm(tip - mid), 1, name))
        del segs
    # The lantern: chain top half, then the rest and the lantern
    bone("lantern_chain", LANTERN_TOP, "hand_l")
    bone("lantern", LANTERN_MID, "lantern_chain")
    for c in lantern:
        put(c, "lantern_chain" if c.mat == "chain" and c.center()[1] > LANTERN_MID[1] else "lantern")
    springs.append(Spring("lantern_chain", "lantern_chain", (0.0, -1.0, 0.0), LANTERN_TOP[1] - LANTERN_MID[1]))
    springs.append(Spring("lantern", "lantern", (0.0, -1.0, 0.0), LANTERN_MID[1] - 43.0, 1, "lantern_chain"))
    # Springs on the main parts (their targets keyed by the animations)
    springs.insert(0, Spring("skirt", "skirt", (0.0, -1.0, 0.0), 14.0))
    for side, sg in (("l", 1.0), ("r", -1.0)):
        k = np.array([sg, 1.0, 1.0])
        el, cuff = SLEEVE["el"] * k, SLEEVE["cuff"] * k
        springs.append(Spring(f"fore_{side}", "fore", cuff - el, float(np.linalg.norm(cuff - el))))
        springs.append(Spring(f"hand_{side}", "hand", cuff - el, 7.0))
    springs.append(Spring("hat", "hat", (0.0, 1.0, 0.0), 8.0))
    # The face's features on their own bones (brows, eyes and their glow, the mouth's corners and jaw)
    _face_rig(m, face, notes)
    # The crows
    crows = _rig_crows(m, crow_cubes, put, notes)
    # The gourd
    if with_gourd:
        bone("gourd", gourd_spot(), "hand_r")
        build_gourd(shapes.Shape(m, "gourd"), gourd_spot())
        # (and two more beside it, for lob3's handful of three: scaled to nothing but in lob3)
        for k, c in enumerate(gourd_cluster()[1:], start=1):
            bone(f"gourd_{k}", c, "hand_r")
            build_gourd(shapes.Shape(m, f"gourd_{k}"), c)
    # The scythe (trickmobs/scythe.py): in his right hand, its rag streamer on a little spring chain
    if with_scythe:
        from . import scythe as SC
        bone("scythe", SC.GRIP, "hand_r")
        SC.build(shapes.Shape(m, "scythe"))
        ra = SC.rag_anchor()
        bone("scythe_rag_0", ra, "scythe")
        tmp = geo.Model("tmp")
        tmp.bone("x", (0.0, 0.0, 0.0))
        a, b, c = SC.build_rag(shapes.Shape(tmp, "x"), shapes.Shape(tmp, "x"))
        bone("scythe_rag_1", b, "scythe_rag_0")
        SC.build_rag(shapes.Shape(m, "scythe_rag_0"), shapes.Shape(m, "scythe_rag_1"))
        springs.append(Spring("scythe_rag_0", "scythe_rag", b - a, np.linalg.norm(b - a), 0, "scythe_rag"))
        springs.append(Spring("scythe_rag_1", "scythe_rag", c - b, np.linalg.norm(c - b), 1, "scythe_rag"))
    # Parents before children (geo.Model keeps bones in creation order; children made after their parents)
    _check_sleeves(raw, notes)
    return m, Rig(m, face, _order(springs, m), crows, notes)


# ---------------------------------------------------------------- the coat's front panels (round 2: the crow torrent)

# His coat's front over the chest (the front slab of the upper coat's deep box, from the waist up to the collar) is two
# panels, `coat_l` and `coat_r` (children of `body`), each hinged at its outer front edge like a door: the torrent rips
# them open (rotation y; nothing else moves them, so at rest the coat is exactly as designed). Behind them a plate of
# the coat's dark inside (`void`), hidden at rest, shows where they part. What sits on a panel goes with it: its row of
# buttons, its lapel, its half of the collar's front band, the rope's stretch across it and the bomb tied there.
FRONT_DEPTH = 1          # units: each panel's thickness (the front slab of the box)
FRONT_HALF_W = 7.0       # units: each panel's width (the deep box is 14 wide)
FRONT_BONES = ("coat_l", "coat_r")


def _sub(c, x0, x1, y0, y1, z0, z1, mat=None, paint=True):
    """A piece of box c over its own (unturned) ranges, turned as c is (its rotation about its pivot), painted as the
    whole of c was (paint_as) unless paint is False."""
    piv = c.pivot if c.pivot else c.center()
    q = geo.Cube((x0, y0, z0), (x1 - x0, y1 - y0, z1 - z0), mat or c.mat, rotation=c.rotation, pivot=piv,
                 inflate=c.inflate, tag=c.tag)
    if paint:
        q.paint_as = getattr(c, "paint_as", None) or (c.center(), tuple(c.size))
    q.part = getattr(c, "part", "")
    return q


def _world(c, p):
    """A point in box c's own (unturned) frame, where it is in the model (Bedrock)."""
    piv = c.pivot if c.pivot else c.center()
    return rotate_point(np.asarray(p, dtype=float), np.asarray(piv, dtype=float), c.rotation or (0.0, 0.0, 0.0))


def _coat_front(m, notes):
    body = m["body"]
    deep = [c for c in body.cubes if c.mat == "coat" and tuple(c.size) == (14, 18, 12)]
    if not deep:
        for name in FRONT_BONES:
            m.bone(name, (0.0, 66.0, -6.0), parent="body")
        notes.append("coat front: the upper coat's deep box (14 x 18 x 12) isn't there: the panels are empty")
        return
    c = deep[0]
    ox, oy, oz = c.origin
    w, h, d = c.size
    # which of its own z ends faces the front (-z in the model)
    mid = np.array([ox + w / 2.0, oy + h / 2.0, oz + d / 2.0])
    front_low = _world(c, mid - np.array([0.0, 0.0, d / 2.0]))[2] < _world(c, mid + np.array([0.0, 0.0, d / 2.0]))[2]
    if front_low:
        zf = (oz, oz + FRONT_DEPTH)
        zv = (oz + FRONT_DEPTH, oz + 2 * FRONT_DEPTH)
        zr = (oz + 2 * FRONT_DEPTH, oz + d)
        z_face = oz
    else:
        zf = (oz + d - FRONT_DEPTH, oz + d)
        zv = (oz + d - 2 * FRONT_DEPTH, oz + d - FRONT_DEPTH)
        zr = (oz, oz + d - 2 * FRONT_DEPTH)
        z_face = oz + d
    xm = ox + w / 2.0
    body.cubes.remove(c)
    c.bone = None
    rest = _sub(c, ox, ox + w, oy, oy + h, zr[0], zr[1])
    void = _sub(c, ox, ox + w, oy, oy + h, zv[0], zv[1], mat="void", paint=False)
    for q in (rest, void):
        q.bone = body
        body.cubes.append(q)
    for x0, x1 in ((ox, xm), (xm, ox + w)):
        q = _sub(c, x0, x1, oy, oy + h, zf[0], zf[1])
        xa = _world(c, (x0, oy + h / 2.0, z_face))
        xb = _world(c, (x1, oy + h / 2.0, z_face))
        side = "coat_l" if xa[0] + xb[0] > 0 else "coat_r"
        # its hinge: its outer front edge, half way up
        hinge = max((xa, xb), key=lambda v: v[0]) if side == "coat_l" else min((xa, xb), key=lambda v: v[0])
        m.bone(side, tuple(float(v) for v in hinge), parent="body")
        q.bone = m[side]
        m[side].cubes.append(q)
    # what sits on the panels
    front_z = float(_world(c, (xm, oy + h / 2.0, z_face))[2])
    top_y = float(max(_world(c, (xm, oy + h, z_face))[1], _world(c, (xm, oy, z_face))[1]))
    for b in list(body.cubes):
        if b in (rest, void):
            continue
        cc = np.array(b.center())
        if b.rotation:
            cc = _world(b, cc)            # (a turned box: where it's drawn)
        tag = getattr(b, "tag", None)
        on_front = (b.mat in ("button", "innerglow") and abs(cc[0]) < FRONT_HALF_W and cc[2] < front_z + 2.0
                    and cc[1] < top_y + 1.0) or \
                   (b.mat == "coat" and tag in ("flap", "brass") and abs(cc[0]) < FRONT_HALF_W and cc[2] < front_z + 1.0) or \
                   (b.mat == "collar" and tag in ("flap", "band") and cc[2] < -2.0)
        if on_front:
            _move(m, b, "coat_l" if cc[0] > 0 else "coat_r")
    # the rope's stretch over the chest (sash, on body): cut where it crosses the middle, each part on its panel
    for b in [b for b in body.cubes if b.mat == "sash"]:
        top, bot, _f = _ends(b)
        if (top[0] > 0) == (bot[0] > 0):
            _move(m, b, "coat_l" if top[0] > 0 else "coat_r")
            continue
        share = top[0] / (top[0] - bot[0])
        n_top = min(max(int(round(b.size[1] * share)), 1), b.size[1] - 1)
        a, z = split_strip_at(b, n_top)
        body.cubes.remove(b)
        b.bone = None
        for q, end in ((a, top), (z, bot)):
            name = "coat_l" if end[0] > 0 else "coat_r"
            q.bone = m[name]
            m[name].cubes.append(q)


def split_strip_at(c, n_top):
    """A long box cut in two, its top piece n_top units long. [top piece, bottom piece]."""
    full = c.size[1]
    ox, oy, oz = c.origin
    w, h, d = c.size
    _top, _bot, flipped = _ends(c)
    piv = c.pivot if c.pivot else c.center()
    if not flipped:
        rng = [(oy, oy + n_top), (oy + n_top, oy + full)]
    else:
        rng = [(oy + full - n_top, oy + full), (oy, oy + full - n_top)]
    out = []
    for y0, y1 in rng:
        p = geo.Cube((ox, y0, oz), (w, y1 - y0, d), c.mat, rotation=c.rotation, pivot=piv, inflate=c.inflate,
                     tag=c.tag)
        p.paint_as = getattr(c, "paint_as", None) or (c.center(), tuple(c.size))
        p.part = getattr(c, "part", "")
        out.append(p)
    return out


def _chain(m, c, name, parent, kind, n, springs, put):
    """A strip cut into n pieces, each on its own bone: name_0 (on `parent`), name_1, ... (or just `name` for one)."""
    pieces = split_strip(c, n) if n > 1 else [(c, _ends(c)[0])]
    _top, bot, _f = _ends(c)
    names = [name] if n == 1 else [f"{name}_{j}" for j in range(n)]
    up = parent
    for j, ((piece, joint), bn) in enumerate(zip(pieces, names)):
        m.bone(bn, tuple(float(v) for v in joint), parent=up)
        put(piece, bn)
        nxt = pieces[j + 1][1] if j + 1 < len(pieces) else bot
        springs.append(Spring(bn, kind, nxt - joint, np.linalg.norm(nxt - joint), j, name))
        up = bn


def _order(springs, m):
    idx = {b.name: i for i, b in enumerate(m.bones)}
    return sorted(springs, key=lambda s: idx[s.bone])


def _check_sleeves(raw, notes):
    """The sleeve points this rig assumes match the design's sleeve boxes (else the arms would bend in the wrong
    place: a note in the build's output)."""
    sl = [c for c in raw["build"].cubes if c.mat == "coat" and abs(c.center()[0]) > 9.0]
    for side, sg in (("l", 1.0), ("r", -1.0)):
        mine = [np.array(c.center()) for c in sl if c.center()[0] * sg > 0]
        if not mine:
            notes.append(f"no {side} sleeve boxes found")
            continue
        mids = [(SLEEVE["sh"] + SLEEVE["el"]) / 2.0, (SLEEVE["el"] + SLEEVE["cuff"]) / 2.0]
        for mid in mids:
            mid = mid * np.array([sg, 1.0, 1.0])
            if min(np.linalg.norm(p - mid) for p in mine) > 1.5:
                notes.append(f"the {side} sleeve's boxes don't match rig.SLEEVE (update it)")


# ---------------------------------------------------------------- the face rig

# The face's bones (all under head; trickmobs/face.py keys them). Every painted feature is a thin plate on the sack's
# front at its own depth (the face module's `proud`), so a feature moved in the face's plane (turned about z, slid in x
# and y, scaled in x and y) stays on the sack and never shares a plane with another.
FACE_BONES = ("brow_l", "brow_r", "eye_l", "eye_r", "glow_l", "glow_r", "mouth_l", "mouth_r", "jaw", "jaw_l", "jaw_r")
EYE_PIVOT_DOWN = 0.6        # units under an eye smear's middle (along its slant) its bone's pivot sits: the lids
                            # close mostly from above, its lower edge hardly rising (the tears under it stay joined)
MOUTH_PIVOT_SHARE = 0.85    # where a corner turns: this share of the way out to the joint between the lips' corner
                            # piece and the next (inside the joint, so the red's corner piece, which reaches further
                            # in, hardly swings at its inner end)
INSIDE_PROUD = -0.08        # the mouth's dark inside: a little *behind* the zref plane (the sack's front over the
                            # middle of the face, y 84-89), well in front of the sack under it (its slice at the mouth
                            # stands 0.5 back): hidden behind the lips at rest, showing only where they part (the
                            # lips and the sack's front over the face are crowded with depths the flicker fix uses)
INSIDE_STEP = -0.08         # each piece further back than the last (they overlap where the lips bend: never one plane;
                            # the flicker fix's PLANE_TOL is 0.064 units)
INSIDE_SLIDE = 0.1          # ...each slid this far along its lip towards the mouth's middle (box sizes are whole
                            # units: its end faces never share a plane with its lip's; the inner end hides under the
                            # next piece of lips, the outer falls a hair short of its lip's end)
INSIDE_OVERLAP = 0.2        # ...reaching this far down behind the lower lip (and 2 units in all, up behind the upper)
LOWER_TEETH = (-2.0, -0.75, 0.75, 2.0)     # the lower teeth's x: between the upper ones, near the middle
LOWER_TOOTH_PROUD = 0.70    # behind the red band (0.80) at rest, in front of the lips and the dark inside; 1 unit
                            # deep (2 deep, its back face would lie on the red's middle piece's)
LOWER_TOOTH_RISE = 0.2      # their middle this far over the lips' middle line (rooted 0.3 into the lower lip)


def _rz(c):
    return float((c.rotation or (0.0, 0.0, 0.0))[2])


def _front(cs):
    return float(min(c.origin[2] for c in cs))


def _move(m, c, name):
    c.bone.cubes.remove(c)
    c.bone = m[name]
    m[name].cubes.append(c)


def _unturn(c, pivot, deg):
    """Re-expresses a box (turned only about z) for a bone whose rest rotation turns it `deg` about z round `pivot`, so
    it's drawn exactly where it was (Bedrock geometry is given with every rotation zero)."""
    if abs(deg) < 1e-9:
        return
    pc = np.array(c.pivot if c.pivot else c.center(), dtype=float)
    pc2 = rotate_point(pc, np.asarray(pivot, dtype=float), (0.0, 0.0, -deg))
    r = _rz(c) - deg
    c.origin = tuple(float(c.origin[i] + pc2[i] - pc[i]) for i in range(3))
    c.rotation = (0.0, 0.0, r) if abs(r) > 1e-6 else None
    c.pivot = tuple(float(v) for v in pc2) if c.rotation else None


def _split_halves(c):
    """A lips piece (a band turned about z, its width along its own x) cut along its length into two halves of equal
    width: (upper, lower, upper_is_high_x). Each is painted as the whole piece (paint_as)."""
    ox, oy, oz = c.origin
    w, h, d = c.size
    piv = c.pivot if c.pivot else c.center()
    out = []
    for x0 in (ox, ox + w / 2.0):
        q = geo.Cube((x0, oy, oz), (w / 2.0, h, d), c.mat, rotation=c.rotation, pivot=piv, inflate=c.inflate,
                     tag=c.tag)
        q.paint_as = (c.center(), tuple(c.size))
        q.part = getattr(c, "part", "")
        out.append(q)
    rot = c.rotation or (0.0, 0.0, 0.0)
    ya = rotate_point(np.array(out[0].center()), np.asarray(piv), rot)[1]
    yb = rotate_point(np.array(out[1].center()), np.asarray(piv), rot)[1]
    return (out[1], out[0], True) if yb > ya else (out[0], out[1], False)


def _inside_band(lo, high, z_front, mat):
    """The mouth's dark inside over a lower lip half `lo`: the same turn and length, 2 wide, reaching INSIDE_OVERLAP
    down behind the lower lip and the rest up behind the upper (the upper half is on lo's high-x side if `high`)."""
    ox, oy, oz = lo.origin
    w, h, d = lo.size
    split = ox + w if high else ox             # (the cut between the halves, in the box's own x)
    x0 = split - INSIDE_OVERLAP if high else split - (2.0 - INSIDE_OVERLAP)
    piv = lo.pivot if lo.pivot else lo.center()
    rot = lo.rotation or (0.0, 0.0, 0.0)
    ctr = np.array(lo.center())
    inward = abs(rotate_point(ctr + np.array([0.0, 1.0, 0.0]), np.asarray(piv), rot)[0]) <         abs(rotate_point(ctr, np.asarray(piv), rot)[0])
    dy = INSIDE_SLIDE if inward else -INSIDE_SLIDE
    q = geo.Cube((x0, oy + dy, z_front), (2.0, h, 2.0), mat, rotation=lo.rotation, pivot=piv, inflate=0.0,
                 tag=lo.tag)
    q.part = "head"
    return q


def _line_y(cs, x):
    """The height at x of the line through a row of strip pieces (their middle lines' ends)."""
    pts = []
    for c in cs:
        a, b, _f = _ends(c)
        pts += [a, b]
    pts = sorted(pts, key=lambda q: q[0])
    xs = np.array([q[0] for q in pts])
    ys = np.array([q[1] for q in pts])
    return float(np.interp(x, xs, ys))


def _face_rig(m, face, notes):
    """
    The face's painted features onto their own bones (FACE_BONES), drawn at rest exactly as the face module drew them
    (but for the lower teeth and the mouth's dark inside, added hidden behind the red and the lips). Works from the
    face's materials: `kohl` (its smears and brows), its glowing material (the eyes), `lips`, `redmouth`, `teeth`;
    whatever it doesn't find stays on head (the bones are made anyway, so no animation depends on which face).
    """
    head = m["head"]
    cubes = list(head.cubes)
    eye_y = getattr(face, "EYE_Y", None)
    mats = face.materials()
    glowing = {name for name in {c.mat for c in cubes} if name in mats and glow_share(mats[name]) > 0.5}
    glows = [c for c in cubes if c.mat in glowing and int(np.prod(c.size)) <= 64]
    kohl = [c for c in cubes if c.mat == "kohl"]
    # --- the eyes: each one's smear (a wide kohl plate level with the eye) and its glow
    for side, sg in (("l", 1.0), ("r", -1.0)):
        mine_g = [c for c in glows if c.center()[0] * sg > 0]
        smear = [c for c in kohl if c.center()[0] * sg > 0 and eye_y is not None and abs(c.center()[1] - eye_y) < 0.9
                 and max(c.size[0], c.size[1]) >= 4]
        ref = smear[0] if smear else (mine_g[0] if mine_g else None)
        if ref is None:
            m.bone(f"eye_{side}", (sg * 3.0, NECK[1] + 10.0, -7.0), parent="head")
            m.bone(f"glow_{side}", (sg * 3.0, NECK[1] + 10.0, -7.0), parent=f"eye_{side}")
            notes.append(f"face rig: no {side} eye found (its bones are empty)")
            continue
        deg = _rz(ref)
        ctr = np.array(ref.center())
        piv = rotate_point(ctr + np.array([0.0, -EYE_PIVOT_DOWN, 0.0]), ctr, (0.0, 0.0, deg))
        piv[2] = _front(smear + mine_g)
        m.bone(f"eye_{side}", tuple(float(v) for v in piv), rotation=(0.0, 0.0, deg), parent="head")
        gpiv = np.mean([c.center() for c in mine_g], axis=0) if mine_g else piv.copy()
        if mine_g:
            gpiv[2] = _front(mine_g)
        gpiv = rotate_point(gpiv, piv, (0.0, 0.0, -deg))
        m.bone(f"glow_{side}", tuple(float(v) for v in gpiv), parent=f"eye_{side}")
        for c in smear:
            _move(m, c, f"eye_{side}")
            _unturn(c, piv, deg)
        for c in mine_g:
            _move(m, c, f"glow_{side}")
            _unturn(c, piv, deg)
    # --- the brows: the kohl lines over the eyes (the smears' painted flicks, just over their outer corners, stay)
    for side, sg in (("l", 1.0), ("r", -1.0)):
        brow = [c for c in kohl if c.center()[0] * sg > 0 and eye_y is not None and c.center()[1] > eye_y + 1.5
                and c.bone is head]
        if brow:
            piv = np.mean([c.center() for c in brow], axis=0)
            piv[2] = _front(brow)
        else:
            piv = np.array([sg * 3.0, NECK[1] + 13.0, -7.0])
        m.bone(f"brow_{side}", tuple(float(v) for v in piv), parent="head")
        for c in brow:
            _move(m, c, f"brow_{side}")
    # --- the mouth
    lips = sorted([c for c in cubes if c.mat == "lips"], key=lambda c: c.center()[0])
    reds = sorted([c for c in cubes if c.mat == "redmouth"], key=lambda c: c.center()[0])
    teeth = [c for c in cubes if c.mat == "teeth"]
    if len(lips) < 3:
        for name, parent in (("mouth_l", "head"), ("mouth_r", "head"), ("jaw", "head"), ("jaw_l", "jaw"),
                             ("jaw_r", "jaw")):
            m.bone(name, (0.0, NECK[1] + 3.0, -7.0), parent=parent)
        notes.append("face rig: no leer of lips found (the mouth's bones are empty)")
        return
    corner = {"r": lips[0], "l": lips[-1]}
    nxt = {"r": lips[1], "l": lips[-2]}
    z_lips = _front(lips + reds + teeth)
    jx = {s_: MOUTH_PIVOT_SHARE * 0.5 * (corner[s_].center()[0] + nxt[s_].center()[0]) for s_ in ("l", "r")}
    jpiv = {s_: np.array([jx[s_], _line_y(lips, jx[s_]), z_lips]) for s_ in ("l", "r")}
    mid = np.array([0.0, _line_y(lips, 0.0), z_lips])
    m.bone("mouth_l", tuple(float(v) for v in jpiv["l"]), parent="head")
    m.bone("mouth_r", tuple(float(v) for v in jpiv["r"]), parent="head")
    m.bone("jaw", tuple(float(v) for v in mid), parent="head")
    m.bone("jaw_l", tuple(float(v) for v in jpiv["l"]), parent="jaw")
    m.bone("jaw_r", tuple(float(v) for v in jpiv["r"]), parent="jaw")
    # where the face module measured the mouth's depths from (its `zref`)
    zg = None
    if hasattr(face, "grin_y") and hasattr(face, "GRIN_HALF") and hasattr(face, "base"):
        from trickkit import tparts as P
        gh = face.GRIN_HALF
        zg = P.front_over(face.base.HEAD_C, face.HEAD_R, -gh - 1.5, gh + 1.5, face.grin_y(0.0) - 2.0,
                          face.grin_y(gh) + 2.0, slices=getattr(face, "SLICES", None),
                          cross=getattr(face, "CROSS", 0.62))
    if zg is None:
        zg = _front(teeth) + 0.98 if teeth else z_lips + 0.3
    inside_mat = "redmouth" if "redmouth" in mats else lips[0].mat
    for i, c in enumerate(lips):
        side = "l" if c is corner["l"] else ("r" if c is corner["r"] else None)
        up, lo, high = _split_halves(c)
        head.cubes.remove(c)
        c.bone = None
        up_bone = f"mouth_{side}" if side else "head"
        lo_bone = f"jaw_{side}" if side else "jaw"
        band = _inside_band(lo, high, zg - INSIDE_PROUD - INSIDE_STEP * i, inside_mat)
        for q, bn in ((up, up_bone), (lo, lo_bone), (band, lo_bone)):
            q.bone = m[bn]
            m[bn].cubes.append(q)
    if len(reds) > 1:
        _move(m, reds[0], "mouth_r")
        _move(m, reds[-1], "mouth_l")
    for c in teeth:
        x = c.center()[0]
        if x > jx["l"]:
            _move(m, c, "mouth_l")
        elif x < jx["r"]:
            _move(m, c, "mouth_r")
    # the lower teeth: rooted on the lower lip's top edge, between the upper teeth, hidden behind the red at rest
    if teeth:
        sj = shapes.Shape(m, "jaw")
        for x in LOWER_TEETH:
            y = _line_y(lips, x) + LOWER_TOOTH_RISE
            c = sj.box((x, y, zg - LOWER_TOOTH_PROUD + 0.5), (1, 1, 1), teeth[0].mat)
            c.part = "head"


_GLOW_CACHE = {}


def glow_share(painter):
    """How much of a box of this material glows (0..1), from a test box painted with it."""
    key = id(painter)
    if key in _GLOW_CACHE:
        return _GLOW_CACHE[key]
    from rimekit import texture
    t = geo.Model("probe")
    b = t.bone("b", (0.0, 0.0, 0.0))
    b.add_abs((0.0, 0.0, 0.0), (4, 4, 4), "x")
    t.pack_uv(64)
    tex = texture.bake(t, {"x": painter})
    seen = (tex["base"][..., 3] >= 26) | (tex["ice"][..., 3] >= 26)
    lit = (tex["glow"][..., 3] >= 26) | (tex["iceglow"][..., 3] >= 26)
    share = float(lit.sum()) / max(1, int(seen.sum()))
    _GLOW_CACHE[key] = share
    return share


# ---------------------------------------------------------------- the crows


def _rig_crows(m, crow_cubes, put, notes):
    """
    The perched crows. With crowkit (each crow built by crowkit.crow with prefix "crow_<i>_", its boxes tagged with
    their parts) every crow gets crowkit.crow_bones; without it (the old crows of tparts.crow), each crow is one bone.
    """
    from trickdesigns import crowcoat_base as base
    perches = getattr(base, "PERCHES", None)
    crows = []
    try:
        from trickkit import crowkit
    except ImportError:
        crowkit = None
    tagged = {}
    for c in crow_cubes:
        part = getattr(c, "part", "")
        if part.startswith("crow_"):
            tagged.setdefault(part, []).append(c)
    if perches and crowkit is not None and tagged:
        for i, perch in enumerate(perches):
            at, yaw, pose, sits_on = perch[:4]
            prefix = f"crow_{i}"
            sits = sits_on if sits_on in m.by_name else _bone_under(m, np.asarray(at, dtype=float))
            if sits_on not in m.by_name:
                notes.append(f"crow {i} sits on '{sits_on}', not a bone: put on {sits}")
            defs = crowkit.crow_bones(prefix, at, yaw, sits, pose=pose)
            parts = {}
            for name, pivot, parent in defs:
                m.bone(name, tuple(float(v) for v in pivot), parent=parent)
                parts["root" if name == prefix else name[len(prefix) + 1:]] = name
            for part, cs in tagged.items():
                if part != prefix and not part.startswith(prefix + "_"):
                    continue
                bn = part if part in m.by_name else prefix
                for c in cs:
                    put(c, bn)
            cr = Crow(i, prefix, parts, at, yaw, sits)
            cr.pose = pose
            cr.kit = crowkit
            crows.append(cr)
        rest = [c for c in crow_cubes if c.bone is None or c.bone.name == "build"]
        for c in rest:
            notes.append(f"a crow box ({c.mat}, part {getattr(c, 'part', '')}) belongs to no perch: on the body")
            put(c, "body")
        return crows
    notes.append("crowkit's flock isn't there yet: each crow is one bone (crow_<i>) with no head, wings or tail")
    groups = _crow_clusters(crow_cubes)
    groups.sort(key=lambda g: (-np.mean([c.center()[1] for c in g]), np.mean([c.center()[0] for c in g])))
    for i, g in enumerate(groups):
        pts = np.array([c.center() for c in g])
        low = min(c.origin[1] for c in g)
        feet = np.array([pts[:, 0].mean(), low, pts[:, 2].mean()])
        sits = _bone_under(m, feet)
        name = f"crow_{i}"
        m.bone(name, tuple(float(v) for v in feet), parent=sits)
        for c in g:
            put(c, name)
        # which way it faces: from its body's middle towards its beak
        beak = [c for c in g if c.mat == "beak" and c.size[1] >= 2]
        yaw = 0.0
        if beak:
            d = np.array(beak[0].center()) - pts.mean(axis=0)
            yaw = math.degrees(math.atan2(d[0], -d[2]))
        crows.append(Crow(i, name, {"root": name}, feet, yaw, sits))
    return crows


def _bone_under(m, p):
    """The bone whose boxes are nearest under a point (what a crow's feet stand on)."""
    best, far = "body", 1e9
    for b in m.bones:
        if b.name.startswith(("crow", "build")) or not b.cubes:
            continue
        for c in b.cubes:
            cc = np.array(c.center())
            half = np.array(c.size) / 2.0 + 1.0
            if c.rotation:
                half = half + 2.0
            d = np.abs(p - cc) - half
            gap = float(np.linalg.norm(np.maximum(d, 0.0)))
            if gap < far:
                far, best = gap, b.name
    return best


# ---------------------------------------------------------------- the gourd


def gourd_spot():
    """Where the gourd sits at rest: cupped in the right sleeve's mist fingers, a little below its cuff."""
    sg = -1.0
    el = SLEEVE["el"] * np.array([sg, 1.0, 1.0])
    cuff = SLEEVE["cuff"] * np.array([sg, 1.0, 1.0])
    d = (cuff - el) / np.linalg.norm(cuff - el)
    return cuff + d * 7.5 + np.array([0.0, -4.5, 0.0])


CLUSTER_GAP = 6.9        # units between the middles of lob3's three gourds in his hand (they're 0.82 of full size)


def gourd_cluster():
    """lob3's three gourds in the right sleeve's fingers: `gourd` where lob's sits, `gourd_1` and `gourd_2` heaped on
    it, either side, towards the palm (a pyramid of three)."""
    sg = -1.0
    el = SLEEVE["el"] * np.array([sg, 1.0, 1.0])
    cuff = SLEEVE["cuff"] * np.array([sg, 1.0, 1.0])
    d = (cuff - el) / np.linalg.norm(cuff - el)
    u1 = np.cross(d, np.array([0.0, 1.0, 0.0]))
    u1 = u1 / np.linalg.norm(u1)
    u2 = np.cross(u1, d)
    c0 = gourd_spot()
    return [c0, c0 + CLUSTER_GAP * (0.5 * u1 + 0.866 * u2), c0 + CLUSTER_GAP * (-0.5 * u1 + 0.866 * u2)]


def build_gourd(s, c):
    """A rotten gourd about half a block across: ribbed rind, mould, glowing cracks, a curled dead stem."""
    c = np.asarray(c, dtype=float)
    rx, ry, rz = GOURD_RADII
    s.blob(c, (rx, ry, rz), "gourd_rind", slices=3)
    # its ribs, a little proud of the rind at its widest
    for k in range(6):
        a = 2.0 * math.pi * (k + 0.5) / 6.0
        out = np.array([math.sin(a), 0.0, math.cos(a)])
        p = c + out * (rx - 0.35)
        s.seg(p + np.array([0.0, ry * 0.62, 0.0]), p - np.array([0.0, ry * 0.62, 0.0]), 1, 1, "gourd_rib",
              side=np.cross(out, [0.0, 1.0, 0.0]))
    # a crack of poison light down one side, and the stem
    s.seg(c + np.array([1.2, 2.2, -rz + 0.2]), c + np.array([-0.8, -1.8, -rz + 0.5]), 1, 1, "gourd_glow",
          side=(1.0, 0.0, 0.0))
    top = c + np.array([0.0, ry + 0.2, 0.0])
    s.seg(top - np.array([0.0, 1.0, 0.0]), top + np.array([0.5, 2.2, 0.3]), 2, 2, "gourd_stem")
    s.seg(top + np.array([0.5, 2.0, 0.3]), top + np.array([2.0, 2.6, 0.8]), 1, 1, "gourd_stem")


def gourd_materials():
    from trickkit import tmats as T
    from rimekit.mats import _factory, _out, _outline, _shade, _speck
    from kit import noise
    from kit.paint import pick, rgba

    @_factory(True)
    def rind(pal, spot_pal, ribs=6, seed=6101):
        def paint(tx):
            Q = tx.Pw
            ang = np.arctan2(Q[:, 0], Q[:, 2])
            groove = np.cos(ang * ribs)
            k = 2.7 + groove * 0.8 + (noise.fbm(Q, 1.6, 2, seed) - 0.5) * 1.2 + _shade(tx) * 0.6
            col = pick(pal, k)
            id1, _id2, border, f1, _c = noise.voronoi(Q, 3.5, seed + 1)
            spot = (noise.hash_ids(id1, id1, seed + 2) < 0.35) & (f1 < 1.0)
            col = np.where(spot[:, None], pick(spot_pal, 2.4 + (_speck(Q, seed + 3) - 0.5) * 1.4), col)
            crack = border < 0.35
            col = np.where(crack[:, None], pick(T.MOUTH, 1.0), col)
            glow = np.zeros((tx.n, 4))
            hot = crack & (noise.hash_ids(id1, id1, seed + 4) < 0.55)
            glow[hot] = rgba(pick(T.TOXIC, np.full(int(hot.sum()), 2.5)), 230.0)
            col = _outline(tx, col, 0.08)
            return _out(tx, col, None, glow)
        return paint

    return {
        "gourd_rind": rind(T.GOURD, T.MOLD_PALE),
        "gourd_rib": T.solid(T.GOURD, seed=6103, idx=1.6),
        "gourd_glow": T.glowing(T.TOXIC, seed=6105, base_pal=T.MOUTH),
        "gourd_stem": T.rotwood(seed=6107),
    }


def gourd_model():
    """The gourd alone, for the thrown projectile: one bone `gourd` at its middle, its bottom on y 0."""
    m = geo.Model("dross_rot_gourd")
    ry = GOURD_RADII[1]
    c = np.array([0.0, ry + 0.5, 0.0])
    m.bone("gourd", tuple(c), parent=None)
    build_gourd(shapes.Shape(m, "gourd"), c)
    return m


# ---------------------------------------------------------------- painting


def materials(rig_or_face):
    """Every material the rigged boss uses: its face module's (the coat's and the head's) and the gourd's."""
    face = getattr(rig_or_face, "face", rig_or_face)
    mats = face.materials()
    mats.update(gourd_materials())
    from . import scythe as SC
    mats.update(SC.materials())
    return mats


def bake_textures(m, mats):
    """
    rimekit.texture.bake, except that each piece of a cut strip is painted as the strip it was part of (its ragged hem
    only at the strip's real bottom, its folds and bevels as before): the painters read a box's middle and size, so
    for the painting they're the whole strip's.
    """
    from kit import paint
    from rimekit import texture
    tm = paint.TexelMap(m)
    saved = []
    for c in tm.cubes:
        whole = getattr(c, "paint_as", None)
        if whole is None:
            continue
        saved.append((c, c.size))
        centre, size = whole
        c.size = tuple(size)
        c.center = (lambda cc=tuple(centre): cc)
    try:
        orig_map = paint.TexelMap
        paint.TexelMap = lambda _m: tm          # (texture.bake makes its own map: hand it this one)
        try:
            tex = texture.bake(m, mats)
        finally:
            paint.TexelMap = orig_map
    finally:
        for c, size in saved:
            c.size = size
            del c.center
    return tex
