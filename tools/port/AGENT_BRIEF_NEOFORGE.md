# Brief for an agent fixing its area's compile errors (the port, stage 2: Forge 1.21.1 to NeoForge 21.1)

The Dross mod (`CLAUDE.md`) now runs on **Minecraft 1.21.1 with Forge 52**: stage 1 of `PORT_PLAN.md` is done and its
tests pass. Stage 2 moves it to **NeoForge 21.1.268** (same Minecraft, same GeckoLib 4.9.6, its NeoForge build).
The build (ModDevGradle), `neoforge.mods.toml` and `tools/port/neoforge.py` (the one-to-one renames) are done. What's
left are compile errors in each area's own code. You fix the ones in **your files only**, so the project compiles.

## How to compile and see your errors
In Git Bash, from your folder (a git worktree of the branch `port-1.21.1`):

    export JAVA_HOME="/c/Program Files/Eclipse Adoptium/jdk-21.0.13.10002-hotspot"
    ./gradlew.bat compileJava --console=plain > build_port.log 2>&1
    grep ': error:' build_port.log | grep -E '<your paths, backslashes as \\\\>' | wc -l

Compile again after each round of fixes (javac finds some errors only once others are gone). Never run the game,
`runClient` or the GameTests. Never run two Gradle builds in one folder at once. Small targeted Edit calls, not
whole-file rewrites.

## Looking up NeoForge's API
Don't guess: check. NeoForge 21.1.268's sources: `C:/Users/jareg/AppData/Local/Temp/claude/s/057216345615/scratchpad/neo/neo-src.jar`
(unzip what you need into your own scratchpad); FancyModLoader `fml-src.jar` and the event bus `bus-src.jar` beside it.
Minecraft's classes (Mojang names, Parchment parameter names) are in the jar ModDevGradle prepares: find it with
`find ~/.gradle/caches -name '*neoforge-21.1.268*.jar' | grep -v sources` and use
`"/c/Program Files/Eclipse Adoptium/jdk-21.0.13.10002-hotspot/bin/javap" -cp <jar> <class>`.

## Already done (don't undo)
- Imports and fully-qualified names: `net.minecraftforge.{fml,event,client,common,registries,entity,server,gametest,network}`
  are `net.neoforged.fml.*` / `net.neoforged.neoforge.*`; the bus is `net.neoforged.bus.api.*`; `Dist` is
  `net.neoforged.api.distmarker.Dist`.
- `@Mod.EventBusSubscriber(... bus = Mod.EventBusSubscriber.Bus.MOD)` is `@EventBusSubscriber(... bus = EventBusSubscriber.Bus.MOD)`.
- `MinecraftForge.EVENT_BUS` is `NeoForge.EVENT_BUS`; `ForgeEventFactory` is `EventHooks`; `ForgeHooks` is `CommonHooks`;
  `ForgeConfigSpec` is `ModConfigSpec`; `@GameTestDontPrefix` is `@PrefixGameTestTemplate(false)`.
- Renamed one to one (the code may still need its arguments fixed): `RegistryObject` to `DeferredHolder`,
  `ForgeSpawnEggItem` to `DeferredSpawnEggItem`, `ForgeSoundType` to `DeferredSoundType`, `ToolAction(s)` to
  `ItemAbility`/`ItemAbilities`, `SpawnPlacementRegisterEvent` to `RegisterSpawnPlacementsEvent`.
- The shared core (registries, `Dross.java`, the network channel and its messages, `DrossConfig`, the damage rules in
  `boss/BossRules*`) is ported by the lead, not by you.

## What you'll meet
- **Tick events** are split: `TickEvent.ServerTickEvent` with `event.phase == END` is `ServerTickEvent.Post`
  (`START` is `.Pre`); `TickEvent.LevelTickEvent` is `LevelTickEvent.Pre/Post` (`event.getLevel()`);
  `TickEvent.PlayerTickEvent` is `PlayerTickEvent.Pre/Post` (`event.getEntity()`); `TickEvent.ClientTickEvent` is
  `ClientTickEvent.Pre/Post`; all in `net.neoforged.neoforge.event.tick` (client: `net.neoforged.neoforge.client.event`).
  A handler that checked the phase subscribes to the matching one and drops the check; one that ran on both phases
  becomes two handlers. Keep `event.side` checks as `level.isClientSide()`.
- **Damage**: `LivingAttackEvent` (cancel before any damage) is `LivingIncomingDamageEvent` (cancel it, or change the
  amount with `setAmount`); `LivingHurtEvent` is also `LivingIncomingDamageEvent` (`getAmount`/`setAmount`, before
  armour); `LivingDamageEvent` (after armour) is `LivingDamageEvent.Pre` (`getNewDamage`/`setNewDamage`); read-only
  after-damage logic is `LivingDamageEvent.Post`. Keep the priorities the code had.
- **Registries**: `DeferredRegister.create(ForgeRegistries.ITEMS, MODID)` is `DeferredRegister.create(Registries.ITEM,
  MODID)` (or `DeferredRegister.createItems/createBlocks`); `DeferredHolder<R, T>` takes two types (registry type,
  value type); `RegistryObject#get()` works the same, `getHolder().get()` is just the holder (a `DeferredHolder` is a
  `Holder`), `getId()` the same. `ForgeRegistries.ITEMS.getKey(x)` is `BuiltInRegistries.ITEM.getKey(x)`,
  `.getValue(rl)` is `.get(rl)`, `containsKey` the same.
- `DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> ...)` is `if (FMLEnvironment.dist == Dist.CLIENT) { ... }` (keep the
  client class behind its own method so the server never loads it).
- `FMLJavaModLoadingContext.get().getModEventBus()` is gone: the mod's constructor takes `IEventBus modEventBus` and
  `ModContainer` (core does `Dross.java`).
- `@EventBusSubscriber`'s default bus is still the game bus; the mod-bus ones keep `bus = EventBusSubscriber.Bus.MOD`.
- Events whose package or name changed beyond the renames: check the NeoForge sources (`EntityJoinLevelEvent`,
  `ServerStartedEvent`... are the same; `MobSpawnEvent.FinalizeSpawn` is `FinalizeSpawnEvent`;
  `RenderLevelStageEvent` the same; the GUI overlay events are `RegisterGuiLayersEvent`).
- Spawn eggs: `DeferredSpawnEggItem(Supplier<EntityType<? extends Mob>>, int, int, Properties)` is the same shape.
- GameTests: `GameTestHolder` and `PrefixGameTestTemplate` are in `net.neoforged.neoforge.gametest`;
  `ForgeGameTestHooks` has no direct twin: check what the test used it for (usually the enabled namespaces).
- `IForgeItem`, `IForgeBlock`... extension methods kept their names on `IItemExtension`, `IBlockExtension` (the
  overrides on items and blocks stay as they are).

## Rules
1. **Only your files.** The core and other areas' files are not yours: write "Needs from core:" in your report.
2. **Keep the behaviour exactly as it is.** Where NeoForge truly can't do it the same way, do the closest equivalent,
   mark it `// PORT:` and list it in your report.
3. Never delete or comment out a test to make it compile.
4. **Commit your work** on your worktree's branch when your files compile, message "Port 2 (<your area>): ...". Don't
   push or merge.
5. Report: errors at the start and now, the `// PORT:` list, anything needed from core or another area, your last
   commit's id.
