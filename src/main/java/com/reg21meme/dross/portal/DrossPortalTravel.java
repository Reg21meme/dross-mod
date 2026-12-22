package com.reg21meme.dross.portal;

import com.mojang.logging.LogUtils;
import com.reg21meme.dross.Dross;
import com.reg21meme.dross.dimension.ModDimensions;
import com.reg21meme.dross.registry.ModBlocks;
import com.reg21meme.dross.world.PortalSite;
import java.util.ArrayList;
import java.util.Map;
import java.util.WeakHashMap;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import org.slf4j.Logger;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/**
 * Our own "standing in the portal" timer, so we never touch vanilla's Nether portal logic.
 * <ul>
 *   <li>While an entity is inside a Dross portal, its timer counts up once per tick.</li>
 *   <li>When it reaches the entity's portal wait time (4 seconds for survival players, instant
 *       for creative players and other entities, same as vanilla), the entity is teleported.</li>
 *   <li>After a trip the entity gets the normal portal cooldown, and the cooldown keeps being
 *       refreshed while it still stands in a portal, so it never bounces straight back.</li>
 * </ul>
 * Players and other entities (mobs, items) can all travel, like the nether portal.
 * Where they land is decided by {@link DrossTeleporter}: every portal outside the Dross leads to the hub,
 * and the hub's exit portal leads to the castle portal.
 * <p>
 * Exception: a Portal Orb item thrown into a lit portal outside the Dross doesn't travel. It's pushed back out
 * ({@link DrossPortalActivation#pushBackOrb}).
 */
@EventBusSubscriber(modid = Dross.MODID)
public final class DrossPortalTravel
{
    private static final Logger LOGGER = LogUtils.getLogger();

    private static final Map<Entity, PortalTimer> TIMERS = new WeakHashMap<>();
    private static boolean warnedMissingDimension = false;

    private static final class PortalTimer
    {
        int time;
        boolean insideThisTick;
        BlockPos portalPos = BlockPos.ZERO;
    }

    private DrossPortalTravel() {}

    /** Called (server side) every tick an entity is inside a Dross portal block. */
    public static void onEntityInside(Entity entity, BlockPos portalPos)
    {
        if (DrossPortalActivation.pushBackOrb(entity, portalPos))
        {
            return; // a Portal Orb thrown into an already lit portal pops back out instead of travelling
        }
        if (entity.isOnPortalCooldown())
        {
            entity.setPortalCooldown(); // like vanilla: you have to step out before you can travel again
            return;
        }
        PortalTimer timer = TIMERS.get(entity);
        if (timer == null)
        {
            timer = new PortalTimer();
            TIMERS.put(entity, timer);
            warmDestination(entity);
        }
        timer.insideThisTick = true;
        timer.portalPos = portalPos.immutable();
    }

    /**
     * Server players only get their "inside block" check when the client sends a movement packet,
     * which can skip ticks while they stand still. So we also check their bounding box every tick.
     */
    @SubscribeEvent
    public static void onPlayerTick(PlayerTickEvent.Post event)
    {
        if (event.getEntity().level().isClientSide
                || event.getEntity().isSpectator() || !event.getEntity().canUsePortal(true)) // PORT: 1.21's canChangeDimensions() is canUsePortal
        {
            return;
        }
        Level level = event.getEntity().level();
        AABB box = event.getEntity().getBoundingBox().deflate(1.0E-7D);
        BlockPos min = BlockPos.containing(box.minX, box.minY, box.minZ);
        BlockPos max = BlockPos.containing(box.maxX, box.maxY, box.maxZ);
        for (BlockPos pos : BlockPos.betweenClosed(min, max))
        {
            if (level.getBlockState(pos).is(ModBlocks.DROSS_PORTAL.get()))
            {
                onEntityInside(event.getEntity(), pos);
                return;
            }
        }
    }

    @SubscribeEvent
    public static void onServerTick(ServerTickEvent.Post event)
    {
        if (TIMERS.isEmpty())
        {
            return;
        }
        for (Map.Entry<Entity, PortalTimer> entry : new ArrayList<>(TIMERS.entrySet()))
        {
            Entity entity = entry.getKey();
            PortalTimer timer = entry.getValue();
            if (entity == null || entity.isRemoved())
            {
                TIMERS.remove(entity);
                continue;
            }
            if (timer.insideThisTick)
            {
                timer.insideThisTick = false;
                if (entity.isPassenger())
                {
                    continue;
                }
                if (timer.time++ >= portalWaitTime(entity))
                {
                    TIMERS.remove(entity);
                    teleport(entity, timer.portalPos);
                }
            }
            else
            {
                timer.time = Mth.clamp(timer.time - 4, 0, Integer.MAX_VALUE);
                if (timer.time == 0)
                {
                    TIMERS.remove(entity);
                }
            }
        }
    }

    /**
     * A player has just stepped into a Dross portal: the chunks they'll land in start being made in the background now,
     * so the trip (after the portal's wait) finds them ready. Never stops the trip if it fails.
     */
    private static void warmDestination(Entity entity)
    {
        if (!(entity instanceof ServerPlayer player))
        {
            return;
        }
        try
        {
            MinecraftServer server = player.serverLevel().getServer();
            if (player.level().dimension() == ModDimensions.DROSS_LEVEL)
            {
                PortalSite.warmArrival(player.serverLevel());
            }
            else
            {
                ServerLevel dross = server.getLevel(ModDimensions.DROSS_LEVEL);
                if (dross != null)
                {
                    DrossHub.warmArrival(dross);
                }
            }
        }
        catch (RuntimeException e)
        {
            LOGGER.warn("Dross portal: getting the far side ready ahead of a trip failed; the trip makes it instead", e);
        }
    }

    /**
     * How many ticks an entity stands in the portal before it travels: for players 80 (4 seconds), 1 in creative; for
     * anything else none.
     */
    // PORT: 1.21 removed Entity.getPortalWaitTime(); this is vanilla's nether portal wait (NetherPortalBlock
    // .getPortalTransitionTime), from the same game rules whose defaults are 1.20's 80 and 1 ticks.
    private static int portalWaitTime(Entity entity)
    {
        if (entity instanceof Player player && entity.level() instanceof ServerLevel level)
        {
            return Math.max(1, level.getGameRules().getInt(player.getAbilities().invulnerable
                    ? GameRules.RULE_PLAYERS_NETHER_PORTAL_CREATIVE_DELAY
                    : GameRules.RULE_PLAYERS_NETHER_PORTAL_DEFAULT_DELAY));
        }
        return 0;
    }

    private static void teleport(Entity entity, BlockPos portalPos)
    {
        if (!(entity.level() instanceof ServerLevel from))
        {
            return;
        }
        MinecraftServer server = from.getServer();
        boolean inDross = from.dimension() == ModDimensions.DROSS_LEVEL;
        ResourceKey<Level> destKey = inDross ? Level.OVERWORLD : ModDimensions.DROSS_LEVEL;
        ServerLevel dest = server.getLevel(destKey);
        if (dest == null)
        {
            if (!warnedMissingDimension)
            {
                warnedMissingDimension = true;
                LOGGER.warn("Dross portal: dimension {} is not loaded, so the portal can't teleport anyone.", destKey.location());
            }
            entity.setPortalCooldown();
            return;
        }

        entity.setPortalCooldown();
        // PORT: 1.21 asks canChangeDimensions(from, to) only on vanilla's own portal path, so ask it here: the trader
        // and the survivors refuse (in 1.20 the portal block asked canChangeDimensions() before anyone travelled).
        if (!entity.canChangeDimensions(from, dest))
        {
            return;
        }
        Entity arrived = entity.changeDimension(new DrossTeleporter().transition(entity, dest));
        if (!inDross && arrived instanceof ServerPlayer player)
        {
            DrossArrival.start(player);
        }
    }
}
