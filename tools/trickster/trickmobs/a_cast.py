"""
The Lord of the Flock's casting moves (animation.trickster.*); his scythe floats in the air beside him (he only holds
it to attack: a_move.hover, float_scythe):

  send_crows  (once 1.6)  he gathers in, hunched; then the coat flares, he rears up with both sleeves flung out wide; and
                          he lunges forward like a command while his floating scythe swings round by itself to point its
                          blade down at his target, as his crows spring off him one after another (crows 0.6; each
                          crow_<i> its own moment from 0.6 to 1.0: the arms' and the lantern's first, then the
                          shoulders, the hat's brim round, the crown last); those the game didn't send flap up and land
                          back; then back into his hover
  lob         (once 1.8)  his scythe floating beside him, his right sleeve reaches in across his chest for a gourd bomb on his rope bandolier
                          (reach 0.35), closes round it, tugs it off (gourd 0.7: the bomb's gone from the rope), winds
                          up over his shoulder, the bomb swelling into the full rotten gourd, and lobs it overhand,
                          forward and high (release 1.25), follows through (a new bomb swells back onto the rope) and
                          settles back into his hover; the crows on his right shoulder and forearm hop off out of the
                          throwing arm's way as it winds up, and come back down onto their perches after the throw
  laugh       (once 2.0)  a snicker (hunched, shoulders up), then the laugh bursts out of him (laugh 0.2): he rears back,
                          head thrown back, the left sleeve clutching his middle (the lantern swinging from its wrist),
                          the right flung up and out, everything shaking with the cackle, the hat bobbing, the crows
                          flapping in alarm, his scythe floating beside him all the while; then he sags back into his
                          hover. (Played in the opening too, before the crows bring the scythe: the game hides it.)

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
LAUGH_SEED = 0          # (the perched crows' own clocks in the laugh)
LOB_CUES = dict(reach=0.35, gourd=0.7, release=1.25)
LOB_BODY_CROWS = (0, 2, 3, 4, 5, 6, 7, 8, 10)
CLUTCH_AT = np.array([-7.5, 64.0, -15.5])   # (his palm, clutching his middle in the laugh)
BOMB_SIZE = 0.78        # a bomb on his bandolier against the rotten gourd he throws (trickdesigns/crowcoat_base.BOMB_R)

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
    # (the elbows kept nearly straight and the arms no higher than the shoulders: the crows perched on the forearms and
    # shoulders are never pinched)
    R_UP = [rdir(30.0, -50.0), rdir(-2.0, -4.0), rdir(34.0, -12.0), rdir(36.0, -14.0)]
    R_FO = [rdir(44.0, -42.0), rdir(-6.0, 0.0), rdir(42.0, -9.0), rdir(44.0, -12.0)]
    L_UP = [ldir(30.0, -50.0), ldir(-8.0, -4.0), ldir(6.0, -12.0), ldir(10.0, -14.0)]
    L_FO = [ldir(44.0, -42.0), ldir(-12.0, 0.0), ldir(10.0, -9.0), ldir(14.0, -12.0)]
    CMD_S = rdir(74.0, 38.0)                        # the floating scythe at his command: its snath up and forward,
    CMD_B = tkit.unit((0.15, -0.55, -0.82))         # its blade hooking down at his prey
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
        q = blend(p, A, w, list(ARM_R) + list(ARM_L))
        for b, v in q.items():
            p[b] = v
        # the scythe floats beside him (he only holds it to attack), and at his command it swings round by itself to
        # point its blade at his prey, then drifts back into its hover
        at, S, B = a_move.hover(t, period=T)
        wc = curve(t, [(0.0, 0.0), (0.56, 0.0), (0.86, 1.0), (1.14, 0.9), (1.5, 0.0)])
        if wc > 1e-6:
            S = tkit.unit(S * (1.0 - wc) + CMD_S * wc)
            B = tkit.unit(B * (1.0 - wc) + CMD_B * wc)
            at = at + wc * np.array([0.0, -1.5, -4.0])
        SC.place(rig, p, at, S, B)
        # both hands' fingers splay out wide as he flings
        fl = curve(t, [(0.0, 0.0), (0.3, 6.0), (0.5, -22.0), (0.7, -18.0), (1.1, -6.0), (1.5, 0.0)])
        for side in ("l", "r"):
            for k in range(4):
                curl(rig, p, f"mist_{side}{k}_a", 0.6 * fl)
                curl(rig, p, f"mist_{side}{k}_b", fl)
        return p

    # the crows: an alarm as the coat gathers, then each springs off at its moment (and lands back if it was kept)
    meta = {"crows": 0.6}
    events = [("flap", 0.22, 0.62, 0.45)]
    for i in range(len(rig.crows)):
        tl = SEND_ORDER.get(i, 0.6 + 0.4 * i / max(len(rig.crows) - 1, 1))
        meta[f"crow_{i}"] = round(tl, 3)
        events.append(("launch", i, tl, min(0.62, T - 0.06 - tl), 0.0 if i == 7 else 0.4))
    flare = Wind(base=lambda t: (0.0, 0.9 * tkit.bump(t, 0.36, 0.52, 0.7, 0.95), 0.25 * tkit.bump(t, 0.7, 0.85, 0.95,
                                                                                                  1.15)),
                 gust=0.12, cycles=1, period=T, seed=11, up=0.3)
    events.append(("neutral", 1.3, 1.58))
    springs = {"fore": dict(freq=5.0, zeta=0.7, limit=35.0), "hand": dict(limit=40.0),
               "lantern_chain": dict(zeta=0.6), "lantern": dict(zeta=0.65)}
    return tkit.record(rig, "send_crows", T, frame, loop=False, start="idle", end="idle", settle=0.35, wind=flare,
                       overrides=springs, crows=crowlife.Life("alert", events=events, steady=28.0,
                                                               # (the crow on the hat's crown grips without crouching
                                                               # into it as the hat whips round at his command)
                                                               react_by={7: 0.35}), meta=meta)


# ---------------------------------------------------------------- the rotten gourd


def _sph(v):
    v = tkit.unit(v)
    return math.atan2(v[2], v[0]), math.asin(max(-1.0, min(1.0, v[1])))


def _dir(az, el):
    return np.array([math.cos(el) * math.cos(az), math.sin(el), math.cos(el) * math.sin(az)])


def reach_for(rig, p, target, seed, hold=None, iters=420):
    """
    (upper, fore, hand) directions (the model's frame) for the right sleeve that bring the gourd's spot in its fingers
    (rig.gourd_spot(), or `hold`) to `target` on pose p (its body already leaning as it will be): a small Nelder-Mead
    search from `seed` (three directions), kept near the seed so the arm stays natural.
    """
    from . import rig as R
    hold = R.gourd_spot() if hold is None else hold
    x0 = np.array([c for d in seed for c in _sph(d)])

    def dirs(x):
        return _dir(x[0], x[1]), _dir(x[2], x[3]), _dir(x[4], x[5])

    def cost(x):
        q = copy(p)
        u, f, h = dirs(x)
        arm(rig, q, "r", u, f)
        aim_hand(rig, q, "r", h)
        d = tkit.point(rig.m, q, "hand_r", hold) - target
        return float(d @ d) + 4.0 * float(np.sum((x - x0) ** 2))

    n = len(x0)
    pts = [x0] + [x0 + np.eye(n)[i] * 0.25 for i in range(n)]
    vals = [cost(x) for x in pts]
    for _ in range(iters):
        order = np.argsort(vals)
        pts = [pts[i] for i in order]
        vals = [vals[i] for i in order]
        c = np.mean(pts[:-1], axis=0)
        xr = c + (c - pts[-1])
        fr = cost(xr)
        if fr < vals[0]:
            xe = c + 2.0 * (c - pts[-1])
            fe = cost(xe)
            pts[-1], vals[-1] = (xe, fe) if fe < fr else (xr, fr)
        elif fr < vals[-2]:
            pts[-1], vals[-1] = xr, fr
        else:
            xc = c + 0.5 * (pts[-1] - c)
            fc = cost(xc)
            if fc < vals[-1]:
                pts[-1], vals[-1] = xc, fc
            else:
                pts = [pts[0]] + [pts[0] + 0.5 * (x - pts[0]) for x in pts[1:]]
                vals = [vals[0]] + [cost(x) for x in pts[1:]]
    best = pts[int(np.argmin(vals))]
    return dirs(best)


def lob(rig):
    T = LOB_T
    base = a_move.idle_pose(rig, 0.0)
    cue = LOB_CUES
    # the right sleeve's path (model frame): 0 its guard (blended), 1 coming in in front of the chest, 2 fingers round
    # the bomb on his bandolier (bomb_0), 3 the tug that plucks it, 4 pulling out, 5 wound up over the shoulder, 6 the
    # release (forward and high), 7 the follow-through. Keys 1-3 are worked out on the model (reach_for), so the
    # gourd in his fingers sits where the bomb is.
    R_UP = [None, None, None, None, rdir(40.0, -18.0), rdir(-15.0, 48.0), rdir(70.0, 38.0), rdir(78.0, -14.0)]
    R_FO = [None, None, None, None, rdir(58.0, -6.0), rdir(-35.0, 72.0), rdir(84.0, 52.0), rdir(98.0, -22.0)]
    R_HD = [None, None, None, None, rdir(70.0, -30.0), rdir(-60.0, 55.0), rdir(92.0, 34.0), rdir(102.0, -38.0)]
    seed = (tkit.unit((-0.58, -0.24, -0.78)), tkit.unit((0.88, 0.36, -0.31)), tkit.unit((0.45, 0.36, 0.82)))
    U_KEYS = [(0.0, 0.0), (0.24, 1.0), (cue["reach"], 2.0), (0.6, 3.0), (cue["gourd"] + 0.1, 4.0),
              (1.06, 5.0), (1.13, 5.0), (cue["release"], 6.0, "hit"), (1.42, 7.0)]
    W_KEYS = [(0.0, 0.0), (0.2, 1.0), (1.4, 1.0), (1.6, 0.0)]
    def body(t):
        """The body, head and hover at t (everything but the sleeves and the scythe)."""
        p = copy(base)
        # the body: a lean in as it reaches for the bomb, a twist back as it winds up, a lunge into the throw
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
        return p

    # (the bomb's middle, bind pose: the average of its rind's boxes)
    from trickdesigns import crowcoat_base as CB
    bomb_c = np.array(CB.BOMBS[0][1], dtype=float)
    keys = {}
    for k, tk, off in ((1, 0.24, np.array([-1.0, 2.5, -5.0])), (2, cue["reach"], np.zeros(3)),
                       (3, 0.6, np.array([-0.6, -0.8, -1.6]))):
        pb = body(tk)
        target = tkit.point(rig.m, pb, "bomb_0", bomb_c) + off
        keys[k] = reach_for(rig, pb, target, seed if k != 3 else keys[2])
    for k in (1, 2, 3):
        R_UP[k], R_FO[k], R_HD[k] = keys[k]

    def frame(t):
        p = body(t)
        u = curve(t, U_KEYS)
        w = curve(t, W_KEYS)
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
        # the scythe floats beside him (he only holds it to attack)
        a_move.float_scythe(rig, p, t, period=T)
        # the bomb he plucks: gone from the rope as it shows in his fingers; a new one swells back onto it as he
        # follows through
        k = bomb_scale(t)
        if k < 1.0 - 1e-9:
            p.get3("bomb_0")[2] = [k, k, k]
        return p

    def bomb_scale(t):
        if t < cue["gourd"]:
            return 1.0
        return tkit.overshoot(tkit.smooth((t - 1.42) / 0.3), 0.15) if t >= 1.42 else 0.0

    def gourd_scale(t):
        """The gourd in his fingers: from the bomb's size, swelling to the full rotten gourd he throws as he winds up."""
        if not cue["gourd"] <= t < cue["release"]:
            return 0.0
        return BOMB_SIZE + (1.0 - BOMB_SIZE) * tkit.smooth((t - cue["gourd"]) / 0.4)

    gin = (cue["gourd"] - 0.04, cue["gourd"] + 0.16)
    # (a stiffer right sleeve, as in the swings: it whips round less as it winds up and throws)
    # (and the lantern damped, as in send_crows: the left sleeve swinging out to balance the throw whipped it round
    # against its stops, the crow perched on it jerked with it)
    springs = {"fore_r": dict(freq=6.5, zeta=0.75), "hand_r": dict(freq=6.0, zeta=0.6),
               "lantern_chain": dict(zeta=0.6, limit=75.0), "lantern": dict(zeta=0.65, limit=60.0)}
    a = tkit.record(rig, "lob", T, frame, loop=False, start="idle", end="idle", settle=0.3,
                       wind=a_move.IDLE_WIND, overrides=springs,
                       crows=crowlife.Life("alert", react=0.55, seed=3, events=[
                           ("flap", 1.05, 1.45, 0.45, LOB_BODY_CROWS),
                           # (the crows on his right shoulder and forearm hop off out of the throwing arm's way as it
                           # winds up over the shoulder, hang beating their wings out behind his right side, and come
                           # back down once it has followed through)
                           hop_off(rig, base, 9, (-38.0, 72.0, 8.0), 0.72, 1.58, ease_out=0.28),
                           hop_off(rig, base, 1, (-30.0, 90.0, 16.0), 0.78, 1.56, ease_out=0.26)]),
                       gourd=gourd_scale,
                       meta=dict(cue, gourd_inside=gin,
                                 allow=[("mist_r", "coat", 0.26, 0.86), ("hand_r", "coat", 0.26, 0.86)]))
    # (every angle that ends a turn away from idle's start, the scythe's, rewritten to idle's: nothing spins in the
    # game's blend back to idle)
    from .a_melee import land_on
    land_on(a, tkit.STATES["idle"][1])
    return a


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


def hop_off(rig, base, crow, spot, t_off, t_back, ease_out=0.3, bob=0.8):
    """
    A crowlife "carry" event: the crow springs off its perch at t_off (out of a sleeve's way), flutters out to `spot`
    (its feet, Bedrock units, the model's frame) and hangs there beating its wings, bobbing, facing the way it sat, and
    comes back down onto its perch at t_back.
    """
    c = next(x for x in rig.crows if x.i == crow)
    F = np.diag([-1.0, 1.0, 1.0])
    Pg = tkit.world(rig.m, base, c.sits_on)[:3, :3]
    y = math.radians(c.yaw)
    f = F @ Pg @ F @ np.array([math.sin(y), 0.0, -math.cos(y)])
    face = tkit.unit(np.array([f[0], 0.0, f[2]]))
    spot = np.asarray(spot, dtype=float)
    ph = 0.37 * crow

    def where(t):
        b = math.sin(2.0 * math.pi * (1.6 * (t - t_off) + ph))
        return [dict(at=spot + np.array([0.0, bob * b, 0.0]), face=face, flap=1.0, glide=0.0, grip=0.0)]

    return ("carry", [crow], t_off, t_back, where, dict(ease_in=0.22, ease_out=ease_out))


# ---------------------------------------------------------------- the laugh


def laugh(rig):
    T = LAUGH_T
    base = a_move.idle_pose(rig, 0.0)
    LAUGH = 0.2
    # the sleeves (model frame): the snicker (drawn in, shoulders up), then the laugh: the left flung out wide and
    # straight (the lantern swinging from it), the right clutching his middle in front of his belly (clear of the bombs
    # on his bandolier, and well away from the floating scythe)
    L_UP = [ldir(34.0, -36.0), ldir(-12.0, 7.0)]
    L_FO = [ldir(44.0, -27.0), ldir(-16.0, 13.0)]
    r_up0 = rmir(a_move.FREE_UP)
    r_fo0 = rmir(a_move.FREE_FO)
    R_UP0 = tkit.unit(r_up0 + np.array([0.12, 0.06, -0.10]))
    R_FO0 = tkit.unit(r_fo0 + np.array([0.18, 0.08, -0.12]))
    peak = copy(base)
    lean(peak, "float", fwd=-10.0)
    lean(peak, "body", fwd=-5.5)
    R_CL = reach_for(rig, peak, CLUTCH_AT, (tkit.unit((-0.30, -0.86, -0.40)), tkit.unit((0.55, -0.25, -0.80)),
                                            tkit.unit((0.75, -0.25, -0.62))))
    U_KEYS = [(0.0, 0.0), (0.16, 0.0), (0.4, 1.0)]
    W_KEYS = [(0.0, 0.0), (0.14, 0.55), (0.36, 1.0), (1.22, 1.0), (1.66, 0.0)]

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
        # the sleeves on their paths, blended in and out of idle
        u = curve(t, U_KEYS)
        w = curve(t, W_KEYS)
        A = copy(p)
        arm(rig, A, "l", path(u, L_UP, True), path(u - 0.08, L_FO, True))
        lean(A, "hand_l", fwd=-16.0 * tkit.smooth((u - 0.4) / 0.6))
        arm(rig, A, "r", path(u - 0.04, [R_UP0, R_CL[0]], True), path(u - 0.1, [R_FO0, R_CL[1]], True))
        aim_hand(rig, A, "r", path(u - 0.14, [R_FO0, R_CL[2]], True))
        lean(A, "arm_l", fwd=1.5 * s2 * burst, left=1.2 * s1 * burst)
        lean(A, "arm_r", left=-1.4 * s1 * burst)
        q = blend(p, A, w, list(ARM_R) + list(ARM_L))
        for b_, v in q.items():
            p[b_] = v
        # the scythe floats beside him the whole time (the user, November 29, 2026: "make his scythe float in the air
        # when he laughs"), rattling a little with the cackle; one full bob over the laugh, so it starts and ends just
        # where idle has it
        a_move.float_scythe(rig, p, t, period=T, k=1.0 + 0.5 * s1 * s1 * burst)
        # the right fingers clutching (curled tight), the left splayed wide as it flings
        cl = curve(t, [(0.0, 0.0), (0.2, 6.0), (0.44, 40.0), (1.2, 37.0), (1.66, 0.0)])
        sp = curve(t, [(0.0, 0.0), (0.2, 6.0), (0.44, -24.0), (0.9, -16.0), (1.4, -8.0), (1.8, 0.0)])
        for k in range(4):
            curl(rig, p, f"mist_r{k}_a", 0.7 * cl)
            curl(rig, p, f"mist_r{k}_b", cl)
            curl(rig, p, f"mist_l{k}_a", 0.6 * sp)
            curl(rig, p, f"mist_l{k}_b", sp)
        # the hat jolted up by each burst
        p.pos("hat", 0.0, 0.35 * max(0.0, s1) ** 2 * burst, 0.0)
        return p

    # the crows flap in alarm; the one on his right forearm is startled off it and lands back once the arm lets go
    # (both forearm crows spring off with only a little crouch, and the left one lands back with only a little flare
    # and squash: crouched deep, or flared wide, its wing and belly pressed into the sleeve by its elbow)
    events = [("flap", 0.22, 1.5, 0.55), ("launch", 9, LAUGH + 0.05, 1.5, 0.35),
              ("launch", 8, LAUGH + 0.13, 1.45, 0.35, 0.35),
              ("neutral", 1.55, 1.95)]
    # (the hat damped, with room to rock with the cackle short of its cushion, which bounced it, and the crows on its
    # brim with it; the left forearm stiffer, so it doesn't fold onto the crow on it as the snicker draws the sleeve in)
    springs = {"fore": dict(freq=5.0, zeta=0.7), "fore_l": dict(freq=6.5, zeta=0.75),
               "hat_rag": dict(limit=85.0, zeta=0.55), "hat": dict(limit=30.0, zeta=0.7, inertia=0.06)}
    # (the right fingers clutching quickly, without the spring's overshoot that tipped them into a bomb on his rope)
    springs.update({f"mist_r{k}_{j}": dict(freq=7.0, zeta=0.8) for k in range(4) for j in "ab"})
    return tkit.record(rig, "laugh", T, frame, loop=False, start="idle", end="idle", settle=0.3,
                       wind=a_move.IDLE_WIND, overrides=springs, crows=crowlife.Life("alert", events=events, seed=LAUGH_SEED, steady=28.0),
                       meta=dict(laugh=LAUGH))


NAMES = ('send_crows', 'lob', 'laugh')


def animations(rig):
    return {name: globals()[name](rig) for name in NAMES}
