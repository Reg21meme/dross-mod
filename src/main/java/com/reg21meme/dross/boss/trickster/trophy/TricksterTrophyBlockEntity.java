package com.reg21meme.dross.boss.trickster.trophy;

import com.reg21meme.dross.registry.ModBlockEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import software.bernie.geckolib.animatable.GeoBlockEntity;
import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.core.animation.AnimatableManager;
import software.bernie.geckolib.util.GeckoLibUtil;

/**
 * The block entity of a Lord of the Flock trophy: GeckoLib draws its figure through it (a still, baked model: no
 * animation).
 * Everything else (design, facing) is in the block state, so it saves nothing of its own. Drawn by
 * {@code boss.trickster.trophy.client.TricksterTrophyBlockRenderer}.
 */
public class TricksterTrophyBlockEntity extends BlockEntity implements GeoBlockEntity
{
    private final AnimatableInstanceCache animationCache = GeckoLibUtil.createInstanceCache(this);

    public TricksterTrophyBlockEntity(BlockPos pos, BlockState state)
    {
        super(ModBlockEntities.TRICKSTER_TROPHY.get(), pos, state);
    }

    /** Its design (1 to 5). */
    public int design()
    {
        BlockState state = this.getBlockState();
        return state.hasProperty(TricksterTrophyBlock.DESIGN) ? state.getValue(TricksterTrophyBlock.DESIGN) : 1;
    }

    /** The figure always stays inside its own block. */
    @Override
    public AABB getRenderBoundingBox()
    {
        return new AABB(this.getBlockPos());
    }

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
}
