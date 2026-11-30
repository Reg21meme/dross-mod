"""
The Lord of the Flock's casting moves (animation.trickster.*), with his scythe in his right hand:

  send_crows  (once 1.6)  he gathers in, hunched, the scythe drawn close; then the coat flares, he rears up with both
                          sleeves flung out wide, the scythe raised high at arm's length; and he sweeps it forward and
                          down at his target like a command, its blade hooking down at them, while his crows spring off
                          him one after another (crows 0.6; each crow_<i> its own moment from 0.6 to 1.0: the arms' and
                          the lantern's first, then the shoulders, the hat's brim round, the crown last); those the game
                          didn't send flap up and land back; then back into his guard
  lob         (once 1.8)  he lets go of the scythe and it hangs in the air beside him on its own, bobbing, turning
                          lazily; his right sleeve swings in across his chest and plunges its fingers into the dark
                          under his lapel (reach 0.35), rummages, pulls out a glowing rotten gourd (gourd 0.7), winds
                          up over his shoulder and lobs it overhand, forward and high (release 1.25), follows through,
                          and snatches the scythe back out of the air into his guard
  laugh       (once 2.0)  a snicker (hunched, shoulders up), then the laugh bursts out of him (laugh 0.2): he rears back,
                          head thrown back, the left sleeve clutching his middle (the lantern swinging from its wrist),
                          the right flinging the scythe up and out, everything shaking with the cackle, the hat bobbing,
                          the crows flapping in alarm; then he sags back into his guard. (Played in the opening too,
                          before the crows bring the scythe: the game hides it then, and the right sleeve's fling reads
                          on its own.)

Every one starts and ends at idle's first pose (a_move.idle_pose(rig, 0.0)).
"""
import math

import numpy as np

from . import a_move, crowlife, tkit
from . import scythe as SC
from .a_move import blend, copy, curl
from .tkit import Wind, curve, lean, path, ring

SEND_T = 1.6
LOB_T = 1.8
LAUGH_T = 2.0
LOB_CUES = dict(reach=0.35, gourd=0.7, release=1.25)

ARM_R = ("arm_r", "fore_r", "hand_r")
ARM_L = ("arm_l", "fore_l", "hand_l")


# ---------------------------------------------------------------- small helpers


def rmir(v):
    """A model-frame direction as the right sleeve's (a_move.sleeve takes the left's, mirrored)."""
    return np.array([-v[0], v[1], v[2]], dtype=float)


def ldir(phi, el=0.0):
    """A direction (Bedrock, the model's frame) by azimuth round the left side: 0 straight out to its left, 90 its
    front, -90 its back; `el` degrees up."""
    a, e = math.radians(phi), math.radians(el)
    return np.array([math.cos(e) * math.cos(a), math.sin(e), -math.cos(e) * math.sin(a)])


def rdir(phi, el=0.0):
    """The same round the right side: 0 straight out to its right, 90 its front."""
    return tkit.azim(phi, el)


def arm(rig, p, side, upper, fore):
    """Points a sleeve's upper and fore parts along model-frame directions."""
    if side == "r":
        a_move.sleeve(rig, p, "r", rmir(upper), rmir(fore))
    else:
        a_move.sleeve(rig, p, "l", upper, fore)


def aim_hand(rig, p, side, to_dir):
    """Points a sleeve's cuff (and its fingers) along a model-frame direction."""
    rest = a_move.SLEEVE_FORE if side == "l" else rmir(a_move.SLEEVE_FORE)
    tkit.aim(rig.m, p, f"hand_{side}", rest, to_dir)


def scythe_world(rig, p):
    """(grip point, snath, blade) of the scythe on pose p, in the model's frame (Bedrock)."""
    M = tkit.world(rig.m, p, "scythe")
    R = M[:3, :3]
    S = SC._gk(R @ SC._gk(SC.SNATH))
    B = SC._gk(R @ SC._gk(SC.BLADE))
    at = tkit.point(rig.m, p, "scythe", SC.GRIP)
    return at, S, B


def rotate(v, axis, deg):
    a = tkit.unit(axis)
    th = math.radians(deg)
    v = np.asarray(v, dtype=float)
    return v * math.cos(th) + np.cross(a, v) * math.sin(th) + a * np.dot(a, v) * (1.0 - math.cos(th))


def shake(t, t0, t1, freq=4.6, rise=0.12, fall=0.5, phase=0.0):
    """The cackle's shaking: a sine at `freq` under a smooth envelope from t0 to t1 (rising over `rise`, dying over
    `fall`), so it starts and stops from rest."""
    env = tkit.smooth((t - t0) / rise) * (1.0 - tkit.smooth((t - (t1 - fall)) / fall))
    return env * math.sin(2.0 * math.pi * freq * (t - t0) + phase)


# ---------------------------------------------------------------- send the crows


# Each perched crow's moment to spring off (0.6 to 1.0): the arms' and the lantern's first (thrown off as the sleeves
# fling out), then the shoulders, the hat's brim round from front to back, the crown last
SEND_ORDER = {8: 0.60, 10: 0.63, 9: 0.66, 0: 0.71, 1: 0.74, 2: 0.79, 3: 0.82, 4: 0.86, 5: 0.90, 6: 0.94, 7: 1.0}


def send_crows(rig):
    T = SEND_T
    base = a_move.idle_pose(rig, 0.0)
    # the key poses (model frame): 0 gathered in, 1 flared wide, 2 the command, 3 the command held (eased)
    R_UP = [rdir(15.0, -58.0), rdir(-2.0, 6.0), rdir(52.0, 4.0), rdir(50.0, 1.0)]
    R_FO = [rdir(72.0, -30.0), rdir(-8.0, 12.0), rdir(76.0, 2.0), rdir(74.0, -2.0)]
    L_UP = [ldir(18.0, -58.0), ldir(-8.0, 20.0), ldir(4.0, 10.0), ldir(8.0, 4.0)]
    L_FO = [ldir(70.0, -28.0), ldir(-14.0, 28.0), ldir(6.0, 6.0), ldir(12.0, 0.0)]
    S_K = [tkit.unit((-0.08, 0.93, 0.36)), tkit.unit((-0.18, 0.98, 0.04)), rdir(88.0, 6.0), rdir(86.0, 2.0)]
    B_K = [tkit.unit((0.05, 0.25, -0.97)), tkit.unit((-0.05, 0.05, -1.0)), (0.0, -1.0, 0.0), (0.0, -1.0, -0.1)]
    U_KEYS = [(0.0, 0.0), (0.3, 0.0), (0.5, 1.0), (0.62, 1.0), (0.84, 2.0), (1.12, 3.0)]
    W_KEYS = [(0.0, 0.0), (0.27, 1.0), (1.14, 1.0), (1.52, 0.0)]

    def frame(t):
        p = copy(base)
        # the body: gathered in and hunched, then rearing up as the coat flares, then lunging at its command
        dip = curve(t, [(0.0, 0.0), (0.26, -1.3), (0.33, -1.25), (0.52, 1.7), (0.66, 1.4), (0.9, 0.2), (1.2, 0.3),
                        (1.55, 0.0)])
        p.pos("float", 0.0, dip, 0.0)
        fwd = curve(t, [(0.0, 0.0), (0.26, 4.5), (0.33, 4.2), (0.52, -8.5), (0.64, -7.5), (0.86, 7.5), (1.0, 6.2),
                        (1.18, 5.5), (1.55, 0.0)])
        lean(p, "float", fwd=fwd)
        lean(p, "body", fwd=0.5 * curve(t, [(0.0, 0.0), (0.28, 5.0), (0.35, 4.5), (0.55, -7.0), (0.68, -6.0),
                                            (0.9, 6.5), (1.2, 4.5), (1.58, 0.0)]),
             turn_left=curve(t, [(0.0, 0.0), (0.3, 3.0), (0.55, -2.0), (0.88, 9.0), (1.2, 7.0), (1.58, 0.0)]))
        # the head: glaring down as it gathers, thrown up with the flare, then fixed on its prey
        lean(p, "head", fwd=curve(t, [(0.0, 0.0), (0.28, 8.0), (0.35, 7.5), (0.56, -16.0), (0.7, -13.0),
                                      (0.92, -4.0), (1.25, -3.0), (1.6, 0.0)]),
             turn_left=curve(t, [(0.0, 0.0), (0.3, -2.0), (0.6, 3.0), (0.92, -7.0), (1.25, -5.0), (1.6, 0.0)]))
        # the sleeves and the scythe on their path, blended in and out of idle
        u = curve(t, U_KEYS)
        w = curve(t, W_KEYS)
        A = copy(p)
        arm(rig, A, "r", path(u - 0.04, R_UP, True), path(u - 0.08, R_FO, True))
        arm(rig, A, "l", path(u, L_UP, True), path(u - 0.06, L_FO, True))
        lean(A, "hand_r", fwd=curve(t, [(0.0, 0.0), (0.5, -6.0), (0.86, 10.0), (1.2, 6.0), (1.6, 0.0)]))
        lean(A, "hand_l", fwd=curve(t, [(0.0, 0.0), (0.5, -18.0), (0.9, -6.0), (1.3, 0.0)]))
        SC.hold(rig, A, path(u - 0.1, S_K, True), path(u - 0.1, B_K, True))
        q = blend(p, A, w, list(ARM_R) + list(ARM_L) + ["scythe"])
        for b, v in q.items():
            p[b] = v
        # the left fingers splay out wide as it flings; the right keep their grip
        fl = curve(t, [(0.0, 0.0), (0.3, 6.0), (0.5, -22.0), (0.7, -18.0), (1.1, -6.0), (1.5, 0.0)])
        for k in range(4):
            curl(rig, p, f"mist_l{k}_a", 0.6 * fl)
            curl(rig, p, f"mist_l{k}_b", fl)
        return p

    # the crows: an alarm as the coat gathers, then each springs off at its moment (and lands back if it was kept)
    meta = {"crows": 0.6}
    events = [("flap", 0.22, 0.62, 0.45)]
    for i in range(len(rig.crows)):
        tl = SEND_ORDER.get(i, 0.6 + 0.4 * i / max(len(rig.crows) - 1, 1))
        meta[f"crow_{i}"] = round(tl, 3)
        events.append(("launch", i, tl, min(0.62, T - 0.06 - tl)))
    flare = Wind(base=lambda t: (0.0, 0.9 * tkit.bump(t, 0.36, 0.52, 0.7, 0.95), 0.25 * tkit.bump(t, 0.7, 0.85, 0.95,
                                                                                                  1.15)),
                 gust=0.12, cycles=1, period=T, seed=11, up=0.3)
    return tkit.record(rig, "send_crows", T, frame, loop=False, start="idle", end="idle", settle=0.35, wind=flare,
                       crows=crowlife.Life("alert", events=events), meta=meta)


# ---------------------------------------------------------------- the rotten gourd


def lob(rig):
    T = LOB_T
    base = a_move.idle_pose(rig, 0.0)
    at0, S0, B0 = scythe_world(rig, base)
    cue = LOB_CUES
    # the right sleeve's path (model frame): 0 its guard (blended), 1 across the chest, 2 fingers in under the lapel,
    # 3 rummaging, 4 pulling out, 5 wound up over the shoulder, 6 the release (forward and high), 7 the follow-through
    R_UP = [None, tkit.unit((-0.62, -0.28, -0.73)), tkit.unit((-0.58, -0.24, -0.78)), tkit.unit((-0.6, -0.26, -0.76)),
            rdir(40.0, -18.0), rdir(-15.0, 48.0), rdir(70.0, 38.0), rdir(78.0, -14.0)]
    R_FO = [None, tkit.unit((0.86, 0.32, -0.40)), tkit.unit((0.88, 0.36, -0.31)), tkit.unit((0.87, 0.34, -0.35)),
            rdir(58.0, -6.0), rdir(-35.0, 72.0), rdir(84.0, 52.0), rdir(98.0, -22.0)]
    R_HD = [None, tkit.unit((0.62, 0.30, 0.72)), tkit.unit((0.45, 0.36, 0.82)), tkit.unit((0.5, 0.32, 0.80)),
            rdir(70.0, -30.0), rdir(-60.0, 55.0), rdir(92.0, 34.0), rdir(102.0, -38.0)]
    U_KEYS = [(0.0, 0.0), (0.24, 1.0), (cue["reach"], 2.0), (0.6, 3.0), (cue["gourd"] + 0.1, 4.0),
              (1.06, 5.0), (1.13, 5.0), (cue["release"], 6.0, "hit"), (1.42, 7.0)]
    W_KEYS = [(0.0, 0.0), (0.2, 1.0), (1.4, 1.0), (1.6, 0.0)]
    # the scythe: let go at 0.12 (it hangs there), snatched back at 1.58
    FREE_KEYS = [(0.0, 0.0), (0.06, 0.0), (0.16, 1.0), (1.52, 1.0), (1.62, 0.0)]

    def free_scythe(t):
        """Where the scythe hangs in the air on its own: where it was let go, settling a little, bobbing, turning."""
        bob = 0.55 * math.sin(2.0 * math.pi * (t - 0.12) / 1.3) * tkit.smooth((t - 0.1) / 0.3)
        sag = -0.6 * tkit.smooth((t - 0.1) / 0.35)
        turn = curve(t, [(0.0, 0.0), (0.15, 0.0), (0.9, 26.0), (1.5, 12.0), (1.62, 0.0)])
        tilt = curve(t, [(0.0, 0.0), (0.2, 0.0), (0.8, 3.5), (1.5, -1.5), (1.62, 0.0)])
        S = rotate(rotate(S0, (0.0, 1.0, 0.0), turn), (1.0, 0.0, 0.0), tilt)
        B = rotate(rotate(B0, (0.0, 1.0, 0.0), turn), (1.0, 0.0, 0.0), tilt)
        return at0 + np.array([0.0, sag + bob, 0.0]), S, B

    def frame(t):
        p = copy(base)
        u = curve(t, U_KEYS)
        w = curve(t, W_KEYS)
        # the body: a lean in as it reaches into itself, a twist back as it winds up, a lunge into the throw
        turn = curve(t, [(0.0, 0.0), (0.3, 6.0), (0.72, 5.0), (1.05, -16.0), (1.13, -17.0), (cue["release"], 6.0),
                         (1.42, 12.0), (1.7, 0.0)])
        fwd = curve(t, [(0.0, 0.0), (0.32, 4.0), (0.7, 3.0), (1.06, -7.0), (1.13, -7.5), (1.3, 7.0), (1.45, 5.0),
                        (1.75, 0.0)])
        lean(p, "float", fwd=fwd * 0.8, turn_left=turn * 0.45)
        lean(p, "body", fwd=fwd * 0.4, turn_left=turn * 0.55, left=curve(t, [(0.0, 0.0), (0.35, -3.0),
                                                                              (1.08, 4.0), (1.3, -3.0), (1.7, 0.0)]))
        p.pos("float", 0.0, curve(t, [(0.0, 0.0), (0.35, -0.6), (1.1, 0.9), (1.32, -0.8), (1.7, 0.0)]), 0.0)
        # the head: looking down at what it's doing, then up after the throw
        lean(p, "head", fwd=curve(t, [(0.0, 0.0), (0.3, 10.0), (0.75, 8.0), (1.05, -6.0), (1.3, -10.0),
                                      (1.55, -4.0), (1.8, 0.0)]),
             turn_left=curve(t, [(0.0, 0.0), (0.3, -8.0), (0.75, -6.0), (1.05, 6.0), (1.3, -4.0), (1.8, 0.0)]))
        # the right sleeve on its path (its first key: where idle has it)
        A = copy(p)
        up0, fo0 = a_move_dirs(rig, base, "r")
        hd0 = hand_dir(rig, base, "r")
        ru = [up0] + R_UP[1:]
        rf = [fo0] + R_FO[1:]
        rh = [hd0] + R_HD[1:]
        arm(rig, A, "r", path(u, ru, True), path(u - 0.05, rf, True))
        aim_hand(rig, A, "r", path(u - 0.09, rh, True))
        # the left sleeve: drawn in for balance as it reaches, then pointing at the target as it winds up
        L_UP = [None, ldir(24.0, -40.0), ldir(70.0, 8.0), ldir(4.0, -30.0)]
        L_FO = [None, ldir(40.0, -22.0), ldir(84.0, 14.0), ldir(20.0, -14.0)]
        lu0, lf0 = a_move_dirs(rig, base, "l")
        lv = curve(t, [(0.0, 0.0), (0.3, 1.0), (0.8, 1.0), (1.08, 2.0), (1.3, 2.0), (1.5, 3.0)])
        arm(rig, A, "l", path(lv, [lu0] + L_UP[1:], True), path(lv - 0.06, [lf0] + L_FO[1:], True))
        q = blend(p, A, w, list(ARM_R) + list(ARM_L))
        for b, v in q.items():
            p[b] = v
        # the right fingers: let go of the snath, spread to reach in, close round the gourd, fling it, close round
        # the snath again
        gf = curve(t, [(0.0, 0.0), (0.12, -30.0), (0.3, -10.0), (0.45, 6.0), (0.62, 0.0), (0.72, 4.0),
                       (1.13, 4.0), (cue["release"], -26.0), (1.4, -14.0), (1.54, -20.0), (1.62, 0.0)])
        for k in range(4):
            curl(rig, p, f"mist_r{k}_a", 0.7 * gf + 3.0 * tkit.bump(t, 0.4, 0.5, 0.55, 0.7) * math.sin(k + 7 * t))
            curl(rig, p, f"mist_r{k}_b", gf)
        # the scythe: held, then hanging free in the air, then snatched back
        f = curve(t, FREE_KEYS)
        if f > 1e-6:
            F = copy(p)
            at, S, B = free_scythe(t)
            SC.place(rig, F, at, S, B)
            q = blend(p, F, f, ["scythe"])
            p["scythe"] = q["scythe"]
        return p

    gin = (cue["gourd"] - 0.04, cue["gourd"] + 0.16)
    return tkit.record(rig, "lob", T, frame, loop=False, start="idle", end="idle", settle=0.3,
                       wind=a_move.IDLE_WIND,
                       crows=crowlife.Life("alert", events=[("flap", 1.05, 1.45, 0.45)]),
                       gourd=lambda t: 1.0 if cue["gourd"] <= t < cue["release"] else 0.0,
                       meta=dict(cue, gourd_inside=gin,
                                 allow=[("mist_r", "coat", 0.26, 0.86), ("hand_r", "coat", 0.26, 0.86)]))


def a_move_dirs(rig, p, side):
    """(upper, fore) directions (model frame) a sleeve has on pose p."""
    sg = 1.0 if side == "l" else -1.0
    k = np.array([sg, 1.0, 1.0])
    out = []
    for bone, rest in ((f"arm_{side}", a_move.SLEEVE_UPPER), (f"fore_{side}", a_move.SLEEVE_FORE)):
        R = tkit.world(rig.m, p, bone)[:3, :3]
        out.append(SC._gk(R @ SC._gk(rest * k)))
    return out[0], out[1]


def hand_dir(rig, p, side):
    sg = 1.0 if side == "l" else -1.0
    R = tkit.world(rig.m, p, f"hand_{side}")[:3, :3]
    return SC._gk(R @ SC._gk(a_move.SLEEVE_FORE * np.array([sg, 1.0, 1.0])))


# ---------------------------------------------------------------- the laugh


def laugh(rig):
    T = LAUGH_T
    base = a_move.idle_pose(rig, 0.0)
    LAUGH = 0.2
    # the sleeves' key poses (model frame): 0 the snicker (drawn in), 1 the laugh
    L_UP = [ldir(30.0, -62.0), tkit.unit((0.22, -0.78, -0.58))]
    L_FO = [ldir(70.0, -30.0), tkit.unit((-0.62, -0.08, -0.78))]
    L_HD = [ldir(80.0, -35.0), tkit.unit((-0.80, -0.15, -0.58))]
    R_UP = [rdir(20.0, -50.0), rdir(4.0, -2.0)]
    R_FO = [rdir(50.0, -22.0), rdir(14.0, 22.0)]
    S_K = [tkit.unit((-0.06, 0.97, 0.2)), tkit.unit((-0.3, 0.95, 0.05))]
    B_K = [tkit.unit((0.3, 0.0, -0.95)), tkit.unit((0.1, 0.1, -0.99))]
    U_KEYS = [(0.0, 0.0), (0.16, 0.0), (0.38, 1.0)]
    W_KEYS = [(0.0, 0.0), (0.14, 0.55), (0.36, 1.0), (1.36, 1.0), (1.82, 0.0)]

    def frame(t):
        p = copy(base)
        # rearing back with the laugh, settling forward as it dies
        back = curve(t, [(0.0, 0.0), (0.14, 3.5), (0.2, 3.5), (0.38, -11.0), (0.6, -10.0), (1.0, -8.5),
                         (1.35, -6.5), (1.75, 1.0), (2.0, 0.0)])
        lean(p, "float", fwd=back)
        lean(p, "body", fwd=0.55 * back + 2.0 * curve(t, [(0.0, 0.0), (0.14, 1.0), (0.24, 0.0)]))
        p.pos("float", 0.0, curve(t, [(0.0, 0.0), (0.14, -0.7), (0.4, 1.2), (1.2, 0.8), (1.8, -0.2), (2.0, 0.0)]),
              0.0)
        # the cackle: shoulders and coat shaking in bursts, the head bouncing, everything a beat behind the last
        s1 = shake(t, LAUGH, 1.55, 4.6, rise=0.08, fall=0.55)
        s2 = shake(t, LAUGH + 0.03, 1.6, 4.6, rise=0.08, fall=0.55, phase=-0.9)
        burst = 0.6 + 0.4 * math.cos(2.0 * math.pi * (t - LAUGH) / 0.66) ** 2
        p.pos("float", 0.0, 0.85 * s1 * burst, 0.0)
        lean(p, "body", fwd=1.6 * s2 * burst, left=0.9 * shake(t, LAUGH, 1.55, 2.3, 0.1, 0.55))
        lean(p, "head", fwd=curve(t, [(0.0, 0.0), (0.12, 7.0), (0.2, 7.5), (0.4, -26.0), (0.7, -24.0),
                                      (1.2, -19.0), (1.6, -6.0), (2.0, 0.0)]) + 3.2 * s2 * burst,
             left=curve(t, [(0.0, 0.0), (0.4, 6.0), (1.0, 3.0), (1.5, -2.0), (2.0, 0.0)]),
             turn_left=curve(t, [(0.0, 0.0), (0.14, -6.0), (0.4, 8.0), (1.3, 4.0), (2.0, 0.0)]))
        # the sleeves: the left clutching its middle, the right flinging the scythe up
        u = curve(t, U_KEYS)
        w = curve(t, W_KEYS)
        A = copy(p)
        arm(rig, A, "l", path(u, L_UP, True), path(u - 0.08, L_FO, True))
        aim_hand(rig, A, "l", path(u - 0.12, L_HD, True))
        arm(rig, A, "r", path(u - 0.03, R_UP, True), path(u - 0.09, R_FO, True))
        lean(A, "arm_l", fwd=1.5 * s2 * burst)
        lean(A, "arm_r", left=-2.4 * s1 * burst)
        SC.hold(rig, A, path(u - 0.12, S_K, True), path(u - 0.12, B_K, True))
        q = blend(p, A, w, list(ARM_R) + list(ARM_L) + ["scythe"])
        for b, v in q.items():
            p[b] = v
        # the scythe rattling in its grip with the laugh
        p.rot("scythe", 2.2 * s2 * burst, 0.0, 1.8 * s1 * burst)
        # the left fingers clutching (curled tight), the right still gripping
        cl = curve(t, [(0.0, 0.0), (0.2, 10.0), (0.42, 38.0), (1.4, 36.0), (1.8, 0.0)])
        for k in range(4):
            curl(rig, p, f"mist_l{k}_a", 0.7 * cl)
            curl(rig, p, f"mist_l{k}_b", cl)
        # the hat jolted up by each burst
        p.pos("hat", 0.0, 0.5 * max(0.0, s1) * burst, 0.0)
        return p

    return tkit.record(rig, "laugh", T, frame, loop=False, start="idle", end="idle", settle=0.3,
                       wind=a_move.IDLE_WIND,
                       crows=crowlife.Life("alert", events=[("flap", 0.22, 1.5, 0.55)]),
                       meta=dict(laugh=LAUGH))


NAMES = ('send_crows', 'lob', 'laugh')


def animations(rig):
    return {name: globals()[name](rig) for name in NAMES}
