package com.reg21meme.dross.command;

import com.mojang.brigadier.exceptions.CommandSyntaxException;
import com.mojang.logging.LogUtils;
import com.reg21meme.dross.boss.trickster.Trickster;
import com.reg21meme.dross.boss.trickster.home.TricksterFieldBuilder;
import com.reg21meme.dross.boss.trickster.home.TricksterFieldSite;
import com.reg21meme.dross.boss.trickster.home.TricksterFields;
import com.reg21meme.dross.dimension.ModDimensions;
import com.reg21meme.dross.portal.DrossHub;
import com.reg21meme.dross.portal.DrossTeleporter;
import java.util.Optional;
import java.util.Set;
import net.minecraft.Util;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Difficulty;
import net.minecraft.world.phys.Vec3;
import org.slf4j.Logger;

/**
 * The Rotting Field's three commands, the Lord of the Flock's home (BOSS_PLAN.md, "His home: the Rotting Field"; wired into
 * {@link DrossCommand}, rule 9):
 * <ul>
 *   <li>{@code /dross showcase trickster_field}: the field built at once in front of you, its way in facing you, him on his
 *       post frozen in his dormant pose (on show: only {@code /kill} hurts him);</li>
 *   <li>{@code /dross boss arena trickster}: the same field with a real dormant Lord of the Flock on his post; he wakes as
 *       in the fight (16 blocks, or a hit) and is never locked (he isn't at home), for testing;</li>
 *   <li>{@code /dross goto lair trickster}: the way in of the nearest planned field (from you in the Dross, from the hub
 *       elsewhere), its land made first, with a note: waiting on his post, awake, or beaten.</li>
 * </ul>
 */
public final class TricksterFieldCommands
{
    private static final Logger LOGGER = LogUtils.getLogger();

    // ---- Chat messages: lang keys in en_us.json ----
    static final String SHOWCASE_SUCCESS = "commands.dross.showcase.trickster_field.success";
    static final String ARENA_SUCCESS = "commands.dross.boss.arena.trickster.success";
    static final String ARENA_PEACEFUL = "commands.dross.boss.arena.trickster.peaceful";
    static final String NO_DROSS = "commands.dross.goto.lair.trickster.no_dross";
    static final String NOT_FOUND = "commands.dross.goto.lair.trickster.not_found";
    static final String STOPPED = "commands.dross.goto.lair.trickster.stopped";
    static final String SUCCESS = "commands.dross.goto.lair.trickster.success";
    static final String WAITING = "commands.dross.goto.lair.trickster.waiting";
    static final String AWAKE = "commands.dross.goto.lair.trickster.awake";
    static final String BEATEN = "commands.dross.goto.lair.trickster.beaten";
    static final String PEACEFUL = "commands.dross.goto.lair.trickster.peaceful";

    /** If the doorstep isn't safe, the nearest safe ground is looked for this far round it. */
    public static final int FALLBACK_RADIUS = 8;

    private TricksterFieldCommands() {}

    // ---------------------------------------------------------------- showcase and arena

    /** {@code /dross showcase trickster_field}. */
    public static int showcase(CommandSourceStack source)
    {
        ServerLevel level = source.getLevel();
        TricksterFieldSite site = TricksterFieldBuilder.buildInFront(level, source.getPosition(), source.getRotation().y);
        TricksterFieldBuilder.clearBosses(level, site);
        Trickster boss = Trickster.spawnShowcase(level, site.postFeet(), site.postYaw());
        if (boss != null)
        {
            boss.playShowcase("dormant");
        }
        LOGGER.info("[showcase trickster_field] {}: the Rotting Field built {}", source.getTextName(), site.describe());
        source.sendSuccess(() -> Component.translatable(SHOWCASE_SUCCESS, site.x(), site.groundY() + 1, site.z()), true);
        return 1;
    }

    /** {@code /dross boss arena trickster}. */
    public static int arena(CommandSourceStack source)
    {
        ServerLevel level = source.getLevel();
        TricksterFieldSite site = TricksterFieldBuilder.buildInFront(level, source.getPosition(), source.getRotation().y);
        TricksterFieldBuilder.clearBosses(level, site);
        if (level.getDifficulty() == Difficulty.PEACEFUL)
        {
            source.sendFailure(Component.translatable(ARENA_PEACEFUL));
            return 0;
        }
        Trickster boss = Trickster.spawnBoss(level, site.postFeet(), site.postYaw(), true);
        LOGGER.info("[boss arena trickster] {}: the Rotting Field built {}{}", source.getTextName(), site.describe(), boss == null ? ", but the boss couldn't be made" : "");
        source.sendSuccess(() -> Component.translatable(ARENA_SUCCESS, site.x(), site.groundY() + 1, site.z()), true);
        return 1;
    }

    // ---------------------------------------------------------------- goto lair trickster

    /** {@code /dross goto lair trickster}. */
    static int gotoLair(CommandSourceStack source) throws CommandSyntaxException
    {
        ServerPlayer player = source.getPlayerOrException();
        ServerLevel dross = source.getServer().getLevel(ModDimensions.DROSS_LEVEL);
        if (dross == null)
        {
            source.sendFailure(Component.translatable(NO_DROSS));
            return 0;
        }
        boolean fromHere = player.level() == dross;
        BlockPos from = fromHere ? player.blockPosition() : DrossHub.CENTER;
        long started = Util.getMillis();
        Optional<TricksterFieldSite> found = TricksterFields.nearest(dross, from);
        if (found.isEmpty())
        {
            LOGGER.info("[goto lair trickster] {}: no Rotting Field found from {} ({} ms)", player.getName().getString(), from.toShortString(),
                    Util.getMillis() - started);
            source.sendFailure(Component.translatable(NOT_FOUND));
            return 0;
        }
        TricksterFieldSite field = found.get();
        TricksterFields.prepare(dross, field);
        BlockPos door = field.doorstep();
        Optional<Vec3> landing = Optional.empty();
        for (int ring = 0; ring <= FALLBACK_RADIUS && landing.isEmpty(); ring++)
        {
            for (int dx = -ring; dx <= ring && landing.isEmpty(); dx++)
            {
                for (int dz = -ring; dz <= ring && landing.isEmpty(); dz++)
                {
                    if (Math.max(Math.abs(dx), Math.abs(dz)) == ring)
                    {
                        dross.getChunkAt(new BlockPos(door.getX() + dx, 0, door.getZ() + dz));
                        landing = DrossTeleporter.findSafeSpot(dross, player, door.getX() + dx, door.getZ() + dz, 0);
                    }
                }
            }
        }
        if (landing.isEmpty())
        {
            source.sendFailure(Component.translatable(NOT_FOUND));
            return 0;
        }
        Vec3 spot = landing.get();
        player.teleportTo(dross, spot.x, spot.y, spot.z, Set.of(), field.doorstepYaw(), 8.0F);
        if (player.level() != dross)
        {
            source.sendFailure(Component.translatable(STOPPED));
            return 0;
        }
        player.setDeltaMovement(Vec3.ZERO);
        player.resetFallDistance();
        BlockPos feet = BlockPos.containing(spot);
        String state = TricksterFields.isBeaten(source.getServer(), field) ? BEATEN
                : TricksterFields.isBossAwake(source.getServer(), field) ? AWAKE
                : dross.getDifficulty() == Difficulty.PEACEFUL ? PEACEFUL : WAITING;
        LOGGER.info("[goto lair trickster] {}: teleported to the way into the Rotting Field {} ({} ms; {})", player.getName().getString(), field.describe(),
                Util.getMillis() - started, state);
        source.sendSuccess(() -> Component.translatable(SUCCESS, feet.getX(), feet.getY(), feet.getZ(), Component.translatable(state)), true);
        return 1;
    }
}
