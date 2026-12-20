package com.reg21meme.dross.boss.trickster.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import com.reg21meme.dross.Dross;
import com.reg21meme.dross.boss.client.PartLayer;
import com.reg21meme.dross.boss.trickster.TricksterBody;
import com.reg21meme.dross.boss.trickster.RotGourd;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import software.bernie.geckolib.model.GeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

import javax.annotation.Nullable;

/**
 * Draws the Lord of the Flock's rotten pumpkin in flight ({@code geo|textures/entity/trickmob/rot_gourd}, from his
 * animator), tumbling end over end the way it flies, its rot glowing full-bright ({@code rot_gourd_glow.png}).
 */
public class RotGourdRenderer extends GeoEntityRenderer<RotGourd>
{
    static final ResourceLocation GEO = ResourceLocation.fromNamespaceAndPath(Dross.MODID, "geo/entity/trickmob/rot_gourd.geo.json");
    static final ResourceLocation TEXTURE = ResourceLocation.fromNamespaceAndPath(Dross.MODID, "textures/entity/trickmob/rot_gourd.png");
    static final ResourceLocation GLOW = ResourceLocation.fromNamespaceAndPath(Dross.MODID, "textures/entity/trickmob/rot_gourd_glow.png");
    /** In his stage 3 (made by tools/trickster/looks.py). */
    static final ResourceLocation GLOW_RED = ResourceLocation.fromNamespaceAndPath(Dross.MODID,
            "textures/entity/trickmob/rot_gourd_glow_red.png");
    static final ResourceLocation ANIMATIONS = ResourceLocation.fromNamespaceAndPath(Dross.MODID,
            "animations/entity/trickmob/rot_gourd.animation.json");
    /** Degrees it tumbles a tick. */
    private static final float TUMBLE = 18.0F;

    public RotGourdRenderer(EntityRendererProvider.Context context)
    {
        super(context, new Model());
        this.shadowRadius = 0.3F;
        // blood red while he's in his stage 3 (its owner, known on both sides from its spawn packet)
        this.addRenderLayer(new PartLayer<>(this,
                gourd -> gourd.getOwner() instanceof TricksterBody boss && boss.isEvil() ? GLOW_RED : GLOW,
                RenderType::entityTranslucentEmissive, true));
    }

    @Override
    public void render(RotGourd gourd, float entityYaw, float partialTick, PoseStack poseStack,
                       MultiBufferSource bufferSource, int packedLight)
    {
        if (TricksterModel.ready(GEO, null))
        {
            super.render(gourd, entityYaw, partialTick, poseStack, bufferSource, packedLight);
        }
    }

    // PORT: GeckoLib 4.9 (1.21) calls the version with nativeScale; the old one is never called
    @Override
    protected void applyRotations(RotGourd gourd, PoseStack poseStack, float ageInTicks, float rotationYaw,
                                  float partialTick, float nativeScale)
    {
        Vec3 v = gourd.getDeltaMovement();
        float yaw = v.x * v.x + v.z * v.z > 1.0E-6D ? (float) (Mth.atan2(v.z, v.x) * Mth.RAD_TO_DEG) - 90.0F : 0.0F;
        poseStack.translate(0.0D, 0.3D, 0.0D);
        poseStack.mulPose(Axis.YP.rotationDegrees(180.0F - yaw));
        poseStack.mulPose(Axis.XP.rotationDegrees(ageInTicks * TUMBLE));
        poseStack.translate(0.0D, -0.3D, 0.0D);
    }

    @Override
    public RenderType getRenderType(RotGourd gourd, ResourceLocation texture, @Nullable MultiBufferSource bufferSource,
                                    float partialTick)
    {
        return RenderType.entityCutoutNoCull(texture);
    }

    /** Its files. */
    private static class Model extends GeoModel<RotGourd>
    {
        @Override
        public ResourceLocation getModelResource(RotGourd gourd)
        {
            return GEO;
        }

        @Override
        public ResourceLocation getTextureResource(RotGourd gourd)
        {
            return TEXTURE;
        }

        @Override
        public ResourceLocation getAnimationResource(RotGourd gourd)
        {
            return ANIMATIONS;
        }
    }
}
