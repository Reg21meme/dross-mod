# Dross

A Minecraft mod that adds **the Dross**: a dimension of endless night with its own lands, bosses and quests, reached
through an electric-blue portal in a ruined cathedral.

| | |
|---|---|
| Minecraft | 1.21.1 |
| Mod loader | NeoForge 21.1.268 or newer |
| Needs | [GeckoLib](https://www.curseforge.com/minecraft/mc-mods/geckolib) 4.9.6 or newer |
| Version | 0.5.0 (beta) |

This code is the NeoForge 1.21.1 version, not released yet. The released 0.5.0 is for Forge 1.20.1 (with GeckoLib 4.8.4).

## Getting in

1. Find a **Weathered Letter** in a Nether Fortress or Bastion Remnant chest.
2. It points you to the **Dross Trader** in his Rift Chapel, at the edge of a village near spawn.
3. Clear three **elemental knight ruins** for him, and he makes you a **Portal Orb**.
4. Find the **Fallen Cathedral** (3,500 to 4,500 blocks from spawn), beat the five knights besieging it, and throw the
   orb into its portal frame.
5. In the Dross, the **Blind Oracle** at the hub sends you out one quest at a time, opening its lands and bosses.

## What's in it

- **Five lands:** Silverwood Forest, the Cinder Wastes, Blightwood (with sewers and rat caves under it), Rimefall and
  the Gravecrags.
- **Bosses**, each with its own home, boss bar and trophies: the Cinder Colossus, the Rat King, the Huntsman, the
  Emberdactyl and the Lord of the Flock.
- **Elemental knights** guarding broken portals in the Overworld and the Nether.
- **Mobs:** Silverwood Giants, Rimehorns, moose and Pond Skaters, the Frostfolk and their villages, the Cinder Wastes'
  Pallbearers and Cinder Hermits, plague rats.

## Commands

All need cheats, except `health_tags`.

| Command | What it does |
|---|---|
| `/dross goto cathedral` / `hub` / `trader` | Teleports you to the Fallen Cathedral, the Dross hub or the trader's chapel. |
| `/dross goto biome <name>` | The nearest `silverwood_forest`, `cinder_wastes`, `blightwood`, `rimefall` or `gravecrags`. |
| `/dross goto lair <boss>` | The nearest home of `colossus`, `ratking`, `huntsman`, `emberdactyl` or `trickster` (the Lord of the Flock). |
| `/dross goto sewer` / `lake` / `hermit_cave` | The nearest sewer, Rimefall lake or hermit crab cave. |
| `/dross goto village [<x> <z>]`, `/dross locate villages` | The nearest hunter village; a list of the 5 nearest. |
| `/dross goto ruin [<element>]`, `/dross locate ruins` | The nearest knight ruin; a list of the 8 nearest. |
| `/dross quest status` / `reset` / `complete` / `skip` / `set <quest>` | Shows or changes your quest progress. |
| `/dross siege status` / `reset` / `break` | The Fallen Cathedral's siege. |
| `/dross trader sendhome` | Sends the nearest trader home. |
| `/dross boss summon <boss>` | Summons a boss in front of you. |
| `/dross boss arena <boss>` / `bedrock [teams]` | Builds a test arena. |
| `/dross rage team <targets> <team>` / `clear <targets>` | Puts players and mobs on the Rage Wand's teams, or takes them off. |
| `/dross health_tags on` / `off` | Shows boss health as numbers over their heads, to you only. |
| `/dross showcase ...` | Test galleries of the designs, animations, sounds, trophies and boss bars. |

## Settings

`config/dross-common.toml`, made the first time the game starts. The `portal_site`, `trader` and `knight_ruins` values
are saved in each world when it's created, so changing them only affects new worlds.

| Section | Setting | Default | What it does |
|---|---|---|---|
| `portal_site` | `minDistance`, `maxDistance` | 3500, 4500 | How far from spawn the Fallen Cathedral can be. |
| `trader` | `atVillages` | true | His chapel at the edge of a village (`false`: on its own, 384 to 1,536 blocks from spawn). |
| `trader` | `villageSearchRadius` | 3000 | How far from spawn his village can be. |
| `quest` | `letterChance` | 0.2 | The chance a Nether Fortress or Bastion chest holds a Weathered Letter. |
| `knight_ruins` | `spacing` | 800 | About how far apart the knight ruins are. |
| `knight_ruins` | `nearSpawn` | 5 | How many ruins go near spawn. |
| `knight_ruins` | `nearSpawnRadius`, `nearSpawnMinDistance` | 1000, 200 | How far and how near spawn those can be. |
| `knight_ruins` | `knightsReturnMinutes` | 10 | Minutes until a cleared ruin's knights come back. |
| `knight_ruins` | `netherSpacing` | 1000 | About how far apart the Nether's knight ruins are. |
| `performance` | `plannerThreads` | 0 (automatic) | Threads for the boss-site planner. |
| `performance` | `buildMillisPerTick` | 40 | Milliseconds a tick may spend building a lair or volcano. |

## Building

Needs Java 21. From the project folder:

| Task | Command |
|---|---|
| Build the jar (in `build/libs/`) | `gradlew build` |
| Run the game | `gradlew runClient` |
| Run the automated tests | `gradlew runGameTestServer` |
