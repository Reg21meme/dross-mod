"""No. 16 The Grey Mare, the Mummer at the Door: a horse skull on a pole under a mouldy sheet, ribbons and bells."""
import math

import numpy as np

from firekit import fmats as F
from kit.paint import palette
from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 16
ID = "greymare"
NAME = "The Grey Mare"
TITLE = "the Mummer at the Door"
MOOD = "skull mummer"
GROUP = "tricksters"
BLURB = ("A midwinter mummer of the dead fields: a horse's skull on a pole held high, its jaw hanging open to snap, eyes "
         "of glowing green bottle glass, black cloth ears and a bridle hung with bells and streaming red and green "
         "ribbons, the rest of it a long mouldy sheet falling to the mud. Two bony hands come out of the sheet, one "
         "gripping the pole, one swinging a rusty lantern. It comes to the farmhouses at the edge of Blightwood's "
         "fields with its troupe of identical mares, knocking, singing, laughing through its clacking teeth; only one "
         "of the sheets has anyone inside. About 5.5 blocks tall.")

SHEET = palette("#4f4b40", "#666253", "#7f7b69", "#98947f", "#b0ac96", "#c6c2ac")       # an old sheet, yellowed
SKULL = np.array([0.0, 77.0, -7.0])                                                     # the cranium's middle


def build(s):
    # The sheet: a cone falling from under the skull to the ground over the hidden bearer, its hem in rags.
    ys = (1.0, 8.0, 16.0, 24.0, 32.0, 40.0, 47.0, 52.0, 57.0, 62.0, 66.0)
    zs = (1.0, 1.0, 1.0, 0.5, 0.5, 0.0, -0.5, -1.0, -2.0, -3.0, -4.0)
    ws = (28.0, 25.0, 22.0, 20.0, 19.0, 18.5, 19.0, 16.0, 11.0, 7.0, 4.0)
    ds = (26.0, 23.0, 20.0, 18.0, 17.0, 16.0, 16.0, 13.0, 9.0, 6.0, 4.0)
    s.tube([(0.0, y, z) for y, z in zip(ys, zs)], list(ws), "sheet", depths=list(ds))
    # Folds hanging down from the hidden bearer's shoulders, flaring out at the hem.
    for k in range(12):
        a = 2.0 * math.pi * (k + 0.25) / 12
        top = np.array([math.cos(a) * 8.6, 47.0, -0.5 + math.sin(a) * 7.4])
        bot = np.array([math.cos(a) * 13.6, 2.0, 1.0 + math.sin(a) * 12.6])
        s.seg(top, bot, 3, 2, "sheet", side=(-math.sin(a), 0.0, math.cos(a)), inflate=0.05 * (k % 2))
    for k in range(14):
        a = 2.0 * math.pi * (k + 0.5) / 14
        p = np.array([math.cos(a) * 12.0, 5.0, 1.0 + math.sin(a) * 11.0])
        out = np.array([math.cos(a), 0.0, math.sin(a)])
        s.seg(p, p + out * 1.5 + np.array([0.0, -5.0, 0.0]), 5, 1, "sheet_rag", side=(-math.sin(a), 0.0, math.cos(a)))
    for x, z, y in ((-6.0, 7.5, 34.0), (7.0, -6.5, 22.0)):
        s.seg((x, y, z), (x * 1.1, y - 9.0, z * 1.1), 3, 1, "sheet_rag", side=(1, 0, 0) if abs(z) > 5 else (0, 0, 1))

    # The pole, coming up out of the sheet's neck to the skull; a bony hand gripping it.
    s.seg((0.0, 58.0, -3.0), (0.0, 73.0, -6.5), 3, 3, "pole")
    grip = np.array([0.0, 63.0, -4.4])
    s.seg((-3.0, 57.0, -4.0), (-2.2, 62.0, -5.5), 2, 2, "hand")
    for k, dy in enumerate((-0.8, 0.6, 2.0)):
        a0 = grip + np.array([-2.0, dy, -1.4])
        a1 = grip + np.array([0.0, dy, -2.2])
        a2 = grip + np.array([1.8, dy, -1.2])
        s.seg(a0, a1, 1, 1, "hand", ext=0.4)
        s.seg(a1, a2, 1, 1, "hand", ext=0.4)
    # The other hand out of the sheet's front, a rusty lantern swinging from it, green light inside.
    s.seg((3.0, 41.0, -6.0), (6.0, 39.0, -14.0), 2, 2, "hand")
    hand = np.array([6.2, 38.6, -14.6])
    s.box(hand, (2, 2, 2), "hand")
    for dx in (-0.8, 0.2, 1.2):
        s.seg(hand + np.array([dx, 0.6, -0.8]), hand + np.array([dx, -1.2, -0.6]), 1, 1, "hand")
    lantern = hand + np.array([0.0, -9.0, 0.0])
    s.seg(hand + np.array([0.0, -1.0, 0.0]), lantern + np.array([0.0, 4.5, 0.0]), 1, 1, "lantern")
    s.ring(lantern + np.array([0.0, 4.5, 0.0]), (0, 0, 1), 1.5, 1, 1, "lantern", n=6)
    s.box(lantern + np.array([0.0, 3.2, 0.0]), (5, 1, 5), "lantern")
    s.box(lantern + np.array([0.0, -3.2, 0.0]), (5, 1, 5), "lantern")
    for dx, dz in ((-2.0, -2.0), (2.0, -2.0), (-2.0, 2.0), (2.0, 2.0)):
        s.seg(lantern + np.array([dx, -3.0, dz]), lantern + np.array([dx, 3.0, dz]), 1, 1, "lantern")
    s.box(lantern, (3, 5, 3), "lamp")
    s.box(lantern + np.array([0.0, 4.4, 0.0]), (3, 1, 3), "lantern", inflate=0.05)

    # The horse skull: a long cranium tapering to its snout, pointing forward and a little down.
    s.blob(SKULL, (5.0, 5.5, 6.5), "skull")
    snout = [SKULL + np.array([0.0, -0.5, -4.0]), SKULL + np.array([0.0, -2.5, -11.0]),
             SKULL + np.array([0.0, -4.5, -17.0]), SKULL + np.array([0.0, -5.8, -21.5])]
    widths = ((8.0, 7.0), (6.0, 5.0), (5.0, 4.0))
    for (a, b), (w, h) in zip(zip(snout[:-1], snout[1:]), widths):
        s.seg(a, b, w, h, "skull", side=(1, 0, 0), ext=0.8)
    s.seg(snout[-1], snout[-1] + np.array([0.0, -1.2, -1.5]), 4, 3, "skull", side=(1, 0, 0))
    # The nostrils, the sockets with their bottle-glass eyes, the upper teeth.
    for sg in (1.0, -1.0):
        s.box(snout[-1] + np.array([sg * 1.0, 1.4, -0.5]), (1, 1, 2), "socket")
        s.seg(SKULL + np.array([sg * 4.4, 1.0, -3.0]), SKULL + np.array([sg * 5.3, 1.0, -3.0]), 4, 4, "socket",
              side=(0, 0, 1))
        s.seg(SKULL + np.array([sg * 4.9, 1.0, -3.0]), SKULL + np.array([sg * 6.1, 1.0, -3.0]), 3, 3, "eye",
              side=(0, 0, 1))
    for k in range(6):
        t = (k + 0.5) / 6
        p = snout[1] + (snout[-1] - snout[1]) * t
        for sg in (1.0, -1.0):
            s.box(p + np.array([sg * 1.6, -2.4 + t * 0.5, 0.0]), (1, 2, 1), "tooth")
    # The lower jaw hanging open, ready to snap, its teeth up.
    for sg in (1.0, -1.0):
        hinge = SKULL + np.array([sg * 3.5, -3.5, -2.0])
        chin = SKULL + np.array([sg * 1.2, -13.0, -16.0])
        s.seg(hinge, chin, 2, 3, "skull", side=(1, 0, 0), ext=0.6)
    chin = SKULL + np.array([0.0, -13.0, -16.0])
    s.seg(chin + np.array([-1.8, 0.0, 0.0]), chin + np.array([1.8, 0.0, -2.0]), 3, 3, "skull", side=(0, 1, 0))
    for k in range(4):
        t = (k + 0.5) / 4
        for sg in (1.0, -1.0):
            p = SKULL + np.array([sg * (3.0 - 1.6 * t), -5.0 - 7.5 * t, -4.5 - 11.0 * t])
            s.box(p + np.array([0.0, 1.4, 0.0]), (1, 2, 1), "tooth")
    # Black cloth ears.
    for sg in (1.0, -1.0):
        base = SKULL + np.array([sg * 3.0, 4.5, 1.0])
        s.seg(base, base + np.array([sg * 1.5, 6.0, 2.5]), 3, 1, "ear", side=(sg, 0, 0.6))
        s.seg(base + np.array([sg * 1.5, 6.0, 2.5]), base + np.array([sg * 2.0, 8.0, 3.5]), 1, 1, "ear")
    # The bridle: a strap round the snout and over the head, bells hanging off it, a rosette on the brow.
    s.ring(snout[1] + np.array([0.0, 0.2, -1.0]), snout[2] - snout[1], 4.0, 1, 2, "strap", n=8)
    for sg in (1.0, -1.0):
        s.seg(snout[1] + np.array([sg * 3.6, 0.0, -1.0]), SKULL + np.array([sg * 4.6, 4.0, 1.5]), 2, 1, "strap",
              side=(1, 0, 0))
        for t in (0.25, 0.7):
            p = snout[1] + np.array([sg * 3.6, 0.0, -1.0]) + (SKULL + np.array([sg * 4.6, 4.0, 1.5]) -
                                                                snout[1] - np.array([sg * 3.6, 0.0, -1.0])) * t
            s.seg(p + np.array([sg * 0.6, 0.0, 0.0]), p + np.array([sg * 0.8, -2.0, 0.0]), 1, 1, "strap")
            s.box(p + np.array([sg * 0.8, -3.0, 0.0]), (2, 2, 2), "bell")
    s.seg(SKULL + np.array([-4.8, 4.6, 1.0]), SKULL + np.array([4.8, 4.6, 1.0]), 2, 1, "strap", side=(0, 0, 1))
    s.box(SKULL + np.array([0.0, 3.5, -6.2]), (3, 3, 1), "ribbon_r")
    s.box(SKULL + np.array([0.0, 3.5, -6.6]), (1, 1, 1), "bell")
    # Ribbons streaming from the back of its head down over the sheet.
    for k, (x, mat) in enumerate(((-3.5, "ribbon_r"), (-1.5, "ribbon_g"), (1.0, "ribbon_r"), (3.0, "ribbon_g"))):
        top = SKULL + np.array([x, 4.0, 3.5])
        ctrl = [top, top + np.array([x * 0.4, -6.0, 3.5]), top + np.array([x * 0.9, -16.0, 7.5 + k * 0.4]),
                top + np.array([x * 1.4, -28.0 - (k % 2) * 4.0, 10.5 + k * 0.3])]
        P.ribbon(s, ctrl, 2, mat, n=5)


def materials():
    return {
        "sheet": T.cloth(SHEET, seed=1601, folds=1.4, holes=0.03),
        "sheet_rag": T.cloth(SHEET, seed=1603, ragged=1.0, holes=0.08),
        "pole": T.rotwood(seed=1605),
        "hand": T.bone(T.BONE_DARK, seed=1607),
        "lantern": T.metal(T.RUST, seed=1609, rust=0.8),
        "lamp": T.glowing(T.TOXIC, seed=1611),
        "skull": T.bone(T.BONE, seed=1613, cracks=0.3),
        "socket": T.mouth(seed=1615),
        "eye": T.glowing(T.EYE_TOXIC, seed=1617),
        "tooth": T.teeth(seed=1619),
        "ear": T.cloth(T.SOOT, seed=1621, folds=0.4),
        "strap": T.cloth(T.BURLAP_DARK, seed=1623, folds=0.2),
        "bell": T.metal(F.BRASS, seed=1625, rust=0.4),
        "ribbon_r": T.cloth(T.BLOOD, seed=1627, folds=0.4),
        "ribbon_g": T.cloth(T.TOXIC_DIM, seed=1629, folds=0.4),
    }
