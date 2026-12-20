package com.reg21meme.dross.boss.trickster;

import com.reg21meme.dross.Dross;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.TagKey;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.List;

/**
 * A wild Plague Crow's look round for somewhere high to sit (the user, November 29, 2026: "make it go on top of mushroom
 * caps and tree branches, or at the edge of the top of those mushroom caps and trees, to hang out"), spread over ticks
 * ({@link TricksterTuning#WILD_CROW_PERCH_COLUMNS} columns a tick, never loading a chunk). A perch is the top block of
 * a column that's in {@code #dross:plague_crow_perches} (leaves, logs, the giant mushrooms' caps: Minecraft's and
 * Blightwood's Blightcaps), or a branch (a log under a tree's top with air over it and on at least {@link
 * TricksterTuning#WILD_CROW_BRANCH_OPEN} sides); always with room over it for the crow. A top with open air beside it
 * (the rim of a cap, the edge of a canopy) is an edge, which it likes above all.
 */
final class CrowPerchSearch
{
    /** What it's looking for one for. */
    enum Purpose
    {
        /** Just to sit up high. */
        HANGOUT,
        /** Scared off by a player (somewhere away from them). */
        SCARED,
        /** To put its loot down on. */
        STASH
    }

    /** Blocks it perches on the top of. */
    static final TagKey<Block> PERCHES = TagKey.create(Registries.BLOCK, ResourceLocation.fromNamespaceAndPath(Dross.MODID, "plague_crow_perches"));

    /** A perch: the block it stands on, its open side (an edge's or a branch's; null: none), and how good it is. */
    record Perch(BlockPos block, @Nullable Direction open, double score)
    {
        /** Where its feet go: on top, a little towards an edge's open side. */
        Vec3 landing()
        {
            double off = this.open != null ? TricksterTuning.WILD_CROW_EDGE_OFFSET : 0.0D;
            int ox = this.open != null ? this.open.getStepX() : 0;
            int oz = this.open != null ? this.open.getStepZ() : 0;
            return new Vec3(this.block.getX() + 0.5D + ox * off, this.block.getY() + 1.0D,
                    this.block.getZ() + 0.5D + oz * off);
        }
    }

    final Purpose purpose;
    private final BlockPos centre;
    private final double feetY;
    @Nullable
    private final Vec3 avoid;
    @Nullable
    private final BlockPos current;
    private final int side;
    private int next;
    private final List<Perch> best = new ArrayList<>();

    /**
     * @param avoid   somewhere to keep away from (whoever scared it), or null
     * @param current its perch now (it goes somewhere else), or null
     */
    CrowPerchSearch(Purpose purpose, Vec3 from, @Nullable Vec3 avoid, @Nullable BlockPos current)
    {
        this.purpose = purpose;
        this.centre = BlockPos.containing(from);
        this.feetY = from.y;
        this.avoid = avoid;
        this.current = current;
        this.side = TricksterTuning.WILD_CROW_PERCH_RADIUS * 2 + 1;
    }

    /** Looks at the next columns; true once it has looked at them all. */
    boolean step(Level level, RandomSource random)
    {
        int r = TricksterTuning.WILD_CROW_PERCH_RADIUS;
        int total = this.side * this.side;
        for (int n = 0; n < TricksterTuning.WILD_CROW_PERCH_COLUMNS && this.next < total; n++, this.next++)
        {
            int dx = this.next % this.side - r;
            int dz = this.next / this.side - r;
            if (dx * dx + dz * dz <= r * r)
            {
                this.column(level, random, this.centre.getX() + dx, this.centre.getZ() + dz);
            }
        }
        return this.next >= total;
    }

    /** The best perches found, best first. */
    List<Perch> best()
    {
        return this.best;
    }

    private void column(Level level, RandomSource random, int x, int z)
    {
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos(x, this.centre.getY(), z);
        if (!level.isLoaded(m))
        {
            return;                                   // (never loads a chunk)
        }
        int top = level.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z) - 1;
        int highest = (int) Math.floor(this.feetY) + TricksterTuning.WILD_CROW_PERCH_RISE;
        int lowest = (int) Math.floor(this.feetY) - TricksterTuning.WILD_CROW_PERCH_DROP;
        m.setY(top);
        BlockState state = level.getBlockState(m);
        if (top <= highest && top >= lowest && state.is(PERCHES) && roomOver(level, m))
        {
            this.consider(level, random, m.immutable(), state, false);
        }
        if (!state.is(BlockTags.LEAVES) && !state.is(BlockTags.LOGS))
        {
            return;                                   // (branches only under a tree's top)
        }
        for (int d = 1; d <= TricksterTuning.WILD_CROW_BRANCH_DEPTH; d++)
        {
            int y = top - d;
            if (y < lowest)
            {
                break;
            }
            if (y > highest)
            {
                continue;
            }
            m.setY(y);
            BlockState s = level.getBlockState(m);
            if (s.is(BlockTags.LOGS) && roomOver(level, m) && openSides(level, m).size() >= TricksterTuning.WILD_CROW_BRANCH_OPEN)
            {
                this.consider(level, random, m.immutable(), s, true);
                break;
            }
        }
    }

    private void consider(Level level, RandomSource random, BlockPos block, BlockState state, boolean branch)
    {
        double dx = block.getX() + 0.5D - (this.centre.getX() + 0.5D);
        double dz = block.getZ() + 0.5D - (this.centre.getZ() + 0.5D);
        double dist = Math.sqrt(dx * dx + dz * dz);
        if (this.current != null && block.distSqr(this.current) < TricksterTuning.WILD_CROW_PERCH_MOVE_MIN
                * TricksterTuning.WILD_CROW_PERCH_MOVE_MIN)
        {
            return;
        }
        double away = 0.0D;
        if (this.avoid != null)
        {
            double ax = block.getX() + 0.5D - this.avoid.x;
            double az = block.getZ() + 0.5D - this.avoid.z;
            away = Math.sqrt(ax * ax + az * az);
            if (away < TricksterTuning.WILD_CROW_SCARED_CLEAR)
            {
                return;
            }
        }
        List<Direction> open = openSides(level, block);
        Direction side = open.isEmpty() ? null : open.get(random.nextInt(open.size()));
        boolean cap = !state.is(BlockTags.LEAVES) && !state.is(BlockTags.LOGS);
        double height = Math.min(Math.max(block.getY() + 1.0D - this.feetY, 0.0D), TricksterTuning.WILD_CROW_HEIGHT_CAP);
        double score = height * TricksterTuning.WILD_CROW_HEIGHT_WEIGHT
                - dist * TricksterTuning.WILD_CROW_DISTANCE_WEIGHT
                + Math.min(away, TricksterTuning.WILD_CROW_PERCH_RADIUS) * TricksterTuning.WILD_CROW_AWAY_WEIGHT
                + random.nextDouble() * TricksterTuning.WILD_CROW_PERCH_JITTER;
        if (branch)
        {
            score += TricksterTuning.WILD_CROW_BRANCH_BONUS;
        }
        else
        {
            score += (side != null ? TricksterTuning.WILD_CROW_EDGE_BONUS : 0.0D) + (cap ? TricksterTuning.WILD_CROW_CAP_BONUS : 0.0D);
        }
        Perch perch = new Perch(block, side, score);
        int i = 0;
        while (i < this.best.size() && this.best.get(i).score() >= score)
        {
            i++;
        }
        if (i < TricksterTuning.WILD_CROW_PERCH_KEEP)
        {
            this.best.add(i, perch);
            if (this.best.size() > TricksterTuning.WILD_CROW_PERCH_KEEP)
            {
                this.best.remove(this.best.size() - 1);
            }
        }
    }

    /** Room for a crow over {@code block}: nothing solid and no water or lava in the block above it. */
    static boolean roomOver(BlockGetter level, BlockPos block)
    {
        return empty(level, block.above());
    }

    /** Nothing it would bump into there (air, a flower, snow's thin layer...) and no fluid. */
    static boolean empty(BlockGetter level, BlockPos pos)
    {
        BlockState s = level.getBlockState(pos);
        return s.getCollisionShape(level, pos).isEmpty() && s.getFluidState().isEmpty();
    }

    /** The sides of {@code block} with open air beside it (an edge's, a branch's). */
    static List<Direction> openSides(BlockGetter level, BlockPos block)
    {
        List<Direction> open = new ArrayList<>(4);
        for (Direction d : Direction.Plane.HORIZONTAL)
        {
            if (empty(level, block.relative(d)))
            {
                open.add(d);
            }
        }
        return open;
    }
}
