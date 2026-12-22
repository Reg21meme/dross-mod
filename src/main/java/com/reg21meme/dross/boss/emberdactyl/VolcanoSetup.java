package com.reg21meme.dross.boss.emberdactyl;

import com.mojang.logging.LogUtils;
import com.reg21meme.dross.Dross;
import com.reg21meme.dross.dimension.sites.BossSites;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.event.lifecycle.FMLCommonSetupEvent;
import org.slf4j.Logger;
import net.neoforged.fml.common.EventBusSubscriber;

/**
 * Plugs the Emberdactyl volcano's own fit test ({@link VolcanoFinder}) into the boss-site planner, during mod setup
 * (before any world loads: the plan depends on it). Mod event bus.
 */
@EventBusSubscriber(modid = Dross.MODID)
public final class VolcanoSetup
{
    private static final Logger LOGGER = LogUtils.getLogger();

    private VolcanoSetup() {}

    @SubscribeEvent
    public static void onCommonSetup(FMLCommonSetupEvent event)
    {
        BossSites.setFinder(BossSites.EMBER_VOLCANO, VolcanoFinder.INSTANCE);
        LOGGER.info("Emberdactyl volcanoes: the boss-site planner places them with the volcano's own fit test.");
    }
}
