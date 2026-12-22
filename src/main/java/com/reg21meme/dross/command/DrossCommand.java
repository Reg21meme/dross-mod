package com.reg21meme.dross.command;

import com.reg21meme.dross.boss.ShowcaseOnly;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import com.reg21meme.dross.Dross;
import com.reg21meme.dross.boss.BedrockArena;
import com.reg21meme.dross.boss.BossCommands;
import com.reg21meme.dross.boss.emberdactyl.EmberCommands;
import com.reg21meme.dross.boss.huntsman.HuntsmanBarShowcase;
import com.reg21meme.dross.boss.fire.EmberdactylBarShowcase;
import com.reg21meme.dross.boss.trickster.TricksterBarShowcase;
import com.reg21meme.dross.boss.frostfolk.Frostfolk;
import com.reg21meme.dross.boss.rage.RageCommands;
import com.reg21meme.dross.boss.rage.RageTeam;
import com.reg21meme.dross.dimension.DrossBiomes;
import com.reg21meme.dross.portal.DrossHub;
import com.reg21meme.dross.quest.QuestCommands;
import com.reg21meme.dross.villager.TraderCommands;
import com.reg21meme.dross.world.CathedralSiege;
import com.reg21meme.dross.world.PortalSite;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;

/**
 * The {@code /dross} command. Owned by world-builder; other areas' logic lives in their own packages. All need cheats (level 2).
 * <p>
 * Names say what kind of thing a command is about and which one, so they stay clear as more bosses and places are
 * added: {@code goto <place>} (with {@code goto biome <name>} for the Dross's biomes and {@code goto lair <boss>} for
 * the bosses' lairs), {@code showcase <kind> [<boss>]}, {@code boss <action> <boss>}, {@code trader <action>},
 * {@code quest <action>}, {@code siege <action>}.
 * <ul>
 *   <li>{@code /dross goto cathedral}: teleports you in front of the castle's portal frame (the Fallen Cathedral, made
 *       with its land: its chunks are loaded, the first time generated, before you land), facing it. In a world with no
 *       portal site (a superflat world's own list of structures leaves it out) it fails and says so.</li>
 *   <li>{@code /dross goto hub}: teleports you to the hub in the Dross (portal area's {@link DrossHub}).</li>
 *   <li>{@code /dross goto biome silverwood_forest|cinder_wastes|blightwood|rimefall|gravecrags}: teleports
 *       you to the nearest place of that Dross biome, on safe ground and never on or right by the hub: searching from
 *       where you stand if you're in the Dross, otherwise from the hub ({@link GotoBiome}; finding the biome is the
 *       dimension area's {@code DrossBiomes}, safe ground the portal area's {@code DrossTeleporter.findSafeSpot}). It
 *       never lands in or by the Cinder Colossus's lair either.</li>
 *   <li>{@code /dross goto lair colossus}: teleports you to the entrance of the nearest Cinder Colossus lair (one in
 *       every group of 3 Cinder Wastes patches; nearest to you if you're in the Dross, otherwise to the hub), facing into
 *       its cave mouth, and says whether the Colossus will rise when you walk in, is awake, or has been beaten (for good)
 *       ({@link GotoLair}; the lairs are the boss area's {@code ColossusLair}). A lair is only built when someone first
 *       comes near: if the nearest isn't built yet, it says so, builds it, and takes you there once it's ready.</li>
 *   <li>{@code /dross goto lair ratking}: teleports you into the nearest rat cave, the Rat King's home at the end of a
 *       sewer under Blightwood (nearest to you if you're in the Dross, otherwise to the hub), onto its arrival spot at the
 *       end of a tunnel leading in, facing his nest, and says whether he's asleep there, awake, or beaten (for good)
 *       ({@link GotoLair#ratKing}; the caves are the dimension area's {@code RatCaves}, his home the boss area's
 *       {@code RatKingLair}). It fails if no rat cave is found.</li>
 *   <li>{@code /dross goto sewer}: teleports you to the foot of a pipe of the nearest regular sewer under Blightwood
 *       (nearest to you if you're in the Dross, otherwise to the hub), facing the pipe, on safe ground ({@link GotoSewer};
 *       the sewers are the dimension area's {@code Sewers}). It fails if no sewer is found.</li>
 *   <li>{@code /dross goto lake}: teleports you to the shore of the nearest of Rimefall's big frozen lakes, facing it
 *       ({@link GotoLake}; the lakes are the dimension area's {@code RimefallAreas}).</li>
 *   <li>{@code /dross goto trader}: teleports you to the Dross trader. {@code /dross trader sendhome}: sends him home.
 *       From the villager area ({@link TraderCommands}).</li>
 *   <li>{@code /dross quest status|reset|complete}: shows, clears or finishes your quest progress.
 *       From the quest area ({@link QuestCommands}).</li>
 *   <li>{@code /dross siege status|reset|break}: the Fallen Cathedral's siege (its five knights and the barrier that keeps
 *       players out until they're dead): shows it, starts it again (its knights back the next time a player is near), or
 *       breaks it at once ({@link SiegeCommands}; the siege is {@code world/CathedralSiege}).</li>
 *   <li>{@code /dross showcase boss_designs colossus}: spawns one frozen Cinder Colossus per design in a row in front
 *       of you, dormant in their rock shells, each with a numbered sign;
 *       {@code /dross showcase boss_designs colossus dormant|erupt|erupted|break|core|die|walk|idle} switches them
 *       between their three stages and replays the eruption, the shell breaking and the death ({@link GolemShowcase};
 *       the designs are the boss area's {@code GolemDesigns}).</li>
 *   <li>{@code /dross showcase boss_designs ratking}: spawns one frozen Rat King per design in a row in front of
 *       you, each with a numbered sign; {@code /dross showcase boss_designs ratking
 *       sleep|wake|idle|walk|burrow|popup|rage|die} plays one of their animations ({@link RatKingShowcase}; the designs
 *       are the boss area's {@code RatKingDesigns}).</li>
 *   <li>{@code /dross showcase boss_designs rimefall}: builds a snowy gallery in front of you with the 22 Rimefall boss
 *       candidates (frozen models of the Ice Necromancer's possible servants), each with a numbered sign, and lists them
 *       in chat with a button that takes you to each ({@link RimefallShowcase}; the designs are the boss area's
 *       {@code RimefallDesigns}).</li>
 *   <li>{@code /dross showcase boss_designs cinder_wastes}, {@code ... emberdactyl} and {@code /dross showcase
 *       cinder_mobs}: galleries of the boss area's fire candidates (the fire servants; the Emberdactyl's looks with its
 *       volcano going up behind them; the Cinder Wastes' mobs), with [go] buttons ({@link FireShowcase}).</li>
 *   <li>{@code /dross showcase rats}: spawns the Rat King's rats in a row in front of you, each on a pedestal with a
 *       sign: the Plague Rat, then the Plague Ravager (the enraged breed); {@code /dross showcase rats idle|run}
 *       switches their animation ({@link RatShowcase}; the designs are the boss area's {@code RatDesigns}).</li>
 *   <li>{@code /dross showcase boss_sounds ratking}: lists every Rat King and rat sound in chat, each with a button
 *       that plays it ({@link RatSoundShowcase}; the list is the boss area's {@code RatKingSounds}).
 *       {@code /dross showcase boss_sounds huntsman} lists the Huntsman's and the Alpha Moose's sound options, a
 *       button for each version ({@link HuntsmanSoundShowcase}; the boss area's {@code HuntsmanSounds}).</li>
 *   <li>{@code /dross showcase boss_sounds knights}: every sound of the ten elemental knights, knight by knight,
 *       a button for each ({@link KnightSoundShowcase}; the boss area's {@code KnightSounds}, all original).</li>
 *   <li>{@code /dross showcase boss_sounds trickster}: every sound of the Lord of the Flock and his Plague Crows (his
 *       laugh in four versions to pick from), a button for each version ({@link TricksterSoundShowcase}; the boss
 *       area's {@code TricksterSounds}, all original).</li>
 *   <li>{@code /dross showcase rimefall_mobs}: Rimefall's animals in a row in front of you (Rimehorns, moose, a Pond
 *       Skater), frozen, with signs; {@code /dross showcase rimefall_mobs idle|walk|run|charge|eat|attack} plays their
 *       animations ({@link RimefallMobShowcase}). {@code /dross showcase mob_sounds rimefall} lists their sounds with
 *       play buttons ({@link RimefallMobSoundShowcase}; the boss area's {@code RimefallMobSounds}).</li>
 *   <li>{@code /dross showcase boss_designs huntsman [<animation>]}: the Huntsman riding his Alpha Moose, on foot,
 *       and the moose alone, frozen, playing the animation clicked ({@link HuntsmanShowcase}).</li>
 *   <li>{@code /dross showcase frostfolk_villages}: builds the village designs and the Huntsman's two ahead
 *       of you, one a tick, with [go] buttons ({@link HunterVillageShowcase}).</li>
 *   <li>{@code /dross showcase frostfolk_igloos}: builds every igloo template (homes, work igloos, halls, extras,
 *       the Huntsman's lodge and barn) and every decoration ahead of you, one a tick, with numbered signs and [go]
 *       buttons, for the user to pick from ({@link HunterIglooShowcase}).</li>
 *   <li>{@code /dross showcase bossbars huntsman [angry]}: shows the Huntsman's boss bars (the user's picks) on your
 *       screen for a minute, draining and filling (the fight's three bars, or the two angry looks), with a chat button
 *       for the other set ({@link HuntsmanBarShowcase}).</li>
 *   <li>{@code /dross showcase bossbars emberdactyl}: shows the Emberdactyl's boss bar (the user's pick, the Winged
 *       Volcano) on your screen for a minute, draining and filling: the adult's look over its young reborn's
 *       ({@link EmberdactylBarShowcase}).</li>
 *   <li>{@code /dross showcase bossbars trickster}: shows the Lord of the Flock's boss bar on your screen for a minute,
 *       draining and filling: his three stages' looks, one over another ({@link TricksterBarShowcase}).</li>
 *   <li>{@code /dross showcase trophies colossus}: places the 5 Cinder Colossus trophy designs in a row in front of
 *       you, each on a pedestal facing you with a sign giving its number and name ({@link TrophyShowcase}; the designs
 *       are the boss area's {@code ColossusTrophies}).</li>
 *   <li>{@code /dross showcase trophies ratking}: places the 5 Rat King trophy designs the same way
 *       ({@link TrophyShowcase#placeRatKingTrophies}; the designs are the boss area's {@code RatKingTrophies}).</li>
 *   <li>{@code /dross showcase trophies huntsman}: places the 5 Huntsman trophy designs the same way
 *       ({@link TrophyShowcase#placeHuntsmanTrophies}; the designs are the boss area's {@code HuntsmanTrophies}).</li>
 *   <li>{@code /dross showcase trophies emberdactyl}: places the 5 Emberdactyl trophy designs the same way
 *       ({@link TrophyShowcase#placeEmberdactylTrophies}; the designs are the boss area's {@code EmberdactylTrophies}).</li>
 *   <li>{@code /dross showcase hub_camps}: the Shattered Spire three times in a row ahead of you, each with one of the
 *       survivors' camp designs at its steps ({@link HubCampShowcase}).</li>
 *   <li>{@code /dross showcase oracle_spell}: the Blind Oracle's spell, cast by the nearest Oracle (or from the ground
 *       ahead) towards where you look ({@code ... oracle_spell medium}: the quick one for a boss's home);
 *       {@code /dross showcase barrier_fall}: a stretch of a land's barrier falling in
 *       front of you ({@link OracleSpellShowcase}). Neither changes your quest.</li>
 *   <li>{@code /dross boss summon colossus}: summons a fighting Cinder Colossus in front of you, facing you (not on
 *       Peaceful). From the boss area ({@link BossCommands#summonColossus}).</li>
 *   <li>{@code /dross boss arena colossus}: builds the placeholder Colossus arena round you, with a chat button that
 *       summons the Colossus. From the boss area ({@link BossCommands#buildArena}; the arena itself is
 *       {@code BossArena}). The button runs {@link BossCommands#SUMMON_COMMAND}, so the {@code boss summon colossus}
 *       path must match it exactly.</li>
 *   <li>{@code /dross boss summon ratking}: summons a fighting Rat King in front of you, asleep, facing you (not on
 *       Peaceful); {@code /dross boss arena ratking} builds his placeholder arena (a round dirt and coarse dirt floor)
 *       round you, with a chat button that summons him. From the boss area ({@link BossCommands#summonRatKing},
 *       {@link BossCommands#buildRatKingArena}). The button runs {@link BossCommands#SUMMON_RAT_KING_COMMAND}, so the
 *       {@code boss summon ratking} path must match it exactly.</li>
 *   <li>{@code /dross boss summon huntsman}: the Huntsman rides in on his Alpha Moose in front of you, facing you, calm
 *       until one of them is hit (not on Peaceful); {@code /dross boss arena huntsman} builds his basic arena (a round
 *       floor of snow and packed ice with lantern posts) round you, with a chat button that summons him. From the boss
 *       area ({@link BossCommands#summonHuntsman}, {@link BossCommands#buildHuntsmanArena}). The button runs
 *       {@link BossCommands#SUMMON_HUNTSMAN_COMMAND}, so the {@code boss summon huntsman} path must match it exactly.</li>
 *   <li>{@code /dross boss arena bedrock [teams]}: builds a test arena for any boss round you: bedrock walled in,
 *       roofed and lit with glowstone, where nothing spawns by itself, divided into a section for each of 1 to 5 teams,
 *       with a summon button for each boss ({@link BossCommands#buildBedrockArena}); {@code ... bedrock open|close}
 *       opens or closes the walls between its sections ({@link BossCommands#bedrockWalls}); {@code ... bedrock team_up}
 *       puts everyone in each section on its team ({@link BossCommands#bedrockTeamUp}). The arena's buttons run
 *       {@code BossCommands.BEDROCK_*_COMMAND}, so keep those paths as they are.</li>
 *   <li>{@code /dross rage team <targets> <team>}: puts any players and mobs (a selector: {@code @s}, a name,
 *       {@code @e[...]}) on one of the Rage Wand's teams; {@code /dross rage clear <targets>} takes them off. From the
 *       boss area ({@link RageCommands}).</li>
 * </ul>
 * A future boss adds one literal under {@code showcase boss_designs}, {@code showcase boss_sounds},
 * {@code showcase trophies}, {@code boss summon}
 * and {@code boss arena} (and, once it has a lair, under {@code goto lair}); a future place adds one under
 * {@code goto}. A future Dross biome gets its {@code goto biome <name>} by itself: there's one literal per biome in
 * {@code DrossBiomes.ALL}, named by {@code DrossBiomes.name} (its id without {@code dross:}). Plain
 * {@code goto biome} and {@code goto lair} aren't commands.
 * <p>
 * The boss-design, rat and trophy showcases and the boss commands use the command's position, rotation and
 * dimension, so they also work from the server console and command blocks (for example {@code execute in
 * minecraft:overworld positioned 0 -60 0 rotated 0 0 run dross showcase trophies colossus}).
 */
@EventBusSubscriber(modid = Dross.MODID)
public final class DrossCommand
{
    /** What {@code /dross goto cathedral} says (as a failure) in a world with no portal site (a superflat world's). */
    public static final String SITE_NOT_PLACED = "This world has no Dross portal site (its Overworld doesn't make one, as in a superflat world).";
    /** How far in front of (or behind) the frame the player is put, best first. */
    private static final int[] STAND_DISTANCES = {3, 2, 4, 1, 5};
    /** Height steps tried at each spot (relative to the frame's bottom row), best first. */
    private static final int[] STAND_HEIGHTS = {0, 1, -1, 2, -2};

    @SubscribeEvent
    public static void onRegisterCommands(RegisterCommandsEvent event)
    {
        register(event.getDispatcher());
    }

    public static void register(CommandDispatcher<CommandSourceStack> dispatcher)
    {
        dispatcher.register(Commands.literal("dross")
                // Teleports to places: goto <place>.
                .then(Commands.literal("goto")
                        .requires(source -> source.hasPermission(2))
                        .then(Commands.literal("cathedral").executes(DrossCommand::teleportToSite))
                        // Portal area's hub (the logic lives in DrossHub).
                        .then(Commands.literal("hub").executes(DrossCommand::teleportToHub))
                        // Villager area's trader (the logic lives in TraderCommands).
                        .then(Commands.literal("trader").executes(TraderCommands::teleportToTrader))
                        // The Dross's biomes: goto biome <name>, one literal per biome (the logic lives in GotoBiome).
                        .then(biomeGoto())
                        // The bosses' lairs: goto lair <boss>, one literal per boss with a lair (the logic lives in
                        // GotoLair; the lairs themselves are the boss area's ColossusLair and RatKingLair).
                        .then(Commands.literal("lair")
                                .then(Commands.literal("colossus").executes(context -> GotoLair.colossus(context.getSource())))
                                .then(Commands.literal("ratking").executes(context -> GotoLair.ratKing(context.getSource())))
                                // the nearest Emberdactyl volcano, its home in the Cinder Wastes (GotoVolcano)
                                .then(Commands.literal("emberdactyl").executes(context -> GotoVolcano.emberdactyl(context.getSource())))
                                // the nearest Huntsman's village, his home in Rimefall (GotoVillage)
                                .then(Commands.literal("huntsman").executes(context -> GotoVillage.huntsman(context.getSource())))
                                // the nearest Rotting Field, the Lord of the Flock's home in Blightwood (TricksterFieldCommands)
                                .then(Commands.literal("trickster").executes(context -> TricksterFieldCommands.gotoLair(context.getSource()))))
                        // The nearest hunter village in Rimefall, either kind; with x z, the one nearest that spot
                        // (the locate list's [go] buttons). The logic lives in GotoVillage.
                        .then(Commands.literal("village").executes(context -> GotoVillage.nearest(context.getSource()))
                                .then(Commands.argument("x", IntegerArgumentType.integer())
                                        .then(Commands.argument("z", IntegerArgumentType.integer())
                                                .executes(context -> GotoVillage.nearestTo(context.getSource(),
                                                        IntegerArgumentType.getInteger(context, "x"),
                                                        IntegerArgumentType.getInteger(context, "z"))))))
                        // The nearest regular sewer under Blightwood (the logic lives in GotoSewer; the sewers are the
                        // dimension area's).
                        .then(Commands.literal("sewer").executes(context -> GotoSewer.teleport(context.getSource())))
                        // The nearest of Rimefall's big frozen lakes (the logic lives in GotoLake; the lakes are the
                        // dimension area's RimefallAreas).
                        .then(Commands.literal("lake").executes(context -> GotoLake.teleport(context.getSource())))
                        // The nearest hermit crab cave in the Cinder Wastes (the logic lives in GotoHermitCave; the
                        // caves are the boss area's HermitCaveSites).
                        .then(Commands.literal("hermit_cave").executes(context -> GotoHermitCave.teleport(context.getSource())))
                        // The elemental knights' ruins in the Overworld: the nearest (of an element), or the one nearest a
                        // spot (the locate list's [go] buttons). The logic lives in GotoRuin; the ruins are the boss area's.
                        .then(ruinGoto()))
                // Villager area's test commands: trader <action> (the logic lives in TraderCommands).
                .then(Commands.literal("trader")
                        .requires(source -> source.hasPermission(2))
                        .then(Commands.literal("sendhome").executes(TraderCommands::sendTraderHome)))
                // Quest area's test commands: quest <action> (the logic lives in QuestCommands).
                .then(Commands.literal("quest")
                        .requires(source -> source.hasPermission(2))
                        .then(Commands.literal("status").executes(QuestCommands::status))
                        .then(Commands.literal("reset").executes(QuestCommands::reset))
                        .then(Commands.literal("complete").executes(QuestCommands::complete))
                        // The Oracle's quest line: finish the step you're on, or jump to a quest.
                        .then(Commands.literal("skip").executes(QuestCommands::skip))
                        .then(Commands.literal("set").then(Commands.argument(QuestCommands.QUEST_ARGUMENT,
                                        StringArgumentType.word())
                                .suggests(QuestCommands::suggestQuests).executes(QuestCommands::set))))
                // The Fallen Cathedral's siege (its five knights and its barrier): siege <action> (the logic lives in
                // world/CathedralSiege; SiegeCommands).
                .then(Commands.literal("siege")
                        .requires(source -> source.hasPermission(2))
                        .then(Commands.literal("status").executes(SiegeCommands::status))
                        .then(Commands.literal("reset").executes(SiegeCommands::reset))
                        .then(Commands.literal("break").executes(SiegeCommands::breakSiege)))
                // Test showcases that build things side by side to compare them: showcase <kind> [<boss>]
                // (the logic lives in GolemShowcase, RatKingShowcase, RimefallShowcase, RatShowcase, RatSoundShowcase and
                // TrophyShowcase).
                .then(Commands.literal("showcase")
                        .requires(source -> source.hasPermission(2))
                        // Boss area's designs, one literal per boss.
                        // Boss area's designs, one literal per boss (bossDesignShowcases).
                        .then(bossDesignShowcases())
                        // Boss area's Rat King's rats (regular and enraged), with their controls (RatShowcase).
                        .then(ratShowcase())
                        // Boss area's Cinder Wastes mobs: the Pallbearer and the Cinder Hermit's eight shells (FireShowcase).
                        .then(cinderMobShowcase())
                        // Boss area's Silverwood Giant, its three looks, with their animations (SilverwoodGiantShowcase).
                        .then(silverwoodGiantShowcase())
                        // Boss area's Lord of the Flock: his animations, frozen, and his Plague Crows (TricksterAnimShowcase).
                        .then(Commands.literal("boss_animations").then(TricksterAnimShowcase.bossCommand()))
                        .then(TricksterAnimShowcase.crowCommand())
                        // Boss area's Rimefall animals (Rimehorns, moose, a Pond Skater), with their controls
                        // (RimefallMobShowcase), and their sounds (RimefallMobSoundShowcase).
                        .then(rimefallMobShowcase())
                        .then(Commands.literal("mob_sounds")
                                .then(Commands.literal("rimefall").executes(RimefallMobSoundShowcase::list))
                                // The Cinder Wastes' mobs' sounds (FireSoundShowcase).
                                .then(Commands.literal("cinder_wastes").executes(FireSoundShowcase::cinderMobs)))
                        // Boss area's sounds, one literal per boss (RatSoundShowcase, HuntsmanSoundShowcase).
                        .then(Commands.literal("boss_sounds")
                                .then(Commands.literal("ratking").executes(RatSoundShowcase::list))
                                .then(Commands.literal("huntsman").executes(HuntsmanSoundShowcase::list))
                                .then(Commands.literal("emberdactyl").executes(FireSoundShowcase::emberdactyl))
                                // the ten elemental knights' sounds (boss area's KnightSounds)
                                .then(Commands.literal("knights").executes(KnightSoundShowcase::list))
                                // the Lord of the Flock's and his Plague Crows' sounds (boss area's TricksterSounds)
                                .then(Commands.literal("trickster").executes(TricksterSoundShowcase::list)))
                        // Boss area's trophies, one literal per boss.
                        .then(Commands.literal("trophies")
                                .then(Commands.literal("colossus").executes(TrophyShowcase::placeColossusTrophies))
                                .then(Commands.literal("ratking").executes(TrophyShowcase::placeRatKingTrophies))
                                .then(Commands.literal("huntsman").executes(TrophyShowcase::placeHuntsmanTrophies))
                                .then(Commands.literal("emberdactyl").executes(TrophyShowcase::placeEmberdactylTrophies))
                                .then(Commands.literal("trickster").executes(TrophyShowcase::placeTricksterTrophies)))
                        // Boss area's boss bars, one literal per boss (HuntsmanBarShowcase).
                        .then(Commands.literal("bossbars")
                                .then(huntsmanBarShowcase())
                                .then(emberdactylBarShowcase())
                                // the Lord of the Flock's three stage bars (boss area's TricksterBarShowcase)
                                .then(Commands.literal("trickster").executes(context -> TricksterBarShowcase.show(context.getSource()))))
                        // Boss area's hunter villages (ten designs and the Huntsman's lodge; HunterVillageShowcase).
                        .then(Commands.literal("frostfolk_villages").executes(HunterVillageShowcase::run))
                        // Boss area's Frostfolk igloos and decorations, one template each (HunterIglooShowcase).
                        .then(Commands.literal("frostfolk_igloos").executes(HunterIglooShowcase::run))
                        // Boss area's Frostfolk, Rimefall's villagers, one of each calling (FrostfolkShowcase).
                        .then(frostfolkShowcase())
                        // Boss area's hermit crab caves, the Cinder Hermit's dens (HermitCaveShowcase).
                        .then(Commands.literal("hermit_caves").executes(HermitCaveShowcase::run))
                        // The Lord of the Flock's Rotting Field built in front of you, him frozen on his post
                        // (TricksterFieldCommands; the boss area's boss/trickster/home).
                        .then(Commands.literal("trickster_field").executes(context -> TricksterFieldCommands.showcase(context.getSource())))
                        // The survivors' camp designs at the Shattered Spire's steps (HubCampShowcase).
                        .then(Commands.literal("hub_camps").executes(HubCampShowcase::run))
                        // The Blind Oracle's spell and a barrier falling, on show (OracleSpellShowcase; quest area's
                        // OracleSpell).
                        .then(Commands.literal("oracle_spell").executes(OracleSpellShowcase::spell)
                                .then(Commands.literal("big").executes(OracleSpellShowcase::spell))
                                .then(Commands.literal("medium").executes(OracleSpellShowcase::medium)))
                        .then(Commands.literal("barrier_fall").executes(OracleSpellShowcase::barrierFall))
                        .then(Commands.literal("hub_camps").executes(HubCampShowcase::run))
                        // Boss area's elemental knights, two of each element to guard a broken portal in the
                        // Overworld, element by element round broken portals (KnightShowcase).
                        .then(knightShowcase())
                        // Boss area's knight ruin candidates, three for each element, their knights on guard
                        // (KnightRuinShowcase).
                        .then(KnightRuinShowcase.command()))
                // A test tool for now (the user's "temporary command", October 23, 2026): locate villages lists the 5
                // nearest hunter villages in Rimefall with [go] buttons (the logic lives in GotoVillage).
                .then(Commands.literal("locate")
                        .requires(source -> source.hasPermission(2))
                        .then(Commands.literal("villages").executes(context -> GotoVillage.locate(context.getSource())))
                        // the nearest knight ruins in the Overworld with [go] buttons (GotoRuin)
                        .then(Commands.literal("ruins").executes(context -> GotoRuin.locate(context.getSource()))))
                // Boss area's test commands: boss <action> <boss> (the logic lives in BossCommands). The arena's chat
                // buttons run BossCommands.SUMMON_COMMAND ("/dross boss summon colossus") and SUMMON_RAT_KING_COMMAND
                // ("/dross boss summon ratking"), so keep those paths exactly as they are.
                .then(Commands.literal("boss")
                        .requires(source -> source.hasPermission(2))
                        .then(Commands.literal("summon")
                                .then(Commands.literal("colossus")
                                        .executes(context -> BossCommands.summonColossus(context.getSource())))
                                .then(Commands.literal("ratking")
                                        .executes(context -> BossCommands.summonRatKing(context.getSource())))
                                .then(Commands.literal("huntsman")
                                        .executes(context -> BossCommands.summonHuntsman(context.getSource())))
                                .then(Commands.literal("emberdactyl")
                                        .executes(context -> EmberCommands.summonAdult(context.getSource())))
                                // the Lord of the Flock (boss area's BossCommands.summonTrickster)
                                .then(Commands.literal("trickster")
                                        .executes(context -> BossCommands.summonTrickster(context.getSource())))
                                .then(Commands.literal("emberyoung")
                                        .executes(context -> EmberCommands.summonYoung(context.getSource()))))
                        .then(Commands.literal("arena")
                                .then(Commands.literal("colossus")
                                        .executes(context -> BossCommands.buildArena(context.getSource())))
                                .then(Commands.literal("ratking")
                                        .executes(context -> BossCommands.buildRatKingArena(context.getSource())))
                                .then(Commands.literal("huntsman")
                                        .executes(context -> BossCommands.buildHuntsmanArena(context.getSource())))
                                .then(Commands.literal("bedrock")
                                        .executes(context -> BossCommands.buildBedrockArena(context.getSource(), 1))
                                        .then(Commands.argument("teams", IntegerArgumentType.integer(1, BedrockArena.MAX_TEAMS))
                                                .executes(context -> BossCommands.buildBedrockArena(context.getSource(),
                                                        IntegerArgumentType.getInteger(context, "teams"))))
                                        .then(Commands.literal("open")
                                                .executes(context -> BossCommands.bedrockWalls(context.getSource(), true)))
                                        .then(Commands.literal("close")
                                                .executes(context -> BossCommands.bedrockWalls(context.getSource(), false)))
                                        .then(Commands.literal("team_up")
                                                .executes(context -> BossCommands.bedrockTeamUp(context.getSource()))))
                                .then(Commands.literal("emberdactyl")
                                        .executes(context -> EmberCommands.buildArena(context.getSource())))
                                // the Rotting Field with a real dormant Lord of the Flock on his post (never locked)
                                .then(Commands.literal("trickster")
                                        .executes(context -> TricksterFieldCommands.arena(context.getSource())))))
                // Health tags over the Dross's bosses, for this player only, off by default (the boss area's
                // BossHealthTags); no cheats needed: it shows nothing the boss bar doesn't.
                .then(Commands.literal("health_tags")
                        .executes(context -> com.reg21meme.dross.boss.BossHealthTags.status(context.getSource()))
                        .then(Commands.literal("on").executes(context ->
                                com.reg21meme.dross.boss.BossHealthTags.set(context.getSource(), true)))
                        .then(Commands.literal("off").executes(context ->
                                com.reg21meme.dross.boss.BossHealthTags.set(context.getSource(), false))))
                // The Rage Wand's teams by command: rage team <targets> <team>, rage clear <targets> (the logic lives in
                // the boss area's RageCommands).
                .then(Commands.literal("rage")
                        .requires(source -> source.hasPermission(2))
                        .then(Commands.literal("team")
                                .then(rageTeams(Commands.argument("targets", EntityArgument.entities()))))
                        .then(Commands.literal("clear")
                                .then(Commands.argument("targets", EntityArgument.entities())
                                        .executes(context -> RageCommands.clear(context.getSource(),
                                                EntityArgument.getEntities(context, "targets")))))));
    }

    /** {@code ... <targets> <team>}: one literal per Rage Wand team (blue, red, green, yellow, purple), so they tab-complete. */
    private static com.mojang.brigadier.builder.ArgumentBuilder<CommandSourceStack, ?> rageTeams(
            com.mojang.brigadier.builder.RequiredArgumentBuilder<CommandSourceStack, ?> targets)
    {
        for (RageTeam team : RageTeam.values())
        {
            targets.then(Commands.literal(team.id()).executes(context -> RageCommands.team(context.getSource(),
                    EntityArgument.getEntities(context, "targets"), team)));
        }
        return targets;
    }

    /**
     * {@code /dross showcase boss_designs <boss>}: the boss area's designs, one literal per boss. The Rimefall statues'
     * and the fire servants' galleries only where their models are (the released jar leaves them out:
     * {@link ShowcaseOnly}).
     */
    private static LiteralArgumentBuilder<CommandSourceStack> bossDesignShowcases()
    {
        LiteralArgumentBuilder<CommandSourceStack> designs = Commands.literal("boss_designs")
                .then(colossusDesignShowcase())
                .then(ratKingDesignShowcase());
        if (ShowcaseOnly.rimefallStatues())
        {
            // The Rimefall boss candidates (frozen models in a gallery; RimefallShowcase).
            designs.then(Commands.literal("rimefall").executes(RimefallShowcase::buildGallery));
        }
        if (ShowcaseOnly.fireServants())
        {
            // The fire servant candidates (fifteen bosses, each with its variations behind it; FireShowcase).
            designs.then(Commands.literal("cinder_wastes").executes(FireShowcase::buildGallery));
        }
        if (ShowcaseOnly.blightCandidates())
        {
            // The Blightwood candidates (fifteen bosses and five regular mobs, frozen; BlightShowcase).
            designs.then(Commands.literal("blightwood").executes(BlightShowcase::buildGallery));
        }
        if (ShowcaseOnly.tricksterCandidates())
        {
            // The trickster candidates (Blightwood's trickster: the boss's looks and the regular mobs kept, frozen in
            // a dead field; TricksterShowcase).
            designs.then(Commands.literal("trickster").executes(TricksterShowcase::buildGallery));
        }
        if (ShowcaseOnly.knightCandidates())
        {
            // The elemental knights' design candidates, element by element (KnightShowcase; since November 18, 2026
            // /dross showcase knights shows the ten real knights).
            designs.then(Commands.literal("knights").executes(KnightShowcase::buildGallery));
        }
        // The Emberdactyl's looks (the adult, its young, its eggs) and its volcano (FireShowcase, with the boss area's
        // EmberVolcano), and their animations; the Huntsman and his Alpha Moose and theirs (HuntsmanShowcase).
        return designs.then(emberdactylShowcase()).then(huntsmanDesignShowcase());
    }

    /**
     * {@code /dross showcase knights}: the elemental knights' gallery ({@link KnightShowcase}); only where their models are
     * (the released jar leaves them out: {@link ShowcaseOnly}).
     */
    /** goto ruin [fire|ice|poison|thunder|earth] and goto ruin <x> <z> (GotoRuin). */
    private static LiteralArgumentBuilder<CommandSourceStack> ruinGoto()
    {
        LiteralArgumentBuilder<CommandSourceStack> ruin = Commands.literal("ruin").executes(context -> GotoRuin.nearest(context.getSource(), null));
        for (com.reg21meme.dross.boss.knight.KnightKind.Element element : com.reg21meme.dross.boss.knight.KnightKind.Element.values())
        {
            ruin.then(Commands.literal(element.name().toLowerCase(java.util.Locale.ROOT))
                    .executes(context -> GotoRuin.nearest(context.getSource(), element)));
        }
        return ruin.then(Commands.argument("x", IntegerArgumentType.integer())
                .then(Commands.argument("z", IntegerArgumentType.integer())
                        .executes(context -> GotoRuin.at(context.getSource(), IntegerArgumentType.getInteger(context, "x"),
                                IntegerArgumentType.getInteger(context, "z")))));
    }
    private static LiteralArgumentBuilder<CommandSourceStack> knightShowcase()
    {
        // the ten real knights on show (the user, November 18, 2026), and buttons that make them play their moves
        return Commands.literal("knights").executes(KnightShowcase::buildKnights)
                .then(Commands.argument("animation", com.mojang.brigadier.arguments.StringArgumentType.word())
                        .suggests((c, b) -> net.minecraft.commands.SharedSuggestionProvider.suggest(new String[] {"idle", "walk", "move1", "move2"}, b))
                        .executes(c -> KnightRuinShowcase.play(c,
                                com.mojang.brigadier.arguments.StringArgumentType.getString(c, "animation"))));
    }

    /**
     * {@code /dross goto biome <name>}: one literal per Dross biome ({@code silverwood_forest}, {@code cinder_wastes},
     * {@code blightwood}, {@code rimefall}, {@code gravecrags}), so they tab-complete. Plain
     * {@code /dross goto biome} isn't a command.
     */
    private static LiteralArgumentBuilder<CommandSourceStack> biomeGoto()
    {
        LiteralArgumentBuilder<CommandSourceStack> biome = Commands.literal("biome");
        for (ResourceKey<Biome> key : DrossBiomes.ALL)
        {
            biome.then(Commands.literal(DrossBiomes.name(key)).executes(context -> GotoBiome.teleport(context.getSource(), key)));
        }
        return biome;
    }

    /**
     * {@code /dross showcase boss_designs emberdactyl}: the Emberdactyl's gallery and its volcano;
     * {@code ... emberdactyl <animation>} plays one of the adult's and the young's animations on them (one literal each;
     * {@link FireShowcase}).
     */
    private static LiteralArgumentBuilder<CommandSourceStack> emberdactylShowcase()
    {
        LiteralArgumentBuilder<CommandSourceStack> node = Commands.literal("emberdactyl")
                .executes(FireShowcase::buildEmberdactyl);
        for (String name : FireShowcase.emberdactylAnimations())
        {
            node.then(Commands.literal(name).executes(context -> FireShowcase.playEmberdactyl(context, name)));
        }
        return node;
    }

    /**
     * {@code /dross showcase cinder_mobs}: the Cinder Wastes' mobs (the Pallbearer, the Cinder Hermit in its eight
     * shells); {@code ... cinder_mobs <animation>} plays one of their animations (one literal each; {@link FireShowcase}).
     */
    /**
     * {@code /dross showcase silverwood_giants}: the Silverwood Giant's three looks, frozen in a row on Silvermoss;
     * {@code ... silverwood_giants <animation>} plays one of its animations on all of them (one literal each;
     * {@link SilverwoodGiantShowcase}).
     */
    private static LiteralArgumentBuilder<CommandSourceStack> silverwoodGiantShowcase()
    {
        LiteralArgumentBuilder<CommandSourceStack> node = Commands.literal("silverwood_giants")
                .executes(SilverwoodGiantShowcase::spawnGiants);
        for (String name : SilverwoodGiantShowcase.animations())
        {
            node.then(Commands.literal(name).executes(context -> SilverwoodGiantShowcase.play(context, name)));
        }
        return node;
    }

    private static LiteralArgumentBuilder<CommandSourceStack> cinderMobShowcase()
    {
        LiteralArgumentBuilder<CommandSourceStack> node = Commands.literal("cinder_mobs")
                .executes(FireShowcase::buildCinderMobs);
        for (String name : FireShowcase.cinderMobAnimations())
        {
            node.then(Commands.literal(name).executes(context -> FireShowcase.playCinderMobs(context, name)));
        }
        return node;
    }

    /**
     * {@code /dross showcase boss_designs huntsman}: the Huntsman riding his Alpha Moose, on foot, and the moose alone,
     * on show; {@code ... huntsman <animation>} plays one of their animations (one literal each, so they tab-complete;
     * {@link HuntsmanShowcase}).
     */
    private static LiteralArgumentBuilder<CommandSourceStack> huntsmanDesignShowcase()
    {
        LiteralArgumentBuilder<CommandSourceStack> node = Commands.literal("huntsman").executes(HuntsmanShowcase::spawn);
        for (String name : HuntsmanShowcase.names())
        {
            node.then(Commands.literal(name).executes(context -> HuntsmanShowcase.play(context, name)));
        }
        return node;
    }

    /**
     * {@code /dross showcase bossbars huntsman [angry]}: shows the Huntsman's boss bars on your screen, the fight's three
     * or with {@code angry} the two angry looks ({@link HuntsmanBarShowcase}).
     */
    private static LiteralArgumentBuilder<CommandSourceStack> huntsmanBarShowcase()
    {
        return Commands.literal("huntsman")
                .executes(context -> HuntsmanBarShowcase.show(context.getSource(), false))
                .then(Commands.literal("angry")
                        .executes(context -> HuntsmanBarShowcase.show(context.getSource(), true)));
    }

    /**
     * {@code /dross showcase bossbars emberdactyl}: shows the Emberdactyl's boss bar (the user's pick) on your screen
     * for a minute, draining and filling: the adult's look over its young reborn's ({@link EmberdactylBarShowcase}).
     */
    private static LiteralArgumentBuilder<CommandSourceStack> emberdactylBarShowcase()
    {
        return Commands.literal("emberdactyl")
                .executes(context -> EmberdactylBarShowcase.show(context.getSource()));
    }

    /**
     * {@code /dross showcase boss_designs colossus} and its controls ({@code dormant}, {@code erupt}, {@code break},
     * {@code die}...), one per {@link GolemShowcase.Control}.
     */
    private static LiteralArgumentBuilder<CommandSourceStack> colossusDesignShowcase()
    {
        LiteralArgumentBuilder<CommandSourceStack> colossus = Commands.literal("colossus").executes(GolemShowcase::spawnGolems);
        for (GolemShowcase.Control control : GolemShowcase.Control.values())
        {
            colossus.then(Commands.literal(control.word()).executes(context -> GolemShowcase.control(context, control)));
        }
        return colossus;
    }

    /**
     * {@code /dross showcase boss_designs ratking} and its controls ({@code sleep}, {@code wake}, {@code rage},
     * {@code die}...), one per {@link RatKingShowcase.Control}.
     */
    private static LiteralArgumentBuilder<CommandSourceStack> ratKingDesignShowcase()
    {
        LiteralArgumentBuilder<CommandSourceStack> ratking = Commands.literal("ratking").executes(RatKingShowcase::spawnKings);
        for (RatKingShowcase.Control control : RatKingShowcase.Control.values())
        {
            ratking.then(Commands.literal(control.word()).executes(context -> RatKingShowcase.control(context, control)));
        }
        return ratking;
    }

    /**
     * {@code /dross showcase rimefall_mobs} and its controls ({@code idle}, {@code walk}, {@code run}, {@code charge},
     * {@code eat}, {@code attack}), one per {@link RimefallMobShowcase.Control}.
     */
    private static LiteralArgumentBuilder<CommandSourceStack> rimefallMobShowcase()
    {
        LiteralArgumentBuilder<CommandSourceStack> mobs = Commands.literal("rimefall_mobs").executes(RimefallMobShowcase::spawnAnimals);
        for (RimefallMobShowcase.Control control : RimefallMobShowcase.Control.values())
        {
            mobs.then(Commands.literal(control.word()).executes(context -> RimefallMobShowcase.control(context, control)));
        }
        return mobs;
    }

    /** {@code /dross showcase frostfolk} and its controls ({@code idle}, {@code walk}, {@code run}, {@code attack},
     * {@code horn}, {@code talk}: {@code Frostfolk.SHOW}). */
    private static LiteralArgumentBuilder<CommandSourceStack> frostfolkShowcase()
    {
        LiteralArgumentBuilder<CommandSourceStack> folk = Commands.literal("frostfolk").executes(FrostfolkShowcase::run);
        for (String control : Frostfolk.SHOW)
        {
            folk.then(Commands.literal(control).executes(context -> FrostfolkShowcase.control(context, control)));
        }
        return folk;
    }

    /** {@code /dross showcase rats} and its controls ({@code idle}, {@code run}), one per {@link RatShowcase.Control}. */
    private static LiteralArgumentBuilder<CommandSourceStack> ratShowcase()
    {
        LiteralArgumentBuilder<CommandSourceStack> rats = Commands.literal("rats").executes(RatShowcase::spawnRats);
        for (RatShowcase.Control control : RatShowcase.Control.values())
        {
            rats.then(Commands.literal(control.word()).executes(context -> RatShowcase.control(context, control)));
        }
        return rats;
    }

    private static int teleportToHub(CommandContext<CommandSourceStack> context) throws CommandSyntaxException
    {
        CommandSourceStack source = context.getSource();
        ServerPlayer player = source.getPlayerOrException();
        if (!DrossHub.teleportToHub(player))
        {
            source.sendFailure(Component.literal("The Dross dimension isn't loaded, so there's no hub to go to."));
            return 0;
        }
        source.sendSuccess(() -> Component.literal("Teleported to the Dross hub"), true);
        return 1;
    }

    /**
     * Puts the player in front of the frame's opening, facing it. Tries the front side (+Z, or +X for a frame along Z)
     * first, then the back, at a few distances and heights, and uses the first spot with room to stand and solid
     * ground underneath. If there's none, the player stands inside the (unlit) opening.
     */
    private static int teleportToSite(CommandContext<CommandSourceStack> context) throws CommandSyntaxException
    {
        CommandSourceStack source = context.getSource();
        ServerLevel overworld = source.getServer().overworld();
        if (!PortalSite.isPlaced(overworld))
        {
            source.sendFailure(Component.literal(SITE_NOT_PLACED));
            return 0;
        }
        ServerPlayer player = source.getPlayerOrException();
        // The cathedral comes with its land: its chunks are loaded now (the first time, generated, the cathedral with them).
        PortalSite.loadAround(overworld);

        BlockPos frame = PortalSite.getFramePos(overworld);
        Direction.Axis axis = PortalSite.getFrameAxis(overworld);
        boolean alongX = axis == Direction.Axis.X;
        // The opening starts one block along the frame from the corner; its middle is half its width further.
        double along = (alongX ? frame.getX() : frame.getZ()) + 1 + PortalSite.getOpeningWidth(overworld) / 2.0D;
        double across = (alongX ? frame.getZ() : frame.getX()) + 0.5D;

        Vec3 spot = null;
        float yaw = 0.0F;
        search:
        for (int distance : STAND_DISTANCES)
        {
            for (int side : new int[] {1, -1})
            {
                for (int dy : STAND_HEIGHTS)
                {
                    double a = across + side * distance;
                    Vec3 pos = alongX ? new Vec3(along, frame.getY() + dy, a) : new Vec3(a, frame.getY() + dy, along);
                    if (canStand(overworld, player, pos))
                    {
                        spot = pos;
                        yaw = facingFrame(axis, side);
                        break search;
                    }
                }
            }
        }
        if (spot == null)
        {
            // No room around it: stand inside the opening, on the frame's bottom row.
            spot = alongX ? new Vec3(along, frame.getY() + 1, across) : new Vec3(across, frame.getY() + 1, along);
            yaw = facingFrame(axis, 1);
        }

        player.teleportTo(overworld, spot.x, spot.y, spot.z, yaw, 0.0F);
        source.sendSuccess(() -> Component.literal("Teleported to the Dross portal site (frame at "
                + frame.getX() + ", " + frame.getY() + ", " + frame.getZ() + ", along " + axis.getName().toUpperCase() + ")"), true);
        if (CathedralSiege.holds(source.getServer()))
        {
            // (its barrier bounces a player in survival or adventure straight back out, to its great door)
            source.sendSuccess(() -> Component.literal("Its siege holds: its barrier keeps you out (unless you're in creative or "
                    + "spectator mode) until its " + CathedralSiege.GUARDS + " knights fall. /dross siege status"), false);
        }
        return 1;
    }

    /**
     * The yaw that looks at the frame from the given side.
     * Minecraft yaw: 0 = south (+Z), 90 = west (-X), 180 = north (-Z), -90 = east (+X).
     */
    private static float facingFrame(Direction.Axis axis, int side)
    {
        if (axis == Direction.Axis.X)
        {
            return side > 0 ? 180.0F : 0.0F; // on the +Z side look north, on the -Z side look south
        }
        return side > 0 ? 90.0F : -90.0F; // on the +X side look west, on the -X side look east
    }

    /** Room for a standing player, no liquid, and solid ground right under the feet. */
    private static boolean canStand(ServerLevel level, ServerPlayer player, Vec3 pos)
    {
        AABB box = player.getDimensions(Pose.STANDING).makeBoundingBox(pos);
        if (!level.noCollision(box) || level.containsAnyLiquid(box))
        {
            return false;
        }
        AABB floor = new AABB(box.minX, box.minY - 0.5D, box.minZ, box.maxX, box.minY, box.maxZ);
        return !level.noCollision(floor);
    }

    private DrossCommand() {}
}
