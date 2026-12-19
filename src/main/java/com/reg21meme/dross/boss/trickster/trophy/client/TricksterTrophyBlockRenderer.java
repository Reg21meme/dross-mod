package com.reg21meme.dross.boss.trickster.trophy.client;

import com.reg21meme.dross.boss.trickster.trophy.TricksterTrophyBlockEntity;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib.renderer.GeoBlockRenderer;

import javax.annotation.Nullable;

/**
 * Draws a placed Lord of the Flock trophy: its design's baked model (already at the block's size), standing in the
 * middle of the block and facing its {@code FACING}, the solid parts cut out; then {@link TricksterTrophyLayer}.
 */
public class TricksterTrophyBlockRenderer extends GeoBlockRenderer<TricksterTrophyBlockEntity>
{
    public TricksterTrophyBlockRenderer(BlockEntityRendererProvider.Context context)
    {
        super(new TricksterTrophyGeoModel<TricksterTrophyBlockEntity>().design(TricksterTrophyBlockEntity::design));
        this.addRenderLayer(new TricksterTrophyLayer<>(this, TricksterTrophyBlockEntity::design));
    }

    @Override
    public RenderType getRenderType(TricksterTrophyBlockEntity trophy, ResourceLocation texture,
                                    @Nullable MultiBufferSource bufferSource, float partialTick)
    {
        return RenderType.entityCutoutNoCull(texture);
    }
}
