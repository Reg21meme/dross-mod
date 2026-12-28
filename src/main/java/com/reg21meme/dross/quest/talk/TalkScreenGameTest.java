package com.reg21meme.dross.quest.talk;

import com.mojang.authlib.GameProfile;
import com.reg21meme.dross.Dross;
import com.reg21meme.dross.quest.oracle.OracleDialogue;
import com.reg21meme.dross.quest.oracle.OracleProgress;
import com.reg21meme.dross.quest.oracle.OracleQuests;
import com.reg21meme.dross.quest.oracle.OracleTalk;
import com.reg21meme.dross.quest.trader.TraderDialogue;
import com.reg21meme.dross.quest.trader.TraderProgress;
import com.reg21meme.dross.quest.trader.TraderTalk;
import com.reg21meme.dross.world.PortalSiteGameTest;
import io.netty.buffer.Unpooled;
import io.netty.channel.embedded.EmbeddedChannel;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestAssertException;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.Connection;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

/**
 * Headless checks of the talk screen's server side ({@link Talk}; the screen itself is drawn only in a real game):
 * <ul>
 *   <li>{@link #talkPagesCrossTheWire}: a page with every part (replies of each kind, a quest with a bar) is read back
 *       exactly as it was written.</li>
 *   <li>{@link #npcsBuildTheirPages}: a stand-in player (no mod channels) is told in chat, never sent the screen; the
 *       Blind Oracle offers "Continue" while his quest has more to say, only "Goodbye." while he casts his spell, and his
 *       two questions once he's only reminding (with the quest's kills behind the Quests tab); the Ragged Seeker has his
 *       two questions and no quests; the Dross Trader has "Continue" through his offer, "Yes, of course." for his
 *       question (said through the speaker, so the screen can keep it out of chat), and his questions and "Let's
 *       trade." once he's made an orb.</li>
 * </ul>
 */
@GameTestHolder(Dross.MODID)
@PrefixGameTestTemplate(false)
public final class TalkScreenGameTest
{
    private static final String BATCH = "dross_talk_screen";

    private TalkScreenGameTest() {}

    @GameTest(templateNamespace = Dross.MODID, template = PortalSiteGameTest.EMPTY, batch = BATCH)
    public static void talkPagesCrossTheWire(GameTestHelper helper)
    {
        TalkPage page = new TalkPage(1234, Component.literal("Blind Oracle"), Component.translatable("dross.talk.title.oracle"),
                Component.translatable("dross.oracle.giant_slayer.remind", 1, 3),
                List.of(Talk.next(), Talk.topic("dross.talk.oracle.see", "dross.survivor.mentor.line.2"), Talk.trade(), Talk.bye()),
                Optional.of(new TalkPage.Quest(Component.translatable("dross.oracle.giant_slayer.name"),
                        Component.literal("Bring down three."), Component.translatable("dross.talk.quest.progress", 1, 3), 1, 3)));
        RegistryFriendlyByteBuf buf = new RegistryFriendlyByteBuf(Unpooled.buffer(), helper.getLevel().registryAccess());
        TalkPageMessage.STREAM_CODEC.encode(buf, new TalkPageMessage(page));
        TalkPage back = TalkPageMessage.STREAM_CODEC.decode(buf).page();
        if (!back.equals(page) || buf.readableBytes() != 0)
        {
            throw new GameTestAssertException("a talk page came back changed: wrote " + page + ", read " + back
                    + " (" + buf.readableBytes() + " bytes left over)");
        }
        TalkReplyMessage reply = new TalkReplyMessage(77, Talk.TRADE);
        RegistryFriendlyByteBuf replyBuf = new RegistryFriendlyByteBuf(Unpooled.buffer(), helper.getLevel().registryAccess());
        TalkReplyMessage.STREAM_CODEC.encode(replyBuf, reply);
        TalkReplyMessage replyBack = TalkReplyMessage.STREAM_CODEC.decode(replyBuf);
        if (!replyBack.equals(reply))
        {
            throw new GameTestAssertException("a talk reply came back changed: " + reply + " -> " + replyBack);
        }
        helper.succeed();
    }

    @GameTest(templateNamespace = Dross.MODID, template = PortalSiteGameTest.EMPTY, batch = BATCH)
    public static void npcsBuildTheirPages(GameTestHelper helper)
    {
        ServerPlayer player = join(helper, "talk-player", new BlockPos(1, 1, 1));
        List<String> problems = new ArrayList<>();
        try
        {
            OracleProgress.reset(player);
            TraderProgress.reset(player);
            expect(problems, !Talk.canShow(player), "a stand-in player with no mod channels shouldn't be sent the talk screen");

            // The Blind Oracle: a new player's first quest has more to say.
            Component line = Component.literal("...");
            TalkPage oracle = OracleTalk.oracle(player, 5, Component.literal("Blind Oracle"), false, line);
            expect(problems, ids(oracle).equals(List.of("SERVER:next", "CLOSE:")), "the Oracle's first page should be Continue and "
                    + "Goodbye, not " + ids(oracle));
            expect(problems, oracle.quest().isPresent() && key(oracle.quest().get().status()).equals("dross.talk.quest.new"),
                    "the Oracle's first quest should show as not started: " + oracle.quest());
            expect(problems, farewell(oracle).startsWith("dross.talk.bye.oracle."), "the Oracle's Goodbye should get one of his "
                    + "farewells, not " + farewell(oracle));

            // Closing never moves his story on: his line is remembered while their progress stands still.
            TalkMemory memory = new TalkMemory();
            String before = OracleTalk.stamp(player);
            memory.remember(player, line, before);
            expect(problems, memory.recall(player, OracleTalk.stamp(player)).isPresent(), "his last line should be shown again "
                    + "while nothing has changed");
            OracleDialogue.talk(player);
            expect(problems, !OracleTalk.stamp(player).equals(before) && memory.recall(player, OracleTalk.stamp(player)).isEmpty(),
                    "once he's said his next line the old one should be forgotten (" + before + " -> " + OracleTalk.stamp(player) + ")");
            OracleProgress.reset(player);
            TalkPage casting = OracleTalk.oracle(player, 5, Component.literal("Blind Oracle"), true, line);
            expect(problems, ids(casting).equals(List.of("CLOSE:")), "while he casts, only Goodbye, not " + ids(casting));

            // A kill quest heard to its end: only reminders now, so his questions; its kills behind the Quests tab.
            OracleProgress.setQuest(player, OracleQuests.GIANT_SLAYER);
            for (int i = 0; i < OracleQuests.GIANT_SLAYER.offerLines(); i++)
            {
                OracleDialogue.talk(player);
            }
            TalkPage reminding = OracleTalk.oracle(player, 5, Component.literal("Blind Oracle"), false, line);
            expect(problems, ids(reminding).equals(List.of("LOCAL:", "LOCAL:", "CLOSE:")), "a reminding Oracle should have two "
                    + "questions and Goodbye, not " + ids(reminding));
            expect(problems, reminding.replies().size() == 3 && key(reminding.replies().get(0).answer()).equals("dross.survivor.mentor.line.2"),
                    "his first question should be answered by his lore line 2");
            expect(problems, reminding.quest().map(q -> q.need() == 3 && q.done() == 0).orElse(false),
                    "the Forest Giants should show 0 of 3 behind the Quests tab: " + reminding.quest());

            // The Ragged Seeker: two questions, no quests.
            TalkPage seeker = OracleTalk.seeker(player, 6, Component.literal("Ragged Seeker"), line);
            expect(problems, ids(seeker).equals(List.of("LOCAL:", "LOCAL:", "CLOSE:")) && seeker.quest().isEmpty(),
                    "the Seeker should have two questions, Goodbye and no quests, not " + ids(seeker) + " " + seeker.quest());
            expect(problems, farewell(seeker).startsWith("dross.talk.bye.seeker."), "the Seeker's Goodbye: " + farewell(seeker));

            // The Dross Trader: his offer line by line, then his question.
            expect(problems, TraderDialogue.next(player) == TraderDialogue.Next.CONTINUE, "a new player's trader should have more to say");
            List<Component> said = new ArrayList<>();
            List<Component> answers = new ArrayList<>();
            TraderDialogue.Speaker speaker = new TraderDialogue.Speaker()
            {
                @Override
                public void say(Component text)
                {
                    said.add(text);
                }

                @Override
                public void conjure()
                {
                }

                @Override
                public void answer(ServerPlayer who, Component text)
                {
                    answers.add(text);
                }
            };
            TraderDialogue.talk(player, speaker);
            TalkPage challenge = TraderTalk.page(player, 7, Component.literal("Dross Trader"), line, false);
            expect(problems, said.size() == 1 && key(said.get(0)).equals("dross.trader.offer.1.no_letter")
                    && ids(challenge).equals(List.of("SERVER:next", "CLOSE:"))
                    && key(challenge.replies().get(1).label()).equals("dross.talk.trader.no"),
                    "with no letter found he should ask \"Do you want a challenge?\" with Yes and \"No, goodbye.\": " + said + " "
                            + ids(challenge));
            for (int i = 1; i < TraderProgress.OFFER_LINES; i++)
            {
                TraderDialogue.talk(player, speaker);
            }
            TalkPage asking = TraderTalk.page(player, 7, Component.literal("Dross Trader"), line, false);
            expect(problems, ids(asking).equals(List.of("SERVER:next", "CLOSE:"))
                    && key(asking.replies().get(0).label()).equals("dross.trader.answer"),
                    "after his offer the trader's page should be \"Yes, of course.\" and Goodbye, not " + ids(asking));
            TraderDialogue.talk(player, speaker);
            expect(problems, answers.size() == 1 && key(answers.get(0)).equals("dross.trader.answer"),
                    "the player's answer should go through the speaker (" + answers + ")");
            expect(problems, TraderDialogue.next(player) == TraderDialogue.Next.CONTINUE, "after agreeing, the trader has his ruin to name");
            TalkPage ruins = TraderTalk.page(player, 7, Component.literal("Dross Trader"), line, false);
            expect(problems, ruins.quest().map(q -> q.need() == TraderProgress.RUINS_NEEDED && q.done() == 0).orElse(false),
                    "Knightfall should show 0 of 3 ruins: " + ruins.quest());

            // An orb made: his questions, his shop, no quests.
            TraderProgress.complete(player);
            TalkPage after = TraderTalk.page(player, 7, Component.literal("Dross Trader"), line, true);
            expect(problems, farewell(after).startsWith("dross.talk.bye.trader."), "the trader's Goodbye: " + farewell(after));
            expect(problems, ids(after).equals(List.of("LOCAL:", "LOCAL:", "SERVER:trade", "CLOSE:")) && after.quest().isEmpty(),
                    "after the orb the trader should have two questions, Let's trade and Goodbye, and no quests: " + ids(after)
                            + " " + after.quest());
        }
        finally
        {
            OracleProgress.reset(player);
            TraderProgress.reset(player);
            if (helper.getLevel().getServer().getPlayerList().getPlayer(player.getUUID()) == player)
            {
                helper.getLevel().getServer().getPlayerList().remove(player);
            }
        }
        if (!problems.isEmpty())
        {
            throw new GameTestAssertException(String.join("; ", problems));
        }
        helper.succeed();
    }

    private static List<String> ids(TalkPage page)
    {
        return page.replies().stream().map(r -> r.kind() + ":" + r.id()).toList();
    }

    /** The farewell behind a page's "Goodbye." (its last reply). */
    private static String farewell(TalkPage page)
    {
        return key(page.replies().get(page.replies().size() - 1).answer());
    }

    private static String key(Component text)
    {
        return text.getContents() instanceof TranslatableContents translatable ? translatable.getKey() : text.getString();
    }

    private static void expect(List<String> problems, boolean ok, String problem)
    {
        if (!ok)
        {
            problems.add(problem);
        }
    }

    /** A stand-in player on the server's player list, with an in-memory channel (no mod channels negotiated). */
    private static ServerPlayer join(GameTestHelper helper, String name, BlockPos at)
    {
        ServerLevel level = helper.getLevel();
        ServerPlayer player = new ServerPlayer(level.getServer(), level, new GameProfile(UUID.randomUUID(), name),
                net.minecraft.server.level.ClientInformation.createDefault());
        Vec3 pos = helper.absoluteVec(Vec3.atBottomCenterOf(at));
        player.moveTo(pos.x, pos.y, pos.z, 0.0F, 0.0F);
        Connection connection = new Connection(PacketFlow.SERVERBOUND);
        new EmbeddedChannel(connection);
        level.getServer().getPlayerList().placeNewPlayer(connection, player,
                net.minecraft.server.network.CommonListenerCookie.createInitial(player.getGameProfile(), false));
        return player;
    }
}
