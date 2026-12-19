"""
Draws the pictures for the mod's CurseForge page (into curseforge/), from the bosses' real models and textures:

    dross_banner.png           the banner for the top of the description: "THE DROSS" in blocky letters made of the
                               portal frame's stone, glowing electric blue, and below it a box for every boss the
                               Dross will have (BOSS_SLOTS): the bosses already in the game show their head in 3D on
                               their biome's colours, the rest are black with a question mark
    boss_cinder_colossus.png   the Cinder Colossus in its three stages: Shell, Cracking, Lava Core
    boss_rat_king.png          the Rat King awake and enraged
    boss_huntsman.png          the two bosses the Huntsman's fight splits into: the Huntsman and his Alpha Moose
    boss_emberdactyl.png       the Emberdactyl and its young reborn, named after their boss bars: The Sky That Burns,
                               The Ember That Remains
    thank_you.png              "THANK YOU!" in the portal frame's stone, and the bosses happy on their biomes' blocks

    python tools/icon/draw_page_art.py            (about 6 minutes the first time: it builds the bosses)
    python tools/icon/draw_page_art.py --fresh    (forget the saved renders, after a boss's look changes)

The bosses are drawn by their own generators' renderers (tools/golems, tools/ratking, tools/rimefall; the Emberdactyl's
game files read back the way tools/fire reads them and drawn by tools/rimefall's) and the renders are kept in
build/page_art_cache/, so changing the layout afterwards takes seconds. The colours come from DrossColors.java (the
shared palette, and each boss's own colour) and the biomes' own colours (data/dross/worldgen/biome/). A new boss: add
its class to BOSSES and THANKS_ORDER. Needs numpy, scipy and Pillow.
"""
import copy
import importlib.util
import json
import random
import re
import shutil
import sys
import types
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ folders in the project

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "curseforge"
CACHE = ROOT / "build" / "page_art_cache"
COLOURS = ROOT / "src/main/java/com/reg21meme/dross/DrossColors.java"
BIOMES = ROOT / "src/main/resources/data/dross/worldgen/biome"
FRAME_TEXTURE = ROOT / "src/main/resources/assets/dross/textures/block/dross_portal_frame.png"

# The banner (its size follows from the boxes).
BANNER_MARGIN = 64        # room at the sides of the boxes and under the last row
TITLE = "THE DROSS"
TITLE_PIXEL = 30          # one pixel of the title's letters, in image pixels (a block of the frame's stone)
TITLE_TOP = 44
TITLE_DEPTH = 14          # how far the letters stand out (their dark side below)
BOSS_SLOTS = 14           # every boss the Dross will have (9 + 5); the ones not in the game yet are mystery boxes
BOXES_PER_ROW = 7
BOX = 212                 # each box is this many pixels square...
BOX_GAP = 22              # ...this far apart
BOX_TOP = 330             # the first row's top
BOX_BORDER = 5
BANNER_W = BOXES_PER_ROW * (BOX + 2 * BOX_BORDER) + (BOXES_PER_ROW - 1) * BOX_GAP + 2 * BANNER_MARGIN
HEAD_FILL = 0.84          # a head fills this share of its box
HEAD_YAW, HEAD_ELEVATION = -35.0, 10.0  # turned to the side (3D), like the icon
MYSTERY_PIXEL = 14        # the question mark
MYSTERY_BACK = (10, 10, 14)
MYSTERY_EDGE = (22, 22, 30)
MYSTERY_BORDER = (52, 56, 72)
MYSTERY_MARK = (92, 98, 124)
# The boss pictures.
CARD_W, CARD_H = 1600, 820
CARD_TITLE_PIXEL = 12
CARD_BOX = (470, 560)     # each pose fits in this box
CARD_LABEL_PIXEL = 5
CARD_YAW, CARD_ELEVATION = -30.0, 10.0
TWO_POSE_CENTRES = (1 / 3, 2 / 3)  # a card with two figures: their middles on the picture's thirds, whatever their
                                   # widths (the user, December 19, 2026: "consistent spacing for all 2 stage bosses ...
                                   # 1/3 markers"; it overrides a boss's `centres`)
EVEN_GAPS = "even gaps"   # a boss's `centres`: its figures spaced so the room at the sides and between them is the same
# The thank-you banner (as wide as the banner).
THANKS_TITLE = "THANK YOU!"
THANKS_TOP = 300          # the bosses' room starts under the title...
THANKS_ROOM_H = 500       # ...and the ground is this far under it
THANKS_FIGURE_H = 400     # the tallest boss on the ground is this many pixels tall (500 until the user's "a little
                          # smaller", November 6, 2026)...
THANKS_FIGURE_W = 400     # ...and the widest this many pixels wide; each gets its figure's width of ground and an
                          # equal share of the rest
THANKS_BEHIND = (1300, 560)  # a boss flying behind the others (the Emberdactyl) fits in this box (its wings reach up
                             # behind the title; the user, December 19, 2026: "make the Emberdactyl bigger, he can be a
                             # little hidden [behind] the thank you", after trying it 13% smaller)...
THANKS_BEHIND_LIFT = 70      # ...its foot this far over the ground (60 until then), its middle over the boss it flies
                             # behind (`over`)
# The ground is split into equal stretches, one a biome, each boss on the ground in the middle of its biome's (the
# user, December 19, 2026: "the land should be divided equal on the ground, make the Colossus centre on the ember land,
# then have the Emberdactyl hovering behind the Colossus ... have him to the right hovering behind the Rat King").
THANKS_BLOCK = 64         # a block of the ground (16 texels of 4 pixels): each boss's biome's block over Duskstone
THANKS_FEET = 10          # the bosses stand this far into the ground's top row (it's seen from a little above)
THANKS_PLANTS = 0.5       # a plant of its biome grows either side of each biome's stretch of ground, this far across the
                          # room between the stretch's end and its nearest boss (a share of that room)
BLOCKS = ROOT / "src/main/resources/assets/dross/textures/block"
# Little blue dust drifting about the night background.
DUST = 90
DUST_SEED = 7

# The 5 x 7 letters (only the ones the pictures use).
GLYPHS = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C":[".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#..##", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "!": ["#", "#", "#", "#", "#", ".", "#"],
}
SPACE = 3


# ------------------------------------------------------------------------------------------------- colours

def colour(name):
    """A colour constant from DrossColors.java (following names like PORTAL_PARTICLE = PALETTE_MAIN)."""
    text = COLOURS.read_text(encoding="utf-8")
    for _ in range(4):
        value = re.search(r"\b" + name + r"\s*=\s*(0x[0-9A-Fa-f]{6}|[A-Z_]+)\s*;", text).group(1)
        if value.startswith("0x"):
            v = int(value, 16)
            return (v >> 16 & 255, v >> 8 & 255, v & 255)
        name = value
    raise ValueError(name)


def biome_colour(biome, key):
    v = json.loads((BIOMES / f"{biome}.json").read_text(encoding="utf-8"))["effects"][key]
    return (v >> 16 & 255, v >> 8 & 255, v & 255)


MAIN, DEEP, HIGHLIGHT = colour("PALETTE_MAIN"), colour("PALETTE_DEEP_COBALT"), colour("PALETTE_HIGHLIGHT")
NIGHT = (5, 7, 20)
WHITE = (236, 242, 255)


def mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


# ------------------------------------------------------------------------------------------------- the bosses

KEY = (255, 0, 255)


def cut_out(image):
    """The picture with its key-coloured background made see-through, cropped to what's left."""
    a = np.array(image.convert("RGBA"))
    a[(a[..., 0] == KEY[0]) & (a[..., 1] == KEY[1]) & (a[..., 2] == KEY[2])] = 0
    image = Image.fromarray(a, "RGBA")
    return image.crop(image.getbbox())


def under(bone_name, also=lambda bone: True):
    """A bone filter: only that bone and what hangs off it (and what `also` lets through)."""
    def visible(bone):
        if not also(bone):
            return False
        while bone is not None:
            if bone.name == bone_name:
                return True
            bone = bone.parent
        return False
    return visible


class Boss:
    """A boss in the game: built only when a picture of it isn't saved yet (building takes minutes)."""
    name = ""
    glow = ""      # its own colour, in DrossColors
    biome = ""     # its home biome (its box's colours)
    ground = ()    # its biome's ground on the thank-you banner: (its top block's texture, a plant of its biome)
    happy_yaw = 0.0  # how it's turned on the thank-you banner (degrees; +: its face to the picture's left)
    centres = None # where its poses stand on its picture (shares of its width; None: evenly spaced; EVEN_GAPS: the
                   # same room either side of its figures and between them, whatever their widths)
    card_box = CARD_BOX  # each of its poses fits in this box on its picture
    own_scale = False  # True: too big to stand at the others' scale on the thank-you banner (it's fitted on its own)
    pose_glows = {}    # a pose on its card glowing in another colour than its own (pose -> a DrossColors name)
    card_grow = 1.0    # its figures on its card this much bigger than the scale that fits them in card_box
    thirds_spread = 0.0  # a two-figure card: its figures this share of the picture further out than its thirds
    behind = False     # True: on the thank-you banner it flies behind the others, with no ground of its own...
    over = None        # ...over this boss (its class)
    hovers_by = None   # on the thank-you banner it hovers behind this boss (its class), on its ground...
    hover_dx = 0.0     # ...this many pixels to its right...
    hover_lift = 0.0   # ...and this far over the ground

    def __init__(self):
        self._built = False

    def picture(self, kind, scale, angle=None):
        """One saved render (cut out), drawing it if it isn't saved yet. `angle`: (yaw, elevation) for a head seen
        from another angle than the banner's (the icon's)."""
        turned = f"_{angle[0]:g}_{angle[1]:g}" if angle else ""
        path = CACHE / f"{self.name.lower().replace(' ', '_')}_{kind}_{scale}{turned}.png"
        if path.exists():
            return Image.open(path).convert("RGBA")
        if not self._built:
            print(f"draw_page_art: building the {self.name.title()}...", flush=True)
            self.build()
            self._built = True
        image = self.render(kind, scale, angle)
        CACHE.mkdir(parents=True, exist_ok=True)
        image.save(path)
        return image

    def framed_head(self, size, fill, angle=None):
        """A size x size picture of its head, as big as fits in fill x fill, in the middle (its box on the banner, the
        icon)."""
        head = self.picture("head", fitted(self, "head", (fill, fill), angle=angle), angle)
        frame = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        place(frame, head, size / 2, top=(size - head.height) / 2)
        return frame

    def box_colours(self):
        """Its box: the biome's own fog colour at the edges, glowing towards its colour in the middle."""
        edge = biome_colour(self.biome, "fog_color")
        return mix(edge, NIGHT, 0.25), mix(edge, colour(self.glow), 0.5)


class RatKing(Boss):
    name = "RAT KING"
    glow = "RAT_KING_SLAM_SPARK"
    biome = "blightwood"
    ground = ("sporeloam_side", "gloomcap")
    poses = ("AWAKE", "ENRAGED")   # (not asleep: the user's pick, October 24, 2026)
    happy_yaw = 0.0                # (on the thank-you banner: in the middle, facing you)
    # his wave on the thank-you banner: his free (left) arm raised, its hand open (total rotations, like his rage's fist)
    WAVE = {"arm_l": (-150.0, 0.0, 40.0), "forearm_l": (-30.0, 0.0, 0.0), "hand_l": (0.0, 0.0, 0.0)}

    def build(self):
        sys.path.insert(0, str(ROOT / "tools" / "ratking"))
        import build as rat_king  # the Rat King's generator
        from ratkit import king_anims, views
        self.views = views
        design = rat_king.kings()[0]
        self.model, _bones, body = rat_king.build_king_model(design, verbose=False)
        self.textures = rat_king.paint_king(design, self.model)
        # only the animations his pictures need (all of them take minutes)
        rig = king_anims.KingRig(self.model, body, design)
        self.anims = {"idle": king_anims.idle(rig), "rage": king_anims.rage(rig), "wave": self._wave(king_anims, rig)}

    def _wave(self, king_anims, rig):
        """Him standing as in his idle, his free hand up and open: waving."""
        def frame(t, sec):
            p = king_anims.Pose()
            king_anims.idle_pose(rig, 0.0, p)
            king_anims.plant_feet(rig, p)
            king_anims.set_limb_totals(rig, p, self.WAVE)
            if rig.bone("fingers_l"):
                p.rot("fingers_l", 0.0)
            sec.apply(p, t, wave=1.0, tail_wave=(7.0, 0.5, 0.9))
            return p

        return king_anims.record(rig, "wave", 1.0, True, frame, warm=1)

    def _draw(self, scale, pose=None, yaw=0.0, elevation=6.0, visible=None, rage=0.0):
        kw = {"visible": visible} if visible else {}
        return cut_out(self.views.draw(self.model, self.textures, pose=pose, yaw=yaw, elevation=elevation, scale=scale,
                                       grid=False, figure=False, background=KEY, rage_strength=rage, **kw))

    def render(self, kind, scale, angle=None):
        a = self.anims
        if kind == "head":
            return self._draw(scale, None, *(angle or (HEAD_YAW, HEAD_ELEVATION)), visible=under("head"))
        if kind == "AWAKE":
            return self._draw(scale, a["idle"].sample(0.0), CARD_YAW, CARD_ELEVATION)
        if kind == "HAPPY":
            return self._draw(scale, a["wave"].sample(0.0), self.happy_yaw, CARD_ELEVATION)
        return self._draw(scale, a["rage"].sample(3.7), CARD_YAW, CARD_ELEVATION, rage=1.0)


class CinderColossus(Boss):
    name = "CINDER COLOSSUS"
    glow = "COLOSSUS_RANGED_EMBER"
    biome = "cinder_wastes"
    ground = ("ash", "emberweed")
    poses = ("SHELL", "CRACKING", "LAVA CORE")
    happy_yaw = -20.0              # (on the thank-you banner: on the left, turned towards the middle)

    def build(self):
        spec = importlib.util.spec_from_file_location("golem_build", ROOT / "tools" / "golems" / "build.py")
        golems = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(golems)  # (it puts tools/golems on the path, so its kit imports below)
        from designs import common
        from kit import anims, cracks, previews, render
        self.render_, self.previews, self.cracks = render, previews, cracks
        self.design = golems.load_design(golems.DESIGN_MODULES[0])
        self.model, body, info = golems.build_model(self.design, verbose=False)
        base, glow, statue, flow = golems.paint_model(self.design, self.model, info)
        self.textures = {"base": base, "glow": glow, "statue": statue, "flow": flow,
                         "cracks": golems.paint_cracks(self.design, self.model)}
        # its happy face for the thank-you banner: its face painted again with each glowing eye an upside-down U
        from kit import materials, paint
        face = materials.face_overlay
        materials.face_overlay = lambda *args, eye_px=(), **kwargs: face(*args, eye_px=happy_eyes(eye_px), **kwargs)
        try:
            overlays = self.design.overlays()
        finally:
            materials.face_overlay = face
        happy = paint.paint_model(self.model, self.design.materials(), overlays)
        self.happy = dict(self.textures, base=happy[0], glow=happy[1], statue=happy[2])
        # only the animation its picture needs: the Lava Core's volcanoes erupting
        rig = anims.Rig(self.model, common.limbs(self.model, body), common.rest_targets(body), getattr(self.design, "ANIM", {}))
        self.anims = {"volcano_erupting": anims.volcano_erupting(rig)}

    def _draw(self, scale, phase, yaw, elevation, cracking=False, only=None, textures=None):
        pose, flow = self.previews.still(phase, self.anims)
        visible = self.previews.visibility(phase)
        crack = 0.0
        if cracking:
            loose = self.cracks.loose_pose(getattr(self.design, "LOOSE", ()), 1.0)
            pose, visible, flow, crack = self.cracks.add_pose(pose, loose), self.previews.visibility("dormant"), 1.0, 1.0
        if only:
            visible = under(only, visible)
        glow = self.previews.DORMANT_GLOW if phase == "dormant" else 1.0
        return cut_out(self.render_.render(self.model, textures or self.textures, pose=pose, visible=visible, yaw=yaw,
                                           elevation=elevation, scale=scale, grid=False, figure=False, background=KEY,
                                           flow_progress=flow, crack_strength=crack, glow_strength=glow))

    def render(self, kind, scale, angle=None):
        if kind == "head":
            return self._draw(scale, "erupted", *(angle or (HEAD_YAW, HEAD_ELEVATION)), only="head")
        if kind == "SHELL":
            return self._draw(scale, "dormant", CARD_YAW, CARD_ELEVATION)
        if kind == "CRACKING":
            return self._draw(scale, "erupted", CARD_YAW, CARD_ELEVATION, cracking=True)
        if kind == "HAPPY":
            return self._draw(scale, "erupted", self.happy_yaw, CARD_ELEVATION, textures=self.happy)
        return self._draw(scale, "core", CARD_YAW, CARD_ELEVATION)


def happy_eyes(eye_px):
    """Glowing eye texels (x, y; y up) drawn happy, as upside-down U's (the user's): each eye's row of texels lifted a
    texel for the arch's top, its ends going down two texels either side. An eye one texel wide (the Colossus's third,
    up its brow) becomes a narrow arch at its top."""
    px = set(map(tuple, eye_px))
    out = set()
    for (x, y) in px:
        if (x - 1, y) in px or (x + 1, y) in px:
            out.add((x, y + 1))
            for d in (-1, 1):
                if (x + d, y) not in px:
                    out |= {(x + d, y), (x + d, y - 1)}
        elif (x, y + 1) not in px:
            out |= {(x, y), (x - 1, y - 1), (x + 1, y - 1), (x - 1, y - 2), (x + 1, y - 2)}
    return sorted(out)


class SquareHead:
    """
    The shape kit that builds the Huntsman's head for the pictures with square boxes (the user, October 24, 2026: "make
    his main head a square"; his hood, the wolf's scalp and its snout are chamfered boxes in the game, which from the
    side read as a lump): its chamfered boxes are built as plain boxes, and his neck (the head's one segment) and the pelt
    down the back of it (its one plate) are left off, so it's his head alone, like the Rat King's.
    """

    def __init__(self, shape):
        self.s = shape

    def rbox(self, center, size, mat, c=2, rot=None, pivot=None, tag=None):
        return [self.s.box(center, size, mat, rot=rot, pivot=pivot, tag=tag)]

    def seg(self, *args, **kwargs):
        return None

    def plate(self, *args, **kwargs):
        return None

    def __getattr__(self, name):
        return getattr(self.s, name)


class Huntsman(Boss):
    name = "HUNTSMAN"
    glow = "HUNTSMAN_SNARED"       # (his frost's ice blue)
    biome = "rimefall"
    ground = ("hoarfrost_side", "frostbloom")
    # the two bosses his fight splits into, big (the user's pick, October 24, 2026: the Wild Hunt riding left them small)
    poses = ("THE HUNTSMAN", "ALPHA MOOSE")
    card_box = (780, 600)          # (two poses: each has half the picture's width; the moose standing, its head out
                                   # in front)
    centres = EVEN_GAPS            # (he's narrow and the moose wide; the user, November 6, 2026: "even or centered";
                                   # on his card the thirds since December 19, 2026)
    card_grow = 1.05               # (the user, December 19, 2026: the Huntsman and the Alpha Moose 5% bigger)
    MOOSE_POSE = ("idle", 0.0)     # the moose standing (the user, November 6, 2026: not in its bellow, its neigh)
    happy_yaw = 20.0               # (on the thank-you banner: on the right, turned towards the middle)
    # his wave on the thank-you banner (Bedrock degrees, like his rig's R.arm: -z swings his left arm out to his side):
    # his free (left) arm out to his side at his shoulder's height, its forearm turned on up beside his head
    WAVE = {"arm_l": (-10.0, 0.0, -95.0), "forearm_l": (-10.0, 0.0, -75.0), "hand_l": (0.0, 0.0, -15.0)}
    HOOD_FILL = 0.95               # his head (not his antlers) fills this share of what a head may fill (about the Rat
    HOOD_Y = 0.58                  # King's), its middle this far down its frame (his antlers run off the top)

    def build(self):
        for tool in ("golems", "rimefall"):
            sys.path.insert(0, str(ROOT / "tools" / tool))
        from rimedesigns import d06_huntsman
        from rimekit import mobkit, view
        from rimekit.shapes import Scaled
        from rimemobs import alpha_moose, hunter_rig, huntsman
        self.view = view
        moose, moose_tex = mobkit.build_model(alpha_moose, verbose=False)
        foot, foot_tex = mobkit.build_model(huntsman, verbose=False)
        self.moose, self.foot = (moose, moose_tex["alpha_moose"]), (foot, foot_tex["huntsman"])
        # his head alone, built square (SquareHead) by his own design and kit, as a mob of its own with just a head bone
        mob = types.SimpleNamespace(ID="huntsman_head", K=1.0, BONES=[("head", (0.0, 0.0, 0.0), None)], ROUTES={},
                                    BUILD_VARIANT=hunter_rig.variant("stand"))
        mob.VARIANTS = (dict(name="head", design=mob.BUILD_VARIANT, hidden=()),)
        mob.DESIGN = types.SimpleNamespace(
            build=lambda s, v: d06_huntsman.head(SquareHead(Scaled(s.part("head"), hunter_rig.K))),
            materials=d06_huntsman.materials)
        head, head_tex = mobkit.build_model(mob, verbose=False)
        self.head = (head, head_tex["head"])
        # and without his antlers (to size his head by, like the other bosses' heads)
        hood = copy.deepcopy(head)
        for bone in hood.bones:
            bone.cubes = [c for c in bone.cubes if c.mat != "antler"]
        self.hood = (hood, head_tex["head"])
        # only the animations his pictures need: him and the moose standing
        self.anims = {"moose": alpha_moose.animations(mobkit.MobRig(moose, alpha_moose))[self.MOOSE_POSE[0]],
                      "idle": huntsman.idle(mobkit.MobRig(foot, huntsman))}

    def _frame(self, layers, poses, yaw, elevation):
        """The view window (blocks) that holds these models in these poses."""
        boxes = np.array([self.view.window(m, yaw, elevation, figure=False, ground=False, pose=p)
                          for (m, _t), p in zip(layers, poses)])
        return boxes[:, 0].min(), boxes[:, 1].min(), boxes[:, 2].max(), boxes[:, 3].max()

    def _draw(self, layers, poses, scale, yaw, elevation, frame=None):
        """The models drawn together, each in its pose, cut out (not cropped) in that view window (default: theirs).
        Drawn once on black and once on white, so the see-through ice (his spear's head, the moose's icicles) keeps
        its own see-through-ness."""
        bounds = frame or self._frame(layers, poses, yaw, elevation)
        (model, textures), extra = layers[0], layers[1:]

        def on(background):
            return np.asarray(self.view.draw(model, textures, yaw=yaw, elevation=elevation, scale=scale, bounds=bounds,
                                             background=background, grid=False, figure=False, pose=list(poses),
                                             extra=extra), dtype=float)

        black, white = on((0, 0, 0)), on((255, 255, 255))
        alpha = np.clip(1.0 - (white - black).mean(axis=2) / 255.0, 0.0, 1.0)
        rgb = np.clip(black / np.maximum(alpha, 1e-3)[..., None], 0, 255)
        return Image.fromarray(np.dstack([rgb, alpha * 255.0]).round().astype(np.uint8), "RGBA")

    def render(self, kind, scale, angle=None):
        a = self.anims
        if kind in ("head", "hood"):
            # (his hood alone is drawn in the same window and cropped the same way as his whole head, so it lines up
            # with it)
            yaw, elevation = angle or (HEAD_YAW, HEAD_ELEVATION)
            frame = self._frame([self.head], [None], yaw, elevation)
            whole = self._draw([self.head], [None], scale, yaw, elevation, frame)
            part = whole if kind == "head" else self._draw([self.hood], [None], scale, yaw, elevation, frame)
            return part.crop(whole.getbbox())
        if kind == "ALPHA MOOSE":
            image = self._draw([self.moose], [a["moose"].sample(self.MOOSE_POSE[1])], scale, CARD_YAW, CARD_ELEVATION)
        elif kind == "HAPPY":
            pose = dict(a["idle"].sample(0.0))
            for bone, rotation in self.WAVE.items():
                _r, position, size = pose.get(bone, ((0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (1.0, 1.0, 1.0)))
                pose[bone] = (rotation, position, size)
            image = self._draw([self.foot], [pose], scale, self.happy_yaw, CARD_ELEVATION)
        else:
            image = self._draw([self.foot], [a["idle"].sample(0.0)], scale, CARD_YAW, CARD_ELEVATION)
        return image.crop(image.getbbox())

    def framed_head(self, size, fill, angle=None):
        """His head as big as the other bosses': his hood and face (not his antlers) as big as fits in fill x fill,
        his antlers running off the top of the frame (the user's pick: they made his face too small)."""
        probe = 4
        x0, y0, x1, y1 = self.picture("hood", probe, angle).getbbox()
        scale = max(1, int(probe * fill * self.HOOD_FILL / max(x1 - x0, y1 - y0)))
        head = self.picture("head", scale, angle)
        x0, y0, x1, y1 = self.picture("hood", scale, angle).getbbox()
        left, top = round((x0 + x1 - size) / 2), round((y0 + y1) / 2 - size * self.HOOD_Y)
        return head.crop((left, top, left + size, top + size))

    def box_colours(self):
        """Clear, light ice (the user's pick): its own ice blue in the middle, a little of the biome's fog at the edges
        (the fog alone made it grey)."""
        ice = colour(self.glow)
        return mix(biome_colour(self.biome, "fog_color"), ice, 0.15), ice


def keeping(model, keep):
    """A copy of the model with only the boxes of the bones `keep` lets through (the rest still pose it)."""
    out = copy.deepcopy(model)
    for bone in out.bones:
        if not keep(bone):
            bone.cubes = []
    return out


def of(*names):
    """A bone test: those bones and what hangs off them."""
    return lambda bone: any(a.name in names for a in bone.ancestors())


class Emberdactyl(Boss):
    """
    The Emberdactyl (E1A, 33 blocks across its wings) and its young reborn (E2A), from the game's own models,
    textures and animations (geo/entity/firemob/emberdactyla and emberyounga, made by tools/fire/mobs.py), read back
    and posed the way tools/fire/trophies.py reads them, and drawn by the Rimefall kit's renderer (its glow
    full-bright, like the fire designs' previews).
    """
    name = "EMBERDACTYL"
    glow = "EMBERDACTYL_WING_EMBER"   # (the embers falling from its wings)
    biome = "cinder_wastes"
    ground = ("ash", "emberweed")      # (the Colossus's: the two share a stretch of the Cinder Wastes' ash)
    # its fight's two boss bars (Emberdactyl: The Sky That Burns, then its young's: The Ember That Remains)
    poses = ("THE SKY THAT BURNS", "THE EMBER THAT REMAINS")
    card_box = (760, 525)              # (two poses, the adult the bigger: the young is drawn at its scale; its wing
                                       # tip just under the title)
    centres = EVEN_GAPS                # (the user, November 6, 2026: "even or centered"; on its card the thirds since
                                       # December 19, 2026, spread out a little:)
    thirds_spread = 0.06               # (the user: "for the Emberdactyl they don't look natural, so you can move them
                                       # left and right a little bit")
    own_scale = True                   # (33 blocks across its wings: at the others' scale it would fill the banner)
    behind = True                      # (on the thank-you banner it flies behind the others: the user, November 6, 2026)
    over = CinderColossus              # (behind the Colossus: the user, December 19, 2026)
    happy_yaw = -30.0                  # (on the thank-you banner: turned a little towards you)
    STEP = 16                          # its pictures' scale counts sixteenths of a pixel a texture pixel (a giant: at a
                                       # whole pixel a texel it's already 528 pixels across its wings)
    TURN, LIFT = -50.0, 12.0           # its picture's view: side-on enough for its wings, its bill and its crest
    ADULT = ("emberdactyla", "emberdactyl", "hover", 0.0)    # (model, animations, the pose: animation, second)
    YOUNG = ("emberyounga", "emberyoung", "hover", 1.4)      # (its wings up: not the adult's pose again)
    HAPPY = ("hover", 0.5)             # its wings spread wide behind the others...
    HAPPY_TURNS = {"head": (0.0, -45.0, 0.0)}  # ...its head turned side-on to you (Bedrock degrees, added to the
                                               # pose), so its happy eye shows
    HAPPY_LIFT = 0.0                   # (seen from level with it: from above its brow hid its eye)
    HEAD_TURN = (-25.0, 15.0)          # its head on the banner, turned a little more towards you than the others' (its
                                       # neck runs down behind it into its body)
    SKULL_FILL = 1.15 * 0.85           # its head (not its horns or neck) fills this share of what a head may fill (0.8
                                       # until the user's "make it bigger", November 6, 2026; then 1.15, and the same
                                       # day 15% smaller, the user's pick of 5-20% smaller, for the banner and the icon),
    SKULL_Y = 0.42                     # its middle this far down its frame (its horns, neck and body reach off the
                                       # frame's edges)
    HORNS = ("horn_l", "horn_r")
    # its head on the banner runs down its neck into its body (the user, November 6, 2026: "connected to his body"; a
    # head and neck alone looked cut off): all of it but its wings and legs
    BUST_LEAVES_OUT = ("arm_l", "arm_r", "leg_l", "leg_r")
    # its happy eyes on the thank-you banner (like the Colossus's): each glowing eye an upside-down U, in its eye's own
    # glow colours (the user, November 6, 2026)
    HAPPY_EYE = ["..........",
                 "..........",
                 "...*##*...",
                 "..######..",
                 "..##..##..",
                 "..##..##..",
                 "..#....#..",
                 "..........",
                 "..........",
                 ".........."]
    HAPPY_EYE_COLOURS = {"#": (255, 170, 68), "*": (255, 216, 144)}
    HAPPY_EYE_DARK = (18, 10, 12)      # the rest of the eye (its amber iris made the arch hard to see)
    HAPPY_EYE_TURNS = {"lid_l": 3, "lid_r": 1}  # quarter turns (anticlockwise on the texture) so each eye's U stands
                                                # upright (each eye's texels run their own way; found by drawing them)
    SOCKET_REACH = 8.0                 # the boxes round each eye (its deep socket and heavy brow, which hid half the U)
                                       # are left off the happy picture: the head's boxes centred this close to its eye
    BRIGHT = 1.35                      # its lit (not glowing) colours times this

    def build(self):
        spec = importlib.util.spec_from_file_location("fire_trophies", ROOT / "tools" / "fire" / "trophies.py")
        trophies = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(trophies)  # (it puts tools/golems, tools/rimefall and tools/fire on the path)
        from rimekit import view
        self.view = view
        self.mobs = {}
        for key, (model_id, mob, *_pose) in (("adult", self.ADULT), ("young", self.YOUNG)):
            model = trophies.load_geo(str(Path(trophies.FIRE_GEO) / f"{model_id}.geo.json"), model_id)
            anims = trophies.load_anims(str(Path(trophies.FIRE_ANIM) / f"{mob}.animation.json"), f"animation.{mob}.")
            self.mobs[key] = (model, trophies.load_textures(model_id), anims)
        adult = self.mobs["adult"][0]
        self.head = keeping(adult, lambda bone: not of(*self.BUST_LEAVES_OUT)(bone))
        self.skull = keeping(adult, lambda bone: of("head")(bone) and not of(*self.HORNS)(bone))
        self.happy = self._happy_eyes(Path(trophies.FIRE_GEO) / f"{self.ADULT[0]}.geo.json", self.mobs["adult"][1])
        self.happy_model = copy.deepcopy(adult)
        lids = [np.array(bone.pivot, dtype=float) for bone in self.happy_model.bones if bone.name in ("lid_l", "lid_r")]
        head = next(bone for bone in self.happy_model.bones if bone.name == "head")

        def socket(cube):
            centre = np.array(cube.origin) + np.array(cube.size) / 2
            return any(0.5 < np.abs(centre - lid).max() <= self.SOCKET_REACH for lid in lids)

        head.cubes = [cube for cube in head.cubes if not socket(cube)]

    def _happy_eyes(self, geo_path, textures):
        """Its textures with each eye painted happy. Its eyes are the head's boxes centred on its eyelids' pivots (the
        lids are hidden in them until it dies); each face of them that glows is painted again."""
        geo = json.loads(Path(geo_path).read_text(encoding="utf-8"))["minecraft:geometry"][0]
        bones = {bone["name"]: bone for bone in geo["bones"]}
        out = {name: array.copy() for name, array in textures.items()}
        painted = 0
        for lid in ("lid_l", "lid_r"):
            pivot = np.array(bones[lid]["pivot"], dtype=float)
            for cube in bones["head"].get("cubes", []):
                centre = np.array(cube["origin"], dtype=float) + np.array(cube["size"], dtype=float) / 2
                if np.abs(centre - pivot).max() > 0.5:
                    continue
                for face in cube["uv"].values():
                    (u, v), (w, h) = (int(round(c)) for c in face["uv"]), (int(round(c)) for c in face["uv_size"])
                    if not out["glow"][v:v + h, u:u + w, 3].any():
                        continue
                    out["glow"][v:v + h, u:u + w] = 0
                    face_base = out["base"][v:v + h, u:u + w]
                    face_base[face_base[..., 3] > 0, :3] = self.HAPPY_EYE_DARK
                    pattern = np.rot90(np.array([list(row) for row in self.HAPPY_EYE]), self.HAPPY_EYE_TURNS[lid])
                    for y in range(h):
                        row = pattern[y * len(pattern) // h]
                        for x in range(w):
                            mark = row[x * len(row) // w]
                            if mark in self.HAPPY_EYE_COLOURS:
                                out["glow"][v + y, u + x] = self.HAPPY_EYE_COLOURS[mark] + (255,)
                    painted += 1
        if painted < 2:
            raise SystemExit(f"draw_page_art: found {painted} of the Emberdactyl's eyes to paint happy")
        return out

    def _pose(self, key, animation, second):
        anims = self.mobs[key][2]
        return dict(anims[animation].sample(second))

    def _draw(self, model, textures, pose, scale, yaw, elevation, bounds=None):
        """Drawn on the key colour and cut out (not cropped), in that view window (default: the model's own)."""
        bounds = bounds or self.view.window(model, yaw, elevation, figure=False, ground=False, pose=pose)
        image = self.view.draw(model, textures, yaw=yaw, elevation=elevation, scale=scale / self.STEP, bounds=bounds,
                               background=KEY, grid=False, figure=False, pose=pose, world_light=self.BRIGHT)
        a = np.array(image.convert("RGBA"))
        a[(a[..., 0] == KEY[0]) & (a[..., 1] == KEY[1]) & (a[..., 2] == KEY[2])] = 0
        return Image.fromarray(a, "RGBA")

    def render(self, kind, scale, angle=None):
        textures = self.mobs["adult"][1]
        if kind in ("head", "skull"):
            # (its head alone is drawn in the same window as its head and neck and cropped the same way, so the two
            # line up)
            yaw, elevation = angle or self.HEAD_TURN
            pose = self._pose("adult", *self.ADULT[2:])
            bounds = self.view.window(self.head, yaw, elevation, figure=False, ground=False, pose=pose)
            whole = self._draw(self.head, textures, pose, scale, yaw, elevation, bounds)
            part = whole if kind == "head" else self._draw(self.skull, textures, pose, scale, yaw, elevation, bounds)
            return part.crop(whole.getbbox())
        turns = {}
        if kind == "HAPPY":
            key, (animation, second), yaw, turns = "adult", self.HAPPY, self.happy_yaw, self.HAPPY_TURNS
        else:
            key = "adult" if kind == self.poses[0] else "young"
            animation, second = (self.ADULT if key == "adult" else self.YOUNG)[2:]
            yaw = self.TURN
        model, textures, _anims = self.mobs[key]
        if kind == "HAPPY":
            model, textures = self.happy_model, self.happy
        pose = self._pose(key, animation, second)
        for bone, add in turns.items():
            rotation, position, size = pose.get(bone, ((0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (1.0, 1.0, 1.0)))
            pose[bone] = (tuple(r + d for r, d in zip(rotation, add)), position, size)
        image = self._draw(model, textures, pose, scale, yaw, self.HAPPY_LIFT if kind == "HAPPY" else self.LIFT)
        return image.crop(image.getbbox())

    def framed_head(self, size, fill, angle=None):
        """Its head as big as the other bosses': its skull, bill and crest (not its long blade horns or its neck) as
        big as fits in fill x fill, its horns and neck reaching off to the side, the neck off the frame's edge."""
        probe = 4 * self.STEP
        x0, y0, x1, y1 = self.picture("skull", probe, angle).getbbox()
        scale = max(1, int(probe * fill * self.SKULL_FILL / max(x1 - x0, y1 - y0)))
        head = self.picture("head", scale, angle)
        x0, y0, x1, y1 = self.picture("skull", scale, angle).getbbox()
        left, top = round((x0 + x1 - size) / 2), round((y0 + y1) / 2 - size * self.SKULL_Y)
        return head.crop((left, top, left + size, top + size))

    def box_colours(self):
        """The Colossus's colours, its biome's (the user, November 6, 2026: the same background as the other boss of
        the Cinder Wastes; its own bright ember orange stood out from the rest)."""
        edge = biome_colour(self.biome, "fog_color")
        return mix(edge, NIGHT, 0.25), mix(edge, colour(CinderColossus.glow), 0.5)


TRICK = ROOT / "src/main/resources/assets/dross"   # (the Lord of the Flock's game files: <kind>/entity/trickmob/)


class LordOfTheFlock(Boss):
    """
    The Lord of the Flock (code id trickster: Blightwood's second boss, the Plague Necromancer's trickster), from the
    game's own model, textures and animations (geo|textures|animations/entity/trickmob/trickster, made by
    tools/trickster/mobs.py), read back the way tools/fire/trophies.py reads the fire mobs and drawn by tools/rimefall's
    renderer. His normal look, the green one (not his beige asleep and dead one, `_dead`, or his stage 3 red, `_red`).
    His model floats a block over the ground, as in the game: his pictures keep the room down to the ground under him.
    """
    name = "LORD OF THE FLOCK"
    glow = "TRICKSTER_GLOW"            # (the light in his collar: his face's glowing green, his eyes' glow colour)
    biome = "blightwood"
    ground = RatKing.ground            # (on the thank-you banner he shares Blightwood's stretch with the Rat King)
    # his card (the user, December 19, 2026: "make a boss_ thing ... his regular then red state as well"): his own look,
    # without his scythe, and his stage 3 look, his green gone blood red over his manic laugh
    poses = ("THE TRICKSTER", "THE LAST LAUGH")
    CARD_POSES = {"THE TRICKSTER": ("idle", 0.0, False), "THE LAST LAUGH": ("laugh_manic", 1.1, True)}
    pose_glows = {"THE LAST LAUGH": "TRICKSTER_STAGE3_RED"}
    card_grow = 1.1                    # (the user, December 19, 2026: 10% bigger on his card)
    happy_yaw = 15.0                   # (on the thank-you banner: turned a little towards the middle)
    hovers_by = RatKing                # (on the thank-you banner: hovering behind the Rat King, to his right)
    hover_dx = 95.0
    hover_lift = 30.0
    # his happy pose on the thank-you banner: a moment of his stage 3 laugh (laugh_manic, 1.1 s in: rearing back, his
    # mouth open), his face still towards you, without his scythe (the user, December 19, 2026)
    HAPPY = ("laugh_manic", 1.1)
    HEAD_POSE = ("idle", 0.0)          # his head on the banner: his idle's sly leer, his eyes lit (as designed)...
    HEAD_TILT = -5.0                   # ...tipped up this many degrees (Bedrock x; the user, December 19, 2026: "tilt
                                       # upwards by like 5%")
    LAYERS = (("base", ""), ("glow", "_glow"), ("ice", "_clear"), ("iceglow", "_clearglow"))

    def build(self):
        spec = importlib.util.spec_from_file_location("fire_trophies", ROOT / "tools" / "fire" / "trophies.py")
        trophies = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(trophies)  # (its loaders read a GeckoLib model and animations the kit wrote)
        from rimekit import view
        self.view = view
        self.model = trophies.load_geo(str(TRICK / "geo/entity/trickmob/trickster.geo.json"), "trickster")
        self.anims = trophies.load_anims(str(TRICK / "animations/entity/trickmob/trickster.animation.json"),
                                         "animation.trickster.")
        base = np.asarray(Image.open(TRICK / "textures/entity/trickmob/trickster.png").convert("RGBA")).copy()
        self.textures = {}
        for key, suffix in self.LAYERS:
            path = TRICK / f"textures/entity/trickmob/trickster{suffix}.png"
            self.textures[key] = (np.asarray(Image.open(path).convert("RGBA")).copy() if path.exists()
                                  else np.zeros_like(base))
        # his stage 3 look: the red glow and glass (tools/trickster/looks.py)
        self.red = dict(self.textures)
        for key, suffix in (("glow", "_glow_red"), ("iceglow", "_clear_red")):
            path = TRICK / f"textures/entity/trickmob/trickster{suffix}.png"
            if path.exists():
                self.red[key] = np.asarray(Image.open(path).convert("RGBA")).copy()
        # his head alone: the sack face, its hat and the crows perched on the hat
        self.head = keeping(self.model, of("head"))

    def _draw(self, model, pose, scale, yaw, elevation, to_ground=False, textures=None):
        """Drawn once on black and once on white (so the see-through glass of his lantern keeps its own
        see-through-ness), cropped; with `to_ground` the picture runs on down to the ground under him (he floats)."""
        x0, y0, x1, y1 = self.view.window(model, yaw, elevation, figure=False, ground=False, pose=pose)
        bounds = (x0, y0, x1, max(y1, 0.5) if to_ground else y1)

        def on(background):
            return np.asarray(self.view.draw(model, textures or self.textures, yaw=yaw, elevation=elevation, scale=scale,
                                             bounds=bounds, background=background, grid=False, figure=False,
                                             pose=pose), dtype=float)

        black, white = on((0, 0, 0)), on((255, 255, 255))
        alpha = np.clip(1.0 - (white - black).mean(axis=2) / 255.0, 0.0, 1.0)
        rgb = np.clip(black / np.maximum(alpha, 1e-3)[..., None], 0, 255)
        image = Image.fromarray(np.dstack([rgb, alpha * 255.0]).round().astype(np.uint8), "RGBA")
        left, top, right, bottom = image.getbbox()
        if to_ground:
            bottom = int(round((0.0 - bounds[1]) * scale * 16.0))   # (the ground under him: view y 0)
        return image.crop((left, top, right, bottom))

    def _pose(self, animation, second):
        return dict(self.anims[animation].sample(second))

    def render(self, kind, scale, angle=None):
        if kind == "head":
            pose = self._pose(*self.HEAD_POSE)
            rotation, position, size = pose["head"]
            pose["head"] = ((rotation[0] + self.HEAD_TILT,) + tuple(rotation[1:]), position, size)
            return self._draw(self.head, pose, scale, *(angle or (HEAD_YAW, HEAD_ELEVATION)))
        # (no scythe on his card or the thank-you banner: the user, December 19, 2026)
        unarmed = keeping(self.model, lambda bone: not any(a.name.startswith("scythe") for a in bone.ancestors()))
        if kind in self.CARD_POSES:
            animation, second, red = self.CARD_POSES[kind]
            return self._draw(unarmed, self._pose(animation, second), scale, CARD_YAW, CARD_ELEVATION, to_ground=True,
                              textures=self.red if red else None)
        return self._draw(unarmed, self._pose(*self.HAPPY), scale, self.happy_yaw, CARD_ELEVATION, to_ground=True)

    HEAD_GROW = 1.3                    # his head in the banner's box (and the icon): all of it, 30% bigger than at the
                                       # scale that fits it whole, its brim reaching the box's sides (the user's pick of
                                       # eleven, H11, December 19, 2026: "maybe like a 30% size up of it all")

    def framed_head(self, size, fill, angle=None):
        if angle is not None:
            return super().framed_head(size, fill, angle)
        head = self.picture("head", round(fitted(self, "head", (fill, fill)) * self.HEAD_GROW, 2))
        frame = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        frame.alpha_composite(head, (int(round((size - head.width) / 2)), int(round((size - head.height) / 2))))
        return frame

    def box_colours(self):
        """The Rat King's colours, its biome's (like the Emberdactyl's box: the same background as the other boss of
        Blightwood); the border and the glow round it his own green."""
        edge = biome_colour(self.biome, "fog_color")
        return mix(edge, NIGHT, 0.25), mix(edge, colour(RatKing.glow), 0.5)


# The bosses in the game, in the order their boxes come on the banner (a new boss: add its class here).
BOSSES = [CinderColossus, RatKing, Huntsman, Emberdactyl, LordOfTheFlock]
# Their order on the thank-you banner, left to right: its biomes' stretches come in this order (the Emberdactyl flies
# behind the Colossus, the Lord of the Flock hovers behind the Rat King on Blightwood's).
THANKS_ORDER = [Emberdactyl, CinderColossus, RatKing, LordOfTheFlock, Huntsman]


def fitted(boss, kind, box, probe=4, angle=None):
    """The scale (pixels a texture pixel, a whole number so the pixels stay crisp) that fits that picture in the box."""
    size = boss.picture(kind, probe, angle).size
    return max(1, int(probe * min(box[0] / size[0], box[1] / size[1])))


# ------------------------------------------------------------------------------------------------- drawing

def radial(w, h, centre, edge, power=1.6, reach=0.75):
    """A w x h picture going from `centre` in the middle to `edge` at the sides."""
    ys, xs = np.mgrid[0:h, 0:w]
    t = np.clip(1.0 - np.hypot((xs - w / 2) / w, (ys - h * 0.45) / h) / reach, 0.0, 1.0) ** power
    c, e = np.array(centre, dtype=float), np.array(edge, dtype=float)
    rgb = e + (c - e) * t[..., None]
    return Image.fromarray(np.dstack([np.round(rgb).astype(np.uint8), np.full((h, w), 255, np.uint8)]), "RGBA")


def night(w, h, centre=None):
    """The night background: near-black at the edges, a deep glow in the middle, and blue dust."""
    image = radial(w, h, mix(NIGHT, centre or mix(DEEP, MAIN, 0.3), 0.8), NIGHT, power=1.7)
    rng = random.Random(DUST_SEED)
    for _ in range(DUST):
        x, y, size = rng.randrange(w), rng.randrange(h), rng.choice((4, 4, 6, 8))
        c = HIGHLIGHT if rng.random() < 0.35 else MAIN
        image.alpha_composite(Image.new("RGBA", (size, size), c + (rng.randint(70, 170),)), (x, y))
    return image


def glow(shape, colour_, radius, strength):
    alpha = shape.split()[3].filter(ImageFilter.GaussianBlur(radius))
    alpha = alpha.point(lambda a: int(min(255, a * strength * 1.6)))
    layer = Image.new("RGBA", shape.size, colour_ + (0,))
    layer.putalpha(alpha)
    return layer


def text_mask(text, pixel):
    """The text in the blocky letters: a mask (L), each letter pixel `pixel` image pixels."""
    cols = []
    for i, ch in enumerate(text):
        if ch == " ":
            cols.extend([None] * SPACE)
            continue
        rows = GLYPHS[ch]
        cols.extend([[rows[r][c] == "#" for r in range(7)] for c in range(len(rows[0]))])
        if i + 1 < len(text) and text[i + 1] != " ":
            cols.append(None)
    mask = Image.new("L", (len(cols) * pixel, 7 * pixel), 0)
    for c, col in enumerate(cols):
        if col:
            for r in range(7):
                if col[r]:
                    mask.paste(255, (c * pixel, r * pixel, (c + 1) * pixel, (r + 1) * pixel))
    return mask


def stone_title(text, pixel, depth):
    """Blocky letters made of the portal frame's stone, standing out with a dark side, a blue rim and a glow."""
    mask = text_mask(text, pixel)
    w, h = mask.size
    pad = 40
    out = Image.new("RGBA", (w + 2 * pad, h + depth + 2 * pad), (0, 0, 0, 0))
    full = Image.new("L", out.size, 0)
    for d in range(depth + 1):
        full.paste(255, (pad, pad + d), mask)
    # the glow and the bright rim round the letters and their side
    rim = full.filter(ImageFilter.MaxFilter(7))
    rim_layer = Image.new("RGBA", out.size, HIGHLIGHT + (0,))
    rim_layer.putalpha(rim)
    out.alpha_composite(glow(rim_layer, MAIN, 22, 0.9))
    out.alpha_composite(rim_layer)
    # the dark side
    for d in range(depth, 0, -1):
        side = Image.new("RGBA", out.size, mix(DEEP, NIGHT, 0.55 + 0.4 * d / depth) + (0,))
        shifted = Image.new("L", out.size, 0)
        shifted.paste(255, (pad, pad + d), mask)
        side.putalpha(shifted)
        out.alpha_composite(side)
    # the face: the frame's stone, a block of it per letter pixel, each turned its own way
    tile = Image.open(FRAME_TEXTURE).convert("RGBA").crop((0, 0, 16, 16)).resize((pixel, pixel), Image.NEAREST)
    face = Image.new("RGBA", mask.size, (0, 0, 0, 0))
    for y in range(0, h, pixel):
        for x in range(0, w, pixel):
            face.paste(tile.rotate(90 * ((x // pixel * 7 + y // pixel * 3) % 4)), (x, y))
    # a lighter top edge on each letter
    edge = max(2, pixel // 8)
    above = Image.new("L", mask.size, 0)
    above.paste(mask, (0, edge))
    top = Image.composite(Image.new("L", mask.size, 0), mask, above)
    face.alpha_composite(Image.composite(Image.new("RGBA", mask.size, HIGHLIGHT + (110,)),
                                         Image.new("RGBA", mask.size, (0, 0, 0, 0)), top))
    face.putalpha(mask)
    out.alpha_composite(face, (pad, pad))
    return out


def label(text, pixel, colour_):
    """A short label in the blocky letters, with a dark outline."""
    mask = text_mask(text, pixel)
    pad = pixel + 4
    out = Image.new("RGBA", (mask.width + 2 * pad, mask.height + 2 * pad), (0, 0, 0, 0))
    outline = Image.new("L", out.size, 0)
    outline.paste(mask, (pad, pad))
    outline = outline.filter(ImageFilter.MaxFilter(2 * (pixel // 2) + 1))
    dark = Image.new("RGBA", out.size, NIGHT + (0,))
    dark.putalpha(outline)
    out.alpha_composite(dark, (0, pixel // 2))
    out.alpha_composite(dark)
    fill = Image.new("RGBA", mask.size, colour_ + (255,))
    fill.putalpha(mask)
    out.alpha_composite(fill, (pad, pad))
    return out


def place(canvas, image, centre_x, top=None, bottom=None):
    y = top if top is not None else bottom - image.height
    canvas.alpha_composite(image, (int(centre_x - image.width / 2), int(y)))


def bordered(inside, border):
    """A box: its inside with a border round it."""
    box = Image.new("RGBA", (inside.width + 2 * BOX_BORDER, inside.height + 2 * BOX_BORDER), border + (255,))
    box.alpha_composite(inside, (BOX_BORDER, BOX_BORDER))
    return box


def boss_box(boss):
    """A boss's box: its biome's colours, its head in 3D, a border in its own colour."""
    edge, centre = boss.box_colours()
    inside = radial(BOX, BOX, centre, edge, power=1.3, reach=0.8)
    shadow = boss.framed_head(BOX, int(BOX * HEAD_FILL))
    inside.alpha_composite(glow(shadow, (0, 0, 0), 8, 0.6), (0, 6))
    inside.alpha_composite(shadow)
    return bordered(inside, mix(colour(boss.glow), WHITE, 0.15))


def mystery_box():
    """A boss still to come: a black box with a question mark."""
    inside = radial(BOX, BOX, MYSTERY_EDGE, MYSTERY_BACK, power=1.3, reach=0.8)
    mark = label("?", MYSTERY_PIXEL, MYSTERY_MARK)
    place(inside, mark, BOX / 2, top=(BOX - mark.height) / 2)
    return bordered(inside, MYSTERY_BORDER)


def banner(bosses):
    boxes = [boss_box(b) for b in bosses] + [mystery_box() for _ in range(BOSS_SLOTS - len(bosses))]
    side = BOX + 2 * BOX_BORDER
    rows = [boxes[i:i + BOXES_PER_ROW] for i in range(0, len(boxes), BOXES_PER_ROW)]
    image = night(BANNER_W, BOX_TOP + len(rows) * (side + BOX_GAP) - BOX_GAP + BANNER_MARGIN)
    place(image, stone_title(TITLE, TITLE_PIXEL, TITLE_DEPTH), BANNER_W / 2, top=TITLE_TOP - 40)
    for r, row in enumerate(rows):
        width = len(row) * side + (len(row) - 1) * BOX_GAP
        x = (BANNER_W - width) / 2
        y = BOX_TOP + r * (side + BOX_GAP)
        for i, box in enumerate(row):
            lit = i + r * BOXES_PER_ROW < len(bosses)
            layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
            layer.alpha_composite(box, (int(x + i * (side + BOX_GAP)), int(y)))
            if lit:
                image.alpha_composite(glow(layer, colour(bosses[i + r * BOXES_PER_ROW].glow), 18, 0.5))
            image.alpha_composite(layer)
    return image


def card(boss):
    """A boss's own picture: its name and its looks (each named under it), on its biome's colours."""
    edge, centre = boss.box_colours()
    image = night(CARD_W, CARD_H, centre=centre)
    tint = colour(boss.glow)
    place(image, label(boss.name, CARD_TITLE_PIXEL, tint), CARD_W / 2, top=30)
    scale = min(fitted(boss, kind, boss.card_box) for kind in boss.poses)
    if boss.card_grow != 1.0:
        scale = round(scale * boss.card_grow, 2)
    baseline = CARD_H - 120
    pictures = [boss.picture(kind, scale) for kind in boss.poses]
    if len(boss.poses) == 2:
        centres = [TWO_POSE_CENTRES[0] - boss.thirds_spread, TWO_POSE_CENTRES[1] + boss.thirds_spread]
    elif boss.centres == EVEN_GAPS:
        # the same room at the picture's sides as between its figures, whatever their widths
        gap, x, centres = (CARD_W - sum(p.width for p in pictures)) / (len(pictures) + 1), 0.0, []
        for picture in pictures:
            x += gap
            centres.append((x + picture.width / 2) / CARD_W)
            x += picture.width
    else:
        centres = boss.centres or [(i + 0.5) / len(boss.poses) for i in range(len(boss.poses))]
    for kind, picture, share in zip(boss.poses, pictures, centres):
        cx = CARD_W * share
        layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
        place(layer, picture, cx, bottom=baseline)
        pose_tint = colour(boss.pose_glows[kind]) if kind in boss.pose_glows else tint
        image.alpha_composite(glow(layer, pose_tint, 26, 0.55))
        image.alpha_composite(layer)
        place(image, label(kind, CARD_LABEL_PIXEL, WHITE), cx, top=baseline + 28)
    return image


def block_texture(name, size):
    """A Dross block's texture (its first 16 x 16 frame) at size x size pixels, crisp; with its glow on it, if it has
    one (full-bright: a plant's embers or blossom)."""
    image = Image.open(BLOCKS / f"{name}.png").convert("RGBA").crop((0, 0, 16, 16))
    if (BLOCKS / f"{name}_glow.png").exists():
        image.alpha_composite(Image.open(BLOCKS / f"{name}_glow.png").convert("RGBA").crop((0, 0, 16, 16)))
    return image.resize((size, size), Image.NEAREST)


def thanks(bosses):
    """The thank-you banner (the user's request, October 24, 2026): THANK YOU! in the portal frame's stone, and the
    bosses happy (the Colossus's eyes upside-down U's, the Rat King and the Huntsman waving, the Emberdactyl's wings
    flung up and its eyes upside-down U's, the Lord of the Flock laughing), each on its own biome's ground: its block
    over a row of Duskstone, a plant of its biome either side. The ground is split into equal stretches, one a biome,
    each boss on the ground in the middle of its biome's. They stand at one scale, the tallest THANKS_FIGURE_H tall; a
    boss too big for that (`own_scale`) is fitted on its own; one that flies (`behind`: the Emberdactyl) flies behind
    them all over the boss it's `over`, and one that hovers (`hovers_by`: the Lord of the Flock) hovers behind the boss
    it's by, at the others' scale."""
    w, b = BANNER_W, THANKS_BLOCK
    top = THANKS_TOP + THANKS_ROOM_H             # the ground's top
    image = night(w, top + 2 * b)
    standing = [boss for boss in bosses if not boss.behind and not boss.hovers_by]
    hovering = [boss for boss in bosses if boss.hovers_by]
    biomes = []
    for boss in standing:
        if boss.ground not in biomes:
            biomes.append(boss.ground)
    stretch = w / len(biomes)
    centre = {}
    for k, ground in enumerate(biomes):
        here = [boss for boss in standing if boss.ground == ground]
        for j, boss in enumerate(here):
            centre[type(boss)] = stretch * (k + (j + 0.5) / len(here))
    for boss in (boss for boss in bosses if boss.behind):
        layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
        place(layer, boss.picture("HAPPY", fitted(boss, "HAPPY", THANKS_BEHIND)), centre.get(boss.over, w / 2),
              bottom=top - THANKS_BEHIND_LIFT)
        image.alpha_composite(glow(layer, colour(boss.glow), 26, 0.55))
        image.alpha_composite(layer)
    place(image, stone_title(THANKS_TITLE, TITLE_PIXEL, TITLE_DEPTH), w / 2, top=TITLE_TOP - 40)
    room = (THANKS_FIGURE_W, THANKS_FIGURE_H)
    # (the bosses standing on the ground set the scale; one hovering behind them is drawn at it whatever its size: the
    # Lord of the Flock fitted in too shrank them all, the user, December 19, 2026: "keep the original aspects")
    scale = min(fitted(boss, "HAPPY", room) for boss in standing if not boss.own_scale)
    figure = {type(boss): boss.picture("HAPPY", fitted(boss, "HAPPY", room) if boss.own_scale else scale)
              for boss in standing + hovering}
    for boss in hovering:
        centre[type(boss)] = centre[boss.hovers_by] + boss.hover_dx
    stone = block_texture("duskstone", b)
    for x in range(0, w, b):
        ground = biomes[min(len(biomes) - 1, int((x + b / 2) // stretch))]
        width = min(b, w - x)
        image.alpha_composite(block_texture(ground[0], b).crop((0, 0, width, b)), (x, top))
        image.alpha_composite(stone.crop((0, 0, width, b)), (x, top + b))
    # a biome's plants: one either side of its stretch, half way between its end and the nearest of its bosses
    for k, ground in enumerate(biomes):
        here = [boss for boss in standing + hovering if boss.ground == ground]
        inner = (min(centre[type(boss)] - figure[type(boss)].width / 2 for boss in here),
                 max(centre[type(boss)] + figure[type(boss)].width / 2 for boss in here))
        for end, edge in ((k * stretch, inner[0]), ((k + 1) * stretch, inner[1])):
            place(image, block_texture(ground[1], b), end + (edge - end) * THANKS_PLANTS, bottom=top + 2)

    def stand(boss, lift, shadow_alpha):
        cx, pic = centre[type(boss)], figure[type(boss)]
        shadow = Image.new("RGBA", image.size, (0, 0, 0, 0))
        ImageDraw.Draw(shadow).ellipse((cx - pic.width * 0.4, top + THANKS_FEET - 14,
                                        cx + pic.width * 0.4, top + THANKS_FEET + 10), fill=(0, 0, 0, shadow_alpha))
        image.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(8)))
        layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
        place(layer, pic, cx, bottom=top + THANKS_FEET - lift)
        image.alpha_composite(glow(layer, colour(boss.glow), 26, 0.55))
        image.alpha_composite(layer)

    for boss in hovering:                        # (behind the bosses on the ground: drawn first)
        stand(boss, boss.hover_lift, 90)
    for boss in standing:
        stand(boss, 0, 150)
    return image


def main(argv):
    if "--fresh" in argv and CACHE.exists():
        shutil.rmtree(CACHE)
    OUT.mkdir(exist_ok=True)
    bosses = [cls() for cls in BOSSES]
    banner(bosses).convert("RGB").save(OUT / "dross_banner.png")
    print(f"draw_page_art: {OUT / 'dross_banner.png'}")
    for boss in (boss for boss in bosses if boss.poses):   # (a boss with no poses has no picture of its own yet)
        path = OUT / ("boss_" + boss.name.lower().replace(" ", "_") + ".png")
        card(boss).convert("RGB").save(path)
        print(f"draw_page_art: {path}")
    thanks([next(b for b in bosses if type(b) is cls) for cls in THANKS_ORDER]).convert("RGB").save(OUT / "thank_you.png")
    print(f"draw_page_art: {OUT / 'thank_you.png'}")


if __name__ == "__main__":
    main(sys.argv[1:])
