package com.reg21meme.dross.dimension.block;

import com.reg21meme.dross.Dross;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.level.block.Block;

/**
 * Which ground each of the Dross's biome plants grows on. Every plant's ground is a block tag in
 * {@code data/dross/tags/blocks/<plant>_grows_on.json} (written by {@code tools/terrain/block_data.py}), so the
 * terrain stages (or a modpack) can let a plant grow on more blocks without touching Java.
 *
 * <p>Once a plant is in the world, NeoForge first asks the block under it ({@code canSustainPlant}) whether it may stay,
 * and no vanilla ground has an opinion, so the plant's own tag decides there too. (On Forge the plants reported a plant
 * type of their own for this: Forge's default one let any {@code #minecraft:dirt} keep them.)
 */
public final class PlantGround
{
    // Cinder Wastes: ash, basalt, blackstone, magma and Duskstone (full blocks only)
    public static final TagKey<Block> EMBERWEED = tag("emberweed_grows_on");
    // Blightwood: #minecraft:dirt, #minecraft:mushroom_grow_block, mycelium and logs
    public static final TagKey<Block> GLOOMCAP = tag("gloomcap_grows_on");
    // Blightwood: the same ground as the Gloomcap (the tag includes #dross:gloomcap_grows_on)
    public static final TagKey<Block> SPOREPOD = tag("sporepod_grows_on");
    // Rimefall: Hoarfrost, snow blocks and #minecraft:dirt
    public static final TagKey<Block> FROSTBLOOM = tag("frostbloom_grows_on");
    // Scar Roots (from the old Nether Scar): nylium, netherrack, Scarred Netherrack and soul soil
    public static final TagKey<Block> SCAR_ROOTS = tag("scar_roots_grow_on");
    // Soulwick (from the old Nether Scar): soul soil and soul sand
    public static final TagKey<Block> SOULWICK = tag("soulwick_grows_on");
    // The Gravecrags: Cragstone, gravel, Duskstone, snow blocks and #minecraft:dirt
    public static final TagKey<Block> CRAG_THISTLE = tag("crag_thistle_grows_on");

    private PlantGround() {}

    private static TagKey<Block> tag(String name)
    {
        return TagKey.create(Registries.BLOCK, ResourceLocation.fromNamespaceAndPath(Dross.MODID, name));
    }
}
