package com.reg21meme.dross;

import com.mojang.logging.LogUtils;
import com.reg21meme.dross.registry.ModBlockEntities;
import com.reg21meme.dross.registry.ModBlocks;
import com.reg21meme.dross.registry.ModCreativeTabs;
import com.reg21meme.dross.registry.ModDensityFunctions;
import com.reg21meme.dross.registry.ModEffects;
import com.reg21meme.dross.registry.ModEntities;
import com.reg21meme.dross.registry.ModFeatures;
import com.reg21meme.dross.registry.ModItems;
import com.reg21meme.dross.registry.ModLootModifiers;
import com.reg21meme.dross.registry.ModParticles;
import com.reg21meme.dross.registry.ModPlacementModifiers;
import com.reg21meme.dross.registry.ModSounds;
import com.reg21meme.dross.registry.ModStructures;
import com.reg21meme.dross.registry.ModTreeDecorators;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.config.ModConfig;
import org.slf4j.Logger;

// The value here must match the mod_id in gradle.properties (which fills in META-INF/neoforge.mods.toml)
@Mod(Dross.MODID)
public class Dross
{
    public static final String MODID = "dross";
    private static final Logger LOGGER = LogUtils.getLogger();

    // NeoForge hands the mod its own event bus and container.
    public Dross(IEventBus modEventBus, ModContainer modContainer)
    {
        ModBlocks.BLOCKS.register(modEventBus);
        ModItems.ITEMS.register(modEventBus);
        ModEntities.ENTITY_TYPES.register(modEventBus);
        ModParticles.PARTICLE_TYPES.register(modEventBus);
        ModCreativeTabs.CREATIVE_TABS.register(modEventBus);
        ModLootModifiers.LOOT_MODIFIERS.register(modEventBus);
        ModSounds.SOUND_EVENTS.register(modEventBus);
        ModBlockEntities.BLOCK_ENTITIES.register(modEventBus);
        ModTreeDecorators.TREE_DECORATORS.register(modEventBus);
        ModDensityFunctions.DENSITY_FUNCTION_TYPES.register(modEventBus);
        ModFeatures.FEATURES.register(modEventBus);
        ModPlacementModifiers.PLACEMENT_MODIFIERS.register(modEventBus);
        ModEffects.MOB_EFFECTS.register(modEventBus);
        ModStructures.STRUCTURE_TYPES.register(modEventBus);
        ModStructures.STRUCTURE_PIECES.register(modEventBus);
        ModStructures.STRUCTURE_PLACEMENTS.register(modEventBus);
        ModStructures.STRUCTURE_PROCESSORS.register(modEventBus);
        modContainer.registerConfig(ModConfig.Type.COMMON, DrossConfig.SPEC, "dross-common.toml");

        LOGGER.info("Dross is loading");
    }
}
