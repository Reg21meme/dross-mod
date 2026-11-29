"""No. 5G3 the Coat of Crows with a sewn sack head: mismatched button eyes (one torn loose), a long crooked sewn smile."""
import math

import numpy as np

from kit.paint import palette
from trickdesigns import crowcoat_base as base
from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 5.63
LABEL = "5G3"
ID = "crowcoatbutton"
NAME = "Coat of Crows"
TITLE = "Lord of the Watching Flock"
MOOD = "button eyes"
GROUP = "boss"
BLURB = ("The Coat of Crows with a pale sack head sewn shut, its corners sticking out like ears: one eye a big black "
         "coat button sewn on with blood-red thread, poison light glinting through its holes; the other button torn "
         "loose and dangling by its thread, and out of the ragged hole it left something peers back with a slit-pupilled "
         "glowing eye. A long crooked smile is sewn across it in red cross-stitches, the light leaking out of the seam, "
         "and darker patches are stitched over its sides. About 6.5 blocks tall.")

# Meant to pass through: the cross-stitches sewn across the seam, the twine round the sack's neck.
PIERCE_OK = {("stitch", "seamdark"), ("stitch", "seamglow"), ("twine", "sack"), ("twine", "void")}

HEAD_R = (7.4, 9.0, 6.6)
SLICES = 6
CROSS = 0.8              # the sack's front is a broad flat face (Shape.blob's cross-section)

# The big button (viewer's left), its holes letting the light through:  r rim, b its face, g a hole
BUTTON_X, BUTTON_TOP = -5.5, 92.0
BUTTON = [
    ".rrr.",            # 91-92
    "rgbgr",            # 90-91
    "rbbbr",            # 89-90
    "rgbgr",            # 88-89
    ".rrr.",            # 87-88
]
BUTTON_LAYERS = {"g": ("btnhole", 0.33), "b": ("btn", 0.58), "r": ("btnrim", 0.83)}
# The ragged hole where the other button was torn away, an eye peering out of it:  s the dark, e the eye, p its pupil
SOCKET_X, SOCKET_TOP = 0.5, 92.0
SOCKET = [
    ".sss.",            # 91-92
    "sepes",            # 90-91
    "sepes",            # 89-90
    ".sss.",            # 88-89
]
SOCKET_LAYERS = {"s": ("socket", 0.28), "e": ("peer", 0.52), "p": ("pupil", 0.76)}

LOOSE_C = (3.4, 85.4)    # the loose button dangling under its hole, turned on its thread
LOOSE_TILT = 20.0
SMILE = [(-5.3, 85.3), (-4.6, 83.3), (-3.0, 81.7), (-1.2, 81.0), (0.4, 81.7), (1.8, 81.1), (3.4, 80.9),
         (4.6, 81.5), (5.4, 82.7)]
STITCH_XS = (-4.9, -3.45, -2.0, -0.55, 3.3, 4.75)
BURST = (1.5, 3.0)        # where the seam has burst open: its middle x and how wide
GLOW_XS = (-4.3, -2.6, -0.9, 0.9, 2.5, 4.0, 5.0)       # (its own points: no piece of it ends where a piece of the dark one does)


def carve(s, c, rows, x_left, y_top, legend, kw, zref=None):
    """Pixel art on the sack's stepped front: each row's runs of one character a box, measured from `zref` (a flat
    button) or from that row's own front (a hole in the sack, following it)."""
    for r, row in enumerate(rows):
        y0 = y_top - r - 1.0
        zr = zref if zref is not None else P.front_over(c, HEAD_R, x_left, x_left + len(row), y0, y0 + 1.0, **kw)
        i = 0
        while i < len(row):
            j = i
            while j < len(row) and row[j] == row[i]:
                j += 1
            if row[i] in legend:
                mat, proud = legend[row[i]]
                P.face_box(s, c, HEAD_R, (x_left + (i + j) / 2.0, y0 + 0.5), (j - i, 1), mat, proud=proud, zref=zr,
                           **kw)
            i = j


def seam(s, c, pts, width, mat, prouds, zref, kw, ext=0.5):
    """A line across the sack's face (a seam), its pieces taking turns through `prouds` (three depths: with only two,
    a piece and the one after next would share a plane where they overlap on a tight bend)."""
    pts = [np.array(p, dtype=float) for p in pts]
    for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        d = b - a
        L = float(np.hypot(d[0], d[1])) + 2.0 * ext
        ang = math.degrees(math.atan2(d[1], d[0]))
        mid = (a + b) / 2.0
        P.face_box(s, c, HEAD_R, (mid[0], mid[1]), (L, width), mat, proud=prouds[i % len(prouds)], rot_z=ang,
                   zref=zref, **kw)


def smile_y(x):
    xs = [p[0] for p in SMILE]
    ys = [p[1] for p in SMILE]
    return float(np.interp(x, xs, ys))


def slope(x, h=0.3):
    """The smile's slant at x, in degrees."""
    return math.degrees(math.atan2(smile_y(x + h) - smile_y(x - h), 2.0 * h))


def face(s):
    c = base.HEAD_C
    kw = dict(slices=SLICES, cross=CROSS)
    # The sack, its two top corners sticking out sideways under the hat's brim, a cord tied tight round its neck with
    # straw poking out under it.
    s.blob(c, HEAD_R, "sack", slices=SLICES, cross=CROSS)
    for sg, droop in ((1.0, 1.4), (-1.0, 2.6)):
        s.cone((sg * 5.6, 91.6, 0.4), (sg * 10.6, 91.6 - droop, 0.9), 4, "sack", w1=1, d0=3, d1=1, steps=3)
    s.ring((0.0, 79.2, c[2] + 0.3), (0, 1, 0), 5.0, 1, 1, "twine", n=10)
    knot = np.array([1.6, 79.2, -5.4])
    s.box(knot, (2, 2, 1), "twine")
    for dx, L in ((-0.4, 3.5), (0.6, 2.6)):
        s.seg(knot + np.array([dx, -0.6, -0.1]), knot + np.array([dx * 2.5, -L, -0.5]), 1, 1, "twine", side=(1, 0, 0))
    for k, ang in enumerate((-60.0, -20.0, 25.0, 65.0)):
        a = np.radians(ang)
        o = np.array([np.sin(a) * 4.6, 78.2, c[2] - np.cos(a) * 4.0])
        P.straw_burst(s, o, (np.sin(a), -0.8, -np.cos(a)), n=3, length=3.5, spread=0.5, seed=k + 11)

    # The big button, sewn on flat with blood-red thread crossed over its middle.
    zb = P.front_over(c, HEAD_R, BUTTON_X, BUTTON_X + 5.0, BUTTON_TOP - 5.0, BUTTON_TOP, **kw)
    carve(s, c, BUTTON, BUTTON_X, BUTTON_TOP, BUTTON_LAYERS, kw, zref=zb)
    bx, by = BUTTON_X + 2.5, BUTTON_TOP - 2.5
    P.face_box(s, c, HEAD_R, (bx, by), (1, 2), "btnthread", proud=1.07, rot_z=45.0, zref=zb, **kw)
    P.face_box(s, c, HEAD_R, (bx, by), (1, 2), "btnthread", proud=1.31, rot_z=-45.0, zref=zb, **kw)

    # The torn hole, a heavy fold of sack sagging over it (a glare), threads hanging from its edge.
    carve(s, c, SOCKET, SOCKET_X, SOCKET_TOP, SOCKET_LAYERS, kw)
    zs = P.front_over(c, HEAD_R, SOCKET_X, SOCKET_X + 5.0, SOCKET_TOP - 4.0, SOCKET_TOP + 0.5, **kw)
    P.face_box(s, c, HEAD_R, (SOCKET_X + 2.4, SOCKET_TOP - 0.6), (6, 1), "sackfold", proud=0.72, rot_z=15.0, zref=zs,
               **kw)
    P.face_line(s, c, HEAD_R, [(SOCKET_X + 1.3, SOCKET_TOP - 3.6), (SOCKET_X + 0.9, SOCKET_TOP - 5.2)], 1,
                "thread", proud=0.66, zref=zs, **kw)

    # The loose button, dangling by its thread from the bottom of the hole.
    lx, ly = LOOSE_C
    zl = P.front_over(c, HEAD_R, lx - 3.0, lx + 3.0, ly - 3.0, SOCKET_TOP - 3.0, **kw)
    P.face_line(s, c, HEAD_R, [(SOCKET_X + 2.6, SOCKET_TOP - 3.7), (lx - 0.2, ly + 0.9)], 1, "thread", proud=0.79,
                zref=zl, **kw)
    P.face_box(s, c, HEAD_R, (lx, ly), (4, 2), "loosebtn", proud=0.90, rot_z=LOOSE_TILT, zref=zl, **kw)
    P.face_box(s, c, HEAD_R, (lx, ly), (2, 4), "loosebtn", proud=1.02, rot_z=LOOSE_TILT, zref=zl, **kw)
    a = np.radians(LOOSE_TILT)
    for sg in (1.0, -1.0):
        hx, hy = lx + sg * 0.75 * np.cos(a), ly + sg * 0.75 * np.sin(a)
        P.face_box(s, c, HEAD_R, (hx, hy), (1, 1), "loosehole", proud=1.15, rot_z=LOOSE_TILT, zref=zl, **kw)

    # The smile: a long crooked seam sewn shut with blood-red stitches, the light leaking out of it; right of its
    # middle the seam has burst open, the light pouring out, the broken threads hanging.
    zm = P.front_over(c, HEAD_R, -6.0, 6.0, 79.5, 85.5, **kw)
    seam(s, c, SMILE, 2, "seamdark", (0.30, 0.37, 0.44), zm, kw)
    seam(s, c, [(x, smile_y(x)) for x in GLOW_XS], 1, "seamglow", (0.62, 0.69, 0.76), zm, kw)
    bx, bw = BURST
    by = smile_y(bx)
    tilt = slope(bx) + 7.0            # (it tore open askew)
    P.face_box(s, c, HEAD_R, (bx, by), (bw + 1, 3), "seamdark", proud=0.52, rot_z=tilt, zref=zm, **kw)
    P.face_box(s, c, HEAD_R, (bx, by), (bw, 2), "seamglow", proud=0.86, rot_z=tilt, zref=zm, **kw)
    for sx, sy, lean in ((-1.0, 1.0, 20.0), (1.0, -1.0, -15.0)):
        P.face_box(s, c, HEAD_R, (bx + sx * (bw / 2.0 + 0.3), by + sy * 1.4), (1, 2), "stitch", proud=1.20,
                   rot_z=tilt + lean, zref=zm, **kw)
    for k, x in enumerate(STITCH_XS):
        P.face_box(s, c, HEAD_R, (x, smile_y(x)), (1, 3), "stitch", proud=0.97 + 0.12 * (k % 2), rot_z=slope(x),
                   zref=zm, **kw)

    # Darker patches stitched over its sides: a square sewn on with a big cross on its left, a ragged one on its right.
    s.box((7.62, 86.5, -0.6), (1, 5, 5), "patch")
    for d in ((1.0, 1.0), (1.0, -1.0)):
        xs = 8.3 if d[1] > 0 else 8.55
        s.seg((xs, 86.5 - 1.9 * d[1], -0.6 - 1.9), (xs, 86.5 + 1.9 * d[1], -0.6 + 1.9), 1, 1, "patchstitch",
              side=(1, 0, 0))
    s.box((-7.58, 85.6, 0.9), (1, 4, 6), "patch2")
    for k in range(3):
        s.box((-8.21, 87.3, -1.4 + k * 2.3), (1, 1, 1), "patchstitch")
        s.box((-8.21, 84.2, -1.5 + k * 2.3), (1, 1, 1), "patchstitch")


def build(s):
    base.build(s, face=face)


SACK = palette("#4a4535", "#5f5944", "#757055", "#8c8668", "#a29c7d", "#b8b293")       # a bleached old sack
SACK_DARK = palette("#2e2b20", "#3c382b", "#4b4636", "#5b5643", "#6c6650")
HORN = palette("#0c0b0a", "#161412", "#211e1b", "#2d2925", "#3a3530", "#4a443d")       # a black coat button


def materials():
    mats = base.materials()
    mats.update({
        "sack": T.cloth(SACK, seed=6301, folds=0.7),
        "sackfold": T.cloth(SACK_DARK, seed=6303, folds=1.0),
        "twine": T.solid(T.BLOOD, seed=6305, idx=2.2),
        "btn": T.solid(HORN, seed=6307, idx=1.6),
        "btnrim": T.solid(HORN, seed=6309, idx=4.4),
        "btnhole": T.glowing(T.TOXIC, seed=6311, base_pal=T.MOUTH),
        "btnthread": T.solid(T.BLOOD, seed=6313, idx=3.0),
        "socket": T.mouth(seed=6315),
        "peer": T.glowing(T.TOXIC, seed=6317, base_pal=T.MOUTH),
        "pupil": T.solid(T.COAL, seed=6319, idx=0.6),
        "thread": T.solid(T.BLOOD, seed=6321, idx=2.6),
        "loosebtn": T.bone(T.BONE_DARK, seed=6323, cracks=0.35),
        "loosehole": T.solid(T.COAL, seed=6325, idx=0.8),
        "seamdark": T.mouth(seed=6327),
        "seamglow": T.glowing(T.TOXIC, seed=6329, base_pal=T.MOUTH),
        "stitch": T.solid(T.BLOOD, seed=6331, idx=2.2),
        "patch": T.cloth(T.BURLAP_DARK, seed=6333, folds=0.4),
        "patch2": T.cloth(T.COAT_GREEN, seed=6335, folds=0.4, holes=0.05),
        "patchstitch": T.solid(T.BONE, seed=6337, idx=2.6),
    })
    return mats
