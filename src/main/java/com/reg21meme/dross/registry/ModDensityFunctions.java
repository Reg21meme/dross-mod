package com.reg21meme.dross.registry;

import com.mojang.serialization.MapCodec;
import com.reg21meme.dross.Dross;
import com.reg21meme.dross.dimension.worldgen.HubFalloff;
import com.reg21meme.dross.dimension.worldgen.MinRegionArea;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.levelgen.DensityFunction;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.DeferredHolder;

/** Density function types: new kinds of terrain maths the worldgen JSON can use (data/dross/worldgen/density_function/). */
public final class ModDensityFunctions
{
    public static final DeferredRegister<MapCodec<? extends DensityFunction>> DENSITY_FUNCTION_TYPES =
            DeferredRegister.create(Registries.DENSITY_FUNCTION_TYPE, Dross.MODID);

    // Dimension area: dross:hub_falloff, 1 near the hub at Dross 0, 0 and 0 far away (shapes the land round the hub)
    public static final DeferredHolder<MapCodec<? extends DensityFunction>, MapCodec<? extends DensityFunction>> HUB_FALLOFF =
            DENSITY_FUNCTION_TYPES.register("hub_falloff", HubFalloff.CODEC::codec);

    // Dimension area: dross:min_region_area, a 2D field without its small islands (no small Gravecrags patches)
    public static final DeferredHolder<MapCodec<? extends DensityFunction>, MapCodec<? extends DensityFunction>> MIN_REGION_AREA =
            DENSITY_FUNCTION_TYPES.register("min_region_area", MinRegionArea.CODEC::codec);

    private ModDensityFunctions() {}
}
