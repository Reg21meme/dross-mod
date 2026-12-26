"""
Every boss trophy baked into a still model the game builds once with the land around it, like any block, instead of
drawing it again every frame (December 26, 2026, a player on CurseForge: "The King Trophy causes noticeable lag. 20
trophies placed together are more intimidating than the king itself"; the user: "fix all the trophies lag").

Before this, GeckoLib drew each placed trophy every frame: it posed every bone, turned every box and wrote every corner
of every face again, and once more for each glowing layer (the Rat King's 3 times a frame, the Colossus's 8 with its
flowing lava). The trophies never move, so the pose is worked out here once, the way GeckoLib works it out
(Minecraft 1.21.1, NeoForge 21.1, GeckoLib 4.9.6):

  GeoBlockRenderer.preRender   translate (0.5, 0, 0.5)
  rotateBlock                  the facing's turn (here none: north; the blockstate turns the others), then the
                               design's scale (each trophy's own renderer)
  each bone                    translate (-x, y, z) of its animated position / 16, about its pivot: Rz Ry Rx of
                               (-x, -y, z) degrees (its rest rotation plus the pose's), its scale (RenderUtil);
                               a bone the pose scales to 0 is skipped with everything on it (the trophies' renderers)
  each box                     about its own pivot: Rz Ry Rx (BakedModelFactory, RenderUtil.rotateMatrixAroundCube)
  each face                    the corners and texture spots of BakedModelFactory / VertexSet / GeoQuad
                               (box UV from the box's whole sizes, or the face's own spot)

The pose is each design's animation at its first keyframe (every trophy animation holds still). What the game draws:

  the base         cut out (texels under alpha 0.1 dropped), no face culled: GeckoLib drew both sides of every
                   face, so a face whose back can be seen (a flat box, a box with see-through texels or a missing
                   face) gets its back too, right after it, so where two faces lie on each other the later one
                   still shows, as before. A closed box of solid texels only shows its fronts.
  glowing layers   full bright (no shading), see-through, at the design's strength (baked into the texels' alpha);
                   texels GeckoLib's shader dropped (alpha x strength under 0.1) dropped here too; layers drawn one
                   after another with the same light are blended into one (the Rat King's glow and rage, the
                   Colossus's and the Emberdactyl's glow and cracks)
  lit layers       see-through and lit (the Huntsman's ice, the Lord of the Flock's overlay and clear parts)
  the Colossus's   streams: their cool colour always there, cut out and full bright (the first of the old dissolve
  lava             passes, which never changed); the moving bands of hot lava still drawn every frame, but only the
                   faces with streams (ColossusTrophyFlowRenderer: the hot and cool textures' alphas as before)

Faces a layer leaves wholly see-through aren't written. Each layer's texture is cut down to the spots its faces use,
packed in one sheet per trophy (the Lord of the Flock's, one per design), its sides a multiple of 16 (so the block
atlas keeps its 4 mipmap levels), each spot ringed by copies of its edge texels.

Writes, in assets/dross/:
  trophy_mesh/<trophy>/design_<n>.bin           each design's faces (TrophyMesh reads them; the format below)
  textures/block/trophy/<sheet>.png             the sheets (in the block atlas)
  models/block/trophy/<trophy>/design_<n>.json  each design's block model ("dross:trophy_mesh", TrophyMeshLoader)
  blockstates/<trophy>_trophy.json              design x facing -> its model, turned (north 0, east 90, south 180,
                                                west 270: GeckoLib's rotateBlock)
  models/item/<trophy>_trophy.json, models/item/<trophy>_trophy/design_<n>.json
                                                the item: the 3D trophy in the hand, on the ground and in frames,
                                                its picture in an inventory slot (neoforge:separate_transforms;
                                                the design by the item's "dross:design", the number / 100)
  models/item/trophy_icon.json                  a picture filling a slot
  textures/item/<trophy>_trophy/design_<n>.png  the pictures, drawn from the baked faces the way the 3D trophy
                                                showed in a slot (see icon())
and the pictures' preview in each boss's trophy previews.

The mesh file (big-endian, java.io.DataInputStream):
  int 0x44544D32 ("DTM2"), int face count, 3 x float the corners' lowest x, y, z and 3 x float their spread (in the
  block, north facing), then each face:
  byte kind (0 base, 1 lit layer, 2 glowing layer, 3 the Colossus's still streams, 4 its hot lava, 5 its cool lava),
  byte flags (1: its back too), 4 x (3 x unsigned short its corner, lowest + spread x n / 65535; 2 x unsigned short
  its spot in the sheet, u and v x 65535), 3 x byte its normal x 127.

The GeckoLib models, animations and textures the trophy generators write stay where they are (this reads them) but
are left out of the mod's jar (build.gradle). Run after changing a trophy:
  python tools/trophies/bake.py [rat_king|colossus|huntsman|emberdactyl|trickster ...]
(each trophy generator runs it for its own trophy when it's done).
"""
import json
import math
import os
import re
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ASSETS = os.path.join(ROOT, "src", "main", "resources", "assets", "dross")
BOSS_JAVA = os.path.join(ROOT, "src", "main", "java", "com", "reg21meme", "dross", "boss")
PREVIEWS = os.path.join(ROOT, "boss-previews")

CUTOUT_ALPHA = 26          # vanilla's cut-out shaders drop a texel under alpha 0.1 (25.5 of 255)
DROP = 0.1                 # GeckoLib's see-through shaders drop a fragment under this alpha
STREAM_ALPHA = 191         # the Colossus's lowest stream alpha (TrophyLayer.LOWEST_STREAM_ALPHA): a texel under it
                           # never draws
PAD = 1                    # texels of edge copies round each spot in a sheet
SHEET_STEP = 16            # a sheet's sides are a multiple of this (the block atlas's 4 mipmap levels)

KIND_BASE, KIND_LIT, KIND_GLOW, KIND_STREAMS, KIND_HOT, KIND_COOL = range(6)
FLAG_BACK = 1

FACES = ("west", "east", "north", "south", "up", "down")
FACE_NORMALS = {
    "west": (-1.0, 0.0, 0.0), "east": (1.0, 0.0, 0.0),
    "north": (0.0, 0.0, -1.0), "south": (0.0, 0.0, 1.0),
    "up": (0.0, 1.0, 0.0), "down": (0.0, -1.0, 0.0),
}

# The 3D trophy's views as an item (the hand-written item models these replace).
DISPLAY = {
    "gui": {"rotation": [25, 210, 0], "translation": [0, 0, 0], "scale": [0.72, 0.72, 0.72]},
    "ground": {"rotation": [0, 0, 0], "translation": [0, 3, 0], "scale": [0.35, 0.35, 0.35]},
    "fixed": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.6, 0.6, 0.6]},
    "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.375, 0.375, 0.375]},
    "thirdperson_lefthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.375, 0.375, 0.375]},
    "firstperson_righthand": {"rotation": [0, 225, 0], "translation": [0, 0, 0], "scale": [0.4, 0.4, 0.4]},
    "firstperson_lefthand": {"rotation": [0, 225, 0], "translation": [0, 0, 0], "scale": [0.4, 0.4, 0.4]},
}
ICON_MODEL = {
    "render_type": "minecraft:translucent",
    "gui_light": "front",
    "textures": {"particle": "#icon"},
    "elements": [{"from": [0, 0, 8], "to": [16, 16, 8],
                  "faces": {"south": {"uv": [0, 0, 16, 16], "texture": "#icon"}}}],
}


# ---------------------------------------------------------------- the trophies

def _tex(path):
    return os.path.join(ASSETS, "textures", *path.split("/"))


def _models(java, pattern, fields):
    """Each design's numbers from its generated Java table: {number: {field: value}}."""
    with open(os.path.join(BOSS_JAVA, *java.split("/")), encoding="utf-8") as f:
        text = f.read()
    out = {}
    for m in re.finditer(pattern, text):
        values = {k: float(m.group(k)) for k in fields}
        out[int(m.group("n"))] = values
    if not out:
        raise RuntimeError(f"no designs read from {java}")
    return out


F = r"(-?[0-9.]+)F"


def rat_king():
    table = _models("ratking/trophy/RatKingTrophyModels.java",
                    r'new Model\((?P<n>\d+), \d+, "[^"]*", "[^"]*", (?P<scale>-?[0-9.]+)F, (?P<glow>-?[0-9.]+)F, '
                    r'(?P<rage>-?[0-9.]+)F', ("scale", "glow", "rage"))
    base = "block/rat_king_trophy/rat_king_trophy"
    return dict(name="rat_king", particle="minecraft:block/green_terracotta",
                preview="blightwood/rat_king/trophies/icons.png",
                designs=[dict(n=n, geo="geo/block/rat_king_trophy.geo.json",
                              anim=("animations/block/rat_king_trophy.animation.json", f"animation.rat_king_trophy.design_{n}"),
                              scale=t["scale"], sheet="rat_king",
                              layers=[("base", _tex(base + ".png"), KIND_BASE, 1.0),
                                      ("glow", _tex(base + "_glow.png"), KIND_GLOW, t["glow"]),
                                      ("rage", _tex(base + "_rage.png"), KIND_GLOW, t["rage"])])
                         for n, t in sorted(table.items())])


def colossus():
    table = _models("trophy/TrophyModels.java",
                    r'new Model\((?P<n>\d+), TrophyStyle\.\w+, (?P<scale>-?[0-9.]+)F, (?P<glow>-?[0-9.]+)F, '
                    r'(?P<cracks>-?[0-9.]+)F', ("scale", "glow", "cracks"))
    look = "entity/cinder_colossus/saddleback"
    return dict(name="colossus", particle="minecraft:block/blackstone",
                preview="cinder_wastes/cinder_colossus/trophy_icons.png",
                designs=[dict(n=n, geo="geo/block/colossus_trophy.geo.json",
                              anim=("animations/block/colossus_trophy.animation.json", f"animation.colossus_trophy.design_{n}"),
                              scale=t["scale"], sheet="colossus",
                              layers=[("base", _tex(look + ".png"), KIND_BASE, 1.0),
                                      ("glow", _tex(look + "_glow.png"), KIND_GLOW, t["glow"]),
                                      ("cracks", _tex(look + "_cracks.png"), KIND_GLOW, t["cracks"])],
                              flow=(_tex(f"block/colossus_trophy/design_{n}_flow.png"),
                                    _tex(f"block/colossus_trophy/design_{n}_flow_base.png")))
                         for n, t in sorted(table.items())])


def huntsman():
    table = _models("huntsman/trophy/HuntsmanTrophyModels.java",
                    r'new Model\((?P<n>\d+), \d+, "[^"]*", "[^"]*", (?P<scale>-?[0-9.]+)F, (?P<glow>-?[0-9.]+)F',
                    ("scale", "glow"))
    base = "block/huntsman_trophy/huntsman_trophy"
    return dict(name="huntsman", particle="minecraft:block/snow",
                preview="rimefall/huntsman/trophies/icons.png",
                designs=[dict(n=n, geo="geo/block/huntsman_trophy.geo.json",
                              anim=("animations/block/huntsman_trophy.animation.json", f"animation.huntsman_trophy.design_{n}"),
                              scale=t["scale"], sheet="huntsman",
                              layers=[("base", _tex(base + ".png"), KIND_BASE, 1.0),
                                      ("glow", _tex(base + "_glow.png"), KIND_GLOW, t["glow"]),
                                      ("ice", _tex(base + "_ice.png"), KIND_LIT, 1.0),
                                      ("iceglow", _tex(base + "_iceglow.png"), KIND_GLOW, t["glow"])])
                         for n, t in sorted(table.items())])


def emberdactyl():
    table = _models("emberdactyl/trophy/EmberTrophyModels.java",
                    r'new Model\((?P<n>\d+), \d+, "[^"]*", "[^"]*", (?P<scale>-?[0-9.]+)F, (?P<glow>-?[0-9.]+)F, '
                    r'(?P<cracks>-?[0-9.]+)F', ("scale", "glow", "cracks"))
    base = "block/emberdactyl_trophy/emberdactyl_trophy"
    return dict(name="emberdactyl", particle="minecraft:block/basalt_side",
                preview="cinder_wastes/emberdactyl/trophies/icons.png",
                designs=[dict(n=n, geo="geo/block/emberdactyl_trophy.geo.json",
                              anim=("animations/block/emberdactyl_trophy.animation.json", f"animation.emberdactyl_trophy.design_{n}"),
                              scale=t["scale"], sheet="emberdactyl",
                              layers=[("base", _tex(base + ".png"), KIND_BASE, 1.0),
                                      ("glow", _tex(base + "_glow.png"), KIND_GLOW, t["glow"]),
                                      ("cracks", _tex(base + "_cracks.png"), KIND_GLOW, t["cracks"])])
                         for n, t in sorted(table.items())])


def trickster():
    java = os.path.join(BOSS_JAVA, "trickster", "trophy", "TricksterTrophyModels.java")
    with open(java, encoding="utf-8") as f:
        text = f.read()
    designs = []
    for m in re.finditer(r'new Model\((?P<n>\d+), \d+, "[^"]*", "[^"]*", \d+, (?P<glow>-?[0-9.]+)F, List\.of\((?P<layers>[^)]*)\)',
                         text):
        n = int(m.group("n"))
        glow = float(m.group("glow"))
        names = re.findall(r'"(\w+)"', m.group("layers"))
        stem = f"block/trickster_trophy/design_{n}"
        parts = [dict(geo=f"geo/block/trickster_trophy/design_{n}.geo.json",
                      layers=[("base", _tex(stem + ".png"), KIND_BASE, 1.0)])]
        for name in names:            # TricksterTrophyLayer: each layer its own boxes, in this order
            kind, strength = (KIND_GLOW, glow) if name == "glow" else (KIND_LIT, 1.0)
            parts.append(dict(geo=f"geo/block/trickster_trophy/design_{n}_{name}.geo.json",
                              layers=[(name, _tex(f"{stem}_{name}.png"), kind, strength)], part=True))
        designs.append(dict(n=n, parts=parts, anim=None, scale=1.0, sheet=f"trickster_{n}"))
    if not designs:
        raise RuntimeError("no designs read from TricksterTrophyModels.java")
    return dict(name="trickster", particle="minecraft:block/hay_block_side",
                preview="blightwood/trickster/trophies/icons.png", designs=designs)


TROPHIES = {"rat_king": rat_king, "colossus": colossus, "huntsman": huntsman, "emberdactyl": emberdactyl,
            "trickster": trickster}


# ---------------------------------------------------------------- GeckoLib's maths

def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]], dtype=float)


def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1]], dtype=float)


def rot_z(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], dtype=float)


def translate(x, y, z):
    m = np.eye(4)
    m[:3, 3] = (x, y, z)
    return m


def scaling(x, y, z):
    return np.diag([x, y, z, 1.0])


def gecko_rotation(rx, ry, rz):
    """Bedrock degrees as GeckoLib turns them: (-x, -y, z) in radians, Z then Y then X onto the pose (Rz Ry Rx)."""
    return rot_z(math.radians(rz)) @ rot_y(math.radians(-ry)) @ rot_x(math.radians(-rx))


def _vec(v, default=(0.0, 0.0, 0.0)):
    """RenderUtil.arrayToVec: one number for all three, else x, y, z."""
    if v is None:
        return tuple(default)
    if isinstance(v, (int, float)):
        return (float(v),) * 3
    if len(v) == 1:
        return (float(v[0]),) * 3
    return tuple(float(x) for x in v)


def load_geo(path):
    """A GeckoLib model: (texture width, height, [bone dicts in file order])."""
    with open(os.path.join(ASSETS, *path.split("/")), encoding="utf-8") as f:
        g = json.load(f)["minecraft:geometry"][0]
    desc = g["description"]
    return float(desc["texture_width"]), float(desc["texture_height"]), g["bones"]


def load_pose(anim):
    """{bone: (rotation, position, scale)} at the animation's first keyframe (every trophy pose holds still)."""
    if anim is None:
        return {}
    path, name = anim
    with open(os.path.join(ASSETS, *path.split("/")), encoding="utf-8") as f:
        a = json.load(f)["animations"][name]
    pose = {}
    for bone, channels in a.get("bones", {}).items():
        got = {}
        for ch in ("rotation", "position", "scale"):
            v = channels.get(ch)
            if v is None:
                continue
            if isinstance(v, dict):
                first = min(v, key=float)
                v = v[first]
                if isinstance(v, dict):                 # {"vector": [...]} / {"post": [...]} keyframes
                    v = v.get("vector", v.get("post", v.get("pre")))
            got[ch] = _vec(v)
        pose[bone] = (got.get("rotation", (0.0, 0.0, 0.0)), got.get("position", (0.0, 0.0, 0.0)),
                      got.get("scale", (1.0, 1.0, 1.0)))
    return pose


def box_quads(cube, tex_w, tex_h, bone_inflate):
    """A box's faces as GeckoLib builds them: [(face, 4 corners (blocks, GeckoLib space), 4 (u, v) texels)]."""
    ox, oy, oz = _vec(cube.get("origin"))
    w, h, d = _vec(cube.get("size"))
    inflate = cube.get("inflate", bone_inflate or 0.0) / 16.0
    if cube.get("mirror"):
        raise RuntimeError("mirrored boxes aren't handled (no trophy has one)")
    x0, x1 = -(ox + w) / 16.0 - inflate, -ox / 16.0 + inflate
    y0, y1 = oy / 16.0 - inflate, (oy + h) / 16.0 + inflate
    z0, z1 = oz / 16.0 - inflate, (oz + d) / 16.0 + inflate
    blb, brb, tlb, trb = (x0, y0, z0), (x0, y0, z1), (x0, y1, z0), (x0, y1, z1)
    tlf, trf, blf, brf = (x1, y1, z0), (x1, y1, z1), (x1, y0, z0), (x1, y0, z1)
    corners = {"west": [trb, tlb, blb, brb], "east": [tlf, trf, brf, blf],
               "north": [tlb, tlf, blf, blb], "south": [trf, trb, brb, brf],
               "up": [trb, trf, tlf, tlb], "down": [blb, blf, brf, brb]}
    uv = cube["uv"]
    if isinstance(uv, dict):
        rects = {}
        for face, r in uv.items():
            if r.get("uv_rotation"):
                raise RuntimeError("rotated face textures aren't handled (no trophy has one)")
            rects[face] = (float(r["uv"][0]), float(r["uv"][1]), float(r["uv_size"][0]), float(r["uv_size"][1]))
    else:
        u, v = float(uv[0]), float(uv[1])
        fw, fh, fd = math.floor(w), math.floor(h), math.floor(d)
        rects = {"west": (u + fd + fw, v + fd, fd, fh), "east": (u, v + fd, fd, fh),
                 "north": (u + fd, v + fd, fw, fh), "south": (u + fd + fw + fd, v + fd, fw, fh),
                 "up": (u + fd, v, fw, fd), "down": (u + fd + fw, v + fd, fw, -fd)}
    out = []
    for face in FACES:
        if face not in rects:
            continue
        u0, v0, us, vs = rects[face]
        # GeoQuad.build (no mirror) swaps the u ends: corner 0 gets the far u.
        uvs = [(u0 + us, v0), (u0, v0), (u0, v0 + vs), (u0 + us, v0 + vs)]
        out.append((face, np.array(corners[face], dtype=float), uvs))
    flat = any(s + 2 * inflate * 16.0 <= 0.0 for s in (w, h, d))
    return out, flat


def cube_matrix(cube):
    rot = _vec(cube.get("rotation"))
    if not any(rot):
        return np.eye(4)
    px, py, pz = _vec(cube.get("pivot"))
    p = (-px / 16.0, py / 16.0, pz / 16.0)
    return translate(*p) @ gecko_rotation(*rot) @ translate(-p[0], -p[1], -p[2])


def posed_boxes(geo_path, pose, root):
    """Every box GeckoLib draws, posed: [(4x4 matrix, cube, bone inflate)], in GeckoLib's order (each bone's boxes,
    then its children, depth first)."""
    tex_w, tex_h, bones = load_geo(geo_path)
    by_name = {b["name"]: b for b in bones}
    children = {}
    tops = []
    for b in bones:
        if b.get("parent"):
            children.setdefault(b["parent"], []).append(b)
        else:
            tops.append(b)
    out = []

    def walk(b, parent_m):
        rot, pos, scl = pose.get(b["name"], ((0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (1.0, 1.0, 1.0)))
        if scl[0] == 0.0 and scl[1] == 0.0 and scl[2] == 0.0:
            return                                    # hidden by the pose, and everything on it
        px, py, pz = _vec(b.get("pivot"))
        p = (-px / 16.0, py / 16.0, pz / 16.0)
        rest = _vec(b.get("rotation"))
        m = (parent_m @ translate(-pos[0] / 16.0, pos[1] / 16.0, pos[2] / 16.0) @ translate(*p)
             @ gecko_rotation(rest[0] + rot[0], rest[1] + rot[1], rest[2] + rot[2]) @ scaling(*scl)
             @ translate(-p[0], -p[1], -p[2]))
        for c in b.get("cubes", []):
            out.append((m @ cube_matrix(c), c, b.get("inflate")))
        for child in children.get(b["name"], []):
            walk(child, m)

    for b in tops:
        walk(b, root)
    assert len(by_name) == len(bones), f"duplicate bone names in {geo_path}"
    return tex_w, tex_h, out


# ---------------------------------------------------------------- textures

class Source:
    """A texture as texels (floats 0-1), with its size and the size its model declares."""

    cache = {}

    @classmethod
    def get(cls, path):
        if path not in cls.cache:
            cls.cache[path] = cls(path)
        return cls.cache[path]

    def __init__(self, path):
        self.path = path
        self.img = np.asarray(Image.open(path).convert("RGBA")).astype(np.float64) / 255.0
        self.h, self.w = self.img.shape[:2]


def texel_box(uvs, sx, sy, w, h):
    """The texels a face's spot covers (x0, y0, x1, y1, exclusive), in a texture sx, sy times the declared size."""
    us = [u * sx for u, _ in uvs]
    vs = [v * sy for _, v in uvs]
    x0 = int(math.floor(min(us) + 1e-6))
    y0 = int(math.floor(min(vs) + 1e-6))
    x1 = max(x0 + 1, int(math.ceil(max(us) - 1e-6)))
    y1 = max(y0 + 1, int(math.ceil(max(vs) - 1e-6)))
    return max(0, min(x0, w - 1)), max(0, min(y0, h - 1)), max(1, min(x1, w)), max(1, min(y1, h))


def layer_texels(layer, box):
    """A layer's texels in a spot as the game shows them: (kind, rgba) or None if none show."""
    _name, path, kind, strength = layer
    src = Source.get(path)
    x0, y0, x1, y1 = box
    rgba = src.img[y0:y1, x0:x1].copy()
    if kind == KIND_BASE:
        if not (rgba[..., 3] * 255.0 >= CUTOUT_ALPHA - 0.5).any():
            return None
        return rgba
    a = rgba[..., 3] * strength
    a[a < DROP] = 0.0
    rgba[..., 3] = a
    if not (a > 0).any():
        return None
    return rgba


def over(top, bottom):
    """top drawn over bottom (straight alpha)."""
    ta, ba = top[..., 3:4], bottom[..., 3:4]
    oa = ta + ba * (1.0 - ta)
    rgb = np.where(oa > 1e-9, (top[..., :3] * ta + bottom[..., :3] * ba * (1.0 - ta)) / np.maximum(oa, 1e-9), 0.0)
    return np.concatenate([rgb, oa], axis=-1)


# ---------------------------------------------------------------- baking

class Face:
    __slots__ = ("kind", "back", "corners", "uvs", "normal", "spot", "spot_box", "uv_sheet")

    def __init__(self, kind, back, corners, uvs, normal, spot, spot_box):
        self.kind = kind
        self.back = back
        self.corners = corners          # 4 x 3, block space (north facing)
        self.uvs = uvs                  # 4 (u, v) in the source texture's texels
        self.normal = normal
        self.spot = spot                # the Spot its texels are in
        self.spot_box = spot_box        # (x0, y0) of the spot in the source texels


class Spot:
    """A rectangle of texels (bytes) to put in the sheet."""
    __slots__ = ("rgba", "x", "y")

    def __init__(self, rgba):
        self.rgba = rgba
        self.x = self.y = 0


def spot_of(spots, rgba):
    """The sheet's spot with exactly these texels (faces whose texels are the same share one), added if new."""
    texels = (np.clip(rgba, 0.0, 1.0) * 255.0 + 0.5).astype(np.uint8)
    key = (texels.shape, texels.tobytes())
    spot = spots.get(key)
    if spot is None:
        spot = spots[key] = Spot(texels)
    return spot


def newell(pts):
    n = np.zeros(3)
    for i in range(4):
        a, b = pts[i], pts[(i + 1) % 4]
        n += np.array([(a[1] - b[1]) * (a[2] + b[2]), (a[2] - b[2]) * (a[0] + b[0]), (a[0] - b[0]) * (a[1] + b[1])])
    return n


def bake_design(design, spots):
    """A design's faces, in the order GeckoLib drew them (each layer's pass after the base's). spots: the sheet's
    texel rectangles so far ({key: Spot}, shared by the designs on one sheet), added to."""
    root = translate(0.5, 0.0, 0.5) @ scaling(design["scale"], design["scale"], design["scale"])
    pose = load_pose(design.get("anim"))
    parts = design.get("parts") or [dict(geo=design["geo"], layers=design["layers"])]
    faces = []
    layer_faces = []                                    # GeckoLib drew each layer as a whole pass after the base
    for part in parts:
        tex_w, tex_h, boxes = posed_boxes(part["geo"], pose, root)
        layers = [l for l in part["layers"] if l[2] == KIND_BASE or l[3] >= 0.01]
        if not layers:
            continue                                    # (a layer this faint wasn't drawn)
        base_src = Source.get(layers[0][1])
        sx, sy = base_src.w / tex_w, base_src.h / tex_h
        for l in layers:
            s = Source.get(l[1])
            if (s.w, s.h) != (base_src.w, base_src.h):
                raise RuntimeError(f"{l[1]} isn't the size of {layers[0][1]}")
        # Layers one after another with the same light blend into one (the later over the earlier).
        groups = []
        for l in layers[1:] if not part.get("part") else layers:
            if groups and groups[-1][0] == l[2]:
                groups[-1][1].append(l)
            else:
                groups.append((l[2], [l]))
        base_layer = None if part.get("part") else layers[0]
        flow = design.get("flow")
        part_layer_faces = [[] for _ in groups]
        for m, cube, bone_inflate in boxes:
            quads, flat = box_quads(cube, tex_w, tex_h, bone_inflate)
            mirrored = np.linalg.det(m[:3, :3]) < 0.0
            posed = []
            for face, corners, uvs in quads:
                pts = (m @ np.hstack([corners, np.ones((4, 1))]).T).T[:, :3]
                n = newell(pts)                         # GeckoLib's corners run counter-clockwise seen from outside
                ln = np.linalg.norm(n)
                if ln < 1e-14:
                    continue                            # squashed to a line: nothing to see
                n /= ln
                if mirrored:                            # a mirroring pose turns them round: the outside stays out
                    n = -n
                    pts = pts[[0, 3, 2, 1]]
                    uvs = [uvs[0], uvs[3], uvs[2], uvs[1]]
                box = texel_box(uvs, sx, sy, base_src.w, base_src.h)
                posed.append((pts, [(u * sx, v * sy) for u, v in uvs], n, box))
            # Can a face's back be seen? Not on a closed box whose faces are solid all over.
            closed = (not part.get("part")) and not flat and len(quads) == 6
            base_texels = []
            for pts, uvs, n, box in posed:
                rgba = layer_texels(base_layer, box) if base_layer else None
                base_texels.append(rgba)
                if closed and (rgba is None or (rgba[..., 3] * 255.0 < CUTOUT_ALPHA - 0.5).any()):
                    closed = False
            back = not closed
            for (pts, uvs, n, box), rgba in zip(posed, base_texels):
                x0, y0, x1, y1 = box
                if rgba is not None:
                    spot = spot_of(spots, rgba)
                    faces.append(Face(KIND_BASE, back, pts, uvs, n, spot, (x0, y0)))
                if flow is not None:
                    hot_src, cool_src = Source.get(flow[0]), Source.get(flow[1])
                    hot = hot_src.img[y0:y1, x0:x1]
                    cool = cool_src.img[y0:y1, x0:x1]
                    if (cool[..., 3] * 255.0 >= STREAM_ALPHA - 0.5).any():
                        still = cool.copy()
                        on = still[..., 3] * 255.0 >= STREAM_ALPHA - 0.5
                        still[..., 3] = np.where(on, 1.0, 0.0)
                        spot = spot_of(spots, still)
                        faces.append(Face(KIND_STREAMS, back, pts, uvs, n, spot, (x0, y0)))
                        spot = spot_of(spots, cool.copy())
                        faces.append(Face(KIND_COOL, back, pts, uvs, n, spot, (x0, y0)))
                    if (hot[..., 3] * 255.0 >= STREAM_ALPHA - 0.5).any():
                        spot = spot_of(spots, hot.copy())
                        faces.append(Face(KIND_HOT, back, pts, uvs, n, spot, (x0, y0)))
                for gi, (kind, group) in enumerate(groups):
                    texels = None
                    for l in group:
                        got = layer_texels(l, box)
                        if got is None:
                            continue
                        texels = got if texels is None else over(got, texels)
                    if texels is None or not (texels[..., 3] > 0).any():
                        continue
                    spot = spot_of(spots, texels)
                    # A see-through layer's back shows unless a solid closed box is behind it.
                    part_layer_faces[gi].append(Face(kind, back, pts, uvs, n, spot, (x0, y0)))
        # GeckoLib's passes: each layer's faces after all the base's, in layer order. Kept per face in the chunk's
        # see-through list, whose faces are sorted far to near; faces on each other keep this order.
        for lf in part_layer_faces:
            layer_faces.extend(lf)
    return faces + layer_faces


# ---------------------------------------------------------------- the sheet

def pack(spots, step=SHEET_STEP):
    """Shelf-packs the spots (each ringed by PAD texels); returns the sheet's (width, height)."""
    items = sorted(spots, key=lambda s: (-(s.rgba.shape[0]), -(s.rgba.shape[1])))
    area = sum((s.rgba.shape[0] + 2 * PAD) * (s.rgba.shape[1] + 2 * PAD) for s in items)
    widest = max(s.rgba.shape[1] + 2 * PAD for s in items)
    width = max(widest, int(math.sqrt(area * 1.1)))
    width = int(math.ceil(width / step) * step)
    x = y = shelf = 0
    for s in items:
        h, w = s.rgba.shape[0] + 2 * PAD, s.rgba.shape[1] + 2 * PAD
        if x + w > width:
            x, y, shelf = 0, y + shelf, 0
        s.x, s.y = x + PAD, y + PAD
        x += w
        shelf = max(shelf, h)
    height = int(math.ceil((y + shelf) / step) * step)
    return width, height


def draw_sheet(spots, width, height):
    sheet = np.zeros((height, width, 4), dtype=np.uint8)
    for s in spots:
        h, w = s.rgba.shape[:2]
        padded = np.pad(s.rgba, ((PAD, PAD), (PAD, PAD), (0, 0)), mode="edge")
        sheet[s.y - PAD:s.y + h + PAD, s.x - PAD:s.x + w + PAD] = padded
    return Image.fromarray(sheet, "RGBA")


def sheet_uvs(face, width, height):
    sx, sy = face.spot_box
    return [((u - sx + face.spot.x) / width, (v - sy + face.spot.y) / height) for u, v in face.uvs]


# ---------------------------------------------------------------- writing

def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(obj, indent=2) + "\n")


def write_mesh(path, faces, width, height):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pts = np.concatenate([f.corners for f in faces])
    lo = pts.min(axis=0)
    size = np.maximum(pts.max(axis=0) - lo, 1e-6)
    out = bytearray(struct.pack(">ii", 0x44544D32, len(faces)))
    out += struct.pack(">ffffff", *(float(c) for c in lo), *(float(c) for c in size))
    for f in faces:
        out += struct.pack(">bb", f.kind, FLAG_BACK if f.back else 0)
        q = np.rint((f.corners - lo) / size * 65535.0).clip(0, 65535).astype(int)
        for p, (u, v) in zip(q, sheet_uvs(f, width, height)):
            out += struct.pack(">HHHHH", int(p[0]), int(p[1]), int(p[2]),
                               int(round(min(1.0, max(0.0, u)) * 65535.0)), int(round(min(1.0, max(0.0, v)) * 65535.0)))
        out += struct.pack(">bbb", *(int(round(max(-1.0, min(1.0, c)) * 127.0)) for c in f.normal))
    with open(path, "wb") as fh:
        fh.write(out)
    return len(out)


def blockstate(name, numbers):
    turns = {"north": 0, "east": 90, "south": 180, "west": 270}
    variants = {}
    for n in numbers:
        for facing, y in turns.items():
            v = {"model": f"dross:block/trophy/{name}/design_{n}"}
            if y:
                v["y"] = y
            variants[f"design={n},facing={facing}"] = v
    return {"variants": variants}


def item_design(name, n):
    picture = f"dross:item/{name}_trophy/design_{n}"
    return {
        "loader": "neoforge:separate_transforms",
        "gui_light": "front",
        "textures": {"particle": picture},
        "base": {"parent": f"dross:block/trophy/{name}/design_{n}", "gui_light": "side", "display": DISPLAY},
        "perspectives": {"gui": {"parent": "dross:item/trophy_icon", "textures": {"icon": picture}}},
    }


# ---------------------------------------------------------------- the pictures

ICON = 64
SUPER = 4
GUI_SCALE = 0.72
CUT = 0.1
DEPTH_EPS = 1e-4
LIGHTS = [np.array(v, dtype=float) / np.linalg.norm(v) for v in ((0.2, -1.0, 1.0), (-0.2, -1.0, 0.0))]


def rotation_xyz(degrees):
    ax, ay, az = (math.radians(a) for a in degrees)
    cx, sx, cy, sy, cz, sz = math.cos(ax), math.sin(ax), math.cos(ay), math.sin(ay), math.cos(az), math.sin(az)
    rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return rx @ ry @ rz


GUI_R = rotation_xyz((25.0, 210.0, 0.0))


def to_slot(p):
    """A block-space point (the item's quads) to (slot x, slot y, nearness), slot units 0-16: the item model's gui
    view, the slot's scale (16, -16, 16) about its middle, ItemRenderer's translate (-0.5, -0.5, -0.5)."""
    r = GUI_R @ (GUI_SCALE * (np.asarray(p, dtype=float) - np.array([0.5, 0.5, 0.5])))
    return np.array([8.0 + 16.0 * r[0], 8.0 - 16.0 * r[1], 16.0 * r[2]])


def slot_shade(normal):
    """A face's light in a slot as the 3D trophy had it (GeckoLib's renderInGui: Lighting.setupForEntityInInventory)."""
    n = np.diag([1.0, -1.0, 1.0]) @ GUI_R @ np.asarray(normal, dtype=float)
    n = n / (np.linalg.norm(n) or 1.0)
    acc = sum(max(0.0, float(np.dot(light, n))) for light in LIGHTS)
    return min(1.0, 0.4 + 0.6 * acc)


class Canvas:
    def __init__(self):
        self.n = ICON * SUPER
        self.px = self.n / 16.0
        self.rgb = np.zeros((self.n, self.n, 3))
        self.alpha = np.zeros((self.n, self.n))
        self.depth = np.full((self.n, self.n), -np.inf)
        self.centres = (np.arange(self.n) + 0.5) / self.px

    def draw(self, faces, sheet, mode):
        """mode "cutout" (writes depth) or "translucent" (blended back to front)."""
        tex = sheet
        th, tw = tex.shape[:2]
        items = []
        for f in faces:                                 # GeckoLib drew every face from both sides, lit from
            pts = [to_slot(p) for p in f.corners]       # whichever side the slot sees
            uvs = [(u * tw, v * th) for u, v in f.uv_sheet]
            normal = f.normal if (GUI_R @ f.normal)[2] >= 0.0 else -f.normal
            light = 1.0 if f.kind in (KIND_GLOW, KIND_STREAMS) else slot_shade(normal)
            items.append((pts, uvs, light))
        if mode != "cutout":
            items.sort(key=lambda it: sum(p[2] for p in it[0]) / 4.0)
        for pts, uvs, light in items:
            p0, p1, p2 = pts[0], pts[1], pts[2]
            es, et = p0 - p1, p2 - p1
            det = es[0] * et[1] - es[1] * et[0]
            if abs(det) < 1e-12:
                continue
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            ix0 = max(0, int(math.floor(min(xs) * self.px)))
            ix1 = min(self.n, int(math.ceil(max(xs) * self.px)) + 1)
            iy0 = max(0, int(math.floor(min(ys) * self.px)))
            iy1 = min(self.n, int(math.ceil(max(ys) * self.px)) + 1)
            if ix0 >= ix1 or iy0 >= iy1:
                continue
            gx, gy = np.meshgrid(self.centres[ix0:ix1], self.centres[iy0:iy1])
            dx, dy = gx - p1[0], gy - p1[1]
            s = (dx * et[1] - dy * et[0]) / det
            t = (es[0] * dy - es[1] * dx) / det
            inside = (s >= 0) & (s <= 1) & (t >= 0) & (t <= 1)
            if not inside.any():
                continue
            z = p1[2] + s * es[2] + t * et[2]
            region = self.depth[iy0:iy1, ix0:ix1]
            passes = inside & (z >= region - DEPTH_EPS)
            if not passes.any():
                continue
            (ua, va), (ub, vb), (uc, vc) = uvs[0], uvs[1], uvs[2]
            uu = ub + s * (ua - ub) + t * (uc - ub)
            vv = vb + s * (va - vb) + t * (vc - vb)
            umin, umax = min(ua, ub, uc), max(ua, ub, uc)
            vmin, vmax = min(va, vb, vc), max(va, vb, vc)
            tu = np.clip(np.floor(uu), math.floor(umin), max(math.floor(umin), math.ceil(umax) - 1)).astype(int).clip(0, tw - 1)
            tv = np.clip(np.floor(vv), math.floor(vmin), max(math.floor(vmin), math.ceil(vmax) - 1)).astype(int).clip(0, th - 1)
            texel = tex[tv, tu]
            a = texel[..., 3]
            keep = passes & (a >= CUT)
            if not keep.any():
                continue
            colour = texel[..., :3] * light
            rgb = self.rgb[iy0:iy1, ix0:ix1]
            alpha = self.alpha[iy0:iy1, ix0:ix1]
            if mode == "cutout":
                rgb[keep] = colour[keep]
                alpha[keep] = 1.0
                region[keep] = z[keep]
            else:
                ak = a[keep][:, None]
                rgb[keep] = colour[keep] * ak + rgb[keep] * (1.0 - ak)
                alpha[keep] = a[keep] + alpha[keep] * (1.0 - a[keep])

    def picture(self):
        k = SUPER
        rgb = self.rgb.reshape(ICON, k, ICON, k, 3).mean(axis=(1, 3))
        alpha = self.alpha.reshape(ICON, k, ICON, k).mean(axis=(1, 3))
        straight = np.where(alpha[..., None] > 1e-6, rgb / np.maximum(alpha[..., None], 1e-6), 0.0)
        out = np.dstack([straight, alpha])
        return Image.fromarray((out.clip(0, 1) * 255.0 + 0.5).astype(np.uint8), "RGBA")


def icon(faces, sheet):
    """A design's picture: its base and still streams cut out, then its see-through layers (glow full bright)."""
    canvas = Canvas()
    canvas.draw([f for f in faces if f.kind in (KIND_BASE, KIND_STREAMS)], sheet, "cutout")
    canvas.draw([f for f in faces if f.kind in (KIND_LIT, KIND_GLOW)], sheet, "translucent")
    return canvas.picture()


def preview(path, pictures):
    slot_bg = (139, 139, 139)
    cell = ICON * 4 + 20
    sheet = Image.new("RGB", (cell * len(pictures) + 20, cell + 150), (198, 198, 198))
    d = ImageDraw.Draw(sheet)
    for i, (n, pic) in enumerate(pictures):
        x = 20 + i * cell
        big = pic.resize((ICON * 4, ICON * 4), Image.NEAREST)
        sheet.paste(Image.new("RGB", big.size, slot_bg), (x, 20))
        sheet.paste(big, (x, 20), big)
        for k, scale in enumerate((2, 4)):
            side = 16 * scale
            small = pic.resize((side, side), Image.BILINEAR)
            sx, sy = x + k * 80, 20 + ICON * 4 + 14
            sheet.paste(Image.new("RGB", (side + 4, side + 4), (55, 55, 55)), (sx - 2, sy - 2))
            sheet.paste(Image.new("RGB", (side, side), slot_bg), (sx, sy))
            sheet.paste(small, (sx, sy), small)
        d.text((x, ICON * 4 + 100), f"No. {n}", fill=(30, 30, 30))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sheet.save(path)


# ---------------------------------------------------------------- one trophy

def bake(name):
    trophy = TROPHIES[name]()
    baked = []                                          # (design, faces)
    sheets = {}                                         # sheet name -> {key: Spot}: every spot its designs use
    for design in trophy["designs"]:
        faces = bake_design(design, sheets.setdefault(design["sheet"], {}))
        baked.append((design, faces))
    sizes = {}
    images = {}
    for sheet_name, spots in sheets.items():
        width, height = pack(list(spots.values()))
        img = draw_sheet(spots.values(), width, height)
        path = os.path.join(ASSETS, "textures", "block", "trophy", f"{sheet_name}.png")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        img.save(path, optimize=True)
        sizes[sheet_name] = (width, height)
        images[sheet_name] = np.asarray(img).astype(np.float64) / 255.0
        print(f"  sheet {sheet_name}: {width} x {height}, {len(spots)} spots")
    numbers = []
    pictures = []
    total = 0
    for design, faces in baked:
        n = design["n"]
        numbers.append(n)
        width, height = sizes[design["sheet"]]
        for f in faces:
            f.uv_sheet = sheet_uvs(f, width, height)
        total += write_mesh(os.path.join(ASSETS, "trophy_mesh", name, f"design_{n}.bin"), faces, width, height)
        write_json(os.path.join(ASSETS, "models", "block", "trophy", name, f"design_{n}.json"), {
            "loader": "dross:trophy_mesh",
            "mesh": f"dross:trophy_mesh/{name}/design_{n}.bin",
            "textures": {"sheet": f"dross:block/trophy/{design['sheet']}", "particle": trophy["particle"]},
        })
        write_json(os.path.join(ASSETS, "models", "item", f"{name}_trophy", f"design_{n}.json"), item_design(name, n))
        pic = icon(faces, images[design["sheet"]])
        pic_path = os.path.join(ASSETS, "textures", "item", f"{name}_trophy", f"design_{n}.png")
        os.makedirs(os.path.dirname(pic_path), exist_ok=True)
        pic.save(pic_path)
        pictures.append((n, pic))
        counts = {}
        for f in faces:
            counts[f.kind] = counts.get(f.kind, 0) + (2 if f.back else 1)
        print(f"  design {n}: {len(faces)} faces ({sum(counts.values())} with backs; "
              + ", ".join(f"{k}: {v}" for k, v in sorted(counts.items())) + ")")
    write_json(os.path.join(ASSETS, "blockstates", f"{name}_trophy.json"), blockstate(name, numbers))
    item = item_design(name, numbers[0])
    item["overrides"] = [{"predicate": {"dross:design": round((n - 0.5) / 100.0, 4)},
                          "model": f"dross:item/{name}_trophy/design_{n}"} for n in numbers[1:]]
    write_json(os.path.join(ASSETS, "models", "item", f"{name}_trophy.json"), item)
    write_json(os.path.join(ASSETS, "models", "item", "trophy_icon.json"), ICON_MODEL)
    preview(os.path.join(PREVIEWS, *trophy["preview"].split("/")), pictures)
    print(f"{name}: {len(numbers)} designs baked, meshes {total / 1024:.0f} KB")
    return baked, sizes


def main(argv):
    names = argv or list(TROPHIES)
    for name in names:
        if name not in TROPHIES:
            raise SystemExit(f"no trophy {name!r} (one of {', '.join(TROPHIES)})")
        bake(name)


if __name__ == "__main__":
    main(sys.argv[1:])
