"""No. 4 Longshanks, the Stilt Watcher: a thin scarecrow on tall stilts, a long coat, spidery hands, a crooked stovepipe."""
import numpy as np

from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 4
ID = "longshanks"
NAME = "Longshanks"
TITLE = "the Stilt Watcher"
MOOD = "stilt walker"
GROUP = "scarecrows"
BLURB = ("A thin thing on stilts taller than a man, in a long black coat whose tails hang over the stilts, arms that "
         "reach nearly to its footrests and hands like dead spiders, a small sack head with two pinprick eyes under a "
         "crooked stovepipe hat grown over with Blightcaps. It watches over the hedges of Blightwood's dead fields, where "
         "a dozen bare poles stand in a row like a fence; any of them could be its stilts. Walk past and it unfolds "
         "behind you with a dry giggle and hooks you with its shepherd's crook. About 9 blocks tall with its hat.")

HEAD = np.array([0.0, 117.0, -1.5])
HEAD_R = (6.5, 6.5, 6.0)
HEAD_SLICES = 4
FOOTREST_Y = 50.0


def head_front(x, y):
    """The sack head's front (-z) at (x, y), exactly as Shape.blob builds it."""
    rx, ry, rz = HEAD_R
    t = float(max(1, int(round(2.0 * ry / HEAD_SLICES))))
    n = max(2, int(round(2.0 * ry / t)))
    ry = n * t / 2.0
    k = int(np.clip(np.floor((y - HEAD[1] + ry) / t), 0, n - 1))
    yc = -ry + k * t + t / 2.0
    f = max(0.32, np.sqrt(max(0.0, 1.0 - (yc / (ry + t * 0.35)) ** 2)))
    a, b = rx * f, rz * f
    d = abs(x - HEAD[0])
    return HEAD[2] - (b if d <= a * 0.62 else (b * 0.62 if d <= a else 0.0))


def face_box(s, x, y, w, h, mat, proud=0.5):
    z = head_front(x, y)
    s.box((x, y, z - proud + 1.5), (w, h, 3), mat)


def spider_hand(s, wrist, down, spread_dir, curl=0.4, mat="skin", nail="nail"):
    """A huge spidery hand hanging from `wrist`: a narrow palm and five long two-jointed fingers with black nails."""
    w = np.asarray(wrist, dtype=float)
    d = np.asarray(down, dtype=float) / np.linalg.norm(down)
    sd = np.asarray(spread_dir, dtype=float) / np.linalg.norm(spread_dir)
    palm = w + d * 3.0
    s.seg(w, palm + d * 1.0, 4, 2, mat, side=sd)
    fwd = np.cross(sd, d)
    for k in range(5):
        t = (k - 2.0) / 2.0
        base = palm + d * 1.0 + sd * t * 1.6
        if k == 0:
            base = palm - d * 0.5 + sd * -2.0
        knuckle = base + d * 7.0 + sd * t * 2.2 + fwd * curl * 1.5
        tip = knuckle + d * 5.5 + sd * t * 1.0 - fwd * curl * 2.5
        s.seg(base, knuckle, 1, 1, mat, ext=0.4)
        s.seg(knuckle, tip, 1, 1, mat, ext=0.4)
        s.seg(tip, tip + d * 1.5 - fwd * curl * 1.0, 1, 1, nail)


def build(s):
    # The stilts: tall rotten poles with iron feet, footrests, strapped to its shins.
    for sg in (1.0, -1.0):
        foot = np.array([sg * 5.5, -1.0, 1.0])
        top = np.array([sg * 4.3, 66.0, 0.5])
        s.seg(foot, top, 2, 2, "stilt")
        s.seg(foot, foot + np.array([0.0, 3.0, 0.0]), 3, 3, "iron")
        rest = foot + (top - foot) * ((FOOTREST_Y + 1.0) / (top[1] - foot[1]))
        s.box(rest + np.array([-sg * 0.5, -1.0, -2.0]), (5, 2, 6), "stilt")
        s.seg(rest + np.array([0.0, -1.0, 1.0]), rest + np.array([0.0, -6.0, 0.5]), 1, 2, "stilt")
        # The boot on the footrest, the shin and thigh in dark trousers, rope straps round shin and stilt.
        boot = np.array([sg * 3.6, FOOTREST_Y + 2.5, -1.2])
        s.box(boot, (4, 3, 7), "boot")
        knee = np.array([sg * 3.6, 64.0, -1.0])
        hip = np.array([sg * 3.2, 78.0, 0.5])
        s.seg(boot + np.array([0.0, 1.0, 0.8]), knee, 4, 4, "trousers")
        s.seg(knee, hip, 4, 4, "trousers")
        for y in (56.0, 62.0):
            s.box((sg * 4.0, y, -0.2), (7, 2, 6), "rope")

    # The coat: a long narrow body, a belt, its tails hanging over the stilts in tatters.
    s.tube([(0.0, 76.0, 0.5), (0.0, 92.0, 0.0), (0.0, 108.0, 0.5)], [13.0, 14.0, 18.0], "coat",
           depths=[9.0, 9.0, 10.0])
    s.ring((0.0, 80.0, 0.5), (0, 1, 0), 6.3, 2, 2, "belt", n=8)
    s.box((0.0, 80.0, -4.0), (3, 3, 1), "iron")
    for sg in (1.0, -1.0):
        P.tatters(s, (sg * 1.5, 79.0, -3.2), (sg * 6.0, 79.0, -3.2), 79.0, 26.0, 3, "tails", n=2, seed=int(sg + 2),
                  sway=1.0)
        P.tatters(s, (sg * 6.0, 79.0, -2.0), (sg * 6.0, 79.0, 3.5), 79.0, 28.0, 3, "tails", n=2, out=(sg, 0, 0),
                  seed=int(sg + 5), sway=1.0)
    P.tatters(s, (-6.0, 79.0, 4.5), (6.0, 79.0, 4.5), 79.0, 36.0, 3, "tails", n=4, out=(0, 0, 1), seed=8, sway=1.0)
    for k in range(4):
        s.box((1.8, 84.0 + k * 5.0, -4.0), (1, 1, 1), "button")
    s.plate((-3.0, 98.0, -4.2), (0, 0, -1), (0, 1, 0), 4, 5, 1, "patch")
    # Long thin arms hanging nearly to its footrests, huge spidery hands.
    for sg in (1.0, -1.0):
        sh = np.array([sg * 9.0, 105.0, 0.5])
        el = np.array([sg * 12.0, 85.0, 1.0])
        wr = np.array([sg * 12.5, 64.0, -2.0])
        s.tube([sh, el], [5.0, 4.5], "coat")
        s.tube([el, wr], [4.5, 4.0], "coat")
        s.ring(wr + np.array([0.0, 1.0, 0.2]), (0, 1, 0), 2.6, 1, 2, "cuff", n=6)
        spider_hand(s, wr - np.array([0.0, 1.0, 0.0]), (sg * 0.08, -1.0, -0.15), (0.0, 0.0, 1.0), curl=0.5)
    # The shepherd's crook in its right hand, taller than it, its hook curling outward.
    grip = np.array([-13.0, 58.0, -2.6])
    s.seg(np.array([-13.5, -1.0, -3.0]), np.array([-12.6, 128.0, -2.4]), 2, 2, "crook")
    top = np.array([-12.6, 128.0, -2.4])
    hook = [top, top + np.array([-1.5, 6.0, 0.0]), top + np.array([-6.0, 9.0, 0.0]), top + np.array([-10.5, 7.0, 0.0]),
            top + np.array([-12.0, 2.0, 0.0])]
    for a, b in zip(hook[:-1], hook[1:]):
        s.seg(a, b, 2, 2, "crook", ext=0.5)
    s.ring(grip + np.array([0.0, 4.0, 0.0]), (0, 1, 0), 1.6, 1, 1, "rope", n=6)

    # The neck and the small sack head, a blood-red scarf wound round its neck, one end trailing behind.
    s.seg((0.0, 106.0, 0.0), (0.0, 112.0, -1.0), 3, 3, "burlap")
    # A tall collar turned up round its neck, open at the front.
    s.plate((0.0, 111.0, 4.6), (0, 0.15, 1), (0, 1, 0), 12, 9, 1, "collar")
    for sg in (1.0, -1.0):
        s.plate((sg * 5.8, 110.5, 1.0), (sg, 0.15, 0.3), (0, 1, 0), 8, 8, 1, "collar")
    s.ring((0.0, 109.5, -0.3), (0, 1, 0), 3.5, 3, 3, "scarf", n=8)
    P.ribbon(s, [(2.5, 109.5, 3.0), (5.0, 104.0, 6.0), (6.5, 96.0, 7.5), (7.5, 88.0, 7.0)], 3, "scarf", n=5)
    s.blob(HEAD, HEAD_R, "burlap", slices=HEAD_SLICES)
    s.ring((0.0, 111.5, -1.2), (0, 1, 0), 3.0, 1, 2, "rope", n=6)
    # Its face: two pinprick eyes of poison light, a stitched frown.
    for sg in (1.0, -1.0):
        face_box(s, sg * 2.5, HEAD[1] + 1.5, 1, 1, "eye", proud=0.6)
    for x, y in ((-3.0, -3.2), (-1.5, -2.6), (0.0, -2.4), (1.5, -2.6), (3.0, -3.2)):
        face_box(s, x, HEAD[1] + y, 2, 1, "stitch", proud=0.4)
    # The crooked stovepipe: a wide brim, a tall crown bent over at the top, a red band, Blightcaps and a feather.
    brim_y = HEAD[1] + 5.5
    s.plate((0.0, brim_y, -1.5), (0, 1, 0), (0, 0, -1), 17, 16, 1, "hat")
    low_top = np.array([0.5, brim_y + 13.0, -1.0])
    s.seg((0.0, brim_y, -1.5), low_top, 10, 10, "hat", side=(1, 0, 0))
    bend = low_top + np.array([3.5, 9.0, 1.5])
    s.seg(low_top - np.array([0.0, 0.5, 0.0]), bend, 9, 9, "hat", side=(1, 0, 0))
    s.seg((0.0, brim_y + 0.8, -1.5), (0.1, brim_y + 3.5, -1.4), 11, 11, "band", side=(1, 0, 0))
    for x, z, h, r in ((-6.0, -5.0, 2.0, 2.0), (5.5, -5.5, 3.0, 2.5), (-5.0, 4.5, 2.0, 2.0)):
        base = np.array([x, brim_y + 0.5, -1.5 + z])
        s.seg(base, base + np.array([0.0, h, 0.0]), 1, 1, "stem")
        s.blob(base + np.array([0.0, h + 0.8, 0.0]), (r, 1.0, r), "cap", slices=1)
    s.plate((5.3, brim_y + 8.0, -0.5), (1, 0, 0), (0.25, 1, 0.1), 2, 14, 1, "feather")


def materials():
    return {
        "stilt": T.rotwood(seed=401),
        "iron": T.metal(T.IRON, seed=403, rust=0.7),
        "boot": T.solid(T.SOOT, seed=405, idx=2.2),
        "trousers": T.cloth(T.BURLAP_DARK, seed=407, holes=0.05),
        "rope": T.shag(T.BURLAP_DARK, seed=409, ragged=0.0),
        "coat": T.cloth(T.SOOT, seed=411, holes=0.05),
        "belt": T.solid(T.SOOT, seed=413, idx=1.4),
        "tails": T.cloth(T.SOOT, seed=415, ragged=1.0, holes=0.1),
        "button": T.bone(seed=417),
        "patch": T.cloth(T.COAT_GREEN, seed=419),
        "cuff": T.cloth(T.BLOOD, seed=421),
        "skin": T.solid(T.BONE_DARK, seed=423, idx=1.6),
        "nail": T.solid(T.COAL, seed=425, idx=2.0),
        "crook": T.rotwood(seed=427),
        "burlap": T.cloth(T.BURLAP, seed=429, folds=0.6),
        "scarf": T.cloth(T.BLOOD, seed=431, folds=0.6),
        "eye": T.eye(T.EYE_TOXIC, seed=433),
        "stitch": T.solid(T.BONE_DARK, seed=435, idx=1.2),
        "hat": T.cloth(T.SOOT, seed=437, folds=0.3, holes=0.04),
        "band": T.cloth(T.BLOOD, seed=439),
        "stem": T.solid(T.BONE, seed=441),
        "cap": T.cap(seed=443, cell=3.0),
        "feather": T.feathers(T.CROW_GREY, seed=445),
        "collar": T.cloth(T.SOOT, seed=447, folds=0.4),
    }
