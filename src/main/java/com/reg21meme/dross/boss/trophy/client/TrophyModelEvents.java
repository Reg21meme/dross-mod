package com.reg21meme.dross.boss.trophy.client;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.boss.emberdactyl.trophy.EmberdactylTrophies;
import com.reg21meme.dross.boss.huntsman.trophy.HuntsmanTrophies;
import com.reg21meme.dross.boss.ratking.trophy.RatKingTrophies;
import com.reg21meme.dross.boss.trickster.trophy.TricksterTrophies;
import com.reg21meme.dross.boss.trophy.ColossusTrophies;
import com.reg21meme.dross.registry.ModItems;
import net.minecraft.client.renderer.item.ItemProperties;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;
import net.neoforged.neoforge.client.event.ModelEvent;

import java.util.function.ToIntFunction;

/**
 * Every boss trophy's client side but the Colossus's lava bands: the {@code dross:trophy_mesh} model loader (the
 * baked trophies, {@link TrophyMeshLoader}), and each trophy item's {@code dross:design} (its design number / 100), by
 * which its item model shows the design (its picture in an inventory slot, the 3D trophy everywhere else).
 */
@EventBusSubscriber(modid = Dross.MODID, value = Dist.CLIENT)
public final class TrophyModelEvents
{
    public static final ResourceLocation DESIGN_PROPERTY = ResourceLocation.fromNamespaceAndPath(Dross.MODID, "design");

    private TrophyModelEvents()
    {
    }

    @SubscribeEvent
    public static void onRegisterGeometryLoaders(ModelEvent.RegisterGeometryLoaders event)
    {
        event.register(TrophyMeshLoader.ID, TrophyMeshLoader.INSTANCE);
    }

    @SubscribeEvent
    public static void onClientSetup(FMLClientSetupEvent event)
    {
        event.enqueueWork(() -> {
            design(ModItems.COLOSSUS_TROPHY.get(), ColossusTrophies::designOf);
            design(ModItems.RAT_KING_TROPHY.get(), RatKingTrophies::designOf);
            design(ModItems.HUNTSMAN_TROPHY.get(), HuntsmanTrophies::designOf);
            design(ModItems.EMBERDACTYL_TROPHY.get(), EmberdactylTrophies::designOf);
            design(ModItems.TRICKSTER_TROPHY.get(), TricksterTrophies::designOf);
        });
    }

    private static void design(Item item, ToIntFunction<ItemStack> designOf)
    {
        ItemProperties.register(item, DESIGN_PROPERTY, (stack, level, entity, seed) -> designOf.applyAsInt(stack) / 100.0F);
    }
}
