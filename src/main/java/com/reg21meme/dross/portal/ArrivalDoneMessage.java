package com.reg21meme.dross.portal;

import com.reg21meme.dross.Dross;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.network.handling.IPayloadContext;

/**
 * Client to server: the arrival's last note has rung out on this player's screen ({@link ArrivalMessage}), so "Enter
 * the Dross" and the Guide Book can come now ({@link DrossArrival#finishedOnClient}). Registered in the quest area's
 * QuestNetwork, as {@code dross:arrival_done}.
 */
public record ArrivalDoneMessage() implements CustomPacketPayload
{
    public static final ArrivalDoneMessage INSTANCE = new ArrivalDoneMessage();
    public static final CustomPacketPayload.Type<ArrivalDoneMessage> TYPE =
            new CustomPacketPayload.Type<>(ResourceLocation.fromNamespaceAndPath(Dross.MODID, "arrival_done"));
    public static final StreamCodec<ByteBuf, ArrivalDoneMessage> STREAM_CODEC = StreamCodec.unit(INSTANCE);

    @Override
    public CustomPacketPayload.Type<ArrivalDoneMessage> type()
    {
        return TYPE;
    }

    /** On the server's main thread. */
    public void handle(IPayloadContext context)
    {
        if (context.player() instanceof ServerPlayer player)
        {
            DrossArrival.finishedOnClient(player);
        }
    }
}
