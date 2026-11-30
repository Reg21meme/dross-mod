package com.reg21meme.dross.boss.ratking;

import java.util.ArrayList;
import java.util.List;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;

/**
 * How many rats (both kinds) are near a spot, for the cap on rats spawning on the land ({@link RatKingTuning#RAT_SURFACE_LIMIT},
 * asked by {@link RatKingEvents#checkRatSpawnRules}). The rats' positions are gathered once a tick (a spawn pass asks
 * many times in one tick), like the Silverwood Forest's monster limit.
 */
public final class RatSurfaceLimit
{
    private static long countedAt = Long.MIN_VALUE;
    private static ServerLevel countedIn;
    private static final List<double[]> RATS = new ArrayList<>();

    private RatSurfaceLimit() {}

    /** How many rats are within {@link RatKingTuning#RAT_SURFACE_RADIUS} blocks (sideways) of (x, z) in this level. */
    public static int nearby(ServerLevel level, double x, double z)
    {
        long now = level.getGameTime();
        if (now != countedAt || level != countedIn)
        {
            countedAt = now;
            countedIn = level;
            RATS.clear();
            for (Entity e : level.getAllEntities())
            {
                if (e instanceof Rat && e.isAlive())
                {
                    RATS.add(new double[] {e.getX(), e.getZ()});
                }
            }
        }
        double r2 = (double) RatKingTuning.RAT_SURFACE_RADIUS * RatKingTuning.RAT_SURFACE_RADIUS;
        int n = 0;
        for (double[] p : RATS)
        {
            double dx = p[0] - x;
            double dz = p[1] - z;
            if (dx * dx + dz * dz <= r2)
            {
                n++;
            }
        }
        return n;
    }
}
