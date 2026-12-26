package com.reg21meme.dross.boss.trophy.client;

import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.block.model.ItemOverrides;
import net.minecraft.client.renderer.block.model.ItemTransforms;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.client.ChunkRenderTypeSet;
import net.neoforged.neoforge.client.RenderTypeHelper;
import net.neoforged.neoforge.client.model.data.ModelData;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.List;

/**
 * A boss trophy design as a block model (from {@link TrophyMeshGeometry}): its figure cut out, its glow and ice
 * see-through, built into the land's meshes once, like any block. As an item (in the hand, on the ground, in a frame)
 * the same faces, cut out then see-through. The Cinder Colossus's moving lava bands aren't in it: {@link #hot()} and
 * {@link #cool()} are its stream faces for {@link ColossusTrophyFlowRenderer}.
 */
public final class TrophyBakedModel implements BakedModel
{
    private final List<BakedQuad> cutout;
    private final List<BakedQuad> translucent;
    private final List<BakedQuad> all;
    private final List<BakedQuad> hot;
    private final List<BakedQuad> cool;
    private final ChunkRenderTypeSet renderTypes;
    private final List<BakedModel> itemPasses;
    private final TextureAtlasSprite particle;
    private final ItemTransforms transforms;
    private final ItemOverrides overrides;
    private final boolean blockLight;

    TrophyBakedModel(List<BakedQuad> cutout, List<BakedQuad> translucent, List<BakedQuad> hot, List<BakedQuad> cool,
                     TextureAtlasSprite particle, ItemTransforms transforms, ItemOverrides overrides, boolean blockLight)
    {
        this.cutout = List.copyOf(cutout);
        this.translucent = List.copyOf(translucent);
        List<BakedQuad> all = new ArrayList<>(cutout);
        all.addAll(translucent);
        this.all = List.copyOf(all);
        this.hot = List.copyOf(hot);
        this.cool = List.copyOf(cool);
        this.particle = particle;
        this.transforms = transforms;
        this.overrides = overrides;
        this.blockLight = blockLight;
        if (this.translucent.isEmpty())
        {
            this.renderTypes = ChunkRenderTypeSet.of(RenderType.cutout());
            this.itemPasses = List.of(new Pass(this.cutout, false));
        }
        else
        {
            this.renderTypes = ChunkRenderTypeSet.of(RenderType.cutout(), RenderType.translucent());
            this.itemPasses = List.of(new Pass(this.cutout, false), new Pass(this.translucent, true));
        }
    }

    /** The Colossus's streams in their hot colour (none for the other trophies). */
    public List<BakedQuad> hot()
    {
        return this.hot;
    }

    /** The Colossus's streams in their cool colour (none for the other trophies). */
    public List<BakedQuad> cool()
    {
        return this.cool;
    }

    @Override
    public List<BakedQuad> getQuads(@Nullable BlockState state, @Nullable Direction side, RandomSource random)
    {
        return side == null ? this.all : List.of();
    }

    @Override
    public List<BakedQuad> getQuads(@Nullable BlockState state, @Nullable Direction side, RandomSource random, ModelData data,
                                    @Nullable RenderType renderType)
    {
        if (side != null)
        {
            return List.of();
        }
        if (renderType == null)
        {
            return this.all;
        }
        if (renderType == RenderType.cutout())
        {
            return this.cutout;
        }
        return renderType == RenderType.translucent() ? this.translucent : List.of();
    }

    @Override
    public ChunkRenderTypeSet getRenderTypes(BlockState state, RandomSource random, ModelData data)
    {
        return this.renderTypes;
    }

    @Override
    public List<BakedModel> getRenderPasses(ItemStack stack, boolean fabulous)
    {
        return this.itemPasses;
    }

    @Override
    public boolean useAmbientOcclusion()
    {
        return false;
    }

    @Override
    public boolean isGui3d()
    {
        return true;
    }

    @Override
    public boolean usesBlockLight()
    {
        return this.blockLight;
    }

    @Override
    public boolean isCustomRenderer()
    {
        return false;
    }

    @Override
    public TextureAtlasSprite getParticleIcon()
    {
        return this.particle;
    }

    @Override
    public ItemTransforms getTransforms()
    {
        return this.transforms;
    }

    @Override
    public ItemOverrides getOverrides()
    {
        return this.overrides;
    }

    /** One of the item's draws: the cut-out faces or the see-through ones, each with its own render type. */
    private final class Pass implements BakedModel
    {
        private final List<BakedQuad> quads;
        private final boolean seeThrough;

        private Pass(List<BakedQuad> quads, boolean seeThrough)
        {
            this.quads = quads;
            this.seeThrough = seeThrough;
        }

        @Override
        public List<BakedQuad> getQuads(@Nullable BlockState state, @Nullable Direction side, RandomSource random)
        {
            return side == null ? this.quads : List.of();
        }

        @Override
        public List<RenderType> getRenderTypes(ItemStack stack, boolean fabulous)
        {
            return List.of(RenderTypeHelper.getEntityRenderType(this.seeThrough ? RenderType.translucent() : RenderType.cutout(),
                    fabulous));
        }

        @Override
        public boolean useAmbientOcclusion()
        {
            return false;
        }

        @Override
        public boolean isGui3d()
        {
            return true;
        }

        @Override
        public boolean usesBlockLight()
        {
            return TrophyBakedModel.this.blockLight;
        }

        @Override
        public boolean isCustomRenderer()
        {
            return false;
        }

        @Override
        public TextureAtlasSprite getParticleIcon()
        {
            return TrophyBakedModel.this.particle;
        }

        @Override
        public ItemTransforms getTransforms()
        {
            return TrophyBakedModel.this.transforms;
        }

        @Override
        public ItemOverrides getOverrides()
        {
            return ItemOverrides.EMPTY;
        }
    }
}
