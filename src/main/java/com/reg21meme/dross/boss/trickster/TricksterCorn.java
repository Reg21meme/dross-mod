package com.reg21meme.dross.boss.trickster;

import com.reg21meme.dross.registry.ModBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;

/**
 * Raises and clears the Lord of the Flock's fleeting corn ({@link BlightCornBlock}, BOSS_PLAN.md move 4): a disc of
 * three-block stalks round a spot, on about two in three of its columns that have room. A column goes only where its
 * ground is solid and its three blocks are free: air, or (with the mob griefing rule on) soft plants like grass and
 * snow layers; never anything solid, never a block entity, never water. Each column's blocks get a scheduled tick (saved
 * with the chunk) so the corn withers by itself from the disc's edge in; {@link #clear} takes it away at once.
 */
public final class TricksterCorn
{
    /** The ground is looked for this far over and under the spot's height. */
    private static final int SEARCH = 3;

    private TricksterCorn() {}

    /**
     * Raises the corn in a disc of {@code radius} round {@code centre} and returns each column's bottom block. It
     * withers {@code life} ticks from now at the edge, {@link TricksterTuning#CORN_WITHER_SPREAD} ticks later in the middle.
     */
    public static List<BlockPos> raise(ServerLevel level, Vec3 centre, double radius, float density, int life,
                                       RandomSource random)
    {
        boolean plants = level.getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING);
        int r = (int) Math.ceil(radius);
        BlockPos middle = BlockPos.containing(centre);
        List<BlockPos> columns = new ArrayList<>();
        for (int dx = -r; dx <= r; dx++)
        {
            for (int dz = -r; dz <= r; dz++)
            {
                double dist = Math.sqrt(dx * dx + dz * dz);
                if (dist > radius || random.nextFloat() >= density || dist < 1.2D)
                {
                    continue;
                }
                BlockPos bottom = bottomAt(level, middle.getX() + dx, middle.getY(), middle.getZ() + dz, plants);
                if (bottom == null)
                {
                    continue;
                }
                BlockState state = ModBlocks.BLIGHT_CORN.get().defaultBlockState().setValue(BlightCornBlock.FLEETING, true);
                int delay = life + Math.round((float) ((1.0D - dist / radius) * TricksterTuning.CORN_WITHER_SPREAD));
                Block corn = ModBlocks.BLIGHT_CORN.get();
                for (int i = 0; i < TricksterTuning.CORN_HEIGHT; i++)
                {
                    BlockPos at = bottom.above(i);
                    BlightCornBlock.Part part = i == 0 ? BlightCornBlock.Part.BOTTOM
                            : i == TricksterTuning.CORN_HEIGHT - 1 ? BlightCornBlock.Part.TOP : BlightCornBlock.Part.MIDDLE;
                    level.setBlock(at, state.setValue(BlightCornBlock.PART, part), Block.UPDATE_CLIENTS);
                    level.scheduleTick(at, corn, delay);
                }
                columns.add(bottom);
            }
        }
        return columns;
    }

    /** The bottom block for a stalk in this column: solid ground under it and three free blocks, or null. */
    private static BlockPos bottomAt(ServerLevel level, int x, int nearY, int z, boolean plants)
    {
        if (!level.hasChunkAt(new BlockPos(x, nearY, z)))
        {
            return null;
        }
        for (int dy = SEARCH; dy >= -SEARCH; dy--)
        {
            BlockPos at = new BlockPos(x, nearY + dy, z);
            BlockPos below = at.below();
            BlockState ground = level.getBlockState(below);
            if (!ground.isFaceSturdy(level, below, Direction.UP) && !ground.is(net.minecraft.world.level.block.Blocks.FARMLAND))
            {
                continue;
            }
            boolean free = true;
            for (int i = 0; i < TricksterTuning.CORN_HEIGHT && free; i++)
            {
                free = canTake(level, at.above(i), plants);
            }
            if (free)
            {
                return at;
            }
        }
        return null;
    }

    /** True if a stalk's block may go here: air, or a soft plant when {@code plants}; never a liquid or a block entity. */
    private static boolean canTake(ServerLevel level, BlockPos pos, boolean plants)
    {
        BlockState state = level.getBlockState(pos);
        if (!state.getFluidState().isEmpty() || state.hasBlockEntity())
        {
            return false;
        }
        return state.isAir() || plants && state.canBeReplaced() && !state.liquid();
    }

    /** True if this column's bottom is still a fleeting stalk. */
    public static boolean stands(ServerLevel level, BlockPos bottom)
    {
        BlockState state = level.getBlockState(bottom);
        return state.is(ModBlocks.BLIGHT_CORN.get()) && state.getValue(BlightCornBlock.FLEETING);
    }

    /** One stalk withers (its whole column goes, with a puff of its own leaves); now and then it rustles. */
    static void wither(ServerLevel level, BlockPos pos, BlockState state, RandomSource random)
    {
        BlightCornBlock.Part part = state.getValue(BlightCornBlock.PART);
        BlockPos bottom = pos.below(part.ordinal());
        BlockState air = net.minecraft.world.level.block.Blocks.AIR.defaultBlockState();
        for (int i = 0; i < TricksterTuning.CORN_HEIGHT; i++)
        {
            BlockPos at = bottom.above(i);
            BlockState there = level.getBlockState(at);
            if (there.is(ModBlocks.BLIGHT_CORN.get()) && there.getValue(BlightCornBlock.FLEETING))
            {
                level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, there), at.getX() + 0.5D, at.getY() + 0.5D,
                        at.getZ() + 0.5D, 3, 0.2D, 0.3D, 0.2D, 0.02D);
                level.setBlock(at, air, Block.UPDATE_ALL);
            }
        }
        if (random.nextInt(8) == 0)
        {
            Vec3 at = Vec3.atBottomCenterOf(bottom);
            TricksterNoise.bossAt(level, at, "corn_wither", 0.8F, 0.9F + random.nextFloat() * 0.2F);
        }
    }

    /** Takes every fleeting stalk of these columns away at once (he died, was reset or the fight ended). */
    public static void clear(ServerLevel level, List<BlockPos> bottoms)
    {
        for (BlockPos bottom : bottoms)
        {
            if (!level.hasChunkAt(bottom))
            {
                continue;
            }
            for (int i = 0; i < TricksterTuning.CORN_HEIGHT; i++)
            {
                BlockPos at = bottom.above(i);
                BlockState there = level.getBlockState(at);
                if (there.is(ModBlocks.BLIGHT_CORN.get()) && there.getValue(BlightCornBlock.FLEETING))
                {
                    level.setBlock(at, net.minecraft.world.level.block.Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
                }
            }
        }
    }
}
