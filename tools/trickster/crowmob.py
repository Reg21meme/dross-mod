"""
Builds the Plague Crow (`dross:plague_crow`, BOSS_PLAN.md): the Lord of the Flock's crow as a mob of its own, the very
crow that perches on his coat (trickkit/crowkit.py: the look and the skeleton; trickmobs/plague_crow.py: the rig's
channels and the animations). The user, November 28, 2026: "the same size as the Plague Rat ... an amazing model design
and animation", "the crows on him the same size"; and of every animation: "pristine ... smooth as hell".

    python tools/trickster/crowmob.py              everything: the game's files, the timing table, the previews
    python tools/trickster/crowmob.py --no-gif     without the animated GIFs (much quicker)
    python tools/trickster/crowmob.py --check      only the checks (nothing written)

It writes:
  src/main/resources/assets/dross/geo/entity/trickmob/plague_crow.geo.json           the model (per-face UVs)
  src/main/resources/assets/dross/textures/entity/trickmob/plague_crow.png           its texture (+ _glow: its eyes)
  src/main/resources/assets/dross/textures/entity/trickmob/plague_crow_blight.png    Blightwood's crow: the same but its
                                                                                      oily green eyes (+ _glow)
  src/main/resources/assets/dross/animations/entity/trickmob/plague_crow.animation.json   animation.plague_crow.<name>
  tools/trickster/trickmobs/plague_crow.json      each animation's seconds, loop, holdLast and cues (the boss's
                                                  generator, mobs.py, writes them into TricksterAnims.java)
  boss-previews/blightwood/trickster/crow/        a turnaround board, a GIF and a filmstrip per animation, index.html

Every build checks: nothing of the crow floating free, no faces in one plane (flicker), nothing swollen, nothing
running clean through anything; in every frame of every animation nothing passing through anything (a wing through the
body, the head or the other wing, the beak through the chest, a leg through the tail or the other leg), nothing under
the floor while it stands (the flying ones are held off it); no snaps (a frame whose turning speed leaps far above its
neighbours'); every loop joining its start. Needs numpy, scipy and Pillow.
"""
import html
import json
import math
import os
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
for sub in ("golems", "rimefall", "fire", "blight", "knights"):
    sys.path.insert(0, os.path.join(ROOT, "tools", sub))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

from kit import geo  # noqa: E402
from kit.anims import Animation, Pose, to_json  # noqa: E402
from knightkit import kanims  # noqa: E402
from rimekit import connect, mobkit, shapes, texture, uvpack, view as V, zfight  # noqa: E402
from trickkit import clip, crowkit as C  # noqa: E402
from trickmobs import plague_crow as PC  # noqa: E402

MODEL = "plague_crow"
ASSETS = os.path.join(ROOT, "src", "main", "resources", "assets", "dross")
GEO = os.path.join(ASSETS, "geo", "entity", "trickmob")
TEX = os.path.join(ASSETS, "textures", "entity", "trickmob")
ANIM = os.path.join(ASSETS, "animations", "entity", "trickmob")
PREVIEWS = os.path.join(ROOT, "boss-previews", "blightwood", "trickster", "crow")
TABLE = os.path.join(HERE, "trickmobs", "plague_crow.json")
DENSITY = 2.0              # texels a unit (twice vanilla's: the sheen and the eye's glint need it at this size)
HITBOX = (0.5, 0.45)       # blocks (BOSS_PLAN.md)
BAKE = (0.05, 0.008, 0.004)
FLOOR_TOL = 0.05           # units a standing part may dip under the floor before it's lifted
GIF_FPS = 30
SNAP_SPEED = 900.0         # degrees a second: only a frame turning faster than this can be a snap...
SNAP_RATIO = 3.5           # ...and only if it turns this many times faster than the frames round it
BG = (64, 72, 60)


# ---------------------------------------------------------------- the model


def build_model(verbose=True):
    m = geo.Model(f"dross_{MODEL}")
    for name, pivot, parent in C.crow_bones("", (0.0, 0.0, 0.0), 0.0, None, rig="full"):
        m.bone(name, pivot, parent=parent)
    parts = shapes.Parts(m, {}, default="body")
    C.crow(parts, (0.0, 0.0, 0.0), 0.0, prefix="", rig="full")
    problems = []
    for mats_, centre, count in connect.floating(m):
        problems.append(f"{count} box(es) of {', '.join(mats_)} float free near ({centre[0]:.1f}, {centre[1]:.1f}, "
                        f"{centre[2]:.1f})")
    for a, b, p in clip.unintended(m):
        problems.append(f"{a} runs clean through {b} at ({p[0]:.1f}, {p[1]:.1f}, {p[2]:.1f})")
    grown, left = zfight.fix(m)
    if left:
        problems.append(f"{left} pairs of faces still share a plane (flicker)")
    for mat, size, infl in clip.swollen(m):
        problems.append(f"a {mat} box {size} swollen by {infl} (the flicker fix)")
    mats = C.materials()
    boxes = len(m.cubes())
    dropped, removed = uvpack.optimize(m, lambda c: getattr(mats[c.mat], "opaque", False), density=DENSITY,
                                       animated=True)
    tex = texture.bake(m, mats)
    if verbose:
        pts = V.corners(m)
        print(f"  {MODEL}: {len(m.bones)} bones, {boxes} boxes ({removed} hidden ones dropped, {dropped} hidden faces), "
              f"texture {m.tex_w}x{m.tex_h}; perched {np.ptp(pts[:, 0]):.1f} wide x {np.ptp(pts[:, 2]):.1f} long x "
              f"{pts[:, 1].max():.1f} tall (units)")
    return m, tex, problems


# ---------------------------------------------------------------- channels -> GeckoLib's bone angles


def _min_y(m, pose):
    mats = m.pose_matrices(pose)
    low = 1e9
    for c in m.cubes():
        M = mats[c.bone.name] @ c.cube_matrix()
        ox, oy, oz = c.origin
        w, h, d = c.size
        for dx in (0, w):
            for dy in (0, h):
                for dz in (0, d):
                    q = M @ np.append(geo.gecko((ox + dx, oy + dy, oz + dz)), 1.0)
                    low = min(low, q[1] * 16.0)
    return low


def frames_of(spec, rig):
    """[(t, Pose)] for a spec: its channels turned into each bone's angles (kept continuous)."""
    ts, arr = spec.channels()
    out = []
    for i, t in enumerate(ts):
        ch = {k: float(v[i]) for k, v in arr.items()}
        q, root_pos, body_pos = PC.pose_from(rig, ch)
        turns = C.bone_turns(q, rig="full")
        p = Pose()
        for name, A in turns.items():
            e = C.euler(A)
            p.get3(name)[0][:] = list(e)
        p.get3("root")[1][:] = list(root_pos)
        p.get3("body")[1][:] = list(body_pos)
        out.append((float(t), p))
    kanims.untangle(out)
    return out


def floor_fit(m, frames):
    """Lifts the whole crow (its root) wherever a part would dip under the floor, smoothly."""
    lows = np.array([_min_y(m, p.as_geo()) for _t, p in frames])
    need = np.maximum(0.0, -lows - FLOOR_TOL * 0.0)
    need[need < FLOOR_TOL] = 0.0
    if not need.any():
        return 0.0
    k = 3
    wide = np.array([need[max(0, i - k):i + k + 1].max() for i in range(len(need))])
    ker = np.exp(-0.5 * (np.arange(-k, k + 1) / 1.5) ** 2)
    ker /= ker.sum()
    pad = np.pad(wide, k, mode="edge")
    sm = np.convolve(pad, ker, mode="valid")
    lift = np.maximum(sm, need)
    for (t, p), dy in zip(frames, lift):
        p.get3("root")[1][1] += float(dy)
    return float(lift.max())


def record(spec, m, rig):
    frames = frames_of(spec, rig)
    lifted = 0.0 if spec.flying else floor_fit(m, frames)
    a = Animation(spec.name, spec.length, True if spec.loop else "hold_on_last_frame")
    for t, p in frames:
        a.add(t, p)
    if spec.loop:
        # the loop's end is its start (each angle written nearest the last frame's: no spin at the seam)
        t0, p0 = frames[0]
        _tl, pl = frames[-1]
        pe = Pose()
        for b, v in p0.items():
            pe.get3(b)[0][:] = kanims._nearest(list(v[0]), pl.get3(b)[0])
            pe.get3(b)[1][:] = list(v[1])
            pe.get3(b)[2][:] = list(v[2])
        a.add(spec.length, pe)
    a.bake(*BAKE)
    if not spec.loop:
        kanims.settle_ends(a)
    a.meta.update(spec.cues)
    a.meta["lifted"] = lifted
    return a


# ---------------------------------------------------------------- checks


def clip_group(bone):
    if bone in ("body",):
        return "body"
    if bone in ("head",):
        return "head"
    if bone == "beak":
        return "beak"
    if bone == "ruff":
        return "ruff"
    if bone.endswith("_l") and bone.startswith(("wing", "hand")) or bone.startswith("prim_l"):
        return "wing_l"
    if bone.endswith("_r") and bone.startswith(("wing", "hand")) or bone.startswith("prim_r"):
        return "wing_r"
    if bone.startswith("tail"):
        return "tail"
    if bone in ("leg_l", "foot_l"):
        return "leg_l"
    if bone in ("leg_r", "foot_r"):
        return "leg_r"
    return None


CLIP_PAIRS = (("wing_l", "body"), ("wing_r", "body"), ("wing_l", "wing_r"), ("wing_r", "wing_l"),
              ("wing_l", "head"), ("wing_r", "head"), ("beak", "body"), ("beak", "wing_l"), ("beak", "wing_r"),
              ("head", "wing_l"), ("head", "wing_r"), ("leg_l", "tail"), ("leg_r", "tail"), ("leg_l", "leg_r"),
              ("tail", "leg_l"), ("tail", "leg_r"), ("wing_l", "tail"), ("wing_r", "tail"), ("ruff", "body"),
              ("leg_l", "wing_l"), ("leg_r", "wing_r"))


def snaps(m, a, step=PC.STEP):
    """[(bone, seconds, degrees a second)]: frames whose turning speed leaps far above the frames round them."""
    ts = np.arange(0.0, a.length + 1e-6, step)
    mats = [m.pose_matrices(a.sample(float(t))) for t in ts]
    out = []
    for b in m.bones:
        if not b.cubes:
            continue
        sp = []
        for i in range(1, len(ts)):
            R0 = mats[i - 1][b.name][:3, :3]
            R1 = mats[i][b.name][:3, :3]
            c = (np.trace(R0.T @ R1) - 1.0) / 2.0
            sp.append(math.degrees(math.acos(max(-1.0, min(1.0, c)))) / step)
        sp = np.array(sp)
        for i in range(len(sp)):
            if sp[i] < SNAP_SPEED:
                continue
            around = [sp[j] for j in (i - 2, i - 1, i + 1, i + 2) if 0 <= j < len(sp)]
            if around and sp[i] > SNAP_RATIO * max(np.median(around), 1.0):
                out.append((b.name, float(ts[i]), float(sp[i])))
    return out


def seam(m, a):
    """How far (units) any box corner moves from the loop's last moment to its first."""
    if a.loop is not True:
        return 0.0
    p0 = m.pose_matrices(a.sample(0.0))
    p1 = m.pose_matrices(a.sample(a.length - 1e-6))
    worst = 0.0
    for c in m.cubes():
        for M0, M1 in ((p0, p1),):
            A = M0[c.bone.name] @ c.cube_matrix()
            B = M1[c.bone.name] @ c.cube_matrix()
            ctr = geo.gecko(c.center())
            d = (A @ np.append(ctr, 1.0) - B @ np.append(ctr, 1.0))[:3] * 16.0
            worst = max(worst, float(np.linalg.norm(d)))
    return worst


def check(m, specs, anims):
    found = mobkit.clip_check(m, anims, clip_group, CLIP_PAIRS, step=PC.STEP)
    flying = {s.name for s in specs if s.flying}
    found = {k: v for k, v in found.items() if not (k[0] in flying and k[1].endswith("/floor"))}
    ok = mobkit.clip_report(MODEL, found)
    for s in specs:
        a = anims[s.name]
        sn = snaps(m, a)
        for b, t, v in sn[:4]:
            print(f"  {MODEL}: SNAP {b} in {s.name} at {t:.3f} s ({v:.0f} degrees a second)")
        ok &= not sn
        if a.loop is True:
            d = seam(m, a)
            if d > 0.15:
                print(f"  {MODEL}: SEAM {s.name}'s loop jumps {d:.2f} units where it joins")
                ok = False
    return ok


# ---------------------------------------------------------------- writing


def write_json(path, data, compact=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        if compact:
            json.dump(data, f, separators=(",", ":"))
        else:
            json.dump(data, f, indent=1)
            f.write("\n")


def blight_texture(m):
    """Blightwood's crow's texture: the very same, but its oily green eyes (the same UVs: only the eye's texels differ)."""
    return texture.bake(m, C.materials(eyes="oily"))


def write_game(m, tex, anims, specs, tex_blight=None):
    pts = V.corners(m) / 16.0
    span = float(max(np.abs(pts[:, 0]).max(), np.abs(pts[:, 2]).max()) * 2.0 + 1.5)
    write_json(os.path.join(GEO, f"{MODEL}.geo.json"), uvpack.to_json(m, (span, 1.5, 0.4)), compact=True)
    os.makedirs(TEX, exist_ok=True)
    Image.fromarray(tex["base"], "RGBA").save(os.path.join(TEX, f"{MODEL}.png"))
    for key, suffix in (("glow", "_glow"), ("ice", "_clear"), ("iceglow", "_clearglow")):
        path = os.path.join(TEX, f"{MODEL}{suffix}.png")
        if texture.has(tex, key):
            Image.fromarray(tex[key], "RGBA").save(path)
        elif os.path.exists(path):
            os.remove(path)
    if tex_blight is not None:
        Image.fromarray(tex_blight["base"], "RGBA").save(os.path.join(TEX, f"{MODEL}_blight.png"))
        Image.fromarray(tex_blight["glow"], "RGBA").save(os.path.join(TEX, f"{MODEL}_blight_glow.png"))
    import looks  # (its stage-3 red eyes, made from the glow just written)
    looks.write()
    write_json(os.path.join(ANIM, f"{MODEL}.animation.json"), to_json(anims, prefix=f"animation.{MODEL}."))
    table = dict(model=MODEL, texture=f"{MODEL}.png", glow=texture.has(tex, "glow"), hitbox=list(HITBOX),
                 fly_lift=PC.FLY_LIFT / 16.0,
                 anims={s.name: dict(seconds=round(s.length, 4), loop=bool(s.loop), holdLast=bool(s.hold),
                                     cues={k: round(float(v), 4) for k, v in s.cues.items()})
                        for s in specs})
    write_json(TABLE, table)


# ---------------------------------------------------------------- previews


def _views(m, tex, pose, scale):
    out = []
    for title, yaw, el, bg, wl in (("Front", 0.0, 6.0, BG, 1.0), ("Its left", 90.0, 4.0, BG, 1.0),
                                   ("Behind", 180.0, 10.0, BG, 1.0), ("Three-quarter", 35.0, 14.0, BG, 1.0),
                                   ("From above", 20.0, 70.0, BG, 1.0), ("At night", 35.0, 14.0, (10, 12, 9),
                                                                        V.NIGHT_LIGHT)):
        im = V.draw(m, tex, yaw=yaw, elevation=el, scale=scale, pose=pose, background=bg, world_light=wl,
                    figure=False)
        out.append(V.label(im, title, 15))
    return out


def _eyes(m, tex, title):
    out = []
    for name, yaw, el, bg, wl in (("Its left", 90.0, 4.0, BG, 1.0), ("Three-quarter", 35.0, 10.0, BG, 1.0),
                                  ("At night", 35.0, 10.0, (10, 12, 9), V.NIGHT_LIGHT)):
        im = V.draw(m, tex, yaw=yaw, elevation=el, scale=44.0, background=bg, world_light=wl, figure=False)
        out.append(V.label(im, f"{title}: {name.lower()}", 15))
    return out


def board(m, tex, anims, tex_blight=None):
    os.makedirs(PREVIEWS, exist_ok=True)
    rows = [("Perched (the crow on the Lord of the Flock's coat, and the mob at rest)", V.grid(_views(m, tex, None, 22.0), 6))]
    spread = anims["glide"].sample(0.0)
    rows.append(("Wings spread (gliding)", V.grid(_views(m, tex, spread, 14.0), 6)))
    if tex_blight is not None:
        rows.append(("Its eyes: anywhere but Blightwood (glowing purple) and Blightwood's own (oily green); only the "
                     "eyes differ", V.grid(_eyes(m, tex, "Purple") + _eyes(m, tex_blight, "Blightwood"), 3)))
    V.page("The Plague Crow", "dross:plague_crow, about 0.65 blocks from beak tip to tail tip (a Plague Rat's size); "
           "the same crow perches on the Lord of the Flock. Made by tools/trickster/crowmob.py.", rows,
           os.path.join(PREVIEWS, "plague_crow_board.png"), accent=(176, 222, 92))


def _times(a, fps, hold=0.6):
    if a.loop is True:
        return list(np.arange(0.0, a.length - 1e-6, 1.0 / fps))
    ts = list(np.arange(0.0, a.length + 1e-6, 1.0 / fps))
    return ts + [a.length] * int(hold * fps)


def view_of(spec):
    if spec.flying or spec.name in ("takeoff", "land"):
        return 40.0, 22.0
    return 38.0, 12.0


def gif(m, tex, spec, a, path, scale=13.0):
    yaw, el = view_of(spec)
    ts = _times(a, GIF_FPS)
    poses = [a.sample(float(t)) for t in ts]
    bounds = mobkit._bounds(m, poses, yaw, el, (), figure=False)
    frames = [V.draw(m, tex, yaw=yaw, elevation=el, scale=scale, bounds=bounds, pose=p, figure=False,
                     background=BG) for p in poses]
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=int(round(1000.0 / GIF_FPS)), loop=0,
                   optimize=True)


def strip(m, tex, spec, a, n=8, scale=8.0):
    yaw, el = view_of(spec)
    ts = np.linspace(0.0, a.length, n, endpoint=a.loop is not True)
    poses = [a.sample(float(t)) for t in ts]
    bounds = mobkit._bounds(m, poses, yaw, el, (), figure=False)
    ims = [V.label(V.draw(m, tex, yaw=yaw, elevation=el, scale=scale, bounds=bounds, pose=p, figure=False,
                          background=BG), f"{t:.2f} s", 13) for t, p in zip(ts, poses)]
    return V.grid(ims, n)


def previews(m, tex, specs, anims, gifs=True, tex_blight=None):
    os.makedirs(PREVIEWS, exist_ok=True)
    board(m, tex, anims, tex_blight)
    rows = []
    for s in specs:
        a = anims[s.name]
        extra = ", loops" if s.loop else (", the last pose stays" if s.hold else "")
        cues = "".join(f", {k} {v:.2f} s" for k, v in s.cues.items())
        rows.append((f"{s.name} ({s.length:.2f} s{extra}{cues})", strip(m, tex, s, a)))
        if gifs:
            gif(m, tex, s, a, os.path.join(PREVIEWS, f"{MODEL}_{s.name}.gif"))
    V.page("The Plague Crow: animations", "Each animation in eight pictures across it (the flights flap on the spot; in "
           "the game it moves along).", rows, os.path.join(PREVIEWS, f"{MODEL}_animations.png"),
           accent=(176, 222, 92))
    parts = ["<!doctype html><html><head><meta charset='utf-8'><title>The Plague Crow</title>",
             "<style>body{background:#121510;color:#e6ecd8;font-family:sans-serif;margin:16px}h1{color:#b0de5c}"
             "h2{color:#c8e890;margin-top:28px}p{color:#aeb6a0;max-width:1000px}img{max-width:100%;"
             "border:1px solid #2c3522}.g{display:flex;flex-wrap:wrap;gap:12px}figure{margin:0;background:#1c2218;"
             "padding:6px}figcaption{font-size:14px}</style></head><body>",
             "<h1>The Plague Crow</h1>",
             "<p>dross:plague_crow: the Lord of the Flock's crow, the same crow (look and size) as the ones perched on "
             "his coat; about 0.65 blocks from beak tip to tail tip. Glossy black with an oily green-purple sheen, a "
             "glowing purple eye (oily green in Blightwood's crows: only the eyes differ), a ragged primary and a "
             "tatty tail feather. Made by tools/trickster/crowmob.py (look: trickkit/crowkit.py; animations: trickmobs/plague_crow.py).</p>",
             f"<p><a href='{MODEL}_board.png'><img src='{MODEL}_board.png'></a></p>",
             "<h2>Animations</h2><div class='g'>"]
    for s in specs:
        cues = "".join(f", {html.escape(k)} {v:.2f} s" for k, v in s.cues.items())
        parts.append(f"<figure><img src='{MODEL}_{s.name}.gif'><figcaption>{s.name} ({s.length:.2f} s"
                     f"{', loops' if s.loop else ''}{cues})</figcaption></figure>")
    parts.append(f"</div><p><a href='{MODEL}_animations.png'>every animation as a filmstrip</a></p></body></html>")
    with open(os.path.join(PREVIEWS, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(parts) + "\n")


# ---------------------------------------------------------------- main


def main(argv):
    gifs = "--no-gif" not in argv
    only_check = "--check" in argv
    m, tex, problems = build_model()
    for p in problems:
        print(f"  {MODEL}: PROBLEM {p}")
    rig = PC.Rig()
    specs = PC.specs()
    wanted = [a for a in argv if not a.startswith("--")]
    if wanted:
        specs = [s for s in specs if s.name in wanted]
    anims = {}
    for s in specs:
        a = record(s, m, rig)
        anims[s.name] = a
        lift = f", lifted {a.meta['lifted']:.2f} off the floor" if a.meta.get("lifted") else ""
        print(f"  {s.name}: {s.length:.3f} s{' loop' if s.loop else ''}{lift}")
    ok = check(m, specs, anims) and not problems
    if only_check:
        print("Checked." if ok else "Checked: problems above.")
        return 0 if ok else 1
    tex_blight = blight_texture(m)
    if not wanted:
        write_game(m, tex, anims, specs, tex_blight)
    os.makedirs(PREVIEWS, exist_ok=True)
    previews(m, tex, specs, anims, gifs, tex_blight) if not wanted else [gif(m, tex, s, anims[s.name], os.path.join(
        PREVIEWS, f"{MODEL}_{s.name}.gif")) for s in specs if gifs]
    print("Done." if ok else "Done, with problems to look at.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
