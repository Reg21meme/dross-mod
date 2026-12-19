package com.reg21meme.dross.command;

import com.mojang.brigadier.context.CommandContext;
import com.reg21meme.dross.DrossColors;
import com.reg21meme.dross.boss.trickster.TricksterSounds;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.network.chat.ClickEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.HoverEvent;
import net.minecraft.network.chat.MutableComponent;

/**
 * {@code /dross showcase boss_sounds trickster}: lists every sound of the Lord of the Flock (the Blightwood trickster)
 * and his Plague Crows in chat, heading by heading, one line per sound with a numbered button for each of its versions
 * ({@code /playsound} of that version on its own, {@code <event>.v<n>}), so the user can pick the ones they like (his
 * laugh first: four versions). A {@code *} marks a picked version. The list is the boss area's {@code TricksterSounds},
 * made by {@code tools/trickster/sounds.py} along with the sounds (all original). Needs cheats.
 */
public final class TricksterSoundShowcase
{
    private static final String PLAY = "/playsound dross:";
    private static final String PLAY_AT = " hostile @s ~ ~ ~ 1 1";

    static int list(CommandContext<CommandSourceStack> context)
    {
        CommandSourceStack source = context.getSource();
        source.sendSuccess(() -> Component.literal("The Lord of the Flock's and the Plague Crow's sounds, all original. "
                + "Click a number to hear that version (hover for what it is); a * is your pick, the one the game plays "
                + "(until you pick, it plays them all at random). The same on the page "
                + "boss-previews/blightwood/trickster/sounds/index.html."), false);
        String group = null;
        int versions = 0;
        for (TricksterSounds.Sound sound : TricksterSounds.ALL)
        {
            if (!sound.group().equals(group))
            {
                group = sound.group();
                Component heading = Component.literal(group).withStyle(style -> style.withBold(true)
                        .withColor(DrossColors.TRICKSTER_SHOWCASE_BUTTON));
                source.sendSuccess(() -> heading, false);
            }
            source.sendSuccess(() -> line(sound), false);
            versions += sound.plays().size();
        }
        int count = versions;
        source.sendSuccess(() -> Component.literal(TricksterSounds.ALL.size() + " sounds, " + count + " versions."),
                false);
        return TricksterSounds.ALL.size();
    }

    private static Component line(TricksterSounds.Sound sound)
    {
        MutableComponent line = Component.literal(sound.label() + ": ");
        for (int i = 0; i < sound.plays().size(); i++)
        {
            String command = PLAY + sound.plays().get(i) + PLAY_AT;
            int number = sound.numbers().get(i);
            boolean picked = sound.picked().contains(number);
            String what = number + ". " + sound.versions().get(i) + (picked ? " (your pick: the game plays it)" : "");
            line.append(Component.literal("[" + number + (picked ? "*" : "") + "]").withStyle(style -> style
                    .withColor(DrossColors.TRICKSTER_SHOWCASE_BUTTON)
                    .withClickEvent(new ClickEvent(ClickEvent.Action.RUN_COMMAND, command))
                    .withHoverEvent(new HoverEvent(HoverEvent.Action.SHOW_TEXT, Component.literal(what)))));
            line.append(Component.literal(" "));
        }
        if (sound.plays().size() > 1 && sound.picked().isEmpty())
        {
            line.append(Component.literal("(pick one)").withStyle(ChatFormatting.GRAY));
        }
        return line;
    }

    private TricksterSoundShowcase() {}
}
