package com.reg21meme.dross.quest.oracle;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.quest.client.OracleClientState;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.neoforge.network.handling.IPayloadContext;


/**
 * Server to client: a player's quest markers (the Blind Oracle's and the Dross Trader's) and which locked lands are open
 * for them (bit {@code i} of
 * {@code openLands} is {@link OracleQuests#lockableLands()}{@code .get(i)}). Sent on login, respawn, a change of
 * dimension and every change to their progress ({@link OracleProgress#sync}). The client keeps it in
 * {@code quest.client.OracleClientState}.
 *
 * @param marker    the marker over the Oracle for this player
 * @param traderMarker the marker over the Dross Trader for this player ({@code quest.trader.TraderProgress#marker})
 * @param openLands the open lockable lands, a bit each (by their progress only: the client adds creative and spectator)
 * @param fallenLands the open lands whose barrier they've seen fall, a bit each (an open land whose barrier hasn't
 *                    fallen for them yet still shows its curtain, until they come to it)
 */
public record OracleSyncMessage(OracleMarker marker, OracleMarker traderMarker, int openLands, int fallenLands) implements CustomPacketPayload
{
    /** Its name on the wire, {@code dross:oracle_sync} (QuestNetwork registers it). */
    public static final CustomPacketPayload.Type<OracleSyncMessage> TYPE =
            new CustomPacketPayload.Type<>(ResourceLocation.fromNamespaceAndPath(Dross.MODID, "oracle_sync"));
    /** How it's written and read ({@link #encode}, {@link #decode}). */
    public static final StreamCodec<FriendlyByteBuf, OracleSyncMessage> STREAM_CODEC = StreamCodec.ofMember(OracleSyncMessage::encode, OracleSyncMessage::decode);

    @Override
    public CustomPacketPayload.Type<OracleSyncMessage> type()
    {
        return TYPE;
    }

    public void encode(FriendlyByteBuf buf)
    {
        buf.writeEnum(marker);
        buf.writeEnum(traderMarker);
        buf.writeVarInt(openLands);
        buf.writeVarInt(fallenLands);
    }

    public static OracleSyncMessage decode(FriendlyByteBuf buf)
    {
        return new OracleSyncMessage(buf.readEnum(OracleMarker.class), buf.readEnum(OracleMarker.class), buf.readVarInt(),
                buf.readVarInt());
    }

    /** On the client's main thread. The client class is only touched on a client (never loaded on a server). */
    public void handle(IPayloadContext context)
    {
        if (FMLEnvironment.dist.isClient())
        {
            OracleClientState.set(marker, traderMarker, openLands, fallenLands);
        }
    }
}
