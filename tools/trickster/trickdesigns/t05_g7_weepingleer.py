"""No. 5G7 the Coat of Crows with a whitewashed sack for a face: a painted leer far too wide, narrow eyes weeping rot."""
import math

import numpy as np


from kit import noise
from kit.paint import bevel, palette, pick
from rimekit.mats import _centres, _factory, _out, _outline, _shade
from trickdesigns import crowcoat_base as base
from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 5.67
LABEL = "5G7"
ID = "crowcoatleer"
NAME = "Coat of Crows"
TITLE = "Lord of the Watching Flock"
MOOD = "weeping leer"
GROUP = "boss"
BLURB = ("The Coat of Crows wearing a pale, bleached old sack like a mask. "
         "Painted on it, a leer far too wide, black-lipped and dark inside, one corner hooked up higher than the other, "
         "under narrow slanted eyes that glow poison green. Black streaks of rot weep down from its eyes to its painted "
         "lips, the longest gathering in a black drop. One painted brow is raised as if it knows a joke you don't. "
         "About 6.5 blocks tall.")

# Meant to pass through: the ribbon tied round the sack's neck (and into the dark inside of the coat behind it).
PIERCE_OK = {("ribbon", "lime"), ("ribbon", "void")}

HEAD_R = (7.5, 9.0, 6.5)
SLICES = 6
CROSS = 0.8
EYE_Y = 89.3
GRIN_HALF = 5.2

WHITE = palette("#6a665a", "#868173", "#a29d8b", "#bbb6a3", "#cfcbb8", "#dfdbca", "#ebe8db")    # old lime whitewash
ROT_BLACK = palette("#060705", "#0c0e0a", "#13160f", "#1b2015", "#24291c")
GLINT = palette("#3a3d36", "#555950", "#70756a", "#8b9084")    # a dull wet sheen on black


@_factory(True)
def whitewash(seed=6701, flake=0.14, grime=0.4):
    """An old sack whitened with lime: pale and chalky, grime run down it in streaks, flakes of paint gone (the burlap
    showing through), a fine crazing."""
    under = T.cloth(T.BURLAP, seed=seed + 9, folds=0.5)

    def paint(tx):
        sack = under(tx)["color"]
        cen = _centres(tx)
        k = 4.4 + (noise.fbm(tx.Pw, 3.0, 2, seed) - 0.5) * 1.0 + _shade(tx) * 0.6 + bevel(tx.P, tx.N, cen, 1.0) * 0.4
        col = pick(WHITE, k)
        g = noise.fbm(tx.Pw * np.array([2.5, 0.22, 2.5]), 3.0, 2, seed + 3)
        col = np.where((g < grime * 0.4)[:, None], col * 0.8, col)
        _i1, _i2, border, _f, _c = noise.voronoi(noise.warp(tx.Pw, 1.0, 6.0, seed + 4), 3.0, seed + 5)
        col = np.where((border < 0.04)[:, None], col * 0.82, col)
        f = noise.fbm(noise.warp(tx.Pw, 0.8, 4.0, seed + 1), 2.4, 2, seed + 2)
        col = np.where((f > 1.0 - flake)[:, None], sack, col)
        col = _outline(tx, col, 0.08)
        return _out(tx, col)

    return paint


def grin_y(x):
    """The leer's height at x: far too wide, its corners hooked up into the cheeks, its left (+x) corner higher."""
    t = x / GRIN_HALF
    return 81.6 + (2.4 + 0.8 * t) * t * t


def face(s):
    c = base.HEAD_C
    kw = dict(slices=SLICES, cross=CROSS)
    # The sack, bleached pale (5G3's colour, the user's pick); a dark twine ribbon tied round its neck in a bow.
    s.blob(c, HEAD_R, "lime", slices=SLICES, cross=CROSS)
    s.ring((0.0, 79.0, c[2] + 0.3), (0, 1, 0), 5.4, 2, 2, "ribbon", n=8)

    # The leer: black lips, the dark mouth inside, painted teeth; every layer measured from one depth.
    # (pieces long enough that none meets the one after next: they'd share a plane)
    line = [(x, grin_y(x)) for x in np.linspace(-GRIN_HALF, GRIN_HALF, 5)]
    inner = [(x, grin_y(x)) for x in np.linspace(-GRIN_HALF + 0.9, GRIN_HALF - 0.9, 4)]
    zg = P.front_over(c, HEAD_R, -GRIN_HALF - 1.5, GRIN_HALF + 1.5, grin_y(0) - 2.0, grin_y(GRIN_HALF) + 2.0, **kw)
    for i, (a, b) in enumerate(zip(line[:-1], line[1:])):      # (each piece a hair further out: at the bends they
        P.face_line(s, c, HEAD_R, [a, b], 4, "lips", proud=0.30 + 0.08 * i, zref=zg, **kw)      # overlap)
    P.face_line(s, c, HEAD_R, inner, 2, "redmouth", proud=0.80, zref=zg, **kw)
    for x in (-3.2, -1.6, 0.0, 1.6, 3.2):
        P.face_box(s, c, HEAD_R, (x, grin_y(x) + 0.1), (1, 2), "teeth", proud=0.98, zref=zg, **kw)

    # The eyes: narrow slanted slits glowing poison green in smears of black paint.
    ze = P.front_over(c, HEAD_R, -6.0, 6.0, EYE_Y - 2.0, EYE_Y + 3.5, **kw)
    for sg in (1.0, -1.0):
        at = (sg * 3.2, EYE_Y)
        rot = sg * 14.0
        P.face_box(s, c, HEAD_R, at, (6, 2), "kohl", proud=0.35, rot_z=rot, zref=ze, **kw)
        P.face_box(s, c, HEAD_R, (at[0], at[1] + 0.1), (4, 1), "eye", proud=0.56, rot_z=rot, zref=ze, **kw)
        # a painted flick out from its outer corner, up towards the temple
        P.face_line(s, c, HEAD_R, [(sg * 5.4, EYE_Y + 0.6), (sg * 6.3, EYE_Y + 1.9)], 1, "kohl", proud=0.48,
                    zref=ze, **kw)
    # Its brows: its right one low and angled into a scowl, its left one raised in a sly arch.
    P.face_line(s, c, HEAD_R, [(-0.9, EYE_Y + 1.6), (-3.2, EYE_Y + 2.4), (-5.4, EYE_Y + 3.2)], 1, "kohl", proud=0.45,
                zref=ze, **kw)
    P.face_line(s, c, HEAD_R, [(0.9, EYE_Y + 2.4), (2.8, EYE_Y + 3.6), (4.8, EYE_Y + 3.0)], 1, "kohl", proud=0.45,
                zref=ze, **kw)

    # The tears of rot (redone, the user, November 29, 2026: "make the black tears on his face look better"): two thin
    # streaks under each eye (not three bars side by side), each welling up under the eye, meandering down the cheek
    # and slanting a little outward with it, ending in a fat bead on the cheek; the two sides differ (his left
    # eye weeps further).
    zt = P.front_over(c, HEAD_R, -6.0, 6.0, 80.0, EYE_Y, **kw)
    top = EYE_Y - 1.2
    w, smear, bead_size, proud = TEAR_WIDTH, TEAR_SMEAR, TEAR_BEAD, TEAR_PROUD
    #       (side, x under the eye, how far down towards the lips (0..1), sideways drift, its bead)
    TEARS = ((1.0, 2.5, 0.74, 0.5, True), (1.0, 4.6, 0.4, 0.35, True),
             (-1.0, 2.2, 0.58, 0.45, True), (-1.0, 4.3, 0.26, 0.3, False))
    for k, (sg, dx, run, drift, bead) in enumerate(TEARS):
        if TEAR_ONE and dx > 4.0:          # (only the inner streak under each eye)
            continue
        x0 = sg * dx
        y_end = top - (top - (grin_y(x0) + 2.0 - 0.5)) * run         # (running into the lips' edge at most)
        n = max(3, int((top - y_end) / 2.4) + 1)    # (pieces at least 2.4 long: one never meets the one after next)
        pts = []
        for j, y in enumerate(np.linspace(top, y_end, n)):
            u = j / (n - 1)
            wob = 0.18 * math.sin(j * 2.3 + k * 1.7) if 0 < j < n - 1 else 0.0
            pts.append((x0 + sg * drift * u * u + wob, y))
        P.face_line(s, c, HEAD_R, pts, w, "tear", proud=proud, zref=zt, **kw)
        # where it wells up under the eye: a short wider smear
        if smear:
            P.face_box(s, c, HEAD_R, (x0, top - 0.2), smear, "tear", proud=proud + 0.08, zref=zt, **kw)
        if bead and bead_size:
            xe, ye = pts[-1]
            P.face_box(s, c, HEAD_R, (xe, ye - 0.8), bead_size, "drop", proud=proud + 0.22, zref=zt, **kw)


# The tears' look (their width across, the smear where each wells up and the bead it ends in, in units (None: none),
# how far they stand off the sack): the user's pick of five, T1 "a little thinner" (December 19, 2026: "make his tears
# thinner"; until then 1 wide, a 2 x 1 smear and a 2 x 2 bead; the options: boss-previews/blightwood/trickster/tears/).
TEAR_WIDTH = 0.6
TEAR_SMEAR = (1.2, 0.8)
TEAR_BEAD = (1.2, 1.2)
TEAR_PROUD = 0.64
TEAR_ONE = False         # True: one streak under each eye, not two


def build(s):
    base.build(s, face=face)


SACK = palette("#4a4535", "#5f5944", "#757055", "#8c8668", "#a29c7d", "#b8b293")   # 5G3's bleached old sack


def materials():
    mats = base.materials()
    mats.update({
        # (the user, November 28, 2026: "I don't like the blood, but 5G3's face colour and 5G7's face is the match":
        # 5G3's bleached sack instead of the whitewash, and no blood red)
        "lime": T.cloth(SACK, seed=6701, folds=0.7),
        "ribbon": T.cloth(T.BURLAP_DARK, seed=6703, folds=0.4),
        "lips": T.painted(T.COAL, seed=6705, idx=2.0),
        "redmouth": T.mouth(seed=6707),
        "teeth": T.painted(WHITE, seed=6709, idx=5.0),
        "kohl": T.painted(T.COAL, seed=6711, idx=1.5),
        "eye": T.glowing(T.TOXIC, seed=6713, base_pal=T.MOUTH),
        "tear": T.painted(ROT_BLACK, seed=6715, idx=2.0),
        "drop": T.painted(ROT_BLACK, seed=6717, idx=1.0),    # no green on his lips (the user, November 29, 2026)
        "glint": T.painted(GLINT, seed=6719, idx=2.5),       # the wet glint on a tear's bead
    })
    return mats
