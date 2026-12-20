"""The second batch of mechanical changes for the 1.21.1 port (PORT_PLAN.md, stage 1a). Run after mc_1_21.py:
    python tools/port/mc_1_21_b.py
Safe to run twice. Each change is one Minecraft 1.21 or GeckoLib 4.9 signature change, done the same way everywhere:
  - GeckoLib's render methods take one packed ARGB colour (int) where they took float red, green, blue, alpha.
    A method that took the four floats now takes `int colour` and works the four floats out of it first, so its
    body is unchanged; a call passing four floats passes FastColor.ARGB32.colorFromFloat(a, r, g, b).
  - SavedData: save(CompoundTag) takes the registries too, and DimensionDataStorage.computeIfAbsent takes a
    SavedData.Factory.
  - finalizeSpawn and ForgeEventFactory.onFinalizeSpawn lose their last CompoundTag argument.
  - Overrides whose parameters changed: canBeLeashed(), getBaseExperienceReward(), isPathfindable(state, type),
    getCloneItemStack(LevelReader...), isValidBonemealTarget without its boolean, appendHoverText with an
    Item.TooltipContext, getDefaultGravity(), getUseDuration(stack, entity).
"""
import io, os, re

ROOT = os.path.join("src", "main", "java")

# GeckoLib method -> how many arguments it takes in 4.9 (where the last one is the packed colour).
GECKO_COLOUR = {
    "actuallyRender": 11, "createVerticesOfQuad": 7, "postRender": 10, "preRender": 10, "reRender": 10,
    "renderChildBones": 11, "renderCube": 6, "renderCubesOfBone": 6, "renderFinal": 9, "renderRecursively": 11,
}


def matching(t, i, open_c="(", close_c=")"):
    """t[i] is an opening bracket; returns the index of its match, skipping strings and chars."""
    depth = 0
    while i < len(t):
        c = t[i]
        if c in "\"'":
            q = c; i += 1
            while t[i] != q:
                i += 2 if t[i] == "\\" else 1
        elif c == "/" and t[i + 1] == "/":
            i = t.index("\n", i)
        elif c == "/" and t[i + 1] == "*":
            i = t.index("*/", i) + 1
        elif c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    raise ValueError("unbalanced")


def split_top(s):
    """Splits an argument list on its top-level commas."""
    parts, depth, cur, i = [], 0, [], 0
    while i < len(s):
        c = s[i]
        if c in "\"'":
            q = c; j = i + 1
            while j < len(s) and s[j] != q:
                j += 2 if s[j] == "\\" else 1
            if j >= len(s):
                raise ValueError("can't read the arguments")
            cur.append(s[i:j + 1]); i = j + 1; continue
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        if c == "," and depth == 0:
            parts.append("".join(cur)); cur = []
        else:
            cur.append(c)
        i += 1
    if "".join(cur).strip():
        parts.append("".join(cur))
    return parts


def add_import(t, imp):
    line = "import " + imp + ";"
    if line in t:
        return t
    return re.sub(r"(^package [^;]+;\r?\n)", r"\1\n" + line, t, count=1, flags=re.M)


DECL = re.compile(r"(?P<head>(?:public|protected|private)[^;{}()=]*?\b(?P<name>\w+))\s*\((?=[^;{}]*\)\s*(?:throws [\w., ]+)?\{)")
CALL = re.compile(r"\b(?P<name>\w+)\s*\(")


def each_decl(t):
    """Yields (start of params '(', end ')', name, body '{' index) for method declarations, last first."""
    found = []
    for m in DECL.finditer(t):
        p = t.index("(", m.end("name"))
        try:
            q = matching(t, p)
        except Exception:
            continue
        b = t.find("{", q)
        found.append((p, q, m.group("name"), b))
    return reversed(found)


def gecko_colour(t, stats):
    quads = set()
    for p, q, name, b in each_decl(t):
        if name not in GECKO_COLOUR:
            continue
        params = split_top(t[p + 1:q])
        if len(params) != GECKO_COLOUR[name] + 3:
            continue
        last4 = [x.strip().split() for x in params[-4:]]
        if not all(len(x) >= 2 and x[-2] == "float" for x in last4):
            continue
        names = [x[-1] for x in last4]
        quads.add(tuple(names))
        body_end = matching(t, b, "{", "}")
        body = t[b + 1:body_end]
        lines = []
        for var, part in zip(names, ("red", "green", "blue", "alpha")):
            if re.search(r"\b" + var + r"\b", body):
                lines.append("float %s = FastColor.ARGB32.%s(colour) / 255f;" % (var, part))
        new_params = ",".join(params[:-4]) + ", int colour"
        indent = re.match(r"\s*", t[b + 1:]).group(0) if lines else ""
        insert = "".join("\n        " + l for l in lines) if lines else ""
        t = t[:p + 1] + new_params + t[q:b + 1] + insert + t[b + 1:]
        stats["gecko_decl"] += 1
    # calls
    out, pos = [], 0
    for m in CALL.finditer(t):
        name = m.group("name")
        if name not in GECKO_COLOUR or m.start() < pos:
            continue
        p = m.end() - 1
        q = matching(t, p)
        # skip declarations: a type or modifier word right before the name
        before = t[max(0, m.start() - 60):m.start()]
        if re.search(r"(void|public|protected|private|static)\s+$", before):
            continue
        args = split_top(t[p + 1:q])
        if len(args) != GECKO_COLOUR[name] + 3:
            continue
        a4 = [x.strip() for x in args[-4:]]
        if tuple(a4) in quads:
            col = "colour"
        else:
            col = "FastColor.ARGB32.colorFromFloat(%s, %s, %s, %s)" % (a4[3], a4[0], a4[1], a4[2])
        out.append(t[pos:p + 1]); out.append(",".join(args[:-4]) + ", " + col); pos = q
        stats["gecko_call"] += 1
    out.append(t[pos:])
    t = "".join(out)
    if "FastColor.ARGB32" in t:
        t = add_import(t, "net.minecraft.util.FastColor")
    return t


def saved_data(t, stats):
    if "extends SavedData" in t:
        n = len(re.findall(r"public CompoundTag save\(CompoundTag (\w+)\)", t))
        if n:
            t = re.sub(r"public CompoundTag save\(CompoundTag (\w+)\)",
                       r"public CompoundTag save(CompoundTag \1, HolderLookup.Provider registries)", t)
            t = add_import(t, "net.minecraft.core.HolderLookup")
            stats["saved_save"] += n
    out, pos = [], 0
    for m in re.finditer(r"\.computeIfAbsent\(", t):
        p = m.end() - 1
        q = matching(t, p)
        args = split_top(t[p + 1:q])
        if len(args) != 3 or "::load" not in args[0]:
            continue
        loader = args[0].strip().replace("::", ".")
        new = "new SavedData.Factory<>(%s, (tag, registries) -> %s(tag), null),%s" % (args[1].strip(), loader, args[2])
        out.append(t[pos:p + 1]); out.append(new); pos = q
        stats["saved_factory"] += 1
    out.append(t[pos:])
    t = "".join(out)
    if "new SavedData.Factory" in t:
        t = add_import(t, "net.minecraft.world.level.saveddata.SavedData")
    return t


def finalize_spawn(t, stats):
    for p, q, name, b in each_decl(t):
        if name != "finalizeSpawn":
            continue
        params = split_top(t[p + 1:q])
        if len(params) == 5 and "CompoundTag" in params[-1]:
            t = t[:p + 1] + ",".join(params[:-1]) + t[q:]
            stats["finalize_decl"] += 1
    out, pos = [], 0
    for m in re.finditer(r"\b(finalizeSpawn|onFinalizeSpawn)\s*\(", t):
        if m.start() < pos:
            continue
        before = t[max(0, m.start() - 40):m.start()]
        if re.search(r"(SpawnGroupData|void|public|protected)\s+$", before):
            continue
        p = m.end() - 1
        q = matching(t, p)
        args = split_top(t[p + 1:q])
        want = 6 if m.group(1) == "onFinalizeSpawn" else 5
        if len(args) != want:
            continue
        out.append(t[pos:p + 1]); out.append(",".join(args[:-1])); pos = q
        stats["finalize_call"] += 1
    out.append(t[pos:])
    return "".join(out)


def simple_overrides(t, stats):
    before = t
    # canBeLeashed(Player player) -> canBeLeashed(), when the body doesn't use the player
    for p, q, name, b in each_decl(t):
        if name == "canBeLeashed" and t[p + 1:q].strip():
            body = t[b:matching(t, b, "{", "}")]
            var = t[p + 1:q].split()[-1]
            if not re.search(r"\b" + var + r"\b", body):
                t = t[:p + 1] + t[q:]
    t = re.sub(r"public int getExperienceReward\(\)", "protected int getBaseExperienceReward()", t)
    t = re.sub(r"(boolean isPathfindable\()BlockState (\w+), BlockGetter \w+, BlockPos \w+, (PathComputationType \w+\))",
               r"\1BlockState \2, \3", t)
    t = re.sub(r"(ItemStack getCloneItemStack\()BlockGetter ", r"\1LevelReader ", t)
    t = re.sub(r"(boolean isValidBonemealTarget\(LevelReader \w+, BlockPos \w+, BlockState \w+), boolean \w+\)", r"\1)", t)
    t = re.sub(r"(void appendHoverText\(ItemStack \w+, )(?:@Nullable )?Level (\w+),", r"\1Item.TooltipContext context,", t)
    t = re.sub(r"protected float getGravity\(\)", "protected double getDefaultGravity()", t)
    t = re.sub(r"(int getUseDuration\(ItemStack (\w+))\)", r"\1, LivingEntity user)", t)
    if "getCloneItemStack(LevelReader" in t:
        t = add_import(t, "net.minecraft.world.level.LevelReader")
    if "getUseDuration(ItemStack" in t and "LivingEntity user" in t:
        t = add_import(t, "net.minecraft.world.entity.LivingEntity")
    if "Item.TooltipContext" in t:
        t = add_import(t, "net.minecraft.world.item.Item")
    if t != before:
        stats["overrides"] += 1
    return t


def main():
    stats = {k: 0 for k in ("files", "gecko_decl", "gecko_call", "saved_save", "saved_factory", "finalize_decl",
                            "finalize_call", "overrides")}
    for d, _, fs in os.walk(ROOT):
        for f in fs:
            if not f.endswith(".java"):
                continue
            path = os.path.join(d, f)
            t = io.open(path, encoding="utf-8", newline="").read()
            o = t
            for step in (gecko_colour, saved_data, finalize_spawn, simple_overrides):
                try:
                    t = step(t, stats)
                except ValueError as e:
                    print("skipped", step.__name__, "in", path, ":", e)
            if t != o:
                io.open(path, "w", encoding="utf-8", newline="").write(t)
                stats["files"] += 1
    print(stats)


if __name__ == "__main__" and len(__import__("sys").argv) == 1:
    main()


# ---- run on its own: python tools/port/mc_1_21_b.py mapcodec
# Structures, structure placements, processors, placement modifiers, tree decorators and loot modifiers are
# registered by a MapCodec in 1.21 (features keep their Codec).
MAPCODEC_KINDS = re.compile(r"extends (Structure|StructurePlacement|RandomSpreadStructurePlacement|StructureProcessor|"
                            r"PlacementFilter|PlacementModifier|TreeDecorator|LootModifier)\b")


def mapcodec(t):
    if not MAPCODEC_KINDS.search(t):
        return t
    t = re.sub(r"\bCodec<(\w+)> CODEC = simpleCodec\(", r"MapCodec<\1> CODEC = simpleCodec(", t)
    t = re.sub(r"\bCodec<(\w+)> CODEC =(\s*)RecordCodecBuilder\.create\(", r"MapCodec<\1> CODEC =\2RecordCodecBuilder.mapCodec(", t)
    t = re.sub(r"\bCodec<(\w+)> CODEC = Codec\.unit\(", r"MapCodec<\1> CODEC = MapCodec.unit(", t)
    m = re.search(r"\bCodec<(\w+)> CODEC = ([^;]*?\.fieldOf\([^;]*?)\.codec\(\);", t, re.S)
    if m:
        t = t[:m.start()] + "MapCodec<%s> CODEC = %s;" % (m.group(1), m.group(2)) + t[m.end():]
    t = t.replace("public Codec<? extends IGlobalLootModifier> codec()", "public MapCodec<? extends IGlobalLootModifier> codec()")
    if "MapCodec" in t:
        t = add_import(t, "com.mojang.serialization.MapCodec")
    return t


if __name__ == "__main__" and len(__import__("sys").argv) > 1 and __import__("sys").argv[1] == "mapcodec":
    n = 0
    for d, _, fs in os.walk(ROOT):
        for f in fs:
            if f.endswith(".java"):
                p = os.path.join(d, f)
                t = io.open(p, encoding="utf-8", newline="").read()
                t2 = mapcodec(t)
                if t2 != t:
                    io.open(p, "w", encoding="utf-8", newline="").write(t2); n += 1
    print("mapcodec files", n)
