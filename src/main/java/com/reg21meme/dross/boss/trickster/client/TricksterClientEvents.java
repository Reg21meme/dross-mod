package com.reg21meme.dross.boss.trickster.client;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.registry.ModEntities;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;

/** Registers the trickster's renderers (client only): the candidates, the Lord of the Flock, his clones, crows and gourd. */
@EventBusSubscriber(modid = Dross.MODID, value = Dist.CLIENT)
public final class TricksterClientEvents
{
    private TricksterClientEvents() {}

    @SubscribeEvent
    public static void onRegisterRenderers(EntityRenderersEvent.RegisterRenderers event)
    {
        event.registerEntityRenderer(ModEntities.TRICKSTER_CANDIDATE.get(), TricksterCandidateRenderer::new);
        event.registerEntityRenderer(ModEntities.TRICKSTER.get(), TricksterRenderer::new);
        event.registerEntityRenderer(ModEntities.TRICKSTER_CLONE.get(), TricksterRenderer::new);
        event.registerEntityRenderer(ModEntities.PLAGUE_CROW.get(), PlagueCrowRenderer::new);
        event.registerEntityRenderer(ModEntities.ROT_GOURD.get(), RotGourdRenderer::new);
        event.registerEntityRenderer(ModEntities.TRICKSTER_SCYTHE.get(), TricksterScytheRenderer::new);
    }
}
