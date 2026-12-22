package com.reg21meme.dross.boss.blight.client;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.registry.ModEntities;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;

/** Registers the Blightwood candidates' renderer (client only). */
@EventBusSubscriber(modid = Dross.MODID, value = Dist.CLIENT)
public final class BlightClientEvents
{
    private BlightClientEvents() {}

    @SubscribeEvent
    public static void onRegisterRenderers(EntityRenderersEvent.RegisterRenderers event)
    {
        event.registerEntityRenderer(ModEntities.BLIGHT_CANDIDATE.get(), BlightCandidateRenderer::new);
    }
}
