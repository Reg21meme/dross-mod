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
 * The scarecrow posts of the Lord of the Flock's Posts move (BOSS_PLAN.md, move 6): a weathered post of stripped dark oak
 * and a crossbar, each a block display (nothing in the world is changed), the same size as his home's post. They come up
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

    /**
     * A post standing behind a scarecrow whose position is {@code at} (its hover over the ground included), facing
     * {@code yaw}: its post and its crossbar, rising out of the ground. Returns their ids.
     */
    public static List<UUID> raise(ServerLevel level, Vec3 at, float yaw)
    {
        double yawRad = Math.toRadians(yaw);
        double behind = TricksterAnims.POST_BEHIND;
        Vec3 foot = new Vec3(at.x + Math.sin(yawRad) * behind, at.y - TricksterTuning.HOVER, at.z - Math.cos(yawRad) * behind);
        float w = TricksterTuning.POST_WIDTH;
        float h = TricksterTuning.POST_HEIGHT;
        float bar = TricksterTuning.POST_BAR_LENGTH;
        float thick = TricksterTuning.POST_BAR_THICK;
        float barY = TricksterAnims.POST_CROSSBAR_Y - thick * 0.5F;
        List<UUID> ids = new ArrayList<>();
        Entity post = display(level, foot, yaw, w, h, -w * 0.5F, -h, -w * 0.5F);
        Entity cross = display(level, foot, yaw, bar, thick, -bar * 0.5F, barY - h, -thick * 0.5F, thick);
        long now = level.getGameTime();
        for (Entity e : new Entity[] {post, cross})
        {
            if (e == null)
            {
                continue;
            }
            ids.add(e.getUUID());
            CompoundTag rise = new CompoundTag();
            boolean isPost = e == post;
            float[] standing = {isPost ? w : bar, isPost ? h : thick, isPost ? w : thick,
                    isPost ? -w * 0.5F : -bar * 0.5F, isPost ? 0.0F : barY, isPost ? -w * 0.5F : -thick * 0.5F};
            FINAL.put(e.getUUID(), standing);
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
            sunk.put("transformation", shape(f[0], f[1], f[2], f[3], f[4] - TricksterTuning.POST_HEIGHT, f[5]));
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

    private static Entity display(ServerLevel level, Vec3 foot, float yaw, float w, float h, float tx, float ty, float tz)
    {
        return display(level, foot, yaw, w, h, tx, ty, tz, w);
    }

    private static Entity display(ServerLevel level, Vec3 foot, float yaw, float sx, float sy, float tx, float ty, float tz,
                                  float sz)
    {
        BlockState log = Blocks.STRIPPED_DARK_OAK_LOG.defaultBlockState().setValue(RotatedPillarBlock.AXIS,
                net.minecraft.core.Direction.Axis.Y);
        CompoundTag tag = new CompoundTag();
        tag.putString("id", "minecraft:block_display");
        tag.put("block_state", NbtUtils.writeBlockState(log));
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
