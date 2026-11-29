package com.reg21meme.dross.boss.trickster;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.boss.golem.ColossusGameTest;
import com.reg21meme.dross.registry.ModEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestAssertException;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.animal.IronGolem;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.server.ServerStartedEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.gametest.ForgeGameTestHooks;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.function.BooleanSupplier;
import java.util.function.Consumer;
import java.util.function.Supplier;

/**
 * Headless tests (GameTest) for the wild Plague Crow ({@link PlagueCrow}, {@link CrowPerchSearch}, {@link PlagueCrowLoot};
 * tools/trickster/BOSS_PLAN.md, "The Plague Crow"), each in its own batch, on the Lord of the Flock's flat stone field
 * ((same shape as {@link TricksterFightGameTest}'s)). Its barrier roof is cut open over the trees, since a crow's look for a perch
 * reads the height map (which would otherwise see only the roof):
 * <ul>
 *   <li>a wild crow beside a survival player never attacks them; hurt by a mob it pecks back for
 *       {@link TricksterTuning#WILD_CROW_PECK_DAMAGE};</li>
 *   <li>its eyes: made outside Blightwood it isn't Blightwood's; the Blightwood eyes survive a save and load;</li>
 *   <li>it flies up to the edge of a tree's leaves, or of a giant mushroom's cap, and sits there;</li>
 *   <li>a dead player's item (tagged as a corpse's) is stolen, carried and put down on the treetop, never to despawn;</li>
 *   <li>a crow carrying loot that's killed drops it; one that's hit lets go of it;</li>
 *   <li>the Lord of the Flock's own crows (and a fleeing one) never steal.</li>
 * </ul>
 * Waits count ticks of the field's own entities; one that runs out keeps its failure and a watchdog fails the test with it
 * (BOSS_GUIDE.md, Tests).
 */
@GameTestHolder(PlagueCrowGameTest.NAMESPACE)
@PrefixGameTestTemplate(false)
@Mod.EventBusSubscriber(modid = Dross.MODID)
public final class PlagueCrowGameTest
{
    /** The tests' namespace: set it to one of their own (say "dross_crow") to run them alone ({@code .\gradlew.bat
     *  runGameTestServer -PgameTestNamespaces=dross_crow -PgameTestWorld=<a new folder>}); the field is made under it too. */
    static final String NAMESPACE = Dross.MODID;
    static final String FIELD = "crow_test_field";
    private static final int FIELD_SIZE = 41;
    private static final int FLOOR = ColossusGameTest.FLOOR_Y;
    /** Where a crow starts: the middle of the field's floor. */
    private static final BlockPos MIDDLE = new BlockPos(FIELD_SIZE / 2, FLOOR + 1, FIELD_SIZE / 2);
    /** The tree's (or the mushroom's) middle column: 8 blocks from {@link #MIDDLE}. */
    private static final BlockPos TREE = MIDDLE.offset(8, 0, 0);
    private static final int TRUNK = 5;
    /** The sky field's floor level (above any land of the test world). */
    private static final int SKY_Y = 240;
    private static final int CAP_HALF = 2;
    private static final int TIMEOUT = ColossusGameTest.ARENA_WAIT_TICKS + 8000;
    private static final float TOUGH = 1000.0F;

    private PlagueCrowGameTest() {}

    @SubscribeEvent
    public static void onServerStarted(ServerStartedEvent event)
    {
        if (!ForgeGameTestHooks.isGametestEnabled())
        {
            return;
        }
        StructureTemplate template = event.getServer().getStructureManager().getOrCreate(new ResourceLocation(NAMESPACE, FIELD));
        template.load(event.getServer().registryAccess().lookupOrThrow(Registries.BLOCK),
                ColossusGameTest.floorTemplate(FIELD_SIZE, FIELD_SIZE));
    }

    // ------------------------------------------------------------------ helpers

    /** One test's run: its players, its failure (kept for the watchdog), its waits. */
    private static final class Run
    {
        final GameTestHelper helper;
        final List<ServerPlayer> players = new ArrayList<>();
        RuntimeException failure;
        int waited;
        /** The origin of a field built high in the sky (null: the test's own field). */
        BlockPos sky;

        /** Takes the sky field down again. */
        void cleanup()
        {
            if (this.sky != null)
            {
                for (int x = 0; x < FIELD_SIZE; x++)
                {
                    for (int z = 0; z < FIELD_SIZE; z++)
                    {
                        for (int y = 1; y <= TRUNK + 2; y++)
                        {
                            this.level().setBlock(this.sky.offset(x, y, z), Blocks.AIR.defaultBlockState(), 2);
                        }
                    }
                }
                this.sky = null;
            }
        }

        BlockPos abs(BlockPos rel)
        {
            return this.sky != null ? this.sky.offset(rel) : this.helper.absolutePos(rel);
        }

        BlockPos rel(BlockPos abs)
        {
            return this.sky != null ? abs.subtract(this.sky) : this.helper.relativePos(abs);
        }

        Vec3 relVec(Vec3 abs)
        {
            return this.sky != null ? abs.subtract(Vec3.atLowerCornerOf(this.sky)) : this.helper.relativeVec(abs);
        }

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
                        this.cleanup();
                        throw this.failure;
                    });
        }

        ServerLevel level()
        {
            return this.helper.getLevel();
        }

        Vec3 at(BlockPos rel)
        {
            return this.sky != null ? Vec3.atBottomCenterOf(this.sky.offset(rel)) : this.helper.absoluteVec(Vec3.atBottomCenterOf(rel));
        }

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
                    this.cleanup();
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

    private static void run(GameTestHelper helper, Consumer<GameTestHelper> self, Consumer<Run> body)
    {
        if (ColossusGameTest.waitForArena(helper, self, FIELD_SIZE, FIELD_SIZE))
        {
            return;
        }
        body.accept(new Run(helper));
    }

    /** A wild crow made as its spawn egg makes it (so its eyes are picked by where it is). */
    private static PlagueCrow wildCrow(Run run, BlockPos at)
    {
        PlagueCrow crow = ModEntities.PLAGUE_CROW.get().spawn(run.level(), run.abs(at), MobSpawnType.SPAWN_EGG);
        if (crow == null)
        {
            throw new GameTestAssertException("couldn't make a Plague Crow");
        }
        return crow;
    }

    /** An iron golem with no will of its own and plenty of health: something a crow can peck. */
    private static IronGolem dummy(Run run, BlockPos at)
    {
        IronGolem golem = run.helper.spawnWithNoFreeWill(EntityType.IRON_GOLEM, at);
        golem.setPlayerCreated(true);
        return golem;
    }

    /**
     * A field of its own high in the sky (a crow's look for a perch reads the height map, which over the test's own field,
     * buried in the test world's land, sees only that land): a 41 x 41 stone floor at relative y 1, nothing over it.
     */
    private static void skyField(Run run)
    {
        BlockPos at = run.helper.absolutePos(BlockPos.ZERO);
        run.sky = new BlockPos(at.getX(), SKY_Y, at.getZ());
        for (int x = 0; x < FIELD_SIZE; x++)
        {
            for (int z = 0; z < FIELD_SIZE; z++)
            {
                run.level().setBlock(run.sky.offset(x, FLOOR, z), Blocks.SMOOTH_STONE.defaultBlockState(), 2);
            }
        }
    }

    /** A small tree: a trunk of 5 logs and a 5 x 5 layer of leaves on top of it. Its top surface is at {@link #topY()}. */
    private static void buildTree(Run run, BlockPos base)
    {
        BlockState leaves = Blocks.OAK_LEAVES.defaultBlockState().setValue(net.minecraft.world.level.block.LeavesBlock.PERSISTENT, true);
        crown(run, base, Blocks.OAK_LOG.defaultBlockState(), leaves);
    }

    /** A small giant mushroom: a stem of 5 and a 5 x 5 cap on top. */
    private static void buildMushroom(Run run, BlockPos base)
    {
        crown(run, base, Blocks.MUSHROOM_STEM.defaultBlockState(), Blocks.RED_MUSHROOM_BLOCK.defaultBlockState());
    }

    private static void crown(Run run, BlockPos base, BlockState trunk, BlockState top)
    {
        for (int y = 0; y < TRUNK; y++)
        {
            run.level().setBlock(run.abs(base.above(y)), trunk, 2);
        }
        for (int x = -CAP_HALF; x <= CAP_HALF; x++)
        {
            for (int z = -CAP_HALF; z <= CAP_HALF; z++)
            {
                run.level().setBlock(run.abs(base.offset(x, TRUNK, z)), top, 2);
            }
        }
    }

    /** The relative y of the top of the layer on top of a trunk (the y a perching crow's feet are at). */
    private static int topY()
    {
        return TREE.getY() + TRUNK + 1;
    }

    /** The block (relative) the crow stands on: under its feet. */
    private static BlockPos under(Run run, PlagueCrow crow)
    {
        return run.rel(BlockPos.containing(crow.getX(), crow.getY() - 0.2D, crow.getZ()));
    }

    private static boolean onTop(Run run, PlagueCrow crow)
    {
        BlockPos under = under(run, crow);
        return crow.onGround() && under.getY() == TREE.getY() + TRUNK
                && Math.abs(under.getX() - TREE.getX()) <= CAP_HALF && Math.abs(under.getZ() - TREE.getZ()) <= CAP_HALF;
    }

    private static boolean edge(BlockPos block)
    {
        return Math.abs(block.getX() - TREE.getX()) == CAP_HALF || Math.abs(block.getZ() - TREE.getZ()) == CAP_HALF;
    }

    private static List<ItemEntity> stashed(Run run)
    {
        return run.level().getEntitiesOfClass(ItemEntity.class, new AABB(Vec3.atLowerCornerOf(run.abs(BlockPos.ZERO)), Vec3.atLowerCornerOf(run.abs(new BlockPos(FIELD_SIZE, 12, FIELD_SIZE)))).inflate(4.0D),
                i -> i.isAlive() && i.getTags().contains(PlagueCrowLoot.STASH_TAG));
    }

    /** A dead player's item on the floor at {@code at}: tagged a corpse's, and its spot remembered (as a death's drops do). */
    private static ItemEntity corpseItem(Run run, BlockPos at, ItemStack stack)
    {
        Vec3 v = run.at(at);
        ItemEntity item = new ItemEntity(run.level(), v.x, v.y, v.z, stack, 0.0D, 0.0D, 0.0D);
        item.addTag(PlagueCrowLoot.CORPSE_TAG);
        item.setPickUpDelay(32767); // (nobody picks it up by walking over it)
        run.level().addFreshEntity(item);
        return item;
    }

    // ------------------------------------------------------------------ neutral and weak

    @GameTest(template = FIELD, batch = "dross_crow_neutral", timeoutTicks = TIMEOUT)
    public static void neutralBesideAPlayer(GameTestHelper helper)
    {
        run(helper, PlagueCrowGameTest::neutralBesideAPlayer, run -> {
            PlagueCrow crow = wildCrow(run, MIDDLE);
            ServerPlayer player = ColossusGameTest.joinPlayer(helper, "crow_player", MIDDLE.offset(0, 0, 3), 0.0F);
            player.setGameMode(GameType.SURVIVAL);
            player.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH).setBaseValue(TOUGH);
            player.setHealth(TOUGH);
            run.players.add(player);
            helper.startSequence()
                    .thenIdle(220)
                    .thenExecute(run.step(() -> {
                        expect(crow.isAlive(), "the crow should still be alive");
                        expect(crow.getTarget() == null && crow.mode() == PlagueCrow.Mode.WILD,
                                "a wild crow should never go for a player who hasn't hurt it (target "
                                + crow.getTarget() + ", mode " + crow.mode() + ")");
                        expect(player.getHealth() == TOUGH, "the player should be unhurt, but has " + player.getHealth());
                        crow.discard();
                    }))
                    .thenExecute(run.finish());
        });
    }

    @GameTest(template = FIELD, batch = "dross_crow_peck", timeoutTicks = TIMEOUT)
    public static void peckBackIsHalfAHeart(GameTestHelper helper)
    {
        run(helper, PlagueCrowGameTest::peckBackIsHalfAHeart, run -> {
            PlagueCrow crow = wildCrow(run, MIDDLE);
            IronGolem golem = dummy(run, MIDDLE.offset(3, 0, 0));
            float before = golem.getHealth();
            helper.startSequence()
                    .thenIdle(5)
                    .thenExecute(run.step(() -> {
                        boolean hurt = crow.hurt(golem.damageSources().mobAttack(golem), 1.0F);
                        expect(hurt, "something should be able to hurt the crow");
                        expect(crow.getTarget() == golem, "hurt, the crow should go for what hurt it, not " + crow.getTarget());
                        expect(crow.mode() == PlagueCrow.Mode.ATTACK, "hurt, the crow should attack, not " + crow.mode());
                    }))
                    .thenWaitUntil(run.waitFor("a peck to land", 400, () -> golem.getHealth() < before,
                            () -> "golem " + golem.getHealth() + " of " + before + ", crow mode " + crow.mode() + " at "
                                    + crow.position() + " (golem at " + golem.position() + ")"))
                    .thenExecute(run.step(() -> {
                        float lost = before - golem.getHealth();
                        expect(Math.abs(lost - TricksterTuning.WILD_CROW_PECK_DAMAGE) < 0.01F,
                                "a wild crow's peck should take " + TricksterTuning.WILD_CROW_PECK_DAMAGE + ", not " + lost);
                        crow.discard();
                        golem.discard();
                    }))
                    .thenExecute(run.finish());
        });
    }

    // ------------------------------------------------------------------ its eyes

    @GameTest(template = FIELD, batch = "dross_crow_eyes", timeoutTicks = TIMEOUT)
    public static void eyesByWhereItComesAndSaved(GameTestHelper helper)
    {
        run(helper, PlagueCrowGameTest::eyesByWhereItComesAndSaved, run -> {
            helper.startSequence()
                    .thenIdle(2)
                    .thenExecute(run.step(() -> {
                        PlagueCrow crow = wildCrow(run, MIDDLE);
                        expect(!crow.isBlight(), "a crow made outside Blightwood shouldn't have Blightwood's eyes");
                        crow.setBlight(true);
                        expect(crow.isBlight(), "setBlight(true) should stick");
                        CompoundTag tag = new CompoundTag();
                        crow.addAdditionalSaveData(tag);
                        PlagueCrow loaded = ModEntities.PLAGUE_CROW.get().create(run.level());
                        expect(loaded != null && !loaded.isBlight(), "a new crow starts without Blightwood's eyes");
                        loaded.readAdditionalSaveData(tag);
                        expect(loaded.isBlight(), "Blightwood's eyes should survive a save and load");
                        crow.setBlight(false);
                        CompoundTag plain = new CompoundTag();
                        crow.addAdditionalSaveData(plain);
                        loaded.readAdditionalSaveData(plain);
                        expect(!loaded.isBlight(), "the purple eyes should survive a save and load too");
                        // the whole entity's save (what a chunk keeps), too
                        crow.setBlight(true);
                        CompoundTag whole = crow.saveWithoutId(new CompoundTag());
                        PlagueCrow again = ModEntities.PLAGUE_CROW.get().create(run.level());
                        again.load(whole);
                        expect(again.isBlight(), "the eyes should survive a whole-entity save and load");
                        crow.discard();
                    }))
                    .thenExecute(run.finish());
        });
    }

    // ------------------------------------------------------------------ perching

    private static void perchTest(GameTestHelper helper, Consumer<GameTestHelper> self, boolean mushroom)
    {
        run(helper, self, run -> {
            skyField(run);
            if (mushroom)
            {
                buildMushroom(run, TREE);
            }
            else
            {
                buildTree(run, TREE);
            }
            PlagueCrow crow = wildCrow(run, MIDDLE);
            BlockPos[] seat = {null};
            helper.startSequence()
                    .thenWaitUntil(run.waitFor("the crow to sit on top of the " + (mushroom ? "cap" : "leaves"), 1500,
                            () -> onTop(run, crow),
                            () -> "crow at " + run.relVec(crow.position()) + ", on ground " + crow.onGround()
                                    + ", under it " + run.level().getBlockState(crow.blockPosition().below())))
                    .thenExecute(run.step(() -> {
                        seat[0] = under(run, crow);
                        expect(run.level().getBlockState(run.abs(seat[0])).is(CrowPerchSearch.PERCHES),
                                "it should stand on a perch block, not " + run.level().getBlockState(run.abs(seat[0])));
                        expect(edge(seat[0]), "it should pick the edge of the top (a block with open air beside it), not "
                                + seat[0] + " (the middle column is " + TREE + ")");
                    }))
                    .thenIdle(80)
                    .thenExecute(run.step(() -> {
                        // (it may be mid-hop along the top: still over the cap's or leaves' layer, not down or away)
                        Vec3 at = run.relVec(crow.position());
                        expect(Math.abs(at.x - (TREE.getX() + 0.5D)) <= CAP_HALF + 1.0D
                                        && Math.abs(at.z - (TREE.getZ() + 0.5D)) <= CAP_HALF + 1.0D
                                        && at.y >= topY() - 0.1D && at.y <= topY() + 2.0D,
                                "it should sit on up there (first at " + seat[0] + "), not be at " + at);
                    }))
                    .thenExecute(run.step(crow::discard))
                    .thenExecute(run.finish());
        });
    }

    @GameTest(template = FIELD, batch = "dross_crow_perch_tree", timeoutTicks = TIMEOUT)
    public static void perchesOnTheEdgeOfATree(GameTestHelper helper)
    {
        perchTest(helper, PlagueCrowGameTest::perchesOnTheEdgeOfATree, false);
    }

    @GameTest(template = FIELD, batch = "dross_crow_perch_cap", timeoutTicks = TIMEOUT)
    public static void perchesOnTheEdgeOfAMushroomCap(GameTestHelper helper)
    {
        perchTest(helper, PlagueCrowGameTest::perchesOnTheEdgeOfAMushroomCap, true);
    }

    // ------------------------------------------------------------------ stealing

    @GameTest(template = FIELD, batch = "dross_crow_steal", timeoutTicks = TIMEOUT)
    public static void stealsACorpsesItemAndStashesItOnATreetop(GameTestHelper helper)
    {
        run(helper, PlagueCrowGameTest::stealsACorpsesItemAndStashesItOnATreetop, run -> {
            skyField(run);
            buildTree(run, TREE);
            PlagueCrow crow = wildCrow(run, MIDDLE);
            ItemEntity[] item = {null};
            UUID[] id = {null};
            helper.startSequence()
                    .thenIdle(3)
                    .thenExecute(run.step(() -> {
                        item[0] = corpseItem(run, MIDDLE.offset(-6, 0, 0), new ItemStack(Items.DIAMOND_SWORD));
                        id[0] = item[0].getUUID();
                    }))
                    .thenWaitUntil(run.waitFor("the crow to pick the item up", 1500, () -> !crow.heldItem().isEmpty(),
                            () -> "crow at " + run.relVec(crow.position()) + " mode " + crow.mode() + ", item "
                                    + (item[0].isAlive() ? "still at " + run.relVec(item[0].position()) : "gone")))
                    .thenExecute(run.step(() -> {
                        expect(crow.heldItem().is(Items.DIAMOND_SWORD), "it should hold the diamond sword, not " + crow.heldItem());
                        expect(!item[0].isAlive(), "the item entity should be gone once the crow has it");
                    }))
                    .thenWaitUntil(run.waitFor("the crow to put it down on the treetop", 3000, () -> crow.heldItem().isEmpty(),
                            () -> "crow at " + run.relVec(crow.position()) + " still holding " + crow.heldItem()))
                    .thenExecute(run.step(() -> {
                        List<ItemEntity> stash = stashed(run);
                        expect(stash.size() == 1, "one item tagged " + PlagueCrowLoot.STASH_TAG + " should lie there, not "
                                + stash.size());
                        ItemEntity put = stash.get(0);
                        expect(put.getItem().is(Items.DIAMOND_SWORD), "it should be the diamond sword, not " + put.getItem());
                        Vec3 at = run.relVec(put.position());
                        expect(Math.abs(at.x - (TREE.getX() + 0.5D)) <= CAP_HALF + 0.5D
                                        && Math.abs(at.z - (TREE.getZ() + 0.5D)) <= CAP_HALF + 0.5D,
                                "it should lie over the leaves, but is at " + at);
                        expect(at.y >= topY() - 0.2D && at.y <= topY() + 1.0D,
                                "it should lie on the top of the leaves (y " + topY() + "), but is at " + at);
                        expect(put.getAge() == -32768, "it should never despawn (age -32768), but its age is " + put.getAge());
                        expect(crow.heldItem().isEmpty(), "its beak should be empty again");
                        expect(!put.getTags().contains(PlagueCrowLoot.CORPSE_TAG) || put.getTags().contains(PlagueCrowLoot.STASH_TAG),
                                "it should be marked as a crow's stash");
                        expect(run.level().getEntity(id[0]) == null, "the original item entity should be gone");
                    }))
                    .thenExecute(run.step(() -> {
                        crow.discard();
                        stashed(run).forEach(ItemEntity::discard);
                    }))
                    .thenExecute(run.finish());
        });
    }

    // ------------------------------------------------------------------ dropping its loot

    /** A wild crow already carrying {@code stack} (its saved data says so). */
    private static PlagueCrow carrier(Run run, BlockPos at, ItemStack stack)
    {
        PlagueCrow crow = wildCrow(run, at);
        CompoundTag tag = new CompoundTag();
        crow.addAdditionalSaveData(tag);
        tag.put("Held", stack.save(new CompoundTag()));
        crow.readAdditionalSaveData(tag);
        if (!crow.heldItem().is(stack.getItem()))
        {
            throw new GameTestAssertException("couldn't make a crow carry " + stack);
        }
        return crow;
    }

    @GameTest(template = FIELD, batch = "dross_crow_die", timeoutTicks = TIMEOUT)
    public static void dyingItDropsItsLoot(GameTestHelper helper)
    {
        run(helper, PlagueCrowGameTest::dyingItDropsItsLoot, run -> {
            PlagueCrow crow = carrier(run, MIDDLE, new ItemStack(Items.DIAMOND_SWORD));
            helper.startSequence()
                    .thenIdle(3)
                    .thenExecute(run.step(() -> {
                        Vec3 at = crow.position();
                        crow.kill();
                        expect(!crow.isAlive() || crow.isDeadOrDying(), "the crow should be dead");
                        List<ItemEntity> drops = run.level().getEntitiesOfClass(ItemEntity.class,
                                crow.getBoundingBox().inflate(4.0D), i -> i.getItem().is(Items.DIAMOND_SWORD));
                        expect(drops.size() == 1, "its loot should lie where it died (a diamond sword near " + at + "), found "
                                + drops.size());
                        ItemEntity drop = drops.get(0);
                        expect(drop.getTags().contains(PlagueCrowLoot.STASH_TAG), "it shouldn't be stolen again (tagged a stash)");
                        expect(drop.getAge() == -32768, "it should never despawn, but its age is " + drop.getAge());
                        drop.discard();
                    }))
                    .thenExecute(run.finish());
        });
    }

    @GameTest(template = FIELD, batch = "dross_crow_hit", timeoutTicks = TIMEOUT)
    public static void hitItLetsGoOfItsLoot(GameTestHelper helper)
    {
        run(helper, PlagueCrowGameTest::hitItLetsGoOfItsLoot, run -> {
            PlagueCrow crow = carrier(run, MIDDLE, new ItemStack(Items.DIAMOND_SWORD));
            IronGolem golem = dummy(run, MIDDLE.offset(6, 0, 0));
            helper.startSequence()
                    .thenIdle(3)
                    .thenExecute(run.step(() -> {
                        crow.hurt(golem.damageSources().mobAttack(golem), 1.0F);
                        expect(crow.isAlive(), "a half-heart hit shouldn't kill the crow");
                        expect(crow.heldItem().isEmpty(), "hit, the crow should let go of its loot");
                        List<ItemEntity> drops = run.level().getEntitiesOfClass(ItemEntity.class,
                                crow.getBoundingBox().inflate(4.0D), i -> i.getItem().is(Items.DIAMOND_SWORD));
                        expect(drops.size() == 1, "the loot should lie by the crow, found " + drops.size());
                        expect(drops.get(0).getTags().contains(PlagueCrowLoot.STASH_TAG), "it should be marked a stash");
                        expect(drops.get(0).getAge() == -32768, "it should never despawn, its age is " + drops.get(0).getAge());
                        drops.get(0).discard();
                        crow.discard();
                        golem.discard();
                    }))
                    .thenExecute(run.finish());
        });
    }

    // ------------------------------------------------------------------ the boss's crows never steal

    @GameTest(template = FIELD, batch = "dross_crow_boss", timeoutTicks = TIMEOUT)
    public static void theBossesCrowsNeverSteal(GameTestHelper helper)
    {
        run(helper, PlagueCrowGameTest::theBossesCrowsNeverSteal, run -> {
            Trickster[] boss = {null};
            PlagueCrow[] crows = {null, null};
            ItemEntity[] item = {null};
            helper.startSequence()
                    .thenIdle(3)
                    .thenExecute(run.step(() -> {
                        boss[0] = Trickster.spawnBoss(run.level(), run.at(MIDDLE.offset(10, 0, 0)), 0.0F, true);
                        expect(boss[0] != null, "couldn't make a Lord of the Flock");
                        boss[0].holdOffField(1_000_000);
                        Vec3 from = run.at(MIDDLE.offset(-2, 1, 0));
                        Vec3 centre = run.at(MIDDLE.offset(-6, 0, 0));
                        crows[0] = PlagueCrow.launch(run.level(), boss[0], from, 0.0F, -1, PlagueCrow.Mode.FLOCK, null, centre);
                        crows[1] = PlagueCrow.launch(run.level(), null, from, 0.0F, -1, PlagueCrow.Mode.FLOCK, null, centre);
                        expect(crows[0] != null && crows[1] != null, "couldn't launch the crows");
                        expect(crows[0].belongsTo(boss[0]), "the first crow should belong to the boss");
                        item[0] = corpseItem(run, MIDDLE.offset(-3, 0, 0), new ItemStack(Items.DIAMOND_SWORD));
                    }))
                    .thenIdle(60)
                    .thenExecute(run.step(() -> {
                        expect(item[0].isAlive() && item[0].getTags().contains(PlagueCrowLoot.CORPSE_TAG),
                                "the boss's crows must leave a corpse's item alone");
                        expect(crows[0].heldItem().isEmpty() && crows[1].heldItem().isEmpty(),
                                "neither crow should carry anything");
                        expect(crows[0].isAlive(), "the boss's crow should still fly (the test is meaningless otherwise)");
                        item[0].discard();
                        crows[0].discard();
                        crows[1].discard();
                        boss[0].discard();
                    }))
                    .thenExecute(run.finish());
        });
    }
}
