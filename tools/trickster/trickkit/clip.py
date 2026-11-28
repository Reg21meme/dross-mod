"""
Finds pieces that run RIGHT THROUGH another part of a model and come out the far side (a beak through a hat's brim, a
finger through a sleeve, a strap through a face): what looks wrong in a box model, where parts are joined by
overlapping. For every long box (at least twice as long as it is thick), the boxes of another material it passes clean
through: both its ends outside that box, its middle line inside it. Used by build.py (every build warns) and
clipcheck.py (a report). A design lists the ones it means in PIERCE_OK: (material, material) pairs, either order.

Also `swollen`: small pieces the flicker fix (rimekit/zfight.py) had to swell by half a unit or more, which smears them.
"""
import numpy as np

from rimekit import connect

LONG = 2.0          # a box at least this many times longer than its thickest side is checked as a "piece"
OUTSIDE = 0.6       # units: both its ends must be at least this far outside the other box
INSIDE = 0.4        # units: its middle line must pass at least this deep inside it
MIN_THICK = 1.5     # units: the pierced box must be at least this thick on its thinnest side... or a plate
MIN_FACE = 3.0      # ...whose faces are at least this big (a thin strap is pierced as surely as a plate)


def _inside_depth(p, box):
    """How deep point p (GeckoLib frame, units) is inside the box (negative: outside, by that much)."""
    c, axes, half = box
    local = axes @ (p - c)
    return float(np.min(half - np.abs(local)))


def _segment_max_depth(a, b, box, steps=24):
    best = -1e9
    for t in np.linspace(0.0, 1.0, steps + 1):
        best = max(best, _inside_depth(a + (b - a) * t, box))
    return best


def pierces(model):
    """[(piece material, pierced material, piece centre (Bedrock units))] for every piece that runs clean through."""
    cubes = model.cubes()
    boxes = connect._boxes(model)
    out = []
    centres = np.array([b[0] for b in boxes])
    reach = np.array([np.linalg.norm(b[2]) for b in boxes])
    for i, (c, axes, half) in enumerate(boxes):
        k = int(np.argmax(half))
        others = np.delete(half, k)
        if half[k] < LONG * max(others) or half[k] < 1.5:
            continue
        a = c - axes[k] * half[k]
        b = c + axes[k] * half[k]
        near = np.nonzero(np.linalg.norm(centres - c, axis=1) <= reach + reach[i])[0]
        for j in near:
            if j == i or cubes[j].mat == cubes[i].mat:
                continue
            hj = boxes[j][2]
            thin = float(np.min(hj)) * 2.0
            if thin < MIN_THICK and float(np.sort(hj)[1]) * 2.0 < MIN_FACE:
                continue
            if _inside_depth(a, boxes[j]) > -OUTSIDE or _inside_depth(b, boxes[j]) > -OUTSIDE:
                continue
            if _segment_max_depth(a, b, boxes[j]) < INSIDE:
                continue
            p = np.array([-c[0], c[1], c[2]])        # (GeckoLib's frame flips x)
            out.append((cubes[i].mat, cubes[j].mat, p))
    return out




SWOLLEN = 0.45      # units of inflate on...
SMALL = 2           # ...a box whose thinnest side is at most this


def unintended(model, ok=()):
    """pierces(model) minus the pairs in `ok`."""
    okset = {frozenset(p) for p in ok}
    return [f for f in pierces(model) if frozenset((f[0], f[1])) not in okset]


def swollen(model):
    """[(material, size, inflate)] for small boxes swollen by the flicker fix (run after it)."""
    return [(c.mat, c.size, c.inflate) for c in model.cubes() if c.inflate >= SWOLLEN and min(c.size) <= SMALL]
