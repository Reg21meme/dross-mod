"""
The Lord of the Flock's death (animation.trickster.death, once 4.5 s, its last pose stays):

  0.0   the killing blow jolts it back
  0.3   scream: it rears up, head thrown back, sleeves flung out wide, shrieking and shaking, its floating scythe
        trembling beside it
  0.9   scatter: every crow springs off it at once (the game sends them flying away); the face's light starts to die
  1.15  the magic holding its scythe up fails: it tips over and clatters down beside it (it hits the ground, bounces
        twice and lies flat)
  ...   the empty coat sags, its sleeves hanging limp, its hover failing
  2.6   thud: it drops to the ground, then topples over onto its back, sleeves flopping out across the ground, rags
        splaying; the face's light is out
  3.4   hat: the hat, left hanging in the air as the head dropped away, has drifted down, rocking like a leaf, and
        lands over the dead face

It lies there (the game: 10 s, then a puff of straw).
"""
import math

import numpy as np

from . import a_move, crowlife, scythe as SC, tkit
from .a_move import copy, curl, sleeve
from .tkit import Pose, Wind, curve, lean, ring

DEATH_T = 4.5
CUES = dict(scream=0.3, scatter=0.9, thud=2.6, hat=3.4)
RELEASE = 1.15          # the scythe slips from the fingers
LAND = 1.62             # it hits the ground
LAND2 = 1.84            # (its second, smaller bounce lands)
HAT_OFF = 2.15          # the head drops away from under the hat
LIFT = 4.0              # how high it rears up (units)
SAG = -6.0              # how far its hover has failed before it drops
HOVER_Y = 60.0          # the float's pivot's height at its hover
H_LYING = 9.5           # ...lying on its back on the ground (its mantle's back on the ground)
TAIL_REACH = 45.0       # how far below that pivot its longest tails reach
FALL_FROM = 2.12        # it starts to fall over
TOPPLE = -85.0          # lying on its back (degrees)

# where its sleeves point (the left's, the model's frame), reared up / sagging / flopped on the ground
ARM_REAR = tkit.unit(np.array([0.95, 0.06, 0.30]))
FORE_REAR = tkit.unit(np.array([0.92, 0.16, 0.36]))
ARM_SAG = tkit.unit(np.array([0.55, -0.82, -0.12]))
FORE_SAG = tkit.unit(np.array([0.40, -0.90, -0.15]))
ARM_FLAT = tkit.unit(np.array([0.92, -0.10, 0.36]))
FORE_FLAT = tkit.unit(np.array([0.95, -0.12, 0.28]))

LANTERN_FLAT = tkit.unit(np.array([0.85, -0.04, 0.52]))   # the lantern lying out beyond the left hand
S_RAISE = tkit.unit(np.array([-0.30, 0.95, 0.06]))      # the scythe raised high as it screams
B_RAISE = tkit.unit(np.array([0.25, 0.10, -0.96]))
S_SAG = tkit.unit(np.array([-0.62, 0.78, -0.05]))       # tipping out as the arm fails
B_SAG = tkit.unit(np.array([0.10, 0.12, -0.99]))
LAND_AT = np.array([-47.0, 0.0, -6.0])                    # where its grip comes to rest (y worked out)
S_LAND = tkit.unit(np.array([-0.25, 0.0, 0.97]))          # lying flat: its snath pointing back past him,
B_LAND = tkit.unit(np.array([-0.97, 0.0, -0.25]))         # its blade out away from him (the nib up)


# ---------------------------------------------------------------- the coat (everything but the scythe and the hat)


def _set_arms(rig, p, weights):
    """Each sleeve by a blend of its reared, sagging and flat poses (directions in the model's frame, worked out on
    the pose's own body, so a sleeve lies on the ground whichever way the coat has fallen)."""
    poses = {}
    for key, (U, F) in (("rear", (ARM_REAR, FORE_REAR)), ("sag", (ARM_SAG, FORE_SAG)), ("flat", (ARM_FLAT, FORE_FLAT))):
        q = copy(p)
        for side in ("l", "r"):
            sleeve(rig, q, side, U, F)
        poses[key] = q
    bones = ("arm_l", "arm_r", "fore_l", "fore_r")
    # (blended in turn: base -> rear -> sag -> flat)
    cur = copy(p)
    for key in ("rear", "sag", "flat"):
        w = weights[key]
        if w > 1e-6:
            cur = a_move.blend(cur, poses[key], w, bones)
    for b in bones:
        if b in cur:
            p[b] = cur[b]


def _hang(rig, p, bone, d):
    """Keys a hanging bone (its bind pose hanging straight down, no turn of its own) to hang along d (Bedrock, the
    model's frame), turned the shortest way from hanging plumb in the model's frame, whatever its parent is doing.
    (tkit.aim turns it the shortest way from its parent's frame instead, and as the hand turns over, palm up, that turn
    nears a half turn and flips the lantern round its chain from one frame to the next.)"""
    from kit.geo import euler_bedrock
    par = rig.m[bone].parent
    Rp = tkit.world(rig.m, p, par.name)[:3, :3]
    W = tkit.min_rot(tkit.unit(_gk(np.array([0.0, -1.0, 0.0]))), tkit.unit(_gk(d)))
    p.get3(bone)[0] = list(euler_bedrock(Rp.T @ W))


def _smax(a, b, k=3.0):
    """A smooth max (no kink where a and b cross)."""
    return 0.5 * (a + b + math.sqrt((a - b) ** 2 + k * k))


def coat(rig, base, t):
    p = copy(base)
    # the blow, the rearing up, the scream held, the sag; then it falls over backwards onto the ground
    jolt = curve(t, [(0.0, 0.0), (0.06, 1.0, "hit"), (0.14, 0.7), (0.3, 0.0)])
    rear = curve(t, [(0.0, 0.0), (0.08, 0.05), (0.3, 1.0), (0.86, 1.0), (1.0, 0.9), (1.5, 0.3), (2.1, 0.0)])
    sag = curve(t, [(0.0, 0.0), (0.92, 0.0), (1.3, 0.35), (2.1, 1.0)])
    fall = curve(t, [(0.0, 0.0), (FALL_FROM, 0.0), (CUES["thud"], 1.0, "hit"), (DEATH_T, 1.0)])
    rock = ring(t, CUES["thud"], 2.2, 4.5, 1.0)
    top = fall
    shake = ring(t, CUES["scream"], 4.5, 1.6, 1.0) * (1.0 - tkit.smooth((t - 0.95) / 0.25))
    # its lean: back from the blow, back as it rears, slumped as it sags; over onto its back as it falls (gathering
    # speed like a felled tree), rocking once as it lands
    stand = -8.0 * jolt - 12.0 * rear + 14.0 * sag
    fwd = stand + (TOPPLE - stand) * fall - 4.0 * rock
    # its height: up as it rears, its hover failing as it sags; falling, its pivot comes down as low as its tails'
    # tips (on the ground) let it as it tips over (so they slide out along the ground), down to lying on its back
    h = HOVER_Y + LIFT * rear + SAG * sag + 0.8 * jolt
    h = h + (H_LYING - h) * fall
    reach = TAIL_REACH * max(math.cos(math.radians(fwd)), 0.0) + 3.0
    h = _smax(h, _smax(reach, H_LYING))
    p.pos("float", 0.0, h - HOVER_Y, 1.4 * jolt - 1.0 * rear)
    lean(p, "float", fwd=fwd, left=2.0 * shake - 3.0 * sag * (1.0 - top) + 4.0 * top,
         turn_left=-5.0 * sag * (1.0 - top) + 6.0 * top)
    lean(p, "body", fwd=-6.0 * rear + 9.0 * sag * (1.0 - top), left=1.2 * shake)
    # the head: snapped back, thrown back screaming, shaking; then lolling forward and over; lying, turned aside
    lean(p, "head", fwd=-14.0 * jolt - 30.0 * rear + 26.0 * sag * (1.0 - top) - 8.0 * top,
         left=3.0 * shake + 12.0 * sag * (1.0 - top) + 10.0 * top,
         turn_left=2.5 * ring(t, CUES["scream"] + 0.05, 4.0, 1.4, 1.0) + 18.0 * top)
    # the sleeves: flung up and out, then hanging limp, then flopped out across the ground
    _set_arms(rig, p, dict(rear=rear * (1.0 - sag), sag=sag * (1.0 - top), flat=top))
    for side in ("l", "r"):
        lean(p, f"arm_{side}", left=(1.0 if side == "l" else -1.0) * 2.0 * shake)
    lean(p, "hand_l", fwd=-10.0 * rear + 18.0 * sag * (1.0 - top))
    lean(p, "hand_r", fwd=-6.0 * rear + 16.0 * sag * (1.0 - top), left=10.0 * rear)
    # the lantern hangs plumb from the left hand (keyed: its springs have no gravity of their own here, so that it
    # can lie out along the ground once it's down rather than hanging into it)
    d = tkit.unit(np.array([0.0, -1.0, 0.0]) + (LANTERN_FLAT - np.array([0.0, -1.0, 0.0])) * top)
    _hang(rig, p, "lantern_chain", d)
    _hang(rig, p, "lantern", d)
    # the fingers: splayed as it screams, curled limp as it dies; the right ones letting go of the scythe
    open_r = curve(t, [(0.0, 0.0), (1.0, 0.0), (RELEASE + 0.02, 1.0), (1.5, 0.6), (2.6, 0.9)])
    for k in range(4):
        for j, part in (("a", 0.6), ("b", 1.0)):
            curl(rig, p, f"mist_l{k}_{j}", part * (-22.0 * rear + 30.0 * sag * (1.0 - top) + 8.0 * top))
            curl(rig, p, f"mist_r{k}_{j}", part * (-45.0 * open_r + 6.0 * top))
    # its face's light going out (a last flicker), the scream's shudder in the glow too
    s = curve(t, [(0.0, 1.0), (CUES["scatter"], 1.0), (1.35, 0.72), (1.5, 0.84), (2.15, 0.25), (CUES["thud"], 0.0)])
    p.get3("face_glow")[2] = [s, s, s]
    return p


# ---------------------------------------------------------------- a bone put where it must be in the model's frame


def _gk(v):
    return np.array([-v[0], v[1], v[2]], dtype=float)


def place_bone(rig, p, bone, at, Rw, pivot):
    """Keys `bone` (no rest turn) on pose p so its pivot is at `at` (Bedrock units, the model's frame) and it's turned
    by Rw (GeckoLib 3x3) from its bind pose, whatever its parents are doing."""
    from kit.geo import euler_bedrock
    par = rig.m[bone].parent.name
    P = tkit.world(rig.m, p, par)
    piv = _gk(pivot) / 16.0
    W = np.eye(4)
    W[:3, :3] = Rw
    W[:3, 3] = _gk(at) / 16.0 - Rw @ piv
    L = np.linalg.inv(P) @ W
    Rl = L[:3, :3]
    pos_g = L[:3, 3] - piv + Rl @ piv
    g = p.get3(bone)
    g[0] = list(euler_bedrock(Rl))
    g[1] = [-pos_g[0] * 16.0, pos_g[1] * 16.0, pos_g[2] * 16.0]


def _slerp(R0, R1, u):
    from scipy.spatial.transform import Rotation, Slerp
    rs = Rotation.from_matrix(np.stack([R0, R1]))
    return Slerp([0.0, 1.0], rs)([min(max(u, 0.0), 1.0)]).as_matrix()[0]


def _axis_turn(axis, deg):
    return tkit.axis_angle(_gk(axis), math.radians(deg))


# ---------------------------------------------------------------- the scythe


def _scythe_corners(rig):
    """Every corner of the scythe's boxes, bind pose (GeckoLib blocks)."""
    pts = []
    for c in rig.m["scythe"].cubes:
        C = c.cube_matrix()
        ox, oy, oz = c.origin
        w, h, d = c.size
        for x in (-(ox + w) / 16.0, -ox / 16.0):
            for y in (oy / 16.0, (oy + h) / 16.0):
                for z in (oz / 16.0, (oz + d) / 16.0):
                    pts.append((C @ np.array([x, y, z, 1.0]))[:3])
    return np.array(pts)


def _lowest(corners, Rw, at):
    """The lowest point (units) of the scythe with its grip at `at` turned by Rw."""
    piv = _gk(SC.GRIP) / 16.0
    q = (Rw @ (corners - piv).T).T + _gk(at) / 16.0
    return float(q[:, 1].min()) * 16.0


class ScytheFall:
    """The scythe's path once it's let go: from where the hand left it, tipping out and falling, hitting the ground
    (its lowest point never under it), two bounces, lying flat."""

    def __init__(self, rig, held_pose_at):
        self.rig = rig
        self.corners = _scythe_corners(rig)
        p0 = held_pose_at(RELEASE)
        p1 = held_pose_at(RELEASE - 0.025)
        M0 = tkit.world(rig.m, p0, "scythe")
        M1 = tkit.world(rig.m, p1, "scythe")
        self.R0 = M0[:3, :3]
        self.at0 = tkit.point(rig.m, p0, "scythe", SC.GRIP)
        self.v0 = (self.at0 - tkit.point(rig.m, p1, "scythe", SC.GRIP)) / 0.025
        self.R1 = SC.turn_to(S_LAND, B_LAND)
        land = LAND_AT.copy()
        land[1] = 0.0
        land[1] = 0.25 - _lowest(self.corners, self.R1, land)
        self.at1 = land
        self.tip = None

    def at(self, t):
        T = LAND - RELEASE
        if t <= LAND:
            u = (t - RELEASE) / T
            # tipping out and over, faster as it falls
            R = _slerp(self.R0, self.R1, u * u * (1.6 - 0.6 * u))
            # falling: from the hand's own motion, gathering speed, onto its resting spot
            a = self.at0 + self.v0 * (t - RELEASE) * (1.0 - u) ** 2
            a = a + (self.at1 - a) * (u * u)
            a = np.array(a)
        else:
            R = self.R1
            a = self.at1.copy()
            # two bounces on its heavy blade end, its butt kicking up, then still; it skids out a little
            tb = t - LAND
            amp = 7.0 if t < LAND2 else 2.2
            ph = tb / (LAND2 - LAND) if t < LAND2 else (t - LAND2) / 0.14
            b = amp * math.sin(math.pi * min(ph, 1.0)) if ph < 1.0 else 0.0
            side = tkit.unit(np.cross(S_LAND, np.array([0.0, 1.0, 0.0])))
            Rb = _axis_turn(side, b)
            top = self.at1 + S_LAND * (SC.TOP + 6.0)
            R = Rb @ R
            # (turned about its blade end: where it stays on the ground)
            a = top + SC._gk(Rb @ SC._gk(a - top))
            a = a + B_LAND * (-1.8 * tkit.smooth(tb / 0.35))
            # a little rattle as it settles
            R = _axis_turn(S_LAND, 1.5 * ring(t, LAND, 5.0, 9.0, 1.0)) @ R
        # never under the ground: whatever touches it first stays on it
        low = _lowest(self.corners, R, a)
        if low < 0.25:
            a = a + np.array([0.0, 0.25 - low, 0.0])
        return a, R


# ---------------------------------------------------------------- the hat


class HatDrift:
    """The hat, left in the air as the head drops away, rocks down like a leaf onto the dead face."""

    def __init__(self, rig, coat_at):
        m = rig.m
        p0 = coat_at(HAT_OFF)
        self.R0 = tkit.world(m, p0, "hat")[:3, :3]
        self.at0 = tkit.point(m, p0, "hat", HAT_PIVOT)
        pf = coat_at(DEATH_T)
        face = tkit.point(m, pf, "head", np.array([0.0, 86.5, -8.0]))
        Rh = tkit.world(m, pf, "head")[:3, :3]
        up = SC._gk(Rh @ SC._gk(np.array([0.0, 0.0, -1.0])))        # the way the face looks (up, lying)
        self.at1 = face + up * 2.5
        # lying over the face: its crown towards where the face looks, a little askew
        self.R1 = _axis_turn(np.array([0.0, 1.0, 0.0]), 25.0) @ tkit.min_rot(np.array([0.0, 1.0, 0.0]), _gk(up))

    def at(self, t):
        u = (t - HAT_OFF) / (CUES["hat"] - HAT_OFF)
        u = min(max(u, 0.0), 1.0)
        # it hangs a moment as the head drops away from under it, then falls, faster, onto the face
        k = curve(t, [(HAT_OFF, 0.0), (HAT_OFF + 0.25, 0.04), (CUES["hat"], 1.0, "hit"), (DEATH_T, 1.0)])
        a = self.at0 + (self.at1 - self.at0) * k
        # rocking down like a leaf: swaying side to side, tipping with each sway
        env = math.sin(math.pi * u) if t < CUES["hat"] else 0.0
        sway = math.sin(2.0 * math.pi * 1.6 * (t - HAT_OFF))
        a = a + np.array([3.2 * sway * env, 0.0, 1.2 * sway * env])
        R = _slerp(self.R0, self.R1, tkit.smooth(u))
        R = _axis_turn(np.array([0.0, 0.0, 1.0]), -16.0 * sway * env) @ R
        # landing: a small rock and settle
        R = _axis_turn(np.array([1.0, 0.0, 0.0]), 4.0 * ring(t, CUES["hat"], 3.0, 6.0, 1.0)) @ R
        return a, R


HAT_PIVOT = np.array([0.0, 96.0, 0.5])


# ---------------------------------------------------------------- the death


def death(rig):
    T = DEATH_T
    base = a_move.idle_pose(rig, 0.0)
    S0, B0 = _scythe_dirs(rig, base)
    cache = {}

    def coat_at(t):
        key = round(t, 5)
        if key not in cache:
            cache[key] = coat(rig, base, t)
        return copy(cache[key])

    def held(t):
        """The coat with the scythe still floating beside it (he only held it to attack): trembling as he shrieks,
        then sinking and tipping as the magic that holds it up fails."""
        p = coat_at(t)
        root = p.get3("root")[1] if "root" in p else (0.0, 0.0, 0.0)
        at, S, B = a_move.hover(t, root=root)
        sg = curve(t, [(0.0, 0.0), (0.9, 0.0), (RELEASE, 1.0)])
        S = tkit.unit(S + (S_SAG - S) * sg)
        B = tkit.unit(B + (B_SAG - B) * sg)
        shake = ring(t, CUES["scream"], 4.5, 1.6, 1.0) * (1.0 - tkit.smooth((t - 0.95) / 0.25))
        S = tkit.unit(S + np.array([0.05 * shake, 0.0, 0.03 * shake]))
        at = at + np.array([0.0, -2.5 * sg, 0.0])
        SC.place(rig, p, at, S, B)
        return p

    fallp = ScytheFall(rig, held)
    hat = HatDrift(rig, coat_at)
    hat_rest = coat_at(0.0)
    del hat_rest

    def frame(t):
        if t < RELEASE:
            p = held(t)
        else:
            p = coat_at(t)
            a, R = fallp.at(t)
            SC.place(rig, p, a, SC._gk(R @ SC._gk(SC.SNATH)), SC._gk(R @ SC._gk(SC.BLADE)))
        # the hat: on the head (bobbing with the scream) until the head drops away, then drifting down
        if t < HAT_OFF:
            bob = ring(t, CUES["scream"], 4.5, 1.8, 1.0) * (1.0 - tkit.smooth((t - 1.0) / 0.3))
            jolt = curve(t, [(0.0, 0.0), (0.07, 1.0, "hit"), (0.25, 0.0)])
            tilt = -5.0 * jolt + 3.0 * bob
            lean(p, "hat", fwd=tilt, left=2.0 * bob)
            p.pos("hat", 0.0, 1.0 * jolt + 0.7 * abs(bob) + 4.5 * abs(math.sin(math.radians(tilt))), 0.0)
        else:
            a, R = hat.at(t)
            place_bone(rig, p, "hat", a, R, HAT_PIVOT)
        return p

    # (heavy, damped cloth: the empty coat slumps, it doesn't whip; the lantern keyed plumb, no gravity of its own; the
    # lantern and the fingers barely swung by the coat's slam into the ground: whipped by it, the lantern swung round
    # past its stops into the mantle and the fingers lashed)
    heavy = dict(g=0.15, zeta=0.75, inertia=0.35)
    springs = {"tail_back": heavy, "tail_front": heavy, "tail_side": heavy,
               "mantle_rag": dict(g=0.15, zeta=0.6, inertia=0.5), "sash_rag": dict(g=0.2), "fringe": dict(g=0.25),
               "lantern_chain": dict(g=0.0, freq=2.0, zeta=0.7, inertia=0.08),
               "lantern": dict(g=0.0, freq=2.5, zeta=0.7, inertia=0.1),
               "mist": dict(g=0.05, inertia=0.15, zeta=0.6), "scythe_rag": dict(zeta=0.55)}
    wind = Wind(base=lambda t: (0.0, 1.2 * tkit.bump(t, 2.15, 2.4, 2.5, 2.7), 0.0), gust=0.0, period=T)
    # (the crows on the shoulders spring off with only a little crouch, their bellies and wings over the mantle; the
    # one on his right forearm flaps less as the sleeve is flung out, its wing reaching the shoulder's crow)
    # (the lantern's crow, under the flung-out left sleeve, is handed over to the game's crow sooner: rising off the
    # lantern it would meet the sleeve over it)
    low = {0: 0.35, 1: 0.35}
    gone = {10: 0.07}
    events = [("flap", 0.0, 0.85, 0.9, [c.i for c in rig.crows if c.i != 9]), ("flap", 0.0, 0.85, 0.45, [9])]
    events += [("leave", c.i, CUES["scatter"], gone.get(c.i, 0.15), low.get(c.i, 1.0)) for c in rig.crows]
    return tkit.record(rig, "death", T, frame, loop=False, start="idle", end=None, wind=wind, overrides=springs,
                       pinned=("hat",), crows=crowlife.Life("alert", events=events, react=0.6, react_by={9: 0.5}),
                       post=tkit.floor_guard(rig),
                       meta=dict(CUES, hits=[0.06, LAND, LAND2, CUES["thud"], CUES["hat"]]))


def _scythe_dirs(rig, p):
    M = tkit.world(rig.m, p, "scythe")[:3, :3]
    return SC._gk(M @ SC._gk(SC.SNATH)), SC._gk(M @ SC._gk(SC.BLADE))


NAMES = ("death",)


def animations(rig):
    return {name: globals()[name](rig) for name in NAMES}
