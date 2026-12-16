package com.reg21meme.dross.boss.trickster.client;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.registry.ModEntities;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Registers the trickster's renderers (client only): the candidates, the Lord of the Flock, his clones, crows and gourd. */
@Mod.EventBusSubscriber(modid = Dross.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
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
