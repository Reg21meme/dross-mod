package com.reg21meme.dross.boss;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.boss.client.BossGroundsClient;
import io.netty.buffer.Unpooled;
import io.netty.handler.codec.DecoderException;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.neoforge.network.handling.IPayloadContext;

import java.util.ArrayList;
import java.util.List;

/**
 * Server to client (the quest area's channel, {@code quest.oracle.QuestNetwork}): the protected grounds near this player
 * that they may not break ({@link BossGrounds}), replacing the ones sent before. Their own game then never starts to
 * break one of those blocks ({@code boss.client.BossGroundsClient}).
 */
public record BossGroundsMessage(List<GroundsShape> shapes) implements CustomPacketPayload
{
    /** Its name on the wire, {@code dross:boss_grounds} (QuestNetwork registers it). */
    public static final CustomPacketPayload.Type<BossGroundsMessage> TYPE =
            new CustomPacketPayload.Type<>(ResourceLocation.fromNamespaceAndPath(Dross.MODID, "boss_grounds"));
    /** How it's written and read ({@link #encode}, {@link #decode}). */
    public static final StreamCodec<FriendlyByteBuf, BossGroundsMessage> STREAM_CODEC = StreamCodec.ofMember(BossGroundsMessage::encode, BossGroundsMessage::decode);

    @Override
    public CustomPacketPayload.Type<BossGroundsMessage> type()
    {
        return TYPE;
    }

    /** Never more than this many shapes in one message (a few dozen is usual). */
    public static final int MAX_SHAPES = 4096;

    public void encode(FriendlyByteBuf buf)
    {
        buf.writeVarInt(shapes.size());
        for (GroundsShape shape : shapes)
        {
            shape.write(buf);
        }
    }

    public static BossGroundsMessage decode(FriendlyByteBuf buf)
    {
        int n = buf.readVarInt();
        if (n < 0 || n > MAX_SHAPES)
        {
            throw new DecoderException("too many protected grounds' shapes: " + n);
        }
        List<GroundsShape> shapes = new ArrayList<>(n);
        for (int i = 0; i < n; i++)
        {
            shapes.add(GroundsShape.read(buf));
        }
        return new BossGroundsMessage(List.copyOf(shapes));
    }

    /** The message's bytes (the server compares them with the last ones it sent: nothing is sent when they're the same). */
    static byte[] bytes(List<GroundsShape> shapes)
    {
        FriendlyByteBuf buf = new FriendlyByteBuf(Unpooled.buffer());
        try
        {
            new BossGroundsMessage(shapes).encode(buf);
            byte[] bytes = new byte[buf.readableBytes()];
            buf.readBytes(bytes);
            return bytes;
        }
        finally
        {
            buf.release();
        }
    }

    /** On the client's main thread. The client class is only touched on a client (never loaded on a server). */
    public void handle(IPayloadContext context)
    {
        if (FMLEnvironment.dist.isClient())
        {
            BossGroundsClient.set(shapes);
        }
    }
}
