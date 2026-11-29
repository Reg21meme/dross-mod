package com.reg21meme.dross.boss.trickster;

import com.reg21meme.dross.boss.rage.Rage;
import com.reg21meme.dross.registry.ModEntities;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import javax.annotation.Nullable;
import java.util.UUID;

/**
 * One of the Lord of the Flock's clones in his Field of Scarecrows ({@code dross:trickster_clone}; tools/trickster/
 * BOSS_PLAN.md, move 4): his own model, rising out of the ground with him in a ring round his target, 2-3 of his crows
 * landing on it (the tell: he has none). Some attack (glide and swipe, 2.5 hearts a rake), the others stand still in the
 * scarecrow's rest pose, like him. Any one hit pops it (it crumples and bursts into straw, its crows flying off); they
 * all pop when he's hit, when he's gone or after the field's time. Never saved (a field doesn't outlive its land).
 */
public class TricksterClone extends TricksterBody
{
    @Nullable
    private UUID master;
    private boolean attacker;
    private boolean popping;
    private int life;
    private int swipeReadyAt;

    public TricksterClone(EntityType<? extends TricksterClone> type, Level level)
    {
        super(type, level);
    }

    public static AttributeSupplier.Builder createAttributes()
    {
        return Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, TricksterTuning.CLONE_HEALTH)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0D)
                .add(Attributes.MOVEMENT_SPEED, TricksterTuning.CLONE_SPEED)
                .add(Attributes.FOLLOW_RANGE, TricksterTuning.FOLLOW_RANGE)
                .add(Attributes.ATTACK_DAMAGE, TricksterTuning.CLONE_DAMAGE);
    }

    /** A clone of {@code master} rising out of the ground at {@code at} (his position over it), facing {@code yaw}. */
    @Nullable
    public static TricksterClone spawn(ServerLevel level, Trickster master, Vec3 at, float yaw, boolean attacker)
    {
        TricksterClone clone = ModEntities.TRICKSTER_CLONE.get().create(level);
        if (clone == null)
        {
            return null;
        }
        clone.master = master.getUUID();
        clone.attacker = attacker;
        clone.moveTo(at.x, at.y, at.z, yaw, 0.0F);
        clone.setFacing(yaw);
        clone.setTarget(master.getTarget());
        clone.anim.play(TricksterAnims.RISE, 0); // (out of the ground at once: no blend from standing)
        Rage.recruit(clone, master);
        level.addFreshEntity(clone);
        return clone;
    }

    public boolean belongsTo(Trickster boss)
    {
        return boss.getUUID().equals(this.master);
    }

    public boolean isAttacker()
    {
        return this.attacker;
    }

    public boolean isPopping()
    {
        return this.popping;
    }

    @Nullable
    private Trickster master()
    {
        return this.master != null && this.level() instanceof ServerLevel level
                && level.getEntity(this.master) instanceof Trickster boss ? boss : null;
    }

    @Override
    protected void customServerAiStep()
    {
        super.customServerAiStep();
        this.life++;
        if (this.popping)
        {
            this.holdStill();
            return;
        }
        Trickster boss = this.master();
        if (boss == null || !boss.isAlive() || this.life > TricksterTuning.FIELD_TICKS + 60)
        {
            this.pop();
            return;
        }
        if (this.anim.is(TricksterAnims.RISE) && !this.anim.ended())
        {
            this.floating = false;
            this.holdStill();
            return;
        }
        this.floating = true;
        LivingEntity target = boss.getTarget();
        this.setTarget(target);
        if (!this.attacker || target == null || !target.isAlive())
        {
            this.holdStill();
            this.anim.loop(TricksterAnims.REST, LOOP_BLEND);
            return;
        }
        double dx = target.getX() - this.getX();
        double dz = target.getZ() - this.getZ();
        double dist = Math.sqrt(dx * dx + dz * dz);
        boolean swiping = this.anim.is(TricksterAnims.SWIPE) && !this.anim.ended();
        if (swiping)
        {
            int first = this.anim.blend() + TricksterAnims.SWIPE.cueTick("hit1");
            if (this.anim.playing() < first - 1 && dist > TricksterTuning.SWIPE_LUNGE_TO)
            {
                this.steerToward(target.position(), TricksterTuning.SWIPE_LUNGE_SPEED, TricksterTuning.SWIPE_LUNGE_TO);
            }
            else
            {
                this.holdStill();
            }
            if (this.anim.playing() < first - TricksterTuning.SWIPE_COMMIT)
            {
                this.faceToward(target.position());
            }
            return;
        }
        this.steerToward(target.position(), TricksterTuning.CLONE_SPEED, TricksterTuning.CHASE_STOP);
        this.faceToward(target.position());
        if (dist <= TricksterTuning.CLONE_SWIPE_RANGE && this.tickCount >= this.swipeReadyAt)
        {
            this.swipeReadyAt = this.tickCount + TricksterTuning.CLONE_SWIPE_COOLDOWN;
            this.anim.play(TricksterAnims.SWIPE, MOVE_BLEND);
            return;
        }
        this.showGait(TricksterAnims.IDLE, false);
    }

    @Override
    protected void animationTick(TricksterAnims.Anim playing)
    {
        if (playing.name().equals("swipe") && !this.popping)
        {
            for (String hit : new String[] {"hit1", "hit2"})
            {
                if (this.anim.at(hit))
                {
                    TricksterNoise.boss(this, "swipe", 1.1F, 1.05F);
                    this.rake(TricksterTuning.CLONE_DAMAGE, TricksterTuning.SWIPE_REACH, TricksterTuning.SWIPE_ARC,
                            TricksterTuning.SWIPE_KNOCKBACK * 0.7D, TricksterTuning.SWIPE_LIFT);
                }
            }
        }
        else if (playing.name().equals("pop") && this.popping && (this.anim.at("pop") || this.anim.ended()))
        {
            this.burst();
        }
    }

    /** It crumples inward and bursts (its entity goes at the animation's {@code pop} moment). */
    public void pop()
    {
        if (this.popping || this.isRemoved())
        {
            return;
        }
        this.popping = true;
        this.holdStill();
        this.anim.play(TricksterAnims.POP, MOVE_BLEND);
    }

    private void burst()
    {
        TricksterNoise.boss(this, "clone_pop", 1.4F, 0.9F + this.random.nextFloat() * 0.2F);
        Trickster boss = this.master();
        if (boss != null)
        {
            boss.straw(this.position().subtract(0.0D, TricksterTuning.HOVER - 1.5D, 0.0D), 36);
            boss.releaseCrows(this);
        }
        this.discard();
    }

    /** Any one hit pops it (no damage: it's straw). {@code /kill} removes it. */
    @Override
    public boolean hurt(DamageSource source, float amount)
    {
        if (this.level().isClientSide)
        {
            return false;
        }
        if (source.is(DamageTypeTags.BYPASSES_INVULNERABILITY))
        {
            return super.hurt(source, amount);
        }
        if (this.popping || this.isInvulnerableTo(source) || this.anim.is(TricksterAnims.RISE) && !this.anim.ended())
        {
            return false;
        }
        this.pop();
        return true;
    }

    @Override
    @Nullable
    protected SoundEvent getAmbientSound()
    {
        return null;
    }

    @Override
    @Nullable
    protected SoundEvent getHurtSound(DamageSource source)
    {
        return null;
    }

    @Override
    public boolean shouldBeSaved()
    {
        return false;
    }

    @Override
    public boolean removeWhenFarAway(double distanceToClosestPlayer)
    {
        return false;
    }
}
