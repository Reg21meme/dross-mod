package com.reg21meme.dross.boss.trickster.trophy.client;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.boss.trickster.trophy.TricksterTrophies;
import com.reg21meme.dross.registry.ModBlockEntities;
import com.reg21meme.dross.registry.ModItems;
import net.minecraft.client.renderer.item.ItemProperties;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

/**
 * The Lord of the Flock trophy's client side: its block renderer, and its item's {@code dross:design} (its design
 * number / 100), by which its item model shows each design's own picture in an inventory slot instead of drawing the
 * 3D trophy every frame there (the pictures and the models by {@code tools/trickster/trophy_icons.py}). Its item
 * renderer, for the hand, the ground and item frames, comes from the item itself.
 */
@EventBusSubscriber(modid = Dross.MODID, value = Dist.CLIENT)
public final class TricksterTrophyClientEvents
{
    public static final ResourceLocation DESIGN_PROPERTY = ResourceLocation.fromNamespaceAndPath(Dross.MODID, "design");

    private TricksterTrophyClientEvents()
    {
    }

    @SubscribeEvent
    public static void onRegisterRenderers(EntityRenderersEvent.RegisterRenderers event)
    {
        event.registerBlockEntityRenderer(ModBlockEntities.TRICKSTER_TROPHY.get(), TricksterTrophyBlockRenderer::new);
    }

    @SubscribeEvent
    public static void onClientSetup(FMLClientSetupEvent event)
    {
        event.enqueueWork(() -> ItemProperties.register(ModItems.TRICKSTER_TROPHY.get(), DESIGN_PROPERTY,
                (stack, level, entity, seed) -> TricksterTrophies.designOf(stack) / 100.0F));
    }
}
