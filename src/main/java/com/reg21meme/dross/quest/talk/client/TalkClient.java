package com.reg21meme.dross.quest.talk.client;

import com.reg21meme.dross.quest.talk.TalkPage;
import com.reg21meme.dross.quest.talk.TalkReplyMessage;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;
import net.neoforged.neoforge.network.PacketDistributor;

/** The talk screen's client side: a page from the server opens or updates {@link TalkScreen}; answers go back. */
public final class TalkClient
{
    private TalkClient() {}

    /**
     * An NPC talks to us: the screen types the new line if it's open on that NPC, else opens with the page. A line that
     * comes while another screen is open (the inventory, say: the Trader's ruin worked out a moment late) goes to chat.
     */
    public static void show(TalkPage page)
    {
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.screen instanceof TalkScreen talk && talk.entityId() == page.entityId() && !talk.isClosing())
        {
            talk.update(page);
        }
        else if (minecraft.screen == null || minecraft.screen instanceof TalkScreen)
        {
            minecraft.setScreen(new TalkScreen(page));
        }
        else
        {
            minecraft.gui.getChat().addMessage(Component.translatable("chat.type.text", page.name(), page.line()));
        }
    }

    /** Tells the server what we said to this NPC (quest/talk/Talk's NEXT, TRADE, LISTEN, BYE). */
    static void reply(int entityId, String reply)
    {
        if (Minecraft.getInstance().getConnection() != null)
        {
            PacketDistributor.sendToServer(new TalkReplyMessage(entityId, reply));
        }
    }
}
