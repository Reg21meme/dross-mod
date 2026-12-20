package com.reg21meme.dross.boss.trickster;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.dimension.DrossBiomes;
import com.reg21meme.dross.dimension.DrossHubSafeZone;
import com.reg21meme.dross.dimension.ModDimensions;
import com.reg21meme.dross.registry.ModEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.SpawnPlacements;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraftforge.event.entity.SpawnPlacementRegisterEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

import javax.annotation.Nullable;

/**
 * Where a wild Plague Crow may spawn by itself (the user, November 29, 2026: it lives in Blightwood, the Silverwood Forest
 * and the Cinder Wastes; their spawn lists are tools/terrain/worldgen.py's, "the Plague Crow", small groups of 1-3):
 * <ul>
 *   <li>only in those three biomes, and on the land (not under it: a cave, a lair, the sewers);</li>
 *   <li>never in the hub's safe zone ({@link DrossHubSafeZone});</li>
 *   <li>in any light (the Dross is always night; {@link PlagueCrow#getWalkTargetValue});</li>
 *   <li>on solid ground or on leaves (a treetop), with room over it for its body;</li>
 *   <li>never while {@link TricksterTuning#WILD_CROW_SPAWN_CAP} wild crows are within {@link
 *       TricksterTuning#WILD_CROW_SPAWN_AREA} blocks ("a few crows about, never flocks everywhere": this, not their
 *       weight in the lists, sets how many there are).</li>
 * </ul>
 * Not on Peaceful. Spawn eggs, commands and spawners skip the rest. Runs on the mod event bus.
 */
@Mod.EventBusSubscriber(modid = Dross.MODID, bus = Mod.EventBusSubscriber.Bus.MOD)
public final class PlagueCrowSpawns
{
    private PlagueCrowSpawns() {}

    /** Its placement: no rule of Minecraft's own (whose ground rule never lets anything but ocelots and parrots spawn on
     *  leaves); {@link #checkSpawn} has them all. */
    @SubscribeEvent
    public static void onSpawnPlacements(SpawnPlacementRegisterEvent event)
    {
        event.register(ModEntities.PLAGUE_CROW.get(), net.minecraft.world.entity.SpawnPlacementTypes.NO_RESTRICTIONS, Heightmap.Types.MOTION_BLOCKING,
                PlagueCrowSpawns::checkSpawn, SpawnPlacementRegisterEvent.Operation.REPLACE);
    }

    /** Minecraft's question before a crow spawns at {@code pos} (its feet). */
    public static boolean checkSpawn(EntityType<PlagueCrow> type, ServerLevelAccessor level, MobSpawnType reason, BlockPos pos,
                                     RandomSource random)
    {
        if (level.getDifficulty() == Difficulty.PEACEFUL)
        {
            return false;
        }
        if (reason != MobSpawnType.NATURAL && reason != MobSpawnType.CHUNK_GENERATION)
        {
            return true;
        }
        return refusal(level, pos) == null;
    }

    /** Why a natural spawn at {@code pos} is refused, or null if it isn't (the tests ask this). */
    @Nullable
    public static String refusal(ServerLevelAccessor level, BlockPos pos)
    {
        var biome = level.getBiome(pos);
        if (!biome.is(DrossBiomes.BLIGHTWOOD) && !biome.is(DrossBiomes.SILVERWOOD_FOREST) && !biome.is(DrossBiomes.CINDER_WASTES))
        {
            return "not in Blightwood, the Silverwood Forest or the Cinder Wastes";
        }
        if (level.getLevel().dimension().equals(ModDimensions.DROSS_LEVEL) && DrossHubSafeZone.isInSafeZone(pos))
        {
            return "in the hub's safe zone";
        }
        BlockPos below = pos.below();
        BlockState under = level.getBlockState(below);
        if (!under.is(BlockTags.LEAVES) && under.getCollisionShape(level, below).isEmpty())
        {
            return "nothing to stand on";
        }
        if (!CrowPerchSearch.empty(level, pos) || !CrowPerchSearch.empty(level, pos.above()))
        {
            return "no room over it";
        }
        // (one block of give: a thin layer of ash or snow on the ground may count as the top)
        if (pos.getY() < level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, pos.getX(), pos.getZ()) - 1)
        {
            return "under the land";
        }
        double r = TricksterTuning.WILD_CROW_SPAWN_AREA;
        if (level.getEntitiesOfClass(PlagueCrow.class, new AABB(pos).inflate(r), c -> c.mode() == PlagueCrow.Mode.WILD).size()
                >= TricksterTuning.WILD_CROW_SPAWN_CAP)
        {
            return TricksterTuning.WILD_CROW_SPAWN_CAP + " wild crows within " + (int) r + " blocks";
        }
        return null;
    }
}
