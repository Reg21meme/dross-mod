package com.reg21meme.dross.boss.huntsman.trophy;

import com.reg21meme.dross.DrossColors;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.TextColor;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;

import java.util.List;

/**
 * The Huntsman trophy as an item ({@code dross:huntsman_trophy}): place it on the floor and the figure faces you. Its
 * design is in the item (the {@code BlockStateTag} vanilla uses for placed blocks), shown as a tooltip line.
 * In the hand, on the ground and in item frames it shows the 3D figure (its block
 * model, baked by {@code tools/trophies/bake.py}); in an inventory slot, a picture of it.
 * <ul>
 *   <li>Fireproof: a dropped trophy survives fire and lava, like netherite.</li>
 *   <li>A dropped trophy never despawns.</li>
 * </ul>
 * (When the fight's reward has to be dropped, it's also made unbreakable and kept for its player:
 * {@link HuntsmanTrophies#giveTo}.)
 */
public class HuntsmanTrophyItem extends BlockItem
{
    public HuntsmanTrophyItem(Block block)
    {
        super(block, new Item.Properties().fireResistant());
    }

    /**
     * How many ticks a dropped trophy lasts before it despawns. Normal items last 6000 ticks (5 minutes); this is so
     * long (over 3 years of play) that it effectively never despawns.
     */
    @Override
    public int getEntityLifespan(ItemStack stack, Level level)
    {
        return Integer.MAX_VALUE;
    }

    /** The name is shown in glacier blue (his boss bar's). */
    @Override
    public Component getName(ItemStack stack)
    {
        return super.getName(stack).copy()
                .withStyle(style -> style.withColor(TextColor.fromRgb(DrossColors.HUNTSMAN_TROPHY_NAME)));
    }

    /** "No. 1: Riding Down", then the hint "Right-click to change its pose". */
    @Override
    public void appendHoverText(ItemStack stack, Item.TooltipContext context, List<Component> tooltip, TooltipFlag flag)
    {
        HuntsmanTrophies.Design design = HuntsmanTrophies.get(HuntsmanTrophies.designOf(stack));
        tooltip.add(Component.translatable(HuntsmanTrophies.TOOLTIP_KEY, design.number(), design.displayName())
                .withStyle(DrossColors.HUNTSMAN_TROPHY_TOOLTIP));
        tooltip.add(Component.translatable(HuntsmanTrophies.HINT_KEY).withStyle(DrossColors.HUNTSMAN_TROPHY_HINT));
    }
}
