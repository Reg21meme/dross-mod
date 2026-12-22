package com.reg21meme.dross.boss.golem;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.registry.ModEntities;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;

/** Gives the Cinder Colossus and its minions their attributes (health, armour...). Runs on the mod event bus. */
@EventBusSubscriber(modid = Dross.MODID)
public class GolemAttributes
{
    @SubscribeEvent
    public static void onAttributes(EntityAttributeCreationEvent event)
    {
        event.put(ModEntities.CINDER_COLOSSUS.get(), CinderColossus.createAttributes().build());
        event.put(ModEntities.STONE_GOLEM.get(), StoneGolem.createAttributes().build());
        event.put(ModEntities.LAVA_GOLEM.get(), LavaGolem.createAttributes().build());
    }
}
