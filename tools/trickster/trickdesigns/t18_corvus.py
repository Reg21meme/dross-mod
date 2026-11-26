"""No. 18 Count Corvus, the Crow in the Scarecrow's Coat: a tall crow-man dressed in the clothes it stole off a scarecrow."""
import numpy as np

from firekit import fmats as F
from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 18
ID = "corvus"
NAME = "Count Corvus"
TITLE = "the Crow in the Scarecrow's Coat"
MOOD = "crow lord"
GROUP = "tricksters"
BLURB = ("A crow as tall as a man and a half, standing on scaly black legs, dressed with great dignity in the clothes it "
         "stole off a scarecrow: a long mouldering tailcoat with brass buttons, a bone-white waistcoat, a blood-red "
         "cravat and a battered top hat with a dead flower in its band, dead straw still bursting out of its cuffs and "
         "collar, a brass monocle on one red eye, a cane topped with a bird's skull. It rules a dead field black with "
         "crows, and any crow of the flock may be the Count: it laughs a cawing laugh from one, then another, and when "
         "the flock lifts off at once it strikes from inside the storm of wings. About 5.4 blocks tall.")

HEAD = np.array([0.0, 68.0, -2.0])
HEAD_R = (6.5, 6.5, 7.0)


def build(s):
    # ------------------------------------------------ legs: feathered thighs, scaly shanks bending back, talons
    for sg in (1.0, -1.0):
        hip = np.array([sg * 4.0, 31.0, 2.0])
        knee = np.array([sg * 4.5, 22.0, -3.0])
        heel = np.array([sg * 4.5, 12.0, 4.0])
        foot = np.array([sg * 4.5, 1.5, -1.0])
        s.seg(hip, knee, 6, 6, "thigh", ext=0.5)
        P.straw_burst(s, knee + np.array([0.0, 1.0, 0.0]), (0.0, -1.0, -0.4), n=4, length=3.0, spread=0.5,
                      mat="hackle", seed=int(sg + 11), droop=0.0)
        s.seg(knee, heel, 3, 3, "shank", ext=0.6)
        s.box(heel, (4, 4, 4), "shank")
        s.seg(heel, foot, 3, 3, "shank", ext=0.6)
        s.box(foot, (4, 3, 4), "shank")
        for dx in (-2.6, 0.0, 2.6):
            tip = foot + np.array([dx, -1.0, -6.5 + abs(dx) * 0.4])
            s.seg(foot + np.array([dx * 0.3, 0.0, -1.0]), tip, 1, 2, "shank", side=(1, 0, 0))
            s.cone(tip, tip + np.array([dx * 0.2, -0.6, -2.4]), 1, "claw", w1=1.0, steps=1)
        back = foot + np.array([0.0, -1.0, 4.0])
        s.seg(foot + np.array([0.0, 0.0, 1.0]), back, 1, 2, "shank", side=(1, 0, 0))
        s.cone(back, back + np.array([0.0, -0.5, 2.0]), 1, "claw", w1=1.0, steps=1)

    # ------------------------------------------------ the tailcoat, the waistcoat, the cravat
    s.tube([(0.0, 30.0, 1.0), (0.0, 44.0, 0.5), (0.0, 58.0, 1.0)], [15.0, 16.0, 19.0], "coat",
           depths=[11.0, 11.0, 12.0])
    s.plate((0.0, 45.0, -5.6), (0, 0, -1), (0, 1, 0), 8, 22, 1, "waistcoat")
    for k in range(5):
        s.box((0.0, 37.5 + k * 4.0, -6.3), (1, 1, 1), "brass")
    for sg in (1.0, -1.0):
        s.plate((sg * 5.2, 49.0, -5.1), (sg * 0.45, 0.0, -1.0), (-sg * 0.25, 1.0, 0.0), 4, 18, 1, "lapel")
        s.box((sg * 3.6, 33.0, -5.0), (1, 1, 1), "brass")
    # the long tails behind, split, ragged at their ends
    for sg in (1.0, -1.0):
        top = np.array([sg * 3.6, 34.0, 5.8])
        end = np.array([sg * 4.6, 12.0, 9.5])
        s.seg(top, end, 6, 1, "coat", side=(1, 0, 0), ext=0.5)
        P.tatters(s, end + np.array([-3.0, 0.6, 0.2]), end + np.array([3.0, 0.6, 0.2]), end[1], 5.0, 2, "coat_rag",
                  n=3, out=(0, 0, 1), seed=int(sg + 21))
    # tail feathers under the coat tails
    for dx, lean in ((0.0, 0.0), (-2.6, -1.0), (2.6, 1.0)):
        s.seg((dx * 0.6, 30.0, 4.5), (dx + lean * 2.0, 9.0, 13.5), 4, 1, "feather", side=(1, 0, 0), ext=0.5)
    # the collar standing up behind its neck, straw bursting out of it, the red cravat at its throat
    s.plate((0.0, 61.0, 5.6), (0, 0, 1), (0, 1, 0), 14, 7, 1, "coat")
    for sg in (1.0, -1.0):
        s.plate((sg * 6.6, 61.0, 1.5), (sg, 0, 0), (0, 1, 0), 8, 6, 1, "coat")
        P.straw_burst(s, (sg * 6.0, 60.5, -1.0), (sg, 0.5, -0.3), n=5, length=5.0, spread=0.6, mat="straw",
                      seed=int(sg + 31))
    s.ring((0.0, 58.5, -0.5), (0, 1, 0), 4.8, 2, 2, "cravat", n=8)
    s.blob((0.0, 57.5, -5.6), (2.0, 1.6, 1.4), "cravat", slices=2)
    P.ribbon(s, [(0.0, 56.5, -6.3), (-0.4, 53.0, -6.6), (0.3, 49.5, -6.7)], 3, "cravat", n=3, face=(0, 0, -1))

    # ------------------------------------------------ wings, folded, out through slits in the coat's back
    for sg in (1.0, -1.0):
        root = np.array([sg * 4.5, 54.0, 6.0])
        s.plate(root + np.array([sg * 0.3, 0.5, 0.8]), (0, 0, 1), (0, 1, 0), 4, 7, 1, "slit")
        cov_end = np.array([sg * 8.5, 33.0, 11.0])
        s.seg(root, cov_end, 7, 2, "feather", side=(1, 0, 0), ext=0.5)
        for k, (dx, dz, y) in enumerate(((6.5, 10.5, 9.0), (8.0, 11.5, 6.5), (9.5, 12.5, 8.0))):
            a = np.array([sg * (dx - 0.5), 40.0, dz - 1.5])
            b = np.array([sg * dx, y, dz + 1.0])
            s.seg(a, b, 3, 1, "feather", side=(1, 0, 0), ext=0.5, inflate=0.05 * k)

    # ------------------------------------------------ arms in coat sleeves, straw at the cuffs, clawed bird hands
    def sleeve(shoulder, elbow, wrist):
        s.blob(shoulder, (3.5, 3.5, 3.5), "coat", slices=2)
        s.tube([shoulder, elbow], [6.0, 5.5], "coat")
        s.tube([elbow, wrist], [5.5, 5.0], "coat")
        s.ring(wrist + (elbow - wrist) * 0.1, elbow - wrist, 2.8, 1, 2, "cuff", n=6)
        d = wrist - elbow
        P.straw_burst(s, wrist, d, n=5, length=3.5, spread=0.8, mat="straw", seed=int(abs(wrist[0])))

    r_sh = np.array([-9.0, 55.0, 1.0])
    r_el = np.array([-13.0, 44.0, -1.0])
    r_wr = np.array([-13.5, 34.0, -6.0])
    sleeve(r_sh, r_el, r_wr)
    l_sh = np.array([9.0, 55.0, 1.0])
    l_el = np.array([13.0, 45.0, 0.5])
    l_wr = np.array([9.0, 49.5, -6.0])
    sleeve(l_sh, l_el, l_wr)
    # its right claws round the cane, the cane planted ahead of it, a bird's skull on top
    cane_top = np.array([-13.5, 33.5, -8.5])
    cane_foot = np.array([-14.5, 0.0, -11.0])
    s.seg(cane_foot, cane_top, 2, 2, "cane")
    s.box(cane_foot + np.array([0.0, 1.0, 0.0]), (2, 2, 2), "brass")
    s.blob(r_wr + np.array([0.0, -0.5, -0.8]), (2.0, 2.0, 2.0), "shank", slices=2)
    for dx in (-1.6, 0.0, 1.6):
        k1 = r_wr + np.array([dx, -1.5, -1.5])
        k2 = cane_top + np.array([dx * 0.7, -2.5, -1.4])
        s.seg(k1, k2, 1, 1, "shank")
        s.cone(k2, k2 + np.array([0.0, -1.6, 1.0]), 1, "claw", w1=1.0, steps=1)
    skull = cane_top + np.array([0.0, 2.3, -0.4])
    s.blob(skull, (2.2, 2.0, 2.6), "skull", slices=2)
    s.cone(skull + np.array([0.0, -0.3, -2.2]), skull + np.array([0.0, -1.2, -6.0]), 2, "skull", w1=1.0, steps=2)
    for sg in (1.0, -1.0):
        s.box(skull + np.array([sg * 1.9, 0.4, -0.8]), (1, 1, 1), "socket")
    # its left claws laid on its lapel
    s.blob(l_wr + np.array([-0.5, 0.0, -0.6]), (2.0, 2.0, 2.0), "shank", slices=2)
    for dy in (1.6, 0.0, -1.6):
        tip = np.array([6.2, 49.5 + dy, -6.9])
        s.seg(l_wr + np.array([-1.0, dy * 0.5, -0.8]), tip, 1, 1, "shank")
        s.cone(tip, tip + np.array([-0.4, -1.4, -0.2]), 1, "claw", w1=1.0, steps=1)

    # ------------------------------------------------ the neck and the great crow head
    s.seg((0.0, 57.0, 0.5), (0.0, 64.0, -1.5), 9, 9, "feather")
    for k in range(10):
        a = 2.0 * np.pi * (k + 0.5) / 10
        p = np.array([np.cos(a) * 4.2, 63.0, -1.0 + np.sin(a) * 4.2])
        s.seg(p, p + np.array([np.cos(a) * 1.4, -4.5, np.sin(a) * 1.4]), 2, 1, "hackle",
              side=(-np.sin(a), 0, np.cos(a)))
    s.blob(HEAD, HEAD_R, "feather", slices=4)
    face_z = HEAD[2] - HEAD_R[2]
    # the long thick beak, a little open, glowing green inside, bristles at its root
    s.cone((0.0, 68.8, face_z + 1.5), (0.0, 65.4, face_z - 15.5), 5, "beak", w1=1.0, steps=4)
    s.cone((0.0, 65.2, face_z + 1.5), (0.0, 61.6, face_z - 11.5), 4, "beak", w1=1.0, steps=3)
    s.seg((0.0, 66.4, face_z + 0.5), (0.0, 64.0, face_z - 8.5), 3, 1, "maw", side=(1, 0, 0))
    for sg in (1.0, -1.0):
        s.box((sg * 1.6, 68.4, face_z - 2.0), (1, 1, 1), "nostril")
        s.seg((sg * 2.6, 67.0, face_z + 1.0), (sg * 4.0, 66.5, face_z - 1.5), 1, 1, "hackle")
    # glowing red eyes on the sides of its head, a brass monocle round its left one
    for sg in (1.0, -1.0):
        P.glow_eye(s, (sg * 6.5, 70.0, -6.0), (2, 2), (sg, 0, 0), mat="eye")
    s.ring((6.6, 70.0, -6.0), (1, 0, 0), 2.2, 1, 1, "brass", n=8)
    s.seg((6.8, 67.9, -6.2), (7.2, 64.0, -6.6), 1, 1, "brass")
    # the battered top hat, leaning, a dead flower in its red band, a torn flap at its top
    top = P.top_hat(s, (0.0, 73.5, -1.5), 12.0, 9, 15, mat="hat", band="band", lean=(0.8, 0.0, 0.6))
    s.blob((5.6, 75.5, -1.4), (1.5, 1.5, 1.5), "flower", slices=2)
    s.seg((5.2, 74.5, -1.4), (6.4, 72.5, -2.0), 1, 1, "stem")
    s.plate(top + np.array([-2.0, 0.2, -2.0]), (0.4, 1.0, -0.2), (0, 0, -1), 4, 4, 1, "hat")


def materials():
    return {
        "thigh": T.feathers(T.FEATHER_BLACK, seed=1801),
        "hackle": T.shag(T.FEATHER_BLACK, seed=1803, ragged=0.6),
        "shank": T.solid(T.BEAK, seed=1805, idx=2.4),
        "claw": T.solid(T.COAL, seed=1807, idx=1.0),
        "coat": T.cloth(T.COAT_GREEN, seed=1809, holes=0.06),
        "coat_rag": T.cloth(T.COAT_GREEN, seed=1811, ragged=1.0, holes=0.1),
        "waistcoat": T.cloth(T.BONE, seed=1813, folds=0.5),
        "lapel": T.cloth(T.COAT_GREEN, seed=1815, folds=0.4),
        "brass": T.metal(F.BRASS, seed=1817, rust=0.15),
        "feather": T.feathers(T.FEATHER_BLACK, seed=1819),
        "straw": T.shag(T.STRAW_DEAD, seed=1821),
        "cravat": T.cloth(T.BLOOD, seed=1823, folds=0.6),
        "slit": T.cloth(T.SOOT, seed=1825, ragged=0.8),
        "cuff": T.cloth(T.BONE_DARK, seed=1827),
        "cane": T.solid(T.COAL, seed=1829, idx=2.2),
        "skull": T.bone(seed=1831),
        "socket": T.mouth(seed=1833),
        "beak": T.solid(T.BEAK, seed=1835, idx=3.6),
        "maw": T.glowing(T.TOXIC, seed=1837, base_pal=T.MOUTH),
        "nostril": T.mouth(seed=1839),
        "eye": T.eye(T.EYE_RED, seed=1841),
        "hat": T.cloth(T.SOOT, seed=1843, holes=0.04),
        "band": T.cloth(T.BLOOD, seed=1845),
        "flower": T.solid(T.ROT_PALE, seed=1847, idx=2.6),
        "stem": T.solid(T.WEED, seed=1849, idx=2.0),
    }
