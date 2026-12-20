package com.reg21meme.dross.mixin;

import net.minecraft.gametest.framework.GameTestAssertException;
import net.minecraft.gametest.framework.GameTestInfo;
import net.minecraft.gametest.framework.GameTestSequence;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * Tests only (the port to 1.21.1, PORT_PLAN.md 1e): Minecraft 1.21's {@code thenExecute} records a failed step's
 * {@code GameTestAssertException} and goes on to the next step (1.20 stopped there), so a test whose setup failed ran
 * its later steps on what was never set up, and their NullPointerException stopped the whole test server. Once its
 * test has failed, a sequence skips its remaining steps (they are still taken off its list, in the same tick), and any
 * other error in a step fails its test rather than the server.
 * Loaded only by the GameTest server run ({@code build.gradle}'s {@code --mixin.config}) and kept out of the jar.
 */
@Mixin(value = GameTestSequence.class, remap = false)
public abstract class GameTestSequenceMixin
{
    @Shadow
    @Final
    GameTestInfo parent;

    @Redirect(method = "tick(J)V", at = @At(value = "INVOKE", target = "Ljava/lang/Runnable;run()V"))
    private void dross$skipOnceFailed(Runnable step)
    {
        if (this.parent.hasFailed())
        {
            return;
        }
        try
        {
            step.run();
        }
        catch (GameTestAssertException e)
        {
            // A wait step's "not yet" (and tickAndFailIfNotComplete's failure) are Minecraft's to handle.
            throw e;
        }
        catch (RuntimeException e)
        {
            // Any other error fails this test, as 1.20 did, instead of stopping the whole test server.
            this.parent.fail(e);
        }
    }
}
