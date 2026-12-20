package com.reg21meme.dross.boss.trickster.home;

import com.reg21meme.dross.boss.trickster.Trickster;
import com.reg21meme.dross.dimension.DrossBiomes;
import com.reg21meme.dross.dimension.sites.BossSites;
import com.reg21meme.dross.dimension.sites.Site;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Registry;
import net.minecraft.core.SectionPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.phys.AABB;
import com.reg21meme.dross.Dross;

/**
 * The Rotting Fields, for other areas (the commands, the tests, the protected grounds): where the planner put them, whether
 * the boss of one was beaten, and a field's land loaded and made. Everything here is for the server thread.
 */
public final class TricksterFields
{
    /** The fields' structure ({@code dross:trickster_field}). */
    public static final ResourceKey<Structure> STRUCTURE = ResourceKey.create(Registries.STRUCTURE, ResourceLocation.fromNamespaceAndPath(Dross.MODID, "trickster_field"));
    /** How far {@link #nearest} looks (blocks). */
    public static final int SEARCH_RADIUS = 12_000;

    private TricksterFields() {}

    /** The field a planner site is (its detail), or empty. */
    public static Optional<TricksterFieldSite> of(Site site)
    {
        return site.use() == BossSites.TRICKSTER_FIELD && site.detail() instanceof TricksterFieldSite field ? Optional.of(field) : Optional.empty();
    }

    /** The nearest planned field to {@code from} (the planner's answer: from the noise, nothing generated or loaded). */
    public static Optional<TricksterFieldSite> nearest(ServerLevel dross, BlockPos from)
    {
        return BossSites.forLevel(dross).nearest(BossSites.TRICKSTER_FIELD, from, SEARCH_RADIUS).flatMap(TricksterFields::of);
    }

    /** The planned fields within {@code radius} blocks of (x, z). */
    public static List<TricksterFieldSite> near(ServerLevel dross, int x, int z, int radius)
    {
        List<TricksterFieldSite> fields = new ArrayList<>();
        for (Site site : BossSites.forLevel(dross).sitesNear(DrossBiomes.BLIGHTWOOD, x, z, radius))
        {
            of(site).ifPresent(fields::add);
        }
        return fields;
    }

    /** True for good once the field's Lord of the Flock has been beaten (no respawn: the field stays empty). */
    public static boolean isBeaten(MinecraftServer server, TricksterFieldSite field)
    {
        return TricksterFieldData.get(server).beaten(field.id());
    }

    /** True if the field's Lord of the Flock has been woken and is still about (someone started his fight and left). */
    public static boolean isBossAwake(MinecraftServer server, TricksterFieldSite field)
    {
        return TricksterFieldData.get(server).awake(field.id());
    }

    /** The field's Lord of the Flock as the keeper knows him (loaded), or null. */
    public static Trickster boss(ServerLevel dross, TricksterFieldSite field)
    {
        java.util.UUID id = TricksterFieldData.get(dross.getServer()).boss(field.id());
        return id != null && dross.getEntity(id) instanceof Trickster boss && !boss.isRemoved() ? boss : null;
    }

    /** The chunks of the field's box (and {@value TricksterFieldTuning#HOME_MARGIN} blocks past it: where he may be). */
    static List<ChunkPos> chunks(TricksterFieldSite field, int margin)
    {
        BoundingBox box = field.footprint();
        List<ChunkPos> chunks = new ArrayList<>();
        for (int x = SectionPos.blockToSectionCoord(box.minX() - margin); x <= SectionPos.blockToSectionCoord(box.maxX() + margin); x++)
        {
            for (int z = SectionPos.blockToSectionCoord(box.minZ() - margin); z <= SectionPos.blockToSectionCoord(box.maxZ() + margin); z++)
            {
                chunks.add(new ChunkPos(x, z));
            }
        }
        return chunks;
    }

    /**
     * Generates (or loads) every chunk of the field fully, so its blocks are all there: call it before teleporting someone
     * into it. Can take a few seconds the first time (the chunks are made on the calling thread).
     */
    public static void prepare(ServerLevel dross, TricksterFieldSite field)
    {
        for (ChunkPos chunk : chunks(field, 0))
        {
            dross.getChunk(chunk.x, chunk.z);
        }
    }

    /** The field's box as an AABB (blocks, upper bounds included). */
    public static AABB box(TricksterFieldSite field)
    {
        return AABB.of(field.footprint());
    }

    /** Tests: removes every Lord of the Flock in the field (living or lying dead) and forgets him, as if nobody had been near. */
    public static void clearForTests(ServerLevel dross, TricksterFieldSite field)
    {
        AABB box = box(field).inflate(TricksterFieldTuning.HOME_MARGIN);
        for (Trickster boss : dross.getEntitiesOfClass(Trickster.class, box, t -> !t.isShowcase()))
        {
            boss.discard();
        }
        TricksterFieldData.get(dross.getServer()).resetForTests(field.id());
    }

    /** The structure object of the fields (null if the registry lacks it). */
    static Structure structure(ServerLevel level)
    {
        Registry<Structure> registry = level.registryAccess().registryOrThrow(Registries.STRUCTURE);
        return registry.get(STRUCTURE);
    }
}
