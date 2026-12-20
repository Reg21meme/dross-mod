package com.reg21meme.dross.dimension.worldgen;

import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.ArrayDeque;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.util.KeyDispatchDataCodec;
import net.minecraft.world.level.levelgen.DensityFunction;

/**
 * Density function type {@code dross:min_region_area}: a 2D field with its small "islands" taken out. Used for the
 * Gravecrags' climate noise, so no tiny patch of Gravecrags (and no little rocky bump where one would have been) ever
 * generates: the biome and the mountain's uplift both read this value.
 * <p>
 * Where the {@code argument} (the raw field) is below {@code threshold} nothing changes. Where it is at or above, the
 * column lies in a connected region of land above the threshold (one Gravecrags region); if that region is smaller than
 * {@code min_area} blocks squared, the value is cut down to just under the threshold ({@code threshold -
 * floor_below}), so the place is no longer in the region and the land there is just the foothill it would be at the
 * region's edge. Bigger regions are left exactly as they are.
 * <p>
 * How the region's size is found: a square grid of sample points {@code cell} blocks apart; a point is "inside" if the
 * raw field there is at or above the threshold; the inside points are joined to their eight neighbours; a flood fill from
 * a point stops as soon as it has seen {@code min_area / cell^2} points (a big region) or runs out (a small one), so
 * even a huge mountain range costs only a few hundred samples. Every point the fill visited is remembered (with its
 * answer), per function instance, in a thread-safe map: world generation uses it from many threads and the answer
 * depends only on the field, so two threads working it out at once both get the same result. A column takes the
 * answer of the four grid points round it: it is in a big region if any of them is inside and in a big region.
 * <p>
 * Who shares the cache: the game makes a new copy of this function (through {@link #mapAll}) for every chunk it
 * generates, and for every place the function is used in; copies of the same world must share one cache or every chunk
 * would measure its region again, but copies for other world seeds must not (the same function is wired for every seed
 * the game, or a test, uses). The copies therefore find their cache by a "fingerprint" of the world: the raw field's value
 * at a few fixed far-away points, which depend on the seed; the caches of the last few worlds are kept.
 *
 * <pre>{"type": "dross:min_region_area", "argument": "dross:climate/mountain_raw", "threshold": 0.3486,
 *  "floor_below": 0.0003, "min_area": 90000.0, "cell": 16}</pre>
 */
public final class MinRegionArea implements DensityFunction
{
    private static final int MAX_CELL = 256;
    /** When the answer cache holds this many points it's emptied (the answers come back as they're needed again). */
    private static final int MAX_CACHED = 200_000;
    /** How many worlds' caches are kept (the least recently used goes first). */
    private static final int MAX_WORLDS = 4;
    /** Where the raw field is read to tell worlds apart (multiples of 4: the game's caches read quart positions). */
    private static final int[][] FINGERPRINT_POINTS = {{31264, -17984}, {-48256, 9732}, {5504, 70208}, {-96000, -33336}, {12, 8}, {-20156, 40424}};
    private static final Map<CacheKey, ConcurrentHashMap<Long, Byte>> WORLDS = new LinkedHashMap<>(8, 0.75F, true)
    {
        @Override
        protected boolean removeEldestEntry(Map.Entry<CacheKey, ConcurrentHashMap<Long, Byte>> eldest)
        {
            return size() > MAX_WORLDS;
        }
    };

    /** A world (its fingerprint) and this function's settings. */
    private record CacheKey(long fingerprint, double threshold, int cell, int minPoints) {}

    private static final byte BELOW = 1;
    private static final byte SMALL = 2;
    private static final byte BIG = 3;

    private static final MapCodec<MinRegionArea> DATA_CODEC = RecordCodecBuilder.<MinRegionArea>mapCodec(instance -> instance.group(
            DensityFunction.HOLDER_HELPER_CODEC.fieldOf("argument").forGetter(f -> f.argument),
            Codec.DOUBLE.fieldOf("threshold").forGetter(f -> f.threshold),
            Codec.doubleRange(0.0D, 1.0D).fieldOf("floor_below").forGetter(f -> f.floorBelow),
            Codec.doubleRange(1.0D, 1.0E9D).fieldOf("min_area").forGetter(f -> f.minArea),
            Codec.intRange(1, MAX_CELL).fieldOf("cell").forGetter(f -> f.cell)
    ).apply(instance, MinRegionArea::new)).flatXmap(MinRegionArea::check, MinRegionArea::check);

    /** Registered as {@code dross:min_region_area} in {@code registry/ModDensityFunctions}. */
    public static final KeyDispatchDataCodec<MinRegionArea> CODEC = KeyDispatchDataCodec.of(DATA_CODEC);

    private static DataResult<MinRegionArea> check(MinRegionArea f)
    {
        // The grid points are on multiples of the cell size; the game's caches look at multiples of 4, so a multiple of 4
        // keeps every instance seeing the same values at the same points.
        return f.cell % 4 == 0 ? DataResult.success(f)
                : DataResult.error(() -> "dross:min_region_area's cell (" + f.cell + ") must be a multiple of 4");
    }

    private final DensityFunction argument;
    private final double threshold;
    private final double floorBelow;
    private final double minArea;
    private final int cell;
    /** How many grid points a region needs to count as big. */
    private final int minPoints;
    /** Grid point (packed x and z indices) to {@link #BELOW}, {@link #SMALL} or {@link #BIG}; found on first use. */
    private volatile ConcurrentHashMap<Long, Byte> knownPoints;

    public MinRegionArea(DensityFunction argument, double threshold, double floorBelow, double minArea, int cell)
    {
        this.argument = argument;
        this.threshold = threshold;
        this.floorBelow = floorBelow;
        this.minArea = minArea;
        this.cell = cell;
        this.minPoints = Math.max(1, (int) Math.ceil(minArea / ((double) cell * cell)));
    }

    @Override
    public double compute(FunctionContext context)
    {
        double value = argument.compute(context);
        if (value < threshold)
        {
            return value;
        }
        return inBigRegion(context.blockX(), context.blockZ()) ? value : Math.min(value, threshold - floorBelow);
    }

    /** True if the column belongs to a region of at least {@code min_area}, judged by the grid points round it. */
    boolean inBigRegion(int x, int z)
    {
        int i0 = Math.floorDiv(x, cell);
        int j0 = Math.floorDiv(z, cell);
        for (int di = 0; di <= 1; di++)
        {
            for (int dj = 0; dj <= 1; dj++)
            {
                if (status(i0 + di, j0 + dj) == BIG)
                {
                    return true;
                }
            }
        }
        return false;
    }

    /** This world's cache (shared with every other copy of this function for the same world). */
    private ConcurrentHashMap<Long, Byte> known()
    {
        ConcurrentHashMap<Long, Byte> found = knownPoints;
        if (found == null)
        {
            long fingerprint = 1125899906842597L;
            for (int[] point : FINGERPRINT_POINTS)
            {
                fingerprint = 31L * fingerprint + Double.doubleToLongBits(argument.compute(new SinglePointContext(point[0], 0, point[1])));
            }
            CacheKey key = new CacheKey(fingerprint, threshold, cell, minPoints);
            synchronized (WORLDS)
            {
                found = WORLDS.computeIfAbsent(key, k -> new ConcurrentHashMap<>());
            }
            knownPoints = found;
        }
        return found;
    }

    /** The raw field at a grid point. */
    private double sample(int i, int j)
    {
        return argument.compute(new SinglePointContext(i * cell, 0, j * cell));
    }

    private static long key(int i, int j)
    {
        return ((long) i << 32) | (j & 0xFFFFFFFFL);
    }

    private byte status(int i, int j)
    {
        ConcurrentHashMap<Long, Byte> known = known();
        Byte cached = known.get(key(i, j));
        if (cached != null)
        {
            return cached;
        }
        if (sample(i, j) < threshold)
        {
            known.put(key(i, j), BELOW);
            return BELOW;
        }
        return flood(i, j);
    }

    /** Works out the size of the region the inside point (i, j) belongs to and records the answer for every point it saw. */
    private byte flood(int startI, int startJ)
    {
        ConcurrentHashMap<Long, Byte> known = known();
        if (known.size() > MAX_CACHED)
        {
            known.clear();
        }
        Map<Long, Boolean> seen = new HashMap<>();      // grid points looked at: true = inside, false = below
        ArrayDeque<int[]> queue = new ArrayDeque<>();
        seen.put(key(startI, startJ), true);
        queue.add(new int[] {startI, startJ});
        int inside = 1;
        boolean big = inside >= minPoints;
        while (!big && !queue.isEmpty())
        {
            int[] p = queue.poll();
            for (int di = -1; di <= 1 && !big; di++)
            {
                for (int dj = -1; dj <= 1 && !big; dj++)
                {
                    if (di == 0 && dj == 0)
                    {
                        continue;
                    }
                    int ni = p[0] + di;
                    int nj = p[1] + dj;
                    long k = key(ni, nj);
                    if (seen.containsKey(k))
                    {
                        continue;
                    }
                    Byte cached = known.get(k);
                    if (cached != null && cached != BELOW)
                    {
                        // Next to a point whose region has been measured already: it is the same region.
                        record(known, seen, cached == BIG);
                        return cached;
                    }
                    boolean in = cached == null ? sample(ni, nj) >= threshold : false;
                    seen.put(k, in);
                    if (in)
                    {
                        inside++;
                        queue.add(new int[] {ni, nj});
                        big = inside >= minPoints;
                    }
                }
            }
        }
        record(known, seen, big);
        return big ? BIG : SMALL;
    }

    private static void record(ConcurrentHashMap<Long, Byte> known, Map<Long, Boolean> seen, boolean big)
    {
        for (Map.Entry<Long, Boolean> e : seen.entrySet())
        {
            known.put(e.getKey(), e.getValue() ? (big ? BIG : SMALL) : BELOW);
        }
    }

    @Override
    public void fillArray(double[] array, ContextProvider provider)
    {
        provider.fillAllDirectly(array, this);
    }

    @Override
    public DensityFunction mapAll(Visitor visitor)
    {
        return visitor.apply(new MinRegionArea(argument.mapAll(visitor), threshold, floorBelow, minArea, cell));
    }

    @Override
    public double minValue()
    {
        return Math.min(argument.minValue(), threshold - floorBelow);
    }

    @Override
    public double maxValue()
    {
        return argument.maxValue();
    }

    @Override
    public KeyDispatchDataCodec<? extends DensityFunction> codec()
    {
        return CODEC;
    }
}
