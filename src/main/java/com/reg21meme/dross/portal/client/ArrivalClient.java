package com.reg21meme.dross.portal.client;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.dimension.ModDimensions;
import com.reg21meme.dross.portal.ArrivalDoneMessage;
import com.reg21meme.dross.portal.DrossArrival;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.ReceivingLevelScreen;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;

/**
 * CLIENT ONLY. The arrival in the Dross ({@link DrossArrival}), played by the player's own game: it waits for the
 * "Loading terrain" screen to go (the world in view), then shows the title and plays the four notes, not tied to any
 * place in the world, so they're always heard. Once the last note has rung out it tells the server
 * ({@link ArrivalDoneMessage}), which then grants "Enter the Dross".
 *
 * <p>(December 27, 2026, the user: "the notes when you enter the Dross seem not to work". The server used to play
 * them on its own clock, a second after the teleport: on a busy arrival, the hub's land still being made, the server
 * caught up on the lost time in a rush and the notes and the title came while "Loading terrain" was still up.)</p>
 */
@EventBusSubscriber(modid = Dross.MODID, value = Dist.CLIENT)
public final class ArrivalClient
{
    /** Ticks the world must have been in view before the title comes (20 ticks = 1 second). */
    private static final int SETTLE_TICKS = 10;

    /** Waiting for the world to come into view. */
    private static boolean waiting;
    /** Ticks it has been in view. */
    private static int settled;
    /** Ticks since the title came; -1 when nothing is playing. */
    private static int tick = -1;

    private ArrivalClient() {}

    /** The server says this player has just arrived (its {@code ArrivalMessage}). */
    public static void start()
    {
        waiting = true;
        settled = 0;
        tick = -1;
    }

    @SubscribeEvent
    public static void onClientTick(ClientTickEvent.Post event)
    {
        if (!waiting && tick < 0)
        {
            return;
        }
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.player == null || minecraft.level == null || minecraft.level.dimension() != ModDimensions.DROSS_LEVEL)
        {
            // Gone (left the Dross, or the world closed): the server will try again on their next arrival.
            waiting = false;
            tick = -1;
            return;
        }
        if (minecraft.isPaused())
        {
            return;
        }
        if (waiting)
        {
            if (minecraft.screen instanceof ReceivingLevelScreen)
            {
                settled = 0;
                return;
            }
            if (++settled < SETTLE_TICKS)
            {
                return;
            }
            waiting = false;
            tick = 0;
        }
        if (tick == 0)
        {
            minecraft.gui.setTimes(DrossArrival.FADE_IN, DrossArrival.STAY, DrossArrival.FADE_OUT);
            minecraft.gui.setSubtitle(Component.empty());
            minecraft.gui.setTitle(DrossArrival.title());
        }
        for (int i = 0; i < DrossArrival.NOTE_TICKS.length; i++)
        {
            if (tick == DrossArrival.NOTE_TICKS[i] - DrossArrival.TITLE_TICK)
            {
                minecraft.getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.NOTE_BLOCK_HARP.value(),
                        DrossArrival.NOTE_PITCHES[i], DrossArrival.NOTE_VOLUMES[i]));
            }
        }
        if (tick >= DrossArrival.ADVANCEMENT_TICK - DrossArrival.TITLE_TICK)
        {
            tick = -1;
            if (minecraft.getConnection() != null)
            {
                PacketDistributor.sendToServer(ArrivalDoneMessage.INSTANCE);
            }
            return;
        }
        tick++;
    }
}
