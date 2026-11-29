package com.reg21meme.dross.boss.trickster;

import com.reg21meme.dross.DrossColors;
import com.reg21meme.dross.boss.rage.Rage;
import com.reg21meme.dross.dimension.DrossBiomes;
import com.reg21meme.dross.registry.ModEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.core.animation.AnimatableManager;
import software.bernie.geckolib.util.GeckoLibUtil;

import javax.annotation.Nullable;
import java.util.List;
import java.util.UUID;

/**
 * The Plague Crow ({@code dross:plague_crow}; tools/trickster/BOSS_PLAN.md): a crow the size of a Plague Rat. One of
 * the Lord of the Flock's has {@link TricksterTuning#CROW_HEALTH} and one hit swats it; a wild one has its own numbers
 * ({@code WILD_CROW_*}) and is neutral. The crows perched on the Lord of the Flock are this crow: when he sends them each leaves exactly
 * where it sat on him ({@link TricksterBody#perch}), and coming home it lands back on its perch (the perch shows a crow
 * again). What it does ({@link Mode}):
 * <ul>
 *   <li>{@link Mode#ATTACK}: sent at his target, it circles once and dives, pecking (1.5 hearts), pulling up and away
 *       after each peck; after {@link TricksterTuning#CROW_PECKS} pecks or {@link TricksterTuning#CROW_ATTACK_TICKS} ticks
 *       it flies home.</li>
 *   <li>{@link Mode#FLOCK}: swirling over his Field of Scarecrows with the rest of the flock, until it's told to land on
 *       a clone ({@link Mode#LAND_ON}) or to come home ({@link Mode#RETURN}).</li>
 *   <li>{@link Mode#FLEE}: its master dead (or no perch for it), it flies away and is gone.</li>
 *   <li>{@link Mode#WILD} (its spawn egg): it hops about, flies off when a player comes close, pecks back when hurt.</li>
 * </ul>
 * One of his crumbles into a puff of feathers when he dies or is gone. It dies the vanilla way (it's a crow). On show
 * ({@code /dross showcase crows}): frozen, playing what it's told.
 * <p>
 * <b>Its eyes</b> (the user, November 28, 2026, like the moose's coat): a crow that comes into the world in Blightwood
 * (or the sewers under it) has oily green eyes, one anywhere else glowing dark red; only the eyes differ, and the same
 * spawn egg makes either, by where it's used ({@link #isBlight}, synced, saved as {@code Blight}; worked out once, where
 * it comes: a wild one in {@link #finalizeSpawn}, one of the Lord of the Flock's where it leaves him).
 */
public class PlagueCrow extends Monster implements GeoEntity, TricksterController.Animated, TricksterKin
{
    /** What it's doing. */
    public enum Mode
    {
        WILD, ATTACK, FLOCK, RETURN, LAND_ON, FLEE
    }

    private static final EntityDataAccessor<String> DATA_ANIM = SynchedEntityData.defineId(PlagueCrow.class,
            EntityDataSerializers.STRING);
    private static final EntityDataAccessor<Integer> DATA_COUNT = SynchedEntityData.defineId(PlagueCrow.class,
            EntityDataSerializers.INT);
    private static final EntityDataAccessor<Long> DATA_ANCHOR = SynchedEntityData.defineId(PlagueCrow.class,
            EntityDataSerializers.LONG);
    private static final EntityDataAccessor<Float> DATA_PACE = SynchedEntityData.defineId(PlagueCrow.class,
            EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Integer> DATA_BLEND = SynchedEntityData.defineId(PlagueCrow.class,
            EntityDataSerializers.INT);
    private static final EntityDataAccessor<Boolean> DATA_SHOWCASE = SynchedEntityData.defineId(PlagueCrow.class,
            EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<Boolean> DATA_BLIGHT = SynchedEntityData.defineId(PlagueCrow.class,
            EntityDataSerializers.BOOLEAN);
    private static final String TAG_BLIGHT = "Blight";

    /** Its animations, standing first. */
    public static final List<TricksterAnims.Anim> ANIMS = List.of(TricksterAnims.CROW_IDLE, TricksterAnims.CROW_HOP,
            TricksterAnims.CROW_TAKEOFF, TricksterAnims.CROW_FLY, TricksterAnims.CROW_GLIDE, TricksterAnims.CROW_PECK,
            TricksterAnims.CROW_LAND);
    private static final int BLEND = 3;
    private static final int SHOWCASE_HOLD = 15;

    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    private final AnimSync anim;
    @Nullable
    private UUID master;
    private int homePerch = -1;
    private Mode mode = Mode.WILD;
    private int modeTicks;
    private Vec3 center = Vec3.ZERO;
    private Vec3 launchedFrom = Vec3.ZERO;
    @Nullable
    private UUID landHost;
    private int landPerch = -1;
    private boolean landing;
    private int pecks;
    private boolean pecking;
    private boolean diving;
    private int retreat;
    private Vec3 retreatSpot = Vec3.ZERO;
    private double phaseOffset;
    private Vec3 fleeDir = new Vec3(0.0D, 0.5D, 1.0D);
    /** Wild: flying off to this spot (null: on the ground). */
    @Nullable
    private Vec3 wildSpot;
    private int wildAngry;
    private int showcaseHold = -1;

    public PlagueCrow(EntityType<? extends PlagueCrow> type, Level level)
    {
        super(type, level);
        this.anim = new AnimSync(this, TricksterAnims.CROW_MODEL, ANIMS, DATA_ANIM, DATA_COUNT, DATA_ANCHOR, DATA_PACE, DATA_BLEND);
        this.phaseOffset = this.random.nextDouble() * Math.PI * 2.0D;
        this.xpReward = 1;
    }

    public static AttributeSupplier.Builder createAttributes()
    {
        return Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, TricksterTuning.WILD_CROW_HEALTH)
                .add(Attributes.MOVEMENT_SPEED, 0.25D)
                .add(Attributes.FLYING_SPEED, TricksterTuning.WILD_CROW_FLY_SPEED)
                .add(Attributes.FOLLOW_RANGE, 32.0D)
                .add(Attributes.ATTACK_DAMAGE, TricksterTuning.WILD_CROW_PECK_DAMAGE);
    }

    @Override
    protected void defineSynchedData()
    {
        super.defineSynchedData();
        AnimSync.define(this.entityData, DATA_ANIM, DATA_COUNT, DATA_ANCHOR, DATA_PACE, DATA_BLEND,
                TricksterAnims.CROW_IDLE.name());
        this.entityData.define(DATA_SHOWCASE, false);
        this.entityData.define(DATA_BLIGHT, false);
    }

    @Override
    public AnimSync animSync()
    {
        return this.anim;
    }

    // ---------------------------------------------------------------- making one

    /**
     * One of the Lord of the Flock's crows leaving {@code from} (its perch on him or a clone, or far off, flying in),
     * facing {@code yaw}, doing {@code mode} ({@code master} null: it flees).
     *
     * @param homePerch his perch it belongs to (it lands back there), or -1
     */
    @Nullable
    public static PlagueCrow launch(ServerLevel level, @Nullable Trickster master, Vec3 from, float yaw, int homePerch,
                                    Mode mode, @Nullable LivingEntity target, Vec3 center)
    {
        PlagueCrow crow = ModEntities.PLAGUE_CROW.get().create(level);
        if (crow == null)
        {
            return null;
        }
        crow.master = master != null ? master.getUUID() : null;
        crow.homePerch = homePerch;
        crow.mode = master == null ? Mode.FLEE : mode;
        crow.center = center;
        crow.launchedFrom = from;
        crow.setTarget(target);
        if (master != null)
        {
            // his crows have their own health (TricksterTuning: they can be made stronger without the wild ones)
            crow.getAttribute(Attributes.MAX_HEALTH).setBaseValue(TricksterTuning.CROW_HEALTH);
            crow.setHealth(crow.getMaxHealth());
        }
        crow.setBlight(inBlightwood(level, BlockPos.containing(from)));
        crow.setNoGravity(true);
        crow.setPersistenceRequired();
        crow.moveTo(from.x, from.y, from.z, yaw, 0.0F);
        crow.setYBodyRot(yaw);
        crow.setYHeadRot(yaw);
        double a = (yaw + 90.0F) * Mth.DEG_TO_RAD + (crow.random.nextDouble() - 0.5D) * 1.6D;
        crow.fleeDir = new Vec3(Math.cos(a), 0.55D + crow.random.nextDouble() * 0.3D, Math.sin(a)).normalize();
        // the first big wingbeats: up and out from where it sat
        crow.setDeltaMovement(crow.fleeDir.x * 0.15D, 0.28D, crow.fleeDir.z * 0.15D);
        crow.anim.play(TricksterAnims.CROW_TAKEOFF, 0);
        level.addFreshEntity(crow);
        TricksterNoise.crow(crow, "takeoff", 0.8F, 0.9F + crow.random.nextFloat() * 0.25F);
        return crow;
    }

    /** One on show, with the eyes of a crow from anywhere but Blightwood (glowing dark red). */
    @Nullable
    public static PlagueCrow spawnShowcase(ServerLevel level, Vec3 feet, float yaw)
    {
        return spawnShowcase(level, feet, yaw, false);
    }

    /** One on show: standing still, playing what it's told; {@code blight}: Blightwood's (oily green eyes). */
    @Nullable
    public static PlagueCrow spawnShowcase(ServerLevel level, Vec3 feet, float yaw, boolean blight)
    {
        PlagueCrow crow = ModEntities.PLAGUE_CROW.get().create(level);
        if (crow == null)
        {
            return null;
        }
        crow.entityData.set(DATA_SHOWCASE, true);
        crow.setBlight(blight);
        crow.setNoAi(true);
        crow.setSilent(true);
        crow.setNoGravity(true);
        crow.setPersistenceRequired();
        crow.moveTo(feet.x, feet.y, feet.z, yaw, 0.0F);
        crow.setYBodyRot(yaw);
        crow.setYHeadRot(yaw);
        crow.yBodyRotO = yaw;
        crow.yHeadRotO = yaw;
        crow.anim.play(TricksterAnims.CROW_IDLE, 0);
        level.addFreshEntity(crow);
        return crow;
    }

    // ---------------------------------------------------------------- what it is

    public Mode mode()
    {
        return this.mode;
    }

    public boolean isShowcase()
    {
        return this.entityData.get(DATA_SHOWCASE);
    }

    /** Blightwood's own crow (oily green eyes); else one from anywhere else (glowing dark red). Works on both sides. */
    public boolean isBlight()
    {
        return this.entityData.get(DATA_BLIGHT);
    }

    public void setBlight(boolean blight)
    {
        this.entityData.set(DATA_BLIGHT, blight);
    }

    /** Blightwood, or the sewers under it (a crow that comes there has Blightwood's oily green eyes). */
    public static boolean inBlightwood(LevelReader level, BlockPos pos)
    {
        var biome = level.getBiome(pos);
        return biome.is(DrossBiomes.BLIGHTWOOD) || biome.is(DrossBiomes.SEWERS);
    }

    /** A wild one (its spawn egg, {@code /summon}, a natural spawn): its eyes by where it comes. */
    @Override
    public SpawnGroupData finalizeSpawn(ServerLevelAccessor level, DifficultyInstance difficulty, MobSpawnType reason,
                                        @Nullable SpawnGroupData data, @Nullable CompoundTag tag)
    {
        SpawnGroupData result = super.finalizeSpawn(level, difficulty, reason, data, tag);
        this.setBlight(inBlightwood(level, this.blockPosition()));
        return result;
    }

    public boolean belongsTo(Trickster boss)
    {
        return boss.getUUID().equals(this.master);
    }

    /** His perch it belongs to (-1: none). */
    public int homePerch()
    {
        return this.homePerch;
    }

    public boolean inFlock()
    {
        return this.mode == Mode.FLOCK;
    }

    public int pecks()
    {
        return this.pecks;
    }

    @Nullable
    private Trickster master()
    {
        return this.master != null && this.level() instanceof ServerLevel level
                && level.getEntity(this.master) instanceof Trickster boss ? boss : null;
    }

    // ---------------------------------------------------------------- told what to do

    /** Joins the flock swirling over his field (from wherever it is). */
    public void joinFlock(Vec3 centre)
    {
        if (this.mode == Mode.FLEE || this.mode == Mode.WILD)
        {
            return;
        }
        this.setMode(Mode.FLOCK);
        this.center = centre;
    }

    /** Flies down onto a clone's perch and sits there (the clone shows it). */
    public void landOn(TricksterBody host, int perch)
    {
        this.setMode(Mode.LAND_ON);
        this.landHost = host.getUUID();
        this.landPerch = perch;
    }

    /** Flies home to its perch on him. */
    public void goHome()
    {
        if (this.mode == Mode.FLEE || this.mode == Mode.WILD)
        {
            return;
        }
        this.setMode(Mode.RETURN);
    }

    private void setMode(Mode mode)
    {
        this.mode = mode;
        this.modeTicks = 0;
        this.landing = false;
        this.pecking = false;
        this.diving = false;
        this.retreat = 0;
    }

    /** Falls apart into a puff of feathers (its master died or is gone): no drops. */
    public void crumble()
    {
        if (this.level() instanceof ServerLevel level)
        {
            level.sendParticles(new DustParticleOptions(DrossColors.vector(DrossColors.PLAGUE_CROW_FEATHER), 1.2F),
                    this.getX(), this.getY() + 0.25D, this.getZ(), 12, 0.25D, 0.2D, 0.25D, 0.05D);
            level.sendParticles(ParticleTypes.POOF, this.getX(), this.getY() + 0.25D, this.getZ(), 3, 0.1D, 0.1D, 0.1D, 0.01D);
        }
        this.discard();
    }

    // ---------------------------------------------------------------- flying (server)

    /** Flies towards {@code point} at up to {@code speed}, easing its speed and turning to face where it goes. */
    private void flyTo(Vec3 point, double speed)
    {
        Vec3 d = point.subtract(this.position());
        double dist = d.length();
        Vec3 want = dist < 1.0E-3D ? Vec3.ZERO : d.scale(Math.min(speed, dist * 0.5D) / dist);
        Vec3 v = this.getDeltaMovement();
        this.setDeltaMovement(v.add(want.subtract(v).scale(TricksterTuning.CROW_ACCEL)));
        this.faceAlong(this.getDeltaMovement());
    }

    private void faceAlong(Vec3 dir)
    {
        if (dir.x * dir.x + dir.z * dir.z < 1.0E-4D)
        {
            return;
        }
        float want = (float) (Mth.atan2(dir.z, dir.x) * Mth.RAD_TO_DEG) - 90.0F;
        float diff = Mth.wrapDegrees(want - this.getYRot());
        float yaw = this.getYRot() + Mth.clamp(diff * 0.5F, -TricksterTuning.CROW_TURN_MAX, TricksterTuning.CROW_TURN_MAX);
        this.setYRot(yaw);
        this.yBodyRot = yaw;
        this.yHeadRot = yaw;
    }

    @Override
    protected float tickHeadTurn(float bodyRot, float walked)
    {
        this.yBodyRot = this.getYRot();
        this.yHeadRot = this.getYRot();
        return walked;
    }

    @Override
    public void travel(Vec3 input)
    {
        if (this.level().isClientSide)
        {
            return;
        }
        if (this.isNoAi() && this.isShowcase())
        {
            this.setDeltaMovement(Vec3.ZERO);
            return;
        }
        if (this.isDeadOrDying() || !this.isNoGravity())
        {
            super.travel(input); // on the ground (or falling dead): Minecraft's own walking and gravity
            return;
        }
        Vec3 v = this.getDeltaMovement();
        this.move(MoverType.SELF, v);
        if (this.horizontalCollision)
        {
            Vec3 after = this.getDeltaMovement();
            this.setDeltaMovement(after.x, Math.max(after.y, 0.25D), after.z);
        }
        this.calculateEntityAnimation(true);
    }

    @Override
    protected void customServerAiStep()
    {
        super.customServerAiStep();
        if (this.isShowcase() || this.isDeadOrDying())
        {
            return;
        }
        this.modeTicks++;
        if (this.master != null && this.mode != Mode.FLEE && this.tickCount > 20
                && this.tickCount % TricksterTuning.CROW_MASTER_CHECK == 0)
        {
            Trickster boss = this.master();
            if (boss == null || !boss.isAlive() || boss.distanceToSqr(this)
                    > TricksterTuning.CROW_MASTER_RANGE * TricksterTuning.CROW_MASTER_RANGE)
            {
                this.crumble();
                return;
            }
        }
        switch (this.mode)
        {
            case ATTACK -> this.attackTick();
            case FLOCK -> this.flockTick();
            case RETURN, LAND_ON -> this.homeTick();
            case FLEE -> this.fleeTick();
            default -> this.wildTick();
        }
        if (!this.isRemoved())
        {
            this.pickAnimation();
        }
    }

    private void attackTick()
    {
        LivingEntity target = this.getTarget();
        boolean wild = this.master == null;
        if (target == null || !target.isAlive() || target.level() != this.level() || !this.canPeck(target)
                || this.pecks >= (wild ? TricksterTuning.WILD_CROW_PECKS : TricksterTuning.CROW_PECKS)
                || this.modeTicks > (wild ? TricksterTuning.WILD_ANGER_TICKS : TricksterTuning.CROW_ATTACK_TICKS))
        {
            this.attackOver();
            return;
        }
        if (this.pecking)
        {
            Vec3 at = target.position().add(0.0D, target.getBbHeight() * 0.7D, 0.0D);
            Vec3 off = this.position().subtract(at);
            off = off.lengthSqr() < 1.0E-4D ? new Vec3(0.0D, 0.0D, 0.7D) : new Vec3(off.x, 0.0D, off.z).normalize().scale(0.7D);
            this.flyTo(at.add(off), 0.3D);
            this.faceAlong(at.subtract(this.position()));
            if (this.anim.at("hit"))
            {
                AABB box = target.getBoundingBox().inflate(TricksterTuning.CROW_PECK_HIT_REACH - 1.0D);
                if (box.contains(this.position()) || this.distanceTo(target) <= TricksterTuning.CROW_PECK_HIT_REACH + 0.5D)
                {
                    Trickster boss = this.master();
                    float damage = boss != null ? TricksterTuning.CROW_PECK_DAMAGE * boss.damageScale()
                            : TricksterTuning.WILD_CROW_PECK_DAMAGE;
                    target.hurt(this.peckSource(boss), damage);
                }
                TricksterNoise.crow(this, "peck", 0.8F, 0.9F + this.random.nextFloat() * 0.2F);
                this.pecks++;
            }
            if (this.anim.ended())
            {
                this.pecking = false;
                this.retreat = TricksterTuning.CROW_RETREAT_TICKS;
                double a = this.random.nextDouble() * Math.PI * 2.0D;
                this.retreatSpot = target.position().add(Math.cos(a) * 4.0D, 3.5D + this.random.nextDouble() * 2.0D,
                        Math.sin(a) * 4.0D);
            }
            return;
        }
        if (this.retreat > 0)
        {
            this.retreat--;
            this.diving = false;
            this.flyTo(this.retreatSpot, wild ? TricksterTuning.WILD_CROW_FLY_SPEED : TricksterTuning.CROW_FLY_SPEED);
            return;
        }
        if (!wild && this.modeTicks < TricksterTuning.CROW_CIRCLE_TICKS)
        {
            // it circles once round where it left before it dives
            double a = this.phaseOffset + this.modeTicks * Math.PI * 2.0D / TricksterTuning.CROW_CIRCLE_TICKS;
            Vec3 p = this.launchedFrom.add(Math.cos(a) * TricksterTuning.CROW_CIRCLE_RADIUS, 1.5D,
                    Math.sin(a) * TricksterTuning.CROW_CIRCLE_RADIUS);
            this.flyTo(p, TricksterTuning.CROW_FLY_SPEED);
            return;
        }
        Vec3 aim = target.position().add(0.0D, target.getBbHeight() * 0.75D, 0.0D);
        if (!this.diving)
        {
            this.diving = true;
            TricksterNoise.crow(this, "dive", 0.8F, 1.0F);
        }
        this.flyTo(aim, wild ? TricksterTuning.WILD_CROW_DIVE_SPEED : TricksterTuning.CROW_DIVE_SPEED);
        if (this.position().distanceTo(aim) <= TricksterTuning.CROW_PECK_REACH
                || target.getBoundingBox().inflate(0.4D).contains(this.position()))
        {
            this.pecking = true;
            this.diving = false;
            this.anim.play(TricksterAnims.CROW_PECK, BLEND);
        }
    }

    /** Its attack is over: home to its perch, or (wild) off and away. */
    private void attackOver()
    {
        if (this.master != null)
        {
            this.setMode(Mode.RETURN);
        }
        else
        {
            this.setMode(Mode.WILD);
            this.flyOffFrom(this.getTarget() != null ? this.getTarget().position() : this.position());
            this.setTarget(null);
        }
    }

    private boolean canPeck(LivingEntity e)
    {
        if (e.isSpectator() || e instanceof TricksterKin && !Rage.areEnemies(this, e))
        {
            return false;
        }
        return !(e instanceof Player player) || !player.isCreative();
    }

    /** A peck names its master as the attacker (his bonus for more players counts, and the kill credit). */
    private DamageSource peckSource(@Nullable Trickster boss)
    {
        return new DamageSource(this.level().registryAccess().registryOrThrow(Registries.DAMAGE_TYPE)
                .getHolderOrThrow(DamageTypes.MOB_ATTACK), this, boss != null ? boss : this);
    }

    private void flockTick()
    {
        double turn = this.modeTicks * Math.PI * 2.0D / 70.0D;
        double r = TricksterTuning.FLOCK_RADIUS * (0.7D + 0.6D * ((this.phaseOffset * 7.13D) % 1.0D));
        double h = TricksterTuning.FLOCK_HEIGHT + 2.0D * Math.sin(this.phaseOffset * 3.0D + this.modeTicks * 0.05D);
        double a = this.phaseOffset + turn;
        this.flyTo(this.center.add(Math.cos(a) * r, h, Math.sin(a) * r), TricksterTuning.CROW_GLIDE_SPEED);
    }

    /** Coming home (or down onto a clone): onto its perch, landing as it reaches it. */
    private void homeTick()
    {
        Trickster boss = this.master();
        TricksterBody host = null;
        int perch;
        if (this.mode == Mode.LAND_ON)
        {
            if (this.landHost != null && this.level() instanceof ServerLevel level
                    && level.getEntity(this.landHost) instanceof TricksterClone clone && clone.isAlive() && !clone.isPopping())
            {
                host = clone;
            }
            perch = this.landPerch;
            if (host == null)
            {
                // its clone has popped: back into the flock while the field stands, else home
                if (boss != null && boss.fieldUnderway())
                {
                    this.joinFlock(this.center);
                }
                else
                {
                    this.setMode(Mode.RETURN);
                }
                return;
            }
        }
        else
        {
            host = boss;
            perch = this.homePerch;
            if (boss != null && boss.fieldUnderway())
            {
                this.joinFlock(this.center); // (never onto him while his field stands: he must be the one with none)
                return;
            }
            if (boss != null && (perch < 0 || boss.hasCrow(perch)))
            {
                List<Integer> free = boss.freePerches();
                free.remove(Integer.valueOf(perch));
                perch = free.isEmpty() ? -1 : free.get(0);
                this.homePerch = perch;
            }
        }
        if (host == null || perch < 0)
        {
            this.master = null;
            this.setMode(Mode.FLEE);
            return;
        }
        Vec3 p = host.perch(perch);
        Vec3 d = p.subtract(this.position());
        double dist = d.length();
        if (dist > TricksterTuning.CROW_LAND_START)
        {
            this.flyTo(p, dist > 6.0D ? TricksterTuning.CROW_FLY_SPEED : TricksterTuning.CROW_GLIDE_SPEED);
        }
        else
        {
            // in onto it, keeping up with it as it moves
            Vec3 hostV = host.getDeltaMovement();
            Vec3 in = d.scale(0.35D);
            if (in.length() > TricksterTuning.CROW_LAND_SPEED)
            {
                in = in.normalize().scale(TricksterTuning.CROW_LAND_SPEED);
            }
            this.setDeltaMovement(hostV.add(in));
            this.faceAlong(new Vec3(-Mth.sin(host.getYRot() * Mth.DEG_TO_RAD), 0.0D, Mth.cos(host.getYRot() * Mth.DEG_TO_RAD)));
            if (!this.landing)
            {
                this.landing = true;
                this.anim.play(TricksterAnims.CROW_LAND, BLEND);
            }
        }
        if (dist <= TricksterTuning.CROW_LAND_REACH || this.landing && this.anim.ended() && dist < 0.8D
                || this.modeTicks > TricksterTuning.CROW_RETURN_TICKS)
        {
            host.setCrow(perch, true);
            this.discard();
        }
    }

    private void fleeTick()
    {
        this.flyTo(this.position().add(this.fleeDir.scale(4.0D)), TricksterTuning.CROW_FLY_SPEED);
        if (this.modeTicks > TricksterTuning.CROW_FLEE_TICKS)
        {
            this.discard();
        }
    }

    /** Wild: it hops about; a player near and it flies off; on its way it lands again some way off. */
    private void wildTick()
    {
        if (this.wildSpot != null)
        {
            Vec3 d = this.wildSpot.subtract(this.position());
            if (d.length() < 1.5D || this.modeTicks > 160)
            {
                // down to the ground under it, and it lands
                this.wildSpot = null;
                this.modeTicks = 0;
                this.anim.play(TricksterAnims.CROW_LAND, BLEND);
                this.setNoGravity(false);
            }
            else
            {
                this.flyTo(this.wildSpot, TricksterTuning.WILD_CROW_GLIDE_SPEED);
            }
            return;
        }
        Player near = this.level().getNearestPlayer(this, TricksterTuning.WILD_SCARE_RANGE);
        if (near != null && !near.isSpectator() && !near.isCreative())
        {
            this.flyOffFrom(near.position());
            return;
        }
        if (this.onGround() && this.modeTicks > 20 && this.random.nextInt(TricksterTuning.WILD_HOP_EVERY) == 0)
        {
            double a = this.random.nextDouble() * Math.PI * 2.0D;
            this.setYRot((float) (a * Mth.RAD_TO_DEG) - 90.0F);
            this.setDeltaMovement(Math.cos(a) * 0.16D, 0.3D, Math.sin(a) * 0.16D);
            this.hasImpulse = true;
        }
    }

    /** Wild: it takes off and flies away from {@code from}, to land again some way off. */
    private void flyOffFrom(Vec3 from)
    {
        Vec3 away = this.position().subtract(from);
        away = away.lengthSqr() < 1.0E-4D ? new Vec3(1.0D, 0.0D, 0.0D) : new Vec3(away.x, 0.0D, away.z).normalize();
        double a = Math.atan2(away.z, away.x) + (this.random.nextDouble() - 0.5D);
        Vec3 spot = this.position().add(Math.cos(a) * TricksterTuning.WILD_FLEE_DISTANCE, 3.0D,
                Math.sin(a) * TricksterTuning.WILD_FLEE_DISTANCE);
        double ground = com.reg21meme.dross.boss.emberdactyl.EmberBoss.groundUnder(this.level(), spot.x, spot.y, spot.z);
        this.wildSpot = new Vec3(spot.x, ground + 1.0D, spot.z);
        this.modeTicks = 0;
        this.setNoGravity(true);
        this.setDeltaMovement(this.getDeltaMovement().add(0.0D, 0.3D, 0.0D));
        this.anim.play(TricksterAnims.CROW_TAKEOFF, BLEND);
        TricksterNoise.crow(this, "takeoff", 0.8F, 1.0F);
    }

    /** Its animation: a once-animation (take-off, peck, land) plays out; else by how it moves. */
    private void pickAnimation()
    {
        TricksterAnims.Anim now = this.anim.current();
        if (!now.loop() && !this.anim.ended())
        {
            return;
        }
        Vec3 v = this.getDeltaMovement();
        double speed = Math.sqrt(v.x * v.x + v.z * v.z);
        if (!this.isNoGravity())
        {
            this.anim.loop(speed > 0.03D && !this.onGround() || speed > 0.06D ? TricksterAnims.CROW_HOP
                    : TricksterAnims.CROW_IDLE, BLEND);
            return;
        }
        if (this.diving)
        {
            this.anim.loop(TricksterAnims.CROW_GLIDE, BLEND); // (swooping at its target: wings out)
        }
        else if (v.y > 0.06D || speed > 0.38D || this.mode == Mode.FLEE)
        {
            this.anim.loop(TricksterAnims.CROW_FLY, BLEND);
        }
        else
        {
            this.anim.loop(TricksterAnims.CROW_GLIDE, BLEND);
        }
        if (this.tickCount % 12 == 0 && this.anim.is(TricksterAnims.CROW_FLY) && this.random.nextInt(3) == 0)
        {
            TricksterNoise.crow(this, "flap", 0.4F, 0.9F + this.random.nextFloat() * 0.2F);
        }
    }

    // ---------------------------------------------------------------- hurt, death

    /** One hit swats it (its master's own things never hurt it). Wild, it pecks back at whoever hurt it. */
    @Override
    public boolean hurt(DamageSource source, float amount)
    {
        if (this.level().isClientSide)
        {
            return false;
        }
        boolean bypass = source.is(DamageTypeTags.BYPASSES_INVULNERABILITY);
        if (this.isShowcase() && !bypass)
        {
            return false;
        }
        if (!bypass && source.getEntity() instanceof TricksterKin && !Rage.areEnemies(this, source.getEntity()))
        {
            return false;
        }
        if (source.getEntity() instanceof LivingEntity && !bypass && this.master != null)
        {
            amount = Math.max(amount, this.getHealth() + 1.0F); // one hit swats one of his
        }
        boolean hurt = super.hurt(source, amount);
        if (hurt && this.isAlive() && this.master == null && source.getEntity() instanceof LivingEntity by)
        {
            this.setTarget(by);
            this.setNoGravity(true);
            this.wildSpot = null;
            this.setMode(Mode.ATTACK);
        }
        return hurt;
    }

    @Override
    public boolean isInvulnerableTo(DamageSource source)
    {
        if (!source.is(DamageTypeTags.BYPASSES_INVULNERABILITY) && (source.is(DamageTypes.IN_WALL)
                || source.is(DamageTypes.CRAMMING) || source.is(DamageTypes.FALL) || source.is(DamageTypes.FLY_INTO_WALL)))
        {
            return true;
        }
        return super.isInvulnerableTo(source);
    }

    /** It dies the way Minecraft's mobs do (tips over, flashing red), falling if it was flying. */
    @Override
    public void die(DamageSource source)
    {
        super.die(source);
        if (!this.level().isClientSide && this.dead)
        {
            this.setNoGravity(false);
        }
    }

    @Override
    public boolean causeFallDamage(float distance, float multiplier, DamageSource source)
    {
        return false;
    }

    @Override
    protected void checkFallDamage(double y, boolean onGround, net.minecraft.world.level.block.state.BlockState state,
                                   net.minecraft.core.BlockPos pos)
    {
    }

    @Override
    public boolean isPushable()
    {
        return !this.isShowcase() && this.master == null;
    }

    @Override
    public boolean canBeLeashed(Player player)
    {
        return false;
    }

    @Override
    public boolean removeWhenFarAway(double distanceToClosestPlayer)
    {
        return this.master == null && !this.isShowcase() && !this.isPersistenceRequired();
    }

    @Override
    public boolean shouldBeSaved()
    {
        return this.master == null && this.mode != Mode.FLEE && super.shouldBeSaved();
    }

    @Override
    @Nullable
    protected SoundEvent getAmbientSound()
    {
        return this.isShowcase() ? null : TricksterNoise.get(TricksterNoise.CROW + "ambient");
    }

    @Override
    @Nullable
    protected SoundEvent getHurtSound(DamageSource source)
    {
        return TricksterNoise.get(TricksterNoise.CROW + "hurt");
    }

    @Override
    @Nullable
    protected SoundEvent getDeathSound()
    {
        return TricksterNoise.get(TricksterNoise.CROW + "death");
    }

    @Override
    public int getAmbientSoundInterval()
    {
        return 160;
    }

    // ---------------------------------------------------------------- on show

    /** Plays one of its animations on show. */
    public void playShowcase(String name)
    {
        TricksterAnims.Anim a = this.anim.named(name);
        if (a != null)
        {
            this.anim.play(a, BLEND);
            this.showcaseHold = -1;
        }
    }

    @Override
    public void tick()
    {
        super.tick();
        if (this.level().isClientSide)
        {
            return;
        }
        this.anim.tick();
        if (this.isShowcase())
        {
            TricksterAnims.Anim now = this.anim.current();
            if (!now.loop() && !now.holdLast() && this.anim.ended())
            {
                if (this.showcaseHold < 0)
                {
                    this.showcaseHold = SHOWCASE_HOLD;
                }
                else if (--this.showcaseHold <= 0)
                {
                    this.showcaseHold = -1;
                    this.anim.play(TricksterAnims.CROW_IDLE, BLEND);
                }
            }
        }
    }

    /** Right-click on show: its next animation. */
    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand)
    {
        if (!this.isShowcase() || hand != InteractionHand.MAIN_HAND)
        {
            return super.mobInteract(player, hand);
        }
        if (!this.level().isClientSide)
        {
            int i = ANIMS.indexOf(this.anim.current());
            this.playShowcase(ANIMS.get((i + 1) % ANIMS.size()).name());
        }
        return InteractionResult.sidedSuccess(this.level().isClientSide);
    }

    // ---------------------------------------------------------------- GeckoLib, saving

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

    @Override
    public void addAdditionalSaveData(CompoundTag tag)
    {
        super.addAdditionalSaveData(tag);
        tag.putBoolean("Showcase", this.isShowcase());
        tag.putBoolean(TAG_BLIGHT, this.isBlight());
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag)
    {
        super.readAdditionalSaveData(tag);
        this.setBlight(tag.getBoolean(TAG_BLIGHT));
        if (tag.getBoolean("Showcase"))
        {
            this.entityData.set(DATA_SHOWCASE, true);
            this.setNoAi(true);
            this.setSilent(true);
            this.setNoGravity(true);
        }
    }
}
