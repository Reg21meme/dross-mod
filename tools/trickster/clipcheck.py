"""
The trickster candidates' clipping check (the user, November 26, 2026: "make sure collisions and everything like that
works well, nothing looks weird ... doesn't need any weird collision stuff").

Box models are joined by overlapping, so overlap alone isn't a fault. What looks wrong is a piece that runs RIGHT
THROUGH another part and comes out the far side: a beak through a hat's brim, a finger through a sleeve, a strap through
a face, a crow's wing through the coat. So for every long box (at least twice as long as it is thick) this finds the
boxes of another material it passes clean through: both its ends outside that box, its middle line inside it.

A design lists the ones it means in PIERCE_OK, a set of (material, material) pairs in either order (a pole running up
through the empty coat, a scythe's haft through the hand that grips it). Everything else is reported.

    python tools/trickster/clipcheck.py 5G1 13          # these designs
    python tools/trickster/clipcheck.py                 # every design

Exit code 1 if anything is reported.
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build  # noqa: E402  (puts the kits on sys.path)
from kit import geo  # noqa: E402
from rimekit import shapes  # noqa: E402

from trickkit import clip  # noqa: E402


def check(entry):
    m = geo.Model(f"check_{entry.id}")
    s = shapes.Shape(m)
    entry.mod.build(s)
    groups = {}
    for a, b, p in clip.unintended(m, getattr(entry.mod, "PIERCE_OK", ())):
        groups.setdefault((a, b), []).append(p)
    return groups


def main(argv):
    entries = build.pick(argv) if argv else build.designs()
    bad = 0
    for e in entries:
        groups = check(e)
        if not groups:
            print(f"No. {e.label} {e.name}: nothing runs clean through anything")
            continue
        bad += 1
        print(f"No. {e.label} {e.name}: {sum(len(v) for v in groups.values())} piece(s) run clean through another part:")
        for (a, b), pts in sorted(groups.items(), key=lambda kv: -len(kv[1])):
            p = pts[0]
            print(f"   {len(pts):3d} x  {a}  through  {b}   (e.g. at {p[0]:.0f}, {p[1]:.0f}, {p[2]:.0f})")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
