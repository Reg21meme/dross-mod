package com.reg21meme.dross.villager.client;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.registry.ModEntities;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;

/** Registers the trader's and the hub survivors' renderers (client only). */
@EventBusSubscriber(modid = Dross.MODID, value = Dist.CLIENT)
public class TraderClientEvents
{
    @SubscribeEvent
    public static void onRegisterRenderers(EntityRenderersEvent.RegisterRenderers event)
    {
        event.registerEntityRenderer(ModEntities.TRADER.get(), DrossTraderRenderer::new);
        event.registerEntityRenderer(ModEntities.SURVIVOR.get(), SurvivorRenderer::new);
    }
}
