package com.reg21meme.dross.registry;

import com.reg21meme.dross.Dross;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.minecraft.core.registries.BuiltInRegistries;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.minecraft.core.registries.Registries;

/**
 * Sound events (shared file: only add your own entries). Each one also needs an entry in
 * {@code assets/dross/sounds.json} (which sound files it plays) and a subtitle in {@code en_us.json}.
 */
public final class ModSounds
{
    public static final DeferredRegister<SoundEvent> SOUND_EVENTS = DeferredRegister.create(Registries.SOUND_EVENT, Dross.MODID);

    // Boss area: the Cinder Colossus. No new audio files: sounds.json plays vanilla stone, iron golem, ravager, lava
    // and explosion sounds pitched down, for deep rumbling and grinding stone.
    public static final DeferredHolder<SoundEvent, SoundEvent> COLOSSUS_AMBIENT = register("entity.cinder_colossus.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> COLOSSUS_AMBIENT_CORE = register("entity.cinder_colossus.ambient_core");
    public static final DeferredHolder<SoundEvent, SoundEvent> COLOSSUS_HURT = register("entity.cinder_colossus.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> COLOSSUS_DEATH = register("entity.cinder_colossus.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> COLOSSUS_STEP = register("entity.cinder_colossus.step");
    public static final DeferredHolder<SoundEvent, SoundEvent> COLOSSUS_ROAR = register("entity.cinder_colossus.roar");
    public static final DeferredHolder<SoundEvent, SoundEvent> COLOSSUS_SWIPE = register("entity.cinder_colossus.swipe");
    public static final DeferredHolder<SoundEvent, SoundEvent> COLOSSUS_RIP = register("entity.cinder_colossus.rip");
    public static final DeferredHolder<SoundEvent, SoundEvent> COLOSSUS_THROW = register("entity.cinder_colossus.throw");
    public static final DeferredHolder<SoundEvent, SoundEvent> COLOSSUS_SLAM = register("entity.cinder_colossus.slam");
    public static final DeferredHolder<SoundEvent, SoundEvent> COLOSSUS_CHARGE = register("entity.cinder_colossus.charge");
    public static final DeferredHolder<SoundEvent, SoundEvent> COLOSSUS_GALLOP = register("entity.cinder_colossus.gallop");
    public static final DeferredHolder<SoundEvent, SoundEvent> COLOSSUS_RUMBLE = register("entity.cinder_colossus.rumble");
    public static final DeferredHolder<SoundEvent, SoundEvent> COLOSSUS_ERUPT = register("entity.cinder_colossus.erupt");
    public static final DeferredHolder<SoundEvent, SoundEvent> COLOSSUS_LOB = register("entity.cinder_colossus.lob");
    public static final DeferredHolder<SoundEvent, SoundEvent> COLOSSUS_POUND = register("entity.cinder_colossus.pound");
    public static final DeferredHolder<SoundEvent, SoundEvent> COLOSSUS_SHELL_BREAK = register("entity.cinder_colossus.shell_break");
    public static final DeferredHolder<SoundEvent, SoundEvent> COLOSSUS_COOL = register("entity.cinder_colossus.cool");
    public static final DeferredHolder<SoundEvent, SoundEvent> COLOSSUS_CRUMBLE = register("entity.cinder_colossus.crumble");
    public static final DeferredHolder<SoundEvent, SoundEvent> COLOSSUS_ROCK_SHATTER = register("entity.colossus_rock.shatter");
    public static final DeferredHolder<SoundEvent, SoundEvent> LAVA_BLOB_SPLASH = register("entity.lava_blob.splash");
    // Boss area: the Colossus's minions.
    public static final DeferredHolder<SoundEvent, SoundEvent> STONE_GOLEM_AMBIENT = register("entity.stone_golem.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> STONE_GOLEM_HURT = register("entity.stone_golem.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> STONE_GOLEM_DEATH = register("entity.stone_golem.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> STONE_GOLEM_STEP = register("entity.stone_golem.step");
    public static final DeferredHolder<SoundEvent, SoundEvent> GOLEM_EMERGE = register("entity.stone_golem.emerge");
    public static final DeferredHolder<SoundEvent, SoundEvent> LAVA_GOLEM_AMBIENT = register("entity.lava_golem.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> LAVA_GOLEM_HURT = register("entity.lava_golem.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> LAVA_GOLEM_DEATH = register("entity.lava_golem.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> LAVA_GOLEM_FUSE = register("entity.lava_golem.fuse");
    public static final DeferredHolder<SoundEvent, SoundEvent> LAVA_GOLEM_EXPLODE = register("entity.lava_golem.explode");

    // Dimension area: the Sporepod bursting when something walks into it (vanilla pufferfish and fungus sounds, soft).
    public static final DeferredHolder<SoundEvent, SoundEvent> SPOREPOD_BURST = register("block.sporepod.burst");

    // Boss area: the Rat King and his rats. All original sounds, made by tools/ratking/sounds.py (the attack versions
    // for the fight are in sounds.json too, listed in boss/ratking/RatKingSounds; they're registered when used).
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_KING_AMBIENT = register("entity.rat_king.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_KING_HURT = register("entity.rat_king.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_KING_DEATH = register("entity.rat_king.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_KING_STARTLE = register("entity.rat_king.startle");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_KING_YAWN = register("entity.rat_king.yawn");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_KING_SNORE = register("entity.rat_king.snore");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_KING_SCREECH = register("entity.rat_king.screech");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_KING_RAGE_WHISTLE_1 = register("entity.rat_king.rage_whistle_1");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_KING_RAGE_WHISTLE_2 = register("entity.rat_king.rage_whistle_2");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_KING_RAGE_WHISTLE_3 = register("entity.rat_king.rage_whistle_3");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_KING_STOMP = register("entity.rat_king.stomp");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_KING_STAFF_SLAM = register("entity.rat_king.staff_slam");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_KING_STEP = register("entity.rat_king.step");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_KING_DIG = register("entity.rat_king.dig");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_KING_DIVE = register("entity.rat_king.dive");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_KING_RUMBLE = register("entity.rat_king.rumble");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_KING_POP = register("entity.rat_king.pop");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_KING_STAFF_GRAB = register("entity.rat_king.staff_grab");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_KING_THUD = register("entity.rat_king.thud");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_KING_STAFF_CLATTER = register("entity.rat_king.staff_clatter");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_KING_CROWN_CLINK = register("entity.rat_king.crown_clink");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_AMBIENT = register("entity.rat.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_HURT = register("entity.rat.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_DEATH = register("entity.rat.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_STEP = register("entity.rat.step");
    public static final DeferredHolder<SoundEvent, SoundEvent> ENRAGED_RAT_AMBIENT = register("entity.enraged_rat.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> ENRAGED_RAT_HURT = register("entity.enraged_rat.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> ENRAGED_RAT_DEATH = register("entity.enraged_rat.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> ENRAGED_RAT_STEP = register("entity.enraged_rat.step");
    // Boss area: the Rat King's fight. Attack versions picked for now (the others stay in sounds.json for the user to
    // choose from): the sweep's staff strike, the cast's plague orb, the ball's burst, his call to his rats; the bites.
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_KING_ATTACK_STAFF = register("entity.rat_king.attack.staff_1");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_KING_ATTACK_ORB = register("entity.rat_king.attack.orb_1");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_KING_ATTACK_PLAGUE_BREATH = register("entity.rat_king.attack.plague_breath_2");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_KING_ATTACK_SUMMON = register("entity.rat_king.attack.summon_1");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_ATTACK = register("entity.rat.attack");
    public static final DeferredHolder<SoundEvent, SoundEvent> ENRAGED_RAT_ATTACK = register("entity.enraged_rat.attack");
    // Boss area: the Rat King's spear charge (its own original sound, tools/ratking/sounds.py).
    public static final DeferredHolder<SoundEvent, SoundEvent> RAT_KING_CHARGE = register("entity.rat_king.charge");
    // Boss area: Rimefall's animals (all original, made by tools/rimefall/sounds.py).
    public static final DeferredHolder<SoundEvent, SoundEvent> RIMEHORN_AMBIENT = register("entity.rimehorn.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> RIMEHORN_HURT = register("entity.rimehorn.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> RIMEHORN_DEATH = register("entity.rimehorn.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> RIMEHORN_STEP = register("entity.rimehorn.step");
    public static final DeferredHolder<SoundEvent, SoundEvent> RIMEHORN_EAT = register("entity.rimehorn.eat");
    public static final DeferredHolder<SoundEvent, SoundEvent> RIMEHORN_FLICK = register("entity.rimehorn.flick");
    public static final DeferredHolder<SoundEvent, SoundEvent> RIMEHORN_RUSH = register("entity.rimehorn.rush");
    public static final DeferredHolder<SoundEvent, SoundEvent> MOOSE_AMBIENT = register("entity.moose.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> MOOSE_HURT = register("entity.moose.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> MOOSE_DEATH = register("entity.moose.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> MOOSE_STEP = register("entity.moose.step");
    public static final DeferredHolder<SoundEvent, SoundEvent> MOOSE_EAT = register("entity.moose.eat");
    public static final DeferredHolder<SoundEvent, SoundEvent> MOOSE_CHARGE = register("entity.moose.charge");
    public static final DeferredHolder<SoundEvent, SoundEvent> MOOSE_ATTACK = register("entity.moose.attack");
    public static final DeferredHolder<SoundEvent, SoundEvent> POND_SKATER_AMBIENT = register("entity.pondskater.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> POND_SKATER_HURT = register("entity.pondskater.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> POND_SKATER_DEATH = register("entity.pondskater.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> POND_SKATER_STEP = register("entity.pondskater.step");
    public static final DeferredHolder<SoundEvent, SoundEvent> POND_SKATER_SKATE = register("entity.pondskater.skate");
    public static final DeferredHolder<SoundEvent, SoundEvent> POND_SKATER_ATTACK = register("entity.pondskater.attack");
    // Boss area: the Huntsman and his Alpha Moose (all original, made by tools/huntsman/sounds.py; each event plays the
    // user's picked versions; his horn is still the goat horn, HuntSoundCues).
    public static final DeferredHolder<SoundEvent, SoundEvent> HUNTSMAN_CRY = register("entity.huntsman.cry");
    public static final DeferredHolder<SoundEvent, SoundEvent> HUNTSMAN_AMBIENT = register("entity.huntsman.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> HUNTSMAN_EFFORT = register("entity.huntsman.effort");
    public static final DeferredHolder<SoundEvent, SoundEvent> HUNTSMAN_HURT = register("entity.huntsman.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> HUNTSMAN_DEATH = register("entity.huntsman.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> HUNTSMAN_STEP = register("entity.huntsman.step");
    public static final DeferredHolder<SoundEvent, SoundEvent> HUNTSMAN_LAND = register("entity.huntsman.land");
    public static final DeferredHolder<SoundEvent, SoundEvent> HUNTSMAN_SPEAR_THRUST = register("entity.huntsman.spear_swing.v1");
    public static final DeferredHolder<SoundEvent, SoundEvent> HUNTSMAN_SPEAR_SWEEP = register("entity.huntsman.spear_swing.v2");
    public static final DeferredHolder<SoundEvent, SoundEvent> HUNTSMAN_SPEAR_HIT = register("entity.huntsman.spear_hit");
    public static final DeferredHolder<SoundEvent, SoundEvent> HUNTSMAN_SPEAR_THROW = register("entity.huntsman.spear_throw");
    public static final DeferredHolder<SoundEvent, SoundEvent> HUNTSMAN_BOW_DRAW = register("entity.huntsman.bow_draw");
    public static final DeferredHolder<SoundEvent, SoundEvent> HUNTSMAN_BOW_SHOT = register("entity.huntsman.bow_shot");
    public static final DeferredHolder<SoundEvent, SoundEvent> HUNTSMAN_ARROW_RAIN = register("entity.huntsman.arrow_rain");
    public static final DeferredHolder<SoundEvent, SoundEvent> HUNTSMAN_ARROW_HIT = register("entity.huntsman.arrow_hit");
    public static final DeferredHolder<SoundEvent, SoundEvent> HUNTSMAN_BOLA_WHIRL = register("entity.huntsman.bola_whirl");
    public static final DeferredHolder<SoundEvent, SoundEvent> HUNTSMAN_BOLA_RELEASE = register("entity.huntsman.bola_release");
    public static final DeferredHolder<SoundEvent, SoundEvent> HUNTSMAN_BOLA_SNARE = register("entity.huntsman.bola_snare");
    public static final DeferredHolder<SoundEvent, SoundEvent> ALPHA_MOOSE_AMBIENT = register("entity.alpha_moose.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> ALPHA_MOOSE_HURT = register("entity.alpha_moose.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> ALPHA_MOOSE_DEATH = register("entity.alpha_moose.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> ALPHA_MOOSE_STEP = register("entity.alpha_moose.step");
    public static final DeferredHolder<SoundEvent, SoundEvent> ALPHA_MOOSE_GALLOP = register("entity.alpha_moose.gallop");
    // asleep at home until the Oracle's quest reaches the Huntsman (November 18, 2026)
    public static final DeferredHolder<SoundEvent, SoundEvent> HUNTSMAN_SNORE = register("entity.huntsman.snore");
    public static final DeferredHolder<SoundEvent, SoundEvent> ALPHA_MOOSE_SNORE = register("entity.alpha_moose.snore");
    public static final DeferredHolder<SoundEvent, SoundEvent> ALPHA_MOOSE_BELLOW = register("entity.alpha_moose.bellow");
    public static final DeferredHolder<SoundEvent, SoundEvent> ALPHA_MOOSE_REAR = register("entity.alpha_moose.rear");
    public static final DeferredHolder<SoundEvent, SoundEvent> ALPHA_MOOSE_KICK = register("entity.alpha_moose.kick");
    public static final DeferredHolder<SoundEvent, SoundEvent> ALPHA_MOOSE_RAM = register("entity.alpha_moose.ram");
    public static final DeferredHolder<SoundEvent, SoundEvent> ALPHA_MOOSE_STOMP = register("entity.alpha_moose.stomp");
    public static final DeferredHolder<SoundEvent, SoundEvent> ALPHA_MOOSE_CRACK_STAMP = register("entity.alpha_moose.crack_stamp");
    public static final DeferredHolder<SoundEvent, SoundEvent> ALPHA_MOOSE_ICE_SPIKES = register("entity.alpha_moose.ice_spikes");
    // Boss area: the Frostfolk and their elder (original, tools/huntsman/sounds.py; each event plays the user's picks).
    public static final DeferredHolder<SoundEvent, SoundEvent> FROSTFOLK_AMBIENT = register("entity.frostfolk.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> FROSTFOLK_TALK = register("entity.frostfolk.talk");
    public static final DeferredHolder<SoundEvent, SoundEvent> FROSTFOLK_HURT = register("entity.frostfolk.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> FROSTFOLK_DEATH = register("entity.frostfolk.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> FROSTFOLK_CRY = register("entity.frostfolk.cry");
    public static final DeferredHolder<SoundEvent, SoundEvent> FROSTFOLK_ELDER_AMBIENT = register("entity.frostfolk_elder.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> FROSTFOLK_ELDER_TALK = register("entity.frostfolk_elder.talk");
    public static final DeferredHolder<SoundEvent, SoundEvent> FROSTFOLK_ELDER_HURT = register("entity.frostfolk_elder.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> FROSTFOLK_ELDER_DEATH = register("entity.frostfolk_elder.death");
    // Boss area: the ten elemental knights (all original, made by tools/knights/sounds.py): every event in the generated
    // KnightSounds.ALL, by its id (entity.knight_<kind>.<name>); ElementalKnight.sound(kind, name) looks them up.
    public static final java.util.Map<String, DeferredHolder<SoundEvent, SoundEvent>> KNIGHT_SOUNDS = registerKnightSounds();

    private static java.util.Map<String, DeferredHolder<SoundEvent, SoundEvent>> registerKnightSounds()
    {
        java.util.Map<String, DeferredHolder<SoundEvent, SoundEvent>> out = new java.util.LinkedHashMap<>();
        for (com.reg21meme.dross.boss.knight.KnightSounds.Sound sound : com.reg21meme.dross.boss.knight.KnightSounds.ALL)
        {
            out.put(sound.event(), register(sound.event()));
        }
        return java.util.Collections.unmodifiableMap(out);
    }

    // Boss area: the Silverwood Giant (original, tools/forest_giant/sounds.py; each event plays its versions at random).
    public static final DeferredHolder<SoundEvent, SoundEvent> SILVERWOOD_GIANT_AMBIENT = register("entity.silverwood_giant.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> SILVERWOOD_GIANT_WARN = register("entity.silverwood_giant.warn");
    public static final DeferredHolder<SoundEvent, SoundEvent> SILVERWOOD_GIANT_STAMP = register("entity.silverwood_giant.stamp");
    public static final DeferredHolder<SoundEvent, SoundEvent> SILVERWOOD_GIANT_ROAR = register("entity.silverwood_giant.roar");
    public static final DeferredHolder<SoundEvent, SoundEvent> SILVERWOOD_GIANT_HURT = register("entity.silverwood_giant.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> SILVERWOOD_GIANT_DEATH = register("entity.silverwood_giant.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> SILVERWOOD_GIANT_STEP = register("entity.silverwood_giant.step");
    public static final DeferredHolder<SoundEvent, SoundEvent> SILVERWOOD_GIANT_SMASH = register("entity.silverwood_giant.smash");
    public static final DeferredHolder<SoundEvent, SoundEvent> SILVERWOOD_GIANT_SWEEP = register("entity.silverwood_giant.sweep");
    public static final DeferredHolder<SoundEvent, SoundEvent> SILVERWOOD_GIANT_STOMP = register("entity.silverwood_giant.stomp");
    public static final DeferredHolder<SoundEvent, SoundEvent> SILVERWOOD_GIANT_THROW = register("entity.silverwood_giant.throw");
    public static final DeferredHolder<SoundEvent, SoundEvent> SILVERWOOD_GIANT_TEAR = register("entity.silverwood_giant.tear");
    public static final DeferredHolder<SoundEvent, SoundEvent> SILVERWOOD_GIANT_BOULDER_HIT = register("entity.silverwood_giant.boulder_hit");

    // Quest area: the Blind Oracle's spell (quest/client/OracleSpellEffects; vanilla sounds pitched down, sounds.json).
    public static final DeferredHolder<SoundEvent, SoundEvent> ORACLE_SPELL_CHARGE = register("entity.oracle.spell_charge");
    public static final DeferredHolder<SoundEvent, SoundEvent> ORACLE_SPELL_BEAM = register("entity.oracle.spell_beam");
    public static final DeferredHolder<SoundEvent, SoundEvent> ORACLE_SPELL_SURGE = register("entity.oracle.spell_surge");
    public static final DeferredHolder<SoundEvent, SoundEvent> ORACLE_SPELL_STRIKE = register("entity.oracle.spell_strike");
    public static final DeferredHolder<SoundEvent, SoundEvent> ORACLE_SPELL_BOOM = register("entity.oracle.spell_boom");
    public static final DeferredHolder<SoundEvent, SoundEvent> ORACLE_SPELL_RUMBLE = register("entity.oracle.spell_rumble");
    public static final DeferredHolder<SoundEvent, SoundEvent> ORACLE_SPELL_SHATTER = register("entity.oracle.spell_shatter");

    // Dimension area: a land's barrier falling the first time a player comes to it after it opened (dimension/ward/client/LandWardFall).
    public static final DeferredHolder<SoundEvent, SoundEvent> LAND_WARD_FALL_CRACK = register("block.land_ward.fall_crack");
    public static final DeferredHolder<SoundEvent, SoundEvent> LAND_WARD_FALL_SHATTER = register("block.land_ward.fall_shatter");
    public static final DeferredHolder<SoundEvent, SoundEvent> LAND_WARD_FALL_RUMBLE = register("block.land_ward.fall_rumble");

    // Boss area: the Lord of the Flock (the Blightwood trickster) and his Plague Crows (all original, made by
    // tools/trickster/sounds.py): every event in the generated TricksterSounds.ALL, by its id (entity.trickster.<name>,
    // entity.plague_crow.<name>); the fight looks them up by name. Each version's own event, <event>.v<n>, too: the fight
    // plays some by version (his three laughs, each in time with its own animation: laugh.v4, .v1, .v3; unregistered,
    // TricksterNoise skipped them and the laughs were silent, the user, December 17, 2026).
    public static final java.util.Map<String, DeferredHolder<SoundEvent, SoundEvent>> TRICKSTER_SOUNDS = registerTricksterSounds();

    private static java.util.Map<String, DeferredHolder<SoundEvent, SoundEvent>> registerTricksterSounds()
    {
        java.util.Map<String, DeferredHolder<SoundEvent, SoundEvent>> out = new java.util.LinkedHashMap<>();
        for (com.reg21meme.dross.boss.trickster.TricksterSounds.Sound sound
                : com.reg21meme.dross.boss.trickster.TricksterSounds.ALL)
        {
            out.put(sound.event(), register(sound.event()));
            for (String version : sound.plays())
            {
                if (!out.containsKey(version))
                {
                    out.put(version, register(version));
                }
            }
        }
        return java.util.Collections.unmodifiableMap(out);
    }

    private static DeferredHolder<SoundEvent, SoundEvent> register(String name)
    {
        return SOUND_EVENTS.register(name, () -> SoundEvent.createVariableRangeEvent(ResourceLocation.fromNamespaceAndPath(Dross.MODID, name)));
    }

    private ModSounds() {}
}
