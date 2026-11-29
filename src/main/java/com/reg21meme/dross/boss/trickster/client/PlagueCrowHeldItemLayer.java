package com.reg21meme.dross.boss.trickster.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import com.reg21meme.dross.boss.trickster.PlagueCrow;
import com.reg21meme.dross.boss.trickster.TricksterTuning;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.ItemRenderer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import software.bernie.geckolib.cache.object.GeoBone;
import software.bernie.geckolib.renderer.GeoRenderer;
import software.bernie.geckolib.renderer.layer.BlockAndItemGeoLayer;

/**
 * Draws what a wild Plague Crow carries in its bill (a dead player's thing it stole: the user, November 29, 2026, "hold it
 * in its mouth"), on its {@code beak} bone, so it goes wherever its head and beak go in every animation. The item is drawn
 * as it lies on the ground, made small ({@link TricksterTuning#WILD_CROW_HELD_SCALE}; a block's 3D look a bit bigger
 * again), its flat side to the crow's sides (so it reads from the side, as a crow is mostly seen), hanging from the tip
 * of its bill.
 */
public class PlagueCrowHeldItemLayer extends BlockAndItemGeoLayer<PlagueCrow>
{
    /** The crow's lower bill (tools/trickster/trickkit/crowkit.py). */
    private static final String BONE = "beak";
    /** Where the item's middle hangs, in the model's units (sixteenths of a block): just under and in front of the bill's
     *  tip (about y 5.5, z -5.6), so the bill pokes through its top. */
    private static final float HANG_Y = 3.7F;
    private static final float HANG_Z = -6.0F;
    /** It's tipped this far forward (degrees), dangling off the bill. */
    private static final float TILT = 15.0F;
    /** The ground view lifts an item this far (2 pixels); taken off again so it hangs where it's put. */
    private static final float GROUND_LIFT = 0.125F;

    public PlagueCrowHeldItemLayer(GeoRenderer<PlagueCrow> renderer)
    {
        super(renderer, (bone, crow) -> null, (bone, crow) -> null);
    }

    @Override
    public void renderForBone(PoseStack poseStack, PlagueCrow crow, GeoBone bone, RenderType renderType,
                              MultiBufferSource bufferSource, VertexConsumer buffer, float partialTick, int packedLight,
                              int packedOverlay)
    {
        if (!BONE.equals(bone.getName()) || bone.isHidden())
        {
            return;
        }
        ItemStack stack = crow.heldItem();
        if (stack.isEmpty())
        {
            return;
        }
        ItemRenderer items = Minecraft.getInstance().getItemRenderer();
        BakedModel model = items.getModel(stack, crow.level(), crow, crow.getId());
        float scale = TricksterTuning.WILD_CROW_HELD_SCALE * (model.isGui3d() ? TricksterTuning.WILD_CROW_HELD_BLOCK_SCALE : 1.0F);
        poseStack.pushPose();
        // (the pose is the beak bone's own: the model's space, moved as the bone moves)
        poseStack.translate(0.0F, HANG_Y / 16.0F, HANG_Z / 16.0F);
        poseStack.mulPose(Axis.YP.rotationDegrees(90.0F));
        poseStack.mulPose(Axis.ZP.rotationDegrees(TILT));
        poseStack.scale(scale, scale, scale);
        poseStack.translate(0.0F, -GROUND_LIFT, 0.0F);
        items.render(stack, ItemDisplayContext.GROUND, false, poseStack, bufferSource, packedLight, OverlayTexture.NO_OVERLAY,
                model);
        poseStack.popPose();
        bufferSource.getBuffer(renderType); // (back to the crow's own pass: it shares the buffer the model goes on drawing in)
    }
}
