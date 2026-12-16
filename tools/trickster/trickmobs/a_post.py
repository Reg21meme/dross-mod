"""
The Lord of the Flock on a scarecrow post (animation.trickster.*; BOSS_PLAN.md, round 2, M6 the Scarecrow Posts): the
post (trickmobs/post.py) stands behind him, its crossbar across his back at his shoulders, his sleeves hung out over it.

  posted  (loop 3.0)  hanging on the post like the dormant scarecrow, but awake: his sleeves draped over the crossbar,
                      the hands hanging limp past its ends (the fingers curling slyly now and then), the head up and the
                      eyes lit, a sly grin that comes and goes, the coat creaking round on the post in a slow sway, the
                      hat and the rags stirring; his head is left unturned (its yaw 0 throughout) so the game can turn
                      it after the nearest player; his scythe floats beside him as in idle
  spring  (once 0.7)  tears free: a shudder down the coat as the sleeves press on the bar, then he heaves them up off it
                      (free 0.24: clear of the post), surges forward out of it with a shriek and drops into his hover,
                      the sleeves swinging down into idle's; it ends on idle's first pose (the game sends him on)

Every frame of both keeps clear of the post (the audit's POST check).
"""
import math

import numpy as np

from . import a_move, crowlife, post as PO, tkit
from .a_move import blend, copy, curl, fingers, sleeve
from .a_cast import hop_off
from .a_laugh import CROW10_OFF
from .tkit import Pose, Wind, curve, lean, ring

POSTED_T = 3.0
SPRING_T = 0.7
SPRING_CUES = dict(free=0.24)


def hang_pose(rig, t, period, sway=1.0, head_up=1.0):
    """Hung on the post (dormant's slump and drop, the sleeves over the crossbar), the coat creaking round on it with
    `sway`; `head_up` 0 the dormant's lolled head, 1 raised and looking out (its yaw left at 0)."""
    w = 2.0 * math.pi * t / period
    p = Pose()
    # (hung at the dormant's height: the sleeves rest on the crossbar there)
    p.pos("float", 0.0, a_move.DORMANT_DROP + 0.12 * sway * math.sin(2.0 * w + 0.4), 0.0)
    # the post creaking round: mostly a turn (it barely moves the sleeves on the bar), a little lean
    lean(p, "float", fwd=0.35 * sway * math.sin(w + 1.1), left=0.22 * sway * math.sin(w + 1.4),
         turn_left=1.4 * sway * math.sin(w + 0.3))
    lean(p, "body", fwd=5.0)
    p.pos("body", 0.0, -0.6, 0.0)
    for side in ("l", "r"):
        sleeve(rig, p, side, PO.ARM_HANG, PO.FORE_HANG)
        lean(p, f"hand_{side}", left=(-26.0 if side == "l" else 26.0))
    # the head: dormant's lolled to its left, or raised, cocked a little, looking out (no yaw: the game turns it)
    hu = head_up
    lean(p, "head", fwd=13.0 * (1.0 - hu) + hu * (-1.5 + 0.8 * math.sin(w + 2.4)),
         left=13.0 * (1.0 - hu) + hu * (5.0 + 1.2 * math.sin(w + 0.9)), turn_left=6.0 * (1.0 - hu))
    lean(p, "hat", left=2.0 * (1.0 - hu) + 1.0 * hu)
    return p


def posted_pose(rig, t):
    L = POSTED_T
    p = hang_pose(rig, t, L)
    w = 2.0 * math.pi * t / L
    # the hands hang limp, the fingers curling now and then, slyly (the left a beat behind the right)
    curl_r = tkit.loop_curve(t, [(0.0, 0.0), (0.7, 0.0), (1.05, 1.0), (1.5, 0.85), (1.95, 0.0)], L)
    curl_l = tkit.loop_curve(t, [(0.0, 0.0), (1.4, 0.0), (1.8, 0.7), (2.3, 0.6), (2.7, 0.0)], L)
    fingers(rig, p, "r", t, amp=2.5, base=26.0 + 22.0 * curl_r, period=L)
    fingers(rig, p, "l", t, amp=2.5, base=26.0 + 16.0 * curl_l, period=L)
    lean(p, "hand_r", fwd=4.0 * curl_r)
    lean(p, "hand_l", fwd=3.0 * curl_l + 1.5 * math.sin(w + 2.0))
    # his scythe floating beside him, drifting lazily, as in idle
    a_move.float_scythe(rig, p, t, period=L, k=0.7)
    return p


POSTED_WIND = Wind(base=(0.06, 0.0, -0.04), gust=0.16, cycles=1, period=POSTED_T, seed=31, up=0.2)
# (the sleeves' fore and hand bones held as keyed: their sag rests on the crossbar; the limp hands and fingers a little
# heavier, as in the dormant)
POSTED_SPRINGS = {"fore": dict(g=0.0, inertia=0.1), "hand": dict(g=0.25), "mist": dict(g=0.5, freq=2.2),
                  "skirt": dict(g=0.6, limit=6.0), "tail_back": dict(g=0.8), "tail_side": dict(g=0.7),
                  "lantern_chain": dict(zeta=0.5, limit=30.0), "lantern": dict(zeta=0.55, limit=30.0)}


def posted(rig):
    return tkit.record(rig, "posted", POSTED_T, lambda t: posted_pose(rig, t), loop=True, wind=POSTED_WIND,
                       overrides=POSTED_SPRINGS, crows=crowlife.Life("alert", seed=12), meta=dict(post=True))


# ---------------------------------------------------------------- spring


def spring(rig):
    T = SPRING_T
    F = SPRING_CUES["free"]
    P0 = posted_pose(rig, 0.0)

    def frame(t):
        I = a_move.idle_pose(rig, (t - T) % a_move.IDLE_T)
        p = copy(P0)
        # the shudder as the coat gathers itself (a twist: it doesn't press the sleeves into the bar)
        sh = ring(t, 0.1, 9.0, 9.0, 1.0)
        lean(p, "float", turn_left=2.0 * sh)
        lean(p, "body", turn_left=-1.5 * sh,
             fwd=curve(t, [(0.0, 0.0), (0.12, 0.0), (F, -6.0), (0.4, 3.0), (0.55, 0.0)]))
        # the heave: up off the bar (up first: the sleeves lift clear of it before they swing forward), then the surge
        # forward out of it and down into his hover
        up = curve(t, [(0.0, 0.0), (0.1, 0.4), (F, 3.4, "hit"), (0.36, 2.6), (0.5, 0.4), (T, 0.0)])
        fwd = curve(t, [(0.0, 0.0), (0.12, 0.6), (F + 0.04, -3.2), (0.38, -4.6), (0.56, -1.0), (T, 0.0)])
        p.pos("float", 0.0, up, fwd)          # (on top of the hanging pose's drop)
        lean(p, "float", fwd=curve(t, [(0.0, 0.0), (0.1, 0.0), (F, 8.0), (0.38, 9.0), (0.56, 2.0), (T, 0.0)]))
        # the head snaps up and forward at his prey
        lean(p, "head", fwd=curve(t, [(0.0, -1.5), (0.13, -7.0), (F, 4.0), (0.4, 2.0), (T, 0.0)]),
             left=curve(t, [(0.0, 5.0), (0.12, 7.0), (F, -2.0), (0.45, 0.0)]))
        # the sleeves: heaved up off the bar (clear of it before anything leans), then swung forward and down into
        # idle's (below)
        lift = curve(t, [(0.0, 0.0), (0.03, 0.0), (F - 0.02, 1.0), (T, 1.0)])
        A = copy(p)
        for side in ("l", "r"):
            # (raised and drawn forward from the hanging sleeves)
            sleeve(rig, A, side, tkit.unit(PO.ARM_HANG + np.array([0.0, 0.32, -0.38])),
                   tkit.unit(PO.FORE_HANG + np.array([0.0, 0.5, -0.55])))
        for b in ("arm_l", "arm_r", "fore_l", "fore_r"):
            p[b] = blend(p, A, lift, [b])[b]
        # the fingers splay as they tear free
        sp = curve(t, [(0.0, 0.0), (0.1, 0.4), (F, 1.0), (0.45, 0.3), (T, 0.0)])
        for side in ("l", "r"):
            for k in range(4):
                curl(rig, p, f"mist_{side}{k}_b", -22.0 * sp)
        a_move.float_scythe(rig, p, t, period=POSTED_T, k=0.7)
        # into idle: everything eased onto it from the heave on (the sleeves last)
        wi = tkit.smooth((t - 0.24) / 0.42)
        wa = tkit.smooth((t - 0.3) / 0.36)
        q = blend(p, I, wi)
        for b in ("arm_l", "arm_r", "fore_l", "fore_r", "hand_l", "hand_r"):
            q[b] = blend(p, I, wa, [b])[b]
        return q

    wind = Wind(base=lambda t: (0.0, 0.0, -0.5 * tkit.bump(t, 0.18, 0.26, 0.36, 0.6)), gust=0.12, cycles=1, period=T,
                seed=33, up=0.3)
    # (the sleeves' fore and hand bones following the heave closely: lagging, they'd sag back into the bar)
    springs = {"fore": dict(g=0.0, inertia=0.05, freq=6.0, zeta=0.8), "hand": dict(inertia=0.1, freq=6.0, zeta=0.75)}
    return tkit.record(rig, "spring", T, frame, loop=False, start="posted", end="idle", settle=0.25, wind=wind,
                       overrides=springs,
                       crows=crowlife.Life("alert", events=[
                           # (the crows on his forearms and lantern spring off out of the heaving sleeves' way and
                           # come back down once he's in his hover; the shoulders' burst up over their perches)
                           hop_off(rig, P0, 8, (40.0, 80.0, 18.0), 0.0, 0.64, ease_out=0.24),
                           hop_off(rig, P0, 9, (-40.0, 80.0, 18.0), 0.0, 0.64, ease_out=0.24),
                           hop_off(rig, P0, 10, CROW10_OFF, 0.0, 0.66, ease_out=0.24),
                           ("burst", 0.06, 0.6, [0, 1]), ("flap", 0.08, 0.5, 0.8, [2, 3, 4, 5, 6, 7]),
                           ("neutral", 0.45, 0.68)],
                           react=0.7),
                       meta=dict(SPRING_CUES, post=True, hits=[F]))


NAMES = ("posted", "spring")


def animations(rig):
    return {name: globals()[name](rig) for name in NAMES}
