package com.reg21meme.dross.boss.trickster;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.boss.golem.ColossusGameTest;
import com.reg21meme.dross.boss.ratking.PoisonCloud;
import com.reg21meme.dross.registry.ModEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestAssertException;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.gametest.GameTestHooks;
import net.neoforged.neoforge.gametest.GameTestHolder;

import java.util.ArrayList;
import java.util.List;
import java.util.function.BooleanSupplier;
import java.util.function.Consumer;
import java.util.function.Supplier;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

/**
 * Headless tests (GameTest) for the Lord of the Flock's fight ({@link Trickster}; tools/trickster/BOSS_PLAN.md), each in
 * its own batch (a boss sees players 48 blocks off: side by side the tests would wake each other's), on a flat stone
 * field under a barrier roof, with stand-in players:
 * <ul>
 *   <li>he hangs dormant until a survival player comes near (not a creative one, not one far off), then wakes and shows
 *       his bar; a hit wakes a dormant one without hurting him; one from a spawn egg wakes at once;</li>
 *   <li>his stage lines stop a hit, he laughs (unhurtable), and the Field of Scarecrows rises: 3 clones in stage 2, 5 in
 *       stage 3, the crows only on the clones, none on him;</li>
 *   <li>resting in it he heals; hitting him pops every clone and stops the heal; a clone pops to one hit;</li>
 *   <li>a swipe hurts a player within reach (not one beyond it);</li>
 *   <li>his crows leave their perches, peck his target and come back (their perches show them again);</li>
 *   <li>his rotten pumpkin's burst hurts and leaves a cloud of Poison II; a lob throws one;</li>
 *   <li>his death pops his clones and his crows crumble, and his body lies there.</li>
 * </ul>
 * Waits count ticks of the field's own entities (they tick only once its land has loaded, {@link
 * ColossusGameTest#waitForArena}); a wait that runs out keeps its failure and a watchdog fails the test with it
 * (BOSS_GUIDE.md, Tests).
 */
@GameTestHolder(TricksterFightGameTest.NAMESPACE)
@PrefixGameTestTemplate(false)
@EventBusSubscriber(modid = Dross.MODID)
public final class TricksterFightGameTest
{
    /** The tests' namespace: set it to one of their own (say "dross_trickster") to run them alone ({@code .\gradlew.bat
     *  runGameTestServer -PgameTestNamespaces=dross_trickster -PgameTestWorld=<a new folder>}); the field is made under
     *  it too. */
    static final String NAMESPACE = Dross.MODID;
    static final String FIELD = "trickster_test_field";
    static final int FIELD_SIZE = 41;
    private static final BlockPos MIDDLE = new BlockPos(FIELD_SIZE / 2, ColossusGameTest.FLOOR_Y + 1, FIELD_SIZE / 2);
    private static final int TIMEOUT = ColossusGameTest.ARENA_WAIT_TICKS + 6000;
    /** The opening, from the wake to the fight: wake, arm, the whisper laugh, their blends and a margin (computed from the
     *  animations, never a fixed number). */
    private static final int OPENING_TICKS = TricksterAnims.WAKE.ticks() + TricksterAnims.ARM.ticks()
            + TricksterAnims.LAUGH_WHISPER.ticks() + 3 * 6 + 80;
    private static final float YAW_SOUTH = 0.0F;
    private static final float YAW_NORTH = 180.0F;
    /** Stand-in players this tough take his blows without dying. */
    private static final float TOUGH = 1000.0F;

    private TricksterFightGameTest() {}

    @SubscribeEvent
    public static void onServerStarted(ServerStartedEvent event)
    {
        if (!GameTestHooks.isGametestEnabled())
        {
            return;
        }
        StructureTemplate template = event.getServer().getStructureManager().getOrCreate(ResourceLocation.fromNamespaceAndPath(NAMESPACE, FIELD));
        template.load(event.getServer().registryAccess().lookupOrThrow(Registries.BLOCK),
                ColossusGameTest.floorTemplate(FIELD_SIZE, FIELD_SIZE));
    }

    // ------------------------------------------------------------------ helpers

    /** One test's run: its players, its failure (kept for the watchdog), its waits. */
    private static final class Run
    {
        final GameTestHelper helper;
        final List<ServerPlayer> players = new ArrayList<>();
        /** What the test made that must go when it ends, failed or not (a boss left behind after a failure went on
         *  fighting and hurt the next test's players, December 18, 2026). */
        final List<net.minecraft.world.entity.Entity> made = new ArrayList<>();
        RuntimeException failure;
        int waited;

        Run(GameTestHelper helper)
        {
            this.helper = helper;
            helper.startSequence()
                    .thenWaitUntil(() -> {
                        if (this.failure == null)
                        {
                            throw new GameTestAssertException("still running");
                        }
                    })
                    .thenExecute(() -> {
                        ColossusGameTest.leaveAll(this.players);
                        this.clearUp();
                        throw this.failure;
                    });
        }

        <T extends net.minecraft.world.entity.Entity> T made(T entity)
        {
            this.made.add(entity);
            return entity;
        }

        void clearUp()
        {
            for (net.minecraft.world.entity.Entity e : this.made)
            {
                if (!e.isRemoved())
                {
                    e.discard();
                }
            }
        }

        ServerLevel level()
        {
            return this.helper.getLevel();
        }

        Vec3 at(BlockPos rel)
        {
            return this.helper.absoluteVec(Vec3.atBottomCenterOf(rel));
        }

        ServerPlayer join(String name, BlockPos at, GameType mode, boolean tough)
        {
            ServerPlayer player = ColossusGameTest.joinPlayer(this.helper, name, at, YAW_NORTH);
            player.setGameMode(mode);
            if (tough)
            {
                player.getAttribute(Attributes.MAX_HEALTH).setBaseValue(TOUGH);
                player.setHealth(TOUGH);
            }
            else
            {
                player.getAbilities().invulnerable = true;
            }
            this.players.add(player);
            return player;
        }

        /** A step that runs only while nothing has failed (a failure in it is kept). */
        Runnable step(Runnable body)
        {
            return () -> {
                if (this.failure != null)
                {
                    return;
                }
                try
                {
                    body.run();
                }
                catch (RuntimeException e)
                {
                    this.failure = e instanceof GameTestAssertException ? e : wrap(e);
                }
            };
        }

        /** A wait for {@code done}, giving up after {@code ticks} with a failure saying what it saw. */
        Runnable waitFor(String what, int ticks, BooleanSupplier done, Supplier<String> saw)
        {
            return () -> {
                if (this.failure != null)
                {
                    return;
                }
                try
                {
                    if (done.getAsBoolean())
                    {
                        this.waited = 0;
                        return;
                    }
                }
                catch (RuntimeException e)
                {
                    this.failure = wrap(e);
                    return;
                }
                if (++this.waited > ticks)
                {
                    this.waited = 0;
                    this.failure = new GameTestAssertException("waited " + ticks + " ticks for " + what + ": " + saw.get());
                    return;
                }
                throw new GameTestAssertException("waiting for " + what);
            };
        }

        Runnable finish()
        {
            return () -> {
                if (this.failure == null)
                {
                    ColossusGameTest.leaveAll(this.players);
                    this.clearUp();
                    this.helper.succeed();
                }
            };
        }
    }

    private static GameTestAssertException wrap(RuntimeException e)
    {
        GameTestAssertException failure = new GameTestAssertException("the test threw " + e);
        failure.initCause(e);
        return failure;
    }

    private static void expect(boolean condition, String message)
    {
        if (!condition)
        {
            throw new GameTestAssertException(message);
        }
    }

    /** Runs a test once its field has loaded. */
    private static void run(GameTestHelper helper, Consumer<GameTestHelper> self, Consumer<Run> body)
    {
        if (ColossusGameTest.waitForArena(helper, self, FIELD_SIZE, FIELD_SIZE))
        {
            return;
        }
        body.accept(new Run(helper));
    }

    /** A Lord of the Flock on the field at {@code at}, facing {@code yaw}, dormant or awake at once. */
    private static Trickster boss(Run run, BlockPos at, float yaw, boolean dormant)
    {
        Trickster boss = Trickster.spawnBoss(run.level(), run.at(at), yaw, dormant);
        if (boss == null)
        {
            throw new GameTestAssertException("couldn't make a Lord of the Flock");
        }
        boss.holdOffField(1_000_000);
        return run.made(boss);
    }

    /** A hit from a player (the same every time: within his hit cap). */
    private static boolean hit(Trickster boss, ServerPlayer by, float amount)
    {
        boss.invulnerableTime = 0;
        return boss.hurt(by.damageSources().playerAttack(by), amount);
    }

    /** His boss bar shows the look of this stage (its name the stage's key: the client draws that look). */
    private static void expectBar(Trickster boss, int stage)
    {
        String key = boss.bossBar() != null
                && boss.bossBar().getName().getContents() instanceof net.minecraft.network.chat.contents.TranslatableContents c
                ? c.getKey() : null;
        expect(TricksterTuning.barKey(stage).equals(key), "in stage " + stage + " his bar should be "
                + TricksterTuning.barKey(stage) + ", not " + key);
    }

    /** His crows circling in a flock over {@code target} (round 4: the Field's and the Posts' crows sit on nobody). */
    private static int flockOver(Trickster boss, LivingEntity target)
    {
        int n = 0;
        for (PlagueCrow crow : boss.crowsOut())
        {
            double dx = crow.getX() - target.getX();
            double dz = crow.getZ() - target.getZ();
            n += crow.inFlock() && Math.sqrt(dx * dx + dz * dz) <= TricksterTuning.FLOCK_RADIUS * 1.3D + 3.0D
                    && crow.getY() - target.getY() >= TricksterTuning.FLOCK_HEIGHT - 4.0D ? 1 : 0;
        }
        return n;
    }

    /** Poison clouds within {@code r} blocks (across) of {@code at}. */
    private static int cloudsNear(Run run, Vec3 at, double r)
    {
        return run.level().getEntitiesOfClass(PoisonCloud.class, new AABB(at, at).inflate(r, 3.0D, r)).size();
    }

    /** His clones stalking the corn with him. */
    private static List<TricksterClone> stalkers(Trickster boss)
    {
        return boss.level().getEntitiesOfClass(TricksterClone.class, boss.getBoundingBox().inflate(40.0D),
                c -> c.belongsTo(boss) && c.isStalker() && !c.isPopping());
    }

    private static int clonesWithCrows(Trickster boss)
    {
        int n = 0;
        for (TricksterClone clone : boss.clones())
        {
            n += clone.crowCount() > 0 ? 1 : 0;
        }
        return n;
    }

    // ------------------------------------------------------------------ his sounds

    /**
     * Every sound he and his crows play by name is registered, each version's own event too: the fight plays his three
     * laughs by version (laugh.v4, .v1, .v3, each in time with its animation), and unregistered they were silent
     * (TricksterNoise skips a name it can't find; the user, December 17, 2026: "no sound for the laughs").
     */
    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = FIELD, batch = "dross_trickster_sounds")
    public static void everySoundHeNamesIsRegistered(GameTestHelper helper)
    {
        List<String> missing = new ArrayList<>();
        for (TricksterSounds.Sound sound : TricksterSounds.ALL)
        {
            if (TricksterNoise.get(sound.event()) == null)
            {
                missing.add(sound.event());
            }
            for (String version : sound.plays())
            {
                if (TricksterNoise.get(version) == null)
                {
                    missing.add(version);
                }
            }
        }
        for (TricksterAnims.Anim laugh : List.of(TricksterAnims.LAUGH_WHISPER, TricksterAnims.LAUGH_RISING, TricksterAnims.LAUGH_MANIC))
        {
            String name = TricksterNoise.BOSS + "laugh.v" + Trickster.laughVersionOf(laugh);
            if (TricksterNoise.get(name) == null)
            {
                missing.add(name);
            }
        }
        if (!missing.isEmpty())
        {
            throw new GameTestAssertException("these sounds aren't registered, so the fight plays nothing for them: " + missing);
        }
        helper.succeed();
    }

    /**
     * The animation row ({@code /dross showcase boss_animations trickster row}; the user, December 17, 2026): a copy
     * playing a once-animation (his hurt) plays it again and again, and one playing an animation that keeps its last
     * pose (his death) does too, after a longer pause; neither goes back to standing idle.
     */
    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = FIELD, batch = "dross_trickster_row", timeoutTicks = TIMEOUT)
    public static void theRowLoopsItsAnimations(GameTestHelper helper)
    {
        run(helper, TricksterFightGameTest::theRowLoopsItsAnimations, run -> {
            Trickster hurt = Trickster.spawnShowcase(helper.getLevel(), run.at(MIDDLE.offset(-4, 0, 0)), YAW_SOUTH);
            Trickster death = Trickster.spawnShowcase(helper.getLevel(), run.at(MIDDLE.offset(4, 0, 0)), YAW_SOUTH);
            expect(hurt != null && death != null, "the showcase copies didn't spawn");
            hurt.loopShowcase(TricksterAnims.HURT.name());
            death.loopShowcase(TricksterAnims.DEATH.name());
            int hurtStart = hurt.anim.count();
            int deathStart = death.anim.count();
            int wait = 3 * (TricksterAnims.DEATH.ticks() + 60) + 200;
            helper.startSequence()
                    .thenWaitUntil(run.waitFor("both to play their animations twice more", wait,
                            () -> hurt.anim.count() >= hurtStart + 2 && death.anim.count() >= deathStart + 2,
                            () -> "hurt played " + (hurt.anim.count() - hurtStart) + " more times (now "
                                    + hurt.anim.current().name() + "), death " + (death.anim.count() - deathStart)
                                    + " (now " + death.anim.current().name() + ")"))
                    .thenExecute(run.step(() -> {
                        expect(hurt.anim.is(TricksterAnims.HURT), "the hurt copy should still play hurt, not "
                                + hurt.anim.current().name());
                        expect(death.anim.is(TricksterAnims.DEATH), "the death copy should still play death, not "
                                + death.anim.current().name());
                        expect(TricksterAnims.HURT.name().equals(hurt.showcaseLoop()), "its loop should be kept");
                    }))
                    .thenSucceed();
        });
    }

    // ------------------------------------------------------------------ waking

    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = FIELD, batch = "dross_trickster_wake", timeoutTicks = TIMEOUT)
    public static void wakesForAPlayerNear(GameTestHelper helper)
    {
        run(helper, TricksterFightGameTest::wakesForAPlayerNear, run -> {
            Trickster boss = boss(run, MIDDLE, YAW_SOUTH, true);
            run.join("trickster_creative", MIDDLE.offset(4, 0, 4), GameType.CREATIVE, false);
            ServerPlayer walker = run.join("trickster_walker", MIDDLE.offset(0, 0, 19), GameType.SURVIVAL, false);
            helper.startSequence()
                    .thenIdle(40)
                    .thenExecute(run.step(() -> {
                        expect(boss.isDormant(), "a creative player near and a survival one 19 blocks off shouldn't wake him ("
                                + boss.phase() + ")");
                        expect(boss.crowCount() == TricksterAnims.CROWS, "every perch should hold a crow, not " + boss.crowCount());
                        Vec3 near = run.at(MIDDLE.offset(0, 0, 10));
                        walker.teleportTo(near.x, near.y, near.z);
                    }))
                    .thenWaitUntil(run.waitFor("him to wake", 60, () -> !boss.isDormant(), () -> "" + boss.phase()))
                    .thenExecute(run.step(() -> {
                        expect(boss.phase() == Trickster.Phase.WAKING, "he should be waking, not " + boss.phase());
                        float before = boss.getHealth();
                        hit(boss, walker, 10.0F);
                        expect(boss.getHealth() == before, "he can't be hurt while he wakes");
                    }))
                    .thenWaitUntil(run.waitFor("him to fight", OPENING_TICKS, () -> boss.phase() == Trickster.Phase.FIGHT
                            || boss.phase() == Trickster.Phase.MOVE, () -> "" + boss.phase()))
                    .thenExecute(run.step(() -> {
                        expect(boss.getTarget() == walker, "he should fight the survival player, not " + boss.getTarget());
                        expect(boss.bossBar() != null && boss.bossBar().getPlayers().contains(walker),
                                "his boss bar should show to the player near");
                    }))
                    .thenExecute(run.finish());
        });
    }

    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = FIELD, batch = "dross_trickster_hitwake", timeoutTicks = TIMEOUT)
    public static void aHitWakesHimWithoutDamage(GameTestHelper helper)
    {
        run(helper, TricksterFightGameTest::aHitWakesHimWithoutDamage, run -> {
            Trickster boss = boss(run, MIDDLE, YAW_SOUTH, true);
            ServerPlayer archer = run.join("trickster_archer", MIDDLE.offset(0, 0, 19), GameType.SURVIVAL, false);
            helper.startSequence()
                    .thenIdle(10)
                    .thenExecute(run.step(() -> {
                        expect(boss.isDormant(), "no one near: he should hang dormant");
                        float before = boss.getHealth();
                        boolean hurt = hit(boss, archer, 10.0F);
                        expect(!hurt && boss.getHealth() == before, "the hit should only wake him (no damage)");
                        expect(boss.phase() == Trickster.Phase.WAKING, "the hit should wake him, not " + boss.phase());
                    }))
                    .thenExecute(run.finish());
        });
    }

    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = FIELD, batch = "dross_trickster_egg", timeoutTicks = TIMEOUT)
    public static void spawnEggOneFightsAtOnce(GameTestHelper helper)
    {
        run(helper, TricksterFightGameTest::spawnEggOneFightsAtOnce, run -> {
            Trickster boss = ModEntities.TRICKSTER.get().spawn(run.level(), helper.absolutePos(MIDDLE), MobSpawnType.SPAWN_EGG);
            ServerPlayer player = run.join("trickster_egg_player", MIDDLE.offset(0, 0, 18), GameType.SURVIVAL, false);
            helper.startSequence()
                    .thenWaitUntil(run.waitFor("him to wake", 20, () -> boss != null && !boss.isDormant(),
                            () -> boss == null ? "none spawned" : "" + boss.phase()))
                    .thenWaitUntil(run.waitFor("him to fight", OPENING_TICKS, () -> boss.phase() == Trickster.Phase.FIGHT
                            || boss.phase() == Trickster.Phase.MOVE, () -> "" + boss.phase()))
                    .thenExecute(run.step(() -> expect(boss.getTarget() == player,
                            "an egg's Lord of the Flock should go for the player, not " + boss.getTarget())))
                    .thenExecute(run.step(boss::discard))
                    .thenExecute(run.finish());
        });
    }

    // ------------------------------------------------------------------ stages and the Field of Scarecrows

    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = FIELD, batch = "dross_trickster_stages", timeoutTicks = TIMEOUT)
    public static void stageLinesBringTheField(GameTestHelper helper)
    {
        run(helper, TricksterFightGameTest::stageLinesBringTheField, run -> {
            Trickster boss = boss(run, MIDDLE, YAW_SOUTH, false);
            ServerPlayer player = run.join("trickster_stager", MIDDLE.offset(0, 0, 9), GameType.SURVIVAL, false);
            float[] line = {0.0F};
            helper.startSequence()
                    .thenWaitUntil(run.waitFor("him to fight", OPENING_TICKS, () -> boss.phase() == Trickster.Phase.FIGHT
                            || boss.phase() == Trickster.Phase.MOVE, () -> "" + boss.phase()))
                    .thenExecute(run.step(() -> {
                        expectBar(boss, 1);
                        line[0] = boss.getMaxHealth() * TricksterTuning.STAGE2_SHARE;
                        boss.setHealth(line[0] + 2.0F);
                        hit(boss, player, 15.0F);
                        expect(Math.abs(boss.getHealth() - line[0]) < 0.01F, "a hit past the stage line should stop at "
                                + line[0] + ", not " + boss.getHealth());
                        expect(boss.stage() == 2, "he should be in stage 2, not " + boss.stage());
                        expect(boss.phase() == Trickster.Phase.LAUGH, "he should laugh, not " + boss.phase());
                        expect(boss.animSync().is(TricksterAnims.LAUGH_RISING), "stage 2's line is the rising laugh");
                        hit(boss, player, 15.0F);
                        expect(Math.abs(boss.getHealth() - line[0]) < 0.01F, "he can't be hurt while he laughs");
                    }))
                    .thenWaitUntil(run.waitFor("the field", 300, boss::inField, () -> "" + boss.phase()))
                    .thenExecute(run.step(() -> {
                        expectBar(boss, 2);
                        expect(boss.clones().size() == TricksterTuning.FIELD_CLONES[1], "stage 2's field should have "
                                + TricksterTuning.FIELD_CLONES[1] + " clones, not " + boss.clones().size());
                    }))
                    .thenWaitUntil(run.waitFor("the flock circling over his target, on nobody", 300,
                            () -> boss.crowCount() == 0 && clonesWithCrows(boss) == 0
                                    && flockOver(boss, player) >= TricksterAnims.CROWS / 2,
                            () -> "he has " + boss.crowCount() + " crows, " + clonesWithCrows(boss) + " of "
                                    + boss.clones().size() + " clones have some, " + flockOver(boss, player)
                                    + " circle over his target"))
                    .thenIdle(40)
                    .thenExecute(run.step(() -> {
                        expect(boss.crowCount() == 0 && clonesWithCrows(boss) == 0, "no crow should land on anyone while the "
                                + "field stands (he has " + boss.crowCount() + ", " + clonesWithCrows(boss) + " clones some)");
                        expect(!boss.isEvil(), "stage 2 should keep his green");
                        boss.endField(false);
                    }))
                    .thenIdle(2)
                    .thenExecute(run.step(() -> expect(boss.crowsOut().stream().noneMatch(PlagueCrow::inFlock),
                            "once it's over the flock should fly home to him ("
                                    + boss.crowsOut().stream().filter(PlagueCrow::inFlock).count() + " still circle)")))
                    .thenWaitUntil(run.waitFor("the clones to go", 40, () -> boss.clones().isEmpty() && !boss.inField(),
                            () -> boss.clones().size() + " clones, " + boss.phase()))
                    .thenWaitUntil(run.waitFor("him to fight again", 60, () -> boss.phase() == Trickster.Phase.FIGHT
                            || boss.phase() == Trickster.Phase.MOVE, () -> "" + boss.phase()))
                    .thenExecute(run.step(() -> {
                        line[0] = boss.getMaxHealth() * TricksterTuning.STAGE3_SHARE;
                        boss.setHealth(line[0] + 2.0F);
                        hit(boss, player, 15.0F);
                        expect(Math.abs(boss.getHealth() - line[0]) < 0.01F, "a hit past stage 3's line should stop at "
                                + line[0] + ", not " + boss.getHealth());
                        expect(boss.stage() == 3 && boss.phase() == Trickster.Phase.LAUGH, "stage 3 and a laugh, not stage "
                                + boss.stage() + " " + boss.phase());
                        expect(boss.animSync().is(TricksterAnims.LAUGH_MANIC), "stage 3's line is the manic laugh");
                    }))
                    .thenIdle(2)
                    .thenExecute(run.step(() -> expect(boss.isEvil(), "stage 3 should bring his blood red look")))
                    .thenWaitUntil(run.waitFor("stage 3's field", 300, boss::inField, () -> "" + boss.phase()))
                    .thenExecute(run.step(() -> {
                        expectBar(boss, 3);
                        expect(boss.clones().size() == TricksterTuning.FIELD_CLONES[2], "stage 3's field should have "
                                + TricksterTuning.FIELD_CLONES[2] + " clones, not " + boss.clones().size());
                    }))
                    .thenWaitUntil(run.waitFor("stage 3's flock over his target, red-eyed, on nobody", 300,
                            () -> boss.crowCount() == 0 && clonesWithCrows(boss) == 0
                                    && flockOver(boss, player) >= TricksterAnims.CROWS / 2
                                    && boss.crowsOut().stream().allMatch(PlagueCrow::hasRedEyes),
                            () -> "he has " + boss.crowCount() + " crows, " + flockOver(boss, player) + " circle over his "
                                    + "target, " + boss.crowsOut().stream().filter(PlagueCrow::hasRedEyes).count() + " of "
                                    + boss.crowsOut().size() + " red-eyed"))
                    .thenExecute(run.step(() -> {
                        for (TricksterClone clone : boss.clones())
                        {
                            expect(clone.isEvil(), "stage 3's clones should be blood red too");
                        }
                        boss.endField(false);
                        boss.discard();
                    }))
                    .thenExecute(run.finish());
        });
    }

    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = FIELD, batch = "dross_trickster_found", timeoutTicks = TIMEOUT)
    public static void healsInTheFieldUntilFound(GameTestHelper helper)
    {
        run(helper, TricksterFightGameTest::healsInTheFieldUntilFound, run -> {
            Trickster boss = boss(run, MIDDLE, YAW_SOUTH, false);
            ServerPlayer player = run.join("trickster_seeker", MIDDLE.offset(0, 0, 9), GameType.SURVIVAL, false);
            float[] health = {0.0F};
            helper.startSequence()
                    .thenWaitUntil(run.waitFor("him to fight", OPENING_TICKS, () -> boss.phase() == Trickster.Phase.FIGHT
                            || boss.phase() == Trickster.Phase.MOVE, () -> "" + boss.phase()))
                    .thenExecute(run.step(() -> {
                        boss.setHealth(boss.getMaxHealth() * TricksterTuning.STAGE2_SHARE + 1.0F);
                        hit(boss, player, 10.0F); // into stage 2 and its field
                        boss.setHealth(boss.getMaxHealth() * 0.6F);
                    }))
                    .thenWaitUntil(run.waitFor("the field", 300, boss::inField, () -> "" + boss.phase()))
                    .thenExecute(run.step(() -> health[0] = boss.getHealth()))
                    .thenIdle(40)
                    .thenExecute(run.step(() -> {
                        float gained = boss.getHealth() - health[0];
                        expect(gained >= 40 * TricksterTuning.HEAL_PER_TICK - 1.0F, "resting 40 ticks he should heal about "
                                + 40 * TricksterTuning.HEAL_PER_TICK + ", not " + gained);
                        expect(boss.clones().size() == TricksterTuning.FIELD_CLONES[1], "his clones should stand");
                        hit(boss, player, 5.0F); // found
                        expect(!boss.inField(), "hitting the real one should end the field (" + boss.phase() + ")");
                        for (TricksterClone clone : boss.level().getEntitiesOfClass(TricksterClone.class,
                                boss.getBoundingBox().inflate(32.0D), c -> c.belongsTo(boss)))
                        {
                            expect(clone.isPopping(), "every clone should pop when he's hit");
                        }
                        health[0] = boss.getHealth();
                        boss.setNoAi(true); // (holds him still: no more field, no moves)
                    }))
                    .thenIdle(40)
                    .thenExecute(run.step(() -> {
                        expect(boss.getHealth() <= health[0] + 0.01F, "the heal should stop once he's found ("
                                + health[0] + " -> " + boss.getHealth() + ")");
                        expect(boss.level().getEntitiesOfClass(TricksterClone.class, boss.getBoundingBox().inflate(32.0D),
                                c -> c.belongsTo(boss)).isEmpty(), "the popped clones should be gone");
                        boss.discard();
                    }))
                    .thenExecute(run.finish());
        });
    }

    /**
     * Hitting a clone (not him) in his Field of Scarecrows pops that one into a poison cloud where it stood, the others
     * standing on (round 4, the user, December 18, 2026: "when I hit a clone it shouldn't ... break the others"); then
     * hitting him ends the field and the others pop with no poison.
     */
    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = FIELD, batch = "dross_trickster_clonehit", timeoutTicks = TIMEOUT)
    public static void hittingACloneLeavesItsPoison(GameTestHelper helper)
    {
        run(helper, TricksterFightGameTest::hittingACloneLeavesItsPoison, run -> {
            Trickster boss = boss(run, MIDDLE, YAW_SOUTH, false);
            ServerPlayer player = run.join("trickster_swatter", MIDDLE.offset(0, 0, 9), GameType.SURVIVAL, false);
            TricksterClone[] struck = new TricksterClone[1];
            Vec3[] spot = new Vec3[1];
            helper.startSequence()
                    .thenWaitUntil(run.waitFor("him to fight", OPENING_TICKS, () -> boss.phase() == Trickster.Phase.FIGHT
                            || boss.phase() == Trickster.Phase.MOVE, () -> "" + boss.phase()))
                    .thenExecute(run.step(() -> {
                        boss.setHealth(boss.getMaxHealth() * TricksterTuning.STAGE2_SHARE + 1.0F);
                        hit(boss, player, 10.0F);
                    }))
                    .thenWaitUntil(run.waitFor("the field", 300, () -> boss.phase() == Trickster.Phase.FIELD, () -> "" + boss.phase()))
                    .thenExecute(run.step(() -> {
                        List<TricksterClone> all = boss.clones();
                        expect(all.size() == TricksterTuning.FIELD_CLONES[1], "stage 2's field should have "
                                + TricksterTuning.FIELD_CLONES[1] + " clones, not " + all.size());
                        struck[0] = all.get(0);
                        spot[0] = struck[0].position();
                        struck[0].invulnerableTime = 0;
                        expect(struck[0].hurt(player.damageSources().playerAttack(player), 1.0F), "a clone should take the hit");
                        expect(struck[0].isPopping(), "the clone hit should pop");
                        for (TricksterClone clone : all.subList(1, all.size()))
                        {
                            expect(!clone.isPopping(), "hitting one clone shouldn't pop the others");
                        }
                        expect(boss.phase() == Trickster.Phase.FIELD, "the field should stand on (" + boss.phase() + ")");
                    }))
                    .thenWaitUntil(run.waitFor("its poison cloud where it stood", 60,
                            () -> struck[0].isRemoved() && cloudsNear(run, spot[0], 1.5D) == 1,
                            () -> "removed " + struck[0].isRemoved() + ", " + cloudsNear(run, spot[0], 1.5D) + " clouds there"))
                    .thenExecute(run.step(() -> {
                        expect(boss.clones().size() == TricksterTuning.FIELD_CLONES[1] - 1, "the others should stand ("
                                + boss.clones().size() + ")");
                        expect(boss.phase() == Trickster.Phase.FIELD, "the field should stand on (" + boss.phase() + ")");
                        hit(boss, player, 5.0F);    // found
                        expect(!boss.inField(), "hitting him should end the field (" + boss.phase() + ")");
                    }))
                    .thenWaitUntil(run.waitFor("the others to pop", 60, () -> boss.clones().isEmpty() && boss.level()
                            .getEntitiesOfClass(TricksterClone.class, boss.getBoundingBox().inflate(32.0D), c -> c.belongsTo(boss))
                            .isEmpty(), () -> boss.clones().size() + " clones"))
                    .thenExecute(run.step(() -> {
                        expect(poisonFloors(run, boss) == 1, "found, the others pop with no poison (" + poisonFloors(run, boss)
                                + " clouds)");
                        boss.discard();
                    }))
                    .thenExecute(run.finish());
        });
    }

    /**
     * Left alone in his Field of Scarecrows he heals, and once he's healed {@link TricksterTuning#FIELD_POISON_HEAL} the
     * clones explode into a poison floor by themselves and he fights on (the user, December 17, 2026).
     */
    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = FIELD, batch = "dross_trickster_fieldtimer", timeoutTicks = TIMEOUT)
    public static void theFieldExplodesOnItsTimer(GameTestHelper helper)
    {
        run(helper, TricksterFightGameTest::theFieldExplodesOnItsTimer, run -> {
            Trickster boss = boss(run, MIDDLE, YAW_SOUTH, false);
            ServerPlayer player = run.join("trickster_waiter", MIDDLE.offset(0, 0, 9), GameType.SURVIVAL, false);
            float[] before = new float[1];
            helper.startSequence()
                    .thenWaitUntil(run.waitFor("him to fight", OPENING_TICKS, () -> boss.phase() == Trickster.Phase.FIGHT
                            || boss.phase() == Trickster.Phase.MOVE, () -> "" + boss.phase()))
                    .thenExecute(run.step(() -> {
                        boss.setHealth(boss.getMaxHealth() * TricksterTuning.STAGE2_SHARE + 1.0F);
                        hit(boss, player, 10.0F);
                    }))
                    .thenWaitUntil(run.waitFor("the field", 300, () -> boss.phase() == Trickster.Phase.FIELD, () -> "" + boss.phase()))
                    .thenExecute(run.step(() -> before[0] = boss.getHealth()))
                    .thenWaitUntil(run.waitFor("the field to go bad", TricksterTuning.FIELD_POISON_AFTER_TICKS + 40,
                            () -> boss.phase() != Trickster.Phase.FIELD, () -> boss.phase() + ", health " + boss.getHealth()))
                    .thenExecute(run.step(() -> expect(boss.getHealth() >= before[0] + TricksterTuning.FIELD_POISON_HEAL - 1.0F,
                            "he should have healed about " + TricksterTuning.FIELD_POISON_HEAL + " (from " + before[0] + " to "
                                    + boss.getHealth() + ")")))
                    .thenWaitUntil(run.waitFor("the clones' poison floor", 60, () -> boss.clones().isEmpty()
                            && poisonFloors(run, boss) >= TricksterTuning.FIELD_CLONES[1],
                            () -> boss.clones().size() + " clones, " + poisonFloors(run, boss) + " clouds"))
                    .thenExecute(run.step(boss::discard))
                    .thenExecute(run.finish());
        });
    }

    /** The poison clouds round him (his clones' poison floors). */
    private static int poisonFloors(Run run, Trickster boss)
    {
        return run.level().getEntitiesOfClass(PoisonCloud.class, boss.getBoundingBox().inflate(TricksterTuning.FIELD_RING + 8.0D)).size();
    }

    // ------------------------------------------------------------------ his moves

    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = FIELD, batch = "dross_trickster_swipe", timeoutTicks = TIMEOUT)
    public static void swipesHitWithinReach(GameTestHelper helper)
    {
        run(helper, TricksterFightGameTest::swipesHitWithinReach, run -> {
            Trickster boss = boss(run, MIDDLE, YAW_SOUTH, false);
            ServerPlayer near = run.join("trickster_near", MIDDLE.offset(0, 0, 2), GameType.SURVIVAL, true);
            ServerPlayer far = run.join("trickster_far", MIDDLE.offset(-9, 0, -6), GameType.SURVIVAL, true);
            float[] before = {0.0F, 0.0F};
            helper.startSequence()
                    .thenWaitUntil(run.waitFor("him to fight", OPENING_TICKS, () -> boss.phase() == Trickster.Phase.FIGHT
                            || boss.phase() == Trickster.Phase.MOVE, () -> "" + boss.phase()))
                    .thenWaitUntil(run.waitFor("him to be free", 80, () -> boss.phase() == Trickster.Phase.FIGHT,
                            () -> boss.phase() + " " + boss.currentMove()))
                    .thenExecute(run.step(() -> {
                        boss.setTarget(near);
                        before[0] = near.getHealth();
                        before[1] = far.getHealth();
                        expect(boss.forceMove(TricksterMove.SWIPE), "he should start a swipe");
                    }))
                    .thenWaitUntil(run.waitFor("the swipe to end", 80, () -> boss.currentMove() != TricksterMove.SWIPE,
                            () -> "" + boss.currentMove()))
                    .thenExecute(run.step(() -> {
                        float lost = before[0] - near.getHealth();
                        // (at least the first rake as Easy scales it: the test world plays on Easy)
                        expect(lost >= TricksterTuning.SWIPE_DAMAGE_1 / 2.0F, "the player within reach should be raked, "
                                + "lost " + lost);
                        expect(far.getHealth() == before[1], "the player beyond his reach shouldn't be hit (lost "
                                + (before[1] - far.getHealth()) + ")");
                        boss.discard();
                    }))
                    .thenExecute(run.finish());
        });
    }

    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = FIELD, batch = "dross_trickster_crows", timeoutTicks = TIMEOUT)
    public static void crowsLaunchPeckAndReturn(GameTestHelper helper)
    {
        run(helper, TricksterFightGameTest::crowsLaunchPeckAndReturn, run -> {
            Trickster boss = boss(run, MIDDLE, YAW_SOUTH, false);
            ServerPlayer player = run.join("trickster_pecked", MIDDLE.offset(0, 0, 9), GameType.SURVIVAL, true);
            int[] sent = {0};
            int[] pecks = {0};
            helper.startSequence()
                    .thenWaitUntil(run.waitFor("him to fight", OPENING_TICKS, () -> boss.phase() == Trickster.Phase.FIGHT
                            || boss.phase() == Trickster.Phase.MOVE, () -> "" + boss.phase()))
                    .thenWaitUntil(run.waitFor("him to be free", 80, () -> boss.phase() == Trickster.Phase.FIGHT,
                            () -> boss.phase() + " " + boss.currentMove()))
                    .thenExecute(run.step(() -> {
                        boss.setTarget(player);
                        expect(boss.forceMove(TricksterMove.SEND_CROWS), "he should send his crows");
                        boss.setNoAi(true); // (nothing else from him: his animation and his crows go on)
                    }))
                    .thenWaitUntil(run.waitFor("the crows to leave", 60,
                            () -> boss.crowCount() == TricksterAnims.CROWS - TricksterTuning.CROWS_SENT[0],
                            () -> boss.crowCount() + " perched, " + boss.crowsOut().size() + " out"))
                    .thenExecute(run.step(() -> {
                        sent[0] = boss.crowsOut().size();
                        expect(sent[0] == TricksterTuning.CROWS_SENT[0], sent[0] + " crows out, not "
                                + TricksterTuning.CROWS_SENT[0]);
                        for (PlagueCrow crow : boss.crowsOut())
                        {
                            expect(crow.mode() == PlagueCrow.Mode.ATTACK, "a sent crow should attack, not " + crow.mode());
                        }
                    }))
                    .thenWaitUntil(run.waitFor("a peck", 400, () -> {
                        for (PlagueCrow crow : boss.crowsOut())
                        {
                            pecks[0] = Math.max(pecks[0], crow.pecks());
                        }
                        return pecks[0] > 0 && player.getHealth() < TOUGH;
                    }, () -> "most pecks " + pecks[0] + ", the player at " + player.getHealth()))
                    .thenWaitUntil(run.waitFor("the crows home on their perches", 900,
                            () -> boss.crowsOut().isEmpty() && boss.crowCount() == TricksterAnims.CROWS,
                            () -> boss.crowsOut().size() + " out, " + boss.crowCount() + " perched"))
                    .thenExecute(run.step(boss::discard))
                    .thenExecute(run.finish());
        });
    }

    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = FIELD, batch = "dross_trickster_gourd", timeoutTicks = TIMEOUT)
    public static void gourdCloudPoisons(GameTestHelper helper)
    {
        run(helper, TricksterFightGameTest::gourdCloudPoisons, run -> {
            Trickster boss = boss(run, MIDDLE, YAW_SOUTH, false);
            ServerPlayer player = run.join("trickster_gourded", MIDDLE.offset(6, 0, 0), GameType.SURVIVAL, true);
            ServerPlayer target = run.join("trickster_lobbed", MIDDLE.offset(0, 0, 11), GameType.SURVIVAL, true);
            boolean[] thrown = {false};
            helper.startSequence()
                    .thenWaitUntil(run.waitFor("him to fight", OPENING_TICKS, () -> boss.phase() == Trickster.Phase.FIGHT
                            || boss.phase() == Trickster.Phase.MOVE, () -> "" + boss.phase()))
                    .thenExecute(run.step(() -> boss.setNoAi(true))) // (nothing of his meanwhile)
                    .thenIdle(65) // (a player that's just joined can't be hurt for 60 ticks)
                    .thenExecute(run.step(() -> {
                        // (a hit just before, his or a neighbour's, leaves the player half-proof for a moment)
                        player.invulnerableTime = 0;
                        float before = player.getHealth();
                        RotGourd gourd = RotGourd.thrown(run.level(), boss, player.position().add(0.0D, 2.0D, 0.0D));
                        run.level().addFreshEntity(gourd);
                        gourd.burst(player.position());
                        // (at least half of it: the test world plays on Easy)
                        expect(before - player.getHealth() >= TricksterTuning.GOURD_DAMAGE / 2.0F, "its burst should hurt the "
                                + "player beside it (" + before + " -> " + player.getHealth() + ")");
                        List<PoisonCloud> clouds = run.level().getEntitiesOfClass(PoisonCloud.class,
                                player.getBoundingBox().inflate(2.0D));
                        expect(clouds.size() == 1, "its burst should leave one poison cloud, not " + clouds.size());
                        expect(Math.abs(clouds.get(0).getRadius() - TricksterTuning.GOURD_CLOUD_RADIUS) < 0.01F
                                && clouds.get(0).amplifier() == TricksterTuning.GOURD_CLOUD_AMPLIFIER,
                                "the cloud should be " + TricksterTuning.GOURD_CLOUD_RADIUS + " wide, Poison "
                                        + (TricksterTuning.GOURD_CLOUD_AMPLIFIER + 1));
                    }))
                    .thenWaitUntil(run.waitFor("the poison", 20, () -> {
                        MobEffectInstance poison = player.getEffect(MobEffects.POISON);
                        return poison != null && poison.getAmplifier() == TricksterTuning.GOURD_CLOUD_AMPLIFIER;
                    }, () -> "" + player.getEffect(MobEffects.POISON)))
                    .thenExecute(run.step(() -> {
                        expect(boss.getEffect(MobEffects.POISON) == null, "his own cloud never poisons him");
                        boss.addEffect(new MobEffectInstance(MobEffects.POISON, 100, 1));
                        expect(boss.getEffect(MobEffects.POISON) == null, "no poison ever takes hold of him");
                        boss.setNoAi(false);
                        boss.setTarget(target);
                        boss.readyNow(TricksterMove.LOB);
                    }))
                    .thenWaitUntil(run.waitFor("him to be free", 120, () -> boss.phase() == Trickster.Phase.FIGHT,
                            () -> boss.phase() + " " + boss.currentMove()))
                    .thenExecute(run.step(() -> {
                        boss.setTarget(target);
                        expect(boss.forceMove(TricksterMove.LOB), "he should lob");
                    }))
                    .thenWaitUntil(run.waitFor("a gourd in flight", 80, () -> {
                        thrown[0] |= !run.level().getEntitiesOfClass(RotGourd.class,
                                boss.getBoundingBox().inflate(24.0D)).isEmpty();
                        return thrown[0];
                    }, () -> "none (" + boss.currentMove() + ")"))
                    .thenExecute(run.step(boss::discard))
                    .thenExecute(run.finish());
        });
    }

    // ------------------------------------------------------------------ death

    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = FIELD, batch = "dross_trickster_death", timeoutTicks = TIMEOUT)
    public static void deathTakesHisClonesAndCrows(GameTestHelper helper)
    {
        run(helper, TricksterFightGameTest::deathTakesHisClonesAndCrows, run -> {
            Trickster boss = boss(run, MIDDLE, YAW_SOUTH, false);
            ServerPlayer player = run.join("trickster_slayer", MIDDLE.offset(0, 0, 9), GameType.SURVIVAL, false);
            helper.startSequence()
                    .thenWaitUntil(run.waitFor("him to fight", OPENING_TICKS, () -> boss.phase() == Trickster.Phase.FIGHT
                            || boss.phase() == Trickster.Phase.MOVE, () -> "" + boss.phase()))
                    .thenExecute(run.step(() -> {
                        boss.setHealth(boss.getMaxHealth() * TricksterTuning.STAGE2_SHARE + 1.0F);
                        hit(boss, player, 10.0F);
                    }))
                    .thenWaitUntil(run.waitFor("the field", 300, boss::inField, () -> "" + boss.phase()))
                    .thenExecute(run.step(() -> {
                        expect(!boss.clones().isEmpty() && !boss.crowsOut().isEmpty(), "the field should have clones and "
                                + "crows out");
                        boss.kill();
                        expect(boss.isDeadOrDying(), "he should be dead");
                    }))
                    .thenIdle(30)
                    .thenExecute(run.step(() -> {
                        AABB around = boss.getBoundingBox().inflate(64.0D);
                        expect(run.level().getEntitiesOfClass(TricksterClone.class, around, c -> c.belongsTo(boss)).isEmpty(),
                                "his clones should be gone");
                        expect(run.level().getEntitiesOfClass(PlagueCrow.class, around, c -> c.belongsTo(boss)).isEmpty(),
                                "his crows should have crumbled");
                        expect(!boss.isRemoved(), "his body should lie there");
                        boss.discard();
                    }))
                    .thenExecute(run.finish());
        });
    }

    // ------------------------------------------------------------------ round 2 (December 16, 2026)

    /** The test's wait for him to be free to start a move (the opening is over, no move running). */
    private static Runnable waitFree(Run run, Trickster boss)
    {
        return run.waitFor("him to be free", OPENING_TICKS, () -> boss.phase() == Trickster.Phase.FIGHT,
                () -> boss.phase() + " " + boss.currentMove());
    }

    /** One of his moves at a stand-in player {@code distance} blocks off, in {@code stage}. */
    private static void start(Run run, Trickster boss, ServerPlayer player, int stage, TricksterMove move)
    {
        boss.setStageForTests(stage);
        boss.setTarget(player);
        boss.readyNow(null);
        expect(boss.forceMove(move), "he should start " + move + " (" + boss.phase() + ")");
    }

    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = FIELD, batch = "dross_trickster_opening", timeoutTicks = TIMEOUT)
    public static void openingIsTheWhisperLaughAndHealthIs350(GameTestHelper helper)
    {
        run(helper, TricksterFightGameTest::openingIsTheWhisperLaughAndHealthIs350, run -> {
            Trickster boss = boss(run, MIDDLE, YAW_SOUTH, false);
            run.join("trickster_opening", MIDDLE.offset(0, 0, 9), GameType.SURVIVAL, false);
            boolean[] whisper = {false};
            helper.startSequence()
                    .thenExecute(run.step(() -> expect(Math.abs(boss.getMaxHealth() - 350.0F) < 0.01F
                            && TricksterTuning.HEALTH == 350.0F, "his health should be 350, not " + boss.getMaxHealth())))
                    .thenWaitUntil(run.waitFor("him to fight", OPENING_TICKS, () -> {
                        whisper[0] |= boss.phase() == Trickster.Phase.OPENING
                                && boss.animSync().is(TricksterAnims.LAUGH_WHISPER);
                        return boss.phase() == Trickster.Phase.FIGHT || boss.phase() == Trickster.Phase.MOVE;
                    }, () -> "" + boss.phase()))
                    .thenExecute(run.step(() -> expect(whisper[0], "the opening should play the whisper laugh")))
                    .thenExecute(run.step(boss::discard))
                    .thenExecute(run.finish());
        });
    }

    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = FIELD, batch = "dross_trickster_scythe", timeoutTicks = TIMEOUT)
    public static void scytheFliesOutAndBack(GameTestHelper helper)
    {
        run(helper, TricksterFightGameTest::scytheFliesOutAndBack, run -> {
            Trickster boss = boss(run, MIDDLE, YAW_SOUTH, false);
            ServerPlayer player = run.join("trickster_scythed", MIDDLE.offset(0, 0, 12), GameType.SURVIVAL, true);
            float[] health = {0.0F};
            boolean[] seen = {false, false};
            helper.startSequence()
                    .thenWaitUntil(waitFree(run, boss))
                    .thenExecute(run.step(() -> {
                        health[0] = player.getHealth();
                        start(run, boss, player, 1, TricksterMove.SCYTHE);
                    }))
                    .thenWaitUntil(run.waitFor("his scythe out", 120, () -> {
                        seen[0] |= !run.level().getEntitiesOfClass(TricksterScythe.class,
                                boss.getBoundingBox().inflate(40.0D)).isEmpty();
                        seen[1] |= boss.isScytheOut();
                        return seen[0] && seen[1];
                    }, () -> "scythe entity " + seen[0] + ", hidden on him " + seen[1]))
                    .thenWaitUntil(run.waitFor("his scythe home", 320, () -> !boss.isScytheOut()
                            && run.level().getEntitiesOfClass(TricksterScythe.class, boss.getBoundingBox().inflate(60.0D))
                            .isEmpty(), () -> "scythe out " + boss.isScytheOut() + ", " + boss.phase()))
                    .thenExecute(run.step(() -> {
                        expect(player.getHealth() < health[0], "the scythe should have cut the player standing where it went ("
                                + health[0] + " -> " + player.getHealth() + ")");
                        boss.discard();
                    }))
                    .thenExecute(run.finish());
        });
    }

    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = FIELD, batch = "dross_trickster_corn", timeoutTicks = TIMEOUT)
    public static void cornRisesStalksAndWithers(GameTestHelper helper)
    {
        run(helper, TricksterFightGameTest::cornRisesStalksAndWithers, run -> {
            Trickster boss = boss(run, MIDDLE, YAW_SOUTH, false);
            ServerPlayer player = run.join("trickster_corned", MIDDLE.offset(0, 0, 9), GameType.SURVIVAL, true);
            boolean[] stalked = {false};
            List<BlockPos> bottoms = new ArrayList<>();
            helper.startSequence()
                    .thenWaitUntil(waitFree(run, boss))
                    .thenExecute(run.step(() -> start(run, boss, player, 2, TricksterMove.CORN)))
                    .thenWaitUntil(run.waitFor("the corn", 200, () -> boss.cornColumns() > 0, () -> "" + boss.phase()))
                    .thenExecute(run.step(() -> {
                        bottoms.addAll(boss.cornBottoms());
                        expect(bottoms.size() >= 8, "the corn should stand in many columns, not " + bottoms.size());
                        int standing = 0;
                        for (BlockPos pos : bottoms)
                        {
                            standing += TricksterCorn.stands(run.level(), pos) ? 1 : 0;
                        }
                        expect(standing >= bottoms.size() / 2, "most of the corn should stand (" + standing + " of "
                                + bottoms.size() + ")");
                    }))
                    .thenWaitUntil(run.waitFor("him to stalk", 300, () -> {
                        stalked[0] |= boss.isStalking();
                        return stalked[0];
                    }, () -> "" + boss.phase()))
                    .thenWaitUntil(run.waitFor("the corn to wither away", 1200, () -> {
                        for (BlockPos pos : bottoms)
                        {
                            if (TricksterCorn.stands(run.level(), pos))
                            {
                                return false;
                            }
                        }
                        return true;
                    }, () -> "it still stands; " + boss.phase()))
                    .thenExecute(run.step(boss::discard))
                    .thenExecute(run.finish());
        });
    }

    /**
     * Stage 3's corn: two clones stalk with him, round his circle, none with a scythe (nor him while he circles); one hit
     * bursts into a poison cloud where it was; they burst up out of the corn with him and pop; two rounds (round 4, the
     * user, December 18, 2026).
     */
    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = FIELD, batch = "dross_trickster_stalkers", timeoutTicks = TIMEOUT)
    public static void stageThreeStalksWithClones(GameTestHelper helper)
    {
        run(helper, TricksterFightGameTest::stageThreeStalksWithClones, run -> {
            Trickster boss = boss(run, MIDDLE, YAW_SOUTH, false);
            ServerPlayer player = run.join("trickster_stalked", MIDDLE.offset(0, 0, 9), GameType.SURVIVAL, true);
            TricksterClone[] struck = new TricksterClone[1];
            Vec3[] spot = new Vec3[1];
            int[] bursts = {0};
            boolean[] was = {false};
            Runnable countBursts = () -> {
                boolean b = boss.stalkBursting();
                bursts[0] += b && !was[0] ? 1 : 0;
                was[0] = b;
            };
            helper.startSequence()
                    .thenWaitUntil(waitFree(run, boss))
                    .thenExecute(run.step(() -> start(run, boss, player, 3, TricksterMove.CORN)))
                    .thenWaitUntil(run.waitFor("him circling in the corn", 300, () -> boss.stalkSpot(0.0D) != null,
                            () -> "" + boss.phase()))
                    .thenWaitUntil(run.waitFor("his two stalking clones", 10,
                            () -> stalkers(boss).size() == TricksterTuning.STALK_CLONES[2],
                            () -> stalkers(boss).size() + " stalkers"))
                    .thenExecute(run.step(() -> {
                        expect(boss.isScytheStowed(), "circling in the corn he should have no scythe");
                        expect(boss.stalkLungesLeft() == 2, "a stalk is two rounds, not " + boss.stalkLungesLeft());
                        expect(Math.abs(boss.stalkSpeed() - TricksterTuning.STALK_SPEED) < 1.0E-6D,
                                "stage 3 stalks at its plain speed");
                        for (TricksterClone clone : stalkers(boss))
                        {
                            expect(clone.isScytheStowed() && clone.isEvil(), "a stalker has no scythe and is blood red");
                        }
                        struck[0] = stalkers(boss).get(0);
                        spot[0] = struck[0].position();
                        struck[0].invulnerableTime = 0;
                        expect(struck[0].hurt(player.damageSources().playerAttack(player), 1.0F), "a stalker should take the hit");
                        expect(struck[0].isPopping(), "a stalker hit should pop");
                        expect(boss.isStalking(), "he should stalk on");
                    }))
                    .thenWaitUntil(run.waitFor("its poison cloud", 60,
                            () -> struck[0].isRemoved() && cloudsNear(run, spot[0], 2.5D) >= 1,
                            () -> "removed " + struck[0].isRemoved() + ", " + cloudsNear(run, spot[0], 2.5D) + " clouds there"))
                    .thenWaitUntil(run.waitFor("him bursting out of the corn", TricksterTuning.STALK_TICKS_MAX + 60, () -> {
                        countBursts.run();
                        return boss.stalkBursting();
                    }, () -> "" + boss.phase()))
                    .thenExecute(run.step(() -> expect(!boss.isScytheStowed(), "bursting out his scythe should be back")))
                    .thenWaitUntil(run.waitFor("the other stalker to burst up and pop", 80, () -> {
                        countBursts.run();
                        return stalkers(boss).isEmpty();
                    }, () -> stalkers(boss).size() + " stalkers"))
                    .thenWaitUntil(run.waitFor("his stalk to end", 900, () -> {
                        countBursts.run();
                        return !boss.isStalking() && boss.stalkLungesLeft() == 0 && boss.phase() == Trickster.Phase.FIGHT;
                    }, () -> boss.phase() + ", " + boss.stalkLungesLeft() + " lunges left"))
                    .thenExecute(run.step(() -> {
                        expect(bursts[0] == 2, "two rounds: he should burst out twice, not " + bursts[0]);
                        expect(!boss.isScytheStowed(), "his scythe should be back");
                        boss.discard();
                    }))
                    .thenExecute(run.finish());
        });
    }

    /** Stage 2: his first corn at the plain stalking speed, every corn after it faster; no clones (round 4). */
    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = FIELD, batch = "dross_trickster_stalkfast", timeoutTicks = TIMEOUT)
    public static void stageTwoStalksFasterAfterItsFirstCorn(GameTestHelper helper)
    {
        run(helper, TricksterFightGameTest::stageTwoStalksFasterAfterItsFirstCorn, run -> {
            Trickster boss = boss(run, MIDDLE, YAW_SOUTH, false);
            ServerPlayer player = run.join("trickster_stalked2", MIDDLE.offset(0, 0, 9), GameType.SURVIVAL, true);
            helper.startSequence()
                    .thenWaitUntil(waitFree(run, boss))
                    .thenExecute(run.step(() -> start(run, boss, player, 2, TricksterMove.CORN)))
                    .thenWaitUntil(run.waitFor("him circling in the corn", 300, () -> boss.stalkSpot(0.0D) != null,
                            () -> "" + boss.phase()))
                    .thenIdle(5)
                    .thenExecute(run.step(() -> {
                        expect(Math.abs(boss.stalkSpeed() - TricksterTuning.STALK_SPEED) < 1.0E-6D,
                                "his first corn at the plain speed, not " + boss.stalkSpeed());
                        expect(stalkers(boss).isEmpty(), "no stalking clones in stage 2");
                    }))
                    .thenWaitUntil(run.waitFor("his first stalk to end", 900, () -> !boss.isStalking()
                            && boss.stalkLungesLeft() == 0 && boss.phase() == Trickster.Phase.FIGHT,
                            () -> boss.phase() + ", " + boss.stalkLungesLeft() + " lunges left"))
                    .thenExecute(run.step(() -> {
                        boss.setTarget(player);
                        boss.readyNow(null);
                        expect(boss.forceMove(TricksterMove.CORN), "he should raise his corn again (" + boss.phase() + ")");
                    }))
                    .thenWaitUntil(run.waitFor("him circling in his second corn", 300, () -> boss.stalkSpot(0.0D) != null,
                            () -> "" + boss.phase()))
                    .thenExecute(run.step(() -> {
                        expect(Math.abs(boss.stalkSpeed() - TricksterTuning.STALK_SPEED_FAST) < 1.0E-6D,
                                "his second corn faster, not " + boss.stalkSpeed());
                        boss.discard();
                    }))
                    .thenExecute(run.finish());
        });
    }

    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = FIELD, batch = "dross_trickster_fake", timeoutTicks = TIMEOUT)
    public static void fakeLaughSinksAndBurstsBehind(GameTestHelper helper)
    {
        run(helper, TricksterFightGameTest::fakeLaughSinksAndBurstsBehind, run -> {
            Trickster boss = boss(run, MIDDLE, YAW_SOUTH, false);
            ServerPlayer player = run.join("trickster_fooled", MIDDLE.offset(0, 0, 9), GameType.SURVIVAL, true);
            boolean[] burst = {false};
            helper.startSequence()
                    .thenWaitUntil(waitFree(run, boss))
                    .thenExecute(run.step(() -> start(run, boss, player, 2, TricksterMove.FAKE_LAUGH)))
                    .thenWaitUntil(run.waitFor("him to burst up", 300, () -> {
                        burst[0] |= boss.phase() == Trickster.Phase.BURST;
                        return burst[0];
                    }, () -> "" + boss.phase()))
                    .thenWaitUntil(run.waitFor("him to fight again", 200, () -> boss.phase() == Trickster.Phase.FIGHT
                            || boss.phase() == Trickster.Phase.MOVE, () -> "" + boss.phase()))
                    .thenExecute(run.step(() -> {
                        expect(boss.position().distanceTo(player.position()) < 12.0D, "he should be near his target after the "
                                + "burst, not " + boss.position().distanceTo(player.position()) + " away");
                        boss.discard();
                    }))
                    .thenExecute(run.finish());
        });
    }

    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = FIELD, batch = "dross_trickster_posts", timeoutTicks = TIMEOUT)
    public static void postsAlternateWithTheField(GameTestHelper helper)
    {
        run(helper, TricksterFightGameTest::postsAlternateWithTheField, run -> {
            Trickster boss = boss(run, MIDDLE, YAW_SOUTH, false);
            ServerPlayer player = run.join("trickster_posted", MIDDLE.offset(0, 0, 9), GameType.SURVIVAL, false);
            helper.startSequence()
                    .thenWaitUntil(waitFree(run, boss))
                    .thenExecute(run.step(() -> {
                        boss.setStageForTests(2);
                        boss.setTarget(player);
                        boss.startField(true);     // (a stage line: always the Field)
                    }))
                    .thenWaitUntil(run.waitFor("the Field", 300, () -> boss.phase() == Trickster.Phase.FIELD,
                            () -> "" + boss.phase()))
                    .thenExecute(run.step(() -> {
                        expect(!boss.inPosts() && boss.postDisplays() == 0 && !boss.isPosted(), "the Field has no posts");
                        boss.endField(false);
                    }))
                    .thenWaitUntil(run.waitFor("him to fight again", 200, () -> boss.phase() == Trickster.Phase.FIGHT,
                            () -> "" + boss.phase()))
                    .thenExecute(run.step(() -> {
                        boss.setTarget(player);
                        boss.startField(false);    // (on his own: the other one, the Posts)
                    }))
                    .thenWaitUntil(run.waitFor("the Posts", 300, boss::inPosts, () -> "" + boss.phase()))
                    .thenExecute(run.step(() -> {
                        expect(boss.isPosted(), "he should hang in his posted pose");
                        expect(TricksterTuning.POSTS_WOOD == boss.postDisplays() > 0,
                                "the wooden posts should stand only with POSTS_WOOD (" + boss.postDisplays() + " displays)");
                        expect(boss.clones().size() == TricksterTuning.POSTS_TOTAL[1] - 1, "stage 2's posts should have "
                                + (TricksterTuning.POSTS_TOTAL[1] - 1) + " clones, not " + boss.clones().size());
                        for (TricksterClone clone : boss.clones())
                        {
                            expect(clone.isPosted(), "every clone should hang in its posted pose");
                        }
                        boss.endField(false);
                    }))
                    .thenWaitUntil(run.waitFor("the posts to sink", 400, () -> TricksterPosts.standing() == 0
                            && boss.postDisplays() == 0, () -> TricksterPosts.standing() + " displays, " + boss.phase()))
                    .thenExecute(run.step(boss::discard))
                    .thenExecute(run.finish());
        });
    }

    /** His lob throws one bomb in stage 1, two in stage 2 ({@code lob2}), three in stage 3 (round 4, December 18, 2026). */
    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = FIELD, batch = "dross_trickster_bombs", timeoutTicks = TIMEOUT)
    public static void lobsOneTwoThreeBombsByStage(GameTestHelper helper)
    {
        run(helper, TricksterFightGameTest::lobsOneTwoThreeBombsByStage, run -> {
            Trickster boss = boss(run, MIDDLE, YAW_SOUTH, false);
            ServerPlayer player = run.join("trickster_bombed", MIDDLE.offset(0, 0, 12), GameType.SURVIVAL, true);
            int[] most = {0};
            var seq = helper.startSequence();
            for (int stage = 1; stage <= 3; stage++)
            {
                int n = stage;
                TricksterAnims.Anim lob = n == 1 ? TricksterAnims.LOB : n == 2 ? TricksterAnims.LOB2 : TricksterAnims.LOB3;
                seq = seq.thenWaitUntil(run.waitFor("him to be free", 900, () -> boss.phase() == Trickster.Phase.FIGHT,
                                () -> boss.phase() + " " + boss.currentMove()))
                        .thenExecute(run.step(() -> {
                            most[0] = 0;
                            start(run, boss, player, n, TricksterMove.LOB);
                            expect(boss.animSync().is(lob), "stage " + n + "'s lob should be " + lob.name());
                        }))
                        .thenWaitUntil(run.waitFor("stage " + n + "'s gourds to land", 200, () -> {
                            int now = run.level().getEntitiesOfClass(RotGourd.class, boss.getBoundingBox().inflate(30.0D)).size();
                            most[0] = Math.max(most[0], now);
                            return most[0] > 0 && now == 0;
                        }, () -> "at most " + most[0] + " in the air"))
                        .thenExecute(run.step(() -> expect(most[0] == n, "stage " + n + " should throw " + n
                                + " at once, not " + most[0])));
            }
            seq.thenExecute(run.step(boss::discard))
                    .thenExecute(run.finish());
        });
    }

    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = FIELD, batch = "dross_trickster_torrent", timeoutTicks = TIMEOUT)
    public static void torrentPoursAndHurts(GameTestHelper helper)
    {
        run(helper, TricksterFightGameTest::torrentPoursAndHurts, run -> {
            Trickster boss = boss(run, MIDDLE, YAW_SOUTH, false);
            ServerPlayer player = run.join("trickster_torrented", MIDDLE.offset(0, 0, 7), GameType.SURVIVAL, true);
            float[] health = {0.0F};
            int[] most = {0};
            helper.startSequence()
                    .thenWaitUntil(waitFree(run, boss))
                    .thenExecute(run.step(() -> {
                        health[0] = player.getHealth();
                        start(run, boss, player, 3, TricksterMove.TORRENT);
                    }))
                    .thenWaitUntil(run.waitFor("the crows to pour", 200, () -> {
                        most[0] = Math.max(most[0], boss.torrentCrows());
                        expect(boss.torrentCrows() <= TricksterTuning.TORRENT_MAX_CROWS, "never more than "
                                + TricksterTuning.TORRENT_MAX_CROWS + " out, not " + boss.torrentCrows());
                        return most[0] >= 10;
                    }, () -> "at most " + most[0] + " crows out"))
                    .thenWaitUntil(run.waitFor("him to finish", 300, () -> boss.phase() == Trickster.Phase.FIGHT,
                            () -> boss.phase() + " " + boss.currentMove()))
                    .thenExecute(run.step(() -> {
                        expect(player.getHealth() < health[0], "the torrent should have hurt the player in its cone ("
                                + health[0] + " -> " + player.getHealth() + ")");
                        boss.discard();
                    }))
                    .thenExecute(run.finish());
        });
    }

    /**
     * The crow line (stages 2-3; round 3, the user, December 17, 2026: "a line of crows that knock you back and go back
     * to him"): a stream of crows out of his sleeve along one line, hurting what's on it and pushing it away from him,
     * then flying back into his coat. A cow stands in for a player (a test player never moves on the server, so its
     * push can't be measured): tough, and too slow to walk off by itself.
     */
    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = FIELD, batch = "dross_trickster_crowline", timeoutTicks = TIMEOUT)
    public static void crowLineHitsPushesAndComesHome(GameTestHelper helper)
    {
        crowLine(helper, TricksterFightGameTest::crowLineHitsPushesAndComesHome, 12);
    }

    /** The crow line close in (6 blocks, its nearest: from his cuff 4 blocks up, the line comes down steeply): it still
     *  meets the cow (a line tilted up to stay out of the ground beyond flew over a cow or a crouching player this
     *  close). */
    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = FIELD, batch = "dross_trickster_crowline_close", timeoutTicks = TIMEOUT)
    public static void crowLineHitsCloseIn(GameTestHelper helper)
    {
        crowLine(helper, TricksterFightGameTest::crowLineHitsCloseIn, 6);
    }

    private static void crowLine(GameTestHelper helper, Consumer<GameTestHelper> self, int distance)
    {
        run(helper, self, run -> {
            Trickster boss = boss(run, MIDDLE, YAW_SOUTH, false);
            // (no player near: he'd turn from the cow to the nearest player in his fight)
            net.minecraft.world.entity.animal.Cow cow = net.minecraft.world.entity.EntityType.COW.create(run.level());
            expect(cow != null, "couldn't make the cow");
            Vec3 cowAt = run.at(MIDDLE.offset(0, 0, distance));
            cow.moveTo(cowAt.x, cowAt.y, cowAt.z, 180.0F, 0.0F);
            cow.getAttribute(Attributes.MAX_HEALTH).setBaseValue(200.0D);
            cow.setHealth(200.0F);
            cow.getAttribute(Attributes.MOVEMENT_SPEED).setBaseValue(0.0D);
            cow.setPersistenceRequired();
            run.level().addFreshEntity(run.made(cow));
            float[] health = {0.0F};
            Vec3[] from = {null};
            Vec3[] away = {null};
            double[] pushed = {0.0D};
            int[] most = {0};
            int[] gone = {0};
            int[] home = {0};
            // (the line's height over the cow's first spot: each crow's middle where it crosses it on its way out, off
            // the cow's middle there; measured on the line, as the crows' pushes lift the cow up into the later ones)
            double[] off = {0.0D};
            int[] crossed = {0};
            java.util.Map<java.util.UUID, Vec3> last = new java.util.HashMap<>();
            Runnable watch = () -> {
                java.util.Map<java.util.UUID, Vec3> now = new java.util.HashMap<>();
                for (PlagueCrow crow : run.level().getEntitiesOfClass(PlagueCrow.class, boss.getBoundingBox().inflate(48.0D),
                        c -> c.mode() == PlagueCrow.Mode.LINE && c.isAlive()))
                {
                    now.put(crow.getUUID(), crow.position());
                    Vec3 was = last.get(crow.getUUID());
                    if (was != null && away[0] != null)
                    {
                        double a0 = was.subtract(from[0]).dot(away[0]);
                        double a1 = crow.position().subtract(from[0]).dot(away[0]);
                        if (a0 < 0.0D && a1 >= 0.0D)
                        {
                            double y = was.y + (crow.getY() - was.y) * (-a0) / (a1 - a0);
                            off[0] += Math.abs(y + crow.getBbHeight() * 0.5D - (from[0].y + cow.getBbHeight() * 0.5D));
                            crossed[0]++;
                        }
                    }
                }
                for (java.util.Map.Entry<java.util.UUID, Vec3> e : last.entrySet())
                {
                    if (!now.containsKey(e.getKey()))
                    {
                        gone[0]++;
                        Vec3 coat = boss.position().add(0.0D, TricksterTuning.CROW_LINE_HOME_UP, 0.0D);
                        home[0] += e.getValue().distanceTo(coat) <= TricksterTuning.CROW_LINE_HOME_REACH
                                + TricksterTuning.CROW_LINE_BACK_SPEED + 0.5D ? 1 : 0;
                    }
                }
                last.clear();
                last.putAll(now);
                most[0] = Math.max(most[0], now.size());
                if (away[0] != null)
                {
                    pushed[0] = Math.max(pushed[0], cow.position().subtract(from[0]).dot(away[0]));
                }
            };
            helper.startSequence()
                    .thenWaitUntil(waitFree(run, boss))
                    .thenExecute(run.step(() -> {
                        health[0] = cow.getHealth();
                        from[0] = cow.position();
                        Vec3 d = cow.position().subtract(boss.position());
                        away[0] = new Vec3(d.x, 0.0D, d.z).normalize();
                        boss.setStageForTests(2);
                        boss.setTarget(cow);
                        boss.readyNow(null);
                        expect(boss.forceMove(TricksterMove.CROW_LINE), "he should start the crow line (" + boss.phase() + ")");
                    }))
                    .thenWaitUntil(run.waitFor("the line to leave his sleeve and hit", 160, () -> {
                        watch.run();
                        return most[0] >= 5 && cow.getHealth() < health[0];
                    }, () -> "at most " + most[0] + " line crows out, the cow at " + cow.getHealth() + " / " + health[0]))
                    .thenWaitUntil(run.waitFor("every crow of the line to be gone", TricksterTuning.CROW_LINE_MAX_TICKS + 60,
                            () -> {
                                watch.run();
                                // (the line over, not him idle: the move ends with its animation, crows still flying
                                // home, and a dash can go straight into a swipe without a moment's pause between)
                                return last.isEmpty() && boss.currentMove() != TricksterMove.CROW_LINE;
                            }, () -> last.size() + " still out, he's " + boss.phase() + " " + boss.currentMove()))
                    .thenExecute(run.step(() -> {
                        expect(most[0] <= 16, "one crow a tick from launch to stop: no more than 16 out, not " + most[0]);
                        expect(crossed[0] >= 3, "the line's crows should cross the cow's spot on their way out ("
                                + crossed[0] + " did)");
                        double mean = off[0] / Math.max(1, crossed[0]);
                        expect(mean <= 0.4D, "the line should fly through the cow's middle, not over or under it: its "
                                + "crows crossed the cow's spot " + String.format(java.util.Locale.ROOT, "%.2f", mean)
                                + " blocks off its middle on average");
                        expect(pushed[0] >= 1.0D, "the line should push the cow away from him at least a block, not "
                                + String.format(java.util.Locale.ROOT, "%.2f", pushed[0]));
                        expect(home[0] * 10 >= gone[0] * 8, "most of the line's crows should fly back into his coat: "
                                + home[0] + " of " + gone[0] + " did");
                        cow.discard();
                        boss.discard();
                    }))
                    .thenExecute(run.finish());
        });
    }

    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = FIELD, batch = "dross_trickster_lastlaugh_found", timeoutTicks = TIMEOUT)
    public static void lastLaughFoundPopsTheCopies(GameTestHelper helper)
    {
        run(helper, TricksterFightGameTest::lastLaughFoundPopsTheCopies, run -> {
            Trickster boss = boss(run, MIDDLE, YAW_SOUTH, false);
            ServerPlayer player = run.join("trickster_finder", MIDDLE.offset(0, 0, 9), GameType.SURVIVAL, false);
            float line = boss.getMaxHealth() * TricksterTuning.LAST_LAUGH_SHARE;
            helper.startSequence()
                    .thenWaitUntil(waitFree(run, boss))
                    .thenExecute(run.step(() -> {
                        boss.setStageForTests(3);
                        boss.setTarget(player);
                        boss.setHealth(line + 2.0F);
                        hit(boss, player, 15.0F);
                        expect(Math.abs(boss.getHealth() - line) < 0.01F, "the health should stop at " + line + ", not "
                                + boss.getHealth());
                        expect(boss.phase() == Trickster.Phase.LAUGH && boss.animSync().is(TricksterAnims.LAUGH_MANIC),
                                "he should laugh the manic laugh, not " + boss.phase());
                    }))
                    .thenWaitUntil(run.waitFor("the seven copies", 200, () -> boss.clones().size()
                            == TricksterTuning.LAST_LAUGH_COPIES, () -> boss.clones().size() + " copies, " + boss.phase()))
                    .thenWaitUntil(run.waitFor("the hunt for him", 200, boss::lastLaughActive, () -> "" + boss.phase()))
                    .thenExecute(run.step(() -> {
                        hit(boss, player, 5.0F);
                        expect(!boss.lastLaughActive(), "being hit should end the Last Laugh");
                        expect(boss.getHealth() <= line, "he should not heal when found (" + boss.getHealth() + ")");
                    }))
                    .thenIdle(30)
                    .thenExecute(run.step(() -> {
                        expect(boss.clones().isEmpty(), "every copy should pop when he is found");
                        boss.discard();
                    }))
                    .thenExecute(run.finish());
        });
    }

    @GameTest(templateNamespace = TricksterFightGameTest.NAMESPACE, template = FIELD, batch = "dross_trickster_lastlaugh_lost", timeoutTicks = TIMEOUT)
    public static void lastLaughUnfoundHealsFifty(GameTestHelper helper)
    {
        run(helper, TricksterFightGameTest::lastLaughUnfoundHealsFifty, run -> {
            Trickster boss = boss(run, MIDDLE, YAW_SOUTH, false);
            ServerPlayer player = run.join("trickster_loser", MIDDLE.offset(0, 0, 9), GameType.SURVIVAL, false);
            float line = boss.getMaxHealth() * TricksterTuning.LAST_LAUGH_SHARE;
            helper.startSequence()
                    .thenWaitUntil(waitFree(run, boss))
                    .thenExecute(run.step(() -> {
                        boss.setStageForTests(3);
                        boss.setTarget(player);
                        boss.setHealth(line + 2.0F);
                        hit(boss, player, 15.0F);
                    }))
                    .thenWaitUntil(run.waitFor("the hunt for him", 300, boss::lastLaughActive, () -> "" + boss.phase()))
                    .thenWaitUntil(run.waitFor("the copies to burst", 400, () -> !boss.lastLaughActive(),
                            () -> boss.clones().size() + " copies, " + boss.phase()))
                    .thenExecute(run.step(() -> {
                        expect(boss.getHealth() >= line + TricksterTuning.LAST_LAUGH_HEAL - 1.0F,
                                "he should heal " + TricksterTuning.LAST_LAUGH_HEAL + " when unfound, not to "
                                        + boss.getHealth());
                        expect(boss.lastLaughDone(), "the Last Laugh happens once");
                        boss.discard();
                    }))
                    .thenExecute(run.finish());
        });
    }
}
