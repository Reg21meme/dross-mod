"""Stage 2 of the port (PORT_PLAN.md): the mechanical part of moving Dross's Java from Forge 1.21.1 to NeoForge
21.1 (Minecraft 1.21.1). Run from the project folder:  python tools/port/neoforge.py
Safe to run twice. It only renames: packages and classes that moved one to one (checked against NeoForge
21.1.268's own sources), the event-bus annotation, MinecraftForge -> NeoForge, ForgeEventFactory -> EventHooks,
ForgeHooks -> CommonHooks, ForgeConfigSpec -> ModConfigSpec, the GameTest prefix annotation, Dist.
What needs real changes is left for the agents (tools/port/AGENT_BRIEF_NEOFORGE.md): tick events (Pre/Post), the
damage events, the network (payloads), registries (DeferredHolder, BuiltInRegistries), spawn eggs, sound types,
spawn placements, tool actions, the mod's constructor, the GUI layers, DistExecutor.
"""
import io, os, re

ROOT = os.path.join("src", "main", "java")

# Exact imports first (classes that moved somewhere other than the package rule below, or were renamed).
IMPORTS = {
    "net.minecraftforge.eventbus.api.SubscribeEvent": "net.neoforged.bus.api.SubscribeEvent",
    "net.minecraftforge.eventbus.api.EventPriority": "net.neoforged.bus.api.EventPriority",
    "net.minecraftforge.eventbus.api.Event": "net.neoforged.bus.api.Event",
    "net.minecraftforge.eventbus.api.IEventBus": "net.neoforged.bus.api.IEventBus",
    "net.minecraftforge.api.distmarker.Dist": "net.neoforged.api.distmarker.Dist",
    "net.minecraftforge.api.distmarker.OnlyIn": "net.neoforged.api.distmarker.OnlyIn",
    "net.minecraftforge.common.MinecraftForge": "net.neoforged.neoforge.common.NeoForge",
    "net.minecraftforge.event.ForgeEventFactory": "net.neoforged.neoforge.event.EventHooks",
    "net.minecraftforge.common.ForgeHooks": "net.neoforged.neoforge.common.CommonHooks",
    "net.minecraftforge.common.ForgeConfigSpec": "net.neoforged.neoforge.common.ModConfigSpec",
    "net.minecraftforge.gametest.GameTestDontPrefix": "net.neoforged.neoforge.gametest.PrefixGameTestTemplate",
    "net.minecraftforge.forgespi.language.IModFileInfo": "net.neoforged.neoforgespi.language.IModFileInfo",
    "net.minecraftforge.common.ToolActions": "net.neoforged.neoforge.common.ItemAbilities",
    "net.minecraftforge.common.ToolAction": "net.neoforged.neoforge.common.ItemAbility",
    "net.minecraftforge.common.ForgeSpawnEggItem": "net.neoforged.neoforge.common.DeferredSpawnEggItem",
    "net.minecraftforge.common.util.ForgeSoundType": "net.neoforged.neoforge.common.util.DeferredSoundType",
    "net.minecraftforge.registries.RegistryObject": "net.neoforged.neoforge.registries.DeferredHolder",
    "net.minecraftforge.event.entity.SpawnPlacementRegisterEvent": "net.neoforged.neoforge.event.entity.RegisterSpawnPlacementsEvent",
}
# Then whole packages (everything else under them moved one to one).
PACKAGES = [
    ("net.minecraftforge.fml.", "net.neoforged.fml."),
    ("net.minecraftforge.event.", "net.neoforged.neoforge.event."),
    ("net.minecraftforge.client.", "net.neoforged.neoforge.client."),
    ("net.minecraftforge.common.", "net.neoforged.neoforge.common."),
    ("net.minecraftforge.registries.", "net.neoforged.neoforge.registries."),
    ("net.minecraftforge.entity.", "net.neoforged.neoforge.entity."),
    ("net.minecraftforge.server.", "net.neoforged.neoforge.server."),
    ("net.minecraftforge.gametest.", "net.neoforged.neoforge.gametest."),
    ("net.minecraftforge.network.", "net.neoforged.neoforge.network."),
]
# Names used in the code (word boundaries).
WORDS = [
    (r"\bMinecraftForge\.EVENT_BUS\b", "NeoForge.EVENT_BUS"),
    (r"\bForgeEventFactory\.", "EventHooks."),
    (r"\bForgeHooks\.", "CommonHooks."),
    (r"\bForgeConfigSpec\b", "ModConfigSpec"),
    (r"@GameTestDontPrefix\b", "@PrefixGameTestTemplate(false)"),
    (r"\bToolActions\.", "ItemAbilities."),
    (r"\bToolAction\b", "ItemAbility"),
    (r"\bForgeSpawnEggItem\b", "DeferredSpawnEggItem"),
    (r"\bForgeSoundType\b", "DeferredSoundType"),
    (r"\bSpawnPlacementRegisterEvent\b", "RegisterSpawnPlacementsEvent"),
    (r"\bRegistryObject\b", "DeferredHolder"),
    # @Mod.EventBusSubscriber(..., bus = Mod.EventBusSubscriber.Bus.MOD) -> @EventBusSubscriber(..., bus = EventBusSubscriber.Bus.MOD)
    (r"@Mod\.EventBusSubscriber\b", "@EventBusSubscriber"),
    (r"\bMod\.EventBusSubscriber\.Bus\b", "EventBusSubscriber.Bus"),
]


def add_import(t, imp):
    line = "import " + imp + ";"
    if line in t:
        return t
    return re.sub(r"(^package [^;]+;\r?\n)", r"\1\n" + line, t, count=1, flags=re.M)


def convert(t):
    for a, b in IMPORTS.items():
        t = re.sub(r"(import (?:static )?)" + re.escape(a) + r"(?=[;.])", r"\1" + b, t)
    for a, b in PACKAGES:
        t = re.sub(r"(import (?:static )?)" + re.escape(a), r"\1" + b, t)
        t = t.replace(a, b)  # fully qualified names in the code
    for a, b in WORDS:
        t = re.sub(a, b, t)
    if "@EventBusSubscriber" in t or "EventBusSubscriber.Bus" in t:
        t = add_import(t, "net.neoforged.fml.common.EventBusSubscriber")  # (a now-unused Mod import is harmless)
    # DeferredHolder needs a second type argument: RegistryObject<Item> -> DeferredHolder<Item, Item> is left to the
    # agents (the right registry type depends on the register), so mark nothing here.
    return t


def main():
    n = 0
    for d, _, fs in os.walk(ROOT):
        for f in fs:
            if f.endswith(".java"):
                p = os.path.join(d, f)
                t = io.open(p, encoding="utf-8", newline="").read()
                t2 = convert(t)
                if t2 != t:
                    io.open(p, "w", encoding="utf-8", newline="").write(t2)
                    n += 1
    print("files changed", n)


if __name__ == "__main__":
    main()
