"""The Lord of the Flock's two other looks, made from the textures mobs.py and crowmob.py write (round 4, December 18,
2026; the user: "when he awakes his arm and lantern and eyes should be green; [before] they should be that beige dead,
like the color of the hay and dead crops, then it lights up"; "when he dies make the green ... disappear into gray or
into the dead crop colour"; stage 3: "make the crows have red eyes, so does the boss: make all his green in his body
and the scythe turn a greenish red, evil").

  trickmob/trickster_dead.png        every pixel that glows or is painted green on him, in the dead corn's hay beige:
                                     drawn (lit by the world) over him while his glow is out (asleep on his post, dead)
  trickmob/trickster_glow_red.png    his glow, and the green painted on him, in an evil blood red: stage 3's glow
  trickmob/trickster_clear_dead.png  his lantern's glass, beige; trickster_clear_red.png: red
  trickmob/plague_crow_blight_glow_red.png   the boss's crows' eyes, red (stage 3)
  trickmob/trickster_scythe_glow_red.png     the thrown scythe's glow, red (stage 3)
  trickmob/rot_gourd_glow_red.png            a thrown gourd's glow, red (stage 3); its poison stays green

Each output pixel keeps its source's alpha; its colour comes from a three-stop ramp by how light the source pixel is
among its own set (so the shading of the green stays). Run by mobs.py and crowmob.py after they write their textures;
on its own: python tools/trickster/looks.py.
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TEX = os.path.join(ROOT, "src", "main", "resources", "assets", "dross", "textures", "entity", "trickmob")

# the dead corn's hay beige (textures/block/blight_corn_*.png: about 95, 93, 64 on average, its light tones 160, 144, 96)
DEAD = ((70, 62, 42), (128, 112, 78), (178, 160, 114))
# an evil blood red with a little rot in its shadows
RED = ((58, 10, 6), (150, 22, 14), (236, 70, 34))
# what counts as painted green: its hue, and not too grey or dark
GREEN_HUE = (65.0 / 360.0, 160.0 / 360.0)
GREEN_SAT = 0.35
GREEN_VAL = 0.35


def _load(name):
    path = os.path.join(TEX, name)
    return np.array(Image.open(path).convert("RGBA")) if os.path.exists(path) else None


def _green(img):
    """Which pixels of an RGBA array are painted green (opaque enough)."""
    rgb = img[..., :3].astype(np.float32) / 255.0
    mx = rgb.max(axis=2)
    mn = rgb.min(axis=2)
    d = mx - mn
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    hue = np.zeros_like(mx)
    nz = d > 1e-6
    rm = nz & (mx == r)
    gm = nz & (mx == g) & ~rm
    bm = nz & ~rm & ~gm
    hue[rm] = ((g[rm] - b[rm]) / d[rm]) % 6.0
    hue[gm] = (b[gm] - r[gm]) / d[gm] + 2.0
    hue[bm] = (r[bm] - g[bm]) / d[bm] + 4.0
    hue /= 6.0
    sat = np.where(mx > 0, d / np.maximum(mx, 1e-6), 0.0)
    return ((img[..., 3] >= 128) & (hue >= GREEN_HUE[0]) & (hue <= GREEN_HUE[1]) & (sat > GREEN_SAT)
            & (mx > GREEN_VAL))


def _ramp(light, stops):
    """Colours for lightness 0..1 along three stops."""
    stops = np.array(stops, dtype=np.float32)
    out = np.empty(light.shape + (3,), dtype=np.float32)
    lo = light < 0.5
    t = np.where(lo, light / 0.5, (light - 0.5) / 0.5)[..., None]
    out[lo] = (stops[0] + (stops[1] - stops[0]) * t)[lo]
    out[~lo] = (stops[1] + (stops[2] - stops[1]) * t)[~lo]
    return out


def recolour(src, mask, stops, alpha=None):
    """The pixels of {@code src} in {@code mask}, in the ramp's colours by their lightness among themselves; the rest
    see-through. Alpha: the source's (or the one given)."""
    out = np.zeros_like(src)
    if not mask.any():
        return out
    rgb = src[..., :3].astype(np.float32)
    lum = rgb @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    vals = lum[mask]
    lo, hi = np.percentile(vals, 2), np.percentile(vals, 98)
    light = np.clip((lum - lo) / max(1.0, hi - lo), 0.0, 1.0)
    col = _ramp(light, stops)
    out[..., :3][mask] = np.clip(col[mask] + 0.5, 0, 255).astype(np.uint8)
    out[..., 3][mask] = (alpha if alpha is not None else src[..., 3])[mask]
    return out


def _save(arr, name, made):
    Image.fromarray(arr, "RGBA").save(os.path.join(TEX, name))
    made.append((name, int((arr[..., 3] > 0).sum())))


def write():
    """Writes every look this folder's textures have the sources for; returns [(file, pixels)]."""
    made = []
    base = _load("trickster.png")
    glow = _load("trickster_glow.png")
    if base is not None and glow is not None:
        lit = glow[..., 3] > 0
        painted = _green(base)
        # where he glows (the glow's own shading) and where he's painted green but doesn't glow (the paint's)
        src = np.where(lit[..., None], glow, base)
        mask = lit | painted
        full = np.full(base.shape[:2], 255, dtype=np.uint8)
        _save(recolour(src, mask, DEAD, full), "trickster_dead.png", made)
        _save(recolour(src, mask, RED, full), "trickster_glow_red.png", made)
    clear = _load("trickster_clear.png")
    if clear is not None:
        mask = clear[..., 3] > 0
        _save(recolour(clear, mask, DEAD), "trickster_clear_dead.png", made)
        _save(recolour(clear, mask, RED), "trickster_clear_red.png", made)
    for name in ("plague_crow_blight_glow", "trickster_scythe_glow", "rot_gourd_glow"):
        g = _load(name + ".png")
        if g is not None:
            _save(recolour(g, g[..., 3] > 0, RED), name + "_red.png", made)
    return made


def main(argv):
    for name, n in write():
        print(f"  {name}: {n} pixels")
    if "--preview" in argv:
        preview()


def preview():
    """boss-previews/blightwood/trickster/looks.png: him awake (green), asleep or dead (hay beige) and in stage 3
    (red), each by day and by night, in his rest pose. Builds his model as mobs.py does (its UVs), so a few seconds."""
    sys.path.insert(0, HERE)
    import mobs  # noqa: E402  (its imports set up the kits' paths)
    from rimekit import view as V  # noqa: E402
    from kit.previews import font  # noqa: E402
    from PIL import ImageDraw  # noqa: E402

    m, _rig, _tex = mobs.build_model(mobs.R.DEFAULT_FACE)

    def tex_of(base, glow, ice):
        empty = np.zeros_like(base)
        return {"base": base, "glow": glow if glow is not None else empty, "ice": ice if ice is not None else empty,
                "iceglow": empty}

    base = _load("trickster.png")
    dead = _load("trickster_dead.png").astype(np.float32)
    a = dead[..., 3:4] / 255.0
    asleep = base.copy()
    asleep[..., :3] = (base[..., :3] * (1.0 - a) + dead[..., :3] * a).astype(np.uint8)
    looks = [("awake", tex_of(base, _load("trickster_glow.png"), _load("trickster_clear.png"))),
             ("asleep / dead", tex_of(asleep, None, _load("trickster_clear_dead.png"))),
             ("stage 3", tex_of(base, _load("trickster_glow_red.png"), _load("trickster_clear_red.png")))]
    cells = []
    for light in (1.0, 0.35):
        row = []
        for label, t in looks:
            img = V.draw(m, t, yaw=25.0, elevation=8.0, scale=mobs.fit(m, 380.0), world_light=light)
            pic = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
            d = ImageDraw.Draw(pic)
            d.text((10, 8), f"{label} ({'day' if light >= 1.0 else 'night'})", fill=(235, 235, 235), font=font(18))
            row.append(pic)
        cells.append(row)
    w = sum(p.width for p in cells[0])
    h = sum(r[0].height for r in cells)
    sheet = Image.new("RGB", (w, h))
    y = 0
    for row in cells:
        x = 0
        for p in row:
            sheet.paste(p, (x, y))
            x += p.width
        y += row[0].height
    out = os.path.join(ROOT, "boss-previews", "blightwood", "trickster", "looks.png")
    sheet.save(out)
    print(f"  {out}")


if __name__ == "__main__":
    main(sys.argv[1:])
