package com.reg21meme.dross.boss.trickster;

/**
 * Every number of the Lord of the Flock's fight ({@link Trickster}, his clones {@link TricksterClone}, his crows
 * {@link PlagueCrow}, his rotten pumpkin {@link RotGourd}; tools/trickster/BOSS_PLAN.md, "The fight"). Distances in
 * blocks, speeds in blocks a tick (20 ticks a second), damage in half-hearts (Minecraft's points), times in ticks.
 * Each stage's numbers are {stage 1, stage 2, stage 3}.
 */
public final class TricksterTuning
{
    // ---------------------------------------------------------------- him

    /** His health (the user, December 16, 2026: 350; 300 before). */
    public static final double HEALTH = 350.0D;
    public static final double ARMOR = 8.0D;
    public static final double ARMOR_TOUGHNESS = 2.0D;
    /** A coat on the wind, but it never gets knocked about. */
    public static final double KNOCKBACK_RESISTANCE = 1.0D;
    public static final double FOLLOW_RANGE = 48.0D;
    /** Woken on his post, he floats this many blocks away from it (from his wake's free moment), over this many ticks,
     *  so taking his scythe and his opening laugh clear it (Trickster.tickPostDrift). */
    public static final double POST_DRIFT = 1.0D;
    public static final int POST_DRIFT_TICKS = 12;
    public static final int XP = 50;
    /** His hitbox (the coat, from its hem to the top of its hat), and how far over the model's ground his position is:
     *  the model hovers a block over its own ground, so the hitbox starts there and low things pass under the hem. */
    public static final float WIDTH = 1.6F;
    public static final float HEIGHT = 5.5F;
    public static final double HOVER = 1.0D;
    /** The stage lines: a share of his full health (100-80%, 80-37.5%, 37.5-0%). A hit never takes him past one. */
    public static final float STAGE2_SHARE = 0.8F;
    public static final float STAGE3_SHARE = 0.375F;
    /** His moves' damage, times this by stage (stage 2 x1.2, stage 3 x1.3; stage 2 was x1.15 until December 19, 2026). */
    public static final float[] DAMAGE_SCALE = {1.0F, 1.2F, 1.3F};

    // ---------------------------------------------------------------- waking

    /** A player (not creative or spectator) this near wakes him (or a hit). */
    public static final double WAKE_RANGE = 16.0D;
    /** He looks for someone to wake for every this many ticks. */
    public static final int WAKE_CHECK_EVERY = 5;
    /** His boss bar is shown to players this near once he's awake. */
    public static final double BOSS_BAR_RANGE = 48.0D;
    /** His bar's name is this and his stage's look ("stage1", "stage2", "stage3": the user's three picks, drawn from
     *  boss/client/TricksterBarArt by the client's DrossBossBars; each named "Lord of the Flock"). */
    public static final String BAR_KEY_PREFIX = "boss.dross.trickster.bar.";

    /** The bar's name in this stage (1-3). */
    public static String barKey(int stage)
    {
        return BAR_KEY_PREFIX + "stage" + Math.max(1, Math.min(3, stage));
    }

    // ---------------------------------------------------------------- his looks (round 4, December 18, 2026)

    /** Ticks his green takes to turn blood red as stage 3 starts (and back at a reset): during the stage 3 laugh. The
     *  red comes on with stage 3 on him, his clones, his crows' eyes, his thrown scythe and gourds; poison stays green.
     *  (Asleep on his post and dead, his glowing green is the dead corn's hay beige: his {@code glow}.) */
    public static final int EVIL_FADE_TICKS = 30;
    /** He passes his look on to his clones and his crows every this many ticks. */
    public static final int EVIL_SHARE_EVERY = 5;

    // ---------------------------------------------------------------- moving (he floats, never walks)

    /** Gliding after his target: about 7 blocks a second (a sprinting player is 5.6), stage 3 about 8.5. */
    public static final double[] CHASE_SPEED = {0.35D, 0.375D, 0.425D};
    /** How fast his speed eases towards what he wants (share of the gap a tick): no jerks. */
    public static final double ACCEL = 0.22D;
    /** Chasing, he stops this far (horizontally) from his target. */
    public static final double CHASE_STOP = 2.6D;
    /** He turns at most this many degrees a tick, easing in ({@link #TURN_EASE} of the gap a tick). */
    public static final float TURN_MAX = 20.0F;
    public static final float TURN_EASE = 0.4F;
    /** His height: eased towards the ground under him (and a little ahead) plus {@link #HOVER}, this share of the gap a
     *  tick, at most {@link #RISE_MAX} up or {@link #FALL_MAX} down a tick. */
    public static final double HEIGHT_EASE = 0.3D;
    public static final double RISE_MAX = 0.45D;
    public static final double FALL_MAX = 0.35D;
    /** He looks this many ticks of his flight ahead for higher ground. */
    public static final double LOOK_AHEAD_TICKS = 6.0D;
    /** Blocked by a wall, he rises at least this fast. */
    public static final double CLIMB_ON_BUMP = 0.3D;
    /** Over this speed his glide loop shows, under {@link #GLIDE_STILL} for {@link #GAIT_HOLD} ticks it stops. */
    public static final double GLIDE_MOVING = 0.07D;
    public static final double GLIDE_STILL = 0.035D;
    public static final int GAIT_HOLD = 5;
    /** His glide loop plays as made at this speed, faster or slower at others (kept to {@link #PACE_MIN}-{@link #PACE_MAX}). */
    public static final double GLIDE_PACE_SPEED = 0.35D;
    public static final double DASH_PACE_SPEED = 0.7D;
    public static final float PACE_MIN = 0.6F;
    public static final float PACE_MAX = 1.6F;
    /** A pace change smaller than this isn't sent. */
    public static final float PACE_STEP = 0.05F;
    /** With nobody to fight he drifts back to where he started once he's this far from it. */
    public static final double HOME_DRIFT = 16.0D;
    public static final double HOME_SPEED = 0.15D;

    // ---------------------------------------------------------------- picking a move (TricksterMove)

    /** Ticks between moves (stage 3: 5). */
    public static final int[] PAUSE = {8, 8, 5};
    /** His moves come back this much sooner by stage (their cooldowns times this). */
    public static final float[] COOLDOWN_SCALE = {1.0F, 0.85F, 0.7F};
    /** The distance bands his move table reads (close up to the first, mid, far, very far past the last). */
    public static final double BAND_CLOSE = 6.5D;
    public static final double BAND_MID = 14.0D;
    public static final double BAND_FAR = 24.0D;
    /** Each move's chance by stage ({stage 1, 2, 3}) and band ({close, mid, far, very far}); a move that can't be made
     *  now drops out and the rest share its chance. Close up each stage's weights add to 100 (the user's shares,
     *  December 19, 2026). */
    public static final int[][] SWIPE_WEIGHTS = {{55, 0, 0, 0}, {44, 0, 0, 0}, {37, 0, 0, 0}};
    public static final int[][] DASH_WEIGHTS = {{0, 50, 40, 20}, {0, 45, 40, 15}, {0, 50, 45, 25}};
    public static final int[][] SEND_CROWS_WEIGHTS = {{25, 30, 30, 40}, {15, 25, 25, 40}, {0, 0, 25, 35}};
    public static final int[][] LOB_WEIGHTS = {{10, 20, 30, 40}, {11, 30, 35, 45}, {9, 25, 30, 40}};
    /** The round 2 moves (BOSS_PLAN.md): the scythe boomerang (all stages), the corn, the fake laugh (stages 2-3), the crow
     *  torrent (stage 3). The Field of Scarecrows and the Posts aren't rolled: they come on a timer and at the stage lines. */
    public static final int[][] SCYTHE_WEIGHTS = {{10, 25, 25, 0}, {0, 20, 20, 0}, {0, 20, 20, 0}};
    public static final int[][] CORN_WEIGHTS = {{0, 0, 0, 0}, {10, 20, 20, 0}, {9, 20, 20, 0}};
    public static final int[][] FAKE_LAUGH_WEIGHTS = {{0, 0, 0, 0}, {10, 25, 0, 0}, {10, 25, 0, 0}};
    public static final int[][] TORRENT_WEIGHTS = {{0, 0, 0, 0}, {0, 0, 0, 0}, {25, 35, 0, 0}};
    /** The crow line (stages 2-3; the user, December 17, 2026: "a later stage attack where he sends a line of crows that
     *  knock you back and go back to him"): mid and far. */
    public static final int[][] CROW_LINE_WEIGHTS = {{0, 0, 0, 0}, {10, 25, 25, 0}, {10, 50, 25, 0}};

    // ---------------------------------------------------------------- the swipe

    /** He starts a swipe from this near and lunges in during its wind-up until he's within {@link #SWIPE_LUNGE_TO}. */
    public static final double SWIPE_START_RANGE = 6.5D;
    public static final double SWIPE_LUNGE_TO = 2.8D;
    public static final double SWIPE_LUNGE_SPEED = 0.32D;
    /** He keeps turning to his target until this many ticks before a rake lands. */
    public static final int SWIPE_COMMIT = 3;
    /** Each rake hits everything within this reach (from his middle to their box) in this arc (degrees, in front). */
    public static final double SWIPE_REACH = 4.5D;
    public static final float SWIPE_ARC = 150.0F;
    /** The rakes' damage: left 4 hearts, right 4.5, the third (stage 3) 5 (each +0.5: the user, December 19, 2026). */
    public static final float SWIPE_DAMAGE_1 = 8.0F;
    public static final float SWIPE_DAMAGE_2 = 9.0F;
    public static final float SWIPE_DAMAGE_3 = 10.0F;
    /** Knocked back this hard (and up this much). */
    public static final double SWIPE_KNOCKBACK = 0.9D;
    public static final double SWIPE_LIFT = 0.25D;
    public static final int SWIPE_COOLDOWN = 24;

    // ---------------------------------------------------------------- the dash

    /** A fast lunge in from this far (with a clear line to them), about 14 blocks a second. */
    public static final double DASH_MIN = 8.0D;
    public static final double DASH_MAX = 40.0D;
    public static final double DASH_SPEED = 0.7D;
    /** In a dash his speed eases in this much quicker (share of the gap a tick): a lunge, not a glide. */
    public static final double DASH_ACCEL = 0.45D;
    /** At most this long; it aims this far past where they'll be (blocks of their movement, at most {@link #DASH_LEAD_MAX}). */
    public static final int DASH_MAX_TICKS = 60;
    public static final double DASH_LEAD_MAX = 4.0D;
    /** Within this of his target at the end of a dash, he goes straight into a swipe. */
    public static final double DASH_INTO_SWIPE = 4.2D;
    /** The dash's loop blends in this fast (ticks). */
    public static final int DASH_BLEND = 2;
    public static final int DASH_COOLDOWN = 80;

    // ---------------------------------------------------------------- sending the crows

    /** How many crows he sends (the ones still on him), by stage. */
    public static final int[] CROWS_SENT = {4, 6, 8};
    /** He sends them only with at least this many on him, at someone within {@link #SEND_CROWS_RANGE}. */
    public static final int SEND_CROWS_MIN = 2;
    public static final double SEND_CROWS_RANGE = 32.0D;
    public static final int SEND_CROWS_COOLDOWN = 220;
    /** Without a crow of its own moment in the animation, the crows leave one after another over this many ticks. */
    public static final int CROW_LAUNCH_SPREAD = 8;
    /** A perch whose crow is gone (swatted) gets a new crow flying in from afar every this many ticks. */
    public static final int CROW_REGROW_EVERY = 300;
    public static final double CROW_REGROW_FROM = 18.0D;

    // ---------------------------------------------------------------- the rotten pumpkin

    public static final double LOB_MIN = 5.0D;
    public static final double LOB_MAX = 28.0D;
    /** Its flight: this many ticks plus this many a block, kept to these. */
    public static final int LOB_FLIGHT_BASE = 14;
    public static final double LOB_FLIGHT_PER_BLOCK = 1.1D;
    public static final int LOB_FLIGHT_MIN = 18;
    public static final int LOB_FLIGHT_MAX = 44;
    /** It leads a moving target by at most this many blocks. */
    public static final double LOB_LEAD_MAX = 6.0D;
    public static final int LOB_COOLDOWN = 100;
    /** The gourd's fall (blocks a tick, a tick). */
    public static final double GOURD_GRAVITY = 0.05D;
    /** Its burst: this much within this reach, then a poison cloud this wide for this long, Poison II. */
    /** 4.5 hearts (4 until the user's "+0.5", December 19, 2026), and Poison II on whatever it hits, for this long. */
    public static final float GOURD_DAMAGE = 9.0F;
    public static final int GOURD_HIT_POISON_TICKS = 100;
    public static final int GOURD_HIT_POISON_AMPLIFIER = 1;
    public static final double GOURD_BURST_RADIUS = 1.5D;
    public static final float GOURD_CLOUD_RADIUS = 3.0F;
    public static final int GOURD_CLOUD_TICKS = 100;
    public static final int GOURD_CLOUD_AMPLIFIER = 1;

    // ---------------------------------------------------------------- the Field of Scarecrows

    /** About every 25 s (stages 2-3), and at each stage line. */
    public static final int FIELD_COOLDOWN = 500;
    /** He starts one only with his target this near. */
    public static final double FIELD_RANGE = 32.0D;
    /** His clones by stage (none in stage 1) and how many of them attack. The crows sit on nobody while it stands, they
     *  circle over his target (round 4, December 18, 2026; from December 16 to 18 they came down onto him alone). */
    /** (Stage 3 a lot, stage 2 half as many: the user, December 17, 2026, "stage 3 is a lot, stage 2 is less, maybe
     *  half"; 3 and 5 before.) */
    public static final int[] FIELD_CLONES = {0, 4, 8};
    public static final int[] FIELD_ATTACKERS = {0, 1, 2};
    /** His clones and copies never attack (the user, December 17, 2026: "sometimes the clones attack me, fix that"): in
     *  his Field of Scarecrows they all stand still, his posts' clones just pop when nobody found him (no fighting off
     *  their posts), and the Last Laugh's copies only laugh until they burst. True brings the attackers back
     *  (FIELD_ATTACKERS, POSTS_SPRING_FIGHT, the copies). */
    public static final boolean CLONES_ATTACK = false;
    /** They rise in a ring this far round his target. */
    public static final double FIELD_RING = 7.0D;
    /** Ticks he stays under the ground between sinking and rising (he moves to his spot at the first). */
    public static final int UNDER_TICKS = 8;
    /** The field lasts at most this long (then the clones pop by themselves). */
    public static final int FIELD_TICKS = 400;
    /** Resting in it he heals this much a tick (3 a second), at most {@link #HEAL_MAX} in one field. */
    public static final float HEAL_PER_TICK = 0.15F;
    public static final float HEAL_MAX = 30.0F;
    /** His Field of Scarecrows goes bad (the user, December 17, 2026: "make it a timer where once he heals back a certain
     *  amount of health his clones explode into poison floor effect, or even if you hit the regular one"): once he's
     *  healed this much in it (or rested as long as that takes, when he's at full health), every clone left explodes into
     *  a poison cloud on the ground and he fights on. A clone you hit bursts into its own cloud where it stood and the
     *  rest stand on (round 4, December 18, 2026, the user: "when I hit a clone it shouldn't ... break the others, I
     *  think it should drop a poison effect"; until then one hit set off all of them). Hit the real one and they only
     *  pop. */
    public static final float FIELD_POISON_HEAL = 24.0F;
    public static final int FIELD_POISON_AFTER_TICKS = Math.round(FIELD_POISON_HEAL / HEAL_PER_TICK);
    /** Each clone's poison floor: how far it reaches (blocks) and how long it lies (ticks; Poison I in it). */
    public static final float FIELD_POISON_RADIUS = 3.0F;
    public static final int FIELD_POISON_CLOUD_TICKS = 120;
    /** His heal and rest sounds every this many ticks while he rests. */
    public static final int HEAL_SOUND_EVERY = 40;
    /** The flock circles this high over his target, this wide, from his field's laugh until it ends (on nobody: round
     *  4, December 18, 2026), then flies home to him; it follows his target, every this many ticks. */
    public static final double FLOCK_HEIGHT = 7.0D;
    public static final double FLOCK_RADIUS = 5.0D;
    public static final int FLOCK_FOLLOW_EVERY = 5;

    // ---------------------------------------------------------------- his clones

    public static final double CLONE_HEALTH = 20.0D;
    public static final double CLONE_SPEED = 0.3D;
    /** An attacking clone swipes from this near, every this many ticks at most, 2.5 hearts a rake. */
    public static final double CLONE_SWIPE_RANGE = 4.0D;
    public static final int CLONE_SWIPE_COOLDOWN = 36;
    public static final float CLONE_DAMAGE = 5.0F;

    // ---------------------------------------------------------------- the scythe boomerang (M1)

    /** He throws it at a target this far (6-24 blocks), at most every 7 s (140 ticks). */
    public static final double SCYTHE_MIN = 3.0D;
    public static final double SCYTHE_MAX = 24.0D;
    public static final int SCYTHE_COOLDOWN = 140;
    /** It flies out at 1.1 blocks a tick to this far past where its target will be (at most {@link #SCYTHE_REACH_MAX}
     *  from where it left him), then back at 1.0 a tick, homing on where he floats. */
    public static final double SCYTHE_OUT_SPEED = 1.1D;
    public static final double SCYTHE_BACK_SPEED = 1.0D;
    public static final double SCYTHE_OVERSHOOT = 2.0D;
    /** Past its target it goes at most this far under the target's middle (never down its line into the ground). */
    public static final double SCYTHE_OVERSHOOT_DIP = 0.4D;
    public static final double SCYTHE_REACH_MAX = 26.0D;
    /** It comes back whatever after this long (5 s). It's home within this of its float spot. */
    public static final int SCYTHE_MAX_TICKS = 100;
    public static final double SCYTHE_HOME_REACH = 1.2D;
    /** It hits everything within this of its middle, once each way: 3 hearts (times his stage's scale), a small
     *  knockback, Poison I for 2 s. */
    public static final double SCYTHE_HIT_RADIUS = 1.4D;
    /** 4.2 hearts (3 until the user's "+1.2", December 19, 2026). */
    public static final float SCYTHE_DAMAGE = 8.4F;
    public static final double SCYTHE_KNOCKBACK = 0.35D;
    public static final int SCYTHE_POISON_TICKS = 40;
    public static final int SCYTHE_POISON_AMPLIFIER = 1;
    /** How fast it spins on screens (degrees a tick). */
    public static final float SCYTHE_SPIN = 48.0F;
    /** He waits this long before his next move after a catch, so it plays out (the pause is longer than the catch). */
    public static final int SCYTHE_CATCH_HOLD = 6;

    // ---------------------------------------------------------------- the corn (M4)

    /** He raises it at a target within this far, every 30 s (600 ticks). */
    public static final double CORN_RANGE = 24.0D;
    public static final int CORN_COOLDOWN = 600;
    /** The disc of corn round his target (12 blocks), on this share of its columns (about two in three). */
    public static final double CORN_RADIUS = 12.0D;
    public static final float CORN_DENSITY = 0.66F;
    /** It withers from the disc's edge inwards after this long (20 s; stage 3 25 s), the whole disc going in this many
     *  ticks (edge first, middle last). */
    public static final int[] CORN_LIFE = {0, 400, 500};
    public static final int CORN_WITHER_SPREAD = 40;
    /** A corn stalk's height in blocks (three parts). */
    public static final int CORN_HEIGHT = 3;
    /** Stalking: 2 lunges while it stands (2-3 until the user's "make his stalk a 2 round thing instead of 3",
     *  December 18, 2026); each stalk circles the target this far out (5-8 blocks) for 2-4 s. His scythe is away while
     *  he circles in the corn (it showed over the corn where he was: the user, the same day), back as he bursts out. */
    public static final int STALK_LUNGES_MIN = 2;
    public static final int STALK_LUNGES_MAX = 2;
    public static final double STALK_RADIUS_MIN = 5.0D;
    public static final double STALK_RADIUS_MAX = 8.0D;
    public static final int STALK_TICKS_MIN = 40;
    public static final int STALK_TICKS_MAX = 80;
    /** Stalking he glides this fast (blocks a tick); the circle he follows turns this much a tick (radians). All the
     *  corn's speeds 20% faster than before (the user, December 19, 2026). */
    public static final double STALK_SPEED = 0.6D;
    public static final double STALK_TURN = 0.108D;
    /** In stage 2, every corn after his first he stalks this much faster (the user, December 18, 2026: "after the first
     *  corn maze ... he is faster"). */
    public static final double STALK_SPEED_FAST = 0.78D;
    public static final double STALK_TURN_FAST = 0.1404D;
    /** Stalking clones by stage: in stage 3 two clones stalk the corn with him, spread round his circle, without
     *  scythes like him; a hit one bursts into a poison cloud where it was, and they burst up out of the corn with him
     *  and pop (the user, December 18, 2026: "for the harder version can you have clones of him that when you hit them
     *  have an area of poison, like the standing clones"). */
    public static final int[] STALK_CLONES = {0, 0, 2};
    /** Bursting out of the corn he lunges at this speed for the animation's length, then swipes. */
    public static final double STALK_LUNGE_SPEED = 0.66D;
    /** His hat's top over the ground while he stalks, and how often it sheds corn. */
    public static final double STALK_HAT_HEIGHT = 3.0D;
    public static final int STALK_SHED_EVERY = 2;
    /** The corn's rustle while he moves through it, every this many ticks. */
    public static final int STALK_RUSTLE_EVERY = 14;

    // ---------------------------------------------------------------- the fake laugh (M5)

    /** From 4-16 blocks, every 20 s (400 ticks). */
    public static final double FAKE_LAUGH_MIN = 4.0D;
    public static final double FAKE_LAUGH_MAX = 16.0D;
    public static final int FAKE_LAUGH_COOLDOWN = 400;
    /** The giggle comes 1.2 s after he sinks, 5 blocks to one side of his target; he bursts up 0.6 s later, 3 blocks
     *  behind his target. */
    public static final int FAKE_GIGGLE_AFTER = 24;
    public static final int FAKE_BURST_AFTER = 12;
    public static final double FAKE_DECOY_SIDE = 5.0D;
    public static final double FAKE_BEHIND = 3.0D;

    // ---------------------------------------------------------------- the scarecrow posts (M6)

    /** The posts in a ring this far round his target; how many in all (him on one, clones on the others), by stage. */
    public static final double POSTS_RING = 7.0D;
    public static final int[] POSTS_TOTAL = {0, 5, 9};
    /** The wooden posts under them (a log column and a crossbar of fences, block displays): off since the user's "they
     *  spawn in with the bar in the back, the wood bar, which I don't like, remove that, just they hang in the air"
     *  (December 17, 2026); he and his clones hang in the air in their posted pose. */
    public static final boolean POSTS_WOOD = false;
    /** Nobody finds him in this long (12 s; stage 3: 10 s): everyone springs off and lunges, the clones fighting 4 s. */
    public static final int[] POSTS_TICKS = {0, 240, 200};
    public static final int POSTS_SPRING_FIGHT = 80;
    /** (A post's shape is the one he's fitted to: TricksterAnims' POST_* numbers, the same blocks as his home's post.) */
    /** The posts come up (and sink away) over this many ticks. */
    public static final int POST_RISE_TICKS = 14;
    /** A clone's poison cloud when a posted one is hit: this wide, this long. */
    public static final float POST_POP_CLOUD_RADIUS = 2.0F;
    public static final int POST_POP_CLOUD_TICKS = 60;
    /** The nearest player a posted one's head follows, this near (the renderer: at most this many degrees either way). */
    public static final double POST_LOOK_RANGE = 64.0D;
    public static final float POST_LOOK_MAX = 75.0F;
    public static final float POST_LOOK_EASE = 0.12F;

    // ---------------------------------------------------------------- the bombs, all three (M7)

    /** His lob's bombs fan out this many degrees apart: stage 2 two ({@code lob2}), stage 3 all three ({@code lob3};
     *  BOSS_PLAN: 18). */
    public static final float LOB3_FAN = 18.0F;

    // ---------------------------------------------------------------- the crow torrent (M9)

    /** Stage 3: at a target 3-14 blocks off, every 15 s (300 ticks). */
    public static final double TORRENT_MIN = 3.0D;
    public static final double TORRENT_MAX = 14.0D;
    public static final int TORRENT_COOLDOWN = 300;

    // ---------------------------------------------------------------- the crow line (stages 2-3)

    /** From this far to this far; then not again for this long (ticks). */
    public static final double CROW_LINE_MIN = 3.0D;
    public static final double CROW_LINE_MAX = 22.0D;
    public static final int CROW_LINE_COOLDOWN = 260;
    /** One crow a tick from the animation's launch to its stop, out of his sleeve (TricksterAnims.CROW_LINE_FROM), flying
     *  this fast (blocks a tick) straight through where his target's middle will be, this far past it (but, coming
     *  down, it ends where a crow would be {@link #CROW_LINE_LOW} over the target's feet: the line is never tilted up,
     *  December 18, 2026: from his cuff 4 blocks up, tilted to stay out of the ground beyond, it flew over a crouching
     *  player or a cow 6-7 blocks off), then back into him at this speed. */
    public static final double CROW_LINE_SPEED = 1.5D;
    public static final double CROW_LINE_PAST = 6.0D;
    public static final double CROW_LINE_LOW = 0.3D;
    public static final double CROW_LINE_BACK_SPEED = 1.1D;
    /** How far a crow of the line stays off the line (blocks, at random): a tight line. */
    public static final double CROW_LINE_JITTER = 0.15D;
    /** Each crow touches what's within this much of it once: pushed along the line and up a little (its knockback
     *  resistance counts; a whole line, about 8 crows, throws a player about 6 blocks), and hurt if it can be then. */
    public static final double CROW_LINE_REACH = 0.8D;
    public static final double CROW_LINE_PUSH = 0.3D;
    public static final double CROW_LINE_LIFT = 0.12D;
    /** 2 hearts (1.5 until the user's "+0.5", December 19, 2026). */
    public static final float CROW_LINE_DAMAGE = 4.0F;
    /** Back, it flies at his middle this high over his feet and goes into his coat this near it; one out this long is
     *  gone whatever (ticks). */
    public static final double CROW_LINE_HOME_UP = 2.5D;
    public static final double CROW_LINE_HOME_REACH = 1.5D;
    public static final int CROW_LINE_MAX_TICKS = 80;
    /** Two crows a tick from {@code pour} to {@code stop}, never more than 40 out, flying straight out at 1.2 blocks a
     *  tick in a cone of this half-angle (degrees), gone in a puff after about a second (this many ticks, +- jitter). */
    public static final int TORRENT_PER_TICK = 2;
    public static final int TORRENT_MAX_CROWS = 40;
    public static final double TORRENT_SPEED = 1.2D;
    public static final float TORRENT_CONE = 22.0F;
    public static final int TORRENT_CROW_TICKS = 20;
    public static final int TORRENT_CROW_JITTER = 5;
    /** Its cone hurts every this many ticks: 1 heart (times his stage's scale) to everything within this long a cone, and
     *  pushes it a little. He turns after his target at most this many degrees a tick while he pours. */
    public static final int TORRENT_HIT_EVERY = 4;
    public static final double TORRENT_REACH = 12.0D;
    public static final float TORRENT_DAMAGE = 2.0F;
    public static final double TORRENT_PUSH = 0.35D;
    public static final float TORRENT_TURN = 3.0F;
    /** How far the crows' aim tips towards his target's height (degrees, up or down). */
    public static final float TORRENT_PITCH_MAX = 25.0F;

    // ---------------------------------------------------------------- the Last Laugh (M11)

    /** Once, at 10% of his health (the health stops there the first time). */
    public static final float LAST_LAUGH_SHARE = 0.10F;
    /** 7 copies burst out of him in a ring this far round him, at the laugh's {@code split}. */
    public static final int LAST_LAUGH_COPIES = 7;
    public static final double LAST_LAUGH_RING = 6.0D;
    /** Hit him within 8 s: every copy pops. 8 s pass: they burst into straw and spores and he heals this much. */
    public static final int LAST_LAUGH_TICKS = 160;
    public static final float LAST_LAUGH_HEAL = 50.0F;
    /** A copy's cloud of spores when they burst unfound. */
    public static final float LAST_LAUGH_CLOUD_RADIUS = 2.0F;
    public static final int LAST_LAUGH_CLOUD_TICKS = 160;
    /** The Last Laugh's copies poison (the user, December 19, 2026): their clouds Poison II and lasting 8 s (3 before,
     *  Poison I), and each rake that lands Poison II for 6 s. */
    public static final int LAST_LAUGH_CLOUD_AMPLIFIER = 1;
    public static final int LAST_LAUGH_HIT_POISON_TICKS = 120;
    public static final int LAST_LAUGH_HIT_POISON_AMPLIFIER = 1;

    // ---------------------------------------------------------------- the hurt flinch, the death

    /** He flinches (only from idle, glide and rest) at most this often. */
    public static final int HURT_ANIM_COOLDOWN = 30;
    /** Dead, he lies there this long after his death animation, then goes in a puff of straw. */
    public static final int CORPSE_TICKS = 200;

    // ---------------------------------------------------------------- the Plague Crow
    // His crows (the CROW_* numbers) and the wild ones of its spawn egg (WILD_CROW_*) have numbers of their own, so his
    // can be made stronger without touching the wild ones (the user, November 28, 2026: his crows get a buff later).

    /** His crows' health (one hit swats one of his whatever its health: see {@link PlagueCrow#hurt}). */
    public static final double CROW_HEALTH = 4.0D;
    public static final float CROW_WIDTH = 0.5F;
    public static final float CROW_HEIGHT = 0.45F;
    /** Flying, gliding (circling), diving and coming in to land. */
    public static final double CROW_FLY_SPEED = 0.45D;
    public static final double CROW_GLIDE_SPEED = 0.32D;
    public static final double CROW_DIVE_SPEED = 0.62D;
    public static final double CROW_LAND_SPEED = 0.22D;
    public static final double CROW_ACCEL = 0.25D;
    public static final float CROW_TURN_MAX = 30.0F;
    /** Sent at someone: it circles once (this long, this wide), then dives, pecking (1.5 hearts) from this near. */
    public static final int CROW_CIRCLE_TICKS = 30;
    public static final double CROW_CIRCLE_RADIUS = 3.0D;
    public static final double CROW_PECK_REACH = 1.3D;
    public static final double CROW_PECK_HIT_REACH = 2.0D;
    /** 2.5 hearts a peck (1.5 until the user's "+1", December 19, 2026). */
    public static final float CROW_PECK_DAMAGE = 5.0F;
    /** After a peck it pulls up and away this long before diving again. */
    public static final int CROW_RETREAT_TICKS = 18;
    /** It flies home after this many pecks or this long. */
    public static final int CROW_PECKS = 3;
    public static final int CROW_ATTACK_TICKS = 200;
    /** Coming home: it lands within this of its perch, and gives up flying after this long (it pops onto its perch). */
    public static final double CROW_LAND_REACH = 0.3D;
    public static final double CROW_LAND_START = 1.3D;
    public static final int CROW_RETURN_TICKS = 200;
    /** Fleeing (its master dead), it's gone after this long. */
    public static final int CROW_FLEE_TICKS = 70;
    /** A master-bound crow crumbles when its master is dead, gone or further than this; it checks every this many ticks. */
    public static final double CROW_MASTER_RANGE = 96.0D;
    public static final int CROW_MASTER_CHECK = 10;
    /** A wild one: neutral (it never attacks first); its health, its pecks back when hurt (this much, at most this many),
     *  and its flight (gliding off, flying, swooping at whoever hurt it). */
    public static final double WILD_CROW_HEALTH = 4.0D;
    public static final float WILD_CROW_PECK_DAMAGE = 1.0F;
    public static final int WILD_CROW_PECKS = 2;
    public static final double WILD_CROW_GLIDE_SPEED = 0.3D;
    public static final double WILD_CROW_FLY_SPEED = 0.42D;
    public static final double WILD_CROW_DIVE_SPEED = 0.55D;
    /** A wild one flies off when a player comes this near, this far away, and pecks back at whoever hurts it this long. */
    public static final double WILD_SCARE_RANGE = 6.0D;
    public static final double WILD_FLEE_DISTANCE = 14.0D;
    public static final int WILD_ANGER_TICKS = 160;
    /** A wild one on the ground hops somewhere near about every this many ticks. */
    public static final int WILD_HOP_EVERY = 90;

    // A wild one steals from a dead player's things and sits up high (the user, November 29, 2026: "neutral mob, doesn't
    // do too much damage; make it also steal items when you die, from your corpse, and hold it in its mouth and place it on
    // top of trees; make it go on top of mushroom caps and tree branches, or at the edge of the top of those mushroom caps
    // and trees, to hang out"). See PlagueCrowLoot and CrowPerchSearch.

    /** A player's death drops count as a corpse's for crows this long (a dropped item's own lifetime, 5 minutes). */
    public static final int WILD_CROW_LOOT_MEMORY = 6000;
    /** A wild crow notices a corpse's things within this far (it needn't have seen the death), looking every this often. */
    public static final double WILD_CROW_LOOT_RANGE = 48.0D;
    public static final int WILD_CROW_LOOT_CHECK = 20;
    /** A death's things lie within this of where it was (they scatter); drops this near each other count as one death. */
    public static final double WILD_CROW_LOOT_SPREAD = 8.0D;
    /** At most this many crows steal from one death, each one whole stack; the rest stays where it fell for the player. */
    public static final int WILD_CROW_THIEVES = 3;
    /** A crow that has put its loot down steals again only after this long. */
    public static final int WILD_CROW_STEAL_COOLDOWN = 1200;
    /** Going for a thing it gives up after this long; it lands beside it and pecks it up from this near. */
    public static final int WILD_CROW_STEAL_TICKS = 400;
    public static final double WILD_CROW_GRAB_REACH = 1.4D;
    /** On the ground beside the thing, it waits this long after landing (its landing played out) before it pecks it up;
     *  it gives up after this long. */
    public static final int WILD_CROW_GRAB_WAIT = 8;
    public static final int WILD_CROW_GRAB_TICKS = 60;
    /** Its way in to the thing: high over it (this high) until it's within this, then down to land this far beside it. */
    public static final double WILD_CROW_STEAL_OVER = 1.5D;
    public static final double WILD_CROW_STEAL_DROP_IN = 3.0D;
    public static final double WILD_CROW_GRAB_SIDE = 0.55D;
    /** Stealing or carrying, a player only scares it from this near (it's bold with loot). */
    public static final double WILD_CROW_LOOT_SCARE_RANGE = 3.0D;
    /** With its loot it climbs this high while it looks for a treetop to put it on. */
    public static final double WILD_CROW_STASH_CLIMB = 4.0D;
    /** With no treetop found it flies on this far and looks again, this many times, then puts it down where it is. */
    public static final double WILD_CROW_STASH_WANDER = 16.0D;
    public static final int WILD_CROW_STASH_TRIES = 3;
    /** The thing in its bill is drawn at its lying-on-the-ground size times this (a block's 3D look this much bigger
     *  again), its flat side to the crow's sides, hanging from the bill. */
    public static final float WILD_CROW_HELD_SCALE = 0.55F;
    public static final float WILD_CROW_HELD_BLOCK_SCALE = 1.6F;

    /** Perches: it looks at the columns this far round it, this many a tick, keeping the best this many; a perch at most
     *  this far over its feet and this far under them. */
    public static final int WILD_CROW_PERCH_RADIUS = 20;
    public static final int WILD_CROW_PERCH_COLUMNS = 120;
    public static final int WILD_CROW_PERCH_KEEP = 8;
    public static final int WILD_CROW_PERCH_RISE = 28;
    public static final int WILD_CROW_PERCH_DROP = 10;
    /** A branch: a log at most this many blocks under its column's top, with air over it and on at least this many sides. */
    public static final int WILD_CROW_BRANCH_DEPTH = 8;
    public static final int WILD_CROW_BRANCH_OPEN = 2;
    /** How it rates a perch: the edge of a top above all, a mushroom cap a little over leaves, a branch a little under,
     *  higher better (up to the cap), nearer better, away from whoever scared it better, and a little chance. */
    public static final double WILD_CROW_EDGE_BONUS = 4.0D;
    public static final double WILD_CROW_CAP_BONUS = 1.0D;
    public static final double WILD_CROW_BRANCH_BONUS = -0.5D;
    public static final double WILD_CROW_HEIGHT_WEIGHT = 0.25D;
    public static final double WILD_CROW_HEIGHT_CAP = 12.0D;
    public static final double WILD_CROW_DISTANCE_WEIGHT = 0.08D;
    public static final double WILD_CROW_AWAY_WEIGHT = 0.1D;
    public static final double WILD_CROW_PERCH_JITTER = 1.5D;
    /** Moving to another perch it goes at least this far; scared, to one at least this far from whoever scared it. */
    public static final double WILD_CROW_PERCH_MOVE_MIN = 4.0D;
    public static final double WILD_CROW_SCARED_CLEAR = 10.0D;
    /** Its way in: from this far out and this high off an edge's open side, else from this high over it, through a point
     *  over where it is when the straight way is blocked; it tries the best this many. */
    public static final double WILD_CROW_APPROACH_OUT = 1.6D;
    public static final double WILD_CROW_APPROACH_SIDE_UP = 1.2D;
    public static final double WILD_CROW_APPROACH_UP = 2.0D;
    public static final int WILD_CROW_ROUTE_TRIES = 6;
    /** At an edge it stands this far from the block's middle towards the open side (its body still on it), facing out. */
    public static final double WILD_CROW_EDGE_OFFSET = 0.2D;
    /** It comes down onto a perch at this speed, plays its landing this near, and stops flying this near (or touching). */
    public static final double WILD_CROW_LAND_SPEED = 0.14D;
    public static final double WILD_CROW_LAND_ANIM_AT = 0.9D;
    public static final double WILD_CROW_LAND_REACH = 0.15D;
    public static final int WILD_CROW_LAND_TICKS = 40;
    /** A waypoint counts as reached within this (a spot on the ground within this, then it drops onto it). */
    public static final double WILD_CROW_WAYPOINT_REACH = 0.9D;
    public static final double WILD_CROW_GROUND_REACH = 1.5D;
    /** It gives up a flight after this long, or when it hasn't got this much nearer its waypoint in this long (stuck). */
    public static final int WILD_CROW_FLIGHT_TICKS = 240;
    public static final int WILD_CROW_STUCK_TICKS = 40;
    public static final double WILD_CROW_STUCK_PROGRESS = 0.5D;
    /** Hovering (waiting on its look round for a perch) at this speed, it gives up and comes down after this long. */
    public static final double WILD_CROW_HOVER_SPEED = 0.08D;
    public static final int WILD_CROW_HOVER_TICKS = 60;
    /** Perched, it sits this long (20-60 s), looking about every so often (this far either way, at most this far a tick);
     *  now and then it hops along the top (about every this many ticks). */
    public static final int WILD_CROW_SIT_MIN = 400;
    public static final int WILD_CROW_SIT_MAX = 1200;
    public static final int WILD_CROW_LOOK_MIN = 50;
    public static final int WILD_CROW_LOOK_MAX = 160;
    public static final float WILD_CROW_LOOK_SWING = 75.0F;
    public static final float WILD_CROW_LOOK_TURN = 8.0F;
    public static final int WILD_CROW_PERCH_HOP_EVERY = 300;
    /** A hop along the top: its push for each block it hops, up (and this much more up onto a block higher); off its
     *  feet longer than this, it has fallen off its perch. */
    public static final double WILD_CROW_HOP_PUSH = 0.2D;
    public static final double WILD_CROW_HOP_UP = 0.3D;
    public static final double WILD_CROW_HOP_UP_STEP = 0.15D;
    public static final int WILD_CROW_HOP_AIR = 14;
    /** When it has sat long enough: off to another perch this often, down to the ground this often, else it sits on. */
    public static final double WILD_CROW_MOVE_CHANCE = 0.55D;
    public static final double WILD_CROW_DOWN_CHANCE = 0.3D;
    /** On the ground it looks for somewhere high after this long (10-30 s; the first time within this of coming); coming
     *  down from a perch it lands this far off. */
    public static final int WILD_CROW_GROUND_MIN = 200;
    public static final int WILD_CROW_GROUND_MAX = 600;
    public static final int WILD_CROW_GROUND_FIRST = 100;
    public static final double WILD_CROW_DOWN_MIN = 4.0D;
    public static final double WILD_CROW_DOWN_MAX = 12.0D;

    // Wild crows circle over a hurt player (the user, November 29, 2026: "crows will fly near, in a 10 block radius, to a
    // low player and glide above him for a bit; don't make it so you can get 100 crows on you, just a small feature").

    /** A player is "low" at or under this share of their health; a crow notices one within this far, looking this often. */
    public static final double WILD_CROW_LOW_HEALTH = 0.3D;
    public static final double WILD_CROW_LOW_RANGE = 10.0D;
    public static final int WILD_CROW_LOW_CHECK = 20;
    /** At most this many crows over one player at a time; each circles this long (8-15 s), then not again for this long. */
    public static final int WILD_CROW_CIRCLE_CAP = 2;
    public static final int WILD_CROW_CIRCLE_MIN = 160;
    public static final int WILD_CROW_CIRCLE_MAX = 300;
    public static final int WILD_CROW_CIRCLE_COOLDOWN = 1200;
    /** Its circle: this high over the player (over the treetops there, this far over them, but at most this high over
     *  the player), this wide, at this speed (a slow glide), bobbing this much; it joins the circle from within this. */
    public static final double WILD_CROW_CIRCLE_HEIGHT = 4.0D;
    public static final double WILD_CROW_CIRCLE_CLEAR = 1.5D;
    public static final double WILD_CROW_CIRCLE_MAX_UP = 12.0D;
    public static final double WILD_CROW_CIRCLE_RADIUS = 3.5D;
    public static final double WILD_CROW_CIRCLE_SPEED = 0.22D;
    public static final double WILD_CROW_CIRCLE_BOB = 0.5D;
    public static final double WILD_CROW_CIRCLE_JOIN = 2.5D;
    /** It leaves when the player is this far from it (or heals, or dies: then it goes for their things). */
    public static final double WILD_CROW_CIRCLE_LEAVE = 24.0D;

    // Wild crows spawn by themselves in Blightwood, the Silverwood Forest and the Cinder Wastes (only those; the user,
    // November 29, 2026): their weights are tools/terrain/worldgen.py's PLAGUE_CROW_*; their own rule, PlagueCrowSpawns.

    /** A crow never spawns by itself while this many wild crows are within this far ("a few crows about"). */
    public static final int WILD_CROW_SPAWN_CAP = 4;
    public static final double WILD_CROW_SPAWN_AREA = 64.0D;

    private TricksterTuning() {}
}
