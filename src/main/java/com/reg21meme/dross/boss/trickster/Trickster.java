package com.reg21meme.dross.boss.trickster;

import com.reg21meme.dross.DrossColors;
import com.reg21meme.dross.boss.BossLocks;
import com.reg21meme.dross.boss.BossRules;
import com.reg21meme.dross.boss.BossScale;
import com.reg21meme.dross.boss.DrossBoss;
import com.reg21meme.dross.boss.emberdactyl.EmberBoss;
import com.reg21meme.dross.boss.rage.Rage;
import com.reg21meme.dross.boss.rage.RageLeader;
import com.reg21meme.dross.boss.ratking.PoisonCloud;
import com.reg21meme.dross.registry.ModEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.tags.BlockTags;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.util.Mth;
import net.minecraft.world.BossEvent;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.ForgeEventFactory;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.UUID;

/**
 * The Lord of the Flock ({@code dross:trickster}; tools/trickster/BOSS_PLAN.md): Blightwood's trickster, the Coat of
 * Crows, an empty frock coat with crows perched all over it that serves the Plague Necromancer. 350 health, very fast,
 * hits hard; every boss rule applies ({@link BossRules}: the hit cap, more players, the 3-minute reset). Every number
 * is in {@link TricksterTuning}.
 * <ul>
 *   <li><b>Dormant</b> at first: he hangs like an ordinary scarecrow, face dark. A player (not creative or spectator)
 *       within {@link TricksterTuning#WAKE_RANGE} blocks, a hit (no damage) or the Rage Wand wakes him; from a spawn egg
 *       or a command he wakes at once. He can't be hurt while he wakes.</li>
 *   <li><b>He floats</b> ({@link TricksterBody}) and glides after his target; between moves he picks one from his move
 *       table ({@link TricksterMove}): the swipe, the dash, sending his crows ({@link PlagueCrow}), the rotten pumpkin
 *       ({@link RotGourd}).</li>
 *   <li><b>Three stages</b> (100-80%, 80-37.5%, 37.5-0%); a hit never skips one: his health stops at the line, he
 *       laughs (he can't be hurt while he laughs) and does the Field of Scarecrows at once ({@link #startField}).</li>
 *   <li><b>The Field of Scarecrows</b> (stages 2-3, about every 25 s): every crow on him bursts into the air, he sinks
 *       into the ground and rises in a ring round his target with his clones ({@link TricksterClone}); the flock lands
 *       only on the clones, so the one with no crows is him. He rests and heals; hitting him pops every clone and ends
 *       it; after 20 s the clones pop by themselves.</li>
 *   <li><b>Death</b>: a long shriek, his crows scatter, the coat drops empty; he lies there
 *       {@link TricksterTuning#CORPSE_TICKS} ticks, then goes in a puff of straw. His clones pop, his crows crumble.</li>
 * </ul>
 * <b>On show</b> ({@link #spawnShowcase}): frozen, silent but for his animations' sounds, unhurtable except by
 * {@code /kill}; right-click plays his next animation, sneak + right-click his death.
 */
public class Trickster extends TricksterBody implements DrossBoss, RageLeader
{
    /** What he's doing. */
    public enum Phase
    {
        DORMANT, WAKING, ARMING, OPENING, FIGHT, MOVE, LAUGH, SINK, UNDER, RISE, FIELD, DEAD,
        /** The corn move's stalking: sunk into the ground among the corn, circling his target, then bursting out. */
        STALK,
        /** Bursting up out of the ground after the fake laugh (a swipe follows at once). */
        BURST,
        /** Tearing free of a scarecrow post (the Posts move ran out, or he was found). */
        SPRING,
        /** Hanging on his scarecrow post among his posted clones, healing. */
        POSTS
    }

    /** Which of the sink-and-rise moves is going: the Field of Scarecrows, the Posts, the fake laugh, or a plain sink and
     *  rise near his target to get unstuck. */
    private enum Kind
    {
        UNSTICK, FIELD, POSTS, FAKE
    }

    /** The corn move's stalking, step by step. */
    private enum Stalk
    {
        SINKING, GLIDING, OUT
    }

    /** A once-animation on show holds its last pose this long before he stands idle again. */
    private static final int SHOWCASE_HOLD = 20;
    /** In the animation row, an animation that ends in a pose it keeps (his death) holds it this long before it plays
     *  again. */
    private static final int SHOWCASE_HOLD_LAST = 40;
    private static final String TAG_SHOWCASE_LOOP = "ShowcaseLoop";
    private static final String TAG_AWAKE = "Awake";
    private static final String TAG_STAGE = "Stage";
    private static final String TAG_HOME = "Home";
    private static final String TAG_LAST_LAUGH = "LastLaughDone";
    /** Clones are looked for this far round him. */
    private static final double CLONE_RANGE = 64.0D;
    /** Dead high over the ground he sinks this far a tick to his hover over it. */
    private static final double DEATH_SETTLE = 0.2D;
    /** Ticks a chasing boss may be held against a wall before he sinks and rises near his target instead. */
    private static final int UNSTICK_AFTER = 60;

    private final BossScale bossScale = new BossScale();
    private Phase phase = Phase.DORMANT;
    private int stage = 1;
    @Nullable
    private TricksterMove move;
    private int moveTicks;
    private int pause;
    private final long[] readyAt = new long[TricksterMove.values().length];
    private long fieldReadyAt;
    /** The dash's spot (where its target will be). */
    private Vec3 dashSpot = Vec3.ZERO;
    /** The perches of the crows the current send launches, in the order they leave. */
    private final List<Integer> sending = new ArrayList<>();
    private Kind kind = Kind.UNSTICK;
    /** The Field and the Posts take turns (a stage line is always the Field): true when the Posts are next. */
    private boolean postsTurn;
    private Vec3 fieldCenter = Vec3.ZERO;
    private final List<Vec3> ring = new ArrayList<>();
    private final List<Float> ringYaw = new ArrayList<>();
    private int realSlot;
    private int underTicks;
    private int fieldTicks;
    private float healed;
    private final List<UUID> clones = new ArrayList<>();
    @Nullable
    private ServerBossEvent bossBar;
    /** The stage his bar's look shows. */
    private int barStage;
    @Nullable
    private Vec3 home;
    /** Woken on his post: he floats off it from his wake's free moment (tickPostDrift). */
    private boolean wokeOnPost;
    @Nullable
    private Vec3 driftFrom;
    private Vec3 driftTo = Vec3.ZERO;
    private int driftTick;
    private int hurtAnimAt = -1000;
    /** Spawned by an egg or a command: he wakes on his first tick. */
    private boolean wakeAtOnce;
    private int showcaseHold = -1;
    /** In the animation row ({@code /dross showcase boss_animations trickster row}): the animation this copy plays over
     *  and over, quietly; null for the single showcase one. */
    @Nullable
    private String showcaseLoop;
    /** True while a row copy plays an animation you asked for (a button, a right-click): its sounds play. */
    private boolean showcaseLoud;
    /** His laughs (the user's picks, November 30, 2026): the whisper-scream starts the fight, the rising cackle begins
     *  stage 2, the manic stutter stage 3 (each laugh is its own animation, in time with its own sound version,
     *  tools/trickster/sounds.py's laugh.v4, .v1, .v3); any other laugh is one of the three at random. */
    private static final int OPENING_LAUGH = 4;
    private static final int STAGE2_LAUGH = 1;
    private static final int STAGE3_LAUGH = 3;
    /** True while the laugh going is the Last Laugh's (its copies burst out at its {@code split}). */
    private boolean lastLaughOn;
    /** The Last Laugh has happened (once a fight); the game time his copies are found out at, or 0. */
    private boolean lastLaughDone;
    private long lastLaughUntil;
    /** His thrown scythe: its entity and when it left. */
    @Nullable
    private UUID scytheId;
    private long scytheSince;
    /** The corn standing (each column's bottom block) and the game time its last stalk withers. */
    private final List<BlockPos> corn = new ArrayList<>();
    private long cornEndsAt;
    /** The corn move's stalking: lunges left, where he is in a stalk, its timer and the circle he follows. */
    private int stalkLungesLeft;
    private Stalk stalkStep = Stalk.SINKING;
    private int stalkTicks;
    private double stalkAngle;
    private double stalkRadius;
    private int stalkDir = 1;
    private boolean stalkHurt;
    /** How many corns he's raised in stage 2 (from the second on he stalks faster). */
    private int stage2Corns;
    /** The fake laugh: ticks since he went under. */
    private int fakeTicks;
    /** The posts' displays up now. */
    private final List<UUID> posts = new ArrayList<>();
    /** Springing off the posts: whether he was found (else he lunges at his target after). */
    private boolean springFound;
    /** Torrent crows out now (counted once a tick while he pours). */
    private int torrentOut;
    /** The crow line's way (locked as its first crow leaves) and how far its crows fly. */
    @Nullable
    private Vec3 lineDir;
    private double lineReach;

    public Trickster(EntityType<? extends Trickster> type, Level level)
    {
        super(type, level);
        this.xpReward = TricksterTuning.XP;
        this.setCrowBits(ALL_CROWS);
        this.anim.play(TricksterAnims.DORMANT, 0);
    }

    public static AttributeSupplier.Builder createAttributes()
    {
        return Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, TricksterTuning.HEALTH)
                .add(Attributes.ARMOR, TricksterTuning.ARMOR)
                .add(Attributes.ARMOR_TOUGHNESS, TricksterTuning.ARMOR_TOUGHNESS)
                .add(Attributes.KNOCKBACK_RESISTANCE, TricksterTuning.KNOCKBACK_RESISTANCE)
                .add(Attributes.MOVEMENT_SPEED, TricksterTuning.CHASE_SPEED[0])
                .add(Attributes.FOLLOW_RANGE, TricksterTuning.FOLLOW_RANGE)
                .add(Attributes.ATTACK_DAMAGE, TricksterTuning.SWIPE_DAMAGE_1);
    }

    // ---------------------------------------------------------------- what he is now

    public Phase phase()
    {
        return this.phase;
    }

    /** His stage, 1-3. */
    public int stage()
    {
        return this.stage;
    }

    @Nullable
    public TricksterMove currentMove()
    {
        return this.move;
    }

    public boolean isDormant()
    {
        return this.phase == Phase.DORMANT;
    }

    /** True while his Field of Scarecrows or his Scarecrow Posts stand (his clones up, him resting or hanging among them). */
    public boolean inField()
    {
        return this.phase == Phase.FIELD || this.phase == Phase.POSTS;
    }

    /**
     * True from his field's laugh until it ends (the laugh, the sink, under the ground, the rising, the Field or the
     * Posts standing): his crows circle over his target as one flock meanwhile, never sitting on anyone, him included,
     * and fly home to him once it's over (the user, December 18, 2026: "remove the crows for his clone standing still
     * phase ... it's a little too easy right now, just have them circle around above you then go towards him once you
     * hit him"; until then they landed on him alone as he rose, which gave him away).
     */
    public boolean fieldUnderway()
    {
        return this.clonesRun() && (this.phase == Phase.LAUGH || this.phase == Phase.SINK || this.phase == Phase.UNDER
                || this.phase == Phase.RISE || this.phase == Phase.FIELD || this.phase == Phase.POSTS);
    }

    /** His flock (while his field stands) circles over his target, following it. */
    private void flockOverTarget()
    {
        if (this.tickCount % TricksterTuning.FLOCK_FOLLOW_EVERY != 0)
        {
            return;
        }
        LivingEntity target = this.getTarget();
        Vec3 over = target != null && target.isAlive() ? target.position() : this.fieldCenter;
        for (PlagueCrow crow : this.crowsOut())
        {
            crow.moveFlock(over);
        }
    }

    /** How much the current field has healed him. */
    public float healedInField()
    {
        return this.healed;
    }

    /** His clones still standing (server side). */
    public List<TricksterClone> clones()
    {
        if (!(this.level() instanceof ServerLevel level))
        {
            return List.of();
        }
        List<TricksterClone> out = new ArrayList<>();
        for (UUID id : this.clones)
        {
            if (level.getEntity(id) instanceof TricksterClone clone && clone.isAlive() && !clone.isPopping())
            {
                out.add(clone);
            }
        }
        return out;
    }

    /** No health tag while his clones are out (it would give him away among them). */
    @Override
    public boolean showsHealthTag()
    {
        return this.followsBossRules() && this.clones().isEmpty();
    }

    /** His look (stage 3's red, or his green) on his clones and his crows out flying (server side). */
    private void shareLook()
    {
        boolean evil = this.isEvil();
        for (TricksterClone clone : this.clones())
        {
            clone.setEvil(evil);
        }
        for (PlagueCrow crow : this.crowsOut())
        {
            crow.setRedEyes(evil);
        }
    }

    /** His crows out flying (server side). */
    public List<PlagueCrow> crowsOut()
    {
        return this.level().getEntitiesOfClass(PlagueCrow.class,
                this.getBoundingBox().inflate(TricksterTuning.CROW_MASTER_RANGE), crow -> crow.belongsTo(this));
    }

    /** His moves' damage times this ({@link TricksterTuning#DAMAGE_SCALE}). */
    public float damageScale()
    {
        return TricksterTuning.DAMAGE_SCALE[Mth.clamp(this.stage, 1, 3) - 1];
    }

    // ---------------------------------------------------------------- spawning

    @Override
    @Nullable
    public SpawnGroupData finalizeSpawn(ServerLevelAccessor level, DifficultyInstance difficulty, MobSpawnType reason,
                                        @Nullable SpawnGroupData data, @Nullable CompoundTag tag)
    {
        SpawnGroupData out = super.finalizeSpawn(level, difficulty, reason, data, tag);
        if (reason == MobSpawnType.SPAWN_EGG || reason == MobSpawnType.COMMAND || reason == MobSpawnType.DISPENSER
                || reason == MobSpawnType.MOB_SUMMONED)
        {
            this.wakeAtOnce = true;
        }
        this.home = this.position();
        return out;
    }

    /**
     * A fighting Lord of the Flock (for {@code /dross boss summon trickster} and the tests): its model's ground at
     * {@code ground}, facing {@code yaw}; awake at once unless {@code dormant}.
     */
    @Nullable
    public static Trickster spawnBoss(ServerLevel level, Vec3 ground, float yaw, boolean dormant)
    {
        Trickster boss = ModEntities.TRICKSTER.get().create(level);
        if (boss == null)
        {
            return null;
        }
        boss.moveTo(ground.x, ground.y + TricksterTuning.HOVER, ground.z, yaw, 0.0F);
        boss.setFacing(yaw);
        ForgeEventFactory.onFinalizeSpawn(boss, level, level.getCurrentDifficultyAt(boss.blockPosition()),
                dormant ? MobSpawnType.STRUCTURE : MobSpawnType.COMMAND, null, null);
        boss.home = boss.position();
        level.addFreshEntity(boss);
        return boss;
    }

    /** One on show: frozen, unhurtable, its crows on it, standing idle. */
    @Nullable
    public static Trickster spawnShowcase(ServerLevel level, Vec3 ground, float yaw)
    {
        Trickster boss = ModEntities.TRICKSTER.get().create(level);
        if (boss == null)
        {
            return null;
        }
        boss.setShowcaseFlag(true);
        boss.setPersistenceRequired();
        boss.moveTo(ground.x, ground.y + TricksterTuning.HOVER, ground.z, yaw, 0.0F);
        boss.setFacing(yaw);
        boss.phase = Phase.FIGHT;
        boss.anim.play(TricksterAnims.IDLE, 0);
        level.addFreshEntity(boss);
        return boss;
    }

    // ---------------------------------------------------------------- the fight (server)

    @Override
    public void tick()
    {
        super.tick();
        if (!this.level().isClientSide && !this.isShowcase())
        {
            this.setEvil(this.stage >= 3);
            this.setScytheStowed(this.phase == Phase.STALK && this.stalkStep == Stalk.GLIDING);
            if (this.tickCount % TricksterTuning.EVIL_SHARE_EVERY == 0)
            {
                this.shareLook();
            }
            this.bossScale.tick(this);
            if (this.phase != Phase.DORMANT && this.phase != Phase.DEAD && this.isAlive())
            {
                this.updateBossBar();
            }
        }
    }

    @Override
    protected void customServerAiStep()
    {
        super.customServerAiStep();
        if (this.isShowcase() || this.isDeadOrDying())
        {
            return;
        }
        this.floating = this.phase != Phase.SINK && this.phase != Phase.UNDER && this.phase != Phase.RISE;
        if (this.wakeAtOnce && this.phase == Phase.DORMANT)
        {
            this.wakeAtOnce = false;
            this.wake(this.nearestPlayer(TricksterTuning.FOLLOW_RANGE));
        }
        switch (this.phase)
        {
            case DORMANT -> this.dormantTick();
            case WAKING -> this.wakingTick();
            case ARMING -> this.armingTick();
            case OPENING -> this.openingTick();
            case FIGHT, MOVE -> this.fightTick();
            case LAUGH -> this.laughTick();
            case SINK -> this.sinkTick();
            case UNDER -> this.underTick();
            case RISE -> this.riseTick();
            case FIELD -> this.fieldTick();
            case POSTS -> this.postsTick();
            case STALK -> this.stalkTick();
            case BURST -> this.burstTick();
            case SPRING -> this.springTick();
            default -> this.holdStill();
        }
        if (this.phase == Phase.FIGHT && this.tickCount % TricksterTuning.CROW_REGROW_EVERY == 0)
        {
            this.regrowCrow();
        }
        if (this.lastLaughUntil > 0L && this.level().getGameTime() >= this.lastLaughUntil)
        {
            this.endLastLaugh(false);
        }
        if (this.isScytheOut() && this.tickCount % 20 == 0)
        {
            this.checkScythe();
        }
    }

    private void dormantTick()
    {
        this.holdStill();
        this.anim.loop(TricksterAnims.DORMANT, LOOP_BLEND);
        if (this.tickCount % TricksterTuning.WAKE_CHECK_EVERY != 0)
        {
            return;
        }
        Player player = this.nearestPlayer(TricksterTuning.WAKE_RANGE);
        if (player != null)
        {
            this.wake(player);
            return;
        }
        LivingEntity enemy = Rage.nearestEnemy(this);
        if (enemy != null)
        {
            this.wake(enemy);
        }
    }

    /** He wakes: head snaps up, eyes light, a cackle, his crows flap up, and he lifts off (then fights {@code by}). */
    public void wake(@Nullable LivingEntity by)
    {
        if (this.phase != Phase.DORMANT || this.isShowcase())
        {
            return;
        }
        this.phase = Phase.WAKING;
        this.setTarget(by);
        this.anim.play(TricksterAnims.WAKE, MOVE_BLEND);
        this.wokeOnPost = this.postBehind();
        if (this.home == null)
        {
            this.home = this.position();
        }
    }

    /** True if his scarecrow post (its logs) stands behind him, where he hangs on it at home. */
    private boolean postBehind()
    {
        double yaw = Math.toRadians(this.getYRot());
        double behind = TricksterAnims.POST_BEHIND;
        BlockPos at = BlockPos.containing(this.getX() + Math.sin(yaw) * behind, this.getY() - TricksterTuning.HOVER + 0.5D,
                this.getZ() - Math.cos(yaw) * behind);
        return this.level().getBlockState(at).is(BlockTags.LOGS);
    }

    /**
     * Woken on his post, from his wake's {@code free} moment he floats {@link TricksterTuning#POST_DRIFT} blocks away from
     * it (eased over {@link TricksterTuning#POST_DRIFT_TICKS} ticks), so taking his scythe and his laugh, which reach
     * behind him, clear it (measured: at the post his hat went 5.4 units into its logs as he took his scythe, a crow 8
     * during his laugh; a block out, nothing).
     */
    private void tickPostDrift()
    {
        if (this.wokeOnPost && this.driftFrom == null && this.anim.playing() >= this.anim.blend() + TricksterAnims.WAKE.cueTick("free"))
        {
            double yaw = Math.toRadians(this.getYRot());
            this.driftFrom = this.position();
            this.driftTo = this.driftFrom.add(-Math.sin(yaw) * TricksterTuning.POST_DRIFT, 0.0D, Math.cos(yaw) * TricksterTuning.POST_DRIFT);
            this.driftTick = 0;
            this.wokeOnPost = false;
        }
        if (this.driftFrom != null && this.driftTick < TricksterTuning.POST_DRIFT_TICKS)
        {
            this.driftTick++;
            float s = (float) this.driftTick / TricksterTuning.POST_DRIFT_TICKS;
            Vec3 at = this.driftFrom.lerp(this.driftTo, s * s * (3.0F - 2.0F * s));
            this.setPos(at.x, at.y, at.z);
            if (this.driftTick >= TricksterTuning.POST_DRIFT_TICKS)
            {
                this.driftFrom = null;
            }
        }
    }

    private void wakingTick()
    {
        this.holdStill();
        // (hooked on his post until his wake's free moment: he turns only once he's off it)
        boolean hooked = this.wokeOnPost && this.anim.playing() < this.anim.blend() + TricksterAnims.WAKE.cueTick("free");
        if (this.getTarget() != null && !hooked)
        {
            this.faceToward(this.getTarget().position());
        }
        this.tickPostDrift();
        if (this.anim.ended())
        {
            // (the opening, the user, November 30, 2026: "he wakes up, then gets his scythe, then does his laugh and
            // starts the fight": his crows bring his scythe (arm), then his whisper-scream laugh, then the fight)
            this.phase = Phase.ARMING;
            this.anim.play(TricksterAnims.ARM, MOVE_BLEND);
        }
    }

    /** The opening, after his wake: his crows fetch his scythe and he takes it (arm), then he laughs. */
    private void armingTick()
    {
        this.holdStill();
        this.tickPostDrift();
        if (this.getTarget() != null)
        {
            this.faceToward(this.getTarget().position());
        }
        if (this.anim.ended())
        {
            this.phase = Phase.OPENING;
            this.playLaugh(OPENING_LAUGH);
        }
    }

    /** The opening's last part: his laugh (the whisper-scream), then the fight starts. */
    private void openingTick()
    {
        this.holdStill();
        if (this.getTarget() != null)
        {
            this.faceToward(this.getTarget().position());
        }
        if (this.anim.ended())
        {
            this.phase = Phase.FIGHT;
            this.pause = TricksterTuning.PAUSE[0];
            this.fieldReadyAt = this.level().getGameTime() + TricksterTuning.FIELD_COOLDOWN;
        }
    }

    /** True while his opening still holds him (his wake before its {@code free} moment, taking his scythe, his laugh):
     *  he can't be hurt. */
    private boolean stillWaking()
    {
        return this.phase == Phase.ARMING || this.phase == Phase.OPENING || this.phase == Phase.WAKING
                && this.anim.playing() < this.anim.blend() + TricksterAnims.WAKE.cueTick("free");
    }

    private void fightTick()
    {
        this.updateTarget();
        LivingEntity target = this.getTarget();
        if (target == null)
        {
            this.move = null;
            this.phase = Phase.FIGHT;
            this.noTarget();
            return;
        }
        this.watch(target);
        double dist = this.flatDistance(target.position());
        if (this.phase == Phase.MOVE && this.move != null)
        {
            this.tickMove(target, dist);
            return;
        }
        this.phase = Phase.FIGHT;
        if (this.stage >= 2 && this.level().getGameTime() >= this.fieldReadyAt && dist <= TricksterTuning.FIELD_RANGE
                && this.lastLaughUntil == 0L && this.stalkLungesLeft == 0)
        {
            this.startField(false);
            return;
        }
        if (this.stuckTicks > UNSTICK_AFTER)
        {
            this.stuckTicks = 0;
            this.startSink(Kind.UNSTICK);
            return;
        }
        this.chase(target, dist);
        if (this.pause > 0)
        {
            this.pause--;
        }
        else if (this.stalkLungesLeft > 0)
        {
            // (the corn stands: nothing else but his lunges out of it, two or three)
            if (this.cornStands())
            {
                this.startStalkRound();
                return;
            }
            this.stalkLungesLeft = 0;
        }
        else
        {
            TricksterMove m = this.pick(target, dist);
            if (m != null)
            {
                this.startMove(m, target, dist);
                return;
            }
        }
        this.gait(false);
    }

    /** His gait shows unless a once-animation (a flinch, the shriek) is still playing. */
    private void gait(boolean dashing)
    {
        if (!this.anim.current().loop() && !this.anim.ended() && !dashing)
        {
            return;
        }
        this.showGait(TricksterAnims.IDLE, dashing);
        if (this.tickCount % GLIDE_SOUND_EVERY == 0 && this.anim.is(TricksterAnims.GLIDE))
        {
            TricksterNoise.boss(this, "glide", 0.7F, 0.95F + this.random.nextFloat() * 0.1F); // his coat flapping
        }
    }

    /** His coat's flutter while he glides, every this many ticks. */
    private static final int GLIDE_SOUND_EVERY = 24;

    private void chase(LivingEntity target, double dist)
    {
        this.steerToward(target.position(), this.chaseSpeed(), TricksterTuning.CHASE_STOP);
        if (dist > 12.0D)
        {
            this.faceAlongMotion();
        }
        else
        {
            this.faceToward(target.position());
        }
    }

    private double chaseSpeed()
    {
        return TricksterTuning.CHASE_SPEED[Mth.clamp(this.stage, 1, 3) - 1];
    }

    /** Nobody to fight: he hovers, drifting back towards where he started once he's wandered off. */
    private void noTarget()
    {
        if (this.home != null && this.flatDistance(this.home) > TricksterTuning.HOME_DRIFT)
        {
            this.steerToward(this.home, TricksterTuning.HOME_SPEED, 1.0D);
            this.faceAlongMotion();
        }
        else
        {
            this.holdStill();
        }
        this.gait(false);
    }

    private double flatDistance(Vec3 to)
    {
        double dx = to.x - this.getX();
        double dz = to.z - this.getZ();
        return Math.sqrt(dx * dx + dz * dz);
    }

    @Nullable
    private Player nearestPlayer(double range)
    {
        if (!(this.level() instanceof ServerLevel level))
        {
            return null;
        }
        Player best = null;
        double bestDistance = range * range;
        for (ServerPlayer player : level.players())
        {
            if (!BossRules.inFight(player) || BossLocks.isLockedFor(this, player))
            {
                continue;
            }
            double d = player.distanceToSqr(this);
            if (d <= bestDistance)
            {
                bestDistance = d;
                best = player;
            }
        }
        return best;
    }

    /** Whom he fights: a raged enemy first (raged), else the one he fights while they're still fair game, else the
     *  nearest player in his fight, else whatever hurt him. */
    private void updateTarget()
    {
        LivingEntity enemy = Rage.nearestEnemy(this);
        if (enemy != null)
        {
            this.setTarget(enemy);
            return;
        }
        LivingEntity target = this.getTarget();
        double range = TricksterTuning.FOLLOW_RANGE;
        boolean fair = target != null && target.isAlive() && target.level() == this.level()
                && target.distanceToSqr(this) <= range * range * 2.25D
                && (!(target instanceof Player player) || BossRules.inFight(player) && !BossLocks.isLockedFor(this, player))
                && (!(target instanceof TricksterKin) || Rage.areEnemies(this, target));
        if (fair && (target instanceof Player || this.tickCount % 20 != 0))
        {
            return;
        }
        Player player = this.nearestPlayer(range);
        if (player != null)
        {
            this.setTarget(player);
            return;
        }
        if (fair)
        {
            return;
        }
        LivingEntity hurtBy = this.getLastHurtByMob();
        this.setTarget(hurtBy != null && hurtBy.isAlive() && hurtBy.distanceToSqr(this) <= range * range
                && !(hurtBy instanceof TricksterKin && !Rage.areEnemies(this, hurtBy)) ? hurtBy : null);
    }

    // ---------------------------------------------------------------- his moves (TricksterMove)

    /** Rolls a move from his table, or null if none can be made now. */
    @Nullable
    private TricksterMove pick(LivingEntity target, double dist)
    {
        long now = this.level().getGameTime();
        List<TricksterMove> moves = new ArrayList<>();
        List<Integer> weights = new ArrayList<>();
        int total = 0;
        for (TricksterMove m : TricksterMove.values())
        {
            if (now < this.readyAt[m.ordinal()] || !this.canStart(m, target, dist))
            {
                continue;
            }
            if (this.lastLaughUntil > 0L && m != TricksterMove.SWIPE && m != TricksterMove.DASH && m != TricksterMove.LOB)
            {
                continue; // (among his copies he only chases and swipes: his crows stay on him, the tell)
            }
            int w = m.weight(this.stage, dist);
            if (w > 0)
            {
                moves.add(m);
                weights.add(w);
                total += w;
            }
        }
        if (total <= 0)
        {
            return null;
        }
        int roll = this.random.nextInt(total);
        for (int i = 0; i < moves.size(); i++)
        {
            roll -= weights.get(i);
            if (roll < 0)
            {
                return moves.get(i);
            }
        }
        return moves.get(moves.size() - 1);
    }

    /** A move's own condition, past its range and cooldown. */
    private boolean canStart(TricksterMove m, LivingEntity target, double dist)
    {
        return switch (m)
        {
            case SEND_CROWS -> this.crowCount() >= TricksterTuning.SEND_CROWS_MIN;
            case DASH -> this.hasLineOfSight(target) && this.clearRun(target.position());
            case SWIPE -> !this.isScytheOut();                  // (no swipes while his scythe is out)
            case SCYTHE -> !this.isScytheOut() && this.hasLineOfSight(target);
            case CORN -> !this.cornStands();
            case TORRENT, CROW_LINE -> this.hasLineOfSight(target);
            default -> true;
        };
    }

    /** No wall between him and that spot for his dash (his middle's line, at his height). */
    private boolean clearRun(Vec3 to)
    {
        Vec3 from = new Vec3(this.getX(), this.getY() + 1.0D, this.getZ());
        Vec3 end = new Vec3(to.x, this.getY() + 1.0D, to.z);
        return this.level().clip(new net.minecraft.world.level.ClipContext(from, end,
                net.minecraft.world.level.ClipContext.Block.COLLIDER, net.minecraft.world.level.ClipContext.Fluid.NONE,
                this)).getType() == net.minecraft.world.phys.HitResult.Type.MISS;
    }

    private void startMove(TricksterMove m, LivingEntity target, double dist)
    {
        this.accel = TricksterTuning.ACCEL;
        this.move = m;
        this.moveTicks = 0;
        this.phase = Phase.MOVE;
        this.readyAt[m.ordinal()] = this.level().getGameTime() + m.cooldown(this.stage);
        switch (m)
        {
            case SWIPE -> this.anim.play(this.stage >= 3 ? TricksterAnims.SWIPE3 : TricksterAnims.SWIPE, MOVE_BLEND);
            case SEND_CROWS ->
            {
                this.sending.clear();
                List<Integer> perched = new ArrayList<>();
                for (int i = 0; i < TricksterAnims.CROWS; i++)
                {
                    if (this.hasCrow(i))
                    {
                        perched.add(i);
                    }
                }
                Collections.shuffle(perched, new java.util.Random(this.random.nextLong()));
                int n = Math.min(perched.size(), TricksterTuning.CROWS_SENT[Mth.clamp(this.stage, 1, 3) - 1]);
                for (int i = 0; i < n; i++)
                {
                    this.sending.add(perched.get(i));
                }
                Collections.sort(this.sending);
                this.anim.play(TricksterAnims.SEND_CROWS, MOVE_BLEND);
            }
            case LOB -> this.anim.play(this.stage >= 3 ? TricksterAnims.LOB3
                    : this.stage == 2 ? TricksterAnims.LOB2 : TricksterAnims.LOB, MOVE_BLEND);
            case SCYTHE -> this.anim.play(TricksterAnims.THROW_SCYTHE, MOVE_BLEND);
            case CORN -> this.anim.play(TricksterAnims.RAISE_CORN, MOVE_BLEND);
            case TORRENT ->
            {
                this.torrentOut = 0;
                this.anim.play(TricksterAnims.TORRENT, MOVE_BLEND);
            }
            case CROW_LINE ->
            {
                this.lineDir = null;
                this.anim.play(TricksterAnims.CROW_LINE, MOVE_BLEND);
            }
            case FAKE_LAUGH -> this.startSink(Kind.FAKE);
            case DASH ->
            {
                Vec3 lead = this.motionOf(target).scale(dist / TricksterTuning.DASH_SPEED);
                if (lead.length() > TricksterTuning.DASH_LEAD_MAX)
                {
                    lead = lead.normalize().scale(TricksterTuning.DASH_LEAD_MAX);
                }
                this.dashSpot = target.position().add(lead);
                TricksterNoise.boss(this, "dash", 1.4F, 1.0F);
                this.showGait(TricksterAnims.IDLE, true);
            }
        }
    }

    private void tickMove(LivingEntity target, double dist)
    {
        TricksterMove m = this.move;
        this.moveTicks++;
        TricksterAnims.Anim playing = this.anim.current();
        switch (m)
        {
            case SWIPE ->
            {
                int first = this.anim.blend() + playing.cueTick("hit1");
                if (this.anim.playing() < first - 1 && dist > TricksterTuning.SWIPE_LUNGE_TO)
                {
                    this.steerToward(target.position(), TricksterTuning.SWIPE_LUNGE_SPEED, TricksterTuning.SWIPE_LUNGE_TO);
                }
                else
                {
                    this.holdStill();
                }
                if (!this.committed(playing))
                {
                    this.faceToward(target.position());
                }
                if (this.anim.ended())
                {
                    this.endMove();
                }
            }
            case SEND_CROWS ->
            {
                this.holdStill();
                this.faceToward(target.position());
                if (this.anim.ended())
                {
                    this.endMove();
                }
            }
            case LOB ->
            {
                this.holdStill();
                if (this.anim.playing() < this.anim.blend() + playing.cueTick("release") - 2)
                {
                    this.faceToward(target.position());
                }
                if (this.anim.ended())
                {
                    this.endMove();
                }
            }
            case SCYTHE ->
            {
                this.holdStill();
                if (this.anim.playing() < this.anim.blend() + playing.cueTick("throw") - 2)
                {
                    this.faceToward(target.position());
                }
                if (this.anim.ended())
                {
                    this.endMove();
                }
            }
            case CORN ->
            {
                this.holdStill();
                this.faceToward(target.position());
                if (this.anim.ended())
                {
                    this.move = null;
                    this.beginStalk();
                }
            }
            case TORRENT ->
            {
                this.holdStill();
                int pourFrom = this.anim.blend() + playing.cueTick("pour");
                if (this.anim.playing() < pourFrom)
                {
                    this.faceToward(target.position());
                }
                else if (this.anim.playing() < this.anim.blend() + playing.cueTick("stop"))
                {
                    this.turnLimited(target.position(), TricksterTuning.TORRENT_TURN);
                }
                if (this.anim.ended())
                {
                    this.endMove();
                }
            }
            case FAKE_LAUGH ->
            {
                this.endMove(); // (his sink took over: startSink)
            }
            case CROW_LINE ->
            {
                this.holdStill();
                int launch = this.anim.blend() + playing.cueTick("launch");
                int stop = this.anim.blend() + playing.cueTick("stop");
                if (this.anim.playing() < launch)
                {
                    this.faceToward(target.position());
                }
                else if (this.anim.playing() <= stop)
                {
                    this.sendLineCrow(target);
                }
                if (this.anim.ended())
                {
                    this.endMove();
                }
            }
            case DASH ->
            {
                Vec3 d = new Vec3(this.dashSpot.x - this.getX(), 0.0D, this.dashSpot.z - this.getZ());
                double left = d.length();
                if (dist <= TricksterTuning.DASH_INTO_SWIPE)
                {
                    if (this.isScytheOut())
                    {
                        this.endMove();                      // (no swipes while his scythe is out)
                    }
                    else
                    {
                        this.startMove(TricksterMove.SWIPE, target, dist); // straight into a swipe
                    }
                    return;
                }
                if (left < 1.2D || this.moveTicks > TricksterTuning.DASH_MAX_TICKS || this.stuckTicks > 6)
                {
                    this.endMove();
                    return;
                }
                this.want = d.scale(TricksterTuning.DASH_SPEED / left);
                this.accel = TricksterTuning.DASH_ACCEL;
                this.faceAlongMotion();
                this.gait(true);
            }
        }
    }

    /** True within {@link TricksterTuning#SWIPE_COMMIT} ticks before one of the swipe's rakes: he holds his aim. */
    private boolean committed(TricksterAnims.Anim playing)
    {
        int now = this.anim.playing() - this.anim.blend();
        for (String hit : List.of("hit1", "hit2", "hit3"))
        {
            if (playing.cues().containsKey(hit))
            {
                int at = playing.cueTick(hit);
                if (now >= at - TricksterTuning.SWIPE_COMMIT && now <= at)
                {
                    return true;
                }
            }
        }
        return false;
    }

    private void endMove()
    {
        this.accel = TricksterTuning.ACCEL;
        this.move = null;
        this.phase = Phase.FIGHT;
        this.pause = TricksterTuning.PAUSE[Mth.clamp(this.stage, 1, 3) - 1];
    }

    /** Server, every tick: what happens at his animations' moments (also dead, and on show). */
    @Override
    protected void animationTick(TricksterAnims.Anim playing)
    {
        if (this.isShowcase())
        {
            this.showcaseTick(playing);
            return;
        }
        this.cueSounds(playing);
        String name = playing.name();
        if ((name.equals("swipe") || name.equals("swipe3")) && this.move == TricksterMove.SWIPE)
        {
            float scale = this.damageScale();
            if (this.anim.at("hit1"))
            {
                this.rake(TricksterTuning.SWIPE_DAMAGE_1 * scale);
            }
            if (this.anim.at("hit2"))
            {
                this.rake(TricksterTuning.SWIPE_DAMAGE_2 * scale);
            }
            if (this.anim.at("hit3"))
            {
                this.rake(TricksterTuning.SWIPE_DAMAGE_3 * scale);
            }
        }
        else if (name.equals("send_crows") && this.move == TricksterMove.SEND_CROWS)
        {
            for (int k = 0; k < this.sending.size(); k++)
            {
                if (this.anim.atTick(launchTick(playing, this.sending.get(k), k, this.sending.size())))
                {
                    this.launchCrow(this.sending.get(k), PlagueCrow.Mode.ATTACK);
                }
            }
        }
        else if ((name.equals("lob") || name.equals("lob2") || name.equals("lob3")) && this.move == TricksterMove.LOB
                && this.anim.at("release"))
        {
            this.throwGourds();
        }
        else if (name.equals("throw_scythe") && this.move == TricksterMove.SCYTHE && this.anim.at("throw"))
        {
            this.throwScythe();
        }
        else if (name.equals("raise_corn") && this.move == TricksterMove.CORN && this.anim.at("corn"))
        {
            this.raiseCorn();
        }
        else if (name.equals("torrent") && this.move == TricksterMove.TORRENT)
        {
            int from = this.anim.blend() + playing.cueTick("pour");
            int to = this.anim.blend() + playing.cueTick("stop");
            if (this.anim.playing() >= from && this.anim.playing() < to)
            {
                this.pour();
            }
        }
        else if (name.startsWith("laugh_") && this.phase == Phase.LAUGH && this.anim.at("laugh") && this.clonesRun())
        {
            this.burstCrows();
        }
        else if (name.equals("laugh_manic") && this.phase == Phase.LAUGH && this.lastLaughOn && this.anim.at("split"))
        {
            this.spawnCopies();
        }
        else if (name.equals("death") && this.anim.at("scatter"))
        {
            for (int i = 0; i < TricksterAnims.CROWS; i++)
            {
                if (this.hasCrow(i))
                {
                    this.launchCrow(i, PlagueCrow.Mode.FLEE);
                }
            }
        }
        else if (name.equals("arm") && this.anim.at("puff"))
        {
            this.scythePuff();
        }
    }

    /** The puff of green smoke his scythe appears in among his crows (the opening's arm, at its {@code puff}). */
    private void scythePuff()
    {
        if (!(this.level() instanceof ServerLevel level))
        {
            return;
        }
        float[] p = TricksterAnims.PUFF_AT;
        Vec3 at = this.modelPoint(p[0], p[1], p[2]);
        level.sendParticles(new DustParticleOptions(DrossColors.vector(DrossColors.TRICKSTER_SCYTHE_PUFF), 2.2F),
                at.x, at.y, at.z, 46, 0.7D, 0.9D, 0.7D, 0.02D);
        level.sendParticles(new DustParticleOptions(DrossColors.vector(DrossColors.TRICKSTER_SCYTHE_PUFF_DARK), 1.8F),
                at.x, at.y, at.z, 28, 0.9D, 1.1D, 0.9D, 0.02D);
        level.sendParticles(ParticleTypes.SMOKE, at.x, at.y, at.z, 18, 0.5D, 0.7D, 0.5D, 0.03D);
    }

    /** The tick (after the blend) the crow on perch {@code perch}, the {@code k}th of {@code n} sent, leaves. */
    static int launchTick(TricksterAnims.Anim sendCrows, int perch, int k, int n)
    {
        String key = "crow_" + perch;
        if (sendCrows.cues().containsKey(key))
        {
            return sendCrows.cueTick(key);
        }
        return sendCrows.cueTick("crows") + (n <= 1 ? 0 : k * TricksterTuning.CROW_LAUNCH_SPREAD / (n - 1));
    }

    /**
     * His animations' sounds (in the fight and on show). They're made with their beats in them (tools/trickster/
     * sounds.py), so most play once as their animation starts: the wake, sending the crows, the sink, the rise, the
     * death (its scream, the crows, the thud and the hat all in it); the swipe at each rake, the lob's pull at its
     * {@code reach} and its throw at {@code release}, the laugh at its {@code laugh} moment.
     */
    private void cueSounds(TricksterAnims.Anim playing)
    {
        float pitch = 0.95F + this.random.nextFloat() * 0.1F;
        boolean start = this.anim.atTick(0);
        switch (playing.name())
        {
            case "wake" ->
            {
                if (start)
                {
                    TricksterNoise.boss(this, "wake", 2.0F, 1.0F);
                }
            }
            case "swipe", "swipe3" ->
            {
                for (String hit : List.of("hit1", "hit2", "hit3"))
                {
                    if (playing.cues().containsKey(hit) && this.anim.at(hit))
                    {
                        TricksterNoise.boss(this, "swipe", 1.3F, pitch);
                    }
                }
            }
            case "send_crows" ->
            {
                if (start)
                {
                    TricksterNoise.boss(this, "send_crows", 1.6F, pitch);
                }
            }
            case "lob", "lob2", "lob3" ->
            {
                if (this.anim.at("reach"))
                {
                    TricksterNoise.boss(this, "lob_pull", 1.2F, pitch);
                }
                if (this.anim.at("release"))
                {
                    TricksterNoise.boss(this, "lob_throw", 1.2F, pitch);
                }
            }
            case "laugh_whisper", "laugh_rising", "laugh_manic" ->
            {
                // (each laugh's body goes with its own sound version, on the animation's first beat)
                if (this.anim.at("laugh"))
                {
                    TricksterNoise.boss(this, "laugh.v" + laughVersionOf(playing), 3.0F, 1.0F);
                }
                if (playing.name().equals("laugh_manic") && this.anim.at("split") && this.lastLaughOn)
                {
                    TricksterNoise.boss(this, "last_laugh_split", 2.0F, 1.0F);
                }
            }
            case "throw_scythe" ->
            {
                if (this.anim.at("throw"))
                {
                    TricksterNoise.boss(this, "scythe_throw", 1.6F, 1.0F);
                }
            }
            case "catch_scythe" ->
            {
                if (this.anim.at("catch"))
                {
                    TricksterNoise.boss(this, "scythe_catch", 1.4F, pitch);
                }
            }
            case "raise_corn" ->
            {
                if (this.anim.at("corn"))
                {
                    TricksterNoise.boss(this, "corn_rise", 2.0F, 1.0F);
                }
            }
            case "torrent" ->
            {
                if (this.anim.at("open"))
                {
                    TricksterNoise.boss(this, "torrent", 2.5F, 1.0F);
                }
            }
            case "rise" ->
            {
                if (start)
                {
                    TricksterNoise.boss(this, "rise", 1.5F, pitch);
                }
            }
            case "arm" ->
            {
                if (this.anim.at("crows"))
                {
                    TricksterNoise.boss(this, "arm_crows", 1.6F, pitch);
                }
                if (this.anim.at("puff"))
                {
                    TricksterNoise.boss(this, "scythe_puff", 1.6F, 1.0F);
                }
                if (this.anim.at("catch"))
                {
                    TricksterNoise.boss(this, "scythe_catch", 1.4F, pitch);
                }
                if (this.anim.at("twirl"))
                {
                    TricksterNoise.boss(this, "scythe_twirl", 1.4F, pitch);
                }
            }
            case "sink" ->
            {
                if (start)
                {
                    TricksterNoise.boss(this, "sink", 1.5F, pitch);
                }
            }
            case "death" ->
            {
                if (start)
                {
                    TricksterNoise.boss(this, "death", 3.0F, 1.0F);
                }
            }
            default ->
            {
            }
        }
    }

    /** The sound version of a laugh animation: the whisper-scream is laugh.v4, the rising cackle v1, the manic stutter v3. */
    static int laughVersionOf(TricksterAnims.Anim laugh)
    {
        return switch (laugh.name())
        {
            case "laugh_whisper" -> 4;
            case "laugh_rising" -> 1;
            default -> 3;
        };
    }

    /** The laugh animation of a sound version (1, 3 or 4; 0 or anything else: one of the three at random). */
    private TricksterAnims.Anim laughAnimOf(int version)
    {
        return switch (version == 0 ? new int[] {OPENING_LAUGH, STAGE2_LAUGH, STAGE3_LAUGH}[this.random.nextInt(3)] : version)
        {
            case OPENING_LAUGH -> TricksterAnims.LAUGH_WHISPER;
            case STAGE2_LAUGH -> TricksterAnims.LAUGH_RISING;
            default -> TricksterAnims.LAUGH_MANIC;
        };
    }

    /** He laughs: this version's animation (0: one of his three at random), its sound on its first beat. */
    private void playLaugh(int version)
    {
        this.anim.play(this.laughAnimOf(version), MOVE_BLEND);
    }

    /** One rake of his sleeve (his reach and arc, knocked back). */
    private void rake(float damage)
    {
        this.rake(damage, TricksterTuning.SWIPE_REACH, TricksterTuning.SWIPE_ARC, TricksterTuning.SWIPE_KNOCKBACK,
                TricksterTuning.SWIPE_LIFT);
    }

    /** The rotten pumpkins out of his sleeve at the lob's release, leading his target: one in stage 1, a fan of two in
     *  stage 2, of three in stage 3 (round 4, the user, December 18, 2026: "stage 1 he can throw 1 bomb, stage 2 he
     *  throws 2 and 3 he throws 3"). */
    private void throwGourds()
    {
        LivingEntity target = this.getTarget();
        if (target == null || !(this.level() instanceof ServerLevel level))
        {
            return;
        }
        float[] r = this.stage >= 3 ? TricksterAnims.LOB3_RELEASE
                : this.stage == 2 ? TricksterAnims.LOB2_RELEASE : TricksterAnims.GOURD_RELEASE;
        Vec3 from = this.modelPoint(r[0], r[1], r[2]);
        double dist = this.flatDistance(target.position());
        int flight = Mth.clamp((int) Math.round(TricksterTuning.LOB_FLIGHT_BASE + dist * TricksterTuning.LOB_FLIGHT_PER_BLOCK),
                TricksterTuning.LOB_FLIGHT_MIN, TricksterTuning.LOB_FLIGHT_MAX);
        Vec3 lead = this.motionOf(target).scale(flight);
        if (lead.length() > TricksterTuning.LOB_LEAD_MAX)
        {
            lead = lead.normalize().scale(TricksterTuning.LOB_LEAD_MAX);
        }
        Vec3 aim = target.position().add(lead);
        int count = Mth.clamp(this.stage, 1, 3);
        for (int i = 0; i < count; i++)
        {
            float turn = (i - (count - 1) * 0.5F) * TricksterTuning.LOB3_FAN;
            Vec3 spot = turnAbout(aim, this.position(), turn);
            RotGourd gourd = RotGourd.thrown(level, this, from);
            gourd.aim(spot, flight);
            level.addFreshEntity(gourd);
        }
    }

    /** {@code spot} turned {@code degrees} round {@code centre} (along the ground). */
    private static Vec3 turnAbout(Vec3 spot, Vec3 centre, float degrees)
    {
        if (degrees == 0.0F)
        {
            return spot;
        }
        double a = Math.toRadians(degrees);
        double dx = spot.x - centre.x;
        double dz = spot.z - centre.z;
        return new Vec3(centre.x + dx * Math.cos(a) - dz * Math.sin(a), spot.y, centre.z + dx * Math.sin(a) + dz * Math.cos(a));
    }

    // ---------------------------------------------------------------- his crows

    /** The crow on perch {@code perch} leaves it (the perch shows no crow) as a {@link PlagueCrow} doing {@code mode}. */
    private void launchCrow(int perch, PlagueCrow.Mode mode)
    {
        if (!this.hasCrow(perch) || !(this.level() instanceof ServerLevel level))
        {
            return;
        }
        this.setCrow(perch, false);
        PlagueCrow crow = PlagueCrow.launch(level, mode == PlagueCrow.Mode.FLEE ? null : this, this.perch(perch),
                this.getYRot(), perch, mode, this.getTarget(), this.fieldCenter);
        if (crow != null && mode != PlagueCrow.Mode.FLEE)
        {
            Rage.recruit(crow, this);
        }
    }

    /** At the field's laugh every crow on him bursts into the air and swirls over the field as one flock (those out too). */
    private void burstCrows()
    {
        for (int i = 0; i < TricksterAnims.CROWS; i++)
        {
            if (this.hasCrow(i))
            {
                this.launchCrow(i, PlagueCrow.Mode.FLOCK);
            }
        }
        for (PlagueCrow crow : this.crowsOut())
        {
            crow.joinFlock(this.fieldCenter);
        }
    }

    /**
     * The crows perched on a clone that pops fly off it: home to his free perches (into the flock while the field
     * stands), or away if he has no free perch.
     */
    void releaseCrows(TricksterClone clone)
    {
        if (!(this.level() instanceof ServerLevel level))
        {
            return;
        }
        boolean field = this.fieldUnderway();
        List<Integer> free = this.freePerches();
        for (int i = 0; i < TricksterAnims.CROWS; i++)
        {
            if (!clone.hasCrow(i))
            {
                continue;
            }
            clone.setCrow(i, false);
            int home = free.isEmpty() ? -1 : free.remove(0);
            PlagueCrow crow = PlagueCrow.launch(level, home < 0 || !this.isAlive() ? null : this, clone.perch(i),
                    clone.getYRot(), home, home < 0 || !this.isAlive() ? PlagueCrow.Mode.FLEE
                            : field ? PlagueCrow.Mode.FLOCK : PlagueCrow.Mode.RETURN, null, this.fieldCenter);
            if (crow != null && home >= 0)
            {
                Rage.recruit(crow, this);
            }
        }
    }

    /** His perches with no crow on them and none of his crows out flying for them. */
    List<Integer> freePerches()
    {
        int claimed = this.crowBits();
        for (PlagueCrow crow : this.crowsOut())
        {
            if (crow.homePerch() >= 0)
            {
                claimed |= 1 << crow.homePerch();
            }
        }
        List<Integer> free = new ArrayList<>();
        for (int i = 0; i < TricksterAnims.CROWS; i++)
        {
            if ((claimed & (1 << i)) == 0)
            {
                free.add(i);
            }
        }
        return free;
    }

    /** Now and then a new crow flies in from afar to a perch whose crow was swatted. */
    private void regrowCrow()
    {
        List<Integer> free = this.freePerches();
        if (free.isEmpty() || !(this.level() instanceof ServerLevel level))
        {
            return;
        }
        int perch = free.get(this.random.nextInt(free.size()));
        double a = this.random.nextDouble() * Math.PI * 2.0D;
        Vec3 from = this.position().add(Math.cos(a) * TricksterTuning.CROW_REGROW_FROM, 6.0D,
                Math.sin(a) * TricksterTuning.CROW_REGROW_FROM);
        PlagueCrow crow = PlagueCrow.launch(level, this, from, (float) Math.toDegrees(a) + 90.0F, perch,
                PlagueCrow.Mode.RETURN, null, this.fieldCenter);
        if (crow != null)
        {
            Rage.recruit(crow, this);
        }
    }

    // ---------------------------------------------------------------- the clone moves: the Field of Scarecrows and the Posts

    /** True for the moves that put clones round his target (the Field, the Posts). */
    private boolean clonesRun()
    {
        return this.kind == Kind.FIELD || this.kind == Kind.POSTS;
    }

    /**
     * He laughs (he can't be hurt while he laughs), every crow on him bursts into the air, he sinks into the ground and
     * comes up in a ring round his target with his clones: the Field of Scarecrows or the Scarecrow Posts, which take
     * turns ({@code fromStageLine}: at a stage line, which is always the Field and starts that stage's laugh; else on his
     * own, about every {@link TricksterTuning#FIELD_COOLDOWN} ticks).
     */
    public void startField(boolean fromStageLine)
    {
        this.move = null;
        this.accel = TricksterTuning.ACCEL; // (a stage line or the Last Laugh can land mid-stalk)
        this.holdStill();
        this.stalkLungesLeft = 0;
        this.lastLaughOn = false;
        if (fromStageLine)
        {
            this.kind = Kind.FIELD;
            this.postsTurn = true;
        }
        else
        {
            this.kind = this.postsTurn ? Kind.POSTS : Kind.FIELD;
            this.postsTurn = !this.postsTurn;
        }
        LivingEntity target = this.getTarget();
        this.fieldCenter = target != null ? target.position() : this.position();
        this.fieldReadyAt = this.level().getGameTime() + TricksterTuning.FIELD_COOLDOWN;
        if (fromStageLine)
        {
            // (his laugh: the rising cackle as stage 2 begins, the manic stutter as stage 3 begins; his crows burst off
            // at its first beat)
            this.phase = Phase.LAUGH;
            this.playLaugh(this.stage >= 3 ? STAGE3_LAUGH : STAGE2_LAUGH);
        }
        else
        {
            // (on his own he doesn't laugh, the user, December 17, 2026: "make sure he doesn't laugh randomly, he only
            // laughs when he reaches a stage, each its own": his crows burst off and he sinks at once)
            this.burstCrows();
            this.startSink(this.kind);
        }
    }

    private void laughTick()
    {
        this.holdStill();
        if (this.getTarget() != null)
        {
            this.faceToward(this.getTarget().position());
        }
        if (this.anim.ended())
        {
            if (this.lastLaughOn)
            {
                // the Last Laugh: his copies are out; the clock of finding him starts now
                this.lastLaughOn = false;
                this.phase = Phase.FIGHT;
                this.pause = 6;
                this.lastLaughUntil = this.level().getGameTime() + TricksterTuning.LAST_LAUGH_TICKS;
                return;
            }
            this.startSink(this.kind);
        }
    }

    /** He sinks into the ground in a burst of straw ({@code kind}: to rise with his clones, to come up behind his target, or
     *  just near his target). */
    private void startSink(Kind kind)
    {
        this.move = null;
        this.kind = kind;
        if (kind != Kind.FIELD && kind != Kind.POSTS)
        {
            LivingEntity target = this.getTarget();
            this.fieldCenter = target != null ? target.position() : this.position();
        }
        this.phase = Phase.SINK;
        this.holdStill();
        this.setDeltaMovement(Vec3.ZERO);
        this.anim.play(TricksterAnims.SINK, MOVE_BLEND);
    }

    private void sinkTick()
    {
        this.holdStill();
        if (this.anim.at("gone") || this.anim.ended())
        {
            this.straw(this.position().subtract(0.0D, TricksterTuning.HOVER, 0.0D), 30);
            this.phase = Phase.UNDER;
            this.underTicks = 0;
            this.fakeTicks = 0;
            if (this.kind != Kind.FAKE)
            {
                this.planRing();
            }
        }
    }

    private void underTick()
    {
        this.holdStill();
        this.setDeltaMovement(Vec3.ZERO);
        if (this.kind == Kind.FAKE)
        {
            this.fakeTick();
            return;
        }
        if (this.underTicks++ == 0)
        {
            Vec3 spot = this.ring.get(this.realSlot);
            this.teleportTo(spot.x, spot.y, spot.z);
            this.setFacing(this.ringYaw.get(this.realSlot));
        }
        if (this.underTicks >= TricksterTuning.UNDER_TICKS)
        {
            this.rise();
        }
    }

    /** The ring round his target the field rises in (his own spot and his clones'), or one spot near it unstuck. */
    private void planRing()
    {
        this.ring.clear();
        this.ringYaw.clear();
        LivingEntity target = this.getTarget();
        Vec3 centre = target != null ? target.position() : this.fieldCenter;
        this.fieldCenter = centre;
        int s = Mth.clamp(this.stage, 1, 3) - 1;
        int slots = this.kind == Kind.POSTS ? Math.max(2, TricksterTuning.POSTS_TOTAL[s])
                : this.kind == Kind.FIELD ? TricksterTuning.FIELD_CLONES[s] + 1 : 1;
        double ringRadius = this.kind == Kind.POSTS ? TricksterTuning.POSTS_RING : TricksterTuning.FIELD_RING;
        double start = this.random.nextDouble() * Math.PI * 2.0D;
        for (int k = 0; k < slots; k++)
        {
            double a = start + k * Math.PI * 2.0D / slots;
            Vec3 spot = null;
            double[] radii = this.clonesRun() ? new double[] {ringRadius, 5.0D, 9.0D, 3.5D}
                    : new double[] {4.0D, 6.0D, 3.0D, 8.0D};
            for (double r : radii)
            {
                spot = this.roomAt(centre.x + Math.cos(a) * r, centre.y, centre.z + Math.sin(a) * r);
                if (spot != null)
                {
                    break;
                }
            }
            if (spot == null)
            {
                spot = this.position();
            }
            this.ring.add(spot);
            this.ringYaw.add((float) (Mth.atan2(centre.z - spot.z, centre.x - spot.x) * Mth.RAD_TO_DEG) - 90.0F);
        }
        this.realSlot = this.random.nextInt(slots);
    }

    /** His position over the ground at x, z if he'd fit there (his whole box, hovering), else null. */
    @Nullable
    private Vec3 roomAt(double x, double nearY, double z)
    {
        double ground = EmberBoss.groundUnder(this.level(), x, nearY, z);
        if (Math.abs(ground - nearY) > 6.0D)
        {
            return null;
        }
        Vec3 at = new Vec3(x, ground + TricksterTuning.HOVER, z);
        AABB box = this.getDimensions(this.getPose()).makeBoundingBox(at);
        return this.level().noCollision(this, box) ? at : null;
    }

    /**
     * He rises out of the ground, and his clones round him. His crows (the whole flock) keep circling over his target,
     * on nobody, until it's over ({@link #fieldUnderway}). The Posts rise with them (block displays, if
     * {@link TricksterTuning#POSTS_WOOD}), and he and his clones hang on them.
     */
    private void rise()
    {
        this.phase = Phase.RISE;
        this.anim.play(TricksterAnims.RISE, MOVE_BLEND);
        if (!this.clonesRun() || !(this.level() instanceof ServerLevel level))
        {
            return;
        }
        int s = Mth.clamp(this.stage, 1, 3) - 1;
        List<Integer> order = new ArrayList<>();
        for (int k = 0; k < this.ring.size(); k++)
        {
            if (k != this.realSlot)
            {
                order.add(k);
            }
        }
        Collections.shuffle(order, new java.util.Random(this.random.nextLong()));
        int attackers = this.kind == Kind.FIELD ? TricksterTuning.FIELD_ATTACKERS[s] : 0;
        this.clones.clear();
        for (int n = 0; n < order.size(); n++)
        {
            int k = order.get(n);
            TricksterClone clone = this.kind == Kind.POSTS
                    ? TricksterClone.spawnPosted(level, this, this.ring.get(k), this.ringYaw.get(k))
                    : TricksterClone.spawn(level, this, this.ring.get(k), this.ringYaw.get(k), TricksterTuning.CLONES_ATTACK && n < attackers);
            if (clone != null)
            {
                this.clones.add(clone.getUUID());
            }
        }
        if (this.kind == Kind.POSTS)
        {
            this.posts.clear();
            if (TricksterTuning.POSTS_WOOD)
            {
                for (int k = 0; k < this.ring.size(); k++)
                {
                    this.posts.addAll(TricksterPosts.raise(level, this.ring.get(k), this.ringYaw.get(k)));
                }
                TricksterNoise.boss(this, "posts_rise", 2.0F, 1.0F);
            }
        }
    }

    private void riseTick()
    {
        this.holdStill();
        this.setDeltaMovement(Vec3.ZERO);
        this.flockOverTarget();
        if (this.anim.ended())
        {
            if (this.kind == Kind.POSTS)
            {
                this.phase = Phase.POSTS;
                this.fieldTicks = 0;
                this.healed = 0.0F;
                this.setPosted(true);
                this.anim.play(TricksterAnims.POSTED, LOOP_BLEND);
            }
            else if (this.clonesRun())
            {
                this.phase = Phase.FIELD;
                this.fieldTicks = 0;
                this.healed = 0.0F;
                this.anim.play(TricksterAnims.REST, LOOP_BLEND);
            }
            else
            {
                this.phase = Phase.FIGHT;
                this.pause = 4;
            }
        }
    }

    /** True while his Posts stand (him hanging on his post among his posted clones). */
    public boolean inPosts()
    {
        return this.phase == Phase.POSTS;
    }

    /** Resting in the Field or hanging on his post, he heals (3 a second, at most {@link TricksterTuning#HEAL_MAX}). */
    private void healAmong()
    {
        this.fieldTicks++;
        if (this.healed < TricksterTuning.HEAL_MAX && this.getHealth() < this.getMaxHealth())
        {
            float amount = Math.min(TricksterTuning.HEAL_PER_TICK, TricksterTuning.HEAL_MAX - this.healed);
            this.heal(amount);
            this.healed += amount;
        }
        if (this.fieldTicks % TricksterTuning.HEAL_SOUND_EVERY == 0)
        {
            TricksterNoise.boss(this, this.healed < TricksterTuning.HEAL_MAX ? "heal" : "rest", 0.6F, 1.0F);
        }
    }

    private void fieldTick()
    {
        this.holdStill();
        this.anim.loop(TricksterAnims.REST, LOOP_BLEND);
        this.healAmong();
        this.flockOverTarget();
        if (this.kind == Kind.FIELD && (this.healed >= TricksterTuning.FIELD_POISON_HEAL
                || this.fieldTicks >= TricksterTuning.FIELD_POISON_AFTER_TICKS))
        {
            this.poisonField();
            return;
        }
        if (this.fieldTicks >= TricksterTuning.FIELD_TICKS)
        {
            this.endField(false);
        }
    }

    /** A clone of his Field of Scarecrows was hit, not him: it bursts into its own poison cloud and the field stands on
     *  (true; else false, an ordinary pop, which leaves its cloud too: {@link TricksterClone#popHit}). */
    public boolean wrongOneHit(TricksterClone clone)
    {
        if (this.kind != Kind.FIELD || this.phase != Phase.FIELD || !this.clones.contains(clone.getUUID()))
        {
            return false;
        }
        clone.popPoison();
        return true;
    }

    /** His Field of Scarecrows goes bad (he healed enough in it, or a clone was hit): every clone explodes into a poison
     *  cloud on the ground, and he fights on. */
    private void poisonField()
    {
        for (TricksterClone clone : this.clones())
        {
            clone.popPoison();
        }
        this.endField(false);
    }

    private void postsTick()
    {
        this.holdStill();
        this.anim.loop(TricksterAnims.POSTED, LOOP_BLEND);
        this.healAmong();
        this.flockOverTarget();
        if (this.fieldTicks >= TricksterTuning.POSTS_TICKS[Mth.clamp(this.stage, 1, 3) - 1])
        {
            this.endField(false);
        }
    }

    /**
     * The field (or the posts) ends: every clone pops, the crows come home. {@code found}: he was hit (he screeches and
     * fights on); else nobody found him in time (the Posts: everyone springs off and lunges, the clones fighting a few
     * seconds before they pop).
     */
    public void endField(boolean found)
    {
        if (this.kind == Kind.POSTS && (this.phase == Phase.POSTS || this.phase == Phase.RISE))
        {
            this.endPosts(found);
            return;
        }
        if (this.phase != Phase.FIELD && this.phase != Phase.RISE)
        {
            return;
        }
        this.popClones();
        for (PlagueCrow crow : this.crowsOut())
        {
            crow.goHome();
        }
        this.phase = Phase.FIGHT;
        this.fieldReadyAt = this.level().getGameTime() + TricksterTuning.FIELD_COOLDOWN;
        this.pause = TricksterTuning.PAUSE[Mth.clamp(this.stage, 1, 3) - 1];
        if (found)
        {
            TricksterNoise.boss(this, "shriek", 2.5F, 1.0F);
            this.anim.play(TricksterAnims.HURT, MOVE_BLEND);
            this.hurtAnimAt = this.tickCount;
        }
        else
        {
            this.anim.play(TricksterAnims.IDLE, LOOP_BLEND);
        }
    }

    /** The posts end: he tears off his post (a shriek if he was found) and springs, his clones with him or popping. */
    private void endPosts(boolean found)
    {
        this.setPosted(false);
        for (PlagueCrow crow : this.crowsOut())
        {
            crow.goHome();
        }
        if (found)
        {
            this.popClones();
            TricksterNoise.boss(this, "shriek", 2.5F, 1.0F);
        }
        else
        {
            for (TricksterClone clone : this.clones())
            {
                if (TricksterTuning.CLONES_ATTACK)
                {
                    clone.unpost(TricksterTuning.POSTS_SPRING_FIGHT);
                }
                else
                {
                    clone.pop();                    // (they never fight: they tear and burst into straw)
                }
            }
        }
        this.sinkPosts();
        this.springFound = found;
        this.phase = Phase.SPRING;
        this.fieldReadyAt = this.level().getGameTime() + TricksterTuning.FIELD_COOLDOWN;
        this.anim.play(TricksterAnims.SPRING, MOVE_BLEND);
    }

    /** He's free of his post: after his spring, a flinch if he was found, else straight at his target. */
    private void springTick()
    {
        this.holdStill();
        this.updateTarget();
        if (this.getTarget() != null)
        {
            this.faceToward(this.getTarget().position());
        }
        if (this.anim.ended())
        {
            this.phase = Phase.FIGHT;
            this.pause = TricksterTuning.PAUSE[Mth.clamp(this.stage, 1, 3) - 1];
            LivingEntity target = this.getTarget();
            if (this.springFound)
            {
                this.anim.play(TricksterAnims.HURT, MOVE_BLEND);
                this.hurtAnimAt = this.tickCount;
            }
            else if (target != null)
            {
                this.pause = 0;
                this.startMove(TricksterMove.DASH, target, this.flatDistance(target.position()));
            }
        }
    }

    /** The posts sink back into the ground. */
    private void sinkPosts()
    {
        if (this.level() instanceof ServerLevel level && !this.posts.isEmpty())
        {
            TricksterPosts.sink(level, new ArrayList<>(this.posts));
        }
        this.posts.clear();
    }

    /** Every clone of his pops. */
    private void popClones()
    {
        for (TricksterClone clone : this.clones())
        {
            clone.pop();
        }
        this.clones.clear();
    }

    /** A burst of straw (and dust) at a spot. */
    void straw(Vec3 at, int count)
    {
        if (this.level() instanceof ServerLevel level)
        {
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.HAY_BLOCK.defaultBlockState()),
                    at.x, at.y + 0.5D, at.z, count, 0.6D, 0.4D, 0.6D, 0.15D);
            level.sendParticles(new DustParticleOptions(DrossColors.vector(DrossColors.TRICKSTER_STRAW), 1.4F),
                    at.x, at.y + 0.6D, at.z, count / 2, 0.7D, 0.5D, 0.7D, 0.02D);
        }
    }

    /** A small cloud of spores on the ground at {@code at} (a posted clone hit, the Last Laugh's copies unfound). */
    void sporeCloud(ServerLevel level, Vec3 at, float radius, int ticks)
    {
        this.sporeCloud(level, at, radius, ticks, 0);
    }

    void sporeCloud(ServerLevel level, Vec3 at, float radius, int ticks, int amplifier)
    {
        level.addFreshEntity(PoisonCloud.at(level, at, this, radius, ticks, amplifier));
        level.sendParticles(new DustParticleOptions(DrossColors.vector(DrossColors.TRICKSTER_SPORE), 1.5F),
                at.x, at.y + 0.6D, at.z, 14, 0.6D, 0.4D, 0.6D, 0.02D);
    }

    // ---------------------------------------------------------------- the crow line (stages 2-3)

    /** One crow of the crow line out of his sleeve; its way locked as the first leaves (at where his target will be,
     *  past it, never down into the ground beyond: like the scythe's). */
    private void sendLineCrow(LivingEntity target)
    {
        if (!(this.level() instanceof ServerLevel level))
        {
            return;
        }
        float[] p = TricksterAnims.CROW_LINE_FROM;
        Vec3 from = this.modelPoint(p[0], p[1], p[2]);
        if (this.lineDir == null)
        {
            double flight = from.distanceTo(target.position()) / TricksterTuning.CROW_LINE_SPEED;
            Vec3 feet = target.position().add(this.motionOf(target).scale(flight));
            // (a crow's feet ride the line: its middle meets the target's middle)
            Vec3 aim = feet.add(0.0D, (target.getBbHeight() - TricksterTuning.CROW_HEIGHT) * 0.5D, 0.0D);
            Vec3 d = aim.subtract(from);
            this.lineDir = d.lengthSqr() < 1.0E-4D ? this.facing() : d.normalize();
            this.lineReach = d.length() + TricksterTuning.CROW_LINE_PAST;
            // (coming down, past the target it ends just over the target's feet, never tilted up: from his cuff 4
            // blocks up a line tilted to stay out of the ground beyond flew over a target 6-7 blocks off)
            double low = aim.y - (feet.y + TricksterTuning.CROW_LINE_LOW);
            if (this.lineDir.y < -1.0E-3D)
            {
                this.lineReach = Math.min(this.lineReach, d.length() + Math.max(0.0D, low) / -this.lineDir.y);
            }
            TricksterNoise.boss(this, "send_crows", 1.6F, 0.85F);
        }
        Vec3 jitter = new Vec3(this.random.nextGaussian(), this.random.nextGaussian(), this.random.nextGaussian())
                .scale(TricksterTuning.CROW_LINE_JITTER);
        PlagueCrow crow = PlagueCrow.line(level, this, from.add(jitter), this.lineDir, this.lineReach);
        if (crow != null)
        {
            Rage.recruit(crow, this);
            if (this.random.nextInt(3) == 0)
            {
                TricksterNoise.crow(crow, "ambient", 0.9F, 0.9F + this.random.nextFloat() * 0.25F);
            }
        }
    }

    // ---------------------------------------------------------------- the scythe boomerang (M1)

    /** At the throw's moment the scythe leaves him as an entity, flying to just past where his target will be. */
    private void throwScythe()
    {
        LivingEntity target = this.getTarget();
        if (target == null || !(this.level() instanceof ServerLevel level))
        {
            return;
        }
        float[] p = TricksterAnims.SCYTHE_THROW_AT;
        Vec3 from = this.modelPoint(p[0], p[1], p[2]);
        double flight = Math.max(1.0D, from.distanceTo(target.position()) / TricksterTuning.SCYTHE_OUT_SPEED);
        Vec3 aim = target.position().add(this.motionOf(target).scale(flight)).add(0.0D, target.getBbHeight() * 0.5D, 0.0D);
        Vec3 d = aim.subtract(from);
        double len = Math.min(d.length() + TricksterTuning.SCYTHE_OVERSHOOT, TricksterTuning.SCYTHE_REACH_MAX);
        Vec3 goal = d.lengthSqr() < 1.0E-4D ? from.add(this.facing().scale(len)) : from.add(d.normalize().scale(len));
        // (thrown from his hand 4 blocks up, on down its line past a target's middle it dug into the ground just beyond
        // and the ground turned it back there: it ends at most this far under the middle, its flight still through the
        // target's box)
        if (goal.y < aim.y - TricksterTuning.SCYTHE_OVERSHOOT_DIP)
        {
            goal = new Vec3(goal.x, aim.y - TricksterTuning.SCYTHE_OVERSHOOT_DIP, goal.z);
        }
        TricksterScythe scythe = TricksterScythe.thrown(level, this, from, goal);
        level.addFreshEntity(scythe);
        this.scytheId = scythe.getUUID();
        this.scytheSince = level.getGameTime();
        this.setScytheOut(true);
    }

    /** The scythe is home (called by it): he catches it if he's free, else it just reappears floating. */
    void scytheBack(TricksterScythe scythe)
    {
        this.setScytheOut(false);
        this.scytheId = null;
        if (this.phase == Phase.FIGHT && this.move == null && this.isAlive() && !this.isShowcase())
        {
            this.anim.play(TricksterAnims.CATCH_SCYTHE, MOVE_BLEND);
            this.pause = Math.max(this.pause, TricksterAnims.CATCH_SCYTHE.ticks() + MOVE_BLEND);
            TricksterNoise.boss(this, "scythe_catch", 1.4F, 1.0F);
        }
    }

    /** The scythe is gone (home or removed any other way): his own shows again. */
    void scytheGone(TricksterScythe scythe)
    {
        if (this.scytheId != null && this.scytheId.equals(scythe.getUUID()))
        {
            this.scytheId = null;
        }
        if (this.scytheId == null)
        {
            this.setScytheOut(false);
        }
    }

    /** A scythe whose entity has vanished (its chunk unloaded) shows on him again. */
    private void checkScythe()
    {
        if (this.scytheId == null || !(this.level() instanceof ServerLevel level)
                || !(level.getEntity(this.scytheId) instanceof TricksterScythe s && s.isAlive())
                || this.level().getGameTime() - this.scytheSince > TricksterTuning.SCYTHE_MAX_TICKS * 3L)
        {
            this.setScytheOut(false);
            this.scytheId = null;
        }
    }

    // ---------------------------------------------------------------- the corn (M4)

    /** True while a fleeting stalk of his may still stand. */
    public boolean cornStands()
    {
        return this.level().getGameTime() < this.cornEndsAt;
    }

    /** The corn bursts up round his target (at {@code raise_corn}'s {@code corn} moment). */
    private void raiseCorn()
    {
        LivingEntity target = this.getTarget();
        if (!(this.level() instanceof ServerLevel level))
        {
            return;
        }
        Vec3 centre = target != null ? target.position() : this.position();
        int life = TricksterTuning.CORN_LIFE[Mth.clamp(this.stage, 1, 3) - 1];
        if (this.stage == 2)
        {
            this.stage2Corns++;
        }
        this.corn.clear();
        this.corn.addAll(TricksterCorn.raise(level, centre, TricksterTuning.CORN_RADIUS, TricksterTuning.CORN_DENSITY, life,
                this.random));
        // (no room for any corn, a target on stone or a roof: no stalking over bare ground)
        this.cornEndsAt = this.corn.isEmpty() ? 0L : level.getGameTime() + life + TricksterTuning.CORN_WITHER_SPREAD;
        level.sendParticles(new DustParticleOptions(DrossColors.vector(DrossColors.TRICKSTER_CORN_DUST), 1.6F),
                centre.x, centre.y + 1.0D, centre.z, 60, 6.0D, 1.5D, 6.0D, 0.02D);
    }

    /** The corn is up: he'll stalk it, 2 lunges while it stands. */
    private void beginStalk()
    {
        this.stalkLungesLeft = TricksterTuning.STALK_LUNGES_MIN
                + this.random.nextInt(TricksterTuning.STALK_LUNGES_MAX - TricksterTuning.STALK_LUNGES_MIN + 1);
        this.pause = 0;
        this.phase = Phase.FIGHT;
        if (this.getTarget() != null && this.cornStands())
        {
            this.startStalkRound();
        }
        else
        {
            this.stalkLungesLeft = 0;
        }
    }

    /** He sinks into the corn (the start of one stalk). */
    private void startStalkRound()
    {
        this.move = null;
        this.phase = Phase.STALK;
        this.stalkStep = Stalk.SINKING;
        this.stalkHurt = false;
        this.holdStill();
        this.anim.play(TricksterAnims.SINK, MOVE_BLEND);
    }

    private void stalkTick()
    {
        this.updateTarget();
        LivingEntity target = this.getTarget();
        if (target == null || !target.isAlive())
        {
            this.endStalk();
            return;
        }
        this.watch(target);
        switch (this.stalkStep)
        {
            case SINKING ->
            {
                this.holdStill();
                this.faceToward(target.position());
                if (this.anim.at("gone") || this.anim.ended())
                {
                    this.straw(this.position().subtract(0.0D, TricksterTuning.HOVER, 0.0D), 24);
                    this.stalkStep = Stalk.GLIDING;
                    this.stalkTicks = TricksterTuning.STALK_TICKS_MIN
                            + this.random.nextInt(TricksterTuning.STALK_TICKS_MAX - TricksterTuning.STALK_TICKS_MIN + 1);
                    this.stalkRadius = TricksterTuning.STALK_RADIUS_MIN
                            + this.random.nextDouble() * (TricksterTuning.STALK_RADIUS_MAX - TricksterTuning.STALK_RADIUS_MIN);
                    this.stalkAngle = Math.atan2(this.getZ() - target.getZ(), this.getX() - target.getX());
                    this.stalkDir = this.random.nextBoolean() ? 1 : -1;
                    this.anim.play(TricksterAnims.STALK, MOVE_BLEND);
                    this.spawnStalkers(target);
                }
            }
            case GLIDING ->
            {
                if (--this.stalkTicks <= 0 || !this.cornStands())
                {
                    this.startLunge(false);
                    return;
                }
                this.stalkAngle += this.stalkDir * (this.fasterStalk() ? TricksterTuning.STALK_TURN_FAST
                        : TricksterTuning.STALK_TURN);
                Vec3 goal = target.position().add(Math.cos(this.stalkAngle) * this.stalkRadius, 0.0D,
                        Math.sin(this.stalkAngle) * this.stalkRadius);
                this.accel = 0.35D;
                this.steerToward(goal, this.stalkSpeed(), 0.3D);
                this.faceAlongMotion();
                this.shedCorn(this);
            }
            case OUT ->
            {
                this.accel = TricksterTuning.DASH_ACCEL;
                if (this.stalkHurt)
                {
                    this.holdStill();
                }
                else
                {
                    this.steerToward(target.position(), TricksterTuning.STALK_LUNGE_SPEED, 1.5D);
                    this.faceToward(target.position());
                }
                if (this.anim.at("out"))
                {
                    this.burstPuff(this);
                }
                if (this.anim.ended())
                {
                    this.accel = TricksterTuning.ACCEL;
                    this.stalkLungesLeft--;
                    if (this.stalkHurt)
                    {
                        this.endStalk();
                        this.anim.play(TricksterAnims.HURT, MOVE_BLEND);
                        this.hurtAnimAt = this.tickCount;
                    }
                    else if (this.isScytheOut())
                    {
                        this.endStalk();             // (no swipes while his scythe is out)
                    }
                    else
                    {
                        this.startMove(TricksterMove.SWIPE, target, this.flatDistance(target.position()));
                    }
                }
            }
        }
    }

    /** He bursts up out of the corn (at once from a hit: {@code hurt}). */
    private void startLunge(boolean hurt)
    {
        this.stalkStep = Stalk.OUT;
        this.stalkHurt = hurt;
        this.anim.play(TricksterAnims.STALK_OUT, MOVE_BLEND);
        TricksterNoise.boss(this, "corn_rustle", 1.6F, 1.0F);
    }

    private void endStalk()
    {
        this.accel = TricksterTuning.ACCEL;
        if (this.stalkHurt || !this.cornStands())
        {
            this.stalkLungesLeft = 0;
        }
        this.phase = Phase.FIGHT;
        this.pause = TricksterTuning.PAUSE[Mth.clamp(this.stage, 1, 3) - 1];
        if (!this.anim.is(TricksterAnims.HURT))
        {
            this.anim.play(TricksterAnims.IDLE, MOVE_BLEND);
        }
    }

    /** His hat (or a stalking clone's, {@code who}) cuts through the corn, shedding it; the corn rustles as it passes. */
    void shedCorn(TricksterBody who)
    {
        if (!(this.level() instanceof ServerLevel level))
        {
            return;
        }
        if (who.tickCount % TricksterTuning.STALK_SHED_EVERY == 0)
        {
            Vec3 hat = who.position().add(0.0D, TricksterTuning.STALK_HAT_HEIGHT - TricksterTuning.HOVER, 0.0D);
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK,
                    com.reg21meme.dross.registry.ModBlocks.BLIGHT_CORN.get().defaultBlockState()),
                    hat.x, hat.y, hat.z, 3, 0.4D, 0.3D, 0.4D, 0.05D);
        }
        if (who.tickCount % TricksterTuning.STALK_RUSTLE_EVERY == 0)
        {
            TricksterNoise.boss(who, "corn_rustle", 1.2F, 0.95F + this.random.nextFloat() * 0.1F);
        }
    }

    /** A burst of corn and straw where he (or a stalking clone, {@code who}) comes up. */
    void burstPuff(TricksterBody who)
    {
        if (this.level() instanceof ServerLevel level)
        {
            this.straw(who.position().subtract(0.0D, TricksterTuning.HOVER - 1.0D, 0.0D), 24);
            level.sendParticles(new DustParticleOptions(DrossColors.vector(DrossColors.TRICKSTER_CORN_DUST), 1.6F),
                    who.getX(), who.getY() + 0.5D, who.getZ(), 24, 0.6D, 0.8D, 0.6D, 0.04D);
        }
    }

    /** In stage 2 every corn after his first he stalks faster. */
    private boolean fasterStalk()
    {
        return this.stage == 2 && this.stage2Corns > 1;
    }

    /** How fast he glides round his circle in the corn now (his stalking clones too). */
    double stalkSpeed()
    {
        return this.fasterStalk() ? TricksterTuning.STALK_SPEED_FAST : TricksterTuning.STALK_SPEED;
    }

    /** Where on his circle round his target a stalker {@code offset} radians on from him is now, while he glides in
     *  the corn (null: he isn't). */
    @Nullable
    Vec3 stalkSpot(double offset)
    {
        LivingEntity target = this.getTarget();
        if (this.phase != Phase.STALK || this.stalkStep != Stalk.GLIDING || target == null || !target.isAlive())
        {
            return null;
        }
        double a = this.stalkAngle + offset;
        return target.position().add(Math.cos(a) * this.stalkRadius, 0.0D, Math.sin(a) * this.stalkRadius);
    }

    /** True while he bursts up out of the corn (his stalking clones burst up with him, then pop). */
    boolean stalkBursting()
    {
        return this.phase == Phase.STALK && this.stalkStep == Stalk.OUT;
    }

    /** In stage 3 his clones come up in the corn with him, spread round his circle ({@link TricksterTuning#STALK_CLONES}). */
    private void spawnStalkers(LivingEntity target)
    {
        int n = TricksterTuning.STALK_CLONES[Mth.clamp(this.stage, 1, 3) - 1];
        if (n <= 0 || !(this.level() instanceof ServerLevel level))
        {
            return;
        }
        for (int k = 1; k <= n; k++)
        {
            double offset = k * Math.PI * 2.0D / (n + 1);
            Vec3 spot = this.stalkSpot(offset);
            Vec3 at = spot == null ? null : this.roomAt(spot.x, target.getY(), spot.z);
            if (at == null)
            {
                continue;
            }
            TricksterClone clone = TricksterClone.spawnStalker(level, this, at, this.getYRot(), offset);
            if (clone != null)
            {
                this.straw(at.subtract(0.0D, TricksterTuning.HOVER, 0.0D), 16);
            }
        }
    }

    /** All his corn goes at once (he died, was reset or the fight ended). */
    private void clearCorn()
    {
        if (this.level() instanceof ServerLevel level && !this.corn.isEmpty())
        {
            TricksterCorn.clear(level, this.corn);
        }
        this.corn.clear();
        this.cornEndsAt = 0L;
        this.stalkLungesLeft = 0;
    }

    // ---------------------------------------------------------------- the fake laugh (M5)

    /**
     * Under the ground, after the fake laugh's sink: 1.2 s on, a short giggle comes from a decoy spot 5 blocks to one
     * side of his target (a puff of straw and feathers there); 0.6 s after it he bursts up 3 blocks behind his target
     * and swipes at once.
     */
    private void fakeTick()
    {
        LivingEntity target = this.getTarget();
        if (target == null || !target.isAlive())
        {
            this.phase = Phase.FIGHT;
            this.pause = TricksterTuning.PAUSE[Mth.clamp(this.stage, 1, 3) - 1];
            this.anim.play(TricksterAnims.RISE, MOVE_BLEND);
            this.kind = Kind.UNSTICK;
            return;
        }
        this.updateTarget();
        this.fakeTicks++;
        if (this.fakeTicks == TricksterTuning.FAKE_GIGGLE_AFTER)
        {
            Vec3 decoy = this.sideSpot(target, TricksterTuning.FAKE_DECOY_SIDE);
            if (this.level() instanceof ServerLevel level)
            {
                TricksterNoise.bossAt(level, decoy, "fake_laugh", 2.0F, 1.0F);
                this.straw(decoy.subtract(0.0D, 0.4D, 0.0D), 26);
                level.sendParticles(new DustParticleOptions(DrossColors.vector(DrossColors.PLAGUE_CROW_FEATHER), 1.1F),
                        decoy.x, decoy.y + 0.6D, decoy.z, 14, 0.5D, 0.5D, 0.5D, 0.05D);
            }
        }
        if (this.fakeTicks >= TricksterTuning.FAKE_GIGGLE_AFTER + TricksterTuning.FAKE_BURST_AFTER)
        {
            // up 3 blocks behind his target, a little to the other side from the decoy
            Vec3 spot = this.behindSpot(target);
            this.teleportTo(spot.x, spot.y, spot.z);
            this.faceToward(target.position());
            this.phase = Phase.BURST;
            this.anim.play(TricksterAnims.BURST_OUT, 0);
            this.straw(spot.subtract(0.0D, TricksterTuning.HOVER, 0.0D), 30);
        }
    }

    /** A spot {@code side} blocks to the side of {@code target} (relative to where it looks), on the ground. */
    private Vec3 sideSpot(LivingEntity target, double side)
    {
        Vec3 look = this.flatLook(target);
        Vec3 perp = new Vec3(-look.z, 0.0D, look.x);
        double s = this.fakeSide();
        double x = target.getX() + perp.x * side * s;
        double z = target.getZ() + perp.z * side * s;
        return new Vec3(x, EmberBoss.groundUnder(this.level(), x, target.getY(), z) + 1.0D, z);
    }

    /** Which side the decoy is on (fixed by him, so the burst is on the other). */
    private double fakeSide()
    {
        return (this.getId() & 1) == 0 ? 1.0D : -1.0D;
    }

    /** Where he comes up: {@link TricksterTuning#FAKE_BEHIND} blocks behind his target, with room, else the nearest. */
    private Vec3 behindSpot(LivingEntity target)
    {
        Vec3 look = this.flatLook(target);
        Vec3 perp = new Vec3(-look.z, 0.0D, look.x);
        double s = -this.fakeSide();
        double[][] tries = {{TricksterTuning.FAKE_BEHIND, 1.5D}, {TricksterTuning.FAKE_BEHIND, 0.0D},
                {TricksterTuning.FAKE_BEHIND + 1.0D, -1.5D}, {TricksterTuning.FAKE_BEHIND - 1.0D, 0.0D},
                {-TricksterTuning.FAKE_BEHIND, 0.0D}, {0.0D, TricksterTuning.FAKE_BEHIND}, {0.0D, -TricksterTuning.FAKE_BEHIND}};
        for (double[] t : tries)
        {
            Vec3 spot = this.roomAt(target.getX() - look.x * t[0] + perp.x * t[1] * s, target.getY(),
                    target.getZ() - look.z * t[0] + perp.z * t[1] * s);
            if (spot != null)
            {
                return spot;
            }
        }
        return target.position().add(0.0D, TricksterTuning.HOVER, 0.0D);
    }

    /** The way {@code target} faces, along the ground (the way he faces when it has no look). */
    private Vec3 flatLook(LivingEntity target)
    {
        Vec3 look = target.getLookAngle();
        Vec3 flat = new Vec3(look.x, 0.0D, look.z);
        return flat.lengthSqr() < 1.0E-4D ? this.facing() : flat.normalize();
    }

    /** He's up behind his target: a swipe at once (not while his scythe is out). */
    private void burstTick()
    {
        this.updateTarget();
        LivingEntity target = this.getTarget();
        this.holdStill();
        if (target != null)
        {
            this.faceToward(target.position());
            this.watch(target);
        }
        if (this.anim.ended())
        {
            if (target != null && target.isAlive() && !this.isScytheOut())
            {
                this.startMove(TricksterMove.SWIPE, target, this.flatDistance(target.position()));
            }
            else
            {
                this.phase = Phase.FIGHT;
                this.pause = TricksterTuning.PAUSE[Mth.clamp(this.stage, 1, 3) - 1];
            }
        }
    }

    // ---------------------------------------------------------------- the crow torrent (M9)

    /**
     * From {@code pour} to {@code stop}: {@link TricksterTuning#TORRENT_PER_TICK} crows a tick burst out of his open coat
     * in a cone, never more than {@link TricksterTuning#TORRENT_MAX_CROWS} out, and every
     * {@link TricksterTuning#TORRENT_HIT_EVERY} ticks everything in the cone takes a heart and is pushed back.
     */
    private void pour()
    {
        if (!(this.level() instanceof ServerLevel level))
        {
            return;
        }
        float[] p = TricksterAnims.TORRENT_FROM;
        Vec3 from = this.modelPoint(p[0], p[1], p[2]);
        Vec3 aim = this.torrentAim(from);
        this.torrentOut = (int) this.crowsOut().stream().filter(c -> c.mode() == PlagueCrow.Mode.TORRENT).count();
        for (int i = 0; i < TricksterTuning.TORRENT_PER_TICK && this.torrentOut < TricksterTuning.TORRENT_MAX_CROWS; i++)
        {
            Vec3 dir = this.inCone(aim, TricksterTuning.TORRENT_CONE);
            int life = TricksterTuning.TORRENT_CROW_TICKS
                    + this.random.nextInt(TricksterTuning.TORRENT_CROW_JITTER * 2 + 1) - TricksterTuning.TORRENT_CROW_JITTER;
            PlagueCrow crow = PlagueCrow.torrent(level, this, from, dir, life);
            if (crow != null)
            {
                Rage.recruit(crow, this);
                this.torrentOut++;
            }
        }
        level.sendParticles(new DustParticleOptions(DrossColors.vector(DrossColors.TRICKSTER_TORRENT_SMOKE), 1.4F),
                from.x, from.y, from.z, 3, 0.3D, 0.3D, 0.3D, 0.02D);
        if (this.anim.playing() % TricksterTuning.TORRENT_HIT_EVERY == 0)
        {
            this.torrentHit(from, aim);
        }
    }

    /** The torrent's aim: the way he faces, tipped up or down towards his target's height (at most 25 degrees). */
    private Vec3 torrentAim(Vec3 from)
    {
        Vec3 face = this.facing();
        LivingEntity target = this.getTarget();
        double pitch = 0.0D;
        if (target != null)
        {
            Vec3 to = target.position().add(0.0D, target.getBbHeight() * 0.5D, 0.0D).subtract(from);
            double flat = Math.sqrt(to.x * to.x + to.z * to.z);
            pitch = Mth.clamp(Math.atan2(to.y, Math.max(0.1D, flat)), -Math.toRadians(TricksterTuning.TORRENT_PITCH_MAX),
                    Math.toRadians(TricksterTuning.TORRENT_PITCH_MAX));
        }
        return new Vec3(face.x * Math.cos(pitch), Math.sin(pitch), face.z * Math.cos(pitch)).normalize();
    }

    /** A direction within {@code degrees} of {@code axis} (more of them near its middle). */
    private Vec3 inCone(Vec3 axis, float degrees)
    {
        Vec3 a = axis.normalize();
        Vec3 up = Math.abs(a.y) > 0.95D ? new Vec3(1.0D, 0.0D, 0.0D) : new Vec3(0.0D, 1.0D, 0.0D);
        Vec3 u = a.cross(up).normalize();
        Vec3 v = a.cross(u).normalize();
        double theta = Math.toRadians(degrees) * Math.sqrt(this.random.nextDouble());
        double phi = this.random.nextDouble() * Math.PI * 2.0D;
        double s = Math.sin(theta);
        return a.scale(Math.cos(theta)).add(u.scale(s * Math.cos(phi))).add(v.scale(s * Math.sin(phi))).normalize();
    }

    /** Everything in the torrent's cone (its long reach, its half-angle) takes a heart and is pushed back a little. */
    private void torrentHit(Vec3 from, Vec3 aim)
    {
        double cos = Math.cos(Math.toRadians(TricksterTuning.TORRENT_CONE));
        double reach = TricksterTuning.TORRENT_REACH;
        AABB area = new AABB(from, from.add(aim.scale(reach)))
                .inflate(reach * Math.sin(Math.toRadians(TricksterTuning.TORRENT_CONE)) + 1.0D);
        for (LivingEntity e : this.level().getEntitiesOfClass(LivingEntity.class, area, this::canHit))
        {
            AABB box = e.getBoundingBox();
            Vec3 mid = new Vec3(e.getX(), (box.minY + box.maxY) * 0.5D, e.getZ());
            Vec3 d = mid.subtract(from);
            double dist = d.length();
            if (dist > reach + 0.5D)
            {
                continue;
            }
            // (a body this near counts if its middle is in the cone, or its middle is within half a block of the cone's axis)
            double along = d.dot(aim);
            double off = d.subtract(aim.scale(along)).length();
            boolean inside = dist < 0.8D || along > 0.0D && (d.scale(1.0D / dist).dot(aim) >= cos
                    || off <= 0.4D + box.getXsize() * 0.5D);
            if (!inside)
            {
                continue;
            }
            if (e.hurt(this.damageSources().mobAttack(this), TricksterTuning.TORRENT_DAMAGE * this.damageScale()))
            {
                double resist = 1.0D - e.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.KNOCKBACK_RESISTANCE);
                Vec3 flat = new Vec3(aim.x, 0.0D, aim.z);
                Vec3 push = (flat.lengthSqr() < 1.0E-4D ? flat : flat.normalize())
                        .scale(TricksterTuning.TORRENT_PUSH * Math.max(0.0D, resist));
                e.setDeltaMovement(e.getDeltaMovement().add(push.x, 0.05D, push.z));
                e.hurtMarked = true;
            }
        }
    }

    /** Turns after {@code spot} at most {@code max} degrees a tick (he pours slowly round: it can be side-stepped). */
    private void turnLimited(Vec3 spot, float max)
    {
        double dx = spot.x - this.getX();
        double dz = spot.z - this.getZ();
        if (dx * dx + dz * dz < 1.0E-4D)
        {
            return;
        }
        float want = (float) (Mth.atan2(dz, dx) * Mth.RAD_TO_DEG) - 90.0F;
        float diff = Mth.wrapDegrees(want - this.getYRot());
        float now = this.getYRot() + Mth.clamp(diff, -max, max);
        this.setYRot(now);
        this.yBodyRot = now;
        this.yHeadRot = now;
    }

    // ---------------------------------------------------------------- the Last Laugh (M11)

    /**
     * Once, at 10% of his health: he laughs (the manic one; he can't be hurt) and at its {@code split} seven copies burst
     * out of him; hit him within {@link TricksterTuning#LAST_LAUGH_TICKS} ticks and they all pop, else they burst into
     * straw and spores and he heals {@link TricksterTuning#LAST_LAUGH_HEAL}.
     */
    private void startLastLaugh()
    {
        this.move = null;
        this.accel = TricksterTuning.ACCEL; // (a stage line or the Last Laugh can land mid-stalk)
        this.holdStill();
        this.stalkLungesLeft = 0;
        this.kind = Kind.UNSTICK;
        this.lastLaughOn = true;
        this.phase = Phase.LAUGH;
        this.anim.play(TricksterAnims.LAUGH_MANIC, MOVE_BLEND);
        this.fieldReadyAt = this.level().getGameTime() + TricksterTuning.LAST_LAUGH_TICKS + TricksterTuning.FIELD_COOLDOWN / 2;
    }

    /** At the laugh's {@code split}: his copies burst out in a ring round him, carrying on the same laugh in time. */
    private void spawnCopies()
    {
        if (!(this.level() instanceof ServerLevel level))
        {
            return;
        }
        int elapsed = Math.max(0, this.anim.playing() - this.anim.blend());
        int life = Math.max(1, TricksterAnims.LAUGH_MANIC.ticks() - elapsed) + TricksterTuning.LAST_LAUGH_TICKS + 20;
        int n = TricksterTuning.LAST_LAUGH_COPIES;
        double start = this.random.nextDouble() * Math.PI * 2.0D;
        LivingEntity target = this.getTarget();
        this.clones.clear();
        for (int k = 0; k < n; k++)
        {
            double a = start + k * Math.PI * 2.0D / n;
            Vec3 spot = null;
            for (double r : new double[] {TricksterTuning.LAST_LAUGH_RING, 4.5D, 8.0D, 3.0D})
            {
                spot = this.roomAt(this.getX() + Math.cos(a) * r, this.modelGround(), this.getZ() + Math.sin(a) * r);
                if (spot != null)
                {
                    break;
                }
            }
            if (spot == null)
            {
                spot = this.position();
            }
            Vec3 aimAt = target != null ? target.position() : this.position();
            float yaw = (float) (Mth.atan2(aimAt.z - spot.z, aimAt.x - spot.x) * Mth.RAD_TO_DEG) - 90.0F;
            TricksterClone copy = TricksterClone.spawnCopy(level, this, spot, yaw, TricksterAnims.LAUGH_MANIC, elapsed, life);
            if (copy != null)
            {
                this.clones.add(copy.getUUID());
                this.straw(spot.subtract(0.0D, TricksterTuning.HOVER, 0.0D), 18);
            }
        }
    }

    /** The Last Laugh is over: found (he was hit: the copies pop, he shrieks) or not (they burst, he heals 50). */
    private void endLastLaugh(boolean found)
    {
        this.lastLaughUntil = 0L;
        if (found)
        {
            this.popClones();
            TricksterNoise.boss(this, "shriek", 2.5F, 1.0F);
            this.anim.play(TricksterAnims.HURT, MOVE_BLEND);
            this.hurtAnimAt = this.tickCount;
            return;
        }
        for (TricksterClone clone : this.clones())
        {
            clone.popWithCloud();
        }
        this.clones.clear();
        this.heal(TricksterTuning.LAST_LAUGH_HEAL);
        TricksterNoise.boss(this, "heal", 1.2F, 0.9F);
    }

    /** True while his Last Laugh's copies are out and he can still be found. */
    public boolean lastLaughActive()
    {
        return this.lastLaughUntil > 0L;
    }

    /** Whether the Last Laugh has happened this fight. */
    public boolean lastLaughDone()
    {
        return this.lastLaughDone;
    }

    // ---------------------------------------------------------------- the fight ends (death, reset)

    /**
     * Everything he put in the world goes: his clones pop, his crows crumble, his posts sink away, his corn withers away at
     * once, his scythe vanishes, the Last Laugh's clock stops. For his death and his reset.
     */
    private void cleanUpFight()
    {
        this.popClones();
        for (PlagueCrow crow : this.crowsOut())
        {
            crow.crumble();
        }
        if (this.level() instanceof ServerLevel level)
        {
            if (this.scytheId != null && level.getEntity(this.scytheId) instanceof TricksterScythe scythe)
            {
                scythe.discard();
            }
            if (!this.posts.isEmpty())
            {
                TricksterPosts.removeNow(level, this.posts);
            }
        }
        this.posts.clear();
        this.scytheId = null;
        this.setScytheOut(false);
        this.setPosted(false);
        this.clearCorn();
        this.lastLaughUntil = 0L;
        this.lastLaughOn = false;
        this.kind = Kind.UNSTICK;
    }

    // ---------------------------------------------------------------- being hurt

    @Override
    public boolean hurt(DamageSource source, float amount)
    {
        if (this.level().isClientSide || this.isShowcase())
        {
            return super.hurt(source, amount);
        }
        if (BossLocks.refusesHit(this, source))
        {
            return false;
        }
        boolean bypass = source.is(DamageTypeTags.BYPASSES_INVULNERABILITY);
        if (this.phase == Phase.DORMANT && !bypass && !this.isInvulnerableTo(source))
        {
            LivingEntity by = source.getEntity() instanceof LivingEntity living ? living : null;
            if (by != null)
            {
                this.setLastHurtByMob(by);
            }
            this.wake(by); // a hit only wakes him
            return false;
        }
        if ((this.phase == Phase.FIELD || this.phase == Phase.POSTS) && !bypass && source.getEntity() != null
                && !this.isInvulnerableTo(source))
        {
            this.endField(true); // found: every clone pops, the heal stops
        }
        if (this.lastLaughUntil > 0L && !bypass && source.getEntity() != null && !this.isInvulnerableTo(source))
        {
            this.endLastLaugh(true); // found among his copies: they all pop
        }
        boolean hurt = super.hurt(source, amount);
        if (hurt && this.isAlive() && this.phase == Phase.STALK && this.stalkStep == Stalk.GLIDING)
        {
            this.startLunge(true); // a hit throws him out of the corn
        }
        if (hurt && this.isAlive() && this.phase == Phase.FIGHT && this.move == null
                && this.tickCount - this.hurtAnimAt >= TricksterTuning.HURT_ANIM_COOLDOWN
                && (this.anim.is(TricksterAnims.IDLE) || this.anim.is(TricksterAnims.GLIDE) || this.anim.is(TricksterAnims.REST)))
        {
            this.anim.play(TricksterAnims.HURT, MOVE_BLEND);
            this.hurtAnimAt = this.tickCount;
        }
        return hurt;
    }

    @Override
    public boolean isInvulnerableTo(DamageSource source)
    {
        if (!source.is(DamageTypeTags.BYPASSES_INVULNERABILITY) && !this.isShowcase()
                && (this.stillWaking() || this.phase == Phase.LAUGH || this.phase == Phase.SINK
                || this.phase == Phase.UNDER || this.phase == Phase.RISE))
        {
            return true;
        }
        return super.isInvulnerableTo(source);
    }

    /** Poison never takes hold of him (the user, December 19, 2026): his own clouds, a witch's potion, anyone's. */
    @Override
    public boolean canBeAffected(net.minecraft.world.effect.MobEffectInstance effect)
    {
        return effect.getEffect() != net.minecraft.world.effect.MobEffects.POISON && super.canBeAffected(effect);
    }

    /** Under the ground nothing can find him. */
    @Override
    public boolean isPickable()
    {
        return this.phase != Phase.UNDER && super.isPickable();
    }

    @Override
    public boolean canBeSeenAsEnemy()
    {
        return this.phase != Phase.UNDER && this.phase != Phase.SINK && super.canBeSeenAsEnemy();
    }

    /** A hit never takes him past a stage line: his health stops there, he laughs and does the Field of Scarecrows. */
    @Override
    protected void actuallyHurt(DamageSource source, float amount)
    {
        if (this.isShowcase() || source.is(DamageTypeTags.BYPASSES_INVULNERABILITY))
        {
            super.actuallyHurt(source, amount);
            return;
        }
        float floor = this.stageFloor();
        super.actuallyHurt(source, amount);
        if (floor > 0.0F && this.getHealth() <= floor && this.isAlive())
        {
            this.setHealth(floor);
            if (this.stage >= 3)
            {
                this.lastLaughDone = true;   // (at 10%, once: the Last Laugh)
                this.startLastLaugh();
            }
            else
            {
                this.stage = Math.min(3, this.stage + 1);
                this.startField(true);
            }
        }
    }

    /** The health his next hit stops at: his next stage line (in stage 3 the Last Laugh's, once; then 0). */
    public float stageFloor()
    {
        return switch (this.stage)
        {
            case 1 -> this.getMaxHealth() * TricksterTuning.STAGE2_SHARE;
            case 2 -> this.getMaxHealth() * TricksterTuning.STAGE3_SHARE;
            default -> this.lastLaughDone ? 0.0F : this.getMaxHealth() * TricksterTuning.LAST_LAUGH_SHARE;
        };
    }

    // ---------------------------------------------------------------- dying

    @Override
    public void die(DamageSource source)
    {
        super.die(source);
        if (this.level().isClientSide || !this.dead || this.isShowcase())
        {
            return;
        }
        this.phase = Phase.DEAD;
        this.move = null;
        this.anim.play(TricksterAnims.DEATH, MOVE_BLEND);
        this.cleanUpFight();
        com.reg21meme.dross.boss.trickster.home.TricksterHome.onDeath(this, source); // (his field beaten; "The Last Laugh")
        if (this.bossBar != null)
        {
            this.bossBar.setProgress(0.0F);
            this.bossBar.removeAllPlayers();
        }
    }

    /** Dead, he lies there through his death and {@link TricksterTuning#CORPSE_TICKS} more, then goes in a puff of straw. */
    @Override
    protected void tickDeath()
    {
        if (this.isShowcase())
        {
            super.tickDeath();
            return;
        }
        this.deathTime = Math.min(this.deathTime + 1, Short.MAX_VALUE);
        if (!this.level().isClientSide)
        {
            // (killed high over the ground, his coat would drop onto nothing: he settles to his hover over it first)
            double goal = EmberBoss.groundUnder(this.level(), this.getX(), this.modelGround(), this.getZ()) + TricksterTuning.HOVER;
            if (this.getY() > goal + 0.01D)
            {
                this.setPos(this.getX(), Math.max(goal, this.getY() - DEATH_SETTLE), this.getZ());
            }
        }
        int end = TricksterAnims.DEATH.ticks() + MOVE_BLEND + TricksterTuning.CORPSE_TICKS;
        if (!this.level().isClientSide && !this.isRemoved() && this.deathTime >= end)
        {
            this.straw(this.position().subtract(0.0D, TricksterTuning.HOVER, 0.0D), 40);
            if (this.level() instanceof ServerLevel level)
            {
                level.sendParticles(ParticleTypes.POOF, this.getX(), this.getY() - 0.5D, this.getZ(), 20, 0.8D, 0.3D,
                        0.8D, 0.02D);
            }
            this.remove(RemovalReason.KILLED);
        }
    }

    @Override
    public boolean shouldDropExperience()
    {
        return !this.isShowcase();
    }

    @Override
    @Nullable
    protected SoundEvent getAmbientSound()
    {
        return this.isShowcase() || this.phase == Phase.DORMANT || this.phase == Phase.FIELD ? null
                : TricksterNoise.get(TricksterNoise.BOSS + "ambient");
    }

    @Override
    @Nullable
    protected SoundEvent getHurtSound(DamageSource source)
    {
        return TricksterNoise.get(TricksterNoise.BOSS + "hurt");
    }

    @Override
    @Nullable
    protected SoundEvent getDeathSound()
    {
        return null; // (his shriek plays at its moment of the death animation)
    }

    @Override
    protected float getSoundVolume()
    {
        return 2.0F;
    }

    // ---------------------------------------------------------------- the boss bar

    private void updateBossBar()
    {
        if (!(this.level() instanceof ServerLevel level))
        {
            return;
        }
        if (this.bossBar == null)
        {
            this.bossBar = new ServerBossEvent(Component.translatable(TricksterTuning.barKey(this.stage)),
                    BossEvent.BossBarColor.GREEN, BossEvent.BossBarOverlay.PROGRESS);
            this.bossBar.setDarkenScreen(false);
            this.bossBar.setPlayBossMusic(false);
            this.bossBar.setCreateWorldFog(false);
            this.barStage = this.stage;
        }
        if (this.barStage != this.stage)
        {
            // (his bar's look follows his stage: his head under his hat, his crows come, his eyes burn red)
            this.bossBar.setName(Component.translatable(TricksterTuning.barKey(this.stage)));
            this.barStage = this.stage;
        }
        this.bossBar.setProgress(Mth.clamp(this.getHealth() / this.getMaxHealth(), 0.0F, 1.0F));
        double range = TricksterTuning.BOSS_BAR_RANGE;
        for (ServerPlayer player : level.players())
        {
            if (player.distanceToSqr(this) <= range * range && !player.isRemoved())
            {
                this.bossBar.addPlayer(player);
            }
            else
            {
                this.bossBar.removePlayer(player);
            }
        }
        for (ServerPlayer player : new ArrayList<>(this.bossBar.getPlayers()))
        {
            if (player.isRemoved() || player.level() != level)
            {
                this.bossBar.removePlayer(player);
            }
        }
    }

    /** His boss bar (null until he's woken). */
    @Nullable
    public ServerBossEvent bossBar()
    {
        return this.bossBar;
    }

    @Override
    public void stopSeenByPlayer(ServerPlayer player)
    {
        super.stopSeenByPlayer(player);
        if (this.bossBar != null)
        {
            this.bossBar.removePlayer(player);
        }
    }

    @Override
    public void remove(RemovalReason reason)
    {
        if (this.bossBar != null)
        {
            this.bossBar.removeAllPlayers();
        }
        if (!this.level().isClientSide && !this.isShowcase() && reason.shouldDestroy())
        {
            this.cleanUpFight();   // (his corn, posts and scythe never outlive him)
        }
        super.remove(reason);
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
        return TricksterTuning.BOSS_BAR_RANGE;
    }

    @Override
    public boolean followsBossRules()
    {
        return !this.isShowcase();
    }

    @Override
    public boolean canResetNow()
    {
        return this.isAlive() && !this.isDeadOrDying() && this.phase != Phase.WAKING && this.phase != Phase.ARMING
                && this.phase != Phase.OPENING && this.phase != Phase.LAUGH
                && this.phase != Phase.SINK && this.phase != Phase.UNDER && this.phase != Phase.RISE
                && this.phase != Phase.SPRING && this.phase != Phase.BURST;
    }

    /** Nobody near for 3 minutes: his clones pop, his crows go, and he hangs dormant again at full health, every perch
     *  holding a crow. */
    @Override
    public void resetFight()
    {
        this.cleanUpFight();
        this.move = null;
        this.stage = 1;
        this.stage2Corns = 0;
        this.lastLaughDone = false;
        this.setTarget(null);
        this.setLastHurtByMob(null);
        this.setHealth(this.getMaxHealth());
        this.setCrowBits(ALL_CROWS);
        this.phase = Phase.DORMANT;
        this.anim.play(TricksterAnims.DORMANT, LOOP_BLEND);
        java.util.Arrays.fill(this.readyAt, 0L);
        if (this.bossBar != null)
        {
            this.bossBar.removeAllPlayers();
        }
        com.reg21meme.dross.boss.trickster.home.TricksterHome.onReset(this); // (at home: back onto his post)
    }

    /** At home (a Rotting Field's) he's locked behind his Oracle quest; anywhere else (an egg's, a summoned one) never. */
    @Override
    @Nullable
    public com.reg21meme.dross.quest.oracle.OracleBoss lockedAs()
    {
        return com.reg21meme.dross.boss.trickster.home.TricksterHome.atHome(this)
                ? com.reg21meme.dross.quest.oracle.OracleBoss.TRICKSTER : null;
    }

    // ---------------------------------------------------------------- the Rage Wand

    @Override
    public List<? extends Mob> rageFollowers()
    {
        List<Mob> out = new ArrayList<>(this.clones());
        out.addAll(this.crowsOut());
        return out;
    }

    @Override
    public void onRaged()
    {
        this.wake(null);
    }

    // ---------------------------------------------------------------- on show

    /** Plays one of his animations on show (its sounds at their moments), his crows all back on him. */
    public void playShowcase(String name)
    {
        TricksterAnims.Anim a = this.anim.named(name);
        if (a == null)
        {
            return;
        }
        this.setCrowBits(ALL_CROWS);
        this.anim.play(a, a.loop() ? LOOP_BLEND : MOVE_BLEND);
        this.showcaseHold = -1;
        this.showcaseLoud = true;
    }

    /** A copy in the animation row: plays this animation over and over (quietly; a right-click plays it with its
     *  sounds). */
    public void loopShowcase(String name)
    {
        if (this.anim.named(name) == null)
        {
            return;
        }
        this.showcaseLoop = name;
        this.replayShowcaseLoop();
    }

    @Nullable
    public String showcaseLoop()
    {
        return this.showcaseLoop;
    }

    private void replayShowcaseLoop()
    {
        TricksterAnims.Anim a = this.anim.named(this.showcaseLoop);
        if (a == null)
        {
            this.showcaseLoop = null;
            this.anim.play(TricksterAnims.IDLE, LOOP_BLEND);
            return;
        }
        this.setCrowBits(ALL_CROWS);
        this.anim.play(a, a.loop() ? LOOP_BLEND : MOVE_BLEND);
        this.showcaseHold = -1;
        this.showcaseLoud = false;
    }

    private void showcaseTick(TricksterAnims.Anim playing)
    {
        if (this.showcaseLoop == null || this.showcaseLoud)
        {
            this.cueSounds(playing);
        }
        if (playing.name().equals("send_crows"))
        {
            for (int i = 0; i < TricksterAnims.CROWS; i++)
            {
                if (this.anim.atTick(launchTick(playing, i, i, TricksterAnims.CROWS)))
                {
                    this.setCrow(i, false);
                }
            }
        }
        else if (playing.name().equals("death") && this.anim.at("scatter"))
        {
            this.setCrowBits(0);
        }
        else if (playing.name().equals("arm") && this.anim.at("puff"))
        {
            this.scythePuff();
        }
        // a once-animation over: a moment's pause, then (in the row) it plays again, else he stands idle; one that keeps
        // its last pose (his death) keeps it, but in the row it too plays again after a longer pause
        if (!playing.loop() && this.anim.ended() && (!playing.holdLast() || this.showcaseLoop != null))
        {
            if (this.showcaseHold < 0)
            {
                this.showcaseHold = playing.holdLast() ? SHOWCASE_HOLD_LAST : SHOWCASE_HOLD;
            }
            else if (--this.showcaseHold <= 0)
            {
                this.showcaseHold = -1;
                if (this.showcaseLoop != null)
                {
                    this.replayShowcaseLoop();
                }
                else
                {
                    this.setCrowBits(ALL_CROWS);
                    this.anim.play(TricksterAnims.IDLE, LOOP_BLEND);
                }
            }
        }
    }

    /** Right-click on show: his next animation; sneak + right-click: his death. A copy in the animation row: its own
     *  animation again, with its sounds. */
    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand)
    {
        if (!this.isShowcase() || hand != InteractionHand.MAIN_HAND)
        {
            return super.mobInteract(player, hand);
        }
        if (!this.level().isClientSide)
        {
            if (this.showcaseLoop != null)
            {
                this.playShowcase(this.showcaseLoop);
            }
            else if (player.isShiftKeyDown())
            {
                this.playShowcase(TricksterAnims.DEATH.name());
            }
            else
            {
                int i = ANIMS.indexOf(this.anim.current());
                this.playShowcase(ANIMS.get((i + 1) % ANIMS.size()).name());
            }
            player.displayClientMessage(Component.translatable("dross.trickster.showcase.playing",
                    this.anim.current().name()), true);
        }
        return InteractionResult.sidedSuccess(this.level().isClientSide);
    }

    @Override
    public boolean removeWhenFarAway(double distanceToClosestPlayer)
    {
        return false;
    }

    @Override
    public boolean shouldDespawnInPeaceful()
    {
        return !this.isShowcase();
    }

    // ---------------------------------------------------------------- saving

    @Override
    public void addAdditionalSaveData(CompoundTag tag)
    {
        super.addAdditionalSaveData(tag);
        tag.putBoolean(TAG_AWAKE, this.phase != Phase.DORMANT);
        tag.putInt(TAG_STAGE, this.stage);
        tag.putBoolean(TAG_LAST_LAUGH, this.lastLaughDone);
        if (this.showcaseLoop != null)
        {
            tag.putString(TAG_SHOWCASE_LOOP, this.showcaseLoop);
        }
        if (this.home != null)
        {
            tag.putDouble(TAG_HOME + "X", this.home.x);
            tag.putDouble(TAG_HOME + "Y", this.home.y);
            tag.putDouble(TAG_HOME + "Z", this.home.z);
        }
        this.bossScale.save(tag);
    }

    /** A load mid-field or mid-move goes on fighting (his clones popped when he unloaded). */
    @Override
    public void readAdditionalSaveData(CompoundTag tag)
    {
        super.readAdditionalSaveData(tag);
        this.stage = Mth.clamp(tag.getInt(TAG_STAGE), 1, 3);
        this.lastLaughDone = tag.getBoolean(TAG_LAST_LAUGH);
        if (tag.contains(TAG_HOME + "X"))
        {
            this.home = new Vec3(tag.getDouble(TAG_HOME + "X"), tag.getDouble(TAG_HOME + "Y"), tag.getDouble(TAG_HOME + "Z"));
        }
        this.bossScale.load(tag);
        if (this.isShowcase())
        {
            this.phase = Phase.FIGHT;
            this.anim.play(TricksterAnims.IDLE, 0);
            if (tag.contains(TAG_SHOWCASE_LOOP))
            {
                this.loopShowcase(tag.getString(TAG_SHOWCASE_LOOP));
            }
        }
        else if (tag.getBoolean(TAG_AWAKE))
        {
            this.phase = Phase.FIGHT;
            this.anim.play(TricksterAnims.IDLE, 0);
        }
        else
        {
            this.phase = Phase.DORMANT;
            this.anim.play(TricksterAnims.DORMANT, 0);
        }
    }

    // ---------------------------------------------------------------- for the tests

    /** As if a move's cooldown were over (or all of them, {@code null}) and he were free to pick. */
    public void readyNow(@Nullable TricksterMove m)
    {
        if (m == null)
        {
            java.util.Arrays.fill(this.readyAt, 0L);
        }
        else
        {
            this.readyAt[m.ordinal()] = 0L;
        }
        this.pause = 0;
    }

    /** Starts a move at once at his target (for the tests and the showcase's checks). */
    public boolean forceMove(TricksterMove m)
    {
        LivingEntity target = this.getTarget();
        if (target == null || this.phase != Phase.FIGHT)
        {
            return false;
        }
        this.startMove(m, target, this.flatDistance(target.position()));
        return true;
    }

    /** Puts him in a stage at once (the tests: the stage's moves and numbers, without playing through its line). */
    public void setStageForTests(int stage)
    {
        this.stage = Mth.clamp(stage, 1, 3);
    }

    /** How many columns of his corn stand (the tests). */
    public int cornColumns()
    {
        return this.corn.size();
    }

    /** The bottom block of every column of his corn (the tests). */
    public List<BlockPos> cornBottoms()
    {
        return new ArrayList<>(this.corn);
    }

    /** How many displays his posts have up now (the tests). */
    public int postDisplays()
    {
        return this.posts.size();
    }

    /** Whether he is sunk in the corn, stalking (the tests). */
    public boolean isStalking()
    {
        return this.phase == Phase.STALK;
    }

    /** His lunges out of the corn still to come (the tests). */
    public int stalkLungesLeft()
    {
        return this.stalkLungesLeft;
    }

    /** How many of his torrent's crows are out (the tests). */
    public int torrentCrows()
    {
        int n = 0;
        for (PlagueCrow crow : this.crowsOut())
        {
            n += crow.mode() == PlagueCrow.Mode.TORRENT ? 1 : 0;
        }
        return n;
    }

    /** His field's timer, as if it had stood this long already. */
    public void ageField(int ticks)
    {
        this.fieldTicks += ticks;
    }

    /** The field never comes on its own for this long (the tests that don't want it). */
    public void holdOffField(int ticks)
    {
        this.fieldReadyAt = this.level().getGameTime() + ticks;
    }
}
