"""
The Lord of the Flock's three laughs (animation.trickster.*; BOSS_PLAN.md, round 2): one for each laugh the user
picked, each exactly as long as its sound's voice (not its echo), every syllable a movement on its beat. The beats are
read from the shipped .ogg files (trickmobs/laugh_beats.py writes laugh_beats.json; trickmobs/beats.py reads it), and
the sound starts on the animation's first tick (cue `laugh` 0.0). His face (face.py) works its jaw on the same beats.

  laugh_whisper  (once 3.10, laugh.v4, the whisper-scream)  he hunches in close, his right sleeve up at his mouth, and
                 titters into it, nine whispered giggles quickening (each a little shake of the shoulders and hat, the
                 jaw just parting); a held silence; a sharp breath in that lifts him; then the scream tears out of him
                 (scream, its start): he rears back, head thrown back, jaw wide, both sleeves flung up and wide, the
                 coat shaking harder as it climbs, until it's cut off and he drops back into his hover
  laugh_rising   (once 5.35, laugh.v1, the rising cackle)  tittering behind his sleeve, the giggles quickening and
                 climbing (his head rising with them); a catch of breath; eight harsh "HA"s, each a jolt of his
                 shoulders and hat with the jaw snapping open on the beat, rearing him further back as his sleeves come
                 open; the long trill at the top (peak, its start): head thrown back, jaw wide, his right sleeve
                 clutching his middle, the left flung high, the coat shaking; then doubled over, wheezing (each breath
                 in lifts him a little, each spent "heh" drops him), weaker and weaker, and he straightens up on the
                 last creak
  laugh_manic    (once 4.10, laugh.v3, the manic stutter)  rapid-fire bursts, every syllable a jolt, his head snapping
                 to a new crazed tilt with each burst and climbing as the pitch climbs, his clawed sleeves twitching,
                 the caught syllables cut dead with a jerk of his head, a squeaky snatch of breath jerking him up
                 between bursts; at the end of the second burst (split: the Last Laugh's copies burst out of him) he
                 flings his sleeves wide and the coat flares; then the shaking "eeeee" (head back, claws up by his
                 face, everything trembling), three hee's falling as he doubles over, and the long wheeze in lifts him
                 back up into his hover

The floating scythe keeps floating beside him through all of them (a_move.float_scythe: the user's rule, he holds it
only to attack), rattling a little with the shaking. Every one starts and ends at idle's first pose.
"""
import math

import numpy as np

from . import a_move, beats as BT, crowlife, tkit
from .a_cast import ARM_L, ARM_R, arm, aim_hand, hop_off, ldir, rdir, reach_for
from .a_move import blend, copy, curl
from .tkit import Wind, curve, lean, path

# Each kind of syllable's jolt (beats.drive): how fast it peaks (s after the voice's onset, from `lead` before it) and
# how far it throws each part: the hover up (fy) and back (ff, degrees: - rears back), the shoulders up (by), the body
# back (bf) and rocking side to side (bl: every other one the other way), the head (hf: - thrown back; hl rocking),
# the hat jumping (hy), the sleeves jerking up (arm).
JOLT = {
    "giggle": dict(p=0.045, lead=0.012, fy=0.22, ff=-0.5, by=0.32, bf=-0.5, bl=0.75, hf=1.7, hl=1.3, hy=0.12,
                   arm=0.6),
    "ha": dict(p=0.042, lead=0.022, fy=0.55, ff=-1.6, by=0.55, bf=-1.7, bl=1.0, hf=-3.2, hl=1.6, hy=0.42, arm=1.5),
    "catch": dict(p=0.026, lead=0.012, fy=0.35, ff=-0.7, by=0.4, bf=-0.9, bl=0.7, hf=2.8, hl=-2.2, hy=0.28,
                  arm=0.9),
    "hee": dict(p=0.04, lead=0.015, fy=0.4, ff=-0.6, by=0.42, bf=-1.0, bl=0.8, hf=-2.2, hl=2.6, hy=0.25, arm=0.9),
    "heh": dict(p=0.05, lead=0.03, fy=0.2, ff=1.2, by=0.25, bf=1.4, bl=0.4, hf=2.0, hl=0.9, hy=0.14, arm=0.4),
}
CHANNELS = ("fy", "ff", "by", "bf", "bl", "hf", "hl", "hy", "arm")


# (the body's jolt a little softer than the syllable itself, the head's softer still and the hat's softest: the head
# carries the hat and six crows, and a jolt there that came in a single frame would throw them about; each peaks about
# PEAK after the voice's onset)
SOFT = dict(fy=1.5, ff=1.5, by=1.5, bf=1.5, bl=1.5, arm=1.5, hf=1.8, hl=1.8, hy=2.3)
PEAK = 0.032


def jolts(t, L, scale=None):
    """Every syllable's jolt at t, by channel ({channel: amount}); scale(beat) -> its strength (default 1)."""
    out = dict.fromkeys(CHANNELS, 0.0)
    for b in L.beats:
        j = JOLT.get(b.kind)
        if j is None:
            continue
        s = scale(b) if scale else 1.0
        alt = -1.0 if b.i % 2 else 1.0
        for ch in CHANNELS:
            p = j["p"] * SOFT[ch]
            k = BT.kick(t - (b.t - max(0.0, p - PEAK)), p)
            if k <= 0.0:
                continue
            v = j[ch] * k * s
            out[ch] += v * alt if ch in ("bl", "hl") else v
    return out


def shake(t, t0, t1, freq, rise=0.06, fall=0.12, phase=0.0):
    """A shaking at `freq` under a smooth window from t0 to t1 (from rest, back to rest)."""
    env = BT.hold(t, t0, t1, rise, fall)
    if env <= 0.0:
        return 0.0
    return env * math.sin(2.0 * math.pi * freq * (t - t0) + phase)


def idle_dirs(rig, p, side):
    from .a_cast import a_move_dirs, hand_dir
    up, fo = a_move_dirs(rig, p, side)
    return up, fo, hand_dir(rig, p, side)


def sleeves(rig, p, t, right, left, w_r, w_l, jerk=0.0, base=None, jerk_r=None):
    """The sleeves on their paths, blended in from idle's: right/left (u, [upper keys], [fore keys], [hand keys or
    None]) with u the path's position; w_r/w_l how far from idle (0) onto the path (1); `jerk` lifts both a little."""
    A = copy(p)
    for side, spec, w in (("r", right, w_r), ("l", left, w_l)):
        if spec is None or w <= 1e-6:
            continue
        u, ups, fos, hds = spec
        arm(rig, A, side, path(u, ups, True), path(u - 0.05, fos, True))
        if hds is not None:
            aim_hand(rig, A, side, path(u - 0.09, hds, True))
        jk = jerk if (side == "l" or jerk_r is None) else jerk_r
        if jk:
            lean(A, f"arm_{side}", fwd=-0.9 * jk, left=(0.7 if side == "l" else -0.7) * jk)
    names = (list(ARM_R) if right is not None else []) + (list(ARM_L) if left is not None else [])
    for side, w in (("r", w_r), ("l", w_l)):
        bones = ARM_R if side == "r" else ARM_L
        if w <= 1e-6:
            continue
        q = blend(p, A, w, list(bones))
        for b, v in q.items():
            p[b] = v
    del names


def fingers(rig, p, side, a, b=None, ripple=0.0, t=0.0):
    """A sleeve's four fingers curled `a` degrees at their roots and `b` at their tips (b: a / 0.7); `ripple` twitches
    them one after another (degrees, at t)."""
    b = a / 0.7 if b is None else b
    for k in range(4):
        tw = ripple * math.sin(2.0 * math.pi * 5.3 * t + 1.7 * k) if ripple else 0.0
        curl(rig, p, f"mist_{side}{k}_a", a + 0.5 * tw)
        curl(rig, p, f"mist_{side}{k}_b", b + tw)


# Where the forearms' crows wait, hovering, while a laugh flings the sleeves about (the model's frame: behind his
# shoulders, out of every sleeve's way, the lantern's and the floating scythe's)
CROW8_OFF = (26.0, 72.0, 22.0)
CROW9_OFF = (-26.0, 72.0, 22.0)
CROW10_OFF = (24.0, 46.0, 26.0)       # (the lantern's: low behind his left hip)
CLUTCH_ON = np.array([-7.0, 66.5, -15.0])   # (his palm clutching his middle, on his body: reared back or doubled over)

# (the sleeves' fore and hand bones and the fingers follow the laughing arms closely: their aim is keyed and a jolt
# every syllable would otherwise whip them about)
SPRINGS = {"fore": dict(freq=5.0, zeta=0.75, inertia=0.1), "fore_l": dict(freq=6.5, zeta=0.8, inertia=0.1),
           "hand": dict(freq=5.5, zeta=0.75, inertia=0.12),
           "hat_rag": dict(limit=85.0, zeta=0.55), "hat": dict(limit=30.0, zeta=0.7, inertia=0.06),
           "lantern_chain": dict(zeta=0.55, limit=70.0), "lantern": dict(zeta=0.6, limit=55.0)}
SPRINGS.update({f"mist_{s}{k}_{j}": dict(freq=7.0, zeta=0.8, inertia=0.3) for s in "lr" for k in range(4)
                for j in "ab"})


def record(rig, name, L, frame, events, meta=None, springs=None, wind=None, seed=0):
    m = dict(laugh=0.0)
    m.update(meta or {})
    a = tkit.record(rig, name, L.length, frame, loop=False, start="idle", end="idle", settle=0.28,
                    wind=wind or a_move.IDLE_WIND, overrides=springs or SPRINGS,
                    crows=crowlife.Life("alert", events=events, seed=seed, steady=28.0, react=0.7,
                                        # (the crow on the hat's crown grips without crouching into it as his head is
                                        # thrown back)
                                        react_by={7: 0.35}), meta=m)
    # (every angle that ends a turn (or the other set of angles) away from idle's start rewritten to idle's: nothing
    # spins in the game's blend back to idle)
    from .a_melee import land_on
    land_on(a, tkit.STATES["idle"][1])
    return a


# ---------------------------------------------------------------- laugh_whisper: the whisper-scream (laugh.v4)


def laugh_whisper(rig):
    L = BT.laugh("laugh_whisper")
    T = L.length
    base = a_move.idle_pose(rig, 0.0)
    gasp = L.first("gasp")
    sc = L.first("scream")
    S0 = sc.t                     # the scream's start (1.74)
    CUT = sc.t + 1.2              # its cut-off begins (2.94: the voice drops away by 3.09)
    G = [b for b in L.of("giggle")]
    g_last = G[-1].t

    def posture(t):
        """The hunch, the breath in, the rearing scream: (float fwd, float y, body fwd, body y, head fwd, head turn,
        head roll), eased from idle (0) at both ends."""
        ff = curve(t, [(0.0, 0.0), (0.22, 6.5), (g_last + 0.1, 7.5), (gasp.t, 7.0), (gasp.t + 0.16, -3.0),
                       (S0 + 0.1, -14.0), (S0 + 0.45, -16.5), (CUT - 0.1, -13.0), (CUT + 0.08, -4.0), (T, 0.0)])
        fy = curve(t, [(0.0, 0.0), (0.22, -0.9), (gasp.t, -1.0), (gasp.t + 0.17, 1.2), (S0 + 0.12, 1.9),
                       (S0 + 0.5, 2.6), (CUT, 2.1), (CUT + 0.1, 0.4), (T, 0.0)])
        bf = curve(t, [(0.0, 0.0), (0.24, 5.5), (gasp.t, 5.0), (gasp.t + 0.16, -2.0), (S0 + 0.12, -8.0),
                       (S0 + 0.5, -9.5), (CUT, -7.5), (CUT + 0.1, -1.5), (T, 0.0)])
        by = curve(t, [(0.0, 0.0), (0.22, 0.55), (gasp.t, 0.5), (gasp.t + 0.15, 1.3), (S0 + 0.2, 0.9),
                       (CUT, 0.8), (T, 0.0)])
        hf = curve(t, [(0.0, 0.0), (0.24, 5.5), (g_last, 4.0), (gasp.t - 0.05, 2.5), (gasp.t + 0.15, -8.0),
                       (S0 + 0.08, -24.0), (S0 + 0.45, -29.0), (CUT - 0.15, -25.0), (CUT + 0.06, -9.0), (T, 0.0)])
        # (turned a little towards his raised right sleeve as he titters into it; then facing his prey)
        ht = curve(t, [(0.0, 0.0), (0.24, -9.0), (g_last, -6.0), (gasp.t, -1.0), (S0, 2.0), (CUT, 1.0), (T, 0.0)])
        hr = curve(t, [(0.0, 0.0), (0.24, -5.0), (g_last, -3.0), (gasp.t, 0.0), (S0 + 0.3, 3.0), (CUT, 2.0),
                       (T, 0.0)])
        return ff, fy, bf, by, hf, ht, hr

    def body(t):
        p = copy(base)
        ff, fy, bf, by, hf, ht, hr = posture(t)
        j = jolts(t, L, scale=lambda b: 0.7 + 0.4 * b.i / max(len(G) - 1, 1))
        # the scream's shaking: the voice's vibrato (6.5 a second) growing as it climbs, the whole coat trembling
        vib = BT.hold(t, S0, CUT + 0.06, 0.12, 0.1) * (0.45 + 0.55 * tkit.smooth((t - S0) / 1.0))
        s1 = vib * math.sin(2.0 * math.pi * 6.5 * (t - S0))
        s2 = vib * math.sin(2.0 * math.pi * 6.5 * (t - S0) - 1.1)
        lean(p, "float", fwd=ff + j["ff"] + 0.8 * s2, left=1.1 * s1)
        p.pos("float", 0.0, fy + j["fy"] + 0.45 * s1, 0.0)
        lean(p, "body", fwd=bf + j["bf"] + 1.2 * s2, left=j["bl"] - 1.4 * s1)
        p.pos("body", 0.0, by + j["by"], 0.0)
        lean(p, "head", fwd=hf + j["hf"] + 2.0 * s1, turn_left=ht, left=hr + j["hl"] + 1.6 * s2)
        p.pos("hat", 0.0, j["hy"] + 0.3 * max(0.0, s1) ** 2, 0.0)
        return p, j, s1, s2

    # the right sleeve: up at his mouth as he titters into it (worked out on the hunched pose: the fingers just in
    # front of his lips); the left drawn in, sly; both flung up and wide for the scream
    hunch, _j, _a, _b = body(0.6)
    mouth = tkit.point(rig.m, hunch, "head", np.array([-1.0, 82.0, -14.0]))
    R_M = reach_for(rig, hunch, mouth, (tkit.unit((-0.45, -0.62, -0.64)), tkit.unit((0.55, 0.55, -0.62)),
                                         tkit.unit((0.85, 0.35, -0.38))))
    r_up0, r_fo0, r_hd0 = idle_dirs(rig, base, "r")
    l_up0, l_fo0, l_hd0 = idle_dirs(rig, base, "l")
    # (flung wide, the forearms raised: the upper sleeves no higher than the shoulders, where the crows perch)
    R_WIDE = (rdir(-6.0, -4.0), rdir(-12.0, 34.0), rdir(-18.0, 42.0))
    L_WIDE = (ldir(-6.0, -4.0), ldir(-12.0, 34.0), ldir(-18.0, 42.0))
    R_GASP = (rdir(30.0, -10.0), rdir(40.0, 8.0), rdir(40.0, 10.0))
    L_GASP = (ldir(28.0, -12.0), ldir(36.0, 4.0), ldir(36.0, 6.0))
    L_SLY = (ldir(34.0, -36.0), ldir(44.0, -27.0), ldir(46.0, -30.0))
    RU = [r_up0, R_M[0], R_M[0], R_GASP[0], R_WIDE[0], R_WIDE[0]]
    RF = [r_fo0, R_M[1], R_M[1], R_GASP[1], R_WIDE[1], R_WIDE[1]]
    RH = [r_hd0, R_M[2], R_M[2], R_GASP[2], R_WIDE[2], R_WIDE[2]]
    LU = [l_up0, L_SLY[0], L_SLY[0], L_GASP[0], L_WIDE[0], L_WIDE[0]]
    LF = [l_fo0, L_SLY[1], L_SLY[1], L_GASP[1], L_WIDE[1], L_WIDE[1]]
    LH = [l_hd0, L_SLY[2], L_SLY[2], L_GASP[2], L_WIDE[2], L_WIDE[2]]
    U_R = [(0.0, 0.0), (0.3, 1.0), (g_last + 0.12, 2.0), (gasp.t + 0.1, 3.0), (S0 + 0.1, 4.0, "hit"), (CUT - 0.2, 5.0)]
    U_L = [(0.0, 0.0), (0.26, 1.0), (g_last + 0.1, 2.0), (gasp.t + 0.12, 3.0), (S0 + 0.12, 4.0, "hit"),
           (CUT - 0.2, 5.0)]
    W = [(0.0, 0.0), (0.26, 1.0), (CUT - 0.15, 1.0), (T - 0.02, 0.0)]

    def frame(t):
        p, j, s1, s2 = body(t)
        w = curve(t, W)
        jerk = j["arm"] + 2.2 * s1
        sleeves(rig, p, t, (curve(t, U_R), RU, RF, RH), (curve(t, U_L), LU, LF, LH), w, w, jerk=jerk)
        # the fingers: curled at his lips as he titters (twitching with each giggle), splayed wide in the scream
        cr = curve(t, [(0.0, 0.0), (0.3, 30.0), (g_last + 0.1, 28.0), (gasp.t + 0.1, -8.0), (S0 + 0.08, -28.0),
                       (CUT - 0.1, -24.0), (T, 0.0)])
        cl = curve(t, [(0.0, 0.0), (0.28, 18.0), (g_last, 16.0), (gasp.t + 0.12, -6.0), (S0 + 0.1, -26.0),
                       (CUT - 0.1, -22.0), (T, 0.0)])
        tw = 6.0 * j["arm"]
        fingers(rig, p, "r", 0.7 * cr + tw, cr + tw, ripple=3.0 * abs(s1), t=t)
        fingers(rig, p, "l", 0.7 * cl, cl, ripple=3.0 * abs(s2), t=t)
        a_move.float_scythe(rig, p, t, period=T, k=1.0 + 0.6 * s1 * s1)
        return p

    events = [("flap", gasp.t - 0.05, gasp.t + 0.3, 0.35), ("flap", S0 - 0.02, CUT + 0.12, 0.8),
              # (the crow on his right forearm hops off as his sleeve comes up to his mouth, and back once the scream
              # is done)
              hop_off(rig, base, 9, CROW9_OFF, 0.08, T - 0.1, ease_out=0.3),
              hop_off(rig, base, 8, CROW8_OFF, gasp.t - 0.1, T - 0.1, ease_out=0.3),
              ("neutral", T - 0.35, T - 0.02)]
    wind = Wind(base=lambda t: (0.0, 0.35 * BT.hold(t, S0, CUT + 0.1, 0.15, 0.15), 0.4 * BT.hold(
        t, S0, CUT + 0.1, 0.15, 0.15)), gust=0.1, cycles=1, period=T, seed=21, up=0.3)
    return record(rig, "laugh_whisper", L, frame, events, meta=dict(scream=round(S0, 3), hits=[S0 + 0.1]), wind=wind,
                  seed=5)


# ---------------------------------------------------------------- laugh_rising: the rising cackle (laugh.v1)


def laugh_rising(rig):
    L = BT.laugh("laugh_rising")
    T = L.length
    base = a_move.idle_pose(rig, 0.0)
    G = L.of("giggle")
    H = L.of("ha")
    catch = L.first("wheeze")
    tr = L.first("trill")
    TR0, TR1 = tr.t, tr.t + tr.dur
    wz = [b for b in L.of("wheeze") if b.t > TR1]
    hh = L.of("heh")
    cr = L.first("creak")
    g0, g1 = G[0].t, G[-1].t
    h0, h1 = H[0].t, H[-1].t

    def posture(t):
        # tittering hunched; rising with the giggles; rearing back with every HA; head back at the trill; doubled over
        # wheezing; straightening on the creak
        ff = curve(t, [(0.0, 0.0), (0.2, 5.0), (g1, 3.0), (catch.t + 0.12, 0.0), (h1, -8.5), (TR0 + 0.12, -12.5),
                       (TR0 + 0.6, -13.5), (TR1 - 0.15, -9.0), (wz[0].t + 0.2, 11.0), (hh[-1].t + 0.1, 12.5),
                       (cr.t, 11.0), (T, 0.0)])
        fy = curve(t, [(0.0, 0.0), (0.2, -0.7), (g1, 0.0), (catch.t + 0.14, 0.9), (h1, 1.5), (TR0 + 0.3, 2.2),
                       (TR1 - 0.1, 1.6), (wz[0].t + 0.2, -1.0), (cr.t, -1.2), (T, 0.0)])
        bf = curve(t, [(0.0, 0.0), (0.22, 4.5), (g1, 2.5), (catch.t + 0.12, 0.0), (h1, -5.5), (TR0 + 0.15, -8.0),
                       (TR1 - 0.15, -6.0), (wz[0].t + 0.22, 8.0), (hh[-1].t + 0.1, 9.0), (cr.t, 7.5), (T, 0.0)])
        by = curve(t, [(0.0, 0.0), (0.2, 0.5), (g1, 0.6), (catch.t + 0.12, 1.1), (h1, 0.7), (TR1, 0.6),
                       (wz[0].t + 0.2, -0.3), (cr.t, -0.3), (T, 0.0)])
        hf = curve(t, [(0.0, 0.0), (0.22, 6.0), (g1, 1.0), (catch.t + 0.1, -6.0), (h1, -14.0), (TR0 + 0.1, -25.0),
                       (TR0 + 0.6, -28.0), (TR1 - 0.12, -22.0), (wz[0].t + 0.2, 10.0), (cr.t, 9.0), (T, 0.0)])
        ht = curve(t, [(0.0, 0.0), (0.22, -8.0), (g1, -4.0), (catch.t + 0.1, 0.0), (h1, 4.0), (TR1, 3.0),
                       (wz[0].t + 0.2, -3.0), (cr.t, -2.0), (T, 0.0)])
        hr = curve(t, [(0.0, 0.0), (0.22, -5.0), (g1, -2.0), (h1, 3.0), (TR0 + 0.4, 5.0), (TR1, 2.0),
                       (wz[0].t + 0.2, -4.0), (cr.t, -2.0), (T, 0.0)])
        return ff, fy, bf, by, hf, ht, hr

    def strength(b):
        if b.kind == "giggle":
            return 0.6 + 0.5 * (b.t - g0) / max(g1 - g0, 1e-6)      # (climbing)
        if b.kind == "ha":
            return 0.85 + 0.35 * (b.t - h0) / max(h1 - h0, 1e-6)    # (louder, faster)
        if b.kind == "heh":
            return 1.0 - 0.25 * hh.index(b)                          # (weaker and weaker)
        return 1.0

    def body(t):
        p = copy(base)
        ff, fy, bf, by, hf, ht, hr = posture(t)
        j = jolts(t, L, scale=strength)
        # the trill: the voice pulsing 8.5 times a second (in loudness and pitch together), the coat shaking with it
        env = BT.envelope(t, TR0, [(0.0, 0.0), (0.05, 1.0), (0.6, 0.95), (0.85, 0.6), (1.0, 0.0)])
        s1 = env * math.sin(2.0 * math.pi * 8.5 * (t - TR0))
        s2 = env * math.sin(2.0 * math.pi * 4.25 * (t - TR0) - 0.6)
        # the wheezes: each breath in lifts his chest and head a little (doubled over)
        inhale = sum(BT.hold(t, b.t, b.t + b.dur + 0.1, b.dur * 0.75, 0.16) * (1.0 - 0.2 * k) for k, b in enumerate(wz))
        inhale += BT.hold(t, catch.t, catch.t + catch.dur + 0.08, catch.dur * 0.7, 0.12)
        lean(p, "float", fwd=ff + j["ff"] + 0.7 * s2 - 1.2 * inhale, left=0.8 * s2)
        p.pos("float", 0.0, fy + j["fy"] + 0.3 * s1 + 0.3 * inhale, 0.0)
        lean(p, "body", fwd=bf + j["bf"] + 1.0 * s2 - 1.6 * inhale, left=j["bl"] - 1.1 * s2)
        p.pos("body", 0.0, by + j["by"] + 0.55 * inhale, 0.0)
        lean(p, "head", fwd=hf + j["hf"] + 1.6 * s1 - 3.0 * inhale, turn_left=ht, left=hr + j["hl"] + 1.2 * s2)
        p.pos("hat", 0.0, j["hy"] + 0.25 * max(0.0, s1) ** 2, 0.0)
        return p, j, s1, s2, inhale

    hunch, _j, _a, _b, _c = body(0.5)
    mouth = tkit.point(rig.m, hunch, "head", np.array([-1.5, 82.0, -14.0]))
    R_M = reach_for(rig, hunch, mouth, (tkit.unit((-0.45, -0.62, -0.64)), tkit.unit((0.55, 0.55, -0.62)),
                                         tkit.unit((0.85, 0.35, -0.38))))
    peak, _j, _a, _b, _c = body(TR0 + 0.5)
    R_CL = reach_for(rig, peak, tkit.point(rig.m, peak, "body", CLUTCH_ON), (tkit.unit((-0.30, -0.86, -0.40)), tkit.unit((0.55, -0.25, -0.80)),
                                           tkit.unit((0.75, -0.25, -0.62))))
    dbl, _j, _a, _b, _c = body(hh[0].t)
    R_CD = reach_for(rig, dbl, tkit.point(rig.m, dbl, "body", np.array([-6.5, 61.0, -14.5])),
                     (tkit.unit((-0.20, -0.86, -0.46)), tkit.unit((0.6, -0.3, -0.75)), tkit.unit((0.8, -0.2, -0.56))))
    # (and half way as he folds over from the trill, so the clutching hand rides his middle down with him)
    T_FOLD0, T_FOLD1 = TR1 - 0.15, wz[0].t + 0.2
    mid, _j, _a, _b, _c = body(0.5 * (T_FOLD0 + T_FOLD1))
    R_MID = reach_for(rig, mid, tkit.point(rig.m, mid, "body", 0.5 * (CLUTCH_ON + np.array([-6.5, 61.0, -14.5]))),
                      R_CD)
    r_up0, r_fo0, r_hd0 = idle_dirs(rig, base, "r")
    l_up0, l_fo0, l_hd0 = idle_dirs(rig, base, "l")
    R_OPEN = (rdir(30.0, -26.0), rdir(42.0, -12.0), rdir(44.0, -14.0))
    L_SLY = (ldir(34.0, -36.0), ldir(44.0, -27.0), ldir(46.0, -30.0))
    L_OPEN = (ldir(10.0, -10.0), ldir(14.0, 4.0), ldir(12.0, 2.0))
    L_HIGH = (ldir(-10.0, -4.0), ldir(-16.0, 46.0), ldir(-20.0, 52.0))
    L_HANG = (ldir(52.0, -56.0), ldir(64.0, -62.0), ldir(66.0, -66.0))
    # right: idle, at the mouth (tittering), held, opening, clutching his middle, clutching doubled over
    RU = [r_up0, R_M[0], R_M[0], R_OPEN[0], R_CL[0], R_CL[0], R_MID[0], R_CD[0], R_CD[0]]
    RF = [r_fo0, R_M[1], R_M[1], R_OPEN[1], R_CL[1], R_CL[1], R_MID[1], R_CD[1], R_CD[1]]
    RH = [r_hd0, R_M[2], R_M[2], R_OPEN[2], R_CL[2], R_CL[2], R_MID[2], R_CD[2], R_CD[2]]
    U_R = [(0.0, 0.0), (0.24, 1.0), (g1 + 0.05, 2.0), (h0 + 0.2, 3.0), (TR0 + 0.15, 4.0), (T_FOLD0, 5.0),
           (0.5 * (T_FOLD0 + T_FOLD1), 6.0), (T_FOLD1, 7.0), (cr.t, 8.0)]
    # left: idle, drawn in (sly), open, flung high, hanging down as he doubles over
    LU = [l_up0, L_SLY[0], L_SLY[0], L_OPEN[0], L_HIGH[0], L_HIGH[0], L_HANG[0], L_HANG[0]]
    LF = [l_fo0, L_SLY[1], L_SLY[1], L_OPEN[1], L_HIGH[1], L_HIGH[1], L_HANG[1], L_HANG[1]]
    LH = [l_hd0, L_SLY[2], L_SLY[2], L_OPEN[2], L_HIGH[2], L_HIGH[2], L_HANG[2], L_HANG[2]]
    U_L = [(0.0, 0.0), (0.22, 1.0), (g1, 2.0), (h1, 3.0), (TR0 + 0.1, 4.0), (TR1 - 0.25, 5.0),
           (wz[0].t + 0.25, 6.0), (cr.t, 7.0)]
    W = [(0.0, 0.0), (0.24, 1.0), (cr.t + 0.05, 1.0), (T - 0.02, 0.0)]

    def frame(t):
        p, j, s1, s2, inhale = body(t)
        w = curve(t, W)
        # (the right sleeve clutching his middle stays put on it: only the left is shaken)
        clutch = BT.hold(t, TR0 - 0.1, T, 0.2, 0.4)
        sleeves(rig, p, t, (curve(t, U_R), RU, RF, RH), (curve(t, U_L), LU, LF, LH), w, w,
                jerk=j["arm"] + 1.6 * s1 + 0.8 * inhale, jerk_r=(1.0 - clutch) * (j["arm"] + 1.6 * s1))
        cr_ = curve(t, [(0.0, 0.0), (0.26, 30.0), (g1 + 0.05, 28.0), (h0 + 0.15, -10.0), (TR0 + 0.2, 26.0),
                        (TR1, 26.0), (cr.t, 26.0), (T, 0.0)])
        cl_ = curve(t, [(0.0, 0.0), (0.24, 16.0), (g1, 14.0), (h1, -14.0), (TR0 + 0.15, -26.0), (TR1 - 0.2, -20.0),
                        (wz[0].t + 0.3, 18.0), (cr.t, 16.0), (T, 0.0)])
        fingers(rig, p, "r", 0.7 * cr_ + 5.0 * j["arm"], cr_ + 5.0 * j["arm"], ripple=2.5 * abs(s1), t=t)
        fingers(rig, p, "l", 0.6 * cl_, cl_, ripple=2.5 * abs(s2), t=t)
        a_move.float_scythe(rig, p, t, period=T, k=1.0 + 0.5 * s1 * s1)
        return p

    events = [("flap", catch.t, catch.t + 0.3, 0.3), ("flap", h0 - 0.05, h1 + 0.1, 0.45),
              ("flap", TR0 - 0.03, TR1 + 0.05, 0.75),
              # (the crow on his right forearm hops off as the sleeve comes up to his mouth, and back once he's
              # straightened up; the one on his left forearm lifts off as that sleeve flings up high)
              hop_off(rig, base, 9, CROW9_OFF, 0.06, T - 0.12, ease_out=0.3),
              hop_off(rig, base, 8, CROW8_OFF, h1 - 0.1, cr.t + 0.25, ease_out=0.28),
              # (and the one on his lantern, as the lantern swings up with that sleeve)
              hop_off(rig, base, 10, CROW10_OFF, h1 - 0.05, cr.t + 0.3, ease_out=0.28),
              ("neutral", T - 0.4, T - 0.02)]
    return record(rig, "laugh_rising", L, frame, events, meta=dict(peak=round(TR0, 3)), seed=6)


# ---------------------------------------------------------------- laugh_manic: the manic stutter (laugh.v3)


def laugh_manic(rig):
    L = BT.laugh("laugh_manic")
    T = L.length
    base = a_move.idle_pose(rig, 0.0)
    split = L.cues["split"]
    tr = L.first("trill")
    TR0, TR1 = tr.t, tr.t + tr.dur
    sq = L.of("squeak")
    out = sq[-1]                  # the long wheeze out
    hee = L.of("hee")
    # its bursts: the runs of syllables between the squeaky breaths
    bursts = []
    run = []
    for b in L.beats:
        if b.kind in ("ha", "catch"):
            run.append(b)
        elif run:
            bursts.append(run)
            run = []
    # each burst's crazed tilt of the head (turn, roll, lift: degrees), climbing burst by burst as the pitch climbs
    TILTS = [(10.0, 9.0, -3.0), (-13.0, -11.0, -6.0), (8.0, 14.0, -9.0), (-12.0, -8.0, -11.0), (6.0, 12.0, -14.0)]

    def tilt(t):
        """The head's crazed tilt: snapping to each burst's at its first syllable (a quick turn, a hair of overshoot)."""
        keys_t, keys_r, keys_l = [(0.0, 0.0)], [(0.0, 0.0)], [(0.0, 0.0)]
        for k, run_ in enumerate(bursts):
            a = TILTS[k % len(TILTS)]
            # (over 0.14 s, centred on its first syllable: quick, but eased, so the hat and its crows ride it)
            t0 = max(run_[0].t - 0.07, keys_t[-1][0] + 0.02)
            keys_t += [(t0, keys_t[-1][1]), (t0 + 0.14, a[0])]
            keys_r += [(t0, keys_r[-1][1]), (t0 + 0.14, a[1])]
            keys_l += [(t0, keys_l[-1][1]), (t0 + 0.14, a[2])]
        # the trill: head back, steady; the hee's fall; the wheeze straightens it
        for ks, v in ((keys_t, (2.0, 0.0, 0.0)), (keys_r, (4.0, -2.0, 0.0)), (keys_l, (-26.0, 8.0, 0.0))):
            ks += [(TR0 - 0.02, ks[-1][1]), (TR0 + 0.1, v[0]), (TR1 - 0.05, v[0]), (hee[-1].t + 0.08, v[1]),
                   (out.t + 0.25, v[1]), (T, v[2])]
        return curve(t, keys_t), curve(t, keys_r), curve(t, keys_l)

    def posture(t):
        # a crouch of glee, the fling at the split, rearing in the trill, doubling over on the hee's, the wheeze in
        # lifting him back up
        ff = curve(t, [(0.0, 0.0), (0.15, 3.5), (split - 0.02, 3.0), (split + 0.1, -9.0), (split + 0.3, -6.0),
                       (bursts[2][-1].t + 0.1, 2.0), (TR0 - 0.05, 2.5), (TR0 + 0.12, -11.0), (TR1 - 0.06, -10.0),
                       (hee[-1].t + 0.12, 12.0), (out.t + 0.12, 12.5), (T, 0.0)])
        fy = curve(t, [(0.0, 0.0), (0.15, -0.6), (split - 0.02, -0.4), (split + 0.1, 1.8), (split + 0.4, 0.8),
                       (TR0 - 0.05, 0.0), (TR0 + 0.15, 1.8), (TR1 - 0.06, 1.6), (hee[-1].t + 0.12, -1.2),
                       (out.t + 0.1, -1.0), (T, 0.0)])
        bf = curve(t, [(0.0, 0.0), (0.15, 3.0), (split - 0.02, 2.5), (split + 0.1, -6.0), (split + 0.35, -3.0),
                       (TR0 - 0.05, 2.0), (TR0 + 0.12, -6.5), (TR1 - 0.06, -6.0), (hee[-1].t + 0.12, 8.5),
                       (out.t + 0.12, 8.5), (T, 0.0)])
        by = curve(t, [(0.0, 0.0), (0.15, 0.6), (split + 0.1, 0.9), (TR0 + 0.1, 1.0), (TR1, 0.8),
                       (hee[-1].t + 0.12, -0.2), (T, 0.0)])
        return ff, fy, bf, by

    def body(t):
        p = copy(base)
        ff, fy, bf, by = posture(t)
        j = jolts(t, L)
        # the squeaks: a snatch of breath jerking him up (the last, long one: the wheeze straightening him)
        snatch = sum(BT.kick(t - b.t + 0.02, 0.08) for b in sq[:-1])
        # the "eeeee": 11 pulses a second, everything trembling
        env = BT.envelope(t, TR0, [(0.0, 0.0), (0.04, 1.0), (0.45, 0.9), (0.6, 0.0)])
        s1 = env * math.sin(2.0 * math.pi * 11.0 * (t - TR0))
        s2 = env * math.sin(2.0 * math.pi * 5.5 * (t - TR0) + 0.8)
        hturn, hroll, hlift = tilt(t)
        lean(p, "float", fwd=ff + j["ff"] - 1.2 * snatch + 0.6 * s2, left=0.7 * s2)
        p.pos("float", 0.0, fy + j["fy"] + 0.6 * snatch + 0.3 * s1, 0.0)
        lean(p, "body", fwd=bf + j["bf"] - 1.0 * snatch + 0.9 * s2, left=j["bl"] - 1.2 * s2)
        p.pos("body", 0.0, by + j["by"] + 0.7 * snatch, 0.0)
        lean(p, "head", fwd=hlift + j["hf"] - 3.0 * snatch + 1.8 * s1, turn_left=hturn, left=hroll + j["hl"] + 1.4 * s2)
        p.pos("hat", 0.0, j["hy"] + 0.35 * snatch + 0.25 * max(0.0, s1) ** 2, 0.0)
        return p, j, s1, s2, snatch

    r_up0, r_fo0, r_hd0 = idle_dirs(rig, base, "r")
    l_up0, l_fo0, l_hd0 = idle_dirs(rig, base, "l")
    # the claws: both sleeves drawn up in front of his chest, elbows out, the fingers hooked
    R_CLAW = (rdir(40.0, -22.0), rdir(78.0, 12.0), rdir(96.0, 6.0))
    L_CLAW = (ldir(40.0, -22.0), ldir(78.0, 12.0), ldir(96.0, 6.0))
    R_FLING = (rdir(-8.0, -4.0), rdir(-14.0, 16.0), rdir(-18.0, 20.0))
    L_FLING = (ldir(-8.0, -4.0), ldir(-14.0, 16.0), ldir(-18.0, 20.0))
    R_UPC = (rdir(30.0, -6.0), rdir(66.0, 50.0), rdir(80.0, 58.0))
    L_UPC = (ldir(30.0, -6.0), ldir(66.0, 50.0), ldir(80.0, 58.0))
    dbl, _j, _a, _b, _c = body(hee[-1].t + 0.12)
    R_CD = reach_for(rig, dbl, tkit.point(rig.m, dbl, "body", np.array([-6.5, 61.0, -14.5])),
                     (tkit.unit((-0.20, -0.86, -0.46)), tkit.unit((0.6, -0.3, -0.75)), tkit.unit((0.8, -0.2, -0.56))))
    L_HANG = (ldir(52.0, -56.0), ldir(64.0, -62.0), ldir(66.0, -66.0))
    # right: idle, claw, claw, flung, claw, claws up by his face (trill), clutching his middle doubled over
    RU = [r_up0, R_CLAW[0], R_CLAW[0], R_FLING[0], R_CLAW[0], R_CLAW[0], R_UPC[0], R_UPC[0], R_CD[0], R_CD[0]]
    RF = [r_fo0, R_CLAW[1], R_CLAW[1], R_FLING[1], R_CLAW[1], R_CLAW[1], R_UPC[1], R_UPC[1], R_CD[1], R_CD[1]]
    RH = [r_hd0, R_CLAW[2], R_CLAW[2], R_FLING[2], R_CLAW[2], R_CLAW[2], R_UPC[2], R_UPC[2], R_CD[2], R_CD[2]]
    LU = [l_up0, L_CLAW[0], L_CLAW[0], L_FLING[0], L_CLAW[0], L_CLAW[0], L_UPC[0], L_UPC[0], L_HANG[0], L_HANG[0]]
    LF = [l_fo0, L_CLAW[1], L_CLAW[1], L_FLING[1], L_CLAW[1], L_CLAW[1], L_UPC[1], L_UPC[1], L_HANG[1], L_HANG[1]]
    LH = [l_hd0, L_CLAW[2], L_CLAW[2], L_FLING[2], L_CLAW[2], L_CLAW[2], L_UPC[2], L_UPC[2], L_HANG[2], L_HANG[2]]
    U = [(0.0, 0.0), (0.26, 1.0), (split - 0.04, 2.0), (split + 0.1, 3.0, "hit"), (bursts[2][0].t + 0.02, 3.0),
         (bursts[3][0].t - 0.03, 4.0), (TR0 - 0.08, 5.0), (TR0 + 0.08, 6.0), (TR1 - 0.04, 7.0),
         (hee[-1].t + 0.12, 8.0), (out.t + 0.1, 9.0)]
    W = [(0.0, 0.0), (0.26, 1.0), (out.t + 0.15, 1.0), (T - 0.02, 0.0)]

    def frame(t):
        p, j, s1, s2, snatch = body(t)
        w = curve(t, W)
        u = curve(t, U)
        sleeves(rig, p, t, (u, RU, RF, RH), (u + 0.03, LU, LF, LH), w, w, jerk=j["arm"] + 2.0 * s1 + 1.5 * snatch)
        # the claws hooked and twitching; splayed in the fling
        # (splayed from the fling until the sleeves come back in to claw for the fourth burst)
        c = curve(t, [(0.0, 0.0), (0.26, 34.0), (split - 0.04, 32.0), (split + 0.08, -26.0),
                      (bursts[2][0].t + 0.02, -18.0), (bursts[3][0].t - 0.03, 30.0), (TR0 + 0.08, 44.0), (TR1, 40.0),
                      (hee[-1].t + 0.12, 32.0), (out.t + 0.2, 26.0), (T, 0.0)])
        cl = curve(t, [(0.0, 0.0), (0.26, 30.0), (split - 0.04, 30.0), (split + 0.08, -24.0),
                       (bursts[2][0].t + 0.02, -16.0), (bursts[3][0].t - 0.03, 28.0), (TR0 + 0.08, 42.0), (TR1, 36.0),
                       (hee[-1].t + 0.12, 10.0), (T, 0.0)])
        tw = 7.0 * j["arm"]
        fingers(rig, p, "r", 0.7 * c + tw, c + tw, ripple=5.0 * BT.hold(t, 0.1, TR1, 0.1, 0.2) + 3.0 * abs(s1), t=t)
        fingers(rig, p, "l", 0.7 * cl + tw, cl + tw, ripple=5.0 * BT.hold(t, 0.1, TR1, 0.1, 0.2) + 3.0 * abs(s1),
                t=t + 0.13)
        a_move.float_scythe(rig, p, t, period=T, k=1.0 + 0.6 * s1 * s1)
        return p

    events = [("flap", split - 0.05, split + 0.45, 0.8), ("flap", TR0 - 0.03, TR1 + 0.05, 0.7),
              ("flap", 0.05, 0.3, 0.25), ("flap", bursts[3][0].t, bursts[3][-1].t + 0.1, 0.3),
              hop_off(rig, base, 9, CROW9_OFF, 0.04, T - 0.12, ease_out=0.3),
              hop_off(rig, base, 8, CROW8_OFF, 0.06, T - 0.1, ease_out=0.3),
              hop_off(rig, base, 10, CROW10_OFF, split - 0.22, T - 0.08, ease_out=0.3),
              ("neutral", T - 0.35, T - 0.02)]
    wind = Wind(base=lambda t: (0.0, 0.6 * BT.kick(t - split + 0.02, 0.12), 0.3 * BT.kick(t - split, 0.15)),
                gust=0.1, cycles=1, period=T, seed=23, up=0.3)
    return record(rig, "laugh_manic", L, frame, events, meta=dict(split=round(split, 3), hits=[split, split + 0.1]),
                  wind=wind, seed=7)


NAMES = ("laugh_whisper", "laugh_rising", "laugh_manic")


def animations(rig):
    return {name: globals()[name](rig) for name in NAMES}
