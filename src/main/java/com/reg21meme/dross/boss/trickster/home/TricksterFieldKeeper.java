package com.reg21meme.dross.boss.trickster.home;

import com.mojang.logging.LogUtils;
import com.reg21meme.dross.Dross;
import com.reg21meme.dross.boss.trickster.Trickster;
import com.reg21meme.dross.dimension.ModDimensions;
import java.util.HashMap;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import javax.annotation.Nullable;
import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.EntityJoinLevelEvent;
import net.minecraftforge.event.entity.living.LivingDeathEvent;
import net.minecraftforge.event.entity.living.LivingEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import org.slf4j.Logger;

import static com.reg21meme.dross.boss.trickster.home.TricksterFieldTuning.*;

/**
 * The Lord of the Flock at home: looks after the Rotting Fields the boss-site planner put in Blightwood
 * ({@link TricksterFieldStructure}, built with the land). Every {@value TricksterFieldTuning#CHECK_INTERVAL_TICKS} ticks, for
 * each field near a player in the Dross:
 * <ul>
 *   <li><b>Its tidy-up</b> (once per field, a step a server tick: {@link TricksterFieldTidy}): when a player is within
 *       {@value TricksterFieldTuning#TIDY_RANGE} blocks and its land is loaded, the trees and mushrooms that grew into it are
 *       felled and its template is placed again.</li>
 *   <li><b>Him</b>: a player (not a spectator) within {@value TricksterFieldTuning#KING_RANGE} blocks of his post, its land loaded
 *       with its entities, the field really built, tidied, not beaten, not on Peaceful: he comes once, dormant, hanging on his
 *       post facing the way in ({@link Trickster#spawnBoss}). He wakes as always (16 blocks, or a hit; a spawn egg's wakes at
 *       once, his home's never) with his boss bar, his rewards and everything else unchanged.</li>
 *   <li><b>One per field</b>: his UUID is saved for the field ({@link TricksterFieldData}) and his field in his own saved data
 *       ({@link TricksterHome#HOME_TAG}), so unloading or restarting never makes a second one. An older copy of a field
 *       that already has a newer one is removed as it loads.</li>
 *   <li><b>Beaten</b>: any death counts ({@code /kill} too): the field stays empty for good (no respawn). One that's removed
 *       without dying (Peaceful) isn't beaten: the next player who comes near finds a new one at once.</li>
 * </ul>
 */
@Mod.EventBusSubscriber(modid = Dross.MODID)
public final class TricksterFieldKeeper
{
    private static final Logger LOGGER = LogUtils.getLogger();

    /** The tidy-ups under way, by field. Server thread. */
    private static final Map<Long, TricksterFieldTidy> TIDYING = new HashMap<>();

    private TricksterFieldKeeper() {}

    // ---------------------------------------------------------------- finding fields near players

    @SubscribeEvent
    public static void onServerTick(TickEvent.ServerTickEvent event)
    {
        if (event.phase != TickEvent.Phase.END)
        {
            return;
        }
        MinecraftServer server = event.getServer();
        ServerLevel dross = server.getLevel(ModDimensions.DROSS_LEVEL);
        if (dross == null)
        {
            return;
        }
        try
        {
            stepTidy(server, dross);
            if (server.getTickCount() % CHECK_INTERVAL_TICKS == 0 && !dross.players().isEmpty())
            {
                check(server, dross);
            }
        }
        catch (RuntimeException e)
        {
            LOGGER.error("Rotting Fields: looking after the fields' Lords of the Flock failed.", e);
        }
    }

    /** One tidy step (one field a tick, at most about 40 ms of work). */
    private static void stepTidy(MinecraftServer server, ServerLevel dross)
    {
        Iterator<Map.Entry<Long, TricksterFieldTidy>> it = TIDYING.entrySet().iterator();
        if (it.hasNext())
        {
            Map.Entry<Long, TricksterFieldTidy> next = it.next();
            boolean done;
            try
            {
                done = next.getValue().step();
            }
            catch (RuntimeException e)
            {
                // (one field's tidy-up failing mustn't hold up every other field, or keep its boss away for good)
                LOGGER.error("Rotting Field {}: its tidy-up failed; it's left as it is.", next.getKey(), e);
                done = true;
            }
            if (done)
            {
                TricksterFieldData.get(server).setTidied(next.getKey());
                it.remove();
            }
        }
    }

    /** One look: every field with a player near gets its tidy-up and its boss, if they should. */
    static void check(MinecraftServer server, ServerLevel dross)
    {
        Map<Long, TricksterFieldSite> near = new LinkedHashMap<>();
        for (ServerPlayer player : dross.players())
        {
            if (!counts(player))
            {
                continue;
            }
            for (TricksterFieldSite field : TricksterFields.near(dross, player.getBlockX(), player.getBlockZ(), SEARCH_RADIUS))
            {
                near.putIfAbsent(field.id(), field);
            }
        }
        long now = server.overworld().getGameTime();
        for (TricksterFieldSite field : near.values())
        {
            checkField(server, dross, field, now);
        }
    }

    /** A player who counts: not a spectator, alive. */
    private static boolean counts(ServerPlayer player)
    {
        return !player.isSpectator() && player.isAlive();
    }

    /** True if a player who counts is within {@code range} blocks of the field's post. */
    private static boolean playerWithin(ServerLevel dross, TricksterFieldSite field, double range)
    {
        Vec3 post = field.postFeet();
        for (ServerPlayer player : dross.players())
        {
            if (counts(player) && player.position().distanceToSqr(post) <= range * range)
            {
                return true;
            }
        }
        return false;
    }

    /** True once the field's structure is really there (its start chunk made and holding a piece at the post). */
    static boolean built(ServerLevel dross, TricksterFieldSite field)
    {
        Structure structure = TricksterFields.structure(dross);
        if (structure == null || dross.getChunkSource().getChunkNow(field.x() >> 4, field.z() >> 4) == null)
        {
            return false;
        }
        return dross.structureManager().getStructureWithPieceAt(field.ground(), structure).isValid();
    }

    // ---------------------------------------------------------------- one field

    static void checkField(MinecraftServer server, ServerLevel dross, TricksterFieldSite field, long now)
    {
        TricksterFieldData data = TricksterFieldData.get(server);
        long id = field.id();
        boolean tidied = data.tidied(id);
        if (!tidied)
        {
            if (!TIDYING.containsKey(id) && playerWithin(dross, field, TIDY_RANGE) && TricksterFieldTidy.landLoaded(dross, field) && built(dross, field))
            {
                TIDYING.put(id, new TricksterFieldTidy(dross, field));
            }
            return;
        }
        boolean loaded = entitiesLoaded(dross, field);
        UUID bossId = data.boss(id);
        if (bossId != null)
        {
            Entity entity = dross.getEntity(bossId);
            if (entity instanceof Trickster boss && !boss.isRemoved())
            {
                if (!boss.isAlive() && !data.beaten(id))
                {
                    data.recordDefeat(id);      // dead (lying there), but his death wasn't seen
                }
                return;                         // he's there (hanging, fighting or lying dead): nothing more appears
            }
            if (!loaded)
            {
                return;                         // can't tell yet whether he's there
            }
            LOGGER.info("Rotting Field {}: its Lord of the Flock ({}) is gone{}.", field.describe(), bossId, data.beaten(id)
                    ? " (beaten; his body has vanished)" : " without being beaten (removed), so the next player who comes near finds a new one at once");
            data.forgetBoss(id);
        }
        if (dross.getDifficulty() == Difficulty.PEACEFUL || data.beaten(id) || !loaded || !playerWithin(dross, field, KING_RANGE)
                || !built(dross, field))
        {
            return;
        }
        appear(dross, data, field, now);
    }

    /** His field's land (the footprint and a chunk round it) is loaded with its entities, so "no boss" really means none. */
    static boolean entitiesLoaded(ServerLevel dross, TricksterFieldSite field)
    {
        for (ChunkPos chunk : TricksterFields.chunks(field, 16))
        {
            if (!dross.areEntitiesLoaded(chunk.toLong()))
            {
                return false;
            }
        }
        return true;
    }

    /** The field's Lord of the Flock appears, dormant on his post. */
    @Nullable
    static Trickster appear(ServerLevel dross, TricksterFieldData data, TricksterFieldSite field, long now)
    {
        Trickster boss = Trickster.spawnBoss(dross, field.postFeet(), field.postYaw(), true);
        if (boss == null)
        {
            LOGGER.warn("Rotting Field {}: the Lord of the Flock couldn't be created.", field.describe());
            return null;
        }
        TricksterHome.tagHome(boss, field);
        data.setBoss(field.id(), boss.getUUID());
        LOGGER.info("Rotting Field {}: the Lord of the Flock appears, dormant on his post at {} (game time {}).", field.describe(),
                BlockPos.containing(field.postFeet()).toShortString(), now);
        return boss;
    }

    /** A field's boss was beaten (any death): the field stays empty for good. Ignored for an old copy that isn't the field's boss now. */
    static void recordDefeat(MinecraftServer server, long field, UUID boss)
    {
        TricksterFieldData data = TricksterFieldData.get(server);
        UUID saved = data.boss(field);
        if (saved != null && !saved.equals(boss))
        {
            return;
        }
        data.recordDefeat(field);
    }

    // ---------------------------------------------------------------- events

    /** Notes (about once a second) whether a field's boss is awake. */
    @SubscribeEvent
    public static void onLivingTick(LivingEvent.LivingTickEvent event)
    {
        if (!(event.getEntity() instanceof Trickster boss) || !(boss.level() instanceof ServerLevel level) || boss.tickCount % 20 != 0
                || boss.isShowcase() || !boss.isAlive() || !level.dimension().equals(ModDimensions.DROSS_LEVEL))
        {
            return;
        }
        Optional<Long> field = TricksterHome.fieldOf(boss);
        field.ifPresent(id -> TricksterFieldData.get(level.getServer()).noteAwake(id, boss.phase() != Trickster.Phase.DORMANT));
    }

    /** A field's boss dies (any death, /kill too): the field stays empty for good. */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onDeath(LivingDeathEvent event)
    {
        if (!(event.getEntity() instanceof Trickster boss) || !(boss.level() instanceof ServerLevel level) || boss.isShowcase())
        {
            return;
        }
        Optional<Long> field = TricksterHome.fieldOf(boss);
        if (field.isPresent())
        {
            recordDefeat(level.getServer(), field.get(), boss.getUUID());
        }
    }

    /** One per field: an old boss of a field that already has a newer one is removed as he loads; a lost one is taken back. */
    @SubscribeEvent
    public static void onJoin(EntityJoinLevelEvent event)
    {
        if (!(event.getEntity() instanceof Trickster boss) || !(event.getLevel() instanceof ServerLevel level) || boss.isShowcase()
                || !level.dimension().equals(ModDimensions.DROSS_LEVEL))
        {
            return;
        }
        Optional<Long> field = TricksterHome.fieldOf(boss);
        if (field.isEmpty())
        {
            return;
        }
        TricksterFieldData data = TricksterFieldData.get(level.getServer());
        UUID saved = data.boss(field.get());
        if (saved == null)
        {
            if (boss.isAlive() && !data.beaten(field.get()))
            {
                data.adoptBoss(field.get(), boss.getUUID());   // he was carried off and forgotten; nobody has replaced him yet
            }
        }
        else if (!saved.equals(boss.getUUID()))
        {
            LOGGER.info("Rotting Field: an old Lord of the Flock of this field ({}) turned up at {}, but the field has a newer one ({}); the old one is removed.",
                    boss.getUUID(), boss.blockPosition().toShortString(), saved);
            event.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void onServerStopped(ServerStoppedEvent event)
    {
        TIDYING.clear();
    }
}
