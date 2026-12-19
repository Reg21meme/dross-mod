package com.reg21meme.dross.boss.trickster.home;

import com.mojang.logging.LogUtils;
import com.reg21meme.dross.boss.trickster.Trickster;
import com.reg21meme.dross.boss.trickster.TricksterTuning;
import com.reg21meme.dross.quest.DrossAdvancements;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.phys.Vec3;
import org.slf4j.Logger;

/**
 * The Lord of the Flock's home, for the boss ({@link Trickster}): the small API the fight calls (BOSS_PLAN.md, "His home: the
 * Rotting Field"). A boss that came out of a field's post ({@link TricksterFieldKeeper}) carries his field in his own saved
 * data ({@link #HOME_TAG}: its id, his post's spot and way in, and its box), so he knows his way home after unloading, a
 * restart or his chunk unloading; a spawn-egg, summoned or showcase one has none and is never at home.
 * <ul>
 *   <li>{@link #tagHome}: puts a boss's field in his saved data (the keeper's, the arena's);</li>
 *   <li>{@link #atHome}: true if he's a field's boss (the fight asks it for {@code lockedAs}: a boss at home treats a player
 *       whose Oracle quest hasn't reached him as nobody);</li>
 *   <li>{@link #onReset}: his reset (nobody near for 3 minutes): back onto his post, facing the way in (his dormant pose is the
 *       fight's own reset);</li>
 *   <li>{@link #onDeath}: records the field beaten if he was at home (any death, {@code /kill} too: never again) and, wherever he
 *       died, grants "The Last Laugh" ({@code dross:the_last_laugh}) to the player credited with the kill and every player within
 *       {@link #VICTOR_RANGE} blocks, never for {@code /kill}.</li>
 * </ul>
 * Everything here is for the server thread.
 */
public final class TricksterHome
{
    private static final Logger LOGGER = LogUtils.getLogger();

    /** A field's boss carries his field in his own saved data under this name. */
    public static final String HOME_TAG = "DrossTricksterField";
    /** The advancement "The Last Laugh" (Quest's JSON, step 20): {@code dross:the_last_laugh}. */
    public static final String LAST_LAUGH = "the_last_laugh";
    /** The player credited with the kill and everyone within this many blocks of him when he dies get the advancement. */
    public static final double VICTOR_RANGE = 48.0D;

    private TricksterHome() {}

    /** Gives a boss his field (he came out of its post): its id, his post's spot and yaw, and its box. */
    public static void tagHome(Trickster boss, TricksterFieldSite site)
    {
        CompoundTag tag = new CompoundTag();
        tag.putLong("Id", site.id());
        Vec3 feet = site.postFeet();
        tag.putDouble("PostX", feet.x);
        tag.putDouble("PostY", feet.y);
        tag.putDouble("PostZ", feet.z);
        tag.putFloat("Yaw", site.postYaw());
        BoundingBox box = site.footprint();
        tag.putIntArray("Box", new int[] {box.minX(), box.minY(), box.minZ(), box.maxX(), box.maxY(), box.maxZ()});
        boss.getPersistentData().put(HOME_TAG, tag);
    }

    /** True if this boss is a field's (he came out of its post): at home in the sense the fight cares about. */
    public static boolean atHome(Trickster boss)
    {
        return boss.getPersistentData().contains(HOME_TAG) && !boss.isShowcase();
    }

    /** The id of the field this boss belongs to ({@link TricksterFieldSite#id()}), or empty. */
    public static Optional<Long> fieldOf(Trickster boss)
    {
        CompoundTag home = boss.getPersistentData().getCompound(HOME_TAG);
        return home.isEmpty() ? Optional.empty() : Optional.of(home.getLong("Id"));
    }

    /** Where his feet go on his post (his field's, in his saved data), or null if he has no field. */
    public static Vec3 postFeet(Trickster boss)
    {
        CompoundTag home = boss.getPersistentData().getCompound(HOME_TAG);
        return home.isEmpty() ? null : new Vec3(home.getDouble("PostX"), home.getDouble("PostY"), home.getDouble("PostZ"));
    }

    /**
     * His reset: puts him back on his post, facing the way in (he hangs there dormant: the fight's own reset sets that). A
     * boss that isn't at home isn't moved. Call it after the reset's other steps.
     */
    public static void onReset(Trickster boss)
    {
        CompoundTag home = boss.getPersistentData().getCompound(HOME_TAG);
        if (home.isEmpty() || boss.level().isClientSide || boss.isShowcase())
        {
            return;
        }
        boss.getNavigation().stop();
        boss.setDeltaMovement(Vec3.ZERO);
        boss.teleportTo(home.getDouble("PostX"), home.getDouble("PostY") + TricksterTuning.HOVER,
                home.getDouble("PostZ"));
        boss.setFacing(home.getFloat("Yaw"));
    }

    /**
     * He died. If he was at home, his field is beaten for good (any death, {@code /kill} too). And wherever he died: unless it
     * was {@code /kill} (or the void), "The Last Laugh" for the player credited with the kill and every player within
     * {@link #VICTOR_RANGE} blocks of him (not spectators), each once.
     */
    public static void onDeath(Trickster boss, DamageSource source)
    {
        if (!(boss.level() instanceof ServerLevel level) || boss.isShowcase())
        {
            return;
        }
        Optional<Long> field = fieldOf(boss);
        if (field.isPresent())
        {
            TricksterFieldKeeper.recordDefeat(level.getServer(), field.get(), boss.getUUID());
            LOGGER.info("Rotting Field: its Lord of the Flock was beaten ({}); the field stays empty for good.", source.getMsgId());
        }
        if (source.is(DamageTypes.GENERIC_KILL) || (source.is(DamageTypes.FELL_OUT_OF_WORLD) && source.getEntity() == null))
        {
            return;
        }
        for (ServerPlayer player : victors(boss, level, source))
        {
            DrossAdvancements.grant(player, LAST_LAUGH);
            // his trophy, like the other bosses' (the shared TrophyRewards)
            com.reg21meme.dross.boss.trickster.trophy.TricksterTrophies.giveTo(player,
                    com.reg21meme.dross.boss.trickster.trophy.TricksterTrophies.DROP_DESIGN);
        }
    }

    /** The player credited with the kill (wherever they are) and every non-spectator within {@link #VICTOR_RANGE} blocks, each once. */
    static Iterable<ServerPlayer> victors(Trickster boss, ServerLevel level, DamageSource source)
    {
        Map<UUID, ServerPlayer> victors = new LinkedHashMap<>();
        ServerPlayer killer = creditedPlayer(boss, level, source);
        if (killer != null)
        {
            victors.put(killer.getUUID(), killer);
        }
        for (ServerPlayer player : level.players())
        {
            if (!player.isSpectator() && player.distanceToSqr(boss) <= VICTOR_RANGE * VICTOR_RANGE)
            {
                victors.putIfAbsent(player.getUUID(), player);
            }
        }
        return victors.values();
    }

    private static ServerPlayer creditedPlayer(Trickster boss, ServerLevel level, DamageSource source)
    {
        Entity attacker = source.getEntity();
        UUID id = null;
        if (attacker instanceof ServerPlayer player)
        {
            id = player.getUUID();
        }
        else if (attacker instanceof OwnableEntity pet)
        {
            id = pet.getOwnerUUID();
        }
        if (id == null && boss.getLastHurtByMob() instanceof Player player)
        {
            id = player.getUUID();
        }
        return id == null ? null : level.getServer().getPlayerList().getPlayer(id);
    }
}
