package com.reg21meme.dross.quest.talk;

import net.minecraft.server.level.ServerPlayer;

/**
 * An entity that talks through the talk screen and hears the player's answers ({@link TalkReplyMessage}): the Blind
 * Oracle, the Ragged Seeker and the Dross Trader, and any NPC to come.
 */
public interface TalkingNpc
{
    /**
     * The player said this on the talk screen (or the screen told us something about itself). Server thread; the NPC is
     * alive and near the player.
     *
     * @param reply {@link Talk#NEXT}, {@link Talk#TRADE}, {@link Talk#LISTEN} or {@link Talk#BYE}; anything else should be
     *              ignored
     */
    void talkReply(ServerPlayer player, String reply);
}
