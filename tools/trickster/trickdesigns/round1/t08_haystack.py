"""No. 8 The Haystack King, Lord of the Last Sheaf: a stack of rotting hay bales with a grin opened between them."""
import numpy as np

from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 8
ID = "haystack"
NAME = "Haystack King"
TITLE = "Lord of the Last Sheaf"
MOOD = "hay mimic"
GROUP = "mimics"
BLURB = ("A tower of rotting hay bales, black rot seeping up from the bottom and mould furring the top, a mouldy sackcloth "
         "hood draped over the topmost bale and a crown of plaited straw tied with a red ribbon on it. Between the "
         "bales a grin opens, poison light glowing inside it behind teeth of straw, and two green eyes peer out from "
         "under the hood. It stands in the last field Blightwood's farmers ever mowed, one more haystack among the "
         "others; when you pass it laughs, its straw-rope arms swing a pitchfork and a sickle, and its bales tumble "
         "apart into a crowd of smaller hay-men. About 4.5 blocks tall.")

# The bales (centre, size, which way their straws run: 0 along x, 2 along z).
BALES = (
    ((-12.0, 10.0, 0.0), (25, 20, 44), 2),     # the bottom two, side by side
    ((12.0, 10.5, 0.0), (25, 21, 44), 2),
    ((0.0, 27.0, -10.5), (50, 16, 21), 0),     # the middle two, across them: the front one lower (its lower jaw)
    ((0.0, 30.0, 9.5), (50, 24, 21), 0),
    ((0.0, 51.0, -1.0), (32, 20, 40), 2),      # the top one (its head)
)
MOUTH_Y = (35.0, 41.0)
FRONT_Z = -21.0
TOP_Y = 61.0


def build(s):
    for k, (c, size, axis) in enumerate(BALES):
        s.box(c, size, "bale_z" if axis == 2 else "bale_x")
    # Straws poking out of the bales here and there.
    for k, (p, d) in enumerate((((-23.0, 18.0, -21.0), (-0.5, 0.4, -1.0)), ((22.0, 6.0, 21.5), (0.4, 0.2, 1.0)),
                                ((24.5, 30.0, -12.0), (1.0, 0.3, -0.2)), ((-24.5, 26.0, 8.0), (-1.0, 0.2, 0.3)),
                                ((-15.0, 58.0, -20.5), (-0.4, 0.6, -1.0)))):
        P.straw_burst(s, p, d, n=4, length=5.0, spread=0.5, mat="straw", seed=k, droop=0.2)

    # The grin between the middle and top bales: a dark mouth, a curve of poison light in it, teeth of straw.
    my = (MOUTH_Y[0] + MOUTH_Y[1]) / 2.0
    s.box((0.0, my, -9.5), (30, MOUTH_Y[1] - MOUTH_Y[0] + 1, 17), "mouth")
    P.grin(s, (0.0, my - 1.0, FRONT_Z + 3.0), 13.5, 1.6, (0, 0, -1), mat="mouthglow", w=2, h=2, n=8)
    for k, x in enumerate(np.linspace(-14.0, 14.0, 9)):
        top = np.array([x, MOUTH_Y[1] + 0.5, FRONT_Z + 0.8])
        s.cone(top, top + np.array([0.0, -3.0 - (k % 2) * 1.0, -0.3]), 2, "tooth", w1=1.0, steps=2)
    for k, x in enumerate(np.linspace(-12.0, 12.0, 6)):
        bot = np.array([x, MOUTH_Y[0] - 0.5, FRONT_Z + 1.5])
        s.cone(bot, bot + np.array([0.0, 2.5 + (k % 2) * 0.5, -0.3]), 2, "tooth", w1=1.0, steps=1)

    # The hood: mouldy sackcloth over the top bale, down its sides, and down its back to near the ground.
    s.box((0.0, TOP_Y + 0.8, 0.0), (34, 1, 46), "hood")
    for sg in (1.0, -1.0):
        s.plate((sg * 16.6, 52.5, -1.0), (sg, 0, 0), (0, 1, 0), 40, 17, 1, "hood_rag")
    s.plate((0.0, 35.0, 22.7), (0, 0, 1), (0, 1, 0), 34, 54, 1, "hood_rag")
    s.plate((0.0, 59.0, -22.6), (0, 0, -1), (0, 1, 0), 34, 5, 1, "hood_rag")
    # The eyes, peering out of the shadow under the hood's edge.
    s.plate((0.0, 53.5, FRONT_Z - 0.4), (0, 0, -1), (0, 1, 0), 26, 5, 1, "mouth")
    for sg in (1.0, -1.0):
        P.glow_eye(s, (sg * 6.0, 53.5, FRONT_Z - 1.1), (4, 3), (0, 0, -1), mat="eye")

    # A crown of plaited straw with a red ribbon round it, the ribbon's tails trailing down its back.
    cc = np.array([0.0, TOP_Y + 2.0, -1.0])
    s.ring(cc, (0, 1, 0), 9.0, 2, 3, "plait", n=10)
    s.ring(cc + np.array([0.0, 0.5, 0.0]), (0, 1, 0), 9.7, 1, 2, "ribbon", n=10, phase=0.5)
    for k in range(10):
        a = 2.0 * np.pi * (k + 0.5) / 10
        base = cc + np.array([np.cos(a) * 9.0, 0.5, np.sin(a) * 9.0])
        tip = base + np.array([np.cos(a) * 1.5, 6.0 + (k % 2) * 3.0, np.sin(a) * 1.5])
        s.cone(base, tip, 3, "plait", w1=1.0, steps=2)
    for sg in (1.0, -1.0):
        P.ribbon(s, [cc + np.array([sg * 3.0, 0.5, 9.4]), cc + np.array([sg * 4.0, -1.0, 13.0]),
                     cc + np.array([sg * 5.0, -6.0, 17.5]), cc + np.array([sg * 6.5, -14.0, 23.6])], 3, "ribbon", n=4)

    # Arms of twisted straw rope from the middle bales, reaching down and forward.
    for sg in (1.0, -1.0):
        sh = np.array([sg * 24.5, 31.0, 0.0])
        el = np.array([sg * 33.0, 24.0, -12.0])
        hand = np.array([sg * 35.0, 15.0, -24.0])
        s.curve([sh - np.array([sg * 2.0, 0.0, 0.0]), sh, el, hand], 5, [7.0, 6.0, 5.0], "rope_arm")
        for t in (0.25, 0.5, 0.75):
            p = el + (hand - el) * (t - 0.5) * 2.0 if t > 0.5 else sh + (el - sh) * t * 2.0
            d = (hand - el) if t > 0.5 else (el - sh)
            s.ring(p, d, 3.3, 1, 2, "twine", n=6)
        s.blob(hand, (3.5, 3.5, 3.5), "rope_arm", slices=2)
    # The pitchfork in its left fist.
    hl = np.array([35.0, 15.0, -24.0])
    head = hl + np.array([1.0, -4.0, -10.0])
    s.seg(hl + np.array([-0.5, 2.0, 3.0]), head, 2, 2, "haft")
    s.seg(head + np.array([-5.0, 0.0, 0.0]), head + np.array([5.0, 0.0, 0.0]), 2, 2, "rust")
    for dx in (-4.0, 0.0, 4.0):
        s.cone(head + np.array([dx, 0.0, -0.5]), head + np.array([dx * 1.1, -2.0, -11.0]), 2, "rust", w1=1.0)
    # The sickle in its right.
    hr = np.array([-35.0, 15.0, -24.0])
    s.seg(hr + np.array([0.0, 3.0, 2.0]), hr + np.array([0.0, -2.0, -5.0]), 2, 2, "haft")
    blade = [hr + np.array([0.0, -2.0, -5.0]), hr + np.array([-2.0, 2.0, -10.0]), hr + np.array([-3.0, 3.0, -16.0]),
             hr + np.array([-2.0, -1.0, -20.0])]
    for a, b in zip(blade[:-1], blade[1:]):
        s.seg(a, b, 1, 3, "rust", side=(1, 0, 0), ext=0.5)


def materials():
    return {
        "bale_x": T.hay(T.STRAW, seed=801, axis=0, rot=0.15),
        "bale_z": T.hay(T.STRAW, seed=803, axis=2, rot=0.5),
        "straw": T.shag(T.STRAW_DEAD, seed=805),
        "mouth": T.mouth(seed=807),
        "mouthglow": T.glowing(T.TOXIC, seed=809, base_pal=T.MOUTH),
        "tooth": T.stalks(T.STRAW, seed=811, mold=0.0),
        "hood": T.cloth(T.MOLD, seed=813, holes=0.05),
        "hood_rag": T.cloth(T.MOLD, seed=815, ragged=1.0, holes=0.08),
        "eye": T.eye(T.EYE_TOXIC, seed=817),
        "plait": T.woven(T.STRAW, seed=819, strand=1.5),
        "ribbon": T.cloth(T.BLOOD, seed=821, folds=0.4),
        "rope_arm": T.stalks(T.STRAW_DEAD, seed=823, strand=1.5),
        "twine": T.shag(T.BURLAP_DARK, seed=825, ragged=0.0),
        "haft": T.rotwood(seed=827),
        "rust": T.metal(T.RUST, seed=829, rust=0.9),
    }
