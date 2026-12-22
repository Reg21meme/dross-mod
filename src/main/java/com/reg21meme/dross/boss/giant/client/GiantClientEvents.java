package com.reg21meme.dross.boss.giant.client;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.registry.ModEntities;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;

/** Registers the Silverwood Giant's renderer and its boulder's (client only). */
@EventBusSubscriber(modid = Dross.MODID, value = Dist.CLIENT)
public final class GiantClientEvents
{
    private GiantClientEvents() {}

    @SubscribeEvent
    public static void onRegisterRenderers(EntityRenderersEvent.RegisterRenderers event)
    {
        event.registerEntityRenderer(ModEntities.SILVERWOOD_GIANT.get(), GiantRenderer::new);
        event.registerEntityRenderer(ModEntities.GIANT_BOULDER.get(), GiantBoulderRenderer::new);
    }
}
