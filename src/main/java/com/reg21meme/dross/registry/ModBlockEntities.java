package com.reg21meme.dross.registry;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.boss.huntsman.trophy.HuntsmanTrophyBlockEntity;
import com.reg21meme.dross.boss.ratking.trophy.RatKingTrophyBlockEntity;
import com.reg21meme.dross.boss.trophy.ColossusTrophyBlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.minecraft.core.registries.BuiltInRegistries;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.minecraft.core.registries.Registries;

public final class ModBlockEntities
{
    public static final DeferredRegister<BlockEntityType<?>> BLOCK_ENTITIES = DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, Dross.MODID);

    // Boss area: the Cinder Colossus trophy (holds its GeckoLib figure)
    @SuppressWarnings("DataFlowIssue") // vanilla's builder takes a null data-fixer type
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<ColossusTrophyBlockEntity>> COLOSSUS_TROPHY = BLOCK_ENTITIES.register("colossus_trophy",
            () -> BlockEntityType.Builder.of(ColossusTrophyBlockEntity::new, ModBlocks.COLOSSUS_TROPHY.get()).build(null));

    // Boss area: the Rat King trophy (holds its GeckoLib figure)
    @SuppressWarnings("DataFlowIssue") // vanilla's builder takes a null data-fixer type
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<RatKingTrophyBlockEntity>> RAT_KING_TROPHY = BLOCK_ENTITIES.register("rat_king_trophy",
            () -> BlockEntityType.Builder.of(RatKingTrophyBlockEntity::new, ModBlocks.RAT_KING_TROPHY.get()).build(null));

    // Boss area: the Huntsman trophy (holds its GeckoLib figure)
    @SuppressWarnings("DataFlowIssue") // vanilla's builder takes a null data-fixer type
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<HuntsmanTrophyBlockEntity>> HUNTSMAN_TROPHY = BLOCK_ENTITIES.register("huntsman_trophy",
            () -> BlockEntityType.Builder.of(HuntsmanTrophyBlockEntity::new, ModBlocks.HUNTSMAN_TROPHY.get()).build(null));

    // Boss area: the Emberdactyl trophy (holds its GeckoLib figure)
    @SuppressWarnings("DataFlowIssue") // vanilla's builder takes a null data-fixer type
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<com.reg21meme.dross.boss.emberdactyl.trophy.EmberTrophyBlockEntity>> EMBERDACTYL_TROPHY =
            BLOCK_ENTITIES.register("emberdactyl_trophy", () -> BlockEntityType.Builder.of(
                    com.reg21meme.dross.boss.emberdactyl.trophy.EmberTrophyBlockEntity::new, ModBlocks.EMBERDACTYL_TROPHY.get()).build(null));
    // Boss area: the Lord of the Flock trophy's block entity (GeckoLib draws its baked figure)
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<com.reg21meme.dross.boss.trickster.trophy.TricksterTrophyBlockEntity>> TRICKSTER_TROPHY =
            BLOCK_ENTITIES.register("trickster_trophy", () -> BlockEntityType.Builder.of(
                    com.reg21meme.dross.boss.trickster.trophy.TricksterTrophyBlockEntity::new, ModBlocks.TRICKSTER_TROPHY.get()).build(null));

    private ModBlockEntities() {}
}
