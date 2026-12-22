package com.reg21meme.dross.boss.rimefall.client;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.registry.ModEntities;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;

/** Registers the Rimefall candidates' renderer (client only). */
@EventBusSubscriber(modid = Dross.MODID, value = Dist.CLIENT)
public final class RimefallClientEvents
{
    private RimefallClientEvents() {}

    @SubscribeEvent
    public static void onRegisterRenderers(EntityRenderersEvent.RegisterRenderers event)
    {
        event.registerEntityRenderer(ModEntities.RIMEFALL_CANDIDATE.get(), RimefallCandidateRenderer::new);
    }
}
