package com.reg21meme.dross.boss;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.boss.client.BossHealthTagsClient;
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
 * Server to client (the quest area's channel, {@code quest.oracle.QuestNetwork}): the Dross bosses near this player and
 * their health, for their health tags ({@link BossHealthTags}); an empty list clears them.
 */
public record BossHealthTagsMessage(List<Tag> tags) implements CustomPacketPayload
{
    /** Its name on the wire, {@code dross:boss_health_tags} (QuestNetwork registers it). */
    public static final CustomPacketPayload.Type<BossHealthTagsMessage> TYPE =
            new CustomPacketPayload.Type<>(ResourceLocation.fromNamespaceAndPath(Dross.MODID, "boss_health_tags"));
    /** How it's written and read ({@link #encode}, {@link #decode}). */
    public static final StreamCodec<FriendlyByteBuf, BossHealthTagsMessage> STREAM_CODEC = StreamCodec.ofMember(BossHealthTagsMessage::encode, BossHealthTagsMessage::decode);

    @Override
    public CustomPacketPayload.Type<BossHealthTagsMessage> type()
    {
        return TYPE;
    }

    public static final int MAX_TAGS = 64;

    public record Tag(int entityId, float health, float maxHealth) {}

    public void encode(FriendlyByteBuf buf)
    {
        buf.writeVarInt(tags.size());
        for (Tag tag : tags)
        {
            buf.writeVarInt(tag.entityId());
            buf.writeFloat(tag.health());
            buf.writeFloat(tag.maxHealth());
        }
    }

    public static BossHealthTagsMessage decode(FriendlyByteBuf buf)
    {
        int n = buf.readVarInt();
        if (n < 0 || n > MAX_TAGS)
        {
            throw new DecoderException("too many health tags: " + n);
        }
        List<Tag> tags = new ArrayList<>(n);
        for (int i = 0; i < n; i++)
        {
            tags.add(new Tag(buf.readVarInt(), buf.readFloat(), buf.readFloat()));
        }
        return new BossHealthTagsMessage(List.copyOf(tags));
    }

    /** On the client's main thread. The client class is only touched on a client. */
    public void handle(IPayloadContext context)
    {
        if (FMLEnvironment.dist.isClient())
        {
            BossHealthTagsClient.set(tags);
        }
    }
}
