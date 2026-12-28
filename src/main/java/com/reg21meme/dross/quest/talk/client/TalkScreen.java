package com.reg21meme.dross.quest.talk.client;

import com.reg21meme.dross.DrossColors;
import com.reg21meme.dross.quest.talk.Talk;
import com.reg21meme.dross.quest.talk.TalkPage;
import net.minecraft.Util;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.FormattedText;
import net.minecraft.network.chat.Style;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import org.lwjgl.glfw.GLFW;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * The talk screen (the user's pick of 22 designs, December 27, 2026: No. 22, "Camp Frame · Rift Column",
 * tools/talk_screen/talk_pick.js is the mock-up it copies). It sits at the bottom of the screen with the world still
 * moving above it, the GUI hidden as with F1:
 * <ul>
 *   <li>a frame of cobalt planks with moonsilver nails round a dark box; in the box, the NPC's own model in a glowing
 *       frame (turning to the mouse), what it says (typed out, the cursor following the letters and gone once the line
 *       is in), a divider and your replies in a column;</li>
 *   <li>a blue cloth banner with its name and title hung over the frame's top, a moonsilver lantern standing on its
 *       top-left corner, and the Quests and X tabs on its top right.</li>
 * </ul>
 * Opening: the frame slides up from below the screen, the banner unrolls, the tabs rise from behind the frame and the
 * lantern lights; then the line types out. Closing (X, "Goodbye.", Esc): the same backwards. Space or a click on the box
 * finishes the line at once; 1-9 pick a reply; Q opens the quest.
 *
 * <p>Sizes are GUI pixels (the mock-up's CSS pixels divided by 3).</p>
 */
public class TalkScreen extends Screen
{
    // ---------------------------------------------------------------- sizes (GUI px)
    private static final int MARGIN_BOTTOM = 8;
    private static final int MARGIN_SIDES = 8;
    private static final int MAX_WIDTH = 456;
    private static final int WIDE = 420;
    private static final int BAND = 5;
    private static final int PLANK = 48;
    private static final int TEXT_X = 82;
    private static final int LINE = 9;
    private static final int MIN_CONTENT = 70;
    private static final int GAP = 3;
    private static final int SLIDE = 100;
    private static final int TAB_H = 14;
    private static final int TAB_RISE = 15;
    private static final int BANNER_X = 24;
    private static final int BANNER_UP = 20;
    private static final int CLOTH_H = 23;
    private static final int BUTTON_H = 15;

    // ---------------------------------------------------------------- timing (ms)
    private static final long SLIDE_MS = 280;
    private static final long UNROLL_MS = 150;
    private static final long SPARK_MS = 75;
    private static final long OPENED_MS = SLIDE_MS + UNROLL_MS;
    private static final long TYPE_DELAY_MS = 120;
    private static final long CLOSE_ROLL_MS = 120;
    private static final long CLOSE_SLIDE_MS = 220;
    private static final long CHAR_MS = 25;
    private static final long COMMA_MS = 100;
    private static final long STOP_MS = 210;
    private static final long CURSOR_BLINK_MS = 300;
    private static final long FACE_PULSE_MS = 1200;
    private static final long HALO_PULSE_MS = 900;
    private static final long FLAME_MS = 550;
    private static final long WAIT_MS = 5000;
    /** After "Goodbye.", its farewell stays this long once typed, then the screen closes. */
    private static final long FAREWELL_HOLD_MS = 1500;
    /** The face turns gently towards the mouse: this many GUI px for its whole turn, this far at most, this smoothly. */
    private static final float LOOK_SPREAD = 250.0F;
    private static final float LOOK_BASE = -0.12F;
    private static final float LOOK_LEFT = 0.25F;
    private static final float LOOK_RIGHT = -0.4F;
    private static final float LOOK_UP_DOWN = 0.15F;
    private static final float LOOK_EASE_MS = 150.0F;
    private static final int LISTEN_EVERY_TICKS = 40;
    private static final double REACH = 10.0D;

    // ---------------------------------------------------------------- colours (DrossColors, opaque)
    private static final int PLANK_C = opaque(DrossColors.TALK_PLANK);
    private static final int BOX = opaque(DrossColors.TALK_BOX);
    private static final int EDGE = opaque(DrossColors.TALK_EDGE);
    private static final int OUTLINE = opaque(DrossColors.TALK_OUTLINE);
    private static final int BUTTON = opaque(DrossColors.TALK_BUTTON);
    private static final int HIGHLIGHT = opaque(DrossColors.TALK_HIGHLIGHT);
    private static final int TEXT = opaque(DrossColors.TALK_TEXT);
    private static final int ASKED = opaque(DrossColors.TALK_TEXT_ASKED);
    private static final int WHITE = opaque(DrossColors.TALK_WHITE);
    private static final int MOON_DARK = opaque(DrossColors.TALK_MOONSILVER_DARK);

    // ---------------------------------------------------------------- the lantern, 16 x 20 pixels: {x, y, w, h, colour}
    private static final int[][] LANTERN_METAL = {
        {6, 0, 4, 1, TEXT}, {5, 1, 1, 2, ASKED}, {10, 1, 1, 2, MOON_DARK},
        {5, 3, 6, 1, TEXT}, {4, 4, 4, 1, TEXT}, {8, 4, 4, 1, ASKED},
        {3, 5, 5, 1, ASKED}, {8, 5, 5, 1, MOON_DARK}, {2, 6, 12, 1, MOON_DARK},
        {3, 7, 1, 9, ASKED}, {12, 7, 1, 9, MOON_DARK}, {4, 7, 8, 1, MOON_DARK},
        {3, 16, 10, 1, ASKED}, {2, 17, 12, 1, MOON_DARK}, {2, 18, 12, 1, ASKED}, {3, 19, 10, 1, MOON_DARK},
        {7, 18, 2, 1, EDGE}};
    private static final int[][] LANTERN_DARK = {{4, 8, 8, 8, BUTTON}, {4, 8, 1, 8, BOX}, {11, 8, 1, 8, BOX}, {6, 15, 4, 1, MOON_DARK}};
    private static final int[][] LANTERN_LIT = {{4, 8, 8, 8, EDGE}, {5, 9, 6, 6, HIGHLIGHT}, {4, 8, 1, 8, PLANK_C}, {11, 8, 1, 8, PLANK_C},
        {6, 15, 4, 1, MOON_DARK}, {7, 18, 2, 1, TEXT}};
    private static final int[][] SPARK = {{7, 13, 2, 2, TEXT}};
    private static final int[][][] FLAMES = {
        {{6, 13, 4, 2, TEXT}, {7, 11, 2, 4, WHITE}, {7, 10, 1, 1, TEXT}},
        {{6, 13, 4, 2, TEXT}, {7, 12, 2, 3, WHITE}, {8, 10, 1, 2, TEXT}},
        {{6, 12, 4, 3, TEXT}, {7, 11, 2, 4, WHITE}, {7, 9, 1, 2, TEXT}, {8, 10, 1, 1, TEXT}}};
    private static final int[][] BOOK = {{1, 0, 5, 7, TEXT}, {0, 0, 7, 1, HIGHLIGHT}, {0, 6, 7, 1, HIGHLIGHT}, {2, 2, 3, 1, PLANK_C}, {2, 4, 3, 1, PLANK_C}};
    private static final int[][] CROSS = {{0, 0, 2, 1}, {6, 0, 2, 1}, {1, 1, 2, 1}, {5, 1, 2, 1}, {2, 2, 4, 1}, {3, 3, 2, 2},
        {2, 5, 4, 1}, {1, 6, 2, 1}, {5, 6, 2, 1}, {0, 7, 2, 1}, {6, 7, 2, 1}};

    private TalkPage page;
    private final long openedAt;
    private long closingAt = -1L;
    private boolean questsOpen;
    private final Set<Integer> asked = new HashSet<>();
    private boolean waiting;
    private long waitingSince;
    private Boolean guiWasHidden;
    private int ticks;
    /** "Goodbye." was chosen: its farewell types out, then the screen closes. */
    private boolean farewell;
    private long farewellTypedAt = -1L;
    /** Where the face looks (the inventory's angle parts, eased towards the mouse) and when it last moved. */
    private float lookX = LOOK_BASE;
    private float lookY;
    private long lookedAt;

    // The line being typed: wrapped once for its width, then shown a letter at a time.
    private String lineText = "";
    private List<String> wrapped = List.of();
    private String flat = "";
    private int wrapWidth = -1;
    private int typed;
    private long typeFrom;
    private long nextCharAt;

    // Where things were drawn last frame (for the mouse).
    private final List<Box> replyBoxes = new ArrayList<>();
    private Box questTab;
    private Box closeTab;
    private Box backButton;
    private Box inset;

    private record Box(int x, int y, int w, int h, int index)
    {
        boolean has(double mx, double my)
        {
            return mx >= x && mx < x + w && my >= y && my < y + h;
        }
    }

    public TalkScreen(TalkPage page)
    {
        super(page.name());
        this.page = page;
        this.openedAt = Util.getMillis();
        this.lookedAt = this.openedAt;
        this.setLine(page.line(), this.openedAt + OPENED_MS + TYPE_DELAY_MS);
    }

    /** The NPC this screen is talking to. */
    public int entityId()
    {
        return this.page.entityId();
    }

    /** True once it's sliding away. */
    public boolean isClosing()
    {
        return this.closingAt >= 0L;
    }

    /** A new page from the same NPC: its replies, and its line typed out. */
    public void update(TalkPage page)
    {
        this.page = page;
        this.waiting = false;
        this.farewell = false;
        this.questsOpen = false;
        this.asked.clear();
        this.setLine(page.line(), Util.getMillis() + TYPE_DELAY_MS);
    }

    private void setLine(Component line, long startAt)
    {
        this.lineText = line.getString();
        this.wrapWidth = -1;
        this.typed = 0;
        this.typeFrom = startAt;
        this.nextCharAt = startAt;
    }

    // ------------------------------------------------------------------------------------------------ the screen

    @Override
    protected void init()
    {
        if (this.guiWasHidden == null)
        {
            this.guiWasHidden = this.minecraft.options.hideGui;
            this.minecraft.options.hideGui = true;
        }
    }

    @Override
    public void removed()
    {
        if (this.guiWasHidden != null)
        {
            this.minecraft.options.hideGui = this.guiWasHidden;
        }
        if (!this.isClosing())
        {
            TalkClient.reply(this.entityId(), Talk.BYE);
        }
    }

    @Override
    public boolean isPauseScreen()
    {
        return false;
    }

    /** No dark wash or blur: the world stays as it is above the frame. */
    @Override
    public void renderBackground(GuiGraphics graphics, int mouseX, int mouseY, float partialTick)
    {
    }

    @Override
    public void tick()
    {
        this.ticks++;
        if (this.isClosing())
        {
            if (this.isClosed(Util.getMillis()) && this.minecraft.screen == this)
            {
                this.minecraft.setScreen(null);
            }
            return;
        }
        Entity npc = this.minecraft.level == null ? null : this.minecraft.level.getEntity(this.entityId());
        if (npc == null || !npc.isAlive() || this.minecraft.player == null || npc.distanceToSqr(this.minecraft.player) > REACH * REACH)
        {
            this.onClose();
            return;
        }
        if (this.ticks % LISTEN_EVERY_TICKS == 0)
        {
            TalkClient.reply(this.entityId(), Talk.LISTEN);
        }
    }

    /** Its closing animation has run to the end. */
    private boolean isClosed(long now)
    {
        return this.isClosing() && now - this.closingAt >= CLOSE_ROLL_MS + CLOSE_SLIDE_MS;
    }

    /** X, "Goodbye." or Esc: it slides away first, then closes. */
    @Override
    public void onClose()
    {
        if (!this.isClosing())
        {
            this.closingAt = Util.getMillis();
            TalkClient.reply(this.entityId(), Talk.BYE);
        }
    }

    // ------------------------------------------------------------------------------------------------ input

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button)
    {
        if (this.isClosing())
        {
            return true;
        }
        if (button != GLFW.GLFW_MOUSE_BUTTON_LEFT)
        {
            return super.mouseClicked(mouseX, mouseY, button);
        }
        if (this.farewell)
        {
            if (this.isTyping() && (this.closeTab == null || !this.closeTab.has(mouseX, mouseY)))
            {
                this.finishTyping();
            }
            else
            {
                this.onClose();
            }
            return true;
        }
        if (this.closeTab != null && this.closeTab.has(mouseX, mouseY))
        {
            this.click();
            this.onClose();
            return true;
        }
        if (this.questTab != null && this.questTab.has(mouseX, mouseY))
        {
            this.click();
            this.toggleQuests();
            return true;
        }
        if (this.questsOpen)
        {
            if (this.backButton != null && this.backButton.has(mouseX, mouseY))
            {
                this.click();
                this.toggleQuests();
                return true;
            }
        }
        else if (!this.waiting)
        {
            for (Box box : this.replyBoxes)
            {
                if (box.has(mouseX, mouseY))
                {
                    this.choose(box.index());
                    return true;
                }
            }
        }
        if (this.inset != null && this.inset.has(mouseX, mouseY))
        {
            this.finishTyping();
            return true;
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }

    @Override
    public boolean keyPressed(int key, int scanCode, int modifiers)
    {
        if (this.isClosing())
        {
            return true;
        }
        if (key == GLFW.GLFW_KEY_SPACE)
        {
            this.finishTyping();
            return true;
        }
        if (this.farewell && key != GLFW.GLFW_KEY_ESCAPE)
        {
            return true;
        }
        if (key == GLFW.GLFW_KEY_Q)
        {
            this.toggleQuests();
            return true;
        }
        if (key >= GLFW.GLFW_KEY_1 && key <= GLFW.GLFW_KEY_9 && !this.questsOpen && !this.waiting)
        {
            int index = key - GLFW.GLFW_KEY_1;
            if (index < this.page.replies().size())
            {
                this.choose(index);
                return true;
            }
        }
        return super.keyPressed(key, scanCode, modifiers);
    }

    private void choose(int index)
    {
        TalkPage.Reply reply = this.page.replies().get(index);
        this.click();
        switch (reply.kind())
        {
            case LOCAL ->
            {
                this.asked.add(index);
                this.setLine(reply.answer(), Util.getMillis() + TYPE_DELAY_MS);
                TalkClient.reply(this.entityId(), Talk.LISTEN);
            }
            case SERVER ->
            {
                this.finishTyping();
                this.waiting = true;
                this.waitingSince = Util.getMillis();
                TalkClient.reply(this.entityId(), reply.id());
            }
            case CLOSE ->
            {
                if (reply.answer().getString().isEmpty())
                {
                    this.onClose();
                }
                else
                {
                    // Its farewell, then away (nothing goes to the NPC till it closes: its story waits where it was).
                    this.farewell = true;
                    this.questsOpen = false;
                    this.setLine(reply.answer(), Util.getMillis() + TYPE_DELAY_MS / 2);
                }
            }
        }
    }

    private void toggleQuests()
    {
        if (this.page.quest().isEmpty())
        {
            return;
        }
        this.finishTyping();
        this.questsOpen = !this.questsOpen;
    }

    private void click()
    {
        this.minecraft.getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.UI_BUTTON_CLICK.value(), 1.0F, 0.5F));
    }

    // ------------------------------------------------------------------------------------------------ typing

    private void wrap(int width)
    {
        if (width == this.wrapWidth)
        {
            return;
        }
        this.wrapWidth = width;
        List<String> lines = new ArrayList<>();
        for (FormattedText line : this.font.getSplitter().splitLines(this.lineText, width, Style.EMPTY))
        {
            lines.add(line.getString());
        }
        this.wrapped = lines;
        this.flat = String.join("", lines);
        this.typed = Math.min(this.typed, this.flat.length());
    }

    private void advanceTyping(long now)
    {
        while (this.typed < this.flat.length() && now >= this.nextCharAt)
        {
            char c = this.flat.charAt(this.typed);
            this.typed++;
            this.nextCharAt += ".!?".indexOf(c) >= 0 ? STOP_MS : ",;:".indexOf(c) >= 0 ? COMMA_MS : CHAR_MS;
        }
    }

    private boolean isTyping()
    {
        return this.typed < this.flat.length();
    }

    private void finishTyping()
    {
        this.typed = this.flat.length();
    }

    // ------------------------------------------------------------------------------------------------ drawing

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick)
    {
        long now = Util.getMillis();
        if (this.isClosed(now))
        {
            return; // (gone: tick takes the screen away)
        }
        if (this.waiting && now - this.waitingSince > WAIT_MS)
        {
            this.waiting = false;
        }
        if (this.farewell && !this.isClosing() && now >= this.typeFrom && !this.isTyping() && this.wrapWidth > 0)
        {
            if (this.farewellTypedAt < 0L)
            {
                this.farewellTypedAt = now;
            }
            else if (now - this.farewellTypedAt >= FAREWELL_HOLD_MS)
            {
                this.onClose();
            }
        }

        // ---- layout
        int w = Math.min(this.width - 2 * MARGIN_SIDES, MAX_WIDTH);
        int replyW = w >= WIDE ? 128 : 113;
        int contentW = w - 2 * (BAND + 1);
        int repliesX = contentW - 6 - replyW;
        int dividerX = repliesX - 7;
        int textW = Math.max(40, dividerX - 6 - TEXT_X);
        this.wrap(textW);
        if (now >= this.typeFrom)
        {
            this.advanceTyping(now);
        }

        List<TalkPage.Reply> replies = this.page.replies();
        List<List<FormattedCharSequence>> labels = new ArrayList<>();
        int repliesH = 0;
        for (TalkPage.Reply reply : replies)
        {
            List<FormattedCharSequence> label = this.font.split(reply.label(), replyW - 18);
            labels.add(label);
            repliesH += buttonHeight(label.size()) + (labels.size() > 1 ? GAP : 0);
        }
        TalkPage.Quest quest = this.page.quest().orElse(null);
        boolean showQuests = this.questsOpen && quest != null;
        List<FormattedCharSequence> questText = List.of();
        List<FormattedCharSequence> questStatus = List.of();
        int contentH;
        if (showQuests)
        {
            questText = this.font.split(quest.text(), textW);
            questStatus = this.font.split(quest.status(), replyW);
            int left = LINE + 4 + questText.size() * LINE;
            int right = 6 + questStatus.size() * LINE + (quest.need() > 0 ? GAP + 8 : 0) + GAP + 4 + BUTTON_H;
            contentH = Math.max(MIN_CONTENT, Math.max(left, right));
        }
        else
        {
            contentH = Math.max(MIN_CONTENT, Math.max(this.wrapped.size() * LINE, repliesH));
        }
        contentH = Math.min(contentH, this.height - 60);
        int h = contentH + 2 * (BAND + 1) + 8;
        int left = (this.width - w) / 2;
        int top = this.height - MARGIN_BOTTOM - h + this.slide(now);

        // ---- the lantern's light, and the tabs (both behind the frame)
        int light = this.light(now);
        if (light >= 3)
        {
            this.halo(g, left, top, now);
        }
        this.tabs(g, left, top, w, this.tabOffset(now), quest != null, mouseX, mouseY);

        // ---- the frame
        g.fill(left + 2, top + 2, left + w + 4, top + h + 4, 0x99000000 | DrossColors.TALK_OUTLINE);
        g.fill(left - 1, top - 1, left + w + 1, top + h + 1, OUTLINE);
        g.fill(left, top, left + w, top + h, PLANK_C);
        for (int x = left + PLANK - 1; x < left + w; x += PLANK)
        {
            g.fill(x, top, x + 1, top + h, BOX);
        }
        g.fill(left, top, left + w, top + 1, EDGE);
        if (light >= 2)
        {
            g.fill(left, top, left + 32, top + BAND, 0x38000000 | DrossColors.TALK_HIGHLIGHT);
            g.fill(left, top, left + 32, top + 1, HIGHLIGHT);
        }
        this.nail(g, left + 1, top + 1);
        this.nail(g, left + w - 4, top + 1);
        this.nail(g, left + 1, top + h - 4);
        this.nail(g, left + w - 4, top + h - 4);
        g.fill(left + BAND, top + BAND, left + w - BAND, top + h - BAND, EDGE);
        g.fill(left + BAND + 1, top + BAND + 1, left + w - BAND - 1, top + h - BAND - 1, BOX);
        int cx = left + BAND + 1;
        int cy = top + BAND + 1;
        this.inset = new Box(cx, cy, contentW, h - 2 * (BAND + 1), -1);

        // ---- the face
        boolean flash = !this.isClosing() && now - this.openedAt >= SLIDE_MS && now - this.openedAt < OPENED_MS;
        int ring = flash ? TEXT : (now / FACE_PULSE_MS) % 2 == 0 ? EDGE : HIGHLIGHT;
        g.fill(cx + 5, cy + 3, cx + 75, cy + 75, ring);
        g.fill(cx + 6, cy + 4, cx + 74, cy + 74, flash ? EDGE : PLANK_C);
        g.fill(cx + 8, cy + 6, cx + 72, cy + 72, BUTTON);

        // ---- the words, the divider, the replies (or the quest)
        int textX = cx + TEXT_X;
        int textY = cy + 4;
        g.fill(cx + dividerX, cy + 4, cx + dividerX + 1, cy + 4 + contentH, PLANK_C);
        this.replyBoxes.clear();
        this.backButton = null;
        if (showQuests)
        {
            this.text(g, this.font.plainSubstrByWidth(quest.name().getString(), textW), textX, textY, HIGHLIGHT, OUTLINE);
            for (int i = 0; i < questText.size(); i++)
            {
                this.text(g, questText.get(i), textX, textY + LINE + 4 + i * LINE, TEXT, OUTLINE);
            }
            int rx = cx + repliesX;
            int ry = cy + 10;
            for (FormattedCharSequence status : questStatus)
            {
                this.text(g, status, rx, ry, TEXT, OUTLINE);
                ry += LINE;
            }
            if (quest.need() > 0)
            {
                ry += GAP;
                this.segments(g, rx, ry, replyW - 4, quest.done(), quest.need());
                ry += 8;
            }
            ry += GAP + 4;
            boolean hover = !this.isClosing() && new Box(rx, ry, replyW, BUTTON_H, 0).has(mouseX, mouseY);
            this.button(g, rx, ry, replyW, List.of(Component.translatable("dross.talk.back").getVisualOrderText()), hover, false, true);
            this.backButton = new Box(rx, ry, replyW, BUTTON_H, 0);
        }
        else
        {
            this.typedText(g, textX, textY, now);
            int rx = cx + repliesX;
            int ry = cy + 4 + Math.max(0, (contentH - repliesH) / 2);
            for (int i = 0; i < replies.size(); i++)
            {
                List<FormattedCharSequence> label = labels.get(i);
                int bh = buttonHeight(label.size());
                Box box = new Box(rx, ry, replyW, bh, i);
                boolean hover = !this.waiting && !this.farewell && !this.isClosing() && box.has(mouseX, mouseY);
                this.button(g, rx, ry, replyW, label, hover, this.waiting || this.farewell || this.asked.contains(i), false);
                this.replyBoxes.add(box);
                ry += bh + GAP;
            }
        }

        // ---- the NPC's own model in the face frame (drawn after the flat parts it sits on)
        Entity npc = this.minecraft.level == null ? null : this.minecraft.level.getEntity(this.entityId());
        if (npc instanceof LivingEntity living)
        {
            float tall = Math.max(0.5F, living.getBbHeight());
            int scale = Math.round(66.0F / (0.56F * tall));
            this.look(now, cx + 40, cy + 39, mouseX, mouseY);
            InventoryScreen.renderEntityInInventoryFollowsAngle(g, cx + 8, cy + 6, cx + 72, cy + 72, scale, 0.27F * tall,
                    this.lookX, this.lookY, living);
        }

        // ---- the lantern and the banner (in front of the frame)
        this.lantern(g, left + 3, top - 21, light, now);
        this.banner(g, left + BANNER_X, top - BANNER_UP, this.bannerShown(now));
    }

    // ---- what moves, by the clock

    /**
     * Eases the face's turn towards the mouse: a little towards the words by default, never more than a glance either
     * way (the inventory's own follow turns the head right round and tips it far down; the user saw it glitch).
     */
    private void look(long now, int centerX, int centerY, int mouseX, int mouseY)
    {
        float targetX = Mth.clamp(LOOK_BASE + (centerX - mouseX) / LOOK_SPREAD, LOOK_RIGHT, LOOK_LEFT);
        float targetY = Mth.clamp((centerY - mouseY) / LOOK_SPREAD, -LOOK_UP_DOWN, LOOK_UP_DOWN);
        float ease = 1.0F - (float) Math.exp(-Math.max(0L, now - this.lookedAt) / LOOK_EASE_MS);
        this.lookX += (targetX - this.lookX) * ease;
        this.lookY += (targetY - this.lookY) * ease;
        this.lookedAt = now;
    }

    /** How far below its place the frame is (GUI px): up on opening, down on closing. */
    private int slide(long now)
    {
        if (this.isClosing())
        {
            long c = now - this.closingAt - CLOSE_ROLL_MS;
            return c <= 0 ? 0 : Math.round(SLIDE * inCubic(c / (float) CLOSE_SLIDE_MS));
        }
        return Math.round(SLIDE * (1.0F - outBack((now - this.openedAt) / (float) SLIDE_MS)));
    }

    /** How far down the tabs are, behind the frame. */
    private int tabOffset(long now)
    {
        if (this.isClosing())
        {
            return Math.round(TAB_RISE * inCubic((now - this.closingAt) / (float) CLOSE_ROLL_MS));
        }
        return Math.round(TAB_RISE * (1.0F - outCubic((now - this.openedAt - SLIDE_MS) / (float) UNROLL_MS)));
    }

    /** How much of the banner is unrolled, 0 to 1. */
    private float bannerShown(long now)
    {
        if (this.isClosing())
        {
            return 1.0F - clamp((now - this.closingAt) / (float) CLOSE_ROLL_MS);
        }
        return clamp((now - this.openedAt - SLIDE_MS) / (float) UNROLL_MS);
    }

    /** The lantern: 0 out, 1 a spark, 2 lit, 3 lit and shining on the world. */
    private int light(long now)
    {
        if (this.isClosing())
        {
            return now - this.closingAt < CLOSE_ROLL_MS / 2 ? 1 : 0;
        }
        long t = now - this.openedAt;
        return t < SLIDE_MS ? 0 : t < SLIDE_MS + SPARK_MS ? 1 : t < OPENED_MS ? 2 : 3;
    }

    private static float clamp(float p)
    {
        return Mth.clamp(p, 0.0F, 1.0F);
    }

    private static float outCubic(float p)
    {
        float q = 1.0F - clamp(p);
        return 1.0F - q * q * q;
    }

    private static float inCubic(float p)
    {
        float q = clamp(p);
        return q * q * q;
    }

    private static float outBack(float p)
    {
        float q = clamp(p) - 1.0F;
        float c1 = 1.2F;
        return 1.0F + (c1 + 1.0F) * q * q * q + c1 * q * q;
    }

    // ---- the parts

    private void typedText(GuiGraphics g, int x, int y, long now)
    {
        if (now < this.typeFrom)
        {
            return;
        }
        int left = this.typed;
        int cursorX = x;
        int cursorY = y;
        for (int i = 0; i < this.wrapped.size(); i++)
        {
            String line = this.wrapped.get(i);
            int shown = Math.min(line.length(), left);
            if (shown > 0)
            {
                this.text(g, line.substring(0, shown), x, y + i * LINE, TEXT, OUTLINE);
            }
            if (left <= line.length())
            {
                cursorX = x + this.font.width(line.substring(0, shown)) + (shown > 0 ? 1 : 0);
                cursorY = y + i * LINE;
                break;
            }
            left -= line.length();
        }
        if (this.isTyping() && ((now - this.typeFrom) / CURSOR_BLINK_MS) % 2 == 0)
        {
            g.fill(cursorX + 1, cursorY + 1, cursorX + 5, cursorY + 8, OUTLINE);
            g.fill(cursorX, cursorY, cursorX + 4, cursorY + 7, HIGHLIGHT);
        }
    }

    private static int buttonHeight(int lines)
    {
        return Math.max(1, lines) * LINE + 6;
    }

    private void button(GuiGraphics g, int x, int y, int w, List<FormattedCharSequence> label, boolean hover, boolean dim, boolean back)
    {
        int h = buttonHeight(label.size());
        g.fill(x, y, x + w, y + h, PLANK_C);
        g.fill(x + 1, y + 1, x + w - 1, y + h - 1, hover ? EDGE : BUTTON);
        int arrow = hover ? WHITE : dim ? EDGE : HIGHLIGHT;
        int ax = x + 5;
        int ay = y + 4;
        for (int c = 0; c < 4; c++)
        {
            int col = back ? 3 - c : c;
            g.fill(ax + col, ay + c, ax + col + 1, ay + 7 - c, arrow);
        }
        for (int i = 0; i < label.size(); i++)
        {
            this.text(g, label.get(i), x + 13, y + 4 + i * LINE, dim && !hover ? ASKED : WHITE, OUTLINE);
        }
    }

    private void segments(GuiGraphics g, int x, int y, int w, int done, int need)
    {
        int seg = Math.max(2, (w - (need - 1) * 2) / need);
        for (int i = 0; i < need; i++)
        {
            int sx = x + i * (seg + 2);
            g.fill(sx, y, sx + seg, y + 8, OUTLINE);
            g.fill(sx + 1, y + 1, sx + seg - 1, y + 7, i < done ? EDGE : BUTTON);
            if (i < done)
            {
                g.fill(sx + 1, y + 1, sx + seg - 1, y + 3, HIGHLIGHT);
            }
        }
    }

    private void tabs(GuiGraphics g, int left, int top, int w, int offset, boolean hasQuest, int mouseX, int mouseY)
    {
        int y = top - TAB_H + offset;
        int xw = 16;
        int xx = left + w - 8 - xw;
        Box close = new Box(xx, y, xw, TAB_H, 0);
        boolean hoverX = offset == 0 && !this.isClosing() && close.has(mouseX, mouseY);
        this.tab(g, xx, y, xw, hoverX ? EDGE : BOX, EDGE);
        for (int[] r : CROSS)
        {
            g.fill(xx + 4 + r[0], y + 3 + r[1], xx + 4 + r[0] + r[2], y + 3 + r[1] + r[3], WHITE);
        }
        this.closeTab = close;
        if (!hasQuest)
        {
            this.questTab = null;
            return;
        }
        Component label = Component.translatable("dross.talk.quests");
        int qw = 1 + 5 + 7 + 3 + this.font.width(label) + 5 + 1;
        int qx = xx - 3 - qw;
        Box quests = new Box(qx, y, qw, TAB_H, 0);
        boolean hoverQ = offset == 0 && !this.isClosing() && quests.has(mouseX, mouseY);
        this.tab(g, qx, y, qw, this.questsOpen ? PLANK_C : hoverQ ? EDGE : BOX, this.questsOpen ? HIGHLIGHT : EDGE);
        for (int[] r : BOOK)
        {
            g.fill(qx + 6 + r[0], y + 4 + r[1], qx + 6 + r[0] + r[2], y + 4 + r[1] + r[3], r[4]);
        }
        this.text(g, label.getString(), qx + 16, y + 4, WHITE, OUTLINE);
        this.questTab = quests;
    }

    private void tab(GuiGraphics g, int x, int y, int w, int fill, int border)
    {
        g.fill(x - 1, y - 1, x + w + 1, y + TAB_H, OUTLINE);
        g.fill(x, y, x + w, y + TAB_H, border);
        g.fill(x + 1, y + 1, x + w - 1, y + TAB_H, fill);
    }

    private void nail(GuiGraphics g, int x, int y)
    {
        g.fill(x, y, x + 3, y + 3, EDGE);
        g.fill(x, y, x + 2, y + 1, TEXT);
        g.fill(x, y, x + 1, y + 2, TEXT);
        g.fill(x + 1, y + 1, x + 2, y + 2, HIGHLIGHT);
    }

    private void halo(GuiGraphics g, int left, int top, long now)
    {
        boolean dim = (now / HALO_PULSE_MS) % 2 == 1;
        this.octagon(g, left - 7, top - 27, 36, (dim ? 0x0F : 0x17) << 24 | DrossColors.TALK_HIGHLIGHT);
        this.octagon(g, left, top - 20, 22, (dim ? 0x15 : 0x21) << 24 | DrossColors.TALK_HIGHLIGHT);
    }

    private void octagon(GuiGraphics g, int x, int y, int size, int argb)
    {
        int corner = Math.round(size * 0.3F);
        for (int r = 0; r < size; r++)
        {
            int inset = Math.max(0, corner - Math.min(r, size - 1 - r));
            g.fill(x + inset, y + r, x + size - inset, y + r + 1, argb);
        }
    }

    private void lantern(GuiGraphics g, int x, int y, int light, long now)
    {
        for (int[][] part : new int[][][] {LANTERN_METAL, LANTERN_DARK})
        {
            for (int[] r : part)
            {
                g.fill(x + r[0] - 1, y + r[1] - 1, x + r[0] + r[2] + 1, y + r[1] + r[3] + 1, OUTLINE);
            }
        }
        this.rects(g, x, y, LANTERN_DARK);
        this.rects(g, x, y, LANTERN_METAL);
        if (light >= 2)
        {
            this.rects(g, x, y, LANTERN_LIT);
            long t = now % FLAME_MS;
            this.rects(g, x, y, FLAMES[t < FLAME_MS * 40 / 100 ? 0 : t < FLAME_MS * 70 / 100 ? 1 : 2]);
        }
        else if (light == 1)
        {
            this.rects(g, x, y, SPARK);
        }
    }

    private void rects(GuiGraphics g, int x, int y, int[][] rects)
    {
        for (int[] r : rects)
        {
            g.fill(x + r[0], y + r[1], x + r[0] + r[2], y + r[1] + r[3], r[4]);
        }
    }

    private void banner(GuiGraphics g, int x, int y, float shown)
    {
        if (shown <= 0.0F)
        {
            return;
        }
        int natural = Math.max(this.font.width(this.page.name()), this.font.width(this.page.title())) + 12;
        int w = (natural + 5) / 6 * 6;
        boolean clip = shown < 1.0F;
        if (clip)
        {
            g.enableScissor(x - 1, y - 1, x + w + 1, y - 1 + Math.round((CLOTH_H + 4) * shown));
        }
        g.fill(x - 1, y - 1, x + w + 1, y + CLOTH_H, OUTLINE);
        g.fill(x, y, x + w, y + CLOTH_H, PLANK_C);
        g.fill(x + 1, y + 1, x + w - 1, y + CLOTH_H, EDGE);
        this.text(g, this.page.name().getString(), x + 6, y + 4, WHITE, PLANK_C);
        this.text(g, this.page.title().getString(), x + 6, y + 13, TEXT, PLANK_C);
        for (int tx = x + 1; tx + 4 <= x + w - 1; tx += 6)
        {
            g.fill(tx, y + CLOTH_H, tx + 4, y + CLOTH_H + 1, EDGE);
            g.fill(tx, y + CLOTH_H + 1, tx + 3, y + CLOTH_H + 2, EDGE);
            g.fill(tx + 3, y + CLOTH_H + 1, tx + 4, y + CLOTH_H + 2, PLANK_C);
            g.fill(tx, y + CLOTH_H + 2, tx + 4, y + CLOTH_H + 3, OUTLINE);
        }
        if (clip)
        {
            g.disableScissor();
        }
    }

    /** Text with a hard one-pixel shadow in its own colour (the game's own shadow is only a darker copy). */
    private void text(GuiGraphics g, String s, int x, int y, int color, int shadow)
    {
        g.drawString(this.font, s, x + 1, y + 1, shadow, false);
        g.drawString(this.font, s, x, y, color, false);
    }

    private void text(GuiGraphics g, FormattedCharSequence s, int x, int y, int color, int shadow)
    {
        g.drawString(this.font, s, x + 1, y + 1, shadow, false);
        g.drawString(this.font, s, x, y, color, false);
    }

    private static int opaque(int rgb)
    {
        return 0xFF000000 | rgb;
    }
}
