package com.reg21meme.dross.boss.emberdactyl.trophy.client;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.registry.ModBlockEntities;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;

/** Registers the Emberdactyl trophy's block renderer (client only). Its item renderer comes from the item itself. */
@EventBusSubscriber(modid = Dross.MODID, value = Dist.CLIENT)
public final class EmberTrophyClientEvents
{
    private EmberTrophyClientEvents()
    {
    }

    @SubscribeEvent
    public static void onRegisterRenderers(EntityRenderersEvent.RegisterRenderers event)
    {
        event.registerBlockEntityRenderer(ModBlockEntities.EMBERDACTYL_TROPHY.get(), EmberTrophyBlockRenderer::new);
    }
}
