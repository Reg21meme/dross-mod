package com.reg21meme.dross.mixin;

import net.minecraft.gametest.framework.GameTestServer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.GameRules;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Tests only (the port to 1.21.1, PORT_PLAN.md 1e): 1.20 ran every GameTest at the world's middle (0, 0, by the spawn
 * chunks, which stay loaded), and Dross's tests are written for that; 1.21 picks a random spot up to 15 million blocks
 * out. This puts them back at x 0, z 0 (the height stays 1.21's, the same floor as 1.20's). And the land kept running
 * round the spawn point is 1.20's again: 1.21 made it the {@code spawnChunkRadius} game rule, 2 chunks (1.20's was 10),
 * and the mobs some tests put just past their own area (held running by the test) stood frozen. Loaded only by the
 * GameTest server run ({@code build.gradle}'s {@code --mixin.config}) and kept out of the jar.
 */
@Mixin(value = GameTestServer.class, remap = false)
public abstract class GameTestPlaceMixin
{
    @Redirect(method = "startTests", require = 2, at = @At(value = "INVOKE",
            target = "Lnet/minecraft/util/RandomSource;nextIntBetweenInclusive(II)I"))
    private int dross$atTheMiddle(RandomSource random, int min, int max)
    {
        return 0;
    }

    @Inject(method = "initServer", at = @At("RETURN"))
    private void dross$spawnChunksAsIn120(CallbackInfoReturnable<Boolean> cir)
    {
        GameTestServer server = (GameTestServer) (Object) this;
        server.getGameRules().getRule(GameRules.RULE_SPAWN_CHUNK_RADIUS).set(10, server);
    }
}
