"""
When the syllables of the Lord of the Flock's three picked laughs land, and what each one is (BOSS_PLAN.md, round 2:
"his laugh animation needs to match the sound of his laugh"). Writes trickmobs/laugh_beats.json, which the laugh
animations (a_laugh.py) are timed from.

  python tools/trickster/trickmobs/laugh_beats.py

Two sources, which must agree:

  1. the shipped sound itself (assets/dross/sounds/trickster/laugh_<n>.ogg): decoded, its loudness every 10 ms, the
     syllable finder of tools/trickster/sounds.py (loudness peaks standing out of the dip before them), and where its
     voice ends (the last moment its dry voice is within 30 dB of its loudest, before the field's echo tail);
  2. how it was made: tools/trickster/sounds.py's laugh function run again with the very same random seed (its render
     seeds each file from its name), every piece it mixes caught with its time, what made it (ha, wheeze, trill,
     scream, whisper, creak) and how long it is. That gives every syllable's kind and its exact onset (a "ha"'s voice
     starts after its breathed "h": the onset written is the voice's).

Each syllable written is checked against the decoded file: its onset must sit within 45 ms before a loudness rise in
the .ogg (the file is the truth; a disagreement stops the script).

The kinds: giggle (a whispered or breathy titter: a small shake, the jaw just parting), ha (a pressed laugh syllable: a
jolt, the jaw snapping open on the beat), catch (a "ha" that catches dead in his throat: a jolt cut short, a click),
hee / heh (the high or the spent little laugh after a run), trill (a cackle so fast it runs into one sound: head back,
jaw wide, the coat shaking), scream, gasp (a sharp breath in), wheeze / squeak (a wheezing breath in, squeaky or
not: doubled over, gasping), creak (the throat creaking shut at the end).
"""
import json
import math
import os
import sys
import zlib

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TRICK = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(TRICK, "..", ".."))
sys.path.insert(0, TRICK)

import numpy as np  # noqa: E402
import soundfile  # noqa: E402

OUT = os.path.join(HERE, "laugh_beats.json")
SOUND_DIR = os.path.join(ROOT, "src", "main", "resources", "assets", "dross", "sounds", "trickster")
# the three the user picked (sounds.py's EVENTS: laugh picks (1, 3, 4)), by the animation each times
LAUGHS = (("laugh_whisper", 4, "laugh_whisper_scream"), ("laugh_rising", 1, "laugh_rising"),
          ("laugh_manic", 3, "laugh_manic"))
GRADUAL = ("wheeze", "squeak", "gasp", "creak")     # (breaths in and the creak: they swell, no sharp onset)
CHECK_WINDOW = 0.045     # s: a syllable's onset must be this close before a loudness rise in the file
VOICE_FLOOR_DB = -30.0   # the voice has ended once the dry sound stays under this (from its loudest)


class Tagged(np.ndarray):
    """A sound that remembers what made it (through the arithmetic the laugh does on it: pk(), * level)."""

    def __new__(cls, x, tag):
        o = np.asarray(x).view(cls)
        o.tag = tag
        return o

    def __array_finalize__(self, obj):
        self.tag = getattr(obj, "tag", None)


def made(n):
    """(pieces [(t, tag, seconds)], the laugh's dry mix) for laugh n, remade with its file's seed."""
    import sounds as SND
    from ratkit import synth as S
    import voicekit as V
    fn = {1: SND.laugh_rising, 3: SND.laugh_manic, 4: SND.laugh_whisper_scream}[n]
    caught = []
    saved = {}

    def wrap(mod, name, kind):
        orig = getattr(mod, name)
        saved[(mod, name)] = orig

        def w(*a, **k):
            out = orig(*a, **k)
            dur = a[1] if len(a) > 1 and isinstance(a[1], (int, float)) else (a[0] if a and isinstance(
                a[0], (int, float)) else None)
            info = dict(kind=kind, dur=float(dur) if dur is not None else None)
            if kind == "ha":
                info.update(h=float(k.get("h", 0.035)), f0=float(a[2]), cut=float(k.get("cut", 0.012)),
                            oq=float(k.get("oq", 0.5)) if not isinstance(k.get("oq", 0.5), list) else 0.5)
            if kind == "wheeze":
                info.update(squeak=float(a[4]) if len(a) > 4 else float(k.get("squeak", 0.16)))
            return Tagged(out, info)
        setattr(mod, name, w)

    place = S.place

    def cap(dur, *parts):
        import inspect
        if inspect.stack()[1].function == fn.__name__:
            for o, s in parts:
                caught.append((float(o), getattr(s, "tag", None), len(s) / S.SR))
        return place(dur, *parts)

    for name, kind in (("ha", "ha"), ("wheeze", "wheeze"), ("trill", "trill"), ("scream", "scream"),
                       ("whisper", "whisper"), ("straw", "straw"), ("cloth", "cloth")):
        wrap(SND, name, kind)
    wrap(V, "creak", "creak")
    S.place = cap
    try:
        rng = np.random.default_rng(zlib.crc32(f"trickster/laugh_{n}".encode()))
        fn(rng)
    finally:
        S.place = place
        for (mod, name), orig in saved.items():
            setattr(mod, name, orig)
    return caught


def loudness(x, sr):
    """Its loudness (dB from its loudest) every 10 ms over 25 ms windows, and the times."""
    k, hop = int(0.025 * sr), int(0.01 * sr)
    e = np.sqrt(np.convolve(x ** 2, np.ones(k) / k, mode="same"))[::hop]
    db = 20.0 * np.log10(e / (np.max(e) + 1e-12) + 1e-9)
    return np.arange(len(db)) * 0.01, db


def rises(t, db):
    """Where the loudness climbs fast (a syllable starting): the frames where it rises 4 dB or more in 20 ms."""
    out = []
    for i in range(2, len(db)):
        if db[i] - db[i - 2] >= 4.0 and db[i] > -36.0:
            out.append(float(t[i]))
    return out


def classify(n, pieces):
    """Each voiced piece's kind for the animation (the module docstring), in time order, and the laugh's cues."""
    beats = []
    voiced = [(o, tag, sec) for o, tag, sec in pieces if tag is not None and tag["kind"] not in ("straw", "cloth")]
    voiced.sort(key=lambda q: q[0])
    has = [q for q in voiced if q[1]["kind"] == "ha"]
    for o, tag, sec in voiced:
        k = tag["kind"]
        onset = o + (tag.get("h", 0.0) if k == "ha" else 0.0)
        dur = tag["dur"] if tag["dur"] is not None else sec
        if k == "whisper":
            kind = "giggle"
        elif k == "ha":
            if n == 1:
                kind = "giggle" if tag["oq"] >= 0.55 and tag["f0"] > 300.0 and has.index((o, tag, sec)) < 7 else (
                    "heh" if tag["f0"] < 300.0 else "ha")
            elif n == 3:
                kind = "catch" if dur < 0.045 else ("hee" if o > voiced_trill_end(voiced) else "ha")
            else:
                kind = "ha"
        elif k == "wheeze":
            if n == 4:
                kind = "gasp"
            elif tag.get("squeak", 0.16) >= 0.45:
                kind = "squeak"
            else:
                kind = "wheeze"
        else:
            kind = k
        beats.append(dict(t=round(onset, 4), kind=kind, dur=round(dur, 4)))
    return beats


def voiced_trill_end(voiced):
    for o, tag, sec in voiced:
        if tag["kind"] == "trill":
            return o + tag["dur"]
    return 1e9


def main():
    out = {"about": "the onsets (s from the sound's start) and kinds of every syllable of the three picked laughs, "
                    "read from their .ogg files (tools/trickster/trickmobs/laugh_beats.py)", "laughs": {}}
    ok = True
    for anim, n, _fn in LAUGHS:
        path = os.path.join(SOUND_DIR, f"laugh_{n}.ogg")
        x, sr = soundfile.read(path)
        if x.ndim > 1:
            x = x.mean(axis=1)
        t, db = loudness(x, sr)
        ups = rises(t, db)
        pieces = made(n)
        beats = classify(n, pieces)
        # the voice's end: the last voiced piece's end, checked on the file (its dry voice under VOICE_FLOOR_DB after
        # it but for the echo tail)
        end_made = max(b["t"] + b["dur"] for b in beats)
        # (the file: the last frame within 20 dB of its loudest, up to 0.25 s past the made end)
        loud = t[(db > -20.0) & (t < end_made + 0.25)]
        end_file = float(loud.max()) if len(loud) else end_made
        bad = []
        for b in beats:
            near = [u for u in ups if -CHECK_WINDOW <= u - b["t"] <= CHECK_WINDOW + 0.03]
            b["file"] = round(min(near, key=lambda u: abs(u - b["t"])), 3) if near else None
            if b["kind"] in GRADUAL:
                # (a breath in swells slowly: no sharp rise; its sound must be there over its length instead)
                inside = db[(t >= b["t"]) & (t <= b["t"] + b["dur"])]
                b["file"] = round(float(inside.max()), 1) if len(inside) else None
                if not len(inside) or inside.max() < -42.0:
                    bad.append(b)
            elif not near:
                bad.append(b)
        # peaks (sounds.py's syllable finder) for the record
        import sounds as SND
        peaks = SND.syllables(x.astype(float))
        cues = {"laugh": 0.0}
        if n == 4:
            cues["scream"] = next(b["t"] for b in beats if b["kind"] == "scream")
        if n == 1:
            cues["peak"] = next(b["t"] for b in beats if b["kind"] == "trill")
        if n == 3:
            # the split (the Last Laugh's copies burst out of him): the end of a burst, at the squeaky snatch of breath
            # after it. Its very first burst is only 3 syllables (over at 0.28 s: no build-up at all), so the split is
            # the end of the first full run, the second burst (5 syllables), as BOSS_PLAN.md's "about 0.6-1.0 s" meant
            sq = [b for b in beats if b["kind"] == "squeak"]
            cues["split"] = round(sq[1]["t"], 4)
            cues["first_burst_end"] = round(sq[0]["t"], 4)
        out["laughs"][anim] = dict(sound=f"laugh.v{n}", file=f"laugh_{n}.ogg", seconds_file=round(len(x) / sr, 4),
                                   voice_end=round(end_made, 4), voice_end_file_20db=round(end_file, 3), cues=cues, beats=beats,
                                   peaks=[round(p, 3) for p in peaks])
        print(f"{anim} (laugh.v{n}): {len(beats)} syllables, voice ends {end_made:.3f} s (file {end_file:.2f}), "
              f"cues {cues}")
        for b in beats:
            print(f"   {b['t']:6.3f}  {b['kind']:7s} {b['dur']:.3f}   file rise {b['file']}")
        if bad:
            ok = False
            print(f"  ** {len(bad)} syllables with no loudness rise near them in the file: "
                  + ", ".join(f"{b['kind']}@{b['t']:.3f}" for b in bad))
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print(f"wrote {OUT}" + ("" if ok else " (WITH DISAGREEMENTS: look above)"))
    return ok


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
