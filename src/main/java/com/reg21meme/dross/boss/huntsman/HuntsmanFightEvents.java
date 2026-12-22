package com.reg21meme.dross.boss.huntsman;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.registry.ModEffects;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.AbstractArrow;
import net.minecraft.world.phys.EntityHitResult;
import net.neoforged.neoforge.common.damagesource.DamageContainer;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.entity.ProjectileImpactEvent;
import net.neoforged.neoforge.event.entity.living.LivingEvent;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingKnockBackEvent;
import net.neoforged.neoforge.event.server.ServerStoppingEvent;
import net.neoforged.neoforge.entity.PartEntity;
import net.neoforged.bus.api.SubscribeEvent;

import javax.annotation.Nullable;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * The Huntsman's fight round the game (NeoForge's bus, {@link HuntFight}): what his marked arrows do when they hit (the
 * frost of the arrow rain, the aimed shot's freeze), no jumping while snared, and his moose's ice spikes cleared away
 * when their time is up (and any left over from before a restart).
 */
@EventBusSubscriber(modid = Dross.MODID)
public final class HuntsmanFightEvents
{
    private HuntsmanFightEvents() {}

    /** The one his rain arrow is hurting right now (its knockback is skipped). */
    @Nullable
    private static LivingEntity rainHit;

    /** A rain arrow's damage is its own (set before armour, as a bow's power would be). */
    @SubscribeEvent
    public static void onHurt(LivingIncomingDamageEvent event)
    {
        if (event.getSource().getDirectEntity() instanceof AbstractArrow arrow
                && arrow.getPersistentData().contains(HuntFight.RAIN_TAG) && event.getAmount() > 0.0F)
        {
            event.setAmount(arrow.getPersistentData().getFloat(HuntFight.RAIN_TAG));
        }
    }

    /**
     * A marked arrow that got through a shield and the hurt cooldown: the rain's target loses its knockback, an aimed
     * one does its own thing. Whatever armour, enchantments and Resistance then took off doesn't matter (as on Forge,
     * whose LivingHurtEvent came before them; this event comes after them, so they're added back).
     */
    @SubscribeEvent
    public static void onDamage(LivingDamageEvent.Pre event)
    {
        DamageContainer hit = event.getContainer();
        float pastShield = hit.getNewDamage() + hit.getReduction(DamageContainer.Reduction.ARMOR)
                + hit.getReduction(DamageContainer.Reduction.ENCHANTMENTS)
                + hit.getReduction(DamageContainer.Reduction.MOB_EFFECTS);
        if (event.getSource().getDirectEntity() instanceof AbstractArrow arrow && pastShield > 0.0F)
        {
            if (arrow.getPersistentData().contains(HuntFight.RAIN_TAG))
            {                                        // (not when a shield took it)
                rainHit = event.getEntity();
            }
            if (arrow.getPersistentData().contains(HuntFight.ARROW_TAG))
            {
                HuntFight.arrowHit(event.getEntity(), arrow.getPersistentData().getString(HuntFight.ARROW_TAG));
            }
        }
    }

    /** A rain arrow's hit doesn't push its target about (many of them hit in a moment). */
    @SubscribeEvent
    public static void onKnockback(LivingKnockBackEvent event)
    {
        if (rainHit != null && event.getEntity() == rainHit)
        {
            event.setCanceled(true);
            rainHit = null;
        }
    }

    /** What one of them shoots or throws flies through the other and the moose's hitboxes (his arrows from the
     * saddle passed its head; in the duel they'd glance off each other harmlessly). */
    @SubscribeEvent
    public static void onImpact(ProjectileImpactEvent event)
    {
        if (!(event.getRayTraceResult() instanceof EntityHitResult hit))
        {
            return;
        }
        if (event.getProjectile().getOwner() instanceof HuntMob mob && HuntFight.isPartner(mob, hit.getEntity()))
        {
            event.setCanceled(true);            // NeoForge: a cancelled hit flies on through
            return;
        }
        CompoundTag data = event.getProjectile().getPersistentData();
        if (!(hit.getEntity() instanceof Player) && data.hasUUID(HuntFight.AIM_TAG))
        {
            // what he aims at one (an arrow, the rain, his spear, the bola) flies on through any other but a player: at
            // a golem, past its Colossus (the user, October 25, 2026: "he doesn't switch his attack to them")
            Entity e = hit.getEntity() instanceof PartEntity<?> part ? part.getParent() : hit.getEntity();
            if (!e.getUUID().equals(data.getUUID(HuntFight.AIM_TAG)))
            {
                event.setCanceled(true);            // NeoForge: a cancelled hit flies on through
                return;
            }
        }
        if (hit.getEntity() instanceof LivingEntity victim && data.contains(HuntFight.RAIN_TAG))
        {
            victim.invulnerableTime = 0;             // every arrow of the rain counts, however close together
        }
    }

    /** Snared, a jump goes nowhere. */
    @SubscribeEvent
    public static void onJump(LivingEvent.LivingJumpEvent event)
    {
        LivingEntity e = event.getEntity();
        if (e.hasEffect(ModEffects.SNARED))
        {
            e.setDeltaMovement(e.getDeltaMovement().x, Math.min(0.0D, e.getDeltaMovement().y), e.getDeltaMovement().z);
        }
    }

    @SubscribeEvent
    public static void onServerTick(ServerTickEvent.Post event)
    {
        rainHit = null;
        HuntFight.tickSpikes(event.getServer().overworld().getGameTime());
    }

    /** A spike left over (saved with its land before its time was up) doesn't come back. */
    @SubscribeEvent
    public static void onJoin(EntityJoinLevelEvent event)
    {
        if (!event.getLevel().isClientSide() && event.getEntity() instanceof Display
                && event.getEntity().getTags().contains(HuntFight.SPIKE_TAG) && !HuntFight.spikeStanding(event.getEntity())
                && event.loadedFromDisk())
        {
            event.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void onServerStopping(ServerStoppingEvent event)
    {
        HuntFight.clearSpikes();
    }
}
