"""No. 6 The Flock, the Murmuration: a scarecrow with no body at all, its shape made of black crows in a ragged coat."""
import numpy as np

from trickkit import tmats as T
from trickkit import tparts as P

NUMBER = 6
ID = "flock"
NAME = "The Flock"
TITLE = "the Murmuration"
MOOD = "crow swarm"
GROUP = "scarecrows"
BLURB = ("A ragged red coat and a battered top hat hung on a rotten pole, and no body at all: its shape is made of black "
         "crows with red eyes, perched along its arms and shoulders, packed inside its open coat, three clustered under "
         "the hat for a face. It stands in the dead wheat at the edge of Blightwood where the crows gather; walk past and "
         "the whole field caws with laughter. Strike it and it bursts into a storm of crows that pecks and claws, then "
         "gathers again on another pole across the field. About 5.5 blocks tall.")

FREE = ("crowfree", "beakfree", "eyefree")

POLE_Z = 5.0
BAR_Y = 62.0
BAR_HALF = 30.0


def crow(s, at, yaw, k=1.0, wings=0.0, free=False, tail_up=0.0):
    if free:
        return P.crow(s, at, yaw, k=k, wings_open=wings, body="crowfree", beak="beakfree", eye="eyefree",
                      tail_up=tail_up)
    return P.crow(s, at, yaw, k=k, wings_open=wings, tail_up=tail_up)


def build(s):
    # The rotten pole and its crossbar.
    s.seg((0.0, -1.0, POLE_Z), (0.0, 84.0, POLE_Z), 3, 3, "pole")
    s.seg((-BAR_HALF, BAR_Y, POLE_Z), (BAR_HALF, BAR_Y, POLE_Z), 3, 3, "pole", side=(0, 0, 1))
    s.box((0.0, BAR_Y, POLE_Z), (5, 5, 5), "rope")
    for ang in (60.0, 180.0, 300.0):
        d = np.array([np.sin(np.radians(ang)), 0.0, np.cos(np.radians(ang))])
        s.seg(np.array([0.0, 8.0, POLE_Z]) + d * 1.0, np.array([0.0, -1.0, POLE_Z]) + d * 8.0, 2, 2, "pole")

    # The coat hung open on the bar: a yoke over the bar, a back, sides, two front panels hanging apart, ragged hems;
    # sleeves along the bar with torn cuffs. Nothing inside but crows.
    s.box((0.0, BAR_Y + 1.5, 3.5), (26, 4, 12), "coat")
    s.plate((0.0, 40.0, 9.0), (0, 0, 1), (0, 1, 0), 22, 46, 1, "coat_rag")
    for sg in (1.0, -1.0):
        s.plate((sg * 11.5, 41.0, 3.5), (sg, 0, 0), (0, 1, 0), 11, 44, 1, "coat_rag")
        s.plate((sg * 8.2, 42.0, -2.8), (sg * 0.55, 0.0, -1.0), (sg * -0.06, 1.0, 0.0), 8, 42, 1, "coat_rag")
        s.plate((sg * 6.5, BAR_Y + 4.5, -1.5), (sg * 0.6, 0.6, -0.8), (0, 1, 0.3), 6, 5, 1, "coat")
        s.tube([(sg * 11.0, BAR_Y, 3.5), (sg * 20.0, BAR_Y + 0.5, 4.0), (sg * 26.0, BAR_Y, 4.5)], [8.0, 7.5, 7.5],
               "coat", depths=[8.0, 7.5, 7.5])
        P.tatters(s, (sg * 26.5, BAR_Y - 3.0, 1.5), (sg * 26.5, BAR_Y - 3.0, 7.5), BAR_Y - 3.0, 6.0, 2, "coat_rag",
                  n=3, out=(sg, 0, 0), seed=int(sg + 3))
    s.plate((4.0, 44.0, 8.4), (0, 0, -1), (0, 1, 0), 5, 6, 1, "patch")

    # Crows perched along both arms (facing out over the field), one taking off from each sleeve's end.
    for sg in (1.0, -1.0):
        for x, yaw, k in ((14.0, 10.0, 1.0), (20.5, -15.0, 1.05), (25.5, 25.0, 0.95)):
            crow(s, (sg * x, BAR_Y + 3.2, 3.5), sg * yaw, k=k)
        crow(s, (sg * 31.0, BAR_Y + 2.5, 4.0), sg * 70.0, k=1.0, wings=0.85, tail_up=1.5)
        # On the shoulders, close in against the head.
        crow(s, (sg * 8.0, BAR_Y + 3.5, 5.0), sg * -20.0, k=1.1)
    # Packed inside the open coat, clinging to the pole, peering out between its front panels.
    for x, y, yaw, k in ((2.0, 20.0, 15.0, 1.05), (-2.0, 27.0, -10.0, 1.1), (2.0, 34.0, 15.0, 1.15),
                         (-1.5, 41.0, -5.0, 1.1), (2.5, 48.0, 20.0, 1.0), (-2.0, 54.5, -15.0, 1.0)):
        crow(s, (x, y, POLE_Z - 1.0), yaw, k=k)
    # Three clustered at the top of the pole under the hat: its face, their red eyes its eyes.
    crow(s, (0.0, 67.0, POLE_Z - 1.0), 0.0, k=1.5)
    crow(s, (-5.0, 65.5, POLE_Z + 0.5), -28.0, k=1.25)
    crow(s, (5.0, 66.0, POLE_Z + 0.5), 28.0, k=1.25)

    # The battered top hat, tipped over the cluster, its crown dented, a black feather in its band.
    hat_base = np.array([0.0, 79.5, POLE_Z - 2.0])
    top = P.top_hat(s, hat_base, 13.0, 9, 17, mat="hat", band="hatband", lean=(-1.5, 0.0, 0.5))
    s.box(top + np.array([1.5, -1.0, 0.0]), (4, 2, 7), "hat", rot=(0.0, 0.0, 18.0))
    s.seg(hat_base + np.array([4.0, 1.5, -2.0]), hat_base + np.array([7.0, 10.0, 1.0]), 1, 2, "feather",
          side=(0, 0, 1))

    # A few crows flying round it, and two pecking at the dirt by its pole's foot (free of the body).
    crow(s, (-34.0, 84.0, -6.0), -60.0, k=1.0, wings=1.0, free=True, tail_up=1.0)
    crow(s, (30.0, 92.0, 8.0), 120.0, k=0.9, wings=1.0, free=True, tail_up=1.0)
    crow(s, (12.0, 104.0, -10.0), 30.0, k=0.85, wings=0.9, free=True, tail_up=1.0)
    crow(s, (-9.0, 0.0, -6.0), 60.0, k=1.0, free=True)
    crow(s, (11.0, 0.0, -2.0), -110.0, k=0.95, free=True)


def materials():
    crow = T.feathers(T.FEATHER_BLACK, seed=601)
    beak = T.solid(T.BEAK, seed=603)
    eye = T.eye(T.EYE_RED, seed=605)
    return {
        "pole": T.rotwood(seed=607),
        "rope": T.shag(T.BURLAP_DARK, seed=609, ragged=0.0),
        "coat": T.cloth(T.BLOOD, seed=611, holes=0.06),
        "coat_rag": T.cloth(T.BLOOD, seed=613, ragged=1.0, holes=0.18),
        "patch": T.cloth(T.BURLAP, seed=615),
        "hat": T.cloth(T.SOOT, seed=617, folds=0.5),
        "hatband": T.cloth(T.BURLAP_DARK, seed=619),
        "feather": T.feathers(T.FEATHER_BLACK, seed=621),
        "crow": crow,
        "beak": beak,
        "crow_eye": eye,
        "crowfree": T.feathers(T.FEATHER_BLACK, seed=623),
        "beakfree": T.solid(T.BEAK, seed=625),
        "eyefree": T.eye(T.EYE_RED, seed=627),
    }
