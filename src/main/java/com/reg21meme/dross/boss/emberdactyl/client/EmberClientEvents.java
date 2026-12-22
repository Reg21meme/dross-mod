package com.reg21meme.dross.boss.emberdactyl.client;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.boss.fire.FireCandidate;
import com.reg21meme.dross.boss.fire.client.FireCandidateRenderer;
import com.reg21meme.dross.registry.ModEntities;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.world.entity.Entity;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;

/**
 * Registers the fighting Emberdactyl's, its young's and its egg's renderer (the fire models' own, {@link FireCandidateRenderer}:
 * they're fire candidates that live) and the fire tornadoes' (client only).
 */
@EventBusSubscriber(modid = Dross.MODID, value = Dist.CLIENT)
public final class EmberClientEvents
{
    private EmberClientEvents() {}

    @SubscribeEvent
    public static void onRegisterRenderers(EntityRenderersEvent.RegisterRenderers event)
    {
        event.registerEntityRenderer(ModEntities.EMBERDACTYL.get(), fire());
        event.registerEntityRenderer(ModEntities.EMBERYOUNG.get(), fire());
        event.registerEntityRenderer(ModEntities.EMBERDACTYL_EGG.get(), fire());
        event.registerEntityRenderer(ModEntities.FIRE_TORNADO.get(), FireTornadoRenderer::new);
    }

    /** The fire models' renderer, for an entity type of one of its kinds. */
    @SuppressWarnings({"unchecked", "rawtypes"})
    private static <T extends Entity> EntityRendererProvider<T> fire()
    {
        EntityRendererProvider<FireCandidate> provider = FireCandidateRenderer::new;
        return (EntityRendererProvider) provider;
    }
}
