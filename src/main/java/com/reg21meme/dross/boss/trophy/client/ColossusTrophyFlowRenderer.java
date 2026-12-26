package com.reg21meme.dross.boss.trophy.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.reg21meme.dross.boss.trophy.ColossusTrophies;
import com.reg21meme.dross.boss.trophy.ColossusTrophyBlockEntity;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.util.Mth;
import net.minecraft.world.inventory.InventoryMenu;
import org.joml.Matrix4f;

import java.util.Arrays;
import java.util.List;

/**
 * The bands of fresh lava running down a placed Cinder Colossus trophy's streams, the only part of a trophy still drawn
 * every frame (the rest is its block model, {@link TrophyBakedModel}, with the streams' cool colour always there). Draws
 * only the stream faces, each band twice (its hot texels from the crater down to its front, then the cool ones back
 * down to its tail), by the dissolve shader: a texel shows if its alpha (how far down the stream it is) is at least
 * the face's. Before (GeckoLib) the whole figure was drawn for each of these passes.
 */
public final class ColossusTrophyFlowRenderer implements BlockEntityRenderer<ColossusTrophyBlockEntity>
{
    /** How much each block position shifts its flow's loop, so trophies side by side don't flow in step. */
    private static final double PHASE_SPREAD = 0.37D;
    /** The streams' alphas run from 1 (at the crater) down to 1 - this (farthest away). */
    private static final float FLOW_ALPHA_RANGE = 0.25F;
    /** The lowest alpha a stream texel has (r = 1). */
    private static final int LOWEST_STREAM_ALPHA = 191;
    /** The dissolve pass, on the block atlas (the streams' texels are in the trophy's sheet). */
    private static final RenderType STREAMS = RenderType.dragonExplosionAlpha(InventoryMenu.BLOCK_ATLAS);
    /**
     * The bands lie exactly on the block model's streams, drawn by another path (the land's mesh), so they're pulled a
     * hair towards the eye, as vanilla does for its decals ({@code VIEW_OFFSET_Z_LAYERING}): a block entity's pose is
     * the block's place from the eye, so scaling it about its origin is scaling about the eye. Else the two would fight
     * over the same pixels and the bands flicker.
     */
    private static final Matrix4f TOWARDS_EYE = new Matrix4f().scaling(0.99975586F);

    private final float[] fronts = new float[ColossusTrophies.FLOW_BANDS];

    public ColossusTrophyFlowRenderer(BlockEntityRendererProvider.Context context)
    {
    }

    @Override
    public void render(ColossusTrophyBlockEntity trophy, float partialTick, PoseStack poseStack, MultiBufferSource bufferSource,
                       int packedLight, int packedOverlay)
    {
        BakedModel model = Minecraft.getInstance().getBlockRenderer().getBlockModel(trophy.getBlockState());
        if (!(model instanceof TrophyBakedModel baked) || baked.hot().isEmpty() && baked.cool().isEmpty())
        {
            return;
        }
        // The bands' fronts (in stream lengths, 0 at the crater), farthest down first.
        double loop = Util.getMillis() / 1000.0D / ColossusTrophies.FLOW_PERIOD_SECONDS
                + Mth.frac(trophy.getBlockPos().hashCode() * PHASE_SPREAD);
        for (int i = 0; i < this.fronts.length; i++)
        {
            this.fronts[i] = (float) Mth.frac(loop + (double) i / this.fronts.length) * (1.0F + ColossusTrophies.FLOW_BAND);
        }
        Arrays.sort(this.fronts);
        VertexConsumer buffer = bufferSource.getBuffer(STREAMS);
        poseStack.pushPose();
        PoseStack.Pose pose = poseStack.last();
        pose.pose().mulLocal(TOWARDS_EYE);
        for (int i = this.fronts.length - 1; i >= 0; i--)
        {
            float front = this.fronts[i];
            draw(buffer, pose, baked.hot(), alphaFor(front));
            draw(buffer, pose, baked.cool(), alphaFor(front - ColossusTrophies.FLOW_BAND));
        }
        poseStack.popPose();
    }

    /** One dissolve pass: every stream texel whose alpha is at least {@code alpha} (0 to 255). */
    private static void draw(VertexConsumer buffer, PoseStack.Pose pose, List<BakedQuad> quads, int alpha)
    {
        // The vertex alpha is stored as a byte: aim for the middle of the wanted step so it can't round to the next.
        float vertexAlpha = (alpha + 0.5F) / 255.0F;
        for (BakedQuad quad : quads)
        {
            buffer.putBulkData(pose, quad, 1.0F, 1.0F, 1.0F, vertexAlpha, LightTexture.FULL_BRIGHT, OverlayTexture.NO_OVERLAY,
                    true);
        }
    }

    /**
     * The alpha a dissolve pass needs to show the streams from their crater down to {@code front} (in stream lengths):
     * texels with r up to there have alpha at least 255 (1 - 0.25 front). Never below the lowest stream alpha (so
     * see-through texels never draw), never above 255 (then only the always-bright pools show).
     */
    private static int alphaFor(float front)
    {
        int alpha = Mth.ceil(255.0F * (1.0F - FLOW_ALPHA_RANGE * front) - 1.0E-3F);
        return Mth.clamp(alpha, LOWEST_STREAM_ALPHA, 255);
    }
}
