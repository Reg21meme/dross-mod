package com.reg21meme.dross.command;

import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.logging.LogUtils;
import com.reg21meme.dross.DrossColors;
import com.reg21meme.dross.boss.trickster.PlagueCrow;
import com.reg21meme.dross.boss.trickster.Trickster;
import com.reg21meme.dross.boss.trickster.TricksterAnims;
import com.reg21meme.dross.boss.trickster.TricksterBody;
import com.reg21meme.dross.registry.ModBlocks;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.ClickEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.HoverEvent;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.slf4j.Logger;

import java.util.List;

/**
 * Two test showcases (cheats only) for the Lord of the Flock (the boss area's {@code boss/trickster}):
 * <ul>
 *   <li>{@code /dross showcase boss_animations trickster}: him frozen 9 blocks in front of you on a patch of Sporeloam,
 *       facing you, a hay bale and a sign before him; {@code ... trickster <animation>} (chat buttons) plays one of his
 *       animations ({@link TricksterBody#ANIMS}) with its sounds on every showcase one within {@link #RADIUS} blocks
 *       (sending his crows hides each at its moment; dying, they scatter). Right-click: his next animation; sneak +
 *       right-click: his death.</li>
 *   <li>{@code /dross showcase boss_animations trickster row} (the user, December 17, 2026: "in a row is all of his
 *       animations being played on a loop"): a copy of him for every animation, in rows of {@link #ROW_SIZE} in front
 *       of you facing you, each with a hay bale and a sign naming its animation, each playing its own animation over
 *       and over (quietly: right-click one to see it again with its sounds). The animation buttons still play on all of
 *       them, then each goes back to its own.</li>
 *   <li>{@code /dross showcase crows}: three Plague Crows frozen on hay bales in front of you, facing you, a sign
 *       before them; {@code ... crows <animation>} plays one of the crow's animations ({@link PlagueCrow#ANIMS}) on every
 *       showcase crow near; right-click one: its next.</li>
 * </ul>
 * Running either again replaces it. They can't be hurt except by {@code /kill}.
 */
public final class TricksterAnimShowcase
{
    private static final Logger LOGGER = LogUtils.getLogger();

    public static final String BOSS_COMMAND = "/dross showcase boss_animations trickster";
    public static final String CROW_COMMAND = "/dross showcase crows";
    private static final int AHEAD = 9;
    private static final int CROW_AHEAD = 5;
    private static final int CROW_SPACING = 2;
    private static final int FLOOR_SIDE = 6;
    private static final int FLOOR_BEHIND = 6;
    private static final int CLEAR_HEIGHT = 10;
    private static final int MAX_FILL = 4;
    static final int RADIUS = 64;
    /** The animation row: copies a row, blocks between copies across, blocks between rows. */
    private static final int ROW_SIZE = 10;
    private static final int ROW_ACROSS = 7;
    private static final int ROW_DEPTH = 12;

    private TricksterAnimShowcase() {}

    /** {@code boss_animations trickster} and its animations' literals. */
    public static LiteralArgumentBuilder<CommandSourceStack> bossCommand()
    {
        LiteralArgumentBuilder<CommandSourceStack> node = Commands.literal("trickster")
                .executes(c -> spawnBoss(c.getSource()))
                .then(Commands.literal("row").executes(c -> spawnRow(c.getSource())));
        for (TricksterAnims.Anim a : TricksterBody.ANIMS)
        {
            node.then(Commands.literal(a.name()).executes(c -> playBoss(c.getSource(), a.name())));
        }
        return node;
    }

    /** {@code crows} and its animations' literals. */
    public static LiteralArgumentBuilder<CommandSourceStack> crowCommand()
    {
        LiteralArgumentBuilder<CommandSourceStack> node = Commands.literal("crows").executes(c -> spawnCrows(c.getSource()));
        for (TricksterAnims.Anim a : PlagueCrow.ANIMS)
        {
            node.then(Commands.literal(a.name()).executes(c -> playCrows(c.getSource(), a.name())));
        }
        return node;
    }

    // ---------------------------------------------------------------- him

    public static int spawnBoss(CommandSourceStack source)
    {
        ServerLevel level = source.getLevel();
        Vec3 position = source.getPosition();
        Direction look = Direction.fromYRot(source.getRotation().y);
        Direction right = look.getClockWise();
        BlockPos origin = new BlockPos(Mth.floor(position.x), Showcases.groundY(level, position), Mth.floor(position.z));
        int removed = remove(level, position, true);
        floor(level, origin, look, right, AHEAD + FLOOR_BEHIND);
        BlockPos ground = origin.relative(look, AHEAD);
        BlockPos bale = ground.relative(look.getOpposite(), 4).above();
        level.setBlock(bale, Blocks.HAY_BLOCK.defaultBlockState(), Block.UPDATE_ALL);
        Showcases.placeWallSign(level, bale.relative(look.getOpposite()), look.getOpposite(), "Lord of the", "Flock",
                "the fight's", "animations");
        Trickster boss = Trickster.spawnShowcase(level, Vec3.atBottomCenterOf(ground.above()), look.getOpposite().toYRot());
        if (boss == null)
        {
            source.sendFailure(Component.literal("Couldn't spawn the Lord of the Flock here."));
            return 0;
        }
        LOGGER.info("Lord of the Flock animation showcase for {} (removed {} old)", source.getTextName(), removed);
        source.sendSuccess(() -> Component.literal("The Lord of the Flock, frozen in front of you"
                + (removed == 0 ? "" : " (removed the old one)") + ". Click an animation:"), true);
        source.sendSuccess(() -> buttons(BOSS_COMMAND, TricksterBody.ANIMS), false);
        source.sendSuccess(() -> Component.literal("Or right-click him for his next animation (sneak: his death)."), false);
        return 1;
    }

    /** Every animation at once: a copy of him for each, in rows, each playing its own animation over and over. */
    public static int spawnRow(CommandSourceStack source)
    {
        ServerLevel level = source.getLevel();
        Vec3 position = source.getPosition();
        Direction look = Direction.fromYRot(source.getRotation().y);
        Direction right = look.getClockWise();
        BlockPos origin = new BlockPos(Mth.floor(position.x), Showcases.groundY(level, position), Mth.floor(position.z));
        int removed = remove(level, position, true);
        List<TricksterAnims.Anim> anims = TricksterBody.ANIMS;
        int rows = (anims.size() + ROW_SIZE - 1) / ROW_SIZE;
        int halfWidth = (ROW_SIZE - 1) * ROW_ACROSS / 2 + FLOOR_SIDE;
        int depth = AHEAD + (rows - 1) * ROW_DEPTH + FLOOR_BEHIND;
        Showcases.clearFloor(level, origin, look, right, -halfWidth, halfWidth, depth, CLEAR_HEIGHT, MAX_FILL);
        BlockState loam = ModBlocks.SPORELOAM.get().defaultBlockState();
        for (int across = -halfWidth; across <= halfWidth; across++)
        {
            for (int along = 1; along <= depth; along++)
            {
                level.setBlock(origin.relative(look, along).relative(right, across), loam, Block.UPDATE_CLIENTS);
            }
        }
        int spawned = 0;
        for (int n = 0; n < anims.size(); n++)
        {
            TricksterAnims.Anim a = anims.get(n);
            int row = n / ROW_SIZE;
            int inRow = Math.min(ROW_SIZE, anims.size() - row * ROW_SIZE);
            int across = (int) Math.round(((n % ROW_SIZE) - (inRow - 1) / 2.0D) * ROW_ACROSS);
            BlockPos ground = origin.relative(look, AHEAD + row * ROW_DEPTH).relative(right, across);
            BlockPos bale = ground.relative(look.getOpposite(), 4).above();
            level.setBlock(bale, Blocks.HAY_BLOCK.defaultBlockState(), Block.UPDATE_ALL);
            Showcases.placeWallSign(level, bale.relative(look.getOpposite()), look.getOpposite(), "No. " + (n + 1),
                    a.name().replace('_', ' '), String.format(java.util.Locale.ROOT, "%.1f s", a.seconds()),
                    a.loop() ? "(loops)" : "");
            Trickster boss = Trickster.spawnShowcase(level, Vec3.atBottomCenterOf(ground.above()), look.getOpposite().toYRot());
            if (boss != null)
            {
                boss.loopShowcase(a.name());
                spawned++;
            }
        }
        int count = spawned;
        LOGGER.info("Lord of the Flock animation row for {}: {} copies (removed {} old)", source.getTextName(), count, removed);
        source.sendSuccess(() -> Component.literal("The Lord of the Flock's " + count + " animations in rows in front of you,"
                + " each playing over and over" + (removed == 0 ? "" : " (removed the old ones)")
                + ". They're quiet: right-click one to see its animation again with its sounds."), true);
        source.sendSuccess(() -> Component.literal("These buttons play on all of them, then each goes back to its own:"), false);
        source.sendSuccess(() -> buttons(BOSS_COMMAND, anims), false);
        return count;
    }

    public static int playBoss(CommandSourceStack source, String animation)
    {
        List<Entity> found = nearby(source.getLevel(), source.getPosition(), true);
        if (found.isEmpty())
        {
            source.sendFailure(Component.literal("No showcase Lord of the Flock within " + RADIUS + " blocks. Spawn one with "
                    + BOSS_COMMAND + "."));
            return 0;
        }
        found.forEach(e -> ((Trickster) e).playShowcase(animation));
        source.sendSuccess(() -> Component.literal("Lord of the Flock: " + animation), false);
        return found.size();
    }

    // ---------------------------------------------------------------- his crows

    public static int spawnCrows(CommandSourceStack source)
    {
        ServerLevel level = source.getLevel();
        Vec3 position = source.getPosition();
        Direction look = Direction.fromYRot(source.getRotation().y);
        Direction right = look.getClockWise();
        BlockPos origin = new BlockPos(Mth.floor(position.x), Showcases.groundY(level, position), Mth.floor(position.z));
        int removed = remove(level, position, false);
        floor(level, origin, look, right, CROW_AHEAD + FLOOR_BEHIND);
        int count = 0;
        // two from anywhere but Blightwood (glowing purple eyes) on the left, two of Blightwood's own (oily green) on
        // the right: only their eyes differ
        for (int i : new int[] {-3, -1, 1, 3})
        {
            BlockPos bale = origin.relative(look, CROW_AHEAD).relative(right, i * CROW_SPACING / 2).above();
            level.setBlock(bale, Blocks.HAY_BLOCK.defaultBlockState(), Block.UPDATE_ALL);
            if (PlagueCrow.spawnShowcase(level, Vec3.atBottomCenterOf(bale.above()), look.getOpposite().toYRot(), i > 0)
                    != null)
            {
                count++;
            }
        }
        BlockPos red = origin.relative(look, CROW_AHEAD - 2).relative(right, -2).above();
        level.setBlock(red, Blocks.HAY_BLOCK.defaultBlockState(), Block.UPDATE_ALL);
        Showcases.placeWallSign(level, red.relative(look.getOpposite()), look.getOpposite(), "Plague Crow", "from anywhere",
                "else:", "purple eyes");
        BlockPos blight = origin.relative(look, CROW_AHEAD - 2).relative(right, 2).above();
        level.setBlock(blight, Blocks.HAY_BLOCK.defaultBlockState(), Block.UPDATE_ALL);
        Showcases.placeWallSign(level, blight.relative(look.getOpposite()), look.getOpposite(), "Plague Crow", "of Blightwood:",
                "oily green", "eyes");
        int spawned = count;
        source.sendSuccess(() -> Component.literal("Spawned " + spawned + " Plague Crows in front of you"
                + (removed == 0 ? "" : " (removed " + removed + " old)") + ". Click an animation:"), true);
        source.sendSuccess(() -> buttons(CROW_COMMAND, PlagueCrow.ANIMS), false);
        return spawned;
    }

    public static int playCrows(CommandSourceStack source, String animation)
    {
        List<Entity> found = nearby(source.getLevel(), source.getPosition(), false);
        if (found.isEmpty())
        {
            source.sendFailure(Component.literal("No showcase Plague Crows within " + RADIUS + " blocks. Spawn them with "
                    + CROW_COMMAND + "."));
            return 0;
        }
        found.forEach(e -> ((PlagueCrow) e).playShowcase(animation));
        int n = found.size();
        source.sendSuccess(() -> Component.literal(n + " Plague Crow" + (n == 1 ? "" : "s") + ": " + animation), false);
        return n;
    }

    // ---------------------------------------------------------------- shared

    private static void floor(ServerLevel level, BlockPos origin, Direction look, Direction right, int depth)
    {
        Showcases.clearFloor(level, origin, look, right, -FLOOR_SIDE, FLOOR_SIDE, depth, CLEAR_HEIGHT, MAX_FILL);
        BlockState loam = ModBlocks.SPORELOAM.get().defaultBlockState();
        for (int across = -FLOOR_SIDE; across <= FLOOR_SIDE; across++)
        {
            for (int along = 1; along <= depth; along++)
            {
                level.setBlock(origin.relative(look, along).relative(right, across), loam, Block.UPDATE_CLIENTS);
            }
        }
    }

    private static Component buttons(String command, List<TricksterAnims.Anim> anims)
    {
        MutableComponent line = Component.literal("");
        for (TricksterAnims.Anim a : anims)
        {
            String run = command + " " + a.name();
            line.append(Component.literal("[" + a.name() + "]").withStyle(style -> style
                    .withColor(DrossColors.TRICKSTER_SHOWCASE_BUTTON)
                    .withClickEvent(new ClickEvent(ClickEvent.Action.RUN_COMMAND, run))
                    .withHoverEvent(new HoverEvent(HoverEvent.Action.SHOW_TEXT, Component.literal(
                            String.format(java.util.Locale.ROOT, "%.1f s%s\n%s", a.seconds(), a.loop() ? ", loops" : "", run))))));
            line.append(" ");
        }
        return line;
    }

    static List<Entity> nearby(ServerLevel level, Vec3 position, boolean boss)
    {
        return level.getEntities((Entity) null, Showcases.columnsAround(level, position, RADIUS),
                e -> boss ? e instanceof Trickster t && t.isShowcase() : e instanceof PlagueCrow c && c.isShowcase());
    }

    private static int remove(ServerLevel level, Vec3 position, boolean boss)
    {
        List<Entity> old = nearby(level, position, boss);
        old.forEach(Entity::discard);
        return old.size();
    }
}
