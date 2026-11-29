"""
The Lord of the Flock's Field of Scarecrows (animation.trickster.*): PLACEHOLDERS for now, idle's first pose held for the
contract's length (tools/trickster/BOSS_PLAN.md) with its springs and crows alive and the moments the game reads, so
the game always finds them. An animator replaces each one (how: ANIMATING.md) and keeps its name, length (within
about 20%) and moments.

  sink        0.9 s  (gone=0.85)
  rise        1.0 s
  rest        3.0 s
  pop         0.5 s  (pop=0.35)
"""
from . import a_move, tkit

PLACEHOLDER = True


def sink(rig):
    """PLACEHOLDER (0.9 s): idle's first pose held."""
    base = a_move.idle_pose(rig, 0.0)
    return tkit.record(rig, "sink", 0.9, lambda t: a_move.copy(base), loop=False, start="idle",
                       end="idle", meta={'gone': 0.85})


def rise(rig):
    """PLACEHOLDER (1.0 s): idle's first pose held."""
    base = a_move.idle_pose(rig, 0.0)
    return tkit.record(rig, "rise", 1.0, lambda t: a_move.copy(base), loop=False, start="idle",
                       end="idle", meta={})


def rest(rig):
    """PLACEHOLDER (3.0 s): idle's first pose held."""
    base = a_move.idle_pose(rig, 0.0)
    return tkit.record(rig, "rest", 3.0, lambda t: a_move.copy(base), loop=True)


def pop(rig):
    """PLACEHOLDER (0.5 s): idle's first pose held."""
    base = a_move.idle_pose(rig, 0.0)
    return tkit.record(rig, "pop", 0.5, lambda t: a_move.copy(base), loop=False, start="idle",
                       end="idle", meta={'pop': 0.35})


NAMES = ('sink', 'rise', 'rest', 'pop')


def animations(rig):
    return {name: globals()[name](rig) for name in NAMES}
