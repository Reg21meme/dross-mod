package com.reg21meme.dross.quest.talk;

import com.reg21meme.dross.quest.oracle.QuestNetwork;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;

/**
 * The talk screen, server side (the user, December 27, 2026: "no longer do I want to talk to the villagers of this mod
 * via a chat ... make it work for any NPC in the future"; their pick, design 22, tools/talk_screen/). An NPC's
 * right-click builds a {@link TalkPage} and {@link #show}s it; the player's answers come back to the NPC as
 * {@link TalkingNpc#talkReply}. What the NPC says and does on each step stays with its own dialogue (OracleDialogue,
 * SeekerDialogue, TraderDialogue): the screen only shows it.
 *
 * <p>A player whose game can't show the screen (a test's stand-in player, with no mod channels) is told in chat as
 * before ({@link #canShow}).</p>
 */
public final class Talk
{
    /** Reply: the NPC's next quest line (or your answer to its question). The same as another right-click. */
    public static final String NEXT = "next";
    /** Reply: open the NPC's shop. */
    public static final String TRADE = "trade";
    /** The screen is still open: the NPC keeps still and listens. Sent every couple of seconds. */
    public static final String LISTEN = "listen";
    /** The screen closed. */
    public static final String BYE = "bye";

    private Talk() {}

    /** True if this player's game shows the talk screen (else the NPC talks in chat, as before). */
    public static boolean canShow(ServerPlayer player)
    {
        return player.connection != null && player.connection.hasChannel(TalkPageMessage.TYPE);
    }

    /** Shows this page to the player: opens the talk screen, or types the new line on the one already open. */
    public static void show(ServerPlayer player, TalkPage page)
    {
        QuestNetwork.sendTo(player, new TalkPageMessage(page));
    }

    // ------------------------------------------------------------------ Replies

    /** "Continue" (the NPC has more to say). */
    public static TalkPage.Reply next()
    {
        return next(Component.translatable("dross.talk.continue"));
    }

    /** A reply that asks the NPC for its next line, labelled as you like ("Yes, of course."). */
    public static TalkPage.Reply next(Component label)
    {
        return new TalkPage.Reply(TalkPage.Kind.SERVER, NEXT, label, Component.empty());
    }

    /** "Let's trade." (opens the NPC's shop). */
    public static TalkPage.Reply trade()
    {
        return new TalkPage.Reply(TalkPage.Kind.SERVER, TRADE, Component.translatable("dross.talk.trade"), Component.empty());
    }

    /** A question with its answer, both lang keys: answered on the spot, nothing changes. */
    public static TalkPage.Reply topic(String labelKey, String answerKey)
    {
        return new TalkPage.Reply(TalkPage.Kind.LOCAL, "", Component.translatable(labelKey), Component.translatable(answerKey));
    }

    /** "Goodbye." (closes the screen). */
    public static TalkPage.Reply bye()
    {
        return new TalkPage.Reply(TalkPage.Kind.CLOSE, "", Component.translatable("dross.talk.goodbye"), Component.empty());
    }

    /**
     * "Goodbye.", and the NPC answers with one of its farewells ({@code dross.talk.bye.<npc>.1} to {@code .<count>}, one
     * at random) before the screen closes. Nothing else changes: its story waits where it was.
     */
    public static TalkPage.Reply bye(String npc, int count, net.minecraft.util.RandomSource random)
    {
        return bye("dross.talk.goodbye", npc, count, random);
    }

    /** The same, labelled as you like ("No, goodbye."). */
    public static TalkPage.Reply bye(String labelKey, String npc, int count, net.minecraft.util.RandomSource random)
    {
        Component farewell = Component.translatable("dross.talk.bye." + npc + "." + (1 + random.nextInt(Math.max(1, count))));
        return new TalkPage.Reply(TalkPage.Kind.CLOSE, "", Component.translatable(labelKey), farewell);
    }
}
