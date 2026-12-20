package com.reg21meme.dross.mixin;

import java.util.Collection;

import joptsimple.OptionSet;
import joptsimple.OptionSpec;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTestServer;
import net.minecraft.gametest.framework.TestFunction;
import net.minecraft.server.Main;
import net.minecraft.server.Services;
import net.minecraft.server.WorldStem;
import net.minecraft.server.dedicated.DedicatedServerSettings;
import net.minecraft.server.packs.repository.PackRepository;
import net.minecraft.world.level.storage.LevelStorageSource;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * Tests only (the port to 1.21.1, PORT_PLAN.md 1e): Forge 1.20.1 started its GameTest server on the dedicated server's
 * own world (a normal world from server.properties: real land, structures, the Dross dimension, the usual game rules),
 * and Dross's tests are written for that world. Forge 1.21.1 calls {@link GameTestServer#create} instead, which makes a
 * flat world with no structures, random ticking and fire spread off and no datapack dimensions. This puts back 1.20's
 * way: the test server gets the world the dedicated server loaded. Loaded only by the GameTest server run
 * ({@code build.gradle}'s {@code --mixin.config}) and kept out of the jar.
 */
@Mixin(value = Main.class, remap = false)
public abstract class GameTestWorldMixin
{
    @Redirect(method = "lambda$main$4", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/gametest/framework/GameTestServer;create(Ljava/lang/Thread;Lnet/minecraft/world/level/storage/LevelStorageSource$LevelStorageAccess;Lnet/minecraft/server/packs/repository/PackRepository;Ljava/util/Collection;Lnet/minecraft/core/BlockPos;)Lnet/minecraft/gametest/framework/GameTestServer;"))
    private static GameTestServer dross$testOnTheRealWorld(Thread thread, LevelStorageSource.LevelStorageAccess storage, PackRepository packs,
            Collection<TestFunction> tests, BlockPos spawnPos,
            // The lambda's own arguments (captured): the dedicated server's world is the WorldStem.
            boolean gameTest, OptionSet options, OptionSpec<?> spec1, LevelStorageSource.LevelStorageAccess storage2, PackRepository packs2,
            WorldStem worldStem, DedicatedServerSettings settings, Services services, OptionSpec<?> spec2, OptionSpec<?> spec3,
            OptionSpec<?> spec4, OptionSpec<?> spec5, OptionSpec<?> spec6, Thread thread2)
    {
        return new GameTestServer(thread, storage, packs, worldStem, tests, spawnPos);
    }
}
