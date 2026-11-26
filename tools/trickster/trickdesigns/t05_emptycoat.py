"""No. 5 The Empty Coat, Hollow Lord of the Fields: a grand frock coat and hat hovering with nobody inside, lit within."""
import numpy as np

from firekit import fmats as F
from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 5
LABEL = "5A"
ID = "emptycoat"
NAME = "The Empty Coat"
TITLE = "Hollow Lord of the Fields"
MOOD = "nobody inside"
GROUP = "boss"
BLURB = ("A grand frock coat of mouldering green with brass buttons, fringed epaulettes and a blood-red sash, hovering a "
         "block over the dead furrows with nobody inside it: its high collar glows poison green from within, two eyes "
         "hang in the dark where a face should be, and its wide hat floats over the empty collar on wisps of glowing "
         "mist. It hangs its coats on every scarecrow pole in its field, and any one of them could be it; the one that "
         "laughs drifts down off its pole, reaches out with fingers of mist from its empty sleeves and swings its rusty "
         "lantern at you. About 6.5 blocks tall to the top of its hat.")

NECK_Y = 74.0
HAT_Y = 96.0


def build(s):
    # The coat's body: hollow, but stuffed with nothing but light; its skirts and long tails fading to rags.
    s.tube([(0.0, 44.0, 0.0), (0.0, 58.0, 0.0), (0.0, NECK_Y, 0.5)], [18.0, 20.0, 24.0], "coat",
           depths=[11.0, 12.0, 13.0])
    P.tatters(s, (-9.0, 46.0, 5.5), (9.0, 46.0, 5.5), 46.0, 30.0, 5, "tail", n=4, out=(0, 0, 1), seed=11)
    P.tatters(s, (-8.5, 46.0, -5.0), (8.5, 46.0, -5.0), 46.0, 16.0, 4, "tail", n=4, seed=13)
    for sg in (1.0, -1.0):
        P.tatters(s, (sg * 9.5, 46.0, -3.0), (sg * 9.5, 46.0, 4.0), 46.0, 22.0, 3, "tail", n=2, out=(sg, 0, 0),
                  seed=15)
    # Two rows of brass buttons, a blood-red sash from its left shoulder to its right hip, knotted there.
    for sg in (1.0, -1.0):
        for k in range(5):
            y = 47.0 + k * 5.5
            z = -6.05 if y < 58.0 else -6.55
            s.box((sg * 4.0, y, z), (2, 2, 1), "button")
    s.seg((8.5, 72.0, -7.0), (-8.0, 48.5, -6.4), 4, 1, "sash", side=(0.8, 0.6, 0.0))
    knot = np.array([-8.5, 47.5, -6.6])
    s.box(knot, (4, 4, 2), "sash")
    for dx, L in ((-1.0, 12.0), (1.5, 9.0)):
        s.seg(knot + np.array([dx, -1.0, -0.2]), knot + np.array([dx * 2.0, -L, -0.8]), 2, 1, "sash_rag",
              side=(1, 0, 0))
    # A short mantle cape over the shoulders, its hem in tatters.
    # (set back, so it shows over the shoulders and down the back, not across the chest)
    s.tube([(0.0, 62.0, 3.5), (0.0, NECK_Y + 1.0, 3.0)], [30.0, 25.0], "mantle", depths=[11.0, 10.0])
    P.tatters(s, (-13.0, 62.5, 6.4), (13.0, 62.5, 6.4), 62.5, 9.0, 4, "mantle_rag", n=6, out=(0, 0, 1), seed=17)
    for sg in (1.0, -1.0):
        P.tatters(s, (sg * 14.0, 62.5, 1.0), (sg * 14.0, 62.5, 5.5), 62.5, 6.0, 3, "mantle_rag", n=2,
                  out=(sg, 0, 0), seed=19)
    # Epaulettes of tarnished brass with mouldy fringes.
    for sg in (1.0, -1.0):
        ep = np.array([sg * 11.5, NECK_Y + 0.5, 1.5])
        s.box(ep, (8, 2, 9), "epaulette")
        for k in range(5):
            o = ep + np.array([sg * 4.0, -1.0, -3.6 + k * 1.8])
            s.seg(o, o + np.array([sg * 0.6, -5.0 - (k % 2) * 1.5, 0.0]), 1, 1, "fringe")

    # The high open collar, lit from within: a tall back, flared sides, lapels folded open at the front.
    s.plate((0.0, 81.0, 5.5), (0, 0, 1), (0, 1, 0), 14, 16, 2, "collar")
    s.plate((0.0, 81.0, 4.2), (0, 0, 1), (0, 1, 0), 11, 13, 1, "void")
    for sg in (1.0, -1.0):
        s.plate((sg * 6.8, 79.5, 1.5), (sg, 0.0, 0.0), (sg * 0.25, 1.0, 0.0), 10, 12, 2, "collar")
        s.plate((sg * 6.0, 77.5, -4.2), (sg * 0.9, 0.0, -1.0), (sg * 0.35, 1.0, 0.0), 5, 8, 2, "collar")
    s.box((0.0, 76.0, 1.0), (11, 5, 9), "void")
    s.box((0.0, 78.8, 1.0), (9, 1, 7), "innerglow")
    # Two eyes hanging in the dark inside the collar (set on the dark of its back, so they look out through it).
    for sg in (1.0, -1.0):
        s.box((sg * 2.6, 83.0, 3.4), (3, 2, 1), "eye")
    # Wisps of glowing mist rising out of the collar's sides, holding the hat up (clear of the eyes).
    for k, (x, z, sway) in enumerate(((-4.5, 0.0, -1.2), (4.5, 0.5, 1.2), (-4.0, 3.0, -0.8), (4.0, 2.5, 0.9),
                                      (-4.2, -2.0, 1.0), (4.3, -1.8, -1.0))):
        base = np.array([x, 78.5, z])
        top = np.array([x * 1.5, HAT_Y + 0.4, z * 1.3])
        mid = (base + top) / 2.0 + np.array([sway, 0.0, sway * 0.4])
        s.curve([base, mid, top], 4, [1.0, 1.0], "mist")
    # The wide hat floating over the empty collar.
    hat_c = np.array([0.0, HAT_Y, 0.5])
    P.brim_hat(s, hat_c, 30, 28, crown=(8.0, 4.5, 7.5), mat="hat", band="hatband", droop=2.0)

    # Empty sleeves held out before it, long fingers of glowing mist reaching out of their cuffs.
    for sg in (1.0, -1.0):
        sh = np.array([sg * 11.0, 71.0, 1.0])
        el = np.array([sg * 19.0, 66.0, -3.0])
        cuff = np.array([sg * 27.0, 63.0, -9.0])
        s.tube([sh, el, cuff], [8.0, 7.5, 7.5], "coat")
        d = cuff - el
        d /= np.linalg.norm(d)
        s.ring(cuff + d * 0.5, d, 3.8, 2, 2, "cuff", n=8)
        s.plate(cuff + d * 0.6, d, (0, 1, 0), 5, 5, 1, "void")
        side = np.cross(d, [0.0, 1.0, 0.0])
        side /= np.linalg.norm(side)
        for k, (a, b) in enumerate(((-1.5, 1.0), (-0.5, 1.5), (0.5, 1.2), (1.5, 0.6))):
            start = cuff + d * 1.0 + side * a + np.array([0.0, b - 0.5, 0.0])
            p1 = start + d * 5.0 + side * a * 0.8 + np.array([0.0, 0.5, 0.0])
            p2 = p1 + d * 4.0 + side * a * 0.6 + np.array([0.0, -3.0 - k % 2, 0.0])
            p3 = p2 + d * 1.5 + np.array([0.0, -2.5, 0.0])
            s.curve([start, p1, p2, p3], 4, [1.5, 1.0], "mist")
    # A rusty lantern hanging on a chain from its left cuff, poison light inside.
    top = np.array([27.0, 59.5, -9.0])
    links = [top + np.array([0.0, -2.0 * k, 0.0]) for k in range(6)]
    for k, (a, b) in enumerate(zip(links[:-1], links[1:])):
        s.seg(a, b + np.array([0.0, -0.4, 0.0]), 2 if k % 2 else 1, 1 if k % 2 else 2, "chain")
    lc = np.array([27.0, 43.0, -9.0])
    s.box(lc + np.array([0.0, 6.5, 0.0]), (6, 2, 6), "lantern")
    s.box(lc + np.array([0.0, 8.0, 0.0]), (3, 1, 3), "lantern")
    s.box(lc + np.array([0.0, -5.5, 0.0]), (7, 1, 7), "lantern")
    for sx in (1.0, -1.0):
        for sz in (1.0, -1.0):
            s.box(lc + np.array([sx * 2.5, 0.5, sz * 2.5]), (1, 11, 1), "lantern")
    for n in ((0, 0, -1), (0, 0, 1), (1, 0, 0), (-1, 0, 0)):
        nv = np.array(n, dtype=float)
        s.plate(lc + nv * 2.3 + np.array([0.0, 0.5, 0.0]), nv, (0, 1, 0), 4, 10, 1, "glass")
    s.blob(lc + np.array([0.0, 0.0, 0.0]), (1.5, 2.5, 1.5), "flame", slices=2)


def materials():
    return {
        "coat": T.cloth(T.COAT_GREEN, seed=501, holes=0.04),
        "tail": T.cloth(T.COAT_GREEN, seed=503, ragged=1.0, holes=0.15),
        "button": T.metal(F.BRASS, seed=505, rust=0.3),
        "sash": T.cloth(T.BLOOD, seed=507, folds=0.5),
        "sash_rag": T.cloth(T.BLOOD, seed=509, ragged=1.0),
        "mantle": T.cloth(T.SOOT, seed=511, holes=0.05),
        "mantle_rag": T.cloth(T.SOOT, seed=513, ragged=1.0, holes=0.1),
        "epaulette": T.metal(F.BRASS, seed=515, rust=0.5),
        "fringe": T.shag(T.MOLD_PALE, seed=517),
        "collar": T.cloth(T.COAT_GREEN, seed=519, folds=0.4),
        "void": T.mouth(seed=521),
        "innerglow": T.glowing(T.TOXIC, seed=523, base_pal=T.MOUTH),
        "eye": T.eye(T.EYE_TOXIC, seed=525),
        "mist": T.glowing(T.OOZE, seed=527),
        "hat": T.cloth(T.SOOT, seed=529, folds=0.5),
        "hatband": T.cloth(T.BLOOD, seed=531),
        "cuff": T.cloth(T.BONE_DARK, seed=533),
        "chain": T.metal(T.IRON, seed=535, rust=0.8),
        "lantern": T.metal(T.RUST, seed=537, rust=0.9),
        "glass": T.glass(seed=539),
        "flame": T.glowing(T.TOXIC, seed=541),
    }
