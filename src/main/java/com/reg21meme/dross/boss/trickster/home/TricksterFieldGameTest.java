package com.reg21meme.dross.boss.trickster.home;

import com.mojang.authlib.GameProfile;
import com.mojang.logging.LogUtils;
import com.reg21meme.dross.Dross;
import com.reg21meme.dross.boss.BossGrounds;
import com.reg21meme.dross.boss.trickster.Trickster;
import com.reg21meme.dross.dimension.DrossBiomes;
import com.reg21meme.dross.dimension.ModDimensions;
import com.reg21meme.dross.dimension.sites.BossSites;
import com.reg21meme.dross.dimension.sites.Group;
import com.reg21meme.dross.dimension.sites.Site;
import com.reg21meme.dross.portal.DrossHub;
import com.reg21meme.dross.world.PortalSiteGameTest;
import io.netty.channel.embedded.EmbeddedChannel;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.function.BooleanSupplier;
import java.util.function.Supplier;
import javax.annotation.Nullable;
import net.minecraft.Util;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestAssertException;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.Connection;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.level.TicketType;
import net.minecraft.util.Mth;
import net.minecraft.world.Difficulty;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate.StructureBlockInfo;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructurePlaceSettings;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.minecraft.core.registries.BuiltInRegistries;
import org.slf4j.Logger;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

/**
 * Headless tests (GameTests) for the Lord of the Flock's Rotting Field ({@link TricksterFieldFinder},
 * {@link TricksterFieldPiece}, {@link TricksterFieldKeeper}, {@link TricksterHome}). Run with
 * {@code .\gradlew.bat runGameTestServer --console=plain}; they wait in real time (the land is made first). The mod's
 * {@code dross:blight_corn} is another area's block and may not exist in the tree under test: the template then holds air
 * where it goes (nothing here checks the corn).
 * <ul>
 *   <li>{@link #fieldsArePlanned}: Blightwood's first groups each get one field in the second boss's slot (1), never in the Rat
 *       King's patch, inside its patch, with a ground level and a way in; planned again from nothing, the same.</li>
 *   <li>{@link #fieldIsBuiltAndHomeOfHim}: the nearest field generated with its land: its structure, then (a player near) its tidy-up
 *       and at least 97% of its template in place, its post standing (upright and crossbar); he comes, dormant on his post, facing
 *       the way in, once (not twice); removed without dying he comes again; killed, the field is beaten for good and he never
 *       comes back; its blocks are protected for a survival player (never for a creative one, never far from it); the
 *       victors of his death are the players near, not one far off.</li>
 * </ul>
 */
@GameTestHolder(Dross.MODID)
@PrefixGameTestTemplate(false)
public final class TricksterFieldGameTest
{
    private static final Logger LOGGER = LogUtils.getLogger();
    private static final String BATCH = "dross_trickster_field";
    private static final TicketType<ChunkPos> TICKET = TicketType.create("dross_trickster_field_test", Comparator.comparingLong(ChunkPos::toLong));
    private static final long WAIT_MILLIS = 360_000L;
    private static final int TIMEOUT_TICKS = 4_000_000;
    /** How many Blightwood groups the planning test looks at, and how many of them may lack a field (none fits, even in its smallest form). */
    private static final int GROUPS = 6;
    private static final int MAX_WITHOUT = 1;
    /** At least this share of the template's blocks (not air) must be in place. */
    private static final double TEMPLATE_MIN_MATCH = 0.97D;

    private TricksterFieldGameTest() {}

    // ---------------------------------------------------------------------------------------------
    // The plan
    // ---------------------------------------------------------------------------------------------

    @GameTest(templateNamespace = Dross.MODID, template = PortalSiteGameTest.EMPTY, batch = BATCH, timeoutTicks = TIMEOUT_TICKS)
    public static void fieldsArePlanned(GameTestHelper helper)
    {
        ServerLevel dross = dross(helper);
        Steps steps = new Steps(helper);
        CompletableFuture<List<String>> work = CompletableFuture.supplyAsync(() -> plan(dross), Util.backgroundExecutor());
        steps.watch();
        helper.startSequence()
                .thenWaitUntil(() -> steps.waitFor("the plan", work::isDone, () -> "working it out"))
                .thenExecute(() -> steps.guard(() -> {
                    List<String> problems = work.join();
                    if (!problems.isEmpty())
                    {
                        throw new GameTestAssertException("the Rotting Fields' plan isn't right: " + String.join("; ", problems.subList(0, Math.min(8, problems.size()))));
                    }
                }))
                .thenSucceed();
    }

    private static List<String> plan(ServerLevel dross)
    {
        List<String> problems = new ArrayList<>();
        BossSites own = BossSites.forLevel(dross);
        BossSites fresh = BossSites.forSeed(dross, dross.getSeed());
        List<Group> groups = own.groups(DrossBiomes.BLIGHTWOOD, GROUPS);
        int without = 0;
        for (Group group : groups)
        {
            if (group.secondSite().isEmpty())
            {
                without++;
                continue;
            }
            Site site = group.secondSite().get();
            Optional<TricksterFieldSite> field = TricksterFields.of(site);
            if (field.isEmpty())
            {
                problems.add("group " + (group.index() + 1) + "'s second boss site is not a field: " + site.use());
                continue;
            }
            if (group.slotOf(site.patch()) != 1)
            {
                problems.add("group " + (group.index() + 1) + "'s field is in slot " + group.slotOf(site.patch()) + " (1 expected)");
            }
            if (group.bossSite().isPresent() && group.bossSite().get().patch().id() == site.patch().id())
            {
                problems.add("group " + (group.index() + 1) + "'s field is in the Rat King's patch");
            }
            if (!site.patch().contains(site.pos().getX(), site.pos().getZ()) || !own.terrain().isBiome(DrossBiomes.BLIGHTWOOD, site.pos().getX(), site.pos().getZ()))
            {
                problems.add("group " + (group.index() + 1) + "'s field at " + site.pos().toShortString() + " isn't inside its Blightwood patch");
            }
            TricksterFieldSite f = field.get();
            if (f.x() != site.pos().getX() || f.z() != site.pos().getZ() || f.groundY() < dross.getMinBuildHeight() + 10 || f.front() == null)
            {
                problems.add("group " + (group.index() + 1) + "'s field " + f.describe() + " doesn't match its site " + site.pos().toShortString());
            }
            if (own.siteAtChunk(BossSites.TRICKSTER_FIELD, f.startChunk()).isEmpty())
            {
                problems.add("the field at " + f.describe() + " isn't found by its own start chunk");
            }
            // planned again from nothing: the same
            Optional<Group> again = fresh.group(DrossBiomes.BLIGHTWOOD, group.index());
            Optional<TricksterFieldSite> twin = again.flatMap(Group::secondSite).flatMap(TricksterFields::of);
            if (twin.isEmpty() || !twin.get().equals(f))
            {
                problems.add("planned again, group " + (group.index() + 1) + "'s field differs: " + f + " / " + twin);
            }
            LOGGER.info("[field test] group {}: a Rotting Field {} (patch {}{})", group.index() + 1, f.describe(), site.patch().number(),
                    site.relaxed() ? ", smallest form" : "");
        }
        if (without > MAX_WITHOUT)
        {
            problems.add(without + " of " + groups.size() + " groups have no field");
        }
        if (groups.size() < GROUPS)
        {
            problems.add("only " + groups.size() + " Blightwood groups were planned");
        }
        return problems;
    }

    // ---------------------------------------------------------------------------------------------
    // Built with the land, and him at home
    // ---------------------------------------------------------------------------------------------

    @GameTest(templateNamespace = Dross.MODID, template = PortalSiteGameTest.EMPTY, batch = BATCH, timeoutTicks = TIMEOUT_TICKS)
    public static void fieldIsBuiltAndHomeOfHim(GameTestHelper helper)
    {
        MinecraftServer server = helper.getLevel().getServer();
        ServerLevel dross = dross(helper);
        Steps steps = new Steps(helper);
        Run run = new Run(dross);
        CompletableFuture<Optional<TricksterFieldSite>> found = CompletableFuture.supplyAsync(() -> TricksterFields.nearest(dross, DrossHub.CENTER),
                Util.backgroundExecutor());
        steps.watch();
        steps.onFail(run::release);
        helper.startSequence()
                .thenWaitUntil(() -> steps.waitFor("a field to test", found::isDone, () -> "searching"))
                .thenExecute(() -> steps.guard(() -> {
                    run.site = found.join().orElseThrow(() -> new GameTestAssertException("no Rotting Field in this world"));
                    LOGGER.info("[field test] testing the Rotting Field {}", run.site.describe());
                    TricksterFields.clearForTests(dross, run.site);
                    run.hold();
                }))
                .thenWaitUntil(() -> steps.waitFor("its land", run::loaded, run::loadState))
                .thenExecute(() -> steps.guard(() -> {
                    if (!TricksterFieldKeeper.built(dross, run.site))
                    {
                        throw new GameTestAssertException("there's no dross:trickster_field structure at " + run.site.ground().toShortString());
                    }
                    run.player = join(dross, run.site.doorstep(), "field-test-player");
                    run.player.setGameMode(GameType.CREATIVE);
                    run.far = join(dross, run.site.ground().relative(run.site.front().getOpposite(), 120).above(), "field-test-far");
                    run.far.setGameMode(GameType.CREATIVE);
                }))
                .thenWaitUntil(() -> steps.waitFor("its tidy-up", () -> {
                    TricksterFieldKeeper.check(server, dross);
                    return TricksterFieldData.get(server).tidied(run.site.id());
                }, () -> "felling"))
                .thenExecute(() -> steps.guard(() -> {
                    checkTemplate(run);
                    checkPost(run);
                }))
                .thenWaitUntil(() -> steps.waitFor("him on his post (a player near)", () -> {
                    TricksterFieldKeeper.check(server, dross);
                    return TricksterFields.boss(dross, run.site) != null;
                }, () -> "no boss yet (" + state(server, run.site) + ")"))
                .thenExecute(() -> steps.guard(() -> {
                    Trickster boss = TricksterFields.boss(dross, run.site);
                    run.first = boss.getUUID();
                    checkOnHisPost(run, boss);
                    for (int i = 0; i < 6; i++)
                    {
                        TricksterFieldKeeper.check(server, dross);
                    }
                    expectBosses(run, 1, "a player near, looked at again");
                    if (TricksterFields.isBeaten(server, run.site))
                    {
                        throw new GameTestAssertException("the field is beaten before anyone beat him");
                    }
                    checkProtected(run);
                    checkVictors(run, boss);
                    // removed without dying (Peaceful's way): the next look brings a new one
                    boss.discard();
                }))
                .thenWaitUntil(() -> steps.waitFor("a new one after he was removed", () -> {
                    TricksterFieldKeeper.check(server, dross);
                    Trickster boss = TricksterFields.boss(dross, run.site);
                    return boss != null && !boss.getUUID().equals(run.first);
                }, () -> "none yet (" + state(server, run.site) + ")"))
                .thenExecute(() -> steps.guard(() -> {
                    Trickster boss = TricksterFields.boss(dross, run.site);
                    checkOnHisPost(run, boss);
                    expectBosses(run, 1, "removed and replaced");
                    if (TricksterFields.isBeaten(server, run.site))
                    {
                        throw new GameTestAssertException("removing him without killing him made the field beaten");
                    }
                    boss.kill();
                    if (boss.isAlive())
                    {
                        throw new GameTestAssertException("/kill didn't kill him");
                    }
                }))
                .thenIdle(5)
                .thenExecute(() -> steps.guard(() -> {
                    if (!TricksterFields.isBeaten(server, run.site))
                    {
                        throw new GameTestAssertException("he was killed, but the field isn't beaten");
                    }
                    dross.getEntitiesOfClass(Trickster.class, TricksterFields.box(run.site).inflate(TricksterFieldTuning.HOME_MARGIN), t -> !t.isShowcase())
                            .forEach(t -> t.discard());
                }))
                .thenIdle(5)
                .thenExecute(() -> steps.guard(() -> {
                    for (int i = 0; i < 10; i++)
                    {
                        TricksterFieldKeeper.check(server, dross);
                    }
                    expectBosses(run, 0, "after he was beaten, a player near");
                    TricksterFields.clearForTests(dross, run.site);
                    run.release();
                }))
                .thenSucceed();
    }

    private static String state(MinecraftServer server, TricksterFieldSite site)
    {
        TricksterFieldData data = TricksterFieldData.get(server);
        return "tidied " + data.tidied(site.id()) + ", beaten " + data.beaten(site.id()) + ", boss " + data.boss(site.id());
    }

    private static void expectBosses(Run run, int count, String when)
    {
        List<Trickster> bosses = run.level.getEntitiesOfClass(Trickster.class, TricksterFields.box(run.site).inflate(TricksterFieldTuning.HOME_MARGIN),
                t -> !t.isShowcase() && t.isAlive());
        if (bosses.size() != count)
        {
            throw new GameTestAssertException(when + ": " + count + " Lords of the Flock should be about, but " + bosses.size() + " are");
        }
    }

    /** He hangs dormant on his post: at its spot, facing the way in, his field in his own saved data. */
    private static void checkOnHisPost(Run run, Trickster boss)
    {
        if (boss.phase() != Trickster.Phase.DORMANT)
        {
            throw new GameTestAssertException("he should hang dormant on his post, but he's " + boss.phase());
        }
        if (!TricksterHome.atHome(boss) || TricksterHome.fieldOf(boss).orElse(-1L) != run.site.id())
        {
            throw new GameTestAssertException("he doesn't know his field (" + TricksterHome.fieldOf(boss) + ")");
        }
        Vec3 post = run.site.postFeet();
        double sideways = Math.hypot(boss.getX() - post.x, boss.getZ() - post.z);
        if (sideways > 1.5D || Math.abs(boss.getY() - (post.y + com.reg21meme.dross.boss.trickster.TricksterTuning.HOVER)) > 2.0D)
        {
            throw new GameTestAssertException("he's at " + boss.position() + ", not on his post at " + post);
        }
        float yaw = run.site.postYaw();
        if (Math.abs(Mth.wrapDegrees(boss.getYRot() - yaw)) > 1.0F && Math.abs(Mth.wrapDegrees(boss.yBodyRot - yaw)) > 1.0F)
        {
            throw new GameTestAssertException("he faces " + boss.getYRot() + " / " + boss.yBodyRot + ", not out of the way in (" + yaw + ")");
        }
        LOGGER.info("[field test] he hangs dormant on his post at {}, facing {}", post, yaw);
    }

    /** After the tidy-up (its template placed again): its blocks in place. */
    private static void checkTemplate(Run run)
    {
        Map<String, Integer> wrong = new HashMap<>();
        double match = templateMatch(run.level, run.site, wrong);
        String worst = wrong.entrySet().stream().sorted(Map.Entry.<String, Integer>comparingByValue().reversed()).limit(6)
                .map(e -> e.getKey() + " " + e.getValue()).collect(java.util.stream.Collectors.joining(", "));
        LOGGER.info("[field test] {}: {}% of its template in place after its tidy-up (the rest: {})", run.site.describe(),
                Math.round(match * 1000) / 10.0D, worst);
        if (match < TEMPLATE_MIN_MATCH)
        {
            throw new GameTestAssertException("only " + Math.round(match * 100) + "% of its template's blocks are in place (" + worst + ")");
        }
    }

    /** His post stands: the upright of stripped dark oak logs, the crossbar of dark oak fences. */
    private static void checkPost(Run run)
    {
        BlockPos base = run.site.ground();
        for (int y = 1; y <= TricksterFieldDesigns.POST_TOP_Y; y++)
        {
            BlockState state = run.level.getBlockState(base.above(y));
            if (!state.is(Blocks.STRIPPED_DARK_OAK_LOG))
            {
                throw new GameTestAssertException("his post's upright is " + BuiltInRegistries.BLOCK.getKey(state.getBlock()) + " at " + base.above(y).toShortString()
                        + ", not a stripped dark oak log");
            }
        }
        // the crossbar runs across the way in (the template's x), in the row in front of the upright: its fences at the
        // crossbar's height, its middle and CROSSBAR_HALF each side
        BlockPos bar = base.above(TricksterFieldDesigns.POST_CROSSBAR_Y).relative(run.site.front(), TricksterFieldDesigns.CROSSBAR_DZ);
        net.minecraft.core.Direction across = run.site.front().getClockWise();
        for (int d = 0; d <= TricksterFieldDesigns.CROSSBAR_HALF; d++)
        {
            for (int sign : new int[] {-1, 1})
            {
                BlockPos at = bar.relative(across, sign * d);
                if (!run.level.getBlockState(at).is(Blocks.DARK_OAK_FENCE))
                {
                    throw new GameTestAssertException("his post's crossbar has " + BuiltInRegistries.BLOCK.getKey(run.level.getBlockState(at).getBlock())
                            + " at " + at.toShortString() + ", not a dark oak fence");
                }
            }
        }
        // his spot is clear: the cells his body hangs in
        Vec3 feet = run.site.postFeet();
        for (int dy = 1; dy <= TricksterFieldDesigns.POST_CROSSBAR_Y - 1; dy++)
        {
            BlockPos at = BlockPos.containing(feet.x, feet.y + dy, feet.z);
            if (!run.level.getBlockState(at).getCollisionShape(run.level, at).isEmpty())
            {
                throw new GameTestAssertException("his spot isn't clear at " + at.toShortString() + ": " + run.level.getBlockState(at));
            }
        }
    }

    /** The field's blocks are protected for a survival player, never for a creative one, and only in the field. */
    private static void checkProtected(Run run)
    {
        BlockPos inside = run.site.ground().above(2);
        // Far from the field, and in no other boss's home: a rat cave under Blightwood can be there (December 22, 2026:
        // the spot 300, 300 off a field was in one), and its own protection isn't the field's.
        BlockPos outside = null;
        for (int[] off : new int[][] {{300, 300}, {-300, 300}, {300, -300}, {-300, -300}, {400, 0}, {-400, 0}, {0, 400}, {0, -400}})
        {
            BlockPos at = run.site.ground().offset(off[0], 0, off[1]);
            if (BossGrounds.protectorAt(run.level, at) == null && !BossGrounds.isHub(run.level, at))
            {
                outside = at;
                break;
            }
            LOGGER.info("[field test] {} is another boss's home ({}): not the spot to try", at.toShortString(), BossGrounds.protectorAt(run.level, at));
        }
        if (outside == null)
        {
            throw new GameTestAssertException("every spot 300 to 400 blocks from the field is another boss's home");
        }
        run.player.setGameMode(GameType.SURVIVAL);
        try
        {
            if (!BossGrounds.blocked(run.player, inside))
            {
                throw new GameTestAssertException("a survival player may break the field's blocks");
            }
            if (BossGrounds.blocked(run.player, outside))
            {
                throw new GameTestAssertException("a survival player may not break a block at " + outside.toShortString() + ", 300 to 400 blocks from the field");
            }
            if (BossGrounds.shapesFor(run.player, inside.getX(), inside.getZ(), 32.0D).isEmpty())
            {
                throw new GameTestAssertException("the field's protected shapes aren't sent to a survival player standing in it");
            }
        }
        finally
        {
            run.player.setGameMode(GameType.CREATIVE);
        }
        if (BossGrounds.blocked(run.player, inside))
        {
            throw new GameTestAssertException("a creative player may not break the field's blocks");
        }
    }

    /** The victors of his death are the players within 48 blocks of him, not one 120 blocks off. */
    private static void checkVictors(Run run, Trickster boss)
    {
        DamageSource source = boss.damageSources().generic();
        List<ServerPlayer> victors = new ArrayList<>();
        TricksterHome.victors(boss, run.level, source).forEach(victors::add);
        if (!victors.contains(run.player) && run.player.distanceToSqr(boss) <= TricksterHome.VICTOR_RANGE * TricksterHome.VICTOR_RANGE)
        {
            throw new GameTestAssertException("a player " + (int) run.player.distanceTo(boss) + " blocks from him isn't among his victors");
        }
        if (victors.contains(run.far))
        {
            throw new GameTestAssertException("a player " + (int) run.far.distanceTo(boss) + " blocks from him is among his victors");
        }
    }

    /** The share of the template's blocks (not air) that are where it puts them (farmland that dried to dirt counts). */
    private static double templateMatch(ServerLevel level, TricksterFieldSite site, Map<String, Integer> wrong)
    {
        var template = level.getStructureManager().get(TricksterFieldDesigns.template()).orElseThrow();
        StructurePlaceSettings settings = new StructurePlaceSettings().setRotation(site.rotation()).setRotationPivot(site.pivot());
        List<StructureBlockInfo> blocks = new ArrayList<>();
        for (Block b : BuiltInRegistries.BLOCK)
        {
            if (b != Blocks.AIR)
            {
                blocks.addAll(template.filterBlocks(site.origin(), settings, b));
            }
        }
        if (blocks.isEmpty())
        {
            return 0.0D;
        }
        int same = 0;
        for (StructureBlockInfo info : blocks)
        {
            BlockState there = level.getBlockState(info.pos());
            boolean dried = info.state().is(Blocks.FARMLAND) && there.is(Blocks.DIRT);
            if (there.getBlock() == info.state().getBlock() || dried)
            {
                same++;
            }
            else
            {
                wrong.merge(BuiltInRegistries.BLOCK.getKey(info.state().getBlock()).getPath() + " -> " + BuiltInRegistries.BLOCK.getKey(there.getBlock()).getPath()
                        + (info.pos().getY() < site.groundY() ? " (under)" : info.pos().getY() == site.groundY() ? " (ground)" : ""), 1, Integer::sum);
            }
        }
        return same / (double) blocks.size();
    }

    private static ServerLevel dross(GameTestHelper helper)
    {
        ServerLevel dross = helper.getLevel().getServer().getLevel(ModDimensions.DROSS_LEVEL);
        if (dross == null)
        {
            throw new GameTestAssertException("there's no Dross level");
        }
        return dross;
    }

    private static ServerPlayer join(ServerLevel level, BlockPos at, String name)
    {
        ServerPlayer player = new ServerPlayer(level.getServer(), level, new GameProfile(UUID.randomUUID(), name), net.minecraft.server.level.ClientInformation.createDefault());
        player.moveTo(at.getX() + 0.5D, at.getY() + 2, at.getZ() + 0.5D, 0.0F, 0.0F);
        Connection connection = new Connection(PacketFlow.SERVERBOUND);
        new EmbeddedChannel(connection);
        level.getServer().getPlayerList().placeNewPlayer(connection, player, net.minecraft.server.network.CommonListenerCookie.createInitial(player.getGameProfile(), false));
        if (player.serverLevel() != level || player.position().distanceToSqr(at.getX() + 0.5D, at.getY() + 2, at.getZ() + 0.5D) > 0.01D)
        {
            player.teleportTo(level, at.getX() + 0.5D, at.getY() + 2, at.getZ() + 0.5D, 0.0F, 0.0F);
        }
        return player;
    }

    private static void leave(@Nullable ServerPlayer player)
    {
        if (player != null && player.server.getPlayerList().getPlayer(player.getUUID()) == player)
        {
            player.server.getPlayerList().remove(player);
        }
    }

    // ---------------------------------------------------------------------------------------------
    // The run's land, its waits and its watchdog
    // ---------------------------------------------------------------------------------------------

    private static final class Run
    {
        final ServerLevel level;
        TricksterFieldSite site;
        ServerPlayer player;
        ServerPlayer far;
        UUID first;
        ChunkPos middle;
        boolean held;
        // (a region ticket keeps entities ticking only RADIUS - 2 chunks out from its middle: the field and its 16-block
        // margin reach 3 chunks out from its start chunk, so 6 leaves room; 4 left the outer ring loaded but asleep)
        static final int RADIUS = 6;

        Run(ServerLevel level)
        {
            this.level = level;
        }

        void hold()
        {
            this.middle = this.site.startChunk();
            this.level.getChunkSource().addRegionTicket(TICKET, this.middle, RADIUS, this.middle);
            this.held = true;
        }

        void release()
        {
            if (this.held)
            {
                this.level.getChunkSource().removeRegionTicket(TICKET, this.middle, RADIUS, this.middle);
                this.held = false;
            }
            leave(this.player);
            leave(this.far);
        }

        boolean loaded()
        {
            return this.loadState() == null;
        }

        /** Every chunk of the field and a chunk round it made, with its entities loaded and ticking in the middle. */
        @Nullable
        String loadState()
        {
            int total = 0;
            int ready = 0;
            for (ChunkPos chunk : TricksterFields.chunks(this.site, 16))
            {
                total++;
                if (this.level.getChunkSource().getChunkNow(chunk.x, chunk.z) != null && this.level.areEntitiesLoaded(chunk.toLong())
                        && this.level.isPositionEntityTicking(new BlockPos(chunk.x * 16 + 8, this.site.groundY(), chunk.z * 16 + 8)))
                {
                    ready++;
                }
            }
            return ready == total ? null : ready + " of " + total + " chunks ready";
        }
    }

    /** "Not yet": a wait's check that isn't done. */
    private static final class Waiting extends GameTestAssertException
    {
        Waiting(String message)
        {
            super(message);
        }
    }

    private static final class Steps
    {
        final GameTestHelper helper;
        @Nullable
        RuntimeException failure;
        long waitingSince = -1L;
        @Nullable
        Runnable onFail;

        Steps(GameTestHelper helper)
        {
            this.helper = helper;
        }

        void onFail(Runnable cleanup)
        {
            this.onFail = cleanup;
        }

        void watch()
        {
            this.helper.startSequence()
                    .thenWaitUntil(() -> {
                        if (this.failure == null)
                        {
                            throw new GameTestAssertException("the test ran out of time");
                        }
                    })
                    .thenFail(() -> this.failure);
        }

        void guard(Runnable step)
        {
            if (this.failure != null)
            {
                throw this.failure;
            }
            try
            {
                step.run();
            }
            catch (Waiting w)
            {
                throw w;
            }
            catch (RuntimeException e)
            {
                LOGGER.error("[field test] failed: {}", e.getMessage(), e);
                this.failure = e;
                if (this.onFail != null)
                {
                    this.onFail.run();
                }
                throw e;
            }
        }

        void waitFor(String what, BooleanSupplier done, Supplier<String> state)
        {
            this.guard(() -> {
                if (done.getAsBoolean())
                {
                    this.waitingSince = -1L;
                    return;
                }
                long now = Util.getMillis();
                if (this.waitingSince < 0L)
                {
                    this.waitingSince = now;
                }
                if (now - this.waitingSince > WAIT_MILLIS)
                {
                    throw new GameTestAssertException("gave up waiting for " + what + " after " + WAIT_MILLIS / 1000L + " s (" + state.get() + ")");
                }
                throw new Waiting("waiting for " + what);
            });
        }
    }
}
