package com.reg21meme.dross.boss.trickster.home;

import com.reg21meme.dross.boss.trickster.Trickster;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Builds a Rotting Field at once, wherever someone stands, for the showcase and the arena (World site's
 * {@code command/TricksterFieldCommands}): its template placed on the ground in front of them, its way in facing them, over
 * a floor of dirt down to the template's bottom (so a hillside leaves no hole under it). Not the world's own fields: those
 * come with the land ({@link TricksterFieldPiece}).
 */
public final class TricksterFieldBuilder
{
    private static final int FLAGS = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE;

    private TricksterFieldBuilder() {}

    /**
     * Builds a field whose middle is {@link TricksterFieldTuning#SHOW_AHEAD} blocks in front of {@code from} (looking {@code yaw}),
     * its ground the level {@code from} stands on, its way in facing back at them. Chunks are loaded as needed. Returns its site.
     */
    public static TricksterFieldSite buildInFront(ServerLevel level, Vec3 from, float yaw)
    {
        Direction look = Direction.fromYRot(yaw);
        int x = Mth.floor(from.x) + look.getStepX() * TricksterFieldTuning.SHOW_AHEAD;
        int z = Mth.floor(from.z) + look.getStepZ() * TricksterFieldTuning.SHOW_AHEAD;
        int ground = Mth.floor(from.y - 1.0E-3D) - 1;
        return build(level, new TricksterFieldSite(x, z, ground, look.getOpposite()));
    }

    /** Builds this field exactly: its land loaded, a floor under its footprint, its template placed. */
    public static TricksterFieldSite build(ServerLevel level, TricksterFieldSite site)
    {
        BoundingBox foot = site.footprint();
        for (int cx = foot.minX() >> 4; cx <= foot.maxX() >> 4; cx++)
        {
            for (int cz = foot.minZ() >> 4; cz <= foot.maxZ() >> 4; cz++)
            {
                level.getChunk(cx, cz);
            }
        }
        BlockState dirt = Blocks.DIRT.defaultBlockState();
        int bottom = Math.max(level.getMinBuildHeight(), site.groundY() - TricksterFieldDesigns.GROUND);
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int x = foot.minX(); x <= foot.maxX(); x++)
        {
            for (int z = foot.minZ(); z <= foot.maxZ(); z++)
            {
                for (int y = bottom; y < site.groundY() - 1; y++)
                {
                    pos.set(x, y, z);
                    if (level.getBlockState(pos).canBeReplaced())
                    {
                        level.setBlock(pos, dirt, FLAGS);
                    }
                }
            }
        }
        TricksterFieldPiece.template(level, site, null, RandomSource.create(site.id()));
        return site;
    }

    /** Removes every Lord of the Flock standing in this field (the showcase's and the arena's, run again). */
    public static void clearBosses(ServerLevel level, TricksterFieldSite site)
    {
        AABB box = TricksterFields.box(site).inflate(4.0D);
        for (Trickster boss : level.getEntitiesOfClass(Trickster.class, box))
        {
            boss.discard();
        }
    }
}
