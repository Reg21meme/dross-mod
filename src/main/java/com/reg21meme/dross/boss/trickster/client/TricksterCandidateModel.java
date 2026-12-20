package com.reg21meme.dross.boss.trickster.client;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.boss.trickster.TricksterCandidate;
import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib.model.GeoModel;

import java.util.HashMap;
import java.util.Map;

/**
 * A trickster candidate's files (made by {@code tools/trickster/build.py}): {@code geo/entity/trickster/<id>.geo.json} and
 * {@code textures/entity/trickster/<id>.png} with its {@code <id>_glow.png}, {@code <id>_clear.png} and
 * {@code <id>_clearglow.png} (the ones its design has). The models never move, so they all share one empty animation
 * file (GeckoLib asks for one, and never reads it without an animation to play).
 */
public class TricksterCandidateModel extends GeoModel<TricksterCandidate>
{
    private static final ResourceLocation ANIMATIONS = ResourceLocation.fromNamespaceAndPath(Dross.MODID,
            "animations/entity/trickster/candidate.animation.json");
    private static final Map<String, Files> FILES = new HashMap<>();

    /** One design's resource locations. */
    public record Files(ResourceLocation model, ResourceLocation texture, ResourceLocation glow, ResourceLocation clear,
                        ResourceLocation clearGlow)
    {
    }

    public static Files files(TricksterCandidate candidate)
    {
        return FILES.computeIfAbsent(candidate.getDesign().id(), id -> new Files(
                ResourceLocation.fromNamespaceAndPath(Dross.MODID, "geo/entity/trickster/" + id + ".geo.json"),
                ResourceLocation.fromNamespaceAndPath(Dross.MODID, "textures/entity/trickster/" + id + ".png"),
                ResourceLocation.fromNamespaceAndPath(Dross.MODID, "textures/entity/trickster/" + id + "_glow.png"),
                ResourceLocation.fromNamespaceAndPath(Dross.MODID, "textures/entity/trickster/" + id + "_clear.png"),
                ResourceLocation.fromNamespaceAndPath(Dross.MODID, "textures/entity/trickster/" + id + "_clearglow.png")));
    }

    @Override
    public ResourceLocation getModelResource(TricksterCandidate candidate)
    {
        return files(candidate).model();
    }

    @Override
    public ResourceLocation getTextureResource(TricksterCandidate candidate)
    {
        return files(candidate).texture();
    }

    @Override
    public ResourceLocation getAnimationResource(TricksterCandidate candidate)
    {
        return ANIMATIONS;
    }
}
