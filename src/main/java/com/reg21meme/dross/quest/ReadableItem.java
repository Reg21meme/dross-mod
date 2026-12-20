package com.reg21meme.dross.quest;

import com.reg21meme.dross.DrossColors;
import com.reg21meme.dross.quest.client.QuestClient;
import net.minecraft.core.RegistryAccess;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.StringTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.stats.Stats;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.level.Level;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.DistExecutor;
import org.jetbrains.annotations.Nullable;

import java.util.List;

/**
 * An item you can read like a written book: right-click opens the vanilla book screen.
 * Its pages are stored in the item's tag under {@value #PAGES_TAG}, as a list of JSON text components
 * (the same format as a written book's pages). The pages use lang keys, so the text can be edited in
 * {@code en_us.json} without touching code.
 */
public abstract class ReadableItem extends Item
{
    /** The item tag that holds the pages. */
    public static final String PAGES_TAG = "pages";

    protected ReadableItem(Properties properties)
    {
        super(properties);
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand)
    {
        ItemStack stack = player.getItemInHand(hand);
        if (level.isClientSide)
        {
            // The book screen only exists on the client; this keeps it out of the server.
            DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> QuestClient.openBook(stack));
        }
        player.awardStat(Stats.ITEM_USED.get(this));
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide());
    }

    @Override
    public void appendHoverText(ItemStack stack, Item.TooltipContext context, List<Component> tooltip, TooltipFlag flag)
    {
        tooltip.add(Component.translatable("tooltip.dross.readable").withStyle(DrossColors.READABLE_TOOLTIP));
    }

    /** True if the stack has pages written in it. */
    public static boolean hasPages(ItemStack stack)
    {
        return !pageList(stack).isEmpty();
    }

    /**
     * The stack's pages as stored: a list of JSON text components (empty if none). Read only, don't change it.
     */
    // PORT: 1.21 items have no NBT tag; the pages live in the item's custom data (DataComponents.CUSTOM_DATA), under
    // the same "pages" key and in the same format.
    public static ListTag pageList(ItemStack stack)
    {
        CustomData data = stack.get(DataComponents.CUSTOM_DATA);
        if (data == null)
        {
            return new ListTag();
        }
        CompoundTag tag = data.getUnsafe();
        return tag.contains(PAGES_TAG, Tag.TAG_LIST) ? tag.getList(PAGES_TAG, Tag.TAG_STRING) : new ListTag();
    }

    /** A stored page's JSON as text (a page that isn't JSON comes back as plain text). */
    public static Component parsePage(String json)
    {
        try
        {
            Component component = Component.Serializer.fromJson(json, RegistryAccess.EMPTY);
            if (component != null)
            {
                return component;
            }
        }
        catch (Exception ignored)
        {
            // Not JSON: plain text below.
        }
        return Component.literal(json);
    }

    /** Writes these pages into the stack (replacing any old ones). */
    public static void setPages(ItemStack stack, List<Component> pages)
    {
        ListTag list = new ListTag();
        for (Component page : pages)
        {
            // PORT: 1.21's JSON writer wants the registries; the pages are plain (translated) text, which needs none.
            list.add(StringTag.valueOf(Component.Serializer.toJson(page, RegistryAccess.EMPTY)));
        }
        CustomData.update(DataComponents.CUSTOM_DATA, stack, tag -> tag.put(PAGES_TAG, list));
    }
}
