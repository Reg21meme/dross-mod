"""
Makes the sounds of the Blightwood trickster boss, the Lord of the Flock (code id `trickster`), and his Plague Crows
(tools/trickster/BOSS_PLAN.md, "Sound events"; CLAUDE.md step 20). Every one is synthesized from scratch with the Rat
King's synthesizer (tools/ratking/ratkit/synth.py) and the Huntsman's voice synthesizer (tools/huntsman/voicekit.py):
nothing is recorded and nothing comes from Minecraft or anywhere else.

His voice is a scarecrow's: dry and raspy (pressed vocal folds, heavy jitter, shimmer and period doubling), thin (no
chest: the coat is empty), rung hollow (a tube's resonance, the empty coat), with dry straw crackling inside it as he
speaks, and thrown back off a dark field at night (a far treeline's echoes and a long dark tail: `field`). His laugh is
the signature sound, in 4 clearly different versions for the user to pick from:
  1 the rising cackle    giggles building faster and higher into a shrieking, trilling cackle, dying off in wheezes
  2 the mocking heh      slow, deep, hollow "heh... heh... heh...", a long drawn-out "hehhhh" sinking into a creak
  3 the manic stutter    rapid-fire bursts that catch and stutter, pitch jumping, running away into a shaking "eeee"
  4 the whisper-scream   a breathy whispered giggle, a sharp breath in, then it snaps into a harsh scream
His other sounds are the same creature: breaths and giggles, straw rustling, his coat's cloth, the earth he sinks into,
the rotten gourds he pulls out of his coat, and the crows that live on him.

The Plague Crow's voice is a crow's harsh nasal "kaaw" (a small, very pressed and chaotic syrinx: period doubling and
shimmer, its fundamental weak, its energy at 1-3 kHz), with its wings, dive, peck and a sick, wet edge when it dies.

Each event is made in 1-4 versions; the game plays all of an event's versions at random until the user picks
(`picks`), and every version is its own event too (`<event>.v<n>`), so `/dross showcase boss_sounds trickster` and the
page can play each one alone. Some sounds are timed to an animation's moments (the death's thud, the wake's crows):
`moment` reads them from the generated boss/trickster/TricksterAnims.java if it exists, else BOSS_PLAN.md's numbers.

Run from the project folder:

    python tools/trickster/sounds.py              everything
    python tools/trickster/sounds.py laugh,caw    only the events whose name holds one of these (the rest are read back)

It writes:
  src/main/resources/assets/dross/sounds/trickster/*.ogg, plague_crow/*.ogg     the sounds (mono Ogg Vorbis)
  src/main/resources/assets/dross/sounds.json      adds (or replaces) its own events (entity.trickster.*,
                                                   entity.plague_crow.*); every other entry stays exactly as it was; a
                                                   key twice is refused (Minecraft drops a sounds.json with one, and
                                                   every Dross sound goes silent)
  src/main/resources/assets/dross/lang/en_us.json  adds its subtitles (subtitles.dross.trickster.*, .plague_crow.*),
                                                   re-read just before it's written, keeping the file's own line
                                                   endings; every other key stays exactly as it was
  src/main/java/com/reg21meme/dross/boss/trickster/TricksterSounds.java   every event (generated: don't edit by hand)
  boss-previews/blightwood/trickster/sounds/index.html   a page that plays every version, with its measures
  tools/trickster/sound_hashes.json                each sound's fingerprint: an unchanged sound isn't written again
                                                   (the Ogg encoder makes different bytes every run)

It also prints its listen-proxy checks: each sound's length, peak, loudness, crest and clipped samples, and for the
laughs their syllable rhythm and pitch over time. Needs numpy, scipy and soundfile (`pip install soundfile`).
"""
import hashlib
import json
import math
import os
import re
import sys
import zlib

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "ratking"))
sys.path.insert(0, os.path.join(ROOT, "tools", "huntsman"))
sys.path.insert(0, os.path.join(ROOT, "tools", "knights"))

import numpy as np  # noqa: E402
import soundfile  # noqa: E402
from scipy import signal  # noqa: E402
from scipy.ndimage import maximum_filter1d, minimum_filter1d  # noqa: E402

from ratkit import synth as S  # noqa: E402
import voicekit as V  # noqa: E402  (tools/huntsman/voicekit.py: a living voice)
import voicecheck as VC  # noqa: E402  (tools/knights/voicecheck.py: how voice-like a sound is)

ASSETS = os.path.join(ROOT, "src", "main", "resources", "assets", "dross")
SOUND_DIR = os.path.join(ASSETS, "sounds")
SOUNDS_JSON = os.path.join(ASSETS, "sounds.json")
LANG = os.path.join(ASSETS, "lang", "en_us.json")
JAVA = os.path.join(ROOT, "src", "main", "java", "com", "reg21meme", "dross", "boss", "trickster",
                    "TricksterSounds.java")
ANIMS_JAVA = os.path.join(ROOT, "src", "main", "java", "com", "reg21meme", "dross", "boss", "trickster",
                          "TricksterAnims.java")
PREVIEWS = os.path.join(ROOT, "boss-previews", "blightwood", "trickster", "sounds")
HASHES = os.path.join(HERE, "sound_hashes.json")

SR = S.SR
BOSS, CROW = "trickster", "plague_crow"


# ---------------------------------------------------------------- the animations' moments

# BOSS_PLAN.md's moments (seconds from the start), used until the generated TricksterAnims.java has its own.
PLAN_MOMENTS = {
    "wake": {"eyes": 0.5, "crows": 0.8, "free": 1.9},
    "death": {"scream": 0.3, "scatter": 0.9, "thud": 2.6, "hat": 3.4},
    "lob": {"reach": 0.35, "gourd": 0.7, "release": 1.25},
    "sink": {"gone": 0.85},
    "send_crows": {"crows": 0.6},
}


def _anim_moments():
    """Every animation's moments from TricksterAnims.java, by its field (`DEATH = new Anim("death", 4.5F, ...,
    Map.of("scream", 0.3F, ...))`, or `Map.ofEntries(Map.entry("crow_0", 0.6F), ...)`; the crow's are `CROW_...`), or
    nothing if it isn't there or reads differently."""
    try:
        with open(ANIMS_JAVA, encoding="utf-8") as f:
            text = f.read()
    except OSError:
        return {}
    out = {}
    for m in re.finditer(r'(\w+)\s*=\s*new\s+Anim\([^;]*;', text, re.S):
        stmt = m.group(0)
        i = stmt.find("Map.")
        pairs = re.findall(r'"(\w+)"\s*,\s*([-\d.]+)F?', stmt[i:]) if i >= 0 else []
        if pairs:
            out[m.group(1)] = {k: float(v) for k, v in pairs}
    return out


_MOMENTS = _anim_moments()


def moment(anim, name):
    """A named moment of one of the boss's animations (seconds from its start)."""
    got = _MOMENTS.get(anim.upper(), {}).get(name)
    return got if got is not None else PLAN_MOMENTS[anim][name]


# ---------------------------------------------------------------- pieces


def env(points, dur):
    return S.smooth_env(points, S.n_of(dur))


def norm(x):
    """Scaled to an RMS of 1 (so layers mix by their weights, whatever made them)."""
    return x / (np.sqrt(np.mean(x ** 2)) + 1e-12)


def pk(x):
    """Scaled so its loudest point is 1."""
    return x / (np.max(np.abs(x)) + 1e-12)


def fit(x, dur):
    """`x` cut or padded to `dur` seconds."""
    n = S.n_of(dur)
    if len(x) >= n:
        return x[:n]
    return np.concatenate([x, np.zeros(n - len(x))])


def fade_end(x, seconds=0.06):
    k = min(len(x), S.n_of(seconds))
    x = x.copy()
    x[-k:] *= np.linspace(1.0, 0.0, k)
    return x


def limit(x, ceiling=0.5, release=0.06):
    """A limiter: the loudest instants turned down to `ceiling` of the peak (easing back over `release` s), so a click
    or a thud's first moment doesn't decide how loud the whole sound comes out. It never clips."""
    a = np.abs(x) / (np.max(np.abs(x)) + 1e-12)
    r = S.n_of(release)
    g = np.minimum(1.0, ceiling / (maximum_filter1d(a, size=S.n_of(0.004) * 2 + 1) + 1e-12))
    g = minimum_filter1d(g, size=2 * r + 1)
    g = np.convolve(g, np.ones(r) / r, mode="same")
    return x * g


def drive(x, amount=2.0):
    """A soft overdrive (a throat pushed past its limit): rounds the peaks, adds grit."""
    p = np.max(np.abs(x)) + 1e-12
    return np.tanh(amount * x / p) / math.tanh(amount) * p


def hollow(x, f=230.0, feedback=0.4):
    """Rung through something hollow (the empty coat): a tube's resonance (a comb filter) at `f` and its overtones."""
    d = max(2, int(round(SR / f)))
    a = np.zeros(d + 1)
    a[0], a[d] = 1.0, -feedback
    return signal.lfilter([1.0], a, x)


def field(x, rng, mix=0.3, rt60=2.2, predelay=0.07, echoes=((0.31, 0.22), (0.67, 0.11), (1.08, 0.05)), damp=2600.0):
    """
    Out in a dead field at night: no walls near, so no room; a few soft echoes off a far treeline (each later one
    quieter and duller), then, after a gap, a long dark tail (`rt60` s) whose highs die first.
    """
    parts = [(0.0, x)]
    for k, (delay, gain) in enumerate(echoes):
        parts.append((delay, S.lowpass(x, damp / (1 + k) ** 0.7) * gain))
    dry = S.place(len(x) / SR, *parts)
    length = S.n_of(rt60 * 1.15)
    tt = np.arange(length) / SR
    ir = np.zeros(length)
    for lo, hi, k in ((40.0, 300.0, 1.0), (300.0, 1200.0, 0.8), (1200.0, 3500.0, 0.5), (3500.0, 10000.0, 0.25)):
        ir += S.bandpass(rng.standard_normal(length), lo, hi) * np.exp(-6.91 * tt / (rt60 * k))
    ir *= np.clip(tt / 0.08, 0.0, 1.0) ** 2
    ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
    wet = signal.fftconvolve(dry, ir)
    wet *= mix * np.sqrt(np.sum(dry ** 2) / (np.sum(wet ** 2) + 1e-12))
    pre = S.n_of(predelay)
    out = np.zeros(max(len(dry), pre + len(wet)))
    out[:len(dry)] += dry
    out[pre:pre + len(wet)] += wet
    return out


def near(x, rng, mix=0.12):
    """A touch of the field round a small, close sound (a peck, a flap): mostly dry."""
    return field(x, rng, mix=mix, rt60=0.9, predelay=0.03, echoes=((0.29, 0.06),))


# ---- straw, cloth, wood, earth


def straw(rng, dur, rate=260.0, level=1.0, lo=1800.0, hi=9000.0, pts=None):
    """Dry straw crackling and rustling: lots of tiny bright grains, a few crunchier ones under them."""
    fine = S.grains(rng, dur, rate, grain=(0.0008, 0.004), lo=lo, hi=hi, level=1.0, jitter=1.6)
    crunch = S.grains(rng, dur, rate * 0.12, grain=(0.004, 0.012), lo=600.0, hi=2400.0, level=1.0, jitter=1.2)
    x = pk(fine) + 0.5 * pk(crunch)     # (by its peak: a sparse crackle scaled by its loudness was all spikes)
    if pts is not None:
        x = x * env(pts, dur)
    return x * level


def straw_burst(rng, dur=0.7, level=1.0):
    """A handful of straw bursting out and pattering down: a dense crackle at once, thinning out."""
    return straw(rng, dur, 900.0, level, pts=[(0.0, 0.0), (0.008, 1.0), (dur * 0.25, 0.55), (dur, 0.0)])


def cloth(rng, dur, rate=10.0, level=1.0, lo=180.0, hi=2600.0, pts=None, snap=0.0):
    """A coat's cloth fluttering in the air: noise in the cloth's band beating in and out at about `rate` Hz (each
    flap a little different), its edge snapping now and then (`snap`)."""
    n = S.n_of(dur)
    base = S.bandpass(S.noise(n, rng, "pink"), lo, hi)
    m, at = np.zeros(n), 0.0
    while at < n:
        length = int(SR / rate * rng.uniform(0.7, 1.35))
        seg = np.hanning(max(8, length)) ** 1.5 * rng.uniform(0.45, 1.0)
        i = int(at)
        m[i:i + len(seg)] += seg[:max(0, min(len(seg), n - i))]
        at += length * rng.uniform(0.55, 0.85)
    x = norm(base * (0.25 + m))
    if snap > 0:
        count = max(1, int(dur * rate * 0.25))
        for _ in range(count):
            i = int(rng.uniform(0, max(1, n - S.n_of(0.03))))
            s = S.highpass(S.burst(0.03, rng, 0.003), 900.0)
            x[i:i + len(s)] += norm(s) * snap * rng.uniform(0.5, 1.0)
    if pts is not None:
        x = x * env(pts, dur)
    return x * level


def flump(rng, dur=0.5, f=95.0, level=1.0):
    """A heavy cloth landing or folding: a soft low thump with no click, and the cloth's breath of air."""
    n = S.n_of(dur)
    t = np.arange(n) / SR
    body = S.tone(f * (0.7 + 0.3 * np.exp(-t / 0.04)), ((1, 1.0), (2, 0.2))) * np.exp(-t / (dur * 0.22))
    air = S.lowpass(S.noise(n, rng, "pink"), 900.0) * np.exp(-t / (dur * 0.18))
    return (norm(body) * 0.8 + norm(air) * 0.7) * np.clip(t / 0.006, 0, 1) * level


def wood_creak(rng, dur, rate=((0.0, 9.0), (1.0, 22.0)), freqs=((210, 9, 1.0), (520, 12, 0.6), (1150, 16, 0.3)),
               level=1.0, pts=None):
    """A wooden pole creaking under a weight: stick-slip clicks (speeding up or slowing, `rate` (share of dur, Hz)
    points), rung through the wood's resonances."""
    n = S.n_of(dur)
    r = V.track([(t * dur, v) for t, v in rate], n)
    imp, at = np.zeros(n), 0.0
    while at < n:
        imp[int(at)] = rng.uniform(0.5, 1.0)
        at += SR / max(1.0, r[int(at)]) * rng.uniform(0.85, 1.2)
    out = sum(S.resonator(imp, f, q) * g for f, q, g in freqs)
    # (scaled by its peak: its clicks are sharp, so scaled by its loudness they stood far out over everything else)
    out = pk(out) * env(pts or [(0.0, 0.0), (0.08, 1.0), (dur * 0.8, 1.0), (dur, 0.0)], dur)
    return out * level


def soil(rng, dur, level=1.0, pts=None):
    """Earth crumbling and parting: gritty grains and a low rumble under them."""
    grit = S.grains(rng, dur, 420.0, grain=(0.002, 0.01), lo=250.0, hi=2200.0, level=1.0)
    rumble = S.lowpass(S.noise(S.n_of(dur), rng, "brown"), 160.0)
    x = norm(grit) + 0.7 * norm(rumble)
    return x * env(pts or [(0.0, 0.0), (0.05, 1.0), (dur * 0.7, 0.8), (dur, 0.0)], dur) * level


def thump(rng, f0=80.0, f1=48.0, dur=0.35, level=1.0, click=0.05):
    """Something soft and heavy landing (the synth's thud with hardly any click)."""
    return fade_end(S.thud(rng, f0, f1, dur, click), dur * 0.3) * level


# ---- wet and rotten


def squelch(rng, dur, f_pts, level=1.0):
    """A wet squelch: noise through a band sliding along `f_pts` ((s, Hz)), with a few bubbles."""
    n = S.n_of(dur)
    c = V.track(f_pts, n, log=True)
    x = norm(S.sweep_filter(S.noise(n, rng, "pink"), c, 0.35))
    b = S.bubbles(rng, dur, 40.0, 150.0, 650.0)
    x = x + 0.5 * norm(b)
    return x * env([(0.0, 0.0), (0.01, 1.0), (dur * 0.6, 0.7), (dur, 0.0)], dur) * level


def suck_pop(rng, f0=420.0, f1=170.0, dur=0.09, level=1.0):
    """Something sticky coming free: a falling hollow pop."""
    n = S.n_of(dur)
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t / (dur * 0.25))
    pop = S.tone(f, ((1, 1.0), (2, 0.35))) * np.exp(-t / (dur * 0.3))
    return (norm(pop) + 0.4 * norm(S.highpass(S.burst(dur, rng, 0.004), 800.0))) * np.clip(t / 0.002, 0, 1) * level


def drips(rng, dur, count, level=1.0):
    """Thick drops dripping off: little rising blips at random times."""
    parts = []
    for _ in range(count):
        d = rng.uniform(0.03, 0.06)
        n = S.n_of(d)
        t = np.arange(n) / SR
        f = rng.uniform(380.0, 900.0) * (1.0 + 1.4 * t / d)
        blip = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t / (d * 0.35))
        parts.append((rng.uniform(0.0, max(0.01, dur - d)), blip * rng.uniform(0.4, 1.0)))
    return S.place(dur, *parts) * level


def hiss(rng, dur, lo=2200.0, hi=9500.0, pts=None, level=1.0, rattle=0.0):
    """A hiss (gas escaping, breath through teeth)."""
    n = S.n_of(dur)
    x = norm(S.bandpass(S.noise(n, rng), lo, hi))
    if rattle > 0:
        t = np.arange(n) / SR
        x = x * (1.0 + 0.4 * np.sin(2 * math.pi * rattle * t))
    return x * env(pts or [(0.0, 0.0), (dur * 0.15, 1.0), (dur * 0.7, 0.7), (dur, 0.0)], dur) * level


# ---- wings and the flock


def wingbeat(rng, size=1.0, level=1.0, dur=None):
    """One beat of a crow's wing: a feathery whup of air, a soft low push, the feathers crinkling."""
    d = dur or 0.13 * size ** 0.5
    n = S.n_of(d)
    t = np.arange(n) / SR
    air = S.bandpass(S.noise(n, rng, "pink"), 220.0 / size ** 0.5, 3200.0 / size ** 0.3)
    shape = (np.clip(t / (d * 0.28), 0, 1) ** 1.5) * np.exp(-np.clip(t - d * 0.28, 0, None) / (d * 0.25))
    push = S.resonator(S.burst(d, rng, 0.012 * size), 130.0 / size ** 0.5, 2.0)
    feathers = S.grains(rng, d, 500.0, grain=(0.0008, 0.003), lo=2000.0, hi=7500.0, level=1.0)
    x = norm(air) * shape + 0.45 * norm(push) * shape + 0.25 * norm(feathers) * shape
    return x * level


def flaps(rng, dur, rate=7.0, size=1.0, level=1.0, pts=None, jitter=0.12):
    """A bird's wings beating at about `rate` beats a second for `dur` seconds."""
    parts, at = [], 0.0
    while at < dur:
        parts.append((at, wingbeat(rng, size, rng.uniform(0.7, 1.0))))
        at += (1.0 / rate) * rng.uniform(1.0 - jitter, 1.0 + jitter)
    x = S.place(dur + 0.2, *parts)
    if pts is not None:
        x = x * fit(env(pts, dur), len(x) / SR)
    return x * level


# ---------------------------------------------------------------- his voice: a scarecrow's

# His mouth: a man's, a little bigger (voicekit's formants this much lower than an average man's).
SCALE = 0.97


def scare(rng, dur, f0, vowels, amp, oq=0.42, rasp=0.35, jitter=0.03, shimmer=0.16, breath=0.18, puff=0.55,
          vib=(0.0, 0.0), scale=SCALE, ring=230.0, ring_mix=0.35, straw_mix=0.12, thin=220.0, drift=0.02, hum=False):
    """
    The scarecrow's voice: voicekit's folds, pressed and rough (`oq` low, `rasp` every other puff weaker, heavy
    `jitter` and `shimmer`), breathy in every puff (`puff`), through a man's mouth; thin (everything under `thin` Hz cut:
    no chest, the coat is empty), rung hollow (`ring` Hz, `ring_mix` of it), and dry straw crackling inside him as he
    speaks (`straw_mix`, following his loudness). `amp` is the loudness over time ((s, level) points).
    """
    v = V.voice(dur, f0, vowels, rng, amp=None, oq=oq, rise=0.75, jitter=jitter, shimmer=shimmer, rasp=rasp,
                breath=breath, puff_breath=puff, drift=drift, vib=vib, scale=scale, wobble=0.05, hum=hum,
                hum_open=0.3)
    v = norm(S.highpass(v, thin))
    if ring_mix > 0:
        v = norm((1.0 - ring_mix) * v + ring_mix * norm(hollow(v, ring, 0.45)))
    e = V.envelope(amp, len(v))
    out = v * e
    if straw_mix > 0:
        out = out + straw_mix * 3.0 * straw(rng, dur, 340.0)[:len(out)] * e
    return out


def ha(rng, dur, f0a, f0b, vowel="ah", vowel2=None, h=0.035, hlevel=0.35, attack=0.008, cut=0.012, **kw):
    """One syllable of a laugh: an "h" breathed through the coming vowel, the voice (its pitch bowing up a little, then
    falling), stopped dead by the glottis (a sharp end: what makes a laugh's "ha" a "ha")."""
    amp = [(0.0, 0.0), (attack, 1.0), (dur * 0.45, 0.85), (max(attack, dur - cut), 0.55), (dur, 0.0)]
    v = scare(rng, dur, [(0.0, f0a), (dur * 0.35, (f0a + f0b) / 2.0 * 1.03), (dur, f0b)],
              [(0.0, vowel), (dur, vowel2 or vowel)], amp, **kw)
    out = np.zeros(S.n_of(h + dur + 0.035))
    if h > 0:
        # (the breath runs a little way into the vowel, and fades right out: cut off it clicked)
        a = pk(V.aspirate(h + 0.03, vowel, rng, amp=[(0.0, 0.0), (h * 0.7, 1.0), (h + 0.01, 0.45), (h + 0.03, 0.0)]))
        out[:len(a)] += a * hlevel * np.max(np.abs(v))
    i = S.n_of(h) if h > 0 else 0
    out[i:i + len(v)] += v
    return out


def wheeze(rng, dur, level=1.0, whistle=1500.0, squeak=0.16):
    """A wheezing breath in, as a laugh runs out of air: breath dragged in through a tight throat (rising), a thin whistle
    in it that wavers, and the throat catching shut at its end."""
    n = S.n_of(dur)
    t = np.arange(n) / SR
    air = pk(V.gasp(dur, rng, 1.0, "ih"))
    shape = env([(0.0, 0.0), (dur * 0.75, 1.0), (dur * 0.92, 0.6), (dur, 0.0)], dur)
    f = whistle * (1.0 + 0.12 * t / dur) * (1.0 + 0.012 * np.sin(2 * math.pi * 7.0 * t))
    flutter = S.lowpass(rng.standard_normal(n), 25.0)
    wh = S.tone(f, ((1, 1.0), (2, 0.12))) * (0.6 + 0.4 * flutter / (np.max(np.abs(flutter)) + 1e-9)) * shape
    catch = np.zeros(n)
    k = pk(S.highpass(S.burst(0.012, rng, 0.0012), 1200.0))
    j = max(0, n - len(k) - S.n_of(0.004))
    catch[j:j + len(k)] += k[:n - j] * 0.35
    return (air + squeak * pk(wh) + catch) * level


def whisper(rng, dur, vowels, amp, lo=700.0):
    """Breath only, shaped by his mouth (a whisper)."""
    n = S.n_of(dur)
    x = V.mouth(V.breath_noise(n, rng, lo), vowels, SCALE * 1.05)
    return pk(x) * V.envelope(amp, n, ms=4.0)


def half(f0):
    """A pitch (or (s, Hz) points) an octave down."""
    if isinstance(f0, (list, tuple)):
        return [(t, f / 2.0) for t, f in f0]
    return f0 / 2.0


def scream(rng, dur, f0, vowels, amp, grit=2.2, growl=0.35, rasp=0.5, vib=(6.5, 0.03)):
    """A scream torn out of him: the voice pressed hard (folds hardly open) and pushed past its limit (overdriven),
    with a second voice under it an octave down, rougher, rung hollower: something else in the empty coat."""
    flat = [(0.0, 1.0), (dur, 1.0)]
    v = scare(rng, dur, f0, vowels, flat, oq=0.3, rasp=rasp, jitter=0.03, shimmer=0.2, breath=0.12, puff=0.4, vib=vib,
              ring_mix=0.25, straw_mix=0.06, thin=300.0)
    lo = scare(rng, dur, half(f0), vowels, flat, oq=0.32, rasp=0.6, jitter=0.05, shimmer=0.25, vib=vib, ring=150.0,
               ring_mix=0.45, straw_mix=0.0, thin=110.0)
    x = drive(norm(v) + growl * norm(lo[:len(v)]), grit)
    return norm(x) * V.envelope(amp, len(x))


def trill(rng, dur, f0, vowels, amp, rate=8.5, depth=0.035, am=0.8, grit=1.6, **kw):
    """A cackle so fast it runs into one sound: the voice pulsing `rate` times a second in loudness and pitch together
    ("AHAHAHAHA"; voicekit's vibrato starts at phase 0, so the pulses ride its peaks)."""
    opts = dict(oq=0.34, rasp=0.45, jitter=0.03, shimmer=0.18, ring_mix=0.25, thin=260.0)
    opts.update(kw)
    v = scare(rng, dur, f0, vowels, [(0.0, 1.0), (dur, 1.0)], vib=(rate, depth), **opts)
    t = np.arange(len(v)) / SR
    pulse = 1.0 - am + am * (0.5 + 0.5 * np.sin(2 * math.pi * rate * t)) ** 1.4
    x = drive(norm(v) * pulse, grit)
    return norm(x) * V.envelope(amp, len(x))


# ---------------------------------------------------------------- the crow's voice


CROW_SCALE = 1.75


def caw(rng, dur, f0, vowels=None, harsh=0.5, level=1.0, scale=CROW_SCALE, wet=0.0):
    """
    A crow's harsh nasal caw, "kaaw": a small syrinx very pressed and chaotic (folds hardly open, every other puff much
    weaker: a rough subharmonic; heavy shimmer; a fast random roughness), its fundamental weak (cut under 480 Hz), its
    energy honking at 1.5 and 2.6 kHz, a "k" click at its start. `wet`: a sick bird's gurgle in it.
    """
    vowels = vowels or [(0.0, "ae"), (dur * 0.25, "ah"), (dur, "aw")]
    v = V.voice(dur, f0, vowels, rng, oq=0.3, rise=0.8, jitter=0.05, shimmer=0.3, rasp=harsh, breath=0.12,
                puff_breath=0.8, drift=0.0, scale=scale, wobble=0.06)
    n = len(v)
    rough = S.bandpass(rng.standard_normal(n), 40.0, 110.0)
    v = v * (1.0 + 0.45 * rough / (np.max(np.abs(rough)) + 1e-9))
    v = S.highpass(v, 480.0, order=4)
    v = norm(v + 0.8 * norm(S.resonator(v, 1500.0, 2.5)) + 0.4 * norm(S.resonator(v, 2600.0, 3.0)))
    if wet > 0:
        v = v + wet * norm(S.bubbles(rng, dur, 70.0, 300.0, 1100.0))
    shape = env([(0.0, 0.0), (0.012, 1.0), (0.06, 0.95), (dur * 0.65, 0.75), (dur, 0.0)], dur)
    click = pk(S.highpass(S.burst(0.02, rng, 0.0015), 2000.0))
    out = np.zeros(n + S.n_of(0.02))
    out[:len(click)] += click * 1.2
    i = S.n_of(0.004)
    out[i:i + n] += v * shape
    return out * level


def crow_rattle(rng, dur, f0=320.0, rate=24.0, level=1.0):
    """A crow's guttural rattle, "krrrr": a low rough caw chopped into quick knocks."""
    v = caw(rng, dur, [(0.0, f0), (dur, f0 * 0.9)], [(0.0, "aw"), (dur, "oh")], harsh=0.7, scale=1.5)
    n = len(v)
    t = np.arange(n) / SR
    gate = (0.5 + 0.5 * np.sin(2 * math.pi * rate * t)) ** 3
    return v * gate * level


# ---- the Plague Crow's own voice: a plain, real crow's "CAW" (the user, November 28, 2026: "make the noises of the
# crows just a regular crow ... with a 'cuh' noise"). A hard "k" burst, then a loud, rough, nasal "aah" (fundamental
# about 500-700 Hz falling a little, formants near 900, 1700 and 2700 Hz), its folds' period doubling, jitter and
# shimmer making it raspy, its end dropping off quickly. Dry. (The boss's own crow calls keep `caw` above.)


def _lp_noise(rng, n, hz):
    """Slow random wobble (standard deviation 1), its speed about `hz`."""
    x = S.lowpass(rng.standard_normal(n), hz, order=2)
    return x / (np.std(x) + 1e-12)


def crow_voice(rng, dur, f_pts, rough=0.5, form=(880.0, 1700.0, 2700.0), gains=(1.4, 0.6, 0.4), noise=0.28,
               doubling=0.3, jitter=0.035, env_pts=None, low=330.0, open_q=0.38):
    """The voiced part of a caw (no "k"): a pulse train at the pitch curve `f_pts` ([(seconds, Hz)...]) with jitter,
    every other pulse weaker (period doubling), shimmer, a fast rough AM and aspiration noise, through three
    formants."""
    n = S.n_of(dur)
    up = 4                                           # made at 4x the rate: the pulses' edges don't alias
    nu = n * up
    f0 = np.interp(np.arange(nu) / up, np.arange(n), S.curve(f_pts, n))
    f0 = f0 * (1.0 + 0.5 * jitter * _lp_noise(rng, nu, 400.0 / up))        # (the lowpass runs at SR: scaled for 4x)
    f0 = f0 * (1.0 + 0.02 * _lp_noise(rng, nu, 25.0 / up))
    phase = np.cumsum(f0) / (SR * up)
    cyc = np.floor(phase).astype(int)
    frac = phase - cyc
    k = int(cyc.max()) + 2
    amp = 1.0 - doubling * (np.arange(k) % 2) * rng.uniform(0.7, 1.0, k)       # period doubling: every other puff weaker
    amp = amp * np.exp(0.22 * rng.standard_normal(k))                             # shimmer
    amp = amp[cyc]
    # a pressed, buzzy pulse: a fast rise and a sharp fall (rich in harmonics), the rest of the cycle shut
    g = np.where(frac < open_q, np.sin(np.pi * np.minimum(frac / open_q, 1.0)) ** 1.6, 0.0)
    src = np.diff(g, prepend=0.0) * amp                                           # (the flow's derivative)
    src = signal.decimate(src, up, ftype="fir", zero_phase=True)[:n]
    # roughness: a fast random AM (the syrinx's membranes chattering) and a little noise in the voice itself
    src = src * np.clip(1.0 + rough * 0.55 * _lp_noise(rng, n, 140.0), 0.15, None)
    mx = np.abs(src).max() + 1e-12
    src = src + S.noise(n, rng, "white") * mx * noise * (0.4 + 0.6 * np.abs(src) / mx)
    y = S.highpass(src, low, order=2)
    out = np.zeros(n)
    for fc, gn, q in zip(form, gains, (4.5, 5.5, 6.5)):
        out += gn * norm(S.resonator(y, fc, q))
    out = norm(out + 0.3 * norm(y))
    e = env_pts or [(0.0, 0.0), (0.008, 1.0), (dur * 0.35, 0.95), (dur * 0.7, 0.7), (dur * 0.9, 0.25), (dur, 0.0)]
    return out * env(e, dur)


def crow_k(rng):
    """The hard "k" of a caw: a dry click of noise (1.3-5 kHz, a few ms) and a breath of aspiration before the voice."""
    click = S.bandpass(S.burst(0.02, rng, 0.0025), 1300.0, 5200.0, order=2)
    asp = S.bandpass(S.burst(0.03, rng, 0.009), 900.0, 3200.0, order=2)
    return S.place(0.04, (0.0, pk(click)), (0.004, pk(asp) * 0.35))


def crow_caw(rng, dur, f_pts, level=1.0, rough=0.5, voiced_at=0.02, k=0.9, **kw):
    """One caw: a "k" then the voiced "aah" (`f_pts` in seconds from the vowel's start)."""
    v = crow_voice(rng, dur, f_pts, rough=rough, **kw)
    i = S.n_of(voiced_at)
    out = np.zeros(i + len(v))
    out[i:] += v
    if k > 0:
        c = crow_k(rng) * k * np.abs(v).max()
        out[:len(c)] += c
    return out * level


def crow_croak(rng, dur, f0=120.0, rate=26.0, level=1.0, form=(700.0, 1250.0, 2300.0)):
    """A crow's soft throaty rattle, "krrrk": a low, rough, pulsey voice chopped into knocks."""
    v = crow_voice(rng, dur, [(0.0, f0), (dur, f0 * 0.85)], rough=0.8, form=form, gains=(1.0, 0.6, 0.3), noise=0.35,
                   doubling=0.6, jitter=0.08, low=120.0,
                   env_pts=[(0.0, 0.0), (0.02, 1.0), (dur * 0.6, 0.8), (dur, 0.0)])
    t = np.arange(len(v)) / SR
    gate = (0.5 + 0.5 * np.sin(2 * math.pi * rate * t - 1.2)) ** 2
    return v * gate * level


def flock(rng, dur, birds=8, caws=4, level=1.0, spread=0.4, fly=(0.4, 1.0), caw_pitch=(470.0, 680.0), caw_level=0.9):
    """A flock bursting into the air: `birds` crows' wings beating, each from its own moment within `spread` s, and
    `caws` caws among them (the Plague Crow's own plain caw)."""
    parts = []
    for _ in range(birds):
        at = float(rng.uniform(0.0, spread))
        d = float(rng.uniform(*fly))
        f = flaps(rng, d, float(rng.uniform(6.5, 9.5)), float(rng.uniform(0.9, 1.2)), 1.0,
                  pts=[(0.0, 1.0), (d * 0.6, 0.8), (d, 0.2)])
        parts.append((at, pk(f) * float(rng.uniform(0.45, 0.8))))
    for _ in range(caws):
        at = float(rng.uniform(0.05, max(0.06, dur * 0.75)))
        f = float(rng.uniform(*caw_pitch))
        cd = float(rng.uniform(0.22, 0.34))
        c = crow_caw(rng, cd, [(0.0, f), (0.04, f * 1.06), (cd, f * 0.84)], rough=float(rng.uniform(0.45, 0.7)))
        parts.append((at, pk(c) * caw_level * float(rng.uniform(0.6, 1.0))))
    return pk(S.place(dur, *parts)) * level


# ---------------------------------------------------------------- his laugh: the signature sound


def laugh_rising(rng):
    """1 the rising cackle: tittering giggles, quiet and breathy, quickening and climbing; a catch of breath; a
    pressed, raspy "ha-ha-ha" louder and faster and higher; one long trilling shriek at the top; then wheezing gasps
    between weaker and weaker heh's, and a last creak."""
    parts = []
    t = 0.05
    gaps = np.linspace(0.17, 0.115, 7)
    for i in range(7):
        f = 330.0 + 14.0 * i
        s = ha(rng, 0.065, f * 1.06, f * 0.92, "ih", "eh", h=0.025, hlevel=0.5, oq=0.6, rasp=0.15, puff=0.8, breath=0.3,
               scale=1.04, straw_mix=0.15)
        parts.append((t, pk(s) * (0.22 + 0.05 * i)))
        t += gaps[i]
    t += 0.04
    parts.append((t, wheeze(rng, 0.16, 0.22, 1700.0)))
    t += 0.2
    for i in range(8):
        f = 470.0 + 26.0 * i
        s = ha(rng, 0.085, f * 1.05, f * 0.9, "ae", "ah", h=0.02, hlevel=0.3, oq=0.38, rasp=0.35 + 0.02 * i,
               jitter=0.035, shimmer=0.18, straw_mix=0.12)
        parts.append((t, pk(s) * (0.55 + 0.055 * i)))
        t += 0.118 - 0.002 * i
    d = 1.0
    tr = trill(rng, d, [(0.0, 690.0), (0.12, 880.0), (0.55, 860.0), (0.85, 760.0), (d, 560.0)],
               [(0.0, "ae"), (0.3, "ah"), (d, "aw")], [(0.0, 0.0), (0.03, 1.0), (0.6, 0.95), (0.85, 0.6), (d, 0.0)],
               rate=8.5, depth=0.035)
    parts.append((t, pk(tr)))
    t += d + 0.12
    for i in range(3):
        parts.append((t, wheeze(rng, 0.28 - 0.03 * i, 0.42 - 0.1 * i, 1500.0 - 120.0 * i)))
        t += 0.33 - 0.02 * i
        s = ha(rng, 0.07, 260.0 - 25.0 * i, 220.0 - 25.0 * i, "eh", h=0.04, hlevel=0.7, oq=0.55, rasp=0.4, puff=0.7,
               breath=0.35, straw_mix=0.15, thin=150.0)
        parts.append((t, pk(s) * (0.32 - 0.07 * i)))
        t += 0.22 + 0.05 * i
    parts.append((t, pk(V.creak(0.3, "eh", rng, amp=[(0.0, 0.6), (0.3, 0.0)], f0=(70.0, 50.0))) * 0.15))
    x = S.place(t + 0.4, *parts)
    return field(x, rng, mix=0.32)


def laugh_mocking(rng):
    """2 the mocking heh: a low hum through his nose, then slow, deep, hollow "heh... heh... heh..." (each falling, his
    coat's straw creaking with it), and a long drawn-out "hehhhhhh" sinking into a creak, far over the field."""
    parts = []
    hm = scare(rng, 0.5, [(0.0, 108.0), (0.5, 96.0)], "mm", [(0.0, 0.0), (0.06, 1.0), (0.38, 0.7), (0.5, 0.0)],
               oq=0.45, rasp=0.4, jitter=0.04, shimmer=0.2, ring=150.0, ring_mix=0.45, thin=90.0, straw_mix=0.08,
               hum=True)
    parts.append((0.0, pk(hm) * 0.35))
    t = 0.66
    for i in range(5):
        f = 122.0 - 3.0 * i
        s = ha(rng, 0.17, f * 1.04, f * 0.84, "eh", "uh", h=0.065, hlevel=0.45, oq=0.36, rasp=0.32, jitter=0.022,
               shimmer=0.18, breath=0.12, ring=145.0, ring_mix=0.5, thin=90.0, straw_mix=0.1, scale=0.94)
        parts.append((t, pk(s) * (0.8 + 0.05 * i)))
        parts.append((t + 0.05, straw(rng, 0.22, 200.0, 1.0, pts=[(0.0, 0.0), (0.02, 1.0), (0.22, 0.0)]) * 0.2))
        t += 0.44 - 0.02 * i
    d = 1.15
    s = scare(rng, d, [(0.0, 128.0), (0.15, 124.0), (0.7, 96.0), (d, 74.0)], [(0.0, "eh"), (0.35, "ah"), (d, "uh")],
              [(0.0, 0.0), (0.02, 1.0), (0.6, 0.75), (d, 0.0)], oq=[(0.0, 0.38), (d, 0.7)],
              rasp=[(0.0, 0.32), (d, 0.7)], jitter=0.03, shimmer=0.22, breath=[(0.0, 0.12), (d, 0.5)], ring=140.0,
              ring_mix=0.5, thin=90.0, straw_mix=0.1, scale=0.94)
    parts.append((t, pk(V.aspirate(0.07, "eh", rng)) * 0.25))
    parts.append((t + 0.06, pk(s)))
    fry = V.creak(0.45, "uh", rng, amp=[(0.0, 0.7), (0.45, 0.0)], f0=(52.0, 36.0))
    parts.append((t + 0.06 + d - 0.08, pk(hollow(fry, 140.0, 0.4)) * 0.35))
    x = limit(S.place(t + d + 0.6, *parts), 0.3)      # (his rasp's spiky pulses squeezed, so the deep heh's come up)
    return field(x, rng, mix=0.34, rt60=2.6, echoes=((0.36, 0.25), (0.78, 0.12), (1.25, 0.06)))


def laugh_manic(rng):
    """3 the manic stutter: rapid-fire bursts of 2-7 syllables, the pitch jumping about and climbing, some catching dead
    in his throat ("ha-ha-k-k-ha"), a squeaky snatch of breath between bursts; then it runs away with itself, a
    shaking "eeeee", three hee's falling and a long wheeze out."""
    parts = []
    t = 0.03
    bursts = (3, 5, 2, 7, 4)
    for b, count in enumerate(bursts):
        for _i in range(count):
            base = float(rng.choice([340.0, 400.0, 470.0, 540.0, 620.0])) * (1.0 + 0.06 * b)
            if rng.random() < 0.22:
                s = ha(rng, 0.035, base, base * 0.95, "ah", h=0.008, hlevel=0.2, oq=0.34, rasp=0.5, cut=0.004,
                       straw_mix=0.05)
                parts.append((t, pk(s) * 0.6))
                parts.append((t + 0.04, pk(S.highpass(S.burst(0.015, rng, 0.0015), 1500.0)) * 0.25))
                t += 0.06
            else:
                d = float(rng.uniform(0.055, 0.075))
                s = ha(rng, d, base * 1.08, base * 0.9, str(rng.choice(["ae", "ah", "eh"])), "ah", h=0.015,
                       hlevel=0.3, oq=0.36, rasp=0.4, jitter=0.04, shimmer=0.2, straw_mix=0.1)
                parts.append((t, pk(s) * float(rng.uniform(0.65, 0.95))))
                t += d + float(rng.uniform(0.02, 0.035))
        if b < len(bursts) - 1:
            parts.append((t + 0.01, wheeze(rng, float(rng.uniform(0.09, 0.14)), 0.35, float(rng.uniform(1600, 2200)),
                                           squeak=0.5)))
            t += float(rng.uniform(0.15, 0.22))
    d = 0.6
    tr = trill(rng, d, [(0.0, 760.0), (0.1, 840.0), (d, 800.0)], [(0.0, "ee"), (d, "ih")],
               [(0.0, 0.0), (0.03, 1.0), (0.45, 0.9), (d, 0.0)], rate=11.0, depth=0.05, am=0.85)
    parts.append((t, pk(tr) * 0.9))
    t += d + 0.04
    for i in range(3):
        s = ha(rng, 0.07, 700.0 - 70.0 * i, 600.0 - 70.0 * i, "ee", "ih", h=0.015, oq=0.4, rasp=0.35, straw_mix=0.08)
        parts.append((t, pk(s) * (0.7 - 0.12 * i)))
        t += 0.11 + 0.02 * i
    parts.append((t + 0.03, wheeze(rng, 0.5, 0.4, 1400.0, squeak=0.6)))
    x = S.place(t + 0.6, *parts)
    return field(x, rng, mix=0.3)


def laugh_whisper_scream(rng):
    """4 the whisper-scream: a breathy whispered giggle close by (breath only, a squeak of voice caught in it),
    quickening; silence; a sharp breath in; then it snaps into a harsh, rising scream, cut off, ringing over the
    field."""
    parts = []
    t = 0.05
    gaps = np.linspace(0.16, 0.105, 9)
    for i in range(9):
        d = 0.07
        vw = [(0.0, "ih"), (d, "ee")] if i % 3 else [(0.0, "eh"), (d, "ih")]
        w = whisper(rng, d + 0.03, vw, [(0.0, 0.0), (0.012, 1.0), (d * 0.6, 0.6), (d + 0.03, 0.0)])
        v = scare(rng, d, [(0.0, 420.0 + 10.0 * i), (d, 360.0 + 10.0 * i)], vw, [(0.0, 0.0), (0.01, 1.0), (d, 0.0)],
                  oq=0.75, rasp=0.1, puff=0.9, breath=0.5, straw_mix=0.0, ring_mix=0.2)
        parts.append((t, w * (0.3 + 0.02 * i)))
        parts.append((t, pk(v) * 0.05))
        t += gaps[i]
    parts.append((0.0, straw(rng, t, 60.0, 1.0, pts=[(0.0, 0.0), (0.2, 1.0), (t, 0.6)]) * 0.1))
    t += 0.3
    parts.append((t, wheeze(rng, 0.17, 0.45, 2100.0, squeak=0.2)))
    t += 0.2
    d = 1.35
    sc = scream(rng, d, [(0.0, 520.0), (0.05, 880.0), (0.4, 960.0), (0.9, 880.0), (d, 700.0)],
                [(0.0, "ee"), (0.1, "ae"), (0.45, "ah"), (d, "ah")],
                [(0.0, 0.0), (0.012, 1.0), (1.2, 0.9), (1.3, 0.2), (d, 0.0)], grit=2.6, growl=0.4,
                vib=(6.5, [(0.0, 0.0), (0.4, 0.02), (d, 0.05)]))
    parts.append((t, pk(sc)))
    parts.append((t + 0.02, cloth(rng, 0.5, 16.0, 1.0, snap=0.6, pts=[(0.0, 1.0), (0.5, 0.0)]) * 0.12))
    x = S.place(t + d + 0.2, *parts)
    return field(x, rng, mix=0.4, rt60=2.6)


def tr_laugh(rng, kind):
    return (laugh_rising, laugh_mocking, laugh_manic, laugh_whisper_scream)[kind - 1](rng)


# ---------------------------------------------------------------- his other sounds


def sweep(rng, dur, f_pts, amp_pts, color="pink", width=0.6):
    """Air rushing past, its pitch following `f_pts` ((s, Hz) points): a whoosh that can rise and fall."""
    n = S.n_of(dur)
    c = V.track(f_pts, n, log=True)
    return norm(S.sweep_filter(S.noise(n, rng, color), c, width)) * env(amp_pts, dur)


def breath(rng, dur, vowels, amp, lo=500.0):
    """A breath (in or out) through his mouth's shape `vowels`."""
    n = S.n_of(dur)
    return pk(V.mouth(V.breath_noise(n, rng, lo), vowels, SCALE)) * V.envelope(amp, n, ms=6.0)


def tr_ambient(rng, kind):
    if kind == 1:        # a dry, rasping breath: drawn in through a tight throat, a long breath out rattling with fry
        inb = breath(rng, 0.55, [(0.0, "ih"), (0.55, "ah")], [(0.0, 0.0), (0.44, 1.0), (0.55, 0.0)], 650.0)
        outb = breath(rng, 1.25, [(0.0, "ah"), (1.25, "uh")], [(0.0, 0.0), (0.08, 1.0), (0.75, 0.7), (1.25, 0.0)], 400.0)
        fry = V.creak(1.0, "ah", rng, amp=[(0.0, 0.0), (0.1, 0.6), (0.7, 0.5), (1.0, 0.0)], f0=(58.0, 44.0))
        x = S.place(2.4, (0.0, inb * 0.5), (0.0, straw(rng, 0.6, 90.0, pts=[(0.0, 0.0), (0.3, 1.0), (0.6, 0.0)]) * 0.15),
                    (0.7, outb * 0.6), (0.72, pk(hollow(fry, 180.0, 0.4)) * 0.45))
        return field(x, rng, mix=0.22, rt60=1.6)
    if kind == 2:        # straw rustling as his coat settles, the pole creaking, a crow muttering on his shoulder
        x = S.place(2.1, (0.0, straw(rng, 0.5, 300.0, pts=[(0.0, 0.0), (0.05, 1.0), (0.5, 0.0)]) * 0.5),
                    (0.15, cloth(rng, 0.7, 7.0, pts=[(0.0, 0.0), (0.2, 1.0), (0.7, 0.0)]) * 0.22),
                    (0.55, wood_creak(rng, 0.7, rate=((0.0, 7.0), (1.0, 13.0))) * 0.35),
                    (1.1, straw(rng, 0.6, 180.0, pts=[(0.0, 0.0), (0.05, 1.0), (0.6, 0.0)]) * 0.35),
                    (1.45, pk(crow_croak(rng, 0.3, 125.0, 22.0)) * 0.22))
        return field(x, rng, mix=0.18, rt60=1.4)
    # a low giggle to himself: "hm-hm-hm" behind closed lips, then a breathy "hh-heh, heh"
    parts, t = [], 0.0
    for i in range(3):
        s = scare(rng, 0.12, [(0.0, 175.0 - 6.0 * i), (0.12, 150.0 - 6.0 * i)], "mm",
                  [(0.0, 0.0), (0.01, 1.0), (0.08, 0.7), (0.12, 0.0)], oq=0.45, rasp=0.25, hum=True, thin=110.0,
                  ring=170.0, ring_mix=0.45, straw_mix=0.06)
        parts.append((t, pk(s) * 0.5))
        t += 0.2
    t += 0.1
    for i in range(2):
        s = ha(rng, 0.08, 230.0 - 15.0 * i, 200.0 - 15.0 * i, "eh", h=0.05, hlevel=0.8, oq=0.6, rasp=0.35, puff=0.8,
               breath=0.4, thin=150.0)
        parts.append((t, pk(s) * 0.45))
        t += 0.2
    return field(S.place(t + 0.3, *parts), rng, mix=0.25, rt60=1.8)


def tr_wake(rng, kind):
    """Timed with his `wake` (played at its start): the pole creaking as his head snaps up, a breath as his eyes light
    (`eyes`), his crows bursting up (`crows`), his voice, and the pole letting him go (`free`)."""
    eyes, crows, free = moment("wake", "eyes"), moment("wake", "crows"), moment("wake", "free")
    parts = [(0.0, wood_creak(rng, 0.45, rate=((0.0, 6.0), (1.0, 16.0))) * 0.3),
             (max(0.0, eyes - 0.18), wheeze(rng, 0.22, 0.55, 2000.0, squeak=0.08)),
             (crows, flock(rng, 1.4, birds=10, caws=4, spread=0.35, fly=(0.5, 1.1)) * 0.4),
             (free, pk(wood_creak(rng, 0.3, rate=((0.0, 22.0), (1.0, 8.0)))) * 0.3),
             (free, cloth(rng, 0.6, 12.0, snap=0.5, pts=[(0.0, 1.0), (0.6, 0.0)]) * 0.2)]
    if kind == 1:        # a rising "hhhaaaAH" breaking into a cackle
        d = 0.5
        rise = scare(rng, d, [(0.0, 180.0), (d, 430.0)], [(0.0, "uh"), (d, "ah")], [(0.0, 0.0), (0.1, 0.4), (d, 1.0)],
                     oq=[(0.0, 0.6), (d, 0.38)], rasp=0.35, breath=[(0.0, 0.4), (d, 0.15)], straw_mix=0.1)
        parts.append((crows + 0.05, pk(rise) * 0.8))
        t = crows + 0.05 + d
        for i in range(4):
            s = ha(rng, 0.08, 470.0 + 25.0 * i, 420.0 + 25.0 * i, "ae", "ah", h=0.015, hlevel=0.3, oq=0.38, rasp=0.4,
                   straw_mix=0.1)
            parts.append((t, pk(s) * (0.85 + 0.04 * i)))
            t += 0.115
    else:                # a low chuckle waking in his throat, climbing into "ha-ha-HAAA"
        for j, at in enumerate((eyes - 0.05, eyes + 0.2)):
            s = ha(rng, 0.15, 140.0 + 10.0 * j, 118.0 + 10.0 * j, "eh", "uh", h=0.05, hlevel=0.45, oq=0.36, rasp=0.35,
                   thin=90.0, ring=150.0, ring_mix=0.5)
            parts.append((at, pk(s) * 0.6))
        t = crows + 0.15
        for i in range(3):
            s = ha(rng, 0.08, 400.0 + 60.0 * i, 360.0 + 60.0 * i, "ae", "ah", h=0.015, hlevel=0.3, oq=0.38, rasp=0.4)
            parts.append((t, pk(s) * (0.75 + 0.08 * i)))
            t += 0.12
        tr = trill(rng, 0.55, [(0.0, 700.0), (0.1, 820.0), (0.55, 640.0)], [(0.0, "ae"), (0.55, "aw")],
                   [(0.0, 0.0), (0.03, 1.0), (0.4, 0.8), (0.55, 0.0)], rate=9.0)
        parts.append((t, pk(tr)))
    return field(S.place(free + 0.8, *parts), rng, mix=0.3)


def tr_hurt(rng, kind):
    if kind == 1:        # "ahk!": a choked, raspy yelp stopped dead, straw crackling out of him
        v = ha(rng, 0.17, 540.0, 400.0, "ae", "ah", h=0.015, hlevel=0.3, oq=0.34, rasp=0.45, jitter=0.035,
               shimmer=0.2, cut=0.008, straw_mix=0.15)
        x = S.place(0.75, (0.0, pk(v)), (0.03, straw_burst(rng, 0.5) * 0.7), (0.0, flump(rng, 0.3, 120.0) * 0.2))
    elif kind == 2:      # a hiss through his teeth, then a strangled giggle: he laughs at the pain
        g1 = ha(rng, 0.06, 300.0, 270.0, "eh", h=0.03, hlevel=0.6, oq=0.45, rasp=0.5, straw_mix=0.1)
        g2 = ha(rng, 0.07, 320.0, 260.0, "eh", h=0.02, hlevel=0.5, oq=0.45, rasp=0.5, straw_mix=0.1)
        x = S.place(0.8, (0.0, hiss(rng, 0.22, 2600.0, 9000.0, pts=[(0.0, 0.0), (0.18, 1.0), (0.22, 0.0)]) * 0.35),
                    (0.24, pk(g1) * 0.7), (0.37, pk(g2) * 0.8),
                    (0.0, straw(rng, 0.4, 200.0, pts=[(0.0, 0.0), (0.02, 1.0), (0.4, 0.0)]) * 0.25))
    else:                # a high cracked squeal, breaking an octave down, cut short; his crows ruffling
        sc = scream(rng, 0.26, [(0.0, 700.0), (0.05, 1000.0), (0.12, 980.0), (0.135, 520.0), (0.26, 470.0)],
                    [(0.0, "ee"), (0.26, "ah")], [(0.0, 0.0), (0.01, 1.0), (0.2, 0.7), (0.26, 0.0)], grit=2.0, growl=0.25)
        x = S.place(0.7, (0.0, pk(sc)), (0.05, pk(flaps(rng, 0.35, 12.0, 0.9)) * 0.22))
    return field(x, rng, mix=0.18, rt60=1.4)


def tr_shriek(rng, kind):
    """The real one found among his clones: a furious shriek."""
    if kind == 1:        # "YAAAH!": short, lower and smoother (the user, November 30, 2026: "less long and less
        #                    screechy and rough"), his crows cawing in alarm
        d = 0.85
        sc = scream(rng, d, [(0.0, 470.0), (0.07, 720.0), (0.4, 760.0), (d, 520.0)],
                    [(0.0, "ae"), (0.12, "ah"), (d, "aw")],
                    [(0.0, 0.0), (0.02, 1.0), (0.55, 0.85), (d, 0.0)], grit=1.5, growl=0.22, rasp=0.25,
                    vib=(6.0, [(0.0, 0.0), (0.4, 0.02), (d, 0.03)]))
        x = S.place(d + 0.2, (0.0, pk(sc)), (0.12, flock(rng, 0.9, birds=4, caws=3, spread=0.25, fly=(0.3, 0.7)) * 0.28),
                    (0.0, cloth(rng, 0.5, 15.0, snap=0.5, pts=[(0.0, 1.0), (0.5, 0.0)]) * 0.12))
        return field(x, rng, mix=0.34, rt60=1.9)
    # a snarling hiss tearing open into a deep, ragged "AAAAGH!", the coat whipping
    d = 1.25
    sc = scream(rng, d, [(0.0, 360.0), (0.1, 520.0), (0.7, 500.0), (d, 380.0)], [(0.0, "ae"), (0.1, "ah"), (d, "aw")],
                [(0.0, 0.0), (0.02, 1.0), (0.9, 0.85), (d, 0.0)], grit=3.2, growl=0.7, rasp=0.6, vib=(5.5, 0.03))
    x = S.place(0.3 + d + 0.2, (0.0, hiss(rng, 0.3, 1800.0, 8000.0, pts=[(0.0, 0.0), (0.25, 1.0), (0.3, 0.7)],
                                          rattle=40.0) * 0.5),
                (0.26, pk(sc)), (0.26, cloth(rng, 0.7, 18.0, snap=0.7, pts=[(0.0, 1.0), (0.7, 0.0)]) * 0.18),
                (0.35, flock(rng, 1.0, birds=4, caws=3, spread=0.3) * 0.3))
    return field(x, rng, mix=0.36, rt60=2.4)


def tr_death(rng, kind):
    """Timed with his `death` (played at its start): the shriek at `scream`, his crows bursting off him at `scatter`
    and flying away in every direction (cawing, fading over the field), the empty coat thudding down at `thud`, the hat
    landing on it at `hat`, the light of his face going out in a last breath."""
    at, scatter, thud_at, hat_at = (moment("death", k) for k in ("scream", "scatter", "thud", "hat"))
    storm_d = max(1.0, thud_at - scatter + 1.0)
    storm = flock(rng, storm_d, birds=22, caws=14, spread=0.6, fly=(0.8, 1.8), caw_level=1.3)
    storm = storm * fit(env([(0.0, 0.7), (0.25, 1.0), (storm_d * 0.55, 0.8), (storm_d, 0.0)], storm_d), len(storm) / SR)
    coat = S.place(0.8, (0.0, pk(thump(rng, 72.0, 44.0, 0.5)) * 0.9), (0.0, pk(flump(rng, 0.6, 90.0)) * 0.7),
                   (0.01, straw_burst(rng, 0.6) * 0.35))
    # his voice breaking up into caws as it dies: three of his own, crow-shaped (a smaller mouth, harsher), falling
    his_caws = [(scatter + 0.55 + 0.33 * i, pk(caw(rng, 0.3, [(0.0, f), (0.06, f * 1.1), (0.3, f * 0.8)], harsh=0.65,
                                                    scale=1.3)) * lv)
                for i, (f, lv) in enumerate(((520.0, 0.6), (470.0, 0.5), (420.0, 0.38)))]
    hat = S.place(0.5, (0.0, pk(flump(rng, 0.3, 170.0)) * 0.35), (0.01, straw(rng, 0.3, 160.0,
                                                                                pts=[(0.0, 1.0), (0.3, 0.0)]) * 0.2))
    far = [(thud_at + 0.45 + 0.55 * i, pk(S.lowpass(crow_caw(rng, 0.3, [(0.0, f), (0.04, f * 1.06), (0.3, f * 0.84)],
                                                          rough=0.55), 1800.0)) * lv)
           for i, (f, lv) in enumerate(((560.0, 0.22), (610.0, 0.16), (520.0, 0.1)))]
    light_out = breath(rng, 0.9, [(0.0, "ah"), (0.9, "oo")], [(0.0, 0.0), (0.1, 1.0), (0.9, 0.0)], 400.0)
    parts = [(scatter, storm * 0.85), (thud_at, coat), (hat_at, hat), (thud_at + 0.15, light_out * 0.12), *far]
    if kind == 1:        # a long shriek, breaking up and dissolving into the storm of cawing and flapping
        parts += his_caws
        d = 2.1
        sc = scream(rng, d, [(0.0, 700.0), (0.1, 1000.0), (0.6, 960.0), (1.3, 700.0), (d, 320.0)],
                    [(0.0, "ee"), (0.2, "ae"), (0.7, "ah"), (d, "aw")],
                    [(0.0, 0.0), (0.02, 1.0), (0.6, 0.95), (1.4, 0.5), (d, 0.0)], grit=2.6, growl=0.4,
                    rasp=[(0.0, 0.45), (d, 0.85)], vib=(7.0, [(0.0, 0.01), (d, 0.08)]))
        parts.append((at, pk(sc)))
    else:                # a shriek breaking into a last strangled laugh, falling and slowing as the crows scatter
        d = 0.9
        sc = scream(rng, d, [(0.0, 760.0), (0.1, 960.0), (0.6, 900.0), (d, 600.0)], [(0.0, "ee"), (0.3, "ah"), (d, "aw")],
                    [(0.0, 0.0), (0.02, 1.0), (0.7, 0.8), (d, 0.0)], grit=2.6, growl=0.4)
        parts.append((at, pk(sc)))
        t = at + d - 0.05
        for i, f in enumerate((520.0, 450.0, 380.0, 300.0, 230.0)):
            s = ha(rng, 0.09 + 0.015 * i, f * 1.04, f * 0.85, "ah", "uh", h=0.02 + 0.01 * i, hlevel=0.4 + 0.08 * i,
                   oq=0.38 + 0.05 * i, rasp=0.4 + 0.08 * i, straw_mix=0.12, thin=150.0)
            parts.append((t, pk(s) * (0.8 - 0.12 * i)))
            t += 0.16 + 0.05 * i
        parts.append((t, pk(V.creak(0.35, "uh", rng, amp=[(0.0, 0.6), (0.35, 0.0)], f0=(60.0, 40.0))) * 0.2))
    return field(S.place(hat_at + 1.5, *parts), rng, mix=0.3, rt60=2.4)


def tr_swipe(rng, kind):
    """One rake of a sleeve's misty fingers (the game plays it at each blow)."""
    if kind == 1:        # the sleeve swishing, fingers raking the air, a dry rasp of breath
        x = S.place(0.5, (0.0, pk(S.whoosh(rng, 0.32, 300.0, 1800.0, [(0.0, 0.0), (0.14, 1.0), (0.32, 0.0)],
                                           width=0.7)) * 0.9),
                    (0.1, pk(S.grains(rng, 0.14, 700.0, grain=(0.001, 0.004), lo=2500.0, hi=8000.0)
                             * env([(0.0, 0.0), (0.03, 1.0), (0.14, 0.0)], 0.14)) * 0.4),
                    (0.05, breath(rng, 0.2, "ah", [(0.0, 0.0), (0.04, 1.0), (0.2, 0.0)]) * 0.22),
                    (0.06, cloth(rng, 0.25, 22.0, snap=0.4, pts=[(0.0, 0.0), (0.08, 1.0), (0.25, 0.0)]) * 0.3))
    else:                # a sharp whip of cloth, a misty hiss trailing it, a snort of a giggle
        snort = ha(rng, 0.05, 330.0, 300.0, "eh", h=0.04, hlevel=1.0, oq=0.6, rasp=0.4, puff=0.9, thin=200.0)
        x = S.place(0.65, (0.0, pk(S.whoosh(rng, 0.22, 500.0, 3000.0, [(0.0, 0.0), (0.08, 1.0), (0.22, 0.0)],
                                            color="white", width=0.6)) * 0.9),
                    (0.07, pk(S.crack(rng, 0.08)) * 0.25),
                    (0.05, hiss(rng, 0.45, 3000.0, 10000.0, pts=[(0.0, 0.0), (0.06, 1.0), (0.45, 0.0)]) * 0.18),
                    (0.3, pk(snort) * 0.3))
    return near(x, rng)


def tr_glide(rng, kind):
    """Gliding: his coat's cloth fluttering in the wind of it."""
    d = 1.6
    if kind == 1:        # a slow, steady flutter, a soft wind, a tick of straw now and then (the user: "less loud
        #                    and slower")
        x = S.place(d, (0.0, cloth(rng, d, 6.0, pts=[(0.0, 0.0), (0.4, 1.0), (d - 0.4, 1.0), (d, 0.0)]) * 0.45),
                    (0.0, sweep(rng, d, [(0.0, 220.0), (d * 0.5, 420.0), (d, 300.0)],
                                [(0.0, 0.0), (0.7, 1.0), (d, 0.0)]) * 0.22),
                    (0.0, straw(rng, d, 25.0) * 0.08))
    else:                # faster, the wind louder, his crows' feathers ruffling as they grip on
        parts = [(0.0, cloth(rng, d, 14.0, snap=0.3, pts=[(0.0, 0.0), (0.2, 1.0), (d - 0.3, 1.0), (d, 0.0)]) * 0.55),
                 (0.0, sweep(rng, d, [(0.0, 400.0), (d * 0.5, 1100.0), (d, 600.0)],
                             [(0.0, 0.0), (0.4, 1.0), (d, 0.0)]) * 0.42)]
        for _ in range(3):
            parts.append((float(rng.uniform(0.1, d - 0.3)), pk(wingbeat(rng, 0.8)) * 0.15))
        x = S.place(d, *parts)
    return x


def tr_dash(rng, kind):
    """The fast lunge: air tearing past, his coat whipping, his crows clutching on."""
    d = 0.8
    if kind == 1:
        x = S.place(d, (0.0, sweep(rng, d, [(0.0, 200.0), (0.3, 2600.0), (d, 500.0)],
                                   [(0.0, 0.0), (0.28, 1.0), (d, 0.0)]) * 0.75),
                    (0.12, pk(S.crack(rng, 0.08)) * 0.18), (0.4, pk(S.crack(rng, 0.06)) * 0.12),
                    (0.05, cloth(rng, 0.6, 20.0, pts=[(0.0, 0.0), (0.15, 1.0), (0.6, 0.0)]) * 0.35),
                    (0.04, pk(wingbeat(rng, 1.1)) * 0.25), (0.18, pk(wingbeat(rng, 1.0)) * 0.2))
    else:                # heavier and lower, the cloth rattling, a short "hah!"
        hah = ha(rng, 0.11, 380.0, 300.0, "ah", h=0.025, hlevel=0.35, oq=0.36, rasp=0.45)
        x = S.place(d, (0.0, sweep(rng, d, [(0.0, 120.0), (0.32, 1500.0), (d, 300.0)],
                                   [(0.0, 0.0), (0.3, 1.0), (d, 0.0)], color="brown") * 0.75),
                    (0.04, cloth(rng, 0.65, 24.0, snap=0.5, pts=[(0.0, 0.0), (0.12, 1.0), (0.65, 0.0)]) * 0.4),
                    (0.02, pk(hah) * 0.45))
    return near(x, rng)


def tr_send_crows(rng, kind):
    """Timed with his `send_crows` (played at its start): his call, his coat flaring, then (at `crows`) the burst of
    wings as they launch one after another, cawing."""
    c = moment("send_crows", "crows")
    burst = flock(rng, 1.3, birds=12, caws=6, spread=0.45, fly=(0.6, 1.2))
    parts = [(c, burst * 0.75), (max(0.0, c - 0.12), cloth(rng, 0.45, 14.0, snap=0.5,
                                                           pts=[(0.0, 0.0), (0.1, 1.0), (0.45, 0.0)]) * 0.2)]
    if kind == 1:        # his rasped crow's call, "KRAAAW!"
        call = scare(rng, 0.5, [(0.0, 360.0), (0.07, 470.0), (0.5, 330.0)], [(0.0, "ae"), (0.12, "ah"), (0.5, "aw")],
                     [(0.0, 0.0), (0.015, 1.0), (0.3, 0.85), (0.5, 0.0)], oq=0.3, rasp=0.55, jitter=0.04, shimmer=0.25,
                     scale=1.12, straw_mix=0.1, thin=300.0)
        parts.append((0.02, pk(drive(call, 1.8))))
        parts.append((0.0, pk(S.highpass(S.burst(0.02, rng, 0.0015), 2000.0)) * 0.3))
    else:                # a hiss through his teeth, then a cackling "ha-HAAA!"
        parts.append((0.0, hiss(rng, 0.2, 3000.0, 9000.0, pts=[(0.0, 0.0), (0.16, 1.0), (0.2, 0.0)]) * 0.3))
        parts.append((0.22, pk(ha(rng, 0.08, 420.0, 380.0, "ae", h=0.015, oq=0.38, rasp=0.4)) * 0.7))
        parts.append((0.36, pk(ha(rng, 0.26, 600.0, 470.0, "ae", "ah", h=0.015, oq=0.34, rasp=0.5, cut=0.03)) * 1.0))
    return field(S.place(c + 1.4, *parts), rng, mix=0.28)


def tr_lob_pull(rng, kind):
    """Played at the lob's `reach`: his sleeve plunging into the dark of his coat, rustling, then, at `gourd`, the
    rotten gourd pulled free with a wet suck, dripping."""
    pop_at = max(0.15, moment("lob", "gourd") - moment("lob", "reach"))
    rustle = cloth(rng, 0.3, 9.0, pts=[(0.0, 0.0), (0.08, 1.0), (0.3, 0.3)]) * 0.3 + \
        straw(rng, 0.3, 240.0, pts=[(0.0, 0.0), (0.05, 1.0), (0.3, 0.2)]) * 0.3
    if kind == 1:
        x = S.place(pop_at + 0.5, (0.0, rustle),
                    (pop_at - 0.22, squelch(rng, 0.28, [(0.0, 250.0), (0.2, 700.0), (0.28, 500.0)]) * 0.7),
                    (pop_at, pk(suck_pop(rng)) * 0.8), (pop_at + 0.05, pk(drips(rng, 0.4, 5)) * 0.35))
    else:                # wetter and slower: a long sticky stretch, strands snapping, a gurgle
        strands = S.place(0.25, *[(float(rng.uniform(0.0, 0.2)), pk(suck_pop(rng, 900.0, 500.0, 0.03)) * 0.4)
                                  for _ in range(4)])
        x = S.place(pop_at + 0.6, (0.0, rustle),
                    (pop_at - 0.3, squelch(rng, 0.4, [(0.0, 180.0), (0.3, 520.0), (0.4, 380.0)]) * 0.75),
                    (pop_at, pk(suck_pop(rng, 360.0, 140.0, 0.12)) * 0.8), (pop_at + 0.02, strands),
                    (pop_at + 0.05, pk(S.bubbles(rng, 0.5, 40.0, 120.0, 450.0)) * 0.3),
                    (pop_at + 0.1, pk(drips(rng, 0.45, 6)) * 0.3))
    return near(x, rng, 0.08)


def tr_lob_throw(rng, kind):
    """Played at the lob's `release`: the swing of his sleeve, his breath, the gourd tumbling away through the air."""
    n = S.n_of(0.7)
    t = np.arange(n) / SR
    tumble = norm(S.bandpass(S.noise(n, rng, "pink"), 200.0, 900.0)) * (0.5 + 0.5 * np.sin(2 * math.pi * 7.0 * t)) \
        * env([(0.0, 0.0), (0.08, 1.0), (0.7, 0.0)], 0.7)
    parts = [(0.0, pk(S.whoosh(rng, 0.35, 250.0, 1500.0, [(0.0, 0.0), (0.15, 1.0), (0.35, 0.0)])) * 0.8),
             (0.15, pk(tumble) * 0.3)]
    if kind == 1:        # a grunt as he heaves: "hup"
        parts.append((0.0, pk(ha(rng, 0.07, 300.0, 260.0, "uh", h=0.03, oq=0.4, rasp=0.4, thin=150.0)) * 0.5))
    else:                # a giggle after it: "heh-heh"
        parts.append((0.2, pk(ha(rng, 0.06, 380.0, 340.0, "eh", h=0.03, hlevel=0.5, oq=0.45, rasp=0.4)) * 0.45))
        parts.append((0.33, pk(ha(rng, 0.07, 400.0, 330.0, "eh", h=0.02, hlevel=0.5, oq=0.45, rasp=0.4)) * 0.5))
    return near(S.place(0.9, *parts), rng)


def tr_gourd_burst(rng, kind):
    """A rotten gourd bursting where it lands: its soft rind cracking, a wet splat and spatter, then the poison hissing
    and bubbling out of it."""
    spatter = (norm(S.grains(rng, 0.6, 160.0, grain=(0.002, 0.01), lo=600.0, hi=4000.0))
               + 0.6 * norm(S.bubbles(rng, 0.6, 50.0, 250.0, 900.0))) * env([(0.0, 1.0), (0.6, 0.0)], 0.6)
    rind = S.knock(rng, freqs=(180, 430, 900), qs=(5, 6, 8), gains=(1.0, 0.6, 0.3), dur=0.3, decay=0.06)
    g = 1.4 if kind == 1 else 2.0
    gas = hiss(rng, g, 1500.0, 7000.0, pts=[(0.0, 0.0), (0.08, 1.0), (g * 0.4, 0.6), (g, 0.0)]) + \
        0.5 * norm(S.bubbles(rng, g, 25.0 if kind == 1 else 45.0, 120.0, 500.0)) * env([(0.0, 1.0), (g, 0.0)], g)
    x = S.place(g + 0.2, (0.0, pk(thump(rng, 110.0, 60.0, 0.3, click=0.2)) * 0.8),
                (0.0, pk(squelch(rng, 0.25, [(0.0, 1200.0), (0.25, 300.0)])) * 0.8),
                (0.004, pk(rind) * (0.45 if kind == 1 else 0.8)), (0.02, pk(spatter) * 0.5),
                (0.1, pk(gas) * (0.32 if kind == 1 else 0.4)))
    return near(limit(x, 0.5), rng, 0.14)


def tr_sink(rng, kind):
    """Sinking into the ground (`sink`, played at its start): the earth parting and closing over him, straw rustling,
    his coat folding in on itself, a muffled thump as he's gone (`gone`)."""
    gone = moment("sink", "gone")
    parts = [(0.0, soil(rng, gone, pts=[(0.0, 0.0), (0.1, 1.0), (gone * 0.8, 1.0), (gone, 0.2)]) * 0.45),
             (0.0, pk(S.whoosh(rng, gone, 1100.0, 180.0, [(0.0, 0.0), (0.2, 1.0), (gone, 0.3)])) * 0.4),
             (0.05, cloth(rng, gone - 0.05, 8.0, pts=[(0.0, 0.0), (0.15, 1.0), (gone - 0.05, 0.0)]) * 0.25),
             (0.0, straw(rng, gone, 300.0, pts=[(0.0, 0.0), (0.1, 1.0), (gone, 0.0)]) * 0.35),
             (gone - 0.05, pk(S.lowpass(thump(rng, 70.0, 40.0, 0.4), 500.0)) * 0.5)]
    if kind == 2:        # a low giggle going down with him, muffled by the earth
        for i in range(3):
            s = ha(rng, 0.07, 230.0 - 10.0 * i, 200.0 - 10.0 * i, "eh", h=0.03, hlevel=0.5, oq=0.45, rasp=0.4, thin=150.0)
            parts.append((0.1 + 0.18 * i, pk(S.lowpass(s, 2400.0 - 600.0 * i)) * (0.45 - 0.1 * i)))
    return near(S.place(gone + 0.4, *parts), rng)


def tr_rise(rng, kind):
    """Rising out of the ground (`rise`, played at its start): the earth breaking open, straw bursting out with him, air
    rushing up, his coat unfurling with a flap."""
    d = 1.0
    parts = [(0.0, pk(S.lowpass(S.burst(0.2, rng, 0.03), 700.0)) * 0.4),
             (0.0, soil(rng, 0.7, pts=[(0.0, 1.0), (0.2, 0.8), (0.7, 0.0)]) * 0.5),
             (0.05, straw_burst(rng, 0.8) * 0.8),
             (0.05, pk(S.whoosh(rng, 0.7, 180.0, 1300.0, [(0.0, 0.0), (0.45, 1.0), (0.7, 0.0)])) * 0.4),
             (0.62, cloth(rng, 0.38, 15.0, snap=0.8, pts=[(0.0, 0.0), (0.05, 1.0), (0.38, 0.0)]) * 0.35)]
    if kind == 2:        # deeper: the ground heaving, a crack, a breath drawn in as he comes up
        parts.append((0.0, pk(thump(rng, 60.0, 38.0, 0.5)) * 0.5))
        parts.append((0.45, wheeze(rng, 0.3, 0.3, 1600.0, squeak=0.05)))
    return near(S.place(d + 0.2, *parts), rng)


def tr_rest(rng, kind):
    """The scarecrow's rest (his 3 s `rest` loop): a slow creak of the pole he seems to hang from, straw settling."""
    d = 2.6
    if kind == 1:
        x = S.place(d, (0.3, wood_creak(rng, 1.1, rate=((0.0, 4.0), (0.5, 7.0), (1.0, 3.0)),
                                        pts=[(0.0, 0.0), (0.3, 1.0), (0.8, 0.8), (1.1, 0.0)]) * 0.5),
                    (0.0, straw(rng, d, 25.0, pts=[(0.0, 0.0), (0.2, 1.0), (d, 0.3)]) * 0.15),
                    (0.0, cloth(rng, d, 3.0, pts=[(0.0, 0.0), (1.0, 1.0), (d, 0.0)]) * 0.07))
    else:                # swaying there and back: two creaks, the second lower; a faint breath out
        low = tuple((f * 0.85, q, g) for f, q, g in ((210, 9, 1.0), (520, 12, 0.6), (1150, 16, 0.3)))
        x = S.place(d, (0.1, wood_creak(rng, 0.9, rate=((0.0, 5.0), (1.0, 9.0))) * 0.45),
                    (1.3, wood_creak(rng, 0.9, rate=((0.0, 8.0), (1.0, 4.0)), freqs=low) * 0.4),
                    (0.0, straw(rng, d, 20.0) * 0.12),
                    (2.0, breath(rng, 0.55, [(0.0, "ah"), (0.55, "uh")], [(0.0, 0.0), (0.1, 1.0), (0.55, 0.0)]) * 0.1))
    return near(x, rng, 0.1)


def tr_heal(rng, kind):
    """Healing, standing still among his clones (the game plays it now and then while he heals): straw knitting back
    into him, the rot's faint hollow drone rising in him, and his breath."""
    d = 1.6
    n = S.n_of(d)
    drone = sum(S.resonator(S.noise(n, rng, "pink"), f, 40.0) * g for f, g in ((196.0, 1.0), (294.0, 0.7), (392.0, 0.3)))
    drone = norm(hollow(drone, 196.0, 0.5)) * env([(0.0, 0.0), (d * 0.5, 1.0), (d, 0.0)], d)
    knit = straw(rng, d, 500.0, lo=2500.0, pts=[(0.0, 0.0), (d * 0.6, 1.0), (d, 0.0)])
    parts = [(0.0, knit * 0.4), (0.0, pk(drone) * 0.3)]
    if kind == 1:        # a slow raspy breath drawn in
        parts.append((0.1, breath(rng, 1.2, [(0.0, "oo"), (1.2, "ih")], [(0.0, 0.0), (0.9, 1.0), (1.2, 0.0)], 700.0) * 0.4))
    else:                # a low, contented hum
        hm = scare(rng, 1.0, [(0.0, 104.0), (1.0, 96.0)], "mm", [(0.0, 0.0), (0.15, 1.0), (0.7, 0.8), (1.0, 0.0)],
                   oq=0.5, rasp=0.25, hum=True, thin=80.0, ring=150.0, ring_mix=0.4, straw_mix=0.05)
        parts.append((0.3, pk(hm) * 0.4))
    return field(S.place(d + 0.1, *parts), rng, mix=0.2, rt60=1.6)


def tr_clone_pop(rng, kind):
    """A clone bursting (at its `pop`): a puff of straw and a flutter of two or three crows."""
    puff = S.place(0.2, (0.0, pk(S.lowpass(S.burst(0.15, rng, 0.03), 900.0))),
                   (0.0, 0.5 * pk(thump(rng, 120.0, 70.0, 0.2, click=0.0))))
    if kind == 1:        # (the user: "make it a lighter sound and remove the crow sound"): a light puff of straw
        light = S.place(0.15, (0.0, pk(S.lowpass(S.burst(0.12, rng, 0.02), 1800.0))))
        return near(S.place(0.8, (0.0, pk(light) * 0.4), (0.0, straw_burst(rng, 0.6) * 0.8)), rng, 0.12)
    parts = [(0.0, pk(puff) * 0.6), (0.005, straw_burst(rng, 0.8) * 1.0),
             (0.05, flock(rng, 0.9, birds=3, caws=1, spread=0.15, fly=(0.4, 0.7)) * 0.5)]
    if kind == 2:        # a hollow pop like a cork, and the clone's last thin giggle dying away
        parts.append((0.0, pk(suck_pop(rng, 700.0, 220.0, 0.07)) * 0.5))
        parts.append((0.12, pk(ha(rng, 0.12, 520.0, 380.0, "ee", "ih", h=0.02, oq=0.55, rasp=0.2, puff=0.8)) * 0.18))
    return near(S.place(1.0, *parts), rng, 0.14)


def tr_thud(rng, kind):
    """The empty coat dropping to the ground: a soft, heavy thump of cloth and straw crunching under it."""
    parts = [(0.0, pk(thump(rng, 72.0, 44.0, 0.5, click=0.02)) * 0.9), (0.0, pk(flump(rng, 0.6, 90.0)) * 0.7),
             (0.01, straw_burst(rng, 0.6) * 0.5)]
    if kind == 2:        # the lantern on its chain clinking down with it
        parts.append((0.06, pk(S.clink(rng, 1700.0, (1.0, 1.47, 2.3, 3.1), 0.5, 0.08)) * 0.12))
        parts.append((0.06, pk(S.grains(rng, 0.2, 200.0, grain=(0.001, 0.003), lo=3000.0, hi=8000.0)) * 0.08))
    return near(limit(S.place(0.9, *parts), 0.55), rng, 0.12)


# ---------------------------------------------------------------- his scythe (the opening, arm)


def blade_ring(rng, f=1150.0, dur=1.1, decay=0.3, level=1.0):
    """The scythe's rusted blade ringing: a dull, notched ring of old iron (lower and shorter than a sword's), two
    rings a hair apart beating against each other (out of true)."""
    r = S.clink(rng, f, (1.0, 1.53, 2.41, 3.37, 4.62), dur, decay)
    r = r + 0.3 * S.clink(rng, f * 1.013, (1.0, 1.53, 2.41), dur, decay * 0.8)
    return pk(S.lowpass(r, 6500.0)) * level


def tr_arm_crows(rng, kind):
    """The opening: the crows on his hat bursting up and away to fetch his scythe (at arm's `crows`)."""
    if kind == 1:        # a burst of wings and caws spiralling up and away
        x = S.place(1.8, (0.0, flock(rng, 1.6, birds=6, caws=4, spread=0.3, fly=(0.2, 0.9)) * 0.8),
                    (0.0, flaps(rng, 1.2, rate=9.0, size=0.9, pts=[(0.0, 1.0), (1.2, 0.0)]) * 0.4))
    else:                # his rasped "kraa!" sending them, then the wings
        call = ha(rng, 0.22, 520.0, 380.0, "ah", "aw", h=0.03, oq=0.5, rasp=0.6, puff=0.8)
        x = S.place(1.9, (0.0, pk(call) * 0.5),
                    (0.15, flock(rng, 1.5, birds=6, caws=3, spread=0.3, fly=(0.2, 0.9)) * 0.75),
                    (0.15, flaps(rng, 1.1, rate=9.0, size=0.9, pts=[(0.0, 1.0), (1.1, 0.0)]) * 0.35))
    return field(x, rng, mix=0.3, rt60=2.0)


def tr_scythe_puff(rng, kind):
    """The opening: his scythe appearing among his crows in a puff of green smoke (at arm's `puff`)."""
    if kind == 1:        # a deep whoomp of smoke, a fizzing hiss, a glassy shimmer as it appears
        x = S.place(1.4, (0.0, pk(thump(rng, 95.0, 52.0, 0.45, click=0.0)) * 0.7),
                    (0.0, hiss(rng, 0.9, 1500.0, 7000.0, pts=[(0.0, 0.0), (0.05, 1.0), (0.9, 0.0)], rattle=25.0) * 0.4),
                    (0.04, pk(S.clink(rng, 2600.0, (1.0, 1.31, 1.79, 2.53), 1.2, 0.45)) * 0.18))
    elif kind == 2:      # a sharp poof, the poison fizzing and bubbling out of it
        poof = S.lowpass(S.burst(0.2, rng, 0.03), 1400.0)
        x = S.place(1.2, (0.0, pk(poof) * 0.8),
                    (0.02, hiss(rng, 1.0, 2500.0, 9000.0, pts=[(0.0, 1.0), (1.0, 0.0)], rattle=40.0) * 0.35),
                    (0.1, drips(rng, 0.8, 6) * 0.25))
    else:                # a breath of air sucked in, then the puff, and the blade's ring as it takes shape
        swell = S.whoosh(rng, 0.45, 300.0, 2600.0, [(0.0, 0.0), (0.42, 1.0), (0.45, 0.0)], width=0.6)
        x = S.place(1.6, (0.0, pk(swell) * 0.5), (0.45, pk(thump(rng, 110.0, 60.0, 0.35, click=0.0)) * 0.6),
                    (0.45, hiss(rng, 0.6, 1800.0, 7000.0, pts=[(0.0, 1.0), (0.6, 0.0)]) * 0.3),
                    (0.5, blade_ring(rng, 1200.0, 1.0, 0.35) * 0.3))
    return field(x, rng, mix=0.28, rt60=1.8)


def tr_scythe_catch(rng, kind):
    """The opening: his scythe slapping into his grip (at arm's `catch`)."""
    knock = S.place(0.3, (0.0, pk(thump(rng, 210.0, 150.0, 0.14, click=0.35)) * 0.8),
                    (0.0, pk(S.resonator(S.burst(0.12, rng, 0.006), 820.0, 14.0)) * 0.5))
    parts = [(0.0, pk(knock) * 0.8), (0.01, blade_ring(rng, 1150.0, 1.1, 0.28) * 0.45),
             (0.0, cloth(rng, 0.25, 20.0, snap=0.5, pts=[(0.0, 1.0), (0.25, 0.0)]) * 0.25)]
    if kind == 2:        # and his low, gleeful "heh-heh"
        for k, o in enumerate((0.35, 0.52)):
            parts.append((o, pk(ha(rng, 0.09, 300.0 - 20 * k, 270.0 - 20 * k, "eh", h=0.03, oq=0.55, rasp=0.45,
                                   puff=0.85)) * 0.35))
    return near(S.place(1.2, *parts), rng, 0.14)


def tr_scythe_twirl(rng, kind):
    """The opening: the scythe twirled round in his grip (at arm's `twirl`)."""
    if kind == 1:        # two big whooshes as it spins round, a soft hum of the blade
        parts = [(0.0, pk(S.whoosh(rng, 0.35, 350.0, 1700.0, [(0.0, 0.0), (0.17, 1.0), (0.35, 0.0)])) * 0.8),
                 (0.3, pk(S.whoosh(rng, 0.35, 400.0, 1900.0, [(0.0, 0.0), (0.17, 1.0), (0.35, 0.0)])) * 0.7),
                 (0.0, blade_ring(rng, 900.0, 0.9, 0.5) * 0.12)]
    elif kind == 2:      # three quick whooshes, then a clean "shing" as it stops
        parts = [(0.2 * k, pk(S.whoosh(rng, 0.24, 450.0, 2200.0, [(0.0, 0.0), (0.12, 1.0), (0.24, 0.0)],
                                       color="white")) * (0.75 - 0.1 * k)) for k in range(3)]
        parts.append((0.62, blade_ring(rng, 1250.0, 1.0, 0.32) * 0.4))
    else:                # a whirring spin, whum-whum-whum, slowing, then the ring
        whir = S.whoosh(rng, 0.8, 300.0, 1200.0, [(0.0, 0.0), (0.1, 1.0), (0.2, 0.3), (0.32, 1.0), (0.45, 0.35),
                                                   (0.58, 0.9), (0.72, 0.3), (0.8, 0.0)])
        parts = [(0.0, pk(whir) * 0.8), (0.78, blade_ring(rng, 1100.0, 1.0, 0.3) * 0.35)]
    return near(S.place(1.5, *parts), rng, 0.12)


# ---------------------------------------------------------------- round 2: the scythe, the corn, the posts, the torrent


def tr_scythe_throw(rng, kind):
    """His scythe flung out (the boomerang): a heave, then its blade whirling away, a rising whirr that slides low as
    it goes (the game plays it as he lets go)."""
    d = 1.4
    if kind == 1:        # a grunt, a long whirring spin, the rusted blade humming
        parts = [(0.0, pk(ha(rng, 0.08, 320.0, 270.0, "uh", h=0.03, oq=0.4, rasp=0.45, thin=150.0)) * 0.45),
                 (0.04, pk(S.whoosh(rng, 1.2, 300.0, 1500.0, [(0.0, 0.0), (0.12, 1.0), (0.3, 0.45), (0.46, 0.9),
                                                               (0.62, 0.4), (0.8, 0.75), (1.0, 0.3), (1.2, 0.0)])) * 0.8),
                 (0.05, blade_ring(rng, 880.0, 1.2, 0.6) * 0.14)]
    else:                # a sharp whip of air and a gleeful "heh!", the blade whistling off
        parts = [(0.0, pk(S.whoosh(rng, 0.4, 450.0, 2600.0, [(0.0, 0.0), (0.1, 1.0), (0.4, 0.0)], color="white")) * 0.8),
                 (0.08, pk(S.whoosh(rng, 1.1, 260.0, 1300.0, [(0.0, 0.0), (0.2, 1.0), (0.5, 0.5), (0.7, 0.9),
                                                               (1.1, 0.0)])) * 0.6),
                 (0.12, pk(ha(rng, 0.07, 400.0, 340.0, "eh", h=0.03, hlevel=0.5, oq=0.45, rasp=0.4)) * 0.4)]
    return near(S.place(d, *parts), rng, 0.12)


def tr_scythe_hit(rng, kind):
    """The scythe's blade cutting into something (a body, or the ground): a dull slice and a thunk, the old blade
    ringing out of true."""
    body = S.place(0.3, (0.0, pk(thump(rng, 160.0, 90.0, 0.18, click=0.3)) * 0.8),
                   (0.0, pk(S.highpass(S.burst(0.05, rng, 0.004), 2500.0)) * 0.4))
    parts = [(0.0, pk(body) * 0.8), (0.01, blade_ring(rng, 1050.0, 0.9, 0.3) * 0.35),
             (0.0, cloth(rng, 0.2, 18.0, snap=0.5, pts=[(0.0, 1.0), (0.2, 0.0)]) * 0.15)]
    if kind == 2:        # chopping into the soil: earth crumbling after it, straw
        parts.append((0.02, soil(rng, 0.5, pts=[(0.0, 1.0), (0.5, 0.0)]) * 0.45))
        parts.append((0.0, straw(rng, 0.4, 400.0, pts=[(0.0, 1.0), (0.4, 0.0)]) * 0.2))
    return near(S.place(1.0, *parts), rng, 0.1)


def tr_corn_rise(rng, kind):
    """The blighted corn bursting up out of the ground: soil breaking, a rush of dry stalks shooting up, leaves
    slapping together."""
    d = 1.3
    parts = [(0.0, pk(S.lowpass(S.burst(0.25, rng, 0.03), 800.0)) * 0.5),
             (0.0, soil(rng, 0.7, pts=[(0.0, 1.0), (0.2, 0.8), (0.7, 0.0)]) * 0.5),
             (0.03, straw_burst(rng, 0.9) * 0.8),
             (0.04, pk(S.whoosh(rng, 0.8, 200.0, 2200.0, [(0.0, 0.0), (0.4, 1.0), (0.8, 0.0)], color="white")) * 0.4),
             (0.3, cloth(rng, 0.7, 26.0, snap=0.3, pts=[(0.0, 0.0), (0.15, 1.0), (0.7, 0.0)]) * 0.35)]
    if kind == 2:        # deeper: the ground heaving, and a hollow giggle in the rows
        parts.append((0.0, pk(thump(rng, 60.0, 38.0, 0.5)) * 0.5))
        parts.append((0.5, pk(S.lowpass(ha(rng, 0.1, 260.0, 220.0, "eh", h=0.03, hlevel=0.5, oq=0.45, rasp=0.4), 1800.0)) * 0.3))
    return field(S.place(d, *parts), rng, mix=0.2, rt60=1.5)


def tr_corn_rustle(rng, kind):
    """The corn rustling as something moves through it (he stalks): dry leaves hushing and snapping, stalks bending."""
    d = 1.6
    if kind == 1:        # a long dry hush swelling and fading, a few stalks cracking
        parts = [(0.0, cloth(rng, d, 28.0, level=1.0, pts=[(0.0, 0.0), (0.5, 1.0), (1.1, 0.7), (d, 0.0)]) * 0.5),
                 (0.0, straw(rng, d, 380.0, pts=[(0.0, 0.0), (0.5, 1.0), (d, 0.0)]) * 0.3)]
        for _ in range(3):
            parts.append((float(rng.uniform(0.2, d - 0.4)), pk(S.crack(rng, 0.06)) * 0.12))
    else:                # quick darting rustles, a stop, another
        parts = []
        for st, ln in ((0.0, 0.4), (0.55, 0.3), (0.95, 0.5)):
            parts.append((st, cloth(rng, ln, 32.0, pts=[(0.0, 0.0), (ln * 0.2, 1.0), (ln, 0.0)]) * 0.45))
            parts.append((st, straw(rng, ln, 450.0, pts=[(0.0, 1.0), (ln, 0.0)]) * 0.25))
    return near(S.place(d + 0.1, *parts), rng, 0.1)


def tr_corn_wither(rng, kind):
    """The corn withering away: a dry crackling, stalks slumping and crumbling to dust, a long dry sigh."""
    d = 1.8
    parts = [(0.0, straw(rng, d, 300.0, pts=[(0.0, 0.0), (0.2, 1.0), (d, 0.0)]) * 0.4),
             (0.0, cloth(rng, d, 14.0, pts=[(0.0, 0.0), (0.3, 1.0), (d, 0.0)]) * 0.3),
             (0.1, pk(S.grains(rng, 1.3, 600.0, grain=(0.002, 0.008), lo=900.0, hi=5000.0)
                      * env([(0.0, 1.0), (1.3, 0.0)], 1.3)) * 0.35)]
    if kind == 2:        # a thin wheeze out of the rows as the last of it falls
        parts.append((0.6, wheeze(rng, 0.9, 0.35, 1400.0, squeak=0.08)))
    else:
        parts.append((0.0, hiss(rng, d, 2500.0, 9000.0, pts=[(0.0, 0.0), (0.3, 1.0), (d, 0.0)]) * 0.15))
    return near(S.place(d + 0.1, *parts), rng, 0.1)


def tr_fake_laugh(rng, kind):
    """A laugh from the wrong place (the decoy's giggle, M5): thin and a touch too high, answered by an echo of
    itself; it is meant to pull the ear."""
    n = 4 if kind == 1 else 3
    parts = []
    for i in range(n):
        f = (520.0 if kind == 1 else 440.0) - 18.0 * i
        parts.append((0.17 * i, pk(ha(rng, 0.09, f, f * 0.85, "eh" if kind == 1 else "ah", h=0.03, hlevel=0.5, oq=0.5,
                                      rasp=0.35, puff=0.8, thin=260.0)) * (0.7 - 0.08 * i)))
    x = S.place(0.17 * n + 0.3, *parts)
    if kind == 2:        # ends in a wheeze
        x = S.place(0.17 * n + 0.8, (0.0, x), (0.17 * n, wheeze(rng, 0.5, 0.3, 1500.0, squeak=0.06)))
    return field(x, rng, mix=0.35, rt60=2.0, echoes=((0.22, 0.4), (0.5, 0.2), (0.85, 0.1)))


def tr_posts_rise(rng, kind):
    """The posts rising (M6): wood groaning up out of the ground in a long row, straw and soil falling, crossbars
    knocking into place."""
    d = 2.0
    parts = [(0.0, soil(rng, 1.2, pts=[(0.0, 0.0), (0.1, 1.0), (1.2, 0.0)]) * 0.5),
             (0.0, pk(thump(rng, 62.0, 40.0, 0.5)) * 0.5),
             (0.05, wood_creak(rng, 1.4, rate=((0.0, 6.0), (1.0, 11.0)),
                               pts=[(0.0, 0.0), (0.2, 1.0), (1.0, 0.8), (1.4, 0.0)]) * 0.5),
             (0.0, straw(rng, 1.5, 260.0, pts=[(0.0, 0.0), (0.3, 1.0), (1.5, 0.0)]) * 0.25)]
    for k in range(4):
        parts.append((0.5 + 0.28 * k + float(rng.uniform(0.0, 0.05)),
                      pk(S.knock(rng, freqs=(240, 620, 1300), qs=(6, 8, 10), gains=(1.0, 0.5, 0.2), dur=0.18,
                                 decay=0.05)) * 0.35))
    if kind == 2:        # a whistle of wind through the crossbars, and a giggle somewhere along them
        parts.append((0.2, sweep(rng, 1.6, [(0.0, 300.0), (0.8, 520.0), (1.6, 340.0)],
                                 [(0.0, 0.0), (0.6, 1.0), (1.6, 0.0)]) * 0.15))
        parts.append((1.3, pk(ha(rng, 0.09, 420.0, 340.0, "eh", h=0.03, hlevel=0.5, oq=0.5, rasp=0.4)) * 0.3))
    return field(S.place(d + 0.2, *parts), rng, mix=0.25, rt60=1.8)


def tr_torrent(rng, kind):
    """The crow torrent (M9): hundreds of wings and caws pouring out of his coat in one long roar."""
    d = 2.6
    if kind == 1:        # an enormous flock bursting out, the wings thundering, a hundred caws
        x = S.place(d, (0.0, flock(rng, 2.4, birds=22, caws=14, spread=0.7, fly=(0.2, 1.8)) * 0.85),
                    (0.0, flaps(rng, 2.3, rate=12.0, size=1.4, pts=[(0.0, 0.2), (0.4, 1.0), (1.6, 0.8), (2.3, 0.0)]) * 0.5),
                    (0.0, pk(S.whoosh(rng, 2.2, 160.0, 1400.0, [(0.0, 0.0), (0.5, 1.0), (1.6, 0.8), (2.2, 0.0)])) * 0.3))
    else:                # his rasped scream first, the flock tearing out after it
        call = scare(rng, 0.6, [(0.0, 340.0), (0.1, 520.0), (0.6, 360.0)], [(0.0, "ae"), (0.2, "ah"), (0.6, "aw")],
                     [(0.0, 0.0), (0.02, 1.0), (0.4, 0.9), (0.6, 0.0)], oq=0.3, rasp=0.55, jitter=0.04, shimmer=0.25,
                     scale=1.12, straw_mix=0.1, thin=300.0)
        x = S.place(d, (0.0, pk(drive(call, 1.8)) * 0.5),
                    (0.2, flock(rng, 2.2, birds=20, caws=12, spread=0.6, fly=(0.2, 1.6)) * 0.85),
                    (0.2, flaps(rng, 2.0, rate=12.0, size=1.4, pts=[(0.0, 0.3), (0.4, 1.0), (2.0, 0.0)]) * 0.45))
    return field(limit(x, 0.55), rng, mix=0.3, rt60=2.2)


def tr_last_laugh_split(rng, kind):
    """The Last Laugh (M11): he shatters into seven copies: a crack of straw and wind, a mad burst of laughter
    in seven voices overlapping, then silence."""
    d = 2.2
    parts = [(0.0, pk(thump(rng, 90.0, 50.0, 0.5, click=0.1)) * 0.7),
             (0.0, straw_burst(rng, 1.0) * 0.9),
             (0.0, pk(S.whoosh(rng, 0.8, 300.0, 3000.0, [(0.0, 0.0), (0.2, 1.0), (0.8, 0.0)], color="white")) * 0.4)]
    for k in range(7):
        f0 = float(rng.uniform(300.0, 560.0))
        syl = []
        for j in range(3 if kind == 1 else 4):
            syl.append((0.13 * j, pk(ha(rng, 0.08, f0 - 10 * j, f0 * 0.82 - 10 * j, "ah" if k % 2 else "eh", h=0.03,
                                       hlevel=0.45, oq=0.45, rasp=0.4)) * 0.45))
        parts.append((0.15 + float(rng.uniform(0.0, 0.5)), S.place(0.7, *syl)))
    if kind == 2:        # the coat's crows bursting out of it with the split
        parts.append((0.05, flock(rng, 1.4, birds=8, caws=4, spread=0.4, fly=(0.2, 1.0)) * 0.6))
    return field(limit(S.place(d, *parts), 0.55), rng, mix=0.3, rt60=2.0)


# ---------------------------------------------------------------- the Plague Crow


def crow_near(x, rng):
    """Dry: a crow's caw has no echo or room round it (kept as a hook; nothing is added)."""
    return x


def cr_ambient(rng, kind):
    """A plain crow's call, one at a time (the user, November 29, 2026: "regular caw noises, don't make him repeat it
    multiple times: 1 caw from 1, then the kah-kah, just that, no longer caw for 2, then the throaty rattle as its own
    3")."""
    if kind == 1:        # one "caw"
        x = S.place(0.5, (0.0, pk(crow_caw(rng, 0.32, [(0.0, 620.0), (0.05, 645.0), (0.32, 520.0)], rough=0.55))))
    elif kind == 2:      # "kah-kah": two quick caws
        x = S.place(0.7, (0.0, pk(crow_caw(rng, 0.2, [(0.0, 680.0), (0.04, 700.0), (0.2, 580.0)], rough=0.6))),
                    (0.38, pk(crow_caw(rng, 0.21, [(0.0, 660.0), (0.04, 690.0), (0.21, 560.0)], rough=0.6)) * 0.95))
    else:                # its soft throaty rattle on its own
        x = S.place(0.6, (0.0, pk(crow_croak(rng, 0.45, 125.0, 24.0))))
    return crow_near(x, rng)


def cr_hurt(rng, kind):
    """One short, choked, higher "kah!"."""
    if kind == 1:        # "kah!", feathers ruffling
        x = S.place(0.45, (0.0, pk(crow_caw(rng, 0.17, [(0.0, 860.0), (0.03, 900.0), (0.17, 720.0)], rough=0.6,
                                            k=1.0, form=(960.0, 1800.0, 2800.0)))),
                    (0.04, pk(flaps(rng, 0.2, 14.0, 0.8)) * 0.18))
    else:                # a choked "kkah!": the caw catches in its throat (a quick gap), then breaks off
        v = crow_voice(rng, 0.22, [(0.0, 780.0), (0.05, 920.0), (0.22, 740.0)], rough=0.7, doubling=0.45,
                       form=(960.0, 1800.0, 2800.0),
                       env_pts=[(0.0, 0.0), (0.008, 1.0), (0.07, 0.9), (0.085, 0.12), (0.105, 0.95), (0.16, 0.7),
                                (0.19, 0.2), (0.22, 0.0)])
        c = crow_k(rng) * np.abs(v).max() * 0.9
        x = S.place(0.45, (0.0, c), (0.014, pk(v)), (0.05, pk(flaps(rng, 0.2, 13.0, 0.8)) * 0.15))
    return crow_near(x, rng)


def cr_death(rng, kind):
    if kind == 1:        # a caw that breaks (its pitch cracks down), trailing off into a croak, a flutter, a thump
        caw1 = pk(crow_caw(rng, 0.42, [(0.0, 640.0), (0.05, 660.0), (0.26, 540.0), (0.31, 400.0), (0.42, 250.0)],
                           rough=0.8, doubling=0.5, noise=0.4,
                           env_pts=[(0.0, 0.0), (0.008, 1.0), (0.2, 0.95), (0.3, 0.6), (0.42, 0.0)]))
        x = S.place(1.2, (0.0, caw1),
                    (0.36, pk(crow_croak(rng, 0.38, 135.0, 17.0, form=(640.0, 1150.0, 2100.0))) * 0.5),
                    (0.3, pk(flaps(rng, 0.35, 12.0, 0.8, pts=[(0.0, 1.0), (0.35, 0.2)])) * 0.2),
                    (0.8, pk(thump(rng, 160.0, 100.0, 0.15, click=0.1)) * 0.3))
    else:                # a weak, fading "kaah... kah", then a wet croak, a flop
        x = S.place(1.2, (0.0, pk(crow_caw(rng, 0.28, [(0.0, 600.0), (0.04, 620.0), (0.28, 470.0)], rough=0.7))),
                    (0.4, pk(crow_caw(rng, 0.2, [(0.0, 500.0), (0.2, 330.0)], rough=0.85, doubling=0.55, noise=0.45,
                                      k=0.4)) * 0.5),
                    (0.7, pk(crow_croak(rng, 0.3, 110.0, 14.0, form=(620.0, 1100.0, 2000.0))) * 0.3),
                    (0.85, pk(thump(rng, 150.0, 90.0, 0.15, click=0.05)) * 0.28),
                    (0.85, pk(flaps(rng, 0.15, 10.0, 0.7)) * 0.12))
    return crow_near(x, rng)


def cr_flap(rng, kind):
    """One wingbeat (the user: "for flapping just 1 wing beat")."""
    return near(S.place(0.3, (0.0, pk(wingbeat(rng, 1.0)))), rng, 0.08)


def cr_takeoff(rng, kind):
    """A crouch and a spring (its claws scraping), then three big wingbeats (the user: "just have 3 wing beats")."""
    parts = [(0.0, pk(S.grains(rng, 0.08, 300.0, grain=(0.002, 0.008), lo=800.0, hi=4000.0)) * 0.3)]
    at = 0.06
    for i in range(3):
        parts.append((at, pk(wingbeat(rng, 1.05)) * (1.0 - 0.08 * i)))
        at += 0.14
    return near(S.place(0.6, *parts), rng, 0.1)


def cr_dive(rng, kind):
    """Diving at its prey: a long, harsh, rising caw as it swoops, the wind rising past it."""
    d = 0.7
    wind = sweep(rng, d, [(0.0, 300.0), (d, 2500.0)], [(0.0, 0.0), (d * 0.8, 1.0), (d, 0.3)], color="white")
    if kind == 1:        # "kaaaAAAW": one long caw rising
        cry = crow_caw(rng, d, [(0.0, 520.0), (0.2, 600.0), (0.5, 740.0), (d, 800.0)], rough=0.75, doubling=0.35,
                       noise=0.35, env_pts=[(0.0, 0.0), (0.01, 0.8), (0.3, 1.0), (0.55, 1.0), (0.65, 0.55), (d, 0.0)])
    else:                # a short caw and straight into a longer, higher, rising one: "kah-KAAAAW"
        cry = S.place(d, (0.0, pk(crow_caw(rng, 0.2, [(0.0, 600.0), (0.2, 560.0)], rough=0.6))),
                      (0.26, pk(crow_caw(rng, 0.44, [(0.0, 600.0), (0.2, 720.0), (0.44, 860.0)], rough=0.8,
                                         doubling=0.35, noise=0.35, k=0.5,
                                         env_pts=[(0.0, 0.0), (0.01, 0.9), (0.25, 1.0), (0.36, 0.7), (0.44, 0.0)]))))
    x = S.place(d + 0.1, (0.0, pk(cry)), (0.0, pk(wind) * 0.25))
    return crow_near(x, rng)


def cr_peck(rng, kind):
    """Its beak striking: a hard tap and the thwack of what it hits."""
    tap = lambda: pk(S.knock(rng, freqs=(1900, 3400, 5200), qs=(10, 12, 14), gains=(1.0, 0.6, 0.4), dur=0.12,  # noqa
                             decay=0.02))
    parts = [(0.0, tap()), (0.0, pk(thump(rng, 220.0, 140.0, 0.1, click=0.3)) * 0.4)]
    if kind == 2:        # two quick stabs and a little grunt
        parts += [(0.07, tap() * 0.8), (0.07, pk(thump(rng, 200.0, 130.0, 0.1, click=0.3)) * 0.35),
                  (0.12, pk(crow_croak(rng, 0.12, 130.0, 26.0)) * 0.3)]
    return near(limit(S.place(0.3, *parts), 0.45), rng, 0.08)     # (the tap's first instant squeezed: a firmer peck)


# ---------------------------------------------------------------- the events


class Event:
    """
    One sound event, `entity.<mob>.<name>`: its versions (each a file; the event plays its `picks`, or all of them at
    random while nothing is picked; each is also its own event, `<event>.v<n>`), its subtitle, the heading it's listed
    under and what it is. `volume` and `reach` (the attenuation distance in blocks, Minecraft's default 16) go into
    sounds.json; `timed` says which animation it's timed with, if any (played at that animation's start).
    """

    def __init__(self, mob, name, maker, versions, subtitle, group, label, volume=1.0, reach=16, picks=(), timed=None, peak=0.89):
        self.peak = peak          # the loudest sample of its files (Vorbis overshoots a hair on decoding)
        self.mob, self.name, self.subtitle, self.group, self.label = mob, name, subtitle, group, label
        self.volume, self.reach, self.picks, self.timed = volume, reach, tuple(picks), timed
        self.files = [(f"{name}_{i}" if len(versions) > 1 else name, (lambda r, m=maker, k=i: m(r, k)), what)
                      for i, what in enumerate(versions, start=1)]
        self.numbers = list(range(1, len(self.files) + 1))   # each file's version number (kept when others are dropped)

    def name_of(self, number):
        """The file of version `number`."""
        return self.files[self.numbers.index(number)][0]

    def keep_picks(self):
        """Drops every version that isn't picked; the kept ones keep their numbers and file names."""
        kept = [(n, f) for n, f in zip(self.numbers, self.files) if n in self.picks]
        self.numbers, self.files = [n for n, _f in kept], [f for _n, f in kept]

    @property
    def event(self):
        return f"entity.{self.mob}.{self.name}"

    @property
    def subtitle_key(self):
        return f"subtitles.dross.{self.mob}.{self.name}"

    @property
    def folder(self):
        return self.mob

    @property
    def playing(self):
        return self.picks or tuple(self.numbers)


VOICE, MOVES, FIELD, CROWS = ("Lord of the Flock: his voice", "Lord of the Flock: his moves",
                              "Lord of the Flock: the field of scarecrows", "The Plague Crow")
SCYTHE = "Lord of the Flock: his scythe (the opening)"
# His big voice carries far over the field (sounds.json's attenuation distance, blocks; Minecraft's default is 16).
FAR = 48

EVENTS = [
    Event(BOSS, "laugh", tr_laugh, ("the rising cackle: giggles building into a trilling shriek, dying off in wheezes",
                                    "the mocking heh: slow, deep, hollow heh... heh... heh..., a long hehhhh into a creak",
                                    "the manic stutter: rapid bursts catching in his throat, running away into a shaking eeee",
                                    "the whisper-scream: a breathy whispered giggle, a sharp breath in, then a harsh scream"),
          "Lord of the Flock laughs", VOICE, "His laugh: 4 starts the fight, 1 begins stage 2, 3 begins stage 3 (the "
          "user's picks; the game plays each where it belongs: laugh.v4, .v1, .v3)", reach=FAR, picks=(1, 3, 4)),
    Event(BOSS, "ambient", tr_ambient, ("a dry, rasping breath in and out",
                                        "straw rustling as his coat settles, the pole creaking, a crow muttering",
                                        "a low giggle to himself: hm-hm-hm, hh-heh"),
          "Lord of the Flock rasps", VOICE, "Idle", picks=(1, 2)),   # (no giggle: he laughs only at his stages, the user, December 17, 2026)
    Event(BOSS, "wake", tr_wake, ("a breath as his eyes light, his crows bursting up, hhhaaAH into a cackle",
                                  "a low chuckle waking in his throat, his crows bursting up, ha-ha-HAAA"),
          "Lord of the Flock wakes", VOICE, "Waking (timed with his wake: play it at its start)", reach=FAR,
          timed="wake", picks=(1,)),
    Event(BOSS, "hurt", tr_hurt, ("ahk!: a choked, raspy yelp, straw crackling out of him",
                                  "a hiss through his teeth, then a strangled giggle",
                                  "a high cracked squeal, cut short"),
          "Lord of the Flock hurts", VOICE, "Hurt", picks=(1, 3)),
    Event(BOSS, "shriek", tr_shriek, ("EEEYAAAAH!: rising and piercing, his crows cawing in alarm",
                                      "a snarling hiss tearing open into a deep, ragged AAAAGH!"),
          "Lord of the Flock shrieks", VOICE, "The real one found among his clones", reach=FAR, picks=(1,)),
    Event(BOSS, "death", tr_death, ("a long shriek dissolving into a storm of cawing crows, the empty coat's thud, the hat",
                                    "a shriek breaking into a last strangled laugh, the crows scattering, the thud, the hat"),
          "Lord of the Flock dies", VOICE, "Death (timed with his death: play it at its start; the thud is in it)",
          reach=FAR, timed="death", picks=(1,)),
    Event(BOSS, "swipe", tr_swipe, ("the sleeve swishing, misty fingers raking the air, a dry rasp of breath",
                                    "a sharp whip of cloth, a misty hiss trailing it, a snort of a giggle"),
          "Lord of the Flock rakes", MOVES, "Swipe: one rake (play it at each blow)", picks=(1, 2)),
    Event(BOSS, "glide", tr_glide, ("his coat fluttering, a soft wind", "faster, the wind louder, crows' feathers ruffling"),
          "Coat flutters", MOVES, "Gliding", volume=0.5, picks=(1,)),
    Event(BOSS, "dash", tr_dash, ("air tearing past, his coat whipping, his crows clutching on",
                                  "heavier and lower, the cloth rattling, a short hah!"),
          "Lord of the Flock lunges", MOVES, "The dash", picks=(1, 2)),
    Event(BOSS, "send_crows", tr_send_crows, ("his rasped crow's call, KRAAAW!, then the burst of wings and caws",
                                              "a hiss, a cackling ha-HAAA!, then the burst of wings and caws"),
          "Lord of the Flock sends his crows", MOVES, "Send the crows (timed with send_crows: play it at its start)",
          timed="send_crows", picks=(2,)),
    Event(BOSS, "lob_pull", tr_lob_pull, ("his sleeve rustling into his coat, a wet suck as the gourd comes free, drips",
                                          "wetter: a long sticky stretch, strands snapping, a gurgle"),
          "Gourd pulled out", MOVES, "Rotten pumpkin: the pull (play it at the lob's reach; the suck lands at gourd)",
          timed="lob", picks=(2,)),
    Event(BOSS, "lob_throw", tr_lob_throw, ("the swing, a grunt (hup), the gourd tumbling away",
                                            "the swing, a giggle after it (heh-heh), the gourd tumbling away"),
          "Gourd thrown", MOVES, "Rotten pumpkin: the throw (play it at the release)", picks=(1,)),
    Event(BOSS, "gourd_burst", tr_gourd_burst, ("a wet splat and spatter, the poison hissing out",
                                                "its rotten rind cracking louder, a longer bubbling fizz"),
          "Rotten gourd bursts", MOVES, "Rotten pumpkin: bursting where it lands", picks=(2,)),
    Event(BOSS, "sink", tr_sink, ("the earth parting and closing, straw rustling, a muffled thump",
                                  "the same, a low giggle going down with him"),
          "Lord of the Flock sinks", FIELD, "Sinking into the ground (play it at sink's start)", timed="sink",
          picks=(1,)),
    Event(BOSS, "rise", tr_rise, ("the earth breaking open, straw bursting, his coat unfurling with a flap",
                                  "deeper: the ground heaving, a breath drawn in as he comes up"),
          "Scarecrow rises", FIELD, "Rising out of the ground (him and his clones)", picks=(1,)),
    Event(BOSS, "rest", tr_rest, ("a slow creak of the pole, straw settling",
                                  "two creaks as he sways there and back, a faint breath"),
          "Pole creaks", FIELD, "The scarecrow's rest (his 3 s rest loop)", volume=0.6, picks=(1,)),
    Event(BOSS, "heal", tr_heal, ("straw knitting back into him, a hollow drone, a slow raspy breath in",
                                  "straw knitting, the drone, a low contented hum"),
          "Lord of the Flock mends", FIELD, "Healing (now and then while he heals)", volume=0.6, picks=(1,)),
    Event(BOSS, "clone_pop", tr_clone_pop, ("a puff of straw and a flutter of crows",
                                            "a hollow pop, straw, crows, the clone's thin giggle dying"),
          "Scarecrow bursts", FIELD, "A clone popping (at its pop)", picks=(1,)),
    Event(BOSS, "thud", tr_thud, ("a soft, heavy thump of cloth, straw crunching",
                                  "the same, the lantern on its chain clinking"),
          "Empty coat drops", FIELD, "The empty coat dropping (already in the death; for any other drop)", picks=(2,)),
    Event(BOSS, "arm_crows", tr_arm_crows, ("a burst of wings and caws spiralling up and away",
                                            "his rasped kraa! sending them, then the wings"),
          "Crows fly off", SCYTHE, "His crows flying off to fetch his scythe (at arm's crows)", picks=(1,)),
    Event(BOSS, "scythe_puff", tr_scythe_puff, ("a deep whoomp of smoke, a fizzing hiss, a glassy shimmer",
                                                "a sharp poof, the poison fizzing and bubbling out",
                                                "a breath of air sucked in, the puff, the blade's ring"),
          "Scythe appears", SCYTHE, "His scythe appearing in a puff of green smoke (at arm's puff)", picks=(2,)),
    Event(BOSS, "scythe_catch", tr_scythe_catch, ("the snath slapping into his grip, the rusted blade ringing",
                                                  "the same, and his low gleeful heh-heh"),
          "Scythe caught", SCYTHE, "Catching his scythe (at arm's catch)", picks=(2,)),
    Event(BOSS, "scythe_twirl", tr_scythe_twirl, ("two big whooshes as it spins round, a soft hum of the blade",
                                                  "three quick whooshes, then a clean shing as it stops",
                                                  "a whirring spin, whum-whum-whum, slowing, then the ring"),
          "Scythe twirls", SCYTHE, "Twirling his scythe (at arm's twirl)", picks=(1,)),
    Event(BOSS, "scythe_throw", tr_scythe_throw, ("a heave, the blade whirling away, a long humming spin",
                                                  "a whip of air, a gleeful heh!, the blade whistling off"),
          "Scythe whirls", MOVES, "Throwing his scythe (the boomerang)", picks=(1,)),
    Event(BOSS, "scythe_hit", tr_scythe_hit, ("a dull slice and thunk, the old blade ringing",
                                              "the same biting into soil, earth crumbling"),
          "Scythe cuts", MOVES, "His scythe hitting something", picks=(1,)),
    Event(BOSS, "corn_rise", tr_corn_rise, ("soil breaking, a rush of dry stalks, leaves slapping together",
                                            "deeper, the ground heaving, a hollow giggle in the rows"),
          "Corn bursts up", MOVES, "The blighted corn rising", picks=(2,)),
    Event(BOSS, "corn_rustle", tr_corn_rustle, ("a long dry hush swelling and fading, stalks cracking",
                                                "quick darting rustles, a stop, another"),
          "Corn rustles", MOVES, "Something stalking through the corn", picks=(1,)),
    Event(BOSS, "corn_wither", tr_corn_wither, ("dry crackling, stalks crumbling to dust, a sigh",
                                                "the same, a thin wheeze as the last falls"),
          "Corn withers", MOVES, "The corn withering away", picks=(1,)),
    Event(BOSS, "fake_laugh", tr_fake_laugh, ("a thin, too-high giggle answered by echoes",
                                              "lower, ending in a wheeze"),
          "Giggle", MOVES, "The decoy's laugh (the fake laugh)", picks=(1, 2)),
    Event(BOSS, "posts_rise", tr_posts_rise, ("wood groaning up out of the ground, soil falling, crossbars knocking",
                                              "the same, wind whistling through them and a giggle"),
          "Posts creak up", MOVES, "The scarecrow posts rising", picks=(2,)),
    Event(BOSS, "torrent", tr_torrent, ("an enormous flock bursting out in a roar of wings and caws",
                                        "his rasped scream first, the flock tearing out after it"),
          "Crows pour out", MOVES, "The crow torrent", picks=(2,)),
    Event(BOSS, "last_laugh_split", tr_last_laugh_split, ("a crack of straw and wind, seven voices cackling at once",
                                                         "the same, his crows bursting out with it"),
          "Lord of the Flock splits", MOVES, "The Last Laugh: splitting into seven", picks=(1,)),
    Event(CROW, "ambient", cr_ambient, ("one caw", "kah-kah", "its soft throaty rattle"),
          "Plague Crow caws", CROWS, "Idle (caws)", peak=0.85, picks=(1, 2, 3)),
    Event(CROW, "hurt", cr_hurt, ("one short, higher kah!", "a choked kkah!, the caw catching in its throat"),
          "Plague Crow squawks", CROWS, "Hurt", peak=0.85, picks=(1, 2)),
    Event(CROW, "death", cr_death, ("a caw that breaks, trailing off into a croak, a flutter, the thump",
                                    "a weak kaah... kah, a croak, a flop"),
          "Plague Crow dies", CROWS, "Death", peak=0.85, picks=(1,)),
    Event(CROW, "flap", cr_flap, ("one wingbeat",), "Wings flap", CROWS, "Flapping", volume=0.7),
    Event(CROW, "takeoff", cr_takeoff, ("a spring and three big wingbeats",),
          "Plague Crow takes off", CROWS, "Taking off"),
    Event(CROW, "peck", cr_peck, ("a hard beak tap and its thwack", "two quick stabs and a little grunt"),
          "Plague Crow pecks", CROWS, "A peck", picks=(1,)),
]

# Only the picked versions are kept (the user, December 19, 2026, picking round 2's nine: the scythe's throw 1 and hit
# 1, the corn rising 2, rustling 1 and withering 1, the fake laugh 1 and 2, the posts 2, the torrent 2, the Last Laugh's
# split 1): the others are gone from the mod, the showcase and the page (about 0.75 MB of the jar). A kept version keeps
# its number and its file's name (the laughs are still laugh.v4, .v1, .v3), so nothing that plays one changes. An event
# with no picks (made in one version) keeps it.
for _ev in EVENTS:
    if _ev.picks:
        _ev.keep_picks()


# ---------------------------------------------------------------- writing


_hashes = {}


def render(ev, name, maker):
    rng = np.random.default_rng(zlib.crc32(f"{ev.folder}/{name}".encode()))
    x = S.finish(maker(rng), peak=ev.peak)
    path = os.path.join(SOUND_DIR, ev.folder, name + ".ogg")
    key = f"{ev.folder}/{name}"
    digest = hashlib.sha1(x.astype(np.float32).tobytes()).hexdigest()
    if not (os.path.exists(path) and _hashes.get(key) == digest):
        soundfile.write(path, x.astype(np.float32), SR, format="OGG", subtype="VORBIS")
        _hashes[key] = digest
    return x


def _no_duplicates(pairs):
    """For json.loads: a key twice is an error (Minecraft drops a sounds.json with one, and every Dross sound goes
    silent)."""
    seen = {}
    for k, v in pairs:
        if k in seen:
            raise ValueError(f"duplicate key {k}")
        seen[k] = v
    return seen


OURS = ("entity.trickster.", "entity.plague_crow.")
OUR_SUBTITLES = ("subtitles.dross.trickster.", "subtitles.dross.plague_crow.")


def _newline(raw):
    return b"\r\n" if b"\r\n" in raw else b"\n"


def sound_line(ev, name):
    extra = (f', "volume": {ev.volume}' if ev.volume != 1.0 else "") + \
            (f', "attenuation_distance": {ev.reach}' if ev.reach != 16 else "")
    return f'      {{"name": "dross:{ev.folder}/{name}"{extra}}}'


def entry(event, subtitle_key, lines):
    return f'  "{event}": {{\n    "subtitle": "{subtitle_key}",\n    "sounds": [\n' + ",\n".join(lines) + "\n    ]\n  }"


def write_sounds_json():
    """Adds (or replaces) this tool's events in sounds.json, keeping every other entry exactly as it was and the
    file's own line endings; refuses to write a key twice."""
    with open(SOUNDS_JSON, "rb") as f:
        raw = f.read()
    nl = _newline(raw)
    text = raw.decode("utf-8").replace("\r\n", "\n")
    data = json.loads(text, object_pairs_hook=_no_duplicates)
    lines = text.rstrip().rstrip("}").rstrip().split("\n")
    keep, skipping, depth = [], False, 0
    for line in lines:
        stripped = line.strip()
        if not skipping and depth == 0 and any(stripped.startswith('"' + o) for o in OURS):
            skipping = True
        if skipping:
            depth += line.count("{") - line.count("}")
            if depth <= 0 and line.count("}") > 0:
                skipping, depth = False, 0
            continue
        keep.append(line)
    body = "\n".join(keep).rstrip().rstrip(",")
    entries = []
    for ev in EVENTS:
        entries.append(entry(ev.event, ev.subtitle_key, [sound_line(ev, ev.name_of(i)) for i in ev.playing]))
        for i, (name, _m, _l) in zip(ev.numbers, ev.files):
            entries.append(entry(f"{ev.event}.v{i}", ev.subtitle_key, [sound_line(ev, name)]))
    out = body + ",\n" + ",\n".join(entries) + "\n}\n"
    parsed = json.loads(out, object_pairs_hook=_no_duplicates)
    old = {k for k in data if not k.startswith(OURS)}
    assert old <= set(parsed), "lost an entry"
    assert all(parsed[k] == data[k] for k in old), "changed an entry"
    with open(SOUNDS_JSON, "wb") as f:
        f.write(out.replace("\n", nl.decode()).encode("utf-8"))
    return len(parsed) - len(old)


def write_lang():
    """
    Adds the subtitles. Another agent may be adding keys at the same time, so the file is read just before it's
    written (never from an older copy), only this tool's own keys (subtitles.dross.trickster.* / .plague_crow.*) are
    touched (a stale one of them removed), every other line stays byte for byte, with the file's own line endings; and
    if nothing would change, it isn't written at all.
    """
    want = {}
    for ev in EVENTS:
        want.setdefault(ev.subtitle_key, ev.subtitle)
    with open(LANG, "rb") as f:
        raw = f.read()
    nl = _newline(raw)
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=_no_duplicates)
    if {k: v for k, v in data.items() if k.startswith(OUR_SUBTITLES)} == want:
        return len(want)
    lines = raw.rstrip().split(nl)
    assert lines[-1].strip() == b"}", "the lang file doesn't end in }"
    body = [ln.rstrip() for ln in lines[1:-1]
            if ln.strip() and not any(ln.strip().startswith(b'"' + p.encode()) for p in OUR_SUBTITLES)]
    body = [ln if ln.endswith(b",") else ln + b"," for ln in body]
    added = [f"  {json.dumps(k)}: {json.dumps(v)}".encode("utf-8") for k, v in want.items()]
    body += [a + b"," for a in added[:-1]] + [added[-1]]
    out = lines[0] + nl + nl.join(body) + nl + b"}" + nl
    parsed = json.loads(out.decode("utf-8"), object_pairs_hook=_no_duplicates)
    assert {k: v for k, v in data.items() if not k.startswith(OUR_SUBTITLES)}.items() <= parsed.items(), "lost a key"
    with open(LANG, "rb") as f:
        if f.read() != raw:
            raise RuntimeError("en_us.json changed while the subtitles were being added: run the tool again")
    with open(LANG, "wb") as f:
        f.write(out)
    return len(want)


def java_name(ev):
    return ("TRICKSTER_" if ev.mob == BOSS else "CROW_") + ev.name.upper()


def write_java():
    rows, consts = [], []
    for ev in EVENTS:
        plays = [f"{ev.event}.v{i}" for i in ev.numbers]
        files = [f"sounds/{ev.folder}/{n}.ogg" for n, _m, _l in ev.files]
        rows.append(f'            new Sound({json.dumps(ev.group)}, {json.dumps(ev.event)}, {json.dumps(ev.label)},\n'
                    f'                    List.of({", ".join(json.dumps(p) for p in plays)}),\n'
                    f'                    List.of({", ".join(str(i) for i in ev.numbers)}),\n'
                    f'                    List.of({", ".join(json.dumps(lab) for _n, _m, lab in ev.files)}),\n'
                    f'                    List.of({", ".join(json.dumps(f) for f in files)}),\n'
                    f'                    List.of({", ".join(str(i) for i in ev.picks)}))')
        consts.append(f'    public static final String {java_name(ev)} = {json.dumps(ev.event)};')
    src = f"""package com.reg21meme.dross.boss.trickster;

import java.util.List;

/**
 * Every sound of the Lord of the Flock and his Plague Crows, written by {{@code tools/trickster/sounds.py}} (generated:
 * don't edit by hand; change the sounds there and run it again). All of them are original, synthesized by that tool:
 * his voice a dry, raspy, hollow scarecrow's with straw crackling in it, thrown back off a field at night; the crows'
 * harsh nasal caws. {{@code ModSounds.TRICKSTER_SOUNDS}} registers every event (by its id, {{@link #ALL}}); the fight
 * looks them up by name; {{@code /dross showcase boss_sounds trickster}} lists them with a button for each version.
 *
 * <p>Timed sounds, played at their animation's start ({{@code TricksterAnims}}' moments, read when they were made): the
 * death (its shriek at {{@code scream}}, the crows at {{@code scatter}}, the empty coat's thud at {{@code thud}} and the hat
 * at {{@code hat}}: don't play {{@link #TRICKSTER_THUD}} as well), the wake (the crows at {{@code crows}}, the pole letting
 * go at {{@code free}}), send_crows (the burst at {{@code crows}}), sink (the thump at {{@code gone}}); the lob's pull is
 * played at its {{@code reach}} (the suck lands at {{@code gourd}}), its throw at {{@code release}}; a swipe sound is one
 * rake (play it at each blow).
 */
public final class TricksterSounds
{{
    /**
     * One sound event and its versions.
     *
     * @param group    the heading it's listed under
     * @param event    its id ({{@code dross:<event>}}; played, it picks one of the picked versions at random, all of them
     *                 while nothing is picked)
     * @param label    what it is
     * @param plays    each version on its own (its event id, {{@code <event>.v<n>}}), so a button can play just it
     * @param numbers  each version's number, in the same order (the versions that weren't picked are gone, so the
     *                 kept ones may not run 1, 2, 3)
     * @param versions what each version is, in the same order
     * @param files    each version's file in the mod ({{@code assets/dross/...}})
     * @param picked   the versions the user picked (numbered from 1), empty if they haven't yet
     */
    public record Sound(String group, String event, String label, List<String> plays, List<Integer> numbers,
                        List<String> versions, List<String> files, List<Integer> picked)
    {{
    }}

    /** The prefix of the boss's events ({{@code entity.trickster.<name>}}). */
    public static final String BOSS = "entity.trickster.";
    /** The prefix of the Plague Crow's events ({{@code entity.plague_crow.<name>}}). */
    public static final String CROW = "entity.plague_crow.";

{chr(10).join(consts)}

    public static final List<Sound> ALL = List.of(
{",\n".join(rows)});

    /** One of the boss's sound events ({{@code entity.trickster.<name>}}). */
    public static String boss(String name)
    {{
        return BOSS + name;
    }}

    /** One of the Plague Crow's sound events ({{@code entity.plague_crow.<name>}}). */
    public static String crow(String name)
    {{
        return CROW + name;
    }}

    private TricksterSounds() {{}}
}}
"""
    with open(JAVA, "w", encoding="utf-8", newline="\n") as f:
        f.write(src)


# ---------------------------------------------------------------- listen-proxy checks


def syllables(x):
    """When a laugh's syllables land: peaks of its loudness (25 ms windows, every 10 ms) within 18 dB of its loudest,
    each standing out of the dip before it by 3 dB or more (so a raspy voice's spiky pulses and the echoes' ripples
    don't count as syllables)."""
    k, hop = S.n_of(0.025), S.n_of(0.01)
    e = np.sqrt(np.convolve(x ** 2, np.ones(k) / k, mode="same"))[::hop]
    e = e / (np.max(e) + 1e-12)
    keep, dip = [], 1.0
    for i in range(1, len(e) - 1):
        dip = min(dip, e[i])
        if e[i] > 0.125 and e[i] >= e[i - 1] and e[i] > e[i + 1]:
            if not keep or dip < 0.7 * e[i]:
                keep.append(i)
                dip = e[i]
            elif e[i] > e[keep[-1]]:
                keep[-1] = i
                dip = e[i]
    return [p * 0.01 for p in keep]


def pitch_over_time(x, step=0.25, lo=70.0, hi=1200.0):
    """Its pitch (Hz) every `step` s where it's voiced (autocorrelation, 40 ms windows), else 0."""
    size = S.n_of(0.04)
    out = []
    for s in np.arange(0.0, len(x) / SR - 0.05, step):
        i = S.n_of(s)
        fr = x[i:i + size] * np.hanning(size)
        if np.sqrt(np.mean(fr ** 2)) < 0.01:
            out.append(0.0)
            continue
        ac = np.correlate(fr, fr, "full")[size - 1:]
        ac = ac / (ac[0] + 1e-12)
        a, b = int(SR / hi), int(SR / lo)
        j = a + int(np.argmax(ac[a:b]))
        out.append(SR / j if ac[j] > 0.5 else 0.0)
    return out


def measure(x):
    rms = math.sqrt(float(np.mean(x ** 2))) + 1e-12
    peak = float(np.max(np.abs(x)))
    spec = np.abs(np.fft.rfft(x)) ** 2
    freqs = np.fft.rfftfreq(len(x), 1.0 / SR)
    k = S.n_of(0.05)
    loudest = math.sqrt(float(np.max(np.convolve(x ** 2, np.ones(k) / k, mode="valid")))) if len(x) > k else rms
    onset = int(np.argmax(np.abs(x) > 0.05 * peak)) / SR
    m = {"seconds": len(x) / SR, "peak": peak, "rms_db": 20 * math.log10(rms), "crest_db": 20 * math.log10(peak / rms),
         "loudest_db": 20 * math.log10(loudest + 1e-12), "clipped": int(np.sum(np.abs(x) >= 0.999)),
         "centroid": float(np.sum(freqs * spec) / (np.sum(spec) + 1e-12)), "onset": onset,
         "dc": float(np.mean(x))}
    v = VC.measure_voice(x)
    m.update({kk: v[kk] for kk in ("periodicity", "harmonic")})
    return m


def check(measures, laughs):
    """Prints each sound's numbers and flags anything a listener would hear as wrong: clipping, a click of a DC offset,
    a sound starting late, a loud sound too short to be one, a voice-like crow."""
    print(f"{'sound':<28}{'s':>6}{'peak':>7}{'rms dB':>8}{'crest':>7}{'loud50':>8}{'clip':>5}{'bright':>8}{'period':>8}")
    problems = []
    for (folder, name), m in measures.items():
        print(f"{folder + '/' + name:<28}{m['seconds']:>6.2f}{m['peak']:>7.3f}{m['rms_db']:>8.1f}{m['crest_db']:>7.1f}"
              f"{m['loudest_db']:>8.1f}{m['clipped']:>5}{m['centroid']:>8.0f}{m['periodicity']:>8.2f}")
        if m["clipped"]:
            problems.append(f"{folder}/{name} clips ({m['clipped']} samples)")
        if abs(m["dc"]) > 0.01:
            problems.append(f"{folder}/{name} has a DC offset of {m['dc']:.3f}")
        if m["onset"] > 0.6 and not name.startswith(("wake", "death", "send_crows")):
            problems.append(f"{folder}/{name} starts {m['onset']:.2f} s late")
        if m["seconds"] > 9.0:
            problems.append(f"{folder}/{name} is {m['seconds']:.1f} s long")
    print()
    print("His laughs: when the syllables land, and the pitch every quarter second (0 where unvoiced):")
    for name, x in laughs.items():
        syl = syllables(x)
        gaps = np.diff(syl) if len(syl) > 1 else np.array([0.0])
        print(f"  {name}: {len(syl)} syllables over {syl[-1] - syl[0] if syl else 0:.2f} s "
              f"(rate {1.0 / max(1e-3, float(np.median(gaps))):.1f}/s at the median)")
        print("    at:", " ".join(f"{t:.2f}" for t in syl))
        print("    pitch:", " ".join(f"{f:.0f}" for f in pitch_over_time(x)))
    print()
    print("Problems:", "; ".join(problems) if problems else "none")
    return problems


# ---------------------------------------------------------------- the page


# Sounds remade after the user's notes (November 30, 2026), listed at the top of the page to check
CHANGED = {}


def write_page(measures):
    os.makedirs(PREVIEWS, exist_ok=True)
    groups = {}
    for ev in EVENTS:
        groups.setdefault(ev.group, []).append(ev)
    html = ['<!doctype html><meta charset="utf-8"><title>The Lord of the Flock\'s sounds</title>',
            "<style>body{font-family:system-ui,sans-serif;background:#15180f;color:#ecf0e2;margin:24px;max-width:1150px}"
            "h1{font-size:22px}h2{font-size:17px;margin-top:28px;color:#b8de5c}"
            ".row{margin:8px 0;padding:8px 10px;background:#22271a;border-radius:6px}"
            ".row.star{border:1px solid #b8de5c}"
            ".label{font-weight:600}.id{color:#97a088;font-size:12px;margin-bottom:4px}"
            ".new{color:#ffd27a;font-weight:600}"
            ".v{display:inline-flex;flex-direction:column;margin:4px 14px 4px 0;padding:4px 6px;border-radius:5px;"
            "font-size:13px;color:#d6dcc8;max-width:330px}.v.picked{background:#2f4a22;color:#d6f5c0}"
            ".m{color:#97a088;font-size:12px}audio{height:32px;margin-top:2px}</style>",
            "<h1>The Lord of the Flock's and the Plague Crow's sounds</h1>",
            "<p>All original: made from scratch by <code>tools/trickster/sounds.py</code> (the Rat King's synthesizer "
            "and the Huntsman's voice synthesizer; nothing recorded, nothing from Minecraft). His voice is a scarecrow's: "
            "dry, raspy and hollow, straw crackling inside it, thrown back off a dead field at night. Each player is one "
            "version (numbered as in the game); a row marked <span class=\"new\">pick one</span> plays all its versions "
            "at random in the game until you pick. <code>/dross showcase boss_sounds trickster</code> plays them in the "
            "game.</p>"]
    left = [ev for ev in EVENTS if (len(ev.files) > 1 and not ev.picks) or (ev.mob, ev.name) in CHANGED]
    sections = []
    if left:
        sections.append(("Left to pick, and changes to check", left))
    sections += [(g, [ev for ev in evs if ev not in left]) for g, evs in groups.items()]
    for group, evs in sections:
        if not evs:
            continue
        html.append(f"<h2>{group}</h2>")
        for ev in evs:
            players = "".join(
                f'<span class="v{" picked" if i in ev.picks else ""}">{i}. {lab}'
                f'<span class="m">{measures[(ev.folder, name)]["seconds"]:.2f} s, '
                f'{measures[(ev.folder, name)]["centroid"]:.0f} Hz</span>'
                f'<audio controls preload="none" '
                f'src="../../../../src/main/resources/assets/dross/sounds/{ev.folder}/{name}.ogg"></audio></span>'
                for i, (name, _m, lab) in zip(ev.numbers, ev.files))
            note = ' <span class="new">pick one</span>' if len(ev.files) > 1 and not ev.picks else ""
            if (ev.mob, ev.name) in CHANGED:
                note += f' <span class="new">changed: {CHANGED[(ev.mob, ev.name)]}</span>'
            star = " star" if ev.name == "laugh" and ev.mob == BOSS else ""
            html.append(f'<div class="row{star}"><div class="label">{ev.label}{note}</div>'
                        f'<div class="id">dross:{ev.event}</div>{players}</div>')
    with open(os.path.join(PREVIEWS, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(html) + "\n")


# ---------------------------------------------------------------- main


def main():
    only = [w for w in sys.argv[1].split(",")] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else None
    if os.path.exists(HASHES):
        with open(HASHES, encoding="utf-8") as f:
            _hashes.update(json.load(f))
    if _MOMENTS:
        print("Moments from TricksterAnims.java:", {a: {k: moment(a, k) for k in ks} for a, ks in PLAN_MOMENTS.items()})
    else:
        print("No TricksterAnims.java moments yet: using BOSS_PLAN.md's.")
    measures, laughs = {}, {}
    count = 0
    for ev in EVENTS:
        os.makedirs(os.path.join(SOUND_DIR, ev.folder), exist_ok=True)
        for name, maker, _lab in ev.files:
            path = os.path.join(SOUND_DIR, ev.folder, name + ".ogg")
            if only and not any(w in name for w in only) and os.path.exists(path):
                x, _sr = soundfile.read(path)
            else:
                x = render(ev, name, maker)
            measures[(ev.folder, name)] = measure(x)
            if ev.mob == BOSS and ev.name == "laugh":
                laughs[name] = x
            count += 1
    for folder in (BOSS, CROW):
        names = {n + ".ogg" for ev in EVENTS if ev.folder == folder for n, _m, _l in ev.files}
        for fn in os.listdir(os.path.join(SOUND_DIR, folder)):
            if fn.endswith(".ogg") and fn not in names:
                os.remove(os.path.join(SOUND_DIR, folder, fn))
                print(f"  removed stale {folder}/{fn}")
    files = {f"{ev.folder}/{n}" for ev in EVENTS for n, _m, _l in ev.files}
    with open(HASHES, "w", encoding="utf-8", newline="\n") as f:
        json.dump({k: v for k, v in sorted(_hashes.items()) if k in files}, f, indent=1)
        f.write("\n")
    check(measures, laughs)
    entries = write_sounds_json()
    write_java()
    write_page(measures)
    subs = write_lang()
    print(f"{count} sounds in {len(EVENTS)} events ({entries} sounds.json entries, {subs} subtitles). Done.")


if __name__ == "__main__":
    main()
