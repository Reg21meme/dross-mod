"""No. 5F The Patchwork Coat: the Empty Coat sewn from scarecrow rags, straw at every seam, a sackcloth hood of darkness."""
import numpy as np

from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 5.5
LABEL = "5F"
ID = "patchcoat"
NAME = "Patchwork Coat"
TITLE = "the Coat of a Hundred Scarecrows"
MOOD = "rag and straw"
GROUP = "boss"
BLURB = ("The Empty Coat sewn together from the rags of every scarecrow it has ever stripped: burlap, faded red, "
         "mouldering green and soot-black patches held with big cross-stitches, dead straw sticking out of every seam, "
         "a necklace of little crow skulls, and instead of a hat a deep sackcloth hood with nothing inside but darkness "
         "and two green eyes under a stitched brow. It drifts through its dead field among the bare scarecrow poles "
         "it robbed, and in the dark it is just one more heap of rags; when it laughs it rises off the furrows and stabs "
         "with a rusty pitchfork gripped in a hand of glowing mist. About 7 blocks tall with its pitchfork.")

NECK_Y = 74.0
HOOD = np.array([0.0, 84.0, 1.5])
HOOD_R = (9.0, 10.0, 9.0)


def xstitch(s, center, normal, up, size=2.0, mat="thread"):
    """A big cross-stitch on a surface facing `normal` (two thin diagonal threads)."""
    n = np.asarray(normal, dtype=float)
    n = n / np.linalg.norm(n)
    u = np.asarray(up, dtype=float)
    u = u - np.dot(u, n) * n
    u = u / np.linalg.norm(u)
    side = np.cross(u, n)
    c = np.asarray(center, dtype=float) + n * 0.6
    for a, depth in ((1.0, 0.0), (-1.0, 0.35)):
        o = c + n * depth
        s.seg(o - side * size * 0.5 - u * size * 0.5 * a, o + side * size * 0.5 + u * size * 0.5 * a, 1, 1, mat,
              side=n, inflate=0.05 * (a > 0))


def patch(s, center, normal, w, h, mat, stitches=3, up=(0, 1, 0)):
    """A patch of rag sewn onto the coat: a plate with cross-stitches along its top and bottom edges."""
    n = np.asarray(normal, dtype=float)
    n = n / np.linalg.norm(n)
    c = np.asarray(center, dtype=float)
    s.plate(c, n, up, w, h, 1, mat)
    u = np.asarray(up, dtype=float)
    side = np.cross(u, n)
    for k in range(stitches):
        t = (k + 0.5) / stitches - 0.5 if stitches > 1 else 0.0
        xstitch(s, c + side * t * (w - 2.5) + u * (h * 0.5 - 0.8) + n * (0.2 + 0.7 * (k % 2)), n, up, 1.6)


def build(s):
    # The coat's body: burlap, hollow and lit within; its skirts in tatters of every rag it stole.
    s.tube([(0.0, 44.0, 0.0), (0.0, 58.0, 0.0), (0.0, NECK_Y, 0.5)], [18.0, 20.0, 24.0], "coat",
           depths=[11.0, 12.0, 13.0])
    for mat, x0, x1, seed in (("tail_burlap", -9.0, -3.0, 21), ("tail_red", -3.0, 3.0, 23),
                              ("tail_green", 3.0, 9.0, 25)):
        P.tatters(s, (x0, 46.0, 5.5), (x1, 46.0, 5.5), 46.0, 30.0, 4, mat, n=2, out=(0, 0, 1), seed=seed)
        P.tatters(s, (x0 * 0.94, 46.0, -5.0), (x1 * 0.94, 46.0, -5.0), 46.0, 16.0, 3, mat, n=2, seed=seed + 1)
    for sg, mat in ((1.0, "tail_red"), (-1.0, "tail_green")):
        P.tatters(s, (sg * 9.5, 46.0, -3.0), (sg * 9.5, 46.0, 4.0), 46.0, 22.0, 3, mat, n=2, out=(sg, 0, 0), seed=27)
    # Patches sewn over its front and sides, straw poking out where they meet.
    for c, w, h, mat in (((-2.0, 54.0, -6.1), 7, 7, "patch_red"), ((3.0, 61.5, -6.35), 6, 6, "patch_green"),
                         ((-3.5, 63.0, -6.4), 4, 5, "patch_soot"), ((2.5, 44.5, -6.0), 5, 4, "patch_dark")):
        patch(s, c, (0, 0, -1), w, h, mat, stitches=2 if w > 5 else 1)
    for sg, mat, y in ((1.0, "patch_soot", 52.0), (-1.0, "patch_red", 60.0)):
        patch(s, (sg * 10.1, y, 0.5), (sg, 0, 0), 6, 7, mat, stitches=2)
    for p0, d in (((5.5, 55.0, -6.0), (0.6, -0.3, -1.0)), ((-5.5, 58.0, -6.0), (-0.6, -0.2, -1.0)),
                  ((0.0, 44.5, -5.5), (0.0, -1.0, -0.6)), ((9.5, 64.0, -3.0), (1.0, -0.4, -0.3)),
                  ((-9.0, 48.0, -3.0), (-1.0, -0.5, -0.2))):
        P.straw_burst(s, p0, d, n=4, length=4.5, spread=0.6, seed=int(p0[1]))
    # A rope belt at its waist, a tuft of straw and a rag hanging from its knot.
    s.tube([(0.0, 48.0, 0.0), (0.0, 50.0, 0.0)], [20.0, 20.0], "rope", depths=[12.5, 12.5], ext=0.0)
    knot = np.array([5.0, 48.5, -6.6])
    s.box(knot, (3, 3, 2), "rope")
    P.straw_burst(s, knot + np.array([0.0, -1.0, -0.5]), (0.2, -1.0, -0.3), n=5, length=6.0, seed=3)
    s.seg(knot + np.array([-1.0, -1.0, -0.3]), knot + np.array([-1.5, -11.0, -0.8]), 3, 1, "tail_red", side=(1, 0, 0))
    # Bone buttons, mismatched.
    for k in range(4):
        y = 52.0 + k * 5.0
        s.box((-0.3 if k % 2 else 0.3, y, -6.6 if y > 58.0 else -6.3), (2, 2, 1), "button")
    # A short sooty mantle over the shoulders, its hem in tatters with straw.
    s.tube([(0.0, 62.0, 3.5), (0.0, NECK_Y + 1.0, 3.0)], [30.0, 25.0], "mantle", depths=[11.0, 10.0])
    P.tatters(s, (-13.0, 62.5, 6.4), (13.0, 62.5, 6.4), 62.5, 9.0, 4, "mantle_rag", n=6, out=(0, 0, 1), seed=17)
    for sg in (1.0, -1.0):
        P.straw_burst(s, (sg * 13.5, 70.0, 2.0), (sg, 0.3, 0.1), n=5, length=5.0, spread=0.7, seed=int(sg + 9))

    # The deep sackcloth hood instead of a hat: nothing inside but darkness, two green eyes under a stitched brow.
    s.blob(HOOD, HOOD_R, "hood", slices=7)
    tip = [HOOD + np.array([0.0, 8.5, 2.0]), HOOD + np.array([0.5, 11.5, 6.0]), HOOD + np.array([1.0, 10.0, 10.5]),
           HOOD + np.array([1.5, 6.5, 12.5])]
    for k, (a, b) in enumerate(zip(tip[:-1], tip[1:])):
        s.seg(a, b, 5 - k, 5 - k, "hood", ext=0.5)
    fz = HOOD[2] - HOOD_R[0] - 0.5
    s.plate((0.0, HOOD[1] - 1.0, fz + 1.4), (0, 0, -1), (0, 1, 0), 9, 11, 2, "void")
    s.seg((-5.5, HOOD[1] + 5.0, fz + 0.9), (5.5, HOOD[1] + 5.0, fz + 0.9), 3, 3, "rim", side=(0, 1, 0))
    for sg in (1.0, -1.0):
        s.seg((sg * 5.5, HOOD[1] + 5.0, fz + 0.9), (sg * 5.0, HOOD[1] - 7.0, fz + 1.4), 3, 3, "rim")
        s.box((sg * 2.5, HOOD[1] - 0.5, fz + 0.15), (3, 2, 1), "eye")
        s.seg((sg * 1.0, HOOD[1] + 2.3, fz + 0.2), (sg * 4.5, HOOD[1] + 1.4, fz + 0.2), 1, 1, "thread",
              side=(0, 0, -1))
    for x in (-4.0, -1.3, 1.3, 4.0):
        xstitch(s, (x, HOOD[1] + 5.0, fz - 0.4), (0, 0, -1), (0, 1, 0), 2.0)
    for p0, w, h, mat in (((5.6, HOOD[1] + 3.0, HOOD[2] - 6.8), 4, 4, "patch_red"),
                          ((-6.0, HOOD[1] - 3.5, HOOD[2] - 6.5), 4, 5, "patch_green")):
        n = np.array([p0[0] * 0.12, 0.0, -1.0])
        patch(s, p0, n, w, h, mat, stitches=1)
    P.straw_burst(s, HOOD + np.array([-6.5, 6.5, 4.0]), (-0.6, 0.8, 0.3), n=4, length=4.0, seed=31)

    # A necklace of little crow skulls on a cord across its chest.
    cord = [np.array([-7.5, 74.5, -4.8]), np.array([-4.5, 71.0, -7.0]), np.array([0.0, 69.0, -7.3]),
            np.array([4.5, 71.0, -7.0]), np.array([7.5, 74.5, -4.8])]
    s.curve(cord, 8, [1.0, 1.0], "cord")
    for k, t in enumerate((0.3, 0.5, 0.7)):
        i = t * (len(cord) - 1)
        a = cord[int(i)]
        b = cord[min(int(i) + 1, len(cord) - 1)]
        p = a + (b - a) * (i - int(i))
        sk = p + np.array([0.0, -2.2, -0.9])
        s.seg(p, sk + np.array([0.0, 1.0, 0.0]), 1, 1, "cord")
        s.blob(sk, (1.6, 1.5, 1.8), "skull", slices=2)
        s.seg(sk + np.array([0.0, -0.3, -1.4]), sk + np.array([0.0, -2.6, -3.0]), 1, 1, "beak")
        for sg in (1.0, -1.0):
            s.box(sk + np.array([sg * 1.0, 0.3, -1.3]), (1, 1, 1), "socket")

    # Mismatched sleeves held out: a red one and a green one, straw and mist fingers spilling from the cuffs.
    for sg, mat in ((1.0, "sleeve_red"), (-1.0, "sleeve_green")):
        sh = np.array([sg * 11.0, 71.0, 1.0])
        el = np.array([sg * 19.0, 66.0, -3.0])
        cuff = np.array([sg * 27.0, 63.0, -9.0])
        s.tube([sh, el, cuff], [8.0, 7.5, 7.5], mat)
        d = cuff - el
        d /= np.linalg.norm(d)
        s.ring(cuff + d * 0.5, d, 3.8, 2, 2, "rope", n=8)
        s.plate(cuff + d * 0.6, d, (0, 1, 0), 5, 5, 1, "void")
        xstitch(s, (sg * 15.0, 69.5, -0.5), (sg * 0.5, 0.8, -0.3), (0, 0, -1), 2.0)
        P.straw_burst(s, cuff + d * 0.3 + np.array([0.0, -2.0, 0.0]), (d[0], -1.0, d[2]), n=4, length=5.0,
                      seed=int(sg + 13))
        side = np.cross(d, [0.0, 1.0, 0.0])
        side /= np.linalg.norm(side)
        if sg > 0:
            # Its left hand: open fingers of glowing mist.
            for k, (a, b) in enumerate(((-1.5, 1.0), (-0.5, 1.5), (0.5, 1.2), (1.5, 0.6))):
                start = cuff + d * 1.0 + side * a + np.array([0.0, b - 0.5, 0.0])
                p1 = start + d * 5.0 + side * a * 0.8 + np.array([0.0, 0.5, 0.0])
                p2 = p1 + d * 4.0 + side * a * 0.6 + np.array([0.0, -3.0 - k % 2, 0.0])
                p3 = p2 + d * 1.5 + np.array([0.0, -2.5, 0.0])
                s.curve([start, p1, p2, p3], 4, [1.5, 1.0], "mist")
    # Its right hand: mist fingers curled round the haft of a rusty pitchfork.
    haft = np.array([-30.5, 62.0, -12.5])
    s.seg(haft + np.array([0.0, -34.0, 1.5]), haft + np.array([0.0, 40.0, -1.5]), 2, 2, "haft")
    head = haft + np.array([0.0, 40.0, -1.5])
    s.seg(head + np.array([-4.5, 0.0, 0.0]), head + np.array([4.5, 0.0, 0.0]), 2, 2, "fork", side=(0, 0, 1))
    for dx in (-4.0, 0.0, 4.0):
        s.cone(head + np.array([dx, 0.5, 0.0]), head + np.array([dx * 1.1, 11.0, -0.5]), 2, "fork", w1=1.0)
    cuff_r = np.array([-27.0, 63.0, -9.0])
    for k, y in enumerate((65.0, 63.0, 61.0)):
        a = cuff_r + np.array([-1.0, y - 63.0, -1.0])
        b = np.array([haft[0] + 1.5, y + 0.5, haft[2] + 1.5])
        c = np.array([haft[0] - 1.6, y, haft[2] - 0.2])
        e = np.array([haft[0] + 0.5, y - 0.8, haft[2] - 1.8])
        s.curve([a, b, c, e], 4, [1.5, 1.0], "mist")


def materials():
    return {
        "coat": T.cloth(T.BURLAP, seed=5501, holes=0.03),
        "tail_burlap": T.cloth(T.BURLAP, seed=5503, ragged=1.0, holes=0.12),
        "tail_red": T.cloth(T.BLOOD, seed=5505, ragged=1.0, holes=0.12),
        "tail_green": T.cloth(T.COAT_GREEN, seed=5507, ragged=1.0, holes=0.12),
        "patch_red": T.cloth(T.BLOOD, seed=5509, folds=0.4),
        "patch_green": T.cloth(T.COAT_GREEN, seed=5511, folds=0.4),
        "patch_soot": T.cloth(T.SOOT, seed=5513, folds=0.4),
        "patch_dark": T.cloth(T.BURLAP_DARK, seed=5515, folds=0.4),
        "thread": T.solid(T.BONE_DARK, seed=5517, idx=3.0),
        "straw": T.shag(T.STRAW_DEAD, seed=5519),
        "rope": T.shag(T.BURLAP_DARK, seed=5521, ragged=0.0),
        "button": T.bone(seed=5523),
        "mantle": T.cloth(T.SOOT, seed=5525, holes=0.05),
        "mantle_rag": T.cloth(T.SOOT, seed=5527, ragged=1.0, holes=0.1),
        "hood": T.cloth(T.BURLAP, seed=5529, folds=0.7, holes=0.02),
        "rim": T.cloth(T.BURLAP_DARK, seed=5531, folds=0.3),
        "void": T.mouth(seed=5533),
        "eye": T.eye(T.EYE_TOXIC, seed=5535),
        "cord": T.solid(T.BURLAP_DARK, seed=5537, idx=2.0),
        "skull": T.bone(seed=5539),
        "beak": T.solid(T.BONE_DARK, seed=5541, idx=2.0),
        "socket": T.mouth(seed=5543),
        "sleeve_red": T.cloth(T.BLOOD, seed=5545, holes=0.05),
        "sleeve_green": T.cloth(T.COAT_GREEN, seed=5547, holes=0.05),
        "mist": T.glowing(T.OOZE, seed=5549),
        "haft": T.rotwood(seed=5551),
        "fork": T.metal(T.RUST, seed=5553, rust=0.9),
    }
