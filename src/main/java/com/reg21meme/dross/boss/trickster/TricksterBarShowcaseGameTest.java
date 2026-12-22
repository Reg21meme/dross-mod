package com.reg21meme.dross.boss.trickster;

import com.reg21meme.dross.boss.client.TricksterBarArt;
import com.reg21meme.dross.boss.golem.ColossusGameTest;
import java.io.IOException;
import java.io.InputStream;
import java.util.List;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestAssertException;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

/**
 * Headless checks of the Lord of the Flock's boss bar ({@code /dross showcase bossbars trickster}): his three stages'
 * looks (the user's picks) are there, each fill exactly the 182 pixels of Minecraft's bar, their name above it, their
 * texture in the mod; the showcase shows a player the three bars, named by the fight's keys, and replaces them when shown
 * again. (The fight's bar following his stage is checked in {@code TricksterFightGameTest.stageLinesBringTheField}.)
 */
@GameTestHolder(TricksterFightGameTest.NAMESPACE)
@PrefixGameTestTemplate(false)
public final class TricksterBarShowcaseGameTest
{
    private TricksterBarShowcaseGameTest() {}

    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = TricksterFightGameTest.FIELD, batch = "dross_trickster_bars",
            timeoutTicks = ColossusGameTest.ARENA_WAIT_TICKS + 200)
    public static void tricksterBarShowcase(GameTestHelper helper)
    {
        if (ColossusGameTest.waitForArena(helper, TricksterBarShowcaseGameTest::tricksterBarShowcase,
                TricksterFightGameTest.FIELD_SIZE, TricksterFightGameTest.FIELD_SIZE))
        {
            return;
        }
        for (int stage : TricksterBarShowcase.STAGES)
        {
            String key = TricksterTuning.barKey(stage).substring(TricksterTuning.BAR_KEY_PREFIX.length());
            TricksterBarArt.Look look = TricksterBarArt.look(key);
            if (look == null || look.fillWidth() != 182 || look.nameY() > -9 || look.height() < 19)
            {
                throw new GameTestAssertException("the Lord of the Flock's stage " + stage + " bar is missing or the wrong "
                        + "size: " + look);
            }
        }
        String path = "/assets/" + TricksterBarArt.TEXTURE.getNamespace() + "/" + TricksterBarArt.TEXTURE.getPath();
        try (InputStream in = TricksterBarShowcaseGameTest.class.getResourceAsStream(path))
        {
            if (in == null)
            {
                throw new GameTestAssertException("the Lord of the Flock's bar texture " + path + " isn't in the mod");
            }
        }
        catch (IOException e)
        {
            throw new GameTestAssertException("couldn't read " + path + ": " + e);
        }
        ServerPlayer player = ColossusGameTest.joinPlayer(helper, "trickster_bar_watcher",
                new net.minecraft.core.BlockPos(TricksterFightGameTest.FIELD_SIZE / 2, ColossusGameTest.FLOOR_Y + 1,
                        TricksterFightGameTest.FIELD_SIZE / 2), 0.0F);
        try
        {
            var source = player.createCommandSourceStack().withSuppressedOutput();
            check(TricksterBarShowcase.show(source), player);
            List<ServerBossEvent> first = TricksterBarShowcase.shownTo(player);
            check(TricksterBarShowcase.show(source), player);
            if (first.stream().anyMatch(old -> old.getPlayers().contains(player)))
            {
                throw new GameTestAssertException("showing the bars again should take the old ones away");
            }
        }
        finally
        {
            TricksterBarShowcase.shownTo(player).forEach(ServerBossEvent::removeAllPlayers);
            ColossusGameTest.leaveAll(List.of(player));
        }
        helper.succeed();
    }

    private static void check(int result, ServerPlayer player)
    {
        List<ServerBossEvent> bars = TricksterBarShowcase.shownTo(player);
        List<Integer> stages = TricksterBarShowcase.STAGES;
        if (result != 1 || bars.size() != stages.size())
        {
            throw new GameTestAssertException("the showcase should show " + stages.size() + " bars, but shows " + bars.size());
        }
        for (int i = 0; i < stages.size(); i++)
        {
            ServerBossEvent bar = bars.get(i);
            if (!(bar.getName().getContents() instanceof TranslatableContents contents)
                    || !contents.getKey().equals(TricksterTuning.barKey(stages.get(i))) || !bar.getPlayers().contains(player))
            {
                throw new GameTestAssertException("bar " + (i + 1) + " should be stage " + stages.get(i)
                        + "'s bar, shown to the player");
            }
        }
    }
}
