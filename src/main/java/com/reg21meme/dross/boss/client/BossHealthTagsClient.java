package com.reg21meme.dross.boss.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.reg21meme.dross.Dross;
import com.reg21meme.dross.DrossColors;
import com.reg21meme.dross.boss.BossHealthTagsMessage;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.network.chat.Style;
import net.minecraft.network.chat.TextColor;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import net.neoforged.bus.api.SubscribeEvent;
import org.joml.Matrix4f;

import java.util.List;
import net.neoforged.fml.common.EventBusSubscriber;

/**
 * The health tags over the Dross's bosses ({@code boss.BossHealthTags}, {@code /dross health_tags on}): what the server
 * last sent, drawn over each boss's head facing the camera like a name tag, "❤ 312 / 375", the numbers green, yellow or
 * red by how much is left (colours in DrossColors). A tag goes if the server stops sending it.
 */
@EventBusSubscriber(modid = Dross.MODID, value = Dist.CLIENT)
public final class BossHealthTagsClient
{
    /** A tag is dropped this long (ms) after the server last sent it (it sends every 4 ticks: a hiccup mustn't blink it out). */
    private static final long KEEP_MS = 2500L;
    private static final org.slf4j.Logger LOGGER = com.mojang.logging.LogUtils.getLogger();
    /** (to find a blinking tag, December 20, 2026: the longest gap between the server's sends, and tags dropped) */
    private static volatile long longestGap;
    private static boolean expiredLogged;
    /** A name tag's size, bigger over bigger bosses (by their height: from 3 blocks up, at most this many times). */
    private static final float BASE_SCALE = 0.03F;
    private static final float MAX_GROW = 2.5F;
    /** How far over the top of its head (and its rider's). */
    private static final double LIFT = 0.6D;

    private static volatile List<BossHealthTagsMessage.Tag> tags = List.of();
    private static volatile long sentAt;

    private BossHealthTagsClient() {}

    public static void set(List<BossHealthTagsMessage.Tag> sent)
    {
        long now = System.currentTimeMillis();
        long gap = now - sentAt;
        if (sentAt != 0L && gap > 600L && gap > longestGap && !sent.isEmpty())
        {
            longestGap = gap;
            LOGGER.info("[health tags] {} ms since the server's last tags", gap);
        }
        tags = sent;
        sentAt = now;
    }

    @SubscribeEvent
    public static void onLoggingOut(ClientPlayerNetworkEvent.LoggingOut event)
    {
        tags = List.of();
    }

    @SubscribeEvent
    public static void onRenderLevel(RenderLevelStageEvent event)
    {
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_PARTICLES)
        {
            return;
        }
        List<BossHealthTagsMessage.Tag> now = tags;
        Minecraft mc = Minecraft.getInstance();
        if (!now.isEmpty() && System.currentTimeMillis() - sentAt > KEEP_MS)
        {
            if (!expiredLogged)
            {
                expiredLogged = true;
                LOGGER.info("[health tags] dropped: nothing from the server for {} ms", System.currentTimeMillis() - sentAt);
            }
            return;
        }
        expiredLogged = false;
        if (now.isEmpty() || mc.level == null || mc.options.hideGui)
        {
            return;
        }
        Vec3 cam = event.getCamera().getPosition();
        float pt = event.getPartialTick().getGameTimeDeltaPartialTick(true);
        // PORT: a fresh stack starts from the stage's own pose (NeoForge hands over its PoseStack; Forge 1.21 its matrix)
        PoseStack pose = new PoseStack();
        pose.mulPose(event.getPoseStack().last().pose());
        MultiBufferSource.BufferSource buffers = mc.renderBuffers().bufferSource();
        Font font = mc.font;
        int plate = (int) (mc.options.getBackgroundOpacity(0.25F) * 255.0F) << 24 | (DrossColors.BOSS_HEALTH_TAG_PLATE & 0xFFFFFF);
        for (BossHealthTagsMessage.Tag tag : now)
        {
            Entity e = mc.level.getEntity(tag.entityId());
            if (e == null || !e.isAlive())
            {
                continue;
            }
            double top = e.getBbHeight();
            for (Entity rider : e.getPassengers())
            {
                top = Math.max(top, rider.getBoundingBox().maxY - e.getY());
            }
            double x = Mth.lerp(pt, e.xo, e.getX()) - cam.x;
            double y = Mth.lerp(pt, e.yo, e.getY()) + top + LIFT - cam.y;
            double z = Mth.lerp(pt, e.zo, e.getZ()) - cam.z;
            float scale = BASE_SCALE * Mth.clamp((float) top / 3.0F, 1.0F, MAX_GROW);
            Component text = text(tag);
            pose.pushPose();
            pose.translate(x, y, z);
            pose.mulPose(mc.getEntityRenderDispatcher().cameraOrientation());
            pose.scale(scale, -scale, scale); // (PORT: 1.21's camera orientation already faces the viewer, as name tags)
            Matrix4f matrix = pose.last().pose();
            float left = -font.width(text) / 2.0F;
            font.drawInBatch(text, left, 0.0F, 0xFFFFFFFF, false, matrix, buffers, Font.DisplayMode.NORMAL, plate,
                    LightTexture.FULL_BRIGHT);
            pose.popPose();
        }
        buffers.endBatch();
    }

    /** "❤ 312 / 375": a sliver left shows as 1, never 0. */
    static Component text(BossHealthTagsMessage.Tag tag)
    {
        float max = Math.max(1.0F, tag.maxHealth());
        float health = Mth.clamp(tag.health(), 0.0F, max);
        int shown = health <= 0.0F ? 0 : Math.max(1, Math.round(health));
        float share = health / max;
        int colour = share > 0.6F ? DrossColors.BOSS_HEALTH_TAG_HIGH
                : share > 0.3F ? DrossColors.BOSS_HEALTH_TAG_MID : DrossColors.BOSS_HEALTH_TAG_LOW;
        MutableComponent out = Component.literal("\u2764 ").withStyle(style(DrossColors.BOSS_HEALTH_TAG_HEART));
        out.append(Component.literal(Integer.toString(shown)).withStyle(style(colour).withBold(true)));
        out.append(Component.literal(" / " + Math.round(max)).withStyle(style(DrossColors.BOSS_HEALTH_TAG_MAX)));
        return out;
    }

    private static Style style(int rgb)
    {
        return Style.EMPTY.withColor(TextColor.fromRgb(rgb));
    }
}
