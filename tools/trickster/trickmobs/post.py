"""
The scarecrow post he hangs on (BOSS_PLAN.md, round 2): his home's post in the Rotting Field (`dormant`) and the posts
of the Scarecrow Posts move (`posted`, `spring`), and where it stands against him, in the model's frame (Bedrock units,
16 a block: x his own left, y up from his ground (the model's ground: the entity's position less its hover), z his
back; the front is -z).

It's a post of blocks, so the field can build it and the move can show it with block displays, exactly as audited
here: a column of stripped dark oak logs (a whole block across) standing on his ground behind him, from the ground to
TOP (7 blocks), a dark oak fence on top of it; and the crossbar, three dark oak fences side by side (HALF: one block
each side of the middle) in the row of blocks just in front of the logs, filling the block from BAR_Y0 to BAR_Y0 + 16
(3 to 4 blocks over his ground: in the field, with his ground on the ground layer's top, the fences are on layer 4),
the middle one joined back to the logs. Minecraft draws each fence as a 4 x 4 post up its block's middle with two
rails 2 across (6-9 and 12-15 of its 16) to its neighbours; so do the boxes here.

He hangs in front of it, the crossbar's row of blocks BAR_Z behind his middle (its rails 2 units clear of his back),
the logs POST_Z (a block further): his sleeves out over the fences, swept back to them, resting on the posts' tops, the
forearms and hands hanging past the crossbar's ends; the logs stand clear behind his hat's brim. mobs.py writes where
it is into TricksterAnims (blocks): POST_CROSSBAR_Y (the crossbar's fence blocks' middle over his ground), POST_BEHIND
(the logs' middle behind his middle), POST_BAR_BEHIND (the fences' middle behind his middle), POST_HALF (fence blocks
each side of the middle one) and POST_TOP_Y (the logs' top over his ground). Nothing of him may go into any of it
(depth(), the audit's POST lines).
"""
import math

import numpy as np

HOVER = 16.0             # units his hem's lowest point is over his ground at rest (a block)

BLOCK = 16.0
BAR_Z = 13.0             # the crossbar's row of blocks: its middle behind his middle (its rails 12-14, its posts 11-15:
                         # clear of his back, 9.2-9.5, and of the top of his skirt as it stirs)
POST_Z = BAR_Z + BLOCK   # the logs' middle: the block behind the crossbar's (their front 21, behind his hat's brim, 18)
BAR_Y0 = 48.0            # the crossbar's fence blocks' bottom over his ground (3 blocks: the field's layer 4)
HALF = 1                 # fence blocks each side of the middle one (the rails reach to the end posts, 16 out: his
                         # hands and the lantern hang free past them)
TOP = 7 * BLOCK          # the logs' top over his ground (the field's layers 1-7), a fence on top of them
RAILS = ((6.0, 9.0), (12.0, 15.0))     # a fence's rails, up its block (Minecraft's fence model)
FENCE_POST = 4.0         # a fence's post, square
RAIL = 2.0               # a fence's rail, across

TOL = 0.35               # units anything of him may go into the post (the sleeves resting on the bar touch it)

# His sleeves hung over the crossbar (the left's directions, the model's frame; a_move.sleeve mirrors them for the
# right): out to his sides and swept back to it, the upper sleeve lifted a little, the forearm sagging over the bar
SWEEP_UP, LIFT_UP = 45.0, 4.0
SWEEP_FO, LIFT_FO = 42.0, -4.0


def _dir(sweep, lift):
    a, e = math.radians(sweep), math.radians(lift)
    return np.array([math.cos(e) * math.cos(a), math.sin(e), math.cos(e) * math.sin(a)])


ARM_HANG = _dir(SWEEP_UP, LIFT_UP)
FORE_HANG = _dir(SWEEP_FO, LIFT_FO)


def boxes():
    """The post's boxes (name, (lo, hi)), the model's frame, Bedrock units: the logs, the fence on them, and each of
    the crossbar's fences (its post and its rails, to its neighbours and the middle one's back to the logs)."""
    out = [("upright", (np.array([-BLOCK / 2.0, 0.0, POST_Z - BLOCK / 2.0]),
                        np.array([BLOCK / 2.0, TOP, POST_Z + BLOCK / 2.0]))),
           ("cap", (np.array([-FENCE_POST / 2.0, TOP, POST_Z - FENCE_POST / 2.0]),
                    np.array([FENCE_POST / 2.0, TOP + BLOCK, POST_Z + FENCE_POST / 2.0])))]
    for k in range(-HALF, HALF + 1):
        x = k * BLOCK
        out.append(("crossbar", (np.array([x - FENCE_POST / 2.0, BAR_Y0, BAR_Z - FENCE_POST / 2.0]),
                                 np.array([x + FENCE_POST / 2.0, BAR_Y0 + BLOCK, BAR_Z + FENCE_POST / 2.0]))))
    for y0, y1 in RAILS:
        out.append(("crossbar", (np.array([-HALF * BLOCK, BAR_Y0 + y0, BAR_Z - RAIL / 2.0]),
                                 np.array([HALF * BLOCK, BAR_Y0 + y1, BAR_Z + RAIL / 2.0]))))
        out.append(("crossbar", (np.array([-RAIL / 2.0, BAR_Y0 + y0, BAR_Z]),
                                 np.array([RAIL / 2.0, BAR_Y0 + y1, POST_Z - BLOCK / 2.0]))))
    return out


def blocks():
    """The generated points (blocks): POST_CROSSBAR_Y, POST_BEHIND, POST_BAR_BEHIND, POST_HALF, POST_TOP_Y."""
    return dict(POST_CROSSBAR_Y=(BAR_Y0 + BLOCK / 2.0) / BLOCK, POST_BEHIND=POST_Z / BLOCK,
                POST_BAR_BEHIND=BAR_Z / BLOCK, POST_HALF=float(HALF), POST_TOP_Y=TOP / BLOCK)


def depth(points):
    """The deepest any of `points` ((n, 3), Bedrock units, the model's frame) goes into the post, and into which part."""
    best, where = 0.0, ""
    P = np.asarray(points, dtype=float)
    for name, (lo, hi) in boxes():
        inside = np.all((P > lo) & (P < hi), axis=1)
        if not inside.any():
            continue
        Q = P[inside]
        d = float(np.minimum(Q - lo, hi - Q).min(axis=1).max())
        if d > best:
            best, where = d, name
    return best, where


# ---------------------------------------------------------------- the post for the previews (not exported)


def model():
    """The post alone, for the previews (the GIFs of the animations he hangs on it in): stripped dark wood."""
    from kit import geo
    from rimekit import shapes
    m = geo.Model("trickster_post_preview")
    m.bone("post", (0.0, 0.0, 0.0), parent=None)
    s = shapes.Shape(m, "post")
    for _name, (lo, hi) in boxes():
        s.box((lo + hi) / 2.0, tuple(hi - lo), "post_wood")
    return m


def materials():
    from trickkit import tmats as T
    return {"post_wood": T.rotwood(seed=7301, cracks=0.3)}
