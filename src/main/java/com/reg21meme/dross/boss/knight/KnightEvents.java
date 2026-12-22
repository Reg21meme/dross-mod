package com.reg21meme.dross.boss.knight;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.registry.ModEntities;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;

/** Gives the elemental knights their attributes, on show and the real ones (mod bus). */
@EventBusSubscriber(modid = Dross.MODID)
public final class KnightEvents
{
    private KnightEvents() {}

    @SubscribeEvent
    public static void onAttributes(EntityAttributeCreationEvent event)
    {
        event.put(ModEntities.KNIGHT_CANDIDATE.get(), KnightCandidate.createAttributes().build());
        ModEntities.KNIGHTS.forEach((kind, type) -> event.put(type.get(), ElementalKnight.createAttributes(kind).build()));
    }
}
