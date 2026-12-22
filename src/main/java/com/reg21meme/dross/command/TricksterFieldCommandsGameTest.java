package com.reg21meme.dross.command;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.boss.trickster.Trickster;
import com.reg21meme.dross.boss.trickster.home.TricksterFieldDesigns;
import com.reg21meme.dross.boss.trickster.home.TricksterFieldSite;
import com.reg21meme.dross.boss.trickster.home.TricksterFields;
import com.reg21meme.dross.dimension.ModDimensions;
import com.reg21meme.dross.portal.DrossHub;
import com.reg21meme.dross.world.PortalSiteGameTest;
import java.util.List;
import java.util.Optional;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestAssertException;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

/**
 * Headless tests for the Rotting Field's commands: {@code /dross showcase trickster_field} (the field built in front of
 * you with a showcase Trickster on its post; run again it's replaced), {@code /dross boss arena trickster} (the same
 * with a real, dormant, untagged boss) and {@code /dross goto lair trickster} (to the nearest field's doorstep).
 * Each runs as a stand-in player, so they finish in about a second (the land under the build is made on the way).
 */
@GameTestHolder(Dross.MODID)
@PrefixGameTestTemplate(false)
public final class TricksterFieldCommandsGameTest
{
    private static final String BATCH = "dross_trickster_field_commands";
    /** A spot in the Dross's sky-free ground far from everything: feet at this height on land the build fills with dirt. */
    private static final Vec3 SPOT = new Vec3(40_500.5D, 120.0D, -40_500.5D);

    private TricksterFieldCommandsGameTest() {}

    @GameTest(templateNamespace = Dross.MODID, template = PortalSiteGameTest.EMPTY, batch = BATCH, timeoutTicks = 12_000)
    public static void showcaseAndArena(GameTestHelper helper)
    {
        ServerLevel dross = helper.getLevel().getServer().getLevel(ModDimensions.DROSS_LEVEL);
        if (dross == null)
        {
            throw new GameTestAssertException("there's no Dross level");
        }
        GotoBiomeGameTest.Chat chat = new GotoBiomeGameTest.Chat();
        ServerPlayer player = GotoBiomeGameTest.joinPlayer(dross, "field-cmd-player", SPOT);
        try
        {
            // the showcase
            int result = GotoBiomeGameTest.run(chat, player, "dross showcase trickster_field");
            chat.expectLast(TricksterFieldCommands.SHOWCASE_SUCCESS, "showcase");
            if (result != 1)
            {
                throw new GameTestAssertException("/dross showcase trickster_field returned " + result);
            }
            BlockPos post = standingPost(dross, player);
            List<Trickster> shown = near(dross, post);
            if (shown.size() != 1 || !shown.get(0).isShowcase())
            {
                throw new GameTestAssertException("the showcase should hold exactly one showcase Trickster, but " + shown.size() + " are about");
            }
            // run again: replaced, not doubled
            GotoBiomeGameTest.run(chat, player, "dross showcase trickster_field");
            post = standingPost(dross, player);
            shown = near(dross, post);
            if (shown.size() != 1 || !shown.get(0).isShowcase())
            {
                throw new GameTestAssertException("run again, the showcase should still hold exactly one showcase Trickster, but " + shown.size() + " are about");
            }
            // the arena
            chat.lines.clear();
            int arena = GotoBiomeGameTest.run(chat, player, "dross boss arena trickster");
            if (dross.getDifficulty() == net.minecraft.world.Difficulty.PEACEFUL)
            {
                chat.expectLast(TricksterFieldCommands.ARENA_PEACEFUL, "arena on Peaceful");
            }
            else
            {
                chat.expectLast(TricksterFieldCommands.ARENA_SUCCESS, "arena");
                if (arena != 1)
                {
                    throw new GameTestAssertException("/dross boss arena trickster returned " + arena);
                }
                post = standingPost(dross, player);
                shown = near(dross, post);
                if (shown.size() != 1 || shown.get(0).isShowcase())
                {
                    throw new GameTestAssertException("the arena should hold exactly one real Trickster, but " + shown.size() + " are about"
                            + (shown.isEmpty() ? "" : " (showcase: " + shown.get(0).isShowcase() + ")"));
                }
                if (shown.get(0).phase() != Trickster.Phase.DORMANT)
                {
                    throw new GameTestAssertException("the arena's boss should be dormant, but he's " + shown.get(0).phase());
                }
            }
            near(dross, post).forEach(Trickster::discard);
        }
        finally
        {
            GotoBiomeGameTest.logOut(player);
        }
        helper.succeed();
    }

    @GameTest(templateNamespace = Dross.MODID, template = PortalSiteGameTest.EMPTY, batch = BATCH, timeoutTicks = 4_000_000)
    public static void gotoLairTrickster(GameTestHelper helper)
    {
        ServerLevel dross = helper.getLevel().getServer().getLevel(ModDimensions.DROSS_LEVEL);
        if (dross == null)
        {
            throw new GameTestAssertException("there's no Dross level");
        }
        Optional<TricksterFieldSite> found = TricksterFields.nearest(dross, DrossHub.CENTER);
        if (found.isEmpty())
        {
            throw new GameTestAssertException("no Rotting Field in this world");
        }
        TricksterFieldSite field = found.get();
        GotoBiomeGameTest.Chat chat = new GotoBiomeGameTest.Chat();
        ServerPlayer player = GotoBiomeGameTest.joinPlayer(dross, "field-goto-player", new Vec3(DrossHub.CENTER.getX() + 0.5D, 200.0D, DrossHub.CENTER.getZ() + 0.5D));
        try
        {
            int result = GotoBiomeGameTest.run(chat, player, "dross goto lair trickster");
            String key = chat.lastKey();
            if (result != 1 || key == null || !key.startsWith("commands.dross.goto.lair.trickster."))
            {
                throw new GameTestAssertException("/dross goto lair trickster returned " + result + " (" + chat + ")");
            }
            if (player.serverLevel() != dross)
            {
                throw new GameTestAssertException("he didn't stay in the Dross");
            }
            BlockPos door = field.doorstep();
            double away = Math.hypot(player.getX() - (door.getX() + 0.5D), player.getZ() - (door.getZ() + 0.5D));
            if (away > TricksterFieldCommands.FALLBACK_RADIUS + 2)
            {
                throw new GameTestAssertException("he landed " + Math.round(away) + " blocks from the doorstep at " + door.toShortString());
            }
        }
        finally
        {
            GotoBiomeGameTest.logOut(player);
            TricksterFields.clearForTests(dross, field);
        }
        helper.succeed();
    }

    /** The post's base: the field in front of the player was built with its way in facing back at him; the post stands 28 blocks into it. */
    private static BlockPos standingPost(ServerLevel dross, ServerPlayer player)
    {
        Vec3 look = player.getLookAngle();
        net.minecraft.core.Direction forward = net.minecraft.core.Direction.fromYRot(player.getYRot());
        BlockPos middle = player.blockPosition().relative(forward, 34);
        for (int y = middle.getY() + 6; y > dross.getMinBuildHeight(); y--)
        {
            BlockPos at = new BlockPos(middle.getX(), y, middle.getZ());
            if (dross.getBlockState(at).is(Blocks.STRIPPED_DARK_OAK_LOG))
            {
                return at;
            }
        }
        throw new GameTestAssertException("no post stands " + 34 + " blocks in front of the player (looking " + look + ", " + TricksterFieldDesigns.WIDTH + " wide)");
    }

    private static List<Trickster> near(ServerLevel dross, BlockPos post)
    {
        return dross.getEntitiesOfClass(Trickster.class, new net.minecraft.world.phys.AABB(post).inflate(40.0D), Trickster::isAlive);
    }
}
