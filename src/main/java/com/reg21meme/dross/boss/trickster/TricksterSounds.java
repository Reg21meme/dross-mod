package com.reg21meme.dross.boss.trickster;

import java.util.List;

/**
 * Every sound of the Lord of the Flock and his Plague Crows, written by {@code tools/trickster/sounds.py} (generated:
 * don't edit by hand; change the sounds there and run it again). All of them are original, synthesized by that tool:
 * his voice a dry, raspy, hollow scarecrow's with straw crackling in it, thrown back off a field at night; the crows'
 * harsh nasal caws. {@code ModSounds.TRICKSTER_SOUNDS} registers every event (by its id, {@link #ALL}); the fight
 * looks them up by name; {@code /dross showcase boss_sounds trickster} lists them with a button for each version.
 *
 * <p>Timed sounds, played at their animation's start ({@code TricksterAnims}' moments, read when they were made): the
 * death (its shriek at {@code scream}, the crows at {@code scatter}, the empty coat's thud at {@code thud} and the hat
 * at {@code hat}: don't play {@link #TRICKSTER_THUD} as well), the wake (the crows at {@code crows}, the pole letting
 * go at {@code free}), send_crows (the burst at {@code crows}), sink (the thump at {@code gone}); the lob's pull is
 * played at its {@code reach} (the suck lands at {@code gourd}), its throw at {@code release}; a swipe sound is one
 * rake (play it at each blow).
 */
public final class TricksterSounds
{
    /**
     * One sound event and its versions.
     *
     * @param group    the heading it's listed under
     * @param event    its id ({@code dross:<event>}; played, it picks one of the picked versions at random, all of them
     *                 while nothing is picked)
     * @param label    what it is
     * @param plays    each version on its own (its event id, {@code <event>.v<n>}), so a button can play just it
     * @param numbers  each version's number, in the same order (the versions that weren't picked are gone, so the
     *                 kept ones may not run 1, 2, 3)
     * @param versions what each version is, in the same order
     * @param files    each version's file in the mod ({@code assets/dross/...})
     * @param picked   the versions the user picked (numbered from 1), empty if they haven't yet
     */
    public record Sound(String group, String event, String label, List<String> plays, List<Integer> numbers,
                        List<String> versions, List<String> files, List<Integer> picked)
    {
    }

    /** The prefix of the boss's events ({@code entity.trickster.<name>}). */
    public static final String BOSS = "entity.trickster.";
    /** The prefix of the Plague Crow's events ({@code entity.plague_crow.<name>}). */
    public static final String CROW = "entity.plague_crow.";

    public static final String TRICKSTER_LAUGH = "entity.trickster.laugh";
    public static final String TRICKSTER_AMBIENT = "entity.trickster.ambient";
    public static final String TRICKSTER_WAKE = "entity.trickster.wake";
    public static final String TRICKSTER_HURT = "entity.trickster.hurt";
    public static final String TRICKSTER_SHRIEK = "entity.trickster.shriek";
    public static final String TRICKSTER_DEATH = "entity.trickster.death";
    public static final String TRICKSTER_SWIPE = "entity.trickster.swipe";
    public static final String TRICKSTER_GLIDE = "entity.trickster.glide";
    public static final String TRICKSTER_DASH = "entity.trickster.dash";
    public static final String TRICKSTER_SEND_CROWS = "entity.trickster.send_crows";
    public static final String TRICKSTER_LOB_PULL = "entity.trickster.lob_pull";
    public static final String TRICKSTER_LOB_THROW = "entity.trickster.lob_throw";
    public static final String TRICKSTER_GOURD_BURST = "entity.trickster.gourd_burst";
    public static final String TRICKSTER_SINK = "entity.trickster.sink";
    public static final String TRICKSTER_RISE = "entity.trickster.rise";
    public static final String TRICKSTER_REST = "entity.trickster.rest";
    public static final String TRICKSTER_HEAL = "entity.trickster.heal";
    public static final String TRICKSTER_CLONE_POP = "entity.trickster.clone_pop";
    public static final String TRICKSTER_THUD = "entity.trickster.thud";
    public static final String TRICKSTER_ARM_CROWS = "entity.trickster.arm_crows";
    public static final String TRICKSTER_SCYTHE_PUFF = "entity.trickster.scythe_puff";
    public static final String TRICKSTER_SCYTHE_CATCH = "entity.trickster.scythe_catch";
    public static final String TRICKSTER_SCYTHE_TWIRL = "entity.trickster.scythe_twirl";
    public static final String TRICKSTER_SCYTHE_THROW = "entity.trickster.scythe_throw";
    public static final String TRICKSTER_SCYTHE_HIT = "entity.trickster.scythe_hit";
    public static final String TRICKSTER_CORN_RISE = "entity.trickster.corn_rise";
    public static final String TRICKSTER_CORN_RUSTLE = "entity.trickster.corn_rustle";
    public static final String TRICKSTER_CORN_WITHER = "entity.trickster.corn_wither";
    public static final String TRICKSTER_FAKE_LAUGH = "entity.trickster.fake_laugh";
    public static final String TRICKSTER_POSTS_RISE = "entity.trickster.posts_rise";
    public static final String TRICKSTER_TORRENT = "entity.trickster.torrent";
    public static final String TRICKSTER_LAST_LAUGH_SPLIT = "entity.trickster.last_laugh_split";
    public static final String CROW_AMBIENT = "entity.plague_crow.ambient";
    public static final String CROW_HURT = "entity.plague_crow.hurt";
    public static final String CROW_DEATH = "entity.plague_crow.death";
    public static final String CROW_FLAP = "entity.plague_crow.flap";
    public static final String CROW_TAKEOFF = "entity.plague_crow.takeoff";
    public static final String CROW_PECK = "entity.plague_crow.peck";

    public static final List<Sound> ALL = List.of(
            new Sound("Lord of the Flock: his voice", "entity.trickster.laugh", "His laugh: 4 starts the fight, 1 begins stage 2, 3 begins stage 3 (the user's picks; the game plays each where it belongs: laugh.v4, .v1, .v3)",
                    List.of("entity.trickster.laugh.v1", "entity.trickster.laugh.v3", "entity.trickster.laugh.v4"),
                    List.of(1, 3, 4),
                    List.of("the rising cackle: giggles building into a trilling shriek, dying off in wheezes", "the manic stutter: rapid bursts catching in his throat, running away into a shaking eeee", "the whisper-scream: a breathy whispered giggle, a sharp breath in, then a harsh scream"),
                    List.of("sounds/trickster/laugh_1.ogg", "sounds/trickster/laugh_3.ogg", "sounds/trickster/laugh_4.ogg"),
                    List.of(1, 3, 4)),
            new Sound("Lord of the Flock: his voice", "entity.trickster.ambient", "Idle",
                    List.of("entity.trickster.ambient.v1", "entity.trickster.ambient.v2"),
                    List.of(1, 2),
                    List.of("a dry, rasping breath in and out", "straw rustling as his coat settles, the pole creaking, a crow muttering"),
                    List.of("sounds/trickster/ambient_1.ogg", "sounds/trickster/ambient_2.ogg"),
                    List.of(1, 2)),
            new Sound("Lord of the Flock: his voice", "entity.trickster.wake", "Waking (timed with his wake: play it at its start)",
                    List.of("entity.trickster.wake.v1"),
                    List.of(1),
                    List.of("a breath as his eyes light, his crows bursting up, hhhaaAH into a cackle"),
                    List.of("sounds/trickster/wake_1.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: his voice", "entity.trickster.hurt", "Hurt",
                    List.of("entity.trickster.hurt.v1", "entity.trickster.hurt.v3"),
                    List.of(1, 3),
                    List.of("ahk!: a choked, raspy yelp, straw crackling out of him", "a high cracked squeal, cut short"),
                    List.of("sounds/trickster/hurt_1.ogg", "sounds/trickster/hurt_3.ogg"),
                    List.of(1, 3)),
            new Sound("Lord of the Flock: his voice", "entity.trickster.shriek", "The real one found among his clones",
                    List.of("entity.trickster.shriek.v1"),
                    List.of(1),
                    List.of("EEEYAAAAH!: rising and piercing, his crows cawing in alarm"),
                    List.of("sounds/trickster/shriek_1.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: his voice", "entity.trickster.death", "Death (timed with his death: play it at its start; the thud is in it)",
                    List.of("entity.trickster.death.v1"),
                    List.of(1),
                    List.of("a long shriek dissolving into a storm of cawing crows, the empty coat's thud, the hat"),
                    List.of("sounds/trickster/death_1.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.swipe", "Swipe: one rake (play it at each blow)",
                    List.of("entity.trickster.swipe.v1", "entity.trickster.swipe.v2"),
                    List.of(1, 2),
                    List.of("the sleeve swishing, misty fingers raking the air, a dry rasp of breath", "a sharp whip of cloth, a misty hiss trailing it, a snort of a giggle"),
                    List.of("sounds/trickster/swipe_1.ogg", "sounds/trickster/swipe_2.ogg"),
                    List.of(1, 2)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.glide", "Gliding",
                    List.of("entity.trickster.glide.v1"),
                    List.of(1),
                    List.of("his coat fluttering, a soft wind"),
                    List.of("sounds/trickster/glide_1.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.dash", "The dash",
                    List.of("entity.trickster.dash.v1", "entity.trickster.dash.v2"),
                    List.of(1, 2),
                    List.of("air tearing past, his coat whipping, his crows clutching on", "heavier and lower, the cloth rattling, a short hah!"),
                    List.of("sounds/trickster/dash_1.ogg", "sounds/trickster/dash_2.ogg"),
                    List.of(1, 2)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.send_crows", "Send the crows (timed with send_crows: play it at its start)",
                    List.of("entity.trickster.send_crows.v2"),
                    List.of(2),
                    List.of("a hiss, a cackling ha-HAAA!, then the burst of wings and caws"),
                    List.of("sounds/trickster/send_crows_2.ogg"),
                    List.of(2)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.lob_pull", "Rotten pumpkin: the pull (play it at the lob's reach; the suck lands at gourd)",
                    List.of("entity.trickster.lob_pull.v2"),
                    List.of(2),
                    List.of("wetter: a long sticky stretch, strands snapping, a gurgle"),
                    List.of("sounds/trickster/lob_pull_2.ogg"),
                    List.of(2)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.lob_throw", "Rotten pumpkin: the throw (play it at the release)",
                    List.of("entity.trickster.lob_throw.v1"),
                    List.of(1),
                    List.of("the swing, a grunt (hup), the gourd tumbling away"),
                    List.of("sounds/trickster/lob_throw_1.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.gourd_burst", "Rotten pumpkin: bursting where it lands",
                    List.of("entity.trickster.gourd_burst.v2"),
                    List.of(2),
                    List.of("its rotten rind cracking louder, a longer bubbling fizz"),
                    List.of("sounds/trickster/gourd_burst_2.ogg"),
                    List.of(2)),
            new Sound("Lord of the Flock: the field of scarecrows", "entity.trickster.sink", "Sinking into the ground (play it at sink's start)",
                    List.of("entity.trickster.sink.v1"),
                    List.of(1),
                    List.of("the earth parting and closing, straw rustling, a muffled thump"),
                    List.of("sounds/trickster/sink_1.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: the field of scarecrows", "entity.trickster.rise", "Rising out of the ground (him and his clones)",
                    List.of("entity.trickster.rise.v1"),
                    List.of(1),
                    List.of("the earth breaking open, straw bursting, his coat unfurling with a flap"),
                    List.of("sounds/trickster/rise_1.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: the field of scarecrows", "entity.trickster.rest", "The scarecrow's rest (his 3 s rest loop)",
                    List.of("entity.trickster.rest.v1"),
                    List.of(1),
                    List.of("a slow creak of the pole, straw settling"),
                    List.of("sounds/trickster/rest_1.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: the field of scarecrows", "entity.trickster.heal", "Healing (now and then while he heals)",
                    List.of("entity.trickster.heal.v1"),
                    List.of(1),
                    List.of("straw knitting back into him, a hollow drone, a slow raspy breath in"),
                    List.of("sounds/trickster/heal_1.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: the field of scarecrows", "entity.trickster.clone_pop", "A clone popping (at its pop)",
                    List.of("entity.trickster.clone_pop.v1"),
                    List.of(1),
                    List.of("a puff of straw and a flutter of crows"),
                    List.of("sounds/trickster/clone_pop_1.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: the field of scarecrows", "entity.trickster.thud", "The empty coat dropping (already in the death; for any other drop)",
                    List.of("entity.trickster.thud.v2"),
                    List.of(2),
                    List.of("the same, the lantern on its chain clinking"),
                    List.of("sounds/trickster/thud_2.ogg"),
                    List.of(2)),
            new Sound("Lord of the Flock: his scythe (the opening)", "entity.trickster.arm_crows", "His crows flying off to fetch his scythe (at arm's crows)",
                    List.of("entity.trickster.arm_crows.v1"),
                    List.of(1),
                    List.of("a burst of wings and caws spiralling up and away"),
                    List.of("sounds/trickster/arm_crows_1.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: his scythe (the opening)", "entity.trickster.scythe_puff", "His scythe appearing in a puff of green smoke (at arm's puff)",
                    List.of("entity.trickster.scythe_puff.v2"),
                    List.of(2),
                    List.of("a sharp poof, the poison fizzing and bubbling out"),
                    List.of("sounds/trickster/scythe_puff_2.ogg"),
                    List.of(2)),
            new Sound("Lord of the Flock: his scythe (the opening)", "entity.trickster.scythe_catch", "Catching his scythe (at arm's catch)",
                    List.of("entity.trickster.scythe_catch.v2"),
                    List.of(2),
                    List.of("the same, and his low gleeful heh-heh"),
                    List.of("sounds/trickster/scythe_catch_2.ogg"),
                    List.of(2)),
            new Sound("Lord of the Flock: his scythe (the opening)", "entity.trickster.scythe_twirl", "Twirling his scythe (at arm's twirl)",
                    List.of("entity.trickster.scythe_twirl.v1"),
                    List.of(1),
                    List.of("two big whooshes as it spins round, a soft hum of the blade"),
                    List.of("sounds/trickster/scythe_twirl_1.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.scythe_throw", "Throwing his scythe (the boomerang)",
                    List.of("entity.trickster.scythe_throw.v1"),
                    List.of(1),
                    List.of("a heave, the blade whirling away, a long humming spin"),
                    List.of("sounds/trickster/scythe_throw_1.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.scythe_hit", "His scythe hitting something",
                    List.of("entity.trickster.scythe_hit.v1"),
                    List.of(1),
                    List.of("a dull slice and thunk, the old blade ringing"),
                    List.of("sounds/trickster/scythe_hit_1.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.corn_rise", "The blighted corn rising",
                    List.of("entity.trickster.corn_rise.v2"),
                    List.of(2),
                    List.of("deeper, the ground heaving, a hollow giggle in the rows"),
                    List.of("sounds/trickster/corn_rise_2.ogg"),
                    List.of(2)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.corn_rustle", "Something stalking through the corn",
                    List.of("entity.trickster.corn_rustle.v1"),
                    List.of(1),
                    List.of("a long dry hush swelling and fading, stalks cracking"),
                    List.of("sounds/trickster/corn_rustle_1.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.corn_wither", "The corn withering away",
                    List.of("entity.trickster.corn_wither.v1"),
                    List.of(1),
                    List.of("dry crackling, stalks crumbling to dust, a sigh"),
                    List.of("sounds/trickster/corn_wither_1.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.fake_laugh", "The decoy's laugh (the fake laugh)",
                    List.of("entity.trickster.fake_laugh.v1", "entity.trickster.fake_laugh.v2"),
                    List.of(1, 2),
                    List.of("a thin, too-high giggle answered by echoes", "lower, ending in a wheeze"),
                    List.of("sounds/trickster/fake_laugh_1.ogg", "sounds/trickster/fake_laugh_2.ogg"),
                    List.of(1, 2)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.posts_rise", "The scarecrow posts rising",
                    List.of("entity.trickster.posts_rise.v2"),
                    List.of(2),
                    List.of("the same, wind whistling through them and a giggle"),
                    List.of("sounds/trickster/posts_rise_2.ogg"),
                    List.of(2)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.torrent", "The crow torrent",
                    List.of("entity.trickster.torrent.v2"),
                    List.of(2),
                    List.of("his rasped scream first, the flock tearing out after it"),
                    List.of("sounds/trickster/torrent_2.ogg"),
                    List.of(2)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.last_laugh_split", "The Last Laugh: splitting into seven",
                    List.of("entity.trickster.last_laugh_split.v1"),
                    List.of(1),
                    List.of("a crack of straw and wind, seven voices cackling at once"),
                    List.of("sounds/trickster/last_laugh_split_1.ogg"),
                    List.of(1)),
            new Sound("The Plague Crow", "entity.plague_crow.ambient", "Idle (caws)",
                    List.of("entity.plague_crow.ambient.v1", "entity.plague_crow.ambient.v2", "entity.plague_crow.ambient.v3"),
                    List.of(1, 2, 3),
                    List.of("one caw", "kah-kah", "its soft throaty rattle"),
                    List.of("sounds/plague_crow/ambient_1.ogg", "sounds/plague_crow/ambient_2.ogg", "sounds/plague_crow/ambient_3.ogg"),
                    List.of(1, 2, 3)),
            new Sound("The Plague Crow", "entity.plague_crow.hurt", "Hurt",
                    List.of("entity.plague_crow.hurt.v1", "entity.plague_crow.hurt.v2"),
                    List.of(1, 2),
                    List.of("one short, higher kah!", "a choked kkah!, the caw catching in its throat"),
                    List.of("sounds/plague_crow/hurt_1.ogg", "sounds/plague_crow/hurt_2.ogg"),
                    List.of(1, 2)),
            new Sound("The Plague Crow", "entity.plague_crow.death", "Death",
                    List.of("entity.plague_crow.death.v1"),
                    List.of(1),
                    List.of("a caw that breaks, trailing off into a croak, a flutter, the thump"),
                    List.of("sounds/plague_crow/death_1.ogg"),
                    List.of(1)),
            new Sound("The Plague Crow", "entity.plague_crow.flap", "Flapping",
                    List.of("entity.plague_crow.flap.v1"),
                    List.of(1),
                    List.of("one wingbeat"),
                    List.of("sounds/plague_crow/flap.ogg"),
                    List.of()),
            new Sound("The Plague Crow", "entity.plague_crow.takeoff", "Taking off",
                    List.of("entity.plague_crow.takeoff.v1"),
                    List.of(1),
                    List.of("a spring and three big wingbeats"),
                    List.of("sounds/plague_crow/takeoff.ogg"),
                    List.of()),
            new Sound("The Plague Crow", "entity.plague_crow.peck", "A peck",
                    List.of("entity.plague_crow.peck.v1"),
                    List.of(1),
                    List.of("a hard beak tap and its thwack"),
                    List.of("sounds/plague_crow/peck_1.ogg"),
                    List.of(1)));

    /** One of the boss's sound events ({@code entity.trickster.<name>}). */
    public static String boss(String name)
    {
        return BOSS + name;
    }

    /** One of the Plague Crow's sound events ({@code entity.plague_crow.<name>}). */
    public static String crow(String name)
    {
        return CROW + name;
    }

    private TricksterSounds() {}
}
