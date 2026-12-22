package com.reg21meme.dross.boss.frostfolk;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.registry.ModEntities;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;

/** Gives every Frostfolk calling its attributes (mod bus). */
@EventBusSubscriber(modid = Dross.MODID)
public final class FolkEvents
{
    private FolkEvents() {}

    @SubscribeEvent
    public static void onAttributes(EntityAttributeCreationEvent event)
    {
        ModEntities.FROSTFOLK.forEach((role, type) -> event.put(type.get(), Frostfolk.createAttributes(role).build()));
    }
}
