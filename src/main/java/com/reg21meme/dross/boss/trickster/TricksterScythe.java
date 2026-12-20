package com.reg21meme.dross.boss.trickster;

import net.minecraft.network.syncher.SynchedEntityData;
import com.reg21meme.dross.DrossColors;
import com.reg21meme.dross.registry.ModEntities;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.animation.AnimatableManager;
import software.bernie.geckolib.util.GeckoLibUtil;

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;

/**
 * The Lord of the Flock's thrown scythe ({@code dross:trickster_scythe}; tools/trickster/BOSS_PLAN.md, move 1, the
 * boomerang): it flies out from where his throw let go of it ({@link TricksterAnims#SCYTHE_THROW_AT}) at
 * {@link TricksterTuning#SCYTHE_OUT_SPEED} to just past where his target will be, then back at
 * {@link TricksterTuning#SCYTHE_BACK_SPEED}, homing on the spot where his scythe floats beside him
 * ({@link TricksterAnims#SCYTHE_FLOAT_AT}). Blocks don't stop it but a solid wall turns it back early; it goes through
 * creatures, hurting each once each way ({@link TricksterTuning#SCYTHE_DAMAGE} times his stage's scale, a small
 * knockback, Poison I) but never his clones, crows or team. After {@link TricksterTuning#SCYTHE_MAX_TICKS} ticks out it
 * comes back whatever. It spins on screens (drawn with the scythe's own model, {@code trickmob/trickster_scythe}); while it
 * is out his own scythe is hidden ({@link TricksterBody#isScytheOut}).
 */
public class TricksterScythe extends Projectile implements GeoEntity
{
    /** Gives up after this long however it's going (it never stays in the world for good). */
    private static final int HARD_LIMIT = 260;

    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    private Vec3 goal = Vec3.ZERO;
    private boolean back;
    private int flown;
    private final Set<UUID> hitOut = new HashSet<>();
    private final Set<UUID> hitBack = new HashSet<>();

    public TricksterScythe(EntityType<? extends TricksterScythe> type, Level level)
    {
        super(type, level);
        this.noPhysics = true;
        this.setNoGravity(true);
    }

    /** One thrown by {@code boss} from {@code from} towards {@code goal} (the farthest point it flies to). */
    public static TricksterScythe thrown(ServerLevel level, Trickster boss, Vec3 from, Vec3 goal)
    {
        TricksterScythe scythe = new TricksterScythe(ModEntities.TRICKSTER_SCYTHE.get(), level);
        scythe.setOwner(boss);
        scythe.setPos(from.x, from.y, from.z);
        scythe.goal = goal;
        return scythe;
    }

    public boolean isComingBack()
    {
        return this.back;
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder)
    {
    }

    @Override
    public void tick()
    {
        super.tick();
        if (this.level().isClientSide)
        {
            return;
        }
        ServerLevel level = (ServerLevel) this.level();
        Entity owner = this.getOwner();
        if (!(owner instanceof Trickster boss) || !boss.isAlive() || boss.level() != level || this.flown > HARD_LIMIT)
        {
            this.discard();
            return;
        }
        this.flown++;
        Vec3 from = this.position();
        Vec3 home = this.homePoint(boss);
        Vec3 aim = this.back ? home : this.goal;
        if (!this.back && this.flown > TricksterTuning.SCYTHE_MAX_TICKS)
        {
            this.turnBack();
            aim = home;
        }
        double speed = this.back ? TricksterTuning.SCYTHE_BACK_SPEED : TricksterTuning.SCYTHE_OUT_SPEED;
        Vec3 d = aim.subtract(from);
        double dist = d.length();
        Vec3 step = dist < 1.0E-4D ? Vec3.ZERO : d.scale(Math.min(speed, dist) / dist);
        Vec3 to = from.add(step);
        if (!this.back)
        {
            // a solid wall turns it back (it stops just short of it)
            var clip = level.clip(new ClipContext(from, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
            if (clip.getType() != HitResult.Type.MISS)
            {
                to = clip.getLocation().subtract(step.normalize().scale(0.2D));
                this.turnBack();
            }
            else if (dist <= speed + 1.0E-3D)
            {
                this.turnBack();
            }
        }
        this.setPos(to.x, to.y, to.z);
        this.setDeltaMovement(step);
        this.hurtAlong(boss, from, to);
        if (this.flown % 2 == 0)
        {
            level.sendParticles(new DustParticleOptions(DrossColors.vector(DrossColors.TRICKSTER_SCYTHE_TRAIL), 1.1F),
                    this.getX(), this.getY(), this.getZ(), 2, 0.25D, 0.1D, 0.25D, 0.0D);
        }
        if (this.back && home.distanceTo(this.position()) <= TricksterTuning.SCYTHE_HOME_REACH)
        {
            boss.scytheBack(this);
            this.discard();
        }
    }

    private void turnBack()
    {
        if (!this.back)
        {
            this.back = true;
        }
    }

    /** Where it comes back to: the spot his scythe floats at beside him now. */
    private Vec3 homePoint(Trickster boss)
    {
        float[] p = TricksterAnims.SCYTHE_FLOAT_AT;
        return boss.modelPoint(p[0], p[1], p[2]);
    }

    /** Hurts everything along this step it hasn't hurt on this way yet. */
    private void hurtAlong(Trickster boss, Vec3 from, Vec3 to)
    {
        double r = TricksterTuning.SCYTHE_HIT_RADIUS;
        AABB area = new AABB(from, to).inflate(r, 0.6D, r);
        Set<UUID> hit = this.back ? this.hitBack : this.hitOut;
        for (LivingEntity e : this.level().getEntitiesOfClass(LivingEntity.class, area, boss::canHit))
        {
            if (hit.contains(e.getUUID()) || e == boss)
            {
                continue;
            }
            AABB box = e.getBoundingBox().inflate(r - 0.4D, 0.3D, r - 0.4D);
            if (!box.contains(to) && !box.clip(from, to).isPresent())
            {
                continue;
            }
            hit.add(e.getUUID());
            if (e.hurt(this.damageSources().mobAttack(boss), TricksterTuning.SCYTHE_DAMAGE * boss.damageScale()))
            {
                Vec3 away = e.position().subtract(to);
                Vec3 flat = new Vec3(away.x, 0.0D, away.z);
                if (flat.lengthSqr() > 1.0E-4D)
                {
                    double resist = 1.0D - e.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.KNOCKBACK_RESISTANCE);
                    Vec3 push = flat.normalize().scale(TricksterTuning.SCYTHE_KNOCKBACK * Math.max(0.0D, resist));
                    e.setDeltaMovement(e.getDeltaMovement().add(push.x, 0.15D * Math.max(0.0D, resist), push.z));
                    e.hurtMarked = true;
                }
                e.addEffect(new MobEffectInstance(MobEffects.POISON, TricksterTuning.SCYTHE_POISON_TICKS,
                        TricksterTuning.SCYTHE_POISON_AMPLIFIER));
                TricksterNoise.boss(this, "scythe_hit", 1.2F, 0.9F + this.random.nextFloat() * 0.2F);
            }
        }
    }

    /** Once it's gone (home, or removed any other way) his own scythe shows again. */
    @Override
    public void remove(RemovalReason reason)
    {
        if (!this.level().isClientSide && this.getOwner() instanceof Trickster boss)
        {
            boss.scytheGone(this);
        }
        super.remove(reason);
    }

    @Override
    protected boolean canHitEntity(Entity entity)
    {
        return false;
    }

    @Override
    public boolean isPickable()
    {
        return false;
    }

    @Override
    public boolean shouldBeSaved()
    {
        return false;
    }

    @Override
    public boolean shouldRenderAtSqrDistance(double distance)
    {
        return distance < 128.0D * 128.0D;
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers)
    {
        // (it spins as it flies: the renderer turns it)
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache()
    {
        return this.cache;
    }
}
