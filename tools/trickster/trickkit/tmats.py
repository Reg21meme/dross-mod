"""
The trickster candidates' materials: the Plague Necromancer's colours (BOSS_GUIDE.md: poison green, decaying reds and
bone beige) and Blightwood's own: its rotten black wood, mould, bog mud, Blightcap caps (deep green with beige spots),
and the dead fields' rotting straw and burlap. Never the Dross's electric blue.

Built on the Blightwood candidates' kit (tools/blight/blightkit/bmats.py: its palettes and painters, which reuse the
fire and Rimefall kits'). Each factory returns a painter: texels -> colour, alpha (255 solid, 0 a hole, anything between
see-through: the mod's "clear" pass) and glow (drawn full-bright on top). New here: hay bales, bundled stalks, motley
diamonds, stripes, cracked porcelain and woven straw, all with mould instead of frost.
"""
import numpy as np

from blightkit import bmats as B
from kit import noise
from kit.paint import bevel, palette, pick, rgba
from firekit import fmats as F
from rimekit import mats as M
from rimekit.mats import _box_frame, _centres, _factory, _out, _outline, _shade, _speck

# ---------------------------------------------------------------- palettes (dark to light)

TOXIC = B.TOXIC                    # glowing poison green
TOXIC_DIM = B.TOXIC_DIM
OOZE = B.OOZE
ROT = B.ROT                        # rotting Blightcap red
ROT_PALE = B.ROT_PALE
BONE = B.BONE                      # Blightcap stem beige
BONE_DARK = B.BONE_DARK
MOLD = B.MOLD
MOLD_PALE = B.MOLD_PALE
BOG = B.BOG
CAP_GREEN = B.CAP_GREEN
SPOT = B.SPOT
BURLAP = B.BURLAP
STRAW = B.STRAW
WOOD_ROT = B.WOOD_ROT
RUST = B.RUST
IRON = B.IRON
EYE_TOXIC = B.EYE_TOXIC
EYE_RED = B.EYE_RED
EYE_AMBER = B.EYE_AMBER
FEATHER_BLACK = B.FEATHER_BLACK
FLESH = B.FLESH
WITCH_ROBE = B.WITCH_ROBE
STRAW_DEAD = palette("#2c2516", "#3d331e", "#4f4428", "#625533", "#76683f", "#8b7d4e")    # grey-brown dead straw
BURLAP_DARK = palette("#1c1810", "#282217", "#352d1f", "#433928", "#524632", "#63563e")
SOOT = palette("#0b0a0a", "#131211", "#1b1918", "#252220", "#302c29", "#3d3834")          # a black coat, faded
COAT_GREEN = palette("#121610", "#1a2016", "#232b1d", "#2e3826", "#3a4630", "#4a573c")    # a mouldering green coat
BLOOD = palette("#2a0605", "#3f0b08", "#560f0b", "#6e1610", "#871f16", "#a02c1f")         # old red ribbons, rags
PLANK = palette("#1d1812", "#29221a", "#362d22", "#45392c", "#554737", "#685744")         # weathered wood
PORCELAIN = palette("#7d7464", "#988f7d", "#b2a995", "#c8c0ab", "#dad3c0", "#e9e3d3")     # yellowed porcelain
GOURD = palette("#2c1d0e", "#422b13", "#5a3a19", "#734b20", "#8c5e2a", "#a47436")         # a rotten gourd's rind
WEED = palette("#1a1d10", "#252a16", "#31381c", "#3f4823", "#4f5a2c", "#626e37")          # dead weeds and thistles
THISTLE = palette("#2c1830", "#3d2142", "#4f2b55", "#623869", "#76477d", "#8c5a92")      # a thistle's faded purple
CROW_GREY = palette("#232421", "#2f302c", "#3c3d38", "#4b4c46", "#5c5d56", "#6f7068")
BEAK = palette("#141413", "#1e1e1c", "#2a2a27", "#373733", "#45453f")
COAL = palette("#060605", "#0d0c0b", "#151412", "#1e1c19", "#282521")
SLUDGE = B.SLUDGE
MOUTH = M.MOUTH

# ---------------------------------------------------------------- the Blightwood kit's painters


def cloth(pal, seed=25, folds=1.0, ragged=0.0, holes=0.0):
    return B.cloth(pal, seed=seed, folds=folds, ragged=ragged, holes=holes)


def shag(pal=STRAW, seed=45, strand=1.0, ragged=1.0):
    """Hanging straw, hair or a shaggy skirt: strands down each box, light at the tips, a ragged end."""
    return B.shag(pal, seed=seed, strand=strand, ragged=ragged)


def wood(pal=PLANK, seed=23, plank=4.0, axis=0):
    return B.wood(pal, seed=seed, plank=plank, axis=axis)


def rotwood(seed=317, cracks=0.15):
    """Rotten black wood, the cracks in its grain glowing faintly green."""
    return B.rotwood(seed=seed, cracks=cracks)


def solid(pal, seed=5, idx=2.5, grain=1.0):
    return B.solid(pal, seed=seed, idx=idx, grain=grain)


def fur(pal, seed=1, strand=3.0):
    return B.fur(pal, seed=seed, strand=strand)


def feathers(pal=FEATHER_BLACK, seed=27):
    return B.feathers(pal, seed=seed)


def metal(pal=IRON, seed=21, rust=0.6):
    return B.metal(pal, seed=seed, rust=rust)


def bone(pal=BONE, seed=19, cracks=0.2):
    return B.bone(pal, seed=seed, cracks=cracks)


def skin(pal, seed=305, mottle=1.2, scars=0.0):
    return B.skin(pal, seed=seed, mottle=mottle, scars=scars)


def glowing(pal=TOXIC, seed=33, base_pal=None):
    return B.glowing(pal, seed=seed, base_pal=base_pal)


def eye(pal=EYE_TOXIC, seed=35):
    """A small glowing eye (a box that glows all over)."""
    return B.eye_dot(pal, seed=seed)


def eye_disc(iris=EYE_TOXIC, seed=333, pupil="slit", pupil_size=0.32, glow=230.0):
    return B.eye(iris=iris, seed=seed, pupil=pupil, pupil_size=pupil_size, glow=glow)


def mouth(seed=39):
    return B.mouth(seed)


def teeth(seed=341):
    return B.teeth(seed)


def ooze(seed=301, crust=0.0):
    return B.ooze(seed=seed, crust=crust)


def rot_flesh(seed=303, cracks=0.35, cell=6.0, width=0.55):
    return B.rot_flesh(seed=seed, cracks=cracks, cell=cell, width=width)


def slime(seed=325, alpha=(70, 150)):
    return B.slime(seed=seed, alpha=alpha)


def cap(seed=373, density=0.55, cell=5.5):
    """A Blightcap's cap: deep poison green with beige spots."""
    return B.cap_paint(seed=seed, cell=cell, density=density)


def rot_cap(seed=375):
    return B.rot_cap_paint(seed=seed)


def stem(seed=349):
    return B.stem(seed)


def gills(seed=351):
    return B.gills(seed)


def pustules(pal, seed=377, cell=5.0, radius=0.3, density=0.45):
    return B.pustules(pal, seed=seed, cell=cell, radius=radius, density=density)


def spotted(pal, spot_pal=SPOT, seed=371, cell=6.0, radius=0.32, density=0.6, glow_pal=None):
    return B.spotted(pal, spot_pal, seed=seed, cell=cell, radius=radius, density=density, glow_pal=glow_pal)


def mold_over(tx, col, amount, seed):
    """Grey-green mould settled in patches on whatever faces up and on the box edges (Blightwood's frost)."""
    if amount <= 0:
        return col
    n = noise.fbm(noise.warp(tx.Pw, 1.2, 6.0, seed), 3.5, 3, seed + 1)
    up = tx.Nw[:, 1] > 0.3
    patch = (n < 0.18 + amount * 0.45) & (up | (tx.edge < 0.8))
    mk = 2.2 + (noise.fbm(tx.Pw, 1.5, 2, seed + 2) - 0.5) * 2.2
    return np.where(patch[:, None], col * 0.3 + pick(MOLD_PALE, mk) * 0.7, col)


def woven(pal=STRAW, seed=121, strand=2.0, holes=0.0, mold=0.25):
    """Woven straw (a corn dolly, a basket): the fire kit's wicker with no scorch, mouldering."""
    base = F.wicker(pal, seed=seed, strand=strand, holes=holes, scorch=0.0)

    def paint(tx):
        out = base(tx)
        out["color"] = mold_over(tx, out["color"], mold, seed + 9)
        return out

    paint.opaque = holes <= 0
    return paint


# ---------------------------------------------------------------- new painters


@_factory(True)
def hay(pal=STRAW, seed=401, axis=0, bands=(0.25, 0.75), band_pal=BURLAP_DARK, mold=0.4, rot=0.35):
    """
    A rotting hay bale: straws running along the box's own `axis` (0 x, 2 z), each its own shade, with twine bands
    across it at `bands` (shares of its length), darker cut ends, black rot seeping up from below (`rot`) and mould on
    top.
    """

    def paint(tx):
        q, size = _box_frame(tx)
        along = q[:, axis]
        across = q[:, 1] + q[:, 2 - axis] * 0.37
        strand = np.floor(across / 1.0)
        sh = noise.hash_float(strand, np.floor(along / 5.0), tx.cube_index.astype(float), seed) - 0.5
        k = 2.9 + sh * 1.8 + (noise.fbm(tx.Pw, 2.0, 2, seed + 1) - 0.5) * 0.8 + _shade(tx) * 0.6
        ends = np.abs(tx.N[:, axis]) > 0.5
        k = np.where(ends, 1.8 + (_speck(tx.P, seed + 2) - 0.5) * 1.6, k)
        col = pick(pal, k)
        length = np.maximum(size[:, axis], 1.0)
        rel = along / length
        band = np.zeros(tx.n, dtype=bool)
        for b in bands:
            band |= np.abs(rel - b) * length < 0.75
        col = np.where((band & ~ends)[:, None], pick(band_pal, 2.4 + sh), col)
        if rot > 0:
            low = 1.0 - np.clip(q[:, 1] / np.maximum(size[:, 1], 1.0), 0.0, 1.0)
            r = noise.fbm(noise.warp(tx.Pw, 1.0, 6.0, seed + 4), 4.0, 3, seed + 5)
            rotted = r < low * rot * 1.6
            col = np.where(rotted[:, None], pick(BOG, 1.4 + r * 3.0), col)
        col = _outline(tx, col, 0.12)
        col = mold_over(tx, col, mold, seed + 3)
        return _out(tx, col)

    return paint


@_factory(True)
def stalks(pal=STRAW_DEAD, seed=411, strand=1.0, bands=(), band_pal=BURLAP_DARK, mold=0.25, root=1.4, tip=3.8):
    """
    Bundled stalks (a sheaf, a body of dead grain): strands running along each box's own y, each its own shade, darker
    at the box's bottom; twine wound round at `bands` (shares of the box's height, from its bottom).
    """

    def paint(tx):
        q, size = _box_frame(tx)
        h = np.clip(q[:, 1] / np.maximum(size[:, 1], 1.0), 0.0, 1.0)
        across = np.where(np.abs(tx.N[:, 0]) > 0.5, q[:, 2], q[:, 0])
        sid = np.floor(across / strand)
        sh = noise.hash_float(sid, tx.cube_index.astype(float), np.round(tx.N[:, 0] * 2 + tx.N[:, 2] * 3), seed) - 0.5
        k = root + (tip - root) * h + sh * 1.8 + (noise.fbm(tx.Pw, 2.0, 2, seed + 1) - 0.5) * 0.8
        ends = np.abs(tx.N[:, 1]) > 0.5
        k = np.where(ends, 1.6 + (_speck(tx.P, seed + 2) - 0.5) * 1.4, k)
        col = pick(pal, k)
        band = np.zeros(tx.n, dtype=bool)
        for b in bands:
            band |= np.abs(h - b) * np.maximum(size[:, 1], 1.0) < 0.8
        col = np.where((band & ~ends)[:, None], pick(band_pal, 2.6 + sh), col)
        col = _outline(tx, col, 0.1)
        col = mold_over(tx, col, mold, seed + 3)
        return _out(tx, col)

    return paint


@_factory(True)
def motley(pals, seed=421, cell=5.0, trim=None, mold=0.12):
    """
    A jester's motley: diamonds `cell` units across (laid out in the posed model's space, so they run on across boxes),
    taking turns through `pals`; a thin dark seam between them, or a `trim` palette along the seams.
    """

    def paint(tx):
        P = tx.Pw
        horiz = np.where(np.abs(tx.Nw[:, 0]) > 0.5, P[:, 2], P[:, 0])
        u = (horiz + P[:, 1]) / cell
        v = (horiz - P[:, 1]) / cell
        iu = np.floor(u)
        iv = np.floor(v)
        which = ((iu + iv) % len(pals)).astype(int)
        fu = u - iu
        fv = v - iv
        k = 2.8 + (noise.fbm(P, 2.0, 2, seed) - 0.5) * 0.9 + _shade(tx) * 0.6
        k = k + np.sin((fu + fv) * np.pi) * 0.25
        cols = np.stack([pick(p, k) for p in pals])
        col = cols[which, np.arange(tx.n)]
        seam = (np.minimum(fu, 1.0 - fu) < 0.06) | (np.minimum(fv, 1.0 - fv) < 0.06)
        seam_col = pick(trim, k + 0.6) if trim is not None else col * 0.55
        col = np.where(seam[:, None], seam_col, col)
        col = _outline(tx, col, 0.1)
        col = mold_over(tx, col, mold, seed + 1)
        return _out(tx, col)

    return paint


@_factory(True)
def stripes(pals, seed=431, width=3.0, axis=1, mold=0.1):
    """Knitted stripes across each box's own `axis` (a scarf, stockings): bands `width` units, taking turns."""

    def paint(tx):
        q, size = _box_frame(tx)
        band = np.floor(q[:, axis] / width).astype(int) % len(pals)
        knit = np.sin(q[:, 0] * 2.2 + q[:, 2] * 2.2) * 0.3 + np.sin(q[:, 1] * 3.1) * 0.15
        k = 2.8 + knit + (noise.fbm(tx.P, 2.0, 2, seed) - 0.5) * 0.9 + _shade(tx) * 0.6
        cols = np.stack([pick(p, k) for p in pals])
        col = cols[band, np.arange(tx.n)]
        col = _outline(tx, col, 0.12)
        col = mold_over(tx, col, mold, seed + 1)
        return _out(tx, col)

    return paint


@_factory(True)
def porcelain(pal=PORCELAIN, seed=441, crackle=0.5, mold=0.05):
    """Yellowed porcelain (a mask, a doll's face): smooth and pale, a soft shine, fine dark crazing (`crackle`)."""

    def paint(tx):
        cen = _centres(tx)
        k = 3.6 + (noise.fbm(tx.Pw, 3.0, 2, seed) - 0.5) * 0.6 + _shade(tx) * 0.5
        k = k + bevel(tx.P, tx.N, cen, 1.0) * 0.6
        col = pick(pal, k)
        if crackle > 0:
            _i1, _i2, border, _f, _c = noise.voronoi(noise.warp(tx.Pw, 1.2, 6.0, seed + 1), 3.5, seed + 2)
            crack = border < 0.06 * (0.5 + crackle)
            col = np.where(crack[:, None], pick(pal, np.full(tx.n, 0.8)), col)
        col = _outline(tx, col, 0.08)
        col = mold_over(tx, col, mold, seed + 3)
        return _out(tx, col)

    return paint


def painted(pal, seed=451, idx=3.0):
    """Paint on a face (a mask's grin, a puppet's cheeks): flat colour, no outline, so neighbours blend."""
    return M.solid(pal, idx=idx, seed=seed, grain=0.5, bev=0.2, outline=0.0, frost_amount=0.0)


def single(color, seed=461, glow=False):
    """One colour (a tiny accent): `color` a hex string; `glow` full-bright."""
    p = palette(color, color, color)
    return M.glowing(p, seed=seed, base_pal=p) if glow else M.solid(p, idx=1.0, seed=seed, grain=0.2, outline=0.0)


def glass(pal=F.GLASS_GREEN, alpha=(110, 200), seed=471):
    """Greenish glass (a lantern's pane, a mirror's back)."""
    return F.glass(pal, alpha=alpha, seed=seed)


def mirror(seed=481):
    """A dark old mirror: silvered glass gone grey-green, spotted, with a faint glow (see-through)."""
    pal = palette("#2a3328", "#3a4636", "#4e5c48", "#66765e", "#839479", "#a8b8a0")
    return F.glass(pal, alpha=(170, 230), seed=seed, glow_pal=TOXIC, glow_alpha=40.0, crack_glow=0.6)
