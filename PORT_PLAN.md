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

### 1a. Setup and the shared core (one session, no agents)
- [ ] Install **Java 21** (Minecraft 1.20.5 and later need it; only Java 17 is installed).
- [ ] Confirm the versions: Forge's recommended 1.21.1 build, GeckoLib's Forge 1.21.1 build, the Gradle version
      they need. Update `gradle.properties`, `build.gradle`, `mods.toml` (Java 21, `loaderVersion`, dependencies).
- [ ] Scripts for the mechanical changes (kept in `tools/port/`):
  - `new ResourceLocation(a, b)` to `ResourceLocation.fromNamespaceAndPath(a, b)` (235 uses in 116 files).
  - Data folders renamed to singular: `advancements`, `recipes`, `loot_tables`, `structures`, `tags/items`,
    `tags/blocks`, `tags/entity_types` (and the 16 Python tools that write into them).
  - Recipe and advancement JSON to 1.21's format (item results, `count`, `id`).
- [ ] The shared core every area builds on: registries (`registry/`), the network messages (9 files), `DrossConfig`,
      `DrossColors`, `BossRules`, `DrossBoss`, the boss base classes (`FireCandidate`, `HuntMob`...), saved data.
      Done when `registry/` and the core compile.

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

### 1e. Tests
- [ ] The whole mod builds.
- [ ] A full GameTest run passes (`All N required tests passed`).
- [ ] The performance test.
- [ ] The jar on a real Forge 1.21.1 server (`tools/release_check/`).

### 1f. The user plays it
- [ ] A new world: the trader's quest, the cathedral, the hub, every boss. Checkpoint commit.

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
