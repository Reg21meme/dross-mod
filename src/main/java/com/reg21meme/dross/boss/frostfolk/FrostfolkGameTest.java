package com.reg21meme.dross.boss.frostfolk;

import net.minecraft.world.item.ItemStack;
import com.reg21meme.dross.Dross;
import com.reg21meme.dross.boss.golem.ColossusGameTest;
import com.reg21meme.dross.boss.huntsman.Huntsman;
import com.reg21meme.dross.boss.huntsman.HuntsmanPair;
import com.reg21meme.dross.boss.rimefall.PondSkater;
import com.reg21meme.dross.boss.rimefall.RimefallAnims;
import com.reg21meme.dross.registry.ModEntities;
import com.reg21meme.dross.registry.ModItems;
import com.reg21meme.dross.world.PortalSiteGameTest;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.gametest.framework.GameTestAssertException;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec2;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.gametest.GameTestHolder;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

/**
 * Headless tests (GameTest) for the Frostfolk ({@link Frostfolk}; CLAUDE.md step 14), in the Cinder Colossus
 * tests' arena ({@link ColossusGameTest#ARENA}) with stand-in players:
 * <ul>
 *   <li>every calling is its own entity type with its spawn egg, its health (warriors 25-30, workers 20, the elder 50)
 *       and its damage;</li>
 *   <li>killing one turns every villager near on the killer and sounds the horn-blowers' alarm;</li>
 *   <li>a hit one's grudge ends once you're out of its reach, the village's once you've left the village;</li>
 *   <li>hit the elder and he stays angry while you're near, and forgives you once you've been away 10 minutes;</li>
 *   <li>a Pond Skater and a villager go for each other;</li>
 *   <li>a village's villager takes its home, keeps it through a save, walks back to it, and the Huntsman's blows never
 *       hurt it;</li>
 *   <li>right-click one and it talks (a line and its talk animation), but not while it's angry at you;</li>
 *   <li>{@code /dross showcase frostfolk} lines up one of each calling, frozen, and its controls play their animations;
 *       running it again replaces them.</li>
 * </ul>
 */
@GameTestHolder(Dross.MODID)
@PrefixGameTestTemplate(false)
public final class FrostfolkGameTest
{
    private static final String BATCH = "dross_frostfolk";
    private static final int TIMEOUT = ColossusGameTest.ARENA_WAIT_TICKS + 600;
    private static final BlockPos MIDDLE = ColossusGameTest.MIDDLE;
    /** Where the showcase test lines them up (far from everything else). */
    private static final BlockPos SHOWCASE_AT = new BlockPos(-47000, 0, 43500);
    private static final int SHOWCASE_CHUNKS = 2;
    private static final long LOAD_WAIT_MILLIS = 60_000L;

    private FrostfolkGameTest() {}

    private static Frostfolk spawn(GameTestHelper helper, FolkRole role, BlockPos at)
    {
        ServerLevel level = helper.getLevel();
        Frostfolk folk = ModEntities.FROSTFOLK.get(role).get().create(level);
        if (folk == null)
        {
            throw new GameTestAssertException("couldn't make a " + role.typeName());
        }
        Vec3 pos = helper.absoluteVec(Vec3.atBottomCenterOf(at));
        folk.moveTo(pos.x, pos.y, pos.z, 0.0F, 0.0F);
        level.addFreshEntity(folk);
        return folk;
    }

    private static ServerPlayer survivalPlayer(GameTestHelper helper, String name, BlockPos at)
    {
        ServerPlayer player = ColossusGameTest.joinPlayer(helper, name, at, 0.0F);
        player.setGameMode(GameType.SURVIVAL);
        return player;
    }

    @GameTest(templateNamespace = Dross.MODID, template = ColossusGameTest.ARENA, batch = BATCH, timeoutTicks = TIMEOUT)
    public static void everyCallingIsItsOwnMob(GameTestHelper helper)
    {
        if (ColossusGameTest.waitForArena(helper, FrostfolkGameTest::everyCallingIsItsOwnMob))
        {
            return;
        }
        Set<EntityType<?>> types = new HashSet<>();
        for (FolkRole role : FolkRole.values())
        {
            Frostfolk folk = spawn(helper, role, MIDDLE);
            if (folk.role() != role || !types.add(folk.getType()))
            {
                throw new GameTestAssertException("the " + role.key + " should be its own entity type, " + role.typeName());
            }
            double health = folk.getAttributeValue(Attributes.MAX_HEALTH);
            boolean right = switch (role.kind)
            {
                case WARRIOR -> health >= 25.0D && health <= 30.0D;
                case WORKER -> health == 20.0D;
                case ELDER -> health == 50.0D;
            };
            if (!right || folk.getHealth() != (float) health)
            {
                throw new GameTestAssertException("the " + role.key + " has " + health + " health (warriors 25-30, workers "
                        + "20, the elder 50)");
            }
            if (folk.getAttributeValue(Attributes.ATTACK_DAMAGE) != role.damage)
            {
                throw new GameTestAssertException("the " + role.key + " hits for " + folk.getAttributeValue(Attributes.ATTACK_DAMAGE));
            }
            if (!(ModItems.FROSTFOLK_SPAWN_EGGS.get(role.kind).get() instanceof FrostfolkSpawnEggItem egg)
                    || !egg.roles().contains(role))
            {
                throw new GameTestAssertException("the " + role.key + "'s kind's spawn egg doesn't bring it");
            }
            if (role.shows.stream().anyMatch(gear -> !FolkRole.GEAR.contains(gear)))
            {
                throw new GameTestAssertException("the " + role.key + " shows gear the model hasn't got: " + role.shows);
            }
            folk.discard();
        }
        // three eggs, one for each kind, each bringing only callings of its kind
        if (ModItems.FROSTFOLK_SPAWN_EGGS.size() != FolkRole.Kind.values().length)
        {
            throw new GameTestAssertException("there should be one spawn egg for each kind, not " + ModItems.FROSTFOLK_SPAWN_EGGS.size());
        }
        for (FolkRole.Kind kind : FolkRole.Kind.values())
        {
            FrostfolkSpawnEggItem egg = (FrostfolkSpawnEggItem) ModItems.FROSTFOLK_SPAWN_EGGS.get(kind).get();
            for (int i = 0; i < 40; i++)
            {
                EntityType<?> type = egg.getType(new ItemStack(egg));
                boolean ok = egg.roles().stream().anyMatch(r -> ModEntities.FROSTFOLK.get(r).get() == type);
                if (!ok)
                {
                    throw new GameTestAssertException("the " + kind + " egg brought " + type);
                }
            }
        }
        helper.succeed();
    }

    @GameTest(templateNamespace = Dross.MODID, template = ColossusGameTest.ARENA, batch = BATCH, timeoutTicks = TIMEOUT)
    public static void killingOneTurnsTheVillage(GameTestHelper helper)
    {
        if (ColossusGameTest.waitForArena(helper, FrostfolkGameTest::killingOneTurnsTheVillage))
        {
            return;
        }
        ServerLevel level = helper.getLevel();
        ServerPlayer player = survivalPlayer(helper, "folk_killer", MIDDLE.offset(-6, 0, -6));
        ServerPlayer other = survivalPlayer(helper, "folk_bystander", MIDDLE.offset(6, 0, -6));
        List<ServerPlayer> players = List.of(player, other);
        Frostfolk dead = spawn(helper, FolkRole.FARMER, MIDDLE);
        List<Frostfolk> near = new ArrayList<>();
        near.add(spawn(helper, FolkRole.SPEARMAN, MIDDLE.offset(4, 0, 4)));
        near.add(spawn(helper, FolkRole.ARCHER, MIDDLE.offset(-4, 0, 5)));
        near.add(spawn(helper, FolkRole.ELDER, MIDDLE.offset(5, 0, -2)));
        Frostfolk horn = spawn(helper, FolkRole.HORNBLOWER, MIDDLE.offset(-5, 0, -3));
        near.add(horn);
        try
        {
            for (Frostfolk h : near)
            {
                if (h.isAngryAt(player))
                {
                    throw new GameTestAssertException("the " + h.role().key + " is angry at a player before anything happened");
                }
            }
            dead.hurt(level.damageSources().playerAttack(player), 1000.0F);
            if (dead.isAlive())
            {
                throw new GameTestAssertException("the farmer should be dead");
            }
            for (Frostfolk h : near)
            {
                if (!h.isAngryAt(player) || h.getTarget() != player)
                {
                    throw new GameTestAssertException("killing the farmer should turn the " + h.role().key
                            + " on his killer (angry: " + h.isAngryAt(player) + ", target: " + h.getTarget() + ")");
                }
                if (h.isAngryAt(other))
                {
                    throw new GameTestAssertException("the " + h.role().key + " is angry at a player who did nothing");
                }
            }
            if (!horn.alarmed())
            {
                throw new GameTestAssertException("a villager killed, the horn-blower should sound the alarm");
            }
        }
        finally
        {
            near.forEach(Frostfolk::discard);
            dead.discard();
            ColossusGameTest.leaveAll(players);
        }
        helper.succeed();
    }

    /** Hit, a villager fights you back until you're out of its reach; turned by a killing, until you've left its
     * village (the user, October 24, 2026). */
    @GameTest(templateNamespace = Dross.MODID, template = ColossusGameTest.ARENA, batch = BATCH, timeoutTicks = TIMEOUT)
    public static void angerEndsWhenYouLeave(GameTestHelper helper)
    {
        if (ColossusGameTest.waitForArena(helper, FrostfolkGameTest::angerEndsWhenYouLeave))
        {
            return;
        }
        ServerLevel level = helper.getLevel();
        ServerPlayer player = survivalPlayer(helper, "folk_leaver", MIDDLE.offset(0, 0, -3));
        Frostfolk hit = spawn(helper, FolkRole.SPEARMAN, MIDDLE);
        Frostfolk village = spawn(helper, FolkRole.FARMER, MIDDLE.offset(3, 0, 0));
        village.setHome(village.blockPosition());
        try
        {
            hit.hurt(level.damageSources().playerAttack(player), 1.0F);
            village.angerVillage(player);
            Vec3 at = player.position();
            hit.tickAnger(FolkTuning.ANGER_CHECK_TICKS);
            village.tickAnger(FolkTuning.ANGER_CHECK_TICKS);
            if (!hit.isAngryAt(player) || !village.isAngryAt(player))
            {
                throw new GameTestAssertException("near them, the hit spearman and the turned farmer should both be angry");
            }
            player.teleportTo(at.x, at.y, at.z - (FolkTuning.HIT_LEAVE_RANGE + 4.0D));
            hit.tickAnger(FolkTuning.ANGER_CHECK_TICKS);
            village.tickAnger(FolkTuning.ANGER_CHECK_TICKS);
            if (hit.isAngryAt(player))
            {
                throw new GameTestAssertException("out of its reach, the hit spearman should let you go");
            }
            if (!village.isAngryAt(player))
            {
                throw new GameTestAssertException("still in its village, the turned farmer should still be angry");
            }
            player.teleportTo(at.x, at.y, at.z - (FolkTuning.VILLAGE_LEAVE_RANGE + 8.0D));
            village.tickAnger(FolkTuning.ANGER_CHECK_TICKS);
            if (village.isAngryAt(player))
            {
                throw new GameTestAssertException("out of its village, the turned farmer should let you go");
            }
        }
        finally
        {
            hit.discard();
            village.discard();
            ColossusGameTest.leaveAll(List.of(player));
        }
        helper.succeed();
    }

    @GameTest(templateNamespace = Dross.MODID, template = ColossusGameTest.ARENA, batch = BATCH, timeoutTicks = TIMEOUT)
    public static void theElderForgives(GameTestHelper helper)
    {
        if (ColossusGameTest.waitForArena(helper, FrostfolkGameTest::theElderForgives))
        {
            return;
        }
        ServerLevel level = helper.getLevel();
        ServerPlayer player = survivalPlayer(helper, "elder_hitter", MIDDLE.offset(0, 0, -4));
        Frostfolk elder = spawn(helper, FolkRole.ELDER, MIDDLE);
        try
        {
            elder.hurt(level.damageSources().playerAttack(player), 2.0F);
            if (!elder.isAngryAt(player))
            {
                throw new GameTestAssertException("hit, the elder should be angry at you");
            }
            // near him, however long, he stays angry
            elder.tickAnger(FolkTuning.ELDER_FORGIVE_TICKS * 2);
            if (!elder.isAngryAt(player))
            {
                throw new GameTestAssertException("the elder forgave a player who stayed near him");
            }
            // away, he's still angry a moment before 10 minutes, and forgives at 10
            elder.passTimeAway(FolkTuning.ELDER_FORGIVE_TICKS - FolkTuning.ANGER_CHECK_TICKS);
            if (!elder.isAngryAt(player))
            {
                throw new GameTestAssertException("the elder forgave you before " + FolkTuning.ELDER_FORGIVE_TICKS + " ticks away");
            }
            elder.passTimeAway(FolkTuning.ANGER_CHECK_TICKS);
            if (elder.isAngryAt(player))
            {
                throw new GameTestAssertException("the elder should forgive you after " + FolkTuning.ELDER_FORGIVE_TICKS
                        + " ticks away");
            }
        }
        finally
        {
            elder.discard();
            ColossusGameTest.leaveAll(List.of(player));
        }
        helper.succeed();
    }

    @GameTest(templateNamespace = Dross.MODID, template = ColossusGameTest.ARENA, batch = BATCH, timeoutTicks = TIMEOUT)
    public static void skatersAndHuntersHuntEachOther(GameTestHelper helper)
    {
        if (ColossusGameTest.waitForArena(helper, FrostfolkGameTest::skatersAndHuntersHuntEachOther))
        {
            return;
        }
        ServerLevel level = helper.getLevel();
        Frostfolk hunter = spawn(helper, FolkRole.SPEARMAN, MIDDLE.offset(-4, 0, 0));
        PondSkater skater = ModEntities.POND_SKATER.get().create(level);
        if (skater == null)
        {
            throw new GameTestAssertException("couldn't make a Pond Skater");
        }
        Vec3 at = helper.absoluteVec(Vec3.atBottomCenterOf(MIDDLE.offset(4, 0, 0)));
        skater.moveTo(at.x, at.y, at.z, 90.0F, 0.0F);
        level.addFreshEntity(skater);
        List<Mob> both = List.of(hunter, skater);
        helper.succeedWhen(() ->
        {
            if (!(hunter.getTarget() instanceof PondSkater) || !(skater.getTarget() instanceof Frostfolk))
            {
                helper.fail("the spearman goes for " + hunter.getTarget() + ", the skater for " + skater.getTarget());
            }
            both.forEach(Mob::discard);
        });
    }

    /** A village's Frostfolk, its home 24 blocks off, fights back a Pond Skater that hurts it there (Minecraft's own rule
     * would have it ignore anything outside its home's reach), and calls a friend near it who isn't fighting. */
    @GameTest(templateNamespace = Dross.MODID, template = ColossusGameTest.ARENA, batch = BATCH, timeoutTicks = TIMEOUT)
    public static void theyFightBackSkatersAwayFromHome(GameTestHelper helper)
    {
        if (ColossusGameTest.waitForArena(helper, FrostfolkGameTest::theyFightBackSkatersAwayFromHome))
        {
            return;
        }
        ServerLevel level = helper.getLevel();
        Frostfolk farmer = spawn(helper, FolkRole.FARMER, MIDDLE.offset(-3, 0, 0));
        Frostfolk friend = spawn(helper, FolkRole.AXEMAN, MIDDLE.offset(-6, 0, 3));
        farmer.setHome(farmer.blockPosition().offset(-40, 0, 0));
        friend.setHome(friend.blockPosition().offset(-40, 0, 0));
        PondSkater skater = ModEntities.POND_SKATER.get().create(level);
        if (skater == null)
        {
            throw new GameTestAssertException("couldn't make a Pond Skater");
        }
        Vec3 at = helper.absoluteVec(Vec3.atBottomCenterOf(MIDDLE.offset(3, 0, 0)));
        skater.moveTo(at.x, at.y, at.z, 90.0F, 0.0F);
        level.addFreshEntity(skater);
        farmer.hurt(level.damageSources().mobAttack(skater), 1.0F);
        List<Mob> all = List.of(farmer, friend, skater);
        helper.succeedWhen(() ->
        {
            if (farmer.getTarget() != skater || friend.getTarget() != skater)
            {
                helper.fail("hurt by a Pond Skater away from home, the farmer goes for " + farmer.getTarget()
                        + " and his friend for " + friend.getTarget());
            }
            all.forEach(Mob::discard);
        });
    }

    /** A village's villager (its template's {@code VillageFolk} flag) takes the spot it's put on as its home, keeps it
     * through a save, walks back to it, and its Huntsman's and his moose's blows never hurt it. */
    @GameTest(templateNamespace = Dross.MODID, template = ColossusGameTest.ARENA, batch = BATCH, timeoutTicks = TIMEOUT)
    public static void villageFolkKeepToTheirHome(GameTestHelper helper)
    {
        if (ColossusGameTest.waitForArena(helper, FrostfolkGameTest::villageFolkKeepToTheirHome))
        {
            return;
        }
        ServerLevel level = helper.getLevel();
        CompoundTag written = new CompoundTag();
        written.putString("id", Dross.MODID + ":" + FolkRole.FARMER.typeName());
        written.putBoolean("VillageFolk", true);
        Frostfolk folk = EntityType.create(written, level).filter(e -> e instanceof Frostfolk).map(e -> (Frostfolk) e)
                .orElseThrow(() -> new GameTestAssertException("couldn't make a village's farmer from its saved data"));
        Vec3 at = helper.absoluteVec(Vec3.atBottomCenterOf(MIDDLE.offset(5, 0, 5)));
        folk.moveTo(at.x, at.y, at.z, 0.0F, 0.0F);
        level.addFreshEntity(folk);
        Huntsman huntsman = HuntsmanPair.spawn(level, helper.absoluteVec(Vec3.atBottomCenterOf(MIDDLE.offset(-5, 0, -5))), 0.0F);
        helper.runAfterDelay(2, () ->
        {
            BlockPos home = folk.home();
            if (home == null || !home.equals(BlockPos.containing(at)) || !folk.hasRestriction()
                    || folk.getRestrictRadius() != FolkTuning.HOME_RADIUS)
            {
                helper.fail("the village's farmer should take where it stands as its home (home " + home + ", should be "
                        + BlockPos.containing(at) + "; held within " + folk.getRestrictRadius() + ")");
            }
            Frostfolk reloaded = ModEntities.FROSTFOLK.get(FolkRole.FARMER).get().create(level);
            if (reloaded == null)
            {
                throw new GameTestAssertException("couldn't make a farmer");
            }
            reloaded.load(folk.saveWithoutId(new CompoundTag()));
            if (!home.equals(reloaded.home()) || !reloaded.hasRestriction())
            {
                helper.fail("saved and loaded, the farmer's home is " + reloaded.home() + " (it was " + home + ")");
            }
            float health = folk.getHealth();
            boolean byHim = folk.hurt(level.damageSources().mobAttack(huntsman), 5.0F);
            boolean byMoose = huntsman.getVehicle() instanceof Mob moose && folk.hurt(level.damageSources().mobAttack(moose), 5.0F);
            if (byHim || byMoose || folk.getHealth() < health)
            {
                helper.fail("the Huntsman's (or his moose's) blow shouldn't hurt one of the Frostfolk");
            }
            // (the arena is too small for its real reach: held close to home, it walks back from the far side)
            folk.restrictTo(home, 2);
            Vec3 far = helper.absoluteVec(Vec3.atBottomCenterOf(MIDDLE.offset(-5, 0, 5)));
            folk.teleportTo(far.x, far.y, far.z);
            helper.succeedWhen(() ->
            {
                double d = Math.sqrt(folk.distanceToSqr(Vec3.atBottomCenterOf(home)));
                if (d > 3.5D)
                {
                    helper.fail("the farmer should walk back home (" + String.format("%.1f", d) + " blocks off)");
                }
                folk.discard();
                if (huntsman.getVehicle() != null)
                {
                    huntsman.getVehicle().discard();
                }
                huntsman.discard();
            });
        });
    }

    @GameTest(templateNamespace = Dross.MODID, template = ColossusGameTest.ARENA, batch = BATCH, timeoutTicks = TIMEOUT)
    public static void theyTalkUnlessAngry(GameTestHelper helper)
    {
        if (ColossusGameTest.waitForArena(helper, FrostfolkGameTest::theyTalkUnlessAngry))
        {
            return;
        }
        ServerLevel level = helper.getLevel();
        ServerPlayer player = survivalPlayer(helper, "folk_talker", MIDDLE.offset(0, 0, -2));
        Frostfolk elder = spawn(helper, FolkRole.ELDER, MIDDLE);
        try
        {
            player.interactOn(elder, InteractionHand.MAIN_HAND);
            if (elder.talks() != 1 || elder.action() != FolkRole.ELDER.carry.talk)
            {
                throw new GameTestAssertException("right-clicked, the elder should talk (talked " + elder.talks()
                        + " times, playing " + elder.action() + ")");
            }
            elder.hurt(level.damageSources().playerAttack(player), 1.0F);
            elder.tickCount += FolkTuning.TALK_PAUSE;
            player.interactOn(elder, InteractionHand.MAIN_HAND);
            if (elder.talks() != 1)
            {
                throw new GameTestAssertException("angry, the elder shouldn't talk to you");
            }
        }
        finally
        {
            elder.discard();
            ColossusGameTest.leaveAll(List.of(player));
        }
        helper.succeed();
    }

    @GameTest(templateNamespace = Dross.MODID, template = PortalSiteGameTest.EMPTY, batch = "dross_frostfolk_showcase", timeoutTicks = 4000)
    public static void showcaseLinesUpEveryCalling(GameTestHelper helper)
    {
        ServerLevel level = helper.getLevel().getServer().overworld();
        ChunkPos middle = new ChunkPos(SHOWCASE_AT);
        List<ChunkPos> forced = new ArrayList<>();
        for (int dx = -SHOWCASE_CHUNKS; dx <= SHOWCASE_CHUNKS; dx++)
        {
            for (int dz = -SHOWCASE_CHUNKS; dz <= SHOWCASE_CHUNKS; dz++)
            {
                ChunkPos c = new ChunkPos(middle.x + dx, middle.z + dz);
                level.setChunkForced(c.x, c.z, true);
                level.getChunk(c.x, c.z);
                forced.add(c);
            }
        }
        long deadline = net.minecraft.Util.getMillis() + LOAD_WAIT_MILLIS;
        helper.startSequence()
                .thenWaitUntil(() ->
                {
                    // every chunk the showcase stands in, not only the spot's own (the villagers stand a chunk
                    // further on, and a search skips the creatures of a chunk still loading)
                    boolean ready = forced.stream().allMatch(c -> level.areEntitiesLoaded(c.toLong())
                            && level.isPositionEntityTicking(c.getMiddleBlockPosition(SHOWCASE_AT.getY())));
                    if (!ready && net.minecraft.Util.getMillis() < deadline)
                    {
                        helper.fail("its land is still loading");
                    }
                })
                .thenExecute(() ->
                {
                    try
                    {
                        int feet = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, SHOWCASE_AT.getX(), SHOWCASE_AT.getZ());
                        MinecraftServer server = level.getServer();
                        CommandSourceStack source = server.createCommandSourceStack().withLevel(level).withPermission(2)
                                .withPosition(new Vec3(SHOWCASE_AT.getX() + 0.5D, feet, SHOWCASE_AT.getZ() + 0.5D))
                                .withRotation(new Vec2(0.0F, 0.0F)).withSuppressedOutput();
                        // PORT: performPrefixedCommand returns nothing in 1.21; the command's result comes back through a callback
                        int[] result = {0};
                        server.getCommands().performPrefixedCommand(source.withCallback((ok, r) -> result[0] = r), "dross showcase frostfolk");
                        if (result[0] != FolkRole.values().length)
                        {
                            throw new GameTestAssertException("/dross showcase frostfolk didn't line up all "
                                    + FolkRole.values().length + " callings");
                        }
                        List<Frostfolk> first = lined(level);
                        server.getCommands().performPrefixedCommand(source, "dross showcase frostfolk attack");
                        for (Frostfolk folk : first)
                        {
                            expectPlaying(folk, folk.role().shoots() ? FolkAnims.QUICK_SHOT : folk.role().attackAnim());
                        }
                        server.getCommands().performPrefixedCommand(source, "dross showcase frostfolk");
                        List<Frostfolk> second = lined(level);
                        if (first.stream().anyMatch(Frostfolk::isAlive))
                        {
                            throw new GameTestAssertException("running it again should replace the first ones");
                        }
                        second.forEach(Frostfolk::discard);
                    }
                    finally
                    {
                        forced.forEach(c -> level.setChunkForced(c.x, c.z, false));
                    }
                })
                .thenSucceed();
    }

    /** The showcase villagers near the showcase spot: exactly one of each calling, frozen. */
    private static List<Frostfolk> lined(ServerLevel level)
    {
        List<Frostfolk> found = level.getEntitiesOfClass(Frostfolk.class, new AABB(SHOWCASE_AT).inflate(32.0D, 400.0D, 32.0D),
                Frostfolk::isShowcase);
        Set<FolkRole> roles = EnumSet.noneOf(FolkRole.class);
        for (Frostfolk folk : found)
        {
            if (!roles.add(folk.role()) || !folk.isNoAi())
            {
                throw new GameTestAssertException("the showcase should have one frozen " + folk.role().key + ", it has more "
                        + "or it isn't frozen");
            }
        }
        if (roles.size() != FolkRole.values().length)
        {
            throw new GameTestAssertException("the showcase has " + roles + ", not every calling");
        }
        return found;
    }

    private static void expectPlaying(Frostfolk folk, RimefallAnims.Anim anim)
    {
        if (folk.action() != anim)
        {
            throw new GameTestAssertException("the " + folk.role().key + " should play " + anim.name() + ", it plays "
                    + (folk.action() == null ? "nothing" : folk.action().name()));
        }
    }
}
