"""
The Lord of the Flock's death (animation.trickster.*): PLACEHOLDERS for now, idle's first pose held for the
contract's length (tools/trickster/BOSS_PLAN.md) with its springs and crows alive and the moments the game reads, so
the game always finds them. An animator replaces each one (how: ANIMATING.md) and keeps its name, length (within
about 20%) and moments.

  death       4.5 s  (scream=0.3,scatter=0.9,thud=2.6,hat=3.4)
"""
from . import a_move, tkit

PLACEHOLDER = True


def death(rig):
    """PLACEHOLDER (4.5 s): idle's first pose held."""
    base = a_move.idle_pose(rig, 0.0)
    return tkit.record(rig, "death", 4.5, lambda t: a_move.copy(base), loop=False, start="idle",
                       end="idle", meta={'scream': 0.3, 'scatter': 0.9, 'thud': 2.6, 'hat': 3.4})


NAMES = ('death',)


def animations(rig):
    return {name: globals()[name](rig) for name in NAMES}
