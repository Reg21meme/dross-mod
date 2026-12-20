"""The mechanical part of porting Dross's Java from Minecraft 1.20.1 to 1.21.1 (PORT_PLAN.md, stage 1a).

Run from the project folder:  python tools/port/mc_1_21.py
It rewrites src/main/java in place and prints what it changed. Safe to run twice (it finds nothing the second time).
  - new ResourceLocation(a, b)  ->  ResourceLocation.fromNamespaceAndPath(a, b)
    new ResourceLocation(s)     ->  ResourceLocation.parse(s)
  - GeckoLib 4.9's packages: software.bernie.geckolib.core.* moved up a level; CoreGeoBone is GeoBone,
    CoreGeoModel is GeoModel.
"""
import io, os, re, sys

ROOT = os.path.join("src", "main", "java")

GECKO = [
    ("software.bernie.geckolib.core.animatable.model.CoreGeoBone", "software.bernie.geckolib.cache.object.GeoBone"),
    ("software.bernie.geckolib.core.animatable.model.CoreGeoModel", "software.bernie.geckolib.model.GeoModel"),
    ("software.bernie.geckolib.core.object.PlayState", "software.bernie.geckolib.animation.PlayState"),
    ("software.bernie.geckolib.core.state.", "software.bernie.geckolib.animation.state."),
    ("software.bernie.geckolib.core.animation.", "software.bernie.geckolib.animation."),
    ("software.bernie.geckolib.core.animatable.", "software.bernie.geckolib.animatable."),
]


def split_args(s, start):
    """s[start] is just after '('. Returns (index of the matching ')', number of top-level arguments)."""
    depth, i, args, any_text = 0, start, 1, False
    while i < len(s):
        c = s[i]
        if c in "\"'":
            q = c; i += 1
            while s[i] != q:
                i += 2 if s[i] == "\\" else 1
            any_text = True
        elif c in "([{":
            depth += 1; any_text = True
        elif c in ")]}":
            if depth == 0:
                return i, (args if any_text else 0)
            depth -= 1
        elif c == "," and depth == 0:
            args += 1
        elif not c.isspace():
            any_text = True
        i += 1
    raise ValueError("unbalanced")


def resource_locations(t):
    out, pos, n = [], 0, 0
    pat = re.compile(r"new\s+ResourceLocation\s*\(")
    while True:
        m = pat.search(t, pos)
        if not m:
            out.append(t[pos:]); break
        end, nargs = split_args(t, m.end())
        out.append(t[pos:m.start()])
        out.append("ResourceLocation.fromNamespaceAndPath(" if nargs == 2 else "ResourceLocation.parse(")
        pos = m.end(); n += 1
    return "".join(out), n


SIMPLE = [
    ("import net.minecraftforge.gametest.PrefixGameTestTemplate;", "import net.minecraftforge.gametest.GameTestDontPrefix;"),
    ("@PrefixGameTestTemplate(false)", "@GameTestDontPrefix"),
    ("import net.minecraft.world.level.pathfinder.BlockPathTypes;", "import net.minecraft.world.level.pathfinder.PathType;"),
    ("import net.minecraft.world.level.chunk.ChunkStatus;", "import net.minecraft.world.level.chunk.status.ChunkStatus;"),
]
WORDS = [
    (r"\bBlockPathTypes\b", "PathType"),
    (r"\.setSecondsOnFire\(", ".igniteForSeconds("),
    (r"\bsetSecondsOnFire\(", "igniteForSeconds("),
    (r"Operation\.ADDITION\b", "Operation.ADD_VALUE"),
    (r"Operation\.MULTIPLY_BASE\b", "Operation.ADD_MULTIPLIED_BASE"),
    (r"Operation\.MULTIPLY_TOTAL\b", "Operation.ADD_MULTIPLIED_TOTAL"),
]


def synched_data(t):
    """defineSynchedData() -> defineSynchedData(SynchedEntityData.Builder builder), its defines on the builder."""
    key = "void defineSynchedData()"
    n = 0
    while key in t:
        i = t.index(key)
        b = t.index("{", i)
        depth, j = 0, b
        while True:
            if t[j] == "{": depth += 1
            elif t[j] == "}":
                depth -= 1
                if depth == 0: break
            j += 1
        body = t[b:j]
        body = body.replace("super.defineSynchedData();", "super.defineSynchedData(builder);")
        body = re.sub(r"(this\.)?entityData\.define\(", "builder.define(", body)
        t = t[:i] + "void defineSynchedData(SynchedEntityData.Builder builder)" + t[i + len(key):b] + body + t[j:]
        n += 1
    if n and "import net.minecraft.network.syncher.SynchedEntityData;" not in t:
        t = re.sub(r"(^package [^;]+;\r?\n)", r"\1\nimport net.minecraft.network.syncher.SynchedEntityData;", t, count=1, flags=re.M)
    return t, n


def main():
    total = {"rl": 0, "gecko": 0, "files": 0}
    for d, _, fs in os.walk(ROOT):
        for f in fs:
            if not f.endswith(".java"):
                continue
            p = os.path.join(d, f)
            t = io.open(p, encoding="utf-8", newline="").read()
            o = t
            t, n = resource_locations(t)
            total["rl"] += n
            for a, b in GECKO:
                c = t.count(a); total["gecko"] += c; t = t.replace(a, b)
            for a, b in SIMPLE:
                t = t.replace(a, b)
            for a, b in WORDS:
                t = re.sub(a, b, t)
            t, n = synched_data(t)
            total["synched"] = total.get("synched", 0) + n
            t = re.sub(r"\bCoreGeoBone\b", "GeoBone", t)
            t = re.sub(r"\bCoreGeoModel\b", "GeoModel", t)
            if t != o:
                io.open(p, "w", encoding="utf-8", newline="").write(t); total["files"] += 1
    print(total)


if __name__ == "__main__":
    main()
