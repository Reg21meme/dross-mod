package com.reg21meme.dross.boss.trophy;

import com.reg21meme.dross.registry.ModBlockEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The block entity of a Cinder Colossus trophy: only there so the lava bands running down its streams can be drawn
 * every frame ({@code boss.trophy.client.ColossusTrophyFlowRenderer}); the figure itself is its block model. Everything
 * (design, facing) is in the block state, so it saves nothing of its own.
 */
public class ColossusTrophyBlockEntity extends BlockEntity
{
    public ColossusTrophyBlockEntity(BlockPos pos, BlockState state)
    {
        super(ModBlockEntities.COLOSSUS_TROPHY.get(), pos, state);
    }

    /** Its design (1 to 5). */
    public int design()
    {
        BlockState state = this.getBlockState();
        return state.hasProperty(ColossusTrophyBlock.DESIGN) ? state.getValue(ColossusTrophyBlock.DESIGN) : 1;
    }
}
