# Porting Dross to NeoForge 1.21.1

Started December 19, 2026, after 0.5.0 (the Lord of the Flock). The user's decisions:
- **Target: Minecraft 1.21.1 on NeoForge.** Players and modpacks have moved there.
- **New worlds only.** No converting 1.20.1 worlds, items or saved data.
- **1.20.1 gets bug fixes only**, no new features: on the branch `release-1.20.1` (from the tag `v0.5.0`). A fix
  made there that also applies to 1.21.1 is copied over to the port by hand.
- **The port happens on the branch `port-1.21.1`**, in this folder. `main` stays the released 1.20.1 code until
  the port is done, tested and merged.

## The order: Minecraft first, then the loader

1. **Stage 1: Forge 1.20.1 to Forge 1.21.1.** Minecraft's own changes, on the loader the mod already uses, so every
   error is a Minecraft change. Ends with a checkpoint where everything builds, the tests pass and the user plays it.
2. **Stage 2: Forge 1.21.1 to NeoForge 1.21.1.** The loader swap, mostly mechanical.

Rules for every session:
- At most 3 agents at once, each in its own copy of the folder (`git worktree`), each only in its own area
  (CLAUDE.md's Areas table), merged back one at a time.
- The top model writes code; Sonnet reads logs and test results.
- Never two test runs at once (they slow each other down about 25 times). Start a full run in the background at the
  end of a session and read it at the start of the next.
- Commit each finished step on `port-1.21.1`. Push only when the user asks.
- Tick each box below when it's done, with the date and the commit.

## Stage 0: prep [done December 19, 2026]
- [x] Tag `v0.5.0` and branch `release-1.20.1`.
- [x] Remove the six old work folders (every branch was already in `main`).
- [x] Move "The plan" out of `CLAUDE.md` into `PLAN.md` (CLAUDE.md 786 KB to 48 KB) and fix rule 9's list.
- [x] This file.

## Stage 1: Minecraft 1.21.1, still on Forge

### 1a. Setup and the shared core [done December 20, 2026: commits b7b317d5, ca8578ac]
- [x] Java 21 installed (Temurin 21.0.13, `C:\Program Files\Eclipse Adoptium\jdk-21.0.13.10002-hotspot`; JAVA_HOME
      points at it now; Java 17 stays for `release-1.20.1`, whose build asks Gradle for 17).
- [x] Versions: Forge **52.1.22** (1.21.1's recommended), GeckoLib **4.9.6** (`geckolib-forge-1.21.1`), ForgeGradle 6
      and Gradle 8.8 kept (Forge's new example uses ForgeGradle 7 and Gradle 9; not worth it before stage 2 replaces
      the build). `gradle.properties`, Java 21 in `build.gradle`, `pack_format` 34; GeckoLib needs no mclib any more.
      `build.gradle` lists every compile error (`-Xmaxerrs`), not only the first 100.
- [x] Scripts (each safe to run again): `tools/port/mc_1_21.py` (`ResourceLocation.fromNamespaceAndPath`/`parse`,
      238; GeckoLib's packages, 167; `@GameTestDontPrefix`, 184; `defineSynchedData(builder)`, 31 mobs; renames),
      `tools/port/mc_1_21_b.py` (GeckoLib's packed colour: the render methods take `int colour`, rebuilding the four
      floats where their bodies use them; saved data's `save(tag, registries)` and `SavedData.Factory`;
      `finalizeSpawn` without its tag; changed overrides; `mapcodec`: structures, placements, processors, placement
      modifiers, tree decorators and loot modifiers on `MapCodec`), `tools/port/data_1_21.py` (recipes' `id`,
      cooking results as objects, advancement icons' `id`, `enchanted_count_increase`, the tool predicates'
      enchantments; `tools/terrain/block_data.py` writes through it).
- [x] Data folders in the singular (`advancement`, `recipe`, `loot_table`, `structure`, `tags/block|item|entity_type`;
      383 files) and the Python tools writing there. **Forge 1.21 uses the `c` tag namespace**: `data/forge/tags` moved
      to `data/c/tags` and every `#forge:` tag reference to `#c:` (`forge:obj`, `forge:separate_transforms`,
      `forge:loot_table_id` and `data/forge/loot_modifiers` stay `forge`).
- [x] The shared core compiles: registries, the `dross:quest` channel on `ChannelBuilder` (protocol 7) and its five
      messages (`CustomPayloadEvent.Context`), `DrossAdvancements` (`AdvancementHolder`), `BossRules`/`BossScale`
      (the more-players modifier's id a `ResourceLocation`), step height through `Attributes.STEP_HEIGHT`, running
      goals, `getDefaultDimensions`, `HuntMob.lerpTo`, the pathfinding in `BossChase` and `CinderMob`.
- Compile errors: 1,771 at first, **409 left after 1a, all in the areas' own code**: bosses 226, dimension 59,
  portal 47, quest 34, villager 25, world 12, commands 6. (The compiler finds some errors only once others are
  fixed, so expect the count to move.) The 196 structure templates still carry 1.20.1's data version: Minecraft
  upgrades them as it loads them; regenerating them with the Python tools comes later.

### 1b-1d. The areas (agents, up to 3 at once)
Each agent fixes its own area's compile errors, then its tests. Game-code lines, December 19, 2026:

| Wave | Agent | Area | Lines |
|---|---|---|---|
| 1 | boss-builder | trickster, Emberdactyl, fire, cinder mobs | ~27,000 |
| 1 | boss-builder | Huntsman, Rimefall animals, Frostfolk | ~18,000 |
| 1 | dimension-builder | `dimension/` (terrain, worldgen JSON, sewers, lakes, wards) | 17,300 |
| 2 | boss-builder | knights and their ruins | 10,100 |
| 2 | boss-builder | Rat King, Colossus and lair, giant, Rage Wand, blight | ~23,000 |
| 2 | world-builder | `command/`, `world/` (cathedral, siege) | 18,200 |
| 3 | villager-builder, quest-builder, portal-builder | `villager/`, `quest/`, `portal/` | 14,900 |

What changes in 1.21 (the list each agent gets): item NBT to data components (19 uses), enchantments are data
(43 uses), potion effects as `Holder`s (201 uses), attribute modifier ids are `ResourceLocation`s (31),
`defineSynchedData(SynchedEntityData.Builder)` (31), `finalizeSpawn` (35), `SavedData` with a
`HolderLookup.Provider` (12), structure and placement codecs to `MapCodec` (115), the new `VertexConsumer` calls
(24), GeckoLib's renderer methods (36), damage and `hurt` (166), spawn placement events (97), client render events
(44), chunk generator and `RandomState` code (211), GameTests (511).

### 1b-1d done December 20, 2026 (merged: 94cd949e, d427ef3e, 9ef08e1f, c2f712b8; build d691935b)
Four agents at once (the user's go: usage was no worry that day), one per area, each in its own worktree, every one
briefed by `tools/port/AGENT_BRIEF.md`: Huntsman/Rimefall/Frostfolk/giant (101 errors to 0), the other bosses (125),
dimension/world/commands (77), portal/quest/villager (106). Merged, the whole mod compiles with 0 errors and
`.\gradlew.bat build` makes `dross-0.5.0-1.21.1-beta.jar` (no `reobfJar` and no refmap remapping on Forge 1.21).
**What works differently now (each a `// PORT:` comment in the code; check in-game):**
- Portal: `DrossTeleporter` builds a `DimensionTransition`, keeps its own `PortalInfo`; the wait time reads vanilla's
  portal game rules (80 ticks, 1 in creative); the blue swirl is a GUI layer above the camera overlays.
- The Weathered Letter's and the Guide Book's pages in `CUSTOM_DATA` (same "pages" key); the Oracle's fireworks on the
  `FIREWORKS` component; the Oracle's spell drawn with the level's matrix (`POSITION_TEX_COLOR`).
- The Admin Sword: an attribute component and the unbreakable component.
- Block positions saved as int arrays (old saves don't read them: new worlds only).
- Milk: Forge 1.21 has no curative items, so `RageEvents` cancels removing the Rage while a mob drinks milk.
- The Rage Wand's team in `CUSTOM_DATA` (`RageTeam`); trophies' designs in the `BLOCK_STATE` component.
- The Colossus never drowns through `canDrownInFluidType` (`canBreatheUnderwater` is final).
- The Moonsilver Spear's enchantments: item tags `minecraft:enchantable/durability` and `vanishing`, Forge's
  `canApplyAtEnchantingTable`, and `spear/SpearEnchants` (an `AnvilUpdateEvent` copying vanilla's anvil for books with
  its extras; too expensive shows nothing, not "Too Expensive!"); the thrown spear's damage through
  `EnchantmentHelper.modifyDamage` plus Impaling on everything; Looting for skull drops read from the killer.
- The Silverwood sapling: a shared 1.21 `TreeGrower` (same trees); the sewer's tattered banners' patterns by id.
- The sky glow and health tags drawn from the event's matrix.
- Tests: mock and fake players the 1.21 way; command results through `withCallback`.

### 1e. Tests
What Forge 1.21 changed for the GameTest server (December 20, 2026), all put back for the tests only:
- It starts on a flat world of its own (`GameTestServer.create`: no structures, no Dross, random ticking and fire spread
  off); 1.20 used the dedicated server's normal world (`run/server.properties`). The test-only mixin
  `mixin/GameTestWorldMixin` gives it that world again.
- `thenExecute` records a failed step and runs the next ones (their NullPointerException stopped the whole server), and
  any other error in a step stopped the server too. `mixin/GameTestSequenceMixin`: once failed, a test's later steps are
  skipped, and an error fails only its test.
- The mixins load only in `runGameTestServer` (`--mixin.config dross.mixins.json` in `build.gradle`; Forge 1.21 reads
  no `[[mixins]]` from `mods.toml`) and the jar leaves them out.
- A test's relative positions count from its template's corner (forge-common.toml's `fixGameTestBlockPosAsserts`, on
  by default), one block higher than 1.20's structure block: every test task turns it off first (`build.gradle`).
- Tests ran at a random spot up to 15 million blocks out (1.20: the world's middle), the land kept running round the
  spawn point is a game rule, `spawnChunkRadius`, 2 chunks (1.20: 10), and each test's area is walled in with barrier
  blocks: `mixin/GameTestPlaceMixin` and `GameTestWallsMixin` put back 1.20's (mobs some tests stand just past their
  area froze or stood in a barrier). The mod's own code uses the spawn point only as a place to measure from, so the
  smaller spawn area changes nothing in play.
- The test server gets through ticks faster than far land loads: a wait counted in ticks needs room
  (`HunterCropsGameTest`'s 40,000).
- The server has no mod translations: chat read in a test is its keys (`GotoVillageGameTest` reads either).
- Forge 1.21 picks tests by batch name, and `@GameTestHolder`'s value is a name prefix: `tools/port/gametest_1_21.py`.

- [x] The whole mod builds (`dross-0.5.0-1.21.1-beta.jar`, 25.0 MB; no test class or mixin in it).
- [x] Full GameTest runs (387 tests): two in a row with 4 and 2 failures, each a different test bound to that world's
      seed or a crowded run (the Rift Chapel's and the cathedral's land round them, a tree arena's edge, a crow's leaf
      spot (fixed), a Rimehorn's rush, the crows' perches); each passed in three fresh worlds on its own.
- [x] The performance test: all 7 pass. Fighting means against 1.20.1's (December 18): empty 0.42 ms (0.48), giants
      1.92 (0.78), Cinder mobs 2.60 (1.55), Rimefall 4.35 (3.73), three bosses 1.61 (1.31), Emberdactyl 1.96 (1.94),
      the Lord of the Flock 1.58 (1.00); every 95th percentile under 13 ms (the limit 45).
- [x] The jar on a real Forge 1.21.1 server (`tools/release_check/`, seed 20261220): RESULT: ALL GOOD, 0 errors,
      0 exceptions; the cathedral, one trader at a plains village, the hub's two survivors and exit portal; every Dross
      area at 20 TPS (the "Can't keep up" lines while 256 new chunks are forced at once, as on 1.20.1).

### 1f. The user plays it
- [x] A new world: the trader's quest, the cathedral, the hub, every boss (the user, December 20, 2026: "all good").
      Fixed on the way: the quest markers and every camera-facing picture (1.21's camera already faces the viewer);
      **GeckoLib 4.9 calls `applyRotations(..., nativeScale)`, the old 5-argument one never** (the Lord of the Flock's
      death pose and height, his scythe and gourds, the knights' anchor; a reflection check of every override found no
      other); a frozen mob thaws as it dies (`ThawOnDeath`); a tidy-up's felling takes what lay on what it removed
      (`TreeFelling`); no Gravecrags region under 90000 blocks squared (`dimension/worldgen/MinRegionArea`); the health
      tags kept 2.5 s, with log lines if they drop out.

## Stage 2: NeoForge 1.21.1
- [ ] Gradle to NeoForge's ModDevGradle; `neoforge.mods.toml`; GeckoLib's NeoForge build.
- [ ] Script: `net.minecraftforge` to `net.neoforged` packages (923 imports in 274 files), `RegistryObject` to
      `DeferredHolder`, `ForgeRegistries` to `BuiltInRegistries`, `ForgeConfigSpec` to `ModConfigSpec`.
- [ ] Events: `TickEvent` to the Pre/Post tick events (199 uses), `LivingHurtEvent`/`LivingAttackEvent` to
      `LivingIncomingDamageEvent`/`LivingDamageEvent.Pre/Post` (the boss hit cap and damage rules), spawn events.
- [ ] Network messages to NeoForge payloads (9 files); global loot modifiers.
- [ ] Leftover compile errors (1-2 agents).
- [ ] Full tests, a real NeoForge server, the user plays it.
- [ ] Update `CLAUDE.md` (rule 1, commands, the project summary) and `README.md` for NeoForge 1.21.1.
- [ ] Merge into `main`; release as 0.6.0 for NeoForge 1.21.1.
