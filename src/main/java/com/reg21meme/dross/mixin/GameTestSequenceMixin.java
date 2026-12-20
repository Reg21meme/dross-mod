package com.reg21meme.dross.mixin;

import net.minecraft.gametest.framework.GameTestInfo;
import net.minecraft.gametest.framework.GameTestSequence;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Tests only (the port to 1.21.1, PORT_PLAN.md 1e): Minecraft 1.21's {@code thenExecute} records a failed step's
 * {@code GameTestAssertException} and goes on to the next step (1.20 stopped there), so a test whose setup failed ran
 * its later steps on what was never set up, and their NullPointerException stopped the whole test server. Once its
 * test has failed, a sequence runs no more steps. Never reached in normal play (only the GameTest server runs tests).
 */
@Mixin(value = GameTestSequence.class, remap = false)
public abstract class GameTestSequenceMixin
{
    @Shadow
    @Final
    GameTestInfo parent;

    @Inject(method = "tick(J)V", at = @At("HEAD"), cancellable = true)
    private void dross$stopOnceFailed(long tick, CallbackInfo ci)
    {
        if (this.parent.hasFailed())
        {
            ci.cancel();
        }
    }
}
