package com.reg21meme.dross.dimension;

import com.mojang.logging.LogUtils;
import com.reg21meme.dross.Dross;
import com.reg21meme.dross.boss.cinder.CinderMob;
import com.reg21meme.dross.boss.cinder.CinderMobs;
import com.reg21meme.dross.boss.golem.WildGolemSpawns;
import com.reg21meme.dross.dimension.sewer.SewerStructure;
import com.reg21meme.dross.dimension.sewer.Sewers;
import com.reg21meme.dross.registry.ModEntities;
import com.reg21meme.dross.world.PortalSiteGameTest;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Objects;
import java.util.Optional;
import java.util.Set;
import java.util.concurrent.CompletableFuture;
import net.minecraft.Util;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestAssertException;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.util.random.WeightedRandomList;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.SpawnPlacements;
import net.minecraft.world.level.NaturalSpawner;
import net.minecraft.world.level.PotentialCalculator;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.MobSpawnSettings;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.neoforged.neoforge.event.EventHooks;
import net.neoforged.neoforge.gametest.GameTestHolder;
import org.slf4j.Logger;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

/**
 * Headless checks (GameTests) of which mobs spawn in each Dross biome (the spawn lists are in the biome JSON, written by
 * {@code tools/terrain/worldgen.py}: BIOMES, {@code SPAWN_OVERRIDES}). Run them with
 * {@code .\gradlew.bat runGameTestServer --console=plain}.
 * <ul>
 *   <li>{@link #spawnListsPerBiome}: the Gravecrags have the Dross's base spawn lists exactly (worldgen.py's
 *       {@code BASE_MONSTERS}, {@code BASE_CREATURES}, {@code BASE_AMBIENT}: the plains monsters minus slimes, creepers and
 *       spiders, the plains animals, bats; the reference the others are checked against); Silverwood Forest lists only
 *       the Silverwood Giant and the odd lone moose (November 18, 2026: no vanilla mobs or animals, no bats); Rimefall lists only its own animals (the Pond Skater and lone moose; its
 *       Rimehorn herds are placed with the land);
 *       Blightwood keeps its animals and bats, but its monsters are only rats and witches (no zombies, skeletons or endermen:
 *       witches 12% of the mobs spawning there, Plague Ravagers 19%); the sewers
 *       biome under it and the rat cave list only rats (3 in 5 enraged); and the Cinder Wastes list only their own
 *       mobs (the user, October 31, 2026): the Cinder Colossus's stone and lava golems, the Cinder Hermit and the
 *       Pallbearer, all monsters, by count of mobs 45 / 13 / 30 / 12% (a weight times its group's average size), all
 *       sharing one crowding limit (spawn costs), and nothing in any other list (no animals, no bats). And the Plague
 *       Crow (the user, November 29, 2026) in the monster lists of Blightwood, the Silverwood Forest and the Cinder Wastes
 *       too, in groups of 1-3, a small share of the picks, no spawn cost, on top of each biome's own shares.</li>
 *   <li>{@link #cinderWastesSpawnOnlyItsOwnMobs}: a natural-spawning pass on real Cinder Wastes ground (the sample site of
 *       {@link TerrainChunksGameTest}, generated for real) gives stone golems and nothing that isn't one of the Cinder
 *       Wastes' four: no zombies or skeletons; lava golems only near lava; a Pallbearer only with its 10 blocks of open
 *       air; and the crowding limit keeps them few.</li>
 * </ul>
 * Nothing is added to the world: the pass only asks Minecraft's spawning rules where a mob would go.
 */
@GameTestHolder(Dross.MODID)
@PrefixGameTestTemplate(false)
public final class DrossSpawnsGameTest
{
    private static final Logger LOGGER = LogUtils.getLogger();

    /**
     * The user's shares for the Cinder Wastes (October 31, 2026), by count of mobs: stone golems 45%, lava golems 13%,
     * Cinder Hermits 27, Pallbearers 12, out of 97 since November 2; the hermits 24, out of 94, since November 5 (a list
     * entry's weight times its group's average size; worldgen.py's SPAWN_OVERRIDES["cinder_wastes"]).
     */
    private static final double CINDER_STONE_SHARE = 45.0D / 94.0D;
    private static final double CINDER_LAVA_SHARE = 13.0D / 94.0D;
    private static final double CINDER_HERMIT_SHARE = 24.0D / 94.0D;
    private static final double CINDER_PALLBEARER_SHARE = 12.0D / 94.0D;
    /** Mobs the base lists must have, and the ones the user removed from them (slimes, creepers, spiders). */
    private static final List<EntityType<?>> BASE_MONSTERS_KEPT = List.of(EntityType.ZOMBIE, EntityType.SKELETON);
    private static final List<EntityType<?>> BASE_MONSTERS_REMOVED = List.of(EntityType.SLIME, EntityType.CREEPER, EntityType.SPIDER);
    /**
     * The user's rats (October 2026): on Blightwood's surface only rats and witches spawn (October 17: no zombies,
     * skeletons or endermen), the witches 12% of the mobs (7% until November 5, 2026), the Plague Ravagers 19% and the
     * Plague Rats the rest; in the sewers and the rat cave only rats, 3 in 5 enraged. (Counting group sizes; worldgen.py's
     * SEWERS.)
     */
    private static final double BLIGHTWOOD_WITCH_SHARE = 0.12D;
    private static final double BLIGHTWOOD_ENRAGED_SHARE = 0.19D / 0.88D;
    private static final double SEWER_ENRAGED_SHARE = 3.0D / 5.0D;
    private static final double RAT_CAVE_ENRAGED_SHARE = 3.0D / 5.0D;
    private static final double SHARE_TOLERANCE = 0.02D;
    /**
     * The Plague Crow (the user, November 29, 2026): it spawns in Blightwood, the Silverwood Forest and the Cinder Wastes
     * too, in small groups (at most this many), on top of each biome's own mobs (their shares are counted without it),
     * a small share of the monster tries (under this; its own spawn rule keeps it few, PlagueCrowSpawns).
     */
    private static final int CROW_GROUP_MAX = 3;
    private static final double CROW_MAX_PICK_SHARE = 0.25D;

    /** Spawn attempts in the natural-spawning pass, each at a random column of the site (on its ground). */
    private static final int ATTEMPTS = 3000;
    /** The pass's own random numbers (the same picks every run, for the same world). */
    private static final long PASS_SEED = 20261012L;
    /** At least this many stone golems must spawn on the site (it's 80 x 80 blocks; about 7 or 8 mobs do). */
    private static final int MIN_STONE_GOLEMS = 1;
    /**
     * At most this many of the Cinder Wastes' mobs may spawn on the site: the crowding limit (charge 1.0, budget 0.1163, the
     * same for all four) allows about 7 or 8 there, so this is twice that. Without it, they would spawn at nearly every
     * attempt (they ignore light).
     */
    private static final int MAX_GOLEMS_ON_SITE = 16;

    private DrossSpawnsGameTest() {}

    // ---------------------------------------------------------------------------------------------
    // The spawn lists
    // ---------------------------------------------------------------------------------------------

    @GameTest(templateNamespace = Dross.MODID, template = PortalSiteGameTest.EMPTY, batch = "dross_spawn_lists")
    public static void spawnListsPerBiome(GameTestHelper helper)
    {
        Registry<Biome> biomes = helper.getLevel().registryAccess().registryOrThrow(Registries.BIOME);
        // The base lists, as the Gravecrags have them.
        Biome reference = biomes.get(DrossBiomes.GRAVECRAGS);
        if (reference == null)
        {
            throw new GameTestAssertException("the biome " + DrossBiomes.GRAVECRAGS.location() + " isn't registered");
        }
        MobSpawnSettings baseMobs = reference.getMobSettings();
        List<String> problems = new ArrayList<>();

        // The base lists themselves: the user's rule (no slimes, creepers or spiders), and zombies and skeletons kept.
        Set<EntityType<?>> baseMonsters = types(baseMobs.getMobs(MobCategory.MONSTER));
        for (EntityType<?> kept : BASE_MONSTERS_KEPT)
        {
            if (!baseMonsters.contains(kept))
            {
                problems.add("the Dross's base monsters should include " + EntityType.getKey(kept) + " (" + describe(baseMobs.getMobs(MobCategory.MONSTER)) + ")");
            }
        }
        for (EntityType<?> removed : BASE_MONSTERS_REMOVED)
        {
            if (baseMobs.getEntityTypes().contains(removed))
            {
                problems.add("the user removed " + EntityType.getKey(removed) + " from the Dross, but the base lists have it");
            }
        }
        if (baseMobs.getMobs(MobCategory.CREATURE).isEmpty() || baseMobs.getMobs(MobCategory.AMBIENT).isEmpty())
        {
            problems.add("the Dross's base lists should have animals and bats, but they're " + describe(baseMobs.getMobs(MobCategory.CREATURE))
                    + " and " + describe(baseMobs.getMobs(MobCategory.AMBIENT)));
        }

        for (ResourceKey<Biome> key : DrossBiomes.ALL)
        {
            Biome biome = biomes.get(key);
            if (biome == null)
            {
                problems.add(DrossBiomes.name(key) + " isn't registered");
                continue;
            }
            if (key.equals(DrossBiomes.CINDER_WASTES))
            {
                checkCinderLists(biome.getMobSettings(), problems);
            }
            else if (key.equals(DrossBiomes.BLIGHTWOOD))
            {
                checkBlightwoodLists(biome.getMobSettings(), baseMobs, problems);
            }
            else if (key.equals(DrossBiomes.RIMEFALL))
            {
                checkRimefallLists(biome.getMobSettings(), problems);
            }
            else if (key.equals(DrossBiomes.SILVERWOOD_FOREST))
            {
                checkSilverwoodLists(biome.getMobSettings(), problems);
            }
            else if (!key.equals(DrossBiomes.GRAVECRAGS))
            {
                checkSameAsBase(DrossBiomes.name(key), biome.getMobSettings(), baseMobs, problems);
            }
        }
        // The sewers under Blightwood: only rats (3 in 5 enraged), nothing in any other list; the rat cave's own list the same
        Biome sewers = biomes.get(DrossBiomes.SEWERS);
        if (sewers == null)
        {
            problems.add("the sewers biome " + DrossBiomes.SEWERS.location() + " isn't registered");
        }
        else
        {
            String rats = SewersGameTest.ratsOnly("the sewers", sewers.getMobSettings().getMobs(MobCategory.MONSTER), SEWER_ENRAGED_SHARE);
            if (rats != null)
            {
                problems.add(rats);
            }
            for (MobCategory category : MobCategory.values())
            {
                if (category != MobCategory.MONSTER && !sewers.getMobSettings().getMobs(category).isEmpty())
                {
                    problems.add("the sewers' " + category.getName() + " list should be empty (only rats there), but it's "
                            + describe(sewers.getMobSettings().getMobs(category)));
                }
            }
        }
        Structure ratCave = helper.getLevel().registryAccess().registryOrThrow(Registries.STRUCTURE).get(Sewers.RAT_CAVE);
        if (!(ratCave instanceof SewerStructure caveStructure) || !caveStructure.hasRatCave())
        {
            problems.add("the structure " + Sewers.RAT_CAVE.location() + " isn't a rat cave network");
        }
        else
        {
            String rats = SewersGameTest.ratsOnly("the rat cave", caveStructure.ratCaveMonsters(), RAT_CAVE_ENRAGED_SHARE);
            if (rats != null)
            {
                problems.add(rats);
            }
        }
        if (!problems.isEmpty())
        {
            throw new GameTestAssertException("the spawn lists aren't right: " + String.join("; ", problems));
        }
        helper.succeed();
    }

    /** Every list, every spawn cost and the animal chance exactly as the base lists (the Gravecrags') have them. */
    private static void checkSameAsBase(String name, MobSpawnSettings mobs, MobSpawnSettings baseMobs, List<String> problems)
    {
        for (MobCategory category : MobCategory.values())
        {
            List<String> have = describe(mobs.getMobs(category));
            List<String> want = describe(baseMobs.getMobs(category));
            if (!have.equals(want))
            {
                problems.add(name + "'s " + category.getName() + " list should be the base Dross list " + want + ", but it's " + have);
            }
        }
        Set<EntityType<?>> everyType = new LinkedHashSet<>(baseMobs.getEntityTypes());
        everyType.addAll(mobs.getEntityTypes());
        for (EntityType<?> type : everyType)
        {
            MobSpawnSettings.MobSpawnCost have = mobs.getMobSpawnCost(type);
            MobSpawnSettings.MobSpawnCost want = baseMobs.getMobSpawnCost(type);
            if (!Objects.equals(have, want))
            {
                problems.add(name + " gives " + EntityType.getKey(type) + " the spawn cost " + have + ", the base lists " + want);
            }
        }
        if (mobs.getCreatureProbability() != baseMobs.getCreatureProbability())
        {
            problems.add(name + "'s animal chance is " + mobs.getCreatureProbability() + ", the base lists' " + baseMobs.getCreatureProbability());
        }
    }

    /**
     * Blightwood (the user's request, October 17): its monsters are only rats and witches, no zombies, skeletons or
     * endermen; the witches are 12% of the mobs spawning there and the Plague Ravagers 19% (counting group sizes:
     * weight x average group). Its other lists (animals, bats) stay the base Dross lists.
     */
    private static void checkBlightwoodLists(MobSpawnSettings mobs, MobSpawnSettings baseMobs, List<String> problems)
    {
        EntityType<?> rat = ModEntities.RAT.get();
        EntityType<?> enraged = ModEntities.ENRAGED_RAT.get();
        List<String> others = new ArrayList<>();
        double rats = 0.0D;
        double enragedRats = 0.0D;
        double witches = 0.0D;
        double all = 0.0D;
        checkCrow("Blightwood", mobs.getMobs(MobCategory.MONSTER), problems);
        for (MobSpawnSettings.SpawnerData data : mobs.getMobs(MobCategory.MONSTER).unwrap())
        {
            if (data.type == ModEntities.PLAGUE_CROW.get())
            {
                continue; // (the crow is on top of its own mobs' shares: checkCrow)
            }
            double count = data.getWeight().asInt() * (data.minCount + data.maxCount) / 2.0D;
            all += count;
            if (data.type == rat || data.type == enraged)
            {
                rats += count;
                enragedRats += data.type == enraged ? count : 0.0D;
            }
            else if (data.type == EntityType.WITCH)
            {
                witches += count;
            }
            else
            {
                others.add(EntityType.getKey(data.type) + " " + data.getWeight().asInt() + " " + data.minCount + "-" + data.maxCount);
            }
        }
        if (!others.isEmpty())
        {
            problems.add("Blightwood's monsters should be only rats, witches and the Plague Crow, but it also has " + others);
        }
        if (all <= 0.0D || rats <= 0.0D || Math.abs(witches / all - BLIGHTWOOD_WITCH_SHARE) > SHARE_TOLERANCE
                || Math.abs(enragedRats / rats - BLIGHTWOOD_ENRAGED_SHARE) > SHARE_TOLERANCE)
        {
            problems.add(String.format(Locale.ROOT, "in Blightwood witches should be 12%% of the mobs (they're %.1f%%), the rest rats, 19 in 88 of "
                    + "them enraged (%.1f%%): %s", 100.0D * witches / Math.max(1.0D, all), 100.0D * enragedRats / Math.max(1.0D, rats),
                    describe(mobs.getMobs(MobCategory.MONSTER))));
        }
        LOGGER.info("[dross spawns] Blightwood: rats are {}% of the mobs spawning ({}% of them enraged), witches {}%; the sewers and the rat cave: rats only",
                String.format(Locale.ROOT, "%.1f", 100.0D * rats / Math.max(1.0D, all)), String.format(Locale.ROOT, "%.1f", 100.0D * enragedRats / Math.max(1.0D, rats)),
                String.format(Locale.ROOT, "%.1f", 100.0D * witches / Math.max(1.0D, all)));
        for (MobCategory category : MobCategory.values())
        {
            if (category != MobCategory.MONSTER && !describe(mobs.getMobs(category)).equals(describe(baseMobs.getMobs(category))))
            {
                problems.add("Blightwood's " + category.getName() + " list should be the base Dross list");
            }
        }
        if (mobs.getCreatureProbability() != baseMobs.getCreatureProbability())
        {
            problems.add("Blightwood's animal chance should be the base lists'");
        }
    }

    /**
     * Silverwood Forest: only the Dross's own mobs (the user, November 18, 2026: "remove witches and like Minecraft
     * regular mobs and cows and stuff from the Silverwood forests"): its monsters only the Silverwood Giant, alone (no
     * zombies, skeletons, endermen or witches); its animals only the moose, alone and rarely (the user, October 19: "in
     * the main Dross forest too, with less probability"; fewer tries than vanilla's 0.1); nothing else, no bats.
     */
    private static void checkSilverwoodLists(MobSpawnSettings mobs, List<String> problems)
    {
        checkCrow("Silverwood Forest", mobs.getMobs(MobCategory.MONSTER), problems);
        for (MobCategory category : MobCategory.values())
        {
            List<MobSpawnSettings.SpawnerData> list = mobs.getMobs(category).unwrap().stream()
                    .filter(d -> d.type != ModEntities.PLAGUE_CROW.get()).toList(); // (the crow: checkCrow)
            EntityType<?> only = category == MobCategory.MONSTER ? ModEntities.SILVERWOOD_GIANT.get()
                    : category == MobCategory.CREATURE ? ModEntities.MOOSE.get() : null;
            boolean right = only == null ? list.isEmpty()
                    : list.size() == 1 && list.get(0).type == only && list.get(0).minCount == 1 && list.get(0).maxCount == 1;
            if (!right)
            {
                problems.add("Silverwood Forest's " + category.getName() + " list should be "
                        + (only == null ? "empty" : "only " + EntityType.getKey(only) + ", alone"
                        + (category == MobCategory.MONSTER ? " (and the Plague Crow)" : "")) + ", but it's "
                        + describe(mobs.getMobs(category)));
            }
        }
        if (!(mobs.getCreatureProbability() > 0.0F && mobs.getCreatureProbability() < 0.01F))
        {
            problems.add("Silverwood Forest's moose should be rare (an animal chance under 0.01), but it's "
                    + mobs.getCreatureProbability());
        }
    }

    /**
     * Rimefall (CLAUDE.md step 14, the user's rule): only its own animals. Monsters: only the Pond Skater; animals: only
     * the moose, alone, with fewer tries than vanilla's (they're big); nothing else, no bats. Its Rimehorns aren't in the
     * list: its few herds are put in as the land is made (the user, October 19: "a few per area"; RimefallLakeGameTest).
     */
    private static void checkRimefallLists(MobSpawnSettings mobs, List<String> problems)
    {
        List<EntityType<?>> monsters = mobs.getMobs(MobCategory.MONSTER).unwrap().stream().<EntityType<?>>map(d -> d.type).toList();
        if (!monsters.equals(List.of(ModEntities.POND_SKATER.get())))
        {
            problems.add("Rimefall's monsters should be just the Pond Skater, but they're " + describe(mobs.getMobs(MobCategory.MONSTER)));
        }
        WeightedRandomList<MobSpawnSettings.SpawnerData> creatures = mobs.getMobs(MobCategory.CREATURE);
        List<EntityType<?>> animals = creatures.unwrap().stream().<EntityType<?>>map(d -> d.type).toList();
        if (!animals.equals(List.of(ModEntities.MOOSE.get())))
        {
            problems.add("Rimefall's animals should be just the moose (its Rimehorn herds are placed with the land), but they're "
                    + describe(creatures));
        }
        for (MobSpawnSettings.SpawnerData data : creatures.unwrap())
        {
            if (data.type == ModEntities.MOOSE.get() && data.maxCount != 1)
            {
                problems.add("Rimefall's moose should come alone, but it's " + data.minCount + "-" + data.maxCount);
            }
        }
        if (mobs.getCreatureProbability() >= 0.1F)
        {
            problems.add("Rimefall's big animals should have fewer tries than vanilla's 0.1, but it's " + mobs.getCreatureProbability());
        }
        for (MobCategory category : MobCategory.values())
        {
            if (category != MobCategory.MONSTER && category != MobCategory.CREATURE && !mobs.getMobs(category).isEmpty())
            {
                problems.add("Rimefall's " + category.getName() + " list should be empty, but it's " + describe(mobs.getMobs(category)));
            }
        }
    }

    /**
     * The Cinder Wastes: only their own four mobs, as monsters (stone and lava golems, the Cinder Hermit, the Pallbearer),
     * at the user's shares by count, each with a spawn cost (the shared crowding limit); nothing else.
     */
    private static void checkCinderLists(MobSpawnSettings mobs, List<String> problems)
    {
        Map<EntityType<?>, Double> shares = new LinkedHashMap<>();
        shares.put(ModEntities.STONE_GOLEM.get(), CINDER_STONE_SHARE);
        shares.put(ModEntities.LAVA_GOLEM.get(), CINDER_LAVA_SHARE);
        shares.put(ModEntities.CINDER_HERMIT.get(), CINDER_HERMIT_SHARE);
        shares.put(ModEntities.PALLBEARER.get(), CINDER_PALLBEARER_SHARE);
        WeightedRandomList<MobSpawnSettings.SpawnerData> monsters = mobs.getMobs(MobCategory.MONSTER);
        checkCrow("the Cinder Wastes", monsters, problems);
        Set<EntityType<?>> listed = types(monsters);
        listed.remove(ModEntities.PLAGUE_CROW.get());
        List<MobSpawnSettings.SpawnerData> own = monsters.unwrap().stream().filter(d -> d.type != ModEntities.PLAGUE_CROW.get()).toList();
        if (!listed.equals(shares.keySet()) || own.size() != shares.size())
        {
            problems.add("the Cinder Wastes' monsters should be just the stone golem, the lava golem, the Cinder Hermit and the"
                    + " Pallbearer (and the Plague Crow), but they're " + describe(monsters));
        }
        else
        {
            double total = 0.0D;
            Map<EntityType<?>, Double> counts = new LinkedHashMap<>();
            for (MobSpawnSettings.SpawnerData data : own)
            {
                double count = data.getWeight().asInt() * (data.minCount + data.maxCount) / 2.0D;
                counts.put(data.type, count);
                total += count;
            }
            for (Map.Entry<EntityType<?>, Double> share : shares.entrySet())
            {
                double got = counts.get(share.getKey()) / total;
                if (Math.abs(got - share.getValue()) > SHARE_TOLERANCE)
                {
                    problems.add("in the Cinder Wastes " + EntityType.getKey(share.getKey()) + " should be "
                            + Math.round(share.getValue() * 100.0D) + "% of the mobs by count, but it's "
                            + String.format(Locale.ROOT, "%.1f%%", got * 100.0D) + " (" + describe(monsters) + ")");
                }
            }
        }
        for (EntityType<?> mob : shares.keySet())
        {
            if (mob.getCategory() != MobCategory.MONSTER)
            {
                problems.add(EntityType.getKey(mob) + " should be a monster (it's " + mob.getCategory() + ")");
            }
            MobSpawnSettings.MobSpawnCost cost = mobs.getMobSpawnCost(mob);
            if (cost == null || cost.charge() <= 0.0D || cost.energyBudget() <= 0.0D)
            {
                problems.add("the Cinder Wastes should give " + EntityType.getKey(mob) + " a spawn cost (crowding limit), but it's " + cost);
            }
        }
        for (MobCategory category : MobCategory.values())
        {
            if (category != MobCategory.MONSTER && !mobs.getMobs(category).isEmpty())
            {
                problems.add("the Cinder Wastes' " + category.getName() + " list should be empty (only their own mobs there), but it's "
                        + describe(mobs.getMobs(category)));
            }
        }
    }

    /**
     * The Plague Crow in {@code biome}'s monster list: once, a monster, in groups of 1 to {@value #CROW_GROUP_MAX}, a small
     * share of the picks (under {@value #CROW_MAX_PICK_SHARE}), with no spawn cost (it doesn't crowd the biome's own mobs).
     */
    private static void checkCrow(String biome, WeightedRandomList<MobSpawnSettings.SpawnerData> monsters, List<String> problems)
    {
        EntityType<?> crow = ModEntities.PLAGUE_CROW.get();
        List<MobSpawnSettings.SpawnerData> crows = monsters.unwrap().stream().filter(d -> d.type == crow).toList();
        if (crows.size() != 1)
        {
            problems.add(biome + "'s monsters should list the Plague Crow once, but they're " + describe(monsters));
            return;
        }
        MobSpawnSettings.SpawnerData data = crows.get(0);
        int weights = monsters.unwrap().stream().mapToInt(d -> d.getWeight().asInt()).sum();
        double share = data.getWeight().asInt() / (double) Math.max(1, weights);
        if (data.minCount < 1 || data.maxCount > CROW_GROUP_MAX || data.minCount > data.maxCount || share >= CROW_MAX_PICK_SHARE)
        {
            problems.add(String.format(Locale.ROOT, "%s's Plague Crow should come in groups of 1-%d and be under %.0f%% of the monster picks, "
                    + "but it's %d-%d and %.1f%%", biome, CROW_GROUP_MAX, CROW_MAX_PICK_SHARE * 100.0D, data.minCount, data.maxCount, share * 100.0D));
        }
        if (crow.getCategory() != MobCategory.MONSTER)
        {
            problems.add("the Plague Crow should be a monster (it's " + crow.getCategory() + ")");
        }
    }

    // ---------------------------------------------------------------------------------------------
    // A natural-spawning pass on real Cinder Wastes ground
    // ---------------------------------------------------------------------------------------------

    @GameTest(templateNamespace = Dross.MODID, template = PortalSiteGameTest.EMPTY, batch = "dross_spawn_cinder", timeoutTicks = TerrainSamplingGameTest.BACKSTOP_TICKS)
    public static void cinderWastesSpawnOnlyItsOwnMobs(GameTestHelper helper)
    {
        ServerLevel dross = helper.getLevel().getServer().getLevel(ModDimensions.DROSS_LEVEL);
        if (dross == null)
        {
            throw new GameTestAssertException("there's no Dross level");
        }
        TerrainProbe probe = TerrainProbe.forWorld(dross);
        CompletableFuture<Map<ResourceKey<Biome>, BlockPos>> sites = CompletableFuture.supplyAsync(() -> TerrainChunksGameTest.findSites(probe));
        long deadline = Util.getMillis() + TerrainSamplingGameTest.TIMEOUT_MILLIS;
        helper.startSequence()
                .thenWaitUntil(() -> {
                    if (!sites.isDone() && Util.getMillis() < deadline)
                    {
                        throw new GameTestAssertException("still looking for a Cinder Wastes site");
                    }
                })
                .thenExecute(() -> {
                    if (!sites.isDone())
                    {
                        throw new GameTestAssertException("looking for a Cinder Wastes site took too long");
                    }
                    BlockPos site = sites.join().get(DrossBiomes.CINDER_WASTES);
                    if (site == null)
                    {
                        throw new GameTestAssertException("no Cinder Wastes site within " + TerrainChunksGameTest.SITE_SEARCH + " blocks of "
                                + TerrainChunksGameTest.SITE_X + ", " + TerrainChunksGameTest.SITE_Z);
                    }
                    List<LevelChunk> chunks = TerrainChunksGameTest.generate(dross, site);
                    checkPass(dross, site, spawnPass(dross, chunks));
                })
                .thenSucceed();
    }

    /** What the pass found. */
    private record Pass(int attempts, int outside, int emptyLists, Map<EntityType<?>, Integer> picks, int lavaPicksNearLava,
                        int crowdedOut, List<Spawned> spawned, Map<EntityType<?>, Integer> fits) {}

    /** A mob the pass would have spawned (never added to the world). */
    private record Spawned(EntityType<?> type, BlockPos pos, boolean nearLava) {}

    /**
     * Minecraft's natural spawning of monsters, step by step, at {@value #ATTEMPTS} random columns of the chunks (on the
     * ground: the spot above the top block a mob can stand on): the biome's monster list there (with Forge's additions)
     * picks a mob by weight; then the same checks as {@code NaturalSpawner}: its placement (on solid ground, room, no
     * fluid), its spawn rules (for the golems: not Peaceful, a block it may spawn on, and lava near for a lava golem),
     * room for its body, the mob's own check, and the biome's crowding limit (spawn costs: Minecraft's own
     * {@link PotentialCalculator}, charged with each mob the pass "spawns"). No player is needed and nothing is added.
     */
    private static Pass spawnPass(ServerLevel dross, List<LevelChunk> chunks)
    {
        RandomSource random = RandomSource.create(PASS_SEED);
        ChunkGenerator generator = dross.getChunkSource().getGenerator();
        StructureManager structures = dross.structureManager();
        PotentialCalculator crowding = new PotentialCalculator();
        Map<EntityType<?>, Integer> picks = new LinkedHashMap<>();
        // (how many of each kind's picks its own rules and room would let spawn, before the crowding limit: how much each
        // kind's share in the world falls short of its share of the picks)
        Map<EntityType<?>, Integer> fits = new LinkedHashMap<>();
        List<Spawned> spawned = new ArrayList<>();
        int outside = 0;
        int emptyLists = 0;
        int lavaPicksNearLava = 0;
        int crowdedOut = 0;
        for (int i = 0; i < ATTEMPTS; i++)
        {
            LevelChunk chunk = chunks.get(random.nextInt(chunks.size()));
            int x = chunk.getPos().getMinBlockX() + random.nextInt(16);
            int z = chunk.getPos().getMinBlockZ() + random.nextInt(16);
            BlockPos pos = new BlockPos(x, chunk.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x & 15, z & 15) + 1, z);
            Holder<Biome> biome = dross.getBiome(pos);
            if (!biome.is(DrossBiomes.CINDER_WASTES))
            {
                outside++;
                continue;
            }
            WeightedRandomList<MobSpawnSettings.SpawnerData> list = EventHooks.getPotentialSpawns(dross, MobCategory.MONSTER, pos,
                    generator.getMobsAt(biome, structures, MobCategory.MONSTER, pos));
            Optional<MobSpawnSettings.SpawnerData> pick = list.getRandom(random);
            if (pick.isEmpty())
            {
                emptyLists++;
                continue;
            }
            EntityType<?> type = pick.get().type;
            picks.merge(type, 1, Integer::sum);
            boolean nearLava = WildGolemSpawns.isLavaNear(dross, pos);
            if (type == ModEntities.LAVA_GOLEM.get() && nearLava)
            {
                lavaPicksNearLava++;
            }
            if (!wouldSpawnNaturally(dross, type, pos, random))
            {
                continue;
            }
            fits.merge(type, 1, Integer::sum);
            MobSpawnSettings.MobSpawnCost cost = biome.value().getMobSettings().getMobSpawnCost(type);
            if (cost != null && crowding.getPotentialEnergyChange(pos, cost.charge()) > cost.energyBudget())
            {
                crowdedOut++;
                continue;
            }
            spawned.add(new Spawned(type, pos, nearLava));
            if (cost != null)
            {
                crowding.addCharge(pos, cost.charge());
            }
        }
        return new Pass(ATTEMPTS, outside, emptyLists, picks, lavaPicksNearLava, crowdedOut, spawned, fits);
    }

    private static void checkPass(ServerLevel dross, BlockPos site, Pass pass)
    {
        EntityType<?> stone = ModEntities.STONE_GOLEM.get();
        EntityType<?> lava = ModEntities.LAVA_GOLEM.get();
        EntityType<?> hermit = ModEntities.CINDER_HERMIT.get();
        EntityType<?> pallbearer = ModEntities.PALLBEARER.get();
        List<EntityType<?>> own = List.of(stone, lava, hermit, pallbearer);
        // (the Plague Crow is in their list too: it may be picked and spawn; the pass adds nothing to the world, so its own
        // cap of wild crows near never stops it here, and the site's cap below counts only the wastes' own four)
        List<EntityType<?>> listed = List.of(stone, lava, hermit, pallbearer, ModEntities.PLAGUE_CROW.get());
        int ownSpawned = (int) pass.spawned().stream().filter(s -> own.contains(s.type())).count();
        int stoneSpawned = (int) pass.spawned().stream().filter(s -> s.type() == stone).count();
        int lavaSpawned = (int) pass.spawned().stream().filter(s -> s.type() == lava).count();
        int hermitsSpawned = (int) pass.spawned().stream().filter(s -> s.type() == hermit).count();
        int pallbearersSpawned = (int) pass.spawned().stream().filter(s -> s.type() == pallbearer).count();
        double closest = Double.POSITIVE_INFINITY;
        for (int a = 0; a < pass.spawned().size(); a++)
        {
            for (int b = a + 1; b < pass.spawned().size(); b++)
            {
                closest = Math.min(closest, Math.sqrt(pass.spawned().get(a).pos().distSqr(pass.spawned().get(b).pos())));
            }
        }
        Map<String, Integer> picks = new LinkedHashMap<>();
        pass.picks().forEach((type, n) -> picks.put(EntityType.getKey(type).toString(), n));
        Map<String, Integer> fits = new LinkedHashMap<>();
        pass.fits().forEach((type, n) -> fits.put(EntityType.getKey(type).toString(), n));
        String where = "the Cinder Wastes site at " + site.getX() + ", " + site.getZ();
        LOGGER.info("[dross spawns] {}: {} attempts ({} outside the biome), picked {} ({} lava golem picks near lava); would spawn {} stone"
                        + " golem(s), {} lava golem(s), {} Cinder Hermit(s) and {} Pallbearer(s), {} more kept out by the crowding limit;"
                        + " the closest two {} blocks apart",
                where, pass.attempts(), pass.outside(), picks, pass.lavaPicksNearLava(), stoneSpawned, lavaSpawned, hermitsSpawned,
                pallbearersSpawned, pass.crowdedOut(), Double.isInfinite(closest) ? "-" : String.format(Locale.ROOT, "%.1f", closest));
        LOGGER.info("[dross spawns] {}: picks that their own rules and room would let spawn (before the crowding limit): {}", where, fits);

        List<String> problems = new ArrayList<>();
        if (pass.outside() == pass.attempts())
        {
            problems.add("none of the site's columns are Cinder Wastes");
        }
        if (pass.emptyLists() > 0)
        {
            problems.add(pass.emptyLists() + " spots had no monster to pick at all");
        }
        for (EntityType<?> type : pass.picks().keySet())
        {
            if (!listed.contains(type))
            {
                problems.add(EntityType.getKey(type) + " was picked to spawn there (only the Cinder Wastes' own mobs and the Plague Crow should)");
            }
        }
        for (EntityType<?> mob : listed)
        {
            if (!pass.picks().containsKey(mob))
            {
                problems.add(EntityType.getKey(mob) + " was never picked in " + pass.attempts() + " attempts");
            }
        }
        for (Spawned s : pass.spawned())
        {
            if (!listed.contains(s.type()))
            {
                problems.add(EntityType.getKey(s.type()) + " would spawn at " + s.pos().toShortString());
            }
            if (s.type() == lava && !s.nearLava())
            {
                problems.add("a lava golem would spawn at " + s.pos().toShortString() + " with no lava near");
            }
            if (s.type() == pallbearer && !CinderMobs.hasHeadroom(dross, s.pos()))
            {
                problems.add("a Pallbearer would spawn at " + s.pos().toShortString() + " without its open air over it");
            }
        }
        if (stoneSpawned < MIN_STONE_GOLEMS)
        {
            problems.add("no stone golem would spawn on the site's ground");
        }
        if (ownSpawned > MAX_GOLEMS_ON_SITE)
        {
            problems.add(ownSpawned + " mobs would spawn on the 80 x 80 site (at most " + MAX_GOLEMS_ON_SITE
                    + ": the crowding limit should keep them few)");
        }
        if (!problems.isEmpty())
        {
            throw new GameTestAssertException("natural spawning on " + where + " isn't right: " + String.join("; ", problems));
        }
    }

    /**
     * True if natural spawning would put a mob of this type at {@code pos} (its feet): the same checks, in the same order,
     * as Minecraft's {@code NaturalSpawner} (its placement, its spawn rules, room for its body, then the mob's own check
     * and nothing in the way). The mob made for the last check is never added to the world.
     */
    private static boolean wouldSpawnNaturally(ServerLevel level, EntityType<?> type, BlockPos pos, RandomSource random)
    {
        if (type.getCategory() == MobCategory.MISC || !type.canSummon()
                || !SpawnPlacements.isSpawnPositionOk(type, level, pos)
                || !SpawnPlacements.checkSpawnRules(type, level, MobSpawnType.NATURAL, pos, random)
                || !level.noCollision(type.getSpawnAABB(pos.getX() + 0.5D, pos.getY(), pos.getZ() + 0.5D)))
        {
            return false;
        }
        Entity entity = type.create(level);
        if (!(entity instanceof Mob mob))
        {
            return false;
        }
        mob.moveTo(pos.getX() + 0.5D, pos.getY(), pos.getZ() + 0.5D, 0.0F, 0.0F);
        // (the Cinder Wastes' own mobs then settle where their whole body fits, or don't come: boss/cinder/CinderMobEvents)
        return EventHooks.checkSpawnPosition(mob, level, MobSpawnType.NATURAL)
                && (!(mob instanceof CinderMob cinder) || cinder.settle(level));
    }

    // ---------------------------------------------------------------------------------------------
    // Helpers
    // ---------------------------------------------------------------------------------------------

    private static Set<EntityType<?>> types(WeightedRandomList<MobSpawnSettings.SpawnerData> list)
    {
        Set<EntityType<?>> out = new LinkedHashSet<>();
        for (MobSpawnSettings.SpawnerData data : list.unwrap())
        {
            out.add(data.type);
        }
        return out;
    }

    /** A list as "id weight min-max" lines, in its order (for comparing and for messages). */
    private static List<String> describe(WeightedRandomList<MobSpawnSettings.SpawnerData> list)
    {
        List<String> out = new ArrayList<>();
        for (MobSpawnSettings.SpawnerData data : list.unwrap())
        {
            out.add(EntityType.getKey(data.type) + " " + data.getWeight().asInt() + " " + data.minCount + "-" + data.maxCount);
        }
        return out;
    }
}
