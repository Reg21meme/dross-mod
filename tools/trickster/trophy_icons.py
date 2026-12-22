"""
The Lord of the Flock's trophies as pictures for inventory slots (the creative tab, the hotbar, chests), so the game
shows a picture there instead of drawing the whole 3D trophy every frame. The Split alone is over 9,000 boxes, and the
five designs side by side in the creative tab made it lag (the user, December 22, 2026: "there is lag when I open the
dross creative page"). In the hand, on the ground, in item frames and placed as a block it is still the 3D figure:
the item model is NeoForge's `separate_transforms`, its `gui` view the picture, every other view the 3D trophy (the
Moonsilver Spear does the same, and vanilla's trident and spyglass).

Each design is drawn here once, from the files the game reads (trophy_game.py's baked models and textures), the way
the game draws the 3D trophy in a slot (Minecraft 1.21.1, NeoForge 21.1, GeckoLib 4.9.6):
  GuiGraphics.renderItem      translate to the slot's middle, scale (16, -16, 16)
  the item model's gui view   rotation (25, 210, 0) degrees (JOML rotationXYZ: Rx Ry Rz), scale 0.72
  ItemRenderer                translate (-0.5, -0.5, -0.5)
  TricksterTrophyItemRenderer translate (0.5, 0, 0.5)
so a point g of the model (GeckoLib space, blocks) lands at slot pixel (8 + 16 r.x, 8 - 16 r.y) with
r = R (0.72 (g - (0, 0.5, 0))), nearer the bigger 16 r.z.
  lights: GeckoLib's renderInGui with useAlternateGuiLighting is Lighting.setupForEntityInInventory, the lights
  (0.2, -1, 1) and (-0.2, -1, 0) in the slot's space; a face's normal there is diag(1, -1, 1) R n (with GeckoLib's
  fixInvertedFlatCube), its shade min(1, 0.4 + 0.6 (max(0, L0.n) + max(0, L1.n))) (shaders/include/light.glsl).
  layers (TricksterTrophyLayer): the base cut out (texels under alpha 0.1 dropped, no culling), then the design's
  layers in their order, translucent, back to front: glow at the design's glow strength (no depth written), overlay
  and clear at full strength.
Drawn at 4 times the size and shrunk, so its edges are smooth.

Writes, in assets/dross/:
  textures/item/trickster_trophy/design_<n>.png          the pictures, 64 x 64
  models/item/trickster_trophy.json                      the item: design 1's, and the others by its "dross:design"
  models/item/trickster_trophy/design_<n>.json           each design: 3D but its picture in a slot
  models/item/trickster_trophy_3d.json                   the 3D trophy's views (GeckoLib draws it)
  models/item/trickster_trophy_icon.json                 a picture filling the slot
and the preview boss-previews/blightwood/trickster/trophies/icons.png. The item's "dross:design" property is
registered in TricksterTrophyClientEvents (the design number / 100).

Run:  python tools/trickster/trophy_icons.py      (trophy_game.py runs it too, after writing the trophies)
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

import trophy_game as TG  # noqa: E402

ICON = 64                 # the picture's side in pixels (a slot is 16 of the GUI's units: 4 pixels to a unit)
SUPER = 4                 # drawn at this many times the size, then shrunk
GUI_ROTATION = (25.0, 210.0, 0.0)
GUI_SCALE = 0.72
LIGHTS = [np.array(v, dtype=float) / np.linalg.norm(v) for v in ((0.2, -1.0, 1.0), (-0.2, -1.0, 0.0))]
CUTOUT = 0.1              # vanilla's cut-out and translucent shaders drop a texel under this alpha
DEPTH_EPS = 1e-4          # a layer's face on its base face (the same box) passes the depth test

TEX_ITEM = os.path.join(TG.ASSETS, "textures", "item", TG.NAME)
MODELS_ITEM = os.path.join(TG.ASSETS, "models", "item")
MODEL_ID = f"dross:item/{TG.NAME}"

# The 3D trophy's views (unchanged from the hand-written item model this replaces; the gui view stays for reference,
# though a slot now shows the picture).
THREE_D = {
    "parent": "builtin/entity",
    "gui_light": "side",
    "display": {
        "gui": {"rotation": [25, 210, 0], "translation": [0, 0, 0], "scale": [0.72, 0.72, 0.72]},
        "ground": {"rotation": [0, 0, 0], "translation": [0, 3, 0], "scale": [0.35, 0.35, 0.35]},
        "fixed": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.6, 0.6, 0.6]},
        "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.375, 0.375, 0.375]},
        "thirdperson_lefthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.375, 0.375, 0.375]},
        "firstperson_righthand": {"rotation": [0, 225, 0], "translation": [0, 0, 0], "scale": [0.4, 0.4, 0.4]},
        "firstperson_lefthand": {"rotation": [0, 225, 0], "translation": [0, 0, 0], "scale": [0.4, 0.4, 0.4]},
    },
}
ICON_MODEL = {
    "render_type": "minecraft:translucent",
    "gui_light": "front",
    "textures": {"particle": "#icon"},
    "elements": [{"from": [0, 0, 8], "to": [16, 16, 8],
                  "faces": {"south": {"uv": [0, 0, 16, 16], "texture": "#icon"}}}],
}


# ---------------------------------------------------------------- the slot's maths

def rotation_xyz(degrees):
    """JOML's Quaternionf.rotationXYZ as a matrix: Rx Ry Rz (z applied first)."""
    ax, ay, az = (math.radians(a) for a in degrees)
    cx, sx, cy, sy, cz, sz = math.cos(ax), math.sin(ax), math.cos(ay), math.sin(ay), math.cos(az), math.sin(az)
    rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return rx @ ry @ rz


R = rotation_xyz(GUI_ROTATION)
FLIP_Y = np.diag([1.0, -1.0, 1.0])


def to_slot(g):
    """A model point (GeckoLib space, blocks) to (slot x, slot y, nearness), slot units 0-16."""
    r = R @ (GUI_SCALE * (np.asarray(g, dtype=float) - np.array([0.0, 0.5, 0.0])))
    return np.array([8.0 + 16.0 * r[0], 8.0 - 16.0 * r[1], 16.0 * r[2]])


def shade(normal_model, size):
    """A face's light in the slot: its normal in the slot's space (GeckoLib's flat-box fix applied there)."""
    n = FLIP_Y @ R @ np.asarray(normal_model, dtype=float)
    n = n / (np.linalg.norm(n) or 1.0)
    for k in range(3):                      # RenderUtil.fixInvertedFlatCube
        if n[k] < 0 and size[k] == 0:
            n[k] = -n[k]
    acc = sum(max(0.0, float(np.dot(light, n))) for light in LIGHTS)
    return min(1.0, 0.4 + 0.6 * acc)


def faces(model):
    """Every face of the model: (4 slot points, 4 texel uvs, shade)."""
    mats = model.pose_matrices({})
    out = []
    for bone in model.bones:
        if not bone.cubes:
            continue
        m = mats[bone.name]
        for cube in bone.cubes:
            cm = m @ cube.cube_matrix()
            rot = cm[:3, :3]
            for _face, verts, uvs, normal in cube.quads(model.tex_w, model.tex_h):
                pts = [to_slot((cm @ np.append(v, 1.0))[:3]) for v in verts]
                out.append((pts, uvs, shade(rot @ np.array(normal), cube.size)))
    return out


# ---------------------------------------------------------------- drawing

class Canvas:
    """The slot drawn at SUPER times the picture's size: colour premultiplied by coverage, coverage, nearest depth."""

    def __init__(self):
        self.n = ICON * SUPER
        self.px = self.n / 16.0                       # pixels per slot unit
        self.rgb = np.zeros((self.n, self.n, 3))
        self.alpha = np.zeros((self.n, self.n))
        self.depth = np.full((self.n, self.n), -np.inf)
        self.centres = (np.arange(self.n) + 0.5) / self.px

    def draw(self, face_list, texture, mode, strength=1.0):
        """mode: "cutout" (the base: opaque, writes depth) or "translucent" (blended, back to front; writes depth
        unless it's the glow)."""
        tex = texture.astype(float) / 255.0
        th, tw = tex.shape[:2]
        order = face_list
        if mode != "cutout":                          # translucent faces back to front (nearness ascending)
            order = sorted(face_list, key=lambda f: sum(p[2] for p in f[0]) / 4.0)
        for pts, uvs, light in order:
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
            tu = np.clip(np.floor(uu), umin, max(umin, umax - 1)).astype(int).clip(0, tw - 1)
            tv = np.clip(np.floor(vv), vmin, max(vmin, vmax - 1)).astype(int).clip(0, th - 1)
            texel = tex[tv, tu]
            a = texel[..., 3] * strength
            keep = passes & (a >= CUTOUT)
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
                if mode == "translucent":
                    region[keep] = np.maximum(region[keep], z[keep])

    def picture(self):
        """Shrunk to the picture's size (coverage-weighted), straight colour and alpha."""
        k = SUPER
        rgb = self.rgb.reshape(ICON, k, ICON, k, 3).mean(axis=(1, 3))
        alpha = self.alpha.reshape(ICON, k, ICON, k).mean(axis=(1, 3))
        straight = np.where(alpha[..., None] > 1e-6, rgb / np.maximum(alpha[..., None], 1e-6), 0.0)
        out = np.dstack([straight, alpha])
        return Image.fromarray((out.clip(0, 1) * 255.0 + 0.5).astype(np.uint8), "RGBA")


def load(n, layer):
    """A design's layer as the game reads it: its baked model and its texture (None if the design hasn't it)."""
    suffix = "" if layer == "base" else f"_{layer}"
    geo_path = os.path.join(TG.GEO_OUT, f"design_{n}{suffix}.geo.json")
    tex_path = os.path.join(TG.TEX_OUT, f"design_{n}{suffix}.png")
    if not os.path.exists(geo_path):
        return None
    model = TG.load_baked(geo_path, f"{TG.NAME}_{n}_{layer}")
    texture = np.asarray(Image.open(tex_path).convert("RGBA"))
    return model, texture


def icon(n, glow):
    """Design n's picture."""
    canvas = Canvas()
    model, texture = load(n, "base")
    canvas.draw(faces(model), texture, "cutout")
    for layer in TG.LAYERS:                       # the layers in TricksterTrophyModels' order
        got = load(n, layer)
        if got is None:
            continue
        strength = glow if layer == "glow" else 1.0
        if strength < 0.01:                       # (TricksterTrophyLayer skips a layer this faint)
            continue
        canvas.draw(faces(got[0]), got[1], "glow" if layer == "glow" else "translucent", strength)
    return canvas.picture()


# ---------------------------------------------------------------- writing

def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    text = json.dumps(obj, indent=2) + "\n"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def design_model(n):
    """Design n as an item: the 3D trophy, but its picture in a slot."""
    picture = f"{MODEL_ID}/design_{n}"
    return {
        "loader": "neoforge:separate_transforms",
        "gui_light": "front",
        "textures": {"particle": picture},
        "base": {"parent": f"{MODEL_ID}_3d"},
        "perspectives": {"gui": {"parent": f"{MODEL_ID}_icon", "textures": {"icon": picture}}},
    }


def write_models(numbers):
    write_json(os.path.join(MODELS_ITEM, f"{TG.NAME}_3d.json"), THREE_D)
    write_json(os.path.join(MODELS_ITEM, f"{TG.NAME}_icon.json"), ICON_MODEL)
    for n in numbers:
        write_json(os.path.join(MODELS_ITEM, TG.NAME, f"design_{n}.json"), design_model(n))
    # The item itself: design 1's, the others by the "dross:design" property (the design number / 100; the game
    # takes the last entry whose threshold the value reaches, so they go up in order, each halfway below its value).
    item = design_model(numbers[0])
    item["overrides"] = [{"predicate": {"dross:design": round((n - 0.5) / 100.0, 4)}, "model": f"{MODEL_ID}/design_{n}"}
                         for n in numbers[1:]]
    write_json(os.path.join(MODELS_ITEM, f"{TG.NAME}.json"), item)


def preview(pictures):
    """Each picture as a slot shows it (at 2 and 4 times the GUI's scale, on the inventory's grey), and close up."""
    slot_bg = (139, 139, 139)
    cell = ICON * 4 + 20
    sheet = Image.new("RGB", (cell * len(pictures) + 20, cell + 150), (198, 198, 198))
    d = ImageDraw.Draw(sheet)
    for i, (n, look, pic) in enumerate(pictures):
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
        d.text((x, ICON * 4 + 100), f"No. {n}  {look}", fill=(30, 30, 30))
    os.makedirs(TG.PREVIEW, exist_ok=True)
    sheet.save(os.path.join(TG.PREVIEW, "icons.png"))


def main():
    os.makedirs(TEX_ITEM, exist_ok=True)
    pictures = []
    for n, _cand, look, _light, glow in TG.GAME:
        pic = icon(n, glow)
        pic.save(os.path.join(TEX_ITEM, f"design_{n}.png"))
        pictures.append((n, look, pic))
        covered = (np.asarray(pic)[..., 3] > 0).mean()
        print(f"  No. {n} {look}: picture drawn ({covered:.0%} of the slot covered)")
    write_models([n for n, *_ in TG.GAME])
    preview(pictures)
    print(f"Wrote {len(pictures)} pictures to {TEX_ITEM} and the item models")


if __name__ == "__main__":
    main()
