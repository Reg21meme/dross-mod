"""
The Lord of the Flock's melee moves (animation.trickster.*): scythe swings. Both start and end on idle's first pose,
the scythe floating beside his lowered right sleeve (a_move.hover).

  swipe   (once 1.3)  his right sleeve rises and snatches the floating scythe out of the air, sliding down its snath to
                      its butt as he coils away to his right and raises it high out to his side (its blade hanging
                      behind it); at the top of the coil he whips it down and round into a wide flat reaping arc across
                      his front at a man's chest (hit1 0.42), the coat uncoiling after it and flung round, the left
                      sleeve and its lantern swung back out of its way; out on his left the blade rolls over the top in
                      his fingers and he backhands it straight back across his front the other way (hit2 0.78),
                      follows through out to his right, swings it up beside him, rolling it back over, lets it go
                      where it floats and drops his sleeve to his side
  swipe3  (once 1.9)  as swipe, then the backhand's swing carries him on round: the whole coat spins once to its right
                      (his head leading, spotting), the scythe held out at arm's length, blade outward, sweeping round
                      behind him and across his front again (hit3 1.18); he comes out of the spin with the scythe
                      raised beside him, spins it a full turn over in his fist at his side, lets it go floating there
                      and drops his sleeve. (1.9 s, the contract's 1.7: the twirl and the letting go need the room.)

The scythe is posed by its snath's direction (azimuth round him, elevation) and the blade's roll about the snath (0:
the blade leading a sweep to his left, flat; 180: leading a sweep to his right; 90: hanging down along the arc); the
right sleeve reaches with a two-bone solve to where the fist must be (in the body's own frame, so the coat's turn
carries it), its elbow kept nearly straight and bending up (the crows on the forearms sit just past the elbows), the
fist turned towards square across the snath. Every curve is smoothed in its speed too (smooth_curve), so nothing on a
spring is kicked.
"""
import math

import numpy as np

from . import a_move, crowlife, tkit
from . import rig as R
from . import scythe as SC
from .a_move import blend, copy, curl
from .tkit import curve, lean

SWIPE_T = 1.3

ARM_R = ("arm_r", "fore_r", "hand_r")
ARM_L = ("arm_l", "fore_l", "hand_l")
_K = {"l": np.array([1.0, 1.0, 1.0]), "r": np.array([-1.0, 1.0, 1.0])}
L_UP = float(np.linalg.norm(R.SLEEVE["el"] - R.SLEEVE["sh"]))
L_FO = float(np.linalg.norm(R.SLEEVE["cuff"] - R.SLEEVE["el"]))


# ---------------------------------------------------------------- small helpers


def ldir(phi, el=0.0):
    """A direction round the left side (Bedrock): 0 straight out to its left, 90 its front, -90 its back; el up."""
    a, e = math.radians(phi), math.radians(el)
    return np.array([math.cos(e) * math.cos(a), math.sin(e), -math.cos(e) * math.sin(a)])


def to_model(rig, p, v):
    """A direction in the body's own frame (as if it stood unturned) in the model's frame, on pose p."""
    Rb = tkit.world(rig.m, p, "body")[:3, :3]
    return tkit._b(Rb @ tkit._g(np.asarray(v, dtype=float)))


def snath(phi, el, rho):
    """(snath, blade) directions (model frame) from the snath's azimuth round him (tkit.azim: 0 his right, 90 his front,
    180 his left), its elevation, and the blade's roll about it (0: the blade along the way a sweep to his left goes,
    flat; 180: a sweep to his right; 90: down along the arc)."""
    S = tkit.azim(phi, el)
    a = math.radians(phi)
    T = np.array([math.sin(a), 0.0, -math.cos(a)])
    E = np.cross(S, T)
    r = math.radians(rho)
    return S, math.cos(r) * T + math.sin(r) * E


def snath_angles(S, B):
    """snath()'s (phi, el, rho) for a snath and blade direction."""
    el = math.degrees(math.asin(max(-1.0, min(1.0, S[1]))))
    phi = math.degrees(math.atan2(-S[2], -S[0]))
    a = math.radians(phi)
    T = np.array([math.sin(a), 0.0, -math.cos(a)])
    E = np.cross(S, T)
    rho = math.degrees(math.atan2(float(np.dot(B, E)), float(np.dot(B, T))))
    return phi, el, rho


def scythe_world(rig, p):
    """(grip point, snath, blade) of the scythe on pose p, in the model's frame (Bedrock)."""
    M = tkit.world(rig.m, p, "scythe")
    Rm = M[:3, :3]
    S = SC._gk(Rm @ SC._gk(SC.SNATH))
    B = SC._gk(Rm @ SC._gk(SC.BLADE))
    at = tkit.point(rig.m, p, "scythe", SC.GRIP)
    return at, S, B


def reach(rig, p, side, target, pole):
    """A two-bone solve: the sleeve's cuff on `target` (the model's frame), its elbow bending towards `pole`."""
    k = _K[side]
    sh = tkit.point(rig.m, p, f"arm_{side}", R.SLEEVE["sh"] * k)
    d = np.asarray(target, dtype=float) - sh
    D0 = float(np.linalg.norm(d))
    dh = d / max(D0, 1e-6)
    D = min(max(D0, abs(L_UP - L_FO) + 1.0), (L_UP + L_FO) * REACH)
    ca = (L_UP * L_UP + D * D - L_FO * L_FO) / (2.0 * L_UP * D)
    sa = math.sqrt(max(0.0, 1.0 - ca * ca))
    perp = np.asarray(pole, dtype=float) - np.dot(pole, dh) * dh
    perp = perp / max(float(np.linalg.norm(perp)), 1e-6)
    el = sh + L_UP * (ca * dh + sa * perp)
    cuff = sh + D * dh
    a_move.sleeve(rig, p, side, (el - sh) * k, (cuff - el) * k)
    return el, cuff


REACH = 0.995    # the most the sleeve stretches (of its full length: the crows by the elbows need it nearly straight)
BEND = 35.0      # the most the right wrist bends to hold the snath across the fist (degrees)


class Fist:
    """The right fist turned to hold the snath as it does in the guard: its own axis square across the snath."""

    def __init__(self, rig):
        # (as the statue holds it: the hand and the scythe unturned)
        self.rig = rig
        a = tkit.unit(tkit._g(a_move.SLEEVE_FORE * _K["r"]))
        b = tkit._g(SC.SNATH)
        b = tkit.unit(b - np.dot(b, a) * a)
        self.local = np.column_stack([a, b, np.cross(a, b)])

    def hold(self, p, H, S):
        """Turns hand_r so its axis points along H (made square to S) with the snath across it along S."""
        Sg = tkit.unit(tkit._g(S))
        F = tkit.unit(tkit._g(H))
        Hp = tkit.unit(F - np.dot(F, Sg) * Sg)
        # the wrist bends towards square across the snath, but never more than about BEND degrees
        ang = math.acos(max(-1.0, min(1.0, float(np.dot(F, Hp)))))
        if ang > 1e-6:
            bend = math.radians(BEND) * math.tanh(ang / math.radians(BEND))
            ax = tkit.unit(np.cross(F, Hp))
            Hg = tkit.axis_angle(ax, bend) @ F
        else:
            Hg = F
        self.bend = math.degrees(ang)
        S2 = tkit.unit(Sg - np.dot(Sg, Hg) * Hg)
        W = np.column_stack([Hg, S2, np.cross(Hg, S2)])
        Rw = W @ self.local.T
        Rp = tkit.world(self.rig.m, p, "fore_r")[:3, :3]
        e = tkit.euler_bedrock(Rp.T @ Rw, p.get3("hand_r")[0])
        p.get3("hand_r")[0] = list(e)


def _turn_between(e1, e2):
    D = tkit.rot3(e1).T @ tkit.rot3(e2)
    return math.degrees(math.acos(max(-1.0, min(1.0, (float(np.trace(D)) - 1.0) / 2.0))))


def land_on(a, ref, near=25.0, spin=120.0):
    """
    Every bone whose angles end the move written a turn (or the other set of angles) away from where idle starts gets
    the keys of its last stretch near that pose rewritten as near idle's angles as they can be, in an instant (two keys
    kanims.SWITCH apart: the same pose either side, so nothing moves): the game's blend into idle then turns nothing.
    """
    from knightkit import kanims
    for bone, chans in a.tracks.items():
        kf = chans.get("rotation")
        r = ref.get(bone)
        if not kf or r is None:
            continue
        r = r[0]
        if max(abs(x - y) for x, y in zip(kf[-1][1], r)) < spin:
            continue
        j = len(kf) - 1
        while j > 0 and _turn_between(kf[j - 1][1], r) <= near:
            j -= 1

        def best(v):
            c = [kanims._nearest(list(v), r), kanims._nearest(kanims._other(list(v)), r)]
            return min(c, key=lambda e: sum((x - y) ** 2 for x, y in zip(e, r)))

        new = [best(v) for _t, v in kf[j:]]
        if j == len(kf) - 1:
            t, v = kf[j]
            kf[j] = (t - kanims.SWITCH, v)
            kf.append((t, tuple(new[0])))
            continue
        t0 = kf[j][0]
        chans["rotation"] = kf[:j + 1] + [(t0 + kanims.SWITCH, tuple(new[0]))] +             [(t, tuple(nv)) for (t, _v), nv in zip(kf[j + 1:], new[1:])]


def tight(rig, p, t, keys):
    """The right fingers wrapped round the snath, gripping harder through the blows."""
    g = curve(t, keys)
    for k in range(4):
        curl(rig, p, f"mist_r{k}_a", 0.6 * g)
        curl(rig, p, f"mist_r{k}_b", g)


# ---------------------------------------------------------------- the combo


# Each key pose: (t, turn, phi, el, rho, hand x, y, z, -, -)
#   turn          degrees the coat is twisted to its own left (the float takes 42% of it, a beat ahead; the body the
#                 rest); a whole spin (swipe3) goes on the float alone (spin_keys)
#   phi, el, rho  the scythe (snath(); phi on top of the spin)
#   hand          where the right cuff is, in the body's own bind frame (so the coat's turn carries it)
#   (the last two unused: the left sleeve has its own keys, (t, (azimuth, elevation)) of ldir())
# None (G) for phi/el/rho or hand: the floating scythe's own, where idle has it (attach_keys carry the sleeve to it).
G = None


DIAG = None      # a list to collect (t, blade centre, wrist bend...) in, while tuning


def _mix(u, v, a):
    return tkit.unit((1.0 - a) * np.asarray(u) + a * np.asarray(v))


def smooth_curve(T, win=0.06, n=7):
    """curve() made smooth in its speed too: averaged over a short window (a box: the monotone cubic's corners in
    acceleration at its keys are rounded off, so nothing on a spring is kicked), the window shrinking to nothing at the
    move's two ends so it still starts and ends exactly on its keys."""
    offs = [(i / (n - 1) - 0.5) for i in range(n)]

    def sc(t, keys):
        h = min(win, 2.0 * t, 2.0 * (T - t))
        if h <= 1e-6:
            return curve(t, keys)
        return sum(curve(t + o * h, keys) for o in offs) / n

    def svc(t, keys):
        return tuple(sc(t, [(k[0], k[1][i]) for k in keys]) for i in range(3))

    return sc, svc


def _combo(rig, name, T, keys, left_keys, lean_keys, bob_keys, head_keys, grip_keys, w_keys, slide_keys, grab_keys,
           attach_keys, call_keys, crows, meta, extra=None, spin_keys=None, twirl_keys=None, lift_keys=None):
    """
    A run of scythe swings from idle's first pose back to it. The scythe floats beside him at the start (idle's hover):
    his right hand reaches out to it (`attach` 1: the sleeve's target and the scythe's way are the floating scythe's) and
    snatches it out of the air (`grab` 0 floating, 1 held); then the keys swing it; at the end it's brought back to where
    it floats, let go, and floats on into idle's hover while his sleeve drifts back to idle's (`w`).
    """
    base = a_move.idle_pose(rig, 0.0)
    L0 = np.array([0.77, -0.52, -0.37])
    fist = Fist(rig)
    off0 = SC.GRIP - R.SLEEVE["cuff"] * _K["r"]          # the cuff to the grip, as the statue holds it

    def tf(t):
        return t if t < 0.5 * T else t - T                # (the hover's own time: idle's at both ends)

    def hover_angles(t):
        _at, S, B = a_move.hover(tf(t))
        return snath_angles(S, B)

    def col(i):
        return [(k[0], hover_angles(k[0])[i - 2] if k[i] is None else k[i]) for k in keys]

    K_TURN = [(k[0], k[1]) for k in keys]
    K_PHI, K_EL, K_RHO = col(2), col(3), col(4)
    hk = [k for k in keys if k[5] is not None]
    K_H = []
    for k in keys:
        if k[5] is not None:
            K_H.append((k[0], (k[5], k[6], k[7])))
        else:
            near = min(hk, key=lambda q: abs(q[0] - k[0]))
            K_H.append((k[0], (near[5], near[6], near[7])))
    K_LA = [(k[0], tuple(L0) if k[1] is None else tuple(ldir(*k[1]))) for k in left_keys]

    sc, svc = smooth_curve(T)

    def left_dir(t):
        return tkit.unit(np.array(svc(t, K_LA)))

    def frame(t):
        p = copy(base)
        turn = sc(t, K_TURN)
        spin = sc(t, spin_keys) if spin_keys else 0.0
        spin_head = sc(t + 0.035, spin_keys) if spin_keys else 0.0     # (spinning, the head leads: it spots)
        lean(p, "float", turn_left=0.42 * sc(t + 0.045, K_TURN) + spin, fwd=sc(t, lean_keys[0]),
             left=sc(t, lean_keys[1]))
        lean(p, "body", turn_left=0.58 * sc(t + 0.02, K_TURN), fwd=0.5 * sc(t - 0.03, lean_keys[0]),
             left=-0.6 * sc(t - 0.03, lean_keys[1]))
        p.pos("float", 0.0, sc(t, bob_keys), 0.0)
        # the head keeps its eyes on its prey: turned back against the coat's turn, a beat late
        lean(p, "head", turn_left=-0.62 * sc(t - 0.07, K_TURN) + spin_head - spin, fwd=sc(t, head_keys),
             left=0.08 * sc(t - 0.07, K_TURN))
        if extra is not None:
            extra(t, p, turn)
        w, g, a = sc(t, w_keys), sc(t, grab_keys), sc(t, attach_keys)
        slide = sc(t, slide_keys)
        f_at, f_S, f_B = a_move.hover(tf(t))
        f_at = f_at - a_move.HOVER_OUT * sc(t, call_keys)       # (it drifts in to his hand as he reaches for it)
        k_S, k_B = snath(sc(t, K_PHI) + spin, sc(t, K_EL), sc(t, K_RHO))
        S = _mix(k_S, f_S, a)
        B = _mix(k_B, f_B, a)
        if twirl_keys:
            # the twirl: the scythe spun a whole turn over in his fist, about the line out to his right
            th = math.radians(sc(t, twirl_keys))
            if abs(th) > 1e-9:
                ax = to_model(rig, p, (-1.0, 0.0, 0.0))
                Rt = tkit.axis_angle(ax, th)
                S, B = Rt @ S, Rt @ B
        lift = np.array([0.0, sc(t, lift_keys), 0.0]) if lift_keys else np.zeros(3)
        # the sleeves on their keys (the right one's fist on the floating scythe while attached), blended in and out
        # of idle's
        A = copy(p)
        pole = to_model(rig, A, (-0.5, 0.55, 0.45))
        target = tkit.point(rig.m, A, "body", np.array(svc(t, K_H)))
        if a > 1e-6:
            el, cuff = reach(rig, A, "r", f_at - off0, pole)
            fist.hold(A, cuff - el, S)
            miss = f_at + lift + S * slide - SC.grip_point(rig, A)
            target = (1.0 - a) * target + a * (cuff + miss)
        el, cuff = reach(rig, A, "r", target, pole)
        fist.hold(A, cuff - el, S)
        lu = to_model(rig, A, left_dir(t))
        lf = to_model(rig, A, tkit.unit(left_dir(t - 0.02) + np.array([0.0, 0.12, -0.10])))
        a_move.sleeve(rig, A, "l", lu, lf)
        q = blend(p, A, w, list(ARM_R) + list(ARM_L))
        for b, v in q.items():
            p[b] = v
        # the scythe: floating where idle has it, or held (blended as he snatches it and lets it go)
        Hd = copy(p)
        SC.hold(rig, Hd, S, B, slide=slide)
        Fl = copy(p)
        SC.place(rig, Fl, f_at, f_S, f_B)
        p["scythe"] = blend(Fl, Hd, g, ["scythe"])["scythe"]
        tight(rig, p, t, grip_keys)
        if DIAG is not None:
            mid = tkit.point(rig.m, p, "scythe", SC.blade_points()[5][0])
            at, S1, _B1 = scythe_world(rig, p)
            DIAG.append((round(t, 3), name, mid, at, fist.bend, turn))
        return p

    a = tkit.record(rig, name, T, frame, loop=False, start="idle", end="idle", settle=0.3,
                    wind=a_move.IDLE_WIND, crows=crows, meta=meta, overrides=SPRINGS)
    land_on(a, tkit.STATES["idle"][1])
    return a


SPRINGS = {"fore": dict(freq=6.5, zeta=0.75), "hand": dict(freq=6.0, zeta=0.6)}   # (stiffer sleeves: the crows by the elbows)
SPRINGS.update({f"mist_r{k}_{j}": dict(freq=7.0, zeta=0.8) for k in range(4) for j in "ab"})   # (gripping fingers)
SPRINGS["fringe"] = dict(zeta=0.42, limit=80.0)
SPRINGS["sash_rag"] = dict(limit=85.0)     # (the epaulettes' fringes flung by the swings, never stopped dead)
ARM_CROWS = (1, 8, 9)                                # the crows on the forearms and the scythe shoulder: a grip, a little flap
BODY_CROWS = (0, 2, 3, 4, 5, 6, 7, 10)


SWIPE_KEYS = [
    # t      turn   phi    el    rho    hand                 left
    (0.00,   0.0,   G,     G,    G,     G, G, G,             G, G),
    (0.09,   3.0,   G,     G,    G,     G, G, G,             G, G),
    (0.30, -44.0, -12.0,  57.0,  95.0, -31.5, 71.0, -2.5,   58.0, -14.0),
    (0.42, -14.0, 105.0, -31.0,   5.0, -15.0, 59.0, -17.0, -30.0, -38.0),
    (0.53,  33.0, 161.0, -21.0, -12.0, -13.0, 62.0, -17.0, -40.0, -40.0),
    (0.61,  40.0, 168.0, -12.0, -96.0, -13.5, 64.0, -16.5, -40.0, -40.0),
    (0.67,  35.0, 162.0, -16.0, -180.0, -14.0, 63.0, -17.0, -35.0, -40.0),
    (0.78,  13.0, 126.0, -31.0, -180.0, -15.0, 59.0, -17.0, 10.0, -35.0),
    (0.90, -27.0,  36.0, -24.0, -180.0, -27.0, 63.0, -6.0,  55.0, -22.0),
    (0.99, -36.0,  24.0, -17.0, -175.0, -28.5, 64.0, -4.0,  58.0, -20.0),
    (1.13,  -8.0,   G,     G,    G,     G, G, G,             G, G),
    (1.30,   0.0,   G,     G,    G,     G, G, G,             G, G),
]


SWIPE_LEFT = [(0.0, G), (0.24, (38.0, -28.0)), (0.44, (-28.0, -40.0)), (0.63, (-34.0, -40.0)), (0.85, (35.0, -30.0)),
              (1.0, (42.0, -28.0)), (1.3, G)]


def swipe(rig):
    T = SWIPE_T
    lean_keys = ([(0.0, 0.0), (0.30, -4.5), (0.44, 6.0), (0.56, 4.0), (0.64, 3.0), (0.78, 7.0),
                  (0.93, 4.0), (1.3, 0.0)],
                 [(0.0, 0.0), (0.30, -3.2), (0.45, 4.0), (0.62, 3.0), (0.8, -3.5), (0.97, -3.0),
                  (1.3, 0.0)])
    bob = [(0.0, 0.0), (0.08, -0.4), (0.30, 1.4), (0.45, -1.2), (0.6, 0.3), (0.79, -1.2), (0.96, 0.4),
           (1.3, 0.0)]
    head = [(0.0, 0.0), (0.30, -4.0), (0.44, 6.0), (0.62, 3.0), (0.8, 6.0), (1.0, 2.0), (1.3, 0.0)]
    grip = [(0.0, 0.0), (0.05, -10.0), (0.11, 30.0), (0.3, 32.0), (0.42, 38.0), (0.6, 32.0), (0.78, 38.0), (1.0, 32.0),
            (1.14, 30.0), (1.2, -8.0), (1.3, 0.0)]
    w = [(0.0, 0.0), (0.09, 1.0), (1.16, 1.0), (1.3, 0.0)]
    slide = [(0.0, 0.0), (0.12, 0.0), (0.28, -7.0), (1.0, -7.0), (1.12, 0.0)]
    grab = [(0.0, 0.0), (0.06, 0.0), (0.11, 1.0), (1.14, 1.0), (1.2, 0.0)]
    attach = [(0.0, 1.0), (0.09, 1.0), (0.2, 0.0), (1.02, 0.0), (1.13, 1.0)]
    call = [(0.0, 0.0), (0.1, 0.85), (1.13, 0.85), (1.3, 0.0)]
    crows = crowlife.Life("alert", react=0.55, seed=3, events=[("flap", 0.34, 0.62, 0.5, BODY_CROWS), ("flap", 0.7, 1.0, 0.45, BODY_CROWS),
                                           ("flap", 0.3, 0.6, 0.25, ARM_CROWS), ("flap", 0.72, 0.98, 0.25, ARM_CROWS)])
    return _combo(rig, "swipe", T, SWIPE_KEYS, SWIPE_LEFT, lean_keys, bob, head, grip, w, slide, grab, attach, call, crows,
                  meta=dict(hit1=0.42, hit2=0.78, hits=[0.42, 0.78]))


SWIPE3_T = 1.9
SWIPE3_KEYS = [k for k in SWIPE_KEYS if k[0] <= 0.78 + 1e-9] + [
    # t      twist  phi*   el    rho    hand                 (left: SWIPE3_LEFT)    (*: on top of the spin)
    (0.92, -10.0,  57.0, -30.0, -180.0, -25.0, 62.0, -9.0,  G, G),
    (1.05, -12.0,  52.0, -35.0, -180.0, -25.0, 62.0, -9.0,  G, G),
    (1.18, -10.0,  35.0, -36.0, -180.0, -25.0, 62.0, -9.0,  G, G),
    (1.32,  14.0,  25.0,  10.0, -95.0,  -28.0, 65.0, -5.0,  G, G),
    (1.44,   6.0,   G,     G,    G,     G, G, G,             G, G),
    (1.62,  -3.0,   G,     G,    G,     G, G, G,             G, G),
    (1.90,   0.0,   G,     G,    G,     G, G, G,             G, G),
]
SWIPE3_LEFT = [k for k in SWIPE_LEFT if k[0] <= 0.85 + 1e-9] + [(1.0, (10.0, -10.0)), (1.25, (5.0, -8.0)),
                                                                (1.45, (30.0, -25.0)), (1.9, G)]


def swipe3(rig):
    T = SWIPE3_T
    lean_keys = ([(0.0, 0.0), (0.30, -4.5), (0.44, 6.0), (0.56, 4.0), (0.64, 3.0), (0.78, 7.0), (0.95, 4.0),
                  (1.18, 5.0), (1.34, -3.0), (1.55, 1.0), (1.9, 0.0)],
                 [(0.0, 0.0), (0.30, -3.2), (0.45, 4.0), (0.62, 3.0), (0.8, -3.5), (1.0, -6.0), (1.2, -6.0),
                  (1.36, 3.0), (1.6, 0.0), (1.9, 0.0)])
    bob = [(0.0, 0.0), (0.08, -0.4), (0.30, 1.4), (0.45, -1.2), (0.6, 0.3), (0.79, -1.2), (1.0, 1.2), (1.18, -0.6),
           (1.36, 1.0), (1.6, -0.2), (1.9, 0.0)]
    head = [(0.0, 0.0), (0.30, -4.0), (0.44, 6.0), (0.62, 3.0), (0.8, 6.0), (1.0, 3.0), (1.18, 6.0), (1.4, -4.0),
            (1.62, 2.0), (1.9, 0.0)]
    grip = [(0.0, 0.0), (0.05, -10.0), (0.11, 30.0), (0.3, 32.0), (0.42, 38.0), (0.6, 32.0), (0.78, 38.0),
            (1.0, 33.0), (1.18, 38.0), (1.4, 32.0), (1.77, 30.0), (1.83, -8.0), (1.9, 0.0)]
    w = [(0.0, 0.0), (0.09, 1.0), (1.79, 1.0), (1.9, 0.0)]
    slide = [(0.0, 0.0), (0.12, 0.0), (0.28, -7.0), (1.22, -7.0), (1.38, 0.0)]
    grab = [(0.0, 0.0), (0.06, 0.0), (0.11, 1.0), (1.77, 1.0), (1.83, 0.0)]
    attach = [(0.0, 1.0), (0.09, 1.0), (0.2, 0.0), (1.30, 0.0), (1.44, 1.0)]
    call = [(0.0, 0.0), (0.1, 0.85), (1.77, 0.85), (1.9, 0.0)]
    spin = [(0.0, 0.0), (0.80, 0.0), (0.92, -62.0), (1.05, -180.0), (1.18, -290.0), (1.32, -352.0), (1.44, -364.0),
            (1.60, -360.0)]
    twirl = [(0.0, 0.0), (1.42, 0.0), (1.48, -14.0), (1.74, 360.0)]
    lift = [(0.0, 0.0), (1.42, 0.0), (1.52, 9.0), (1.7, 9.0), (1.8, 0.0)]
    crows = crowlife.Life("alert", react=0.55, seed=3, events=[
        ("flap", 0.34, 0.62, 0.5, BODY_CROWS), ("flap", 0.7, 0.95, 0.45, BODY_CROWS),
        ("burst", 0.9, 1.45, [3, 5, 7]), ("flap", 0.9, 1.5, 0.5, [0, 2, 4, 6, 10]),
        ("flap", 0.3, 0.6, 0.25, ARM_CROWS), ("flap", 0.72, 1.4, 0.3, ARM_CROWS)])
    return _combo(rig, "swipe3", T, SWIPE3_KEYS, SWIPE3_LEFT, lean_keys, bob, head, grip, w, slide, grab, attach,
                  call, crows, meta=dict(hit1=0.42, hit2=0.78, hit3=1.18, hits=[0.42, 0.78, 1.18]),
                  spin_keys=spin, twirl_keys=twirl, lift_keys=lift)


NAMES = ('swipe', 'swipe3')


def animations(rig):
    return {name: globals()[name](rig) for name in NAMES}
