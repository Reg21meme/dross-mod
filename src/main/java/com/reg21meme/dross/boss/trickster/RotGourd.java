package com.reg21meme.dross.boss.trickster;

import com.reg21meme.dross.DrossColors;
import com.reg21meme.dross.boss.golem.BossProjectile;
import com.reg21meme.dross.boss.rage.Rage;
import com.reg21meme.dross.boss.ratking.PoisonCloud;
import com.reg21meme.dross.registry.ModEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.Vec3;
import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.core.animation.AnimatableManager;
import software.bernie.geckolib.util.GeckoLibUtil;

/**
 * The Lord of the Flock's rotten pumpkin ({@code dross:rot_gourd}; tools/trickster/BOSS_PLAN.md, move 3): a glowing
 * rotten gourd he pulls out of the dark inside his empty coat and lobs on a high arc, leading his target (its model
 * {@code trickmob/rot_gourd} comes with his). Where it lands it bursts: {@link TricksterTuning#GOURD_DAMAGE} to
 * everything within {@link TricksterTuning#GOURD_BURST_RADIUS}, and a poison cloud (the Rat King's {@link PoisonCloud})
 * {@link TricksterTuning#GOURD_CLOUD_RADIUS} blocks round for {@link TricksterTuning#GOURD_CLOUD_TICKS} ticks, Poison II.
 * It never hurts him or his, and never touches the blocks it hits.
 */
public class RotGourd extends BossProjectile implements GeoEntity
{
    private static final int CLOUD_DROP = 3;
    private static final double MIDDLE = 0.3D;

    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);

    public RotGourd(EntityType<? extends RotGourd> type, Level level)
    {
        super(type, level);
    }

    /** A gourd thrown by {@code owner} from {@code from} (aim it with {@link #aim}, then add it to the world). */
    public static RotGourd thrown(Level level, LivingEntity owner, Vec3 from)
    {
        RotGourd gourd = new RotGourd(ModEntities.ROT_GOURD.get(), level);
        gourd.setOwner(owner);
        gourd.setPos(from.x, from.y, from.z);
        return gourd;
    }

    @Override
    protected double gravity()
    {
        return TricksterTuning.GOURD_GRAVITY;
    }

    @Override
    protected void flyingEffects()
    {
        if (this.level().isClientSide && this.random.nextInt(2) == 0)
        {
            this.level().addParticle(new DustParticleOptions(DrossColors.vector(DrossColors.TRICKSTER_GOURD_TRAIL), 0.9F),
                    this.getX(), this.getY() + MIDDLE, this.getZ(), 0.0D, 0.0D, 0.0D);
        }
    }

    @Override
    protected boolean canHitEntity(Entity entity)
    {
        if (entity instanceof PoisonCloud || entity instanceof TricksterKin && !Rage.areEnemies(this.getOwner(), entity))
        {
            return false;
        }
        return super.canHitEntity(entity);
    }

    @Override
    protected void onHitEntity(EntityHitResult hit)
    {
        if (!this.level().isClientSide)
        {
            this.burst(hit.getEntity().position());
        }
    }

    @Override
    protected void onHitBlock(BlockHitResult hit)
    {
        if (!this.level().isClientSide)
        {
            Vec3 out = Vec3.atLowerCornerOf(hit.getDirection().getNormal()).scale(0.3D);
            this.burst(hit.getDirection() == Direction.UP ? hit.getLocation() : hit.getLocation().add(out));
        }
    }

    /** Bursts where it landed: the splash's damage, the cloud of poison on the ground, a rotten splat. */
    public void burst(Vec3 at)
    {
        if (this.level() instanceof ServerLevel level)
        {
            Entity owner = this.getOwner();
            double r = TricksterTuning.GOURD_BURST_RADIUS;
            AABB area = new AABB(at.x - r - 1.0D, at.y - 1.0D, at.z - r - 1.0D, at.x + r + 1.0D, at.y + 2.5D, at.z + r + 1.0D);
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, area, e -> this.splashes(owner, e)))
            {
                AABB box = e.getBoundingBox();
                double nx = Math.max(box.minX, Math.min(at.x, box.maxX)) - at.x;
                double nz = Math.max(box.minZ, Math.min(at.z, box.maxZ)) - at.z;
                if (nx * nx + nz * nz <= r * r)
                {
                    e.hurt(this.damageSources().mobProjectile(this, owner instanceof LivingEntity l ? l : null),
                            TricksterTuning.GOURD_DAMAGE * (owner instanceof Trickster boss ? boss.damageScale() : 1.0F));
                    e.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.POISON,
                            TricksterTuning.GOURD_HIT_POISON_TICKS, TricksterTuning.GOURD_HIT_POISON_AMPLIFIER), owner);
                }
            }
            Vec3 ground = settle(level, at);
            level.addFreshEntity(PoisonCloud.at(level, ground, owner instanceof LivingEntity living ? living : null,
                    TricksterTuning.GOURD_CLOUD_RADIUS, TricksterTuning.GOURD_CLOUD_TICKS, TricksterTuning.GOURD_CLOUD_AMPLIFIER));
            level.sendParticles(new DustParticleOptions(DrossColors.vector(DrossColors.TRICKSTER_GOURD_SPLAT), 1.6F),
                    at.x, at.y + MIDDLE, at.z, 30, 0.9D, 0.35D, 0.9D, 0.0D);
            level.sendParticles(new DustParticleOptions(DrossColors.vector(DrossColors.TRICKSTER_GOURD_TRAIL), 1.2F),
                    at.x, at.y + MIDDLE, at.z, 18, 0.6D, 0.5D, 0.6D, 0.0D);
            TricksterNoise.boss(this, "gourd_burst", 1.5F, 0.9F + this.random.nextFloat() * 0.2F);
        }
        this.discard();
    }

    private boolean splashes(Entity owner, LivingEntity e)
    {
        if (!e.isAlive() || e.isSpectator())
        {
            return false;
        }
        if (e instanceof TricksterKin)
        {
            return Rage.areEnemies(owner, e);
        }
        if (e instanceof net.minecraft.world.entity.player.Player player)
        {
            return !player.isCreative() && !Rage.areTeammates(owner, player);
        }
        return !Rage.areTeammates(owner, e);
    }

    private static Vec3 settle(ServerLevel level, Vec3 at)
    {
        BlockPos.MutableBlockPos pos = BlockPos.containing(at.x, at.y + 0.01D, at.z).mutable();
        for (int i = 0; i <= CLOUD_DROP; i++)
        {
            var shape = level.getBlockState(pos).getCollisionShape(level, pos);
            if (!shape.isEmpty())
            {
                double top = pos.getY() + shape.max(Direction.Axis.Y);
                return new Vec3(at.x, Math.min(Math.max(top, at.y - CLOUD_DROP), at.y + 1.0D), at.z);
            }
            pos.move(Direction.DOWN);
        }
        return at;
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers)
    {
        // (it tumbles as it flies: the renderer turns it)
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache()
    {
        return this.cache;
    }
}
