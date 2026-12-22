package com.reg21meme.dross.mixin;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.file.Paths;
import java.util.Collection;

import com.mojang.logging.LogUtils;
import com.mojang.serialization.Dynamic;
import com.mojang.serialization.Lifecycle;
import net.minecraft.Util;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.GameTestServer;
import net.minecraft.gametest.framework.TestFunction;
import net.minecraft.nbt.NbtOps;
import net.minecraft.resources.RegistryOps;
import net.minecraft.server.WorldLoader;
import net.minecraft.server.WorldStem;
import net.minecraft.server.dedicated.DedicatedServerProperties;
import net.minecraft.server.dedicated.DedicatedServerSettings;
import net.minecraft.server.packs.repository.PackRepository;
import net.minecraft.world.flag.FeatureFlags;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.LevelSettings;
import net.minecraft.world.level.WorldDataConfiguration;
import net.minecraft.world.level.dimension.LevelStem;
import net.minecraft.world.level.levelgen.WorldDimensions;
import net.minecraft.world.level.storage.LevelDataAndDimensions;
import net.minecraft.world.level.storage.LevelStorageSource;
import net.minecraft.world.level.storage.PrimaryLevelData;
import org.slf4j.Logger;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Tests only (PORT_PLAN.md 1e and stage 2): Forge 1.20.1 started its GameTest server on the dedicated server's own world
 * (a normal world from server.properties: real land, structures, the Dross dimension, the usual game rules), and
 * Dross's tests are written for that world. Minecraft 1.21's {@link GameTestServer#create} makes a flat world instead,
 * with no structures, random ticking and fire spread off and no datapack dimensions, and NeoForge calls it before the
 * dedicated server's world is even loaded. This puts back 1.20's way: {@code create} loads the world the dedicated
 * server would have (the same steps as {@code net.minecraft.server.Main}: the world folder's own level data, or a new
 * world from server.properties with NeoForge's step that adds the mods' dimensions). Loaded only by the GameTest server
 * run ({@code build.gradle}'s {@code --mixin.config}) and kept out of the jar.
 */
@Mixin(value = GameTestServer.class, remap = false)
public abstract class GameTestWorldMixin
{
    private static final Logger DROSS$LOGGER = LogUtils.getLogger();

    @Inject(method = "create", at = @At("HEAD"), cancellable = true)
    private static void dross$testOnTheRealWorld(Thread thread, LevelStorageSource.LevelStorageAccess storage, PackRepository packs,
            Collection<TestFunction> tests, BlockPos spawnPos, CallbackInfoReturnable<GameTestServer> cir)
    {
        if (tests.isEmpty())
        {
            return; // vanilla's own error
        }
        DedicatedServerProperties properties = new DedicatedServerSettings(Paths.get("server.properties")).getProperties();
        Dynamic<?> levelData;
        try
        {
            levelData = storage.hasWorldData() ? storage.getDataTag() : null;
        }
        catch (IOException e)
        {
            throw new UncheckedIOException("couldn't read the test world's level data", e);
        }
        // Main.loadOrCreateConfig
        WorldDataConfiguration dataConfig = levelData != null ? LevelStorageSource.readDataConfig(levelData)
                : new WorldDataConfiguration(properties.initialDataPackConfiguration, FeatureFlags.DEFAULT_FLAGS);
        WorldLoader.InitConfig init = new WorldLoader.InitConfig(new WorldLoader.PackConfig(packs, dataConfig, false, levelData == null),
                Commands.CommandSelection.DEDICATED, properties.functionPermissionLevel);
        WorldStem stem;
        try
        {
            stem = Util.<WorldStem>blockUntilDone(executor -> WorldLoader.load(init, context ->
            {
                Registry<LevelStem> stems = context.datapackDimensions().registryOrThrow(Registries.LEVEL_STEM);
                if (levelData != null)
                {
                    LevelDataAndDimensions loaded = LevelStorageSource.getLevelDataAndDimensions(levelData,
                            context.dataConfiguration(), stems, context.datapackWorldgen());
                    return new WorldLoader.DataLoadOutput<>(loaded.worldData(), loaded.dimensions().dimensionsRegistryAccess());
                }
                DROSS$LOGGER.info("No existing test world data, creating a new world from server.properties");
                LevelSettings settings = new LevelSettings(properties.levelName, properties.gamemode, properties.hardcore,
                        properties.difficulty, false, new GameRules(), context.dataConfiguration());
                WorldDimensions dimensions = properties.createDimensions(context.datapackWorldgen());
                // NeoForge's write-read cycle (as its Main does): the mods' dimensions (the Dross) go into a new world.
                var ops = RegistryOps.create(NbtOps.INSTANCE, context.datapackWorldgen());
                dimensions = WorldDimensions.CODEC.encoder().encodeStart(ops, dimensions)
                        .flatMap(written -> WorldDimensions.CODEC.decoder().parse(ops, written))
                        .resultOrPartial(DROSS$LOGGER::error).orElse(dimensions);
                WorldDimensions.Complete complete = dimensions.bake(stems);
                Lifecycle lifecycle = complete.lifecycle().add(context.datapackWorldgen().allRegistriesLifecycle());
                return new WorldLoader.DataLoadOutput<>(new PrimaryLevelData(settings, properties.worldOptions,
                        complete.specialWorldProperty(), lifecycle), complete.dimensionsRegistryAccess());
            }, WorldStem::new, Util.backgroundExecutor(), executor)).get();
        }
        catch (Exception e)
        {
            throw new IllegalStateException("couldn't load the test world", e);
        }
        cir.setReturnValue(GameTestServerAccessor.dross$create(thread, storage, packs, stem, tests, spawnPos));
    }
}
