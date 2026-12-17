"""
The Lord of the Flock's crow line (animation.trickster.crow_line; the user, December 17, 2026: "a later stage attack
where he sends a line of crows that knock you back and go back to him"):

  crow_line  (once 1.5)  a commanding fling: his free right sleeve (his left one carries the lantern) draws back across
                         his chest as his coat coils to its left and leans back, his head held on his prey; then the
                         coat uncoils and the sleeve whips out to point straight ahead at it, the elbow leading and the
                         cuff flicking up as it lands, the fingers of mist flung open; he holds the point, the sleeve
                         shaking a little with the force of it, while the line of crows pours out of the cuff's mouth
                         (launch 0.56 to stop 0.96: the game sends one a tick from CROW_LINE_FROM), his head leaning in
                         after it and his hat's brim tipping; then he lowers the sleeve and settles back into his hover

His scythe floats beside him all the way through (he doesn't hold it); his perched crows stay on their perches (a
ruffle as he flings, none fly off). Unlike the torrent (the coat ripped open) and send_crows (the perched crows lifting
off him), nothing of the coat opens: the crows come out of his sleeve.
"""
import math

import numpy as np

from . import a_melee as MEL, a_move, crowlife, face as FX, tkit
from . import rig as R
from .a_cast import a_move_dirs, arm
from .a_move import blend, copy, curl
from .tkit import Wind, lean, path, ring

CROW_LINE_T = 1.5
CROW_LINE_CUES = dict(launch=0.56, stop=0.96)

# the right sleeve's key poses, in the body's own frame (as if it stood unturned; Bedrock units, x his left, y up, the
# front -z): where its cuff goes and which way its elbow bends, or its two parts' directions
SHOULDER = R.SLEEVE["sh"] * np.array([-1.0, 1.0, 1.0])
LIFT_CUFF = np.array([-15.0, 64.5, -19.0])        # lifted out in front of his right side on the way
LIFT_POLE = tkit.unit(np.array([-1.0, -0.1, 0.1]))
# drawn back across his chest (its directions: the upper part forward and a touch out, so its root stays off the
# coat's front panel; the forearm folded back across in front of him, the cuff before his breastbone, high over the
# bombs on his bandolier, its fingers reaching over to his left breast)
DRAW_UP = tkit.azim(82.0, -5.0)
DRAW_FO = tkit.azim(162.0, 8.0)
POINT_DIR = tkit.azim(89.0, -4.0)                 # pointing straight ahead from his right shoulder and a little down
POINT_REACH = 20.25                               # at his prey: nearly straight
POINT_POLE = tkit.unit(np.array([-0.35, -1.0, 0.1]))
# where the crows come out: the cuff's mouth, along its axis from the hand's pivot (the dark disc inside the cuff sits
# 0.8 past the pivot, the cuff's lip a unit further)
CUFF_AXIS = tkit.unit((R.SLEEVE["cuff"] - R.SLEEVE["el"]) * np.array([-1.0, 1.0, 1.0]))
CUFF_MOUTH = R.SLEEVE["cuff"] * np.array([-1.0, 1.0, 1.0]) + CUFF_AXIS * 1.8
# the move's timing (seconds): coiling up, the whip out to the point, lowering it again
COIL_END = 0.36
WHIP_FROM = 0.37           # the sleeve's whip
WHIP_TO = 0.52
SWING_FROM = 0.34          # the coat's uncoiling round it: a little longer, starting first (the body leads)
SWING_TO = 0.56
BACK_FROM = 1.0
BACK_TO = 1.42


def _solve(cuff, pole):
    """(upper, fore) unit directions (the body's frame) that put the right sleeve's cuff on `cuff`, its elbow bending
    towards `pole` (a_melee.reach's two-bone solve, done on the bind pose)."""
    d = np.asarray(cuff, dtype=float) - SHOULDER
    D0 = float(np.linalg.norm(d))
    dh = d / D0
    D = min(max(D0, abs(MEL.L_UP - MEL.L_FO) + 1.0), (MEL.L_UP + MEL.L_FO) * MEL.REACH)
    ca = (MEL.L_UP * MEL.L_UP + D * D - MEL.L_FO * MEL.L_FO) / (2.0 * MEL.L_UP * D)
    sa = math.sqrt(max(0.0, 1.0 - ca * ca))
    perp = pole - np.dot(pole, dh) * dh
    perp = perp / max(float(np.linalg.norm(perp)), 1e-6)
    el = SHOULDER + MEL.L_UP * (ca * dh + sa * perp)
    c = SHOULDER + D * dh
    return tkit.unit(el - SHOULDER), tkit.unit(c - el)


def _to_body(rig, p, v):
    """A model-frame direction in the body's own frame on pose p (MEL.to_model undone)."""
    Rb = tkit.world(rig.m, p, "body")[:3, :3]
    return tkit._b(Rb.T @ tkit._g(np.asarray(v, dtype=float)))


def crow_line(rig):
    T = CROW_LINE_T
    c = CROW_LINE_CUES
    base = a_move.idle_pose(rig, 0.0)
    # the right sleeve's path: 0 idle's (as the base pose has it), 1 lifted out in front of its side (so it never
    # sweeps through the coat or the bombs on his bandolier), 2 drawn back across the chest, 3 the point, 4 idle's again
    up0, fo0 = (_to_body(rig, base, v) for v in a_move_dirs(rig, base, "r"))
    up1, fo1 = _solve(LIFT_CUFF, LIFT_POLE)
    up2, fo2 = DRAW_UP, DRAW_FO
    up3, fo3 = _solve(SHOULDER + POINT_DIR * POINT_REACH, POINT_POLE)
    UPS = [up0, up1, up2, up3, up0]
    FOS = [fo0, fo1, fo2, fo3, fo0]
    LAG = 0.035                      # the forearm a beat behind the upper arm: the elbow leads the whip

    def phases(t, arm=False):
        """(coil, whip, back, follow): the move's three parts, each 0..1 eased with no jolt in its acceleration (so no
        part of him, nor the crows riding him, is kicked), and the follow-through's swing past the point and back. The
        sleeve's whip is shorter than the coat's swing round it."""
        coil = FX.smoother(t / COIL_END)
        w0, w1 = (WHIP_FROM, WHIP_TO) if arm else (SWING_FROM, SWING_TO)
        whip = FX.smoother((t - w0) / (w1 - w0))
        back = FX.smoother((t - BACK_FROM) / (BACK_TO - BACK_FROM))
        follow = ring(t, w1 - 0.06, 2.0, 6.0)
        return coil, whip, back, follow

    def held(t, coil_v, point_v, follow_v=0.0):
        """A value coiled to coil_v, swung to point_v and back to idle's (0), with its follow-through."""
        k, w, b, f = phases(t)
        return coil_v * k * (1.0 - w) + point_v * w * (1.0 - b) + follow_v * f

    def stream(t):
        """0..1 while the crows pour out of the cuff (launch to stop), from rest and back to rest."""
        return tkit.smooth((t - c["launch"] + 0.05) / 0.1) * (1.0 - tkit.smooth((t - c["stop"] + 0.04) / 0.14))

    def frame(t):
        p = copy(base)
        s = stream(t)
        # (the shaking: small, two beats under 7 Hz so the game's keys follow them)
        sh1 = s * math.sin(2.0 * math.pi * 5.6 * t + 0.4)
        sh2 = s * math.sin(2.0 * math.pi * 6.7 * t + 1.9)
        # the coat: coiled to its left and leaning back, then uncoiled past square as it flings (the float leading,
        # the body a beat behind it: an S down him), held leaning in over its prey while the line pours, its hover
        f_fwd, b_fwd = held(t, -5.5, 5.0, 2.0) - 1.2 * s, held(t - 0.03, -3.5, 3.0, 1.5) - 0.6 * s
        f_turn, b_turn = 0.45 * held(t, 14.0, 0.0, -4.0), 0.55 * held(t - 0.02, 14.0, 0.0, -4.0)
        lean(p, "float", fwd=f_fwd + 0.25 * sh2, turn_left=f_turn, left=0.3 * sh1)
        lean(p, "body", fwd=b_fwd, turn_left=b_turn, left=-0.25 * sh1)
        p.pos("float", 0.0, held(t, 1.2, -0.5, -0.5), held(t, 0.8, -1.0, -0.4) + 0.35 * s)
        # the head: held on its prey through the coil (its turn and tilt worked out against the coat's, chin up a
        # little), then leaning in over the point a beat behind the sleeve; the hat's brim tipping (its spring's target)
        lean(p, "head", fwd=held(t - 0.05, -8.0, 7.0, 2.5) - f_fwd - b_fwd + 0.4 * sh2,
             turn_left=held(t - 0.05, 3.0, -1.0, -1.5) - f_turn - b_turn,
             left=held(t - 0.04, 4.0, -1.0) - 0.3 * sh1)
        p.pos("head", 0.0, 0.0, held(t - 0.05, 0.3, -0.7, -0.2))
        lean(p, "hat", fwd=held(t - 0.07, -2.0, 3.5, 1.5))
        # the right sleeve on its path (the body's frame: the coat's turn carries it), the forearm a beat behind
        A = copy(p)
        k, w, b, f = phases(t, arm=True)
        u = 2.0 * k + w + b
        k_, w_, b_, f_ = phases(t - LAG, arm=True)
        uf = 2.0 * k_ + w_ + b_
        up = path(u, UPS, True)
        fo = path(uf, FOS, True)
        # (the cuff flicking up as the point lands, and lifted a little by the force of the line pouring out of it;
        # the whole sleeve shaking with it)
        flick = ring(t, WHIP_TO - 0.03, 3.6, 7.0, 0.13)
        upv = np.array([0.0, 1.0, 0.0])
        side = np.array([1.0, 0.0, 0.0])
        # (the elbow swung out and up as it comes across and as it whips round, so the sleeve's root never brushes
        # the coat's front)
        x = min(max(2.0 * k - 1.0, 0.0), 1.0)
        wb = 4.0 * w * (1.0 - w) + math.sin(math.pi * x) ** 2
        up = tkit.unit(up + upv * (0.25 * flick + 0.02 * s + 0.012 * sh1 + 0.12 * wb) + side * (0.008 * sh2 - 0.22 * wb))
        fo = tkit.unit(fo + upv * (flick + 0.05 * s + 0.022 * sh2) + side * 0.018 * sh1)
        arm(rig, A, "r", MEL.to_model(rig, A, up), MEL.to_model(rig, A, fo))
        # the left sleeve (its lantern): out a little as he coils, swung back behind him as the right one flings
        # (opposition), back to idle's
        lu0, lf0 = a_move_dirs(rig, base, "l")
        out = math.radians(held(t, 6.0, 3.5, 1.0))
        bk = math.radians(held(t - 0.04, -2.5, 7.0, 3.0))
        arm(rig, A, "l", _swing(lu0, out, bk), _swing(lf0, out * 1.1, bk * 1.15))
        q = blend(p, A, FX.smoother(t / 0.14) * (1.0 - FX.smoother((t - 1.36) / 0.13)), list(MEL.ARM_R) + list(MEL.ARM_L))
        for b_, v in q.items():
            p[b_] = v
        # the cuff cocked back a little as it draws back, snapping straight as it points
        lean(p, "hand_r", fwd=held(t, -9.0, 0.0, 4.0))
        # the fingers of mist: gathered in as he draws back, flung open as he points, held open while the crows pour
        gf = held(t, 16.0, -22.0, -8.0)
        for j in range(4):
            q_ = 3.5 * s * math.sin(2.0 * math.pi * 4.3 * t + 1.3 * j)
            curl(rig, p, f"mist_r{j}_a", 0.6 * gf + 0.5 * q_)
            curl(rig, p, f"mist_r{j}_b", gf + q_)
        # the scythe floats beside him all the way through
        a_move.float_scythe(rig, p, t, period=T)
        return p

    # (a breath of air back over him while the line pours out: the cuff's fringe, rags and tails pushed back by it)
    wind = Wind(base=lambda t: (0.0, 0.05 * stream(t), 0.32 * stream(t)), gust=0.1, cycles=1, period=T, seed=41,
                up=0.25)
    # (the lantern damped: the left sleeve's swing back mustn't throw it into the coat)
    springs = dict(MEL.SPRINGS)
    springs.update({"lantern_chain": dict(zeta=0.7, limit=30.0), "lantern": dict(zeta=0.72, limit=30.0),
                    "hat": dict(zeta=0.7, limit=24.0), "hat_rag": dict(zeta=0.55, limit=85.0)})
    crows = crowlife.Life("alert", react=0.5, seed=43, events=[
        # (a ruffle where they stand as he flings and the line pours out; none leaves its perch)
        ("flap", 0.48, 0.74, 0.35, [0, 1, 2, 3, 4, 5, 6, 7]), ("flap", 0.5, 0.68, 0.22, [8, 9, 10]),
        ("neutral", 1.15, 1.48)], react_by={9: 0.6})
    a = tkit.record(rig, "crow_line", T, frame, loop=False, start="idle", end="idle", settle=0.3, wind=wind,
                    overrides=springs, crows=crows, meta=dict(CROW_LINE_CUES))
    MEL.land_on(a, tkit.STATES["idle"][1])
    return a


def _swing(v, out, back):
    """The left sleeve's direction (the model's frame) swung `out` radians out to its left (about the front-back axis)
    and `back` radians back (about the left-right axis)."""
    from .a_cast import rotate
    v = rotate(v, np.array([0.0, 0.0, 1.0]), math.degrees(out))
    return tkit.unit(rotate(v, np.array([1.0, 0.0, 0.0]), -math.degrees(back)))


def crow_line_from(rig, an):
    """CROW_LINE_FROM: the right cuff's mouth at `launch` (blocks, the model's frame as GOURD_RELEASE)."""
    pose = an.sample(CROW_LINE_CUES["launch"])
    return tkit.point(rig.m, pose, "hand_r", CUFF_MOUTH) / 16.0


NAMES = ("crow_line",)


def animations(rig):
    return {name: globals()[name](rig) for name in NAMES}
