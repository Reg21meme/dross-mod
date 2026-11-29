package com.reg21meme.dross.boss.trickster;

import net.minecraft.world.entity.Entity;
import software.bernie.geckolib.core.animatable.GeoAnimatable;
import software.bernie.geckolib.core.animatable.model.CoreGeoBone;
import software.bernie.geckolib.core.animatable.model.CoreGeoModel;
import software.bernie.geckolib.core.animation.Animation;
import software.bernie.geckolib.core.animation.AnimationController;
import software.bernie.geckolib.core.animation.AnimationState;
import software.bernie.geckolib.core.object.PlayState;
import software.bernie.geckolib.core.state.BoneSnapshot;

import java.util.Map;

/**
 * The GeckoLib controller of the Lord of the Flock, his clones and his crows: it keeps time with the world, not with
 * whichever frames happen to draw them (copied from the Huntsman's, boss/huntsman/HuntController). A playing
 * animation's moment comes from the world's game time every frame: it starts on its anchor (the tick the server
 * started it plus the blend, {@link AnimSync#anchor}) and a loop goes round on whole lengths from it at its pace, so
 * the moments the server acts on (a rake landing, a crow leaving its perch) are the moments every screen shows, and a
 * loop sped up or slowed to his real speed carries on from where it was (no stutter). Blends work as GeckoLib's own,
 * each animation blending in over its own synced length.
 */
public final class TricksterController<T extends Entity & GeoAnimatable & TricksterController.Animated>
        extends AnimationController<T>
{
    /** Something animated by an {@link AnimSync}. */
    public interface Animated
    {
        AnimSync animSync();
    }

    private double now = Double.NaN;

    public TricksterController(T animatable, String name)
    {
        super(animatable, name, 0, TricksterController::animate);
    }

    /** Picks what the server says plays (a new start counted by {@link AnimSync#count} starts it again). */
    private static <E extends Entity & GeoAnimatable & Animated> PlayState animate(AnimationState<E> state)
    {
        AnimSync sync = state.getAnimatable().animSync();
        AnimationController<E> controller = state.getController();
        int count = sync.count();
        if (count != sync.seenCount)
        {
            sync.seenCount = count;
            controller.forceAnimationReset();
        }
        controller.transitionLength(sync.blend());
        return state.setAndContinue(sync.raw(sync.current()));
    }

    @Override
    public void process(CoreGeoModel<T> model, AnimationState<T> state, Map<String, CoreGeoBone> bones,
                        Map<String, BoneSnapshot> snapshots, double seekTime, boolean crashWhenCantFindBone)
    {
        this.now = this.animatable.level().getGameTime() + state.getPartialTick();
        super.process(model, state, bones, snapshots, seekTime, crashWhenCantFindBone);
    }

    @Override
    protected double adjustTick(double tick)
    {
        double now = this.now;
        if (Double.isNaN(now))
        {
            return super.adjustTick(tick);
        }
        boolean reset = this.shouldResetTick;
        this.shouldResetTick = false;
        AnimSync sync = this.animatable.animSync();
        if (this.animationState == State.TRANSITIONING || this.currentAnimation == null)
        {
            // a blend into the next animation: it starts now and takes the blend's own time, as GeckoLib's does
            if (reset)
            {
                if (this.animationState != State.STOPPED)
                {
                    this.tickOffset = now;
                }
                return 0.0D;
            }
            return Math.max(now - this.tickOffset, 0.0D);
        }
        double speed = Math.max(1.0E-3D, sync.pace());
        double length = this.currentAnimation.animation().length();
        String playing = this.currentAnimation.animation().name();
        if (length <= 0.0D || !playing.endsWith("." + sync.current().name()))
        {
            if (reset)
            {
                this.tickOffset = now;
                return 0.0D;
            }
            return speed * Math.max(now - this.tickOffset, 0.0D);
        }
        // the animation itself: its moment by the world's clock
        double time = Math.max((now - sync.anchor()) * speed, 0.0D);
        if (this.currentAnimation.loopType() == Animation.LoopType.LOOP)
        {
            time %= length;
        }
        this.tickOffset = now - time / speed;
        return time;
    }
}
