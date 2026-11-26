package com.reg21meme.dross.command;

import com.mojang.brigadier.context.CommandContext;
import com.mojang.logging.LogUtils;
import com.reg21meme.dross.DrossColors;
import com.reg21meme.dross.boss.ShowcaseOnly;
import com.reg21meme.dross.boss.trickster.TricksterCandidate;
import com.reg21meme.dross.boss.trickster.TricksterDesigns;
import com.reg21meme.dross.registry.ModBlocks;
import com.reg21meme.dross.registry.ModEntities;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.ClickEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.HoverEvent;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CropBlock;
import net.minecraft.world.level.block.FarmBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.slf4j.Logger;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Objects;

/**
 * {@code /dross showcase boss_designs trickster} (test tool, cheats only): builds a dead field in front of you with the
 * trickster candidates on show (the boss area's {@code boss.trickster.TricksterDesigns}, November 26, 2026: designs for
 * Blightwood's coming trickster, the thing that hides in its fields and among copies of itself; round 2: the boss, the
 * Empty Coat, in its versions "5A", "5B"..., then the three regular mobs the user kept, "13", "16" and "18"; frozen
 * models from about 3 to 8 blocks tall), so they can be looked at side by side. Use a flat world (superflat is ideal):
 * the field is about 100 blocks long and 40 wide.
 * <p>
 * The layout, seen from where the command was run:
 * <ul>
 *   <li>a dirt path runs straight ahead, {@link #WALK_HALF} blocks either side of you, through a dead field of
 *       Sporeloam, coarse dirt and podzol;</li>
 *   <li>the groups one after another (the boss, then the regular mobs), each opening with a sign on a hay bale either
 *       side of the path; the candidates stand either side of it in the list's order, taking turns
 *       left and right, each facing the path; one much longer than it is wide ({@link #SIDEWAYS_RATIO}) stands sideways
 *       instead, facing back towards you, so you see it from the side;</li>
 *   <li>by each one, at the path's edge, a hay bale with a sign: its label ("No. 1"), name and mood;</li>
 *   <li>rows of ripe wheat on farmland along both far edges of the field;</li>
 *   <li>the ground is cleared (up to {@link #CLEAR_ABOVE} blocks over the tallest) and made flat.</li>
 * </ul>
 * The chat lists them all, each with a [go] button that puts you on the path facing it (its hover gives the idea).
 * Old candidates within {@link #REMOVE_RADIUS} blocks (X and Z, at any height) are removed first, so running it again
 * replaces the gallery. Right-clicking a candidate shows its label, name and mood and puts its title and idea in the
 * chat; it can't be hurt except by {@code /kill}.
 * <p>
 * It uses the command's position, rotation and dimension, so it also works from the server console and command blocks.
 */
public final class TricksterShowcase
{
    private static final Logger LOGGER = LogUtils.getLogger();

    /** The path reaches this many blocks either side of its middle (it's 5 wide). */
    static final int WALK_HALF = 2;
    /** Blocks between the path's edge and the nearest part of a candidate. */
    private static final double FRONT_GAP = 3.0D;
    /** Blocks between neighbouring candidates along the path. */
    private static final double GAP = 4.0D;
    /** The first candidates start this many blocks ahead of where you stand (after the first group's signs). */
    private static final double START = 5.0D;
    /** The gap between two groups (the next group's signs stand in it). */
    private static final double SECTION_GAP = 10.0D;
    /** The floor reaches this far past the farthest candidate at the sides (the wheat grows in it)... */
    private static final int SIDE_MARGIN = 5;
    /** ...in this many rows of wheat at each far edge... */
    private static final int WHEAT_ROWS = 3;
    /** ...and this far past the last one at the end, and this far behind you. */
    private static final int END_MARGIN = 4;
    private static final int BEHIND = 2;
    /** Air is cleared this many blocks above the tallest candidate. */
    private static final int CLEAR_ABOVE = 3;
    /** A dip in the floor is filled at most this many blocks deep. */
    private static final int MAX_FILL = 4;
    /** A candidate at least this many times longer (front to back) than it is wide stands sideways. */
    static final float SIDEWAYS_RATIO = 1.6F;
    /** Old candidates within this many blocks (X and Z, at any height) are removed first. */
    private static final int REMOVE_RADIUS = 300;
    /** Where a [go] button puts your eyes (blocks above the floor) and how far up or down you may look (degrees). */
    private static final double EYE_HEIGHT = 1.62D;
    private static final float MAX_LOOK_UP = 40.0F;
    /** Floor flags: no neighbour updates (no redstone going off, the wheat stays put), but players see every change. */
    private static final int FLOOR_FLAGS = Block.UPDATE_CLIENTS;
    /** Of every 100 floor blocks (picked by position): this many are coarse dirt, this many podzol, the rest Sporeloam. */
    private static final int COARSE_SHARE = 30;
    private static final int PODZOL_SHARE = 15;

    /** The command that builds the gallery. */
    public static final String COMMAND = "/dross showcase boss_designs trickster";

    /**
     * Where one candidate goes, in the gallery's own frame: {@code along} blocks ahead of the command's spot,
     * {@code lateral} blocks out from the path's middle line to the side of its row.
     *
     * @param left     true for the row on your left
     * @param sideways true if it faces back along the path instead of facing it
     * @param depth    how far out from the path's middle line the candidate reaches (blocks)
     */
    record Slot(TricksterDesigns.Design design, boolean left, boolean sideways, double along, double lateral,
                double depth)
    {
    }

    /** A group's start: its signs stand this many blocks ahead, either side of the path. */
    record Section(String title, double along)
    {
    }

    /** The whole gallery's layout: every slot, the groups, its length and how far each row reaches out. */
    record Layout(List<Slot> slots, List<Section> sections, double length, double leftDepth, double rightDepth)
    {
    }

    /**
     * Lays the candidates out (in the gallery's own frame, so it doesn't depend on where the command is run). Each
     * candidate's extents round its feet are its measured ones ({@code front}, {@code back}, {@code left},
     * {@code right}), turned to the way it faces. They take turns left and right in the list's order; each group starts
     * a new section after a gap.
     */
    static Layout layout(List<TricksterDesigns.Design> designs)
    {
        List<Slot> slots = new ArrayList<>();
        List<Section> sections = new ArrayList<>();
        double[] cursor = {START, START};
        double[] depth = {0.0D, 0.0D};
        String section = null;
        int inSection = 0;
        for (TricksterDesigns.Design d : designs)
        {
            if (!Objects.equals(section, d.group()))
            {
                double at = section == null ? START - 3.0D : Math.max(cursor[0], cursor[1]) - GAP + SECTION_GAP / 2.0D;
                if (section != null)
                {
                    cursor[0] = cursor[1] = Math.max(cursor[0], cursor[1]) - GAP + SECTION_GAP;
                }
                sections.add(new Section(TricksterDesigns.groupTitle(d.group()), at));
                section = d.group();
                inSection = 0;
            }
            boolean left = inSection % 2 == 0;
            inSection++;
            int row = left ? 0 : 1;
            boolean sideways = d.front() + d.back() >= SIDEWAYS_RATIO * (d.left() + d.right());
            // Its extents towards the start, towards the end, towards the path and away from it.
            double towardsStart;
            double towardsEnd;
            double towardsWalk;
            double away;
            if (sideways)
            {
                // Facing back towards the start: its front is towards the start, its own left (right) towards the
                // path in the left (right) row.
                towardsStart = d.front();
                towardsEnd = d.back();
                towardsWalk = left ? d.left() : d.right();
                away = left ? d.right() : d.left();
            }
            else
            {
                // Facing the path: its front is towards the path, its own left towards the end in the left row (and
                // towards the start in the right row).
                towardsWalk = d.front();
                away = d.back();
                towardsEnd = left ? d.left() : d.right();
                towardsStart = left ? d.right() : d.left();
            }
            double along = cursor[row] + towardsStart;
            cursor[row] = along + towardsEnd + GAP;
            double lateral = WALK_HALF + 1 + FRONT_GAP + towardsWalk;
            depth[row] = Math.max(depth[row], lateral + away);
            slots.add(new Slot(d, left, sideways, along, lateral, lateral + away));
        }
        return new Layout(slots, sections, Math.max(cursor[0], cursor[1]) - GAP, depth[0], depth[1]);
    }

    /** Runs {@code /dross showcase boss_designs trickster}. */
    public static int buildGallery(CommandContext<CommandSourceStack> context)
    {
        CommandSourceStack source = context.getSource();
        if (!ShowcaseOnly.tricksterCandidates())
        {
            // (the released jar leaves the showcase-only models out: boss/ShowcaseOnly)
            source.sendFailure(Component.literal("The trickster gallery's models aren't in this build of the mod "
                    + "(they're only in the project, for the dev runs)."));
            return 0;
        }
        ServerLevel level = source.getLevel();
        Vec3 position = source.getPosition();
        Direction look = Direction.fromYRot(source.getRotation().y);
        Direction leftSide = look.getCounterClockWise();
        Direction rightSide = look.getClockWise();
        BlockPos origin = new BlockPos(Mth.floor(position.x), Showcases.groundY(level, position), Mth.floor(position.z));
        Layout layout = layout(TricksterDesigns.ALL);
        float tallest = 0.0F;
        for (TricksterDesigns.Design design : TricksterDesigns.ALL)
        {
            tallest = Math.max(tallest, design.top());
        }

        int removed = removeOld(level, position);
        int leftWide = Mth.ceil(layout.leftDepth()) + SIDE_MARGIN;
        int rightWide = Mth.ceil(layout.rightDepth()) + SIDE_MARGIN;
        int length = Mth.ceil(layout.length()) + END_MARGIN;
        buildFloor(level, origin, look, rightSide, length, leftWide, rightWide, Mth.ceil(tallest) + CLEAR_ABOVE);
        plantWheat(level, origin, look, rightSide, length, leftWide, rightWide);

        BlockState post = Blocks.HAY_BLOCK.defaultBlockState();
        for (Section section : layout.sections())
        {
            for (Direction side : new Direction[] {leftSide, rightSide})
            {
                BlockPos postPos = origin.relative(look, (int) Math.round(section.along())).relative(side, WALK_HALF + 1)
                        .above();
                level.setBlock(postPos, post, Block.UPDATE_ALL);
                level.setBlock(postPos.above(), post, Block.UPDATE_ALL);
                Direction towardsWalk = side.getOpposite();
                Showcases.placeWallSign(level, postPos.above().relative(towardsWalk), towardsWalk, "Trickster",
                        section.title(), "candidates");
            }
        }
        List<TricksterDesigns.Design> failed = new ArrayList<>();
        List<Component> lines = new ArrayList<>();
        String group = null;
        for (Slot slot : layout.slots())
        {
            TricksterDesigns.Design design = slot.design();
            if (!Objects.equals(group, design.group()))
            {
                group = design.group();
                String title = TricksterDesigns.groupTitle(group);
                lines.add(Component.literal(title + ":").withStyle(style -> style
                        .withColor(DrossColors.TRICKSTER_SHOWCASE_BUTTON).withBold(true)));
            }
            Direction side = slot.left() ? leftSide : rightSide;
            Direction towardsWalk = side.getOpposite();
            Direction facing = slot.sideways() ? look.getOpposite() : towardsWalk;
            Vec3 feet = offset(origin, look, side, slot.along(), slot.lateral());
            // The hay bale and its sign at the path's edge, the sign facing the path.
            BlockPos postPos = origin.relative(look, (int) Math.round(slot.along())).relative(side, WALK_HALF + 1).above();
            level.setBlock(postPos, post, Block.UPDATE_ALL);
            if (!Showcases.placeWallSign(level, postPos.relative(towardsWalk), towardsWalk, "No. " + design.label(),
                    design.name(), design.mood()))
            {
                LOGGER.warn("Trickster showcase: couldn't put the sign for No. {} at {}", design.label(),
                        postPos.relative(towardsWalk).toShortString());
            }
            if (TricksterCandidate.spawnShowcase(level, feet, facing.toYRot(), design) == null)
            {
                failed.add(design);
                LOGGER.warn("Trickster showcase: couldn't spawn No. {} ({})", design.label(), design.name());
                lines.add(Component.literal(design.label() + ". " + design.name() + ": couldn't spawn, see the game log"));
                continue;
            }
            lines.add(goLine(slot, origin, look, side));
        }

        int spawned = layout.slots().size() - failed.size();
        LOGGER.info("Trickster showcase: spawned {} of {} for {} in {}, a field {} blocks long from {} looking {}; "
                        + "removed {} old", spawned, layout.slots().size(), source.getTextName(), level.dimension().location(),
                Math.round(layout.length()), origin.toShortString(), look.getName(), removed);
        String removedNote = removed == 0 ? "no old candidates nearby"
                : "removed " + removed + " old candidate" + (removed == 1 ? "" : "s");
        String summary = "Built the trickster field: " + (failed.isEmpty() ? String.valueOf(spawned)
                : spawned + " of " + layout.slots().size()) + " candidates along a path ahead of you, group by group ("
                + String.join(", then ", TricksterDesigns.GROUP_TITLES) + "; " + removedNote + "). Click [go] to stand "
                + "by one:";
        source.sendSuccess(() -> Component.literal(summary), true);
        for (Component line : lines)
        {
            source.sendSuccess(() -> line, false);
        }
        source.sendSuccess(() -> Component.literal("Hover over [go] or right-click a model to read its idea; try it at night "
                + "too (/time set night)."), false);
        return spawned;
    }

    /** A point in the gallery's frame as a world position on the floor (feet height). */
    private static Vec3 offset(BlockPos origin, Direction look, Direction side, double along, double lateral)
    {
        return new Vec3(origin.getX() + 0.5D + look.getStepX() * along + side.getStepX() * lateral,
                origin.getY() + 1.0D,
                origin.getZ() + 0.5D + look.getStepZ() * along + side.getStepZ() * lateral);
    }

    /** "[go] 1. Name, its title (mood), X tall": the button stands you on the far side of the path, looking at it. */
    private static Component goLine(Slot slot, BlockPos origin, Direction look, Direction side)
    {
        TricksterDesigns.Design design = slot.design();
        Vec3 stand = offset(origin, look, side, slot.along(), -WALK_HALF);
        double distance = slot.lateral() + WALK_HALF;
        float pitch = (float) -Math.toDegrees(Math.atan2(design.top() * 0.5D - EYE_HEIGHT, distance));
        pitch = Mth.clamp(pitch, -MAX_LOOK_UP, 10.0F);
        String command = String.format(Locale.ROOT, "/tp @s %.2f %.2f %.2f %.1f %.1f", stand.x, stand.y, stand.z,
                side.toYRot(), pitch);
        MutableComponent line = Component.literal("[go]").withStyle(style -> style
                .withColor(DrossColors.TRICKSTER_SHOWCASE_BUTTON)
                .withClickEvent(new ClickEvent(ClickEvent.Action.RUN_COMMAND, command))
                .withHoverEvent(new HoverEvent(HoverEvent.Action.SHOW_TEXT,
                        Component.literal("No. " + design.label() + " " + design.name() + ", " + design.title() + "\n"
                                + design.blurb()))));
        String text = String.format(Locale.ROOT, " %s. %s, %s (%s), %.1f blocks tall", design.label(), design.name(),
                design.title(), design.mood(), design.top());
        return line.append(Component.literal(text));
    }

    /** The field's ground at one spot (picked by position, so it's the same every run). */
    private static BlockState ground(BlockPos pos)
    {
        int roll = Math.floorMod((int) (Mth.getSeed(pos.getX(), 0, pos.getZ()) >> 8), 100);
        if (roll < COARSE_SHARE)
        {
            return Blocks.COARSE_DIRT.defaultBlockState();
        }
        if (roll < COARSE_SHARE + PODZOL_SHARE)
        {
            return Blocks.PODZOL.defaultBlockState();
        }
        return ModBlocks.SPORELOAM.get().defaultBlockState();
    }

    /**
     * The gallery's floor: cleared {@code clear} blocks up, the dead field's ground, the dirt path down the middle, dips
     * under it filled with dirt.
     *
     * @param length    blocks ahead of the command's spot it reaches
     * @param leftWide  blocks out to the left of the path's middle line
     * @param rightWide blocks out to the right
     */
    private static void buildFloor(ServerLevel level, BlockPos origin, Direction look, Direction right, int length,
                                   int leftWide, int rightWide, int clear)
    {
        BlockState air = Blocks.AIR.defaultBlockState();
        BlockState path = Blocks.DIRT_PATH.defaultBlockState();
        BlockState dirt = Blocks.DIRT.defaultBlockState();
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int ahead = -BEHIND; ahead <= length; ahead++)
        {
            for (int side = -leftWide; side <= rightWide; side++)
            {
                BlockPos groundPos = origin.relative(look, ahead).relative(right, side);
                for (int dy = 1; dy <= clear; dy++)
                {
                    if (!level.getBlockState(pos.setWithOffset(groundPos, 0, dy, 0)).isAir())
                    {
                        level.setBlock(pos, air, FLOOR_FLAGS);
                    }
                }
                level.setBlock(groundPos, Math.abs(side) <= WALK_HALF ? path : ground(groundPos), FLOOR_FLAGS);
                for (int dy = 1; dy <= MAX_FILL; dy++)
                {
                    if (Showcases.isSolidGround(level, pos.setWithOffset(groundPos, 0, -dy, 0)))
                    {
                        break;
                    }
                    level.setBlock(pos, dirt, FLOOR_FLAGS);
                }
            }
        }
    }

    /** Rows of ripe wheat on wet farmland along both far edges of the field (the last {@link #WHEAT_ROWS} rows). */
    private static void plantWheat(ServerLevel level, BlockPos origin, Direction look, Direction right, int length,
                                   int leftWide, int rightWide)
    {
        BlockState farmland = Blocks.FARMLAND.defaultBlockState().setValue(FarmBlock.MOISTURE, FarmBlock.MAX_MOISTURE);
        BlockState wheat = ((CropBlock) Blocks.WHEAT).getStateForAge(((CropBlock) Blocks.WHEAT).getMaxAge());
        for (int ahead = 0; ahead <= length - 1; ahead++)
        {
            for (int k = 0; k < WHEAT_ROWS; k++)
            {
                for (int side : new int[] {-leftWide + k, rightWide - k})
                {
                    BlockPos groundPos = origin.relative(look, ahead).relative(right, side);
                    level.setBlock(groundPos, farmland, FLOOR_FLAGS);
                    level.setBlock(groundPos.above(), wheat, FLOOR_FLAGS);
                }
            }
        }
    }

    /** The candidates loaded within {@link #REMOVE_RADIUS} blocks (X and Z, at any height). */
    static List<TricksterCandidate> nearby(ServerLevel level, Vec3 position)
    {
        AABB area = Showcases.columnsAround(level, position, REMOVE_RADIUS);
        return level.getEntities(ModEntities.TRICKSTER_CANDIDATE.get(), area, candidate -> true);
    }

    private static int removeOld(ServerLevel level, Vec3 position)
    {
        List<TricksterCandidate> old = nearby(level, position);
        for (TricksterCandidate candidate : old)
        {
            candidate.discard();
        }
        return old.size();
    }

    private TricksterShowcase() {}
}
