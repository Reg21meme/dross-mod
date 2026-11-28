"""No. 5D The Hanged Coat: the Empty Coat hung on a scarecrow's pole and crossbar, empty but for the pole and the light."""
import numpy as np

from firekit import fmats as F
from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 5.3
LABEL = "5D"
ID = "polecoat"
NAME = "The Hanged Coat"
TITLE = "the Coat on the Pole"
MOOD = "on its pole"
GROUP = "boss"
BLURB = ("The Empty Coat hung like any scarecrow: its mouldering green frock coat spread on a rotten pole and crossbar "
         "planted in the dead furrows, its sleeves lashed along the bar with rope and dead straw bursting from the "
         "cuffs, its wide hat set on the pole's top over a collar with nothing in it but the pole, poison light and two "
         "eyes. A rusty lantern hangs from one end of the bar and crows sit on the other. It stands in a field of "
         "scarecrows dressed just like it; walk past and one laughs, tears its sleeves free of the bar and pulls "
         "itself off its pole to come for you. About 7 blocks tall to the top of its hat.")

POLE_Z = 0.5
BAR_Y = 80.0
NECK_Y = 82.0
HAT_Y = 106.0
BAR_HALF = 40.0
DY = NECK_Y - 74.0          # (the base coat's heights, 5A's, raised to sit on the pole)


def build(s):
    # The rotten pole planted in a mound of dirt, braced at its foot, running up through the empty coat to the hat.
    s.seg((0.0, -1.0, POLE_Z), (0.0, HAT_Y + 3.0, POLE_Z), 3, 3, "pole")
    s.seg((-BAR_HALF, BAR_Y, POLE_Z), (BAR_HALF, BAR_Y, POLE_Z), 3, 3, "pole", side=(0, 0, 1))
    for ang in (20.0, 140.0, 260.0):
        d = np.array([np.sin(np.radians(ang)), 0.0, np.cos(np.radians(ang))])
        s.seg(np.array([0.0, 11.0, POLE_Z]) + d * 1.2, np.array([0.0, -1.0, POLE_Z]) + d * 10.0, 2, 2, "pole")
    s.blob((0.0, 0.0, POLE_Z), (9.0, 2.0, 8.0), "dirt", slices=2)
    for k, (x, z) in enumerate(((5.0, -6.0), (-6.0, -3.0), (3.0, 7.0))):
        s.seg((x, 1.6, z), (x + 3.0 - k, 1.4, z - 2.0 + k), 1, 1, "straw")
    # Rope lashing the bar to the pole, under the coat's shoulders.
    s.box((0.0, BAR_Y, POLE_Z), (6, 5, 6), "rope")

    # The coat's body, hollow but for the pole; its skirts and long tails hanging in rags.
    s.tube([(0.0, 44.0 + DY, 0.0), (0.0, 58.0 + DY, 0.0), (0.0, NECK_Y, 0.5)], [18.0, 20.0, 24.0], "coat",
           depths=[11.0, 12.0, 13.0])
    P.tatters(s, (-9.0, 46.0 + DY, 5.5), (9.0, 46.0 + DY, 5.5), 0.0, 30.0, 5, "tail", n=4, out=(0, 0, 1), seed=11)
    P.tatters(s, (-8.5, 46.0 + DY, -5.0), (8.5, 46.0 + DY, -5.0), 0.0, 16.0, 4, "tail", n=4, seed=13)
    for sg in (1.0, -1.0):
        P.tatters(s, (sg * 9.5, 46.0 + DY, -3.0), (sg * 9.5, 46.0 + DY, 4.0), 0.0, 22.0, 3, "tail", n=2,
                  out=(sg, 0, 0), seed=15)
    # Brass buttons, the blood-red sash, burlap patches stitched on, a tear in its chest spilling dead straw.
    for sg in (1.0, -1.0):
        for k in range(5):
            y = 47.0 + DY + k * 5.5
            z = -6.05 if y < 58.0 + DY else -6.55
            s.box((sg * 4.0, y, z), (2, 2, 1), "button")
    s.seg((8.5, 72.0 + DY, -7.0), (-8.0, 48.5 + DY, -6.4), 4, 1, "sash", side=(0.8, 0.6, 0.0))
    knot = np.array([-8.5, 47.5 + DY, -6.6])
    s.box(knot, (4, 4, 2), "sash")
    for dx, L in ((-1.0, 12.0), (1.5, 9.0)):
        s.seg(knot + np.array([dx, -1.0, -0.2]), knot + np.array([dx * 2.0, -L, -0.8]), 2, 1, "sash_rag",
              side=(1, 0, 0))
    # (patches on its back and on its left sleeve, cross-stitched on)
    s.plate((2.5, 61.0, 6.6), (0, 0, 1), (0, 1, 0), 5, 6, 1, "patch")
    for k in range(3):
        c = np.array([2.5, 59.0 + k * 2.0, 7.2])
        s.seg(c + np.array([-1.0, -0.6, 0.0]), c + np.array([1.0, 0.6, 0.0]), 1, 1, "stitch", side=(0, 0, 1))
    s.plate((24.0, BAR_Y - 0.5, -3.2), (0, 0, -1), (0, 1, 0), 5, 4, 1, "patch")
    s.seg((22.0, BAR_Y - 2.0, -3.8), (26.0, BAR_Y + 1.0, -3.8), 1, 1, "stitch", side=(0, 0, -1))
    # A tear low on its chest between the button rows, dead straw spilling out of the empty coat.
    s.plate((0.0, 58.0, -6.2), (0, 0, -1), (0, 1, 0), 3, 4, 1, "void")
    P.straw_burst(s, (0.0, 56.5, -6.5), (0.0, -1.0, -0.6), n=6, length=7.0, spread=0.5, seed=4, droop=0.2)
    # A short mantle cape over the shoulders, set back; epaulettes of tarnished brass with mouldy fringes.
    s.tube([(0.0, 62.0 + DY, 3.5), (0.0, NECK_Y + 1.0, 3.0)], [30.0, 25.0], "mantle", depths=[11.0, 10.0])
    P.tatters(s, (-13.0, 62.5 + DY, 6.4), (13.0, 62.5 + DY, 6.4), 0.0, 9.0, 4, "mantle_rag", n=6, out=(0, 0, 1),
              seed=17)
    for sg in (1.0, -1.0):
        P.tatters(s, (sg * 14.0, 62.5 + DY, 1.0), (sg * 14.0, 62.5 + DY, 5.5), 0.0, 6.0, 3, "mantle_rag", n=2,
                  out=(sg, 0, 0), seed=19)
        ep = np.array([sg * 11.5, NECK_Y + 0.5, 1.5])
        s.box(ep, (8, 2, 9), "epaulette")
        for k in range(5):
            o = ep + np.array([sg * 4.0, -1.0, -3.6 + k * 1.8])
            s.seg(o, o + np.array([sg * 0.6, -5.0 - (k % 2) * 1.5, 0.0]), 1, 1, "fringe")

    # The high open collar with nothing in it but the pole, poison light and two eyes hanging either side of the pole.
    s.plate((0.0, 81.0 + DY, 5.5), (0, 0, 1), (0, 1, 0), 14, 16, 2, "collar")
    s.plate((0.0, 81.0 + DY, 4.2), (0, 0, 1), (0, 1, 0), 11, 13, 1, "void")
    for sg in (1.0, -1.0):
        s.plate((sg * 6.8, 79.5 + DY, 1.5), (sg, 0.0, 0.0), (sg * 0.25, 1.0, 0.0), 10, 12, 2, "collar")
        s.plate((sg * 6.0, 77.5 + DY, -4.2), (sg * 0.9, 0.0, -1.0), (sg * 0.35, 1.0, 0.0), 5, 8, 2, "collar")
    s.box((0.0, 76.0 + DY, 1.0), (11, 5, 9), "void")
    s.box((0.0, 78.8 + DY, 1.0), (9, 1, 7), "innerglow")
    for sg in (1.0, -1.0):
        s.box((sg * 3.4, 83.0 + DY, 3.4), (3, 2, 1), "eye")
    # A few wisps of glowing mist curling up round the pole from the collar to the brim.
    for k, (x, z, sway) in enumerate(((-4.5, 0.0, -1.4), (4.5, 1.0, 1.4), (-3.5, 3.5, 1.0), (3.8, -2.5, -1.0))):
        base = np.array([x, 78.5 + DY, z])
        top = np.array([x * 1.6, HAT_Y + 0.4, z * 1.3])
        mid = (base + top) / 2.0 + np.array([sway, 0.0, sway * 0.4])
        s.curve([base, mid, top], 4, [1.0, 1.0], "mist")
    # The wide hat set on the pole's top, its brim drooping.
    hat_c = np.array([0.0, HAT_Y, POLE_Z])
    P.brim_hat(s, hat_c, 30, 28, crown=(8.0, 4.5, 7.5), mat="hat", band="hatband", droop=2.0)

    # The sleeves spread along the bar, lashed to it with rope, dead straw bursting from the cuffs; the bar's ends
    # stick out of them.
    for sg in (1.0, -1.0):
        s.tube([(sg * 11.0, BAR_Y - 0.5, 1.0), (sg * 22.0, BAR_Y, 1.0), (sg * 33.0, BAR_Y, 1.0)], [8.0, 7.5, 7.5],
               "coat")
        for x in (17.0, 28.0):
            s.ring((sg * x, BAR_Y, 1.0), (1, 0, 0), 4.3, 1, 2, "rope", n=8)
        s.ring((sg * 33.5, BAR_Y, 1.0), (1, 0, 0), 4.0, 2, 2, "cuff", n=8)
        s.plate((sg * 34.1, BAR_Y, 1.0), (sg, 0, 0), (0, 1, 0), 5, 5, 1, "void")
        P.straw_burst(s, (sg * 34.5, BAR_Y - 0.5, 1.0), (sg, -0.7, 0.0), n=7, length=8.0, spread=0.7,
                      seed=int(sg + 6))
    # A rusty lantern hanging on a chain from the bar's right end, poison light inside.
    top = np.array([-37.5, BAR_Y - 1.5, POLE_Z])
    links = [top + np.array([0.0, -2.0 * k, 0.0]) for k in range(5)]
    for k, (a, b) in enumerate(zip(links[:-1], links[1:])):
        s.seg(a, b + np.array([0.0, -0.4, 0.0]), 2 if k % 2 else 1, 1 if k % 2 else 2, "chain")
    lc = np.array([-37.5, BAR_Y - 17.0, POLE_Z])
    s.box(lc + np.array([0.0, 6.5, 0.0]), (6, 2, 6), "lantern")
    s.box(lc + np.array([0.0, 8.0, 0.0]), (3, 1, 3), "lantern")
    s.box(lc + np.array([0.0, -5.5, 0.0]), (7, 1, 7), "lantern")
    for sx in (1.0, -1.0):
        for sz in (1.0, -1.0):
            s.box(lc + np.array([sx * 2.5, 0.5, sz * 2.5]), (1, 11, 1), "lantern")
    for n in ((0, 0, -1), (0, 0, 1), (1, 0, 0), (-1, 0, 0)):
        nv = np.array(n, dtype=float)
        s.plate(lc + nv * 2.3 + np.array([0.0, 0.5, 0.0]), nv, (0, 1, 0), 4, 10, 1, "glass")
    s.blob(lc, (1.5, 2.5, 1.5), "flame", slices=2)
    # Crows on the bar's other end and on the hat's brim, watching with red eyes.
    P.crow(s, (25.0, BAR_Y + 3.3, 1.0), 35.0, k=0.95)
    P.crow(s, (36.5, BAR_Y + 1.4, POLE_Z), -60.0, k=0.85)
    P.crow(s, hat_c + np.array([-9.0, 0.5, -6.5]), -30.0, k=0.85)


def materials():
    return {
        "pole": T.rotwood(seed=5301),
        "dirt": T.solid(T.BOG, seed=5303, idx=2.6),
        "straw": T.shag(T.STRAW_DEAD, seed=5305),
        "rope": T.shag(T.BURLAP_DARK, seed=5307, ragged=0.0),
        "coat": T.cloth(T.COAT_GREEN, seed=5309, holes=0.04),
        "tail": T.cloth(T.COAT_GREEN, seed=5311, ragged=1.0, holes=0.15),
        "button": T.metal(F.BRASS, seed=5313, rust=0.3),
        "sash": T.cloth(T.BLOOD, seed=5315, folds=0.5),
        "sash_rag": T.cloth(T.BLOOD, seed=5317, ragged=1.0),
        "patch": T.cloth(T.BURLAP, seed=5319),
        "stitch": T.solid(T.BONE_DARK, seed=5321, idx=1.5),
        "void": T.mouth(seed=5323),
        "mantle": T.cloth(T.SOOT, seed=5325, holes=0.05),
        "mantle_rag": T.cloth(T.SOOT, seed=5327, ragged=1.0, holes=0.1),
        "epaulette": T.metal(F.BRASS, seed=5329, rust=0.5),
        "fringe": T.shag(T.MOLD_PALE, seed=5331),
        "collar": T.cloth(T.COAT_GREEN, seed=5333, folds=0.4),
        "innerglow": T.glowing(T.TOXIC, seed=5335, base_pal=T.MOUTH),
        "eye": T.eye(T.EYE_TOXIC, seed=5337),
        "mist": T.glowing(T.OOZE, seed=5339),
        "hat": T.cloth(T.SOOT, seed=5341, folds=0.5),
        "hatband": T.cloth(T.BLOOD, seed=5343),
        "cuff": T.cloth(T.BONE_DARK, seed=5345),
        "chain": T.metal(T.IRON, seed=5347, rust=0.8),
        "lantern": T.metal(T.RUST, seed=5349, rust=0.9),
        "glass": T.glass(seed=5351),
        "flame": T.glowing(T.TOXIC, seed=5353),
        "crow": T.feathers(T.FEATHER_BLACK, seed=5355),
        "beak": T.solid(T.BEAK, seed=5357),
        "crow_eye": T.eye(T.EYE_RED, seed=5359),
    }
