package com.reg21meme.dross.portal;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.DrossColors;
import com.reg21meme.dross.dimension.ModDimensions;
import com.reg21meme.dross.quest.DrossAdvancements;
import com.reg21meme.dross.quest.QuestProgress;
import com.reg21meme.dross.quest.oracle.QuestNetwork;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.TextColor;
import net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.server.ServerLifecycleHooks;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * What happens each time a player arrives in the Dross through the portal, in order:
 * <ol>
 *   <li>"The Dross" fades in as a big on-screen title (like the /title command), together with
 *       four falling piano notes ("dun, dun, DUN, dunnn") that only the arriving player hears.</li>
 *   <li>Once the last note has rung out, the "Enter the Dross" advancement is granted
 *       (only does anything the first time), so its fanfare doesn't clash with the notes.
 *       On the player's first arrival, they also get the Dross Guide Book (both through the quest area's API).
 *       If the player leaves the Dross before then, both happen on their next arrival.</li>
 * </ol>
 * The title text comes from the lang key {@code dimension.dross.dross}; its color is {@link DrossColors#ARRIVAL_TITLE}.
 *
 * <p>A player whose game has the mod plays the title and the notes itself, once its "Loading terrain" screen is gone
 * ({@link ArrivalMessage}, portal/client/ArrivalClient), and says when they're over ({@link ArrivalDoneMessage}); then
 * the advancement and the book come. (December 27, 2026: played on the server's clock, a busy arrival had them all
 * come while "Loading terrain" was still up, unheard.) If that answer never comes, they come after
 * {@link #CLIENT_WAIT_TICKS} anyway. Any other player (a test's stand-in) gets it all on the server's clock, as
 * before.</p>
 */
@EventBusSubscriber(modid = Dross.MODID)
public final class DrossArrival
{
    // All times are in ticks after arriving (20 ticks = 1 second).
    /** Wait 1 second first, so the title isn't hidden behind the "Loading terrain" screen. */
    public static final int TITLE_TICK = 20;
    /**
     * When each note plays ("dun, dun, DUN, dunnn"). The first one starts with the title fading in.
     * The first three are 0.4 s apart; the last waits a little longer (0.5 s) for emphasis.
     */
    public static final int[] NOTE_TICKS = {TITLE_TICK, TITLE_TICK + 8, TITLE_TICK + 16, TITLE_TICK + 26};
    /**
     * Note pitches, each lower than the last: E, D, C#, then a drop to low F#.
     * Same pitch scale as a note block: 2^((clicks - 12) / 12), so 0.5 is the lowest note block note.
     */
    public static final float[] NOTE_PITCHES = {0.891F, 0.794F, 0.749F, 0.5F};
    /** Getting louder; the last note is at full volume (1.0 is the loudest Minecraft plays a sound). */
    public static final float[] NOTE_VOLUMES = {0.6F, 0.6F, 0.8F, 1.0F};
    /** Grant the advancement 2 seconds after the last note, once it has rung out. */
    public static final int ADVANCEMENT_TICK = NOTE_TICKS[NOTE_TICKS.length - 1] + 40;
    /** A player whose game plays the arrival itself gets the advancement and the book after this long at the latest. */
    private static final int CLIENT_WAIT_TICKS = 20 * 60;

    // Same timings as the /title command's defaults: 0.5 s fade in, 3.5 s on screen, 1 s fade out.
    public static final int FADE_IN = 10;
    public static final int STAY = 70;
    public static final int FADE_OUT = 20;

    /** Players in the middle of their arrival sequence, and how many ticks since they arrived. */
    private static final Map<UUID, Integer> ARRIVING = new HashMap<>();
    /** Those of them whose own game plays the title and the notes. */
    private static final Set<UUID> ON_CLIENT = new HashSet<>();

    private DrossArrival() {}

    /** Called right after a player has gone through the portal into the Dross. */
    static void start(ServerPlayer player)
    {
        ARRIVING.put(player.getUUID(), 0);
        if (player.connection != null && player.connection.hasChannel(ArrivalMessage.TYPE))
        {
            ON_CLIENT.add(player.getUUID());
            QuestNetwork.sendTo(player, ArrivalMessage.INSTANCE);
        }
        else
        {
            ON_CLIENT.remove(player.getUUID());
        }
    }

    /** This player's game has played the title and the notes: the advancement and the book now. */
    static void finishedOnClient(ServerPlayer player)
    {
        UUID id = player.getUUID();
        if (ARRIVING.containsKey(id) && ON_CLIENT.contains(id) && player.level().dimension() == ModDimensions.DROSS_LEVEL)
        {
            ARRIVING.remove(id);
            ON_CLIENT.remove(id);
            onSequenceFinished(player.server, player);
        }
    }

    /** The big "The Dross" title, in the arrival's colour. */
    public static Component title()
    {
        return Component.translatable("dimension.dross.dross")
                .withStyle(style -> style.withColor(TextColor.fromRgb(DrossColors.ARRIVAL_TITLE)));
    }

    @SubscribeEvent
    public static void onServerTick(ServerTickEvent.Post event)
    {
        if (ARRIVING.isEmpty())
        {
            return;
        }
        MinecraftServer server = ServerLifecycleHooks.getCurrentServer();
        Iterator<Map.Entry<UUID, Integer>> it = ARRIVING.entrySet().iterator();
        while (it.hasNext())
        {
            Map.Entry<UUID, Integer> entry = it.next();
            ServerPlayer player = server == null ? null : server.getPlayerList().getPlayer(entry.getKey());
            // Stop if they logged out or already left the Dross.
            if (player == null || player.level().dimension() != ModDimensions.DROSS_LEVEL)
            {
                ON_CLIENT.remove(entry.getKey());
                it.remove();
                continue;
            }
            int tick = entry.getValue() + 1;
            entry.setValue(tick);
            if (ON_CLIENT.contains(entry.getKey()))
            {
                // Their game plays it and says when it's over (finishedOnClient); this is only the fallback.
                if (tick >= CLIENT_WAIT_TICKS)
                {
                    ON_CLIENT.remove(entry.getKey());
                    onSequenceFinished(server, player);
                    it.remove();
                }
                continue;
            }

            if (tick == TITLE_TICK)
            {
                showTitle(player);
            }
            for (int i = 0; i < NOTE_TICKS.length; i++)
            {
                if (tick == NOTE_TICKS[i])
                {
                    // playNotifySound only sends the sound to this one player.
                    player.playNotifySound(SoundEvents.NOTE_BLOCK_HARP.value(), SoundSource.MASTER, NOTE_VOLUMES[i], NOTE_PITCHES[i]);
                }
            }
            if (tick >= ADVANCEMENT_TICK)
            {
                onSequenceFinished(server, player);
                it.remove();
            }
        }
    }

    private static void showTitle(ServerPlayer player)
    {
        player.connection.send(new ClientboundSetTitlesAnimationPacket(FADE_IN, STAY, FADE_OUT));
        // Clear any leftover subtitle from an earlier /title command.
        player.connection.send(new ClientboundSetSubtitleTextPacket(Component.empty()));
        player.connection.send(new ClientboundSetTitleTextPacket(title()));
    }

    /**
     * QUEST HOOK POINT: runs once the title and the four notes are over (2 seconds after the last note),
     * while the player is still in the Dross. This is where the quest area's API gets called.
     */
    private static void onSequenceFinished(MinecraftServer server, ServerPlayer player)
    {
        // "Enter the Dross" (does nothing if the player already has it).
        DrossAdvancements.grant(player, DrossAdvancements.ENTERED_THE_DROSS);
        // The Dross Guide Book, on the player's first arrival only (the quest area keeps the flag;
        // a full inventory drops it at their feet).
        QuestProgress.giveGuideBookOnFirstArrival(player); // returns true if given now
    }
}
