"""
The Lord of the Flock's animation audit (tools/trickster/mobs.py runs it on every build; it writes nothing). It reports:

  clip     a part going into another it mustn't, deeper than they already overlap at rest: a sleeve, its cuff or its
           fingers into the coat or the head, the sleeves into each other, the lantern into the coat or the other
           sleeve, the hat down into the head or the collar, the gourd into the body (except while the sleeve reaches
           into the coat's dark on purpose: an animation's meta "gourd_inside" = (from, to) seconds), a crow into the
           coat, the head, the hat, a sleeve, the lantern, the cloth or another crow
  floor    anything under the ground (y 0) (but `sink`, `rise` and the moves that go under it on purpose: FLOOR_FREE)
  post     anything going into his scarecrow post (trickmobs/post.py) in the animations he hangs on it (meta "post")
  snap     a frame where a part's tip changes speed far more than in the frames round it (a kink in its path), outside
           the moments a blow lands (an animation's meta "hits": [seconds])
  seam     a loop whose last frame doesn't meet its first
  (an animation's meta "allow" = [(group, group, from, to)] lets one pair touch on purpose for a while)
  spin     an angle written a turn away from where the animation it blends from left it (GeckoLib blends angles
           straight: the part would spin round in the game's short blend)

audit(m, rig, anims) -> [lines]. The tolerances are below.
"""
import math

import numpy as np

CLIP_TOL = 0.8          # units deeper than at rest one part may go into another
FLOOR_TOL = 0.5         # units under the ground
SNAP_RATIO = 3.5
SNAP_MIN = 90.0         # units a second
SNAP_HIT_WINDOW = 0.07
SEAM_ROT = 1.0
SEAM_POS = 0.3
SPIN = 150.0
GRID = 1.5              # units between the points sampled on each box
FROM = ("idle", "glide", "rest")     # what the once-animations blend from and back to
FLOOR_FREE = ("sink", "rise", "stalk", "stalk_out", "burst_out")   # (they go under the ground on purpose)


def group_of(name):
    if name in ("body", "skirt", "sash_knot") or name.startswith("bomb_"):
        return "coat"
    if name in ("coat_l", "coat_r"):
        return "front"        # (the coat's front panels over the chest, torn open in the torrent: rig._coat_front)
    if name == "head" or name.startswith(("brow_", "eye_", "glow_", "mouth_", "jaw")):
        return "head"         # (the face rig's bones: rig.FACE_BONES)
    if name == "hat":
        return "hat"
    if name.startswith("crow_"):
        return "crow" + name.split("_")[1]
    if name.startswith("scythe_rag"):
        return "scythe_rag"
    if name == "scythe":
        return "scythe"
    for pre, g in (("arm_l", "sleeve_l"), ("fore_l", "sleeve_l"), ("arm_r", "sleeve_r"), ("fore_r", "sleeve_r"),
                   ("hand_l", "hand_l"), ("hand_r", "hand_r"), ("mist_l", "mist_l"), ("mist_r", "mist_r"),
                   ("lantern", "lantern"), ("tail_", "cloth"), ("mantle_rag", "cloth"), ("sash_rag", "cloth"),
                   ("fringe", "cloth"), ("gourd", "gourd")):
        if name.startswith(pre):
            return g
    return None


def pairs(crows):
    out = []
    for s in ("l", "r"):
        o = "r" if s == "l" else "l"
        for part in (f"sleeve_{s}", f"hand_{s}", f"mist_{s}"):
            out += [(part, "coat"), (part, "head"), (part, f"sleeve_{o}"), (part, f"hand_{o}")]
        out += [(f"mist_{s}", f"mist_{o}"), (f"mist_{s}", "cloth")]
    out += [("lantern", "coat"), ("lantern", "sleeve_r"), ("lantern", "hand_r"), ("lantern", "mist_r"),
            ("lantern", "cloth"), ("lantern", "head"), ("hat", "head"), ("hat", "coat"), ("head", "hat"),
            ("gourd", "coat"), ("gourd", "head"), ("gourd", "sleeve_r"), ("gourd", "cloth")]
    # the coat's front panels: whatever mustn't go into the coat mustn't go into them either; and they never into the
    # coat, the head, the hat or the cloth as they swing open
    out += [(a, "front") for a, b in list(out) if b == "coat"]
    out += [("front", x) for x in ("coat", "hat", "cloth", "lantern")]
    # the scythe: never through him (but the fingers of mist that hold it), the lantern, the cloth or a crow
    out += [("scythe", x) for x in ("coat", "front", "head", "hat", "sleeve_l", "hand_l", "mist_l", "lantern",
                                     "sleeve_r", "hand_r", "cloth", "gourd")]
    groups = [f"crow{c.i}" for c in crows]
    for g in groups:
        out += [(g, x) for x in ("coat", "front", "head", "hat", "sleeve_l", "sleeve_r", "hand_l", "hand_r", "mist_l",
                                 "mist_r", "lantern", "cloth", "scythe")]
        out += [(g, h) for h in groups if h != g]
    return out


# ---------------------------------------------------------------- the boxes' points, once


class Boxes:
    """Every box of the model: its bone, its group, its grid of points (bone frame), its own frame."""

    def __init__(self, m):
        self.items = []
        for b in m.bones:
            g = group_of(b.name)
            if g is None or not b.cubes:
                continue
            for c in b.cubes:
                C = c.cube_matrix()
                ox, oy, oz = c.origin
                w, h, d = c.size
                i = c.inflate / 16.0
                lo = np.array([-(ox + w) / 16.0 - i, oy / 16.0 - i, oz / 16.0 - i])
                hi = np.array([-ox / 16.0 + i, (oy + h) / 16.0 + i, (oz + d) / 16.0 + i])
                axes = [np.linspace(lo[k], hi[k], max(2, int(math.ceil((hi[k] - lo[k]) * 16.0 / GRID)) + 1))
                        for k in range(3)]
                X, Y, Z = np.meshgrid(*axes, indexing="ij")
                local = np.c_[X.ravel(), Y.ravel(), Z.ravel(), np.ones(X.size)]
                pts = (C @ local.T).T          # in the bone's bind frame
                ctr = (lo + hi) / 2.0
                rad = float(np.linalg.norm(hi - lo) / 2.0)
                self.items.append(dict(bone=b.name, group=g, C=C, lo=lo, hi=hi, pts=pts,
                                       ctr=np.append(ctr, 1.0), rad=rad, label=f"{b.name}/{c.mat}"))
        self.by_group = {}
        for it in self.items:
            self.by_group.setdefault(it["group"], []).append(it)


def _posed(boxes, mats, hidden):
    """{group: (points (n, 3), each point's box index)} and each box's posed frame, for one pose."""
    pts = {}
    frames = []
    for k, it in enumerate(boxes.items):
        M = mats[it["bone"]]
        if it["bone"] in hidden or abs(float(np.linalg.det(M[:3, :3]))) < 1e-6:
            frames.append(None)
            continue
        F = M @ it["C"]
        frames.append((np.linalg.inv(F), F @ np.r_[(it["lo"] + it["hi"]) / 2.0, 1.0], it))
        p = (M @ it["pts"].T).T[:, :3]
        pts.setdefault(it["group"], []).append(p)
    return {g: np.concatenate(v) for g, v in pts.items()}, frames


def _depth(points, frame):
    inv, centre, it = frame
    near = np.linalg.norm(points - centre[:3], axis=1) <= it["rad"] + 0.05
    if not near.any():
        return 0.0
    q = (inv @ np.c_[points[near], np.ones(int(near.sum()))].T).T[:, :3]
    d = np.minimum(q - it["lo"], it["hi"] - q).min(axis=1) * 16.0
    return float(max(d.max(), 0.0))


def _hidden_bones(m, pose):
    """Bones scaled to nothing in a pose, with their children."""
    out = set()
    for b in m.bones:
        v = pose.get(b.name) if pose else None
        if v is not None and min(abs(x) for x in v[2]) < 1e-4:
            out.add(b.name)
        elif b.parent is not None and b.parent.name in out:
            out.add(b.name)
    return out


def _by_group(frs):
    """The posed boxes by group, with their middles and reaches as arrays (for quick culling)."""
    out = {}
    for f in frs:
        if f is None:
            continue
        out.setdefault(f[2]["group"], []).append(f)
    return {g: (fs, np.array([f[1][:3] for f in fs]), np.array([f[2]["rad"] for f in fs])) for g, fs in out.items()}


def _pair_depth(points, lo, hi, group):
    """The deepest any of `points` (their bounding box lo..hi) goes into any box of a group, and that box's label."""
    fs, ctr, rad = group
    near = np.all((ctr + rad[:, None] >= lo - 0.05) & (ctr - rad[:, None] <= hi + 0.05), axis=1)
    d, lab = 0.0, ""
    for k in np.nonzero(near)[0]:
        di = _depth(points, fs[k])
        if di > d:
            d, lab = di, fs[k][2]["label"]
    return d, lab


def check_clip(m, rig, anims, step=0.05):
    boxes = Boxes(m)
    prs = pairs(rig.crows)
    found = {}
    rest_mats = m.pose_matrices(None)
    rpts, rfr = _posed(boxes, rest_mats, _hidden_bones(m, None))
    rg = _by_group(rfr)
    base = {}
    for a, b in prs:
        if a not in rpts or b not in rg:
            continue
        P = rpts[a]
        base[(a, b)] = _pair_depth(P, P.min(axis=0), P.max(axis=0), rg[b])[0]
    floors = {}
    for name, an in anims.items():
        gin = an.meta.get("gourd_inside")
        allow = an.meta.get("allow", [])
        ts = np.arange(0.0, an.length + 1e-6, step)
        for t in ts:
            pose = an.sample(float(t))
            mats = m.pose_matrices(pose)
            hid = _hidden_bones(m, pose)
            pts, frs = _posed(boxes, mats, hid)
            grp = _by_group(frs)
            bounds = {g: (P.min(axis=0), P.max(axis=0)) for g, P in pts.items()}
            for a, b in prs:
                if a not in pts or b not in grp:
                    continue
                if a == "gourd" and gin and gin[0] <= t <= gin[1] and b in ("coat", "front", "sleeve_r", "hand_r"):
                    continue
                if any((a, b) == (w[0], w[1]) and w[2] <= t <= w[3] for w in allow):
                    continue
                d, lab = _pair_depth(pts[a], bounds[a][0], bounds[a][1], grp[b])
                if d > base.get((a, b), 0.0) + CLIP_TOL:
                    key = (name, f"{a}/{b}")
                    if key not in found or d > found[key][0]:
                        found[key] = (d, float(t), lab)
            if name not in FLOOR_FREE:
                low = min(float(P[:, 1].min()) for P in pts.values()) * 16.0
                if low < -FLOOR_TOL and (name not in floors or low < floors[name][0]):
                    floors[name] = (low, float(t))
    out = [f"CLIP {what} in {name} at {t:.2f} s: {d:.1f} units deep ({where})"
           for (name, what), (d, t, where) in sorted(found.items(), key=lambda kv: -kv[1][0])]
    out += [f"FLOOR {name} at {t:.2f} s: {-low:.1f} units under the ground" for name, (low, t) in floors.items()]
    return out


# ---------------------------------------------------------------- smoothness


def _tips(m):
    mats = m.pose_matrices(None)
    out = {}
    for b in m.bones:
        if not b.cubes:
            continue
        piv = np.array([-b.pivot[0], b.pivot[1], b.pivot[2]]) / 16.0
        best, far = None, -1.0
        for c in b.cubes:
            F = mats[b.name] @ c.cube_matrix()
            ox, oy, oz = c.origin
            w, h, d = c.size
            for x in (-(ox + w) / 16.0, -ox / 16.0):
                for y in (oy / 16.0, (oy + h) / 16.0):
                    for z in (oz / 16.0, (oz + d) / 16.0):
                        q = (F @ np.array([x, y, z, 1.0]))[:3]
                        dd = float(np.sum((q - piv) ** 2))
                        if dd > far:
                            far, best = dd, (c, np.array([x, y, z, 1.0]))
        out[b.name] = best
    return out


def check_smooth(m, an, name, dt=0.025, tips=None):
    tips = tips or _tips(m)
    loop = an.loop is True
    ts = np.arange(-2 * dt if loop else 0.0, an.length + (2 * dt if loop else 0.0) + 1e-9, dt)
    tr = {b: [] for b in tips}
    for t in ts:
        tt = t % an.length if loop else min(max(t, 0.0), an.length)
        mats = m.pose_matrices(an.sample(float(tt)))
        for b, (c, corner) in tips.items():
            M = mats[b]
            if abs(float(np.linalg.det(M[:3, :3]))) < 1e-6:
                tr[b].append(np.full(3, np.nan))
                continue
            tr[b].append(((M @ c.cube_matrix()) @ corner)[:3] * 16.0)
    hits = list(an.meta.get("hits", []))
    worst = {}
    for b, P in tr.items():
        P = np.array(P)
        if np.isnan(P).any():
            continue
        V = np.diff(P, axis=0) / dt
        dV = np.linalg.norm(np.diff(V, axis=0), axis=1)
        for i in range(2, len(dV) - 2):
            t = float(ts[i + 1])
            if any(abs(t - h) < SNAP_HIT_WINDOW for h in hits):
                continue
            around = float(np.median(np.r_[dV[i - 2:i], dV[i + 1:i + 3]]))
            if dV[i] > SNAP_MIN and dV[i] > SNAP_RATIO * max(around, 1.0):
                if b not in worst or dV[i] > worst[b][0]:
                    worst[b] = (float(dV[i]), t % an.length if loop else t, around)
    out = [f"SNAP {name}: {b} at {t:.3f} s, its speed changes {d:.0f} u/s in a frame ({ar:.0f} round it)"
           for b, (d, t, ar) in sorted(worst.items(), key=lambda kv: -kv[1][0])]
    if loop:
        p0, p1 = an.sample(0.0), an.sample(an.length - 1e-6)
        for bone in p0:
            for ci, cname, tol in ((0, "rotation", SEAM_ROT), (1, "position", SEAM_POS), (2, "scale", 0.02)):
                d = max(abs(x - y) for x, y in zip(p0[bone][ci], p1.get(bone, p0[bone])[ci]))
                if d > tol:
                    out.append(f"SEAM {name}: {bone} {cname} jumps {d:.2f} at the loop")
    return out


def check_joins(anims):
    """Each once-animation's first and last pose against the loops the game blends it from and into: the gaits
    (FROM), or, for one recorded to start from another loop that isn't a gait (the wake from dormant, spring from
    posted, stalk_out from stalk: the game only ever plays it from there), that loop."""
    out = []
    gaits = [anims[n] for n in FROM if n in anims]
    for name, a in anims.items():
        if a.loop is True:
            continue
        first, last = a.sample(0.0), a.sample(a.length)
        own = getattr(a, "start_from", None)
        own = anims.get(own) if own not in FROM and own in anims and anims[own].loop is True else None
        for g in gaits + ([own] if own is not None else []):
            for t in np.arange(0.0, g.length, g.length / 8.0):
                gp = g.sample(float(t))
                for bone in set(first) | set(gp):
                    for end, pose in (("start", first), ("end", last)):
                        if (end == "start" and (g is own) != (own is not None)) or (end == "end" and g is own):
                            continue
                        if name == "death" and end == "end":
                            continue
                        r1 = pose.get(bone, ((0, 0, 0),))[0]
                        r0 = gp.get(bone, ((0, 0, 0),))[0]
                        d = max(abs(x - y) for x, y in zip(r1, r0))
                        if d > SPIN:
                            out.append(f"SPIN {name} {end}: {bone} turns {d:.0f} degrees in the blend from {g.name}")
    return sorted(set(out))


def check_post(m, anims, step=0.05):
    """The animations he hangs on his post in (meta `post`): nothing of him (his crows too) goes into the post
    (trickmobs/post.py) deeper than post.TOL."""
    from . import post as PO
    boxes = Boxes(m)
    out = []
    for name, an in anims.items():
        if not an.meta.get("post"):
            continue
        worst = None
        for t in np.arange(0.0, an.length + 1e-6, step):
            pose = an.sample(float(t))
            pts, _frs = _posed(boxes, m.pose_matrices(pose), _hidden_bones(m, pose))
            for g, P in pts.items():
                d, where = PO.depth(np.c_[-P[:, 0], P[:, 1], P[:, 2]] * 16.0)
                if d > PO.TOL and (worst is None or d > worst[0]):
                    worst = (d, float(t), g, where)
        if worst:
            out.append(f"POST {name} at {worst[1]:.2f} s: {worst[2]} {worst[0]:.1f} units into the post's {worst[3]}")
    return out


def audit(m, rig, anims, clip=True, smooth=True, joins=True):
    lines = []
    if clip:
        lines += check_clip(m, rig, anims)
        lines += check_post(m, anims)
    if smooth:
        tips = _tips(m)
        for name, a in anims.items():
            lines += check_smooth(m, a, name, tips=tips)
    if joins:
        lines += check_joins(anims)
    return lines
