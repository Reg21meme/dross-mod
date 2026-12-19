package com.reg21meme.dross.boss.trickster.trophy;

import com.reg21meme.dross.DrossColors;
import net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.TextColor;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraftforge.client.extensions.common.IClientItemExtensions;
import software.bernie.geckolib.animatable.GeoItem;
import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.core.animation.AnimatableManager;
import software.bernie.geckolib.util.GeckoLibUtil;

import javax.annotation.Nullable;
import java.util.List;
import java.util.function.Consumer;

/**
 * The Lord of the Flock trophy as an item ({@code dross:trickster_trophy}): place it on the floor and the figure faces you. Its
 * design is in the item (the {@code BlockStateTag} vanilla uses for placed blocks), shown as a tooltip line. In the hand,
 * the inventory and on the ground it shows the 3D figure (GeckoLib, {@code TricksterTrophyItemRenderer}).
 * <ul>
 *   <li>Fireproof: a dropped trophy survives fire and lava, like netherite.</li>
 *   <li>A dropped trophy never despawns.</li>
 * </ul>
 * (When the fight's reward has to be dropped, it's also made unbreakable and kept for its player:
 * {@link TricksterTrophies#giveTo}.)
 */
public class TricksterTrophyItem extends BlockItem implements GeoItem
{
    private final AnimatableInstanceCache animationCache = GeckoLibUtil.createInstanceCache(this);

    public TricksterTrophyItem(Block block)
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

    /** The name is shown in his green. */
    @Override
    public Component getName(ItemStack stack)
    {
        return super.getName(stack).copy()
                .withStyle(style -> style.withColor(TextColor.fromRgb(DrossColors.TRICKSTER_TROPHY_NAME)));
    }

    /** "No. 1: Hanging Asleep", then the hint "Right-click to change its pose". */
    @Override
    public void appendHoverText(ItemStack stack, @Nullable Level level, List<Component> tooltip, TooltipFlag flag)
    {
        TricksterTrophies.Design design = TricksterTrophies.get(TricksterTrophies.designOf(stack));
        tooltip.add(Component.translatable(TricksterTrophies.TOOLTIP_KEY, design.number(), design.displayName())
                .withStyle(DrossColors.TRICKSTER_TROPHY_TOOLTIP));
        tooltip.add(Component.translatable(TricksterTrophies.HINT_KEY).withStyle(DrossColors.TRICKSTER_TROPHY_HINT));
    }

    // ---------------------------------------------------------------- the 3D figure (GeckoLib)

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers)
    {
        // (none: each design is baked still)
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache()
    {
        return this.animationCache;
    }

    /** The client draws it with {@code TricksterTrophyItemRenderer} (only made on the client, the first time it's needed). */
    @Override
    public void initializeClient(Consumer<IClientItemExtensions> consumer)
    {
        consumer.accept(new IClientItemExtensions()
        {
            private BlockEntityWithoutLevelRenderer renderer;

            @Override
            public BlockEntityWithoutLevelRenderer getCustomRenderer()
            {
                if (this.renderer == null)
                {
                    this.renderer = new com.reg21meme.dross.boss.trickster.trophy.client.TricksterTrophyItemRenderer();
                }
                return this.renderer;
            }
        });
    }
}
