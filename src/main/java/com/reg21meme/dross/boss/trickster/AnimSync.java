package com.reg21meme.dross.boss.trickster;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.world.entity.Entity;
import software.bernie.geckolib.animation.RawAnimation;

import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * One animated mob's animation as the server plays it and every client sees it (the Lord of the Flock, his clones,
 * his crows): which animation, a count that goes up at each start (a repeat starts it again), the game time its first
 * beat falls on (the tick it started plus the blend into it: GeckoLib starts an animation only after its blend), how
 * fast it plays and how long its blend is. {@link TricksterController} plays it by the world's clock from these, so
 * every client sees each animation at the same moment as the server acts on it (the Huntsman's lesson,
 * boss/huntsman/HuntController), and a loop played faster or slower carries on from the moment it was at.
 */
public final class AnimSync
{
    /** The anchor is synced in thousandths of a tick. */
    private static final double ANCHOR_UNITS = 1000.0D;
    private static final Map<String, RawAnimation> RAW = new ConcurrentHashMap<>();

    private final Entity entity;
    private final String model;
    private final List<TricksterAnims.Anim> anims;
    private final EntityDataAccessor<String> anim;
    private final EntityDataAccessor<Integer> count;
    private final EntityDataAccessor<Long> anchor;
    private final EntityDataAccessor<Float> pace;
    private final EntityDataAccessor<Integer> blend;
    /** Server: ticks since the current animation started. */
    private int playing;
    /** Client: the count last seen by the animation controller. */
    int seenCount = -1;

    public AnimSync(Entity entity, String model, List<TricksterAnims.Anim> anims, EntityDataAccessor<String> anim,
                    EntityDataAccessor<Integer> count, EntityDataAccessor<Long> anchor, EntityDataAccessor<Float> pace,
                    EntityDataAccessor<Integer> blend)
    {
        this.entity = entity;
        this.model = model;
        this.anims = anims;
        this.anim = anim;
        this.count = count;
        this.anchor = anchor;
        this.pace = pace;
        this.blend = blend;
    }

    /** Defines the synced values (from the entity's {@code defineSynchedData}). */
    public static void define(SynchedEntityData.Builder data, EntityDataAccessor<String> anim, EntityDataAccessor<Integer> count,
                              EntityDataAccessor<Long> anchor, EntityDataAccessor<Float> pace,
                              EntityDataAccessor<Integer> blend, String first)
    {
        data.define(anim, first);
        data.define(count, 0);
        data.define(anchor, 0L);
        data.define(pace, 1.0F);
        data.define(blend, 0);
    }

    public String model()
    {
        return this.model;
    }

    /** The animation playing (both sides): its first if the name is unknown. */
    public TricksterAnims.Anim current()
    {
        TricksterAnims.Anim a = this.named(this.entity.getEntityData().get(this.anim));
        return a != null ? a : this.anims.get(0);
    }

    /** One of this mob's animations by name, or null. */
    public TricksterAnims.Anim named(String name)
    {
        for (TricksterAnims.Anim a : this.anims)
        {
            if (a.name().equals(name))
            {
                return a;
            }
        }
        return null;
    }

    public boolean is(TricksterAnims.Anim a)
    {
        return a.name().equals(this.entity.getEntityData().get(this.anim));
    }

    public int count()
    {
        return this.entity.getEntityData().get(this.count);
    }

    /** The game time (ticks) the current animation's first beat falls on. Both sides. */
    public double anchor()
    {
        return this.entity.getEntityData().get(this.anchor) / ANCHOR_UNITS;
    }

    public float pace()
    {
        return this.entity.getEntityData().get(this.pace);
    }

    /** Ticks GeckoLib blends into the current animation. */
    public int blend()
    {
        return this.entity.getEntityData().get(this.blend);
    }

    /** Server: ticks since the current animation started (its moments fall at {@code blend() + cueTick}). */
    public int playing()
    {
        return this.playing;
    }

    /** Server: true on the tick the current animation reaches {@code cue}. */
    public boolean at(String cue)
    {
        TricksterAnims.Anim a = this.current();
        return a.cues().containsKey(cue) && this.playing == this.blend() + a.cueTick(cue);
    }

    /** Server: true on the tick this many ticks into the current animation (after its blend). */
    public boolean atTick(int tick)
    {
        return this.playing == this.blend() + tick;
    }

    /** Server: true once the current (once) animation has played to its end. */
    public boolean ended()
    {
        TricksterAnims.Anim a = this.current();
        return this.playing >= this.blend() + a.ticks();
    }

    /** Client or server: seconds into the current animation by the world's clock (negative during its blend). */
    public double seconds(float partialTick)
    {
        return (this.entity.level().getGameTime() + partialTick - this.anchor()) * this.pace() / 20.0D;
    }

    /** Server: plays an animation from its start, blending into it over {@code blendTicks}. */
    public void play(TricksterAnims.Anim a, int blendTicks)
    {
        SynchedEntityData data = this.entity.getEntityData();
        data.set(this.anim, a.name());
        data.set(this.count, data.get(this.count) + 1);
        data.set(this.blend, Math.max(0, blendTicks));
        data.set(this.anchor, Math.round((this.entity.level().getGameTime() + Math.max(0, blendTicks)) * ANCHOR_UNITS));
        data.set(this.pace, 1.0F);
        this.playing = 0;
    }

    /**
     * Server: plays an animation as if it had started {@code elapsed} ticks ago (its blend and its moments counted
     * from there): a copy that bursts out partway through his laugh carries on the same laugh in time with it.
     */
    public void playFrom(TricksterAnims.Anim a, int elapsed)
    {
        SynchedEntityData data = this.entity.getEntityData();
        data.set(this.anim, a.name());
        data.set(this.count, data.get(this.count) + 1);
        data.set(this.blend, 0);
        data.set(this.anchor, Math.round((this.entity.level().getGameTime() - Math.max(0, elapsed)) * ANCHOR_UNITS));
        data.set(this.pace, 1.0F);
        this.playing = Math.max(0, elapsed);
    }

    /** Server: plays a loop unless it's already playing it (asked for again it doesn't start over). */
    public void loop(TricksterAnims.Anim a, int blendTicks)
    {
        if (!this.is(a))
        {
            this.play(a, blendTicks);
        }
    }

    /** Server: plays the current loop at {@code pace}, going on from the moment of it it's at (its anchor moves). */
    public void setPace(float pace)
    {
        float old = this.pace();
        if (Math.abs(pace - old) < 1.0E-3F)
        {
            return;
        }
        TricksterAnims.Anim a = this.current();
        double now = this.entity.level().getGameTime();
        double start = this.anchor();
        double length = a.seconds() * 20.0D;
        if (a.loop() && length > 0.0D && now > start)
        {
            double moment = ((now - start) * old) % length;
            this.entity.getEntityData().set(this.anchor, Math.round((now - moment / pace) * ANCHOR_UNITS));
        }
        this.entity.getEntityData().set(this.pace, pace);
    }

    /** Server, every tick (after the AI): the current animation goes on a tick. */
    public void tick()
    {
        this.playing++;
    }

    /** GeckoLib's animation for one of these (a once-animation holds its last pose until the next one starts). */
    public RawAnimation raw(TricksterAnims.Anim a)
    {
        String key = this.model + "." + a.name();
        return RAW.computeIfAbsent(key, k -> a.loop()
                ? RawAnimation.begin().thenLoop("animation." + k)
                : RawAnimation.begin().thenPlayAndHold("animation." + k));
    }

    /** Saves what plays (a load starts it again). */
    public void save(CompoundTag tag, String key)
    {
        tag.putString(key, this.entity.getEntityData().get(this.anim));
    }
}
