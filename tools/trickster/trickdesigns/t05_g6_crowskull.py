"""No. 5G6 the Coat of Crows with a giant crow's skull for a head: a long cracked beak, deep sockets with poison light."""
import math

import numpy as np

from kit import noise
from kit.paint import bevel, palette, pick, rgba
from rimekit.mats import _centres, _factory, _out, _outline, _shade
from trickdesigns import crowcoat_base as base
from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 5.66
LABEL = "5G6"
ID = "crowcoatskull"
NAME = "Coat of Crows"
TITLE = "Lord of the Watching Flock"
MOOD = "crow skull"
GROUP = "boss"
BLURB = ("The Coat of Crows wearing the skull of the first crow, grown as big as a man's chest: bleached bone gone grey "
         "and cracked, poison light seeping out of the cracks, its long beak jutting out of the collar and hooking down, "
         "the black sheath still clinging to its tip. Deep in its sockets poison light burns under a heavy brow, and a few "
         "black feathers still cling round its neck and crown. When it laughs its beak gapes and the light in its throat "
         "flares. About 6.5 blocks tall.")

# Meant to pass through: nothing yet.
PIERCE_OK = set()

HEAD_R = (8.5, 7.0, 6.5)                   # the cranium: wide over the sockets, narrow at its foot (in the collar)
HEAD_C = np.array([0.0, 88.5, -0.5])       # (its top on the hat's underside: 88.5 + 7 = 95.5)
SLICES = 7
CROSS = 0.8
EYE_X = 4.1
EYE_Y = 87.9

SKULL_DARK = palette("#2e2b23", "#423e33", "#575244", "#6d6755", "#847d68", "#9a9380")   # its grimy brow
SKULL = palette("#5c5747", "#79735f", "#97907a", "#b4ad95", "#ccc5ac", "#dfd9c3", "#ece7d6")   # bleached, grimy bone


@_factory(True)
def cracked_bone(pal, seed=6601, cracks=0.5, glow=0.0, grime=0.5, outline=0.1, bev=0.7):
    """Bleached bone: soft bevels, grime in blotches, a web of dark cracks; `glow` of them lit poison green."""

    def paint(tx):
        cen = _centres(tx)
        n = noise.fbm(tx.Pw * np.array([1.0, 0.6, 1.0]), 2.5, 2, seed)
        k = 3.0 + (n - 0.5) * 1.6 + bevel(tx.P, tx.N, cen, 1.0) * bev + _shade(tx) * 0.5
        col = pick(pal, k)
        g = noise.fbm(noise.warp(tx.Pw, 1.0, 5.0, seed + 1), 4.0, 3, seed + 2)
        col = np.where((g < grime * 0.32)[:, None], col * 0.6 + pick(T.BOG, np.full(tx.n, 3.0)) * 0.4, col)
        _i1, _i2, border, _f, _c = noise.voronoi(noise.warp(tx.Pw, 1.5, 7.0, seed + 3), 5.5, seed + 4)
        crack = (border < 0.05 * (0.6 + cracks)) & (noise.fbm(tx.Pw, 6.0, 2, seed + 5) < 0.3 + cracks * 0.35)
        col = np.where(crack[:, None], pick(pal, np.full(tx.n, 0.0)) * 0.7, col)
        gl = None
        if glow > 0:
            hot = crack & (noise.fbm(tx.Pw, 9.0, 2, seed + 6) < glow)
            col = np.where(hot[:, None], pick(T.TOXIC, np.full(tx.n, 2.0)), col)
            gl = np.where(hot[:, None], rgba(pick(T.TOXIC, np.full(tx.n, 4.0)), 230.0), 0.0)
        col = _outline(tx, col, outline)
        return _out(tx, col, None, gl)

    return paint


def _up(d):
    """The beak's 'up' across a segment going along d (square to it, in the model's yz plane, towards +y)."""
    n = np.cross(np.array([1.0, 0.0, 0.0]), d)
    return n / max(np.linalg.norm(n), 1e-9)


def beak(s, ctrl, widths, depths, mats, ridge_upto=99):
    """A beak along a smooth curve: each piece a wide box with a narrower ridge along its top (a crow's culmen)."""
    pts = P.catmull([np.array(p, dtype=float) for p in ctrl], len(widths) + 1)
    for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        d = (b - a) / np.linalg.norm(b - a)
        up = _up(d)
        w, h = widths[i], depths[i]
        s.seg(a, b, w, h, mats[i], side=(1, 0, 0), ext=0.5, inflate=0.1 * (i % 2))
        if i < ridge_upto and w >= 3:
            off = up * (h / 2.0)
            s.seg(a + off, b + off, max(1, w - 2), 2, mats[i], side=(1, 0, 0), ext=-0.25, inflate=0.05 + 0.1 * (i % 2))
    return pts


UPPER = [(0.0, 91.0, -5.2), (0.0, 88.8, -9.2), (0.0, 86.2, -13.2), (0.0, 83.2, -17.0), (0.0, 79.8, -19.6),
         (0.0, 76.6, -20.4), (0.0, 74.6, -19.8)]
LOWER = [(0.0, 83.4, -5.4), (0.0, 81.4, -9.6), (0.0, 79.6, -13.0), (0.0, 77.6, -15.6)]


def feather(s, root, tip, w=2, side=(1, 0, 0)):
    """One black feather: a vane tapering from its root (sunk in the bone) to a ragged tip."""
    s.cone(root, tip, w, "plume", w1=1, d0=1, d1=1, steps=2, side=side)


def face(s):
    c = HEAD_C
    kw = dict(slices=SLICES, cross=CROSS)
    # The skull: a rounded cranium over a narrower jaw.
    s.blob(c, HEAD_R, "skull", slices=SLICES, cross=CROSS)

    # The upper beak: its ridge runs down out of the brow, then the beak juts out of the collar and hooks down, the
    # cracked black sheath still on its tip.
    beak(s, UPPER, [5, 6, 5, 4, 3, 1], [4, 5, 4, 3, 2, 1], ["beak"] * 4 + ["sheath"] * 2, ridge_upto=3)
    # Its nostrils: a slit each side of the beak's root, the poison light breathing out of them.
    for sg in (1.0, -1.0):
        s.seg((sg * 2.6, 87.2, -10.0), (sg * 2.5, 85.6, -12.4), 1, 1, "throat", side=(0, 0, 1), ext=0.2)
    # The lower beak hanging open under it, the dark gape between them, the throat's light glowing in it; its jaw
    # bones running back under the cranium to their hinges.
    beak(s, LOWER, [5, 4, 3, 2], [2, 2, 2, 1], ["beak", "beak", "sheath", "sheath"], ridge_upto=0)
    up = P.catmull([np.array(p) for p in UPPER], 7)
    lo = P.catmull([np.array(p) for p in LOWER], 5)
    for i, (t, w) in enumerate(((0.2, 3), (0.4, 2))):
        a = up[int(round(t * 6)) + 1]
        b = lo[int(round(t * 4))]
        s.seg(a, b, w, 3 - i, "gape", side=(1, 0, 0), ext=0.0, inflate=0.05 * i)
    s.seg(np.array([0.0, 84.2, -7.4]), np.array([0.0, 81.2, -12.2]), 1, 1, "throat", side=(1, 0, 0), ext=0.3)
    for sg in (1.0, -1.0):
        s.seg((sg * 1.8, 82.6, -5.8), (sg * 4.4, 82.4, 0.4), 2, 2, "skull", side=(0, 1, 0), ext=0.4)
    # Its neck: a column of bones down into the collar.
    for k, (y, w) in enumerate(((80.6, 5), (78.3, 4))):
        s.box((0.0, y, -1.6 - 0.3 * k), (w, 2, 4 - (k % 2)), "skull", inflate=0.05 * k)

    # The sockets: huge, deep and dark under a heavy brow that runs down into the beak's ridge, poison light burning
    # deep in them.
    z = P.front_over(c, HEAD_R, -6.5, 6.5, EYE_Y - 2.5, EYE_Y + 2.5, **kw)
    for sg in (1.0, -1.0):
        at = (sg * EYE_X, EYE_Y)
        rot = sg * 16.0
        P.face_box(s, c, HEAD_R, at, (5, 3), "socket", proud=0.25, rot_z=rot, zref=z, **kw)
        P.face_box(s, c, HEAD_R, at, (3, 5), "socket", proud=0.42, rot_z=rot, zref=z, **kw)
        P.face_box(s, c, HEAD_R, (at[0], at[1] - 0.4), (2, 3), "ember", proud=0.63, rot_z=rot, zref=z, **kw)
        P.face_box(s, c, HEAD_R, (at[0], at[1] - 0.5), (1, 2), "eye", proud=0.86, rot_z=rot, zref=z, **kw)
    zb = P.front_over(c, HEAD_R, -6.5, 6.5, EYE_Y + 2.0, EYE_Y + 4.5, **kw)
    for sg in (1.0, -1.0):
        P.face_line(s, c, HEAD_R, [(sg * 1.6, EYE_Y + 2.0), (sg * 4.0, EYE_Y + 3.2), (sg * 6.3, EYE_Y + 3.6)], 2,
                    "brow", proud=1.4, depth=3, zref=zb, **kw)
        P.face_line(s, c, HEAD_R, [(sg * 2.4, EYE_Y - 3.0), (sg * 4.6, EYE_Y - 3.4), (sg * 6.2, EYE_Y - 2.6)], 1,
                    "brow", proud=0.9, depth=3, zref=z, **kw)

    # Cracks splitting its brow and its cheek, the poison light leaking out of them.
    z = P.front_over(c, HEAD_R, -4.5, -1.5, EYE_Y + 3.0, EYE_Y + 6.0, **kw)
    P.face_line(s, c, HEAD_R, [(-4.0, EYE_Y + 2.9), (-2.6, EYE_Y + 4.6), (-3.1, EYE_Y + 6.2)], 1, "crack", proud=0.4,
                zref=z, **kw)
    z = P.front_over(c, HEAD_R, 4.0, 6.5, EYE_Y - 5.0, EYE_Y - 3.0, **kw)
    P.face_line(s, c, HEAD_R, [(5.3, EYE_Y - 2.9), (4.3, EYE_Y - 4.3)], 1, "crack", proud=0.4, zref=z, **kw)

    # A few black feathers still clinging to it: a tuft over its right temple, one stuck to its left cheek, a ruff
    # round its neck (lying on the bone, hanging down).
    for a, b in (((-5.6, 93.0, -3.4), (-8.4, 89.0, -4.4)), ((-4.4, 93.8, -2.6), (-6.2, 90.0, -5.2)),
                 ((-6.6, 92.4, -0.8), (-9.0, 88.8, -1.0))):
        feather(s, a, b, side=(0, 0, 1))
    feather(s, (6.4, 85.6, -3.4), (7.4, 81.8, -4.6), side=(0, 0, 1))
    for a, b in (((6.8, 93.2, 1.5), (9.4, 89.8, 2.5)), ((3.0, 94.6, 5.0), (4.0, 91.0, 8.0))):
        feather(s, a, b, side=(0, 0, 1))
    for a, b in (((-2.4, 80.4, -3.8), (-3.2, 76.0, -5.0)), ((1.0, 80.0, -3.6), (1.4, 75.8, -4.8)),
                 ((3.0, 80.6, -3.0), (4.0, 76.6, -4.2))):
        feather(s, a, b, side=(1, 0, 0))


def build(s):
    base.build(s, face=face)


def materials():
    mats = base.materials()
    mats.update({
        "skull": cracked_bone(SKULL, seed=6601, cracks=0.6, glow=0.4, grime=0.7),
        "beak": cracked_bone(SKULL, seed=6621, cracks=0.4, glow=0.0, grime=0.4, outline=0.0, bev=0.3),
        "brow": cracked_bone(SKULL_DARK, seed=6603, cracks=0.3, glow=0.0, grime=0.3),
        "sheath": T.solid(T.BEAK, seed=6605, idx=2.6),
        "socket": T.mouth(seed=6607),
        "ember": T.glowing(T.TOXIC, seed=6611, base_pal=T.MOUTH),
        "eye": T.eye(T.EYE_TOXIC, seed=6609),
        "gape": T.mouth(seed=6613),
        "throat": T.glowing(T.TOXIC, seed=6615, base_pal=T.MOUTH),
        "crack": T.glowing(T.TOXIC, seed=6617, base_pal=T.MOUTH),
        "plume": T.feathers(T.FEATHER_BLACK, seed=6619),
    })
    return mats
