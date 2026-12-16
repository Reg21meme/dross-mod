package com.reg21meme.dross.boss.trickster.home;

import com.mojang.logging.LogUtils;
import com.reg21meme.dross.world.shrine.TreeFelling;
import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import org.slf4j.Logger;

import static com.reg21meme.dross.boss.trickster.home.TricksterFieldTuning.TIDY_REACH;

/**
 * Once per field, as it comes into view and before he first comes: Minecraft grows its trees, huge mushrooms and plants after
 * the structures, so some grow into a field (through its rows, over its plaza). Every tree touching its footprint is felled
 * whole (world-builder's {@link TreeFelling}, as round the cathedral, the chapel and the knight ruins), then its template is
 * placed again, so its own blocks (and the air over it) come back. A step a server tick, at most about 40 ms each.
 */
final class TricksterFieldTidy
{
    private static final Logger LOGGER = LogUtils.getLogger();

    private final ServerLevel level;
    private final TricksterFieldSite site;
    private final BoundingBox foot;
    private final TreeFelling.Felling felling;
    private final long started = System.nanoTime();

    TricksterFieldTidy(ServerLevel level, TricksterFieldSite site)
    {
        this.level = level;
        this.site = site;
        this.foot = site.footprint();
        this.felling = new TreeFelling.Felling(level, new Area(this.foot, site.groundY()));
    }

    /** True once every chunk the felling may read (the footprint and {@value TricksterFieldTuning#TIDY_REACH} blocks round it) is fully loaded. */
    static boolean landLoaded(ServerLevel level, TricksterFieldSite site)
    {
        BoundingBox foot = site.footprint();
        for (int cx = SectionPos.blockToSectionCoord(foot.minX() - TIDY_REACH); cx <= SectionPos.blockToSectionCoord(foot.maxX() + TIDY_REACH); cx++)
        {
            for (int cz = SectionPos.blockToSectionCoord(foot.minZ() - TIDY_REACH); cz <= SectionPos.blockToSectionCoord(foot.maxZ() + TIDY_REACH); cz++)
            {
                if (level.getChunkSource().getChunkNow(cx, cz) == null)
                {
                    return false;
                }
            }
        }
        return true;
    }

    /** At most about 40 ms of the felling, then (once it's done) the template placed again; true once it's all done. */
    boolean step()
    {
        if (!this.felling.step())
        {
            return false;
        }
        TricksterFieldPiece.template(this.level, this.site, null, RandomSource.create(this.site.id()));
        LOGGER.info("Rotting Field {}: felled what grew into it ({}) and put its own blocks back, in {} ms", this.site.describe(),
                this.felling.result().summary(), (System.nanoTime() - this.started) / 1_000_000L);
        return true;
    }

    /** The felling's area: the footprint's columns over its ground; a tree touching it is followed {@value TricksterFieldTuning#TIDY_REACH} blocks out. */
    private record Area(BoundingBox foot, int ground) implements TreeFelling.Area
    {
        @Override public int minX() { return this.foot.minX(); }
        @Override public int minZ() { return this.foot.minZ(); }
        @Override public int sizeX() { return this.foot.getXSpan(); }
        @Override public int sizeZ() { return this.foot.getZSpan(); }
        @Override public boolean isTouched(int x, int z) { return true; }
        @Override public int scanFrom(int x, int z) { return this.ground; }
        @Override public int groundAt(int x, int z) { return this.ground; }

        @Override
        public boolean destroyed(BlockPos pos)
        {
            return pos.getY() > this.ground && pos.getX() >= this.foot.minX() && pos.getX() <= this.foot.maxX()
                    && pos.getZ() >= this.foot.minZ() && pos.getZ() <= this.foot.maxZ();
        }

        @Override
        public boolean reaches(BlockPos pos)
        {
            return pos.getX() >= this.foot.minX() - TIDY_REACH && pos.getX() <= this.foot.maxX() + TIDY_REACH
                    && pos.getZ() >= this.foot.minZ() - TIDY_REACH && pos.getZ() <= this.foot.maxZ() + TIDY_REACH;
        }
    }
}
