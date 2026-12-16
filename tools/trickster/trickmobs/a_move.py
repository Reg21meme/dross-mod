"""
The Lord of the Flock's movement animations (animation.trickster.*):

  dormant  (loop 4.0)  an ordinary scarecrow hanging on his home's post (trickmobs/post.py: behind him, its crossbar
                       across his back at his shoulders): his sleeves hung out over the crossbar, swept back to it and
                       sagging over it, its hands and fingers limp past its ends, its head bowed and lolled to one
                       side under its hat, its face dark (every animation's face: trickmobs/face.py); only the breeze
                       stirs its rags, the post creaks round a little, its crows preen
  wake     (once 2.4)  a twitch, then its head snaps up (eyes: its face lights, 0.5 s), a cackle shakes its head, a
                       shudder rolls down the coat, its crows burst up (crows, 0.8 s) and resettle, its sleeves swing
                       down into guard, it sinks a little and lifts off into its hover (free, 1.9 s) and settles into
                       idle
  idle     (loop 3.2)  hovering: a slow bob and a slow sway, the body leading, the skirt, tails, rags, sleeves, hat and
                       lantern following on their springs; its head looks slowly round; its fingers of mist flex; every
                       crow on its own
  glide    (loop 1.6)  leaning into its glide, sleeves trailing back, the skirt and tails streaming behind in the rush
                       of air, an undulation running down it, its crows hunkered against the wind
  dash     (loop 0.8)  the lunge: leaning hard, sleeves swept straight back, head thrust forward, the coat whipping
  hurt     (once 0.5)  a sharp flinch back and away, sleeves flung, the hat jolted, the tails whipping, its crows
                       gripping and flapping, then back to its hover

Every once-animation starts and ends at idle's first pose. The poses used by the other modules: idle_pose(rig, t),
dormant_pose, glide_pose (the primary bones only; the springs and crows are added by tkit.record).
"""
import math

import numpy as np

from . import crowlife, post as PO, tkit
from .tkit import Pose, Wind, curve, lean, loop_curve, ring, wave

IDLE_T = 3.2
GLIDE_T = 1.6
DASH_T = 0.8
DORMANT_T = 4.0
WAKE_T = 2.4
HURT_T = 0.5
WAKE_CUES = dict(eyes=0.5, crows=0.8, free=1.9)

SLEEVE_UPPER = tkit.unit(np.array([8.0, -5.0, -4.0]))     # each sleeve's upper and fore parts at rest (the left's)
SLEEVE_FORE = tkit.unit(np.array([8.0, -3.0, -6.0]))


# ---------------------------------------------------------------- shared posing helpers


def sleeve(rig, p, side, upper_dir, fore_dir, twist=0.0, fore_twist=0.0):
    """Points a sleeve: its upper part along `upper_dir`, its fore part along `fore_dir` (the left's Bedrock directions
    in the model's frame; the right's are mirrored), each by the shortest turn from the pose so far."""
    sg = 1.0 if side == "l" else -1.0
    k = np.array([sg, 1.0, 1.0])
    tkit.aim(rig.m, p, f"arm_{side}", SLEEVE_UPPER * k, np.asarray(upper_dir) * k, twist * sg)
    tkit.aim(rig.m, p, f"fore_{side}", SLEEVE_FORE * k, np.asarray(fore_dir) * k, fore_twist * sg)


def curl(rig, p, bone, deg):
    """Curls a finger of mist (or anything with a spring axis) `deg` degrees down (towards the palm), about the line
    square to it and the vertical."""
    s = rig.spring_of.get(bone)
    if s is None or abs(deg) < 1e-9:
        return
    a = np.cross(s.axis, [0.0, 1.0, 0.0])
    if np.linalg.norm(a) < 1e-6:
        return
    R = tkit.axis_angle(a, math.radians(-deg))          # (Bedrock space, right-handed)
    F = np.diag([-1.0, 1.0, 1.0])
    e = tkit.euler_bedrock(F @ R @ F)
    p.rot(bone, *e)


def fingers(rig, p, side, t, amp=6.0, base=0.0, period=IDLE_T, spread=0.0, cycles=1):
    """The four fingers of a sleeve flexing in a slow ripple (each a beat after the last), the tips more than the
    roots."""
    for k in range(4):
        ph = k * 0.11 + (0.0 if side == "l" else 0.37)
        w = wave(t, period / cycles, ph)
        curl(rig, p, f"mist_{side}{k}_a", base * 0.6 + amp * 0.5 * w)
        curl(rig, p, f"mist_{side}{k}_b", base + amp * wave(t, period / cycles, ph - 0.08))
        if spread:
            p.rot(f"mist_{side}{k}_a", 0.0, (k - 1.5) * spread * (1.0 if side == "l" else -1.0), 0.0)


def blend(pa, pb, w, bones=None):
    """Pose pa turned towards pose pb by w (0 pa, 1 pb, past 1 overshoots): rotations by the shortest way, positions
    and scales straight."""
    out = Pose()
    names = set(pa) | set(pb) if bones is None else bones
    zero = [[0.0, 0.0, 0.0], [0.0, 0.0, 0.0], [1.0, 1.0, 1.0]]
    for b in names:
        a = pa.get(b, zero)
        c = pb.get(b, zero)
        Ra = tkit.rot3(a[0])
        Rc = tkit.rot3(c[0])
        D = Ra.T @ Rc
        ang = math.acos(float(np.clip((np.trace(D) - 1.0) / 2.0, -1.0, 1.0)))
        if ang < 1e-9:
            R = Ra
        else:
            ax = np.array([D[2, 1] - D[1, 2], D[0, 2] - D[2, 0], D[1, 0] - D[0, 1]]) / (2.0 * math.sin(ang))
            R = Ra @ tkit.axis_angle(ax, ang * w)
        e = tkit.euler_bedrock(R, a[0])
        pos = [a[1][i] + (c[1][i] - a[1][i]) * w for i in range(3)]
        scl = [a[2][i] + (c[2][i] - a[2][i]) * w for i in range(3)]
        out[b] = [list(e), pos, scl]
    if bones is None:
        for b in set(pa) - set(out):
            out[b] = [list(v) for v in pa[b]]
    return out


def copy(p):
    q = Pose()
    for k, v in p.items():
        q[k] = [list(v[0]), list(v[1]), list(v[2])]
    return q


# ---------------------------------------------------------------- idle


IDLE_LOOK = [(0.0, -9.0), (0.5, -9.5), (1.3, 12.0), (1.95, 11.0), (2.75, -9.0)]


def idle_pose(rig, t, look=True):
    L = IDLE_T
    w = 2.0 * math.pi * t / L
    p = Pose()
    # the hover: a slow bob that lingers at its top, a slow sway round, the body a beat ahead of its weight
    p.pos("float", 0.0, 1.3 * math.sin(w) + 0.25 * math.sin(2 * w + 0.6), 0.0)
    lean(p, "float", fwd=1.1 * math.sin(w + 1.9), left=1.8 * math.sin(w + 0.5), turn_left=2.2 * math.sin(w + 2.7))
    lean(p, "body", fwd=-0.7 * math.sin(w + 0.9), left=-0.8 * math.sin(w + 1.3))
    # its head looks slowly round (holding on each side), bowed a little, cocking as it turns, steadied against the bob
    look_v = loop_curve(t, IDLE_LOOK, L) if look else 0.0
    lean(p, "head", fwd=3.0 + 0.9 * math.sin(w + 0.2), left=-0.22 * look_v + 1.0 * math.sin(w + 2.0),
         turn_left=look_v)
    # the sleeves drift, each on its own beat; the fingers flex
    lean(p, "arm_l", fwd=2.4 * math.sin(w + 0.4), left=1.8 * math.sin(w + 1.3))
    lean(p, "hand_l", fwd=3.0 * math.sin(w + 1.0))
    fingers(rig, p, "l", t, amp=7.0, base=4.0)
    # the right sleeve drifts loose like the left (its own beat); the scythe floats in the air beside it (the user,
    # November 29, 2026: "don't make him hold his scythe" when he isn't attacking)
    sleeve(rig, p, "r", FREE_UP, FREE_FO)
    lean(p, "arm_r", fwd=2.4 * math.sin(w + 2.1), left=-1.8 * math.sin(w + 2.9))
    lean(p, "hand_r", fwd=3.0 * math.sin(w + 2.6), left=-14.0)
    fingers(rig, p, "r", t, amp=6.0, base=-10.0)
    float_scythe(rig, p, t)
    return p


# ---------------------------------------------------------------- the floating scythe

# When he isn't attacking, his scythe hangs in the air beside his right hand on its own (the user, November 29, 2026:
# "make his scythe float in the air when he laughs ... same with the other animations like the idle animation, don't
# make him hold his scythe"): where his hand held it in the statue's pose, moved out to his right and a little up and
# forward, upright, its blade hooking in over the ground before him, bobbing and turning slowly on its own beat. Every
# animation that starts or ends at idle's first pose starts or ends with it there: an attack snatches it out of the
# air (scythe.hold) and lets it go back (blend towards float_scythe).
HOVER_OUT = np.array([0.0, -0.6, 0.0])     # (Bedrock units, the model's frame): it hangs where his hand held it, a
                                            # little lower (the lob's floating scythe: the user, "just copy that")


def hover(t, period=IDLE_T, k=1.0, root=(0.0, 0.0, 0.0)):
    """(grip point, snath, blade) of the floating scythe at time t (the model's frame), looping over `period`: the
    lob's floating scythe (the user's pick: "do you see the distance and the way the scythe moves when he does his
    lob, just copy that"): hanging where his hand held it, bobbing gently (two bobs a loop), turning lazily on the
    spot about its grip (0 to 26 degrees), tilting a little; `k` scales the drift; `root` the root bone's position
    (it rides with him when he sinks or falls)."""
    from . import scythe as SC
    w = 2.0 * math.pi * t / period
    turn = math.radians(k * (13.0 - 13.0 * math.cos(w)))
    tilt = math.radians(k * (1.0 + 2.5 * math.sin(w + 0.6)))
    def rot(v):
        v = np.asarray(v, dtype=float)
        c, s_ = math.cos(turn), math.sin(turn)
        v = np.array([c * v[0] + s_ * v[2], v[1], -s_ * v[0] + c * v[2]])
        c, s_ = math.cos(tilt), math.sin(tilt)
        return np.array([v[0], c * v[1] - s_ * v[2], s_ * v[1] + c * v[2]])
    S, B = rot(SC.SNATH), rot(SC.BLADE)
    at = SC.GRIP + HOVER_OUT + np.array([0.0, k * 0.55 * math.sin(2.0 * w), 0.0]) + np.asarray(root)
    return at, S, B


def float_scythe(rig, p, t, period=IDLE_T, k=1.0):
    """Keys the scythe onto pose p floating beside him (hover()), whatever his right hand is doing (key the hand's
    chain first)."""
    from . import scythe as SC
    root = p.get3("root")[1] if "root" in p else (0.0, 0.0, 0.0)
    at, S, B = hover(t, period, k, root)
    SC.place(rig, p, at, S, B)


def guard(rig, p, t, k=1.0):
    """The right sleeve's idle guard round the scythe (its own beat), and the scythe rocking in it."""
    w = 2.0 * math.pi * t / IDLE_T
    lean(p, "arm_r", fwd=1.6 * k * math.sin(w + 2.1), left=-1.2 * k * math.sin(w + 2.9))
    lean(p, "fore_r", fwd=1.2 * k * math.sin(w + 2.5))
    lean(p, "hand_r", fwd=2.0 * k * math.sin(w + 2.8))
    grip_fingers(rig, p, t)
    p.rot("scythe", 2.2 * k * math.sin(w + 3.1), -14.0 * k * loop_curve(t, SCYTHE_TOY, IDLE_T),
          1.6 * k * math.sin(w + 0.7))


SCYTHE_TOY = [(0.0, 0.0), (0.45, 0.15), (1.15, 1.0), (1.6, 0.95), (2.35, -0.55), (2.8, -0.5)]
GRIP_CURL = 34.0         # how far the right fingers curl round the snath


def grip_fingers(rig, p, t, amp=2.5, base=GRIP_CURL, period=IDLE_T):
    """The right sleeve's fingers of mist wrapped round the snath, flexing a little on it."""
    for k in range(4):
        ph = k * 0.11 + 0.37
        curl(rig, p, f"mist_r{k}_a", base * 0.75 + amp * 0.5 * wave(t, period, ph))
        curl(rig, p, f"mist_r{k}_b", base + amp * wave(t, period, ph - 0.08))


# his right sleeve while the scythe floats: lowered and drawn in towards his side, out of its way (the left's
# directions, mirrored by sleeve())
FREE_UP = tkit.unit(np.array([0.55, -0.80, -0.22]))
FREE_FO = tkit.unit(np.array([0.32, -0.82, -0.47]))


IDLE_WIND = Wind(gust=0.08, cycles=1, period=IDLE_T, seed=1)


def idle(rig):
    return tkit.record(rig, "idle", IDLE_T, lambda t: idle_pose(rig, t), loop=True, wind=IDLE_WIND,
                       crows=crowlife.Life("alert"))


# ---------------------------------------------------------------- glide and dash


def glide_pose(rig, t, L=GLIDE_T, strength=1.0, chain=None):
    w = 2.0 * math.pi * t / L
    k = strength
    p = Pose()
    # leaning into it, banking a little side to side, an undulation running down from the shoulders
    p.pos("float", 0.0, 0.9 * math.sin(2 * w + 0.4), 0.0)
    lean(p, "float", fwd=15.0 * k + 1.2 * math.sin(2 * w), left=3.2 * math.sin(w), turn_left=2.2 * math.sin(w + 0.6))
    lean(p, "body", fwd=4.0 * k + 1.6 * math.sin(2 * w - 0.9), left=-1.4 * math.sin(w - 0.5))
    # the head held up to look ahead, scanning
    lean(p, "head", fwd=-15.0 * k - 1.4 * math.sin(2 * w - 1.3), left=-1.6 * math.sin(w),
         turn_left=4.0 * math.sin(w + 1.0))
    # the sleeves trail back and down along its sides, fluttering
    for side, sg in (("l", 1.0), ("r", -1.0)):
        fl = 2.5 * math.sin(2 * w + (0.0 if side == "l" else 1.6))
        up = tkit.unit(np.array([0.62, -0.62, 0.48 + 0.04 * fl]))
        fo = tkit.unit(np.array([0.42, -0.58, 0.70 + 0.05 * fl]))
        sleeve(rig, p, side, up, fo)
        lean(p, f"hand_{side}", fwd=-8.0 + fl)
    fingers(rig, p, "l", t, amp=5.0, base=-6.0, period=L, cycles=2)
    fingers(rig, p, "r", t, amp=5.0, base=-6.0, period=L, cycles=2)
    lean(p, "hat", fwd=-5.0 * k)
    # the scythe flies along on its own at his right side, low, laid back in the rush of air so its top and blade
    # trail behind him, the blade turned out to his right; it rides his glide a beat late (bobbing with his
    # undulation, rocking with his bank)
    at = np.array([-36.0 + 0.9 * math.sin(w - 1.0), 41.0 + 1.3 * math.sin(2 * w - 1.1), -2.0 + 1.4 * math.sin(w - 0.8)])
    tilt = math.radians(55.0 + 3.0 * math.sin(2 * w - 1.5))
    S = tkit.unit(np.array([-0.08 + 0.03 * math.sin(w - 0.9), math.cos(tilt), math.sin(tilt)]))
    B0 = np.array([0.0, math.sin(tilt), -math.cos(tilt)])
    B = tkit.axis_angle(S, math.radians(75.0 + 6.0 * math.sin(w - 1.3))) @ B0
    place_scythe(rig, p, at, S, B, chain)
    return p


def place_scythe(rig, p, at, S, B, chain=None):
    """The scythe placed in the model's frame (scythe.place: grip at `at`, snath along S, blade along B), whatever his
    right hand is doing (pose its chain first); `chain` a dict keeping its last angles, so each frame's are kept nearest
    the last (a loop or a once-animation whose frames come in order)."""
    from . import scythe as SC
    if "scythe" not in rig.m.by_name:
        return
    prev = chain.get("prev") if chain is not None else None
    e = SC.place(rig, p, at, S, B, prev)
    if chain is not None:
        chain["prev"] = list(e)


def glide_wind(L, k=1.0):
    return Wind(base=(0.0, 0.12 * k, 1.25 * k), gust=0.32 * k, cycles=3, period=L, seed=3, up=0.3)


def glide(rig):
    chain = {}
    return tkit.record(rig, "glide", GLIDE_T, lambda t: glide_pose(rig, t, chain=chain), loop=True,
                       wind=glide_wind(GLIDE_T), crows=crowlife.Life("hunker", wind=glide_wind(GLIDE_T)))


def dash_pose(rig, t, chain=None):
    L = DASH_T
    w = 2.0 * math.pi * t / L
    p = Pose()
    p.pos("float", 0.0, 0.5 * math.sin(2 * w + 0.3), 0.0)
    lean(p, "float", fwd=29.0 + 2.0 * math.sin(2 * w), left=2.0 * math.sin(w))
    lean(p, "body", fwd=6.0 + 2.5 * math.sin(2 * w - 1.1), left=-1.2 * math.sin(w - 0.6))
    # head thrust forward at its prey
    lean(p, "head", fwd=-27.0 - 1.5 * math.sin(2 * w - 1.6), turn_left=1.5 * math.sin(w + 0.8))
    p.pos("head", 0.0, 0.0, -0.8)
    for side in ("l", "r"):
        fl = 2.0 * math.sin(2 * w + (0.0 if side == "l" else 1.8))
        sleeve(rig, p, side, tkit.unit(np.array([0.42, -0.42, 0.80 + 0.04 * fl])),
               tkit.unit(np.array([0.30, -0.36, 0.88 + 0.04 * fl])))
        lean(p, f"hand_{side}", fwd=-12.0 + fl)
    fingers(rig, p, "l", t, amp=4.0, base=-12.0, period=L, cycles=2)
    fingers(rig, p, "r", t, amp=4.0, base=-12.0, period=L, cycles=2)
    lean(p, "hat", fwd=-9.0)
    p.pos("hat", 0.0, -0.2, 0.0)
    # the scythe first: it flies out ahead of him on his right, its snath pointing the way he lunges, the blade at its
    # far end hooked in and down across his path (a reaping line he hurls himself in behind), surging with each beat
    surge = math.sin(2 * w - 0.4)
    at = np.array([-27.0 + 0.8 * math.sin(w + 0.3), 57.0 + 0.9 * math.sin(2 * w + 0.9), -26.0 - 3.4 * surge])
    S = tkit.unit(np.array([-0.14 + 0.02 * math.sin(w + 0.5), -0.06 + 0.025 * math.sin(2 * w + 2.0), -0.99]))
    B = tkit.axis_angle(S, math.radians(7.0 * math.sin(2 * w + 1.2))) @ np.array([0.80, -0.60, 0.0])
    place_scythe(rig, p, at, S, B, chain)
    return p


DASH_WIND = Wind(base=(0.0, 0.22, 2.3), gust=0.5, cycles=2, period=DASH_T, seed=5, up=0.35)


def dash(rig):
    chain = {}
    return tkit.record(rig, "dash", DASH_T, lambda t: dash_pose(rig, t, chain=chain), loop=True, wind=DASH_WIND,
                       crows=crowlife.Life("hunker", wind=DASH_WIND, react=0.7))


# ---------------------------------------------------------------- dormant


ARM_OUT = tkit.unit(np.array([1.0, -0.10, 0.06]))     # along an unseen crossbar, a little drooped (the field's rest)
FORE_OUT = tkit.unit(np.array([1.0, -0.20, 0.07]))    # the sleeve sagging towards its cuff
DORMANT_DROP = -3.6                                    # units lower than its hover: hung on its post (his
#                                                       sleeves resting on the crossbar's end posts, trickmobs/post.py)


def dormant_pose(rig, t, creak=True):
    L = DORMANT_T
    w = 2.0 * math.pi * t / L
    p = Pose()
    p.pos("float", 0.0, DORMANT_DROP, 0.0)
    # the pole creaking round in the breeze, the coat slumped forward on it
    lean(p, "float", fwd=0.6 * math.sin(w + 1.1) if creak else 0.0, left=0.7 * math.sin(w + 1.4) if creak else 0.0,
         turn_left=2.2 * math.sin(w + 0.3) if creak else 0.0)
    lean(p, "body", fwd=5.0)
    p.pos("body", 0.0, -0.6, 0.0)
    # head bowed and lolled to its own left, the hat tipped down over the face, the face dark
    lean(p, "head", fwd=13.0, left=13.0 + (0.8 * math.sin(w + 2.2) if creak else 0.0), turn_left=6.0)
    lean(p, "hat", left=2.0)
    # (the face dark and slack: face.face_dormant, keyed by tkit.record)
    # his sleeves hung out over his post's crossbar (trickmobs/post.py: it stands behind him, the crossbar across his
    # back at his shoulders), swept back to it and sagging over it, the hands hanging limp past its ends, the fingers
    # dangling
    for side in ("l", "r"):
        sleeve(rig, p, side, PO.ARM_HANG, PO.FORE_HANG)
        lean(p, f"hand_{side}", fwd=0.0, left=(-26.0 if side == "l" else 26.0))
    fingers(rig, p, "l", t, amp=2.0, base=34.0, period=L)
    fingers(rig, p, "r", t, amp=2.0, base=34.0, period=L)
    return p


# (the breeze from behind him and to one side: it never blows his hem back into his post; the skirt and the tails
# hang plumb under his slump rather than swinging back with it)
DORMANT_WIND = Wind(base=(0.10, 0.0, -0.05), gust=0.2, cycles=1, period=DORMANT_T, seed=7, up=0.2)
DORMANT_SPRINGS = {"mist": dict(g=0.5, freq=2.2), "fore": dict(g=0.0), "hand": dict(g=0.25), "skirt": dict(g=0.6),
                   "tail_back": dict(g=0.8), "tail_side": dict(g=0.7), "lantern_chain": dict(zeta=0.5, limit=30.0),
                   "lantern": dict(zeta=0.55, limit=30.0)}


def dormant(rig):
    return tkit.record(rig, "dormant", DORMANT_T, lambda t: dormant_pose(rig, t), loop=True, wind=DORMANT_WIND,
                       overrides=DORMANT_SPRINGS, crows=crowlife.Life("calm"), scythe=lambda t: 0.0,
                       meta=dict(post=True))


# ---------------------------------------------------------------- wake


def wake(rig):
    T = WAKE_T
    idle0 = lambda t: idle_pose(rig, t % IDLE_T)    # noqa: E731

    def frame(t):
        D = dormant_pose(rig, min(t, 0.9))            # (the creak dies away as it wakes)
        I = idle_pose(rig, (t - T) % IDLE_T)         # idle running so that it's at its start when the wake ends
        # how far each part has woken (0 dormant, 1 idle; past 1 overshoots)
        wh = tkit.overshoot((t - 0.36) / 0.17, 0.2) if t > 0.36 else 0.0
        wh_settle = tkit.smooth((t - 0.9) / 0.6)
        wa = tkit.overshoot((t - 0.85) / 0.55, 0.16) if t > 0.85 else 0.0
        wb = tkit.smooth((t - 0.55) / 0.45)
        wf = tkit.smooth((t - 1.1) / 0.9)
        p = Pose()
        # the head: a twitch, then snaps up past looking at you, the cackle, then into idle's look
        look_up = copy(I)
        for b in ("head",):
            look_up[b][0] = [-11.0, I[b][0][1] * 0.3, -4.0]
        head = blend(blend(D, look_up, wh, ["head"]), I, wh_settle, ["head"])
        p["head"] = head["head"]
        twitch = 2.5 * tkit.bump(t, 0.16, 0.2, 0.2, 0.3)
        cackle = ring(t, 0.62, 4.5, 4.0, 1.8)
        lean(p, "head", fwd=twitch + cackle, left=-0.5 * cackle)
        # (the face lights at `eyes`, its eyes snapping open: face.face_wake, keyed by tkit.record)
        # the body straightens as the shudder runs through it; the hover lifts off with a dip first
        body = blend(D, I, wb, ["body"])
        p["body"] = body["body"]
        fl = blend(D, I, wf, ["float"])
        p["float"] = fl["float"]
        dip = curve(t, [(0.0, 0.0), (1.0, 0.0), (1.28, -1.1), (1.72, 1.15), (2.05, 0.0)])
        p.pos("float", 0.0, dip * (1.0 - tkit.smooth((t - 2.0) / 0.4)), 0.0)
        shudder = ring(t, 0.55, 4.5, 3.6, 3.6)
        lean(p, "float", left=shudder, fwd=ring(t, 0.6, 3.8, 4.0, 2.0))
        lean(p, "body", left=-0.6 * ring(t, 0.64, 4.5, 3.6, 3.6))
        # the sleeves swing down from the crossbar into guard, the hands and fingers following
        # (the right sleeve's overshoot small: swinging down from the crossbar behind him, past idle's, its fingers
        # would go into the bombs on his hip)
        wa_r = tkit.overshoot((t - 0.85) / 0.55, 0.04) if t > 0.85 else 0.0
        for b in ("arm_l", "arm_r", "fore_l", "fore_r", "hand_l", "hand_r") + tuple(
                f"mist_{s_}{k}_{j}" for s_ in "lr" for k in range(4) for j in "ab"):
            q = blend(D, I, wa_r if b.endswith("_r") or b.startswith("mist_r") else wa, [b])
            p[b] = q[b]
        # (the sleeves lift a little off the crossbar as the head snaps up and the shudder runs through him, before
        # they swing down off it)
        off = 7.0 * tkit.smooth((t - 0.36) / 0.36) * (1.0 - min(wa, 1.0))
        lean(p, "arm_l", left=-off)
        lean(p, "arm_r", left=off)
        twitch_f = 9.0 * tkit.bump(t, 0.18, 0.22, 0.22, 0.34)
        curl(rig, p, "mist_l2_b", -twitch_f)
        curl(rig, p, "mist_r1_b", -0.7 * twitch_f)
        # the hat: tipped over the face, knocked up as the head snaps, settling on its spring
        hat = blend(D, I, tkit.smooth((t - 0.36) / 0.18), ["hat"])
        p["hat"] = hat["hat"]
        p.pos("hat", 0.0, 0.9 * tkit.bump(t, 0.42, 0.5, 0.52, 0.66), 0.0)
        # the last moments: idle itself, so the game's blend into it is seamless
        wi = tkit.smooth((t - 2.05) / 0.3)
        if wi > 0:
            p = blend(p, I, wi)
        return p

    del idle0
    return tkit.record(rig, "wake", T, frame, loop=False, start="dormant", end="idle", settle=0.4,
                       wind=Wind(base=(0.06, 0.0, 0.05), gust=0.14, cycles=1, period=T, seed=9),
                       crows=crowlife.Life("alert", events=[
                           ("burst", WAKE_CUES["crows"], 1.22, [c.i for c in rig.crows if c.i != 10]),
                           # (the lantern's crow flutters off it as his sleeve swings down off the crossbar, and
                           # lands back on it once he's in his hover)
                           _hop_off(rig, dormant_pose(rig, 0.0), 10, (24.0, 46.0, -24.0), WAKE_CUES["crows"],
                                    1.95)], react=0.5),
                       # (the skirt and tails hanging plumb as in the dormant: they never swing back into the post
                       # behind him as he shudders and lifts off it)
                       overrides={"hat_rag": dict(zeta=0.6), "skirt": dict(g=0.6), "tail_back": dict(g=0.8),
                                  "tail_side": dict(g=0.7), "fore": dict(inertia=0.08, freq=5.0, zeta=0.75),
                                  "hand": dict(inertia=0.12), "lantern_chain": dict(zeta=0.6, limit=26.0),
                                  "lantern": dict(zeta=0.6, limit=28.0)},
                       meta=dict(WAKE_CUES, post=True), scythe=lambda t: 0.0)


def _hop_off(rig, base, crow, spot, t_off, t_back):
    from .a_cast import hop_off
    return hop_off(rig, base, crow, spot, t_off, t_back, ease_out=0.3)


# ---------------------------------------------------------------- hurt


def hurt(rig):
    T = HURT_T
    base = idle_pose(rig, 0.0)

    def frame(t):
        p = copy(base)
        f = curve(t, [(0.0, 0.0), (0.06, 1.0, "hit"), (0.13, 0.82), (0.3, 0.12), (0.41, -0.06), (0.5, 0.0)])
        f2 = curve(t, [(0.0, 0.0), (0.085, 1.0, "hit"), (0.16, 0.8), (0.33, 0.1), (0.44, -0.05), (0.5, 0.0)])
        f3 = curve(t, [(0.0, 0.0), (0.075, 1.0, "hit"), (0.15, 0.7), (0.31, 0.05), (0.42, -0.08), (0.5, 0.0)])
        lean(p, "float", fwd=-9.0 * f, left=2.5 * f)
        p.pos("float", 0.0, 0.7 * f, 1.0 * f)
        lean(p, "body", fwd=-4.0 * f2, turn_left=7.0 * f2, left=-3.0 * f2)
        lean(p, "head", fwd=-14.0 * f3, turn_left=-9.0 * f3, left=6.0 * f3)
        lean(p, "arm_l", fwd=-7.0 * f2, left=11.0 * f2)
        lean(p, "arm_r", fwd=-7.0 * f2, left=-11.0 * f2)
        for side in ("l", "r"):
            for k in range(4):
                curl(rig, p, f"mist_{side}{k}_b", -18.0 * f3)
        lean(p, "hat", fwd=-4.0 * f)
        # the scythe floating beside him knocked back and round, then drifting back into its float
        fs = curve(t, [(0.0, 0.0), (0.07, 1.0, "hit"), (0.15, 0.85), (0.33, 0.1), (0.44, -0.07), (0.5, 0.0)])
        at, S, B = hover(0.0)
        N = tkit.unit(np.cross(S, B))
        R = tkit.axis_angle(S, math.radians(-9.0 * fs)) @ tkit.axis_angle(N, math.radians(-17.0 * fs))
        place_scythe(rig, p, at + np.array([-1.5, 1.2, 3.2]) * fs, R @ S, R @ B, chain)
        return p

    chain = {}
    return tkit.record(rig, "hurt", T, frame, loop=False, start="idle", end="idle", settle=0.18, wind=IDLE_WIND,
                       crows=crowlife.Life("alert", events=[("flap", 0.04, 0.46, 0.7)], react=0.7),
                       meta=dict(hits=[0.06, 0.07]))


# ---------------------------------------------------------------- all of them


NAMES = ("dormant", "idle", "glide", "dash", "wake", "hurt")


def animations(rig):
    """{name: Animation}, the loops first (the once-animations start from their states)."""
    out = {}
    out["dormant"] = dormant(rig)
    out["idle"] = idle(rig)
    out["glide"] = glide(rig)
    out["dash"] = dash(rig)
    out["wake"] = wake(rig)
    out["hurt"] = hurt(rig)
    return out
