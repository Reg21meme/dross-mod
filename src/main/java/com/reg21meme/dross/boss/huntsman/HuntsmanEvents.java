package com.reg21meme.dross.boss.huntsman;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.registry.ModEntities;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;

/** Gives the Huntsman and the Alpha Moose their attributes (mod bus). */
@EventBusSubscriber(modid = Dross.MODID)
public final class HuntsmanEvents
{
    private HuntsmanEvents() {}

    @SubscribeEvent
    public static void onAttributes(EntityAttributeCreationEvent event)
    {
        event.put(ModEntities.HUNTSMAN.get(), Huntsman.createAttributes().build());
        event.put(ModEntities.ALPHA_MOOSE.get(), AlphaMoose.createAttributes().build());
    }
}
