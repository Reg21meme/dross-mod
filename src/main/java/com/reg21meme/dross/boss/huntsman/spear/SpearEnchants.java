package com.reg21meme.dross.boss.huntsman.spear;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.registry.ModItems;
import it.unimi.dsi.fastutil.objects.Object2IntMap;
import net.minecraft.core.Holder;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.util.Mth;
import net.minecraft.util.StringUtil;
import net.minecraft.world.inventory.AnvilMenu;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.enchantment.Enchantment;
import net.minecraft.world.item.enchantment.EnchantmentHelper;
import net.minecraft.world.item.enchantment.ItemEnchantments;
import net.minecraftforge.event.AnvilUpdateEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.server.ServerLifecycleHooks;

/**
 * Which enchantments the Moonsilver Spear takes ({@link SpearTuning#EXTRA_ENCHANTMENTS}, besides what anything that
 * wears out takes).
 * <p>
 * PORT: in 1.21 an enchantment's items come from item tags (data), not from the item, and the anvil asks only those.
 * The tags can't give the spear exactly its list (the trident's tag would bring Loyalty and Riptide, the sword's Fire
 * Aspect and Sweeping Edge), so: Unbreaking, Mending and Curse of Vanishing come from the spear being in
 * {@code #minecraft:enchantable/durability} and {@code /vanishing}; the enchanting table asks
 * {@link MoonsilverSpearItem#canApplyAtEnchantingTable} (Forge's hook, still there); and a book carrying one of the
 * extras is put on at the anvil here, the way vanilla's anvil does it.
 */
@Mod.EventBusSubscriber(modid = Dross.MODID)
public final class SpearEnchants
{
    private SpearEnchants() {}

    /** Whether {@code enchantment} is one of the spear's extras. */
    public static boolean isExtra(Holder<Enchantment> enchantment)
    {
        return enchantment.unwrapKey().map(SpearTuning.EXTRA_ENCHANTMENTS::contains).orElse(false);
    }

    /** The same from the enchantment itself (the enchanting table's hook gives no holder): the server's registry. */
    public static boolean isExtra(Enchantment enchantment)
    {
        MinecraftServer server = ServerLifecycleHooks.getCurrentServer();
        if (server == null)
        {
            return false;
        }
        return server.registryAccess().registryOrThrow(Registries.ENCHANTMENT).getResourceKey(enchantment)
                .map(SpearTuning.EXTRA_ENCHANTMENTS::contains).orElse(false);
    }

    /** Whether the spear {@code stack} takes {@code enchantment} (from a book, like vanilla's own check). */
    public static boolean takes(Holder<Enchantment> enchantment, ItemStack stack)
    {
        return enchantment.value().canEnchant(stack) || stack.is(ModItems.MOONSILVER_SPEAR.get()) && isExtra(enchantment);
    }

    /**
     * A book on the spear at the anvil, when the book carries an extra (vanilla's anvil would refuse it): the result
     * worked out as vanilla's anvil does (levels, clashes, cost, renaming, the repair cost). A book without extras is
     * left to vanilla.
     */
    @SubscribeEvent
    public static void onAnvil(AnvilUpdateEvent event)
    {
        ItemStack left = event.getLeft();
        ItemStack right = event.getRight();
        if (!left.is(ModItems.MOONSILVER_SPEAR.get()) || !right.has(DataComponents.STORED_ENCHANTMENTS))
        {
            return;
        }
        ItemEnchantments book = EnchantmentHelper.getEnchantmentsForCrafting(right);
        boolean extra = book.keySet().stream().anyMatch(e -> isExtra(e) && !e.value().canEnchant(left));
        if (!extra)
        {
            return;
        }
        boolean creative = event.getPlayer().getAbilities().instabuild;
        ItemStack result = left.copy();
        ItemEnchantments.Mutable enchantments = new ItemEnchantments.Mutable(EnchantmentHelper.getEnchantmentsForCrafting(result));
        int cost = 0;
        boolean anyTaken = false;
        boolean anyRefused = false;
        for (Object2IntMap.Entry<Holder<Enchantment>> entry : book.entrySet())
        {
            Holder<Enchantment> holder = entry.getKey();
            int had = enchantments.getLevel(holder);
            int level = entry.getIntValue();
            level = had == level ? level + 1 : Math.max(level, had);
            Enchantment enchantment = holder.value();
            boolean can = takes(holder, left) || creative;
            for (Holder<Enchantment> other : enchantments.keySet())
            {
                if (!other.equals(holder) && !Enchantment.areCompatible(holder, other))
                {
                    can = false;
                    cost++;
                }
            }
            if (!can)
            {
                anyRefused = true;
                continue;
            }
            anyTaken = true;
            level = Math.min(level, enchantment.getMaxLevel());
            enchantments.set(holder, level);
            cost += Math.max(1, enchantment.getAnvilCost() / 2) * level;
            if (left.getCount() > 1)
            {
                cost = 40;
            }
        }
        if (anyRefused && !anyTaken)
        {
            event.setCanceled(true);
            return;
        }
        int renameCost = 0;
        String name = event.getName();
        if (name != null && !StringUtil.isBlank(name))
        {
            if (!name.equals(left.getHoverName().getString()))
            {
                renameCost = 1;
                result.set(DataComponents.CUSTOM_NAME, Component.literal(name));
            }
        }
        else if (left.has(DataComponents.CUSTOM_NAME))
        {
            renameCost = 1;
            result.remove(DataComponents.CUSTOM_NAME);
        }
        cost += renameCost;
        int total = (int) Mth.clamp(event.getCost() + (long) cost, 0L, Integer.MAX_VALUE);
        if (renameCost == cost && renameCost > 0 && total >= 40)
        {
            total = 39;
        }
        // (too expensive: vanilla shows "Too Expensive!"; here the anvil just shows nothing)
        if (cost <= 0 || total >= 40 && !creative)
        {
            event.setCanceled(true);
            return;
        }
        int repairCost = Math.max(result.getOrDefault(DataComponents.REPAIR_COST, 0), right.getOrDefault(DataComponents.REPAIR_COST, 0));
        if (renameCost != cost || renameCost == 0)
        {
            repairCost = AnvilMenu.calculateIncreasedRepairCost(repairCost);
        }
        result.set(DataComponents.REPAIR_COST, repairCost);
        EnchantmentHelper.setEnchantments(result, enchantments.toImmutable());
        event.setOutput(result);
        event.setCost(total);
        event.setMaterialCost(0);                 // (0: the whole book is used, as vanilla's anvil does)
    }
}
