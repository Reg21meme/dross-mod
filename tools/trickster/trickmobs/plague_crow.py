"""
The Plague Crow's rig and animations (`animation.plague_crow.<name>`; tools/trickster/crowmob.py builds them). The look
and the skeleton are crowkit's (trickkit/crowkit.py, its "full" rig: bare bone names, the root "root" at its feet); the
model's bind pose is crowkit's "perched" pose, the very crow that sits on the Lord of the Flock.

Every animation is a set of named channels (numbers: degrees, units, shares) worked out at every frame from smooth
curves and loops; damped springs add the secondary motion (the tail, the hackles, the primaries flexing behind the wing,
the steadied head lagging a hair behind the body); pose_from() turns the channels into turns about each part's own axes
(crowkit's canonical frames), and crowmob.py into GeckoLib's bone angles.

  idle     (loop 3.0)  standing: quick bird head jerks between looks, a cock of the head, a ruffle, a preen at its left
                       wing, a little hop round and back, its tail flicking, breathing
  hop      (loop 0.5)  hopping along: crouch, spring, a flick of the wings for balance, the feet reaching to land, the
                       tail flipping up as it lands
  takeoff  (once 0.5)  a crouch, a spring and two big wingbeats, the feet tucking up, into the fly loop
  fly      (loop 0.45) flapping: a hard downstroke with the primaries fingered wide, an upstroke folding the hand at the
                       wrist, the body bobbing, the head held steady
  glide    (loop 1.2)  wings out and fingered, small corrections of the body, tail and head, one quick flap
  peck     (once 0.45) rears back, stabs with its beak (`hit` 0.25), a flick of the wings and talons forward: on the
                       ground or in the air
  land     (once 0.4)  flares: nose up, wings forward and wide, tail fanned down, feet reaching; touches down, folds
  (no dive or death: it dives in its glide, and dies the vanilla way, tipping over and flashing red)

The flight animations hold the crow FLY_LIFT units over its root (the entity's feet), so it sits in its hitbox; takeoff
ends and land starts there.
"""
import math

import numpy as np
from scipy.spatial.transform import Rotation, Slerp

from trickkit import crowkit as C

STEP = 0.025               # seconds between recorded frames (40 a second; the fast loops need it)
FLY_LIFT = 1.5             # units: the flying crow's feet over the entity's
HIT = 0.25                 # the peck's blow


# ---------------------------------------------------------------- curves


def clamp01(x):
    return max(0.0, min(1.0, x))


def smooth(x):
    x = clamp01(x)
    return x * x * (3.0 - 2.0 * x)


def smoother(x):
    x = clamp01(x)
    return x * x * x * (x * (6.0 * x - 15.0) + 10.0)


def ramp(t, t0, t1):
    return smoother((t - t0) / (t1 - t0)) if t1 > t0 else (1.0 if t >= t1 else 0.0)


def bump(t, t0, t1, t2, t3):
    return ramp(t, t0, t1) * (1.0 - ramp(t, t2, t3))


def wave(t, period, phase=0.0):
    return math.sin(2.0 * math.pi * (t / period + phase))


def curve(t, keys):
    """A smooth curve through keys [(t, v), ...]: Catmull-Rom tangents, eased (flat) at its first and last keys."""
    n = len(keys)
    ts = [k[0] for k in keys]
    vs = [k[1] for k in keys]
    if t <= ts[0]:
        return vs[0]
    if t >= ts[-1]:
        return vs[-1]
    i = 0
    while ts[i + 1] < t:
        i += 1

    def tangent(j):
        if j == 0 or j == n - 1:
            return 0.0
        return (vs[j + 1] - vs[j - 1]) / (ts[j + 1] - ts[j - 1])

    h = ts[i + 1] - ts[i]
    u = (t - ts[i]) / h
    m0, m1 = tangent(i) * h, tangent(i + 1) * h
    u2, u3 = u * u, u * u * u
    return ((2 * u3 - 3 * u2 + 1) * vs[i] + (u3 - 2 * u2 + u) * m0 + (-2 * u3 + 3 * u2) * vs[i + 1] + (u3 - u2) * m1)


def loop_curve(t, keys, length):
    """curve() on a loop: keys in [0, length), wrapping round (seamless: the tangents at the seam see both sides)."""
    t = t % length
    ext = [(k[0] - length, k[1]) for k in keys[-2:]] + list(keys) + [(k[0] + length, k[1]) for k in keys[:2]]
    n = len(ext)
    ts = [k[0] for k in ext]
    vs = [k[1] for k in ext]
    i = 0
    while ts[i + 1] < t:
        i += 1

    def tangent(j):
        return (vs[j + 1] - vs[j - 1]) / (ts[j + 1] - ts[j - 1])

    h = ts[i + 1] - ts[i]
    u = (t - ts[i]) / h
    m0, m1 = tangent(i) * h, tangent(i + 1) * h
    u2, u3 = u * u, u * u * u
    return ((2 * u3 - 3 * u2 + 1) * vs[i] + (u3 - 2 * u2 + u) * m0 + (-2 * u3 + 3 * u2) * vs[i + 1] + (u3 - u2) * m1)


def snaps(t, length, looks, dur=0.1):
    """
    A bird's head: it holds one look, then snaps to the next in `dur` seconds (a quick ease, no drift; a look may give
    its own: (time, value, seconds)). `looks` [(time the snap starts, value), ...] on a loop of `length`.
    """
    t = t % length
    n = len(looks)
    for i in range(n):
        t0, v = looks[i][:2]
        if len(looks[i]) > 2:
            dur = looks[i][2]
        t1 = looks[(i + 1) % n][0] + (length if i == n - 1 else 0.0)
        if t0 <= t < t1 or (i == n - 1 and t < looks[0][0]):
            prev = looks[i - 1][1]
            tt = t if t >= t0 else t + length
            u = (tt - t0) / dur
            return prev + (v - prev) * smoother(u)
    return looks[0][1]


def spring_track(sig, dt, freq, zeta, loop, cycles=4):
    """
    A damped spring following a signal (an array, one value a frame): it lags, overshoots and settles (the secondary
    motion). On a loop the spring runs `cycles` times round first, so its last pass joins its first.
    """
    sig = np.asarray(sig, dtype=float)
    w = 2.0 * math.pi * freq
    sub = 8
    h = dt / sub
    x, v = float(sig[0]), 0.0
    out = np.zeros_like(sig)
    passes = cycles if loop else 1
    for p in range(passes):
        for i in range(len(sig)):
            target = sig[i]
            for _ in range(sub):
                a = w * w * (target - x) - 2.0 * zeta * w * v
                v += a * h
                x += v * h
            if p == passes - 1:
                out[i] = x
    return out


def deriv(sig, dt, loop):
    sig = np.asarray(sig, dtype=float)
    if loop:
        return (np.roll(sig, -1) - np.roll(sig, 1)) / (2.0 * dt)
    d = np.gradient(sig, dt)
    return d


# ---------------------------------------------------------------- the rig: channels -> turns about each part's own axes

DEFAULTS = dict(
    root_x=0.0, root_y=0.0, root_z=0.0, root_up=0.0, root_left=0.0, root_roll=0.0,
    crouch=0.0, plant=1.0,
    body_up=0.0, body_left=0.0, body_bank=0.0,
    head_up=0.0, head_left=0.0, head_roll=0.0, steady=1.0,
    beak=0.0, ruff=0.0,
    spread=0.0, dspread_l=0.0, dspread_r=0.0, flap=0.0, dflap_l=0.0, dflap_r=0.0, sweep=0.0, twist=0.0,
    hand=0.0, droop=0.0, fan=0.0, flex=0.0, wl_roll=0.0, wr_roll=0.0,
    tail_up=0.0, tail_left=0.0, tail_roll=0.0, tail_fan=0.0,
    leg_fwd=0.0, foot_up=0.0, leg_out=0.0,
)
# (each channel: degrees (angles; "left" turns towards the crow's own left, "up" tips its front up), units (root_*,
# crouch: its body lowered over its planted feet), shares 0..1 (spread, fan, tail_fan, plant, steady))

R_ = C.rot
I3 = np.eye(3)


def slerp(A, B, u):
    """The turn u of the way from A to B (3x3)."""
    if u <= 0.0:
        return A
    if u >= 1.0:
        return B
    r = Rotation.from_matrix(np.stack([A, B]))
    return Slerp([0.0, 1.0], r)([u]).as_matrix()[0]


def min_turn(a, b):
    """The smallest turn taking direction a to direction b."""
    a = a / np.linalg.norm(a)
    b = b / np.linalg.norm(b)
    ax = np.cross(a, b)
    s = np.linalg.norm(ax)
    c = float(np.dot(a, b))
    if s < 1e-9:
        return I3.copy()
    return C.geo.axis_angle(ax / s, math.atan2(s, c))


class Rig:
    """What the animations need of the crow: its bind frames and the leg's planting."""

    def __init__(self):
        self.bind = C.frames()
        self.off = {n: np.asarray(o, dtype=float) for n, _p, o, _d in C.SKELETON}
        self.D = {n: d for n, _p, _o, d in C.SKELETON}
        hip, _ = self.bind["leg_l"]
        ank, _ = self.bind["foot_l"]
        self.leg_len = float(np.linalg.norm(ank - hip))
        self.v_leg = self.bind["leg_l"][1].T @ (ank - hip)          # hip -> ankle in the leg's own frame


def wing_turn(rig, side, spread, flap, sweep, twist, roll_extra, hand, droop, fan, flex):
    """{part: turn} for one wing: spread 0 its folded bind, 1 its spread frame turned by flap (tip up), sweep (tip
    forward), twist (leading edge up); roll_extra opens the folded wing out from the body; the hand folds back `hand`
    degrees at the wrist and droops; the primaries fan out (0..1) and flex (tips up)."""
    # (worked out for the left wing; the right's turns are the left's in the mirror)
    D = rig.D["wing_l"]
    Dh = rig.D["hand_l"]
    # (opening, the wing lifts and rolls out first and the hand unfolds after it, so the primaries swing out over
    # the ground, never down through it; folding, the other way round)
    ws = smoother(spread / 0.75)
    hs = smoother((spread - 0.25) / 0.75)
    E = R_((0, 0, 1), flap) @ R_((0, 1, 0), sweep) @ R_((1, 0, 0), twist)
    Qw = slerp(I3, D.T @ E, ws) @ R_((0, 0, 1), roll_extra)
    Eh = R_((0, 1, 0), -hand) @ R_((0, 0, 1), -droop)
    Qh = slerp(I3, Dh.T @ Eh, hs)
    out = {"wing": Qw, "hand": Qh}
    f = clamp01(fan) * hs
    for i in range(5):
        ang = C.PRIM_FOLD[i] + (C.PRIM_SPREAD[i] - C.PRIM_FOLD[i]) * f
        out[f"prim{i}"] = R_((0, 1, 0), -(ang - C.PRIM_FOLD[i])) @ R_((0, 0, 1), flex * (0.55 + 0.15 * i))
    res = {}
    for k, Q in out.items():
        name = {"wing": f"wing_{side}", "hand": f"hand_{side}"}.get(k, f"prim_{side}{k[-1]}")
        res[name] = Q if side == "l" else C.mirror(Q)
    return res


def pose_from(rig, ch):
    """(turns {part: 3x3}, root position, body position) for one frame's channels."""
    c = dict(DEFAULTS)
    c.update(ch)
    q = {}
    Rroot = R_((0, 1, 0), -c["root_left"]) @ R_((1, 0, 0), c["root_up"]) @ R_((0, 0, 1), c["root_roll"])
    q["root"] = Rroot
    q["body"] = R_((0, 1, 0), -c["body_left"]) @ R_((1, 0, 0), c["body_up"]) @ R_((0, 0, 1), -c["body_bank"])
    # the wings
    for side, sg in (("l", 1.0), ("r", -1.0)):
        q.update(wing_turn(rig, side, clamp01(c["spread"] + c[f"dspread_{side}"]), c["flap"] + c[f"dflap_{side}"],
                           c["sweep"], c["twist"], c["wl_roll" if side == "l" else "wr_roll"], c["hand"], c["droop"],
                           c["fan"], c["flex"]))
    # the tail and its fan
    q["tail"] = R_((0, 1, 0), c["tail_left"]) @ R_((1, 0, 0), -c["tail_up"]) @ R_((0, 0, 1), c["tail_roll"])
    for i in range(5):
        ang = C.TAIL_FOLD[i] + (C.TAIL_SPREAD[i] - C.TAIL_FOLD[i]) * clamp01(c["tail_fan"])
        q[f"tail_{i}"] = R_((0, 1, 0), ang - C.TAIL_FOLD[i])
    q["beak"] = R_((1, 0, 0), -c["beak"])
    q["ruff"] = R_((1, 0, 0), c["ruff"])
    # the head: its look in the root's frame (steadied: the body bobs under it), or turned with the body
    look = R_((0, 1, 0), -c["head_left"]) @ R_((1, 0, 0), c["head_up"]) @ R_((0, 0, 1), c["head_roll"])
    fr = C.frames(extra={"root": Rroot, "body": q["body"]}, pose=None)
    Obody = fr["body"][1]
    steady = (Obody @ rig.D["head"]).T @ (Rroot @ look)
    q["head"] = slerp(look, steady, clamp01(c["steady"]))
    # the body over the feet, and the legs
    root_pos = np.array([c["root_x"], c["root_y"], c["root_z"]])
    body_pos = np.array([0.0, -c["crouch"], 0.0])
    planted = {}
    if c["plant"] > 0.0:
        body_pos, planted = _plant(rig, Rroot, Obody, c["crouch"])
    for side, sg in (("l", 1.0), ("r", -1.0)):
        free_leg = R_((1, 0, 0), c["leg_fwd"]) @ R_((0, 0, 1), -sg * c["leg_out"])
        free_foot = R_((1, 0, 0), c["foot_up"])
        if planted:
            ql, qf = planted[side]
            q[f"leg_{side}"] = slerp(free_leg, ql, clamp01(c["plant"]))
            q[f"foot_{side}"] = slerp(free_foot, qf, clamp01(c["plant"]))
        else:
            q[f"leg_{side}"] = free_leg
            q[f"foot_{side}"] = free_foot
    if 0.0 < c["plant"] < 1.0:
        body_pos = body_pos * c["plant"]          # (a crouch only while the feet are down)
    return q, root_pos, body_pos


def _plant(rig, Rroot, Obody, crouch):
    """The body lowered `crouch` units over its feet: where it must sit (its position) and the legs' and feet's turns
    that keep the feet where they stand, flat on the ground (each leg a stiff hip-to-ankle segment)."""
    Pb = rig.bind["body"][0]
    hip_off = rig.off["leg_l"]
    ank = rig.bind["foot_l"][0]

    def err(dz):
        h = Rroot @ (Pb + np.array([0.0, -crouch, dz])) + Obody @ hip_off
        return float(np.linalg.norm(Rroot @ ank - h)) - rig.leg_len

    # (the body shifts fore or aft as it sinks, so each stiff leg still reaches its foot: of the two places that do,
    # the one nearest the bind's, the hip a little forward on a tie; standing straight, none: no shift)
    dz = 0.0
    zs = np.linspace(0.0, 2.0, 101)
    best = None
    for sgn in (-1.0, 1.0):
        prev = err(0.0)
        for z in zs[1:]:
            e = err(sgn * z)
            if prev * e <= 0.0 and prev != e:
                lo, hi = sgn * (z - zs[1]), sgn * z
                for _ in range(30):
                    mid = (lo + hi) / 2.0
                    if err(lo) * err(mid) <= 0.0:
                        hi = mid
                    else:
                        lo = mid
                cand = (lo + hi) / 2.0
                if best is None or abs(cand) < abs(best) - 1e-6:
                    best = cand
                break
            prev = e
    if best is not None:
        dz = best
    body_pos = np.array([0.0, -crouch, dz])
    out = {}
    for side, sg in (("l", 1.0), ("r", -1.0)):
        off = hip_off * np.array([sg, 1.0, 1.0])
        h = Rroot @ (Pb + body_pos) + Obody @ off
        a = Rroot @ (ank * np.array([sg, 1.0, 1.0]))
        Dl = rig.D[f"leg_{side}"]
        W0 = Obody @ Dl
        v = rig.v_leg * np.array([sg, 1.0, 1.0])
        Rm = min_turn(W0 @ v, a - h)
        Wl = Rm @ W0
        out[side] = (W0.T @ Wl, Wl.T @ Rroot)
    return body_pos, out


# ---------------------------------------------------------------- the animations
#
# Each is a Spec: its channels at time t (chan), and the springs that add its secondary motion once the whole timeline
# is known (post: arrays in, arrays out).


class Spec:
    def __init__(self, name, length, loop, chan, post=None, cues=None, hold=False, flying=False):
        self.name = name
        self.length = float(length)
        self.loop = loop
        self.chan = chan
        self.post = post
        self.cues = dict(cues or {})
        self.hold = hold
        self.flying = flying            # held off the ground (no floor check)

    def times(self):
        n = int(round(self.length / STEP))
        return np.arange(n if self.loop else n + 1) * STEP

    def channels(self):
        """{channel: array over the frames} with the springs applied."""
        ts = self.times()
        rows = [self.chan(float(t)) for t in ts]
        keys = set(DEFAULTS)
        for r in rows:
            keys.update(r)
        arr = {k: np.array([r.get(k, DEFAULTS.get(k, 0.0)) for r in rows], dtype=float) for k in keys}
        if self.post:
            self.post(arr, STEP, self.loop)
        return ts, arr


BODY_LEVEL = -C.THETA          # the body's pitch that lays it level (flying)

# ---- the flapping cycle (fly; takeoff and land borrow it)

FLY = 0.45
FLAP_KEYS = [(0.0, 62.0), (0.06, 44.0), (0.13, -18.0), (0.19, -48.0), (0.235, -40.0), (0.31, -2.0), (0.39, 46.0)]
SWEEP_KEYS = [(0.0, 6.0), (0.12, 12.0), (0.2, 4.0), (0.3, -16.0), (0.4, -4.0)]
TWIST_KEYS = [(0.0, 4.0), (0.1, 10.0), (0.2, 4.0), (0.29, -14.0), (0.4, -2.0)]
HAND_KEYS = [(0.0, 6.0), (0.12, 0.0), (0.2, 10.0), (0.29, 52.0), (0.37, 30.0), (0.42, 12.0)]
FAN_KEYS = [(0.0, 1.0), (0.18, 1.0), (0.27, 0.45), (0.37, 0.55), (0.43, 0.9)]


def fly_wings(t):
    """The wing channels of the flap at time t (on the fly loop)."""
    return dict(spread=1.0, flap=loop_curve(t, FLAP_KEYS, FLY), sweep=loop_curve(t, SWEEP_KEYS, FLY),
                twist=loop_curve(t, TWIST_KEYS, FLY), hand=loop_curve(t, HAND_KEYS, FLY),
                fan=loop_curve(t, FAN_KEYS, FLY))


def fly_bob(t):
    """The body's rise and fall with each beat (it rises as the wings push down)."""
    return 0.45 * math.cos(2.0 * math.pi * (t - 0.21) / FLY)


def fly_chan(t):
    c = fly_wings(t)
    c.update(root_y=FLY_LIFT + fly_bob(t), plant=0.0, body_up=BODY_LEVEL + 6.0 + 2.0 * math.cos(2 * math.pi * (t - 0.1) / FLY),
             head_up=-2.0, leg_fwd=-72.0, foot_up=-35.0, tail_fan=0.3, tail_up=2.0)
    return c


def flex_post(gain=0.06, freq=7.0, zeta=0.45):
    """The primaries flex behind the wing (tips up on the downstroke), the tail and hackles lag the body's bob."""

    def post(a, dt, loop):
        v = deriv(a["flap"], dt, loop)
        a["flex"] = a["flex"] + spring_track(np.clip(-v * gain, -18.0, 18.0), dt, freq, zeta, loop)
        bob = deriv(a["root_y"] - a["crouch"], dt, loop)
        a["tail_up"] = a["tail_up"] + spring_track(np.clip(-bob * 1.6, -14.0, 14.0), dt, 4.5, 0.35, loop)
        a["ruff"] = a["ruff"] + spring_track(np.clip(-bob * 1.2, -10.0, 10.0), dt, 6.0, 0.3, loop)
        # the steadied head lags a hair behind the body's own pitch (a stiff spring)
        bp = a["body_up"]
        a["head_up"] = a["head_up"] + (spring_track(bp, dt, 5.0, 0.7, loop) - bp) * 0.35
    return post


def fly():
    return Spec("fly", FLY, True, fly_chan, flex_post(), flying=True)


# ---- glide

GLIDE = 1.2


def glide_chan(t):
    u = t / GLIDE
    beat = bump(t, 0.58, 0.66, 0.78, 0.92)
    flapk = loop_curve(t, [(0.0, 10.0), (0.55, 11.0), (0.64, 40.0), (0.74, -26.0), (0.84, 6.0), (0.95, 12.0)], GLIDE)
    return dict(spread=1.0, flap=flapk + 2.0 * wave(t, GLIDE, 0.1), sweep=-4.0 + 6.0 * beat, twist=4.0 + 3.0 * wave(t, GLIDE),
                hand=8.0 + 22.0 * bump(t, 0.7, 0.76, 0.8, 0.88), fan=1.0 - 0.4 * bump(t, 0.7, 0.76, 0.8, 0.88),
                root_y=FLY_LIFT + 0.25 * wave(t, GLIDE, 0.6) + 0.3 * beat, plant=0.0,
                body_up=BODY_LEVEL + 3.0 + 1.5 * wave(t, GLIDE, 0.3), body_bank=5.0 * wave(t, GLIDE),
                body_left=2.0 * wave(t, GLIDE, 0.25), tail_fan=0.75 + 0.15 * wave(t, GLIDE, 0.5),
                tail_left=-7.0 * wave(t, GLIDE, 0.05), tail_roll=6.0 * wave(t, GLIDE, 0.05), tail_up=2.0,
                head_left=loop_curve(t, [(0.0, 0.0), (0.3, 14.0), (0.62, 4.0), (0.95, -12.0)], GLIDE),
                head_up=-3.0, leg_fwd=-72.0, foot_up=-35.0)


def glide():
    return Spec("glide", GLIDE, True, glide_chan, flex_post(gain=0.05), flying=True)


# ---- dive

DIVE = 0.6


def dive_chan(t):
    shake = math.sin(2.0 * math.pi * 6.0 * t / DIVE)
    return dict(spread=0.62, flap=-4.0 + 3.0 * shake, sweep=-46.0 + 2.0 * math.sin(2.0 * math.pi * 3.0 * t / DIVE),
                twist=-6.0, hand=74.0 + 3.0 * shake, fan=0.1, root_y=FLY_LIFT + 1.0, plant=0.0,
                body_up=BODY_LEVEL - 34.0 + 1.0 * math.sin(2.0 * math.pi * 2.0 * t / DIVE), steady=0.0, head_up=2.0,
                body_bank=2.0 * math.sin(2.0 * math.pi * t / DIVE), tail_fan=0.0,
                tail_up=6.0 + 2.5 * math.sin(2.0 * math.pi * 6.0 * t / DIVE + 1.0),
                tail_left=1.5 * math.sin(2.0 * math.pi * 3.0 * t / DIVE), ruff=-6.0 + 3.0 * shake,
                leg_fwd=-80.0, foot_up=-40.0)


def dive():
    return Spec("dive", DIVE, True, dive_chan, None, flying=True)


# ---- hop

HOP = 0.5


def hop_chan(t):
    air = bump(t, 0.125, 0.165, 0.35, 0.39)               # the feet off the ground
    lift = 0.0
    if 0.13 < t < 0.39:
        u = (t - 0.13) / 0.26
        lift = 2.4 * 4.0 * u * (1.0 - u)                  # a hop's arc
    crouch = loop_curve(t, [(0.0, 0.2), (0.07, 0.55), (0.125, 0.0), (0.39, 0.0), (0.44, 0.6), (0.475, 0.35)], HOP)
    crouch *= 1.0 - air
    return dict(root_y=lift, crouch=max(0.0, crouch), plant=1.0 - air,
                leg_fwd=curve(t, [(0.12, 0.0), (0.2, -26.0), (0.3, -6.0), (0.37, 18.0), (0.41, 0.0)]),
                foot_up=curve(t, [(0.12, 0.0), (0.2, -30.0), (0.33, 10.0), (0.4, 0.0)]),
                body_up=loop_curve(t, [(0.0, -2.0), (0.09, -9.0), (0.2, -3.0), (0.33, 2.0), (0.42, 4.0)], HOP),
                wl_roll=18.0 * air, wr_roll=18.0 * air,
                tail_up=loop_curve(t, [(0.0, 2.0), (0.1, -8.0), (0.25, 0.0), (0.4, 14.0), (0.46, 6.0)], HOP),
                head_up=loop_curve(t, [(0.0, 0.0), (0.12, 2.0), (0.4, -4.0)], HOP))


def hop_post(a, dt, loop):
    bob = deriv(a["root_y"] - a["crouch"], dt, loop)
    a["tail_up"] = a["tail_up"] + spring_track(np.clip(-bob * 0.9, -12.0, 12.0), dt, 5.0, 0.35, loop)
    a["ruff"] = a["ruff"] + spring_track(np.clip(-bob * 1.5, -14.0, 14.0), dt, 6.5, 0.3, loop)


def hop():
    return Spec("hop", HOP, True, hop_chan, hop_post)


# ---- idle

IDLE = 3.0
# the head's looks: (when it snaps there, degrees to its left), (when, degrees up), (when, the cock of its head)
LOOK_LEFT = [(0.0, 0.0), (0.3, 26.0), (0.72, -16.0, 0.12), (1.02, 8.0), (1.5, 80.0, 0.2), (2.26, -6.0, 0.18),
             (2.55, 18.0), (2.86, 0.0)]
LOOK_UP = [(0.0, 0.0), (0.3, 4.0), (0.72, -6.0, 0.12), (1.02, 2.0), (1.5, -20.0, 0.2), (2.26, 2.0, 0.18), (2.55, 8.0),
           (2.86, 0.0)]
LOOK_ROLL = [(0.0, 0.0), (0.3, -10.0), (0.72, 6.0, 0.12), (1.02, 0.0), (1.5, 14.0, 0.2), (2.26, 0.0, 0.18),
             (2.55, 26.0, 0.12), (2.86, 0.0)]


def idle_chan(t):
    preen = bump(t, 1.5, 1.7, 2.12, 2.3)
    nibble = preen * math.sin(2.0 * math.pi * (t - 1.7) / 0.13) * bump(t, 1.7, 1.75, 2.08, 2.14)
    ruffle = bump(t, 1.02, 1.08, 1.3, 1.45)
    shiver = ruffle * math.sin(2.0 * math.pi * t * 14.0) * (1.0 - ramp(t, 1.15, 1.45))
    hop1 = bump(t, 0.42, 0.45, 0.57, 0.6)
    hop2 = bump(t, 2.42, 2.45, 2.57, 2.6)
    lift = 0.0
    for t0 in (0.43, 2.43):
        if t0 < t < t0 + 0.16:
            u = (t - t0) / 0.16
            lift = 1.3 * 4.0 * u * (1.0 - u)
    crouch = (0.35 * (bump(t, 0.28, 0.35, 0.36, 0.43) + bump(t, 0.59, 0.66, 0.67, 0.78) + bump(t, 2.28, 2.35, 2.36, 2.43)
                      + bump(t, 2.59, 2.66, 2.67, 2.78)) + 0.12 * ruffle)
    turned = 24.0 * (ramp(t, 0.43, 0.59) - ramp(t, 2.43, 2.59))
    return dict(
        root_y=lift, root_left=turned, crouch=crouch, plant=1.0 - 0.85 * max(hop1, hop2),
        leg_fwd=-10.0 * max(hop1, hop2), foot_up=-12.0 * max(hop1, hop2),
        body_up=0.8 * wave(t, 1.5) - 3.0 * preen + 1.5 * shiver,
        body_bank=2.5 * shiver - 2.0 * preen, body_left=-10.0 * preen,
        head_left=snaps(t, IDLE, LOOK_LEFT) + 6.0 * nibble, head_up=snaps(t, IDLE, LOOK_UP) + 5.0 * nibble,
        head_roll=snaps(t, IDLE, LOOK_ROLL), beak=10.0 * max(0.0, nibble),
        wl_roll=10.0 * preen + 7.0 * ruffle + 3.0 * shiver + 12.0 * max(hop1, hop2),
        wr_roll=7.0 * ruffle + 3.0 * shiver + 12.0 * max(hop1, hop2),
        ruff=18.0 * ruffle + 4.0 * shiver + 16.0 * preen, tail_fan=0.55 * ruffle,
        tail_up=14.0 * bump(t, 0.8, 0.84, 0.86, 0.95) + 10.0 * bump(t, 2.0, 2.04, 2.06, 2.15) + 3.0 * shiver,
        tail_left=4.0 * shiver)


def idle_post(a, dt, loop):
    bob = deriv(a["root_y"] - a["crouch"], dt, loop)
    a["tail_up"] = spring_track(a["tail_up"] + np.clip(-bob * 0.7, -10.0, 10.0), dt, 5.5, 0.32, loop)
    a["ruff"] = spring_track(a["ruff"], dt, 6.0, 0.35, loop)


def idle():
    return Spec("idle", IDLE, True, idle_chan, idle_post)


# ---- takeoff: a crouch, a spring, two big wingbeats, into the fly loop (it ends at the fly loop's start)

RAISE = 0.15                 # the wings opened and raised over the crouch
TAKEOFF = RAISE + FLY        # then one whole beat: it ends where fly begins


def takeoff_chan(t):
    up = ramp(t, 0.0, RAISE)
    w = fly_wings(max(0.0, t - RAISE))
    first = bump(t, RAISE, RAISE + 0.06, RAISE + 0.14, RAISE + 0.2)                       # the first beat, deeper
    # (the wings rise straight into the beat's top: one smooth opening, the hand unfolding after the arm)
    flap = w["flap"] - 10.0 * first if t >= RAISE else 62.0
    spread = clamp01(t / RAISE)
    leave = ramp(t, RAISE + 0.05, RAISE + 0.22)                                  # its feet leave the ground
    rise = ramp(t, RAISE, TAKEOFF)
    fy = fly_chan(max(0.0, t - RAISE))
    return dict(
        spread=spread, flap=flap, sweep=w["sweep"] * up, twist=w["twist"] * up, hand=w["hand"] * up,
        fan=w["fan"] * up + (1.0 - up) * 0.3, crouch=0.6 * bump(t, 0.0, 0.09, 0.11, RAISE + 0.06),
        plant=1.0 - leave, root_y=rise * fy["root_y"] + 0.6 * bump(t, RAISE + 0.04, RAISE + 0.15, RAISE + 0.2, RAISE + 0.35),
        body_up=curve(t, [(0.0, 0.0), (0.12, -10.0), (RAISE + 0.1, 2.0), (RAISE + 0.22, BODY_LEVEL + 12.0), (TAKEOFF, fy["body_up"])]),
        leg_fwd=-72.0 * ramp(t, RAISE + 0.08, RAISE + 0.32), foot_up=-35.0 * ramp(t, RAISE + 0.08, RAISE + 0.32),
        tail_fan=0.6 * bump(t, 0.0, 0.08, RAISE + 0.15, RAISE + 0.3) + 0.3 * ramp(t, RAISE + 0.2, TAKEOFF),
        tail_up=curve(t, [(0.0, 0.0), (0.1, -10.0), (RAISE + 0.1, 6.0), (TAKEOFF, fy["tail_up"])]),
        head_up=curve(t, [(0.0, 0.0), (RAISE, 4.0), (TAKEOFF, fy["head_up"])]))


def takeoff():
    return Spec("takeoff", TAKEOFF, False, takeoff_chan, flex_post())


# ---- land: from the glide, flare, touch down, fold (it ends in idle's first pose)

LAND = 0.46
TOUCH = 0.2


def land_chan(t):
    g = glide_chan(0.0)
    fold = clamp01((t - 0.21) / 0.21)       # (linear: the wing's own easing is in wing_turn)
    flare = bump(t, 0.0, 0.1, 0.2, 0.32)
    beat = curve(t, [(0.0, g["flap"]), (0.08, 34.0), (0.15, 46.0), (0.21, -6.0), (0.27, 22.0), (0.33, 10.0)])
    down = smooth(t / TOUCH)
    return dict(
        spread=1.0 - fold, flap=beat * (1.0 - fold), sweep=curve(t, [(0.0, g["sweep"]), (0.12, 26.0), (0.26, 10.0)]),
        twist=curve(t, [(0.0, g["twist"]), (0.12, 34.0), (0.24, 8.0)]), hand=curve(t, [(0.0, g["hand"]), (0.14, 4.0),
                                                                                       (0.26, 26.0)]),
        fan=1.0 - 0.6 * fold, wl_roll=7.0 * bump(t, 0.38, 0.41, 0.42, 0.46), wr_roll=7.0 * bump(t, 0.39, 0.42, 0.43, 0.46),
        root_y=g["root_y"] * (1.0 - down), plant=ramp(t, TOUCH - 0.03, TOUCH + 0.02),
        crouch=0.65 * bump(t, TOUCH, TOUCH + 0.06, TOUCH + 0.09, 0.42),
        leg_fwd=curve(t, [(0.0, -72.0), (0.1, 30.0), (TOUCH - 0.03, 6.0), (TOUCH, 0.0)]),
        foot_up=curve(t, [(0.0, -35.0), (0.11, 20.0), (TOUCH - 0.03, 0.0)]),
        body_up=curve(t, [(0.0, g["body_up"]), (0.12, 14.0), (TOUCH, 8.0), (0.28, -6.0), (LAND, 0.0)]),
        tail_fan=curve(t, [(0.0, g["tail_fan"]), (0.12, 1.0), (0.3, 0.4), (LAND, 0.0)]),
        tail_up=curve(t, [(0.0, 2.0), (0.12, -18.0), (TOUCH + 0.05, 16.0), (0.36, -2.0), (LAND, 0.0)]),
        head_up=curve(t, [(0.0, g["head_up"]), (0.12, -8.0), (TOUCH + 0.05, -6.0), (LAND, 0.0)]),
        head_left=g["head_left"] * (1.0 - ramp(t, 0.0, 0.2)), steady=1.0)


def land():
    return Spec("land", LAND, False, land_chan, flex_post())


# ---- peck: rears back, stabs (the blow at HIT), a wingbeat behind it and its talons forward; back to idle's pose

PECK = 0.45


def peck_chan(t):
    rear = bump(t, 0.0, 0.13, 0.15, 0.2)
    stab = bump(t, 0.15, HIT, 0.29, 0.43)
    wings = bump(t, 0.0, 0.14, 0.3, 0.45)
    return dict(
        body_up=curve(t, [(0.0, 0.0), (0.13, 8.0), (HIT, -18.0), (0.32, -14.0), (PECK, 0.0)]),
        head_up=curve(t, [(0.0, 0.0), (0.13, 26.0), (HIT, -30.0), (0.3, -26.0), (PECK, 0.0)]),
        beak=curve(t, [(0.0, 0.0), (0.1, 6.0), (0.2, 30.0), (HIT, 0.0), (PECK, 0.0)]),
        crouch=0.35 * stab + 0.15 * rear,
        wl_roll=curve(t, [(0.0, 0.0), (0.13, 42.0), (HIT, 24.0), (0.33, 30.0), (PECK, 0.0)]),
        wr_roll=curve(t, [(0.0, 0.0), (0.14, 40.0), (HIT, 22.0), (0.34, 28.0), (PECK, 0.0)]),
        spread=0.18 * wings,
        ruff=22.0 * stab + 8.0 * rear, tail_fan=0.7 * wings,
        tail_up=curve(t, [(0.0, 0.0), (0.13, 6.0), (HIT, 18.0), (0.34, 6.0), (PECK, 0.0)]))


def peck():
    return Spec("peck", PECK, False, peck_chan, flex_post(), cues={"hit": HIT})


# ---- death: a jolt, a tumble onto its back, a wing out (the floor fit keeps every part above the ground)

DEATH = 0.8


def death_chan(t):
    jolt = bump(t, 0.0, 0.14, 0.16, 0.3)
    over = ramp(t, 0.08, 0.5)
    twitch = bump(t, 0.6, 0.63, 0.65, 0.72)
    return dict(
        root_roll=168.0 * over, root_left=18.0 * over, root_x=-2.5 * over,
        root_y=1.6 * bump(t, 0.06, 0.24, 0.3, 0.5), plant=1.0 - ramp(t, 0.02, 0.2),
        body_up=12.0 * jolt + (BODY_LEVEL - 6.0) * over, head_up=30.0 * jolt - 10.0 * over, head_left=-48.0 * over,
        head_roll=-30.0 * over, steady=1.0 - ramp(t, 0.0, 0.3), beak=26.0 * jolt + 16.0 * over,
        ruff=24.0 * jolt + 10.0 * over,
        spread=0.35 * jolt, dspread_l=0.85 * over, dflap_l=14.0 * over,
        wl_roll=26.0 * jolt, wr_roll=20.0 * jolt * (1.0 - over),
        hand=20.0 * over, fan=0.9 * over,
        leg_fwd=40.0 * over + 14.0 * twitch, foot_up=20.0 * over - 18.0 * twitch,
        tail_fan=0.4 * over, tail_up=-10.0 * over)


def death():
    return Spec("death", DEATH, False, death_chan, None, hold=True)


def specs():
    # (dive and death were removed, the user, November 28, 2026: "remove the dive and death animation, it's just a
    # regular crow, make it have a regular Minecraft death": it dives in its glide and dies the vanilla way)
    return [idle(), hop(), takeoff(), fly(), glide(), peck(), land()]
