"""No. 9 Prince Thistle, the Weed That Wears a Crown: a gaunt prince of dead weeds in a trailing robe of grass."""
import math

import numpy as np

from kit.paint import palette
from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 9
ID = "thistle"
NAME = "Prince Thistle"
TITLE = "the Weed That Wears a Crown"
MOOD = "weed prince"
GROUP = "mimics"
BLURB = ("A gaunt prince grown out of the weeds that took Blightwood's abandoned fields: a body of twisted dead stalks, a "
         "robe of tangled grass trailing far behind it, a cape of great burdock leaves, faded purple thistles sprouting "
         "from its shoulders and back, burrs clinging all over it. Its head is a bulb of woven weeds with two green "
         "eyes and a grin of thorns, crowned with thistles, and it carries a scepter of a dried thistle stalk. It lies "
         "low as one more patch of weeds; every burr it sheds takes root and stands up as a copy of it, and the whole "
         "field sways and giggles round you while the real prince strikes with its thorny scepter. About 4.5 blocks "
         "tall with its crown.")

BURDOCK = palette("#121a0d", "#1a2512", "#223117", "#2c3e1d", "#384c24", "#46592d")
WAIST_Y = 32.0
HEAD = np.array([0.0, 64.0, -1.5])
HEAD_R = (6.0, 7.0, 6.0)


def thistle(s, base, d, r, petals=8):
    """A thistle head growing from `base` along `d`: a spiny green bulb `r` round and a tuft of faded purple on it."""
    b = np.asarray(base, dtype=float)
    d = np.asarray(d, dtype=float)
    d = d / np.linalg.norm(d)
    s.seg(b - d * 1.0, b + d * r * 0.6, max(1.0, r * 0.4), max(1.0, r * 0.4), "stalk")
    bulb = b + d * r * 1.2
    s.blob(bulb, (r, r * 0.9, r), "bract", axis=d, slices=2)
    a = np.cross(d, [0.0, 0.0, 1.0] if abs(d[2]) < 0.9 else [1.0, 0.0, 0.0])
    a = a / np.linalg.norm(a)
    c = np.cross(d, a)
    for k in range(6):
        ang = 2.0 * math.pi * k / 6
        o = a * math.cos(ang) + c * math.sin(ang)
        s.cone(bulb + o * r * 0.8, bulb + o * r * 1.6 - d * r * 0.5, 1, "thorn", w1=1.0, steps=1)
    top = bulb + d * r * 0.8
    s.blob(top + d * r * 0.25, (r * 0.85, max(1.0, r * 0.45), r * 0.85), "thistle", axis=d, slices=1)
    for k in range(petals):
        ang = 2.0 * math.pi * (k + 0.5) / petals
        o = a * math.cos(ang) + c * math.sin(ang)
        s.seg(top, top + d * r * 1.3 + o * r * 0.7, 1, 1, "thistle")
    return top + d * r * 1.3


def burr(s, at, out, r=1.5):
    """A burr clinging to the surface at `at`: a small hooked ball sticking out along `out`."""
    p = np.asarray(at, dtype=float) + np.asarray(out, dtype=float) * r * 0.5
    s.box(p, (2 * r, 2 * r, 2 * r), "burr", rot=(45.0, 45.0, 0.0))


def build(s):
    # The robe of tangled dead grass: strips hanging from its waist, flaring out to the ground, a long train behind.
    s.tube([(0.0, WAIST_Y + 2.0, 0.0), (0.0, 16.0, 0.5), (0.0, 1.0, 1.0)], [12.0, 18.0, 22.0], "core",
           depths=[10.0, 15.0, 19.0])
    for k in range(16):
        a = 2.0 * math.pi * (k + 0.5) / 16
        o = np.array([math.cos(a), 0.0, math.sin(a)])
        top = np.array([0.0, WAIST_Y + 1.0, 0.0]) + o * np.array([6.5, 0.0, 5.5])
        back = max(0.0, math.sin(a))
        bot = np.array([0.0, 0.5 + back * 1.0, 0.0]) + o * np.array([13.0, 0.0, 11.0 + back * 6.0])
        s.seg(top, bot, 6, 2, "robe", side=np.array([-math.sin(a), 0.0, math.cos(a)]), ext=0.5)
    for k, x in enumerate((-7.0, -3.5, 0.0, 3.5, 7.0)):
        top = np.array([x * 0.7, 10.0, 12.0])
        end = np.array([x * 1.3, 0.8, 30.0 + (k % 2) * 3.0])
        s.seg(top, end, 5, 2, "robe", side=(1, 0, 0), ext=0.5)
    # Burrs clinging to the robe.
    for (x, y, z, o) in ((8.5, 20.0, -6.5, (0.6, 0, -0.8)), (-9.5, 12.0, -7.0, (-0.6, 0, -0.8)),
                         (2.0, 26.0, -6.6, (0, 0, -1)), (-4.0, 6.0, -10.5, (0, 0, -1)), (11.0, 8.0, 3.0, (1, 0, 0))):
        burr(s, (x, y, z), o)

    # The body: twisted dead stalks, crossing as they climb, bound with a vine sash.
    for k in range(3):
        ph = 2.0 * math.pi * k / 3
        pts = []
        for i in range(5):
            t = i / 4.0
            ang = ph + t * 2.4
            r = 3.6 - t * 0.6
            pts.append(np.array([math.cos(ang) * r, WAIST_Y - 2.0 + t * 24.0, math.sin(ang) * r * 0.8]))
        s.curve(pts, 4, [3.0, 2.5], "stalk")
    s.tube([(0.0, 44.0, 0.0), (0.0, 54.0, 0.0)], [9.0, 13.0], "stalk_core", depths=[6.0, 8.0])
    s.ring((0.0, WAIST_Y + 1.5, 0.0), (0, 1, 0), 6.8, 2, 3, "vine", n=10)
    P.ribbon(s, [(3.0, WAIST_Y + 1.0, -6.0), (4.0, 26.0, -7.5), (3.5, 18.0, -8.5)], 2, "vine", n=3, face=(0, 0, -1))
    burr(s, (-3.5, 47.0, -3.4), (0, 0, -1))
    burr(s, (4.0, 40.0, -3.3), (0, 0, -1), r=1.0)

    # The cape of burdock leaves from its shoulders down its back, a thistle on each shoulder, three on its back.
    for k, (x, ang) in enumerate(((-9.0, -18.0), (-4.5, -8.0), (0.0, 0.0), (4.5, 8.0), (9.0, 18.0))):
        a = math.radians(ang)
        top = np.array([x * 0.8, 55.0, 4.5])
        mid = top + np.array([math.sin(a) * 5.0, -15.0, 4.5])
        tip = mid + np.array([math.sin(a) * 3.0, -14.0 - (k % 2) * 3.0, 2.0])
        n = np.array([math.sin(a) * 0.3, 0.25, 1.0])
        s.plate((top + mid) / 2.0, n, mid - top, 9, 16, 1, "leaf", inflate=0.05 * k)
        s.plate((mid + tip) / 2.0 + n * 0.3, n, tip - mid, 6, 14, 1, "leaf_tip", inflate=0.05 * k)
        s.seg(top + n * 0.8, tip + n * 0.8, 1, 1, "rib", side=(1, 0, 0))
    for sg in (1.0, -1.0):
        thistle(s, (sg * 7.5, 54.0, 1.0), (sg * 0.6, 1.0, 0.2), 3.0)
    for x, y in ((-4.0, 48.0), (4.5, 45.0), (0.0, 40.0)):
        thistle(s, (x, y, 7.0), (x * 0.08, 0.6, 1.0), 2.2, petals=6)

    # Arms of twisted stalks: its right holds the scepter, its left beckons with long twig fingers.
    r_sh = np.array([-7.0, 54.0, 0.0])
    r_el = np.array([-12.0, 44.0, -4.0])
    r_hand = np.array([-13.0, 37.0, -10.0])
    s.taper([r_sh, r_el, r_hand], [3.0, 2.5, 2.0], "stalk")
    s.blob(r_hand, (2.0, 2.0, 2.0), "stalk", slices=2)
    s.seg(r_hand + np.array([0.0, -37.0, 1.0]), r_hand + np.array([0.0, 44.0, -1.0]), 2, 2, "stalk")
    for k, y in enumerate((-20.0, -2.0, 18.0, 32.0)):
        p = r_hand + np.array([0.0, y, 0.0])
        s.plate(p + np.array([-(1.5 + k % 2), 1.0, 0.0]), (0, 0.4, -1), (-1, 0.6, 0), 4, 2, 1, "leaf_tip")
    thistle(s, r_hand + np.array([0.0, 44.0, -1.0]), (0.0, 1.0, 0.0), 4.5, petals=10)
    l_sh = np.array([7.0, 54.0, 0.0])
    l_el = np.array([14.0, 47.0, -6.0])
    l_hand = np.array([19.0, 49.0, -13.0])
    s.taper([l_sh, l_el, l_hand], [3.0, 2.5, 2.0], "stalk")
    for k in range(4):
        a = math.radians(-35.0 + k * 22.0)
        knuck = l_hand + np.array([math.sin(a) * 2.0, 1.0, -2.0])
        tip = knuck + np.array([math.sin(a) * 3.0, 2.0 + (k % 2), -5.0])
        s.seg(l_hand, knuck, 1, 1, "stalk")
        s.seg(knuck, tip, 1, 1, "stalk")

    # The neck and the bulb head of woven weeds; weeds hanging round it like hair.
    s.seg((0.0, 53.0, 0.0), (0.0, 58.5, -1.0), 4, 4, "stalk")
    s.blob(HEAD, HEAD_R, "head", slices=4)
    for k in range(9):
        a = math.radians(-20.0 + k * 25.0)
        top = HEAD + np.array([math.cos(a) * 5.5, 3.0, math.sin(a) * 5.5])
        if top[2] < HEAD[2] - 3.0:
            continue
        s.seg(top, top + np.array([math.cos(a) * 2.0, -10.0 - (k % 3) * 2.0, math.sin(a) * 2.0]), 3, 1, "hair",
              side=(-math.sin(a), 0, math.cos(a)), ext=0.5)
    fz = HEAD[2] - HEAD_R[2]
    for sg in (1.0, -1.0):
        P.glow_eye(s, (sg * 2.3, HEAD[1] + 1.5, fz + 0.3), (2, 2), (0, 0, -1), mat="eye")
        s.seg((sg * 1.0, HEAD[1] + 3.5, fz + 0.4), (sg * 4.0, HEAD[1] + 4.3, fz + 0.9), 1, 1, "stalk",
              side=(0, 0, -1))
    P.grin(s, (0.0, HEAD[1] - 2.0, fz + 0.2), 3.8, 1.4, (0, 0, -1), mat="mouthglow", w=2, h=2, teeth="thorn",
           tooth_every=1.6, n=6, wrap=2.4, tooth_len=1.5)
    # The crown: a ring of thorns and little thistles.
    cc = HEAD + np.array([0.0, 6.0, 0.0])
    s.ring(cc, (0, 1, 0), 4.6, 2, 2, "vine", n=8)
    for k in range(10):
        a = 2.0 * math.pi * (k + 0.25) / 10
        base = cc + np.array([math.cos(a) * 4.6, 0.5, math.sin(a) * 4.6])
        if k % 2 == 0:
            thistle(s, base, (math.cos(a) * 0.35, 1.0, math.sin(a) * 0.35), 1.6, petals=5)
        else:
            s.cone(base, base + np.array([math.cos(a) * 1.5, 6.0, math.sin(a) * 1.5]), 2, "thorn", w1=1.0)


def materials():
    return {
        "core": T.stalks(T.BOG, seed=901, mold=0.2),
        "robe": T.shag(T.WEED, seed=903),
        "burr": T.solid(T.BOG, seed=905, idx=1.8),
        "stalk": T.stalks(T.STRAW_DEAD, seed=907, mold=0.15),
        "stalk_core": T.stalks(T.STRAW_DEAD, seed=909, mold=0.15, bands=(0.2, 0.8)),
        "vine": T.solid(BURDOCK, seed=911, idx=2.0),
        "leaf": T.cloth(BURDOCK, seed=913, folds=0.8, holes=0.06),
        "leaf_tip": T.cloth(BURDOCK, seed=915, folds=0.6, ragged=0.5),
        "rib": T.solid(T.MOLD_PALE, seed=917, idx=1.8),
        "bract": T.solid(T.WEED, seed=919, idx=2.8),
        "thorn": T.solid(T.BONE_DARK, seed=921, idx=3.0),
        "thistle": T.solid(T.THISTLE, seed=923, idx=3.2),
        "head": T.woven(T.STRAW_DEAD, seed=925, strand=1.5, mold=0.2),
        "hair": T.shag(T.STRAW_DEAD, seed=927),
        "eye": T.eye(T.EYE_TOXIC, seed=929),
        "mouthglow": T.glowing(T.TOXIC, seed=931, base_pal=T.MOUTH),
    }
