package com.reg21meme.dross.boss.huntsman;

import net.minecraft.world.entity.ai.attributes.Attributes;
import com.reg21meme.dross.DrossColors;
import com.reg21meme.dross.boss.BossScale;
import com.reg21meme.dross.boss.DrossBoss;
import com.reg21meme.dross.boss.rage.RageLeader;
import com.reg21meme.dross.registry.ModParticles;
import com.reg21meme.dross.registry.ModSounds;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.Style;
import net.minecraft.network.chat.TextColor;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.AbstractArrow;
import net.minecraft.world.entity.projectile.Arrow;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.animation.AnimatableManager;
import software.bernie.geckolib.animation.AnimationState;
import software.bernie.geckolib.animation.RawAnimation;
import software.bernie.geckolib.animation.PlayState;
import software.bernie.geckolib.util.GeckoLibUtil;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

/**
 * What the Huntsman and the Alpha Moose share (CLAUDE.md step 14, his fight): their GeckoLib animations, picked by
 * name on the server and synced (with a counter, so the same one asked for again starts over), and when each one's
 * first beat falls and how fast it plays ({@link #anchor}, {@link #pace}), so the clients play them in step with the
 * world ({@link HuntController}): the moose and the saddle he rides in at the same moment, a gallop at the pace they
 * really run.
 * <p>
 * <b>On show</b> ({@code /dross showcase boss_designs huntsman}, {@link #setShowcase}): frozen (no AI), they can't be
 * hurt except by {@code /kill}, can't be pushed or leashed and never despawn; a move plays once and then they go back
 * to their first animation (standing) after {@link #HOLD_AFTER} ticks, except a death, which stays down. His shots loose
 * real arrows from his bow ({@link HuntCues}), harmless on show, and their animations' moments make their sounds
 * ({@link HuntSoundCues}); frozen on show, they make no idle sounds.
 * <p>
 * <b>Fighting</b> (a spawn egg, {@code /dross boss summon huntsman}): {@link HuntFight} runs their fight (the stage,
 * the bars, the split, the anger, the end), their goals pick the moves ({@link SaddleGoal}, {@link FootGoal},
 * {@link MooseGoal}), a move goes straight back to walking or standing when it ends, and his arrows fly at his target
 * and hurt. Their bodies always face the way they're turned ({@link #tickHeadTurn}) and they turn as they move at a big
 * animal's or a man's pace ({@link HuntMoveControl}). Raging one with the Rage Wand rages its partner onto the same team
 * ({@link RageLeader}).
 */
public abstract class HuntMob extends PathfinderMob implements GeoEntity, RageLeader, DrossBoss
{
    /** A move's last frame is held this many ticks before it goes back to standing (on show). */
    public static final int HOLD_AFTER = 20;
    /** GeckoLib's blend between two animations (ticks). */
    protected static final int BLEND_TICKS = 4;
    /** His arrows' speed (a fully drawn bow shoots at 3; the arrow rain's into the sky: HuntsmanTuning.RAIN_UP_SPEED). */
    public static final float ARROW_SPEED = 3.0F;
    /** Bigger moves than this (blocks) are shown at once ({@link #lerpTo}): his leap off the moose and his backstep
     * (about 3), never a gallop (their positions are sent every tick, {@code ModEntities}; until October 23, 2026 it was
     * 1 block, and with vanilla's update every 3 ticks a galloping moose went over it and hopped: the user's "walking
     * stutter"). */
    public static final double SNAP = 2.0D;
    /** A shot this steep (its direction's up part) is a volley into the sky. */
    private static final double VOLLEY_UP = 0.6D;
    /** His aimed arrows spread this much (vanilla's skeleton on Normal: about 6). */
    private static final float AIM_SPREAD = 1.0F;
    private static final String TAG_ANIM = "Anim";
    private static final String TAG_SHOWCASE = "Showcase";
    private static final String TAG_PARTNER = "Partner";
    private static final String TAG_STAGE = "Stage";
    private static final String TAG_WILD_HUNT = "WildHunt";
    private static final String TAG_ANGRY = "Angry";
    private static final String TAG_HOME = "DrossHome";
    private static final String TAG_ASLEEP = "Asleep";
    /** What a player who hits one asleep is told. */
    public static final String ASLEEP_KEY = "dross.huntsman.asleep";

    /** The anchor is synced in thousandths of a tick. */
    private static final double ANCHOR_UNITS = 1000.0D;

    private static final EntityDataAccessor<String> DATA_ANIM = SynchedEntityData.defineId(HuntMob.class,
            EntityDataSerializers.STRING);
    private static final EntityDataAccessor<Integer> DATA_COUNT = SynchedEntityData.defineId(HuntMob.class,
            EntityDataSerializers.INT);
    private static final EntityDataAccessor<Long> DATA_ANCHOR = SynchedEntityData.defineId(HuntMob.class,
            EntityDataSerializers.LONG);
    private static final EntityDataAccessor<Float> DATA_PACE = SynchedEntityData.defineId(HuntMob.class,
            EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Boolean> DATA_ASLEEP = SynchedEntityData.defineId(HuntMob.class,
            EntityDataSerializers.BOOLEAN);

    private final AnimatableInstanceCache animationCache = GeckoLibUtil.createInstanceCache(this);
    /** {@link #isAsleep} as last set or synced, for the hitbox (read before the synced data exists). */
    protected boolean asleepNow;
    private int seenCount = -1;
    private int playing;
    private String later;
    private int laterTicks;
    /** The tick its last arrow twanged (a volley's three arrows twang once). */
    private int lastTwang = -1;
    /** Where the one it aims at has been, its last {@link #TRAIL} ticks (newest first), and whose they are: its
     * speed from them leads its shots ({@link #motionOf}). */
    private final Vec3[] trail = new Vec3[TRAIL];
    private int trailCount;
    private int trailOf = -1;
    private static final int TRAIL = 5;
    /** No faster than this is believed (blocks a tick): a teleport isn't a run. */
    private static final double TRAIL_MAX_SPEED = 1.0D;

    // ---------------------------------------------------------------- its gait (HuntFight.locomote keeps it)
    /** Its speed over the ground (blocks a tick), smoothed over a few ticks. */
    double gaitSpeed;
    /** The gait it would change to, and for how many ticks it has wanted it. */
    @Nullable
    String gaitNext;
    int gaitNextTicks;

    // ---------------------------------------------------------------- the fight's state (HuntFight keeps it)
    private boolean showcase;
    @Nullable
    UUID partnerId;
    /** His village (its id, 0 if none), where in it they wait (their yard), and which of its pairs this is (an older
     * pair that loads after a newer one came is removed): set by {@link com.reg21meme.dross.boss.huntsman.village.HuntsmanVillages}. */
    long homeVillage;
    @Nullable
    BlockPos home;
    int homeGeneration;
    /** A Huntsman's village pair: its patrol round the village (empty: it has none), the point it's riding to
     * ({@link PatrolGoal}, the moose's), and the chase's leash ({@link HuntFight#pastLoop}: both of them keep it, so the
     * one left alive still has it). */
    private final List<BlockPos> patrol = new ArrayList<>();
    private int patrolNext;
    /** Out past its leash with its target further out still: it makes no move that carries it further
     * ({@link HuntGoal}; the user: he "chases about 60 blocks past his loop, then stops and rains arrows on you"). */
    boolean held;
    HuntStage stage = HuntStage.CALM;
    /** The Wild Hunt's bar (the moose keeps it for both). */
    float wildHunt = HuntsmanTuning.WILD_HUNT_HEALTH;
    boolean angry;
    int stageTicks;
    int lonelyTicks;
    /** Its share of the bosses' rules (boss/BossRules: the extra players' bonus, kept the same on both of them). Saved. */
    private final BossScale bossScale = new BossScale();
    @Nullable
    ServerBossEvent bar;
    @Nullable
    UUID creditPlayer;
    int creditTick;
    /** What his next arrow aims at, its base damage and what its hit does (his goals set them before a shot). */
    @Nullable
    LivingEntity shotTarget;
    double shotBase;
    HuntFight.Frost shotFrost = HuntFight.Frost.NONE;
    /** Whom the arrows he looses up in his arrow rain come down on (his goals set it for the rain), and whether its
     * storm's sound is on its way. */
    @Nullable
    LivingEntity rainTarget;
    boolean rainSounded;
    /** Things due later: the arrow rain coming down, the cracks running over the ice, volley arrows to clear away. */
    final List<HuntFight.Pending> pending = new ArrayList<>();
    /** A loop the fight wants played in place of walking or standing (the charge's gallop), or null. */
    @Nullable
    String forcedLoop;

    protected HuntMob(EntityType<? extends HuntMob> type, Level level, float moveTurn)
    {
        super(type, level);
        this.setPersistenceRequired();
        this.getAttribute(Attributes.STEP_HEIGHT).setBaseValue(1.0F);
        this.moveControl = new HuntMoveControl(this, moveTurn);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder)
    {
        super.defineSynchedData(builder);
        builder.define(DATA_ANIM, "");
        builder.define(DATA_COUNT, 0);
        builder.define(DATA_ANCHOR, 0L);
        builder.define(DATA_PACE, 1.0F);
        builder.define(DATA_ASLEEP, false);
    }

    // ---------------------------------------------------------------- asleep at home

    /**
     * True while it sleeps at home (a village's pair, until the Oracle's quest of a player near reaches the Huntsman:
     * {@code village/HuntsmanVillages}; the user, November 18, 2026: "before he's unlocked he should be sleeping inside
     * his home ... the moose sleeps and snores too"): lying where it was put (the Huntsman on his bed, the moose in its
     * stall), no goals, no fight, nothing hurts it ({@code /kill} aside), a snore with every slow breath. Both sides.
     */
    /** Its partner (alive or a body still lying there), or null: for the village keeper. */
    @Nullable
    public HuntMob partnerMob()
    {
        return HuntFight.partner(this);
    }

    public boolean isAsleep()
    {
        return this.entityData.get(DATA_ASLEEP);
    }

    /** Puts it to sleep where it is (or wakes it, standing). */
    public void setAsleep(boolean asleep)
    {
        if (asleep == this.isAsleep())
        {
            return;
        }
        this.entityData.set(DATA_ASLEEP, asleep);
        this.asleepNow = asleep;
        if (!this.showcase)
        {
            this.setNoAi(asleep);
        }
        this.getNavigation().stop();
        this.setDeltaMovement(Vec3.ZERO);
        this.refreshDimensions();
        if (asleep)
        {
            this.play(HuntAnims.SLEEP);
        }
        else
        {
            this.entityData.set(DATA_ANIM, "");
            this.entityData.set(DATA_COUNT, this.entityData.get(DATA_COUNT) + 1);
            this.restartClock();
            this.playing = 0;
        }
    }

    /** Its snore and how loud (heard from outside its home). */
    protected abstract SoundEvent snore();

    protected abstract float snoreVolume();

    /** Where its Zzz rise from (its head as it lies), from its spot. */
    protected abstract Vec3 sleepingHead();

    /** Asleep (server side): a snore at the start of each slow breath of its sleep, its Zzz rising. */
    private void sleepTick()
    {
        HuntAnims.Anim sleep = HuntAnims.named(this.animations(), HuntAnims.SLEEP);
        if (sleep != null && !HuntAnims.SLEEP.equals(this.animName()))
        {
            this.play(HuntAnims.SLEEP);                 // (its animations changed under it: it was in the saddle)
        }
        long breath = Math.round(sleep != null ? sleep.length() : 100.0D);
        long since = this.level().getGameTime() - Math.round(this.anchor());
        if (since >= 0 && since % breath == 0)
        {
            this.level().playSound(null, this.getX(), this.getY(), this.getZ(), this.snore(), SoundSource.HOSTILE,
                    this.snoreVolume(), 0.95F + this.random.nextFloat() * 0.1F);
        }
        if (this.tickCount % HuntsmanTuning.SLEEP_ZZZ_TICKS == 0 && this.level() instanceof ServerLevel server)
        {
            Vec3 head = this.sleepingHead();
            server.sendParticles(ModParticles.ZZZ.get(), head.x, head.y, head.z, 1, 0.15D, 0.05D, 0.15D, 0.0D);
        }
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key)
    {
        super.onSyncedDataUpdated(key);
        if (DATA_ASLEEP.equals(key))
        {
            this.asleepNow = this.isAsleep();
            this.refreshDimensions();
        }
    }

    /** On show: frozen and unhurtable (the showcase sets it before it adds them). */
    public void setShowcase(boolean showcase)
    {
        this.showcase = showcase;
        this.setNoAi(showcase);
    }

    public boolean isShowcase()
    {
        return this.showcase;
    }

    public HuntStage stage()
    {
        return this.stage;
    }

    public boolean isAngry()
    {
        return this.angry;
    }

    /** The animations it has right now (the Huntsman's change when he's in the saddle). */
    public abstract List<HuntAnims.Anim> animations();

    /** The animation playing (its first, standing, if none was asked for or the one asked for isn't one of its own). */
    public HuntAnims.Anim current()
    {
        HuntAnims.Anim a = HuntAnims.named(this.animations(), this.entityData.get(DATA_ANIM));
        return a != null ? a : this.animations().get(0);
    }

    /** The name of the animation asked for, as synced (it may not be one of the animations it has right now: the
     * Huntsman's last riding one just after he's off the moose). */
    String animName()
    {
        return this.entityData.get(DATA_ANIM);
    }

    /** True while it's playing a move (not a loop: standing, walking, running). */
    public boolean busy()
    {
        return !this.current().loop();
    }

    /** True while it waits to make a move it's already set on (the Huntsman's horn after his war cry): its goals don't
     * start another meanwhile. */
    public boolean holding()
    {
        return false;
    }

    /** Frozen on show, no idle sounds (only the moments of the animations played). */
    @Override
    public int getAmbientSoundInterval()
    {
        return this.showcase || this.isAsleep() ? Integer.MAX_VALUE / 2 : this.idleSoundInterval();
    }

    /** How often (ticks, on average about this and more) it makes its idle sound while fighting or calm. */
    protected abstract int idleSoundInterval();

    /** Goes up by one every time an animation starts (both sides): the Huntsman's saddle follows the moose's. */
    public int animCount()
    {
        return this.entityData.get(DATA_COUNT);
    }

    /** Ticks since the current animation started (server side). */
    public int playingTicks()
    {
        return this.playing;
    }

    /** The game time (ticks) the current animation's first beat falls on: the tick it started plus the blend into it. A
     * loop goes round on whole lengths from it, at {@link #pace}. Both sides. */
    public double anchor()
    {
        return this.entityData.get(DATA_ANCHOR) / ANCHOR_UNITS;
    }

    /** How fast the current animation plays (1: as made). A move always plays as made (its moments are timed on the
     * server); a walk or a run plays at the speed it really goes over the ground ({@link HuntFight#locomote}). */
    public float pace()
    {
        return this.entityData.get(DATA_PACE);
    }

    private void setAnchor(double anchor)
    {
        this.entityData.set(DATA_ANCHOR, Math.round(anchor * ANCHOR_UNITS));
    }

    /** A new animation's clock: its first beat after the blend into it, played as made. */
    private void restartClock()
    {
        this.setAnchor(this.level().getGameTime() + BLEND_TICKS);
        this.entityData.set(DATA_PACE, 1.0F);
    }

    /** Plays the current loop at {@code pace}, going on from the moment of it it's at (its anchor moves with it). */
    void setPace(float pace)
    {
        float old = this.pace();
        if (Math.abs(pace - old) < 1.0E-3F)
        {
            return;
        }
        HuntAnims.Anim a = this.current();
        double now = this.level().getGameTime();
        double anchor = this.anchor();
        if (a.loop() && a.length() > 0.0D && now > anchor)
        {
            double moment = ((now - anchor) * old) % a.length();
            this.setAnchor(now - moment / pace);
        }
        this.entityData.set(DATA_PACE, pace);
    }

    /** Where its model stands (its feet; the Huntsman's saddle model stands on the moose's ground). */
    public Vec3 modelOrigin()
    {
        return this.position();
    }

    /** Blocks a second its walk or run ({@code loop}) is made to cover (0 for one that isn't paced: standing, a move). */
    protected abstract double gaitPace(String loop);

    /** Plays one of its animations (server side). Returns false if it has none of that name. */
    public boolean play(String name)
    {
        if (HuntAnims.named(this.animations(), name) == null)
        {
            return false;
        }
        this.later = null;
        this.entityData.set(DATA_ANIM, name);
        this.entityData.set(DATA_COUNT, this.entityData.get(DATA_COUNT) + 1);
        this.restartClock();
        this.playing = 0;
        return true;
    }

    /** Plays a loop unless it's already playing it (a loop asked for again doesn't start over). */
    public void loop(String name)
    {
        if (!this.current().name().equals(name))
        {
            this.play(name);
        }
    }

    /** Plays one of its animations {@code delay} ticks from now (server side). Returns false if it has none of that
     * name. */
    public boolean playLater(String name, int delay)
    {
        if (HuntAnims.named(this.animations(), name) == null)
        {
            return false;
        }
        if (delay <= 0)
        {
            return this.play(name);
        }
        this.later = name;
        this.laterTicks = delay;
        return true;
    }

    @Override
    public void tick()
    {
        super.tick();
        if (!this.level().isClientSide)
        {
            this.track(this.shotTarget != null ? this.shotTarget : this.getTarget());
            if (this.later != null && --this.laterTicks <= 0)
            {
                this.play(this.later);
            }
            HuntAnims.Anim a = this.current();
            if (!a.loop())
            {
                this.playing++;
                for (HuntCues.Shot shot : HuntCues.shots(a.model(), a.name()))
                {
                    if (shot.tick() == this.playing)
                    {
                        this.loose(shot);
                    }
                }
                this.glide(a);
                HuntSoundCues.play(this, a, this.playing);
                int end = this.showcase ? a.ticks() + HOLD_AFTER : a.ticks();
                if (!a.stays() && this.playing > end)
                {
                    if (!this.glides(a))
                    {
                        this.moveBy(HuntCues.shift(a.model(), a.name()));
                    }
                    this.entityData.set(DATA_ANIM, "");
                    this.entityData.set(DATA_COUNT, this.entityData.get(DATA_COUNT) + 1);
                    this.restartClock();
                    this.playing = 0;
                    this.onMoveEnded(a);
                }
            }
            if (!this.showcase && this.isAsleep())
            {
                this.sleepTick();
            }
            else if (!this.showcase)
            {
                HuntFight.tick(this);
                if (this.isAlive())
                {
                    this.bossScale.tick(this);
                }
            }
            else
            {
                HuntFight.runPending(this);          // (on show too: his volley's arrows vanish up in the sky)
            }
        }
    }

    /** A move just ended (server side): the Huntsman's landing is followed by his horn at the split. */
    protected void onMoveEnded(HuntAnims.Anim move)
    {
    }

    /** True if {@code a} carries it along with the animation (the backstep shot's leap: a shift, and the moments it
     * leaves the ground and lands). */
    private boolean glides(HuntAnims.Anim a)
    {
        return HuntCues.shift(a.model(), a.name()) != null && HuntCues.moment(a.model(), a.name(), "jump") >= 0
                && HuntCues.moment(a.model(), a.name(), "lands") > HuntCues.moment(a.model(), a.name(), "jump");
    }

    /**
     * The backstep shot's leap carries it back as it goes (the user, October 23, 2026: at its end "he teleports
     * forward"; until then the model's root carried him back and the game moved him there when it was over, and the
     * model jumped back again and slid forward to him as it went back to standing): this tick's share of its shift,
     * eased in and out between the moment it leaves the ground and the moment it lands, the way it faces now; fighting,
     * never into a wall (it stops short).
     */
    private void glide(HuntAnims.Anim a)
    {
        if (!this.glides(a))
        {
            return;
        }
        int jump = HuntCues.moment(a.model(), a.name(), "jump");
        int lands = HuntCues.moment(a.model(), a.name(), "lands");
        double f0 = smooth((this.playing - 1 - jump) / (double) (lands - jump));
        double f1 = smooth((this.playing - jump) / (double) (lands - jump));
        if (f1 <= f0)
        {
            return;
        }
        Vec3 by = this.shifted(HuntCues.shift(a.model(), a.name()), f1 - f0).subtract(this.position());
        if (this.showcase)
        {
            this.setPos(this.getX() + by.x, this.getY(), this.getZ() + by.z);
        }
        else
        {
            this.move(MoverType.SELF, new Vec3(by.x, 0.0D, by.z));
        }
    }

    private static double smooth(double x)
    {
        double c = Math.max(0.0D, Math.min(1.0D, x));
        return c * c * (3.0D - 2.0D * c);
    }

    /** Moves it where an animation that carries it left it (blocks to its right, up and ahead, its body's facing), in
     * the same tick as it goes back to standing: for one with no leap to carry it along ({@link #glide}). Fighting, not
     * into a wall: it goes as far back as there's room. */
    private void moveBy(double[] shift)
    {
        if (shift == null)
        {
            return;
        }
        for (double part = 1.0D; part > 0.0D; part -= 1.0D / 3.0D)
        {
            Vec3 to = this.shifted(shift, part);
            double x = to.x;
            double y = to.y;
            double z = to.z;
            if (this.showcase || this.level().noCollision(this, this.getBoundingBox().move(x - this.getX(), y - this.getY(),
                    z - this.getZ())))
            {
                this.moveTo(x, y, z, this.getYRot(), this.getXRot());
                return;
            }
        }
    }

    /** Where {@code part} of an animation's shift (blocks to its right, up and ahead, its body's facing) would leave it. */
    Vec3 shifted(double[] shift, double part)
    {
        double yaw = Math.toRadians(this.yBodyRot);
        double x = this.getX() - (Math.cos(yaw) * shift[0] + Math.sin(yaw) * shift[2]) * part;
        double z = this.getZ() - (Math.sin(yaw) * shift[0] - Math.cos(yaw) * shift[2]) * part;
        return new Vec3(x, this.getY() + shift[1] * part, z);
    }

    /**
     * A move of more than {@link #SNAP} blocks in one go (the leap off the moose, the backstep's landing) is shown at
     * once, not slid over the next ticks the way the game smooths other moves (the user saw him slide sideways as he
     * landed).
     */
    @Override
    public void lerpTo(double x, double y, double z, float yRot, float xRot, int steps)
    {
        if (this.position().distanceToSqr(x, y, z) > SNAP * SNAP)
        {
            this.moveTo(x, y, z, yRot, xRot);
            super.lerpTo(x, y, z, yRot, xRot, 1);
            return;
        }
        super.lerpTo(x, y, z, yRot, xRot, steps);
    }

    /**
     * Its body always faces the way it's turned, on both sides. Vanilla's body only follows a mob as it walks, and never
     * turns on its own while a mob rides it, so on the players' screens a moose standing still with the Huntsman on its
     * back kept facing the way it had last walked however it turned (the user saw it face north, then move off
     * diagonally), and his saddle model, turned with it, was drawn facing another way than the server's.
     */
    @Override
    protected float tickHeadTurn(float yRot, float amount)
    {
        this.yBodyRot = this.getYRot();
        return amount;
    }

    /** A real arrow off his bow, where the animation's arrow leaves it. On show (and a volley into the sky) it can't
     * hurt: it has no damage, so it glances off a player; a volley's vanishes high up, still climbing, and in his arrow
     * rain arrows come down for it out of the sky over his target ({@link HuntFight#rainFor}). Fighting, a shot flies at
     * his target and hurts. */
    private void loose(HuntCues.Shot shot)
    {
        double yaw = Math.toRadians(this.yBodyRot);
        Vec3 ahead = new Vec3(-Math.sin(yaw), 0.0D, Math.cos(yaw));
        Vec3 right = new Vec3(-Math.cos(yaw), 0.0D, -Math.sin(yaw));
        Vec3 from = this.modelOrigin().add(right.scale(shot.right())).add(0.0D, shot.up(), 0.0D)
                .add(ahead.scale(shot.ahead()));
        Vec3 dir = right.scale(shot.dirRight()).add(0.0D, shot.dirUp(), 0.0D).add(ahead.scale(shot.dirAhead()))
                .normalize();
        boolean volley = shot.dirUp() > VOLLEY_UP;
        Arrow arrow = IceArrow.at(this.level(), from.x, from.y, from.z);
        arrow.setOwner(this);
        arrow.pickup = AbstractArrow.Pickup.DISALLOWED;
        LivingEntity target = this.shotTarget;
        if (volley)
        {
            arrow.setBaseDamage(0.0D);
            arrow.shoot(dir.x, dir.y, dir.z, HuntsmanTuning.RAIN_UP_SPEED, 0.0F);
            HuntFight.vanishHigh(this, arrow, from.y);
            LivingEntity rainOn = this.rainTarget;
            if (!this.showcase && rainOn != null && rainOn.isAlive() && this.current().name().contains("rain"))
            {
                HuntFight.rainFor(this, rainOn);
            }
        }
        else if (this.showcase || target == null || !target.isAlive())
        {
            arrow.setBaseDamage(0.0D);
            arrow.shoot(dir.x, dir.y, dir.z, ARROW_SPEED, 0.0F);
            if (!this.showcase)
            {
                HuntFight.clearLater(this, arrow);
            }
        }
        else
        {
            Vec3 aim = HuntFight.aimAt(this, from, target, ARROW_SPEED, HuntFight.ARROW_DROP);
            arrow.setBaseDamage(this.shotBase * HuntFight.damageScale(this));
            arrow.shoot(aim.x, aim.y, aim.z, ARROW_SPEED, AIM_SPREAD);
            HuntFight.mark(arrow, this.shotFrost);
            arrow.getPersistentData().putUUID(HuntFight.AIM_TAG, target.getUUID());
        }
        this.level().addFreshEntity(arrow);
        this.twang();
    }

    /** His bow's twang (a volley of three looses at once: one twang). */
    private void twang()
    {
        if (this.tickCount != this.lastTwang)
        {
            this.lastTwang = this.tickCount;
            this.playSound(ModSounds.HUNTSMAN_BOW_SHOT.get(), 1.5F, 0.95F + this.getRandom().nextFloat() * 0.1F);
        }
    }

    /** Keeps where {@code watched} has been (a new one starts afresh). */
    private void track(@Nullable LivingEntity watched)
    {
        if (watched == null)
        {
            this.trailCount = 0;
            this.trailOf = -1;
            return;
        }
        if (watched.getId() != this.trailOf)
        {
            this.trailOf = watched.getId();
            this.trailCount = 0;
        }
        System.arraycopy(this.trail, 0, this.trail, 1, TRAIL - 1);
        this.trail[0] = watched.position();
        this.trailCount = Math.min(TRAIL, this.trailCount + 1);
    }

    /** How {@code target} is moving over the ground (blocks a tick): from where it has been if it's the one this one
     * watches, else its own motion. */
    public Vec3 motionOf(LivingEntity target)
    {
        Vec3 move;
        if (target.getId() == this.trailOf && this.trailCount >= 2)
        {
            move = this.trail[0].subtract(this.trail[this.trailCount - 1]).scale(1.0D / (this.trailCount - 1));
        }
        else
        {
            move = target.getDeltaMovement();
        }
        move = new Vec3(move.x, 0.0D, move.z);
        double speed = move.length();
        return speed > TRAIL_MAX_SPEED ? move.scale(TRAIL_MAX_SPEED / speed) : move;
    }

    // ---------------------------------------------------------------- the bosses' rules (boss/BossRules)

    @Override
    public BossScale bossScale()
    {
        return this.bossScale;
    }

    @Override
    public double bossBarRange()
    {
        return HuntsmanTuning.BOSS_BAR_RANGE;
    }

    @Override
    public boolean followsBossRules()
    {
        return !this.showcase;
    }

    /**
     * A village's pair (the Huntsman and his Alpha Moose at home) is locked behind its Oracle quest
     * ({@code boss.BossLocks}); a summoned or spawn-egg pair never is.
     */
    @Override
    @javax.annotation.Nullable
    public com.reg21meme.dross.quest.oracle.OracleBoss lockedAs()
    {
        return !this.showcase && this.homeVillage != 0L ? com.reg21meme.dross.quest.oracle.OracleBoss.HUNTSMAN : null;
    }

    /** In the Wild Hunt one tag, the shared bar's, over the moose (him in the saddle has none); after it each its own. */
    @Override
    public boolean showsHealthTag()
    {
        if (!this.followsBossRules())
        {
            return false;
        }
        return !this.stage.sharesBar() || this instanceof AlphaMoose || HuntFight.mooseOf(this) == null;
    }

    @Override
    public float tagHealth()
    {
        AlphaMoose moose = HuntFight.mooseOf(this);
        return this.stage.sharesBar() && moose != null ? moose.wildHunt : this.getHealth();
    }

    @Override
    public float tagMaxHealth()
    {
        return this.stage.sharesBar() && HuntFight.mooseOf(this) != null ? HuntFight.wildHuntMax(this) : this.getMaxHealth();
    }

    /** In the Wild Hunt a hit is capped against their shared bar's full health, after it each against its own. */
    @Override
    public float hitCapHealth()
    {
        return this.stage.sharesBar() ? HuntFight.wildHuntMax(this) : this.getMaxHealth();
    }

    /**
     * More players (or the bonus dropped): its own health keeps its share, and so does the Wild Hunt's bar (the moose
     * keeps it); its partner gets the same bonus.
     */
    @Override
    public void bonusChanged(double oldFactor, double newFactor)
    {
        BossScale.applyHealth(this, this.bossScale.extraPlayers());
        if (this instanceof AlphaMoose && oldFactor > 0.0D)
        {
            this.wildHunt *= (float) (newFactor / oldFactor);
        }
        HuntMob partner = HuntFight.partner(this);
        if (partner != null && partner.isAlive())
        {
            int extra = this.bossScale.extraPlayers();
            if (extra > partner.bossScale.extraPlayers())
            {
                partner.bossScale.raiseTo(partner, extra);
            }
            else if (extra == 0 && partner.bossScale.extraPlayers() > 0)
            {
                partner.bossScale.drop(partner);
            }
        }
    }

    /** Only while calm: a fight is broken off by its own rule ({@link HuntFight}, the same 3 minutes), which drops the
     * bonus too. */
    @Override
    public boolean canResetNow()
    {
        return this.stage == HuntStage.CALM && this.isAlive();
    }

    /** Calm, nobody near for 3 minutes: the bonus is gone, both at their own full health again. */
    @Override
    public void resetFight()
    {
        this.setHealth(this.getMaxHealth());
        if (this instanceof AlphaMoose)
        {
            this.wildHunt = HuntFight.wildHuntMax(this);
        }
    }

    // ---------------------------------------------------------------- being hurt, dying

    /** On show only {@code /kill} hurts them; fighting, the split's moment can't be hurt either. */
    @Override
    public boolean isInvulnerableTo(DamageSource source)
    {
        if (source.is(DamageTypeTags.BYPASSES_INVULNERABILITY))
        {
            return super.isInvulnerableTo(source);
        }
        return this.showcase || this.isAsleep() || this.stage == HuntStage.SPLIT || this.stage == HuntStage.WON
                || super.isInvulnerableTo(source);
    }

    @Override
    public boolean hurt(DamageSource source, float amount)
    {
        if (this.showcase || this.level().isClientSide)
        {
            return super.hurt(source, amount);
        }
        if (this.isAsleep() && !source.is(DamageTypeTags.BYPASSES_INVULNERABILITY))
        {
            // asleep, a spell keeps them (the user, November 18, 2026: "magic protects his house while he sleeps")
            if (source.getEntity() instanceof ServerPlayer player)
            {
                player.displayClientMessage(Component.translatable(ASLEEP_KEY)
                        .withStyle(Style.EMPTY.withColor(TextColor.fromRgb(DrossColors.BOSS_GROUNDS_TEXT))), true);
            }
            return false;
        }
        if (HuntFight.friendly(this, source))
        {
            return false;
        }
        boolean hit = super.hurt(source, amount);
        if (hit)
        {
            HuntFight.onHurt(this, source);
        }
        return hit;
    }

    /** In stage 1 (and its first hit) what they lose goes on the one bar they share, not their own health. */
    @Override
    protected void actuallyHurt(DamageSource source, float amount)
    {
        if (this.showcase || !this.stage.sharesBar() || source.is(DamageTypeTags.BYPASSES_INVULNERABILITY))
        {
            super.actuallyHurt(source, amount);
            return;
        }
        float before = this.getHealth();
        super.actuallyHurt(source, amount);
        float lost = before - this.getHealth();
        this.setHealth(before);
        HuntFight.damageWildHunt(this, lost);
    }

    @Override
    public void die(DamageSource source)
    {
        super.die(source);
        if (!this.level().isClientSide && this.dead && !this.showcase)
        {
            HuntFight.onDeath(this, source);
        }
    }

    /** Fighting, a body lies through its death and {@link HuntsmanTuning#CORPSE_TICKS} more, then it's gone in a puff
     * of snow (on show, the vanilla way). */
    @Override
    protected void tickDeath()
    {
        if (this.showcase)
        {
            super.tickDeath();
            return;
        }
        this.deathTime = Math.min(this.deathTime + 1, Short.MAX_VALUE);
        HuntAnims.Anim death = HuntAnims.named(this.animations(), "death");
        int end = (death != null ? death.ticks() : 20) + HuntsmanTuning.CORPSE_TICKS;
        if (!this.level().isClientSide && !this.isRemoved() && this.deathTime >= end)
        {
            HuntFight.vanish(this);
        }
    }

    @Override
    protected int getBaseExperienceReward()
    {
        return this.showcase ? 0 : HuntsmanTuning.XP_EACH;
    }

    @Override
    public void remove(RemovalReason reason)
    {
        super.remove(reason);
        if (this.bar != null)
        {
            this.bar.removeAllPlayers();
        }
        // a Huntsman of a village removed without dying (Peaceful) isn't beaten: his village gets a new pair later
        if (reason == RemovalReason.DISCARDED && !this.isDeadOrDying() && this instanceof Huntsman h
                && !this.level().isClientSide)
        {
            com.reg21meme.dross.boss.huntsman.village.HuntsmanVillages.removed(h);
        }
    }

    @Override
    public void stopSeenByPlayer(ServerPlayer player)
    {
        super.stopSeenByPlayer(player);
        if (this.bar != null)
        {
            this.bar.removePlayer(player);
        }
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
    public boolean isPushedByFluid()
    {
        return false;
    }

    @Override
    public boolean canBeLeashed()
    {
        return false;
    }

    @Override
    public boolean removeWhenFarAway(double distanceToClosestPlayer)
    {
        return false;
    }

    /** Fighting, they're gone on Peaceful like any monster (on show they stay). */
    @Override
    protected boolean shouldDespawnInPeaceful()
    {
        return !this.showcase;
    }

    @Override
    public boolean canFreeze()
    {
        return false;
    }

    @Override
    public boolean causeFallDamage(float distance, float multiplier, DamageSource source)
    {
        return false;
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag)
    {
        super.addAdditionalSaveData(tag);
        tag.putString(TAG_ANIM, this.entityData.get(DATA_ANIM));
        tag.putBoolean(TAG_SHOWCASE, this.showcase);
        if (this.partnerId != null)
        {
            tag.putUUID(TAG_PARTNER, this.partnerId);
        }
        tag.putString(TAG_STAGE, this.stage.name());
        tag.putFloat(TAG_WILD_HUNT, this.wildHunt);
        this.bossScale.save(tag);
        tag.putBoolean(TAG_ANGRY, this.angry);
        if (this.home != null)
        {
            CompoundTag home = new CompoundTag();
            home.putLong("Village", this.homeVillage);
            home.putLong("Pos", this.home.asLong());
            home.putInt("Generation", this.homeGeneration);
            tag.put(TAG_HOME, home);
        }
        if (!this.patrol.isEmpty())
        {
            tag.putLongArray("Patrol", this.patrol.stream().mapToLong(BlockPos::asLong).toArray());
            tag.putInt("PatrolNext", this.patrolNext);
        }
        tag.putBoolean(TAG_ASLEEP, this.isAsleep());
    }

    /** Its patrol round its village (its points' heights are the ground's, found as it goes). */
    public List<BlockPos> patrol()
    {
        return this.patrol;
    }

    public int patrolNext()
    {
        return this.patrolNext;
    }

    void setPatrolNext(int next)
    {
        this.patrolNext = next;
    }

    /** Gives it its patrol, riding to point {@code next} first (the moose rides it; it's both of theirs' leash). */
    public void setPatrol(List<BlockPos> loop, int next)
    {
        this.patrol.clear();
        this.patrol.addAll(loop);
        this.patrolNext = loop.isEmpty() ? 0 : Math.floorMod(next, loop.size());
    }

    /** Gives it a home: its village, where in it they wait, which of the village's pairs it is. Calm, it wanders near
     * there ({@link HuntsmanTuning#HOME_WANDER}). */
    public void setHome(long village, BlockPos at, int generation)
    {
        this.homeVillage = village;
        this.home = at.immutable();
        this.homeGeneration = generation;
        this.restrictTo(this.home, HuntsmanTuning.HOME_WANDER);
    }

    /** Its village's id (0: it has none: a spawn egg's, a summoned one's). */
    public long homeVillage()
    {
        return this.homeVillage;
    }

    /** Where they wait at home, or null. */
    @Nullable
    public BlockPos home()
    {
        return this.home;
    }

    public int homeGeneration()
    {
        return this.homeGeneration;
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag)
    {
        super.readAdditionalSaveData(tag);
        this.entityData.set(DATA_ANIM, tag.getString(TAG_ANIM));
        // older exhibits had no flag: they were all on show (noAI)
        this.setShowcase(tag.contains(TAG_SHOWCASE) ? tag.getBoolean(TAG_SHOWCASE) : this.isNoAi());
        this.partnerId = tag.hasUUID(TAG_PARTNER) ? tag.getUUID(TAG_PARTNER) : null;
        try
        {
            this.stage = HuntStage.valueOf(tag.getString(TAG_STAGE));
        }
        catch (IllegalArgumentException e)
        {
            this.stage = HuntStage.CALM;
        }
        // a fight left at its split goes on with the duel
        if (this.stage == HuntStage.SPLIT)
        {
            this.stage = HuntStage.DUEL;
        }
        this.bossScale.load(tag);
        this.wildHunt = tag.contains(TAG_WILD_HUNT) ? tag.getFloat(TAG_WILD_HUNT)
                : HuntsmanTuning.WILD_HUNT_HEALTH * (float) this.bossScale.healthFactor();
        this.angry = tag.getBoolean(TAG_ANGRY);
        if (tag.contains(TAG_HOME))
        {
            CompoundTag home = tag.getCompound(TAG_HOME);
            this.setHome(home.getLong("Village"), BlockPos.of(home.getLong("Pos")), home.getInt("Generation"));
        }
        List<BlockPos> loop = new ArrayList<>();
        for (long p : tag.getLongArray("Patrol"))
        {
            loop.add(BlockPos.of(p));
        }
        this.setPatrol(loop, tag.getInt("PatrolNext"));
        this.restartClock();                         // (a move left half played plays again from its start)
        if (tag.getBoolean(TAG_ASLEEP))
        {
            this.setAsleep(true);
        }
    }

    /** Where it stands (its feet's block). */
    BlockPos feet()
    {
        return this.blockPosition();
    }

    // ---------------------------------------------------------------- the Rage Wand

    /** Raged, its partner (alive) is raged onto the same team: they fight as a pair (the user had to rage them one by
     * one). */
    @Override
    public List<? extends Mob> rageFollowers()
    {
        HuntMob partner = HuntFight.partner(this);
        return partner != null && partner.isAlive() ? List.of(partner) : List.of();
    }

    // ---------------------------------------------------------------- GeckoLib

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers)
    {
        controllers.add(new HuntController<>(this, "main", BLEND_TICKS, this::animate, HuntMob::clockAnchor,
                HuntMob::clockSpeed));
    }

    /** Its main animation's first beat ({@link HuntController}): its own, if that's what's playing. */
    protected double clockAnchor(String animation)
    {
        return animation.equals(this.current().name()) ? this.anchor() : Double.NaN;
    }

    /** How fast its main animation plays: its own pace, if that's what's playing. */
    protected double clockSpeed(String animation)
    {
        return animation.equals(this.current().name()) ? this.pace() : 1.0D;
    }

    private PlayState animate(AnimationState<HuntMob> state)
    {
        int count = this.entityData.get(DATA_COUNT);
        if (count != this.seenCount)
        {
            this.seenCount = count;
            state.getController().forceAnimationReset();
        }
        return state.setAndContinue(this.raw(this.current()));
    }

    /** Its animation {@code a} as its model's file names it (the moose ridden wears the Wild Hunt's). */
    protected RawAnimation raw(HuntAnims.Anim a)
    {
        return a.raw();
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache()
    {
        return this.animationCache;
    }
}
