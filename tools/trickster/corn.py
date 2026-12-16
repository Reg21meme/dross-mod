"""
Draws the Lord of the Flock's dead corn (dross:blight_corn, BOSS_PLAN.md move 4 and the Rotting Field): a three-block
stalk, one 16x16 cross texture for each of its parts (bottom, middle, top) and the creative tab's item icon.
Original pixel art, nothing taken from Minecraft: a grey-brown rotting stalk, torn leaves drooping in dead tans, greys
and sickly greens, and at the top a bowed, blighted ear with its husk peeling off black-green kernels.

Run from the project folder:

    python tools/trickster/corn.py

It writes (and leaves the rest of the folders alone):
  src/main/resources/assets/dross/textures/block/blight_corn_bottom.png, _middle.png, _top.png
  src/main/resources/assets/dross/textures/item/blight_corn.png
  src/main/resources/assets/dross/blockstates/blight_corn.json, models/block/blight_corn_<part>.json, models/item/blight_corn.json
  boss-previews/blightwood/trickster/corn.png     the three parts side by side and as a stalk, big, over a night ground
Needs Pillow.
"""
import json
import os
import random

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ASSETS = os.path.join(ROOT, "src", "main", "resources", "assets", "dross")
PREVIEW = os.path.join(ROOT, "boss-previews", "blightwood", "trickster", "corn.png")

# The palette: greys and sickly browns, a little poison green (the Plague Necromancer's).
STALK = [(0x6B, 0x64, 0x50), (0x58, 0x52, 0x40), (0x45, 0x40, 0x32)]
STALK_LIGHT = (0x84, 0x7B, 0x62)
LEAF = [(0x8C, 0x7F, 0x55), (0x74, 0x6A, 0x45), (0x5C, 0x56, 0x38)]
LEAF_ROT = [(0x5E, 0x6B, 0x3A), (0x49, 0x55, 0x2D), (0x33, 0x3C, 0x20)]
HUSK = [(0x9A, 0x93, 0x78), (0x7F, 0x79, 0x60), (0x5F, 0x5A, 0x46)]
KERNEL = [(0x6E, 0x5C, 0x2A), (0x53, 0x45, 0x20), (0x2E, 0x31, 0x1C)]
SICK = (0x9B, 0xC5, 0x3A)
SICK_DARK = (0x5E, 0x82, 0x28)
TASSEL = [(0xA0, 0x93, 0x66), (0x82, 0x77, 0x50)]


def new():
    return Image.new("RGBA", (16, 16), (0, 0, 0, 0))


def put(img, x, y, c):
    if 0 <= x < 16 and 0 <= y < 16:
        img.putpixel((x, y), c + (255,))


def line(img, x0, y0, x1, y1, colors, rng, torn=0.0):
    """A pixel line, each pixel one of `colors` (lighter first); `torn` is the chance a pixel is left out (a torn edge)."""
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        if rng.random() >= torn:
            put(img, x0, y0, colors[min(len(colors) - 1, int(rng.random() ** 2 * len(colors)))])
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def stalk(img, rng, y0, y1, x=7, wobble=True):
    """The stalk: two pixels wide, a light edge on its left, a dark one on its right, a knot now and then."""
    for y in range(y0, y1 + 1):
        wx = x + (1 if wobble and 5 <= y <= 10 else 0)   # (rows 0 and 15 line up, so the parts join)
        put(img, wx, y, STALK_LIGHT if y % 4 else STALK[0])
        put(img, wx + 1, y, STALK[1] if y % 3 else STALK[2])
        if y % 5 == 2:
            put(img, wx - 1, y, STALK[1])
            put(img, wx + 2, y, STALK[2])


def leaf(img, rng, x, y, side, length, rot=False):
    """A leaf out of the stalk at (x, y): up and out, then drooping down, torn along its edge, its tip broken off."""
    pal = LEAF_ROT if rot else LEAF
    px, py = x, y
    for i in range(length):
        px += side
        rise = 1 if i < 2 else (0 if i < 4 else -1)
        py -= rise
        put(img, px, py, pal[0] if i % 2 == 0 else pal[1])
        if i % 2 == 1 and rng.random() < 0.8:
            put(img, px, py + 1, pal[1])
        if i % 3 == 2 and rng.random() < 0.5:
            put(img, px, py + 2, pal[2])        # the leaf's width, ragged
    # a rib down it
    put(img, x + side, y, STALK_LIGHT)


def hanging(img, rng, x, y, length, pal=None):
    """A dead leaf hanging straight down in rags."""
    pal = pal or LEAF
    for i in range(length):
        if rng.random() < 0.85:
            put(img, x, y + i, pal[i % 2])
        if i % 2 == 0 and rng.random() < 0.6:
            put(img, x + 1, y + i, pal[2])


def spots(img, rng, box, count, colors):
    x0, y0, x1, y1 = box
    for _ in range(count):
        x, y = rng.randint(x0, x1), rng.randint(y0, y1)
        if img.getpixel((x, y))[3]:
            put(img, x, y, colors[rng.randint(0, len(colors) - 1)])


def bottom():
    rng = random.Random(1101)
    img = new()
    stalk(img, rng, 2, 15)
    # the roots flaring out at the foot
    for x, c in ((5, STALK[2]), (6, STALK[1]), (9, STALK[1]), (10, STALK[2])):
        put(img, x, 15, c)
    put(img, 5, 14, STALK[2])
    put(img, 10, 14, STALK[2])
    put(img, 4, 15, STALK[2])
    put(img, 11, 15, STALK[2])
    # two big leaves, one low and rotten, one higher and dry, a torn strip hanging off a node
    leaf(img, rng, 6, 8, -1, 6, rot=True)
    leaf(img, rng, 9, 5, 1, 6)
    hanging(img, rng, 4, 9, 4, LEAF_ROT)
    hanging(img, rng, 12, 7, 3)
    spots(img, rng, (6, 3, 9, 14), 4, [SICK_DARK, STALK[2]])
    return img


def middle():
    rng = random.Random(2202)
    img = new()
    stalk(img, rng, 0, 15, x=7)
    leaf(img, rng, 6, 12, -1, 6)
    leaf(img, rng, 9, 8, 1, 7, rot=True)
    leaf(img, rng, 6, 3, -1, 5)
    hanging(img, rng, 14, 10, 4, LEAF_ROT)
    hanging(img, rng, 2, 7, 3)
    # a broken-off sheath hanging by a thread, and a patch of the rot's sickly green on the stalk
    hanging(img, rng, 10, 13, 2, HUSK)
    spots(img, rng, (6, 0, 9, 15), 5, [SICK_DARK, SICK])
    return img


def top():
    rng = random.Random(3303)
    img = new()
    stalk(img, rng, 5, 15, x=7)
    # the stalk bends over at the top into a drooping tassel
    for i, (x, y) in enumerate(((8, 5), (9, 4), (10, 3), (11, 3), (12, 4), (12, 5), (12, 6))):
        put(img, x, y, TASSEL[i % 2])
    for x, y in ((11, 4), (13, 5), (13, 7), (11, 6)):
        put(img, x, y, TASSEL[1])
    # the blighted ear: a husk hanging off the stalk, peeling to show black-green kernels with sick spots
    for y in range(7, 14):
        for x in range(2, 7):
            edge = x == 2 or y in (7, 13) or x == 6
            if (x, y) in ((2, 7), (2, 13), (6, 7), (6, 13)):
                continue
            put(img, x, y, HUSK[1 if edge else 0])
    for y in range(9, 14):
        for x in range(3, 6):
            put(img, x, y, KERNEL[(x + y) % 2 if (x + y) % 3 else 2])
    put(img, 4, 10, SICK)
    put(img, 3, 12, SICK_DARK)
    put(img, 5, 11, SICK_DARK)
    put(img, 4, 8, HUSK[2])
    put(img, 6, 9, HUSK[2])            # a flap of husk peeled away
    put(img, 2, 14, HUSK[2])
    # the husk's silk, and two dying leaves
    line(img, 4, 14, 3, 15, TASSEL, rng)
    leaf(img, rng, 9, 11, 1, 5)
    leaf(img, rng, 6, 5, -1, 4, rot=True)
    hanging(img, rng, 13, 9, 3, LEAF_ROT)
    spots(img, rng, (7, 6, 9, 15), 3, [SICK_DARK])
    return img


def icon():
    """The creative tab's icon: the whole stalk shrunk into 16x16, its bowed ear and torn leaves."""
    rng = random.Random(4404)
    img = new()
    stalk(img, rng, 3, 15, x=7, wobble=False)
    for i, (x, y) in enumerate(((8, 3), (9, 2), (10, 2), (11, 3), (11, 4))):
        put(img, x, y, TASSEL[i % 2])
    leaf(img, rng, 6, 12, -1, 6, rot=True)
    leaf(img, rng, 9, 9, 1, 6)
    leaf(img, rng, 6, 6, -1, 4)
    for y in range(5, 10):
        for x in range(10, 13):
            put(img, x, y, HUSK[1 if x == 12 or y in (5, 9) else 0])
    put(img, 11, 7, KERNEL[0])
    put(img, 11, 8, SICK)
    put(img, 10, 7, KERNEL[2])
    spots(img, rng, (6, 3, 9, 15), 3, [SICK_DARK])
    return img


def cross_model(part):
    tex = f"dross:block/blight_corn_{part}"
    plane = {"uv": [0, 0, 16, 16], "texture": "#cross"}
    return {
        "ambientocclusion": False,
        "render_type": "minecraft:cutout",
        "textures": {"particle": tex, "cross": tex},
        "elements": [
            {"from": [0.8, 0, 8], "to": [15.2, 16, 8],
             "rotation": {"origin": [8, 8, 8], "axis": "y", "angle": 45, "rescale": True}, "shade": False,
             "faces": {"north": plane, "south": plane}},
            {"from": [8, 0, 0.8], "to": [8, 16, 15.2],
             "rotation": {"origin": [8, 8, 8], "axis": "y", "angle": 45, "rescale": True}, "shade": False,
             "faces": {"west": plane, "east": plane}},
        ],
    }


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


def main():
    parts = {"bottom": bottom(), "middle": middle(), "top": top()}
    for name, img in parts.items():
        path = os.path.join(ASSETS, "textures", "block", f"blight_corn_{name}.png")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        img.save(path)
        write_json(os.path.join(ASSETS, "models", "block", f"blight_corn_{name}.json"), cross_model(name))
    item = icon()
    ipath = os.path.join(ASSETS, "textures", "item", "blight_corn.png")
    os.makedirs(os.path.dirname(ipath), exist_ok=True)
    item.save(ipath)
    write_json(os.path.join(ASSETS, "models", "item", "blight_corn.json"),
               {"parent": "minecraft:item/generated", "textures": {"layer0": "dross:item/blight_corn"}})
    variants = {}
    for name in parts:
        for fleeting in ("true", "false"):
            variants[f"part={name},fleeting={fleeting}"] = {"model": f"dross:block/blight_corn_{name}"}
    write_json(os.path.join(ASSETS, "blockstates", "blight_corn.json"), {"variants": variants})
    # a preview: the three parts, then the whole stalk, then the icon, big, over a dark field
    scale = 12
    sheet = Image.new("RGBA", (16 * scale * 5 + 6 * 16, 16 * scale * 3 + 32), (22, 24, 18, 255))
    x = 16
    for img in (parts["bottom"], parts["middle"], parts["top"]):
        sheet.alpha_composite(img.resize((16 * scale, 16 * scale), Image.NEAREST), (x, 16))
        x += 16 * scale + 16
    sx = x
    for k, name in enumerate(("top", "middle", "bottom")):
        sheet.alpha_composite(parts[name].resize((16 * scale, 16 * scale), Image.NEAREST), (sx, 16 + k * 16 * scale))
    sheet.alpha_composite(item.resize((16 * scale, 16 * scale), Image.NEAREST), (sx + 16 * scale + 16, 16))
    os.makedirs(os.path.dirname(PREVIEW), exist_ok=True)
    sheet.save(PREVIEW)
    print("Wrote the corn's textures, models, blockstate and preview.")


if __name__ == "__main__":
    main()
