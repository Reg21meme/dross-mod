"""No. 1 Rotgrin, the Laughing Blight: a rotting scarecrow on a pole it hops on, a grin of poison light, Blightcaps on its hat."""
import numpy as np

from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 1
ID = "rotgrin"
NAME = "Rotgrin"
TITLE = "the Laughing Blight"
MOOD = "rot scarecrow"
GROUP = "scarecrows"
BLURB = ("The scarecrow of Blightwood's dead fields, the one the rats won't go near: a burlap sack for a head with a grin "
         "stitched far too wide and poison-green light shining out through it and its cut eyes, a straw hat as wide as a "
         "cart sprouting Blightcaps, a long black coat on its crossbar dripping with mould, a scythe of rusted iron. It "
         "stands in a field of dead wheat among a dozen scarecrows just like it; step between the rows and every head "
         "turns at once, the field fills with laughter, and it hops on its pole from one to the next. Only the real one "
         "bleeds ooze when struck. About 6 blocks tall with its hat.")

POLE_Z = 5.0
BAR_Y = 64.0
BAR_HALF = 33.0
HEAD = np.array([0.0, 78.0, 0.0])
HEAD_R = (9.5, 9.0, 8.5)
FACE_Z = HEAD[2] - HEAD_R[2]


def build(s):
    # The rotten pole it hops on, its crossbar lashed on, three short braces at its foot in a puddle of ooze.
    s.seg((0.0, -1.0, POLE_Z), (0.0, 84.0, POLE_Z), 4, 4, "pole")
    s.seg((-BAR_HALF, BAR_Y, POLE_Z), (BAR_HALF, BAR_Y, POLE_Z), 3, 3, "pole", side=(0, 0, 1))
    s.box((0.0, BAR_Y, POLE_Z), (6, 5, 6), "rope")
    for ang in (0.0, 120.0, 240.0):
        d = np.array([np.sin(np.radians(ang)), 0.0, np.cos(np.radians(ang))])
        s.seg(np.array([0.0, 9.0, POLE_Z]) + d * 1.5, np.array([0.0, -1.0, POLE_Z]) + d * 9.0, 2, 2, "pole")
    s.box((0.0, 0.0, POLE_Z), (16, 2, 14), "ooze")
    s.box((3.0, 0.0, POLE_Z - 6.0), (8, 2, 6), "ooze")

    # The coat: a stuffed torso over the bar, its skirts hanging in tatters, a row of bone buttons, a torn pocket.
    s.tube([(0.0, 36.0, 1.5), (0.0, 50.0, 1.0), (0.0, 66.0, 2.0)], [17.0, 18.0, 22.0], "coat",
           depths=[11.0, 11.0, 12.0])
    P.tatters(s, (-8.5, 37.0, -4.0), (8.5, 37.0, -4.0), 37.0, 16.0, 4, "coat_rag", n=5, seed=1)
    P.tatters(s, (-8.5, 37.0, 7.0), (8.5, 37.0, 7.0), 37.0, 20.0, 4, "coat_rag", n=5, out=(0, 0, 1), seed=3)
    for sg in (1.0, -1.0):
        P.tatters(s, (sg * 9.0, 37.0, -2.0), (sg * 9.0, 37.0, 5.0), 37.0, 14.0, 3, "coat_rag", n=2,
                  out=(sg, 0, 0), seed=5)
    for k in range(4):
        s.box((0.0, 40.0 + k * 6.0, -4.6), (2, 2, 1), "button")
    s.plate((5.0, 47.0, -4.2), (0, 0, -1), (0, 1, 0), 5, 6, 1, "patch")
    s.plate((-4.0, 56.0, -4.3), (0, 0, -1), (0, 1, 0), 4, 4, 1, "patch")
    # Its belly split open on its left: glowing ooze running out of the straw.
    s.plate((-5.0, 44.0, -4.4), (0, 0, -1), (0, 1, 0), 4, 5, 1, "rot")
    for k in range(3):
        x = -6.0 + k * 1.5
        s.seg((x, 42.0, -4.9), (x - 0.3, 33.0 - k * 2.0, -5.3), 1, 1, "ooze")
    # A burlap stole round its neck, its ends hanging down its front.
    s.ring((0.0, 66.0, 1.5), (0, 1, 0), 8.5, 3, 3, "stole", n=8)
    for sg in (1.0, -1.0):
        P.ribbon(s, [(sg * 5.0, 66.0, -6.0), (sg * 5.5, 58.0, -6.2), (sg * 6.5, 50.0, -6.0), (sg * 6.0, 44.0, -6.4)],
                 4, "stole", n=4, face=(0, 0, -1))

    # Sleeves out along the bar; dead straw bursting from the cuffs, strings of mould hanging under them.
    for sg in (1.0, -1.0):
        s.tube([(sg * 9.0, 63.0, 2.0), (sg * 20.0, 64.5, 3.0), (sg * 29.0, 64.0, 3.5)], [9.0, 8.0, 8.0], "coat",
               depths=[9.0, 8.0, 8.0])
        s.ring((sg * 29.5, 64.0, 3.5), (1, 0, 0), 4.6, 2, 2, "rope", n=8)
        P.straw_burst(s, (sg * 31.0, 63.5, 3.0), (sg, -0.6, 0.0), n=6, length=7.0, spread=0.7, seed=int(sg + 2))
        for k, x in enumerate((13.0, 18.0, 23.0)):
            s.seg((sg * x, 60.5, 3.5), (sg * (x + 0.5), 55.0 - (k % 2) * 3.0, 3.5), 1, 1, "mouldstring")
    # Its right hand holds the scythe; its left is a fistful of twig fingers with long black nails.
    s.blob((-32.5, 63.0, 2.5), (3.0, 3.0, 3.0), "glove", slices=2)
    P.scythe(s, (-33.0, 63.0, 0.5), (0.0, 1.0, -0.12), (-0.35, 0.0, -1.0), haft_len=60.0, blade_len=28.0,
             haft_mat="pole", blade_mat="blade", above=26.0, bulge=6.0, blade_w=4)
    s.blob((32.5, 63.5, 3.0), (3.0, 3.0, 3.0), "glove", slices=2)
    for k, (dx, dz) in enumerate(((2.0, -3.0), (3.5, -1.0), (3.5, 1.5), (2.0, 3.5))):
        base = np.array([34.0, 62.5, 3.0 + dz * 0.4])
        knuckle = base + np.array([dx, -3.0, dz - 1.5])
        tip = knuckle + np.array([dx * 0.4, -6.0 - k % 2, dz * 0.4 - 1.0])
        s.seg(base, knuckle, 1, 1, "twig")
        s.seg(knuckle, tip, 1, 1, "nail")

    # The trousers dangling (it never touches the ground but by its pole), straw out of the ankles.
    for sg in (1.0, -1.0):
        s.tube([(sg * 4.5, 38.0, 1.0), (sg * 5.5, 25.0, -0.5), (sg * 5.0, 14.0, 1.5)], [8.0, 7.0, 6.0], "trousers")
        P.straw_burst(s, (sg * 5.0, 12.5, 1.5), (0.0, -1.0, 0.0), n=5, length=6.0, spread=0.6, seed=int(sg + 7),
                      droop=0.0)
        s.plate((sg * 6.0, 26.0, -3.1), (0, 0, -1), (0, 1, 0), 4, 4, 1, "patch")

    # The sack head, cinched at the neck with rope, its top tied off.
    s.ring((0.0, 69.0, 0.5), (0, 1, 0), 5.0, 2, 2, "rope", n=8)
    s.blob(HEAD, HEAD_R, "burlap", slices=5)
    s.seg(HEAD + np.array([0.0, 8.0, 0.5]), HEAD + np.array([0.8, 11.5, 1.0]), 3, 3, "burlap")
    # Its face: a grin of poison light stitched far too wide, two cut eyes glowing, stitched brows slanting in.
    P.grin(s, (0.0, 73.5, FACE_Z + 0.4), 8.0, 2.4, (0, 0, -1), mat="mouthglow", w=2, h=2, stitch="stitch", n=9,
           wrap=3.6)
    for sg in (1.0, -1.0):
        P.glow_eye(s, (sg * 3.8, 80.0, FACE_Z + 0.4), (3, 3), (0, 0, -1), mat="eye")
        s.seg((sg * 1.6, 83.8, FACE_Z - 0.2), (sg * 6.0, 82.6, FACE_Z + 0.3), 1, 1, "stitch", side=(0, 0, -1))
    # The straw hat: a brim as wide as a cart, Blightcaps sprouting from it, rags of mould hanging off its edge.
    hat_c = HEAD + np.array([0.0, 8.5, 0.0])
    P.brim_hat(s, hat_c, 34, 31, crown=(8.0, 3.5, 7.5), mat="hat", band="hatband")
    for x, z, h, r in ((-11.0, -9.0, 3.0, 3.0), (-13.0, 4.0, 2.0, 2.5), (11.0, 8.0, 4.0, 3.5), (6.0, -11.0, 2.0, 2.0),
                       (-4.0, 11.0, 2.0, 2.5)):
        base = hat_c + np.array([x, 0.5, z])
        s.seg(base, base + np.array([0.0, h, 0.0]), max(1.0, r * 0.5), max(1.0, r * 0.5), "stem")
        s.blob(base + np.array([0.0, h + 0.8, 0.0]), (r, 1.2, r), "cap", slices=1)
    for k, x in enumerate((-13.0, -6.0, 2.0, 9.0, 14.0)):
        top = hat_c + np.array([x, -0.6, -15.0])
        s.seg(top, top + np.array([0.3, -3.0 - (k % 3) * 1.5, -0.4]), 2, 1, "hat_rag", side=(1, 0, 0))
    # A black crow on the brim, watching with red eyes.
    P.crow(s, hat_c + np.array([-6.0, 0.5, -8.0]), -25.0, k=0.9)


def materials():
    return {
        "pole": T.rotwood(seed=101),
        "ooze": T.ooze(seed=103),
        "rope": T.shag(T.BURLAP_DARK, seed=105, ragged=0.0),
        "coat": T.cloth(T.SOOT, seed=107, holes=0.06),
        "coat_rag": T.cloth(T.SOOT, seed=109, ragged=1.0, holes=0.1),
        "button": T.bone(seed=111),
        "patch": T.cloth(T.BURLAP, seed=113),
        "rot": T.rot_flesh(seed=115, cracks=0.7, cell=2.5, width=0.7),
        "stole": T.cloth(T.BLOOD, seed=117, folds=0.6),
        "straw": T.shag(T.STRAW_DEAD, seed=119),
        "mouldstring": T.glowing(T.TOXIC_DIM, seed=121),
        "glove": T.cloth(T.BURLAP_DARK, seed=123),
        "blade": T.metal(T.RUST, seed=125, rust=0.9),
        "twig": T.rotwood(seed=127),
        "nail": T.solid(T.COAL, seed=129, idx=2.5),
        "trousers": T.cloth(T.BURLAP, seed=131, holes=0.08),
        "burlap": T.cloth(T.BURLAP, seed=133, folds=0.6),
        "mouthglow": T.glowing(T.TOXIC, seed=135, base_pal=T.MOUTH),
        "stitch": T.solid(T.BONE_DARK, seed=137, idx=1.5),
        "eye": T.eye(T.EYE_TOXIC, seed=139),
        "hat": T.cloth(T.STRAW_DEAD, seed=141, holes=0.08),
        "hatband": T.cloth(T.BLOOD, seed=143),
        "hat_rag": T.cloth(T.MOLD, seed=145, ragged=1.0),
        "stem": T.solid(T.BONE, seed=147),
        "cap": T.cap(seed=149, cell=3.0),
        "crow": T.feathers(T.FEATHER_BLACK, seed=151),
        "beak": T.solid(T.BEAK, seed=153),
        "crow_eye": T.eye(T.EYE_RED, seed=155),
    }
