"""No. 13 Blight Shinobi, Master of the Hundred Caps: a crouching mushroom ninja with a kusarigama (the user's idea)."""
import math

import numpy as np

from firekit.parts import arc
from rimekit.shapes import orient
from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 13
ID = "shinobi"
NAME = "Blight Shinobi"
TITLE = "Master of the Hundred Caps"
MOOD = "ninja mushroom"
GROUP = "tricksters"
BLURB = ("A mushroom ninja: a wide, flat Blightcap tilted low over its face like a straw hat, nothing under it but "
         "darkness and two slit eyes of poison light behind a wrapped mask, its stout stem bound in black wraps and a "
         "blood-red sash, a scarf streaming behind it. It crouches low with a kusarigama, a rusty sickle on a chain "
         "with a spiked spore-pod for a weight, a short sword across its back, shuriken and spore bombs at its belt. "
         "It haunts the mushroom fields of Blightwood: hit it and it bursts into a puff of spores, a hundred little "
         "caps pop up out of the ground, and somewhere among them it snickers and strikes from behind. About 3 blocks "
         "tall.")

CAP_C = np.array([0.0, 41.0, 0.5])
CAP_R = 18.0
CAP_LAYERS = ((18.0, 2.0), (16.0, 2.0), (13.0, 2.0), (9.0, 2.0), (4.5, 1.0))   # (radius, thickness) from the rim up
TILT = math.radians(9.0)
CAP_AXIS = np.array([0.0, math.cos(TILT), -math.sin(TILT)])


def link_chain(s, pts, mat="chain"):
    """A chain of small links through `pts`, each link turned a quarter turn from the last."""
    for k, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        d = b - a
        side = np.cross(d, [0.0, 1.0, 0.0])
        if np.linalg.norm(side) < 1e-6:
            side = np.array([1.0, 0.0, 0.0])
        if k % 2:
            side = np.cross(d, side)
        s.seg(a, b, 2, 1, mat, side=side, ext=0.5, inflate=0.05 * (k % 2))


def build(s):
    # Legs in a low ninja crouch: the left forward, the right stretched back; split-toe tabi feet.
    legs = (
        (np.array([4.5, 14.0, 0.0]), np.array([6.5, 9.5, -9.0]), np.array([6.5, 2.0, -7.5]), -1.0),
        (np.array([-4.5, 14.0, 1.5]), np.array([-6.5, 6.0, 7.0]), np.array([-6.5, 2.0, 14.0]), 1.0),
    )
    for hip, knee, ankle, back in legs:
        s.seg(hip, knee, 5, 5, "wrap", ext=0.8)
        s.seg(knee, ankle, 4, 4, "wrap", ext=0.8)
        s.box(knee, (6, 5, 6), "wrap")
        for t in (0.35, 0.7):
            p = knee + (ankle - knee) * t
            s.ring(p, ankle - knee, 2.4, 1, 1, "band", n=6)
        toe_dir = np.array([0.0, 0.0, -1.0])
        foot = ankle + np.array([0.0, -1.0, 0.0])
        s.box(foot + np.array([0.0, 0.0, 0.5]), (5, 2, 6), "tabi")
        s.box(foot + np.array([1.4, 0.0, -3.5]), (2, 2, 3), "tabi")
        s.box(foot + np.array([-1.0, 0.0, -3.0]), (3, 2, 2), "tabi")
    # The body: a stout beige stem, bound in black wraps, a blood-red sash knotted at the side.
    s.tube([(0.0, 12.0, 0.5), (0.0, 20.0, 0.0), (0.0, 29.0, 0.5)], [13.0, 12.0, 14.0], "wrap",
           depths=[11.0, 10.0, 11.0])
    for y in (19.5, 23.0, 26.5):
        s.ring((0.0, y, 0.2), (0, 1, 0), 6.2, 1, 1, "band", n=8)
    s.ring((0.0, 15.0, 0.5), (0, 1, 0), 6.8, 2, 3, "sash", n=8)
    s.blob((4.5, 15.0, -5.0), (2.0, 2.0, 1.5), "sash", slices=2)
    for k, (dx, dz) in enumerate(((1.0, -1.0), (2.5, 0.0))):
        P.ribbon(s, [(4.5 + dx * 0.5, 14.0, -5.5 + dz), (5.5 + dx, 9.0, -6.5 + dz), (6.0 + dx, 4.5, -5.0 + dz)], 2,
                 "sash", n=3, face=(0, 0, -1))
    # Belt kit: a rusty shuriken, two spore-bomb puffballs, a little pouch.
    star = np.array([-4.0, 15.0, -6.2])
    s.plate(star, (0, 0, -1), (0, 1, 0), 5, 1, 1, "rust")
    s.plate(star, (0, 0, -1), (1, 0, 0), 5, 1, 1, "rust")
    s.box(star, (2, 2, 1), "chain", rot=(0.0, 0.0, 45.0))
    for x, z in ((6.5, 1.5), (5.0, 4.5)):
        s.blob((x, 13.5, z), (1.8, 1.8, 1.8), "puff", slices=2)
    s.box((-5.5, 14.0, 3.5), (3, 4, 3), "pouch")
    # The back: a short sword in a black scabbard across it, its wrapped hilt over its right shoulder.
    sc0 = np.array([7.5, 14.0, 6.5])
    sc1 = np.array([-5.0, 29.0, 6.5])
    s.seg(sc0, sc1, 3, 2, "scabbard", side=(0, 0, 1))
    d = (sc1 - sc0) / np.linalg.norm(sc1 - sc0)
    s.seg(sc1 - d * 0.5, sc1 + d * 1.0, 4, 3, "guard", side=(0, 0, 1))
    s.seg(sc1 + d * 1.0, sc1 + d * 7.0, 2, 2, "hilt", side=(0, 0, 1))
    s.seg(sc0 + d * 1.0, sc0 + d * 9.0, 3, 1, "band", side=(0, 0, 1), inflate=0.1)
    # The scarf round its neck, streaming out behind it.
    s.ring((0.0, 29.5, 0.5), (0, 1, 0), 6.5, 3, 3, "scarf", n=8)
    P.ribbon(s, [(-2.0, 29.0, 6.0), (-5.0, 30.0, 13.0), (-9.0, 28.0, 21.0), (-13.0, 30.0, 29.0), (-16.0, 28.0, 36.0)],
             5, "scarf_tail", n=7, face=(0.85, 0.5, 0.0))

    # The arms: its right raised with the sickle, its left swinging the chain out to its side.
    r_sh, r_el, r_hand = np.array([-7.5, 26.0, 0.0]), np.array([-12.5, 21.0, -5.5]), np.array([-13.0, 25.0, -12.0])
    l_sh, l_el, l_hand = np.array([7.5, 26.0, 0.0]), np.array([13.5, 23.0, 1.5]), np.array([18.0, 26.0, -1.0])
    for a, b, c in ((r_sh, r_el, r_hand), (l_sh, l_el, l_hand)):
        s.blob(a, (3.5, 3.5, 3.5), "wrap", slices=2)
        s.seg(a, b, 4, 4, "wrap", ext=0.6)
        s.seg(b, c, 4, 4, "wrap", ext=0.6)
        s.blob(c, (2.2, 2.2, 2.2), "glove", slices=2)
    # The sickle: a short wooden handle, a curved rusty blade jutting forward from its top.
    h_top = r_hand + np.array([0.0, 7.0, -1.0])
    h_bot = r_hand + np.array([0.0, -4.0, 0.5])
    s.seg(h_bot, h_top, 2, 2, "handle")
    blade = arc(h_top, h_top + np.array([-1.5, -4.0, -11.0]), 3.0, n=5, normal=(0.0, 1.0, 0.0))
    for a, b in zip(blade[:-1], blade[1:]):
        s.seg(a, b, 1, 3, "rust", side=(1, 0, 0), ext=0.5)
    # The chain: from the sickle's butt, sagging low across its front, through its left fist and taut out to the
    # spiked spore-pod it's swinging.
    sag = arc(h_bot, l_hand, -9.0, n=11, normal=(0.0, 1.0, 0.0))
    link_chain(s, sag)
    weight = l_hand + np.array([10.0, 9.0, 4.0])
    link_chain(s, [l_hand + (weight - l_hand) * t for t in np.linspace(0.0, 0.82, 5)])
    s.blob(weight, (3.0, 3.0, 3.0), "pod", slices=2)
    for dv in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
        v = np.array(dv, dtype=float)
        s.cone(weight + v * 2.5, weight + v * 5.5, 2, "spike", w1=1.0, steps=1)

    # The neck: a ring of bare stem rising into the cap.
    s.seg((0.0, 29.0, 0.5), (0.0, 41.5, 0.3), 8, 8, "stem")
    # The face under the cap: a wrapped mask, a band of darkness across it, two slit eyes of poison light.
    s.box((0.0, 32.5, -2.5), (11, 7, 9), "wrap")
    s.box((0.0, 34.0, -3.0), (10, 3, 9), "dark", inflate=0.1)
    for sg in (1.0, -1.0):
        P.glow_eye(s, (sg * 2.3, 34.0, -7.4), (3, 1), (0, 0, -1), mat="eye")
    s.seg((-5.6, 30.5, -7.0), (5.6, 31.0, -7.0), 1, 1, "band", side=(0, 1, 0))
    # The cap: wide and flat, tipped forward like a straw hat, a low peak on top, gills under it.
    side = np.array([1.0, 0.0, 0.0])
    rot = orient(CAP_AXIS, side)
    h = 0.0
    for k, (r, th) in enumerate(CAP_LAYERS):
        c = CAP_C + CAP_AXIS * (h + th / 2.0)
        s.box(c, (2 * r, th, 2 * r * 0.62), "cap", rot=rot, inflate=0.03 * k)
        s.box(c, (2 * r * 0.62, th, 2 * r), "cap", rot=rot, inflate=0.03 * k + 0.1)
        s.box(c, (2 * r * 0.84, th, 2 * r * 0.84), "cap", rot=rot, inflate=0.03 * k + 0.2)
        h += th
    s.plate(CAP_C - CAP_AXIS * 0.6, CAP_AXIS, side, 28, 28, 1, "gills")


def materials():
    return {
        "wrap": T.cloth(T.SOOT, seed=1301, folds=0.8),
        "band": T.cloth(T.BURLAP_DARK, seed=1303, folds=0.4),
        "tabi": T.cloth(T.SOOT, seed=1305, folds=0.3),
        "sash": T.cloth(T.BLOOD, seed=1307, folds=0.6),
        "rust": T.metal(T.RUST, seed=1309, rust=0.9),
        "chain": T.metal(T.IRON, seed=1311, rust=0.7),
        "puff": T.spotted(T.MOLD_PALE, T.BONE, seed=1313, cell=2.5, radius=0.3, density=0.5),
        "pouch": T.cloth(T.BURLAP, seed=1315),
        "scabbard": T.solid(T.COAL, seed=1317, idx=2.6),
        "guard": T.metal(T.IRON, seed=1319, rust=0.4),
        "hilt": T.cloth(T.BLOOD, seed=1321, folds=0.2),
        "scarf": T.cloth(T.ROT, seed=1323, folds=0.6),
        "scarf_tail": T.cloth(T.ROT, seed=1325, folds=0.6, ragged=0.7),
        "glove": T.cloth(T.SOOT, seed=1327),
        "handle": T.rotwood(seed=1329),
        "pod": T.pustules(T.MOLD, seed=1331, cell=2.5, radius=0.32),
        "spike": T.solid(T.BONE_DARK, seed=1333, idx=2.4),
        "stem": T.stem(seed=1335),
        "dark": T.mouth(seed=1337),
        "eye": T.eye(T.EYE_TOXIC, seed=1339),
        "cap": T.cap(seed=1341, cell=5.0, density=0.6),
        "gills": T.gills(seed=1343),
    }
