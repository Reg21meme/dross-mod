"""No. 5E The Scarecrow King: the Empty Coat crowned, a mane of dead straw, a scythe for a sceptre, a long trailing train."""
import math

import numpy as np

from firekit import fmats as F
from firekit.parts import arc
from rimekit.shapes import Scaled, unit
from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 5.4
LABEL = "5E"
ID = "coatking"
NAME = "Scarecrow King"
TITLE = "Lord of Every Empty Coat"
MOOD = "crowned coat"
GROUP = "boss"
BLURB = ("The Empty Coat crowned: a great frock coat of mouldering green trimmed in tarnished brass, hovering over the "
         "dead fields with nobody inside it, a mane of dead straw hanging round its shoulders, a crown of rusted sickle "
         "blades and dead wheat over its floating hat, a long train of rags and straw trailing behind it in the dirt, "
         "and a rusty scythe held upright like a sceptre in a hand of glowing mist. Every scarecrow in Blightwood wears "
         "a coat it gave them; it walks the rows among them, and when it laughs they all laugh with it. Then it lifts "
         "its scythe and they turn their heads to you. About 8 blocks tall to the tips of its crown.")

K = 1.1                       # it's the Empty Coat at 1.1 times its size
NECK_Y = 74.0
HAT_Y = 96.0
CUFF_R = np.array([-27.0, 63.0, -9.0])
CUFF_L = np.array([27.0, 63.0, -9.0])


def coat(s):
    """The coat itself (5A's, in its own units): hollow, its skirts fading to rags, trimmed in brass."""
    s.tube([(0.0, 44.0, 0.0), (0.0, 58.0, 0.0), (0.0, NECK_Y, 0.5)], [19.0, 21.0, 25.0], "coat",
           depths=[11.0, 12.0, 13.0])
    P.tatters(s, (-8.5, 46.0, -5.0), (8.5, 46.0, -5.0), 0.0, 22.0, 4, "tail", n=5, seed=13)
    for sg in (1.0, -1.0):
        P.tatters(s, (sg * 10.0, 46.0, -3.0), (sg * 10.0, 46.0, 4.0), 0.0, 26.0, 3, "tail", n=2, out=(sg, 0, 0),
                  seed=15)
        for k in range(5):
            y = 47.0 + k * 5.5
            z = -6.05 if y < 58.0 else -6.55
            s.box((sg * 3.8, y, z), (2, 2, 1), "brass")
        # Brass piping down the coat's front edges and a band at its hem.
        s.seg((sg * 5.6, 45.0, -6.15), (sg * 5.6, NECK_Y - 2.0, -6.6), 1, 1, "brass")
    s.seg((-6.0, 45.2, -5.95), (6.0, 45.2, -5.95), 1, 1, "brass", side=(0, 0, -1))
    # The blood-red sash, knotted at its right hip.
    s.seg((8.5, 72.0, -7.0), (-8.0, 48.5, -6.4), 4, 1, "sash", side=(0.8, 0.6, 0.0))
    knot = np.array([-8.5, 47.5, -6.6])
    s.box(knot, (4, 4, 2), "sash")
    for dx, L in ((-1.0, 12.0), (1.5, 9.0)):
        s.seg(knot + np.array([dx, -1.0, -0.2]), knot + np.array([dx * 2.0, -L, -0.8]), 2, 1, "sash_rag",
              side=(1, 0, 0))
    # Great brass epaulettes with brass fringes.
    for sg in (1.0, -1.0):
        ep = np.array([sg * 12.0, NECK_Y + 0.5, 1.5])
        s.box(ep, (9, 2, 10), "brass")
        for k in range(6):
            o = ep + np.array([sg * 4.5, -1.0, -4.0 + k * 1.6])
            s.seg(o, o + np.array([sg * 0.6, -5.5 - (k % 2) * 1.5, 0.0]), 1, 1, "brass_fringe")


def mane(s):
    """A mane of dead straw hanging round its shoulders and back (open at the front, over the collar's lapels)."""
    for k in range(26):
        a = 2.0 * math.pi * (k + 0.5) / 26
        dx, dz = math.sin(a), math.cos(a)            # a = 0 at the back (+z), pi at the front (-z)
        if abs(math.pi - a) < 0.75:
            continue
        r_top = 9.5
        top = np.array([dx * r_top, NECK_Y + 3.0, 1.0 + dz * (r_top * 0.75)])
        length = 18.0 + 5.0 * ((k * 7) % 3) + (6.0 if dz > 0.4 else 0.0)
        out = np.array([dx, 0.0, dz * 0.8])
        bottom = top + out * 6.0 + np.array([0.0, -length, 0.0])
        s.seg(bottom, top, 3, 1, "mane", side=(dz, 0.0, -dx), inflate=0.05 * (k % 2))
        if k % 2 == 0:
            s.seg(top + out * 3.0 + np.array([0.0, -7.0, 0.0]), top + out * 0.5 + np.array([0.0, 1.0, 0.0]), 2, 1,
                  "mane", side=(dz, 0.0, -dx), inflate=0.12)
    s.ring((0.0, NECK_Y + 3.0, 1.0), (0, 1, 0), 9.6, 2, 3, "rope", n=12)


def collar(s):
    """The high open collar lit from within, two eyes in its dark, wisps of mist holding up its floating hat."""
    s.plate((0.0, 81.0, 5.5), (0, 0, 1), (0, 1, 0), 14, 16, 2, "collar")
    s.plate((0.0, 81.0, 4.2), (0, 0, 1), (0, 1, 0), 11, 13, 1, "void")
    for sg in (1.0, -1.0):
        s.plate((sg * 6.8, 79.5, 1.5), (sg, 0.0, 0.0), (sg * 0.25, 1.0, 0.0), 10, 12, 2, "collar")
        s.plate((sg * 6.0, 77.5, -4.2), (sg * 0.9, 0.0, -1.0), (sg * 0.35, 1.0, 0.0), 5, 8, 2, "collar")
        s.plate((sg * 6.0, 77.5, -5.3), (sg * 0.9, 0.0, -1.0), (sg * 0.35, 1.0, 0.0), 1, 8, 1, "brass")
    s.box((0.0, 76.0, 1.0), (11, 5, 9), "void")
    s.box((0.0, 78.8, 1.0), (9, 1, 7), "innerglow")
    for sg in (1.0, -1.0):
        s.box((sg * 2.6, 83.0, 3.4), (3, 2, 1), "eye")
    for k, (x, z, sway) in enumerate(((-4.5, 0.0, -1.2), (4.5, 0.5, 1.2), (-4.0, 3.0, -0.8), (4.0, 2.5, 0.9),
                                      (-4.2, -2.0, 1.0), (4.3, -1.8, -1.0))):
        base = np.array([x, 78.5, z])
        top = np.array([x * 1.5, HAT_Y + 0.4, z * 1.3])
        mid = (base + top) / 2.0 + np.array([sway, 0.0, sway * 0.4])
        s.curve([base, mid, top], 4, [1.0, 1.0], "mist")
    hat_c = np.array([0.0, HAT_Y, 0.5])
    P.brim_hat(s, hat_c, 30, 28, crown=(8.0, 4.5, 7.5), mat="hat", band="hatband", droop=2.0)
    return hat_c


def crown(s, hat_c):
    """A crown over its hat: a brass band, rusted sickle blades curling up and out, dead wheat ears between them."""
    band_y = hat_c[1] + 3.0
    s.ring((hat_c[0], band_y, hat_c[2]), (0, 1, 0), 8.9, 2, 2, "brass", n=10)
    for k in range(12):
        a = 2.0 * math.pi * (k + 0.25) / 12
        out = np.array([math.sin(a), 0.0, math.cos(a)])
        tangent = np.array([math.cos(a), 0.0, -math.sin(a)])
        base = np.array([hat_c[0], band_y + 0.5, hat_c[2]]) + out * 8.6
        if k % 2 == 0:
            tip = base + out * 3.5 + np.array([0.0, 12.0, 0.0])
            pts = arc(base, tip, 3.0, n=5, normal=tangent)
            for i, (p, q) in enumerate(zip(pts[:-1], pts[1:])):
                s.seg(p, q, 2 if i < 3 else 1, 1, "rust", side=tangent, ext=0.4)
        else:
            tip = base + out * 2.0 + np.array([0.0, 8.0, 0.0])
            s.seg(base, tip, 2, 2, "stalk")
            s.seg(tip - np.array([0.0, 0.4, 0.0]), tip + out * 0.8 + np.array([0.0, 3.5, 0.0]), 1, 3, "ear",
                  side=tangent)


def arms(s):
    """Sleeves held out before it: its left hand fingers of mist, its right gripping a rusty scythe like a sceptre."""
    for sg, cuff in ((1.0, CUFF_L), (-1.0, CUFF_R)):
        sh = np.array([sg * 11.5, 71.0, 1.0])
        el = np.array([sg * 19.0, 66.0, -3.0])
        s.tube([sh, el, cuff], [9.0, 8.5, 8.5], "coat")
        d = unit(cuff - el)
        s.ring(cuff + d * 0.5, d, 4.2, 2, 2, "brass", n=8)
        s.plate(cuff + d * 0.6, d, (0, 1, 0), 5, 5, 1, "void")
    # Its left hand: long fingers of glowing mist reaching out of the empty cuff.
    d = unit(CUFF_L - np.array([19.0, 66.0, -3.0]))
    side = unit(np.cross(d, [0.0, 1.0, 0.0]))
    for k, (a, b) in enumerate(((-1.5, 1.0), (-0.5, 1.5), (0.5, 1.2), (1.5, 0.6))):
        start = CUFF_L + d * 1.0 + side * a + np.array([0.0, b - 0.5, 0.0])
        p1 = start + d * 5.0 + side * a * 0.8 + np.array([0.0, 0.5, 0.0])
        p2 = p1 + d * 4.0 + side * a * 0.6 + np.array([0.0, -3.0 - k % 2, 0.0])
        p3 = p2 + d * 1.5 + np.array([0.0, -2.5, 0.0])
        s.curve([start, p1, p2, p3], 4, [1.5, 1.0], "mist")
    # Its right: the scythe held upright, wrapped in rings of mist where a hand should be.
    dr = unit(CUFF_R - np.array([-19.0, 66.0, -3.0]))
    grip = CUFF_R + dr * 3.0 + np.array([0.0, -0.5, 0.0])
    P.scythe(s, grip, (-0.04, 1.0, 0.0), (-0.35, 0.0, -1.0), haft_len=96.0, blade_len=30.0, haft_mat="haft",
             blade_mat="rust", above=50.0, bulge=7.0, blade_w=4)
    s.curve([CUFF_R + dr * 0.8, CUFF_R + dr * 2.0 + np.array([0.0, 0.5, 0.0]), grip], 3, [2.0, 1.5], "mist")
    for k in range(4):
        s.ring(grip + np.array([0.0, (k - 1.5) * 2.0, 0.0]), (0, 1, 0), 2.1, 1, 1, "mist", n=6, phase=0.5 * (k % 2))


def train(s):
    """A long train of rags trailing from its back down into the dirt behind it, straw poking out of its edges."""
    pts = [np.array(p) for p in ((0.0, 52.0, 5.0), (0.0, 43.0, 12.5), (0.0, 33.0, 21.5), (0.0, 22.0, 31.0),
                                 (0.0, 11.0, 41.0), (0.0, 3.5, 51.0), (0.0, 1.0, 62.0))]
    widths = [17.0, 19.0, 21.0, 24.0, 26.0, 28.0, 30.0]
    for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        w = (widths[i] + widths[i + 1]) / 2.0
        s.seg(b, a, w, 1, "train", side=(1, 0, 0), ext=1.0, inflate=0.05 * (i % 2))
        for sg in (1.0, -1.0):
            edge = (a + b) / 2.0 + np.array([sg * (w / 2.0 - 0.5), 0.0, 0.0])
            s.seg(edge, edge + np.array([sg * 3.5, -1.5 - i % 2, 1.0]), 1, 1, "train_straw")
            s.seg(edge + np.array([0.0, 1.5, -1.0]), edge + np.array([sg * 2.5, 2.0, 0.5]), 1, 1, "train_straw")


def build(s):
    k = Scaled(s, K)
    coat(k)
    mane(k)
    hat_c = collar(k)
    crown(k, hat_c)
    arms(k)
    train(k)


def materials():
    return {
        "coat": T.cloth(T.COAT_GREEN, seed=5401, holes=0.04),
        "tail": T.cloth(T.COAT_GREEN, seed=5403, ragged=1.0, holes=0.15),
        "brass": T.metal(F.BRASS, seed=5405, rust=0.35),
        "brass_fringe": T.metal(F.BRASS, seed=5407, rust=0.5),
        "sash": T.cloth(T.BLOOD, seed=5409, folds=0.5),
        "sash_rag": T.cloth(T.BLOOD, seed=5411, ragged=1.0),
        "mane": T.shag(T.STRAW_DEAD, seed=5413),
        "rope": T.shag(T.BURLAP_DARK, seed=5415, ragged=0.0),
        "collar": T.cloth(T.COAT_GREEN, seed=5417, folds=0.4),
        "void": T.mouth(seed=5419),
        "innerglow": T.glowing(T.TOXIC, seed=5421, base_pal=T.MOUTH),
        "eye": T.eye(T.EYE_TOXIC, seed=5423),
        "mist": T.glowing(T.OOZE, seed=5425),
        "hat": T.cloth(T.SOOT, seed=5427, folds=0.5),
        "hatband": T.cloth(T.BLOOD, seed=5429),
        "rust": T.metal(T.RUST, seed=5431, rust=0.9),
        "haft": T.rotwood(seed=5433),
        "stalk": T.stalks(T.STRAW_DEAD, seed=5435),
        "ear": T.stalks(T.STRAW, seed=5437),
        "train": T.cloth(T.COAT_GREEN, seed=5439, ragged=1.0, holes=0.12),
        "train_straw": T.shag(T.STRAW_DEAD, seed=5441),
    }
