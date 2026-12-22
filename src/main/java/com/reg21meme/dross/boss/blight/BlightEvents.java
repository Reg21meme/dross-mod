package com.reg21meme.dross.boss.blight;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.registry.ModEntities;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;

/** Gives the Blightwood candidates their attributes (mod bus). */
@EventBusSubscriber(modid = Dross.MODID)
public final class BlightEvents
{
    private BlightEvents() {}

    @SubscribeEvent
    public static void onAttributes(EntityAttributeCreationEvent event)
    {
        event.put(ModEntities.BLIGHT_CANDIDATE.get(), BlightCandidate.createAttributes().build());
    }
}
