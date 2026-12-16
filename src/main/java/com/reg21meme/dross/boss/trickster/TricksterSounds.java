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
     * @param versions what each version is, in the same order
     * @param files    each version's file in the mod ({@code assets/dross/...})
     * @param picked   the versions the user picked (numbered from 1), empty if they haven't yet
     */
    public record Sound(String group, String event, String label, List<String> plays, List<String> versions,
                        List<String> files, List<Integer> picked)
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
                    List.of("entity.trickster.laugh.v1", "entity.trickster.laugh.v2", "entity.trickster.laugh.v3", "entity.trickster.laugh.v4"),
                    List.of("the rising cackle: giggles building into a trilling shriek, dying off in wheezes", "the mocking heh: slow, deep, hollow heh... heh... heh..., a long hehhhh into a creak", "the manic stutter: rapid bursts catching in his throat, running away into a shaking eeee", "the whisper-scream: a breathy whispered giggle, a sharp breath in, then a harsh scream"),
                    List.of("sounds/trickster/laugh_1.ogg", "sounds/trickster/laugh_2.ogg", "sounds/trickster/laugh_3.ogg", "sounds/trickster/laugh_4.ogg"),
                    List.of(1, 3, 4)),
            new Sound("Lord of the Flock: his voice", "entity.trickster.ambient", "Idle",
                    List.of("entity.trickster.ambient.v1", "entity.trickster.ambient.v2", "entity.trickster.ambient.v3"),
                    List.of("a dry, rasping breath in and out", "straw rustling as his coat settles, the pole creaking, a crow muttering", "a low giggle to himself: hm-hm-hm, hh-heh"),
                    List.of("sounds/trickster/ambient_1.ogg", "sounds/trickster/ambient_2.ogg", "sounds/trickster/ambient_3.ogg"),
                    List.of(1, 2, 3)),
            new Sound("Lord of the Flock: his voice", "entity.trickster.wake", "Waking (timed with his wake: play it at its start)",
                    List.of("entity.trickster.wake.v1", "entity.trickster.wake.v2"),
                    List.of("a breath as his eyes light, his crows bursting up, hhhaaAH into a cackle", "a low chuckle waking in his throat, his crows bursting up, ha-ha-HAAA"),
                    List.of("sounds/trickster/wake_1.ogg", "sounds/trickster/wake_2.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: his voice", "entity.trickster.hurt", "Hurt",
                    List.of("entity.trickster.hurt.v1", "entity.trickster.hurt.v2", "entity.trickster.hurt.v3"),
                    List.of("ahk!: a choked, raspy yelp, straw crackling out of him", "a hiss through his teeth, then a strangled giggle", "a high cracked squeal, cut short"),
                    List.of("sounds/trickster/hurt_1.ogg", "sounds/trickster/hurt_2.ogg", "sounds/trickster/hurt_3.ogg"),
                    List.of(1, 3)),
            new Sound("Lord of the Flock: his voice", "entity.trickster.shriek", "The real one found among his clones",
                    List.of("entity.trickster.shriek.v1", "entity.trickster.shriek.v2"),
                    List.of("EEEYAAAAH!: rising and piercing, his crows cawing in alarm", "a snarling hiss tearing open into a deep, ragged AAAAGH!"),
                    List.of("sounds/trickster/shriek_1.ogg", "sounds/trickster/shriek_2.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: his voice", "entity.trickster.death", "Death (timed with his death: play it at its start; the thud is in it)",
                    List.of("entity.trickster.death.v1", "entity.trickster.death.v2"),
                    List.of("a long shriek dissolving into a storm of cawing crows, the empty coat's thud, the hat", "a shriek breaking into a last strangled laugh, the crows scattering, the thud, the hat"),
                    List.of("sounds/trickster/death_1.ogg", "sounds/trickster/death_2.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.swipe", "Swipe: one rake (play it at each blow)",
                    List.of("entity.trickster.swipe.v1", "entity.trickster.swipe.v2"),
                    List.of("the sleeve swishing, misty fingers raking the air, a dry rasp of breath", "a sharp whip of cloth, a misty hiss trailing it, a snort of a giggle"),
                    List.of("sounds/trickster/swipe_1.ogg", "sounds/trickster/swipe_2.ogg"),
                    List.of(1, 2)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.glide", "Gliding",
                    List.of("entity.trickster.glide.v1", "entity.trickster.glide.v2"),
                    List.of("his coat fluttering, a soft wind", "faster, the wind louder, crows' feathers ruffling"),
                    List.of("sounds/trickster/glide_1.ogg", "sounds/trickster/glide_2.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.dash", "The dash",
                    List.of("entity.trickster.dash.v1", "entity.trickster.dash.v2"),
                    List.of("air tearing past, his coat whipping, his crows clutching on", "heavier and lower, the cloth rattling, a short hah!"),
                    List.of("sounds/trickster/dash_1.ogg", "sounds/trickster/dash_2.ogg"),
                    List.of(1, 2)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.send_crows", "Send the crows (timed with send_crows: play it at its start)",
                    List.of("entity.trickster.send_crows.v1", "entity.trickster.send_crows.v2"),
                    List.of("his rasped crow's call, KRAAAW!, then the burst of wings and caws", "a hiss, a cackling ha-HAAA!, then the burst of wings and caws"),
                    List.of("sounds/trickster/send_crows_1.ogg", "sounds/trickster/send_crows_2.ogg"),
                    List.of(2)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.lob_pull", "Rotten pumpkin: the pull (play it at the lob's reach; the suck lands at gourd)",
                    List.of("entity.trickster.lob_pull.v1", "entity.trickster.lob_pull.v2"),
                    List.of("his sleeve rustling into his coat, a wet suck as the gourd comes free, drips", "wetter: a long sticky stretch, strands snapping, a gurgle"),
                    List.of("sounds/trickster/lob_pull_1.ogg", "sounds/trickster/lob_pull_2.ogg"),
                    List.of(2)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.lob_throw", "Rotten pumpkin: the throw (play it at the release)",
                    List.of("entity.trickster.lob_throw.v1", "entity.trickster.lob_throw.v2"),
                    List.of("the swing, a grunt (hup), the gourd tumbling away", "the swing, a giggle after it (heh-heh), the gourd tumbling away"),
                    List.of("sounds/trickster/lob_throw_1.ogg", "sounds/trickster/lob_throw_2.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.gourd_burst", "Rotten pumpkin: bursting where it lands",
                    List.of("entity.trickster.gourd_burst.v1", "entity.trickster.gourd_burst.v2"),
                    List.of("a wet splat and spatter, the poison hissing out", "its rotten rind cracking louder, a longer bubbling fizz"),
                    List.of("sounds/trickster/gourd_burst_1.ogg", "sounds/trickster/gourd_burst_2.ogg"),
                    List.of(2)),
            new Sound("Lord of the Flock: the field of scarecrows", "entity.trickster.sink", "Sinking into the ground (play it at sink's start)",
                    List.of("entity.trickster.sink.v1", "entity.trickster.sink.v2"),
                    List.of("the earth parting and closing, straw rustling, a muffled thump", "the same, a low giggle going down with him"),
                    List.of("sounds/trickster/sink_1.ogg", "sounds/trickster/sink_2.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: the field of scarecrows", "entity.trickster.rise", "Rising out of the ground (him and his clones)",
                    List.of("entity.trickster.rise.v1", "entity.trickster.rise.v2"),
                    List.of("the earth breaking open, straw bursting, his coat unfurling with a flap", "deeper: the ground heaving, a breath drawn in as he comes up"),
                    List.of("sounds/trickster/rise_1.ogg", "sounds/trickster/rise_2.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: the field of scarecrows", "entity.trickster.rest", "The scarecrow's rest (his 3 s rest loop)",
                    List.of("entity.trickster.rest.v1", "entity.trickster.rest.v2"),
                    List.of("a slow creak of the pole, straw settling", "two creaks as he sways there and back, a faint breath"),
                    List.of("sounds/trickster/rest_1.ogg", "sounds/trickster/rest_2.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: the field of scarecrows", "entity.trickster.heal", "Healing (now and then while he heals)",
                    List.of("entity.trickster.heal.v1", "entity.trickster.heal.v2"),
                    List.of("straw knitting back into him, a hollow drone, a slow raspy breath in", "straw knitting, the drone, a low contented hum"),
                    List.of("sounds/trickster/heal_1.ogg", "sounds/trickster/heal_2.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: the field of scarecrows", "entity.trickster.clone_pop", "A clone popping (at its pop)",
                    List.of("entity.trickster.clone_pop.v1", "entity.trickster.clone_pop.v2"),
                    List.of("a puff of straw and a flutter of crows", "a hollow pop, straw, crows, the clone's thin giggle dying"),
                    List.of("sounds/trickster/clone_pop_1.ogg", "sounds/trickster/clone_pop_2.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: the field of scarecrows", "entity.trickster.thud", "The empty coat dropping (already in the death; for any other drop)",
                    List.of("entity.trickster.thud.v1", "entity.trickster.thud.v2"),
                    List.of("a soft, heavy thump of cloth, straw crunching", "the same, the lantern on its chain clinking"),
                    List.of("sounds/trickster/thud_1.ogg", "sounds/trickster/thud_2.ogg"),
                    List.of(2)),
            new Sound("Lord of the Flock: his scythe (the opening)", "entity.trickster.arm_crows", "His crows flying off to fetch his scythe (at arm's crows)",
                    List.of("entity.trickster.arm_crows.v1", "entity.trickster.arm_crows.v2"),
                    List.of("a burst of wings and caws spiralling up and away", "his rasped kraa! sending them, then the wings"),
                    List.of("sounds/trickster/arm_crows_1.ogg", "sounds/trickster/arm_crows_2.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: his scythe (the opening)", "entity.trickster.scythe_puff", "His scythe appearing in a puff of green smoke (at arm's puff)",
                    List.of("entity.trickster.scythe_puff.v1", "entity.trickster.scythe_puff.v2", "entity.trickster.scythe_puff.v3"),
                    List.of("a deep whoomp of smoke, a fizzing hiss, a glassy shimmer", "a sharp poof, the poison fizzing and bubbling out", "a breath of air sucked in, the puff, the blade's ring"),
                    List.of("sounds/trickster/scythe_puff_1.ogg", "sounds/trickster/scythe_puff_2.ogg", "sounds/trickster/scythe_puff_3.ogg"),
                    List.of(2)),
            new Sound("Lord of the Flock: his scythe (the opening)", "entity.trickster.scythe_catch", "Catching his scythe (at arm's catch)",
                    List.of("entity.trickster.scythe_catch.v1", "entity.trickster.scythe_catch.v2"),
                    List.of("the snath slapping into his grip, the rusted blade ringing", "the same, and his low gleeful heh-heh"),
                    List.of("sounds/trickster/scythe_catch_1.ogg", "sounds/trickster/scythe_catch_2.ogg"),
                    List.of(2)),
            new Sound("Lord of the Flock: his scythe (the opening)", "entity.trickster.scythe_twirl", "Twirling his scythe (at arm's twirl)",
                    List.of("entity.trickster.scythe_twirl.v1", "entity.trickster.scythe_twirl.v2", "entity.trickster.scythe_twirl.v3"),
                    List.of("two big whooshes as it spins round, a soft hum of the blade", "three quick whooshes, then a clean shing as it stops", "a whirring spin, whum-whum-whum, slowing, then the ring"),
                    List.of("sounds/trickster/scythe_twirl_1.ogg", "sounds/trickster/scythe_twirl_2.ogg", "sounds/trickster/scythe_twirl_3.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.scythe_throw", "Throwing his scythe (the boomerang)",
                    List.of("entity.trickster.scythe_throw.v1", "entity.trickster.scythe_throw.v2"),
                    List.of("a heave, the blade whirling away, a long humming spin", "a whip of air, a gleeful heh!, the blade whistling off"),
                    List.of("sounds/trickster/scythe_throw_1.ogg", "sounds/trickster/scythe_throw_2.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.scythe_hit", "His scythe hitting something",
                    List.of("entity.trickster.scythe_hit.v1", "entity.trickster.scythe_hit.v2"),
                    List.of("a dull slice and thunk, the old blade ringing", "the same biting into soil, earth crumbling"),
                    List.of("sounds/trickster/scythe_hit_1.ogg", "sounds/trickster/scythe_hit_2.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.corn_rise", "The blighted corn rising",
                    List.of("entity.trickster.corn_rise.v1", "entity.trickster.corn_rise.v2"),
                    List.of("soil breaking, a rush of dry stalks, leaves slapping together", "deeper, the ground heaving, a hollow giggle in the rows"),
                    List.of("sounds/trickster/corn_rise_1.ogg", "sounds/trickster/corn_rise_2.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.corn_rustle", "Something stalking through the corn",
                    List.of("entity.trickster.corn_rustle.v1", "entity.trickster.corn_rustle.v2"),
                    List.of("a long dry hush swelling and fading, stalks cracking", "quick darting rustles, a stop, another"),
                    List.of("sounds/trickster/corn_rustle_1.ogg", "sounds/trickster/corn_rustle_2.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.corn_wither", "The corn withering away",
                    List.of("entity.trickster.corn_wither.v1", "entity.trickster.corn_wither.v2"),
                    List.of("dry crackling, stalks crumbling to dust, a sigh", "the same, a thin wheeze as the last falls"),
                    List.of("sounds/trickster/corn_wither_1.ogg", "sounds/trickster/corn_wither_2.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.fake_laugh", "The decoy's laugh (the fake laugh)",
                    List.of("entity.trickster.fake_laugh.v1", "entity.trickster.fake_laugh.v2"),
                    List.of("a thin, too-high giggle answered by echoes", "lower, ending in a wheeze"),
                    List.of("sounds/trickster/fake_laugh_1.ogg", "sounds/trickster/fake_laugh_2.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.posts_rise", "The scarecrow posts rising",
                    List.of("entity.trickster.posts_rise.v1", "entity.trickster.posts_rise.v2"),
                    List.of("wood groaning up out of the ground, soil falling, crossbars knocking", "the same, wind whistling through them and a giggle"),
                    List.of("sounds/trickster/posts_rise_1.ogg", "sounds/trickster/posts_rise_2.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.torrent", "The crow torrent",
                    List.of("entity.trickster.torrent.v1", "entity.trickster.torrent.v2"),
                    List.of("an enormous flock bursting out in a roar of wings and caws", "his rasped scream first, the flock tearing out after it"),
                    List.of("sounds/trickster/torrent_1.ogg", "sounds/trickster/torrent_2.ogg"),
                    List.of(1)),
            new Sound("Lord of the Flock: his moves", "entity.trickster.last_laugh_split", "The Last Laugh: splitting into seven",
                    List.of("entity.trickster.last_laugh_split.v1", "entity.trickster.last_laugh_split.v2"),
                    List.of("a crack of straw and wind, seven voices cackling at once", "the same, his crows bursting out with it"),
                    List.of("sounds/trickster/last_laugh_split_1.ogg", "sounds/trickster/last_laugh_split_2.ogg"),
                    List.of(1)),
            new Sound("The Plague Crow", "entity.plague_crow.ambient", "Idle (caws)",
                    List.of("entity.plague_crow.ambient.v1", "entity.plague_crow.ambient.v2", "entity.plague_crow.ambient.v3"),
                    List.of("one caw", "kah-kah", "its soft throaty rattle"),
                    List.of("sounds/plague_crow/ambient_1.ogg", "sounds/plague_crow/ambient_2.ogg", "sounds/plague_crow/ambient_3.ogg"),
                    List.of(1, 2, 3)),
            new Sound("The Plague Crow", "entity.plague_crow.hurt", "Hurt",
                    List.of("entity.plague_crow.hurt.v1", "entity.plague_crow.hurt.v2"),
                    List.of("one short, higher kah!", "a choked kkah!, the caw catching in its throat"),
                    List.of("sounds/plague_crow/hurt_1.ogg", "sounds/plague_crow/hurt_2.ogg"),
                    List.of(1, 2)),
            new Sound("The Plague Crow", "entity.plague_crow.death", "Death",
                    List.of("entity.plague_crow.death.v1", "entity.plague_crow.death.v2"),
                    List.of("a caw that breaks, trailing off into a croak, a flutter, the thump", "a weak kaah... kah, a croak, a flop"),
                    List.of("sounds/plague_crow/death_1.ogg", "sounds/plague_crow/death_2.ogg"),
                    List.of(1)),
            new Sound("The Plague Crow", "entity.plague_crow.flap", "Flapping",
                    List.of("entity.plague_crow.flap.v1"),
                    List.of("one wingbeat"),
                    List.of("sounds/plague_crow/flap.ogg"),
                    List.of()),
            new Sound("The Plague Crow", "entity.plague_crow.takeoff", "Taking off",
                    List.of("entity.plague_crow.takeoff.v1"),
                    List.of("a spring and three big wingbeats"),
                    List.of("sounds/plague_crow/takeoff.ogg"),
                    List.of()),
            new Sound("The Plague Crow", "entity.plague_crow.peck", "A peck",
                    List.of("entity.plague_crow.peck.v1", "entity.plague_crow.peck.v2"),
                    List.of("a hard beak tap and its thwack", "two quick stabs and a little grunt"),
                    List.of("sounds/plague_crow/peck_1.ogg", "sounds/plague_crow/peck_2.ogg"),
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
