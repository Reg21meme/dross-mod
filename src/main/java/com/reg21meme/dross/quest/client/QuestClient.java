package com.reg21meme.dross.quest.client;

import com.reg21meme.dross.quest.ReadableItem;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.inventory.BookViewScreen;
import net.minecraft.nbt.ListTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;

import java.util.ArrayList;
import java.util.List;

/** Client-only quest code: opening the book screen for the Weathered Letter and the Dross Guide Book. */
public final class QuestClient
{
    private QuestClient() {}

    /** Opens the vanilla book screen showing the pages stored in this item. */
    public static void openBook(ItemStack stack)
    {
        // PORT: 1.21's BookViewScreen.BookAccess is a record of pages (it was an interface).
        Minecraft.getInstance().setScreen(new BookViewScreen(new BookViewScreen.BookAccess(pages(stack))));
    }

    /** Reads the pages (JSON text components) from the item. */
    private static List<Component> pages(ItemStack stack)
    {
        List<Component> pages = new ArrayList<>();
        ListTag list = ReadableItem.pageList(stack);
        for (int i = 0; i < list.size(); i++)
        {
            pages.add(ReadableItem.parsePage(list.getString(i)));
        }
        if (pages.isEmpty())
        {
            // Not written yet (it gets its text a moment after it lands in an inventory).
            pages.add(Component.translatable("book.dross.blank"));
        }
        return pages;
    }
}
