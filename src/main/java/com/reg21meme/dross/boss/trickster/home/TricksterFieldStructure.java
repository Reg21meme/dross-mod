package com.reg21meme.dross.boss.trickster.home;

import com.mojang.serialization.MapCodec;
import com.mojang.serialization.Codec;
import com.reg21meme.dross.dimension.sites.BossSites;
import com.reg21meme.dross.dimension.sites.Site;
import com.reg21meme.dross.registry.ModStructures;
import java.util.Optional;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureType;

/**
 * The Lord of the Flock's Rotting Field as a world-generation structure ({@code dross:trickster_field}): the boss-site
 * planner puts one in a Blightwood patch of every group of 3 ({@link BossSites#TRICKSTER_FIELD}, placed by the
 * {@code dross:boss_site} placement in its structure set); its one piece ({@link TricksterFieldPiece}) builds it chunk by
 * chunk with the land in the "surface structures" step. Him on his post comes when a player is near
 * ({@link TricksterFieldKeeper}).
 */
public final class TricksterFieldStructure extends Structure
{
    public static final MapCodec<TricksterFieldStructure> CODEC = simpleCodec(TricksterFieldStructure::new);
    /** The start's position is given this high (its biome is checked there): always the surface's biome. */
    private static final int SURFACE_BIOME_Y = 319;

    public TricksterFieldStructure(StructureSettings settings)
    {
        super(settings);
    }

    @Override
    protected Optional<GenerationStub> findGenerationPoint(GenerationContext context)
    {
        BossSites sites = BossSites.forWorldgen(context.randomState());
        if (sites == null)
        {
            return Optional.empty();
        }
        Optional<Site> site = sites.siteAtChunk(BossSites.TRICKSTER_FIELD, context.chunkPos());
        if (site.isEmpty() || !(site.get().detail() instanceof TricksterFieldSite field))
        {
            return Optional.empty();
        }
        return Optional.of(new GenerationStub(new BlockPos(field.x(), SURFACE_BIOME_Y, field.z()),
                builder -> builder.addPiece(new TricksterFieldPiece(field))));
    }

    @Override
    public StructureType<?> type()
    {
        return ModStructures.TRICKSTER_FIELD.get();
    }
}
