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
The user, December 22, 2026: rename what needs renaming, make NeoForge 1.21.1 the `main` branch once every test
passes; **no version bump and no 0.6.0 release yet** (more is coming first). Push only on the user's word.

### 2a. The build and the scripted renames [done December 22, 2026]
- [x] Gradle to NeoForge's **ModDevGradle 2.0.151** (`net.neoforged.moddev`), Gradle wrapper **9.2.1**, NeoForge
      **21.1.268**, GeckoLib **4.9.6** (`geckolib-neoforge-1.21.1`). `gradle.properties`: `neo_version`,
      `neo_version_range`, `loader_version_range` in place of Forge's; `META-INF/neoforge.mods.toml` (each dependency
      `type="required"`). Gone with ForgeGradle: `reobfJar`, `fg.deobf`, the output-folder merge, and the tests' turning
      off of `fixGameTestBlockPosAsserts` (NeoForge has none). VS Code: "Use Java 21 as Gradle JVM", never "Upgrade
      Gradle".
- [x] `tools/port/neoforge.py` (safe to run again; `--check <neoforge sources>` lists imports NeoForge lacks): the
      packages (`net.minecraftforge` to `net.neoforged.neoforge`, `net.neoforged.fml`, `net.neoforged.bus.api`,
      `net.neoforged.api.distmarker`), `@Mod.EventBusSubscriber` to `@EventBusSubscriber`, the tick events to their
      `Pre`/`Post` (the phase checks gone), `RegistryObject` to `DeferredHolder` (a `Holder` itself: no
      `getHolder()`), `ForgeRegistries` to `BuiltInRegistries`/`Registries`, `ForgeConfigSpec` to `ModConfigSpec`, the
      GameTests to `@GameTestHolder` + `@PrefixGameTestTemplate(false)`. 282 files.
- [x] By hand, keeping the behaviour (each read against both loaders' sources):
  - `Dross(IEventBus, ModContainer)`; the settings file through `modContainer.registerConfig`.
  - Network: the five messages are `CustomPacketPayload`s (`TYPE`, `STREAM_CODEC`) registered in
    `QuestNetwork.onRegisterPayloads`, sent with `PacketDistributor`; handlers run on the game thread.
  - Damage: Forge's `LivingAttackEvent` and `LivingHurtEvent` to `LivingIncomingDamageEvent` (the damage factor, the
    locks, the Rage, the Oracle); the boss hit cap stays after armour, on `LivingDamageEvent.Pre`; the Huntsman's rain
    arrows (their hit counted on `LivingDamageEvent.Pre`; an arrow let through by cancelling `ProjectileImpactEvent`).
  - `LivingChangeTargetEvent`'s `getNewAboutToBeSetTarget`; spawn checks' `Result.FAIL`; the Rage's effect cures
    (`fillEffectCures`, empty: milk still can't clear it) and `Applicable.Result.DO_NOT_APPLY`.
  - Plants: NeoForge has no `PlantType`; `canSustainPlant` gives a `TriState` and the plant's `mayPlaceOn` decides
    (the five Dross plants' overrides gone; `HardyCropBlock` asks the soil, then its own rule).
  - Rendering: the boss-bar and health-tag partial ticks from the `DeltaTracker`; the health tags and the Oracle's
    spell on the stage's `PoseStack`, the sky glow on the model-view matrix; the portal swirl a GUI layer above the
    camera overlays (`RegisterGuiLayersEvent`). The trophies' one-block render box is NeoForge's default (their
    overrides gone). The Moonsilver Spear's extras at the enchanting table through `isPrimaryItemFor`.
  - The test world: NeoForge's server makes `GameTestServer.create`'s flat world before it loads the normal one, so
    `mixin/GameTestWorldMixin` now builds the world from `server.properties` itself (as NeoForge's `Main` does, mod
    dimensions included) and starts the test server on it (`mixin/GameTestServerAccessor`).
  - `@EventBusSubscriber`'s `bus` is ignored in this NeoForge (each listener goes to the mod or the game bus by its
    event): every `bus = ...` taken out.
- [x] Data: `data/neoforge/loot_modifiers/`, `neoforge:loot_table_id`, the models' `neoforge:obj` and
      `neoforge:separate_transforms` loaders; NeoForge's common tags are all `c:`, so the coal and gold ore tags and the
      ore rates moved from `data/forge/tags` to `data/c/tags` (`tools/terrain/block_data.py`, the Huntsman's model tools
      and `worldgen.py`'s `#c:is_plains`/`#c:is_desert` write the same).
- [x] The whole mod compiles and `.\gradlew.bat build` makes `dross-0.5.0-1.21.1-beta.jar` (no test class or mixin
      in it).
- [x] `CLAUDE.md` (the summary, the commands, rule 1), the agents' briefs, `tools/release_check/` (a NeoForge server,
      `/neoforge tps`), the README's versions and the mod's description (the Portal Orb; no Necromancy).

### 2b. Tests
- [x] Full GameTest runs on new worlds (December 22, 2026): the first, 6 failures. **One a real port bug:
      NeoForge's `actuallyHurt` ignores the amount it's given** and reads the damage container: the Colossus's shell
      rules (ranged hits halved, pickaxes doubled) were silently off; it now writes its amount there first. The rest
      were the tests: a Rage test's golem still burning from a burning zombie's punch before the two were teammates
      (the fire put out with the landing), a Rimefall land sample with a Frostfolk village on it on that seed (village
      columns left out, like the lakes), the crow line's wait asking him to be idle (he can dash straight into a swipe:
      now "the line is over"), and a Rimehorn herd of 3 (as on November 5 under 1.20.1: seed-bound). The second
      (`neo_gt_2`): **1 failure, `theyAttackAtOnce`** (the moose and the Huntsman in a move at once within 30 s: luck;
      it failed 10 times in November and passed in the first run); every earlier failure passed.
- [x] The performance test: all 7 pass. **Its tick timer had been broken by the rename** (a listener doing both
      ends of the tick became a `Pre` one, so no tick was ever timed and every scenario "passed" at 0 ticks): split
      into `Pre`/`Post`, and a scenario that times no tick now fails. The numbers were taken while VS Code's Java
      language server (`nbcode64`, Oracle's Java extension) used about 16 of the 22 cores: fighting means against
      Forge 1.21.1's (December 20) Rimefall 4.30 ms (4.35), Emberdactyl 2.01 (1.96), the rest 1.2-4.7 ms (0.4-2.6)
      with 100+ ms hiccups even on the empty floor; all far under the limits. A clean comparison wants VS Code closed.
- [x] The jar on a real NeoForge 1.21.1 server (`tools/release_check/`, seed 20261222): RESULT: ALL GOOD, 0 errors,
      0 exceptions; the cathedral, one trader at a plains village, the hub's two survivors and exit portal, six Dross
      areas at 20 TPS, the showcase galleries not offered (their models not in the jar).

### 2c. Into `main`
- [x] Merge `port-1.21.1` into `main` (December 22, 2026, locally; push on the user's word).
- [ ] The user plays it. First look (December 22, 2026, branch `playtest-dec22`):
  - **17 blocks purple and black** (the glowing ones: vents, Emberweed, Frostbloom, Stormite Ore, the scarred
    netherrack...): their models still said `"forge_data"`, and NeoForge refuses a whole model for it. Now
    `"neoforge_data"`, from `tools/terrain/block_data.py` and `tools/port/data_1_21.py`.
  - **The Dross creative tab lagged**: each Lord of the Flock trophy drew every design's boxes (about 15,700 a slot)
    every frame. In inventory slots they're now pictures (first `tools/trickster/trophy_icons.py`, since December 26
    `tools/trophies/bake.py`), 3D everywhere else. The other bosses' trophies draw only their own design (a few
    hundred boxes).
  - The Harvest's scythe is his real one (the user: "needs way more detail").
  - Found by reading the code after: **no Dross plant went in a composter** (NeoForge reads only the
    `neoforge:compostables` data map): moved there, and the tests now ask the composter. The Huntsman's rain and aimed
    arrows count a hit past a shield, whatever armour took off (as on Forge).
  - Checked in the background while the user was away (no game window):
    - The jar on a real NeoForge server, a new seed (77031953): ALL GOOD.
    - Every registered thing has its English name.
    - Two full GameTest runs, both cut short. VS Code's Java helper (`nbcode64`) grew to 10.7 GB and the machine ran out
      of memory (0.2-0.6 GB free): tests took 3 to 50 times longer than in the morning.
      - `gt_dec22a`: 181 batches, 3 failures, all known.
      - `gt_dec22b` (on 6349fa40): 115 batches, 10 failures. Nine were tests waiting on far land (the seven Cinder mobs',
        two Emberdactyl), one a dark igloo floor; all in PLAN.md's known bugs. One was new: the trader's village worked
        out from the seed didn't match the world's on that seed. The test's fault, fixed the same evening: a village read
        back from disk has shorter street boxes than freshly made (PLAN.md, "The trader's village worked out from the
        seed").
    - The evening's full run with Oracle's Java extension turned off (Red Hat's does the same job): world `gt_dec22d`,
      387 tests in 11 minutes, 385 passed. The two failures: the known rat cave short of pipes (20) and the tree-shape
      test, whose open arena had water from a neighbouring test's structure run in (the test fixed: it skips water and
      lava). The run before it (`gt_dec22c`, the extension still on, cut short at 156 batches) had found one more test
      fault, fixed: the Lord of the Flock field test's "far" spot can be another boss's home (a rat cave).
  - **Trophies lagged when placed** (a CurseForge comment, December 26, 2026, on 0.5.0: "20 [Rat King] trophies
    placed together are more intimidating than the king itself"). GeckoLib drew every trophy again every frame, and
    whole again for each glowing layer: the Rat King's three times a frame, the Colossus's about eight (glow, cracks,
    five lava passes). Now every trophy, all five bosses, is an ordinary block model: `tools/trophies/bake.py` bakes
    each design's still pose (GeckoLib's own maths: bones, pivots, rotations, box and face UVs, inflation) into a mesh
    (`assets/dross/trophy_mesh/<boss>/design_<n>.bin`) and one texture sheet a boss
    (`textures/block/trophy/<boss>.png`, the Lord of the Flock's one a design), and the game's loader
    `dross:trophy_mesh` (`boss/trophy/client/TrophyMeshLoader`, `TrophyMeshGeometry`, `TrophyBakedModel`) turns it into
    the chunk's own quads: built once when the chunk is, then free every frame like any block. The glows are quads at
    full brightness in the translucent pass. Only the Colossus's moving lava keeps a block entity, drawing just its
    stream faces (`ColossusTrophyFlowRenderer`); the other four trophies have none any more. In the hand, on the
    ground and in frames the same baked model; in a slot a picture of it (`textures/item/<boss>_trophy/`). The
    GeckoLib sources (`geo/block|item/*_trophy*`, their animations and textures) stay in the project for the
    generators and are left out of the jar. Each boss's trophy generator runs the baker at its end. Checked: every
    design's bake drawn big against its preview, the Lord of the Flock's slot pictures against the GeckoLib-drawn
    ones (the same to under 1 colour step in 255). The jar grew about 3 MB (28 MB). Not yet seen in a game window.
    Checked with no game window (December 26): the build, and two full GameTest runs in new worlds, the laptop about half
    as fast as on December 22 (31 and 36 minutes):
    - `gt_dec26a`: 383 of 387. One known flake (an igloo floor dark for a moment) and three tests that failed by luck,
      fixed: the crow beside a player (something else hit the player), the crow's spawn on leaves (something in the way
      30 blocks up), the Rimehorn pack (now in its own batch). The igloo light checks now ask the light engine again
      over a dark floor and wait by the clock.
    - `gt_dec26c`: 380 of 387, none about trophies. Three seed-bound and already in PLAN.md's known bugs (the
      cathedral's spot touching a beach, 2 of its ground ring's columns, a tree in the air), the hub layout's timing
      check, the village light test out of ticks (its ceiling raised: each village took 20 s), and two not understood
      (PLAN.md, "Two tests failed once each on December 26").
- [ ] Later, when the user says: release as 0.6.0 for NeoForge 1.21.1.
