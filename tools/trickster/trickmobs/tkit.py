"""
The Lord of the Flock's animation kit (how to use it: ANIMATING.md). An animation is a function of time that poses the
bones the animator drives (the "primary" bones: float, body, head, the sleeves' arm bones, the fingers' curl...); the
kit then

  1. bakes every spring bone (rig.Spring: the skirt, the tails, the rags, the fringes, the hat, the lantern, the
     sleeves' fore and hand bones, the fingers of mist) frame by frame from its parent's real motion: a damped spring
     towards the pose the animator gave it (rest, unless keyed), pulled by gravity and the wind, swinging from its
     pivot's acceleration: lag, overshoot, settle. A loop is played over and over until it repeats itself, so its end
     meets its start (speed and all);
  2. gives every perched crow its own life (crowlife.py): head turns, preens, ruffles, wing shuffles, hops, all
     staggered, and a grip and flap when its perch lurches;
  3. hides the gourd (scale 0) wherever the animation doesn't show it;
  4. writes the frames at 40 a second, picks each angle's set so nothing turns the long way round (knightkit's
     untangle and settle_ends), and thins them to keyframes GeckoLib draws in straight lines (within BAKE of the frames).

Coordinates are Bedrock's (16 units a block, y up, the front -z, its own left +x). Bone rotations, as written in the
animation file (Bedrock degrees on top of rest):
  rot x +   tips the bone's top forward (towards -z); a hanging part swings its bottom back
  rot y +   turns its front towards its own right (-x); TURN_LEFT is -y
  rot z +   rolls its top towards its own left (+x)
"""
import math

import numpy as np

from kit import anims as KA
from kit.anims import Animation
from kit.geo import euler_bedrock, gecko_rotation
from knightkit import kanims
from rimekit.mobkit import Pose

STEP = 0.025                # seconds between recorded frames (40 a second)
SIM = STEP / 3.0            # the springs' time step (120 a second)
LOOP_PASSES = (4, 16)       # a loop is simulated at least / at most this many times, until it repeats itself
STEADY = 0.05               # degrees: a loop has settled when its start moves less than this from pass to pass
GRAVITY = 9.8 * 16.0        # units / s^2
DOWN = np.array([0.0, -1.0, 0.0])

# How close the thinned keyframes stay to the frames (degrees, units, scale), by kind of bone
BAKE_PRIMARY = (0.05, 0.01, 0.003)
BAKE_SPRING = (0.2, 0.025, 0.004)
BAKE_CROW = (0.4, 0.03, 0.006)

# The springs (rig.Spring.kind). freq Hz and zeta (damping ratio) of the spring towards its target; g how much its
# target leans to straight down (1: a pendulum); wind how much the wind bends it; inertia how much its pivot's
# acceleration swings it (1: as physics says); soft the share each later piece of a chain is softer; limit the most it
# may stray from its target (degrees); pos (freq, zeta, most units) a spring on its position too (the hat bouncing);
# rock (units) lifts it that far times the sine of its tilt from its parent's up (a hat rocking on a round head, its
# brim never sinking into it).
SPRINGS = {
    "skirt":         dict(freq=1.7, zeta=0.50, g=0.10, wind=0.12, inertia=0.5, limit=14.0),
    "tail_back":     dict(freq=1.35, zeta=0.40, g=0.40, wind=1.00, inertia=0.75, soft=0.86, limit=60.0),
    "tail_front":    dict(freq=1.55, zeta=0.40, g=0.40, wind=0.90, inertia=0.75, soft=0.88, limit=50.0),
    "tail_side":     dict(freq=1.45, zeta=0.40, g=0.40, wind=0.95, inertia=0.75, soft=0.88, limit=55.0),
    "mantle_rag":    dict(freq=1.9, zeta=0.30, g=0.40, wind=0.80, inertia=0.9, limit=55.0),
    "sash_rag":      dict(freq=1.6, zeta=0.28, g=0.50, wind=0.80, inertia=1.0, soft=0.85, limit=60.0),
    "fringe":        dict(freq=2.6, zeta=0.25, g=0.60, wind=0.60, inertia=0.9, limit=40.0),
    "hat_rag":       dict(freq=2.4, zeta=0.40, g=0.60, wind=0.70, inertia=0.7, limit=60.0),
    "hat":           dict(freq=2.3, zeta=0.50, g=0.00, wind=0.10, inertia=0.12, limit=12.0, pos=(3.0, 0.45, 0.45),
                          pos_gain=0.35, rock=4.5),
    "lantern_chain": dict(freq=0.80, zeta=0.30, g=1.00, wind=0.30, inertia=0.5, limit=55.0),
    "lantern":       dict(freq=1.8, zeta=0.40, g=0.55, wind=0.20, inertia=0.4, limit=45.0),
    "mist":          dict(freq=2.8, zeta=0.36, g=0.10, wind=0.45, inertia=0.55, soft=0.85, limit=50.0),
}
# (the sleeves' fore and hand bones follow the arm with a little lag: they're keyed, so a move's aim is kept)
SPRINGS["fore"] = dict(freq=3.6, zeta=0.55, g=0.06, wind=0.20, inertia=0.25, limit=22.0)
SPRINGS["hand"] = dict(freq=4.2, zeta=0.48, g=0.10, wind=0.25, inertia=0.3, limit=26.0)
# (the rag streamer tied under the scythe's blade)
SPRINGS["scythe_rag"] = dict(freq=1.9, zeta=0.30, g=0.55, wind=0.9, inertia=0.9, soft=0.85, limit=70.0)


# ---------------------------------------------------------------- curves and small helpers


def curve(t, keys):
    """A smooth curve through keys [(time, value), ...] or (time, value, "hit") (knightkit's: it eases out of its first
    key and into its last, only slows where it turns round; a "hit" key is arrived at at full speed)."""
    return kanims.curve(t, keys)


def loop_curve(t, keys, length):
    """A smooth curve through keys that loops: the keys repeat every `length` seconds and the curve flows through the
    seam (keys at 0 and at `length` should be the same value)."""
    ks = [k for k in keys if 0.0 <= k[0] < length - 1e-9]
    ext = [(k[0] - length,) + tuple(k[1:]) for k in ks] + list(ks) + [(k[0] + length,) + tuple(k[1:]) for k in ks]
    return kanims.curve(t % length, ext)


def vcurve(t, keys):
    """curve() on (x, y, z) values."""
    return tuple(kanims.curve(t, [(k[0], k[1][i]) + tuple(k[2:]) for k in keys]) for i in range(3))


def vloop(t, keys, length):
    return tuple(loop_curve(t, [(k[0], k[1][i]) + tuple(k[2:]) for k in keys], length) for i in range(3))


def wave(t, period, phase=0.0):
    return math.sin(2.0 * math.pi * (t / period + phase))


def smooth(x):
    return KA.smooth(x)


def ramp(t, t0, t1):
    return KA.ramp(t, t0, t1)


def bump(t, t0, t1, t2, t3):
    return KA.bump(t, t0, t1, t2, t3)


def ring(t, t0, freq, decay, amp=1.0, phase=0.0):
    """A ringing that starts at t0: amp * sin(2 pi freq (t - t0) + phase) * e^(-decay (t - t0)), eased in over its first
    quarter cycle (from rest: no jolt as it starts)."""
    if t < t0:
        return 0.0
    u = t - t0
    return amp * math.sin(2.0 * math.pi * freq * u + phase) * math.exp(-decay * u) * smooth(u * freq * 4.0)


def overshoot(u, amount=0.12, peak=0.6):
    """0..1 easing that starts from rest, overshoots its end by `amount` (at `peak` of the way) and settles back onto it
    at rest: a quick move that lands and rebounds, with no jolt at either end."""
    u = min(max(u, 0.0), 1.0)
    return kanims.curve(u, [(0.0, 0.0), (peak, 1.0 + amount), (1.0, 1.0)])


def path(u, pts, unit_vec=False):
    """
    A smooth path through key values pts[0], pts[1], ... (numbers or vectors) at u = 0, 1, 2, ...: a Catmull-Rom
    spline (its ends clamped), so a move drives one parameter u(t) (from curve(): its anticipation, holds and hits) and
    every part's pose follows the same path. `unit_vec`: the result made a unit vector (a direction).
    """
    n = len(pts)
    P = [np.asarray(x, dtype=float) for x in pts]
    if n == 1:
        v = P[0]
    else:
        u = min(max(float(u), 0.0), n - 1.0)
        i = min(int(math.floor(u)), n - 2)
        f = u - i
        p0 = P[max(i - 1, 0)]
        p1 = P[i]
        p2 = P[i + 1]
        p3 = P[min(i + 2, n - 1)]
        f2, f3 = f * f, f * f * f
        v = 0.5 * ((2.0 * p1) + (-p0 + p2) * f + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * f2
                   + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * f3)
    if unit_vec:
        nv = float(np.linalg.norm(v))
        return v / nv if nv > 1e-9 else np.array([0.0, 1.0, 0.0])
    return v


def azim(phi, el=0.0):
    """A direction in the model's frame (Bedrock) by its azimuth round him (degrees: 0 his right, 90 his front, 180 his
    left, -90 his back) and its elevation (degrees up)."""
    a, e = math.radians(phi), math.radians(el)
    return np.array([-math.cos(e) * math.cos(a), math.sin(e), -math.cos(e) * math.sin(a)])


def lean(p, bone, fwd=0.0, left=0.0, turn_left=0.0):
    """A bone tipped `fwd` degrees forward (its top towards the front), rolled `left` degrees (its top to its own left)
    and turned `turn_left` degrees to its own left."""
    p.rot(bone, fwd, -turn_left, left)


# ---------------------------------------------------------------- vectors and turns


def _g(v):
    """A Bedrock vector in GeckoLib space (x flipped)."""
    return np.array([-v[0], v[1], v[2]], dtype=float)


def _b(v):
    return np.array([-v[0], v[1], v[2]], dtype=float)


def unit(v):
    v = np.asarray(v, dtype=float)
    n = float(np.linalg.norm(v))
    return v / n if n > 1e-12 else np.array([0.0, -1.0, 0.0])


def axis_angle(axis, ang):
    x, y, z = unit(axis)
    c, s = math.cos(ang), math.sin(ang)
    C = 1.0 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s],
                     [y * x * C + z * s, c + y * y * C, y * z * C - x * s],
                     [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])


def min_rot(a, b):
    """The 3x3 turn that takes unit vector a to unit vector b the shortest way."""
    a, b = unit(a), unit(b)
    c = float(np.clip(np.dot(a, b), -1.0, 1.0))
    ax = np.cross(a, b)
    s = float(np.linalg.norm(ax))
    if s < 1e-9:
        if c > 0:
            return np.eye(3)
        perp = unit(np.cross(a, [1.0, 0.0, 0.0] if abs(a[0]) < 0.9 else [0.0, 1.0, 0.0]))
        return axis_angle(perp, math.pi)
    return axis_angle(ax / s, math.atan2(s, c))


def rot3(e):
    """The 3x3 GeckoLib turn of Bedrock angles."""
    return gecko_rotation(*e)[:3, :3]


def world(m, pose, bone):
    """A bone's 4x4 matrix (GeckoLib space, blocks) for a pose, working out only its own chain of parents."""
    chain = m[bone].ancestors()
    M = np.eye(4)
    for b in chain:
        rot, pos, scl = _channels(pose, b.name)
        M = M @ b.local_matrix(rot, pos, scl)
    return M


def _channels(pose, name):
    v = pose.get(name) if pose is not None else None
    if v is None:
        return (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (1.0, 1.0, 1.0)
    return tuple(v[0]), tuple(v[1]), tuple(v[2])


def point(m, pose, bone, bedrock_point):
    """Where a bind-pose point carried by a bone ends up (Bedrock units) in a pose."""
    q = world(m, pose, bone) @ np.append(_g(bedrock_point) / 16.0, 1.0)
    return _b(q[:3]) * 16.0


def aim(m, pose, bone, rest_dir, to_dir, twist=0.0, prev=None):
    """
    The Bedrock angles that point a bone's `rest_dir` (a Bedrock direction, bind pose) along `to_dir` (a Bedrock
    direction in the model's frame) by the shortest turn from its parent's current pose, then twist it `twist` degrees
    about that direction. Sets them on the pose (replacing any rotation it had) and returns them.
    """
    par = m[bone].parent
    Rp = world(m, pose, par.name)[:3, :3] if par is not None else np.eye(3)
    a = unit(_g(rest_dir))
    d = Rp.T @ unit(_g(to_dir))
    L = min_rot(a, d)
    if twist:
        L = axis_angle(d, math.radians(twist)) @ L
    e = euler_bedrock(L, prev)
    pose.get3(bone)[0] = list(e)
    return e


# ---------------------------------------------------------------- the springs


class SpringState:
    __slots__ = ("d", "w", "x", "v", "p1", "p2", "prev")

    def __init__(self):
        self.d = None        # its axis (GeckoLib, world)
        self.w = np.zeros(3)  # its angular velocity
        self.x = None        # its position spring's offset from its target (GeckoLib blocks)
        self.v = np.zeros(3)
        self.p1 = None       # its pivot a step ago and two steps ago (for its acceleration)
        self.p2 = None
        self.prev = None     # its last angles (so the next stay continuous)

    def copy(self):
        s = SpringState()
        for k in self.__slots__:
            v = getattr(self, k)
            setattr(s, k, v.copy() if hasattr(v, "copy") else (list(v) if isinstance(v, list) else v))
        return s


def params(spring, overrides=None):
    """A spring's settings: its kind's, any overrides for this animation ({kind or bone: {...}}), softer down a chain."""
    p = dict(SPRINGS[spring.kind])
    if overrides:
        p.update(overrides.get(spring.kind, {}))
        p.update(overrides.get(spring.bone, {}))
    soft = p.get("soft", 1.0) ** spring.index
    p["freq"] = p["freq"] * soft
    p["_k"] = (2.0 * math.pi * p["freq"]) ** 2
    p["_c"] = 2.0 * p["zeta"] * math.sqrt(p["_k"])
    p["_lim"] = math.radians(p["limit"])
    return p


class Wind:
    """
    The wind on the cloth (Bedrock vectors, roughly 0..1: how hard it bends): `base(t)` the steady part (a glide's
    rush of air from the front), `gust` a breeze that varies over time and round the hem (its strength, how fast it
    changes in cycles a loop, and a seed). Everything repeats every `period` seconds (a loop's length), so loops join.
    """

    def __init__(self, base=None, gust=0.0, cycles=2, period=None, seed=0, up=0.0):
        self.base = base
        self.gust = gust
        self.cycles = cycles
        self.period = period
        self.seed = seed
        self.up = up

    def at(self, t, where):
        """The wind (Bedrock) at time t at a point (Bedrock units)."""
        v = np.zeros(3)
        if self.base is not None:
            b = self.base(t) if callable(self.base) else self.base
            v += np.asarray(b, dtype=float)
        if self.gust:
            P = self.period or 4.0
            ang = math.atan2(where[0], where[2])          # round the hem: a ripple travels round it
            h = where[1] / 16.0
            ph = self.seed * 0.37
            gx = (math.sin(2 * math.pi * (self.cycles * t / P + ph) + ang * 1.0 + h * 0.7)
                  + 0.5 * math.sin(2 * math.pi * ((self.cycles + 1) * t / P + ph * 1.7) - ang * 2.0))
            gz = (math.sin(2 * math.pi * (self.cycles * t / P + ph + 0.31) - ang * 1.0 + h * 0.5)
                  + 0.5 * math.sin(2 * math.pi * ((self.cycles + 1) * t / P + ph * 0.6) + ang))
            v += self.gust * np.array([gx, self.up * gz, gz]) / 1.5
        return v


def simulate(rig, frame, length, loop, start=None, wind=None, overrides=None, pinned=()):
    """
    The frames of an animation with every spring baked: [(t, Pose)] every STEP, and the springs' state at its end
    (for a loop: at its start, which is the same). `frame(t)` gives the animator's pose; `start` the springs' state to
    begin from (another animation's end); `pinned` spring bones taken just as the animator keyed them.
    """
    m = rig.m
    springs = [s for s in rig.springs if s.bone not in pinned]
    sp = {s.bone: s for s in springs}
    pars = {s.bone: params(s, overrides) for s in springs}
    # (only the springs and the bones they hang from need working out each step)
    need = set()
    for s in springs:
        need.update(x.name for x in m[s.bone].ancestors())
    bones = [_Fast(b) for b in m.bones if b.name in need]
    n_out = int(round(length / STEP))
    sub = int(round(STEP / SIM))
    n = n_out * sub
    dt = length / n if n else SIM
    state = {s.bone: (start[s.bone].copy() if start and s.bone in start else SpringState()) for s in springs}
    passes = LOOP_PASSES[1] if loop else 1
    prims = [frame(i * dt) for i in range(n + (0 if loop else 1))]
    out = []
    last_start = None
    for pas in range(passes):
        out = []
        for i, prim in enumerate(prims):
            t = i * dt
            pose = _fresh(prim, sp)
            _solve(bones, pose, sp, pars, state, wind, t, dt)
            if i % sub == 0:
                out.append((round(t, 5), pose))
        if not loop:
            break
        snap = {k: np.array(v.d) for k, v in state.items()}
        if last_start is not None and pas + 1 >= LOOP_PASSES[0]:
            worst = max([math.degrees(math.acos(float(np.clip(np.dot(snap[k], last_start[k]), -1, 1))))
                         for k in snap] or [0.0])
            if worst < STEADY:
                break
        last_start = snap
    if loop:
        # The springs one step past the loop's end (its start again): whatever they still differ by from the first
        # frame (well under STEADY once settled) is spread over the loop, so its end meets its start exactly.
        pose_end = _fresh(prims[0], sp)
        _solve(bones, pose_end, sp, pars, state, wind, 0.0, dt)
        first = out[0][1]
        for b in sp:
            r0 = np.array(first[b][0])
            r1 = np.array(pose_end[b][0])
            resid = (r1 - r0 + 180.0) % 360.0 - 180.0
            p0 = np.array(first[b][1])
            p1 = np.array(pose_end[b][1])
            for k, (t, p) in enumerate(out):
                w = t / length
                v = p[b]
                v[0] = list(np.array(v[0]) - resid * w)
                v[1] = list(np.array(v[1]) - (p1 - p0) * w)
        out.append((round(length, 5), _copy_pose(out[0][1])))
    return out, {k: v.copy() for k, v in state.items()}


def _fresh(prim, sp):
    """A copy of the animator's pose for one step: every bone's lists its own (the springs' are written into)."""
    q = Pose()
    for k, v in prim.items():
        q[k] = [list(v[0]), list(v[1]), list(v[2])]
    for k in sp:
        if k not in q:
            q[k] = [[0.0, 0.0, 0.0], [0.0, 0.0, 0.0], [1.0, 1.0, 1.0]]
    return q


class _Fast:
    """A bone's local matrix, quickly (geo.Bone.local_matrix without the general case)."""

    __slots__ = ("name", "parent", "p", "rest", "bone")

    def __init__(self, b):
        self.bone = b
        self.name = b.name
        self.parent = b.parent.name if b.parent is not None else None
        px, py, pz = b.pivot
        self.p = np.array([-px / 16.0, py / 16.0, pz / 16.0])
        self.rest = b.rotation

    def local(self, rot, pos, scl):
        rx = math.radians(-(self.rest[0] + rot[0]))
        ry = math.radians(-(self.rest[1] + rot[1]))
        rz = math.radians(self.rest[2] + rot[2])
        cx, sx = math.cos(rx), math.sin(rx)
        cy, sy = math.cos(ry), math.sin(ry)
        cz, sz = math.cos(rz), math.sin(rz)
        # Rz @ Ry @ Rx
        R = np.array([[cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx],
                      [sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx],
                      [-sy, cy * sx, cy * cx]])
        if scl[0] != 1.0 or scl[1] != 1.0 or scl[2] != 1.0:
            R = R @ np.diag(scl)
        M = np.eye(4)
        M[:3, :3] = R
        M[:3, 3] = self.p - R @ self.p + np.array([-pos[0] / 16.0, pos[1] / 16.0, pos[2] / 16.0])
        return M


def _copy_pose(p):
    q = Pose()
    for k, v in p.items():
        q[k] = [list(v[0]), list(v[1]), list(v[2])]
    return q


def _solve(bones, pose, sp, pars, state, wind, t, dt):
    """One step: each needed bone's matrix in order, each spring bone's angles worked out from its parent's motion."""
    mats = {}
    eye = np.eye(4)
    for fb in bones:
        parent = mats[fb.parent] if fb.parent is not None else eye
        rot, pos, scl = _channels(pose, fb.name)
        s = sp.get(fb.name)
        if s is not None:
            rot, pos = _spring_step(fb.bone, s, pars[fb.name], state[fb.name], parent, rot, pos, wind, t, dt)
            g = pose.get3(fb.name)
            g[0] = list(rot)
            g[1] = list(pos)
        mats[fb.name] = parent @ fb.local(rot, pos, scl)
    return mats


def _spring_step(b, s, p, st, parent, rot, pos, wind, t, dt):
    """One spring bone, one step (plain floats: this runs a hundred thousand times an animation)."""
    Rp = [list(r) for r in parent[:3, :3]]
    K = _rot3f(rot)
    a = s._ga if hasattr(s, "_ga") else _set_ga(s)
    R_target = _mm(Rp, K)
    tgt = _mv(R_target, a)                                   # where the animator's pose points it
    px, py, pz = b.pivot
    q = (-px / 16.0 - pos[0] / 16.0, py / 16.0 + pos[1] / 16.0, pz / 16.0 + pos[2] / 16.0)
    piv = (parent[0, 0] * q[0] + parent[0, 1] * q[1] + parent[0, 2] * q[2] + parent[0, 3],
           parent[1, 0] * q[0] + parent[1, 1] * q[1] + parent[1, 2] * q[2] + parent[1, 3],
           parent[2, 0] * q[0] + parent[2, 1] * q[1] + parent[2, 2] * q[2] + parent[2, 3])
    # its biased target: towards down (gravity), bent by the wind
    g = p["g"]
    bi = ((1.0 - g) * tgt[0], (1.0 - g) * tgt[1] - g, (1.0 - g) * tgt[2])
    if wind is not None and p["wind"]:
        wv = wind.at(t, (-piv[0] * 16.0, piv[1] * 16.0, piv[2] * 16.0))
        kw = p["wind"]
        bi = (bi[0] - wv[0] * kw, bi[1] + wv[1] * kw, bi[2] + wv[2] * kw)
    bi = _unitf(bi)
    if st.d is None:
        st.d = bi
        st.w = (0.0, 0.0, 0.0)
        st.p1 = piv
        st.p2 = piv
    # its pivot's acceleration (blocks / s^2)
    idt2 = 1.0 / (dt * dt)
    acc = tuple((piv[i] - 2.0 * st.p1[i] + st.p2[i]) * idt2 for i in range(3))
    st.p2, st.p1 = st.p1, piv
    k = p["_k"]
    c = p["_c"]
    d = tuple(st.d)
    w = tuple(st.w)
    cr = _cross(d, bi)
    alpha = [k * cr[i] - c * w[i] for i in range(3)]
    inert = p["inertia"]
    if inert:
        L = max(s.length / 16.0, 0.05)
        ca = _cross(d, acc)
        for i in range(3):
            alpha[i] -= inert * ca[i] / L
    # a cushion as it nears its limit (a spring that stiffens), so it slows to a stop there instead of hitting it
    lim = p["_lim"]
    th = math.acos(max(-1.0, min(1.0, _dot(d, bi))))
    if th > 0.7 * lim:
        x = (th - 0.7 * lim) / (0.3 * lim)
        ax = _unitf(_cross(d, bi))
        f = k * 6.0 * x * x
        for i in range(3):
            alpha[i] += f * ax[i]
    w = tuple(w[i] + alpha[i] * dt for i in range(3))
    wd = _dot(w, d)
    w = tuple(w[i] - wd * d[i] for i in range(3))
    ang = math.sqrt(_dot(w, w)) * dt
    if ang > 1e-12:
        d = _unitf(_mv(_axis_anglef(w, ang), d))
    # (and never past 1.15 times it, whatever happens: an emergency stop the cushion should never let it reach)
    cosang = max(-1.0, min(1.0, _dot(d, bi)))
    if math.acos(cosang) > 1.15 * lim:
        ax = _cross(bi, d)
        if _dot(ax, ax) > 1e-18:
            d = _unitf(_mv(_axis_anglef(ax, 1.15 * lim), bi))
            w = tuple(0.6 * x for x in w)
    st.d = d
    st.w = w
    lift = 0.0
    if p.get("rock"):
        up = _mv(Rp, a)
        sn2 = max(0.0, 1.0 - min(1.0, _dot(up, d)) ** 2)
        eps = 0.05                                       # (a smooth |sin|: no kink as it passes upright)
        lift = p["rock"] * (math.sqrt(sn2 + eps * eps) - eps)
    # its angles: the turn from where the pose points it to where it hangs, on top of the pose
    R_world = _mm(_min_rotf(tgt, d), R_target)
    local = _mm(_mt(Rp), R_world)
    e = _eulerf(local, st.prev)
    st.prev = e
    out_pos = (pos[0], pos[1] + lift, pos[2])
    if "pos" in p:
        pf, pz_, pmax = p["pos"]
        kp = (2.0 * math.pi * pf) ** 2
        cp = 2.0 * pz_ * math.sqrt(kp)
        x = tuple(st.x) if st.x is not None else (0.0, 0.0, 0.0)
        v = tuple(st.v)
        # the offset lags the pivot's motion: its acceleration pushes it the other way (by pos_gain of it)
        gain = p.get("pos_gain", 1.0)
        v = tuple(v[i] + (-kp * x[i] - cp * v[i] - gain * acc[i]) * dt for i in range(3))
        x = tuple(x[i] + v[i] * dt for i in range(3))
        st.x, st.v = x, v
        # (shown softly limited to pmax: it eases towards the limit, never stops dead on it)
        lim_b = pmax / 16.0
        nx = math.sqrt(_dot(x, x))
        shown = x
        if nx > 1e-12:
            kx = lim_b * math.tanh(nx / lim_b) / nx
            shown = tuple(xi * kx for xi in x)
        loc = _mv(_mt(Rp), shown)
        out_pos = (pos[0] - loc[0] * 16.0, pos[1] + lift + loc[1] * 16.0, pos[2] + loc[2] * 16.0)
    return e, out_pos


def _set_ga(s):
    a = _unitf((-s.axis[0], s.axis[1], s.axis[2]))
    s._ga = a
    return a


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _unitf(v):
    n = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    return (v[0] / n, v[1] / n, v[2] / n) if n > 1e-12 else (0.0, -1.0, 0.0)


def _mv(R, v):
    return (R[0][0] * v[0] + R[0][1] * v[1] + R[0][2] * v[2],
            R[1][0] * v[0] + R[1][1] * v[1] + R[1][2] * v[2],
            R[2][0] * v[0] + R[2][1] * v[1] + R[2][2] * v[2])


def _mm(A, B):
    return [[A[i][0] * B[0][j] + A[i][1] * B[1][j] + A[i][2] * B[2][j] for j in range(3)] for i in range(3)]


def _mt(A):
    return [[A[0][0], A[1][0], A[2][0]], [A[0][1], A[1][1], A[2][1]], [A[0][2], A[1][2], A[2][2]]]


def _rot3f(e):
    """gecko_rotation(*e) as a 3x3 list: Rz(z) Ry(-y) Rx(-x)."""
    rx, ry, rz = math.radians(-e[0]), math.radians(-e[1]), math.radians(e[2])
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)
    return [[cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx],
            [sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx],
            [-sy, cy * sx, cy * cx]]


def _axis_anglef(axis, ang):
    x, y, z = _unitf(axis)
    c, s_ = math.cos(ang), math.sin(ang)
    C = 1.0 - c
    return [[c + x * x * C, x * y * C - z * s_, x * z * C + y * s_],
            [y * x * C + z * s_, c + y * y * C, y * z * C - x * s_],
            [z * x * C - y * s_, z * y * C + x * s_, c + z * z * C]]


def _min_rotf(a, b):
    c = max(-1.0, min(1.0, _dot(a, b)))
    ax = _cross(a, b)
    sn = math.sqrt(_dot(ax, ax))
    if sn < 1e-9:
        if c > 0:
            return [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
        perp = _cross(a, (1.0, 0.0, 0.0) if abs(a[0]) < 0.9 else (0.0, 1.0, 0.0))
        return _axis_anglef(perp, math.pi)
    return _axis_anglef(ax, math.atan2(sn, c))


def _eulerf(R, prev=None):
    """geo.euler_bedrock on a 3x3 list."""
    sb = max(-1.0, min(1.0, -R[2][0]))
    beta = math.asin(sb)
    if abs(math.cos(beta)) > 1e-6:
        alpha = math.atan2(R[2][1], R[2][2])
        gamma = math.atan2(R[1][0], R[0][0])
    else:
        alpha = math.atan2(-R[1][2], R[1][1])
        gamma = 0.0
    e = [-math.degrees(alpha), -math.degrees(beta), math.degrees(gamma)]
    if prev is not None:
        for i in range(3):
            while e[i] - prev[i] > 180.0:
                e[i] -= 360.0
            while e[i] - prev[i] < -180.0:
                e[i] += 360.0
    return e


# ---------------------------------------------------------------- recording an animation


class Recorded:
    """What record() keeps of an animation besides the Animation: its frames and its springs' end state."""

    def __init__(self, frames, state):
        self.frames = frames
        self.state = state


STATES = {}        # {animation name: (springs' state at its start (a loop) or end, its first frame's pose)}


def bake_kind(name):
    if name.startswith("crow_"):
        return BAKE_CROW
    return None


SCYTHE_HAND = ("fore_r", "hand_r")    # (pinned in every animation: the scythe follows its keys exactly, no wobble)


def record(rig, name, length, frame, loop=True, start=None, end=None, settle=0.35, wind=None, overrides=None,
           pinned=(), crows=None, meta=None, gourd=None, scythe=None, post=None, face=None):
    """
    Records one animation and returns its Animation (its `meta` the moments the game reads).
      frame(t)    the animator's pose at time t (a Pose: the primary bones, and any spring targets)
      loop        True: it loops (simulated until it repeats itself); False: it plays once
      start       a once-animation begins from this loop's start (its springs' state then: "idle", "dormant"...)
      end         ...and ends settling onto this loop's start (the springs eased onto it over its last `settle` s)
      wind        a Wind on the cloth
      overrides   {spring kind or bone: {setting: value}} for this animation
      pinned      spring bones taken just as keyed (no spring)
      crows       a crowlife.Life (what the perched crows do); None: their everyday life, calm
      gourd       None (hidden throughout) or a function t -> its scale (0..1), or (gourd, gourd_1, gourd_2)
      scythe      None (shown throughout) or a function t -> its scale (0 where he hasn't got it: dormant, wake)
      post        a function (t, pose) run on every frame after the springs and the crows (to put a bone where it
                  must be in the model's frame whatever its parents are doing: the crows carrying the scythe)
      face        a function t -> his face (trickmobs/face.py's numbers); None: face.FACES[name], the animation's
                  own (the face as designed if it has none)
    The right sleeve's fore and hand bones are pinned in every animation (SCYTHE_HAND): they hold the scythe.
    """
    from . import crowlife
    from . import face as FX
    face_at = face if face is not None else FX.for_anim(name)
    if "jaw" not in rig.m.by_name:
        face_at = None
    st0 = STATES[start][0] if start else None
    if "scythe" in rig.m.by_name:
        pinned = tuple(pinned) + tuple(b for b in SCYTHE_HAND if b not in pinned)
    frames, state = simulate(rig, frame, length, loop, st0, wind, overrides, pinned)
    if end is not None and not loop:
        _settle_to(frames, STATES[end][1], settle, rig)
    life = crows if crows is not None else crowlife.Life()
    life.apply(rig, frames, length, loop)
    for _t, p in frames:
        # (the gourds: hidden unless the animation shows them; `gourd(t)` a scale for lob's one, or a tuple of three
        # for lob3's gourd, gourd_1 and gourd_2)
        gs = gourd(_t) if gourd is not None else 0.0
        gs = tuple(float(x) for x in gs) if isinstance(gs, (tuple, list)) else (float(gs), 0.0, 0.0)
        for gname, s in zip(("gourd", "gourd_1", "gourd_2"), gs):
            if gname in rig.m.by_name and abs(s - 1.0) > 1e-9:
                g = p.get3(gname)
                g[2] = [s, s, s]
        if scythe is not None and "scythe" in rig.m.by_name:
            k = float(scythe(_t))
            if abs(k - 1.0) > 1e-9:
                g = p.get3("scythe")
                g[2] = [k, k, k]
        if face_at is not None:
            FX.apply(p, face_at(_t))
        if post is not None:
            post(_t, p)
    a = Animation(name, length, True if loop else "hold_on_last_frame")
    a.start_from, a.end_on = start, end      # (the loops it begins from and ends on: the audit's join check)
    a._springs = {s.bone for s in rig.springs}
    for t, p in frames:
        a.add(t, p)
    if not loop:
        kanims.untangle(a.frames)
    else:
        _unwrap_loop(a.frames)
    bake(a)
    if not loop:
        kanims.settle_ends(a)
    a.meta.update(meta or {})
    STATES[name] = (state if not loop else state, _copy_pose(frames[0][1]))
    a.recorded = Recorded(frames, state)
    return a


def _unwrap_loop(frames):
    """A loop's angles kept continuous frame to frame (a spring's angle never jumps 360 between two frames)."""
    bones = set()
    for _t, p in frames:
        bones.update(p.keys())
    for b in bones:
        prev = None
        for _t, p in frames:
            if b not in p:
                continue
            r = p[b][0]
            if prev is not None:
                for i in range(3):
                    r[i] = r[i] + 360.0 * round((prev[i] - r[i]) / 360.0)
            prev = list(r)


def _settle_to(frames, target_pose, settle, rig):
    """The spring bones' angles over the last `settle` seconds eased onto the pose they'll be in when the next
    animation starts, so the game's short blend into it has nothing left to swing."""
    if not frames:
        return
    T = frames[-1][0]
    names = [s.bone for s in rig.springs]
    for t, p in frames:
        w = smooth((t - (T - settle)) / settle) if settle > 0 else (1.0 if t >= T else 0.0)
        if w <= 0.0:
            continue
        for b in names:
            if b not in p or b not in target_pose:
                continue
            r = np.array(p[b][0])
            q = np.array(target_pose[b][0])
            q = q + 360.0 * np.round((r - q) / 360.0)
            p[b][0] = list(r + (q - r) * w)
            x = np.array(p[b][1])
            y = np.array(target_pose[b][1])
            p[b][1] = list(x + (y - x) * w)


def bake(a):
    """The frames thinned into keyframes, each bone within its own tolerance (BAKE_*)."""
    bones = set()
    for _t, p in a.frames:
        bones.update(p.keys())
    times = np.array([t for t, _ in a.frames])
    zero, one = (0.0, 0.0, 0.0), (1.0, 1.0, 1.0)
    springs = getattr(a, "_springs", None)
    for bone in sorted(bones):
        tol = BAKE_CROW if bone.startswith("crow_") else (BAKE_SPRING if springs and bone in springs else
                                                          BAKE_PRIMARY)
        chans = {}
        for ci, (cname, default) in enumerate((("rotation", zero), ("position", zero), ("scale", one))):
            vals = np.array([p.get(bone, [list(zero), list(zero), list(one)])[ci] for _t, p in a.frames], dtype=float)
            if np.all(np.abs(vals - np.array(default)) < tol[ci] * 0.5):
                continue
            keep = KA._simplify(times, vals, tol[ci])
            chans[cname] = [(float(times[i]), tuple(float(v) for v in vals[i])) for i in keep]
        if chans:
            a.tracks[bone] = chans


def hold(rig, name, length, base, meta=None, loop=False, start="idle", end="idle"):
    """A placeholder: `base(t)`'s pose (the idle's) held for `length` seconds, with its springs and crows alive, and the
    moments the game reads (`meta`). Every animation exists from the start, so the game always finds it."""
    return record(rig, name, length, base, loop=loop, start=None if loop else start, end=None if loop else end,
                  meta=meta)


# ---------------------------------------------------------------- the ground (add-only: a_death's floor)


def floor_guard(rig, kinds=None, bones=None, floor=0.4, soft=2.5, iters=2, whole=("lantern_chain",)):
    """
    A post() for record() that keeps hanging parts out of the ground: each spring bone of `kinds` (default: everything
    that hangs: tails, rags, fringes, the fingers of mist, the lantern, the scythe's rag), and any `bones`, is turned
    about its own pivot, parents first, so its lowest corner's height y goes onto floor + soft * e^((y - floor)/soft - 1)
    wherever y < floor + soft (smooth, C1: a tail sinking onto the ground slows into it and lies along it; nothing well
    above the ground changes at all). A bone in `whole` keeps its children's corners out too (the lantern's chain lifts
    the lantern, whose own pivot may be on the ground).
    """
    m = rig.m
    if kinds is None:
        kinds = ("tail_back", "tail_front", "tail_side", "mantle_rag", "sash_rag", "fringe", "hat_rag", "mist",
                 "lantern_chain", "lantern", "scythe_rag")
    names = [s.bone for s in rig.springs if s.kind in kinds] + list(bones or ())
    names = [n for n in dict.fromkeys(names) if n in m.by_name]
    names.sort(key=lambda n: len(m[n].ancestors()))
    corners = {}
    for n in names:
        pts = []
        for c in m[n].cubes:
            C = c.cube_matrix()
            ox, oy, oz = c.origin
            w, h, d = c.size
            for x in (-(ox + w) / 16.0, -ox / 16.0):
                for y in (oy / 16.0, (oy + h) / 16.0):
                    for z in (oz / 16.0, (oz + d) / 16.0):
                        pts.append(C @ np.array([x, y, z, 1.0]))
        if pts:
            corners[n] = np.array(pts)
    f = floor / 16.0
    s = soft / 16.0

    def target(y):
        if y >= f + s:
            return y
        return f + s * math.exp((y - f) / s - 1.0)

    def post(_t, pose):
        for n in names:
            if n not in corners:
                continue
            b = m[n]
            for _ in range(iters):
                M = world(m, pose, n)
                if abs(float(np.linalg.det(M[:3, :3]))) < 1e-6:
                    break
                q = (M @ corners[n].T).T[:, :3]
                if n in whole:
                    for ch in b.children:
                        if ch.name in corners:
                            Mc = world(m, pose, ch.name)
                            q = np.vstack([q, (Mc @ corners[ch.name].T).T[:, :3]])
                k = int(np.argmin(q[:, 1]))
                y = float(q[k, 1])
                yt = target(y)
                if yt - y < 1e-5:
                    break
                px, py, pz = b.pivot
                rot, pos, _scl = _channels(pose, n)
                par = b.parent
                P = world(m, pose, par.name) if par is not None else np.eye(4)
                piv = (P @ np.array([-px / 16.0 - pos[0] / 16.0, py / 16.0 + pos[1] / 16.0,
                                     pz / 16.0 + pos[2] / 16.0, 1.0]))[:3]
                d = q[k] - piv
                r = float(np.linalg.norm(d))
                if r < 1e-6:
                    break
                e0 = math.asin(max(-1.0, min(1.0, d[1] / r)))
                sn = (yt - piv[1]) / r
                e1 = math.asin(max(-1.0, min(1.0, sn)))
                th = e1 - e0
                ax = np.cross(d, [0.0, 1.0, 0.0])
                if np.linalg.norm(ax) < 1e-9 or th <= 0.0:
                    break
                A = axis_angle(ax, th)
                PR = P[:3, :3]
                rest = b.rotation
                full = (rest[0] + rot[0], rest[1] + rot[1], rest[2] + rot[2])
                LR = rot3(full)
                LR2 = np.linalg.inv(PR) @ A @ PR @ LR
                e = euler_bedrock(LR2, full)
                pose.get3(n)[0] = [e[0] - rest[0], e[1] - rest[1], e[2] - rest[2]]
    return post


def posts(*fs):
    """Several post() functions run one after another."""
    fs = [f for f in fs if f is not None]

    def run(t, p):
        for f in fs:
            f(t, p)
    return run
