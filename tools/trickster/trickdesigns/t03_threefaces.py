"""No. 3 Old Three-Faces, Warden of the Furrows: a four-armed scarecrow on a double crossbar, a sack head of three faces."""
import numpy as np

from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 3
ID = "threefaces"
NAME = "Old Three-Faces"
TITLE = "Warden of the Furrows"
MOOD = "three faces"
GROUP = "scarecrows"
BLURB = ("The oldest scarecrow in Blightwood, nailed to a post with two crossbars and four arms, one tool rusting in each "
         "fist: a scythe, a pitchfork, a sickle and a flail. Its great sack head is stitched with three faces, one "
         "laughing, one weeping ooze, one screaming, under a crown of dead wheat. It watches every furrow of its dead "
         "field at once from among a ring of lesser scarecrows; when it finds you its head swings round to the laughing "
         "face, every scarecrow in the field turns with it, and all four arms come down at once. About 7 blocks tall.")

POST_Z = 6.0
UPPER_Y = 72.0
LOWER_Y = 57.0
HEAD = np.array([0.0, 88.0, 0.5])
HEAD_R = (11.0, 10.0, 11.0)
HEAD_SLICES = 6


def head_surface(side, u, y):
    """
    Where the sack head's surface is (exactly as Shape.blob builds it) on one of its sides: 'front' (-z; u is x),
    'left' (+x; u is z) or 'right' (-x; u is z). Returns the coordinate along that side's outward axis.
    """
    rx, ry, rz = HEAD_R
    t = float(max(1, int(round(2.0 * ry / HEAD_SLICES))))
    n = max(2, int(round(2.0 * ry / t)))
    ry = n * t / 2.0
    k = int(np.clip(np.floor((y - HEAD[1] + ry) / t), 0, n - 1))
    yc = -ry + k * t + t / 2.0
    f = max(0.32, np.sqrt(max(0.0, 1.0 - (yc / (ry + t * 0.35)) ** 2)))
    a, b = rx * f, rz * f
    if side == "front":
        d = abs(u - HEAD[0])
        reach = b if d <= a * 0.62 else (b * 0.62 if d <= a else 0.0)
        return HEAD[2] - reach
    d = abs(u - HEAD[2])
    reach = a if d <= b * 0.62 else (a * 0.62 if d <= b else 0.0)
    return HEAD[0] + reach if side == "left" else HEAD[0] - reach


def feature(s, side, u, y, w, h, mat, proud=0.5, depth=3):
    """A stitched or cut feature on a side of the head: a box from inside the sack to `proud` units out of it."""
    surf = head_surface(side, u, y)
    if side == "front":
        s.box((u, y, surf - proud + depth / 2.0), (w, h, depth), mat)
    elif side == "left":
        s.box((surf + proud - depth / 2.0, y, u), (depth, h, w), mat)
    else:
        s.box((surf - proud + depth / 2.0, y, u), (depth, h, w), mat)


def build(s):
    # The post with its two crossbars, sheaves of dead wheat at its foot.
    s.seg((0.0, -1.0, POST_Z), (0.0, 92.0, POST_Z), 5, 5, "post")
    s.seg((-36.0, UPPER_Y, POST_Z), (36.0, UPPER_Y, POST_Z), 4, 4, "post", side=(0, 0, 1))
    s.seg((-15.0, LOWER_Y, POST_Z), (15.0, LOWER_Y, POST_Z), 3, 3, "post", side=(0, 0, 1))
    for y in (UPPER_Y, LOWER_Y):
        s.box((0.0, y, POST_Z), (7, 5, 7), "rope")
    for ang in (30.0, 150.0, 270.0):
        a = np.radians(ang)
        base = np.array([np.cos(a) * 6.0, -1.0, POST_Z + np.sin(a) * 6.0])
        s.seg(base, base + np.array([-np.cos(a) * 3.0, 16.0, -np.sin(a) * 3.0]), 5, 5, "sheaf")
        s.ring(base + np.array([-np.cos(a) * 1.5, 9.0, -np.sin(a) * 1.5]), (0, 1, 0), 3.0, 1, 2, "rope", n=6)

    # A stuffed body of patched burlap, a straw skirt, a mantle of patches over the shoulders.
    s.tube([(0.0, 40.0, 1.5), (0.0, 56.0, 0.5), (0.0, 75.0, 2.0)], [20.0, 22.0, 26.0], "body",
           depths=[13.0, 13.0, 14.0])
    for k, (x, y, w, h) in enumerate(((6.0, 48.0, 6, 7), (-6.0, 60.0, 5, 5), (3.0, 64.5, 4, 4), (-4.0, 44.0, 4, 5))):
        s.plate((x, y, -6.0 - k * 0.05), (0, 0, -1), (0, 1, 0), w, h, 1, "patch" if k % 2 else "patch2")
    s.ring((0.0, 41.0, 1.5), (0, 1, 0), 9.5, 3, 3, "rope", n=10)
    for k in range(14):
        a = 2.0 * np.pi * (k + 0.5) / 14
        p = np.array([np.cos(a) * 9.5, 41.0, 1.5 + np.sin(a) * 6.5])
        s.seg(p, p + np.array([np.cos(a) * 2.5, -14.0 - (k % 3) * 2.0, np.sin(a) * 2.0]), 3, 1, "straw",
              side=(-np.sin(a), 0, np.cos(a)))
    s.tube([(0.0, 70.0, 1.5), (0.0, 77.0, 1.5)], [30.0, 22.0], "mantle", depths=[17.0, 15.0])
    P.tatters(s, (-11.0, 70.5, -5.8), (11.0, 70.5, -5.8), 70.5, 7.0, 4, "mantle_tatter", n=5, seed=3)

    # The upper arms out along the top bar: the scythe in its right, the pitchfork in its left.
    for sg in (1.0, -1.0):
        s.tube([(sg * 11.0, 74.0, 2.0), (sg * 22.0, 72.5, 3.0), (sg * 32.0, 72.0, 3.5)], [10.0, 9.0, 8.0], "sleeve",
               depths=[10.0, 9.0, 8.0])
        s.blob((sg * 35.0, 72.0, 3.0), (3.2, 3.2, 3.2), "glove", slices=2)
        P.straw_burst(s, (sg * 32.5, 69.0, 4.0), (sg * 0.2, -1.0, 0.2), n=4, length=6.0, seed=int(sg + 3))
    P.scythe(s, (-35.0, 72.0, 1.5), (0.0, 1.0, -0.1), (-0.3, 0.0, -1.0), haft_len=58.0, blade_len=26.0,
             haft_mat="haft", blade_mat="rust", above=30.0, bulge=5.0, blade_w=4)
    fork_top = np.array([35.0, 106.0, 1.0])
    s.seg((35.0, 40.0, 4.0), fork_top, 2, 2, "haft")
    s.seg(fork_top + np.array([-4.5, 0.0, 0.0]), fork_top + np.array([4.5, 0.0, 0.0]), 2, 2, "rust")
    for dx in (-4.0, 0.0, 4.0):
        s.cone(fork_top + np.array([dx, 0.5, 0.0]), fork_top + np.array([dx * 1.1, 11.0, 0.0]), 2, "rust", w1=1.0)
    # The lower arms hang forward from under the bottom bar: a sickle in its right, a flail in its left.
    for sg in (1.0, -1.0):
        sh = np.array([sg * 10.0, 58.0, 1.0])
        el = np.array([sg * 17.0, 50.0, -4.0])
        hand = np.array([sg * 19.0, 44.0, -11.0])
        s.tube([sh, el], [8.0, 7.0], "sleeve")
        s.tube([el, hand], [7.0, 6.0], "sleeve")
        s.blob(hand, (2.8, 2.8, 2.8), "glove", slices=2)
    hand_r = np.array([-19.0, 44.0, -11.0])
    s.seg(hand_r + np.array([0.0, -2.0, 0.0]), hand_r + np.array([0.0, 6.0, -1.0]), 2, 2, "haft")
    blade = [hand_r + np.array([0.0, 6.0, -1.0]), hand_r + np.array([-2.0, 11.0, -4.0]),
             hand_r + np.array([-3.0, 12.0, -9.0]), hand_r + np.array([-2.0, 9.0, -12.0])]
    for a, b in zip(blade[:-1], blade[1:]):
        s.seg(a, b, 1, 3, "rust", side=(1, 0, 0), ext=0.5)
    hand_l = np.array([19.0, 44.0, -11.0])
    s.seg(hand_l + np.array([0.0, 2.0, 0.0]), hand_l + np.array([0.0, -9.0, -1.0]), 2, 2, "haft")
    chain_top = hand_l + np.array([0.0, -9.0, -1.0])
    links = [chain_top + np.array([0.6 * k, -2.2 * k, -0.8 * k]) for k in range(5)]
    for k, (a, b) in enumerate(zip(links[:-1], links[1:])):
        s.seg(a, b, 2 if k % 2 else 1, 1 if k % 2 else 2, "iron", ext=0.4)
    ball = links[-1] + np.array([0.5, -3.0, -0.5])
    s.blob(ball, (3.0, 3.0, 3.0), "iron", slices=2)
    for d in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
        dv = np.array(d, dtype=float)
        s.cone(ball + dv * 2.5, ball + dv * 5.0, 2, "iron", w1=1.0, steps=1)

    # The sack head, its neck cinched.
    s.ring((0.0, 79.0, 1.0), (0, 1, 0), 6.0, 2, 3, "rope", n=8)
    s.blob(HEAD, HEAD_R, "burlap", slices=HEAD_SLICES)
    hy = HEAD[1]
    # Front: laughing. Eyes squeezed into happy arches, a wide open grin of light, teeth along its top.
    for sg in (1.0, -1.0):
        x = sg * 4.3
        feature(s, "front", x - 1.5, hy + 3.0, 2, 1, "glow")
        feature(s, "front", x, hy + 4.0, 2, 1, "glow")
        feature(s, "front", x + 1.5, hy + 3.0, 2, 1, "glow")
    for y, w in ((hy - 2.0, 11), (hy - 3.0, 9), (hy - 4.0, 7)):
        feature(s, "front", 0.0, y, w, 1, "glow")
    for x in (-4.0, -2.0, 0.0, 2.0, 4.0):
        feature(s, "front", x, hy - 2.0, 1, 1, "tooth", proud=0.8)
    feature(s, "front", 0.0, hy - 1.0, 12, 1, "stitch", proud=0.6)
    # Its own left: weeping. Eyes stitched shut slanting down, a mouth turned down, ooze running from one eye.
    for dz in (-3.5, 3.5):
        feature(s, "left", HEAD[2] + dz - 1.0, hy + 3.0, 2, 1, "stitch")
        feature(s, "left", HEAD[2] + dz + 1.0, hy + 2.0, 2, 1, "stitch")
    for dz, dy in ((-3.0, -5.0), (-1.5, -4.0), (0.0, -3.7), (1.5, -4.0), (3.0, -5.0)):
        feature(s, "left", HEAD[2] + dz, hy + dy, 2, 1, "mouth")
    for y in (hy + 1.0, hy - 1.0, hy - 3.0, hy - 5.0, hy - 7.0):
        feature(s, "left", HEAD[2] - 3.0 + (hy - y) * 0.08, y, 1, 2, "ooze", proud=0.7)
    s.seg((HEAD[0] + 6.0, hy - 9.0, HEAD[2] - 2.5), (HEAD[0] + 8.0, 74.0, HEAD[2] - 2.0), 1, 1, "ooze")
    # Its own right: screaming. Round eyes wide open, a tall round mouth gaping, stitched round.
    for dz in (-3.5, 3.5):
        feature(s, "right", HEAD[2] + dz, hy + 3.0, 2, 2, "glow")
    feature(s, "right", HEAD[2], hy - 3.5, 3, 4, "glow")
    for dz, dy, w, h in ((0.0, -1.0, 3, 1), (0.0, -6.0, 3, 1), (-2.0, -3.5, 1, 4), (2.0, -3.5, 1, 4)):
        feature(s, "right", HEAD[2] + dz, hy + dy, w, h, "stitch", proud=0.7)
    # A seam down the back of the sack.
    for y in range(int(hy) - 6, int(hy) + 7, 3):
        s.box((HEAD[0], y, 2.0 * HEAD[2] - head_surface("front", HEAD[0], y) + 0.3), (1, 2, 1), "stitch")
    # A crown of dead wheat round the top of its head, bound with a red ribbon.
    crown_c = HEAD + np.array([0.0, 7.0, 0.0])
    s.ring(crown_c, (0, 1, 0), 8.0, 2, 3, "ribbon", n=10)
    for k in range(10):
        a = 2.0 * np.pi * (k + 0.25) / 10
        base = crown_c + np.array([np.cos(a) * 8.0, -1.0, np.sin(a) * 8.0])
        tip = base + np.array([np.cos(a) * 3.0, 9.0 + (k % 2) * 2.0, np.sin(a) * 3.0])
        s.seg(base, tip, 2, 2, "sheaf")
        s.seg(tip - np.array([0.0, 0.5, 0.0]), tip + np.array([np.cos(a) * 1.0, 3.0, np.sin(a) * 1.0]), 1, 3, "ear",
              side=(-np.sin(a), 0, np.cos(a)))


def materials():
    return {
        "post": T.rotwood(seed=301),
        "rope": T.shag(T.BURLAP_DARK, seed=303, ragged=0.0),
        "sheaf": T.stalks(T.STRAW_DEAD, seed=305, bands=(0.55,)),
        "ear": T.stalks(T.STRAW, seed=307),
        "body": T.cloth(T.BURLAP_DARK, seed=309, holes=0.05),
        "patch": T.cloth(T.BLOOD, seed=311),
        "patch2": T.cloth(T.BURLAP, seed=313),
        "straw": T.shag(T.STRAW_DEAD, seed=315),
        "mantle": T.cloth(T.COAT_GREEN, seed=317, holes=0.06),
        "mantle_tatter": T.cloth(T.COAT_GREEN, seed=319, ragged=1.0),
        "sleeve": T.cloth(T.BURLAP, seed=321, holes=0.06),
        "glove": T.cloth(T.SOOT, seed=323),
        "haft": T.rotwood(seed=325),
        "rust": T.metal(T.RUST, seed=327, rust=0.9),
        "iron": T.metal(T.IRON, seed=329, rust=0.7),
        "burlap": T.cloth(T.BURLAP, seed=331, folds=0.6),
        "glow": T.glowing(T.TOXIC, seed=333, base_pal=T.MOUTH),
        "tooth": T.teeth(seed=335),
        "stitch": T.solid(T.BONE_DARK, seed=337, idx=1.8),
        "mouth": T.mouth(seed=339),
        "ooze": T.ooze(seed=341),
        "ribbon": T.cloth(T.BLOOD, seed=343, folds=0.4),
    }
