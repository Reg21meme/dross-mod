package com.reg21meme.dross.boss;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.boss.golem.CinderColossus;
import com.reg21meme.dross.boss.golem.ColossusGameTest;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestAssertException;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.gametest.GameTestHolder;

import java.util.List;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

/**
 * Headless check of {@link BossHealthTags}: off for a new player, on and off by its switch, kept on the player; a fighting
 * Colossus shows a tag with its own health.
 */
@GameTestHolder(Dross.MODID)
@PrefixGameTestTemplate(false)
public final class BossHealthTagsGameTest
{
    private static final BlockPos MIDDLE = ColossusGameTest.MIDDLE;

    private BossHealthTagsGameTest() {}

    @GameTest(templateNamespace = Dross.MODID, template = ColossusGameTest.ARENA, batch = "dross_health_tags", timeoutTicks = ColossusGameTest.ARENA_WAIT_TICKS + 200)
    public static void healthTagsSwitch(GameTestHelper helper)
    {
        if (ColossusGameTest.waitForArena(helper, BossHealthTagsGameTest::healthTagsSwitch))
        {
            return;
        }
        ServerLevel level = helper.getLevel();
        CinderColossus golem = CinderColossus.spawnBoss(level, helper.absoluteVec(Vec3.atBottomCenterOf(MIDDLE)), 0.0F);
        if (golem == null)
        {
            throw new GameTestAssertException("the Colossus couldn't be spawned");
        }
        ServerPlayer player = ColossusGameTest.joinPlayer(helper, "tags-player", MIDDLE.offset(8, 0, 0), 0.0F);
        String problem = null;
        try
        {
            if (BossHealthTags.isOn(player))
            {
                problem = "health tags should be off to start with";
            }
            BossHealthTags.setOn(player, true);
            if (problem == null && !BossHealthTags.isOn(player))
            {
                problem = "turned on, health tags should be on";
            }
            golem.setHealth(golem.getMaxHealth() - 20.0F);
            if (problem == null && (!golem.showsHealthTag() || Math.abs(golem.tagHealth() - golem.getHealth()) > 0.01F
                    || Math.abs(golem.tagMaxHealth() - golem.getMaxHealth()) > 0.01F))
            {
                problem = "a fighting Colossus should show its own health (" + golem.tagHealth() + " / " + golem.tagMaxHealth()
                        + ", its health " + golem.getHealth() + " / " + golem.getMaxHealth() + ")";
            }
            BossHealthTags.setOn(player, false);
            if (problem == null && BossHealthTags.isOn(player))
            {
                problem = "turned off, health tags should be off";
            }
        }
        finally
        {
            ColossusGameTest.leaveAll(List.of(player));
            golem.discard();
        }
        if (problem != null)
        {
            throw new GameTestAssertException(problem);
        }
        helper.succeed();
    }
}
