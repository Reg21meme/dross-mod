"""No. 5G5 the Coat of Crows with a face of bound straw: wild straw brows and beard, a gaping black maw, ember eyes."""
import math

import numpy as np

from trickdesigns import crowcoat_base as base
from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 5.65
LABEL = "5G5"
ID = "crowcoatstraw"
NAME = "Coat of Crows"
TITLE = "Lord of the Watching Flock"
MOOD = "straw face"
GROUP = "boss"
BLURB = ("The Coat of Crows with a head of its own field's straw: a bundle of rotting straw bound with twine at the brow "
         "and the neck, wild tufts sweeping up over its eyes like brows and hanging off its chin in a shaggy beard. A "
         "black maw gapes in the straw, ragged stalks for teeth, and deep in the hollows of its eyes two embers of "
         "poison burn. Loose straws stick out all round it, and when it laughs they bristle. About 6.5 blocks tall.")

# Meant to pass through: the twine bound round the bundle (and, at its neck, into the dark inside of the coat).
PIERCE_OK = {("twine", "straw"), ("twine", "void")}

HEAD_R = (7.5, 9.0, 6.5)
SLICES = 6
CROSS = 0.8
EYE_X = 3.0
EYE_Y = 88.4
MAW_Y = 83.6


def straws(s, roots, tips, mat="tuft"):
    """Single straws from each root (sunk in the bundle) to its tip."""
    for a, b in zip(roots, tips):
        s.seg(a, b, 1, 1, mat, ext=0.3)


def face(s):
    c = base.HEAD_C
    kw = dict(slices=SLICES, cross=CROSS)
    # The bundle of straw, bound with twine round its brow and its neck.
    s.blob(c, HEAD_R, "straw", slices=SLICES, cross=CROSS)
    s.ring((0.0, 79.6, c[2] + 0.3), (0, 1, 0), 5.4, 2, 2, "twine", n=8)
    s.ring((0.0, 93.8, c[2]), (0, 1, 0), 5.2, 2, 2, "twine", n=8, phase=0.5)

    # The eyes: hollows in the straw, an ember of poison burning deep in each.
    z = P.front_over(c, HEAD_R, -6.0, 6.0, EYE_Y - 2.0, EYE_Y + 2.5, **kw)
    for sg in (1.0, -1.0):
        x = sg * EYE_X
        rot = sg * 14.0
        P.face_box(s, c, HEAD_R, (x, EYE_Y), (5, 3), "hollow", proud=0.3, rot_z=rot, zref=z, **kw)
        P.face_box(s, c, HEAD_R, (x, EYE_Y - 0.2), (3, 4), "hollow", proud=0.42, rot_z=rot, zref=z, **kw)
        P.face_box(s, c, HEAD_R, (x, EYE_Y - 0.3), (2, 2), "halo", proud=0.58, rot_z=45.0, zref=z, **kw)
        P.face_box(s, c, HEAD_R, (x, EYE_Y - 0.3), (1, 1), "ember", proud=0.76, rot_z=rot, zref=z, **kw)

    # The maw: a black hole gaping in the straw, ragged stalks hanging into it and jutting up from its bottom like teeth.
    z = P.front_over(c, HEAD_R, -5.0, 5.0, MAW_Y - 2.5, MAW_Y + 2.5, **kw)
    P.face_box(s, c, HEAD_R, (0.0, MAW_Y), (9, 3), "maw", proud=0.3, zref=z, **kw)
    P.face_box(s, c, HEAD_R, (0.0, MAW_Y + 0.1), (7, 5), "maw", proud=0.42, zref=z, **kw)
    for x, h, tilt in ((-3.5, 2, 14.0), (-2.1, 3, -8.0), (-0.6, 2, 18.0), (1.0, 3, -12.0), (2.5, 2, 9.0),
                       (3.7, 2, -16.0)):
        top = MAW_Y + (1.5 if abs(x) > 3.0 else 2.4)
        P.face_box(s, c, HEAD_R, (x, top - h / 2.0 + 0.4), (1, h), "stub", proud=0.62, rot_z=tilt, zref=z, **kw)
    for x, h, tilt in ((-2.9, 2, -10.0), (-1.3, 2, 12.0), (0.3, 3, -6.0), (1.9, 2, 15.0), (3.3, 2, -9.0)):
        bot = MAW_Y - (1.5 if abs(x) > 3.0 else 2.3)
        P.face_box(s, c, HEAD_R, (x, bot + h / 2.0 - 0.4), (1, h), "stub", proud=0.62, rot_z=tilt, zref=z, **kw)

    # Wild straw brows sweeping up and out over the eyes (their inner ends low: a scowl): tufts of dark rotten straw,
    # loose stalks sticking out of them.
    for sg in (1.0, -1.0):
        roots, tips = [], []
        for k in range(3):
            t = k / 2.0
            x = sg * (1.2 + t * 3.8)
            y = EYE_Y + 1.7 + t * 1.6
            zr = (P.blob_front(c, HEAD_R, x, y, SLICES, CROSS) or -6.5) + 1.0
            tip = (x + sg * (2.0 + t * 1.2), y + 0.9 + t * 1.6, zr - 2.6)
            s.seg(tip, (x, y, zr), 2, 1, "brow", side=(0, 0, 1), ext=0.3, inflate=0.05 * k)
        for k in range(5):
            t = k / 4.0
            x = sg * (1.0 + t * 4.4)
            y = EYE_Y + 2.2 + t * 1.6
            zr = (P.blob_front(c, HEAD_R, x, y, SLICES, CROSS) or -6.5) + 1.2
            up = 0.6 + t * 2.6 + 0.5 * ((k * 7) % 3 - 1)
            roots.append((x, y, zr))
            tips.append((x + sg * (1.4 + t * 1.8), y + up, zr - 3.8 + 0.4 * (k % 2)))
        straws(s, roots, tips)

    # A shaggy beard of straw hanging off its chin, over the collar.
    for k, (x, length, w) in enumerate(((-3.3, 6.0, 2), (-2.2, 8.0, 2), (-1.0, 9.0, 3), (0.4, 8.5, 2), (1.5, 9.5, 3),
                                        (2.6, 7.5, 2), (3.4, 5.5, 2))):
        top = np.array([x, 82.0, -6.0])
        sway = 0.4 * math.sin(k * 2.1)
        bot = np.array([x * 1.1 + sway, 82.0 - length, -9.6 - 0.7 * (k % 2)])
        # (from its tip up to its root: the shag painter's ragged end is a piece's start)
        s.seg(bot, top, w, 1, "beard", side=(1, 0, 0), ext=0.3, inflate=0.05 * (k % 3))

    # Loose straws sticking out all round the bundle.
    for sg in (1.0, -1.0):
        P.straw_burst(s, (sg * 6.0, 90.5, -1.0), (sg, 0.3, -0.2), n=4, length=4.5, spread=0.5, mat="tuft",
                      seed=int(3 + sg))
        P.straw_burst(s, (sg * 4.0, 94.6, 1.0), (sg, 0.1, 0.4), n=3, length=4.0, spread=0.5, mat="tuft",
                      seed=int(7 + sg))
    P.straw_burst(s, (0.0, 93.0, 4.6), (0.0, -0.1, 1.0), n=4, length=4.0, spread=0.6, mat="tuft", seed=11)


def build(s):
    base.build(s, face=face)


def materials():
    mats = base.materials()
    mats.update({
        "straw": T.stalks(T.STRAW, seed=6501, strand=1.0, mold=0.3, root=2.4, tip=3.4),
        "tuft": T.stalks(T.STRAW, seed=6503, strand=1.0, mold=0.1, root=2.0, tip=4.4),
        "beard": T.shag(T.STRAW_DEAD, seed=6505, ragged=1.0),
        "brow": T.shag(T.STRAW_DEAD, seed=6519, ragged=1.0),
        "twine": T.shag(T.BURLAP_DARK, seed=6507, ragged=0.0),
        "hollow": T.mouth(seed=6509),
        "halo": T.glowing(T.TOXIC_DIM, seed=6511, base_pal=T.MOUTH),
        "ember": T.eye(T.EYE_TOXIC, seed=6513),
        "maw": T.mouth(seed=6515),
        "stub": T.stalks(T.STRAW_DEAD, seed=6517, strand=1.0, mold=0.2, root=2.0, tip=4.0),
    })
    return mats
