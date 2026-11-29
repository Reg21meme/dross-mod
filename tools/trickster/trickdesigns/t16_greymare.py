"""No. 16 The Grey Mare, the Mummer at the Door: a horse skull on a pole under a mouldy sheet, ribbons and bells."""
import math

import numpy as np

from firekit import fmats as F
from kit.paint import palette
from rimekit.shapes import catmull, unit
from trickkit import tmats as T

NUMBER = 16
ID = "greymare"
NAME = "The Grey Mare"
TITLE = "the Mummer at the Door"
MOOD = "skull mummer"
GROUP = "mobs"
BLURB = ("A midwinter mummer of the dead fields: a horse's skull on a pole held high, cracked and grinning, its lower "
         "jaw hanging open to snap, eyes of glowing green bottle glass set deep in its sockets, black cloth ears with "
         "ribbon rosettes, a studded leather bridle hung with bells and red and green ribbons streaming down its back. "
         "The rest of it is a long yellowed sheet patched and furred with mould, falling in folds over something tall "
         "and hunched to trail in the mud; one long bony arm reaches out of it to grip the pole and the reins, another "
         "swings a rusty lantern out of a slit in its front, where two green eyes watch from the dark, and bony toes "
         "peek out under its hem. It comes to the farmhouses at the edge of Blightwood's fields with its troupe of "
         "identical mares, knocking, singing, laughing through its clacking teeth; only one of the sheets has anyone "
         "inside. About 5.8 blocks tall.")

# Meant to pass through: the bony fingers closed round the pole and the reins they hold.
PIERCE_OK = {("hand", "pole"), ("hand", "rein")}

SHEET = palette("#4f4b40", "#666253", "#7f7b69", "#98947f", "#b0ac96", "#c6c2ac")       # an old sheet, yellowed
SHEET_DARK = palette("#1d1c17", "#26241e", "#2f2d25", "#39362d", "#434035", "#4e4a3e")  # its shadowed inside
MUD = palette("#2a261c", "#383325", "#48422f", "#5a533c", "#6d654b", "#827a5d")         # its hem, dragged through mud
VOID = palette("#070806", "#0d0f0b", "#141712", "#1c2019")                                # the dark inside it
CRACK = palette("#0e150a", "#16210f", "#1f2e13", "#2a3e18")                              # a crack, dim green inside
IRON_OLD = palette("#15120e", "#201b15", "#2c251d", "#3a3126", "#493e31", "#5a4d3d")     # old black iron
LEATHER = palette("#1e130c", "#2b1b10", "#3a2516", "#4a301c", "#5b3c24", "#6e4a2d")

UP = np.array([0.0, 1.0, 0.0])


# ---------------------------------------------------------------- the sheet

def ellipse(y):
    """The sheet's folds at height y: (x radius, z radius, z of the middle)."""
    ys = (0.0, 18.0, 36.0, 52.0)
    rx = np.interp(y, ys, (13.8, 12.2, 11.4, 10.8))
    rz = np.interp(y, ys, (12.0, 10.0, 8.6, 7.4))
    cz = np.interp(y, ys, (1.5, 1.0, 0.6, 0.5))
    return float(rx), float(rz), float(cz)


def on_sheet(a, y, out=0.0):
    """The point on the folds' ellipse at angle `a` (radians; -pi/2 is the front, -z) and height y, `out` further out."""
    rx, rz, cz = ellipse(y)
    return np.array([math.cos(a) * (rx + out), y, cz + math.sin(a) * (rz + out)])


def tangent(a, y):
    rx, rz, _cz = ellipse(y)
    return unit(np.array([-math.sin(a) * rx, 0.0, math.cos(a) * rz]))


def strip(s, ctrl, widths, mats, n=6, inflate0=0.0, thick=1):
    """
    A fold of the sheet hanging along a curve through `ctrl` (top to bottom), widening through `widths`; each piece
    flat to the ring of folds (its width along the ring), 1 thick. `mats`: one material, or (upper, lowest piece's).
    Returns [(point, along, outward normal, width)] for each piece's middle (to lay patches and mould on).
    """
    pts = catmull([np.asarray(p, dtype=float) for p in ctrl], n + 1)
    ws = np.interp(np.linspace(0.0, 1.0, n), np.linspace(0.0, 1.0, len(widths)), widths)
    out = []
    for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        mid = (a + b) / 2.0
        ang = math.atan2((mid[2] - ellipse(mid[1])[2]) / ellipse(mid[1])[1], mid[0] / ellipse(mid[1])[0])
        t = tangent(ang, mid[1])
        d = unit(b - a)
        nrm = unit(np.cross(t, d))
        radial = np.array([math.cos(ang), 0.0, math.sin(ang)])
        if np.dot(nrm, radial) < 0:
            nrm = -nrm
        mat = mats if isinstance(mats, str) else (mats[1] if i == n - 1 else mats[0])
        s.seg(a, b, ws[i], thick, mat, side=t, ext=0.6, inflate=inflate0 + 0.1 * (i % 2))
        out.append((mid, d, nrm, ws[i]))
    return out


def streamer(s, control, width, mat, n=6, thick=1):
    """A ribbon hanging along a curve (like tparts.ribbon, its pieces' faces kept apart so none flickers)."""
    pts = catmull([np.asarray(p, dtype=float) for p in control], n + 1)
    for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        d = unit(b - a)
        fc = unit(np.cross(d, UP)) if abs(d[1]) < 0.95 else np.array([0.0, 0.0, 1.0])
        s.seg(a, b, width, thick, mat, side=unit(np.cross(d, fc)), ext=0.5, inflate=0.11 * (i % 2))


def lay(s, piece, w, h, mat, out=0.75, slide=0.0, depth=1, down=0.0):
    """A flat patch (mould, a sewn patch) laid on a fold's piece: `w` across, `h` along it, `out` off its middle line,
    `slide` across it, `down` along it (towards the hem). Returns its middle."""
    mid, d, nrm, _w = piece
    side = unit(np.cross(d, nrm))
    at = mid + nrm * out + side * slide + d * down
    s.plate(at, nrm, d, w, h, depth, mat)
    return at


SHEET_N = 14


def sheet(s):
    """The sheet over the hidden bearer: its dark inside, the shoulders and head under it, its folds, slit, hem, train."""
    # Its shadowed inside, well within the folds (only seen in the gaps between them).
    ys = [1.0, 12.0, 24.0, 36.0, 48.0]
    rad = [ellipse(y) for y in ys]
    s.tube([(0.0, y, cz) for y, (_rx, _rz, cz) in zip(ys, rad)], [1.56 * (rx - 1.0) for rx, _rz, _cz in rad],
           "sheet_dark", depths=[1.56 * (rz - 1.0) for _rx, rz, _cz in rad])
    # The bearer's sloping shoulders and its head under the sheet, the cloth gathered over it round the pole.
    for sg, y, r in ((1.0, 50.8, (6.5, 3.0, 7.5)), (-1.0, 51.0, (6.3, 3.0, 7.7))):
        s.blob((sg * 6.0, y, 0.5), r, "sheet", slices=3)
    s.blob((0.0, 57.35, 0.8), (5.5, 5.0, 5.5), "sheet", slices=5)
    for k in range(7):
        a = 2.0 * math.pi * (k + 0.3) / 7
        r0, r1 = 3.6 + 0.4 * (k % 2), 2.0
        p0 = np.array([math.cos(a) * r0, 59.6, 0.8 + math.sin(a) * r0])
        p1 = np.array([math.cos(a) * r1, 63.2, 0.8 + math.sin(a) * r1])
        s.seg(p0, p1, 2, 1, "sheet", side=(-math.sin(a), 0.0, math.cos(a)), inflate=0.05 * (k % 3))
    s.ring((0.0, 62.6, 0.8), (0, 1, 0), 2.4, 1, 2, "rope", n=8)
    for k in range(5):                                     # the gathered ends flaring out over the cord
        a = 2.0 * math.pi * (k + 0.1) / 5
        p0 = np.array([math.cos(a) * 2.0, 62.8, 0.8 + math.sin(a) * 2.0])
        p1 = np.array([math.cos(a) * 3.6, 64.2, 0.8 + math.sin(a) * 3.6])
        s.seg(p0, p1, 2, 1, "sheet_rag", side=(-math.sin(a), 0.0, math.cos(a)), inflate=0.07 * (k % 2))

    # The folds, hanging from the shoulders and widening to the hem, every other one standing a little further out.
    # The two in front part round the slit; their hem is lifted a little (the toes peek out under it).
    pieces = {}
    step = 2.0 * math.pi / SHEET_N
    for k in range(SHEET_N):
        a = -math.pi / 2.0 + (k + 0.5) * step
        out = 1.3 * (k % 2)
        wob = 0.05 * math.sin(k * 2.3)
        front = k in (0, SHEET_N - 1)
        if front:
            sg = 1.0 if k == 0 else -1.0
            spec = ((50.0, a), (45.0, a + sg * 0.20), (40.0, a + sg * 0.23), (33.0, a + sg * 0.12), (20.0, a),
                    (4.5, a))
        else:
            spec = ((50.0, a), (38.0, a + wob), (22.0, a - wob), (9.0, a + wob * 0.5), (1.0, a))
        # (each fold starts at the neck and drapes over the shoulders)
        neck = np.array([math.cos(a) * 5.8, 55.6, 0.8 + math.sin(a) * 5.0])
        ctrl = [neck] + [on_sheet(ang, y, out) for y, ang in spec]
        pieces[k] = strip(s, ctrl, (3.0, 4.8, 5.4, 6.2, 7.0), ("sheet", "hem"), n=6 + (k % 3),
                          inflate0=0.03 * (k % 3), thick=1 + (k % 2))
    # The slit's rolled edges, and the dark inside showing between them.
    for k, sg in ((0, 1.0), (SHEET_N - 1, -1.0)):
        a = -math.pi / 2.0 + (k + 0.5) * step
        edge = []
        for y, push in ((48.5, 0.17), (44.0, 0.20), (39.0, 0.21), (34.0, 0.12)):
            ang = a + sg * push
            edge.append(on_sheet(ang, y, 0.9) - tangent(ang, y) * sg * 2.3)
        s.curve(edge, 4, [2.0, 2.0], "sheet", depths=[2.0, 2.0])
    s.plate((0.0, 41.0, -6.6), (0, 0, -1), UP, 6, 15, 1, "void")
    for sg in (1.0, -1.0):                         # (something looking out of the dark inside)
        s.box((sg * 0.85, 46.6, -7.3), (1, 1, 1), "slit_eye")
    # Rags at the hem, lying out over the mud; the train dragging behind in it.
    for k in range(SHEET_N):
        if k in (0, SHEET_N - 1):
            continue
        a = -math.pi / 2.0 + (k + 0.5) * step + 0.12 * ((k % 3) - 1)
        rad_v = np.array([math.cos(a), 0.0, math.sin(a)])
        p = on_sheet(a, 0.8, 0.75 * (k % 2) - 0.2)
        s.seg(p, p + rad_v * (2.5 + (k % 3)) + np.array([0.0, -0.3, 0.0]), 2, 1, "hem_rag",
              side=tangent(a, 0.5), inflate=0.04 * (k % 2))
    for j in range(5):
        a = math.pi / 2.0 + (j - 2) * 0.30
        rad_v = np.array([math.cos(a), 0.0, math.sin(a)])
        p0 = on_sheet(a, 0.5, -1.4)
        L = 8.0 + 3.0 * (j % 2) + (2.0 if j == 2 else 0.0)
        p1 = p0 + rad_v * L
        p0[1] = p1[1] = 0.5 + 0.17 * j
        s.seg(p0, p1, 6 - (j % 2), 1, "hem", side=tangent(a, 0.5))
        for i, dx in enumerate((-1.6, 1.4)):
            q = p1 + tangent(a, 0.5) * dx
            s.seg(q - rad_v * 0.5, q + rad_v * (2.0 + i + j % 2) + np.array([0.0, -0.2, 0.0]), 1, 1, "hem_rag",
                  side=tangent(a, 0.5))
    return pieces




def piece_at(pieces, k, frac):
    ps = pieces[k]
    return ps[int(round(frac * (len(ps) - 1)))]


def sheet_details(s, pieces):
    """What years in the mud did to the sheet: mould creeping up it, patches sewn on, mud splashed up, moth holes."""
    def out(k, extra=0.0):
        return 0.5 * (1 + k % 2) + 0.25 + extra
    # Mould, grey-green, in blotches (thicker low down and on the shoulders).
    for k, frac, w, h, sl in ((1, 0.7, 3, 4, 0.4), (2, 0.85, 4, 3, -0.5), (12, 0.55, 3, 5, 0.3), (11, 0.8, 4, 3, 0.0),
                              (4, 0.62, 3, 3, -0.6), (6, 0.8, 4, 4, 0.5), (8, 0.3, 3, 3, 0.0), (9, 0.72, 4, 4, -0.3),
                              (13, 0.85, 3, 3, 0.4), (5, 0.18, 3, 2, 0.0), (10, 0.2, 2, 3, 0.3), (3, 0.42, 2, 2, 0.2),
                              (7, 0.62, 3, 2, 0.0)):
        lay(s, piece_at(pieces, k, frac), w, h, "mould" if k % 3 else "mould_pale", out=out(k), slide=sl)
    # Patches sewn over old tears.
    for k, frac, w, h, mat in ((12, 0.35, 4, 5, "patch_b"), (1, 0.42, 3, 4, "patch_r"), (7, 0.32, 4, 4, "patch_b")):
        lay(s, piece_at(pieces, k, frac), w, h, mat, out=out(k))
    # Mud splashed up from the hem.
    for k, sl, h in ((1, 0.6, 4), (4, -0.4, 5), (6, 0.3, 3), (9, -0.5, 4), (12, 0.2, 5), (3, 0.0, 3), (10, 0.5, 3)):
        pc = pieces[k][-2]
        lay(s, pc, 3, h, "hem", out=out(k, 0.13), slide=sl, down=2.0)
    # Moth holes, the dark inside showing through.
    for k, frac, w, h in ((6, 0.45, 2, 3), (8, 0.58, 2, 2), (4, 0.3, 1, 2), (10, 0.5, 2, 2)):
        lay(s, piece_at(pieces, k, frac), w, h, "void", out=out(k, -0.05))
    # Little Blightcaps growing in the mud of its hem and train.
    for at, k in (((-9.5, 0.0, 15.5), 1.0), ((10.8, 0.0, 11.0), 0.8), ((3.5, 0.0, 22.5), 0.9), ((-12.6, 0.0, 6.0), 0.7)):
        base = np.array(at, dtype=float)
        s.box(base + UP * (1.0 * k + 0.3), (1, round(2 * k + 0.4), 1), "stem")
        s.box(base + UP * (2.4 * k + 0.6), (3, 1, 3), "cap")
        s.box(base + UP * (3.0 * k + 0.9), (1, 1, 1), "cap", inflate=0.12)


# ---------------------------------------------------------------- the skull, in its own frame

SK0 = np.array([0.0, 78.0, -6.0])          # the cranium's middle
PITCH = math.radians(14.0)                 # its snout points forward and a little down
XD = np.array([1.0, 0.0, 0.0])
UD = np.array([0.0, math.cos(PITCH), -math.sin(PITCH)])
FD = np.array([0.0, -math.sin(PITCH), -math.cos(PITCH)])
HINGE = (-3.5, -2.0)                       # the jaw's hinge (u, f)
GAPE = math.radians(21.0)                  # how far the jaw hangs open


def L(x, u, f):
    """A point in the skull's frame: x across (its own left), u up, f forward along the snout."""
    return SK0 + XD * x + UD * u + FD * f


def J(x, u, f):
    """A point of the lower jaw (given closed) swung open about its hinge."""
    hu, hf = HINGE
    du, df = u - hu, f - hf
    c, sn = math.cos(GAPE), math.sin(GAPE)
    return L(x, hu + du * c - df * sn, hf + du * sn + df * c)


JU = UD * math.cos(GAPE) + FD * math.sin(GAPE)       # the jaw's own up and forward
JF = -UD * math.sin(GAPE) + FD * math.cos(GAPE)


def lseg(s, a, b, w, d, mat, side=XD, frame=L, ext=0.4, inflate=0.0):
    return s.seg(frame(*a), frame(*b), w, d, mat, side=side, ext=ext, inflate=inflate)


def skull(s):
    """The horse skull: cranium, long tapering face, sockets with bottle-glass eyes, teeth, the jaw hanging open."""
    # Cranium (two crossed boxes, so it's rounded), the back of the skull rounded off.
    lseg(s, (0, 0, -6.5), (0, 0, 3.0), 10, 8, "skull")
    lseg(s, (0, 0, -6.5), (0, 0, 3.0), 8, 10, "skull", inflate=0.2)
    lseg(s, (0, 0.4, -7.6), (0, 0.4, -6.0), 6, 6, "skull", ext=0.0, inflate=0.1)
    # The face, tapering to the muzzle; its top stepping down from the forehead.
    lseg(s, (0, -0.3, 2.0), (0, -0.3, 9.5), 9, 7, "skull", inflate=0.1)
    lseg(s, (0, -0.3, 2.4), (0, -0.3, 9.0), 7, 8, "skull", inflate=0.15)
    lseg(s, (0, -0.3, 9.0), (0, -0.3, 16.5), 7, 6, "skull")
    lseg(s, (0, -0.3, 9.0), (0, -0.3, 16.5), 5, 7, "skull", inflate=0.2)
    lseg(s, (0, -0.6, 16.0), (0, -0.6, 23.0), 6, 5, "skull", inflate=0.1)
    lseg(s, (0, -1.0, 22.5), (0, -1.0, 26.0), 5, 4, "skull", ext=0.0, inflate=0.3)
    # The nostrils: slots in the sides of the muzzle and two holes in its tip.
    for sg in (1.0, -1.0):
        lseg(s, (sg * 3.0, 0.2, 17.4), (sg * 2.9, -0.1, 21.6), 1, 2, "socket", side=UD, ext=0.0)
        s.plate(L(sg * 1.2, -0.6, 26.25), FD, UD, 1, 2, 1, "socket")
    # The sockets, turned a little forward, a bony rim round each, the bottle-glass eye deep inside, a heavy brow.
    for sg in (1.0, -1.0):
        c = L(sg * 4.75, 1.8, 4.2)
        n = unit(XD * sg * 0.88 + UD * 0.12 + FD * 0.42)
        s.ring(c, n, 2.3, 1, 2, "skull", n=8, phase=0.5)
        s.plate(c - n * 0.15, n, UD, 3, 3, 1, "socket")
        s.plate(c + n * 0.15, n, UD, 2, 2, 1, "eye")
        s.plate(c + n * 0.45 + UD * 0.28 + unit(np.cross(n, UD)) * sg * 0.27, n, UD, 1, 1, 1, "glint")
        lseg(s, (sg * 4.2, 4.6, 1.6), (sg * 4.4, 4.2, 6.8), 3, 1.5, "skull", side=XD, inflate=0.15)
    # The crack across its forehead and down its face, a little poison light seeping out of it.
    crack = [(-2.2, 1.6), (-0.8, 2.6), (0.3, 1.5), (1.4, 2.8)]
    for i, ((x0, f0), (x1, f1)) in enumerate(zip(crack[:-1], crack[1:])):
        lseg(s, (x0, 5.15, f0), (x1, 5.15, f1), 1, 1, "crack", side=UD, ext=0.3, inflate=0.12 * (i % 2))
    face_crack = [(0.9, 4.0), (-0.6, 5.8), (0.6, 7.6), (-0.4, 9.3)]
    for i, ((x0, f0), (x1, f1)) in enumerate(zip(face_crack[:-1], face_crack[1:])):
        lseg(s, (x0, 3.85, f0), (x1, 3.85, f1), 1, 1, "crack", side=UD, ext=0.3, inflate=0.12 * (i % 2))
    # Upper teeth: incisors at the muzzle's tip, molars along its sides (clear of the noseband).
    for k, x in enumerate((-1.85, -0.65, 0.65, 1.85)):
        p = L(x, -2.9, 24.6 + 0.3 * (k % 2))
        s.seg(p, p - UD * 2.2 + FD * 0.4, 1, 1, "tooth", side=XD)
    for sg in (1.0, -1.0):
        # (rows of grinding teeth each side, set close)
        for k, f in enumerate((4.5, 6.55, 8.6)):
            lseg(s, (sg * (2.8 + 0.15 * (k % 2)), -4.4 - 0.15 * (k % 2), f - 1.0),
                 (sg * (2.8 + 0.15 * (k % 2)), -4.4 - 0.15 * (k % 2), f + 1.0), 1, 2, "tooth", side=XD, ext=0.0)
        for k, f in enumerate((15.6, 17.75, 19.9)):
            x = 2.05 - 0.2 * k
            lseg(s, (sg * x, -3.7 - 0.15 * (k % 2), f - 1.0), (sg * x, -3.7 - 0.15 * (k % 2), f + 1.0), 1, 2, "tooth",
                 side=XD, ext=0.0)
    # The lower jaw, hanging open from its hinge: the flat ramus, the long bar of its body, the chin, its teeth.
    for sg in (1.0, -1.0):
        lseg(s, (sg * 4.2, -3.0, -2.2), (sg * 4.0, -8.6, 0.6), 2, 4.5, "skull", side=XD, frame=J)
        lseg(s, (sg * 3.9, -8.2, 0.2), (sg * 2.3, -6.9, 20.4), 2, 3, "skull", side=XD, frame=J, inflate=0.1)
        lseg(s, (sg * 3.45, -6.1, 3.4), (sg * 2.75, -5.65, 17.4), 1, 2, "tooth", side=XD, frame=J, ext=0.0)
        for f in (6.4, 10.2, 14.0):
            tt = (f - 3.4) / 14.0
            x = 3.45 - 0.7 * tt
            lseg(s, (sg * x, -4.9 + 0.45 * tt, f - 0.35), (sg * x, -4.9 + 0.45 * tt, f + 0.35), 1, 1, "tooth_dark",
                 side=XD, frame=J, ext=0.0)
    lseg(s, (-2.6, -6.7, 21.6), (2.6, -6.7, 21.6), 4, 3, "skull", side=JF, frame=J, ext=0.0, inflate=0.2)
    for k, x in enumerate((-1.3, 0.0, 1.3)):
        p = J(x, -5.4, 22.9 + 0.25 * (k % 2))
        s.seg(p, p + JU * 1.6 + JF * 0.9, 1, 1, "tooth", side=XD)




def stud(s, at, normal, up, mat="stud"):
    s.plate(at, normal, up, 1, 1, 1, mat)


def bell(s, top, mat="bell"):
    """A little brass bell hanging under `top`: its cord, its body, its flared mouth, its clapper."""
    top = np.asarray(top, dtype=float)
    s.seg(top + UP * 0.4, top - UP * 1.6, 1, 1, "cord")
    s.box(top - UP * 2.6, (2, 2, 2), mat)
    s.box(top - UP * 3.9, (3, 1, 3), mat)
    s.box(top - UP * 4.6, (1, 1, 1), "iron")


def bridle(s):
    """A studded leather bridle: noseband, cheek straps, browband and headpiece, bit rings, bells, rosettes, ears."""
    # The noseband, laid round the muzzle (just off its faces).
    lseg(s, (-4.4, 4.2, 12.6), (4.4, 4.2, 12.6), 2, 1, "strap", side=FD, ext=0.5)
    lseg(s, (-4.4, -4.8, 12.45), (4.4, -4.8, 12.45), 2, 1, "strap", side=FD, ext=0.5, inflate=0.1)
    for sg in (1.0, -1.0):
        lseg(s, (sg * 4.3, 4.4, 12.78), (sg * 4.3, -5.0, 12.78), 2, 1, "strap", side=FD, ext=0.0, inflate=0.05)
    for x in (-2.6, 0.0, 2.6):
        stud(s, L(x, 4.95, 12.6), UD, FD)
    # Cheek straps: from the noseband back along the face, under the eye, then up behind it to the poll.
    for sg in (1.0, -1.0):
        path = [(sg * 4.3, 1.4, 12.2), (sg * 5.25, 0.9, 8.6), (sg * 5.6, -2.5, 4.6), (sg * 5.7, -2.6, 0.2),
                (sg * 5.65, 1.2, -2.0), (sg * 5.6, 4.0, -4.4)]
        for i, (a, b) in enumerate(zip(path[:-1], path[1:])):
            d = unit(L(*b) - L(*a))
            side = unit(np.cross(d, XD))
            lseg(s, a, b, 2, 1, "strap", side=side, ext=0.6, inflate=0.07 * (i % 2))
        for a, b in ((path[1], path[2]), (path[3], path[4])):
            m = (np.asarray(a) + np.asarray(b)) / 2.0
            stud(s, L(m[0] + sg * 0.75, m[1], m[2]), XD * sg, UD)
        stud(s, L(sg * 6.35, -2.55, 2.4), XD * sg, UD)
        # A bit ring at each corner of the mouth, the reins' ends.
        s.ring(L(sg * 5.0, -4.6, 14.4), XD, 1.3, 1, 1, "iron", n=6, phase=0.5)
        # A bell hanging from the cheek strap under the eye.
        bell(s, L(sg * 5.6, -3.4, 3.0))
    # Browband (before the ears) and headpiece (behind them), over the top of the cranium.
    for f, mat_i in ((-0.6, 0.0), (-5.2, 0.1)):
        top = [(-4.4, 5.9), (4.4, 5.9)]
        lseg(s, (top[0][0], top[0][1], f), (top[1][0], top[1][1], f), 2, 1, "strap", side=FD, ext=0.5,
             inflate=mat_i)
        for sg in (1.0, -1.0):
            lseg(s, (sg * 4.4, 5.9, f + 0.17), (sg * 5.65, 3.4, f + 0.17), 2, 1, "strap", side=FD, ext=0.5,
                 inflate=0.05 + mat_i)
    for x in (-3.2, -1.6, 0.0, 1.6, 3.2):
        stud(s, L(x, 6.65, -0.6), UD, FD)
    # Black cloth ears, lined with old red, rising behind the browband.
    for sg in (1.0, -1.0):
        base = L(sg * 2.8, 4.6, -2.3)
        e1 = base + np.array([sg * 1.0, 4.0, 0.6])
        e2 = base + np.array([sg * 1.9, 7.2, 1.4])
        tip = base + np.array([sg * 2.3, 8.9, 1.9])
        s.seg(base, e1, 3, 1, "ear", side=XD, ext=0.4)
        s.seg(e1, e2, 2, 1, "ear", side=XD, ext=0.4, inflate=0.1)
        s.seg(e2, tip, 1, 1, "ear", side=XD, ext=0.3)
        s.seg(base + np.array([sg * 0.4, 1.4, -0.65]), e1 + np.array([sg * 0.3, 1.0, -0.65]), 1, 1, "ear_in",
              side=XD)
        # A ribbon rosette where the headpiece meets the cheek strap, its tails hanging down.
        rc = L(sg * 6.3, 4.0, -4.4)
        s.ring(rc, XD, 1.5, 1, 1, "ribbon_r", n=6)
        s.ring(rc - XD * sg * 0.3, XD, 2.6, 1, 1, "ribbon_g", n=8, phase=0.5)
        s.plate(rc + XD * sg * 0.45, XD * sg, UD, 2, 2, 1, "bell")
        for k, (mat, dz) in enumerate((("ribbon_r", -0.9), ("ribbon_g", 0.9))):
            top = rc + XD * sg * 0.2 + np.array([0.0, -1.6, dz])
            streamer(s, [top, top + np.array([sg * 0.6, -3.0, dz * 0.4]), top + np.array([sg * 1.0, -6.0 - k, dz])],
                     1, mat, n=3)
    # A knot of ribbons at the back of the skull, streaming down its back behind the sheet, a bell on each end.
    knot = L(0.0, 1.8, -8.0)
    s.box(knot, (4, 4, 2), "ribbon_r")
    s.box(knot + np.array([0.0, 0.0, 0.9]), (2, 2, 1), "bell")
    for k, x in enumerate((-2.4, -1.2, 0.0, 1.2, 2.4)):
        mat = "ribbon_r" if k % 2 else "ribbon_g"
        top = knot + np.array([x * 0.6, -0.4 + 0.3 * (k % 2), 0.3])
        end = np.array([x * 2.9, 46.0 - 3.0 * (k % 2) - (2.0 if k == 2 else 0.0), 13.8 + 0.3 * k])
        ctrl = [top, np.array([x * 1.6, 74.0, 6.8]), np.array([x * 2.2, 63.0, 11.8 + 0.2 * k]),
                np.array([x * 2.6, 53.0, 13.4 + 0.2 * k]), end]
        streamer(s, ctrl, 2, mat, n=7)
        bell(s, end + np.array([0.0, -0.3, 0.0]))


POLE_LO = np.array([0.0, 60.2, 0.8])       # it rises out of the cloth gathered at the hidden head
POLE_HI = L(0.0, -2.6, -1.4)               # up into the cranium


def pole_at(y):
    t = (y - POLE_LO[1]) / (POLE_HI[1] - POLE_LO[1])
    return POLE_LO + (POLE_HI - POLE_LO) * t


def pole(s):
    """The pole, a twine wrap with tassels hanging from it, a rusty iron collar under the skull."""
    s.seg(POLE_LO, POLE_HI, 3, 3, "pole", side=XD)
    d = unit(POLE_HI - POLE_LO)
    s.ring(pole_at(73.0), d, 2.1, 1, 2, "iron", n=6, phase=0.5)
    s.ring(pole_at(70.2), d, 2.0, 1, 2, "rope", n=6)



# ---------------------------------------------------------------- the bony arms, the lantern, the toes

def bones(s, a, b, apart=0.55, mat="hand"):
    """A forearm's two bones side by side from a to b."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    d = unit(b - a)
    side = unit(np.cross(d, UP)) if abs(d[1]) < 0.95 else XD
    for k, sg in enumerate((1.0, -1.0)):
        s.seg(a + side * sg * apart, b + side * sg * apart * 0.7, 1, 1, mat, side=side, ext=0.3,
              inflate=0.07 * k)


def chain(s, pts, mat="hand", w=1, d=1):
    for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        s.seg(a, b, w, d, mat, ext=0.35, inflate=0.1 * (i % 2))


def grip_arm(s, pieces):
    """A long bony arm out of a tear in the sheet's shoulder, its hand closed round the pole and the reins."""
    k = 11
    mid, along, nrm, _w = pieces[k][1]
    start = mid + nrm * (0.5 * (1 + k % 2) + 0.15)
    s.plate(start - nrm * 0.1, nrm, along, 4, 3, 1, "void")
    dpole = unit(POLE_HI - POLE_LO)
    e1 = XD
    e2 = unit(np.cross(dpole, XD))                    # forward round the pole
    c = pole_at(67.0)
    wrist = c - e1 * 2.6 - dpole * 2.5 + e2 * 0.2
    elbow = np.array([-12.2, 59.0, -6.0])
    arm = unit(elbow - start)
    s.ring(start + arm * 0.6, arm, 1.9, 1, 1, "sheet_rag", n=6)       # the torn cloth round it
    s.seg(start, elbow, 2, 2, "hand", ext=0.4)
    s.box(elbow, (3, 2, 2), "hand")
    bones(s, elbow, wrist)
    s.box(wrist, (2, 2, 2), "hand", inflate=0.1)
    # The hand: its palm against the pole, three long fingers and the thumb closed round it.
    s.seg(c - e1 * 2.15 - dpole * 1.7, c - e1 * 2.15 + dpole * 1.5, 2, 1, "hand", side=e2)
    for i, o in enumerate((-1.0, 0.3, 1.6)):
        ring = [c + dpole * o + 2.4 * (math.cos(math.radians(a)) * e1 + math.sin(math.radians(a)) * e2)
                for a in (180.0, 128.0, 78.0, 32.0 - 6.0 * i)]
        chain(s, ring)
    chain(s, [c - dpole * 2.0 + 2.4 * (math.cos(math.radians(a)) * e1 + math.sin(math.radians(a)) * e2)
              for a in (175.0, 228.0, 275.0)])
    return c, e1, e2, dpole


def reins(s, grip):
    """The reins from the bit rings down in a loop to the fist on the pole."""
    c, e1, e2, dpole = grip
    for sg in (1.0, -1.0):
        ring_low = L(sg * 5.0, -5.6, 14.4)
        fist = c + dpole * (0.3 + 0.25 * sg) + e2 * 2.6 + e1 * sg * 0.9
        droop = np.array([sg * 6.2, 61.8, -11.5])
        pts = catmull([ring_low, droop, fist], 7)
        for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
            s.seg(a, b, 1, 1, "rein", ext=0.35, inflate=0.06 * (i % 2))


def lantern_arm(s):
    """A bony arm out of the slit in the sheet's front, swinging a rusty lantern with poison light inside."""
    start = np.array([0.3, 43.4, -6.6])
    wrist = np.array([3.4, 39.6, -14.0])
    bones(s, start, wrist)
    s.box(wrist, (2, 2, 2), "hand", inflate=0.1)
    knuckle = wrist + np.array([0.5, -1.7, -1.3])
    s.seg(wrist, knuckle, 2, 1, "hand", side=XD, ext=0.3)
    top = knuckle + np.array([0.0, -1.7, 0.2])                       # the bail's top, in the curled fingers
    for i, dx in enumerate((-0.75, 0.45, 1.65)):
        f1 = knuckle + np.array([dx, -0.3, -1.3])
        f2 = f1 + np.array([0.0, -1.8, 0.4])
        f3 = f2 + np.array([0.0, -0.4, 1.3 + 0.1 * i])
        chain(s, [knuckle + np.array([dx * 0.6, 0.0, 0.0]), f1, f2, f3])
    lc = top + np.array([0.0, -8.0, 0.0])
    for sg in (1.0, -1.0):
        s.seg(top + np.array([0.0, 0.4, 0.0]), lc + np.array([sg * 2.4, 4.6, 0.15 * sg]), 1, 1, "iron", ext=0.3)
    s.box(lc + np.array([0.0, 3.9, 0.0]), (6, 1, 6), "lantern")
    s.box(lc + np.array([0.0, 4.9, 0.0]), (4, 1, 4), "lantern")
    s.box(lc + np.array([0.0, 5.8, 0.0]), (2, 1, 2), "lantern", inflate=0.1)
    s.box(lc + np.array([0.0, -4.0, 0.0]), (6, 1, 6), "lantern")
    s.box(lc + np.array([0.0, -4.9, 0.0]), (4, 1, 4), "lantern", inflate=0.1)
    for sx in (1.0, -1.0):
        for sz in (1.0, -1.0):
            s.box(lc + np.array([sx * 2.0, 0.0, sz * 2.0]), (1, 8, 1), "lantern")
    for nv, off, h in (((0, 0, -1), 1.8, 7), ((0, 0, 1), 1.8, 7), ((1, 0, 0), 1.9, 6), ((-1, 0, 0), 1.9, 6)):
        nv = np.array(nv, dtype=float)
        s.plate(lc + nv * off, nv, UP, 4, h, 1, "glass")
    s.blob(lc + np.array([0.0, -0.4, 0.0]), (1.2, 2.2, 1.2), "flame", slices=2)
    s.box(lc + np.array([0.0, -3.0, 0.0]), (2, 1, 2), "iron", inflate=0.15)


def toes(s):
    """Two bony feet peeking out under the front of the hem."""
    for sg in (1.0, -1.0):
        heel = np.array([sg * 3.0, 4.6, -6.2])
        ball = np.array([sg * 3.3, 1.4, -11.3])
        s.seg(heel, ball, 2, 1, "hand", side=XD, ext=0.3)
        for i, o in enumerate((-1.1, 0.0, 1.1)):
            a = ball + np.array([o, -0.5, 0.2])
            b = np.array([sg * 3.3 + o * 1.35, 0.75, -14.2 - 0.5 * (i == 1)])
            s.seg(a, b, 1, 1, "hand", ext=0.3, inflate=0.05 * (i % 2))
            s.seg(b, b + np.array([o * 0.2, -0.55, -1.0]), 1, 1, "claw", ext=0.2, inflate=0.12)


def build(s):
    pieces = sheet(s)
    sheet_details(s, pieces)
    skull(s)
    bridle(s)
    pole(s)
    reins(s, grip_arm(s, pieces))
    lantern_arm(s)
    toes(s)


def materials():
    return {
        "sheet": T.cloth(SHEET, seed=1601, folds=1.4, holes=0.02),
        "sheet_dark": T.cloth(SHEET_DARK, seed=1631, folds=0.6),
        "sheet_rag": T.cloth(SHEET, seed=1603, ragged=1.0, holes=0.08),
        "hem": T.cloth(MUD, seed=1633, folds=1.0, holes=0.05),
        "mould": T.spotted(T.MOLD, T.MOLD_PALE, seed=1663, cell=2.5, radius=0.38, density=0.7),
        "mould_pale": T.spotted(T.MOLD_PALE, T.MOLD, seed=1665, cell=2.5, radius=0.3, density=0.5),
        "patch_b": T.cloth(T.BURLAP, seed=1667, folds=0.3),
        "patch_r": T.cloth(T.BLOOD, seed=1669, folds=0.3),
        "stem": T.stem(seed=1673),
        "cap": T.cap(seed=1675, density=0.5, cell=2.5),
        "hem_rag": T.cloth(MUD, seed=1635, ragged=1.0, holes=0.1),
        "void": T.solid(VOID, seed=1637, idx=1.2),
        "slit_eye": T.eye(T.EYE_TOXIC, seed=1677),
        "rope": T.shag(T.BURLAP_DARK, seed=1641, ragged=0.0),
        "pole": T.rotwood(seed=1605),
        "iron": T.metal(IRON_OLD, seed=1647, rust=0.7),
        "hand": T.bone(T.BONE_DARK, seed=1607),
        "lantern": T.metal(T.RUST, seed=1609, rust=0.8),
        "flame": T.glowing(T.TOXIC, seed=1611),
        "glass": F.glass(F.GLASS_GREEN, alpha=(120, 200), seed=1657, glow_pal=T.TOXIC, glow_alpha=70.0,
                         crack_glow=0.5),
        "rein": T.cloth(LEATHER, seed=1659, folds=0.2),
        "claw": T.solid(T.BONE_DARK, seed=1661, idx=0.5),
        "skull": T.bone(T.BONE, seed=1613, cracks=0.3),
        "socket": T.solid(VOID, seed=1615, idx=1.0),
        "eye": T.glowing(T.EYE_TOXIC, seed=1617),
        "glint": T.single("#eaffc4", seed=1643, glow=True),
        "crack": T.glowing(CRACK, seed=1645, base_pal=VOID),
        "tooth": T.teeth(seed=1619),
        "tooth_dark": T.solid(T.BONE_DARK, seed=1655, idx=1.0),
        "ear": T.cloth(T.SOOT, seed=1621, folds=0.4),
        "ear_in": T.cloth(T.BLOOD, seed=1649, folds=0.2),
        "stud": T.metal(F.BRASS, seed=1651, rust=0.2),
        "cord": T.shag(T.BURLAP_DARK, seed=1653, ragged=0.0),
        "strap": T.cloth(LEATHER, seed=1623, folds=0.2),
        "bell": T.metal(F.BRASS, seed=1625, rust=0.4),
        "ribbon_r": T.cloth(T.BLOOD, seed=1627, folds=0.4),
        "ribbon_g": T.cloth(T.TOXIC_DIM, seed=1629, folds=0.4),
    }
