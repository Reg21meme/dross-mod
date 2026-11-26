"""No. 2 Jack o' Rot, the Lantern of the Dead Field: a gangly stick-man with a carved rotten gourd for a head."""
import numpy as np

from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 2
ID = "jackorot"
NAME = "Jack o' Rot"
TITLE = "the Lantern of the Dead Field"
MOOD = "gourd lantern"
GROUP = "scarecrows"
BLURB = ("A gangly thing of bundled black sticks under a mouldering green shawl, its head a great rotten gourd carved "
         "with a crooked grin, poison light burning inside it and leaking out of its cracks. It carries a crook with a "
         "smaller carved gourd hanging from it. It walks Blightwood's dead fields at night lighting gourd lanterns along "
         "the rows; every lantern grins the same grin, and when you come close they all laugh at once. Put out the wrong "
         "one and the real Jack swings its lantern at you. About 5.5 blocks tall.")

HEAD = np.array([1.0, 74.0, -3.0])
HEAD_R = (11.0, 9.0, 10.0)
FACE_Z = HEAD[2] - HEAD_R[2]


def bundle(s, a, b, w, mat="stick", n=3, spread=1.6, binds=()):
    """A bundle of `n` sticks from a to b (each `w` thick), tied with rope at the shares `binds` along it."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    d = b - a
    dn = d / np.linalg.norm(d)
    side = np.cross(dn, [0.0, 0.0, 1.0])
    if np.linalg.norm(side) < 1e-6:
        side = np.array([1.0, 0.0, 0.0])
    side = side / np.linalg.norm(side)
    other = np.cross(dn, side)
    for k in range(n):
        ang = 2.0 * np.pi * k / n
        o = side * np.cos(ang) * spread + other * np.sin(ang) * spread
        s.seg(a + o, b + o * 0.8, w, w, mat, ext=0.5, inflate=0.05 * k)
    for t in binds:
        s.ring(a + d * t, d, spread + w * 0.5 + 0.4, 1, 2, "rope", n=6)


HEAD_SLICES = 6


def surface_z(x, y):
    """
    The front of the gourd at (x, y), exactly as Shape.blob builds it (stepped slices of two crossed boxes), so carved
    features can sit just proud of it.
    """
    rx, ry, rz = HEAD_R
    t = float(max(1, int(round(2.0 * ry / HEAD_SLICES))))
    n = max(2, int(round(2.0 * ry / t)))
    ry = n * t / 2.0
    rel = y - HEAD[1]
    k = int(np.clip(np.floor((rel + ry) / t), 0, n - 1))
    yc = -ry + k * t + t / 2.0
    f = max(0.32, np.sqrt(max(0.0, 1.0 - (yc / (ry + t * 0.35)) ** 2)))
    a = rx * f
    b = rz * f
    dx = abs(x - HEAD[0])
    if dx <= a * 0.62:
        return HEAD[2] - b
    if dx <= a:
        return HEAD[2] - b * 0.62
    return HEAD[2]


def build(s):
    # Legs: two bundles of sticks, the knees a little bent, the feet splayed roots in the dirt.
    for sg in (1.0, -1.0):
        hip = np.array([sg * 4.0, 32.0, 1.0])
        knee = np.array([sg * 5.5, 16.0, -2.5])
        foot = np.array([sg * 6.0, 1.0, 0.0])
        bundle(s, hip, knee, 2, n=2, spread=1.0, binds=(0.2,))
        bundle(s, knee, foot, 2, n=2, spread=1.0, binds=(0.5,))
        s.box(knee, (5, 4, 5), "rope")
        for dx, dz in ((0.0, -6.0), (sg * 4.0, -2.0), (-sg * 2.0, 4.0)):
            s.seg(foot + np.array([0.0, 0.5, 0.0]), foot + np.array([dx, -0.5, dz]), 2, 1, "stick")
    # The body: a bundle of sticks leaning a little forward, bound with rope, a red rag round its waist.
    bundle(s, (0.0, 30.0, 1.0), (0.5, 60.0, -1.0), 3, n=4, spread=2.6, binds=(0.12, 0.5, 0.9))
    s.ring((0.2, 33.0, 0.8), (0, 1, 0), 6.0, 4, 3, "rag", n=8)
    P.tatters(s, (-5.5, 32.0, -4.5), (5.5, 32.0, -4.5), 32.0, 9.0, 3, "rag_tatter", n=4, seed=2)
    # The shawl over its shoulders, hanging in tatters down its back and front.
    s.tube([(0.0, 52.0, 1.0), (0.0, 58.0, 0.0), (0.0, 62.0, -0.5)], [20.0, 22.0, 14.0], "shawl",
           depths=[12.0, 12.0, 9.0])
    P.tatters(s, (-10.0, 52.0, 5.0), (10.0, 52.0, 5.0), 52.0, 20.0, 4, "shawl_tatter", n=5, out=(0, 0, 1), seed=4)
    P.tatters(s, (-10.0, 52.0, -4.0), (10.0, 52.0, -4.0), 52.0, 9.0, 4, "shawl_tatter", n=5, seed=6)
    # The neck: one stick, a rope noose round it.
    s.seg((0.5, 60.0, -1.0), (1.0, 67.0, -2.0), 3, 3, "stick")
    s.ring((0.7, 62.0, -1.3), (0, 1, 0), 2.6, 1, 2, "rope", n=6)
    # Arms: its right arm hangs forward holding the crook, its left reaches out, long twig fingers beckoning.
    r_sh = np.array([-10.0, 58.0, 0.0])
    r_el = np.array([-15.0, 44.0, -5.0])
    r_hand = np.array([-17.0, 34.0, -9.0])
    bundle(s, r_sh, r_el, 2, n=2, spread=0.9)
    bundle(s, r_el, r_hand, 2, n=2, spread=0.9)
    l_sh = np.array([10.0, 58.0, 0.0])
    l_el = np.array([20.0, 52.0, -6.0])
    l_hand = np.array([28.0, 54.0, -14.0])
    bundle(s, l_sh, l_el, 2, n=2, spread=0.9)
    bundle(s, l_el, l_hand, 2, n=2, spread=0.9)
    s.blob(l_hand, (2.0, 2.0, 2.0), "stick", slices=2)
    for a, b in ((0.0, 1.0), (1.0, 0.7), (1.6, 0.0), (1.0, -0.8)):
        knuck = l_hand + np.array([a * 2.0, b * 1.5, -2.0])
        tip = knuck + np.array([a * 2.0, b * 2.0 + 2.5, -5.0])
        s.seg(l_hand, knuck, 1, 1, "stick")
        s.seg(knuck, tip, 1, 1, "stick")
        s.seg(tip, tip + np.array([0.0, -1.5, -1.5]), 1, 1, "stick")
    # The crook: a long staff, its top bent over, a little carved gourd hanging from it on a rope.
    s.seg(r_hand + np.array([0.0, -33.0, 1.0]), r_hand + np.array([0.0, 50.0, -1.0]), 2, 2, "stick")
    top = r_hand + np.array([0.0, 50.0, -1.0])
    hook = [top, top + np.array([-2.0, 5.0, 0.0]), top + np.array([-7.0, 6.0, 0.0]), top + np.array([-10.0, 2.0, 0.0])]
    for a, b in zip(hook[:-1], hook[1:]):
        s.seg(a, b, 2, 2, "stick", ext=0.5)
    s.blob(r_hand + np.array([0.0, 1.0, 0.0]), (2.5, 2.5, 2.5), "stick", slices=2)
    lantern = hook[-1] + np.array([0.0, -9.0, 0.0])
    s.seg(hook[-1], lantern + np.array([0.0, 3.5, 0.0]), 1, 1, "rope")
    s.blob(lantern, (4.0, 3.5, 4.0), "gourd", slices=3)
    s.seg(lantern + np.array([0.0, 3.0, 0.0]), lantern + np.array([0.0, 5.0, 0.0]), 1, 1, "stem")
    for sg in (1.0, -1.0):
        s.box(lantern + np.array([sg * 1.2, 1.0, -3.1]), (1, 1, 3), "glow")
    s.box(lantern + np.array([0.0, -1.0, -3.1]), (3, 1, 3), "glow")

    # The head: a great rotten gourd, ribbed, its stem curling, a dead vine trailing down to its shoulder.
    s.blob(HEAD, HEAD_R, "gourd", slices=HEAD_SLICES)
    # Lobes round its sides and back (the front stays smooth for the face): a pumpkin's ribbed outline.
    for k, ang in enumerate((78.0, -76.0, 131.0, -128.0, 183.0)):
        a = np.radians(ang)
        c = HEAD + np.array([np.sin(a) * 6.0 + 0.35, 0.15 - 0.37 * k, -np.cos(a) * 5.0])
        s.blob(c, (5.5 + 0.3 * (k % 2), 8.0 + 0.4 * k, 5.5), "gourd_lobe", slices=4 + k % 2)
    stem_pts = [HEAD + np.array([0.0, 8.0, 0.0]), HEAD + np.array([1.0, 12.0, 0.5]), HEAD + np.array([4.0, 14.0, 1.0]),
                HEAD + np.array([6.5, 12.5, 1.5])]
    for a, b in zip(stem_pts[:-1], stem_pts[1:]):
        s.seg(a, b, 3, 3, "stem", ext=0.5)
    vine = [HEAD + np.array([-4.0, 7.5, 3.0]), HEAD + np.array([-9.0, 6.0, 6.0]), HEAD + np.array([-11.0, -2.0, 6.0]),
            HEAD + np.array([-10.0, -10.0, 5.0]), np.array([-8.0, 56.0, 3.0])]
    s.curve(vine, 6, [1.5, 1.5, 1.0], "vine")
    s.plate(HEAD + np.array([-9.5, 6.5, 6.0]), (0.2, 1, 0.3), (1, 0, 0), 5, 4, 1, "leaf")
    # The carved face: lopsided triangle eyes, a triangle nose, a jagged grin with stumps of teeth.
    def cut(x, y, w, h=1):
        """A carved hole glowing from inside: a plate set from inside the rind to just proud of it."""
        z = surface_z(HEAD[0] + x, y)
        s.box((HEAD[0] + x, y, z + 1.1), (w, h, 3), "glow")

    for sg, big in ((1.0, 1), (-1.0, 0)):
        for row, w in enumerate((5, 3, 1) if big else (4, 2)):
            cut(sg * 4.0, HEAD[1] + 4.0 + big * 0.5 - row * 1.0, w)
    for row, w in enumerate((3, 1)):
        cut(0.0, HEAD[1] + 0.5 + row * 1.0, w)
    # The grin: a jagged slit of light, its corners turned up, stumps of teeth left in it.
    for x, y, w, h in ((-5.0, -3.0, 2, 2), (-3.0, -4.0, 2, 2), (-1.0, -4.5, 2, 2), (1.0, -4.5, 2, 2),
                       (3.0, -4.0, 2, 2), (5.0, -3.0, 2, 2), (-5.7, -1.8, 1, 1), (5.7, -1.8, 1, 1)):
        cut(x, HEAD[1] + y, w, h)
    for x, y in ((-3.0, -3.0), (1.0, -3.5), (3.0, -5.0)):
        z = surface_z(HEAD[0] + x, HEAD[1] + y)
        s.box((HEAD[0] + x, HEAD[1] + y, z - 0.45), (1, 1, 1), "tooth")
    # Light leaking out of cracks in the rind.
    for a, b in (((-7.0, 6.0), (-4.0, 8.0)), ((6.5, -1.0), (8.5, -4.0))):
        p0 = np.array([HEAD[0] + a[0], HEAD[1] + a[1], 0.0])
        p1 = np.array([HEAD[0] + b[0], HEAD[1] + b[1], 0.0])
        for p in (p0, p1):
            p[2] = surface_z(p[0], p[1]) - 0.2
        s.seg(p0, p1, 1, 1, "glow", side=(0, 0, -1))
    # Mould growing on its rind.
    for x, y in ((-7.0, 3.0),):
        p = np.array([HEAD[0] + x, HEAD[1] + y, 0.0])
        p[2] = surface_z(p[0], p[1]) - 0.1
        s.plate(p, (x / HEAD_R[0] * 0.6, y / HEAD_R[1] * 0.4, -1.0), (0, 1, 0), 4, 3, 1, "mould")


def materials():
    return {
        "stick": T.rotwood(seed=201),
        "rope": T.shag(T.BURLAP_DARK, seed=203, ragged=0.0),
        "rag": T.cloth(T.BLOOD, seed=205),
        "rag_tatter": T.cloth(T.BLOOD, seed=207, ragged=1.0),
        "shawl": T.cloth(T.COAT_GREEN, seed=209, holes=0.08),
        "shawl_tatter": T.cloth(T.COAT_GREEN, seed=211, ragged=1.0, holes=0.12),
        "gourd": T.spotted(T.GOURD, T.MOLD_PALE, seed=213, cell=4.0, radius=0.25, density=0.35),
        "gourd_lobe": T.spotted(T.GOURD, T.MOLD_PALE, seed=215, cell=4.0, radius=0.25, density=0.3),
        "stem": T.rotwood(seed=217),
        "vine": T.solid(T.WEED, seed=219, idx=2.0),
        "leaf": T.cloth(T.WEED, seed=221, ragged=0.6),
        "glow": T.glowing(T.TOXIC, seed=223, base_pal=T.MOUTH),
        "tooth": T.solid(T.GOURD, seed=225, idx=3.6),
        "mould": T.solid(T.MOLD_PALE, seed=227, idx=2.6),
    }
