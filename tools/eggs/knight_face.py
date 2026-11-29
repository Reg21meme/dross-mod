"""
A close-up of a knight's real head as the game draws it, from its GeckoLib model and textures (for the spawn egg
sheet, so the eggs can be compared with the face they stand for; November 29, 2026).

Reads src/main/resources/assets/dross/geo/entity/knightmob/<model>.geo.json and textures/entity/knightmob/<model>.png
(plus its _glow, drawn full-bright, and its _ice and _iceglow, the see-through ice, when it has them), draws the head
bone, the neck and shoulder plates of the body, the Sporebound's cap and the cape behind, from the front turned a
little to one side, with a small z-buffered rasteriser (the same maths as tools/golems/kit/geo.py: GeckoLib negates a
model's x, and turns a cube by Rz Ry(-y) Rx(-x) about its pivot).

  face(model, size)      an RGBA image of the head, size x size pixels
"""
import json
import math
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
ASSETS = os.path.join(ROOT, "src", "main", "resources", "assets", "dross")
SHOWN = ("head", "body", "cape", "cap")          # what the close-up draws (the bones' names)


def _rot(rx, ry, rz):
    """GeckoLib's cube rotation for Bedrock angles in degrees: Rz(z) Ry(-y) Rx(-x)."""
    a, b, c = math.radians(-rx), math.radians(-ry), math.radians(rz)
    rxm = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    rym = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    rzm = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return rzm @ rym @ rxm


def _faces(cube):
    """The cube's six faces as (name, P0, A, B, uv, uv_size): P(s, t) = P0 + s A + t B in Bedrock units, s along the
    texture's u, t along its v (unmirrored as seen from outside)."""
    i = cube.get("inflate", 0.0) or 0.0
    ox, oy, oz = (cube["origin"][k] - i for k in range(3))
    sx, sy, sz = (cube["size"][k] + 2 * i for k in range(3))
    x0, x1, y0, y1, z0, z1 = ox, ox + sx, oy, oy + sy, oz, oz + sz
    P = np.array
    table = {
        "north": (P([x0, y1, z0]), P([sx, 0, 0]), P([0, -sy, 0])),
        "south": (P([x1, y1, z1]), P([-sx, 0, 0]), P([0, -sy, 0])),
        "west": (P([x0, y1, z1]), P([0, 0, -sz]), P([0, -sy, 0])),
        "east": (P([x1, y1, z0]), P([0, 0, sz]), P([0, -sy, 0])),
        "up": (P([x0, y1, z1]), P([sx, 0, 0]), P([0, 0, -sz])),
        "down": (P([x0, y0, z0]), P([sx, 0, 0]), P([0, 0, sz])),
    }
    out = []
    for name, (p0, a, b) in table.items():
        f = cube["uv"].get(name) if isinstance(cube.get("uv"), dict) else None
        if f:
            out.append((name, p0, a, b, f["uv"], f.get("uv_size", [0, 0])))
    return out


def _tex(name):
    path = os.path.join(ASSETS, "textures", "entity", "knightmob", name + ".png")
    return np.array(Image.open(path).convert("RGBA")) if os.path.exists(path) else None


def face(model, size=120, yaw=24.0, pad=1.12, bones=SHOWN, top_extra=0.10, bottom_extra=0.12, masks=False, min_top=None):
    geo = json.load(open(os.path.join(ASSETS, "geo", "entity", "knightmob", model + ".geo.json")))
    g = geo["minecraft:geometry"][0]
    base, glow, ice, iceglow = _tex(model), _tex(model + "_glow"), _tex(model + "_ice"), _tex(model + "_iceglow")
    quads = []                                        # (corners in gecko blocks: P0, A, B, tex rect, normal)
    for bone in g["bones"]:
        if bone["name"] not in bones:
            continue
        for cube in bone.get("cubes", []):
            if min_top is not None and cube["origin"][1] + cube["size"][1] < min_top:
                continue
            rot = cube.get("rotation")
            piv = cube.get("pivot")
            m = _rot(*rot) if rot else np.eye(3)
            for _name, p0, a, b, uv, uvs in _faces(cube):
                def conv(v):                         # a Bedrock point as a GeckoLib one
                    return np.array([-v[0], v[1], v[2]]) / 16.0
                def vec(v):                          # a Bedrock offset as a GeckoLib one
                    return np.array([-v[0], v[1], v[2]]) / 16.0
                q0, qa, qb = conv(p0), vec(a), vec(b)
                if rot:
                    c = conv(piv) if piv else conv([cube["origin"][k] + cube["size"][k] / 2 for k in range(3)])
                    q0, qa, qb = c + m @ (q0 - c), m @ qa, m @ qb
                quads.append((q0, qa, qb, uv, uvs))
    # turn about the vertical axis through the head's middle, a little to one side
    head = [c for b in g["bones"] if b["name"] == "head" for c in b["cubes"]
            if min_top is None or c["origin"][1] + c["size"][1] >= min_top]
    capc = [c for b in g["bones"] if b["name"] == "cap" for c in b.get("cubes", [])]
    ys = [c["origin"][1] for c in head + capc] + [c["origin"][1] + c["size"][1] for c in head + capc]
    top, bottom = max(ys) / 16.0, min(ys) / 16.0
    xs = [c["origin"][0] for c in head] + [c["origin"][0] + c["size"][0] for c in head]
    cx = -(max(xs) + min(xs)) / 32.0
    cz = np.mean([c["origin"][2] + c["size"][2] / 2 for c in head]) / 16.0
    th = math.radians(yaw)
    ry = np.array([[math.cos(th), 0, math.sin(th)], [0, 1, 0], [-math.sin(th), 0, math.cos(th)]])
    centre = np.array([cx, 0, cz])
    quads = [(centre + ry @ (q0 - centre), ry @ qa, ry @ qb, uv, uvs) for q0, qa, qb, uv, uvs in quads]
    # the window: the head and its shoulders, square
    top += top_extra
    bottom -= bottom_extra
    h = (top - bottom) * pad
    mid = (top + bottom) / 2
    scale = size / h
    ss = 3                                             # supersampling for clean edges
    W = size * ss
    color = np.zeros((W, W, 4), np.uint8)
    depth = np.full((W, W), 1e9)
    gmask = np.zeros((W, W), np.uint8)
    for q0, qa, qb, uv, uvs in quads:
        px = lambda p: ((-p[0] + 0) - (-cx)) * scale * ss + W / 2          # screen x: the model's right is +x
        py = lambda p: (mid - p[1]) * scale * ss + W / 2
        pts = [q0, q0 + qa, q0 + qb, q0 + qa + qb]
        sx = [px(p) for p in pts]
        sy = [py(p) for p in pts]
        x_lo, x_hi = max(0, int(min(sx))), min(W - 1, int(max(sx)) + 1)
        y_lo, y_hi = max(0, int(min(sy))), min(W - 1, int(max(sy)) + 1)
        if x_lo > x_hi or y_lo > y_hi:
            continue
        ax, ay = px(q0 + qa) - px(q0), py(q0 + qa) - py(q0)
        bx, by = px(q0 + qb) - px(q0), py(q0 + qb) - py(q0)
        det = ax * by - ay * bx
        if abs(det) < 1e-6:
            continue
        n = np.cross(qa, qb)
        n = n / (np.linalg.norm(n) + 1e-9)
        light = np.array([0.35, 0.55, -0.75])
        bright = 0.58 + 0.42 * abs(float(n @ light) / np.linalg.norm(light))
        gx, gy = np.meshgrid(np.arange(x_lo, x_hi + 1) + 0.5, np.arange(y_lo, y_hi + 1) + 0.5)
        dx, dy = gx - px(q0), gy - py(q0)
        s = (dx * by - dy * bx) / det
        t = (ax * dy - ay * dx) / det
        ok = (s >= 0) & (s < 1) & (t >= 0) & (t < 1)
        if not ok.any():
            continue
        z = q0[2] + s * qa[2] + t * qb[2]
        u = uv[0] + s * uvs[0]
        v = uv[1] + t * uvs[1]
        for arr_name, arr in (("base", base),):
            pass
        ui = np.clip(np.floor(u).astype(int), 0, base.shape[1] - 1)
        vi = np.clip(np.floor(v).astype(int), 0, base.shape[0] - 1)
        c = base[vi, ui].astype(float)
        a = c[..., 3] > 40
        out = c[..., :3] * bright
        if ice is not None:
            ic = ice[vi, ui].astype(float)
            ia = ic[..., 3] / 255.0 * 0.75
            out = np.where((ia > 0.05)[..., None], out * (1 - ia[..., None]) + ic[..., :3] * ia[..., None] * (0.7 + 0.3 * bright),
                           out)
            a = a | (ic[..., 3] > 60)
            if not base[vi, ui][..., 3].any():
                out = np.where(base[vi, ui][..., 3][..., None] > 40, out, ic[..., :3] * (0.7 + 0.3 * bright) * 0.8 + 40)
        glowhit = np.zeros(out.shape[:2], bool)
        for gl in (glow, iceglow):
            if gl is not None:
                gc = gl[vi, ui].astype(float)
                ga = gc[..., 3] > 40
                out = np.where(ga[..., None], gc[..., :3], out)
                a = a | ga
                glowhit = glowhit | ga
        hit = ok & a & (z < depth[y_lo:y_hi + 1, x_lo:x_hi + 1])
        sub = color[y_lo:y_hi + 1, x_lo:x_hi + 1]
        sub[hit, :3] = np.clip(out[hit], 0, 255).astype(np.uint8)
        sub[hit, 3] = 255
        depth[y_lo:y_hi + 1, x_lo:x_hi + 1][hit] = z[hit]
        gmask[y_lo:y_hi + 1, x_lo:x_hi + 1][hit] = glowhit[hit] * 255
    img = Image.fromarray(color, "RGBA").resize((size, size), Image.LANCZOS)
    if masks:
        return img, Image.fromarray(gmask, "L").resize((size, size), Image.BOX)
    return img


if __name__ == "__main__":
    import sys
    for m in sys.argv[1:] or ["cinder"]:
        face(m).save(os.path.join(os.environ.get("TEMP", "."), f"face_{m}.png"))
