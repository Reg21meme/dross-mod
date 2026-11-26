"""No. 11 Stalk Wraith, Hunger of the Fallow Field: a gaunt, hunched thing of bundled dead stalks with scythe fingers."""
import numpy as np

from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 11
ID = "stalkwraith"
NAME = "Stalk Wraith"
TITLE = "Hunger of the Fallow Field"
MOOD = "stalk wraith"
GROUP = "mimics"
BLURB = ("A gaunt, hunched thing made of dead grain stalks bound with twine, its arms so long they drag, each hand three "
         "curved rusted scythe-blades; its head is a sheaf whose ears flare up round it like a crown, two poison-green "
         "eyes peering out between the stalks above a jaw of splinters, a tattered burlap shroud on its shoulders. It "
         "lies flat among the rows of a fallow field in the heart of Blightwood, just another heap of dead wheat; walk "
         "through and the whole field rustles and whispers with laughter, and it rises behind you and reaps. About 7 "
         "blocks tall with its crown, hunched.")

HEAD = np.array([0.0, 89.0, -21.0])
SHOULDER_Y = 80.0
SHOULDER_Z = -9.0


def bundle(s, a, b, w, mat, n=3, spread=1.6, binds=(), bind="twine", twist=0.0):
    """A bundle of `n` stalks from a to b (each `w` thick), tied with twine at the shares `binds` along it."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    d = b - a
    L = np.linalg.norm(d)
    u = d / max(L, 1e-6)
    ref = np.array([0.0, 0.0, 1.0]) if abs(u[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    side = np.cross(u, ref)
    side /= max(np.linalg.norm(side), 1e-6)
    other = np.cross(u, side)
    for k in range(n):
        ang = 2.0 * np.pi * k / n + twist
        o = side * np.cos(ang) * spread + other * np.sin(ang) * spread
        s.seg(a + o, b + o * 0.85, w, w, mat, ext=0.4, inflate=0.05 * k)
    for t in binds:
        s.ring(a + d * t, u, spread + w * 0.5 + 0.3, 1, 2, bind, n=6)


def build(s):
    # Legs: bundles thinning down to the ankle, roots splaying out into the dirt.
    for sg in (1.0, -1.0):
        hip = np.array([sg * 5.5, 44.0, 3.0])
        knee = np.array([sg * 7.5, 23.0, -3.0])
        ankle = np.array([sg * 6.5, 6.0, 1.0])
        bundle(s, hip, knee, 2, "stalk", n=3, spread=1.6, binds=(0.15,))
        bundle(s, knee, ankle, 2, "stalk", n=3, spread=1.1, binds=(0.5,))
        s.ring(knee, (0, 1, 0), 2.8, 1, 3, "twine", n=6)
        for dx, dz in ((sg * 2.0, -8.0), (sg * 7.0, -3.0), (sg * 5.0, 5.0), (-sg * 2.5, 6.0), (-sg * 3.0, -5.0)):
            s.curve([ankle, ankle + np.array([dx * 0.5, -3.5, dz * 0.5]), ankle + np.array([dx, -6.5, dz])], 2,
                    [2.0, 1.0], "root")
    # Hips: a knot of stalks bound tight.
    bundle(s, (-6.0, 44.0, 3.0), (6.0, 44.0, 3.0), 3, "stalk", n=3, spread=2.0)
    s.ring((0.0, 45.0, 3.0), (0, 1, 0), 6.5, 2, 3, "twine", n=8)
    # The torso: four bundles leaning forward from the hips to the hunched shoulders, bound with twine.
    for k, (x0, x1) in enumerate(((-4.0, -8.0), (-1.5, -3.0), (1.5, 3.0), (4.0, 8.0))):
        bundle(s, (x0, 45.0, 3.5), (x1, SHOULDER_Y, SHOULDER_Z), 2, "stalk_band", n=2, spread=1.2,
               binds=(0.3, 0.68), twist=k * 0.7)
    # Ribs of bent stalks across its chest and back.
    for y, z in ((56.0, -2.0), (63.0, -4.5), (70.0, -6.5)):
        s.seg((-7.0, y, z - 1.0), (7.0, y, z - 1.0), 1, 1, "stalk", side=(0, 1, 0))
    s.seg((-10.0, SHOULDER_Y, SHOULDER_Z), (10.0, SHOULDER_Y, SHOULDER_Z), 3, 3, "stalk", side=(0, 0, 1))
    # The burlap shroud over its shoulders, hanging in tatters down its back and a little down its front.
    s.tube([(0.0, 73.0, -4.0), (0.0, 80.0, -8.5), (0.0, 84.0, -11.5)], [24.0, 27.0, 14.0], "shroud",
           depths=[14.0, 15.0, 10.0])
    P.tatters(s, (-12.0, 75.0, 2.0), (12.0, 75.0, 2.0), 75.0, 28.0, 4, "shroud_rag", n=6, out=(0, 0, 1), seed=11)
    P.tatters(s, (-11.0, 77.0, -15.0), (-4.0, 77.0, -15.5), 77.0, 10.0, 3, "shroud_rag", n=2, seed=13)
    P.tatters(s, (4.0, 77.0, -15.5), (11.0, 77.0, -15.0), 77.0, 12.0, 3, "shroud_rag", n=2, seed=17)
    # The cowl rising behind its head.
    s.plate((0.0, 88.0, -13.5), (0, 0.5, -1), (0, 1, 0), 15, 10, 2, "shroud")
    # A blood-red rag knotted across its chest, its end hanging.
    P.ribbon(s, [(8.5, 76.0, -12.0), (3.0, 66.0, -8.0), (-3.0, 56.0, -4.5), (-6.5, 48.0, -1.0)], 4, "sash", n=5,
             face=(0, 0.3, -1))
    s.box((-6.5, 47.0, -1.0), (4, 4, 3), "sash")
    P.ribbon(s, [(-6.5, 46.0, -2.0), (-7.5, 39.0, -3.0), (-7.0, 32.0, -2.0)], 3, "sash_rag", n=3, face=(0, 0, -1))

    # The arms: so long they nearly drag, each hand three curved rusted scythe-blades.
    for sg in (1.0, -1.0):
        sh = np.array([sg * 11.0, SHOULDER_Y, SHOULDER_Z])
        el = np.array([sg * 17.0, 57.0, -15.0])
        wr = np.array([sg * 16.0, 32.0, -19.0])
        bundle(s, sh, el, 2, "stalk", n=2, spread=1.1, binds=(0.5,))
        bundle(s, el, wr, 2, "stalk", n=2, spread=1.0, binds=(0.6,))
        s.ring(el, (0, 1, 0), 2.5, 1, 3, "twine", n=6)
        s.box(wr, (5, 4, 5), "twine")
        for k, off in enumerate((-2.2, 0.0, 2.2)):
            base = wr + np.array([sg * off * 0.6, -1.5, off])
            pts = [base, base + np.array([sg * off * 0.3, -7.0, -2.5]),
                   base + np.array([sg * off * 0.5, -13.0, -7.0 - k]), base + np.array([sg * off * 0.6, -15.5, -13.0])]
            for a, b in zip(pts[:-1], pts[1:]):
                s.seg(a, b, 1, 3, "blade", side=(1, 0, 0), ext=0.4)

    # The neck: stalks reaching forward and up out of the hunch.
    bundle(s, (0.0, SHOULDER_Y + 1.0, SHOULDER_Z - 1.0), HEAD + np.array([0.0, -6.0, 2.0]), 2, "stalk", n=3,
           spread=1.4)
    # The head: a sheaf, bound at its middle, with a dark gap behind its face.
    s.box(HEAD + np.array([0.0, -1.0, 1.0]), (9, 12, 7), "mouth")
    for k in range(9):
        a = 2.0 * np.pi * k / 9
        o = np.array([np.cos(a) * 4.0, 0.0, np.sin(a) * 3.5])
        s.seg(HEAD + o * 0.8 + np.array([0.0, -8.0, 0.0]), HEAD + o + np.array([0.0, 8.0, 0.0]), 2, 2, "stalk",
              inflate=0.05 * (k % 3))
    s.ring(HEAD + np.array([0.0, 4.0, 0.0]), (0, 1, 0), 4.8, 1, 2, "twine", n=8)
    # Its ears flaring up and out round its head like a crown.
    crown = HEAD + np.array([0.0, 8.0, 0.0])
    for k in range(12):
        a = 2.0 * np.pi * (k + 0.5) / 12
        out = np.array([np.cos(a), 0.0, np.sin(a)])
        tip = crown + out * (12.0 + (k % 2) * 3.5) + np.array([0.0, 6.0 + (k % 3) * 2.5, 0.0])
        mid = crown + out * 6.0 + np.array([0.0, 4.5 + (k % 3) * 1.0, 0.0])
        s.seg(crown + out * 2.5, mid, 1, 1, "stalk")
        s.seg(mid, tip, 1, 1, "stalk")
        s.seg(tip, tip + (tip - crown) / np.linalg.norm(tip - crown) * 4.0, 1, 2, "ear",
              side=np.array([-np.sin(a), 0.0, np.cos(a)]))
    # Two glowing eyes peering between the front stalks, and a jaw of splinters under them.
    fz = HEAD[2] - 4.6
    for sg in (1.0, -1.0):
        P.glow_eye(s, (sg * 1.9, HEAD[1] + 1.0, fz), (2, 2), (0, 0, -1), mat="eye")
    for k, x in enumerate((-3.0, -1.5, 0.0, 1.5, 3.0)):
        top = np.array([x, HEAD[1] - 4.0, fz - 0.2])
        s.cone(top, top + np.array([x * 0.15, -3.5 - (k % 2) * 1.5, -0.6]), 1, "splinter", w1=1.0, steps=1)
    s.seg((-3.8, HEAD[1] - 3.5, fz + 0.3), (3.8, HEAD[1] - 3.5, fz + 0.3), 1, 1, "splinter", side=(0, 1, 0))


def materials():
    return {
        "stalk": T.stalks(T.STRAW_DEAD, seed=1101),
        "stalk_band": T.stalks(T.STRAW_DEAD, seed=1103, bands=(0.3, 0.68)),
        "twine": T.shag(T.BURLAP_DARK, seed=1105, ragged=0.0),
        "root": T.rotwood(seed=1107),
        "shroud": T.cloth(T.BURLAP, seed=1109, holes=0.1),
        "shroud_rag": T.cloth(T.BURLAP, seed=1111, ragged=1.0, holes=0.12),
        "sash": T.cloth(T.BLOOD, seed=1113, folds=0.6),
        "sash_rag": T.cloth(T.BLOOD, seed=1115, ragged=1.0),
        "blade": T.metal(T.RUST, seed=1117, rust=0.9),
        "mouth": T.mouth(seed=1119),
        "ear": T.stalks(T.STRAW, seed=1121),
        "eye": T.eye(T.EYE_TOXIC, seed=1123),
        "splinter": T.solid(T.BONE_DARK, seed=1125, idx=2.4),
    }
