package com.reg21meme.dross.registry;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.DrossColors;
import com.reg21meme.dross.boss.frostfolk.FolkRole;
import com.reg21meme.dross.boss.knight.KnightKind;
import com.reg21meme.dross.boss.frostfolk.FrostfolkSpawnEggItem;
import com.reg21meme.dross.boss.huntsman.spear.MoonsilverSpearItem;
import com.reg21meme.dross.boss.huntsman.trophy.HuntsmanTrophyItem;
import com.reg21meme.dross.boss.rage.RageBowItem;
import com.reg21meme.dross.boss.rage.RageWandItem;
import com.reg21meme.dross.boss.ratking.trophy.RatKingTrophyItem;
import com.reg21meme.dross.boss.trophy.ColossusTrophyItem;
import com.reg21meme.dross.portal.PortalOrbItem;
import com.reg21meme.dross.quest.DrossGuideBookItem;
import com.reg21meme.dross.quest.WeatheredLetterItem;
import com.reg21meme.dross.villager.AdminSwordItem;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemNameBlockItem;
import net.neoforged.neoforge.common.DeferredSpawnEggItem;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.minecraft.core.registries.BuiltInRegistries;
import net.neoforged.neoforge.registries.DeferredHolder;

import java.util.Collections;
import java.util.EnumMap;
import java.util.Map;
import net.minecraft.core.registries.Registries;

public final class ModItems
{
    public static final DeferredRegister<Item> ITEMS = DeferredRegister.create(Registries.ITEM, Dross.MODID);

    // Portal area: frame block item, for building test frames in creative (no recipe, so survival can't get it)
    public static final DeferredHolder<Item, Item> DROSS_PORTAL_FRAME = ITEMS.register("dross_portal_frame",
            () -> new BlockItem(ModBlocks.DROSS_PORTAL_FRAME.get(), new Item.Properties()));

    // Portal area: the Portal Orb. Thrown into a Dross frame, it lights the portal (the trader's quest gives it out)
    public static final DeferredHolder<Item, Item> PORTAL_ORB = ITEMS.register("portal_orb", PortalOrbItem::new);

    // Villager area: TESTING ONLY, sold by the Dross trader (see Parked in CLAUDE.md)
    public static final DeferredHolder<Item, Item> ADMIN_SWORD = ITEMS.register("admin_sword", AdminSwordItem::new);

    // Villager area: Dross Trader spawn egg (black with electric blue spots)
    public static final DeferredHolder<Item, Item> DROSS_TRADER_SPAWN_EGG = ITEMS.register("dross_trader_spawn_egg",
            () -> new DeferredSpawnEggItem(ModEntities.TRADER, DrossColors.TRADER_EGG_BASE, DrossColors.TRADER_EGG_SPOTS, new Item.Properties()));

    // Quest area: the Weathered Letter (Nether chest loot, readable, starts the quest)
    public static final DeferredHolder<Item, Item> WEATHERED_LETTER = ITEMS.register("weathered_letter", WeatheredLetterItem::new);

    // Quest area: the Dross Guide Book (given on a player's first arrival in the Dross, readable)
    public static final DeferredHolder<Item, Item> DROSS_GUIDE_BOOK = ITEMS.register("dross_guide_book", DrossGuideBookItem::new);

    // Boss area: Cinder Colossus spawn egg (scorched stone with lava spots); it spawns a fighting Colossus
    public static final DeferredHolder<Item, Item> CINDER_COLOSSUS_SPAWN_EGG = ITEMS.register("cinder_colossus_spawn_egg",
            () -> new DeferredSpawnEggItem(ModEntities.CINDER_COLOSSUS, DrossColors.COLOSSUS_EGG_BASE, DrossColors.COLOSSUS_EGG_SPOTS,
                    new Item.Properties()));

    // Boss area: the Cinder Colossus's minions' spawn eggs (stone grey with dim cracks; dark crust with bright lava)
    public static final DeferredHolder<Item, Item> STONE_GOLEM_SPAWN_EGG = ITEMS.register("stone_golem_spawn_egg",
            () -> new DeferredSpawnEggItem(ModEntities.STONE_GOLEM, DrossColors.STONE_GOLEM_EGG_BASE, DrossColors.STONE_GOLEM_EGG_SPOTS,
                    new Item.Properties()));
    public static final DeferredHolder<Item, Item> LAVA_GOLEM_SPAWN_EGG = ITEMS.register("lava_golem_spawn_egg",
            () -> new DeferredSpawnEggItem(ModEntities.LAVA_GOLEM, DrossColors.LAVA_GOLEM_EGG_BASE, DrossColors.LAVA_GOLEM_EGG_SPOTS,
                    new Item.Properties()));

    // Boss area: the Rat King (he wanders about: his fight isn't built yet)
    public static final DeferredHolder<Item, Item> RAT_KING_SPAWN_EGG = ITEMS.register("rat_king_spawn_egg",
            () -> new DeferredSpawnEggItem(ModEntities.RAT_KING, DrossColors.RAT_KING_EGG_BASE, DrossColors.RAT_KING_EGG_SPOTS,
                    new Item.Properties()));

    // Boss area: the Rat King's rats' spawn eggs, each the user's pick of its kind (the Plague Rat, the Plague Ravager)
    public static final DeferredHolder<Item, Item> RAT_SPAWN_EGG = ITEMS.register("rat_spawn_egg",
            () -> new DeferredSpawnEggItem(ModEntities.RAT, DrossColors.RAT_EGG_BASE, DrossColors.RAT_EGG_SPOTS,
                    new Item.Properties()));
    public static final DeferredHolder<Item, Item> ENRAGED_RAT_SPAWN_EGG = ITEMS.register("enraged_rat_spawn_egg",
            () -> new DeferredSpawnEggItem(ModEntities.ENRAGED_RAT, DrossColors.ENRAGED_RAT_EGG_BASE,
                    DrossColors.ENRAGED_RAT_EGG_SPOTS, new Item.Properties()));

    // Boss area: Rimefall's animals (CLAUDE.md step 14). A Rimehorn egg makes a male or a female at random; used on a
    // grown one (a Rimehorn or a moose) it makes a calf.
    public static final DeferredHolder<Item, Item> RIMEHORN_SPAWN_EGG = ITEMS.register("rimehorn_spawn_egg",
            () -> new DeferredSpawnEggItem(ModEntities.RIMEHORN, DrossColors.RIMEHORN_EGG_BASE, DrossColors.RIMEHORN_EGG_SPOTS,
                    new Item.Properties()));
    public static final DeferredHolder<Item, Item> MOOSE_SPAWN_EGG = ITEMS.register("moose_spawn_egg",
            () -> new DeferredSpawnEggItem(ModEntities.MOOSE, DrossColors.MOOSE_EGG_BASE, DrossColors.MOOSE_EGG_SPOTS,
                    new Item.Properties()));
    public static final DeferredHolder<Item, Item> POND_SKATER_SPAWN_EGG = ITEMS.register("pond_skater_spawn_egg",
            () -> new DeferredSpawnEggItem(ModEntities.POND_SKATER, DrossColors.POND_SKATER_EGG_BASE, DrossColors.POND_SKATER_EGG_SPOTS,
                    new Item.Properties()));
    // Boss area: the Huntsman (he comes riding his Alpha Moose, calm until the first hit)
    public static final DeferredHolder<Item, Item> HUNTSMAN_SPAWN_EGG = ITEMS.register("huntsman_spawn_egg",
            () -> new DeferredSpawnEggItem(ModEntities.HUNTSMAN, DrossColors.HUNTSMAN_EGG_BASE, DrossColors.HUNTSMAN_EGG_SPOTS,
                    new Item.Properties()));
    // Boss area: the Emberdactyl and its young reborn (drawn eggs; until the user picks, option 1 of each: tools/eggs)
    public static final DeferredHolder<Item, Item> EMBERDACTYL_SPAWN_EGG = ITEMS.register("emberdactyl_spawn_egg",
            () -> new DeferredSpawnEggItem(ModEntities.EMBERDACTYL, DrossColors.EMBERDACTYL_EGG_BASE, DrossColors.EMBERDACTYL_EGG_SPOTS,
                    new Item.Properties()));
    public static final DeferredHolder<Item, Item> EMBERYOUNG_SPAWN_EGG = ITEMS.register("emberyoung_spawn_egg",
            () -> new DeferredSpawnEggItem(ModEntities.EMBERYOUNG, DrossColors.EMBERYOUNG_EGG_BASE, DrossColors.EMBERYOUNG_EGG_SPOTS,
                    new Item.Properties()));
    // Boss area: the Cinder Wastes' Pallbearer and Cinder Hermit (one egg for the hermit: each use a random one of its
    // eight shells, all as likely)
    public static final DeferredHolder<Item, Item> PALLBEARER_SPAWN_EGG = ITEMS.register("pallbearer_spawn_egg",
            () -> new DeferredSpawnEggItem(ModEntities.PALLBEARER, DrossColors.PALLBEARER_EGG_BASE, DrossColors.PALLBEARER_EGG_SPOTS,
                    new Item.Properties()));
    public static final DeferredHolder<Item, Item> CINDER_HERMIT_SPAWN_EGG = ITEMS.register("cinder_hermit_spawn_egg",
            () -> new DeferredSpawnEggItem(ModEntities.CINDER_HERMIT, DrossColors.CINDER_HERMIT_EGG_BASE,
                    DrossColors.CINDER_HERMIT_EGG_SPOTS, new Item.Properties()));
    // Boss area: the Silverwood Giant (QUEST_PLAN.md: its look G1, the Boulder-Hurler, until the user picks)
    public static final DeferredHolder<Item, Item> SILVERWOOD_GIANT_SPAWN_EGG = ITEMS.register("silverwood_giant_spawn_egg",
            () -> new DeferredSpawnEggItem(ModEntities.SILVERWOOD_GIANT, DrossColors.SILVERWOOD_GIANT_EGG_BASE,
                    DrossColors.SILVERWOOD_GIANT_EGG_SPOTS, new Item.Properties()));
    // Boss area: the Frostfolk, one egg for each kind (warriors, workers, the elder), each bringing a calling of it at random
    public static final Map<FolkRole.Kind, DeferredHolder<Item, Item>> FROSTFOLK_SPAWN_EGGS = frostfolkEggs();

    private static Map<FolkRole.Kind, DeferredHolder<Item, Item>> frostfolkEggs()
    {
        Map<FolkRole.Kind, DeferredHolder<Item, Item>> eggs = new EnumMap<>(FolkRole.Kind.class);
        for (FolkRole.Kind kind : FolkRole.Kind.values())
        {
            eggs.put(kind, ITEMS.register("frostfolk_" + kind.name().toLowerCase(java.util.Locale.ROOT) + "_spawn_egg",
                    () -> new FrostfolkSpawnEggItem(kind, new Item.Properties())));
        }
        return Collections.unmodifiableMap(eggs);
    }
    // Boss area: the ten elemental knights' spawn eggs (boss/knight/KnightKind), one for each knight
    public static final Map<KnightKind, DeferredHolder<Item, Item>> KNIGHT_SPAWN_EGGS = knightEggs();

    private static Map<KnightKind, DeferredHolder<Item, Item>> knightEggs()
    {
        Map<KnightKind, DeferredHolder<Item, Item>> eggs = new EnumMap<>(KnightKind.class);
        for (KnightKind kind : KnightKind.values())
        {
            eggs.put(kind, ITEMS.register(kind.typeName() + "_spawn_egg",
                    () -> new DeferredSpawnEggItem(ModEntities.KNIGHTS.get(kind), kind.eggBase, kind.eggSpots, new Item.Properties())));
        }
        return Collections.unmodifiableMap(eggs);
    }
    // Boss area: the Lord of the Flock (a fighting one, awake at once) and his Plague Crow (a wild one)
    public static final DeferredHolder<Item, Item> TRICKSTER_SPAWN_EGG = ITEMS.register("trickster_spawn_egg",
            () -> new DeferredSpawnEggItem(ModEntities.TRICKSTER, DrossColors.TRICKSTER_EGG_BASE, DrossColors.TRICKSTER_EGG_SPOTS,
                    new Item.Properties()));
    public static final DeferredHolder<Item, Item> PLAGUE_CROW_SPAWN_EGG = ITEMS.register("plague_crow_spawn_egg",
            () -> new DeferredSpawnEggItem(ModEntities.PLAGUE_CROW, DrossColors.PLAGUE_CROW_EGG_BASE,
                    DrossColors.PLAGUE_CROW_EGG_SPOTS, new Item.Properties()));
    // Boss area: the Huntsman's bola (how it looks flying; not in the creative tab)
    public static final DeferredHolder<Item, Item> BOLA = ITEMS.register("bola", () -> new Item(new Item.Properties()));

    // Boss area: the Cinder Colossus trophy (its design is in the item; fireproof, never despawns)
    public static final DeferredHolder<Item, Item> COLOSSUS_TROPHY = ITEMS.register("colossus_trophy",
            () -> new ColossusTrophyItem(ModBlocks.COLOSSUS_TROPHY.get()));

    // Boss area: the Rat King trophy (its design is in the item; fireproof, never despawns)
    public static final DeferredHolder<Item, Item> RAT_KING_TROPHY = ITEMS.register("rat_king_trophy",
            () -> new RatKingTrophyItem(ModBlocks.RAT_KING_TROPHY.get()));
    // Boss area: the Huntsman trophy (its design is in the item; the 3D figure in the hand)
    public static final DeferredHolder<Item, Item> HUNTSMAN_TROPHY = ITEMS.register("huntsman_trophy",
            () -> new HuntsmanTrophyItem(ModBlocks.HUNTSMAN_TROPHY.get()));
    // Boss area: the Emberdactyl trophy (its design is in the item; the 3D figure in the hand)
    public static final DeferredHolder<Item, Item> EMBERDACTYL_TROPHY = ITEMS.register("emberdactyl_trophy",
            () -> new com.reg21meme.dross.boss.emberdactyl.trophy.EmberTrophyItem(ModBlocks.EMBERDACTYL_TROPHY.get()));
    // Boss area: the Lord of the Flock trophy (its design in the item, like the other trophies)
    public static final DeferredHolder<Item, Item> TRICKSTER_TROPHY = ITEMS.register("trickster_trophy",
            () -> new com.reg21meme.dross.boss.trickster.trophy.TricksterTrophyItem(ModBlocks.TRICKSTER_TROPHY.get()));

    // Boss area: the Rage Wand, a creative-only test tool (no recipe): hit mobs and they fight each other
    public static final DeferredHolder<Item, Item> RAGE_WAND = ITEMS.register("rage_wand", RageWandItem::new);

    // Dimension area: block items for the Dross's terrain blocks (stone, ores, silverwood, Stormvine, Silvermoss, plants)
    public static final DeferredHolder<Item, Item> DUSKSTONE = ITEMS.register("duskstone", () -> new BlockItem(ModBlocks.DUSKSTONE.get(), new Item.Properties()));
    // Dimension area: Duskstone Coal Ore
    public static final DeferredHolder<Item, Item> DUSKSTONE_COAL_ORE = ITEMS.register("duskstone_coal_ore", () -> new BlockItem(ModBlocks.DUSKSTONE_COAL_ORE.get(), new Item.Properties()));
    // Dimension area: Duskstone Gold Ore
    public static final DeferredHolder<Item, Item> DUSKSTONE_GOLD_ORE = ITEMS.register("duskstone_gold_ore", () -> new BlockItem(ModBlocks.DUSKSTONE_GOLD_ORE.get(), new Item.Properties()));
    // Dimension area: Moonsilver Ore
    public static final DeferredHolder<Item, Item> MOONSILVER_ORE = ITEMS.register("moonsilver_ore", () -> new BlockItem(ModBlocks.MOONSILVER_ORE.get(), new Item.Properties()));
    // Dimension area: Stormite Ore
    public static final DeferredHolder<Item, Item> STORMITE_ORE = ITEMS.register("stormite_ore", () -> new BlockItem(ModBlocks.STORMITE_ORE.get(), new Item.Properties()));
    // Dimension area: Silverwood Log
    public static final DeferredHolder<Item, Item> SILVERWOOD_LOG = ITEMS.register("silverwood_log", () -> new BlockItem(ModBlocks.SILVERWOOD_LOG.get(), new Item.Properties()));
    // Dimension area: Silverwood Wood
    public static final DeferredHolder<Item, Item> SILVERWOOD_WOOD = ITEMS.register("silverwood_wood", () -> new BlockItem(ModBlocks.SILVERWOOD_WOOD.get(), new Item.Properties()));
    // Dimension area: Stripped Silverwood Log
    public static final DeferredHolder<Item, Item> STRIPPED_SILVERWOOD_LOG = ITEMS.register("stripped_silverwood_log", () -> new BlockItem(ModBlocks.STRIPPED_SILVERWOOD_LOG.get(), new Item.Properties()));
    // Dimension area: Stripped Silverwood Wood
    public static final DeferredHolder<Item, Item> STRIPPED_SILVERWOOD_WOOD = ITEMS.register("stripped_silverwood_wood", () -> new BlockItem(ModBlocks.STRIPPED_SILVERWOOD_WOOD.get(), new Item.Properties()));
    // Dimension area: Silverwood Planks
    public static final DeferredHolder<Item, Item> SILVERWOOD_PLANKS = ITEMS.register("silverwood_planks", () -> new BlockItem(ModBlocks.SILVERWOOD_PLANKS.get(), new Item.Properties()));
    // Dimension area: Silverwood Leaves
    public static final DeferredHolder<Item, Item> SILVERWOOD_LEAVES = ITEMS.register("silverwood_leaves", () -> new BlockItem(ModBlocks.SILVERWOOD_LEAVES.get(), new Item.Properties()));
    // Dimension area: Silverwood Sapling
    public static final DeferredHolder<Item, Item> SILVERWOOD_SAPLING = ITEMS.register("silverwood_sapling", () -> new BlockItem(ModBlocks.SILVERWOOD_SAPLING.get(), new Item.Properties()));
    // Dimension area: Stormvine
    public static final DeferredHolder<Item, Item> STORMVINE = ITEMS.register("stormvine", () -> new BlockItem(ModBlocks.STORMVINE.get(), new Item.Properties()));
    // Dimension area: Silvermoss
    public static final DeferredHolder<Item, Item> SILVERMOSS = ITEMS.register("silvermoss", () -> new BlockItem(ModBlocks.SILVERMOSS.get(), new Item.Properties()));
    // Dimension area: Glimmer Fern
    public static final DeferredHolder<Item, Item> GLIMMER_FERN = ITEMS.register("glimmer_fern", () -> new BlockItem(ModBlocks.GLIMMER_FERN.get(), new Item.Properties()));
    // Dimension area: Wispbloom
    public static final DeferredHolder<Item, Item> WISPBLOOM = ITEMS.register("wispbloom", () -> new BlockItem(ModBlocks.WISPBLOOM.get(), new Item.Properties()));

    // Dimension area: block items for the other biomes' blocks (Cinder Wastes, Blightwood, Rimefall, the old Nether Scar, Gravecrags)
    public static final DeferredHolder<Item, Item> ASH = ITEMS.register("ash", () -> new BlockItem(ModBlocks.ASH.get(), new Item.Properties()));
    // Dimension area: Ash Layer
    public static final DeferredHolder<Item, Item> ASH_LAYER = ITEMS.register("ash_layer", () -> new BlockItem(ModBlocks.ASH_LAYER.get(), new Item.Properties()));
    // Dimension area: Charred Log
    public static final DeferredHolder<Item, Item> CHARRED_LOG = ITEMS.register("charred_log", () -> new BlockItem(ModBlocks.CHARRED_LOG.get(), new Item.Properties()));
    // Dimension area: Emberweed
    public static final DeferredHolder<Item, Item> EMBERWEED = ITEMS.register("emberweed", () -> new BlockItem(ModBlocks.EMBERWEED.get(), new Item.Properties()));
    // Dimension area: Cinder Vent
    public static final DeferredHolder<Item, Item> CINDER_VENT = ITEMS.register("cinder_vent", () -> new BlockItem(ModBlocks.CINDER_VENT.get(), new Item.Properties()));
    // Dimension area: Sporeloam
    public static final DeferredHolder<Item, Item> SPORELOAM = ITEMS.register("sporeloam", () -> new BlockItem(ModBlocks.SPORELOAM.get(), new Item.Properties()));
    // Dimension area: Blightcap Block
    public static final DeferredHolder<Item, Item> BLIGHTCAP_BLOCK = ITEMS.register("blightcap_block", () -> new BlockItem(ModBlocks.BLIGHTCAP_BLOCK.get(), new Item.Properties()));
    // Dimension area: Rotting Blightcap
    public static final DeferredHolder<Item, Item> ROTTING_BLIGHTCAP = ITEMS.register("rotting_blightcap", () -> new BlockItem(ModBlocks.ROTTING_BLIGHTCAP.get(), new Item.Properties()));
    // Dimension area: Blightcap Stem
    public static final DeferredHolder<Item, Item> BLIGHTCAP_STEM = ITEMS.register("blightcap_stem", () -> new BlockItem(ModBlocks.BLIGHTCAP_STEM.get(), new Item.Properties()));
    // Dimension area: Gloomcap
    public static final DeferredHolder<Item, Item> GLOOMCAP = ITEMS.register("gloomcap", () -> new BlockItem(ModBlocks.GLOOMCAP.get(), new Item.Properties()));
    // Dimension area: Sporepod
    public static final DeferredHolder<Item, Item> SPOREPOD = ITEMS.register("sporepod", () -> new BlockItem(ModBlocks.SPOREPOD.get(), new Item.Properties()));
    // Dimension area: Hoarfrost
    public static final DeferredHolder<Item, Item> HOARFROST = ITEMS.register("hoarfrost", () -> new BlockItem(ModBlocks.HOARFROST.get(), new Item.Properties()));
    // Dimension area: Frostbitten Log
    public static final DeferredHolder<Item, Item> FROSTBITTEN_LOG = ITEMS.register("frostbitten_log", () -> new BlockItem(ModBlocks.FROSTBITTEN_LOG.get(), new Item.Properties()));
    // Dimension area: Frostbloom
    public static final DeferredHolder<Item, Item> FROSTBLOOM = ITEMS.register("frostbloom", () -> new BlockItem(ModBlocks.FROSTBLOOM.get(), new Item.Properties()));
    // Dimension area: Icicle
    public static final DeferredHolder<Item, Item> ICICLE = ITEMS.register("icicle", () -> new BlockItem(ModBlocks.ICICLE.get(), new Item.Properties()));
    // Dimension area: Scarred Netherrack
    public static final DeferredHolder<Item, Item> SCARRED_NETHERRACK = ITEMS.register("scarred_netherrack", () -> new BlockItem(ModBlocks.SCARRED_NETHERRACK.get(), new Item.Properties()));
    // Dimension area: Scar Roots
    public static final DeferredHolder<Item, Item> SCAR_ROOTS = ITEMS.register("scar_roots", () -> new BlockItem(ModBlocks.SCAR_ROOTS.get(), new Item.Properties()));
    // Dimension area: Soulwick
    public static final DeferredHolder<Item, Item> SOULWICK = ITEMS.register("soulwick", () -> new BlockItem(ModBlocks.SOULWICK.get(), new Item.Properties()));
    // Dimension area: Scar Vent
    public static final DeferredHolder<Item, Item> SCAR_VENT = ITEMS.register("scar_vent", () -> new BlockItem(ModBlocks.SCAR_VENT.get(), new Item.Properties()));
    // Dimension area: Cragstone
    public static final DeferredHolder<Item, Item> CRAGSTONE = ITEMS.register("cragstone", () -> new BlockItem(ModBlocks.CRAGSTONE.get(), new Item.Properties()));
    // Dimension area: Storm Lichen
    public static final DeferredHolder<Item, Item> STORM_LICHEN = ITEMS.register("storm_lichen", () -> new BlockItem(ModBlocks.STORM_LICHEN.get(), new Item.Properties()));
    // Dimension area: Crag Thistle
    public static final DeferredHolder<Item, Item> CRAG_THISTLE = ITEMS.register("crag_thistle", () -> new BlockItem(ModBlocks.CRAG_THISTLE.get(), new Item.Properties()));
    // Dimension area, the sewers: Sewer Sludge
    public static final DeferredHolder<Item, Item> SEWER_SLUDGE = ITEMS.register("sewer_sludge", () -> new BlockItem(ModBlocks.SEWER_SLUDGE.get(), new Item.Properties()));
    // Dimension area, the Rat King's sewer: Blight Vent
    public static final DeferredHolder<Item, Item> BLIGHT_VENT = ITEMS.register("blight_vent", () -> new BlockItem(ModBlocks.BLIGHT_VENT.get(), new Item.Properties()));
    // Boss area, the hunter villages: Meat Block
    public static final DeferredHolder<Item, Item> MEAT_BLOCK = ITEMS.register("meat_block", () -> new BlockItem(ModBlocks.MEAT_BLOCK.get(), new Item.Properties()));
    // Boss area, the hunter villages: Roasted Meat Block
    public static final DeferredHolder<Item, Item> ROASTED_MEAT_BLOCK = ITEMS.register("roasted_meat_block", () -> new BlockItem(ModBlocks.ROASTED_MEAT_BLOCK.get(), new Item.Properties()));
    // Boss area, the hunter villages: Frostroot Crate
    public static final DeferredHolder<Item, Item> FROSTROOT_CRATE = ITEMS.register("frostroot_crate", () -> new BlockItem(ModBlocks.FROSTROOT_CRATE.get(), new Item.Properties()));
    // Boss area, the hunter villages: Rimeberry Basket
    public static final DeferredHolder<Item, Item> RIMEBERRY_BASKET = ITEMS.register("rimeberry_basket", () -> new BlockItem(ModBlocks.RIMEBERRY_BASKET.get(), new Item.Properties()));
    // Boss area, Rimefall's crops: Frostroot (plants Frostroots; not food yet: the user, "we will do that later")
    public static final DeferredHolder<Item, Item> FROSTROOT = ITEMS.register("frostroot", () -> new ItemNameBlockItem(ModBlocks.FROSTROOTS.get(), new Item.Properties()));
    // Boss area, Rimefall's crops: Snow Lichen (plants Snow Lichen; the moose's food)
    public static final DeferredHolder<Item, Item> SNOW_LICHEN = ITEMS.register("snow_lichen", () -> new ItemNameBlockItem(ModBlocks.SNOW_LICHEN.get(), new Item.Properties()));
    // Boss area, Rimefall's crops: Rimeberries (plant a Rimeberry Bush; the Rimehorns' food)
    public static final DeferredHolder<Item, Item> RIMEBERRIES = ITEMS.register("rimeberries", () -> new ItemNameBlockItem(ModBlocks.RIMEBERRY_BUSH.get(), new Item.Properties()));

    // Dimension area: Stormite Shard (a glowing blue crystal from Stormite Ore; for special arrows and the Great Mystic Bow later)
    public static final DeferredHolder<Item, Item> STORMITE_SHARD = ITEMS.register("stormite_shard", () -> new Item(new Item.Properties()));
    // Dimension area: Raw Moonsilver (from Moonsilver Ore; smelts into a Moonsilver Ingot)
    public static final DeferredHolder<Item, Item> RAW_MOONSILVER = ITEMS.register("raw_moonsilver", () -> new Item(new Item.Properties()));
    // Dimension area: Moonsilver Ingot (a pale metal for anti-undead gear later)
    public static final DeferredHolder<Item, Item> MOONSILVER_INGOT = ITEMS.register("moonsilver_ingot", () -> new Item(new Item.Properties()));

    // Boss area: the Moonsilver Spear (the Huntsman's spear for players: stabs, throws and comes back, freezes)
    public static final DeferredHolder<Item, Item> MOONSILVER_SPEAR = ITEMS.register("moonsilver_spear", MoonsilverSpearItem::new);
    // Boss area: a Moonsilver Spear planted upright (the hunter villages' spears)
    public static final DeferredHolder<Item, Item> PLANTED_SPEAR = ITEMS.register("planted_spear", () -> new BlockItem(ModBlocks.PLANTED_SPEAR.get(), new Item.Properties()));
    // Boss area: the Lord of the Flock's dead corn (the permanent stalk; the fleeting one has no item)
    public static final DeferredHolder<Item, Item> BLIGHT_CORN = ITEMS.register("blight_corn", () -> new BlockItem(ModBlocks.BLIGHT_CORN.get(), new Item.Properties()));

    // Boss area: the mounted skulls (the Alpha Moose drops its own; bull moose and Rimehorns sometimes)
    public static final DeferredHolder<Item, Item> ALPHA_MOOSE_SKULL = ITEMS.register("alpha_moose_skull", () -> new BlockItem(ModBlocks.ALPHA_MOOSE_SKULL.get(), new Item.Properties()));
    public static final DeferredHolder<Item, Item> MOOSE_SKULL = ITEMS.register("moose_skull", () -> new BlockItem(ModBlocks.MOOSE_SKULL.get(), new Item.Properties()));
    public static final DeferredHolder<Item, Item> RIMEHORN_SKULL = ITEMS.register("rimehorn_skull", () -> new BlockItem(ModBlocks.RIMEHORN_SKULL.get(), new Item.Properties()));

    // Quest area: advancement icons only (drawn by tools/icons/advancement_icons.py; not in any creative tab):
    // "Wings Clipped" (the Emberdactyl) and "The Hunter Hunted" (the Huntsman) show these in the Dross tab
    public static final DeferredHolder<Item, Item> WINGS_CLIPPED_ICON = ITEMS.register("wings_clipped_icon", () -> new Item(new Item.Properties().stacksTo(1)));
    public static final DeferredHolder<Item, Item> HUNTER_HUNTED_ICON = ITEMS.register("hunter_hunted_icon", () -> new Item(new Item.Properties().stacksTo(1)));
    // ...and "Set in Stone" (the Cinder Colossus) and "Down the Drain" (the Rat King): the user, October 29, "make custom
    // advancement for the colossus as well, not just obsidian; also for the rat king change it up"
    public static final DeferredHolder<Item, Item> SET_IN_STONE_ICON = ITEMS.register("set_in_stone_icon", () -> new Item(new Item.Properties().stacksTo(1)));
    public static final DeferredHolder<Item, Item> DOWN_THE_DRAIN_ICON = ITEMS.register("down_the_drain_icon", () -> new Item(new Item.Properties().stacksTo(1)));
    // ...and "The Last Laugh" (the Lord of the Flock): his hat with a crow on it (the user's pick, L1, December 19, 2026)
    public static final DeferredHolder<Item, Item> LAST_LAUGH_ICON = ITEMS.register("last_laugh_icon", () -> new Item(new Item.Properties().stacksTo(1)));
    // ...and the Blind Oracle's land quests, which showed spawn eggs (the user, November 19, 2026: "we need unique
    // images for those"; drawn by tools/icons/quest_icons.py, the user's picks GS24, IA14, BR21, FF14): "Giant Slayer", "Into the Ashes", "Beneath the Rot", "First Frost"
    public static final DeferredHolder<Item, Item> GIANT_SLAYER_ICON = ITEMS.register("giant_slayer_icon", () -> new Item(new Item.Properties().stacksTo(1)));
    public static final DeferredHolder<Item, Item> INTO_THE_ASHES_ICON = ITEMS.register("into_the_ashes_icon", () -> new Item(new Item.Properties().stacksTo(1)));
    public static final DeferredHolder<Item, Item> BENEATH_THE_ROT_ICON = ITEMS.register("beneath_the_rot_icon", () -> new Item(new Item.Properties().stacksTo(1)));
    public static final DeferredHolder<Item, Item> FIRST_FROST_ICON = ITEMS.register("first_frost_icon", () -> new Item(new Item.Properties().stacksTo(1)));

    // Boss area: the Rage Bow (its arrows rage every mob round where they land; the user, October 31)
    public static final DeferredHolder<Item, Item> RAGE_BOW = ITEMS.register("rage_bow", RageBowItem::new);

    private ModItems() {}
}
