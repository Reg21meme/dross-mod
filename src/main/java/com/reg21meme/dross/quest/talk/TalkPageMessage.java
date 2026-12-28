package com.reg21meme.dross.quest.talk;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.quest.talk.client.TalkClient;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.neoforge.network.handling.IPayloadContext;

/**
 * Server to client: an NPC talks to this player ({@link Talk#show}). The talk screen opens with the page, or, already
 * open on that NPC, types the new line out (quest/talk/client/TalkClient).
 */
public record TalkPageMessage(TalkPage page) implements CustomPacketPayload
{
    /** Its name on the wire, {@code dross:talk_page} (QuestNetwork registers it). */
    public static final CustomPacketPayload.Type<TalkPageMessage> TYPE =
            new CustomPacketPayload.Type<>(ResourceLocation.fromNamespaceAndPath(Dross.MODID, "talk_page"));
    /** How it's written and read. */
    public static final StreamCodec<RegistryFriendlyByteBuf, TalkPageMessage> STREAM_CODEC =
            TalkPage.STREAM_CODEC.map(TalkPageMessage::new, TalkPageMessage::page);

    @Override
    public CustomPacketPayload.Type<TalkPageMessage> type()
    {
        return TYPE;
    }

    /** On the client's main thread. The client class is only touched on a client (never loaded on a server). */
    public void handle(IPayloadContext context)
    {
        if (FMLEnvironment.dist.isClient())
        {
            TalkClient.show(page);
        }
    }
}
