package com.reg21meme.dross.portal.client;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.registry.ModParticles;
import net.neoforged.api.distmarker.Dist;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.client.event.RegisterParticleProvidersEvent;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;

/** Client-only registrations for the portal: the blue particle and the blue screen swirl. */
@EventBusSubscriber(modid = Dross.MODID, value = Dist.CLIENT)
public final class DrossPortalClientSetup
{
    private DrossPortalClientSetup() {}

    @SubscribeEvent
    public static void onRegisterParticles(RegisterParticleProvidersEvent event)
    {
        event.registerSpriteSet(ModParticles.DROSS_PORTAL.get(), DrossPortalParticleProvider::new);
    }

    @SubscribeEvent
    public static void onRegisterOverlays(RegisterGuiLayersEvent event)
    {
        // Vanilla's portal swirl is drawn in the camera overlays, so the blue swirl goes right above them.
        event.registerAbove(VanillaGuiLayers.CAMERA_OVERLAYS,
                ResourceLocation.fromNamespaceAndPath(Dross.MODID, "dross_portal"), DrossPortalOverlay::render);
    }
}
