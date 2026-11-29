"""
How much room each perched crow has on its perch (crowlife.py keeps every crow's life inside it): how far its head can
turn each way and whether it can preen under each wing without its beak going into the collar, the hat's crown or its
neighbour; how far each wing can open where it sits (and once it's risen a few units off its perch, as in a burst); how
far its tail can lift; how far it can lean. Worked out once per build from the model at rest: each turn tried, and a
turn is room if no point of the part goes deeper into anything else than at rest (plus SLACK).
"""
import math

import numpy as np

from . import audit, tkit

SLACK = 0.25           # units deeper than at rest a part may go while still counting as room
NEAR = 26.0            # units: what's further from a crow's feet than this can't be in its way
RISEN = 5.0            # units off its perch for the "risen" wing room


def _crow_turn(c, part, turn):
    return c.kit.crow_euler(part, turn, c.yaw, c.pose)


class Room:
    def __init__(self, rig):
        self.rig = rig
        self.m = rig.m
        self.boxes = audit.Boxes(self.m)
        self.by_crow = {}
        for c in rig.crows:
            if c.kit is None:
                continue
            self.by_crow[c.i] = self._measure(c)

    # ------------------------------------------------------------ depth of a crow's part into everything else

    def _setup(self, c):
        feet = np.array([-c.feet[0], c.feet[1], c.feet[2]]) / 16.0
        mine = f"crow{c.i}"
        rest = self.m.pose_matrices(None)
        others = []
        for it in self.boxes.items:
            if it["group"] == mine:
                continue
            F = rest[it["bone"]] @ it["C"]
            ctr = (F @ it["ctr"])[:3]
            if np.linalg.norm(ctr - feet) * 16.0 <= NEAR + it["rad"] * 16.0:
                others.append(it)
        return others

    def _depth(self, c, others, bones, pose):
        mats = self.m.pose_matrices(pose)
        pts = []
        for it in self.boxes.items:
            if it["bone"] in bones:
                pts.append((mats[it["bone"]] @ it["pts"].T).T[:, :3])
        if not pts:
            return 0.0
        P = np.concatenate(pts)
        worst = 0.0
        for it in others:
            F = mats[it["bone"]] @ it["C"]
            fr = (np.linalg.inv(F), F @ np.r_[(it["lo"] + it["hi"]) / 2.0, 1.0], it)
            worst = max(worst, audit._depth(P, fr))
        return worst

    def _measure(self, c):
        others = self._setup(c)
        p = c.parts
        head_bones = {p.get("head"), p.get("beak")} - {None}
        out = {}

        def pose_with(extra, lift=0.0):
            q = {}
            for b, e in extra.items():
                q[b] = (tuple(e), (0.0, 0.0, 0.0), (1.0, 1.0, 1.0))
            if lift:
                q[c.root] = ((0.0, 0.0, 0.0), (0.0, lift, 0.0), (1.0, 1.0, 1.0))
            return q

        base_head = self._depth(c, others, head_bones, {})
        ok = lambda d, base: d <= base + SLACK          # noqa: E731
        # the head's turns, each way (and nodding a little as it looks)
        yaws = list(range(0, 101, 10))
        lo = hi = 0.0
        for sign in (1.0, -1.0):
            last = 0.0
            for y in yaws[1:]:
                good = all(ok(self._depth(c, others, head_bones,
                                           pose_with({p["head"]: _crow_turn(c, "head", (-pitch, -sign * y, 0.0))})),
                              base_head) for pitch in (0.0, 12.0))
                if not good:
                    break
                last = y
            if sign > 0:
                hi = last
            else:
                lo = -last
        out["yaw"] = (lo, hi)
        # preening under each wing (head round 95 and down 35)
        out["preen"] = {}
        for side in (1.0, -1.0):
            e = _crow_turn(c, "head", (-35.0, -side * 95.0, -side * 10.0))
            out["preen"][side] = ok(self._depth(c, others, head_bones, pose_with({p["head"]: e})), base_head)
        # the wings: how far each opens, perched and risen
        for wing, sg in (("wing_l", 1.0), ("wing_r", -1.0)):
            b = p.get(wing)
            if b is None:
                continue
            for lift, key in ((0.0, "rest"), (RISEN, "up")):
                base_w = self._depth(c, others, {b}, pose_with({}, lift))
                cap = 0.0
                for phi in range(10, 101, 10):
                    d = self._depth(c, others, {b}, pose_with({b: _crow_turn(c, wing, (0.0, 0.0, sg * phi))}, lift))
                    if not ok(d, base_w):
                        break
                    cap = float(phi)
                out[f"{wing}_{key}"] = cap
        # the tail's lift
        tb = p.get("tail")
        if tb is not None:
            base_t = self._depth(c, others, {tb}, {})
            cap = 0.0
            for x in range(5, 36, 5):
                if not ok(self._depth(c, others, {tb}, pose_with({tb: _crow_turn(c, "tail", (-x, 0.0, 0.0))})), base_t):
                    break
                cap = float(x)
            out["tail"] = cap
        # its lean (the whole crow about its feet), each way, in the perch's frame
        allb = {b for b in p.values()}
        base_all = self._depth(c, others, allb, {})
        for axis, key in ((0, "lean_x"), (2, "lean_z")):
            rng = []
            for sign in (1.0, -1.0):
                last = 0.0
                for a in (4.0, 8.0, 12.0, 16.0):
                    e = [0.0, 0.0, 0.0]
                    e[axis] = sign * a
                    if not ok(self._depth(c, others, allb, pose_with({c.root: e})), base_all):
                        break
                    last = a
                rng.append(sign * last)
            out[key] = (rng[1], rng[0])
        return out

    def of(self, c):
        return self.by_crow.get(c.i)


def soft_clip(x, lo, hi, soft=4.0):
    """x kept between lo and hi, easing into each limit over its last `soft` (no kink)."""
    if hi - lo < 2.0 * soft:
        soft = max((hi - lo) / 2.0, 1e-3)
    a, b = lo + soft, hi - soft
    if x > b:
        return b + soft * math.tanh((x - b) / soft)
    if x < a:
        return a + soft * math.tanh((x - a) / soft)
    return x


def room(rig):
    """The rig's crows' room (worked out once and kept on the rig)."""
    r = getattr(rig, "_crow_room", None)
    if r is None:
        r = Room(rig)
        rig._crow_room = r
    return r
