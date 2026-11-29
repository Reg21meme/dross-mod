"""
The Coat of Crows' tailoring (the user, November 29, 2026: "make it look 100% better; make it the same level of detail
everywhere"): painters that sew seams, stitched patches and quilting onto a cloth by where it sits on the coat, weather
it (grime run down, mould crept up from the hem, mildew, rot stains, threadbare edges, sun-faded tops, the dark inside
under a hem), trim a sash with embroidery, and paint a material's boxes by their tag.

Why tags: the boss's rig (trickmobs/rig.py) hands each box to a bone by its MATERIAL (a "coat" box out on a sleeve
goes on that sleeve's bone, a "hatband" box on the hat's...). So a detail keeps the material of what it sits on and
gets its own look from its tag (`tagged`): a patch on a sleeve is a "coat" box tagged "patch", a straw sticking out
of the hat's brim a "hatband" box tagged "straw".

Every painter here wraps another (texels -> colour, alpha, glow) and keeps its alpha and glow.
"""
import numpy as np

from blightkit import bmats as B
from kit import noise
from kit.paint import palette, pick
from rimekit.mats import _box_frame, _shade, _speck, _tags

THREAD = palette("#3d392f", "#524d40", "#69634f", "#807960", "#968e73")       # old bone-coloured thread, grimy
TARNISH = palette("#2d240f", "#463817", "#62501f", "#7d6828", "#978233")      # tarnished gold embroidery
LINING = palette("#1c0605", "#2a0a08", "#3a0f0b", "#4b150f", "#5d1c14")       # a dark red lining
MILDEW = palette("#26300f", "#344115", "#43541b", "#546822", "#677c2b")        # dull sickly yellow-green
INSIDE = palette("#050504", "#0a0a08", "#10100c", "#171711")                    # the coat's empty dark inside


def _res(o, n):
    return dict(color=np.array(o["color"], dtype=float).reshape(n, 3), alpha=np.array(o["alpha"], dtype=float),
                glow=np.array(o["glow"], dtype=float).reshape(n, 4))


def tagged(default, looks):
    """Paints each box by its tag: `looks` {tag: painter}; untagged boxes (and other tags) get `default`."""

    def paint(tx):
        tags = _tags(tx)
        col = np.zeros((tx.n, 3))
        alpha = np.zeros(tx.n)
        glow = np.zeros((tx.n, 4))
        left = np.ones(tx.n, dtype=bool)
        for tag, painter in list(looks.items()) + [(None, default)]:
            m = left.copy() if tag is None else (tags == tag)
            if not m.any():
                continue
            o = _res(painter(tx.subset(m)), int(m.sum()))
            col[m], alpha[m], glow[m] = o["color"], o["alpha"], o["glow"]
            left &= ~m
        return dict(color=np.clip(col, 0, 255), alpha=np.clip(alpha, 0, 255), glow=glow)

    paint.opaque = bool(getattr(default, "opaque", False)) and all(bool(getattr(p, "opaque", False))
                                                                  for p in looks.values())
    return paint


def _unit(v):
    v = np.asarray(v, dtype=float)
    return v / np.linalg.norm(v)


def sewn(base, lines=(), under_seams=False, patches=(), braids=(), thread=THREAD, ink=2.0, seed=0):
    """
    Seams and patches sewn on by where the cloth sits (world units, Bedrock frame: front -z, own left +x):

    lines        (point, normal, along, facing, lo, hi): a seam where the plane through `point` square to `normal`
                 meets the cloth, on faces looking within about 55 degrees of `facing` (None: any), from lo to hi
                 along `along` (measured from `point`): a dark line with a row of stitches beside it
    under_seams  True: a seam down the underside of every box out past |x| 9 along its length (the sleeves)
    patches      (centre, normal, u, (half_u, half_v), palette, seed): a patch of other cloth on the faces looking
                 its way (within 2.5 units of `centre` across), its edge darkened and stitched round
    braids       (point, normal, along, facing, lo, hi): like a line, but a band of tarnished gold braid (every third
                 texel darker) with a shadow under it, a lord's trim
    """

    def paint(tx):
        o = _res(base(tx), tx.n)
        col = o["color"].copy()
        Pw, Nw = tx.Pw, tx.Nw
        dye = pick(thread, ink + (_speck(Pw, seed + 1) - 0.5) * 1.6)
        for (p, n, along, facing, lo, hi) in lines:
            p, n, al = np.asarray(p, float), _unit(n), _unit(along)
            d = (Pw - p) @ n
            t = (Pw - p) @ al
            ok = (t >= lo) & (t <= hi)
            if facing is not None:
                ok &= (Nw @ _unit(facing)) > 0.55
            line = ok & (np.abs(d) < 0.51)
            stitch = ok & (d >= 0.51) & (d < 1.51) & ((np.floor(t) % 2) == 0)
            col = np.where(line[:, None], col * 0.5, col)
            col = np.where(stitch[:, None], dye, col)
        if under_seams:
            q, size = _box_frame(tx)
            cen_x = np.array([tx.cubes[i].center()[0] for i in tx.cube_index])
            sleeve = (np.abs(cen_x) > 9.0) & (Nw[:, 1] < -0.45) & (np.abs(tx.N[:, 1]) < 0.5)
            across = np.where(np.abs(tx.N[:, 0]) > 0.5, q[:, 2] - size[:, 2] / 2.0, q[:, 0] - size[:, 0] / 2.0)
            line = sleeve & (np.abs(across) < 0.51)
            stitch = sleeve & (np.abs(across) >= 0.51) & (np.abs(across) < 1.51) & ((np.floor(q[:, 1]) % 2) == 0)
            col = np.where(line[:, None], col * 0.5, col)
            col = np.where(stitch[:, None], dye, col)
        for (c, n, u, half, pal, pseed) in patches:
            c, n = np.asarray(c, float), _unit(n)
            u = _unit(np.asarray(u, float) - (np.asarray(u, float) @ n) * n)
            v = np.cross(n, u)
            r = Pw - c
            ru, rv = r @ u, r @ v
            inside = ((Nw @ n) > 0.55) & (np.abs(r @ n) < 2.5) & (np.abs(ru) < half[0]) & (np.abs(rv) < half[1])
            if not inside.any():
                continue
            k = (2.5 + np.sin(ru * 1.3 + rv * 0.4) * 0.4 + (noise.fbm(Pw, 2.0, 2, pseed) - 0.5) * 1.4
                 + _shade(tx) * 0.6)
            pcol = pick(pal, k)
            rim = (half[0] - np.abs(ru) < 1.0) | (half[1] - np.abs(rv) < 1.0)
            alt = (np.floor(ru) + np.floor(rv)) % 2 == 0
            pcol = np.where((rim & alt)[:, None], dye, np.where(rim[:, None], pcol * 0.7, pcol))
            col = np.where(inside[:, None], pcol, col)
        for (p, n, along, facing, lo, hi) in braids:
            p, n, al = np.asarray(p, float), _unit(n), _unit(along)
            d = (Pw - p) @ n
            t = (Pw - p) @ al
            ok = (t >= lo) & (t <= hi)
            if facing is not None:
                ok &= (Nw @ _unit(facing)) > 0.55
            band = ok & (np.abs(d) < 0.51)
            shadow = ok & (d <= -0.51) & (d > -1.51)
            dark = (np.floor(t) % 3) == 0
            gold = pick(TARNISH, 2.7 + (_speck(Pw, seed + 2) - 0.5) * 1.2 + _shade(tx) * 0.5 - dark * 1.4)
            col = np.where(shadow[:, None], col * 0.6, col)
            col = np.where(band[:, None], gold, col)
        o["color"] = np.clip(col, 0, 255)
        return o

    paint.opaque = getattr(base, "opaque", False)
    return paint


def weathered(base, grime=0.35, mould=0.0, mould_low=0.0, mould_high=0.0, stains=0.15, mildew=0.06, fray=0.3,
              fade=0.12, inside_below=None, under_pal=None, seed=0):
    """
    Old cloth left out in a dead field: grime run down in long streaks, mould crept up from below `mould_high` (all of
    it at `mould_low`) and settled on what faces up, a few dull mildew spots, dark rot stains, threadbare edges, the
    tops faded by the sun. `inside_below`: faces looking down under this height show the coat's empty dark inside
    (its hem); `under_pal`: every face looking down shows this (a lining).
    """

    def paint(tx):
        o = _res(base(tx), tx.n)
        col = o["color"].copy()
        Pw, Nw = tx.Pw, tx.Nw
        y = Pw[:, 1]
        up = Nw[:, 1] > 0.55
        down = Nw[:, 1] < -0.55
        if fade > 0:
            dust = pick(B.BONE_DARK, 2.5 + (_speck(Pw, seed + 1) - 0.5) * 1.5)
            col = np.where(up[:, None], col * (1.0 - fade) + dust * fade, col)
        if grime > 0:
            st = noise.fbm(Pw * np.array([1.0, 0.09, 1.0]), 2.6, 2, seed + 2)
            col = np.where((st < grime * 0.42)[:, None] & ~up[:, None], col * 0.7, col)
        if stains > 0:
            r = noise.fbm(noise.warp(Pw, 1.4, 5.0, seed + 3), 3.4, 3, seed + 4)
            stain = r < stains * 0.34
            col = np.where(stain[:, None], col * 0.42 + pick(B.BOG, 2.0 + r * 4.0) * 0.4, col)
        if mould > 0 and mould_high > mould_low:
            h = np.clip((mould_high - y) / (mould_high - mould_low), 0.0, 1.0)
            n = noise.fbm(noise.warp(Pw, 1.2, 6.0, seed + 5), 3.0, 3, seed + 6)
            grow = (n < h * mould * 0.9) | (up & (n < 0.22 + h * mould * 0.5))
            mk = 2.2 + (noise.fbm(Pw, 1.5, 2, seed + 7) - 0.5) * 2.4
            col = np.where(grow[:, None], col * 0.35 + pick(B.MOLD, mk) * 0.65, col)
        if mildew > 0:
            id1, _id2, _b, f1, _c = noise.voronoi(Pw, 3.2, seed + 8, jitter=0.9)
            spot = (noise.hash_ids(id1, 0, seed + 9) < mildew) & (f1 < 0.75)
            col = np.where(spot[:, None], pick(MILDEW, 2.0 + (noise.hash_ids(id1, 1, seed) - 0.5) * 2.4), col)
        if fray > 0:
            worn = (tx.edge < 0.55) & ~down & (_speck(Pw, seed + 10) < fray)
            col = np.where(worn[:, None], col * 1.28 + 6.0, col)
        if under_pal is not None:
            col = np.where(down[:, None], pick(under_pal, 2.0 + (noise.fbm(Pw, 2.0, 2, seed + 11) - 0.5) * 2.0), col)
        if inside_below is not None:
            hole = down & (y < inside_below)
            col = np.where(hole[:, None], pick(INSIDE, 1.5 + (_speck(Pw, seed + 12) - 0.5) * 2.0), col)
        o["color"] = np.clip(col, 0, 255)
        return o

    paint.opaque = getattr(base, "opaque", False)
    return paint


def stitched(base, thread=THREAD, min_face=2.5, dark=0.72, ink=2.0, seed=0):
    """A row of stitches round the edge of every face at least `min_face` units both ways (a patch sewn on, a hemmed
    lapel, a cuff): the outermost texels by turns thread and shadow."""

    def paint(tx):
        o = _res(base(tx), tx.n)
        col = o["color"]
        ring = (tx.edge < 0.55) & (tx.FW >= min_face) & (tx.FH >= min_face)
        alt = ((np.floor(tx.A) + np.floor(tx.B)) % 2) == 0
        dye = pick(thread, ink + (_speck(tx.Pw, seed + 1) - 0.5) * 1.6)
        col = np.where((ring & alt)[:, None], dye, np.where(ring[:, None], col * dark, col))
        o["color"] = np.clip(col, 0, 255)
        return o

    paint.opaque = getattr(base, "opaque", False)
    return paint


def trimmed(base, trim=TARNISH, seed=0):
    """A sash's embroidered edges: along each box's length, the outermost texels of its broad faces worked in a braid of
    tarnished gold thread (every third texel darker), and a fold line shaded down the middle of a wide one."""

    def paint(tx):
        o = _res(base(tx), tx.n)
        col = o["color"]
        q, size = _box_frame(tx)
        broad = np.abs(tx.N[:, 2]) > 0.5
        x = q[:, 0]
        edge = broad & ((x < 1.0) | (x > size[:, 0] - 1.0))
        braid = (np.floor(q[:, 1]) % 3) == 0
        gold = pick(trim, 2.6 + (_speck(tx.Pw, seed + 1) - 0.5) * 1.4 + _shade(tx) * 0.5 - braid * 1.4)
        col = np.where(edge[:, None], gold, col)
        fold = broad & (np.abs(x - size[:, 0] / 2.0) < 0.51) & (size[:, 0] >= 6)
        col = np.where(fold[:, None], col * 0.78, col)
        o["color"] = np.clip(col, 0, 255)
        return o

    paint.opaque = getattr(base, "opaque", False)
    return paint
