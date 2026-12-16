package com.reg21meme.dross.boss.trickster.home;

import com.reg21meme.dross.dimension.DrossBiomes;
import com.reg21meme.dross.dimension.sites.BossSites;
import com.reg21meme.dross.dimension.sites.BossSitesTuning;
import com.reg21meme.dross.dimension.sites.Patch;
import com.reg21meme.dross.dimension.sites.SiteFinder;
import com.reg21meme.dross.dimension.sites.SiteTerrain;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;

import static com.reg21meme.dross.boss.trickster.home.TricksterFieldTuning.*;

/**
 * The Rotting Field's own fit test for the boss-site planner ({@link BossSites#TRICKSTER_FIELD}, plugged in by
 * {@link TricksterFieldSetup}): where in a Blightwood patch his field goes. The planner gives each group of 3 Blightwood
 * patches one field, in a patch the Rat King's sewer doesn't hold; it's built with the land when its chunks are first made
 * ({@link TricksterFieldStructure}).
 * <p>
 * From the noise alone (through {@link SiteTerrain}: no chunk is touched, the same answer every time, any thread): of the
 * patch's deepest spots, those where every column within {@link TricksterFieldTuning#FIT_RADIUS} is Blightwood and whose land
 * under the footprint differs by at most {@link TricksterFieldTuning#MAX_RELIEF}; the one with the least relief (and its
 * level against the land just outside) wins. Its ground level is the median of the land's heights under the footprint. Its
 * way in faces the side whose land is nearest that level. The smallest form ({@code relaxed}): a smaller disc, more relief.
 */
public final class TricksterFieldFinder implements SiteFinder
{
    public static final TricksterFieldFinder INSTANCE = new TricksterFieldFinder();

    private TricksterFieldFinder() {}

    @Override
    public Optional<Found> find(SiteTerrain terrain, Patch patch, boolean relaxed)
    {
        int radius = relaxed ? RELAXED_FIT_RADIUS : FIT_RADIUS;
        int maxRelief = relaxed ? RELAXED_MAX_RELIEF : MAX_RELIEF;
        int half = TricksterFieldDesigns.WIDTH / 2;
        int top = terrain.heights().getMaxBuildHeight() - 1;
        BlockPos best = null;
        TricksterFieldSite bestSite = null;
        int bestScore = Integer.MAX_VALUE;
        for (BlockPos spot : patch.spots(FINDER_SPOTS, FINDER_SPOT_SPACING))
        {
            int x = spot.getX();
            int z = spot.getZ();
            if (patch.depthAt(x, z) + BossSitesTuning.CELL < radius)
            {
                continue;   // (too near the edge: no need to sample it)
            }
            if (!terrain.discIsBiome(DrossBiomes.BLIGHTWOOD, x, z, radius, BossSitesTuning.DISC_SAMPLE_STEP))
            {
                continue;
            }
            int[] land = land(terrain, x, z, -half, half, -half, half);
            int low = share(land, 0.1D);
            int high = share(land, 0.9D);
            int relief = high - low;
            int ground = share(land, 0.5D);
            if (relief > maxRelief || ground + TricksterFieldDesigns.LAYERS > top)
            {
                continue;
            }
            // its front: the side (south, west, north, east of its middle) whose land past the fence is nearest its level
            Direction front = Direction.SOUTH;
            int frontMiss = Integer.MAX_VALUE;
            for (Direction side : new Direction[] {Direction.SOUTH, Direction.WEST, Direction.NORTH, Direction.EAST})
            {
                int miss = Math.abs(share(strip(terrain, x, z, side), 0.5D) - ground);
                if (miss < frontMiss)
                {
                    frontMiss = miss;
                    front = side;
                }
            }
            int score = 2 * relief + frontMiss;
            if (score < bestScore)
            {
                bestScore = score;
                best = spot;
                bestSite = new TricksterFieldSite(x, z, ground, front);
            }
        }
        return best == null ? Optional.empty() : Optional.of(new Found(best.atY(bestSite.groundY()), bestSite));
    }

    /** The land's quick heights (top blocks) in the box (relative to x, z), every {@link TricksterFieldTuning#FIT_SAMPLE_STEP} blocks, sorted. */
    private static int[] land(SiteTerrain terrain, int x, int z, int dx0, int dx1, int dz0, int dz1)
    {
        List<Integer> heights = new ArrayList<>();
        for (int dx = dx0; dx <= dx1; dx += FIT_SAMPLE_STEP)
        {
            for (int dz = dz0; dz <= dz1; dz += FIT_SAMPLE_STEP)
            {
                heights.add((int) Math.floor(terrain.height(x + dx, z + dz)) - 1);
            }
        }
        return heights.stream().mapToInt(Integer::intValue).sorted().toArray();
    }

    /** The land in the strip past one side of the footprint (its edge to {@link TricksterFieldTuning#FRONT_TO} out, 17 across). */
    private static int[] strip(SiteTerrain terrain, int x, int z, Direction side)
    {
        int s = side.getStepX() + side.getStepZ();      // (-1 or 1)
        boolean alongZ = side.getAxis() == Direction.Axis.Z;
        int a0 = Math.min(s * FRONT_FROM, s * FRONT_TO);
        int a1 = Math.max(s * FRONT_FROM, s * FRONT_TO);
        return alongZ ? land(terrain, x, z, -8, 8, a0, a1) : land(terrain, x, z, a0, a1, -8, 8);
    }

    /** The height this share of the way up the sorted heights. */
    private static int share(int[] sorted, double share)
    {
        return sorted[(int) Math.floor(share * (sorted.length - 1))];
    }
}
