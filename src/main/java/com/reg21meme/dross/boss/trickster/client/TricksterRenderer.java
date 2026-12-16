package com.reg21meme.dross.boss.trickster.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import com.reg21meme.dross.boss.client.PartLayer;
import com.reg21meme.dross.boss.trickster.TricksterAnims;
import com.reg21meme.dross.boss.trickster.TricksterBody;
import com.reg21meme.dross.boss.trickster.TricksterTuning;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

import javax.annotation.Nullable;

/**
 * Draws the Lord of the Flock (and his clones: the same model) with GeckoLib, in four passes: his solid parts cut out,
 * what glows on him full-bright (dark while he hangs dormant, lighting up as he wakes, going out as he dies: his
 * {@link TricksterBody#glow}), his see-through parts blended (the lantern's glass), and their glow; each pass after the
 * first only for the boxes that show in it ({@link PartLayer}). A perch's crow (bone {@code crow_<i>}, and everything on
 * it) is hidden while that perch is empty. His model hovers a block over its own ground, and his position is that much
 * over it ({@link TricksterTuning#HOVER}), so the model is drawn that much lower. He never tips over dying (his death
 * animation drops his coat) and never flashes red. While his thrown scythe is out his own scythe's bones are hidden
 * ({@link TricksterBody#isScytheOut}); one hanging on a post turns its head after the nearest player ({@link
 * TricksterModel#setCustomAnimations}).
 */
public class TricksterRenderer<T extends TricksterBody> extends GeoEntityRenderer<T>
{
    private static final float SHADOW = 1.1F;
    /** His scythe's bones: hidden while his thrown scythe is out. */
    private static final String[] SCYTHE_BONES = {"scythe", "scythe_rag_0", "scythe_rag_1"};
    /** The frame's partial tick, for the glow passes. */
    private float partial;

    public TricksterRenderer(EntityRendererProvider.Context context)
    {
        super(context, new TricksterModel<>());
        this.shadowRadius = SHADOW;
        this.addRenderLayer(new PartLayer<>(this, b -> TricksterModel.GLOW, RenderType::entityTranslucentEmissive, true,
                b -> b.glow(this.partial)));
        this.addRenderLayer(new PartLayer<>(this, b -> TricksterModel.CLEAR, RenderType::entityTranslucent, false));
        this.addRenderLayer(new PartLayer<>(this, b -> TricksterModel.CLEAR_GLOW, RenderType::entityTranslucentEmissive,
                true, b -> b.glow(this.partial)));
    }

    @Override
    public void render(T entity, float entityYaw, float partialTick, PoseStack poseStack, MultiBufferSource bufferSource,
                       int packedLight)
    {
        if (!TricksterModel.ready(TricksterModel.GEO, TricksterModel.ANIMATIONS))
        {
            return;
        }
        this.partial = partialTick;
        this.shadowRadius = SHADOW * entity.aboveGround(partialTick);
        super.render(entity, entityYaw, partialTick, poseStack, bufferSource, packedLight);
    }

    @Override
    public void preRender(PoseStack poseStack, T entity, BakedGeoModel model, MultiBufferSource bufferSource,
                          VertexConsumer buffer, boolean isReRender, float partialTick, int packedLight, int packedOverlay,
                          float red, float green, float blue, float alpha)
    {
        if (!isReRender)
        {
            // (GeckoLib shares a model's bones between everything drawn with it: set every perch each time)
            for (int i = 0; i < TricksterAnims.CROWS; i++)
            {
                boolean there = entity.hasCrow(i);
                model.getBone("crow_" + i).ifPresent(bone -> bone.setHidden(!there));
            }
            boolean scytheOut = entity.isScytheOut();
            for (String name : SCYTHE_BONES)
            {
                model.getBone(name).ifPresent(bone -> bone.setHidden(scytheOut));
            }
        }
        super.preRender(poseStack, entity, model, bufferSource, buffer, isReRender, partialTick, packedLight, packedOverlay,
                red, green, blue, alpha);
    }

    @Override
    protected void applyRotations(T entity, PoseStack poseStack, float ageInTicks, float rotationYaw, float partialTick)
    {
        poseStack.translate(0.0D, -TricksterTuning.HOVER, 0.0D);
        poseStack.mulPose(Axis.YP.rotationDegrees(180.0F - rotationYaw));
    }

    @Override
    public int getPackedOverlay(T entity, float u, float partialTick)
    {
        return entity.isDeadOrDying() ? OverlayTexture.NO_OVERLAY : super.getPackedOverlay(entity, u, partialTick);
    }

    @Override
    public RenderType getRenderType(T entity, ResourceLocation texture, @Nullable MultiBufferSource bufferSource,
                                    float partialTick)
    {
        return RenderType.entityCutoutNoCull(texture);
    }
}
