package com.reg21meme.dross.boss.trickster;

import com.reg21meme.dross.boss.emberdactyl.EmberBoss;
import com.reg21meme.dross.boss.rage.Rage;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.core.animation.AnimatableManager;
import software.bernie.geckolib.util.GeckoLibUtil;

import java.util.List;

/**
 * What the Lord of the Flock ({@link Trickster}) and his clones ({@link TricksterClone}) share: the same model, the
 * crows perched on it, and how they move and are animated.
 * <ul>
 *   <li><b>Floating</b>: no gravity; his position is {@link TricksterTuning#HOVER} over the model's own ground (the
 *       model hovers a block over it), eased each tick towards the ground under him and a little ahead, so he glides
 *       over bumps and steps (anything 2 high) and down slopes; blocks stop him (he rises when a wall stops him); his
 *       speed eases towards what his fight wants ({@link #want}), and he turns at most {@link TricksterTuning#TURN_MAX}
 *       degrees a tick, easing in.</li>
 *   <li><b>Animated</b> by an {@link AnimSync} played by the world's clock ({@link TricksterController}); between moves
 *       his gait shows on its own: idle (or his rest loop), the glide at his real speed, the dash.</li>
 *   <li><b>His perched crows</b>: a synced bitmask of which perches ({@link TricksterAnims#CROWS}) hold a crow; the
 *       renderer hides bone {@code crow_<i>} while perch i is empty, and {@link #perch} is where perch i is in the
 *       world (from {@link TricksterAnims#CROW_PERCHES}, turned with his body).</li>
 * </ul>
 */
public abstract class TricksterBody extends Monster implements GeoEntity, TricksterController.Animated, TricksterKin
{
    private static final EntityDataAccessor<String> DATA_ANIM = SynchedEntityData.defineId(TricksterBody.class,
            EntityDataSerializers.STRING);
    private static final EntityDataAccessor<Integer> DATA_COUNT = SynchedEntityData.defineId(TricksterBody.class,
            EntityDataSerializers.INT);
    private static final EntityDataAccessor<Long> DATA_ANCHOR = SynchedEntityData.defineId(TricksterBody.class,
            EntityDataSerializers.LONG);
    private static final EntityDataAccessor<Float> DATA_PACE = SynchedEntityData.defineId(TricksterBody.class,
            EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Integer> DATA_BLEND = SynchedEntityData.defineId(TricksterBody.class,
            EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> DATA_CROWS = SynchedEntityData.defineId(TricksterBody.class,
            EntityDataSerializers.INT);
    private static final EntityDataAccessor<Boolean> DATA_SHOWCASE = SynchedEntityData.defineId(TricksterBody.class,
            EntityDataSerializers.BOOLEAN);
    /** His thrown scythe is out (the renderer hides the scythe on his model), and he hangs on a scarecrow post (the
     *  renderer turns his head after the nearest player). */
    private static final EntityDataAccessor<Boolean> DATA_SCYTHE_OUT = SynchedEntityData.defineId(TricksterBody.class,
            EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<Boolean> DATA_POSTED = SynchedEntityData.defineId(TricksterBody.class,
            EntityDataSerializers.BOOLEAN);
    /** His scythe is away (he circles in his corn without it, so it can't show over the corn where he is). */
    private static final EntityDataAccessor<Boolean> DATA_SCYTHE_STOWED = SynchedEntityData.defineId(TricksterBody.class,
            EntityDataSerializers.BOOLEAN);
    /** Stage 3's evil look: his green (and his clones', his crows' eyes, his scythe's) turns blood red. */
    private static final EntityDataAccessor<Boolean> DATA_EVIL = SynchedEntityData.defineId(TricksterBody.class,
            EntityDataSerializers.BOOLEAN);

    /** Every animation of his, idle first (what plays when the name is unknown). */
    public static final List<TricksterAnims.Anim> ANIMS = List.of(TricksterAnims.IDLE, TricksterAnims.DORMANT,
            TricksterAnims.WAKE, TricksterAnims.GLIDE, TricksterAnims.DASH, TricksterAnims.SWIPE, TricksterAnims.SWIPE3,
            TricksterAnims.SEND_CROWS, TricksterAnims.LOB, TricksterAnims.LOB2, TricksterAnims.LOB3, TricksterAnims.LAUGH_WHISPER,
            TricksterAnims.LAUGH_RISING, TricksterAnims.LAUGH_MANIC, TricksterAnims.ARM, TricksterAnims.THROW_SCYTHE,
            TricksterAnims.CATCH_SCYTHE, TricksterAnims.RAISE_CORN, TricksterAnims.STALK, TricksterAnims.STALK_OUT,
            TricksterAnims.SINK, TricksterAnims.BURST_OUT, TricksterAnims.RISE, TricksterAnims.POSTED,
            TricksterAnims.SPRING, TricksterAnims.TORRENT, TricksterAnims.CROW_LINE, TricksterAnims.REST,
            TricksterAnims.HURT, TricksterAnims.POP, TricksterAnims.DEATH);
    /** Every perch holds a crow. */
    public static final int ALL_CROWS = (1 << TricksterAnims.CROWS) - 1;
    /** Ticks a once-animation (a move) blends in, and a loop (idle, glide, rest). */
    public static final int MOVE_BLEND = 3;
    public static final int LOOP_BLEND = 5;
    /** How many of its target's last positions it remembers (to lead its throws, its dash). */
    private static final int TRAIL = 5;
    private static final double TRAIL_MAX_SPEED = 1.0D;

    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    protected final AnimSync anim;
    /** The horizontal speed its fight wants this tick (blocks a tick), eased towards in {@link #travel}. */
    protected Vec3 want = Vec3.ZERO;
    /** How fast its speed eases towards {@link #want} (share of the gap a tick): its glide's, quicker in a dash. */
    protected double accel = TricksterTuning.ACCEL;
    /** False while it holds still in the air (sinking, under the ground, resting): no easing of its height either. */
    protected boolean floating = true;
    private boolean glideShown;
    private int stillTicks;
    /** Server: blocked by a wall while it wanted to move, for this many ticks running. */
    protected int stuckTicks;
    private final Vec3[] trail = new Vec3[TRAIL];
    /** Client: how far its evil look has come in (0 green, 1 red), last tick and this tick. */
    private float evilO;
    private float evilNow;
    private boolean evilSeen;
    private int trailCount;
    private int trailOf = -1;

    protected TricksterBody(EntityType<? extends TricksterBody> type, Level level)
    {
        super(type, level);
        this.anim = new AnimSync(this, TricksterAnims.MODEL, ANIMS, DATA_ANIM, DATA_COUNT, DATA_ANCHOR, DATA_PACE, DATA_BLEND);
        this.setNoGravity(true);
        this.setPersistenceRequired();
        this.xpReward = 0;
    }

    @Override
    protected void defineSynchedData()
    {
        super.defineSynchedData();
        AnimSync.define(this.entityData, DATA_ANIM, DATA_COUNT, DATA_ANCHOR, DATA_PACE, DATA_BLEND, TricksterAnims.IDLE.name());
        this.entityData.define(DATA_CROWS, 0);
        this.entityData.define(DATA_SHOWCASE, false);
        this.entityData.define(DATA_SCYTHE_OUT, false);
        this.entityData.define(DATA_POSTED, false);
        this.entityData.define(DATA_EVIL, false);
        this.entityData.define(DATA_SCYTHE_STOWED, false);
    }

    @Override
    public AnimSync animSync()
    {
        return this.anim;
    }

    // ---------------------------------------------------------------- on show

    public boolean isShowcase()
    {
        return this.entityData.get(DATA_SHOWCASE);
    }

    protected void setShowcaseFlag(boolean showcase)
    {
        this.entityData.set(DATA_SHOWCASE, showcase);
        this.setNoAi(showcase);
        this.setSilent(showcase);
    }

    // ---------------------------------------------------------------- the scythe and the post (both sides)

    /** True while his thrown scythe is out (his model's own scythe is hidden meanwhile). */
    public boolean isScytheOut()
    {
        return this.entityData.get(DATA_SCYTHE_OUT);
    }

    public void setScytheOut(boolean out)
    {
        this.entityData.set(DATA_SCYTHE_OUT, out);
    }

    /** True while it circles in the corn without its scythe (the renderer hides it). */
    public boolean isScytheStowed()
    {
        return this.entityData.get(DATA_SCYTHE_STOWED);
    }

    public void setScytheStowed(boolean stowed)
    {
        if (this.isScytheStowed() != stowed)
        {
            this.entityData.set(DATA_SCYTHE_STOWED, stowed);
        }
    }

    /** True while it hangs on a scarecrow post (its head follows the nearest player). */
    public boolean isPosted()
    {
        return this.entityData.get(DATA_POSTED);
    }

    public void setPosted(boolean posted)
    {
        this.entityData.set(DATA_POSTED, posted);
    }

    // ---------------------------------------------------------------- the perched crows

    /** Which perches hold a crow (bit i: perch i). Both sides. */
    public int crowBits()
    {
        return this.entityData.get(DATA_CROWS);
    }

    public void setCrowBits(int bits)
    {
        this.entityData.set(DATA_CROWS, bits & ALL_CROWS);
    }

    public boolean hasCrow(int perch)
    {
        return perch >= 0 && perch < TricksterAnims.CROWS && (this.crowBits() & (1 << perch)) != 0;
    }

    public void setCrow(int perch, boolean there)
    {
        if (perch < 0 || perch >= TricksterAnims.CROWS)
        {
            return;
        }
        int bits = this.crowBits();
        this.setCrowBits(there ? bits | (1 << perch) : bits & ~(1 << perch));
    }

    /** How many crows are perched on it. */
    public int crowCount()
    {
        return Integer.bitCount(this.crowBits());
    }

    /** Where perch {@code i}'s crow sits now, in the world (its rest pose, turned with its body). */
    public Vec3 perch(int i)
    {
        float[] p = TricksterAnims.CROW_PERCHES[Math.floorMod(i, TricksterAnims.CROW_PERCHES.length)];
        return this.modelPoint(p[0], p[1], p[2]);
    }

    /**
     * A point in the model's frame (blocks: x its own left, y up from the model's ground, z its back; the front is -z),
     * in the world.
     */
    public Vec3 modelPoint(double x, double y, double z)
    {
        float yaw = this.yBodyRot * Mth.DEG_TO_RAD;
        double fx = -Mth.sin(yaw);
        double fz = Mth.cos(yaw);
        double lx = Mth.cos(yaw);
        double lz = Mth.sin(yaw);
        double ahead = -z;
        return new Vec3(this.getX() + lx * x + fx * ahead, this.getY() - TricksterTuning.HOVER + y,
                this.getZ() + lz * x + fz * ahead);
    }

    /** The way it faces, along the ground. */
    public Vec3 facing()
    {
        float yaw = this.getYRot() * Mth.DEG_TO_RAD;
        return new Vec3(-Mth.sin(yaw), 0.0D, Mth.cos(yaw));
    }

    /** The model's ground under it (its position less its hover). */
    public double modelGround()
    {
        return this.getY() - TricksterTuning.HOVER;
    }

    // ---------------------------------------------------------------- how it looks (both sides)

    /**
     * How brightly its face and lantern glow now (1 lit, 0 dark): dark while it hangs dormant, lighting up at its wake's
     * {@code eyes} moment, going out as it dies (from its crows' scattering to the coat's thud).
     */
    public float glow(float partialTick)
    {
        TricksterAnims.Anim a = this.anim.current();
        double t = this.anim.seconds(partialTick);
        switch (a.name())
        {
            case "dormant":
                return 0.0F;
            case "wake":
                return (float) Mth.clamp((t - a.cue("eyes")) / 0.2D, 0.0D, 1.0D);
            case "death":
            {
                double from = a.cue("scatter");
                double to = Math.max(from + 0.1D, a.cue("thud"));
                return 1.0F - (float) Mth.clamp((t - from) / (to - from), 0.0D, 1.0D);
            }
            default:
                return 1.0F;
        }
    }

    /** Stage 3's evil look is on (both sides): the renderer fades its green to blood red. */
    public boolean isEvil()
    {
        return this.entityData.get(DATA_EVIL);
    }

    public void setEvil(boolean evil)
    {
        if (this.isEvil() != evil)
        {
            this.entityData.set(DATA_EVIL, evil);
        }
    }

    /**
     * How red it is now (client; 0 its green, 1 blood red): eased in over {@link TricksterTuning#EVIL_FADE_TICKS} once
     * its evil look comes on (during the stage 3 laugh), out the same way; one that comes into view already evil is red
     * at once.
     */
    public float evil(float partialTick)
    {
        return Mth.lerp(partialTick, this.evilO, this.evilNow);
    }

    /** How much of it is above the ground (for its shadow): sinking, under the ground, rising, popping. */
    public float aboveGround(float partialTick)
    {
        TricksterAnims.Anim a = this.anim.current();
        double length = Math.max(0.05D, a.seconds());
        double k = Mth.clamp(this.anim.seconds(partialTick) / length, 0.0D, 1.0D);
        return switch (a.name())
        {
            case "sink", "pop" -> (float) (1.0D - k);
            case "rise", "burst_out", "stalk_out" -> (float) k;
            case "stalk" -> 0.1F;
            default -> 1.0F;
        };
    }

    // ---------------------------------------------------------------- moving (it floats)

    /** Glides towards {@code spot} (along the ground) at up to {@code speed}, slowing to a stop {@code stopAt} from it. */
    protected void steerToward(Vec3 spot, double speed, double stopAt)
    {
        double dx = spot.x - this.getX();
        double dz = spot.z - this.getZ();
        double d = Math.sqrt(dx * dx + dz * dz);
        double s = Math.min(speed, Math.max(0.0D, d - stopAt) * 0.35D);
        this.want = d < 1.0E-3D ? Vec3.ZERO : new Vec3(dx / d * s, 0.0D, dz / d * s);
    }

    /** Holds still where it is (easing to a stop). */
    protected void holdStill()
    {
        this.want = Vec3.ZERO;
    }

    /** Turns towards facing {@code spot}, at most {@link TricksterTuning#TURN_MAX} a tick, easing in. */
    protected void faceToward(Vec3 spot)
    {
        double dx = spot.x - this.getX();
        double dz = spot.z - this.getZ();
        if (dx * dx + dz * dz < 1.0E-4D)
        {
            return;
        }
        this.turnToYaw((float) (Mth.atan2(dz, dx) * Mth.RAD_TO_DEG) - 90.0F);
    }

    protected void turnToYaw(float yaw)
    {
        float diff = Mth.wrapDegrees(yaw - this.getYRot());
        float step = Mth.clamp(diff * TricksterTuning.TURN_EASE, -TricksterTuning.TURN_MAX, TricksterTuning.TURN_MAX);
        if (Math.abs(diff) < 0.5F)
        {
            step = diff;
        }
        float now = this.getYRot() + step;
        this.setYRot(now);
        this.yBodyRot = now;
        this.yHeadRot = now;
    }

    /** Sets its facing at once (spawning, rising in its ring). */
    public void setFacing(float yaw)
    {
        this.setYRot(yaw);
        this.yRotO = yaw;
        this.yBodyRot = yaw;
        this.yBodyRotO = yaw;
        this.yHeadRot = yaw;
        this.yHeadRotO = yaw;
    }

    /**
     * Its body always faces its own facing (it's all body: Minecraft's lagging body turn would turn it in jerks); on
     * screens that facing is eased between the server's updates, so it turns smoothly.
     */
    @Override
    protected float tickHeadTurn(float bodyRot, float walked)
    {
        this.yBodyRot = this.getYRot();
        this.yHeadRot = this.getYRot();
        return walked;
    }

    /** Faces the way it glides, when it's going anywhere. */
    protected void faceAlongMotion()
    {
        Vec3 v = this.getDeltaMovement();
        if (v.x * v.x + v.z * v.z > 0.004D)
        {
            this.faceToward(this.position().add(v.x, 0.0D, v.z));
        }
    }

    /**
     * Its height's goal: the ground under its box (and where it's going) plus its hover; ground that rises more than
     * {@link #STEP_UP} over its own is a wall, not a step (it rises over that only when it stops it).
     */
    protected double hoverHeight(Vec3 v)
    {
        double ground = this.modelGround();
        double best = Double.NEGATIVE_INFINITY;
        double half = this.getBbWidth() * 0.5D;
        double ax = v.x * TricksterTuning.LOOK_AHEAD_TICKS;
        double az = v.z * TricksterTuning.LOOK_AHEAD_TICKS;
        double[][] spots = {{0, 0}, {half, half}, {half, -half}, {-half, half}, {-half, -half},
                {ax, az}, {ax + half, az}, {ax - half, az}, {ax, az + half}, {ax, az - half}};
        for (double[] s : spots)
        {
            double g = EmberBoss.groundUnder(this.level(), this.getX() + s[0], ground, this.getZ() + s[1]);
            if (g <= ground + STEP_UP && g > best)
            {
                best = g;
            }
        }
        return (best == Double.NEGATIVE_INFINITY ? ground : best) + TricksterTuning.HOVER;
    }

    /** Ground this much over its own is a step it glides up onto (anything 2 high, and a little). */
    private static final double STEP_UP = 2.5D;

    /**
     * It moves as its fight wants, easing its speed (no jerks) and its height (over the ground under it), never into
     * blocks: Minecraft's own collisions stop it, and a wall that stops it lifts it.
     */
    @Override
    public void travel(Vec3 input)
    {
        if (this.level().isClientSide)
        {
            return; // (its screens follow the server's positions)
        }
        if (this.isNoAi() || this.isDeadOrDying())
        {
            this.setDeltaMovement(Vec3.ZERO);
            return;
        }
        Vec3 v = this.getDeltaMovement();
        double ease = this.accel;
        double vx = v.x + (this.want.x - v.x) * ease;
        double vz = v.z + (this.want.z - v.z) * ease;
        double vy = 0.0D;
        if (this.floating)
        {
            double goal = this.hoverHeight(new Vec3(vx, 0.0D, vz));
            vy = Mth.clamp((goal - this.getY()) * TricksterTuning.HEIGHT_EASE, -TricksterTuning.FALL_MAX,
                    TricksterTuning.RISE_MAX);
            if (Math.abs(vy) < 0.002D)
            {
                vy = 0.0D;
            }
        }
        else
        {
            vx = v.x * 0.5D;
            vz = v.z * 0.5D;
        }
        Vec3 go = new Vec3(vx, vy, vz);
        this.setDeltaMovement(go);
        this.move(MoverType.SELF, go);
        boolean wanted = this.want.lengthSqr() > 1.0E-4D;
        if (this.horizontalCollision && this.floating)
        {
            Vec3 after = this.getDeltaMovement();
            this.setDeltaMovement(after.x, Math.max(after.y, TricksterTuning.CLIMB_ON_BUMP), after.z);
            this.stuckTicks = wanted ? this.stuckTicks + 1 : 0;
        }
        else
        {
            this.stuckTicks = Math.max(0, this.stuckTicks - 2);
        }
        this.calculateEntityAnimation(true);
    }

    /** Its gait (server, every tick it isn't in a move): its rest loop, its glide at its real speed, or the dash. */
    protected void showGait(TricksterAnims.Anim still, boolean dashing)
    {
        Vec3 v = this.getDeltaMovement();
        double speed = Math.sqrt(v.x * v.x + v.z * v.z);
        if (speed > TricksterTuning.GLIDE_MOVING)
        {
            this.glideShown = true;
            this.stillTicks = 0;
        }
        else if (speed < TricksterTuning.GLIDE_STILL && ++this.stillTicks >= TricksterTuning.GAIT_HOLD)
        {
            this.glideShown = false;
        }
        if (dashing)
        {
            this.anim.loop(TricksterAnims.DASH, TricksterTuning.DASH_BLEND);
            this.pace(speed / TricksterTuning.DASH_PACE_SPEED);
        }
        else if (this.glideShown)
        {
            this.anim.loop(TricksterAnims.GLIDE, LOOP_BLEND);
            this.pace(speed / TricksterTuning.GLIDE_PACE_SPEED);
        }
        else
        {
            this.anim.loop(still, LOOP_BLEND);
        }
    }

    private void pace(double pace)
    {
        float p = (float) Mth.clamp(pace, TricksterTuning.PACE_MIN, TricksterTuning.PACE_MAX);
        if (Math.abs(p - this.anim.pace()) >= TricksterTuning.PACE_STEP)
        {
            this.anim.setPace(p);
        }
    }

    // ---------------------------------------------------------------- its target's motion (to lead throws)

    /** Remembers where {@code target} is, each tick of the fight (forgotten for a new target). */
    protected void watch(LivingEntity target)
    {
        if (target.getId() != this.trailOf)
        {
            this.trailOf = target.getId();
            this.trailCount = 0;
        }
        System.arraycopy(this.trail, 0, this.trail, 1, TRAIL - 1);
        this.trail[0] = target.position();
        this.trailCount = Math.min(TRAIL, this.trailCount + 1);
    }

    /** How fast its target moves (blocks a tick, from where it's been), or nothing yet. */
    protected Vec3 motionOf(LivingEntity target)
    {
        if (target.getId() != this.trailOf || this.trailCount < 2)
        {
            return Vec3.ZERO;
        }
        Vec3 v = this.trail[0].subtract(this.trail[this.trailCount - 1]).scale(1.0D / (this.trailCount - 1));
        return v.length() > TRAIL_MAX_SPEED ? Vec3.ZERO : new Vec3(v.x, 0.0D, v.z);
    }

    // ---------------------------------------------------------------- hitting

    /** What its blows may hit: players (not creative or spectators), its target, raged enemies; never its own. */
    public boolean canHit(LivingEntity e)
    {
        if (e == this || !e.isAlive() || e.isSpectator())
        {
            return false;
        }
        if (e instanceof TricksterKin)
        {
            return Rage.areEnemies(this, e);
        }
        if (e instanceof Player player)
        {
            return !player.isCreative() && !Rage.areTeammates(this, player);
        }
        if (Rage.areTeammates(this, e))
        {
            return false;
        }
        return e == this.getTarget() || Rage.areEnemies(this, e) || e instanceof Mob mob && mob.getTarget() == this;
    }

    /**
     * A rake of its sleeve: everything it may hit within {@code reach} (from its middle to their box, along the ground)
     * in an arc of {@code arc} degrees in front, at its height, takes {@code damage} and is knocked back.
     *
     * @return how many it hit
     */
    protected int rake(float damage, double reach, float arc, double knockback, double lift)
    {
        Vec3 face = this.facing();
        double bottom = this.modelGround() - 0.5D;
        double top = this.getY() + this.getBbHeight();
        int hit = 0;
        AABB area = new AABB(this.getX() - reach - 1, bottom, this.getZ() - reach - 1, this.getX() + reach + 1, top,
                this.getZ() + reach + 1);
        for (LivingEntity e : this.level().getEntitiesOfClass(LivingEntity.class, area, this::canHit))
        {
            AABB box = e.getBoundingBox();
            if (box.maxY < bottom || box.minY > top)
            {
                continue;
            }
            double nx = Mth.clamp(this.getX(), box.minX, box.maxX) - this.getX();
            double nz = Mth.clamp(this.getZ(), box.minZ, box.maxZ) - this.getZ();
            if (nx * nx + nz * nz > reach * reach)
            {
                continue;
            }
            double cx = e.getX() - this.getX();
            double cz = e.getZ() - this.getZ();
            double d = Math.sqrt(cx * cx + cz * cz);
            if (d > 0.8D)
            {
                double cos = (cx * face.x + cz * face.z) / d;
                if (cos < Math.cos(Math.toRadians(arc * 0.5D)))
                {
                    continue;
                }
            }
            if (e.hurt(this.damageSources().mobAttack(this), damage))
            {
                hit++;
                this.rakeLanded(e);
                if (knockback > 0.0D && d > 1.0E-3D)
                {
                    double resist = 1.0D - e.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.KNOCKBACK_RESISTANCE);
                    Vec3 push = new Vec3(cx / d, 0.0D, cz / d).scale(knockback * Math.max(0.0D, resist));
                    e.setDeltaMovement(e.getDeltaMovement().add(push.x, lift * Math.max(0.0D, resist), push.z));
                    e.hurtMarked = true;
                }
            }
        }
        return hit;
    }

    /** A rake of its own has landed on this one (nothing by default). */
    protected void rakeLanded(LivingEntity hit)
    {
    }

    // ---------------------------------------------------------------- what can't hurt it, what it can't do

    @Override
    public boolean isInvulnerableTo(DamageSource source)
    {
        boolean bypass = source.is(DamageTypeTags.BYPASSES_INVULNERABILITY);
        if (this.isShowcase() && !bypass)
        {
            return true;
        }
        if (!bypass && (source.is(DamageTypes.IN_WALL) || source.is(DamageTypes.CRAMMING) || source.is(DamageTypes.FALL)
                || source.is(DamageTypes.DROWN) || source.is(DamageTypes.FLY_INTO_WALL)))
        {
            return true;
        }
        if (source.getEntity() instanceof TricksterKin && !Rage.areEnemies(this, source.getEntity()))
        {
            return true;
        }
        return super.isInvulnerableTo(source);
    }

    @Override
    public boolean causeFallDamage(float distance, float multiplier, DamageSource source)
    {
        return false;
    }

    @Override
    public boolean isPushable()
    {
        return false;
    }

    @Override
    public void push(double x, double y, double z)
    {
    }

    @Override
    protected void pushEntities()
    {
    }

    @Override
    public boolean isPushedByFluid()
    {
        return false;
    }

    @Override
    public boolean canBeLeashed(Player player)
    {
        return false;
    }

    @Override
    public boolean canFreeze()
    {
        return false;
    }

    @Override
    public boolean onClimbable()
    {
        return false;
    }

    /** Drawn as far as the model reaches: its sleeves, its hat, the hover under it. */
    @Override
    public AABB getBoundingBoxForCulling()
    {
        return this.getBoundingBox().inflate(2.0D, 1.5D, 2.0D);
    }

    // ---------------------------------------------------------------- GeckoLib

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers)
    {
        controllers.add(new TricksterController<>(this, "main"));
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache()
    {
        return this.cache;
    }

    // ---------------------------------------------------------------- ticking, saving

    @Override
    public void tick()
    {
        super.tick();
        if (!this.level().isClientSide)
        {
            this.anim.tick();
            this.animationTick(this.anim.current());
        }
        else
        {
            float want = this.isEvil() ? 1.0F : 0.0F;
            if (!this.evilSeen)
            {
                this.evilSeen = true;
                this.evilNow = want;     // (in view already evil: red at once)
            }
            this.evilO = this.evilNow;
            float step = 1.0F / TricksterTuning.EVIL_FADE_TICKS;
            this.evilNow = this.evilNow < want ? Math.min(want, this.evilNow + step) : Math.max(want, this.evilNow - step);
        }
    }

    /** Server, every tick after its AI (also dead or frozen on show): what happens at the current animation's moments. */
    protected abstract void animationTick(TricksterAnims.Anim playing);

    @Override
    public void addAdditionalSaveData(CompoundTag tag)
    {
        super.addAdditionalSaveData(tag);
        tag.putInt("Crows", this.crowBits());
        tag.putBoolean("Showcase", this.isShowcase());
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag)
    {
        super.readAdditionalSaveData(tag);
        if (tag.contains("Crows"))
        {
            this.setCrowBits(tag.getInt("Crows"));
        }
        if (tag.getBoolean("Showcase"))
        {
            this.setShowcaseFlag(true);
        }
    }
}
