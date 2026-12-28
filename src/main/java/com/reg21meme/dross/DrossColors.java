package com.reg21meme.dross;

import net.minecraft.ChatFormatting;
import org.joml.Vector3f;

/**
 * Every color the mod uses, in one place, as labeled constants (shared file).
 *
 * Rules (see CLAUDE.md, "Rules for every agent"):
 * - Feature code reads its colors from here. Never hard-code a color.
 * - Need a new color? Add a labeled constant in your own area's section.
 * - Only change the values in your own area's section.
 *
 * RGB colors are ints written as 0xRRGGBB. Scoreboard-team glow colors must be a
 * {@link ChatFormatting} (teams can't use any other color).
 *
 * Colors baked into textures (the portal, frame and Admin Sword PNGs) are not code
 * constants and are not listed here.
 *
 * The Dross's color is electric blue: see the "Palette" section below. Each area points its
 * own constants at the palette as it switches from the old orange/gold (some areas are
 * still orange until their step of the early-game build runs).
 */
public final class DrossColors {

    private DrossColors() {
    }

    // ---------------------------------------------------------------- Palette (shared)
    // The Dross's electric blue. Areas point their own constants at these.
    // Change these values only when the user asks for a different palette.

    /** Main electric blue. */
    public static final int PALETTE_MAIN = 0x2E6BFF;

    /** Deep cobalt (the dark shade). */
    public static final int PALETTE_DEEP_COBALT = 0x0B2A9E;

    /** Highlight (the light shade). */
    public static final int PALETTE_HIGHLIGHT = 0x7FA8FF;

    // ---------------------------------------------------------------- Portal (portal-builder)

    /** Portal swirl particles. The particle provider scales it by a random brightness. Used in portal/client/DrossPortalParticleProvider. */
    public static final int PORTAL_PARTICLE = PALETTE_MAIN;

    /** "The Dross" arrival title (any RGB works for titles). Used in portal/DrossArrival. */
    public static final int ARRIVAL_TITLE = PALETTE_MAIN;

    /** Drifting dust that "leaks" out of every portal frame block. Used in portal/DrossPortalFrameBlock. */
    public static final int FRAME_LEAK_PARTICLE = PALETTE_MAIN;

    /** The Portal Orb's item name. Used in portal/PortalOrbItem. */
    public static final int PORTAL_ORB_NAME = PALETTE_HIGHLIGHT;

    // ---------------------------------------------------------------- Villager (villager-builder)

    /** The trader's glow outline (any RGB works here, no team needed). Used in villager/DrossTrader. */
    public static final int TRADER_GLOW = PALETTE_MAIN;

    /** Trader spawn egg base color. Used in registry/ModItems. */
    public static final int TRADER_EGG_BASE = 0x10101C;

    /** Trader spawn egg spot color. Used in registry/ModItems. */
    public static final int TRADER_EGG_SPOTS = PALETTE_MAIN;

    // The marker over the Blind Oracle's head (each player sees their own; QUEST_PLAN.md). The game tints the marker
    // texture (textures/gui/quest_markers.png, drawn by tools/skins/quest_markers.py) with these, so changing one here
    // needs no new texture; run the tool again only to see it in skin-previews/quest_markers.png.
    // Used in villager/client/QuestMarkerRenderer (over the Blind Oracle and the Dross Trader).

    /** The red "?": a new quest is waiting, talk to him (the user's pick of red). */
    public static final int QUEST_MARKER_NEW = 0xFF4B3E;

    /** The yellow "...": the quest is going (the user's pick of yellow). */
    public static final int QUEST_MARKER_ACTIVE = 0xFFD93D;

    /** The green "!": it's done, go back to him (the user's pick of green; the same green as ORACLE_DONE_TEXT). */
    public static final int QUEST_MARKER_DONE = 0x6EE07A;

    /** The faint glow round each marker's outline: the Dross's light blue. */
    public static final int QUEST_MARKER_GLOW = PALETTE_HIGHLIGHT;

    // ---------------------------------------------------------------- Quest (quest-builder)

    /** The "Right-click to read" tooltip line on the Weathered Letter and the Dross Guide Book. Used in quest/ReadableItem. */
    public static final ChatFormatting READABLE_TOOLTIP = ChatFormatting.GRAY;

    /** A kill quest's progress above the hotbar ("Into the Ashes: 2 / 3"). Used in quest/oracle/OracleProgress. */
    public static final int ORACLE_PROGRESS_TEXT = PALETTE_HIGHLIGHT;

    /** The line above the hotbar when an Oracle quest is done ("... go back to the Blind Oracle"): the green of his "!"
     * marker. Used in quest/oracle/OracleProgress. */
    public static final int ORACLE_DONE_TEXT = QUEST_MARKER_DONE;

    /** "Defeat the Dross"'s fireworks: their main color. Used in quest/oracle/OracleFireworks. */
    public static final int ORACLE_FIREWORK_MAIN = PALETTE_MAIN;

    /** "Defeat the Dross"'s fireworks: their light sparks. Used in quest/oracle/OracleFireworks. */
    public static final int ORACLE_FIREWORK_SPARK = PALETTE_HIGHLIGHT;

    /** "Defeat the Dross"'s fireworks: the color they fade to. Used in quest/oracle/OracleFireworks. */
    public static final int ORACLE_FIREWORK_FADE = PALETTE_DEEP_COBALT;

    /** The Oracle's spell: the hot middle of his beam and the flash far off (almost white, blue). Used in quest/client/OracleSpellEffects. */
    public static final int ORACLE_SPELL_CORE = 0xDDE8FF;

    /** The Oracle's spell: its glow, the beam's edges and the shock ring (pale electric blue). Used in quest/client/OracleSpellEffects. */
    public static final int ORACLE_SPELL_GLOW = PALETTE_HIGHLIGHT;

    /** The Oracle's spell: the big rune circle on the ground (electric blue). Used in quest/client/OracleSpellEffects. */
    public static final int ORACLE_SPELL_CIRCLE = PALETTE_MAIN;

    /** The Oracle's spell: the small inner ring turning the other way (pale electric blue). Used in quest/client/OracleSpellEffects. */
    public static final int ORACLE_SPELL_RING = PALETTE_HIGHLIGHT;

    /** The Oracle's spell: the sparks the beam shatters into, as they fall (deep cobalt). Used in quest/client/OracleSpellEffects. */
    public static final int ORACLE_SPELL_SPARK = PALETTE_DEEP_COBALT;

    /** The trader's quest progress above the hotbar ("Knight ruins cleared: 1 / 3"), quest/trader/TraderProgress. */
    public static final int TRADER_PROGRESS_TEXT = PALETTE_HIGHLIGHT;

    /** "Knight ruins cleared: 3 / 3. Go back to the Dross Trader." above the hotbar: the green of the "!" over him. */
    public static final int TRADER_DONE_TEXT = QUEST_MARKER_DONE;

    // The talk screen (quest/talk/client/TalkScreen), the user's pick of 22 designs (December 27, 2026: No. 22, "Camp
    // Frame · Rift Column", tools/talk_screen/): design 20's plank frame, banner and lantern in design 1's colours.

    /** The talk screen's frame planks and its banner's edge (deep cobalt). */
    public static final int TALK_PLANK = PALETTE_DEEP_COBALT;

    /** The talk screen's box, behind the words, and the seams between its planks (blue-black). */
    public static final int TALK_BOX = 0x050C22;

    /** The talk screen's edges: the box's border, the frame's top, the tabs, the banner's cloth (electric blue). */
    public static final int TALK_EDGE = PALETTE_MAIN;

    /** The talk screen's outlines and the shadow under its words (almost black). */
    public static final int TALK_OUTLINE = 0x02060F;

    /** The talk screen's reply buttons, the face's background and an empty progress segment (dark cobalt). */
    public static final int TALK_BUTTON = 0x0E1E58;

    /** The talk screen's light blue: the typing cursor, the arrows, a quest's name, the face's glowing rim. */
    public static final int TALK_HIGHLIGHT = PALETTE_HIGHLIGHT;

    /** What the NPC says, and the title under its name (pale blue-white). */
    public static final int TALK_TEXT = 0xDCE6FF;

    /** A reply already asked (greyed blue), and the lantern's lit moonsilver. */
    public static final int TALK_TEXT_ASKED = 0x9DB4F0;

    /** The talk screen's white: names, replies, the X, the lantern's flame. */
    public static final int TALK_WHITE = 0xFFFFFF;

    /** The lantern's moonsilver in shadow. */
    public static final int TALK_MOONSILVER_DARK = 0x5A6688;

    // ---------------------------------------------------------------- World site (world-builder)

    /**
     * The clickable control buttons of /dross showcase boss_designs colossus ([Dormant], [Erupt!], [Break shell]...).
     * Lava orange, not the Dross blue: the golems serve the Fire Necromancer. Used in command/GolemShowcase.
     */
    public static final int GOLEM_SHOWCASE_BUTTON = 0xFFA328;

    /**
     * The clickable control buttons of /dross showcase boss_designs ratking and /dross showcase rats ([Sleep],
     * [Rage!]...). Poison green, not the Dross blue: the Rat King serves the Plague Necromancer. Used in
     * command/RatKingShowcase and command/RatShowcase.
     */
    public static final int RAT_SHOWCASE_BUTTON = 0x8FD14F;

    /**
     * The clickable [go] buttons of /dross showcase boss_designs rimefall (one per candidate). Pale frost blue, not the
     * Dross's electric blue: the Rimefall bosses serve the Ice Necromancer. Used in command/RimefallShowcase.
     */
    public static final int RIMEFALL_SHOWCASE_BUTTON = 0xA6D8F2;
    /** /dross showcase silverwood_giants (command/SilverwoodGiantShowcase): its animation buttons, a silvery moss green.
     */
    public static final int SILVERWOOD_GIANT_SHOWCASE_BUTTON = 0x9FD3B4;

    /**
     * The clickable [go] buttons of /dross showcase boss_designs cinder_wastes (the fire servant candidates). Ember
     * orange, not the Dross blue: they serve the Fire Necromancer. Used in command/FireShowcase.
     */
    public static final int FIRE_SHOWCASE_BUTTON = 0xFF9A4A;

    /**
     * The clickable [go] buttons of /dross showcase boss_designs blightwood (the Blightwood candidates), and the name in
     * the chat when one is right-clicked. Poison green, not the Dross blue: they serve the Plague Necromancer. Used in
     * command/BlightShowcase and boss/blight/BlightCandidate.
     */
    public static final int BLIGHT_SHOWCASE_BUTTON = 0x96D648;

    /**
     * The clickable [go] buttons and group headings of /dross showcase boss_designs trickster (the trickster candidates,
     * Blightwood's coming trickster), and the name in the chat when one is right-clicked. A sickly yellow-green, not the
     * Dross blue: it serves the Plague Necromancer. Used in command/TricksterShowcase and boss/trickster/TricksterCandidate.
     */
    public static final int TRICKSTER_SHOWCASE_BUTTON = 0xB8DE5C;

    /**
     * The clickable [go] buttons of /dross showcase knights (the elemental knights), and the name in the chat when one is
     * right-clicked: a knight's brass. Used in command/KnightShowcase and boss/knight/KnightCandidate.
     */
    public static final int KNIGHT_SHOWCASE_BUTTON = 0xE2C478;
    /** The clickable [go] buttons of /dross locate ruins (the knights' ruins in the Overworld): the knights' brass too.
     * Used in command/GotoRuin. */
    public static final int KNIGHT_RUIN_BUTTON = KNIGHT_SHOWCASE_BUTTON;
    /** /dross showcase knights: each element's name in the chat (fire ember, ice frost, poison green, thunder lightning
     * yellow, earth amber). Used in command/KnightShowcase. */
    public static final int KNIGHT_FIRE = 0xFF8A3A;
    public static final int KNIGHT_ICE = 0xBFE4F2;
    public static final int KNIGHT_POISON = 0x96D648;
    public static final int KNIGHT_THUNDER = 0xF4E478;
    public static final int KNIGHT_EARTH = 0xE8A032;

    /** In /dross locate villages (command/GotoVillage; its [go] buttons are the Boss section's HUNTER_VILLAGE_BUTTON),
     * the Huntsman's villages stand out: antler amber. */
    public static final int HUNTSMAN_VILLAGE_LABEL = 0xE0B060;

    /** The [go] buttons of /dross showcase hub_camps (command/HubCampShowcase): the hub's own blue (the camps stand at
     *  the Shattered Spire), and its [overview] button the palette's highlight. */
    public static final int HUB_CAMP_BUTTON = PALETTE_MAIN;
    public static final int HUB_CAMP_OVERVIEW_BUTTON = PALETTE_HIGHLIGHT;

    /** The cathedral's siege (world/CathedralSiege, CathedralWard): the line when its last knight falls and the spell
     * breaks, the hint over the hotbar when its barrier bounces you, the frame refusing a Portal Orb, and the count of its
     * knights fallen. The Dross's blue: it's the Dross's spell. */
    public static final int SIEGE_BROKEN_TEXT = PALETTE_HIGHLIGHT;
    public static final int SIEGE_WARD_TEXT = PALETTE_HIGHLIGHT;
    public static final int SIEGE_PROGRESS_TEXT = PALETTE_HIGHLIGHT;

    // ---------------------------------------------------------------- Dimension (dimension-builder)
    // The Dross's own blocks and plants. (Their texture colors live in the Python palettes in tools/terrain/draw_blocks.py.)

    /** The tiny glowing mote that drifts down from silverwood leaves now and then: its color when it appears (pale blue). Used in dimension/block/SilverwoodLeavesBlock. */
    public static final int SILVERWOOD_LEAF_MOTE = PALETTE_HIGHLIGHT;

    /** The silverwood leaf mote: the color it fades to as it drifts (electric blue). Used in dimension/block/SilverwoodLeavesBlock. */
    public static final int SILVERWOOD_LEAF_MOTE_FADE = PALETTE_MAIN;

    /** Cinder Wastes: the tiny ember that drifts up off Emberweed now and then, when it appears (bright ember orange). Used in dimension/block/EmberweedBlock. */
    public static final int EMBERWEED_EMBER = 0xFF9A3C;

    /** The Emberweed ember: the color it cools to as it drifts (dark red). Used in dimension/block/EmberweedBlock. */
    public static final int EMBERWEED_EMBER_FADE = 0x7A1E0A;

    /** Cinder Wastes: the rare spark from a Cinder Vent, the Dross leaking through (pale electric blue). Used in dimension/block/CinderVentBlock. */
    public static final int CINDER_VENT_SPARK = PALETTE_HIGHLIGHT;

    /** The Cinder Vent spark: the color it fades to (electric blue). Used in dimension/block/CinderVentBlock. */
    public static final int CINDER_VENT_SPARK_FADE = PALETTE_MAIN;

    /** Blightwood: the faint spore a Gloomcap lets go now and then (pale glowing poison green). Used in dimension/block/GloomcapBlock. */
    public static final int GLOOMCAP_SPORE = 0xC2F56A;

    /** The Gloomcap spore: the color it fades to (deep poison green). Used in dimension/block/GloomcapBlock. */
    public static final int GLOOMCAP_SPORE_FADE = 0x3A7410;

    /** Blightwood: the poisonous spores a Sporepod puffs out, idly or when something walks into it (poison green). Used in dimension/block/SporepodBlock. */
    public static final int SPOREPOD_SPORE = 0x9CD43A;

    /** The Sporepod spores: the color they fade to (murky dark green). Used in dimension/block/SporepodBlock. */
    public static final int SPOREPOD_SPORE_FADE = 0x3F5A14;

    /** The Rat King's sewer: the spores a Blight Vent breathes out of its grand entrance (bright poison green). Used in dimension/block/BlightVentBlock. */
    public static final int BLIGHT_VENT_SPORE = 0xA8F046;

    /** The Blight Vent's spores: the color they fade to as they drift up (dark poison green). Used in dimension/block/BlightVentBlock. */
    public static final int BLIGHT_VENT_SPORE_FADE = 0x3C6A12;

    /** Scar Vent (a building block now: its biome, the Nether Scar, was removed): the red embers it puffs out (hot red-orange). Used in dimension/block/ScarVentBlock. */
    public static final int SCAR_VENT_EMBER_RED = 0xFF5A2A;

    /** The Scar Vent's red embers: the color they cool to (dark nether red). Used in dimension/block/ScarVentBlock. */
    public static final int SCAR_VENT_EMBER_RED_FADE = 0x6E0F0F;

    /** Scar Vent: the electric blue embers it puffs out with the red ones (where the Dross meets the Nether). Used in dimension/block/ScarVentBlock. */
    public static final int SCAR_VENT_EMBER_BLUE = PALETTE_HIGHLIGHT;

    /** The Scar Vent's blue embers: the color they fade to (deep cobalt). Used in dimension/block/ScarVentBlock. */
    public static final int SCAR_VENT_EMBER_BLUE_FADE = PALETTE_DEEP_COBALT;

    // The five terrain biomes: their night fog, sky and water. tools/terrain/worldgen.py reads these and writes them into
    // the biome JSON (data/dross/worldgen/biome/<biome>.json); run it again after changing one. It's always night in the
    // Dross, so the fog color is what you see as the haze in the distance and at the horizon (dimension/client/
    // DrossSkyEffects shows it as it is, instead of darkening it to black like the Overworld at night). The sky color only
    // counts by day (never, here); the night sky's blue comes from the fog (see DROSS_SKY_* below). Water: the color of the
    // water itself, and the haze you see under water.

    /** Silverwood Forest: night fog, deep blue (the Dross's main forest). */
    public static final int SILVERWOOD_FOG = 0x0E1E58;
    /** Silverwood Forest: sky. */
    public static final int SILVERWOOD_SKY = 0x1C3A9E;
    /** Silverwood Forest: dark water in its ponds. */
    public static final int SILVERWOOD_WATER = 0x172B5E;
    /** Silverwood Forest: under water. */
    public static final int SILVERWOOD_WATER_FOG = 0x050C22;
    /** Silverwood Forest: the tiny motes drifting in the air (ambient particles), when they appear (pale blue). */
    public static final int SILVERWOOD_AIR_MOTE = PALETTE_HIGHLIGHT;
    /** Silverwood Forest: the air motes, the color they fade to (electric blue). */
    public static final int SILVERWOOD_AIR_MOTE_FADE = PALETTE_MAIN;

    /** Cinder Wastes: night fog, smoky blue-grey with a warm hint. */
    public static final int CINDER_FOG = 0x2E2834;
    /** Cinder Wastes: sky. */
    public static final int CINDER_SKY = 0x4A3E52;
    /** Cinder Wastes: water (rare here). */
    public static final int CINDER_WATER = 0x2B2833;
    /** Cinder Wastes: under water. */
    public static final int CINDER_WATER_FOG = 0x0C0A10;

    /** Blightwood: night fog, a dark poison green (and thick: see DrossSkyRendering). */
    public static final int BLIGHTWOOD_FOG = 0x213D0B;
    /** Blightwood: sky. */
    public static final int BLIGHTWOOD_SKY = 0x3C6414;
    /** Blightwood: murky poison-green water in its ponds. */
    public static final int BLIGHTWOOD_WATER = 0x4A5E16;
    /** Blightwood: under water. */
    public static final int BLIGHTWOOD_WATER_FOG = 0x101A05;

    /** Rimefall: night fog, pale icy blue (and hazy). */
    public static final int RIMEFALL_FOG = 0x344E70;
    /** Rimefall: sky. */
    public static final int RIMEFALL_SKY = 0x5A7EB0;
    /** Rimefall: icy water (its ponds freeze over). */
    public static final int RIMEFALL_WATER = 0x3D5E8F;
    /** Rimefall: under water. */
    public static final int RIMEFALL_WATER_FOG = 0x0F1C30;

    /** The Gravecrags: night fog, cold grey-blue. */
    public static final int GRAVECRAGS_FOG = 0x222C42;
    /** The Gravecrags: sky. */
    public static final int GRAVECRAGS_SKY = 0x3A4A6E;
    /** The Gravecrags: water. */
    public static final int GRAVECRAGS_WATER = 0x26385A;
    /** The Gravecrags: under water. */
    public static final int GRAVECRAGS_WATER_FOG = 0x0A111E;

    /** The sewers under Blightwood (biome dross:sewers, the Blightwood underground): the haze in their tunnels, a murky dark green (and thick: see DrossSkyRendering). */
    public static final int SEWERS_FOG = 0x1B2310;
    /** The sewers: sky (never seen underground). */
    public static final int SEWERS_SKY = 0x2F3F17;
    /** The sewers: their water, murky brownish green (the user: "murky green, not normal blue"). */
    public static final int SEWERS_WATER = 0x56602A;
    /** The sewers: under their water, a dark murky green. */
    public static final int SEWERS_WATER_FOG = 0x1C2108;

    // The Dross's night sky and light (dimension/client/DrossSkyEffects). Vanilla draws the night sky black overhead,
    // fading into the fog color at the horizon; DrossSkyEffects lays a see-through glow over it, so it fades from the fog
    // color at the horizon to a dark blue overhead instead of black.

    /** The glow over the night sky: mixed into the fog color, so it stays blue in every biome (deep cobalt). Used in dimension/client/DrossSkyEffects. */
    public static final int DROSS_SKY_GLOW = PALETTE_DEEP_COBALT;
    /** Light from the sky is tinted a little toward this (pale blue) at night. Used in dimension/client/DrossSkyEffects. */
    public static final int DROSS_SKY_LIGHT_TINT = PALETTE_HIGHLIGHT;

    // The terrain previews (terrain-previews/*.png, drawn by the headless dimension/TerrainPreviewGameTest): one map color
    // per biome, picked to tell them apart at a glance (they aren't the in-game colors).

    /** Terrain previews: Silverwood Forest (blue-green). */
    public static final int PREVIEW_SILVERWOOD = 0x3E7C8C;
    /** Terrain previews: Cinder Wastes (ash grey with a warm hint). */
    public static final int PREVIEW_CINDER = 0x8A6F5E;
    /** Terrain previews: Blightwood (poison green). */
    public static final int PREVIEW_BLIGHTWOOD = 0x8CBF2E;
    /** Terrain previews: Rimefall (icy white-blue). */
    public static final int PREVIEW_RIMEFALL = 0xC8DCF0;
    /** Terrain previews: the Gravecrags (stone grey). */
    public static final int PREVIEW_GRAVECRAGS = 0x6E6A78;
    /** Terrain previews: any other biome (none should show: a leftover biome would). */
    public static final int PREVIEW_OTHER = 0xFF00FF;
    /** Terrain previews: the hub, its rings and the marks drawn on the maps (pale electric blue). */
    public static final int PREVIEW_MARK = PALETTE_HIGHLIGHT;
    /** Terrain previews: the background and text panels (near black). */
    public static final int PREVIEW_BACKGROUND = 0x101018;
    /** Terrain previews: text. */
    public static final int PREVIEW_TEXT = 0xE8ECF4;
    /** Terrain previews: the snowy tint mixed into the relief maps above the snow line (snow white with a hint of blue). */
    public static final int PREVIEW_SNOW = 0xF4F8FF;
    /** Terrain previews: the Cinder Colossus's lair, a small triangle on this world's maps (lava orange). */
    public static final int PREVIEW_LAIR = 0xFF7A1A;

    // The boss-site planner's map (terrain-previews/boss_sites.png, drawn by the headless dimension/sites/BossSitesGameTest)

    /** Boss sites map: a boss biome's patch outline and its number (near white). */
    public static final int PREVIEW_PATCH_LINE = 0xF2F2F2;
    /** Boss sites map: the patch with its group's current boss (the Colossus's lair, the Rat King's sewer), a gold ring. */
    public static final int PREVIEW_BOSS_SITE = 0xFFC83C;
    /** Boss sites map: the patch with its group's second boss (the Emberdactyl's volcano in the Cinder Wastes), a lava-red ring. */
    public static final int PREVIEW_SECOND_BOSS_SITE = 0xFF4A1E;
    /** Boss sites map: a regular sewer in a patch kept for a future boss (copper green). */
    public static final int PREVIEW_REGULAR_SEWER = 0x46D2A8;
    /** Boss sites map: a patch kept for a future boss whose roll came up but no sewer fits there (grey). */
    public static final int PREVIEW_NO_FIT = 0x9A9AA6;
    /** Boss sites map: each patch's group number next to its label ("g3"; pale electric blue). */
    public static final int PREVIEW_GROUP_LINE = PALETTE_HIGHLIGHT;
    /** Boss sites map: the land that isn't a boss biome (dark grey-blue). */
    public static final int PREVIEW_OTHER_LAND = 0x23262F;

    // The land wards (dimension/ward/): a land the player's Oracle quest hasn't opened yet (QUEST_PLAN.md, "Locked
    // lands"). The particles' sprites are white; these tint them (tools/terrain/ward_particles.py reads them too, for its
    // preview, terrain-previews/ward_edge.png).

    /** The chat line "This land rejects you. You cannot enter yet." (pale electric blue). Used in dimension/ward/LandWard. */
    public static final int LAND_WARD_TEXT = PALETTE_HIGHLIGHT;

    /** The ward's edge: a streak of light as it leaves the ground (pale electric blue). Used in dimension/ward/client/WardStreakParticle. */
    public static final int LAND_WARD_STREAK = PALETTE_HIGHLIGHT;

    /** A streak half way up (electric blue). Used in dimension/ward/client/WardStreakParticle. */
    public static final int LAND_WARD_STREAK_MID = PALETTE_MAIN;

    /** A streak high up, where it fades out (deep cobalt). Used in dimension/ward/client/WardStreakParticle. */
    public static final int LAND_WARD_STREAK_FADE = PALETTE_DEEP_COBALT;

    /** The ward's edge: a rune drifting up it, at its brightest (pale electric blue). Used in dimension/ward/client/WardRuneParticle. */
    public static final int LAND_WARD_RUNE = PALETTE_HIGHLIGHT;

    /** A rune as it dims between its pulses (electric blue). Used in dimension/ward/client/WardRuneParticle. */
    public static final int LAND_WARD_RUNE_DIM = PALETTE_MAIN;

    /** A falling barrier: a shard of it as it breaks off (pale electric blue). Used in dimension/ward/client/WardShardParticle. */
    public static final int LAND_WARD_SHARD = PALETTE_HIGHLIGHT;

    /** A falling barrier: a shard as it fades out on the way down (deep cobalt). Used in dimension/ward/client/WardShardParticle. */
    public static final int LAND_WARD_SHARD_FADE = PALETTE_DEEP_COBALT;

    /** A falling barrier: a crack running across it just before it breaks (white with a touch of blue). Used in dimension/ward/client/WardCrackParticle. */
    public static final int LAND_WARD_CRACK = 0xE8F0FF;

    // ---------------------------------------------------------------- Boss (boss-builder)
    // The Cinder Colossus serves the Fire Necromancer: fire and obsidian colors only, never the Dross blue.
    // (Its texture colors live in the Python palettes in tools/golems/kit/materials.py.)

    /** The Cinder Colossus's spawn egg is drawn whole (its dormant shell with lava up one great crack: the user's pick,
     * C1, October 23, 2026; tools/eggs/eggs.py), so it's tinted white: it shows as drawn. Used in registry/ModItems.
     * (It was scorched stone 0x221F1E with lava orange 0xF47A15 spots.) */
    public static final int COLOSSUS_EGG_BASE = 0xFFFFFF;
    public static final int COLOSSUS_EGG_SPOTS = 0xFFFFFF;

    /** Boss bar (all stages): the dark outline round the bar. Used in boss/client/DrossBossBars. */
    public static final int BOSS_BAR_OUTLINE = 0x0B0710;

    /** Boss bar: the empty part of the bar (health already lost). Used in boss/client/DrossBossBars. */
    public static final int BOSS_BAR_EMPTY = 0x1C1424;

    /** Boss bar, Shell stage: obsidian purple, light top edge. Used in boss/client/DrossBossBars. */
    public static final int BOSS_BAR_OBSIDIAN_LIGHT = 0x6A5492;

    /** Boss bar, Shell stage: obsidian purple, the middle. Used in boss/client/DrossBossBars. */
    public static final int BOSS_BAR_OBSIDIAN = 0x433158;

    /** Boss bar, Shell stage: obsidian purple, dark bottom edge. Used in boss/client/DrossBossBars. */
    public static final int BOSS_BAR_OBSIDIAN_DARK = 0x231A33;

    /** Boss bar, Shell stage: the glassy glints in the obsidian. Used in boss/client/DrossBossBars. */
    public static final int BOSS_BAR_OBSIDIAN_GLINT = 0x9C86C8;

    /** Boss bar, Cracking stage: the glowing orange cracks over the obsidian. Used in boss/client/DrossBossBars. */
    public static final int BOSS_BAR_CRACK = 0xFF8A1F;

    /** Boss bar, Cracking stage: the white-hot middle of the cracks. Used in boss/client/DrossBossBars. */
    public static final int BOSS_BAR_CRACK_HOT = 0xFFD45A;

    /** Boss bar, Cracking stage: the dim glow either side of a crack. Used in boss/client/DrossBossBars. */
    public static final int BOSS_BAR_CRACK_GLOW = 0xA5440F;

    /** Boss bar, Lava Core stage: lava red, bright top edge. Used in boss/client/DrossBossBars. */
    public static final int BOSS_BAR_LAVA_LIGHT = 0xFF6A1F;

    /** Boss bar, Lava Core stage: lava red, the middle. Used in boss/client/DrossBossBars. */
    public static final int BOSS_BAR_LAVA = 0xD42E0A;

    /** Boss bar, Lava Core stage: lava red, dark bottom edge. Used in boss/client/DrossBossBars. */
    public static final int BOSS_BAR_LAVA_DARK = 0x7A1606;

    /** Boss bar, Lava Core stage: the bright streaks flowing along the lava. Used in boss/client/DrossBossBars. */
    public static final int BOSS_BAR_LAVA_HOT = 0xFFB347;

    /** Boss bar names (the text above the bar), one per stage. Used in boss/client/DrossBossBars. */
    public static final int BOSS_BAR_NAME_SHELL = 0xC8B6EA;
    public static final int BOSS_BAR_NAME_CRACKING = 0xFFB066;
    public static final int BOSS_BAR_NAME_CORE = 0xFF7A3A;

    /** The "[Summon the Cinder Colossus]" button in /dross boss arena colossus's chat message. Used in boss/BossCommands. */
    public static final int BOSS_COMMAND_BUTTON = 0xFFA328;
    /** The bedrock arena's own buttons ([Open the walls], [Close the walls], [Team up by section]): pale stone. Used in
     *  boss/BossCommands. (Its section buttons are in their teams' colours, RAGE_TEAM_*.) */
    public static final int BEDROCK_ARENA_BUTTON = 0xD4D4CF;

    /** Stone Golem spawn egg base: grey stone. Used in registry/ModItems. */
    public static final int STONE_GOLEM_EGG_BASE = 0x4E4A47;

    /** Stone Golem spawn egg spots: its dim red-orange cracks. Used in registry/ModItems. */
    public static final int STONE_GOLEM_EGG_SPOTS = 0xA5440F;

    /** Lava Golem spawn egg base: dark cooling crust. Used in registry/ModItems. */
    public static final int LAVA_GOLEM_EGG_BASE = 0x3C170C;

    /** Lava Golem spawn egg spots: bright lava. Used in registry/ModItems. */
    public static final int LAVA_GOLEM_EGG_SPOTS = 0xFFA328;

    /** The Rat King's spawn egg is drawn whole (his crowned rat face: the user's pick, R1, October 23, 2026;
     * tools/eggs/eggs.py), so it's tinted white: it shows as drawn. Used in registry/ModItems. (It was grey-green
     * 0x41493C with blood-red 0x87191C spots.) */
    public static final int RAT_KING_EGG_BASE = 0xFFFFFF;
    public static final int RAT_KING_EGG_SPOTS = 0xFFFFFF;

    /** The green sparks where the Rat King's staff strikes the ground in his rage. Used in boss/ratking/RatKing. */
    public static final int RAT_KING_SLAM_SPARK = 0x79C93A;

    /** Plague Rat spawn egg base: its mangy grey-green fur. Used in registry/ModItems. */
    public static final int RAT_EGG_BASE = 0x525A45;

    /** Plague Rat spawn egg spots: its sickly green pustules. Used in registry/ModItems. */
    public static final int RAT_EGG_SPOTS = 0x8AA83A;

    /** Plague Ravager spawn egg base: its dark grey-green fur. Used in registry/ModItems. */
    public static final int ENRAGED_RAT_EGG_BASE = 0x2C3224;

    /** Plague Ravager spawn egg spots: its glowing green boils. Used in registry/ModItems. */
    public static final int ENRAGED_RAT_EGG_SPOTS = 0xA6EC5B;
    /** Spawn egg: the Rimehorn (frosted wool, clear ice horn). */
    public static final int RIMEHORN_EGG_BASE = 0xD3D8DE;
    public static final int RIMEHORN_EGG_SPOTS = 0x8FC6EC;
    /** Spawn egg: the moose (near-black brown coat, pale legs and antlers). */
    public static final int MOOSE_EGG_BASE = 0x2A231D;
    public static final int MOOSE_EGG_SPOTS = 0xB9B1A7;
    /** Spawn egg: the Pond Skater (dark frosted chitin, pale frost). */
    public static final int POND_SKATER_EGG_BASE = 0x1C2733;
    public static final int POND_SKATER_EGG_SPOTS = 0xA9D4F0;
    /** The Huntsman's spawn egg is drawn whole (his wolf hood with its fangs, black under it, his blue eyes: the
     * user's pick, H2, October 23, 2026; tools/eggs/eggs.py), so it's tinted white: it shows as drawn. */
    public static final int HUNTSMAN_EGG_BASE = 0xFFFFFF;
    public static final int HUNTSMAN_EGG_SPOTS = 0xFFFFFF;
    /** The Emberdactyl's and its young's spawn eggs are drawn whole (tools/eggs/eggs.py; option 1 of each until the
     * user picks), so they're tinted white: they show as drawn. */
    public static final int EMBERDACTYL_EGG_BASE = 0xFFFFFF;
    public static final int EMBERDACTYL_EGG_SPOTS = 0xFFFFFF;
    public static final int EMBERYOUNG_EGG_BASE = 0xFFFFFF;
    public static final int EMBERYOUNG_EGG_SPOTS = 0xFFFFFF;
    /** The Frostfolk's three spawn eggs (boss/frostfolk/FolkRole.Kind: warriors, workers, the elder; the user, October 24,
     * 2026): all their hoods' blue, each kind's own spots. */
    public static final int FROSTFOLK_EGG_BASE = 0x22406E;
    /** Warriors' egg: glacier blue spots; workers': straw. */
    public static final int FROSTFOLK_WARRIOR_EGG_SPOTS = 0x6FA8D6;
    public static final int FROSTFOLK_WORKER_EGG_SPOTS = 0xD9B866;
    /** The elder: antler gold. */
    public static final int FROSTFOLK_ELDER_EGG_SPOTS = 0xE0B95A;
    /** Snared (his bola, his aimed shot): the effect's swirl. */
    public static final int HUNTSMAN_SNARED = 0xA8D8F0;
    /** The [Summon the Huntsman] button his arena's message has. */
    public static final int HUNTSMAN_COMMAND_BUTTON = 0x96D2F0;
    /** The Emberdactyl arena's [Summon the Emberdactyl] chat button (ember orange). */
    public static final int EMBERDACTYL_COMMAND_BUTTON = 0xFF7A2E;

    /** Cinder Colossus trophy: the item's name, lava orange. Used in boss/trophy/ColossusTrophyItem. */
    public static final int TROPHY_NAME = 0xFF8A1F;

    /** Cinder Colossus trophy: the tooltip line naming its design. Used in boss/trophy/ColossusTrophyItem. */
    public static final ChatFormatting TROPHY_TOOLTIP = ChatFormatting.GRAY;

    /** Cinder Colossus trophy: the tooltip hint "Right-click to change its pose". Used in boss/trophy/ColossusTrophyItem. */
    public static final ChatFormatting TROPHY_HINT = ChatFormatting.GRAY;

    /** Cinder Colossus trophy: the ember dust puffed out when it's right-clicked to a new pose. Used in boss/trophy/ColossusTrophyBlock. */
    public static final int TROPHY_CYCLE_DUST = 0xFF6A1F;

    /** Cinder Colossus, Shell and Cracking stages: the sparks where an arrow (any projectile) glances off its stone. Used in boss/golem/CinderColossus. */
    public static final int COLOSSUS_RANGED_SPARK = 0xFFC45A;

    /** Cinder Colossus, Lava Core stage: the embers left when an arrow (any projectile) burns up in its lava. Used in boss/golem/CinderColossus. */
    public static final int COLOSSUS_RANGED_EMBER = 0xFF6A1F;

    /** Rat King: the green sparks along the arc his staff sweeps through. Used in boss/ratking/RatKingAttackGoal. */
    public static final int RAT_KING_SWEEP_TRAIL = 0x79C93A;

    /** Rat King's poison ball: its brownish-green trail and burst dust, and the darker specks in it. Used in boss/ratking/PlagueBall. */
    public static final int PLAGUE_BALL_TRAIL = 0x6E7A34;
    public static final int PLAGUE_BALL_TRAIL_DARK = 0x4A4A22;

    /** Rat King's poison cloud: its brownish-green dust, and the darker specks in it. Used in boss/ratking/PoisonCloud. */
    public static final int POISON_CLOUD = 0x7F8A3C;
    public static final int POISON_CLOUD_DARK = 0x575A2A;

    /** Rat King's boss bar: the name over it, normal and in the Rage (as the bar previews draw it). Used in boss/client/DrossBossBars. */
    public static final int RAT_KING_BAR_NAME = 0xFFFFFF;
    public static final int RAT_KING_BAR_NAME_RAGE = 0xFFBEB0;
    /** The Huntsman's boss bars: the names over them (as tools/huntsman/bossbars.py's previews draw them): the Wild Hunt
     * (frost white), the Huntsman (pale ice), the Alpha Moose (pale amber), and either one angry (pale red). Used in
     * boss/client/DrossBossBars. */
    public static final int HUNTSMAN_BAR_NAME_WILD = 0xECF6FC;
    public static final int HUNTSMAN_BAR_NAME_HUNTER = 0xCEEAFA;
    public static final int HUNTSMAN_BAR_NAME_MOOSE = 0xFCE4B8;
    public static final int HUNTSMAN_BAR_NAME_ANGRY = 0xFFB2A2;
    /** The Huntsman's boss bar showcase: its chat button (the other set of bars). */
    public static final int HUNTSMAN_BAR_BUTTON = 0x96D2F0;
    /** The hunter village showcase (/dross showcase frostfolk_villages): its [go] buttons (pale ice) and the [overview]
     * button (snow white). Used in command/HunterVillageShowcase. */
    public static final int HUNTER_VILLAGE_BUTTON = 0x96D2F0;
    public static final int HUNTER_VILLAGE_OVERVIEW_BUTTON = 0xF2F8FC;

    /** The "[Summon the Rat King]" button in /dross boss arena ratking's chat message: poison green. Used in boss/BossCommands. */
    public static final int RAT_KING_COMMAND_BUTTON = 0x8FD14F;

    /** Rage Wand: its tooltip line saying what it does. Used in boss/rage/RageWandItem. */
    public static final ChatFormatting RAGE_WAND_TOOLTIP = ChatFormatting.GRAY;

    /** The Rage effect's colour, an angry red (its swirl is hidden; raged mobs show their team's colour). Used in boss/rage/RageEffect. */
    public static final int RAGE_EFFECT = 0xD01C1C;

    /** Rat King trophy: the item's name, poison green. Used in boss/ratking/trophy/RatKingTrophyItem. */
    public static final int RAT_KING_TROPHY_NAME = 0x8FD14F;

    /** Rat King trophy: the tooltip line naming its design. Used in boss/ratking/trophy/RatKingTrophyItem. */
    public static final ChatFormatting RAT_KING_TROPHY_TOOLTIP = ChatFormatting.GRAY;

    /** Rat King trophy: the tooltip hint "Right-click to change its pose". Used in boss/ratking/trophy/RatKingTrophyItem. */
    public static final ChatFormatting RAT_KING_TROPHY_HINT = ChatFormatting.GRAY;

    /** Rat King trophy: the green dust puffed out when it's right-clicked to a new pose. Used in boss/ratking/trophy/RatKingTrophyBlock. */
    public static final int RAT_KING_TROPHY_CYCLE_DUST = 0x79C93A;

    /** Rat King trophy: the little glint of poison green at his staff's orb now and then. Used in boss/ratking/trophy/client/RatKingTrophyParticles. */
    public static final int RAT_KING_TROPHY_GLINT = 0xA6EC5B;

    /** Rat King trophy (Ground Pound): the green dust where his staff's foot strikes. Used in boss/ratking/trophy/client/RatKingTrophyParticles. */
    public static final int RAT_KING_TROPHY_SLAM_DUST = 0x79C93A;

    /** Huntsman trophy: the item's name, glacier blue (like his boss bar). Used in boss/huntsman/trophy/HuntsmanTrophyItem. */
    public static final int HUNTSMAN_TROPHY_NAME = 0x9ED2F0;

    /** Huntsman trophy: the tooltip line naming its design. Used in boss/huntsman/trophy/HuntsmanTrophyItem. */
    public static final ChatFormatting HUNTSMAN_TROPHY_TOOLTIP = ChatFormatting.GRAY;

    /** Huntsman trophy: the tooltip hint "Right-click to change its pose". Used in boss/huntsman/trophy/HuntsmanTrophyItem. */
    public static final ChatFormatting HUNTSMAN_TROPHY_HINT = ChatFormatting.GRAY;

    /** Huntsman trophy: the frost puffed out when it's right-clicked to a new pose. Used in boss/huntsman/trophy/HuntsmanTrophyBlock. */
    public static final int HUNTSMAN_TROPHY_CYCLE_DUST = 0xDCEFFA;

    /** Huntsman trophy: the Alpha Moose's frosty breath now and then. Used in boss/huntsman/trophy/client/HuntsmanTrophyParticles. */
    public static final int HUNTSMAN_TROPHY_BREATH = 0xE8F3FA;

    /** Emberdactyl trophy: the item's name, lava orange. Used in boss/emberdactyl/trophy/EmberTrophyItem. */
    public static final int EMBERDACTYL_TROPHY_NAME = 0xFF8A3D;

    /** Emberdactyl trophy: the tooltip line naming its design. Used in boss/emberdactyl/trophy/EmberTrophyItem. */
    public static final ChatFormatting EMBERDACTYL_TROPHY_TOOLTIP = ChatFormatting.GRAY;

    /** Emberdactyl trophy: the tooltip hint "Right-click to change its pose". Used in boss/emberdactyl/trophy/EmberTrophyItem. */
    public static final ChatFormatting EMBERDACTYL_TROPHY_HINT = ChatFormatting.GRAY;

    /** Emberdactyl trophy: the embers puffed out when it's right-clicked to a new pose. Used in boss/emberdactyl/trophy/EmberTrophyBlock. */
    public static final int EMBERDACTYL_TROPHY_CYCLE_DUST = 0xFF7A2E;

    /** Emberdactyl trophy: an ember drifting down from a wing tip now and then. Used in boss/emberdactyl/trophy/client/EmberTrophyParticles. */
    public static final int EMBERDACTYL_TROPHY_EMBER = 0xFF9A3C;

    /** Lord of the Flock trophy: its name, in his green. Used in boss/trickster/trophy/TricksterTrophyItem. */
    public static final int TRICKSTER_TROPHY_NAME = 0x9BE04A;   // (his green, TRICKSTER_GLOW)

    /** Lord of the Flock trophy: the tooltip line naming its design. Used in boss/trickster/trophy/TricksterTrophyItem. */
    public static final ChatFormatting TRICKSTER_TROPHY_TOOLTIP = ChatFormatting.GRAY;

    /** Lord of the Flock trophy: the tooltip hint "Right-click to change its pose". Used in boss/trickster/trophy/TricksterTrophyItem. */
    public static final ChatFormatting TRICKSTER_TROPHY_HINT = ChatFormatting.GRAY;

    /** Lord of the Flock trophy: the specks of his green puffed out when it's turned to a new pose. Used in boss/trickster/trophy/TricksterTrophyBlock. */
    public static final int TRICKSTER_TROPHY_CYCLE_DUST = 0x9BE04A;   // (his green, TRICKSTER_GLOW)

    /**
     * Rage Wand teams (the user's request, October 16): each team's colour, for the dust over its raged mobs, the burst
     * when one is raged or switches team, and the team's name on the action bar and in the wand's tooltip. Used in
     * boss/rage/RageTeam. (The wand's crystal in each colour is drawn by tools/ragewand/draw.py.) Blue is the Dross's
     * own electric blue.
     */
    public static final int RAGE_TEAM_BLUE = PALETTE_MAIN;
    public static final int RAGE_TEAM_RED = 0xE8261F;
    public static final int RAGE_TEAM_GREEN = 0x3CCF3A;
    public static final int RAGE_TEAM_YELLOW = 0xFFD22E;
    public static final int RAGE_TEAM_PURPLE = 0xA642EA;

    /** Rage Wand: the gray hint line "Right-click to change team" in its tooltip. Used in boss/rage/RageWandItem. */
    public static final ChatFormatting RAGE_WAND_HINT = ChatFormatting.DARK_GRAY;

    /**
     * The Emberdactyl (the Fire Necromancer's pterosaur): the embers that fall from its wings as it flies (the user,
     * October 27, 2026: "as he flies fire needs to fall from his wings like particles"), glowing orange, cooling to a
     * dark red as they drift down. Used in boss/fire/client/EmberWingFire.
     */
    public static final int EMBERDACTYL_WING_EMBER = 0xFF8A26;
    public static final int EMBERDACTYL_WING_EMBER_COOL = 0x6A1406;
    /** The Emberdactyl's boss bars: the name over them (as tools/fire/bossbars.py's previews draw it): the adult's pale
     * ember amber, the young reborn's brighter, hotter yellow. Used in boss/client/DrossBossBars. */
    public static final int EMBERDACTYL_BAR_NAME_ADULT = 0xFFD6A0;
    public static final int EMBERDACTYL_BAR_NAME_YOUNG = 0xFFF0B0;
    /** /dross showcase hermit_caves and /dross goto hermit_cave (the Cinder Hermit's caves): the [go] buttons in ember
     * orange, the [overview] button a pale ash white. Used in command/HermitCaveShowcase. */
    public static final int HERMIT_CAVE_BUTTON = 0xFFA45A;
    public static final int HERMIT_CAVE_OVERVIEW_BUTTON = 0xEFE4DA;

    /** The Pallbearer's spawn egg (the Cinder Wastes, boss/cinder): soot-black bone with ember spots (his coffin's fire).
     *  Used in registry/ModItems. */
    public static final int PALLBEARER_EGG_BASE = 0x241F1C;
    public static final int PALLBEARER_EGG_SPOTS = 0xF2762A;
    /** The Cinder Hermit's spawn egg (boss/cinder): its bronze shell with magma-red spots (its big claw). Used in
     *  registry/ModItems. */
    public static final int CINDER_HERMIT_EGG_BASE = 0x8A6232;
    public static final int CINDER_HERMIT_EGG_SPOTS = 0xC9381A;
    /** The Silverwood Giant's spawn egg (boss/giant): its ashen, cold-grey skin with spots of its glowing electric blue
     *  eyes (the Dross's main blue). Used in registry/ModItems. */
    public static final int SILVERWOOD_GIANT_EGG_BASE = 0x6F737B;
    public static final int SILVERWOOD_GIANT_EGG_SPOTS = PALETTE_MAIN;
    /** "Magic protects this block." over the hotbar, mining a boss's home before beating it (pale electric blue, like
     *  the land wards' line). Used in boss/BossGrounds. */
    public static final int BOSS_GROUNDS_TEXT = PALETTE_HIGHLIGHT;
    /** The health tags over the Dross's bosses (/dross health_tags, boss/BossHealthTags): the heart, the numbers by how
     *  much health is left (over 60%, over 30%, the rest), the slash and full health, and the dark plate behind them. */
    public static final int BOSS_HEALTH_TAG_HEART = 0xFF3B3B;
    public static final int BOSS_HEALTH_TAG_HIGH = 0x6BE36B;
    public static final int BOSS_HEALTH_TAG_MID = 0xFFD23F;
    public static final int BOSS_HEALTH_TAG_LOW = 0xFF5A3C;
    public static final int BOSS_HEALTH_TAG_MAX = 0xD0D4DC;
    public static final int BOSS_HEALTH_TAG_PLATE = 0x000000;

    /**
     * The elemental knights' spawn eggs (boss/knight/KnightKind, November 2026): each knight's armour for the egg, its
     * element's glow for the spots. Used in boss/knight/KnightKind (registry/ModItems makes the eggs).
     * Now white (November 29, 2026): the eggs are drawn whole (tools/eggs/knight_eggs.py, like the bosses'), so the
     * two tints change nothing; the old pairs are in boss-previews/knights/spawn_eggs/round1_colours/.
     */
    public static final int KNIGHT_THAWED_AXE_EGG_BASE = 0xFFFFFF;
    public static final int KNIGHT_THAWED_AXE_EGG_SPOTS = 0xFFFFFF;
    public static final int KNIGHT_THAWED_SPEAR_EGG_BASE = 0xFFFFFF;
    public static final int KNIGHT_THAWED_SPEAR_EGG_SPOTS = 0xFFFFFF;
    public static final int KNIGHT_WARDEN_EGG_BASE = 0xFFFFFF;
    public static final int KNIGHT_WARDEN_EGG_SPOTS = 0xFFFFFF;
    public static final int KNIGHT_SPOREBOUND_EGG_BASE = 0xFFFFFF;
    public static final int KNIGHT_SPOREBOUND_EGG_SPOTS = 0xFFFFFF;
    public static final int KNIGHT_CINDER_EGG_BASE = 0xFFFFFF;
    public static final int KNIGHT_CINDER_EGG_SPOTS = 0xFFFFFF;
    public static final int KNIGHT_FLAMEHAND_EGG_BASE = 0xFFFFFF;
    public static final int KNIGHT_FLAMEHAND_EGG_SPOTS = 0xFFFFFF;
    public static final int KNIGHT_WRECK_EGG_BASE = 0xFFFFFF;
    public static final int KNIGHT_WRECK_EGG_SPOTS = 0xFFFFFF;
    public static final int KNIGHT_STORMBLADE_EGG_BASE = 0xFFFFFF;
    public static final int KNIGHT_STORMBLADE_EGG_SPOTS = 0xFFFFFF;
    public static final int KNIGHT_GEODE_EGG_BASE = 0xFFFFFF;
    public static final int KNIGHT_GEODE_EGG_SPOTS = 0xFFFFFF;
    public static final int KNIGHT_ROCKFALL_EGG_BASE = 0xFFFFFF;
    public static final int KNIGHT_ROCKFALL_EGG_SPOTS = 0xFFFFFF;
    /**
     * The elemental knights' attacks (boss/knight/KnightMoves): the Blight Warden's poison rain and the Sporebound's
     * spores (poison greens), the thunder knights' sparks and the Stormblade's lightning trail (the Dross's electric
     * blue and its highlight), the Geode Knight's amethyst dust.
     */
    public static final int KNIGHT_POISON_RAIN = 0x7CC236;
    public static final int KNIGHT_POISON_RAIN_DARK = 0x4E7A1E;
    public static final int KNIGHT_SPORES = 0xA8D85A;
    public static final int KNIGHT_SPARK = PALETTE_MAIN;
    public static final int KNIGHT_SPARK_BRIGHT = PALETTE_HIGHLIGHT;
    public static final int KNIGHT_AMETHYST_DUST = 0xB070E8;
    /** The knights' extra effects (boss/knight/KnightEffects): frost (the Thawed's breath, the spear's streak) and
     *  stone dust (the earth knights' blows and shockwaves). */
    public static final int KNIGHT_FROST = 0xDCF2FF;
    public static final int KNIGHT_STONE_DUST = 0x8A8478;

    /**
     * The Lord of the Flock (boss/trickster, Blightwood's trickster; the Plague Necromancer's colours, never the Dross
     * blue): his spawn egg is drawn whole (his hat with a crow on its brim, his sack face and tears, his popped collar:
     * the user's pick, F2-2, December 19, 2026; tools/eggs/trickster_eggs.py), so it's tinted white: it shows as drawn.
     * The Plague Crow's: soot-black feathers, spots of the oily green sheen on them (its eyes are dark, a real crow's).
     * Used in registry/ModItems.
     */
    public static final int TRICKSTER_EGG_BASE = 0xFFFFFF;
    public static final int TRICKSTER_EGG_SPOTS = 0xFFFFFF;
    /** His poison green (the light in his collar, his eyes' glow): the glow round him on his CurseForge pictures
     *  (tools/icon/draw_page_art.py; his egg's spots until it was drawn). */
    public static final int TRICKSTER_GLOW = 0x9BE04A;
    public static final int PLAGUE_CROW_EGG_BASE = 0x15131A;
    public static final int PLAGUE_CROW_EGG_SPOTS = 0x5D3F7F;
    /** His straw (a clone popping, him sinking into the ground, his body's last puff), a crow's feathers as it crumbles,
     *  and his rotten pumpkin's trail and splat (poison green, rotten orange-brown). Used in boss/trickster. */
    public static final int TRICKSTER_STRAW = 0xC9B26A;
    public static final int PLAGUE_CROW_FEATHER = 0x23222A;
    public static final int TRICKSTER_GOURD_TRAIL = 0x8FD14F;
    public static final int TRICKSTER_GOURD_SPLAT = 0x7A5A26;
    /** The puff of green smoke his scythe appears in among his crows in the opening (arm): a bright poison green and
     *  a darker one under it. Used in boss/trickster. */
    public static final int TRICKSTER_SCYTHE_PUFF = 0x7FE04A;
    public static final int TRICKSTER_SCYTHE_PUFF_DARK = 0x3E7A24;
    /** The round 2 moves (December 16, 2026): the thrown scythe's poison-green trail, the dead corn's dust, the spores a
     *  popped scarecrow leaves, the crow torrent's dark smoke. Used in boss/trickster. */
    public static final int TRICKSTER_SCYTHE_TRAIL = 0x6FC23E;
    public static final int TRICKSTER_CORN_DUST = 0x8A7B4A;
    public static final int TRICKSTER_SPORE = 0x9BC53A;
    public static final int TRICKSTER_TORRENT_SMOKE = 0x1B1A20;
    /** His [Summon the Lord of the Flock] button in /dross boss arena bedrock (a sickly yellow-green). Used in
     *  boss/BossCommands. */
    public static final int TRICKSTER_COMMAND_BUTTON = 0xB8DE5C;
    /** His boss bar's name, "Lord of the Flock", in all three stages' looks (a pale blight green; the bar itself is drawn
     *  from its texture, tools/trickster/bossbars.py, which uses the same colour). Used in boss/client/DrossBossBars. */
    public static final int TRICKSTER_BAR_NAME = 0xCEF096;
    /** His stage 3 blood red (the brightest of the red his green turns to over his stage 3 laugh,
     *  tools/trickster/looks.py's RED): the glow round his red look on his CurseForge card (tools/icon/draw_page_art.py). */
    public static final int TRICKSTER_STAGE3_RED = 0xEC4622;

    // ---------------------------------------------------------------- Helpers

    /** Red part of an 0xRRGGBB color, from 0 to 1. */
    public static float red(int rgb) {
        return ((rgb >> 16) & 0xFF) / 255.0F;
    }

    /** Green part of an 0xRRGGBB color, from 0 to 1. */
    public static float green(int rgb) {
        return ((rgb >> 8) & 0xFF) / 255.0F;
    }

    /** Blue part of an 0xRRGGBB color, from 0 to 1. */
    public static float blue(int rgb) {
        return (rgb & 0xFF) / 255.0F;
    }

    /** An 0xRRGGBB color as a vector, for DustParticleOptions. */
    public static Vector3f vector(int rgb) {
        return new Vector3f(red(rgb), green(rgb), blue(rgb));
    }
}
