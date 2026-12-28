package com.reg21meme.dross.quest.oracle;

import com.reg21meme.dross.quest.talk.Talk;
import com.reg21meme.dross.quest.talk.TalkPage;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

/**
 * The talk screen's pages for the hub's survivors (quest/talk/Talk). The villager area asks for one after each
 * right-click, with the line their dialogue gave ({@link OracleDialogue}, {@link SeekerDialogue} or a lore line).
 * <ul>
 *   <li><b>The Blind Oracle</b>: while his quest has more to say ({@link OracleDialogue#hasMore}), "Continue" and
 *       "Goodbye."; while he casts his spell, only "Goodbye." (step back and watch); else two questions and "Goodbye.".
 *       Behind the Quests tab, the quest he's given you and how it stands (none once every quest is done).</li>
 *   <li><b>The Ragged Seeker</b>: two questions and "Goodbye."; no quests.</li>
 * </ul>
 * The questions are answered by their old lore lines ({@code dross.survivor.<role>.line.<n>}). "Goodbye." gets one of
 * their farewells ({@code dross.talk.bye.oracle|seeker.<n>}).
 */
public final class OracleTalk
{
    /** How many farewells each has ({@code dross.talk.bye.oracle.<n>}, {@code dross.talk.bye.seeker.<n>}). */
    private static final int ORACLE_FAREWELLS = 4;
    private static final int SEEKER_FAREWELLS = 6;

    private OracleTalk() {}

    /**
     * Where this player's Oracle quests stand (their quest, its state, the line he's at, the kills counted): the
     * talk screen shows his last line again while it hasn't changed (quest/talk/TalkMemory).
     */
    public static String stamp(ServerPlayer player)
    {
        OracleRecord record = OracleProgress.record(player);
        return record.index() + ":" + record.state() + ":" + record.line() + ":" + record.kills();
    }

    /**
     * The Oracle's page for this player.
     *
     * @param entityId the Oracle
     * @param name     his name
     * @param casting  true while he casts his spell (no "Continue" until it's done)
     * @param line     what he just said
     */
    public static TalkPage oracle(ServerPlayer player, int entityId, Component name, boolean casting, Component line)
    {
        List<TalkPage.Reply> replies = new ArrayList<>();
        if (!casting)
        {
            if (OracleDialogue.hasMore(player))
            {
                replies.add(Talk.next());
            }
            else
            {
                replies.add(Talk.topic("dross.talk.oracle.see", "dross.survivor.mentor.line.2"));
                replies.add(Talk.topic("dross.talk.oracle.home", "dross.survivor.mentor.line.3"));
            }
        }
        replies.add(Talk.bye("oracle", ORACLE_FAREWELLS, player.getRandom()));
        return new TalkPage(entityId, name, Component.translatable("dross.talk.title.oracle"), line, replies, quest(player));
    }

    /** The Ragged Seeker's page: two questions and "Goodbye.", no quests. */
    public static TalkPage seeker(ServerPlayer player, int entityId, Component name, Component line)
    {
        return new TalkPage(entityId, name, Component.translatable("dross.talk.title.seeker"), line, List.of(
                Talk.topic("dross.talk.seeker.teach", "dross.survivor.student.line.3"),
                Talk.topic("dross.talk.seeker.long", "dross.survivor.student.line.4"),
                Talk.bye("seeker", SEEKER_FAREWELLS, player.getRandom())), Optional.empty());
    }

    /** The Oracle's quest for this player as the Quests tab shows it (empty once every quest is done). */
    public static Optional<TalkPage.Quest> quest(ServerPlayer player)
    {
        OracleRecord record = OracleProgress.record(player);
        OracleState state = record.state();
        if (state == OracleState.FINISHED)
        {
            return Optional.empty();
        }
        OracleQuest quest = record.quest();
        Component name = quest.displayName();
        Component text = Component.translatable("advancements.dross." + quest.advancement() + ".description");
        return Optional.of(switch (state)
        {
            case ACTIVE -> switch (quest.kind())
            {
                case KILL -> new TalkPage.Quest(name, text, Component.translatable("dross.talk.quest.progress",
                        record.kills(), quest.count()), Math.min(record.kills(), quest.count()), quest.count());
                case BOSS -> new TalkPage.Quest(name, text, Component.translatable("dross.talk.quest.boss"), 0, 0);
                default -> new TalkPage.Quest(name, text, Component.translatable("dross.talk.quest.going"), 0, 0);
            };
            case DONE -> new TalkPage.Quest(name, text, Component.translatable("dross.talk.quest.done"),
                    quest.kind() == OracleQuest.Kind.KILL ? quest.count() : 0, quest.kind() == OracleQuest.Kind.KILL ? quest.count() : 0);
            default -> new TalkPage.Quest(name, text, Component.translatable("dross.talk.quest.new"), 0, 0);
        });
    }
}
