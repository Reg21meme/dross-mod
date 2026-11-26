"""No. 7 Grinning Cap, the Toadstool Who Laughs: a giant Blightcap with a huge grin across its stem, on root feet."""
import numpy as np

from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 7
ID = "grinningcap"
NAME = "Grinning Cap"
TITLE = "the Toadstool Who Laughs"
MOOD = "toadstool"
GROUP = "mimics"
BLURB = ("A Blightcap grown far too big: a domed cap of deep poison green with beige spots, a thick pale stem leaning on "
         "stubby root feet, a ragged veil hanging round it, and across the stem under the cap a grin as wide as a door, "
         "rows of little bone teeth round a throat of poison light, two slit eyes peering out from under the brim. It "
         "stands still in a fairy ring of ordinary Blightcaps in a glade of Blightwood, and every little cap in the ring "
         "is one of its copies; step into the ring and they all start to giggle, then it lurches up on its roots and "
         "grabs with its knobbly arms. About 5.5 blocks tall.")

FREE = ("smallcap", "smallstem")

STEM = [(0.0, 0.0, 2.0), (1.0, 30.0, 0.5), (2.0, 63.0, -1.0)]
STEM_W = [26.0, 22.0, 19.0]
STEM_D = [24.0, 21.0, 18.0]
RIM_Y = 62.0
CAP = np.array([2.0, RIM_Y, -1.0])


def stem_front(y):
    """The stem's front face (z) and middle (x) at height y (its narrow full-depth box)."""
    if y <= 30.0:
        t = y / 30.0
        x = 0.0 + t * 1.0
        z = 2.0 - t * 1.5
        d = (STEM_D[0] + STEM_D[1]) / 2.0
    else:
        t = (y - 30.0) / 33.0
        x = 1.0 + t * 1.0
        z = 0.5 - t * 1.5
        d = (STEM_D[1] + STEM_D[2]) / 2.0
    return x, z - d / 2.0


def build(s):
    # The stem, leaning a little, on stubby root feet splayed into the dirt.
    s.tube(STEM, STEM_W, "stem", depths=STEM_D, side=(1.0, 0.0, 0.0))
    for k in range(6):
        a = 2.0 * np.pi * (k + 0.3) / 6
        d = np.array([np.cos(a), 0.0, np.sin(a)])
        top = np.array([0.0, 7.0, 2.0]) + d * 9.0
        knee = np.array([0.0, 3.0, 2.0]) + d * 15.0
        toe = np.array([0.0, -1.0, 2.0]) + d * 20.0
        s.taper([top, knee, toe], [7.0, 5.0, 3.0], "root")
    # The domed cap and its drooping rim, the gills under it.
    # (the top half of a squat ellipsoid on its rim: a dome, not a drum)
    s.blob(CAP, (34.0, 22.0, 32.0), "cap", slices=8, cut_below=RIM_Y + 0.5)
    s.blob(CAP + np.array([0.0, 0.5, 0.0]), (36.0, 1.5, 34.0), "cap", slices=1)
    s.plate(CAP + np.array([0.0, -1.2, 0.0]), (0, 1, 0), (0, 0, -1), 58, 54, 1, "gills")
    # A ragged veil round the stem under its eyes, torn away at the front by the grin.
    s.ring((1.8, 49.5, -0.7), (0, 1, 0), 10.3, 2, 3, "veil", n=12)
    for k in range(9):
        a = np.radians(-30.0 + k * 30.0)                      # round its sides and back (front is -z: 270 degrees)
        d = np.array([np.cos(a), 0.0, np.sin(a)])
        p = np.array([1.8, 49.0, -0.7]) + d * (10.8 + 0.15 * (k % 2))
        s.plate(p + np.array([0.0, -3.5, 0.0]) + d * 0.6, d, (d[0] * 0.15, 1.0, d[2] * 0.15), 5, 7, 1, "veil_rag")

    # The grin: as wide as a door across the stem, dark, rows of little bone teeth top and bottom, a throat of light.
    gy = 39.0
    gx, gz = stem_front(gy)
    centre = np.array([gx, gy, gz - 0.4])
    P.grin(s, centre, 9.5, 3.0, (0, 0, -1), mat="mouth", w=2, h=6, n=9, wrap=3.0)
    P.grin(s, centre + np.array([0.0, 0.0, -0.3]), 8.0, 2.6, (0, 0, -1), mat="throat", w=2, h=1, n=9, wrap=2.4)
    for i in range(10):
        t = -1.0 + 2.0 * (i + 0.5) / 10
        x = t * 8.8
        lift = 3.0 * t * t
        z = centre[2] - 1.2 + 3.0 * t * t
        s.cone(np.array([gx + x, gy + lift + 3.0, z]), np.array([gx + x, gy + lift + 0.8, z]), 1, "tooth",
               w1=1.0, steps=1)
        s.cone(np.array([gx + x * 0.95, gy + lift * 0.9 - 3.0, z]),
               np.array([gx + x * 0.95, gy + lift * 0.9 - 1.0, z]), 1, "tooth", w1=1.0, steps=1)
    # Two slit eyes peering out from under the brim, slanting in.
    ex, ez = stem_front(54.5)
    for sg in (1.0, -1.0):
        c = np.array([ex + sg * 4.0, 54.5, ez - 0.4])
        s.seg(c + np.array([-sg * 2.2, 0.8, 0.0]), c + np.array([sg * 2.2, -0.6, 0.0]), 2, 2, "eye", side=(0, 1, 0))

    # Knobbly root arms, twig hands grasping.
    for sg in (1.0, -1.0):
        sh = np.array([sg * 10.0, 33.0, 0.0])
        el = np.array([sg * 19.0, 26.0, -6.0])
        hand = np.array([sg * 21.0, 33.0, -14.0])
        s.taper([sh, el, hand], [6.0, 4.5, 3.5], "root")
        for knob in (el, (sh + el) / 2.0 + np.array([0.0, -1.0, 0.0])):
            s.blob(knob, (3.0, 3.0, 3.0), "root", slices=2)
        for k, (a, b) in enumerate(((-1.5, 1.5), (0.0, 2.0), (1.5, 1.5), (sg * 2.5, -0.5))):
            knuck = hand + np.array([a, b + 1.5, -2.0])
            tip = knuck + np.array([a * 0.6, 2.5, -2.5])
            curl = tip + np.array([0.0, -1.0, 1.8])
            s.seg(hand, knuck, 1, 1, "twig")
            s.seg(knuck, tip, 1, 1, "twig")
            s.seg(tip, curl, 1, 1, "twig")

    # Little Blightcaps sprouting round its feet: its copies.
    for k, (r, ang, h, cr) in enumerate(((23.0, 10.0, 4.0, 3.5), (25.0, 70.0, 3.0, 2.5), (22.0, 140.0, 5.0, 4.0),
                                         (26.0, 200.0, 3.0, 3.0), (24.0, 255.0, 4.0, 3.0), (27.0, 315.0, 2.0, 2.5))):
        a = np.radians(ang)
        base = np.array([np.cos(a) * r, -1.0, 2.0 + np.sin(a) * r])
        s.seg(base, base + np.array([0.0, h + 1.0, 0.0]), max(1.0, cr * 0.6), max(1.0, cr * 0.6), "smallstem")
        s.blob(base + np.array([0.0, h + 1.8, 0.0]), (cr, 1.3, cr), "smallcap", slices=1)


def materials():
    return {
        "stem": T.stem(seed=701),
        "root": T.solid(T.BONE_DARK, seed=703, idx=2.6),
        "cap": T.cap(seed=705, cell=7.0, density=0.5),
        "gills": T.gills(seed=707),
        "veil": T.cloth(T.BONE, seed=709, folds=0.5),
        "veil_rag": T.cloth(T.BONE, seed=711, ragged=1.0, holes=0.12),
        "mouth": T.mouth(seed=713),
        "throat": T.glowing(T.TOXIC, seed=715, base_pal=T.MOUTH),
        "tooth": T.teeth(seed=717),
        "eye": T.eye(T.EYE_TOXIC, seed=719),
        "twig": T.rotwood(seed=721),
        "smallstem": T.stem(seed=723),
        "smallcap": T.cap(seed=725, cell=2.5),
    }
