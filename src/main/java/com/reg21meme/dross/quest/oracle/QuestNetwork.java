package com.reg21meme.dross.quest.oracle;

import com.mojang.logging.LogUtils;
import com.reg21meme.dross.Dross;
import com.reg21meme.dross.boss.BossGroundsMessage;
import com.reg21meme.dross.quest.talk.TalkPageMessage;
import com.reg21meme.dross.quest.talk.TalkReplyMessage;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;
import net.neoforged.neoforge.network.registration.PayloadRegistrar;
import org.slf4j.Logger;
import net.neoforged.fml.common.EventBusSubscriber;

/**
 * The quest area's network messages (on Forge, the {@code dross:quest} channel; the mod's first). All server to client:
 * {@link OracleSyncMessage} (a player's quest markers, the Oracle's and the Dross Trader's, which locked lands are open
 * for them and which barriers they've seen fall), {@link OracleSpellMessage} (the Oracle casts his spell), {@link LandFallMessage} (a barrier falls) and the
 * boss area's {@link BossGroundsMessage} (the protected grounds near a player that they may not break) and
 * {@code BossHealthTagsMessage} (the Dross bosses' health near a player who turned on /dross health_tags). The talk
 * screen's two go both ways: {@code quest.talk.TalkPageMessage} (an NPC talks to a player) to the client and
 * {@code quest.talk.TalkReplyMessage} (the player answers) to the server. So do the portal area's arrival in the Dross,
 * {@code portal.ArrivalMessage} (to the client, which plays it) and {@code portal.ArrivalDoneMessage} (back, once over).
 * Registered when NeoForge asks for the mod's messages (this class's own mod-bus subscriber); each is named
 * {@code dross:<message>} and the version below must match on both sides.
 */
@EventBusSubscriber(modid = Dross.MODID)
public final class QuestNetwork
{
    private static final Logger LOGGER = LogUtils.getLogger();

    /** Bump when a message's layout changes: client and server must match. */
    private static final int PROTOCOL = 9;

    private static volatile boolean registered;

    private QuestNetwork() {}

    @SubscribeEvent
    public static void onRegisterPayloads(RegisterPayloadHandlersEvent event)
    {
        // Every message but the talk screen's answer goes from the server to players. All are handled on the main thread.
        PayloadRegistrar registrar = event.registrar(String.valueOf(PROTOCOL));
        registrar.playToClient(OracleSyncMessage.TYPE, OracleSyncMessage.STREAM_CODEC, OracleSyncMessage::handle);
        registrar.playToClient(OracleSpellMessage.TYPE, OracleSpellMessage.STREAM_CODEC, OracleSpellMessage::handle);
        registrar.playToClient(LandFallMessage.TYPE, LandFallMessage.STREAM_CODEC, LandFallMessage::handle);
        registrar.playToClient(BossGroundsMessage.TYPE, BossGroundsMessage.STREAM_CODEC, BossGroundsMessage::handle);
        registrar.playToClient(com.reg21meme.dross.boss.BossHealthTagsMessage.TYPE,
                com.reg21meme.dross.boss.BossHealthTagsMessage.STREAM_CODEC, com.reg21meme.dross.boss.BossHealthTagsMessage::handle);
        registrar.playToClient(TalkPageMessage.TYPE, TalkPageMessage.STREAM_CODEC, TalkPageMessage::handle);
        registrar.playToServer(TalkReplyMessage.TYPE, TalkReplyMessage.STREAM_CODEC, TalkReplyMessage::handle);
        // The portal area's arrival in the Dross: played by the player's game, which says when it's over.
        registrar.playToClient(com.reg21meme.dross.portal.ArrivalMessage.TYPE, com.reg21meme.dross.portal.ArrivalMessage.STREAM_CODEC,
                com.reg21meme.dross.portal.ArrivalMessage::handle);
        registrar.playToServer(com.reg21meme.dross.portal.ArrivalDoneMessage.TYPE, com.reg21meme.dross.portal.ArrivalDoneMessage.STREAM_CODEC,
                com.reg21meme.dross.portal.ArrivalDoneMessage::handle);
        registered = true;
    }

    /** Sends a message to every player who can see this entity (not the entity itself). */
    static void sendToTracking(Entity entity, CustomPacketPayload message)
    {
        if (!registered || entity.level().isClientSide)
        {
            return;
        }
        try
        {
            PacketDistributor.sendToPlayersTrackingEntity(entity, message);
        }
        catch (RuntimeException e)
        {
            LOGGER.warn("Couldn't send an Oracle message round {}", entity, e);
        }
    }

    /** Sends a message to every player who can see this player (not the player). */
    static void sendToTrackingPlayer(ServerPlayer player, CustomPacketPayload message)
    {
        if (!registered || player.connection == null)
        {
            return;
        }
        try
        {
            PacketDistributor.sendToPlayersTrackingEntity(player, message);
        }
        catch (RuntimeException e)
        {
            LOGGER.warn("Couldn't send an Oracle message round {}", player.getGameProfile().getName(), e);
        }
    }

    /** Sends a message to one player (nothing if they have no connection, like a test's half-made player). */
    public static void sendTo(ServerPlayer player, CustomPacketPayload message)
    {
        if (player.connection == null || !registered)
        {
            if (!registered)
            {
                LOGGER.warn("[quest markers] the quest channel's messages aren't registered: nothing sent to {}",
                        player.getGameProfile().getName());
            }
            return;
        }
        try
        {
            PacketDistributor.sendToPlayer(player, message);
        }
        catch (RuntimeException e)
        {
            LOGGER.warn("Couldn't send an Oracle message to {}", player.getGameProfile().getName(), e);
        }
    }
}
