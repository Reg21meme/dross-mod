"""No. 15 The Mirror Crone, the Hag of a Hundred Faces: Blightwood's eldest witch, hunched, holding a cracked mirror."""
import math

import numpy as np

from firekit import fmats as F
from kit.paint import palette
from trickkit import tmats as T

NUMBER = 15
ID = "mirrorcrone"
NAME = "Mirror Crone"
TITLE = "the Hag of a Hundred Faces"
MOOD = "mirror witch"
GROUP = "tricksters"
BLURB = ("The eldest of Blightwood's witches, so old she has gone hunched and green: a ragged robe trailing in the mud, "
         "a mouldering fringed shawl over her hump, a warty face with a long hooked nose and a grin of three teeth, a "
         "crooked hat with Blightcaps growing on its brim. In her hand a tall cracked mirror; shards of it hang in the "
         "air round her. She waits in the dead fields by her scarecrows, cackling; strike her and she shatters like "
         "her glass into a dozen crones, each with a shard of the mirror, and only the one holding the frame is her. "
         "About 4.8 blocks tall with her hat.")

FREE = ("shard",)
SKIN = palette("#4f5640", "#656d53", "#7d8667", "#959f7d", "#aeb895", "#c7d0ae")      # sickly pale grey-green
HAIR = palette("#3b3c38", "#51524c", "#686962", "#80817a", "#9a9b93", "#b5b6ad")      # stringy grey
HEAD = np.array([0.0, 52.0, -10.0])
HEAD_R = (5.0, 5.5, 5.0)
FACE_Z = HEAD[2] - 4.7


def ellipse(centre, side, up, rx, ry, n):
    return [centre + side * math.cos(2 * math.pi * k / n) * rx + up * math.sin(2 * math.pi * k / n) * ry
            for k in range(n)]


def build(s):
    # The robe: bell-shaped to the ground, a ragged hem trailing; pointed boots peeking out at the front.
    s.tube([(0.0, 1.0, 1.0), (0.0, 7.0, 1.0), (0.0, 17.0, 1.0), (0.0, 30.0, 1.5)], [23.0, 19.0, 16.0, 14.0], "robe",
           depths=[21.0, 18.0, 14.0, 12.0])
    for k in range(12):
        a = 2.0 * math.pi * (k + 0.5) / 12
        p = np.array([math.cos(a) * 10.5, 6.0, 1.0 + math.sin(a) * 9.5])
        out = np.array([math.cos(a), 0.0, math.sin(a)])
        s.seg(p, p + out * 1.5 + np.array([0.0, -6.0, 0.0]), 5, 1, "robe_rag", side=(-math.sin(a), 0.0, math.cos(a)))
    for sg in (1.0, -1.0):
        s.seg((sg * 3.5, 1.5, -6.0), (sg * 4.0, 1.5, -12.0), 4, 3, "boot")
        s.seg((sg * 4.0, 2.0, -12.0), (sg * 4.5, 3.5, -14.5), 2, 2, "boot", ext=0.5)

    # The hunched body: the chest leaning forward over a hump, a mouldy fringed shawl over it all.
    s.tube([(0.0, 29.0, 1.5), (0.0, 39.0, 0.0), (0.0, 47.0, -3.0)], [14.0, 15.0, 15.0], "robe",
           depths=[12.0, 12.0, 11.0])
    s.blob((0.0, 44.0, 4.0), (7.0, 6.5, 5.5), "robe")
    s.tube([(0.0, 40.0, 1.5), (0.0, 46.0, 0.5), (0.0, 50.0, -3.5)], [20.0, 20.0, 12.0], "shawl",
           depths=[17.0, 16.0, 10.0])
    for k in range(16):
        a = 2.0 * math.pi * (k + 0.5) / 16
        p = np.array([math.cos(a) * 9.6, 40.5, 1.5 + math.sin(a) * 8.0])
        s.seg(p, p + np.array([math.cos(a) * 1.0, -6.0 - (k % 3) * 1.5, math.sin(a) * 1.0]), 2, 1, "fringe",
              side=(-math.sin(a), 0.0, math.cos(a)))
    s.seg((0.0, 47.0, -4.5), (0.0, 49.5, -8.0), 4, 4, "skin")

    # Her right arm holds the mirror up beside her; her left points a long gnarled finger.
    r_sh, r_el, r_wr = np.array([-7.5, 46.0, -2.0]), np.array([-13.0, 39.0, -6.0]), np.array([-16.0, 45.0, -11.0])
    s.taper([r_sh, r_el, r_wr], [5.0, 4.0, 3.0], "robe")
    s.ring(r_wr, r_wr - r_el, 2.4, 1, 2, "fringe", n=6)
    s.blob(r_wr + np.array([-0.5, 1.0, -0.5]), (2.0, 2.0, 2.0), "skin", slices=2)
    l_sh, l_el, l_wr = np.array([7.5, 46.0, -2.0]), np.array([11.5, 43.0, -10.0]), np.array([12.0, 46.0, -16.0])
    s.taper([l_sh, l_el, l_wr], [5.0, 4.0, 3.0], "robe")
    s.ring(l_wr, l_wr - l_el, 2.4, 1, 2, "fringe", n=6)
    hand = l_wr + np.array([0.0, 0.5, -1.5])
    s.box(hand, (3, 3, 3), "skin")
    finger = [hand + np.array([0.0, 0.5, -1.5]), hand + np.array([0.5, 1.5, -5.0]), hand + np.array([0.6, 1.0, -8.5])]
    s.seg(finger[0], finger[1], 1, 1, "skin", ext=0.4)
    s.seg(finger[1], finger[2], 1, 1, "skin", ext=0.4)
    s.box(finger[1], (2, 2, 2), "skin")
    s.seg(finger[2], finger[2] + np.array([0.2, -0.8, -2.0]), 1, 1, "nail")
    for dx in (-1.0, 0.0, 1.0):
        k0 = hand + np.array([dx, -0.5, -1.5])
        s.seg(k0, k0 + np.array([0.0, -1.5, -1.0]), 1, 1, "skin")
        s.seg(k0 + np.array([0.0, -1.5, -1.0]), k0 + np.array([0.0, -2.5, 0.5]), 1, 1, "nail")

    # The mirror: a handle in her fist, a tall oval frame of rusted brass, its cracked glass faintly glowing.
    m_c = np.array([-18.0, 59.0, -13.0])
    normal = np.array([-0.25, 0.0, -1.0]) / np.linalg.norm([-0.25, 0.0, -1.0])
    up = np.array([0.0, 1.0, 0.0])
    side = np.cross(up, normal)
    s.seg(r_wr + np.array([-0.5, -3.0, -0.5]), m_c - up * 7.5, 2, 2, "frame")
    s.box(m_c - up * 7.8, (3, 2, 3), "frame")
    pts = ellipse(m_c, side, up, 5.5, 7.5, 14)
    for i, (a, b) in enumerate(zip(pts, pts[1:] + pts[:1])):
        s.seg(a, b, 2, 2, "frame", side=normal, ext=0.6, inflate=0.12 * (i % 2))
    for k in range(-3, 4):
        y = k * 2.0
        w = 2.0 * 5.5 * math.sqrt(max(0.0, 1.0 - (y / 7.5) ** 2)) - 1.5
        if w >= 1.0:
            s.plate(m_c + up * y, normal, up, w, 2, 1, "glass")
    s.blob(m_c + up * 8.6, (1.6, 1.6, 1.6), "frame", slices=2)

    # The head: a warty grey-green face, a long hooked nose, a grin of three teeth, glowing eyes, stringy hair.
    s.blob(HEAD, HEAD_R, "skin")
    nose = [np.array([0.0, 53.0, FACE_Z + 0.5]), np.array([0.0, 51.5, FACE_Z - 3.5]),
            np.array([0.0, 49.5, FACE_Z - 4.8]), np.array([0.0, 48.3, FACE_Z - 3.8])]
    widths = (3.0, 2.0, 1.0)
    for (a, b), w in zip(zip(nose[:-1], nose[1:]), widths):
        s.seg(a, b, w, w, "skin", ext=0.5)
    s.box(nose[1] + np.array([0.0, 0.5, 0.6]), (1, 1, 1), "wart")
    s.seg((0.0, 47.0, FACE_Z + 1.2), (0.0, 44.5, FACE_Z - 1.2), 2, 2, "skin")
    s.seg((-2.8, 47.8, FACE_Z + 0.6), (2.8, 48.2, FACE_Z + 0.6), 1, 2, "mouth", side=(0, 1, 0))
    for x in (-1.8, 0.6, 2.2):
        s.box((x, 48.3, FACE_Z - 0.3), (1, 1, 1), "tooth")
    for sg in (1.0, -1.0):
        s.seg((sg * 2.1, 54.2, FACE_Z - 0.3), (sg * 2.1, 54.2, FACE_Z + 0.8), 2, 1, "eye", side=(1, 0, 0))
        s.seg((sg * 0.8, 56.0, FACE_Z - 0.2), (sg * 3.6, 55.4, FACE_Z + 0.4), 1, 1, "hair", side=(0, 0, -1))
    for k in range(8):
        a = math.radians(-105.0 + k * 30.0)
        top = HEAD + np.array([math.sin(a) * 4.9, 2.5, math.cos(a) * 4.6])
        bot = top + np.array([math.sin(a) * 1.5, -10.0 - (k % 3) * 3.0, math.cos(a) * 1.5 + 1.0])
        s.seg(top, bot, 2, 1, "hair", side=(math.cos(a), 0.0, -math.sin(a)))

    # The hat: a wide brim with Blightcaps on it, a tall crooked crown bent over at the tip, a band and buckle.
    brim = HEAD + np.array([0.0, 5.0, 0.5])
    s.box(brim, (21, 1, 19), "hat", rot=(-6.0, 0.0, 4.0), pivot=brim)
    crown = [brim + np.array([0.0, 0.5, 0.0]), brim + np.array([0.5, 9.0, 1.0]), brim + np.array([1.5, 16.0, 2.5]),
             brim + np.array([5.0, 20.5, 5.0]), brim + np.array([9.5, 19.0, 6.5])]
    widths = (11.0, 8.0, 5.0, 3.0, 2.0)
    for i, (a, b) in enumerate(zip(crown[:-1], crown[1:])):
        w = (widths[i] + widths[i + 1]) / 2.0
        s.seg(a, b, w, w, "hat", ext=0.8, inflate=0.1 * (i % 2))
    s.seg(brim + np.array([0.0, 0.6, 0.0]), brim + np.array([0.2, 2.6, 0.2]), 12, 12, "band")
    s.box(brim + np.array([0.0, 1.6, -6.2]), (3, 3, 1), "buckle")
    for x, z, h, r in ((-7.5, -5.0, 2.0, 2.0), (8.0, 3.0, 3.0, 2.5), (-6.0, 6.0, 2.0, 1.5)):
        base = brim + np.array([x, 0.5, z])
        s.seg(base, base + np.array([0.0, h, 0.0]), 1, 1, "stem")
        s.blob(base + np.array([0.0, h + 0.6, 0.0]), (r, 1.0, r), "cap", slices=1)

    # Shards of the mirror hanging in the air round her.
    for k, (p, n) in enumerate((((15.0, 28.0, -4.0), (0.6, 0.2, -1.0)), ((-23.0, 36.0, -2.0), (-1.0, 0.3, -0.4)),
                                ((12.0, 62.0, 6.0), (0.3, -0.2, -1.0)), ((-8.0, 20.0, -18.0), (0.2, 0.5, -1.0)),
                                ((19.0, 47.0, 2.0), (1.0, 0.1, -0.5)))):
        c = np.array(p)
        s.plate(c, n, (0.3, 1.0, 0.1), 3, 4 + (k % 2), 1, "shard")
        s.plate(c + np.array([0.0, 2.0, 0.0]), n, (-0.4, 1.0, 0.0), 2, 3, 1, "shard", inflate=0.05)


def materials():
    return {
        "robe": T.cloth(T.WITCH_ROBE, seed=1501, holes=0.04),
        "robe_rag": T.cloth(T.WITCH_ROBE, seed=1503, ragged=1.0, holes=0.08),
        "boot": T.solid(T.SOOT, seed=1505, idx=2.0),
        "shawl": T.cloth(T.MOLD, seed=1507, holes=0.1),
        "fringe": T.shag(T.MOLD, seed=1509),
        "skin": T.spotted(SKIN, T.TOXIC, seed=1511, cell=3.2, radius=0.22, density=0.18, glow_pal=T.TOXIC),
        "wart": T.glowing(T.TOXIC_DIM, seed=1513),
        "nail": T.solid(T.COAL, seed=1515, idx=2.0),
        "frame": T.metal(F.BRASS, seed=1517, rust=0.7),
        "glass": T.mirror(seed=1519),
        "mouth": T.mouth(seed=1521),
        "tooth": T.teeth(seed=1523),
        "eye": T.eye(T.EYE_TOXIC, seed=1525),
        "hair": T.shag(HAIR, seed=1527, ragged=0.6),
        "hat": T.cloth(T.SOOT, seed=1529, folds=0.8),
        "band": T.cloth(T.BLOOD, seed=1531),
        "buckle": T.metal(T.RUST, seed=1533, rust=0.8),
        "stem": T.solid(T.BONE, seed=1535),
        "cap": T.cap(seed=1537, cell=2.5),
        "shard": T.mirror(seed=1539),
    }
