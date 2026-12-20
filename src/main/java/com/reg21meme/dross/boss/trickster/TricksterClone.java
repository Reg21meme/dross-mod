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
 * One of the Lord of the Flock's clones ({@code dross:trickster_clone}; tools/trickster/BOSS_PLAN.md, moves 4, 6 and
 * 11): his own model, but never with a crow on it (only he has crows: the tell). Three kinds:
 * <ul>
 *   <li>in his Field of Scarecrows, rising out of the ground with him in a ring round his target, standing still in the
 *       scarecrow's rest pose, like him (with {@link TricksterTuning#CLONES_ATTACK} some attack: glide and swipe, 2.5
 *       hearts a rake; off since the user's "sometimes the clones attack me, fix that", December 17, 2026);</li>
 *   <li>on his Scarecrow Posts: hanging on a post ({@code posted}, its head following the nearest player), never
 *       attacking; hit, it pops and leaves a small cloud of spores; when the move runs out they pop (with
 *       CLONES_ATTACK they spring off their posts and fight a few seconds, {@link #unpost});</li>
 *   <li>the Last Laugh's copies: bursting out of him partway through his manic laugh and carrying on the same laugh in
 *       time with it, then standing (with CLONES_ATTACK, gliding and swiping);</li>
 *   <li>in stage 3, stalking his corn with him ({@link TricksterTuning#STALK_CLONES}): following his circle round his
 *       target spread out from him, no scythe, shedding corn and rustling like him; they burst up out of the corn when
 *       he does, and pop.</li>
 * </ul>
 * Any one hit pops it (it crumples and bursts into straw) and leaves a cloud of poison where it stood; they all pop
 * (no poison) when he's hit, when he's gone or after their time.
 * Never saved (a field doesn't outlive its land).
 */
public class TricksterClone extends TricksterBody
{
    @Nullable
    private UUID master;
    private boolean attacker;
    /** Rising to hang on a post, or hanging on it. */
    private boolean posting;
    private boolean popping;
    private int life;
    private int swipeReadyAt;
    /** It pops by itself after this many ticks. */
    private int lifeLimit = TricksterTuning.FIELD_TICKS + 60;
    /** A posted one that's hit leaves a small poison cloud as it pops. */
    private boolean cloudOnPop;
    /** Stalking his corn with him: how far round his circle from him (radians), and bursting up out of it now. */
    private boolean stalker;
    private double stalkOffset;
    private boolean burstingOut;
    /** Its poison floor when the Field of Scarecrows goes bad (popPoison; 0: an ordinary pop). */
    private float poisonRadius;
    private int poisonTicks;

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
        TricksterClone clone = make(level, master, at, yaw, attacker);
        if (clone != null)
        {
            clone.anim.play(TricksterAnims.RISE, 0); // (out of the ground at once: no blend from standing)
            level.addFreshEntity(clone);
        }
        return clone;
    }

    /** A clone rising out of the ground to hang on a post (the Posts move). */
    @Nullable
    public static TricksterClone spawnPosted(ServerLevel level, Trickster master, Vec3 at, float yaw)
    {
        TricksterClone clone = make(level, master, at, yaw, false);
        if (clone != null)
        {
            clone.posting = true;
            clone.anim.play(TricksterAnims.RISE, 0);
            level.addFreshEntity(clone);
        }
        return clone;
    }

    /** A clone stalking his corn with him, {@code offset} radians round his circle from him (in the corn already). */
    @Nullable
    public static TricksterClone spawnStalker(ServerLevel level, Trickster master, Vec3 at, float yaw, double offset)
    {
        TricksterClone clone = make(level, master, at, yaw, false);
        if (clone != null)
        {
            clone.stalker = true;
            clone.stalkOffset = offset;
            clone.setScytheStowed(true);
            clone.anim.play(TricksterAnims.STALK, 0);
            level.addFreshEntity(clone);
        }
        return clone;
    }

    /** True while it stalks his corn with him (stage 3). */
    public boolean isStalker()
    {
        return this.stalker;
    }

    /**
     * A copy bursting out of him in the Last Laugh: it carries on his laugh from {@code elapsed} ticks in (in time with
     * his one sound), then attacks; it bursts by itself after {@code life} ticks.
     */
    @Nullable
    public static TricksterClone spawnCopy(ServerLevel level, Trickster master, Vec3 at, float yaw,
                                           TricksterAnims.Anim laugh, int elapsed, int life)
    {
        TricksterClone clone = make(level, master, at, yaw, TricksterTuning.CLONES_ATTACK);
        if (clone != null)
        {
            clone.lifeLimit = life;
            clone.anim.playFrom(laugh, elapsed);
            level.addFreshEntity(clone);
        }
        return clone;
    }

    @Nullable
    private static TricksterClone make(ServerLevel level, Trickster master, Vec3 at, float yaw, boolean attacker)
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
        clone.setEvil(master.isEvil());      // (his stage 3's blood red, from the start)
        Rage.recruit(clone, master);
        return clone;
    }

    /** True while it's rising to hang on a post or hanging there. */
    public boolean isPostedKind()
    {
        return this.posting;
    }

    /**
     * The Posts move ran out (or he sprang off his): this one tears free of its post and fights for
     * {@code fightTicks}, then pops.
     */
    public void unpost(int fightTicks)
    {
        if (this.popping)
        {
            return;
        }
        this.posting = false;
        this.setPosted(false);
        this.attacker = true;
        this.lifeLimit = this.life + fightTicks;
        this.anim.play(TricksterAnims.SPRING, MOVE_BLEND);
    }

    /** Pops it as if a blow had hit it: it leaves a cloud of poison where it stood, any clone (round 4, December 18,
     *  2026, the user: "the clones when they pop ... it should be the rat thing, his ability to spawn in poison ... on the
     *  ground where you hit the fake clone"; until then only a posted one did). */
    public void popHit()
    {
        this.cloudOnPop = true;
        this.pop();
    }

    /** Explodes it into a poison floor (the Field of Scarecrows gone bad: Trickster.poisonField). */
    public void popPoison()
    {
        if (this.popping)
        {
            return;
        }
        this.cloudOnPop = true;
        this.poisonRadius = TricksterTuning.FIELD_POISON_RADIUS;
        this.poisonTicks = TricksterTuning.FIELD_POISON_CLOUD_TICKS;
        TricksterNoise.boss(this, "gourd_burst", 1.2F, 0.9F + this.random.nextFloat() * 0.2F);
        this.pop();
    }

    /** Pops it and leaves a cloud of spores where it stood (the Last Laugh's copies bursting unfound). */
    public void popWithCloud()
    {
        this.cloudOnPop = true;
        this.pop();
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
        if (boss == null || !boss.isAlive() || this.life > this.lifeLimit)
        {
            this.pop();
            return;
        }
        if (this.stalker)
        {
            this.stalkerTick(boss);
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
        if (this.posting)
        {
            // hanging on its post: still, its head left to the screens' turn (they follow the nearest player)
            this.holdStill();
            this.setPosted(true);
            this.anim.loop(TricksterAnims.POSTED, LOOP_BLEND);
            return;
        }
        TricksterAnims.Anim playing = this.anim.current();
        if ((playing.name().startsWith("laugh") || playing.name().equals("spring")) && !this.anim.ended())
        {
            // (a copy still laughing in time with his one laugh, or one just sprung off its post)
            this.holdStill();
            if (target != null)
            {
                this.faceToward(target.position());
            }
            return;
        }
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

    /** The Last Laugh's copies (the only ones that attack) poison what their rakes hit. */
    @Override
    protected void rakeLanded(LivingEntity hit)
    {
        if (this.attacker)
        {
            hit.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.POISON,
                    TricksterTuning.LAST_LAUGH_HIT_POISON_TICKS, TricksterTuning.LAST_LAUGH_HIT_POISON_AMPLIFIER), this);
        }
    }

    /** Stalking with him: round his circle while he glides, up out of the corn when he bursts out, then it pops. */
    private void stalkerTick(Trickster boss)
    {
        this.floating = true;
        if (this.burstingOut)
        {
            this.holdStill();
            if (this.anim.at("out"))
            {
                boss.burstPuff(this);
            }
            if (this.anim.ended())
            {
                this.pop();
            }
            return;
        }
        Vec3 spot = boss.stalkSpot(this.stalkOffset);
        if (spot != null)
        {
            this.setScytheStowed(true);
            this.accel = 0.35D;
            this.steerToward(spot, boss.stalkSpeed(), 0.3D);
            this.faceAlongMotion();
            this.anim.loop(TricksterAnims.STALK, MOVE_BLEND);
            boss.shedCorn(this);
            return;
        }
        if (boss.stalkBursting())
        {
            this.burstingOut = true;
            this.setScytheStowed(false);
            this.holdStill();
            this.anim.play(TricksterAnims.STALK_OUT, MOVE_BLEND);
            TricksterNoise.boss(this, "corn_rustle", 1.4F, 1.05F);
            return;
        }
        this.pop();                                        // (his stalk is over: it goes)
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
            if (this.cloudOnPop && this.level() instanceof ServerLevel level)
            {
                boolean posted = this.isPosted() || this.posting;
                boss.sporeCloud(level, this.position().subtract(0.0D, TricksterTuning.HOVER, 0.0D),
                        this.poisonRadius > 0.0F ? this.poisonRadius
                                : posted ? TricksterTuning.POST_POP_CLOUD_RADIUS : TricksterTuning.LAST_LAUGH_CLOUD_RADIUS,
                        this.poisonRadius > 0.0F ? this.poisonTicks
                                : posted ? TricksterTuning.POST_POP_CLOUD_TICKS : TricksterTuning.LAST_LAUGH_CLOUD_TICKS,
                        this.poisonRadius > 0.0F || posted ? 0 : TricksterTuning.LAST_LAUGH_CLOUD_AMPLIFIER);
            }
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
        Trickster boss = this.master();
        if (boss != null && boss.wrongOneHit(this))
        {
            return true;                                   // (the wrong one in his Field: its own poison cloud)
        }
        this.popHit();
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
