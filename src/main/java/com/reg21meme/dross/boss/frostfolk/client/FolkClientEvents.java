package com.reg21meme.dross.boss.frostfolk.client;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.registry.ModEntities;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;

/** Registers the Frostfolk's renderer for every calling (client only). */
@EventBusSubscriber(modid = Dross.MODID, value = Dist.CLIENT)
public final class FolkClientEvents
{
    private FolkClientEvents() {}

    @SubscribeEvent
    public static void onRegisterRenderers(EntityRenderersEvent.RegisterRenderers event)
    {
        ModEntities.FROSTFOLK.values().forEach(type -> event.registerEntityRenderer(type.get(), FolkRenderer::new));
    }
}
