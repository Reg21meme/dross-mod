package com.reg21meme.dross.dimension.worldgen;

import java.util.Optional;

import net.minecraft.world.level.block.grower.TreeGrower;

/**
 * What a Silverwood Sapling grows into.
 * <ul>
 *   <li>One sapling on its own: a common silverwood, or now and then a tall one ({@link #TALL_CHANCE}).</li>
 *   <li>Four saplings in a 2x2 square: a great silverwood with a 2x2 trunk (like dark oak or giant spruce).</li>
 * </ul>
 * PORT: 1.21 made tree growers a final data class ({@link TreeGrower}) instead of a class to extend: the same
 * choice is now its settings (the tall one is the "secondary" tree at {@link #TALL_CHANCE}).
 */
public final class SilverwoodTreeGrower
{
    /** Chance (0 to 1) that a single sapling grows a tall silverwood instead of a common one. */
    public static final float TALL_CHANCE = 0.3F;

    /** The one grower every Silverwood Sapling shares (a grower's name must be unique). */
    public static final TreeGrower GROWER = new TreeGrower("dross_silverwood", TALL_CHANCE,
            Optional.of(DrossTreeFeatures.GREAT_SILVERWOOD), Optional.empty(),
            Optional.of(DrossTreeFeatures.SILVERWOOD), Optional.of(DrossTreeFeatures.TALL_SILVERWOOD),
            Optional.empty(), Optional.empty());

    private SilverwoodTreeGrower()
    {
    }
}
