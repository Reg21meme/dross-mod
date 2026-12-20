package com.reg21meme.dross.boss.trickster;

import com.reg21meme.dross.DrossColors;
import com.reg21meme.dross.boss.rage.Rage;
import com.reg21meme.dross.dimension.DrossBiomes;
import com.reg21meme.dross.registry.ModEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.EntitySelector;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.core.animation.AnimatableManager;
import software.bernie.geckolib.util.GeckoLibUtil;

import javax.annotation.Nullable;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collections;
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
 *   <li>{@link Mode#TORRENT}: one of the crows he pours out of his open coat (move 9): no AI, flying straight out, gone in
 *       a puff of feathers after about a second; the cone's damage is his ({@link Trickster}), not theirs.</li>
 *   <li>{@link Mode#FLEE}: its master dead (or no perch for it), it flies away and is gone.</li>
 *   <li>{@link Mode#WILD} (its spawn egg): neutral (it never attacks first; hurt, it pecks back for half a heart). It
 *       likes to sit up high, on a treetop, a branch or a giant mushroom's cap, best at the edge of the top
 *       ({@link CrowPerchSearch}); it flies off when a player comes close; and it steals from a dead player's things,
 *       carrying one in its bill to a treetop and leaving it there ({@link PlagueCrowLoot}).</li>
 * </ul>
 * One of his crumbles into a puff of feathers when he dies or is gone. It dies the vanilla way (it's a crow). On show
 * ({@code /dross showcase crows}): frozen, playing what it's told.
 * <p>
 * <b>Its eyes</b> (the user, November 28, 2026, like the moose's coat): a crow that comes into the world in Blightwood
 * (or the sewers under it) has oily green eyes, one anywhere else glowing purple; only the eyes differ, and the same
 * spawn egg makes either, by where it's used ({@link #isBlight}, synced, saved as {@code Blight}; worked out once, where
 * it comes: a wild one in {@link #finalizeSpawn}; the Lord of the Flock's are always Blightwood's, like the crows
 * drawn on his coat).
 */
public class PlagueCrow extends Monster implements GeoEntity, TricksterController.Animated, TricksterKin
{
    /** What it's doing. */
    public enum Mode
    {
        WILD, ATTACK, FLOCK, RETURN, LAND_ON, FLEE, TORRENT, LINE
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
    /** One of the Lord of the Flock's in his stage 3: its eyes blood red (round 4, December 18, 2026). */
    private static final EntityDataAccessor<Boolean> DATA_RED_EYES = SynchedEntityData.defineId(PlagueCrow.class,
            EntityDataSerializers.BOOLEAN);
    /** What a wild one carries in its bill (its loot), synced so it's drawn there. */
    private static final EntityDataAccessor<ItemStack> DATA_HELD = SynchedEntityData.defineId(PlagueCrow.class,
            EntityDataSerializers.ITEM_STACK);
    private static final String TAG_HELD = "Held";
    /** Its middle, over its feet (where its way to a perch is checked from and to). */
    private static final double MIDDLE = TricksterTuning.CROW_HEIGHT * 0.5D;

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
    private int wildAngry;
    /** Wild: what it's doing, and how long it has been at it. */
    private Wild wild = Wild.GROUND;
    private int wildTicks;
    /** Wild, flying: the points it flies through, and where its flight ends. */
    private final ArrayDeque<Vec3> route = new ArrayDeque<>();
    private Dest dest = Dest.GROUND;
    /** Wild: the perch it's flying to or sits on (its block), the perch's open side, and where its feet go on it. */
    @Nullable
    private BlockPos perchTarget;
    @Nullable
    private Direction perchOpen;
    private Vec3 landAt = Vec3.ZERO;
    private boolean landAnim;
    /** Wild, flying: the nearest it has come to its next point, and how long since it got nearer (stuck). */
    private double progressBest = Double.MAX_VALUE;
    private int progressTicks;
    private Vec3 hoverAt = Vec3.ZERO;
    private int hoverTicks;
    /** Wild, flying: it's on its way straight down (it gave up where it was going); stuck again, it just drops. */
    private boolean descending;
    /** Wild: its look round for a perch, spread over ticks (null: none going). */
    @Nullable
    private CrowPerchSearch search;
    /** Wild, stealing: the dead player's item it's going for. */
    @Nullable
    private UUID stealTarget;
    private boolean grabPecked;
    /** Wild, carrying: how many times it has looked for a treetop and found none it could get to. */
    private int stashTries;
    /** Wild: it steals again from this game time. */
    private long stealReadyAt;
    /** Wild, perched: how long it sits on, when it next looks about, where it looks, and how long it has been off its feet. */
    private int sitTicks;
    private int lookIn;
    private float lookYaw;
    private int offGround;
    /** Wild, on the ground: how long it stays down before it looks for somewhere high (-1: not picked yet). */
    private int groundRest = -1;
    /** Wild, circling: the hurt player it glides over, how long it stays, where it is round its circle and which way it
     *  goes round (1 or -1); it circles again from this game time. */
    @Nullable
    private UUID circleTarget;
    private int circleTicks;
    private double circleAngle;
    private int circleSpin = 1;
    private long circleReadyAt;

    /** What a wild one is doing. */
    private enum Wild
    {
        /** On the ground, hopping about. */
        GROUND,
        /** Flying along its route. */
        FLYING,
        /** Coming down onto its perch. */
        LANDING,
        /** Sitting up high. */
        PERCHED,
        /** Flying to a dead player's item. */
        STEAL,
        /** On the ground beside it, pecking it up. */
        GRAB,
        /** Gliding in circles over a hurt player. */
        CIRCLE
    }

    /** Where a wild one's flight ends. */
    private enum Dest
    {
        /** Down on the ground. */
        GROUND,
        /** On its perch. */
        PERCH,
        /** Hovering (waiting on its look round for a perch). */
        HOVER
    }
    private int showcaseHold = -1;
    /** A torrent crow: how many ticks it flies before it bursts. */
    private int torrentLife;
    /** A crow of his crow line (Mode.LINE): its way out, how far it has still to go, back to him yet, what it has
     *  touched. */
    private Vec3 lineDir = Vec3.ZERO;
    private double lineLeft;
    private boolean lineBack;
    private final java.util.Set<UUID> lineTouched = new java.util.HashSet<>();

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
        this.entityData.define(DATA_RED_EYES, false);
        this.entityData.define(DATA_HELD, ItemStack.EMPTY);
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
        crow.setBlight(true);       // his crows are Blightwood's (oily green eyes), as drawn on his coat
        crow.setRedEyes(master != null && master.isEvil());   // (his stage 3: blood red)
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

    /**
     * One of the crows he pours out of his coat (the crow torrent): it flies straight along {@code dir} at
     * {@link TricksterTuning#TORRENT_SPEED} for {@code life} ticks, then bursts in a puff of feathers and dark smoke.
     */
    @Nullable
    public static PlagueCrow torrent(ServerLevel level, Trickster master, Vec3 from, Vec3 dir, int life)
    {
        PlagueCrow crow = ModEntities.PLAGUE_CROW.get().create(level);
        if (crow == null)
        {
            return null;
        }
        crow.master = master.getUUID();
        crow.mode = Mode.TORRENT;
        crow.torrentLife = life;
        crow.fleeDir = dir.normalize();
        crow.setBlight(true);
        crow.setRedEyes(master.isEvil());
        crow.setNoGravity(true);
        crow.setPersistenceRequired();
        crow.setSilent(true);
        float yaw = (float) (Mth.atan2(dir.z, dir.x) * Mth.RAD_TO_DEG) - 90.0F;
        crow.moveTo(from.x, from.y, from.z, yaw, 0.0F);
        crow.setYBodyRot(yaw);
        crow.setYHeadRot(yaw);
        crow.setDeltaMovement(crow.fleeDir.scale(TricksterTuning.TORRENT_SPEED));
        crow.anim.play(TricksterAnims.CROW_FLY, 0);
        level.addFreshEntity(crow);
        return crow;
    }

    /**
     * One of the crows of his crow line: it flies straight along {@code dir} at {@link TricksterTuning#CROW_LINE_SPEED}
     * for {@code reach} blocks, pushing back what it touches, then flies back into him.
     */
    @Nullable
    public static PlagueCrow line(ServerLevel level, Trickster master, Vec3 from, Vec3 dir, double reach)
    {
        PlagueCrow crow = ModEntities.PLAGUE_CROW.get().create(level);
        if (crow == null)
        {
            return null;
        }
        crow.master = master.getUUID();
        crow.mode = Mode.LINE;
        crow.lineDir = dir.normalize();
        crow.lineLeft = reach;
        crow.setBlight(true);
        crow.setRedEyes(master.isEvil());
        crow.setNoGravity(true);
        crow.setPersistenceRequired();
        crow.setSilent(true);
        float yaw = (float) (Mth.atan2(dir.z, dir.x) * Mth.RAD_TO_DEG) - 90.0F;
        crow.moveTo(from.x, from.y, from.z, yaw, 0.0F);
        crow.setYBodyRot(yaw);
        crow.setYHeadRot(yaw);
        crow.setDeltaMovement(crow.lineDir.scale(TricksterTuning.CROW_LINE_SPEED));
        crow.anim.play(TricksterAnims.CROW_GLIDE, 0);
        level.addFreshEntity(crow);
        return crow;
    }

    /** One on show, with the eyes of a crow from anywhere but Blightwood (glowing purple). */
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

    /** Blightwood's own crow (oily green eyes); else one from anywhere else (glowing purple). Works on both sides. */
    public boolean isBlight()
    {
        return this.entityData.get(DATA_BLIGHT);
    }

    public void setBlight(boolean blight)
    {
        this.entityData.set(DATA_BLIGHT, blight);
    }

    /** True while its master is in his stage 3: its eyes glow blood red (both sides). */
    public boolean hasRedEyes()
    {
        return this.entityData.get(DATA_RED_EYES);
    }

    public void setRedEyes(boolean red)
    {
        if (this.hasRedEyes() != red)
        {
            this.entityData.set(DATA_RED_EYES, red);
        }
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
        if (this.mode == Mode.FLEE || this.mode == Mode.WILD || this.mode == Mode.TORRENT || this.mode == Mode.LINE)
        {
            return;
        }
        this.setMode(Mode.FLOCK);
        this.center = centre;
    }

    /** A crow in its master's flock circles over {@code centre} from now on (it follows his target). */
    public void moveFlock(Vec3 centre)
    {
        if (this.mode == Mode.FLOCK)
        {
            this.center = centre;
        }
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
        if (this.mode == Mode.FLEE || this.mode == Mode.WILD || this.mode == Mode.TORRENT || this.mode == Mode.LINE)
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
        // His own crows out flying pass through blocks (the user, December 19, 2026: one got stuck on a fence post in
        // the corn); a wild one doesn't.
        this.noPhysics = this.phasesThroughBlocks();
        this.move(MoverType.SELF, v);
        if (this.horizontalCollision && !(this.mode == Mode.WILD && this.wild == Wild.LANDING))
        {
            Vec3 after = this.getDeltaMovement();
            this.setDeltaMovement(after.x, Math.max(after.y, 0.25D), after.z);
        }
        this.calculateEntityAnimation(true);
    }

    /** His own crows flying out (circling, going home, going for someone) pass through blocks. */
    private boolean phasesThroughBlocks()
    {
        return this.master != null && (this.mode == Mode.FLOCK || this.mode == Mode.RETURN || this.mode == Mode.LAND_ON
                || this.mode == Mode.ATTACK);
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
            case TORRENT -> this.torrentTick();
            case LINE -> this.lineTick();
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
            TricksterNoise.crow(this, "flap", 0.8F, 1.0F);      // (no dive sound: the user, November 29, 2026)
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

    /** A torrent crow: straight out, then a puff (at once if it hits something solid). */
    private void torrentTick()
    {
        this.setDeltaMovement(this.fleeDir.scale(TricksterTuning.TORRENT_SPEED));
        this.faceAlong(this.fleeDir);
        if (this.modeTicks > this.torrentLife || this.horizontalCollision || this.verticalCollision)
        {
            if (this.level() instanceof ServerLevel level)
            {
                level.sendParticles(new DustParticleOptions(DrossColors.vector(DrossColors.PLAGUE_CROW_FEATHER), 1.1F),
                        this.getX(), this.getY() + 0.2D, this.getZ(), 5, 0.2D, 0.15D, 0.2D, 0.04D);
                level.sendParticles(new DustParticleOptions(DrossColors.vector(DrossColors.TRICKSTER_TORRENT_SMOKE), 1.3F),
                        this.getX(), this.getY() + 0.2D, this.getZ(), 3, 0.2D, 0.15D, 0.2D, 0.02D);
            }
            this.discard();
        }
    }

    /** A crow of his crow line: straight out, pushing back what it touches, then back into him (a wall turns it back;
     *  back at him, or blocked on its way back, it goes in a puff). */
    private void lineTick()
    {
        Trickster boss = this.master();
        if (boss == null || this.modeTicks > TricksterTuning.CROW_LINE_MAX_TICKS)
        {
            this.linePuff();
            return;
        }
        if (!this.lineBack)
        {
            this.setDeltaMovement(this.lineDir.scale(TricksterTuning.CROW_LINE_SPEED));
            this.faceAlong(this.lineDir);
            this.lineLeft -= TricksterTuning.CROW_LINE_SPEED;
            this.lineShove(boss);
            if (this.lineLeft <= 0.0D || this.horizontalCollision || this.verticalCollision)
            {
                this.lineBack = true;
            }
            return;
        }
        Vec3 home = boss.position().add(0.0D, TricksterTuning.CROW_LINE_HOME_UP, 0.0D);
        Vec3 d = home.subtract(this.position());
        double dist = d.length();
        if (dist <= TricksterTuning.CROW_LINE_HOME_REACH || this.horizontalCollision && this.modeTicks > 4)
        {
            this.linePuff();
            return;
        }
        Vec3 dir = d.scale(1.0D / dist);
        this.setDeltaMovement(dir.scale(Math.min(TricksterTuning.CROW_LINE_BACK_SPEED, dist)));
        this.faceAlong(dir);
    }

    /** What a crow of the line touches on its way out: pushed along the line (and up a little) once by each crow, hurt if
     *  it can be just then. */
    private void lineShove(Trickster boss)
    {
        AABB area = this.getBoundingBox().inflate(TricksterTuning.CROW_LINE_REACH);
        Vec3 flat = new Vec3(this.lineDir.x, 0.0D, this.lineDir.z);
        flat = flat.lengthSqr() < 1.0E-4D ? Vec3.ZERO : flat.normalize();
        for (LivingEntity e : this.level().getEntitiesOfClass(LivingEntity.class, area, boss::canHit))
        {
            if (!this.lineTouched.add(e.getUUID()))
            {
                continue;
            }
            e.hurt(this.damageSources().mobAttack(boss), TricksterTuning.CROW_LINE_DAMAGE * boss.damageScale());
            double keep = 1.0D - Mth.clamp(e.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE), 0.0D, 1.0D);
            e.push(flat.x * TricksterTuning.CROW_LINE_PUSH * keep, TricksterTuning.CROW_LINE_LIFT * keep,
                    flat.z * TricksterTuning.CROW_LINE_PUSH * keep);
            e.hurtMarked = true;
        }
    }

    private void linePuff()
    {
        if (this.level() instanceof ServerLevel level)
        {
            level.sendParticles(new DustParticleOptions(DrossColors.vector(DrossColors.PLAGUE_CROW_FEATHER), 1.1F),
                    this.getX(), this.getY() + 0.2D, this.getZ(), 4, 0.2D, 0.15D, 0.2D, 0.04D);
        }
        this.discard();
    }

    private void fleeTick()
    {
        this.flyTo(this.position().add(this.fleeDir.scale(4.0D)), TricksterTuning.CROW_FLY_SPEED);
        if (this.modeTicks > TricksterTuning.CROW_FLEE_TICKS)
        {
            this.discard();
        }
    }

    // ---------------------------------------------------------------- wild (its spawn egg)
    // The user, November 29, 2026: "neutral mob, doesn't do too much damage; make it also steal items when you die, from
    // your corpse, and hold it in its mouth and place it on top of trees; make it go on top of mushroom caps and tree
    // branches, or at the edge of the top of those mushroom caps and trees, to hang out." It never attacks first (hurt, it
    // pecks back: attackTick). It likes to sit up high, on a treetop, a branch or a giant mushroom's cap, best at the edge
    // of the top (CrowPerchSearch); it flies off when a player comes close (to another perch if it finds one); and when a
    // player dies near, it may fly down to one of their things, peck it up, carry it in its bill and put it down on a
    // treetop (PlagueCrowLoot).

    /** Wild, every tick: a player too near scares it off; its look round for a perch goes on; then what it's doing. */
    private void wildTick()
    {
        this.wildTicks++;
        if ((this.wild == Wild.GROUND || this.wild == Wild.PERCHED || this.wild == Wild.FLYING) && !this.carrying()
                && this.tickCount % TricksterTuning.WILD_CROW_LOW_CHECK == 0 && this.tryCircle())
        {
            return; // (a hurt player doesn't scare it: it comes to glide over them)
        }
        if (this.wild == Wild.GROUND || this.wild == Wild.PERCHED || this.wild == Wild.GRAB)
        {
            double range = this.carrying() || this.wild == Wild.GRAB ? TricksterTuning.WILD_CROW_LOOT_SCARE_RANGE
                    : TricksterTuning.WILD_SCARE_RANGE;
            Player near = this.level().getNearestPlayer(this.getX(), this.getY(), this.getZ(), range,
                    EntitySelector.NO_CREATIVE_OR_SPECTATOR);
            if (near != null)
            {
                this.flyOffFrom(near.position());
                return;
            }
        }
        if (this.search != null && this.search.step(this.level(), this.random))
        {
            CrowPerchSearch done = this.search;
            this.search = null;
            this.searchDone(done);
        }
        switch (this.wild)
        {
            case FLYING -> this.flyingTick();
            case LANDING -> this.landingTick();
            case PERCHED -> this.perchedTick();
            case STEAL -> this.stealTick();
            case GRAB -> this.grabTick();
            case CIRCLE -> this.circleTick();
            default -> this.groundTick();
        }
    }

    /** On the ground: hopping about; after a while it looks for somewhere high (carrying, for a treetop for its loot). */
    private void groundTick()
    {
        if (this.isNoGravity())
        {
            this.setNoGravity(false);
        }
        if (this.onGround())
        {
            BlockPos under = BlockPos.containing(this.getX(), this.getY() - 0.2D, this.getZ());
            if (this.level().getBlockState(under).is(CrowPerchSearch.PERCHES))
            {
                this.perch(under, null); // (it came down on leaves, a log or a cap: it sits there)
                return;
            }
        }
        if (this.tryLoot())
        {
            return;
        }
        if (this.carrying())
        {
            if (this.search == null && this.wildTicks > TricksterTuning.WILD_CROW_GRAB_WAIT)
            {
                if (this.stashTries >= TricksterTuning.WILD_CROW_STASH_TRIES)
                {
                    this.stashHeld(); // (nowhere high it could get to: it puts its loot down here)
                }
                else
                {
                    this.startSearch(CrowPerchSearch.Purpose.STASH, null, null);
                }
            }
            return;
        }
        if (this.groundRest < 0)
        {
            this.groundRest = 1 + this.random.nextInt(TricksterTuning.WILD_CROW_GROUND_FIRST);
        }
        if (this.search == null && this.wildTicks > this.groundRest)
        {
            this.startSearch(CrowPerchSearch.Purpose.HANGOUT, null, null);
            this.groundRest = TricksterTuning.WILD_CROW_GROUND_MIN
                    + this.random.nextInt(TricksterTuning.WILD_CROW_GROUND_MAX - TricksterTuning.WILD_CROW_GROUND_MIN + 1);
            this.wildTicks = 0;
        }
        if (this.onGround() && this.wildTicks > 20 && this.random.nextInt(TricksterTuning.WILD_HOP_EVERY) == 0)
        {
            double a = this.random.nextDouble() * Math.PI * 2.0D;
            this.setYRot((float) (a * Mth.RAD_TO_DEG) - 90.0F);
            this.setDeltaMovement(Math.cos(a) * 0.16D, TricksterTuning.WILD_CROW_HOP_UP, Math.sin(a) * 0.16D);
            this.hasImpulse = true;
        }
    }

    /** Flying along its route: through each point; at its end down onto the ground, in onto its perch, or hovering. */
    private void flyingTick()
    {
        if (!this.isNoGravity())
        {
            this.setNoGravity(true);
        }
        Vec3 next = this.route.peekFirst();
        if (next == null)
        {
            if (this.dest == Dest.PERCH)
            {
                this.wild = Wild.LANDING;
                this.wildTicks = 0;
                this.landAnim = false;
            }
            else if (this.dest == Dest.GROUND)
            {
                this.landHere();
            }
            else
            {
                this.hoverTick();
            }
            return;
        }
        Vec3 d = next.subtract(this.position());
        double dist = d.length();
        boolean down = this.route.size() == 1 && this.dest == Dest.GROUND;
        if (dist < (down ? TricksterTuning.WILD_CROW_GROUND_REACH : TricksterTuning.WILD_CROW_WAYPOINT_REACH))
        {
            this.route.pollFirst();
            this.progressBest = Double.MAX_VALUE;
            this.progressTicks = 0;
            if (down)
            {
                this.landHere(); // down to the ground under it, and it lands
            }
            return;
        }
        if (this.stuck(dist) || this.wildTicks > TricksterTuning.WILD_CROW_FLIGHT_TICKS)
        {
            this.giveUpFlight();
            return;
        }
        this.flyTo(next, d.y > 1.0D ? TricksterTuning.WILD_CROW_FLY_SPEED : TricksterTuning.WILD_CROW_GLIDE_SPEED);
    }

    /** Hovering where it is while it looks round for a treetop (carrying); with none being looked for, it comes down. */
    private void hoverTick()
    {
        if (this.hoverTicks++ == 0)
        {
            this.hoverAt = this.position();
        }
        this.flyTo(this.hoverAt, TricksterTuning.WILD_CROW_HOVER_SPEED);
        if (this.search == null)
        {
            if (this.carrying() && this.stashTries < TricksterTuning.WILD_CROW_STASH_TRIES)
            {
                this.startSearch(CrowPerchSearch.Purpose.STASH, null, null);
            }
            else
            {
                this.landBelow();
            }
        }
        else if (this.hoverTicks > TricksterTuning.WILD_CROW_HOVER_TICKS)
        {
            this.search = null;
            this.landBelow();
        }
    }

    /** True once it hasn't got nearer its next point for a while (stuck against something). */
    private boolean stuck(double dist)
    {
        if (dist < this.progressBest - TricksterTuning.WILD_CROW_STUCK_PROGRESS)
        {
            this.progressBest = dist;
            this.progressTicks = 0;
            return false;
        }
        return ++this.progressTicks > TricksterTuning.WILD_CROW_STUCK_TICKS;
    }

    /** It can't get where it was going: it comes down where it is (carrying, that counts as a treetop it didn't find). */
    private void giveUpFlight()
    {
        if (this.carrying())
        {
            this.stashTries++;
        }
        if (this.descending || this.wild == Wild.LANDING)
        {
            this.landHere(); // (it can't even get down: it drops the last bit)
        }
        else
        {
            this.landBelow();
        }
    }

    /** It lands where it is (gravity takes it the last bit). */
    private void landHere()
    {
        this.route.clear();
        this.perchTarget = null;
        this.perchOpen = null;
        this.setNoGravity(false);
        this.anim.play(TricksterAnims.CROW_LAND, BLEND);
        this.wild = Wild.GROUND;
        this.wildTicks = 0;
    }

    /** It glides down onto whatever is under it, the ground or the top of a tree (or lands, already near it). */
    private void landBelow()
    {
        int top = this.level().getHeight(Heightmap.Types.MOTION_BLOCKING, Mth.floor(this.getX()), Mth.floor(this.getZ()));
        double ground = top <= this.getY() + 0.5D ? top
                : com.reg21meme.dross.boss.emberdactyl.EmberBoss.groundUnder(this.level(), this.getX(), this.getY(), this.getZ());
        if (this.getY() - ground < TricksterTuning.WILD_CROW_GROUND_REACH)
        {
            this.landHere();
            return;
        }
        this.perchTarget = null;
        this.perchOpen = null;
        this.setFlight(Dest.GROUND, new Vec3(this.getX(), ground + 1.0D, this.getZ()));
        this.descending = true;
    }

    /** Coming down onto its perch: slowly in to where its feet go, its wings flared, facing out over an edge. */
    private void landingTick()
    {
        if (this.perchTarget == null || !this.level().getBlockState(this.perchTarget).is(CrowPerchSearch.PERCHES)
                || !CrowPerchSearch.roomOver(this.level(), this.perchTarget))
        {
            this.giveUpFlight(); // (its perch has gone, or something's on it now)
            return;
        }
        Vec3 d = this.landAt.subtract(this.position());
        double dist = d.length();
        Vec3 want = dist < 1.0E-3D ? Vec3.ZERO : d.scale(Math.min(TricksterTuning.WILD_CROW_LAND_SPEED, dist * 0.5D) / dist);
        Vec3 v = this.getDeltaMovement();
        this.setDeltaMovement(v.add(want.subtract(v).scale(TricksterTuning.CROW_ACCEL)));
        boolean close = dist < TricksterTuning.WILD_CROW_LAND_ANIM_AT;
        if (close && this.perchOpen != null)
        {
            this.faceAlong(new Vec3(this.perchOpen.getStepX(), 0.0D, this.perchOpen.getStepZ()));
        }
        else
        {
            this.faceAlong(d);
        }
        if (close && !this.landAnim)
        {
            this.landAnim = true;
            this.anim.play(TricksterAnims.CROW_LAND, BLEND);
        }
        if (dist < TricksterTuning.WILD_CROW_LAND_REACH || this.onGround() || this.wildTicks > TricksterTuning.WILD_CROW_LAND_TICKS)
        {
            if (!this.landAnim)
            {
                this.anim.play(TricksterAnims.CROW_LAND, BLEND);
            }
            this.setNoGravity(false);
            this.setDeltaMovement(Vec3.ZERO);
            this.perch(this.perchTarget, this.perchOpen);
        }
    }

    /** It sits on {@code block} (open: the side it looks out over; null: picked here); carrying, it puts its loot down. */
    private void perch(BlockPos block, @Nullable Direction open)
    {
        if (open == null)
        {
            List<Direction> sides = CrowPerchSearch.openSides(this.level(), block);
            open = sides.isEmpty() ? null : sides.get(this.random.nextInt(sides.size()));
        }
        this.route.clear();
        this.wild = Wild.PERCHED;
        this.wildTicks = 0;
        this.perchTarget = block;
        this.perchOpen = open;
        this.offGround = 0;
        this.sitTicks = this.sitTime();
        this.lookIn = TricksterTuning.WILD_CROW_LOOK_MIN;
        this.lookYaw = this.getYRot();
        if (this.carrying())
        {
            this.stashHeld();
        }
    }

    private int sitTime()
    {
        return TricksterTuning.WILD_CROW_SIT_MIN
                + this.random.nextInt(TricksterTuning.WILD_CROW_SIT_MAX - TricksterTuning.WILD_CROW_SIT_MIN + 1);
    }

    /** Sitting up high: looking about, now and then a hop along the top; when it has sat long enough, it moves on. */
    private void perchedTick()
    {
        if (this.isNoGravity())
        {
            this.setNoGravity(false);
        }
        if (!this.onGround())
        {
            if (++this.offGround > TricksterTuning.WILD_CROW_HOP_AIR)
            {
                this.takeOff(); // (its perch has gone from under it: it flutters down)
                this.landBelow();
            }
            return;
        }
        this.offGround = 0;
        if (this.carrying())
        {
            this.stashHeld();
        }
        if (this.tryLoot())
        {
            return;
        }
        if (--this.lookIn <= 0)
        {
            float base = this.perchOpen != null ? this.perchOpen.toYRot() : this.getYRot();
            this.lookYaw = base + (this.random.nextFloat() * 2.0F - 1.0F) * TricksterTuning.WILD_CROW_LOOK_SWING;
            this.lookIn = TricksterTuning.WILD_CROW_LOOK_MIN
                    + this.random.nextInt(TricksterTuning.WILD_CROW_LOOK_MAX - TricksterTuning.WILD_CROW_LOOK_MIN + 1);
        }
        float diff = Mth.wrapDegrees(this.lookYaw - this.getYRot());
        if (Math.abs(diff) > 0.5F)
        {
            float yaw = this.getYRot() + Mth.clamp(diff, -TricksterTuning.WILD_CROW_LOOK_TURN, TricksterTuning.WILD_CROW_LOOK_TURN);
            this.setYRot(yaw);
            this.yBodyRot = yaw;
            this.yHeadRot = yaw;
        }
        if (this.search != null)
        {
            return;
        }
        if (this.random.nextInt(TricksterTuning.WILD_CROW_PERCH_HOP_EVERY) == 0 && this.hopAlong())
        {
            return;
        }
        if (--this.sitTicks <= 0)
        {
            double r = this.random.nextDouble();
            if (r < TricksterTuning.WILD_CROW_MOVE_CHANCE)
            {
                this.startSearch(CrowPerchSearch.Purpose.HANGOUT, null, this.perchTarget);
            }
            else if (r >= TricksterTuning.WILD_CROW_MOVE_CHANCE + TricksterTuning.WILD_CROW_DOWN_CHANCE || !this.comeDown())
            {
                this.sitTicks = this.sitTime();
            }
        }
    }

    /** A hop onto a perch block beside it (along the top of the canopy or the cap); false: none. */
    private boolean hopAlong()
    {
        BlockPos at = this.perchTarget != null ? this.perchTarget : BlockPos.containing(this.getX(), this.getY() - 0.2D, this.getZ());
        List<BlockPos> options = new ArrayList<>();
        for (Direction d : Direction.Plane.HORIZONTAL)
        {
            for (int dy = -1; dy <= 1; dy++)
            {
                BlockPos p = at.relative(d).above(dy);
                if (this.level().getBlockState(p).is(CrowPerchSearch.PERCHES) && CrowPerchSearch.roomOver(this.level(), p)
                        && (dy < 1 || CrowPerchSearch.empty(this.level(), at.above(2))))
                {
                    options.add(p);
                }
            }
        }
        if (options.isEmpty())
        {
            return false;
        }
        BlockPos to = options.get(this.random.nextInt(options.size()));
        double dx = to.getX() + 0.5D - this.getX();
        double dz = to.getZ() + 0.5D - this.getZ();
        double up = TricksterTuning.WILD_CROW_HOP_UP + (to.getY() > at.getY() ? TricksterTuning.WILD_CROW_HOP_UP_STEP : 0.0D);
        this.setDeltaMovement(dx * TricksterTuning.WILD_CROW_HOP_PUSH, up, dz * TricksterTuning.WILD_CROW_HOP_PUSH);
        this.hasImpulse = true;
        float yaw = (float) (Mth.atan2(dz, dx) * Mth.RAD_TO_DEG) - 90.0F;
        this.setYRot(yaw);
        this.yBodyRot = yaw;
        this.yHeadRot = yaw;
        this.lookYaw = yaw;
        this.perchTarget = to;
        List<Direction> sides = CrowPerchSearch.openSides(this.level(), to);
        this.perchOpen = sides.isEmpty() ? null : sides.get(this.random.nextInt(sides.size()));
        this.offGround = -TricksterTuning.WILD_CROW_HOP_AIR; // (in the air a moment: that isn't falling off)
        return true;
    }

    /** Down off its perch to the ground some way off; false: nowhere it could fly straight down to. */
    private boolean comeDown()
    {
        for (int i = 0; i < 4; i++)
        {
            double a = this.random.nextDouble() * Math.PI * 2.0D;
            double r = TricksterTuning.WILD_CROW_DOWN_MIN
                    + this.random.nextDouble() * (TricksterTuning.WILD_CROW_DOWN_MAX - TricksterTuning.WILD_CROW_DOWN_MIN);
            double x = this.getX() + Math.cos(a) * r;
            double z = this.getZ() + Math.sin(a) * r;
            if (!this.level().isLoaded(BlockPos.containing(x, this.getY(), z)))
            {
                continue;
            }
            double ground = com.reg21meme.dross.boss.emberdactyl.EmberBoss.groundUnder(this.level(), x, this.getY(), z);
            Vec3 spot = new Vec3(x, ground + 1.0D, z);
            if (spot.y < this.getY() - 1.0D && this.clear(this.middle(), spot.add(0.0D, MIDDLE, 0.0D)))
            {
                this.perchTarget = null;
                this.perchOpen = null;
                this.takeOff();
                this.setFlight(Dest.GROUND, spot);
                return true;
            }
        }
        return false;
    }

    /** It takes off and flies away from {@code from}, to land some way off, or on a perch away from it if it finds one. */
    private void flyOffFrom(Vec3 from)
    {
        Vec3 away = this.position().subtract(from);
        away = away.lengthSqr() < 1.0E-4D ? new Vec3(1.0D, 0.0D, 0.0D) : new Vec3(away.x, 0.0D, away.z).normalize();
        double a = Math.atan2(away.z, away.x) + (this.random.nextDouble() - 0.5D);
        Vec3 spot = this.position().add(Math.cos(a) * TricksterTuning.WILD_FLEE_DISTANCE, 3.0D,
                Math.sin(a) * TricksterTuning.WILD_FLEE_DISTANCE);
        double ground = com.reg21meme.dross.boss.emberdactyl.EmberBoss.groundUnder(this.level(), spot.x, spot.y, spot.z);
        this.dropClaim();
        this.perchTarget = null;
        this.perchOpen = null;
        this.takeOff();
        this.setFlight(Dest.GROUND, new Vec3(spot.x, ground + 1.0D, spot.z));
        this.startSearch(this.carrying() ? CrowPerchSearch.Purpose.STASH : CrowPerchSearch.Purpose.SCARED, from, null);
    }

    /** Off the ground (or its perch), if it's standing: the spring and its first wingbeats. */
    private void takeOff()
    {
        if (!this.isNoGravity())
        {
            this.setNoGravity(true);
            this.setDeltaMovement(this.getDeltaMovement().add(0.0D, 0.3D, 0.0D));
            this.anim.play(TricksterAnims.CROW_TAKEOFF, BLEND);
            TricksterNoise.crow(this, "takeoff", 0.8F, 1.0F);
        }
    }

    /** It flies through {@code points}, its flight ending as {@code dest} says. */
    private void setFlight(Dest dest, Vec3... points)
    {
        this.route.clear();
        Collections.addAll(this.route, points);
        this.dest = dest;
        this.wild = Wild.FLYING;
        this.wildTicks = 0;
        this.progressBest = Double.MAX_VALUE;
        this.progressTicks = 0;
        this.hoverTicks = 0;
        this.landAnim = false;
        this.descending = false;
    }

    private void startSearch(CrowPerchSearch.Purpose purpose, @Nullable Vec3 avoid, @Nullable BlockPos current)
    {
        this.search = new CrowPerchSearch(purpose, this.position(), avoid, current);
    }

    /** Its look round is over: off to the best perch it can get to that no other crow has; else what it does then. */
    private void searchDone(CrowPerchSearch done)
    {
        if (this.wild == Wild.STEAL || this.wild == Wild.GRAB || this.wild == Wild.LANDING || this.wild == Wild.CIRCLE)
        {
            return; // (busy with something else now)
        }
        List<BlockPos> taken = new ArrayList<>();
        for (PlagueCrow other : this.level().getEntitiesOfClass(PlagueCrow.class,
                this.getBoundingBox().inflate(TricksterTuning.WILD_CROW_PERCH_RADIUS + TricksterTuning.WILD_CROW_PERCH_RISE),
                c -> c != this && c.perchTarget != null))
        {
            taken.add(other.perchTarget);
        }
        int tries = 0;
        for (CrowPerchSearch.Perch perch : done.best())
        {
            if (tries++ >= TricksterTuning.WILD_CROW_ROUTE_TRIES)
            {
                break;
            }
            if (taken.contains(perch.block()))
            {
                continue;
            }
            Vec3[] way = this.wayTo(perch);
            if (way != null)
            {
                this.perchTarget = perch.block();
                this.perchOpen = perch.open();
                this.landAt = perch.landing();
                this.takeOff();
                this.setFlight(Dest.PERCH, way);
                return;
            }
        }
        if (done.purpose == CrowPerchSearch.Purpose.STASH)
        {
            this.stashTries++;
            if (this.stashTries >= TricksterTuning.WILD_CROW_STASH_TRIES)
            {
                if (this.isNoGravity())
                {
                    this.landBelow(); // (it puts its loot down once it's down)
                }
                else
                {
                    this.stashHeld();
                }
            }
            else
            {
                this.wander();
            }
        }
        else if (done.purpose == CrowPerchSearch.Purpose.HANGOUT && this.wild == Wild.PERCHED)
        {
            this.sitTicks = this.sitTime() / 2; // (nowhere better: it sits on a while)
        }
        // (scared: on to the ground it's flying to)
    }

    /** Carrying, with no treetop found: it flies on some way and looks again there. */
    private void wander()
    {
        for (int i = 0; i < 4; i++)
        {
            double a = this.random.nextDouble() * Math.PI * 2.0D;
            Vec3 spot = this.position().add(Math.cos(a) * TricksterTuning.WILD_CROW_STASH_WANDER,
                    this.isNoGravity() ? 0.0D : TricksterTuning.WILD_CROW_STASH_CLIMB,
                    Math.sin(a) * TricksterTuning.WILD_CROW_STASH_WANDER);
            if (this.level().isLoaded(BlockPos.containing(spot)) && this.clear(this.middle(), spot.add(0.0D, MIDDLE, 0.0D)))
            {
                this.takeOff();
                this.setFlight(Dest.HOVER, spot);
                return;
            }
        }
        this.stashTries = TricksterTuning.WILD_CROW_STASH_TRIES; // (nowhere to go: it puts its loot down here)
        if (this.isNoGravity())
        {
            this.landBelow();
        }
        else
        {
            this.stashHeld();
        }
    }

    /**
     * Its way to {@code perch}: in from an edge's open side (else from over it), straight there if nothing's in the way,
     * else up over where it is first; null if it can't get there or doesn't fit on it.
     */
    @Nullable
    private Vec3[] wayTo(CrowPerchSearch.Perch perch)
    {
        Vec3 land = perch.landing();
        if (!this.fits(land))
        {
            return null;
        }
        Vec3 landMiddle = land.add(0.0D, MIDDLE, 0.0D);
        Vec3 from = this.middle();
        List<Vec3> approaches = new ArrayList<>(2);
        Direction open = perch.open();
        if (open != null)
        {
            approaches.add(land.add(open.getStepX() * TricksterTuning.WILD_CROW_APPROACH_OUT,
                    TricksterTuning.WILD_CROW_APPROACH_SIDE_UP, open.getStepZ() * TricksterTuning.WILD_CROW_APPROACH_OUT));
        }
        approaches.add(land.add(0.0D, TricksterTuning.WILD_CROW_APPROACH_UP, 0.0D));
        for (Vec3 approach : approaches)
        {
            Vec3 approachMiddle = approach.add(0.0D, MIDDLE, 0.0D);
            if (!this.fits(approach) || !this.clear(approachMiddle, landMiddle))
            {
                continue;
            }
            if (this.clear(from, approachMiddle))
            {
                return new Vec3[] {approach};
            }
            Vec3 high = new Vec3(this.getX(), Math.max(approach.y, this.getY()) + 1.0D, this.getZ());
            Vec3 highMiddle = high.add(0.0D, MIDDLE, 0.0D);
            if (this.fits(high) && this.clear(from, highMiddle) && this.clear(highMiddle, approachMiddle))
            {
                return new Vec3[] {high, approach};
            }
        }
        return null;
    }

    /** Its middle, where it is. */
    private Vec3 middle()
    {
        return this.position().add(0.0D, MIDDLE, 0.0D);
    }

    /** Room for its body with its feet at {@code feet}. */
    private boolean fits(Vec3 feet)
    {
        return this.level().noCollision(this, this.getBoundingBox().move(feet.subtract(this.position())).deflate(1.0E-3D));
    }

    /** Nothing solid (and no water or lava) on the straight line from {@code a} to {@code b}. */
    private boolean clear(Vec3 a, Vec3 b)
    {
        return this.level().clip(new ClipContext(a, b, ClipContext.Block.COLLIDER, ClipContext.Fluid.ANY, this)).getType()
                == HitResult.Type.MISS;
    }

    // ---------------------------------------------------------------- wild: circling over a hurt player
    // The user, November 29, 2026: "crows will fly near, in a 10 block radius, to a low player and glide above him for a
    // bit; don't make it so you can get 100 crows on you, just a small feature". It never attacks for this.

    /** A survival or adventure player, alive, at or under {@link TricksterTuning#WILD_CROW_LOW_HEALTH} of their health. */
    private static boolean low(Player player)
    {
        return player.isAlive() && !player.isCreative() && !player.isSpectator()
                && player.getHealth() <= player.getMaxHealth() * TricksterTuning.WILD_CROW_LOW_HEALTH;
    }

    /** True if it's gliding over {@code player} now. */
    public boolean circling(Player player)
    {
        return this.mode == Mode.WILD && this.wild == Wild.CIRCLE && player.getUUID().equals(this.circleTarget);
    }

    /**
     * A low player within {@link TricksterTuning#WILD_CROW_LOW_RANGE} blocks, with fewer than {@link
     * TricksterTuning#WILD_CROW_CIRCLE_CAP} crows over them already, and its own wait over: it flies over to circle them;
     * true if it went.
     */
    private boolean tryCircle()
    {
        if (this.level().getGameTime() < this.circleReadyAt)
        {
            return false;
        }
        Player player = this.level().getNearestPlayer(this.getX(), this.getY(), this.getZ(), TricksterTuning.WILD_CROW_LOW_RANGE,
                e -> e instanceof Player p && low(p));
        if (player == null || this.level().getEntitiesOfClass(PlagueCrow.class,
                player.getBoundingBox().inflate(TricksterTuning.WILD_CROW_CIRCLE_LEAVE),
                c -> c != this && c.circling(player)).size() >= TricksterTuning.WILD_CROW_CIRCLE_CAP)
        {
            return false;
        }
        this.circleTarget = player.getUUID();
        this.circleTicks = TricksterTuning.WILD_CROW_CIRCLE_MIN
                + this.random.nextInt(TricksterTuning.WILD_CROW_CIRCLE_MAX - TricksterTuning.WILD_CROW_CIRCLE_MIN + 1);
        this.circleAngle = Math.atan2(this.getZ() - player.getZ(), this.getX() - player.getX()); // (it joins on its own side)
        this.circleSpin = this.random.nextBoolean() ? 1 : -1;
        this.search = null;
        this.route.clear();
        this.perchTarget = null;
        this.perchOpen = null;
        this.takeOff();
        this.wild = Wild.CIRCLE;
        this.wildTicks = 0;
        return true;
    }

    /**
     * Gliding in slow circles a few blocks over its player (over the treetops there), facing along its circle; it leaves
     * when its time is up, or the player heals, goes far or dies (then it goes for their things), and goes back to its
     * perching.
     */
    private void circleTick()
    {
        if (!this.isNoGravity())
        {
            this.setNoGravity(true);
        }
        Player player = this.circleTarget == null ? null : this.level().getPlayerByUUID(this.circleTarget);
        boolean died = player != null && player.isDeadOrDying();
        if (player == null || died || --this.circleTicks <= 0 || !low(player)
                || player.distanceToSqr(this) > TricksterTuning.WILD_CROW_CIRCLE_LEAVE * TricksterTuning.WILD_CROW_CIRCLE_LEAVE)
        {
            this.circleTarget = null;
            this.circleReadyAt = this.level().getGameTime() + TricksterTuning.WILD_CROW_CIRCLE_COOLDOWN;
            if (died && this.tryLoot(true))
            {
                return; // (its things: the stealing takes over)
            }
            this.setFlight(Dest.HOVER); // back to its perching: it hovers while it looks round for one, else comes down
            this.startSearch(CrowPerchSearch.Purpose.HANGOUT, null, null);
            return;
        }
        double top = this.level().getHeight(Heightmap.Types.MOTION_BLOCKING, Mth.floor(player.getX()), Mth.floor(player.getZ()));
        double y = player.getY() + TricksterTuning.WILD_CROW_CIRCLE_HEIGHT;
        if (top + TricksterTuning.WILD_CROW_CIRCLE_CLEAR > y)
        {
            y = Math.min(top + TricksterTuning.WILD_CROW_CIRCLE_CLEAR, player.getY() + TricksterTuning.WILD_CROW_CIRCLE_MAX_UP);
        }
        y += TricksterTuning.WILD_CROW_CIRCLE_BOB * Math.sin(this.phaseOffset + this.wildTicks * 0.05D);
        double r = TricksterTuning.WILD_CROW_CIRCLE_RADIUS;
        Vec3 point = new Vec3(player.getX() + Math.cos(this.circleAngle) * r, y, player.getZ() + Math.sin(this.circleAngle) * r);
        double dist = point.distanceTo(this.position());
        if (dist < TricksterTuning.WILD_CROW_CIRCLE_JOIN)
        {
            this.circleAngle += this.circleSpin * TricksterTuning.WILD_CROW_CIRCLE_SPEED / r; // (on its circle: round it goes)
            this.flyTo(point, TricksterTuning.WILD_CROW_CIRCLE_SPEED);
        }
        else
        {
            this.flyTo(point, TricksterTuning.WILD_CROW_FLY_SPEED); // (on its way over to it)
        }
    }

    // ---------------------------------------------------------------- wild: stealing a dead player's things

    /** What it carries in its bill (a wild one's loot; empty: nothing). Works on both sides (the renderer draws it). */
    public ItemStack heldItem()
    {
        return this.entityData.get(DATA_HELD);
    }

    private boolean carrying()
    {
        return !this.heldItem().isEmpty();
    }

    private void setHeld(ItemStack stack)
    {
        this.entityData.set(DATA_HELD, stack);
    }

    /**
     * Every so often, on the ground or perched with nothing in its bill: has a player died near (PlagueCrowLoot)? Then it
     * claims the nearest of their things no other crow has and flies to it; true if it went.
     */
    private boolean tryLoot()
    {
        return this.tryLoot(false);
    }

    /** The same, {@code now}: not waiting for its next look (the player it circled over has just died). */
    private boolean tryLoot(boolean now)
    {
        if (this.carrying() || !now && this.tickCount % TricksterTuning.WILD_CROW_LOOT_CHECK != 0
                || this.level().getGameTime() < this.stealReadyAt || !(this.level() instanceof ServerLevel level))
        {
            return false;
        }
        PlagueCrowLoot.Spot spot = PlagueCrowLoot.nearest(level, this.position(), TricksterTuning.WILD_CROW_LOOT_RANGE);
        if (spot == null)
        {
            return false;
        }
        ItemEntity best = null;
        double bestD = Double.MAX_VALUE;
        for (ItemEntity item : level.getEntitiesOfClass(ItemEntity.class, spot.area(),
                i -> i.isAlive() && i.getTags().contains(PlagueCrowLoot.CORPSE_TAG) && !i.getItem().isEmpty()
                        && !i.isInWater() && !i.isInLava() && !spot.claimed(i.getUUID())))
        {
            double d = item.distanceToSqr(this);
            if (d < bestD)
            {
                best = item;
                bestD = d;
            }
        }
        if (best == null)
        {
            return false;
        }
        spot.claim(best.getUUID(), this.getUUID());
        this.stealTarget = best.getUUID();
        this.search = null;
        this.route.clear();
        this.perchTarget = null;
        this.perchOpen = null;
        this.takeOff();
        this.wild = Wild.STEAL;
        this.wildTicks = 0;
        this.progressBest = Double.MAX_VALUE;
        this.progressTicks = 0;
        return true;
    }

    @Nullable
    private ItemEntity stealItem()
    {
        return this.stealTarget != null && this.level() instanceof ServerLevel level
                && level.getEntity(this.stealTarget) instanceof ItemEntity item && item.isAlive() && !item.getItem().isEmpty()
                ? item : null;
    }

    /** Its claim on the item it went for is over: another crow may go for it. */
    private void dropClaim()
    {
        if (this.stealTarget != null)
        {
            PlagueCrowLoot.release(this.level(), this.stealTarget);
            this.stealTarget = null;
        }
    }

    /** Flying to the item: in high over it, then down to land just beside it. */
    private void stealTick()
    {
        if (!this.isNoGravity())
        {
            this.setNoGravity(true);
        }
        ItemEntity item = this.stealItem();
        if (item == null || this.wildTicks > TricksterTuning.WILD_CROW_STEAL_TICKS)
        {
            this.dropClaim(); // (someone picked it up, or it can't get there)
            this.landBelow();
            return;
        }
        Vec3 at = item.position();
        double ox = this.getX() - at.x;
        double oz = this.getZ() - at.z;
        double off = Math.sqrt(ox * ox + oz * oz);
        double side = TricksterTuning.WILD_CROW_GRAB_SIDE;
        Vec3 spot = off < 1.0E-3D ? at.add(0.0D, 0.0D, side) : at.add(ox / off * side, 0.0D, oz / off * side);
        double sx = spot.x - this.getX();
        double sz = spot.z - this.getZ();
        double toSpot = Math.sqrt(sx * sx + sz * sz);
        if (toSpot < side && this.getY() - at.y < TricksterTuning.WILD_CROW_STEAL_OVER && this.getY() > at.y - side)
        {
            this.setNoGravity(false); // down beside it
            this.anim.play(TricksterAnims.CROW_LAND, BLEND);
            this.wild = Wild.GRAB;
            this.wildTicks = 0;
            this.grabPecked = false;
            return;
        }
        boolean far = toSpot > TricksterTuning.WILD_CROW_STEAL_DROP_IN;
        Vec3 aim = spot.add(0.0D, far ? TricksterTuning.WILD_CROW_STEAL_OVER : 0.0D, 0.0D);
        if (this.stuck(aim.distanceTo(this.position())))
        {
            this.dropClaim();
            this.landBelow();
            return;
        }
        this.flyTo(aim, far && aim.y > this.getY() + 1.0D ? TricksterTuning.WILD_CROW_FLY_SPEED : TricksterTuning.WILD_CROW_GLIDE_SPEED);
    }

    /** Beside the item on the ground: a moment, then it pecks it up (taking it at the peck's hit) and flies off with it. */
    private void grabTick()
    {
        if (this.isNoGravity())
        {
            this.setNoGravity(false);
        }
        ItemEntity item = this.stealItem();
        if (item != null)
        {
            this.faceAlong(item.position().subtract(this.position()));
        }
        if (!this.grabPecked)
        {
            if (this.wildTicks >= TricksterTuning.WILD_CROW_GRAB_WAIT && this.onGround())
            {
                this.grabPecked = true;
                this.anim.play(TricksterAnims.CROW_PECK, BLEND);
            }
            else if (this.wildTicks > TricksterTuning.WILD_CROW_GRAB_TICKS)
            {
                this.dropClaim();
                this.wild = Wild.GROUND;
                this.wildTicks = 0;
            }
            return;
        }
        if (this.anim.at("hit") && item != null && item.distanceTo(this) <= TricksterTuning.WILD_CROW_GRAB_REACH)
        {
            this.setHeld(item.getItem().copy());
            item.discard();
            this.playSound(SoundEvents.ITEM_PICKUP, 0.4F, 1.4F);
            this.stashTries = 0;
        }
        if (this.anim.ended())
        {
            this.dropClaim();
            if (this.carrying())
            {
                // up off the ground with it, hovering while it looks round for a treetop to put it on
                this.takeOff();
                Vec3 up = this.position().add(0.0D, TricksterTuning.WILD_CROW_STASH_CLIMB, 0.0D);
                if (this.clear(this.middle(), up.add(0.0D, MIDDLE, 0.0D)))
                {
                    this.setFlight(Dest.HOVER, up);
                }
                else
                {
                    this.setFlight(Dest.HOVER);
                }
                this.startSearch(CrowPerchSearch.Purpose.STASH, null, null);
            }
            else
            {
                this.wild = Wild.GROUND;
                this.wildTicks = 0;
            }
        }
    }

    /**
     * Puts its loot down where it stands (on its perch: on the block's middle, a little in from the edge it looks over):
     * an item that never despawns and no crow steals again, so the player can climb up for it.
     */
    private void stashHeld()
    {
        ItemStack stack = this.heldItem();
        if (stack.isEmpty())
        {
            return;
        }
        this.setHeld(ItemStack.EMPTY);
        double x = this.getX();
        double y = this.getY() + 0.05D;
        double z = this.getZ();
        if (this.perchTarget != null && this.wild == Wild.PERCHED)
        {
            double in = this.perchOpen != null ? TricksterTuning.WILD_CROW_EDGE_OFFSET : 0.0D;
            x = this.perchTarget.getX() + 0.5D - (this.perchOpen != null ? this.perchOpen.getStepX() * in : 0.0D);
            y = this.perchTarget.getY() + 1.05D;
            z = this.perchTarget.getZ() + 0.5D - (this.perchOpen != null ? this.perchOpen.getStepZ() * in : 0.0D);
        }
        ItemEntity item = new ItemEntity(this.level(), x, y, z, stack, 0.0D, 0.0D, 0.0D);
        item.setUnlimitedLifetime();
        item.setDefaultPickUpDelay();
        item.addTag(PlagueCrowLoot.STASH_TAG);
        this.level().addFreshEntity(item);
        TricksterNoise.crow(this, "ambient", 0.7F, 1.0F);
        this.stashTries = 0;
        this.stealReadyAt = this.level().getGameTime() + TricksterTuning.WILD_CROW_STEAL_COOLDOWN;
    }

    /** Lets go of its loot where it is (hit, or dying): it falls, never despawns and no crow steals it again. */
    private void releaseHeld()
    {
        ItemStack stack = this.heldItem();
        if (stack.isEmpty())
        {
            return;
        }
        this.setHeld(ItemStack.EMPTY);
        ItemEntity item = this.spawnAtLocation(stack, (float) MIDDLE);
        if (item != null)
        {
            item.setUnlimitedLifetime();
            item.addTag(PlagueCrowLoot.STASH_TAG);
        }
    }

    /** A wild one's state starts over (hurt: it fights back from wherever it was). */
    private void resetWild()
    {
        this.dropClaim();
        this.route.clear();
        this.search = null;
        this.perchTarget = null;
        this.perchOpen = null;
        this.landAnim = false;
        this.circleTarget = null;
        this.wild = Wild.GROUND;
        this.wildTicks = 0;
    }

    /** Flying with nowhere to go yet (waiting on its look round for a perch): it flaps on the spot. */
    private boolean hovering()
    {
        return this.mode == Mode.WILD && this.wild == Wild.FLYING && this.route.isEmpty() && this.dest == Dest.HOVER;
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
        else if (v.y > 0.06D || speed > 0.38D || this.mode == Mode.FLEE || this.hovering())
        {
            this.anim.loop(TricksterAnims.CROW_FLY, BLEND);
        }
        else
        {
            this.anim.loop(TricksterAnims.CROW_GLIDE, BLEND);
        }
        if (this.tickCount % 12 == 0 && this.anim.is(TricksterAnims.CROW_FLY) && this.random.nextInt(3) == 0
                && this.mode != Mode.TORRENT && this.mode != Mode.LINE)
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
        if ((this.isShowcase() || this.mode == Mode.TORRENT || this.mode == Mode.LINE) && !bypass)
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
            this.releaseHeld(); // (hit, it lets go of its loot)
            this.resetWild();
            this.setTarget(by);
            this.setNoGravity(true);
            this.setMode(Mode.ATTACK);
        }
        return hurt;
    }

    /** Light doesn't matter to it: a monster normally only spawns where it's dark, but the Dross's crows come in any light
     *  (natural spawning asks this through {@code checkSpawnRules}; PlagueCrowSpawns has its rules). */
    @Override
    public float getWalkTargetValue(BlockPos pos, LevelReader level)
    {
        return 0.0F;
    }

    /** (A magma block never burns its feet: it lives in the Cinder Wastes too.) */
    @Override
    public boolean isInvulnerableTo(DamageSource source)
    {
        if (!source.is(DamageTypeTags.BYPASSES_INVULNERABILITY) && (source.is(DamageTypes.IN_WALL)
                || source.is(DamageTypes.CRAMMING) || source.is(DamageTypes.FALL) || source.is(DamageTypes.FLY_INTO_WALL)
                || source.is(DamageTypes.HOT_FLOOR)))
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

    /** Dying, it drops its loot (always, whatever the mob-loot rule says: it's a player's). */
    @Override
    protected void dropEquipment()
    {
        super.dropEquipment();
        this.releaseHeld();
    }

    /** Gone (dead, unloaded, removed): its claim on a dead player's item is over. */
    @Override
    public void remove(RemovalReason reason)
    {
        if (!this.level().isClientSide)
        {
            this.dropClaim();
        }
        super.remove(reason);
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
        return this.master == null && !this.isShowcase() && !this.isPersistenceRequired() && !this.carrying();
    }

    /** One carrying a player's things stays on Peaceful (they'd be lost with it). */
    @Override
    protected boolean shouldDespawnInPeaceful()
    {
        return super.shouldDespawnInPeaceful() && !this.carrying();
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
        if (this.carrying())
        {
            tag.put(TAG_HELD, this.heldItem().save(new CompoundTag()));
        }
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag)
    {
        super.readAdditionalSaveData(tag);
        this.setBlight(tag.getBoolean(TAG_BLIGHT));
        this.setHeld(tag.contains(TAG_HELD) ? ItemStack.of(tag.getCompound(TAG_HELD)) : ItemStack.EMPTY);
        this.setNoGravity(false); // (a wild one's flight isn't saved: it starts again on its feet)
        if (tag.getBoolean("Showcase"))
        {
            this.entityData.set(DATA_SHOWCASE, true);
            this.setNoAi(true);
            this.setSilent(true);
            this.setNoGravity(true);
        }
    }
}
