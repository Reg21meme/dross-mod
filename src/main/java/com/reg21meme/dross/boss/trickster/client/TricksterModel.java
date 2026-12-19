package com.reg21meme.dross.boss.trickster.client;

import com.mojang.logging.LogUtils;
import com.reg21meme.dross.Dross;
import com.reg21meme.dross.boss.trickster.TricksterAnims;
import com.reg21meme.dross.boss.trickster.TricksterBody;
import com.reg21meme.dross.boss.trickster.TricksterTuning;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.Player;
import org.slf4j.Logger;
import software.bernie.geckolib.cache.GeckoLibCache;
import software.bernie.geckolib.core.animatable.model.CoreGeoBone;
import software.bernie.geckolib.core.animation.AnimationState;
import software.bernie.geckolib.model.GeoModel;

import java.util.HashSet;
import java.util.Set;
import java.util.WeakHashMap;

/**
 * The Lord of the Flock's files (and his clones', the same), made by {@code tools/trickster/mobs.py}:
 * {@code geo/entity/trickmob/trickster.geo.json}, {@code animations/entity/trickmob/trickster.animation.json} and
 * {@code textures/entity/trickmob/trickster.png} with its {@code _glow}, {@code _clear} (see-through: the lantern's
 * glass) and {@code _clearglow} layers (whichever it has); and his other looks, {@code _dead}, {@code _glow_red},
 * {@code _clear_dead} and {@code _clear_red}, made from those by {@code tools/trickster/looks.py}.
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
    /** His other looks (made by tools/trickster/looks.py from the ones above): asleep or dead, his green in the dead
     *  corn's hay beige; stage 3, blood red. */
    public static final ResourceLocation DEAD = file("textures/entity/trickmob/", "_dead.png");
    public static final ResourceLocation GLOW_RED = file("textures/entity/trickmob/", "_glow_red.png");
    public static final ResourceLocation CLEAR_DEAD = file("textures/entity/trickmob/", "_clear_dead.png");
    public static final ResourceLocation CLEAR_RED = file("textures/entity/trickmob/", "_clear_red.png");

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

    /** How far each posted one's head is turned now (degrees, eased), by entity (client only). */
    private final WeakHashMap<TricksterBody, Float> headTurn = new WeakHashMap<>();

    /**
     * A scarecrow hanging on a post (him or a clone) follows the nearest player with its head: it turns the {@code head}
     * bone after them, smoothed, at most {@link TricksterTuning#POST_LOOK_MAX} degrees either way.
     */
    @Override
    public void setCustomAnimations(T entity, long instanceId, AnimationState<T> state)
    {
        super.setCustomAnimations(entity, instanceId, state);
        if (!entity.isPosted())
        {
            this.headTurn.remove(entity);
            return;
        }
        CoreGeoBone head = this.getAnimationProcessor().getBone("head");
        if (head == null)
        {
            return;
        }
        float want = 0.0F;
        Player player = entity.level().getNearestPlayer(entity, TricksterTuning.POST_LOOK_RANGE);
        if (player != null)
        {
            double dx = player.getX() - entity.getX();
            double dz = player.getZ() - entity.getZ();
            float toward = (float) (Mth.atan2(dz, dx) * Mth.RAD_TO_DEG) - 90.0F;
            want = Mth.clamp(Mth.wrapDegrees(toward - entity.getYRot()), -TricksterTuning.POST_LOOK_MAX,
                    TricksterTuning.POST_LOOK_MAX);
        }
        float turn = this.headTurn.getOrDefault(entity, 0.0F);
        turn += (want - turn) * TricksterTuning.POST_LOOK_EASE;
        this.headTurn.put(entity, turn);
        head.setRotY(head.getRotY() + turn * Mth.DEG_TO_RAD);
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
