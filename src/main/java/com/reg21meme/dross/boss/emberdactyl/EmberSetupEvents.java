package com.reg21meme.dross.boss.emberdactyl;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.registry.ModEntities;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;

/** The Emberdactyl's, its young's and its egg's attributes (mod event bus). */
@EventBusSubscriber(modid = Dross.MODID)
public final class EmberSetupEvents
{
    private EmberSetupEvents() {}

    @SubscribeEvent
    public static void onAttributes(EntityAttributeCreationEvent event)
    {
        event.put(ModEntities.EMBERDACTYL.get(), Emberdactyl.createAttributes().build());
        event.put(ModEntities.EMBERYOUNG.get(), EmberYoung.createAttributes().build());
        event.put(ModEntities.EMBERDACTYL_EGG.get(), EmberEgg.createAttributes().build());
    }
}
