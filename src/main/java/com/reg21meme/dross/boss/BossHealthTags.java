package com.reg21meme.dross.boss;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.quest.oracle.QuestNetwork;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

import java.util.ArrayList;
import java.util.List;

/**
 * Health tags (the user, December 19, 2026): {@code /dross health_tags on|off} shows that player alone, over the head of
 * every Dross boss near them, its health as numbers ("❤ 312 / 375"). Off by default; anyone may turn it on for
 * themselves (it shows nothing the boss bar doesn't). Saved on the player (kept through death). The server sends each
 * player who has it on the bosses near them every {@link #SEND_EVERY} ticks ({@link BossHealthTagsMessage}); their game
 * draws them ({@code boss.client.BossHealthTagsClient}). Which bosses: {@link DrossBoss}, its {@code showsHealthTag}
 * (never a showcase one; the Wild Hunt's shared bar over the moose; none over the Lord of the Flock while his clones
 * are out).
 */
@Mod.EventBusSubscriber(modid = Dross.MODID)
public final class BossHealthTags
{
    /** The bosses within this many blocks get a tag. */
    public static final double RANGE = 64.0D;
    /** How often the server sends them (the client keeps a tag a little longer than this between them). */
    public static final int SEND_EVERY = 4;
    private static final String KEY = "DrossHealthTags";

    private BossHealthTags() {}

    public static boolean isOn(Player player)
    {
        return player.getPersistentData().getCompound(net.minecraft.server.level.ServerPlayer.PERSISTED_NBT_TAG).getBoolean(KEY);
    }

    static void setOn(ServerPlayer player, boolean on)
    {
        CompoundTag persisted = player.getPersistentData().getCompound(net.minecraft.server.level.ServerPlayer.PERSISTED_NBT_TAG);
        persisted.putBoolean(KEY, on);
        player.getPersistentData().put(net.minecraft.server.level.ServerPlayer.PERSISTED_NBT_TAG, persisted);
        if (!on)
        {
            QuestNetwork.sendTo(player, new BossHealthTagsMessage(List.of()));
        }
    }

    /** {@code /dross health_tags on|off} (World site's DrossCommand). */
    public static int set(CommandSourceStack source, boolean on) throws com.mojang.brigadier.exceptions.CommandSyntaxException
    {
        ServerPlayer player = source.getPlayerOrException();
        setOn(player, on);
        source.sendSuccess(() -> Component.translatable(on ? "commands.dross.health_tags.on" : "commands.dross.health_tags.off"),
                false);
        return 1;
    }

    /** {@code /dross health_tags}: says whether they're on. */
    public static int status(CommandSourceStack source) throws com.mojang.brigadier.exceptions.CommandSyntaxException
    {
        ServerPlayer player = source.getPlayerOrException();
        source.sendSuccess(() -> Component.translatable(isOn(player) ? "commands.dross.health_tags.status_on"
                : "commands.dross.health_tags.status_off"), false);
        return isOn(player) ? 1 : 0;
    }

    @SubscribeEvent
    public static void onPlayerTick(TickEvent.PlayerTickEvent event)
    {
        if (event.phase != TickEvent.Phase.END || !(event.player instanceof ServerPlayer player)
                || player.tickCount % SEND_EVERY != 0 || !isOn(player))
        {
            return;
        }
        List<BossHealthTagsMessage.Tag> tags = new ArrayList<>();
        for (LivingEntity e : player.serverLevel().getEntitiesOfClass(LivingEntity.class,
                player.getBoundingBox().inflate(RANGE), e -> e instanceof DrossBoss))
        {
            DrossBoss boss = (DrossBoss) e;
            if (e.isAlive() && boss.showsHealthTag() && e.distanceToSqr(player) <= RANGE * RANGE
                    && tags.size() < BossHealthTagsMessage.MAX_TAGS)
            {
                tags.add(new BossHealthTagsMessage.Tag(e.getId(), Math.max(0.0F, boss.tagHealth()), boss.tagMaxHealth()));
            }
        }
        QuestNetwork.sendTo(player, new BossHealthTagsMessage(List.copyOf(tags)));
    }
}
