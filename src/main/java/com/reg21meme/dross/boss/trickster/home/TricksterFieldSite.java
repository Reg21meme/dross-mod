package com.reg21meme.dross.boss.trickster.home;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import net.minecraft.world.phys.Vec3;

/**
 * One Rotting Field as the planner plans it ({@link TricksterFieldFinder}): its middle column (the post's), its ground level
 * and the way its way in faces. The same whenever and on whatever thread it's asked for. Its template is placed the way the
 * knight ruins' are ({@code boss.knight.ruin.RuinSite}): turned about its middle so its way in (the template's south) faces
 * {@link #front}.
 */
public record TricksterFieldSite(int x, int z, int groundY, Direction front)
{
    /** Its name in saves: its middle column's chunk, as the structure start's chunk number (never changes). */
    public long id()
    {
        return ChunkPos.asLong(this.x >> 4, this.z >> 4);
    }

    public ChunkPos startChunk()
    {
        return new ChunkPos(this.x >> 4, this.z >> 4);
    }

    /** The post's base: the ground block under it. */
    public BlockPos ground()
    {
        return new BlockPos(this.x, this.groundY, this.z);
    }

    public String describe()
    {
        return "at " + this.x + " " + this.groundY + " " + this.z + ", way in facing " + this.front.getName();
    }

    // ---------------------------------------------------------------- where its template's cells go

    public Rotation rotation()
    {
        return switch (this.front)
        {
            case WEST -> Rotation.CLOCKWISE_90;
            case NORTH -> Rotation.CLOCKWISE_180;
            case EAST -> Rotation.COUNTERCLOCKWISE_90;
            default -> Rotation.NONE;
        };
    }

    public BlockPos pivot()
    {
        return new BlockPos(TricksterFieldDesigns.WIDTH / 2, 0, TricksterFieldDesigns.DEPTH / 2);
    }

    /** The template's corner (before it's turned). */
    public BlockPos origin()
    {
        return this.ground().offset(-TricksterFieldDesigns.WIDTH / 2, -TricksterFieldDesigns.GROUND, -TricksterFieldDesigns.DEPTH / 2);
    }

    /** Where a cell of the template (its own coordinates, layer 0 at its bottom) ends up. */
    public BlockPos toWorld(BlockPos local)
    {
        return StructureTemplate.transform(local, Mirror.NONE, this.rotation(), this.pivot()).offset(this.origin());
    }

    /** Its template's box in the world. */
    public BoundingBox footprint()
    {
        BlockPos a = this.toWorld(BlockPos.ZERO);
        BlockPos b = this.toWorld(new BlockPos(TricksterFieldDesigns.WIDTH - 1, TricksterFieldDesigns.LAYERS - 1, TricksterFieldDesigns.DEPTH - 1));
        return BoundingBox.fromCorners(a, b);
    }

    /** Where he hangs: the floor under him (the model's ground), a little in front of his post, facing the way in. */
    public Vec3 postFeet()
    {
        return new Vec3(this.x + 0.5D + this.front.getStepX() * TricksterFieldTuning.POST_BEHIND, this.groundY + 1.0D,
                this.z + 0.5D + this.front.getStepZ() * TricksterFieldTuning.POST_BEHIND);
    }

    /** The way he faces (his yaw): out of the way in. */
    public float postYaw()
    {
        return this.front.toYRot();
    }

    /** The middle of the gap in its fence, on the ground (a block outside it for a doorstep: {@link #doorstep}). */
    public BlockPos gate()
    {
        return this.ground().relative(this.front, TricksterFieldDesigns.DEPTH / 2 - 1);
    }

    /** Where a visitor stands: on the ground just outside its way in, facing it. */
    public BlockPos doorstep()
    {
        return this.ground().relative(this.front, TricksterFieldDesigns.DEPTH / 2 + 3).above();
    }

    /** The yaw of someone at the doorstep looking in. */
    public float doorstepYaw()
    {
        return this.front.getOpposite().toYRot();
    }
}
