package com.reg21meme.dross.portal;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.portal.client.ArrivalClient;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.neoforge.network.handling.IPayloadContext;

/**
 * Server to client: this player has just come through the portal into the Dross. Their game plays the arrival (the
 * title and the four notes) itself, once its "Loading terrain" screen is gone, and answers with
 * {@link ArrivalDoneMessage} when the last note has rung out ({@link DrossArrival}). Registered in the quest area's
 * QuestNetwork, as {@code dross:arrival}.
 */
public record ArrivalMessage() implements CustomPacketPayload
{
    public static final ArrivalMessage INSTANCE = new ArrivalMessage();
    public static final CustomPacketPayload.Type<ArrivalMessage> TYPE =
            new CustomPacketPayload.Type<>(ResourceLocation.fromNamespaceAndPath(Dross.MODID, "arrival"));
    public static final StreamCodec<ByteBuf, ArrivalMessage> STREAM_CODEC = StreamCodec.unit(INSTANCE);

    @Override
    public CustomPacketPayload.Type<ArrivalMessage> type()
    {
        return TYPE;
    }

    /** On the client's main thread. The client class is only touched on a client (never loaded on a server). */
    public void handle(IPayloadContext context)
    {
        if (FMLEnvironment.dist.isClient())
        {
            ArrivalClient.start();
        }
    }
}
