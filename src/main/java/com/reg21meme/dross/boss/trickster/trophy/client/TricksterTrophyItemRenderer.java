package com.reg21meme.dross.boss.trickster.trophy.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.reg21meme.dross.boss.trickster.trophy.TricksterTrophies;
import com.reg21meme.dross.boss.trickster.trophy.TricksterTrophyItem;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import org.joml.Matrix4f;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.renderer.GeoItemRenderer;

import javax.annotation.Nullable;

/**
 * Draws the Lord of the Flock trophy item (in the hand, the inventory, on the ground, in item frames): the same baked
 * figure as the placed block, in the stack's design, standing in the middle of the item's block-sized space.
 */
public class TricksterTrophyItemRenderer extends GeoItemRenderer<TricksterTrophyItem>
{
    public TricksterTrophyItemRenderer()
    {
        this(new TricksterTrophyGeoModel<>());
    }

    private TricksterTrophyItemRenderer(TricksterTrophyGeoModel<TricksterTrophyItem> model)
    {
        super(model);
        model.design(item -> this.design());
        this.useAlternateGuiLighting();
        this.addRenderLayer(new TricksterTrophyLayer<>(this, item -> this.design()));
    }

    /** The design of the stack being drawn. */
    private int design()
    {
        ItemStack stack = this.getCurrentItemStack();
        return stack == null ? 1 : TricksterTrophies.designOf(stack);
    }

    @Override
    public RenderType getRenderType(TricksterTrophyItem item, ResourceLocation texture, @Nullable MultiBufferSource bufferSource,
                                    float partialTick)
    {
        return RenderType.entityCutoutNoCull(texture);
    }

    /** The middle of the floor of the item's block space (the model is already at the block's size). */
    @Override
    public void preRender(PoseStack poseStack, TricksterTrophyItem item, BakedGeoModel model, MultiBufferSource bufferSource,
                          VertexConsumer buffer, boolean isReRender, float partialTick, int packedLight, int packedOverlay,
                          float red, float green, float blue, float alpha)
    {
        this.itemRenderTranslations = new Matrix4f(poseStack.last().pose());
        if (!isReRender)
        {
            poseStack.translate(0.5F, 0.0F, 0.5F);
        }
    }
}
