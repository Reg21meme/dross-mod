"""No. 10 Stumpgrin, the Old Stump of the Crossroads: a rotten stump with a knothole grin, root arms and an axe in its side."""
import math

import numpy as np

from blightkit import bparts
from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 10
ID = "stumpgrin"
NAME = "Stumpgrin"
TITLE = "the Old Stump of the Crossroads"
MOOD = "stump mimic"
GROUP = "mimics"
BLURB = ("A great rotten stump at the crossroads where Blightwood's dead fields meet, its top broken into jagged shards "
         "grown over with moss and little Blightcaps, bracket fungi stepping up its sides, a rusty axe still stuck in it "
         "from whoever tried to chop it down. A knothole on its front is a mouth full of splinter teeth with poison "
         "light deep inside, and two knotholes above it are eyes. It sits at the field's edge like any old stump; walk "
         "past and its roots tear out of the ground, two long root arms reach for you with twig claws, and its "
         "laughter creaks like a falling tree. About 3.6 blocks tall and 4 wide.")

FRONT_Z = -12.0
TOP_Y = 45.0


def build(s):
    # The trunk: a thick rounded stump, flaring at its foot, rotten heartwood showing in its broken top.
    s.rbox((0.0, 22.5, 2.0), (30, 45, 28), "bark", c=4)
    s.rbox((0.0, 4.0, 2.0), (36, 10, 34), "bark", c=4)
    s.box((0.0, TOP_Y - 0.5, 2.0), (24, 2, 22), "heartwood")
    # The broken top: jagged shards round the rim, moss over them, little Blightcaps growing.
    for k, (ang, h) in enumerate(((-150.0, 9.0), (-110.0, 13.0), (-70.0, 7.0), (-30.0, 11.0), (20.0, 6.0),
                                  (60.0, 12.0), (100.0, 8.0), (140.0, 14.0), (180.0, 10.0))):
        a = math.radians(ang)
        o = np.array([math.cos(a), 0.0, math.sin(a)])
        base = np.array([0.0, TOP_Y - 3.0, 2.0]) + o * np.array([11.5, 0.0, 10.5])
        s.cone(base, base + o * 2.5 + np.array([0.0, h, 0.0]), 6, "bark", w1=1.0)
    for x, z, w, d in ((-6.0, -4.0, 12, 8), (6.0, 7.0, 10, 9), (9.0, -5.0, 6, 6)):
        s.box((x, TOP_Y + 0.2, z), (w, 1, d), "moss")
    for x, z, h, r in ((-5.0, 6.0, 4.0, 3.5), (3.0, -6.0, 3.0, 2.5), (8.0, 4.0, 5.0, 3.0)):
        bparts.mushroom(s, (x, TOP_Y, z), h, r, cap_mat="cap", stem_mat="stem", gill_mat=None)
    # Moss creeping down its shoulders and front.
    s.plate((-9.0, 41.0, FRONT_Z - 0.3), (0, 0, -1), (0, 1, 0), 9, 6, 1, "moss")
    s.plate((14.5, 36.0, -2.0), (1, 0, 0), (0, 1, 0), 10, 12, 1, "moss")

    # Bracket fungi stepping up its sides and back.
    bparts.shelf(s, (15.5, 16.0, 4.0), (1, 0, 0.2), 10, 7, mat="shelf", thick=2.0)
    bparts.shelf(s, (15.5, 22.0, 9.0), (1, 0, 0.4), 7, 5, mat="shelf", thick=2.0)
    bparts.shelf(s, (-15.5, 12.0, 8.0), (-1, 0, 0.3), 9, 6, mat="shelf_rot", thick=2.0)
    bparts.shelf(s, (4.0, 28.0, 16.5), (0.2, 0, 1), 11, 7, mat="shelf", thick=2.0)
    bparts.shelf(s, (-5.0, 20.0, 16.5), (-0.2, 0, 1), 8, 5, mat="shelf_rot", thick=2.0)

    # Roots splayed into the ground all round.
    for k, ang in enumerate((-125.0, -55.0, 0.0, 55.0, 125.0, 180.0, 90.0)):
        a = math.radians(ang + 90.0)
        o = np.array([math.sin(a), 0.0, -math.cos(a)])
        start = np.array([0.0, 8.0, 2.0]) + o * 15.0
        mid = np.array([0.0, 4.0, 2.0]) + o * 22.0
        end = np.array([0.0, -1.0, 2.0]) + o * (28.0 + (k % 2) * 3.0)
        s.curve([start - o * 3.0, start, mid, end], 4, [7.0, 5.0, 3.0], "bark")

    # Two long root arms torn up out of its sides, arching over and reaching forward, twig claws spread.
    for sg in (1.0, -1.0):
        pts = [np.array([sg * 13.0, 30.0, 0.0]), np.array([sg * 20.0, 38.0, -3.0]), np.array([sg * 27.0, 36.0, -10.0]),
               np.array([sg * 29.0, 28.0, -18.0]), np.array([sg * 27.0, 22.0, -25.0])]
        s.curve(pts, 6, [6.0, 5.0, 3.5], "bark")
        hand = pts[-1]
        s.blob(hand, (3.0, 3.0, 3.0), "bark", slices=2)
        for k in range(4):
            a = math.radians(-45.0 + k * 30.0)
            knuck = hand + np.array([sg * math.sin(a) * 2.5, -1.0 + k * 0.5, -3.0])
            tip = knuck + np.array([sg * math.sin(a) * 3.5, -3.0 - (k % 2) * 1.5, -6.0])
            s.seg(hand, knuck, 2, 2, "bark")
            s.seg(knuck, tip, 1, 1, "twig")
            s.seg(tip, tip + np.array([0.0, -2.0, -1.0]), 1, 1, "claw")

    # The knothole mouth: lips of bark round a dark hole, poison light deep in it, splinter teeth.
    top = [np.array([x, 30.0 - 0.012 * x * x, FRONT_Z - 1.0]) for x in (-11.0, -6.0, 0.0, 6.0, 11.0)]
    bot = [np.array([x, 17.5 + 0.045 * x * x, FRONT_Z - 1.0]) for x in (-11.0, -6.0, 0.0, 6.0, 11.0)]
    for line in (top, bot):
        for a, b in zip(line[:-1], line[1:]):
            s.seg(a, b, 3, 3, "lip", side=(0, 1, 0), ext=0.8)
    s.plate((0.0, 24.0, FRONT_Z - 0.3), (0, 0, -1), (0, 1, 0), 22, 12, 1, "mouth")
    P.grin(s, (0.0, 22.5, FRONT_Z - 0.6), 7.5, 2.2, (0, 0, -1), mat="mouthglow", w=1, h=2, n=7)
    for k, x in enumerate(np.linspace(-9.0, 9.0, 8)):
        y = 30.0 - 0.012 * x * x - 1.2
        s.cone((x, y, FRONT_Z - 1.4), (x + 0.3, y - 3.5 - (k % 2) * 1.5, FRONT_Z - 1.6), 2, "splinter", w1=1.0, steps=2)
    for k, x in enumerate(np.linspace(-7.5, 7.5, 6)):
        y = 17.5 + 0.045 * x * x + 1.2
        s.cone((x, y, FRONT_Z - 1.4), (x - 0.3, y + 3.0 + (k % 2) * 1.0, FRONT_Z - 1.6), 2, "splinter", w1=1.0,
               steps=2)
    # The knothole eyes, glowing in rings of bark, a heavy brow over them.
    for sg in (1.0, -1.0):
        c = np.array([sg * 6.5, 37.0, FRONT_Z - 0.6])
        s.ring(c, (0, 0, 1), 2.6, 2, 2, "lip", n=8)
        P.glow_eye(s, c + np.array([0.0, 0.0, -0.2]), (3, 3), (0, 0, -1), mat="eye")
        s.seg((sg * 2.0, 41.5, FRONT_Z - 0.8), (sg * 11.0, 39.5, FRONT_Z - 1.0), 3, 3, "lip", side=(0, 1, 0))

    # A rusty axe stuck in its right side, poison sap seeping out of the cut.
    s.box((-16.5, 33.0, 6.0), (6, 9, 4), "steel")
    s.box((-15.4, 33.0, 6.0), (2, 11, 3), "steel", inflate=0.1)
    s.box((-19.6, 33.0, 6.0), (2, 4, 4), "rust")
    s.seg((-20.0, 33.0, 6.0), (-34.0, 37.0, 9.0), 2, 2, "haft", ext=0.8)
    for k, z in enumerate((4.0, 6.5, 8.0)):
        s.seg((-15.4, 28.0, z), (-15.6, 21.0 - k * 2.0, z), 1, 1, "ooze")


def materials():
    return {
        "bark": T.rotwood(seed=1001, cracks=0.11),
        "heartwood": T.rot_flesh(seed=1003, cracks=0.4, cell=4.0, width=0.5),
        "moss": T.cloth(T.MOLD, seed=1005, folds=0.4, ragged=0.6),
        "cap": T.cap(seed=1007, cell=3.0),
        "stem": T.solid(T.BONE, seed=1009),
        "shelf": T.spotted(T.BONE_DARK, T.BONE, seed=1011, cell=3.0, radius=0.25, density=0.4),
        "shelf_rot": T.rot_cap(seed=1013),
        "twig": T.rotwood(seed=1015),
        "claw": T.solid(T.COAL, seed=1017, idx=2.4),
        "lip": T.rotwood(seed=1019, cracks=0.05),
        "mouth": T.mouth(seed=1021),
        "mouthglow": T.glowing(T.TOXIC, seed=1023, base_pal=T.MOUTH),
        "splinter": T.wood(T.BONE_DARK, seed=1025, plank=2.0, axis=1),
        "eye": T.eye(T.EYE_TOXIC, seed=1027),
        "steel": T.metal(T.IRON, seed=1029, rust=0.5),
        "rust": T.metal(T.RUST, seed=1035, rust=0.9),
        "haft": T.wood(T.BONE_DARK, seed=1031, plank=2.0, axis=1),
        "ooze": T.ooze(seed=1033),
    }
