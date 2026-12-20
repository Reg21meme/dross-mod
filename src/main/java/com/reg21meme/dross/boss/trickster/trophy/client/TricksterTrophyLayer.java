package com.reg21meme.dross.boss.trickster.trophy.client;

import net.minecraft.util.FastColor;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.reg21meme.dross.boss.trickster.trophy.TricksterTrophies;
import com.reg21meme.dross.boss.trickster.trophy.TricksterTrophyModels;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import software.bernie.geckolib.cache.GeckoLibCache;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.animatable.GeoAnimatable;
import software.bernie.geckolib.renderer.GeoRenderer;
import software.bernie.geckolib.renderer.layer.GeoRenderLayer;

import java.util.function.ToIntFunction;

/**
 * What a Lord of the Flock trophy has on top of its solid parts, each its own baked model of only the faces that show in
 * it (so a pass draws a few hundred faces, not the whole figure again), as his own renderer draws them:
 * <ol>
 *   <li>{@code glow}: full-bright at the design's strength (his green, the crows' eyes, the gourds);</li>
 *   <li>{@code overlay}: lit by the world (asleep, his glow out in the dead corn's hay beige);</li>
 *   <li>{@code clear}: see-through (his lantern's glass).</li>
 * </ol>
 */
public class TricksterTrophyLayer<T extends GeoAnimatable> extends GeoRenderLayer<T>
{
    private final ToIntFunction<T> design;

    public TricksterTrophyLayer(GeoRenderer<T> renderer, ToIntFunction<T> design)
    {
        super(renderer);
        this.design = design;
    }

    @Override
    public void render(PoseStack poseStack, T animatable, BakedGeoModel bakedModel, RenderType renderType,
                       MultiBufferSource bufferSource, VertexConsumer buffer, float partialTick, int packedLight, int packedOverlay)
    {
        int n = this.design.applyAsInt(animatable);
        TricksterTrophyModels.Model model = TricksterTrophies.get(n).model();
        for (String layer : model.layers())
        {
            BakedGeoModel part = GeckoLibCache.getBakedModels().get(TricksterTrophyGeoModel.model(n, layer));
            if (part == null)
            {
                continue;
            }
            RenderType type;
            int light = packedLight;
            float alpha = 1.0F;
            switch (layer)
            {
                case "glow" ->
                {
                    type = RenderType.entityTranslucentEmissive(TricksterTrophyGeoModel.texture(n, layer));
                    light = LightTexture.FULL_BRIGHT;
                    alpha = model.glow();
                }
                default -> type = RenderType.entityTranslucent(TricksterTrophyGeoModel.texture(n, layer));
            }
            if (alpha < 0.01F)
            {
                continue;
            }
            this.getRenderer().reRender(part, poseStack, bufferSource, animatable, type, bufferSource.getBuffer(type),
                    partialTick, light, packedOverlay, FastColor.ARGB32.colorFromFloat(alpha, 1.0F, 1.0F, 1.0F));
        }
    }
}
