"""
The Plague Crow: one crow, the same look and size on the Lord of the Flock (perched on his coat, hat and sleeves) and as
a mob of its own (`dross:plague_crow`, tools/trickster/crowmob.py). The user, November 28, 2026: "the same size as the
Plague Rat ... not the Ravager size", "an amazing model design and animation", "the crows on him the same size". When
the boss sends his crows each one leaves from exactly where it sat, so the perched crows and the mob are one model.

About 10.5 units (0.65 blocks) from beak tip to tail tip, about 21 across its spread wings. Bedrock units (16 a block):
y up, the feet on y = 0 of the crow's own frame, its FRONT is -z, its own LEFT +x (kit/geo.py).

A corvid's profile, made to read at this size: a heavy bill (upper and lower mandible, nasal bristles over its base),
a round head with a flat crown and a glowing dark red eye, shaggy hackles at the
throat, layered folded wings (coverts over secondaries, the primaries crossing over the tail) that open into a real
wing (a row of separate secondaries, five fingered primaries), a tail of five separate feathers that fans, scaly black
legs and toes that grip. Glossy black with an oily green-purple sheen; a ragged primary and a tail feather gone tatty:
a plague crow. (Blightwood's crows have oily green eyes: `materials(eyes="oily")`.)

The crow is a little skeleton (BONES: part, pivot, parent, design turn), built by forward kinematics from a pose:
  crow(s, at, yaw, pose="perched", prefix=None, rig="simple")
      draws one crow with its feet at `at` (a point in s's frame), facing `yaw` degrees (0 = the model's front, -z;
      positive turns its beak towards the model's own left, +x: tparts.facing's convention). `pose` names a pose in
      POSES (or is a dict {part: (x, y, z) degrees}, see below). With a `prefix` every part is drawn on
      s.part(f"{prefix}_{bone}") (bones of the `rig`, below); without one, straight on `s` (a frozen statue).
  crow_bones(prefix, at, yaw, parent, pose="perched", rig="simple")
      [(bone name, pivot (s's frame), parent bone name)], parents first, for the same crow: the root bone is named
      exactly `prefix` (at its feet) under `parent`. Make these bones, then call crow(...) with the same prefix.
  crow_euler(part, turn, yaw=0.0, pose="perched", rig="simple")
      the Bedrock animation angles (x, y, z) that turn that bone of a crow built with that yaw and pose by `turn`
      (x, y, z degrees about the part's OWN axes, below), whatever way the crow faces: the boss's animator moves each
      perched crow in its own frame with this ("turn the head 30 degrees to its left": crow_euler("head", (0, 30, 0),
      yaw)).
  perch_point(at, yaw, pose)   the root (feet) point, for the game (it is `at`)

The rigs:
  "simple"  the perched crows' bones (the boss): {p}, {p}_body, {p}_head, {p}_beak, {p}_wing_l, {p}_wing_r, {p}_tail,
            {p}_legs. The hackles ride on the head, the primaries and hand on the wings, the tail feathers on the tail,
            both legs and feet on {p}_legs.
  "full"    the mob's: also {p}_ruff (the hackles), {p}_hand_l/_r (the wrists), {p}_prim_l0.._l4/_r0.._r4 (each
            primary), {p}_tail_0.._4 (each tail feather), {p}_leg_l/_r (hips) and {p}_foot_l/_r (ankles) in place of
            {p}_legs.

Each part's own axes ("canonical frame"): x its own left, y up, z back, as the crow stands perched (the body's are
tilted with it, 30 degrees nose-up; a wing's are its SPREAD frame: x out along the span, y the upper surface, z back
along the chord, so a folded wing is its spread layout turned by its design turn, and spreading it is a turn about its
shoulder). A pose dict {part: (x, y, z)} turns parts about their own axes (the turn is Rz Ry Rx: x first), on top of
their design turn; for a wing {"wing_l": ...} the angles turn the FOLDED wing.
"""
import math

import numpy as np

from kit import geo
from rimekit.shapes import v3

THETA = 20.0               # degrees: the perched body's nose-up tilt
FLIP = np.diag([-1.0, 1.0, 1.0])


# ---------------------------------------------------------------- rotation helpers (Bedrock space: x left, y up, z back)


def rot(axis, deg):
    """A 3x3 right-handed turn of `deg` degrees about `axis` (Bedrock space)."""
    a = np.asarray(axis, dtype=float)
    a = a / np.linalg.norm(a)
    return geo.axis_angle(a, math.radians(deg))


def turn(x=0.0, y=0.0, z=0.0):
    """A turn about the part's own x, then y, then z (degrees): Rz @ Ry @ Rx."""
    return rot((0, 0, 1), z) @ rot((0, 1, 0), y) @ rot((1, 0, 0), x)


def euler(R, prev=None):
    """The Bedrock angles (degrees) GeckoLib turns a bone or a cube by for the Bedrock-space turn R."""
    e = geo.euler_bedrock(FLIP @ R @ FLIP, prev)
    return tuple(float(v) for v in e)


def yaw_turn(yaw_deg):
    """The turn that faces the crow `yaw_deg` (tparts.facing: positive brings its beak towards +x)."""
    return rot((0, 1, 0), -yaw_deg)


def as_turn(t):
    if t is None:
        return np.eye(3)
    t = np.asarray(t, dtype=float)
    if t.shape == (3, 3):
        return t
    return turn(*t)


def mirror(R):
    """A turn seen in the mirror (the crow's right side from its left)."""
    return FLIP @ R @ FLIP


# ---------------------------------------------------------------- the skeleton
#
# Each bone: (name, parent, pivot in the parent's canonical frame (from the parent's pivot), design turn in the parent's
# canonical frame). The right side's bones are the left's in the mirror. The perched pose is every bone at its design
# turn; poses and animations turn bones on top of it.

WING_FOLD = rot((0, 0, 1), -84.0) @ rot((0, 1, 0), -THETA)   # the inner wing rolled down along the body's side (span
                                            # straight down, chord straight back), its lower edge a little off the belly
HAND_FOLD = rot((0, 1, 0), -75.0) @ rot((0, 0, 1), -8.0)   # the hand folded back at the wrist, in the wing's plane
                                            # (primaries back, rising a little towards the tail, their tips drawn in
                                            # over the rump)
PRIM_FOLD = (0.0, -3.0, -6.0, -9.0, -12.0)  # each primary's angle back in the folded hand (degrees, about its top)
PRIM_SPREAD = (-4.0, 6.0, 16.0, 27.0, 38.0)  # ...and fanned in the spread hand: fingered primaries
PRIM_LEN = (5, 5, 5, 5, 4)                  # their lengths (the outer two longest: a crow's fingers)
TAIL_FOLD = (-6.0, -3.0, 0.0, 3.0, 6.0)     # each tail feather's angle out from the middle, the fan closed (degrees)
TAIL_SPREAD = (-26.0, -13.0, 0.0, 13.0, 26.0)
TAIL_LEN = (3, 3, 3, 3, 3)                  # (whole units; the middle three longest: a rounded tail)
TAIL_Y = (-0.45, -0.15, 0.3, 0.0, -0.3)     # each tail feather's height: the middle on top (no two in one plane)
PRIM_Y = (0.25, 0.1, -0.05, -0.2, -0.35)    # each primary's height in the hand: stacked under the secondaries


def _skeleton():
    """[(name, parent, offset, design turn)] for the full rig, parents first (the left side; the right mirrored)."""
    b = [("root", None, (0.0, 0.0, 0.0), np.eye(3)),
         ("body", "root", (0.0, 2.1, 0.5), rot((1, 0, 0), THETA)),
         ("head", "body", (0.0, 2.0, -2.0), rot((1, 0, 0), -THETA)),
         ("beak", "head", (0.0, 1.0, -2.3), np.eye(3)),
         ("ruff", "head", (0.0, 0.4, -1.2), np.eye(3)),
         ("tail", "body", (0.0, 1.4, 1.0), rot((1, 0, 0), 10.0))]
    for i in range(5):
        b.append((f"tail_{i}", "tail", ((i - 2) * 0.35, TAIL_Y[i], 0.0),
                  rot((0, 1, 0), TAIL_FOLD[i])))
    side = []
    side.append(("wing_l", "body", (1.75, 2.2, -1.5), WING_FOLD))
    side.append(("hand_l", "wing_l", (2.0, -0.3, -0.2), HAND_FOLD))
    for i in range(5):
        side.append((f"prim_l{i}", "hand_l", (0.2, PRIM_Y[i], 0.15 + 0.35 * i), rot((0, 1, 0), -PRIM_FOLD[i])))
    side.append(("leg_l", "body", (0.85, -0.3, -0.6), rot((1, 0, 0), -THETA)))
    side.append(("foot_l", "leg_l", (0.0, -1.43, 0.25), np.eye(3)))
    b += side
    for name, parent, off, D in side:
        b.append((name.replace("_l", "_r"), parent.replace("_l", "_r"), (-off[0], off[1], off[2]), mirror(D)))
    return b


SKELETON = _skeleton()

# Which bone of each rig a part's boxes ride on.
SIMPLE = {"root": "root", "body": "body", "head": "head", "beak": "beak", "ruff": "head", "tail": "tail",
          "wing_l": "wing_l", "wing_r": "wing_r", "hand_l": "wing_l", "hand_r": "wing_r",
          "leg_l": "legs", "leg_r": "legs", "foot_l": "legs", "foot_r": "legs"}
for _i in range(5):
    SIMPLE[f"tail_{_i}"] = "tail"
    SIMPLE[f"prim_l{_i}"] = "wing_l"
    SIMPLE[f"prim_r{_i}"] = "wing_r"
SIMPLE_BONES = ["root", "body", "head", "beak", "wing_l", "wing_r", "tail", "legs"]
SIMPLE_PARENT = {"root": None, "body": "root", "head": "body", "beak": "head", "wing_l": "body", "wing_r": "body",
                 "tail": "body", "legs": "body"}
SIMPLE_PIVOT = {"legs": "leg_l"}          # the legs' bone pivots at the left hip (it holds both legs)


def bone_of(part, rig):
    return part if rig == "full" else SIMPLE[part]


def _pose_turns(pose):
    if pose is None:
        return {}
    if isinstance(pose, str):
        pose = POSES[pose]
    return {k: as_turn(v) for k, v in pose.items()}


def frames(at=(0.0, 0.0, 0.0), yaw=0.0, pose="perched", extra=None):
    """
    {part: (pivot, R)}: each part's pivot (s's frame) and canonical frame (columns: its own x, y, z in s's frame) for a
    crow with its feet at `at`, facing `yaw`, in `pose`; `extra` {part: 3x3 turn} turns parts further (an animation
    frame). Every part turns about its own axes, after its design turn.
    """
    turns = _pose_turns(pose)
    extra = extra or {}
    out = {}
    base = yaw_turn(yaw)
    for name, parent, off, D in SKELETON:
        Q = turns.get(name, np.eye(3))
        if name in extra:
            Q = Q @ extra[name]
        if parent is None:
            o = v3(at)
            R = base @ D @ Q
        else:
            po, pR = out[parent]
            o = po + pR @ np.asarray(off, dtype=float)
            R = pR @ D @ Q
        out[name] = (o, R)
    return out


# ---------------------------------------------------------------- drawing in a part's own frame


class _Pen:
    """Draws boxes in one part's canonical frame (its pivot the origin) onto the Shape that carries that part."""

    def __init__(self, shape, origin, R, mirrored=False):
        self.s = shape
        self.o = np.asarray(origin, dtype=float)
        self.R = R
        self.m = mirrored            # the right side: its geometry is the left's with x negated

    def p(self, q):
        q = np.asarray(q, dtype=float)
        if self.m:
            q = q * np.array([-1.0, 1.0, 1.0])
        return self.o + self.R @ q

    def d(self, q):
        q = np.asarray(q, dtype=float)
        if self.m:
            q = q * np.array([-1.0, 1.0, 1.0])
        return self.R @ q

    def box(self, c, size, mat, turn_=None, inflate=0.0, tag=None):
        """A box centred at c (the part's frame), `size` whole units along the part's axes (turned by `turn_`)."""
        R = self.R
        T = np.eye(3) if turn_ is None else as_turn(turn_)
        if self.m:
            T = mirror(T)
        Rb = R @ T
        e = euler(Rb)
        rotn = e if any(abs(x) > 1e-7 for x in e) else None
        return self.s.box(self.p(c), size, mat, rot=rotn, inflate=inflate, tag=tag)

    def seg(self, a, b, w, d, mat, side=(1.0, 0.0, 0.0), ext=0.0, inflate=0.0, tag=None):
        """A box from a to b (the part's frame), w wide along `side`, d deep."""
        return self.s.seg(self.p(a), self.p(b), w, d, mat, side=self.d(side), ext=ext, inflate=inflate, tag=tag)


def bone_name(prefix, bone):
    """A bone's name in a model: `prefix` itself for the root, else `{prefix}_{bone}` (prefix "": the bare names, the
    root "root": the mob's own model)."""
    if not prefix:
        return bone
    return prefix if bone == "root" else f"{prefix}_{bone}"


def _shape_for(s, prefix, part, rig):
    if prefix is None:
        return s
    return s.part(bone_name(prefix, bone_of(part, rig)))


# ---------------------------------------------------------------- the look, part by part (each in its own frame)


def _body(pen):
    """The body (tilted frame: y its back, z back along it), from the hip. (Boxes centred on the middle line take
    different widths, or a hair of inflate, where they overlap: two faces in one plane flicker.)"""
    pen.box((0.0, 1.3, -0.3), (3, 3, 4), "pc_feather")
    pen.box((0.0, 1.3, -0.7), (2, 4, 3), "pc_feather")
    pen.box((0.0, 1.1, -2.1), (3, 3, 2), "pc_feather", turn_=(12.0, 0.0, 0.0), inflate=0.1)    # the deep chest
    pen.box((0.0, -0.45, -0.5), (2, 1, 2), "pc_feather", inflate=0.12)                         # the belly
    pen.box((0.0, 1.4, 1.8), (2, 2, 2), "pc_feather_mould", inflate=0.15)                      # the rump, mouldy
    pen.box((0.0, 0.3, 1.9), (2, 1, 2), "pc_feather", turn_=(-14.0, 0.0, 0.0), inflate=0.3)    # under the tail
    # A ragged contour feather standing up off its back.
    pen.seg((0.45, 2.9, 0.4), (0.95, 3.85, 1.3), 1, 1, "pc_ragged", side=(1.0, 0.0, 0.0))


def _head(pen):
    """The head (level frame), from the neck's base: a round skull, its nape, throat, eyes, the heavy bill."""
    pen.box((0.0, 1.4, -0.9), (3, 3, 3), "pc_feather", inflate=0.2)
    pen.box((0.0, 0.9, 0.8), (2, 3, 2), "pc_feather", inflate=0.25)                            # the nape
    pen.box((0.0, 0.3, -1.7), (2, 2, 2), "pc_feather", turn_=(18.0, 0.0, 0.0), inflate=0.1)    # the throat
    pen.box((0.0, 2.75, -2.1), (2, 1, 2), "pc_feather", turn_=(-24.0, 0.0, 0.0), inflate=0.2)  # the forehead
    for sg in (1.0, -1.0):
        pen.box((sg * 1.45, 1.85, -1.75), (1, 1, 1), "pc_eye")
    pen.box((0.0, 1.3, -2.85), (2, 2, 1), "pc_bill")                                             # the bill's deep base
    pen.seg((0.0, 1.75, -3.1), (0.0, 1.4, -4.6), 1, 1, "pc_bill", inflate=0.12)                  # the upper mandible
    pen.seg((0.0, 2.05, -3.1), (0.0, 1.8, -4.0), 1, 1, "pc_bill", inflate=0.24)                  # its curved ridge
    pen.seg((0.0, 1.55, -4.3), (0.0, 1.05, -4.9), 1, 1, "pc_bill", side=(1.0, 0.0, 0.3))         # the hooked tip
    for sg in (1.0, -1.0):
        pen.seg((sg * 0.6, 2.2, -2.55), (sg * 0.62, 2.0, -3.5), 1, 1, "pc_bristle")


def _beak(pen):
    """The lower mandible, from the gape."""
    pen.seg((0.0, -0.25, -0.25), (0.0, -0.4, -2.2), 1, 1, "pc_bill")


def _ruff(pen):
    """The hackles: shaggy throat feathers hanging under the chin."""
    for x, dz in ((-0.6, 0.0), (0.0, -0.2), (0.6, 0.05)):
        pen.seg((x, 0.0, dz), (x * 1.25, -1.7, dz - 0.6), 1, 1, "pc_hackle")


def _tail_feather(pen, i, side):
    L = TAIL_LEN[i]
    if i == 0:                              # one tatty outer feather
        pen.box((0.0, 0.0, L / 2.0 - 0.4), (2, 1, L - 1), "pc_tail")
        pen.seg((0.3, 0.0, L - 1.1), (0.75, -0.1, L + 0.1), 1, 1, "pc_ragged")
    else:
        pen.box((0.0, 0.0, L / 2.0 - 0.1), (2, 1, L), "pc_tail")


def _wing(pen):
    """The inner wing in its spread frame (x out along the span, y its upper side, z back): coverts, secondaries."""
    pen.box((1.0, 0.4, 0.4), (2, 1, 2), "pc_covert")
    for j in range(2):
        pen.box((0.75 + j, -0.1, 1.75 + 0.2 * j), (1, 1, 3), "pc_wing")


def _hand(pen):
    """The hand (the wrist): its primary coverts over the primaries' roots."""
    pen.box((1.2, 0.55, 0.45), (3, 1, 2), "pc_covert")


def _prim(pen, i, side):
    L = PRIM_LEN[i]
    if side == "l" and i == 3:              # one ragged primary, broken short
        pen.box(((L - 1) / 2.0, 0.0, 0.0), (L - 1, 1, 1), "pc_wing")
        pen.seg((L - 1.3, 0.0, 0.0), (L - 0.3, 0.2, 0.55), 1, 1, "pc_ragged")
    else:
        pen.box((L / 2.0, 0.0, 0.0), (L, 1, 1), "pc_wing")


def _leg(pen):
    pen.box((0.3, 0.0, 0.0), (1, 2, 2), "pc_feather", inflate=0.1)                              # the feathered thigh
    pen.seg((0.0, -0.8, 0.05), (0.12, -1.6, 0.25), 1, 1, "pc_leg")                               # (splayed a little)


def _foot(pen):
    pen.box((0.0, 0.4, -0.05), (1, 1, 1), "pc_leg", inflate=0.2)                                  # the ankle
    # (each toe at its own slight tilt, so no two soles lie in one plane)
    for x0, x1, z1, y1 in ((0.15, 0.8, -1.5, 0.06), (0.0, 0.05, -1.85, -0.09), (-0.15, -0.25, -1.55, 0.16)):
        pen.seg((x0, -0.09, -0.2), (x1, y1, z1), 1, 1, "pc_toe")
    pen.seg((0.15, -0.09, 0.2), (0.22, 0.03, 1.25), 1, 1, "pc_toe")                              # the hind toe


def _draw(name, pen, side):
    if name == "body":
        _body(pen)
    elif name == "head":
        _head(pen)
    elif name == "beak":
        _beak(pen)
    elif name == "ruff":
        _ruff(pen)
    elif name.startswith("tail_"):
        _tail_feather(pen, int(name[-1]), side)
    elif name.startswith("wing_"):
        _wing(pen)
    elif name.startswith("hand_"):
        _hand(pen)
    elif name.startswith("prim_"):
        _prim(pen, int(name[-1]), side)
    elif name.startswith("leg_"):
        _leg(pen)
    elif name.startswith("foot_"):
        _foot(pen)


def _side(name):
    if name.endswith("_l") or name.startswith("prim_l"):
        return "l"
    if name.endswith("_r") or name.startswith("prim_r"):
        return "r"
    return ""


def crow(s, at, yaw, pose="perched", prefix=None, rig="simple", extra=None):
    """One Plague Crow (see the module's docs). Returns {part: (pivot, frame)}."""
    fr = frames(at, yaw, pose, extra)
    for name, _parent, _off, _D in SKELETON:
        o, R = fr[name]
        side = _side(name)
        pen = _Pen(_shape_for(s, prefix, name, rig), o, R, mirrored=(side == "r"))
        _draw(name, pen, side)
    return fr


def crow_bones(prefix, at, yaw, parent, pose="perched", rig="simple"):
    """[(bone name, pivot, parent bone name)] for a crow drawn by crow(..., prefix, rig): the root named `prefix`."""
    fr = frames(at, yaw, pose)
    name_of = (lambda b: bone_name(prefix, b))
    if rig == "full":
        return [(name_of(n), tuple(float(v) for v in fr[n][0]), parent if p is None else name_of(p))
                for n, p, _o, _D in SKELETON]
    out = []
    for b in SIMPLE_BONES:
        src = SIMPLE_PIVOT.get(b, b)
        p = SIMPLE_PARENT[b]
        out.append((name_of(b), tuple(float(v) for v in fr[src][0]), parent if p is None else name_of(p)))
    return out


def crow_euler(part, turn_, yaw=0.0, pose="perched", rig="simple", prev=None):
    """
    The Bedrock animation angles that turn bone `part` ("head", "wing_l", ...; a simple rig's "legs" turns about the
    legs' own axes, level) of a crow built with this yaw and pose by `turn_` ((x, y, z) degrees, or a 3x3) about the
    part's own axes, whatever way the crow faces. (A bone's animation turn A that brings its bind frame O to O @ Q is
    A = O Q O^-1.)
    """
    fr = frames((0.0, 0.0, 0.0), yaw, pose)
    src = {"legs": "leg_l"}.get(part, part)
    _o, O = fr[src]
    Q = as_turn(turn_)
    return euler(O @ Q @ O.T, prev)


def bone_turns(extra, yaw=0.0, pose="perched", rig="full"):
    """
    {part: 3x3 animation turn} for every bone of the rig: the turns GeckoLib must give the bones (about their pivots, in
    their parents' posed frames) so a crow built in `pose` takes the pose `extra` ({part: 3x3 turn about the part's own
    axes, on top of `pose`}). (For each bone, its posed frame over its bind frame, P = O' O^-1; its animation turn is its
    parent's P undone, then its own: A = P_parent^-1 P.)
    """
    bind = frames((0.0, 0.0, 0.0), yaw, pose)
    now = frames((0.0, 0.0, 0.0), yaw, pose, extra)
    P = {n: now[n][1] @ bind[n][1].T for n in bind}
    out = {}
    if rig == "full":
        for n, parent, _o, _D in SKELETON:
            out[n] = P[n] if parent is None else P[parent].T @ P[n]
        return out
    for b in SIMPLE_BONES:
        src = SIMPLE_PIVOT.get(b, b)
        p = SIMPLE_PARENT[b]
        out[b] = P[src] if p is None else P[SIMPLE_PIVOT.get(p, p)].T @ P[src]
    return out


def perch_point(at, yaw=0.0, pose="perched"):
    return v3(at)


def _sym(pose):
    """A pose with each left part's turn copied, mirrored, to its right part (where the right isn't given)."""
    out = dict(pose)
    for k, v in pose.items():
        if k.endswith("_l") or k.startswith("prim_l"):
            r = k.replace("_l", "_r")
            if r not in out:
                x, y, z = v
                out[r] = (x, -y, -z)
    return out


# The perched crows' poses (their bind geometry on the boss: a little variety in the flock). Turns (x, y, z) degrees
# about each part's own axes (crowkit's docs): +x tips a part's front up (the head's beak, the body's chest), -y turns
# its front to its own left, +z rolls a folded wing out from the body.
POSES = {
    "perched": {},
    "alert": _sym({"body": (6.0, 0.0, 0.0), "head": (2.0, 0.0, 0.0), "tail": (-4.0, 0.0, 0.0)}),
    "lookback": _sym({"head": (4.0, -100.0, 6.0)}),
    "hunched": _sym({"body": (-7.0, 0.0, 0.0), "head": (-5.0, 0.0, 0.0), "ruff": (14.0, 0.0, 0.0),
                     "wing_l": (0.0, 0.0, 5.0), "tail": (4.0, 0.0, 0.0)}),
    "wings_ajar": _sym({"wing_l": (0.0, 0.0, 18.0), "hand_l": (0.0, 0.0, 6.0), "head": (6.0, 0.0, 0.0),
                        "tail": (-6.0, 0.0, 0.0)}),
}


# ---------------------------------------------------------------- the materials (the Plague colours; never the Dross blue)

from kit import noise  # noqa: E402
from kit.paint import bevel, palette, pick, rgba  # noqa: E402
from rimekit.mats import _centres, _factory, _out, _outline, _shade, _speck  # noqa: E402

FEATHER = palette("#08070a", "#100e12", "#19161c", "#231f27", "#2f2a34", "#3d3743", "#4d4654")   # crow black
SHEEN_GREEN = palette("#10211a", "#183226", "#224634", "#2d5c44", "#3a7356", "#4a8a68")   # oily green...
SHEEN_PURPLE = palette("#1c1228", "#2a1b3c", "#3a2652", "#4b3268", "#5d3f7f", "#714f96")  # ...into bruise purple
BILL = palette("#0c0c0c", "#151515", "#202020", "#2c2c2b", "#3a3a38", "#4a4a47")
LEG = palette("#0e0e0d", "#171615", "#21201e", "#2c2a27", "#383532", "#46423e")
MOULD = palette("#2a3322", "#3b4730", "#4f5d40", "#667652", "#7f8f68", "#9aa982")         # grey-green mould
CLAW = palette("#25231f", "#36332d", "#4a463e")
EYE_RED = palette("#4a0604", "#7a0e08", "#a8180e", "#d62a18", "#ff5a34", "#ffb08a")       # tmats' EYE_RED


def _long_axis(tx):
    size = np.array([tx.cubes[i].size for i in tx.cube_index], dtype=float)
    return np.argmax(size, axis=1), size


@_factory(lambda *a, **kw: kw.get("ragged", 0.0) <= 0)
def plumage(seed=601, kind="contour", sheen=0.6, mould=0.0, ragged=0.0, light=0.0):
    """
    A crow's glossy black feathers with an oily green-purple sheen where they catch the light. `kind`: "contour" (the
    body's small feathers in overlapping scalloped rows), "flight" (a long feather: a darker shaft down its length,
    faint barbs), "hackle" (shaggy throat feathers, strands down their length). `mould` (0..1): a patch of grey-green
    mould on it (box-local, so every crow has it in the same place). `ragged`: the far end of the box frayed away
    (holes). `light`: paler tips (the bristles over the bill).
    """

    def paint(tx):
        cen = _centres(tx)
        ax, size = _long_axis(tx)
        q = tx.P - (cen - size / 2.0)
        idx = np.arange(tx.n)
        along = q[idx, ax] / np.maximum(size[idx, ax], 1.0)             # 0..1 down the box's length
        k = 2.2 + (noise.fbm(tx.P * 1.3, 1.6, 2, seed) - 0.5) * 1.2 + _shade(tx) * 0.6
        k = k + bevel(tx.P, tx.N, cen, 1.0) * 0.45
        if kind == "contour":
            # overlapping rows of small feathers: each row's lower edge a shade darker
            rowv = np.mod(tx.P[:, 1] * 0.9 + tx.P[:, 2] * 0.45 + _speck(tx.P, seed + 3, 2.0) * 0.6, 1.4) / 1.4
            k = k - np.where(rowv < 0.22, 0.7, 0.0)
        elif kind == "flight":
            cross = np.where(ax == 0, q[:, 2] - size[:, 2] / 2.0, q[:, 0] - size[:, 0] / 2.0)
            broad = np.abs(tx.N[idx, ax]) < 0.5
            shaft = broad & (np.abs(cross) < 0.26)
            k = np.where(shaft, k - 0.9, k + 0.2 * np.sin(q[idx, ax] * 5.0 + cross * 3.0))
            k = k + along * 0.35
        elif kind == "hackle":
            k = k + 0.4 * np.sin(tx.P[:, 0] * 7.0 + tx.P[:, 2] * 5.0) + along * 0.5
        k = k + light * along * 2.4
        col = pick(FEATHER, k)
        # the oily sheen: green to purple with the angle it is seen at, brightest where it faces up and forward
        L = np.array([0.32, 0.86, -0.4])
        lam = np.clip(tx.Nw @ (L / np.linalg.norm(L)), 0.0, 1.0)
        hue = 0.5 + 0.5 * np.sin(tx.Nw[:, 0] * 2.3 + tx.Nw[:, 2] * 2.6 - tx.Nw[:, 1] * 0.8 + tx.Pw[:, 2] * 0.45
                                 + (noise.fbm(tx.P * 0.7, 1.0, 2, seed + 5) - 0.5) * 4.0)
        si = 1.4 + lam * 3.4
        sh = pick(SHEEN_GREEN, si) * (1.0 - hue[:, None]) + pick(SHEEN_PURPLE, si) * hue[:, None]
        amt = (min(1.0, sheen * 1.1) * lam ** 1.8 * (0.35 + 0.65 * noise.fbm(tx.P, 1.2, 2, seed + 7)))[:, None]
        col = col * (1.0 - amt) + sh * amt
        col = _outline(tx, col, 0.18)
        if mould > 0:
            m = noise.fbm(noise.warp(q, 0.8, 3.0, seed + 11), 1.6, 3, seed + 12)
            up = tx.Nw[:, 1] > -0.2
            patch = up & (m < 0.25 + mould * 0.35)
            mk = 2.2 + (_speck(tx.P, seed + 13) - 0.5) * 2.4 + (0.3 - m) * 3.0
            col = np.where(patch[:, None], pick(MOULD, mk), col)
        alpha = None
        if ragged > 0:
            fray = along > 1.0 - ragged * (0.55 + 0.6 * _speck(tx.P, seed + 17))
            alpha = np.where(fray & (_speck(tx.P, seed + 19) < 0.6), 0.0, 255.0)
        return _out(tx, col, alpha)

    return paint


@_factory(True)
def bill(seed=621):
    """The heavy black bill: glossy, a paler ridge along its top."""

    def paint(tx):
        cen = _centres(tx)
        k = 1.6 + (noise.fbm(tx.P, 2.0, 2, seed) - 0.5) * 0.6 + bevel(tx.P, tx.N, cen, 1.0) * 0.9 + _shade(tx) * 0.6
        k = k + np.where(tx.Nw[:, 1] > 0.5, 1.3, 0.0)
        col = pick(BILL, k)
        return _out(tx, _outline(tx, col, 0.12))

    return paint


@_factory(True)
def scales(seed=631, claws=False):
    """Scaly black legs and toes: plates across their length; `claws`: a horn-grey claw at the far end (a toe)."""

    def paint(tx):
        cen = _centres(tx)
        ax, size = _long_axis(tx)
        q = tx.P - (cen - size / 2.0)
        idx = np.arange(tx.n)
        t = q[idx, ax]
        plate = np.mod(t, 0.75) < 0.25
        k = 2.0 + (noise.fbm(tx.P, 2.0, 2, seed) - 0.5) * 0.8 + bevel(tx.P, tx.N, cen, 1.0) * 0.5 + _shade(tx) * 0.5
        k = np.where(plate, k - 0.9, k)
        col = pick(LEG, k)
        if claws:
            claw = t > size[idx, ax] - 0.5
            col = np.where(claw[:, None], pick(CLAW, 1.0 + _shade(tx)), col)
        return _out(tx, _outline(tx, col, 0.1))

    return paint


# The eye: a glowing DARK red (the user, November 28, 2026: "make the eyes red please, that glowing darker red"; they
# tried a plain dark crow's eye first). Deep blood red, a brighter glint at its upper front; the whole eye glows.
EYE_RED_DARK = palette("#1c0302", "#300605", "#470908", "#5f0e0b", "#7a1410", "#9a1d16", "#b8291e")


@_factory(True)
def eye(seed=641):
    """A deep, dark red glowing eye: darker at its lower back, a brighter glint at its upper front."""

    def paint(tx):
        cen = _centres(tx)
        d = tx.P - cen
        k = 3.0 - d[:, 1] * 1.4 + d[:, 2] * 1.2
        glint = (d[:, 1] > 0.0) & (d[:, 2] < 0.0) & (np.abs(tx.N[:, 0]) > 0.5)
        col = pick(EYE_RED_DARK, k - 1.0)
        g = rgba(pick(EYE_RED_DARK, k), 255.0)
        g = np.where(glint[:, None], rgba(np.tile(EYE_RED_DARK[6], (tx.n, 1)), 255.0), g)
        return _out(tx, col, None, g)

    return paint


# Blightwood's crows (the user, November 28, 2026: "a crow that spawns in the Blightwood gets green, oily green eyes ...
# only the colour of the eyes changes"): an oily, sickly green, glowing, with the rainbow film of oil over it (a violet
# and teal sheen sliding across its lower back) and a pale yellow-green glint at its upper front.
EYE_OILY = palette("#041207", "#082010", "#0f3318", "#184a22", "#24632c", "#368038", "#56a046", "#8cc65a")
OIL_VIOLET = palette("#1a0f26", "#2c1a40", "#43295e")
OIL_TEAL = palette("#062420", "#0c3a33", "#16574b")


@_factory(True)
def oily_eye(seed=643):
    """An oily green glowing eye: deep green at its lower back with an oil film's violet and teal sheen, a pale
    yellow-green glint at its upper front."""

    def paint(tx):
        cen = _centres(tx)
        d = tx.P - cen
        k = 3.4 - d[:, 1] * 1.5 + d[:, 2] * 1.3
        glint = (d[:, 1] > 0.0) & (d[:, 2] < 0.0) & (np.abs(tx.N[:, 0]) > 0.5)
        col = pick(EYE_OILY, k - 1.2)
        # the oil's film: violet into teal, swirling over its darker half
        film = 0.5 + 0.5 * np.sin(d[:, 2] * 4.0 - d[:, 1] * 3.0 + (noise.fbm(tx.P * 2.0, 1.0, 2, seed) - 0.5) * 5.0)
        dark = np.clip(-(d[:, 1] * 1.2 - d[:, 2]) + 0.1, 0.0, 1.0)[:, None] * 0.55
        sheen = pick(OIL_VIOLET, 1.0 + film) * (1.0 - film[:, None]) + pick(OIL_TEAL, 1.0 + film) * film[:, None]
        col = col * (1.0 - dark) + sheen * dark
        g = pick(EYE_OILY, k)
        g = g * (1.0 - dark * 0.6) + sheen * 1.6 * dark * 0.6
        g = np.where(glint[:, None], np.tile(EYE_OILY[7], (tx.n, 1)), g)
        return _out(tx, col, None, rgba(np.clip(g, 0.0, 255.0), 255.0))

    return paint


def materials(eyes="red"):
    """The crow's materials (add them to a design's: `mats.update(crowkit.materials())`). `eyes`: "red" (the glowing
    dark red, a crow from anywhere but Blightwood) or "oily" (the oily green, Blightwood's own crows). No mould on it
    any more (the user, November 28, 2026: its "weird green spots"); `pc_feather_mould` keeps its name (the models use
    it) but is the plain contour feather now."""
    return {
        "pc_feather": plumage(seed=601, kind="contour"),
        "pc_feather_mould": plumage(seed=603, kind="contour"),
        "pc_covert": plumage(seed=605, kind="contour", sheen=0.7),
        "pc_wing": plumage(seed=607, kind="flight", sheen=0.5),
        "pc_tail": plumage(seed=609, kind="flight", sheen=0.5),
        "pc_hackle": plumage(seed=611, kind="hackle", sheen=0.45, ragged=0.35),
        "pc_bristle": plumage(seed=613, kind="hackle", sheen=0.1, light=0.6),
        "pc_ragged": plumage(seed=615, kind="flight", sheen=0.3, ragged=0.5),
        "pc_bill": bill(),
        "pc_leg": scales(),
        "pc_toe": scales(seed=633, claws=True),
        "pc_eye": oily_eye() if eyes == "oily" else eye(),
    }
