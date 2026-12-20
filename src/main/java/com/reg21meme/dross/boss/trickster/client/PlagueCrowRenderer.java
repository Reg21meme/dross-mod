package com.reg21meme.dross.boss.trickster.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.reg21meme.dross.Dross;
import com.reg21meme.dross.boss.client.PartLayer;
import com.reg21meme.dross.boss.trickster.PlagueCrow;
import com.reg21meme.dross.boss.trickster.TricksterAnims;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib.model.GeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

import javax.annotation.Nullable;

/**
 * Draws a Plague Crow ({@code geo|animations|textures/entity/trickmob/plague_crow}, made by {@code tools/trickster/
 * crowmob.py}): cut out, its eyes glowing: black in its texture, their colour in the {@code _glow} texture drawn over
 * them unlit and added on (Minecraft's spider eyes' way, {@link RenderType#eyes}, only for the eyes: {@link PartLayer}),
 * so each eye is exactly one colour from every side, day or night (the user, November 29, 2026: "his eye is not one red
 * ... I don't want that"). A crow from anywhere but Blightwood has its glowing purple eyes ({@code plague_crow.png}),
 * Blightwood's own its oily green ones ({@code plague_crow_blight.png}, {@link PlagueCrow#isBlight}); only the eyes
 * differ. It dies the vanilla way (tipping over, flashing red).
 */
public class PlagueCrowRenderer extends GeoEntityRenderer<PlagueCrow>
{
    static final ResourceLocation GEO = file("geo/entity/trickmob/", ".geo.json");
    static final ResourceLocation ANIMATIONS = file("animations/entity/trickmob/", ".animation.json");
    static final ResourceLocation TEXTURE = file("textures/entity/trickmob/", ".png");
    static final ResourceLocation GLOW = file("textures/entity/trickmob/", "_glow.png");
    static final ResourceLocation BLIGHT_TEXTURE = file("textures/entity/trickmob/", "_blight.png");
    static final ResourceLocation BLIGHT_GLOW = file("textures/entity/trickmob/", "_blight_glow.png");
    /** The Lord of the Flock's crows in his stage 3: blood red eyes (made by tools/trickster/looks.py). */
    static final ResourceLocation RED_GLOW = file("textures/entity/trickmob/", "_blight_glow_red.png");

    private static ResourceLocation file(String folder, String end)
    {
        return ResourceLocation.fromNamespaceAndPath(Dross.MODID, folder + TricksterAnims.CROW_MODEL + end);
    }

    public PlagueCrowRenderer(EntityRendererProvider.Context context)
    {
        super(context, new Model());
        this.shadowRadius = 0.25F;
        this.addRenderLayer(new PartLayer<>(this,
                crow -> crow.hasRedEyes() ? RED_GLOW : crow.isBlight() ? BLIGHT_GLOW : GLOW, RenderType::eyes, true));
        // what a wild one has stolen, in its bill (the user, November 29, 2026: "hold it in its mouth")
        this.addRenderLayer(new PlagueCrowHeldItemLayer(this));
    }

    @Override
    public void render(PlagueCrow crow, float entityYaw, float partialTick, PoseStack poseStack,
                       MultiBufferSource bufferSource, int packedLight)
    {
        if (TricksterModel.ready(GEO, ANIMATIONS))
        {
            super.render(crow, entityYaw, partialTick, poseStack, bufferSource, packedLight);
        }
    }

    @Override
    public RenderType getRenderType(PlagueCrow crow, ResourceLocation texture, @Nullable MultiBufferSource bufferSource,
                                    float partialTick)
    {
        return RenderType.entityCutoutNoCull(texture);
    }

    /** Its files. */
    private static class Model extends GeoModel<PlagueCrow>
    {
        @Override
        public ResourceLocation getModelResource(PlagueCrow crow)
        {
            return GEO;
        }

        @Override
        public ResourceLocation getTextureResource(PlagueCrow crow)
        {
            return crow.isBlight() ? BLIGHT_TEXTURE : TEXTURE;
        }

        @Override
        public ResourceLocation getAnimationResource(PlagueCrow crow)
        {
            return ANIMATIONS;
        }
    }
}
