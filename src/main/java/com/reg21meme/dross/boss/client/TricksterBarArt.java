package com.reg21meme.dross.boss.client;

import com.reg21meme.dross.Dross;
import net.minecraft.resources.ResourceLocation;

/**
 * The Lord of the Flock's boss bar, written by {@code tools/trickster/bossbars.py} (don't edit by hand: change the
 * drawing there and run it again). The user's picks, one look for each of his stages: his head under his hat on the
 * crossbar ({@code boss.dross.trickster.bar.stage1}), his crows come ({@code .stage2}), his eyes burn red
 * ({@code .stage3}); every one named "Lord of the Flock". The texture holds the three looks' empty bar, full bar and
 * decorations.
 * <p>
 * Every position is relative to Minecraft's boss bar position (the x, y of its 182 x 5 bar). To draw a look: move it
 * down by {@code max(0, -nameY - 9)} so its name stays on the screen; blit the empty bar; blit the full bar over it,
 * cut off at the health (its columns from {@link Look#fillLeft()} for {@code round(progress * fillWidth())} pixels, at
 * the same offset); blit the decorations on top; draw the name centred on x + 91 at {@link Look#nameY()}; and leave
 * {@link Look#height()} pixels before the next bar.
 */
public final class TricksterBarArt
{
    /** One piece of a bar: where it is in the texture (u, v), its size, and where it's drawn from the bar's x, y. */
    public record Part(int u, int v, int width, int height, int x, int y)
    {
    }

    /** One look: the empty bar, the full bar (the same size and place), the decorations, where the fill runs, where its
     * name sits and how much room it takes. */
    public record Look(Part empty, Part full, Part decorations, int fillLeft, int fillRight, int nameY, int height)
    {
        /** How many pixels wide the fill is at full health (182, like Minecraft's bar). */
        public int fillWidth()
        {
            return full.width() - fillLeft - fillRight;
        }
    }

    public static final ResourceLocation TEXTURE = ResourceLocation.fromNamespaceAndPath(Dross.MODID, "textures/gui/trickster_bar.png");
    public static final int TEXTURE_WIDTH = 256;
    public static final int TEXTURE_HEIGHT = 256;

    /** Stage 1: his head under his hat. */
    public static final Look STAGE1 = new Look(new Part(0, 0, 184, 7, -1, -1),
            new Part(0, 9, 184, 7, -1, -1),
            new Part(0, 18, 210, 37, -14, -23), 1, 1, -42, 61);
    /** Stage 2: his crows come. */
    public static final Look STAGE2 = new Look(new Part(0, 57, 184, 7, -1, -1),
            new Part(0, 66, 184, 7, -1, -1),
            new Part(0, 75, 210, 46, -14, -32), 1, 1, -42, 61);
    /** Stage 3: his eyes burn red. */
    public static final Look STAGE3 = new Look(new Part(0, 123, 184, 7, -1, -1),
            new Part(0, 132, 184, 7, -1, -1),
            new Part(0, 141, 210, 46, -14, -32), 1, 1, -42, 61);

    /** The look a bar's key names (what follows {@code boss.dross.trickster.bar.}: "stage1", "stage2" or "stage3"), or
     *  null. */
    public static Look look(String key)
    {
        return switch (key)
        {
            case "stage1" -> STAGE1;
            case "stage2" -> STAGE2;
            case "stage3" -> STAGE3;
            default -> null;
        };
    }

    private TricksterBarArt() {}
}
