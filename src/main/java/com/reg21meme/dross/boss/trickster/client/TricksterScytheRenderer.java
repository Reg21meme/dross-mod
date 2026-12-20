package com.reg21meme.dross.boss.trickster.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import com.reg21meme.dross.Dross;
import com.reg21meme.dross.boss.client.PartLayer;
import com.reg21meme.dross.boss.trickster.TricksterBody;
import com.reg21meme.dross.boss.trickster.TricksterScythe;
import com.reg21meme.dross.boss.trickster.TricksterTuning;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib.model.GeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

import javax.annotation.Nullable;

/**
 * Draws the Lord of the Flock's thrown scythe ({@code geo|textures/entity/trickmob/trickster_scythe}, from his
 * animator, its pivot at its middle, lying flat), spinning flat about its middle as it flies, its blade's poison-green
 * edge glowing full-bright ({@code trickster_scythe_glow.png}). Nothing is drawn until its model is in the game.
 */
public class TricksterScytheRenderer extends GeoEntityRenderer<TricksterScythe>
{
    static final ResourceLocation GEO = ResourceLocation.fromNamespaceAndPath(Dross.MODID, "geo/entity/trickmob/trickster_scythe.geo.json");
    static final ResourceLocation TEXTURE = ResourceLocation.fromNamespaceAndPath(Dross.MODID, "textures/entity/trickmob/trickster_scythe.png");
    static final ResourceLocation GLOW = ResourceLocation.fromNamespaceAndPath(Dross.MODID,
            "textures/entity/trickmob/trickster_scythe_glow.png");
    /** In his stage 3 (made by tools/trickster/looks.py). */
    static final ResourceLocation GLOW_RED = ResourceLocation.fromNamespaceAndPath(Dross.MODID,
            "textures/entity/trickmob/trickster_scythe_glow_red.png");
    static final ResourceLocation ANIMATIONS = ResourceLocation.fromNamespaceAndPath(Dross.MODID,
            "animations/entity/trickmob/trickster_scythe.animation.json");

    public TricksterScytheRenderer(EntityRendererProvider.Context context)
    {
        super(context, new Model());
        this.shadowRadius = 0.0F;
        // blood red while he's in his stage 3 (its owner, known on both sides from its spawn packet)
        this.addRenderLayer(new PartLayer<>(this,
                scythe -> scythe.getOwner() instanceof TricksterBody boss && boss.isEvil() ? GLOW_RED : GLOW,
                RenderType::entityTranslucentEmissive, true));
    }

    @Override
    public void render(TricksterScythe scythe, float entityYaw, float partialTick, PoseStack poseStack,
                       MultiBufferSource bufferSource, int packedLight)
    {
        if (TricksterModel.ready(GEO, null))
        {
            super.render(scythe, entityYaw, partialTick, poseStack, bufferSource, packedLight);
        }
    }

    /** It spins flat about its middle (its model's pivot): a turn about the vertical, the way it flies. */
    // PORT: GeckoLib 4.9 (1.21) calls the version with nativeScale; the old one is never called
    @Override
    protected void applyRotations(TricksterScythe scythe, PoseStack poseStack, float ageInTicks, float rotationYaw,
                                  float partialTick, float nativeScale)
    {
        poseStack.mulPose(Axis.YP.rotationDegrees(-ageInTicks * TricksterTuning.SCYTHE_SPIN));
    }

    @Override
    public RenderType getRenderType(TricksterScythe scythe, ResourceLocation texture, @Nullable MultiBufferSource bufferSource,
                                    float partialTick)
    {
        return RenderType.entityCutoutNoCull(texture);
    }

    /** Its files. */
    private static class Model extends GeoModel<TricksterScythe>
    {
        @Override
        public ResourceLocation getModelResource(TricksterScythe scythe)
        {
            return GEO;
        }

        @Override
        public ResourceLocation getTextureResource(TricksterScythe scythe)
        {
            return TEXTURE;
        }

        @Override
        public ResourceLocation getAnimationResource(TricksterScythe scythe)
        {
            return ANIMATIONS;
        }
    }
}
