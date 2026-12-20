package com.reg21meme.dross.mixin;

import net.minecraft.gametest.framework.GameTestInfo;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.phys.AABB;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * Tests only (the port to 1.21.1, PORT_PLAN.md 1e): 1.21 walls each GameTest's area in with barrier blocks (and a roof
 * unless the test asks for the sky); 1.20 didn't, and Dross's tests put mobs just past their template's edge (the
 * Huntsman's zombie, the Pond Skaters' quarry), where those walls stand: a mob inside a barrier can't be seen. This leaves
 * the walls out, as 1.20 did. Loaded only by the GameTest server run ({@code build.gradle}'s {@code --mixin.config}) and
 * kept out of the jar.
 */
@Mixin(value = GameTestInfo.class, remap = false)
public abstract class GameTestWallsMixin
{
    @Redirect(method = "prepareTestStructure", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/gametest/framework/StructureUtils;encaseStructure(Lnet/minecraft/world/phys/AABB;Lnet/minecraft/server/level/ServerLevel;Z)V"))
    private void dross$noWalls(AABB bounds, ServerLevel level, boolean roof)
    {
        // no barrier walls (StructureUtils.encaseStructure), as in 1.20
    }
}
