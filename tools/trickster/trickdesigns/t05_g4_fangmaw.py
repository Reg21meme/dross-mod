"""No. 5G4 the Coat of Crows with a burlap sack head torn open into a huge maw of rusty nails and bone shards."""
import math

import numpy as np

from kit.paint import palette
from trickdesigns import crowcoat_base as base
from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 5.64
LABEL = "5G4"
ID = "crowcoatfang"
NAME = "Coat of Crows"
TITLE = "Lord of the Watching Flock"
MOOD = "fanged maw"
GROUP = "boss"
BLURB = ("The Coat of Crows with a mouldering sack for a head, torn open into a maw far too big for it: its ragged edges "
         "crowded with teeth of rusty nails and splintered bone, rips running on up into its cheeks, torn flaps of "
         "sacking curling back, and deep in its throat a poison light that flares when it screams. Two small eyes burn "
         "sunk under a heavy brow of stitched sacking. About 6.5 blocks tall.")

# Meant to pass through: the rope noose cinching the sack's neck (and into the dark inside the coat behind it).
PIERCE_OK = {("rope", "sack"), ("rope", "void")}

CROSS = 0.8
CZ = -0.5                # the sack's middle front to back (base.HEAD_C's z)
# The stuffed sack, bottom to top: (y0, y1, width, depth). Cinched at the neck, its face a tall flat front (z -7.1 from
# y 80.5 to 91.5, the cheeks narrower below y 85.5 to keep inside the collar), its top just under the hat's brim.
SACK = [(77.5, 80.5, 10, 10), (80.5, 85.5, 12, 13), (85.5, 91.5, 15, 13), (91.5, 95.5, 13, 11)]
FRONT = CZ - 13 / 2.0 - 0.1          # the flat face's z (the deeper box of a slice is grown by 0.1)
DUMMY_C = np.array([0.0, 86.5, CZ])  # (face_box wants a blob; every piece here is measured from FRONT)
DUMMY_R = (7.5, 9.0, 6.5)
KW = dict(slices=6, cross=CROSS, zref=FRONT)

# The maw, as seen from the front (column 0 at x -6, the viewer's left; row 0 from y 87 down to 86):
#   m the dark inside    g the poison light in its throat    G the light at its brightest
MAW_X, MAW_TOP = -6.0, 87.0
MAW = [
    "..mmmmmmm...",     # 86-87  (torn ragged: not the same on both sides)
    ".mmmggggmm..",     # 85-86
    ".mmgGGGGgmm.",     # 84-85
    ".mmgGGGGgmm.",     # 83-84
    "..mmggggmm..",     # 82-83
    "...mmmmmm...",     # 81-82
]
MAW_LAYERS = {"m": ("maw", 0.30), "g": ("throat", 0.55), "G": ("throatcore", 0.80)}
# Its teeth: (root x, root y, direction (x, y), length, kind). Bone shards and rusty nails take turns, so neighbours
# (which overlap a little) are at their own depths.
TEETH = [
    (-3.6, 87.4, (0.15, -1.0), 3, "bone"), (-2.4, 87.4, (-0.05, -1.0), 3, "nail"), (-1.2, 87.4, (0.1, -1.0), 2, "bone"),
    (0.0, 87.4, (0.0, -1.0), 3, "nail"), (1.2, 87.4, (-0.1, -1.0), 3, "bone"), (2.4, 87.4, (0.08, -1.0), 2, "nail"),
    (3.6, 87.0, (-0.2, -1.0), 2, "bone"),
    (-2.4, 81.0, (0.1, 1.0), 2, "nail"), (-1.2, 81.0, (-0.08, 1.0), 2, "bone"), (0.0, 81.0, (0.05, 1.0), 2, "nail"),
    (1.2, 81.0, (0.12, 1.0), 2, "bone"), (2.4, 81.0, (-0.1, 1.0), 2, "nail"),
    (-4.9, 83.6, (1.0, 0.1), 2, "bone"), (4.9, 83.5, (-1.0, 0.15), 2, "bone"),
]


def sack(s, mat):
    """The sack's slices: two crossed boxes each, like Shape.blob's, the deeper one grown a hair."""
    for y0, y1, w, d in SACK:
        c = (0.0, (y0 + y1) / 2.0, CZ)
        s.box(c, (w, y1 - y0, d * CROSS), mat)
        s.box(c, (w * CROSS, y1 - y0, d), mat, inflate=0.1)


def fbox(s, at, size, mat, proud, rot_z=0.0, depth=2):
    return P.face_box(s, DUMMY_C, DUMMY_R, at, size, mat, proud=proud, rot_z=rot_z, depth=depth, **KW)


def fline(s, pts, width, mat, proud, depth=2):
    P.face_line(s, DUMMY_C, DUMMY_R, pts, width, mat, proud=proud, depth=depth, **KW)


def carve(s, rows, x_left, y_top, legend):
    """Pixel art on the flat face: each row's runs of one character a box."""
    for r, row in enumerate(rows):
        y0 = y_top - r - 1.0
        i = 0
        while i < len(row):
            j = i
            while j < len(row) and row[j] == row[i]:
                j += 1
            if row[i] in legend:
                mat, proud = legend[row[i]]
                fbox(s, (x_left + (i + j) / 2.0, y0 + 0.5), (j - i, 1), mat, proud)
            i = j


def tooth(s, x, y, d, length, kind):
    """A tooth from its root (sewn into the sacking at the maw's edge) along d: a bone shard (a wide root, a narrow
    splintered point) or a rusty nail (a thin shaft, its head at the root)."""
    d = np.array(d, dtype=float)
    d /= np.linalg.norm(d)
    rot = math.degrees(math.atan2(-d[0], d[1]))       # (a face_box's height runs along (-sin, cos) of its turn)
    root = np.array([x, y])
    if kind == "bone":
        rl = max(1, int(round(length * 0.5)))
        fbox(s, root + d * (rl / 2.0), (2, rl), "shard", 1.05, rot_z=rot)
        fbox(s, root + d * (rl + (length - rl) / 2.0 - 0.4), (1, max(1, length - rl + 1)), "shard", 1.18, rot_z=rot)
    else:
        fbox(s, root + d * (length / 2.0 + 0.2), (1, length), "nail", 1.31, rot_z=rot)
        fbox(s, root, (2, 1), "nailhead", 1.44, rot_z=rot)


def face(s):
    sack(s, "sack")
    # The noose cinching the sack's neck, straw poking out under it.
    s.ring((0.0, 79.2, CZ + 0.3), (0, 1, 0), 5.4, 2, 2, "rope", n=8)
    for k, ang in enumerate((-70.0, -25.0, 25.0, 70.0)):
        a = math.radians(ang)
        o = np.array([math.sin(a) * 4.6, 78.2, CZ - math.cos(a) * 4.6])
        P.straw_burst(s, o, (math.sin(a), -0.9, -math.cos(a)), n=3, length=4.0, spread=0.5, seed=k + 31)

    # The maw torn far too wide, the poison light deep in its throat.
    carve(s, MAW, MAW_X, MAW_TOP, MAW_LAYERS)
    # The rips running on up from its corners into the cheeks, straw poking out of them.
    for sg, pts in ((1.0, [(3.6, 85.6), (4.9, 86.8), (5.4, 88.6)]), (-1.0, [(-4.5, 85.7), (-5.0, 86.8), (-5.5, 88.2)])):
        fline(s, pts, 1, "maw", 0.47)
        P.straw_burst(s, np.array([pts[1][0], pts[1][1], FRONT + 0.3]), (sg * 0.6, 0.3, -1.0), n=2, length=2.5,
                      spread=0.6, seed=int(sg + 41), droop=0.2)
    # Torn flaps of sacking curling back from its corners.
    for at, rz in (((-3.9, 86.9), 28.0), ((4.1, 86.4), -34.0), ((-3.5, 81.2), -22.0), ((3.3, 81.3), 18.0)):
        fbox(s, at, (3, 1), "flap", 0.92, rot_z=rz)
    # The teeth.
    for x, y, d, length, kind in TEETH:
        tooth(s, x, y, d, length, kind)

    # Small eyes sunk deep under a heavy brow of stitched sacking (the brow stands out past them).
    for sg in (1.0, -1.0):
        at = (sg * 2.6, 88.4)
        fbox(s, at, (3, 2), "socket", 0.30, rot_z=sg * 15.0)
        fbox(s, (at[0] - sg * 0.15, at[1] - 0.15), (2, 1), "eye", 0.55, rot_z=sg * 15.0)
        brow = [(sg * 1.0, 89.5), (sg * 3.0, 90.0), (sg * 5.2, 90.5)]
        fline(s, brow, 2, "brow", 0.95, depth=3)
        for k, x in enumerate((1.9, 3.9)):
            y = 89.5 + (x - 1.0) * 0.24
            fbox(s, (sg * x, y), (1, 2), "stitch", 1.32 + 0.13 * k, rot_z=sg * 14.0)


def build(s):
    base.build(s, face=face)


SACK_PAL = palette("#2d2b1a", "#3d3a24", "#4f4b2f", "#625d3a", "#767046", "#8b8453")     # a mouldering olive sack
SACK_DARK = palette("#1a1910", "#252318", "#312e20", "#3e3a29", "#4c4733")


def materials():
    mats = base.materials()
    mats.update({
        "sack": T.cloth(SACK_PAL, seed=6401, folds=0.7, holes=0.0),
        "rope": T.shag(T.BURLAP_DARK, seed=6403, ragged=0.0),
        "maw": T.mouth(seed=6405),
        "throat": T.glowing(T.TOXIC_DIM, seed=6407, base_pal=T.MOUTH),
        "throatcore": T.glowing(T.TOXIC, seed=6409, base_pal=T.MOUTH),
        "flap": T.cloth(SACK_DARK, seed=6411, folds=0.3, ragged=0.6),
        "nail": T.metal(T.RUST, seed=6413, rust=0.9),
        "nailhead": T.metal(T.IRON, seed=6415, rust=0.7),
        "shard": T.bone(seed=6417, cracks=0.4),
        "socket": T.mouth(seed=6421),
        "eye": T.eye(T.EYE_TOXIC, seed=6423),
        "brow": T.cloth(T.BURLAP_DARK, seed=6425, folds=0.4),
        "stitch": T.solid(T.COAL, seed=6427, idx=2.4),
    })
    return mats
