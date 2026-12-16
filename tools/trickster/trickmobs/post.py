"""
The scarecrow post he hangs on (BOSS_PLAN.md, round 2): his home's post in the Rotting Field (`dormant`) and the posts
of the Scarecrow Posts move (`posted`, `spring`), and where it stands against him, in the model's frame (Bedrock units,
16 a block: x his own left, y up from his ground (the entity's feet), z his back; the front is -z).

The game builds the post (his home's of blocks, the move's of block displays); the animations hang him on it, and
mobs.py writes where it is into TricksterAnims (blocks): POST_CROSSBAR_Y (the crossbar's middle over his ground),
POST_BEHIND (the upright's middle behind his middle), POST_THICK and POST_BAR (how thick the upright and the crossbar
are), POST_HALF (how far the crossbar reaches to each side of the upright) and POST_TOP_Y (the upright's top over his
ground: no higher, or it would meet his hat's brim).

The post: a plain upright log POST_THICK across, standing on his ground behind him (he hovers a block over the ground,
HOVER), and a crossbar POST_BAR thick nailed across its front at his shoulders, just clear of his back; his arms hang
out over it to each side, swept back to it, the sleeves draped over its top, the forearms and hands hanging down past
it. The upright stops at the crossbar's top. Nothing of him may go into either (check(), the audit's POST lines).
"""
import math

import numpy as np

HOVER = 16.0             # units his hem's lowest point is over his ground at rest (a block)

THICK = 6.4              # the upright, square (0.4 blocks)
BAR = 4.0                # the crossbar, square (0.25 blocks)
HALF = 22.0              # the crossbar reaches this far to each side of the upright's middle (1.375 blocks): to
                         # short of his cuffs, so his hands and the lantern hang free past its ends
BAR_Y = 59.4             # the crossbar's middle over his ground (units): its top just under his hanging sleeves
BAR_Z = 13.0             # the crossbar's middle behind his middle: its front 11, clear of his back (9.2-9.5) and of
                         # the top of his skirt as it stirs
POST_Z = BAR_Z + BAR / 2.0 + THICK / 2.0      # the upright's middle, behind the crossbar it's nailed to
TOP = BAR_Y + BAR / 2.0                        # the upright's top: level with the crossbar's

TOL = 0.35               # units anything of him may go into the post (the sleeves resting on the bar touch it)

# His sleeves hung over the crossbar (the left's directions, the model's frame; a_move.sleeve mirrors them for the
# right): out to his sides and swept back to it, the upper sleeve lifted a little, the forearm sagging over the bar
SWEEP_UP, LIFT_UP = 33.0, 5.0
SWEEP_FO, LIFT_FO = 37.0, -3.0


def _dir(sweep, lift):
    a, e = math.radians(sweep), math.radians(lift)
    return np.array([math.cos(e) * math.cos(a), math.sin(e), math.cos(e) * math.sin(a)])


ARM_HANG = _dir(SWEEP_UP, LIFT_UP)
FORE_HANG = _dir(SWEEP_FO, LIFT_FO)


def boxes():
    """The post's two boxes (lo, hi), the model's frame, Bedrock units."""
    up = (np.array([-THICK / 2.0, 0.0, POST_Z - THICK / 2.0]), np.array([THICK / 2.0, TOP, POST_Z + THICK / 2.0]))
    bar = (np.array([-HALF, BAR_Y - BAR / 2.0, BAR_Z - BAR / 2.0]), np.array([HALF, BAR_Y + BAR / 2.0,
                                                                            BAR_Z + BAR / 2.0]))
    return [("upright", up), ("crossbar", bar)]


def blocks():
    """The generated points (blocks): POST_CROSSBAR_Y, POST_BEHIND, POST_THICK, POST_BAR, POST_HALF, POST_TOP_Y."""
    return dict(POST_CROSSBAR_Y=BAR_Y / 16.0, POST_BEHIND=POST_Z / 16.0, POST_THICK=THICK / 16.0, POST_BAR=BAR / 16.0,
                POST_HALF=HALF / 16.0, POST_TOP_Y=TOP / 16.0)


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
