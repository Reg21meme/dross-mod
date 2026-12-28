package com.reg21meme.dross.quest.talk;

import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.ComponentSerialization;
import net.minecraft.network.codec.StreamCodec;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

/**
 * One page of the talk screen (quest/talk/client/TalkScreen, the user's pick, design 22): who's talking, what they say
 * and what you can say back, and the quest they have for you, if any. Built on the server for any NPC and sent in a
 * {@link TalkPageMessage}; the screen opens with it, or types it out if it's already open on that NPC.
 *
 * @param entityId the NPC (the screen draws its own model as the face)
 * @param name     its name, on the banner
 * @param title    the line under its name ("Survivor of the Dross · The Hub")
 * @param line     what it says now, typed out letter by letter
 * @param replies  what you can say back, in order (the number keys pick them)
 * @param quest    its quest for you, behind the Quests tab (empty: no tab)
 */
public record TalkPage(int entityId, Component name, Component title, Component line, List<Reply> replies, Optional<Quest> quest)
{
    /** The most replies a page carries (the column holds four comfortably). */
    public static final int MAX_REPLIES = 6;
    /** The longest reply id. */
    public static final int MAX_ID = 32;

    /** What clicking a reply does. */
    public enum Kind
    {
        /** Asks the server: the NPC's next quest line, your answer to its question, its shop ({@link Reply#id}). */
        SERVER,
        /** Answered on the spot: the NPC says {@link Reply#answer}; nothing changes on the server. */
        LOCAL,
        /** "Goodbye.": closes the screen. */
        CLOSE
    }

    /**
     * One thing you can say.
     *
     * @param kind   what clicking it does
     * @param id     for {@link Kind#SERVER}, what the server is asked ({@link Talk#NEXT}, {@link Talk#TRADE}); else ""
     * @param label  what the button says
     * @param answer for {@link Kind#LOCAL}, what the NPC says back; else empty
     */
    public record Reply(Kind kind, String id, Component label, Component answer) {}

    /**
     * A quest, behind the Quests tab.
     *
     * @param name   its name ("The Forest Giants")
     * @param text   what to do ("Bring down three of the Silverwood Giants.")
     * @param status how it stands, in words ("1 / 3", "Done! Hand it in.")
     * @param done   how many done, for the progress bar
     * @param need   how many needed (0: no bar, only the status)
     */
    public record Quest(Component name, Component text, Component status, int done, int need) {}

    public TalkPage
    {
        replies = List.copyOf(replies);
    }

    private static final StreamCodec<RegistryFriendlyByteBuf, Component> TEXT = ComponentSerialization.TRUSTED_STREAM_CODEC;

    /** How a page is written and read. */
    public static final StreamCodec<RegistryFriendlyByteBuf, TalkPage> STREAM_CODEC = StreamCodec.of(TalkPage::write, TalkPage::read);

    private static void write(RegistryFriendlyByteBuf buf, TalkPage page)
    {
        buf.writeVarInt(page.entityId);
        TEXT.encode(buf, page.name);
        TEXT.encode(buf, page.title);
        TEXT.encode(buf, page.line);
        List<Reply> replies = page.replies.subList(0, Math.min(page.replies.size(), MAX_REPLIES));
        buf.writeVarInt(replies.size());
        for (Reply reply : replies)
        {
            buf.writeEnum(reply.kind);
            buf.writeUtf(reply.id, MAX_ID);
            TEXT.encode(buf, reply.label);
            TEXT.encode(buf, reply.answer);
        }
        buf.writeBoolean(page.quest.isPresent());
        page.quest.ifPresent(quest -> {
            TEXT.encode(buf, quest.name);
            TEXT.encode(buf, quest.text);
            TEXT.encode(buf, quest.status);
            buf.writeVarInt(quest.done);
            buf.writeVarInt(quest.need);
        });
    }

    private static TalkPage read(RegistryFriendlyByteBuf buf)
    {
        int entityId = buf.readVarInt();
        Component name = TEXT.decode(buf);
        Component title = TEXT.decode(buf);
        Component line = TEXT.decode(buf);
        int count = buf.readVarInt();
        if (count < 0 || count > MAX_REPLIES)
        {
            throw new IllegalArgumentException("A talk page with " + count + " replies (at most " + MAX_REPLIES + ")");
        }
        List<Reply> replies = new ArrayList<>(count);
        for (int i = 0; i < count; i++)
        {
            Kind kind = buf.readEnum(Kind.class);
            String id = buf.readUtf(MAX_ID);
            replies.add(new Reply(kind, id, TEXT.decode(buf), TEXT.decode(buf)));
        }
        Optional<Quest> quest = Optional.empty();
        if (buf.readBoolean())
        {
            quest = Optional.of(new Quest(TEXT.decode(buf), TEXT.decode(buf), TEXT.decode(buf), buf.readVarInt(), buf.readVarInt()));
        }
        return new TalkPage(entityId, name, title, line, replies, quest);
    }
}
