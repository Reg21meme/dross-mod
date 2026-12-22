package com.reg21meme.dross.boss.fire;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.registry.ModEntities;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;

/** Gives the fire servant candidates their attributes (mod bus). */
@EventBusSubscriber(modid = Dross.MODID)
public final class FireEvents
{
    private FireEvents() {}

    @SubscribeEvent
    public static void onAttributes(EntityAttributeCreationEvent event)
    {
        event.put(ModEntities.FIRE_CANDIDATE.get(), FireCandidate.createAttributes().build());
    }
}
