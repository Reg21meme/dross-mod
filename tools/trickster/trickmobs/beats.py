"""
The beats of his three picked laughs (trickmobs/laugh_beats.json, read from the shipped .ogg files by
trickmobs/laugh_beats.py), and the little shapes an animation builds its moves from, one per syllable (a_laugh.py for
the body, face.py for the face).

  laugh(name)          the laugh's record: its length (its voice, to the next tick), cues, beats [(t, kind, dur)]
  kick(u, p)           0 before u = 0, rising smoothly (no jolt as it starts) to 1 at u = p, dying away after: the
                       shape of one jolt or one snap of the jaw, u seconds after its syllable's onset
  drive(t, beats, kinds, p, amp, lead)   the kicks of every beat of those kinds added up (amp: a number, or a dict by
                       kind; lead: how long before the voice's onset the move starts)
  hold(t, t0, t1, rise, fall)            a smooth window: 0 before t0, 1 from t0 + rise to t1 - fall, 0 after t1
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
FILE = os.path.join(HERE, "laugh_beats.json")
_DATA = None


class Beat:
    __slots__ = ("t", "kind", "dur", "i")

    def __init__(self, t, kind, dur, i):
        self.t = t
        self.kind = kind
        self.dur = dur
        self.i = i

    def __repr__(self):
        return f"Beat({self.t:.3f} {self.kind} {self.dur:.3f})"


class Laugh:
    def __init__(self, name, rec):
        self.name = name
        self.sound = rec["sound"]
        self.voice_end = float(rec["voice_end"])
        # (its length: its voice, up to the next whole tick)
        self.length = math.ceil(self.voice_end * 20.0 - 1e-6) / 20.0
        self.cues = {k: float(v) for k, v in rec["cues"].items()}
        self.beats = [Beat(float(b["t"]), b["kind"], float(b["dur"]), i) for i, b in enumerate(rec["beats"])]

    def of(self, *kinds):
        return [b for b in self.beats if b.kind in kinds]

    def first(self, kind):
        return next(b for b in self.beats if b.kind == kind)


def laugh(name):
    global _DATA
    if _DATA is None:
        with open(FILE, encoding="utf-8") as f:
            _DATA = json.load(f)
    return Laugh(name, _DATA["laughs"][name])


def kick(u, p):
    """One jolt's shape: 0 for u <= 0, (u/p)^2 e^(2 (1 - u/p)): rising from rest to 1 at u = p, dying away after
    (0.06 at 3.75 p)."""
    if u <= 0.0:
        return 0.0
    x = u / p
    if x > 12.0:
        return 0.0
    return x * x * math.exp(2.0 * (1.0 - x))


def drive(t, beats, kinds, p, amp=1.0, lead=0.0, alt=False):
    """The kicks of every beat of `kinds` added up at t (amp a number or {kind: number}; `alt`: every other one the
    other way, so a run of syllables rocks to and fro rather than piling up one way)."""
    out = 0.0
    for b in beats:
        if b.kind not in kinds:
            continue
        a = amp.get(b.kind, 0.0) if isinstance(amp, dict) else amp
        if alt and b.i % 2:
            a = -a
        out += a * kick(t - (b.t - lead), p)
    return out


def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3.0 - 2.0 * x)


def hold(t, t0, t1, rise=0.1, fall=0.1):
    """A smooth window: 0 before t0, 1 from t0 + rise to t1 - fall, back to 0 by t1."""
    return smooth((t - t0) / max(rise, 1e-6)) * (1.0 - smooth((t - (t1 - fall)) / max(fall, 1e-6)))


def envelope(t, t0, pts):
    """A piecewise-smooth envelope (s from t0, level) through `pts` (the sound's own amp points), eased between."""
    u = t - t0
    if u <= pts[0][0]:
        return pts[0][1]
    for (a, va), (b, vb) in zip(pts[:-1], pts[1:]):
        if u <= b:
            return va + (vb - va) * smooth((u - a) / max(b - a, 1e-6))
    return pts[-1][1]
