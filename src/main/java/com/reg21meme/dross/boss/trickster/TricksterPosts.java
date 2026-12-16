package com.reg21meme.dross.boss.trickster;

import com.reg21meme.dross.Dross;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.FloatTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.nbt.StringTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.FenceBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.EntityJoinLevelEvent;
import net.minecraftforge.event.server.ServerStoppingEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;

/**
 * The scarecrow posts of the Lord of the Flock's Posts move (BOSS_PLAN.md, move 6): a column of stripped dark oak logs and a
 * crossbar of dark oak fences, each block a block display (nothing in the world is changed), the very post of his home
 * (the one his animations are fitted to: TricksterAnims' POST_* numbers). They come up
 * out of the ground over {@link TricksterTuning#POST_RISE_TICKS} ticks and sink away again; one saved with its land
 * (the boss isn't there to take it away) doesn't come back, and every one is removed when the server stops.
 */
@Mod.EventBusSubscriber(modid = Dross.MODID)
public final class TricksterPosts
{
    static final String TAG = "dross_trickster_post";

    /** Every post display up now. */
    private static final Set<Entity> LIVE = new LinkedHashSet<>();
    /** Things to do at a game time (the transformation that makes a post rise, removing a sunk one). */
    private static final List<Task> TASKS = new ArrayList<>();
    /** Each display's standing shape (scale x y z, translation x y z), to sink it from. */
    private static final java.util.Map<UUID, float[]> FINAL = new java.util.HashMap<>();

    private record Task(long at, Runnable what)
    {
    }

    private TricksterPosts() {}

    /** How far a post sinks under the ground (its whole height, the fence cap on its logs included). */
    private static final float SINK = TricksterAnims.POST_TOP_Y + 1.0F;

    /**
     * A post standing behind a scarecrow whose position is {@code at} (its hover over the ground included), facing
     * {@code yaw}, rising out of the ground: the very post he's fitted to (TricksterAnims' POST_* numbers, his home's
     * blocks): a column of stripped dark oak logs {@code POST_TOP_Y} blocks tall with a dark oak fence on top, its middle
     * {@code POST_BEHIND} behind him, and the crossbar, three dark oak fences in the row of blocks in front of it (their
     * middle {@code POST_BAR_BEHIND} behind him) from 3 to 4 blocks up, the middle one joined back to the logs. Each is
     * a block display, placed at the logs' foot and turned with him (its +z his front, its +x his left). Returns their
     * ids.
     */
    public static List<UUID> raise(ServerLevel level, Vec3 at, float yaw)
    {
        double yawRad = Math.toRadians(yaw);
        double behind = TricksterAnims.POST_BEHIND;
        Vec3 foot = new Vec3(at.x + Math.sin(yawRad) * behind, at.y - TricksterTuning.HOVER, at.z - Math.cos(yawRad) * behind);
        float top = TricksterAnims.POST_TOP_Y;
        // the crossbar's row of blocks: one block in front of the logs; its fences' bottom 3 blocks up
        float barZ = (float) (TricksterAnims.POST_BEHIND - TricksterAnims.POST_BAR_BEHIND) - 0.5F;
        float barY = TricksterAnims.POST_CROSSBAR_Y - 0.5F;
        int half = Math.round(TricksterAnims.POST_HALF);
        BlockState log = Blocks.STRIPPED_DARK_OAK_LOG.defaultBlockState().setValue(RotatedPillarBlock.AXIS,
                net.minecraft.core.Direction.Axis.Y);
        BlockState fence = Blocks.DARK_OAK_FENCE.defaultBlockState();
        List<BlockState> states = new ArrayList<>();
        List<float[]> shapes = new ArrayList<>();
        // the logs, and the fence capping them (each shape: scale x y z, translation x y z, standing)
        states.add(log);
        shapes.add(new float[] {1.0F, top, 1.0F, -0.5F, 0.0F, -0.5F});
        states.add(fence);
        shapes.add(new float[] {1.0F, 1.0F, 1.0F, -0.5F, top, -0.5F});
        // the crossbar's fences (east is the display's +x, his left), each joined to its neighbours, the middle to the logs
        for (int k = -half; k <= half; k++)
        {
            states.add(fence.setValue(FenceBlock.EAST, k < half).setValue(FenceBlock.WEST, k > -half)
                    .setValue(FenceBlock.NORTH, k == 0));
            shapes.add(new float[] {1.0F, 1.0F, 1.0F, k - 0.5F, barY, barZ});
        }
        List<UUID> ids = new ArrayList<>();
        long now = level.getGameTime();
        for (int i = 0; i < states.size(); i++)
        {
            float[] standing = shapes.get(i);
            // it starts sunk its whole height under the ground, and rises
            Entity e = display(level, foot, yaw, states.get(i), standing[0], standing[1], standing[2], standing[3],
                    standing[4] - SINK, standing[5]);
            if (e == null)
            {
                continue;
            }
            ids.add(e.getUUID());
            FINAL.put(e.getUUID(), standing);
            CompoundTag rise = new CompoundTag();
            rise.put("transformation", shape(standing[0], standing[1], standing[2], standing[3], standing[4], standing[5]));
            rise.putInt("start_interpolation", 0);
            rise.putInt("interpolation_duration", TricksterTuning.POST_RISE_TICKS);
            TASKS.add(new Task(now + 1, () -> retransform(e, rise)));
        }
        return ids;
    }

    /** These posts sink back into the ground and are gone. */
    public static void sink(ServerLevel level, List<UUID> ids)
    {
        long now = level.getGameTime();
        for (UUID id : ids)
        {
            Entity e = level.getEntity(id);
            if (e == null || e.isRemoved())
            {
                continue;
            }
            float[] f = FINAL.get(id);
            if (f == null)
            {
                e.discard();
                continue;
            }
            // (it sinks by the post's own height, out of sight under the ground)
            CompoundTag sunk = new CompoundTag();
            sunk.put("transformation", shape(f[0], f[1], f[2], f[3], f[4] - SINK, f[5]));
            sunk.putInt("start_interpolation", 0);
            sunk.putInt("interpolation_duration", TricksterTuning.POST_RISE_TICKS);
            retransform(e, sunk);
            TASKS.add(new Task(now + TricksterTuning.POST_RISE_TICKS + 2, e::discard));
        }
    }

    /** These posts are gone at once (he died, was reset, or the fight ended another way). */
    public static void removeNow(ServerLevel level, List<UUID> ids)
    {
        for (UUID id : ids)
        {
            Entity e = level.getEntity(id);
            if (e != null)
            {
                e.discard();
            }
        }
    }

    private static Entity display(ServerLevel level, Vec3 foot, float yaw, BlockState state, float sx, float sy, float sz,
                                  float tx, float ty, float tz)
    {
        CompoundTag tag = new CompoundTag();
        tag.putString("id", "minecraft:block_display");
        tag.put("block_state", NbtUtils.writeBlockState(state));
        tag.put("transformation", shape(sx, sy, sz, tx, ty, tz));
        tag.putFloat("view_range", 2.0F);
        ListTag tags = new ListTag();
        tags.add(StringTag.valueOf(TAG));
        tag.put("Tags", tags);
        Entity e = EntityType.loadEntityRecursive(tag, level, entity ->
        {
            entity.moveTo(foot.x, foot.y, foot.z, yaw, 0.0F);
            return entity;
        });
        if (e != null && level.addFreshEntity(e))
        {
            LIVE.add(e);
            return e;
        }
        return null;
    }

    private static CompoundTag shape(float sx, float sy, float sz, float tx, float ty, float tz)
    {
        CompoundTag transform = new CompoundTag();
        transform.put("translation", floats(tx, ty, tz));
        transform.put("scale", floats(sx, sy, sz));
        transform.put("left_rotation", floats(0.0F, 0.0F, 0.0F, 1.0F));
        transform.put("right_rotation", floats(0.0F, 0.0F, 0.0F, 1.0F));
        return transform;
    }

    private static ListTag floats(float... values)
    {
        ListTag list = new ListTag();
        for (float v : values)
        {
            list.add(FloatTag.valueOf(v));
        }
        return list;
    }

    private static void retransform(Entity e, CompoundTag change)
    {
        if (e.isRemoved())
        {
            return;
        }
        CompoundTag tag = e.saveWithoutId(new CompoundTag());
        tag.merge(change);
        e.load(tag);
    }

    @SubscribeEvent
    public static void onServerTick(TickEvent.ServerTickEvent event)
    {
        if (event.phase != TickEvent.Phase.END || TASKS.isEmpty() && LIVE.isEmpty())
        {
            return;
        }
        long now = event.getServer().overworld().getGameTime();
        List<Task> due = new ArrayList<>();
        TASKS.removeIf(t ->
        {
            if (t.at <= now)
            {
                due.add(t);
                return true;
            }
            return false;
        });
        due.forEach(t -> t.what.run());
        LIVE.removeIf(e ->
        {
            if (e.isRemoved())
            {
                FINAL.remove(e.getUUID());
                return true;
            }
            return false;
        });
    }

    /** A post left over (saved with its land when its boss wasn't there to take it away) doesn't come back. */
    @SubscribeEvent
    public static void onJoin(EntityJoinLevelEvent event)
    {
        if (!event.getLevel().isClientSide() && event.getEntity() instanceof Display && event.loadedFromDisk()
                && event.getEntity().getTags().contains(TAG))
        {
            event.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void onServerStopping(ServerStoppingEvent event)
    {
        LIVE.forEach(Entity::discard);
        LIVE.clear();
        TASKS.clear();
        FINAL.clear();
    }

    /** How many post displays stand now (for the tests). */
    public static int standing()
    {
        LIVE.removeIf(Entity::isRemoved);
        return LIVE.size();
    }
}
