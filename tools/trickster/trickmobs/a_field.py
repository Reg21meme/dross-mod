"""
The Lord of the Flock's Field of Scarecrows (animation.trickster.*), with his scythe:

  rest  (loop 3.0)  the scarecrow's rest: arms out straight along an unseen crossbar, his scythe floating upright
                    beside him, barely drifting; the head lolled to its own left, the hem hanging,
                    the faintest sway as the pole creaks round, the crows (on the clones) quiet and preening
  sink  (once 0.9)  a breath in (it lifts a little, sleeves spreading, the scythe raised), then it screws itself down
                    into the ground: one turn round as it plunges, the coat folding in on itself, the sleeves and the
                    scythe dragged up over it last, the rags streaming upwards (gone 0.85: all of it under the ground)
  rise  (once 1.0)  out of the ground the other way round: the scythe's blade first, unscrewing upwards, the coat
                    unfolding with a little overshoot, the head snapping up last, the sleeves swinging down into its
                    guard; it ends on idle's first pose
  pop   (once 0.5)  a clone struck: a jolt, then it crumples inward, twisting, scythe and all, swells for an instant and
                    bursts (pop 0.35: the game removes it then; it's gone just after)

Every once-animation starts at idle's first pose (rise ends there).
"""
import math

import numpy as np

from . import a_move, crowlife, scythe as SC, tkit
from .a_move import copy, curl, fingers, grip_fingers, sleeve
from .tkit import Pose, Wind, curve, lean, ring

REST_T = 3.0
SINK_T = 0.9
RISE_T = 1.0
POP_T = 0.5
SINK_CUES = dict(gone=0.85)
POP_CUES = dict(pop=0.35)

UNDER = -128.0          # units the root goes down: everything of it (the scythe's blade too) under the ground
FOLD_XZ = 0.55          # how far the coat folds in on itself, down there (its width)
FOLD_Y = 0.78


def _scale(p, bone, sx, sy, sz):
    g = p.get3(bone)[2]
    g[0] *= sx
    g[1] *= sy
    g[2] *= sz


# ---------------------------------------------------------------- rest


REST_SCYTHE_OUT = np.array([-12.0, 2.0, -4.0])   # (Bedrock units, the model's frame) further out than idle's hover
REST_SEED = 4            # (the perched crows' own clocks in the rest)
REST_UP = tkit.unit(np.array([-0.05, 1.0, -0.12]))        # the scythe held upright at the end of the right arm
REST_BLADE = tkit.unit(np.array([0.30, -0.05, -0.95]))


def rest_pose(rig, t):
    L = REST_T
    w = 2.0 * math.pi * t / L
    p = Pose()
    # the faintest sway: hanging as if on its pole, which creaks round a little
    p.pos("float", 0.0, -0.9 + 0.3 * math.sin(w + 0.4), 0.0)
    lean(p, "float", fwd=0.4 * math.sin(w + 1.1), left=0.5 * math.sin(w + 1.6), turn_left=1.6 * math.sin(w + 0.3))
    lean(p, "body", fwd=3.5)
    p.pos("body", 0.0, -0.4, 0.0)
    # its head lolled to its own left, bowed, the hat tipped with it; the face stays lit (it isn't dormant)
    lean(p, "head", fwd=11.0, left=14.0 + 0.7 * math.sin(w + 2.2), turn_left=5.0 + 0.8 * math.sin(w + 0.9))
    lean(p, "hat", left=2.0)
    # both arms out straight along the crossbar; the left hand limp, the right one holding the scythe upright
    sleeve(rig, p, "l", a_move.ARM_OUT, a_move.FORE_OUT)
    lean(p, "hand_l", left=-26.0)
    fingers(rig, p, "l", t, amp=2.0, base=32.0, period=L)
    sleeve(rig, p, "r", a_move.ARM_OUT, a_move.FORE_OUT)
    lean(p, "hand_r", left=26.0 + 0.6 * math.sin(w + 2.0))
    fingers(rig, p, "r", t, amp=2.0, base=32.0, period=L)
    # its scythe floating beside it, out past the fingertips of its outstretched right sleeve (a clear gap between: he
    # isn't holding it), barely drifting
    at, S, B = a_move.hover(t, L, 0.45)
    SC.place(rig, p, at + REST_SCYTHE_OUT, S, B)
    return p


REST_WIND = Wind(base=(0.06, 0.0, 0.05), gust=0.12, cycles=1, period=REST_T, seed=11, up=0.2)
REST_SPRINGS = {f"mist_l{k}_{j}": dict(g=0.5, freq=2.2) for k in range(4) for j in "ab"}
REST_SPRINGS.update({"fore": dict(g=0.0), "hand": dict(g=0.25)})


def rest(rig):
    return tkit.record(rig, "rest", REST_T, lambda t: rest_pose(rig, t), loop=True, wind=REST_WIND,
                       overrides=REST_SPRINGS, crows=crowlife.Life("calm", react=0.6, seed=REST_SEED))


# ---------------------------------------------------------------- the folded pose under the ground (sink's end)


ARMS_UP = tkit.unit(np.array([0.98, 0.10, 0.06]))         # the sleeves spread out as it goes down, the cuffs
FORE_UP = tkit.unit(np.array([0.78, 0.62, -0.04]))        # reaching up out of it (clear of the shoulders' crows)
SCYTHE_UP = tkit.unit(np.array([-0.08, 1.0, 0.02]))
SCYTHE_UP_BLADE = tkit.unit(np.array([0.25, 0.0, -0.97]))


def _arms_up(rig, p, k, t, period):
    """The sleeves raised up and out over the coat by k (0 idle's, 1 dragged up); the scythe up over it."""
    I = a_move.copy(p)
    U = Pose()
    for side in ("l", "r"):
        sleeve(rig, U, side, ARMS_UP, FORE_UP)
    for b in ("arm_l", "arm_r", "fore_l", "fore_r"):
        q = a_move.blend(I, U, k, [b])
        p[b] = q[b]
    lean(p, "hand_l", fwd=-10.0 * k)
    lean(p, "hand_r", left=10.0 * k)


def _ride_scythe(rig, p, base, t, period=None):
    """The floating scythe (a_move.hover at time t, as in idle) carried with his body: as if it hung from the float
    bone (its sink, spin and fold) rather than from his hand, so it goes into the ground with him and comes back out
    with him, never swinging with his sleeve."""
    period = period or a_move.IDLE_T
    at, S, B = a_move.hover(t % period, period)
    D = tkit.world(rig.m, p, "float") @ np.linalg.inv(tkit.world(rig.m, base, "float"))
    g = lambda v: np.array([-v[0], v[1], v[2]], dtype=float)      # noqa: E731
    at2 = g((D @ np.append(g(at) / 16.0, 1.0))[:3]) * 16.0
    R = D[:3, :3]
    S2 = g(R @ g(S))
    B2 = g(R @ g(B))
    n = float(np.linalg.norm(S2))
    SC.place(rig, p, at2, S2 / n, B2 / max(float(np.linalg.norm(B2)), 1e-9))


def _hold_scythe(rig, p, base, t, held, up):
    """The scythe between floating (held 0: a_move.hover at time t, riding with his body) and in his right hand (held
    1), turned from its hover's way towards straight up by `up`; the right fingers closing round it as he holds it."""
    if held < 1.0:
        F = copy(p)
        _ride_scythe(rig, F, base, t)
    if held > 0.0:
        H = copy(p)
        at, S0, B0 = a_move.hover(t % a_move.IDLE_T)
        k = min(max(up, 0.0), 1.0)
        S = tkit.unit(S0 + (SCYTHE_UP - S0) * k)
        B = tkit.unit(B0 + (SCYTHE_UP_BLADE - B0) * k)
        # (turned with his body: he spins round as he sinks and rises, and it turns with him in his hand)
        R = (tkit.world(rig.m, p, "float") @ np.linalg.inv(tkit.world(rig.m, base, "float")))[:3, :3]
        g = lambda v: np.array([-v[0], v[1], v[2]], dtype=float)      # noqa: E731
        S = tkit.unit(g(R @ g(S)))
        B = tkit.unit(g(R @ g(B)))
        SC.hold(rig, H, S, B)
    if held <= 0.0:
        p["scythe"] = F["scythe"]
    elif held >= 1.0:
        p["scythe"] = H["scythe"]
    else:
        p["scythe"] = a_move.blend(F, H, held, ["scythe"])["scythe"]
    g = tkit.smooth(held)               # (the fingers open quickly as he lets go)
    for k_ in range(4):
        curl(rig, p, f"mist_r{k_}_a", 0.75 * a_move.GRIP_CURL * g)
        curl(rig, p, f"mist_r{k_}_b", (a_move.GRIP_CURL + 10.0) * g)


def _alt(e):
    """The other set of Bedrock angles for the same turn."""
    return [e[0] - 180.0, -e[1] - 180.0, e[2] + 180.0]


def _nearest(e, prev):
    """Of the angle sets for the turn e (both sets, any whole turns added), the one nearest prev."""
    best = None
    for c in (list(e), _alt(e)):
        c = [c[i] + 360.0 * round((prev[i] - c[i]) / 360.0) for i in range(3)]
        d = sum(abs(c[i] - prev[i]) for i in range(3))
        if best is None or d < best[0]:
            best = (d, c)
    return best[1]


def _continuous(frame0, length, bones=("scythe",), backward=False):
    """frame0's poses worked out once on the springs' time grid (tkit.simulate's), each of `bones`' angles kept
    continuous from frame to frame: forward from the first (it starts as idle writes it) or backward from the last (it
    ends as idle writes it), so nothing is written a turn away and no key pair flips between angle sets."""
    n = int(round(length / tkit.STEP)) * int(round(tkit.STEP / tkit.SIM))
    dt = length / n
    poses = {}
    order = range(n, -1, -1) if backward else range(0, n + 1)
    prev = {}
    for i in order:
        q = frame0(i * dt)
        for b in bones:
            if b in q:
                r = q[b][0]
                if b in prev:
                    q[b][0] = _nearest(r, prev[b])
                prev[b] = list(q[b][0])
        poses[i] = q

    def frame(t):
        i = int(round(t / dt))
        if 0 <= i <= n and abs(i * dt - t) < 1e-6:
            return copy(poses[i])
        return frame0(t)
    return frame


# ---------------------------------------------------------------- sink


def sink(rig):
    T = SINK_T
    base = a_move.idle_pose(rig, 0.0)

    def frame(t):
        p = copy(base)
        # the breath in: up a little, then the plunge (gathering speed, still going when it's gone)
        lift = curve(t, [(0.0, 0.0), (0.16, 2.4), (0.24, 2.2), (0.42, 0.0)])
        drop = curve(t, [(0.0, 0.0), (0.22, 0.0), (0.84, UNDER + 6.0, "hit"), (0.9, UNDER)])
        p.pos("float", 0.0, lift, 0.0)
        p.pos("root", 0.0, drop, 0.0)
        # one turn round as it screws itself down
        spin = curve(t, [(0.0, 0.0), (0.2, 0.0), (0.88, 345.0, "hit"), (0.9, 360.0)])
        p.rot("root", 0.0, -spin, 0.0)
        # the coat folding in on itself (narrower, shorter), after a little swell as it breathes in
        swell = curve(t, [(0.0, 1.0), (0.17, 1.05), (0.26, 1.04), (0.8, FOLD_XZ, "hit"), (0.9, FOLD_XZ - 0.02)])
        sy = curve(t, [(0.0, 1.0), (0.2, 1.02), (0.8, FOLD_Y, "hit"), (0.9, FOLD_Y - 0.01)])
        _scale(p, "float", swell, sy, swell)
        # leaning back as it lifts, then tipping in as it goes
        lean(p, "float", fwd=curve(t, [(0.0, 0.0), (0.16, -5.0), (0.3, -4.0), (0.7, 6.0), (0.9, 8.0)]))
        lean(p, "head", fwd=curve(t, [(0.0, 0.0), (0.14, -12.0), (0.3, -10.0), (0.6, 8.0), (0.9, 12.0)]),
             left=ring(t, 0.1, 3.0, 4.0, 3.0))
        # the sleeves spread and rise, dragged up over it as it plunges; the scythe raised straight up, last to go
        up = curve(t, [(0.0, 0.0), (0.18, 0.35), (0.3, 0.42), (0.62, 1.0), (0.9, 1.04)])
        _arms_up(rig, p, up, t, T)
        fingers(rig, p, "l", t, amp=3.0, base=-20.0 * up, period=T)
        # the scythe: floating as in idle, snatched out of the air into his right hand as he breathes in (the user:
        # "when he rises and falls he needs to hold" it), then raised straight up in his grip as he plunges, the last
        # of him to go under
        held = curve(t, [(0.0, 0.0), (0.04, 0.0), (0.19, 1.0)])
        _hold_scythe(rig, p, base, t, held, up)
        return p

    wind = Wind(base=lambda t: (0.0, 0.45 * tkit.smooth((t - 0.3) / 0.3), 0.0), gust=0.15, cycles=1, period=T,
                seed=13, up=0.3)
    return tkit.record(rig, "sink", T, _continuous(frame, T), loop=False, start="idle", wind=wind,
                       # (no crows: they burst off him at the laugh before he sinks; the game hides his empty perches)
                       crows=crowlife.Life("alert", events=[("hide", 0.0)]),
                       meta=dict(SINK_CUES, hits=[0.42, 0.8, 0.84, 0.88]))


def _scythe_up(rig, p, k):
    """The scythe turned from its hold towards straight up (k 0..1, by the shortest turn)."""
    if k <= 1e-6:
        return
    # (where the scythe points now, its idle rocking and all, turned towards straight up)
    Sc, Bc = _scythe_dirs(rig, p)
    S = tkit.unit(Sc + (SCYTHE_UP - Sc) * min(k, 1.0))
    B = tkit.unit(Bc + (SCYTHE_UP_BLADE - Bc) * min(k, 1.0))
    SC.hold(rig, p, S, B)


def _scythe_dirs(rig, p):
    """(snath, blade) directions (Bedrock, the model's frame) the scythe has on pose p now."""
    M = tkit.world(rig.m, p, "scythe")[:3, :3]
    S = SC._gk(M @ SC._gk(SC.SNATH))
    B = SC._gk(M @ SC._gk(SC.BLADE))
    return S, B


# ---------------------------------------------------------------- rise


def rise(rig):
    T = RISE_T

    base = a_move.idle_pose(rig, 0.0)

    def frame(t):
        I = a_move.idle_pose(rig, (t - T) % a_move.IDLE_T)
        p = copy(I)
        # out of the ground, fast, a little past its hover, back down onto it
        h = curve(t, [(0.0, UNDER), (0.1, UNDER + 14.0), (0.5, 2.2), (0.66, 2.6), (0.84, -0.3), (1.0, 0.0)])
        p.pos("root", 0.0, h, 0.0)
        # unscrewing: one turn the other way, slowing
        spin = curve(t, [(0.0, 0.0), (0.6, 360.0)])
        p.rot("root", 0.0, spin, 0.0)
        # the coat unfolding, a little past its size, back
        k = curve(t, [(0.0, 0.0), (0.12, 0.05), (0.52, 1.07), (0.72, 0.97), (0.9, 1.0)])
        sx = FOLD_XZ + (1.0 - FOLD_XZ) * k
        sy = FOLD_Y + (1.0 - FOLD_Y) * min(k, 1.04)
        _scale(p, "float", sx, sy, sx)
        # the head bowed as it comes up, snapping up to look about once it's out
        hd = curve(t, [(0.0, 1.0), (0.42, 1.0), (0.6, -0.25), (0.72, 0.05), (0.85, 0.0)])
        lean(p, "head", fwd=12.0 * hd)
        lean(p, "float", fwd=curve(t, [(0.0, 6.0), (0.4, 4.0), (0.62, -3.0), (0.8, 0.5), (1.0, 0.0)]))
        # the sleeves come down from over it into the guard, the scythe from straight up into it
        up = curve(t, [(0.0, 1.0), (0.38, 0.95), (0.74, -0.06), (0.88, 0.02), (1.0, 0.0)])
        _arms_up(rig, p, up, t, T)
        fingers(rig, p, "l", t, amp=0.0, base=-20.0 * up, period=T)
        # the scythe: held straight up as he comes out of the ground (its blade first), turned down into his guard as
        # his sleeve comes down, then let go: it floats off his hand into its hover as his sleeve drops to his side
        held = curve(t, [(0.0, 1.0), (0.6, 1.0), (0.86, 0.0)])
        _hold_scythe(rig, p, base, t - T, held, up)
        # (the last moments: idle itself, so the game's blend into it is seamless)
        wi = tkit.smooth((t - 0.86) / 0.14)
        if wi > 0:
            p = a_move.blend(p, I, wi)
        return p

    wind = Wind(base=lambda t: (0.0, -0.5 * (1.0 - tkit.smooth((t - 0.2) / 0.4)), 0.0), gust=0.12, cycles=1,
                period=T, seed=17, up=0.3)
    # (the lantern damped so it doesn't swing into the skirt as the sleeve comes down; the tails given room as the
    # coat unfolds)
    springs = {"lantern_chain": dict(zeta=0.55), "lantern": dict(zeta=0.6),
               "tail_front": dict(limit=75.0), "tail_side": dict(limit=75.0), "tail_back": dict(limit=75.0)}
    return tkit.record(rig, "rise", T, _continuous(frame, T, backward=True), loop=False, start="sink", end="idle",
                       settle=0.3, wind=wind,
                       overrides=springs,
                       # (no crows yet: the flock lands on the clones after they've risen; the game hides the perches)
                       crows=crowlife.Life("alert", events=[("hide", 0.0), ("neutral", 0.0, 0.1)]))


# ---------------------------------------------------------------- pop


def pop(rig):
    T = POP_T
    base = a_move.idle_pose(rig, 0.0)
    P = POP_CUES["pop"]

    def frame(t):
        p = copy(base)
        # struck: a jolt back...
        j = curve(t, [(0.0, 0.0), (0.05, 1.0, "hit"), (0.12, 0.7), (0.3, 0.4)])
        lean(p, "float", fwd=-8.0 * j, left=3.0 * j)
        p.pos("float", 0.0, 0.6 * j, 0.8 * j)
        lean(p, "head", fwd=-12.0 * j, turn_left=-8.0 * j)
        # ...then it crumples inward, twisting, sagging, its sleeves going limp; a swell, and it bursts
        c = curve(t, [(0.0, 0.0), (0.07, 0.0), (0.3, 1.0), (0.33, 1.02)])
        burst = curve(t, [(0.0, 0.0), (0.29, 0.0), (P - 0.01, 1.0, "hit"), (P + 0.05, 0.0)])
        # (not quite nothing: the audit reads a speck where it finds nothing at all; the game has removed it by then)
        gone = curve(t, [(0.0, 1.0), (P, 1.0), (P + 0.05, 0.012)])
        sx = (1.0 - 0.42 * c + 0.16 * burst) * gone
        sy = (1.0 - 0.34 * c + 0.12 * burst) * gone
        _scale(p, "float", max(sx, 0.012), max(sy, 0.012), max(sx, 0.012))
        lean(p, "body", turn_left=38.0 * c, fwd=10.0 * c)
        lean(p, "head", fwd=22.0 * c, left=-14.0 * c)
        p.pos("float", 0.0, -3.0 * c, 0.0)
        for side, sg in (("l", 1.0), ("r", -1.0)):
            lean(p, f"arm_{side}", fwd=8.0 * c, left=-sg * 18.0 * c)
        for side in ("l", "r"):
            for k in range(4):
                curl(rig, p, f"mist_{side}{k}_b", 25.0 * c - 30.0 * burst)
        lean(p, "hat", fwd=6.0 * c)
        p.pos("hat", 0.0, 1.5 * j - 1.0 * c, 0.0)
        return p

    return tkit.record(rig, "pop", T, frame, loop=False, start="idle", wind=a_move.IDLE_WIND,
                       crows=crowlife.Life("alert", events=[("flap", 0.02, P, 1.0), ("neutral", 0.0, 0.3)]),
                       meta=dict(POP_CUES, hits=[0.05, P - 0.01, P + 0.05],
                                 # (after `pop` the game has removed it: what's left is a shrinking speck)
                                 allow=[(a, b, P, T) for a in AUDIT_GROUPS for b in AUDIT_GROUPS if a != b]))


AUDIT_GROUPS = ("coat", "head", "hat", "sleeve_l", "sleeve_r", "hand_l", "hand_r", "mist_l", "mist_r", "lantern",
                "cloth", "gourd", "scythe") + tuple(f"crow{i}" for i in range(16))

NAMES = ("sink", "rise", "rest", "pop")


def animations(rig):
    out = {}
    out["rest"] = rest(rig)
    out["sink"] = sink(rig)
    out["rise"] = rise(rig)
    out["pop"] = pop(rig)
    return {n: out[n] for n in NAMES}
