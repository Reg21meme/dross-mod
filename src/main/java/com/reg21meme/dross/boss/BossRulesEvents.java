package com.reg21meme.dross.boss;

import com.reg21meme.dross.Dross;
import net.minecraft.world.entity.Entity;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;

/**
 * {@link BossRules} at the moment of a hit (NeoForge's event bus): a boss's blows and shots hit harder with more players
 * in its fight (before the victim's armour, like Strength), and one hit takes at most {@link BossRules#HIT_CAP_SHARE}
 * of a boss's full health (after its armour: what it really loses).
 */
@EventBusSubscriber(modid = Dross.MODID)
public final class BossRulesEvents
{
    private BossRulesEvents() {}

    /**
     * A boss's blow, shot or thrown thing (whatever names it as the attacker), times its {@link BossScale#damageFactor}.
     * NeoForge's first damage step, before shields, the hurt cooldown and armour (Forge's LivingHurtEvent came after the
     * cooldown; scaling both hits keeps the cooldown's difference scaled the same).
     */
    @SubscribeEvent
    public static void onHurt(LivingIncomingDamageEvent event)
    {
        Entity by = event.getSource().getEntity();
        if (by instanceof DrossBoss boss && by != event.getEntity() && boss.followsBossRules())
        {
            float factor = boss.bossScale().damageFactor();
            if (factor > 1.0F)
            {
                event.setAmount(event.getAmount() * factor);
            }
        }
    }

    /** The hit cap, last of all (after its armour and anything else that changes the amount). */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onDamage(LivingDamageEvent.Pre event)
    {
        if (event.getEntity() instanceof DrossBoss boss && boss.followsBossRules()
                && !BossRules.uncapped(event.getSource()))
        {
            float cap = boss.hitCapHealth() * BossRules.HIT_CAP_SHARE;
            if (event.getNewDamage() > cap)
            {
                event.setNewDamage(cap);
            }
        }
    }
}
