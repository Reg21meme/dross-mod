package com.reg21meme.dross.quest.talk;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;

import java.util.HashMap;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;

/**
 * The line an NPC last said to each player on the talk screen, so that closing it (X, "Goodbye.", Esc) never moves its
 * story on (the user, December 27, 2026: "the quest skips a line every time I press X to close ... goodbye and the X
 * don't continue the story"). Opening the screen again shows that line again; only "Continue" says the next one.
 *
 * <p>Only a story's lines are kept (while there's a "Continue" to press): a reminder or an old friend's line is never
 * kept, so each right-click gives a fresh one (the user saw the trader say the same line every time).</p>
 *
 * <p>Each line is kept with a stamp of the player's progress when it was said (their quest, its state, the line it's
 * at, ...): if their progress has moved since (a kill counted, a quest handed in), the old line is forgotten and the
 * NPC talks on as usual. Kept in memory only, per NPC: after a restart the NPC simply says its next line.</p>
 */
public final class TalkMemory
{
    private record Said(Component line, String stamp) {}

    private final Map<UUID, Said> said = new HashMap<>();

    /** This line was just said to this player, whose progress is now {@code stamp}. */
    public void remember(ServerPlayer player, Component line, String stamp)
    {
        this.said.put(player.getUUID(), new Said(line, stamp));
    }

    /** Nothing kept for this player (the NPC said something that isn't part of a story). */
    public void forget(ServerPlayer player)
    {
        this.said.remove(player.getUUID());
    }

    /** The line last said to this player, if their progress is still {@code stamp}. */
    public Optional<Component> recall(ServerPlayer player, String stamp)
    {
        Said last = this.said.get(player.getUUID());
        return last != null && last.stamp().equals(stamp) ? Optional.of(last.line()) : Optional.empty();
    }
}
