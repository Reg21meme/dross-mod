package com.reg21meme.dross.registry;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.boss.trophy.ColossusTrophyBlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.minecraft.core.registries.BuiltInRegistries;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.minecraft.core.registries.Registries;

public final class ModBlockEntities
{
    public static final DeferredRegister<BlockEntityType<?>> BLOCK_ENTITIES = DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, Dross.MODID);

    // Boss area: the Cinder Colossus trophy (draws the lava bands running down it; the other trophies are plain
    // blocks, their figures baked block models, December 26, 2026)
    @SuppressWarnings("DataFlowIssue") // vanilla's builder takes a null data-fixer type
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<ColossusTrophyBlockEntity>> COLOSSUS_TROPHY = BLOCK_ENTITIES.register("colossus_trophy",
            () -> BlockEntityType.Builder.of(ColossusTrophyBlockEntity::new, ModBlocks.COLOSSUS_TROPHY.get()).build(null));

    private ModBlockEntities() {}
}
