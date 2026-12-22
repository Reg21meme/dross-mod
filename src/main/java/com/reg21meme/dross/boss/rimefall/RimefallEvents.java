package com.reg21meme.dross.boss.rimefall;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.registry.ModEntities;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;

/** Gives the Rimefall candidates their attributes (mod bus). */
@EventBusSubscriber(modid = Dross.MODID)
public final class RimefallEvents
{
    private RimefallEvents() {}

    @SubscribeEvent
    public static void onAttributes(EntityAttributeCreationEvent event)
    {
        event.put(ModEntities.RIMEFALL_CANDIDATE.get(), RimefallCandidate.createAttributes().build());
    }
}
