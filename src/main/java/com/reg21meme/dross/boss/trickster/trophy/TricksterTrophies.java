package com.reg21meme.dross.boss.trickster.trophy;

import com.reg21meme.dross.boss.trophy.TrophyRewards;
import com.reg21meme.dross.registry.ModBlocks;
import com.reg21meme.dross.registry.ModItems;
import net.minecraft.core.Direction;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.List;

/**
 * The Lord of the Flock trophies: the five designs of a 1x1x1 decorative block ({@code dross:trickster_trophy}), each a
 * miniature scene of him (his own models, baked still: {@code tools/trickster/trophy_game.py}). Fifteen candidates were
 * made (December 19, 2026, {@code tools/trickster/trophies.py}), and the user picked five (candidates 1, 3, 12, 13 and
 * 14), numbered in the order of his fight:
 * <ol>
 *   <li>Hanging Asleep: dormant on his post over the dead corn, his glow out (candidate 3)</li>
 *   <li>Tornado of Crows: laughing at the heart of a funnel of his crows (candidate 1)</li>
 *   <li>The Split: the Last Laugh, eight of him in a ring, all facing out (candidate 12)</li>
 *   <li>The Fallen Coat: his death, the coat in a heap under his broken post, crows pecking at it (candidate 13)</li>
 *   <li>The Harvest: rotten gourds heaped on the dead field, a scythe upright, crows on watch (candidate 14)</li>
 * </ol>
 * Right-clicking a placed trophy turns it to the next design ({@link #next}). The names are lang keys; the shapes come
 * from {@link TricksterTrophyModels}. Beating him gives each victor {@link #DROP_DESIGN}
 * ({@link #giveTo}, the shared {@link TrophyRewards}).
 */
public final class TricksterTrophies
{
    // ---------------------------------------------------------------- the block

    /** How long it takes to break (wool is 0.8): any tool, or a bare hand, breaks it in about a second and it drops itself. */
    public static final float HARDNESS = 0.8F;
    /** Explosions can't break it (obsidian is 1200). */
    public static final float BLAST_RESISTANCE = 1200.0F;

    // ---------------------------------------------------------------- changing its pose (right-click)

    /**
     * Right-clicking a placed trophy turns it to the next design (1, 2 ... 5, then 1 again), with a quiet click and a
     * dry rustle of corn. Players who can't build there (adventure mode) can't change it, so a map maker's display
     * stays as it is. This is the volume of the click (vanilla's stone button).
     */
    public static final float CYCLE_CLICK_VOLUME = 0.4F;
    /** Pitch of the click (1 is normal; a little lower, softer). */
    public static final float CYCLE_CLICK_PITCH = 0.7F;
    /** Volume of the rustle of dead corn under the click. */
    public static final float CYCLE_RUSTLE_VOLUME = 0.6F;
    /** Pitch of that crackle. */
    public static final float CYCLE_RUSTLE_PITCH = 1.1F;
    /** Specks of his green in the little puff it gives off. */
    public static final int CYCLE_DUST_COUNT = 8;
    /** Size of each speck (vanilla redstone dust is 1). */
    public static final float CYCLE_DUST_SIZE = 0.7F;
    /** How far the puff spreads round the figure (blocks, each way). */
    public static final double CYCLE_PUFF_SPREAD = 0.25D;
    /** How high in the block the puff's middle is (blocks above its floor). */
    public static final double CYCLE_PUFF_HEIGHT = 0.4D;

    /** The design each player who helped beat him gets (1: Hanging Asleep); any trophy turns to any pose. */
    public static final int DROP_DESIGN = 1;

    /** Lang keys: a design's name is this plus its number; the tooltip line is "No. 1: Guardian of the Nest"; and the hint. */
    public static final String NAME_KEY = "block.dross.trickster_trophy.design_";
    public static final String TOOLTIP_KEY = "block.dross.trickster_trophy.tooltip";
    public static final String HINT_KEY = "block.dross.trickster_trophy.hint";
    /** The item tag vanilla uses to give a placed block its properties (and loot tables' copy_state fills in). */
    private static final String BLOCK_STATE_TAG = BlockItem.BLOCK_STATE_TAG;

    /**
     * One trophy design.
     *
     * @param number its number (1 to {@link #count()})
     * @param model  its generated shape: outline, glow, light, layers
     */
    public record Design(int number, TricksterTrophyModels.Model model)
    {
        /** Its lang key (the name: "Hanging Asleep"). */
        public String nameKey()
        {
            return NAME_KEY + this.number;
        }

        /** Its name, for signs and chat. */
        public Component displayName()
        {
            return Component.translatable(this.nameKey());
        }

        /** A word or two about it, for the showcase sign ("Asleep on his post"...). */
        public String look()
        {
            return this.model.look();
        }

        /** The block placed with this design, the figure facing {@code facing} (a horizontal direction). */
        public BlockState blockState(Direction facing)
        {
            Direction horizontal = facing.getAxis().isHorizontal() ? facing : Direction.NORTH;
            return ModBlocks.TRICKSTER_TROPHY.get().defaultBlockState()
                    .setValue(TricksterTrophyBlock.FACING, horizontal)
                    .setValue(TricksterTrophyBlock.DESIGN, this.number);
        }

        /** One trophy item of this design. */
        public ItemStack stack()
        {
            ItemStack stack = new ItemStack(ModItems.TRICKSTER_TROPHY.get());
            CompoundTag state = new CompoundTag();
            state.putString(TricksterTrophyBlock.DESIGN.getName(), Integer.toString(this.number));
            stack.getOrCreateTag().put(BLOCK_STATE_TAG, state);
            return stack;
        }

    }

    /** Every design, in order (design 1 first). */
    public static final List<Design> DESIGNS;

    static
    {
        List<Design> designs = new ArrayList<>();
        for (TricksterTrophyModels.Model model : TricksterTrophyModels.ALL)
        {
            designs.add(new Design(model.number(), model));
        }
        DESIGNS = List.copyOf(designs);
    }

    private TricksterTrophies()
    {
    }

    /** How many designs there are (5). */
    public static int count()
    {
        return DESIGNS.size();
    }

    /** The design with this number (an unknown number gives design 1). */
    public static Design get(int number)
    {
        return number >= 1 && number <= DESIGNS.size() ? DESIGNS.get(number - 1) : DESIGNS.get(0);
    }

    /** The design after {@code number} when a trophy is right-clicked: 1, 2 ... 5, then 1 again. */
    public static int next(int number)
    {
        return get(number).number() % count() + 1;
    }

    /** The design of a trophy item (design 1 if it doesn't say, for example from {@code /give}). */
    public static int designOf(ItemStack stack)
    {
        CompoundTag tag = stack.getTag();
        if (tag == null || !tag.contains(BLOCK_STATE_TAG))
        {
            return 1;
        }
        String value = tag.getCompound(BLOCK_STATE_TAG).getString(TricksterTrophyBlock.DESIGN.getName());
        try
        {
            return get(Integer.parseInt(value)).number();
        }
        catch (NumberFormatException e)
        {
            return 1;
        }
    }

    /** One trophy item of design {@code number}. */
    public static ItemStack stack(int number)
    {
        return get(number).stack();
    }

    /**
     * The fight's reward: one trophy of design {@code number} for this player, straight into their inventory; with a full
     * inventory dropped a block in front of them, and for a dead player where they died; a dropped one is theirs alone
     * and can't be destroyed ({@link TrophyRewards#giveTo}, shared with the other bosses).
     *
     * @return the dropped item, or null when it went into their inventory
     */
    @Nullable
    public static ItemEntity giveTo(ServerPlayer player, int number)
    {
        return TrophyRewards.giveTo(player, stack(number));
    }
}
