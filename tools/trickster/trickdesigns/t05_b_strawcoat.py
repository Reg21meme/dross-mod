"""No. 5B The Straw Coat: the Empty Coat stuffed like a scarecrow, dead straw bursting from its collar, cuffs and seams."""
import numpy as np

from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 5.1
LABEL = "5B"
ID = "strawcoat"
NAME = "The Straw Coat"
TITLE = "Hollow Lord of the Fields"
MOOD = "stuffed coat"
GROUP = "boss"
BLURB = ("The Empty Coat stuffed like a scarecrow: a grand mouldering coat hovering a block over the dead furrows with "
         "nobody inside, dead straw bursting out of its open collar, lit poison green from deep inside, out of the torn "
         "seams down its sides and out of its cuffs as straw-stuffed burlap gloves; sewn-on patches, a rope belt, two "
         "eyes in the dark of its collar and a floppy straw hat floating over it on wisps of mist. It hangs among the "
         "field's scarecrows like one more set of old clothes; the one that laughs drifts off its pole, straw "
         "rustling, and claws at you with its straw fingers. About 6.5 blocks tall to the top of its hat.")

NECK_Y = 74.0
HAT_Y = 96.0


def build(s):
    # The coat's body: hollow, stuffed with straw; its skirts and long tails fading to rags.
    s.tube([(0.0, 44.0, 0.0), (0.0, 58.0, 0.0), (0.0, NECK_Y, 0.5)], [18.0, 20.0, 24.0], "coat",
           depths=[11.0, 12.0, 13.0])
    P.tatters(s, (-9.0, 46.0, 5.5), (9.0, 46.0, 5.5), 46.0, 30.0, 5, "tail", n=4, out=(0, 0, 1), seed=11)
    P.tatters(s, (-8.5, 46.0, -5.0), (8.5, 46.0, -5.0), 46.0, 16.0, 4, "tail", n=4, seed=13)
    for sg in (1.0, -1.0):
        P.tatters(s, (sg * 9.5, 46.0, -3.0), (sg * 9.5, 46.0, 4.0), 46.0, 22.0, 3, "tail", n=2, out=(sg, 0, 0),
                  seed=15)
    # One row of bone buttons; sewn-on patches with cross stitches.
    for k in range(5):
        y = 47.0 + k * 5.5
        z = -6.05 if y < 58.0 else -6.55
        s.box((3.5, y, z), (2, 2, 1), "button")
    for x, y, w, h, mat in ((-4.5, 63.0, 6, 6, "patch"), (5.0, 48.5, 5, 5, "patch2"), (-3.0, 47.0, 4, 4, "patch")):
        z = -6.4 if y < 58.0 else -6.9
        s.plate((x, y, z), (0, 0, -1), (0, 1, 0), w, h, 1, mat)
        for dx in (-w / 2.0 + 0.5, w / 2.0 - 0.5):
            s.seg((x + dx, y - h / 2.0 + 0.5, z - 0.6), (x + dx, y + h / 2.0 - 0.5, z - 0.6), 1, 1, "stitch",
                  side=(1, 0, 0))
    # A rope belt round its waist, knotted, its ends hanging.
    s.ring((0.0, 52.0, 0.0), (0, 1, 0), 9.6, 2, 2, "rope", n=10)
    knot = np.array([4.5, 51.5, -6.8])
    s.box(knot, (3, 3, 2), "rope")
    for dx, L in ((-0.5, 9.0), (1.0, 7.0)):
        s.seg(knot + np.array([dx, -1.0, 0.0]), knot + np.array([dx * 1.5, -L, -0.5]), 1, 1, "rope")
    # Torn seams down both sides, dead straw bursting out of them.
    for sg in (1.0, -1.0):
        s.seg((sg * 9.6, 47.0, 0.0), (sg * 10.8, 70.0, 0.5), 1, 2, "void", side=(0, 0, 1))
        for k, y in enumerate((50.0, 56.0, 62.0, 67.0)):
            P.straw_burst(s, (sg * 10.0, y, 0.0), (sg, -0.15, -0.2), n=4, length=5.0 + (k % 2) * 1.5, spread=0.6,
                          seed=int(k * 3 + sg + 4))
    # A burlap shawl over the shoulders (set back), its hem in tatters; straw poking out of the shoulder seams.
    s.tube([(0.0, 62.0, 3.5), (0.0, NECK_Y + 1.0, 3.0)], [30.0, 25.0], "mantle", depths=[11.0, 10.0])
    P.tatters(s, (-13.0, 62.5, 6.4), (13.0, 62.5, 6.4), 62.5, 9.0, 4, "mantle_rag", n=6, out=(0, 0, 1), seed=17)
    for sg in (1.0, -1.0):
        P.tatters(s, (sg * 14.0, 62.5, 1.0), (sg * 14.0, 62.5, 5.5), 62.5, 6.0, 3, "mantle_rag", n=2,
                  out=(sg, 0, 0), seed=19)
        P.straw_burst(s, (sg * 12.5, NECK_Y + 1.0, 1.0), (sg * 0.6, 1.0, -0.1), n=5, length=6.0, spread=0.5,
                      seed=int(sg + 9), droop=0.2)

    # The high open collar, stuffed with straw that glows green from deep inside.
    s.plate((0.0, 81.0, 5.5), (0, 0, 1), (0, 1, 0), 14, 16, 2, "collar")
    s.plate((0.0, 81.0, 4.2), (0, 0, 1), (0, 1, 0), 11, 13, 1, "void")
    for sg in (1.0, -1.0):
        s.plate((sg * 6.8, 79.5, 1.5), (sg, 0.0, 0.0), (sg * 0.25, 1.0, 0.0), 10, 12, 2, "collar")
        s.plate((sg * 6.0, 77.5, -4.2), (sg * 0.9, 0.0, -1.0), (sg * 0.35, 1.0, 0.0), 5, 8, 2, "collar")
    s.box((0.0, 76.0, 1.0), (11, 5, 9), "void")
    s.box((0.0, 78.8, 1.0), (9, 1, 7), "innerglow")
    for sg in (1.0, -1.0):
        s.box((sg * 2.6, 83.0, 3.4), (3, 2, 1), "eye")
    # Straw bursting up and out round the collar's rim, some of it lit from the glow inside.
    for k, (x, z) in enumerate(((-5.0, -2.5), (-5.5, 1.0), (-4.0, 3.5), (5.0, -2.5), (5.5, 1.0), (4.0, 3.5),
                                (-1.5, 3.8), (1.5, 3.8))):
        base = np.array([x, 79.0, z])
        out = np.array([x * 0.18, 1.0, z * 0.12 - 0.15])
        P.straw_burst(s, base, out, n=4, length=8.5 + (k % 3) * 1.5, spread=0.55, seed=k + 21, droop=0.0,
                      mat="straw_lit" if k % 2 == 0 else "straw")
    # Wisps of glowing mist rising out of the collar's sides, holding the hat up (clear of the eyes).
    for k, (x, z, sway) in enumerate(((-4.5, 0.0, -1.2), (4.5, 0.5, 1.2), (-4.0, 3.0, -0.8), (4.0, 2.5, 0.9))):
        base = np.array([x, 78.5, z])
        top = np.array([x * 1.6, HAT_Y + 0.4, z * 1.3])
        mid = (base + top) / 2.0 + np.array([sway, 0.0, sway * 0.4])
        s.curve([base, mid, top], 4, [1.0, 1.0], "mist")
    # The floppy straw hat floating over the stuffed collar, its brim drooping, a ragged band.
    hat_c = np.array([0.0, HAT_Y, 0.5])
    P.brim_hat(s, hat_c, 34, 31, crown=(8.0, 4.0, 7.5), mat="hat", band="hatband")
    # The floppy brim: its front and back edges sag (flaps starting inside the brim, so they hold to it).
    for sz, w in ((-1.0, 28), (1.0, 26)):
        s.seg(hat_c + np.array([0.0, -0.2, sz * 13.5]), hat_c + np.array([0.0, -3.5, sz * 17.5]), w, 1, "hat",
              side=(1, 0, 0))
    for sx in (1.0, -1.0):
        s.seg(hat_c + np.array([sx * 15.0, -0.2, 0.0]), hat_c + np.array([sx * 18.0, -2.5, 0.0]), 20, 1, "hat",
              side=(0, 0, 1))
    for k, x in enumerate((-12.0, -4.0, 5.0, 13.0)):
        top = hat_c + np.array([x, -3.2, -17.2])
        s.seg(top, top + np.array([0.3, -3.0 - (k % 2) * 2.0, -0.3]), 1, 1, "straw")

    # Empty sleeves held out before it; out of each cuff a straw-stuffed burlap glove, its fingers bundles of straw.
    for sg in (1.0, -1.0):
        sh = np.array([sg * 11.0, 71.0, 1.0])
        el = np.array([sg * 19.0, 66.0, -3.0])
        cuff = np.array([sg * 27.0, 63.0, -9.0])
        s.tube([sh, el, cuff], [8.0, 7.5, 7.5], "coat")
        d = cuff - el
        d /= np.linalg.norm(d)
        s.ring(cuff + d * 0.5, d, 3.8, 2, 2, "cuff", n=8)
        P.straw_burst(s, cuff + d * 0.5, d - np.array([0.0, 0.6, 0.0]), n=5, length=4.0, spread=0.9,
                      seed=int(sg + 31), droop=0.3)
        palm = cuff + d * 4.0 + np.array([0.0, -0.5, 0.0])
        s.blob(palm, (3.0, 2.6, 3.4), "glove", slices=2)
        side = np.cross(d, [0.0, 1.0, 0.0])
        side /= np.linalg.norm(side)
        for k, a in enumerate((-1.6, -0.5, 0.6, 1.7)):
            start = palm + d * 2.0 + side * a
            knuckle = start + d * 3.5 + side * a * 0.4 + np.array([0.0, -0.5, 0.0])
            tip = knuckle + d * 2.5 + side * a * 0.3 + np.array([0.0, -3.5 - k % 2, 0.0])
            s.seg(start, knuckle, 2, 1, "straw_finger", side=np.array([0.0, 1.0, 0.0]))
            s.seg(knuckle, tip, 1, 1, "straw_finger")
            s.seg(tip, tip + np.array([0.0, -1.5, 0.0]) + d * 0.5, 1, 1, "straw")
        thumb = palm + side * (-sg * 0.0) + np.array([0.0, 2.0, 0.0])
        s.seg(thumb, thumb + d * 3.0 + np.array([0.0, 1.0, 0.0]), 2, 1, "straw_finger")
    # A rusty lantern hanging on a chain from its left glove, poison light inside.
    top = np.array([31.0, 58.5, -11.5])
    links = [top + np.array([0.0, -2.0 * k, 0.0]) for k in range(6)]
    for k, (a, b) in enumerate(zip(links[:-1], links[1:])):
        s.seg(a, b + np.array([0.0, -0.4, 0.0]), 2 if k % 2 else 1, 1 if k % 2 else 2, "chain")
    lc = np.array([31.0, 42.0, -11.5])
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


def materials():
    return {
        "coat": T.cloth(T.COAT_GREEN, seed=5101, holes=0.04),
        "tail": T.cloth(T.COAT_GREEN, seed=5103, ragged=1.0, holes=0.15),
        "button": T.bone(seed=5105),
        "patch": T.cloth(T.BURLAP, seed=5107),
        "patch2": T.cloth(T.BLOOD, seed=5109),
        "stitch": T.solid(T.BONE_DARK, seed=5111, idx=1.5),
        "rope": T.shag(T.BURLAP_DARK, seed=5113, ragged=0.0),
        "void": T.mouth(seed=5115),
        "straw": T.shag(T.STRAW_DEAD, seed=5117),
        "straw_lit": T.glowing(T.TOXIC_DIM, seed=5119, base_pal=T.STRAW_DEAD),
        "straw_finger": T.stalks(T.STRAW_DEAD, seed=5121),
        "mantle": T.cloth(T.BURLAP_DARK, seed=5123, holes=0.05),
        "mantle_rag": T.cloth(T.BURLAP_DARK, seed=5125, ragged=1.0, holes=0.1),
        "collar": T.cloth(T.COAT_GREEN, seed=5127, folds=0.4),
        "innerglow": T.glowing(T.TOXIC, seed=5129, base_pal=T.MOUTH),
        "eye": T.eye(T.EYE_TOXIC, seed=5131),
        "mist": T.glowing(T.OOZE, seed=5133),
        "hat": T.cloth(T.STRAW, seed=5135, holes=0.08),
        "hatband": T.cloth(T.BLOOD, seed=5137),
        "cuff": T.cloth(T.BONE_DARK, seed=5139),
        "glove": T.cloth(T.BURLAP, seed=5141, folds=0.5),
        "chain": T.metal(T.IRON, seed=5143, rust=0.8),
        "lantern": T.metal(T.RUST, seed=5145, rust=0.9),
        "glass": T.glass(seed=5147),
        "flame": T.glowing(T.TOXIC, seed=5149),
    }
