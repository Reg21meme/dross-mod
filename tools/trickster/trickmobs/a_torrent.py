"""
The Lord of the Flock's crow torrent (animation.trickster.torrent; BOSS_PLAN.md, round 2, M9):

  torrent  (once 2.6)  he rears back, his sleeves coming up to grip his lapels (the coat's front panels, coat_l and
                       coat_r, hinged at their outer edges: rig._coat_front), and rips the coat open wide (open 0.6),
                       the dark inside showing; he leans in over his prey, shaking as the crows pour out of him (pour
                       0.9 to stop 2.0: the game's torrent, from TORRENT_FROM), then hauls the coat shut and settles
                       back into his hover

His forearms' and lantern's crows hop off as his sleeves come in and come back after; his scythe drifts out of his
right sleeve's way.
"""
import math

import numpy as np

from . import a_melee as MEL, a_move, crowlife, scythe as SC, tkit
from .a_move import blend, copy, curl
from .tkit import Wind, curve, lean, ring

TORRENT_T = 2.6
TORRENT_CUES = dict(open=0.6, pour=0.9, stop=2.0)

OPEN = 80.0              # degrees each panel swings open about its hinge
TIP = 14.0               # degrees its top tips in towards the middle as it opens
TIP_SWING = 14.0         # and more half way, as its rope sweeps past the sleeve's root
# each lapel's grip (the panel's inner edge near its top, its rest place: the left's; the right's mirrored)
LAPEL = np.array([3.2, 72.0, -6.2])
VOID_MID = np.array([0.0, 66.2, -5.75])   # the middle of the open coat's dark inside (TORRENT_FROM)
CUFF_OFF = np.array([11.0, 4.0, -13.0])    # the cuff from the lapel it grips (out, up, forward: the fingers round it;
                                          # far enough forward that the lantern hangs clear of the coat's flared
                                          # front, 14 out under the chest)
SCYTHE_AWAY = np.array([-16.0, 2.0, -14.0])


def _k(side):
    return np.array([1.0 if side == "l" else -1.0, 1.0, 1.0])


def torrent(rig):
    T = TORRENT_T
    c = TORRENT_CUES
    base = a_move.idle_pose(rig, 0.0)
    # (the sleeves: their cuffs carried from idle's along a path to the lapels (U) and solved there every frame; the
    # pose blended in from idle's (W) only while the path is still at idle's cuff, so nothing swings the long way)
    W = [(0.0, 0.0), (0.12, 1.0), (2.46, 1.0), (2.6, 0.0)]
    U = [(0.0, 0.0), (0.4, 1.0), (2.18, 1.0), (2.46, 0.0)]
    # (the lapels as the hands hold them: they let go as the coat slams shut, so the slam's jolt stays in the coat)
    HELD = [(0.0, 0.0), (0.42, 0.0), (0.47, -0.04), (0.6, 1.0), (0.7, 1.03), (0.84, 1.0), (1.96, 1.0), (2.2, 0.0)]
    cuff0, pole0 = {}, {}
    for side in ("l", "r"):
        k = _k(side)
        sh = tkit.point(rig.m, base, f"arm_{side}", MEL.R.SLEEVE["sh"] * k)
        el = tkit.point(rig.m, base, f"fore_{side}", MEL.R.SLEEVE["el"] * k)
        cuff0[side] = tkit.point(rig.m, base, f"hand_{side}", MEL.R.SLEEVE["cuff"] * k)
        pole0[side] = tkit.unit(el - 0.5 * (sh + cuff0[side]))
    GRIP = [(0.0, 0.0), (0.24, 0.0), (0.38, 1.0), (2.12, 1.0), (2.26, 0.0)]
    OPENK = [(0.0, 0.0), (0.42, 0.0), (0.47, -0.04), (c["open"], 1.0, "hit"), (0.68, 1.04), (0.82, 0.985),
             (0.95, 1.0), (1.96, 1.0), (2.18, 0.0, "hit"), (2.23, -0.02), (2.3, 0.0)]
    # (the float's lean, then the body's: he rears back from the chest up, so the skirt doesn't swing forward into
    # the lantern)
    FWD = [(0.0, 0.0), (0.3, -4.0), (0.46, -5.0), (c["open"] + 0.02, -1.5), (0.86, 8.0), (c["pour"], 8.5),
           (1.95, 8.5), (2.2, 2.0), (2.6, 0.0)]
    BFWD = [(0.0, 0.0), (0.3, -9.0), (0.46, -10.0), (c["open"], -3.0), (0.88, 6.0), (c["pour"], 6.0),
            (1.95, 6.0), (2.22, 1.5), (2.6, 0.0)]

    def shake(t):
        """The shaking while the crows pour out of him: 0..1."""
        return tkit.smooth((t - c["pour"] + 0.1) / 0.2) * (1.0 - tkit.smooth((t - c["stop"] + 0.04) / 0.16))

    def frame(t):
        p = copy(base)
        fw = curve(t, FWD)
        s = shake(t)
        jx = s * (0.55 * math.sin(2.0 * math.pi * 7.3 * t) + 0.3 * math.sin(2.0 * math.pi * 11.1 * t + 1.3))
        jz = s * (0.45 * math.sin(2.0 * math.pi * 8.7 * t + 0.6) + 0.25 * math.sin(2.0 * math.pi * 12.9 * t + 2.1))
        lean(p, "float", fwd=fw + jz, left=jx + ring(t, c["open"], 1.6, 4.0, 2.0))
        lean(p, "body", fwd=curve(t - 0.03, BFWD) + 0.6 * jz, left=-0.5 * jx)
        p.pos("float", 0.0, curve(t, [(0.0, 0.0), (0.32, 1.6), (0.46, 1.8), (c["open"], 0.2), (0.9, -1.4),
                                      (1.95, -1.4), (2.3, 0.3), (2.6, 0.0)]), 0.0)
        # the head: thrown back as he rears, then down at his prey over the open coat, glaring, shaking
        lean(p, "head", fwd=curve(t, [(0.0, 0.0), (0.32, -10.0), (0.44, -10.5), (c["open"] + 0.04, -3.0), (0.88, -6.0),
                                      (1.95, -6.0), (2.24, 2.0), (2.6, 0.0)]) - 0.6 * jz,
             left=-0.8 * jx)
        # the coat ripped open: each panel swung out about its hinge
        k_open = curve(t, OPENK)
        # (each torn open about its hinge, its top tipped in a little, clear of the sleeve's root at the shoulder)
        kc = min(max(k_open, 0.0), 1.0)
        tip = TIP * kc + TIP_SWING * 4.0 * kc * (1.0 - kc)      # (more on the way: its rope sweeps past the sleeve)
        lean(p, "coat_l", turn_left=OPEN * k_open, left=-tip)
        lean(p, "coat_r", turn_left=-OPEN * k_open, left=tip)
        # (shifted in by as much as the tip swings its foot out, so the bomb on the left one stays clear of the
        # lantern)
        dx = 10.0 * math.sin(math.radians(tip))
        p.pos("coat_l", -dx, 0.0, 0.0)
        p.pos("coat_r", dx, 0.0, 0.0)
        # (where the hands hold the lapels: the panels at HELD's opening, not the slam's)
        H = copy(p)
        k_held = curve(t, HELD)
        lean(H, "coat_l", turn_left=OPEN * (k_held - k_open))
        lean(H, "coat_r", turn_left=-OPEN * (k_held - k_open))
        # the sleeves: up to the lapels, gripping them as the coat opens and shuts
        w = curve(t, W)
        if w > 1e-6:
            A = copy(p)
            u = curve(t, U)
            for side in ("l", "r"):
                k = _k(side)
                grip_at = tkit.point(rig.m, H, f"coat_{side}", LAPEL * k) + CUFF_OFF * k
                target = cuff0[side] + (grip_at - cuff0[side]) * u
                pole_g = MEL.to_model(rig, A, tkit.unit(np.array([1.0, 0.3, 0.25])) * k)
                pole = tkit.unit(pole0[side] * (1.0 - u) + pole_g * u)
                MEL.reach(rig, A, side, target, pole)
                # the fist turned in towards the lapel
                lean(A, f"hand_{side}", turn_left=(-1.0 if side == "l" else 1.0) * 8.0 * u)
            q = blend(p, A, w, list(MEL.ARM_R) + list(MEL.ARM_L))
            for b, v in q.items():
                p[b] = v
        g = curve(t, GRIP)
        for side in ("l", "r"):
            for k_ in range(4):
                curl(rig, p, f"mist_{side}{k_}_a", 18.0 * g)
                curl(rig, p, f"mist_{side}{k_}_b", 30.0 * g)
        # the floating scythe drifting out of his right sleeve's way, and back
        f_at, f_S, f_B = a_move.hover(t, period=T, k=0.6)
        aw = curve(t, [(0.0, 0.0), (0.3, 1.0), (2.3, 1.0), (2.6, 0.0)])
        SC.place(rig, p, f_at + SCYTHE_AWAY * aw, f_S, f_B)
        return p

    # (the coat's skirt and rags thrown about as the flock bursts out of him)
    wind = Wind(base=lambda t: (0.0, 0.15 * shake(t), -0.45 * shake(t)), gust=0.22, cycles=3, period=T, seed=31,
                up=0.3)
    # (stiff sleeves and gripping fingers, as the swipes'; the lantern held still enough not to swing back into the
    # bomb on the left panel as it's flung open)
    springs = dict(MEL.SPRINGS)
    springs.update({f"mist_l{k}_{j}": dict(freq=7.0, zeta=0.8) for k in range(4) for j in "ab"})
    springs.update({"lantern_chain": dict(zeta=0.85, limit=16.0), "lantern": dict(zeta=0.85, limit=16.0),
                    "hat": dict(zeta=0.72)})
    crows = crowlife.Life("alert", react=0.5, seed=33, events=[
        _hop(rig, base, 8, (40.0, 94.0, 26.0), 0.0, 2.54),
        _hop(rig, base, 9, (-40.0, 94.0, 26.0), 0.0, 2.55),
        _hop(rig, base, 10, (28.0, 50.0, 30.0), 0.0, 2.5),
        ("flap", c["open"] - 0.02, c["stop"] + 0.1, 0.7, [0, 1, 2, 3, 4, 5, 6, 7]), ("neutral", 2.3, 2.6)])
    return tkit.record(rig, "torrent", T, frame, loop=False, start="idle", end="idle", settle=0.3, wind=wind,
                       overrides=springs, crows=crows,
                       meta=dict(TORRENT_CUES, hits=[c["open"], 2.18]))


def _hop(rig, base, crow, spot, t_off, t_back):
    from .a_cast import hop_off
    return hop_off(rig, base, crow, spot, t_off, t_back, ease_out=0.28)


def torrent_from(rig, an):
    """TORRENT_FROM: the open coat's middle at `pour` (blocks, the model's frame as GOURD_RELEASE)."""
    pose = an.sample(TORRENT_CUES["pour"])
    return tkit.point(rig.m, pose, "body", VOID_MID) / 16.0


NAMES = ("torrent",)


def animations(rig):
    return {name: globals()[name](rig) for name in NAMES}
