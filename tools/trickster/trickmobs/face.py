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


LAUGH = 0.2


def face_laugh(t):
    # a snicker (eyes narrowing, the leer spreading, lips pressed), then the laugh bursts out (laugh 0.2): eyes squeezed
    # with glee, brows up, the jaw flapping open and shut with each cackle (the shaking's 4.6 a second, in bursts as
    # a_cast.laugh's), dying away; back to his leer
    f = track([(0.0, NEUTRAL), (0.16, mix(SLY, dict(grin_l=11.0, grin_r=9.0, eye_l=0.6, eye_r=0.55))),
               (0.34, mix(GLEE, dict(eye_l=0.38, eye_r=0.38, brow_l=0.9, brow_r=1.0, jaw=0.55))),
               (1.2, mix(GLEE, dict(eye_l=0.42, eye_r=0.4, brow_l=0.85, brow_r=0.95, jaw=0.45))),
               (1.6, mix(GLEE, dict(jaw=0.15))), (1.82, mix((0.25, SLY))), (2.0, NEUTRAL)])(t)
    burst = 0.6 + 0.4 * math.cos(2.0 * math.pi * (t - LAUGH) / 0.66) ** 2
    f["jaw"] = f.get("jaw", 0.0) + 1.85 * burst * beats(t, LAUGH, 1.6, 4.6, rise=0.08, fall=0.5, phase=-0.5)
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


FACES = dict(dormant=face_dormant, idle=face_idle, glide=face_glide, dash=face_dash, wake=face_wake,
             hurt=face_hurt, swipe=face_swipe, swipe3=face_swipe3, send_crows=face_send_crows, lob=face_lob,
             laugh=face_laugh, arm=face_arm, sink=face_sink, rise=face_rise, rest=face_rest, pop=face_pop,
             death=face_death)


def for_anim(name):
    """The face function of an animation (None: the face as designed)."""
    return FACES.get(name)
