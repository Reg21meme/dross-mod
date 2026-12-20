package com.reg21meme.dross.portal.client;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.registry.ModParticles;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.client.event.AddGuiOverlayLayersEvent;
import net.minecraftforge.client.event.RegisterParticleProvidersEvent;
import net.minecraftforge.client.gui.overlay.ForgeLayeredDraw;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Client-only registrations for the portal: the blue particle and the blue screen swirl. */
@Mod.EventBusSubscriber(modid = Dross.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class DrossPortalClientSetup
{
    private DrossPortalClientSetup() {}

    @SubscribeEvent
    public static void onRegisterParticles(RegisterParticleProvidersEvent event)
    {
        event.registerSpriteSet(ModParticles.DROSS_PORTAL.get(), DrossPortalParticleProvider::new);
    }

    @SubscribeEvent
    public static void onRegisterOverlays(AddGuiOverlayLayersEvent event)
    {
        // PORT: 1.21 Forge has no separate PORTAL overlay; vanilla's portal swirl is drawn in the camera overlays, so
        // the blue swirl goes right above them.
        event.getLayeredDraw().addAbove(ForgeLayeredDraw.PRE_SLEEP_STACK,
                ResourceLocation.fromNamespaceAndPath(Dross.MODID, "dross_portal"),
                ForgeLayeredDraw.CAMERA_OVERLAY, DrossPortalOverlay::render);
    }
}
