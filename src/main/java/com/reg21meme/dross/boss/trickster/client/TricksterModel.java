package com.reg21meme.dross.boss.trickster.client;

import com.mojang.logging.LogUtils;
import com.reg21meme.dross.Dross;
import com.reg21meme.dross.boss.trickster.TricksterAnims;
import com.reg21meme.dross.boss.trickster.TricksterBody;
import net.minecraft.resources.ResourceLocation;
import org.slf4j.Logger;
import software.bernie.geckolib.cache.GeckoLibCache;
import software.bernie.geckolib.model.GeoModel;

import java.util.HashSet;
import java.util.Set;

/**
 * The Lord of the Flock's files (and his clones', the same), made by {@code tools/trickster/mobs.py}:
 * {@code geo/entity/trickmob/trickster.geo.json}, {@code animations/entity/trickmob/trickster.animation.json} and
 * {@code textures/entity/trickmob/trickster.png} with its {@code _glow}, {@code _clear} (see-through: the lantern's
 * glass) and {@code _clearglow} layers (whichever it has).
 */
public class TricksterModel<T extends TricksterBody> extends GeoModel<T>
{
    private static final Logger LOGGER = LogUtils.getLogger();
    private static final Set<ResourceLocation> WARNED = new HashSet<>();

    public static final ResourceLocation GEO = file("geo/entity/trickmob/", ".geo.json");
    public static final ResourceLocation ANIMATIONS = file("animations/entity/trickmob/", ".animation.json");
    public static final ResourceLocation TEXTURE = file("textures/entity/trickmob/", ".png");
    public static final ResourceLocation GLOW = file("textures/entity/trickmob/", "_glow.png");
    public static final ResourceLocation CLEAR = file("textures/entity/trickmob/", "_clear.png");
    public static final ResourceLocation CLEAR_GLOW = file("textures/entity/trickmob/", "_clearglow.png");

    private static ResourceLocation file(String folder, String end)
    {
        return new ResourceLocation(Dross.MODID, folder + TricksterAnims.MODEL + end);
    }

    /**
     * True if GeckoLib has loaded this model (and its animations, if given): until the generator has made them a
     * missing file would crash the game, so nothing is drawn instead (once in the log).
     */
    public static boolean ready(ResourceLocation model, ResourceLocation animations)
    {
        boolean ok = GeckoLibCache.getBakedModels().containsKey(model)
                && (animations == null || GeckoLibCache.getBakedAnimations().containsKey(animations));
        if (!ok)
        {
            synchronized (WARNED)
            {
                if (WARNED.add(model))
                {
                    LOGGER.warn("{} (or its animations) isn't in the game yet: it isn't drawn (run tools/trickster/mobs.py)",
                            model);
                }
            }
        }
        return ok;
    }

    @Override
    public ResourceLocation getModelResource(T entity)
    {
        return GEO;
    }

    @Override
    public ResourceLocation getTextureResource(T entity)
    {
        return TEXTURE;
    }

    @Override
    public ResourceLocation getAnimationResource(T entity)
    {
        return ANIMATIONS;
    }
}
