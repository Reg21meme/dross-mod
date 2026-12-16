"""
The Lord of the Flock's scythe boomerang (animation.trickster.*; BOSS_PLAN.md, round 2, M1). Both start on idle's
first pose with the scythe where it floats (a_move.hover) or flying in, and end on it.

  throw_scythe  (once 1.1)  his right sleeve snatches the floating scythe out of the air (snatch 0.16) as he coils away
                            to his right, winding it back over his right shoulder, laid flat, its blade trailing, his
                            left sleeve pointing at his prey; he uncoils and whips it round across his front, the
                            scythe snapping round flat in his fingers, and flings it spinning (throw 0.62: from then it's
                            the thrown scythe's, `scythe` scaled to nothing, its middle at SCYTHE_THROW_AT); he follows
                            through across to his left and settles back into his hover without it
  catch_scythe  (once 0.9)  the scythe comes whirling in flat from in front of him, spinning about its middle, into his
                            raised right sleeve (catch 0.3), the catch knocking his sleeve back; he twirls it once over
                            in his fist at his side and lets it go where it floats (idle's float)

The arm's and the scythe's poses are a_melee's (the right fist's two-bone reach in the body's frame, the scythe by its
snath's azimuth, elevation and blade roll), every curve smoothed in its speed too.
"""
import math

import numpy as np

from . import a_melee as MEL, a_move, crowlife, scythe as SC, tkit
from .a_move import blend, copy, curl
from .tkit import curve, lean

THROW_T = 1.1
CATCH_T = 0.9
THROW_CUES = dict(snatch=0.16, throw=0.62)
CATCH_CUES = dict(catch=0.3)

ARM_R = MEL.ARM_R
ARM_L = MEL.ARM_L
OFF0 = SC.GRIP - MEL.R.SLEEVE["cuff"] * MEL._K["r"]       # the cuff to the grip, as the statue holds it


def _arm_frame(rig, p, base, t, T, keys, attach_keys, w_keys, left_keys, sc, svc, fist, scythe_at=None,
               grip_keys=None):
    """The right sleeve on its keys (hand targets in the body's own frame; attached to where the scythe is while
    `attach` is 1), the left on its own, blended in and out of idle's by `w`; returns the scythe's held (S, B)."""
    w = sc(t, w_keys)
    a = sc(t, attach_keys)
    k_S, k_B = MEL.snath(sc(t, keys["phi"]), sc(t, keys["el"]), sc(t, keys["rho"]))
    A = copy(p)
    pole = MEL.to_model(rig, A, (-0.5, 0.55, 0.45))
    target = tkit.point(rig.m, A, "body", np.array(svc(t, keys["hand"])))
    S, B = k_S, k_B
    if a > 1e-6 and scythe_at is not None:
        f_at, f_S, f_B = scythe_at
        S = MEL._mix(k_S, f_S, a)
        B = MEL._mix(k_B, f_B, a)
        el, cuff = MEL.reach(rig, A, "r", f_at - OFF0, pole)
        fist.hold(A, cuff - el, S)
        miss = f_at - SC.grip_point(rig, A)
        target = (1.0 - a) * target + a * (cuff + miss)
    el, cuff = MEL.reach(rig, A, "r", target, pole)
    fist.hold(A, cuff - el, S)
    lu = MEL.to_model(rig, A, tkit.unit(np.array(svc(t, left_keys))))
    lf = MEL.to_model(rig, A, tkit.unit(np.array(svc(t - 0.02, left_keys)) + np.array([0.0, 0.12, -0.10])))
    a_move.sleeve(rig, A, "l", lu, lf)
    q = blend(p, A, w, list(ARM_R) + list(ARM_L))
    for b, v in q.items():
        p[b] = v
    return S, B


def _ldir(phi, el):
    return tuple(MEL.ldir(phi, el))


# ---------------------------------------------------------------- throw


def throw_scythe(rig):
    T = THROW_T
    TH = THROW_CUES["throw"]
    base = a_move.idle_pose(rig, 0.0)
    fist = MEL.Fist(rig)
    sc, svc = MEL.smooth_curve(T, win=0.05)
    # (the idle guard's own floating scythe: where the sleeve snatches it)
    f_at0, f_S0, f_B0 = a_move.hover(0.0)
    phi0, el0, rho0 = MEL.snath_angles(f_S0, f_B0)
    # the sleeve's keys: (t, hand in the body's bind frame); the scythe's (t, phi, el, rho): snatched upright as it
    # floats, laid flat as it's wound back over the shoulder (its blade trailing), whipped round flat across his front
    # (the snath snapping round past his hand in the last tenth of a second: the spin he gives it)
    hand = [(0.0, (-30.0, 62.0, -12.0)), (0.16, (-31.0, 62.0, -12.0)), (0.3, (-26.0, 76.0, 3.0)),
            (0.44, (-20.0, 80.0, 9.0)), (TH - 0.04, (-19.0, 73.0, -21.0)),
            (TH, (-16.0, 72.0, -31.0), "hit"), (0.76, (-17.0, 70.0, -37.0)), (0.9, (-22.0, 66.0, -31.0)),
            (1.1, (-30.0, 62.0, -12.0))]
    phi = [(0.0, phi0), (0.16, phi0), (0.32, -70.0), (0.46, -100.0), (TH - 0.06, -60.0), (TH, 95.0, "hit"),
           (1.1, 120.0)]
    # (lifted a little as it whips round past his forearm, so the snath goes over it)
    el = [(0.0, el0), (0.16, el0), (0.32, 12.0), (0.46, 8.0), (TH - 0.06, 15.0), (TH, 4.0), (1.1, 0.0)]
    rho = [(0.0, rho0), (0.16, rho0), (0.32, 180.0), (0.46, 180.0), (TH, 180.0), (1.1, 180.0)]
    keys = dict(hand=hand, phi=phi, el=el, rho=rho)
    attach = [(0.0, 1.0), (0.16, 1.0), (0.28, 0.0), (1.1, 0.0)]
    w = [(0.0, 0.0), (0.1, 1.0), (0.86, 1.0), (1.08, 0.0)]
    # (his left sleeve pointing at his prey as he winds up, swinging back out of the throw's way after it)
    left = [(0.0, _ldir(32.0, -36.0)), (0.12, _ldir(40.0, -30.0)), (0.3, _ldir(68.0, -6.0)),
            (0.42, _ldir(74.0, -4.0)), (0.76, _ldir(22.0, -22.0)), (0.92, _ldir(6.0, -30.0)),
            (1.1, _ldir(32.0, -36.0))]
    # (the coil's top at 0.44, then the uncoil, gathering speed into the throw: no hold, so nothing is jerked)
    turn = [(0.0, 0.0), (0.12, 3.0), (0.44, -46.0), (TH, 18.0, "hit"), (0.8, 30.0), (1.1, 0.0)]
    fwd = [(0.0, 0.0), (0.3, -3.0), (0.44, -6.0), (TH, 7.0), (0.82, 5.0), (1.1, 0.0)]
    side = [(0.0, 0.0), (0.44, -4.0), (TH, 3.0), (0.85, 2.0), (1.1, 0.0)]
    bob = [(0.0, 0.0), (0.1, -0.4), (0.44, 1.4), (TH, -1.2), (0.86, 0.3), (1.1, 0.0)]
    head = [(0.0, 0.0), (0.3, -2.0), (0.44, -3.0), (TH, 5.0), (0.86, 2.0), (1.1, 0.0)]
    grab = [(0.0, 0.0), (0.08, 0.0), (0.16, 1.0), (1.1, 1.0)]
    grip = [(0.0, 0.0), (0.06, -12.0), (0.16, 32.0), (0.5, 36.0), (TH - 0.03, 40.0), (TH + 0.04, -24.0),
            (0.86, -10.0), (1.1, 0.0)]

    def body(t, p):
        tn = sc(t, turn)
        lean(p, "float", turn_left=0.42 * sc(t + 0.045, turn), fwd=sc(t, fwd), left=sc(t, side))
        lean(p, "body", turn_left=0.58 * sc(t + 0.02, turn), fwd=0.5 * sc(t - 0.03, fwd),
             left=-0.6 * sc(t - 0.03, side))
        p.pos("float", 0.0, sc(t, bob), 0.0)
        # his eyes on his prey all the while (turned back against the coat's turn, a beat late)
        lean(p, "head", turn_left=-0.7 * sc(t - 0.07, turn), fwd=sc(t, head), left=0.08 * sc(t - 0.07, turn))
        return tn

    def frame(t):
        p = copy(base)
        body(t, p)
        f = a_move.hover(t if t < 0.5 * T else t - T)
        S, B = _arm_frame(rig, p, base, t, T, keys, attach, w, left, sc, svc, fist, scythe_at=f)
        # the scythe: floating where idle has it, snatched into his fist, flung (gone from the model at `throw`)
        g = sc(t, grab)
        Hd = copy(p)
        SC.hold(rig, Hd, S, B)
        Fl = copy(p)
        SC.place(rig, Fl, f[0], f[1], f[2])
        p["scythe"] = blend(Fl, Hd, g, ["scythe"])["scythe"]
        gk = sc(t, grip)
        for k in range(4):
            curl(rig, p, f"mist_r{k}_a", 0.65 * gk)
            curl(rig, p, f"mist_r{k}_b", gk)
        return p

    crows = crowlife.Life("alert", react=0.55, seed=8, events=[
        ("flap", TH - 0.12, TH + 0.25, 0.5, MEL.BODY_CROWS),
        # (the crows on his right forearm and shoulder hop off out of the winding arm's way and back after the throw)
        _hop(rig, base, 9, (-14.0, 106.0, 28.0), 0.1, 1.08), _hop(rig, base, 1, (-32.0, 90.0, 18.0), 0.0, 1.0)])
    springs = dict(MEL.SPRINGS)
    springs.update({f"mist_l{k}_{j}": dict(inertia=0.3, freq=4.0, zeta=0.7) for k in range(4) for j in "ab"})
    springs.update({"lantern_chain": dict(zeta=0.65, limit=50.0), "lantern": dict(zeta=0.7, limit=45.0)})
    a = tkit.record(rig, "throw_scythe", T, frame, loop=False, start="idle", end="idle", settle=0.3,
                    wind=a_move.IDLE_WIND, crows=crows, overrides=springs,
                    scythe=lambda t: 1.0 if t < TH - 1e-6 else 0.0,
                    meta=dict(THROW_CUES, hits=[TH, TH + 0.03]))
    MEL.land_on(a, tkit.STATES["idle"][1])
    return a


def _hop(rig, base, crow, spot, t_off, t_back):
    from .a_cast import hop_off
    return hop_off(rig, base, crow, spot, t_off, t_back, ease_out=0.28)


# ---------------------------------------------------------------- catch


SPIN_IN = 900.0          # degrees a second the scythe spins as it comes in (the thrown scythe's spin)


def catch_scythe(rig):
    T = CATCH_T
    C = CATCH_CUES["catch"]
    base = a_move.idle_pose(rig, 0.0)
    fist = MEL.Fist(rig)
    sc, svc = MEL.smooth_curve(T, win=0.05)
    f_atE, f_SE, f_BE = a_move.hover(0.0)
    phiE, elE, rhoE = MEL.snath_angles(f_SE, f_BE)
    # caught flat, its snath pointing out to his front-left past his raised fist, then twirled once over in his fist
    # at his side, raised upright and let go where it floats
    hand = [(0.0, (-30.0, 62.0, -12.0)), (0.18, (-24.0, 74.0, -14.0)), (C, (-22.0, 75.0, -15.0), "hit"),
            (C + 0.07, (-25.0, 74.0, -9.0)), (0.46, (-28.0, 70.0, -8.0)), (0.66, (-30.0, 66.0, -10.0)),
            (0.78, (-31.0, 62.0, -12.0)), (0.9, (-30.0, 62.0, -12.0))]
    phi = [(0.0, 110.0), (C, 110.0), (C + 0.1, 70.0), (0.5, 20.0), (0.66, phiE), (0.9, phiE)]
    el = [(0.0, 2.0), (C, 2.0), (C + 0.1, 20.0), (0.5, 40.0), (0.66, elE), (0.9, elE)]
    rho = [(0.0, 180.0), (C, 180.0), (C + 0.1, 150.0), (0.5, 120.0), (0.66, rhoE), (0.9, rhoE)]
    keys = dict(hand=hand, phi=phi, el=el, rho=rho)
    attach = [(0.0, 0.0), (0.68, 0.0), (0.78, 1.0), (0.9, 1.0)]
    w = [(0.0, 0.0), (0.14, 1.0), (0.78, 1.0), (0.9, 0.0)]
    left = [(0.0, _ldir(32.0, -36.0)), (0.16, _ldir(46.0, -26.0)), (C + 0.05, _ldir(30.0, -40.0)),
            (0.6, _ldir(36.0, -34.0)), (0.9, _ldir(32.0, -36.0))]
    twirl = [(0.0, 0.0), (0.42, 0.0), (0.47, -12.0), (0.66, 360.0)]
    turn = [(0.0, 0.0), (0.2, 6.0), (C, 8.0), (C + 0.08, -6.0), (0.5, -3.0), (0.9, 0.0)]
    fwd = [(0.0, 0.0), (0.2, -2.0), (C + 0.06, -6.0), (0.46, 1.5), (0.9, 0.0)]
    side = [(0.0, 0.0), (C + 0.06, 2.5), (0.5, -1.0), (0.9, 0.0)]
    bob = [(0.0, 0.0), (0.2, 0.6), (C + 0.06, -1.0), (0.5, 0.5), (0.9, 0.0)]
    head = [(0.0, 0.0), (0.2, -4.0), (C + 0.05, -8.0), (0.5, -2.0), (0.9, 0.0)]
    grab = [(0.0, 0.0), (C - 0.02, 0.0), (C + 0.02, 1.0), (0.76, 1.0), (0.84, 0.0)]
    grip = [(0.0, 0.0), (0.16, -26.0), (C - 0.02, -20.0), (C + 0.04, 40.0), (0.5, 34.0), (0.76, 32.0),
            (0.84, -8.0), (0.9, 0.0)]

    def body(t, p):
        lean(p, "float", turn_left=0.42 * sc(t + 0.045, turn), fwd=sc(t, fwd), left=sc(t, side))
        lean(p, "body", turn_left=0.58 * sc(t + 0.02, turn), fwd=0.5 * sc(t - 0.03, fwd),
             left=-0.6 * sc(t - 0.03, side))
        p.pos("float", 0.0, sc(t, bob), 0.0)
        lean(p, "head", turn_left=-0.62 * sc(t - 0.07, turn), fwd=sc(t, head), left=0.08 * sc(t - 0.07, turn))

    # the caught pose's scythe (its middle at the catch), worked out once: it flies in to that
    def caught(t):
        p = copy(base)
        body(t, p)
        S, B = _arm_frame(rig, p, base, t, T, keys, attach, w, left, sc, svc, fist)
        SC.hold(rig, p, S, B)
        return SC.mid_point(rig, p), S, B
    mC, SC_, BC = caught(C)
    start = mC + np.array([4.0, -3.0, -40.0])      # (where it's first seen: 2.5 blocks out in front of the catch)

    def frame(t):
        p = copy(base)
        body(t, p)
        f = a_move.hover(t - T)
        S, B = _arm_frame(rig, p, base, t, T, keys, attach, w, left, sc, svc, fist, scythe_at=f)
        # the twirl: the scythe spun a whole turn in his fist about his forearm (like a baton: it never sweeps
        # through the sleeve)
        th = math.radians(sc(t, twirl))
        if abs(th) > 1e-9:
            k_ = MEL._K["r"]
            ax = tkit.unit(tkit.point(rig.m, p, "hand_r", MEL.R.SLEEVE["cuff"] * k_)
                           - tkit.point(rig.m, p, "fore_r", MEL.R.SLEEVE["el"] * k_))
            Rt = tkit.axis_angle(ax, th)
            S, B = Rt @ S, Rt @ B
        g = sc(t, grab)
        Hd = copy(p)
        SC.hold(rig, Hd, S, B)
        if t < C + 0.03:
            # flying in: its middle on a straight line in from out in front (slowing a little as it arrives), spinning
            # flat about its middle (the spin running out exactly as it lands in his fist)
            u = tkit.smooth(min(max(t / C, 0.0), 1.0) * 0.5 + 0.5) * 2.0 - 1.0 if t < C else 1.0
            mid = start + (mC - start) * u
            ang = math.radians(SPIN_IN * max(C - t, 0.0))
            Ry = tkit.axis_angle(np.array([0.0, 1.0, 0.0]), ang)
            Fl = copy(p)
            SC.place_mid(rig, Fl, mid, Ry @ SC_, Ry @ BC)
            p["scythe"] = blend(Fl, Hd, g, ["scythe"])["scythe"]
        else:
            Fl = copy(p)
            SC.place(rig, Fl, f[0], f[1], f[2])
            p["scythe"] = blend(Fl, Hd, g, ["scythe"])["scythe"]
        gk = sc(t, grip)
        for k in range(4):
            curl(rig, p, f"mist_r{k}_a", 0.65 * gk)
            curl(rig, p, f"mist_r{k}_b", gk)
        return p

    crows = crowlife.Life("alert", react=0.55, seed=9, events=[
        ("flap", C - 0.05, C + 0.3, 0.45, MEL.BODY_CROWS),
        _hop(rig, base, 9, (-38.0, 74.0, 16.0), 0.04, 0.84), _hop(rig, base, 1, (-30.0, 92.0, 20.0), 0.06, 0.82)])
    a = tkit.record(rig, "catch_scythe", T, frame, loop=False, start="idle", end="idle", settle=0.3,
                    wind=a_move.IDLE_WIND, crows=crows, overrides=MEL.SPRINGS,
                    meta=dict(CATCH_CUES, hits=[C, C + 0.04]))
    MEL.land_on(a, tkit.STATES["idle"][1])
    return a


NAMES = ("throw_scythe", "catch_scythe")


def animations(rig):
    return {name: globals()[name](rig) for name in NAMES}
