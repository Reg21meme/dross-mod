package com.reg21meme.dross.boss.trickster;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.RandomSource;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

import javax.annotation.Nullable;

/**
 * {@code dross:blight_corn}: a dead, rotting corn stalk three blocks tall (BOSS_PLAN.md, move 4 and the Rotting Field),
 * one block of it a {@link #PART} (bottom, middle, top). You push straight through it, like tall grass (no collision).
 * <ul>
 *   <li><b>Fleeting</b> ({@link #FLEETING} true): the corn the Lord of the Flock raises round his target. It withers away
 *       on a scheduled block tick ({@link TricksterCorn} sets each column's own, edge first); scheduled ticks are saved
 *       with the chunk, so a reloaded chunk still withers it, and a random tick sets one again if it was ever lost, so a
 *       stalk can never stay for good. It has no outline (you can't click it, so a blow at him standing in it passes
 *       through), and drops nothing.</li>
 *   <li><b>Permanent</b> (false): the home field's crop and the creative tab's one: it stays, has a slim outline you can
 *       break by hand, and drops nothing either.</li>
 * </ul>
 * Never a block entity, never in water.
 */
public class BlightCornBlock extends Block
{
    /** Which block of its stalk this is. */
    public enum Part implements StringRepresentable
    {
        BOTTOM("bottom"), MIDDLE("middle"), TOP("top");

        private final String name;

        Part(String name)
        {
            this.name = name;
        }

        @Override
        public String getSerializedName()
        {
            return this.name;
        }
    }

    public static final EnumProperty<Part> PART = EnumProperty.create("part", Part.class);
    public static final BooleanProperty FLEETING = BooleanProperty.create("fleeting");
    /** A permanent stalk's outline (slim: the stalk itself), so it can be broken and pointed at. */
    private static final VoxelShape STALK = Block.box(5.0D, 0.0D, 5.0D, 11.0D, 16.0D, 11.0D);
    /** A random tick that finds a fleeting stalk with no countdown starts one this long (a lost one only). */
    private static final int LOST_COUNTDOWN = 100;

    public BlightCornBlock()
    {
        super(BlockBehaviour.Properties.of()
                .mapColor(MapColor.COLOR_BROWN)
                .noCollission()
                .noOcclusion()
                .instabreak()
                .randomTicks()
                .noLootTable()
                .pushReaction(PushReaction.DESTROY)
                .isValidSpawn((state, level, pos, type) -> false)
                .sound(SoundType.GRASS));
        this.registerDefaultState(this.stateDefinition.any().setValue(PART, Part.BOTTOM).setValue(FLEETING, false));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder)
    {
        builder.add(PART, FLEETING);
    }

    // ---------------------------------------------------------------- shape

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context)
    {
        return state.getValue(FLEETING) ? Shapes.empty() : STALK;
    }

    @Override
    public VoxelShape getCollisionShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context)
    {
        return Shapes.empty();
    }

    // ---------------------------------------------------------------- standing

    /** The bottom stands on solid ground (farmland, dirt and the like count); the others on the part below. */
    @Override
    public boolean canSurvive(BlockState state, LevelReader level, BlockPos pos)
    {
        BlockPos below = pos.below();
        BlockState under = level.getBlockState(below);
        return switch (state.getValue(PART))
        {
            case BOTTOM -> under.isFaceSturdy(level, below, Direction.UP) || under.is(Blocks.FARMLAND)
                    || under.is(BlockTags.DIRT);
            case MIDDLE -> under.is(this) && under.getValue(PART) == Part.BOTTOM;
            case TOP -> under.is(this) && under.getValue(PART) == Part.MIDDLE;
        };
    }

    @Override
    public BlockState updateShape(BlockState state, Direction direction, BlockState neighbor, LevelAccessor level,
                                  BlockPos pos, BlockPos neighborPos)
    {
        if (direction.getAxis() == Direction.Axis.Y && !this.canSurvive(state, level, pos))
        {
            return Blocks.AIR.defaultBlockState();
        }
        return super.updateShape(state, direction, neighbor, level, pos, neighborPos);
    }

    /** Placed by hand (the creative tab's): the bottom of a whole stalk, if there's room for all three. */
    @Override
    @Nullable
    public BlockState getStateForPlacement(BlockPlaceContext context)
    {
        BlockPos pos = context.getClickedPos();
        Level level = context.getLevel();
        if (pos.getY() >= level.getMaxBuildHeight() - TricksterTuning.CORN_HEIGHT)
        {
            return null;
        }
        for (int i = 1; i < TricksterTuning.CORN_HEIGHT; i++)
        {
            if (!level.getBlockState(pos.above(i)).canBeReplaced(context))
            {
                return null;
            }
        }
        BlockState state = this.defaultBlockState();
        return this.canSurvive(state, level, pos) ? state : null;
    }

    @Override
    public void setPlacedBy(Level level, BlockPos pos, BlockState state, @Nullable LivingEntity placer, ItemStack stack)
    {
        if (state.getValue(PART) == Part.BOTTOM)
        {
            level.setBlock(pos.above(), state.setValue(PART, Part.MIDDLE), Block.UPDATE_ALL);
            level.setBlock(pos.above(2), state.setValue(PART, Part.TOP), Block.UPDATE_ALL);
        }
    }

    // ---------------------------------------------------------------- withering

    /** Its countdown ran out: the whole stalk goes. */
    @Override
    public void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random)
    {
        if (state.getValue(FLEETING))
        {
            TricksterCorn.wither(level, pos, state, random);
        }
    }

    /** A safety net: a fleeting stalk with no countdown gets one. */
    @Override
    public void randomTick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random)
    {
        if (state.getValue(FLEETING) && !level.getBlockTicks().hasScheduledTick(pos, this))
        {
            level.scheduleTick(pos, this, LOST_COUNTDOWN);
        }
    }
}
