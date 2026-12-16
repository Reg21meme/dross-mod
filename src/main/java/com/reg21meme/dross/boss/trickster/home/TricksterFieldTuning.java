package com.reg21meme.dross.boss.trickster.home;

/**
 * Every number of the Rotting Field, the Lord of the Flock's home (BOSS_PLAN.md, "His home: the Rotting Field"): where
 * the boss-site planner fits it, how it's fitted to the ground, when he comes and how far his keeper looks.
 */
public final class TricksterFieldTuning
{
    // ---- Where it fits (the planner's fit test, TricksterFieldFinder) ----

    /** Every column within this many blocks of its middle must be Blightwood (the template reaches 28 out, its blend 8 more). */
    public static final int FIT_RADIUS = 44;
    /** ...in a group where no patch has that much room, within this many (the roomiest patch). */
    public static final int RELAXED_FIT_RADIUS = 36;
    /** The land under its footprint may differ by at most this much (its 10th to its 90th percentile). */
    public static final int MAX_RELIEF = 6;
    /** ...and in the roomiest patch of a group where none fits. */
    public static final int RELAXED_MAX_RELIEF = 12;
    /** The patch's deepest spots tried, at least this far apart. */
    public static final int FINDER_SPOTS = 10;
    public static final int FINDER_SPOT_SPACING = 32;
    /** The land is read every this many blocks. */
    public static final int FIT_SAMPLE_STEP = 4;
    /** The way in faces the side whose land, this far out and past, is nearest the field's own level. */
    public static final int FRONT_FROM = 30;
    public static final int FRONT_TO = 40;

    // ---- Fitting it to the ground (TricksterFieldPiece) ----

    /** The staircase back to the land reaches this far round the footprint. */
    public static final int BLEND = 8;
    /** At most this much foundation under the footprint (a ravine isn't filled up). */
    public static final int FOUNDATION = 8;
    /** Small caves and dips this far under the floor are filled. */
    public static final int DIP_FILL = 5;
    public static final int SOIL_DEPTH = 3;
    /** The piece's box reaches this far over the template's top. */
    public static final int ABOVE = 4;
    public static final int GROUND_SEARCH = 40;

    // ---- Him at home (TricksterFieldKeeper) ----

    /** He comes once a player (not a spectator) is within this many blocks of his post. */
    public static final double KING_RANGE = 96.0D;
    /** The land's trees are felled once a player is within this many blocks. */
    public static final double TIDY_RANGE = 256.0D;
    /** How often (server ticks) the keeper looks at the fields near players. */
    public static final int CHECK_INTERVAL_TICKS = 20;
    /** Fields are looked for within this many blocks of a player (the planner's answer). */
    public static final int SEARCH_RADIUS = 300;
    /** A living field-keeper boss found further than this from his field's box is put back on his post (every look). */
    public static final int HOME_MARGIN = 120;
    /** How far past its template a tree grown into it is followed when felled. */
    public static final int TIDY_REACH = 16;
    /** He hangs this far in front of his post's logs (blocks along the way in): the animator's POST_BEHIND. */
    public static final double POST_BEHIND = com.reg21meme.dross.boss.trickster.TricksterAnims.POST_BEHIND;

    // ---- The test and showcase builds ----

    /** The showcase and the arena put the field's middle this far in front of you. */
    public static final int SHOW_AHEAD = 34;

    private TricksterFieldTuning() {}
}
