package com.reg21meme.dross.boss.ratking.client;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.registry.ModEntities;
import com.reg21meme.dross.registry.ModParticles;
import net.minecraft.client.renderer.entity.NoopRenderer;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.RegisterParticleProvidersEvent;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;

/**
 * Registers the Rat King's and the rats' renderers, his poison ball's (its poison cloud is only particles, which it makes
 * itself) and the Zzz particle (client only).
 */
@EventBusSubscriber(modid = Dross.MODID, value = Dist.CLIENT)
public final class RatKingClientEvents
{
    private RatKingClientEvents() {}

    @SubscribeEvent
    public static void onRegisterRenderers(EntityRenderersEvent.RegisterRenderers event)
    {
        event.registerEntityRenderer(ModEntities.RAT_KING.get(), RatKingRenderer::new);
        event.registerEntityRenderer(ModEntities.RAT.get(), RatRenderer::regular);
        event.registerEntityRenderer(ModEntities.ENRAGED_RAT.get(), RatRenderer::enraged);
        event.registerEntityRenderer(ModEntities.PLAGUE_BALL.get(), PlagueBallRenderer::new);
        event.registerEntityRenderer(ModEntities.POISON_CLOUD.get(), NoopRenderer::new);
    }

    @SubscribeEvent
    public static void onRegisterParticles(RegisterParticleProvidersEvent event)
    {
        event.registerSpriteSet(ModParticles.ZZZ.get(), ZzzParticle.Provider::new);
    }
}
