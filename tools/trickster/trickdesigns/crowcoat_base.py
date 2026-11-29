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
import numpy as np

from firekit import fmats as F
from trickkit import tmats as T
from trickkit import tparts as P

NECK_Y = 74.0
HAT_Y = 96.0
HAT_UNDER = HAT_Y - 0.5
HEAD_C = np.array([0.0, 86.5, -0.5])
HEAD_SPACE = np.array([8.5, 9.0, 6.5])
COLLAR_BACK = 4.5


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
    s.seg((8.5, 72.0, -7.0), (-8.0, 48.5, -6.4), 4, 1, "sash", side=(0.8, 0.6, 0.0))
    knot = np.array([-8.5, 47.5, -6.6])
    s.box(knot, (4, 4, 2), "sash")
    for dx, L in ((-1.0, 12.0), (1.5, 9.0)):
        s.seg(knot + np.array([dx, -1.0, -0.2]), knot + np.array([dx * 2.0, -L, -0.8]), 2, 1, "sash_rag",
              side=(1, 0, 0))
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

    # The high open collar, lit from within: a tall back, flared sides, lapels folded open at the front.
    s.plate((0.0, 81.0, 5.5), (0, 0, 1), (0, 1, 0), 14, 16, 2, "collar")
    s.plate((0.0, 81.0, 4.2), (0, 0, 1), (0, 1, 0), 11, 13, 1, "void")
    for sg in (1.0, -1.0):
        s.plate((sg * 6.8, 79.5, 1.5), (sg, 0.0, 0.0), (sg * 0.25, 1.0, 0.0), 10, 12, 2, "collar")
        s.plate((sg * 6.0, 77.5, -4.2), (sg * 0.9, 0.0, -1.0), (sg * 0.35, 1.0, 0.0), 5, 8, 2, "collar")
    s.box((0.0, 76.0, 1.0), (10, 5, 9), "void")          # (narrower than the back's dark: no shared faces)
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


def materials():
    """The coat's materials (a version adds its head's: `mats = base.materials(); mats.update({...})`)."""
    return {
        "coat": T.cloth(T.COAT_GREEN, seed=5601, holes=0.04),
        "tail": T.cloth(T.COAT_GREEN, seed=5603, ragged=1.0, holes=0.15),
        "button": T.metal(F.BRASS, seed=5605, rust=0.3),
        "sash": T.cloth(T.BLOOD, seed=5607, folds=0.5),
        "sash_rag": T.cloth(T.BLOOD, seed=5609, ragged=1.0),
        "mantle": T.cloth(T.SOOT, seed=5611, holes=0.05),
        "mantle_rag": T.cloth(T.SOOT, seed=5613, ragged=1.0, holes=0.1),
        "epaulette": T.metal(F.BRASS, seed=5615, rust=0.5),
        "fringe": T.shag(T.MOLD_PALE, seed=5617),
        "collar": T.cloth(T.COAT_GREEN, seed=5619, folds=0.4),
        "void": T.mouth(seed=5621),
        "innerglow": T.glowing(T.TOXIC, seed=5623, base_pal=T.MOUTH),
        "eye": T.eye(T.EYE_TOXIC, seed=5625),
        "mist": T.glowing(T.OOZE, seed=5627),
        "hat": T.cloth(T.STRAW_DEAD, seed=5629, folds=0.5, holes=0.08),
        "hatband": T.cloth(T.BLOOD, seed=5631),
        "cuff": T.cloth(T.BONE_DARK, seed=5633),
        "chain": T.metal(T.IRON, seed=5635, rust=0.8),
        "lantern": T.metal(T.RUST, seed=5637, rust=0.9),
        "glass": T.glass(seed=5639),
        "flame": T.glowing(T.TOXIC, seed=5641),
        "straw": T.shag(T.STRAW_DEAD, seed=5643),
        "crow": T.feathers(T.FEATHER_BLACK, seed=5645),
        "beak": T.solid(T.BEAK, seed=5647),
        "crow_eye": T.eye(T.EYE_RED, seed=5649),
        **crowkit.materials(),
    }
