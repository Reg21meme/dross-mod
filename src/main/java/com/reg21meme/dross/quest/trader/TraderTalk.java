package com.reg21meme.dross.quest.trader;

import com.reg21meme.dross.quest.talk.Talk;
import com.reg21meme.dross.quest.talk.TalkPage;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

/**
 * The Dross Trader's talk-screen page (quest/talk/Talk), asked for by the villager area after each of his lines:
 * <ul>
 *   <li>more of his quest to come ({@link TraderDialogue#next}): "Continue" and "Goodbye."; when he's asked if you'll
 *       help, "Yes, of course." in its place;</li>
 *   <li>else two questions (answered by his story's lines), "Let's trade." if his shop has something for you, and
 *       "Goodbye.".</li>
 * </ul>
 * Behind the Quests tab, "Knightfall" and the ruins cleared, until he's made you a Portal Orb.
 */
public final class TraderTalk
{
    private TraderTalk() {}

    /**
     * His page for this player.
     *
     * @param entityId the trader
     * @param name     his name
     * @param line     what he just said
     * @param shop     true if "Let's trade." should be offered (his shop is open to them and has something)
     */
    public static TalkPage page(ServerPlayer player, int entityId, Component name, Component line, boolean shop)
    {
        List<TalkPage.Reply> replies = new ArrayList<>();
        switch (TraderDialogue.next(player))
        {
            case CONTINUE -> replies.add(Talk.next());
            case ANSWER -> replies.add(Talk.next(Component.translatable("dross.trader.answer")));
            case NONE ->
            {
                replies.add(Talk.topic("dross.talk.trader.dross", "dross.trader.offer.2"));
                replies.add(Talk.topic("dross.talk.trader.knights", "dross.trader.offer.3"));
                if (shop)
                {
                    replies.add(Talk.trade());
                }
            }
        }
        replies.add(Talk.bye());
        return new TalkPage(entityId, name, Component.translatable("dross.talk.title.trader"), line, replies, quest(player));
    }

    /** His quest for this player as the Quests tab shows it (empty once he's made them an orb). */
    public static Optional<TalkPage.Quest> quest(ServerPlayer player)
    {
        TraderRecord record = TraderProgress.record(player);
        Component name = Component.translatable("advancements.dross.knightfall.title");
        Component text = Component.translatable("advancements.dross.knightfall.description");
        int need = TraderProgress.ruinsNeeded(record);
        int done = Math.min(record.ruins(), need);
        return switch (record.state())
        {
            case OFFER -> Optional.of(new TalkPage.Quest(name, text, Component.translatable("dross.talk.quest.new"), 0, 0));
            case RUINS -> Optional.of(new TalkPage.Quest(name, text, Component.translatable("dross.talk.quest.progress", done, need), done, need));
            case READY -> Optional.of(new TalkPage.Quest(name, text, Component.translatable("dross.talk.quest.done"), need, need));
            case ORB_GIVEN -> Optional.empty();
        };
    }
}
