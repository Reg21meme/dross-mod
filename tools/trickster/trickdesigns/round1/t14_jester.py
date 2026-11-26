"""No. 14 The Rot Jester, Fool of the Rotting Court: a lanky jester in plague motley, a porcelain grin, a marotte."""
import numpy as np

from firekit import fmats as F
from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 14
ID = "jester"
NAME = "The Rot Jester"
TITLE = "Fool of the Rotting Court"
MOOD = "plague jester"
GROUP = "tricksters"
BLURB = ("The Plague Necromancer's own fool: a lanky jester in motley of poison green, rotten red and bone, a great "
         "pleated ruff, hose of two colours and long curled shoes hung with bells, its face a yellowed porcelain mask "
         "painted with a grin far too wide and a red tear. It dances in the dead fields at dusk with a marotte topped "
         "with a tiny copy of its own head; walk into the field and a dozen masked jesters rise from the rows, every "
         "mask laughing, every bell ringing, and the true one strikes from behind while you swing at the others. About "
         "5 blocks tall with its hat.")

HEAD = np.array([0.0, 68.0, -0.5])
HEAD_R = (6.5, 7.5, 6.0)
FACE_Z = HEAD[2] - 5.8           # the mask's front, where its middle slices reach


def build(s):
    # Legs in hose of two colours: its left poison green, its right blood red; long curled shoes with bells.
    for sg, mat in ((1.0, "hose_g"), (-1.0, "hose_r")):
        hip = np.array([sg * 3.5, 35.0, 0.5])
        knee = np.array([sg * (4.5 if sg > 0 else 5.0), 18.0 if sg > 0 else 18.5, -1.0 if sg > 0 else -2.0])
        ankle = np.array([sg * 5.2, 4.0, 0.5 if sg > 0 else 0.0])
        s.taper([hip, knee, ankle], [5.0, 4.5, 3.5], mat)
        x = sg * 5.2
        s.seg((x, 1.5, 3.0), (x, 1.5, -4.0), 4, 3, "shoe")
        s.seg((x, 2.0, -4.0), (x, 2.0, -9.0), 3, 2, "shoe", ext=0.5)
        s.seg((x, 2.2, -9.0), (x, 5.5, -11.5), 2, 2, "shoe", ext=0.5)
        s.seg((x, 5.5, -11.5), (x, 7.5, -10.0), 1, 1, "shoe", ext=0.5)
        s.box((x, 8.3, -9.6), (2, 2, 2), "bell")
        s.ring(ankle + np.array([0.0, 0.5, 0.0]), (0, 1, 0), 2.6, 1, 2, "trim", n=6)

    # The doublet in motley, a belt of bells, a flared peplum of points each ending in a bell.
    s.tube([(0.0, 36.0, 0.5), (0.0, 47.0, 0.0), (0.0, 58.0, 0.5)], [12.0, 13.0, 16.0], "motley",
           depths=[8.0, 8.0, 9.0])
    s.ring((0.0, 39.0, 0.5), (0, 1, 0), 6.6, 2, 2, "belt", n=10)
    for k in range(10):
        a = 2.0 * np.pi * (k + 0.5) / 10
        p = np.array([np.cos(a) * 6.6, 37.5, 0.5 + np.sin(a) * 4.6])
        tip = p + np.array([np.cos(a) * 3.0, -9.0 - (k % 2) * 1.5, np.sin(a) * 2.5])
        s.seg(p, tip, 4, 1, "motley", side=(-np.sin(a), 0.0, np.cos(a)), ext=0.5)
        s.box(tip + np.array([0.0, -0.6, 0.0]), (2, 2, 2), "bell")
    for k in range(3):
        s.box((0.0, 43.0 + k * 5.0, -4.2), (2, 2, 1), "bell")

    # A great pleated ruff round its neck.
    s.seg((0.0, 57.0, 0.0), (0.0, 62.5, -0.5), 4, 4, "skin_dark")
    s.blob((0.0, 60.0, 0.0), (10.0, 2.0, 9.0), "ruff")
    for k in range(18):
        a = 2.0 * np.pi * k / 18
        d = np.array([np.cos(a), 0.0, np.sin(a)])
        s.seg(np.array([0.0, 60.0, 0.0]) + d * 6.0, np.array([0.0, 60.0, 0.0]) + d * 10.8, 2, 3, "ruff",
              side=(-np.sin(a), 0.0, np.cos(a)), inflate=0.05 * (k % 2))

    # Arms in puffed sleeves. Its left raised high, long gloved fingers spread; its right holds the marotte.
    for sg in (1.0, -1.0):
        s.blob((sg * 9.0, 54.5, 0.5), (3.6, 4.0, 3.6), "motley", slices=2)
    l_sh, l_el, l_wr = np.array([9.0, 55.0, 0.5]), np.array([14.0, 62.0, -2.0]), np.array([14.5, 71.0, -4.0])
    s.taper([l_sh, l_el], [4.0, 3.5], "sleeve")
    s.blob(l_el, (2.8, 2.8, 2.8), "motley", slices=2)
    s.taper([l_el, l_wr], [3.0, 2.5], "sleeve")
    s.ring(l_wr, l_wr - l_el, 2.2, 1, 2, "trim", n=6)
    palm = l_wr + np.array([0.3, 2.0, -0.5])
    s.box(palm, (3, 3, 2), "glove")
    for k, dx in enumerate((-1.2, -0.2, 0.8, 1.8)):
        knuck = palm + np.array([dx, 1.5, -0.3])
        mid = knuck + np.array([dx * 0.8, 4.0, -1.0])
        tip = mid + np.array([dx * 0.5, 3.5 - abs(dx) * 0.4, -1.8])
        s.seg(knuck, mid, 1, 1, "glove", ext=0.4)
        s.seg(mid, tip, 1, 1, "glove", ext=0.4)
    s.seg(palm + np.array([-1.5, -0.5, -0.3]), palm + np.array([-4.0, 2.5, -1.5]), 1, 1, "glove", ext=0.4)
    r_sh, r_el, r_wr = np.array([-9.0, 55.0, 0.5]), np.array([-14.0, 47.0, -3.0]), np.array([-16.5, 42.0, -8.5])
    s.taper([r_sh, r_el], [4.0, 3.5], "sleeve")
    s.blob(r_el, (2.8, 2.8, 2.8), "motley", slices=2)
    s.taper([r_el, r_wr], [3.0, 2.5], "sleeve")
    s.ring(r_wr, r_wr - r_el, 2.2, 1, 2, "trim", n=6)
    s.blob(r_wr + np.array([0.0, 0.0, -1.0]), (2.2, 2.2, 2.2), "glove", slices=2)
    # The marotte: a stick topped with a tiny copy of its own masked head and three-pointed hat.
    stick_top = np.array([-16.5, 56.0, -10.0])
    s.seg((-16.5, 33.0, -9.0), stick_top, 1, 1, "stick")
    mh = stick_top + np.array([0.0, 3.0, 0.0])
    s.blob(mh, (2.5, 3.0, 2.5), "mask", slices=2)
    s.ring(stick_top + np.array([0.0, 0.3, 0.0]), (0, 1, 0), 2.6, 1, 2, "ruff", n=8)
    s.box(mh + np.array([0.0, 0.8, -2.6]), (3, 1, 1), "eye")
    s.box(mh + np.array([0.0, -1.2, -2.5]), (3, 1, 1), "paint_red")
    s.blob(mh + np.array([0.0, 2.6, 0.6]), (2.6, 1.3, 2.4), "motley", slices=1)
    for d, mat in (((2.6, 0.5, 0.6), "hat_g"), ((-2.6, 0.5, 0.6), "hat_r"), ((0.0, 2.5, 2.4), "hat_b")):
        base = mh + np.array([0.0, 2.8, 0.6])
        tip = base + np.array(d) + np.array([0.0, 0.8 if d[1] < 1 else 0.0, 0.0])
        s.seg(base, tip, 1, 1, mat)
        s.box(tip, (1, 1, 1), "bell")

    # The mask: yellowed porcelain, a painted grin far too wide, a red tear, glowing green eye holes, black brows.
    s.blob(HEAD, HEAD_R, "mask")
    for sg in (1.0, -1.0):
        P.glow_eye(s, (sg * 2.5, HEAD[1] + 1.5, FACE_Z - 0.3), (2, 2), (0, 0, -1), mat="eye")
        s.seg((sg * 0.9, HEAD[1] + 3.6, FACE_Z - 0.3), (sg * 4.0, HEAD[1] + 4.4, FACE_Z), 1, 1, "paint_black",
              side=(0, 0, -1))
    P.grin(s, (0.0, HEAD[1] - 3.0, FACE_Z - 0.3), 5.0, 3.0, (0, 0, -1), mat="paint_black", w=1, h=2, n=7, wrap=2.2)
    P.grin(s, (0.0, HEAD[1] - 2.2, FACE_Z - 0.5), 3.6, 2.0, (0, 0, -1), mat="paint_red", w=1, h=1, n=5, wrap=1.2)
    s.box((-2.5, HEAD[1] - 0.8, FACE_Z - 0.4), (1, 2, 1), "paint_tear")
    s.box((-2.5, HEAD[1] - 2.2, FACE_Z - 0.3), (1, 1, 1), "paint_tear")
    # The hat: a cap behind the mask, three long drooping points (green, red, beige), a bell on each.
    cap_c = HEAD + np.array([0.0, 4.5, 2.0])
    s.blob(cap_c, (6.2, 4.0, 6.0), "motley")
    points = (
        ("hat_g", [cap_c + np.array([4.0, 1.0, 0.0]), cap_c + np.array([10.0, 5.0, 0.5]),
                   cap_c + np.array([15.5, 1.0, 1.0]), cap_c + np.array([16.5, -7.0, 0.5])]),
        ("hat_r", [cap_c + np.array([-4.0, 1.0, 0.0]), cap_c + np.array([-10.0, 5.0, 0.5]),
                   cap_c + np.array([-15.5, 1.0, 1.0]), cap_c + np.array([-16.5, -7.0, 0.5])]),
        ("hat_b", [cap_c + np.array([0.0, 3.0, 0.5]), cap_c + np.array([0.0, 10.0, 2.5]),
                   cap_c + np.array([0.5, 14.0, 8.0]), cap_c + np.array([0.0, 11.0, 13.0])]),
    )
    for mat, ctrl in points:
        s.curve(ctrl, 6, [5.0, 3.5, 2.0, 1.2], mat)
        end = ctrl[-1]
        s.blob(end + np.array([0.0, -1.6, 0.0]), (1.5, 1.5, 1.5), "bell", slices=2)


def materials():
    return {
        "hose_g": T.cloth(T.TOXIC_DIM, seed=1401, folds=0.5),
        "hose_r": T.cloth(T.BLOOD, seed=1403, folds=0.5),
        "shoe": T.solid(T.SOOT, seed=1405, idx=2.2),
        "bell": T.metal(F.BRASS, seed=1407, rust=0.35),
        "trim": T.cloth(T.BONE, seed=1409),
        "motley": T.motley([T.TOXIC_DIM, T.ROT], seed=1411, cell=8.0, trim=T.BONE),
        "belt": T.cloth(T.BURLAP_DARK, seed=1413),
        "skin_dark": T.solid(T.SOOT, seed=1415),
        "ruff": T.cloth(T.BONE, seed=1417, folds=1.4),
        "sleeve": T.motley([T.ROT, T.TOXIC_DIM], seed=1419, cell=6.0, trim=T.BONE),
        "glove": T.cloth(T.SOOT, seed=1421, folds=0.3),
        "stick": T.rotwood(seed=1423),
        "mask": T.porcelain(seed=1425),
        "eye": T.glowing(T.TOXIC, seed=1427, base_pal=T.MOUTH),
        "paint_red": T.painted(T.BLOOD, seed=1429, idx=2.0),
        "paint_black": T.painted(T.COAL, seed=1431, idx=2.0),
        "paint_tear": T.painted(T.BLOOD, seed=1433, idx=4.2),
        "hat_g": T.cloth(T.TOXIC_DIM, seed=1435, folds=0.6),
        "hat_r": T.cloth(T.BLOOD, seed=1437, folds=0.6),
        "hat_b": T.cloth(T.BONE, seed=1439, folds=0.6),
    }
