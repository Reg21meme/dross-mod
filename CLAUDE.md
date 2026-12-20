# Dross — Minecraft Forge mod

## Project summary
- Minecraft **1.20.1**, Forge **47.4.10** (recommended build), Java **17** (Temurin), Gradle 8.8 via the wrapper.
- Mod ID `dross`, display name `Dross`, base package `com.reg21meme.dross`, main class `Dross.java`.
- Mappings: `official` (Mojang names). Mod metadata: `src/main/resources/META-INF/mods.toml`, filled from `gradle.properties`.
- **GeckoLib 4.8.4** (Forge 1.20.1, `geckolib_version` in `gradle.properties`) draws and animates the boss models. It's a required dependency: players need it installed too (`mods.toml` lists it). `build.gradle` remaps its mixin refmap in the dev runs (`mixin.env.*` properties) and turns off its example mobs (`geckolib.disable_examples`).
- GitHub: https://github.com/Reg21meme/dross-mod (branch `main`).
- **Settings file** `config/dross-common.toml` (November 5, 2026; `DrossConfig`, a COMMON config registered in `Dross.java`): the portal site's distances from spawn (`portal_site`), the trader at a village or on his own and how far out (`trader`), the Weathered Letter's chance (`quest`), the knight ruins' spacing, how many near spawn and how far, and their knights' return time (`knight_ruins`, November 19, 2026; the Nether's ruins' spacing, `netherSpacing`, November 25), the boss-site planner's threads and the lair and volcano builders' milliseconds a tick (`performance`). The `portal_site`, `trader` and `knight_ruins` values (all but `knightsReturnMinutes`) are saved in each world when it's first loaded (`DrossWorldSettings`, `data/dross_world_settings.dat`) and read from there ever after, so changing the file only affects new worlds. Each area reads its values through `DrossConfig` (with defaults before it's loaded); adding a setting: add it in its own section and say so in the README's "Settings".
- The user is a **beginner**. Explain changes in plain language. **Never commit or push unless the user asks.**

## Commands (Windows, run from the project folder)
- Build: `.\gradlew.bat build --console=plain` (output jar: `build/libs/dross-<version>.jar`)
- Run the game: `.\gradlew.bat runClient --console=plain`. This blocks until the game window closes. The user often closes the game themselves, which is normal.
- Game logs: `run/logs/latest.log` (and `debug.log`). Crash reports: `run/crash-reports/`.
- If a first-time setup fails with `NoSuchFileException` under `.gradle/caches/forge_gradle/maven_downloader`, that is a flaky parallel download. Re-run the same command.
- To test commands in-game, create the world with **Allow Cheats: ON**.
- Headless checks: `.\gradlew.bat runGameTestServer --console=plain` runs every GameTest without a game window. Add `-PgameTestWorld=<new folder>` for a brand-new world (the folder under `run/` must not exist yet; otherwise it reuses `run/world`). Confirm the `All N required tests passed :)` line: a datapack load failure can still exit 0. In a test, a wait step never fails by itself (Minecraft retries it until the test's tick limit, hours away): keep the failure and let a watchdog sequence fail the test (`BOSS_GUIDE.md`, Tests).
- Performance test (November 19, 2026, the user: "add a performance test"): `.\gradlew.bat runGameTestServer -PgameTestNamespaces=dross_perf -PgameTestWorld=<new folder> --console=plain` (`perf/ServerPerfProbeGameTest`, its own namespace, so the normal run leaves it out): seven scenarios one after another (an empty floor, 6 Silverwood Giants, the Cinder Wastes' mobs, Rimefall's animals and the Frostfolk, three bosses at once, the Emberdactyl and its young, the Lord of the Flock in stage 3 against 6 iron golems: December 18, 2026, fighting mean 1.0 ms, 95% 2.2 ms) standing still and then fighting (raged), every server tick timed; a scenario fails if its fight's mean tick is over 25 ms or its 95th percentile over 45 ms. Each line also counts the fighter-ticks spent frozen off the land Minecraft keeps running (a mob there doesn't move and costs nothing; the Emberdactyls' scenario about 4.5%, November 20). The numbers go to the log ("[perf]") and `run/perf/server_perf.txt`. The frame rate in the real game: `tools/release_check/` (`WorldProbe.java.template`; its README).
- The jar's size (November 25, 2026, the user: what takes the most space in the jar): `python tools/release_check/jar_size.py build/libs/dross-<version>-1.20.1-beta.jar [older jar]` (its folders, file types, biggest files, sounds and pictures nothing may use, what grew; its README).
- GameTests live in `src/main/java` (files named `*GameTest.java`) but **stay out of the mod jar**: `build.gradle`'s `jar` task excludes them and the test-only helpers `dimension/TerrainProbe`, `dimension/TerrainSurvey` and `enchant/RisenTestWait`. A new test-only helper class goes on that list, and game code must never use a test class (the jar would break).
- **Showcase-only models stay out of the jar too** (the user, November 7, 2026: "do not include the showcase galleries ... you can keep it in my system"; about 12 MB, the jar 28 MB to 15 MB): `build.gradle`'s `jar` task leaves out the Rimefall candidates' statues (`geo|textures|animations/entity/rimefall/`), the fire servant candidates (all but `firestorma`, the fire tornado's look), the Emberdactyl egg's looks the fight never wears (E3A, E3C, E3D) and the frozen copies of the moving fire designs (`fire/emberdactyla`, `emberyounga`, `mobhermit*`, `mobpallbearer*`: the game draws those from `firemob/`), the Blightwood candidates (`geo|textures|animations/entity/blight/`, November 7, 2026), the elemental knights (`geo|textures|animations/entity/knight/`, November 7) and the trickster candidates (`geo|textures|animations/entity/trickster/`, November 26). The dev runs and the tests keep them. In the jar `boss/ShowcaseOnly` sees they're missing: `/dross showcase boss_designs cinder_wastes`, `... rimefall`, `... blightwood`, `... trickster` and `/dross showcase knights` aren't offered, the Emberdactyl gallery skips those eggs, and a candidate whose model is missing isn't drawn. A new gallery-only model goes on that list; never one the real game draws.

## Rules for every agent
1. Forge 1.20.1 / Java 17 APIs only. Use `DeferredRegister` for all registrations. Watch out for newer-version APIs that don't exist here: no `ResourceLocation.fromNamespaceAndPath` (use `new ResourceLocation(Dross.MODID, "path")`), no data components, no NeoForge classes, no `neoforge.mods.toml`.
2. **Shared files: only ADD your own entries.** Never rewrite, reorder, rename or remove another area's entries. Shared files are:
   - `Dross.java`: add one line per thing you need registered on the mod event bus (for example `ModBlocks.BLOCKS.register(modEventBus);`). If `modEventBus` doesn't exist yet, add `IEventBus modEventBus = context.getModEventBus();` once at the top of the constructor.
   - Registry classes in `com.reg21meme.dross.registry`: `ModBlocks`, `ModBlockEntities`, `ModItems`, `ModEntities`, `ModParticles`, `ModCreativeTabs`, `ModEnchantments`, `ModLootModifiers`, `ModSounds`, `ModTreeDecorators`, `ModDensityFunctions`, `ModFeatures`, `ModPlacementModifiers`, `ModEffects`, `ModStructures` (create one if it doesn't exist yet, holding only the `DeferredRegister` and your entries).
   - `ModCreativeTabs`: the Dross tab is grouped by kind, in this order (the user's request): 1. blocks, 2. quest items, 3. trophies, 4. spawn eggs, 5. weapons and tools, 6. materials (Raw Moonsilver, Moonsilver Ingot, Stormite Shard), 7. crops (Frostroot, Snow Lichen, Rimeberries). Add a new item at the end of its group; the comment in the file lists the groups.
   - `src/main/resources/assets/dross/lang/en_us.json`: add keys only.
   - `DrossColors.java` (`com.reg21meme.dross.DrossColors`): add constants in your own area's section, and change only your own area's values.
3. **Stay in your own area** (see the table below). If you need something from another area, don't build it. Report it as "Needs from <area>: ...".
4. Prefer your own `@Mod.EventBusSubscriber` classes inside your package over adding event code to `Dross.java`.
5. After changes, run `.\gradlew.bat build --console=plain` and fix any errors **in your own area**. If the error is in another area's code, report it instead.
6. Finish with a short, beginner-friendly explanation: what you added, which files, and how to test it in-game.
7. Don't commit.
8. **Colors come from `DrossColors`.** Never hard-code a color in feature code (particles, glows, text styles, spawn eggs). If you need a new color, add a labeled constant in your area's section of `DrossColors`. Some older code still has hard-coded colors; move it onto `DrossColors` when you next change that code.
9. **`/dross` command names** say what kind of thing a command is about and which one, so they stay clear as more bosses and places arrive (world-builder adds them to `command/DrossCommand`; if you need one, report it as "Needs from world site"):
   - `goto <place>`: teleports (`goto cathedral`, `goto hub`, `goto trader`, `goto sewer`, `goto lake`, `goto hermit_cave`). A kind of place names its kind first: `goto biome <name>` (one per Dross biome) and `goto lair <boss>` (`goto lair colossus`, `goto lair ratking`, `goto lair emberdactyl`).
   
-
 
`showcase
 
<kind>
 
[<boss>]`:
 
test
 
showcases
 
(`showcase
 
boss_designs
 
colossus`,
 
`showcase
 
boss_designs
 
ratking`,
 
`showcase
 
boss_designs
 
rimefall`,
 
`showcase
 
boss_designs
 
cinder_wastes`,
 
`showcase
 
boss_designs
 
blightwood`,
 
`showcase
 
knights`
 
(the
 
ten
 
real
 
knights),
 
`showcase
 
boss_designs
 
knights`,
 
`showcase
 
knight_ruins
 
[<element>]`,
 
`showcase
 
boss_sounds
 
knights`,
 
`showcase
 
boss_designs
 
emberdactyl`,
 
`showcase
 
cinder_mobs`,
 
`showcase
 
boss_sounds
 
emberdactyl`,
 
`showcase
 
mob_sounds
 
cinder_wastes`,
 
`showcase
 
rats`,
 
`showcase
 
boss_sounds
 
ratking`,
 
`showcase
 
trophies
 
colossus`,
 
`showcase
 
trophies
 
ratking`,
 
`showcase
 
trophies
 
huntsman`,
 
`showcase
 
rimefall_mobs`,
 
`showcase
 
mob_sounds
 
rimefall`,
 
`showcase
 
bossbars
 
huntsman`,
 
`showcase
 
boss_sounds
 
huntsman`,
 
`showcase
 
frostfolk_villages`,
 
`showcase
 
frostfolk_igloos`,
 
`showcase
 
hermit_caves`,
 
`showcase
 
hub_camps`,
 
`showcase
 
silverwood_giants`).
 
A
 
new
 
boss
 
adds
 
one
 
literal
 
under
 
each
 
kind
 
it
 
has;
 
a
 
boss's
 
minions
 
get
 
their
 
own
 
kind
 
(`showcase
 
rats`).
   - `goto lair huntsman` (the nearest Huntsman's village), `goto village [<x> <z>]` (the nearest hunter village) and,
     a test tool for now, `locate villages` (the 5 nearest, with [go] buttons); `goto ruin [<element>]` and `goto ruin <x> <z>` (the
     nearest elemental knights' ruin, of an element, or the one nearest a spot: in the Nether the Nether's, else the
     Overworld's) and `locate ruins` (the 8 nearest, with [go] buttons); `showcase frostfolk` (the Frostfolk, Rimefall's
     villagers; never call them hunters).
   - `boss <action> <boss>`: boss test tools (`boss summon colossus`, `boss arena colossus`, `boss summon ratking`, `boss arena ratking`, `boss summon huntsman`, `boss arena huntsman`), and `boss arena bedrock` (a spawn-proof test arena for any boss).
   - `trader <action>`: the trader (`trader sendhome`).
   - `showcase oracle_spell [big|medium]` (the Blind Oracle's spell, cast towards where you look: the big one for a land,
     the medium one for a boss's home) and `showcase barrier_fall` (a land's
     barrier falling in front of you): on show only, nobody's quest changes.
   - `quest <action>`: quest progress (`quest status`, `quest reset`, `quest complete`; the Blind Oracle's quests, step 19: `quest skip`, `quest set <quest>`).
   - `rage <action>`: the Rage Wand's teams by command (`rage team <targets> <team>`, `rage clear <targets>`).
   - `health_tags [on|off]`: each Dross boss's health as numbers over its head, for that player only, off by default,
     no cheats needed (the boss area's `boss/BossHealthTags`, `BossHealthTagsMessage`, `boss/client/BossHealthTagsClient`;
     December 19, 2026). Every `DrossBoss` shows one (`showsHealthTag`, `tagHealth`): never a showcase one, the Wild
     Hunt's shared bar over the moose, none over the Lord of the Flock while its clones are out.
   - `siege <action>`: the Fallen Cathedral's siege (`siege status`, `siege reset`, `siege break`; step 3).
10. **Making a new boss (or mini-boss): follow [`BOSS_GUIDE.md`](BOSS_GUIDE.md)** step by step: questions up front, a separate linked copy if other sessions are working, a Python generator in `tools/<boss>/` reusing the golem kit, checking every preview yourself, the Java and showcase commands, GameTests, the in-game photo check (`tools/photo_booth/`), the hand-over, and the docs after the user's pick. **Every boss's previews go in its own folder, `boss-previews/<biome>/<boss>/`**, in the folder of the biome it lives in (`cinder_wastes/cinder_colossus/`, `blightwood/rat_king/`, `rimefall/`; the user's request, October 18) (minions in a subfolder); nothing goes straight into `boss-previews/`.

## Areas and ownership
| Area | Agent | Owns |
|---|---|---|
| Dimension | `dimension-builder` | `com.reg21meme.dross.dimension.*`; `data/dross/dimension/`, `data/dross/dimension_type/`, `data/dross/worldgen/`; Dross mob equipment (skips risen undead; marks geared mobs for `DrossMobGear.hasDrossGear`); the hub's safe zone (no natural hostile spawns near `DrossHub.CENTER`); the lower monster limit in Silverwood Forest and the Gravecrags (`dimension/DrossMonsterLimit`); **the terrain** (Terrain v1): noise settings, density functions (`dross:hub_falloff`), the five biomes and their spawn lists, surface rules, world-generation features and their Java (`dimension/worldgen/`, `registry/ModFeatures`, `ModTreeDecorators`, `ModDensityFunctions`, `ModPlacementModifiers`), the 38 terrain blocks and 3 materials (`dimension/block/`) with their assets, tags, recipes and loot, `tools/terrain/` (the generators; `worldgen.py` holds every tuning number), `block-previews/`, `terrain-previews/`, the Dross sky/fog/light (`dimension/client/`), and `DrossBiomes` (biome keys, `findNearest`); the `dross:not_on_hub` placement filter (`dimension/worldgen/NotOnHubFilter`: trees, giant mushrooms and ice spikes keep 24 blocks past the hub's footprint, plant patches 8, ores 8 from 8 under its ground up; `HUB_TREE_MARGIN`, `HUB_PLANT_MARGIN`, `HUB_ORE_MARGIN`, `HUB_ORE_DEPTH` in `worldgen.py`) and writing the JSON of the hub's, the portal site's and the Rift Chapel's structures (`worldgen.py` owns those folders; their Java is Portal's, World site's and Villager's; November 4, 2026); **the sewers** (The plan, step 11: `dimension/sewer/` (the `dross:sewers` and `dross:rat_cave` structures, their maze planner and pieces, every number in `SewerTuning`, the `RatCaves` and `Sewers` API, the rat cave's spawn list `RatCaveSpawns`), `registry/ModStructures`, the underground `dross:sewers` biome and its depth climate `dross:climate/sewer_depth`, the rat spawn weights (`worldgen.py`, SEWERS section), Sewer Sludge (`dimension/block/SewerSludgeBlock`), the Blight Vent (`dimension/block/BlightVentBlock`), the `dross:not_near_sewer_entrance` placement filter, `tools/terrain/preview_sewers.py` and `terrain-previews/sewers/`); **Rimefall's big frozen lakes and its Rimehorn herds** (The plan, step 14: `dimension/rimefall/` (`RimefallAreas`, the plan per Rimefall patch; `RimefallLake`, `RimefallLakeStructure`, `RimefallLakePiece`, the `dross:rimefall_lake` structure in `registry/ModStructures`; `RimehornHerdFeature`, `dross:rimehorn_herd` in `registry/ModFeatures`; every number in `RimefallTuning`), the `dross:not_on_rimefall_lake` placement filter, Rimefall's and Silverwood's moose spawn weights (`worldgen.py`); where Rimefall's hunter villages go (`RimefallVillages`, the planner's `HUNTSMAN_VILLAGE` and `HUNTER_VILLAGE` uses, October 23)); **the boss-site planner** (The plan, step 12: `dimension/sites/` and its `dross:boss_site` structure placement in `registry/ModStructures`, `terrain-previews/boss_sites.png`; bosses plug their own fit tests into it); **the land wards** (The plan, step 19, November 9, 2026: `dimension/ward/` (`LandWard`, and in `client/` `LandWardEdge`, `WardStreakParticle`, `WardRuneParticle`, `LandWardClientSetup`), the `dross:ward_streak` and `dross:ward_rune` particles in `registry/ModParticles`, their sprites and the preview `terrain-previews/ward_edge.png` from `tools/terrain/ward_particles.py`) and Silverwood's monster list without zombies and skeletons, the Silverwood Giant in it (`worldgen.py`'s `SILVERWOOD_GIANT_WEIGHT`, `SILVERWOOD_KEEPS`; step 19) |
| Portal | `portal-builder` | `com.reg21meme.dross.portal.*`; the frame block `dross:dross_portal_frame` and the portal block `dross:dross_portal` (definitions, assets, tags); the frame's ambient particles and sound; the **Portal Orb** item (`dross:portal_orb`, `portal/PortalOrbItem`, since November 24, 2026; the Rift Key before) and lighting a frame with it (replaces the netherite ingot; lighting the cathedral's own frame is reported to Quest, `TraderProgress.portalLit`); blocking portal lighting inside the Dross; the portal's look (texture, particles, screen overlay); teleporting; the **hub** at Dross 0,0 (`portal/DrossHub`: structure and exit portal); the frame's creative-only block item; the Portal Orb and frame entries in the "Dross" creative tab; the arrival sequence (title, piano notes, and *when* `dross:entered_the_dross` is granted and the Guide Book is given, both through `quest-builder`'s API; the advancement JSON belongs to Quest); the hub as a world-generation structure made with the Dross land at 0,0 (November 4, 2026: `dross:dross_hub`, `portal/DrossHubStructure`, `DrossHubPiece`, `DrossHubPlacement`, its entries in `registry/ModStructures`; its ground level from the seed, `DrossHubGround`; `DrossHub.layout(server)`, pure arithmetic, for the survivors, the filters and the arrival) and `DrossTeleporter.findSafeSpot`; the survivors' camp at the spire's steps (`portal/camp/`: `HubCamp`, where its template goes with the hub's land and where they live in it, and the generated `HubCampDesigns`; templates `data/dross/structures/hub_camp/`, made by `tools/hub_camp/camps.py`, previews `shrine-previews/hub_camp/`) |
| World site | `world-builder` | `com.reg21meme.dross.world.*` (the site location `PortalSite` and its API; the **castle**, the Fallen Cathedral, around a frame made of `portal-builder`'s frame block, as a world-generation structure since November 4, 2026 (`dross:portal_site`: `world/PortalSiteStructure`, `PortalSitePiece`, `PortalSitePlacement`, its entries in `registry/ModStructures`; its spot from the seed, `SiteFinder`, `SiteRules`, `SiteSpot`, `SiteVillages`; the trees round it felled once its land is loaded, `SiteTidy`); the "leaking" dead plants and cracked blocks around it, `SiteLeak`; its **siege**, five elemental knights round it and a barrier until they're dead (`world/CathedralSiege`, `CathedralWard`, `CathedralSiegeData`; the boss area's knights with their ruin guard behaviour; `/dross siege status|reset|break`, `command/SiegeCommands`; "Siege Broken", granted through Quest's helper)); `com.reg21meme.dross.command.*` (the `/dross` command root and its names (see rule 9); `/dross goto cathedral`, `/dross goto hub` and `/dross goto trader`; its `trader`, `quest` and `boss` subcommands call the villager, quest and boss areas' logic; `/dross showcase boss_designs colossus` (`command/GolemShowcase`) lines up the boss area's golem designs and drives their showcase controls (dormant, erupt, erupted, break, core, die, walk, idle); `/dross showcase trophies colossus`, `/dross showcase trophies ratking` and `/dross showcase trophies huntsman` (`command/TrophyShowcase`) place the boss area's trophy designs in a row; `/dross showcase boss_designs ratking` (`command/RatKingShowcase`) lines up the Rat King designs and plays their animations (sleep, wake, idle, walk, burrow, popup, rage, die); `/dross showcase rats` (`command/RatShowcase`) lines up his rats, regular and enraged (idle, run); `/dross showcase boss_sounds ratking` (`command/RatSoundShowcase`) lists his and the rats' sounds with play buttons; `/dross showcase boss_designs rimefall` (`command/RimefallShowcase`) builds a snowy gallery of the boss area's Rimefall candidates (the user's picks, bosses then regular mobs); `/dross showcase rimefall_mobs` (`command/RimefallMobShowcase`) lines up Rimefall's animals and plays their animations; `/dross showcase mob_sounds rimefall` (`command/RimefallMobSoundShowcase`) lists their sounds with play buttons; `/dross showcase bossbars huntsman` (the boss area's `HuntsmanBarShowcase`) shows the Huntsman's boss bars; `/dross showcase frostfolk_villages` (`command/HunterVillageShowcase`) builds the boss area's village designs and the Huntsman's lodge; `/dross showcase frostfolk_igloos` (`command/HunterIglooShowcase`) builds the boss area's igloo templates and decorations; `/dross boss summon ratking` and `/dross boss arena ratking` (the boss area's `BossCommands`, `RatKingArena`); `/dross boss summon huntsman` and `/dross boss arena huntsman` (the boss area's `BossCommands`, `HuntsmanArena`); `/dross boss arena bedrock` (the boss area's `BedrockArena`)); the two **shrine designs** the user picked, No. 1 Fallen Cathedral and No. 2 Shattered Spire (`world/shrine/`: `ShrineDesign` places one, `ShrineDesigns` is generated; templates in `data/dross/structures/shrine/`, made by the Python generator in `tools/shrines/`, previews in `shrine-previews/`); `GroundFit` reading the Dross ground tags `#dross:fit_surface` / `#dross:fit_soil`; `/dross goto biome <name>` (`command/GotoBiome`), `/dross goto lair colossus` and `/dross goto lair ratking` (`command/GotoLair`, the rat cave through `dimension/sewer/RatCaves` and `boss/ratking/lair/RatKingLair`), `/dross goto sewer` (`command/GotoSewer`, through `dimension/sewer/Sewers`), `/dross goto lake` (`command/GotoLake`, through `dimension/rimefall/RimefallAreas`), `/dross goto lair huntsman`, `/dross goto village` and the temporary `/dross locate villages` (`command/GotoVillage`, through `dimension/rimefall/RimefallVillages` and the boss area's `HuntsmanVillages`), `/dross showcase frostfolk` (`command/FrostfolkShowcase`, the boss area's Frostfolk, one of each calling, and their controls); `/dross showcase boss_designs cinder_wastes` (`command/FireShowcase`, the boss area's fire servant candidates in a gallery), `/dross showcase boss_designs emberdactyl` (the same, the Emberdactyl's looks, with the boss area's `EmberVolcano` going up behind them) and `/dross showcase cinder_mobs` (the same, the Cinder Wastes' mobs); `/dross showcase hermit_caves` (`command/HermitCaveShowcase`, the boss area's hermit crab caves) and `/dross goto hermit_cave` (`command/GotoHermitCave`, through the boss area's `HermitCaveSites`); `/dross showcase hub_camps` (`command/HubCampShowcase`, the Portal area's camp candidates, each at a Shattered Spire); `/dross showcase boss_designs blightwood` (`command/BlightShowcase`, the boss area's Blightwood candidates in a gallery); `/dross showcase knights` (`command/KnightShowcase`, the boss area's ten real knights on show, element by element round broken portals, and buttons playing their moves; the design candidates' gallery is `/dross showcase boss_designs knights`); `/dross showcase knight_ruins [<element>]` (`command/KnightRuinShowcase`, the boss area's knight ruin candidates, all five elements side by side or one element, a row for each of its biome areas, with their knights on guard); `/dross showcase boss_sounds knights` (`command/KnightSoundShowcase`, the knights' sounds with play buttons); `/dross goto ruin [<element>]`, `/dross goto ruin <x> <z>` and `/dross locate ruins` (`command/GotoRuin`, through the boss area's `KnightRuins`; the Nether's ruins when used in the Nether); `/dross showcase silverwood_giants` (`command/SilverwoodGiantShowcase`, the boss area's Silverwood Giant in its three looks, and its controls); `/dross showcase boss_designs trickster` (`command/TricksterShowcase`, the boss area's trickster candidates frozen in a dead field, step 20); wiring `/dross quest skip` and `/dross quest set <quest>` (Quest's `QuestCommands`; step 19) |
| Villager | `villager-builder` | `com.reg21meme.dross.villager.*`; trader entity, renderer, his hut (the Rift Chapel, `TraderHut.DESIGN`, drawn in `villager.hut`), since November 4, 2026 a world-generation structure, one per world, at the edge of a village the seed picks, with its trader and a path to the village's nearest street (`dross:rift_chapel`: `villager/RiftChapelStructure`, `RiftChapelPiece`, `RiftChapelPathPiece`, `RiftChapelPlacement`, their entries in `registry/ModStructures`; which village and where, from the seed, `TraderVillages`; the API `RiftChapels`; the "once a village" rule, `TraderVillageData`; the trees felled by its trader, `RiftChapelTidy`; working his home out as the world loads, and the Generate Structures warning, `RiftChapelEvents`), his right-click going to Quest's trader talk (`DrossTrader.mobInteract`, `TraderDialogue.talk` with his `Speaker`: his lines in chat, the puff as he makes a Portal Orb) and his quest marker over his head (`DrossTraderRenderer`), his shop (the Guide Book only, once he's made a player an orb), the Admin Sword (item and texture), the Admin Sword entry in the "Dross" creative tab, spawn egg, `/dross goto trader` logic (`TraderCommands`); the **skins** (`villager/TraderSkins`: 1 Hooded Watcher, 2 The Archivist, 3 Ragged Seeker, 8 Blind Oracle; textures in `textures/entity/trader/`, drawn by `tools/skins/`, previews in `skin-previews/`); **the survivors** at the hub (`villager/Survivor*`, entity `dross:survivor`: the Blind Oracle and the Ragged Seeker); the Blind Oracle's right-click going to Quest's quest talk (`Survivor.mobInteract`, `OracleDialogue.talk`) and the quest marker over his head (`villager/client/QuestMarkerRenderer`, drawn from `SurvivorRenderer` and, for the trader's quest, `DrossTraderRenderer`; its texture `textures/gui/quest_markers.png` and preview `skin-previews/quest_markers.png` by `tools/skins/quest_markers.py`; step 19) |
| Enchantments | (removed) | Nothing since November 23, 2026: Necromancy and Deathforged were taken out of the mod (The plan, step 6). |
| Quest | `quest-builder` | `com.reg21meme.dross.quest.*`; player progression: the Weathered Letter item (it names the trader's Rift Chapel, through Villager's `RiftChapels`) and its Nether chest loot (global loot modifier, `registry/ModLootModifiers`, `data/dross/loot_modifiers/`, `data/forge/loot_modifiers/`); per-player quest progress saving (`SavedData` by player UUID, with a public API other areas call); the Dross advancement tab and **all** Dross advancements (`data/dross/advancements/`, their lang keys, and the shared grant helper); the Dross Guide Book item (and the first-arrival flag); `/dross quest` logic; the advancement icon items (`dross:wings_clipped_icon`, `hunter_hunted_icon`, `set_in_stone_icon`, `down_the_drain_icon`, and since November 19, 2026 the Oracle's land quests' `giant_slayer_icon`, `into_the_ashes_icon`, `beneath_the_rot_icon`, `first_frost_icon`: the user's picks GS24, IA14, BR21, FF14, `tools/icons/quest_icons.py`, preview `quest-previews/advancement_icons/icons.png`) and their tool `tools/icons/`; **the Blind Oracle's quest line** (The plan, step 19, November 9, 2026: `quest/oracle/` (the list `OracleQuests` and `OracleQuest`, each player's progress `OracleProgress` and `OracleRecord` (saved in `QuestProgressData`), `OracleState`, his talk `OracleDialogue`, the kill counting `OracleKills`, the rules other areas ask `OracleRules` and `OracleBoss`, the marker `OracleMarker`, the network channel `QuestNetwork` and its `OracleSyncMessage`, the fireworks `OracleFireworks`, `OracleEvents`), `quest/client/OracleClientState`, the kill tags `data/dross/tags/entity_types/oracle/`, its seven advancements and the chain, its lang keys `dross.oracle.*`, `/dross quest skip|set` and the `quest-builder` agent's how-to for adding a boss's quests); **the Dross Trader's quest** (PRE_DROSS_PLAN.md, stage T1, November 24, 2026: `quest/trader/` (`TraderState`, each player's `TraderRecord` (saved in `QuestProgressData`, with the world's "cathedral lit" flag), `TraderProgress` (the only way to change it), his talk `TraderDialogue`, the nearest uncleared ruin off the server thread `TraderRuins`, `TraderQuestEvents` (the boss area's `KnightRuinClearedEvent`)), his lines `dross.trader.*`, the advancements `knightfall` and `portal_orb`). Later: boss progression. The trader himself, his chapel and his shop stay with Villager, which calls Quest's trader talk |
| Boss | `boss-builder` | `com.reg21meme.dross.boss.*`; the bosses and mini-bosses, starting with the **Cinder Colossus** golem: its entity (`boss/golem/CinderColossus`, `GolemAction`, `GolemAttributes`, the generated `GolemDesigns`), renderer and layers (`boss/golem/client/`), its entity type in `registry/ModEntities`, its design (the user's pick, **3G Saddleback**; model, animations and textures in `geo/`, `animations/` and `textures/entity/cinder_colossus/`, made by the Python generator in `tools/golems/`, previews in `boss-previews/cinder_wastes/cinder_colossus/`; the other candidates of rounds 1-3 archived in `tools/golems/designs/round1/`-`round3/` and `boss-previews/cinder_wastes/cinder_colossus/round1/`-`round3/`), the GeckoLib dependency, and the boss fights: the Colossus fight (`ColossusAttackGoal`, `ColossusStage`, every number in `ColossusTuning`), its minions (`GolemMinion`, `StoneGolem`, `LavaGolem`), projectiles (`ColossusRock`, `LavaBlob`), the temporary lava and fire blocks (`CinderLavaBlock`, `CinderFireBlock`, `LavaPools`; in `registry/ModBlocks`), its sounds (`registry/ModSounds`, `assets/dross/sounds.json`), its spawn egg and its minions' (stone golem, lava golem), the **trophies** (`boss/trophy/`: the `dross:colossus_trophy` block, its block entity (`registry/ModBlockEntities`) and item, their GeckoLib renderers and layers in `boss/trophy/client/`, the generated `TrophyModels`; made by `tools/golems/kit/trophies.py`, previews `boss-previews/cinder_wastes/cinder_colossus/trophies.png`) and the trophy drop, the custom boss bar (`boss/client/DrossBossBars`), the test commands' logic (`boss/BossCommands`, `boss/BossArena`, `boss/BedrockArena`; world-builder wires them into `/dross boss`), granting "Set in Stone" (through Quest's helper), and later boss progression (with Quest). Design: see The plan, step 8; the stone and lava golems as wild Cinder Wastes mobs (`WildGolemSpawns`, `WildLavaGolemTopUp`); **the Colossus lair** (`boss/lair/`: the lairs on the boss-site planner (`LairFinder`, `LairSetup`), built lazily near players (`LairPlacer`, `LairBuilder`), the volcano, the rise (no respawn), the `ColossusLair` API, previews `boss-previews/cinder_wastes/cinder_colossus/lair_*.png` from `tools/golems/lair_preview.py`); **the Rat King** (The plan, step 9: `boss/ratking/` (`RatKing`, `RatKingAction`, `Rat` for both kinds of rat, `RatKingEvents`, the generated `RatKingDesigns` and `RatDesigns`, `client/`), his and the rats' entity types and the `dross:zzz` particle (`registry/ModEntities`, `ModParticles`), the Python generator `tools/ratking/` and its previews `boss-previews/blightwood/rat_king/`, their original sounds (`tools/ratking/sounds.py`, `registry/ModSounds`, `assets/dross/sounds.json`, `assets/dross/sounds/rat_king|rat|enraged_rat/`), his and the rats' spawn eggs; **his fight** (`RatKingAttackGoal`, `RatKingBurrow`, every number in `RatKingTuning`, the poison ball and cloud `PlagueBall`, `PoisonCloud` (`registry/ModEntities`), his boss bar (the user's pick of nine designs: `tools/ratking/bossbars.py` makes `textures/gui/rat_king_bar.png` and the generated `boss/client/RatKingBarArt`; drawn by `DrossBossBars`), `boss/RatKingArena`, granting "Down the Drain" through Quest's helper); his **trophies** (`boss/ratking/trophy/`: the `dross:rat_king_trophy` block, block entity and item, `client/` renderers and layers, the generated `RatKingTrophyModels`, made by `tools/ratking/ratkit/trophies.py`, previews `boss-previews/blightwood/rat_king/trophies/`) and the trophy drop (shared with the Colossus: `boss/trophy/TrophyRewards`); `boss/BossChase` (both bosses steer straight at their target when the way is clear); his home in the rat caves (`boss/ratking/lair/`: asleep on the nest, never back once beaten, his snores at the grand entrance, the stronger cave Ravagers, the rats' spawn rules (dim light in the sewers); the caves themselves are Dimension's, step 11)); **the Rage Wand** (The plan, step 10: `boss/rage/`, the `dross:rage` effect in `registry/ModEffects`, its textures drawn by `tools/ragewand/draw.py`); **the Rimefall candidates** (The plan, step 13: `boss/rimefall/` (`RimefallCandidate`, the generated `RimefallDesigns`, `RimefallBlocks`, `client/` with the real-block layer), the entity type `dross:rimefall_candidate` in `registry/ModEntities`, the Python generator `tools/rimefall/` and its previews `boss-previews/rimefall/`); **Rimefall's animals** (The plan, step 14: `Rimehorn`, `Moose`, `PondSkater` and `PondSkaterPart`, `RimefallAnimals` (their spawn rules), `RimefallAnims`, every number in `RimefallMobTuning`, `client/RimefallMob*`, their entity types, sounds and spawn eggs; `tools/rimefall/mobs.py`, `rimemobs/`, `rimekit/mobkit.py` (their skeletons and animations) and `tools/rimefall/sounds.py`; previews `boss-previews/rimefall/mobs/`); **the Huntsman** (The plan, step 14 part 4: `boss/huntsman/` (his fight: `HuntFight`, `HuntStage`, `HuntGoal`, `WildHuntGoal`, `FootGoal`, `MooseGoal`, `HuntsmanPair`, `Bola`, `HuntSpear`, `SnaredEffect` (`dross:snared` in `registry/ModEffects`), `HuntsmanFightEvents`, every number in `HuntsmanTuning`; `boss/HuntsmanArena`; his spawn egg; granting "The Hunter Hunted" through Quest's helper; and `HuntsmanBarShowcase`), his boss bars (`boss/client/HuntsmanBarArt`, `textures/gui/huntsman_bar.png`), the hunter villages and his lodge (`boss/huntsman/village/`, `data/dross/structures/hunter_village/`; built in the world by `HunterVillageStructure`/`HunterVillagePiece`, `dross:huntsman_village` and `dross:hunter_village` in `registry/ModStructures`; him at home, `HuntsmanVillages`, `HuntsmanVillageData`), the hunter designs (`tools/rimefall/rimedesigns/d10_hunters.py`, `RimefallDesigns.HUNTERS`), the Frostfolk, Rimefall's villagers (`boss/frostfolk/`: `Frostfolk`, `FolkRole`, `FolkAnims`, `FolkEvents`, every number in `FolkTuning`, `client/`; their eleven entity types `dross:frostfolk_<calling>` and their three spawn eggs (`FrostfolkSpawnEggItem`: warrior, worker, elder), their voices; the model `tools/rimefall/rimemobs/frostfolk.py`, the preview `tools/huntsman/folk_preview.py`; never called hunters), his trophy candidates (`tools/rimefall/hunt_trophies.py`) and his trophies (`boss/huntsman/trophy/`: the `dross:huntsman_trophy` block, block entity and item, `client/` renderers and layer, the generated `HuntsmanTrophyModels`; made by `tools/huntsman/trophies.py`, previews `boss-previews/rimefall/huntsman/trophies/`) and their drop, the igloo templates and decorations (`HunterIglooDesigns`, `HunterIgloos`, `data/dross/structures/hunter_igloo/`, `hunter_decor/`; `tools/huntsman/igloos.py`, `igloo_designs/`), Rimefall's crops (`HunterCrops`, `HardyCropBlock`, `RimeberryBushBlock`: Frostroots, Snow Lichen, the two-block Rimeberry Bush, the Frostroot Crate and the Rimeberry Basket in `registry/ModBlocks`/`ModItems`; textures by `tools/huntsman/crops.py`), the villages' fires (`boss/huntsman/village/VillageFireBlock`: `dross:village_fire`, `village_soul_fire`), `boss/client/PartLayer` (a GeckoLib pass drawn only for the parts that show in it), the Moonsilver Spear and the Planted Moonsilver Spear (`boss/huntsman/spear/`), the mounted skulls and who drops them (`boss/huntsman/skull/`), the Python generators `tools/huntsman/` and the previews `boss-previews/rimefall/huntsman/`); the bosses' drawn
spawn eggs (`tools/eggs/`, the picks' textures and the option sheets in each boss's `spawn_eggs/` preview folder);
`BOSS_GUIDE.md` and `tools/photo_booth/` (how every new boss is made); the rules every boss follows (`boss/BossRules`, `DrossBoss`, `BossScale`, `BossRulesEvents`: the hit cap, more players, the reset); which models only the galleries show (`boss/ShowcaseOnly`, kept out of the jar); **the fire servant candidates** (The plan, step 15: `boss/fire/` (`FireCandidate`, the generated `FireDesigns`, `client/`; the fire mobs' hitboxes that follow their animations, `FireHitboxes`, `ShapedPart`, `assets/dross/hitboxes/`, made by `tools/fire/hitboxes.py`), the entity type `dross:fire_candidate` in `registry/ModEntities`, the Python generator `tools/fire/` and its previews `boss-previews/cinder_wastes/servants/`); **the Emberdactyl** (The plan, step 16: its looks, `FireDesigns.EMBERDACTYL` (`tools/fire/firekit/emberdactyl.py`, `firedesigns/eNN_*`, previews `boss-previews/cinder_wastes/emberdactyl/`), the fire mobs' skeletons and animations (`tools/fire/mobs.py`, `firemobs/`, the generated `boss/fire/FireAnims`, `geo|textures|animations/entity/firemob/`) and sounds (`tools/fire/sounds.py`, the generated `boss/fire/FireSounds`, `assets/dross/sounds/emberdactyl|emberyoung|pallbearer|hermit/`), and its volcano (`boss/emberdactyl/`: `EmberVolcano`, every number in `EmberVolcanoTuning`, the probe `EmberVolcanoProbeGameTest` and `tools/fire/volcano_preview.py`), its volcanoes in the Cinder Wastes (`VolcanoFinder` and `VolcanoSetup`, the planner's fit test; `VolcanoPlacer`, built near players; `EmberVolcanoData`; the API `EmberVolcanoes`; `/dross goto lair emberdactyl` is World site's `command/GotoVolcano`)); **the Cinder Wastes' mobs' looks** (`FireDesigns.CINDER_MOBS`, `firedesigns/mNN_*`, previews `boss-previews/cinder_wastes/mobs/`); **the hermit crab caves** (`boss/fire/cave/`: the generated `HermitCaveDesigns`, `HermitCaves`, `HermitCaveSites`, `HermitCaveStructure`, `HermitCavePiece`, `HermitCavePlacement` (`dross:hermit_cave` in `registry/ModStructures`), every number in `HermitCaveTuning`; templates `data/dross/structures/hermit_cave/`; their loot tables `data/dross/loot_tables/chests/hermit_cave.json` and `archaeology/hermit_cave.json`; made by `tools/fire/hermit_caves.py` with `tools/fire/cavekit.py` and `cavedesigns/`; previews `boss-previews/cinder_wastes/mobs/hermit_caves/`); **the Cinder Wastes' mobs in the world** (`boss/cinder/`: `CinderMob`, `Pallbearer`, `CinderHermit`, `CinderMobs` (attributes, spawn rules), `CinderMobEvents`, every number in `CinderMobTuning`, `client/`; their entity types `dross:pallbearer`, `dross:cinder_hermit`, spawn eggs and loot tables); **the Blightwood candidates** (The plan, step 17: `boss/blight/` (`BlightCandidate`, the generated `BlightDesigns`, `BlightEvents`, `client/`), the entity type `dross:blight_candidate` in `registry/ModEntities`, the Python generator `tools/blight/` and its previews `boss-previews/blightwood/servants/` and `mobs/`); **the elemental knights** (The plan, step 18: `boss/knight/` (`KnightCandidate`, the generated `KnightDesigns`, `KnightEvents`, `client/`), the entity type `dross:knight_candidate` in `registry/ModEntities`, the Python generator `tools/knights/` and its previews `boss-previews/knights/`; the real knights: `ElementalKnight`, `KnightKind`, every number in `KnightTuning`, `KnightAnchor`, `KnightFireball`, `KnightSpikes`, the generated `KnightAnims` (`tools/knights/mobs.py`, `props.py`, `geo|animations|textures/entity/knightmob/`), their ten entity types `dross:knight_<name>` and the anchor's and fireball's, their spawn eggs; their ruin candidates, every biome area's own layouts, the generated `KnightRuinDesigns`, `tools/knights/ruins.py` with its kit `ruinkit/` and the designs `ruindesigns/<element>/<area>.py`, `data/dross/structures/knight_ruin/<element>/`, previews `boss-previews/knights/ruins/`; their sounds, `tools/knights/sounds.py`, `assets/dross/sounds/knight/`, the generated `KnightSounds`; **the knight ruins in the Overworld** (`boss/knight/ruin/`: where the seed plans them, `KnightRuinSites`, `RuinAreas`, `RuinSite`, every number in `KnightRuinTuning`, their biome tags `data/dross/tags/worldgen/biome/knight_ruin/`; built with the land, `KnightRuinStructure`, `KnightRuinPiece`, `KnightRuinPlacement` (`dross:knight_ruin` in `registry/ModStructures`; its JSON written by `tools/terrain/worldgen.py`); the trees that grew into one felled once, `KnightRuinTidy`; its knights, `KnightRuinKeeper`, `KnightRuinData`; the quest's signal and API, `KnightRuinClearedEvent`, `KnightRuins`; `tools/knights/ruin_map.py` and `boss-previews/knights/ruins/placement/`); **the knight ruins in the Nether** (PRE_DROSS_PLAN.md, stage T3: `boss/knight/ruin/` `NetherRuinSites` (where, from the seed), `NetherRuinStructure`, `NetherRuinPiece`, `NetherRuinPlacement` (`dross:nether_knight_ruin` in `registry/ModStructures`; its JSON written by `tools/terrain/worldgen.py`), `NetherRuinTidy`, `NetherRuinKeeper`, the Nether areas' biome tags `data/dross/tags/worldgen/biome/knight_ruin/<nether_wastes|crimson_forest|soul_sand_valley|warped_forest|basalt_deltas>.json`, its numbers in `KnightRuinTuning`'s Nether section, the probe `NetherRuinProbeGameTest`); **the Silverwood Giant** (The plan, step 19, November 9, 2026: `boss/giant/` (`SilverwoodGiant`, `GiantBoulder`, `SilverwoodGiants` (its attributes and spawn rules), the generated `GiantMoments`, every number in `GiantTuning`, `client/`), its entity types `dross:silverwood_giant` and `dross:giant_boulder` in `registry/ModEntities`, its spawn egg, its sounds (`assets/dross/sounds/silverwood_giant/`); the Python generator `tools/forest_giant/` (`build.py` the looks, `mobs.py` the animations, `sounds.py`) and its previews `boss-previews/silverwood/mobs/forest_giant/`); **the locked bosses** (step 19: `boss/BossLocks`, `DrossBoss.lockedAs`, and the arena wards, `boss/BossWards` with `boss/lair/LairWard`, `boss/ratking/lair/RatCaveWard` and `boss/emberdactyl/CraterWard`; the protected homes, `boss/BossGrounds`); **the trickster candidates** (step 20, November 26, 2026: `boss/trickster/` (`TricksterCandidate`, the generated `TricksterDesigns`, `TricksterEvents`, `client/`), the entity type `dross:trickster_candidate` in `registry/ModEntities`, the Python generator `tools/trickster/` and its previews `boss-previews/blightwood/trickster/`) |
| Testing | `mod-tester` | Nothing. Builds, runs and reads logs only; never edits feature code |

Client-only code (renderers, particle providers, book screens) goes in a `client` subpackage of the area, for example `com.reg21meme.dross.villager.client`.

## The plan
The full design, including the **early-game quest** from `EARLY_GAME_PLAN.md`, which replaces the old test quest (nether star for a compass, netherite ingot lights the bare frame at 0,0, arrival next to an auto-built return portal).
- **[built]** means it's in the game now.
- **[to build]** means it's planned but not in the game yet. Step 14 (Rimefall's animals and the Huntsman's fight) is [to build]. Before it: the Cinder Colossus fight (step 8), the Rat King (step 9: Gnawrick 1C, his rats, sounds, fight and trophies) and the Rage Wand (step 10) are built and the user has tested them in-game; new work goes here first.

The Dross is a **mid-to-late game** place: players reach it after proving they survived dangerous places, not after beating every boss. It should work well alongside other mods. The only way in is the castle portal and the only way out is the hub, so the Dross stays dangerous.

### The look: electric blue [built]
- The Dross's color is **electric blue** (deep cobalt / electric blue, clearly different from vanilla's cyan soul fire). It replaced the old orange everywhere: portal texture, portal particles, screen swirl, frame, the trader's teleport particles and glow, the spawn egg spots, the risen undead's puffs and wisps, and the arrival title.
- Every color is a labeled constant in `DrossColors`. The palette is main `0x2E6BFF`, deep cobalt `0x0B2A9E` and highlight `0x7FA8FF`, kept in a shared "Palette" section of `DrossColors`. Each area points its own constants at it.
- A glow given through a scoreboard team can only use a chat color (`ChatFormatting.BLUE` is the closest); nothing uses one now. The trader's glow uses the exact RGB.
- **Not recolored:** the Admin Sword texture (parked for removal) and the soul tooltip text (stays gold).

### Every boss: the rules [built November 7, 2026, not yet tested in-game]
The user's boss buff (planned October 28, revised November 6, built November 7 at the user's "implement the health
changes and the multiplier and the hit cap and the resets, no armour piercing"; the user had soloed the Colossus in
Protection IV netherite with Sharpness V: "the bosses should be strong and difficult"). Boss area: `boss/BossRules`
(every number), `boss/DrossBoss` (what a boss implements), `boss/BossScale` (each boss's bonus and reset clock, saved
with it), `boss/BossRulesEvents` (Forge's `LivingHurtEvent` and `LivingDamageEvent`). The bosses: the Cinder Colossus,
the Rat King, the Huntsman and his Alpha Moose, the Emberdactyl and its young (not their showcase ones).
- **Health** (the user's numbers, November 6): the Cinder Colossus 375 (from 300), its stages at 75% and 40% (from 70%
  and 35%: Shell 375-281, Cracking 281-150, Lava Core 150-0); the Rat King 250 (from 200), still three burrows a phase,
  now an eighth of his health apart (about 219, 188, 156, the Rage at 125, then 94, 63, 31); the Wild Hunt 275 (from
  250), the Huntsman 175 and the Alpha Moose 200 after the split (from 150 each); the Emberdactyl 400 and its young 175
  (as they were).
- **The Rat King's poison staff** (the user: "his staff does natural poison damage per hit ... 3 to 4 hearts"): his sweep
  and his spear charge's jab give Poison II for 4 s, 5 s in the Rage (`RatKingTuning.STAFF_POISON_*`).
- **The hit cap**: one hit takes at most a fifteenth of a boss's full health (`HIT_CAP_SHARE`; the Wild Hunt's against
  its shared bar), after its armour (`LivingDamageEvent`, lowest priority). `/kill`, the void (anything that bypasses
  invulnerability) and the Admin Sword aren't capped (`BossRules.uncapped`; the user: "make sure that admin sword ignores
  the cap").
- **More players** (the user: "each boss gains 50% health ... 20% damage"; "the health portion of the health remaining
  will increase ... the health never goes back down"): every `COUNT_EVERY` (10) ticks a boss counts the players in its
  fight (alive, not creative or spectator) within its boss bar's range; every extra one (beyond the first) adds 50% of
  its health (`HEALTH_PER_PLAYER`, a `MAX_HEALTH` modifier, its share of its bar kept) and 20% to its blows and shots
  (`DAMAGE_PER_PLAYER`, `LivingHurtEvent`: whatever names it as the attacker). It only goes up until a reset. The
  Huntsman and his moose share theirs (and the Wild Hunt's bar grows with it); the Rat King's burrow checkpoints follow
  his health.
- **Resets** (the user: "yeah, I like them going back after 3 minutes"): with no player (but a spectator) within 64 blocks
  (`RESET_RANGE`) and no foe it's fighting that near for 3 minutes of game time (`RESET_TICKS`; the clock counts while
  its land isn't loaded), it drops its bonus and goes back to full health and resting: the Colossus dormant in its Shell
  (its minions crumble; it roars at its first hit again), the Rat King asleep where he is (his rats crumble, his red
  eyes go), the Emberdactyl calm (its half-health rage gone) and back to its perch or over its home (one from a spawn
  egg stays ready to fight), the Huntsman's pair by their own break-off (`HuntFight.reset`, the same 3 minutes and 64
  blocks), which now drops the bonus too. Not in the middle of a stage change, a burrow, the wake-up or the Rage, or
  while the Emberdactyl carries someone: it waits for the end.
- **Locked at home** (November 9, 2026, step 19): a boss at home (the Colossus of a lair, the Rat King of a rat cave,
  the Huntsman's pair of a village, the Emberdactyl and its young of a world volcano) treats a player whose Blind Oracle
  quest hasn't reached it as nobody: such a player doesn't count for its more-players bonus and doesn't keep it from
  its reset (`BossRules.playersNear`, `anyoneNear`, through `boss/BossLocks`). Spawn-egg, summoned, test-arena and
  showcase bosses are never locked.
- **Armour-piercing hits**: talked over, left out for now (the user wants to test the rest first).
- Headless test `boss/BossRulesGameTest` (its own batches): a hit of 1000 on the Colossus takes a fifteenth of its
  health, the Admin Sword's isn't capped (it goes to the Shell's end), `/kill` kills; with two players near, the Rat King's
  health and blows grow, his share kept, his staff gives Poison II for 4 s; everyone gone and the clock wound on 3
  minutes, he's asleep at full health with no bonus. The boss tests that hit with one huge blow set the health just
  over the line first.

### Steps
1. **Dross dimension** (`dross:dross`) [built]: real terrain (below), permanent night (`fixed_time` 18000), normal hostile mob spawn rates.
   - Zombies spawn in full netherite armor + netherite sword. Skeletons spawn in full netherite armor and keep their bows. Nothing is enchanted (including the bow). None of this gear drops on death.
   - Slimes, creepers and spiders are removed from the spawn list. **The Cinder Wastes** have their own list: only their own mobs, the Colossus's stone and lava golems (step 8), the Cinder Hermit and the Pallbearer (step 16). **Blightwood** has no zombies, skeletons or endermen either: only rats and witches (step 11). **Rimefall** has its own list too: only its animals, moose and Pond Skaters, and its few Rimehorn herds placed with the land (step 14). **The Silverwood Forest** (November 9, 2026, step 19): no zombies, zombie villagers or skeletons any more; its monsters are the **Silverwood Giant** (weight 40, always alone, kept apart by its own spawn rules), the endermen (10) and the odd witch (5) (`worldgen.py`, `SILVERWOOD_GIANT_WEIGHT`). Then (November 18, 2026, the user: "remove witches and like Minecraft regular mobs and cows and stuff from the Silverwood forests") **only the Dross's own mobs**, like Rimefall (`SPAWN_OVERRIDES["silverwood_forest"]`): the Silverwood Giant alone among its monsters (no endermen or witches), the lone moose its only animal, as rare as before (`SILVERWOOD_MOOSE_CHANCE`, 0.1 x 2 / 48), no sheep, pigs, chickens, cows, horses, donkeys or bats. **Then (November 19, the user: "I don't see any mooses or
giants at all in the forests")**: a probe (`boss/giant/GiantSpawnProbeGameTest`, its own GameTest namespace
`dross_spawn_probe`: a survival player in the forest, spawning on, 10 minutes) found no moose could spawn at any of 3,000
spots (Minecraft's own rule for an animal wants daylight, and the Dross is always night: `Moose.checkSpawnRules` now
leaves it to `RimefallAnimals.checkMooseSpawn`) and only one giant within 128 blocks (kept 96 apart). Now giants keep
62.5 apart (64 until the user's "increase 5%" the same day), never while 4 stand within 128 blocks, and 96 off the hub (`GiantTuning.SPAWN_SPACING`, `SPAWN_AREA_CAP`,
`SPAWN_AREA`, `HUB_CLEARANCE`); a moose never spawns by itself within 98 blocks of another in the Silverwood Forest, 70
elsewhere (the user's numbers the same day; 128 and 80 before) (`RimefallMobTuning.MOOSE_SPAWN_SPACING_SILVERWOOD`, `MOOSE_SPAWN_SPACING`: moose never despawn, and at 40 the
game filled the land round the hub to its animal limit, 9 within 128 blocks in two minutes). Measured in the game (a
temporary camera script, November 19): 4 minutes flying at 170, 150, 40 gave 5 giants and 6 moose (calves too) within
128 blocks. Headless test `RimefallAnimalsGameTest.mooseSpawnRules`. So the netherite zombies and skeletons now spawn only in **the Gravecrags**. The spawn lists are data read as a world loads, so older worlds' Silverwood Forest loses its zombies and skeletons too. **The Plague Crow** (November 29, 2026, step 20; `boss/trickster/PlagueCrowSpawns`) also spawns by itself in **Blightwood, the Silverwood Forest and the Cinder Wastes** (only those), in groups of 1-3, weights 16, 4 and 5 on top of their own mobs (about 1 monster spawn in 16, 11 and 20; the user, November 30, 2026)' shares (`worldgen.py`'s `PLAGUE_CROW_*`; no spawn cost in the Cinder Wastes), in any light, on the ground or on leaves, never in the hub's safe zone and never while 4 wild crows are within 64 blocks (`TricksterTuning.WILD_CROW_SPAWN_CAP`); the Silverwood Forest's lower monster limit doesn't count it.
   - **A lower monster limit in Silverwood Forest and the Gravecrags** [built November 5, 2026, tested in-game by the user November 6] (the user, after playing 0.3.0: the netherite zombies and skeletons "like they are invading dimensions", "a 75% nerf ... specifically limit Silverwood Forest and the Gravecrags for now, as we will return that number once we get actual mobs for them"; `dimension/DrossMonsterLimit`): a monster spawns naturally in those two biomes only while fewer than 18 monsters (a quarter of vanilla's 70) are within 128 blocks of the spot; the other biomes keep the normal limit. (Skipping 3 in 4 of their spawns was talked over and dropped: it only slows the limit filling up.) Since November 9, 2026 Silverwood's monsters are the Silverwood Giants, endermen and witches (step 19); the limit still counts them.
   - Players see the dimension named **"The Dross"** (lang key `dimension.dross.dross`).
   - **Terrain** [built] (Terrain v1, October 2026; design `tools/terrain/TERRAIN_DESIGN.md`, tuning guide `tools/terrain/README.md`, report `TERRAIN_REPORT.md`): Minecraft's noise generator, set up in data files written by `tools/terrain/worldgen.py` (every tuning number a labeled constant). A 2D height field: no caves, overhangs or floating land (the only underground spaces are Blightwood's sewers, step 11). Rolling hills, cliff steps (9 and 18) and knolls in rocky areas, Cinder mesas, and the Gravecrags' snow-capped ridged peaks (about y 230-260). Five biomes, regions about 600-670 blocks across: **Silverwood Forest** (about 42%, always round the hub), **Cinder Wastes**, **Blightwood**, **Rimefall** and **The Gravecrags** (never within about 750 blocks of the hub). (There was a sixth, the **Nether Scar**, until October 17, 2026: the user had it removed. Its land went to the biomes round it without moving any other border, and its four blocks, Scarred Netherrack, Scar Roots, Soulwick and Scar Vent, are kept as building blocks that no longer generate.) Each biome has its own ground cover, features (trees, plants, ponds, lava pools, giant mushrooms, dead trees, lichen, boulders), fog/sky/water colours, particles and sounds; ores (coal, gold nuggets, Moonsilver, Stormite) lie under every biome. New worlds only: the old flat `dross_flats` biome was removed (October 17 cleanup).
   - **Blocks** [built]: 38 terrain blocks and 3 materials (listed in "Terrain v1" below), plus the sewers' Sewer Sludge and Blight Vent (step 11).
   - **Sky, fog and light** [built] (`dimension/client/`): night fog in each biome's colour, a blue glow over the night sky, a slight blue tint on sky light, no clouds, thicker fog in Blightwood; every part switchable and self-disabling on error.
   - [built] The hub at Dross 0,0 is a safe zone (step 5).

2. **Dross portal**
   - **Frame** [built]: a custom block, `dross:dross_portal_frame`, which **can't be crafted or mined** (no recipe, no drops, unbreakable, blast-proof). For testing, it has a block item that is only available in the creative **"Dross"** tab (or `/give`); it still has no recipe, drops nothing and can't be broken in survival. Flint and steel can't light it, and normal obsidian frames stay normal purple nether portals.
   - **Frame look** [built]: an **original** texture (dark stone with electric blue cracks), no longer based on Mojang's obsidian.
   - **"The Dross is leaking out"** [built]: frame blocks give off drifting electric blue particles and a low ambient sound. This applies to every frame, including the unlit castle frame.
   - **Lighting** [built]: throwing the **Portal Orb** (step 7; the Rift Key until November 24, 2026) into the empty middle of a valid frame (along X or Z) **uses up the orb** (glass shattering) and lights the portal. Lighting the Fallen Cathedral's own frame is saved for the whole world (`TraderProgress.portalLit`: the trader stops offering new orbs).
     - If that frame is already lit, the orb isn't used: it pops back out, with a portal cooldown so it doesn't drift into the Dross.
     - A netherite ingot no longer lights anything.
   - **No portals inside the Dross** [built]: the Portal Orb does nothing there, and lighting a nether portal (flint and steel or fire on obsidian) is blocked there. Otherwise a nether portal would be a second way out.
   - **Portal look** [built]: Minecraft's nether portal texture copied and recolored **electric blue** (still a recolor, see Parked), blue particles, and a blue in-portal screen swirl.
   - **Stays open**: once lit, the castle portal stays open permanently, for everyone.
   - **Travel** [built]:
     - Every Dross portal outside the Dross leads to the **hub at Dross 0,0** (step 5).
     - The hub's exit portal always leads to the **castle portal** (`PortalSite`), wherever the player came in, loading its land first (`PortalSite.loadAround`); in a world with no site (step 3), near the world spawn.
     - No more auto-built return portals, and no saved return-portal lookup.
     - All entities can travel. Never place an entity inside blocks or above a void drop.

3. **The castle (portal site)**
   - **The castle** [built]: one per world, the **Fallen Cathedral** (shrine design No. 1, the user's pick), at the site location (see **Location**). The frame is unlit and fully unbreakable.
     - **Made with the land** (November 4, 2026; the structure `dross:portal_site`: `world/PortalSiteStructure`, `PortalSitePiece`, `PortalSitePlacement`, the cathedral's arithmetic `world/PortalCathedral`; its JSON and structure set written by `tools/terrain/worldgen.py`): a world-generation structure, built chunk by chunk the first time its chunks are generated, like a village. Nothing is built at world start. Its 3x5 frame opening (along X) sits on the site column, front facing south. Its 61x87 footprint is fitted into the (already fairly flat) ground:
       - Minecraft's own terrain adaptation (`beard_thin`, as for its village houses) draws the land to the cathedral's floor; then each chunk levels its part of the footprint exactly (boulders, water and plants over it cleared; dips and caves just under it filled, at most 8 down, a ravine at most 24), walls in any water or lava beside a cut, and places its part of the template (cut to the chunk);
       - **staircase blend** [built]: around the footprint, a column d blocks out is kept within d of the ground level, out to 16 blocks, so the ground steps at most 1 block at a time back to the land; new ground keeps each column's own top block and soil (grass, podzol, sand over sandstone, snow);
       - **trees** [built] (`world/SiteTidy`): Minecraft grows its trees after the structures, so once per world, when the footprint and 3 chunks round it are loaded (it never loads one itself), every tree, huge mushroom and ice spike touching the footprint is felled, whole (`world/shrine/TreeFelling` on an `Area`; logs, leaves, vines, bee nests; leaves no remaining log holds up go too), the cathedral's own beams kept, a step a server tick (at most about 40 ms each); then its own blocks the world's decoration changed are put back (November 5, 2026: a full test run's cathedral, on the last rung in a bamboo jungle, had about 220 of its ground blocks turned to podzol, slabs to bamboo and a block to dirt under a giant tree's trunk; any template block that is now soil, bamboo or, for its plants, air; and a felled trunk's dirt left above the ground, the block Minecraft's trees turn to dirt under each trunk column, a 2 x 2 dark oak's lower corners on a slope in the air or on the grass, goes with its trunk: `TreeFelling.Felling.isTrunkDirt`, for the chapel's felling too), then the frame's opening is cleared and the leak applied. Saved as done in `PortalSiteData`; if the server stops half way, the rest is done at once.
     - (Until November 4, 2026 it was built after the search below, a step a tick on the server thread (`PortalSiteBuilder`, `PortalSitePlacer`), with the user's own `portal_castle.nbt` template used instead if it existed and the small placeholder ruined shrine (`PortalShrine`) if the cathedral failed. Both fallbacks are gone: a missing template is an error in the log. `ShrineDesign.startFitted`/`buildFitted` and `GroundFit.Fitting` stay, used only by their tests.)
   - **Location** [built] (`world/SiteFinder`, `SiteRules`, `SiteSpot`, `SiteVillages`; all rules are labeled constants in `SiteRules`; November 4, 2026): worked out from the world's seed alone, on a background thread as the world loads (about a second; nothing loaded or generated), the same on every thread; anything that asks before it's done waits for it.
     - The seed picks a direction and a distance of **3,500–4,500 blocks** (the user's change of November 4, 2026; 4,000-5,000 before) from the spawn point (the climate sampler's, where Minecraft starts looking for the world spawn: the real spawn is within about 100 blocks of it). From there the nearest good spot on a grid going outwards, read from the generator's own noise: in the preferred biomes (`#dross:portal_site_preferred`: forests, dark forest, taigas, snowy plains and taiga, ice spikes, grove) over the footprint, nothing forbidden (ocean, river, beach, swamp) just round it, dry land in a height band round sea level (no mountains, no deep sea), varying by **5 blocks or less**, and no possible village or pillager outpost start nearby. Its ground level: the median of the land's heights over the footprint.
     - If nothing passes, the rules relax step by step with a WARN (variation 8 → 2,048 blocks round the seed's spot → any dry-land biome, `#dross:portal_site_allowed` → any land at variation 12, 3,000-5,000 from spawn → the flattest dry spot looked at), so a world always gets a site. Over 16 test seeds (at 4,000-5,000 blocks) 13 found a forest, taiga or snowy spot, in 0.8 s on average (the probe `world/PortalSiteProbeGameTest`, its own GameTest namespace `dross_site_probe`).
     - **No site** (`PortalSite.isPlaced` false) in a superflat world (its list of structures leaves it out) or one made with **Generate Structures off** (no structures at all, like vanilla's strongholds; a WARN at server start from `villager/RiftChapelEvents`). There the hub's exit portal lands you near the world spawn.
     - (Until November 4, 2026: a background search over about 1.4 million spots 3,000–10,000 blocks out, then the best spot checked by loading its chunks; two players' modded worlds froze on it.)
     - **Location in chat** [removed November 24, 2026] (PRE_DROSS_PLAN.md): nothing tells a joining player where the site is any more (until then `world/SiteAnnouncer`, "Dross portal site is at X, Y, Z"); the Dross Trader tells them, rounded to 100, once he's made them a Portal Orb (step 7). `world/PortalSiteGameTest` checks nobody is told on joining and that the trader's rounded spot is the frame's.
   - **`PortalSite` API is axis-aware** [built]: `getFramePos` (bottom corner), `getFrameAxis`, `getOpeningCenter` (middle block of the opening's bottom row) and `getOpeningWidth`, all arithmetic on the seed's spot (the same before and after its chunks exist; none loads a chunk). `PortalSite.loadAround` loads the frame's chunks (the first time, generated: the cathedral with them) with vanilla's portal ticket, as a nether portal trip does. The trader's directions (`quest/trader/TraderProgress.cathedral`), `/dross goto cathedral` and the hub's exit portal use them.
   - **Leaking** [built] (`world/SiteLeak`): once, by the tidy-up, within about 16 blocks:
     - flowers and grass become dead bushes or are removed,
     - some grass blocks become coarse dirt,
     - stone bricks become cracked stone bricks.

     The particles and sound come from the frame blocks (step 2).
   - **The siege** [built November 24, 2026, not yet tested in-game] (PRE_DROSS_PLAN.md, stage T2; the user: "a lot of knights around the area, and there's some spell protecting it ... you have to defeat all 5 to enter the cathedral", "make it down for everyone in the world"; `world/CathedralSiege`, `CathedralWard`, `CathedralSiegeData` (`data/dross_cathedral_siege.dat`); every number a labeled constant at their tops):
     - **Its five knights**: once per world, when a player (not a spectator) is within 160 blocks of the footprint, its land is loaded and its tidy-up done (it never loads a chunk), five elemental knights (step 18) come round it: five different kinds of the ten (so never more than two of an element), from the world's seed (`CathedralSiege.plan`). Their directions from its middle are evenly spread from a seeded start (each turned up to 10 degrees); each one's spot about 12 blocks past the footprint's edge on solid dry ground with room for it (else up to 30 out and 32 degrees round), at least 24 blocks from the others, picked once when all its ground is loaded, and saved. Each keeps near its spot with the ruins' guard behaviour (`ElementalKnight.guard`, its id `dross:cathedral_siege#<generation>`). Never despawn; not on Peaceful; one that leaves without dying comes back, a dead one never does; an old copy that loads after a new one came (or after a reset) is refused. Each death tells the players within 64 blocks of the cathedral "The cathedral's knights fallen: n / 5" over the hotbar.
     - **Its barrier** (`CathedralWard`, like the bosses' arena wards, `boss/BossWards`): while the siege holds, the footprint from 16 blocks under its lowest layer to 64 over its top; a player in survival or adventure who walks in is pushed back out through the nearest side, one deeper than 4 blocks sent back to their last spot outside within 64 blocks (else 6 blocks in front of its great door), a flash of the land wards' runes and a chime, now and then a line over the hotbar (`dross.siege.barrier`); its look the locked lands' curtain (`ward_streak`, `ward_rune`) along the edge within 28 blocks of such a player, sent from the server to them only. Creative and spectator players pass and see none; the knights walk through freely.
     - **The fall**: when the last knight dies it's broken, for good and for everyone in the world (saved). Every player within 64 blocks of the footprint and the player credited with that kill see the stretch of curtain nearest them crack and shatter (the land barriers' fall, `LandFallMessage`'s straight stretch, `LandWardFall`), are told so (`dross.siege.broken`) and get **"Siege Broken"** (`dross:siege_broken`, a regular advancement since the user's "just the regular one" of November 25, under "The Portal Orb" beside "Enter the Dross": not in the chain, so a player who comes after someone else broke it has no gap; never for `/kill`; `/dross quest reset` leaves it).
     - **Its frame** refuses the Portal Orb while it holds (`CathedralSiege.refusesOrb`, called by the portal area's `DrossPortalActivation`): the orb pops back out unused, runes flare across the opening, and its thrower is told "A spell holds this frame shut while its knights stand."
     - **Test tools** (`command/SiegeCommands`): `/dross siege status` (its state and each knight's), `reset` (it holds again: its knights about go, and come back, their spots picked again; "Siege Broken" taken from you), `break` (broken at once, no advancement). Like the knight ruins' keeper, the keeper and the barrier stand down only on the GameTest server; `world/CathedralSiegeGameTest` (three tests, each its own batch) drives them: the plan over 300 seeds, the ward pushing a survival player out but not a creative one, the five knights the seed's on their spots, four killed and still holding, the fifth killed by a player 70 blocks off: broken and saved, "Siege Broken" for him and a player near but not one far, the orb refused before and lighting the frame after (then the frame and the world's lit flag put back), and the commands.
   - **`/dross goto cathedral`**: loads the frame's chunks (`PortalSite.loadAround`; the first time, generated: the cathedral with them), then teleports the player in front of the frame, facing it (axis-aware). In a world with no site it fails and says so. `world/PortalSiteGameTest` checks the spot, the cathedral made with the land, the join message and this command headlessly.
   - **Grand shrine designs** [built]: 10 big ruined landmarks were made as candidates to replace the small placeholder shrine; two are kept. Each has one unlit 5x7 frame (opening 3x5) at its heart and the Dross leaking out around it: glowing blue cracks (blue glass over sea lanterns, lapis), dead ground and plants, broken frame shards that leak dust.
     - The two kept: 1 Fallen Cathedral (61 wide, 87 deep, 55 tall) and 2 Shattered Spire (75 wide, 73 deep, 61 tall).
     - Each is a structure template (`data/dross/structures/shrine/<id>.nbt`) made by `tools/shrines/` (Python; see its README). Its front faces south and its ground is layer 2, two layers reach underground. Change a design in Python, then re-run the generator and `gen_java.py`.
     - **The user picked No. 1, the Fallen Cathedral, for the Overworld portal site (above) and No. 2, the Shattered Spire, for the hub in the Dross (step 5).** The other eight (3 Sunken Temple, 4 The Colosseum, 5 Overgrown Keep, 6 Fallen Colossus, 7 Monolith Ring, 8 Dead World Tree, 9 Riven Ziggurat, 10 Old Observatory), their templates and previews, and their showcase (`/dross showcase portal_shrines`) were removed (October 17, 2026).

4. **Dross trader** (villager) [built]: **one per world**, living in his own **hut, a Rift Chapel at the edge of a village** the seed picks (the user, November 4, 2026: "only 1 trader, and I still want him to be in villages ... once a trader spawns in a random village it is impossible for him to spawn back in again that same village"). He wears skin 2, **The Archivist** [built] (see "Skins" below). He can be hurt and knocked back but **can never die**, because the world's trader comes only once, with his chapel's land: at half health or less he teleports home and fully heals.
   - **Where: the trader's village** (`villager/TraderVillages`, `RiftChapels`, `RiftChapelPlacement`, `RiftChapelStructure`, `RiftChapelPiece`, `RiftChapelPathPiece`; the structure `dross:rift_chapel`, its JSON, structure set and biome tag written by `tools/terrain/worldgen.py`, `RIFT_CHAPEL_*`; every number in `TraderVillages`): worked out from the seed alone, once, on a background thread as the world loads (nothing generated or loaded for it; usually 1-2 s, about a second of it laying out one village); world generation then starts the chapel only in its own chunk, so a world gets exactly one, made with the village's land the first time its chunks are generated. Nothing of the trader happens at world start.
     - **Which village**: the possible villages within 3,000 blocks of the spawn point (the climate sampler's, like the cathedral's; each village set's grid cell, its placement rules and biomes looked at quickly, `possibleVillages`), nearest first; the seed shuffles the 5 nearest (`NEAREST`) and tries them in that order, then the rest nearest first. Each one tried is laid out exactly as world generation will make it (its set's weighted choice of village type, the type's biome rule, the whole jigsaw of streets and houses: checked in the tests, piece for piece the same as the village the land gets; modded villages too, if they're tagged `#minecraft:village`), and the first that is a village with room at its edge is his. A chunk that can't hold the chapel (far from every possible village and too near the spawn point for a chapel on its own) is answered at once while the plan is worked out, so the spawn area waits for it only when a possible village is near the spawn.
     - **Where at the village** (`spotIn`): along 16 lines out of the village's middle, the first spots where the chapel and its 6-block ring keep 2 more blocks clear of every piece of the village (houses, streets, lamps, farms...), its door facing the village (or the nearest street); a 3-wide path from its door straight out at least 2 blocks, then round one corner to the nearest street, at most 28 blocks and through no house; the best few by a quick look at the land read properly (dry, no sea, river or beach, varying by at most 6 blocks, `RiftChapels.MAX_RELIEF`, its floor at the median; the path's ground dry and gentle); the best of those by unevenness, path length and gap to the houses.
     - **The path** (`RiftChapelPathPiece`): laid with the land right after the chapel, following the ground (no terrain shaping): the village's street block (smooth sandstone at a desert village, else dirt paths) over grass, dirt, sand, gravel or snow, a plank over water, a plant or snow on it cleared.
     - **No village with room** within 3,000 blocks (a world of oceans, a modpack without villages): the chapel stands on its own on the nearest land that fits (`RiftChapels.fit`: biomes in `#dross:has_structure/rift_chapel`, dry land varying by at most 6) at least 384 blocks from the spawn point, kept 6 chunks off any possible village (a WARN in the log; the old "emergency chapel"), and the letter words it so.
     - **On the land**: Minecraft's `beard_thin` draws the land to its floor, the gaps under every footprint column are filled, and a 6-block ring round it steps back to the land (a column d blocks out within d of the floor, at most 8 changed), each column keeping its own top block and soil; water or lava right beside it is sealed. In the chunk that holds his spot in the aisle the trader is put in, facing the door, persistent, his home his spot, his chapel's footprint saved on him as `HutBox` and his village as `TraderVillage` (a chunk is generated once, so the chapel gets one trader).
     - **Once a village** (`villager/TraderVillageData`, `data/dross_trader_village.dat`): every village that has had the trader is remembered for good, and so is the world's trader. On his first tick a chapel's trader is checked: the world's own trader (coming back with his land) stays; the first one ever stays if his village never had one; any other (from a village that already had its trader, or while the world has its trader) is removed at once, with a WARN. Normally nothing is ever turned away (world generation makes a chunk once); it stops a second trader if a chapel's land is ever made again or a mod change ever moves the chapel. If the world's trader dies (only `/kill` can), it has none, and never again at a village that already had him. Spawn-egg and `/summon` traders aren't counted.
     - **Trees** (`villager/RiftChapelTidy`): once, when the land round his chapel is loaded, its trader fells every tree, huge mushroom and ice spike that grew into it, whole (world-builder's `TreeFelling`), and puts back any of the chapel's own blocks they took (saved on him as `ChapelTidied`).
     - **Where it is** (`RiftChapels.home`): known from the seed from the start, any thread. `RiftChapels.available` is false with **Generate Structures off** (a WARN at server start, `villager/RiftChapelEvents`) or in a superflat world: no chapel, and no trader but spawn-egg ones.
     - (Until November 4, 2026 the trader's chapel was built after a new world started, at the edge of the nearest village with room (`TraderSpawner`, `VillageSearchPlan`, `TraderSpawnData`: 5 villages generated at once in the background, out to 5,000 blocks), with a 3-wide path to its nearest street, or an emergency chapel near spawn if none had room; that search froze two players' modded worlds. For a few hours on November 4 there were many chapels instead, a rare structure of their own in the countryside, each with its trader; the user wanted one trader in a village back.)
   - **Hut: the Rift Chapel** (`villager/hut/RiftChapel`, the user's pick; `TraderHut.DESIGN`; the other nine candidate designs were removed on October 17, 2026), 9 wide x 13 deep x 18 tall. A small stone chapel: deepslate base, stone brick walls with lapis blocks here and there, buttresses, tall blue windows, a steep deepslate-tile roof, a blue rose window over the dark oak door, an open belfry with a soul lantern, and a spire topped with an end rod and a copper lightning rod. Inside: pews, blue banners, soul lanterns on chains, and behind the altar a broken piece of a real Dross portal frame (unbreakable, leaks blue dust and hums; it's incomplete, so it can't be lit). He stands in the aisle. The design is drawn chunk by chunk (`villager/hut/HutCanvas`, `HutDesign.build` with a clip box), every chunk agreeing on the panes' and stairs' shapes whichever is made first.
     - The lightning rod draws natural lightning within 128 blocks to the spire (harmless).
   - **Behavior:** he wanders within 50 blocks of his hut (X and Z) and opens his door. If he's more than 50 blocks out, falls more than 4 blocks, or is more than 3 blocks below the surface (not counting his hut, whose footprint is saved on him as `HutBox`, or village buildings), he teleports to his spot in the hut (the chapel's aisle) with the enderman sound and enderman-style particles (the portal's electric blue particles). If he's riding a boat, minecart or anything else, he gets off first (the vehicle stays where it was) and anything riding him is thrown off. He can't use portals.
   - **Glow (finding aid):** while any player is within his 50-block area, he glows electric blue with an outline visible through walls.
   - **Quest and dialogue:** see step 7 (the quest area's `quest/trader/`; over his head floats each player's marker for his quest, like the Blind Oracle's).
   - **Shop:**
     - The old test trades (nether star → compass, the Admin Sword, Necromancy I–IV) are gone.
     - Since November 23, 2026 (Necromancy and Deathforged removed, step 6) his shop sells only the Dross Guide Book (below).
     - The offers are the same for everyone, but the trading screen only opens for players he has made a Portal Orb, after his line, and only when he has something for them (an empty screen never opens).
     - **Dross Guide Book**: for players who have the "Enter the Dross" advancement, he also sells the Dross Guide Book for 3 books (no emeralds; a labeled constant). Unlimited uses, no restock, no XP. Players without that advancement don't see this offer.
   - **Spawn egg:** "Dross Trader Spawn Egg" in the creative Dross tab (electric blue spots). An egg trader treats the spot he was spawned at as his home, with the same 50-block area, glow and teleport-home rules. Having no hut footprint, he counts the 5x5 round that spot as his hut for the underground rule (`EGG_HOME_HALF` in `DrossTrader`).
   - **Test tools** (`villager/TraderCommands`): `/dross goto trader` teleports you onto the doorstep of the trader's Rift Chapel, facing its door, loading its chunks first (the first time, generated: the chapel, its trader and the village with them) with vanilla's portal ticket; in a world with no chapel it says so. `/dross trader sendhome` sends the nearest trader whose land is loaded home. His entity ID is `dross:dross_trader`; `@e` selectors only find him while his area is loaded. (`/locate structure dross:rift_chapel` can't find it: its placement isn't a grid.)
   - The old test-only join message (`TestingJoinMessage`, "[Dross test] ...") is removed.
   - **Location in chat** [removed November 24, 2026] (PRE_DROSS_PLAN.md): nothing tells a joining player where his chapel is any more (until then `villager/TraderAnnouncer`, "Dross trader's hut is at X, Y, Z", and its test `TraderAnnouncerGameTest`); the Weathered Letter does.
   - **Skins** [built]: 4 original electric blue skins on the vanilla villager model (`TraderSkins`), keeping their numbers from the ten candidates the user picked from: 1 Hooded Watcher, 2 The Archivist, 3 Ragged Seeker, 8 Blind Oracle.
     - **The Archivist** [built]: **the user picked skin 2, The Archivist, for the quest trader** (`TraderSkins.QUEST_TRADER`). Every trader wears it (the chapel's trader and spawn-egg traders alike); the renderer uses it directly, so traders carry no skin number. The vanilla villager placeholder is retired.
     - Skins 3 and 8 are worn by the hub's survivors (step 5). Kept for later (parked): skin 1 for a Dross enemy.
     - The six candidates that weren't picked (4 Rift Regent, 5 Shard Hermit, 6 Wayfarer, 7 Stargazer, 9 Rift Warden, 10 Alchemist), the skin showcase (`/dross showcase trader_skins`, with its showcase traders) and the hut showcase (`/dross showcase trader_huts`) were removed (October 17, 2026).
     - The textures are drawn by `tools/skins/draw_skins.py`, which also renders the previews in `skin-previews/` (`all_skins.png` shows all four).

5. **Arriving in the Dross** (through the portal only, not `/execute in`)
   - **The hub** [built]:
     - One per world at Dross 0,0. Its center is a constant, `DrossHub.CENTER`, in the portal area.
     - **Made with the land** (November 4, 2026; the structure `dross:dross_hub`: `portal/DrossHubStructure`, `DrossHubPiece`, `DrossHubPlacement`; its JSON, structure set and biome tag written by `tools/terrain/worldgen.py`): a world-generation structure, built chunk by chunk the first time its chunks are generated, which is when someone first enters the Dross. Nothing happens at world start. Each chunk builds only its own part: its ground, its part of the spire's and the camp's templates (cut to the chunk), the exit portal's blocks, and the survivors in the chunk that holds each one's rest spot.
     - It's the **Shattered Spire** [built] (shrine design No. 2, the user's pick): its 3x5 frame (along X) has its middle column on `DrossHub.CENTER`, the gate faces south, and the frame is lit as the **exit portal**. Its ground level comes from the seed alone (`portal/DrossHubGround`: the median of the Dross generator's own heights over the footprint, sampled every 6 blocks). Each footprint column is cut or filled to it, and a column d blocks out (to 16, `HUB_BLEND_MARGIN`) is kept within d of it, so the ground steps at most a block at a time back to the land (no snow or cave filling: the land at 0,0 is flat Silverwood). Trees, giant mushrooms and ice spikes keep 24 blocks past the footprint, plant patches and ores 8 (Dimension's `dross:not_on_hub`); the world's tidy-up step leaves the footprint alone.
     - `DrossHub.layout(server)` (and `layoutAt`) is pure arithmetic from the seed: the footprint, the exit's opening, the arrival spot, the camp and the survivors' rest spots, the same before and after the hub's chunks exist.
     - **Arriving** (`DrossHub.arrival`; `/dross goto hub` too): like a nether portal trip, the chunks of the arrival spot and the exit's frame are loaded first (the first time, generated: the hub with them; about 0.8 s, once per world, measured by a probe in `DrossHubGameTest` that only runs with `$env:DROSS_HUB_ARRIVAL_PROBE="1"`) with vanilla's portal ticket, and the exit is relit if its frame is whole but its portal has gone out. **Warmed ahead** (November 4, 2026, after the performance runs: the first arrival took a 1.3 s tick in the game): when a player steps into a Dross portal, the chunks they'll land in start being made in the background (`DrossHub.warmArrival`, and from the hub's exit `PortalSite.warmArrival`; called from `DrossPortalTravel`, a ticket that lapses after 20 s), so a survival player's trip after the portal's 4-second wait finds them made (`DrossHubGameTest.warmUpMakesTheLandingChunks`).
     - (Until November 4, 2026 it was built in the background after a new world started (`DrossHubPlacer`, `DrossHubBuilder`, `DrossHubData`), about 110 chunks held by tickets and finished on the server thread if anyone needed it early, with the user's own `dross_hub.nbt` template used instead if it existed and an 11×11 placeholder platform if the spire failed; it froze two players' modded worlds. Both fallbacks are gone: a missing template is an error in the log.)
     - With **Generate Structures off** there's no hub (nor cathedral or chapel; a WARN at server start): an arrival lands on safe ground near 0,0.
     - Players arrive inside the spire's hall, on the top step in front of the exit portal, facing the gate. If the exit frame is ever broken, they land where it was if that's safe.
     - Note: one of the spire's frame shards floats about 57 blocks above Dross 0,0, so anything that looks for "the ground" at 0,0 with a heightmap lands on it. Use `DrossHub.layout` instead.
     - **Safe zone:** no **natural** hostile mob spawning within **48 blocks** (X and Z) of the hub center. Mobs can still walk in from outside. (`dimension/DrossHubSafeZone`)
   - **The survivors** [built] (`villager/Survivor*`, entity `dross:survivor`): **the Blind Oracle** (trader skin 8, the mentor) and **the Ragged Seeker** (skin 3, the student), both "he"; never called guards. They come with the hub's land, once per world, at their rest spots in their camp (below; `villager/SurvivorSpawner.spawnWithLand`, `SurvivorGrounds.fromCamp`; since November 4, 2026 each one's UUID comes from the world's seed, so each knows his partner whichever chunk is made first). They walk together round their camp, never more than 6 blocks outside its box; exactly like the trader they can be hit but never die (at half health they heal and pop back to their spots), and hostile mobs and Necromancy risen undead ignore them. Right-click: the Ragged Seeker says his next lore line in chat (`dross.survivor.student.line.1-5`), but while that player is after one of the big bosses he jokes about it (step 19); the Blind Oracle, since November 9, 2026, gives that player his quests (step 19: his next quest line, only to that player, with this player's quest marker floating over his head), and once all of them are done talks to them as an old friend (`dross.oracle.after.1-7`; his first lore lines, `dross.survivor.mentor.line.1-5`, are for strangers). No trades.
   - **Their camp** [built: No. 3A in the hub, November 3, 2026; not yet looked at in-game] (the user's quest plan of October 28, 2026, paused for the Emberdactyl: the survivors will live in a camp at the foot of the spire's front steps instead of wandering the spire; the user wants 5 detailed camp versions when the plan resumes): three rough drafts by `tools/hub_camp/camps.py` (previews `shrine-previews/hub_camp/`): **1 The Fireside** (a silverwood lean-to by the road, open to a stone-ringed fire: the Oracle's white bed under its roof with a blue rug, candles and a blue banner; the Seeker's bedroll by the fire with his map table, chest and pack; soul lanterns on posts), **2 The Pilgrims' Tents** (a small stone plaza at the foot of the steps, the fire in its middle and the road round it; the Oracle's white tent with a blue ridge and the Seeker's patched brown one facing each other, his map table, lectern and a planted Moonsilver Spear; a lantern arch over the road), **3 Under the Fallen Stones** (beside the steps, under a slab of the spire's broken crown on four broken pillars behind a windbreak of fallen masonry: the Oracle's stone seat facing the road before a humming Dross frame shard, the Seeker among salvaged crates, a blue soul fire). **In the game** (the user, November 2: "include the hub camps as well into the showcase"): `camps.py --templates` writes each camp's template, `data/dross/structures/hub_camp/<id>.nbt`, as only what it changes on the bare spire (air included, at the spire's own size; the bare spire it rebuilds matches the game's `shrine/shattered_spire.nbt` block for block), and the generated `portal/camp/HubCampDesigns`. **`/dross showcase hub_camps`** (`command/HubCampShowcase`): the Shattered Spire three times in a row ahead of you (built as the game builds the hub's, `ShrineDesign.build`), fronts facing you, each camp's template on top at the same corner and turn, a sign on the road before each, one a tick; [go] buttons (the road in front of a camp, facing the steps; the hover gives its description) and an [overview]. The survivors aren't in it (their home is the real hub). **The user's pick** (November 2, after seeing them in the game: "no3 is the best camp"): **No. 3, Under the Fallen Stones**; not in the real hub yet. **Then five versions of it** (November 3: "more versions of No. 3"; `tools/hub_camp/fallen_stones.py`, the helpers in `campkit.py`; previews `shrine-previews/hub_camp/`, the three drafts archived in `round1/`, `camps.py --round1`), each keeping No. 3's idea (the survivors sheltering in a piece of the spire's broken crown west of the road, the Oracle on a stone seat by a humming shard of a Dross frame among his books, candles and lectern, the Seeker among his crates with his map table, smithing table and grindstone, a blue soul fire with benches and a stew pot, soul lanterns on chains and on posts by the road) and changing its shelter: **3A Under the Fallen Stones** (the draft worked up: the slab on four broken pillars behind its windbreak, grown over with Silvermoss), **3B The Leaning Slab** (a slab fallen tilted, its far end on the ground, its near end propped five high on two pillars, a third broken under it: a low cave open to the road, the Oracle under its high end, the Seeker's bed and crates crammed under the low one, the fire at its mouth), **3C The Broken Arch** (a piece of the gate's arch fallen whole facing the way in, a blue banner on top, the Oracle seated in its opening under a keystone that is a frame shard, the Seeker's silverwood lean-to against its west pier), **3D The Leaning Stones** (two slabs fallen against each other, a stone tent along the steps, its back shut with masonry, the Oracle at its back, the Seeker along its side, a pillar standing and one toppled), **3E The Ring of Pillars** (seven broken pillars round a hollow worn a block down, its back roofed by a slab on its three tallest, steps down from the road, the fire in its middle). Checked on every build besides the shrine kit's own check (`fallen_stones.check`): every bed whole, every chest free to open, candles and standing lanterns on something that holds them, hanging lanterns and chains under something they can hang from, plants on soil, carpets on something, the road free and nothing east of it (it caught a fern on blackstone in the old No. 3). The showcase builds the five (signs and buttons "No. 3A"...; `HubCampDesigns.Camp.label`). **The user's pick** (November 3: "3A is best for the camps, let's implement that one"): **3A, Under the Fallen Stones, in the real hub**; 3B-3E archived (their previews in `shrine-previews/hub_camp/round2/`, `camps.py --round2`; their code stays in `fallen_stones.py`), so the showcase builds the one spire with 3A. **In the hub** (`portal/camp/HubCamp`: where its template goes, and where the survivors live in it, `spots`): placed with the hub's land after the spire's template, each chunk its own part (`DrossHubPiece`, since November 4, 2026; before, a step of its own in the old `DrossHubBuilder`). The Blind Oracle rests on the blue runner before his seat, facing the road as his seat does; the Ragged Seeker in front of his chest by his bed, facing the fire; they walk between the fire's west and south sides (most often), his books and lectern, the Seeker's tools, the woodpile, the stones to the road and the road at the foot of the steps (`fallen_stones.py`'s `survivors`, generated into `HubCampDesigns.Camp.mentor/student/places`; each checked on every build to have a floor and room to stand, `fallen_stones.survivor_check`), within the camp's box and 6 blocks round it (`SurvivorGrounds.CAMP_AREA_MARGIN`, `areaFor`; outside it they pop back as before). A carpet or a thin snow layer in a survivor's cell now counts as a floor it stands on (`SurvivorGrounds.THIN_FLOOR`: the Oracle's spot is on his runner). Headless tests: `DrossHubGameTest.nothingHappensAtWorldStart`, `hubIsMadeWithTheLand` (the hub made with its land: 99% of the spire's and the camp's template blocks in place, the exit lit, the ground's staircase, one Blind Oracle and one Ragged Seeker at home in the camp), `survivorsComeOnlyOnce`, `exitIsRelit`, `SurvivorGameTest.realPairAtTheHub` (their area the camp's; it needs a world made since November 4, 2026). Headless test `command/HubCampShowcaseGameTest` (built facing west: every block of each camp's template where it belongs, its beds whole, the spire's frame round it).
   - **Arrival sequence**, in `portal/DrossArrival.java`. Times are in ticks after arrival (20 ticks = 1 second):
     - **Title** [built]: at tick 20, "The Dross" (from `dimension.dross.dross`) fades in like `/title` (0.5 s in, 3.5 s on screen, 1 s out). Shown every time. The 1-second delay keeps it from being hidden behind the "Loading terrain" screen. It's electric blue (`DrossColors`).
     - **Four-note piano sequence** [built] ("dun, dun, DUN, dunnn"): note block harp, every time, only the arriving player hears it, on the Master volume. Notes start with the title: E, D, C# 0.4 s apart, then a 0.5 s gap and low F# (pitch 0.5, the lowest note block note). Volumes 0.6, 0.6, 0.8, 1.0.
     - **Advancement "Enter the Dross"** (`dross:entered_the_dross`) [built], **the main achievement**: "Step through the blue portal.", challenge frame (purple), Dross Portal Frame icon, in the Dross tab (step 7).
       - Granted through Quest's grant helper (`minecraft:impossible` trigger) 2 seconds after the last note, so its fanfare doesn't clash with the piano. If the player leaves the Dross before then, it's granted on their next arrival.
     - **Dross Guide Book** [built]: on the player's **first arrival only** (a flag that survives death), they get the **Dross Guide Book**: a custom item, readable like a written book, with its own original texture and placeholder text explaining the dimension (5 pages, lang keys). If their inventory is full, it drops at their feet. Given through `QuestProgress.giveGuideBookOnFirstArrival`. Later copies can be bought from the trader (step 4).

6. **Necromancy and Deathforged** [removed November 23, 2026] (the user: "scrap Necromancy and Deathforged ... those features just seem like they don't fit with the vision I have with the mod ... maybe we'll make something with that later on, but not now"). The two sword enchantments, their books (in the creative tab and the trader's shop, and the Deathforged drops from the Dross's netherite zombies and skeletons), the souls, the risen undead and the "Rise!" advancement went with the `enchant` package and `registry/ModEnchantments`; so did everything that answered to them elsewhere (kill credit through a risen undead, the Cinder Colossus's extra golems and slams against them, the iron golems' and wolves' truce with them, the Admin Sword sparing them). Their design is in git history (before the quest revamp's removal commit on `oracle-quests`).
   - **Creative "Dross" tab:** the Admin Sword. The tab is grouped by kind, in this order (the user's request, `registry/ModCreativeTabs`): **blocks** (the portal frame, then the 38 terrain blocks by biome), **quest items** (Weathered Letter, Portal Orb, Guide Book), **trophies** (the five Cinder Colossus trophy designs, then the Rat King's five, then the three mounted skulls, then the Huntsman's five), **spawn eggs** (trader, Cinder Colossus, stone golem, lava golem, Rat King, Plague Rat, Plague Ravager, Rimehorn, Moose, Pond Skater, Huntsman, then the Frostfolk's three: warrior, worker, elder, the Emberdactyl and its young, the Pallbearer and the Cinder Hermit, then the Silverwood Giant (step 19), then the ten elemental knights, two of each element), **weapons and tools** (Admin Sword, Rage Wand, Moonsilver Spear, Rage Bow), **materials** (Raw Moonsilver, Moonsilver Ingot, Stormite Shard), **crops** (Frostroot, Snow Lichen, Rimeberries; October 20).

7. **The way into the Dross** [revamped November 24, 2026: PRE_DROSS_PLAN.md, stage T1, the trader's quests; built, its headless tests written, not yet tested in-game]. Progress is **per player, per world**, saved by Quest (a `SavedData` keyed by player UUID). The trader's side is Quest's (`quest/trader/`: his talk, the ruins counted, the orb); Villager's `DrossTrader` sends his right-click there and plays his effects. (Until then: three tributes, the Dross Compass, three key materials and the Rift Key, with "Proven Worthy" and "Keymaster"; all removed.)
   1. **Normal survival.** Nothing from the mod is needed yet.
   2. **The Weathered Letter** (Quest):
      - A custom item, readable like a written book. It opens `BookViewScreen` from client code, with its pages in the item's tag.
      - Found in **one Nether Fortress or Bastion Remnant chest in five** (`config/dross-common.toml`'s `letterChance`, default 0.2 since November 24, 2026; it was 1.0 for testing).
      - Added with a Forge **global loot modifier**, so other mods' loot changes still work. Tables: `minecraft:chests/nether_bridge`, `bastion_treasure`, `bastion_other`, `bastion_bridge`, `bastion_hoglin_stable`.
      - **The story (4 pages):**
        1. Strange blue portals have appeared across the world, in shapes no one built: rifts from the Dross, spilling over into ours.
        2. "We" closed them, but the Dross is pressing to break through again, and we need your help. An old villager has made his home at the edge of a village, out from where the world began.
        3. He's the writer's friend, looking for someone strong enough to help fight back against the Dross.
        4. A **rough location** of the **trader's Rift Chapel** (step 4): the direction from world spawn plus coordinates rounded to 50 (for example "…north-east of where the world began, near X 250, Z -100, in an old chapel at the edge of the village"), then "Tell him an old friend sent you about the rift." and the sign-off "- A friend". A chapel on its own (no village had room) is worded as one in the wilds; with no chapel in the world it says it can't tell where he is.
      - Lang keys: `book.dross.weathered_letter.page1`, `page2_intro`, `page3`, and the location page `location`, `location_near_spawn` (at a village); `page2_intro_wild`, `location_wild`, `location_near_spawn_wild` (a chapel on its own); `location_unknown` (no chapel). (`page2_intro_chapel` and `location_none` are the many-chapels wording of November 4, no longer written.) Every page fits a book page (checked with Minecraft's font widths: 13 of 14 lines at most with real coordinates, 14 at the world's edge).
      - A chest gives a blank letter (since November 4, 2026). The first time it's in a player's inventory it's written for the trader's chapel (`RiftChapels.home`, known from the seed); a letter that said it couldn't tell where he is is written again once there's a chapel to name. Creative-tab copies are written the same way.
      - Picking one up grants "A Weathered Letter".
   3. **The trader's quest** (Quest's `quest/trader/`; PRE_DROSS_PLAN.md, "His quests" and "As built (T1)"). His story is his own, the Overworld's side: when the Dross was locked away its knights were left on our side, still guarding the broken portals they came through; their souls still carry its magic, and with enough of them he can wake the great portal. Like the Blind Oracle he has a marker over his head that each player sees for themselves (`OracleMarker`, sent in the Oracle's `OracleSyncMessage`, protocol 5; drawn by `villager/client/QuestMarkerRenderer`): a red ? while his offer waits, a yellow ... while you clear ruins, a green ! when it's done, nothing after. Each right-click (main hand) is his next line or two in chat (`<Dross Trader> ...`); every line is a lang key under `dross.trader.` (the plan's drafts; the user may edit them).
      - **His offer** (`OFFER`, ?): six lines a click each; the seventh click is your "Yes, of course." (as you in chat), his thanks and **3 golden apples**; then a click for his second line and the **nearest knight ruin you haven't cleared** (rounded to 10; worked out off the server thread by `TraderRuins`, within 1,200, 2,400 then 4,800 blocks of you: his line comes a moment later, never a freeze; none: "I can't feel any ruin near here").
      - **Three knight ruins** (`RUINS`, ...): a ruin counts the first time you clear it (the boss area's `KnightRuinClearedEvent`, `isFirstTime`; step 18), only while his quest is going; "Knight ruins cleared: n / 3" above the hotbar (`TraderProgress.RUINS_NEEDED`); a click reminds you of the count and the nearest ruin you haven't cleared. The third grants "Knightfall" (`dross:knightfall`).
      - **The Portal Orb** (`READY`, !): his hand-in a line a click: he makes the orb on line 3 (a puff of the portal's blue and smoke, a chime; "The Portal Orb", `dross:portal_orb`), names the cathedral's spot rounded to 100 on line 4 (`PortalSite.getOpeningCenter`: "around X 7500, Z 1200"), warns of its knights, "Go on. I believe in you.". No compass or pointing item.
      - **After** (`ORB_GIVEN`, no marker): a click reminds you where the portal should be; his shop opens after his line when it has something for you (the Guide Book, step 4).
      - **A lost orb**: none in your inventory, the cathedral's portal not lit yet (saved for the world when an orb lights its frame, or seen in its loaded chunk) and not been to the Dross: "Lost the orb? ... Clear three more ruins", then three more ruins you've never cleared (the ... again) and one line and a new orb.
      - **Been to the Dross** ("Enter the Dross"): his three lines for an old friend in turn (`dross.trader.after.<n>`).
   4. **The Portal Orb** (`dross:portal_orb`, Portal's `portal/PortalOrbItem`; the user's pick of the portal item's designs, O3, `quest-previews/portal_item/`): a glass ball with a little Dross portal swirling in it. Throwing it into the cathedral's frame lights the portal and uses it up (step 2). Fireproof, never despawns, one to a stack.
   5. **The cathedral's siege** (T2) and **the Nether's fire ruins** (T3): planned, not built (PRE_DROSS_PLAN.md).
   6. (Removed November 24, 2026: the tributes, the key materials, the Dross Compass, the Rift Key, "Proven Worthy", "Keymaster", and the two join messages.)
   9. **The Dross advancement tab** (Quest): all Dross advancements move out of the vanilla Minecraft tab into their **own "Dross" tab**.
      - The tab has a root advancement with a background (the new frame texture). The root shows no toast and no chat message, and is granted silently when the player picks up a Weathered Letter, so **the tab stays hidden until then**.
      - Chain: root → **A Weathered Letter** → **Knightfall** → **The Portal Orb** → **Enter the Dross** (challenge, the main achievement), whose child is, since November 9, 2026, the Blind Oracle's chain (step 19): **The Oracle's Plea** → **Giant Slayer** → **Into the Ashes** → **Set in Stone** → **Beneath the Rot** → **Down the Drain** → **First Frost** → **The Hunter Hunted** → **The Burning Mountain** → **Wings Clipped** → **The Last Laugh** → **Defeat the Dross** (six regular ones, green in chat: his story's and the five kill quests'; the four bosses' and "Defeat the Dross" are challenges). The bosses' four (until November 9 each a child of "Enter the Dross"): **Set in Stone** (`set_in_stone`, challenge, a drawn icon: "Defeat the Cinder Colossus.", granted by the boss area through the grant helper; `/dross quest reset` leaves it alone, like "Rise!") and **Down the Drain** (`down_the_drain`, challenge, a drawn icon: "End the Rat King's reign beneath Blightwood.", granted by the boss area through the grant helper; `/dross quest reset` leaves it alone) and **The Hunter Hunted** (`the_hunter_hunted`, challenge: "Bring down the Huntsman and his Alpha Moose.", granted by the boss area through the grant helper; `/dross quest reset` leaves it alone) and **Wings Clipped** (`wings_clipped`, challenge, granted for beating the Emberdactyl's young, step 16). **Their icons** (the user, October 29: "change the advancement image of the Emberdactyl and the Huntsman to something more creative than just their spawn eggs"; then, after their second fight: "make custom advancement for the colossus as well, not just obsidian; also for the rat king change it up"): drawn 16x16 icons on icon-only items (`dross:wings_clipped_icon`, `hunter_hunted_icon`, `set_in_stone_icon`, `down_the_drain_icon` in `registry/ModItems`, in no creative tab), drawn by `tools/icons/advancement_icons.py` in options (sheets `boss-previews/<biome>/<boss>/advancement_icon/options.png`, each shown in the real challenge frame): W1 the clipped wing (an obsidian wing, its long finger sheared off on a glowing cut), W2 the broken wing, W3 pinned down (a sword through the wing); H1 pierced hood (his wolf hood and antlers, an ice-fletched arrow clean through it), H2 the Alpha's skull and his broken spear, H3 the hunter's trophy (his own hood mounted on a plaque), **H4 pierced and crossed out** (H1 with his glowing eyes crossed out, dead: the user, "make it so his eyes are crossed out, died"), H5 crossed out (no arrow); S1 the Colossus's cooling face (its cracked three-eyed face going to obsidian, its eyes dimming), S2 its obsidian fist, S3 its cold volcanoes; D1 his crown down the drain (slipping between a sewer grate's bars), D2 belly up (his X-eyed face, crown askew), D3 his broken staff over a grate. **The user's picks** (October 30): **D1** ("I like the rat king one"), **H3 with his eyes crossed out** ("use H3 for the Huntsman, just cross his eyes out": his hood mounted on its plaque, a cartoon X over each eye); none of S1-S3 ("I don't like any of the colossus options": archived in `advancement_icon/round1/`), so round 2: **S4 sword in the stone** (your sword plunged into a boulder of its obsidian, the cut glowing: "Set in Stone"), S5 the obsidian statue (the Colossus side on, cooled for good on a plinth), S6 heart gone cold (its lava core half crusted in obsidian), S7 pickaxe in the shell; then (October 30) **S4** and **W1** ("I like the current colossus icon, the current one for the Emberdactyl is also fine"). **H3's X's half as big** (the same day: "make the X smaller for the Huntsman's dead eyes"): a 16x16 icon has no X smaller than 3 x 3 pixels, so H3 is drawn at 32x32 (Minecraft shows it at the same size with twice the detail), its eyes dark and a 3 x 3 X of the finer pixels over each (`FINE`, `MOUNTED_FINE_X`); its fangs show again.
      - There is **no** "The Rift Reopened" advancement.
      - Quest owns every advancement JSON and a grant helper. Other areas call the helper when their event happens.
      - Quest's trader quest grants "Knightfall" and "The Portal Orb" itself (`TraderProgress`); "Siege Broken" comes with T2.
   10. **Test commands** (cheats on):
       - `/dross goto hub` teleports you to the hub (World site hooks it up).
       - `/dross quest status|reset|complete` shows, clears or finishes your quest progress (Quest logic, World site hooks it up): since November 24, 2026 `status` shows the trader's quest (its state, ruins, round, orbs made, his marker, the cathedral lit), `reset` clears it with "Knightfall" and "The Portal Orb", `complete` finishes it as if he'd just made the orb (no items). `reset` also clears the Guide Book flag and revokes every Dross advancement except "Rise!" (which is about Necromancy, not the quest). Since November 9, 2026 `status` shows the Blind Oracle's quest too and `reset` clears it as well, taking away its own advancements and "Defeat the Dross" (never the bosses'); `/dross quest skip` and `/dross quest set <quest>` are his quests' test tools (step 19).
   11. **Creative "Dross" tab** additions: the Weathered Letter, the Portal Orb, the Dross Guide Book (in its "quest items" group, step 6).

8. **The Cinder Colossus** (Boss area, `com.reg21meme.dross.boss.golem`): a golem mini-boss that serves the **Fire Necromancer** (one of the three elemental necromancers, Parked). **The user picked 3G Saddleback** (round 3, with changes; see "The pick" below), and its **fight is built** (see "The fight" below; not yet tested in-game). It lives in its **lair**, a volcano in the Cinder Wastes (below), and also comes from its spawn egg or `/dross boss summon colossus`. "Cinder Colossus" is a working name.
   - **The look** [built]: a big, brawny, gorilla-like brute, hunched over and walking on its knuckles, with huge fist arms (bigger than its legs), dense and heavy. Cracks instead of a clean face, and a layered jaw: an outer bottom jaw and an inner jaw behind it. **A volcano on its back** (prominent: it's where its long-range attacks will come from) and **spikes**. About **5.5 blocks tall** to the volcano's rim, about **5.2 wide** (spikes included) and about 4.3 deep. The head sits out in front of the chest so the jaw doesn't clip into the body. No blue or electric accents: fire colors only.
   - **The user's rules for the look** (from round 2):
     - Volcanoes and spikes **grow out of the back at its own angle**: never forced upright, never hanging off the body. Their feet sit flush on the back and are sunk into it (`volcano(direction=...)`, `spike(direction=..., embed=...)`, `back_dir()`); `tools/golems/kit/clipping.py` checks it on every build (every part that grows out of the body needs most of its foot on it, and parts mustn't pass through each other in any animation).
     - **Dark**, like 3C: scorched near-black stone and plenty of obsidian.
     - The crater's **center always shows lava** (even dormant).
     - **Spikes pointing up off the shoulders** (3C's) and a **beard** of obsidian shards (3D's).
     - Liked: the lava forms, the core volcano erupting all the time (throwing big magma), the death, the walk, the dormant look, and the erupt animation, which should **lean forward before the blast**.
     - From round 3: the eruption's blast and the lava form's constant fountain **shoot out along each volcano's own angle**, never straight up (the particles too); it **leans in further** before the blast; the walk's arms must move **smoothly** (no snapping); **3H's horns** on its head; the back spikes **a little larger**. Then: the **shoulders mustn't slide through the body** when it walks, and their fronts were a little too much.
   - **Three stages** (`GolemPhase`):
     1. **Dormant** (start of stage 1): a body of dark scorched stone and obsidian, mostly rock with a few dim red cracks and its lava glowing only dimly through the gaps; the volcano only smokes, but lava always glows in its crater.
     2. **Erupted** (halfway through stage 1): the volcano erupts and lava pours down over its body (a visible change: lava streams over its back, shoulders and arms).
     3. **Lava core** (stage 2): the shell breaks off; a body made entirely of lava, and the volcano, now bigger and made of lava, **erupts all the time** (a fountain, lava bombs, particles).
   - **Round 1** (five designs, October 2026): the user liked No. 3, **Old Calderon** (an ancient golem: a volcano's crater and basalt columns on its back, an obsidian beard, three eyes) and asked for variations of it. Round 1 is archived: `tools/golems/designs/round1/`, `boss-previews/cinder_wastes/cinder_colossus/round1/` (not in the game).
   - **Round 2** (four variations of No. 3: 3A Old Calderon, 3B Mount Calderon, 3C Spined Calderon, 3D Twinpeak; archived in `tools/golems/designs/round2/`, `boss-previews/cinder_wastes/cinder_colossus/round2/`): the user liked 3D's twin peaks and beard and 3C's dark look and upward shoulder spikes, and wanted a bigger volcano tried, but the volcanoes (3A and 3B most) stood upright on the sloping back with parts hanging off, and 3C's spikes stood straight up instead of following the back (see the rules above).
   - **Round 3** (four variations made to those rules, sharing `tools/golems/designs/calderon.py`: 3E Twinpeak, 3F Great Calderon, 3G Saddleback, 3H Spined Calderon): the user ruled out 3F and 3H and **picked 3G**, with the changes listed in the rules above. 3E, 3F and 3H are archived in `tools/golems/designs/round3/`, `boss-previews/cinder_wastes/cinder_colossus/round3/` (not in the game).
   - **The pick: 3G Saddleback** [built] (`tools/golems/designs/d3g_saddleback.py`, the only design built, in the showcase and in the fight; previews in `boss-previews/cinder_wastes/cinder_colossus/`: `01_saddleback_<dormant|erupted|core>_<front|side|back>.png`, the sheet `01_saddleback_sheet.png` with night shots and filmstrips, the fight page `01_saddleback_fight.png` (the Cracking look and every move), `minions.png`, and `all_golems.png`):
     - Two great volcanoes grow out of its back, their feet merging into one saddle of rock across the spine, each leaning back with the body and splayed out over a shoulder blade; wide craters that always glow with lava.
     - Big obsidian spikes in the saddle and down its lower back (raked further back the lower they are), their roots glowing where they break out of the stone; 3H's two obsidian horns on its brow (glowing roots too); spikes pointing up off its shoulders; spikes along its forearms; obsidian knuckles and studs; a beard of obsidian shards; three eyes in a cracked stone face; scorched near-black stone and obsidian.
     - As lava, two bigger molten volcanoes erupt along their own angles all the time; lava horns, lava spikes on its back and shoulders.
     - Its forearms are 2 units longer than round 2's, so its elbows are a little bent when it stands (about 35 degrees) and its arms can reach in the animations without locking straight.
     - Its shoulder pads (and their spikes, and the lava form's shoulder caps) sit on mounts at the shoulder joints that follow only about a third of the arm's swing (`PAD_FOLLOW`), like armour strapped to the body, so they don't slide in and out of the chest as it walks; the pads are trimmed at the front; the lava upper arm stops just above the joint (`ARM_TOP`) and stays behind the pad; stone collars either side of the neck cover the front of the shoulders.
   - **Animations** [built] (every design; GeckoLib, `animation.cinder_colossus.*`):
     - **idle**: breathing, looking around, shifting a fist. **walk**: knuckle-walking, a diagonal gait with fists and feet planted, a little lower than it stands, each lifted fist easing out and back in as it passes the body (the loop covers `walkBlocks` in `walkTicks`, `GolemDesigns`; the loop is seamless).
     - **erupt** (dormant to erupted): it braces (each fist steps a little wider), then pressure builds as it leans in over its fists (hips up, chest and head down: its back and volcanoes tilt about 30 degrees forward), trembling; the volcanoes blow (at 1.3 s: blasts of lava and rocks shooting out along each volcano, `volcano_burst`), it rears up and roars with its fists off the ground, the lava pours down over it (the flow layer, `FLOW_START`-`FLOW_END`), and its fists step back in.
     - **break_shell** (erupted to lava core): it tenses, rears up and roars, every plate (the rock volcano too) flies off on its own arc, lands and crumbles, and the lava volcano grows out of its back.
     - **volcano_erupting** (lava core, its own controller, loops): each fountain pulses out along its volcano and lava bombs fly out of the craters and fall with gravity.
     - **death** (any stage, 9.7 s): it rears back (its fists coming up off the ground) and screams for about 3.4 s (`DEATH_SCREAM` in `tools/golems/kit/anims.py`; the cooling times follow from it): in two waves, its jaw gaping wider and its head thrown back on each, swaying side to side and trembling harder; then it sinks onto its knuckles with its head bowed, and slowly cools from lava through dark crust into an obsidian statue (the glow fades out at 4.0-7.2 s, the statue texture fades in at 6.0-9.6 s; steam rises while it cools). Its sound (November 5, 2026: the user heard no scream at its end, only its short
       death cry as it died): a deep roar as it rears back (0.3 s) and its cry again on the second wave (1.7 s), both loud
       (`ColossusTuning.DEATH_ROAR_*`, `DEATH_CRY_*`). The user asked for the long scream (only in the death: the eruption's and the shell-breaking's roars stay as they are) and the slow cooling. **statue**: the death's last pose, held.
   - **Showcase** [built]: `/dross showcase boss_designs colossus` spawns the design (3G), frozen (dormant), with a sign giving its number and name. `/dross showcase boss_designs colossus dormant|erupt|erupted|break|core|die|walk|idle` (also clickable in chat) drive every showcase golem within 64 blocks. Right-clicking one moves it on a stage (dormant > erupts > breaks out > dormant again); sneak + right-click makes it die. Showcase golems only die to `/kill`, never despawn (not even on Peaceful) and can't be pushed.
   - **The fight** [built, tested in-game by the user, October 2026] (`CinderColossus`, `ColossusAttackGoal`, `ColossusStage`; every number is a labeled constant in `ColossusTuning` or `ColossusStage`; built from the user's request, recorded below):
     - **Getting one:** the "Cinder Colossus Spawn Egg" in the Dross creative tab, or `/dross boss summon colossus` (it rises 10 blocks in front of you, facing you; not on Peaceful). `/dross boss arena colossus` builds a placeholder arena round you: a flat round floor of red nether bricks and similar blocks, 31 blocks across (a chiseled middle, a ring and a border of nether bricks, a few cracked bricks, shroomlights set in the floor so nothing spawns on it), a knee-high red nether brick wall round it with a 3-block gap at north, east, south and west (its charge stops at the wall), the air cleared 20 blocks up (chests and other block entities are left alone) and gaps under it filled; you stay in the middle, and its chat message has a [Summon the Cinder Colossus] button. The logic is `boss/BossCommands` and `boss/BossArena`; world-builder wires them into `/dross boss`. Its real home is the lair (below). **For any boss**, `/dross boss arena bedrock` (`boss/BedrockArena`; the user, October 25, 2026: "a boss arena made of bedrock so I can test spawns ... walls lit with glowstone so no other mobs can spawn") builds a square test arena round you: a bedrock floor with glowstone set in it every 7 blocks, bedrock walls round it with bands of glowstone (every 4 blocks), the air cleared inside (block entities left alone); nothing spawns in it by itself (Minecraft never spawns a mob on bedrock, glass or a block as bright as glowstone); its chat message has a summon button for each boss. **Teams, a roof and dividing walls** (the user, October 30: "a number after bedrock divides the arena into the number of teams there are ... the arena comes with a roof tall enough to fit the Emberdactyl and other flying mobs ... walls dividing the bedrock in equal groups, so 2 means 1 wall, 3 2 walls"): **`/dross boss arena bedrock [teams]`** (1-5, the Rage Wand's teams; 1 without a number) builds it **89 blocks across** (61 until then: the Emberdactyl circles 26 blocks round its target with 16.5 blocks of wing past that) under a **bedrock roof 48 blocks up** (glowstone set in it like the floor; the outer walls reach it, with glowstone bands up them), divided along x into that many sections as near the same width as whole blocks allow (`BedrockArena.sections`: 2 teams 44 + 44, 3: 29 each, 4: 22/21/21/22, 5: 17 each) by **bedrock walls up to the roof** (`DIVIDER_HEIGHT`, glowstone bands; the user, October 30: "the walls need to go all the way up the roof as well": they stood 12 high and a flyer went over them); each section has a 5 x 5 patch of its team's stained glass in the middle of its floor (Blue, Red, Green (lime glass), Yellow, Purple, west to east). Its chat message has a button per section (in its team's colour: takes you to its middle), **[Team up by section]** (`... bedrock team_up`: every mob and player in each section onto its team, as by the wand), **[Open the walls]** and **[Close the walls]** (`... bedrock open|close`: the walls between the sections go, or stand again), and the summon buttons. The buttons find the arena from where you are (`BedrockArenaData`, saved per dimension: the one you're in, or the nearest within 160 blocks). **Under the roof the Emberdactyl finds the floor**: its ground was Minecraft's height map, the roof's top there, so it flew up through it; now `EmberBoss.groundUnder` (and its tornadoes and its summon spot) takes the floor under it when there's a roof over it (and since October 30 blocks stop it: step 16). **A raged mob goes for an enemy only once it's seen it** (`Rage.enemiesNear`: the user, October 30, the Huntsman "seems to be attacking nothing": he went for an enemy on the far side of a closed wall), so with the walls closed each section keeps to itself until they open. Headless test: `boss/BedrockArenaGameTest` (built for 3 teams: bedrock, glowstone and its teams' glass only, the outer walls whole up to the roof, the walls between the sections where they should be, the air clear, no zombie, skeleton, cow, stone golem, Pond Skater or moose may spawn on its floor, walls or roof, the Emberdactyl's ground under the roof the floor, the walls opening and closing; for 1 to 5 teams the sections fill the floor, at most a block apart in width).
     - **Stats:** 375 health (300 until the boss buff of November 7, 2026: "Every boss: the rules" above, its hit cap, more players and its reset too); immune to fire, lava, falling, drowning and suffocation; can't be knocked back, pushed or leashed; never despawns (except on Peaceful, like any monster); notices players it can see within 40 blocks; 50 XP.
     - **Boss bar:** shown to players within 40 blocks, hidden when they leave. The server sends a normal boss bar named `boss.dross.cinder_colossus.<shell|cracking|core>`; `boss/client/DrossBossBars` cancels Minecraft's drawing of it (vanilla bars have no orange) and draws its own: Shell obsidian purple with glints, Cracking obsidian purple split by glowing orange cracks, Lava Core lava red with bright streaks flowing along it. The name shows the stage. Colors in `DrossColors` ("Boss").
     - **Stages** (`ColossusStage`: armour / speed attribute (its walk animation speeds up to match, up to 3.6 times its own speed: `MAX_WALK_SPEEDUP` in `CinderColossus`) / damage x / cooldowns x / pause between moves / turn speed / ranged damage taken). The speeds are 25% higher than the first version's (0.15 / 0.17 / 0.20) at the user's request; Minecraft moves a walking mob by its speed squared, so it covers about 56% more ground: about 1.5, 2.0 and 2.8 blocks a second (a player walks 4.3). The charge's run (12 blocks a second, `CHARGE_SPEED`), the cooldowns and the turn speeds were left as they were:
       1. **Shell** (100% to 75% of its health; 70% until the boss buff of November 7, 2026, 60% until October 17, the user shortened it so the three stages take about the same number of hits): 12 / 0.1875 / 1.0 / 1.0 / 24 ticks / 6 degrees a tick / 50%. Slow and heavy: swipe, throw, slam, charge.
       2. **Cracking** (75% to 40%; 70% to 35% until November 7): 8 / 0.2125 / 1.15 / 0.8 / 16 / 8 / 35%. At 70% it plays the eruption (it can't be hurt during it) and turns into the erupted look plus the **cracking**: shell plates knocked loose (the design's `LOOSE` list: pushed out and tilted, lava glowing in the gaps; applied in `CinderColossusModel`) and bright lava cracks (the `_cracks` texture, `GolemCrackLayer`), growing as its health falls towards 40%. Adds the volcano lob and summons stone golems.
       3. **Lava Core** (40% to 0%): 4 / 0.25 / 1.3 / 0.6 / 10 / 11 / 15%. At 40% it plays the shell breaking (it can't be hurt). **Every hit sets you on fire** (5 s), its charge leaves a **fire trail**, it summons lava golems, its thrown rocks are molten, its volcanoes erupt all the time (the look already did).
       **Damage per stage** (the user's numbers, October 17; `ColossusStage`, in hearts: Shell / Cracking / Lava Core): swipe 6.5 / 7.5 / 8, charge 6 / 6.5 / 7, slam 3.5 / 4 / 5, the roar 0 / 1 / 2 (the first hit's roar is harmless; the eruption's roar 1, the shell burst's 2), lob blobs 2 in Cracking, 4 in the Lava Core. The "damage x" column now only scales the thrown rock (4.5 / 5.2) and the lava blobs (3.5 / 3.9 on a direct hit). Before: swipe 6 / 6.9 / 7.8, charge 5.5 / 6.3 / 7.2, slam 1 / 1.15 / 1.3, no roar damage, 2 blobs in both.
       **Ranged damage** (the user's numbers, `ColossusStage.rangedDamageTaken`): anything tagged `minecraft:is_projectile` (arrows, risen skeletons' too, tridents, fireballs, snowballs...) deals only **50%** in the Shell, **35%** in Cracking and **15%** in the Lava Core (cut in `CinderColossus.actuallyHurt` before its armour counts, so the stage clamp and the kill credit work as before; `/kill` is never cut). Melee (swords, risen undead's blows, Strength, Sharpness) is never reduced, and the minions take full ranged damage. Feedback where the projectile hits: Shell and Cracking a pitched-up stone clink and a few sparks (`DrossColors.COLOSSUS_RANGED_SPARK`), Lava Core a short hiss and a puff of smoke with embers (`COLOSSUS_RANGED_EMBER`).
       **Pickaxes crack the shell** (the user's request, October 2026): in the Shell and Cracking stages a melee hit from anything holding an item tagged `minecraft:pickaxes` (modded pickaxes too) does **2x** (`PICKAXE_DAMAGE_TAKEN`, before armour, like the ranged cut; never for projectiles or `/kill`; the Lava Core takes normal damage).
       **Facing** (the user's request: it should face the player it targets about 90% of the time): it steers straight at its target whenever the way is clear (`boss/BossChase`: in sight, about level, no wall, drop or liquid in the next 8 blocks; otherwise the pathfinder) and keeps turning during its moves, the eruption and the shell breaking, except just before a blow lands (`SWIPE_COMMIT_TICKS`, `SLAM_COMMIT_TICKS`, the throw's and lob's release) and during the gallop. Checked headlessly: it faced its target 96.7% of a scripted fight (`ColossusFightGameTest.facesItsTargetMostOfTheTime`).
       **The Lava Core roar** starts as it begins raising its arms in the shell breaking (`BREAK_ROAR_LEAD`, 0.45 s before the burst), so you hear it while its jaw is open; the crack and the roar's push stay at the burst.
       A hit never skips a stage: the health stops at the threshold (`/kill` isn't stopped). The stage is the look (`GolemPhase`, saved), so a rejoin mid-fight restores the look, the stage's armour and speed, and the bar.
     - **Moves** (`ColossusAttackGoal`; it walks up to its target and, between pauses, picks one of the moves that fit at random; a move always plays to its end; hits and projectiles line up with the animations through `GolemDesigns.Moves`):
       - **Swipe** (melee, 25-tick cooldown): a backhand sweep of its right fist: everything within 3 blocks of its front (a 160-degree arc) takes 6.5 / 7.5 / 8 hearts by stage and is knocked away to its left.
       - **Throw** (6 to 28 blocks, 110 ticks): it punches a fist into the ground, tears out a rock (shown in its fist), lifts it high and hurls it: `dross:colossus_rock`, 9 damage and knockback, aimed where the player will be; it shatters into dust and **never places or breaks a block**. Shell and Cracking only: the Lava Core never throws rocks (round 3).
       - **Ground slam** (a player within 7 blocks, more likely with two or more; 200 ticks): both fists raised high for about a second with a roar (the warning), then smashed down: a shockwave 6.5 blocks round where they land, 3.5 / 4 / 5 hearts by stage, and it throws players far (`SLAM_KNOCKBACK` 2.4: about 20 blocks a few blocks from the middle, up to 23 right at it, about 12 at the edge; about 15 before October 17); rings of dust.
       - **Charge** (7 to 32 blocks with line of sight and a clear-ish run; cooldown 9 / 6 / 4 s by stage; round 3): head down, a fist raking the ground (1.3 s), then a gallop on all fours, head first, at 12 blocks a second **all the way to where the player stood** (at most 32 blocks; during the wind-up it follows the player with its eyes and the spot locks 0.5 s before the gallop, `CHARGE_AIM_LOCK_TICKS`; after the run it wheels round to face its target); everything in its way takes 6 / 6.5 / 7 hearts by stage and is thrown aside and up; running into a wall dazes it for a moment; a trail of fire behind it in Cracking (2 to 2.5 s) and the Lava Core (4 to 5 s).
       - **Volcano lob** (Cracking and Lava Core, 6 to 32 blocks, 240 ticks): a rumble as it hunches, then its volcanoes spit lava blobs (`dross:lava_blob`; 2 in Cracking, 4 in the Lava Core, `ColossusStage.lobBlobs`) on high arcs, landing 4 to 6 blocks from the player spread round them (never on them); each leaves a roughly round pool of temporary lava (at most 3 blocks out from its middle) for 20 to 40 seconds.
       - **Summon** (Cracking and Lava Core, when fewer than 2 of its minions are alive, never more than 6; 500 ticks): a roar, then three pounds: a minion climbs out of the ground at each (to its left, its right, in front of it, 4.5 blocks out).
       - **Against Necromancy** (round 3; removed with the enchantments, November 23, 2026).
       - **How it picks a move** (the user's table, round 3; `ColossusTuning` `SHELL_/CRACKING_/CORE_CHANCES`; moves that can't be used right now drop out and the rest are rescaled; bands: close up to 7 blocks, mid 7-18, far 18-28, very far 28-32): Shell close Swipe 60 / Slam 40, mid Charge 50 / Throw 50, far Charge 40 / Throw 60, very far Charge 100; Cracking close Swipe 40 / Slam 25 / Summon 35, mid Charge 35 / Lob 25 / Throw 20 / Summon 20, far Charge 45 / Lob 25 / Throw 15 / Summon 15, very far Charge 70 / Lob 30; Lava Core close Swipe 40 / Slam 30 / Summon 30, mid Charge 50 / Lob 35 / Summon 15, far Charge 60 / Lob 40, very far Charge 70 / Lob 30. When 3 or more risen undead attack it within 7 blocks, 20 points move from Swipe to Slam. Picking Swipe from 5-7 blocks away, it steps in first.
       - **The roar** (round 3): the first time it's hurt in a fight and at both stage changes, a dust ring rolls out and every player within 15 blocks is thrown back about 15 blocks (players only); the first hit's roar does no damage, the eruption's 1 heart and the shell burst's 2 (October 17).
       - **Stage-change attacks** (round 3): entering Cracking, 4 stone golems climb out at once; entering the Lava Core, 4 lava blobs land 4-6 blocks from the players (never on them).
     - **Minions** (`GolemMinion`; models and animations by tools/golems, `designs/minions.py`; about a block tall): **Stone Golem** (`dross:stone_golem`, the Cracking stage: 12 health, 3 damage, armour 4, speed 0.2645, about 3.1 blocks a second) and **Lava Golem** (`dross:lava_golem`, the Lava Core: 8 health, 2 damage and 4 s of fire, speed 0.322, about 4.6 blocks a second (a little faster than a walking player, slower than a sprinting one); 7 s after it climbs out it swells and hisses for 1.5 s and blows up if nobody killed it: up to 7 damage within 3 blocks and fire, **no blocks broken**). Both are 15% faster than the first version (0.23 and 0.28) at the user's request; their walk animation speeds up to match (up to 3 times its own speed, `MAX_WALK_SPEEDUP` in `GolemMinion`). Fire-immune; they crumble when their Colossus dies or is gone; 2 XP each, no drops. **Wild golems** (round 2-3): in the Cinder Wastes they're the only mobs (stone 45 / lava 13 by weight, groups of 1; since October 31 with the Cinder Hermit and the Pallbearer, step 16; a `spawn_costs` crowding limit, any light; a lava golem only within 6 blocks of lava (inside a hermit crab cave, magma counts like lava: November 5, 2026)), and a top-up keeps lava golems about 1 in 5 of the wild golems near each player there, always next to lava (`WildLavaGolemTopUp`). A wild golem (natural, spawn egg, `/summon`) never crumbles, despawns like a monster, and a wild lava golem lights its fuse only within 2.5 blocks of its target.
     - **Temporary lava and fire** (`dross:cinder_lava`, `dross:cinder_fire`, placed by `LavaPools`): the mod's own blocks, not Minecraft's lava or fire. They burn and hurt like lava (you wade through it slowly) and fire, but never spread, can't be picked up with a bucket, never make cobblestone or obsidian (water just washes the lava away) and drop nothing. They go only into empty air (or, with the mob griefing rule on, in place of soft plants: grass, flowers, thin snow), on solid ground; never into water, never replacing anything solid or any block with a block entity (chests...). They clean themselves up with scheduled block ticks, which are saved with the chunk (an unload and reload doesn't strand them; a random tick restarts a lost countdown). A pool cools in from its edge, its last step a dark crust.
     - **Death:** the cooling death into an obsidian statue (it stays standing, no red flash); the statue stands 2 minutes, then crumbles into obsidian dust. 50 XP, and a **trophy** for every player who helped (below); no other drops. Its minions crumble. **"Set in Stone"** (`dross:set_in_stone`, Quest's JSON, granted through `DrossAdvancements.grant`) goes to the player credited with the kill (their own hit, arrow, pet or Necromancy risen undead; wherever they are) and to every player within 40 blocks, but not when it's removed with `/kill`.
     - **Sounds** (`registry/ModSounds`, `assets/dross/sounds.json`; vanilla grindstone, iron golem, ravager, basalt, deepslate, explosion and lava sounds pitched down; no new audio files): grinding stone (idle), a lava gurgle in the Lava Core, heavy stomps, stone cracking when hurt, roars, a rumble before eruptions and lobs, the slam, the gallop, the hiss as it cools, the statue crumbling, and the minions' own; every one has a subtitle.
     - **Animations** for the moves (`tools/golems/kit/moves.py`): swipe, throw (the `prop_rock`/`prop_magma` rock in its fist), slam, charge_start and charge (the gallop), lob (and the volcano's `volcano_lob` spurt), summon; the minions' idle, walk, attack and spawn. All pass `clipping.py` (the shell form also with every loose plate pushed out). Previews: `boss-previews/cinder_wastes/cinder_colossus/01_saddleback_fight.png` (the Cracking look and every move), `minions.png`.
     - **Headless tests:** `boss/golem/ColossusGameTest` (`.\gradlew.bat runGameTestServer`): stage thresholds and clamping, invulnerable while changing stage, the statue staying, minions crumbling, a lava pool's size and cleanup (never replacing a chest or stone), the fire trail going out, a thrown rock placing no blocks, an arrow's hit taking 50 / 35 / 15% of its damage in each stage while a melee hit takes all of it (`rangedHitsAreWeakerEachStage`).
     - **Trophies** [built, not yet tested in-game] (`boss/trophy/`): `dross:colossus_trophy`, a 1x1x1 decorative block, a miniature of the boss: its real model and textures scaled down to fit the block (about 0.15 to 0.18 of its size), no base or pedestal. Five designs (a `design` block state, 1-5; names are lang keys `block.dross.colossus_trophy.design_<n>`, working names): **1 Volcano's Wrath** (the lob as the lava leaves the craters, erupted look, the lob's spurts showing), **2 Molten Charge** (mid-gallop on all fours, head first, lava core), **3 The Roar** (reared up roaring, both fists raised high: the slam's warning, erupted), **4 Earthshaker** (the slam as its fists hit, the Cracking look: plates loose, bright cracks), **5 Dormant Shell** (crouched in its shell, head bowed: the death's last pose, dormant and dim). **The user liked all five, so instead of picking one, every trophy can show any of them** (decided: no single final design is needed): **right-click a placed trophy to change its pose**, 1 > 2 > 3 > 4 > 5 > 1 (below). The showcase (`/dross showcase trophies colossus`, world-builder's `command/TrophyShowcase`, through `ColossusTrophies.DESIGNS`) still places all five.
       - How they're made: `tools/golems/kit/trophies.py` (run by `build.py`, or `build.py --trophies-only`) samples each move at its moment as a held GeckoLib animation (`animations/block/colossus_trophy.animation.json`, `animation.colossus_trophy.design_<n>`; hidden bones scaled to 0, the root moved so the figure stands centred on the block floor), writes two copies of the boss's model (`geo/block/colossus_trophy.geo.json` for the placed trophy, `geo/item/colossus_trophy.geo.json` for the item: GeckoLib shares a model's bones between everything drawn with it, so the boss, the placed trophies and the items each get their own), paints each design's lava streams over the figure in its own pose (`textures/block/colossus_trophy/design_<n>_flow.png` hot and `_flow_base.png` cool; alpha = how far down the stream), renders `boss-previews/cinder_wastes/cinder_colossus/trophies.png` and writes `boss/trophy/TrophyModels.java` (generated: scale, outline box, drip spots, craters, glow and crack strength). They're all outside the `cinder_colossus` folders, so `remove_stale_files` never deletes them.
       - The look (`boss/trophy/client/`: `TrophyBlockRenderer`, `TrophyItemRenderer`, `TrophyLayer`): the boss's texture, then its `_glow` texture full-bright at a subtle strength (dormant 0.4, erupted and cracking 0.75, lava core 0.85), the `_cracks` texture for design 4, and the **flowing lava**: the streams drawn with the dissolve shader (like the boss's poured lava): the cool streams, then two bright bands that slide down them from the craters and loop (`FLOW_PERIOD_SECONDS` 7, `FLOW_BAND`, `FLOW_BANDS` in `ColossusTrophies`). Now and then lava drips off it (`DRIPPING_LAVA` particles from the generated drip spots) and its craters smoke or pop (`Block.animateTick`, client only, just particles: nothing catches fire). It gives off light (`TrophyStyle`: dormant 3, erupted/cracking 6, core 8). The item (`ColossusTrophyItem`, a `GeoItem`) shows the same 3D figure in the hand, the inventory and on the ground (`models/item/colossus_trophy.json`, `builtin/entity`); its tooltip names the design ("No. 1: Volcano's Wrath").
       - **Changing the pose** (`ColossusTrophyBlock.use`): right-clicking a placed trophy (main hand, empty or holding anything) turns it to the next design (`ColossusTrophies.next`: 1 > 2 > 3 > 4 > 5 > 1), keeping its `FACING`; the block state carries everything, so the figure, look, lava streams, outline and light change at once. A quiet click (stone button pitched down) and a soft basalt grind, and a small puff of ember dust (`DrossColors.TROPHY_CYCLE_DUST`) and smoke (numbers: `CYCLE_*` in `ColossusTrophies`). The hand swings and nothing else happens (holding a block, it isn't placed); sneaking with an item in hand skips it like vanilla (so sneak to place a block against it), sneaking with empty hands turns it too. Not in adventure mode (`Player.mayBuild`), so map makers' displays stay put. The item's tooltip adds a gray hint, "Right-click to change its pose" (`block.dross.colossus_trophy.hint`). Checked headlessly (`ColossusGameTest.rightClickCyclesTrophyDesign`).
       - The block: placed on the floor (it needs a block under it; it pops off as an item if that goes), facing the player who placed it (`FACING`); its outline fits the figure. Any tool or a bare hand breaks it and it drops itself with the design it shows (loot table `blocks/colossus_trophy`, `copy_state`; pick-block gives the same design). Never burns; explosions can't break it (blast resistance 1200). The item is fireproof and never despawns (like the Rift Key).
       - **The drop:** in `CinderColossus.die`, with "Set in Stone" and for the same players (`victors`: the player credited with the kill, wherever they are, and every non-spectator within `BOSS_BAR_RANGE`, 40 blocks, each once), every one gets their own trophy of `ColossusTuning.DROP_DESIGN` (**1**; any is fine, since players can turn it to any pose), **straight into their inventory** with the item pickup sound (`ColossusTrophies.giveTo`). If it doesn't fit (inventory full), it's dropped **1 block in front of them** (the way they face, at their feet's height; at their feet if a block is there or in the way: `dropInFront`); a player who's dead (waiting to respawn) gets it dropped where they died (`dropFor`). A dropped one is kept for them: only they can pick it up (`setTarget`), invulnerable (fire, lava, explosions, cactus), never despawns, 1 s pickup delay. Never for `/kill` or a showcase golem. (The Admin Sword's one-hit kill counts: when a boss survives its hit (holding at a stage's end, changing stage), it dies anyway by that player's hand, so every boss's advancement, trophy and XP come (the user, October 29: "the admin sword should still give me the achievements for the boss fights"; until then it fell back to `/kill`, which never gives them).). Checked headlessly (`ColossusGameTest.trophyForEveryPlayerInRange`: into the inventory, nothing dropped; `trophyDropsInFrontWhenInventoryFull`: full inventory, facing a block, dead; `noTrophyForKillCommand`).
       - API for the showcase (`boss/trophy/ColossusTrophies`): `DESIGNS` (a `List<Design>`, design 1 first), `count()`, `get(int number)`, `Design.number()`, `Design.displayName()` (a translatable `Component`), `Design.nameKey()`, `Design.style()`, `Design.blockState(Direction facing)` (the figure faces `facing`), `Design.stack()`, `stack(int)`, `designOf(ItemStack)`, `giveTo(ServerPlayer, int)` (the boss's reward), `dropInFront(ServerPlayer, int)`, `dropFor(ServerPlayer, int)`.
     - **Spawn eggs** for its minions [built]: "Stone Golem Spawn Egg" and "Lava Golem Spawn Egg" (Dross creative tab; colours in `DrossColors`, "Boss"). An egg minion is wild: it doesn't crumble, despawns when you walk away, and an egg lava golem waits for you (it lights its fuse only within 2.5 blocks).
     - **The lairs** [built] (`boss/lair/`; numbers in `LairTuning`): **one in every group of 3 Cinder Wastes patches, out forever** (the boss-site planner, step 12; the user's rule, October 16: "of the nearest 3, one has a Colossus, then the next nearest 3, one of those, etc."). The volcano's own fit test (`LairFinder`, plugged in by `LairSetup` with `BossSites.setFinder(COLOSSUS_LAIR, ...)`: Cinder Wastes high ground where the rim can rise its full 20 blocks with 4 to spare, a walkable way in) picks each group's patch. A lair is built **the first time a player comes within 384 blocks** (`BUILD_RANGE`): every 40 ticks the Dross players' positions go to a background thread that asks the planner for lair sites near them; an unbuilt one is queued (one at a time), its chunks load with tickets while the heights are worked out in the background, then it's planned from the real ground and built a piece at a time (a row of the cone, a rivulet...), at most about 40 ms of work each tick (`LairTuning.STEP_MILLIS`, like the hub's building until November 4, 2026); the lava's work (placing it, walling it in, clearing what burns near it) always gets one tick of its own, so lava is never left half walled in. A typical build is about 130-500 ms of work over 4-12 ticks; the log gives each kind of work's time and the longest tick (about 40-55 ms; before October 18 a build came in 8 big steps and its longest tick took about 70-515 ms). Building a piece at a time gives exactly the same blocks as all at once (`SteppedLairGameTest`). A half-built lair is finished when the server stops, and nobody is sent to one before it's done. Saved per lair by its patch (`ColossusLairData`, `data/dross_colossus_lairs.dat`), so a patch never gets two. (Until October 16 there was one lair per world: the furthest of the nearest Cinder Wastes high ground in three directions from the hub.) Each lair is a **volcano** (about 40 blocks above the arena floor): a jagged crater rim with smoke and embers, 4 contained lava rivulets and pools at its foot (where a rivulet cuts under or beside a natural lava pool on the flank, the space it opened next to that pool is filled with rock again, so the pool can't pour out either: a leak the headless check found on some seeds, fixed October 18), a 9 x 8 cave mouth with obsidian teeth narrowing to a 5 x 6 passage; the way in from the land never steps more than 1 block (planned as a staircase in `LairShape.approach`; on steep land a rock ramp runs out to meet the land, and only as a last resort the mouth faces another side); inside a 41-wide obsidian floor with magma, lava under the floor behind sealed orange-glass fissures, about 30 obsidian stalactites, no reachable lava. The Colossus **rises when a player steps onto the floor** (not on Peaceful; since November 9, 2026 only a player whose Blind Oracle quest has reached it, and the cavern is warded against the others: step 19); **once beaten (any death, `/kill` too) it never comes back** and that lair stays empty (the user: "do not include respawn feature"; a boss removed without dying, on Peaceful, isn't beaten). No natural spawns inside. `/dross goto lair colossus` goes to the nearest lair's entrance (it says it's looking, builds the lair first if needed and teleports once it's ready, never onto a half-built volcano; gives up after 5 minutes). `/dross goto biome` never lands where a lair stands or is planned. Previews: `boss-previews/cinder_wastes/cinder_colossus/lair_outside.png`, `lair_cutaway.png`.
     - Not built yet (later): the golem floor of the Fire Necromancer's tower (Parked), other loot (a Cinder Heart for the Magma Wand, Parked?), the user's "boss revive" feature (lairs have no respawn now), and boss progression with Quest.
   - **The fight: the user's notes** (a record of what was asked for):
     - First notes: deep, rumbling, grinding stone sounds. Stage 1 (dormant shell): it throws cobblestone (thrown cobblestone **never places blocks**) and slams the ground; the volcano on its back is for **long-range attacks**. Halfway through stage 1 the volcano **erupts** and lava pours over its body. Stage 2 (lava core), when the shell breaks: faster, angrier and more dangerous; **every hit sets you on fire**, a **temporary fire trail**, the bigger volcano **erupts all the time**. **On death it cools into an obsidian statue.**
     - The request it was built from (kept as a record): a spawn egg in the Dross creative tab and `/dross boss summon colossus`; `/dross boss arena colossus` builds a placeholder arena around you (a flat circular floor about 30 blocks wide, of red nether bricks and similar blocks). A custom-drawn boss bar (vanilla bars have no orange), shown only to players within about 40 blocks and hidden when they leave: Shell obsidian purple, Cracking obsidian purple with glowing orange lines, Lava Core lava red. Three phases (thresholds as labeled constants): **Shell** (100% to 60%, slow and heavy: thrown cobblestone chunks that never place blocks; a ground slam with little or no damage that knocks players far away; a charge of about 10 blocks in a straight line, gorilla-style on all fours, head first); **Cracking** (60% to 35%: the shell visibly breaking with lava showing through, a bit faster and more aggressive, the Shell attacks plus a volcano attack of 2 lava blobs landing near the player, not on them, each making a roughly circular temporary lava pool at most 3 blocks out that never spreads, disappears after about 30-50 seconds and never destroys chests or other important blocks, and 3 small stone golems (about 1 block tall) summoned in front, left and right; at 35% the shell-breaking animation plays and it can't be hurt during it); **Lava Core** (35% to 0%: faster, angrier, more dangerous; every hit sets you on fire; a fire trail behind its charge lasting about 4-5 seconds; lava golems with 5-10 health that set you on fire and explode after a few seconds if not killed). On death the cooling animation into an obsidian statue; no drops for now; about 300 health; deep rumbling, grinding stone sounds. A purple challenge advancement for defeating it, to the player who kills it and every player within the boss bar's range when it dies. All tuning numbers as labeled constants.

9. **The Rat King** (Boss area, `com.reg21meme.dross.boss.ratking`) [design picked and built: **Gnawrick, build 1C**; his fight built and tested in-game by the user (October 2026)]: one of the **Plague Necromancer's** three servants. A giant rat standing upright, lean and sly, about 1.5 blocks wide (with his cape and staff), about 1 block deep (plus his tail) and 3 to 4 blocks tall, holding a staff in one hand, wearing a crown and a red cape. The user asked for **only the looks** first (October 14, 2026), then **original sounds** (below). Made by the Python generator in `tools/ratking/` (its README; the general process is `BOSS_GUIDE.md`), previews in `boss-previews/blightwood/rat_king/` (the rats in `rats/`, the sounds in `sounds/`, round 1 in `round1/` with its in-game screenshots).
   - **Round 1** (six designs, archived in `tools/ratking/ratdesigns/round1/` and `boss-previews/blightwood/rat_king/round1/`; the user's notes: fur leaning grey and grey-green; the Plague Necromancer's colours, poison green, decaying red and bone beige, never the Dross blue): 1 **Gnawrick** (sewer grey-green, a small three-point crown cocked to one side, a ragged blood-red cape, a twisted staff with a bony claw clutching a glowing green orb; the sly hunch, drumming fingers, tiptoe creep), 2 Lord Squeakley (pompous royal, monocle), 3 Pied Usurper (piebald, the Pied Piper's pipe), 4 Pale Prophet (albino plague priest, candle crown, censer), 5 Old King Knot (ancient elder, a cane topped with a knot of tails), 6 Tin-Can Tyrant (scrappy brute, eyepatch, a giant fork). **The user picked No. 1, Gnawrick, as the main design** and asked for round 2: his variations with different widths and depths (same height); the curled-up sleep (on the ground, then the staff pick-up as he gets up: "I like the staff moves when he gets up"); his ears never through the staff, and in the sleep the staff never through him or the floor; the burrow's dirt mound where his head goes in, not where he stands (he goes in at an angle).
   - **Round 2: Gnawrick in seven builds** (archived in `tools/ratking/ratdesigns/round2/` and `boss-previews/blightwood/rat_king/round2/`; his look and posture, so the same height; signs said "No. 1A" ... "No. 1G", "Gnawrick", the build): **1A** the original, **1B** skinny (narrow and thin all over), **1C** broad shoulders (a wide chest and shoulders, thicker arms), **1D** barrel chest (a deep, round chest and belly), **1E** potbelly (narrow shoulders over a big round belly), **1F** hulking (wide and deep all over, thick arms and legs), **1G** hunchback (a narrow body with a hunched upper back under his cape). Every build: sleeps curled up on his side, the cape on the ground, the staff lying beside him where it clears him and the floor (searched for each build, `staff_bed`); a staff guard (`tools/ratking/ratkit/guard.py`) tilts or slides the staff in his fist, frame by frame, just enough to keep it out of his ears, head, crown, body and cape and above the floor; a clipping check (`ratkit/clip.py`) runs on every animation of every build.
   - **The pick: 1C, broad shoulders** [built] (`tools/ratking/ratdesigns/gnawrick.py`, the only design built; id `gnawrick`, sign "No. 1C"; previews `boss-previews/blightwood/rat_king/ratking_1c_gnawrick_*`). The user's notes on round 2, built in: (1) the rage's free (left) arm used to swing through his head: now his fist goes up out to his left (fingers curled on their own bone, `fingers_l`) and pumps in the air with every stomp, then shakes as he screeches; (2) the staff smashes the ground: he lifts it beside him and slams its foot down just in front of him (dust and green sparks there, `DrossColors.RAT_KING_SLAM_SPARK`, at the generated `slamForward`/`slamRight`); (3) his fist holds the staff the way a hand grips a stick: `rig.grip_across` turns the hand so the shaft runs across the knuckles; (4) the death's cartoon X's only on the front of his face; (5) the staff's head all green (the claw round the orb was bone white). The user also picked **train whistle 1** for the rage.
   - **Animations** (every design, `animation.rat_king.*`): **sleep** (curled up; eyelids shut, slow breathing, the mod floats Zzz up from his head: particle `dross:zzz`), **wake** (startles, looks round, stretches and yawns, squats to pick his staff up off the ground, stands), **idle** (breathing, shifty glances, a sniff, a blink, drumming fingers), **walk** (on tiptoe, on the spot in the showcase), **burrow** (glances round, crouches low over a spot about a block in front of him and claws at it with his free hand, his staff planted beside it, dirt flying; hops up and over head first and slides down the hole at a steep angle, his whole body through it; the dirt mound stays: `burrowed`), **popup** (a hole opens under him, his nose and ears poke up out of it, he springs straight up out of it, his staff following him and his tail trailing out of the hole, and lands in place, his crown bouncing; the user saw the first version, which came up 14 units ahead and hopped back, as "going backwards"), **rage** (trembling fists, a stomping tantrum, eyes turn glowing red, steam blows out of his ears in puffs while a train whistle blows, a screech, a staff slam; he stays red-eyed until he sleeps), **death** (clutches his chest, wobbles, stiffens and falls flat on his back like a plank, staff clattering down, crown landing on his belly, tongue out, cartoon X eyes popping, legs stuck up in the air, a foot twitching; `dead` holds it). The eyelids, X eyes, tongue and dirt hole are built hidden inside the head or under the ground and slid out by the animations; the dirt hole is sunk deeper than its tallest clod and is only drawn while he burrows, is under the ground or pops up (`RatKingRenderer`), so a knockback never shows it (the user saw it under him); the burrow's hole (`parts.HOLE_FORWARD`, 14 units in front of his feet, where his head goes in) is sized to his belly, the pop-up's sits under him (`popupHoleForward`); the timings the particles and sounds need are in the generated `RatKingDesigns`.
   - **The rats** (`dross:rat`, about 0.65 blocks long; `dross:enraged_rat`, a **separate, scarier breed** (the user's answer), about 1.4 times bigger with glowing red eyes, bristles and fangs), idle and run each (`animation.rat.*`): regular R1 Sewer Rat, R2 Black Rat, **R3 Plague Rat**, R4 Hooded Rat; enraged E1 Bristleback, E2 War Rat, **E3 Plague Ravager**, E4 Ghoul Rat. **The user picked the Plague Rat and the Plague Ravager** (round 1) and asked for their green spots on both sides: the Plague Rat's pustules are now three mirrored pairs on its flanks and two down its back; the Ravager's glowing boils are mirrored pairs on its cheeks, shoulders and haunches and a pair beside its spine, its drool in the middle of its jaw. The other six were dropped (archived in `tools/ratking/ratdesigns/round1/rats_round1.py`, previews `boss-previews/blightwood/rat_king/round1/rats/`): each kind has one design now. **Spawn eggs** [built]: "Plague Rat Spawn Egg" and "Plague Ravager Spawn Egg" (Dross creative tab, spawn eggs group; colours in `DrossColors`, Boss): a rat that isn't a showcase rat wears the pick of its kind (`Rat.DEFAULT_DESIGN`), wanders about (running when it moves) and squeaks; a wild Plague Rat never attacks (it flees when hurt), a wild Plague Ravager is hostile (see the fight). **The Rat King's spawn egg** [built] ("Rat King Spawn Egg", before the rats' in the spawn eggs group; colours in `DrossColors`): an egg king is a fighting king, asleep, like the summoned one.
   - **Sounds** [built] (the user's request: original, not from Minecraft; a train whistle when he gets mad; several versions of the attack sounds to pick from later): all 77 made from scratch by `tools/ratking/sounds.py` (`ratkit/synth.py`: voices with vowels, squeaks, a chime train whistle, knocks, thuds, whooshes, reverb), in `assets/dross/sounds/rat_king/`, `rat/`, `enraged_rat/`. The king: sly snickers, sniffs, muttering and a cackle (ambient, 4), hurt (3), the death's long squeal, a startled "eep"/"huh?!", a yawn, snores with a little whistle (every sleep loop), the rage's stomps, **three train whistles** (1 "choo-choo-chooo" timed with his steam puffs, 2 one long wailing blast, 3 a shrill toy train; `RAGE_WHISTLE` in `sounds.py` picks one: **the user picked 1**), screech and staff slam, footsteps, digging, the dive, the ground rumbling, the pop, picking up his staff, the thud (with a silly boing), the staff's clatter and the crown's clink. The mod plays them at the animations' moments (`RatKing.playActionSounds`, even for the silent showcase kings). **Attack versions for the fight** (not used yet): claw swipe (3), bite (3), staff strike (3), plague orb (3), summoning his rats (3), sonic screech (2), tail whip (2), plague breath (2). The rats: the Plague Rat's squeaks, hurt, death, tiny footsteps and bites; the Plague Ravager's growls, hissing snarls and gurgles, hurt screeches, death, hisses, footsteps and snarling bites. Listen in a browser: `boss-previews/blightwood/rat_king/sounds/index.html`; in the game: `/dross showcase boss_sounds ratking` (`command/RatSoundShowcase`) lists them all with [play] buttons.
   - **Showcases** (`command/RatKingShowcase`, `command/RatShowcase`, `command/RatSoundShowcase`): `/dross showcase boss_designs ratking` spawns him frozen with a sign (No. 1C, Gnawrick, broad shoulders); `/dross showcase boss_designs ratking sleep|wake|idle|walk|burrow|popup|rage|charge|die` (also clickable in chat; `charge` plays the spear charge on the spot) plays an animation on every showcase Rat King within 64 blocks; right-click plays one king's next animation, sneak + right-click: he dies. `/dross showcase rats` spawns the two rats on pedestals with signs (R3 Plague Rat, E3 Plague Ravager); `idle|run` switches them; right-click switches one. Showcase entities can't be hurt except by `/kill`, can't be pushed, never despawn.
   - **Code:** `boss/ratking/` (`RatKing`, `RatKingAction`, `Rat`, `RatKingEvents`, the generated `RatKingDesigns`, `RatDesigns` and `RatKingSounds`; `client/`: models, renderers with the glow and rage (red eyes) layers and the marker-bone tracking for the particles, `ZzzParticle`), entity types `dross:rat_king`, `dross:rat`, `dross:enraged_rat`, the sound events (`registry/ModSounds`), the three spawn eggs (`registry/ModItems`), GameTests `RatKingShowcaseGameTest` and `RatKingFightGameTest`.
   - **The fight** [built, tested in-game] (`RatKing`, `RatKingAttackGoal`, `RatKingBurrow`, `PlagueBall`, `PoisonCloud`; every number is a labeled constant in `RatKingTuning`; built from the user's request, October 2026):
     - **Getting one:** the "Rat King Spawn Egg", or `/dross boss summon ratking` (he appears asleep 14 blocks in front of you, facing you, just outside his wake range; closer if there's no room; not on Peaceful). `/dross boss arena ratking` builds a placeholder arena round you (`boss/RatKingArena`): a flat round floor of dirt with about a third coarse dirt in patches, 31 blocks across, the air cleared 15 blocks up (block entities left alone), gaps filled up to 6 blocks down; its chat message has a [Summon the Rat King] button. His home is the rat caves at the end of Blightwood's sewers (step 11): there he's asleep on his nest when you arrive, and once beaten he never comes back.
     - **Stats:** 250 health (200 until the boss buff of November 7, 2026: "Every boss: the rules" above), armour 6, shrugs off 60% of knockback, speed 0.33 (about 4.7 blocks a second) and 0.38 in the Rage (about 6.2; a walking player is 4.3, a sprinting one 5.6) (the user's request, October 16: "increase his speed and his staff attacks"; the first version was 0.30 / 0.36), steps up 1 block, notices players within 40 blocks, 40 XP, never despawns (except on Peaceful). **Fire and lava never hurt him** (the user, October 30: "make him fire resistant"; his entity type is `fireImmune`).
     - **Asleep and waking:** he starts curled up asleep (Zzz, snores). A player (not a spectator) within 12 blocks, or 8 while sneaking, wakes him, and so does anything that hurts him (that hit does no damage). He can't be hurt while he wakes up; then his boss bar appears and the fight begins.
     - **Facing** (the user's request, like the Colossus): he steers straight at his target when the way is clear (`boss/BossChase`), turns to it between, during and after his moves and all through the rage, turns to face it before he digs, faces the way he tunnels underground, and comes up facing it. Checked headlessly: 99.8% of a scripted fight (`RatKingFightGameTest.facesHisTargetMostOfTheTime`).
     - **Moves** (`RatKingAttackGoal`): between moves (a pause of 12 ticks, 8 in the Rage) he runs at his target (the `run` scurry, played as fast as he moves).
       - **How he picks a move** (the user's table, October 16: "the poison throw is used too often"; `FIRST_CHANCES`, `RAGE_CHANCES` in `RatKingTuning`; rolled each time he's free to pick; a move on cooldown or that can't be made drops out and the others share its chance; "run in" means he runs at his target and doesn't roll again for 2 s, `RUN_IN_TICKS`): within sweep reach (about 4 blocks) Sweep 100%; 5-16 blocks Charge 60 / Poison 25 / Run in 15 (Rage: 60 / 35 / 5); 16-24 blocks Charge 40 / Poison 30 / Run in 30 (Rage: 35 / 35 / 30); over 24 blocks or out of sight Run in 100%. Between about 4 and 5 blocks he runs in. (Before, he threw poison whenever it was ready at 5-24 blocks.)
       - **Spear charge** (5 to 24 blocks, line of sight and a clear-ish straight path; cooldown 5 s, 3.5 s in the Rage; the user's request): a 0.4 s wind-up (`charge_start`: he crouches with his staff levelled like a spear, turning to face his target); at its end he **locks his target's spot** and dashes in a straight line **to that exact spot** (no overshoot; `charge`: a fast low scurry, the staff held out like a lance) at **9 blocks a second** (11 in the Rage); the first thing in his way (never his rats, never creative players) takes **6** (8 in the Rage) with a small knockback (0.2) and he goes **straight into a staff sweep** if his target is in reach (6 + 9 = 15, Rage 8 + 11 = 19); if he misses he skids to a stop there (`charge_skid`) and can't act for 0.5 s, turning back to his target; a wall stops him (then the same recovery). His body faces the dash (excluded from the facing test, like the Colossus's gallop). Its own original sound (`entity.rat_king.charge`, two versions: a war-cry squeak and a rising squeal over scurrying claws). Previews: `boss-previews/blightwood/rat_king/ratking_1c_gnawrick_charge.png`.
       - **Staff sweep** (close): the staff swings flat in front of him (`sweep`): everything within 4.5 blocks in a 140-degree arc takes 9 (11 in the Rage) and is knocked back hard (strength 1.0, a sword with Knockback I is 0.9); cooldown 22 ticks (16 in the Rage; 30 / 22 before October 16). **His staff poisons** (the boss buff of November 7, 2026): the sweep and the spear charge's jab give Poison II for 4 s (5 s in the Rage). After the user's play test (October 15) it reaches 1 block further, hits 1 heart harder and knocks back further than the first version (3.5 blocks, 7 / 9, 0.6).
       - **Poison shot** (5 to 24 blocks, when he can see his target): he holds the staff out and flicks it (`cast`), and a clumpy brownish-green plague ball (`dross:plague_ball`) arcs from the orb, aimed a little ahead of a moving target; in the Rage a **fan of three**, 18 degrees apart; cooldown 70 ticks (50). It bursts into a **poison cloud** (`dross:poison_cloud`, 2.5 blocks round, 3 s, shrinking as it fades) that gives Poison I, topped up only when the poison is nearly out (`CLOUD_TOPUP_BELOW`), so standing in it is a steady Poison I (about 1 damage every 1.25 s; the first version re-hurt you every half second); never the king or his rats. **At a flyer** (the user, October 31: "the Rat King also attack flying things with his
         wand, sending the poison stuff at them"): something more than 3 blocks over him and off the ground
         (`AIR_TARGET_RISE`), out of his staff's reach, gets his plague balls whenever they're ready, within 32 blocks
         (`AIR_CAST_MAX`), thrown up at it; meanwhile he runs after it on the ground.
       - **Burrow and summon:** every eighth of his full health he loses (since the boss buff of November 7, 2026: at 250 about 219, 188 and 156, then the Rage at 125; in the Rage counted from the rage: about 94, 63 and 31; still three a phase as more players raise his health; every 25 of his 200 until then, every 30 and 20 until October 17; a big hit never skips one) he digs and dives into the ground. Under the ground (80 ticks, 50 in the Rage) he can't be hurt or targeted, and a trail of dirt moves over the ground as he tunnels towards his target (0.35 blocks a tick). Meanwhile his rats burst out of the ground in a ring 3 to 6 blocks round his target, one after another: **10, 12 and 14 Plague Rats** in the first phase's three burrows, **8, 9 and 10 Plague Ravagers** in the Rage's (`RATS_PER_BURROW`, `RAGE_RATS_PER_BURROW`, the user's numbers of October 17; 63 in a whole fight; before: 10 each and 7 each; one every 5 ticks, or a little faster when that many wouldn't all be out before he pops up: the Rage's last 10 come every 4), with **no limit** on how many of his are alive (the user's request after the play test; the first version called 7 and stopped at 14 alive). He pops up 4 blocks from his target, straight up out of a hole, facing it; no knockback or damage.
     - **The Rage** (at 50% of his health, 125 of 250; 40% until October 17; the health stops there and he can't be hurt while it plays): stomps, his fist pumping, red eyes, steam from his ears, train whistle 1, a screech and the staff smash. Then he's faster, hits harder, his moves come back sooner, he throws three balls at once, burrows more often for less time and calls enraged rats; his bar turns red.
     - **His rats:** summoned ones carry a `Master` tag, attack players, never despawn mid-fight and crumble when he dies or is gone; no drops, 1 XP. Plague Rat: 6 health, bites for 2. Plague Ravager: 9 health, bites for 3 and 2.5 s of Poison I (2 s until October 17; wild ones too). Wild ones (spawn eggs, `/summon`): a Plague Rat is harmless (it wanders and flees when hurt), a Plague Ravager is hostile.
     - **Boss bar** (shown to players within 40 blocks once he's awake): drawn by `DrossBossBars` from its generated texture (`textures/gui/rat_king_bar.png`, positions in `boss/client/RatKingBarArt`). Nine designs were made (`tools/ratking/bossbars.py`, each normal and Rage, full/half/low): 1 Crown, 2 Nose & whiskers, 3 Curling tail, 4 Fur edge, 5 Gnawed, 6 Sewer pipe, 7 Claw & orb, 8 Beady eyes, 9 Pipe & eyes. **The user picked 9**: option 6's sewer pipe with option 8's rat peeking over it, browner, no pink paws. Only 9 is kept (preview `boss-previews/blightwood/rat_king/bossbar-previews/option_9.png`): the other eight, their textures and previews and their showcase (`/dross showcase bossbars ratking`) were removed on October 18, 2026.
     - **Death:** his silly death; his rats crumble; he lies there 10 s, then vanishes in a puff of smoke. 40 XP and a trophy for every player who helped (below); no other drops. **"Down the Drain"** (`dross:down_the_drain`, "End the Rat King's reign beneath Blightwood.", the user's name; Quest's JSON, granted through `DrossAdvancements.grant`) goes to the player credited with the kill and every player within 40 blocks, never for `/kill`.
     - **Sounds** (placeholders until the user picks): the sweep `attack.staff_1`, the cast `attack.orb_1`, the cloud's burst `attack.plague_breath_2`, his call to his rats `attack.summon_1`, the rats' bites; the other attack versions stay in `sounds.json` to pick from.
     - **Headless tests** (`RatKingFightGameTest`): waking by distance (sneaking closer) and by a hit without damage, the rage stopping at 50%, burrows every 25 in both phases with 10 / 12 / 14 and 8 / 9 / 10 rats of the right kind (and none after the Rage's third), the speeds, the move table over 4,000 rolls (every share within 1.5 points), the charge (locks the spot at the end of the wind-up, reaches it at the right speed, 6 + 9 and 8 + 11, the miss's recovery, a wall stopping him, the cooldowns), one ball then three, the cloud's poison (brief, steady, never the rats), facing, the Ravager's poison bite, wild rats, rats crumbling with him, "Down the Drain" (not for `/kill`), the boss bar's range, the arena.
   - **Trophies** [built, tested in-game] (`boss/ratking/trophy/`, copying the Colossus trophies, step 8): `dross:rat_king_trophy`, a 1x1x1 decorative block, a miniature of him (his real model and textures on the trophy's own 256x256 texture, `textures/block/rat_king_trophy/`), no base except a dirt mound under No. 4, his orb and crown gem glowing full-bright, light level 4. Ten candidates were made (1 Fast Asleep, 2 Rude Awakening, 3 Sly Schemer, 4 Staff Sweep, 5 Plague Flick, 6 Tantrum, 7 Ground Pound, 8 Down the Hole, 9 Pop Goes the King, 10 Belly Up; previews kept in `boss-previews/blightwood/rat_king/trophies/candidates/`); **the user picked candidates 1, 6, 7, 9 and 10**, which are the game's five designs (a `design` block state, in the order of his fight): **1 Fast Asleep** (curled up asleep, staff beside him; little Zzz), **2 Tantrum** (screeching, fist in the air, red eyes; steam puffs), **3 Ground Pound** (the staff smash, red eyes), **4 Pop Goes the King** (bursting out of a dirt mound, arms flung up), **5 Belly Up** (flat on his back, legs up, X eyes, crown askew). Made by `tools/ratking/ratkit/trophies.py` (`build.py --trophies-only`; `--candidates` redraws the ten's record): held GeckoLib animations `animation.rat_king_trophy.design_<n>`, two model copies (`geo/block/`, `geo/item/rat_king_trophy.geo.json`), the generated `RatKingTrophyModels` (scale, outline box, glow, red eyes, light, particle spots), previews `boss-previews/blightwood/rat_king/trophies/trophies.png`.
     - Exactly the Colossus trophy's rules: placed on the floor facing the placer (needs a block under it), any tool or a bare hand breaks it and it drops itself with the design it shows (pick-block too), never burns, blast resistance 1200; the item shows the 3D figure, is fireproof and never despawns, its tooltip "No. N: name" and the gray hint. **Right-click** turns it to the next pose (1 > 2 > 3 > 4 > 5 > 1; main hand, sneak with an item to skip, not in adventure mode) with a wooden click, a rat squeak and a puff of green dust. Now and then: a green glint at the orb, Zzz (1), steam (2), green dust at the staff's strike (3), a dirt crumb at the hole (4).
     - **The drop:** when he dies, with "Down the Drain" and for the same players (the player credited with the kill and every non-spectator within 40 blocks), each gets their own **design 5, Belly Up** (`RatKingTuning.TROPHY_DROP_DESIGN`; they can turn it to any pose) straight into their inventory; a full inventory drops it 1 block in front of them, a dead player gets it where they died; a dropped one is kept for them, can't be destroyed and never despawns. Never for `/kill` or a showcase king. The give/drop logic is shared with the Colossus (`boss/trophy/TrophyRewards`).
     - Dross tab: the five in the trophies group after the Colossus's. `/dross showcase trophies ratking` (`command/TrophyShowcase`) places the five in a row on pedestals with signs; running it again replaces the row. Headless tests: `RatKingTrophyGameTest`.
   - Not built yet: the final attack sounds (the user picks). (Where he lives: the rat caves, step 11.)

10. **The Rage Wand** [built, tested in-game; its teams (October 16) not yet] (Boss area, `boss/rage/`; every number in `RageTuning`): a creative-only test tool (the user's request, October 2026: "a basic item… the rage wand… a creative mode only staff so don't worry about adding a cure").
    - **The item** (`dross:rage_wand`, `RageWandItem`): in the Dross tab after the Admin Sword (weapons and tools), no recipe, stacks to 1, an original texture (a charred shaft, a corded grip, a glowing crystal in its team's colour: five textures `rage_wand_<team>.png` from `tools/ragewand/draw.py`, picked by the item model override `dross:rage_team`), a gray tooltip with its team and a hint. Like a sword it doesn't break blocks in creative.
    - **Teams** (the user's request, October 16; `RageTeam`): **right-click** (any use) changes the wand's team: **Blue → Red → Green → Yellow → Purple → Blue** (saved on the item; a new wand is Blue), with a small click and "Rage Wand: <Team> team" above the hotbar in the team's colour (`DrossColors.RAGE_TEAM_*`).
    - **Hitting a mob** with it never damages or knocks it back; it gives the mob **Rage** (`dross:rage`, `RageEffect` in `registry/ModEffects`: infinite, no cure, milk doesn't remove it, its swirl hidden) **and the wand's team**; hitting it again with another colour switches its team (red, then purple, makes it purple). A short growl and a burst of team-coloured dust, and a puff of it over the mob every second while it lasts (no glowing outline: "not for now"). Players can't be raged (but its hit puts another player on its team, below). It refuses (a click and a puff of smoke) mobs with no AI (showcase entities) and the hub's survivors (they can never die, so their fight would never end). **The Wither and the Ender Dragon can be raged** (the user, October 30: "can't use the rage wand on the Wither, change that, also with the Ender Dragon"): both refuse every effect, so the Rage is put on them by force (`Rage.enrage`); the Wither had no attack-damage stat, so the Rage gave it the headbutt, which outranked its skulls, and it only floated at its enemies; now it shoots its skulls at them (`RageAi.headbutts`); the dragon was refused (it has no goals, flying by its own phases, which only go for players round the End's middle): raged with an enemy of another team in sight it's flown at it (`RageDragon`, numbers `RageTuning.DRAGON_*`): it charges through it (its head and neck hurt, its wings knock aside), flies on 30 blocks past and 12 up, turns and charges again, and every 3.5 s spits its fireball (the lingering cloud) at it when it can see it within 64 blocks; with no enemy near it circles over where it was raged, 24 blocks round and 14 up (`DRAGON_CIRCLE_*`; the user, October 30, "the Ender Dragon doesn't attack anyone": away from the End its own phases fly it off round the world's middle, 0 0, far from its enemies), and it finds its enemies through walls (it flies through them, its body often half in one). **The Dross trader can be raged** (the user, October 30: "I want to be able to affect the trader with the Rage Wand"; until then he was refused with the survivors): he headbutts like a wandering trader, and beaten down to half his health he teleports home and heals as always, which ends his fight.
    - **Players on teams** (the user, October 30: "I want to be able, using /dross, to assign @ a player name or @s etc. ... the player's colour so they can fight alongside or against mobs"; `Rage.setPlayerTeam`, `boss/rage/RageCommands`, World site wires them): **`/dross rage team <targets> <blue|red|green|yellow|purple>`** puts any players and mobs a selector finds (`@s`, a player's name, `@p`, `@a`, `@e[type=zombie,distance=..10]`...) on that team (a mob raged onto it as by the wand's hit), **`/dross rage clear <targets>`** takes them off (a mob's Rage gone too); the wand's hit on another player puts them on its team. A player can't have the Rage itself, but on a team they're in the fight (`Rage.inFight`; saved on them, kept when they die): the raged mobs of other teams go for them like any enemy (in survival or adventure: a player in creative or spectator mode is nobody's enemy, whatever their team, `Rage.areEnemies`; the user, October 30, the Huntsman "even seems to attack me in creative"), the bosses too, their own team's never do, and no blow (an arrow, a boss's slam...) between them and their teammates hurts; a puff of their colour over them now and then, like a raged mob.
    - **Seeing the teams** (the user, October 30: "particles come out from mobs when you hold the Rage Wand, to see what team they are on more easily"): holding the wand (either hand), every raged mob and every other player on a team within 64 blocks gives off specks of its team's colour all over its body every 4 ticks, which only you see (`RageEvents.showTeams`, `RageTuning.WAND_SHOW_*`).
    - **Many at once** (the user, October 31: "think about ways how we can mass infect mobs with rage: the Rage Wand is nice but it's slow, one by one; maybe a rage bow? or a spell?"; `RageBurst`, numbers `RageTuning.WAND_BURST_*`, `BOW_BURST_RADIUS`, `BURST_*`): **the Rage Burst**, the wand's **sneak + right-click**: every mob within 8 blocks of what you're looking at (a mob or a block up to 48 blocks off) is raged onto the wand's team at once, a beam of its colour running out to it, rings of its colour rolling over the ground and a roar, "Rage Burst: N raged onto <team>" on the action bar, then the wand rests a second (right-click alone still changes its team). **The Rage Bow** (`dross:rage_bow`, `RageBowItem`; creative-only, in the Dross tab after the Moonsilver Spear; drawn by `tools/ragewand/bow.py`: a charred recurve bow laid out like Minecraft's, its string, crystal and arrowhead a second layer tinted with its team's colour): it needs no arrows; where its arrow lands every mob within 5 blocks is raged onto the bow's team (a player it hits goes onto it), no damage; its arrows trail their team's colour; sneak + right-click changes its team. Headless test: `RageGameTest.burstRagesEveryMobAround`. **A hitscan gun since November 2** (the user: the arrows dropped and were slow, "make it a gun ... instantly and shoot fast, so a hitscan"): right-click fires at once along where you look (`RageBurst.aim`: the first living thing whose box, grown by `AIM_SLACK` 0.5, the line passes through, up to `BOW_REACH` 96 blocks, or the first block), a beam of its colour out to it, every mob within 5 blocks of what it hit raged (no roar each shot), a player hit put on its team; held, it keeps firing every 4 ticks (`BOW_FIRE_TICKS`); no arrows at all now. The wand's burst aims the same way. Headless test: `RageGameTest.hitscanAimFindsWhatsOnTheLine` (the zombie on the line, one 0.7 off it, never one behind a wall).
    - **The bedrock arena sees across** (the user, October 31: "in the arena mobs have infinite vision of other raged mobs on the other side of the arena", its far ends 89 blocks apart, past the 40-block reach): inside a bedrock test arena a raged mob counts every raged enemy in the whole arena as in reach (`Rage.inRange`, `Rage.arenaOf`, `RageTuning.ARENA_RAGE_RANGE`) and tracks and finds paths that far (`ARENA_FOLLOW_RANGE`); it still has to see it, so with the walls between the sections closed each keeps to its own.
    - **The dragon's and the warden's bars** (the user, October 31: "I wanna see the ender dragon health bar now only when the rage wand is active, same with warden ... basic is fine"): a raged Ender Dragon or warden shows Minecraft's plain boss bar (its name and health; the dragon's pink, the warden's blue) to players within 96 blocks while it's raged and alive (`RageBars`, `RageTuning.BAR_*`); it leaves every screen when the mob dies, is gone, loses its Rage or stops ticking. A dragon of the End's own fight keeps the End's bar and gets no second one.
    - **Team fights:** a raged mob **never targets, chases or hits its own team** (friendly blows do no damage either). **The team beats natural enmity** (the user, October 17): an iron golem and a zombie, or a pillager and an iron golem or villager, on one team leave each other alone. When a mob joins or switches team (the wand's hit, a boss's minions joining or moving with it, a reload), it and every raged teammate within 48 blocks (`SETTLE_RANGE`) drop each other at once (`Rage.settleTeam`: the target and the target goal that picked it, a neutral mob's anger, a warden's anger, hurt-by and last-hurt, the brain's attack target, anger, hurt-by and walk target, and the chase), so a fight two mobs started before they were teammates (one coloured a few seconds after the other) ends the moment they are; as a safety net every raged mob checks every 10 ticks (`TEAMMATE_CHECK_TICKS`) that it holds nothing against a teammate and that no target goal of its own is stuck on a refused target. (Until October 17 a target held from before was never dropped: a blue golem and a blue zombie kept chasing and swinging at each other, harmlessly, until another team's mob came.) It goes for the nearest raged mob of **another team** within **40 blocks** (`RAGE_RANGE`) that it can see (since October 30; one already in its fight it follows round corners), the next nearest when that one dies; while it has an enemy-team mob near it ignores players, even one who hits it; with none near it behaves normally towards everything except its own team (players, mobs that aren't raged). **Teams are permanent** (the user: "they stay their team forever: this is a creative-only test item"): the Rage and the team never wear off, and they survive a reload. A Rage given by `/effect` has no team and fights nobody. (Until October 16 it was a free-for-all and the last one standing calmed down after 10 s.)
    - **The user's rule: no new animations**, "all old Minecraft principles apply": every mob fights with its own vanilla attack and walk (zombies swing, skeletons shoot, creepers explode, golems smash; neutral mobs get angry; slimes and magma cubes hurt by touch). Mobs with no attack of their own (cows, pigs, sheep, chickens, villagers, horses, llamas, snow golems, wandering traders; also rabbits, goats and frogs) **headbutt**: 2 damage (1 heart) every second within reach. Brain-driven mobs (piglins, hoglins, zoglins, axolotls; villagers, camels, sniffers, allays) are best effort; **the warden** gets more care (`RageAi.wardenAttack`; the user's bug of October 18: a raged warden ignored a raged Rat King of another team, even when he hit it after his burrow): its brain roars before it fights, its roar only starts while it has no attack target, and it stays "about to roar" while it has a roar target, so a roar target picked just before the Rage set its attack target (the king coming out of the ground) left it standing still for ever; now a roar already going is turned on its enemy and finishes, any other roar target is dropped, and its anger at its enemy is raised again whenever it falls under "angry" (Minecraft drops a target the warden isn't angry at); a roar target on a teammate is dropped like its other grudges; bats and squid can't chase; ghasts and phantoms are untested.
    - **Bosses** (`RageLeader`): raging the Cinder Colossus makes an idle one fight; raging a sleeping Rat King wakes him; raging an Emberdactyl (the adult or its young) wakes it, and raged on two teams the adult and the young fight each other in the air (step 16). They fight raged mobs with their own moves (their blows, rocks, lava, plague balls and clouds hit raged enemies). Their minions already alive, and every golem or rat they summon while raged, **join their team** (re-raging a boss moves its minions to the new team; a minion hit separately with another colour joins that team instead): they fight the other teams and never their master or their own team.
    - **Headless tests** (`RageGameTest`): cycling the team by use; a mob taking the wand's team and switching on a re-hit; two teams fighting, never their own team (teammate blows do no damage); a blue iron golem and a blue zombie calm side by side for 10 s (no target, anger or hurt-by against each other, no damage); the golem turning blue and fighting the zombie, then the zombie turning blue: both let go within 10 ticks and stay calm, and a hurt-by slipped in behind the Rage's back is dropped within 10 ticks (the safety net); a red iron golem coming: both blues go for it, and once it's gone they stay calm with each other for 5 s; a blue pillager and a blue iron golem calm for 10 s; the last team standing keeping its Rage and team; raged zombies ignore a player; the wand does no damage and its Rage is infinite; milk doesn't cure it; a raged pig headbutts a raged cow for 2; a raged villager headbutts; a raged Colossus's golems and a raged Rat King's rats join their teams; the Rage and the team survive a save and load; a raged warden whose brain has just picked its enemy to roar at still fights and hits it (`ragedWardenFightsAfterItsRoar`), and a raged warden hits a raged Rat King of another team again after his burrow (`ragedWardenFightsTheRatKingAfterHisBurrow`); `/dross rage team <player> red` puts a survival player on Red: a raged Blue zombie goes for him, a raged Red one never does, and he and it can't hurt each other; in creative he's nobody's enemy; `/dross rage clear` takes him off; the trader, the Wither and the Ender Dragon can be raged, neither of the last two headbutts, and a raged dragon with an enemy near charges at it (`playersFightOnTeams`).
    - **The Wither's side heads and the warden's grudges** (the user, October 31: a raged Wither and a raged warden on one
      team "still attack each other"): the Wither's two side heads pick their own targets (any living thing near that
      isn't undead, with no target event for the Rage to stop), so every tick a side head aimed at its own team (or at
      anything but an enemy while it has one) is turned on its enemy or let go (`RageAi.witherHeads`); a raged warden's
      anger rises with every vibration (a teammate's steps, the blasts of its own team's Wither's skulls), so every tick
      (not only every 10) it lets go of any anger, attack or roar target on its own team (`RageAi.wardenOffTeammates`).
11. **The sewers under Blightwood and the rat cave** [built, not yet tested in-game] (Dimension area, `dimension/sewer/`; the Rat King's part is the Boss area's, `boss/ratking/lair/`; the user's requests, October 2026): the Dross's first underground areas, kept to the sewers. New worlds only (the mod isn't published, so no old-world support).
    - **Where they go** (the boss-site planner, step 12): Blightwood's patches are taken nearest the hub first, in groups of 3; in every group **one patch gets the Rat King's sewer** (the network with his rat cave), and **each of the other two gets a regular sewer with a 1 in 2 chance** (`REGULAR_SEWER_CHANCE` 0.5, a seeded roll), if one fits; never more than one network in a patch. Both are structures placed by the planner (`dross:boss_site` placement, `structure_set/sewers.json` and `rat_cave.json`), so `/locate` can't find them: use `/dross goto sewer`, `/dross goto lair ratking` or the API. A maze shrinks to fit its patch (`MAZE_FILL` 0.8 of the room, at least `NODES_SMALLEST` 16 junctions; a group's roomiest patch gets the smallest form if nothing else fits). `SewerPlanner` seeds its randomness from the world seed and the chunk only, so the planner's fit test and the generated network are identical.
    - **The maze** (`SewerPlanner`): junctions on a 10-block grid, grown from the middle hall (or the rat cave's doors) by carrying on from the newest junction or branching off an older one, then extra loops (at least 2): long winding corridors, side branches and dead ends; junctions are plain crossings, pillared brick rooms with drains, or rough natural caves (tuff, deepslate, mud, stalactites). Main tunnels (5 wide, arched, a sewer-water channel down the middle, a thin copper pipe on the wall) run from each entrance to the hall or the cave; side tunnels are 3 x 4, dry, with cobwebs; iron grates; stone and deepslate brick floors with Sewer Sludge patches. At least 16 blocks of rock over every tunnel, all below y 58.
    - **A regular sewer**: rats only, no king, **3 pipe entrances** (the user's count; `PIPES_MIN`/`PIPES_MAX`, `SewerPipePiece`): Mario-style pipes of waxed oxidised copper (green, streaked and banded) standing 4 blocks out of the ground, a 7-wide rim round a 5-wide body and a 3 x 3 opening, a stone collar and stone-brick steps up to the rim; you drop down the copper shaft (34-58 blocks measured) into a 5 x 5 pool 4 deep that breaks the fall, and a ladder runs up the inside wall (about 15-25 s to climb). **Glow lichen** here and there on its walls (`LICHEN_TUNNELS` 0.035).
    - **The Rat King's sewer** (the user picked all four of these looks): **one grand entrance** (`SewerGrandPipePiece`): a huge copper pipe, its 11-wide rim shaped like his crown (bright copper points, tall and short in turn, each tipped with a glowing Blight Vent like his crown's green gem), bands of bright copper (**no gold blocks**: the user's request after playing it, October 16), 2 tattered red banners (his cape's colour), 5-wide steps; a 5 x 5 drop into a 7 x 7 pool 5 deep, a ladder out. **Poisoned ground** within about 16 blocks (wobbly edge): coarse dirt, sludge puddles (never fewer than 8 sludge blocks, `POISON_SLUDGE_MIN`), dead bushes, 5 rat nests (bone heaps with carpets), cobwebs, gnawed fences; nothing grows over it (`dross:not_near_sewer_entrance` keeps Blightwood's ponds, logs, giant mushrooms, Gloomcaps and Sporepods 26 blocks from it and 14 from a regular pipe). **A green glow and spores**: the new **Blight Vent** block (`dross:blight_vent`, light 12, breathes poison-green spores; original texture; end of the Dross tab's blocks group): on the crown's tips, 4 in the shaft wall under the rim, 4 in the pool room, 3 in the poisoned ground. **The royal road**: the main tunnel from the entrance to his cave (about 6 junctions): a deepslate floor, red banners and lit green candles on both walls, bone piles, raw gold and gold coins (light weighted pressure plates). No rough caves or water channel on it. **No carpet** (the user's request after playing it, October 16: a red runner from the entrance to his nest showed the way through the maze).
    - **Green sewer water**: ordinary water in its own underground biome, **`dross:sewers`** ("The Sewers": water `DrossColors.SEWERS_WATER` 0x56602A, murky green, never vanilla blue; thick green fog, drips and plinks; Blightwood's features and ores), from 10 blocks under Blightwood's ground and only below y 64, through the multi-noise `depth` slot driven by `dross:climate/sewer_depth`. The surface biome map is unchanged (any lookup at y 64 or above returns the surface biome).
    - **Sewer Sludge** (`dross:sewer_sludge`): a murky brownish-green mud (original texture, randomly rotated; mud and slime sounds pitched down), a full block you sink 2 pixels into; it slows walkers to about 0.65 of their speed (soul sand 0.4); a shovel mines it; in the Dross tab's blocks group (then the Blight Vent); preview `block-previews/sewer_sludge.png`.
    - **The rat cave** (`RatCavePiece`, only in the Rat King's sewer): the final chamber all its main tunnels lead to, about 40 across and 14 tall under a rough dome; copper pipes along its wall and ceiling pour water into floor drains (the floor never floods), one oozes sludge; Sewer Sludge patches over about a quarter of its muddy floor; 24 stalactites, 5 Gloomcaps; brick paths from each door, the arrival pad at a side door (off the royal road). In the middle **his nest** (carpets in sewer colours on a heap of wool, a 3 x 3 top) and **his hoard** (about 80 blocks: about 70% `dross:duskstone_gold_ore`, 30% gold blocks). **Lit** (the user's pick): lit green candles round the nest (10 spots) and on 5 gold heaps, and glow lichen on the walls (`LICHEN_RAT_CAVE` 0.05).
    - **Light levels**: glow lichen 7, a lit candle 3 per candle (3-12), Gloomcap 6, Blight Vent 12 (only at the grand entrance). Rats may spawn in this dim light inside the sewers (the Boss area's spawn rule, below).
    - **Spawning** (the user's shares, labeled in `worldgen.py`, SEWERS section; checked by `DrossSpawnsGameTest`): Blightwood's surface: **no zombies, skeletons or endermen** (the user, October 17, like the Cinder Wastes; more Blightwood mobs come later), only rats and **witches**, the witches **7%** of the mobs by count (in place of the endermen), the rats the rest, **1 in 5** of them enraged (Plague Rat 124 in groups of 2-4, Ravager 62 in groups of 1-2, witch 35 alone: 74 / 19 / 7%; since November 5, 2026 the user's "increase witch by 5%, decrease Plague Rat with that same 5%": Plague Rat 115, Ravager 63, witch 60: 69 / 19 / 12%; its animals and bats stay the old Dross lists; before: the old list plus rats, a third of the mobs). So Blightwood no longer drops Deathforged books or gives Necromancy souls (only zombies and skeletons do); **on the land a rat spawns only while fewer than 10 rats are within 128 blocks** (the user, November 30, 2026: "make rats way less common"; `RatKingTuning.RAT_SURFACE_LIMIT`, `boss/ratking/RatSurfaceLimit`); the sewers biome: **only rats**, **3 in 5 enraged**; the rat cave (`RatCaveSpawns`): only rats, 3 in 5 enraged.
    - **The API**: `Sewers.findNearest(dross, from[, radius])` → `Network(id, startChunk, ratKing, bounds, floorY, entrances)`, each `Entrance(opening, approach (ground at the foot of its steps), approachYaw, groundY, grand)`; `RatCaves.findNearest(dross, from[, radius in blocks, SEARCH_RADIUS 12,000])` (through the planner), `caveAt`, `isInRatCave`, `of`; `RatCave(id, startChunk, bounds, centre, nest, arrival, arrivalYaw, floorY, piece, entrance())`; `RatCaves.entrancesNear`, `SewerSites.entrancesNear` / `nearEntrance`, `Sewers.isInSewers`, `DrossBiomes.SEWERS` (not in `/dross goto biome`).
    - **The Rat King's part** (Boss area, `boss/ratking/lair/`: `RatKingLair` (`isBeaten`), `RatKingLairKeeper`, `RatKingLairData`, `RatKingSnores`; numbers in `RatKingTuning`, rat cave section):
      - **His home:** when a player (not a spectator; since November 9, 2026 only one whose Blind Oracle quest has reached him, and the cave is warded against the others: step 19) comes within 48 blocks of a cave's nest (`RAT_CAVE_KING_RANGE`) and the cave's king hasn't been beaten (not on Peaceful), a fighting Rat King appears asleep on the nest (feet on the top carpet), facing the arrival tunnel, once the cave's chunks have their entities loaded; he wakes as in the fight (12 blocks, 8 sneaking, or a hit), with the same boss bar, "Down the Drain" and trophy. One king per cave; he never pops into view (not while a player who was already inside at the last check is still there). **Once beaten (any death, `/kill` too) he never comes back** (the user: "do not include respawn feature"); removed without dying (Peaceful) isn't a defeat.
      - **His snores at the grand entrance:** while his cave's king is asleep (or hasn't appeared yet and isn't beaten), players within 16 blocks of the crowned pipe hear his snore rising out of it every 5-11 s, quieter (0.4) and a little deeper (pitch about 0.85); awake or beaten, the pipe is quiet.
      - **Rats in dim sewer light** (`RatKingEvents.checkRatSpawnRules`): inside the sewers (the `dross:sewers` biome, or a sewer piece the sky can't see) both rats may spawn at block light up to 7 (`RAT_SEWER_SPAWN_MAX_BLOCK_LIGHT`), so the glow lichen and candles don't stop them; elsewhere (and on the poisoned ground and pipe tops) darkness only, as before; never on Peaceful.
      - **`/dross goto sewer`** (`command/GotoSewer`): the nearest regular sewer's first pipe, at the foot of its steps facing it, on safe ground.
      - **Stronger cave rats:** a Plague Ravager that spawns naturally inside a rat cave gets 1.5x health (13.5) and 1.5x bite damage (4.5) (saved modifiers). His summoned rats, egg rats, Plague Rats and rats elsewhere stay normal.
      - **`/dross goto lair ratking`**: the nearest rat cave (from you in the Dross, from Dross 0,0 elsewhere), onto its arrival spot facing the nest, with a chat note: asleep, awake or beaten.
      - **Headless tests:** `RatKingLairGameTest` (`kingAppearsOnceAndNeverReturns`, `caveRavagersAreStronger`, `ratSpawnRules`: light 7 in the cave yes, 8 no, 7 in the open no; `snoresAtTheGrandEntrance`), `GotoLairGameTest` (`gotoLair`, `gotoRatKingLair`, `gotoSewer`), and for the Colossus `ColossusLairGameTest` (`fitTestForFixedSeeds`, `lairsAreBuiltWhenAPlayerComesNear`, `colossusRisesOnceAndNeverAgain`).
    - **Previews**: `terrain-previews/sewers/` (`network_map.png` (a regular sewer's 3 pipes), `rat_cave_network_map.png` (grand entrance, royal road, cave), `pipe.png`, `grand_entrance.png`, `grand_entrance_night.png`, `grand_entrance_cut.png`, `royal_road.png`, `rat_cave_top.png` (lit by its candles and lichen), `rat_cave_section.png`); regenerate with `$env:DROSS_SEWER_PREVIEWS="1"` on a GameTest run, then `python tools/terrain/preview_sewers.py`.
    - **Headless tests** (`dimension/SewersGameTest`): a regular sewer found through the planner with its 3 pipes (open to the sky, a ladder, a deep pool of green water), lichen, tunnels connecting everything, dead ends and loops; the Rat King's sewer with exactly 1 grand entrance (green crown tips, a copper band, no gold blocks, banners, vents, light in the shaft, pool, ladder), its poisoned ground (no trees or mushrooms within 16) and its royal road with no carpet (banners, candles, bones, gold); the cave's size, nest, hoard (70% ore, within 12 points or 4 standard deviations of its blocks' chance spread, whichever is wider: each hoard block is its own 70% roll), candles, lichen, sludge, pipes and waterfalls, a floor that never floods, a safe arrival; sludge slowing a walker to about 67% (soul sand 54%); every entrance of every network in Blightwood's first 3 groups whole (`everySewerEntranceIsWhole`: each ladder rung from the water to the rim present, facing the shaft and held by its wall); the tidy-up leaving a half-built pipe alone (`tidyUpLeavesAHalfBuiltPipeAlone`: the world's tidy-up step, `TidyUpFeature`, never removes ladders, banners or candles, which only structures place; it once took the top rungs off a pipe built across a chunk edge before the next chunk existed).
    - **The user's requests** (kept as a record): sewer entrances are big vertical pipes sticking up out of the ground, like Mario pipes, made of copper, stone and similar blocks; you jump down and land in a pool of murky green (not blue) sewer water that breaks your fall; the pipes lead into tangled, maze-like tunnels and caves, the first underground areas in the Dross, kept to the sewers; Sewer Sludge covers sewer floors in patches and slows you less than soul sand. A rat cave is the final chamber where all the pipes lead, bigger than the tunnels, with pipes along its walls and ceiling emptying into it; it's the Rat King's battlefield, with sludge patches spread round the fight area; in the middle he sleeps on a nest of piled carpets surrounded by heaps of gold (about 70% Dross gold ore, 30% gold blocks), asleep when you arrive and waking as you approach. Spawning: rats about a third of Blightwood's surface mobs, 1 in 5 of them enraged; only rats in the sewers, 3 in 5 enraged; only rats in the rat cave, its enraged rats stronger. All rates as labeled constants. `/dross goto lair ratking` (the user picked this over `goto ratcave`, following rule 9). Then (October 16): the rat cave and its sewer are placed like bosses (one per group of 3 Blightwood patches, step 12); "the regular sewer: 3 normal copper pipes, a 1/2 calc for each of the other two patches"; the Rat King's sewer must look different: one grand entrance, the crowned pipe, poisoned ground, a green glow and spores, a royal road; the cave lit with green candles round the nest and glow lichen on the walls; regular sewers get glow lichen on their walls; no respawn ("do not include respawn feature"). After playing it (October 16): no gold blocks on the entrance ("pick something else") and no carpet leading straight to his base.

12. **Boss sites: one boss per patch, in groups of three, out forever** [built, not yet tested in-game] (Dimension area, `dimension/sites/`: `BossSites`, `BossSitesTuning`, `Patch`, `Group`, `Site`, `SiteUse`, `SiteFinder`, `SiteTerrain`, `BossSitePlacement`, `BiomeCells`, `PlannerThreads`; the user's rule, October 16): each boss biome will have 3 bosses (the three servants of its necromancer), never two in one patch of that biome. The biomes themselves generate exactly as before.
    - **The rule:** a boss biome's surface patches (chunks whose middle at y 80 is that biome, joined along their sides; specks under 10,000 blocks² skipped) are numbered by their nearest point's distance from `DrossHub.CENTER`; patches 1-3 are group 1, 4-6 group 2, and so on forever (to 32,000 blocks). In each group the world seed picks, among the patches where it fits, the one that holds the biome's current boss (slot 0); the other two are kept for its two future bosses (slots 1-2). If nothing fits normally, the roomiest patch gets the boss's smallest form; if even that fails, the group has none (a WARN). Today: **Cinder Wastes** (slot 0: the Cinder Colossus's lair; **slot 1: the Emberdactyl's volcano**, a biome's **second boss** since October 29, 2026: `BossBiome.second`, `Group.secondSite`, picked by the seed among the group's other patches where it fits, the roomiest of them getting its smallest form if it fits in none; the third patch kept, slot 2) and **Blightwood** (slot 0: the Rat King's sewer; the kept patches roll for regular sewers, step 11); **Rimefall** (slot 0: the Huntsman's village since October 23, 2026; the kept patches roll for regular hunter villages, step 14), whose every patch gets a lake and a few herds through a **per-patch use**, `RIMEFALL_AREA` (`SiteUse.perPatch`: placed in every patch of its biome whatever its slot, asked straight from the patch without planning its group; step 14).
    - **The numbers** (measured over 60 seeds, October 16; edge distances, average): the nearest patches of Cinder Wastes are 418 / 623 / 848 blocks out, Blightwood 419 / 552 / 724, Rimefall 387 / 556 / 821, Gravecrags 783 / 814 / 885; group 1 ends about 700-900 blocks out, group 2 about 1,100-1,500, group 3 about 1,400-1,900, group 10 about 3,100-3,700; patch k's middle is about c·√k from the hub (c about 680 for Cinder Wastes, 630 for Blightwood); about 60-85 groups per biome within 10,000 blocks; a group's 3 patches lie on different sides of the hub, often 1,300-3,500 blocks apart. Patches are typically 325-370 across. The measuring scripts are kept outside the project.
    - **How it works:** from the noise alone (no chunks), deterministic and thread-safe (the same answers whichever thread asks first, and when), read outwards ring by ring and cached per seed.
    - **It doesn't stall world generation** (the optimisation pass, October 17; before, a thread asking about a far place read the map out to there under a lock while chunk generation waited, 2-13 s in play): a background thread reads the map out to 6,000 blocks when the world starts (about 2 s of one thread), then keeps it 3,000 blocks past the furthest player in the Dross and plans the groups of the patches within 1,024 blocks of each player; what's been read is published after each step, so questions about places already read never wait (`BiomeCells` remembers each 16-block cell's biome and patch; a column that isn't a boss biome is answered at once, however far out); a question further out reads the next rings itself, a band at a time, with helper threads sampling (`PlannerThreads`: half the processors, 1 to 8), and a group's fit tests run side by side; biome samples use a copy of the climate functions that works the shared warp noises out once per point (`SiteTerrain`; exactly Minecraft's answers, checked when it starts, with a fallback). Every number is in `BossSitesTuning` ("Reading the biome map"). Measured (22 processors, seed 1752286405569615815): reading the map from nothing out to 12,000 blocks took 1.7-2.0 s (9.7-11.1 s before); threads asking about places already read while another thread read out to 12,000 waited 0-7 ms (8.5-10.4 s before); 8 threads going through the 625 chunks round a spot 12,000 blocks out (as if a player had just teleported there) waited 1.6-1.7 s at worst (5.2-6.9 s before). The patches, numbers and plans are bit for bit the same as before (a fingerprint of every patch out to 8,000 blocks and the first 6 groups' plans for 5 seeds matched). Waits over 250 ms are logged (`[boss sites] waited ... ms`, split into sampling and joining). The timing probe `BossSitesSpeedGameTest` and `BossSitesFingerprintGameTest` have their own GameTest namespace, so the normal run leaves them out: `.\gradlew.bat runGameTestServer -PgameTestNamespaces=dross_speed -PgameTestWorld=<a new folder> --console=plain`.
    - **Its API:** `BossSites.forLevel(dross)`; `patches`, `patch`, `patchAt`; `group(biome, i)` (`patches`, `slots`, `bossSite`, `slotPatch`, `slotOf`, `filler`); `site(use, patch)`, `fitIn`, `siteAtChunk`, `isSiteChunk`, `nearest(use, from, max)`, `sitesNear`. Uses: `COLOSSUS_LAIR`, `RAT_KING_SEWER`, `REGULAR_SEWER`. A boss plugs in its own fit test with `BossSites.setFinder(use, finder)` in common setup (it may only read through `SiteTerrain` and must stay deterministic). The structures it places use the `dross:boss_site` placement (`BossSitePlacement`), which asks the planner.
    - **Preview**: `terrain-previews/boss_sites.png` (±3,200 blocks round the hub; every patch labelled like "B7 g3"; gold rings for boss sites, teal for regular sewers). **Headless tests** (`BossSitesGameTest`): groups of 3 nearest-first, exactly one boss patch per group, the kept two free, regular sewers on about half the kept Blightwood patches, every site inside its patch, the same answers in any order, the same answers whether the map was read by the background reader with 6 threads asking at once or by one thread furthest first (`sameAnswersWithOrWithoutTheBackgroundReader`, which also checks the quick biome sampler against Minecraft's on 20,000 columns), and every planned sewer starting in its planned chunk.

13. **The Rimefall candidates** [built: the looks only; the user's picks, with round 3's notes and fixes; the latest fixes not yet looked at in-game] (Boss area, `boss/rimefall/`; the user's requests, October 17-18, 2026): Rimefall's first bosses, the **Ice Necromancer's** three servants (step 12 keeps three Rimefall slots), and some of Rimefall's regular mobs.
    - **Round 1** (archived: `tools/rimefall/rimedesigns/round1/`, `boss-previews/rimefall/round1/`): about 20 original candidates for an ice-biome boss ("a yeti is hella overused"), from the size of a player to about 15 blocks tall, crazy and different, **only the models** ("no animations nothing"); then living things "like the ice statue" that look **strong** (the objects, vehicles and weather dropped; the Lost Balloon above all), Sea Angel and Aurora Eel taken back: 22 (1 The Glutton, 2 Pond Skater, 3 Starnose, 4 The Thawed, 5 Rimehorn, 6 Water Bear, 7 Rime Basilisk, 8 Bellowmaw, 9 Frost Mantis, 10 Sea Angel, 11 The Sculptor, 12 The Hush, 13 The Unfinished, 14 Tuskbreaker, 15 Shellback, 16 The Huntsman, 17 Floe King, 18 Fisher Below, 19 The Penitent, 20 Aurora Eel, 21 Sleeper Shark, 22 Reaching Hand). The user looked at them in-game (October 18), liked the see-through ice ("try not to force it"), kept nine (the others are out) and asked for round 2 with these notes, answering: an ice **trumpet**, the hand **about 25 blocks**, the Thawed **both sizes**, Rimehorn **the same size as now**; and "remove the lights from the showcase".
    - **Round 2: 23 models** (`tools/rimefall/rimedesigns/d01_reachinghand.py` ... `d09_thawed.py`, each with its variants; the user's notes in brackets):
      - Bosses: **1 Reaching Hand** (much bigger, the fingers must really look like trees): a giant's frozen hand out of a mound of Hoarfrost blocks, its fingers trunks two blocks thick in the Frostbitten Log's own bark texture, knotted at the knuckles, branches out and up like Rimefall's dead trees, icicles under them, forked twig tips, bark roots creeping down the grey frozen palm, a frozen ring with a pale stone; **1A the grove** (only the fingers out of the ground, a ring of dead trees, 16 tall), **1B the reach** (hand and wrist out, fingers spread, 27 tall), **1C the grab** (fingers curling forward, 20 tall). **2 The Snow Angel** (was The Penitent: "angelic, with the see-through ice: wings, a halo and an ice [trumpet] in the hand that doesn't hold the bell"): the snow-spike robe, hood, eyes and bell kept, wings of see-through ice feathers, a glowing ice halo, an ice trumpet; **2A wings folded** (trumpet at its side, 15 tall), **2B wings spread** (about 25 blocks across, the trumpet raised to its hood, 17 tall). **3 Sleeper Shark** (it lives under the ice; walk over an ice lake and it pops out): bursting up through a frozen lake, slabs of see-through lake ice tipped up round the hole, dark water, frozen spray, jaws wide with a U of teeth on each jaw, a pale belly, dorsal fins, glowing parasites; **3A straight up** (14 tall), **3B lunging at you** (9 tall). **4 Aurora Eel** (the prettiest, see-through ice in aurora colours, longer, about 50% bulkier): its body clear ice in northern-lights colours with a glowing spine of light inside, curtains of light with gaps, glowing whiskers, half as long and thick again as round 1's; **4A green and teal** (a crest of crystals), **4B green to pink** (green head through teal and violet to a pink tail, ribbon fins). **5 Fisher Below** (the fish much bigger; the house in real Minecraft house textures, then the fish shows up; different colour ices; see-through ice teeth): a huge dark anglerfish head through a frozen lake, fangs of clear ice, a crust of ice crystals in four colours (deep blue, teal, white, violet), glowing eyes and spots, a lit lantern on its lure, and its bait a 5 x 5 spruce cabin of **real blocks** (spruce logs and planks, cobblestone, glass panes, a spruce door, a stair roof, a slab ridge, a brick chimney with frozen smoke, a lantern by the door; warm light inside); **5A house on a line** (the cabin dangling from its lure in front of its open mouth, 21 tall), **5B in its jaws** (the cabin on an ice floe, the fish come up under it, jaws gaping round it, 22 tall). **6 The Huntsman** (a much better, more complex model; the mount more complex): the rider's deer-skull mask with tall antlers in a deep hood, glowing sockets, a wolf-fur mantle with the wolf's head, bone ribs over a leather jerkin, gauntlets, a cloak torn into streaming strips, a belt of trophies, a hunting horn, a quiver of ice-fletched arrows, an ice lance with a pennant; the mount's shaggy mane, pale knobby legs, cloven hooves, a saddle, blanket, girth, breast strap, bridle and reins, a bone face plate, skulls hanging from the saddle; **6A on a moose** (a high hump, a drooping muzzle, the bell under its throat, broad flat antlers, 12 tall), **6B on a giant elk** (a high neck, enormous antlers, 13 tall).
      - Regular mobs: **7 Rimehorn** (no ice on its back; its 2 front horns see-through ice; better fur layers; non-ice eyes; the same size): a woolly rhino in tiers of shaggy fur like shingles, longest along its belly and chin, horns of clear ice, plain dark eyes, about 5 blocks; **7A frosted coat**, **7B dark brown coat**. **8 Pond Skater** (the same height, legs 10-25% shorter, options): **8A-8D** legs 10, 15, 20 and 25% shorter, all 3 tall. **9 Thawed Soldier** ("the thawed soldier"; both sizes): hide armour with whale-bone ribs, a fur mantle, a bone helmet with tusks and horns, an icicle beard, glowing eyes, glacier slabs still on him; **9A axe, 2.5 tall**, **9B spear and shield, 2.5 tall**, **9C axe, 4 tall**, **9D spear and shield, 4 tall** (the axe a crescent of clear ice in a whale's jawbone, held upright; the spear's head a leaf of ice, a round hide shield with a bone cross).
    - **The user's picks from round 2** (October 18, after looking in-game; the rest archived in `tools/rimefall/rimedesigns/round2/` and `boss-previews/rimefall/round2/`, each design module keeping only its picked variants): **The Snow Angel is the Ice Necromancer itself** (Rimefall's main boss), **2A and 2B both** (wings folded when calm, spread in the fight; the animations later); **its three servants: Aurora Eel 4B, Fisher Below 5A (over 5B), The Huntsman 6A**; **Reaching Hand 1A** kept for the Ice Necromancer ("the hands will be used later in its boss fight"); regular mobs **7A and 7B** (Rimehorn, both coats), **8C** (Pond Skater, legs 20% shorter), **9C and 9D** (Thawed Soldier at 4 blocks, axe and spear and shield). Sleeper Shark dropped. Then the user's notes, built: **4B** 4 blocks longer at each end (about 31 long, 33.5 with its tail fan and whiskers), girthier (14 to 42 units thick, was 10 to 30), eyes you can see (a dark socket, a glowing pale-green eye, a dark slit pupil, a crystal brow) and fins "not just a rectangle" (an oarfish-like frill down its back with glowing rays, a crest of seven long rays on its head, fans of rays and membranes at its shoulders and its tail); **5A** the colourful spikes kept, the mouth remade (jaw rims curving round its front, an interlocking grin of clear ice fangs, gums, a tongue, the dark throat, round cheeks, tassels under its chin, slit pupils in its eyes); **6A** a horned skull on each shoulder (in place of the wolf's head and the bone plates), the rest as it was.
    - **Round 3: the user's notes on the picks** (October 18, after looking at them in-game; built):
      - **No floating pieces anywhere** (the user saw a Rimehorn's chin fur hang in the air): `rimekit/connect.py` finds every group of boxes that touches nothing of the main body (the build warns; `floatcheck.py` lists them) and no pick has one (what's meant to float, like the Fisher's broken lake ice, its window light and frozen smoke, is listed as free in its design, `FREE`).
      - **4B's eyes** ("look not good ... give me 10 variations in game"): ten eye studies were made, 4B1-4B10 (the eel's head and neck with ten kinds of round painted eye, `mats.eye_disc`; archived in `rimedesigns/round3/` and `boss-previews/rimefall/round3/`), and **the user picked 4B2, the serpent eyes**: a round violet eye with a snake's slit pupil, fibres and a glint, a heavy lid hooding its top, lower at the front, and a crystal ridge over it. Its head crest's rays are rooted in the skull (they floated). Then: the eyes' colour "a gradient that is related to the body" (the iris violet at its rim, then teal, then green by the slit pupil), and the tail ending in a dark purple instead of pink ("a little too much"): now "green to purple".
      - **5A**: its eyes in two colours, "one colour with a darker version of it as the pupil", 5A1 yellow and 5A2 light blue; **the user picked yellow** (now just 5A; 5A2 archived in round3/). Its spots, spines and crystals rooted in its head; the roof of its mouth now strips that stay inside the lip (one wide slab poked out at its corners: "part of the gums seems to be leaking out").
      - **6A**: the shoulder skulls smaller and out on the points of his shoulders, their horns curling back clear of him (they went into his body); pale tan reins from both sides of the bit to both fists ("it only shows on one hand"), then rerouted (they "covered the eyes and went through the moose's body"): back under the moose's eyes, then up the outside of its neck and over its hump; the moose's antlers remade as one piece each (beam, palm, tines; parts floated) and its bell joined to its throat. Then "shrink the hunter by anywhere from 2-5 blocks ... just shrink down the moose and hunter together": four sizes, rider and moose scaled down as one (`Scaled`), and the user picked **"7.7ish"** (all the Huntsmen are now about 7.7 blocks tall; round 2's 12.4 is archived in round3/). Then **ten riders on the same moose** ("give me like 10 different models of the hunter ... different versions and weapons ... a spear but also maybe a bow and arrow"; the moose, its icicles, its gear and the reins stay as they are: "just the designs of the rider itself"), **6C-6L**, built from swappable parts in `d06_huntsman.py` (`RIDERS`: head, mantle, cloak, weapon, back): **6C ice lance** (round 2's rider: deer-skull mask and antlers, the wolf mantle with horned skulls, torn cloak, couched lance), **6D spear and bow** (a wolf's head worn as a hood, a boar spear of ice, a bow slung on his back, a hip quiver), **6E longbow** (a drooping hood and bone half-mask with two small tines, a longbow raised in his left hand with an ice arrow on it, a full quiver on his back), **6F antler bow** (a pale hood, a crown of antler tines, a veil of icicles over his face, a short curved bow of antler), **6G harpoon** (a ram's skull with curled horns, a barbed harpoon of ice, a rope coil at the saddle), **6H war axe** (a bear-skull helmet, bone pauldrons, a bearskin down his back, an axe with a crescent of ice), **6I greatsword** (a long horse skull for a mask, an iron crown, a greatsword of ice held up), **6J javelins** (a raven's beak in a hood of black feathers, a feather mantle and cloak, a javelin in his fist and five more at the saddle), **6K ice flail** (a faceless hood with glowing eyes, an iron crown, bone pauldrons, a spiked ball of ice on a chain), **6L ice scythe** (a tall pointed hood, a bare skull for a face, a scythe of ice). With a bow raised, his left fist (and its rein) moves up; everything else holds the reins as before. **The user's pick, put together from three: "6H's body, just replace the head with 6C's [antlers], and the face should be like 6D"**: now the only Huntsman, **6A**: 6H's pale mantle under bone pauldrons and bearskin, a wolf's head worn as a hood (6D's snout and fangs over his face, his eyes glowing under it) and 6C's tall deer antlers rising out of it, about 7.7 blocks tall; then ("a bow on his back, on his moose a bunch of arrows with the quiver, and he holds a spear; make a spot for him to put his spear") **6A (spear and bow)**: the axe swapped for a boar spear of ice held upright in his right fist, its butt resting in a leather cup on the saddle's front corner (a lance bucket), a bow on his back (on the left, clear of the bearskin, now three narrower strips), and a quiver of nine ice-fletched arrows strapped to the saddle behind his right leg (the ten riders and their parts are archived in `rimedesigns/round3/d06_huntsman_ten_riders.py` and `boss-previews/rimefall/round3/huntsman_riders/`).
      - **7A/7B**: the coat rebuilt ("a lot of clipping of the body", "part looks like a mess"): round 2's hundred-odd turned locks of fur crossed through each other and the body; now the body is 12 slices front to back, each made of straight boxes only (its back on top, then layers stepping out and down to the widest flank, the belly, and a long shaggy skirt hanging outside the flanks with icicles off its ragged edge), a ruff round the neck, a beard and icicles under the chin and throat, shaggy cuffs on the legs; **plain black eyes with no fur over them**; on 7B a patch of snow lying flat on its back (round 2's coat archived in round3/). Then (the user: "got much better"): the box of a beard under its chin gone ("this weird part below his mouth"), and the icicles, which hung from the skirt's ragged edge and looked as if they floated, now hang down the outside of the skirt, touching it, and on below its edge. Then ("it's still there", "the big horn placement is off ... connect the nose/snout better to the face ... a smaller horn on the top of its head then a bigger one"): the box under its throat and the cheek tufts gone too, and the head rebuilt as one tapering line at one tilt (neck, furry skull, bare face, muzzle with nostrils and mouth; round 2's turned fur neck had a box of a snout stuck on its end), the short horn on top of its head and the great one growing from the top of its nose behind the nostrils (the first layered coat is archived in round3/); then the face and muzzle 6 units shorter ("the snout is way too much out").
      - **2A/2B**: the robe's spikes are **clear ice** now, not snow.
      - **No solid strips under ragged edges** (the user saw "a strip of texture" under the Rimehorn's skirt and the soldiers' capes): the hanging-fur (`shag`) and cloth (`cloth`, when ragged) painters in `rimekit/mats.py` now cut out each box's bottom face too, so a ragged hem shows nothing solid under it (the renderer draws both sides of a face, so you see the hem's inside).
      - **9C/9D**: the glacier ice gone from the back, the shoulder and the axe-bearer's fist (and the small chunk on the shield).
    - **Round 4: the Huntsman's cloak and body, and the Rimehorn's size** (October 18, the user's notes, the first part of step 14; round 3's versions archived in `rimedesigns/round4/`):
      - **The cloak** ("the cape for the hunter kinda sucks, make it look better, make it wider with like a worn-off end"): one wide grizzled grey bearskin cloak (fur outside, hide inside: `mats.worn_hide`), 30 units wide at his shoulders and 48 at its end, from under his mantle down his back; in the saddle it drapes over the saddle's rolled fur and the moose's rump and hangs down behind it, standing it hangs to his boots (the same length); each stretch a flat middle with its sides folded in round him; its last two stretches worn (holes, faded), its end ragged with deep tatters. The bow is slung across his back over it (left shoulder to right hip) on a strap over his left shoulder. (A dark brown cloak vanished against the moose.) Then ("make his bow a little bigger and his spear a little longer ... half a block or even a block"): the spear 119 units long (was 98; about 0.8 of a block longer in the game, its head now above his antlers in the saddle and above his hood on foot) and the bow 77 tip to tip (was 57.5; about 0.75 of a block bigger), reaching up over his left shoulder (its lower tip stays where the cloak turns back over the saddle).
      - **His body** ("make sure the anatomy of the rider makes sense ... in the second stage of his boss fight he'll leave his moose ... his legs don't seem to connect with the torso"): built on a real skeleton of a man's proportions (`d06_huntsman.py`: hips under the belt, thighs 28 units, shins 27, the boot's sole 7 under the ankle, arms 19 + 17 bent by two-bone IK) that sits the moose (thighs over the saddle, shins down its sides into the stirrups) or stands; standing he's about 4.5 blocks to the top of his hood and 5.6 to his antler tips. His belt's trophies (they hung into the saddle) are now one small skull at his left hip, and his hunting horn hangs across his belly on a cord over his left shoulder (on his hip it went through his thigh and the cloak).
      - **Rider and moose apart**, so they can split in his fight: the gallery shows **6A "the Wild Hunt"** (riding, as his fight starts), **6A1 "on foot"** (standing, his spear upright beside him) and **6A2 "alpha moose"** (the Alpha Moose with nobody on it: its stirrups hanging, its reins looped back to the saddle). The saddle's spear cup and quiver belong to the moose; in the saddle his reins run to his left fist.
      - **Rimehorn 7A/7B** ("make them like four and a half blocks tall and like eight blocks long"): the body one slice shorter and the whole animal at 0.92 of its size: 4.5 blocks tall (4.7 with 7B's snow), 8.2 long, 3.6 wide (was 4.9 x 9.4).
    - **The look**: the Ice Necromancer's pale blues and white, never the Dross blue (the Aurora Eel's northern-lights colours, the Fisher's coloured ice and warm windows are the user's requests); see-through ice where it belongs (wings, halo, trumpet, horns, fangs, lake ice, the eel), not forced.
    - **Made by** `tools/rimefall/` (its README): `build.py` (`--only`, `--quick`, `--previews-only`), `closeup.py`, `zcheck.py`, `rimekit/` (shapes with `Scaled` and `block()`; the materials, among them `tiled`/`tiled_ground` (the mod's own block textures at one texel a unit), `shag` (layered hanging fur), `aurora_ice`; the four textures; `uvpack.py`: **per-face UVs**, every face its own piece of texture and hidden faces none at all, so the giants' textures stay small; `zfight.py`; `connect.py`: floating pieces (and `floatcheck.py`); `blocks.py`: real blocks in the previews, from Minecraft's own textures in the Gradle cache, preview only). Previews in `boss-previews/rimefall/`: `<label>_<id>.png` (four sides, at night, from above), `all_designs.png`, `lineup.png` (all of them at one scale beside a player).
    - **In the game**: one entity type, `dross:rimefall_candidate` (`RimefallCandidate`), wears any design (a synced number, saved as `Design`); `RimefallDesigns.Design` (generated): a unique number, its label ("1A"), id, name, variant (`mood`), boss or regular mob, measured sizes, which textures it has, and its real blocks (`Placed`: a block state and its corner in model units). Its hitbox is the design's measured size and it's drawn as far as the model (and its blocks) reach. No AI, silent, can't be hurt except by `/kill`, can't be pushed or leashed, never despawns, doesn't freeze; GeckoLib with no animation controllers. Its renderer (`client/RimefallCandidateRenderer`) draws the solid parts, their glow, the see-through ice and the ice's glow, and `client/RimefallBlocksLayer` draws the real blocks with the game's own block models (`RimefallBlocks` reads their states). Right-click: its label, name, variant and height on the action bar.
    - **The showcase** (`command/RimefallShowcase`): `/dross showcase boss_designs rimefall` builds a snowy gallery ahead of you, about 106 blocks long and 55 wide (the picks, 10 models: the Huntsman three times; the Rimehorns and the Pond Skater left it when they became real animals, step 14) (clears 3 blocks over the tallest): a 5-wide calcite walkway (no lights: the user's request), the bosses first and then, after a gap, the regular mobs, each section opening with signs either side ("Rimefall", "Bosses" / "Regular mobs", "round 2"); the models take turns left and right in order, so a design's variants face each other across the walkway, each facing it (the long ones stand sideways, facing back towards you: the Aurora Eels and Rimehorns), a packed ice post and a sign by each ("No. 1A", name, variant). The chat lists them all with [go] buttons. Running it again replaces the gallery (old candidates within 300 blocks removed).
    - **Headless tests** (`RimefallShowcaseGameTest`): every design spawns frozen with its measured hitbox, shrugs off a big hit and a push and stays put; the gallery holds all 10, each once, on its floor, facing along the compass, and a second run replaces them; every real block (316, the two cabins) is a block state the game reads (`candidateBlocksAreRealBlocks`). 179 GameTests pass.
    - **Next**: step 14 (Rimefall's animals and the Huntsman's fight); later the other picks' animations and fights (`BOSS_GUIDE.md`) and their Rimefall homes on the boss-site planner (step 12).

14. **Rimefall's animals and the Huntsman's fight** [parts 1-3 built (the animals and Rimefall's lakes not yet tested in-game); part 4, the Huntsman's fight, built October 20 (a spawn egg and a basic arena; not yet tested in-game); his village home, patrol and sounds to build] (Boss area for the mobs and the fight; Dimension for Rimefall's spawn lists; World site for the commands; Quest for the advancement; the user's plan and answers, October 18, 2026). In this order, the user checking in-game after each: (1) the Huntsman's cloak and body, rider and moose apart, the Rimehorn's size [built: step 13's round 4]; (2) skeletons (bones) and animations for the Rimehorn, the moose and the Pond Skater, with preview filmstrips and a clipping check [built, previews only: see "The animals' skeletons and animations" below]; (3) their behaviour, spawning, spawn eggs, `/dross showcase rimefall_mobs` and original sound options [built: see "The animals in the game" and "Rimefall's big lakes and herds" below]; (4) the Huntsman's and the Alpha Moose's animations, the fight, the arena, boss bar options and sound options. Every number a labeled constant.
    - **Rimefall's spawns** (the user: "the skaters, the rimehorns and the moose should be the only mobs spawning there"): no zombies, skeletons, endermen, witches, bats or vanilla animals; only Rimehorn packs, moose and Pond Skaters (and its bosses later). So Rimefall gives no Necromancy souls or Deathforged books.
    - **Rimehorn** (`dross:rimehorn`, 7A/7B): neutral; hitting one (a baby too) turns its pack (within about 16 blocks) on you. Packs of 6-8: 2 frosted males (7A), the rest dark brown females (7B). The three animations the user asked for: **eating** (scraping the snow and grazing), a **horn flick** (a headbutt flicking up that launches you mostly up, a little back: 6 damage, about 8 with the landing; the user: 8 "including the knock, or maybe not, you can pick"), a **rush** (a 7-8 block charge when you hurt it from range, an arrow for example: 5 damage); plus idle, walk and run. **Babies**: bred from a male and a female with Frostbloom; a baby takes its sex's coat and grows up in about 35 minutes (the user: 30-40, since "their meat will give out more saturation" later); **a Rimehorn you bred never attacks you**, grown up and even when its pack is angry. No drops for now (meat later), a little XP.
    - **Moose** (`dross:moose`, about 3.5-4 blocks tall with its antlers; the Huntsman's Alpha Moose stays bigger): neutral and solo; hit one and it lowers its antlers and charges, knocking you mostly back (the Rimehorn's flick knocks you mostly up). **Mothers**: sometimes one spawns with a calf (like polar bears); a mother with her calf near attacks you on sight, a moose without a calf never does. Calves grow up in 20 minutes; moose aren't bred. No drops for now. Animations: idle, graze, walk, run, antler charge.
    - **Pond Skater** (`dross:pond_skater`, 8C): hostile, spawning on Rimefall's ice (its packed-ice patches and frozen ponds; bigger frozen ponds if that's too little); spider speed off the ice, almost an ocelot's on it ("they catch up to you instantly"); it rears up and stabs with its beak (16 health, 3 damage, like a spider). Its hitbox: the body, and a small one on each of its 6 legs that moves with it (Forge's multipart parts, like the Ender Dragon's), so a swing at a leg hits it; the legs don't bump into walls. Animations: idle, walk, skate (rowing strokes, then a glide), attack.
    - **The Huntsman's fight** (part 4; planned with the user October 19, 2026, building in stages: boss bars, then the villages, then the animations and the fight; `dross:huntsman` riding `dross:alpha_moose`): his spawn egg (riding), `/dross boss summon huntsman`, `/dross boss arena huntsman` (a snowy arena). He blows his horn when he spots you.
      - **Stage 1, "The Wild Hunt"** (the user's pick of the pair's name; one boss bar of **200** health for both; the moose runs, he fights from the saddle). The user's picks: **spear thrust**; the moose's **antler charge**; **arrow rain** (he shoots **10-20 arrows** quickly into the sky; they land at random spots in a circle round you a moment later, frost marks showing where; a hit frosts your screen and slows you, like powder snow); **back kick** (the moose kicks you if you're behind it); **circling hunt** (the moose gallops a ring round you while he shoots from the saddle); **Horn of the Hunt** (a horn blast: a cone of icy wind that slows you and pushes you away); **bola throw** (a weighted rope of ice: it holds you still for 2 s, then 5 s of Slowness). Dropped: trample, harpoon, rearing stomp.
      - **The split**: when the 200 bar runs out the moose rears, he leaps off and blows his horn; neither can be hurt for 2 seconds. **Stage 2**: two fresh bars of **150** each, "The Huntsman" and "Alpha Moose" (the user: "200 for the total together, and then 150, 150 for each").
      - **Stage 2, the Huntsman on foot**: **spear combo** (thrust, thrust, sweep), **thrust and sweep**, **leaping spear strike**, **arrow rain**, **ice snares** (he throws 3 traps near you that snap shut if you step in them), **thrown spear** (he hurls it, then pulls it back on its rope), **aimed shot** (a charged arrow with a frost glint as its warning; a hit freezes you briefly), **backstep and shoot** (he leaps out of reach and fires twice). Dropped: war cry, mark the prey.
      - **Stage 2, the Alpha Moose**: **charges** more often, **antler toss** (scoops you up and flings you high), **stomp**, **back kick**, **bellow** (a roar in a cone: knockback and slowness), **cracking stamp** (cracks run across the ice towards you, then spikes burst up under you, with a warning). Dropped: rearing slam, snow kick, the pincer and herding pair moves.
      - **When one dies** the other gets angrier (faster, harder hits, shorter waits), and that's all (the user: "when one dies, that's it"); its bar turns to its angry look.
      - **The attack table** (approved by the user October 20, 2026, with their edits; damage in hearts): **Stage 1** (riding, 200): Spear Thrust 4 (cd 2 s); Antler Charge **6.5** (locks your spot; cd 6 s); Back Kick **4.5** (automatic when you're within 3 blocks behind the moose; cd 4 s); Arrow Rain 15 arrows of 1.5 and a frost slow, **no marks warning where they land** (the user); Circling Hunt (the moose rings you about 10 out while he fires 4 arrows of 2.5); Horn of the Hunt (a cone that pushes you about 8 and gives Slowness II, 1 heart); Bola (held still 2 s, then Slowness 5 s); Ride Off. By distance: 0-5 Thrust 50 / Horn 20 / Ride Off 20 / Bola 10; 5-14 Circling 30 / Charge 30 / Bola 20 / Rain 20; 14-28 Charge 40 / Rain 40 / Circling 20; 28-40 Rain 60 / Ride In 40. **He blows his horn when you first attack the pair** (the fight starts then) and at the split. **Stage 2, on foot (150)**: Spear Combo 3/3/4, Thrust & Sweep 3.5 + 4, Leaping Strike 5 and a small shockwave, Thrown Spear 4.5, Aimed Shot 5 and frozen 1.5 s (a frost glint warns you), Backstep & Shoot 3, Arrow Rain 10 arrows, the Bola (in place of the ice snares), and the Horn of the Hunt (the user: also in stage 2); 0-4 Combo 40 / T&S 35 / Backstep 25; 4-12 Leap 35 / Thrown 25 / Bola 20 / Run In 20; 12-28 Aimed 35 / Rain 30 / Thrown 20 / Bola 15; 28-40 Aimed 50 / Rain 50. **The Alpha Moose (150)**: Ram 4.5, Antler Toss 4 (flung about 6 up), Stomp 5, Back Kick 4.5 (automatic), Bellow (a cone: pushed back, Slowness II, 1 heart), Cracking Stamp 5 (cracks, then ice spikes; about 1.2 s warning), Antler Charge 6.5 (more often); 0-5 Ram 35 / Toss 25 / Stomp 25 / Bellow 15; 5-14 Charge 45 / Stamp 30 / Bellow 25; 14-30 Charge 60 / Stamp 40; over 30 Charge 70 / Run In 30. **Angry** (the other dead): 20% faster, 25% more damage, moves back 30% sooner, shorter pauses, the bar blood red. With two or more players the moose takes the closest, the Huntsman the furthest. No damage cuts. **For now he only comes from a spawn egg and a basic arena** (`/dross boss arena huntsman`), not the villages (the user: "don't make him spawn in yet with the village, let him just be a spawn egg with a basic arena"). As built, the Horn of the Hunt is fitted into stage 2's table on foot: 0-4 Combo 35 / T&S 30 / Backstep 20 / Horn 15, 4-12 Leap 30 / Thrown 25 / Bola 20 / Horn 10 / Run In 15 (the other rows as above).
      - **The fight as built** [built October 20, not yet tested in-game] (Boss area, `boss/huntsman/`; every number in `HuntsmanTuning`): **getting him**: the "Huntsman Spawn Egg" (spawn eggs group, after the Pond Skater's) brings him in the Alpha Moose's saddle (`HuntsmanPair`), calm; `/dross boss summon huntsman` (16 blocks in front of you, not on Peaceful); `/dross boss arena huntsman` (`boss/HuntsmanArena`): a round floor of snow with patches of packed ice, 41 blocks across, the air cleared 22 up, gaps filled 6 down, 12 lantern posts round its edge, and a [Summon the Huntsman] button. The two are partners (each saves the other's id) and never hurt each other (blows, arrows, the bola, the spear, the spikes). **Stages** (`HuntStage`: calm, the Wild Hunt, the split, the duel, won): the first hit by anything living starts the Wild Hunt and his horn (`ride_horn`); in stage 1 their own health stays full and every hit comes off the moose's shared pool of 200 (250 since October 23, 275 since the boss buff of November 7, 2026; `HuntMob.actuallyHurt`, `HuntFight.damageWildHunt`); at 0 the split: the moose rears, he leaps off, neither can be hurt for 2 s, he blows his horn when he lands; then the duel, each on a full bar of his own (150 each; since November 7, 2026 him 175 and the moose 200). One dead, the other is angry (`HuntFight.makeAngry`: 20% faster, 25% more damage, moves back 30% sooner, shorter pauses, the blood-red bar). Both dead: "The Hunter Hunted" for the player credited with the last kill and every player within 40 blocks (never for `/kill`), 25 XP each, and the bodies vanish in a puff of snow 10 s after their death animations end. **Whom they go for** (`HuntFight.chooseTarget`): the moose the closest player, him the furthest (not creative or spectators), else whatever hurt them. **The moves** (`WildHuntGoal` in the saddle, `FootGoal` and `MooseGoal` on their own; picked from the tables above by distance, a move on cooldown or that can't be made drops out, the Back Kick made at once whenever someone is close behind the moose): his arrows are real arrows loosed from the model's bow (`HuntCues`; since November 19, 2026 ice arrows, `dross:ice_arrow`, `IceArrow`: a plain arrow with a see-through head of the models' clear ice and ice-blue fletchings, like his model's own arrows, its head glowing faintly, the user: "make the tip of the hunter's arrows ... that nice clear ice"; `client/IceArrowRenderer`, its texture by `tools/huntsman/ice_arrow.py`, preview `boss-previews/rimefall/huntsman/ice_arrow.png`), the arrow rain's fall from 18 blocks up round you with no warning marks and frost you (Slowness and frozen ticks), the aimed shot's freeze you (`dross:snared`: held still, and you can't jump), the bola (`dross:bola`, `Bola`) holds you 2 s then slows you 5 s, the thrown spear (`dross:hunt_spear`, `HuntSpear`) comes back to his hand after it hits or after 4 s (drawn as Minecraft's trident until the user's own spear model exists), the cracking stamp's cracks run over the snow to you and ice spikes burst up (block displays, gone after 1.5 s and on a restart). **Broken off** (a village's pair lets a player who got away go and heads home: "The chase as built" below): with no player within 64 blocks for 3 minutes (`BREAK_OFF_RANGE`, `BREAK_OFF_TICKS`; 30 s until October 24, 2026), the fight ends: both back at full health (a dead one comes back), him back in the saddle, calm. Its sounds are the user's picks ("Sounds" below). Headless tests (`boss/huntsman/HuntsmanFightGameTest`): an egg brings him calm in the saddle; the first hit starts the Wild Hunt and the horn, hits come off the shared pool, their own health stays full; the split (no hurting, him off the moose, both at 150, the two bars); one down makes the other angry and faster, both down gives "The Hunter Hunted" to the killer and a player near, not one 60 blocks off; every table row's shares over 20,000 rolls (within 4 standard deviations of chance); no friendly fire; the bola snares; the moose kicks what's behind it; broken off, they come back full and calm, him in the saddle.
      - **The user's rule for the fight** (October 20, 2026): "the hunter wants to keep the battle ranged, but once
        you approach, he or his moose will attack you: the struggle is trying to survive a far-away battle, or come
        close to out-damage him at near range". Every later tuning or new move follows it (his arrows, rain, bola and
        horn from afar; his spear and the moose's kicks, ram, toss and stomp up close). Since October 22 his footwork
        follows it (below).
      - **Fixes from the user's play test of October 22** (stage 1 of the four-stage plan made from it: 1 the fight, 2
        the cloak never through the moose's back, 3 the Moonsilver Spear, a standing spear block, mounted skulls and
        the egg's colours, 4 lights inside the villages and their stairs) [built, not yet tested in-game] (numbers in
        `HuntsmanTuning`, "spotting, turning, moving"):
        - **He spots you** (the user: the horn "when there is a hostile nearby, not when you first attack it"): a foe
          within 30 blocks that he or the moose can see starts the Wild Hunt and his horn (checked every half second,
          `SPOT_RANGE`, `SPOT_INTERVAL`; a hit still starts it too). A foe (`HuntFight.isFoe`): a player not in
          creative or spectator, a hostile mob (a Pond Skater: he hunts those too) and, raged, a mob of another team.
          Whom they go for: a Rage enemy first, then players (the moose the closest, him the furthest), then the other
          foes the same way, then whatever hurt them. A mob neither of them can see is no foe (the user, October 30:
          "attacking literally nothing ... it is going for mobs that are underground": a cave's zombies under them);
          one they're already fighting they follow round a corner within 16 blocks (`HuntFight.unseen`,
          `KEEP_UNSEEN_RANGE`); a player always counts (his rain finds them).
        - **The Rage Wand**: raging either one rages both, on that team (each is the other's follower, `RageLeader`),
          and raged they fight other teams' raged mobs, a raged Rat King too, with their own moves (until October 24,
          2026 they only headbutted: neither has an attack-damage stat, their blows being `HuntsmanTuning`'s numbers, so
          the Rage took them for animals with no attack and gave them its headbutt, which outranks their moves; now a
          boss, any `RageLeader`, never gets it: `RageAi.headbutts`; the user: "the Huntsman doesn't seem to attack when I
          use the Rage Wand on him against the other bosses". Measured by a probe, `HuntProbeGameTest.ragedHuntVersus...`:
          the raged pair took a raged Rat King from 200 to 150 in 45 s and a raged Colossus from 300 to 268 in 23 s).
          **They deal with what attacks them first** (the user, October 25, 2026: fighting the Cinder Colossus "the moose
          and Huntsman ignore the little golems that the Cinder Colossus spawns in": they kept on at the nearest raged
          enemy by its middle, the Colossus, while its golems went for them): a mob of their foes within 10 blocks going
          for either of them is their target first (`HuntFight.attacker`, `DEFEND_RANGE`), raged or not (players still
          come first when not raged). Measured (the same probe, the Colossus at 215 in Cracking): they turned on its stone
          golems as they climbed out and killed four in 45 s, the moose's charges and ram doing most of it. **Then
          (October 25, the user, after playing it: "the hunter still doesn't target the rock minions like they are
          attacking him ... during the split part")**: after the split each deals with what's going for it first, and
          only then with what's after the other (together in the saddle, both alike); and what he aims at one (an
          arrow, the rain, his thrown spear, the bola) flies on through any other but a player (`HuntFight.AIM_TAG`, read
          by `HuntsmanFightEvents.onImpact`): his shots at a golem had been hitting the Colossus behind it. Measured
          (`HuntProbeGameTest.footVersusGolem`): on foot against a golem going for him 3 blocks off, 12 blows of his
          spear combo, 8 of the thrust and sweep, 3 throws of his spear and 2 arrows landed in 30 s; the post-split fight
          against a raged Colossus (`ragedDuelVersusColossus`, also alone in `HuntShotProbeGameTest`) has him turning
          on its golems as they come and back to it when they're dead.
        - **Hitting him in the Wild Hunt**: in the saddle his hitbox sits over the moose's back (3.2 wide and 4 tall,
          from 3.8 over the moose's feet: `RIDER_SEAT`, `RIDER_WIDTH`, `RIDER_HEIGHT`; it was the moose's own feet), so
          blows and arrows at him hit him, and they come off the shared bar of 200 like the moose's. Up there branches
          can't smother him.
        - **Deaths**: only their own death animations (`HuntRenderer`): no red flash on a dying one and no vanilla tip
          onto its side (which put the moose's legs through the ground); showcase ones keep vanilla's.
        - **Moving** (the user: "awkward and jittery", "wavy" circling, the moose facing north while moving
          diagonally): the body always faces where they go (`HuntMob.tickHeadTurn`; the moose's went stale while it
          stood with him on it); they turn at most 9 degrees a tick (the moose) and 20 (him) and slow down when turning
          sharply (to 30% at 90 degrees off, `HuntMoveControl`), so a circle is a smooth ring; walk and run switch with
          a margin and a 4-tick hold, so they don't flicker between them; the walk, run and gallop play as fast as they
          really move (`MOOSE_*_PACE`, `HUNTSMAN_*_PACE`: blocks a second over the blocks a loop covers, kept to
          0.5-1.6x); and the moose and his saddle share one clock (`HuntController`: each animation's time comes from a
          synced start and pace, `HuntMob.anchor()`/`pace()`, so his gallop keeps the moose's beat and a change of
          speed carries on from the same moment of the stride). The renderer turns him with the moose's body (GeckoLib
          turned a rider by his own head).
        - **The split** (the user: "he leaps off from one spot ... doesn't shake around"): neither moves while the moose
          rears, and he lands on the same spot on the server and on screens (`Huntsman.landing`).
        - **Roles** (the user: the moose close up, the Huntsman at range; in stage 2 "they shouldn't clip into each
          other"): on foot, when no move is ready, he falls back to 18 blocks within 12 (away from the moose too,
          `fall_back`), circles at 14-24 blocks from 12 to 28 (`keep_range`) and closes in to 22 from further
          (`close_in`); his table's "run in" (4-12 blocks) is now "fall back". In the duel he's pushed out of an oval
          round the moose (3.6 blocks ahead and behind, 2.2 to its sides: `APART_*`), and his backstep and leap never
          land inside it.
        - **Walls** (the user, October 25, 2026: "he often moves into walls"): falling back, keeping his range, the
          moose riding off and circling now go only where there's room (`HuntRoom`: how far one can go along the ground
          before a wall, a drop of over 3 or water stops it): falling back he takes the nearest turn of his way out with
          room that still takes him away from his foe (along the wall), circling he goes round the other way at a wall
          (the moose too, and if it's walled in both ways it ends its circle), and the backstep shot only leaps where
          there's room behind him. Until then their spots were picked by distance alone, so beside a wall they ran into
          it until the move's time ran out. Headless test: `HuntsmanFightGameTest.heFallsBackAlongTheWall`.
        - Headless tests (`HuntsmanFightGameTest`): `aFoeInSightStartsTheHunt` (a creative watcher doesn't, a survival
          player does, with the horn, and both go for him), `ragedTheyFightAsAPair`, `theRiderCanBeHit`,
          `theClockKeepsTheBeat`.
      - **The cloak never through the moose's back** (stage 2 of the plan of October 22; the user's rule: "the cape can
        never go through the moose's back") [built, not yet looked at in-game]: the riding cloak (`d06_huntsman`:
        `CLOAK_RIDE`, `CLOAK_RIDE_FOLD`, and new, `CLOAK_RIDE_MIDDLE`, each stretch's flat middle as a share of its
        width) was fitted to the moose as it's built (its z-fighting fix grows some boxes by up to 0.3 units): from
        the saddle back it's lifted 1.5 to 8.5 design units (at most about a quarter of a block in the game) and lies
        flat over the saddle, its cantle and rolled fur; over the rump its middle is wider (0.7 of its width) and its
        sides still fold down round it (55, 55 and 40 degrees). `tools/rimefall/mobs.py` checks the rule on every
        build of the riding Huntsman or the Alpha Moose (`check_cape`): each of his riding animations over each of the
        moose's (but its rear and death: he leaps off first; he gallops in the saddle while it runs or charges), the
        saddle at the moose's own moment, and no box of the cloak may come nearer its back, tail or hind legs than 0.05
        units (no allowance for what touched at rest, as there was before); as built it keeps at least 0.09 units
        off (in the thrust over the moose's gallop). The gallery's 6A was rebuilt with it.
      - **The Moonsilver Spear, the planted spear, the mounted skulls and the egg** (stage 3 of the plan of October 22)
        [built, not yet tested in-game] (Boss area: `boss/huntsman/spear/`, `boss/huntsman/skull/`; the user's
        answers: it stabs and is thrown like a trident and comes back, both freeze; bare skulls; players can get
        them):
        - **The Moonsilver Spear** (`dross:moonsilver_spear`, `MoonsilverSpearItem`; numbers in `SpearTuning`): the
          user's recipe, two sticks on a diagonal and a Moonsilver Ingot at the top right (`recipes/moonsilver_spear`);
          a stab does 8 (a trident's attack speed); held back half a second and let go it's thrown
          (`ThrownMoonsilverSpear`, entity `dross:moonsilver_spear`: 8, like a trident) and flies back to its thrower
          like a trident with Loyalty II, only its thrower can catch it; what it hits either way is frozen for 4 s
          (vanilla's frozen state: the frost, shaking, slowed) and gets Slowness II as long (`SpearFreeze`; mobs that
          can't freeze are only slowed); 500 uses, repaired with Moonsilver Ingots. **Its enchantments** (the user,
          October 25, 2026, of a list of those that fit a thrown hunting spear: "those are good, add those"; until then
          only Unbreaking, Mending and Curse of Vanishing, as it's neither a sword nor a trident to the game): Sharpness
          or Smite (Moonsilver being the anti-undead metal), Impaling (a thrown spear's hit on anything, not only on sea
          creatures as a trident's: `ThrownMoonsilverSpear`), Looting, Knockback and Channeling (lightning on what it
          hits in a thunderstorm), at the enchanting table and from books (`MoonsilverSpearItem.canApplyAtEnchantingTable`,
          `SpearTuning.EXTRA_ENCHANTMENTS`); not Fire Aspect (it fights the freeze), Riptide (it would throw you), Loyalty
          (it comes back anyway) or Sweeping Edge. In the Dross
          tab's weapons and tools after the Rage Wand. Its look (`tools/huntsman/spear.py`): the Huntsman's own spear,
          a plain dark pole, a leather collar and a spike of moonsilver with an icy edge, 2.5 blocks long, 3D in the
          hand, on the ground and thrown (`spear/client/SpearRenderer` draws its item model along its flight), a flat
          icon in the inventory and item frames like the trident's (Forge's `separate_transforms`); preview
          `boss-previews/rimefall/huntsman/moonsilver_spear.png`. **The Huntsman's thrown spear** (`HuntSpear`) is
          drawn with the same model at 1.8 times the size (a trident stood in for it).
        - **The Planted Moonsilver Spear** (`dross:planted_spear`, `PlantedSpearBlock`): the spear's model at 0.7,
          standing 1.75 blocks tall on its block, a decoration that drops itself (end of the blocks group). It
          replaced every lightning rod that stood in for a spear in the igloos, the lodge, the barn and the
          decorations. **Nothing over a planted spear** (the user, October 26, 2026: in the igloos the spears stuck up
          through the snow, the lightning rods having been 1 block tall): every template's check
          (`villagekit/checks.py`, igloos, decorations and whole villages) fails on a spear with any block over it;
          the Twin Hunters' two and two of the Workshop's four stood against the dome's wall and moved a step in.
        - **The mounted skulls** (`dross:alpha_moose_skull`, `moose_skull`, `rimehorn_skull`; `HuntSkullBlock`, its
          `facing` and `wall`): placed on top of a block a skull stands there (on a post) facing whoever placed it,
          against a block's side it hangs there facing out. Bare bone skulls without the lower jaw, made by
          `tools/huntsman/skulls.py` with the Rimefall kit from the animals' own shapes (the moose's antlers,
          `d06_huntsman.antlers`; the Rimehorn's horns), exported as baked block models (Forge's OBJ loader:
          `models/block/hunt_skull/`, no block entity, so a village of them costs nothing to draw; the Rimehorn's
          drawn translucent for its clear ice): the Alpha Moose's (old frosted, cracked bone, its great palm antlers
          hung with icicles), a bull moose's (clean bone, no icicles), a Rimehorn's (a long low rhino skull, its two
          horns of clear ice); since October 23 **life size**, the size of the animals' own heads (the user: "the size
          of their actual skull size, not a downgrade"; `skulls.py` builds each at its animal's scale, `alpha_moose.K`,
          `moose.K`, `rimehorn.K`): the Alpha Moose's 5.2 blocks across its antlers and 2 tall, a bull's 3.7 across and
          1.4 tall, a Rimehorn's 1 wide, 2.8 tall with its horn and 2.4 long (until then 3.8, 2.8 and 2.1). Preview `boss-previews/rimefall/huntsman/
          skulls.png`. In the trophies group after the Rat King's. **Drops** (`SkullDrops`): the Alpha Moose always,
          every time it dies (a fight broken off and won again gives another); a grown bull moose or a grown Rimehorn
          1 in 10, plus 1 in 50 a level of Looting, only when a player killed it.
        - **In the villages** (`tools/huntsman`): moose skulls crown the antler posts, the antler gate's beam, the
          antler lamps, the trophy board and the palm antlers' post (their antlers of birch fences gone; the palm
          antlers' an Alpha Moose's until October 25), the Alpha Moose's skull only the lodge's way in and the barn's door
          (the user, October 25, 2026: "only the Huntsman's home's front and the barn's front should have Alpha Moose
          skulls, the rest should be regular moose"; the barn's was a bull's until then), a bull's the corral's posts;
          Rimehorn skulls the
          skull posts, the skull lamps and the Rimehorn corral's corners; his yard's path between moose and Rimehorn
          skulls by turns. Skeleton skulls stay indoors and in the bone and skull heaps (a moose's antlers are too wide
          for a room). A decoration keeps room round its skulls' antlers and horns (`villagekit/dross_blocks.REACH`,
          used by `villagekit/decor.py`). The barn's gables now start on its end walls (a slit ran along their tops,
          and only the old block-built moose head held its roof to the walls in the build's check).
        - **The Huntsman Spawn Egg**: drawn whole (a spawn egg has only two tints), tinted white. First in cream,
          glacier blue and brown (the user's colours), then redrawn on October 23 (the user: "the spawn egg sucks"),
          and that day the user picked H2 from the drawn options (`tools/eggs/eggs.py`, below; `tools/huntsman/egg.py`
          is gone).
        - Headless tests (`spear/HuntGearGameTest`): the recipe's shape, a stab's 8 and its freeze, a throw that hits
          for about 8, freezes and comes back, every skull on the floor and on a wall facing each way, the planted
          spear, the Alpha Moose's skull at its death, a moose's 1 in 10 only for a player's kill.
      - **Lights inside the villages and their stairs** (stage 4 of the plan of October 22; the user: "we need some
        lighting inside the villages, not just the outside ... big poles and stuff", and the top of the stairs "doesn't
        meet the ground") [built, not yet looked at in-game] (`tools/huntsman/village_designs/warren.py`, the props
        `court_lamp` and `lane_lamp` in `villagekit/props.py`): every courtyard has tall poles of stripped spruce round
        its floor (one every 7 blocks, 1.8 in from its rim: a fence crossbar on top with a lantern hanging from each
        end), every lane poles on its banks by turns (one every 9 blocks, an arm reaching out over the lane with a
        lantern); always there (not decorations). Every staircase (up out of a courtyard and the lodge's lane) ends on
        a **landing**: 2 rows of snow past its top step, 5 wide, solid snow 3 deep under it and nothing over it or its
        top steps 2 up (a snow layer or a plant of the world's), a lantern post beside it. The bone arches over the
        lanes stand at least 5 blocks from any stair or landing, their feet sunk 3 into the ground. A courtyard's own
        steps that ran into the lodge's lane are gone (the lane and its stairs are the way up there). Checked on every
        build (`villages.py`): every landing solid at the ground and clear over it, with and without the decorations;
        no courtyard, lane or step floor under light 1 (a last dark nook beside an igloo's wall is filled with snow).
      - **Fixes from the user's play test of October 23** [built, not yet tested in-game]:
        - **One model for the Wild Hunt** (the user: "the movement is still glitchy when he aims and moves ... make
          them one model then separate the models after the split"): while he rides it, the Alpha Moose wears one
          model of the two together, `wild_hunt` (`tools/rimefall/wildhunt_model.py`, run by `mobs.py` whenever it
          builds the Alpha Moose or the riding Huntsman: the moose's and the rider's bones in one file, the rider's
          renamed `r_...`, their textures side by side, 384 x 512; every animation of both, `animation.wild_hunt.*`),
          drawn with three animation controllers on the moose (`AlphaMoose.registerControllers`): its own animation,
          the rider's (the Huntsman's synced animation and its clock; his gallop on the moose's beat) and
          `carry_<the moose's animation>` (the saddle's motion, on the moose's own clock). So the rider can't lag,
          jitter or turn apart from the moose: they are one thing on screen. The Huntsman is still there (his hitbox,
          his shots, his fight) but isn't drawn while he's in the saddle (`HuntRenderer`); at the split he gets off,
          his own on-foot model appears, and the moose goes back to `alpha_moose` (`HuntAnims.WILD`, `HuntAnims.raw`,
          `AlphaMoose.isRidden`; `HuntsmanClientEvents` picks the moose's model).
        - **The split's leap timed with the rear** (the user: "the jump is too early, when the moose would neigh or
          whatever"): `ride_leap` is 1.4 s now (`huntsman_rider.ride_leap`): he rides the moose's rear up in the saddle
          (its `carry_rear`, fading out as he springs), springs off at 0.85 s, when it's well up on its hind legs
          (`LEAP_SPRING`), and lands at 1.26 s, 46 units out as before; the moose neighs at 0.7 s of its rear
          (`alpha_moose.REAR_NEIGH`, `HuntCues`; a placeholder, the wild moose's charge call pitched down, until the
          user picks sounds). The showcase plays the moose's rear with his leap, then its death after the leap.
        - **Life-size skulls** (above) and **his trophy corridor** (the user: "the Alpha Moose on the front of his
          door, then like a wall of Rimehorn and moose skulls inside his home"; their pick of three, a corridor): the
          lodge's way in (`igloo_designs/lodge_house.py`, `_trophy_corridor`) is a straight corridor 12 long, 7 wide
          and 6 tall inside (the hall's tunnel made long, wide and tall), behind a snow front with his doorway 3 wide
          and 4 tall, the **Alpha Moose's skull hung over it** and his banners either side; down its two walls six
          life-size skulls hang facing in, in three rows (4, 7 and 10 blocks in from the hall), a bull moose's (3 up,
          over your head) across from a Rimehorn's (2 up) and swapping each row; three lanterns hang down its middle.
          Outside, its roof steps up to a ridge, with ribs of packed ice every 3 blocks and snow lying between them.
          In the Huntsman's villages his lodge's box is 9 deeper for it (`LODGE_SIZE` 64 x 46) and the barn moved
          down with his door (`BARN_AT`), so his yard is as it was. (A trophy wall in the hall itself had room for only
          two life-size skulls between its curving walls, his seat and the furniture.)
        - **The spawn egg** redrawn (above).
        - Headless tests: `HuntsmanShowcaseGameTest` checks the `wild_hunt` files hold every animation of the moose and
          the rider and a `carry_` for each of the moose's.
      - **The user's second look of October 23** [built, not yet tested in-game]:
        - **The Wild Hunt's walking stutter** (the user: "the walking stutter with the hunt also looks weird"): the game
          sent the pair's positions every 3 ticks (vanilla's default), and a move of over a block was shown at once,
          not slid (`HuntMob.SNAP`, meant for his leap and backstep), so a galloping moose (about 1.3 blocks between
          updates) hopped. Now their positions are sent every tick (`updateInterval(1)` in `registry/ModEntities`) and
          only a move of over 2 blocks snaps (the leap and the backstep, about 3).
        - **The Alpha Moose's hitboxes** (the user: "increase his hitbox near his legs"): it's 6.7 blocks long and its
          hitbox a square 2.8 across round its middle, so its legs, chest, rump, head and neck stuck out of it. Three
          more hitboxes (`AlphaMoose.PART_SPOTS`, the wild moose's `RimefallBodyPart`, measured from its model): its
          chest and front legs (1.9 ahead) and its rump and hind legs (1.9 behind), each 2 wide from the ground to its
          back, and its head and neck (3.4 ahead, 1.6 wide, 2.7 to 5 up). A blow on one hurts it like any other (in the
          Wild Hunt off the shared bar). They count as the Huntsman's partner (`HuntFight.isPartner`), and what either
          of them shoots or throws flies through the other and its hitboxes (`HuntsmanFightEvents.onImpact`, Forge's
          `SKIP_ENTITY`: his arrows from the saddle would have hit the moose's head). The Huntsman's own legs were
          already inside his hitbox. Headless test: `HuntsmanFightGameTest.theMoosesLegsAreHitboxes`.
        - **No teeth on the skulls** (the user: "the teeth also look very bad"): the moose skulls' cheek teeth hung
          under their faces as a row of loose stubs and the Rimehorn's sat half out of its jaw; both are gone
          (`tools/huntsman/skulls.py`; real moose and rhinos have no front teeth, and the jaw now ends cleanly).
        - **Drawn spawn eggs for the three bosses** (the user: "a wolf-like hat on top with black under, then his blue
          eyes; do that for the Cinder Colossus and the Rat King; give me options I can pick from"): `tools/eggs/eggs.py`
          draws each option as pixel art on vanilla's own egg shape, shaded like vanilla's, and writes an option sheet
          per boss (`boss-previews/<biome>/<boss>/spawn_eggs/options.png`, each shown big and in an inventory slot).
          **The Cinder Colossus: C1, "Dormant shell"** (the user: "C1 is good for dormant shell": scorched stone and
          obsidian, lava glowing up one great crack from its crater; the others: C2 twin volcanoes, C3 three eyes,
          C4 lava core, C5 cracking). **The Rat King: R1, "Crowned rat"** with its crown centred (the user: "make the
          crown more centred": his rat face filling the egg, round pink ears, beady eyes, pink nose, whiskers and buck
          teeth, his gold crown with its green gem on top; the others: R2 crown and cape, R3 red eyes, R4 plague orb,
          R5 plague spots). Their item models are now `item/generated` on the drawn texture and their tints white
          (`DrossColors.COLOSSUS_EGG_*`, `RAT_KING_EGG_*`), like the Huntsman's. **The Huntsman**, five options
          with the wolf in his own hood's colours (the user: "make the wolf similar to the colour of the Huntsman's":
          dark slate fur with frost on its tips, `d06_huntsman`'s pelt): H1 the hood (ears, the wolf's eyes, muzzle and
          nose, black under it, his blue eyes), H2 with his white fangs, H3 with fangs and his bone antlers, H4 with
          fangs and his pale mantle round the bottom, H5 all of them; **the user picked H2** ("h2": the wolf hood in
          his colours, its two white fangs over the black, his blue eyes).
      - **The user's third look of October 23** (planned with the user first: "let's plan first"; their answers in
        brackets) [built, not yet tested in-game]:
        - **The arrow rain** ("it needs to spawn more than the visual arrows"; he shoots 12 up, four volleys of three:
          "48: 4 per arrow"): 48 come down in both stages (`RAIN_ARROWS`, `RAIN_ARROWS_STAGE2`; 15 and 10 before, which a
          player standing still was hit by about once in six rains), over 1.5 s (`RAIN_SPREAD` 30 ticks), crowded towards
          where you are (a spot's distance from the middle is the radius times a random 0-1 to the power 0.75,
          `RAIN_SPREAD_POWER`; standing still in it you take about two), still with no warning. **Then (October 24,
          2026) the arrows he looses are the ones that come down** (the user: "the hunter's arrows that he launches go
          one way and the arrows that actually hit you just spawn in ... make it so you see arrows go up from the
          hunter's bow ... no, don't make arrows spawn in, just make them aimed at you automatically"; and against Pond
          Skaters the rain didn't hit them): each of the 12 he looses up leaves his bow as a fan of 4 real frost arrows
          (`RAIN_PER_ARROW`; 48 in both stages), each on a high arc worked out with an arrow's own drag and gravity
          (`HuntFight.launch`) to a spot within 5 blocks of where his target will be (`RAIN_RADIUS`, `RAIN_SPREAD_POWER`
          0.8, led by its movement up to 6 blocks: `RAIN_LEAD_MAX`), each its own flight of 34-46 ticks (`RAIN_FLIGHT`),
          and as it comes down it steers towards its spot round where the target is then (`RAIN_STEER`, `HuntFight.steer`;
          its client told every tick). Measured (`HuntProbeGameTest.rainProbe`, from 14 blocks): a villager standing took
          3-4 of the 48, one walking across 6-8, a Pond Skater standing 10-16; every arrow starts within 1.5 blocks
          of his bow, none in the sky (a first try never steered: a new arrow first moves the tick after it's loosed, and
          seen unmoved it was taken for stuck in the ground). **Then (October 25, 2026) the user's own way** ("arrow
          leaves his bow, then they disappear at a certain height while still going up, then you spawn in the arrows
          above the target x blocks above, so it seems like those are his arrows"; the low arcs were "this sad little
          arrow thingy"): each of the 12 he looses shoots up fast (`RAIN_UP_SPEED`, a full draw) and vanishes 16 blocks
          over his bow, still climbing (`RAIN_VANISH_HEIGHT`, `HuntFight.vanishHigh`; on show too); for each, 4 frost
          arrows appear 22 blocks over spots round his target (`RAIN_HEIGHT`), 0.5-1 s after he looses it (`RAIN_DELAY`,
          `RAIN_DELAY_SPREAD`), a little back towards him (`RAIN_SLANT`), and streak down onto them in about 0.6 s
          (`RAIN_FALL_TICKS`), steering as before (`HuntFight.rainFor`, `dropArrow`); spread within 6 blocks
          (`RAIN_RADIUS`, `RAIN_SPREAD_POWER` 0.7), 3 a hit (`RAIN_BASE_DAMAGE` 1.3). Measured (`rainProbe`, from 14
          blocks): his arrows vanished 16-17 blocks up, the falling ones appeared about 23 over the target; a villager
          standing took 0-4 of the 48, one walking across 1-7, a Pond Skater 8-13. **Then (October 25, after playing
          it: "don't make the rain of arrows so far ... the arrows don't seem to hit me that often, make them do less
          damage but more of them hit me")**: they come down within 2.5 blocks of the target (`RAIN_RADIUS`, was 6;
          `RAIN_SPREAD_POWER` 0.65), each hit half a heart (`RAIN_HIT_DAMAGE` 1, was 3), and every one counts: vanilla's
          half second of not being hurt again after a hit no longer stops the next arrow of the rain (most of the rain
          had hit a player in that half second and done nothing), and they don't push their target about
          (`HuntsmanFightEvents`, `RAIN_TAG`). Measured: standing 5-11 of the 48, walking across 4-7, a Pond Skater
          19-22.
        - **The Wild Hunt's health**: 250 (`WILD_HUNT_HEALTH`; "increase the Wild Hunt's health by 50").
        - **Two attackers at once in the Wild Hunt** ("the hunter needs to be shooting or hitting me with a spear while
          the moose attacks"): one table ran both of them, and he sat still while it charged. Now each has its own timer.
          The moose's goal (`MooseGoal`, both stages) uses all its attacks in the Wild Hunt too ("yes, all its
          attacks"; `WILD_MOOSE_CHANCES`: close ram 30, toss 20, stomp 20, bellow 10, ride off 20; mid charge 30, circle
          35, stamp 15, bellow 10, ride off 10; far charge 40, circle 40, stamp 20; very far charge 40, ride in 60; the
          back kick at once when a foe is behind it; he rides along with each, his `carry_` animations). His own saddle
          goal (`SaddleGoal`, `SADDLE_CHANCES`, pause 12 ticks) uses what fits where his target is ("use what fits where
          you are": his bow aims only to his left, the moose's antlers being in front of him): close thrust 50 (in reach
          ahead or on his right), horn 25 (ahead), shoot 15, rain 10; mid shoot 40, bola 25 (ahead), rain 20, horn 15;
          far shoot 50, rain 30, bola 20; very far rain 70, shoot 30; "shoot" is two arrows from the saddle
          (`ride_shoot`, 2.5 hearts each) at a target 4-28 blocks off within 60 degrees of straight out to his left,
          1.5 s between (`SADDLE_SHOT_*`). The circling hunt is now the moose's alone (it gallops round you for 6 s,
          keeping you on his left, `CIRCLE_TICKS`); he shoots from it on his own timer. (The user's approved table of
          October 20 for stage 1 is kept above as a record.) Headless test:
          `HuntsmanFightGameTest.theyAttackAtOnce` (both in a move at the same moment).
        - **After the split** (the user: "the moose always tries to attack me while the hunter shoots me down, or if I
          get close to the hunter it backs off or spears me based on its percentages"): as it was, plus **a quick
          shot** on foot ("yes, he keeps shooting"): whenever all his bigger moves are cooling down and his target is
          6-32 blocks off in sight, one plain arrow (`quick_shot`, 1.9 s, loosed at 1.15; 2 hearts,
          `QUICK_SHOT_*`, 1 s between), so at range he keeps shooting rather than only circling.
        - **The angry survivor**: kept as it is ("keep it").
        - **The backstep shot without the teleport** (the user: "when he does the back shot the hunter teleports forward
          ... he should be just there, no teleporting, and ready to attack right away"): the model's root carried him 3
          blocks back and the game moved him there when it was over, so as it went back to standing the model jumped
          back again and slid forward to him. Now the model only rises and falls and the game moves him back along
          with the leap, eased between its `jump` and `lands` moments (`HuntMob.glide`; never into a wall), the
          planted spear kept where it stood in the snow; and it's 0.35 s shorter (2.4 s: the bow away while he's still
          in the air, the spear back as he lands).
        - **The Huntsman a tenth smaller** ("10% smaller"; the moose as it is): `tools/rimefall/rimemobs/hunter_rig.py`
          `SHRINK` 0.9 (his models' scale `K`, his joints, his IK; in the saddle shrunk round his seat, lifted
          `SEAT_LIFT`, so his hips stay on the saddle; on foot round his feet; the saddle's quiver his hands reach for at
          the moose's own scale, `MOOSE_K`; in the saddle his cloak's part on the saddle and the rump keeps the moose's
          size, blending into his on his back between z 9 and 10, `d06_huntsman.CLOAK_MOOSE_FROM`/`_AT`, so it still lies
          where it was fitted: shrunk with him its sides came 1.7 units into the rump): on foot about 4 blocks to the top of his hood and 5 to his antler tips
          (4.5 and 5.6 before); his hitbox 1.1 x 4.0 (`registry/ModEntities`; 1.2 x 4.4), in the saddle 2.9 wide and
          3.6 tall from 3.87 over the moose's feet (`RIDER_*`), the heights he throws from scaled to match. His
          landing crouch (`land`) at his size too.
        - **The skulls: bone copies of the real heads** ("the skull should be the exact size of the head with the
          horns"; their pick: "bone copy of the real head"): `tools/huntsman/skulls.py` builds each animal exactly as
          its in-game model is (`rimemobs/alpha_moose.py`, `moose.py`, `rimehorn.py`: same bones, scale and build) and
          lifts the boxes of its head off unchanged, painted as bare bone (fur, face and muzzle bone; eyes, nostrils and
          mouth dark sockets; antlers antler bone, the Alpha's icicles, the Rimehorn's horns clear ice); its tack (the
          bridle and face plate) and its ears left off. Sizes (wide x tall x long, blocks): the Alpha Moose's 5.21 x
          2.39 x 2.21, a bull's 3.73 x 1.73 x 1.57, a Rimehorn's 1.23 x 2.94 x 2.18 (each its live head's, ears aside).
      - **The villages in Rimefall and the Huntsman at home** (the user, October 23, 2026: "add the villages to the
        Rimefall biomes ... make sure the hunter spawns in his village"; "the same logic: 3 Rimefalls with a guarantee
        of 1, and then the other 2 have a 50% chance of a regular non-hunter village"; "the village should not be on the
        ice lake"; "it goes out infinitely: the first 3, then the next 3"; their pick for him at home: "home, simple")
        [built, not yet tested in-game]:
        - **Where** (the boss-site planner, step 12; Dimension's `dimension/rimefall/RimefallVillages`): Rimefall now
          has a boss, so its groups of 3 patches (nearest the hub first, out forever) work like Blightwood's: in every
          group the seed picks, among the patches where one fits, the one with **the Huntsman's village**
          (`BossSites.HUNTSMAN_VILLAGE`, slot 0; one of his two designs), and each of the other two gets **a regular
          hunter village** half the time (`HUNTER_VILLAGE`, `BossSitesTuning.HUNTER_VILLAGE_CHANCE` 0.5; one of the
          nine regular designs). Each patch keeps its lake and herds (`RIMEFALL_AREA`) and has at most one village.
        - **The fit** (`RimefallVillages.plan`, from the noise alone, the same every time for a seed; numbers in
          `RimefallTuning`, "Hunter villages"): of the patch's deepest spots (`VILLAGE_TRIES` 16, 24 apart), the one
          whose ground under the footprint is flattest (cut and filled to its median height); the footprint and its
          16-block blend ring at least 6 blocks inside the patch (every 16-block cell it covers checked: sampling its edges alone once let a village reach out of its patch, October 23) and the shore's width plus 12 off the lake's edge
          (never on or by the big lake: another boss will live there); the ground under it may step at most 10 blocks
          from the median; its design and which way its way in faces are picked by the seed among those that fit (3
          designs tried). **Relaxed** (the planner's last try for a group's roomiest patch; a regular village's
          fallback too): 48 spots 12 apart, a step of up to 24, and only the village itself must be in the patch (its
          blend ring may run over the border). Herd spots keep 24 blocks off a village (`HERD_VILLAGE_CLEARANCE`).
        - **The Huntsman's spot comes before the lake** (his villages are about 200 x 240 and a Rimefall patch about
          325-370 across, so with the lake planned first half of the groups had no room for him): each patch keeps a
          place for his village first, from the land alone, and its lake goes round it (`RimefallAreas.plan`): the
          big lake round any of his places (the best first, at most 40, `VILLAGE_RESERVE_TRIES`), else the small one,
          else (no lake fits round any of them) the lake first and his village wherever it then fits. Measured over 8
          seeds and Rimefall's first 6 groups (`dimension/rimefall/VillageFitProbeGameTest`, in the `dross_speed`
          namespace: `-PgameTestNamespaces=dross_speed`): his village in 46 of 48 groups (17 relaxed; the other two
          groups' patches are all too small: the roomiest 114 and 94 blocks deep), a regular village in 26 of the 42
          kept patches whose roll came up, and lakes 100 big, 33 small, 11 none of 144 patches (106, 27 and 11 with
          no villages).
        - **Built with the land** (structures `dross:huntsman_village` and `dross:hunter_village`, Boss's
          `boss/huntsman/village/HunterVillageStructure` and `HunterVillagePiece`, placed by the planner's
          `dross:boss_site` placement, in the surface structures step): a chunk at a time, each part of it on its own
          ground since October 23, 2026 (the fourth look's part 3, above: its zones; until then the ground under the
          whole village was cut and filled to one level and blended back to the land over 16 blocks), each column
          keeping its own top blocks; then the village's template (its pens' animals with it) and its decorations, each
          kept with the village's own 1 in 2 roll (the same in every chunk). Rimefall's trees, ice spikes, boulders,
          ponds, Frostblooms and snow drifts keep 6 blocks off its zones and decorations (`NotOnRimefallLakeFilter`), and
          the world's tidy-up leaves it alone (`TidyUpFeature`).
        - **The Huntsman at home** (Boss's `boss/huntsman/village/HuntsmanVillages`, `HuntsmanVillageData`): when a
          player (not a spectator; since November 9, 2026 only one whose Blind Oracle quest has reached him: step 19) comes within 160 blocks of his yard (`HunterVillageDesigns.Design.homeX`/`homeZ`:
          in front of his lodge) and its land is loaded with its entities, he and his Alpha Moose come there, him in
          the saddle, calm (never on Peaceful); calm, they stay within 24 blocks of it (`HuntsmanTuning.HOME_WANDER`);
          the fight starts when he spots a foe, as anywhere; a fight broken off far from home puts them back in the
          yard (`HOME_RETURN` 16). One pair per village (its UUID and the pair's number saved for the village, the
          village on both of them as `DrossHome`; an older pair that loads after a newer one came is removed). **Beaten
          (both dead, `/kill` too), never again** there; removed without dying (Peaceful) isn't beaten: the next player
          near finds a new pair. (The patrol 80 blocks out, the chase and the 7-minute comeback below aren't built:
          "home, simple".)
        - **Commands** (World site's `command/GotoVillage`): **`/dross goto lair huntsman`** the way into the nearest
          Huntsman's village (from you in the Dross, from the hub elsewhere), facing in, with a note (he's at home,
          beaten, or never on Peaceful); **`/dross goto village`** the nearest village of either kind
          (`goto village <x> <z>`: the one nearest that spot); **`/dross locate villages`**, a test tool for now (the
          user's "temporary command"): the 5 nearest villages in chat, their kind (the Huntsman's in antler amber,
          `DrossColors.HUNTSMAN_VILLAGE_LABEL`), where, how far and how many igloos, each with a [go] button.
        - **The hunters to pick from** (the user: "give me in a showcase like 10-12 villagers that can spawn, 2 blocks
          tall, that are similar to the Huntsman"): twelve designs, Nos. 10A-10L (`tools/rimefall/rimedesigns/
          d10_hunters.py`; previews `boss-previews/rimefall/hunters/`): 10A young tracker, 10B village elder, 10C
          trapper, 10D archer, 10E javelin thrower, 10F butcher, 10G tanner, 10H ice fisher, 10I snow scout, 10J
          shield-bearer, 10K horn-blower, 10L herder, each about 2-2.5 blocks tall, worn by the gallery's frozen
          statues (`RimefallDesigns.HUNTERS`, numbers 11-22; not in the gallery). **`/dross showcase hunters`**
          (`command/HunterShowcase`; replaced the next day by the Frostfolk's showcase, below): the twelve in two rows of six ahead of you on snow, the back row a step up, a
          packed ice post and a sign in front of each ("No. 10A", "Hunter", what he is); running it again replaces
          them. Looks only for now: the user picks, then they come to the villages.
        - **His trophy candidates** (the user: "give me 10-15 options ... like the trophy you get when you kill the
          bosses"): fifteen poses for a 1x1x1 trophy block like the other bosses', previews only for now
          (`tools/rimefall/hunt_trophies.py`; `boss-previews/rimefall/huntsman/trophies/candidates/`, `index.html`),
          each drawn in the outline of its block: 1 The Wild Hunt (at a gallop), 2 Riding Down (the spear thrust at a
          gallop), 3 Horn of the Hunt (riding), 4 Rain of Arrows (riding), 5 The Circling Shot, 6 The Bola, 7 The
          Rearing (the moose on its hind legs, him in the saddle), 8 Full Draw (on foot), 9 Leaping Strike, 10 The
          Javelin, 11 Spear Sweep, 12 The Hunter's Call (on foot), 13 Alpha's Bellow (the moose alone), 14 Antler Toss,
          15 The Hunter Hunted (both fallen). The user picked 2, 4 and 7, and asked for two more (below).
        - Headless tests: `boss/huntsman/village/HunterVillageWorldGameTest` (`hunterVillagesArePlanned`: Rimefall's
          first 4 groups, a Huntsman's design in the boss's patch and regular ones only on the others, inside the patch,
          off the lake and its shore, no herd spot in a village, the same planned again; `huntsmanVillageIsBuilt`: the
          nearest Huntsman's village generated, its template's packed ice and snow blocks in place, ground to stand on
          at its way in and in his yard; he comes home once in the saddle with his home, a new pair after he's removed,
          none once beaten) and `command/GotoVillageGameTest` (the list, `goto village`, its [go] button's command and
          `goto lair huntsman`).
      - **The user's fourth look of October 23, part 1: the fight and the skulls** (the to-do list made with the user, then
        "go") [built, not yet tested in-game]:
        - **His arrows hit now** (the user: his bow "doesn't hit when he rides and tries to shoot me"): measured with a
          probe (`boss/huntsman/HuntProbeGameTest`, namespace `dross_probe`: him in the saddle on a floor in the sky, a
          villager that can't die as the target), a still target was hit at 6, 12 and 20 blocks, one running across his
          line at a sprint (0.28 blocks a tick) 0 of 6 at 12 and 20: the server never knows a player's speed, so he aimed
          where it had been. Now every Huntsman remembers his target's last 5 spots and leads his shots from them
          (`HuntMob.motionOf`, `HuntFight.aimAt` with the shooter, worked out twice for the time to the spot); the bola
          and his thrown spear too. 36 of 36 hit after. **Every arrow of his frosts you** now (his saddle shots, the
          quick shot and the backstep's had none): Slowness and frozen ticks, the aimed shot's freeze as before.
        - **A shot for each direction from the saddle** (the user: "make a shot animation for each major cardinal direction,
          that way the moose doesn't have to move in the direction perpendicular to you"): `ride_shoot` (his left) and
          new `ride_shoot_front` (past the moose's head on its left, the bow held high while he nocks), `ride_shoot_right`
          (twisted about 80 degrees round to his right) and `ride_shoot_back` (over his left shoulder, a Parthian shot),
          two arrows each (`tools/rimefall/rimemobs/huntsman_rider.py`, `SHOT_DIRECTIONS`); the saddle goal picks the one
          for where his target is (ahead within 45 degrees of the moose's front, behind past 135, else left or right:
          `HuntsmanTuning.SADDLE_SHOT_FRONT`/`_BACK`). Their check: nothing of his bow into the moose; the hand's sweep to
          the quiver behind his right leg crosses his chest for one frame in the back shot (2.2 units), like the horn's.
        - **Close up, his spear; running away, his bola** (the user: "when I am right next to his moose he should use his
          spear more often ... if I am running away he should use his bola to slow me down"): the saddle's close row is
          thrust 70, horn 15, shoot 15 (was thrust 50, horn 25, shoot 15, rain 10); a target running away from him at
          0.12 blocks a tick or more within the bola's reach gets it at once when it's ready (`SaddleGoal.react`,
          `BOLA_FLEEING_SPEED`), and the bola now reaches 120 degrees round from the moose's front. Stage 2 stays ranged.
        - **The cracking stamp's spikes of clear ice** (the user: "use that clear ice we created for some of the models ...
          smaller spikes on the ground clumped up, then the main [one] a giant [spike] around 1.5 blocks tall that slows
          you down and knocks you into the air"): `tools/huntsman/ice_spike.py` makes one spike of the models' see-through
          ice (the Rimehorn's horns' material: a column tapering to its point, three shards leaning off its foot; block
          `dross:hunt_ice_spike`, only shown as block displays, no item); where the cracks end 7 small ones burst up
          (0.35-0.75 of a block, leaning out, growing over 3 ticks), and 7 ticks later the big one, 1.5 blocks tall,
          grows up under you over 4 ticks: 10 damage, thrown up hard (`STAMP_LAUNCH` 0.95, was 0.6), Slowness II for 3 s
          and frosted (`HuntFight.spikes`, `bigSpike`; numbers `STAMP_*`). Its picked sound (version 1) has both.
        - **He hunts** Pond Skaters, grown Rimehorns and grown moose (the user: "not the children"; never a hunter
          village's penned ones: `HuntFight.isFoe`); players still come first.
        - **He patrols his village** (the user: "the Huntsman should be patrolling the village ... when he comes into view
          he should already be moving around"; their pick: a loop just outside the village's lights): a rounded ring 20
          blocks outside the village's footprint (`HuntsmanVillages.patrolLoop`: 24 points on a superellipse of power 6),
          the calm moose riding it point after point at 0.7 of its speed, skipping a point it can't reach
          (`PatrolGoal`; the loop saved on the moose as `Patrol`); he comes at its loaded point furthest from the nearest
          player, already riding on; after a fight broken off far from home they go home and take the loop up again from
          its nearest point. (The wider 80-block loop and the chase below aren't built.)
        - **The skulls lie level** (the user: "they sit weird on poles"): the bone copies kept the animals' heads' tilt
          (23-24 degrees nose-down); standing, each skull is turned so its head line (its biggest box's long axis) lies
          flat, resting on its jaw, and centred on the skull itself (not its antlers or horns) so it sits balanced on a
          post; on a wall it hangs as before. Its **hitbox** fits its skull (the box round its bone, as much as lies in its
          block, made with the models: the generated `boss/huntsman/skull/HuntSkullShapes`, turned to its facing).
        - Headless tests (`HuntsmanFightGameTest`): `thePatrolGoesRound`, `heHuntsGrownAnimals`; the keeper's test accepts
          him on his patrol.
      - **The user's fourth look of October 23, part 2: his trophies** [built, not yet tested in-game] (the user's picks of
        the fifteen candidates: "I like 4, 2, 7; make 7 but make a 7 that is the same but him shooting his bow; also
        make one where the moose is doing its ice slam attack and the Huntsman is ... jumping off its back shooting his
        arrow"; Boss area, `boss/huntsman/trophy/`, copying the Rat King's, step 9): `dross:huntsman_trophy`, a 1x1x1
        decorative block, a miniature of the Wild Hunt (their real models and textures, no base), about a ninth of life
        size (`MAX_SCALE` 0.115 in `tools/huntsman/trophies.py`, so the moose is about one size in all five). Five designs
        (a `design` block state, 1-5), each turned on its block so a player standing in front of the placed trophy sees
        its best side: **1 Riding Down** (candidate 2: his spear driven down past the antlers at a gallop; seen three
        quarters from the spear's side), **2 Rain of Arrows** (candidate 4: his bow drawn high, three arrows on the
        string; from his bow's side), **3 The Rearing** (candidate 7: the Alpha Moose up on its hind legs, him in the
        saddle; side-on, his right), **4 The Rearing Shot** (new: the Alpha Moose rearing, its front hooves up and its neck stretched
        out, him turned in the saddle with his bow drawn level back over its rump, side-on from its right; since October
        24, 2026, the user, with three pictures of riders on rearing horses: "the moose should neigh, but he should aim
        his bow parallel to the ground"; it was him loosing into the sky; a level shot ahead runs into the moose's neck
        and palm antlers however it's turned; its own draw, `shot` in `tools/huntsman/trophies.py`, aimed up in the saddle
        as far as the rearing tips him back), **5 The Parting Shot** (new: the moose's cracking stamp, a clump
        of the clear-ice spikes bursting up in front of it (the big one and six small, as the fight's), while he leaps
        off its back: him on foot, mid-air beside and above its rump, leaning back, his bow drawn forward, from his
        backstep shot). Made by `tools/huntsman/trophies.py` (held GeckoLib animations
        `animation.huntsman_trophy.design_<n>`; one model of the moose's, the rider's and his on foot's bones side by
        side under one bone that turns and centres the figure, and the spikes, `geo/block/` and `geo/item/
        huntsman_trophy.geo.json`; their textures side by side, 512 x 512, drawn like the boss: cut out, the glow
        full-bright, the clear ice blended, its glow; the generated `HuntsmanTrophyModels`; previews
        `boss-previews/rimefall/huntsman/trophies/`, `index.html`). Each design's spear, bow, arrows and body are checked
        against the moose (in the saddle only what sits there at rest too: his spear's butt in its cup 1.1 units, his
        chest against the cantle 0.4-1.5) and the spikes against both. Exactly the other trophies' rules: placed on the
        floor facing the placer, any tool or a bare hand breaks it and it drops itself with its design (pick-block too),
        never burns, blast resistance 1200; the item shows the 3D figure, is fireproof, never despawns, its tooltip
        "No. N: name" and the gray hint; **right-click** turns it to the next pose (1 > 2 > 3 > 4 > 5 > 1; main hand,
        sneak with an item to skip, not in adventure mode) with a click, a crunch of snow and a puff of frost. Now and
        then the moose's frosty breath at its muzzle, and in No. 5 snowflakes off the ice. **The drop**: with "The Hunter
        Hunted" and for the same players (the player credited with the last kill and every non-spectator within 40
        blocks), each gets their own **No. 1, Riding Down** (`HuntsmanTuning.TROPHY_DROP_DESIGN`), straight into their
        inventory (a full inventory or a dead player: the shared `TrophyRewards`); never for `/kill`. Dross tab: the
        five at the end of the trophies group (after the mounted skulls). `/dross showcase trophies huntsman`
        (`command/TrophyShowcase`) places the five in a row on pedestals with signs. Headless tests
        (`boss/huntsman/HuntsmanTrophyGameTest`): the cycle, the break drop and pick-block, a trophy for the killer and
        a player near but not one 60 blocks off, none for `/kill`, the showcase row.
      - **The user's fourth look of October 23, part 3: the villages on the land** [built, not yet tested in-game] (the
        user: "I don't like the way you just destroy the biome around it to make it flattened out ... it should be like
        an actual village, the same way the houses spawn in the village; if there are hills or trees that don't
        interfere with the spawning of the village then that's fine"; their pick: each courtyard on its own ground):
        - **Each part on its own ground** (`boss/huntsman/village/HunterVillageZones`, `HunterTerrace`,
          `HunterVillagePiece`; the zones made with the templates by `tools/huntsman/village_designs/warren.py`
          `_zones`, written by `villages.py` as `data/dross/hunter_village_zones/<id>.json`): every column of a village
          belongs to a zone or to none (the world's own land, left as it is: its trees and hills between the parts
          stay). A zone is flat at its own level, the median of the land under it (from the noise, when the village is
          planned: `RimefallVillages`, so every chunk agrees): a courtyard with its ring of igloos, the warren igloos
          behind them and their passages; the lodge with its yard and barn; each pen; the shrine; each Rimeberry Patch;
          each light of the ring; each decoration on the open ground (its box). A lane slopes between the two zones it
          joins, a block at a time, with a spruce stair at each step (its two courtyards are pulled together until it
          can climb a block every 3 blocks, `HunterVillageZones.LANE_RUN`); a passage between two courtyards' igloos
          slopes the same way, a block a block. A lane igloo, a lamp on a lane's bank and a decoration in a lane take
          the lane's level where they stand; a path over the snow and the shrine's lantern posts follow the land column
          by column. Two maps, the blocks at the ground and under it and those over it, so a lamp's arm over a lane
          rides with its lamp. The ground under a zone is cut and filled to its level (a spot whose ground is more than
          6 blocks off a zone's level doesn't fit: `VILLAGE_ZONE_MAX_STEP`, 12 relaxed); round it the land is eased back
          a block a step, out to 8 blocks and only where it's that far off (`VILLAGE_SOFT_EDGE`; it was a 16-block ring
          blended round the whole flattened village). Rimefall's trees and boulders keep 6 blocks off the zones and the
          decorations' boxes, not off the whole village (`VillagePlan.keepsClear`). No drifts of snow over the open
          ground any more (it's the world's own). The Huntsman's home and the way in stand at their zones' levels.
        - **No packed ice in the floors** (the user: "weird ice squares on the bottom of the villages ... I don't like
          the ice squares"): the courtyards', lanes' and walls' linings (`sunken_warren.py` `LINING`, `LANE_FLOOR`,
          `COURT_FLOOR`) and the paths and plazas (`villagekit/props.py` `PATH`, `PLAZA`) are snow, Hoarfrost and gravel
          only (the troughs' rims and the doorways' frames, built of it on purpose, keep it).
        - **The barn's corral** (the user: "replace them with regular skulls, no need to put moose skulls on the bone
          fence"): vanilla skeleton skulls on its bone posts, facing out (`igloo_designs/lodge_house.py`).
        - **None of Rimefall's animals spawn by themselves in a village** (the user: "within the light perimeter no
          Rimehorns or skaters or mooses should spawn besides the ones within the fences"): moose and Pond Skaters
          never spawn naturally on a village's footprint or its soft edge (`RimefallAnimals.inHunterVillage`; spawn
          eggs and commands still work); the herds' spots keep off villages as before.
        - **Only the penned are tame** (the user: "a herd of Rimehorns that spawned in the village were passive; that is
          only for the Rimehorns that spawn within the villages' fences or the ones you bred"): each pen animal carries
          its pen's fence line in its own frame (`PenFrame`, written by `warren._pen_frame`); turned with the village,
          its facing turns with it, so on its first tick it finds the fence line again (`PenBox`; `boss/rimefall/Pen`),
          and once it's outside it, it's a wild animal for good; a calf born in the pen has its mother's.
        - Headless tests: `RimefallAnimalsGameTest.penAnimalsTameOnlyInTheirPen`; the planning test checks every
          village has its zones' levels and that no animal spawns by itself in it; the built village's test checks its
          packed ice and snow blocks at their zones' levels.
      - **The user's fourth look of October 23, part 4: the Frostfolk** [built, on show, from their spawn eggs and in
        the villages (October 24); their look remade on October 24; not yet tested in-game] (the user: "as soon as you
        kill one of them the entire village turns on you ... they remain hostile for, let's say, 10 minutes; they have
        25-30 [health]; a spear and circular shield one, an axe one, a long spear one, a bow and arrow one, then a horn
        dude with the flag ... make them interactable, a unique voice that is nice ... around 10-12 different classes,
        each its own spawn egg; these guys are all hostile to [Pond Skaters] and [they] will attack these guys ... the
        basic dudes, not the warriors, do 5; also add an elder who has scarred eyes and a beard and is the one with a
        sword; this guy has 50 health; if you attack him you can leave and it resets his anger after 10 minutes; he will
        be the one you can talk to"; their pick: five workers). **Their name** (October 24): the **Frostfolk**, never
        hunters or anything of the Huntsman's (the user: "DON'T CALL THEM HUNTERS").
        - **The model** (`tools/rimefall/rimemobs/frostfolk.py`, built by `mobs.py frostfolk`; October 24, 2026, the
          user: the first, the Huntsman's model at half size, "suck": "more like regular Minecraft villagers ... same
          build as a pillager ... blue hoods, different styles of hoods, maybe a rhino horn hood for the farmer ... capes
          and stuff, the wolf stuff ... as detailed as the Huntsman, no armour plates, just basic clothing"; then "they
          should not have human faces because of their hoods: their face should be black with blue eyes, their skin
          should not be seen; the elder should have a white scar and white beard, kind of like the Huntsman's face"): a
          pillager's build (about 2.1 blocks to the top of a hood), no face under the hood but darkness and two glowing
          blue eyes, gloved hands, a tunic belted over trousers, fur-cuffed boots and sleeves, a capelet; its texture at
          twice vanilla's detail (`DENSITY` 2), one texture per calling (its hood's blue, its clothes) and its glow (the
          eyes, `<calling>_glow.png`). Each calling's hood style, cape and tools on bones of their own, the others
          hidden (`FolkRole.shows`, `client/FolkRenderer`): **spearman** a peaked hood, a wolf-pelt cape, a spear and a
          round hide shield; **axeman** a thick fur-trimmed hood, a wolf pelt, an axe of ice; **pikeman** a tall pointed
          hood, a long spear; **archer** a deep cowl with a drape, his bow gripped through the middle of his left fist
          and carried level at his side (its front limb a little up ahead, its string under it), and on his back a quiver:
          one straight brown box leaning its mouth over his right shoulder, four small ice fletchings standing out of its
          top in two staggered rows, a strap across his chest (the user, October 25, 2026, after seeing it in the game:
          "just make a rectangle ... make it browner ... at the top have 3-4 small icy rectangles", and "the tips where
          the arrows' features are aren't aligned with it": its pieces were laid out along a line leaning the other way
          from the box, a Bedrock turn flips x, and the z-fighting fix had swollen the arrows' little shaft stubs into a
          lump; now every size is a whole unit and no two faces share a plane; before that the same day a black box with a
          rim of ice, "he should hold the handle, not the string": the bow hung off the outer side of his fist; the user,
          October 24: "the archer's quiver looks weird", then a brown tube with bands; for a while the bow was slung on
          his back); **horn-blower** a hood with a wolf's
          ears, a spear, a horn at his belt, the village's flag; **farmer** a Rimehorn's hide and horns over his hood, a
          hoe, a basket of Frostroots; **butcher** a close hood, a cleaver, a leather apron; **herder** fur ear flaps and
          a bobble, a crook; **fisher** an oilskin hood with a wide brim, a rod, a fish; **tanner** a fringed capelet, a
          rolled hide, nothing in his hands (his scraper gone: the user, October 24, 2026, "don't make the tanner hold
          any items"); **the elder** a long hood with its tail down his back, a long blue cape, a white scar
          down over his right eye (that eye gone under it: one blue eye), a long white beard, a sword of ice in its
          sheath across his back, its hilt over his right shoulder (one straight line since October 25, 2026: its pieces
          were turned the other way from the line they were laid along, like the archer's quiver, and its tip floated). **How they hold their tools** (the user, October 24,
          2026, twice: the tools "are not properly held", then "the items go through the arms when they should be in
          their hands"): each calling carries its tool one of three ways (`STYLE` in the generator, `FolkAnims.Carry` in
          the game), each with its own idle, walk, run, talk and chop: **pole** (the spears, the pike, the crook, the hoe,
          the rod) stood upright out of the front of its fist, its arm forward 40 degrees and its fist turned back as
          far; **hang** (the axe, the cleaver) held out ahead of the fist at right angles to the arm, the way Minecraft
          holds a tool, swinging with the arm; **free** (the archer, the tanner; the elder, whose chop reaches over his
          shoulder and draws his sword, which goes back on his back after). The fist grips a tool 1.5 pixels towards
          the side that part of it leaves from (`GRIP`), so a shaft never runs up the sleeve; the spear thrusts are
          underhand, the spear levelled under the raised forearm. The archer's bow is level in his fist (upright it rose
          up through his sleeve, `BOW_LEVEL`); to shoot he raises it upright, slid first to the outer side of his fist so
          neither it nor its string comes through his sleeve as it turns (`BOW_SHOT_OUT`; on the inner side it went into
          his chest). Checked on every build: no tool into a sleeve at all in any of its calling's animations (the
          sleeves on bones of their own, `CLIP_STRICT`; before, only the body was checked, and a tool sat inside the arm
          at rest). The fisher's fish hangs on his hook at the end of his line; the butcher's cleaver bigger, with a
          bright steel blade. 144 boxes, about 40 drawn per calling, cut out plus its head drawn again for the glowing eyes
          (`boss/client/PartLayer`) (the first model was 470, drawn four times: the user saw the Huntsman's
          village lag with about 85 of them). Animations keyed by hand, blocky like Minecraft's villagers: idle, walk,
          run, talk and chop for each way of carrying (`idle`, `idle_pole`, `idle_hang`...; `chop_sword` the elder's),
          spear_combo, thrust_sweep, quick_shot, aimed_shot, horn_blow; they die the vanilla way (tip
          over, flash red; the user: "just the regular death animation"). Checked on every build: each calling's tools
          never into its body or its sleeves in any of its moves, nothing z-fighting. Previews: `boss-previews/rimefall/frostfolk/`
          (`frostfolk.png`, one card per calling, `index.html`; `tools/huntsman/folk_preview.py`).
        - **Eleven callings** (`boss/frostfolk/FolkRole`), each its own entity type `dross:frostfolk_<calling>` (0.6 x
          2.0); **three spawn eggs** (the user, October 24, 2026: "just one for the elder, one for warriors and one for
          workers"): "Frostfolk Warrior / Worker / Elder Spawn Egg" (`FrostfolkSpawnEggItem`: each use a random calling of
          its kind; their hoods' blue, the kind's spots: `DrossColors.FROSTFOLK_WARRIOR|WORKER|ELDER_EGG_SPOTS`), in health
          / damage / armour: warriors **spearman** 30 / 4 / 4 (thrust, thrust, sweep, the Huntsman's combo), **axeman**
          28 / 6 / 3 (a chop), **pikeman** 28 / 5 / 3 (the thrust and sweep, reaching 3.6), **archer** 25 / 3 / 2 (real
          arrows of 2.5 from 7-22 blocks, keeping off; a punch up close), **horn-blower** 26 / 4 / 3 (the thrust and
          sweep; when his village turns on a player, his horn: Speed I and Strength I for 30 s to every villager within
          24); workers **farmer**, **butcher**, **herder**, **fisher**, **tanner** 20 health, no armour, a
          chop with their tool for 2-4; **the elder** 50 / 7 / 4 (his sword). Speeds 0.28 / 0.25 / 0.22; they walk and
          run at their real pace. Every number in `FolkTuning`.
        - **How they act** (`Frostfolk`): calm, they wander, look at you and hum now and then; right-click one and it
          talks (a line in chat, `<Frostfolk Elder> ...`, its talk animation and voice; `dross.frostfolk.<calling>.line.<n>`,
          how many each has in `FolkTuning`: the spearman and pikeman 2, the axeman and fisher 4, the elder 7, the
          rest 3 (the archer's last two the user's picks of eight); the user's edits of October 24, 2026: the elder's cabin that moves round the lake every winter, the
          fisher's lit house on the lake), but not while it's angry at you. **Hit one** and it fights you back until
          you're 16 blocks from it (`HIT_LEAVE_RANGE`); **kill one and every villager within 96 blocks rushes you**, three
          of them shouting and **every horn-blower sounding his horn**, until you've left their village (80 blocks from
          where each one lives: `VILLAGE_LEAVE_RANGE`; saved) (the user, October 24, 2026: "if you hurt a villager, that
          villager will hit you back, but if you leave the area, a 10-20 block radius, then he'll stop; if you kill a
          villager, all the horns will blow and all the villagers will start rushing you; you'll have to leave the
          village"; until then 30 s for a hit and 10 minutes for a killing). **The elder** stays angry at whoever hit
          him until they've been 48 blocks off for 10 minutes (`ELDER_NEAR`, `ELDER_FORGIVE_TICKS`; saved). They never hurt each
          other (no friendly fire), **hunt Pond Skaters, and Pond Skaters hunt them** (`PondSkater`'s targets); hurt by
          one, it fights back wherever the skater stands (Minecraft's own rule had a village's Frostfolk ignore anything
          outside its 24-block home) and calls the others within 16 blocks who aren't fighting (`HELP_RANGE`). They're
          drawn only within 40 blocks (`RENDER_DISTANCE`, times the video settings' entity distance). They never despawn;
          they die the vanilla way.
        - **Voices** (`tools/huntsman/sounds.py`, original): the villagers' hum, talk, hurt, death and the village's
          shout; the elder's own older hum, talk, hurt and death; each villager a little higher or lower, fixed by who
          he is (events `entity.frostfolk.*` and `entity.frostfolk_elder.*`, files `sounds/frostfolk/`,
          `frostfolk_elder/`). In `/dross showcase boss_sounds huntsman`. **The user's picks** (October 24, 2026): the villagers' hum
          1 and 2, talk 1-3, hurt 1-3, death 1 (without the croak it ended in), the shout 1; the elder's hum 1 and 2,
          talk 1-3, hurt 1 and 2, death 1 (without its croak). (Running the tool again once wrote the villagers' events
          into `sounds.json` a second time, and Minecraft drops a `sounds.json` with a key twice, silencing every Dross
          sound: the tool now counts them as its own and refuses to write a key twice.)
        - **`/dross showcase frostfolk`** (`command/FrostfolkShowcase`, replacing the twelve statues of the first
          designs): one of each calling, live but frozen, in two rows on snow (the warriors in front, the workers and the
          elder behind, a step up), a packed ice post and a sign before each (name, warrior / worker / "the one to talk
          to", health); right-click one and it talks; **`/dross showcase frostfolk idle|walk|run|attack|horn|talk`**
          (chat buttons) plays an animation on every one near. Running it again replaces them.
        - **In the villages** [built October 24, 2026] (the user's "about 1.5 to 2 villagers a bed"): put in each
          village's template with it (`tools/huntsman/village_designs/warren.py` `_folk`, numbers `FOLK_*`; placed like
          the pens' animals, `VillageAnimals`, each moved with its zone), its beds (homes, Barracks, the lodge) times a
          number rolled between 1.2 and 1.4 by the village's seed (1.5-2 until the user's play test of October 24,
          2026: "a little too many", then 1.0-1.2 until their next look the same day: "add a couple more villagers"): a
          regular village 15-35, the Huntsman's 64 and 65 (the generated
          `HunterVillageDesigns.Design.folk()`). **The elder** in the meeting hall (the one nearest the first
          courtyard), **a worker at each workplace** (the butcher in the Cookhouse, the tanner in the Tannery, the fisher
          in the Ice-Fishing Hut, a farmer in the Root House, the Lichen House and each Rimeberry Patch, a herder in the
          Storehouse and the Alpha Moose's barn, an archer in the Workshop), **a horn-blower** (two in the Huntsman's
          village), then a warrior for each Barracks bed, **at most 2 inside each Barracks** (`FOLK_BARRACKS_INSIDE`; the
          user saw it crowded with about 30: "make sure the armory count is not over 2 ... the rest of them should be
          outside"), the others on guard in the courtyards, and a villager for each other bed (warriors and workers about
          half and half), inside it, trimmed first if the roll came up short; the rest round the courtyards' fires (4
          blocks or more from the fire, clear of the rim and the decorations); facing any way, at least 1.6 apart, more
          than 2 blocks inside a doorway. Each takes the spot it's put on as its **home** on its first tick (the
          template's `VillageFolk` flag; saved as `Home`) and wanders within 24 blocks of it, walking back after a fight
          (`FolkTuning.HOME_RADIUS`, `MoveTowardsRestrictionGoal`); angry, it chases you anywhere. The Huntsman's and his
          moose's blows, arrows and ice never hurt them, so never turn them. `villages.py` checks each stands on a floor
          with room, with and without the decorations, in a zone. The village showcase clears a plot's old villagers
          with its animals.
        - Headless tests (`boss/frostfolk/FrostfolkGameTest`): every calling its own type, health, damage and egg;
          killing one turns the others near on the killer, not on a bystander; the elder forgives only after 10 minutes
          away; a Pond Skater and a spearman go for each other; a village's villager takes its home, keeps it through a
          save, walks back to it, and the Huntsman's blows never hurt it (`villageFolkKeepToTheirHome`); right-clicked
          they talk, angry they don't; the showcase lines up one of each, frozen, plays their attacks, and is replaced
          when run again. The village showcase test counts each village's villagers (its table's number, one elder).
      - **Where he is** (the user's answers): he spawns outside his village riding the Alpha Moose and **patrols a loop about 80 blocks out** round it; the fight starts wherever he finds you. **Running away**: he chases about 60 blocks past his loop, then stops and rains arrows on you while you're in range (about 40 blocks); once you're out of range or out of Rimefall, the fight is broken off: he (and the moose, whichever are alive) ride off and vanish, and **7 minutes later they come back together at full health**, the dead one too (the user: "you can't kill one of them, come back all healed up and kill the other"; 5-10 minutes, the pick left to me). Beaten (both dead), he never comes back, like the other bosses. **Then (October 24, 2026), after playing it: no vanishing** (the user: "don't add the thing where he disappears ... make it so he is still there, just that if you are gone for 3+ minutes then he goes back to full health; I don't want him to disappear for 7 minutes if I happen to leave, then can't fight him again"): see "The chase as built".
        - **The chase as built** [built October 24, 2026; no vanishing since the user's play test the same day; not yet
          tested in-game] (the patrol loop is the user's later pick, 20 blocks outside the village; numbers in
          `HuntsmanTuning`, "The chase"): a village pair keeps its patrol loop on both of them (`HuntMob.patrol`, so the
          one left alive has it). **The leash** (`HuntFight.pastLoop`, `held`): past `CHASE_PAST_LOOP` (24 since
          November 19, 2026, 60 before) blocks
          outside the loop, with its target further out still, it's held: none of its moves that travel start
          (`HuntGoal.TRAVELS`: the charge, run in, ride in, circle, the leap, close in, keep range; one going stops), it
          stands and uses the rest (his shots, the arrow rain, the bola, the horn; the moose's blows up close), falling
          back still allowed. **Got away** (`HuntFight.gotAway`): a player outside the loop and further than `HOLD_RANGE`
          (40) off, or out of Rimefall, is let go: they never pick them (`chooseTarget`) and, with nobody else to fight,
          head home (`headHome`: back to his yard if over `HOME_RETURN` blocks off), still hurt, and take up their
          patrol; still there to come back to and fight. **Healed** only when nobody has been within 64 blocks for 3
          minutes (`BREAK_OFF_TICKS`; both back at full health, a dead one too, him in the saddle). A village pair never
          starts a fight with a player standing outside Rimefall (its loop can reach past the biome's edge). (Built
          first the same day, then removed at the user's word: they rode off, vanished and came back 7 minutes later.)
          Headless tests: `HuntsmanFightGameTest.theChaseHasALeash` (the loop's distance; held 90 blocks past it, the
          moose goes no further out; its foe nearer the loop, not held), `aFoeWhoGetsAwayIsLetGo` (out of Rimefall in
          the test world: never their target, the fight not ended, neither removed, still hurt).
        - **His hunting ground** [built November 19, 2026, not yet tested in-game] (the user: "fix the bug where the
          Huntsman might go to other biomes and kill stuff, make him stay within near the village perimeter"): he went
          for any hostile mob, grown moose, Rimehorn or Pond Skater he saw, followed it out as far as his 60-block leash
          and shot what was further out still, so he killed things in the biomes round his village. Now a village pair
          goes for a mob only inside its patrol loop or within 16 blocks of it, and only in Rimefall
          (`HuntFight.onHuntingGround`, `HuntsmanTuning.HUNT_GROUND`: in spotting a foe, choosing a target and the last
          one that hurt them); a mob going for either of them it fights back as far as its leash, now 24 blocks past the
          loop (`CHASE_PAST_LOOP`, for players too). A spawn egg's pair (no loop) hunts anywhere; the Rage's enemies
          count anywhere. Headless test `HuntsmanFightGameTest.aVillagePairHuntsOnlyOnItsGround` (a zombie in sight off
          its ground: it stays calm; the same pair without a loop goes for it).
      - **The frame rate in the villages** [built October 24, 2026] (the user: "the frame rate at villages is still
        weird, find out what is causing this"): measured in the game (a temporary benchmark that built the Huntsman's
        village in a flat world and logged the frame rate from three fixed spots as it took the village apart, then
        was deleted): everything 47 / 84 / 60 fps; without the Frostfolk 80 / 218 / 57; without the campfires too 68 /
        225 / 92 (their smoke: over 1,200 particles); without the beds, chests, banners and skulls too 125 / 533 / 127;
        without the penned Rimehorns and the guards' armor stands too about 1,000. So the villagers, the 40-odd
        campfires' smoke, the block entities and the 7 Rimehorns (222 boxes each, drawn three times for their two ice
        horns) each took a share. Fixed: an extra GeckoLib pass (a glow, the see-through ice) is drawn only for the
        parts that show in its texture (`boss/client/PartLayer`, worked out once per model and texture from the
        texture's pixels: the Frostfolk's head for their eyes, the Rimehorn's horns, the Huntsman's and the Alpha
        Moose's eyes and ice; it was the whole model again); the Frostfolk fewer and drawn within 40 blocks; the
        villages' campfires the mod's **village fire** (`VillageFireBlock`, `dross:village_fire` and the soul kind
        `village_soul_fire`: a campfire's model, light and crackle, no block entity, a wisp of smoke now and then; the
        village tools still build and check with campfires, `villagekit/writer.py` writes the village fire). After:
        180 / 278 / 181 fps (the block entities about 10% of what's left: left as they are).
      - **The way in's moose skulls** [built October 24, 2026] (the user: "where are the moose heads, make sure 1 or 2
        of them"): every village has a bull moose's skull on a 4-high post either side of the top of its main steps,
        facing whoever comes in, outside the totems or inuksuks there; always there (until then a village's moose
        skulls all came on decorations kept 1 in 2, or on one of the seven designs of its ring of lights, so some had
        none) (`warren._entrance_skulls`, `ENTRANCE_SKULL_SPOTS`; `villages.py` checks every village has both). Bull
        moose's in his villages too (for a moment on October 25 they were the Alpha Moose's, then the user: only his
        lodge's front and his barn's front have the Alpha Moose's skull).
      - **The villages' paths and decorations, second look** [built October 24, 2026]: a path gets a stair only where
        it climbs a block onto ground that goes on (more path, a courtyard, or a zone of 36 columns or more: the
        shrine's, a pen's, a patch's), never round a one-block bump or onto a lamp's or a decoration's little patch (the
        user's screenshot: a ring of stairs round a single block); the ground under a kept decoration is its level all
        over its box, whatever zone it's in (a windbreak half on a courtyard's level and half on the land round it
        floated).
      - The end: XP and the advancement **"The Hunter Hunted"** (the user's pick; Quest's JSON) for the player with the last kill and everyone within 40 blocks.
    - **His boss bars** [built: the user's picks, October 20, 2026] (`tools/huntsman/`: `bossbars.py` (the looks from their picks, the texture, the preview, the Java), `bardesigns.py` (designs 9 and 1), `hunterbars.py` (design 11), `barkit.py` (pixel tools; previews use Minecraft's own font, read from the game jar in the Gradle cache)): **The Wild Hunt** (stage 1, one bar for both, frost white): **design 9, Skull Trophy** (a stag skull on the bar, his spear and bow crossed behind it); **The Huntsman** (stage 2, glacier blue): **design 11, Wolf & Antlers** (a wolf's head worn as a hood, a stag's antlers out of it); **Alpha Moose** (stage 2, antler amber): **design 1, Antler Frame** (his stag antler and the moose's palm at the ends); the last two each with its **blood-red angry look** (the survivor's bar once the other has died; the user: "I like the blood version for the rage mode"). Each keeps the spacing it had in the showcase the user picked from. One texture, `textures/gui/huntsman_bar.png`, and the generated `boss/client/HuntsmanBarArt` (each look's parts, its name's height and the room it takes); drawn by `boss/client/DrossBossBars` for bars named `boss.dross.huntsman.bar.<look>` (`wild_hunt`, `huntsman`, `huntsman_angry`, `alpha_moose`, `alpha_moose_angry`; his fight will name its bars the same way). **`/dross showcase bossbars huntsman`** (`boss/huntsman/HuntsmanBarShowcase`) shows the fight's three bars stacked to compare (in the fight stage 1 shows only the Wild Hunt, stage 2 the other two) for a minute, draining and filling; **`... angry`** the two angry looks. Preview: `boss-previews/rimefall/huntsman/bossbars/bars.png` (`index.html`). Headless test: `HuntsmanBarShowcaseGameTest`. Colours: `DrossColors.HUNTSMAN_BAR_*`. **How they were picked** (October 19-20): ten designs, 1 Antler Frame, 2 Hunting Horn, 3 Leather & Bone, 4 Cracked Ice, 5 Arrow, 6 Spear, 7 Fur Pelt, 8 Tracks in the Snow, 9 Skull Trophy, 10 Aurora Ice, each in all five looks; the user picked 9 for the Wild Hunt, liked 1 and 3 for the Alpha Moose and none for the Huntsman, so ten more for him alone in design 9's style (11 Wolf & Antlers, 12 Bone Pauldrons, 13 Bearskin Cloak, 14 Spear & Bow, 15 Quiver of Ice, 16 Horn & Antlers, 17 Claw Marks, 18 Trophy Belt, 19 Frost Hunter, 20 The Mask), of which they picked 11 ("these are the best"), then 1 for the Alpha Moose; the other eighteen, their textures, previews and showcase buttons were removed on October 20, 2026. Confirmed with the user: stage 1 shows one bar, The Wild Hunt (both of them together); at the split two bars, The Huntsman and Alpha Moose.
    - **The hunter villages** [built October 19; reworked twice the same day from the user's looks in-game; not yet placed in the world; the latest not yet looked at in-game] (the user's answers, October 19): no villagers yet; snow and ice, clear ice windows, nice insides. **Where they go** (later; like the sewers): in every group of 3 Rimefall patches one gets **the Huntsman's village** (the boss-site planner's slot 0), each of the other two a **regular hunter village half the time**; his village is a regular one plus **his own lodge and a barn** for the Alpha Moose. **Never by the lake** (another boss will live there: the Fisher Below), deep inside Rimefall, away from other biomes' borders (so a chase stays in Rimefall).
      - **Round 1** (ten designs and the lodge, archived: `tools/huntsman/village_designs/round1/`, `boss-previews/rimefall/huntsman/villages/round1/`): 1 Hearthfire Ring, 2 Whalebone Way, 3 Stockade Camp, 4 The Warren, 5 Sunken Hollow, 6 Windbreak Crescent, 7 Antler Camp, 8 Ice Lantern Way, 9 Snow Angel Circle, 10 Smokehouse Camp. **The user's picks**: "combine the sunken igloos and the warren igloos into something ... make sure it's big, min 10 up to 20 igloos", every decoration a 1 in 2 chance, chests never in the way into other igloos, everything facing the right way; the lodge with its flags liked, its barn and igloo to have more character (meat and bones round his area). Then, from the next look: "I want the villages to be massive: minimum 15 igloos, max around 20; the Huntsman's village around 25-30", "more life ... more blocks and stuff", "a herding thing with the rhino horn ... the regular villages have a moose or two", a meat block "over a center fire", "more interconnected ... I like the ravines you have in between" (the sunken lanes), no dirt showing anywhere (it showed in courtyards and behind furniture in igloos), and "make sure no mobs spawn in the igloos, so it's light enough with lanterns and campfires".
      - **The Sunken Warren** (`tools/huntsman/village_designs/sunken_warren.py`, the kit `tools/huntsman/villagekit/`, `villages.py`; see its README): courtyards dug three blocks down into the snow (Sunken Hollow), each ringed by igloos sunk into its rim with their doorways on its floor and a fire in its middle with a Roasted Meat Block turning on a spit, Frostbitten Log benches round it; sunken lanes join the courtyards, in loops (each courtyard to two others where it can), bone ribs arching over them hung with icicles; more igloos behind the rings joined by covered snow passages (the Warren); the first courtyard the biggest, the meeting hall at its back, steps down into it from the south (the way in). **8 layouts of 15-20 igloos** (15, 16, 17, 18, 19, 20, 16, 18; 4-5 courtyards, 5-7 lanes of which 2-3 loops, 117-163 blocks across, each with a fenced moose paddock of 1 or 2 moose; in every pen the hay and the water trough stand a block clear of the fence, which a check makes sure of: an animal steps over a fence from a block beside it, and a test moose once got out that way) and **2 Huntsman's villages of 26 and 29** (6 courtyards and more, his lodge and the Alpha Moose's barn at the north, joined to the nearest courtyard by a lane and steps up, and a big herding corral of Rimehorns: a male, 4-5 females and maybe a calf). Igloos by kind: sleeping (beds and fur bedrolls along the walls, at least one bed for every two igloos), cook (a fire under a smoke hole, a stew pot, a smoker), workshop (a fletching table, a grindstone, spears), trophy (skulls), storage (barrels, hay); every chest and table against a wall with the room in front of it open, never in a doorway or a passage's mouth. **Decorations** (100-190 a village, each its own group, kept by the game with a 1 in 2 chance: `HunterDecorFilter`): racks of drying meat (Meat Blocks), hides on frames, sleds with cargo, woodpiles, barrels, lean-tos with icicles, fishing holes, totems, lantern posts, banners, skull and antler posts, inuksuks, bone piles, heaps of skulls, butcher's blocks, Frostbloom patches. No coarse dirt, mud or dirt anywhere (the lanes and floors snow, Hoarfrost, gravel and packed ice).
      - **The Huntsman's lodge and barn** (`village_designs/lodge.py`): his great snow lodge (2 rims of packed ice, ice bands, a blue ice cap ringed with antlers) with a wide entrance under a moose skull and its palm antlers, his skull banners either side (a white skull on brown) and a trophy wall of skulls and antlers round it; inside his seat of furs facing the door under a rack of antlers, a big fire, benches, his bed of furs, a table of meat, spears, trophies, chests; an armoury dome joined to it by a passage. Before it his yard: a path between skull posts under a bone arch, the roasting fire with its spit, racks of drying meat, a butcher's block, bone piles, a heap of skulls, hides stretched to dry. Beside it the barn: a stone footing, a timber frame and plank walls, a steep roof hung with icicles, a moose skull and antlers over its wide door; inside the Alpha Moose's stall (straw, a feed trough, a water trough), a tack wall, barrels of feed and a hay loft up a ladder; outside a corral fenced with bone posts and spruce rails.
      - **The checks** (`villages.py`; a layout with a problem fails the build): every room can be walked to from the way in (`villagekit/walk.py`); everything that opens or is used faces open room; at least one bed for every two igloos; nothing floats; **nothing melts** (clear ice melts over block light 10, snow layers over 11: lanterns and fires too near swap to soul ones, light 10; checked with and without the decorations, `checks.cool_lights`, `lighting.cool_both`); **the world's own ground never shows** (a dug space next to a block the template leaves unset: the courtyards, lanes, sunken rooms and the walls behind furniture are lined with snow, and a decoration left out leaves what was there before it, air or the floor: `world_shows`, with and without the decorations; the user saw pillars of dirt and dirt behind barrels); **every room lit** (`villagekit/lighting.py`: lanterns where it's darkest, aiming for block light 7 on every floor cell of every igloo, passage, doorway, the lodge and the barn, worked out without the decorations: hung on chains from the ceilings, or standing against a wall out in a room (never in a passage or doorway: one once blocked the armoury's), or in a passage too low to hang one a sea lantern set into its roof; a floor under light 5 is a problem; the Dross spawns monsters only at block light 0).
      - **New blocks** (`boss/huntsman/village/MeatBlocks`, in `registry/ModBlocks`/`ModItems`, at the end of the creative tab's blocks group; textures by `tools/huntsman/meat_blocks.py`, preview `boss-previews/rimefall/huntsman/villages/meat_blocks.png`): **Meat Block** (`dross:meat_block`: a joint of raw meat with a bone through it, standing like a log; nine of any raw meat, the item tag `#dross:raw_meats`: beef, porkchop, chicken, mutton, rabbit) and **Roasted Meat Block** (`dross:roasted_meat_block`: nine of any cooked meat, `#dross:cooked_meats`, or a Meat Block smelted, smoked or cooked on a campfire). Squishy (wart block sounds), mined fastest with a hoe, drop themselves; no recipe back (they're generic).
      - **In the game**: two templates per layout, `data/dross/structures/hunter_village/<id>.nbt` (the village and its pens' animals) and `<id>_decor.nbt` (its decorations), the way in at the south, the ground at layer 5; the generated table `boss/huntsman/village/HunterVillageDesigns` (sizes, the way in, each decoration's box, how many moose and Rimehorns, and each room's darkest floor cell for the test); placed by `boss/huntsman/village/HunterVillages` (its middle on a ground block, its way in facing any way; the animals' saved data kept as written: the moose `Snowy`, bull or cow, the Rimehorns' sexes and the calf; each animal put in by `VillageAnimals` once the land under it is loaded for creatures and ticking, a ticket holding that land loaded meanwhile (put in at once, a test village now and then came up a moose short, with nothing in the log); then it has the game work out the light of every lamp and fire it put down: in a part of the world that was empty until the village filled it the game could miss them, and a test room once read dark beside its lanterns). **`/dross showcase hunter_villages`** (`command/HunterVillageShowcase`): rows of plots ahead of you, their ways in facing you (the Sunken Warrens 1-3, 4-6, 7-9, then the Huntsman's two; 1-4, 5-8 before step 2), each cleared (the animals of a village built there before too), floored with Hoarfrost and snow patches, a sign at its way in; one plot built each tick; the chat lists them with [go] buttons and an [overview] high above the middle. Previews: `boss-previews/rimefall/huntsman/villages/` (`<id>.png` with every decoration, `_rolled` as the game might place it, `_inside` cut over the floors, `_igloos` close-ups with the roofs off, `_back`, `_top`, `all_villages.png`, `index.html`). Headless tests (`command/HunterVillageShowcaseGameTest`): every template at its table's size; every layout built facing each way in turn standing as its template says, its beds whole, no clear ice or snow layer lit enough to melt, every room's darkest floor cell lit (nothing can spawn there), its moose or its Rimehorn herd there; a roll keeping about half the decorations, and the dropped ones leaving nothing behind.
      - **Step 2: the villages built from the hand-designed igloos** [built October 20, not yet looked at in-game] (the plan made after the user's play test: "create a general template for each house ... then copy and paste them"; how the igloos connect kept: "I like that part, don't change that part"; `tools/huntsman/village_designs/warren.py`, `villagekit/stamp.py`; `sunken_warren.py`'s own build, with its igloos furnished by `villagekit/interiors.py`, is kept for reference): the same layout (sunken courtyards, lanes in loops, steps, the fires with their spits, the pens, the decorations, each a 1 in 2 chance), but **every igloo is one of the templates**, set in block for block: turned a quarter turn at a time so its doorway faces its courtyard and sunk 3 so the doorway opens onto the courtyard's floor (a short dug way where it isn't quite on it); its facings, logs' axes, banners' and skulls' turns, fences and armor stands turned with it; under the ground only its own shell, rooms and floors (the snow on its lower steps stays above ground), and a clear ice window that ends up against the ground filled with snow. **Ring igloos** round the courtyards, the meeting hall at the back of the first; about a third **warren igloos** behind them, each joined by a covered passage (3 wide, 3 tall, a snow roof a block over the ground) from its doorway to a free stretch of the wall of the igloo in front (a cut 1 wide and 2 tall where there's clear floor inside and nothing hung on the wall: no bed, chest or lamp is moved or blocked), neighbours whose free walls face each other joined too; at most 3 passages to an igloo and **at most 3 in a cluster of igloos joined by them** (`MAX_CLUSTER_LINKS`; the user, October 25, 2026, of a cluster of 7 in his village: "too much ... if you have more than 3 connections the other side of the connection must connect with another hub"): a warren igloo past that hangs off another courtyard's igloo (until then clusters of up to 9 igloos and 8 passages); **lane igloos** along the lanes when any are left over. **The spawn table** (the user's, above): a regular village a hall, a Cookhouse and a Storehouse, the rest rolled (at least a bed for every two igloos); the Huntsman's both halls, 2 Barracks, a Cookhouse and a Storehouse. **The shrine stands alone** on the snow about 14 blocks out from the rest, joined to nothing, a path to the nearest steps lined with lantern posts: in 3 of the 9 regular villages (No. 3, 6, 9; the user's 1 in 3) and both of the Huntsman's; **1-2 Rimeberry Patches** on the snow beside it with a path (2 in his). **The Huntsman's lodge and barn** are their templates side by side in a 64 x 37 box at the north, his yard before them (a path between skull posts under a bone arch from the lane's stairs to his door and on to the barn, the roasting fire, racks of meat, the butcher's block, bones, skulls, hides, a woodpile, the weapon rack, a totem, a sled). **Always there**: a **ring of lights** round every village (7 blocks out from everything, one every 11 blocks, two of the seven light designs taking turns); **escape-proof pens** (the user saw moose and Rimehorns get out): fences two high, posts and the corral's corner skulls on top, nothing an animal could stand on within 2 blocks inside (hay and the trough 3 in; the hay one bale high since October 23: from a stack two high a moose leapt clean over the fence, caught by the headless test); **penned animals** (`Moose`/`Rimehorn.TAG_PENNED`, saved: they never go for anyone, a cow with a calf nearby included, and run when hurt instead of fighting back); windbreaks four times as often among the decorations (the user: "make sure to include those a lot"). The village's own lanterns go only in the passages (every template is lit as it was designed). **Nine regular layouts** (15-20 igloos: 15, 16, 17, 18, 19, 20, 16, 18, 17) and **the Huntsman's two** (26 and 29), `LAYOUTS` in `villages.py`; the table now has each pen's fence line (`Design.pens()`). The showcase lays them out 3 to a row (1-3, 4-6, 7-9, then his two) and clears old guards with old animals. Checked on every build: every room walked to, every passage lit, nothing melting, the world's ground never showing, a bed for every two igloos. The headless test also checks every animal is penned and still inside its pen's fence after the village has stood a while.
    - **The igloo templates and the decorations** [built October 20, the first step of the plan made after the user's play test; not yet looked at in-game by the user] (the user: the villages "aren't going in the direction we want": "go back to the drawing board ... we need a planning stage first, and then we need to display these"; "create a general template for each house ... then copy and paste them"; keep how the igloos connect (the courtyards, lanes and passages: "I like that part, don't change that part"), the meat blocks and the decorations; things in the rooms seemed random, a chest under snow couldn't open, a double bed was off-centre, rooms were empty, lanterns and sea lanterns stood at random, carpets and blocks floated on slabs). **Every igloo is now a hand-designed template** (`tools/huntsman/igloos.py`, the engine `igloo_designs/plan.py`, the designs `igloo_designs/homes.py`, `work.py`, `halls.py`, `extras.py`, `lodge_house.py`): a snow shell (one or more domes hollowed out together, as before) with **one plain doorway, 1 wide and 2 tall, no door** (the user's), and a **floor plan drawn as text**, layer by layer, so every bed, chest, seat and light has its place; checked on every build: nothing on a bottom slab, nothing that needs a floor without one, chests with air over their lids, beds whole, every floor cell reachable from the doorway and lit to 5 or more by its own lamps (on nightstands, tables and posts, hung over the work, the fires), no ice or snow lit enough to melt, everything that opens facing the room. Beds stand singly or in pairs either side of a nightstand (a 2-wide double can't be centred in an odd room). Fires get a smoke vent through the roof with a collar of packed ice. **17 designs**: 6 homes with their stories (**The Trapper's Hut**: a loner's bed, snares, a fur rack; **The Family Igloo**: the parents' beds either side of a nightstand, the children's along the wall by their chest, a kitchen corner; **The Elder's Igloo**: bookshelves, a lectern under a blue lamp, skulls of old hunts; **The Twin Hunters**: everything in mirrored pairs; **The Scout's Igloo**: a wide window of clear ice at the back, maps; **The Apprentice's Igloo**: targets against a hay bale, a fletching table), the work igloos (**The Storehouse**: barrels two high, chests, hung meat, packed ice; **The Cookhouse**: the fire under its vent, smokers, stew pots, meat smoking round the fire; **The Barracks**: three domes, 12 beds in two rows with candle nightstands, the spear alcove; **The Workshop**: fletching table, grindstone, loom, anvil, a work table under its lamp), two meeting halls with no beds (**The Round Hall**: the fire in the middle with benches round it, his banners and the hall's trophy at the back, skulls on posts, lanterns by the way in; **The Long Hall**: three domes, a long table and benches, a fire in each end dome), three extras of mine (**The Ice-Fishing Hut**: a hole of open water in the floor; **The Tannery**: soaking vats, hides on the walls; **The Snow Angel's Shrine**: a statue of the Ice Necromancer of snow and ice, wings of blue ice, a blue lamp for a halo, an altar), and **the Huntsman's lodge** (his great dome, its way in 3 wide and 4 tall under his moose skull with his banners outside, his bedroom dome on the west with a chest, the armoury on the east, his seat at the back facing the door with its arms full blocks and his antlers mounted inside the room (they used to replace wall blocks: "holes in the house where the fences are"), the fire and benches, his table of roasted meat and his smoker, 2 chests and a couple of barrels in the hall) and **the Alpha Moose's barn** (plank floors, no dirt, lanterns at the back over the feed barrels and on the stall's fence, the beam lanterns hung low on chains, a chest downstairs and one in the hay loft, its corral beside it with bone posts whose skulls face out). **56 decorations** (`igloo_designs/decor_catalog.py`, `decor_new.py`): the villages' 41 (the sleds now a plank deck with trapdoor runners and a stair prow, the kayak's hull top slabs, the ice blocks on the ground, the smoking rack's stones full blocks: nothing on a bottom slab), 7 lights for a ring round a village (antler lamp, stone brazier, snow lantern, bone lamp, lantern arch, ice pillar, skull lamp) and 8 new ideas (an igloo going up, a trophy board, a training dummy, an ice well, a Snow Angel statue, a cairn cache, a hide tent, palm antlers). Templates `data/dross/structures/hunter_igloo/<id>.nbt` (the ground at layer 1, the doorway at the south) and `hunter_decor/<id>.nbt`; the generated table `boss/huntsman/village/HunterIglooDesigns` (each igloo's size, doorway and darkest floor cell; each decoration's size and group); placed by `boss/huntsman/village/HunterIgloos`. **`/dross showcase hunter_igloos`** (`command/HunterIglooShowcase`): rows ahead of you, every plot facing you with a numbered sign (igloos "No. N", decorations "D N"): the homes; the work igloos and halls; the extras, the lodge and the barn; then the decorations, 10 to a row; one plot a tick; [go] buttons to each doorway and an [overview]. Previews `boss-previews/rimefall/huntsman/igloos/` (`<id>.png`: outside, inside with the roof cut, from above; `decorations.png`; `all_igloos.png`; `index.html`). Headless tests (`command/HunterIglooShowcaseGameTest`): every template at its table's size; the whole showcase built: beds whole, chests open, nothing on a bottom slab, nothing melting, every igloo's darkest floor cell lit. **Next** (step 2): done October 20, see "Step 2: the villages built from the hand-designed igloos" in the hunter villages above.
    - **Round 2 of the igloos, the crops and the farms** [built October 20, from the user's look in-game the same day; not yet looked at in-game] (the user kept every igloo and every decoration: "the rest of the decorations is good"; "I don't mind the extra igloos and stuff"):
      - **Skulls face the right way**: every skull was backwards (the user: "the skulls ... are facing [the wrong] way", the lodge's too): Minecraft turns a standing skull by the placer's own yaw and a banner by it turned round, so the same rotation number faces opposite ways; skulls now use their own table (`villagekit/local.py` `SKULL_ROT16`, `{skull_in}`, `{skull_front}`...). Inside they face into the room, the lodge's and the corral's out. (The old village showcase keeps its backwards skulls until it's rebuilt in step 2.)
      - **Guards**: armor stands in a skeleton's skull, glacier-blue leather (`plan.GUARD_BLUE` 0x3A6FB0) and a stone sword: two in the Barracks in place of its two spears, four in the Long Hall in place of its skull posts, facing the table (the user: "skulls face inwards with leather armor that is blue maybe with stone sword"). Templates now carry entities (`plan.Igloo(stands=...)`, `villagekit/writer.armor_stand`); `HunterIgloos.place` puts them in through `VillageAnimals`, and a showcase plot built again loses the stands of the one before.
      - **2 x 2 doorways** on the Round Hall, the Long Hall and the shrine (the user's; a tunnel can now be an even number wide: `Tunnel(extra=1)`, its second column to the doorway's west, so they sit half a block off the halls' middle).
      - **The Snow Angel's Shrine** is three domes joined (the user: "the shrine house 3 igloos ... should not be connected to any other igloo to show their importance"): the statue, the altar and a light-blue aisle in the great middle dome, the Hall of the Fallen on the west (bookshelves, a lectern, skulls), the Offerings Chapel on the east (barrels, a chest, meat, candles on bones); its own kind, `shrine`. In a village it will stand alone (step 2).
      - **The Huntsman's triple bed** (three beds side by side, a lantern on a barrel at each end; the user: "the hunter should just have triple bed instead of the double bed stuff with something between").
      - **The barn's lanterns** hang from the middle of three beams on two links of chain (the user: "not have such long chains and be centered on the middle").
      - **Placeholders noted in the files**: the antler post, antler gate, palm antlers, antler lamp, the moose heads over the lodge's and barn's doors and the Rimehorn skull are blocks until the user's own moose-skull model (the user: "they will be replaced with a real model of the moose skull that I will create"), and every lightning rod is a spear until a real spear model and item exist ("keep the rods as is"); `# PLACEHOLDER` comments marked each one (all replaced on October 22, 2026: the mounted skulls and the Planted Moonsilver Spear: stage 3, in the fight's notes above).
      - **Rimefall's crops** (`boss/huntsman/village/HunterCrops`; the user: "make it a custom plant for the biome, think of a couple ... a berry farm outside ... another crop with its own igloo"; Snow Lichen over kale; "don't worry about food": none can be eaten yet): **Frostroot** (`dross:frostroots`, planted with the item `dross:frostroot`: pale ice-blue roots under spiky frosted leaves) and **Snow Lichen** (`dross:snow_lichen`, planted with its clumps: a pale crust branching up like coral), crops on farmland that need light 9 to grow but never pop off in the dark (`HardyCropBlock`: a template puts them down before the game lights their lanterns); the **Rimeberry Bush** (`dross:rimeberry_bush`, planted with `dross:rimeberries`: the user, "2 blocks tall and have berries collectable for both blocks"): a sprout, then two blocks tall, one age in both halves, ripe from age 2, picked from either half (both halves' berries, 4-6 when fully ripe, then back to age 1), broken as one, no thorns, on dirt (Hoarfrost too), farmland or snow (`RimeberryBushBlock`); the **Frostroot Crate** and **Rimeberry Basket** (nine into a block and back: the user's "compacted root ... for decorations ... alongside the meat"). They compost; Rimeberries breed Rimehorns and Snow Lichen breeds moose (above). Textures by `tools/huntsman/crops.py` (preview `boss-previews/rimefall/huntsman/igloos/crops.png`). Creative tab: the crate and basket at the end of the blocks, the three in a new last group, crops.
      - **The farms** (`igloo_designs/farms.py`, No. 18-20; ages mixed per cell so the rows look grown): **18 The Root House** (two domes: four long beds of Frostroot either side of a water channel, three lanterns hung over it, crates, compost bins, barrels), **19 The Lichen House** (one dome: two rings of Snow Lichen round a pool, a lantern over each corner of the walk), **20 The Rimeberry Patch** (outdoors: three hedges of two-block bushes on Hoarfrost, windbreaks round three sides (the user: "for the windbreaks I kind of like it, make sure to include those a lot"), lantern posts, the pickers' baskets and barrels). Under a roof every crop is lit 9 or more (`plan.CROP_LIGHT`, checked). Crates and baskets also stand in the Storehouse and the Cookhouse, and two new decorations hold them (D57 Harvest sled, D58 Harvest heap).
      - **How often each igloo comes up in a village** (the user approved it October 20; built in step 2): a regular village (15-20 igloos) always has 1 meeting hall (the Round 60% / the Long 40%), 1 Cookhouse and 1 Storehouse; the shrine in 1 village of 3, standing alone; 1-2 Rimeberry Patches; every other igloo rolled: homes 55 (Family 14, Trapper 9, Twin Hunters 9, Scout 8, Apprentice 8, Elder 7 (only one)), work 22 (Workshop 7, Barracks 6 (only one), Tannery 5, another Storehouse 4), food 23 (Root House 9, Lichen House 7, Ice-Fishing Hut 7). The Huntsman's village (25-30): his lodge and barn, both halls, the shrine, 2 Barracks, a Cookhouse, a Storehouse, 2 Rimeberry Patches, the rest rolled the same way.
      - Headless tests: the igloo showcase test also counts each igloo's guards (in their skull, dyed leather and stone sword) and its crops (none popped off); `boss/huntsman/village/HunterCropsGameTest`: Frostroot and Snow Lichen stay in a sealed dark box where a carrot pops off, a crop gives what plants it (more when grown), the bush grows up into its second block, is picked from its upper half for 4-6 berries and drops back to age 1, breaks as one, can't grow into a block and won't stand on stone, Rimeberries breed Rimehorns, Snow Lichen breeds a bull and a cow (never two bulls).
    - **His and the Alpha Moose's animations** [built October 19, on show only: their fight comes later; reworked twice the same day from the user's looks in-game (below); the latest not yet looked at in-game] (`tools/rimefall/mobs.py` with three modules in `tools/rimefall/rimemobs/`: `alpha_moose.py`, `huntsman.py` (on foot), `huntsman_rider.py` (in the saddle), their shared skeleton `hunter_rig.py`, his hands worked out by IK in `hunt_ik.py` and his shooting in `archery.py`; `tools/rimefall/wildhunt.py` draws the two together). The gallery's models unchanged, their parts on bones (`d06_huntsman.py` routes the rider's hips, chest, head, cape, arms, hands, legs and spear, the moose's bridle to its head and reins to its neck); props shown only while he uses them: a second bow (`bow_held`, its string's halves `string_top`/`string_bot` turned and stretched to his fingers), an arrow on the string and in his hand (`arrow_nock`, `arrow_hand`; three at once for the arrow rain, `arrow_nock3`, `arrow_hand3`), the horn in his left hand (`horn_held`), the bola in his right (`bola_held`: two cords with weights of ice), the spear standing free (`spear_free`: in the snow, in its cup on the saddle, or falling), a quiver at his right hip on foot (`quiver_hip`; in the saddle his cloak lies there, and he takes arrows from the saddle's quiver, `SADDLE_QUIVER`). The things the props stand in for are hidden meanwhile (`hunter_rig.STANDS_FOR`: the bow on his back, the horn on his belt, the spear in his hand).
      - **The user's notes and what was done** (October 19, two looks in-game): the riding thrust went through the moose's antlers (now his arm is drawn back and the spear driven forward and down past the moose's right side, under the antlers, and brought back out to his right and up; mobs.py checks every riding animation against the moose's idle, gallop and charge from any moment of their loops: `check_rider`); the bow looked unnatural and he wanted a real arrow (now: the bow off his back, his bow arm straight, an arrow from the quiver nocked with the bow held out in front of his chest while he faces the target, then side-on as he swings the bow out and draws to his chin, the string following his fingers; a real arrow flies in the game, harmless on show); "the arm holding the bow should be straight", the arrow rain "grabs 3 arrows at a time" (four loosings of three); the horn looked wrong, then was held too short for its sound (now at his lips for a 2 s call, the mouthpiece at his mouth by IK; the placeholder sound a 2.5 s goat horn); the deaths (his: the spear slips at once and topples forward like a felled pole, clear of him, he staggers, catches himself on a knee, cries out and falls back onto his back; the Alpha Moose's own: it rears with a last bellow, crashes onto its knees and rolls onto its side, resting on its fur, not its stirrups: it floated); his cloak clipped into the moose (now it keeps lying over the rump whatever his hips and chest do: `_keep_cape`), his hip quiver went through it (gone in the saddle), the wolf pelt on the back of his hood cut into his mantle when he turned his head (now shorter, the rest of the pelt on his shoulders); in the leap off the moose he slid sideways as he landed (the game now shows a move of over a block at once: `HuntMob.lerpTo`); the backstep shot: a leap back, a shot in mid-air, the landing (his arm went through his body: mobs.py now checks his arms against his body too).
      - **The user's notes of October 20 and what was done** (step 4 of the plan, after their play test): the spear a plain pole with a small collar and its spike (no grip, hilt or butt piece); the quiver further out to his side, its top all ice blue like the fletching; the cloak given more shape (pleated) and kept off the moose at a gallop (its top now stays where it lies on the saddle when he bobs and leans, not only its angle: `huntsman_rider._keep_cape`; `check_rider` checks it); the quiver strapped into the saddle's rolled fur, its arrows staggered so nothing flickers; the bowstring off his hood and antlers (the bow canted the other way, `hunt_ik.CANT`; the spot his drawing fist comes back to, `FACE_ANCHOR`, out past his hood's side; the string never drawn past his chin, and the bow kept on the line through it when his straight arm can't reach a full draw); his bow arm straight (fully in the arrow rain, nearly in the shots, on foot and riding: his elbows were modelled bent and the IK could open them only 4 degrees past that, so they never got straight); his drawing elbow and every other IK'd elbow bent outward by a pole (`hunt_ik.pole_elbow`, the two-bone IK way), an open stance at full draw (`archery.DRAWN_FACE`) and the hand's ways round his chest, so his arms don't fold into his chest or hood; the bola visible in his hand and whirled clear of him, and the snare throw removed (on foot he throws the bola too, `bola_throw`); the leap strike's spear raised over his right shoulder, point forward and down (it was held straight up, through his head); his death's arms keyed in front of him (rolled the wrong way, they crossed through his chest); his spear no longer dips into the snow when he lands or walks. mobs.py now also checks the bowstring, the bola and the spear against his body.
      - **Alpha Moose** (`alpha_moose`, 20 bones, about 5.3 blocks to its antler tips, 6.8 long, in its tack, nobody on it): `idle`, `walk`, `run` (its gallop, also under him in stage 1), `charge` (head low, antlers forward), `ram`, `back_kick` (its weight onto its front legs, both hind legs kicking out behind), `antler_toss` (head under you, then flung up), `stomp` (a little rear, both front hooves down), `bellow` (neck out and up, head shaking: the roar's cone 0.55-1.75 s), `crack_stamp` (three paws at the snow, then a stamp: the cracks start at 1.55 s), `rear` (the split: up on its hind legs, front hooves pawing, 2.4 s), `eat` (kneeling, like the wild moose), `death` (4.6 s, its last pose stays: rears with a bellow at 0.5 s, down on its knees, over onto its side by 2.85 s, a few kicks, its head lifted once and laid down). Hits: ram 0.45 s, kick 0.5, toss 0.55, stomp 0.62.
      - **The Huntsman on foot** (`huntsman`, 5.6 blocks to his antlers): `idle`, `walk`, `run` (spear low and forward), `spear_combo` (thrust, thrust, sweep: hits 0.38, 0.78, 1.28 s), `thrust_sweep` (0.4, 0.88), `leap_strike` (a crouch, a leap about 1.6 blocks up, the spear driven down as he lands: 1.02), `throw_spear` (javelin-style, the spear leaves his hand at 0.55) and `catch_spear` (it's back in his fist at 0.25), `aimed_shot` (2.9 s: the glint at 1.2, the release 1.7), `backstep_shoot` (2.75 s: the spear planted, the bow out, a leap 3 blocks back and 1.6 up, the shot at its top at 1.32, the landing at 1.62, the spear yanked back to his hand on its rope; its meta `shift` moves him 3 blocks back: since October 23 along with the leap, and 2.4 s long), `arrow_rain` (4.2 s: four loosings of three arrows at 1.0, 1.75, 2.5, 3.25), `bola_throw` (1.5 s: the bola whirled high over his right shoulder and thrown at 0.95; it replaced the snare throw, October 20), `horn_blow` (3.7 s: the call 0.85-2.9), `land` (out of the leap's crouch, from the moose), `death` (4.6 s, stays down; the spear slips at 0.04, lands at 0.85; his cry 2.15, he hits the snow 3.2).
      - **In the saddle** (`huntsman_rider`; the model's floor is the moose's ground, so in the game he sits at the moose's own position and turns with it; his whole skeleton hangs from a bone `carry`): `ride_idle`, `ride_gallop` (his own part of riding the gallop), `ride_thrust` (1.3 s, the hit at 0.62), `ride_shoot` (2.9 s, the circling hunt's two shots out to his left at 1.15 and 2.05), `ride_rain` (4.2 s, four loosings of three), `ride_horn` (3.7 s), `ride_bola` (whirled overhead, thrown at 0.95), `ride_leap` (1.4 s since October 23, the split: he rides the moose's rear up, springs off to its left at 0.85 and lands crouched with his boots on the snow 46 units out at 1.26: in the game he then gets off there and plays `land` on foot; it was 1.0 s, off at 0.45, before the moose was up), and `carry_<name>` for each of the moose's animations: the saddle's motion (its body bone's, root and all), played on its own animation controller so he rides along with whatever the moose does (rears, kicks, kneels, gallops), except while he leaps off. Since October 23 the game draws the two as one model while he rides, `wild_hunt` (see "Fixes from the user's play test of October 23" above).
      - Checked like the animals: nothing under the floor, his arms never deeper into his body than they sit at rest, and the rider's spear, bow and arrows never into the moose's head, antlers, ears, neck or body (and, sitting still, the moose's head, antlers and ears never into him while it makes its own moves). The moments the game acts on (each arrow's tick, where it leaves the bow and which way it flies; named moments like hits and falls; the backstep's shift; how far out the leap lands) are generated into `boss/huntsman/HuntCues.java` (kept per model in `tools/rimefall/rimemobs/hunt_cues.json`). Previews `boss-previews/rimefall/mobs/alpha_moose/`, `huntsman/`, `huntsman_rider/` (filmstrips, a GIF of every animation; `wild_hunt.png` and `wild_hunt_*.gif`: him riding the moose through each of his animations, him sitting still through each of the moose's moves, and the split), all on `boss-previews/rimefall/mobs/index.html`.
      - **In the game** (Boss area, `boss/huntsman/`: `HuntMob` (their GeckoLib animation picked by name and synced; on show: frozen, no AI, only `/kill` hurts them, never pushed, leashed or despawned; a move goes back to standing 1 s after it ends, a death stays down; his shots loose real arrows from where the model's leave the bow (`HuntCues`), harmless on show (no damage: they glance off a player); a move of over a block is shown at once, not slid (`lerpTo`); an animation that carries him (the backstep) moves him along with its leap (`glide`)), `Huntsman` (in an `AlphaMoose`'s saddle, `isMounted`, he plays his riding animations, and since October 23 isn't drawn himself: the moose wears the two together, `wild_hunt`, and plays his animation and the saddle's `carry_<name>` on its own controllers; at the end of `ride_leap` he gets off, onto his feet `HuntCues.LEAP_OUT` blocks to the moose's left, and plays `land`), `AlphaMoose` (he sits at its feet' position and turns with it), `HuntAnims` (every animation, its length and whether its last pose stays), `HuntCues` (generated), `HuntSoundCues` (the sounds at their animations' moments, in the fight and on show: the user's picks, "Sounds" below), `HuntsmanEvents`; `client/HuntModel`, `HuntRenderer` (cut-out, the glow full-bright, the ice blended), `HuntsmanClientEvents`; entity types `dross:huntsman` (1.1 x 4.0 since October 23; 1.2 x 4.4) and `dross:alpha_moose` (2.8 x 4.6) in `registry/ModEntities`). **`/dross showcase boss_designs huntsman`** (`command/HuntsmanShowcase`): the Huntsman riding the Alpha Moose, the Huntsman on foot and the moose alone in a row ahead of you with signs, and every animation as a chat button (`... huntsman <animation>`: everything near that has it plays it; the moose carrying him gallops with his `ride_gallop`, and he rides along with its `run` or `charge`; when the moose carrying him rears or dies he leaps off first (the split: the moose starts as he springs, he lands on foot beside it); [reset] puts the three back). Headless test: `command/HuntsmanShowcaseGameTest` (every animation in its file at the length the mod thinks, the models and textures in the mod, him in the saddle at the moose's position wearing his riding animations, each one playing only its own, a move going back to standing, no harm, the split (off at the end of his leap, on foot 2.875 blocks to the moose's left, landing, the moose rearing), his aimed shot loosing a real arrow, the backstep leaving him 3 blocks back, every death staying down).
    - **Sounds** [built October 23; the user's picks the same day; not yet heard in a fight] (`tools/huntsman/sounds.py`, the Rat King's synthesizer: all original): made in 2-3 versions each for the user to pick from, now 65 sounds in 28 events. **The user's picks** (each event plays only its picks; since December 19, 2026, the user: "remove the old huntsman and alpha moose rounds", the versions they didn't pick are gone from the mod, the showcase and the page, about 0.4 MB, a kept one keeping its number and file name; the two snores, not picked yet, keep both): his war cry when he spots you, a howl (see below; then his horn, 1.9 s later: `HuntsmanTuning.WAR_CRY_TICKS`; his goals wait meanwhile, `HuntMob.holding`); the bow's shot **3** (a deep twang); the arrow rain coming down **2** (a heavier storm, at the first arrow down); a frost arrow's hit **1**; the bola whirled overhead **1** and its throw and snare **2** (cut in two, `bola_release` as he lets go and `bola_snare` when it hits); the Alpha Moose's ice spikes **1**, cracking stamp **1**, stomp **2**, ram (and the antler toss) **2**, back kick **2**, footsteps **1**, gallop **2** (one stride's sound at a time while it runs or charges), death **2**, hurt **1**, idle **1 and 2**, its call as it rears **1**, bellow **3 and 1**. **His horn stays the goat horn** (the user: "the one we have is fine"; the three horn options were removed). **His voice remade to sound human**, twice (the user: it "just sounds like a moose ... sound more human", then "I was hoping more human-ish"): now made with `tools/huntsman/voicekit.py`, a voice synthesizer of its own (the vocal folds' puffs of air period by period, Rosenberg pulses with jitter, shimmer and breath in each puff, through five formant resonators gliding between a big man's vowels, Klatt's way; an "h" breathed through the coming vowel, glottal stops, rasp, creak as a voice dies; meant for his villagers' voices too): grunts (hup!, **hah!** picked), hurt (ugh! with a croak, agh! and a hiss through his teeth, **oof** picked) and death (**aaaagh... into a croak, his last breath** picked, nngh... aaah, two gasps and a long sigh). **The war cry** (the user: "more wolfiness", then of three pure wolf howls: "more human as well, not entirely wolf"): three howls of a man with a wolf in it (`half_howl`: his voicekit voice from his chest up into a softer head voice, 30% of `voicekit.howl`'s smooth wolf tone under it): aw-ooooo; ow, ow, ooooo; his howl with the pack answering far off (those two wolves pure); the old man's howl kept as version 4, **the user's pick** ("4 for the war cry is fine"). **The rest of his voice on voicekit too** (the user, of the new grunts, hurt and death: "great, change the rest of his voice to match"): idle (all three, the user's picks: the frosty breath and a hum, sniffing out your trail then a growl in his throat, the low hunting hum), his "hmph" as he lands; the spear's swing and throw are only air now (his grunt with them is the effort sound, played at the blow). Unchanged sounds aren't written again (`tools/huntsman/sound_hashes.json`: the Ogg encoder makes different bytes each run). Skipped by the user, playing version 1 for now: his footsteps, landing, the spear's hit and throw, the bow's draw; the spear's swing plays 1 for a thrust and 2 for a sweep. Where they play: `HuntSoundCues` (at animation moments, lined up so a whoosh, a thump or the stamp lands on the moment), `HuntMob` (his arrows' twang, once a volley), `HuntFight` (the war cry, the rain, a frost hit, the ice spikes; the cracks' running glass sounds are gone), `Bola`, `HuntSpear`, `FootGoal`, `Huntsman` and `AlphaMoose` (idle, hurt, steps; frozen on show they make no idle sounds). In `assets/dross/sounds/huntsman/` and `alpha_moose/`; each event `entity.huntsman.<name>` / `entity.alpha_moose.<name>` and each version on its own as `<event>.v<n>`; the generated list `boss/huntsman/HuntsmanSounds` (with each event's picks). **`/dross showcase boss_sounds huntsman`** (`command/HuntsmanSoundShowcase`) lists them in chat with a numbered button per version; the page `boss-previews/rimefall/huntsman/sounds/index.html` plays every version, the picks in green.
    - **Showcases and eggs**: `/dross showcase rimefall_mobs` (male, female and baby Rimehorn, moose and calf, the Pond Skater, with animation buttons), `/dross showcase boss_designs huntsman` (him riding and the two apart, every animation), spawn eggs (Huntsman, Rimehorn, Moose, Pond Skater; an egg used on an adult makes a baby, like vanilla's). The statue gallery keeps only the designs that aren't real mobs yet.
    - **The animals' skeletons and animations** [built: part 2, October 18; previews only, in the game from part 3] (`tools/rimefall/mobs.py`, the modules in `tools/rimefall/rimemobs/`, the shared code `rimekit/mobkit.py`; see the tool's README): each animal is the gallery design's look unchanged, its parts routed to bones (`shapes.Parts`: the design calls `s.part("head")` and so on; a statue puts every part on its one bone), legs planted with the golem kit's IK (an ankle bone keeps each hoof or blade flat; a leg whose middle can't lie flat sinks a little, so each gait has its own crouch), recorded at 20 frames a second and checked: nothing under the ground (0.6 units' give) and no part into another deeper than it sits in the rest pose. Files: `geo/entity/<id>/<id>.geo.json`, `animations/entity/<id>/<id>.animation.json` (`animation.<id>.<name>`), `textures/entity/<id>/<variant>.png` (+ `_ice` for the Rimehorn's horns and the Skater's blades); previews `boss-previews/rimefall/mobs/<id>/` (a filmstrip of every animation and a GIF of each) and `boss-previews/rimefall/mobs/index.html` (every GIF on one page). A face hidden inside another box is only dropped when both are on the same bone, and nothing counts as under the floor (feet lift).
      - **Rimehorn** (`rimehorn`, textures `male` (7A) and `female` (7B); 16 bones: body, the snow patch (its own bone: males and calves hide it), neck, head, ears, tail, each leg's upper leg, shin and foot): `idle` (6 s: breathing, a slow look round, ear flicks, a tail swish, a snort), `walk` (a four-beat walk, about 1.1 blocks a second at its natural pace), `run` (a gallop, about 5.4), `rush` (the charge: the gallop with its head low and the great horn levelled, ears back, tail up, about 6.5), `eat` (a loop: the front of the body tipped down 7 degrees, the head lowered to the snow, two sweeps of the horn, then nibbling), `flick` (1.3 s: head down, then the horn flicked up hard, the hit at 0.45 s). Its legs are pillars, straight when it stands, so it stands 1 unit sunk, walks 2, gallops 5. A calf: the whole animal at 0.42 with its head at 1.45 (the renderer's job).
      - **Moose** (`moose`, one texture `moose`; 20 bones; about 3.8 blocks tall, 4.8 long; the gallery's Alpha Moose body at 0.44 of full size, no tack, no face plate, plain dark eyes): `idle`, `walk` (about 1.1 blocks a second), `run` (a trot, diagonal pairs, about 4.5), `charge` (a gallop, head low and antlers forward, about 7.2), `attack` (1.1 s: a lunging ram, the hit at 0.45 s, the push forward rather than up), `eat` (6 s, once: it folds its front legs back and drops onto its front knees, grazes, and gets up; a real moose's way of reaching the ground). **Bulls carry antlers; cows (the mothers) and calves don't** (the `antlers` bone hidden; like real moose). A calf: 0.45 with its head at 1.4.
      - **Pond Skater** (`pondskater`; 25 bones: body, head, feelers, the raised front legs in two pieces, the middle and hind legs in four each, the last holding the blade): `idle`, `walk` (off the ice: a stepping gait in diagonal pairs), `skate` (0.9 s: the middle legs row back together like oars and the body surges, the hind blades gliding), `attack` (1.1 s: it rears up, the front legs grab, the beak stabs down, the hit at 0.5 s). Its blades plant flat on the ice, pointing where the gallery model's do.
    - **The animals in the game** [built: part 3, October 19; then the user's first look in-game the same day (below); not yet tested in-game since] (Boss area, `boss/rimefall/`: `Rimehorn`, `Moose`, `PondSkater` and its `PondSkaterPart`, `RimefallAnimals` (attributes, spawn rules, the showcase's freezing), `RimefallAnims` (which animation plays: an action the server started, synced with a counter; or the walk or run, sped up or slowed to the real speed so the feet don't slide; or idle), `RimefallAnimal` (what the showcase drives), every number in `RimefallMobTuning`; `client/RimefallMobModel` (hides the bones one doesn't show, scales a calf's head up after the animations, every frame) and `client/RimefallMobRenderer` (a calf drawn small; the Rimehorn's clear ice horns blended over it), `client/RimefallMobClientEvents`; entity types `dross:rimehorn` (creature, 3.4 x 4.2), `dross:moose` (creature, 2.0 x 3.3), `dross:pond_skater` (monster, 1.8 x 2.3) in `registry/ModEntities`):
      - **Rimehorn**: 40 health, armour 4, speed 0.2, 70% knockback resistance; neutral (anger 20-39 s, like a polar bear); hurting one (a calf too) calls its pack within 16 blocks (`HurtByTargetGoal.setAlertOthers`). Up close the **horn flick** (1.3 s, the hit at 0.45 s, 3.2 blocks past the front of its body: 6 damage, its victim thrown up 1.05 and back 0.45); from 5.5 to 12 blocks the **rush**, a quick dash (the user: "make a quick dash, make the rush a little faster"): a 0.25 s wind-up, then a straight run at 0.54 blocks a tick (about 11 a second; 0.42 before) for up to 8 blocks, its animation a low bounding dash at that speed (`rush`, 0.46 s a stride); the first thing in its way takes 5 and is thrown; 3.5 s before the next; at once when an arrow (anything thrown) hits it from afar. Bred from a male and a female fed **Frostbloom** or **Rimeberries** (the user, October 20: "you can use rimeberry bush for rimehorn") (`canMate` wants opposite sexes); they walk up to each other and mate within their width and 1.5 blocks (`MateGoal`, `MATE_REACH_PAST_WIDTH`: vanilla's breeding wants 3 blocks, which two Rimehorns pushing against each other never reach, the user's "they struggle to make a calf"); the calf takes a random sex, grows up in 35 minutes (`setBaby`) and remembers its breeder (`Breeder`): **it never attacks them** (`canAttack`, `isAngryAt`, `setTarget` all refuse them, so a pack's call can't turn it on them). A pack: its first 2 males, the rest females (vanilla's group data counts them); an egg's is a male or a female at random (`/summon dross:rimehorn ~ ~ ~ {Male:1b}` for a male, `{Male:0b}` a female). Wild ones are only Rimefall's few herds (below). **Its hitboxes** (the user: "the front of his face is off"): its main hitbox is a 3.4-block square round its middle, so three more (`RimefallBodyPart`, like the Pond Skater's legs; measured from its model, turned with its body, a calf's at 0.42) cover its face and horn (about 4 blocks in front), its neck and chest and its rump; hitting any hurts it. **The chase** (the user saw them run sideways, and a herd follow them across the biome): it runs straight at you, head on, when the way is clear (`boss/BossChase`, as the bosses do; the pathfinder only round things); its anger runs out after 20-39 s even while it chases (vanilla's neutral mobs stay angry for as long as they keep their target), it gives up 24 blocks from where the chase began and walks back (`RIMEHORN_CHASE_LEASH`), and a calf runs off when hurt (its herd does the fighting). Grazes now and then (8 s). No drops; a little experience. Original sounds, all breath and chest (no calls: the user found it sounded too like the moose): deep rumbles, heavy wet chuffs through its nostrils, a frosty snort, a deep "hmmph", a gruff roar when hurt, very deep footfalls, the flick's heave, the rush's roar and thundering feet.
      - **Moose**: 50 health, armour 2, speed 0.22; neutral; **a mother** (a cow with a calf within 16 blocks) goes for any player within 6 blocks of her or her calf (like a polar bear; 12 from her before), but **never chases further than 10 blocks from her calf** (`MOTHER_LEASH`: she gives up, walks back to it until she's within 4 blocks of it (`MOTHER_BACK_WITHIN`; until October 20 the end of her chase cancelled her way back, and a headless test once saw her wander 13 blocks off; until October 24 a random wander could still take over on her way back and lead her off past the leash, now she doesn't wander while she's going back) and doesn't start again for 3 s; the user: "the range of attack for a moose mother is too far, it leaves the calf"); one you hurt is angry like any moose, but **a mother keeps to her calf whatever she chases** (the user, October 25, 2026: "she charges all the way away from her calf ... like 50 blocks away during her charge"; until then a hurt mother chased like any moose, 24 blocks from wherever each chase began): she remembers her calf while it's within 64 blocks (`MOTHER_REMEMBERS`; she'd only find it within 16) and gives up any chase 10 blocks from it, then walks back (`Moose.keepToCalf`; test `RimefallAnimalsGameTest.hurtMooseMotherKeepsToHerCalf`). Giving up a chase now stops the target goal that picked her target too (`Moose.dropTarget`; the Rimehorn's leash the same): Minecraft's target goals remember their target and set it again the next tick, so a moose or Rimehorn that "gave up" went on after you, a little further each tick; a lone moose never goes for you; a calf runs when hurt and calls its mother. It **charges** (its head-down gallop, 1.9 times its speed) and **rams** within 2.4 blocks of its front (1.1 s, the hit at 0.45 s: a bull 9 damage, a cow 6, the user: "make the male moose do more damage than the female"; 7 for both before; thrown back 1.6 and up only 0.3). Like the Rimehorn it charges straight at you when the way is clear, its anger runs out while it chases and it gives up 24 blocks from where the chase began (`MOOSE_CHASE_LEASH`), and its head and rump are hitboxes of their own (it's nearly 5 blocks long). Natural moose: 3 in 10 are a mother with her calf beside her, the rest a lone bull or cow (half each); bred since October 20 from a bull and a cow fed **Snow Lichen** or **Frostbloom** (the user: "the snow lichen for the [moose] ... we have a flower ... we can use that for both"; a spawn egg used on one still makes a calf). **Its coat** (the user, October 19: "only moose that spawned in Rimefall should have white"): a moose that spawns in Rimefall (naturally, from an egg or `/summon` there, or in a hunter village) wears the frosty coat (`moose.png`); one anywhere else (the Silverwood Forest, a spawn egg in the Overworld) the same coat with no frost on it (`moose_plain.png`: `tools/rimefall/rimemobs/moose.py`'s plain variants, `d06_huntsman.materials` with `plain`); saved as `Snowy`, its calf takes its mother's (`Moose.isSnowy`; checked by `RimefallAnimalsGameTest.mooseSnowOnlyInRimefall`). Kneels to graze now and then (6 s). **Both its eyes white** (the user, October 30: "its left eye seems to be covered", every moose: the eye painter's bright glint, `mats.eye_plain`, was a pixel of the eye picked by noise, and a moose's eye is one pixel a side, so one eye came out all white and the other dark; both were made dark, then the user: "make the moose eyes white", so on an eye under 2 units across it's all one or the other, the same on both: the wild moose's `small="white"`). No drops. Original sounds, a voice (nothing of the Rimehorn's rumble): a cow's long wavering nasal wail, a bull's croaky "oh-wah", a nasal honk, a snuffle and lip smacks, a bleating bray when hurt, light woody hoof clops, the charge's rising nasal bellow, the ram's croak and the hollow clack of its antlers.
      - **Pond Skater**: no frost on it any more (the user, October 19: "remove the snow on the pond skater's model"; `d08_pondskater.materials`), and no white hairs either (October 20: "you haven't removed the white from their textures": the white specks were its shell's painted hairs); **20% smaller** than its gallery design (October 20: "decrease the skater size by around 20%, it seems too big"; `RimefallMobTuning.SKATER_SCALE` 0.8: drawn at 0.8, its hitbox 1.44 x 1.84, its legs' hitboxes and spots, its reach and its strides all scaled; the previews show the design's full size); 16 health, 3 damage, a spider's speed 0.3; **on ice** (`#minecraft:ice`) its speed is 2.6 times that (a transient modifier, on while the block under its feet is ice; it skates there); hostile (to players, the Frostfolk, and since October 24, 2026 Rimefall's big game too: the Huntsman, his Alpha
        Moose, the moose and the Rimehorns, which fight back, the Rimehorns as a herd; the user: "make sure Pond Skaters
        are hostile to the Frostfolk, the Huntsman and the moose and Rimehorns as well"; `PondSkater.isPrey`); it rears
        up and stabs within 2.2 blocks of its body (1.1 s, the hit at 0.5 s). **Six leg hitboxes** (`PondSkaterPart`, 0.7 x 0.9, like the Ender Dragon's parts: ids after its own, moved every tick, turned with its body): the middle legs' about 3.6 blocks out each side, the hind legs' back and out, the front hooks'; hitting one hurts it. Original sounds: chittering clicks, a dry rasp, a buzz, tapping legs, an icy glide, the stab's hiss.
      - **Spawning** (`tools/terrain/worldgen.py`, `SPAWN_OVERRIDES["rimefall"]` and `SPAWN_REPLACEMENTS["silverwood_forest"]`; Dimension's): Rimefall: only its animals (the user: "the skaters, the rimehorns and the moose should be the only mobs spawning there"); no zombies, skeletons, endermen, witches, bats or vanilla animals (so no Necromancy souls or Deathforged books from Rimefall). Its list: **moose** (alone, the only creature, a creature chance of 0.008 a chunk, about what they had) and **Pond Skaters** (monsters, 1-2, on ice in the dark, even plain ice, which vanilla keeps for polar bears; but **only on a big frozen lake, 1 at most or 2 on about half the lakes (`RimefallLake.skaterCap`, fixed by its seed), or on any other patch of ice at least 20 blocks across (frozen pond or not), 1 at most**: the user saw 10 on one small pond, "one that's 10 blocks shouldn't even get one", then (October 19) "don't force 2 to always be in a large lake, just make it so 2 could possibly spawn" and "a little more common for smaller ice patches like 20 blocks or larger"; `RimefallAreas.skaterMayAppear`, measuring a patch's open ice in loaded chunks; then (October 20, after seeing 7 on one pond: skaters that wandered off their pond no longer counted for it, and a pond with ice at several heights counted each as its own) **never more than 3 within 48 blocks** (`SKATERS_PER_AREA`), a skater up to 16 blocks off its lake or patch still counts for it (`SKATER_WANDER_MARGIN`), and a natural spawn with room happens only **15% of the time** (`SKATER_SPAWN_CHANCE`, `RimefallAnimals.skaterRolls`: "they should have a random spawn rate"); it counts the Pond Skaters by class, since a search by entity type also returns their leg hitboxes: that crashed the game when one first spawned on a lake, October 19). **Rimehorns aren't in the list**: each Rimefall patch gets **a few herds** as its land is made (the user's answer: "a few per area"; below), so a herd that's gone stays gone (they still breed). **Moose in Silverwood Forest too** (the user: "in the main Dross forest but with less probability"): weight 2 among its animals (about half Rimefall's chance; since November 18, 2026 the forest's only animal, at that same chance, `SILVERWOOD_MOOSE_CHANCE`), on Silvermoss, podzol or moss (`dross:moose_spawnable_on`), never in the hub's 48-block safe zone. Checked by `DrossSpawnsGameTest` (`checkRimefallLists`, `checkSilverwoodLists`; the Gravecrags are now the base lists' reference).
      - **Spawn eggs** (the Dross tab's spawn eggs group, after the Plague Ravager's): Rimehorn, Moose, Pond Skater (colours in `DrossColors`, Boss).
      - **Showcases** (World site's `command/`): `/dross showcase rimefall_mobs` (`RimefallMobShowcase`): a male, a female and a calf Rimehorn, a bull, a cow and a calf moose and a Pond Skater in a row 10 blocks ahead, frozen on packed-ice pedestals facing you, a post and sign in front of each; controls `idle|walk|run|charge|eat|attack` (each animal plays its own: "attack" the flick, the ram or the stab; "charge" the rush or the charge; "run" the Pond Skater's skating); right-click one: its next animation. `/dross showcase mob_sounds rimefall` (`RimefallMobSoundShowcase`): every sound with a [play] button.
      - **Sounds** (`tools/rimefall/sounds.py`, synthesized with the Rat King's `ratkit/synth.py`; 43 files in 20 events, `assets/dross/sounds/rimehorn|moose|pondskater/`, their subtitles, the generated `boss/rimefall/RimefallMobSounds`, the page `boss-previews/rimefall/mobs/sounds/index.html` playing every version). Remade on October 19 so the Rimehorn and the moose sound nothing alike (the Rimehorn's are mostly deep: 20-66% of their energy under 150 Hz; the moose's almost none). The user picks which versions to keep.
      - **The statue gallery** now holds only the designs that aren't real animals yet: 10 (the Rimehorns' and the Pond Skater's statues left it: `GALLERY = False` in their design modules).
      - **Headless tests** (`RimefallAnimalsGameTest`): a natural pack of 7 has 2 males; two males can't mate, a male and a female can, and their calf grows up in 35 minutes and remembers its breeder; a male and a female in love a few blocks apart make a calf on their own (`rimehornsBreedOnTheirOwn`); hurting one turns its pack on you, but never the one you bred; the flick throws mostly up; the rush hits from afar; a mother moose goes for a player near her calf, a lone moose doesn't; a mother gives up a chase 10 blocks from her calf (`mooseMotherKeepsToHerCalf`); a bull's ram hurts more than a cow's (`mooseBullHitsHarder`); the Rimehorn's face and the moose's head sit in front of them as hitboxes that hurt them (`rimehornAndMooseHeadsAreHitboxes`); a Rimehorn's anger runs out mid-chase and it gives up past its leash (`rimehornGivesUpTheChase`); the ram throws mostly back; the Pond Skater is 2.6 times faster on packed ice and back to a spider's speed off it; its six leg hitboxes sit where its legs are and hitting one hurts it; a Pond Skater may spawn on a frozen pond 31 across and on a patch of packed ice 21 across, not on a pond 9 across or a patch 15 across, and not on the big pond once one is there, even when it has wandered onto the rock beside it; none on the patch with 3 others 31 blocks off; a natural spawn with room about 15% of the time (`pondSkatersNeedABigPond`).
    - **Rimefall's big lakes and herds** [built October 19, not yet tested in-game] (Dimension area, `dimension/rimefall/`; every number in `RimefallTuning`; the user's requests: "add a large ice lake for the biome, guaranteed", "each rimefall should have 1 big lake", "like 100 blocks across", with open water holes (the user's pick of four looks: no islands or ice ridges); the herds "a few per area"):
      - **The plan** (`RimefallAreas`, the boss-site planner's per-patch use `BossSites.RIMEFALL_AREA`, step 12): every Rimefall patch gets one `RimefallArea`: its **lake** and its **herds' spots**, from the terrain's noise alone, the same every time for the same seed. The lake goes in the patch's flattest roomy spot (of its deepest spots, 24 apart, deep enough for the lake, its 16-block shore and 8 more: the lowest average cut and fill, its ice at the lowest quarter of the ground's heights inside it, never cutting more than 12 blocks or needing a dam over 4); a patch with no room for the big one (about 100 across: a radius of 50, its edge wobbling with 2-, 3- and 5-lobed waves) gets a small one (about 64 across), and as a last resort the small one cutting up to 24 and damming up to 8, so every patch with room for a lake has one. Its 4-6 **holes** (1.6-3.4 blocks round, wobbly) lie within 0.7 of the radius, 10 apart. The herds: 2, or 3 a quarter of the time; in a patch under 120,000 blocks² 1, or 2 a quarter of the time (`herdCount`, fixed by the seed; the user, October 19: "only 2-3 per biome, 2 being 75% and 3 being 25% ... smaller ones should have 1 or 2 max"; 3, or 4 in a big patch, before), at the patch's deepest spots 96 apart, at least 40 past the lake's edge. A patch so small that its lake leaves no such spot still gets one herd, at the spot furthest from the lake (at least 22 past its edge: `HERD_LAKE_CLEARANCE_LAST`; found October 19 on a seed whose 140-block patch had none).
      - **The lake** (structure `dross:rimefall_lake`, `RimefallLakeStructure`, one piece `RimefallLakePiece`; placed by the planner's `dross:boss_site` placement in its middle's chunk, built chunk by chunk in the "lakes" step): ground above the ice's level cut away; a sheet of **ice** at its level over **dark water** 2 blocks deep at the edge, 7 in the middle, on a bed of gravel with clay patches; the **holes** open water you can fall into, their top water in an invisible light block of level 0 (waterlogged), which Minecraft never freezes over; the **shore** (16 blocks) lowered smoothly from the land's height to the ice's at the water's edge (no cliffs), dips beside the water raised to the ice's level 3 blocks out and then in steps of 1, so the water never gets out; each column keeps its own top blocks (snow, Hoarfrost, packed ice). Nothing grows on it: Rimefall's trees, ice spikes, boulders, ponds, Frostblooms and snow drifts keep 6 blocks off its edge (`dross:not_on_rimefall_lake`, `NotOnRimefallLakeFilter`).
      - **The herds** (feature `dross:rimehorn_herd`, `RimehornHerdFeature`, in Rimefall's last step before the tidy-up): the chunk holding a herd's spot gets 6-8 Rimehorns round it (each tries 15 spots within 6 blocks, then 40 anywhere in the chunk, on Rimefall's ground with room for them; with only 10 tries near the spot a wooded seed once stood up 3), as a natural pack (the first 2 males; now and then a calf).
      - **`/dross goto lake`** (`command/GotoLake`): the shore of the nearest lake (from you in the Dross, from the hub elsewhere), on the side facing you, facing the lake.
      - **Headless tests** (`RimefallLakeGameTest`): Rimefall's 9 nearest patches each planned (a lake in every one with room, its shore inside the patch, 4-6 holes, 2-3 herds (1-2 in a small patch) well apart and off the lake, the same when planned again); the nearest lake generated (ice or open water over water in every lake column, nothing standing on it, the holes don't freeze, a solid wall round the water, Pond Skaters until its cap (1 or 2) are on it); a herd standing at the nearest herd spot.

15. **The fire servant candidates** [built: the looks only, for the user to pick from; not yet looked at in-game by
    the user] (Boss area, `boss/fire/`; the user's request, October 26, 2026, after brainstorming fire bosses with
    their own way of starting the fight: "give me 15 example models of what different bosses can look like ... 15
    bosses in a line, each original, then different variations behind them, 3-4 for each", models only, mixed sizes,
    and "make creative decisions by yourself"). The Fire Necromancer has two open servant places (the Cinder Colossus is
    the first; the boss-site planner keeps Cinder Wastes slots 1 and 2 free, step 12); the candidates avoid what's built
    or planned (no golem, burrowing swarm, rider pair, serpent, lake ambusher, nothing hooded, robed or winged like the
    Snow Angel). Fifteen bosses, each its original look (A) and three variations (B-D), 60 frozen models:
    1 **Cinder Widow** (a charred-wood spider, glowing joints; obsidian, ash-silk brood, molten belly), 2 **Brimstone
    Toad** (magma back; sulfur crown, throat sac, old horned), 3 **Slag Scarab** (a dung beetle rolling a slag ball;
    horned pusher, molten ball, wings open), 4 **Heat Haze** (a gaunt figure of shimmering heat; sun-bleached
    skeleton, dust devil, three copies), 5 **Wicker Effigy** (15 blocks of charred logs and wicker, a caged prisoner;
    burning, half burnt, kneeling), 6 **Glasswright** (a blowpipe for a mouth; glass-backed, four-armed, glass shell),
    7 **Lamplighter** (a lantern for a head, a charred tailcoat; brazier head, candelabra, stilts), 8 **Kilnmother**
    (a living kiln, its door a mouth; bottle kiln, pottery-laden, brick fortress), 9 **Ashen Roc** (a bird of burning
    feathers; on its nest, bald vulture, flame-plumed), 10 **Ashen Smith** (a giant blacksmith at his anvil; tongs
    raised, molten blade, bellows-backed), 11 **Pallbearer** (the Pyre Procession: a skull under a top hat, a burning
    coffin on its back; held overhead, coffin burst, pyre drummer), 12 **Starborn** (Cinderfall: a star-iron creature
    climbing out of its meteor; standing free, still curled, crawling out), 13 **Cinder Hermit** (a hermit crab in a
    toppled bronze bell; brazier, skull, urn shells), 14 **Firestorm** (a funnel of fire round a molten core; ash
    storm, twin funnels, eye of the storm), 15 **Lanternwing** (a moth with glowing eyespots; wings folded,
    glass-winged, lantern belly). Every idea's story (how its fight starts) is in its design's `BLURB`.
    - **Made by** `tools/fire/` (its README): `build.py` (`--only`, `--quick`, `--board`, `--previews-only`), the fire
      materials `firekit/fmats.py` (flames cut out like Minecraft's fire block), `firekit/parts.py`, the designs
      `firedesigns/fNN_<id>.py`; it reuses the Rimefall kit (`tools/rimefall/rimekit`: per-face UVs, the floating-piece
      and flicker checks, the previews). Previews `boss-previews/cinder_wastes/servants/` (`originals.png`,
      `all_designs_1-3.png`, `lineup.png`, `index.html`, a sheet per look).
    - **In the game**: `dross:fire_candidate` (`FireCandidate`, like the Rimefall candidates: frozen, only `/kill` hurts
      it, its hitbox the design's measured size; right-click: its label, name and look), drawn in four passes (solid,
      glow, see-through, see-through glow: `client/FireCandidateRenderer`). **`/dross showcase boss_designs
      cinder_wastes`** (`command/FireShowcase`): the fifteen originals in a row facing you across a walkway (No. 1 on
      the left), each boss's variations in a column behind its original, lanes between the columns, a sign before each
      model, on blackstone; the chat has a line per boss with a button per look and an [overview]. Headless test
      `boss/fire/FireShowcaseGameTest`.
    - **The user's picks so far** (October 26, 2026): the Pallbearer (11A, his first look, at his full 8.7 blocks) and
      the Cinder Hermit (with ten shells) as **regular Cinder Wastes mobs**, not servants (step 16); for a servant, an
      idea of their own after talking it over: the Emberdactyl (step 16).
    - **Next**: the user picks (or asks for changes); then the picks' animations and fights (`BOSS_GUIDE.md`).

16. **The Emberdactyl and the Cinder Wastes' mobs** [built: round 3 of the looks with their animations and sounds,
    the volcano with its hoard; round 3 not yet looked at in-game by the user] (Boss area, `boss/fire/`, `boss/emberdactyl/`; World site's `command/FireShowcase`;
    the user's requests, October 26, 2026).
    - **The Emberdactyl** (the user's name; "a Rodan-like boss"): one of the Fire Necromancer's servants, a volcanic
      pterosaur. **The user's plan** (talked over first, "no coding nothing", then built): it lives on its own volcano,
      which spawns naturally in the Cinder Wastes at the Cinder Colossus's rate (one in every group of 3 Cinder Wastes
      patches, the boss-site planner, step 12; not built yet), and rests there guarding its egg in the nest; it
      attacks you once you're within about **60 blocks** of the volcano or its egg; **300 health**; mostly in the air,
      coming down to the ground for its melee attacks; its wings whip up fire tornadoes (the servant candidate
      Firestorm's, No. 14); once you beat it, the egg cracks and its **young reborn** form (more agile, weaker: **150
      health**) bursts out and fights on; **the egg can't be destroyed**; **no egg trophy**.
    - **Round 1, its looks** (archived: `tools/fire/firedesigns/emberdactyl_round1/`,
      `boss-previews/cinder_wastes/emberdactyl/round1/`): six designs of the adult,
      each with its young reborn form (smaller, sleeker, brighter: the user's words), and the egg: **E1 cinder crest**
      (a swept-back crest), **E2 caldera crown** (a crater on its head), **E3 obsidian blade** (a blade crest, spines
      along its wings), **E4 ember sail** (a sail crest, a long tail with a flame), **E5 magma hide** (plates of crust,
      lava dripping), **E6 ash wyrm** (a double crest, a long tail, ash-grey); each about 17.8 blocks across its raised
      wings and 8.8 tall, its young about 4.5 tall; **E7 the egg** (about 3 blocks tall, on a ring of cinders): A
      obsidian veined with lava, B a crust of magma split by bright cracks, C smoky see-through glass with the young
      curled up inside, glowing. **The user's picks** (October 27, after looking in-game): **E3 obsidian blade**, keeping
      its two blade horns and "the little thingy on its beak, the half circle thing" (the fin on its bill); the
      **obsidian egg with "the magma aspect a little more"**; and the volcano and its lava as they are. And: **wings at
      least 35 blocks across, "like a Rodan level"** (it was 17.8), shown at sizes to decide from (their answer: 35, 45
      and 55); "its body ... much more like the volcano" (their answer: rocky, lava running down it, the volcano's size
      kept); and "make the egg more realistic as well, like a baby thing has to fit in the egg".
    - **Round 2** [built October 27, not yet looked at in-game] (`tools/fire/firekit/ptero.py`: `LOOKS`, `scale_for`,
      `build_curled`; `firedesigns/e01_ember35.py` ... `e05_emberegg.py`; previews
      `boss-previews/cinder_wastes/emberdactyl/`, `index.html`): **E1, E2, E3: the adult with wings 35, 45 and 55
      blocks across** (about 17, 22.5 and 28 tall), each in three looks: **A obsidian blade** (round 1's E3 as picked),
      **B half-moon crest** (its horns half as long again, the fin on its beak made a half moon standing on the bill
      with a glowing rim), **C volcanic** (B, its body like its volcano: dark rock crusted over lava that shows through
      in channels down its body, wing bones and wings, two little craters smoking on its back, basalt columns on its
      shoulders, lava dripping off it); their textures a little coarser the bigger they are (`texture_density`, so a
      giant's texture stays a sensible size). **E4 the young reborn**, the three looks at half the 45's wingspan (about
      22 across). **E5 the egg** (`magma_obsidian` in `firekit/fmats.py`: obsidian broken into big plates, their
      cracks glowing, some plates molten through): **built round its young curled up inside** (sitting on its haunches,
      its head tucked down, its wings folded round it like a cloak, its legs tucked under, its tail coiled round its
      feet, its horns still soft and folded back), the young measured and turned so its longest way runs up the egg,
      and the smallest egg of an egg's shape (1.32 times as tall as it's wide, its top a little narrower) that holds
      every corner of it with a little room: so it always fits. A a little magma, B more, C lots (for the 45: about 15
      tall and 11.4 wide); D B cut open at the front, its young curled up inside (the volcanic look), the shell's
      inside glowing, shards on the cinders; E and F the eggs for the 35 (about 12 tall) and the 55 (about 18).
      Archived since round 3: `tools/fire/firedesigns/emberdactyl_round2/`, `boss-previews/cinder_wastes/emberdactyl/round2/`.
    - **Round 3** [built October 27, overnight, not yet looked at in-game] (the user's look at round 2 in-game: "I like
      the 2nd design" (B, the half-moon crest), "a wingspan of 33 best fits", "the current baby sizes also work", and
      their notes; `tools/fire/firekit/emberdactyl.py`, `firedesigns/e01_emberdactyl.py`, `e02_emberyoung.py`,
      `e03_emberegg.py`): **E1A the Emberdactyl**, 33 blocks across its wings (16.5 tall as it stands), its half moon
      standing on its bill **all along it** ("not all of the semicircle thing is on his beak"), **slimmer** (80% of
      round 2's girth, a deep keel of a chest, no pot belly: "he seems so chubby with the bear belly"), **rebuilt
      wings** ("his wing is not good": a thinner membrane, four rows across each stretch, its trailing edge scalloped
      between the bones, ribs running across it, small thorns swept back along the forearm, a hooked thumb claw) and
      **less lava on its scales**; **E2A the young reborn** at round 2's size (22.5 across) with **more lava** on it;
      **E3 the egg** with **less shell** (2 units thick, snug round its young curled up inside: about 13.4 tall and 10.4
      wide), A a little magma, B more, C lots, D cut open. Every part on its own bone (`s.part`), so the same code builds
      the statue and the animated mob.
    - **Animations** [built October 27, overnight] (the user: "work on the animations"; `tools/fire/mobs.py`, the
      modules `firemobs/emberdactyl.py`, `emberyoung.py`, `common.py`; the Rimefall animals' kit, legs and wing wrists
      planted with the golem IK; every frame checked for clipping and the floor): **hover** (its idle: slow heavy beats
      over its nest; since the user's third look, October 30, two beats a loop with one slow look each way: its head's
      sway had been twice the loop's length, so its head jumped 19 degrees back at every loop, "the head ... snaps
      back"; the fly loop's head and tail sway had the same seam), **fly**, **glide**, **dive** (wings swept back, the plunge, a flare out), **screech** (it rears,
      wings up, then throws its head forward and screams, its head and wings shaking), **gust** (wings drawn back, one
      huge beat: the fire tornadoes' moment), **grab** (a swoop, legs forward, talons closing), **snap** (a beak lunge on
      the ground), **perch** (on its legs and wrists, the wing fingers folded up its sides like a pterosaur's; since
      October 30 a slow watch over its land, 10 s: its head turns one way, eased, holds, back to the front, holds, the
      other way, 9 degrees (it swung 24 degrees side to side without a pause every 4 s: "his head is very snappy"),
      `PERCH_LOOK`), **walk**,
      **death** (a last scream, wings flailing, onto its belly, wings spread). **The young makes the same moves 1.6 times
      as fast** (the user's stage 2 rule: "bam bam ... no rest"), higher off the ground in the air (its swept wings hang
      lower). Previews: `boss-previews/cinder_wastes/emberdactyl/animations/` (a GIF of each, `index.html`).
    - **Sounds** [built October 27, overnight] (`tools/fire/sounds.py`, all synthesized from scratch with the Rat King's
      synthesizer): **its screech** (the user: "for his screech I want to copy Rodan"; the film's cry is the studio's, so
      an original one in its spirit: a huge, high, piercing shriek with a fast warble and a metallic, ringing edge,
      echoing as if across a valley), three versions to pick from (a long rising-falling shriek; a "kraa" bark then the
      long "eeeaah"; a trilling, stuttering one), the young's higher and shorter; rattles and squawks, wingbeats, the
      gust's whoosh and roar of flame, the dive's rising wind, the obsidian beak's snap, talons, hurt, death (a falling
      scream, a croak, the crash), steps. Events `entity.emberdactyl.*`, `entity.emberyoung.*`; the page
      `boss-previews/cinder_wastes/sounds/index.html` plays every version; **`/dross showcase boss_sounds emberdactyl`**
      (`command/FireSoundShowcase`) lists them with [play] buttons. The showcase models play them at their animations'
      moments (`FireSounds.CUES`: the screech at its scream, a wingbeat each beat, the gust...), quiet until a control or
      a right-click starts an animation.
    - **Round 4: the user's look at round 3 in-game** [built October 27, not yet looked at in-game] (the user's notes,
      the same day; `firekit/emberdactyl.py`, `firemobs/emberdactyl.py`, the new `firemobs/wingfold.py`,
      `firedesigns/e01-e03`, `tools/fire/sounds.py`):
      - **Its screech, Rodan-like and kaiju-sized** ("again I want the scream to be Rodan-like ... make all the noises
        deeper, a kaiju-level noise"): three new screeches, all synthesized (never a film's recording): a huge shriek of
        five detuned voices with Rodan's fast warble (13-20 Hz) and a metallic ring, over a roaring throat two and three
        octaves down, a sub-bass weight and a valley echo (cliffs at 0.38, 0.82 and 1.31 s, a 3 s tail): 1 a long
        warbling shriek rising out of a growl, 2 a harsh "KRAAK!" then the long scream sliding down, 3 a stutter of
        chopped bursts breaking into a long falling roar (about 5.5 s each with the echo). Every other sound of its
        deeper and bigger too (wingbeats air whumps falling to 24 Hz, the gust, the dive, the snap, steps, the death),
        the young's deeper than before but still higher and shorter than the adult's. The snap's clack and the death's
        crash now land on their animations' moments. `sounds.py --only emberdactyl,emberyoung` rebuilds just these.
      - **Its mouth** ("his teeth stay with his body and part of the inside of his mouth is out; remove that lava part
        near his mouth, only keep his tongue"): the teeth are rooted in the bills' edges, 6 a side in the upper (on the
        head), 5 in the lower (on the jaw), so each row opens with its jaw; the glowing lava lump in its throat is gone;
        only a tapered tongue lies inside the lower jaw.
      - **Its wings never through its body** ("when flying the back half of his wing intersects with his body"; "when
        he walks part of his claw or his wing goes through his body"): each membrane starts where the arm leaves the
        body, its root 3 units off the flank, and each stretch hangs on a bone of its own along its hinge; after every
        frame is posed each stretch folds about its hinge by the least amount that keeps it out of the body, legs, tail,
        neck, head and the floor, eased over time (`wingfold.py`); on the ground the membranes are furled up its arms
        (`GROUND_FURL`), its wrists planted further out (`WRIST_OUT`), the dead pose's legs out behind it. The clipping
        check now holds the membranes, arms and wing bones off its body and head: no clipping in any animation, adult or
        young.
      - **The young much more magma** ("not enough"): its hide, belly, wing bones, horns and brow lava under a thin
        obsidian crust (wide glowing channels), its membranes fully veined with lava.
      - **The egg mostly obsidian, its inside all lava** ("less magma ... mostly obsidian, a gradient, and the inside is
        all magma and lava"): glassy obsidian from near-black at its foot to violet at its top (`shell_obsidian`), no
        magma traces; E3A obsidian fade, E3B ember foot (a dim red glow fading up its lower part; in the nest), E3C faint
        cracks, E3D cut open, its lining all lava and a pool of lava in its bottom.
      - **Ten eye studies, Rodan-like** ("give me variations on his eyes, similar to Rodan"): **E1A1-E1A10**, the
        adult's head and neck at full size (about 16 blocks wide), each with its own small, deep-set, glowing eye under
        a heavy brow: 1 amber beads, 2 ember slit, 3 white-hot coal, 4 blood ember, 5 raptor gold, 6 pinpoints, 7 fire
        rings, 8 spark eyes, 9 spiked brow, 10 lava tears (`EYE_STYLES`, `build_eye_study`); in the gallery in rows of 5
        behind the rest (`FireShowcase` `STUDY_GAP`, `STUDIES_PER_ROW`), a chat line with a button for each. The adult
        keeps its own eyes until the user picks.
      - **Fire falling from its wings as it flies** ("fire needs to fall from his wings like particles, and later in
        the battle actual fire"): 10 marker bones along each wing's trailing edge and its tip (`ember_l0-9`, `ember_r0-9`);
        while it hovers, flies, glides, dives, gusts, grabs or screeches, each wing sheds flames, embers cooling from
        orange to dark red as they fall (`DrossColors.EMBERDACTYL_WING_EMBER`, `_COOL`), now and then a drop of lava and
        some smoke, carried along by the wing's own movement; the young sheds 1.7 times as much
        (`client/EmberWingFire`, from GeckoLib's bone tracking; only within 160 blocks, none on Minimal particles). Real
        fire in the fight comes with the fight.
    - **Round 5: the user's look at round 4 in-game** [built October 27, not yet looked at in-game] (their notes and
      answers the same day; the plan agreed first: "talk to me first before coding, then I will give approval"):
      - **Its eyes: E1A2, the ember slit** ("E1A2 is the best eyes, the evil-looking ones"; `ADULT_EYE = "slit"` in
        `firekit/emberdactyl.py`); **the young's plain round amber eyes** ("make the smaller eyes not evil and just
        normal again", `YOUNG_EYE`). The ten studies are gone from the game, the gallery and its test (archived in
        `firedesigns/emberdactyl_round3/e01_eye_studies.py`; `EYE_STYLES` and `build_eye_study` kept).
      - **Its wings never cross each other** ("the wings clip through each other ... when he goes back to charge it
        up"): `wingfold.crossings()` checks the left wing's membranes against the right's in every frame (and
        `CLIP_PAIRS` the wings and arms against each other); the dive (`DIVE_SWEEP`, `DIVE_FOLD`) and the death's
        flailing (`FLAIL`, `DEATH_RAISE`) were crossing and no longer do.
      - **In the gust's wind-up its wings close together over its back** ("the back of the wings needs to be touching
        each other at their own backs ... make his wings close up when he does the dust tornado attack"), touching but
        never through each other (`GUST_CLOSED`), its neck and head bowed so its horns stay clear (`GUST_HEAD`), then the
        one great beat opens them. Its eyes stay open (the user: closing them only in death).
      - **The membranes nearest its body in flight** ("the parts of his wing closest to his body when he flies clip
        through each other ... it just doesn't look natural ... those two parts spike up, make them smaller"): the inner
        membrane narrower (`INNER_CHORD` 0.6), neighbouring stretches folding almost together (`COUPLE` 0.92) so the
        wing bends as one surface, and in the screech the inner membranes drawn in along the arm as its wings rise
        (`SCREECH_FURL`; they stuck up over its back like boards).
      - **Sitting down** ("the geometry on the part of him that sits down looks messy, clean that up"): on the ground
        (perch, walk, snap) the two inner membranes bunched in a band along the arm and the three outer ones folded
        away, the bare wing finger folded up along its forearm (`GROUND_FURL`); no slivers of membrane left.
      - **Three deaths for the adult, to pick from** ("for the big one, death: magma cracks and stuff, he closes his
        eyes ... maybe consider making his body break up into pieces"; their answer: "give me options"): eyelids
        (`lid_l`, `lid_r`, hidden behind its eyes until a death) and glowing magma cracks spreading over it (the
        `_cracks` texture, drawn full-bright by `client/FireDeathLook`): **death** (5.0 s: it falls, its eyes close,
        the cracks spread), **death_break** (6.2 s: then it shudders and breaks at 4.2 s: its wings split at their joints
        and slide apart over the ground, eight pieces of crust burst out of its body, tumble and land flat; bones
        `chunk_0`-`chunk_7`, hidden inside it until then), **death_crumble** (7.7 s: its wings crumple back, its neck
        slumps, the crust heaves up and settles over its back as a heap of rock, the cracks cooling). Sounds: its death,
        then the stone breaking (`entity.emberdactyl.break`, 2 versions) or crumbling (`.crumble`).
      - **The young crystallizes into obsidian like the Colossus** ("when the little one dies make it crystallize into
        obsidian like the Colossus"): its **death** (4.1 s): it falls, closes its eyes and hardens into an obsidian
        statue that stays (the `_statue` texture fading in over its glow; `entity.emberyoung.harden`).
      - **Its sounds** (their picks: "I like the hurt, talon crunch and the wing: keep both versions and alternate them;
        the dive, alternate them; both versions of the tornado; all 3 of the rattle"; "for the bigger kaiju it needs to
        be deeper"): every version of those is kept and played in turn (each model takes the next one each time; each
        version also its own event `<event>.v<n>`, with a numbered button in `/dross showcase boss_sounds emberdactyl`);
        **the young keeps the three screeches of round 4** (the user's "okay with the voice right now ... with the
        younger one") and **the adult has three new ones an octave deeper**, a kaiju's (1 the long call: up out of a
        growl, held and trilling, sinking into a roar; 2 two harsh barks, then the long scream; 3 a rattling throat-trill
        breaking into a long, falling, growling roar).
    - **Its volcano** (the user: "a tall, steep volcano with an open crater: a lava lake at the top and the nest on a
      basalt pillar ... lava streams, smoke, scorched bones, and a climbable path ... make this one have much more lava,
      like heaps of lava"; `boss/emberdactyl/EmberVolcano`, every number in `EmberVolcanoTuning`): 70 blocks tall, its
      foot about 58 out (pushed in and out in lobes), the flanks steepening to a jagged crest 18 out with basalt
      spires, ridges and a gully under each river; in the crater a **lava lake** (13.5 round, 4 deep, 13 under the rim)
      and in its middle the **nest's basalt pillar** (6 out of the lake, a ring of bone blocks and charred logs round a
      bowl of ash and magma, where the egg lies); **8 lava rivers** down the flanks, each a cascade of lava pools sunk
      into its gully (a rock lip of magma and obsidian holding each pool over the next), a **lava pool at each river's
      foot** with a field of cooled crust round it (lava showing through), and **26 lava pockets** between them: about
      5,400 lava blocks in all; **every lava block has lava or something solid under it and on its four sides** (the
      Colossus lairs' rule), so it's all still lava that never spills (worked out before anything's placed: a neighbour
      that falls short is raised with rock to the lava's top, a lower pool's first row becomes the lip; the lava goes
      in last, in one tick); a **path** winds up from its foot in front (where you stand) half way round the cone,
      never climbing more than a block a step, to a **lookout** on the rim over the crater, lanterns on bone posts
      beside it, lava kept 2 blocks off it; **signal fires** hidden in the crest (their smoke columns), 30 **cinder
      vents** (smoke and embers), obsidian shards; **scorched bones**: two great ribcages half buried at its foot, bone
      piles, skeleton and wither skulls; drifts of ash on its upper flanks; the ground round it re-laid as ash and
      basalt out to 15 blocks past its foot, thinning out over the land beyond. Built a piece at a time (at most 40 ms
      a tick, its chunks held by tickets; about 340,000 blocks, half a second of work in all). Since round 2 the nest's
      pillar is wider (7.8 across its top) to hold the bigger egg, its ring of bones and logs just clear of it. **The
      hoard** (the user, October 27: "add chests or gold at the top or ores and stuff"): two chests at the lookout, either
      side of it, **empty for now** (the user, the same day after looking: "remove all the loot from the chests, I will
      decide what to put in them later"; their loot table is gone), Duskstone gold ore and gilded blackstone heaped
      round the lookout (`HOARD_GOLD` 16; gold blocks and raw gold blocks until November 2, the user: "not actual gold
      blocks, that's a little too OP ... make it the ore"), the same ores in the nest's ring round the egg (`NEST_GOLD`
      0.3, `HOARD_ORE_SHARE`) and Dross ores (gold, Moonsilver, Stormite) glinting in the
      crater wall (`CRATER_ORES` 0.06). **The path made plain** ("make the path up a little more obvious"): paved with
      polished blackstone bricks, **a border of pale bone blocks** along both edges (two pale lines up the dark cone by
      day), **a shroomlight set into its middle every 3 blocks** (`PATH_LIGHT_EVERY`: a dotted line of light by night)
      and lanterns on bone posts every 6 (`PATH_LANTERN_EVERY`, was 9).
    - **In the world** [built October 29, 2026, not yet tested in-game] (the user: "the spawning of the volcano", as
      often as the Colossus's lairs): **one volcano in every group of 3 Cinder Wastes patches, never in the Colossus's
      patch**, out forever (the boss-site planner's `EMBER_VOLCANO`, the Cinder Wastes' second boss, step 12). Its fit
      test (`VolcanoFinder`, from the noise alone): of a patch's deepest spots, those with Cinder Wastes all round out to
      84 blocks (`FIT_RADIUS`), land under its foot rising at most 30 blocks from its lowest tenth to its highest
      (`MAX_RELIEF`) and the land round it standing at most 12 over its ground (`MAX_SURROUND`, so it rises out of the
      land, never half buried in a hollow), the best by relief plus twice that; its smallest form 66 blocks, 60 of relief,
      any surroundings (`RELAXED_*`). **Built the first time a player comes within
      384 blocks** (`VolcanoPlacer`, like the lairs: its chunks load with tickets while a background thread plans it,
      then it's built at most 40 ms a tick, the lava on a tick of its own; saved per patch, `EmberVolcanoData`,
      `data/dross_ember_volcanoes.dat`; a half-built one is finished when the server stops). **On the real land**
      (`EmberVolcano.planOnLand`, the generator's own heights read every 2 blocks): its ground level is the middle of the
      land round its foot (`LAND_BASE_SHARE` 0.5; 0.1 left the first one half buried among higher land), its path starts
      where the land just outside its foot is lowest; where the
      land is higher its flanks run on into it (re-laid as its rock), where it's lower the ground round its foot steps
      down to it a block at a time, diagonally too (`skirt`, through its fringe if need be; natural ledges in the ground
      round its foot filled into steps), re-laid from a few blocks under the land up (nothing hollow, no natural lava
      pool left buried under it);
      fluids just under its fringe are sealed; the showcase's flat volcano comes out exactly as before. **The way onto
      its path** (November 3, after a headless run found a river's foot pool and its crust right in front of the path's
      foot, and the ground beside them held up so it ended in a 6-block drop to the land): a strip 4 blocks either side of
      the line from the path's foot straight out over its ground is kept free of lava, crust, vents and decorations
      (`WAY_IN_HALF_WIDTH`), and a foot pool and its crust go only where the land is at most 4 blocks under its ground
      (`FOOT_POOL_MAX_RAISE`), so from the path's foot the ground steps down a block at a time onto the land.
      **`/dross goto lair emberdactyl`** (`command/GotoVolcano`): the foot of the path up the nearest volcano (from you in
      the Dross, from the hub elsewhere), facing up it, building it first if need be. `/dross goto biome` never lands
      within `VOLCANO_CLEARANCE` (its reach plus 8) of one, built or planned. The boss-site map draws its patch with a
      lava-red ring (`DrossColors.PREVIEW_SECOND_BOSS_SITE`). Previews of one on the real land:
      `boss-previews/cinder_wastes/emberdactyl/volcano_land_*.png` (the probe's `volcanoOnLand`, then
      `python tools/fire/volcano_preview.py run/probe/ember_volcano_land.txt volcano_land`). Headless test `command/GotoVolcanoGameTest` (one volcano in
      each of the first groups, never the Colossus's patch, slot 1, the same when planned again; built and landed on
      through the command; its lava walled in and still a few seconds later; its rim; its path walkable; the ground from
      the path's foot outwards, and onto the land past it, a block's step at most; a biome landing keeps clear). The probe
      `EmberVolcanoProbeGameTest.volcanoWayOnto` (namespace `dross_volcano`) lists the planned columns along that line.
    - **The fight** [built October 29, 2026, not yet tested in-game] (the user's plan of October 27 and their answers of
      October 29: "do everything right now", committing each stage; Boss area, `boss/emberdactyl/`; every number in
      `EmberTuning`): **the adult `dross:emberdactyl` (400 health) and its young reborn `dross:emberyoung` (175)**, built on
      the showcase's fire model (`EmberBoss extends FireCandidate`: its look, glow, wing fire, death cracks, synced
      animations and their sounds), alive: it flies (no gravity, straight at where it goes, kept over the ground, never
      further than its leash from home: 100 blocks, the young 130), turns at most 9 degrees a tick.
      - **At its volcano** (`EmberKeeper`, every 2 s, a player within 200 blocks, never on Peaceful): its egg
        (`dross:emberdactyl_egg`, `EmberEgg`: design E3B; can't be destroyed, only `/kill`) in the nest and the adult
        perched on its ledge on the rim opposite the lookout, facing outwards (the user's second fight: perched on the
        jagged crest facing the nest, its body went through the rock; "make his spot on the edge of the top of the volcano
        facing outwards"): the volcano lays a flat ledge of rock there at the crest's height, jutting out over the outer
        flank, the crest beside it cut down to it and room kept clear for its body and its head held out in front
        (`EmberVolcano.planPerch`, `EmberVolcanoTuning.PERCH_*`; saved with the volcano, `EmberVolcanoData.Volcano.perch`;
        checked by `FireGalleriesGameTest.checkPerch`); the fight's state saved with the
        volcano (`EmberVolcanoData.State`: WAITING, ADULT, YOUNG, BEATEN; beaten, never again). **It remembers its own
        Emberdactyl by its id** (`EmberVolcanoData.boss`; the user, November 2: one chased a raged Wither out past where
        its volcano looked for it, 130 blocks, and a second came, and that one's death hatched the egg while the first
        lived on): a new adult (or young) comes only if none is recorded or its own was removed without dying (Peaceful,
        `markLost` from `EmberBoss.remove`), never while its own is alive anywhere, out of sight or unloaded; only its
        volcano's own adult hatches the egg as it dies. **Nothing spawns by itself on its ledge** (the user: "make sure
        no mobs actually spawn on that platform"): natural spawns within 12 blocks of the perch, 6 over or under it, are
        refused (`EmberKeeper.onSpawnPlacementCheck`, `PERCH_NO_SPAWN`). Then (the user, November 3: "mobs can spawn on
        the surface, I saw it happen") for every ledge: until then only a volcano of the Dross's own, saved with its
        perch, counted, so one built by `/dross boss arena emberdactyl` (in any dimension, never saved with the world's) or
        saved before it had a ledge let them spawn; now every Emberdactyl about keeps its own ledge listed while it lives
        (`EmberKeeper.keepLedge`, every second from its own tick; dropped when it dies or is removed), and a volcano saved
        without a perch counts the spot on its rim its Emberdactyl perches on. Headless test
        `EmberFightGameTest.nothingSpawnsOnItsLedge` (a zombie's natural spawn by an Emberdactyl's ledge refused, one
        40 blocks off and a spawn egg's by it allowed, the ledge free once it's gone).
      - **Waking**: a player (not creative or a spectator; at a world volcano, since November 9, 2026, only one whose
        Blind Oracle quest has reached it, and its crater is warded against the others: step 19) within 60 blocks of its volcano's foot (`NOTICE_RANGE` +
        `VOLCANO_FOOT`), a raged enemy near (the Rage Wand, below), or a hit; **one from a spawn egg or
        `/dross boss summon` fights from the moment it comes and never goes back to resting** (`makeHostile`, saved as
        `Hostile`; the user's third look: "when I use their spawn egg make them insta hostile as soon as the two
        spawn"; until then it hovered calm over where it was spawned until a player came within 60): its screech, heard from afar (volume 12: 192
        blocks; the user's "make sure its screech can be heard from afar"), lifting off, and its boss bar (players within
        110 blocks; "Emberdactyl: The Sky That Burns", the young's "...: The Ember That Remains"). With nobody to fight for
        15 s it goes back to resting, its health as it is; with nobody within 64 blocks for 3 minutes it's back at full
        health too ("Every boss: the rules" above, since November 7, 2026). Its flight's
        loops (hover, glide, fly) change by its speed with a margin and a 1.5 s hold (`FLIGHT_LOOP_*`): a speed near
        the line flicked them every tick, each change starting the loop again.
      - **The moves** (`EmberBoss`; the user's approved numbers, in hearts; picked by its target's distance: under 16
        blocks grab 30 / buffet 25 / dive 20 / screech 15 (the young: screech 5, dash 25), 16-40 dive 25 / tornadoes 30 /
        strafe 25 / grab 20 (the young: dive 24, tornadoes 31, dash 20); since the user's third look (October 30: "the
        1st stage screeches too much, make it do other attacks like tornado more and peck more or dive more") the
        adult's close row grab 25 / buffet 15 / dive 35 / tornadoes 20 / screech 5 and its mid row dive 32 / tornadoes
        38 / strafe 18 / grab 12, its screech back only every 30 s (15 before), and lying stuck it pecks 85% of the time
        (60) and screeches 8% (40) (`STUCK_*`; the young's as they were), over 40 **glide in** 75 / strafe 25 (the tornadoes
        5 points more likely in both stages since the user's first fight; far off no tornadoes since their second: "he
        always starts with a tornado even when you're far away ... instead make him do his fire glide thing then dive at
        you once he is closer"; it was strafe 35 / tornadoes 40 / dive 25; `EmberTuning` `CLOSE_`/`MID_`/`FAR_*`); a move
        on cooldown drops out): **glide in** (from far off: it glides at you 12 blocks over the ground, fire dropping off
        it onto the ground every 3 ticks, and dives once it's within 22 blocks, `GLIDE_*`); **dive bomb** (the adult first
        climbs about 10 blocks higher, its wings beating, at most 2 s, a roof stopping it sooner: `DIVE_CLIMB`,
        `DIVE_CLIMB_TICKS`; the user, November 5, 2026: "the Emberdactyl should go up a little higher before he dives down
        ... the younger one's height is good"; the young dives from where it is) 7 within 7 blocks (5 until the user's first fight: "make the explosion
        when he dives much bigger, like a 5-7 block radius with knockback and knock-up"; the young's a little smaller), six
        blasts and a dozen patches of fire round it, everything thrown out and up hard (`DIVE_THROW` 1.6, `DIVE_LIFT`
        0.95, 60% of it at the edge; thrown even when the hit didn't count), then **stuck 3 s on the ground** (the melee
        window: there it may **beak snap**: **five pecks** in a row (the user: "make sure it can do 5 beak pecks all at
        once"), 4 hearts each, every one counting (it was one snap of 7), each landing as its bill strikes the ground
        (half way through the snap, `SNAP_HIT_SHARE`; until the user's third look it landed at 0.35, the bill still 11
        blocks up), **everything within 5 blocks of where its bill strikes** (14.4 blocks in front of its feet, the
        young's 10.5: measured from the models; the hitbox counts, not only the feet) and everything in front of it from
        under its chest (4 behind its feet) out to there, 5 either side, with rock, embers and a burst of basalt (the
        user's second fight: "when you are directly under him his pecking attack doesn't really hit you ... a small AoE";
        their third look: "I was in front of the beak and it does no damage to me": it reached 15 blocks, so just past
        the tip was safe; `SNAP_*`), wing buffet or screech, then takes off; **it stays where it landed but turns where it
        lies, any way round, to face where its target was a second ago** before each peck, 12 degrees a tick (the young
        twice that), however uneven the ground under it, but never swinging a wing or its tail into a block (half the
        turn if that fits; November 18: turning freely, the young swung its wings into a crater's rock and stuck there,
        `EmberFightGameTest.youngClimbsOutOfACrater`) (`pivotToAim`,
        `PECK_AIM_DELAY` 20 ticks, `PECK_TURN`; the user, November 9, 2026: "turn around in all directions to attack
        where the player was like a second ago ... it should stick to one place after it lands"; it turned towards
        where they were that moment, only where its wings and feet allowed, so on a hillside it hardly turned));
        **fire tornadoes** (`FireTornado`: the Firestorm candidate's model
        spinning, 2, 3 when enraged, smaller for the young; 8 s after its target, pulling you in, 1.5 a second and fire,
        **throwing you up into the sky** in its core: the user's request); **strafing run** 4 and fire, low along a line
        over you breathing fire, a trail of the Colossus's temporary fire under it (4-5 s); **talon grab** 3: it closes
        in first, flying, and swoops only once its swoop reaches you and its body fits over you (or close by, beside a wall:
        `GRAB_SPOT_SEARCH`), flying exactly onto you
        as its talons close, so it always catches (the user, October 30: its talons closing on nothing over their head,
        "remove this weird grab attack that doesn't grab me into the sky": it swooped from wherever it was and missed
        when too far or high; it gives up without a swoop if it can't get close in 4 s: `GRAB_SWOOP_SHARE`,
        `GRAB_APPROACH_TICKS`; since November 2 the swoop starts about 11 blocks off, not 18, the user: "it just does its
        grab attack for no reason when I am not nearby": its talons reached out at the air in front of you); carried off and dropped near where it caught you, at most 6 blocks off (`GRAB_DRIFT`; the user, October 30: "why does he
        bring me up to the volcano, just drop me when we are fighting on the ground"; until then over its crater when
        it had one, the user's earlier "anywhere, lava included"); carried, you hang from its talons as its **passenger** (`positionRider`, `shouldRiderSit` false:
        your own game moves you with it, smoothly, and you look round freely; sneak and you struggle free and fall; the
        user's second fight: "I want to be able to move around as he carries me ... not only be forced to look up ... it
        also looks very stuttery": the server had moved them every tick, their view snapped back each time), only ever in
        open air (the user's first fight: it carried them through its volcano's side, "he tried to suffocate me ... do
        math related to the current ground and the player's current height"): it climbs straight up until you're 4
        blocks over the highest ground on its way (`GRAB_CLEARANCE`), flies across, comes down and lets go, and you're
        never moved into a block (`hangSpot`); **the drop never takes more than half your health** (the user: "make it so
        he can't drop me from any more than where it does at max half of my health"): it lets go 3 blocks plus half your
        health over the ground (4 to 20 blocks, `GRAB_FALL_SHARE`, `GRAB_DROP_MIN`; it was always 20), then 4 blocks
        higher, the young 8 (`GRAB_DROP_EXTRA`, `YOUNG_GRAB_DROP_EXTRA`; the user, October 30: "he drops me a little too
        early, make sure that in the 2nd stage he definitely drops me a little higher"), holding you there 0.6 s before
        it lets go (`GRAB_HOLD_TICKS`), and when you land
        (let go, or struggled free, within 30 s) the fall's damage is cut to half the health you have then
        (`EmberBoss.capGrabFall`, `EmberKeeper.onFall`); a player carried off who logs out is let go first;
        **wing buffet** 4, a cone in front, thrown about 25 blocks (`BUFFET_THROW`; the user, October 30: "knock me
        back 5 more blocks"; 20 before), a blast that keeps pushing (the user, November 2: "the knockback is super small,
        it's barely moving me back at all, I should feel the knockback": for 6 ticks whatever it threw is kept moving
        away at 3.2 blocks a tick or more, only half its knockback resistance counting, lifted 0.8: `BUFFET_PUSH_TICKS`,
        `BUFFET_RESIST_SHARE`, `BUFFET_LIFT`): in the air it first swoops down to 9 blocks from you,
        4 over you (`BUFFET_APPROACH`; from its circle, 18 up, it reached nobody: the user, "it needs to push me back"),
        and it throws whoever's in the cone even when the hit didn't count (a player just hurt or burning wasn't thrown);
        **screech** 1, slowed, everyone within 20 blocks thrown about 20 (the user's "20 blocks"; the young's comes back
        only every 25 s and seldom from the ground: the user, it screeched "a little too much"); magma spit removed (the
        user). Ranged hits do full damage. **The young drops fire wherever it flies** (the user's second fight: "whenever
        he does his glide animation he drops fire onto the ground, whenever he flies"; then, October 30: "much more
        aggressive ... not just 1 fire every couple blocks, always fire when he glides"): fighting in the air, a solid
        trail of temporary fire on the ground under it, a row 2 blocks wide across its path for every block it flies
        (`YOUNG_TRAIL_WIDTH`; 5 until the user's next look the same day, "a little too much fire, maybe only 2 fires
        wide")
        (`EmberBoss.fireTrail`), a patch under it every 3 ticks while it hovers in place, flames and lava falling off
        it, each fire burning 3.5-5.5 s, where the ground is within 40 blocks (`YOUNG_TRAIL_*`, `YOUNG_FIRE_*`; until
        then a patch every 5 ticks, several blocks apart at its speed).
      - **The Rage Wand** (the user's third look: "I used the rage wand on the adult then ... the younger one, nothing
        seems to happen between the two"; it was no `RageLeader`, so the Rage gave it its headbutt, and its moves hurt
        only players): raged, it wakes and goes for the nearest raged mob of another team before any player; its blows,
        fire and tornadoes hurt raged enemies (a tornado reaches 30 blocks up for one flying over it), never its own team.
        Against another Emberdactyl it fights in the air: its talon strike (the grab's swoop, raking it without carrying
        it: too big), buffet, screech, tornadoes and the young's dash, its dive only onto one lying stuck (`DUEL_*`), both
        circling over the ground under each other (circling each other's heads they'd climb for ever). **Its peck in the
        air** (the user, November 1: "when facing an enemy that can fly, the Emberdactyl can do its peck in the air"):
        against anything flying (another Emberdactyl, a Wither, a ghast, a phantom, a bee, a bat, a blaze, the Ender
        Dragon, anything with no gravity off the ground, a player gliding on elytra: `EmberBoss.flies`) the same air fight
        with **air_snap** in it (`DUEL_PECK` 30): three pecks one after another (`AIR_SNAP_PECKS`), each 4 hearts (the
        snap's), everything within 3.5 blocks of its bill hurt (`AIR_SNAP_RADIUS`; the young's no less than three quarters
        of that) and knocked on; it flies so its bill meets its enemy at the strike (the adult's 18.5 blocks ahead of its
        feet and 12.25 up, the young's 12.6 and 10.7, measured from the models, `AIR_SNAP_BILL_*`), at the nearest part of
        its enemy's body from where its bill is (a tall enemy, another Emberdactyl, it pecks where it is: aiming at its
        middle, two raged ones each flew under the other until both lay on the ground), never lower than 2 blocks over
        the ground (`AIR_SNAP_CLEARANCE`), turning to it until just before; it stops when its enemy lands, dies or gets 40 blocks off. Its animation (`tools/fire/firemobs/
        emberdactyl.py`, `air_snap`, 0.9 s, the young's 0.56): a harder wingbeat, its neck drawn back and up, then a
        lunge forward and a little down (the whole of it surging about 3 blocks forward), its jaw snapping shut at 0.556
        of the way, and back; its sounds a flap and the beak's clack on the strike; its pieces' boxes follow it
        (`FireHitboxes`, below). Headless test `EmberFightGameTest.airPeckHitsAFlyer` (an iron
        golem with no gravity hanging in front of it loses all three pecks, and it stays up in the air).
      - **Blocks stop it** (the user, October 30: the young "likes to clip through walls", and both went up through the
        bedrock arena's roof, "make it so they can't clip through ceilings and stuff"; until then it flew through
        everything, `noPhysics`, and inside a roof took its top for the ground): it moves like any mob against blocks,
        sliding along walls and rising over one in its way (`CLIMB_ON_BUMP`); it still never shoves what's beside it.
        Never even a little into the ground (`FLOOR_EMBED`: Minecraft lets something already inside a block move on
        through it, and half a block into the bedrock arena's 1-block floor it sank through it: the user, "the
        Emberdactyl clips through the floor, through the bedrock"). **Fire never hurts it** (its own trail and
        tornadoes, lava: once blocks stopped it, it stood in the fire it laid, and its own damage rule had skipped the
        game's one for a fire-immune mob: the user, "now the Emberdactyl takes damage from its own fires").
        **Its whole body is solid** (the user, October 31: "make it so the wings count for the Emberdactyls like a
        physical box ... those can't also clip through walls", then its head went into the bedrock, "his entire body"):
        boxes round its head, neck, body, wings and tail as it's posed now (its hitbox pieces, `FireHitboxes`, below,
        since November 5, 2026; until then `EmberShapes`, each box an animation's whole sweep) stop against blocks like its own hitbox
        (`EmberBoss.shapesClip`, with vanilla's own collision maths; one already in a block can still move out), it
        doesn't turn when a turn would swing one into a block (half the turn if that fits) and is pushed a little away
        from what's in the way (`WING_NUDGE`), and its grab picks a spot where they all fit (`fitsAt`). **It turns
        before it gets to a wall** ("he should recognize there is stuff in front of him, he should turn earlier"):
        flying, it looks 10 ticks of its flight ahead (at least 6 blocks) and, with a wall there, turns its course to
        the nearest side with clear room, at most 12 degrees a tick, else slows and climbs (`steerClear`,
        `EmberTuning.AVOID_*`). In a space narrower than its wings (the adult's are about 37 blocks across flying, the
        bedrock arena's 3-5 team sections 29 and less) it can't turn freely. **Cheaper in open sky, never waiting on
        land being made** (November 20, 2026, from the performance test, `perf/ServerPerfProbeGameTest`): with nothing
        of the land reaching up into the space its pieces sweep (every column's motion-blocking height, a block to
        spare, under it: `clearSky`) its wall checks stop there (checking its ~28 pieces against the blocks round them
        every tick was most of its cost: the adult and its young fighting took the server 2.8-3.3 ms a tick after,
        4.5-7.2 before); and its checks never look into a chunk that isn't finished (`landReady`): at the edge of the
        loaded land one made the server wait 9.6 s for a chunk still being made; unfinished land counts as a wall it
        steers away from. **Never out of a wall's other side, never
        out of its arena** (the user, November 2: "the Emberdactyl was in the bedrock arena when I was fighting him, I
        died, went outside the arena and it somehow escaped": its dive snapped it onto the spot it dived at, a player
        outside the wall): a move that would put its body into a block is undone (`BODY_CLEAR`); its dive lands on its
        spot only if it can get there (no block between, its body clear there), else where the wall stopped it; dying,
        it glides only to a resting place with nothing between; and one whose home is in a bedrock test arena (summoned
        or spawned in it) is kept inside its walls and under its roof (`EmberBoss.keepInArena`). Headless test
        `EmberFightGameTest.staysInItsArena` (in an arena, it goes for a cow outside the wall for 300 ticks and never
        leaves it) and `volcanoRemembersItsOwn`. **Never stuck against rock** (the user, November 6, 2026: "the young
        Emberdactyl is now stuck going into a wall forever ... it's doing its glide thing and moving into the volcano and
        not stopping": hatched in its crater, its wings under the jagged rim and against the walls, it could neither
        climb, go on nor turn, only bob against the rock): a piece of it already inside a block (a pose change can swing a
        wing into the rock) never stops it (`EmberBoss.inBlock`), and when, flying, it gets less than a quarter of the way
        it's told to go over 1.5 s with blocks stopping it at least half that time (`STUCK_*`; chasing a quick enemy round
        in open air gets it little further too, but nothing stops it: a first try without that rule had the adult fly off
        from its fight with the young), it frees itself for 2 s (`FREE_*`): its pieces don't stop it (its own box still
        does), and it slides to the nearest spot with open sky over all of its own box, out to 12 blocks, climbing.
        Headless tests `youngClimbsOutOfACrater` (from the bottom of a pit narrower than its wings under a lip of rock,
        out in about 8-11 s of game time; before, still there after 20) and `youngGetsOverAVolcano` (over a cone 49 high
        as steep as a volcano's flank).
      - **Its death on the ground** (the user's first fight: dying in the air it "seems to be falling from the floor ...
        glitches when they die"; over the steep volcano half of it sank into the rock): its death animation screams with
        its body at flying height, then drops it onto the floor (1.9 s in, the young's 1.15 s: `Kind.deathFall`); it
        glides down to the flattest ground within 30 blocks (the young 20) where its body fits (`restingSpot`: its feet
        on the highest ground under it, lava counting as uneven) and gets there as its body falls; further than it can
        glide in that time, it glides first (at most 1.1 blocks a tick) and starts dying on the way; dying on the ground
        it starts lower by its death's first pose's lift (`Kind.standLift`) so it rears up as it screams rather than
        jumping up. Screens follow the server (no falling on the client). **Never up** (the user, October 30: "why does
        it fly up sometimes when I deal the final blow ... then its body falls apart mid-air": the flattest ground near
        was sometimes up a ledge or a hill, and its pieces, flung out past the ledge, rested in the air at its height): it
        never lies higher than the top of the ground under its body where it died (`DEATH_MAX_RISE` 1), and for the
        adult the ground where its pieces land counts too: how far it drops away under the body 22 blocks out (its wing tips land about that far)
        (`DEATH_BREAK_REACH`, each block half a block of uneven ground, `DEATH_BREAK_DROP_COST`). **Never through a
        floor** (the user, October 31: it "did the fall through the bedrock thing again"): dying on the ground its body
        is first sunk by `standLift`, and its resting place was worked out from there, under a 1-block floor (the bedrock
        arena's over uneven land): it found the ground below and sank to it; now the resting place is worked out from
        where it really is, before it's sunk (`planFall`).
      - **Its boss bar never sticks**: every second each bar leaves the screens of players who've gone further than 110
        blocks, to another dimension or logged out, and all of them when its boss isn't being looked after (its land
        not ticking: the user saw "The Sky That Burns" stuck on their screen far from any; `EmberBoss.sweepBars`), and
        when it goes out of a player's sight.
      - **Quicker to act** (the adult; the user, November 2: "the boss takes its time to make decisions a little too much,
        it should be a slight bit faster, not as fast as the younger version"): its pause between moves 18 ticks (30
        before), its cooldowns 0.8 of their length (the young: 4 ticks, 0.4).
      - **Half health (the adult)**: no new look or animation (the user): 20% faster, cooldowns and pauses 30% shorter,
        a third tornado, and its volcano erupts every 6 s, raining 3 lava bombs (the Colossus's `LavaBlob`, temporary
        lava pools) round the players near its nest.
      - **The young** (2.5 times as fast as the adult: the user's pick; almost no rest, cooldowns 0.4 times, its own
        dash 5 straight through you; same damage per hit; its leash 130 blocks from its nest, so it reaches whoever beat
        the adult: the user, "the young one should be coming over to attack me ... make the younger one's battle range
        longer"; it was 40): when the adult breaks apart in its death (4.2 s in) its egg bursts open (design **E3E,
        hatched**, broken apart: a low jagged bowl, the egg's bottom third, full of lava, its inside all lava (no black
        showing between its rings), four big pieces of its shell still standing on the bowl's rim splayed out like opened
        petals, glowing inside, four more fallen round its foot (some glowing side up), and shards, all within the
        nest's ring of bones (the user's second fight: "the egg should break apart and its remains should remain, not just
        the entire bottom half of the egg", "the lava inside is lazy ... the sides should show [lava], not any of the
        black"; `e03_emberegg.py` `_hatched`); it was E3D, the showcase's cut-open egg with the young still curled up
        inside: the user, "the youngest is still in the egg when he broke out") and the young bursts out and goes straight for the player who beat the adult (else the nearest);
        from a spawn egg it hovers over its spawn spot. Its death hardens it into an obsidian statue that stands 2
        minutes.
      - **"Wings Clipped"** (`dross:wings_clipped`, the user's name, Quest's JSON; the user: only for killing the young):
        to the player credited with the young's death and every player within 64 blocks, never for `/kill`; 50 XP each
        boss. Its trophy: design 1 (`EmberTrophies.reward`).
      - **Its boss bar: the Winged Volcano** [the user's pick, October 29] (drawn by `boss/client/DrossBossBars` from
        `textures/gui/emberdactyl_bar.png` and the generated `boss/client/EmberdactylBarArt`: `ADULT`, `YOUNG`;
        `tools/fire/bossbars.py` with `emberbars.py`, reusing the Huntsman's `barkit.py`): of ten designs (each in the
        adult's look and the young's hotter one) the user asked for "the wings of 2 with the volcano of 3 ... the boss
        bar for each": design 3's volcano in the middle of the bar, design 2's burning wings (glowing scalloped edges,
        falling embers) at its ends, on design 2's obsidian rails; the young's magma crust and lava veins, its volcano
        erupting. The other designs (1 Half-Moon Crest, 4 Obsidian Bill, 5 Ember Egg, 6 Ember Gaze, 7 Blade Horns, 8
        Molten Crust, 9 Talon Grip, 10 Firestorm, and 2 and 3 on their own), their pages and buttons were removed.
        **`/dross showcase bossbars emberdactyl`** (`boss/fire/EmberdactylBarShowcase`): the adult's bar over the young's
        for a minute, draining and filling. Preview `boss-previews/cinder_wastes/emberdactyl/bossbars/bars.png`
        (`index.html`). Headless test `boss/fire/EmberdactylBarShowcaseGameTest`.
      - **Its trophies** [the user's picks, October 29] (`dross:emberdactyl_trophy`, `boss/emberdactyl/trophy/`: block
        with a `design` state, block entity, item, `client/` renderers and particles, the generated
        `EmberTrophyModels`; the API `EmberdactylTrophies`; made by `tools/fire/trophies.py` from the game's own adult
        and young models and animations, the volcano, lava pool, rock spire and eggs built in Python): of fifteen
        candidates (previews kept in `boss-previews/cinder_wastes/emberdactyl/trophies/candidates/`, redrawn with
        `trophies.py --candidates`) the user picked 11, 12, 15, 7 and 4, the game's five in the order of its fight:
        **1 Guardian of the Nest** (over its crater and egg; light 7, the others 5), **2 Into the Fire** (its dive),
        **3 Obsidian Beak** (its snap), **4 Reborn** (the young bursting from its egg), **5 Twin Screech** (the two
        together). Right-click cycles 1 > 2 > 3 > 4 > 5 > 1 like the others; embers off its wing tips, smoke and lava pops
        from the crater or the burst egg. **`/dross showcase trophies emberdactyl`** (`command/TrophyShowcase`): the five
        in a row on pedestals with signs, like the other bosses'. Beating the young gives each victor No. 1
        (`EmberTrophies.DROP_DESIGN`, the shared `TrophyRewards`). Previews
        `boss-previews/cinder_wastes/emberdactyl/trophies/` (`trophies.png`, `index.html`).
      - **Less lava on the adult** [built October 31, 2026, not yet looked at in-game] (the user: "I am considering less
        lava spots on the adult version on the body; the wings are fine, but on the body and horns less lava; give me a
        showcase with those versions"): three looks of the adult beside E1A on the same model, skeleton and animations,
        their wings exactly E1A's, with fewer of its lava veins on its hide, belly, bills, brows, horns and half moon
        (`BODY_LAVA` in `tools/fire/firekit/emberdactyl.py`; `fmats.obsidian`'s `vein_keep` drops pieces of the veins
        at random, so those left look as before): **E1B less lava** (half the spots, the half moon's rim bright),
        **E1C a little lava** (a quarter, the rim half cooled over), **E1D almost no lava** (a few glowing cracks, the
        rim cooled to a glint). Of its body's texels 8.0% glow on E1A, 4.9% on E1B, 3.1% on E1C, 1.2% on E1D (its
        wings 4.8% on all four). They stand side by side in `/dross showcase boss_designs emberdactyl` (E1A on the
        left, then B, C, D, then the young and the eggs; `ONE_ROW`), playing every animation; the fight still wears
        E1A. Side by side: `boss-previews/cinder_wastes/emberdactyl/lava_looks/lava_looks.png`
        (`tools/fire/lava_looks.py`). Adding them renumbered the designs after E1A (E2A 65, the eggs 66-70, the Cinder
        Wastes' mobs 71-79).
      - **Purple looks of E1C** [built November 2, 2026, not yet looked at in-game] (the user: "I like E1C. Maybe can
        you give me variations of the bird but with the beak and the horns with purple, and tail, just a variation of
        what we have here"): four looks of E1C on the same model, skeleton and animations, its body, wings and lava as
        E1C's, its bill and jaw, half moon, blade horns and tail (and the spike at its end) purple, the violet of its egg
        and its spawn egg A11 (those parts have materials of their own, `PURPLE_PARTS`; `PURPLE` in
        `tools/fire/firekit/emberdactyl.py`): **E1C1 glossy violet** (glossy violet obsidian all over them, no lava),
        **E1C2 violet fade** (deep purple at their tips fading to E1C's near-black at their roots, its few lava veins
        kept), **E1C3 violet and lava** (violet obsidian with lava veins glowing through it, as many as E1A has there),
        **E1C4 violet tips** (only their ends purple: the last third of each horn, the front of the bill and jaw, the
        top of the half moon under its rim, the tail's end and spike, glowing faintly with crying obsidian's sparks).
        They stand after E1D in the gallery's front row, playing every animation (chat: `No. E1 Emberdactyl: [A] [B]
        [C] [D] [C1] [C2] [C3] [C4]`); the fight still wears E1A. Side by side:
        `boss-previews/cinder_wastes/emberdactyl/purple_looks/purple_looks.png` (`tools/fire/lava_looks.py`). They
        renumbered the designs after them again (E2A 69, the eggs 70-74, the Cinder Wastes' mobs 75-83), so the
        Emberdactyl's egg now saves whether it has hatched (`EmberEgg`), not only its design's number (an egg saved
        before loads as E3B). The gallery is about 340 blocks wide now (about 190 before).
      - **The user's pick: E1C3** (November 3, 2026: "E1 C3 is the best"): **the Emberdactyl wears E1C3's look, as E1A**
        (`firedesigns/e01_emberdactyl.py`: its one look, lava "little", purple "veins"; the way round 2's pick became
        E1A): a little lava on its body, its bill and jaw, half moon, horns and tail violet obsidian with lava veins
        glowing through them, its wings as before. So the fight, the volcano's hovering adult, the gallery and every
        tool that reads the adult's model (`trophies.py`, `hitboxes.py`) use it unchanged as E1A. Round 4's eight looks
        (E1A round 3's, E1B-E1D, E1C1-E1C4) are archived: `firedesigns/emberdactyl_round4/` (their list and
        `lava_looks.py`), previews `boss-previews/cinder_wastes/emberdactyl/round4/`; their textures gone from the mod
        (about 3 MB). The designs renumbered once more: E1A 61, E2A 62, the eggs 63-67, the Cinder Wastes' mobs 68-76.
      - **Round 5 of its colours** [built November 5, 2026; the user picked E1B the same day] (the user, after playing 0.3.0:
        "its beak and horns are way too purple compared to the body, it should be the same shade; too many lava spots on
        its beak and horns, and a little too much on the body; keep the wings as is, and remove some of the spots from the
        tail"): three looks beside E1A (the one in the game) in its gallery's front row, each with a few less lava on its
        body (`BODY_LAVA` "fewer": 0.18 of round 3's veins, E1A 0.25), a fifth of E1A's own veins on its bill, jaw, half
        moon and horns and two fifths on its tail (`CUT_KEEP`), its wings as E1A's: **E1B body's shade** (its bill, horns
        and tail its body's own purple-black obsidian), **E1C hint of violet** (a third of the way to the violet),
        **E1D violet tips** (the body's obsidian fading to a soft violet at their tips) (`firekit/emberdactyl.py` PURPLE
        "body", "hint", "dusk"). **The user's pick: E1B** (November 5, after looking in-game: "e1b is the best"): the
        Emberdactyl wears E1B's look, as E1A (`firedesigns/e01_emberdactyl.py`: its one look, lava "fewer", purple
        "body"), so the fight, the volcano's hovering adult, the gallery, its trophies and every tool that reads the
        adult's model use it. Round 5's four looks (E1A round 4's pick, E1B-E1D) are archived:
        `firedesigns/emberdactyl_round5/`, previews `boss-previews/cinder_wastes/emberdactyl/round5/`. The designs
        renumbered back: E1A 61, E2A 62, the eggs 63-67, the Cinder Wastes' mobs 68-76.
      - **Hitboxes that follow its animations** [built November 5, 2026, tested in-game by the user November 6] (the user, after
        playing 0.3.0: "make more specific boxes around them, not just 1 giant box ... the Emberdactyl, its body and
        wings as it swings"; `tools/fire/hitboxes.py`, `boss/fire/FireHitboxes`, `boss/fire/ShapedPart`): its pieces,
        each a hitbox of its own, the box round each piece every 0.1 s of every animation but its death, read from the
        game's own model and animation files (`assets/dross/hitboxes/<model>.bin`, both sides): the adult's bill (in two),
        skull, each horn (two each), neck (two), body, tail (two), each leg, and each wing by arm, forearm, hand and
        fingertip (two each but the arm): 28; the young's head (three) and jaw (two) in place of its bill, skull and
        horns: 26. Hitting any hurts it; its own box can't be hit (like the Ender Dragon's) and is only as wide as its
        feet stand (`EmberTuning.ADULT_STAND_WIDTH` 3.5, `YOUNG_STAND_WIDTH` 2.4; it was 5 and 3.5). **They're also what
        blocks stop**, as it's posed now (until then `EmberShapes`, made by `shapes.py`: boxes covering each part's whole
        sweep through an animation, much bigger than the bird at any moment: near any hill or tree they stopped it,
        refused its turns and steered it away, "so clunky", and stood it on treetops); coming down, only its body and legs
        stop it, never its wings, neck, head or tail. **On the ground it settles** (`SETTLE_FALL` 0.5 a tick) until its
        body or legs rest on something, and its **dive lands on real ground**: the nearest spot to its target, out to 6
        blocks (`LAND_SEARCH`), where its feet stand on the ground, not a log or leaves, and its body fits (the user: by a
        dead tree it lay "perched in the middle of the air", pecking from there). **It stands on its legs and both wrists**
        (the user, the same day, after a fight on its volcano: "he stands up on one arm instead of his legs being his
        main [support]": on the slope it sat with one wrist in the hillside, its legs over lower ground; only its middle
        decided its height): its dive lands at the nearest of those spots, out to 6 blocks, where, facing its way in or up
        to 90 degrees either side of it (`LAND_TURNS`, `LAND_TURN_STEP`), the ground under each of its feet and wrists
        (its legs' and wings' pieces that touch the ground as it perches, `CONTACT_HEIGHT`; never its tail's tip, 4.5
        blocks behind its feet, which no slope would suit) is at most a block under them or half a block
        over them (`GROUND_FIT`), turning to face that way as it comes down (else the spot where they come nearest the
        ground; on a hillside it faces up or down the slope); lying there it never turns to a facing that stands it
        worse (`EmberBoss.groundMiss`, in `canTurn`). Its dive stopped short of its spot (the hillside in the way) lands
        at the nearest spot round there it can get to that suits it the same way, settling onto the ground from the
        moment it crashes (it hung a block up until its dive was over). The Rage Wand's aim counts its pieces.
        Headless tests `EmberFightGameTest.diveLandsBesideATree` (its wingtips beat up and down; diving at a cow beside a
        dead tree it lies on the floor, not the logs) and `diveLandsWellOnAHillside` (it climbs about 10 blocks first;
        coming in side-on to a slope rising a block every two, it lies with its feet and wrists on the ground).
      - **Commands** (`EmberCommands`, World site wires them): `/dross boss summon emberdactyl` (30 blocks ahead, alone,
        its home there), `/dross boss summon emberyoung`, `/dross boss arena emberdactyl` (its volcano built on the land
        in front of you, all at once, its egg and the adult perched; a few seconds' freeze), and a button in the bedrock
        arena. Spawn eggs (`dross:emberdactyl_spawn_egg`, `emberyoung_spawn_egg`; the user: the adult's lies alone, no egg,
        no young after; the young has its own), drawn by `tools/eggs/eggs.py` in options for the user to pick. Round 1
        (A1-A5, Y1-Y5: pictures on the egg; archived in `spawn_eggs/round1/`): the user, "none of these boss egg ideas
        are good, maybe try to incorporate the wings outside". **Round 2, wings out** (`WINGS_OUT` in `eggs.py`: only
        these may reach past vanilla's egg shape; their wings must on both sides): A6 wings spread, A7 wings raised in a
        V, A8 wrapped in its wings, A9 wings of fire, A10 half-moon crest (a glossy violet obsidian egg, black wings with
        ember edges); Y6 molten wings, Y7 bursting out, Y8 molten egg, Y9 wrapped in its wings, Y10 shell cap (the young
        peeking out under its shell). Sheets `boss-previews/cinder_wastes/emberdactyl/spawn_eggs/options.png`,
        `young_options.png`, each alone in `spawn_eggs/textures/`. The user (their second fight): "the wings are cool,
        the A7 one, now I want the bird features, and Y8 for young, but again I want bird features". **Round 3**
        (round 2 archived in `spawn_eggs/round2/`): A11 perched head (A7's raised wings, its head in profile on top of the
        egg: the long bill with its half moon along it, its blade horns, an ember-slit eye), A12 screech (its bill
        gaping, the throat glowing), A13 breaking out (its head and bill bursting out of the egg's top); Y11 molten face
        (Y8's molten egg and crust wings, its face: round amber eyes, a small beak, little horns and half moon), Y12 head
        in profile, Y13 popping out. **The user's picks** (October 30: "A11 and Y12 are good"): **A11** for the adult,
        **Y12** (the young's head in profile on its molten egg) for the young.
      - Headless test `boss/emberdactyl/EmberFightGameTest` (it wakes for a player near and shows its bar, a wing blow
        hurts it, enraged at half; a tornado burns a cow and throws it up; the adult beaten 10 blocks up beside its egg:
        it comes down and lies on the floor, the egg hatches into the empty E3E and the young comes out going for the
        player who beat it; the young beaten: "Wings Clipped"; `buffetThrowsAndBeakPecksFive`: from 18 up its buffet
        swoops down and throws a cow that can't be hurt, its beak pecks an iron golem five times; and
        `grabNeverCarriesYouIntoTheGround`: beside a stone pillar it grabs a cow, carries it in open air and lets go of
        it 20 blocks up).
    - **The Cinder Wastes' mobs** (the user's picks of the servant candidates, as regular mobs that will spawn there;
      only their looks for now: `firedesigns/m01_pallbearer.py`, `m02_hermit.py`; previews
      `boss-previews/cinder_wastes/mobs/`): **M1A the Pallbearer** (11A as the user picked it, at his full 8.7 blocks:
      the user, "the pall bearer stay full size") and **the Cinder Hermit in eight shells** (the user: "make 10 different
      shells for the hermit crab"; then, October 27, of M2H and M2G: "pretty lazy, remove it, no need to add a
      replacement"): M2A bronze bell, M2B iron brazier, M2C horned skull, M2D funerary urn, M2E magma conch, M2F crystal
      geode, M2I giant lantern, M2J colossus shard (the letters kept as the user saw them; the knight's helm and the
      charred stump are gone). **Their fire moves** (the user, October 27: "make his fire animated on his coffin", "make
      the fire animated again for M2B"): a moving design's flames are painted again at 8 moments of their loop
      (`fmats.FLAME_TIME`, `FLAME_FRAMES`: the flames' tongues rise 12 units a loop and the last frame runs straight on
      into the first), `<model>_fire<k>.png` and `_glow`, and the game shows the frames in turn, 2 ticks each, every
      model a little out of step (`FireAnims.FIRE`, `client/FireCandidateModel`): the Pallbearer's burning coffin and
      the brazier's fire. **The Pallbearer's censers** (the user: "the bell for the pallbearer goes through the coffin")
      hang from short iron arms out of the coffin's head-end corners, 18 units out from its middle (`f11_pallbearer`
      `CENSER_OUT`, `CENSER_CHAIN` 20), clear of its widest part, swinging mostly to and fro (`CENSER_SIDEWAYS` 0.18);
      the clipping check now holds them off the coffin, his body, arms and head (they used to hang from inside its
      sides).
      **Their animations** [built October 27, overnight] (the user: "make animations and stuff for the other mobs, the 2
      mobs we decided on, and showcases for all of that"; `firemobs/pallbearer.py`, `hermit.py`, legs planted with the
      IK): the Pallbearer's **idle** (bowed under the coffin, the censers swinging), **walk** (a slow funeral march),
      **swipe** (a backhand), **slam** (the coffin heaved up and its weight brought down), **roar**, **death** (to his
      knees, slumped); the Cinder Hermit's (one model per shell, the crab the same in all) **idle**, **walk**, **snap**
      (the magma claw raised and slammed shut), **pinch** (two nips of the small claw), **hide** (folded up, all the way
      into its shell, the shell settling), **peek** (antennae and eyes first; it stays peeking), **come_out**, **death**. **Its hide and peek
      fitted to each shell** (the user, October 27: "the sides of the hide animation have to be fixed, where the entire
      crab hides; peek as well, for each one": its legs and claws showed out of the shells' sides): it folds its legs
      back along its body and its claws in before its face (the tightest folds found by a search, `LEG_TUCK`,
      `BIG_TUCK`, `SMALL_TUCK`), curls up a little smaller and backs straight in through the shell's mouth, which
      settles onto the ground; how far it backs in, how high and how much it curls up are worked out for each shell
      (`HIDE` in `firemobs/hermit.py`, by `tools/fire/hermit_fit.py`: once in, nothing of it shows from any side, a ray
      from every part of it every way but down meeting the shell, and nothing of it is behind the mouth but in line
      with it); each model has its own animation file (`firemob/<model>.animation.json`, `FireAnims.Mob.perModel`).
      Its peek: it comes back to the mouth with its eyes leaning out on their stalks, its antennae and eyes showing
      first. Previews
      `boss-previews/cinder_wastes/mobs/animations/`. **Their sounds**: the Pallbearer's groans, funeral drum, rattling
      roar, swing, slam, hurt, death, steps; the hermit's clicks, its bronze bell's clang, the claw's snap, hiding, hurt,
      death, steps (`entity.pallbearer.*`, `entity.hermit.*`; **`/dross showcase mob_sounds cinder_wastes`**).
      **Round 5: the user's look in-game** [built October 27, not yet looked at in-game] (their notes the same day):
      - **The Pallbearer's fire comes out of the coffin** ("his fire sits weirdly ... make it come out of the coffin
        rather than sit on air or on the surface of the coffin"): its lid split in two along a glowing crack
        (`f11_pallbearer.LID_CRACK`) with flames licking up out of it, and its head end burnt through, the fire pouring
        out of the hole; no flames standing on the lid any more. The black sash's tail no longer reaches his thigh ("the
        black thing in his leg clips weirdly"). **The swipe swings his whole arm from the shoulder** ("make him swipe his
        arm, not his elbow"): raised out to his side, swept across in a backhand with his body twisting into it
        (`SWIPE_*` in `firemobs/pallbearer.py`). No clipping in any of his animations now (his legs against his torso
        newly checked; the roar's arms held further back, the slam's skull bowed less).
      - **His roar and death, three versions each to pick from** ("his roar sounds generic and weird, give me a deeper
        skeleton-esque evil roar ... an evil Halloween-esque death sound with his bells playing"; their answer: "give me
        options"): roar 1 the crypt roar (the jaw creaks open, a deep hollow roar with a ghost a tritone over it), 2 the
        death rattle (a gargling growl rising to a howl, teeth chattering, a hiss), 3 the demon choir (three hollow
        voices out of tune, a whisper, the jaw creaking shut); death 1 the falling wail (a ghostly wail sinking away,
        his censers clanging, the last toll), 2 the bells' dirge (three tolls each a quarter-tone flatter over a deep
        moan), 3 the dying laugh (an evil cackle slowing and sinking, the collapse, the last toll); the showcase plays
        1 until the user picks (`pick` in `tools/fire/sounds.py`; each version also its own event `<event>.v<n>`, with
        a numbered button in `/dross showcase mob_sounds cinder_wastes`).
      - **The bell (M2A) is a real bell** ("that doesn't look like a bell, change that up"; "this body doesn't fit
        right"; "you can see the bell hermit crab while hiding"): a round bronze church bell, 12 boxes round
        (`m02_hermit.bell`, `BELL_*`), its thick lip, flare, long waist and shoulder rounding into a domed crown with
        its canon and hanging loop, two raised bands, the glowing crack; lying on its side tilted 14 degrees so it rests
        on its lip and its shoulder; its mouth behind the crab's hips, so its legs come out of the mouth instead of
        through the bell's sides; the dark inside fills its round mouth (level strips, `_mouth_strips`, their corners
        hidden in the lip). The crab curls up to half its size to hide in it (`HIDE["bell"]`).
      - **The lantern's glass is sooty** ("it's weird seeing his body ... through his shell while he hides"): smoked,
        soot-black glass you can't see through, the flame glinting only through its cracks (`SOOT_GLASS`); and
        `hermit_fit.py` now counts any shell material painted see-through (glass, the geode's crystals) as see-through,
        so no shell can hide the crab behind clear glass.
      - **The horned skull (M2C) has teeth** ("add more personality, like teeth to the skull"): fangs hanging from its
        upper jaw round the crab's door (the long ones at its corners), broken stumps below, brow ridges over its
        sockets and a glowing crack across its crown, all clear of the crab.
      - **Peek and come out are two animations** ("make their eyes come out, look around, then make a separate come-out
        animation"): **peek** (3.2 s) from hiding: up to the mouth, its antennae and eyes out first, looking one way and
        the other, a twitch, and it stays there peeking; **come_out** (1.2 s) from there: it climbs out, its shell lifted
        back up, and unfolds (the "Cinder Hermit climbs out" sound). Both fitted to each shell like the hide.
      **Round 6: the user's look at round 5** [built October 28, not yet looked at in-game]:
      - **Why the Pallbearer couldn't let go** (the user: "explain why the pallbearer can't let go of one hand to
        sweep; he doesn't sweep with his whole arm still"): his arms are built bent double, the forearm folded back up
        so the fist grips its strap at his chest (about 43 degrees between upper arm and forearm), and the swipe only
        ever unbent the elbow back to that, so the folded arm swung with its fist still at his chest. Now the elbow
        opens (`SWIPE_KEYS`: forearm turns that straighten it, and shoulder turns solved for where the straight arm
        points, from the model's own pose matrices): his fist leaves the strap, his arm comes up across his chest, then
        sweeps out straight and wide to his right (the blow), following through behind him. **The roar** flings both
        arms open, out and up (`ROAR_ARM`, `ROAR_FORE`; "his arms go inside his body when he roars": the old pose swung
        the folded arms back into his ribs, and the clipping check never held his arms off his body). The check now
        holds his arms off his torso and the coffin too (`CLIP_PAIRS`): no clipping in any of his animations.
      - **The hermit's antennae** ("the mustache goes through his big claw"): on bones of their own (`antenna_l`,
        `antenna_r`), rising up and out over its claws (`f13_hermit.ANTENNA_PATH`), checked against both claws and its
        eyes; laid back over its head and curled in as it folds up (`ANTENNAE_IN`).
      - **Its peek shows only its eyes** ("for the peek I just want to see his eyes, not his claw and stuff"):
        it stays folded in its hiding place and only its eyes slide forward on their stalks, out of the shell's mouth
        (`PEEK_EYES`, `PEEK_RISE`; HIDE's P is now how far they slide), so its claws, antennae, legs and body never
        show (`hermit_fit.py` checks them all hidden, `PEEK_HIDDEN`); come_out slides them back first. (Swinging its
        claws back out of the way was tried: the crab had to shrink to a quarter of its size to fit.)
      - **The skull's maw** ("the grey box in the middle of the skull's entrance"; the dark looking out of place): its
        old muzzle stuck out through the dark from behind, a grey bar across the mouth; now an open maw: the upper jaw
        jutting over it with the fangs, the lower jaw's edge under it, cheekbones either side (behind the crab's legs)
        and the dark of its throat set back between them.
      - **The urn's mouth** ("the black thing for the funerary urn" looked out of place: a square sticking out under
        its narrow neck, which was above the crab): the urn lies fully on its side, its wide round neck and flared lip
        at the crab's height (`URN_*`, built round like the bell), the dark filling its round mouth, a painted band.
      - **Sounds**: the adult's screech is always version 1 (the user: "1 is the best easily"); its death cries in the
        same deep voice (`DEEP`; "make sure his death pitch is as deep" as it); its rattle 2 deeper; **the young's
        screech: a squawk, the very same squawk again, then the long scream** (round 4's screech 2 with its bark twice,
        `ed_screech(barks=2)`; the user: "the first squawk repeated twice, so it's squawk, squawk, then main scream").
      - **The Emberdactyl's deaths** ("make his wing lay down on the ground when he dies"; "his neck can not support
        this, dead lol, basic physics"; "if he breaks then this stuff should be flying in the air"; the crumble
        "sucks": the user chose to have it remade): dead means limp, worked out once from the model (`dead_pose` in
        `firemobs/emberdactyl.py`): on its belly, its legs out behind, each wing laid flat on the ground, its neck
        sloping down until its head rests on the ground (its turn searched so the horns lie as low as they can), its
        tail down, everything resting just off the floor; the fall turns each bone the short way into it (adult and
        young). **death_break** (6.6 s): at 4.2 s its wings' fingers and tips break off and are thrown up about 4
        blocks, rolling over and landing flat further out, and its 8 crust chunks burst up about 4.5 blocks on
        ballistic arcs, tumbling, each landing on clear ground. **death_crumble**, remade (8.9 s): the cracks spread,
        each wing crumbles from its tip inward (tip, finger, hand, forearm, one every 0.35 s), its head caves in, then
        its neck, its body sinks into a growing mound as its crust sloughs off and piles round it, ending as a low heap
        of rubble as the cracks cool (`FireDeathLook`'s keys to match). No clipping, nothing under the floor.
      - **The boss bars' names** (the user's pick of eight pairs, with a colon): **"Emberdactyl: The Sky That Burns"**
        for the adult and **"Emberdactyl: The Ember That Remains"** for the young (lang keys
        `boss.dross.emberdactyl.bar.adult`, `.young`, for its fight).
      **Round 7: the user's look at round 6** [built October 28, not yet looked at in-game]:
      - **The Emberdactyl's death: the break** (the user: "I prefer the break one ... stick to this one"; the plain death
        and the crumble are gone, and the crumble's sound): its `death` (6.9 s) is the break; at 4.2 s its bill, jaw,
        both blade horns and the half moon break off its head too (bones `bill`, `horn_l`, `horn_r`, `crest`, adult only)
        and fly up about 6 blocks, tumbling, with its wings' pieces and then its 8 crust chunks; **nothing floats**
        ("make sure those chunks don't float"): every piece comes to rest lying flat with its lowest point on the ground
        (0.05 units off it, `REST_GAP`), checked on every build (`rest_check`), and the skull drops onto the ground once
        its bill and jaw are gone. Its sound cues: the scream, then the stone breaking at the break. **Then (October
        30) the rest of its body too** (the user: "the left-over parts of his body should fall apart as well"): just
        after the head's pieces each wing's arm (with its forearm, hand and membranes, straightening out as it tumbles to
        land as one flat piece, face up, its thumb claw standing), the neck with the skull, each leg (thigh, shin and
        foot) and the tail are thrown off on 3-block arcs over 1 s (`BODY_TOSS`), then the crust chunks; only the torso
        stays where it lay; everything has landed by about 5.6 s, lying flat on bare ground clear of the other pieces
        (`place`, `clear_flight`: nothing comes within a unit of the ground in flight), the furthest (the wing tips)
        about 23 blocks out; the death is still 6.9 s. (The pieces are posed in levels, the body's first, then those
        thrown off a carried bone, so each follows its parent's real place.)
      - **The Pallbearer's sounds, the user's picks**: **roar 3, the demon choir**; **death 3, the dying laugh**, now with
        his censer bells jangling through the laugh and, after the collapse and the toll, the bells withering away
        (five rings, each fainter, slower and a little flatter) and a slow creak as the last one dies ("include the bells
        with that, and the creaking at the end as the bells wither away"); then (November 3: "less bells on the
        Pallbearer death so his screech ends when he poofs off") fewer bells (4 jangling with the laugh, 3 at the fall,
        2 withering), a shorter toll and echo and a shorter creak, all of it over as he goes in his puff of smoke: 4.6 s
        (his 3.6 s death and the second he lies there; 8 s and more before), faded out over its last 0.7 s
        (`tools/fire/sounds.py`, `PB_POOF`); **his footsteps much louder** ("make his foot,
        like his walking, much louder": full volume, a firmer thump, a bony knock and crunching ash, its peaks squeezed
        so the whole step comes up loud).
      - **The hermit's peek: its eyes really out, apart** ("the peek needs to be out more, like he is physically
        looking outside, with his eyes and the part that connects to his body"; "separate the eyes, not together"): its
        eyes slide forward on their stalks until the stalks are out too, their roots still inside the shell's dark
        (`hermit_fit.py`: the furthest slide that keeps the stalks' feet hidden), each eye a little out to its own side
        (`PEEK_SPREAD`), the stalks splayed apart (the splay used to lean them together: its sign was wrong).
      - **The skull's peek through its eye holes** ("make a custom one where he looks through the eye holes instead of
        the centre"): its eyes come up inside the skull and peer out of its two sockets (`HIDE["skull"]["E"]`, aimed by
        `hermit_fit.py` at the sockets' fronts; they turn only a little in them); its upper jaw lowered under the sockets
        so they show, its inner fangs shorter.
      - **Round mouths that fit the shells** (the geode's "black basalt bar thing" and the black boxes that "end
        outside what a natural shell would look like", the shard's and "the iron brazier's"): each a round rim set into
        the shell's front (`m02_hermit.round_mouth`: BELL_SIDES boxes round, sunk into the shell behind and standing a
        little out in front) with the dark filling it: the brazier's of iron (its struts turned so none crosses it), the
        geode's of its basalt rind, ringed with amber crystals, the shard's of obsidian.
      **Round 8: the user's look at round 7** [built October 28, not yet looked at in-game] ("besides that everything
      else is good"):
      - **The snap clear of its antennae** ("his snaps still go through his tentacles"): as the claw rises its antennae
        sweep back and out (`SNAP_ANTENNAE`) and come forward again after the blow; dying they flop out to its sides
        (`DEATH_ANTENNAE`: they drooped into its big claw). The clipping check now tries every pair both ways
        (`CLIP_PAIRS`): a thin antenna's few points can sit right inside a claw whose points never land in it, which is
        how the snap slipped past it.
      - **The peek: its eyes pop out through the mouth, never through the top of the shell, and look left and right**
        ("I need the eyes to pop out in a way where they don't clip through the top of the shell ... not just to peep
        out but also look left and right"): like a real hermit crab's, its big claw is the shell's door: it drops a
        little (`D`, `D2`; the folded crab may sink `Y`), its eyes rise over it while still folded back (`H`), point
        out ahead, drawn in small (`PEEK_AIM_SCALE`), slide out through the mouth (`P`; the skull's to its eye holes,
        `E`), pop up to their full size past the rim (`R`, `O`, splayed apart), then look one way, the other and back
        (4.1 s): both stalks swing to that side (`LX`) and turn (`LK`), standing up and turning about the point where
        they leave the mouth (`F`), so they never sweep into its rim; come_out (2.45 s) takes them back in the same way,
        the claw closes, and it climbs out. Each shell's settings are searched by `tools/fire/hermit_fit.py` (`HIDE`
        in `firemobs/hermit.py`) under new rules: its eyes never seen outside the shell's openings (through its top or
        sides), never into its rim in front of the mouth's dark, never into its claws or antennae (both ways), the
        rest of it hidden, the stalks' roots inside (its eyes and claws may pass each other only deep in the shell,
        out of sight). `mobs.py` runs the same check on every build of a hermit (`hermit.model_check`). Before, its
        eyes lifted over the folded claw cut up to 5 units into the shell. As found: every shell's eyes out at the
        crab's full eye size, looking 30-40 degrees each way and swinging 4-10 units to the side (the bell, urn, conch
        and lantern the most); **the skull** (`hermit_fit.fit_skull`): its eyes slide straight to the middle of its
        eye holes and stop just in front of them, a little smaller (`O` 0.5) and pointing straight out, looking 30
        degrees and 3 units each way (the holes' dark and the bone round them overlap, so there its eyes may brush the
        edge by 1 unit, `SKULL_CLIP`).
      **In the world** [built October 31, 2026, not yet tested in-game] (the user's answers, October 31: both neutral;
      "don't make a different spawn egg for each hermit, just give equal chance for all to spawn"; Boss area,
      `boss/cinder/`, every number in `CinderMobTuning`): built on the fire models (`CinderMob extends FireCandidate`,
      now a `PathfinderMob` with a living-mob constructor; between moves it shows its walk at its real speed,
      `shownAnimation`, or its idle; its moves synced with their sound cues). **Neutral**: they never start a fight;
      hurt, they fight back, their anger running out after 20-40 s even mid-chase, giving up 24 blocks from where the
      chase began (`CHASE_LEASH`) and walking back; they despawn like monsters (never on Peaceful), fire, lava, magma
      and walls never hurt them (the user, November 2: magma blocks and fire hurt the Pallbearer and the hermit, their own
      damage rule having skipped Minecraft's one for a fire-immune mob; the golems were already immune); they die by their own death animation, lie 1 s, then a puff of smoke.
      - **The Pallbearer** (`dross:pallbearer`, M1A, 3.43 x 9.62): 60 health, armour 6, speed 0.2, 80% knockback
        resistance, 15 XP, drops 0-2 bones and charcoal. It roars when it takes on a new foe (Slowness II for 5 s on the
        players within 10 blocks), swipes (6, a wide arc out to 5 blocks, knocked away) and slams (the coffin lands 2.5
        blocks in front: 8 within 3.2 blocks, thrown up, a shockwave of ash and embers; 40% of the time, always with 2 or
        more foes near); its funeral drum beats as it walks. **Its walk** (the user, November 2: "he stutter steps
        instead of walking fully"): long strides of 2.5 blocks (40 units, was 26), 1.74 blocks a second (was 1.0, so it
        was played up to twice as fast to keep up with him: quick little steps), and its walk shows from 0.25 blocks a
        second and stays until it's been under 0.1 for 5 ticks (`MOVING`, `STILL`, `WALK_HOLD_TICKS`; one speed for both
        flickered it between its walk and its idle). **No stutter as its speed changes** (the user, November 3: it
        "stutters while walking"): GeckoLib plays an animation at a speed by multiplying the time since it started, so
        every change of speed (its walk is played as fast as it moves) jumped its legs to another moment of the stride;
        now its controller keeps the moment it's at and carries on from there at the new speed (`boss/SteadyController`,
        used by every mob whose walk follows its speed: the Pallbearer and the hermit, the Cinder Colossus and its golems,
        the Rat King, the Rimehorn, the moose, the Pond Skater, the Frostfolk), and the speed it's shown at
        eases towards its real one (`CinderMobTuning.WALK_SPEED_EASE`).
      - **The Cinder Hermit** (`dross:cinder_hermit`): one mob in one of its 8 shells (`CinderHermit.SHELLS`), each as
        likely, picked when it's made (natural, egg, `/summon`), saved by label (`{Shell:"M2C"}`) and synced; its hitboxes
        its pieces since November 5, 2026 (the user: "a box around each leg, then their giant claw, their shell"): its
        shell, body, eyes, big claw, small claw and four legs, each a hitbox following its animations (tucked into its
        shell when it hides; `boss/fire/FireHitboxes`, `ShapedPart`, made by `tools/fire/hitboxes.py`); its own box
        can't be hit and is only for standing and walking, 0.6 of its shell's width and at least 3 (`HERMIT_STAND_SHARE`,
        `HERMIT_STAND_MIN`; its shell's whole width stood it on a ledge's corner, floating). (Until then its hitbox was
        its shell's measured size, its claws a hitbox of their own in front.) Headless test
        `CinderMobsGameTest.hermitPiecesFollowIt`. 30 health, armour 8, speed 0.21, 5 XP, drops
        0-1 magma cream. It snaps (5, everything in its claw's arc) and pinches (two nips of 1.5); hurt, the hermits
        within 12 blocks come for whoever did it; **it hides every time it loses another quarter of its health** (at
        75%, 50% and 25% left: `HIDE_EVERY`, saved as `HideMark`; the user, November 2: "if it loses like 25% of its
        health, it goes in the shell to hide ... if it gets one-shot, it gets one-shot": a hit that kills it still kills
        it; until then a 30-70% chance whenever hurt): in its shell it takes **half** the damage (the user: "in its shell
        your hits do half the damage"; a fifth until then; the bell clangs) and can't be knocked back, after 2-3 s it peeks (its eyes
        out, looking left and right: always its whole look round since November 5, 2026; until then an angry one only
        glanced, and the user saw its eyes pop out and it come straight out) and comes out, striking at once if angry.
      - **Spawning** (`worldgen.py`, the Cinder Wastes' `SPAWN_OVERRIDES`; the user's shares by count: stone golems 45,
        lava golems 13, Cinder Hermits 27, Pallbearers 12, out of 97; November 2: the hermits 10% fewer, "it should be one
        Pallbearer or one hermit crab, not both" side by side, and both more spread out): weights 45, 13, 27, 12, every
        group of one, all four on the golems' spawn cost, so the wastes hold about as many mobs as before; any light.
        November 5 (the user: about 10% fewer hermits, "no replacement"): the hermits' weight 24 and the crowding budget
        0.12 -> 0.1163 (94 / 97 of it), so the golems and Pallbearers keep their numbers and there are just fewer hermits. A
        Pallbearer needs 10 blocks of open air over the 3 x 3 round it and never comes within 96 blocks of another (64
        until November 2); never more than 3 hermits within 48 (4) (`CinderMobs`). Natural spawning only makes room for a small box; each then settles where its whole body
        fits (up to 3 blocks over or 1.5 up, `CinderMob.settle`) or its natural spawn is called off (`CinderMobEvents`).
        Measured on real Cinder Wastes ground: 97% of the stone golems' picks fit, 45% of the Pallbearers', 36% of the
        hermits', so in the world they come out below their shares (raise their weights, about hermit 55 and Pallbearer
        25, to get closer). **The hermit crab caves' own crabs** (below) come with the caves.
      - **Spawn eggs**: "Pallbearer Spawn Egg" and "Cinder Hermit Spawn Egg" (a random shell each use), after the
        Emberdactyl's in the spawn eggs group (`DrossColors.PALLBEARER_EGG_*`, `CINDER_HERMIT_EGG_*`). The showcase's
        frozen models (`dross:fire_candidate`) are as before.
      - **Headless tests** (`boss/cinder/CinderMobsGameTest`): their sizes, health, armour and XP; the shells each about
        as often over 1,600 made; the tuning's animation lengths match `FireAnims`; calm beside survival players, hurt
        they go for them (the other hermit too), the roar's Slowness, both hit their player, the leash; a shell kept
        through a save and set by `Shell`; hidden, a fifth of the damage and no knockback, then it peeks and comes out;
        the eggs; the Pallbearer's headroom and 64-block rules, the hermits' crowd; a hermit settling clear of a bump.
        `DrossSpawnsGameTest` checks the four shares and the spawn pass.
    - **The hermit crab caves** [round 2 built November 2, 2026, not yet looked at in-game] (the user, October 31: "a new
      structure called a hermit crab cave ... nothing huge, maybe 10 blocks or so deep"; 1-2 in every Cinder Wastes area).
      **Round 1** (October 31, archived: `tools/fire/cavedesigns/round1/`, `boss-previews/cinder_wastes/mobs/hermit_caves/
      round1/`): seven dens sunk into flat ground (1 Sinkhole Den, 2 Lava Tide Pools, 3 Shell Midden, 4 Collapsed Lava
      Tube, 5 Basalt Geode, 6 Bone Reef, 7 Steam Vent Burrows), 2-3 crabs each. **The user's look** (November 2: "I don't
      like the caves ... I like number 7 ... I expected it to be like in a hill ... we can have some underground ones ...
      a depth of like 3 ... some loot and stuff behind, some pots, pottery ... make sure it's not actual stairs you use
      ... there should only be 1 per cave"). **Round 2**: five dens in No. 7's style (burrows round a Cinder Vent on its
      mound of basalt and magma, since November 5, 2026 set flush into the floor in a ring of magma and basalt: the
      user saw the mound in the way of the hallway, middens of spare shells, lava burrows), each with **one crab spot** (a free box 7 wide, 6
      tall and 7 deep: the table's `crabs`, `HermitCaves.crabSpots`), **no stair or slab blocks** anywhere (the generator
      fails a design with one; slopes climb a full block at a time, never more), fire colours only:
      - **Dug into a hill** (`kind` hillside: the den carved into the land behind its way in, a lining 1-2 blocks thick,
        the template empty outside it so the real hill stays as it is; where the hill runs low a basalt outcrop fills in;
        nothing open to the sky): **H1 Hillside Burrows** (a rocky mouth into the slope, a round den round its vent mound,
        the crab's nest at the back, a lava burrow one side and a midden of urns the other), **H2 Long Gallery** (a mouth
        7 wide onto a long gallery dug along the hill, two pillars holding its roof, two vents, a pool of lava at one end,
        a midden at the other, the nest in a burrow back into the hill), **H3 Claw Burrows** (a narrow mouth 3 wide, a
        step down into a round den round its vent, three burrows fanned out behind it like a claw's fingers: lava, the
        nest deepest in, the midden).
      - **Shallow, underground** (`kind` underground, 37 x 37, on flat land: the floor about 3 blocks under the ground, the
        den's roof rising over the land as a low mound of ash, the crab being about 5 tall): **U1 Ash Mound Den** (a
        cutting sloping down a block every two into the den round its vent, a second vent smoking on the mound's top; off
        it the nest, a pool of lava and, behind a crawl 1 wide and 2 tall the crab can't follow, a loot room: a barrel, 4
        decorated pots, 2 suspicious gravel), **U2 Twin Hump Den** (two humps of ash: a cutting down to a vent chamber,
        the nest under the bigger hump, a pool of lava to the north and, through a crawl, a loot room of a barrel, 3 pots
        and 2 suspicious gravel).
      - **The user's pick** (November 3, 2026: "for the hermit cave I like 4, 5, and for 2 make it a little bigger and
        less loot and stuff on the right"): **the Long Gallery, the Ash Mound Den and the Twin Hump Den**, now Nos. 1-3
        (`cavedesigns/__init__.py`); the Hillside Burrows and the Claw Burrows archived (`cavedesigns/round2/`, previews
        `boss-previews/cinder_wastes/mobs/hermit_caves/round2/`, their templates gone). So every hillside cave is the
        Long Gallery. **The Long Gallery made bigger**: 33 blocks across (29 before), its gallery longer (its west and
        east chambers 10 from its middle, 8 before), its chambers a little wider (4.4-5.0 round, 3.8-4.2 before) and a
        block taller (6 over the floor), its nest bigger (5 round); its east end, on your right as you come in, a midden
        half as full (a spare shell every 4 cells round its wall, `MIDDEN_EVERY`) and no amethyst.
      - **Loot** (the user will tune it): the barrels from `dross:chests/hermit_cave` (3-6 of gold nuggets, coal, iron
        nuggets, flint, magma cream, blaze powder, now and then a gold ingot; and a burn or danger pottery sherd half the
        time), the suspicious gravel (brush it) from `dross:archaeology/hermit_cave` (one of the same, or a sherd). The
        decorated pots carry fire sherds (burn, danger, skull, blade, prize...), which they drop when broken: in 1.20.1 a
        pot holds no items. The hillside middens' urns are plain decoration.
      - **The checks** (the generator, `tools/fire/hermit_caves.py` with `cavekit.py` and `cavedesigns/`: `burrows.py`,
        `h1`-`h3`, `u1`-`u2`): every lava block walled in under and on its four sides, nothing floating, no stairs or
        slabs, every floor walked to from the way in and lit (block light 1+), the crab's room free, the suspicious gravel
        on a full block. Previews `boss-previews/cinder_wastes/mobs/hermit_caves/` (each cave in its hill and in a low
        hill with its rock showing, cut along its way in and across its den, from above; `all_caves.png`, `index.html`).
      - **`/dross showcase hermit_caves`** builds the five in a row, a cave a tick, the hillside ones inside a hill it
        raises round them (`command/HermitCaveShowcase`), with signs, [go] buttons and an [overview].
      - **In the world** (`HermitCaveSites`, every number in `HermitCaveTuning`): every Cinder Wastes patch of the
        boss-site planner gets one cave and a second half the time, 28 blocks inside the patch, 112 from its Colossus lair
        or Emberdactyl volcano site and 56 from each other (looser, 20 and 100, when a patch would come up short). **A
        hillside cave** goes only where the land really rises behind its way in: the land over the den's middle at least
        `HILL_MIN_RISE` (6) over the ground at the way in, at least `HILL_MIN_COVER` (0.6) of the den under the hill, a
        gentle walk up to the way in, which faces downhill; spots are screened by the noise's quick heights, then the best
        8 (`HILL_VERIFY`) are checked against the generator's own top blocks (the quick heights missed the ground's
        roughness once, and a test cave came out not inside a hill). **An underground cave** takes the flattest land
        (`MAX_RELIEF` 6); about 3 in 10 cave slots try underground first (`UNDERGROUND_CHANCE`), and a patch with no
        hillside fit gets underground ones. Built with the land (the surface-structures step, the boss area's own
        placement `dross:hermit_cave`; `/locate` can't find them). Measured over 72 patches of 6 seeds (the probe
        `HermitCaveProbeGameTest`, its own GameTest namespace `dross_hermit_probe`): 69 hillside caves (the hill over 97%
        of their dens on average), 40 underground, no patch without a cave; about 70 ms of planning a patch, in the
        background. **`/dross goto hermit_cave`** lands you in front of the nearest cave's way in, facing it. **Its crab**:
        one Cinder Hermit on its crab spot, in a random shell that fits the spot's room (`HermitCaves.CAVE_SHELLS`, the
        room 7 blocks across, `CRAB_ROOM_WIDTH`: never the horned skull, 7.93 wide, which overlapped the walls; November
        4, 2026; the skull is met in the open), when the cave is made with the land
        (`HermitCavePiece.postProcess`) and in the showcase (a cave built again loses the crab of the one before), never
        despawning, neutral like any hermit (`HermitCaves.spawnCrabs`); **it keeps to its den** (November 3: a headless
        test saw one wander out of its cave): it never wanders off its crab spot by itself and walks back once it's more
        than 2 blocks from it with nothing to fight (`CinderHermit.setDen`, saved as `Den`, `CAVE_CRAB_DEN`; not a vanilla
        restriction, whose target goals refuse anything outside it: it still fights back from its den), straight there
        when the way is clear, else along a route of up to 40 blocks (`CAVE_CRAB_PATH_RANGE`; Minecraft's own end at its
        follow range, 16), until it's within 0.75 of the spot's middle. **The Cinder Wastes' mobs find their way for their
        whole width** (`CinderMob.WideNavigation`; found November 3, when the den test's crab walked round in circles):
        Minecraft's pathfinder takes each step of a route to be the corner of a mob's body but starts and ends it at the
        middle block, so a hermit 6-8 blocks wide had its route checked for a body 3-4 blocks off its own and was steered
        3.5-4 blocks off every step; now its route starts and ends at the right corners, and it follows its steps to
        within half a block (`WAYPOINT_REACH`; Minecraft's waits until half its width away, so it cut corners and stuck
        on walls). Headless test `CinderMobsGameTest.caveCrabKeepsToItsDen` (the widest shell, the skull's: it walks back
        8 blocks, and round a wall).
      - Headless tests (`boss/fire/cave/HermitCaveGameTest`): both kinds of cave, each with exactly one crab; the rooms and
        the roof's rise as the table says; the loot tables there; the showcase stands with every lava block still a few
        seconds later, its crab room free and every darkest floor lit; the first 9 patches get 1-2 caves each, clear of
        the boss sites and the same when planned again (in a fresh world 12 caves, 5 in hills, 7 underground); a hillside
        cave and an underground one generated with the land match their templates (about 99%), the hillside one with the
        land 10-13 blocks over its den. Not measured yet: whether a cave's lining shows above the ground where the land
        falls away round it.
    - **In the game** (the same frozen `dross:fire_candidate`, step 15; `FireDesigns.EMBERDACTYL`, `CINDER_MOBS`):
      **`/dross showcase boss_designs emberdactyl`** (`command/FireShowcase`): the adult, the young and the egg's five
      looks facing you, signs, [go] buttons; then the volcano goes up behind them (about a minute), and once it stands the
      egg with more magma (E3B) lies in its nest and the adult (E1A) hovers over the crater, just clear of the egg's
      top, with chat buttons [volcano] (the whole cone from in front), [path] (its foot) and [crater] (the lookout over
      the nest). **The designs that move** (the adult, the young, the Pallbearer, the hermits; `FireDesigns`' `mob`)
      wear their mob's skeleton and play its animations (`FireCandidate`: a synced animation and a count, a GeckoLib
      controller; their idle until asked; `client/FireCandidateModel` reads `firemob/`); the chat has a button per
      animation (**`/dross showcase boss_designs emberdactyl <animation>`**, **`/dross showcase cinder_mobs
      <animation>`**: every one of that gallery's models within 360 blocks that has it plays it), and right-clicking one
      plays its next. **`/dross showcase cinder_mobs`**: the Pallbearer and the eight hermits in a row. Headless tests
      (`command/FireGalleriesGameTest`): the gallery's models each once, facing back; the volcano
      built on a flat plain: every planned lava block still lava, a source, walled under and on all four sides, and 6
      seconds later just as much lava and none flowing; its rim at its height; its path walkable from its foot to the
      lookout, a block a step at most; the egg on the nest with its ring of bones and logs, the adult hovering where it
      was put; the mobs in one row, each once, and their controls (all walk, the hermits hide); every moving design's
      model, texture and animations in the mod at the lengths `FireAnims` says, every sound cue pointing at a real
      sound (`fireAnimationsAreInTheMod`). Previews of the volcano itself (`volcano_front`, `_back`, `_night`,
      `_map`, `_crater`.png) are drawn by `tools/fire/volcano_preview.py` from the blocks the game placed (the probe
      `boss/emberdactyl/EmberVolcanoProbeGameTest`, its own GameTest namespace `dross_volcano`).
    - **Next**: the user plays the fight and picks its boss bar, spawn eggs and trophy designs; the boss-buff rules
      (hit cap, multiplayer, resets) later; the Cinder Wastes mobs' behaviour (`BOSS_GUIDE.md`).

17. **The Blightwood candidates** [built: the looks only, for the user to pick from; not yet looked at in-game by the
    user] (Boss area, `boss/blight/`; World site's `command/BlightShowcase`; the user's request, November 7, 2026, after
    talking over a second Blightwood boss: "15 different bosses you can choose from, of different sizes and shapes,
    maybe stick to something smaller, then give me 4-5 base mobs we can add to the Blightwood ... no animations or
    anything yet, just designs ... make them different boss ideas each", leaving the creative decisions to Claude).
    The Plague Necromancer has two open servant places (the Rat King is the first; the boss-site planner keeps Blightwood
    slots 1 and 2 free, step 12). One look each, every one a different body plan; the Plague colours (poison green,
    decaying reds, bone beige), Blightwood's caps painted like its Blightcap blocks. **Fifteen bosses**: 1 **The
    Hollowed** (a dead giant puppeted by the Blightcap bloom on its back, glowing mycelium strings to its wrists and
    skull, 6.9 tall), 2 **Sporemother** (a rooted puffball split down its front, a glowing heart behind stem ribs, a
    ring of caps, roots and mycelium; 4.9 tall, 7 wide), 3 **The Brewmother** (the oldest witch, her crooked hut grown
    onto her back, a cauldron on its eaves, 5.1), 4 **Matron of Flies** (a hovering queen fly, red compound eyes, a
    belly glowing with eggs, 3.6), 5 **Old Straw** (a rotten scarecrow on its pole, rot spilling from its belly, crows,
    5.8), 6 **The Mire Leech** (a reared-up leech with a round sucker of ringed teeth, 7.6 long), 7 **The Sump** (a
    see-through cube of sewer ooze, a skeleton, sword, gold and one great eye inside, 3.2), 8 **The Bloat** (a
    gas-swollen corpse floating like a balloon, tethered to a stone, 5.9), 9 **The Tick Queen** (a blood-swollen tick,
    her brood on her back, 2.7 tall, 5.8 wide), 10 **Sludgemaw** (a pale sewer gator, mushrooms on its ridges, a drain
    grate round its neck, 7.3 long), 11 **Gulletbloom** (a carnivorous plant: a pitcher of glowing ooze and three
    snapping traps, 5.0), 12 **The Mandrake** (a screaming root, 3.0), 13 **Sir Mildew** (a knight rotting in his armour
    on his greatsword, mushrooms for a plume, 4.4), 14 **The Grave Snail** (a snail carrying a cracked headstone and
    green candles, 4.2 tall, 7.4 long), 15 **The Mangehound** (a starved three-eyed hound, bare ribs, fungus down its
    spine, 3.4). **Five regular mobs**: M1 **Sporeling** (a walking Blightcap, 1.6), M2 **Rotgrub** (a maggot as big as
    a pig, glowing inside), M3 **Moldered** (a mould-furred walker, mycelium threads from its mouth, 2.4), M4 **Blight
    Crow** (a crow wearing a bird skull for a face), M5 **Rothog** (a boar with bracket fungus down its back). Each
    design's idea and how its fight would start is its `BLURB` (in the Java list: the [go] button's hover and a
    right-click show it). Made by `tools/blight/` (its README; `build.py`, `blightkit/bmats.py` with its `spotted`
    painter, `blightkit/bparts.py`, the designs `blightdesigns/bNN_*.py` and `mNN_*.py`), reusing the Rimefall and fire
    kits; previews `boss-previews/blightwood/servants/` and `mobs/` (`originals.png`, `lineup.png`, a sheet each,
    `index.html`). In the game: `dross:blight_candidate` (`BlightCandidate`, frozen like the Rimefall candidates: only
    `/kill` hurts it, its hitbox the design's measured size; right-click: its label, name and mood on the action bar and
    its idea in the chat), drawn in four passes (`client/BlightCandidateRenderer`). **`/dross showcase boss_designs
    blightwood`** (`command/BlightShowcase`): a mud-brick walkway through Sporeloam, the bosses then the regular mobs on
    either side facing it, a Blightcap stem post and sign by each, [go] buttons in the chat. Showcase-only: left out of
    the jar (Project summary). Headless test `boss/blight/BlightShowcaseGameTest`.
    - **The user's look** (November 7): "these seem like regular mobs, not bosses ... 8-15 feel like regular mobs" (no grandeur); a round 2 of grand ideas was pitched, then the user turned to the elemental knights (step 18).

18. **The elemental knights** [built: the user's pairs, their moves, spawn eggs and ruin candidates; not yet tested in-game]
    (Boss area, `boss/knight/`; World site's `command/KnightShowcase`; the user, November 7, 2026, turning from the
    Blightwood bosses to the plan in "Parked for later", "Elemental soldiers in the Overworld": two knights of each of the
    five elements guard a broken portal in that element's biomes, "kind of supposed to be the boss mob before you
    interact with the mod ... you have to defeat these two"). Ice has its pair already, the Thawed Soldiers (9C axe, 9D
    spear and shield, step 13); poison has Sir Mildew (No. 13, step 17), with "an alternate version of that ... something
    creative with poison"; fire, thunder and earth "4 of each designs to give me, with different weapons", the user to
    pick each pair. All about 4 blocks to the helm (4.3-6 with crests, horns and weapons), one shared body
    (`tools/knights/knightkit/kbody.py`) in six poses, each element's own materials. **Round 1** (archived:
    `tools/knights/knightdesigns/round1/`, `boss-previews/knights/round1/`): **Poison** (Sir
    Mildew's style): P1 **Blight Warden** (a pointed helm with Blightcaps, a staff crowned with a caged globe of glowing
    poison, a dripping hand), P2 **Plague Herald** (a beaked plague-doctor helm with glowing lenses, a censer on a chain,
    a rotten plank shield with a mushroom-grown skull), P3 **Sporebound** (a great Blightcap grown out of his back, its
    cap over his split helm, a rusted war scythe). **Fire**: F1 **Cinder Knight** (blackened plate split by lava,
    obsidian bull horns, a burning cape, a planted flamberge with a molten core), F2 **Pyre Templar** (a crest of living
    flame, a glowing flanged mace, a heater shield with a burning sun), F3 **Ember Lancer** (a desert wrap and veil, brass
    scale mail, a halberd with a burning tip, a flame in his palm), F4 **Furnace Knight** (firebrick armour, a furnace in
    his chest, chimneys on his helm, a basalt maul on his shoulder). **Thunder** (copper gone green, storm-grey cloth,
    pale yellow lightning; their biomes are the sea's): T1 **Storm Knight** (lightning rods on his helm and shoulders, a
    planted copper war hammer), T2 **Tidecaller** (a fin of sea glass on his helm, barnacles and kelp, a crackling
    trident, a turtle-shell shield), T3 **Wreck Knight** (a copper diving helm with lightning in its porthole, air tanks,
    a ship's anchor on his shoulder), T4 **Thunder Warden** (a crown of copper bolts, a storm-cloud mantle, a coil-wound
    lightning staff, lightning in his hand). **Earth** (stone and deepslate split by amber light, moss, amethyst): E1
    **Graven Knight** (carved stone with a carved face, moss, a planted deepslate maul), E2 **Crag Bulwark** (a mountain
    goat's horns, a goat-fur mantle, a standing-stone tower shield with an amber rune, an amethyst spear), E3 **Geode
    Knight** (amethyst growing through his armour, a war pick on his shoulder), E4 **Rockfall Knight** (mossy stone with
    meadow flowers, a boulder held over his head). Each one's idea is its `BLURB`. Made by `tools/knights/` (its README;
    `build.py`, `knightkit/`, the designs `knightdesigns/pNN|fNN|tNN|eNN_*.py`), reusing the Rimefall, fire and
    Blightwood kits; previews `boss-previews/knights/` (`originals.png` by element, `lineup.png`, a sheet each,
    `index.html`).
    - **The user's look at round 1** (November 7: "I like P3 and P1, I also like E3 and E4; why is your thunder idea just
      copper and stuff, it needs to be blue to reflect the Dross ... for the fire dude have one just with fire hands; I
      like F1's design, but change his weapons ... for T3 ... first change his design, then after make it so he throws his
      anchor at you and [pulls it back] ... we need another standard [thunder] design"): **the pairs picked: poison P1
      Blight Warden and P3 Sporebound, earth E3 Geode Knight and E4 Rockfall Knight** (ice the Thawed Soldiers); P2, F2,
      F3, F4, E1, E2 and the copper thunder knights archived.
    - **Round 2** [built November 9, 2026, looked at in-game by the user the same day]: the build takes options of one design
      (`VARIANTS`, labels like "F1A"). **Fire**: F1 Cinder Knight's look kept with three weapons, **F1A** a molten
      greataxe on his shoulder (an obsidian crescent, its edge dripping lava), **F1B** a burning flail (a spiked ball
      wreathed in fire on a chain from a short haft), **F1C** twin obsidian blades low at his sides, their edges glowing;
      and his partner **F5 Flamehand** (no weapon: his forearms molten lava from the elbow, his fists wrapped in fire, one
      thrust out and one raised, a helm open like a brazier with fire burning out of it). **Thunder, all in the Dross's
      electric blue** (`kmats`: `DROSS_STEEL`, `DROSS_COBALT`, `ELECTRIC`, `SILVER`, from DrossColors' Palette; dark
      blue-black steel with electric blue in its seams, like the portal frame's cracks, silver trims): the anchor knight
      in three designs, each with the anchor on a chain for the throw and pull back the user wants in his fight later,
      **T3A Wreck Knight** (the diving helm in silver, its porthole lit blue, air tanks, the anchor on his shoulder, its
      chain wound round his forearm), **T3B Stormwake** (heavy plate, a barbute crested with a silver lightning bolt and
      a T of blue fire, the anchor held upright at his side, its chain across his chest), **T3C Stormcaptain** (a long
      cobalt coat, silver epaulettes, a captain's tricorne over a helm with a grille of blue light, the anchor planted
      flukes-down in front, its chain coiled at his feet); his partner, **T5 Storm Sentinel** (the standard knight: a
      great helm with silver wings, a longsword lit down its fuller with lightning, a heater shield with a silver bolt,
      a cobalt tabard) or T1, T2 or T4 redone in blue. Previews `boss-previews/knights/round2/`.
    - **Round 3** [built November 9, 2026, not yet looked at in-game] (the user's look at round 2: "give the double
      blade thing to the lightning dude, make him like a speed ninja with lightning attacks, and T3A is the best ...
      then make the 2nd fire dude the fire hammer"; and "make the ice dudes the same heights as everyone else"):
      **thunder's pair: T3A Wreck Knight and T6 Stormblade** (new, `t06_stormblade.py`: a lean ninja in the Dross's
      blue, a hood and mask with one glowing slit, a silver band with a bolt on it, a breastplate with a lightning
      bolt, a scarf of electric blue streaming and bending behind him, two silver swords with electric blue edges and
      lightning crackling down them, one held out in front of him and one reversed along his right forearm, the empty
      scabbards crossed on his back); **F1B is a fire hammer** now (held upright in his right fist, its butt on the
      ground, its head of lava-cracked iron with molten obsidian faces burning by his shoulder), F1C's twin blades went
      to T6, so fire is F1A or F1B with F5 Flamehand. T1, T2, T3B, T3C, T4, T5, round 2's flail and F1C are archived
      (`tools/knights/knightdesigns/round2/`, its README the user's notes; `boss-previews/knights/round2/`). **The
      Thawed Soldiers are 4.6 blocks** to their horns' tips (were 4: `tools/rimefall/rimedesigns/d09_thawed.py`
      `BIG`), their heads where the knights' are; the Rimefall gallery's too. Previews `boss-previews/knights/`.
    - In the game: `dross:knight_candidate` (`KnightCandidate`, frozen like the other candidates: only
    `/kill` hurts it; right-click: its name on the action bar and its idea in the chat). **`/dross showcase boss_designs
    knights`** (`command/KnightShowcase`; until November 18 `/dross showcase knights`, which now shows the ten real
    knights on the same plots, frozen, with [idle] [walk] [move1] [move2] buttons): five plots in a row across, Ice, Poison, Fire, Thunder, Earth, each as wide as its
    knights need, on its biome's ground (snow, podzol, red sand, sand, grass) with a broken Dross portal at its back (frame
    blocks, broken, never lit) and its knights in front of it facing you (ice's the Thawed Soldiers, tagged
    `dross_knight_gallery`; round 1's Sir Mildew went), a sign by each; a chat line per element with a button per knight
    and an [overview]. Showcase-only (Project summary). Headless test `boss/knight/KnightShowcaseGameTest`.
    - **Fire's pair, the real knights, their moves and their ruins** [built November 18, 2026, not yet tested in-game]
      (the user: "f1b and f5 are the best, make their spawn eggs with one for each mob, then create some basic possible
      ruin spawns, give 3 variations for each element, also start thinking of attacks, make it basic, nothing complex
      ... 2 attacks"; then "make the spawn eggs and the attacks and health stuff, give an updated table once you're done",
      built overnight on their word): **fire's pair is F1B Cinder Knight (fire hammer) and F5 Flamehand**; F1A is
      archived (`knightdesigns/round3/`, `boss-previews/knights/round3/`).
      - **Their skeletons and animations** (`tools/knights/mobs.py`; the knights' parts routed to bones,
        `knightkit/kbody.py` `side_part`, and the Thawed Soldiers' in `d09_thawed.py`): each knight's idle, walk and
        its two moves, keyed by hand, blocky; made smooth on November 18 (the user: "a lot of your animations for the
        soldiers [are] wonky and jittery and not fluid"; `knightkit/kanims.py`: a smooth curve through each part's
        keys that slows only where the motion turns round, the blow reached at full speed, the body leading and the
        off-arm and cape trailing, a weight and walk speed for each knight so its stride matches its real speed, 40
        frames a second; the game blends 3 ticks into a move, 6 between idle and walk, and holds the walk 5 ticks
        before going back to idle; each move's moments include the blend, so the blow on screen lands on the
        server's tick); then the same evening, from the user's next look ("add more personality to the walk ...
        per each element or even each knight"; the pick and the anchor "clipping through his shoulder"; the scythe's
        blade "not vertical, it needs to be horizontal", the same for 9C, the Geode pick and the Cinder hammer): each
        knight's own walk (`walk_style` in `mobs.py`, `WALK_STYLE` in `kanims.py`: the Thawed axeman's hunched
        stomping trudge and the spearman's wary scan, both shivering; the Blight Warden limping on his staff; the
        Sporebound shambling, head lolling, his Blightcap swelling each step; the Cinder Knight's proud stomp;
        Flamehand bouncing with his fists up like a boxer; the Wreck Knight's rolling sailor's gait; the Stormblade's
        low prowl, blades trailing; the Geode Knight's hunched miner's trudge; the Rockfall Knight's giant stomp, his
        boulder heaving), the pick and the anchor carried ON the right shoulder (`kbody.CARRY_FIST`, `arm_carry`; the
        Geode Knight's right-shoulder crystals moved to its back so the haft lies on top), and the four melee blows
        flat sweeps (`kanims.flat_sweep`, `aim_hand`: every frame the hand turned so the haft points where it's keyed
        and the blade, spike or hammer face squares to the way the sweep goes); previews
        `boss-previews/knights/mobs/<model>_animations.png`; files
        `geo|animations|textures/entity/knightmob/` (in the jar), the generated `boss/knight/KnightAnims` (each move's
        hit and release moments). The Wreck Knight's thrown anchor has its own model, `knightmob/wreck_anchor`
        (`tools/knights/props.py`).
      - **In the game** (Boss area, `boss/knight/`): `ElementalKnight` (one class, ten entity types
        `dross:knight_<name>`, `KnightKind` (health, armour, speed, its two moves' ranges and cooldowns),
        every number in `KnightTuning`): hostile, never despawn, no boss bar (the user, November 18: "no boss bars
        please for the knights"; they had one in their element's colour), hurt it calls the knights near; each element shrugs off its own (fire never burns the fire
        knights, the ice ones don't freeze or slow, poison doesn't poison the poison ones, lightning never hurts the
        thunder ones, the earth ones take no fall damage); they die the vanilla way. Their moves: **9C Thawed axeman**
        (90 health, armour 8) a wide swing (4.5 hearts, chills) and the smash (ice spikes burst up in a line to you, the
        Alpha Moose's clear ice, a big spike under you at its end: 4.5 hearts, thrown up, slowed, frosted); **9D Thawed
        spearman** (90, 10) a long thrust (4) and the shield wall (his shield up, he takes 30% of the damage, five pokes
        of 2); **P1 Blight Warden** (80, 6) a plague ball from his staff (the Rat King's, its cloud of poison) and the
        blight rain (poison raining 7 blocks round him for 4 s, Poison II and stings); **P3 Sporebound** (90, 6) the
        reap (his scythe swept 200 degrees round him, 4.5, poisons) and the spore burst (the Blightcap on his head puffs
        out a cloud 6.5 blocks round: 2 hearts, nausea, Poison II, a moment blind, pushed out; three clouds of poison
        left); **F1B Cinder Knight** (100, 10) the hammer's swing (5, burning) and the slam (a shockwave of fire 6
        blocks round, up to 5, thrown up, a ring of the Colossus's temporary fire); **F5 Flamehand** (70, 6, keeps about
        12 blocks off) fireballs from his fists (2.5, burning) and the great fireball (slow and big, bursting 4.5 blocks
        round, up to 7 hearts, a ring of fire; no block broken or lit); **T3A Wreck Knight** (110, 12) the anchor throw
        (`KnightAnchor`: on its chain, 3.5 hearts, it hooks you and hauls you to him, then flies back to his hand) and
        the anchor slam (swung down with a crack of lightning, harmless lightning, 5.5, stunned); **T6 Stormblade** (70,
        6, fast) two quick cuts (3 each) and the lightning dash ("like the Flash": straight through you and 4 blocks
        past at 32 blocks a second, 3.5 hearts, lightning left on the ground 2 s that stings); **E3 Geode Knight** (100,
        10) the pick (5) and the crystal burst (rings of amethyst bursting up round him, then one under you: 4 each,
        thrown up); **E4 Rockfall Knight** (110, 12, keeps about 9 off) the boulder throw (4.5; the Colossus's rock drawn as a lumpy
        boulder of mossy stone 1.5 blocks across, knobs of stone, andesite, tuff and moss on a mossy cobblestone core,
        tumbling and shedding gravel dust, bursting into stone and moss: `ColossusRock.boulder`, the user, November 18,
        "the rock dude should throw ... some cobblestone alternative ... make this look better") and
        the rockfall (his boulder brought down, a shockwave, then 16 rocks raining down round you; 7 until the user,
        November 18: "his move 2 needs to do more throws").
        **Fixes from the user's look of November 18**: every melee blow lands a block past its reach and 30 degrees
        wider (`KnightTuning.REACH_SLACK`, `ARC_SLACK`: a foe that stepped back in the wind-up was missed though the
        blow looked to land); the boulder hits whatever it's drawn touching (`BossProjectile.hitMargin`; its box is
        the Colossus rock's 0.8) and flies smoothly (`colossus_rock` sent every 2 ticks, was 10); the Blight Warden's
        rain falls from its cloud all the way to the ground (it hung in the air over him); the Cinder Knight's slam
        leaves 34 patches of fire (16) out to 7 blocks and burning longer, his hammer swing 5 more along its arc. The spikes are block
        displays (`KnightSpikes`); the fireballs `KnightFireball`. **Spawn eggs**: one for each knight, at the end of
        the Dross tab's spawn eggs (colours `DrossColors.KNIGHT_*_EGG_*`). Headless test
        `boss/knight/KnightFightGameTest`: each knight's two moves each hurt an iron golem.
      - **Ruins, round 1** (November 18, archived: `tools/knights/ruindesigns/round1/`, `boss-previews/knights/ruins/
        round1/`): three layouts (Broken Gate, Fallen Ring, Ruined Shrine) in each element's stones, 15 templates.
      - **Ruins, round 2: every biome area its own layouts** [built November 18, not yet looked at in-game] (the user:
        "each biome should have its own unique layout ... in big caverns the rock layout should be there as well ...
        in big mountain areas a chance of lightning layout ... not big structures, just little areas where you fight
        these guys"; the thunder ruins "mostly beach or shores", some poking into the sea; round 1 the starting point;
        on show only, not in the world yet): **100 ruins in 21 areas** were made, 4-5 each, and **the user kept 76**
        (November 18: by row, listed below as kept; the others stay in each area's module as `DROPPED`, not built;
        the Fairy Ring's giant mushrooms became dark oaks, "remove the mushrooms, just have trees"; the Anchor Yard's
        anchor dark stone and rust, not iron blocks, "too OP"; the Mine Mouth's raw gold blocks gold ore), every one its own shape, about 15-25
        blocks across, a broken frame (never whole), two guard spots and an open fight floor. The areas (their
        settings: on the land, on a beach with the sea behind, in a big cave, on a mountain top) and the kept
        layouts: **Ice** Snowy Plains (Spike Grove, Buried Tower, Colonnade, Glacier Shard), Taiga (Giant Stump,
        Wayshrine, Berry Hollow), Frozen Shore (Ice Pier, Beached Berg, Sea Steps); **Poison** Swamp (Stilt Shrine,
        Sunken Causeway, Root Hollow), Mushroom Fields (Great Cap, Hollow Stem), Dark Forest (Lost Chapel, Fairy Ring,
        Hedge Garden), Jungle (Step Pyramid, Serpent Maw, Bamboo Shrine), Forest (Poisoned Grove, Manor Corner, Broken
        Bridge, Gazebo, Fallen Arch); **Fire** Desert (Buried Stair, Sunken Oasis, Obelisk Field, Caravan Rest),
        Savanna (Great Acacia, Watchfire, Scorched Ring, Plateau Edge), Badlands (Slot Canyon, Mine Mouth, Cliff
        Dwelling, Stone Arch); **Thunder** (storm touches: lightning rods on copper, scorch stars, glass fulgurites)
        Warm Shore (Coral Ring, Drowned Pier, Temple Steps, Glass Garden, Sea Arch), Cold Shore (Wreck Ribs, Anchor
        Yard, Sea Chapel), Stony Shore (Lighthouse, Sea Stacks, Cliff Cleft, Tide Pools), Riverbank (The Ford, Reed
        Shrine), Storm Peaks (mountain tops: Rod Crown, Storm Ledge, Twin Horns, Split Monolith); **Earth** Plains
        (Stone Circle, Old Farmstead, Old Road Gate, Sunflower Field), Meadow (meadow and cherry grove: Petal Terrace,
        Cherry Arbor, Cracked Geode, Calcite Spring), Windswept Hills (Hillside Quarry, The Crag, Old Watchtower), Peaks
        (Summit Ledge, Saddle Pass, Jagged Spires, Avalanche Field), Caverns (big caves: Dripstone Hall, Crystal
        Grotto, Pillar Hall, Mossy Grotto, Rockfall Heap). Made by
        `tools/knights/ruins.py` (`--only <element>[/<area>]`) with its kit `tools/knights/ruinkit/` (its docstring
        has the grid's rules) and one module an area, `ruindesigns/<element>/<area>.py` (the areas' order in
        `ruindesigns/__init__.py`; helpers `earth/earthkit.py`, `thunder/stormkit.py`, `poison/common.py`); checked on
        every build (no whole frame, 6 or more frame blocks, nothing floating, plants on their soil, no open lava, no
        water that could flow off a shore, both guards on solid ground with room); templates
        `data/dross/structures/knight_ruin/<element>/<area>_<layout>.nbt`; the generated `boss/knight/KnightRuinDesigns`
        (its `Area`s with their setting and showcase ground, each ruin's guards); previews
        `boss-previews/knights/ruins/<element>/<area>.png` (each area's row), each alone in `<element>/<area>/`,
        `all_<element>.png`, `index.html`; photos from the game, `ingame/<element>.png`. **`/dross showcase knight_ruins [<element>]`** (`command/KnightRuinShowcase`;
        no word: all five elements together, side by side, ice on the left, the user's "a showcase of all 5 ...
        together and their ruins"): that element's ruins, a row for each area, each on its area's ground (a shore's
        back in the sea, a cavern walled in with rock under a roof and open at the front), its two knights on guard,
        frozen; a ruin a tick; [go] buttons per area, an [overview], and `... knight_ruins idle|walk|move1|move2`.
        Headless test `boss/knight/KnightRuinGameTest` (every element built twice: every ruin's frame, its two knights
        on solid ground with room).
      - **Their spawn eggs, drawn** [built November 29, 2026, all ten picked by the user, not yet looked at in-game] (the user: "treat them like bosses, very custom spawn eggs"; "they keep the OG feel of the mob without being just the head"): each knight's egg is vanilla's egg shape, shaded, its surface the knight's own material, with two or three signature details, hand-drawn by `tools/eggs/knight_eggs.py` (run with `eggs.py`); the textures are `textures/item/knight_<name>_spawn_egg.png`, the models `item/generated`, the tints white. **The finals:** Flamehand (side flames, molten glow), Rockfall Knight (moss, flower, pebbles) and Geode Knight (amethyst) from round 2; Thawed Axeman (bear-pelt egg, ears, ice axe blade), Thawed Spearman (frosted hide, ice horn) and Blight Warden (mossy egg, helm spike, Blightcaps) from round 5's V1; Sporebound (V1 with V3's smaller cap), Cinder Knight (V1's horns with his real face: two orange eyes, the lava grille, the dark helm), Wreck Knight (V1 as his silver-steel helmet in his real colours, no brass) and Stormblade (V1 plus his one glowing eye slit). The sheet `boss-previews/knights/spawn_eggs/options.png` shows the ten beside their real heads; earlier rounds are in `round1_colours/` to `round5/` there (`tools/eggs/round3_hand_drawn_eggs.py` holds round 3's grids).
      - **Their sounds** [built November 18, not yet heard in-game] (the user: "create their own sounds ... unique
        sounds for each element ... the speedy lightning dude a little lighter, the anchor dude heavier, more like
        fatter"): 123 original sounds in 93 events, made by `tools/knights/sounds.py` (the move sounds with the
        Rat King's synthesizer; the voices since November 18 with their own engine, `tools/knights/knightvoice.py`: no
        throat or vowels, each element's material ringing in a sealed helm, so they don't sound like the Huntsman and
        the Frostfolk, the user: "too much like the Rimefall dudes"; `voicecheck.py` measures how voice-like a sound is)
        (files `assets/dross/sounds/knight/<knight>/`, the generated
        `boss/knight/KnightSounds`, registered in `registry/ModSounds`): each element its own character (ice frozen
        breath and cracking ice, poison wet rasps and spores, fire roars and embers, thunder hum, crackle and thunder,
        earth grinding stone and amethyst chimes), each knight his own weight (the Wreck Knight the heaviest, then the
        Rockfall and Cinder Knights; the Stormblade the lightest, with Flamehand and the Blight Warden): idle, a grunt
        at a move, hurt, death, armoured steps, and every move's wind-up and hit (the anchor's chain, haul and catch in
        `KnightAnchor`, the fireballs' blast in `KnightFireball`). **`/dross showcase boss_sounds knights`**
        (`command/KnightSoundShowcase`); the page `boss-previews/knights/sounds/index.html`. Headless test
        `boss/knight/KnightSoundsGameTest`.
      - **The overnight pass of November 19, 2026** [built, not yet tested in-game] (the user: "collision tests,
        performance ... make sure stuff looks fluid ... interactions between body parts that shouldn't collide ...
        attacks look nice, add some more effects, make some attacks look better"):
        - **The animations' audit** (`tools/knights/audit.py`, run after any change to a knight's animations): every
          part of every knight going into another or the floor (deeper than as it stands, plus 1.6 units: a block
          limb bending at its joint grazes that much), snaps (a frame where a part's tip changes speed far more than
          round it), the loops' seams, and the game's blends into and out of each move (an angle a turn or more away
          spins a part round). All ten pass. What it found and what was fixed: the Thawed axe's and the Geode pick's
          swings ended a full turn round, so the blend back to standing spun the weapon once (their recovery now
          unwinds the way it came); the anchor slam and the crystal burst ended with the weapon pointing forward at
          head height (a weapon carried lying back along the shoulder turns 222 degrees to come down, `CARRY_SLAM`;
          an upright one 150); the anchor's shank stuck 8 units past his fist and cut into his shoulder plate (now
          gripped near its ring, the statue too); the walk's stomp dipped the body as the legs passed instead of as a
          foot lands, and drove the Cinder hammer into the ground (it lands with the foot now, a weapon that nearly
          touches the ground lifted a little as it walks); the back boot under the floor in every lunge, the
          Stormblade's feet 1.8 under it in his dash, a cape's hem as a knight leans back; the spore burst's cap
          swelling over the scythe.
        - **The Rockfall Knight's moves went backwards**: a raised arm tips forward the other way to a hanging one, so
          his throw flung the boulder back over his head and his rockfall brought it down behind him (`up_arm` now:
          drawn back behind his head, flung forward; slammed onto the ground before him).
        - **Slams land before them**: the overhead slams swing in across the front (`inward`) so the hammer, axe and
          anchor land ahead, not two blocks off to the right; the Cinder Knight's slam comes down at a slant, its head
          on the ground 2.7 blocks ahead (it came down nearly upright, the butt of his long haft standing up past his
          head); Flamehand's punch draws back further and turns into it.
        - **What leaves a knight's hands starts where the model shows it**: the thrown boulder (2.3 ahead, 4.6 up), both
          fireballs (his fist, the orb over his head), the plague ball (the globe at the end of the staff), the thrown
          anchor (over his right shoulder); the anchor slam's lightning strikes where the anchor lands.
        - **More effects** (`boss/knight/KnightEffects`, particles only): each move's wind-up gathers its element on
          the weapon and the big moves show where they'll land (the Warden's cloud gathering over him before it rains,
          dust trickling out of the sky where the rocks will fall, the ground glinting in a ring before the crystals
          burst, sparks where the anchor's lightning will strike, smoke where the hammer will land); a shockwave of the
          ground's own blocks rolls out from every slam; a blow bursts its element on what it hits; the sweeps leave an
          arc of their element, the thrust a streak of frost, the Stormblade's cuts arcs of lightning, the pick a spray
          of amethyst; a knight's element bursts out of it as it dies; and on the client the Cinder Knight sheds
          embers, Flamehand's fists burn, the Thawed Soldiers' breath frosts, the Warden's globe drips, spores drift off
          the Sporebound, sparks crawl on the thunder knights' steel, amethyst glints on the Geode Knight, grit falls
          off the boulder.
        - **Performance**: `boss/client/PartLayer` draws an extra pass box by box now (only the boxes that show in its
          texture), and the knights use it for their glow, ice and ice-glow passes (each pass drew the whole model
          again): 6,226 boxes a frame for the ten down to 2,928, and the Frostfolk, the Huntsman and the Rimefall
          animals get the same saving. The server: the probe `boss/knight/KnightPerfProbeGameTest` (its own namespace,
          `-PgameTestNamespaces=dross_knight_probe`) has the ten knights fight ten iron golems: 2.42 ms a tick
          against 2.53 with them standing still (nothing to measure), at most 27 spikes and crystals at once.
      - **The user's look after the overnight pass (November 19, 2026)** [built, not yet tested in-game] (the user:
        the Geode Knight's pick "just doesn't look right ... his arm needs to pull and extend itself, full restart and
        fix it"; the Cinder Knight "use both arms when swinging", the scythe "both hands and hold the scythe better", the
        axeman's "arms are so weird when he swings", "make the melee attacks for dudes with weapons less clunky", the
        Stormblade "do cooler stuff with his daggers"; Flamehand's first move "should do some damage" and his explosion
        more; the rockfall "if you're in the area it does damage instead of a rock hitting you"; the spearman's shield in
        the axe's ice "instead of this white stone"; the spearman's two moves and the Stormblade's cuts slow you; the
        thunder, fire and rock knights immune to fire, the poison ones to poison and wither, "clear immunities for the
        rest"):
        - **Elbows**: every knight's arm bends at its elbow now (bones `fore_r`/`fore_l` between `arm_` and `hand_`,
          their pivots each knight's elbow, `elbow_r`/`elbow_l` in `mobs.py`; `mobs.split_arms` moves each arm box nearer
          the forearm onto it). The moves that don't use it are as they were.
        - **Arms that reach** (`tools/knights/knightkit/kreach.py`): two-bone IK puts a fist on a spot (spots keyed from
          between the shoulders in arm's reaches, so one set fits every knight), the elbow bending a given way; a
          two-handed weapon's left fist on its haft below the right, both fists moving round the grip's middle; every
          limit eased in (`soft_cap`), the arms never quite dead straight (`REACH` 0.93: the elbow whips round there).
        - **Two-handed swings**: the Cinder Knight's hammer swing, the Thawed axe's swing and the Sporebound's reap
          (`two_hand_sweep`): both hands come together on the haft, drawn back past his right shoulder as his body winds
          round, swung flat across in front, arms reaching out at the hit (the scythe low, at the waist), round to his
          left, then lifted upright in front of him and carried back to rest (carried any other way, a long haft's lower
          end swept through him). Their slams stay one-handed: the Cinder hammer's and the axe's hafts run about two
          blocks below the fist, and over his head two-handed that end goes through his body.
        - **The Geode Knight's pick, redone** (`two_hand_chop`): the left hand comes up onto the haft, both lift it off
          his shoulder high behind his head as he rears back, then pull it over and down in front, his arms reaching out
          straight as the spike strikes at your body's height, held a moment, then back onto his shoulder.
        - **The Stormblade's cuts** (`blade_cuts`): both blades raised high and wide as he rears, whipped down crossing in
          front of him (an X) as he drops into a lunge, then flung out wide to his sides (a scissor cut) as he springs
          up; lightning arcs along each (`ElementalKnight`, the X's two crossing, the wide cut's two outward).
        - **The spearman's shield** (`tools/rimefall/rimedesigns/d09_thawed.py`): a disc of the axe's clear ice in
          strips, a rim and boss of glowing edge-ice, two leather straps across (it was pale hide with a bone rim and
          cross). The Rimefall gallery's 9D statue and the knight design gallery keep the old one until rebuilt.
        - **Slowness**: the spearman's thrust Slowness II 3 s, each shield-wall poke Slowness I 2 s, each Stormblade cut
          Slowness I 1.5 s (`KnightTuning.THRUST_SLOW_*`, `POKE_SLOW_TICKS`, `SLASH_SLOW_TICKS`).
        - **Flamehand**: his fireballs did nothing to anyone moving (aimed at where you stood): each now leads its foe
          (every knight watches how its foe really moves, `ElementalKnight.watchTarget`: the server never knows a
          player's own motion; the plague ball and the boulder lead with it too), hits anything within half a block of
          its path, 7 damage (5) and 4 s burning; one landing on the ground splashes fire 1.8 blocks round (4). The great
          fireball 20 (14), 5.5 blocks round (4.5), 14 fires (10). (November 20, the user: "a little more damage": the
          fireballs 9, their splash 5, the great fireball 24.)
        - **Every knight's moves hurt without fire** (November 20, the user asked whether the Cinder Knight did any
          damage besides fire): measured with fire blocked, his hammer swing takes 10 (5 hearts) off a bare iron golem
          and his slam up to about 9; on a zombie in full netherite (armour 22) 2 and 1.6, while burning ignores armour,
          so in good armour his fire is most of what you feel. `KnightFightGameTest` now gives its golem Fire Resistance,
          so a move that only burns fails it, and logs what each move took. Then (the user: "increase the Cinder Knight's
          damage, it's way too little") his hammer swing and his slam 18 each (9 hearts; the slam half that at its edge):
          through plain netherite about 3 hearts.
        - **The rockfall's circle**: the rocks hurt nobody now (they fly through); from the first rock's landing to the
          last, every half second everything inside the circle (its 5.5 blocks and 0.75 more, up to 4 over the ground)
          takes 3, its edge marked with stone dust while it lasts (`ROCKFALL_PULSE_*`, `ROCKFALL_ZONE_*`;
          `ColossusRock` with no damage hits only the ground).
        - **Immunities** (`ElementalKnight.immuneTo`, `canBeAffected`; `KnightKind.Element.fireproof`): the fire, thunder
          and earth knights never burn (fire, lava, magma: their entity types are fire-immune); the thunder knights take
          no lightning; the earth knights no fall, no suffocating in a wall, nothing falling on them; the ice knights no
          freezing, no Slowness or Mining Fatigue; the poison knights no Poison or Wither.
        - **The audit** (`tools/knights/audit.py`) skips, in the two-handed swings, the fists meeting on the haft and the
          arms lying against the chest (`GRIP_PAIRS`; the Thawed Soldiers' thick arms press about 4.6 units into it),
          and the Stormblade's crossed forearms in his X (`CROSSED`). Still flagged: the swings' handles grazing the
          chest or cape by 1.9-2.9 units, the Sporebound's scythe brushing his cap and helm by about 2, and a few
          one-frame quickenings of the left arm as a swing comes round (Thawed axe, Sporebound) and of the Geode
          Knight's elbow; the other six knights pass clean.
      - **The user's second look of November 19, 2026** [built, not yet tested in-game] (the user: "not impressed";
        the axe "horizontal to his body ... it needs to be vertical ... the sharp part facing toward where he's facing
        ... hold it with an angle with two hands ... make the axe a little thicker", its move 2 "not vertical"; the axe's,
        the scythe's and the Cinder hammer's "flick back" at the end of move 1, "a weird flick with his hands, really
        fast"; the hammer's move 2: "the short flat part of the hammer has to hit the ground"; the Geode pick "needs to
        hit the ground ... going through his body, just do a one-hand thing", and his move 2 "just make him stomp the
        ground ... a visible loud stomp"; the Rockfall Knight not using his move 1; the Stormblade "2 times damage, all
        his attacks"; Flamehand doing nothing through Fire Resistance; "Cinder Knight needs way more health"):
        - **The end flicks** (`knightkit/kreach.py`, `kanims.untangle`): the weapon hand had turned on round 300-470
          degrees by a swing's end, and turned back in its last tenth of a second; then the elbow's bend snapped from
          the blow's to its rest one as the fist neared rest. Now every blow comes back the way it went, slowly (the
          swings 2.1-2.2 s, the smash and slam 2.5 and 2.7, the pick 2.4), at rest 0.15 s before its end; the elbow's
          way eases over the fist's whole reach; a fist never pulled short of where it rests; and every bone's angles
          are picked over the
          whole move (each turn has two sets of Bedrock angles: kept nearest the frame before, a part passing near
          straight up from its joint came back to rest written the other way round, 180 degrees off, and the game's
          blend turned it over); once back at rest, angles still written the other way are rewritten as 0 in an
          instant (`kanims.settle_ends`: two keys a fifth of a thousandth of a tick apart, the same pose either side).
          The Cinder hammer's face is picked only once its swing has a way to lead (picked at rest, upright, it was as
          often the far face, and the hammer rolled on round half a turn as it came back). A move ending more than 8
          degrees off rest prints a warning. Measured: the weapons turn at most 300-590 degrees a second on the way back
          (the flicks were over 3,000 in the last tenth of a second).
        - **The Thawed axe** (`tools/rimefall/rimedesigns/d09_thawed.py`, the gallery's 9C statue too): held at the ready
          in both hands, the haft across him at 45 degrees (`AXE_L`, `AXE_R`: his left fist low before his left hip,
          his right before his right breast), the head up past his right shoulder, its blade pointing ahead; the haft 4
          units thick (3), the blade 3 (2). His idle and walk keep both hands on it (`gear` "two_hand"). The axe is on a
          bone of its own (`weapon_r`, mobs.Knight `slide`) so it can slide through his fists: for the swing and the
          smash his hands slide down the haft to its end (`slide`, `gap`), as for any big swing of a long haft.
          **Swing** (`swing_round`): drawn back past his right shoulder, swept flat across at chest height, its edge
          leading, round to his left, then slowly back across to the front and up into his guard. **Smash**
          (`chop_down`): raised over his right shoulder as a woodsman's (his short arms can't both reach over his head),
          brought over and down, the blade upright and its edge biting the ground 3.2 blocks ahead
          (`KnightTuning.SMASH_FORWARD`: the ice spikes start there), pulled out and back to his guard.
        - **The Cinder hammer's slam** (`chop_down`, the hammer on its `weapon_r` bone): both hands slide down to the end of
          its haft as he raises it over his right shoulder, then bring it down so its flat face lands on the ground about
          20 degrees off flat, 4.7 blocks ahead (`SLAM_FORWARD`; the fire's ring round where it lands now). Held by the
          end of its haft he lifts it back upright beside him and lets it slide down through his fist till its butt rests
          on the ground (lifted upright before him with his hands half way up it, its butt swung through his belly).
          **His swing and the Sporebound's reap** (`swing_round`) come back across slowly and up to rest at his right
          side, the haft leaning in a little so its butt passes outside his hip, the left hand letting go and drifting
          back round his hip.
        - **The Geode Knight** (`one_hand_chop`, `kanims.stomp`): his pick swung one-handed up off his shoulder, back over
          it, over the top and down, its spike driving into the ground 2.2 blocks ahead and a little to his right
          (`PICK_BITE_*`: rock and amethyst thrown up, a ring of dust; `PICK_ARC` 80), his free arm swinging for balance,
          then lifted and shouldered again. **The crystal burst** is a stomp now: his weight onto his left leg, the right
          lifted high out to his side, held a heartbeat, driven down (the Colossus's slam sound and his step's, a puff and
          the ground's dust at his foot), his chest jolting onto his hips; his pick stays on his shoulder.
        - **The Rockfall Knight** (`KnightKind`): his throw at any range (5 and over until now) and every 2.5 s (3.5), and
          he keeps 6 blocks off (9): standing close and hitting him, you only saw him back away.
        - **The Stormblade** twice the damage: his cuts 12 (6), the dash 14 (7), its trail 6 (3).
        - **Flamehand**: his fireballs' hits a projectile's (`DamageTypes.MOB_PROJECTILE`) and his great fireball's blast
          an explosion, not fire, so Fire Resistance no longer takes them away (only the burning); they fly through his
          fellow knights (`KnightFireball.canHitEntity`).
        - **The Cinder Knight** 200 health (100).
        - Checked (`tools/knights/audit.py`, the scratch checks of every reworked move): no move ends turned, nothing
          deeper than about 2 units into the body (the grips' and armour's grazes), the blows' weapons at the ground.
      - **The user's third look of November 19, 2026** [built, not yet tested in-game] (the user: "the ice people look
        the same ... give the axe dude the bear head ... when he pulls up the axe goes through his horns, so just remove
        his helmet, give him a bear head instead, and for the spear dude a Rimehorn hat"; the Geode stomp "looks good, it
        needs to be up and down, not sideways"):
        - **The Thawed Soldiers' heads** (`tools/rimefall/rimedesigns/d09_thawed.py`: `bear_head`, `rimehorn_hat`; the
          gallery's 9C and 9D statues too): the old bone helmet (tusks, two short horns) is gone. **9C** wears a great
          bear's head over his own: its broad skull, its snout jutting over his brow with a pale muzzle and black nose,
          fangs hanging before his forehead, small black eyes, round ears, its dark grizzled pelt framing his face and
          hanging down his back (`BEAR`, `BEAR_MUZZLE`); nothing sticks up past its ears, so the axe's haft clears it.
          **9D** wears a Rimehorn's head as a helm: its frosted shaggy skull, its face running out over the top of his
          head above his own eyes, the great horn of clear ice rising off its nose and sweeping up ahead of him, the
          short horn behind it, small slit nostrils, black eyes on its sides, tufted ears, its pale hide down his back.
          Their mantle and cloak are their beast's hide (the axeman's dark brown, the spearman's frosted pale), so they
          differ from behind too.
        - **The Geode Knight's stomp** (`kanims.stomp`, mobs.Knight `knees`: his legs bend at the knee, the shins on
          bones of their own, `shin_r`/`shin_l`, split off by `mobs.split_legs`): his weight onto his left leg, his
          right knee brought up high in front of him, the shin hanging under it, held a heartbeat as he leans back, then
          driven straight down onto the ground before him (it was lifted out to his side).
        - Audited: no clipping on either Thawed Soldier's head or in the stomp.
    - **The ruins in the Overworld** [built November 19, 2026, not yet tested in-game] (the user's rules, planned with
      them first: "each ruin can only go in certain biomes I listed ... I don't want fire to be in oak biomes or plains";
      "800 blocks per average, one per biome, no neighbors"; near spawn "maybe like 5 per 1,000 blocks", "at least ...
      around 200 blocks"; "the type of thunder should be in coastlines and rivers"; the knights "spawn back like every 10
      minutes ... if no one is within 64 blocks, that's fair"; "don't worry about the killing thing ... that's a separate
      quest ... your job is to place the things for the quest builder"; Boss area, `boss/knight/ruin/`, every number in
      `KnightRuinTuning` or `KnightRuinSites`, the user's in `[knight_ruins]` of the settings file):
      - **Where** (`KnightRuinSites`, from the seed alone: the generator's own biomes and heights, no chunk made; the same
        on every thread): a ruin stands only in its element's biomes from the user's lists (`RuinAreas`, the biome tags
        `dross:knight_ruin/<area>`, so a modpack may add its own biomes), with that biome area's own layouts (the seed
        picks one of its picked ruins). The biome map is read a cell (16 blocks) at a time at the land's own height,
        64 x 64 cells a tile, kept; joined cells of one area are a patch.
        - **Near the spawn** (`nearSpawn` 5, `nearSpawnRadius` 1,000, `nearSpawnMinDistance` 200): each in its own big
          patch (40,000 blocks², about 200 x 200), its footprint 30 blocks in from the patch's edge; the spawn's own patch
          first if it's big, then the nearest; a new element first while there is one (the elements mixed where the land
          allows); never two in one patch or touching patches, never 300 blocks or less apart; no thunder (no shores).
          Their ways in face the spawn. If those don't hold them all, a last pass takes patches of 20,000 blocks² and spots
          16 in from the edge (`NEAR_RELAXED_*`).
        - **Further out**: the world in regions `spacing` (800) blocks a side, each with at most one candidate: a big land
          patch at least 43 blocks deep, or a shore (a beach or stony shore or snowy beach by the sea; a river's bank; the
          ruin stood at the sea's level with its template's sea side over the water, its way in facing the land) for
          thunder and ice's frozen shore. A rare area's patch (badlands, dark forest, mushroom fields, jungle: the user, "much
          rarer") is tried first (8 tries, past the region's 10); else the seed picks an element among those there, then an
          area of it, its biggest patch (picked outright, each river segment and strip of beach a patch of its own, thunder
          took half the ruins). A candidate gives way to a higher-ranked one (rare first, then the seed's roll) of a region
          round it in the same patch (2 regions out) or a touching patch (1 out) or within 300 blocks, and to the near-spawn
          ones. On the highest peaks (jagged, frozen, stony) 3 in 10 are thunder's Storm Peaks layouts. Earth's cavern
          layouts aren't placed yet (the user: "not necessary").
        - **A spot**: a land ruin's ground the median of the land's heights every 6 blocks over its footprint, varying by
          14 at most (22 on a mountain), at most a fifth under the sea (two fifths in a swamp); tried cells kept 3 cells
          apart.
        - **Measured** (`KnightRuinProbeGameTest`, namespace `dross_ruin_probe`, 8 seeds, 3,200 blocks round the spawn):
          about 18-33 ruins (one per about 990-1,340 blocks square; each one's nearest about 670-810 blocks off on
          average), 4-5 near the spawn, no rule broken, about a third thunder (shores and rivers), the rest by the land:
          most poison (forests and jungles are common), then earth, ice, fire; about 0.2 s of work a region, on a
          background thread. Maps: `boss-previews/knights/ruins/placement/seed_<n>.png` (`tools/knights/ruin_map.py`).
      - **Made with the land** (`dross:knight_ruin`, `KnightRuinStructure`, `KnightRuinPiece`, `KnightRuinPlacement`, only
        in each ruin's own chunk; built in the surface structures step, a chunk at a time like the portal site's piece):
        Minecraft's `beard_thin` draws the land to its floor; the footprint is cut or filled to its ground (8 blocks of
        foundation at most, small caves under it filled), a ring 8 blocks round it steps back to the land a block at a
        time (a pond or the sea beside it left alone); a shore ruin's sea side is only cut down to the sea's level where
        land stands over it (never filled, no water made). Then its template, turned so its way in faces its front.
      - **Its tidy-up** (`KnightRuinTidy`): once, as soon as a player is within 256 blocks and its land is loaded (about
        when it comes into view, before its knights), every tree, huge mushroom or ice spike that grew into it is felled
        whole (world-builder's `TreeFelling`), then its template is placed again: its own designed trees and blocks back,
        and its stone where Minecraft's patches of andesite, diorite, dirt, gravel and clay and its ores, which come
        after the structures, landed in it (a test once found 18% of a stony-shore ruin's stone swapped).
      - **Its knights** (`KnightRuinKeeper`, `KnightRuinData`, `data/dross_knight_ruins.dat`): its element's two come
        when a player (not a spectator) is within 112 blocks and its land is loaded, on its guard spots, never on
        Peaceful, only where it was really built; they keep near it (`ElementalKnight.guard`: walking back past 12 blocks
        with nothing to fight, letting a foe go 36 out). Both beaten, they come back `knightsReturnMinutes` (10) later,
        only while no player is within 64 blocks. One that left without being beaten (Peaceful) comes again; an old copy
        loading after it came again never joins.
      - **For the quest** (built separately): when the second falls, every player who cleared it (the player credited
        with that death and every player within 48 blocks) is remembered and gets a `KnightRuinClearedEvent` on Forge's
        event bus (its ruin, whether it's their first time there, whether they made the kill); `KnightRuins`: `nearest`,
        `nearestAsync`, `nearSpawn`, `within`, `byId`, `hasCleared`, `clearedBy`, `knightsBeaten`.
      - **Commands** (`command/GotoRuin`): `/dross goto ruin [<element>]` (the nearest, of an element: fire, ice, poison,
        thunder, earth; worked out off the server thread, then its land made and you land just out of its way in, facing
        it), `/dross goto ruin <x> <z>`, `/dross locate ruins` (the 8 nearest within 2,400 blocks with their element,
        area, layout and distance, [go] buttons). `/locate structure` can't find them.
      - Headless tests (`boss/knight/ruin/KnightRuinWorldGameTest`): `ruinsArePlanned` (the near-spawn ones in their ring,
        no thunder; every ruin within 2,400 blocks in its biomes, no pair breaking the rules; planned again from nothing,
        the same), `ruinIsBuiltAndGuarded` (a ruin away from the spawn made with its land: its structure start, its broken
        frame never lit; a player near: tidied, then 97% of its template in place (stone swapped for stone or an ore
        counting), standing room on its guard spots, its two knights on their spots; both killed: the player told and remembered, none back at once nor with a player within
        64 blocks 10 minutes on, both back with the player 80 blocks off).
    - **The ruins in the Nether** [built November 25, 2026, not yet tested in-game] (PRE_DROSS_PLAN.md, stage T3; the
      user: "make Dross knights, the fire ones, spawn in the Nether ... still rare ... maybe make the Nether one every
      1,000 blocks", then their 12 picks of 20 candidates: fire in the Nether Wastes (Fortress Corner, Lava Cistern,
      Glowstone Fall), the Crimson Forest (Wart Garden, Weeping Arch) and the Soul Sand Valley (Spine Bridge, Wither
      Altar), poison in the Warped Forest (Sprout Hollow, Strider Dock, Lamp Avenue), earth in the Basalt Deltas
      (Causeway, Black Forge); Boss area, `boss/knight/ruin/`, every number in `KnightRuinTuning`'s Nether section; the
      full record in PRE_DROSS_PLAN.md, "As built (T3)"):
      - **Where** (`NetherRuinSites`, from the seed alone: the Nether generator's own rock, lava and air and its biomes,
        no chunk made): the Nether in squares `netherSpacing` (1,000) blocks a side, at most one ruin each, its middle a
        sixth of the side in from each edge (never nearer than about 333 blocks); up to 40 columns the seed picks, the
        first that fits. A floor: rock with air over it, its ground y 40-96 (8 over the lava sea), at least 14 blocks
        open; its biome's area (the tags `dross:knight_ruin/<area>`, so modpacks may add biomes) and a layout the seed
        picks. Its footprint read every 4 blocks: a floor near the middle's under every sample (nothing ever floats; no
        lava sea under it), at most 10% rock and 20% rock low over it (never buried), the floors within 10, its ground
        their median, open air 3 over its top and nothing over y 118; its way in towards the most open floor; never within
        8 chunks of a possible fortress or bastion start. Only the world's own Nether: the structure's biomes are
        `#minecraft:is_nether`, and the placement answers only for `Level.NETHER`.
      - **Built with the land** (`NetherRuinStructure`, `NetherRuinPiece`, `NetherRuinPlacement`; `beard_thin`; nothing
        reads a heightmap, which finds the roof): the space over its ground cleared, its ground the column's own top
        block, a foundation under it down to the column's ground (8, at most 16), a staircase round it out to 8 blocks
        (walls and drops left alone), lava beside a cut sealed, its template's lava held (every cell it could flow into
        netherrack). Its tidy-up (`NetherRuinTidy`, once, before its knights): huge fungi in it removed whole, the space
        over it cleared again (basalt columns, glowstone, fire), stray lava stopped, its template placed again.
      - **Its knights** (the Overworld's keeper, `KnightRuinKeeper.keep` in the ruin's own level; `NetherRuinKeeper` plans
        ahead of the Nether's players): the same rules and the same `KnightRuinClearedEvent`, so the trader counts it;
        its record in the Overworld's `KnightRuinData` under the id `nether:x,z`.
      - **Commands**: `/dross goto ruin`, `goto ruin <x> <z>` and `locate ruins` give the Nether's ruins in the Nether
        (landing on a real floor round its way in), the Overworld's elsewhere. `[knight_ruins] netherSpacing` (1000) in
        the settings file, saved per world.
      - Headless tests (`boss/knight/ruin/NetherRuinWorldGameTest`, batch `dross_knight_ruins_nether`):
        `netherRuinsArePlanned`, `netherRuinIsBuiltAndGuarded`; the probe `NetherRuinProbeGameTest` (namespace
        `dross_nether_ruin_probe`) logs how many squares get a ruin over 8 seeds (not measured yet).
    - **Next**: the user looks at the ruins in a new world (`/dross locate ruins`, `/dross goto ruin`); then "the
      different kind of ruin stuff" (variations of the picked layouts) and the cavern layouts in big caves. The
      Blightwood bosses (step 17) wait meanwhile.

19. **The Blind Oracle's quest line** [built November 9, 2026, not yet tested in-game] (Quest area, `quest/oracle/`;
    Villager for his talk and his marker, Dimension for the locked lands and Silverwood's spawn list, Boss for the
    Silverwood Giant and the locked bosses, World site for the commands; the plan, `QUEST_PLAN.md`, agreed with the user
    November 7, 2026 from their notes of October 28 and November 7; built in six stages on the branch `oracle-quests`, in
    its own copy of the project, `MyMinecraftMod-quests`): the Dross's main quests. **The Blind Oracle**, at the
    survivors' camp at the foot of the spire's steps (step 5), gives them one at a time, always in the same order, ending
    in "Defeat the Dross". **Every boss that gets built gets a quest** (the user), and **no boss before its quest**. A
    kill quest only the first time you go into a land (the user, November 18, 2026: not before every boss; "The Burning
    Mountain", 2 Pallbearers before the Emberdactyl, is gone). **Each step opens with his spell** (below): handing in the
    giants breaks the forest's barrier, a land's kill quest the ward on its boss's home, a boss's dying energy the next
    barrier.
    - **The quests** (`OracleQuests.ALL`, the only list of them; each one's id is the name of its advancement and the
      argument of `/dross quest set`; the counts and the regular advancements' names are first drafts, easy to change):

      | # | Quest (id) | He asks you to | Done when | Advancement | Handing it in, his spell opens |
      |---|---|---|---|---|---|
      | 0 | The Oracle's Plea (`oracle_plea`) | hear his story (7 lines) | his last line | The Oracle's Plea (regular) | |
      | 1 | The Forest Giants (`giant_slayer`) | kill **3** Silverwood Giants | the 3rd kill | Giant Slayer (regular) | the Cinder Wastes and the Gravecrags |
      | 2 | Into the Ashes (`into_the_ashes`) | kill **3** of the Cinder Wastes' mobs (a stone or lava golem, a Cinder Hermit, a Pallbearer) | the 3rd kill | Into the Ashes (regular) | the Colossus at its lair |
      | 3 | The Cinder Colossus (`set_in_stone`) | beat it | "Set in Stone" | Set in Stone (challenge) | Blightwood and its sewers |
      | 4 | Beneath the Rot (`beneath_the_rot`) | kill **3** of Blightwood's creatures (Plague Rats, Plague Ravagers, witches) | the 3rd kill | Beneath the Rot (regular) | the Rat King in his rat cave |
      | 5 | The Rat King (`down_the_drain`) | beat him | "Down the Drain" | Down the Drain (challenge) | Rimefall |
      | 6 | First Frost (`first_frost`) | hunt **3** of Rimefall's beasts (a Pond Skater, a grown moose or a grown Rimehorn; calves don't count) | the 3rd kill | First Frost (regular) | the Huntsman's pair at their village |
      | 7 | The Huntsman (`the_hunter_hunted`) | beat him and his Alpha Moose | "The Hunter Hunted" | The Hunter Hunted (challenge) | the Emberdactyl at its volcano |
      | 8 | The Emberdactyl (`wings_clipped`) | beat it and its young | "Wings Clipped" | Wings Clipped (challenge) | |
      | 9 | Defeat the Dross (`defeat_the_dross`) | hear his last words (4 lines) | his last line | Defeat the Dross (challenge, blue fireworks) | |

      The Silverwood Forest is always open; you can't leave it until the giants are handed in. A land opens when the quest
      listing it is handed in (`OracleQuest.opens`, `OracleProgress.hasHandedIn`), a boss once you're on its own quest
      (the one before handed in: `isAtOrPast`), so `/dross quest set set_in_stone` opens the Colossus at once. The kill
      quests' mobs are entity tags, `data/dross/tags/entity_types/oracle/<name>.json` (`silverwood_giants`,
      `cinder_wastes_mobs`, `blightwood_mobs` (the user: "3 mobs in the Blightwood, because I'm gonna add 2 more mobs to
      the Blightwood later": add them there), `rimefall_beasts`); First Frost counts grown ones only
      (`OracleQuest.adultsOnly`). The giants' offer opens with the barriers (the user's story: barriers raised across the
      Dross after the war to guard what rests here, one ringing the forest round the hub so nothing could leave or enter;
      weak enough for his power once the land behind is weakened); the user's own edits in the dialogue doc kept (Into the
      Ashes in two lines, "the Blightwood").
    - **When it goes off** [built November 25, 2026, not yet seen in-game]: Since November 25, 2026 (the user, after playing the path: tell of the boss or the land first, then break its seal, then send the player off) the spell goes off on a "Stand back..." line of the next quest's offer (`OracleQuest.spellLine`): the Cinder Colossus line 4, Beneath the Rot 2 (Blightwood and its sewers open), the Rat King 3, First Frost 3 (Rimefall opens), the Huntsman 3, the Emberdactyl 3; only the forest giants' hand-in still casts it at its end. A land or a boss's home opens on that line (`OracleProgress.opened`); the hand-ins are only his thanks. The lines themselves were rewritten with the user the same day (en_us.json).
    - **The Oracle's spell** [built November 18, 2026, not yet seen in-game] (`quest/oracle/OracleSpell`,
      `OracleSpellMessage`, every number in `OracleSpellTuning`; `quest/client/OracleSpellEffects`, `SpellRenderTypes`;
      the user: "lifting his hand, a giant spell circle being cast, then a giant laser going in the air, then you hear an
      explosion in the background ... a cool destruction thing ... everyone should be able to see it"): his last thanks
      line of each quest in the table that opens something says he'll break the barrier (after a boss, with its dying
      energy, "before what sleeps there grows to its full strength") and he casts it as he says it (`OracleQuests.castsSpell`,
      from `OracleProgress.handIn`; `/dross quest skip` and `set` cast none). **A pause first** (the user, after seeing it:
      "there needs to be a break for the people to read the message he says before he uses the spell"): 3 s
      (`OracleSpellTuning.PAUSE`) after that line, then the spell; from the line to its end he stands still and a
      right-click gets nothing from him (`Survivor.castSpell`, `isCasting`), so his next quest's lines don't come over it.
      **About 12 s** (since November 18, the user: "make it last a little longer and more grand with the sounds"; 6
      before), seen by everyone tracking him: he raises his arms over his head and tips his head back
      (`villager/client/SurvivorModel`); a rune circle about 13 blocks across opens on the ground, a small ring turning the
      other way inside it and a great faint ring outside it (`textures/effect/oracle_spell_circle.png`, `_ring.png`, drawn
      by `tools/oracle/spell_textures.py` with the wards' runes; preview `quest-previews/oracle_spell_circles.png`); it
      gathers: light rising thick off its rim, shards of light spiralling in to his hands, the ground starting to tremble;
      a beam bursts up out of his hands 90 blocks into the sky with a shock ring rolling out over the ground, pulsing,
      knots of light running up it, copies of the inner ring floating up over the circle, then three thinner beams rise
      off the circle's rim and wind round into it; a ring of barrier 70 blocks round him stands up (`LandWardFall.ring`,
      the land curtain's own fall), and eight lances leave the beam's top, one each way round the compass, arc out over
      the sky and come down into it far off (the user: "those 8 light beams should be far away ... go into the sky then
      come down from far") (since November 19, the user: "have the diagonal beams shoot like 7 more beams in each major cardinal
      and sub-cardinal direction", and "I still don't see the spell destroying it": until then one lance bent out to a
      flash 50-100 blocks off towards the barrier, lost in the fog), a flash, a ring and a pillar of light where each
      comes down, and it shatters, the boom and its echo; the beams and the lances shatter into falling shards of light, the circle fades. Drawn additive, both sides,
      not dimmed by fog (`SpellRenderTypes`). Colours `DrossColors.ORACLE_SPELL_*`; sounds `entity.oracle.spell_*`
      (vanilla's respawn anchor, beacon, warden sonic charge and boom, explosions, thunder and amethyst, pitched down,
      with their own subtitles), played at its moments: charges, surges, the beam's burst, the lance's strike, the boom
      and rumble and their echo, the shattering. That's the big spell, for a land; **the medium spell** (since November 19, 2026, the user: "the big spell, the one
      we have right now, and a medium spell, a smaller version where it's just one circle and a beam shooting the shield
      around the nests, while the [lands] require a big spell; the medium spell is quick, nothing too complex"), cast when
      a hand-in opens only a boss's home (Into the Ashes, Beneath the Rot, First Frost, the Huntsman; `OracleSpell.opensLand`
      decides, `OracleSpellTuning.MEDIUM_*`): about 5.5 s, his arms up, one rune circle about 7 blocks across round him
      and a small ring of barrier 7.5 round it standing up, a beam shot straight up 40 blocks into the sky out of his
      hands as the ring shatters (the user: "just shoot the beam of light into the sky instead of at an angle"), a flash
      and a ring at its top, the beam breaking into shards. **On show** (`command/OracleSpellShowcase`): `/dross showcase
      oracle_spell [big|medium]` (the nearest Blind Oracle within 64 blocks casts it at once towards where you look; with none near,
      it's cast from the ground 10 blocks in front of you) and `/dross showcase barrier_fall` (a straight stretch of
      curtain across your view falls); neither changes anyone's quest.
    - **The barriers falling** [built November 18, 2026, not yet seen in-game] (the user: "when you first arrive at that
      barrier, not every one but the first one you arrive at, it does an animation where the barrier falls off"): after
      the spell an opened land's curtain still stands for that player (`OracleClientState.showsCurtain`) until they first
      come within 24 blocks of its edge (`dimension/ward/LandWardFalls`, once a second; the client waits up to
      4 s for the ground there to load before it finds the edge, else a ring round them falls; the ground read from the
      heights a player's game has, `LandWardFall.surface`: until November 19 it read one only the server keeps, the
      world's bottom on a player's screen, so every land's barrier fell out of sight under the ground: the user, "this
      doesn't happen ... I am waiting at the border"); in creative too since
      November 19 (the user tests in creative, where it never fell: "I still don't see the barrier breaking when I go to
      the biome"), and arriving inside the land (`/dross goto biome`) with no edge within 24 blocks its nearest edge out
      to 64 blocks falls (`LandWardFalls.farEdge`; the user: "it happened in front of me instead of at the border next to
      me"), and only with none that near it falls as a
      straight stretch across their view 12 blocks ahead (`LandWardFalls.AHEAD`); then that stretch of its edge
      falls, about 5.5 s (since November 19, the user, of the first, 2 s of a few streaks: "the barrier fall showcase
      doesn't seem to do anything ... I don't see the animation"): the curtain stands up thick and bright with its runes
      and a rumble, glowing cracks run jagged across it (`WardCrackParticle`, `dross:ward_crack`,
      `DrossColors.LAND_WARD_CRACK`) with two glassy cracks (the showcase's curtain stands at your feet's height: on the
      land's top it could stand under a forest's leaves, out of sight), then it shatters with a flash, a crash and a rumble, hundreds
      of bigger shards of its runes bursting out and tumbling down, blue dust settling; its curtain goes at the shatter
      (`client/LandWardFall`, `WardShardParticle`, `dross:ward_shard`; `DrossColors.LAND_WARD_SHARD*`; sounds
      `block.land_ward.fall_*`). Once per land per player, saved with their quest (`OracleRecord`, `OracleFallenLands`);
      the sewers fall with Blightwood; `/dross quest reset` puts them back. Only the land edges, not the boss arenas.
    - **How a quest goes** (`OracleState`, `OracleDialogue`, `OracleProgress`): **waiting** (a red **?** over him): each
      right-click is his next offer line (3 lines a quest; his story 7, his last words 4); after the last one it's
      **going** (a yellow **...**): kills count, and each right-click is one reminder with your progress ("I have felt 1
      of 3 fall"). It's **done** (a green **!**) the moment you've done it: the last kill (its regular advancement then),
      or a boss's advancement, which the boss area still grants on the kill as before. Right-click for his thanks (2
      lines), and the next quest is waiting. The story is done by its last line (which grants "The Oracle's Plea"), the
      last words likewise (they grant "Defeat the Dross" and set off the fireworks); after that, no marker over him, he
      talks to them as an old friend, 7 lines in turn (`OracleDialogue.AFTER_LINES`, `dross.oracle.after.<n>`; the user,
      November 9, 2026: "when you defeat the Dross he should have some new lines after, not cycle through the same 5
      ones, cause he knows you by then"), never again his lore lines for a stranger.
      **The Ragged Seeker's jokes** (`quest/oracle/SeekerDialogue`; the user, the same day: "the Seeker should say
      something funny if you click him while on a major boss line ... only for major bosses; the rest of the quest give
      him basic lines"): while that player's quest for the Colossus, the Rat King, the Huntsman or the Emberdactyl is
      going, his three jokes about that boss in turn (`dross.seeker.<quest>.1-3`: "I hate that chicken. Big, burning,
      screaming chicken."), and once it's beaten, before they've told the Oracle, his one line for it
      (`dross.seeker.<quest>.done`); otherwise his lore lines. He never moves the quest. The line he's at is saved, so walking off mid-talk
      carries on where it stopped. **A boss beaten earlier counts at once** (say a friend fought it with you before your
      quest got there): its quest goes straight to done when you hear its offer (and at login, if it's going and you
      already have the advancement).
    - **His words** are lang keys, first drafts the user edits freely: `dross.oracle.<id>.name` (above the hotbar),
      `.offer.<n>`, `.remind` (a kill quest's gets the count and the total) and `.done.<n>`. His story (the October 28
      notes): he welcomes you, he and the Ragged Seeker are master and student, long ago the Dross went to war on the
      other worlds and they helped beat it and lock it away, remnants of it are still scattered through the Overworld,
      they've been trapped inside since, the Dross has grown too strong to fight from in here (why someone had to open
      the portal from your side), will you help? Each line goes in chat as `<Blind Oracle> ...` to that player only,
      with a villager's voice (`Survivor.speakTo`). A kill shows the progress above the hotbar ("Into the Ashes: 2 / 3",
      `DrossColors.ORACLE_PROGRESS_TEXT`), and when a quest is done "Into the Ashes: done. Go back to the Blind Oracle."
      (`ORACLE_DONE_TEXT`, the green of his "!"). "Defeat the Dross": "You've beaten everything the Dross has to offer.
      Come back later to face more dangerous foes." Its fireworks (`OracleFireworks`): 6 rockets round you over about 2
      seconds (`ROCKETS`, `INTERVAL_TICKS` 7), in the Dross's blues (`DrossColors.ORACLE_FIREWORK_*`), never hurting
      anyone.
    - **The markers** (`villager/client/QuestMarkerRenderer`, since November 24, 2026 also over the Dross Trader for his quest, step 7): a red "?" (a quest waiting), a yellow "..." (going), a
      green "!" (done: go back to him), nothing once every quest is done; each player sees their own, and only over the
      Blind Oracle (never the Seeker). Pixel art (`textures/gui/quest_markers.png`, three layers per marker: a soft glow,
      the body, the shine; since November 18 the soft blue glow round it isn't drawn, the user: "remove the blue, the red,
      yellow and green glows are fine"; drawn by `tools/skins/quest_markers.py`, preview `skin-previews/quest_markers.png`), tinted
      with `DrossColors.QUEST_MARKER_NEW`, `_ACTIVE`, `_DONE` (the user's red, yellow and green) and `QUEST_MARKER_GLOW`;
      it floats about a block over his head facing you, bobs 0.06 blocks every 2.5 s, full-bright, seen from 48 blocks
      (`VIEW_DISTANCE`), growing up to 1.75 times its size from 12 to 40 blocks off so it stays easy to spot, never
      drawn through walls. He's drawn while only his marker is in view too.
    - **Kills that count** (`OracleKills`): only while that kill quest is the one you're on and going, and only mobs in
      its tag: your own kill (a blow, an arrow, a thrown spear), your tamed animal's, your Necromancy risen undead's (a
      risen skeleton's arrow too, even after the skeleton crumbled); a death with no killer named (a burn, a fall) goes
      to the player the mob credits with it (one who hit it in the last few seconds).
    - **Saving and your game**: each player's quest, its state, its kills and the line he's at are saved in Quest's
      `QuestProgressData` (`data/dross_quest.dat`, per player, per world) by the quest's id (its place as a fallback),
      so adding a quest later keeps saves pointing at the right one; an old save starts at quest 0. The mod's first
      network channel, `dross:quest` (`QuestNetwork`, protocol 1), sends each player their marker and their open lands
      (`OracleSyncMessage`) at login, respawn, a change of dimension and every change; their game keeps them in
      `quest/client/OracleClientState`. Since November 18, 2026 (protocol 2) the sync carries the barriers they've seen
      fall too, and two more messages go out: the spell (`OracleSpellMessage`) and a barrier falling (`LandFallMessage`).
    - **The advancements** (Quest's JSON, granted through `DrossAdvancements.grant`; lang keys
      `advancements.dross.<id>.title|description`): the chain runs from "Enter the Dross": The Oracle's Plea (an eye of
      ender) → Giant Slayer (its icon the Silverwood Giant's spawn egg) → Into the Ashes (the stone golem's egg) → Set in
      Stone → Beneath the Rot (the Plague Rat's egg) → Down the Drain → First Frost (the Pond Skater's egg) → The Hunter
      Hunted → Wings Clipped → Defeat the Dross (a firework rocket,
      challenge, its toast and chat message). The regular ones show green in chat; "Rise!" stays a child of "Enter the
      Dross". `/dross quest reset` takes away the Oracle's own and "Defeat the Dross", never the bosses'.
    - **Locked lands** (Dimension area, `dimension/ward/`; like the Twilight Forest's): each player's open lands follow
      their quest (the quest area's rule, `OracleRules.isLandOpen`; since November 18, 2026 a land opens when its opener
      is handed in): the Cinder Wastes with the giants (the Gravecrags, the mountains, have no barrier for now: the user, November 30, 2026), Blightwood and its sewers with the Colossus,
      Rimefall with the Rat King. Players in creative or spectator mode are never affected, nor is anyone outside the Dross.
      - **Inside a land that's locked for you** (`LandWard`, every `CHECK_EVERY_TICKS` 10 ticks): **Slowness V**,
        **Mining Fatigue V** and **Hunger II** while you stay (Slowness II until the user's "slowness 5 and mining
        fatigue 5", November 9, 2026), given for 11 s (`EFFECT_TICKS` 220: Minecraft makes an effect's icon blink under
        10 s left) and topped up at every check, their particles hidden, and taken off the moment you step back into
        open land (or the land opens, you leave the Dross or switch to creative; only the ward's own effects, never a
        potion's or a beacon's). A line in chat, "This land rejects you. You cannot enter yet."
        (`dross.land_ward.rejected`, `DrossColors.LAND_WARD_TEXT`), as you come in and every 20 s while you stay
        (`MESSAGE_EVERY_TICKS` 400), never again within 5 s of the last (`MESSAGE_MIN_GAP_TICKS` 100), so walking along
        the border doesn't fill the chat.
      - **It goes by the column** you're in (`LandWard.landAt`): its biome read at y 100 (`COLUMN_BIOME_Y`), whatever
        height you're at, so digging under a land or flying over it changes nothing, and the sewers under Blightwood
        count as Blightwood.
      - **Its edge** (`client/LandWardEdge`; the user: "be creative"): where a land that's open for you meets one that
        isn't, a shimmering curtain only you see: thin electric-blue streaks of light rising 14-24 blocks off the ground
        and fading high up (`WardStreakParticle`, 2-3.5 s each, upright strips that turn only round their own line),
        and the Dross's own glowing runes drifting up among them (`WardRuneParticle`, 10 runes drawn for the mod, like
        old carvings). Your game reads the land of a grid of columns 4 blocks apart out to 32 blocks round you once a
        second (`CELL`, `RADIUS`, `RESCAN_TICKS`), the same way the server does, and puts particles up along the edges it finds: at
        most 10 streaks and 1 rune a tick (`MAX_STREAKS_PER_TICK`, `MAX_RUNES_PER_TICK`), half as many on Decreased
        particles, none on Minimal; more than 6 blocks under the ground (the sewers) they rise from round your feet.
        Colours `DrossColors.LAND_WARD_*`; sprites and the preview `terrain-previews/ward_edge.png` by
        `tools/terrain/ward_particles.py`.
    - **Locked bosses** (Boss area, `boss/BossLocks`; `DrossBoss.lockedAs`): a boss **at home** (the Colossus of a
      lair, the Rat King of a rat cave, the Huntsman and his Alpha Moose of a village, the Emberdactyl and its young of a
      world volcano) treats a player whose quest hasn't reached it (its offer not yet heard; `OracleRules.mayFightBoss`)
      as nobody: it doesn't rise, wake or come home for them (each boss's own keeper and wake-up ask; but the Rat King
      appears asleep on his nest for them too, so they can see him from the tunnel: the user, November 9, 2026, "for
      the Rat King I should be able [to see] it sleeping"); it never
      targets them and drops one it had (checked every 10 ticks); nothing credited to them hurts it (their blow, arrow
      or thrown spear, their tamed pet, their risen undead: the hit is cancelled, and asleep the Rat King doesn't even
      wake; `/kill` and the void still work); they don't count for its more-players bonus and don't keep it from its
      reset. Its own blows still hurt whoever they hit. Creative players are exempt (a creative player still makes a
      boss come home or rise, so testers see it); spectators count for nothing, as before. **Never locked**: bosses from
      a spawn egg, `/dross boss summon`, the test arenas (`/dross boss arena ...`, the Emberdactyl's test volcano too)
      and the showcases. Since November 18, 2026 a boss opens once you're on its own quest (the one before handed in,
      with the Oracle's spell): `/dross quest set set_in_stone` opens the Colossus at once.
    - **The arena wards** (`boss/BossWards`, each boss's own shape: `boss/lair/LairWard`, `boss/ratking/lair/RatCaveWard`,
      `boss/emberdactyl/CraterWard`): every 4 ticks (`CHECK_EVERY_TICKS`) each player in the Dross who isn't in
      creative or spectator mode is looked at. Just inside a ward that's locked for them (at most 4 blocks past its
      edge, `PUSH_DEPTH`) they're pushed back out the way they came (about 5 blocks, a little hop: `PUSH_SPEED` 0.9,
      `PUSH_LIFT` 0.35); deeper in (an ender pearl, a teleport) they're sent back to their last spot outside if it's
      within 64 blocks (`LAST_SPOT_RANGE`), else to the ward's own way out. Each bounce flashes the land ward's runes
      and streaks where they hit it (14 runes, 5 streaks) and plays a soft amethyst chime (volume 0.5, pitch 1.6), for
      that player only; no message. **Where:** the Colossus's cavern (its floor, the dome over it and the crater's
      throat down into it) and its passage out to the cave mouth's last covered row (the gully, the volcano's flanks and
      its crater's rim stay open); the Rat King's rat cave itself (its air and floor, not the tunnels into it; its way
      out the tunnel behind the cave's arrival spot); the Emberdactyl's **whole volcano from its foot** (its flanks, its
      path, the crest, the crater, the nest and its ledge; the cone's foot, `BASE_RADIUS`, lobed as the volcano's seed
      shapes it, `EmberVolcano.lobePhases`), up to 48 blocks over the rim (`ABOVE_RIM`) and from 16 under its ground
      (`BELOW_GROUND`); its way out the path's foot, 2 blocks outside (the user, November 9, 2026: "make the barrier for
      the Emberdactyl further out"; until then only its crater inside the crest, so a locked player could climb the path
      to the lookout, beside its ledge). The land round it stays open (the Cinder Wastes open earlier than the
      Emberdactyl), so you can look up at it on its ledge. **The Huntsman has no arena: he sleeps at home** [built
      November 18, 2026, not yet seen in-game] (`boss/huntsman/village/HuntsmanAsleep`, `HuntsmanVillages.wakesHim`,
      `HuntMob.isAsleep`; the user: "before he's unlocked he should be sleeping inside his home ... you can hear him
      snoring ... the moose sleeps and snores too ... a see-through ice window ... use blue soul lanterns ... magic
      protects his house while he sleeps ... his spear alongside his igloo, his bow and arrow ... his throwing stuff on
      the floor, some arrows on the floor ... gone once he wakes up ... once [they] complete the quest all Huntsmen across
      the map are now in patrol mode"): with no player within 160 blocks of his yard whose Oracle quest is at or past
      his ("The Hunter Hunted": First Frost handed in; creative alone doesn't count), the keeper brings the pair asleep:
      him on his back on his bed of furs, the rug that fills his lodge's bedroom (the user, after seeing him half on
      the bed with his legs bent down past its end: "make him sleep on the floor ... just that carpet", then, November 19:
      "remove the beds from the Huntsman's home ... move the carpets up so it seems the carpets are his bed": the triple
      bed is gone, the rug runs all 6 rows of the bedroom, its head row pale fur; he lies flat, 4.7 blocks long, his hood
      on the pale fur; `HuntsmanAsleep.BED`), the Alpha Moose lying in its
      stall in the barn facing its door (`STALL`), **its eyes shut** (the user: "make sure his moose actually closes his
      eyes", then, November 19: "do a better job on the closing of the Alpha Moose's eyes": the first lid was the eye's
      own size, which the game's whole-pixel boxes made flicker against it): on bones of their own, `lid_l`, `lid_r`, a
      lid of fur a pixel bigger than the eye all round with a dark line of lashes across its lower half running past its
      corners and a heavy brow over it, hidden in its head behind each eye and slid out over it in its `sleep`
      (`d06_huntsman.LID_IN`, `LID_SIZE`, `LASH_*`, `BROW_*`, `alpha_moose.LID_OUT`; the Alpha Moose only, `lids` in its
      variant); both lie still (no AI, no fight), nothing
      hurts them but `/kill` ("Magic protects the Huntsman while he sleeps." over the hotbar to a player who hits one),
      each snores with every slow breath (`entity.huntsman.snore`, `entity.alpha_moose.snore`, two versions each, made by
      `tools/huntsman/sounds.py`; heard from his door and his yard, `HuntsmanTuning.*_SNORE_VOLUME`) and Zzz rise from
      their heads. Their `sleep` animations (`tools/rimefall/rimemobs/huntsman.py`, `alpha_moose.py`; the moose's fold
      found by a search, its front and hind legs touching under its belly out of sight). His bedroom's roof over the bed
      is clear ice (`tools/huntsman/igloo_designs/lodge_house.py` `_bed_window`) so you can look down on him from the
      roof (over the rug); the lanterns on the barrels either side of the rug's head are soul lanterns (and one more
      at its foot) so it never melts. His gear lies before
      his door (`HuntsmanAsleep.GEAR`, display entities tagged `dross_hunt_gear`): his spear (the planted spear) leaning
      on the lodge's front, his bow, his bola and four arrows on the snow, each his own at his size, 3D (the user:
      "his bow is that small, make a 3D model just for it": a plain bow item was a small flat picture), lifted off his
      model by `tools/huntsman/hunt_gear.py` (the bow 2.8 blocks tip to tip with its string, an arrow 1.8 long with its
      ice fletching, the bola, each of its pieces dropped onto the ground on its own so it
      lies flat on the snow, the user: "the bola needs to be flat on the ground, not floating"; preview `boss-previews/rimefall/huntsman/gear.png`) as block models shown only by block
      displays (`dross:hunt_bow`, `hunt_arrow`, `hunt_bola`, no item). Breaking a block of his village says "Magic
      protects the Huntsman's home while he sleeps." to a player he's asleep for (`BossGrounds.HUNTSMAN_ASLEEP_KEY`).
      **His lodge and the barn are warded while he sleeps** (since November 19, the user: "you shouldn't be able to go
      into the Huntsman's house or the moose's barn, or from the top at all, make barriers around that";
      `boss/huntsman/village/HuntsmanHomeWard`, one of `boss/BossWards`' wards): each a box of its template's footprint
      (the barn with its corral), from 10 under his yard to 48 over it, so a player he's asleep for who walks in at a door,
      climbs onto a roof or drops onto one is bounced out like the other arenas (a push, or sent back to their yard);
      his yard and the gear before his door stay open. Not in creative, like every ward.
      **The first time a player near has reached his quest** they wake onto their patrol (the moose at its start, him in
      the saddle), his gear gone; they never sleep again, so once you've reached him every Huntsman you come near is out
      on patrol. A sleeping pair still fights nobody locked (Rimefall is locked for them until the Rat King anyway).
      `/dross goto lair huntsman` says he's asleep when he is for you. Headless: `HunterVillageWorldGameTest` (asleep on
      his rug, the moose in its stall, his 7 things, unhurt, then woken onto the patrol with his gear gone),
      `HuntLockGameTest` (`wakesHim`). `/dross goto lair
      ratking` lands inside the cave's ward, so a locked survival player is bounced straight into the tunnel.
    - **Protected boss homes** [built November 9, 2026, not yet tested in-game] (Boss area, `boss/BossGrounds`; the user:
      "protect all the blocks in the bosses' structures, saying 'Magic protects this block', and putting extreme mining
      fatigue while you mine it, like mining fatigue 99"): a player who hasn't beaten that boss yet (`BossGrounds.hasBeaten`:
      since November 22, 2026 they've beaten it the moment they hold its advancement, Set in Stone, Down the Drain, The
      Hunter Hunted or Wings Clipped, whatever their Oracle quest says, the user: "once you defeat the boss you should be
      able to break the boss lair, not when you go back to the villager"; or their Oracle quest is past it or on it and
      done) can't break the blocks of a boss's home in the Dross: the Colossus's
      lairs (the volcano within 10 blocks of its cone's foot, from 16 under its cavern's floor to 12 over its rim:
      `LairWard.protects`), the Rat King's whole sewer (every piece of the `dross:rat_cave` network: its grand
      entrance, royal road, tunnels and the cave with his nest and hoard; the regular sewers aren't), the Huntsman's
      villages (the `dross:huntsman_village` structure; the regular Frostfolk villages aren't) and the Emberdactyl's
      volcanoes (the cone and out 16 blocks past its foot, its pools and crust: `CraterWard.covers`). Starting to mine
      one is **like mining bedrock** (since November 22, 2026, the user: hitting the ground by accident in the Rat King's
      and the Huntsman's fights "gives me the slowing effect right away"; until then Mining Fatigue 99, which also slowed
      every swing of their sword): no cracks, no progress, nothing slowing them. Each player's game is sent the protected
      shapes within 32 blocks of them (`BossGroundsMessage` on the quest channel, every 10 ticks when they change:
      `GroundsShape` boxes, the structures' pieces cut to each chunk, and the lairs' and volcanoes' rounds, the very
      shapes `LairWard.protects` and `CraterWard.covers` test), so it never starts to crack one or breaks one that
      flickers back (`boss/client/BossGroundsClient`). "Magic protects this block." over the hotbar (pale blue,
      `DrossColors.BOSS_GROUNDS_TEXT`, at most every 2 s) comes only once they've kept at one for half a second
      (`MESSAGE_AFTER_TICKS`; a stray hit shows nothing); a break that gets through anyway is cancelled. **Explosions** (TNT, creepers, a boss's blast) never break them
      (since November 18, the user's TNT rule: a boss's home's blocks stay unless the player who lit it has beaten that
      boss; the hub's always). **The hub** too (since November 18, the user: "the hub gets 'Magic protects this block'
      for breaking too"; `BossGrounds.isHub`: its footprint from 4 blocks under its ground up): nobody but creative or
      spectator players breaks a block of it, the same way, and no explosion breaks one. Creative and spectator players, and players who have beaten that boss, aren't stopped (so the
      Rat King's hoard and the Emberdactyl's gold can be dug once they're beaten). Placing blocks isn't stopped. Test
      arenas, showcases and the `arena` volcano aren't protected.
    - **The Rat King's snores down his pipes** [built November 9, 2026, not yet tested in-game] (`boss/ratking/lair/
      RatKingSnores`, numbers `PIPE_SNORE_*` in `RatKingTuning`; the user: "I should be able to hear the snoring from
      the outside of his cavern while I am in the Rat King pipes; it gets louder to its regular volume as I get closer"):
      while a cave's king is asleep (or hasn't appeared yet and isn't beaten), everyone inside his sewer's network (its
      shaft, tunnels, junctions and cave) hears each of his snores from the way of his nest, as loud as his own on the
      nest (0.7) within 4 blocks, then (4 / distance) ^ 0.6 of it (16 blocks about 0.30, 48 about 0.16, 100 about
      0.10), never under 0.06, a little deeper far off (pitch 1 down to 0.88); sent to each player 2 blocks from them
      towards him, so it comes from his way. On his nest he snores himself (each sleep loop, `kingSnores`, also for
      anyone within 16 blocks of him); before he's there (he appears for a player within 48 blocks of his nest) the
      snore comes from the nest on his sleep loop's beat. A player down the shaft hears this, not the grand entrance's
      rim snore (that's for the surface round the pipe).
    - **The Silverwood Giant** [built November 9, 2026, not yet tested in-game] (Boss area, `boss/giant/`; every number
      in `GiantTuning`; entity `dross:silverwood_giant`, a working name): the Silverwood Forest's new mob, in place of
      its zombies and skeletons (the user, November 7: "zombies and skeletons leave the Silverwood Forest"; a giant
      warrior like the Odyssey's Laestrygonians, who hurled boulders at Odysseus's ships, **not the Cyclops**). About 4.5
      blocks tall (its hitbox 1.8 x 4.4), its eyes glowing electric blue.
      - **Its looks** (`tools/forest_giant/build.py`, three members of one tribe sharing one body and face,
        `giantkit/`; previews `boss-previews/silverwood/mobs/forest_giant/`, `index.html`), **no armour on any of
        them** (the user, November 18, 2026: "no armor on the Silverwood giants please, have a giant tree instead of a
        spear, a rock, and then no armor, just hands"): **G1 the Boulder-Hurler** (wild hair and beard, a bare scarred
        chest with woad chevrons, a war-kilt of hide, bone and bronze arm-rings, a boulder on his shoulder: his weapon
        the rock; the spear across his back gone), **G2 the Brawler** (was the Hoplite: shaved sides, a ridge of hair
        down into one long braid tied with a bone ring, a beard in two braids, woad chevrons down his bare chest,
        leather thongs round his wrists, a hide kilt; nothing in his hands, he fights with his fists), **G3 the
        Tree-Bearer** (was the Old Warrior: the forest grown over him, no armour or cap: long grey hair with moss on
        his crown, a mossy beard, a cloak of hanging moss, Silvermoss and a silverwood shoot on his shoulders, glowing
        Stormvine, roots up one shin; a **whole uprooted silverwood tree** carried over his right shoulder, gripped
        just above its clump of earth and roots, its trunk resting on the shoulder and its crown of silverwood leaves
        behind him, about 3.5 blocks long: `g3_treebearer.tree`). Round 1's G2 and G3 are archived in
        `giantdesigns/round1/` and `boss-previews/silverwood/mobs/forest_giant/round1/`. **All three are in the game**:
        each new giant (a spawn, its egg, `/summon` without a `Look`) wears one at random, each as likely
        (`SilverwoodGiant.finalizeSpawn`); `/summon dross:silverwood_giant ~ ~ ~ {Look:"brawler"}` (ids `hurler`,
        `brawler`, `treebearer`) picks one, saved as `Look`.
      - **Its animations** (`tools/forest_giant/mobs.py`, the Rimefall kit's IK, checked for clipping and the floor
        every 0.1 s; `animation.forest_giant.<name>`, one file per look): idle, walk, run, warn, smash, sweep, stomp,
        throw, hurt (no death: it dies the way Minecraft's mobs do, tipping over and flashing red, the user's choice
        of November 18, 2026 between that and a death of its own; `moves.death` is kept, unused). **No clipping**
        (the user, the same day: "make sure the models have no collisions and weird stuff"): every move of every look
        passes the check (no arm into the body or head, no weapon or rock into the body, head or legs, nothing under
        the floor; checked every 0.05 s while fixing, `mobs.py` every 0.1 s). What changed for it: the sweep winds up
        in front of its left side as its chest twists away (across its chest the arm met its beard), lower, its head
        turned away from the arm; the smash's head bowed and turned away from the raised arm, G3's tree swinging up
        over the top and down (never through its shoulder), its blow and the way back up higher and further out; the
        throws' heads down under the arms, the rock's follow-through out to its side, G1's hands wider round its
        boulder, his arm keeping its rest pose while it only steadies the boulder, the new boulder torn out further
        from his foot; the neck slimmer at its foot (a raised arm's shoulder met it); G1's wild locks shorter. **Its kilt**
        (the user, November 25, 2026: its "shorts" rose too high when it stomped, "it looks unnatural": the whole
        front of the kilt was one flap that turned as far as either thigh, so the half over the standing leg flew up
        too, 65 degrees at the stomp's top): four flaps, front and back, its left half and its right
        (`props.kilt_bones`), each lifting only as far as its own leg needs, until lifting more stops helping, never past
        its thigh's own turn (`motion.lift_kilt`; the stomp's raised side about 36 degrees, the other side down until it
        crouches), evened out over a fifth of a second (`smooth_kilt`); the check holds each half off its own leg
        (where a raised thigh's top meets the strips under the belt it may touch them, at most 2.5 units, hidden by the
        strips: `KILT_ROOT`). Its walk
        and run play as fast as it really moves (`boss/SteadyController`). **Its sounds** (`tools/forest_giant/sounds.py`,
        original: its voice made with the Huntsman's voice synthesizer for a mouth far bigger than a man's, the rest with
        the Rat King's synthesizer): grumbles, the warning's huff and stamp, a roar, hurt, death and its fall, heavy
        footsteps, the smash, sweep and stomp, the throw's heave, the rock torn out of the ground, the boulder's crash
        (`entity.silverwood_giant.*`; `boss-previews/silverwood/mobs/forest_giant/sounds/index.html`).
      - **Neutral, with patience** (my numbers): walking or running past it does nothing. A survival or adventure player
        who stays within **7 blocks** (`PATIENCE_RANGE`) is **warned after 4 s** (`WARN_TICKS` 80: it turns to stare,
        its eyes flare, it huffs and stamps) and **attacked after 8 s** (`ANGER_TICKS` 160); moving off calms it, the
        count draining twice as fast as it builds (`PATIENCE_DRAIN` 2). Hit it and it fights back (a mob too); it never
        starts a fight with another mob, nor with another giant (unless the Rage Wand sets them on each other). Its
        anger runs out after 25-35 s even mid-chase, and it gives up a chase 24 blocks (`CHASE_LEASH`) from where it
        began and walks back (the moose's way). It's slow (about 1.3 blocks a second wandering, 3.5 running; a player
        walks at 4.3), so you can always get away.
      - **Strong** (my numbers): **100 health**, armour **12**, toughness **4**, knockback resistance **0.85**, speed
        **0.2**, steps up a block, **18 XP**, no drops. Its blows (in half-hearts): the **smash** 10 (5 hearts; an
        overhead blow, everything within 2.2 blocks of where it lands: G1's fist, G2's shield, G3's club), the **sweep**
        7 (a backhand in a 160-degree arc out to 4.5 blocks, knocking you away to its left), the **stomp** 6 (everything
        within 4 blocks thrown about 3.5 blocks up; far likelier with two or more round it), and the **boulder** 8
        (`dross:giant_boulder`, `GiantBoulder`: a mossy lump of Cragstone torn up and hurled at 8-28 blocks, **only at
        the one it's angry with**; it never places or breaks a block and never hits a giant; **only G1, the
        Boulder-Hurler**, since November 18: the user, "only the one that spawns in with one, not the tree and regular
        dudes, they have their own attacks"; `SilverwoodGiant.throwsBoulders`). Smash, sweep and stomp
        are picked by weight (45 / 35 / 20, the stomp 120 with two or more in reach). It dies the vanilla way (tips over,
        flashing red, a puff of smoke; its own death cry with its body's crash in it); it despawns like any monster.
      - **Where** (`SilverwoodGiants`; the monster list in `tools/terrain/worldgen.py`, Dimension's): weight **40** in
        the Silverwood Forest's monsters (endermen 10, witch 5; zombies, zombie villagers and skeletons gone), always
        alone; a natural spawn only in the Silverwood Forest, on the ground, in any light, never in a fluid, never on
        Peaceful, **never within 62.5 blocks of another giant, nor while 4 stand within 128 blocks** (`SPAWN_SPACING`,
        `SPAWN_AREA_CAP`; 96 apart until November 19, then 64), **never within 96 blocks of the hub** (128 until then)
        (`HUB_CLEARANCE`), and only with **5 blocks of open air over the 3 x 3** round where it stands
        (`SPAWN_HEADROOM`): a few roam within sight of you (measured in the game: 5 within 128 blocks).
        Those rules, not the weight, set how many there are. Spawn eggs and commands skip them.
      - **Its spawn egg** ("Silverwood Giant Spawn Egg", after the Cinder Hermit's in the spawn eggs group; an ash-grey
        egg with the Dross's blue spots, `DrossColors.SILVERWOOD_GIANT_EGG_*`), also the icon of "Giant Slayer".
      - **`/dross showcase silverwood_giants`** (World site's `command/SilverwoodGiantShowcase`): the three looks frozen
        in a row in front of you on Silvermoss, facing you, a silverwood post and a sign before each; `... silverwood_giants
        <animation>` (chat buttons; idle, walk, run, warn, smash, sweep, stomp, throw, hurt, death) plays it on all three
        with its sounds; right-click one for its next; running it again replaces the row; only `/kill` hurts them.
    - **Test commands** (cheats on): `/dross quest status` shows the Oracle's quest too (its number, id, name, state,
      kills, and the marker); `/dross quest reset` clears it with the rest; **`/dross quest skip`** finishes the step
      you're on (a waiting or going quest completed with its own advancement, never a boss's, which only the kill
      grants; a done one handed in) and the next quest is waiting (on the last one it grants "Defeat the Dross", no
      fireworks); **`/dross quest set <quest>`** jumps you to that quest by its id (tab completion lists them, in
      order), waiting, nothing counted, no advancement changed: its land or boss stays locked until you've heard its
      offer from the Oracle.
    - **Adding a quest for a new boss** (`OracleQuests`' javadoc, and the `quest-builder` agent's file): two entries before
      "Defeat the Dross": a kill quest scouting the boss's land (its tag in `tags/entity_types/oracle/`, entries
      `"required": false`; it opens the land if the land is new), then a boss quest named after the boss's advancement,
      with a new `OracleBoss`; their lines in `en_us.json`, the kill quest's advancement JSON and the chain's parents.
      The boss implements `DrossBoss.lockedAs` for its home one, and adds a `BossWards.Ward` if its arena is warded.
    - **Headless tests**: `quest/oracle/OracleQuestGameTest` (every line, advancement and kill tag there and the chain
      following the list; the story grants "The Oracle's Plea"; kills count only on their quest, a wolf's and a risen
      undead's for their owner, a calf not where grown beasts are wanted; a boss quest done at once or when its
      advancement is earned; "Defeat the Dross" and its fireworks; the lands and bosses following the quest, creative and
      spectator exempt; a save and load; `reset`, `skip`, `set`); `villager/SurvivorTalkGameTest` (the Oracle's quest
      lines and the Seeker's lore lines, the off hand and sneaking doing nothing, the Seeker's three Colossus jokes in
      turn while its quest is going, the Oracle's 7 lines for an old friend in turn once all is done);
      `dimension/ward/LandWardGameTest` (Slowness V, Mining Fatigue V and Hunger II and the line, again after 20 s, none in creative, in
      Silverwood or in the Overworld, the same high up and deep down, lifted at once, the land letting go once it
      opens, the sewers reading as Blightwood); `boss/BossLockGameTest` (a lair Colossus refuses a locked player's blow,
      arrow, wolf and risen zombie, never targets them, doesn't count them; a summoned one is hurt by them; a cave's Rat
      King sleeps through a locked player and their hit; the wards push and send back a locked player, never an allowed
      or creative one), `boss/lair/LairLockGameTest` (no rise for a locked player; the cavern ward's shape),
      `boss/ratking/lair/RatCaveLockGameTest` (a locked player bounced into the tunnel behind the arrival spot),
      `boss/huntsman/HuntLockGameTest` (a village's pair ignores a locked player and their blow, fights one whose quest
      has reached it), `boss/emberdactyl/EmberLockGameTest` (rests on through a locked player; the crater ward's shape
      from the seed alone, the ledge and the path's foot outside it); `boss/giant/SilverwoodGiantGameTest` (its stats and
      looks, walking past safe, lingering warned then attacked, fighting back, the leash, a boulder only when angry, its
      spawn rules, three kills finishing "The Forest Giants", the showcase); `dimension/DrossSpawnsGameTest` (Silverwood's
      lists: since November 18 only the giant, alone, and the lone moose, rare; nothing else).
    - **Left for later** (the user): the trader's pre-Dross quests (their own revamp later); the Ragged Seeker's side
      quests (he keeps his lore lines and his boss jokes); rewards for the quests; the bosses' trophies unlocking a final boss; the sleeping
      king's lore; where Deathforged books and Necromancy souls come from now that only the Gravecrags have zombies and
      skeletons; a passive Dross animal for food.

20. **The Blightwood trickster candidates** [built: the looks only, for the user to pick from; not yet looked at in-game]
    (Boss area, `boss/trickster/`; World site's `command/TricksterShowcase`; the user, November 26, 2026: "the new ... mob
    ... a scarecrow or something else that hides within the fields or clones of itself and attacks, laughs ... it can be
    a ninja mushroom ... create 15-20 different designs ... then create a showcase", "make an in-game showcase"; first
    said for Rimefall, then "the poison one ... Blightwood"; the CurseForge page calls it "a new boss ... a trickster that
    hides in the fields"). Working id `trickster`. Eighteen ideas, each with a title in the Plague Necromancer's court,
    a field it haunts and a big moment (the user's grandeur rule), plague colours, in three groups: **scarecrows** 1
    Rotgrin (the Laughing Blight: a scarecrow hopping on its pole, a grin of poison light), 2 Jack o' Rot (a carved
    rotten gourd head), 3 Old Three-Faces (four arms, three faces), 4 Longshanks (on stilts), 5 The Empty Coat (a
    floating coat with nothing inside), 6 The Flock (a scarecrow made of crows); **field mimics** 7 Grinning Cap (a
    giant Blightcap), 8 The Haystack King, 9 Prince Thistle (dead weeds), 10 Stumpgrin (a rotten stump), 11 Stalk Wraith
    (dead grain stalks), 12 Mother Straw (a corn dolly hung with little dolls); **tricksters** 13 Blight Shinobi (the
    user's ninja mushroom), 14 The Rot Jester, 15 The Mirror Crone (a witch who shatters into copies), 16 The Grey Mare (a
    mummer's horse skull under a sheet), 17 The Marionette (on strings of mycelium), 18 Count Corvus (a crow in the
    scarecrow's coat). Made by `tools/trickster/` (its README; `trickkit/` on top of the Blightwood, fire and Rimefall
    kits; designs `trickdesigns/tNN_*.py`; written by six agents in parallel, the user's request); previews
    `boss-previews/blightwood/trickster/` (`index.html`). In the game: `dross:trickster_candidate`
    (`TricksterCandidate`, frozen like the Blightwood candidates: only `/kill` hurts it; right-click: its name on the
    action bar, its title and idea in the chat). **`/dross showcase boss_designs trickster`** (`command/TricksterShowcase`):
    a dead field (Sporeloam, coarse dirt, podzol) with a dirt path, the three groups one after another, each opening with
    signs on hay bales, the candidates either side facing the path with a hay-bale sign each, rows of ripe wheat along
    the far edges, a [go] button per candidate in the chat (its hover gives the idea). Showcase-only (Project summary).
    Headless test `boss/trickster/TricksterShowcaseGameTest`.
    - **Round 2** [built November 26, 2026, not yet looked at in-game] (the user's picks of round 1 the same day: "keep
      13 as a regular mob and 16 as a mob and 18 as a mob. i like 5 as the boss idea but include more scarecrow ideas,
      remove the other ones"): **the boss is No. 5, the Empty Coat**, now 5A, with six versions folding in more
      scarecrow (written by three agents in parallel from 5A's module): 5B The Straw Coat (straw bursting from its
      collar, seams and stuffed gloves, a straw hat), 5C The Sack Coat (a burlap sack head with a stitched grin floating
      over the empty collar, floating gloves gripping a scythe), 5D The Hanged Coat (the classic scarecrow on its pole
      and crossbar, but empty), 5E Scarecrow King (bigger, a straw mane, a crown of sickle blades, a scythe sceptre, a
      long train), 5F Patchwork Coat (sewn of scarecrow rags, a sackcloth hood, a pitchfork), 5G Coat of Crows (crows
      perched all over it); **regular mobs**: 13 Blight Shinobi, 16 The Grey Mare, 18 Count Corvus, as they were. The
      gallery's groups are now "The boss" and "Regular mobs" (a module's `LABEL`, `5B`; its `NUMBER` its place, 5.1).
      Round 1's other fourteen are archived: `tools/trickster/trickdesigns/round1/`,
      `boss-previews/blightwood/trickster/round1/`.
    - **The boss: the Lord of the Flock** (code id `trickster`; his whole design, fight and numbers are
      `tools/trickster/BOSS_PLAN.md`, the source of truth: read it before changing him). **His fight's round 2**
      [built December 16, 2026, overnight, on the branch `trickster-designs`; headless tests pass; not yet tested
      in-game] (the user's picks of December 16 from twelve ideas, M1-M12: "M1 and M4 M5 M6 M7 ... 1 bomb when he is in
      stage 1 and 2 and stage 3 all 3 ... M11 M9"; "maybe 350 health and crows go only on the real one"): **350
      health** (300 before); **his three laughs in time with their sounds** (the user: "his laugh animation needs to
      match the sound of his laugh"): `laugh_whisper` with laugh 4 (his opening), `laugh_rising` with laugh 1 (stage 2),
      `laugh_manic` with laugh 3 (stage 3), each syllable read from the shipped sound file
      (`tools/trickster/trickmobs/laugh_beats.py`; the user, December 16, on `laughs.html`: "all 3 sounds are good with their
      animations"); in the clone moves **the crows sit only on the real one**; new moves:
      **M1** the scythe boomerang (`dross:trickster_scythe`, `TricksterScythe`, its own model), **M4** dead corn rising
      round him and him stalking through it (`dross:blight_corn`, `BlightCornBlock`, `TricksterCorn`), **M5** a fake
      laugh, **M6** scarecrow posts (him and his clones hanging on posts, `TricksterPosts`: block displays of his home's
      post), **M7** his gourd bombs (one in stages 1-2, all three at once in stage 3, `lob3`), **M9** the crow torrent
      (his coat ripped open, crows pouring out), **M11** the Last Laugh; nine new sounds (2 versions each; the user's
      picks, December 19, 2026: the scythe's throw 1 and hit 1, the corn rising 2, rustling 1 and withering 1, the fake
      laugh both, the posts 2, the torrent 2, the Last Laugh's split 1; every version of his and his crows' sounds that
      wasn't picked is gone from the mod, about 0.75 MB). **His home, the Rotting Field** (the user: "a dead rotting crop field ... the
      scarecrow in the center ... make a showcase"; `boss/trickster/home/`, `tools/trickster/field.py`, template
      `data/dross/structures/trickster_field/rotting_field.nbt`, previews `boss-previews/blightwood/trickster/home/`): a
      57 x 57 field of dead corn, a broken fence, a collapsed shed, a dry well, six decoy scarecrows and his post in the
      middle (stripped dark oak logs, a crossbar of three dark oak fences a block in front of them, 3 blocks up: the post
      his animations are fitted to), Blightwood's second boss on the boss-site planner (`BossSites.TRICKSTER_FIELD`, one
      in every group of 3 Blightwood patches, never the Rat King's), built with the land; he hangs dormant on his post,
      locked behind his Oracle quest at home like every boss (`lockedAs`, `BossGrounds`), back on his post at his reset,
      beaten for good. **His quest**: "The Lord of the Flock" (`the_last_laugh`), since December 19, 2026 after the
      Emberdactyl's (the user: "this boss is going to be after the Emberdactyl, not after the Rat King"): Wings Clipped >
      The Last Laugh > Defeat the Dross; its challenge advancement **The Last Laugh** ("Silence the Lord of the Flock.",
      its icon L1, his hat with a crow on its crown, 32x32, `dross:last_laugh_icon`, `tools/icons/advancement_icons.py`).
      In every line he's "it" (the user: "call him an it"); the Oracle and the Ragged Seeker's lines are the user's edits
      (en_us.json, `dross.oracle.the_last_laugh.*`, `dross.seeker.the_last_laugh.*`). Commands: `/dross showcase trickster_field`, `/dross boss arena
      trickster`, `/dross goto lair trickster`, `/dross showcase boss_animations trickster` (every animation). His
      animations' page: `boss-previews/blightwood/trickster/animations/index.html`, and `laughs.html` there plays each
      laugh with its sound. **Checked in the game by a camera script** (December 17, 2026: every new move driven at a
      dummy golem and photographed; all of them work), and two fixes from it: woken on his post he stays hooked on it
      until his wake's `free` moment, then floats a block off it (`Trickster.tickPostDrift`, `TricksterTuning.POST_DRIFT`)
      before his crows bring his scythe (at the post his hat went a third of a block into its logs as he took it, a crow
      half a block during his laugh: measured with the animator's post check); and the thrown scythe ends at most 0.4
      blocks under its target's middle (`SCYTHE_OVERSHOOT_DIP`; thrown from 4 blocks up, it carried on down its line into
      the ground just past its target).
      **Round 3** [built December 17, 2026, not yet tested in-game] (the user's look at round 2, the fight only: the quest
      and the field's spawning left as they are, "don't spend time on them"; BOSS_PLAN.md, "Round 3"): his clones never
      attack (`CLONES_ATTACK`; the Last Laugh's copies still do); in the Field, once he has healed 24 (or after 8 s), or
      the moment a clone is hit, every clone bursts into a cloud of poison on the ground (`Trickster.poisonField`);
      a new stage 2-3 move, the line of crows (`CROW_LINE`, `crow_line`: a straight stream of crows out of his sleeve
      that knocks you back and flies back into his coat, `PlagueCrow.Mode.LINE`; since December 18 straight through
      your middle, never tilted up over someone close in, `CROW_LINE_LOW`); he laughs only at the stage lines (no
      laugh starting the Field or the Posts on his own, no giggle in his idle sounds); the Posts without wooden posts
      (they hang in the air, `POSTS_WOOD`), 4 clones in stage 2 and 8 in stage 3; and `/dross showcase boss_animations
      trickster row` (a copy for every animation in rows, each playing its own over and over, `Trickster.loopShowcase`).
      **His boss bar** (December 18, 2026, the user: "use the updated boss bars now that I have the 3 versions"): the
      user's three drawn looks, one a stage (his head under his hat on the crossbar; his crows come; his eyes burn red),
      `tools/trickster/bossbars.py` writing `textures/gui/trickster_bar.png` and the generated `boss/client/TricksterBarArt`,
      the bar renamed `boss.dross.trickster.bar.stage<n>` as his stage changes, drawn by `boss/client/DrossBossBars`;
      `/dross showcase bossbars trickster` (`TricksterBarShowcase`) shows the three.
      **Round 4** [built December 18, 2026, not yet tested in-game] (the user's look at round 3, the fight only;
      BOSS_PLAN.md, "Round 4"): in the Field and the Posts his crows circle over you and sit on nobody, flying home to
      him once it's over; a clone you hit pops alone into a poison cloud where it stood (the Rat King's `PoisonCloud`),
      the rest standing on; the stalk is 2 rounds, he has no scythe while he circles in the corn, in stage 2 every corn
      after his first he stalks faster, and in stage 3 two clones stalk with him (hit one: its poison cloud); bombs by
      stage, 1, 2 (the new `lob2`) and 3; asleep on his post and dead, his glowing green is the dead corn's hay beige
      (lighting up green as he wakes), and in stage 3 it turns blood red over his laugh, with his clones', his crows'
      eyes, his thrown scythe and gourds (his poison stays green): `tools/trickster/looks.py` makes those textures
      from mobs.py's and crowmob.py's (both run it), preview `boss-previews/blightwood/trickster/looks.png`.
      **Kept** (the user, December 19, 2026): the Last Laugh and the fake laugh stay in the fight; the stage 3 poison ring
      has no gaps. **His tears** thinner (the user's pick T1, `t05_g7_weepingleer.py` `TEAR_*`). **His spawn egg**: F2-2
      (his hat, a crow on its brim, his sack face with green eyes, tears and grin, his coat's popped collar; drawn by
      `tools/eggs/trickster_eggs.py`, white tints). **The page art** (`tools/icon/draw_page_art.py`): his CurseForge card
      `curseforge/boss_lord_of_the_flock.png` (THE TRICKSTER, green; THE LAST LAUGH, stage 3 red; no scythe), every two-
      figure card on the thirds, the thank-you banner in three equal biome stretches (him hovering behind the Rat King),
      his head (30% bigger, tilted up 5 degrees) on the banner's Blightwood box, and his head as the mod's icon
      (`curseforge/dross_icon.png`) and its logo in the mods list (`dross_logo.png`, `tools/icon/draw_icon.py`).
      **His trophies** [built December 19, 2026, not yet tested in-game] (`boss/trickster/trophy/`; the user's picks of
      fifteen candidates, `tools/trickster/trophies.py`, previews `boss-previews/blightwood/trickster/trophies/`):
      `dross:trickster_trophy`, five designs in the order of his fight: **1 Hanging Asleep** (dormant on his post over the
      dead corn, his glow the corn's beige), **2 Tornado of Crows**, **3 The Split** (the Last Laugh: eight of him in an even
      ring halfway up the block, each in another move, all facing out; each copy's middle at a seeded height 0.25-0.75 of
      the block, no two alike, a copy 0.15 or more off the middle keeping both neighbours on its side, a second one under
      the middle near the far side from the first, any two at least 12 units apart, `SPLIT_*`; its four sides
      `candidates/sides/trophy_12_the_split_sides.png`), **4 The Fallen Coat** (his death, the coat heaped under his snapped
      post, crows pecking), **5 The Harvest**. **Baked, not posed** (The Split holds over 8,000 boxes):
      `tools/trickster/trophy_game.py` puts every box of a candidate's scene where the scene puts it, as one box with its
      own turn and its texture spots (each checked: its corners where the scene's are, to a thousandth of a unit), a still
      model a design (`geo/block/trickster_trophy/design_<n>.geo.json`) and one for each layer of only the faces that show
      in it (`_glow` full-bright, `_overlay` lit by the world: asleep, `_clear` see-through: his lantern), with their
      textures, and the generated `TricksterTrophyModels`; no animation (an empty animation file). Otherwise the other
      trophies' rules: placed facing you, right-click cycles 1 > 5 (a click, a rustle of corn, a puff of his green),
      drops itself with its design, never burns, blast-proof; the item shows the figure. Beating him gives each victor
      **No. 1** (`TricksterTrophies.DROP_DESIGN`, with "The Last Laugh"). Dross tab: after the Emberdactyl's.
      `/dross showcase trophies trickster` places the five in a row.

## Terrain v1 [built, branch `terrain-v1`]
The user's request and answers (October 2026), kept as a record. Built in stages on branch `terrain-v1`, each checked headlessly and committed; the user play-tested it twice and their feedback is built in. The full report, every choice made and the in-game checklist are in `TERRAIN_REPORT.md`; the design now lives in The plan (steps 1, 4, 5 and 8) and the Areas table.

**The request:** replace the superflat Dross with real terrain (Twilight Forest feel, own character): rolling land, rocky cliffs and outcrops where they fit, a mountain area. Surface only (no caves, carvers or aquifers). Always night, electric blue identity: blue-tinted fog and sky, blue accents (colours from `DrossColors`). Every biome gets its own original plants, ground cover and blocks. Keep the current mob spawn rules in every biome. Tuning numbers (hill height, cliff frequency, mountain height, tree density, ore amounts...) are labeled constants.

**The user's answers:**
- **Biomes about 400-800 blocks across** (Nether Scar: smaller patches). **Small ponds only** (dark water in Silverwood, murky in Blightwood, frozen in Rimefall); no seas or rivers.
- Six biomes: **Silverwood Forest** `dross:silverwood_forest` (the main biome, dense and dark, silverwood trees with Stormvine; it surrounds the hub), **Cinder Wastes** `dross:cinder_wastes` (volcanic: basalt, magma, ash, small lava pools; future home of the Fire Necromancer), **Blightwood** `dross:blightwood` (rotten and fungal: giant decaying mushrooms, mycelium, sickly fog; future home of the Plague Necromancer), **Rimefall** `dross:rimefall` (frozen: packed ice, snow, frost-covered dead trees; future home of the Ice Necromancer), **Nether Scar** `dross:nether_scar` (patches where the Nether bleeds through: netherrack, crimson and warped fungi, soul sand), **The Gravecrags** `dross:gravecrags` (the mountain area: high rocky peaks and cliffs, peaks about y 230-260; future home of the Earth General).
- The hub (the Shattered Spire at 0,0) sits properly on the terrain: footprint levelled, edges blended like a staircase (at most 1 block per step), the 48-block safe zone still works, arrivals land correctly, never in the Gravecrags.
- **The two survivors** (never call them guards, in code, names or text): **the Blind Oracle** (skin 8, the **mentor**) and **the Ragged Seeker** (skin 3, the **student**), spawned at the hub. They walk around together, in and around the spire and out of its front gate, never more than **20 blocks outside its walls**. Exactly like the trader, they can be hit and knocked back but never die (at half health they heal and pop back to their spot), and hostile mobs ignore them. No trades.
- `/dross goto biome <name>` teleports you to the nearest example of each Dross biome (`silverwood_forest`, `cinder_wastes`, `blightwood`, `rimefall`, `nether_scar`, `gravecrags`).
- **Later (October 17, 2026): the Nether Scar biome was removed** at the user's request ("can we remove the nether scar as a biome as well"). Its land went to the biomes round it (each place gets the biome its heat and rot say; no other border moved), `/dross goto biome nether_scar` is gone, and its four blocks (Scarred Netherrack, Scar Roots, Soulwick, Scar Vent) are kept as building blocks only. The answers above are kept as a record.
- Top-down previews of a generated area (height and biome maps) in `terrain-previews/`.

**Blocks** (all original textures, drawn by `tools/terrain/`): Duskstone (the Dross's base stone), Duskstone Coal Ore, Duskstone Gold Ore (drops gold nuggets like nether gold ore), Stormite Ore (Stormite Shard: glowing blue crystal, for special arrows and the Great Mystic Bow later), Moonsilver Ore (Raw Moonsilver, Moonsilver Ingot: a pale metal for anti-undead gear later); silverwood log, wood, stripped log, stripped wood, planks, leaves, sapling; Stormvine (glowing electric blue vine on silverwood trees, decoration only); Silvermoss, Glimmer Fern, Wispbloom (Silverwood Forest); Ash, Ash Layer, Charred Log, Emberweed, Cinder Vent (Cinder Wastes); Sporeloam, Blightcap Block, Rotting Blightcap, Blightcap Stem, Gloomcap, Sporepod (Blightwood); Hoarfrost, Frostbitten Log, Frostbloom, Icicle (Rimefall); Scarred Netherrack, Scar Roots, Soulwick, Scar Vent (Nether Scar; kept as building blocks since the biome was removed on October 17, 2026); Cragstone, Storm Lichen, Crag Thistle (Gravecrags). Creative tab: the blocks go at the end of group 1 (blocks); the ore materials form a new group 7, "Materials", after the enchanted books.

**Round 2: the user played it (October 12) and asked for:**
- **Nether Scar:** the glowing cracks look too busy: calmer, irregular cracks, in patches mixed with plain netherrack. Fog and the survivors' skins: good. Rimefall: fine as it is. No Gravecrags plateaus.
- **Both survivors are "he"** (the Blind Oracle too) in lines, code comments and docs.
- **Blightwood blends in** with the rest of the Dross: recolour it (only the look, the same amount of mushrooms) to poison and decay, "dead and decay, not just dead": **poison green** first, a couple of **decaying reds**, some **beiges**.
- **The Cinder Colossus gets a lair in the Cinder Wastes** (boss area): a round **domed cavern with a skylight**, about 40 blocks across, carved into high ground, ceiling about 22-25 blocks up (its lava lobs peak about 14 blocks above the floor), entered by a tunnel that slopes down from the surface and then runs straight in. **Where:** from the hub at 0,0, find the nearest Cinder Wastes in **three directions**; of those three, use the one **furthest from 0,0**. The Colossus **rises when a player walks in**; after it's beaten it rises again for the next player who walks in **10 minutes** later (a stand-in: the user will add a "boss revive" feature later). `/dross goto lair colossus` goes there (rule 9).
- **Cinder Wastes spawns:** no zombies, skeletons or other mobs there for now; the Colossus's **stone golems** spawn instead, and **lava golems** with a **1-in-5 chance near lava**. Keep them sparse: two more Cinder-only mobs will come later.

**Round 3: the user's second play test (October 12-13) asked for:**
- **The lair must feel volcanic** (it looked like "a regular hole in the ground surrounded by fences"): a volcano outside with lava outside it, a big cave-mouth entrance, an obsidian floor with magma, obsidian spikes hanging from the ceiling, lava below the battle floor, no lava ring at the edge.
- **The fight:** a roar that throws players back about 15 blocks at the first hit and every stage change; 4 minions on entering Cracking and 4 lava blobs on entering the Lava Core; the charge must close the gap from far away and run to where the player was; the user's move-chance table (no rock throws in the Lava Core); against Necromancy minions, summon half as many golems as risen undead and slam more when swarmed; fire behind every charge from Cracking on (half as long in Cracking). The user dropped: players-first targeting, backhanding minions, contact fire, the roar hitting minions.
- **Lava golems** about 1 in 5 of all the golems, still only near lava.

**Who owns what (additions to the table above):** Dimension (`dimension-builder`): the terrain (noise settings, density functions, the `dross:hub_falloff` density function type, biomes, surface rules, features and their Java classes, tree decorators), all the blocks and items above with their assets, tags, recipes and loot, `tools/terrain/`, `block-previews/`, `terrain-previews/`, the Dross sky/fog/light (`dimension/client`), and the biome-finding logic behind `/dross goto biome`. Portal: the hub fitted onto the terrain, plus a small hub-area API for the survivors. World site: `GroundFit` learning the Dross ground through block tags, and wiring `/dross goto biome`. Villager: the survivors. Enchantments: Necromancy never raises undead from hitting a survivor. Boss (round 2): the Colossus lair (site search, carving, the rise and 10-minute respawn) and the stone/lava golems as wild Cinder Wastes mobs. World site (round 2): `/dross goto lair colossus`. Dimension (round 2): the Cinder Wastes spawn list, the Blightwood recolour, the calmer Nether Scar cracks.

## Build order
Original build: 1. Dimension → 2. Portal → 3. World site → 4. Villager → 5. Enchantments → 6. Quest. Run `mod-tester` after each step.

**Status:** everything in "The plan" is **built and tested in-game**, including the whole early-game build below (October 2026). Two additions came after that test (they build, but weren't separately confirmed in-game): the trader sells the Guide Book to players who have "Enter the Dross", and he leaves a boat or minecart before teleporting home. Later additions, also not yet confirmed in-game: the Rift Chapel replaces the netherite hut in new worlds; a tribute held during your first right-click is taken straight after his speech; and players who finished the quest but have no Rift Key (and haven't entered the Dross) are told he can forge another. Then: the risen undead pack AI, the five-level Necromancy (with the one-time remap of old items), the Deathforged I–V anvil rules, and the chapel placed next to the village houses with a 3-wide path (the chapel itself was tested in-game; its new placement wasn't yet). Most recently (not yet confirmed in-game): the 10 trader skins and 10 shrine designs with `/dross showcase trader_skins` and `/dross showcase portal_shrines`, and the user's picks from them: the trader wears skin 2 (The Archivist), new worlds get the Fallen Cathedral as the Overworld portal site, placed 3,000–10,000 blocks from spawn on nearly flat ground with a staircase blend and whole-tree removal, and the Shattered Spire as the Dross hub. These passed headless checks in fresh worlds. After that: the trader's key-forging line points to his books, and the Weathered Letter is a 4-page story (both confirmed in-game). Then, also confirmed in-game: chat messages giving the site's and the trader's locations, `/dross goto cathedral` refusing before the site exists, risen undead dropping a target that died (the one-hit-kill bug), and Dross enchanted books showing only in the Dross creative tab. Most recently: GeckoLib and the Cinder Colossus showcase (step 8). Round 1's five designs were looked at in-game by the user, who picked No. 3 as the base; the user looked at round 2 (four variations of No. 3 with the three stages: dormant, erupted, lava core) and asked for round 3 (volcanoes and spikes grown into the back, darker, lava in the craters, a lean before the eruption); from round 3 the user picked 3G Saddleback and asked for changes (3H's horns, bigger back spikes, eruptions along the volcanoes, a deeper lean, a smoother walk), which were checked by a scripted in-game run but haven't been looked at by the user yet. Then the Cinder Colossus fight (step 8: three stages, six moves, two kinds of minion, temporary lava pools and fire trail, a custom boss bar, the statue death and "Set in Stone", the spawn egg, and the logic for `/dross boss summon colossus` and `/dross boss arena colossus`): it builds and passes its headless checks, but hasn't been tested in-game yet. Then the Cinder Colossus trophies (five candidate designs, the drop: design 1 for now), the stone and lava golem spawn eggs, and the creative tab grouped by kind: they build and pass their headless checks, but haven't been tested in-game yet. Then the `/dross` commands were renamed so each says what kind of thing it's about and which one (rule 9: `goto`, `showcase <kind> [<boss>]`, `boss <action> <boss>`, `trader`, `quest`; the old names are gone) and `/dross showcase trophies colossus` was added: they build and pass the headless checks, but haven't been tested in-game yet. Then, since the user liked all five trophy designs, right-clicking a placed trophy turns it to the next pose (1 > 2 > 3 > 4 > 5 > 1): it builds and passes its headless check, but hasn't been tested in-game yet. Then, after a play test, the Colossus takes less ranged damage the further the fight goes (50 / 35 / 15%) and its minions are 15% faster: they build and pass the headless checks, but haven't been tested in-game yet. Then **Terrain v1** (October 2026, branch `terrain-v1`; `TERRAIN_REPORT.md`): real terrain with six biomes, 38 blocks, features and ores, the hub fitted onto the land, the two survivors, wild golems in the Cinder Wastes, the Cinder Colossus's volcano lair and its fight rework, and `/dross goto biome` / `goto lair colossus`. It passes the headless checks (81 GameTests) and the user play-tested it twice (their feedback is built in); the parts listed in "Verify over time" still need a full in-game check. Then the **Rat King** (step 9, October 2026, worktree branch `rat-king-designs`): his design (round 1, then Gnawrick in seven builds; the user picked 1C), the two rats, 77 original sounds, three spawn eggs, and his fight (asleep, the sweep, the poison shot and cloud, burrowing with 7 rats, the Rage, the silly death and "Down the Drain", nine boss bar designs: the user picked 9); after a play test, the fixes the user asked for (his dirt hole hidden, a steady poison cloud, both bosses facing their target, his pop-up straight up, pickaxes doing 2x on the Colossus's shell, the Colossus's Lava Core roar earlier), the **Rage Wand** (step 10), and his five trophies (the user's picks from ten). They pass the headless checks (116 GameTests), and the user tested the Rat King fight, his trophies, the Colossus fight and the Rage Wand in-game (October 15: "good", "works"). Then, from that test: 10 rats per burrow in the first phase, no limit on his rats, and a longer, harder, further-knocking staff sweep (not yet tested in-game). Then **the sewers under Blightwood** (step 11, October 2026, in the main folder): pipe entrances, a maze of tunnels, the green-water `dross:sewers` biome, Sewer Sludge, the rat caves with the Rat King's nest and hoard, rats on Blightwood's surface and in the sewers, the Rat King asleep in each rat cave with his 10-minute comeback, stronger cave Ravagers and `/dross goto lair ratking`. They pass the headless checks (123 GameTests) but haven't been tested in-game yet. Then the user's next round (October 16, after measuring how far each biome's patches lie from the hub over 60 seeds): the **boss-site planner** (step 12: one boss per patch, in groups of three, out forever), the sewers placed by it (one Rat King sewer per group of 3 Blightwood patches, a regular sewer on each other patch half the time), regular sewers with 3 pipes and glow lichen, the Rat King's sewer with its grand crowned entrance, poisoned ground, Blight Vents and royal road, and the lit rat cave (127 GameTests; not yet tested in-game). Then, in the same round: many Colossus lairs on the planner (one per group of 3 Cinder Wastes patches, built lazily near players), no respawn for either boss, rats spawning in dim light in the sewers, his snores at the grand entrance and `/dross goto sewer` (129 GameTests; not yet tested in-game). Then: the Rat King faster (0.33 / 0.38), his staff sweep back sooner (22 / 16 ticks), his spear charge (new animations and sound) and the user's move table (less poison), and Rage Wand teams (five colours, switched by right-click, permanent), and a fix for a sewer ladder missing its top rungs where a pipe crossed a chunk edge (139 GameTests; not yet tested in-game). Then, after the user played the sewers (October 16): the grand entrance without gold blocks (bright copper bands, crown points tipped with Blight Vents) and no carpet on the royal road or in the cave (not yet tested in-game). Then the user's boss tuning (October 17): the Colossus's Shell ends at 70%, new damage per stage for its swipe, charge and slam, a further slam throw, roar damage at the stage changes and 4 lava blobs per Lava Core lob; the Rat King's Rage at 50%, burrows every 25 with more rats each time (10 / 12 / 14, then 8 / 9 / 10), 2.5 s Ravager poison; and Blightwood without zombies, skeletons or endermen (rats and 7% witches) (not yet tested in-game). Then a Rage Wand fix from the user's test (October 17): teammates never target, chase or swing at each other, even natural enemies and even when one was coloured after they'd started fighting (not yet tested in-game). Then: iron golems, snow golems and tamed wolves leave Necromancy's risen undead alone (not yet tested in-game). Then the Nether Scar biome was removed (October 17, the user's request: its land went to the biomes round it, its four blocks are kept as building blocks; not yet tested in-game). Then a boss cleanup (October 18): the eight Rat King boss bars the user didn't pick and their showcase removed (9 kept), the old respawn leftovers and some unused code removed, the Colossus lair built a piece at a time (no tick much over 50 ms) and natural lava pools beside its rivulets sealed off (not yet tested in-game). Then the **Rimefall candidates** (step 13, October 18, branch `rimefall-designs`, not committed until the user picks): round 1's 22 frozen models and their gallery, `/dross showcase boss_designs rimefall`, which the user looked at in-game; then round 2, the nine the user kept, reworked to their notes, in 23 variants (six bosses, three regular mobs; the Fisher's bait cabin of real blocks), the gallery without lights (155 GameTests pass; round 2 not yet looked at in-game). Then a Rage Wand fix from the user's report: a raged warden no longer ignores a raged Rat King of another team after his burrow (its roar could leave it stuck; 157 GameTests; not yet tested in-game). Then the user's picks from Rimefall's round 2 (the Snow Angel is the Ice Necromancer; the Aurora Eel, the Fisher Below and the Huntsman its servants; the Reaching Hand kept for its fight; Rimehorn, Pond Skater and Thawed Soldier as regular mobs) and their round 3 notes: the eel's ten eye studies, the Fisher's yellow and light blue eyes, the Huntsman's skulls, reins and antlers, the Rimehorns' icicles and snow, no stray ice on the soldiers, and no floating pieces on any model; then the user's picks of those (the serpent eyes, the yellow eyes) and their next notes: the reins rerouted, the Huntsman in four smaller sizes, the Rimehorns' coat rebuilt with black eyes, the Snow Angel's spikes of clear ice, the Fisher's mouth fixed; then the Huntsman at the user's pick of about 7.7 blocks with ten riders to choose from and the user's pick put together from three of them, and the Rimehorn's head rebuilt with its horns where a rhino's go; then the Huntsman's spear, bow and arrows, a shorter Rimehorn snout, the eel's gradient eyes and dark purple tail, and no solid strips under ragged hems (157 GameTests; not yet looked at in-game). Then the user's plan for Rimefall's animals and the Huntsman's fight (step 14) and its first part: the Huntsman's wide worn cloak, his body on a real skeleton, the rider and the Alpha Moose as separate models (riding, on foot, riderless), the Rimehorn at 4.5 x 8 (157 GameTests; not yet looked at in-game); then a longer spear and a bigger bow, and part 2: the Rimehorn's, the moose's and the Pond Skater's skeletons and animations (previews and a clipping check), the Pond Skater's skate blades removed (the user saw them as snow); then part 3: the three animals in the game (their behaviour, Rimefall's spawns, spawn eggs, original sounds, `/dross showcase rimefall_mobs` and `mob_sounds rimefall`) and the boss previews moved into biome folders; then, from the user's first look at them (October 19): the Rimehorn and the moose sounding nothing alike, Rimehorns mating (their width kept them from it), a quicker dash of a rush, a bull's ram harder than a cow's, a mother keeping to her calf, a big frozen lake with open holes in every Rimefall patch (`/dross goto lake`), Pond Skaters only on big ice (1 or 2 a lake, 1 on a 20-block patch), a few Rimehorn herds per Rimefall patch and moose in Silverwood too; then, from the user's next look: hitboxes for the Rimehorn's face and rump and the moose's head and rump, both chasing head on, their anger running out mid-chase with a 24-block leash, calves running off, and a crash fixed (the Pond Skaters' spawn rule counted their leg hitboxes as skaters) (175 GameTests; not yet tested in-game). Then the Huntsman's first three stages (branch `huntsman`, October 19): ten boss bar designs (`/dross showcase bossbars huntsman`), ten hunter village designs and his lodge with its stable (`/dross showcase hunter_villages`), and his and the Alpha Moose's animations, riding and on foot (`/dross showcase boss_designs huntsman`), all for the user to pick from and look at (179 GameTests; not yet looked at in-game). Then, from the user's two looks in-game the same day: the boss bar picks (the Wild Hunt 9, the Alpha Moose 1, and of ten new Huntsman bars, 11); the hunter villages as one big Sunken Warren design (15-20 igloos, the Huntsman's 26 and 29, looped lanes, pens with moose and a Rimehorn herd, Meat Blocks and Roasted Meat Blocks on racks and spits, more decorations, no dirt showing, every room lit, the lodge and barn with more character); and the animations reworked (the thrust under the antlers, the bow with a straight arm and real arrows, three arrows a loosing in the rain, the horn held to his lips, a backstep leap with a mid-air shot, his death with the spear falling clear, the Alpha Moose's own death, him riding along with the saddle and leaping off when it rears or dies, his cloak on the rump, no hip quiver in the saddle, the hood's pelt off his mantle), the moose white only in Rimefall and the Pond Skater without frost (not yet looked at in-game). Then (October 20) the Huntsman's boss bars cut down to the user's picks (the Wild Hunt 9, the Huntsman 11, the Alpha Moose 1, the last two with their blood-red angry looks; the other eighteen designs removed) and the hunter villages' animals put in only once their land is ready (not yet looked at in-game). Then (October 20) the user's look at the igloo showcase: every igloo and decoration kept; skulls the right way round, guards in the Barracks and the Long Hall, 2-wide doorways on the halls and a three-dome shrine, the Huntsman's triple bed, the barn's short chains, Rimefall's crops (Frostroot, Snow Lichen, the two-block Rimeberry Bush, the crate and basket) with three farms, and the Huntsman's attack table agreed (not yet looked at in-game). Then the Huntsman's fight (step 14 part 4, October 20): his spawn egg, `/dross boss summon huntsman` and `/dross boss arena huntsman`, the Wild Hunt on one shared bar, the split, the duel, the angry survivor, "The Hunter Hunted", the bola, the thrown spear, the arrow rain, the cracking stamp and the break-off (not yet tested in-game). Then step 2 of the hunter plan (October 20): the villages built from the hand-designed igloos (ring, warren and lane igloos, the passages, the user's spawn table, the shrine alone in 1 village of 3, the Rimeberry Patches, the lodge and barn templates, a ring of lights, two-high pen fences and penned animals), nine regular layouts and the Huntsman's two (not yet looked at in-game). Then step 4 (October 20): the Huntsman's model fixes from the user's play test (the plain spear, the quiver, the cloak, the bowstring, the straight bow arm, the bola throw in place of the snares, the leap strike, his death's arms; not yet looked at in-game). Then stage 1 of the user's play test of October 22: the Huntsman spots you and blows his horn, the rider can be hit in the Wild Hunt, their own deaths only, smooth movement facing where they go with animations at their real speed, a still split, him keeping his range on foot and clear of the moose, hostile mobs and Rage enemies hunted, and the Rage Wand colouring both (not yet tested in-game). Then stages 2 and 3 (October 22): the cloak fitted clear of the moose's back with a strict check, the Moonsilver Spear (stab, throw, comes back, freezes), the Planted Moonsilver Spear in place of the lightning rods, three mounted 3D skulls (the Alpha Moose's, a bull's, a Rimehorn's) with their drops and in the villages, and the cream, blue and brown egg (not yet tested in-game). Then stage 4 (October 22-23): lamp poles round the villages' courtyards and along their lanes, a landing at the top of every staircase, the arches clear of the stairs; and the user's play test of October 23: the Wild Hunt drawn as one model while he rides (the two separate at the split), his leap off timed with the moose's rear, life-size skulls, his trophy corridor with the Alpha Moose's skull over its door, and the egg redrawn (not yet tested in-game). Then, from the user's next look
the same day: the Wild Hunt's walking stutter fixed (positions every tick), three more hitboxes on the Alpha Moose (its
chest and front legs, rump and hind legs, head), no teeth on the skulls, and drawn spawn eggs for the Cinder Colossus
(C1), the Rat King (R1) and the Huntsman (H2) (not yet tested in-game). Then the third look (planned first with the
user): the Wild Hunt on two timers (the moose with all its attacks, him from the saddle meanwhile) at 250 health, a
rain of 48 arrows, a quick shot on foot, the backstep without its teleport, the Huntsman a tenth smaller, and the skulls
as bone copies of the real heads (not yet tested in-game). Then (October 23) the user's play tests' fixes and rounds (one model for the Wild Hunt, life-size skulls, the trophy corridor, drawn spawn eggs, smooth movement, the third round: the 48-arrow rain, two attackers in the Wild Hunt, the quick shot, the Huntsman a tenth smaller) and Rimefall's hunter villages in the world (one Huntsman's village per group of 3 Rimefall patches, regular ones half the time on the others, him at home), `/dross goto lair huntsman`, `goto village`, `locate villages`, twelve hunter designs (`/dross showcase hunters`) and fifteen trophy candidates to pick from (not yet tested in-game). Then the user's fourth look of October 23: the saddle shots that hit, the clear-ice spikes, the patrol, level skulls and his five trophies (parts 1 and 2); each village courtyard on its own ground, no ice squares, no wild animals spawning in a village and only the penned tame (part 3); and the eleven hunter villagers on show and from their spawn eggs (part 4) (not yet tested in-game). Then (October 24)
the villagers in the villages (1.5 to 2 a bed, each keeping near its home) and the Huntsman's chase with its leash
(not yet tested in-game). Then the user's play test of October 24: the villagers remade as the Frostfolk (a pillager's
build, blue hoods of eleven styles, black faces with glowing blue eyes, the elder's white scar and beard, the vanilla
death, a model a tenth the size of the old one for the lag), their voice picks, the Huntsman staying when you get away
(healed after 3 minutes with nobody near), the moose's bellow less often, trophy 4 aiming level, and the villages'
paths given stairs and their banks moved back and faced with snow or Hoarfrost (not yet tested in-game). Then, from
the user's look the same day: the Frostfolk holding their tools upright, the elder's smaller scar and one eye, the fish
on the fisher's hook, three spawn eggs, fighting back Pond Skaters away from home; the villages' frame rate measured and
fixed (extra passes drawn only for their parts, fewer villagers, at most 2 in a Barracks, village fires without the
campfires' smoke: about 3-4 times the frame rate); path stairs only onto real steps, decorations' ground under their
whole box (not yet tested in-game). Then, from the user's next look the same day: the Frostfolk's tools in their fists
and never through their arms (three ways of carrying, each with its own idle, walk, run, talk and chop, and a strict
check), the archer's bow and the elder's sword on their backs until they fight, the tanner's hands empty, two moose
skulls at every village's way in, and a few more villagers (1.2-1.4 a bed) (not yet tested in-game). Then: the
archer's quiver remade, the Rage Wand's raged Huntsman fighting with his real moves (it only headbutted), and Pond
Skaters hunting the Huntsman, his moose, moose and Rimehorns (not yet tested in-game). Then: the arrow rain's arrows
leaving his bow and arcing down onto the target (no arrows appearing in the sky), and the archer's bow back in his hand
with a brown quiver of ice arrows (not yet tested in-game). Then (October 25): the rain the user's way (his arrows vanish
high up, still climbing, and 48 come down out of the sky over the target), the Huntsman and his moose dealing with
whatever attacks them first (the Colossus's golems), and the archer's bow gripped through his fist and carried level,
with the Huntsman's black quiver at his size (not yet tested in-game). Then: the archer's quiver a plain brown box with
four small ice fletchings lined up in its top, the elder's sheath one straight line, and `/dross boss arena bedrock`, a
spawn-proof test arena for any boss (not yet tested in-game). Then: after the split the Huntsman and the moose each
deal with what's attacking them first, and his shots, rain, spear and bola fly through anything but their target or a
player; the rain tighter, half a heart a hit, every arrow counting and none pushing you; the Huntsman and the moose
keeping off walls; at most 3 passages in a cluster of igloos; the Alpha Moose's skull on the barn (not yet tested
in-game). Then: every other skull a bull's (the Alpha's only on his lodge's and barn's fronts), the Moonsilver Spear's
enchantments (Sharpness or Smite, Impaling, Looting, Knockback, Channeling), and a moose mother keeping to her calf
even when you hurt her (the user checked these in-game: "all good"). Then: no planted spear under a block (they stuck
up through the igloos' snow; not yet looked at in-game). Then (October 26, branch `fire-designs`, not committed until
the user picks): the fifteen fire servant candidates with their variations (step 15; checked by a scripted in-game run),
then the user's picks from them as Cinder Wastes mobs (the Pallbearer, the Cinder Hermit's shells) and their own
servant idea, the Emberdactyl: six looks with their young, three eggs and its volcano (step 16; checked headlessly, not
yet looked at in-game). Then (October 27) round 2 (the user's pick at 35, 45 and 55 blocks, a volcanic look, an egg
sized round its young), which the user looked at in-game; then, overnight, round 3 (their pick, B, at 33 blocks,
slimmer, new wings, its half moon along its bill, the young with more lava, a thinner egg), the animations of the
Emberdactyl, its young, the Pallbearer and the Cinder Hermit with their showcase controls, their original sounds (an
original Rodan-like screech in three versions), and the volcano's hoard and plainer path (checked headlessly, not yet
looked at in-game). Then the user's look at round 3 (October 27): the Emberdactyl's Rodan-like kaiju screeches and
deeper sounds, its mouth, its wings kept out of its body, the young's magma, the obsidian egg, ten eye studies and fire
falling from its wings; the Pallbearer's coffin fire and the brazier's moving, his censers clear of the coffin; M2G and
M2H gone; the hermit's hide and peek fitted to each shell; the hoard's chests empty (not yet looked at in-game). Then
the user's look at round 4 (October 27): the Emberdactyl's ember-slit eyes (the young's plain), its wings closing over
its back in the gust and never crossing, neater membranes in flight and on the ground, three death endings and the
young's obsidian death, the sounds they liked played in turn and a deeper adult screech; the Pallbearer's fire out of
his coffin, his whole-arm swipe and three roars and deaths to pick from; the hermit's real bell, toothy skull, sooty
lantern glass and its peek split from its come_out (not yet looked at in-game). Then the user's look at round 5
(October 27-28): the Emberdactyl's limp dead pose with its wings flat, death_break's pieces flying, death_crumble
remade, its deeper death sound and rattle 2, screech 1 picked, the young's squawk-squawk-scream, the boss bar names;
the Pallbearer's whole-arm swipe (his elbow opening) and open-armed roar; the hermit's antennae over its claws, an
eyes-only peek, the skull's open maw and the urn's round mouth (not yet looked at in-game). Then (October 28) the
user's picks of round 6: the Emberdactyl's break as its only death, with its bill, jaw, horns and crest flying off and
nothing floating; the Pallbearer's roar 3 and death 3 (with the bells withering and a creak) and louder footsteps; the
hermit's eyes out on their stalks and apart, the skull's peek through its eye holes, round mouths for the brazier,
geode and shard (not yet looked at in-game). Then the user's look at round 7 (October 28): the hermit's snap clear of
its antennae, and its peek remade (the claw a door, the eyes out through the mouth at full size, never through the
shell, looking left and right) (not yet looked at in-game). Then (October 29) the Emberdactyl in the world and its fight: its volcanoes on the planner (one per group of 3 Cinder Wastes patches, fitted to the land), its egg and its perch, the fight (400 health; dive bomb, fire tornadoes, strafing run, talon grab, wing buffet, screech, beak snap; faster at half health with the crater erupting), its young (175, 2.5 times as fast) hatching from the egg, "Wings Clipped", the commands, and the options to pick from: 10 boss bars, 5 spawn eggs each, 15 trophies (all checked headlessly; not yet tested in-game). Then, from the user's first
fight the same day: its death glides down onto flat ground, the young hatching from an empty egg and coming straight
for you with a longer leash, five beak pecks, the bigger dive blast, a talon grab that never carries you into blocks, a
wing buffet that reaches you, the young screeching less, tornadoes more often, its boss bar never stuck on screen; the
user's picks: the Winged Volcano boss bar and five trophies; new spawn egg options with the wings out; drawn advancement
icons for "Wings Clipped" and "The Hunter Hunted" (all checked headlessly; not yet tested in-game). Then, from the
user's second fight the same day: its perch on a ledge on the rim facing out, the talon grab as a ride (free look, no
stutter, the drop never taking more than half your health), a fire glide and dive in place of the far-off tornado, the
young dropping fire wherever it flies, pecks that hit under it and splash round the strike, the hatched egg broken apart
into a lava-filled bowl, petals and pieces, the Admin Sword's kills counting for every boss's advancement and trophy,
new spawn egg options with its bird features (A11-A13, Y11-Y13) and drawn icons for "Set in Stone", "Down the Drain"
and the Huntsman's crossed-out eyes (all checked headlessly; not yet tested in-game). Then, from the user's third
look (October 30): the peck landing as its bill strikes and hitting round its tip, the adult screeching far less
(more dives, pecks and tornadoes), the Rage Wand setting the adult and the young on each other, spawn-egg and
summoned ones fighting at once, the idle head no longer snapping (hover and fly loops' seams, a slow perch); the
picks: eggs A11 and Y12, icons D1 and H3 with crossed-out eyes, and four new Colossus icons, S4-S7 (all checked
headlessly; not yet tested in-game). Then: the young's fire a solid trail 5 wide wherever it flies, the icon
picks S4 and W1, H3's X's half the size, the moose's left eye no longer pale, and the talon grab dropping you near
where it caught you, not over its crater (not yet tested in-game). Then: players on the Rage Wand's teams
(`/dross rage team|clear`, the wand's hit on a player), the trader ragable, the wand showing every team's colour
round you, the bedrock arena roofed, 89 across and divided for up to 5 teams with walls that open and close, the
Emberdactyl finding the floor under a roof, and its dying never rising to lie down (not yet tested in-game). Then:
the moose's eyes white, the wing buffet throwing 5 blocks further, the talon grab always catching (closing in first,
no swoop that misses) and dropping you higher (the young higher still), the arena's dividing walls up to its roof, the
Emberdactyls stopped by blocks, raged mobs going only for enemies they've seen, creative players nobody's enemy (the
Huntsman left them alone), the Rat King immune to fire and lava, and the Rage Wand on the Wither (its skulls) and
the Ender Dragon (charges and fireballs) (not yet tested in-game). Then, from the user's look: the Huntsman and the
moose going only for mobs they can see (they went for a cave's zombies), the young's fire 2 wide, the Emberdactyl never
sinking into a floor and never hurt by fire, and the raged dragon circling where it was raged; a plain boss bar over a raged Ender Dragon or warden; the Emberdactyls' wings solid against blocks (not yet
tested in-game). Then (October 31): the Emberdactyl's whole body solid (head, neck, wings, tail, measured per
animation) and turning aside before walls; three less-lava looks of the adult (E1B-E1D) in its gallery; the Rage Burst (the wand's sneak + right-click), the Rage Bow, and raged mobs in the
bedrock arena seeing raged enemies anywhere in it (not yet tested in-game). Then (October 31-November 1): the
Pallbearer and the Cinder Hermit as neutral Cinder Wastes mobs (spawning, eggs, the hermit's shells and hiding), the
hermit crab caves with their crabs, a raged Wither's side heads and a raged warden kept off their own team, the Rat King
throwing poison up at flyers, the Emberdactyl's death never falling through a floor, and its peck in the air at
anything flying (November 2) (not yet tested in-game). Then, from the user's look the same day: magma and fire never
hurting the Pallbearer and the hermit, the hermit hiding every quarter of its health (half damage in its shell), the
Pallbearer's long-stride walk, fewer and more spread-out hermits and Pallbearers, no spawns on the Emberdactyl's ledge,
its hoard as ore, its volcano remembering its own Emberdactyl (no second one), the adult quicker between moves, a
stronger wing buffet, a closer grab swoop, the Emberdactyl kept inside its bedrock arena, and the Rage Bow as a hitscan
gun (not yet tested in-game). Then the same day: four purple looks of the adult Emberdactyl (E1C1-E1C4) in its gallery,
and the hermit crab caves remade: five dens in No. 7's style, three dug into hills and two shallow underground ones
with loot, one crab each (not yet looked at in-game). Then (November 4, branch `worldgen-sites`; `WORLDGEN_REPORT.md`), after two
CurseForge players' modded worlds froze on the start-up searches: the Dross hub, the Fallen Cathedral and the trader's
Rift Chapel made by world generation, with the land (the cathedral one per world, 4,000-5,000 blocks out in a forest,
taiga or snowy area; nothing at world start); then, the user's word the same day, the cathedral 3,500-4,500 blocks out
and one trader again, his chapel at the edge of a village the seed picks, with a path to its street, and never twice at
one village (headless checks pass; the one trader at his village, the letter and the cathedral's distance checked in the
game by the user, November 4). Then (November 5) `worldgen-sites` merged into `fire-designs` and `main`, the settings file `config/dross-common.toml`
(`DrossConfig`, `DrossWorldSettings`; version 0.3.0), and a release check: 13 full GameTest runs in fresh worlds, the
cathedral and trader probes over 16 and 20 seeds, the built jar on a real Forge server (5 seeds, a changed settings
file, a world reopened), the in-game probe in three worlds with a profile at the hub (`WORLDGEN_REPORT.md`, stage 7;
`tools/release_check/`); its fixes: the cathedral's own blocks a jungle's decoration changed put back, a felled trunk's
dirt bump gone, and five tests that failed on their own setup. Then the user's play test of 0.3.0 the same day (branch `playtest-nov5`): Blightwood's witches 12%,
hermits 10% fewer, a monster limit of 18 in Silverwood Forest and the Gravecrags, lava golems by magma in hermit caves, the
Colossus's death scream heard, the hermit's full peek and its cave's vent flush with the floor, hitboxes that follow the
Emberdactyl's and the hermit's animations (their own boxes narrower and not hittable; the Emberdactyl's flight against
blocks from its pose now, never held up by its wings, and its dive landing on real ground), and three colour looks of
the adult, of which the user picked E1B, now its look; then the adult climbing before its dive and landing on its legs
and wrists, and the young never stuck against rock (all tested in-game by the user, November 6: "all good"). Then
(November 7, branch `boss-buff`) the boss buff: more health (the Colossus 375 with stages at 75% and 40%, the Rat King 250
with his burrows an eighth apart, the Wild Hunt 275, the Huntsman 175, the Alpha Moose 200), the Rat King's poison
staff, the hit cap (a fifteenth of a boss's health), more players making a boss stronger and the 3-minute reset
("Every boss: the rules"; 285 GameTests pass; not yet tested in-game), and the design galleries' showcase-only
models kept out of the jar (28 MB to 15 MB; the jar checked on a real Forge server: no errors, those galleries not
offered). Then (November 7, branch `blight-designs`) fifteen Blightwood boss candidates and five mob candidates,
looks only, in `/dross showcase boss_designs blightwood` (step 17; not yet looked at in-game by the user). Then fifteen elemental knight candidates (three poison, four fire, four thunder, four earth) in `/dross showcase knights` with the Thawed Soldiers and Sir Mildew (step 18), which the user looked at in-game; then round 2 (their
pairs for poison and earth, F1's three weapons and Flamehand, the thunder knights in the Dross's blue with T3's three
designs and the Storm Sentinel), which the user looked at in-game; then round 3 (thunder's pair T3A and T6
Stormblade, a lightning ninja with twin blades; F1B's fire hammer; the Thawed Soldiers as tall as the knights), which
the user looked at in-game; then (November 18) fire's pair F1B and F5, and the ten knights as real mobs: their
animations, two moves each, health, boss bars and spawn eggs, and fifteen ruin candidates (three per element) in
`/dross showcase knight_ruins` (step 18; not yet tested in-game); then the same day 100 ruins, every biome area its own
4-5 layouts (`/dross showcase knight_ruins <element>`), and the knights' own sounds (step 18; not yet tested in-game);
then, from the user's look the same evening: their 76 picked ruins (all five together in `/dross showcase
knight_ruins`), the knights' animations made smooth, voices of their own (not people's), no boss bars, the Rockfall
Knight's mossy boulders, and `/dross showcase knights` showing the ten real knights (step 18; not yet tested in-game).
Then (November 7-9, branch `oracle-quests`, in its own copy of the project) the Blind Oracle's quest line
(step 19, from `QUEST_PLAN.md`): eleven quests from his story to "Defeat the Dross", given by right-clicking him, with a
red, yellow or green marker over his head, kill counting, seven new advancements (six regular ones and "Defeat the
Dross") and the bosses' four in one chain with them, the locked lands (Slowness V, Mining Fatigue V, Hunger II, the chat line and a curtain of streaks and runes at their edge),
the locked bosses with their warded arenas, the Silverwood Giant in place of Silverwood's zombies and skeletons, and
`/dross quest skip|set` and `/dross showcase silverwood_giants` (headless tests written; not yet tested in-game).
Then (November 23-24, 2026) the pre-Dross revamp's stage T1 (PRE_DROSS_PLAN.md): the Dross Trader's quest in the Oracle's style (his story, 3 golden apples, three knight ruins, the Portal Orb in place of the Rift Key, the cathedral's spot rounded to 100, his markers), the tributes, key materials, Dross Compass, "Proven Worthy", "Keymaster" and the two join messages removed, the letter at 20% (headless tests written; not yet run or tested in-game).
The
README describes the whole mod as it is now. Minor issues are listed in "Known bugs". The early-game build steps below are kept as a record.

### Early-game build [built]
Run the agents **one at a time** (never in parallel). They add to the same shared files and their Gradle builds would collide. Run `mod-tester` after each step.
1. **`portal-builder`**:
   - Add the shared "Palette" section to `DrossColors`, and move the portal's colors onto `DrossColors` (blue).
   - The Rift Key item, and key activation instead of the netherite ingot (used up; pops back if the frame is already lit; never inside the Dross).
   - Block nether-portal lighting in the Dross.
   - Blue portal texture recolor, particles, overlay and title.
   - The original frame texture, plus the frame's ambient particles and sound.
   - `DrossHub` (center constant, template or placeholder, lit exit portal, built once). Arrival at the hub, exit to the castle, and removing the auto-built return portal and the saved return-portal lookup.
   - The Rift Key and frame in the creative tab.
   - Until Quest exists, keep the current advancement grant in `DrossArrival`. Step 2's agent will need the hook points listed in your report.
2. **`quest-builder`**:
   - The progress `SavedData` and its public API (including the automatic "Proven Worthy" / "Keymaster" grants).
   - The grant helper.
   - The Dross tab: root plus all advancement JSON. That means adding `weathered_letter`, `proven_worthy` and `keymaster`, and moving `entered_the_dross` and `rise` into the tab.
   - The Weathered Letter, its loot modifier and `registry/ModLootModifiers`.
   - The Dross Guide Book item and the first-arrival flag.
   - The `/dross quest` logic.
   - Report the API for Portal (Guide Book and arrival grant), Enchantments ("Rise!") and Villager.
3. **`villager-builder`**:
   - Dialogue, tribute and key-material hand-ins through Quest's API, the compass gift and free replacement, and the Rift Key gift.
   - The new shop (quest-gated, replacing old offers on load), and removing all test trades.
   - Removing `TestingJoinMessage`.
   - Blue glow and spawn egg via `DrossColors`.
   - Aiming the compass at `PortalSite.getOpeningCenter` once World site adds it (until then keep the current target and report "Needs from world site").
4. **`world-builder`**:
   - The castle (template or placeholder shrine) on flattened ground, once per world, finding the frame and storing its corner and axis.
   - Making `PortalSite` axis-aware (`getFrameAxis`, `getOpeningCenter`).
   - The leak effects.
   - An axis-aware `/dross goto cathedral`.
   - Hooking up `/dross goto hub` and `/dross quest`.
5. **`dimension-builder`**: no natural hostile spawns within 48 blocks of `DrossHub.CENTER`.
6. **`enchant-builder`**: blue wisps, puffs and Deathforged X glow via `DrossColors`. Grant "Rise!" through Quest's helper.
7. **Follow-ups**: any "Needs from <area>" items from the reports above (for example Portal switching the arrival grant and Guide Book to Quest's API, or Villager switching the compass to `getOpeningCenter`). Then a final `mod-tester` run (build plus a `runClient` load check).

### Technical notes for the early-game build
- **Ingot activation:** `portal/DrossPortalActivation.java` checks `Items.NETHERITE_INGOT` (around L45 and L60). The shrink-by-one step stays; add the dimension check and the "already lit" pop-back.
- **Teleport:** in `portal/DrossTeleporter.java`:
  - `toDross` should target the hub.
  - Remove `buildReturnPortal`.
  - `toOverworld` should always go to `PortalSite`.

  The `dross_return_portal` data in `DrossPortalTravel` is no longer needed.
- **Orange colors to move onto `DrossColors`:**
  - `portal/client/DrossPortalParticleProvider.java`
  - `portal/DrossArrival.java` (title)
  - `villager/DrossTrader.java` (`GLOW_COLOR`)
  - `registry/ModItems.java` (spawn egg)
  - `enchant/NecromancyEvents.java` (`WISP_DUST`)
  - `enchant/RisenUndead.java` (`ORANGE_DUST`, `GLOW_COLOR`)
  - The texture PNGs.
- **Compass:** `villager/DrossCompass.target` currently uses `offset(1,1,0)`, which assumes an X-axis frame. Switch it to `PortalSite.getOpeningCenter`.
- **Trader:** `DrossTrader.mobInteract` is where hand-ins and dialogue hook in. `buildOffers` and `addMissingOffers` are replaced by the new shop plus a one-time migration that clears old offers.
- **Saved data:** copy the `villager/TraderSpawnData` pattern (`computeIfAbsent` on the Overworld's data storage). (`TraderSpawnData` is gone since November 4, 2026; `world/PortalSiteData` follows the same pattern.)
- **Readable items:** vanilla only opens the book screen for `Items.WRITTEN_BOOK`. The Weathered Letter and the Guide Book open `BookViewScreen` from Quest's client code.
- **Castle file:** a structure block saves to `run/saves/<world>/generated/dross/structures/portal_castle.nbt`. Copy it to `src/main/resources/data/dross/structures/`. (No longer read since November 4, 2026: the portal site is always the Fallen Cathedral.)
- **Old test worlds** keep their bare frame and old portals. Test the castle and hub in a **new world**.

## Verify over time
Built and passing the headless check, but not yet tested in-game. Check these during future play tests and remove each line once confirmed.
- **The Lord of the Flock's round 4** (December 18, 2026; `/dross boss arena trickster`, survival): hanging asleep
  his eyes, claw, lantern, bombs and scythe edge are a dull hay beige, lighting up green as he wakes; in the Field and
  the Posts his crows circle over your head (none on him or a clone) and fly to him once you hit him or it ends; hit a
  clone: only it pops, leaving a green poison cloud where it stood; the corn: 2 rounds, no scythe showing over the corn
  while he circles, the second corn in stage 2 faster; stage 3's corn has two more hats moving round with his, each a
  clone that leaves poison when hit and bursts up and pops when he comes out; stage 2 throws 2 bombs at once, stage 3
  three; at stage 3's laugh his green turns blood red (his eyes, claw, lantern, crows' eyes, clones, thrown scythe and
  bombs; his poison clouds still green); dead, his glow goes back to beige; `/dross showcase boss_animations trickster
  lob2` plays the two-bomb throw.
- **The Lord of the Flock's round 3** (December 17, 2026; the fight only, `/dross boss arena trickster`, survival):
  in the Field and the Posts no clone ever comes at you; in the Field wait about 8 s, or hit a clone: every clone bursts
  into a green poison cloud on the ground (Poison I), while hitting him pops them harmlessly; in stages 2-3 he flings a
  straight line of crows out of his sleeve that knocks you back, and they fly back into his coat; he laughs only as the
  fight starts and at stages 2 and 3 (a different laugh each), never as he starts a Field or the Posts, and his idle
  sounds have no giggle; the Posts have no wood, everyone just hangs in the air; 4 copies in stage 2, 8 in stage 3.
  `/dross showcase boss_animations trickster row`: rows of him, each playing one animation over and over with its sign,
  quiet; right-click one to hear it.
  His boss bar (December 18): the drawn bar, his head under his hat on a straw-bundled crossbar, green; at stage 2 his
  crows come (one on his hat); at stage 3 his eyes and his crows' beaks go red and the fill blood red; the name
  "Lord of the Flock" never jumps as it changes; `/dross showcase bossbars trickster` shows the three stacked.
- **The Lord of the Flock's round 2** (December 16, 2026; a superflat world, survival, cheats on): `/dross boss arena
  trickster` builds his Rotting Field round you with him hanging on his post (his feet on the ground, his sleeves over the
  crossbar's ends, nothing of him through the post); hit him: he wakes with laugh 4, the animation moving on each giggle
  and the scream; 350 health; at stage 2 and 3 his laughs match laugh 1 and laugh 3; his scythe flies out and comes back
  to his hand; dead corn rises round him and only his hat shows as he stalks through it, then he bursts out; a fake
  laugh; as he wakes on his post he floats a block off it before his crows bring his scythe (nothing of him or his crows
  through the post); his thrown scythe flies at your middle's height, never along the ground; posts rise round you (a
  log column and three fences, like his home's) with him and his clones hanging on them,
  crows only on the real one; one gourd bomb in stages 1-2, three in stage 3; his coat rips open and crows pour out;
  the Last Laugh; beaten: "The Last Laugh". `/dross showcase boss_sounds trickster`: pick the nine new sounds. In a new
  world `/dross goto lair trickster` lands at a Rotting Field in Blightwood; before his quest you're kept out, after
  `/dross quest set the_last_laugh` and the Oracle's offer it's open.
- **The trickster candidates** (November 26, 2026): in a superflat world (cheats on) `/dross showcase boss_designs trickster` builds a dead field with a dirt path and wheat along its edges, round 2's ten candidates either side in two groups (the boss: the Empty Coat 5A and its versions 5B-5G; the regular mobs 13, 16, 18) behind their hay-bale signs, each matching its sheet in `boss-previews/blightwood/trickster/index.html`; at night the collars, eyes, mist fingers and lanterns glow green; the hovering coats float a block up, nothing between their collars and hats but the glowing wisps; [go] stands you by each and its hover gives the idea; right-click one: its name on the action bar, its title and idea in the chat; nothing flickers.
- **The cathedral's siege** (November 24, 2026; a new world, survival, cheats on): `/dross goto cathedral` (you're bounced out to its great door: it says the siege holds) or walk there: a curtain of blue streaks and runes along its edge as you come near; walking in pushes you back out with a flash and a chime; five knights roam round it, each on its own spot, spread apart, a mix of elements (`/dross siege status` lists them); killing one shows "The cathedral's knights fallen: 1 / 5"; throwing the Portal Orb into the frame now pops it back out with "A spell holds this frame shut while its knights stand."; the fifth: the curtain stands up bright, cracks and shatters, "Siege Broken" (also for a friend within 64 blocks), and you can walk in and light the frame; leave and rejoin: still open, no knights back; `/dross siege reset` brings them back next time, `/dross siege break` opens it at once. In creative you pass through and see no curtain.
- **The trader's new quest** (November 24, 2026; a new world, survival, cheats on): `/dross goto trader`: a red ? floats over him (only you see it); each right-click is one line of his story, then you say "Yes, of course.", he gives 3 golden apples and the ? turns to a yellow ...; the next click names the nearest knight ruin a moment later (rounded to 10). Clear three ruins (`/dross goto ruin`): "Knight ruins cleared: 1 / 3" over the hotbar each time, a ruin cleared again doesn't count, the third gives "Knightfall" and a green ! over him. Back to him: a line a click, a puff of blue and the Portal Orb in your inventory ("The Portal Orb"), the cathedral's spot rounded to 100 (compare `/dross goto cathedral`), "Go on. I believe in you.", no marker after; the orb (a glass ball with a swirl) lights the cathedral's frame. Throw the orb away before lighting: he offers a new one for three more new ruins. After "Enter the Dross" he says his three old-friend lines in turn and his shop shows the Guide Book. No join message names the cathedral or his chapel. The Dross tab: A Weathered Letter, Knightfall, The Portal Orb, Enter the Dross.
- **The Emberdactyl's cheaper wall checks** (November 20, 2026): fight it at its volcano and in the bedrock arena: it
  still turns away from walls and hills before it reaches them, its wings never pass through rock, it never gets stuck
  against the crater's rim, and the game stays smooth while it flies.
- **The Huntsman's ice arrows** (November 19): in his fight every arrow he shoots, and the rain's, has a see-through
  ice head and ice-blue fletchings (no plain grey arrowheads), its head glowing faintly at night; stuck in the ground
  it looks the same.
- **The Blind Oracle's talk and marker** (step 19, November 9): in a new world in survival (cheats on), `/dross goto
  hub` and walk out of the gate to the camp: a red "?" floats about a block over the Blind Oracle's head (none over the
  Ragged Seeker), bobbing slowly, glowing a little, seen from about 48 blocks but never through a wall; right-click him:
  one line a click in chat as `<Blind Oracle> ...` (a friend beside you sees none of yours), 7 lines of his story, the
  last granting "The Oracle's Plea" (green in chat) with the "?" staying for the next quest; walk off mid-offer and come
  back: he carries on where he stopped; 3 more clicks start "The Forest Giants" and the marker turns into a yellow "...";
  a click now is one reminder with your count; the Ragged Seeker still says his own 5 lore lines and never moves the
  quest (but on a big boss's quest, `/dross quest set set_in_stone` and the Oracle's offer heard, he jokes about it,
  three jokes in turn); sneaking or the off hand does nothing; rejoin: the marker is still right.
- **The medium spell, the barrier falling in creative, his warded lodge** (November 19): `/dross showcase oracle_spell
  medium` by the Blind Oracle: about 5 s, his arms up, one small circle, a beam shot out towards where you look, a flash,
  a ring and a glassy crack where it ends, the beam breaking into shards (`... oracle_spell big` is the big one);
  hand in Into the Ashes: the medium one, the giants: the big one. In creative, `/dross quest set giant_slayer`, hand it
  in, then `/dross goto biome cinder_wastes`: a stretch of curtain stands up 12 blocks ahead of you and falls; walk to
  the Gravecrags' edge: its curtain falls there. In survival before the Huntsman's quest (`/dross quest set first_frost`,
  through the Oracle's offer), `/dross goto lair huntsman`: walk at his door, the barn's door or its corral fence, or
  pillar up onto a roof: pushed back out with a flash of runes; his gear before his door still reachable.
- **The Oracle's spell and the barriers falling** (November 18): in survival, `/dross quest set giant_slayer`, hear his
  offer (it starts with the barriers), kill 3 giants (`/dross quest skip` casts no spell),
  click through his thanks: as he says "Stand back, traveller, and watch." he stands still, raises his arms, a blue
  rune circle opens round him (a small ring turning the other way), a beam bursts into the sky, bends out towards the
  Cinder Wastes and a flash and a ring burst far off over the trees, then the boom; the beam shatters into falling shards.
  A friend standing near sees it too. Then walk to the Cinder Wastes: the curtain is still there until you're about 24
  blocks off, then it flares, cracks and falls in shards, and it never stands again for you; the Gravecrags open too.
  The same after Into the Ashes (towards the nearest Colossus volcano), the Colossus (Blightwood), Beneath the Rot (the
  Rat King's cave), the Rat King (Rimefall), First Frost (the Huntsman's village) and the Huntsman (the Emberdactyl's
  volcano); never after the Emberdactyl. Watch: it shows through the Dross's fog, nothing flickers, the frame rate holds.
- **A whole run through the Oracle's quests** (step 19): in survival, kill 3 Silverwood Giants ("The Forest Giants: 1 /
  3" above the hotbar, then "The Forest Giants: done. Go back to the Blind Oracle." in green and "Giant Slayer", its
  icon the giant's egg; a green "!" over him); his 2 lines of thanks, then the next red "?"; Into the Ashes (3 of the
  Cinder Wastes' mobs; a tamed wolf's or a Necromancy risen undead's kill counts, a kill before he asks doesn't), the
  Colossus (`/dross goto lair colossus`), Beneath the Rot (3 of Blightwood's rats or witches), the Rat King (`/dross
  goto lair ratking`), First Frost (3 grown beasts; a calf doesn't count), the Huntsman (`/dross goto lair huntsman`),
  the Emberdactyl (`/dross goto lair emberdactyl`), then his 4 last lines: "Defeat the Dross" (purple), 6
  blue rockets round you that hurt nobody, no marker, and from then on his 7 lines for an old friend in turn. The Dross tab shows Enter the Dross →
  The Oracle's Plea → ... → Defeat the Dross in one chain, "Rise!" beside it. `/dross quest status` says where you are,
  `/dross quest skip` moves a step on where you don't want to fight; `/dross quest reset` starts again (the bosses'
  advancements kept, so their quests go straight to done).
- **Locked lands and their edge** (step 19; since November 18 the Gravecrags are locked too until the giants): in survival on quest 0 (`/dross quest reset`), `/dross goto biome
  cinder_wastes`: Slowness V, Mining Fatigue V and Hunger II icons (no swirls, the icons never blinking; you crawl and can barely break a block) and "This land rejects you. You
  cannot enter yet." in pale blue, again every 20 s while you stay; step back over the border into Silverwood: all gone
  at once; in and out along the border: the line not again within 5 s; high over the Wastes or dug under them: just the
  same; at the border (day or night) a curtain of thin blue streaks rising high off the ground with glowing runes
  drifting up, only where the locked land begins, none with particles on Minimal; `/dross goto biome blightwood` and
  `rimefall` the same, and the sewers (`/dross goto sewer`) count as Blightwood; `/dross quest set into_the_ashes` and
  right-click the Oracle through its offer: the Cinder Wastes open (no effects, no curtain) while Blightwood and
  Rimefall stay locked; Silverwood and the Gravecrags always open; in creative nothing anywhere.
- **Locked bosses and their wards** (step 19): in survival, `/dross quest reset`: `/dross goto lair colossus`, walk in
  through the cave mouth: pushed back out with a flash of runes and a soft chime, no message; an ender pearl into the
  cavern: sent back outside; the Colossus never rises; `/dross goto lair ratking`: bounced into the tunnel behind the
  arrival spot, the king asleep on his nest in view from the tunnel, your arrows at him doing nothing and not waking
  him; `/dross goto lair emberdactyl`: walk onto its foot (up the path, or anywhere round it) and you're pushed back, it
  stays on its ledge (no screech, no bar);
  `/dross goto lair huntsman` (Rimefall opened first): he doesn't come home for you, or ignores you if he's there, and
  your blows do nothing; then `/dross quest set set_in_stone`: still locked until you right-click the Oracle through
  its offer, then the cavern lets you in and the Colossus rises (the same for each boss's quest); a spawn egg's or
  `/dross boss summon`'s boss fights you whatever your quest; in creative you walk in anywhere and they come.
- **The spell, its showcase and the sleeping Huntsman** (November 18, second round): near the Blind Oracle,
  `/dross showcase oracle_spell`: he casts at once towards where you look: about 12 s, the circle with its inner and
  outer rings, light gathering in, the beam bursting up with a ring rolling over the ground, three thin beams winding up
  into it, the lance, far off a flash, rings and a pillar, the boom and its echo, the shattering; louder and fuller than
  before; away from him, it's cast from the ground in front of you. `/dross showcase barrier_fall`: a stretch of curtain
  in front of you flares and falls. In a quest hand-in his last line stays readable 3 s before the spell, and clicking
  him meanwhile gets nothing. His "?" marker has no blue glow round it. Walk from the hub towards the Cinder Wastes after
  the giants (survival): the barrier falls when you reach its edge. TNT at the hub and at a boss's home breaks none of
  their blocks; mining a hub block says "Magic protects this block." Only the giant with a rock throws rocks. In survival
  before First Frost is handed in (`/dross quest set first_frost`, Rimefall opened), `/dross goto lair huntsman`: "he's
  asleep"; his spear leaning by his lodge's door, his bow, bola and arrows on the snow; his snoring heard from the door;
  on his lodge's roof, the clear ice window: him asleep flat on his back on his bed of furs (the rug filling the bedroom, no bed),
  his hood on its pale head row, Zzz rising, nothing through the walls or the barrels; the ice never melts; his bow, arrows and bola by the door big and 3D (the bow
  nearly 3 blocks; the bola lying flat on the snow); in the barn the Alpha Moose lying in its stall facing the door,
  its eyes shut (a lid with a dark lash line over each, no blue showing), snoring; hitting either: "Magic protects the Huntsman while he sleeps."; breaking a block: "Magic
  protects the Huntsman's home while he sleeps." Then `/dross quest set the_hunter_hunted`: within a few seconds they're
  out on patrol, the gear gone; leave and come back: still on patrol.
- **Protected boss homes and the snores down the pipes** (step 19, November 9): in survival on quest 0, try to mine a
  block of a Colossus lair's volcano, the Rat King's sewer, the Huntsman's village and an Emberdactyl volcano: no
  cracks at all, like bedrock, and no effect (your sword swings at full speed if you hit the ground mid-fight); keep at it
  half a second: "Magic protects this block." over the hotbar; a grass block or torch there doesn't break either (and
  doesn't flicker); TNT you light next to one leaves its blocks; in creative they break; the moment you kill that boss
  (its advancement in chat, even with its Oracle quest only waiting to be given) you can dig there (the Rat King's gold),
  and so can a friend who was in the fight. Down the Rat King's grand entrance (or
  `/dross goto lair ratking` and walk back out along the tunnels): his snore from the way of his cave, faint far off,
  louder as you walk towards him, as loud as on his nest beside him; none once he's awake or beaten.
- **The Emberdactyl's pecks turn after you** (step 16, November 9): stuck on the ground after its dive, it stays put
  but swings round to wherever you stood a second ago before each peck, all the way round if need be, on a hillside
  too (never swinging a wing into a wall or tree); side-step just before a peck lands and it misses.
- **The Silverwood Giant** (step 19; no armour since November 18): `/dross showcase silverwood_giants` (a flat world):
  G1 the Boulder-Hurler (a rock), G2 the Brawler (bare hands) and G3 the Tree-Bearer (an uprooted tree over his
  shoulder) frozen with signs, each matching `boss-previews/silverwood/mobs/forest_giant/`, their eyes glowing at night,
  nothing flickering; each animation button (idle, walk, run, warn, smash, sweep, stomp, throw, hurt) plays on all three
  with its sound, no arm, tree or rock through a body or head; the giants in the forest come in all three looks. In the Silverwood Forest of a new world, in survival: no zombies or
  skeletons, now and then a giant (never within about 128 blocks of the hub, never two close together; an old world's
  forest loses its zombies and skeletons too); walk or run past one: nothing; stand within 7 blocks: after about 4 s it
  stares, its eyes flare, it huffs and stamps, after about 8 s it attacks (a smash, a sweep throwing you to its left, a
  stomp throwing you up); back off over 8 blocks: it hurls a boulder at you (never at someone it isn't angry with);
  run: it gives up after 24 blocks or about 30 s and walks back, too slow to catch a walking player; hit one: it fights
  back; it dies the way Minecraft's mobs do (tips over, flashing red, a puff of smoke), with its deep death cry,
  dropping nothing; its spawn egg (after the Cinder Hermit's) makes a random look,
  `/summon dross:silverwood_giant ~ ~ ~ {Look:"brawler"}` G2. Since November 19: in the showcase the Boulder-Hurler's
  throw sends a harmless boulder 16 blocks ahead (the user: "he isn't throwing his rock": his model lets go of it and
  no real one flew), and only he throws there (the Brawler and the Tree-Bearer never do; their throws stay in their
  animation files, never played); after a smash or a throw the left arm goes straight back to standing, never spinning round (its
  angles had wound a whole turn: `tools/forest_giant/mobs.py`'s `unwind`).
- **The knight ruins in the Overworld** (November 19): in a new world (survival, cheats on), `/dross locate ruins`
  lists the nearest with [go] buttons, 4-5 of them within 1,000 blocks of spawn (none nearer than 200), each in its
  element's biome (a desert ruin in a desert, a thunder ruin on a beach, a stony shore or a riverbank, its back over the
  water); each sits on level ground stepping back to the land a block at a time, no tree through it, its frame broken
  and never lit; as you come near its two knights stand on guard; beat both and they don't come back while you're
  within 64 blocks, and do 10 minutes later once you've gone; they keep to their ruin (lure one far and it gives up and
  walks back); `/dross goto ruin fire` (and the other elements) lands you at the nearest of that element.
- **The knight ruins in the Nether** (November 25): in a new world (survival, cheats on), go to the Nether (or
  `/execute in minecraft:the_nether run tp @s 0 70 0`), then `/dross locate ruins` lists the Nether's nearest with [go]
  buttons (about one every 1,000 blocks: fire in the wastes, crimson forest and soul sand valley, poison in the warped
  forest, earth in the basalt deltas); each stands on an open floor under the roof (never floating, never buried in
  netherrack, never over the lava sea), its frame broken and unlit, no fungus, basalt column or lava loose in it, its
  way in facing open ground; `/dross goto ruin` lands you on the floor in front of it; its two knights come; beat both
  while on the Dross Trader's quest and "Knight ruins cleared" goes up by one.
- **The knights' second rework** (November 19, evening): no fast flick at the end of the Thawed axe's, the Cinder
  hammer's or the scythe's swing (each comes back slowly the way it went); the axeman holds his axe in both hands
  across him, its blade pointing ahead, and his smash brings it down with the blade upright into the ground; the Cinder
  Knight's slam lands the hammer's flat face on the ground well ahead of him; the Geode Knight strikes one-handed, his
  spike into the ground, and his second move is a loud stomp; the Rockfall Knight throws his boulder at you up close
  too; the Stormblade hurts twice as much; Flamehand's fireballs hurt you through Fire Resistance; the Cinder Knight
  takes about twice the hits; the Thawed axeman wears a bear's head (dark brown, a pale muzzle, fangs) and the
  spearman a Rimehorn's head with its ice horn, each with his beast's hide for a cloak; the Geode Knight's stomp
  brings his knee up in front and his foot straight down.
- **The knights' moves after the user's look** (November 19, afternoon): the Cinder Knight, the Thawed axeman and the
  Sporebound swing with both hands on the haft (wound back, swung flat across, arms reaching out); the Geode Knight
  lifts his pick off his shoulder with both hands and pulls it down, arms stretching out; the Stormblade's X-cut then
  his wide scissor cut; nothing of a long haft through a knight's body; the spearman's shield clear ice; the spear's
  hits and the Stormblade's cuts slow you; Flamehand's fireballs hit you while you move, the great one hurts more;
  standing in the rockfall's dusty circle hurts, the rocks themselves don't; fire, lava and magma never hurt the fire,
  thunder or earth knights, poison and wither never the poison ones.
- **The knights' overnight pass** (November 19): every move's wind-up shows its element on the weapon and the big
  ones show where they'll land (the Warden's dark cloud gathering, dust falling where the rocks will come down, sparks
  where the anchor's lightning will strike); every slam sends a ring of the ground's own blocks rolling out; a blow
  that lands bursts its element on you; a knight dying bursts into its element; up close the Cinder Knight sheds
  embers, Flamehand's fists burn, the Thawed Soldiers' breath frosts; the Rockfall Knight throws his boulder forward
  and slams it down in front of him; the Wreck Knight's anchor and the Geode Knight's pick slam down into the ground in
  front; the hammer, axe and anchor land in front of the knight, not off to its right; no weapon spins round as a swing
  ends; the fireballs, plague ball, anchor and boulder leave from the hand or orb you see; the game no slower in a
  crowd of knights.
- **The real elemental knights and their ruins** (November 18): in a superflat world (survival, cheats on) each knight's
  spawn egg (the end of the Dross tab's spawn eggs) brings a knight that comes for you with its boss bar; each uses
  both its moves (step 18's list) and they look right: the axeman's line of ice spikes, the spearman's shield up,
  the Warden's poison ball and rain, the Sporebound's spore cloud, the hammer's fire slam, Flamehand's fireballs and
  great fireball, the Wreck Knight's anchor flying on its chain and hauling you in (the anchor gone from his shoulder
  meanwhile), the Stormblade's lightning dash and trail, the amethyst burst, the rocks raining down; their animations
  match `boss-previews/knights/mobs/`; nothing of the world broken or set alight but the Colossus's own fire, which
  goes out; each knight walks its own way (the Warden's limp on his staff, Flamehand's boxer's guard, the Wreck
  Knight's roll...); the Geode Knight's pick and the Wreck Knight's anchor lie on top of the shoulder, never through
  it; the scythe, 9C's axe, the Geode pick and the Cinder hammer swing flat, the blade leading; a swing that looks
  as if it lands hurts; the boulder hits when it touches you; the Warden's rain reaches the ground; the Cinder
  Knight's slam leaves a wide ring of fire; no boss bar shows; the knights move smoothly (no stop-start, the walk's feet don't slide, the blow lands
  as the weapon hits); the Rockfall Knight's boulder a lumpy mossy rock; their voices nothing like the Frostfolk's.
  `/dross showcase knights`: the ten real knights frozen on five plots, the [move1] and [move2] buttons play their
  attacks. `/dross showcase knight_ruins` builds all 76 picked ruins, the five elements side by side; one element
  (`... knight_ruins fire`...) builds a row
  for each of its areas, each ruin matching its picture in `boss-previews/knights/ruins/` (`index.html`), on its area's
  ground (the shores' backs in the sea, the caverns under a rock roof), its two knights frozen on guard, nothing
  floating, no water or lava running; the [move1] and [move2] buttons play their moves. Their sounds: each element
  its own, the Wreck Knight deep and heavy, the Stormblade light and quick (`/dross showcase boss_sounds knights`).
- **The elemental knights, round 3** (November 9): in a superflat world (cheats on) `/dross showcase knights` builds five
  plots in a row across (Ice, Poison, Fire, Thunder, Earth), each on its biome's ground with a broken portal of Dross
  frame blocks at its back and its knights in front facing you (fire 3, the others 2 each; the Thawed Soldiers' heads
  level with the knights'), each matching its sheet in `boss-previews/knights/index.html`; F1B's hammer upright with
  its head burning, T6 Stormblade's swords and lightning, his eye slit and scarf; the lava, lightning, poison and
  amber glowing at night; the crystals and the flames see-through; the chat's buttons stand you by each; right-click one: its idea in the
  chat; nothing flickers.
- **The Blightwood candidates** (November 7): in a superflat world (cheats on) `/dross showcase boss_designs blightwood`
  builds a mud-brick walkway through Sporeloam with the fifteen bosses then the five mobs either side, each matching
  its sheet in `boss-previews/blightwood/` (`servants/index.html`, `mobs/index.html`); the Sump's ooze and the fly's
  wings see-through (the skeleton and eye inside the Sump showing), the glowing parts glowing at night; [go] stands you
  by each and its hover gives the idea; right-click one: its name on the action bar, its idea in the chat; nothing
  flickers.
- **The boss buff** (November 7): the Colossus's bar at the start of a fight full at 375 (its eruption at a quarter
  down, the shell bursting at 40%), the Rat King 250 (three burrows, his Rage at half, three more), the Wild Hunt 275,
  the Huntsman and the moose 175 and 200 after the split; the Rat King's sweep and spear charge poison you (Poison II,
  about 3-4 hearts); no single hit takes more than a fifteenth of a boss's bar (a strong modded weapon included; the
  Admin Sword still kills in one); with a second player in the fight (survival) the boss's bar stays where it was but
  takes longer to empty and its hits hurt more; walk more than 64 blocks away for 3 minutes and come back: it's at full
  health and resting (the Rat King asleep, the Colossus dormant, the Emberdactyl on its perch).
- **The Rat King (1C) and his showcase:** in a superflat world (cheats on) `/dross showcase boss_designs ratking` spawns Gnawrick 1C (broad shoulders) with a sign; he matches `boss-previews/blightwood/rat_king/ratking_1c_gnawrick_*`; his fist grips the staff across its knuckles and the staff's head is all green; every chat button: Sleep (curled up, the staff lying in front of him, never through him or the floor; Zzz and snores), Wake up (eep!, a yawn, he picks up his staff with a tap), Stand (his ears never pass through the staff), Walk (on tiptoe), Burrow (he digs a spot about a block ahead, then dives in head first: the mound is where his head went in), Pop up (a rumble, out of that mound with a pop, the staff straight up out of the hole), Rage! (his left fist goes up out to his side and pumps with every stomp, never through his head; steam puffs with the choo-choo-chooo whistle; a screech; he lifts the staff and smashes its foot into the ground in front of him with dust and green sparks), Die (squeal, thud and boing, clatter, clink; the X's only on the front of his face); the Rat King spawn egg (Dross tab) makes one that wanders about, walking without sliding feet, and snickers.
- **Rat showcase and eggs:** `/dross showcase rats` puts the Plague Rat (R3) and the Plague Ravager (E3, bigger, glowing red eyes) on pedestals with signs; each matches `boss-previews/blightwood/rat_king/rats/`; their green spots and boils are the same on both sides; Idle: the rat sniffs, rears up and grooms, the Ravager hisses, bristles, lashes its tail and lunges; Run: they gallop on the spot; right-click switches one; the boils and the red eyes glow at night. The Plague Rat and Plague Ravager spawn eggs spawn that rat, which wanders about, running as it moves, and squeaks or growls.
- **Rat King sounds:** `/dross showcase boss_sounds ratking` lists every sound with a [play] button; each plays (the same as `boss-previews/blightwood/rat_king/sounds/index.html`); none sounds like Minecraft's; the showcase kings make their animations' sounds at the right moments and no idle chatter.
- **The Fallen Cathedral made with the land** (November 4): in a new world the site is 3,500-4,500 blocks from spawn (`/dross goto cathedral`, or the trader's directions), usually in a forest, taiga or snowy area (the log says which rung it came from); `/dross goto cathedral` takes a moment the first time, then puts you in front of the frame facing it, on level ground that steps back to the land at most a block at a time (no cliffs or dirt walls), no village or outpost beside it; the trees touching it vanish a moment after its land loads, whole (no floating leaves or half trees), the rest of the forest untouched; the dead plants and cracked bricks of the leak; the Portal Orb lights a 3x5 portal.
- **The hub made with the land** (November 4): in a new world, the first trip through the cathedral portal (or `/dross goto hub`) takes about a second longer while the hub's land is made (no long freeze), then lands you inside the spire's hall on the top step in front of the lit blue exit portal, facing the gate, with the arrival title and notes; the spire stands level on the forest floor, the ground stepping back to the land at most a block at a time, no tree in it and the forest's edge about 24 blocks out; the camp at its steps with the Blind Oracle and the Ragged Seeker (one of each, also after a rejoin); the exit portal takes you back to the cathedral's frame; the steps up the front of the spire are walkable.
- **Generate Structures off and superflat worlds** (November 4): a new world made with Generate Structures OFF logs a WARN at start and has no cathedral, no Rift Chapel and no hub (no join messages; `/dross goto cathedral` and `/dross goto trader` say there's none; through a creative-built Dross portal you land on safe ground near Dross 0,0); a superflat world has no cathedral and no chapel either, but its Dross still has the hub (its exit portal brings you back near the world spawn).
- **The quest trader wears The Archivist:** `/dross goto trader` shows him in skin 2 (bald scholar, glowing spectacles, blue book); a spawn-egg trader wears it too.
- **Golem showcase (3G Saddleback):** `/dross showcase boss_designs colossus` spawns 3G (dormant) with its sign; its craters glow with lava while dormant; it has 3H's horns and big back spikes; no volcano or spike hangs off or sticks through the body from any side; the walk's arms move smoothly (no snapping, no seam at the loop); the chat buttons replay the eruption (it braces and leans in, the blasts shoot out along the volcanoes, then lava pours down the shell), the shell breaking (the lava volcano growing out), the lava core (its volcanoes erupting along their own angles all the time, with particles), the death (steam, then an obsidian statue that stays one) and the walk; right-click and sneak + right-click work on one golem; the golems survive a rejoin and Peaceful; nothing flickers (z-fighting).
- **Renamed commands:** tab-completing `/dross ` offers `goto`, `trader`, `quest`, `showcase` and `boss`; `/dross goto ` offers `cathedral`, `hub` and `trader`, and each works; `/dross trader sendhome` sends him home; `/dross showcase ` offers `boss_designs`, `rats`, `boss_sounds` and `trophies`; the golem showcase's chat buttons (`/dross showcase boss_designs colossus <control>`) and the arena's summon button work; the old names (`/dross site`, `/dross hub`, `/dross trader home`, `/dross showcase golems`...) are unknown commands.
- **Colossus trophies:** `/dross showcase trophies colossus` places the five designs in a row in front of you, each on a small blackstone pedestal facing you with a sign ("No. N", its name, its look); running it again replaces the row; each matching `boss-previews/cinder_wastes/cinder_colossus/trophies.png` (pose and look), fitting its block, centred, with no base; the lava cracks glow softly, bright bands of lava keep sliding down the streams (no flicker, no jump when a band loops), lava drips off now and then and the craters smoke; the creative tab shows the five as 3D figures with their names in the tooltip; one placed from the tab faces you, needs a block under it, and breaking it (any tool or by hand) drops it with the same design; right-clicking a placed one turns it to the next pose (1 > 2 > 3 > 4 > 5 > 1) at once (figure, glow, lava streams, light), still facing the same way, with a quiet click and a little ember puff; holding a block, right-click changes the pose and sneak + right-click places the block; broken after a change, it drops as the design it showed; the tooltip has the gray hint "Right-click to change its pose"; in adventure mode it can't be changed; in the hand and on the ground it's the figure. Beat a Colossus (with a second player nearby if possible): a design 1 trophy goes straight into each player's inventory with a pickup pop; with a full inventory it drops 1 block in front of you instead (at your feet if you face a wall), the other player can't pick up yours, it survives lava, fire and explosions and never despawns; `/kill` on a Colossus gives none.
- **Weak ranged hits and faster minions:** shooting the Colossus with a bow in each stage takes less and less off its bar (about half a sword hit's worth in the Shell, a third in Cracking, a sliver in the Lava Core), with a stone clink and sparks where the arrow hits in the Shell and Cracking stages and a hiss and a puff of smoke in the Lava Core; sword hits do as much as before; the stone and lava golems keep up a bit better, and their walk keeps pace (feet don't slide).
- **Minion spawn eggs:** the Stone Golem and Lava Golem spawn eggs in the Dross tab spawn a wild one: it doesn't crumble, despawns when you walk away, and the lava golem only hisses and blows up when you're within 2.5 blocks.
- **Terrain v1, the land (new world):** rolling forest round the hub, cliffs and knolls in rocky areas, Cinder mesas, the Gravecrags' snowy peaks far from the hub; no caves; the five biomes look like their descriptions (step 1, `TERRAIN_REPORT.md`); `/dross goto biome <name>` lands on safe ground in each.
- **No Nether Scar** (removed October 17): in a new world `/dross goto biome ` offers five biomes (no `nether_scar`), and no netherrack, nylium, crimson or warped fungi or Scar blocks turn up in new land; the four Scar blocks are still in the creative tab and can be placed by hand (Scar Roots on netherrack or nylium, a Soulwick on soul soil, glowing).
- **Terrain v1, sky and fog:** blue night fog in each biome's colour, the blue glow over the sky, thick green fog in Blightwood, no clouds; nothing flickers.
- **Terrain v1, blocks:** every terrain block and material in the creative tab looks right in the world (glowing Stormvine, Wispbloom, Stormite crystals, Gloomcaps, Storm Lichen, Soulwick; calm Scarred Netherrack cracks; poison-green Blightwood); axes strip silverwood; a sapling grows with bone meal (four in a square grow a great silverwood); gold ore drops nuggets, Stormite needs an iron pickaxe.
- **Terrain v1, the hub and survivors:** the spire sits level in a forest clearing (no cliffs, no dirt walls, no half trees); arrival on the step as before; the Blind Oracle and the Ragged Seeker stand on the dais, walk together round the spire, talk when right-clicked (the Seeker calls the Oracle "he"), pop back at half health, and hostile mobs ignore them.
- **Terrain v1, Cinder Wastes mobs:** only stone golems spawn there, with lava golems about 1 in 5, always near lava; no zombies or skeletons; the other biomes spawn as before.
- **Terrain v1, the volcano lair and the fight:** `/dross goto lair colossus`: the volcano (smoke, lava streams and pools, the cave mouth), the cavern (obsidian and magma floor, glowing fissures, stalactites); the walk in from the land to the cave mouth never needs a jump over 1 block (on steep land a ramp leads down to it); stepping onto the floor makes the Colossus rise; the first hit and both stage changes roar and throw you ~15 blocks; 4 golems at Cracking, 4 lava blobs at the Lava Core; it charges from far away to where you stood; no rock throws in the Lava Core; it summons against your risen undead; once beaten it never returns. Several lairs: `terrain-previews/boss_sites.png` shows one per group of 3 Cinder Wastes patches; each is built (in the background, no freeze) when you first come within about 384 blocks, and `/dross goto lair colossus` says it's building it, then lands you at the nearest one's entrance.
- **Creative tab order:** the Dross tab reads blocks, quest items, trophies, spawn eggs, weapons and tools, then the books.
- **A regular sewer (new world, cheats on):** `/dross goto sewer` lands you at the foot of a green copper pipe's steps; it has 3 pipes; jumping in drops you into a deep pool of murky green water with no fall damage; the ladder takes you back out; the tunnels below are a real maze (branches, loops, dead ends, rooms, rough caves), dark but for a little glow lichen, with green water in the channels, thick green fog and drips; Sewer Sludge patches slow you (less than soul sand); only rats spawn down there, more Ravagers than Plague Rats; on Blightwood's surface about a third of the mobs are rats, mostly Plague Rats. Looks match `terrain-previews/sewers/`.
- **The Rat King's sewer and cave:** `/dross goto lair ratking` lands you in his cave: the domed cave lit by green candles round the nest and on the gold, glow lichen on the walls, pipes pouring into drains (the floor never floods), sludge patches, the carpet nest and its gold heaps (about 70% Dross gold ore, 30% gold blocks), and the Rat King asleep on the nest; he wakes as you come near and fights as before; the sludge slows you in the fight; beaten, he never comes back; Ravagers that spawn in the cave take more hits and bite harder. Find the royal road (banners, green candles, bones, gold; no carpet) back to the grand entrance: one huge crowned pipe (bright copper points tipped with glowing green Blight Vents, copper bands, no gold blocks, tattered red banners), green glow and spores from the Blight Vents (best at night), poisoned ground round it (bones, rat nests, sludge, cobwebs, gnawed fences), no mushrooms over it. `terrain-previews/boss_sites.png` shows how the planner picks the patches.
- **Rat King's spear charge and move table:** `/dross showcase boss_designs ratking charge` plays it on the spot (crouch with the staff levelled, a fast lance dash, the skid); in a fight he's quicker (about 4.7 blocks a second, 6.2 in the Rage), sweeps more often, throws poison much less (about a quarter to a third of the time at range), and from 5-24 blocks often charges: a 0.4 s crouch, then a dash to where you were standing (dodge sideways), 6 damage then straight into a sweep, a skid and a half-second pause if he misses; the charge's squeal.
- **Rage Wand teams:** right-click in the air: the crystal changes colour (blue, red, green, yellow, purple) and the team name shows above the hotbar; hit mobs with different colours: same-colour mobs never fight each other, not even natural enemies (a blue iron golem and a blue zombie, a blue pillager and a blue iron golem: no chasing, no swings), also when the second one is coloured a few seconds after they started fighting (they stop at once), and they stay calm after an enemy team's mob has come and gone; different colours fight until one team is left, and the winners stay raged on their team; re-hitting a mob with another colour switches it; a raged boss's golems or rats join its team; coloured dust over each raged mob, no outline.
- **Rage Wand and the warden** (fixed October 18 from the user's report): rage a warden and the Rat King on different colours: the warden goes for him, and after each of his burrows, when he's out of the ground again, it goes for him again (it may roar first) and hits him; it never just stands there.
- **Rat King tuning after the play test:** each first-phase burrow brings 10 Plague Rats (the Rage's still 7 Ravagers), and rats keep coming however many are alive; his staff sweep reaches about a block further (4.5 blocks), hits 1 heart harder (9, 11 in the Rage) and knocks you back noticeably further.
- **Boss tuning of October 17:** the Colossus erupts at 70% health (its bar a little under three quarters full); in the Shell a swipe takes about 6.5 hearts, a charge 6, a slam 3.5 (no armour, Normal); the slam throws you clearly further than the roar (about 20 blocks); the eruption's roar takes a heart, the shell burst's two; a Lava Core lob drops 4 lava pools round you (Cracking still 2). The Rat King burrows at 175, 150 and 125 (10, 12, 14 Plague Rats), rages at 100 (half his bar), then burrows at 75, 50 and 25 (8, 9, 10 Ravagers) and no more; a Ravager's bite poisons a little longer. In Blightwood (at night, any world) only rats and the odd witch spawn: no zombies, skeletons or endermen.
- **Rimefall's animals** (step 14 part 3; a new world with cheats on, so Rimefall has its lakes and herds): `/dross showcase rimefall_mobs` puts a male, a female and a calf Rimehorn, a bull, a cow and a calf moose and a Pond Skater in a row with signs; each control button plays its animation on all of them (attack: the flick, the ram, the stab; charge: the Rimehorn's quick low dash); the male has no snow on his back, the calf a big head, the cow and the calf moose no antlers; `/dross showcase mob_sounds rimefall` plays each sound, and the Rimehorn (deep chuffs and rumbles) sounds nothing like the moose (nasal calls, woody clops). Spawn eggs: hit a Rimehorn and its pack comes for you, flicking you up into the air up close and dashing at you from afar (shoot one with a bow from far off: it rushes); feed Frostbloom to a male and a female (`/summon dross:rimehorn ~ ~ ~ {Male:1b}` and `{Male:0b}`): they walk up to each other and make a calf, which never attacks you even when grown and its pack is angry; a bull's ram hurts more than a cow's; a mother with a calf goes for you when you come within about 6 blocks of her or the calf, and gives up once she's about 10 blocks from her calf; a Rimehorn or moose you've angered runs at you head on (not sideways) and gives up after about 24 blocks or half a minute; you can hit a Rimehorn on its face, snout and rump (and a moose on its head), not only its middle; a hurt calf runs off; Pond Skaters skate very fast on ice and slower off it, rear up to stab, and hitting a leg hurts them.
- **Moose coats and the Pond Skater** (October 19-20): a moose spawned in Rimefall (or in a hunter village) has frost in its fur; one from a spawn egg in a superflat Overworld world, or met in the Silverwood Forest, has none; a calf has its mother's; the Pond Skater has no frost, snow or white specks on it, is about 20% smaller than before (its leg hitboxes still on its legs), and at night a lake or pond has at most 1-2 of them, never more than 3 in one area, and they turn up only now and then.
- **Rimefall's big lakes and herds** (step 14; a new world): `/dross goto lake` lands you on a lake's shore: a sheet of ice about 100 blocks across (some patches a smaller one), dark water under it, 4-6 open holes you can fall into that never freeze over, a gentle snowy shore (no cliffs, no dirt walls, no trees or boulders on the ice, no water spilling out); at night at most 1 or 2 Pond Skaters on it (lakes differ), 1 on a patch of ice 20 blocks across or more, none on smaller ice; 2-3 herds of 6-8 Rimehorns in each Rimefall area (1-2 in a small one), away from the lake (`/dross goto biome rimefall` and look round); lone moose (sometimes a mother and calf) in Rimefall, now and then in Silverwood Forest, never round the hub; no zombies, skeletons or bats in Rimefall.
- **The Huntsman's boss bars** (step 14): `/dross showcase bossbars huntsman` shows The Wild Hunt (design 9: a stag skull with his spear and bow crossed behind it), The Huntsman (design 11: the wolf hood with antlers) and Alpha Moose (design 1: the antler frame), draining and filling for a minute; the [angry looks] button (or `... angry`) shows the two blood-red angry looks; each drawn as in `boss-previews/rimefall/huntsman/bossbars/bars.png`, the names readable and nothing overlapping the next bar; no other designs or numbered buttons left.
- **The hunter villages, built from the templates** (step 2, October 20; a superflat world, facing open land, cheats on): `/dross showcase frostfolk_villages` builds the nine Sunken Warrens (3 to a row) and the Huntsman's two a plot a tick (no long freeze), each matching `boss-previews/rimefall/huntsman/villages/` (`index.html`); [go] stands you at each one's way in, [overview] above them all; sunken courtyards with steps down and a roasting fire, lanes between them in loops with bone arches; every igloo one of the hand-designed ones, its doorway on its courtyard's floor (or a short dug way to it), its rooms exactly as in the igloo showcase (beds, chests, the guards, lamps; every skull the right way round); the warren igloos behind the rings joined by covered passages that come into the front igloo through a gap in its wall beside open floor, lit inside; the shrine alone on the snow (villages 3, 6, 9 and the Huntsman's) with a path of lanterns to the nearest steps; 1-2 Rimeberry Patches with a path; a ring of lights round the edge; no clear ice window looking into dirt; no dirt anywhere; the pens' fences two high, the moose (regular villages) or the Rimehorn herd (the Huntsman's) staying in them and never going for you (hit one: it runs); his lodge, yard and the barn at the north, a lane and stairs up to them; run it again: a different half of the decorations, the old animals and guards gone (not doubled); at night no ice melts and no snow layer vanishes.
- **The igloos' second round and the crops** (step 14, October 20): in the showcase every skull faces into its room (the lodge's and the corral's out); the Barracks' two guards and the Long Hall's four stand in a skull, blue leather and a stone sword (the Long Hall's facing the table), and a rebuilt plot doesn't double them; the halls and the shrine have 2-wide doorways; the shrine is three domes (statue, Hall of the Fallen, Offerings Chapel); the Huntsman sleeps in a triple bed; the barn's lanterns hang on short chains from the middle of its beams; the Root House, the Lichen House and the Rimeberry Patch (No. 18-20) are full of crops at mixed ages that grow by their lanterns; the bushes are two blocks tall, right-clicking either half picks berries and it regrows; Frostroot and Snow Lichen planted on farmland, bone meal grows them; the crate and the basket craft from nine and back; Rimeberries breed Rimehorns and Snow Lichen breeds moose (a bull and a cow).
- **The igloo templates and decorations** (step 14; a superflat world, cheats on): `/dross showcase frostfolk_igloos` builds 20 igloos and 58 decorations in rows facing you, a plot a tick, each with a numbered sign; [go] stands you at each doorway; every igloo's way in a plain gap 1 wide and 2 tall (the lodge's 3 wide, 4 tall); inside, every bed whole and on its own or in a pair round a nightstand, every chest opens, nothing floats on a slab, every lamp somewhere it makes sense (no random lanterns or sea lanterns), no dark corner at night (`/time set night`), fires with a smoke vent; the halls have no beds; the lodge's antlers are inside (no holes in its wall), its skulls and the corral's face out; the barn lit at the back, a chest downstairs and one in the loft; the decorations: sleds with plank decks, the light designs, the new ideas. The user picks the igloos they want and names the decorations they don't.
- **The Huntsman's fight** (step 14, October 20; a superflat world in survival, cheats on): `/dross boss arena huntsman` builds the snowy arena, its [Summon the Huntsman] button (or the Huntsman Spawn Egg) brings him riding the Alpha Moose, calm; hit either: he blows his horn and The Wild Hunt's bar appears (one bar for both); in the saddle he thrusts his spear, shoots, whirls and throws the bola (held still 2 s, then slowed), blows the horn (pushed away, slowed), rains arrows round you with no warning (each hit frosts you), the moose charges (about 6.5 hearts) and kicks you when you're behind it, and circles you while he shoots; at 0 the moose rears, he leaps off and blows his horn, two full bars (The Huntsman, Alpha Moose); on foot he combos, leaps, throws his spear (it comes back), takes an aimed shot after a frost glint (frozen), backsteps and shoots; the moose rams, tosses you high, stomps, bellows, and stamps cracks across the snow that burst into ice spikes under you; kill one: the other's bar turns blood red and it's quicker and harder-hitting; kill both: "The Hunter Hunted" (also for a friend within 40 blocks), the bodies vanish in a puff of snow; walk more than 64 blocks away for 30 s: they're back to full and calm, him in the saddle. They never hurt each other.
- **The Huntsman's fight fixes** (step 14, October 22; a superflat world in survival, cheats on): `/dross boss arena huntsman`, summon him and walk towards him: he blows his horn when he sees you (about 30 blocks), before you hit anything; in creative he ignores you; a Pond Skater near him is hunted too; arrows and sword hits on the rider hurt him and take the Wild Hunt's bar down; the moose turns smoothly and always faces where it runs (no running sideways), its circle round you a smooth ring, its gallop and his bounce in the saddle in step with its speed, no flicker between walking and running; at the split the moose rears on the spot and he lands beside it without sliding; on foot he backs off when you come close and circles you at range while the moose comes in, and the two never walk through each other; when either dies it plays only its own death (no red flash, no tipping over, no legs through the ground); with the Rage Wand, raging either one colours both, and a raged Hunt fights a raged Rat King of another colour.
- **The cloak and the moose** (step 14, October 22): `/dross showcase boss_designs huntsman`: play every riding animation with the moose idle, walking, galloping and charging, and each of the moose's moves under him (kick, toss, stomp, bellow, eat...): his cloak never shows through the moose's back, rump, tail or hind legs; it lies on the saddle and drapes over the rump without floating far off it.
- **The Moonsilver Spear** (step 14, October 22; survival): craft it (two sticks on a diagonal, a Moonsilver Ingot at the top right); held, it's a 3D spear in first and third person, a flat icon in the inventory; a stab hurts and freezes a mob (frost, shaking, slow) for about 4 s; hold right-click and let go: it flies like a trident, pointing the way it flies, hits and freezes, and comes back to you; the Huntsman's thrown spear is the same spear, bigger; the Planted Moonsilver Spear (creative tab) stands upright about 1.75 blocks tall.
- **The mounted skulls** (step 14, October 22): from the creative tab, each skull placed on top of a fence or log stands facing you, placed against a wall hangs on it facing out (each of the four ways); the antlers and the Rimehorn's clear ice horns look right (no flicker, the ice see-through) in the hand and the inventory; kill the Alpha Moose: its skull drops; a bull moose or a Rimehorn now and then (with Looting more often), never a cow or a calf; in `/dross showcase hunter_villages` and `hunter_igloos` the antler posts, gate, lamps, trophy board, palm antlers, skull posts, skull lamps, the lodge's and barn's doors and the corrals have the 3D skulls (no birch-fence antlers left) and the spears are planted spears (no lightning rods); nothing stands inside their antlers; the barn's gables meet its end walls (no slit).
- **The October 23 fixes** (step 14): in a fight, the Huntsman in the saddle never lags, shakes or turns apart from the moose while it moves and he aims or shoots (they're one model now); at the split the moose rears, neighs, and he springs off once it's well up, lands beside it on his feet without sliding and his own model takes over; the three skulls are life size (the Alpha Moose's antlers about 5 blocks across, a bull's nearly 4, a Rimehorn's 2.8 tall), on a post, on a wall and in the trophies group; `/dross showcase hunter_igloos`: the lodge's doorway under the Alpha Moose's skull opens into a long, ribbed corridor with six skulls facing in (bulls over your head, Rimehorns lower, across from each other), lit by three lanterns, then his hall.
- **The October 23 second round** (step 14): in a fight, the moose and the Huntsman glide smoothly at a gallop (no
  hopping); hit the Alpha Moose on its rump, its back legs, its chest, its front legs and its head: every hit counts;
  his arrows from the saddle never stop on the moose's head; the skulls have no teeth (the jaw ends cleanly); the
  Cinder Colossus Spawn Egg is a dark stone egg with a glowing lava crack, the Rat King Spawn Egg his crowned rat face
  (the crown centred), the Huntsman Spawn Egg his dark slate wolf hood with two white fangs over a black face and his
  blue eyes.
- **The October 23 third round** (step 14): in the Wild Hunt (its bar 250) the Huntsman attacks while the moose
  does: up close the moose rams, tosses, stomps or bellows while he spears or blows his horn; at range it charges or
  circles while he shoots (when you're on his left), throws the bola or rains arrows; in the rain his 12 arrows shoot
  up fast out of his bow and vanish high up while still climbing, then 48 streak down out of the sky round you about a
  second later, steering after you as they fall (you take a few); against a Pond Skater they hit it too; on foot at range he never just circles: quick shots between his big
  moves; his backstep shot glides him back with the leap and he's ready as he lands (no jump forward at the end); he's
  a tenth smaller (about 4 blocks to his hood), still sitting on the saddle, his hitbox matching; the skulls are bone
  copies of the live heads (the Alpha Moose's as big as its head).
- **The fight fixes and the skulls of October 23** (step 14): in the Wild Hunt his arrows hit you even while you sprint across his line, and every arrow of his frosts and slows you; he shoots ahead past the moose's head, to his right, to his left and back over his shoulder, so the moose needn't turn side-on; right next to the moose he mostly spears you; run away and the bola comes; the moose's stamp ends in a clump of small see-through ice spikes, then a big one 1.5 blocks tall bursts up under you, throwing you up, slowing and frosting you; he goes for grown Rimehorns, moose and Pond Skaters, never calves or penned animals; at his village he's already riding his patrol round it when you arrive; skulls on posts and blocks lie level on their jaw, and their hitbox fits the skull.
- **The Huntsman's trophies** (step 14, October 23): `/dross showcase trophies huntsman` places the five in a row facing you (Riding Down, Rain of Arrows, The Rearing, The Rearing Shot, The Parting Shot), each matching `boss-previews/rimefall/huntsman/trophies/trophies.png` (its first view is what you see standing in front of it), fitting its block with nothing poking out; the ice see-through, their eyes glowing at night, the moose's breath now and then, snowflakes off No. 5's spikes; right-click turns one through the five; in the creative tab and in the hand they're the 3D figures; beat the pair (a friend within 40 blocks too): each gets a No. 1 straight into their inventory.
- **The villages on the land** (step 14, October 23; a new world, cheats on): `/dross locate villages` and [go]: each
  courtyard and its igloos sit on their own ground, the land between the parts left as it was (its trees and hills),
  the lanes climbing between courtyards at different heights with a stair at each step (and the passages between
  them too), the decorations each standing on solid ground (nothing floating, nothing buried), no flattened ring round
  the village; no packed-ice squares in the floors; the barn's corral posts topped with skeleton skulls; no moose or
  Pond Skaters turning up inside the village (only the penned ones); a penned moose or Rimehorn that gets out of its
  pen fights back like a wild one.
- **Hunter villages in Rimefall** (step 14, October 23; a new world, cheats on): `/dross locate villages` lists the 5 nearest with [go] buttons (the Huntsman's in amber); each [go] (and `/dross goto village`) lands at a village's way in, on levelled snowy ground that steps gently back to the land (no cliffs or dirt walls), no trees, boulders or ice spikes in it, never on or by a big lake; `/dross goto lair huntsman`: within a few seconds he and his Alpha Moose come, him in the saddle, calm, already riding his patrol round the village (a loop just outside its lights); walk up in survival: he spots you and the fight starts; beat both: going back, he never comes again; on Peaceful he never comes.
- **The Frostfolk** (step 14, October 24; a superflat world, cheats on): `/dross showcase frostfolk` lines up eleven
  of them about 2 blocks tall (the warriors in front, the workers and the elder behind) on snow with signs, matching
  `boss-previews/rimefall/frostfolk/frostfolk.png`: a pillager's build, blue hoods each in its own style (the farmer's
  with a Rimehorn's horns), no face under the hood but black with two blue eyes that glow at night, gloves (no skin
  anywhere), the elder's small white scar over his right eye (no eye there: one blue eye) and his white beard; each
  holds its tool in its fist, never through its arm: the spears, the pike, the crook, the hoe and the rod upright out
  of the front of the fist, the axe and the cleaver held out ahead like a Minecraft tool; the archer's bow on his back
  until he shoots, the elder's sword in its sheath on his back until he strikes (he reaches over his shoulder for it),
  the tanner's hands empty; the fisher's fish hanging from his hook; each button plays its animation on all of
  them (the archer shoots, the horn-blower blows his horn); right-click one: a line in chat and its voice (the elder
  sounds older and has seven lines). The Dross tab has three Frostfolk eggs (Warrior, Worker, Elder): the warrior and
  worker eggs bring a different calling of their kind each time. From the eggs (survival): they wander and hum; hit one
  and it fights back until you walk about 16 blocks away; kill one: it tips over and flashes red like a vanilla mob,
  every horn-blower blows his horn and the others rush you with a shout until you leave their village; hit the elder, walk well away and come back after 10
  minutes: he's calm; a Pond Skater spawned beside them fights them, and when one hurts a villager the others near come
  to help.
- **The villages' frame rate** (step 14, October 24): in the Huntsman's village it stays smooth (measured about 180-280
  fps on this computer, from 47-84 before); 64 and 65 villagers there, a regular village 15-35, never more than 2 in a
  Barracks (the other warriors in the courtyards); their fires look and crackle like campfires with only a wisp of
  smoke now and then; Rimehorn herds and the Huntsman look the same as before (their ice and glow intact).
- **The Rage Wand on the Huntsman** (step 14, October 24): rage the Huntsman (or his moose) one colour and the Rat King
  or the Cinder Colossus another: the Wild Hunt fights them with its real moves (spear, arrows, the rain, the bola,
  the horn; the moose's charge, kicks, bellow and stamp), never just headbutting, and when the Colossus's golems climb
  out and come for them they turn on the golems first, then go back to the Colossus; the archer Frostfolk carries his
  bow level through the middle of his fist (raising it upright to shoot), a brown box of a quiver on his back with
  four small ice fletchings sitting in its top, lined up with it (the elder's sheath one straight line too); Pond Skaters go for the Huntsman, the Alpha Moose, moose and Rimehorns, and those
  fight back.
- **The Huntsman's fourth round of October 25**: in the bedrock arena, rage him and the Colossus on different colours:
  after the split, a golem that goes for him gets his spear, and his arrows and rain at a golem never hit the Colossus
  behind it; his arrow rain lands close round you (you take several, half a heart each, and they don't shove you);
  backed against the arena's wall he slides along it instead of running into it, and the moose circles back the other
  way at a wall; in any village no igloo cluster has more than 3 passages. (The Alpha skulls, the spear's
  enchantments and the moose mother: confirmed by the user, October 26.)
- **No spear through a roof** (October 26): in a new world's Frostfolk villages (`/dross locate villages` and [go]), and
  in `/dross showcase frostfolk_igloos`, no planted spear pokes up through an igloo's snow (the Twin Hunters' and the
  Workshop's now stand a step in from the wall).
- **The October 30 second round**: every moose has two white eyes; the Emberdactyl's wing flap throws you clearly
  further (about 25 blocks); its grab: it flies in close and swoops onto you, always catching you (never a claw swipe
  over your head that misses), lifts you, holds you a moment and drops you a bit higher than before (the young higher
  still), the fall still taking at most half your health; neither Emberdactyl goes through walls, hills or the
  bedrock arena's roof; the Huntsman ignores you in creative (even after you hit him, even on a Rage team); in the
  bedrock arena with the walls closed nobody goes for a mob in another section until the walls open; the Rat King
  takes no damage from fire or lava (no burning); rage a Wither one colour and some mobs another: it shoots its skulls
  at them (no floating at them); rage an Ender Dragon (`/summon ender_dragon`, in the bedrock arena) against mobs of
  another colour: it charges through them, swings round and spits fireballs at them, and with nobody to fight circles
  over where you raged it (never off to 0 0); hit the Huntsman or the moose in creative: they never go for anything
  you can't see (no cave mobs); the young's fire a trail 2 wide; neither Emberdactyl sinks through the bedrock floor,
  and their own fire never hurts them; a raged Ender Dragon (pink) or warden (blue) shows a health bar at the top of
  the screen while you're within about 96 blocks, gone when it dies or you walk away; fly the Emberdactyl (and its
  young) along the bedrock arena's walls and its dividing walls: its wings stop at the wall instead of passing
  through it, and it turns away from walls without swinging a wing into them.
- **Hermit crab caves, round 2** (November 2; the user's three picks since November 3): `/dross showcase hermit_caves`
  builds the three in a row, each matching `boss-previews/cinder_wastes/mobs/hermit_caves/`, the Long Gallery (bigger,
  its right-hand end tidier) inside a hill; walk in from each way in (no
  stairs or slabs, no jumps over a block, no dark corners at night); the two underground ones under a low ash mound,
  a loot room behind a crawl (decorated pots to break, suspicious gravel to brush, a barrel); one hermit in each cave;
  no lava flows anywhere; in a new world `/dross goto hermit_cave` lands you at a den dug into a real hillside (the land
  over it, no lining showing) or at a mound on flat land, never inside a Colossus lair's or Emberdactyl volcano's
  ground.
- **The Cinder Wastes' mobs** (October 31): from their eggs (survival): both ignore you until hit; the Pallbearer
  roars (you're slowed), swipes and slams; the hermit (a different shell each egg) snaps and pinches, its neighbours
  join in, and sometimes it hides in its shell (hits barely hurt), peeks and comes out; they walk without sliding feet;
  run away and they give up; in the Cinder Wastes hermits and the odd Pallbearer spawn among the golems, never half
  inside a bank; each hermit crab cave has 2-3 hermits in it (the showcase's too).
- **The survivors' camp in the hub** (November 3): in a new world, go through the portal (or `/dross goto hub`) and out of the spire's gate: at the foot of its front steps, west of the road, camp 3A (the slab of the crown on its pillars, the blue fire, the benches) matching `shrine-previews/hub_camp/camp_3A_fallen_stones_a.png`; the Blind Oracle standing on his blue runner before his seat facing the road, the Ragged Seeker by his bed; they walk round the camp (the fire, the books, the tools, the road) and never up into the spire; knocked well out of the camp, they pop back; `/dross showcase hub_camps` builds one spire with 3A.
- **The Emberdactyl in E1B's look** (November 5): `/dross showcase boss_designs emberdactyl` shows one adult, E1A,
  in the look the user picked (round 5's E1B: its bill, jaw, half moon, horns and tail its body's dark obsidian with few
  lava spots, a little lava on its body), as in `boss-previews/cinder_wastes/emberdactyl/E1A_emberdactyla.png`; the one
  hovering over the volcano, the fight's adult (`/dross boss summon emberdactyl`), its trophies and its death's broken
  pieces wear it too.
- **The Emberdactyl's ledge, any volcano** (November 3): `/dross boss arena emberdactyl` at night in the Overworld (or in
  the Dross): no zombie, skeleton or other mob ever turns up on the ledge it waits on, while they still spawn on the
  flanks lower down.
- **November 2 fixes** (a new world): magma, fire and lava never hurt a Pallbearer or a hermit (stand them on magma);
  the Pallbearer walks with long strides, never stuttering, and his walk never flickers to his idle as he slows; hit a
  hermit: it hides each time it loses a quarter of its health (not before), hits in its shell take half, and a big
  hit still kills it; in the Cinder Wastes hermits come one at a time and Pallbearers far apart; nothing spawns on the
  Emberdactyl's ledge; its hoard is gold ore and gilded blackstone (no gold blocks); chase a raged Emberdactyl's
  target far from its volcano and come back: no second Emberdactyl; the adult acts sooner between moves; its wing
  buffet throws you clearly far; its grab only reaches for you when it's close; summon one in the bedrock arena and die
  or walk outside: it never gets out; the Rage Bow fires instantly where you look (hold to keep firing), a beam of its
  colour, no arrows.
- **November 1 fixes**: rage a Wither and a warden on the same colour and some mobs on another: the two never go for
  each other; rage the Rat King against something flying (a raged Emberdactyl, a Wither): he throws plague balls up at
  it; kill an Emberdactyl standing on the bedrock arena's floor (stuck after its dive): it lies down on the floor, never
  falling through it. In the bedrock arena, rage the Emberdactyl one colour and a Wither (or its young) another: it pecks
  at it in the air, three quick bites with its jaw snapping shut, its body surging forward with each; fly at it with
  elytra in survival and it pecks you out of the air.
- **Many raged at once** (October 31): sneak + right-click with the Rage Wand at a crowd of mobs: a beam of the
  wand's colour, rings on the ground, a roar, every mob within about 8 blocks raged onto its team; the Rage Bow (Dross
  tab) needs no arrows, its string and crystal show its team's colour (sneak + right-click to change it), its arrows
  trail that colour and rage every mob within about 5 blocks of where they land; in the bedrock arena (2 teams, walls
  open), mobs at its two far ends find each other and fight.
- **The bedrock test arena with teams** (October 30): `/dross boss arena bedrock 3` builds it 89 across under a
  bedrock roof 48 up, divided by two walls up to the roof into three equal sections with blue, red and lime glass in their
  floors; the section buttons take you to each; spawn mobs in each section, [Team up by section] colours them, [Open
  the walls] lets the teams meet and they fight, [Close the walls] puts the walls back; the Emberdactyl summoned in it
  flies under the roof (never up through it or over it) and its tornadoes stay on the floor. `/dross rage team @s
  red` in survival: raged red mobs leave you alone and fight beside you, other colours come for you; `/dross rage
  clear @s`. Hold the Rage Wand: every raged mob and team player round you sparkles in its colour. Hit the trader with
  the wand: he's raged (he headbutts) and fights another colour's mobs. The Emberdactyl dying near a ledge or a hill
  never rises to lie down, and its pieces land on the ground.
- **The bedrock test arena** (October 25): `/dross boss arena bedrock` (cheats on) builds a square bedrock floor
  61 blocks across round you with glowstone set in it, bedrock walls 8 high with glowstone bands, open sky; its three
  buttons summon the Cinder Colossus, the Rat King and the Huntsman; at night (or in the Dross) nothing spawns in it
  by itself, and the bosses' fights work in it (the Colossus's charge stops at the wall, the Rat King burrows in the
  bedrock floor, the Huntsman's rain falls in it).
- **The way in's moose skulls** (step 14, October 24): every Frostfolk village (`/dross locate villages` and [go]) has
  a moose skull with its antlers on a tall post either side of the top of its main steps, facing you as you come in.
- **Villagers in the villages** (step 14, October 24; a new world, cheats on): `/dross locate villages` and [go]: the
  village is busy (a regular one 15-35 villagers, the Huntsman's 64-65): the elder in the meeting hall, the butcher in
  the Cookhouse, a farmer in each farm, warriors in the Barracks, people in their homes and round the courtyards' fires;
  none stuck in a wall, a bed or a doorway; they wander but stay round their part of the village; hit one and it comes
  after you, then walks back; the Huntsman fighting near them never hurts them; `/dross showcase frostfolk_villages` built
  twice doesn't double them. Watch the frame rate in the Huntsman's village (about 65 of them).
- **The Huntsman's chase** (step 14, October 24; survival, at his village): let him spot you and run straight away
  from the village: he chases you, then about 24 blocks past his patrol loop (60 until November 19) stops and keeps
  shooting (arrow rain too)
  while you're within about 40 blocks; get further (or out of Rimefall): they let you go and walk back home, still hurt
  (they never vanish); come back within 3 minutes: they're still hurt and fight on; stay over 64 blocks away for 3
  minutes: both back at full health (a dead one back too), him in the saddle on his patrol; stand just outside
  Rimefall near his loop: he doesn't start a fight with you; after the split the moose bellows less often.
- **The Huntsman keeps to his village** (November 19): watch him on his patrol for a while (`/dross goto lair huntsman`, in
  creative so he ignores you): he hunts Pond Skaters, moose and Rimehorns only inside or just outside his loop, never
  running off into the land round it or another biome to kill things, and comes back to his loop after each hunt.
- **The villages' paths and banks** (step 14, October 24; a new world, `/dross locate villages` and [go]): every path
  over the snow (to the shrine, the Rimeberry Patches) has a stair wherever it steps up a block onto ground that goes
  on, along it and where it meets the steps out of a courtyard, and no stairs round a single block; no windbreak or
  other decoration floats; no path block floats over the ground or is buried in it; round each courtyard the
  ground stays level for 2 blocks before it eases back to the land, and no bank anywhere in a village shows bare dirt
  (snow or Hoarfrost instead).
- **The Rearing Shot** (step 14, October 24): `/dross showcase trophies huntsman`: No. 4 shows the moose rearing, its
  front hooves up and its neck stretched out, him turned in the saddle with his bow drawn and the arrow level, pointing
  back over its rump (as in `boss-previews/rimefall/huntsman/trophies/trophy_4_rearing_shot.png`).
- **The Huntsman's sounds** (step 14, October 23): in a fight he howls when he spots you, then blows his goat horn; his arrows twang deep, the rain whistles down round you, a frost arrow hit crackles, the bola whirls, whooshes and wraps round you as it hits; his grunts, hurt and death sound like a man; the Alpha Moose clops when it walks and thunders at a gallop, bellows, rears with a scream, kicks, rams, stomps, its stamp cracks the ice and the spikes burst up glassy; neither chatters while frozen in the showcase. `/dross showcase boss_sounds huntsman` plays every version.
- **Lights inside the villages and their stairs** (step 14, October 22-23): `/dross showcase hunter_villages`: tall lamp poles round every courtyard and along every lane (their arms over it), courtyards and lanes lit at night with no dark corners; every staircase up out of a courtyard and to the lodge ends on a flat snow landing at the ground with a lantern post beside it, nothing in the way over it; no bone arch over the stairs.
- **The Huntsman's model fixes** (step 14, October 20): `/dross showcase boss_designs huntsman`: his spear a plain pole with a collar and its ice spike; the quiver out at his side with an ice-blue top, clear of the cloak; the cloak shaped and never through the moose at a gallop; in every shot the string never touches his hood or antlers, his bow arm straight in the rain and nearly so in the aimed shot and the backstep, his drawing arm never through his chest or hood; the bola visible, whirled above his right shoulder and thrown (`bola_throw` on foot, `ride_bola` riding; no snare throw); the leap strike's spear over his shoulder, not through his head; his death's arms in front of him, never through his chest.
- **The Huntsman's and the Alpha Moose's animations** (step 14): `/dross showcase boss_designs huntsman`: him in the Alpha Moose's saddle, on foot, and the moose alone, matching `boss-previews/rimefall/mobs/` (`index.html`); riding: `ride_thrust` (arm back, then under the antlers and back out to the right: never through them), `ride_shoot` and `ride_rain` (the bow arm straight, arrows taken from the saddle's quiver, three at a time in the rain, real harmless arrows fly), `ride_horn` (held at his lips for the whole call), and with each of the moose's moves (`back_kick`, `antler_toss`, `stomp`, `eat`...) he moves with the saddle, never floating; his cloak always lies on the rump, no quiver poking through it; `rear` or `death` on the moose carrying him: he leaps off as it rears and lands on his feet beside it without sliding ([reset] puts him back); on foot: `aimed_shot`, `arrow_rain`, `backstep_shoot` (a leap back with a shot at its top, the landing three blocks back, the spear flying back to his hand), `horn_blow` (a 2.5 s goat horn placeholder, the horn at his lips as long as it sounds), `death` (the spear slips at once and topples clear in front of him, he falls on his back and stays down); the Alpha Moose's `death` (a loud bellow as it rears, down onto its side, resting on the snow, not floating; it stays down); his hood's pelt never cuts into his mantle when he turns his head; his eyes, the moose's eyes and the ice glow at night; nothing flickers.
- **Rimefall picks** (step 13; superflat world, cheats on; the 13 models now, the description below is round 2's: also check the Huntsman three times (6A riding, 6A1 on foot, 6A2 the Alpha Moose alone), his wide grey bearskin cloak with its worn, ragged end (over the rump and hanging behind it riding, to his boots standing; fur outside, leather inside), his legs joined to his hips (thighs over the saddle, boots in the stirrups; standing, real legs), the horn across his belly, the bow across his back over the cloak, the Rimehorns at about 4.5 tall and 8 long; and the Aurora Eel's serpent eyes (a violet-teal-green gradient) and lids, its tail ending dark purple, its fins and length, the Fisher's mouth (nothing red poking out past its lips) and yellow eyes, the Huntsman 6A at about 7.7 blocks (6H's bone pauldrons and bearskin, the wolf face, the deer antlers, the ice spear resting in its leather cup on the saddle, the bow on his back, the quiver of arrows on the saddle), the tan reins running under the moose's eyes and outside its neck to his fists, the moose's antlers in one piece, the Rimehorns' coat of straight layers (nothing cutting through anything), their black eyes, the head running smoothly from neck to a short muzzle, the small horn on top of the head and the big one off the top of the nose, no solid strip under the skirt or the soldiers' capes (from below), nothing under the chin or throat, icicles touching the skirt and 7B's flat snow, the Snow Angel's clear ice spikes, the soldiers with no stray ice, and that nothing floats anywhere): `/dross showcase boss_designs rimefall` builds the snowy gallery (calcite walkway, no lights, packed ice posts with signs), the bosses first and then the regular mobs behind their own signs; all 23 stand there, each matching its picture in `boss-previews/rimefall/`; the Reaching Hand's fingers wear the Frostbitten Log's bark and its mound looks like Hoarfrost blocks; the Fisher's cabin is real blocks (spruce, glass, door, stairs, bricks) with warm windows, hanging on its line (5A) or on the ice in its jaws (5B), and its lanterns are lit; the see-through ice shows what's behind it (the Snow Angel's wings and halo, the eel's body and its glowing spine, the shark's lake ice, the Fisher's fangs, Rimehorn's horns); at night the eyes, halo, curtains, crystals and windows glow; nothing flickers and no face is missing (the models skip the faces nobody can see); the giants don't vanish when their feet leave the screen; each [go] button stands you facing that one; right-click shows its label, name, variant and height.

- **The fire servant candidates** (step 15, October 26; checked by a scripted in-game run, not yet by the user): in a
  superflat world, `/dross showcase boss_designs cinder_wastes` builds the gallery on blackstone (about 230 wide):
  the fifteen originals in a row facing you across the walkway (No. 1 on the left), each one's three variations behind
  it, a sign before each; each matches its picture in `boss-previews/cinder_wastes/servants/` (`index.html`); the chat's
  letter buttons stand you by each model, [overview] above them all; flames look like Minecraft's fire and glow, glass
  (the Widow's molten belly, the Lamplighter's lantern, the clearwing moth) shows what's behind it; at night lava,
  embers, eyes and flames glow; right-click one: its label, name and look.
- **The Emberdactyl's rounds 4 and 5** (step 16, October 27; checked headlessly): `/dross showcase boss_sounds
  emberdactyl`: the adult's three screeches an octave deeper than the young's (pick one), a numbered button for each
  version, and the rattles, wingbeats, gust, dive and talon crunch taking turns; the adult's eyes the ember slits, the
  young's plain amber; screech: its teeth open with its jaws, only its tongue in its mouth; gust: its wings close
  together over its back (touching, never through each other) before the big beat; fly, glide, hover, dive: the wings
  never cross each other or go through its body, the inner membranes don't stick up; perch, walk, snap: the wings
  neatly furled, no stray slivers; flames and embers falling from its wings as it flies; its three deaths (death,
  death_break: its wings and crust breaking apart; death_crumble: a heap of rock), each closing its eyes as magma cracks
  glow over it (pick one); the young's death hardening into an obsidian statue that stays; the eggs dark obsidian
  fading to violet, the cut-open one all lava inside; no eye studies left; the hoard's chests empty. Round 6: dead, its
  wings lie flat on the ground and its head rests on the ground (no neck holding it up); death_break's wing pieces and
  crust chunks fly up into the air and land flat; death_crumble collapses into a heap of rubble, wing tips first;
  the adult always screeches version 1, its death cry as deep as its screech, rattle 2 deeper; the young's screech is
  squawk, squawk, scream. Round 7: its only death is the break (no death_break or death_crumble buttons): its bill,
  jaw, horns and crest fly off too, and every piece ends lying flat on the ground, none hovering.
- **The Emberdactyl's gallery and volcano** (step 16, round 3 of October 27, built overnight; checked headlessly, not
  in-game; the user saw rounds 1 and 2): in a superflat world, `/dross showcase boss_designs emberdactyl`: the adult
  (33 blocks across its wings), slimmer, its half moon along its whole bill, its new scalloped wings, the young with
  more lava, the eggs with thinner shells, each matching `boss-previews/cinder_wastes/emberdactyl/` (`index.html`); the
  adult and the young hover, beating their wings; each animation button (hover, fly, glide, dive, screech, gust, grab,
  snap, perch, walk, death) plays on both, matching the GIFs in `animations/`, with its sound (the screech is loud and
  carries); right-click one: its next animation; the giants drawn whole as they move (no wing vanishing at the edge of
  the screen); the volcano goes up behind them without the game freezing; [path]: a road lined with pale bone blocks
  and dotted with glowing shroomlights winds up the cone, easy to follow by day and night; at the lookout two chests
  (empty) and heaps of gold; gold in the nest's ring round the egg, ores glinting in the crater wall; the lava
  never spills or flows; the egg in the nest, the adult hovering over it. `/dross showcase boss_sounds emberdactyl`
  plays each sound (pick a screech).
- **Emberdactyl volcanoes in the world** (step 16, October 29; a new world, cheats on): `/dross goto lair emberdactyl`
  says it's building the nearest volcano, then lands you at the foot of its path facing up it; the volcano stands on
  the real land (its foot meeting the hills, stepping down to lower ground a block at a time, no floating rock, no
  cliffs of dirt), its lava never flowing out; the path from the land up to the lookout; flying round the Cinder
  Wastes, a volcano in one area of every three, never where a Colossus lair is; `/dross goto biome cinder_wastes`
  never lands on one.
- **The Emberdactyl's fight** (step 16, October 29; a new world in survival, cheats on): `/dross goto lair emberdactyl`,
  walk up: its egg in the nest, the Emberdactyl perched on the rim facing it; within 60 blocks of the volcano's foot it
  screeches (heard from far), lifts off and its bar appears ("Emberdactyl: The Sky That Burns"); it circles you and
  dives (stuck on the ground 3 s after: hit it), sends fire tornadoes that pull you in, burn and throw you up, strafes
  low breathing fire (fire left on the ground), grabs you and drops you from about 20 blocks (over the crater's lava),
  buffets and screeches you about 20 blocks away; on the ground it snaps its beak; at half health it gets faster, makes
  3 tornadoes and the crater rains lava bombs; it never goes more than 100 blocks from its nest; beaten it breaks apart,
  the egg cracks open and the young bursts out (much faster, its own bar "The Ember That Remains"); beaten, it hardens
  into obsidian, you get "Wings Clipped" and trophy No. 1; going back later, nothing comes again. Spawn eggs: the adult
  hovers alone over where it was spawned and fights there (no young after); the young's egg too.
  `/dross boss arena emberdactyl` builds a volcano in front of you with both (a few seconds' freeze);
  `/dross boss summon emberdactyl` / `emberyoung`. Watch: its hitboxes (wings, head, tail hurt it), its flight over
  hills (never inside the ground), the frame rate round it, the grab with a real player.
- **The Emberdactyl's second fight fixes** (step 16, October 29; a new world in survival): at its volcano it perches on a
  flat rock ledge on the rim, facing out over the flank, nothing of it inside the rock; from far off it glides at you
  low, fire dropping off it, and dives once it's close (no tornado to start); grabbed, you hang from its talons and can
  look round freely, it moves you smoothly (no stutter), sneaking lets you struggle free, and it drops you from no
  higher than a fall that takes half your health (that's all the fall takes); standing right under it, its pecks hit
  you, each splashing rock and embers round where its bill strikes; the young drops fire on the ground wherever it
  flies; the hatched egg lies broken apart in the nest: a low bowl full of lava, pieces of shell splayed out round its
  rim and lying round its foot, no black inside. The Admin Sword kills a Colossus, Rat King, Huntsman pair or
  Emberdactyl young in any stage and you get its advancement and trophy. The advancement icons in the Dross tab: the
  sword in the stone (Set in Stone), the Rat King's crown down the drain, the Huntsman's mounted hood with its eyes
  crossed out.
- **The Emberdactyl's third look fixes** (step 16, October 30): stand a few blocks past the tip of its beak while it
  pecks: each peck hurts you (a burst of rock and embers round where its bill strikes); the adult screeches seldom and
  dives, pecks and sends tornadoes more; from their spawn eggs (or `/dross boss summon`) both screech and fight at once,
  even with nobody near; rage the adult one colour and the young another: they fight each other in the air (talons,
  buffets, screeches, tornadoes reaching up for them); hovering, gliding and on its perch its head moves slowly with
  no snap back; its eggs are A11 and Y12. Then: the young leaves a solid band of fire about 5 wide behind it wherever
  it flies or glides (no gaps), and fire keeps dropping under it while it hovers; the Huntsman's icon has small X's
  over his eyes, his fangs showing; every moose (snowy or plain, bull, cow or calf) has two dark eyes; caught in its
  talons by its volcano, you're carried up and dropped close to where it caught you, never taken over the crater.
- **The Emberdactyl's boss bars, eggs and trophies** (step 16, October 29): `/dross showcase bossbars emberdactyl`
  shows the Winged Volcano bar, the adult's over the young's (the user's pick: design 2's wings, design 3's volcano;
  the fight's bars look the same); the spawn eggs in the tab are the user's picks, A11 and Y12 (the sheets
  `boss-previews/cinder_wastes/emberdactyl/spawn_eggs/`); `/dross showcase trophies emberdactyl`
  places the five picked trophies in a row (Guardian of the Nest, Into the Fire, Obsidian Beak, Reborn, Twin Screech;
  right-click cycles; in hand and in the tab).
- **The Cinder Wastes' mobs' animations** (step 16, October 27 overnight; checked headlessly): `/dross showcase
  cinder_mobs`: the Pallbearer and the eight hermit shells in a row (no knight's helm or charred stump), each idling;
  the Pallbearer's coffin fire and the brazier hermit's fire flicker and rise; his censers hang beside the coffin and
  never swing through it; the buttons play walk, swipe, slam, roar, snap, pinch, hide, peek, come_out and death (each
  on whoever has it), matching `boss-previews/cinder_wastes/mobs/animations/`; each hermit folds up and backs into its
  own shell through its mouth until nothing of it shows from any side (nothing poking out of the sides); peek: its
  antennae and eyes come out first and look one way and the other, and it stays peeking; come_out: it climbs out. Round
  5: the Pallbearer's fire licks up out of a crack in his coffin's lid and its burnt-through head end (none standing on
  the lid), the black sash clear of his thigh, his swipe a sweep of his whole arm from the shoulder; M2A a real round
  bronze bell lying on its side (lip, waist, crown and loop), the crab's legs coming out of its mouth, not its sides,
  and nothing of the crab showing when it hides; M2C's skull grinning with fangs; M2I's glass sooty (no crab seen through
  it). `/dross showcase mob_sounds cinder_wastes` plays their sounds (the bell's clang, the funeral drum) and the
  Pallbearer's three roars and three deaths (pick one of each). Round 6: the Pallbearer's swipe lets go of the strap
  and sweeps his straight arm out wide; his roar flings both arms open, never into his body; the hermit's antennae
  rise over its claws (never through the big claw); its peek shows only its eyes sliding out of the shell's mouth (no
  claws or antennae), come_out slides them back and climbs out; the skull's mouth an open maw (jaws, fangs, cheekbones,
  the dark set back: no grey bar); the urn lying on its side with a round mouth framing the dark. Round 7: the
  Pallbearer roars with the demon choir and dies with the dying laugh, his bells jangling, fading one by one, a last
  creak; his footsteps clearly louder; the hermit's peek: its eyes and their stalks out of the mouth, well apart; in
  the skull it peers out of the two eye holes; the brazier, geode and shard each have a round rimmed mouth (iron,
  basalt with crystals, obsidian), no black box sticking out past the shell. Round 8: snap: its antennae sweep back
  out of the claw's way (never through it); hide, then peek on each shell: the claw drops a little, the eyes come out
  of the mouth (never through the shell's top or rim), grow to full size, then swing and look clearly left, then right;
  come_out takes them back in the same way.

## Known bugs
Minor issues found during the early-game build. None block playing. Fix them when that area is next changed, and remove the line once fixed.
- **`tools/huntsman/villages.py <numbers>` drops the other villages from the Java table** (found November 18): with
  only some layouts asked for it writes `HunterVillageDesigns` (and the overview page and picture) from its local
  manifest, `tools/huntsman/out/villages.json`, which in a fresh copy of the project holds only the layouts just built.
  After such a run, put the other layouts' rows back from git (or run it with no numbers).
- **The Cinder mobs' tests time out under another test server's load** (Boss area, found November 20, 2026): with a
  second GameTest run (another session's) going on the same machine, the Dross's biome map read about 25 times slower
  (6,000 blocks in 105 s, not 4), and `CinderMobsGameTest`'s land far out (about -9,000, 9,200) never started ticking
  within its 3 minutes: all 7 failed "its chunks never started ticking", even run on their own; in the quiet full runs
  they pass. Not the knight ruins (they only act in the Overworld). Run the suite with nothing else heavy running.
- **One column beside the cathedral not stepped back, on one seed** (World site, found November 5): in a full fresh run
  (world `gt_play_a`) `PortalSiteGameTest.cathedralIsMadeWithTheLand` failed with "1 of 5172 columns round the site are
  further from its ground level y 70 than they are from it (the first: -2916, 2699 (1 out) at y 67, diorite over diorite
  over diorite)": one column of stone a block too low in the staircase blend. Cosmetic. Not looked into yet. Again on
  November 19 (world `gt_knights_1119c`: 5 of 5172 columns, the first 11 out at 3582, -2948, 12 under the ground level y
  126). Again on November 19 (world `gt_icearrow_1119`), bigger: 125 of 5172 columns off round a site on packed ice (the
  first at -1606, 4097, 7 out, y 76 against its ground y 67): a snowy site's blend, worth a look.
- **The portal site's spot past 4,500 blocks, on one seed** (World site, found November 19): in a full fresh run (world
  `gt_knights_1119c`) `PortalSiteGameTest.spotComesFromTheSeed` failed with "the spot is 4667 blocks from the world
  spawn" (its rules want 3,500-4,500 unless relaxed). Not looked into yet. On November 22 (world `gt_grounds_1122`) the
  other way: "the spot is 3062 blocks from the world spawn 0, 60, 0" (relaxed to rule 1, 3,539 blocks from the climate
  sampler's spawn point: the test measures from the test world's 0, 0).
- **The bedrock arena test once found a spot for a zombie on its roof** (Boss area, found November 6): in a full fresh
  run `BedrockArenaGameTest.nothingSpawnsInTheBedrockArena` failed with "a minecraft:zombie could spawn on the arena at
  35, 50, 66" (on its roof's top); the arena leaves blocks with a block entity alone (a chest, a bee nest) by design, so
  one of the test world's own at the roof's height stays and something can stand on it. The world's land, not the arena.
- **The Rift Chapel's ground ring off on one seed** (Villager area, found November 18): in a full fresh run (world
  `gt_spell_1118b`) `RiftChapelGameTest.chapelIsMadeWithTheLand` failed with "the land's ground 1 block(s) round it is 8
  blocks off its floor's level (... -448, 708: stone ... air)" (and 12 blocks, 2 out): a column of its 6-block ring left
  far below the floor. Seed-dependent; not looked into yet.
- **The portal site's spot over its time limit once** (World site, found December 16): in a full fresh run (world
  `gt_r2_anim1`) `PortalSiteGameTest.spotComesFromTheSeed` failed with "working it out again took 6550 ms (6000 at
  most)": a timing check on a busy machine; nothing in `world/` had changed.
- **The portal site 4,711 blocks out on one seed** (World site, found November 18): in a full fresh run (world
  `gt_1118c`) `PortalSiteGameTest.spotComesFromTheSeed` failed with "the spot is 4711 blocks from the world spawn" (the
  test wants 3,500-4,500; one of the relaxed rungs allows 3,000-5,000). Seed-dependent; not looked into yet.
- **The portal site 4,718 blocks out, on one seed** (World site, found November 18): in a full fresh run (world
  `gt_rug_1118`) `PortalSiteGameTest.spotComesFromTheSeed` failed with "the spot is 4718 blocks from the world spawn" (it
  wants 3,500-4,500); probably the rules relaxed to their 3,000-5,000 rung on that seed. Not looked into yet.
- **The portal site's spot once had a beach beside it** (World site, found November 6): in a full fresh run
  `PortalSiteGameTest.spotComesFromTheSeed` failed with "1 places under it are an ocean, river, beach or swamp
  (minecraft:beach at -1744, -3075)"; seed-dependent, like the cathedral's blend column. Not looked into yet. Again on
  November 9 ("4 places under it are ... (minecraft:beach at -2824, 2517)", the site relaxed to rule 1).
- **The rat cave's grand entrance not found once** (Dimension area, found November 9): in a full fresh run (world
  `gt_knights_r2_1109`) `SewersGameTest.ratCaveHasNestHoardAndDrains` failed with "RatCaves.entrancesNear doesn't find
  the grand entrance at 250, 81, -1134 (it finds [])" (the cave itself was right: 40 x 40, its nest and hoard, 1
  entrance leading to it); seed-dependent, not looked into yet.
- **`/dross goto biome cinder_wastes` near a small volcano area** (World site, found November 5): a landing keeps clear of
  every Emberdactyl volcano, and on a small Cinder Wastes patch the volcano's circle can fill all of it the landing looks
  at (the place and three more along the line from where you stand, `GotoBiome.Landing.find`): standing nearest such a
  patch you get "no safe spot was found there" instead of another patch. From the hub the nearest patch never holds a
  volcano. Seen as `GotoVolcanoGameTest` failures (two seeds), whose check now accepts it.
- **A floating Rimefall tree on some seeds** (Dimension area, found October 18): in one fresh GameTest world the terrain check `featuresperbiome` failed with "rimefall site at -6688, 6192: 1 tree(s), fallen log(s), mushroom(s) or fungi hanging in the air, the first at -6659, 70, 6225"; the next fresh world passed (157 of 157), so it depends on the seed. Not looked into yet. Again on November 3 ("rimefall site at -6208, 6160: ... the first at -6245, 84, 6212") and November 20 (world `gt_full_perf_1120b`: "rimefall site at -6176, 6128: ... the first at -6200, 62, 6129").
- **A rat cave with few pipes, on one seed** (Dimension area, found November 5): in a full fresh run (seed
  5873622258956192267, the cave at -402, 35, 596) `SewersGameTest.ratCaveHasNestHoardAndDrains` failed with "21 copper
  pipe blocks and 2 waterfalls into drains" (30 copper blocks expected); the other runs that day passed. Cosmetic (fewer
  pipes along its wall and roof). Not looked into yet. Again on November 19 (world `gt_icearrow_1119`: 18 copper blocks).
- **A Rimehorn herd with no Rimehorns on some seeds** (Dimension area, found October 20): in one fresh GameTest world `RimefallLakeGameTest.rimehornHerdsAreThere` waited its full 10 minutes and found 0 Rimehorns at the nearest herd spot (-344, 280; chunk -22, 17), in a tiny Rimefall patch (16,896 blocks², 58 deep): perhaps no spot near it had Rimefall ground with room for them. Other seeds passed. Not looked into yet.
- **The Cinder Wastes' regions a little too big on one seed** (Dimension area, found October 29): in one full fresh run
  `terrainfromthenoise` failed with "cinder_wastes's regions are 835 blocks across (area-weighted median; 400 to 800)";
  a statistical check of the terrain that depends on the seed (nothing about the terrain changed that day). Not looked
  into yet.
- **The Rat King's poisoned ground short of fence posts on one seed** (Dimension area, found October 29): in one full
  fresh run `SewersGameTest.ratKingSewerHasItsGrandEntrance` failed with "the ground round it isn't poisoned enough:
  ... 1 fence posts (3+)" (the other counts were well over); the next fresh run passed. Not looked into yet.
- **A Rimehorn herd short of animals, again** (October 24): in one fresh full run `RimefallLakeGameTest.rimehornHerdsAreThere`
  failed with "the herd at [22, -34] has 3 Rimehorns (2 males); 6-8, the first two males, expected" (all the other
  tests passed): like the herd with none above, too little room round its spot on that seed. Twice on November 5, 3 Rimehorns
  each (2 of 13 full runs: seeds -2960990245625265393, the herd at chunk -19, 27, and 8522613364990224804, at -21, 18;
  the other 11 had 6-8): a Rimehorn is 3.4 blocks wide and the herd stays inside its chunk
  (`RimehornHerdFeature.spawnHerd`, 15 tries near its spot, then 40 anywhere in the chunk), so a chunk crowded with
  trees and boulders has room for few. Not fixed yet (letting it use the chunks round it would need care with world
  generation's write limits). Again on November 9 ("the herd at [-9, 43] has 4 Rimehorns"). On November 19 one with none ("the herd at [19, -31] has 0 Rimehorns").
- **A Rimefall lake's shore wall with a gap on some seeds** (Dimension area, found October 23): in one fresh GameTest world `RimefallLakeGameTest.rimefallLakeIsBuilt` failed with "the Rimefall lake at 648, 81, 312 isn't right: the shore at 607, 81, 356 is Air (the water could get out)" (and 608, 80-81, 356); 204 of the other 205 tests passed. Not looked into yet.

- **A Rimefall lake's shore wall with a gap, again** (October 26): in a fresh full run `rimefallLakeIsBuilt` failed
  with "the Rimefall lake at -264, 81, 728 isn't right: the shore at -308, 80, 718 is Water (the water could get out)".
  Again on November 3 ("the Rimefall lake at -8, 70, -424 ...: the shore at -43, 70, -460 is Air", and two cells
  beside it): it keeps coming back on new seeds, so worth a look Again on November 5 (seed 5873622258956192267: "the Rimefall lake at -328,
  76, 376 ...: the shore at -378, 76, 397 is Air", and 398, 399).
- **A Colossus lair's way in steps 2 at its edge, on one seed** (Boss area, found November 5): in a full fresh run
  (seed -4177293901661154794, the lair of group 1 at 422 284) `ColossusLairGameTest.lairsAreBuiltWhenAPlayerComesNear`
  failed with "a step of -2.0 blocks on the way in at 424 45.0 218 (66 blocks out, 2 to the side)"; rebuilt on its seed:
  the shaped land's last row is at y 45 there and the land just past it is basalt topping out at y 47 (the middle of the
  way in and its other side step at most 1). The way in is planned against the ground with the cone on it
  (`LairShape.approach`, its seam within a block), so probably something the builder places after planning (the cone's
  or a flank's basalt) stands a block higher there than planned. Cosmetic (a 2-block step at the path's side edge). Not
  fixed yet.
- **A Colossus lair with lava open at its way in, on one seed** (Boss area, found October 26): in a fresh full run
  `ColossusLairGameTest.lairsAreBuiltWhenAPlayerComesNear` failed with "the lair of group 2 isn't right: 2 lava
  block(s) open to the gully or the apron in front of the mouth (e.g. lava in the way in at 1125, 62, 1751 (-4 above
  the floor))"; every other test of that run passed but the lake above. Not looked into yet.
- **A Rimefall plant that couldn't stay, on one seed** (Dimension area, found October 25): in one full fresh GameTest run
  `realchunksperbiome` failed with "rimefall site at 6560, 5952: 0 flowing or open lava fluid blocks, 1 plants that
  couldn't stay" (every other test passed); like the floating tree above, it depends on the seed. Not looked into yet. Again
  on October 30 in `featuresperbiome` ("rimefall site at -6256, 6320: ... Block{dross:frostbloom} at -6256, 73, 6381"
  couldn't stay; every other test passed). And on November 19 in `featuresperbiome` ("rimefall site at -6304, 6464: ... Block{minecraft:snow}[layers=1] at
  -6335, 73, 6512" couldn't stay; 317 of 318 passed).
- **The terrain check sampling a hermit crab cave** (Dimension area, found November 19): in a full fresh run (world
  `gt_knights_1118f`) `realchunksperbiome` failed with "cinder_wastes site at 6240, 5552: 571 air blocks more than
  8 under the ground": almost surely an underground hermit crab cave (or a Colossus lair) under its sample spot,
  which the check doesn't know about (like the Frostfolk village below). Not looked into yet. Again on November 20
  (world `gt_merge_1120`): "cinder_wastes site at 6192, 6112: 605 air blocks more than 8 under the ground".
- **The terrain check sampling a Frostfolk village** (Dimension area, found October 27): in one full fresh GameTest run
  (240 of 241 passed) `realchunksperbiome` failed with "rimefall site at 5824, 5920: only 97.5% of the top blocks are
  its own" (spruce stairs, packed ice, lanterns, skulls...) "and 309 air blocks more than 8 under the ground": the
  check's sample spot landed on a hunter village (its blocks and sunken courtyards), which it doesn't know about. The
  check should skip a village's footprint, like it skips lakes. Not looked into yet. Again on December 16 (world `gt_r2_anim1`): "rimefall site at
  6528, 6224: its own [dross:hoarfrost] covers only 4.3% ({minecraft:snow_block=15, minecraft:packed_ice=7, ...})".
- **The stepped lair test found no room in the sky once** (Boss area, found November 19): in a full fresh run (world
  `gt_icons_1119`) `SteppedLairGameTest.steppedLairMatchesAtOnce` failed with "no room in the Dross's sky for the test
  land"; the runs before passed it. Not looked into yet.
- **The Cinder mobs' tests timed out loading once** (found November 19): in a full fresh run (world `gt_spells2_1119`)
  all seven of `CinderMobsGameTest`'s tests failed with "its chunks never started ticking" (3 minutes, the server
  "Can't keep up"); the next run passed them. A slow run. Again on November 20 (world `gt_full_perf_1120b`), four of
  them, with no other test server running: so not only load. Their land is far out (about -9,000, 9,200).
- **Tests waiting on land once timed out while another test server ran** (found November 20): in a full run (world
  `gt_full_perf_1120`) with the other folder's test server going at the same time,
  `RimefallAnimalsGameTest.pondSkatersNeedABigPond` ("the land round the ponds hasn't finished loading") and
  `HuntsmanFightGameTest.aFoeWhoGetsAwayIsLetGo` ("the arena's chunk 132, 0 hasn't finished loading after 120 s");
  the next run passed both. And in the next, quiet, run `RiftChapelGameTest.chapelIsMadeWithTheLand` gave up waiting for
  the chapel's land to unload after 360 s (6 of 12 chunks still loaded). Again in a quiet run the same day (world
  `gt_merge_1120`, after main was merged in): 12 of 16 chunks still loaded after 360 s.
- **A village room read dark once** (Boss area, found October 24): in one full fresh GameTest run
  `HunterVillageShowcaseGameTest.villagesStandAndNeverMelt` failed with "sunken_warren_02: the room floor at -40689, 198,
  36958 has block light 0" (230 of 231 passed); the same templates passed in four other runs, so the light engine
  hadn't caught up on that busy run even after the test's retries (like the room it once read dark beside its
  lanterns). Not looked into further. Again on October 25 (another fresh world), the same floor cell: worth a look.
  Again on November 9 (world `gt_knights_r3_1109`): "sunken_warren_05: the room floor at -39666, 198, 37041 has block
  light 0". Again on November 22 (world `gt_grounds_1122`): "sunken_warren_07: the room floor at -39040, 198, 37002 has
  block light 0".
  Again on November 18 (`gt_spell_1118b`): "huntsman_village_11: the room floor at -37792, 198, 36933 has block light 0".
  Again on November 20 (`gt_full_perf_1120`): "sunken_warren_06: the room floor at -39417, 198, 36949 has block light 0".
  Again on November 20 (`gt_merge_1120b`): "sunken_warren_04: the room floor at -40018, 198, 37054 has block light 0", and
  in the same run the igloo showcase's test (`HunterIglooShowcaseGameTest.igloosStandAndNeverMelt`): "storage_igloo: its
  floor at -46076, 201, 40955 has block light 0". The same light engine catching up late.
- **The hub's layout over its time limit once** (Portal area, found November 20): in a full fresh run (world
  `gt_merge_1120b`) `DrossHubGameTest.nothingHappensAtWorldStart` failed with "working out the layout took 1233.3084 ms
  (1000 at most)". Nothing in `portal/` had changed since November 7; the laptop was busy at world start (the biome
  map read alongside). The run before passed it.
- **The Huntsman's "a creative player isn't a foe" test once failed** (Boss area, found October 28): in one full fresh
  GameTest run `HuntsmanFightGameTest.aFoeInSightStartsTheHunt` failed with "a player in creative mode isn't a foe: they
  should stay calm, but they're WILD_HUNT" (239 of 241 passed); the next fresh run passed all 241. Probably a survival
  test player (or a monster) of a neighbouring test came within his 30-block sight. Not looked into yet. Again on
  December 18, 2026 (world `gt_r3_c`, 382 of 383 passed).
- **The Huntsman left calm once went into the Wild Hunt** (Boss area, found October 29): in one full fresh GameTest run
  `HuntsmanFightGameTest.eggBringsHimInTheSaddleCalm` failed with "left alone they should stay calm, him in the saddle"
  (247 of 249 passed); the next fresh run passed all 249. Like the creative-player test above, probably a foe of a
  neighbouring test within his 30-block sight. Again on October 30 (250 of 251; the next fresh run passed all 251):
  worth a look. And on November 6 `HuntsmanFightGameTest.thePatrolGoesRound` ("3 of 4 points reached ... stage
  WILD_HUNT"): the same, a foe of another test starting his fight mid-patrol.
- **A Colossus lair with a patchy obsidian floor, on one seed** (Boss area, found October 29): in the same run
  `ColossusLairGameTest.lairsAreBuiltWhenAPlayerComesNear` failed with "the lair of group 2 isn't right: only 522 of the
  floor's 1313 blocks are obsidian"; the next fresh run passed. Not looked into yet.
- **The Huntsman's showcase test once saw his move not end** (Boss area, found October 23): in one full fresh GameTest run `HuntsmanShowcaseGameTest.huntsmanOnShow` failed with "after his spear combo he should stand (idle), but plays spear_combo" (210 of 211 passed); run on its own three times it passed every time, so it's a timing fluke under the full run's load (perhaps his land not ticking for a moment). Not looked into yet.
  On November 3 the same test failed at its first check ("the riding Huntsman's model should stand at the moose's
  own position...") in a badly overloaded run: it looked 10 ticks after spawning them in fresh land, before they had
  ticked once. It now waits until every one of them has ticked 10 times (`whenTicked`, at most 2 minutes), and its
  message says what it found.
- **The test runs' first minutes overloaded** (found November 3): in one full run the boss-site planner's background
  read of the map took 131 s (2-3 s in the runs before), the Emberdactyl volcano's plan (on its low-priority thread)
  6 minutes, and the whole run 2.5 hours (15-45 minutes before), with no change to that code since. The volcano's "still
  wasn't done" warning was written every tick (26,000 lines); now once a minute. The next two runs took 43 minutes each
  (the map read 62 s in one); the Cinder mobs' gallery test then ran out of ticks waiting for its chunks, so the two
  gallery tests now wait for them by the clock (`FireGalleriesGameTest.ChunkWait`, 4 minutes). Watch the next runs' times.
- **`tools/terrain/worldgen.py` stops at its last step** (Dimension area, noted November 4): it ends with "en_us.json
  isn't in the plain 2-space JSON format" after all the JSON is written, so it never reaches `remove_stale` (stale
  files it would delete stay). It was so before the hub, site and chapel structures were added to it. Not looked into yet.
- **Trees round the cathedral and the chapel vanish in front of you** (World site and Villager, November 4, by design
  for now): Minecraft grows trees after the structures, so the tidy-up fells those that grew into them once their land
  is loaded; a player arriving by `/dross goto cathedral` or `goto trader` may see it happen. Trees on a chapel's cut
  ring column (outside its footprint) aren't felled, and a player's sapling may grow into one later.
- **The Rift Chapel can overlap another structure** (Villager area, November 4): it's kept clear of its own village's
  pieces only, so now and then (like vanilla's own structures) it may meet a ruined portal, a pillager outpost or another
  village's edge. A village from a mod that isn't tagged `#minecraft:village` is never picked.

(Two lines once stood here, "built but not yet tested in-game": placing the user's own castle from `portal_castle.nbt` and hub from `dross_hub.nbt`. Both templates were dropped on November 4, 2026, when the cathedral and the hub became world-generation structures.)

### In-game test after the early-game build (new world, cheats ON)
1. `/loot give @s loot minecraft:chests/nether_bridge`: you get a Weathered Letter. Read it (rough hut location). The Dross tab appears with "A Weathered Letter".
2. `/dross goto trader`, then right-click him: the opening speech, then a reminder of what's still needed. The shop doesn't open.
3. Hand in 1 wither skeleton skull, 3 echo shards and 15 end stone, in any order.
   - Holding too few gets a "bring N" reply. Holding more takes exactly the amount needed.
   - You get the compass and "Proven Worthy".
   - Drop the compass and right-click him: you get a free replacement.
4. Hand in 1 trident, 1 Heart of the Sea and 8 amethyst shards. You get the Rift Key and "Keymaster". The shop now opens with Necromancy (32 emeralds + book) and Deathforged I (24 emeralds + book).
5. Follow the compass (`/dross goto cathedral`): the Fallen Cathedral (the placeholder shrine in the early-game build), dead plants and cracked blocks nearby, drifting blue particles and an ambient sound.
6. Throw the key in (Q): blue portal, blue swirl, and the key is used up.
   - Throw a second key (creative tab) into the lit portal: it pops back out.
   - A netherite ingot does nothing.
   - Leave and rejoin: the portal is still lit.
7. Walk in: you arrive at the hub at Dross 0,0, with the blue title, the four notes, "Enter the Dross" and the Guide Book. A second trip gives no book.
8. Stay near the hub at night: no hostile mobs spawn within 48 blocks. Flint and steel on an obsidian frame does nothing in the Dross, and neither does the Rift Key.
9. Take the hub's exit portal: you arrive at the castle portal.
10. Necromancy: wisps, puffs and the Deathforged X glow are blue. The trader glows blue. "Rise!" is in the Dross tab.
11. `/dross quest reset` lets you replay the quest.

## Parked for later (do NOT build yet)
- Zombie guards at the portal site.
- (Dropped on November 4, 2026: the user's own castle (`dross:portal_castle`) or hub (`dross:dross_hub`) structure-block templates overriding the Fallen Cathedral and the Shattered Spire. The cathedral and the hub are world-generation structures now and always build the shipped templates; `dross:dross_hub` is now the hub structure's own name.)
- A possible enemy in the Dross that wears skin 1, **Hooded Watcher** (`textures/entity/trader/skin_01_hooded_watcher.png`, villager model).
- Replace the recolored portal texture (a recolored Mojang nether portal, now blue) with an original one before publishing.
- Remove the Admin Sword (`AdminSwordItem`, its `ModItems` entry, model, texture (a recolored Mojang netherite sword), lang key and creative-tab entry). Its trade is already gone.
- Crops for the Overworld. (Rimefall's crops are built, step 14, but can't be eaten yet: the user, October 20, "don't worry about food and stuff, we will do that later".)
- A passive Dross animal for food (QUEST_PLAN.md, November 7, 2026), and the rest step 19 leaves for later: the trader's pre-Dross quests revamp, the Ragged Seeker's side quests, rewards for the Oracle's quests, the bosses' trophies unlocking a final boss, the sleeping king's lore, and new sources of Deathforged books and Necromancy souls.
- From Terrain v1: a silverwood building set (stairs, slabs, fences, doors, signs, boats), potted Dross plants, uses for Stormite Shards and Moonsilver Ingots, caves under the Dross (beyond Blightwood's sewers, step 11), streams, the two future Cinder Wastes mobs, the user's **boss revive** feature (the lairs have no respawn now), announcing the lair's location, lavafalls in the lair's walls, and rebuilding old worlds' first-version lair as a volcano.
- Boss towers (including the golem floor), mini-bosses, the three elemental necromancers (Fire, Ice, Plague), the Earth General, the Storm King, the dragon mount, and boss exit portals. (The Fire Necromancer's golem, the Cinder Colossus, lives in its volcano lair in the Cinder Wastes, step 8; a tower floor for it comes later. The Plague Necromancer's Rat King has his design and fight, step 9; his lair beneath Blightwood and the Plague Necromancer's other two servants come later.)
- The elemental relics (Magma Wand, Frostbreaker Charm, Cleansing Flask), the Great Mystic Bow, and special arrows.
- Player-built portals (Stormvine (the block now exists as decoration), a craftable frame, building portals anywhere in the Overworld, returning to the portal you came from, protection for player-built frames).
- More settings for modpack makers (the first ones are built: `config/dross-common.toml`, see the Project summary; keep values as constants so more can be added).
- **Elemental soldiers in the Overworld** (the user, October 18, 2026: "we will go back to this soldier idea later"): soldiers of each of the 5 elements stand in that element's Overworld biomes, guarding a broken-down portal, 2 soldiers a portal (the Thawed Soldiers 9C and 9D are the first two, ice). The user's biomes: **Fire** (7): Desert; Savanna, Savanna Plateau, Windswept Savanna; Badlands, Eroded Badlands, Wooded Badlands. **Ice** (10): Snowy Plains, Ice Spikes; Snowy Taiga, Taiga, Old Growth Pine Taiga, Old Growth Spruce Taiga; Frozen River, Snowy Beach, Frozen Ocean, Deep Frozen Ocean. **Poison** (11): Swamp, Mangrove Swamp; Mushroom Fields; Dark Forest; Jungle, Sparse Jungle, Bamboo Jungle; Forest, Birch Forest, Old Growth Birch Forest, Flower Forest. **Earth** (12): Plains, Sunflower Plains; Meadow, Cherry Grove; Windswept Hills, Windswept Gravelly Hills, Windswept Forest; Grove, Snowy Slopes, Frozen Peaks, Jagged Peaks, Stony Peaks. **Thunder** (10): Ocean, Deep Ocean; Warm Ocean, Lukewarm Ocean, Deep Lukewarm Ocean; Cold Ocean, Deep Cold Ocean; River, Beach, Stony Shore.
- **Rimefall's roles** (the user, October 18, 2026): the Snow Angel is the Ice Necromancer and the Reaching Hand its summon; its three servants are the Aurora Eel, the Huntsman and the Fisher Below (the Eel's and the Fisher's fights later: "they'll have their own little things going on"). **The hunter village**: 4-5 igloos in Rimefall with hunters like the Huntsman but about 2 blocks tall, the Huntsman their alpha (his home, later). Rimehorn meat (it will give more saturation than hunger).
