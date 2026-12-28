package com.reg21meme.dross.quest.talk;

import com.reg21meme.dross.Dross;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.neoforged.neoforge.network.handling.IPayloadContext;

/**
 * Client to server: the player's answer on the talk screen ({@link Talk#NEXT}, {@link Talk#TRADE}) or a word about the
 * screen itself ({@link Talk#LISTEN}: it's still open; {@link Talk#BYE}: it closed). Handed to the NPC if it's a
 * {@link TalkingNpc}, alive and near the player; anything else is ignored.
 */
public record TalkReplyMessage(int entityId, String reply) implements CustomPacketPayload
{
    /** Its name on the wire, {@code dross:talk_reply} (QuestNetwork registers it). */
    public static final CustomPacketPayload.Type<TalkReplyMessage> TYPE =
            new CustomPacketPayload.Type<>(ResourceLocation.fromNamespaceAndPath(Dross.MODID, "talk_reply"));
    /** How it's written and read. */
    public static final StreamCodec<FriendlyByteBuf, TalkReplyMessage> STREAM_CODEC = StreamCodec.of(
            (buf, message) -> {
                buf.writeVarInt(message.entityId);
                buf.writeUtf(message.reply, TalkPage.MAX_ID);
            },
            buf -> new TalkReplyMessage(buf.readVarInt(), buf.readUtf(TalkPage.MAX_ID)));

    /** How far the NPC may be from the player for an answer to count (blocks). */
    public static final double REACH = 10.0D;

    @Override
    public CustomPacketPayload.Type<TalkReplyMessage> type()
    {
        return TYPE;
    }

    /** On the server's main thread. */
    public void handle(IPayloadContext context)
    {
        if (!(context.player() instanceof ServerPlayer player) || !player.isAlive())
        {
            return;
        }
        Entity entity = player.serverLevel().getEntity(entityId);
        if (entity instanceof TalkingNpc npc && entity.isAlive() && entity.distanceToSqr(player) <= REACH * REACH)
        {
            npc.talkReply(player, reply);
        }
    }
}
