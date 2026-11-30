package com.reg21meme.dross.boss.trickster;

import com.reg21meme.dross.DrossColors;
import com.reg21meme.dross.boss.BossLocks;
import com.reg21meme.dross.boss.BossRules;
import com.reg21meme.dross.boss.BossScale;
import com.reg21meme.dross.boss.DrossBoss;
import com.reg21meme.dross.boss.emberdactyl.EmberBoss;
import com.reg21meme.dross.boss.rage.Rage;
import com.reg21meme.dross.boss.rage.RageLeader;
import com.reg21meme.dross.registry.ModEntities;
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
 * Crows, an empty frock coat with crows perched all over it that serves the Plague Necromancer. 300 health, very fast,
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
        DORMANT, WAKING, ARMING, OPENING, FIGHT, MOVE, LAUGH, SINK, UNDER, RISE, FIELD, DEAD
    }

    /** A once-animation on show holds its last pose this long before he stands idle again. */
    private static final int SHOWCASE_HOLD = 20;
    private static final String TAG_AWAKE = "Awake";
    private static final String TAG_STAGE = "Stage";
    private static final String TAG_HOME = "Home";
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
    /** True for a real field (with clones); false for sinking and rising near his target to get unstuck. */
    private boolean fieldRun;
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
    @Nullable
    private Vec3 home;
    private int hurtAnimAt = -1000;
    /** Spawned by an egg or a command: he wakes on his first tick. */
    private boolean wakeAtOnce;
    private int showcaseHold = -1;
    /** Which of his laughs the next laugh plays (laugh.v<n>; 0: any of his three, at random). */
    private int laughVersion;
    /** His laughs (the user's picks, November 30, 2026): the whisper-scream starts the fight, the rising cackle begins
     *  stage 2, the manic stutter stage 3 (tools/trickster/sounds.py's laugh versions). */
    private static final int OPENING_LAUGH = 4;
    private static final int STAGE2_LAUGH = 1;
    private static final int STAGE3_LAUGH = 3;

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

    /** True while his Field of Scarecrows stands (his clones up, him resting among them). */
    public boolean inField()
    {
        return this.phase == Phase.FIELD;
    }

    /**
     * True from his field's laugh to its end (the laugh, the sink, under the ground, the rise, the field itself): his
     * crows keep off him all that time, so the one with no crows is him.
     */
    public boolean fieldUnderway()
    {
        return this.fieldRun && (this.phase == Phase.LAUGH || this.phase == Phase.SINK || this.phase == Phase.UNDER
                || this.phase == Phase.RISE || this.phase == Phase.FIELD);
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
            default -> this.holdStill();
        }
        if (this.phase == Phase.FIGHT && this.tickCount % TricksterTuning.CROW_REGROW_EVERY == 0)
        {
            this.regrowCrow();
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
        if (this.home == null)
        {
            this.home = this.position();
        }
    }

    private void wakingTick()
    {
        this.holdStill();
        if (this.getTarget() != null)
        {
            this.faceToward(this.getTarget().position());
        }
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
        if (this.getTarget() != null)
        {
            this.faceToward(this.getTarget().position());
        }
        if (this.anim.ended())
        {
            this.phase = Phase.OPENING;
            this.laughVersion = OPENING_LAUGH;
            this.anim.play(TricksterAnims.LAUGH, MOVE_BLEND);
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
            this.laughVersion = 0;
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
        if (this.stage >= 2 && this.level().getGameTime() >= this.fieldReadyAt && dist <= TricksterTuning.FIELD_RANGE)
        {
            this.startField(false);
            return;
        }
        if (this.stuckTicks > UNSTICK_AFTER)
        {
            this.stuckTicks = 0;
            this.startSink(false);
            return;
        }
        this.chase(target, dist);
        if (this.pause > 0)
        {
            this.pause--;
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
            case LOB -> true;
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
            case LOB -> this.anim.play(TricksterAnims.LOB, MOVE_BLEND);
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
            case DASH ->
            {
                Vec3 d = new Vec3(this.dashSpot.x - this.getX(), 0.0D, this.dashSpot.z - this.getZ());
                double left = d.length();
                if (dist <= TricksterTuning.DASH_INTO_SWIPE)
                {
                    this.startMove(TricksterMove.SWIPE, target, dist); // straight into a swipe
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
        else if (name.equals("lob") && this.move == TricksterMove.LOB && this.anim.at("release"))
        {
            this.throwGourds();
        }
        else if (name.equals("laugh") && this.anim.at("laugh") && this.fieldRun)
        {
            this.burstCrows();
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
            case "lob" ->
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
            case "laugh" ->
            {
                if (this.anim.at("laugh"))
                {
                    TricksterNoise.boss(this, this.laughVersion > 0 ? "laugh.v" + this.laughVersion : "laugh", 3.0F,
                            1.0F);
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
            case "rise" ->
            {
                if (start)
                {
                    TricksterNoise.boss(this, "rise", 1.5F, pitch);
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

    /** One rake of his sleeve (his reach and arc, knocked back). */
    private void rake(float damage)
    {
        this.rake(damage, TricksterTuning.SWIPE_REACH, TricksterTuning.SWIPE_ARC, TricksterTuning.SWIPE_KNOCKBACK,
                TricksterTuning.SWIPE_LIFT);
    }

    /** The rotten pumpkin (stage 3: a fan of three) out of his sleeve at the lob's release, leading his target. */
    private void throwGourds()
    {
        LivingEntity target = this.getTarget();
        if (target == null || !(this.level() instanceof ServerLevel level))
        {
            return;
        }
        float[] r = TricksterAnims.GOURD_RELEASE;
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
        int count = this.stage >= 3 ? 3 : 1;
        for (int i = 0; i < count; i++)
        {
            float turn = count == 1 ? 0.0F : (i - 1) * TricksterTuning.LOB_FAN;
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

    // ---------------------------------------------------------------- the Field of Scarecrows

    /**
     * He laughs (he can't be hurt while he laughs), every crow on him bursts into the air, he sinks into the ground and
     * rises in a ring round his target with his clones ({@code fromStageLine}: at a stage line; else on his own, about
     * every {@link TricksterTuning#FIELD_COOLDOWN} ticks).
     */
    public void startField(boolean fromStageLine)
    {
        this.move = null;
        this.holdStill();
        this.fieldRun = true;
        LivingEntity target = this.getTarget();
        this.fieldCenter = target != null ? target.position() : this.position();
        this.phase = Phase.LAUGH;
        // (his laugh: the rising cackle as stage 2 begins, the manic stutter as stage 3 begins; any of his three else)
        this.laughVersion = fromStageLine ? (this.stage >= 3 ? STAGE3_LAUGH : STAGE2_LAUGH) : 0;
        this.anim.play(TricksterAnims.LAUGH, MOVE_BLEND);
        this.fieldReadyAt = this.level().getGameTime() + TricksterTuning.FIELD_COOLDOWN;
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
            this.laughVersion = 0;
            this.startSink(true);
        }
    }

    /** He sinks into the ground in a burst of straw ({@code field}: to rise with his clones; else near his target). */
    private void startSink(boolean field)
    {
        this.move = null;
        this.fieldRun = field;
        if (!field)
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
            this.planRing();
        }
    }

    private void underTick()
    {
        this.holdStill();
        this.setDeltaMovement(Vec3.ZERO);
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
        int slots = this.fieldRun ? TricksterTuning.FIELD_CLONES[Mth.clamp(this.stage, 1, 3) - 1] + 1 : 1;
        double start = this.random.nextDouble() * Math.PI * 2.0D;
        for (int k = 0; k < slots; k++)
        {
            double a = start + k * Math.PI * 2.0D / slots;
            Vec3 spot = null;
            double[] radii = this.fieldRun ? new double[] {TricksterTuning.FIELD_RING, 5.0D, 9.0D, 3.5D}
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

    /** He rises out of the ground, and his clones round him (the flock landing on them only). */
    private void rise()
    {
        this.phase = Phase.RISE;
        this.anim.play(TricksterAnims.RISE, MOVE_BLEND);
        if (!this.fieldRun || !(this.level() instanceof ServerLevel level))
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
        int attackers = TricksterTuning.FIELD_ATTACKERS[s];
        List<PlagueCrow> flock = new ArrayList<>(this.crowsOut().stream().filter(PlagueCrow::inFlock).toList());
        this.clones.clear();
        for (int n = 0; n < order.size(); n++)
        {
            int k = order.get(n);
            TricksterClone clone = TricksterClone.spawn(level, this, this.ring.get(k), this.ringYaw.get(k), n < attackers);
            if (clone == null)
            {
                continue;
            }
            this.clones.add(clone.getUUID());
            int crows = TricksterTuning.FIELD_CROWS_MIN[s]
                    + this.random.nextInt(TricksterTuning.FIELD_CROWS_MAX[s] - TricksterTuning.FIELD_CROWS_MIN[s] + 1);
            List<Integer> perches = new ArrayList<>();
            for (int i = 0; i < TricksterAnims.CROWS; i++)
            {
                perches.add(i);
            }
            Collections.shuffle(perches, new java.util.Random(this.random.nextLong()));
            for (int c = 0; c < crows && c < perches.size(); c++)
            {
                int perch = perches.get(c);
                if (!flock.isEmpty())
                {
                    flock.remove(0).landOn(clone, perch);    // a crow of the flock flies down onto it
                }
                else
                {
                    clone.setCrow(perch, true);              // (not enough left: it rises with that one already on it)
                }
            }
        }
    }

    private void riseTick()
    {
        this.holdStill();
        this.setDeltaMovement(Vec3.ZERO);
        if (this.anim.ended())
        {
            if (this.fieldRun)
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

    private void fieldTick()
    {
        this.holdStill();
        this.anim.loop(TricksterAnims.REST, LOOP_BLEND);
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
        if (this.fieldTicks >= TricksterTuning.FIELD_TICKS)
        {
            this.endField(false);
        }
    }

    /**
     * The field ends: every clone pops, the crows come home. {@code found}: he was hit (he screeches and fights on);
     * else nobody found him in time.
     */
    public void endField(boolean found)
    {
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
        if (this.phase == Phase.FIELD && !bypass && source.getEntity() != null && !this.isInvulnerableTo(source))
        {
            this.endField(true); // found: every clone pops, the heal stops
        }
        boolean hurt = super.hurt(source, amount);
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
            this.stage = Math.min(3, this.stage + 1);
            this.startField(true);
        }
    }

    /** The health his next hit stops at: his next stage line (0 in stage 3). */
    public float stageFloor()
    {
        return switch (this.stage)
        {
            case 1 -> this.getMaxHealth() * TricksterTuning.STAGE2_SHARE;
            case 2 -> this.getMaxHealth() * TricksterTuning.STAGE3_SHARE;
            default -> 0.0F;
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
        this.popClones();
        for (PlagueCrow crow : this.crowsOut())
        {
            crow.crumble();
        }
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
            this.bossBar = new ServerBossEvent(Component.translatable(TricksterTuning.BAR_KEY), BossEvent.BossBarColor.GREEN,
                    BossEvent.BossBarOverlay.PROGRESS);
            this.bossBar.setDarkenScreen(false);
            this.bossBar.setPlayBossMusic(false);
            this.bossBar.setCreateWorldFog(false);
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
                && this.phase != Phase.SINK && this.phase != Phase.UNDER && this.phase != Phase.RISE;
    }

    /** Nobody near for 3 minutes: his clones pop, his crows go, and he hangs dormant again at full health, every perch
     *  holding a crow. */
    @Override
    public void resetFight()
    {
        this.popClones();
        for (PlagueCrow crow : this.crowsOut())
        {
            crow.crumble();
        }
        this.move = null;
        this.stage = 1;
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
    }

    private void showcaseTick(TricksterAnims.Anim playing)
    {
        this.cueSounds(playing);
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
        if (!playing.loop() && !playing.holdLast() && this.anim.ended())
        {
            if (this.showcaseHold < 0)
            {
                this.showcaseHold = SHOWCASE_HOLD;
            }
            else if (--this.showcaseHold <= 0)
            {
                this.showcaseHold = -1;
                this.setCrowBits(ALL_CROWS);
                this.anim.play(TricksterAnims.IDLE, LOOP_BLEND);
            }
        }
    }

    /** Right-click on show: his next animation; sneak + right-click: his death. */
    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand)
    {
        if (!this.isShowcase() || hand != InteractionHand.MAIN_HAND)
        {
            return super.mobInteract(player, hand);
        }
        if (!this.level().isClientSide)
        {
            if (player.isShiftKeyDown())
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
        if (tag.contains(TAG_HOME + "X"))
        {
            this.home = new Vec3(tag.getDouble(TAG_HOME + "X"), tag.getDouble(TAG_HOME + "Y"), tag.getDouble(TAG_HOME + "Z"));
        }
        this.bossScale.load(tag);
        if (this.isShowcase())
        {
            this.phase = Phase.FIGHT;
            this.anim.play(TricksterAnims.IDLE, 0);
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
