"""
The Lord of the Flock's casting moves (animation.trickster.*): PLACEHOLDERS for now, idle's first pose held for the
contract's length (tools/trickster/BOSS_PLAN.md) with its springs and crows alive and the moments the game reads, so
the game always finds them. An animator replaces each one (how: ANIMATING.md) and keeps its name, length (within
about 20%) and moments.

  send_crows  1.6 s  (crows=0.6)
  lob         1.8 s  (reach=0.35,gourd=0.7,release=1.25)
  laugh       2.0 s  (laugh=0.2)
"""
from . import a_move, tkit

PLACEHOLDER = True


def send_crows(rig):
    """PLACEHOLDER (1.6 s): idle's first pose held."""
    base = a_move.idle_pose(rig, 0.0)
    meta = {"crows": 0.6}
    n = len(rig.crows)
    for i in range(n):
        meta[f"crow_{i}"] = round(0.6 + 0.4 * i / max(n - 1, 1), 3)   # (one after another, 0.6 to 1.0)
    return tkit.record(rig, "send_crows", 1.6, lambda t: a_move.copy(base), loop=False, start="idle",
                       end="idle", meta=meta)


def lob(rig):
    """PLACEHOLDER (1.8 s): idle's first pose held."""
    base = a_move.idle_pose(rig, 0.0)
    return tkit.record(rig, "lob", 1.8, lambda t: a_move.copy(base), loop=False, start="idle",
                       end="idle", meta={'reach': 0.35, 'gourd': 0.7, 'release': 1.25},
                       gourd=lambda t: 1.0 if 0.7 <= t < 1.25 else 0.0)


def laugh(rig):
    """PLACEHOLDER (2.0 s): idle's first pose held."""
    base = a_move.idle_pose(rig, 0.0)
    return tkit.record(rig, "laugh", 2.0, lambda t: a_move.copy(base), loop=False, start="idle",
                       end="idle", meta={'laugh': 0.2})


NAMES = ('send_crows', 'lob', 'laugh')


def animations(rig):
    return {name: globals()[name](rig) for name in NAMES}
