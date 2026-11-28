"""No. 5G1 the Coat of Crows with a burlap sack head: angry cut eyes, a stitched V brow, a grin stitched far too wide."""
import math

import numpy as np

from trickdesigns import crowcoat_base as base
from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 5.61
LABEL = "5G1"
ID = "crowcoatstitch"
NAME = "Coat of Crows"
TITLE = "Lord of the Watching Flock"
MOOD = "stitched grin"
GROUP = "boss"
BLURB = ("The Coat of Crows with a face at last: a burlap sack head stuffed into its empty collar, angry slanted eyes cut "
         "into it with poison light behind them, a brow of thick black stitches pulled down into a scowl, and a grin "
         "stitched far too wide, from ear to ear, the light leaking out between the stitches. Straw pokes out under the "
         "rope noose at its neck. Its crows sit on its shoulders, its sleeves and its hat's brim; every scarecrow in its "
         "dead field wears a sack like it, and when it laughs the stitches of its grin strain. About 6.5 blocks tall.")

# Meant to pass through: the stitches sewn across the mouth's slit, the rope noose round the sack's neck.
PIERCE_OK = {("stitch", "mouth"), ("rope", "burlap"), ("rope", "void")}

HEAD_R = (7.5, 9.0, 6.5)
SLICES = 6
CROSS = 0.8              # the sack's front is a broad flat face (Shape.blob's cross-section)
EYE_SLANT = 20.0         # degrees: the eyes' inner ends lower, a scowl


GRIN_HALF = 4.8          # the grin's half width (it stays on the sack's broad flat front)


def grin_y(x):
    """The grin's height at x: far too wide for a face, its corners pulled up into the cheeks."""
    return base.HEAD_C[1] - 4.6 + 2.4 * (x / GRIN_HALF) ** 2


def face(s):
    c = base.HEAD_C
    kw = dict(slices=SLICES, cross=CROSS)
    # The sack, a rope noose at its neck with straw poking out under it.
    s.blob(c, HEAD_R, "burlap", slices=SLICES, cross=CROSS)
    s.ring((0.0, 79.0, c[2] + 0.3), (0, 1, 0), 5.4, 2, 2, "rope", n=8)
    for k, ang in enumerate((-60.0, -20.0, 20.0, 60.0)):
        a = math.radians(ang)
        o = np.array([math.sin(a) * 5.0, 78.0, c[2] - math.cos(a) * 4.5])
        P.straw_burst(s, o, (math.sin(a), -0.8, -math.cos(a)), n=3, length=4.0, spread=0.5, seed=k + 3)

    # The eyes: slanted slits cut in the sack (dark rims, poison light in them), inner ends lower: a scowl. The brow:
    # thick black thread pulled down into a V over each eye.
    for sg in (1.0, -1.0):
        at = (sg * 3.0, c[1] + 2.0)
        z = P.front_over(c, HEAD_R, at[0] - 3.0, at[0] + 3.0, at[1] - 2.0, at[1] + 4.5, **kw)
        P.face_box(s, c, HEAD_R, at, (5, 3), "socket", proud=0.4, rot_z=sg * EYE_SLANT, zref=z, **kw)
        P.face_box(s, c, HEAD_R, at, (3, 1), "eye", proud=0.7, rot_z=sg * EYE_SLANT, zref=z, **kw)
        P.face_line(s, c, HEAD_R, [(sg * 0.8, c[1] + 4.0), (sg * 5.2, c[1] + 5.4)], 1, "brow", proud=0.5,
                    zref=z, **kw)

    # The grin: a dark slit with the light shining out of it, thick pale stitches pulled across it (every layer
    # measured from one depth, so they stack in the right order).
    xs = np.linspace(-GRIN_HALF, GRIN_HALF, 9)
    line = [(x, grin_y(x)) for x in xs]
    z = P.front_over(c, HEAD_R, -GRIN_HALF - 1.5, GRIN_HALF + 1.5, grin_y(0) - 2.0, grin_y(GRIN_HALF) + 2.0, **kw)
    P.face_line(s, c, HEAD_R, line, 3, "mouth", proud=0.4, zref=z, **kw)
    P.face_line(s, c, HEAD_R, line[1:-1], 1, "mouthglow", proud=0.6, zref=z, **kw)
    for x in (-3.6, -1.8, 0.0, 1.8, 3.6):
        P.face_box(s, c, HEAD_R, (x, grin_y(x)), (1, 5), "stitch", proud=0.9, zref=z, **kw)
    # A patch sewn on its cheek.
    P.face_box(s, c, HEAD_R, (-3.6, c[1] - 1.0), (3, 2), "patch", proud=0.4, **kw)


def build(s):
    base.build(s, face=face)


def materials():
    mats = base.materials()
    mats.update({
        "burlap": T.cloth(T.BURLAP, seed=5701, folds=0.6),
        "stitch": T.solid(T.BONE_DARK, seed=5703, idx=1.2),
        "brow": T.solid(T.COAL, seed=5705, idx=2.0),
        "rope": T.shag(T.BURLAP_DARK, seed=5707, ragged=0.0),
        "socket": T.mouth(seed=5709),
        "eye": T.glowing(T.TOXIC, seed=5711, base_pal=T.MOUTH),
        "mouth": T.mouth(seed=5717),
        "mouthglow": T.glowing(T.TOXIC, seed=5713, base_pal=T.MOUTH),
        "patch": T.cloth(T.BLOOD, seed=5715),
    })
    return mats
