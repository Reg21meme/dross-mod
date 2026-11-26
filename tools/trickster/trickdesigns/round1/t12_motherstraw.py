"""No. 12 Mother Straw, Mother of the Harvest Dolls: a giant woven corn dolly carrying a basket of little straw dolls."""
import math

import numpy as np

from trickkit import tmats as T
from firekit import fmats as F
from trickkit import tparts as P

NUMBER = 12
ID = "motherstraw"
NAME = "Mother Straw"
TITLE = "Mother of the Harvest Dolls"
MOOD = "straw dolls"
GROUP = "mimics"
BLURB = ("A giant harvest doll woven out of dead straw, a bell skirt sweeping the ground, her waist bound with a "
         "blood-red ribbon, a fan of straw ears for a crown and no face at all but two poison-green pin eyes and a "
         "stitched red smile. She carries a basket of little straw dolls and more of them are tied all over her skirt. "
         "Her field is hung with hundreds of straw dolls on poles and strings; one of the big ones is her, and when you "
         "pass, the little ones drop off their strings, giggling, and swarm you while she sweeps in. About 6 blocks "
         "tall.")

SKIRT_TOP = 37.0
SKIRT_R0 = 20.0
SKIRT_R1 = 9.0
HEAD = np.array([0.0, 70.0, -1.0])
HEAD_R = (8.0, 8.5, 8.0)


SKIRT_FLARE = 1.7
SKIRT_STEP = 3.0


def skirt_r(y):
    """The bell skirt's radius at height y: flaring out towards its hem like a bell."""
    t = np.clip(y / SKIRT_TOP, 0.0, 1.0)
    return SKIRT_R1 + (SKIRT_R0 - SKIRT_R1) * (1.0 - t) ** SKIRT_FLARE


def doll(s, base, k=1.0, up=(0.0, 1.0, 0.0), face=(0.0, 0.0, -1.0)):
    """A little straw doll standing on `base` along `up`: a cone skirt, a ball head, a red ribbon, stub arms."""
    b = np.asarray(base, dtype=float)
    u = np.asarray(up, dtype=float)
    u = u / np.linalg.norm(u)
    f = np.asarray(face, dtype=float)
    f = f - np.dot(f, u) * u
    f = f / max(np.linalg.norm(f), 1e-6)
    side = np.cross(u, f)
    top = b + u * (5.0 * k)
    P.cone(s, b, top, 2.6 * k, "doll", steps=2, r1=1.3 * k, axis_side=side)
    s.seg(b + u * (4.6 * k) - side * (2.4 * k), b + u * (4.6 * k) + side * (2.4 * k), 1, 1, "doll", side=u)
    s.seg(b + u * (3.6 * k), b + u * (4.4 * k), max(1.0, 2.6 * k), max(1.0, 2.6 * k), "ribbon", side=side, inflate=0.1)
    head = top + u * (1.4 * k)
    s.blob(head, (1.7 * k, 1.7 * k, 1.7 * k), "doll", axis=u, side=side, slices=2)
    return head


def build(s):
    # The bell skirt, a plaited hem round its foot, woven ribs running down it.
    y = -1.0
    while y < SKIRT_TOP:
        r = skirt_r(y + SKIRT_STEP * 0.5)
        c = (0.0, y + SKIRT_STEP * 0.5, 0.0)
        s.box(c, (2 * r, SKIRT_STEP, 2 * r * 0.62), "skirt")
        s.box(c, (2 * r * 0.62, SKIRT_STEP, 2 * r), "skirt", inflate=0.1)
        s.box(c, (2 * r * 0.83, SKIRT_STEP, 2 * r * 0.83), "skirt", inflate=0.2)
        y += SKIRT_STEP
    s.ring((0.0, 2.0, 0.0), (0, 1, 0), SKIRT_R0 - 0.4, 3, 3, "plait", n=16)
    for k in range(10):
        a = 2.0 * math.pi * (k + 0.5) / 10
        out = np.array([math.sin(a), 0.0, -math.cos(a)])
        lo = out * (skirt_r(4.0) * 0.93) + np.array([0.0, 4.0, 0.0])
        hi = out * (skirt_r(33.0) * 0.93) + np.array([0.0, 33.0, 0.0])
        s.seg(lo, hi, 2, 2, "plait", side=np.cross(out, [0.0, 1.0, 0.0]))
    # The waist bound with a blood-red ribbon, a bow at her back, its tails streaming down to the ground.
    s.ring((0.0, SKIRT_TOP - 0.5, 0.0), (0, 1, 0), SKIRT_R1 + 0.6, 2, 4, "ribbon", n=10)
    s.blob((0.0, SKIRT_TOP, SKIRT_R1 + 2.0), (3.0, 2.5, 1.5), "ribbon", slices=2)
    for sg in (1.0, -1.0):
        s.seg((sg * 1.5, SKIRT_TOP, SKIRT_R1 + 2.5), (sg * 6.5, SKIRT_TOP + 3.0, SKIRT_R1 + 2.0), 3, 2, "ribbon")
        s.seg((sg * 1.5, SKIRT_TOP, SKIRT_R1 + 2.5), (sg * 6.5, SKIRT_TOP - 3.0, SKIRT_R1 + 2.2), 3, 2, "ribbon")
        tail = [(sg * 1.5, SKIRT_TOP - 1.0, skirt_r(SKIRT_TOP - 1.0) + 2.0),
                (sg * 3.0, 24.0, skirt_r(24.0) + 1.6), (sg * 4.5, 12.0, skirt_r(12.0) + 1.6),
                (sg * 6.0, 1.5, skirt_r(1.5) + 2.2)]
        P.ribbon(s, tail, 3, "ribbon_rag", n=5, face=(0, 0.3, 1))
    # The woven torso and a plaited neck.
    s.tube([(0.0, SKIRT_TOP, 0.0), (0.0, 47.0, 0.0), (0.0, 57.0, 0.0)], [17.0, 16.0, 20.0], "woven",
           depths=[13.0, 11.0, 12.0])
    s.ring((0.0, 56.5, 0.0), (0, 1, 0), 7.5, 2, 3, "plait", n=10)
    s.seg((0.0, 56.0, -0.5), (0.0, 63.0, -1.0), 6, 6, "plait")

    # Plaited arms, holding a basket of little dolls out in front of her.
    basket = np.array([0.0, 35.0, -17.0])
    for sg in (1.0, -1.0):
        sh = np.array([sg * 10.0, 55.0, 0.0])
        el = np.array([sg * 14.0, 45.0, -6.0])
        hand = np.array([sg * 8.5, 41.5, -15.5])
        s.seg(sh, el, 4, 4, "plait", ext=0.6)
        s.seg(el, hand, 4, 3, "plait", ext=0.6)
        s.ring(el, (0, 1, 0), 2.4, 1, 2, "ribbon", n=6)
        s.blob(hand, (2.2, 2.0, 2.2), "woven", slices=2)
        s.blob(sh, (3.2, 3.2, 3.2), "woven", slices=2)
    s.box(basket + np.array([0.0, -3.5, 0.0]), (18, 1, 10), "basket")
    for dz, w, d in ((-4.5, 18, 1), (4.5, 18, 1)):
        s.box(basket + np.array([0.0, 0.0, dz]), (w, 8, d), "basket")
    for dx in (-8.5, 8.5):
        s.box(basket + np.array([dx, 0.0, 0.0]), (1, 8, 10), "basket")
    s.ring(basket + np.array([0.0, 4.0, 0.0]), (0, 1, 0), 9.0, 1, 2, "plait", n=10)
    handle = P.arc(basket + np.array([-8.5, 4.0, 0.0]), basket + np.array([8.5, 4.0, 0.0]), 8.0, n=6)
    for a, b in zip(handle[:-1], handle[1:]):
        s.seg(a, b, 2, 2, "plait", ext=0.5)
    s.box(basket + np.array([0.0, -1.5, 0.0]), (16, 4, 8), "stuffing")
    for k, (dx, dz) in enumerate(((-5.0, -1.0), (0.0, 1.0), (5.0, -0.5))):
        doll(s, basket + np.array([dx, 0.0, dz]), k=1.0 + 0.1 * (k % 2))

    # Little dolls tied all over her skirt, leaning against it.
    for k, (ang, y, kk) in enumerate(((-65.0, 9.0, 1.1), (-25.0, 19.0, 1.0), (30.0, 11.0, 1.15), (70.0, 21.0, 1.0),
                                      (-110.0, 15.0, 1.0), (115.0, 8.0, 1.1))):
        a = math.radians(ang)
        out = np.array([math.sin(a), 0.0, -math.cos(a)])
        slope = (SKIRT_R1 - SKIRT_R0) / SKIRT_TOP
        up = np.array([0.0, 1.0, 0.0]) - out * slope
        r = skirt_r(y) * (0.93 if abs(math.cos(2 * a)) > 0.7 else 0.88) + 1.8 * kk
        head = doll(s, out * r + np.array([0.0, y, 0.0]), k=kk, up=up, face=out)
        # The thread it's tied on by, up to her ribbon.
        s.seg(head + np.array([0.0, 1.2, 0.0]), out * (skirt_r(y + 8.0) * 0.9) + np.array([0.0, y + 8.0, 0.0]), 1, 1,
              "thread")

    # The head: a woven ball, a plaited band, no face but two pin eyes and a stitched red smile.
    s.blob(HEAD, HEAD_R, "woven", slices=6)
    s.ring(HEAD + np.array([0.0, 5.5, 0.0]), (0, 1, 0), 6.5, 2, 2, "plait", n=10)
    fz = HEAD[2] - 7.9
    for sg in (1.0, -1.0):
        P.glow_eye(s, (sg * 2.5, HEAD[1] + 1.0, fz - 0.4), (1, 1), (0, 0, -1), mat="eye")
    P.grin(s, (0.0, HEAD[1] - 2.5, fz - 0.3), 2.8, 1.1, (0, 0, -1), mat="thread", w=1, h=1, n=5, wrap=0.6)
    # A fan of straw ears for a crown, and ribbons streaming from the back of her head.
    crown = HEAD + np.array([0.0, 7.0, 0.5])
    for k in range(9):
        a = math.radians(-72.0 + k * 18.0)
        d = np.array([math.sin(a), math.cos(a), 0.15 * ((k % 2) * 2 - 1)])
        tip = crown + d * (12.0 + (k % 2) * 2.5)
        s.seg(crown, tip, 1, 1, "stalk")
        s.seg(tip, tip + d * 4.5, 2, 1, "ear", side=np.array([math.cos(a), -math.sin(a), 0.0]))
    for sg in (1.0, -1.0):
        P.ribbon(s, [HEAD + np.array([sg * 2.0, 1.0, 7.5]), HEAD + np.array([sg * 3.0, -7.0, 9.5]),
                     np.array([sg * 4.5, 50.0, 8.5]), np.array([sg * 5.0, 41.0, 10.5])], 3, "ribbon_rag", n=5,
                 face=(0, 0.2, 1))


def soft_woven(pal, seed, strand):
    """Woven straw with the dark gaps of its weave lifted a little (on a big skirt they read as holes)."""
    base = T.woven(pal, seed=seed, strand=strand)

    def paint(tx):
        out = base(tx)
        col = out["color"]
        dark = col.sum(axis=1) < 150.0
        out["color"] = np.where(dark[:, None], col * 0.45 + pal[1] * 0.55, col)
        return out

    paint.opaque = True
    return paint


def materials():
    return {
        "woven": T.woven(T.STRAW, seed=1201, strand=2.0),
        "skirt": soft_woven(T.STRAW_DEAD, 1221, 3.0),
        "stuffing": T.shag(T.STRAW, seed=1223, ragged=0.0),
        "plait": T.stalks(T.STRAW, seed=1203, bands=(0.5,), root=2.0, tip=3.6),
        "basket": T.woven(F.WICKER, seed=1205, strand=2.5),
        "doll": T.stalks(T.STRAW, seed=1207, root=2.4, tip=4.2, mold=0.1),
        "ribbon": T.cloth(T.BLOOD, seed=1209, folds=0.5),
        "ribbon_rag": T.cloth(T.BLOOD, seed=1211, folds=0.5, ragged=0.8),
        "thread": T.solid(T.BLOOD, seed=1213, idx=3.0),
        "eye": T.eye(T.EYE_TOXIC, seed=1215),
        "stalk": T.stalks(T.STRAW, seed=1217),
        "ear": T.stalks(T.STRAW, seed=1219),
    }
