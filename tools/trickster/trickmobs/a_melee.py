"""
The Lord of the Flock's melee moves (animation.trickster.*): PLACEHOLDERS for now, idle's first pose held for the
contract's length (tools/trickster/BOSS_PLAN.md) with its springs and crows alive and the moments the game reads, so
the game always finds them. An animator replaces each one (how: ANIMATING.md) and keeps its name, length (within
about 20%) and moments.

  swipe       1.3 s  (hit1=0.42,hit2=0.78)
  swipe3      1.7 s  (hit1=0.42,hit2=0.78,hit3=1.18)
"""
from . import a_move, tkit

PLACEHOLDER = True


def swipe(rig):
    """PLACEHOLDER (1.3 s): idle's first pose held."""
    base = a_move.idle_pose(rig, 0.0)
    return tkit.record(rig, "swipe", 1.3, lambda t: a_move.copy(base), loop=False, start="idle",
                       end="idle", meta={'hit1': 0.42, 'hit2': 0.78, 'hits': [0.42, 0.78]})


def swipe3(rig):
    """PLACEHOLDER (1.7 s): idle's first pose held."""
    base = a_move.idle_pose(rig, 0.0)
    return tkit.record(rig, "swipe3", 1.7, lambda t: a_move.copy(base), loop=False, start="idle",
                       end="idle", meta={'hit1': 0.42, 'hit2': 0.78, 'hit3': 1.18, 'hits': [0.42, 0.78, 1.18]})


NAMES = ('swipe', 'swipe3')


def animations(rig):
    return {name: globals()[name](rig) for name in NAMES}
