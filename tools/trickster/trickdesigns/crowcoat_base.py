"""
The Coat of Crows, round 3's base (not a design itself: build.py reads only tNN_*.py): round 2's 5G, the user's pick for
the boss ("I like 5G but you need an evil scarecrow face in the center"), with a slot for a head in its collar. Each
round 3 version (t05_g<N>_*.py) passes its own `face` to build(): an evil scarecrow head sitting in the empty collar,
under the hovering straw hat.

The head slot (Bedrock units; front -z, own left +x):
  HEAD_C       the middle of the space for the head
  HEAD_SPACE   its half sizes (x, y, z) at its widest, from inside the collar up to the hat's brim; a head may come out
               past its front (a snout, a beak, a jaw) but should stay inside the rest. Below y 85.5 the head is inside
               the collar's flared sides: keep it at most about 6 wide each side there (they lean out as they rise)
  HAT_UNDER    the underside of the hat's brim: a head's top MUST touch it (within 0.3), or the hat and its crows
               float free (nothing else holds them up now); a blob of radius 9 at HEAD_C does
  COLLAR_BACK  the inner face of the collar's tall back (a head's back may press into it by a unit or so)
The collar's flared sides stand at x = +-5.8 inside, its lapels at the front from y 73.5 to 81.5; the dark inside of the
coat (its "void") shows under the head between the lapels.
"""
import math

import numpy as np

from firekit import fmats as F
from trickkit import tmats as T
from trickkit import tparts as P
from trickkit import tailor as TL

NECK_Y = 74.0
HAT_Y = 96.0
HAT_UNDER = HAT_Y - 0.5
HEAD_C = np.array([0.0, 86.5, -0.5])
HEAD_SPACE = np.array([8.5, 9.0, 6.5])
COLLAR_BACK = 4.5

# His gourd bombs on the rope bandolier: (where its twine ties on, its middle). Two on the rope across his chest and
# belly, one hanging from the knot at his right hip.
BOMB_R = (3.1, 2.7, 3.1)
BOMBS = [
    ((1.6, 62.1, -7.4), (1.9, 58.5, -10.5)),
    ((-2.4, 56.5, -7.3), (-2.7, 52.8, -10.3)),
    ((-8.4, 46.0, -7.4), (-8.7, 41.6, -10.0)),
]


def bomb(s, tie, c):
    """A little rotten gourd bomb: a ribbed rind spotted with mould, a crack of poison light, a curled dead stem, tied
    to the rope by a twist of twine."""
    rx, ry, rz = BOMB_R
    s.blob(c, BOMB_R, "bomb_rind", slices=3)
    for k in range(4):
        a = 2.0 * math.pi * (k + 0.5) / 4.0
        out = np.array([math.sin(a), 0.0, math.cos(a)])
        p = c + out * (rx - 0.3)
        s.seg(p + np.array([0.0, ry * 0.55, 0.0]), p - np.array([0.0, ry * 0.55, 0.0]), 1, 1, "bomb_rib",
              side=np.cross(out, [0.0, 1.0, 0.0]))
    # (a short crack of poison light low on its front, not across it)
    s.seg(c + np.array([0.6, 0.2, -rz - 0.05]), c + np.array([-0.4, -1.3, -rz + 0.15]), 1, 1, "bomb_glow",
          side=(1.0, 0.0, 0.0))
    top = c + np.array([0.0, ry, 0.0])
    s.seg(top - np.array([0.0, 0.6, 0.0]), top + np.array([0.3, 1.2, 0.0]), 1, 1, "bomb_stem")
    s.seg(tie, top + np.array([0.0, 0.4, 0.0]), 1, 1, "bomb_tie", side=(1.0, 0.0, 0.0))


def build(s, face=None, collar_eyes=False, collar_crow=False, wisps=False):
    """
    The coat, its hat and its crows; `face(s)` (if given) adds the head in its collar. `collar_eyes`, `collar_crow` and
    `wisps` put back round 2's eyes in the empty collar, the crow peering out of it and the mist holding the hat up (off
    for a head: the head holds the hat; the wisps ran up through the hat's brim).
    """
    # The coat's body: hollow, but stuffed with nothing but light; its skirts and long tails fading to rags.
    s.tube([(0.0, 44.0, 0.0), (0.0, 58.0, 0.0), (0.0, NECK_Y, 0.5)], [18.0, 20.0, 24.0], "coat",
           depths=[11.0, 12.0, 13.0])
    P.tatters(s, (-9.0, 46.0, 5.5), (9.0, 46.0, 5.5), 46.0, 30.0, 5, "tail", n=4, out=(0, 0, 1), seed=11)
    P.tatters(s, (-8.5, 46.0, -5.0), (8.5, 46.0, -5.0), 46.0, 16.0, 4, "tail", n=4, seed=13)
    for sg in (1.0, -1.0):
        P.tatters(s, (sg * 9.5, 46.0, -3.0), (sg * 9.5, 46.0, 4.0), 46.0, 22.0, 3, "tail", n=2, out=(sg, 0, 0),
                  seed=15)
    # Two rows of brass buttons, a blood-red sash from its left shoulder to its right hip, knotted there.
    for sg in (1.0, -1.0):
        for k in range(5):
            y = 47.0 + k * 5.5
            z = -6.05 if y < 58.0 else -6.55
            s.box((sg * 4.0, y, z), (2, 2, 1), "button")
    # (the user, November 29, 2026: the red sash went ("I dunno if I like that red cross across his body") and his
    # rotten pumpkin bombs hang on his body instead ("have the bombs attached to his skeleton"): a frayed rope
    # bandolier from his left shoulder to his right hip, knotted there, three little gourd bombs tied on it. The rig
    # still calls the rope "sash", its knot "sash_knot" and its frayed ends "sash_rag"; each bomb is its own part,
    # bomb_<k> (the lob plucks one).)
    s.seg((8.5, 72.0, -7.2), (-8.0, 48.5, -6.6), 2, 2, "sash", side=(0.8, 0.6, 0.0))
    knot = np.array([-8.5, 47.5, -6.9])
    s.box(knot, (3, 3, 2), "sash")
    for dx, L in ((-0.8, 8.0), (1.2, 5.5)):
        s.seg(knot + np.array([dx, -1.0, -0.2]), knot + np.array([dx * 1.6, -L, -0.6]), 1, 1, "sash_rag",
              side=(1, 0, 0))
    for k, (tie, c) in enumerate(BOMBS):
        bomb(s.part(f"bomb_{k}"), np.array(tie), np.array(c))
    # A short mantle cape over the shoulders, its hem in tatters.
    # (set back, so it shows over the shoulders and down the back, not across the chest)
    s.tube([(0.0, 62.0, 3.5), (0.0, NECK_Y + 1.0, 3.0)], [30.0, 25.0], "mantle", depths=[11.0, 10.0])
    P.tatters(s, (-13.0, 62.5, 6.4), (13.0, 62.5, 6.4), 62.5, 9.0, 4, "mantle_rag", n=6, out=(0, 0, 1), seed=17)
    for sg in (1.0, -1.0):
        P.tatters(s, (sg * 14.0, 62.5, 1.0), (sg * 14.0, 62.5, 5.5), 62.5, 6.0, 3, "mantle_rag", n=2,
                  out=(sg, 0, 0), seed=19)
    # Epaulettes of tarnished brass with mouldy fringes.
    for sg in (1.0, -1.0):
        ep = np.array([sg * 11.5, NECK_Y + 0.5, 1.5])
        s.box(ep, (8, 2, 9), "epaulette")
        for k in range(5):
            o = ep + np.array([sg * 4.0, -1.0, -3.6 + k * 1.8])
            s.seg(o, o + np.array([sg * 0.6, -5.0 - (k % 2) * 1.5, 0.0]), 1, 1, "fringe")

    # The high open collar, lit from within: a tall back, flared sides, a low band across the front under the chin,
    # and lapels folded down flat onto the chest (the user, November 29, 2026: the old angled lapel panels and the dark
    # box between them looked like "a bunch of boxes that don't look like they are supposed to be together").
    s.plate((0.0, 81.0, 5.5), (0, 0, 1), (0, 1, 0), 14, 16, 2, "collar")
    s.plate((0.0, 81.0, 4.2), (0, 0, 1), (0, 1, 0), 11, 13, 1, "void")
    for sg in (1.0, -1.0):
        s.plate((sg * 6.8, 79.5, 1.5), (sg, 0.0, 0.0), (sg * 0.25, 1.0, 0.0), 10, 12, 1, "collar")
        # the front band, from the side's front edge round to the middle (two pieces meeting under the chin)
        s.seg((sg * 6.6, 75.2, -3.4), (sg * 0.2, 75.2, -5.3), 3, 1, "collar", side=(0, 1, 0), tag="band")
        # the lapel: folded down from the collar's foot onto the chest, flat on it, narrowing to its point
        s.seg((sg * 6.9, 74.3, -6.35), (sg * 3.9, 71.6, -6.35), 3, 1, "collar", side=(0, 0, 1), tag="flap")
    s.box((0.0, 75.5, 1.0), (10, 4, 9), "void")          # (narrower than the back's dark: no shared faces)
    s.box((0.0, 78.8, 1.0), (9, 1, 7), "innerglow")
    if collar_eyes:
        # Two eyes hanging in the dark inside the collar (set on the dark of its back, so they look out through it).
        for sg in (1.0, -1.0):
            s.box((sg * 2.6, 83.0, 3.4), (3, 2, 1), "eye")
    if wisps:
        # Wisps of glowing mist rising out of the collar's sides, holding the hat up (they end under the brim).
        for k, (x, z, sway) in enumerate(((-4.5, 0.0, -1.2), (4.5, 0.5, 1.2), (-4.0, 3.0, -0.8), (4.0, 2.5, 0.9),
                                          (-4.2, -2.0, 1.0), (4.3, -1.8, -1.0))):
            base = np.array([x, 78.5, z])
            top = np.array([x * 1.5, HAT_UNDER - 0.6, z * 1.3])
            mid = (base + top) / 2.0 + np.array([sway, 0.0, sway * 0.4])
            s.curve([base, mid, top], 4, [1.0, 1.0], "mist")
    if face is not None:
        # (on the `head` bone when the boss is rigged, tools/trickster/mobs.py; a statue's part() is the statue itself)
        hs = s.part("head")
        face(hs)
        P.settle_faces(hs)         # (no face piece may share a plane with anything: it would flicker, then swell)
    # The wide hat floating over the empty collar.
    hat_c = np.array([0.0, HAT_Y, 0.5])
    P.brim_hat(s, hat_c, 34, 31, crown=(8.0, 4.0, 7.5), mat="hat", band="hatband", droop=2.0)
    for k, x in enumerate((-14.0, -8.0, 3.0, 10.0)):
        top = hat_c + np.array([x, -0.6, -15.3])
        s.seg(top, top + np.array([0.4, -3.0 - (k % 2) * 1.5, -0.3]), 2, 1, "hat", side=(1, 0, 0))

    # Empty sleeves held out before it, long fingers of glowing mist reaching out of their cuffs.
    for sg in (1.0, -1.0):
        sh = np.array([sg * 11.0, 71.0, 1.0])
        el = np.array([sg * 19.0, 66.0, -3.0])
        cuff = np.array([sg * 27.0, 63.0, -9.0])
        s.tube([sh, el, cuff], [8.0, 7.5, 7.5], "coat")
        d = cuff - el
        d /= np.linalg.norm(d)
        s.ring(cuff + d * 0.5, d, 3.8, 2, 2, "cuff", n=8)
        s.plate(cuff + d * 0.8, d, (0, 1, 0), 5, 5, 1, "void")   # (just past the sleeve's end face, not in its plane)
        P.straw_burst(s, cuff + d * 0.3 + np.array([0.0, -2.5, 0.0]), (d[0], -1.0, d[2]), n=5, length=5.5,
                      seed=int(sg + 21))
        side = np.cross(d, [0.0, 1.0, 0.0])
        side /= np.linalg.norm(side)
        for k, (a, b) in enumerate(((-1.5, 1.0), (-0.5, 1.5), (0.5, 1.2), (1.5, 0.6))):
            start = cuff + d * 1.0 + side * a + np.array([0.0, b - 0.5, 0.0])
            p1 = start + d * 5.0 + side * a * 0.8 + np.array([0.0, 0.5, 0.0])
            p2 = p1 + d * 4.0 + side * a * 0.6 + np.array([0.0, -3.0 - k % 2, 0.0])
            p3 = p2 + d * 1.5 + np.array([0.0, -2.5, 0.0])
            # (each finger on its own bones when rigged: mist_l0 ... mist_r3)
            s.part(f"mist_{'l' if sg > 0 else 'r'}{k}").curve([start, p1, p2, p3], 4, [1.5, 1.0], "mist")
    # A rusty lantern hanging on a chain from its left cuff, poison light inside.
    top = np.array([27.0, 59.5, -9.0])
    links = [top + np.array([0.0, -2.0 * k, 0.0]) for k in range(6)]
    for k, (a, b) in enumerate(zip(links[:-1], links[1:])):
        s.seg(a, b + np.array([0.0, -0.4, 0.0]), 2 if k % 2 else 1, 1 if k % 2 else 2, "chain")
    lc = np.array([27.0, 43.0, -9.0])
    s.box(lc + np.array([0.0, 6.5, 0.0]), (7, 2, 7), "lantern")     # (wider than the posts: no shared faces)
    s.box(lc + np.array([0.0, 8.0, 0.0]), (3, 1, 3), "lantern")
    s.box(lc + np.array([0.0, -5.5, 0.0]), (7, 1, 7), "lantern")
    for sx in (1.0, -1.0):
        for sz in (1.0, -1.0):
            s.box(lc + np.array([sx * 2.5, 0.5, sz * 2.5]), (1, 11, 1), "lantern")
    for n in ((0, 0, -1), (0, 0, 1), (1, 0, 0), (-1, 0, 0)):
        nv = np.array(n, dtype=float)
        side = abs(n[0]) > 0
        # (the side panes narrower and shorter, so no two panes' faces meet in one plane)
        s.plate(lc + nv * 2.3 + np.array([0.0, 0.5, 0.0]), nv, (0, 1, 0), 3 if side else 4, 9 if side else 10, 1,
                "glass")
    s.blob(lc + np.array([0.0, 0.0, 0.0]), (1.5, 2.5, 1.5), "flame", slices=2)
    tailoring(s)
    crows(s, collar_crow)


from trickkit import crowkit  # noqa: E402  (the Plague Crow: the flock below and the mob are one crow)

# The flock: where each crow perches, (feet (Bedrock units), facing (degrees, tparts.facing: positive turns its beak to
# the coat's own left), crowkit pose, the part of the coat it sits on: "body", "hat", "arm_l", "arm_r", "fore_l",
# "fore_r", "lantern"). Each crow's feet stand ON its surface (measured from the coat's own boxes: the mantle over the
# epaulettes at 75.9, the hat's brim at 96.45 and its crown at 104.55, the sleeves' tops, the lantern's lid at 50.45).
# The boss's animator makes crow_<i>'s bones from crowkit.crow_bones and the game launches crow i from its root.
PERCHES = [
    ((12.5, 75.95, 1.5), 50.0, "perched", "body"),         # 0: its left shoulder, looking out over the field
    ((-12.5, 75.94, 1.0), -30.0, "alert", "body"),         # 1: its right shoulder
    ((12.5, 96.45, -7.5), 25.0, "perched", "hat"),         # 2: the brim, front left
    ((-12.0, 96.45, -7.0), -70.0, "lookback", "hat"),      # 3: the brim, front right, looking back over its shoulder
    ((0.5, 96.45, -13.0), 0.0, "hunched", "hat"),          # 4: the brim's front edge, hunched, glaring down
    ((10.0, 96.45, 10.0), 150.0, "perched", "hat"),        # 5: the brim, back left, watching behind
    ((-11.0, 96.45, 9.0), -120.0, "alert", "hat"),         # 6: the brim, back right
    ((0.0, 104.55, 0.0), 15.0, "alert", "hat"),            # 7: on top of the hat's crown
    ((22.5, 69.24, -5.6), 75.0, "perched", "fore_l"),      # 8: its left forearm, facing out towards the cuff
    ((-22.5, 69.39, -5.6), -100.0, "wings_ajar", "fore_r"),  # 9: its right forearm, wings ajar, about to go
    ((27.0, 50.45, -11.8), 90.0, "hunched", "lantern"),    # 10: on the lantern's lid, beside its chain
]


def crows(s, collar_crow=False):
    """
    Its crows: the Plague Crow (trickkit/crowkit.py) at every perch in PERCHES, each drawn on s.part(f"crow_{i}_...")
    (a statue's part() is the statue itself; the boss's rig puts each part on that crow's own bone). `collar_crow`:
    round 2's crow peering out of the empty collar (no face: the old small crow).
    """
    for i, (at, yaw, pose, _sits) in enumerate(PERCHES):
        crowkit.crow(s, at, yaw, pose=pose, prefix=f"crow_{i}", rig="simple")
    if collar_crow:
        P.crow(s, (-4.2, 76.0, 0.5), -30.0, k=0.85, legs=False)


# The coat's tailoring, painted by where it sits (trickkit/tailor.py sewn(): (point, normal, along, facing, lo, hi)):
# the waist seam round it, a seam down the middle of its back, one down each side, round each sleeve at the shoulder.
_ARM = np.array([8.0, -5.0, -4.0]) / np.linalg.norm([8.0, -5.0, -4.0])
COAT_SEAMS = [
    ((0.0, 58.0, 0.0), (0, 1, 0), (1, 0, 1), None, -30.0, 30.0),
    ((0.0, 50.0, 6.0), (1, 0, 0), (0, 1, 0), (0, 0, 1), -8.0, 11.0),
    ((9.5, 58.0, 0.0), (0, 0, 1), (0, 1, 0), (1, 0, 0), -16.0, 18.0),
    ((-9.5, 58.0, 0.0), (0, 0, 1), (0, 1, 0), (-1, 0, 0), -16.0, 18.0),
    ((13.0, 69.8, -0.1), tuple(_ARM), (1, 0, 0), None, -0.5, 6.0),
    ((-13.0, 69.8, -0.1), tuple(_ARM * np.array([-1.0, 1.0, 1.0])), (-1, 0, 0), None, -0.5, 6.0),
]
# Patches sewn over its worn places: (centre, normal, u, (half u, half v), palette, seed)
COAT_PATCHES = [
    ((9.6, 51.0, 0.0), (1, 0, 0), (0, 0, 1), (2.5, 3.5), T.BURLAP, 5701),
    ((-11.1, 61.5, -0.5), (-1, 0, 0), (0, 0, 1), (2.5, 2.5), T.SOOT, 5703),
    ((-3.6, 50.0, 6.2), (0, 0, 1), (1, 0, 0), (2.5, 3.0), T.BURLAP_DARK, 5705),
    ((0.5, 51.5, -6.2), (0, 0, -1), (1, 0, 0), (2.5, 3.0), T.BURLAP_DARK, 5707),
]
# The mantle quilted in rows, a seam down its back, two patches.
MANTLE_SEAMS = [((0.0, 68.0, 8.5), (1, 0, 0), (0, 1, 0), (0, 0, 1), -8.0, 8.0)]
# ...and trimmed with tarnished braid round its foot and across its shoulders.
MANTLE_BRAIDS = [((0.0, 62.0, 0.0), (0, 1, 0), (1, 0, 1), None, -30.0, 30.0),
                 ((0.0, 74.5, 0.0), (0, 1, 0), (1, 0, 1), None, -30.0, 30.0)]
# The hem's tails: a seam where they hang from the coat, and patches on the long ones.
TAIL_SEAMS = [((0.0, 45.0, 0.0), (0, 1, 0), (1, 0, 1), None, -30.0, 30.0)]
TAIL_PATCHES = [
    ((-3.0, 34.0, 6.5), (0, 0, 1), (1, 0, 0), (2.0, 2.5), T.BURLAP_DARK, 5713),
    ((4.5, 26.0, 6.5), (0, 0, 1), (1, 0, 0), (2.0, 2.5), T.SOOT, 5715),
    ((2.0, 38.5, -5.5), (0, 0, -1), (1, 0, 0), (2.0, 2.5), T.BURLAP, 5717),
    ((-10.0, 36.0, 0.5), (-1, 0, 0), (0, 0, 1), (2.0, 2.5), T.BURLAP_DARK, 5719),
]
MANTLE_PATCHES = [
    ((2.6, 64.8, 8.55), (0, 0, 1), (1, 0, 0), (1.8, 1.8), T.COAT_GREEN, 5711),
    ((11.0, 68.0, 6.7), (0, 0, 1), (1, 0, 0), (1.8, 2.5), T.BURLAP_DARK, 5709),
]


def _sleeve_frame(sg, t, upper):
    """A point on a sleeve's middle line (t of the way along its upper arm or forearm) and the sleeve's own directions
    there: along it (to the cuff), its front (level, forwards) and its top (up). sg +1 its left sleeve, -1 its right."""
    k = np.array([sg, 1.0, 1.0])
    sh, el, cuff = np.array([11.0, 71.0, 1.0]) * k, np.array([19.0, 66.0, -3.0]) * k, np.array([27.0, 63.0, -9.0]) * k
    p0, p1 = (sh, el) if upper else (el, cuff)
    along = (p1 - p0) / np.linalg.norm(p1 - p0)
    front = np.cross([0.0, 1.0, 0.0], along)
    front /= np.linalg.norm(front)
    front = -front if front[2] > 0 else front
    top = np.cross(along, front)
    top = -top if top[1] < 0 else top
    return p0 + (p1 - p0) * t, along, front, top / np.linalg.norm(top)


def _strand(s, a, b, mat, tag):
    """One straw (1 x 1) from a to b, tagged so it's painted as straw whatever material routes it."""
    s.seg(np.asarray(a, dtype=float), np.asarray(b, dtype=float), 1, 1, mat, tag=tag)


def tailoring(s):
    """
    The coat's tailoring (round 4 of its detail, the user, November 29, 2026: "make it the same level of detail
    everywhere"): pleats, patches, pocket flaps, a half-belt and vent at the back, brass on the epaulettes and a medal on
    the sash, straw poking out of its seams, a crow's feather and straws in the hat, feet under the lantern. Every box
    keeps the material of what it sits on, so the boss's rig (trickmobs/rig.py) puts it on that part's bone, and gets
    its own look from its tag (materials(): trickkit/tailor.py tagged()). Nothing here moves a part, and the crows'
    perches stay clear.
    """
    # The mantle: two pleats down its back and a sackcloth patch sewn on between them (on the body).
    zb = lambda y: 8.55 - (y - 66.0) * 0.0375 + 0.3          # (its back's face, tilting in as it rises, and 0.3 out)
    for x in (-5.5, 5.5):
        s.seg((x, 61.2, zb(61.2)), (x, 75.6, zb(75.6)), 2, 1, "mantle", side=(1, 0, 0), tag="pleat")
    s.box((-2.5, 70.0, zb(70.0) - 0.05), (3, 3, 1), "mantle", tag="patch")
    # The epaulettes: a raised brass rim along each one's front edge and two studs on its face.
    for sg in (1.0, -1.0):
        s.box((sg * 11.5, 75.9, -2.95), (9, 1, 1), "epaulette")   # (clear of its face, which the flicker fix swells)
        for x in (9.5, 13.5):
            s.box((sg * x, 74.5, -3.2), (1, 1, 1), "epaulette")
    # The collar's tall back: a buttoned tab across it (on the body, like the collar).
    s.box((0.0, 84.0, 6.8), (8, 2, 1), "collar", tag="flap")
    for sg in (1.0, -1.0):
        s.box((sg * 3.0, 84.0, 7.45), (1, 1, 1), "collar", tag="brass")
    # The chest: a pocket flap with a brass button on its right breast; a brass medal with a poison-green stone on the
    # sash where it crosses its left breast.
    s.box((-5.2, 66.0, -6.35), (4, 2, 1), "coat", tag="flap")
    s.box((-5.2, 65.6, -6.95), (1, 1, 1), "coat", tag="brass")
    s.box((4.3, 66.0, -7.65), (3, 3, 1), "button")
    s.box((4.3, 66.0, -8.3), (1, 1, 1), "innerglow")
    # The skirt: a pocket flap over each hip, straw spilling out of its left pocket.
    for sg in (1.0, -1.0):
        s.box((sg * 7.8, 53.0, -3.8), (3, 2, 1), "coat", tag="flap")
    for a, b in (((7.2, 52.2, -3.3), (6.6, 48.6, -5.6)), ((7.9, 52.2, -3.3), (8.4, 48.2, -5.2)),
                 ((8.4, 52.3, -3.3), (9.2, 49.4, -5.0))):   # (|x| <= 9: on the skirt, not the sleeve)
        _strand(s, a, b, "coat", "straw")
    # Its back: a half-belt across the waist with a brass button at each end, a vent below it, straw bursting out of a
    # split seam beside the vent.
    s.box((0.0, 56.0, 6.5), (12, 3, 1), "coat", tag="flap")
    for sg in (1.0, -1.0):
        s.box((sg * 4.8, 56.0, 7.2), (2, 2, 1), "button")
    s.box((1.0, 50.5, 6.5), (3, 7, 1), "coat", tag="flap")
    o = np.array([5.5, 52.5, 5.9])
    for d, L in (((0.3, -0.5, 1.0), 4.6), ((0.6, -0.25, 1.0), 4.0), ((0.05, -0.85, 1.0), 4.4), ((0.35, -0.1, 1.0), 3.4)):
        d = np.array(d) / np.linalg.norm(d)
        _strand(s, o, o + d * L, "coat", "straw")
    # Its sides: straw out of the side seams (on "button": the rig routes that by height alone, so it swings with the
    # skirt).
    for sg in (1.0, -1.0):
        for y, d, L in ((50.0, (1.0, -0.7, 0.25), 4.2), (54.5, (1.0, -0.35, -0.3), 3.4)):
            o = np.array([sg * 9.1, y, 0.3])
            d = np.array([sg * d[0], d[1], d[2]]) / np.linalg.norm(d)
            _strand(s, o, o + d * L, "button", "straw")
    # The sleeves: a patch on each upper arm's front, another on each forearm's back near the elbow; straw out of the
    # seam under its left forearm (its right hand is left clear for the scythe).
    for sg in (1.0, -1.0):
        a, along, front, top = _sleeve_frame(sg, 0.5, True)
        c = a + front * 4.3
        s.seg(c - along * 2.5, c + along * 2.5, 4, 1, "coat", side=top, tag="patch")
        a, along, front, top = _sleeve_frame(sg, 0.4, False)
        c = a - front * 4.4
        s.seg(c - along * 2.5, c + along * 2.5, 4, 1, "coat", side=top, tag="patch2")
    a, along, front, top = _sleeve_frame(1.0, 0.45, False)
    o = a - top * 3.7
    for d, L in (((0.25, -1.0, 0.15), 4.5), ((-0.1, -1.0, -0.25), 4.0), ((0.5, -1.0, -0.1), 3.5)):
        d = np.array(d) / np.linalg.norm(d)
        _strand(s, o, o + d * L, "coat", "straw")
    # The hat: a crow's feather tucked in its band, a sackcloth patch on its crown, a tarnished buckle, straws poking out
    # of its brim (all "hatband": the rig puts that on the hat whatever its size).
    s.seg((8.2, 97.6, 0.8), (10.8, 101.5, 2.0), 2, 1, "hatband", side=(0, 0, 1), tag="feather")
    s.seg((10.6, 101.2, 1.9), (12.6, 105.5, 3.4), 2, 1, "hatband", side=(0, 0, 1), tag="feather")
    s.seg((8.0, 97.0, 0.7), (9.2, 99.4, 1.3), 1, 1, "hatband", tag="quill")
    s.box((-7.75, 100.6, 1.0), (1, 2, 3), "hatband", tag="patch")
    s.box((3.0, 97.5, -7.85), (3, 3, 1), "hatband", tag="brass")
    for a, b in (((16.0, 96.1, -1.5), (19.0, 95.55, -0.9)), ((16.0, 96.1, 4.0), (18.6, 95.6, 4.9)),
                 ((-16.0, 96.1, -2.0), (-19.0, 95.6, -2.5)), ((-16.0, 96.1, 3.0), (-18.4, 95.55, 3.8)),
                 ((-4.0, 96.1, 15.0), (-3.4, 95.55, 18.0)), ((2.5, 96.1, 15.0), (2.0, 95.6, 17.6)),
                 ((-4.5, 96.05, -14.0), (-4.0, 95.6, -17.0)), ((6.0, 96.05, -14.0), (6.6, 95.55, -16.6)),
                 ((14.0, 95.7, -4.0), (14.4, 92.6, -4.5)), ((-14.0, 95.7, 5.0), (-14.5, 92.9, 5.4))):
        _strand(s, a, b, "hatband", "straw")
    # The lantern: four little feet under it.
    for sx in (1.0, -1.0):
        for sz in (1.0, -1.0):
            s.box((27.0 + sx * 2.6, 36.6, -9.0 + sz * 2.6), (1, 1, 1), "lantern")


def bomb_materials():
    """The gourd bombs' look: the rotten gourd he lobs (trickmobs/rig.py's), and twine."""
    try:
        from trickmobs.rig import gourd_materials
        g = gourd_materials()
        rind, rib, glow, stem = g["gourd_rind"], g["gourd_rib"], g["gourd_glow"], g["gourd_stem"]
    except ImportError:
        rind = rib = T.solid(T.GOURD, seed=5691, idx=2.4)
        glow = T.glowing(T.TOXIC, seed=5692, base_pal=T.GOURD)
        stem = T.solid(T.WOOD_ROT, seed=5693, idx=1.4)
    return {"bomb_rind": rind, "bomb_rib": rib, "bomb_glow": glow, "bomb_stem": stem,
            "bomb_tie": T.shag(T.STRAW_DEAD, seed=5694)}


def materials():
    """The coat's materials (a version adds its head's: `mats = base.materials(); mats.update({...})`)."""
    coat = TL.weathered(TL.sewn(T.cloth(T.COAT_GREEN, seed=5601, holes=0.04), COAT_SEAMS, under_seams=True,
                                patches=COAT_PATCHES, seed=5651),
                        mould=0.55, mould_low=43.0, mould_high=53.0, inside_below=46.0, seed=5653)
    return {
        "coat": TL.tagged(coat, {
            "patch": TL.stitched(TL.weathered(T.cloth(T.BURLAP, seed=5655, folds=0.6), seed=5656)),
            "patch2": TL.stitched(TL.weathered(T.cloth(T.SOOT, seed=5657, folds=0.6), seed=5658)),
            "flap": TL.stitched(TL.weathered(T.cloth(T.COAT_GREEN, seed=5659, folds=0.3), fade=0.2, seed=5660),
                                min_face=2.0),
            "straw": T.shag(T.STRAW_DEAD, seed=5661),
            "brass": T.metal(F.BRASS, seed=5662, rust=0.35),
        }),
        "tail": TL.weathered(TL.sewn(T.cloth(T.COAT_GREEN, seed=5603, ragged=1.0, holes=0.15), TAIL_SEAMS,
                                     patches=TAIL_PATCHES, seed=5689),
                             mould=0.6, mould_low=18.0, mould_high=40.0, seed=5663),
        "button": TL.tagged(T.metal(F.BRASS, seed=5605, rust=0.3), {"straw": T.shag(T.STRAW_DEAD, seed=5685)}),
        # (the rope bandolier, its frayed ends and the bombs on it)
        "sash": TL.weathered(T.woven(T.STRAW_DEAD, seed=5607, strand=1.0, mold=0.2), grime=0.35, seed=5665),
        "sash_rag": TL.weathered(T.shag(T.STRAW_DEAD, seed=5609), grime=0.3, seed=5666),
        **bomb_materials(),
        "mantle": TL.tagged(
            TL.weathered(TL.sewn(T.cloth(T.SOOT, seed=5611, holes=0.05), MANTLE_SEAMS, patches=MANTLE_PATCHES,
                                 braids=MANTLE_BRAIDS, seed=5667), under_pal=TL.LINING, seed=5668),
            {"patch": TL.stitched(TL.weathered(T.cloth(T.BURLAP_DARK, seed=5669, folds=0.6), seed=5670)),
             "pleat": TL.weathered(T.cloth(T.SOOT, seed=5671, folds=0.2), under_pal=TL.LINING, seed=5672)}),
        "mantle_rag": TL.weathered(T.cloth(T.SOOT, seed=5613, ragged=1.0, holes=0.1), seed=5673),
        "epaulette": T.metal(F.BRASS, seed=5615, rust=0.5),
        "fringe": T.shag(T.MOLD_PALE, seed=5617),
        "collar": TL.tagged(
            TL.stitched(TL.weathered(T.cloth(T.COAT_GREEN, seed=5619, folds=0.4), mildew=0.03, seed=5674), min_face=4.0),
            {"flap": TL.stitched(TL.weathered(T.cloth(T.COAT_GREEN, seed=5686, folds=0.3), fade=0.2, seed=5687),
                                 min_face=2.0),
             "band": TL.weathered(T.cloth(T.COAT_GREEN, seed=5689, folds=0.2), fade=0.15, seed=5690),
             "brass": T.metal(F.BRASS, seed=5688, rust=0.4)}),
        "void": T.mouth(seed=5621),
        "innerglow": T.glowing(T.TOXIC, seed=5623, base_pal=T.MOUTH),
        "eye": T.eye(T.EYE_TOXIC, seed=5625),
        "mist": T.glowing(T.OOZE, seed=5627),
        "hat": TL.weathered(T.woven(T.STRAW_DEAD, seed=5629, strand=2.0, mold=0.3), grime=0.2, stains=0.1,
                            mildew=0.03, seed=5675),
        "hatband": TL.tagged(TL.stitched(TL.weathered(T.cloth(T.BLOOD, seed=5631), mildew=0.0, seed=5676),
                                         thread=TL.TARNISH, min_face=3.0), {
            "straw": T.shag(T.STRAW_DEAD, seed=5677),
            "patch": TL.stitched(TL.weathered(T.cloth(T.BURLAP_DARK, seed=5678, folds=0.6), seed=5679)),
            "feather": T.feathers(T.FEATHER_BLACK, seed=5680),
            "quill": T.solid(T.BONE, seed=5681, idx=3.0),
            "brass": T.metal(F.BRASS, seed=5682, rust=0.4),
        }),
        "cuff": TL.tagged(TL.stitched(TL.weathered(T.cloth(T.BONE_DARK, seed=5633), seed=5683)),
                          {"brass": T.metal(F.BRASS, seed=5684, rust=0.35)}),
        "chain": T.metal(T.IRON, seed=5635, rust=0.8),
        "lantern": T.metal(T.RUST, seed=5637, rust=0.9),
        "glass": T.glass(seed=5639),
        "flame": T.glowing(T.TOXIC, seed=5641),
        "straw": T.shag(T.STRAW_DEAD, seed=5643),
        "crow": T.feathers(T.FEATHER_BLACK, seed=5645),
        "beak": T.solid(T.BEAK, seed=5647),
        "crow_eye": T.eye(T.EYE_RED, seed=5649),
        **crowkit.materials(eyes="oily"),      # his crows are Blightwood's: oily green eyes (he lives there)
    }
