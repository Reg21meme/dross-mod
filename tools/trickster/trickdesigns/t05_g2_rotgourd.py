"""No. 5G2 the Coat of Crows with a rotten carved gourd for a head: jagged scowling eyes, a crooked grin pouring light."""
import numpy as np

from kit import noise
from kit.paint import palette, pick
from rimekit.mats import _factory, _out, _outline, _shade, _speck
from trickdesigns import crowcoat_base as base
from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 5.62
LABEL = "5G2"
ID = "crowcoatgourd"
NAME = "Coat of Crows"
TITLE = "Lord of the Watching Flock"
MOOD = "rotten gourd"
GROUP = "boss"
BLURB = ("The Coat of Crows wearing a head it grew in its own dead field: a great rotten gourd jammed into its empty "
         "collar, sagging to one side and split, grey mould and black rot creeping over its ribs, little Blightcaps "
         "sprouting from the split. Jagged scowling eyes and a crooked grin of rind teeth are carved into it, and poison "
         "light pours out of them and drips down its chin; its crooked stalk has torn up through the crown of its hat. "
         "About 6.5 blocks tall.")

# Meant to pass through: the stalk torn up through the hat (its brim, band and crown).
PIERCE_OK = {("stem", "hat"), ("stem", "hatband")}

HEAD_R = (7.5, 9.0, 6.8)
SLICES = 6
CROSS = 0.8              # the gourd's front is a broad flat face (Shape.blob's cross-section)

# The carving, as seen from the front (column 0 at x -5.5, the viewer's left; row 0 from y 94 down to 93):
#   g the light inside a cut    f the pale rotten flesh of a cut's lower wall    t a tooth of rind left in the grin
#   o light dripping down the rind    c a crack with the light in it
FACE_X = -5.5
FACE_TOP = 94.0
FACE = [
    ".....c.....",      # 93-94  the gourd split down its front from the stalk
    "....c......",      # 92-93
    "gg...c...gg",      # 91-92  the eyes: slanted wedges, down towards the nose: a glare
    "gggg...gggg",      # 90-91
    "fgggg.ggggf",      # 89-90
    ".ffgg.ggffc",      # 88-89  (a crack running down its cheek from the eye)
    "...ff.ff..c",      # 87-88
    "....ggg...c",      # 86-87  the nose
    "....fgf...g",      # 85-86  the grin, crooked: its right corner hitched up into the cheek
    "g....f....g",      # 84-85
    "gg.gg.gg.gf",      # 83-84  rind teeth hanging from its top lip...
    "fgggggggggg",      # 82-83
    ".fgg.gg.gf.",      # 81-82  ...and jutting up from its bottom lip
    "..ff.ff.f..",      # 80-81
    "...o...o...",      # 79-80  the light pouring over its chin
    "...o.......",      # 78-79
]
LAYERS = {               # material and how far in front of the rind (each its own depth: no two share a plane)
    "c": ("crack", 0.22),
    "g": ("glow", 0.34),
    "f": ("flesh", 0.47),
    "o": ("drip", 0.73),
}

STEM = [np.array([1.6, 93.0, -1.2]), np.array([1.9, 106.1, -1.6]), np.array([3.9, 106.4, -2.0]),
        np.array([5.0, 105.2, -2.3])]


def carve(s, c, rows, legend, kw):
    """Pixel art on the gourd's stepped front: each row's runs of one character a box, measured from that row's front."""
    for r, row in enumerate(rows):
        y0 = FACE_TOP - r - 1.0
        zr = P.front_over(c, HEAD_R, FACE_X, FACE_X + len(row), y0, y0 + 1.0, **kw)
        i = 0
        while i < len(row):
            j = i
            while j < len(row) and row[j] == row[i]:
                j += 1
            if row[i] in legend:
                mat, proud = legend[row[i]]
                P.face_box(s, c, HEAD_R, (FACE_X + (i + j) / 2.0, y0 + 0.5), (j - i, 1), mat, proud=proud, zref=zr,
                           **kw)
            i = j


def face(s):
    c = base.HEAD_C
    kw = dict(slices=SLICES, cross=CROSS)
    # The gourd: its broad carved front, a lobe bulging out each side (its ribs), its left one sagging out over the
    # collar's edge.
    s.blob(c, HEAD_R, "gourd", slices=SLICES, cross=CROSS)
    # (three slices each, so no two equal slices touch; each lobe off the other in place and size)
    s.blob((-4.63, 90.27, 0.57), (3.9, 5.2, 5.3), "gourd", slices=3)
    s.blob((5.01, 89.41, 0.31), (3.8, 5.2, 5.5), "gourd", axis=(-0.32, 1.0, 0.0), slices=3)   # (sagging out)
    # The split down its sagging side, where the lobe has come away from its face: the light inside it, Blightcaps
    # sprouting out of the rot beside it.
    for at, ry in (((7.43, 87.4, -5.07), -36.0), ((7.71, 90.3, -4.71), -41.0)):
        s.box(at, (1, 3, 2), "split", rot=(0.0, ry, 0.0))
    for at, d in (((7.4, 87.2, -1.3), (0.8, 0.55, -0.25)), ((8.4, 90.1, 0.2), (0.9, 0.35, 0.25))):
        a = np.array(at)
        dv = np.array(d) / np.linalg.norm(d)
        s.seg(a - dv * 0.6, a + dv * 2.0, 1, 1, "capstem")
        s.plate(a + dv * 2.4, dv, (0.0, 1.0, 0.0) if abs(dv[1]) < 0.9 else (1.0, 0.0, 0.0), 3, 3, 1, "cap")
    # Mould creeping over its top and down its right side.
    for p, sz in (((-6.4, 92.4, -2.0), (2, 2, 3)), ((-7.6, 87.0, -0.4), (1, 3, 3)), ((-3.0, 94.6, -3.6), (3, 1, 2))):
        s.box(p, sz, "mould")
    # Straw stuffed in round its foot.
    for k, ang in enumerate((-55.0, -15.0, 25.0, 60.0)):
        a = np.radians(ang)
        o = np.array([np.sin(a) * 4.6, 78.6, c[2] - np.cos(a) * 3.8])
        P.straw_burst(s, o, (np.sin(a), -0.8, -np.cos(a)), n=3, length=4.0, spread=0.5, seed=k + 7)

    # The carving.
    carve(s, c, FACE, LAYERS, kw)

    # Its stalk, torn up through the crown of the hat, crooked and hooked over; the straw of the hat frayed round the
    # hole.
    for i, (a, b) in enumerate(zip(STEM[:-1], STEM[1:])):
        w = 3 if i < 1 else 2
        s.seg(a, b, w, w, "stem", ext=0.5, inflate=0.05 * (i % 2))
    P.straw_burst(s, np.array([1.7, 104.3, -1.3]), (0.0, 1.0, 0.0), n=5, length=2.5, spread=1.2, mat="straw",
                  seed=4, droop=0.2)


def build(s):
    base.build(s, face=face)


ROT_ORANGE = palette("#3a1806", "#58260a", "#77360f", "#954714", "#b05a1b", "#c97025")   # the rotten rind
FLESH = palette("#4e4622", "#6c612e", "#8b7f3f", "#a99c52", "#c4b86a", "#d9cf89")       # the rotten flesh at a cut
STALK = palette("#1d1e0e", "#2b2c14", "#3b3c1b", "#4e4e23", "#62602d", "#777339")       # a dry, dead-green stalk


@_factory(True)
def ribbed(pal, spot_pal, rot_pal, ribs=10, seed=6201):
    """A rotten gourd's rind: dark grooves running down it (by angle round its upright axis), mould spots, black rot
    seeping up from its foot and down its sagging side."""
    cx, cz = float(base.HEAD_C[0]), float(base.HEAD_C[2])

    def paint(tx):
        Q = tx.Pw
        ang = np.arctan2(Q[:, 0] - cx, Q[:, 2] - cz)
        groove = np.cos(ang * ribs)
        k = 3.1 + groove * 0.7 + (noise.fbm(Q, 2.0, 2, seed) - 0.5) * 1.1 + _shade(tx) * 0.6
        k = np.where(groove < -0.8, k - 1.4, k)
        col = pick(pal, k)
        id1, _id2, _border, f1, _c = noise.voronoi(Q, 4.0, seed + 1)
        spot = (noise.hash_ids(id1, id1, seed + 2) < 0.28) & (f1 < 1.2)
        col = np.where(spot[:, None], pick(spot_pal, 2.4 + (_speck(Q, seed + 3) - 0.5) * 1.6), col)
        low = np.clip((84.0 - Q[:, 1]) / 6.0, 0.0, 1.0) + np.clip((Q[:, 0] - 4.0) / 6.0, 0.0, 1.0) * 0.6
        r = noise.fbm(noise.warp(Q, 1.0, 6.0, seed + 4), 4.0, 3, seed + 5)
        col = np.where((r < low * 0.55)[:, None], pick(rot_pal, 1.2 + r * 3.0), col)
        col = _outline(tx, col, 0.1)
        return _out(tx, col)

    return paint


def materials():
    mats = base.materials()
    mats.update({
        "gourd": ribbed(ROT_ORANGE, T.MOLD_PALE, T.BOG, seed=6201),
        "stem": T.stalks(STALK, seed=6203, mold=0.35, root=1.2, tip=3.4),
        "crack": T.glowing(T.TOXIC, seed=6207, base_pal=T.MOUTH),
        "split": T.glowing(T.TOXIC, seed=6225, base_pal=T.MOUTH),
        "glow": T.glowing(T.TOXIC, seed=6209, base_pal=T.MOUTH),
        "flesh": T.solid(FLESH, seed=6213, idx=3.0),
        "drip": T.glowing(T.OOZE, seed=6217),
        "capstem": T.stem(seed=6219),
        "cap": T.cap(seed=6221, cell=2.5),
        "mould": T.shag(T.MOLD_PALE, seed=6223, ragged=0.6),
    })
    return mats
