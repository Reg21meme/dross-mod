package com.reg21meme.dross.boss.huntsman.spear;

import com.reg21meme.dross.Dross;
import net.minecraft.world.entity.LivingEntity;
import net.minecraftforge.event.entity.living.LivingDeathEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Anything frozen solid (the Moonsilver Spear's hit, the Huntsman's frost, a knight's ice, powder snow) thaws the moment
 * it dies: Minecraft shakes a frozen body, which made a death animation shiver all the way through (the user, December
 * 20, 2026: the Colossus had it, and every mob killed with the spear).
 */
@Mod.EventBusSubscriber(modid = Dross.MODID)
public final class ThawOnDeath
{
    private ThawOnDeath() {}

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onDeath(LivingDeathEvent event)
    {
        LivingEntity dead = event.getEntity();
        if (!dead.level().isClientSide && dead.getTicksFrozen() > 0)
        {
            dead.setTicksFrozen(0);
        }
    }
}
