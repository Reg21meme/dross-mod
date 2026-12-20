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
 * Draws the Lord of the Flock (and his clones: the same model) with GeckoLib: his solid parts cut out, then what glows
 * on him full-bright (lighting up as he wakes, going out as he dies: his {@link TricksterBody#glow}), green or, in
 * stage 3, blood red ({@link TricksterBody#evil}); while it's out (asleep on his post, dead) the same parts in the dead
 * corn's hay beige, lit by the world; then his see-through parts blended (the lantern's glass) in the same three looks,
 * and their glow. Each pass after the first only for the boxes that show in it ({@link PartLayer}), and only while it
 * shows: in a fight two passes are drawn as before (his green glow and the glass), the other looks skipped. A perch's crow (bone {@code crow_<i>}, and everything on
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
        // asleep or dead: what glows on him is the dead corn's hay beige, lit by the world, fading as he lights up
        this.addRenderLayer(new PartLayer<>(this, b -> TricksterModel.DEAD, RenderType::entityTranslucent, false,
                b -> 1.0F - b.glow(this.partial)));
        // awake: green, or blood red in stage 3 (fading over as it starts)
        this.addRenderLayer(new PartLayer<>(this, b -> TricksterModel.GLOW, RenderType::entityTranslucentEmissive, true,
                b -> b.glow(this.partial) * (1.0F - b.evil(this.partial))));
        this.addRenderLayer(new PartLayer<>(this, b -> TricksterModel.GLOW_RED, RenderType::entityTranslucentEmissive,
                true, b -> b.glow(this.partial) * b.evil(this.partial)));
        // the lantern's glass: beige, green or red the same way
        this.addRenderLayer(new PartLayer<>(this, b -> TricksterModel.CLEAR_DEAD, RenderType::entityTranslucent, false,
                b -> 1.0F - b.glow(this.partial)));
        this.addRenderLayer(new PartLayer<>(this, b -> TricksterModel.CLEAR, RenderType::entityTranslucent, false,
                b -> b.glow(this.partial) * (1.0F - b.evil(this.partial))));
        this.addRenderLayer(new PartLayer<>(this, b -> TricksterModel.CLEAR_RED, RenderType::entityTranslucent, false,
                b -> b.glow(this.partial) * b.evil(this.partial)));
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
                          VertexConsumer buffer, boolean isReRender, float partialTick, int packedLight, int packedOverlay, int colour)
    {
        if (!isReRender)
        {
            // (GeckoLib shares a model's bones between everything drawn with it: set every perch each time)
            for (int i = 0; i < TricksterAnims.CROWS; i++)
            {
                boolean there = entity.hasCrow(i);
                model.getBone("crow_" + i).ifPresent(bone -> bone.setHidden(!there));
            }
            boolean scytheOut = entity.isScytheOut() || entity.isScytheStowed();
            for (String name : SCYTHE_BONES)
            {
                model.getBone(name).ifPresent(bone -> bone.setHidden(scytheOut));
            }
        }
        super.preRender(poseStack, entity, model, bufferSource, buffer, isReRender, partialTick, packedLight, packedOverlay, colour);
    }

    // PORT: GeckoLib 4.9 (1.21) calls the version with nativeScale; the old one is never called
    @Override
    protected void applyRotations(T entity, PoseStack poseStack, float ageInTicks, float rotationYaw, float partialTick, float nativeScale)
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
