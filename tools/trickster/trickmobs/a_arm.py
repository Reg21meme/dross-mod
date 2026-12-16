"""
The Lord of the Flock's arming (animation.trickster.arm), the last part of his opening (dormant, wake,
laugh_whisper, arm, then the fight's first dash; the user, November 29, 2026: "his crows deliver him his scythe ... then he dashes with the
scythe ... he twirls his scythe around"; and: "don't make him hold his scythe" when he isn't attacking):

  arm  (once 3.7)  from idle's first pose, the scythe not there yet (hidden until his crows bring it): he lifts his
                   right sleeve and flicks it at the sky, and five crows from his right side and front (crow 9 off his
                   right forearm, 1 off his right shoulder, 3 and 4 off the hat's brim, 7 off its crown) spring off him
                   one after another (crows, 0.3 s; each its own crow_<i>), wheel up round his right side and gather
                   in a line up over it, ahead of him; his head follows them; the scythe appears in their feet in a
                   puff of green smoke, growing from nothing (puff, 1.12 s; the smoke's spot is meta puff_at, blocks
                   in the model's frame); they swoop it down round to his right and slow into his reaching hand
                   (deliver, 1.78 s); he closes his fingers on it (catch, 1.86 s), its weight dips his sleeve and the
                   coat answers; the crows let go one by one and peel away up and back; his hand slides up the snath,
                   he swings it up and over and spins it a full turn round his hand in a wheel ahead of his right side,
                   the blade sweeping round in front of him (twirl, 2.34 s); at the top he lets it go with a flick
                   (release, 2.96 s) and it floats over into its place in the air beside him (ready, 3.3 s), while the
                   crows come down one by one onto their own perches; it ends on idle's first pose, the scythe
                   floating.

The scythe in his hand is one number, phi: its wheel ahead of him (0 the snath up, the blade out to his right; 90 the
snath out to his right, the blade hanging down: how the crows bring it; 360 up again). While the crows carry it, it's
placed on their path (scythe.place); in his hand with scythe.hold; let go, it's turned and moved into idle's float.
The crows fly on crowlife's "carry" event.
"""
import math

import numpy as np

from . import a_move, crowlife, tkit
from . import scythe as SC
from .tkit import Pose, Wind, curve, lean

ARM_T = 3.7
ARM_CUES = dict(crows=0.3, puff=1.16, deliver=1.78, catch=1.86, twirl=2.34, release=2.96, ready=3.3)
PUFF = 1.16                   # the scythe appears among the gathered crows in a puff of green smoke (`puff`)
PUFF_GROW = 0.2               # ...growing from nothing to its size (a little past it, and back) over this long
SWITCH = 0.05                 # (the hidden scythe leaves his hand for its place among the crows: unseen till PUFF)
PHI_DELIVER = 90.0            # how the crows bring it: the snath straight out to his right, the blade hanging down
SLIDE_TWIRL = 16.0            # units up the snath his hand holds it for the twirl (near its middle, clear of the nib)
SPIN_AXIS = np.array([0.0, 0.0, 1.0])     # the twirl's wheel faces ahead of him (+phi: up turns to his right)

CARRIERS = (9, 1, 3, 4, 7)
SLOTS = (13.0, 23.0, 33.0, 43.0, 53.0)          # where each one holds the snath (units from its grip)
TAKEOFF = (0.28, 0.32, 0.36, 0.42, 0.39)        # each one's own moment it springs off (crows; crow_<i>)
LANDING = (3.56, 3.48, 3.32, 3.4, 3.24)         # ...and lands back on its perch (after he's let go of it)
RELEASE_DELAY = (0.0, 0.05, 0.02, 0.07, 0.035)  # ...and lets go of the snath, a beat apart
# where each waits high over him while he spins it, and where it comes down onto its perch from (Bedrock units)
HOLD_AT = ((-58.0, 120.0, 34.0), (-30.0, 142.0, 40.0), (-58.0, 150.0, -14.0), (-30.0, 158.0, -30.0), (-10.0, 166.0, 14.0))
LAND_FROM = ((-14.0, 14.0, 12.0), (-8.0, 14.0, 14.0), (-10.0, 18.0, 2.0), (0.0, 20.0, -10.0), (-4.0, 20.0, 4.0))
AWAY_AZIM = (-12.0, -38.0, -64.0, -96.0, -128.0)  # which way round him each flies off (azim: 0 his right, -90 behind)
GATHER = (1.04, 1.08, 1.02, 1.1, 1.06)          # when each has flown round into its place over him, ready
WHEEL_AT = ((-64.0, 96.0, -22.0), (-46.0, 108.0, -6.0), (-62.0, 126.0, -34.0), (-36.0, 128.0, -24.0),
            (-24.0, 146.0, -14.0))                 # (each one's turn out round his right side on its way up)
FORM_GO = PUFF + 0.06         # the formation hangs there, bobbing, until it sets off with the scythe
RELEASE_OUT = (-1.0, 1.0, -1.0, 1.0, -1.0)      # each peels off to its own side


def _ix(c):
    return CARRIERS.index(c)


class Arming:
    """Everything worked out once per recording: the warped idle under him, the hand, the scythe and the crows."""

    def __init__(self, rig):
        self.rig = rig
        self.m = rig.m
        self._hand = {}
        self._base = {}
        self._flights = {}
        self.prev = None
        self.N = None
        # the perches at rest (idle's first pose), and the scythe's guard
        p0 = a_move.idle_pose(rig, 0.0)
        self.perch0 = {c.i: tkit.point(self.m, p0, c.sits_on, c.feet) for c in rig.crows}
        self.crow = {c.i: c for c in rig.crows}
        F = np.diag([-1.0, 1.0, 1.0])
        self.perch_face = {}
        for c in rig.crows:
            Pg = tkit.world(self.m, p0, c.sits_on)[:3, :3]
            y = math.radians(c.yaw)
            self.perch_face[c.i] = tkit.unit(F @ Pg @ F @ np.array([math.sin(y), 0.0, -math.cos(y)]))
        self.hand_deliver = SC.grip_point(rig, self.hand_pose(ARM_CUES["deliver"]))

    # ---------------------------------------------------------------- him

    def base(self, t):
        """Idle, run once over the arming (a little slower), so it starts and ends on idle's first pose."""
        key = round(t, 6)
        if key not in self._base:
            self._base[key] = a_move.idle_pose(self.rig, min(max(t, 0.0), ARM_T) * a_move.IDLE_T / ARM_T)
        return self._base[key]

    def scythe_float(self, t):
        """(grip, snath, blade) of the scythe floating in the idle under him at t (the model's frame)."""
        b = self.base(t)
        W = tkit.world(self.m, b, "scythe")[:3, :3]
        F = np.diag([-1.0, 1.0, 1.0])
        Rb = F @ W @ F
        return tkit.point(self.m, b, "scythe", SC.GRIP), Rb @ SC.SNATH, Rb @ SC.BLADE

    def dirs(self, t, phi):
        """The scythe's (snath, blade) at phi in the twirl's wheel ahead of him: 0 the snath up and the blade out to his
        right, 90 the snath out to his right and the blade hanging down, 180 the snath down..."""
        R = tkit.axis_angle(SPIN_AXIS, math.radians(phi))
        return R @ np.array([0.0, 1.0, 0.0]), R @ np.array([-1.0, 0.0, 0.0])

    def hand_pose(self, t):
        key = round(t, 6)
        if key not in self._hand:
            self._hand[key] = self._make_hand(t)
        return self._hand[key]

    def _make_hand(self, t):
        """His pose at t, everything but the scythe (the primary bones; the springs and crows are added by record)."""
        rig = self.rig
        base = self.base(t)
        p = a_move.copy(base)
        cue = ARM_CUES
        # the hover: rearing back a touch to call them, a push as they spring off, the catch's weight, the twirl's
        # pull round, back to its hover
        bob = curve(t, [(0.0, 0.0), (0.24, 0.5), (0.36, -0.7), (0.6, 0.25), (0.9, 0.0), (1.7, 0.2), (1.86, 0.0),
                        (1.98, -1.2), (2.16, 0.4), (2.3, 0.1), (2.62, -0.5), (2.92, 0.35), (3.06, 0.6), (3.3, 0.0),
                        (ARM_T, 0.0)])
        p.pos("float", 0.0, bob, 0.0)
        fwd = curve(t, [(0.0, 0.0), (0.24, -3.2), (0.42, 3.0), (0.75, 0.6), (1.1, -1.2), (1.6, 1.0), (1.86, 1.6),
                        (2.0, 3.0), (2.28, -5.0), (2.36, -5.5), (2.62, -3.6), (2.9, -4.2), (3.08, -1.0), (3.24, 0.5),
                        (3.36, 0.0), (ARM_T, 0.0)])
        roll = curve(t, [(0.0, 0.0), (0.3, -1.0), (0.8, -1.6), (1.4, -2.4), (1.78, -4.0), (1.98, -5.0), (2.2, -2.5),
                         (2.36, -3.0), (2.62, 1.6), (2.86, -1.2), (3.1, 0.4), (3.3, 0.0), (ARM_T, 0.0)])
        turn = curve(t, [(0.0, 0.0), (0.3, -2.0), (0.8, -7.0), (1.2, -3.0), (1.78, -9.0), (1.96, -10.0),
                         (2.28, -4.0), (2.36, -3.5), (2.7, -1.0), (2.94, -2.5), (3.16, 0.8), (3.32, 0.0), (ARM_T, 0.0)])
        lean(p, "float", fwd=fwd, left=roll, turn_left=turn)
        # the body a beat behind the hover (an S down him)
        bfwd = curve(t, [(0.0, 0.0), (0.3, -2.0), (0.5, 2.2), (0.85, 0.0), (1.9, 0.0), (2.06, 2.4), (2.34, -2.0),
                         (2.7, 1.8), (3.0, 0.0), (ARM_T, 0.0)])
        bturn = curve(t, [(0.0, 0.0), (1.5, -2.0), (1.9, -4.0), (2.06, -5.0), (2.36, -2.0), (2.72, 2.0), (3.0, -1.0),
                          (3.2, 0.0), (ARM_T, 0.0)])
        lean(p, "body", fwd=bfwd, turn_left=bturn, left=-0.4 * roll)
        # the head: tipped back to call them, follows them up and away behind him, watches the sky ahead for them, then
        # them coming down into his hand; looks up at the blade as he swings it up, follows the spin, back to idle
        h_turn = curve(t, [(0.0, 0.0), (0.22, 2.0), (0.55, -22.0), (0.86, -34.0), (1.06, -28.0), (1.26, -22.0),
                           (1.5, -24.0), (1.8, -30.0), (2.0, -28.0), (2.3, -8.0), (2.44, -5.0), (2.62, -14.0),
                           (2.8, -8.0), (3.0, -18.0), (3.2, -6.0), (3.36, 0.0), (ARM_T, 0.0)])
        h_fwd = curve(t, [(0.0, 0.0), (0.22, -9.0), (0.55, -15.0), (0.86, -18.0), (1.1, -15.0), (1.3, -17.0),
                          (1.55, -4.0), (1.82, 6.0), (2.0, 8.0), (2.24, -10.0), (2.4, -11.0), (2.62, 7.0),
                          (2.86, -4.0), (3.06, 2.0), (3.3, 0.0), (ARM_T, 0.0)])
        cackle = tkit.ring(t, 2.86, 4.5, 4.5, 2.4)
        lean(p, "head", fwd=h_fwd + cackle, turn_left=h_turn, left=-0.25 * h_turn + 0.4 * cackle)
        # the left sleeve (the lantern) out a little for balance in the swing and the spin
        bal = curve(t, [(0.0, 0.0), (1.8, 0.0), (2.0, 0.5), (2.3, 1.0), (2.9, 0.9), (3.2, 0.0), (ARM_T, 0.0)])
        lean(p, "arm_l", fwd=-5.0 * bal, left=9.0 * bal)
        # the right sleeve: from its guard into the free arm's path (the call, the flick at the sky, waiting, reaching
        # out, the catch's dip, out to the side for the twirl) and back into its guard
        wR = curve(t, [(0.0, 0.0), (0.06, 0.0), (0.3, 1.0), (3.02, 1.0), (3.34, 0.0), (ARM_T, 0.0)])
        if wR > 1e-6:
            up, fo = self.arm_dirs(t)
            q = a_move.copy(p)
            a_move.sleeve(rig, q, "r", up, fo)
            hr = curve(t, [(0.0, 0.0), (0.25, -18.0), (0.5, -26.0), (0.9, 6.0), (1.3, -8.0), (1.78, -14.0),
                           (1.98, 10.0), (2.2, 2.0), (2.94, 0.0), (3.06, -16.0), (3.3, 0.0), (ARM_T, 0.0)])
            lean(q, "hand_r", fwd=hr)
            out = a_move.blend(p, q, wR, ["arm_r", "fore_r", "hand_r"])
            for b in ("arm_r", "fore_r", "hand_r"):
                p[b] = out[b]
        # the right fingers: spread open to call, flexing while they wait, wide to take it, closed hard on the catch
        # (0 idle's loose fingers, 1 closed round the snath, below 0 spread open)
        g = curve(t, [(0.0, 0.0), (0.08, 0.0), (0.24, -0.9), (0.5, -0.5), (1.4, -0.4), (1.8, -1.0),
                      (cue["catch"], -0.8), (cue["catch"] + 0.06, 1.15), (2.04, 1.0), (cue["release"], 1.0),
                      (cue["release"] + 0.1, -0.7), (3.3, 0.0), (ARM_T, 0.0)])
        for k in range(4):
            spread = -6.0 * min(0.0, g) * ((k - 1.5) / 1.5)
            close = 30.0 * max(g, 0.0) + 18.0 * min(g, 0.0)
            a_move.curl(rig, p, f"mist_r{k}_a", 0.75 * close)
            a_move.curl(rig, p, f"mist_r{k}_b", close)
            if spread:
                p.rot(f"mist_r{k}_a", 0.0, -spread, 0.0)
        return p

    ARM_KEYS = [
        # (time, upper, fore) the right sleeve's directions (the left's convention: x out to its side, -z ahead)
        (0.0, (0.62, -0.62, -0.48), (0.6, -0.35, -0.72)),
        (0.25, (0.5, -0.45, -0.74), (0.42, -0.02, -0.91)),         # the call: raised ahead of him, fingers spread
        (0.5, (0.72, -0.22, -0.66), (0.62, 0.3, -0.72)),           # the flick at the sky as they spring off
        (0.92, (0.62, -0.7, -0.36), (0.55, -0.55, -0.62)),         # waiting, lower
        (1.32, (0.78, -0.36, -0.5), (0.66, -0.26, -0.7)),          # ready to take it
        (1.78, (0.72, -0.22, -0.66), (0.56, -0.12, -0.82)),        # reaching out to it, ahead and to his right
        (1.98, (0.72, -0.38, -0.58), (0.58, -0.36, -0.73)),        # the catch's weight
        (2.24, (0.5, -0.2, -0.84), (0.36, -0.02, -0.93)),          # out ahead of him for the twirl
        (2.94, (0.5, -0.2, -0.84), (0.36, -0.02, -0.93)),
        (3.12, (0.6, -0.34, -0.72), (0.52, -0.06, -0.85)),         # a flick as he lets it go
    ]

    def arm_dirs(self, t):
        ks = self.ARM_KEYS
        u = curve(t, [(k[0], float(i)) for i, k in enumerate(ks)])
        up = tkit.path(u, [np.array(k[1]) for k in ks], unit_vec=True)
        fo = tkit.path(u, [np.array(k[2]) for k in ks], unit_vec=True)
        # (a little wrist circle that rides the spin)
        tw = self.twirl_share(t)
        if tw > 1e-6:
            ph = math.radians(self.phi(t))
            fo = tkit.unit(fo + tw * 0.07 * np.array([-math.sin(ph), math.cos(ph), 0.0]))
        return up, fo

    # ---------------------------------------------------------------- the scythe

    PHI_KEYS = [(ARM_CUES["catch"], PHI_DELIVER), (1.98, 101.0), (2.08, 98.0),      # its weight dips the far end
                (2.27, -24.0), (2.36, -30.0),                                     # swung up and over: the wind-up
                (2.94, 362.0), (3.08, 359.0), (ARM_T, 360.0)]                     # the spin round, let go

    def phi(self, t):
        if t <= ARM_CUES["catch"]:
            return PHI_DELIVER
        return curve(t, self.PHI_KEYS)

    def twirl_share(self, t):
        return curve(t, [(0.0, 0.0), (2.2, 0.0), (2.36, 1.0), (2.9, 1.0), (3.06, 0.0), (ARM_T, 0.0)])

    def slide(self, t):
        return curve(t, [(0.0, 0.0), (2.08, 0.0), (2.3, SLIDE_TWIRL), (ARM_T, SLIDE_TWIRL)])

    def puff_spot(self):
        """Where the crows gather and the scythe appears: up over his right side, ahead of him (Bedrock units)."""
        return self.hand_deliver + tkit.azim(58.0) * 48.0 + np.array([0.0, 60.0, 0.0])

    def formation(self):
        if "formation" not in self._flights:
            H = self.hand_deliver
            Sd, _Bd = self.dirs(ARM_CUES["deliver"], PHI_DELIVER)
            up = np.array([0.0, 1.0, 0.0])
            P0 = self.puff_spot()
            mid1 = H + tkit.azim(22.0) * 72.0 + up * 34.0
            D0 = tkit.unit(mid1 - P0)
            pts = [P0, mid1,
                   H + Sd * 56.0 + tkit.azim(70.0) * 14.0 + up * 12.0,   # swinging round in from his right
                   H + Sd * 22.0 + up * 3.0, H]
            times = [FORM_GO, 1.44, 1.63, 1.72, ARM_CUES["deliver"]]
            self._flights["formation"] = _flight(times, pts)
            self._flights["formation_dir"] = D0
        return self._flights["formation"]

    def formation_at(self, t):
        """The formation's grip point and velocity at t: bobbing gently where they gathered, then the swoop."""
        f = self.formation()
        if t < FORM_GO:
            w = 2.0 * math.pi * 2.2
            u = t - FORM_GO
            G = f(FORM_GO) + np.array([0.0, 0.8 * (math.cos(w * u) - 1.0), 0.0])
            return G, np.array([0.0, -0.8 * w * math.sin(w * u), 0.0])
        # (its last stretch eased so it comes to rest in his hand without a jolt: its speed and its slowing both die
        # away as it arrives)
        ta, te = 1.63, ARM_CUES["deliver"]
        if ta < t < te:
            u = (t - ta) / (te - ta)
            tw = ta + (te - ta) * (u + 4.0 * u ** 3 - 7.0 * u ** 4 + 3.0 * u ** 5)
            dw = 1.0 + 12.0 * u ** 2 - 28.0 * u ** 3 + 15.0 * u ** 4
            return f(tw), f(tw, velocity=True) * dw
        return f(t), f(t, velocity=True)

    def carry_path(self, t):
        """The scythe's grip on the crows' way in (Bedrock units, the model's frame), and its snath and blade."""
        H = self.hand_deliver
        Sd, Bd = self.dirs(ARM_CUES["deliver"], PHI_DELIVER)
        G, v = self.formation_at(t)
        # (the snath trailing behind the grip along its way, the blade hanging under it; hanging, it lies along the way
        # they'll go; coming in, it turns onto the hand's own, which wins as they slow)
        wo = tkit.smooth((t - 1.48) / (ARM_CUES["deliver"] - 1.48))
        S_hang = -self._flights["formation_dir"]
        S_move = -np.asarray(v) * (1.0 - wo) + 30.0 * Sd * wo
        n = float(np.linalg.norm(S_move))
        wm = tkit.smooth((t - FORM_GO) / 0.2)
        S = tkit.unit(S_hang * (1.0 - wm) + (S_move / n if n > 1e-6 else S_hang) * wm)
        B = np.array([0.0, -1.0, 0.0])
        B = tkit.unit(B + (Bd - B) * wo)
        # (its end follows his hand as it moves)
        wf = tkit.smooth((t - 1.42) / (ARM_CUES["deliver"] - 1.42))
        G = G + (SC.grip_point(self.rig, self.hand_pose(min(t, ARM_CUES["catch"]))) - H) * wf
        return G, S, B

    def scythe_state(self, t):
        """(grip, snath, blade, slide) at t: on the crows' path until the catch, then in his hand, then let go into its
        float beside him (idle's)."""
        if t < ARM_CUES["catch"]:
            G, S, B = self.carry_path(t)
            return G, S, B, 0.0
        ph = self.phi(t)
        S, B = self.dirs(t, ph)
        sl = self.slide(t)
        G = SC.grip_point(self.rig, self.hand_pose(t)) - tkit.unit(S) * sl
        rel = ARM_CUES["release"]
        if t > rel:
            w = tkit.overshoot((t - rel) / (ARM_CUES["ready"] - rel), 0.06, 0.7)
            Gf, Sf, Bf = self.scythe_float(t)
            G = G + (Gf - G) * w
            Ra = np.column_stack([S, B, np.cross(S, B)])
            Rf = np.column_stack([Sf, tkit.unit(Bf - np.dot(Bf, Sf) * Sf), np.cross(Sf, Bf)])
            D = Ra.T @ Rf
            ang = math.acos(float(np.clip((np.trace(D) - 1.0) / 2.0, -1.0, 1.0)))
            if ang > 1e-9:
                ax = np.array([D[2, 1] - D[1, 2], D[0, 2] - D[2, 0], D[1, 0] - D[0, 1]]) / (2.0 * math.sin(ang))
                R = Ra @ tkit.axis_angle(ax, ang * w)
                S, B = R[:, 0], R[:, 1]
        return G, S, B, sl

    def to_world(self, G, S, B, q):
        """Where a point q of the scythe's bind pose is with its grip at G, snath along S, blade along B."""
        F = np.diag([-1.0, 1.0, 1.0])
        Rb = F @ SC.turn_to(S, B) @ F
        return G + Rb @ (np.asarray(q, dtype=float) - SC.GRIP)

    def key_scythe(self, t, p):
        """The scythe's bone keyed on pose p (the hand already posed): its guard while it's hidden at the start, then
        where scythe_state puts it (each angle kept nearest the last)."""
        if t < SWITCH:
            self.prev = list(p.get3("scythe")[0])
            return
        G, S, B, _sl = self.scythe_state(t)
        e = SC.place(self.rig, p, G, S, B, self.prev)
        self.prev = list(e)

    def scale(self, t):
        if t <= PUFF:
            return 0.0
        return tkit.overshoot((t - PUFF) / PUFF_GROW, 0.14, 0.55)

    # ---------------------------------------------------------------- the crows that bring it

    def feet_on_snath(self, t, k):
        """Carrier k's feet on the snath (on top of it), and the way it faces (along the way they fly, each a little
        to its own side so their wings and tails clear each other)."""
        G, S, B, _sl = self.scythe_state(t)
        q = SC.snath_point(SLOTS[k])
        up = np.array([0.0, 1.0, 0.0])
        upp = tkit.unit(up - np.dot(up, S) * S)
        at = self.to_world(G, S, B, q) + upp * 0.9
        yaw = 16.0 * (1.0 if k % 2 == 0 else -1.0)
        face = tkit.axis_angle(upp, math.radians(yaw)) @ (-tkit.unit(S))
        return at, face

    def formation_bank(self, t):
        """The formation's bank into its turns (degrees), smoothed, levelling out as it slows into his hand."""
        if "fbank" not in self._flights:
            dt = 0.0125
            ts = np.arange(0.9, ARM_CUES["catch"] + dt * 0.5, dt)
            raw = np.array([30.0 * math.tanh(self._formation_bank_raw(float(x)) / 30.0) for x in ts])
            raw *= np.array([1.0 - tkit.smooth((float(x) - 1.58) / 0.2) for x in ts])
            self._flights["fbank"] = (ts, _smooth_series(raw, dt, 0.035))
        ts, b = self._flights["fbank"]
        return float(np.interp(t, ts, b))

    def _formation_bank_raw(self, t):
        h = 0.04
        g = [self.carry_path(min(max(x, 0.0), ARM_CUES["catch"]))[0] for x in (t - h, t, t + h)]
        v = (g[2] - g[0]) / (2.0 * h)
        a = (g[2] - 2.0 * g[1] + g[0]) / (h * h)
        hz = np.array([v[0], 0.0, v[2]])
        if np.linalg.norm(hz) < 1e-3:
            return 0.0
        left = tkit.unit(np.cross([0.0, 1.0, 0.0], -tkit.unit(hz)))
        return -0.035 * float(np.dot(a, left))

    def perch_at(self, c, t):
        cr = self.crow[c]
        return tkit.point(self.m, self.hand_pose(t), cr.sits_on, cr.feet)

    def gather(self, k, t, tangent=False):
        """Carrier k off its perch (from where its perch really is as it springs), up and out, wheeling round over
        his right side, into its place on the (still unseen) scythe's snath, arriving with the formation's own drift."""
        c = CARRIERS[k]
        t0, tg = TAKEOFF[k], GATHER[k]
        key = ("gather", k)
        if key not in self._flights:
            P = self.perch_at(c, t0)
            up = np.array([0.0, 1.0, 0.0])
            out = tkit.azim(AWAY_AZIM[k])
            slot, face = self.feet_on_snath(tg, k)
            h = 0.02
            v_end = (self.feet_on_snath(tg + h, k)[0] - self.feet_on_snath(tg - h, k)[0]) / (2.0 * h)
            # (it comes in over its place from above and from the side it flew up on, all of them side by side,
            # never along the snath over its neighbour's place)
            lat = tkit.unit(np.cross(up, face))
            lat = lat if float(np.dot(np.array(WHEEL_AT[k]) - slot, lat)) >= 0.0 else -lat
            pre = slot + up * 7.0 + lat * 8.0
            pf = self.perch_face[c]
            pf = tkit.unit(np.array([pf[0], 0.0, pf[2]]))
            self._flights[key] = _flight([t0, t0 + 0.16, t0 + 0.36, tg - 0.16, tg],
                                         [P + up * 0.5, P + up * 10.0 + pf * 4.0, np.array(WHEEL_AT[k]), pre, slot],
                                         v_end=v_end)
        # (its last stretch into its place eased, so it settles onto the snath without a jolt)
        ta = tg - 0.16
        if ta < t < tg:
            u = (t - ta) / (tg - ta)
            t = ta + (tg - ta) * (u + 4.0 * u ** 3 - 7.0 * u ** 4 + 3.0 * u ** 5)
        return self._flights[key](t, tangent)

    def release(self, k, t, tangent=False):
        c = CARRIERS[k]
        L = LANDING[k]
        cat = ARM_CUES["catch"] + RELEASE_DELAY[k]
        R0, _f = self.feet_on_snath(cat, k)
        P = self.perch_at(c, L)
        up = np.array([0.0, 1.0, 0.0])
        side = RELEASE_OUT[k]
        R1 = R0 + up * (8.0 + 6.0 * k) + np.array([-3.0, 0.0, 13.0 + 5.0 * side])
        R2 = R1 + up * (22.0 + 5.0 * k) + np.array([-6.0, 0.0, 10.0 + 4.0 * side])
        H = np.array(HOLD_AT[k])
        off = np.array(LAND_FROM[k])
        tH = cat + 0.62
        key = ("release", k)
        if key not in self._flights:
            h = 0.02
            v0 = (self.feet_on_snath(cat, k)[0] - self.feet_on_snath(cat - h, k)[0]) / h
            self._flights[key] = _flight([cat, cat + 0.18, cat + 0.36, tH, L - 0.45, L - 0.18, L],
                                         [R0, R1, R2, H, P + off, P + off * 0.25, P], v_start=v0)
        return self._flights[key](t, tangent)

    def release_heading(self, k, t):
        """
        Carrier k's facing and bank after it lets go (at t): from its facing on the snath, onto the way it flies (its
        heading trusted only as it flies across, not while it climbs straight up, and never flipped round to point back
        the way it came), and round onto its perch's facing as it comes down onto it. Worked out once over the whole
        flight on a fine grid, as a heading and a pitch, each smoothed (no blend of two opposite directions, no flip).
        """
        key = ("rhead", k)
        if key not in self._flights:
            c = CARRIERS[k]
            L = LANDING[k]
            cat = ARM_CUES["catch"] + RELEASE_DELAY[k]
            pf = self.perch_face[c]
            _at, f_carry = self.feet_on_snath(cat, k)
            dt = 0.0125
            ts = np.arange(cat, L + dt * 0.5, dt)
            pos = np.array([self.release(k, float(x)) for x in ts])
            vel = np.gradient(pos, dt, axis=0)
            vh = np.hypot(vel[:, 0], vel[:, 2])
            yc, pc = _yaw_pitch(f_carry)
            yp, pp = _yaw_pitch(pf)
            psi = np.zeros(len(ts))
            pit = np.zeros(len(ts))
            est, pest = yc, pc
            perch = None
            for i, x in enumerate(ts):
                w = tkit.smooth((x - cat) / 0.3)
                wl = tkit.smooth((x - (L - 0.5)) / 0.3)
                yv = est + _wrap(math.atan2(vel[i, 0], -vel[i, 2]) - est)
                pv = 0.5 * math.tanh(math.atan2(vel[i, 1], max(vh[i], 1e-6)) * 1.2)
                conf = tkit.smooth((vh[i] - 15.0) / 45.0) * tkit.smooth((math.pi - abs(yv - est)) / (math.pi / 3.0))
                if wl > 0.0 and perch is None:
                    perch = est + _wrap(yp - est)
                yq = perch if perch is not None else est + _wrap(yp - est)
                ws = [(1.0 - w, est + _wrap(yc - est), pc), (w * (1.0 - wl) * conf, yv, pv), (wl, yq, pp)]
                tot = sum(a for a, _y, _p in ws)
                ws.append((max(0.0, 1.0 - tot), est, pest))
                tot = sum(a for a, _y, _p in ws)
                est = sum(a * y for a, y, _p in ws) / tot
                pest = sum(a * q for a, _y, q in ws) / tot
                psi[i], pit[i] = est, pest
            psi = _smooth_series(psi, dt, 0.035)
            pit = _smooth_series(pit, dt, 0.035)
            om = np.gradient(psi, dt)
            vs = _smooth_series(vh, dt, 0.035)
            bank = np.array([24.0 * math.tanh(-0.02 * vs[i] * om[i] * min(1.0, vs[i] / 80.0) / 24.0) for i in
                             range(len(ts))])
            for i, x in enumerate(ts):
                bank[i] *= tkit.smooth((x - cat) / 0.3) * (1.0 - tkit.smooth((x - (L - 0.5)) / 0.3))
            bank = _smooth_series(bank, dt, 0.035)
            self._flights[key] = (ts, psi, pit, bank)
        ts, psi, pit, bank = self._flights[key]
        y = float(np.interp(t, ts, psi))
        q = float(np.interp(t, ts, pit))
        return _from_yp(y, q), float(np.interp(t, ts, bank))

    def where(self, k):
        """crowlife's carry path for carrier k: off its perch and away, out of sight, back with the scythe, let go,
        round and down onto its perch. It faces along its path (its shape, so a slow crow keeps its heading), banks
        with its turns, and turns to its perch's facing as it comes down onto it."""
        c = CARRIERS[k]
        t0, L = TAKEOFF[k], LANDING[k]
        cat = ARM_CUES["catch"] + RELEASE_DELAY[k]
        tg = GATHER[k]
        pf = self.perch_face[c]
        out = tkit.azim(AWAY_AZIM[k])
        cache = {}

        def bank_of(fn, t, lo, hi):
            _p, v = fn(t, True)
            a = fn(t, accel=True)
            hz = np.array([v[0], 0.0, v[2]])
            sp = float(np.linalg.norm(hz))
            if sp < 1e-3:
                return 0.0
            left = tkit.unit(np.cross([0.0, 1.0, 0.0], -hz / sp))
            raw = -0.02 * float(np.dot(a, left)) * min(1.0, sp / 80.0)
            return 24.0 * math.tanh(raw / 24.0)

        def entry(t):
            if t < tg:
                at, tan = self.gather(k, t, True)
                # (its heading along its path until it starts to turn into its place on the snath; from there it turns
                # round onto the formation's heading (yaw and pitch eased, never a blend of two opposite directions:
                # it overshoots its place and comes back into it, and its path's own heading flips round as it does)
                tA = tg - 0.3
                face = _face(self.gather(k, min(t, tA), True)[1], out)
                _slot, f_form = self.feet_on_snath(tg, k)
                wf = tkit.smooth((t - tA) / 0.3)
                face = _turn(face, f_form, wf)
                bank = bank_of(self._flights[("gather", k)], t, t0, tg) * (1.0 - wf)
                return dict(at=at, face=face, bank=bank, scale=1.0, flap=1.35, grip=0.0)
            if t < cat:
                at, face = self.feet_on_snath(t, k)
                brake = tkit.bump(t, 1.56, 1.66, 1.74, 1.86 + RELEASE_DELAY[k])
                return dict(at=at, face=face, bank=self.formation_bank(min(t, ARM_CUES["catch"])), scale=1.0,
                            flap=1.2 + 0.5 * brake, glide=0.25 * tkit.bump(t, 1.3, 1.42, 1.48, 1.6),
                            grip=tkit.smooth((t - (tg - 0.1)) / 0.2))
            at, _tan = self.release(k, t, True)
            face, bank = self.release_heading(k, t)
            tH = cat + 0.62
            glide = 0.6 * tkit.bump(t, tH - 0.25, tH + 0.05, L - 0.62, L - 0.36)
            grip = 1.0 - tkit.smooth((t - cat) / 0.2)
            return dict(at=at, face=face, bank=bank, scale=1.0, flap=1.25, glide=glide, grip=grip)

        def where(t):
            key = round(t, 6)
            if key not in cache:
                cache[key] = entry(t)
            return [cache[key]]

        return where


def _flight(times, pts, end_still=True, v_start=None, v_end=None):
    """A crow's flight through waypoints at given times: a C2 cubic spline in time (no kink in its path or its speed
    as it passes a waypoint), from rest at its first, to rest at its last (end_still) or flying on. Returns
    f(t, tangent) -> point (and its direction of travel, defined even where it's still)."""
    from scipy.interpolate import CubicSpline
    P = np.array([np.asarray(x, dtype=float) for x in pts])
    T = np.array(times, dtype=float)
    v0 = np.zeros(3) if v_start is None else np.asarray(v_start, dtype=float)
    v1 = np.zeros(3) if v_end is None else np.asarray(v_end, dtype=float)
    bc = ((1, v0), (1, v1) if (end_still or v_end is not None) else "natural")
    sp = CubicSpline(T, P, bc_type=bc)
    lo, hi = float(T[0]), float(T[-1])

    def f(t, tangent=False, accel=False, velocity=False):
        tt = min(max(t, lo), hi)
        p = sp(tt)
        if accel:
            return sp(tt, 2)
        if velocity:
            return sp(tt, 1) if lo <= t <= hi else np.zeros(3)
        if not tangent:
            return p
        # (its velocity, looking a little ahead: defined, and smooth, where it starts or stops)
        return p, sp(tt, 1) + 0.06 * sp(tt, 2)

    return f


def _on(pts, u, tangent):
    """A point of a path (tkit.path) at u, and with `tangent` the path's direction there (its shape, not its speed)."""
    p = tkit.path(u, pts)
    if not tangent:
        return p
    n = len(pts) - 1
    du = 0.02
    d = tkit.path(min(u + du, n), pts) - tkit.path(max(u - du, 0.0), pts)
    if np.linalg.norm(d) < 1e-9:
        d = tkit.path(min(u + 0.1, n), pts) - tkit.path(max(u - 0.1, 0.0), pts)
    return p, d


def _wrap(a):
    return (a + math.pi) % (2.0 * math.pi) - math.pi


def _yaw_pitch(f):
    """A facing's heading (radians: 0 ahead of him, -z; + towards his own left, +x) and pitch (+ nose up)."""
    f = np.asarray(f, dtype=float)
    n = max(float(np.linalg.norm(f)), 1e-9)
    return math.atan2(f[0], -f[2]), math.asin(max(-1.0, min(1.0, f[1] / n)))


def _from_yp(yaw, pitch):
    return np.array([math.cos(pitch) * math.sin(yaw), math.sin(pitch), -math.cos(pitch) * math.cos(yaw)])


def _turn(fa, fb, w):
    """Facing fa turned towards fb by w (0..1): its heading round the shorter way, its pitch eased (never a blend of
    the two directions, which flips when they're nearly opposite)."""
    if w <= 0.0:
        return tkit.unit(np.asarray(fa, dtype=float))
    ya, pa = _yaw_pitch(fa)
    yb, pb = _yaw_pitch(fb)
    return _from_yp(ya + _wrap(yb - ya) * w, pa + (pb - pa) * w)


def _smooth_series(x, dt, tau, passes=2):
    """A series smoothed by a first-order filter run forwards and back (no lag), `passes` times (a gentle bell)."""
    k = 1.0 - math.exp(-dt / tau)
    out = np.array(x, dtype=float)
    for _ in range(passes):
        for order in (range(len(out)), range(len(out) - 1, -1, -1)):
            order = list(order)
            v = out[order[0]]
            for i in order:
                v += (out[i] - v) * k
                out[i] = v
    return out


def _face(tan, fallback):
    """A flying crow's facing from its path's direction: its heading, its nose following the climb (eased, at most about
    30 degrees); where the path runs straight up or down, the heading leans to `fallback`'s."""
    n = float(np.linalg.norm(tan))
    fh = np.array([fallback[0], 0.0, fallback[2]])
    fh = fh / max(float(np.linalg.norm(fh)), 1e-9)
    if n < 1e-9:
        return fh
    hz = math.hypot(tan[0], tan[2])
    hd = tkit.unit(np.array([tan[0], 0.0, tan[2]]) + 0.25 * n * fh)
    pitch = 0.5 * math.tanh(math.atan2(tan[1], max(hz, 1e-6)) * 0.6 / 0.5)
    return tkit.unit(hd * math.cos(pitch) + np.array([0.0, math.sin(pitch), 0.0]))


APPROACH_AZIM = (-55.0, -70.0, -80.0, -100.0, -120.0)   # which side each comes down onto its perch from


# ---------------------------------------------------------------- the animation


def _unwind(a, bone, t_after, ref):
    """
    A bone's angles, wound a whole turn (or written the other way) by a spin or a flight, rewritten from `t_after` on
    as the same turns written nearest `ref`, in an instant (a key at t_after and another a hair after it, the same pose
    either side), so the game's blend into the next animation has nothing to turn back.
    """
    from knightkit.kanims import SWITCH as SW, _nearest, _other
    kf = a.tracks.get(bone, {}).get("rotation")
    if not kf or t_after >= a.length - 2 * SW or t_after <= kf[0][0]:
        return

    def best(v, r):
        cands = [_nearest(list(v), r), _nearest(_other(list(v)), r)]
        return min(cands, key=lambda x: sum((x[i] - r[i]) ** 2 for i in range(3)))

    before = [(tk, v) for tk, v in kf if tk < t_after - 1e-6]
    after = [(tk, v) for tk, v in kf if tk > t_after + SW + 1e-6]
    from kit.anims import _interp
    va = tuple(_interp(kf, t_after))
    vb = best(va, ref)
    if max(abs(vb[i] - va[i]) for i in range(3)) < 1e-6:
        return
    out = before + [(t_after, va), (t_after + SW, tuple(vb))]
    prev = vb
    for tk, vk in after:
        nv = best(vk, prev)
        out.append((tk, tuple(nv)))
        prev = nv
    a.tracks[bone]["rotation"] = out


def arm(rig):
    T = ARM_T
    A = Arming(rig)

    def frame(t):
        p = a_move.copy(A.hand_pose(t))
        A.key_scythe(t, p)
        return p

    events = []
    for k, c in enumerate(CARRIERS):
        events.append(("carry", [c], TAKEOFF[k], LANDING[k], A.where(k),
                       dict(ease_in=0.22, ease_out=0.3, flare=0.45 if c in (1, 9) else 1.0)))
    others = [c.i for c in rig.crows if c.i not in CARRIERS]
    events += [("flap", 0.26, 0.62, 0.55, others), ("flap", ARM_CUES["catch"] - 0.02, 2.3, 0.6, others),
               ("flap", 2.4, 2.95, 0.35, others)]
    allow = [(f"crow{c}", "scythe", PUFF - 0.02, ARM_CUES["catch"] + RELEASE_DELAY[k] + 0.16)
             for k, c in enumerate(CARRIERS)]
    meta = dict(ARM_CUES)
    meta.update({f"crow_{c}": TAKEOFF[k] for k, c in enumerate(CARRIERS)})
    meta["allow"] = allow
    G, S, B, _sl = A.scythe_state(PUFF)
    meta["puff_at"] = [round(float(v) / 16.0, 3) for v in A.to_world(G, S, B, SC.snath_point(26.0))]
    a = tkit.record(rig, "arm", T, frame, loop=False, start="idle", end="idle", settle=0.3,
                    wind=Wind(base=(0.04, 0.0, 0.03), gust=0.12, cycles=1, period=T, seed=21),
                    overrides={"scythe_rag": dict(wind=0.3, freq=3.5, zeta=0.5, g=0.2, inertia=0.25, limit=50.0),
                               # (room for the hat's rock as his head swings up after the catch, short of its cushion:
                               # it bounced off it, and the crows on its brim with it)
                               "hat": dict(limit=18.0)},
                    crows=crowlife.Life("alert", events=events, seed=3, react=0.5), meta=meta,
                    scythe=A.scale)
    ref = a_move.idle_pose(rig, 0.0).get3("scythe")[0]
    _unwind(a, "scythe", ARM_CUES["ready"] + 0.08, ref)
    # (each carrier's turns, wound round by its flight, written as near its perch's again once it's landed)
    first = a.sample(0.0)
    for k, c in enumerate(CARRIERS):
        cr = A.crow[c]
        for bone in (cr.root, cr.parts.get("head")):
            if bone and bone in first:
                _unwind(a, bone, LANDING[k] + 0.04, list(first[bone][0]))
    return a


NAMES = ("arm",)


def animations(rig):
    return {"arm": arm(rig)}
