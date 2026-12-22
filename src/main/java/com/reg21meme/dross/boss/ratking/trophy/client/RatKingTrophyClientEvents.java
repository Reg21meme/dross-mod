package com.reg21meme.dross.boss.ratking.trophy.client;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.registry.ModBlockEntities;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;

/** Registers the Rat King trophy's block renderer (client only). Its item renderer comes from the item itself. */
@EventBusSubscriber(modid = Dross.MODID, value = Dist.CLIENT)
public final class RatKingTrophyClientEvents
{
    private RatKingTrophyClientEvents()
    {
    }

    @SubscribeEvent
    public static void onRegisterRenderers(EntityRenderersEvent.RegisterRenderers event)
    {
        event.registerBlockEntityRenderer(ModBlockEntities.RAT_KING_TROPHY.get(), RatKingTrophyBlockRenderer::new);
    }
}
