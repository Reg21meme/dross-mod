package com.reg21meme.dross.boss.trickster;

import com.reg21meme.dross.Dross;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.entity.EntityJoinLevelEvent;
import net.minecraftforge.event.entity.living.LivingDropsEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/**
 * A dead player's things, for the wild Plague Crows to steal (the user, November 29, 2026: "make it also steal items
 * when you die, from your corpse, and hold it in its mouth and place it on top of trees"). When a player dies and drops
 * their things (nothing with keepInventory, nothing a gravestone mod took first), each dropped item is tagged
 * {@link #CORPSE_TAG} (an entity tag, saved with it), and the spot is remembered for {@link
 * TricksterTuning#WILD_CROW_LOOT_MEMORY} (also when its items load again with their land), so a crow only looks for
 * things where a death was. At most {@link TricksterTuning#WILD_CROW_THIEVES} crows go for one death's things, each
 * item by one crow only; what a crow puts down (on its treetop, or when it's hit or dies) is tagged {@link #STASH_TAG}
 * and never stolen again.
 */
@Mod.EventBusSubscriber(modid = Dross.MODID)
public final class PlagueCrowLoot
{
    /** On a dead player's dropped item: a corpse's, for crows to steal. */
    public static final String CORPSE_TAG = "dross.corpse_loot";
    /** On an item a crow put down: never stolen again, never despawns. */
    public static final String STASH_TAG = "dross.crow_stash";

    /** Where a player died and dropped their things, and which crows have claimed which of them. */
    public static final class Spot
    {
        private Vec3 at;
        private long seen;
        private int thieves;
        private final Map<UUID, UUID> claims = new HashMap<>();

        private Spot(Vec3 at, long seen)
        {
            this.at = at;
            this.seen = seen;
        }

        /** Where its things lie. */
        public AABB area()
        {
            double r = TricksterTuning.WILD_CROW_LOOT_SPREAD;
            return new AABB(this.at, this.at).inflate(r, r, r);
        }

        public boolean claimed(UUID item)
        {
            return this.claims.containsKey(item);
        }

        /** A crow goes for one of its items (it counts as one of its thieves). */
        public void claim(UUID item, UUID crow)
        {
            this.claims.put(item, crow);
            this.thieves++;
        }
    }

    private static final Map<ResourceKey<Level>, List<Spot>> SPOTS = new HashMap<>();

    private PlagueCrowLoot() {}

    /** A dead player's things are a corpse's (the last word on them: a mod that keeps them in a grave cancels first). */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onDrops(LivingDropsEvent event)
    {
        if (event.getEntity() instanceof ServerPlayer)
        {
            for (ItemEntity item : event.getDrops())
            {
                item.addTag(CORPSE_TAG);
            }
        }
    }

    /** A corpse's item coming into the world (just dropped, or loading again with its land): its spot is remembered. */
    @SubscribeEvent
    public static void onJoin(EntityJoinLevelEvent event)
    {
        if (event.getEntity() instanceof ItemEntity item && event.getLevel() instanceof ServerLevel level
                && item.getTags().contains(CORPSE_TAG))
        {
            remember(level, item.position());
        }
    }

    @SubscribeEvent
    public static void onServerStopped(ServerStoppedEvent event)
    {
        SPOTS.clear();
    }

    private static void remember(ServerLevel level, Vec3 at)
    {
        List<Spot> spots = SPOTS.computeIfAbsent(level.dimension(), k -> new ArrayList<>());
        long now = level.getGameTime();
        double merge = TricksterTuning.WILD_CROW_LOOT_SPREAD;
        for (Spot spot : spots)
        {
            if (spot.at.distanceToSqr(at) <= merge * merge)
            {
                spot.seen = now;
                return;
            }
        }
        spots.add(new Spot(at, now));
    }

    /**
     * The nearest death within {@code range} of {@code from} whose things a crow may still go for (fresh, and fewer than
     * {@link TricksterTuning#WILD_CROW_THIEVES} crows have gone for them); null almost always (nobody died near).
     */
    @Nullable
    public static Spot nearest(ServerLevel level, Vec3 from, double range)
    {
        List<Spot> spots = SPOTS.get(level.dimension());
        if (spots == null || spots.isEmpty())
        {
            return null;
        }
        long now = level.getGameTime();
        Spot best = null;
        double bestD = range * range;
        for (Iterator<Spot> it = spots.iterator(); it.hasNext(); )
        {
            Spot spot = it.next();
            if (now - spot.seen > TricksterTuning.WILD_CROW_LOOT_MEMORY || now < spot.seen)
            {
                it.remove();
                continue;
            }
            double d = spot.at.distanceToSqr(from);
            if (spot.thieves < TricksterTuning.WILD_CROW_THIEVES && d <= bestD)
            {
                best = spot;
                bestD = d;
            }
        }
        return best;
    }

    /** A crow's claim on {@code item} is over (it got it, gave up, or is gone): another crow may go for it. */
    public static void release(Level level, @Nullable UUID item)
    {
        List<Spot> spots = item == null ? null : SPOTS.get(level.dimension());
        if (spots != null)
        {
            for (Spot spot : spots)
            {
                spot.claims.remove(item);
            }
        }
    }
}
