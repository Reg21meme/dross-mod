package com.reg21meme.dross.villager;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.registry.ModEntities;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;

/** Gives the trader and the hub's survivors their attributes (health, speed). Runs on the mod event bus. */
@EventBusSubscriber(modid = Dross.MODID)
public class TraderAttributes
{
    @SubscribeEvent
    public static void onAttributes(EntityAttributeCreationEvent event)
    {
        event.put(ModEntities.TRADER.get(), DrossTrader.createAttributes().build());
        event.put(ModEntities.SURVIVOR.get(), Survivor.createAttributes().build());
    }
}
