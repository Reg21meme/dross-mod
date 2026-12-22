"""Forge 1.21.1 to NeoForge 21.1 (PORT_PLAN.md, stage 2): the mechanical renames.

Run from the project folder: python tools/port/neoforge.py [--check NEOFORGE_SOURCES_DIR]
Safe to run twice (it only changes what still says Forge). What it does to every .java file under src/main/java:
- Forge's packages to NeoForge's (net.minecraftforge.* to net.neoforged.*), with the classes NeoForge renamed:
  ForgeEventFactory -> EventHooks, ForgeHooks -> CommonHooks, MinecraftForge -> NeoForge, ForgeConfigSpec ->
  ModConfigSpec, ToolAction(s) -> ItemAbility/ItemAbilities, ForgeSpawnEggItem -> DeferredSpawnEggItem,
  ForgeSoundType -> DeferredSoundType, ForgeMod -> NeoForgeMod, ForgeGameTestHooks -> GameTestHooks,
  SpawnPlacementRegisterEvent -> RegisterSpawnPlacementsEvent, MobSpawnEvent.FinalizeSpawn -> FinalizeSpawnEvent,
  LivingEvent.LivingTickEvent -> EntityTickEvent.Pre (its getEntity() is an Entity now: the compiler shows where).
- @Mod.EventBusSubscriber -> @EventBusSubscriber (Bus.FORGE -> Bus.GAME).
- TickEvent.XTickEvent handlers -> XTickEvent.Post (or .Pre for a START handler), their phase checks taken out;
  .player -> .getEntity(), .level -> .getLevel().
- RegistryObject<T> -> DeferredHolder<R, T> (R, the registry's type, from T); .getHolder().get() -> the holder itself.
- ForgeRegistries.X -> BuiltInRegistries.X (singular), getValue -> get; DeferredRegister.create(ForgeRegistries.X ->
  DeferredRegister.create(Registries.X; ForgeRegistries.Keys.GLOBAL_LOOT_MODIFIER_SERIALIZERS -> NeoForgeRegistries'.
- GameTests back to the 1.20 form NeoForge reads: @GameTestHolder(ns) + @PrefixGameTestTemplate(false), and
  template = A + ":" + B -> templateNamespace = A, template = B.
What it leaves (the compiler finds them): the network messages, DistExecutor, the damage events, event results,
plant types, the GUI layers, IClientItemExtensions. With --check, every net.neoforged.neoforge class it imports is
looked up in NeoForge's unpacked sources and the missing ones are listed.
"""
import io
import os
import re
import sys

ROOT = os.path.join("src", "main", "java")

# Whole classes that moved or were renamed (checked before the package prefixes below).
CLASSES = {
    "net.minecraftforge.eventbus.api.SubscribeEvent": "net.neoforged.bus.api.SubscribeEvent",
    "net.minecraftforge.eventbus.api.EventPriority": "net.neoforged.bus.api.EventPriority",
    "net.minecraftforge.eventbus.api.IEventBus": "net.neoforged.bus.api.IEventBus",
    "net.minecraftforge.eventbus.api.Event": "net.neoforged.bus.api.Event",
    "net.minecraftforge.event.ForgeEventFactory": "net.neoforged.neoforge.event.EventHooks",
    "net.minecraftforge.common.ForgeHooks": "net.neoforged.neoforge.common.CommonHooks",
    "net.minecraftforge.common.MinecraftForge": "net.neoforged.neoforge.common.NeoForge",
    "net.minecraftforge.common.ToolActions": "net.neoforged.neoforge.common.ItemAbilities",
    "net.minecraftforge.common.ToolAction": "net.neoforged.neoforge.common.ItemAbility",
    "net.minecraftforge.common.ForgeSpawnEggItem": "net.neoforged.neoforge.common.DeferredSpawnEggItem",
    "net.minecraftforge.common.util.ForgeSoundType": "net.neoforged.neoforge.common.util.DeferredSoundType",
    "net.minecraftforge.common.ForgeConfigSpec": "net.neoforged.neoforge.common.ModConfigSpec",
    "net.minecraftforge.common.ForgeMod": "net.neoforged.neoforge.common.NeoForgeMod",
    "net.minecraftforge.gametest.ForgeGameTestHooks": "net.neoforged.neoforge.gametest.GameTestHooks",
    "net.minecraftforge.registries.RegistryObject": "net.neoforged.neoforge.registries.DeferredHolder",
    "net.minecraftforge.registries.ForgeRegistries": "net.minecraft.core.registries.BuiltInRegistries",
    "net.minecraftforge.event.entity.SpawnPlacementRegisterEvent":
        "net.neoforged.neoforge.event.entity.RegisterSpawnPlacementsEvent",
    "net.minecraftforge.forgespi.language.IModFileInfo": "net.neoforged.neoforgespi.language.IModFileInfo",
}
# Imports with no NeoForge class to point at: dropped (the code that used them is fixed by hand).
DROPPED = [
    "net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext",
    "net.minecraftforge.fml.ModLoadingContext",
    "net.minecraftforge.fml.DistExecutor",
    "net.minecraftforge.event.TickEvent",
    "net.minecraftforge.common.PlantType",
]
PACKAGES = [
    ("net.minecraftforge.eventbus.api.", "net.neoforged.bus.api."),
    ("net.minecraftforge.api.distmarker.", "net.neoforged.api.distmarker."),
    ("net.minecraftforge.fml.", "net.neoforged.fml."),
    ("net.minecraftforge.", "net.neoforged.neoforge."),
]
# Simple names that changed (after the imports above): old -> new.
SIMPLE = [
    (r"\bMinecraftForge\.EVENT_BUS\b", "NeoForge.EVENT_BUS"),
    (r"\bForgeEventFactory\.onFinalizeSpawn\(", "EventHooks.finalizeMobSpawn("),
    (r"\bForgeEventFactory\.getMobGriefingEvent\(", "EventHooks.canEntityGrief("),
    (r"\bForgeEventFactory\b", "EventHooks"),
    (r"\bForgeHooks\.onCropsGrowPre\(", "CommonHooks.canCropGrow("),
    (r"\bForgeHooks\.onCropsGrowPost\(", "CommonHooks.fireCropGrowPost("),
    (r"\bForgeHooks\b", "CommonHooks"),
    (r"\bForgeGameTestHooks\b", "GameTestHooks"),
    (r"\bForgeConfigSpec\b", "ModConfigSpec"),
    (r"\bToolActions\b", "ItemAbilities"),
    (r"\bToolAction\b", "ItemAbility"),
    (r"\bForgeSpawnEggItem\b", "DeferredSpawnEggItem"),
    (r"\bForgeSoundType\b", "DeferredSoundType"),
    (r"\bForgeMod\.", "NeoForgeMod."),
    (r"\bSpawnPlacementRegisterEvent\b", "RegisterSpawnPlacementsEvent"),
    (r"\bMobSpawnEvent\.FinalizeSpawn\b", "FinalizeSpawnEvent"),
    (r"\bLivingEvent\.LivingTickEvent\b", "EntityTickEvent.Pre"),
]
NEEDS_IMPORT = {
    "FinalizeSpawnEvent": "net.neoforged.neoforge.event.entity.living.FinalizeSpawnEvent",
    "EntityTickEvent": "net.neoforged.neoforge.event.tick.EntityTickEvent",
    "EventBusSubscriber": "net.neoforged.fml.common.EventBusSubscriber",
    "BuiltInRegistries": "net.minecraft.core.registries.BuiltInRegistries",
    "Registries": "net.minecraft.core.registries.Registries",
    "NeoForgeRegistries": "net.neoforged.neoforge.registries.NeoForgeRegistries",
    "ServerTickEvent": "net.neoforged.neoforge.event.tick.ServerTickEvent",
    "LevelTickEvent": "net.neoforged.neoforge.event.tick.LevelTickEvent",
    "PlayerTickEvent": "net.neoforged.neoforge.event.tick.PlayerTickEvent",
    "ClientTickEvent": "net.neoforged.neoforge.client.event.ClientTickEvent",
    "PrefixGameTestTemplate": "net.neoforged.neoforge.gametest.PrefixGameTestTemplate",
    "ParticleType": "net.minecraft.core.particles.ParticleType",
    "Feature": "net.minecraft.world.level.levelgen.feature.Feature",
}

# ForgeRegistries' plural names -> the vanilla registries' singular ones.
REGISTRIES = {
    "BLOCKS": "BLOCK", "ITEMS": "ITEM", "ENTITY_TYPES": "ENTITY_TYPE", "BLOCK_ENTITY_TYPES": "BLOCK_ENTITY_TYPE",
    "FEATURES": "FEATURE", "MOB_EFFECTS": "MOB_EFFECT", "PARTICLE_TYPES": "PARTICLE_TYPE",
    "SOUND_EVENTS": "SOUND_EVENT", "FLUIDS": "FLUID", "POTIONS": "POTION", "ATTRIBUTES": "ATTRIBUTE",
    "MENU_TYPES": "MENU", "RECIPE_SERIALIZERS": "RECIPE_SERIALIZER", "RECIPE_TYPES": "RECIPE_TYPE",
    "CHUNK_STATUS": "CHUNK_STATUS", "VILLAGER_PROFESSIONS": "VILLAGER_PROFESSION",
    "POI_TYPES": "POINT_OF_INTEREST_TYPE", "PAINTING_VARIANTS": "PAINTING_VARIANT",
}

# RegistryObject<T>: the registry's own type R, from T's outer class.
def registry_type(head):
    exact = {
        "SoundEvent": "SoundEvent", "Item": "Item", "Block": "Block", "MobEffect": "MobEffect",
        "CreativeModeTab": "CreativeModeTab", "StructurePieceType": "StructurePieceType",
        "EntityType": "EntityType<?>", "BlockEntityType": "BlockEntityType<?>", "StructureType": "StructureType<?>",
        "StructurePlacementType": "StructurePlacementType<?>", "SimpleParticleType": "ParticleType<?>",
        "ParticleType": "ParticleType<?>", "PlacementModifierType": "PlacementModifierType<?>",
        "TreeDecoratorType": "TreeDecoratorType<?>", "StructureProcessorType": "StructureProcessorType<?>",
    }
    if head in exact:
        return exact[head]
    if head.endswith("Feature"):
        return "Feature<?>"
    if head.endswith("Item"):
        return "Item"
    if head.endswith("Block"):
        return "Block"
    if head.endswith("Effect"):
        return "MobEffect"
    return None


WARN = []


def matching(text, i, open_ch, close_ch):
    """Index just past the bracket that closes the one at text[i]."""
    depth = 0
    j = i
    while j < len(text):
        c = text[j]
        if c == open_ch:
            depth += 1
        elif c == close_ch:
            depth -= 1
            if depth == 0:
                return j + 1
        j += 1
    return -1


def add_import(t, cls):
    simple = cls.rsplit(".", 1)[1]
    if re.search(r"^import " + re.escape(cls) + ";", t, re.M):
        return t
    if re.search(r"^import [\w.]+\." + re.escape(simple) + ";", t, re.M):
        return t  # a class of that name is imported already
    if re.search(r"^package [\w.]+;", t, re.M) and cls.rsplit(".", 1)[0] == re.search(r"^package ([\w.]+);", t, re.M).group(1):
        return t
    m = list(re.finditer(r"^import [^;]+;\r?\n", t, re.M))
    nl = "\r\n" if "\r\n" in t[:2000] else "\n"
    if m:
        pos = m[-1].end()
    else:
        pm = re.search(r"^package [^;]+;\r?\n", t, re.M)
        pos = pm.end() if pm else 0
        return t[:pos] + nl + "import " + cls + ";" + nl + t[pos:]
    return t[:pos] + "import " + cls + ";" + nl + t[pos:]


USED = {
    "FinalizeSpawnEvent": r"(?<![\w.])FinalizeSpawnEvent\b",
    "EntityTickEvent": r"(?<![\w.])EntityTickEvent\.",
    "EventBusSubscriber": r"@EventBusSubscriber\b|(?<![\w.])EventBusSubscriber\.Bus",
    "BuiltInRegistries": r"(?<![\w.])BuiltInRegistries\.",
    "Registries": r"(?<![\w.])Registries\.",
    "NeoForgeRegistries": r"(?<![\w.])NeoForgeRegistries\.",
    "ServerTickEvent": r"(?<![\w.])ServerTickEvent\.",
    "LevelTickEvent": r"(?<![\w.])LevelTickEvent\.",
    "PlayerTickEvent": r"(?<![\w.])PlayerTickEvent\.",
    "ClientTickEvent": r"(?<![\w.])ClientTickEvent\.",
    "PrefixGameTestTemplate": r"@PrefixGameTestTemplate\b",
    "ParticleType": r"DeferredHolder<ParticleType<",
    "Feature": r"DeferredHolder<Feature<",
}


def imports_needed(t):
    body = re.sub(r"^import [^;]+;\r?\n", "", t, flags=re.M)
    for simple, cls in NEEDS_IMPORT.items():
        if re.search(USED[simple], body):
            t = add_import(t, cls)
    return t


def rename_packages(t):
    for old in sorted(DROPPED, key=len, reverse=True):
        t = re.sub(r"^import " + re.escape(old) + r";\r?\n", "", t, flags=re.M)
    for old, new in sorted(CLASSES.items(), key=lambda kv: -len(kv[0])):
        t = re.sub(re.escape(old) + r"\b(?!\.[a-z])", new, t)
    for old, new in PACKAGES:
        t = t.replace(old, new)
    return t


def subscribers(t):
    t = t.replace("@net.neoforged.fml.common.Mod.EventBusSubscriber", "@net.neoforged.fml.common.EventBusSubscriber")
    t = t.replace("net.neoforged.fml.common.Mod.EventBusSubscriber.Bus.FORGE", "net.neoforged.fml.common.EventBusSubscriber.Bus.GAME")
    t = t.replace("net.neoforged.fml.common.Mod.EventBusSubscriber.Bus.MOD", "net.neoforged.fml.common.EventBusSubscriber.Bus.MOD")
    t = t.replace("@Mod.EventBusSubscriber", "@EventBusSubscriber")
    t = t.replace("Mod.EventBusSubscriber.Bus.FORGE", "EventBusSubscriber.Bus.GAME")
    t = t.replace("Mod.EventBusSubscriber.Bus.MOD", "EventBusSubscriber.Bus.MOD")
    # the Mod import, when nothing else uses it
    body = re.sub(r"^import [^;]+;\r?\n", "", t, flags=re.M)
    if not re.search(r"(?<![\w.])Mod\b(?!\w)", body.replace("@EventBusSubscriber", "")):
        t = re.sub(r"^import net\.neoforged\.fml\.common\.Mod;\r?\n", "", t, flags=re.M)
    return t


TICK = {"ServerTickEvent": "ServerTickEvent", "LevelTickEvent": "LevelTickEvent",
        "PlayerTickEvent": "PlayerTickEvent", "ClientTickEvent": "ClientTickEvent"}


def ticks(t, path):
    out = []
    pos = 0
    pat = re.compile(r"TickEvent\.(ServerTickEvent|LevelTickEvent|PlayerTickEvent|ClientTickEvent)\s+(\w+)\s*\)")
    while True:
        m = pat.search(t, pos)
        if not m:
            out.append(t[pos:])
            break
        kind, name = m.group(1), m.group(2)
        brace = t.find("{", m.end())
        end = matching(t, brace, "{", "}")
        body = t[brace:end]
        if re.search(r"\}\s*else\b", body) and re.search(re.escape(name) + r"\.phase\s*==", body):
            # (one handler for both ends of the tick, "if START ... else ...": on NeoForge that's two listeners, Pre
            # and Post; turned into one, its else never runs. The perf probe's timer lost its tick ends this way.)
            WARN.append("%s: a %s handler doing both phases (if/else): split it into Pre and Post by hand" % (path, kind))
        if re.search(re.escape(name) + r"\.phase\s*[!=]=\s*TickEvent\.Phase\.START", body):
            phase = "Pre"
        else:
            phase = "Post"
            if not re.search(re.escape(name) + r"\.phase", body):
                WARN.append("%s: a %s handler with no phase check (ran twice a tick on Forge): now .Post" % (path, kind))
        b = body
        p = re.escape(name) + r"\.phase"
        b = re.sub(p + r"\s*!=\s*TickEvent\.Phase\.END", "false", b)
        b = re.sub(p + r"\s*==\s*TickEvent\.Phase\.END", "true", b)
        b = re.sub(p + r"\s*==\s*TickEvent\.Phase\.START", "true", b)
        b = re.sub(p + r"\s*!=\s*TickEvent\.Phase\.START", "false", b)
        # tidy the conditions that are now constant
        for _ in range(3):
            b = re.sub(r"[ \t]*if \(false\)\s*\{\s*return;\s*\}[ \t]*\r?\n", "", b)
            b = re.sub(r"[ \t]*if \(false\)\s*return;[ \t]*\r?\n", "", b)
            b = re.sub(r"\(false \|\| ", "(", b)
            b = re.sub(r" \|\| false\)", ")", b)
            b = re.sub(r"false \|\| ", "", b)
            b = re.sub(r" \|\| false\b", "", b)
            b = re.sub(r"\(true && ", "(", b)
            b = re.sub(r" && true\)", ")", b)
            b = re.sub(r"\btrue && ", "", b)
        if kind == "PlayerTickEvent":
            b = re.sub(re.escape(name) + r"\.player\b", name + ".getEntity()", b)
            b = re.sub(re.escape(name) + r"\.side\s*==\s*LogicalSide\.SERVER", "!" + name + ".getEntity().level().isClientSide()", b)
            b = re.sub(re.escape(name) + r"\.side\s*!=\s*LogicalSide\.SERVER", name + ".getEntity().level().isClientSide()", b)
            b = re.sub(re.escape(name) + r"\.side\s*==\s*LogicalSide\.CLIENT", name + ".getEntity().level().isClientSide()", b)
            b = re.sub(re.escape(name) + r"\.side\s*!=\s*LogicalSide\.CLIENT", "!" + name + ".getEntity().level().isClientSide()", b)
            b = re.sub(re.escape(name) + r"\.side\.isServer\(\)", "!" + name + ".getEntity().level().isClientSide()", b)
            b = re.sub(re.escape(name) + r"\.side\.isClient\(\)", name + ".getEntity().level().isClientSide()", b)
        if kind == "LevelTickEvent":
            b = re.sub(re.escape(name) + r"\.level\b(?!\()", name + ".getLevel()", b)
            b = re.sub(re.escape(name) + r"\.side\s*==\s*LogicalSide\.SERVER", "!" + name + ".getLevel().isClientSide()", b)
            b = re.sub(re.escape(name) + r"\.side\s*!=\s*LogicalSide\.SERVER", name + ".getLevel().isClientSide()", b)
            b = re.sub(re.escape(name) + r"\.side\.isServer\(\)", "!" + name + ".getLevel().isClientSide()", b)
            b = re.sub(re.escape(name) + r"\.side\.isClient\(\)", name + ".getLevel().isClientSide()", b)
        if "TickEvent.Phase" in b or re.search(re.escape(name) + r"\.(side|phase)\b", b):
            WARN.append("%s: a %s handler still reads phase/side: fix by hand" % (path, kind))
        out.append(t[pos:m.start()] + TICK[kind] + "." + phase + " " + name + ")" + t[m.end():brace] + b)
        pos = end
    return "".join(out)


def registry_objects(t, path):
    out = []
    pos = 0
    while True:
        i = t.find("RegistryObject<", pos)
        if i < 0:
            out.append(t[pos:])
            break
        lt = i + len("RegistryObject")
        gt = matching(t, lt, "<", ">")
        inner = t[lt + 1:gt - 1]
        hm = re.match(r"\s*(?:\?\s+extends\s+)?([\w.]+)", inner)
        if not hm:
            WARN.append("%s: RegistryObject<%s>: left as is" % (path, inner))
            out.append(t[pos:gt])
            pos = gt
            continue
        head = hm.group(1).rsplit(".", 1)[-1]
        r = registry_type(head)
        if head == "MapCodec":
            m = re.match(r"\s*MapCodec<\s*(?:\?\s+extends\s+)?([\w.]+)", inner)
            sub = m.group(1).rsplit(".", 1)[-1] if m else ""
            r = "MapCodec<? extends %s>" % sub if sub else None
        if r is None:
            WARN.append("%s: RegistryObject<%s>: no registry type known, left as is" % (path, inner))
            out.append(t[pos:gt])
            pos = gt
            continue
        out.append(t[pos:i] + "DeferredHolder<%s, %s>" % (r, inner.strip()))
        pos = gt
    t = "".join(out)
    t = re.sub(r"(?<![\w.])RegistryObject\b", "DeferredHolder", t)
    t = t.replace(".getHolder().get()", "").replace(".getHolder().orElseThrow()", "")
    return t


def forge_registries(t):
    t = re.sub(r"\b(?:ForgeRegistries|BuiltInRegistries)\.Keys\.GLOBAL_LOOT_MODIFIER_SERIALIZERS",
               "NeoForgeRegistries.Keys.GLOBAL_LOOT_MODIFIER_SERIALIZERS", t)
    t = re.sub(r"(DeferredRegister\.create\()\s*(?:ForgeRegistries|BuiltInRegistries)\.([A-Z_]+)",
               lambda m: m.group(1) + "Registries." + REGISTRIES.get(m.group(2), m.group(2)), t)
    t = re.sub(r"\b(?:ForgeRegistries|BuiltInRegistries)\.([A-Z_]+)\b",
               lambda m: "BuiltInRegistries." + REGISTRIES.get(m.group(1), m.group(1)), t)
    t = re.sub(r"(BuiltInRegistries\.[A-Z_]+)\.getValue\(", r"\1.get(", t)
    t = re.sub(r"\bForgeRegistries\b", "BuiltInRegistries", t)
    return t


def gametests(t):
    if "@GameTestHolder(" not in t:
        return t
    nl = "\r\n" if "\r\n" in t[:2000] else "\n"
    for m in reversed(list(re.finditer(r"@GameTestHolder\(value = ([^,]+), namespace = ([^)]+)\)", t))):
        line_start = t.rfind("\n", 0, m.start()) + 1
        indent = t[line_start:m.start()]
        t = t[:m.start()] + "@GameTestHolder(%s)" % m.group(1).strip() + nl + indent + "@PrefixGameTestTemplate(false)" + t[m.end():]
    t = re.sub(r"template = ([A-Za-z_][\w.]*) \+ \":\" \+ ", r"templateNamespace = \1, template = ", t)
    return t


def convert(t, path):
    orig = t
    if "net.minecraftforge" not in t and "@GameTestHolder(value" not in t and "RegistryObject" not in t:
        return t
    t = t.replace("net.minecraftforge.event.TickEvent.", "TickEvent.")
    t = ticks(t, path)
    t = rename_packages(t)
    t = subscribers(t)
    for old, new in SIMPLE:
        t = re.sub(old, new, t)
    t = registry_objects(t, path)
    t = forge_registries(t)
    t = gametests(t)
    if t != orig:
        t = imports_needed(t)
        # NeoForge is the event bus's own class now
        if "NeoForge.EVENT_BUS" in t:
            t = add_import(t, "net.neoforged.neoforge.common.NeoForge")
    return t


def check(sources):
    missing = set()
    for d, _, fs in os.walk(ROOT):
        for f in fs:
            if f.endswith(".java"):
                t = io.open(os.path.join(d, f), encoding="utf-8").read()
                for cls in re.findall(r"^import (net\.neoforged\.neoforge\.[\w.]+);", t, re.M):
                    parts = cls.split(".")
                    found = False
                    for k in range(len(parts), 3, -1):
                        if os.path.exists(os.path.join(sources, *parts[:k]) + ".java"):
                            found = True
                            break
                    if not found:
                        missing.add(cls)
    for m in sorted(missing):
        print("no such NeoForge class:", m)
    print("checked: %d missing" % len(missing))


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--check":
        check(sys.argv[2])
        return
    changed = 0
    for d, _, fs in os.walk(ROOT):
        for f in fs:
            if not f.endswith(".java"):
                continue
            p = os.path.join(d, f)
            t = io.open(p, encoding="utf-8", newline="").read()
            t2 = convert(t, p)
            if t2 != t:
                io.open(p, "w", encoding="utf-8", newline="").write(t2)
                changed += 1
    print("files changed", changed)
    for w in WARN:
        print("WARN", w)


if __name__ == "__main__":
    main()
