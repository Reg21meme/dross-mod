"""
The Lord of the Flock's scythe (the user, November 29, 2026: "his crows deliver him his scythe ... make him have a
scythe rather than just his hands; he twirls his scythe around"): a prop held in his right hand, on its own bone
`scythe` (child of `hand_r`, its pivot at the grip), with a rag streamer tied under its blade on a little spring chain
(`scythe_rag_0`, `scythe_rag_1`).

A scarecrow's scythe: a long crooked snath of old wood, bound with rag strips and twine, a wooden nib halfway up, an
iron and bone collar at its top, and a rusted, notched, wickedly curved blade with a faint poison-green glow along its
edge. About as tall as his coat (the snath 62 units, the blade 38 along its curve).

Its bind pose (the statue) is the idle guard: held near its butt, standing up at his right side, leaning a little out
and forward, the blade hooking forward and in over the ground in front of him at the height of his hat. The
animations turn it (key `scythe`'s rotation) and slide it (its position, along the snath) in his fingers, and let go of
it where they mean to (record(scythe_free=...) works out the keys that put it where the animation wants it in the
model's frame, whatever his hand is doing).

  GRIP        where it's held (the bone's pivot), Bedrock units in the bind pose
  SNATH       the snath's direction, butt to top (unit, bind)
  BLADE       the blade's first direction from the top of the snath (unit, bind; square to SNATH)
  BUTT, TOP   how far the snath runs below and above the grip (units)
"""
import math

import numpy as np

from trickmobs import rig as R

SNATH = None   # (filled in below)
BLADE = None
BUTT = 9.0
TOP = 53.0
BLADE_LEN = 44.0
NIB_AT = 25.0
RAG_LEN = (7.0, 7.0)


def _unit(v):
    v = np.asarray(v, dtype=float)
    return v / np.linalg.norm(v)


def grip():
    """Where the right sleeve's fingers of mist hold it: beyond the cuff, a little under it."""
    sg = -1.0
    el = R.SLEEVE["el"] * np.array([sg, 1.0, 1.0])
    cuff = R.SLEEVE["cuff"] * np.array([sg, 1.0, 1.0])
    d = (cuff - el) / np.linalg.norm(cuff - el)
    return cuff + d * 6.0 + np.array([0.0, -2.5, 0.0])


GRIP = grip()
SNATH = _unit((-0.10, 0.975, -0.17))
_b = np.array([0.32, -0.05, -0.95])
BLADE = _unit(_b - np.dot(_b, SNATH) * SNATH)
NORMAL = _unit(np.cross(SNATH, BLADE))          # the scythe's plane's normal (the blade's flat faces face it)


def frame():
    """(grip, snath, blade, normal) in the bind pose (Bedrock)."""
    return GRIP.copy(), SNATH.copy(), BLADE.copy(), NORMAL.copy()


def snath_point(a, crook=True):
    """The snath's middle line `a` units from the grip along it (negative: towards the butt), with its crooks."""
    p = GRIP + SNATH * a
    if crook:
        # (gentle crooks: an old bough, not a turned pole)
        p = p + NORMAL * (1.3 * math.sin(math.pi * (a + BUTT) / 34.0)) + BLADE * (-0.9 * math.sin(math.pi * (a + 4.0) / 26.0))
    return p


def top_point():
    return snath_point(TOP)


def blade_points(n=11):
    """The blade's spine from the collar to the tip: [(point, direction, width)]. It leaves the snath a little upward,
    then sweeps forward and hooks down; its edge (the concave side) faces down and back towards the snath's foot."""
    top = top_point() - SNATH * 1.0
    out = []
    p = top.copy()
    ds = BLADE_LEN / (n - 1)
    for i in range(n):
        u = i / (n - 1)
        phi = math.radians(-12.0 + 68.0 * u ** 1.35)       # down from BLADE, towards -SNATH
        d = math.cos(phi) * BLADE - math.sin(phi) * SNATH
        w = 1.0 + 6.8 * (1.0 - u) ** 0.8
        out.append((p.copy(), d, w))
        p = p + d * ds
    return out


def blade_tip():
    pts = blade_points()
    return pts[-1][0]


def build(s):
    """The scythe's boxes, on whatever Shape `s` is (the rig puts it on the `scythe` bone)."""
    g = GRIP
    # The snath: crooked old wood, 2 thick, in pieces along its crooks
    stops = [-BUTT, -2.0, 8.0, 18.0, 30.0, 41.0, TOP]
    pts = [snath_point(a) for a in stops]
    for a, b in zip(pts[:-1], pts[1:]):
        s.seg(a, b, 2, 2, "snath", side=NORMAL, ext=0.5)
    # a knot at its butt
    s.seg(snath_point(-BUTT) - SNATH * 0.5, snath_point(-BUTT + 2.0), 3, 3, "snath_dark", side=NORMAL)
    # the grip: wrapped in rag strips (where the fingers of mist hold it), tied off with twine
    s.seg(snath_point(-3.5), snath_point(5.5), 3, 3, "scythe_rag", side=BLADE)
    s.seg(snath_point(5.8), snath_point(6.8), 3, 3, "twine", side=NORMAL)
    s.seg(snath_point(-4.6), snath_point(-3.6), 3, 3, "twine", side=NORMAL)
    # twine bindings up the snath
    for a in (15.0, 34.5):
        s.seg(snath_point(a), snath_point(a + 1.0), 3, 3, "twine", side=BLADE)
    # the nib (the upper handle), sticking out towards him (+x at rest: against the scythe's plane's normal), bound to
    # the snath with a rag
    base = snath_point(NIB_AT)
    out = -NORMAL
    s.seg(base, base + out * 5.5, 2, 2, "snath", side=SNATH)
    s.seg(base + out * 5.0, base + out * 6.5, 3, 3, "snath_dark", side=SNATH)
    s.seg(snath_point(NIB_AT - 2.0), snath_point(NIB_AT + 2.0), 3, 3, "scythe_rag", side=NORMAL)
    # the collar at its top: an iron band, a ring of old bone under it
    s.seg(snath_point(TOP - 7.5), snath_point(TOP - 5.5), 4, 4, "scythe_bone", side=NORMAL)
    s.seg(snath_point(TOP - 3.0), snath_point(TOP + 0.5), 4, 3, "scythe_iron", side=BLADE)
    # the blade: rusted iron, its spine thick, its edge thin and glowing
    pts = blade_points()
    notches = (4, 7)
    for i in range(len(pts) - 1):
        p0, d0, w0 = pts[i]
        p1, d1, _w1 = pts[i + 1]
        dmid = _unit(d0 + d1)
        down = _unit(np.cross(NORMAL, dmid))                  # in the scythe's plane, towards the edge
        if np.dot(down, -SNATH) < 0:
            down = -down
        w = max(1.0, round(w0))
        if i in notches:
            w = max(1.0, w - 1.0)
        # the blade itself (offset so its spine runs along the line, its body below it)
        c0 = p0 + down * (w / 2.0)
        c1 = p1 + down * (w / 2.0)
        s.seg(c0, c1, w, 1, "scythe_blade", side=down, ext=0.3)
        # the spine: a thicker rim of rust along its top
        if i < len(pts) - 3:
            s.seg(p0 - down * 0.5, p1 - down * 0.5, 1, 2, "scythe_spine", side=down, ext=0.3)
        # the edge: a thin line of poison light along its concave side (broken at the notches)
        if i not in notches:
            e0 = p0 + down * (w + 0.5)
            e1 = p1 + down * (w + 0.5)
            s.seg(e0, e1, 1, 1, "scythe_edge", side=down, ext=0.2)
    # rivets where the blade meets the collar
    p0, d0, w0 = pts[0]
    down0 = _unit(np.cross(NORMAL, d0))
    if np.dot(down0, -SNATH) < 0:
        down0 = -down0
    for k in (1.5, 4.0):
        s.box(p0 + d0 * 1.5 + down0 * k, (2, 2, 2), "scythe_iron")


def rag_anchor():
    """Where the rag streamer is tied: under the collar, on the snath's back (away from the blade)."""
    return snath_point(TOP - 9.0) - BLADE * 1.6


def build_rag(s0, s1):
    """The rag streamer, two pieces (on scythe_rag_0 and scythe_rag_1)."""
    a = rag_anchor()
    d = _unit(-SNATH * 0.9 - BLADE * 0.35)
    b = a + d * RAG_LEN[0]
    c = b + d * RAG_LEN[1]
    side = NORMAL
    s0.seg(a, b, 2, 1, "scythe_rag_strip", side=side, ext=0.2)
    s1.seg(b, c, 2, 1, "scythe_rag_strip", side=side, ext=0.2)
    return a, b, c


# ---------------------------------------------------------------- posing it (the animations)


def _gk(v):
    """A Bedrock vector in GeckoLib space (x flipped)."""
    return np.array([-v[0], v[1], v[2]], dtype=float)


def turn_to(S, B):
    """The GeckoLib 3x3 turn that takes the bind pose's snath and blade directions to S and B (Bedrock, the model's
    frame; B is made square to S)."""
    S = _unit(S)
    B = np.asarray(B, dtype=float)
    B = _unit(B - np.dot(B, S) * S)
    a0, b0 = _gk(SNATH), _gk(BLADE)
    a1, b1 = _gk(S), _gk(B)
    A = np.column_stack([a0, b0, np.cross(a0, b0)])
    C = np.column_stack([a1, b1, np.cross(a1, b1)])
    return C @ A.T


def place(rig, p, at, S, B, prev=None):
    """
    Keys the `scythe` bone on pose p so its grip is at `at` (Bedrock units, the model's frame) with its snath along S
    and its blade along B, whatever the hand is doing (the hand's chain must already be posed on p: the right sleeve's
    fore and hand bones are pinned, so it is). Returns its Bedrock angles.
    """
    from kit.geo import euler_bedrock
    from trickmobs import tkit
    P = tkit.world(rig.m, p, "hand_r")
    piv = _gk(GRIP) / 16.0
    W = np.eye(4)
    W[:3, :3] = turn_to(S, B)
    W[:3, 3] = _gk(at) / 16.0 - W[:3, :3] @ piv
    L = np.linalg.inv(P) @ W
    Rl = L[:3, :3]
    pos_g = L[:3, 3] - piv + Rl @ piv
    e = euler_bedrock(Rl, prev)
    g = p.get3("scythe")
    g[0] = list(e)
    g[1] = [-pos_g[0] * 16.0, pos_g[1] * 16.0, pos_g[2] * 16.0]
    return e


def grip_point(rig, p):
    """Where the hand's grip is on pose p (Bedrock units, the model's frame)."""
    from trickmobs import tkit
    return tkit.point(rig.m, p, "hand_r", GRIP)


def hold(rig, p, S, B, slide=0.0, prev=None):
    """The scythe in the hand (its grip in the fingers, `slide` units further up the snath: the hand holding it
    nearer its middle), its snath along S and its blade along B (the model's frame)."""
    at = grip_point(rig, p) - _unit(S) * slide
    return place(rig, p, at, S, B, prev)


def held_dirs(rig, p):
    """(snath, blade) directions (Bedrock, the model's frame) the scythe has on pose p if its own bone is unturned."""
    from trickmobs import tkit
    R = tkit.world(rig.m, p, "hand_r")[:3, :3]
    S = R @ _gk(SNATH)
    B = R @ _gk(BLADE)
    return _gk(S), _gk(B)


# ---------------------------------------------------------------- its middle (it spins about it when he throws it)


_MIDDLE = None


def middle():
    """The scythe's middle (Bedrock units, the bind pose): the middle of the box round its snath and blade in its own
    frame (along the snath, the blade and its plane's normal; the rag streamer left out), so it's where it is however
    the scythe is turned. It spins flat about it when he throws it (the thrown scythe's model is pivoted there)."""
    global _MIDDLE
    if _MIDDLE is None:
        from kit import geo
        from rimekit import shapes
        tmp = geo.Model("tmp_scythe")
        tmp.bone("scythe", (0.0, 0.0, 0.0))
        build(shapes.Shape(tmp, "scythe"))
        from rimekit import view as V
        P = np.asarray(V.corners(tmp), dtype=float) - GRIP
        A = np.column_stack([SNATH, BLADE, NORMAL])
        Q = P @ A
        mid = (Q.min(axis=0) + Q.max(axis=0)) / 2.0
        _MIDDLE = GRIP + A @ mid
    return _MIDDLE.copy()


def offset(S, B):
    """The middle's offset from the grip when the snath points along S and the blade along B (the model's frame)."""
    S = _unit(S)
    B = np.asarray(B, dtype=float)
    B = _unit(B - np.dot(B, S) * S)
    N = np.cross(S, B)
    d = middle() - GRIP
    return S * float(d @ SNATH) + B * float(d @ BLADE) + N * float(d @ NORMAL)


def place_mid(rig, p, mid, S, B, prev=None):
    """Keys the scythe on pose p with its middle at `mid` (the model's frame), its snath along S and blade along B."""
    return place(rig, p, np.asarray(mid, dtype=float) - offset(S, B), S, B, prev)


def mid_point(rig, p):
    """Where the scythe's middle is on pose p (Bedrock units, the model's frame)."""
    from trickmobs import tkit
    return tkit.point(rig.m, p, "scythe", middle())


# ---------------------------------------------------------------- the thrown scythe's own model


FLAT_S = np.array([1.0, 0.0, 0.0])      # the thrown scythe lying flat: its snath along +x (the butt at -x),
FLAT_B = np.array([0.0, 0.0, -1.0])     # its blade towards -z, its plane's normal straight up


def model():
    """The scythe alone, for the thrown scythe (dross:trickster_scythe): one bone `scythe` pivoted at its middle (at
    the model's origin: the entity's position), the scythe lying flat (its snath along +x, its blade towards -z, its
    edge's poison glow on the `_glow` texture), so the game spins it about its bone's y; its rag streamer on two
    child bones (`scythe_rag_0`, `scythe_rag_1`) as on the boss."""
    from kit import geo
    from rimekit import shapes
    global GRIP, SNATH, BLADE, NORMAL
    saved = (GRIP, SNATH, BLADE, NORMAL)
    mid = middle()
    A = np.column_stack([SNATH, BLADE, NORMAL])            # own frame -> bind
    F = np.column_stack([FLAT_S, FLAT_B, np.cross(FLAT_S, FLAT_B)])
    T = F @ A.T                                            # bind -> flat
    try:
        GRIP = T @ (saved[0] - mid)
        SNATH, BLADE, NORMAL = T @ saved[1], T @ saved[2], T @ saved[3]
        m = geo.Model("trickster_scythe")
        m.bone("scythe", (0.0, 0.0, 0.0), parent=None)
        build(shapes.Shape(m, "scythe"))
        a = rag_anchor()
        d = _unit(-SNATH * 0.9 - BLADE * 0.35)
        b = a + d * RAG_LEN[0]
        m.bone("scythe_rag_0", tuple(a), parent="scythe")
        m.bone("scythe_rag_1", tuple(b), parent="scythe_rag_0")
        build_rag(shapes.Shape(m, "scythe_rag_0"), shapes.Shape(m, "scythe_rag_1"))
    finally:
        GRIP, SNATH, BLADE, NORMAL = saved
    return m


def materials():
    from trickkit import tmats as T
    return {
        "snath": T.rotwood(seed=7101, cracks=0.2),
        "snath_dark": T.solid(T.WOOD_ROT, seed=7103, idx=1.4),
        "scythe_rag": T.cloth(T.BONE_DARK, seed=7105, folds=1.2, holes=0.05),
        "scythe_rag_strip": T.cloth(T.BLOOD, seed=7107, ragged=1.0, holes=0.1),
        "twine": T.shag(T.STRAW_DEAD, seed=7109),
        "scythe_bone": T.bone(T.BONE, seed=7111, cracks=0.4),
        "scythe_iron": T.metal(T.IRON, seed=7113, rust=0.8),
        "scythe_blade": T.metal(T.RUST, seed=7115, rust=0.95),
        "scythe_spine": T.metal(T.RUST, seed=7117, rust=0.7),
        "scythe_edge": T.glowing(T.TOXIC, seed=7119, base_pal=T.RUST),
    }
