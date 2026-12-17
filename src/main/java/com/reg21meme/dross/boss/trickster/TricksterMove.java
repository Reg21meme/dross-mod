package com.reg21meme.dross.boss.trickster;

/**
 * The Lord of the Flock's move table (tools/trickster/BOSS_PLAN.md, "Moves"): each move's first stage, the distances it
 * can be made from (horizontally, to his target), its chance in each stage and distance band, and its cooldown. When
 * he's free to pick ({@link Trickster}), every move that can be made right now (its stage reached, its cooldown over,
 * its target in its range, its own condition: crows to send, a clear line for the dash) puts in its chance for his
 * stage and the band his target is in ({@link #band}), and one is rolled; a move that can't be made drops out and the
 * rest share its chance. With none he glides after his target.
 * <p>
 * The Field of Scarecrows and the Scarecrow Posts aren't rolled: they take turns every {@link TricksterTuning#FIELD_COOLDOWN}
 * ticks in stages 2-3, and a stage line is always the Field ({@link Trickster#startField}); the Last Laugh comes once, at
 * 10% of his health.
 * <p>
 * <b>Adding a move</b> (the user will think of more): an entry here with its chances in {@link TricksterTuning}, its
 * condition in {@code Trickster.canStart}, its start in {@code Trickster.startMove}, its ticks in {@code Trickster.tickMove}
 * and its animation's moments in {@code Trickster.animationTick}.
 */
public enum TricksterMove
{
    /** A rake of each sleeve's misty fingers (stage 3: a third, both crossing). */
    SWIPE(1, 0.0D, TricksterTuning.SWIPE_START_RANGE, TricksterTuning.SWIPE_WEIGHTS, TricksterTuning.SWIPE_COOLDOWN),
    /** A fast lunge in from 8-20 blocks (straight into a swipe if it ends close). */
    DASH(1, TricksterTuning.DASH_MIN, TricksterTuning.DASH_MAX, TricksterTuning.DASH_WEIGHTS, TricksterTuning.DASH_COOLDOWN),
    /** His crows lift off their perches, circle once and dive at his target, pecking. */
    SEND_CROWS(1, 0.0D, TricksterTuning.SEND_CROWS_RANGE, TricksterTuning.SEND_CROWS_WEIGHTS,
            TricksterTuning.SEND_CROWS_COOLDOWN),
    /** A glowing rotten gourd out of his empty coat, lobbed on a high arc (stage 3: three). */
    LOB(1, TricksterTuning.LOB_MIN, TricksterTuning.LOB_MAX, TricksterTuning.LOB_WEIGHTS, TricksterTuning.LOB_COOLDOWN),
    /** His scythe thrown as a boomerang (BOSS_PLAN.md, move 1): out past his target and back, from 6-24 blocks. */
    SCYTHE(1, TricksterTuning.SCYTHE_MIN, TricksterTuning.SCYTHE_MAX, TricksterTuning.SCYTHE_WEIGHTS,
            TricksterTuning.SCYTHE_COOLDOWN),
    /** Dead corn bursting up round his target, which he then stalks and lunges out of (stages 2-3). */
    CORN(2, 0.0D, TricksterTuning.CORN_RANGE, TricksterTuning.CORN_WEIGHTS, TricksterTuning.CORN_COOLDOWN),
    /** He sinks, a giggle comes from one side of his target, and he bursts up behind it and swipes (stages 2-3). */
    FAKE_LAUGH(2, TricksterTuning.FAKE_LAUGH_MIN, TricksterTuning.FAKE_LAUGH_MAX, TricksterTuning.FAKE_LAUGH_WEIGHTS,
            TricksterTuning.FAKE_LAUGH_COOLDOWN),
    /** Stage 3: he rips his coat open and a torrent of crows pours out at his target. */
    TORRENT(3, TricksterTuning.TORRENT_MIN, TricksterTuning.TORRENT_MAX, TricksterTuning.TORRENT_WEIGHTS,
            TricksterTuning.TORRENT_COOLDOWN),
    /** Stages 2-3: a tight line of crows flung out of his sleeve straight through his target, knocking it back, then
     *  back into him (the user, December 17, 2026). */
    CROW_LINE(2, TricksterTuning.CROW_LINE_MIN, TricksterTuning.CROW_LINE_MAX, TricksterTuning.CROW_LINE_WEIGHTS,
            TricksterTuning.CROW_LINE_COOLDOWN);

    public final int minStage;
    public final double minRange;
    public final double maxRange;
    private final int[][] weights;
    private final int cooldown;

    TricksterMove(int minStage, double minRange, double maxRange, int[][] weights, int cooldown)
    {
        this.minStage = minStage;
        this.minRange = minRange;
        this.maxRange = maxRange;
        this.weights = weights;
        this.cooldown = cooldown;
    }

    /** The distance band a target this far is in: 0 close, 1 mid, 2 far, 3 very far. */
    public static int band(double distance)
    {
        if (distance <= TricksterTuning.BAND_CLOSE)
        {
            return 0;
        }
        if (distance <= TricksterTuning.BAND_MID)
        {
            return 1;
        }
        return distance <= TricksterTuning.BAND_FAR ? 2 : 3;
    }

    /** Its chance in this stage (1-3) at this distance (0 if it can't be made from there). */
    public int weight(int stage, double distance)
    {
        if (stage < this.minStage || distance < this.minRange || distance > this.maxRange)
        {
            return 0;
        }
        int s = Math.max(1, Math.min(3, stage)) - 1;
        return this.weights[s][band(distance)];
    }

    /** Its cooldown in this stage (ticks): sooner in the later stages. */
    public int cooldown(int stage)
    {
        int s = Math.max(1, Math.min(3, stage)) - 1;
        return Math.round(this.cooldown * TricksterTuning.COOLDOWN_SCALE[s]);
    }
}
