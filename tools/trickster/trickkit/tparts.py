"""
Shape helpers for the trickster candidates, on top of the Rimefall kit's Shape (Bedrock units, 16 a block, y up, the
feet on y = 0, the FRONT faces -z, the model's own LEFT is +x) and the fire kit's (leg, arc, mirror, mx).

  crow          a crow perched (or flying, wings open) at a spot, facing any way
  icicles       icicles hanging under a run of points
  straw_burst   straws bursting out of a cuff, a collar or a seam
  grin          a wide grin: a dark (or glowing) mouth slit along an arc, with stitches or teeth across it
  stitched_eye  a cross stitch, a button or a glowing cut-out eye on a face
  brim_hat      a hat with a flat brim and a rounded crown
  top_hat       a tall stovepipe hat
  cone          a stack of shrinking boxes (a pointed hat, a straw cone, a sheaf's top)
  scythe        a long haft with a curved blade
  ribbon        a strip of cloth hanging along a curve
  tatters       a row of ragged strips hanging from a hem
  blob_front    where the front of a Shape.blob really is at (x, y): its stepped slices, not a smooth ellipse
  on_face       points on a blob's front (for eyes, mouths, stitches that sit on it, not inside it or off it)
  front_over    the most forward front of a blob over a rectangle of its face
  face_box      a flat feature (an eye, a tooth, a patch) that sits half in, half out of a blob's stepped face
  face_line     a line of such pieces across a face (a mouth, a stitched brow, a scar)
  settle_faces  slides face pieces apart so none flickers (call once after a face; the Coat of Crows' base does)
"""
import math

import numpy as np

from firekit.parts import arc
from rimekit.shapes import catmull, unit, v3

UP = np.array([0.0, 1.0, 0.0])


def facing(yaw_deg):
    """(forward, own left) for a yaw in degrees (0 = the model's front, -z; positive turns towards its own left, +x)."""
    a = math.radians(yaw_deg)
    f = np.array([math.sin(a), 0.0, -math.cos(a)])
    left = np.array([-math.cos(a), 0.0, -math.sin(a)]) * -1.0
    return f, left


def crow(s, at, yaw_deg, k=1.0, wings_open=0.0, body="crow", beak="beak", eye="crow_eye", legs=True, tail_up=0.0):
    """
    A crow perched with its feet at `at`, facing yaw_deg (0 = the model's front), `k` times a crow's size (about half a
    block long at 1). `wings_open` 0 folded, 1 spread wide and raised (taking off, or in flight).
    """
    f, side = facing(yaw_deg)
    p = v3(at)
    body_c = p + UP * (3.5 * k)
    s.blob(body_c, (2.6 * k, 2.6 * k, 4.0 * k), body, axis=UP * 0.85 + f * 0.3, side=side, slices=2)
    head = body_c + f * (3.5 * k) + UP * (2.5 * k)
    s.blob(head, (2.0 * k, 2.0 * k, 2.0 * k), body, slices=2)
    s.seg(head + f * (1.4 * k), head + f * (4.4 * k) - UP * (0.8 * k), max(1.0, k), max(1.0, k), beak, side=side)
    for sg in (1.0, -1.0):
        e = head + side * sg * (1.7 * k) + f * (0.6 * k) + UP * (0.5 * k)
        s.seg(e, e + side * sg * 0.6, 1, 1, eye, side=f)
        wo = wings_open
        wing_tip = body_c - f * (5.0 * k * (1.0 - wo * 0.4)) + side * sg * ((2.5 + wo * 9.0) * k) + UP * (wo * 4.0 * k)
        s.seg(body_c + side * sg * (2.0 * k) + f * (1.0 * k), wing_tip, max(1.0, 3.0 * k * (1.0 + wo * 0.6)), 1, body,
              side=unit(np.cross(wing_tip - body_c, side)) if wo < 0.5 else f)
        if legs:
            s.seg(p + side * sg * (1.0 * k) + UP * (2.0 * k), p + side * sg * (1.0 * k), 1, 1, beak)
    tail_end = body_c - f * (7.0 * k) + UP * ((tail_up - 1.0) * k)
    s.seg(body_c - f * (3.0 * k), tail_end, max(1.0, 3.0 * k), 1, body, side=side)
    return head


def icicles(s, points, lengths, mat="icicle", width=2.0, seed=0):
    """An icicle hanging under each point: a tapering cone `lengths[i]` long (a number repeats for all)."""
    pts = [v3(p) for p in points]
    if np.isscalar(lengths):
        lengths = [float(lengths) * (0.6 + 0.4 * (((i * 7 + seed * 3) % 5) / 4.0)) for i in range(len(pts))]
    for p, L in zip(pts, lengths):
        if L < 1.5:
            continue
        w = width if L > 4 else max(1.0, width - 1.0)
        s.cone(p + UP * 0.8, p - UP * L, w, mat, w1=1.0)


def straw_burst(s, origin, direction, n=5, length=6.0, spread=0.55, mat="straw", seed=0, droop=0.5):
    """`n` straws bursting from `origin` along `direction`, fanned out by `spread` and drooping under their weight."""
    o = v3(origin)
    d = unit(direction)
    a = unit(np.cross(d, UP if abs(d[1]) < 0.9 else np.array([1.0, 0.0, 0.0])))
    b = unit(np.cross(d, a))
    for i in range(n):
        t = (i + 0.5) / n
        ang = 2.0 * math.pi * (t + seed * 0.13)
        r = spread * (0.5 + 0.5 * (((i * 5 + seed) % 3) / 2.0))
        dd = unit(d + a * math.cos(ang) * r + b * math.sin(ang) * r - UP * droop * 0.5)
        L = length * (0.7 + 0.3 * (((i * 3 + seed * 7) % 4) / 3.0))
        s.seg(o, o + dd * L, 1, 1, mat)


def grin(s, center, half_w, rise, forward, mat="mouth", w=2, h=2, teeth=None, tooth_every=2.0, stitch=None,
         n=7, up=UP, tooth_len=2.0, wrap=0.0):
    """
    A wide grin across a face: a mouth slit `h` tall along an arc from -half_w to +half_w round `center`, its corners
    `rise` units higher than its middle (negative: a frown). `forward` points out of the face. `teeth` (a material):
    pointed teeth hanging from its top edge every `tooth_every` units. `stitch` (a material): stitches across it.
    `wrap`: its corners sit that many units further back than its middle (so it follows a round head).
    """
    c = v3(center)
    f = unit(forward)
    u = unit(v3(up) - np.dot(v3(up), f) * f)
    side = unit(np.cross(u, f))
    pts = []
    for i in range(n):
        t = -1.0 + 2.0 * i / (n - 1)
        x = t * half_w
        y = rise * t * t
        pts.append(c + side * x + u * y - f * wrap * t * t)
    for a, b in zip(pts[:-1], pts[1:]):
        s.seg(a, b, h, w, mat, side=u, ext=0.5)
    if teeth is not None:
        total = half_w * 2.0
        count = max(2, int(total / tooth_every))
        for i in range(count + 1):
            t = -1.0 + 2.0 * i / count
            p = c + side * (t * half_w) + u * (rise * t * t + h * 0.5) + f * (0.6 - wrap * t * t)
            s.cone(p, p - u * tooth_len, 1, teeth, w1=1.0, steps=1)
    if stitch is not None:
        for i in range(1, n - 1, 1):
            t = -1.0 + 2.0 * i / (n - 1)
            p = c + side * (t * half_w) + u * (rise * t * t) + f * (0.7 - wrap * t * t)
            s.seg(p - u * (h * 0.5 + 1.5), p + u * (h * 0.5 + 1.5), 1, 1, stitch, side=side)
    return pts


def glow_eye(s, at, size, forward, mat="eye", depth=1.0, up=UP):
    """A glowing eye set into a face at `at` (its front just proud of the surface), `size` (w, h) units."""
    f = unit(forward)
    u = unit(v3(up) - np.dot(v3(up), f) * f)
    side = unit(np.cross(u, f))
    p = v3(at)
    w, h = (size, size) if np.isscalar(size) else size
    s.plate(p + f * (depth * 0.5 - 0.6), f, u, w, h, max(1.0, depth), mat)
    return side


def brim_hat(s, center, brim_w, brim_d, crown=(7.0, 4.0, 7.0), mat="hat", band=None, tilt=None, droop=0.0,
             brim_t=1):
    """
    A hat sitting at `center` (the brim's middle): a flat brim `brim_w` x `brim_d`, a rounded crown on it (radii), a
    band round the crown's foot. `tilt` (rot degrees) tips the whole hat. `droop`: the brim's front and back hang down.
    Returns the crown's top.
    """
    c = v3(center)
    rot = tilt
    s.box(c, (brim_w, brim_t, brim_d), mat, rot=rot, pivot=c)
    if droop > 0:
        for sg in (1.0, -1.0):
            p = c + np.array([0.0, -droop * 0.5, sg * (brim_d * 0.5 - 1.0)])
            s.box(p, (brim_w * 0.8, 1, 3), mat, rot=rot, pivot=c, inflate=0.05)
    top = c + UP * (crown[1] * 2.0)
    s.blob(c + UP * (crown[1] + 0.5), crown, mat, slices=2)
    if band is not None:
        s.box(c + UP * 1.5, (crown[0] * 2.0 + 1, 2, crown[2] * 2.0 + 1), band, rot=rot, pivot=c, inflate=0.1)
    return top


def top_hat(s, base, height, width, brim, mat="hat", band=None, lean=(0.0, 0.0, 0.0)):
    """A stovepipe hat standing on `base`: a brim `brim` wide, a tall crown `width` wide and `height` tall, leaning."""
    b = v3(base)
    top = b + UP * height + v3(lean)
    s.plate(b, UP, np.array([0.0, 0.0, -1.0]), brim, brim, 1, mat)
    s.seg(b, top, width, width, mat, side=np.array([1.0, 0.0, 0.0]), ext=0.0)
    if band is not None:
        s.seg(b + UP * 0.6, b + UP * 3.0 + v3(lean) * (3.0 / height), width + 1, width + 1, band,
              side=np.array([1.0, 0.0, 0.0]), inflate=0.05)
    return top


def cone(s, base, tip, r0, mat, steps=None, r1=1.0, axis_side=None):
    """A pointed cone of stacked crossed boxes from a `r0`-round base to a tip (rounder than Shape.cone)."""
    b = v3(base)
    t = v3(tip)
    L = np.linalg.norm(t - b)
    steps = steps or max(2, int(round(L / 3.0)))
    d = unit(t - b)
    side = axis_side if axis_side is not None else (np.array([1.0, 0.0, 0.0]) if abs(d[1]) > 0.9 else
                                                    unit(np.cross(d, UP)))
    for k in range(steps):
        t0 = k / steps
        t1 = (k + 1) / steps
        r = r0 + (r1 - r0) * (t0 + t1) / 2.0
        a = b + (t - b) * t0
        c = b + (t - b) * t1 + d * (0.0 if k == steps - 1 else 0.4)
        w = max(1.0, 2.0 * r)
        s.seg(a, c, w, w * 0.62, mat, side=side, inflate=0.1 * (k % 2))
        if w >= 3.0:
            s.seg(a, c, w * 0.62, w, mat, side=side, inflate=0.1 * (k % 2) + 0.2)


def scythe(s, grip, haft_dir, blade_dir, haft_len=40.0, blade_len=22.0, haft_mat="haft", blade_mat="blade",
           above=6.0, bulge=6.0, blade_w=3):
    """
    A scythe held at `grip`: its haft runs along `haft_dir` from `above` units past the grip to `haft_len` beyond it;
    at the haft's top the blade curves out along `blade_dir`, bowing `bulge` units back towards the haft's end.
    Returns the haft's top.
    """
    g = v3(grip)
    hd = unit(haft_dir)
    top = g + hd * above
    end = g - hd * (haft_len - above)
    s.seg(end, top, 2, 2, haft_mat)
    bd = unit(v3(blade_dir) - np.dot(v3(blade_dir), hd) * hd)
    tip = top + bd * blade_len - hd * (blade_len * 0.25)
    pts = arc(top, tip, bulge, n=6, normal=-hd)
    normal = unit(np.cross(bd, hd))
    for a, b in zip(pts[:-1], pts[1:]):
        s.seg(a, b, 1, blade_w, blade_mat, side=normal, ext=0.5)
    s.seg(top - hd * 1.0, top + hd * 1.5, 3, 3, haft_mat, inflate=0.1)
    return top


def ribbon(s, control, width, mat, n=6, thick=1, face=None):
    """A ribbon (a streamer, a scarf's tail) hanging along a curve through `control`, `width` wide, `thick` thick."""
    pts = catmull([v3(p) for p in control], n + 1)
    for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        d = b - a
        fc = face if face is not None else unit(np.cross(d, UP)) if abs(unit(d)[1]) < 0.95 else np.array([0, 0, 1.0])
        side = unit(np.cross(unit(d), fc))
        s.seg(a, b, width, thick, mat, side=side, ext=0.5, inflate=0.05 * (i % 2))


def tatters(s, start, end, top_y, length, width, mat, n=5, out=None, seed=0, sway=1.5):
    """A row of `n` ragged strips hanging from a hem running from `start` to `end` (their tops at the hem)."""
    a = v3(start)
    b = v3(end)
    for i in range(n):
        t = (i + 0.5) / n
        p = a + (b - a) * t
        L = length * (0.65 + 0.35 * (((i * 7 + seed * 5) % 5) / 4.0))
        o = unit(out) if out is not None else np.array([0.0, 0.0, -1.0])
        swing = o * (sway * (((i * 3 + seed) % 3) - 1))
        s.seg(p, p - UP * L + swing, width, 1, mat, side=unit(b - a), ext=0.5, inflate=0.05 * (i % 2))


def ring_points(center, radius, n, phase=0.0, yfn=None):
    c = v3(center)
    out = []
    for k in range(n):
        a = 2.0 * math.pi * (k + phase) / n
        p = c + np.array([math.cos(a) * radius, 0.0, math.sin(a) * radius])
        if yfn is not None:
            p[1] = yfn(k, p)
        out.append(p)
    return out


def blob_front(center, radii, x, y, slices=None, cross=0.62):
    """
    The z of the front (-z side) of an upright Shape.blob(center, radii, slices=slices, cross=cross) at model x, y,
    exactly as the game draws it: its slices are boxes rounded to whole units (the second, deeper one of each slice
    grown by 0.1), two crossed per slice, so the surface is stepped. A smooth-ellipse guess hides features inside it or
    leaves them floating off it. None if (x, y) misses the blob. For blobs with no `axis`.
    """
    c = v3(center)
    rx, ry, rz = (float(r) for r in radii)
    if slices is None:
        slices = int(max(2, min(16, round(2.0 * ry / 3.2))))
    t = float(max(1, int(round(2.0 * ry / slices))))
    slices = max(2, int(round(2.0 * ry / t)))
    ry = slices * t / 2.0
    k = int(math.floor((y - c[1] + ry) / t))
    if k < 0 or k >= slices:
        return None
    yc = -ry + k * t + t / 2.0
    f = max(math.sqrt(max(0.0, 1.0 - (yc / (ry + t * 0.35)) ** 2)), 0.32)
    a = rx * f
    b = rz * f
    dx = abs(x - c[0])
    rnd = lambda v: max(1, int(round(v)))      # noqa: E731  (Shape.box's whole-unit sizes)
    if a < 2.6 or b < 2.6:
        return c[2] - rnd(2 * b) / 2.0 if dx <= rnd(2 * a) / 2.0 else None
    if dx <= rnd(2 * a * cross) / 2.0 + 0.1:
        return c[2] - rnd(2 * b) / 2.0 - 0.1
    if dx <= rnd(2 * a) / 2.0:
        return c[2] - rnd(2 * b * cross) / 2.0
    return None


_FACE_N = [0]


def _record(s, cube):
    """Remembers a face piece on its Shape, for settle_faces()."""
    if not hasattr(s, "_face_cubes"):
        s._face_cubes = []
    s._face_cubes.append(cube)
    return cube


def _shift_z(cube, dz):
    o = list(cube.origin)
    o[2] += dz
    cube.origin = tuple(o)
    if cube.pivot is not None:
        p = list(cube.pivot)
        p[2] += dz
        cube.pivot = tuple(p)


def settle_faces(s, step=0.137, rounds=24):
    """
    Slides the face pieces made by face_box and face_line forward (towards -z), 0.137 units at a time (an uneven step:
    the pieces' depths are whole units, so an even step lands them on each other's planes again), until none shares a
    face plane with another box. Faces in one plane flicker in the game, and the flicker fix
    (rimekit/zfight.py, which treats faces within 0.064 units as one plane) would otherwise swell the pieces by up to a
    unit on every side, smearing eyes, mouths and stitches into blobs. Call it once after building a face (the Coat of
    Crows' base does). Returns how many slides it made.
    """
    from rimekit import zfight
    cubes = getattr(s, "_face_cubes", [])
    if not cubes:
        return 0
    ids = {id(c) for c in cubes}
    moved = 0
    for _ in range(rounds):
        pairs = [p for p in zfight.clashes(s.m) if id(p[0]) in ids or id(p[1]) in ids]
        if not pairs:
            break
        done = set()
        for a, b in pairs:
            both = [x for x in (a, b) if id(x) in ids]
            c = min(both, key=lambda x: int(np.prod(x.size)))      # the smaller piece slides (a stitch over a mouth)
            if id(c) in done:
                continue
            done.add(id(c))
            _shift_z(c, -step)
            moved += 1
    return moved


def front_over(center, radii, x0, x1, y0, y1, slices=None, cross=0.62, step=0.5):
    """The most forward front of the blob over the rectangle x0..x1, y0..y1 (the z a flat feature there must clear)."""
    best = None
    for x in np.arange(min(x0, x1), max(x0, x1) + 1e-6, step):
        for y in np.arange(min(y0, y1), max(y0, y1) + 1e-6, step):
            z = blob_front(center, radii, x, y, slices, cross)
            if z is not None and (best is None or z < best):
                best = z
    return best if best is not None else v3(center)[2] - float(radii[2])


def face_box(s, center, radii, at, size, mat, slices=None, cross=0.62, proud=0.6, depth=2, up=UP, rot_z=0.0,
             zref=None):
    """
    A flat feature on a blob's face (an eye, a patch, a tooth, a piece of a mouth): `size` (w, h) units centred on
    `at` (x, y), `depth` units deep, its front `proud` units in front of the most forward bit of the blob under it, so
    it always sits half in and half out of the stepped surface (never buried, never floating). `rot_z` tilts it in the
    face's plane (degrees, positive turns its top towards the model's own left, +x). `zref`: measure `proud` from this
    z instead (give every layer of one feature the same zref, e.g. front_over the whole mouth, so a glow sits in front of
    its dark slit and stitches in front of both). Keep a feature on the blob's broad front (Shape.blob's deeper box,
    about cross x its width across): past it the surface steps back and the feature would stand off it.
    """
    w, h = size
    r = math.hypot(w, h) / 2.0
    zf = zref if zref is not None else front_over(center, radii, at[0] - r, at[0] + r, at[1] - r, at[1] + r, slices,
                                                  cross)
    zc = zf - proud + depth / 2.0
    a = math.radians(rot_z)
    upv = np.array([-math.sin(a), math.cos(a), 0.0])
    return _record(s, s.plate((float(at[0]), float(at[1]), zc), (0, 0, -1), upv, w, h, depth, mat))


def face_line(s, center, radii, pts, width, mat, slices=None, cross=0.62, proud=0.6, depth=2, zref=None):
    """A line across a blob's face (a mouth, a stitched brow, a scar) through the (x, y) points, `width` units tall:
    each piece flat, its front `proud` in front of the blob under it, or of `zref` (see face_box)."""
    pts = [np.array([float(p[0]), float(p[1])]) for p in pts]
    # Each line's pieces reach past their points by their own amount, and neighbouring pieces differ by a hair (as
    # Shape.taper's do), so no two pieces' faces share a plane (they'd flicker, and the flicker fix would swell them).
    _FACE_N[0] += 1
    ext = 0.45 + 0.11 * (_FACE_N[0] % 4)
    for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        r = width / 2.0 + 0.5
        zf = zref if zref is not None else front_over(center, radii, min(a[0], b[0]) - r, max(a[0], b[0]) + r,
                                                      min(a[1], b[1]) - r, max(a[1], b[1]) + r, slices, cross)
        zc = zf - proud + depth / 2.0
        d = b - a
        side = np.array([-d[1], d[0], 0.0])          # across the line, in the face's plane (`width` tall)
        side = side / max(np.linalg.norm(side), 1e-9)
        _record(s, s.seg((a[0], a[1], zc), (b[0], b[1], zc), width, depth, mat, side=side, ext=ext,
                         inflate=0.1 * (i % 2)))
def on_face(center, radii, points, lift=0.3, slices=None):
    """
    Each (x, y) of `points` put on the blob's front: z = the front there, brought forward by `lift`. A feature 1 unit
    thick centred on such a point sticks out lift + 0.5 and sinks 0.5 - lift into the head (attached, not buried). Points
    that miss the blob get its narrowest slice's front. Use them for eye plates, mouth segments and stitches.
    """
    out = []
    for x, y in points:
        z = blob_front(center, radii, x, y, slices)
        if z is None:
            z = v3(center)[2] - float(radii[2]) * 0.32
        out.append(np.array([float(x), float(y), z - lift]))
    return out
