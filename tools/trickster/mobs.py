"""
Builds the Lord of the Flock (the Blightwood trickster boss, tools/trickster/BOSS_PLAN.md): the gallery's Coat of Crows
with a face (5G1 unless --face says another) on its skeleton (trickmobs/rig.py), its textures, every one of its 16
animations (trickmobs/a_*.py on the kit trickmobs/tkit.py; how to add one: trickmobs/ANIMATING.md), the audit of them
(trickmobs/audit.py), the rotten gourd it throws, the generated Java table and the previews.

  python tools/trickster/mobs.py                       everything, with a GIF of every animation (minutes)
  python tools/trickster/mobs.py --no-gif              without the GIFs (the filmstrips only)
  python tools/trickster/mobs.py --face 5G3            with another face (5G1 ... 5G7)
  python tools/trickster/mobs.py --gif idle,wake       GIFs of just these
  python tools/trickster/mobs.py --no-audit            skip the audit (quicker while trying things)

Writes:
  src/main/resources/assets/dross/geo/entity/trickmob/trickster.geo.json           the boss
  src/main/resources/assets/dross/textures/entity/trickmob/trickster.png           (+ _glow, _clear, _clearglow)
                                                                                   (+ his other looks: looks.py)
  src/main/resources/assets/dross/animations/entity/trickmob/trickster.animation.json   animation.trickster.<name>
  src/main/resources/assets/dross/geo/entity/trickmob/rot_gourd.geo.json           the thrown gourd (bone "gourd",
  src/main/resources/assets/dross/textures/entity/trickmob/rot_gourd.png            its middle; bottom on y 0)
  src/main/java/com/reg21meme/dross/boss/trickster/TricksterAnims.java             (generated)
  boss-previews/blightwood/trickster/animations/   a filmstrip of every animation, a GIF of each, index.html

Needs numpy, scipy and Pillow. Never runs Gradle.
"""
import json
import os
import sys
import time

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
for _p in ("golems", "rimefall", "fire", "blight", "knights"):
    sys.path.insert(0, os.path.join(ROOT, "tools", _p))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

from kit import anims as KA  # noqa: E402
from kit.previews import font  # noqa: E402
from rimekit import mobkit, texture, uvpack, view as V, zfight  # noqa: E402

from trickmobs import a_arm, a_cast, a_corn, a_death, a_field, a_laugh, a_melee, a_move, a_post, a_scythe  # noqa: E402
from trickmobs import a_crowline, a_torrent, audit, post as PO, rig as R, scythe as SC, tkit  # noqa: E402

ASSETS = os.path.join(ROOT, "src", "main", "resources", "assets", "dross")
GEO = os.path.join(ASSETS, "geo", "entity", "trickmob")
TEX = os.path.join(ASSETS, "textures", "entity", "trickmob")
ANIM = os.path.join(ASSETS, "animations", "entity", "trickmob")
JAVA = os.path.join(ROOT, "src", "main", "java", "com", "reg21meme", "dross", "boss", "trickster", "TricksterAnims.java")
PREVIEWS = os.path.join(ROOT, "boss-previews", "blightwood", "trickster", "animations")
CROW_TABLE = os.path.join(HERE, "trickmobs", "plague_crow.json")
MODEL = "trickster"
TEX_KEYS = (("glow", "_glow"), ("ice", "_clear"), ("iceglow", "_clearglow"))
ORDER = ("dormant", "wake", "idle", "glide", "dash", "swipe", "swipe3", "send_crows", "lob", "laugh_whisper",
         "laugh_rising", "laugh_manic", "arm", "sink", "rise", "rest", "hurt", "pop", "death",
         # (round 2's new moves)
         "throw_scythe", "catch_scythe", "raise_corn", "stalk", "stalk_out", "burst_out", "posted", "spring", "lob3",
         "torrent", "crow_line",
         # (round 4: stage 2's pair of bombs)
         "lob2")
# (a_move first: the others start from its loops; a_field before a_corn: burst_out starts from sink's end)
MODULES = (a_move, a_arm, a_field, a_melee, a_cast, a_laugh, a_death, a_post, a_scythe, a_corn, a_torrent, a_crowline)
VIEW = (32.0, 10.0)
DENSITY = 2.0               # texels a unit: the Plague Crow mob's, so the perched crows look exactly like it
GIF_STEP = 0.05
GIF_PIXELS = 420.0
STRIP_PIXELS = 170.0
ACCENT = (176, 222, 92)

# The Plague Crow's animations as the contract has them (BOSS_PLAN.md), if the crow agent's table isn't there yet
CROW_FALLBACK = [("idle", 3.0, True, False, {}), ("hop", 0.5, True, False, {}), ("takeoff", 0.6, False, False, {}),
                 ("fly", 0.45, True, False, {}), ("glide", 1.2, True, False, {}),
                 ("peck", 0.45, False, False, {"hit": 0.25}), ("land", 0.46, False, False, {})]


def write_json(path, data, compact=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        if compact:
            json.dump(data, f, separators=(",", ":"))
        else:
            json.dump(data, f, indent=1)
            f.write("\n")


def save_textures(tex, name):
    os.makedirs(TEX, exist_ok=True)
    Image.fromarray(tex["base"], "RGBA").save(os.path.join(TEX, f"{name}.png"))
    for key, suffix in TEX_KEYS:
        path = os.path.join(TEX, f"{name}{suffix}.png")
        if texture.has(tex, key):
            Image.fromarray(tex[key], "RGBA").save(path)
        elif os.path.exists(path):
            os.remove(path)


def finish_model(m, mats, density=1.0):
    """The flicker fix, the per-face UVs (faces nobody sees dropped) and the textures."""
    grown, left = zfight.fix(m)
    boxes = len(m.cubes())
    dropped, removed = uvpack.optimize(m, lambda c: getattr(mats[c.mat], "opaque", False), animated=True,
                                       density=density)
    tex = R.bake_textures(m, mats)
    return tex, dict(boxes=boxes, dropped=dropped, removed=removed, grown=grown, left=left)


def build_model(face):
    m, rig = R.build(face)
    mats = R.materials(rig)
    missing = sorted({c.mat for c in m.cubes()} - set(mats))
    if missing:
        raise SystemExit(f"no material for {missing}")
    tex, info = finish_model(m, mats, density=DENSITY)
    pts = V.corners(m) / 16.0
    print(f"  {MODEL} (face {face}): {len(m.bones)} bones, {info['boxes']} boxes ({info['removed']} hidden ones "
          f"dropped, {info['dropped']} hidden faces), texture {m.tex_w}x{m.tex_h}; {np.ptp(pts[:, 0]):.1f} wide x "
          f"{np.ptp(pts[:, 2]):.1f} deep x {pts[:, 1].max():.1f} tall (blocks)"
          + (f"; {info['left']} z-fighting pairs LEFT" if info["left"] else ""))
    for n in rig.notes:
        print(f"  note: {n}")
    return m, rig, tex


def record_all(rig):
    tkit.STATES.clear()
    anims = {}
    for mod in MODULES:
        t0 = time.time()
        got = mod.animations(rig)
        anims.update(got)
        print(f"  {mod.__name__.split('.')[-1]}: {', '.join(got)} ({time.time() - t0:.1f} s)")
    missing = [n for n in ORDER if n not in anims]
    if missing:
        raise SystemExit(f"animations missing: {missing}")
    return {n: anims[n] for n in ORDER}


# ---------------------------------------------------------------- the Java table


def crow_table():
    """The Plague Crow's animations: from the crow agent's plague_crow.json, else the contract's."""
    if os.path.exists(CROW_TABLE):
        try:
            data = json.load(open(CROW_TABLE, encoding="utf-8"))
            out = []
            items = data["anims"].items() if isinstance(data["anims"], dict) else                 [(a["name"], a) for a in data["anims"]]
            for name, a in items:
                out.append((name, float(a["seconds"]), bool(a["loop"]), bool(a.get("holdLast", False)),
                            {k: float(v) for k, v in a.get("cues", {}).items()}))
            return out, data.get("model", "plague_crow")
        except (KeyError, ValueError, TypeError) as err:
            print(f"  note: {CROW_TABLE} doesn't read ({err}): the crow's animations as the contract has them")
    return CROW_FALLBACK, "plague_crow"


def _f(x):
    return f"{x:.3f}F"


def _anim_java(const, name, a_len, loop, hold, cues):
    cue = ", ".join(f'"{k}", {_f(v)}' for k, v in cues.items())
    mp = f"Map.of({cue})" if len(cues) <= 10 else "Map.ofEntries(" + ", ".join(
        f'Map.entry("{k}", {_f(v)})' for k, v in cues.items()) + ")"
    return (f"    public static final Anim {const} = new Anim(\"{name}\", {_f(a_len)}, {str(loop).lower()}, "
            f"{str(hold).lower()}, {mp});\n")


def cues_of(a):
    return {k: float(v) for k, v in a.meta.items() if isinstance(v, (int, float)) and not isinstance(v, bool)}


def gourd_release(m, anims):
    """Where the gourd's middle is at the lob's release (blocks, the model's frame)."""
    a = anims["lob"]
    t = float(a.meta.get("release", 1.25))
    pose = a.sample(t)
    pose = dict(pose)
    pose["gourd"] = (pose.get("gourd", ((0, 0, 0),))[0], (0.0, 0.0, 0.0), (1.0, 1.0, 1.0))
    p = tkit.point(m, pose, "gourd", R.gourd_spot())
    return p / 16.0


def _unscaled(pose, bones):
    """A sampled pose with these bones' scales put back to 1 (the scythe after its throw, the gourds)."""
    pose = dict(pose)
    for b in bones:
        if b in pose:
            pose[b] = (pose[b][0], pose[b][1], (1.0, 1.0, 1.0))
    return pose


def round2_points(m, rig, anims):
    """Round 2's generated points (blocks, the model's frame as GOURD_RELEASE): (doc, constant, value)."""
    out = []
    a = anims["throw_scythe"]
    pose = _unscaled(a.sample(float(a.meta["throw"])), ["scythe"])
    out.append(("Where the scythe's middle is at the throw's {@code throw} moment (blocks, the same frame).",
                "SCYTHE_THROW_AT", tuple(SC.mid_point(rig, pose) / 16.0)))
    pose = anims["idle"].sample(0.0)
    out.append(("Where the floating scythe's middle is in idle (its first pose), where a thrown one comes back to.",
                "SCYTHE_FLOAT_AT", tuple(SC.mid_point(rig, pose) / 16.0)))
    a = anims["lob3"]
    pose = _unscaled(a.sample(float(a.meta["release"])), ["gourd", "gourd_1", "gourd_2"])
    mids = [tkit.point(m, pose, g, c) for g, c in zip(("gourd", "gourd_1", "gourd_2"), R.gourd_cluster())]
    out.append(("Where the three gourds' middle is at lob3's {@code release} (blocks, the same frame).",
                "LOB3_RELEASE", tuple(np.mean(mids, axis=0) / 16.0)))
    a = anims["lob2"]
    pose = _unscaled(a.sample(float(a.meta["release"])), ["gourd", "gourd_1"])
    mids = [tkit.point(m, pose, g, c) for g, c in zip(("gourd", "gourd_1"), R.gourd_cluster()[:2])]
    out.append(("Where the two gourds' middle is at lob2's {@code release} (blocks, the same frame).",
                "LOB2_RELEASE", tuple(np.mean(mids, axis=0) / 16.0)))
    out.append(("Where the crows pour out of the open coat: its dark inside's middle at the torrent's {@code pour}.",
                "TORRENT_FROM", tuple(a_torrent.torrent_from(rig, anims["torrent"]))))
    out.append(("Where the crow line's crows come out of him: his right cuff's mouth at crow_line's {@code launch} "
                "(blocks, the same frame).", "CROW_LINE_FROM", tuple(a_crowline.crow_line_from(rig, anims["crow_line"]))))
    pb = PO.blocks()
    lo, hi = pb["POST_CROSSBAR_Y"] - 0.5, pb["POST_CROSSBAR_Y"] + 0.5
    out.append(("The post he hangs on in posted and dormant (trickmobs/post.py: a column of stripped dark oak logs "
                "behind him, a dark oak fence on top, and a crossbar of three dark oak fences in the row of blocks in "
                f"front of it): its fence blocks' middle over his ground (they fill {lo:.0f} to {hi:.0f} blocks over "
                "it).", "POST_CROSSBAR_Y", float(pb["POST_CROSSBAR_Y"])))
    out.append(("How far behind his middle the post's logs stand (their middle).", "POST_BEHIND",
                float(pb["POST_BEHIND"])))
    out.append(("How far behind his middle the crossbar's fences stand (their middle: the row of blocks in front of "
                "the logs).", "POST_BAR_BEHIND", float(pb["POST_BAR_BEHIND"])))
    out.append(("Fence blocks of the crossbar each side of its middle one.", "POST_HALF", float(pb["POST_HALF"])))
    out.append(("The post's logs' top over his ground (a dark oak fence on top of them).", "POST_TOP_Y",
                float(pb["POST_TOP_Y"])))
    return out


def write_java(m, rig, anims):
    crows, crow_model = crow_table()
    perches = [np.asarray(c.feet) / 16.0 for c in rig.crows]
    g = gourd_release(m, anims)
    lines = ["package com.reg21meme.dross.boss.trickster;\n\nimport java.util.Map;\n\n",
             "/**\n * The Lord of the Flock's animations ({@code animation.trickster.<name>} in\n",
             " * {@code animations/entity/trickmob/trickster.animation.json}) and the Plague Crow's\n",
             " * ({@code animation.plague_crow.<name>}): how long each one is, whether it loops or holds its last pose, and\n",
             " * the moments the game acts on (seconds from its start). Also the perched crows' bones and perches and the\n",
             " * gourd's release point. tools/trickster/BOSS_PLAN.md is the contract.\n * <p>\n",
             " * <b>Generated by {@code tools/trickster/mobs.py}; don't edit by hand.</b>\n */\n",
             "public final class TricksterAnims\n{\n",
             "    public record Anim(String name, float seconds, boolean loop, boolean holdLast, Map<String, Float> cues)\n",
             "    {\n        public int ticks()\n        {\n            return Math.round(this.seconds * 20.0F);\n        }\n\n",
             "        public float cue(String key)\n        {\n            return this.cues.getOrDefault(key, 0.0F);\n        }\n\n",
             "        public int cueTick(String key)\n        {\n            return Math.round(this.cue(key) * 20.0F);\n        }\n    }\n\n",
             f"    /** geo/entity/trickmob/{MODEL}.geo.json */\n",
             f"    public static final String MODEL = \"{MODEL}\";\n",
             f"    /** The perched crows' bones: crow_0 .. crow_{len(perches) - 1} (each one's root, at its feet). */\n",
             f"    public static final int CROWS = {len(perches)};\n",
             "    /**\n     * Where each perched crow's feet are at rest, in blocks in the model's frame (x its own left, y up, z its back;\n",
             "     * the front is -z), so the server can launch a crow from its perch and land one back on it.\n     */\n",
             "    public static final float[][] CROW_PERCHES = {\n"]
    lines += [f"            {{{_f(p[0])}, {_f(p[1])}, {_f(p[2])}}},\n" for p in perches]
    lines.append("    };\n")
    lines.append("    /** Where the gourd's middle is at the lob's release (blocks, the same frame). */\n")
    lines.append(f"    public static final float[] GOURD_RELEASE = {{{_f(g[0])}, {_f(g[1])}, {_f(g[2])}}};\n")
    pa = anims["arm"].meta.get("puff_at", (0.0, 0.0, 0.0)) if "arm" in anims else (0.0, 0.0, 0.0)
    lines.append("    /** Where the scythe appears in its puff of green smoke in the opening's arm (blocks, the same frame). */\n")
    lines.append(f"    public static final float[] PUFF_AT = {{{_f(pa[0])}, {_f(pa[1])}, {_f(pa[2])}}};\n")
    for doc, const, v in round2_points(m, rig, anims):
        lines.append(f"    /** {doc} */\n")
        if isinstance(v, float):
            lines.append(f"    public static final float {const} = {_f(v)};\n")
        else:
            lines.append(f"    public static final float[] {const} = {{{_f(v[0])}, {_f(v[1])}, {_f(v[2])}}};\n")
    lines.append("\n")
    for name in ORDER:
        a = anims[name]
        lines.append(_anim_java(name.upper(), name, a.length, a.loop is True, name == "death", cues_of(a)))
    lines.append("\n    /** The boss's animations by name. */\n    public static final Map<String, Anim> BY_NAME = Map.ofEntries(\n")
    lines.append(",\n".join(f"            Map.entry(\"{n}\", {n.upper()})" for n in ORDER) + ");\n\n")
    lines.append(f"    /** geo/entity/trickmob/{crow_model}.geo.json */\n")
    lines.append(f"    public static final String CROW_MODEL = \"{crow_model}\";\n")
    for name, sec, loop, hold, cues in crows:
        lines.append(_anim_java("CROW_" + name.upper(), name, sec, loop, hold, cues))
    lines.append("\n    private TricksterAnims()\n    {\n    }\n}\n")
    os.makedirs(os.path.dirname(JAVA), exist_ok=True)
    with open(JAVA, "w", encoding="utf-8", newline="\n") as f:
        f.write("".join(lines))


# ---------------------------------------------------------------- previews


def fit(m, pixels, anims=None):
    pts = V.corners(m)
    size = float(max(np.ptp(pts[:, 0]), np.ptp(pts[:, 1]), np.ptp(pts[:, 2])))
    return max(0.25, min(4.0, pixels / max(size, 1.0)))


def strip_row(m, tex, a, n=8):
    yaw, el = VIEW
    return mobkit.strip(m, tex, a, n=n, yaw=yaw, el=el, scale=fit(m, STRIP_PIXELS))


_POST = []


def post_layer():
    """The scarecrow post (trickmobs/post.py) as an extra model for the previews, built once."""
    from trickmobs import post as PO
    if not _POST:
        pm = PO.model()
        ptex, _info = finish_model(pm, PO.materials(), density=DENSITY)
        _POST.append((pm, ptex))
    return _POST[0]


def gif(m, tex, a, path):
    yaw, el = VIEW
    if not a.meta.get("post"):
        old = mobkit.GIF_STEP
        mobkit.GIF_STEP = GIF_STEP
        try:
            mobkit.gif(m, tex, a, path, yaw=yaw, el=el, scale=fit(m, GIF_PIXELS))
        finally:
            mobkit.GIF_STEP = old
        return
    # (the animations he hangs on his post in: the post drawn with him)
    pm, ptex = post_layer()
    times = np.arange(0.0, a.length - 1e-6 if a.loop is True else a.length + 1e-6, GIF_STEP)
    poses = [a.sample(float(t)) for t in times]
    b = np.array([V.window(m, yaw, el, pose=p, figure=True, extra=[pm]) for p in poses])
    bounds = (b[:, 0].min(), b[:, 1].min(), b[:, 2].max(), b[:, 3].max())
    frames = [V.draw(m, tex, yaw=yaw, elevation=el, scale=fit(m, GIF_PIXELS), bounds=bounds, pose=p, figure=True,
                     extra=[(pm, ptex)]) for p in poses]
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=int(GIF_STEP * 1000), loop=0,
                   optimize=True)


INDEX_STYLE = ("body{background:#121510;color:#e6ecd8;font-family:Segoe UI,Arial,sans-serif;margin:20px}"
               "h1{color:#b0de5c}h2{color:#c8e890;margin-top:28px}p{color:#aeb6a0;max-width:1000px}"
               ".grid{display:flex;flex-wrap:wrap;gap:14px}figure{margin:0;background:#1e231a;padding:8px;"
               "border-radius:6px}figcaption{font-size:14px;margin-top:4px;max-width:440px}img{display:block}"
               "code{color:#dfe8c8}")

DESCRIBE = {
    "dormant": "hanging like an ordinary scarecrow on his post (drawn here), his sleeves over its crossbar, face "
               "dark, rags stirring, crows preening",
    "wake": "a twitch, the head snaps up and the face lights, a cackle, a shudder down the coat, the crows burst up "
            "and resettle, the sleeves swing into guard, it lifts off into its hover",
    "idle": "hovering: a slow bob and sway, everything that hangs following on springs, each crow alive",
    "glide": "leaning into the glide, sleeves trailing, skirt and tails streaming",
    "dash": "the lunge: leaning hard, sleeves swept back, the coat whipping",
    "hurt": "a sharp flinch and back to its hover",
    "laugh_whisper": "laugh.v4 in time: hunched, tittering nine giggles behind his sleeve, a gasp, then the scream "
                     "tears out of him, head thrown back, sleeves flung up, the coat shaking",
    "laugh_rising": "laugh.v1 in time: tittering, eight harsh HAs rearing him back, the long trill with a sleeve at "
                    "his middle, then doubled over wheezing and straightening on the last creak",
    "laugh_manic": "laugh.v3 in time: stuttering bursts, the head snapping to a new crazed tilt each burst, the "
                   "sleeves flung wide at split, the shaking eeeee, three hee's doubling him over, the wheeze in",
    "throw_scythe": "snatches the floating scythe, winds it back over his right shoulder and flings it (gone from "
                    "him at throw), following through without it",
    "catch_scythe": "the scythe whirls in flat into his raised sleeve, he twirls it once and lets it float",
    "raise_corn": "bowed low, his sleeves spread over the ground, then swept up over his head as the corn bursts up, "
                  "grinning",
    "stalk": "under the corn: his glide sunk out of sight, only his hat's crown over the corn line, cutting along "
             "like a fin",
    "stalk_out": "bursting up out of the corn, unscrewing a turn, the scythe brandished, landing ready to swipe",
    "burst_out": "out of the ground from the sink's end, fast and hard, landing ready to swipe",
    "posted": "hanging on a post of the Scarecrow Posts (drawn here), awake: eyes lit, a sly grin, a slow sway",
    "spring": "tears free of the post with a shriek and drops forward into his hover",
    "lob3": "sweeps his bandolier and plucks all three gourds, winds up and flings them in a fan",
    "lob2": "plucks two gourds off his bandolier one after the other (the third stays on it), winds up and flings "
            "the pair",
    "torrent": "grips his lapels and rips his coat open, leaning in, shaking as the crows pour out of him, then "
               "hauls it shut",
    "crow_line": "draws his free sleeve back across his chest as he coils, whips it out to point at his prey and holds "
                 "it, shaking, as the line of crows pours out of the cuff, then lowers it",
}


def write_index(anims, done_gifs):
    parts = [f"<!doctype html><meta charset='utf-8'><title>Lord of the Flock: animations</title>"
             f"<style>{INDEX_STYLE}</style>", "<h1>Lord of the Flock: animations</h1>",
             "<p>Each GIF plays one animation on the spot (in the game it moves along as it glides and dashes), 20 "
             "frames a second, sampled from the keyframes the game reads. The dark figure is a player, for size. "
             "Made by tools/trickster/mobs.py; the contract is tools/trickster/BOSS_PLAN.md. "
             "<a href='trickster_animations.png'>every animation as a filmstrip</a>; "
             "<a href='laughs.html'>his three laughs played with their sounds</a>.</p>", "<div class='grid'>"]
    for name in ORDER:
        a = anims[name]
        ph = getattr(a, "placeholder", False)
        cap = f"<b>{name}</b> ({a.length:.2f} s{', loops' if a.loop is True else ''})"
        cues = cues_of(a)
        if cues:
            cap += " &middot; " + ", ".join(f"{k} {v:.2f}" for k, v in cues.items() if not k.startswith("crow_"))
        cap += "<br>" + ("placeholder: idle's pose held (not animated yet)" if ph else DESCRIBE.get(name, ""))
        img = f"<img src='{MODEL}_{name}.gif'>" if name in done_gifs or os.path.exists(
            os.path.join(PREVIEWS, f"{MODEL}_{name}.gif")) else "<p>(no GIF yet)</p>"
        parts.append(f"<figure>{img}<figcaption>{cap}</figcaption></figure>")
    parts.append("</div>")
    with open(os.path.join(PREVIEWS, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(parts) + "\n")


# ---------------------------------------------------------------- main


def main(argv):
    face = R.DEFAULT_FACE
    gifs = None
    do_audit = "--no-audit" not in argv
    if "--face" in argv:
        face = argv[argv.index("--face") + 1]
    if "--gif" in argv:
        gifs = set(argv[argv.index("--gif") + 1].split(","))
    no_gif = "--no-gif" in argv
    print(f"Lord of the Flock (face {face})")
    m, rig, tex = build_model(face)
    anims = record_all(rig)
    for mod in MODULES:
        if getattr(mod, "PLACEHOLDER", False):
            for n in mod.NAMES:
                anims[n].placeholder = True
    for name, a in anims.items():
        extra = "".join(f", {k} {v:.2f}" for k, v in cues_of(a).items() if not k.startswith("crow_"))
        keys = sum(len(v) for ch in a.tracks.values() for v in ch.values())
        print(f"  {name}: {a.length:.2f} s{' loop' if a.loop is True else ''}{extra} ({keys} keys)"
              + (" PLACEHOLDER" if getattr(a, "placeholder", False) else ""))
    # the game's files
    pts = V.corners(m) / 16.0
    span = float(max(np.abs(pts[:, 0]).max(), np.abs(pts[:, 2]).max()) * 2.0 + 2.0)
    write_json(os.path.join(GEO, f"{MODEL}.geo.json"),
               uvpack.to_json(m, (span, float(pts[:, 1].max() + 2.0), float(pts[:, 1].max() / 2.0))))
    save_textures(tex, MODEL)
    gm = R.gourd_model()
    gtex, _gi = finish_model(gm, R.gourd_materials(), density=DENSITY)
    write_json(os.path.join(GEO, "rot_gourd.geo.json"), uvpack.to_json(gm, (1.0, 1.0, 0.25)))
    save_textures(gtex, "rot_gourd")
    # the thrown scythe's own model (dross:trickster_scythe): pivoted at its middle, lying flat
    sm = SC.model()
    stex, _si = finish_model(sm, SC.materials(), density=DENSITY)
    sp = V.corners(sm) / 16.0
    write_json(os.path.join(GEO, "trickster_scythe.geo.json"),
               uvpack.to_json(sm, (float(np.abs(sp[:, [0, 2]]).max() * 2.0 + 1.0), float(np.ptp(sp[:, 1]) + 1.0),
                                   0.0)))
    save_textures(stex, "trickster_scythe")
    import looks  # (his other looks, asleep or dead and stage 3's red, made from the textures just written)
    looks.write()
    write_json(os.path.join(ANIM, f"{MODEL}.animation.json"), KA.to_json(anims, prefix=f"animation.{MODEL}."),
               compact=True)
    size = os.path.getsize(os.path.join(ANIM, f"{MODEL}.animation.json"))
    print(f"  {MODEL}.animation.json: {size / 1024:.0f} KB")
    write_java(m, rig, anims)
    # the audit
    ok = True
    if do_audit:
        t0 = time.time()
        lines = audit.audit(m, rig, anims)
        print(f"  audit ({time.time() - t0:.0f} s): " + ("clear" if not lines else f"{len(lines)} found"))
        for ln in lines:
            print("    " + ln)
        ok = not lines
    # previews
    os.makedirs(PREVIEWS, exist_ok=True)
    rows = []
    for name in ORDER:
        a = anims[name]
        rows.append((f"{name} ({a.length:.2f} s{', loops' if a.loop is True else ''})", strip_row(m, tex, a)))
    V.page("Lord of the Flock: animations", "Every animation in eight pictures across it (the glide and dash on the "
           "spot). Placeholders hold idle's pose until they're animated.", rows,
           os.path.join(PREVIEWS, f"{MODEL}_animations.png"), accent=ACCENT)
    done = set()
    if not no_gif:
        for name in ORDER:
            if gifs is not None and name not in gifs:
                continue
            t0 = time.time()
            gif(m, tex, anims[name], os.path.join(PREVIEWS, f"{MODEL}_{name}.gif"))
            done.add(name)
            print(f"  {name}.gif ({time.time() - t0:.0f} s)")
    write_index(anims, done)
    print("Done." if ok else "Done, with things to look at in the audit.")


if __name__ == "__main__":
    main(sys.argv[1:])
