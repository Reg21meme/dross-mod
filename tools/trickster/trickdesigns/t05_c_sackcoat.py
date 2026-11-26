"""No. 5C The Sack Coat: the Empty Coat with a burlap sack head floating over its collar and a scythe in floating gloves."""
import math

import numpy as np

from firekit import fmats as F
from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 5.2
LABEL = "5C"
ID = "sackcoat"
NAME = "The Sack Coat"
TITLE = "Hollow Lord of the Fields"
MOOD = "sack head"
GROUP = "boss"
BLURB = ("The Empty Coat wearing a scarecrow's head: a grand mouldering coat with brass buttons, fringed epaulettes and a "
         "blood-red sash, hovering over the dead furrows with nobody inside, its collar glowing poison green; over it, "
         "joined only by wisps of glowing mist, floats a burlap sack tied off at the neck, a grin stitched far too wide "
         "with green light shining through it, and its hat sits on the sack. Two stuffed work gloves float at its cuffs, "
         "gripping a rusty scythe across its body. It stands in its field with the scarecrows, the sack drooping like "
         "theirs; the one whose sack lifts and laughs swings the scythe. About 7.3 blocks tall to the top of its hat.")

NECK_Y = 74.0
SACK = np.array([0.0, 102.0, 0.5])
SACK_R = (8.5, 9.0, 8.0)
SACK_SLICES = 6
CROSS = 0.62


def sack_front(x, y):
    """The z of the sack's front face at (x, y), exactly as Shape.blob builds it (its stepped slices, crossed boxes)."""
    rx, ry, rz = SACK_R
    t = float(max(1, int(round(2.0 * ry / SACK_SLICES))))
    slices = max(2, int(round(2.0 * ry / t)))
    ry2 = slices * t / 2.0
    rel = y - SACK[1]
    for k in range(slices):
        y0 = -ry2 + k * t
        if y0 <= rel < y0 + t:
            yc = y0 + t / 2.0
            f = max(math.sqrt(max(0.0, 1.0 - (yc / (ry2 + t * 0.35)) ** 2)), 0.32)
            a, b = rx * f, rz * f
            if a < 2.6 or b < 2.6 or abs(x) <= a * CROSS:
                return SACK[2] - b
            return SACK[2] - b * CROSS if abs(x) <= a else None
    return None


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
    # A short mantle cape over the shoulders (set back), its hem in tatters; epaulettes with mouldy fringes.
    s.tube([(0.0, 62.0, 3.5), (0.0, NECK_Y + 1.0, 3.0)], [30.0, 25.0], "mantle", depths=[11.0, 10.0])
    P.tatters(s, (-13.0, 62.5, 6.4), (13.0, 62.5, 6.4), 62.5, 9.0, 4, "mantle_rag", n=6, out=(0, 0, 1), seed=17)
    for sg in (1.0, -1.0):
        P.tatters(s, (sg * 14.0, 62.5, 1.0), (sg * 14.0, 62.5, 5.5), 62.5, 6.0, 3, "mantle_rag", n=2,
                  out=(sg, 0, 0), seed=19)
        ep = np.array([sg * 11.5, NECK_Y + 0.5, 1.5])
        s.box(ep, (8, 2, 9), "epaulette")
        for k in range(5):
            o = ep + np.array([sg * 4.0, -1.0, -3.6 + k * 1.8])
            s.seg(o, o + np.array([sg * 0.6, -5.0 - (k % 2) * 1.5, 0.0]), 1, 1, "fringe")

    # The high open collar, glowing from within: nobody in it.
    s.plate((0.0, 81.0, 5.5), (0, 0, 1), (0, 1, 0), 14, 16, 2, "collar")
    s.plate((0.0, 81.0, 4.2), (0, 0, 1), (0, 1, 0), 11, 13, 1, "void")
    for sg in (1.0, -1.0):
        s.plate((sg * 6.8, 79.5, 1.5), (sg, 0.0, 0.0), (sg * 0.25, 1.0, 0.0), 10, 12, 2, "collar")
        s.plate((sg * 6.0, 77.5, -4.2), (sg * 0.9, 0.0, -1.0), (sg * 0.35, 1.0, 0.0), 5, 8, 2, "collar")
    s.box((0.0, 76.0, 1.0), (11, 5, 9), "void")
    s.box((0.0, 78.8, 1.0), (9, 1, 7), "innerglow")
    # Wisps of glowing mist rising out of the collar to the sack's tied neck: all that holds the head up.
    neck = SACK + np.array([0.0, -SACK_R[1] - 1.0, 0.0])
    for k, (x, z, sway) in enumerate(((-4.5, 0.0, -1.5), (4.5, 0.5, 1.5), (-3.5, 3.0, -1.0), (3.5, 2.5, 1.0),
                                      (-4.0, -2.0, 1.2), (4.0, -1.8, -1.2))):
        base = np.array([x, 78.5, z])
        top = neck + np.array([x * 0.45, 0.5, (z - 0.5) * 0.4])
        mid = (base + top) / 2.0 + np.array([sway, 0.0, sway * 0.5])
        s.curve([base, mid, top], 4, [1.0, 1.0], "mist")

    # The burlap sack, its neck gathered and tied off with rope, floating over the empty collar.
    s.seg(neck + np.array([0.0, -1.5, 0.0]), neck + np.array([0.0, 3.5, 0.0]), 5, 5, "burlap")
    s.ring(neck + np.array([0.0, 0.8, 0.0]), (0, 1, 0), 3.0, 2, 2, "rope", n=8)
    for dx in (-1.0, 1.2):
        s.seg(neck + np.array([dx * 2.5, 0.5, -2.8]), neck + np.array([dx * 3.5, -5.0, -3.2]), 1, 1, "rope")
    s.blob(SACK, SACK_R, "burlap", slices=SACK_SLICES)
    s.seg(SACK + np.array([0.0, SACK_R[1] - 1.0, 0.5]), SACK + np.array([-1.0, SACK_R[1] + 1.5, 1.0]), 3, 3,
          "burlap")
    # Its face, set on the sack's own stepped front: cut eyes glowing, stitched brows, a grin stitched far too wide.
    for sg in (1.0, -1.0):
        ex, ey = sg * 3.6, SACK[1] + 2.0
        P.glow_eye(s, (ex, ey, sack_front(ex, ey) - 0.2), (3, 2), (0, 0, -1), mat="eye")
        P.glow_eye(s, (ex + sg * 0.0, ey - 1.5, sack_front(ex, ey - 1.5) - 0.2), (1, 1), (0, 0, -1), mat="eye")
        bx0, by0, bx1, by1 = sg * 1.5, SACK[1] + 5.0, sg * 6.0, SACK[1] + 3.8
        s.seg((bx0, by0, sack_front(bx0, by0) - 0.3), (bx1, by1, sack_front(bx1, by1) - 0.3), 1, 1, "stitch",
              side=(0, 0, -1))
    # (on one slice's flat front, rel y -6 to -3: the grin's middle at -5, its corners 1 higher, at most 4.5 out)
    gy = SACK[1] - 5.0
    half = 4.5
    rise = 1.0
    zc = sack_front(0.0, gy) + 0.4
    P.grin(s, (0.0, gy, zc), half, rise, (0, 0, -1), mat="mouthglow", w=2, h=2, stitch="stitch", n=6, wrap=0.3)
    # Its hat sits on the sack, tipped a little.
    hat_c = SACK + np.array([0.0, 6.5, 0.0])
    P.brim_hat(s, hat_c, 30, 28, crown=(8.0, 4.5, 7.5), mat="hat", band="hatband")

    # Empty sleeves bent in before it; at each cuff a stuffed work glove, straw at the wrist, both gripping a rusty
    # scythe across its body.
    gloves = []
    for sg, sh, el, cuff in ((1.0, (11.0, 71.0, 1.0), (17.0, 62.0, -5.0), (13.0, 66.0, -11.0)),
                             (-1.0, (-11.0, 71.0, 1.0), (-16.0, 58.0, -4.0), (-9.0, 53.0, -10.0))):
        sh, el, cuff = np.array(sh), np.array(el), np.array(cuff)
        s.tube([sh, el, cuff], [8.0, 7.5, 7.0], "coat")
        d = cuff - el
        d /= np.linalg.norm(d)
        s.ring(cuff + d * 0.5, d, 3.6, 2, 2, "cuff", n=8)
        glove = cuff + d * 4.0
        gloves.append(glove)
        P.straw_burst(s, cuff + d * 1.0, d, n=6, length=3.5, spread=1.2, seed=int(sg + 41), droop=0.0)
        s.blob(glove, (3.2, 3.0, 3.2), "glove", slices=2)
    upper, lower = gloves
    hd = upper - lower
    hd /= np.linalg.norm(hd)
    P.scythe(s, upper, hd, (0.6, -0.6, -0.5), haft_len=58.0, blade_len=26.0, haft_mat="haft", blade_mat="blade",
             above=20.0, bulge=6.0, blade_w=4)
    # Fingers of the gloves wrapped round the haft.
    for g in gloves:
        side = np.cross(hd, [0.0, 0.0, 1.0])
        side /= np.linalg.norm(side)
        for k in (-1.0, 0.0, 1.0):
            a = g + hd * (k * 1.6) + np.array([0.0, 0.0, -3.0])
            s.seg(a, a + side * 2.0 + np.array([0.0, 0.0, 1.0]), 2, 1, "glove", side=hd)


def materials():
    return {
        "coat": T.cloth(T.COAT_GREEN, seed=5201, holes=0.04),
        "tail": T.cloth(T.COAT_GREEN, seed=5203, ragged=1.0, holes=0.15),
        "button": T.metal(F.BRASS, seed=5205, rust=0.3),
        "sash": T.cloth(T.BLOOD, seed=5207, folds=0.5),
        "sash_rag": T.cloth(T.BLOOD, seed=5209, ragged=1.0),
        "mantle": T.cloth(T.SOOT, seed=5211, holes=0.05),
        "mantle_rag": T.cloth(T.SOOT, seed=5213, ragged=1.0, holes=0.1),
        "epaulette": T.metal(F.BRASS, seed=5215, rust=0.5),
        "fringe": T.shag(T.MOLD_PALE, seed=5217),
        "collar": T.cloth(T.COAT_GREEN, seed=5219, folds=0.4),
        "void": T.mouth(seed=5221),
        "innerglow": T.glowing(T.TOXIC, seed=5223, base_pal=T.MOUTH),
        "mist": T.glowing(T.OOZE, seed=5225),
        "burlap": T.cloth(T.BURLAP, seed=5227, folds=0.6),
        "rope": T.shag(T.BURLAP_DARK, seed=5229, ragged=0.0),
        "eye": T.eye(T.EYE_TOXIC, seed=5231),
        "stitch": T.solid(T.COAL, seed=5233, idx=2.0),
        "mouthglow": T.glowing(T.TOXIC, seed=5235, base_pal=T.MOUTH),
        "hat": T.cloth(T.SOOT, seed=5237, folds=0.5),
        "hatband": T.cloth(T.BLOOD, seed=5239),
        "cuff": T.cloth(T.BONE_DARK, seed=5241),
        "straw": T.shag(T.STRAW_DEAD, seed=5243),
        "glove": T.cloth(T.BURLAP_DARK, seed=5245, folds=0.5),
        "haft": T.rotwood(seed=5247),
        "blade": T.metal(T.RUST, seed=5249, rust=0.9),
    }
