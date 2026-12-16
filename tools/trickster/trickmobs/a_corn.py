"""
The Lord of the Flock's corn (animation.trickster.*; BOSS_PLAN.md, round 2, M4 and M5):

  raise_corn  (once 1.6)  he sinks low and bows over the ground, his sleeves spread wide and low over it, fingers splayed
                          as if smoothing the soil; a breath, then he sweeps them up and out over his head as he rears
                          up, fingers clawing (corn 0.95: the corn bursts up), holds it a beat, grinning, and settles
                          back into his hover; his scythe drifts up out of his sleeve's way and back
  stalk       (loop 1.2)  his whole body far under the ground, gliding (idle's glide, sunk), only the top of his hat
                          over the corn (its top 3 blocks over his ground, CORN): the crown cutting along like a fin,
                          swept back, a little sway and bob
  stalk_out   (once 0.5)  from stalk's depth he bursts up out of the corn (out 0.16), unscrewing a turn, sleeves flung
                          up out of it, the scythe brandished, and drops into his hover, ending on idle's first pose:
                          the swipe's own start (the swipe snatches the scythe again at its own `snatch`)
  burst_out   (once 0.6)  sink's end (folded, fully under the ground) up into his hover, faster and harder than rise
                          (out 0.16), a lunge forward as he comes, ending on idle's first pose as stalk_out

No crows in the stalk, stalk_out or burst_out (they're hidden from the sink on, as in rise: the game hides his empty
perches); raise_corn's hop off his arms and come back.
"""
import math

import numpy as np

from . import a_field as AF, a_move, crowlife, scythe as SC, tkit
from .a_move import blend, copy, curl, fingers, sleeve
from .tkit import Wind, curve, lean, ring

RAISE_T = 1.6
STALK_T = 1.2
STALK_OUT_T = 0.5
BURST_T = 0.6
RAISE_CUES = dict(corn=0.95)
STALK_OUT_CUES = dict(out=0.16)
BURST_CUES = dict(out=0.16)

CORN = 48.0              # the corn's top over his ground (units: 3 blocks)
SHOW = 6.0               # how much of his hat's crown shows over it in the stalk
STALK_DEPTH = 50.5       # units the root goes down in the stalk: the hat's top (about 104.5 in the glide) at CORN + SHOW,
                         # everything else under the corn's top (his head's top, the highest of the rest, about 95)
STALK_HEAD = -12.0       # the head held back further than the glide's, the crown swept back like a fin


# ---------------------------------------------------------------- raise_corn


def _ldir(out, up, fwd):
    """A left sleeve direction (the model's frame): out to his left, up, forward (-z)."""
    return tkit.unit(np.array([out, up, -fwd]))


# the left sleeve's directions (a_move.sleeve mirrors them for the right): low in front of him, then spread wide and
# low, then swept up and out over his head
UP_LOW0, FO_LOW0 = _ldir(0.42, -0.70, 0.58), _ldir(0.30, -0.66, 0.70)
UP_LOW1, FO_LOW1 = _ldir(0.74, -0.64, 0.22), _ldir(0.66, -0.68, 0.32)
UP_HIGH, FO_HIGH = _ldir(0.56, 0.82, -0.10), _ldir(0.40, 0.91, -0.10)
SCYTHE_AWAY = np.array([-14.0, 16.0, -18.0])     # how far the floating scythe drifts out of his right sleeve's way


def _mixdir(a, b, k):
    return tkit.unit(a + (b - a) * k)


def raise_corn(rig):
    T = RAISE_T
    C = RAISE_CUES["corn"]
    base = a_move.idle_pose(rig, 0.0)
    # the sleeves: blended in from idle's, spread low (0..0.5), swept up (0.55..C), held, blended back out
    W = [(0.0, 0.0), (0.24, 1.0), (1.22, 1.0), (1.56, 0.0)]
    SPREAD = [(0.0, 0.0), (0.18, 0.0), (0.5, 1.0)]
    SWEEP = [(0.0, 0.0), (0.56, 0.0), (C, 1.0, "hit"), (1.04, 1.04), (1.16, 1.0)]

    def frame(t):
        p = copy(base)
        # the body: a little rise (the breath), then down low and bowed over the ground; reared up as the corn comes
        y = curve(t, [(0.0, 0.0), (0.12, 1.0), (0.48, -5.2), (0.6, -5.6), (C, 3.0, "hit"), (1.1, 2.2), (1.4, 0.4),
                      (1.6, 0.0)])
        fw = curve(t, [(0.0, 0.0), (0.12, -2.5), (0.48, 13.0), (0.6, 14.0), (C, -8.0, "hit"), (1.12, -6.5),
                       (1.45, -0.5), (1.6, 0.0)])
        p.pos("float", 0.0, y, 0.0)
        lean(p, "float", fwd=0.65 * fw, left=ring(t, C, 1.2, 6.0, 2.5))
        lean(p, "body", fwd=0.45 * curve(t - 0.03, [(0.0, 0.0), (0.12, -2.5), (0.48, 13.0), (0.6, 14.0),
                                                     (C, -8.0), (1.12, -6.5), (1.45, -0.5), (1.6, 0.0)]))
        # the head: looking down at the ground he works, then thrown back as it bursts up, then his leer again
        lean(p, "head", fwd=curve(t, [(0.0, 0.0), (0.16, -3.0), (0.5, 9.0), (0.62, 10.0), (C + 0.03, -13.0),
                                      (1.12, -9.0), (1.42, -1.0), (1.6, 0.0)]),
             left=ring(t, C, 1.5, 5.0, 3.0))
        # the sleeves
        w = curve(t, W)
        s = curve(t, SPREAD)
        k = curve(t, SWEEP)
        up_l = _mixdir(_mixdir(UP_LOW0, UP_LOW1, s), UP_HIGH, min(max(k, 0.0), 1.0))
        fo_l = _mixdir(_mixdir(FO_LOW0, FO_LOW1, s), FO_HIGH, min(max(k, 0.0), 1.0))
        if k > 1.0:
            # (a little past the top, then back)
            up_l = tkit.unit(up_l + (k - 1.0) * np.array([0.0, 1.0, 0.3]))
        A = copy(p)
        for side in ("l", "r"):
            sleeve(rig, A, side, up_l, fo_l)
            # palms down over the ground, then turned up as they rise
            lean(A, f"hand_{side}", fwd=curve(t, [(0.0, 0.0), (0.4, 18.0), (0.6, 16.0), (C, -22.0), (1.2, -16.0)]))
        q = blend(p, A, w, ["arm_l", "arm_r", "fore_l", "fore_r", "hand_l", "hand_r"])
        for b, v in q.items():
            p[b] = v
        # the fingers: splayed low over the ground, curled into claws as they sweep up, easing off
        claw = curve(t, [(0.0, 0.0), (0.2, -16.0), (0.55, -20.0), (C, 34.0, "hit"), (1.15, 30.0), (1.5, 0.0)])
        fingers(rig, p, "l", t, amp=4.0, base=claw, period=T, cycles=3)
        fingers(rig, p, "r", t, amp=4.0, base=claw, period=T, cycles=3)
        # the floating scythe drifting up and out of his right sleeve's way, and back
        f_at, f_S, f_B = a_move.hover(t, period=T, k=0.6)       # (lob's way: one slow drift over the move)
        aw = curve(t, [(0.0, 0.0), (0.4, 1.0), (1.2, 1.0), (1.6, 0.0)])
        tilt = tkit.axis_angle(np.array([0.0, 0.0, 1.0]), math.radians(-14.0 * aw))
        SC.place(rig, p, f_at + SCYTHE_AWAY * aw, tkit.unit(tilt @ f_S), tkit.unit(tilt @ f_B))
        return p

    # (a rush of air up as the corn bursts out round him)
    wind = Wind(base=lambda t: (0.0, 0.6 * math.exp(-((t - C - 0.05) / 0.16) ** 2), 0.0), gust=0.12, cycles=1,
                period=T, seed=21, up=0.3)
    springs = {"lantern_chain": dict(zeta=0.62, limit=40.0), "lantern": dict(zeta=0.66, limit=38.0)}
    crows = crowlife.Life("alert", react=0.5, seed=23, events=[
        # (the crows on his forearms and lantern hop off as his sleeves go down and come back as they settle; his
        # shoulders' burst up as his sleeves sweep up past them; the hat's flap)
        _hop(rig, base, 8, (42.0, 98.0, 26.0), 0.0, 1.46),
        _hop(rig, base, 9, (-42.0, 98.0, 26.0), 0.0, 1.48),
        _hop(rig, base, 10, (26.0, 52.0, 30.0), 0.0, 1.5),
        _hop(rig, base, 0, (22.0, 116.0, 32.0), 0.46, 1.4),
        _hop(rig, base, 1, (-22.0, 116.0, 32.0), 0.48, 1.42),
        ("flap", 0.7, 1.15, 0.7, [2, 3, 4, 5, 6, 7]), ("neutral", 1.25, 1.6)])
    a = tkit.record(rig, "raise_corn", T, frame, loop=False, start="idle", end="idle", settle=0.3, wind=wind,
                    overrides=springs, crows=crows, meta=dict(RAISE_CUES, hits=[C]))
    return a


def _hop(rig, base, crow, spot, t_off, t_back):
    from .a_cast import hop_off
    return hop_off(rig, base, crow, spot, t_off, t_back, ease_out=0.28)


# ---------------------------------------------------------------- stalk


def stalk_pose(rig, t, chain=None):
    """The stalk at time t (looping over STALK_T): idle's glide, sunk STALK_DEPTH, the head held back."""
    L = STALK_T
    w = 2.0 * math.pi * t / L
    p = a_move.glide_pose(rig, t, L=L, chain=chain)
    lean(p, "head", fwd=STALK_HEAD + 1.5 * math.sin(w - 0.6))
    # the fin's own sway (it slices from side to side a little as he weaves) and bob
    lean(p, "hat", left=1.8 * math.sin(w - 1.0), fwd=-2.0)
    p.pos("root", 0.0, -STALK_DEPTH + 0.6 * math.sin(2 * w + 1.2), 0.0)
    return p


def stalk(rig):
    chain = {}
    L = STALK_T
    return tkit.record(rig, "stalk", L, lambda t: stalk_pose(rig, t, chain), loop=True, wind=a_move.glide_wind(L),
                       crows=crowlife.Life("alert", events=[("hide", 0.0)]))


# ---------------------------------------------------------------- stalk_out


def stalk_out(rig):
    T = STALK_OUT_T
    O = STALK_OUT_CUES["out"]
    base = a_move.idle_pose(rig, 0.0)
    S0 = stalk_pose(rig, 0.0)

    def frame(t):
        I = copy(base)
        # from the stalk's pose into idle's, the body first, the sleeves a beat behind
        wb = tkit.smooth(curve(t, [(0.0, 0.0), (0.04, 0.0), (0.34, 1.0)]))
        p = blend(S0, I, wb)
        p["root"] = [[0.0, 0.0, 0.0], [0.0, 0.0, 0.0], [1.0, 1.0, 1.0]]
        # up out of the corn, fast, a little past his hover, back down onto it (a dip first: the coil)
        h = curve(t, [(0.0, -STALK_DEPTH), (0.04, -STALK_DEPTH - 2.0), (O, -16.0, "hit"), (0.27, 3.4), (0.36, 2.6),
                      (0.46, -0.3), (0.5, 0.0)])
        p.pos("root", 0.0, h, 0.0)
        # unscrewing a turn as he comes (the rise's way round), slowing
        p.rot("root", 0.0, curve(t, [(0.0, 0.0), (0.04, 0.0), (0.33, 360.0)]), 0.0)
        # lunging up at his prey, then upright into the swipe's start
        lean(p, "float", fwd=curve(t, [(0.0, 0.0), (O, -6.0), (0.3, 7.0), (0.42, -1.0), (0.5, 0.0)]))
        lean(p, "head", fwd=curve(t, [(0.0, 0.0), (O, -6.0), (0.3, 4.0), (0.44, -0.5), (0.5, 0.0)]))
        # the sleeves flung up out of the corn, then down into his guard
        up = curve(t, [(0.0, 0.0), (0.06, 0.1), (O + 0.04, 0.85), (0.3, 0.55), (0.46, 0.0)])
        AF._arms_up(rig, p, up, t, T)
        fingers(rig, p, "l", t, amp=0.0, base=-24.0 * up, period=T)
        # the scythe: brandished as he bursts out (straight up in his fist), let go into its float as he lands
        held = curve(t, [(0.0, 0.0), (0.08, 1.0), (0.28, 1.0), (0.44, 0.0)])
        _stalk_scythe(rig, p, S0, base, t, held, up)
        # (the last moments: idle's first pose itself, so the swipe starts from it)
        wi = tkit.smooth((t - 0.44) / 0.06)
        if wi > 0:
            p = blend(p, I, wi)
        return p

    wind = Wind(base=lambda t: (0.0, -0.55 * (1.0 - tkit.smooth((t - 0.12) / 0.3)), 0.3), gust=0.12, cycles=1,
                period=T, seed=27, up=0.3)
    springs = {"lantern_chain": dict(zeta=0.6), "lantern": dict(zeta=0.62),
               "tail_front": dict(limit=75.0), "tail_side": dict(limit=75.0), "tail_back": dict(limit=75.0)}
    return tkit.record(rig, "stalk_out", T, AF._continuous(frame, T, backward=True), loop=False, start="stalk",
                       end="idle", settle=0.2, wind=wind, overrides=springs,
                       crows=crowlife.Life("alert", events=[("hide", 0.0), ("neutral", 0.0, 0.1)]),
                       meta=dict(STALK_OUT_CUES, hits=[O, 0.27]))


def _stalk_scythe(rig, p, S0, base, t, held, up):
    """The scythe from where the stalk carries it (low at his side, laid back) into his fist (held 1, raised as his
    sleeves are flung up), then let go into idle's float (a_field's hold, from the float)."""
    if t < 0.2:
        # (the first part: from the stalk's placement into the fist)
        F = copy(p)
        F["scythe"] = [list(v) for v in S0["scythe"]]
        H = copy(p)
        AF._hold_scythe(rig, H, base, t - STALK_OUT_T, 1.0, up)
        p["scythe"] = blend(F, H, held, ["scythe"])["scythe"]
        g = tkit.smooth(held)
        for k_ in range(4):
            curl(rig, p, f"mist_r{k_}_a", 0.75 * a_move.GRIP_CURL * g)
            curl(rig, p, f"mist_r{k_}_b", (a_move.GRIP_CURL + 10.0) * g)
    else:
        AF._hold_scythe(rig, p, base, t - STALK_OUT_T, held, up)


# ---------------------------------------------------------------- burst_out


def burst_out(rig):
    T = BURST_T
    O = BURST_CUES["out"]
    base = a_move.idle_pose(rig, 0.0)

    def frame(t):
        I = a_move.idle_pose(rig, (t - T) % a_move.IDLE_T)
        p = copy(I)
        # out of the ground, fast, past his hover, down onto it
        h = curve(t, [(0.0, AF.UNDER), (0.05, AF.UNDER + 26.0), (O, -14.0, "hit"), (0.3, 3.8), (0.4, 3.0),
                      (0.52, -0.3), (0.6, 0.0)])
        p.pos("root", 0.0, h, 0.0)
        # unscrewing (rise's way round), hard and fast
        p.rot("root", 0.0, curve(t, [(0.0, 0.0), (0.36, 360.0)]), 0.0)
        # the coat unfolding with a snap
        k = curve(t, [(0.0, 0.0), (0.06, 0.1), (0.3, 1.08), (0.42, 0.97), (0.54, 1.0)])
        sx = AF.FOLD_XZ + (1.0 - AF.FOLD_XZ) * k
        sy = AF.FOLD_Y + (1.0 - AF.FOLD_Y) * min(k, 1.04)
        AF._scale(p, "float", sx, sy, sx)
        # lunging at his prey as he comes up, the head snapping up at it
        lean(p, "float", fwd=curve(t, [(0.0, 6.0), (O, 2.0), (0.3, 9.0), (0.44, -1.5), (0.56, 0.0)]))
        lean(p, "body", fwd=curve(t, [(0.0, 0.0), (0.3, 4.0), (0.46, -0.5), (0.58, 0.0)]))
        hd = curve(t, [(0.0, 1.0), (0.18, 1.0), (0.3, -0.5), (0.42, 0.05), (0.52, 0.0)])
        lean(p, "head", fwd=12.0 * hd)
        # the sleeves from over it down into the guard
        up = curve(t, [(0.0, 1.0), (0.14, 0.95), (0.46, 0.0), (0.6, 0.0)])
        AF._arms_up(rig, p, up, t, T)
        fingers(rig, p, "l", t, amp=0.0, base=-20.0 * up, period=T)
        # the scythe held straight up out of the ground, swung down into his guard, let go to float
        held = curve(t, [(0.0, 1.0), (0.32, 1.0), (0.5, 0.0)])
        AF._hold_scythe(rig, p, base, t - T, held, up)
        wi = tkit.smooth((t - 0.5) / 0.1)
        if wi > 0:
            p = blend(p, I, wi)
        return p

    wind = Wind(base=lambda t: (0.0, -0.6 * (1.0 - tkit.smooth((t - 0.1) / 0.3)), 0.0), gust=0.12, cycles=1,
                period=T, seed=29, up=0.3)
    springs = {"lantern_chain": dict(zeta=0.55), "lantern": dict(zeta=0.6),
               "tail_front": dict(limit=75.0), "tail_side": dict(limit=75.0), "tail_back": dict(limit=75.0)}
    return tkit.record(rig, "burst_out", T, AF._continuous(frame, T, backward=True), loop=False, start="sink",
                       end="idle", settle=0.25, wind=wind, overrides=springs,
                       crows=crowlife.Life("alert", events=[("hide", 0.0), ("neutral", 0.0, 0.1)]),
                       meta=dict(BURST_CUES, hits=[O, 0.3]))


NAMES = ("raise_corn", "stalk", "stalk_out", "burst_out")


def animations(rig):
    return {name: globals()[name](rig) for name in NAMES}
