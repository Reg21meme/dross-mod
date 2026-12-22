package com.reg21meme.dross.villager;

import net.minecraft.core.component.DataComponents;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.boss.enderdragon.EnderDragon;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.Tiers;
import net.minecraft.world.item.component.Unbreakable;
import net.neoforged.neoforge.entity.PartEntity;

/**
 * TESTING ONLY (see "Parked for later" in CLAUDE.md): the Admin Sword, found only in the creative "Dross" tab
 * (or {@code /give}). One hit kills any living thing, bosses included, except the Dross trader himself and the hub's
 * two survivors (for them it's a normal sword hit, which they survive like any other).
 * It never breaks and survives fire and lava. Its texture is a recoloured copy of Minecraft's netherite sword.
 */
public class AdminSwordItem extends SwordItem
{
    public AdminSwordItem()
    {
        // PORT: 1.21 gives a sword its damage and speed as an attribute component, and "never breaks" is the
        // unbreakable component (its tooltip line hidden) instead of an isDamageable override.
        super(Tiers.NETHERITE, new Properties().attributes(SwordItem.createAttributes(Tiers.NETHERITE, 3, -2.4F))
                .stacksTo(1).fireResistant().rarity(Rarity.EPIC)
                .component(DataComponents.UNBREAKABLE, new Unbreakable(false)));
    }

    /** Called (on both sides) when a player hits an entity with this sword. Returning true skips the normal hit. */
    @Override
    public boolean onLeftClickEntity(ItemStack stack, Player player, Entity entity)
    {
        // Hitting any part of the Ender Dragon counts as hitting the dragon.
        Entity target = entity instanceof PartEntity<?> part ? part.getParent() : entity;
        if (!(target instanceof LivingEntity living) || living instanceof DrossTrader || living instanceof Survivor)
        {
            return false; // boats, item frames, the trader, the hub's survivors...: a normal hit
        }
        if (!player.level().isClientSide && living.isAlive())
        {
            // A real player attack first, so the kill counts as the player's (loot, XP, advancements).
            living.hurt(player.damageSources().playerAttack(player), Float.MAX_VALUE);
            if (living instanceof EnderDragon dragon)
            {
                // Vanilla keeps a dying dragon at 1 health while it flies back to the exit portal.
                // At 0 health its death animation (rising, light beams, XP, the egg) starts right away instead.
                dragon.setHealth(0.0F);
            }
            else if (living.isAlive())
            {
                // Still alive (a boss holding at the end of a stage or changing stage, the Wither while it's spawning,
                // invulnerable mobs, a totem of undying...): it dies anyway, by the player's hand, so a boss's
                // advancement, trophy and XP still come (the user, October 29: "the admin sword should still give me
                // the achievements for the boss fights"; it was /kill, which never gives them).
                living.setLastHurtByPlayer(player);
                living.setHealth(0.0F);
                living.die(player.damageSources().playerAttack(player));
            }
        }
        return true;
    }

    @Override
    public boolean isFoil(ItemStack stack)
    {
        return true;
    }
}
