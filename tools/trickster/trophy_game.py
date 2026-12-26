"""
The Lord of the Flock's trophies in the game: the user's five picks of the fifteen candidates in `trophies.py`
(December 19, 2026: "trophy 1 is good, hanging asleep 3 is good ... 14 the harvest is good", then No. 12 The Split
redone and No. 13's post remade), baked into still models the trophy block draws.

Why baked: the other bosses' trophies pose the boss's own skeleton with a held animation, but The Split holds eight of
him (over 9,000 boxes) and the others crows, gourds and props. Here every box of a candidate's scene is put where the
scene puts it (its bones' pose, the copy's turn, move and size, the scene's fit into its block), as one box with its own
turn, keeping its texture's spots; so a placed trophy draws only its own design's boxes, with no animation at all.

Each design gets, in `assets/dross/`:
  geo/block/trickster_trophy/design_<n>.geo.json            the solid parts (cut out)
  geo/block/trickster_trophy/design_<n>_<layer>.geo.json    only the faces that show in that layer:
      glow     full-bright (his green, the crows' eyes, the gourds)
      overlay  lit by the world (asleep, his glow out: the dead corn's hay beige)
      clear    see-through (his lantern's glass)
  textures/block/trickster_trophy/design_<n>[_<layer>].png  its textures, each source's texels side by side
and one empty `animations/block/trickster_trophy.animation.json` (GeckoLib wants one). The Java table
`boss/trickster/trophy/TricksterTrophyModels.java` is generated: each design's outline, light and layers.

Every baked box is checked: its eight corners where the scene put the original's, to a thousandth of a unit.

Run:  python tools/trickster/trophy_game.py      (writes the files, the Java, the preview and, through
      tools/trophies/bake.py, what the game draws: the baked block models, their sheets and the slot pictures)
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import trophies as T  # noqa: E402
from kit import geo  # noqa: E402
import hunt_trophies as HT  # noqa: E402

ROOT = T.ROOT
ASSETS = T.ASSETS
NAME = "trickster_trophy"
GEO_OUT = os.path.join(ASSETS, "geo", "block", NAME)
TEX_OUT = os.path.join(ASSETS, "textures", "block", NAME)
ANIM_OUT = os.path.join(ASSETS, "animations", "block", f"{NAME}.animation.json")
JAVA = os.path.join(ROOT, "src", "main", "java", "com", "reg21meme", "dross", "boss", "trickster", "trophy",
                    "TricksterTrophyModels.java")
PREVIEW = os.path.join(ROOT, "boss-previews", "blightwood", "trickster", "trophies")

# The five in the game, in the order of his fight (the user's picks: candidates 1, 3, 12, 13 and 14):
# (number, candidate, a word or two for the showcase sign, light level, glow strength)
GAME = ((1, 3, "Asleep on his post", 2, 0.0),
        (2, 1, "His crows", 5, 0.9),
        (3, 12, "The Last Laugh", 5, 0.9),
        (4, 13, "His death", 3, 0.9),
        (5, 14, "His field", 4, 0.9))

LAYERS = ("glow", "overlay", "clear")
ALPHA_SHOWS = 26          # a texel counts as showing (cut out) from this alpha up (vanilla's cut-out drops under 0.1)
PROPS_WRAP = 256          # the props' palette strips wrapped to this width in the atlas
CORNER_TOLERANCE = 1e-3   # units: a baked box's corners this close to the scene's
PAD = 2                   # texels between sources in the atlas


# ---------------------------------------------------------------- the scene of a design

def candidate(number):
    return next(c for c in T.CANDIDATES if c["number"] == number)


def scene_fit(scene, middle):
    """The fit draw_scene uses: (turn, side in blocks, the block's lowest point and middle in world_points space)."""
    frame = scene.fit_from or scene
    points = HT.world_points([(m, t) for m, t, _p in frame.layers], [p for _m, _t, p in frame.layers])
    turn, side, _cube = HT.fit(points)
    q = HT._turn(points, turn)
    lo, hi = q.min(axis=0), q.max(axis=0)
    mid_x, mid_z = (lo[0] + hi[0]) / 2.0, (lo[2] + hi[2]) / 2.0
    floor = lo[1]
    if middle:
        floor -= side / 2.0 - (hi[1] - lo[1]) / 2.0
    return turn, side, np.array([mid_x, floor, mid_z])


def to_trophy(turn, side, centre):
    """The 4x4 map from a scene model's GeckoLib space (blocks) to the trophy model's GeckoLib space (blocks, 1 = the
    block's side; its floor's middle at the origin): the scene's world points turned and moved into the block."""
    d = np.diag([-1.0, 1.0, -1.0])            # GeckoLib space <-> world_points space (x and z flipped)
    a = math.radians(turn)
    c, s = math.cos(a), math.sin(a)
    r = np.array([[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]])   # HT._turn's turn
    lin = d @ r @ d / side
    out = np.eye(4)
    out[:3, :3] = lin
    out[:3, 3] = -(d @ centre) / side
    return out


# ---------------------------------------------------------------- baking a box

def gecko_box(cube):
    """The box's GeckoLib-space extent (blocks), without its inflate: (lo, hi)."""
    ox, oy, oz = cube.origin
    w, h, d = cube.size
    return (np.array([-(ox + w) / 16.0, oy / 16.0, oz / 16.0]), np.array([-ox / 16.0, (oy + h) / 16.0, (oz + d) / 16.0]))


def corners(lo, hi, inflate):
    i = inflate / 16.0
    xs, ys, zs = (lo[0] - i, hi[0] + i), (lo[1] - i, hi[1] + i), (lo[2] - i, hi[2] + i)
    return np.array([[x, y, z, 1.0] for x in xs for y in ys for z in zs])


def bake(cube, m):
    """One box under the 4x4 map m (its bone's pose, its own turn, the trophy's fit) as a JSON box: its origin, size,
    pivot, rotation and inflate in the trophy's Bedrock units; None when m squashes it to nothing (a hidden part)."""
    a = m[:3, :3]
    det = float(np.linalg.det(a))
    if det < 1e-12:
        return None
    # its turn r and its size along its own edges p (a = r @ diag(p)): a part an animation squashes (his eyes) is
    # stretched along its own edges, so it stays a box
    u, sv, vt = np.linalg.svd(a)
    r = u @ vt
    stretch = vt.T @ np.diag(sv) @ vt
    p = np.diag(stretch).copy()
    if np.abs(stretch - np.diag(p)).max() > 1e-6 * max(1.0, p.max()):
        raise AssertionError("a box is sheared, not just turned and sized: it can't be baked as one box")
    t = m[:3, 3]
    lo, hi = gecko_box(cube)
    nlo, nhi = p * lo + t, p * hi + t           # the box moved and sized; turned about the pivot t
    rot = geo.euler_bedrock(r)
    out = dict(origin=[-nhi[0] * 16.0, nlo[1] * 16.0, nlo[2] * 16.0],
               size=[(nhi[0] - nlo[0]) * 16.0, (nhi[1] - nlo[1]) * 16.0, (nhi[2] - nlo[2]) * 16.0],
               pivot=[-t[0] * 16.0, t[1] * 16.0, t[2] * 16.0], rotation=rot,
               inflate=cube.inflate * float(np.cbrt(np.prod(p))))
    # the check: its corners as GeckoLib draws the baked box, against the original's under m
    want = (m @ corners(lo, hi, cube.inflate).T).T[:, :3]
    p = t
    turn = geo.translate(*p) @ geo.gecko_rotation(*rot) @ geo.translate(-p[0], -p[1], -p[2])
    got = (turn @ corners(nlo, nhi, out["inflate"]).T).T[:, :3]
    err = float(np.abs(got - want).max()) * 16.0
    if err > CORNER_TOLERANCE:
        raise AssertionError(f"a baked box is {err:.4f} units off the scene's")
    return out


# ---------------------------------------------------------------- the textures side by side

class Source:
    """One model's textures in the atlas: where they go and how a face's texture spot moves."""

    def __init__(self, tex, w, h, props=False):
        self.tex = tex
        self.props = props
        if props:
            self.w = min(PROPS_WRAP, w)
            self.h = 8 * int(math.ceil(w / float(PROPS_WRAP)))
        else:
            self.w, self.h = w, h
        self.x = self.y = 0

    def image(self, layer):
        img = self.tex.get(layer)
        if img is None:
            return None
        if not self.props:
            return img
        out = np.zeros((self.h, self.w, 4), dtype=np.uint8)
        for k in range(0, img.shape[1], PROPS_WRAP):
            strip = img[:, k:k + PROPS_WRAP]
            row = (k // PROPS_WRAP) * 8
            out[row:row + 8, :strip.shape[1]] = strip
        return out

    def place(self, u, v):
        if self.props:
            u = int(round(u))
            return self.x + u % PROPS_WRAP, self.y + (u // PROPS_WRAP) * 8 + v
        return self.x + u, self.y + v


def pack(sources):
    """Shelf-packs the sources (tallest first) into an atlas; returns its (width, height)."""
    order = sorted(sources, key=lambda s: -s.h)
    big = [s for s in order if s.w >= 512 and s.h >= 512]
    x0 = 0
    for s in big:                                    # (his own 512 x 512 ones first, side by side)
        s.x, s.y = x0, 0
        x0 += s.w + PAD
    width = 512
    x = y = shelf = 0
    rest = [s for s in order if s not in big]
    for s in rest:
        if x + s.w > width:
            x, y = 0, y + shelf + PAD
            shelf = 0
        s.x, s.y = x0 + x, y
        x += s.w + PAD
        shelf = max(shelf, s.h)
    w = x0 + (width if rest else 0)
    h = max([512 if big else 0] + [s.y + s.h for s in rest])
    return int(math.ceil(w / 16.0)) * 16, int(math.ceil(h / 16.0)) * 16


def layer_of(look):
    """Which of the trophy's layers a source's textures go to: (glow layer, its see-through glass)."""
    return "overlay" if look == "dead" else "glow"


# ---------------------------------------------------------------- one design

def build(kit, number, cand_number):
    cand = candidate(cand_number)
    scene = cand["build"](kit)
    turn, side, centre = scene_fit(scene, cand.get("middle", False))
    fit = to_trophy(turn, side, centre)

    # its sources (one per textures dict), and which looks they are
    sources, by_tex = [], {}
    looks = {}
    for (model, tex), look in _layers_with_looks(kit, scene):
        if id(tex) in by_tex:
            continue
        props = model.identifier not in ("trickster", "plague_crow", "rot_gourd", "trickster_scythe")
        src = Source(tex, model.tex_w, model.tex_h, props=props)
        by_tex[id(tex)] = src
        looks[id(tex)] = look
        sources.append(src)
    width, height = pack(sources)

    atlas = {k: np.zeros((height, width, 4), dtype=np.uint8) for k in ("base",) + LAYERS}
    for src in sources:
        look = looks[id(src.tex)]
        for key, layer in (("base", "base"), ("glow", layer_of(look)), ("ice", "clear")):
            img = src.image(key)
            if img is None:
                continue
            region = atlas[layer][src.y:src.y + src.h, src.x:src.x + src.w]
            np.copyto(region, np.where(img[..., 3:4] > region[..., 3:4], img, region))

    boxes = {k: [] for k in ("base",) + LAYERS}
    lo_pt, hi_pt = np.full(3, np.inf), np.full(3, -np.inf)
    count = 0
    for model, tex, pose in scene.layers:
        src = by_tex[id(tex)]
        mats = model.pose_matrices(pose)
        for b in model.bones:
            for cube in b.cubes:
                m = fit @ mats[b.name] @ cube.cube_matrix()
                baked = bake(cube, m)
                if baked is None:
                    continue
                count += 1
                cs = corners(*gecko_box(cube), cube.inflate)
                pts = (m @ cs.T).T[:, :3] * np.array([-16.0, 16.0, 16.0])
                lo_pt, hi_pt = np.minimum(lo_pt, pts.min(axis=0)), np.maximum(hi_pt, pts.max(axis=0))
                for layer in ("base",) + LAYERS:
                    faces = {}
                    for face, (u, v, us, vs) in cube.face_uv.items():
                        nu, nv = src.place(u, v)
                        if _shows(atlas[layer], nu, nv, us, vs, layer):
                            faces[face] = {"uv": [_num(nu), _num(nv)], "uv_size": [_num(us), _num(vs)]}
                    if faces:
                        boxes[layer].append(dict(baked, uv=faces))
    return dict(number=number, cand=cand, boxes=boxes, atlas=atlas, size=(width, height), count=count,
                lo=lo_pt, hi=hi_pt)


def _layers_with_looks(kit, scene):
    """(model, textures) of each layer, with the look of its textures (green, dead, red)."""
    rev = {id(t): key[1] for key, t in kit.tex.items()}
    for model, tex, _pose in scene.layers:
        yield (model, tex), rev.get(id(tex), "green")


def _shows(img, u, v, us, vs, layer):
    """Whether any texel of a face's spot shows in this layer."""
    x0, x1 = sorted((u, u + us))
    y0, y1 = sorted((v, v + vs))
    x0, y0 = int(math.floor(x0)), int(math.floor(y0))
    x1, y1 = max(x0 + 1, int(math.ceil(x1))), max(y0 + 1, int(math.ceil(y1)))
    a = img[y0:y1, x0:x1, 3]
    if layer == "base":
        return bool((a >= ALPHA_SHOWS).any())
    rgb = img[y0:y1, x0:x1, :3].max(axis=2)
    return bool(((a > 0) & (rgb > 0)).any())


def _num(v):
    r = round(float(v), 4)
    return int(r) if abs(r - round(r)) < 1e-9 else r


# ---------------------------------------------------------------- writing

def geo_json(identifier, boxes, size):
    cubes = []
    for b in boxes:
        c = {"origin": [_num(v) for v in b["origin"]], "size": [_num(v) for v in b["size"]], "uv": b["uv"]}
        if abs(b["inflate"]) > 1e-6:
            c["inflate"] = _num(b["inflate"])
        if any(abs(v) > 1e-6 for v in b["rotation"]):
            c["pivot"] = [_num(v) for v in b["pivot"]]
            c["rotation"] = [_num(v) for v in b["rotation"]]
        cubes.append(c)
    return {"format_version": "1.12.0", "minecraft:geometry": [{
        "description": {"identifier": f"geometry.{identifier}", "texture_width": size[0], "texture_height": size[1],
                        "visible_bounds_width": 2, "visible_bounds_height": 2, "visible_bounds_offset": [0, 0.5, 0]},
        "bones": [{"name": "trophy", "pivot": [0, 0, 0], "cubes": cubes}]}]}


def write(built):
    os.makedirs(GEO_OUT, exist_ok=True)
    os.makedirs(TEX_OUT, exist_ok=True)
    for name in os.listdir(GEO_OUT):
        os.remove(os.path.join(GEO_OUT, name))
    for name in os.listdir(TEX_OUT):
        os.remove(os.path.join(TEX_OUT, name))
    for d in built:
        n = d["number"]
        for layer in ("base",) + LAYERS:
            boxes = d["boxes"][layer]
            if not boxes:
                continue
            suffix = "" if layer == "base" else f"_{layer}"
            with open(os.path.join(GEO_OUT, f"design_{n}{suffix}.geo.json"), "w", encoding="utf-8") as f:
                json.dump(geo_json(f"{NAME}_{n}{suffix}", boxes, d["size"]), f, separators=(",", ":"))
            Image.fromarray(d["atlas"][layer], "RGBA").save(os.path.join(TEX_OUT, f"design_{n}{suffix}.png"),
                                                            optimize=True)
    os.makedirs(os.path.dirname(ANIM_OUT), exist_ok=True)
    with open(ANIM_OUT, "w", encoding="utf-8") as f:
        json.dump({"format_version": "1.8.0", "animations": {}}, f, indent=2)
        f.write("\n")


JAVA_TEXT = '''package com.reg21meme.dross.boss.trickster.trophy;

import java.util.List;

/**
 * The Lord of the Flock's trophies' shapes: each design's outline in its block, its light and which of its layers it
 * has.
 * <p>
 * GENERATED by {@code tools/trickster/trophy_game.py}: don't edit by hand, change the Python and run it again. Each
 * design is a still model baked from its candidate's scene ({@code tools/trickster/trophies.py}), every box already in
 * its place: {@code geo/block/trickster_trophy/design_<n>.geo.json} (its solid parts, cut out) with
 * {@code textures/block/trickster_trophy/design_<n>.png}, and its layers, each a model of only the faces that show in
 * it with its own texture ({@code design_<n>_<layer>}): {@code glow} (full-bright), {@code overlay} (lit by the world:
 * asleep, his glow out) and {@code clear} (see-through, his lantern's glass).
 * <p>
 * The five are the user's pick of fifteen candidates ({@code candidate}: its number among them; previews in
 * {@code boss-previews/blightwood/trickster/trophies/}), in the order of his fight. Points are in the block (0 to 1)
 * for a trophy facing north; the mod turns them for the other directions.
 */
public final class TricksterTrophyModels
{
    /**
     * One trophy design.
     *
     * @param number    the design's number (1 to 5)
     * @param candidate its number among the fifteen candidates it was picked from
     * @param key       its file key
     * @param look      a word or two about it, for the showcase sign's third line
     * @param light     the block's light level
     * @param glow      the glow layer's strength (0 to 1)
     * @param layers    which of its layers it has ("glow", "overlay", "clear")
     * @param min       the box it fills in its block: lowest corner...
     * @param max       ...and highest corner
     */
    public record Model(int number, int candidate, String key, String look, int light, float glow, List<String> layers,
                        Spot min, Spot max)
    {
    }

    /** A point in the block (0 to 1), for a trophy facing north. */
    public record Spot(float x, float y, float z)
    {
    }

    /** Every design, in order. */
    public static final List<Model> ALL = List.of(
%MODELS%);

    private TricksterTrophyModels()
    {
    }
}
'''


def _spot(p):
    return "new Spot(" + ", ".join(f"{v:.4f}F" for v in p) + ")"


def write_java(built, info):
    lines = []
    for k, d in enumerate(built):
        n, cand_no, look, light, glow = info[k]
        cand = d["cand"]
        layers = ", ".join(f'"{l}"' for l in LAYERS if d["boxes"][l])
        # the outline: model units (block 16, floor's middle at 0) to the block's 0..1, a trophy facing north
        # (GeckoLib draws the model's -z towards north's side: x' = 0.5 - x/16 ... checked against the Ember trophies' turn)
        lo, hi = d["lo"], d["hi"]
        mn = (0.5 + min(-lo[0], -hi[0]) / 16.0, max(0.0, lo[1] / 16.0), 0.5 + lo[2] / 16.0)
        mx = (0.5 + max(-lo[0], -hi[0]) / 16.0, min(1.0, hi[1] / 16.0), 0.5 + hi[2] / 16.0)
        mn = tuple(min(max(v, 0.0), 1.0) for v in mn)
        mx = tuple(min(max(v, 0.0), 1.0) for v in mx)
        sep = "," if k < len(built) - 1 else ""
        lines.append(f"            // {n}. {cand['name']} (candidate {cand_no}): {cand['blurb']}\n"
                     f"            new Model({n}, {cand_no}, \"{cand['key']}\", \"{look}\", {light}, {glow:.2f}F, "
                     f"List.of({layers}),\n                    {_spot(mn)}, {_spot(mx)}){sep}")
    os.makedirs(os.path.dirname(JAVA), exist_ok=True)
    with open(JAVA, "w", encoding="utf-8") as f:
        f.write(JAVA_TEXT.replace("%MODELS%", "\n".join(lines)))


# ---------------------------------------------------------------- the preview: the baked models, drawn back

def load_baked(path, identifier):
    """A baked model read back as the game reads it (its boxes' sizes are fractions of a unit, which the kit's own
    loader refuses: their faces have their own texture spots, so no box-UV size rule applies)."""
    from rimekit import uvpack
    with open(path, encoding="utf-8") as f:
        g = json.load(f)["minecraft:geometry"][0]
    m = geo.Model(identifier)
    m.tex_w = int(g["description"]["texture_width"])
    m.tex_h = int(g["description"]["texture_height"])
    for b in g["bones"]:
        bone = m.bone(b["name"], tuple(b["pivot"]), rotation=tuple(b.get("rotation", (0.0, 0.0, 0.0))),
                      parent=b.get("parent"))
        for c in b.get("cubes", []):
            cube = uvpack.FaceCube.__new__(uvpack.FaceCube)
            cube.origin = tuple(float(v) for v in c["origin"])
            cube.size = tuple(float(v) for v in c["size"])
            cube.mat = "game"
            cube.rotation = tuple(float(v) for v in c["rotation"]) if c.get("rotation") else None
            cube.pivot = tuple(float(v) for v in c["pivot"]) if c.get("pivot") else None
            cube.inflate = float(c.get("inflate", 0.0))
            cube.tag, cube.uv, cube.index = None, None, -1
            cube.face_uv = {face: (float(r["uv"][0]), float(r["uv"][1]), float(r["uv_size"][0]), float(r["uv_size"][1]))
                            for face, r in c["uv"].items()}
            bone._add(cube)
    return m


def preview(built):
    """Each design drawn from its baked files (read back as the game reads them), so the preview is what was written."""
    cards = []
    for d in built:
        n = d["number"]
        layers = []
        for layer in ("base",) + LAYERS:
            path = os.path.join(GEO_OUT, f"design_{n}{'' if layer == 'base' else '_' + layer}.geo.json")
            if not os.path.exists(path):
                continue
            m = load_baked(path, f"{NAME}_{n}_{layer}")
            img = d["atlas"][layer]
            zero = np.zeros_like(img)
            if layer == "base":
                tex = dict(base=img, glow=zero, ice=zero, iceglow=zero)
            elif layer == "glow":
                tex = dict(base=zero, glow=img, ice=zero, iceglow=zero)
            else:
                tex = dict(base=zero, glow=zero, ice=img, iceglow=zero)
            layers.append((m, tex))
        poses = [{} for _ in layers]
        pts = HT.world_points(layers, poses)
        side = 1.0
        # the block: x and z from -0.5 to 0.5, y from 0 to 1 (world_points' axes)
        cube = np.array([[dx * 0.5, dy * 1.0, dz * 0.5] for dy in (0, 1) for dx in (-1, 1) for dz in (-1, 1)])
        ims = [HT.picture(layers, poses, cube, side, yaw, el) for yaw, el in ((0.0, 18.0), (35.0, 14.0), (180.0, 14.0))]
        cand = d["cand"]
        card = HT.card(dict(number=n, name=cand["name"], blurb=f"{cand['blurb']} ({d['count']} boxes)"), ims)
        cards.append(card)
        print(f"  No. {n} drawn back: {len(pts) // 8} boxes in its layers, within "
              f"{pts.min(axis=0).round(3)} .. {pts.max(axis=0).round(3)}")
    w = max(c.width for c in cards) + 40
    sheet = Image.new("RGB", (w, sum(c.height for c in cards) + 20 * (len(cards) + 1)), (18, 22, 28))
    y = 20
    for c in cards:
        sheet.paste(c, (20, y))
        y += c.height + 20
    sheet.save(os.path.join(PREVIEW, "trophies.png"))


def main():
    kit = T.Kit()
    built = []
    for n, cand_no, look, light, glow in GAME:
        d = build(kit, n, cand_no)
        built.append(d)
        sizes = {k: len(v) for k, v in d["boxes"].items()}
        print(f"  No. {n} {d['cand']['name']}: {d['count']} boxes baked, faces kept per layer {sizes}, "
              f"textures {d['size'][0]} x {d['size'][1]}")
    write(built)
    write_java(built, GAME)
    preview(built)
    print(f"Wrote {len(built)} trophy designs to {GEO_OUT}")
    # The files just written baked into the game's block models, sheets and slot pictures (tools/trophies/bake.py):
    # the game draws those, not these GeckoLib sources
    sys.path.insert(0, os.path.join(HERE, "..", "trophies"))
    import bake
    bake.main(["trickster"])


if __name__ == "__main__":
    main()
