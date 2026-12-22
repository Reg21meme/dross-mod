package com.reg21meme.dross.registry;

import com.mojang.serialization.MapCodec;
import com.reg21meme.dross.Dross;
import com.reg21meme.dross.quest.WeatheredLetterLootModifier;
import net.neoforged.neoforge.common.loot.IGlobalLootModifier;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.minecraft.core.registries.BuiltInRegistries;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.NeoForgeRegistries;

/**
 * Global loot modifier types (shared file: only add your own entries).
 * Each one also needs a JSON in {@code data/dross/loot_modifiers/} and a line in
 * {@code data/forge/loot_modifiers/global_loot_modifiers.json}.
 */
public final class ModLootModifiers
{
    public static final DeferredRegister<MapCodec<? extends IGlobalLootModifier>> LOOT_MODIFIERS =
            DeferredRegister.create(NeoForgeRegistries.Keys.GLOBAL_LOOT_MODIFIER_SERIALIZERS, Dross.MODID);

    // Quest area: one Weathered Letter in Nether Fortress and Bastion chests
    public static final DeferredHolder<MapCodec<? extends IGlobalLootModifier>, MapCodec<WeatheredLetterLootModifier>> WEATHERED_LETTER =
            LOOT_MODIFIERS.register("weathered_letter", () -> WeatheredLetterLootModifier.CODEC);

    private ModLootModifiers() {}
}
