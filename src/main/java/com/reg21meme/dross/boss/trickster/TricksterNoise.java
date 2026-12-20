package com.reg21meme.dross.boss.trickster;

import com.reg21meme.dross.Dross;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraftforge.registries.ForgeRegistries;

import javax.annotation.Nullable;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;

/**
 * The Lord of the Flock's and his crows' sounds, looked up by name ({@code entity.trickster.<name>},
 * {@code entity.plague_crow.<name>}; tools/trickster/BOSS_PLAN.md, "Sound events"), so the fight never waits for the
 * sounds: one that isn't registered yet is simply skipped. (The sounds and their registrations are the sound tool's:
 * {@code tools/trickster/sounds.py}, {@code registry/ModSounds}, {@code boss/trickster/TricksterSounds}.)
 */
public final class TricksterNoise
{
    public static final String BOSS = "entity.trickster.";
    public static final String CROW = "entity.plague_crow.";
    private static final Map<String, Optional<SoundEvent>> FOUND = new ConcurrentHashMap<>();

    private TricksterNoise() {}

    /** The sound event of this full name ("entity.trickster.swipe"), or null if there's none (yet). */
    @Nullable
    public static SoundEvent get(String name)
    {
        return FOUND.computeIfAbsent(name,
                n -> Optional.ofNullable(ForgeRegistries.SOUND_EVENTS.getValue(ResourceLocation.fromNamespaceAndPath(Dross.MODID, n)))
                        .filter(e -> e.getLocation().getNamespace().equals(Dross.MODID)
                                && e.getLocation().getPath().equals(n)))
                .orElse(null);
    }

    /** One of his sounds ("swipe") from where he is, heard by everyone near (also from a silent showcase one). */
    public static void boss(Entity at, String name, float volume, float pitch)
    {
        play(at, BOSS + name, volume, pitch);
    }

    /** One of his sounds from a spot in the world (a decoy's giggle, the corn withering), heard by everyone near. */
    public static void bossAt(net.minecraft.world.level.Level level, net.minecraft.world.phys.Vec3 at, String name,
                              float volume, float pitch)
    {
        SoundEvent sound = get(BOSS + name);
        if (sound != null && !level.isClientSide)
        {
            level.playSound(null, at.x, at.y, at.z, sound, SoundSource.HOSTILE, volume, pitch);
        }
    }

    /** One of a crow's sounds ("caw"). */
    public static void crow(Entity at, String name, float volume, float pitch)
    {
        play(at, CROW + name, volume, pitch);
    }

    private static void play(Entity at, String name, float volume, float pitch)
    {
        SoundEvent sound = get(name);
        if (sound != null && !at.level().isClientSide)
        {
            at.level().playSound(null, at.getX(), at.getY(), at.getZ(), sound, SoundSource.HOSTILE, volume, pitch);
        }
    }
}
