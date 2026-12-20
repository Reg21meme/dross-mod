package com.reg21meme.dross.boss;

import com.reg21meme.dross.boss.client.BossHealthTagsClient;
import io.netty.handler.codec.DecoderException;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.network.NetworkEvent;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Supplier;

/**
 * Server to client (the quest area's channel, {@code quest.oracle.QuestNetwork}): the Dross bosses near this player and
 * their health, for their health tags ({@link BossHealthTags}); an empty list clears them.
 */
public record BossHealthTagsMessage(List<Tag> tags)
{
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
    public void handle(Supplier<NetworkEvent.Context> context)
    {
        DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> BossHealthTagsClient.set(tags));
        context.get().setPacketHandled(true);
    }
}
