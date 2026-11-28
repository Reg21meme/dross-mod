"""
Builds the trickster candidates: frozen models of Blightwood's coming trickster, a thing that hides in the fields and
among copies of itself (the user, November 26, 2026: "a scarecrow or something else that hides within the fields or
clones of itself and attacks, laughs ... it can be a ninja mushroom ... create 15-20 different designs"; "the poison
one ... Blightwood"), each a different idea, with a title, regalia or size, a field it haunts and a big moment (the user's rule for bosses: they need
grandeur). Looks only for now: no animations. Their textures, the Java list the showcase reads, and the previews.

The candidates come in groups (GROUPS below; a design module's GROUP). Round 3 (November 26, 2026; the user's
picks of rounds 1 and 2: "keep 13 as a regular mob and 16 as a mob and 18 as a mob", "I like 5G but you need an evil
scarecrow face in the center ... make the other 3 models have more detail ... give versions of 5G with different
faces"):
  boss    the Coat of Crows (trickdesigns/crowcoat_base.py) with an evil scarecrow face in its collar: 5G1 ...
  mobs    the regular Blightwood mobs the user kept: 13 Blight Shinobi, 16 The Grey Mare, 18 Count Corvus
Rounds 1 and 2's others are archived in trickdesigns/round1/ and round2/ (and boss-previews/blightwood/trickster/round1/,
round2/). Every build also warns about pieces running clean through other parts (trickkit/clip.py; clipcheck.py) and
small pieces the flicker fix swelled.

Every build warns about floating pieces and flickering faces (the Rimefall kit's checks: tools/rimefall/rimekit/
connect.py and zfight.py).

Run from the project folder:

    python tools/trickster/build.py                    # everything
    python tools/trickster/build.py --only 1 5         # only these designs' files and previews (no Java list)
    python tools/trickster/build.py --quick <dir> 1 5  # quick previews of these designs into <dir>
    python tools/trickster/build.py --board <dir> 1 5  # one picture per design (four angles and at night)
    python tools/trickster/build.py --previews-only    # previews only; the game files are left alone

It writes:
  src/main/resources/assets/dross/geo/entity/trickster/<id>.geo.json            the model (per-face UVs)
  src/main/resources/assets/dross/textures/entity/trickster/<id>.png            the solid parts
                                                             <id>_glow.png      what glows on the solid parts
                                                             <id>_clear.png     what you can see through (glass)
                                                             <id>_clearglow.png what glows on the clear parts
  src/main/resources/assets/dross/animations/entity/trickster/candidate.animation.json   (empty: nothing moves)
  src/main/java/com/reg21meme/dross/boss/trickster/TricksterDesigns.java               (generated)
  boss-previews/blightwood/trickster/   a sheet each, originals.png, lineup.png, index.html

Uses the golem kit (tools/golems/kit), the Rimefall kit (tools/rimefall/rimekit), the fire kit's painters and shape
helpers (tools/fire/firekit) and the Blightwood candidates' kit (tools/blight/blightkit). Needs numpy and Pillow.
"""
import glob
import html
import importlib
import json
import os
import sys

sys.dont_write_bytecode = True  # no __pycache__ folders in the project

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "golems"))
sys.path.insert(0, os.path.join(ROOT, "tools", "rimefall"))
sys.path.insert(0, os.path.join(ROOT, "tools", "fire"))
sys.path.insert(0, os.path.join(ROOT, "tools", "blight"))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

from kit import geo  # noqa: E402
from kit.previews import font  # noqa: E402
from rimekit import connect, shapes, texture, uvpack, view as V, zfight  # noqa: E402
from trickkit import clip  # noqa: E402

ASSETS = os.path.join(ROOT, "src", "main", "resources", "assets", "dross")
GEO = os.path.join(ASSETS, "geo", "entity", "trickster")
TEX = os.path.join(ASSETS, "textures", "entity", "trickster")
ANIM = os.path.join(ASSETS, "animations", "entity", "trickster")
PREVIEWS = os.path.join(ROOT, "boss-previews", "blightwood", "trickster")
JAVA = os.path.join(ROOT, "src", "main", "java", "com", "reg21meme", "dross", "boss", "trickster")

# The groups, in gallery order: (title on its signs, a line for the previews).
# (The title goes on a sign: at most 15 characters.)
GROUPS = {
    "boss": ("The boss", "The Coat of Crows (round 2's 5G, the user's pick) with an evil scarecrow face in its collar, in "
                         "versions with different faces (5G1 ...)."),
    "mobs": ("Regular mobs", "The user's picks of round 1 for regular Blightwood mobs, with more detail (round 3)."),
}
TITLE = "Blightwood trickster candidates"
INTRO = ("Round 3 of Blightwood's coming trickster, a thing that hides in its dead fields and among copies of itself, "
         "laughs and strikes. The user picked 5G, the Coat of Crows, as the boss ('you need an evil scarecrow face in the "
         "center ... give versions of 5G with different faces'), and kept Nos. 13, 16 and 18 as regular mobs ('more "
         "detail and look better'). Every model is checked for floating pieces, flickering faces, pieces running through "
         "other parts and swollen pieces. Looks only.")
COMMAND = "/dross showcase boss_designs trickster"

MAX_SIGN_TEXT = 15
MAX_HEIGHT_BLOCKS = 16.0
MAX_HITBOX_WIDTH = 6.0           # blocks; the hitbox is square, so the very long ones get the body's width
LINEUP_PX_PER_BLOCK = 30
SUFFIXES = (".png", "_glow.png", "_clear.png", "_clearglow.png")
TEX_KEYS = (("glow", "_glow"), ("ice", "_clear"), ("iceglow", "_clearglow"))   # (the Rimefall kit calls clear "ice")
ACCENT = (176, 222, 92)          # the previews' headings: poison green
FIELD_BG = (36, 38, 28)
NIGHT_BG = (10, 12, 9)


# ---------------------------------------------------------------- designs


class Entry:
    """One design: what the game shows as one candidate."""

    def __init__(self, mod, number):
        self.mod = mod
        self.number = number                   # unique, 1.. in gallery order
        self.label = str(getattr(mod, "LABEL", mod.NUMBER))   # what the sign says ("5A", "13")
        self.id = mod.ID
        self.name = mod.NAME
        self.title = mod.TITLE
        self.mood = mod.MOOD
        self.group = mod.GROUP
        self.blurb = mod.BLURB


def designs(strict=True):
    """Every design module. `strict` False (previews of a few): a module that won't import (one being written) is
    skipped with a warning instead of stopping the build."""
    mods = []
    for path in sorted(glob.glob(os.path.join(HERE, "trickdesigns", "t[0-9][0-9]_*.py"))):
        name = os.path.splitext(os.path.basename(path))[0]
        try:
            mods.append(importlib.import_module(f"trickdesigns.{name}"))
        except Exception as err:  # noqa: BLE001
            if strict:
                raise
            print(f"  (skipped {name}: it doesn't import: {err})")
    order = list(GROUPS)
    for mod in mods:
        if mod.GROUP not in GROUPS:
            raise SystemExit(f"{mod.ID}: unknown group {mod.GROUP}")
    mods.sort(key=lambda d: (order.index(d.GROUP), d.NUMBER))
    numbers = [d.NUMBER for d in mods]
    if len(set(numbers)) != len(numbers):
        raise SystemExit(f"two designs share a number: {numbers}")
    if numbers != sorted(numbers):
        raise SystemExit(f"the designs' numbers must run in gallery order (group by group): {numbers}")
    entries = [Entry(mod, i + 1) for i, mod in enumerate(mods)]
    ids = [e.id for e in entries]
    if len(set(ids)) != len(ids):
        raise SystemExit(f"two designs share an id: {ids}")
    return entries


def check_sign(e):
    """A sign line holds about 15 characters."""
    for text in (e.name, e.mood, f"No. {e.label}"):
        if len(text) > MAX_SIGN_TEXT:
            raise SystemExit(f"{e.id}: '{text}' is longer than {MAX_SIGN_TEXT} characters (it goes on a sign)")
    if "_" in e.id or e.id != e.id.lower():
        raise SystemExit(f"{e.id}: ids are lower case without underscores")


def build_model(e, verbose=True):
    m = geo.Model(f"trickster_{e.id}")
    s = shapes.Shape(m)
    e.mod.build(s)
    floats = connect.floating(m, getattr(e.mod, "FREE", ()))
    for mats_, centre, count in floats:
        print(f"  WARNING {e.id}: {count} box(es) of {', '.join(mats_)} float free of the body near "
              f"({centre[0]:.0f}, {centre[1]:.0f}, {centre[2]:.0f})")
    pierced = clip.unintended(m, getattr(e.mod, "PIERCE_OK", ()))
    for piece, through in sorted({(a, b) for a, b, _p in pierced}):
        n = sum(1 for a, b, _p in pierced if (a, b) == (piece, through))
        print(f"  WARNING {e.id}: {n} piece(s) of {piece} run clean through {through} "
              f"(python tools/trickster/clipcheck.py {e.label})")
    grown, left = zfight.fix(m)
    puffed = clip.swollen(m)
    if puffed:
        print(f"  WARNING {e.id}: {len(puffed)} small piece(s) swollen by the flicker fix "
              f"({', '.join(sorted({p[0] for p in puffed}))}): move them so no two faces share a plane")
    mats = e.mod.materials()
    missing = sorted({c.mat for c in m.cubes()} - set(mats))
    if missing:
        raise SystemExit(f"{e.id}: no material for {missing}")
    boxes = len(m.cubes())
    density = getattr(e.mod, "DENSITY", 1.0)
    dropped, removed = uvpack.optimize(m, lambda c: getattr(mats[c.mat], "opaque", False), density=density)
    tex = texture.bake(m, mats)
    size = measure(m, tex)
    if verbose:
        print(f"  {e.label} {e.id}: {boxes} boxes ({removed} hidden ones dropped, {dropped} hidden faces), texture "
              f"{m.tex_w}x{m.tex_h}; {size['x']:.1f} wide x {size['z']:.1f} deep x {size['top']:.1f} tall (blocks); "
              f"lowest y {size['low']:.2f}; hitbox {size['width']:.1f} x {size['height']:.1f}"
              + (f"; z-fighting fixed on {grown} boxes" if grown else "")
              + (f"; {left} z-fighting pairs LEFT" if left else ""))
    if size["top"] > MAX_HEIGHT_BLOCKS:
        print(f"  WARNING {e.id}: {size['top']:.1f} blocks tall, over the {MAX_HEIGHT_BLOCKS} limit")
    if size["low"] < -0.5:
        print(f"  WARNING {e.id}: reaches {-size['low']:.2f} blocks under the ground")
    e.problems = len(floats) + (1 if left else 0) + len(pierced) + len(puffed)
    return m, tex, size


def measure(m, tex):
    pts = V.corners(m) / 16.0
    lo = pts.min(axis=0)
    hi = pts.max(axis=0)
    x = hi[0] - lo[0]
    z = hi[2] - lo[2]
    top = hi[1]
    width = float(np.clip(min(x, z), 0.6, MAX_HITBOX_WIDTH))
    shadow = float(np.clip(min(x, z) * 0.45, 0.4, 4.0))
    return dict(x=x, z=z, top=top, low=lo[1], width=width, height=float(np.clip(top, 0.5, MAX_HEIGHT_BLOCKS + 0.5)),
                front=float(max(0.0, -lo[2])), back=float(max(0.0, hi[2])), left=float(max(0.0, hi[0])),
                right=float(max(0.0, -lo[0])), shadow=shadow, glow=texture.has(tex, "glow"),
                ice=texture.has(tex, "ice"), iceglow=texture.has(tex, "iceglow"))


# ---------------------------------------------------------------- previews


def fit_scale(m, target=380.0, lo=0.25, hi=8.0):
    pts = V.corners(m)
    span = max(pts[:, 1].max() - pts[:, 1].min(), (pts[:, 0].max() - pts[:, 0].min()) * 0.75,
               (pts[:, 2].max() - pts[:, 2].min()) * 0.75)
    return float(np.clip(target / max(span, 1.0), lo, hi))


def sheet(e, built, out_path):
    m, tex, size = built
    scale = fit_scale(m)
    views = []
    for name, yaw, el in (("Front", 0.0, 8.0), ("Left side", 90.0, 6.0), ("Back", 180.0, 8.0),
                          ("Three-quarter", 35.0, 14.0)):
        views.append(V.label(V.draw(m, tex, yaw=yaw, elevation=el, scale=scale, background=FIELD_BG), name, 16))
    night = V.label(V.draw(m, tex, yaw=35.0, elevation=14.0, scale=scale, world_light=V.NIGHT_LIGHT,
                           background=NIGHT_BG), "At night (what glows)", 16)
    other = V.label(V.draw(m, tex, yaw=-140.0, elevation=24.0, scale=scale, background=FIELD_BG),
                    "From behind, above", 16)
    rows = [("Four sides", V.grid(views, 4)), ("At night, and from above", V.grid([night, other], 2))]
    dims = (f"About {size['top']:.1f} blocks tall, {size['x']:.1f} wide and {size['z']:.1f} deep. "
            f"The dark figure is a player.")
    V.page(f"No. {e.label}  {e.name}, {e.title}  ({e.mood})", f"{e.blurb}   {dims}", rows, out_path, accent=ACCENT)


def cell_image(e, b, w=340, h=372, target=230.0):
    m, tex, size = b
    im = V.draw(m, tex, yaw=35.0, elevation=14.0, scale=fit_scale(m, target=target, lo=0.2, hi=7.0),
                background=FIELD_BG)
    im.thumbnail((w - 10, h - 66))
    cell = Image.new("RGB", (w, h), V.SHEET_BG)
    cell.paste(im, ((w - im.width) // 2, 62 + (h - 66 - im.height) // 2))
    dr = ImageDraw.Draw(cell)
    dr.text((6, 4), f"No. {e.label}  {e.name}", font=font(17), fill=V.TEXT)
    dr.text((6, 24), e.title, font=font(14, bold=False), fill=ACCENT)
    dr.text((6, 42), f"{e.mood}  ({size['top']:.1f} tall)", font=font(14, bold=False), fill=V.DIM)
    return cell


def overview(built):
    """originals.png: every design, scaled to fit, group by group."""
    rows = []
    for group, (title, line) in GROUPS.items():
        cells = [cell_image(e, b) for e, b in built if e.group == group]
        if cells:
            rows.append((f"{title}: {line}", V.grid(cells, 6)))
    V.page(TITLE, INTRO + " Each picture is scaled to fit; lineup.png shows their real sizes.", rows,
           os.path.join(PREVIEWS, "originals.png"), accent=ACCENT)


def lineup(built, ppb=LINEUP_PX_PER_BLOCK):
    """lineup.png: every model at the same scale (three-quarter), a player at the start of each row."""
    scale = ppb / 16.0
    ims = []
    player = Image.new("RGB", (max(40, int(ppb * 1.2)), int(2.0 * ppb) + 40), V.SHEET_BG)
    dr = ImageDraw.Draw(player)
    top = player.height - 40 - int(2.0 * ppb)
    cx = player.width // 2
    dr.rectangle((cx - ppb * 0.25, top, cx + ppb * 0.25, top + ppb * 0.5), fill=(90, 96, 110))
    dr.rectangle((cx - ppb * 0.25, top + ppb * 0.5, cx + ppb * 0.25, top + ppb * 2.0 - 1), fill=(90, 96, 110))
    dr.text((2, player.height - 36), "you", font=font(13), fill=V.DIM)
    for e, b in built:
        m, tex, size = b
        bounds = V.window(m, 30.0, 6.0, figure=False)
        im = V.draw(m, tex, yaw=30.0, elevation=6.0, scale=scale, bounds=bounds, grid=False, figure=False,
                    background=V.SHEET_BG)
        cap = Image.new("RGB", (max(im.width, 120), im.height + 40), V.SHEET_BG)
        cap.paste(im, ((cap.width - im.width) // 2, 0))
        d2 = ImageDraw.Draw(cap)
        d2.text((4, im.height + 4), f"{e.label}. {e.name}", font=font(14), fill=V.TEXT)
        d2.text((4, im.height + 21), f"{size['top']:.1f} tall", font=font(12, bold=False), fill=V.DIM)
        ims.append(cap)
    rows, line, width = [], [player], player.width
    for im in ims:
        if line and width + im.width > 2600:
            rows.append(line)
            line, width = [player], player.width
        line.append(im)
        width += im.width + 14
    rows.append(line)
    parts = []
    for k, chunk in enumerate(rows):
        h = max(i.height for i in chunk)
        w = sum(i.width for i in chunk) + 14 * (len(chunk) - 1)
        row = Image.new("RGB", (w, h), V.SHEET_BG)
        x = 0
        for im in chunk:
            row.paste(im, (x, h - im.height))
            x += im.width + 14
        parts.append(("" if k == 0 else "(cont.)", row))
    V.page(f"{TITLE} at their real sizes", f"All at the same scale ({ppb} pixels a block), next to a player.",
           parts, os.path.join(PREVIEWS, "lineup.png"), accent=ACCENT)


def index_page(entries):
    """index.html: every preview on one page."""
    out = [f"<!doctype html><html><head><meta charset='utf-8'><title>{html.escape(TITLE)}</title>",
           "<style>body{background:#121510;color:#e6ecd8;font-family:sans-serif;margin:16px}"
           "h1{color:#b0de5c}h2{color:#c8e890;margin-top:32px}h3{color:#9fc070}img{max-width:100%;"
           "border:1px solid #2c3522}p{color:#aeb6a0;max-width:1100px}</style></head><body>",
           f"<h1>{html.escape(TITLE)}</h1>",
           f"<p>{html.escape(INTRO)} In the game: <code>{html.escape(COMMAND)}</code>.</p>",
           "<p><a href='originals.png'>originals.png</a> &middot; <a href='lineup.png'>lineup.png</a></p>"]
    for group, (title, line) in GROUPS.items():
        out.append(f"<h2>{html.escape(title)}</h2><p>{html.escape(line)}</p>")
        for e in entries:
            if e.group != group:
                continue
            out.append(f"<h3>No. {html.escape(e.label)}: {html.escape(e.name)}, {html.escape(e.title)} "
                       f"({html.escape(e.mood)})</h3><p>{html.escape(e.blurb)}</p>"
                       f"<img src='{preview_name(e)}.png' loading='lazy'>")
    out.append("</body></html>")
    with open(os.path.join(PREVIEWS, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out))


# ---------------------------------------------------------------- writing


def write_json(path, data):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, separators=(",", ":"))


def write_model(e, m, tex):
    pts = V.corners(m) / 16.0
    span = float(max(np.abs(pts[:, 0]).max(), np.abs(pts[:, 2]).max()) * 2.0 + 1.0)
    write_json(os.path.join(GEO, f"{e.id}.geo.json"),
               uvpack.to_json(m, (span, float(pts[:, 1].max() + 1.0), float(pts[:, 1].max() / 2.0))))
    Image.fromarray(tex["base"], "RGBA").save(os.path.join(TEX, f"{e.id}.png"))
    for key, suffix in TEX_KEYS:
        path = os.path.join(TEX, f"{e.id}{suffix}.png")
        if texture.has(tex, key):
            Image.fromarray(tex[key], "RGBA").save(path)
        elif os.path.exists(path):
            os.remove(path)


def remove_stale(folder, keep, suffixes):
    """Deletes generated files (not folders) in one of this tool's folders that belong to no current design."""
    if not os.path.isdir(folder):
        return
    allowed = {f"{i}{s}" for i in keep for s in suffixes}
    for name in os.listdir(folder):
        path = os.path.join(folder, name)
        if os.path.isfile(path) and name not in allowed:
            os.remove(path)
            print(f"  removed stale {os.path.relpath(path, ROOT)}")


def preview_name(e):
    return f"{e.label}_{e.id}"


JAVA_HEADER = """package com.reg21meme.dross.boss.trickster;

import java.util.List;

/**
 * The trickster candidates: frozen models of Blightwood's coming trickster, a thing that hides in its dead fields and
 * among copies of itself (November 26, 2026), shown side by side by {@code /dross showcase boss_designs trickster}
 * (the looks only: they don't move, fight or make a sound), in groups ({@link #GROUPS}): round 2, the boss (the Empty
 * Coat and its versions) and the regular mobs the user kept.
 * <p>
 * <b>Generated by {@code tools/trickster/build.py}; don't edit by hand.</b> {@code number} is unique, {@code label} is
 * what the sign says, {@code title} its title in the Plague Necromancer's court, {@code group} which group it's in,
 * {@code blurb} its idea in a few sentences (shown in the chat). Sizes are measured from the models, in blocks: the
 * hitbox ({@code width} x {@code height}), how far the model reaches in front of its feet ({@code front}), behind them
 * ({@code back}), to its own left and right ({@code left}, {@code right}) and up ({@code top}); and which of its textures
 * exist ({@code <id>_glow.png}, {@code <id>_clear.png} (see-through: glass, slime), {@code <id>_clearglow.png}).
 */
public final class TricksterDesigns
{
    /** One candidate. */
    public record Design(int number, String label, String id, String name, String title, String mood, String group,
                         String blurb, float width, float height, float front, float back, float left, float right,
                         float top, float shadow, boolean hasGlow, boolean hasClear, boolean hasClearGlow)
    {
        /** How far the model reaches from its feet in any direction across the ground (blocks). */
        public float reach()
        {
            return Math.max(Math.max(this.front, this.back), Math.max(this.left, this.right));
        }
    }

    /** The groups, in gallery order: their ids and the titles on their signs. */
    public static final List<String> GROUPS = List.of(%GROUP_IDS%);
    public static final List<String> GROUP_TITLES = List.of(%GROUP_TITLES%);

"""

JAVA_FOOTER = """
    /** The title on a group's signs ("Scarecrows"). */
    public static String groupTitle(String group)
    {
        int i = GROUPS.indexOf(group);
        return i < 0 ? group : GROUP_TITLES.get(i);
    }

    /** The candidate with this number (the first one if there's none). */
    public static Design byNumber(int number)
    {
        for (Design design : ALL)
        {
            if (design.number() == number)
            {
                return design;
            }
        }
        return ALL.get(0);
    }

    private TricksterDesigns() {}
}
"""


def _f(x):
    return f"{x:.2f}F"


def _s(text):
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def java_entry(e, size):
    nl = "\n                    "
    return (f"            new Design({e.number}, {_s(e.label)}, {_s(e.id)}, {_s(e.name)}, {_s(e.title)}, "
            f"{_s(e.mood)}, {_s(e.group)},{nl}{_s(e.blurb)},{nl}{_f(size['width'])}, {_f(size['height'])}, "
            f"{_f(size['front'])}, {_f(size['back'])}, {_f(size['left'])}, {_f(size['right'])}, {_f(size['top'])}, "
            f"{_f(size['shadow'])}, {str(size['glow']).lower()}, {str(size['ice']).lower()}, "
            f"{str(size['iceglow']).lower()})")


def write_java(all_built):
    os.makedirs(JAVA, exist_ok=True)
    header = (JAVA_HEADER.replace("%GROUP_IDS%", ", ".join(_s(g) for g in GROUPS))
              .replace("%GROUP_TITLES%", ", ".join(_s(t) for t, _l in GROUPS.values())))
    with open(os.path.join(JAVA, "TricksterDesigns.java"), "w", encoding="utf-8", newline="\n") as f:
        f.write(header)
        rows = [java_entry(e, b[2]) for e, b in all_built]
        f.write("    /** Every candidate, in gallery order. */\n")
        f.write("    public static final List<Design> ALL = List.of(\n")
        f.write(",\n".join(rows) + "\n    );\n")
        f.write(JAVA_FOOTER)


def pick(tokens):
    """Which entries a list like ['1', '5'] names."""
    wanted = {t.upper() for t in tokens}
    return [e for e in designs(strict=False) if e.label.upper() in wanted]


def build_everything(only=None, previews_only=False):
    for folder in (GEO, TEX, ANIM, PREVIEWS):
        os.makedirs(folder, exist_ok=True)
    shapes.check_seg()
    all_built = []
    problems = []
    entries = pick(only) if only else designs()
    for e in entries:
        check_sign(e)
        print(f"No. {e.label}: {e.name} ({e.mood})")
        b = build_model(e)
        if e.problems:
            problems.append(e.label)
        m, tex, size = b
        if not previews_only:
            write_model(e, m, tex)
        sheet(e, b, os.path.join(PREVIEWS, preview_name(e) + ".png"))
        all_built.append((e, b))
    if not only:
        overview(all_built)
        lineup(all_built)
        index_page([e for e, _b in all_built])
        if not previews_only:
            remove_stale(PREVIEWS, [preview_name(e) for e, _b in all_built] + ["originals", "lineup", "index"],
                         (".png", ".html"))
            write_java(all_built)
            write_json(os.path.join(ANIM, "candidate.animation.json"), {"format_version": "1.8.0", "animations": {}})
            ids = [e.id for e, _b in all_built]
            remove_stale(GEO, ids, (".geo.json",))
            remove_stale(TEX, ids, SUFFIXES)
    if problems:
        print(f"PROBLEMS (floating pieces, flickering faces, pieces running through parts or swollen pieces) in: "
              f"{', '.join(problems)}")
    print("Done.")


def quick(out_dir, tokens):
    """Quick previews of some designs into a folder outside the project."""
    os.makedirs(out_dir, exist_ok=True)
    for e in pick(tokens):
        print(f"No. {e.label}: {e.name} ({e.mood})")
        b = build_model(e)
        sheet(e, b, os.path.join(out_dir, preview_name(e) + ".png"))


def board(out_dir, tokens):
    """One picture per design (into a folder outside the project): front, three-quarter, back three-quarter, night."""
    os.makedirs(out_dir, exist_ok=True)
    for e in pick(tokens):
        check_sign(e)
        b = build_model(e)
        m, tex, size = b
        scale = fit_scale(m, target=300.0)
        ims = [V.label(V.draw(m, tex, yaw=yaw, elevation=el, scale=scale, background=bg, world_light=wl), t, 15)
               for t, yaw, el, bg, wl in (("Front", 0.0, 8.0, FIELD_BG, 1.0),
                                          ("Three-quarter", 35.0, 14.0, FIELD_BG, 1.0),
                                          ("Back three-quarter", -145.0, 16.0, FIELD_BG, 1.0),
                                          ("Night", 35.0, 14.0, NIGHT_BG, V.NIGHT_LIGHT))]
        V.page(f"No. {e.label} {e.name}", f"{e.title}; {e.mood} ({size['top']:.1f} tall, {size['x']:.1f} x "
               f"{size['z']:.1f})", [("", V.grid(ims, 4))], os.path.join(out_dir, f"board_{e.label}.png"),
               accent=ACCENT)


def main(argv):
    if argv and argv[0] == "--quick":
        quick(argv[1], argv[2:])
    elif argv and argv[0] == "--board":
        board(argv[1], argv[2:])
    elif argv and argv[0] == "--only":
        build_everything(only=argv[1:])
    elif argv and argv[0] == "--previews-only":
        build_everything(previews_only=True)
    else:
        build_everything()


if __name__ == "__main__":
    main(sys.argv[1:])
