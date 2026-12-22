package com.reg21meme.dross.boss.rage;

import net.minecraft.core.component.DataComponents;
import net.minecraft.world.item.component.CustomData;
import com.reg21meme.dross.DrossColors;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import com.reg21meme.dross.DrossColors;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.entity.PartEntity;

import javax.annotation.Nullable;
import java.util.List;

/**
 * The Rage Wand ({@code dross:rage_wand}), a creative-only test tool (the user's request; no recipe, in the Dross
 * creative tab after the Admin Sword). It's always on one of five {@link RageTeam}s (saved on the item as
 * {@link #TAG_TEAM}; a new wand is Blue):
 * <ul>
 *   <li><b>right-click</b> (in the air, or on a block) moves it to the next team (Blue, Red, Green, Yellow, Purple,
 *       Blue...): a small click, the team's name on the action bar in its colour, and its crystal turns that colour;</li>
 *   <li><b>hitting a mob</b> rages it onto the wand's team ({@link Rage#enrage}); hit again with another team, it
 *       switches. Raged mobs fight the raged mobs of the other teams, never their own, for ever;</li>
 *   <li><b>sneak + right-click</b>: the Rage Burst, every mob round what you're looking at onto the wand's team at
 *       once ({@link RageBurst}).</li>
 * </ul>
 * Its hit never hurts anything: no damage and no knockback, on a mob, a player or anything else (the attack is
 * cancelled, in creative and in survival). Players can't be raged, but its hit puts another player on its team
 * ({@link Rage#setPlayerTeam}; {@code /dross rage team} puts anyone on one, yourself too). Holding it, you see every
 * team round you clearly ({@link RageEvents}). Like a sword, it doesn't break blocks in creative.
 */
public class RageWandItem extends Item
{
    /** The item's tag: the team it's on ({@link RageTeam#id()}). */
    public static final String TAG_TEAM = "RageTeam";

    public RageWandItem()
    {
        super(new Properties().stacksTo(1));
    }

    /** The team a wand is on (Blue if it has never been switched). */
    public static RageTeam teamOf(ItemStack stack)
    {
        // PORT: the team is kept in the item's custom_data component (item NBT is gone in 1.21), same key
        CustomData data = stack.get(DataComponents.CUSTOM_DATA);
        RageTeam team = data != null ? RageTeam.byId(data.getUnsafe().getString(TAG_TEAM)) : null;
        return team != null ? team : RageTeam.DEFAULT;
    }

    /** Puts a wand on a team. */
    public static void setTeam(ItemStack stack, RageTeam team)
    {
        CustomData.update(DataComponents.CUSTOM_DATA, stack, tag -> tag.putString(TAG_TEAM, team.id()));
    }

    /**
     * Called (on both sides) when a player hits an entity with it. Returning true cancels the hit: no damage, no
     * knockback. On the server a mob it hits is raged onto the wand's team.
     */
    @Override
    public boolean onLeftClickEntity(ItemStack stack, Player player, Entity entity)
    {
        // Hitting any part of a many-part mob (the Ender Dragon) counts as hitting the mob.
        Entity target = entity instanceof PartEntity<?> part ? part.getParent() : entity;
        if (!player.level().isClientSide && target instanceof Mob mob)
        {
            Rage.enrage(mob, teamOf(stack));
        }
        else if (!player.level().isClientSide && target instanceof Player other)
        {
            Rage.setPlayerTeam(other, teamOf(stack));       // another player: onto the wand's team (they can't be raged)
            player.displayClientMessage(Component.translatable("dross.command.rage.team.player", other.getDisplayName(),
                    teamOf(stack).displayName()), true);
        }
        return true;
    }

    /** Right-click: the next team (a click, and its name on the action bar). Sneak + right-click: the Rage Burst. */
    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand)
    {
        ItemStack stack = player.getItemInHand(hand);
        if (player.isShiftKeyDown())
        {
            if (level instanceof ServerLevel server)
            {
                this.burst(server, player, teamOf(stack));
            }
            return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
        }
        if (!level.isClientSide)
        {
            RageTeam next = teamOf(stack).next();
            setTeam(stack, next);
            player.displayClientMessage(Component.translatable("item.dross.rage_wand.team_changed", next.displayName()), true);
            level.playSound(null, player.getX(), player.getY(), player.getZ(), SoundEvents.STONE_BUTTON_CLICK_ON,
                    SoundSource.PLAYERS, RageTuning.TEAM_CLICK_VOLUME, RageTuning.TEAM_CLICK_PITCH);
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }

    /**
     * The Rage Burst (the user, October 31: raging mobs one by one is slow; "or a spell?"): every mob within
     * {@link RageTuning#WAND_BURST_RADIUS} blocks of what you're looking at (a mob or a block, up to
     * {@link RageTuning#WAND_BURST_REACH} away; the air that far out if neither) is raged onto the wand's team, a beam of
     * its colour running out to it. Then the wand rests a second.
     */
    private void burst(ServerLevel level, Player player, RageTeam team)
    {
        RageBurst.Hit hit = RageBurst.aim(level, player, RageTuning.WAND_BURST_REACH);
        RageBurst.beam(level, player, hit.at(), team);
        RageBurst.burst(level, hit.at(), RageTuning.WAND_BURST_RADIUS, team, player);
        player.getCooldowns().addCooldown(this, RageTuning.WAND_BURST_COOLDOWN);
    }

    /** Like a sword: it doesn't break blocks in creative. */
    @Override
    public boolean canAttackBlock(BlockState state, Level level, BlockPos pos, Player player)
    {
        return !player.isCreative();
    }

    @Override
    public void appendHoverText(ItemStack stack, Item.TooltipContext context, List<Component> tooltip, TooltipFlag flag)
    {
        tooltip.add(Component.translatable("item.dross.rage_wand.tooltip.team", teamOf(stack).displayName())
                .withStyle(DrossColors.RAGE_WAND_TOOLTIP));
        tooltip.add(Component.translatable("item.dross.rage_wand.tooltip").withStyle(DrossColors.RAGE_WAND_TOOLTIP));
        tooltip.add(Component.translatable("item.dross.rage_wand.tooltip.hint").withStyle(DrossColors.RAGE_WAND_HINT));
        tooltip.add(Component.translatable("item.dross.rage_wand.tooltip.burst").withStyle(DrossColors.RAGE_WAND_HINT));
    }
}
