"""No. 17 The Marionette, Puppet of the Unseen Hand: a toy-soldier puppet dancing on mycelium strings from a cross no one holds."""
import math

import numpy as np

from kit import noise
from kit.paint import bevel, pick
from rimekit.mats import _centres, _out, _outline, _shade
from firekit import fmats as F
from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 17
ID = "marionette"
NAME = "The Marionette"
TITLE = "Puppet of the Unseen Hand"
MOOD = "rot puppet"
GROUP = "tricksters"
BLURB = ("A toy soldier of weathered wood, its red paint peeling, a painted smile too wide on its egg of a face and green "
         "light in its painted eyes, dancing on strings of glowing mycelium that rise to a mouldering control cross high "
         "above it, which nobody holds. It plays in a dead field ringed with scarecrows, and its strings run out to "
         "every one of them: when it laughs, the whole field dances with it, and any of the dancers may be the one "
         "holding the sabre. Cut the wrong strings and the cross only laughs louder. About 5.5 blocks tall, 7 with its "
         "cross.")

TILT = 12.0                                   # its head tilts this many degrees towards its own left
NECK = np.array([0.5, 53.0, -0.5])            # the head turns about this point
HEAD = np.array([0.5, 61.0, -0.5])            # the egg's middle (upright, before the tilt)
HEAD_R = (5.5, 7.0, 5.5)
BAR_Y = 111.0                                 # the control cross's main bar


def tilt(p):
    """A point of the head (or its hat) turned with the head's tilt, about the neck."""
    a = math.radians(-TILT)
    q = np.asarray(p, dtype=float) - NECK
    x = q[0] * math.cos(a) - q[1] * math.sin(a)
    y = q[0] * math.sin(a) + q[1] * math.cos(a)
    return NECK + np.array([x, y, q[2]])


def tdir(d):
    """A direction turned with the head's tilt."""
    return tilt(NECK + np.asarray(d, dtype=float)) - NECK


def peeling(pal, wood_pal=T.PLANK, seed=1701, peel=0.35, mold=0.1):
    """Paint on old wood: flat colour worn through to the grey grain in patches (`peel`), a little mould."""

    def paint(tx):
        cen = _centres(tx)
        k = 3.0 + (noise.fbm(tx.Pw, 2.0, 2, seed) - 0.5) * 0.8 + bevel(tx.P, tx.N, cen, 1.0) * 0.5 + _shade(tx) * 0.6
        col = pick(pal, k)
        n = noise.fbm(noise.warp(tx.Pw, 1.0, 5.0, seed + 1), 3.0, 3, seed + 2)
        bare = n < 0.12 + peel * 0.3
        grain = noise.fbm(tx.P * np.array([1.0, 0.15, 1.0]), 1.5, 2, seed + 3)
        wk = 2.4 + (grain - 0.5) * 2.0 + _shade(tx) * 0.6
        col = np.where(bare[:, None], pick(wood_pal, wk), col)
        col = _outline(tx, col, 0.12)
        col = T.mold_over(tx, col, mold, seed + 4)
        return _out(tx, col)

    paint.opaque = True
    return paint


def string(s, a, b, knots=True):
    """A glowing mycelium string from a to b, with a knot or two along it."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    s.seg(a, b, 1, 1, "string")
    if knots:
        for t in (0.37, 0.71):
            p = a + (b - a) * t
            s.box(p, (2, 2, 2), "knot")


def build(s):
    # ------------------------------------------------ the body: a red tunic, crossbelts, brass buttons
    s.tube([(0.0, 31.0, 0.0), (0.0, 41.0, -0.3), (0.0, 51.0, 0.0)], [13.0, 13.5, 15.0], "tunic",
           depths=[8.0, 8.5, 9.0])
    for z, w in ((-3.2, 12.0), (3.4, 12.0)):
        s.plate((0.0, 28.0, z), (0, 0, -1 if z < 0 else 1), (0, 1, 0), w, 8, 1, "tunic_skirt")
    for sg in (1.0, -1.0):
        pts = [(-sg * 6.0, 50.5, -3.0), (0.0, 41.0, -4.9), (sg * 6.0, 32.0, -3.0)]
        for a, b in zip(pts[:-1], pts[1:]):
            s.seg(a, b, 2, 1, "belt", side=(0, 0, -1), ext=0.5)
        for k in range(4):
            s.box((sg * 2.2, 35.0 + k * 4.0, -4.8), (1, 1, 1), "brass")
    s.box((0.0, 41.0, -5.3), (3, 3, 1), "brass")
    s.ring((0.0, 31.5, 0.0), (0, 1, 0), 5.6, 2, 2, "belt", n=8)
    # epaulettes with a bone fringe
    for sg in (1.0, -1.0):
        s.box((sg * 7.5, 51.5, 0.0), (5, 2, 6), "brass")
        for k in range(4):
            x = sg * (5.6 + k * 1.2)
            s.seg((x, 50.5, -2.0 + k * 1.3), (x, 48.0, -2.0 + k * 1.3), 1, 1, "fringe")
    # the neck peg
    s.seg((0.5, 50.0, -0.5), tilt((0.5, 56.0, -0.5)), 3, 3, "wood")

    # ------------------------------------------------ arms: ball joints, sleeves, wooden hands
    def arm(shoulder, elbow, hand):
        s.blob(shoulder, (2.6, 2.6, 2.6), "wood", slices=2)
        s.seg(shoulder, elbow, 4, 4, "tunic", ext=0.5)
        s.blob(elbow, (2.2, 2.2, 2.2), "wood", slices=2)
        s.seg(elbow, hand, 3, 3, "tunic", ext=0.3)
        s.ring(hand + (elbow - hand) * 0.18, elbow - hand, 2.0, 1, 2, "belt", n=6)
        s.blob(hand, (2.0, 2.2, 2.0), "hand", slices=2)

    l_sh = np.array([8.6, 49.5, 0.0])
    l_el = np.array([14.0, 57.0, -2.5])
    l_hand = np.array([15.5, 66.5, -5.0])
    arm(l_sh, l_el, l_hand)
    r_sh = np.array([-8.6, 49.5, 0.0])
    r_el = np.array([-14.5, 53.0, -3.0])
    r_hand = np.array([-20.0, 59.5, -6.0])
    arm(r_sh, r_el, r_hand)
    # the little wooden sabre in its right hand, held high: grip, guard, a curved painted blade
    s.seg(r_hand + np.array([0.6, -2.5, 0.4]), r_hand + np.array([-0.4, 2.0, -0.6]), 1, 1, "wood")
    s.seg(r_hand + np.array([-0.6, 2.4, -0.8]) + np.array([1.8, 0.4, 1.2]),
          r_hand + np.array([-0.6, 2.4, -0.8]) - np.array([1.8, 0.4, 1.2]), 1, 1, "brass")
    blade = [r_hand + np.array([-0.6, 2.6, -1.0]), r_hand + np.array([-2.6, 9.0, -4.5]),
             r_hand + np.array([-4.2, 15.0, -8.5]), r_hand + np.array([-4.6, 19.0, -12.5])]
    for a, b in zip(blade[:-1], blade[1:]):
        s.seg(a, b, 2, 1, "blade", side=(0.6, 0.0, -0.8), ext=0.4)

    # ------------------------------------------------ legs: one hanging straight, one kicked up mid-dance
    def leg(hip, knee, ankle, foot_c, foot_size):
        s.blob(hip, (2.5, 2.5, 2.5), "wood", slices=2)
        s.seg(hip, knee, 4, 4, "trousers", ext=0.5)
        s.blob(knee, (2.3, 2.3, 2.3), "wood", slices=2)
        s.seg(knee, ankle, 3, 3, "trousers", ext=0.5)
        side = 1.0 if hip[0] > 0 else -1.0
        s.seg(hip + np.array([side * 2.1, -1.0, 0.0]), ankle + np.array([side * 1.7, 2.0, 0.0]), 1, 1, "stripe")
        s.box(foot_c, foot_size, "boot")
        s.seg(ankle + np.array([0.0, 1.0, 0.0]), foot_c + np.array([0.0, 0.5, 1.0]), 3, 3, "boot")

    r_hip = np.array([-4.2, 28.0, 0.0])
    r_knee = np.array([-4.6, 16.5, 0.5])
    r_ankle = np.array([-4.6, 6.5, 0.5])
    leg(r_hip, r_knee, r_ankle, np.array([-4.6, 3.6, -1.5]), (4, 3, 7))
    l_hip = np.array([4.2, 28.0, 0.0])
    l_knee = np.array([5.0, 27.0, -11.0])
    l_ankle = np.array([5.5, 17.0, -9.5])
    leg(l_hip, l_knee, l_ankle, np.array([5.5, 14.5, -12.0]), (4, 3, 7))

    # ------------------------------------------------ the head: a painted wooden egg, tilted, in a tall shako
    up = tdir((0.0, 1.0, 0.0))
    fwd = np.array([0.0, 0.0, -1.0])
    s.blob(tilt(HEAD), HEAD_R, "face", axis=up, slices=6)
    face_z = HEAD[2] - HEAD_R[2] * 0.977                         # the egg's front where the eyes are
    for sg in (1.0, -1.0):
        c = tilt((HEAD[0] + sg * 2.4, HEAD[1] + 1.8, face_z - 0.35))
        s.plate(c, fwd, up, 3, 3, 1, "eye_paint")
        s.plate(c + fwd * 0.6, fwd, up, 1, 1, 1, "pupil")
        brow = tilt((HEAD[0] + sg * 2.4, HEAD[1] + 4.0, face_z + 0.1))
        s.plate(brow, fwd, up, 3, 1, 1, "eye_paint")
        cheek = tilt((HEAD[0] + sg * 3.7, HEAD[1] - 1.6, HEAD[2] - HEAD_R[2] * 0.62 - 0.25))
        s.plate(cheek, fwd, up, 2, 2, 1, "cheek")
    mouth_c = tilt((HEAD[0], HEAD[1] - 3.2, face_z - 0.1))
    P.grin(s, mouth_c, 4.2, 1.8, fwd, mat="lips", w=1, h=2, n=7, up=up, wrap=1.9)
    P.grin(s, mouth_c + fwd * 0.6, 3.6, 1.6, fwd, mat="mouthline", w=1, h=1, n=7, up=up, wrap=1.7)
    # the shako: a tall flared drum, a black visor, a brass badge, a red plume
    hat_base = HEAD + np.array([0.0, 6.0, 0.0])
    P.cone(s, tilt(hat_base), tilt(hat_base + np.array([0.0, 11.0, 0.0])), 4.4, "shako", steps=3, r1=5.0,
           axis_side=tdir((1.0, 0.0, 0.0)))
    s.plate(tilt(hat_base + np.array([0.0, 11.3, 0.0])), up, tdir((0, 0, -1)), 9, 9, 1, "visor")
    s.plate(tilt(hat_base + np.array([0.0, 0.3, -5.2])), tdir((0.0, -0.45, -1.0)), up, 9, 4, 1, "visor")
    s.plate(tilt(hat_base + np.array([0.0, 6.0, -5.1])), fwd, up, 3, 4, 1, "brass")
    s.ring(tilt(hat_base + np.array([0.0, 1.5, 0.0])), up, 4.6, 1, 2, "brass", n=8)
    plume_base = hat_base + np.array([0.0, 11.5, -1.5])
    s.blob(tilt(plume_base + np.array([0.0, 1.0, 0.0])), (1.6, 1.6, 1.6), "fringe", slices=2)
    for dx, dz in ((0.0, 0.0), (-1.0, 0.8), (1.0, 0.8)):
        s.seg(tilt(plume_base + np.array([dx * 0.4, 1.5, dz * 0.3])),
              tilt(plume_base + np.array([dx * 1.4, 8.0, 1.8 + dz])), 2, 2, "plume")

    # ------------------------------------------------ the control cross no one holds, high above
    s.seg((0.0, BAR_Y, -17.0), (0.0, BAR_Y, 14.0), 2, 2, "cross", side=(1, 0, 0))
    s.seg((-18.0, BAR_Y + 1.5, 0.0), (18.0, BAR_Y + 1.5, 0.0), 2, 2, "cross", side=(0, 0, 1))
    s.seg((-8.5, BAR_Y - 1.5, -15.5), (8.5, BAR_Y - 1.5, -15.5), 2, 2, "cross", side=(0, 0, 1))
    s.seg((0.0, BAR_Y + 2.0, 0.0), (0.0, BAR_Y + 6.0, 0.0), 1, 1, "cross")
    s.ring((0.0, BAR_Y + 7.0, 0.0), (0, 0, 1), 1.6, 1, 1, "brass", n=6)
    for x, z, h, r in ((-12.0, 0.0, 2.0, 2.2), (9.0, 0.0, 3.0, 2.6), (0.0, 8.0, 2.0, 2.0), (0.0, -11.0, 2.5, 1.8)):
        base = np.array([x, BAR_Y + (2.5 if z == 0.0 else 1.0), z])
        s.seg(base, base + np.array([0.0, h, 0.0]), 1, 1, "stem")
        s.blob(base + np.array([0.0, h + 0.7, 0.0]), (r, 1.0, r), "cap", slices=1)
    for k, (x, z) in enumerate(((-15.0, 0.0), (-6.0, 0.0), (5.0, 0.0), (14.0, 0.0), (0.0, 4.0), (0.0, -6.0),
                                (3.0, -15.5), (-4.0, -15.5))):
        y = BAR_Y + (0.5 if z == 0.0 and x != 0.0 else -1.0 if abs(z) < 15 else -2.5)
        top = np.array([x, y, z])
        s.seg(top, top + np.array([0.2, -3.5 - (k % 3) * 1.8, 0.0]), 1, 1, "mould")

    # ------------------------------------------------ the strings: head (from the shako's sides), hands, knees, back
    for local_x in (5.3, -4.3):
        a = tilt(hat_base + np.array([local_x, 10.5, 0.0]))
        string(s, a, np.array([a[0], BAR_Y + 1.0, 0.0]), knots=False)
    string(s, l_hand + np.array([0.0, 2.0, 0.0]), (16.5, BAR_Y + 1.0, 0.0))
    string(s, r_hand + np.array([0.0, 2.0, 0.0]), (-16.5, BAR_Y + 1.0, 0.0))
    string(s, l_knee + np.array([0.0, 1.5, -1.0]), (7.5, BAR_Y - 1.5, -15.5))
    string(s, r_knee + np.array([0.0, 1.5, -1.0]), (-7.5, BAR_Y - 1.5, -15.5))
    string(s, (0.0, 46.0, 4.4), (0.0, BAR_Y - 0.5, 13.0))


def materials():
    return {
        "tunic": peeling(T.BLOOD, seed=1701, peel=0.3),
        "tunic_skirt": peeling(T.BLOOD, seed=1703, peel=0.4),
        "belt": T.painted(T.BONE, seed=1705, idx=3.4),
        "brass": T.metal(F.BRASS, seed=1707, rust=0.15),
        "fringe": T.shag(T.BONE, seed=1709, ragged=0.4),
        "wood": T.wood(T.PLANK, seed=1711, plank=3.0),
        "hand": peeling(T.BONE, seed=1713, peel=0.35),
        "blade": peeling(T.BONE_DARK, seed=1715, peel=0.25),
        "trousers": peeling(T.SOOT, seed=1717, peel=0.35),
        "stripe": T.painted(T.BLOOD, seed=1719, idx=3.6),
        "boot": peeling(T.COAL, seed=1721, peel=0.2),
        "face": peeling(T.PORCELAIN, seed=1723, peel=0.25, mold=0.05),
        "eye_paint": T.painted(T.COAL, seed=1725, idx=1.0),
        "pupil": T.glowing(T.TOXIC, seed=1727),
        "cheek": T.painted(T.ROT_PALE, seed=1729, idx=3.0),
        "lips": T.painted(T.BLOOD, seed=1731, idx=4.4),
        "mouthline": T.painted(T.COAL, seed=1733, idx=0.8),
        "shako": peeling(T.SOOT, seed=1735, peel=0.25),
        "visor": T.painted(T.COAL, seed=1737, idx=2.4),
        "plume": T.shag(T.BLOOD, seed=1739, ragged=0.5),
        "cross": T.rotwood(seed=1741),
        "stem": T.solid(T.BONE, seed=1743),
        "cap": T.cap(seed=1745, cell=3.0),
        "mould": T.shag(T.MOLD_PALE, seed=1747, ragged=0.8),
        "string": T.glowing(T.TOXIC, seed=1749, base_pal=T.TOXIC_DIM),
        "knot": T.glowing(T.TOXIC_DIM, seed=1751, base_pal=T.MOLD),
    }
