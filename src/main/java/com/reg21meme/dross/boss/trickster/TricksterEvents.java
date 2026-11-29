package com.reg21meme.dross.boss.trickster;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.registry.ModEntities;
import net.minecraftforge.event.entity.EntityAttributeCreationEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Gives the trickster's mobs their attributes (mod bus): the candidates, the Lord of the Flock, his clones, his crows. */
@Mod.EventBusSubscriber(modid = Dross.MODID, bus = Mod.EventBusSubscriber.Bus.MOD)
public final class TricksterEvents
{
    private TricksterEvents() {}

    @SubscribeEvent
    public static void onAttributes(EntityAttributeCreationEvent event)
    {
        event.put(ModEntities.TRICKSTER_CANDIDATE.get(), TricksterCandidate.createAttributes().build());
        event.put(ModEntities.TRICKSTER.get(), Trickster.createAttributes().build());
        event.put(ModEntities.TRICKSTER_CLONE.get(), TricksterClone.createAttributes().build());
        event.put(ModEntities.PLAGUE_CROW.get(), PlagueCrow.createAttributes().build());
    }
}
