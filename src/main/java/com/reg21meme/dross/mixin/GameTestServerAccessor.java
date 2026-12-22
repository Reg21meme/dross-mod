package com.reg21meme.dross.mixin;

import java.util.Collection;

import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTestServer;
import net.minecraft.gametest.framework.TestFunction;
import net.minecraft.server.WorldStem;
import net.minecraft.server.packs.repository.PackRepository;
import net.minecraft.world.level.storage.LevelStorageSource;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Invoker;

/** Tests only: {@link GameTestServer}'s private constructor, for {@link GameTestWorldMixin}. Kept out of the jar. */
@Mixin(value = GameTestServer.class, remap = false)
public interface GameTestServerAccessor
{
    @Invoker("<init>")
    static GameTestServer dross$create(Thread thread, LevelStorageSource.LevelStorageAccess storage, PackRepository packs,
            WorldStem stem, Collection<TestFunction> tests, BlockPos spawnPos)
    {
        throw new AssertionError("mixin");
    }
}
