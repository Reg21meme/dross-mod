"""Shared pictures for the Dross talk-screen designs: a pixel-art game backdrop and the Blind Oracle cut out."""
import random, sys
from PIL import Image, ImageDraw

REPO, OUT = sys.argv[1], sys.argv[2]
W, H, S = 427, 240, 3
rnd = random.Random(21)
im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
# Sky in hard bands, darkest at the top (the Dross's endless night).
bands = [(5, 12, 34), (7, 16, 44), (9, 21, 56), (11, 26, 70), (13, 30, 82), (14, 30, 88)]
horizon = 168
for i, c in enumerate(bands):
    d.rectangle([0, i * horizon // len(bands), W, (i + 1) * horizon // len(bands)], fill=c)
for _ in range(90):  # stars
    x, y = rnd.randrange(W), rnd.randrange(horizon - 40)
    d.point((x, y), fill=rnd.choice([(127, 168, 255), (200, 214, 255), (90, 120, 200)]))
# The Shattered Spire, far off, broken at the top.
sx = 292
d.polygon([(sx - 20, horizon), (sx - 11, 62), (sx - 3, 48), (sx + 2, 58), (sx + 6, 40), (sx + 12, 70), (sx + 21, horizon)], fill=(10, 20, 58))
d.line([(sx + 1, 66), (sx + 1, horizon - 10)], fill=(46, 107, 255))  # its rift light
d.rectangle([sx - 1, 96, sx + 3, 104], fill=(46, 107, 255))
# Far hills.
for x in range(W):
    h = int(10 + 6 * ((x * 7919) % 13) / 13 + 8 * abs(((x / 60) % 2) - 1))
    d.line([(x, horizon - h), (x, horizon)], fill=(8, 18, 50))
# Silverwood trees: pale silver-blue crowns on dark trunks.
def tree(x, base, h, r):
    d.rectangle([x - 2, base - h, x + 2, base], fill=(40, 44, 66))
    cy = base - h
    for k in range(r, 0, -3):
        hh = max(2, k * 2 // 3)
        c = (150 - k * 2, 170 - k * 2, 205 - k)
        d.rectangle([x - k, cy - hh - (r - k) // 2, x + k, cy + hh // 2 - (r - k) // 2], fill=c)
for (x, b, h, r) in [(22, 200, 60, 22), (70, 196, 42, 16), (118, 192, 30, 11), (372, 198, 52, 20), (412, 204, 70, 24), (335, 190, 26, 9)]:
    tree(x, b, h, r)
# Ground: dark grass then stone, with a few ward-rune glints.
d.rectangle([0, horizon, W, H], fill=(20, 30, 46))
for y in range(horizon, H, 8):
    for x in range((y // 8) % 2 * 8, W, 16):
        d.rectangle([x, y, x + 7, y + 7], fill=(24, 36, 54) if (x + y) % 3 else (17, 26, 40))
d.rectangle([0, horizon, W, horizon + 3], fill=(36, 58, 84))
for _ in range(14):
    x, y = rnd.randrange(W), rnd.randrange(horizon + 10, H)
    d.rectangle([x, y, x + 1, y + 1], fill=(46, 107, 255))
im.resize((W * S, H * S), Image.NEAREST).crop((0, 0, 1280, 720)).save(f"{OUT}/backdrop.png")

# The Blind Oracle, background cut away (flood from the corners), full figure and a head-and-shoulders bust.
src = Image.open(f"{REPO}/skin-previews/08_blind_oracle_front.png").convert("RGBA")
bg = src.getpixel((0, 0)); px = src.load(); w, h = src.size
stack, seen = [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)], set()
while stack:
    x, y = stack.pop()
    if (x, y) in seen or not (0 <= x < w and 0 <= y < h): continue
    seen.add((x, y))
    if px[x, y][:3] == bg[:3]:
        px[x, y] = (0, 0, 0, 0); stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
bbox = src.getbbox(); fig = src.crop(bbox); fig.save(f"{OUT}/oracle_full.png")
fig.crop((0, 0, fig.width, int(fig.height * 0.47))).save(f"{OUT}/oracle_bust.png")
print("backdrop", Image.open(f"{OUT}/backdrop.png").size, "full", fig.size, "bust", Image.open(f"{OUT}/oracle_bust.png").size)


# The other NPCs the picked design is tried with, cut the same way, each bust 192 x 198 like the Oracle's.
def bust(skin, name):
    im = Image.open(f"{REPO}/skin-previews/{skin}.png").convert("RGBA")
    p = im.load(); iw, ih = im.size; back = im.getpixel((0, 0))
    todo, done = [(0, 0), (iw - 1, 0), (0, ih - 1), (iw - 1, ih - 1)], set()
    while todo:
        x, y = todo.pop()
        if (x, y) in done or not (0 <= x < iw and 0 <= y < ih): continue
        done.add((x, y))
        if p[x, y][:3] == back[:3]:
            p[x, y] = (0, 0, 0, 0); todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    body = im.crop(im.getbbox())
    top = body.crop((0, 0, body.width, int(body.height * 0.47)))
    out = Image.new("RGBA", (192, 198), (0, 0, 0, 0))
    out.paste(top, ((192 - top.width) // 2, 198 - top.height), top)
    out.save(f"{OUT}/{name}_bust.png")
    print(name, "figure", body.size, "bust", top.size)


bust("03_ragged_seeker_front", "seeker")
bust("02_archivist_front", "trader")
