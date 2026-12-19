"""
The Lord of the Flock's face (the user, November 30, 2026: "I want to make his face more animated, like his death and
stuff: he should open and close his mouth for stuff, make sad and mad faces"). His painted sack face is rigged
(rig._face_rig: FACE_BONES): its brows, its eyes and their glow, its mouth's corners and its jaw. Here:

  * a face is a few numbers (FACE: brow lifts and tilts, how open each eye is, the glow, the corners' grin, the jaw);
    apply() writes them onto a pose's face bones;
  * expressions (NEUTRAL, SLY, GLEE, MAD, SNARL, ROAR, SHOUT, WIDE, PAIN, SHOCK, SAD, SCREAM, BLANK, DORMANT, WINK,
    GRIN) are dicts of those numbers;
  * every animation's face is a function of time (FACES[name]), its expressions eased one into the next with the kit's
    curves (anticipation, a short hold on each, overshoot and settle), with blinks and a cackling jaw layered on top.
    tkit.record() looks it up by the animation's name, so the animation modules don't change.

Every once-animation's face starts and ends on idle's at its start (NEUTRAL: the face as designed, a sly leer); idle's
face is NEUTRAL over its first 0.35 s and its last 0.5 s, so a blend into or out of it has nothing to swing. The loops'
faces repeat exactly.

Signs (the face bones' channels, as written): a brow's or an eye's tilt + raises its inner end (worried, sad), - lowers
it (mad); a corner's grin + turns it up; the jaw + opens the mouth (units the lower lip drops).
"""
import math

from .tkit import curve, loop_curve, smooth

# ---------------------------------------------------------------- the face's numbers

FACE = dict(
    brow_l=0.0, brow_r=0.0,      # each brow lifted (units; - lowered)
    tilt_l=0.0, tilt_r=0.0,      # each brow's inner end raised (degrees; - lowered: a scowl)
    knit=0.0,                    # the brows drawn in towards each other (units)
    eye_l=1.0, eye_r=1.0,        # how open each eye is (1 as designed, 0 shut, past 1 wide)
    slant=0.0,                   # both eyes' inner corners raised (degrees; - lowered: meaner)
    glow=1.0,                    # the green glow's height in the eye (1 as designed; more: wide pupils)
    light=1.0,                   # the eyes' light (1 lit, 0 out)
    grin_l=0.0, grin_r=0.0,      # each corner of the leer turned up (degrees; - down)
    jaw=0.0,                     # the mouth open: units the lower lip drops (0 shut; at most JAW_MAX)
    pinch=0.6,                   # how far the corners pinch back shut as the jaw drops (0 square, 1 pointed)
    jaw_tilt=0.0,                # the jaw cocked to one side (degrees; + its own left side down)
)
JAW_MAX = 2.6           # (the dark inside behind the lips fills a gap up to about 2.8)
CORNER_REACH = 3.2      # units from a corner's pivot to its tip (how far it turns back up to pinch the mouth shut)
PINCH_MAX = 40.0        # degrees
EYE_NARROW = 0.12       # an eye's width follows its openness a little (shut: 12% narrower)


def face(**kw):
    out = dict(FACE)
    out.update(kw)
    return out


def apply(p, f):
    """Writes face `f` (any of FACE's numbers; the rest as designed) onto pose p's face bones."""
    v = dict(FACE)
    v.update(f)
    p["brow_l"] = [[0.0, 0.0, v["tilt_l"]], [-v["knit"], v["brow_l"], 0.0], [1.0, 1.0, 1.0]]
    p["brow_r"] = [[0.0, 0.0, -v["tilt_r"]], [v["knit"], v["brow_r"], 0.0], [1.0, 1.0, 1.0]]
    for side, sg in (("l", 1.0), ("r", -1.0)):
        e = max(v[f"eye_{side}"], 0.02)
        p[f"eye_{side}"] = [[0.0, 0.0, sg * v["slant"]], [0.0, 0.0, 0.0], [1.0 + EYE_NARROW * min(e - 1.0, 0.3), e, 1.0]]
        k = max(v["light"], 0.0)
        g = k * max(v["glow"], 0.0) * smooth((e - 0.1) / 0.45)
        if k < 1e-4 or g < 1e-4:
            k = g = 0.0
        p[f"glow_{side}"] = [[0.0, 0.0, 0.0], [0.0, 0.0, 0.0], [k, g, k]]
    jaw = min(max(v["jaw"], 0.0), JAW_MAX)
    pinch = min(PINCH_MAX, max(v["pinch"], 0.0) * math.degrees(math.atan2(jaw, CORNER_REACH)))
    p["mouth_l"] = [[0.0, 0.0, -v["grin_l"]], [0.0, 0.0, 0.0], [1.0, 1.0, 1.0]]
    p["mouth_r"] = [[0.0, 0.0, v["grin_r"]], [0.0, 0.0, 0.0], [1.0, 1.0, 1.0]]
    p["jaw"] = [[0.0, 0.0, v["jaw_tilt"]], [0.0, -jaw, 0.0], [1.0, 1.0, 1.0]]
    p["jaw_l"] = [[0.0, 0.0, -(v["grin_l"] + pinch) - v["jaw_tilt"]], [0.0, 0.0, 0.0], [1.0, 1.0, 1.0]]
    p["jaw_r"] = [[0.0, 0.0, v["grin_r"] + pinch - v["jaw_tilt"]], [0.0, 0.0, 0.0], [1.0, 1.0, 1.0]]
    return p


# ---------------------------------------------------------------- expressions

NEUTRAL = {}                                     # the sly leer as designed (idle's face)
SLY = dict(grin_l=6.0, grin_r=4.0, brow_l=0.4, tilt_l=-4.0, eye_l=0.82, eye_r=0.74)
GLEE = dict(grin_l=14.0, grin_r=14.0, brow_l=0.6, brow_r=0.75, tilt_l=7.0, tilt_r=11.0, eye_l=0.55, eye_r=0.55,
            jaw=0.5, pinch=0.7)
GRIN = dict(grin_l=17.0, grin_r=17.0, brow_l=0.55, brow_r=0.6, tilt_l=3.0, tilt_r=5.0, eye_l=0.62, eye_r=0.6,
            jaw=0.35, pinch=0.85)
MAD = dict(brow_l=-0.75, brow_r=-0.45, tilt_l=-11.0, tilt_r=-12.0, knit=0.5, eye_l=0.6, eye_r=0.6, slant=-6.0,
           grin_l=-5.0, grin_r=-4.0)
SNARL = dict(MAD, jaw=0.95, pinch=0.25, grin_l=-10.0, grin_r=-8.0)
ROAR = dict(MAD, jaw=2.35, pinch=0.45, grin_l=-7.0, grin_r=-6.0, eye_l=0.7, eye_r=0.7)
SHOUT = dict(brow_l=0.35, brow_r=0.2, tilt_l=-11.0, tilt_r=-7.0, knit=0.3, eye_l=1.22, eye_r=1.22, glow=1.15,
             jaw=2.5, pinch=0.3, grin_l=-3.0, grin_r=-2.0)
WIDE = dict(brow_l=0.9, brow_r=1.0, tilt_l=4.0, tilt_r=8.0, eye_l=1.38, eye_r=1.38, glow=1.25)
PAIN = dict(brow_l=0.7, brow_r=0.8, tilt_l=17.0, tilt_r=19.0, knit=0.3, eye_l=0.2, eye_r=0.2, jaw=1.7, pinch=0.75,
            grin_l=-11.0, grin_r=-10.0)
SHOCK = dict(brow_l=1.0, brow_r=1.1, tilt_l=8.0, tilt_r=10.0, eye_l=1.45, eye_r=1.45, glow=1.3, jaw=2.2, pinch=0.95,
             grin_l=-8.0, grin_r=-6.0)
SAD = dict(brow_l=0.5, brow_r=0.85, tilt_l=33.0, tilt_r=38.0, knit=0.25, eye_l=0.62, eye_r=0.62, slant=14.0,
           grin_l=-36.0, grin_r=-32.0, jaw=0.5, pinch=0.9)
SCREAM = dict(brow_l=0.95, brow_r=1.05, tilt_l=13.0, tilt_r=15.0, eye_l=1.38, eye_r=1.38, glow=1.25, jaw=2.6,
              pinch=0.35, grin_l=-6.0, grin_r=-5.0)
BLANK = dict(brow_l=-0.25, brow_r=0.2, tilt_l=5.0, tilt_r=8.0, eye_l=0.8, eye_r=0.78, grin_l=-8.0, grin_r=-5.0,
             jaw=0.55, pinch=0.8)
DORMANT = dict(light=0.0, brow_l=-0.2, brow_r=0.1, tilt_l=7.0, tilt_r=9.0, eye_l=0.6, eye_r=0.58, slant=4.0,
               grin_l=-12.0, grin_r=-9.0)
WINK = dict(eye_r=0.06, brow_r=-0.4, tilt_r=-7.0, brow_l=0.85, tilt_l=-7.0, eye_l=0.88, grin_l=12.0, grin_r=17.0)
EXPRESSIONS = dict(NEUTRAL=NEUTRAL, SLY=SLY, GLEE=GLEE, GRIN=GRIN, MAD=MAD, SNARL=SNARL, ROAR=ROAR, SHOUT=SHOUT,
                   WIDE=WIDE, PAIN=PAIN, SHOCK=SHOCK, SAD=SAD, SCREAM=SCREAM, BLANK=BLANK, DORMANT=DORMANT, WINK=WINK)


def mix(*parts):
    """Expressions merged, later ones winning; a (weight, expression) pair scales its change from the design."""
    out = {}
    for e in parts:
        if isinstance(e, tuple):
            w, e = e
            e = {k: FACE[k] + (val - FACE[k]) * w for k, val in e.items()}
        out.update(e)
    return out


# ---------------------------------------------------------------- tracks: expressions over time


def track(seq, loop_len=None):
    """A face over time from [(time, expression[, "hit"]), ...]: each number eased through its keys with the kit's
    curves (holds where two keys agree; "hit" arrives at full speed). With loop_len, a loop (its keys repeat)."""
    names = set()
    for k in seq:
        names.update(k[1])

    def f(t):
        out = {}
        for n in names:
            ks = [(k[0], k[1].get(n, FACE[n])) + tuple(k[2:]) for k in seq]
            out[n] = loop_curve(t, ks, loop_len) if loop_len else curve(t, ks)
        return out

    return f


def smoother(x):
    """0..1 eased in and out with no jump in its acceleration either (quintic)."""
    x = min(max(x, 0.0), 1.0)
    return x * x * x * (x * (6.0 * x - 15.0) + 10.0)


def blink(t, t0, dur=0.22, depth=0.94):
    """How far a blink starting at t0 has closed the lids (0..depth): quick to close, a beat shut, slower to open."""
    a, b = t0 + 0.32 * dur, t0 + 0.45 * dur
    if t <= t0 or t >= t0 + dur:
        return 0.0
    if t < a:
        return depth * smoother((t - t0) / (a - t0))
    if t < b:
        return depth
    return depth * (1.0 - smoother((t - b) / (t0 + dur - b)))


def lids(f, k):
    """Face f with both eyes closed by k (0..1) of the way."""
    f["eye_l"] = f.get("eye_l", 1.0) * (1.0 - k)
    f["eye_r"] = f.get("eye_r", 1.0) * (1.0 - k)
    return f


def beats(t, t0, t1, freq, rise=0.1, fall=0.4, phase=0.0, sharp=1.3):
    """A jaw working open and shut at `freq` from t0 to t1 (0..1, always from shut), under a smooth envelope."""
    env = smooth((t - t0) / rise) * (1.0 - smooth((t - (t1 - fall)) / fall))
    if env <= 0.0:
        return 0.0
    s = math.sin(math.pi * freq * (t - t0) + phase) ** 2
    return env * s ** sharp


def _fade_to_neutral(f, t, t0, t1):
    """Face f eased onto NEUTRAL between t0 and t1 (the end of a once-animation, so its last frames are idle's)."""
    w = smooth((t - t0) / (t1 - t0))
    if w <= 0.0:
        return f
    return {k: FACE[k] + (f.get(k, FACE[k]) - FACE[k]) * (1.0 - w) for k in set(f) | {"jaw"}}


# ---------------------------------------------------------------- every animation's face


def face_dormant(t):
    # hung on its pole: the face's light out, the lids heavy, the leer slackened into a sad droop, still
    return dict(DORMANT)


IDLE_T = 3.2


def face_idle(t):
    # his sly leer as designed; as his head turns to look round (a_move.IDLE_LOOK) he blinks slowly, the raised brow
    # arches a little further and the leer hooks up a touch; NEUTRAL over the loop's first 0.35 s and its last 0.5 s
    sly = loop_curve(t, [(0.0, 0.0), (0.35, 0.0), (0.95, 1.0), (1.55, 0.9), (2.25, 0.25), (2.7, 0.0)], IDLE_T)
    f = mix((sly, dict(brow_l=0.35, tilt_l=-4.0, grin_l=4.0, eye_r=0.86)))
    # a brow twitch on the scowling side as the look comes back round
    tw = loop_curve(t, [(0.0, 0.0), (1.75, 0.0), (1.87, 1.0), (1.97, 0.85), (2.2, 0.0)], IDLE_T)
    f["brow_r"] = f.get("brow_r", 0.0) - 0.3 * tw
    f["tilt_r"] = f.get("tilt_r", 0.0) - 5.0 * tw
    return lids(f, blink(t, 0.5, 0.4))


GLIDE_T = 1.6
DASH_T = 0.8


def face_glide(t):
    # eyes narrowed on his prey, teeth bared in a snarl, the jaw working a little with the glide's undulation
    w = 2.0 * math.pi * t / GLIDE_T
    f = mix(SNARL, dict(eye_l=0.58, eye_r=0.55))
    f["jaw"] = 0.85 + 0.12 * math.sin(2.0 * w - 1.0)
    f["brow_l"] = f["brow_l"] - 0.06 * math.sin(2.0 * w - 1.4)
    return f


def face_dash(t):
    # the lunge: the snarl gone savage, eyes slitted, the mouth wide
    w = 2.0 * math.pi * t / DASH_T
    f = mix(SNARL, dict(eye_l=0.48, eye_r=0.45, brow_l=-0.65, brow_r=-0.5, tilt_l=-19.0, tilt_r=-13.0,
                        grin_l=-12.0, grin_r=-10.0))
    f["jaw"] = 1.45 + 0.15 * math.sin(2.0 * w - 1.3)
    return f


def face_wake(t):
    # dark and slack; a twitch; the eyes light and snap open wide as the head snaps up (eyes 0.5), the leer spreads
    # and the mouth cackles open with the head's cackle (0.62), then it settles into his leer for idle
    f = track([(0.0, DORMANT), (0.16, DORMANT), (0.24, mix(DORMANT, dict(tilt_l=4.0, tilt_r=5.0, eye_l=0.5,
                                                                          eye_r=0.48))),
               (0.42, mix(DORMANT, dict(eye_l=0.45, eye_r=0.45, light=0.0))),
               (0.57, mix(WIDE, dict(eye_l=1.5, eye_r=1.5, glow=1.4, grin_l=-3.0, grin_r=-2.0))),
               (0.68, mix(WIDE, dict(grin_l=4.0, grin_r=4.0))),
               (0.86, mix(GLEE, dict(eye_l=0.9, eye_r=0.9, jaw=0.6))), (1.35, mix(GLEE, dict(eye_l=0.75, eye_r=0.72))),
               (1.8, SLY), (2.15, NEUTRAL)])(t)
    # (the eyes light at `eyes`, with a flash: a_move.WAKE_CUES)
    f["light"] = curve(t, [(0.0, 0.0), (0.48, 0.0), (0.56, 1.14), (0.63, 0.96), (0.72, 1.0)])
    f["jaw"] = f.get("jaw", 0.0) + 1.5 * beats(t, 0.62, 1.4, 4.5, rise=0.12, fall=0.45)
    return _fade_to_neutral(f, t, 2.0, 2.2)


def face_hurt(t):
    # a pained flinch: brows shoot up, eyes squeezed, a gasp; then back into his leer
    return track([(0.0, NEUTRAL), (0.1, PAIN), (0.17, mix(PAIN, dict(jaw=1.4))),
                  (0.32, mix((0.35, PAIN))), (0.46, NEUTRAL)])(t)


def _swing_face(t, extra=(), easing=True):
    """The swipes' shared face: mad from the snatch, eyes narrowing in the wind-up, teeth clenched; a roar on the cut
    (hit1 0.42), half shut, a bigger roar on the backhand (hit2 0.78); `extra` keys after that."""
    seq = [(0.0, NEUTRAL), (0.12, mix(MAD, dict(eye_l=0.75, eye_r=0.75))),
           (0.3, mix(MAD, dict(eye_l=0.5, eye_r=0.5, grin_l=-9.0, grin_r=-8.0))),
           (0.46, mix(ROAR, dict(jaw=1.8))), (0.6, mix(SNARL, dict(jaw=0.7))),
           (0.83, ROAR)]
    # (after the backhand: easing off already, so the next expression flows on without a stop; swipe3 holds the roar
    # into its spin)
    seq.append((0.92, mix(ROAR, dict(jaw=2.0, grin_l=-3.0, grin_r=-2.5, tilt_l=-7.0, tilt_r=-7.0, brow_l=-0.4))
                if easing else mix(ROAR, dict(jaw=1.7, grin_l=-8.0, grin_r=-7.0))))
    return track(seq + list(extra))(t)


def face_swipe(t):
    f = _swing_face(t, [(1.08, mix(SLY, dict(grin_l=10.0, grin_r=8.0, jaw=0.25))), (1.3, NEUTRAL)])
    return f


def face_swipe3(t):
    # ...then the spin: the snarl held as he whirls, the biggest roar on the third blow (hit3 1.18), and a wide gleeful
    # grin as he twirls the scythe and lets it go
    f = _swing_face(t, easing=False, extra=[(1.04, mix(SNARL, dict(jaw=1.0))), (1.21, mix(ROAR, dict(jaw=2.55, eye_l=0.62, eye_r=0.62))),
                        (1.36, mix(ROAR, dict(jaw=1.9, grin_l=-1.0, grin_r=-1.0, tilt_l=-6.0, tilt_r=-5.0,
                                              brow_l=-0.3, brow_r=-0.2))),
                        (1.54, mix(GRIN, dict(jaw=0.6))), (1.72, GRIN),
                        (1.9, NEUTRAL)])
    return f


def face_send_crows(t):
    # glaring down as he gathers (mad, lips tight), eyes flaring wide as the coat flares, then the shout on his command
    # (mouth wide, 0.84-1.12), and back to his leer
    return track([(0.0, NEUTRAL), (0.28, mix(MAD, dict(eye_l=0.55, eye_r=0.55, grin_l=-9.0, grin_r=-8.0))),
                  (0.36, mix(MAD, dict(eye_l=0.52, eye_r=0.52, grin_l=-9.0, grin_r=-8.0))),
                  (0.55, mix(WIDE, dict(jaw=0.8, pinch=0.8))), (0.64, mix(WIDE, dict(jaw=0.7, pinch=0.8))),
                  (0.89, mix(SHOUT, dict(jaw=2.6))), (1.05, SHOUT), (1.18, mix(SHOUT, dict(jaw=1.6))),
                  (1.45, mix((0.3, SLY))), (1.6, NEUTRAL)])(t)


def face_lob(t):
    # a sly grin as he reaches for the bomb, the raised brow arching; a wink as he lobs it (release 1.25)
    f = track([(0.0, NEUTRAL), (0.3, SLY), (0.65, mix(SLY, dict(grin_l=9.0, grin_r=7.0))),
               (1.05, mix(SLY, dict(grin_l=10.0, grin_r=8.0, eye_l=0.7, eye_r=0.6))),
               (1.22, WINK), (1.42, WINK), (1.6, mix((0.4, SLY))), (1.8, NEUTRAL)])(t)
    return f


# ---------------------------------------------------------------- the three laughs (round 2), on their sounds' beats


def _jaw_beats(t, L, amp, p=None, lead=None, scale=None):
    """The jaw snapping open on every syllable of the kinds in `amp` ({kind: how far}) and shut after (beats.kick: open
    at the voice's onset, from `lead` before it)."""
    from . import beats as BT
    P = dict(giggle=0.042, ha=0.038, catch=0.03, hee=0.038, heh=0.045)
    LEAD = dict(giggle=0.014, ha=0.022, catch=0.014, hee=0.016, heh=0.03)
    out = 0.0
    for b in L.beats:
        a = amp.get(b.kind)
        if a is None:
            continue
        s = scale(b) if scale else 1.0
        out += a * s * BT.kick(t - (b.t - (LEAD.get(b.kind, 0.02) if lead is None else lead)),
                               P.get(b.kind, 0.04) if p is None else p)
    return out


def _squeeze(t, L, kinds, depth, p=0.05):
    """The eyes squeezing a little with every syllable of `kinds` (0..depth)."""
    from . import beats as BT
    return min(0.9, sum(depth * BT.kick(t - b.t, p) for b in L.beats if b.kind in kinds))


def face_laugh_whisper(t):
    # tittering into his sleeve (eyes slitted with glee, the leer spread, the lips pressed, the jaw just parting with
    # each whispered giggle); the held silence (the eyes opening, cold); the breath in (eyes wide, mouth open); the
    # scream (the maw gaping, eyes blazing, brows twisted in fury, the jaw quivering with the voice), cut off: shut
    from . import beats as BT
    L = BT.laugh("laugh_whisper")
    T = L.length
    g = L.of("giggle")
    gasp, sc = L.first("gasp"), L.first("scream")
    cut = sc.t + 1.2
    titter = mix(GLEE, dict(eye_l=0.36, eye_r=0.34, brow_l=0.55, brow_r=0.7, jaw=0.0, grin_l=15.0, grin_r=16.0))
    stare = mix(WIDE, dict(eye_l=1.12, eye_r=1.1, glow=1.15, grin_l=6.0, grin_r=7.0, brow_l=0.3, brow_r=0.4,
                           tilt_l=-4.0, tilt_r=-3.0))
    breath = mix(WIDE, dict(eye_l=1.42, eye_r=1.42, glow=1.3, jaw=1.0, pinch=0.8, grin_l=-2.0, grin_r=-2.0))
    fury = mix(SCREAM, dict(tilt_l=-9.0, tilt_r=-8.0, knit=0.45, brow_l=0.35, brow_r=0.45, eye_l=1.3, eye_r=1.3,
                            glow=1.35, jaw=2.35, grin_l=-9.0, grin_r=-8.0))
    f = track([(0.0, NEUTRAL), (0.2, titter), (g[-1].t + 0.12, titter), (gasp.t - 0.12, stare),
               (gasp.t + 0.1, breath), (sc.t - 0.02, breath), (sc.t + 0.05, fury, "hit"), (sc.t + 0.5, fury),
               (cut - 0.02, mix(fury, dict(jaw=2.2))), (cut + 0.08, mix(SHOCK, dict(jaw=0.3, eye_l=1.1, eye_r=1.1))),
               (T, NEUTRAL)])(t)
    f["jaw"] = f.get("jaw", 0.0) + _jaw_beats(t, L, dict(giggle=0.38), scale=lambda b: 0.8 + 0.3 * b.i / 8.0)
    # (the scream's quiver: its vibrato, growing as it climbs)
    vib = BT.hold(t, sc.t, cut, 0.12, 0.08) * (0.4 + 0.6 * smooth((t - sc.t) / 1.0))
    f["jaw"] = f["jaw"] - 0.18 * vib * (0.5 + 0.5 * math.sin(2.0 * math.pi * 6.5 * (t - sc.t)))
    f["eye_l"] = f.get("eye_l", 1.0) * (1.0 - _squeeze(t, L, ("giggle",), 0.25))
    f["eye_r"] = f.get("eye_r", 1.0) * (1.0 - _squeeze(t, L, ("giggle",), 0.25))
    return f


def face_laugh_rising(t):
    # tittering behind his sleeve (eyes slitted, lips pressed, parting with each giggle); the catch of breath (eyes
    # popping, mouth open); each HA a snap of the jaw (eyes squeezed with glee, brows up); the trill (the jaw wide,
    # fluttering with the voice); the wheezing (worn out: brows up in the middle, eyes screwed shut, the mouth gasping
    # open, each heh a little snap); the jaw creaking shut as he straightens
    from . import beats as BT
    L = BT.laugh("laugh_rising")
    T = L.length
    g, h, hh = L.of("giggle"), L.of("ha"), L.of("heh")
    catch, tr, cr = L.first("wheeze"), L.first("trill"), L.first("creak")
    wz = [b for b in L.of("wheeze") if b.t > tr.t]
    titter = mix(GLEE, dict(eye_l=0.4, eye_r=0.38, brow_l=0.5, brow_r=0.62, jaw=0.0, grin_l=13.0, grin_r=14.0))
    cackle = mix(GLEE, dict(eye_l=0.34, eye_r=0.32, brow_l=0.95, brow_r=1.05, jaw=0.25, grin_l=16.0, grin_r=17.0))
    trill = mix(GLEE, dict(eye_l=0.24, eye_r=0.22, brow_l=1.0, brow_r=1.1, tilt_l=12.0, tilt_r=14.0, jaw=2.0,
                           pinch=0.55, grin_l=14.0, grin_r=15.0))
    spent = mix(PAIN, dict(eye_l=0.16, eye_r=0.14, jaw=0.55, grin_l=2.0, grin_r=3.0, tilt_l=14.0, tilt_r=16.0))
    f = track([(0.0, NEUTRAL), (0.2, titter), (g[-1].t + 0.05, mix(titter, dict(eye_l=0.5, eye_r=0.48))),
               (catch.t + 0.08, mix(WIDE, dict(jaw=0.95, eye_l=1.25, eye_r=1.25))), (h[0].t - 0.04, cackle),
               (h[-1].t + 0.05, cackle), (tr.t + 0.06, trill, "hit"), (tr.t + 0.75, trill),
               (tr.t + tr.dur, mix(trill, dict(jaw=0.9))), (wz[0].t + 0.15, spent), (cr.t, spent),
               (cr.t + 0.2, mix((0.4, spent))), (T, NEUTRAL)])(t)
    f["jaw"] = f.get("jaw", 0.0) + _jaw_beats(t, L, dict(giggle=0.42, ha=1.85, heh=0.85),
                                              scale=lambda b: (0.75 + 0.35 * g.index(b) / 6.0) if b.kind == "giggle"
                                              else ((0.9 + 0.2 * h.index(b) / 7.0) if b.kind == "ha"
                                                    else 1.0 - 0.22 * hh.index(b)))
    env = BT.envelope(t, tr.t, [(0.0, 0.0), (0.05, 1.0), (0.6, 0.95), (0.85, 0.6), (1.0, 0.0)])
    f["jaw"] += 0.42 * env * (0.5 + 0.5 * math.sin(2.0 * math.pi * 8.5 * (t - tr.t))) ** 1.4 - 0.2 * env
    # (each wheeze: the mouth dragged wider as he gasps the breath in)
    for k, b in enumerate(wz):
        f["jaw"] += (0.55 - 0.1 * k) * BT.hold(t, b.t, b.t + b.dur + 0.06, b.dur * 0.7, 0.1)
    f["jaw"] += 0.25 * BT.hold(t, catch.t, catch.t + catch.dur, 0.08, 0.06)
    sq = _squeeze(t, L, ("ha",), 0.35)
    f["eye_l"] = f.get("eye_l", 1.0) * (1.0 - sq)
    f["eye_r"] = f.get("eye_r", 1.0) * (1.0 - sq)
    return f


def face_laugh_manic(t):
    # crazed: eyes blazing wide and uneven, the grin stretched, every syllable a snap of the jaw (a caught one shut dead
    # at once), each squeaky breath a gasp; at the split the eyes flare and the grin splits wider; the "eeeee" (the
    # grin stretched tight, the jaw trembling with it); three hee's (eyes squeezing); the wheeze out (the mouth open,
    # the eyes heavy), back to his leer
    from . import beats as BT
    L = BT.laugh("laugh_manic")
    T = L.length
    split = L.cues["split"]
    tr = L.first("trill")
    sq = L.of("squeak")
    out = sq[-1]
    hee = L.of("hee")
    crazed = mix(GRIN, dict(eye_l=1.32, eye_r=1.16, glow=1.3, brow_l=1.0, brow_r=0.55, tilt_l=6.0, tilt_r=-4.0,
                            jaw=0.2, grin_l=19.0, grin_r=17.0))
    flare = mix(crazed, dict(eye_l=1.45, eye_r=1.4, glow=1.4, brow_l=1.1, brow_r=1.0, grin_l=22.0, grin_r=22.0,
                             jaw=1.2))
    eee = mix(crazed, dict(eye_l=1.38, eye_r=1.3, jaw=1.1, pinch=0.2, grin_l=23.0, grin_r=23.0))
    worn = mix(GLEE, dict(eye_l=0.3, eye_r=0.28, jaw=0.9, brow_l=0.7, brow_r=0.8, tilt_l=10.0, tilt_r=12.0))
    f = track([(0.0, NEUTRAL), (0.08, crazed), (split - 0.04, crazed), (split + 0.06, flare, "hit"),
               (split + 0.35, crazed), (tr.t - 0.03, crazed), (tr.t + 0.05, eee), (tr.t + tr.dur - 0.05, eee),
               (hee[0].t, mix(GLEE, dict(eye_l=0.5, eye_r=0.48, jaw=0.3))), (hee[-1].t + 0.1, worn),
               (out.t + 0.3, mix(worn, dict(jaw=0.7, eye_l=0.5, eye_r=0.5))), (T, NEUTRAL)])(t)
    f["jaw"] = f.get("jaw", 0.0) + _jaw_beats(t, L, dict(ha=1.75, catch=1.25, hee=0.95))
    # (the squeaky snatches of breath: the mouth drawn open a moment, the eyes popping)
    for b in sq[:-1]:
        k = BT.kick(t - b.t, 0.045)
        f["jaw"] += 0.5 * k
        f["eye_l"] = f.get("eye_l", 1.0) + 0.15 * k
        f["eye_r"] = f.get("eye_r", 1.0) + 0.15 * k
    env = BT.envelope(t, tr.t, [(0.0, 0.0), (0.04, 1.0), (0.45, 0.9), (0.6, 0.0)])
    f["jaw"] += 0.3 * env * (0.5 + 0.5 * math.sin(2.0 * math.pi * 11.0 * (t - tr.t))) - 0.15 * env
    f["jaw"] += 0.35 * BT.hold(t, out.t, out.t + out.dur, 0.25, 0.15)
    s = _squeeze(t, L, ("hee",), 0.4)
    f["eye_l"] = f.get("eye_l", 1.0) * (1.0 - s)
    f["eye_r"] = f.get("eye_r", 1.0) * (1.0 - s)
    return f


ARM_CUES = dict(crows=0.3, puff=1.16, deliver=1.78, catch=1.86, twirl=2.34, release=2.96, ready=3.3)


def face_arm(t):
    # eager as he flings his crows off (eyes wide, a grin), delighted as the scythe appears among them (puff), a
    # satisfied "heh" as he catches it, a wide grin as he twirls it, sly as it floats into place
    c = ARM_CUES
    return track([(0.0, NEUTRAL), (0.22, mix(SLY, dict(grin_l=8.0))),
                  (0.42, mix(WIDE, dict(grin_l=8.0, grin_r=6.0, eye_l=1.2, eye_r=1.2))), (1.0, mix(WIDE, dict(
                      grin_l=6.0, grin_r=5.0, eye_l=1.15, eye_r=1.15))),
                  (c["puff"] + 0.1, mix(GLEE, dict(eye_l=0.7, eye_r=0.7, jaw=0.9))),
                  (1.45, mix(GLEE, dict(eye_l=0.8, eye_r=0.8, jaw=0.4))), (c["catch"] - 0.08, mix(SLY, dict(
                      eye_l=0.9, eye_r=0.85))),
                  (c["catch"] + 0.1, mix(GRIN, dict(jaw=1.0, eye_l=0.7, eye_r=0.68))),
                  (2.1, mix(GRIN, dict(jaw=0.3))), (c["twirl"] + 0.2, mix(GRIN, dict(grin_l=19.0, grin_r=19.0,
                                                                                    jaw=0.6))),
                  (c["release"], mix(GRIN, dict(jaw=0.5))), (c["ready"], mix(SLY, dict(grin_l=7.0))),
                  (3.62, NEUTRAL)])(t)


def face_sink(t):
    # a breath in (eyes widening), then a grin as he screws himself down into the ground, eyes narrowed with glee
    return track([(0.0, NEUTRAL), (0.18, mix(WIDE, dict(eye_l=1.2, eye_r=1.2, jaw=0.5))),
                  (0.42, mix(GRIN, dict(eye_l=0.55, eye_r=0.55, jaw=0.8))), (0.9, mix(GRIN, dict(eye_l=0.5,
                                                                                               eye_r=0.5)))])(t)


def face_rise(t):
    # coming up out of the ground eyes wide, a gasp of a grin; as his head snaps up he settles into his leer
    return track([(0.0, mix(WIDE, dict(eye_l=1.35, eye_r=1.35, jaw=0.9, grin_l=8.0, grin_r=8.0))),
                  (0.4, mix(WIDE, dict(eye_l=1.42, eye_r=1.42, jaw=1.0, grin_l=8.0, grin_r=8.0))),
                  (0.64, mix(SLY, dict(eye_l=0.95, eye_r=0.9))), (0.86, NEUTRAL)])(t)


REST_T = 3.0


def face_rest(t):
    # the scarecrow's rest: a slack, blank face, the mouth just ajar, the lids heavy; the faintest drift
    w = 2.0 * math.pi * t / REST_T
    f = dict(BLANK)
    f["jaw"] = BLANK["jaw"] + 0.06 * math.sin(w + 0.7)
    return f


POP = 0.35


def face_pop(t):
    # struck: shock (eyes wide, brows up, an "O"), then it crumples, the eyes squeezing shut, the mouth twisting
    return track([(0.0, NEUTRAL), (0.07, SHOCK), (0.12, SHOCK),
                  (0.3, mix(PAIN, dict(eye_l=0.1, eye_r=0.1, jaw=1.3, jaw_tilt=-7.0, grin_l=-14.0))),
                  (POP, mix(PAIN, dict(eye_l=0.05, eye_r=0.05, jaw=1.6, jaw_tilt=-8.0, grin_l=-15.0)))])(t)


DEATH_CUES = dict(scream=0.3, scatter=0.9, thud=2.6, hat=3.4)


def face_death(t):
    # the blow (pain), the long shriek (mouth gaping, eyes wide, brows up, quivering), then sorrow as the coat sags:
    # brows up in the middle, the corners turned down, the mouth sagging open, the eyes closing as their light goes out
    c = DEATH_CUES
    f = track([(0.0, NEUTRAL), (0.1, PAIN), (0.19, mix(PAIN, dict(jaw=1.9))),
               (0.36, SCREAM), (0.86, mix(SCREAM, dict(jaw=2.45))),
               (1.25, mix(SAD, dict(jaw=1.5, eye_l=0.95, eye_r=0.92))),
               (1.9, mix(SAD, dict(jaw=1.2, eye_l=0.55, eye_r=0.5))),
               (2.45, mix(SAD, dict(jaw=1.05, eye_l=0.08, eye_r=0.06))),
               (c["thud"] + 0.04, mix(SAD, dict(jaw=1.3, eye_l=0.06, eye_r=0.05)), "hit"),
               (3.0, mix(SAD, dict(jaw=1.1, eye_l=0.05, eye_r=0.04))), (4.5, mix(SAD, dict(jaw=1.1, eye_l=0.05,
                                                                                          eye_r=0.04)))])(t)
    # the shriek's quiver, and the light dying with a last flicker
    quiver = math.sin(2.0 * math.pi * 4.5 * (t - c["scream"])) * smooth((t - c["scream"]) / 0.1) * \
        (1.0 - smooth((t - 0.75) / 0.2))
    f["jaw"] = f["jaw"] + 0.18 * quiver
    f["light"] = curve(t, [(0.0, 1.0), (c["scatter"], 1.0), (1.35, 0.72), (1.5, 0.84), (2.15, 0.25),
                           (c["thud"], 0.0)])
    return f


# ---------------------------------------------------------------- round 2's new moves


POSTED_T = 3.0


def face_posted(t):
    # hanging on the post, awake: the eyes lit and narrowed, a sly grin that spreads and fades, the raised brow arching,
    # a slow blink; it loops
    g = loop_curve(t, [(0.0, 0.0), (0.4, 0.0), (1.1, 1.0), (1.7, 0.9), (2.4, 0.15), (2.8, 0.0)], POSTED_T)
    f = lerp(SLY, mix(SLY, dict(grin_l=15.0, grin_r=12.0, brow_l=0.7, tilt_l=-6.0, eye_l=0.7, eye_r=0.62, jaw=0.25,
                                pinch=0.85)), g)
    return lids(f, blink(t % POSTED_T, 2.45, 0.42))


def lerp(a, b, w):
    """Face a eased towards face b by w (0 a, 1 b)."""
    return {k: a.get(k, FACE[k]) + (b.get(k, FACE[k]) - a.get(k, FACE[k])) * w for k in set(a) | set(b)}


def face_spring(t):
    # tearing free: a shriek (eyes blazing, the mouth torn open), then a snarl as he drops into his hover, his leer
    return track([(0.0, mix(SLY)), (0.08, mix(WIDE, dict(eye_l=1.3, eye_r=1.3))),
                  (0.22, mix(SHOUT, dict(jaw=2.6, glow=1.3)), "hit"), (0.4, mix(SNARL, dict(jaw=1.3))),
                  (0.58, mix((0.3, SNARL))), (0.7, NEUTRAL)])(t)


def face_throw_scythe(t):
    # a sly glance as he snatches it (snatch 0.16), the eyes narrowing and the lips drawn back as he winds it back over
    # his shoulder, a shout as he flings it (throw 0.62), then a wide, gleeful grin watching it go, his leer again
    return track([(0.0, NEUTRAL), (0.16, mix(SLY, dict(grin_l=9.0, grin_r=6.0))),
                  (0.42, mix(MAD, dict(eye_l=0.55, eye_r=0.5, grin_l=-6.0, grin_r=-7.0, jaw=0.3))),
                  (0.56, mix(MAD, dict(eye_l=0.5, eye_r=0.45, grin_l=-8.0, grin_r=-8.0, jaw=0.5))),
                  (0.66, mix(SHOUT, dict(jaw=2.4)), "hit"), (0.8, mix(GRIN, dict(jaw=1.0, eye_l=1.15, eye_r=1.12))),
                  (0.96, mix(GRIN, dict(jaw=0.4))), (1.1, NEUTRAL)])(t)


def face_catch_scythe(t):
    # eyes on it as it comes whirling in, a grin spreading (the brows up); the catch (0.3) a snap of the jaw, then a
    # gleeful grin as he twirls it, his leer as he lets it float
    return track([(0.0, NEUTRAL), (0.2, mix(SLY, dict(eye_l=1.12, eye_r=1.1, brow_l=0.5, brow_r=0.4, grin_l=10.0,
                                                    grin_r=9.0))),
                  (0.33, mix(GRIN, dict(jaw=1.1, eye_l=0.8, eye_r=0.78)), "hit"),
                  (0.52, mix(GRIN, dict(grin_l=18.0, grin_r=17.0, jaw=0.5))), (0.7, mix(SLY, dict(grin_l=8.0))),
                  (0.9, NEUTRAL)])(t)


def face_lob3(t):
    # a greedy grin as he reaches for the vine (reach 0.35), glee as he plucks three (gourds 0.9), eyes narrowing in the
    # wind-up, a cackle as he flings them (release 1.45), a wink after them, his leer
    f = track([(0.0, NEUTRAL), (0.35, mix(SLY, dict(grin_l=11.0, grin_r=9.0, brow_l=0.6))),
               (0.7, mix(GRIN, dict(jaw=0.5, eye_l=0.82, eye_r=0.8))),
               (0.95, mix(GRIN, dict(jaw=0.8, grin_l=18.0, grin_r=17.0, eye_l=0.7, eye_r=0.66))),
               (1.3, mix(MAD, dict(eye_l=0.55, eye_r=0.5, grin_l=6.0, grin_r=5.0, jaw=0.4))),
               (1.5, mix(GLEE, dict(jaw=2.2)), "hit"), (1.66, mix(GLEE, dict(jaw=1.4))), (1.78, WINK),
               (2.0, NEUTRAL)])(t)
    # (a short cackle: the jaw chattering after the release)
    k = smooth((t - 1.5) / 0.05) * (1.0 - smooth((t - 1.7) / 0.08))
    f["jaw"] = f["jaw"] + 0.35 * k * math.sin(2.0 * math.pi * 11.0 * (t - 1.5))
    return f


def face_lob2(t):
    # lob3's, quicker (stage 2's pair): a greedy grin as he reaches (reach 0.35), glee with the pair in his fist (gourds
    # 0.66), eyes narrowing in the wind-up, a cackle as he flings them (release 1.3), a wink after them, his leer
    f = track([(0.0, NEUTRAL), (0.35, mix(SLY, dict(grin_l=11.0, grin_r=9.0, brow_l=0.6))),
               (0.55, mix(GRIN, dict(jaw=0.5, eye_l=0.82, eye_r=0.8))),
               (0.72, mix(GRIN, dict(jaw=0.8, grin_l=18.0, grin_r=17.0, eye_l=0.7, eye_r=0.66))),
               (1.15, mix(MAD, dict(eye_l=0.55, eye_r=0.5, grin_l=6.0, grin_r=5.0, jaw=0.4))),
               (1.35, mix(GLEE, dict(jaw=2.2)), "hit"), (1.51, mix(GLEE, dict(jaw=1.4))), (1.63, WINK),
               (1.9, NEUTRAL)])(t)
    k = smooth((t - 1.35) / 0.05) * (1.0 - smooth((t - 1.55) / 0.08))
    f["jaw"] = f["jaw"] + 0.35 * k * math.sin(2.0 * math.pi * 11.0 * (t - 1.35))
    return f


def face_raise_corn(t):
    # intent as he bows over the ground (eyes narrowed, lips pressed, a knowing smile creeping in), then a wide cackling
    # grin as he sweeps it up and the corn bursts (corn 0.95), his leer again
    f = track([(0.0, NEUTRAL), (0.2, mix(SLY, dict(eye_l=0.8, eye_r=0.75))),
               (0.55, mix(MAD, dict(eye_l=0.5, eye_r=0.46, grin_l=6.0, grin_r=4.0, jaw=0.1))),
               (0.98, mix(GLEE, dict(jaw=2.3, eye_l=1.05, eye_r=1.05, glow=1.25)), "hit"),
               (1.2, mix(GRIN, dict(jaw=1.2))), (1.42, mix(SLY, dict(grin_l=9.0, grin_r=7.0))),
               (1.6, NEUTRAL)])(t)
    k = smooth((t - 0.98) / 0.05) * (1.0 - smooth((t - 1.2) / 0.1))
    f["jaw"] = f["jaw"] + 0.32 * k * math.sin(2.0 * math.pi * 10.0 * (t - 0.98))
    return f


STALK_T = 1.2


def face_stalk(t):
    # under the corn: eyes narrowed, a hungry grin (nobody sees it; it's his face as he bursts out of it)
    g = loop_curve(t, [(0.0, 0.0), (0.6, 1.0)], STALK_T)
    return lerp(mix(SLY, dict(eye_l=0.6, eye_r=0.55, grin_l=12.0, grin_r=10.0)),
                mix(SLY, dict(eye_l=0.55, eye_r=0.5, grin_l=14.0, grin_r=12.0, jaw=0.2)), g)


def face_stalk_out(t):
    # the stalk's hungry grin torn open into a snarl as he bursts out (out 0.16), mad as he drops into his hover, his
    # leer for the swipe's start
    return track([(0.0, mix(SLY, dict(eye_l=0.6, eye_r=0.55, grin_l=12.0, grin_r=10.0))),
                  (0.18, mix(SNARL, dict(jaw=2.2, eye_l=1.2, eye_r=1.2)), "hit"), (0.32, mix(MAD, dict(jaw=0.8))),
                  (0.5, NEUTRAL)])(t)


def face_burst_out(t):
    # a roar as he bursts out of the ground (out 0.16), a snarl as he lands, his leer for the swipe's start
    return track([(0.0, mix(SNARL, dict(jaw=0.6))), (0.18, mix(ROAR, dict(jaw=2.5)), "hit"),
                  (0.36, mix(SNARL, dict(jaw=1.0))), (0.6, NEUTRAL)])(t)


def face_torrent(t):
    # a wide, gleeful grin as he rears back and grips his coat, a roar as he rips it open (open 0.6), screaming
    # with his mouth torn wide, eyes blazing, as the crows pour out of him (pour 0.9 to stop 2.0), the jaw shaking
    # with it; a satisfied grin as he hauls the coat shut, his leer
    f = track([(0.0, NEUTRAL), (0.3, mix(GRIN, dict(eye_l=1.1, eye_r=1.08, jaw=0.4))),
               (0.48, mix(GRIN, dict(eye_l=1.2, eye_r=1.18, jaw=0.6, grin_l=19.0, grin_r=18.0))),
               (0.63, mix(ROAR, dict(jaw=2.4)), "hit"), (0.84, mix(SCREAM, dict(jaw=2.5, glow=1.35))),
               (1.95, mix(SCREAM, dict(jaw=2.45, glow=1.35))), (2.2, mix(GRIN, dict(jaw=0.8))),
               (2.42, mix(SLY, dict(grin_l=9.0, grin_r=7.0))), (2.6, NEUTRAL)])(t)
    s = smooth((t - 0.8) / 0.2) * (1.0 - smooth((t - 1.96) / 0.16))
    f["jaw"] = f["jaw"] + 0.16 * s * math.sin(2.0 * math.pi * 9.0 * t)
    return f


def face_crow_line(t):
    # eyes narrowed on his prey, the lips drawn back, as he draws his sleeve back across his chest; a shout as he
    # flings it out to point (the command: launch 0.56), then a fierce grin, eyes blazing, the jaw working, while the
    # line pours out of his cuff (to stop 0.96); a sly grin as he lowers it, his leer
    f = track([(0.0, NEUTRAL), (0.28, mix(MAD, dict(eye_l=0.6, eye_r=0.56, grin_l=-6.0, grin_r=-7.0))),
               (0.42, mix(MAD, dict(eye_l=0.5, eye_r=0.46, grin_l=-8.0, grin_r=-8.0, jaw=0.25))),
               (0.55, mix(SHOUT, dict(jaw=2.45)), "hit"), (0.68, mix(GRIN, dict(jaw=1.3, eye_l=1.2, eye_r=1.18,
                                                                                   glow=1.25))),
               (0.94, mix(GRIN, dict(jaw=1.2, eye_l=1.16, eye_r=1.14, glow=1.25))),
               (1.12, mix(SLY, dict(grin_l=10.0, grin_r=8.0, jaw=0.3))), (1.32, mix((0.4, SLY))), (1.5, NEUTRAL)])(t)
    # (a growl through the grin while the crows pour out)
    s = smooth((t - 0.64) / 0.08) * (1.0 - smooth((t - 0.9) / 0.1))
    f["jaw"] = f["jaw"] + 0.22 * s * math.sin(2.0 * math.pi * 6.0 * (t - 0.64))
    return f


FACES = dict(dormant=face_dormant, idle=face_idle, glide=face_glide, dash=face_dash, wake=face_wake,
             hurt=face_hurt, swipe=face_swipe, swipe3=face_swipe3, send_crows=face_send_crows, lob=face_lob,
             laugh_whisper=face_laugh_whisper, laugh_rising=face_laugh_rising, laugh_manic=face_laugh_manic,
             arm=face_arm, sink=face_sink, rise=face_rise, rest=face_rest, pop=face_pop,
             death=face_death, posted=face_posted, spring=face_spring, throw_scythe=face_throw_scythe,
             catch_scythe=face_catch_scythe, lob3=face_lob3, lob2=face_lob2,
             raise_corn=face_raise_corn, stalk=face_stalk, stalk_out=face_stalk_out, burst_out=face_burst_out,
             torrent=face_torrent, crow_line=face_crow_line)


def for_anim(name):
    """The face function of an animation (None: the face as designed)."""
    return FACES.get(name)
