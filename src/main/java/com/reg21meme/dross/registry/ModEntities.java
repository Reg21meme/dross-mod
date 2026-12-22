package com.reg21meme.dross.registry;

import com.reg21meme.dross.Dross;
import com.reg21meme.dross.boss.fire.FireCandidate;
import com.reg21meme.dross.boss.blight.BlightCandidate;
import com.reg21meme.dross.boss.trickster.TricksterCandidate;
import com.reg21meme.dross.boss.trickster.Trickster;
import com.reg21meme.dross.boss.trickster.TricksterClone;
import com.reg21meme.dross.boss.trickster.TricksterTuning;
import com.reg21meme.dross.boss.trickster.PlagueCrow;
import com.reg21meme.dross.boss.trickster.RotGourd;
import com.reg21meme.dross.boss.trickster.TricksterScythe;
import com.reg21meme.dross.boss.knight.KnightCandidate;
import com.reg21meme.dross.boss.knight.ElementalKnight;
import com.reg21meme.dross.boss.knight.KnightAnchor;
import com.reg21meme.dross.boss.knight.KnightFireball;
import com.reg21meme.dross.boss.knight.KnightKind;
import com.reg21meme.dross.boss.cinder.CinderHermit;
import com.reg21meme.dross.boss.cinder.Pallbearer;
import com.reg21meme.dross.boss.emberdactyl.EmberEgg;
import com.reg21meme.dross.boss.emberdactyl.EmberYoung;
import com.reg21meme.dross.boss.emberdactyl.Emberdactyl;
import com.reg21meme.dross.boss.emberdactyl.FireTornado;
import com.reg21meme.dross.boss.golem.CinderColossus;
import com.reg21meme.dross.boss.golem.ColossusRock;
import com.reg21meme.dross.boss.giant.GiantBoulder;
import com.reg21meme.dross.boss.giant.GiantTuning;
import com.reg21meme.dross.boss.giant.SilverwoodGiant;
import com.reg21meme.dross.boss.golem.LavaBlob;
import com.reg21meme.dross.boss.golem.LavaGolem;
import com.reg21meme.dross.boss.golem.StoneGolem;
import com.reg21meme.dross.boss.huntsman.AlphaMoose;
import com.reg21meme.dross.boss.huntsman.Bola;
import com.reg21meme.dross.boss.huntsman.HuntSpear;
import com.reg21meme.dross.boss.huntsman.IceArrow;
import com.reg21meme.dross.boss.frostfolk.FolkRole;
import com.reg21meme.dross.boss.frostfolk.Frostfolk;
import com.reg21meme.dross.boss.huntsman.spear.ThrownMoonsilverSpear;
import com.reg21meme.dross.boss.huntsman.Huntsman;
import com.reg21meme.dross.boss.ratking.PlagueBall;
import com.reg21meme.dross.boss.ratking.PoisonCloud;
import com.reg21meme.dross.boss.ratking.Rat;
import com.reg21meme.dross.boss.ratking.RatKing;
import com.reg21meme.dross.boss.rimefall.Moose;
import com.reg21meme.dross.boss.rimefall.PondSkater;
import com.reg21meme.dross.boss.rimefall.RimefallCandidate;
import com.reg21meme.dross.boss.rimefall.Rimehorn;
import com.reg21meme.dross.villager.DrossTrader;
import com.reg21meme.dross.villager.Survivor;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.minecraft.core.registries.BuiltInRegistries;
import net.neoforged.neoforge.registries.DeferredHolder;

import java.util.Collections;
import java.util.EnumMap;
import java.util.Map;
import net.minecraft.core.registries.Registries;

public final class ModEntities
{
    public static final DeferredRegister<EntityType<?>> ENTITY_TYPES = DeferredRegister.create(Registries.ENTITY_TYPE, Dross.MODID);

    public static final DeferredHolder<EntityType<?>, EntityType<DrossTrader>> TRADER = ENTITY_TYPES.register("dross_trader",
            () -> EntityType.Builder.of(DrossTrader::new, MobCategory.MISC)
                    .sized(0.6F, 1.95F)
                    .clientTrackingRange(10)
                    .build("dross_trader"));

    /**
     * The Cinder Colossus golem mini-boss (boss-builder's area): the spawn egg, /dross boss summon colossus, and the
     * showcase golems (/dross showcase boss_designs colossus). It never spawns by itself.
     */
    public static final DeferredHolder<EntityType<?>, EntityType<CinderColossus>> CINDER_COLOSSUS = ENTITY_TYPES.register("cinder_colossus",
            () -> EntityType.Builder.of(CinderColossus::new, MobCategory.MONSTER)
                    .sized(4.0F, 5.0F)
                    .fireImmune()
                    .clientTrackingRange(10)
                    .build("cinder_colossus"));

    // Boss area: the Cinder Colossus's minions (summoned in its fight, about a block tall)
    public static final DeferredHolder<EntityType<?>, EntityType<StoneGolem>> STONE_GOLEM = ENTITY_TYPES.register("stone_golem",
            () -> EntityType.Builder.<StoneGolem>of(StoneGolem::new, MobCategory.MONSTER)
                    .sized(0.9F, 1.15F)
                    .fireImmune()
                    .clientTrackingRange(8)
                    .build("stone_golem"));
    public static final DeferredHolder<EntityType<?>, EntityType<LavaGolem>> LAVA_GOLEM = ENTITY_TYPES.register("lava_golem",
            () -> EntityType.Builder.<LavaGolem>of(LavaGolem::new, MobCategory.MONSTER)
                    .sized(0.85F, 1.1F)
                    .fireImmune()
                    .clientTrackingRange(8)
                    .build("lava_golem"));

    // Boss area: what the Cinder Colossus throws (a rock that never places a block) and spits (lava blobs)
    public static final DeferredHolder<EntityType<?>, EntityType<ColossusRock>> COLOSSUS_ROCK = ENTITY_TYPES.register("colossus_rock",
            () -> EntityType.Builder.<ColossusRock>of(ColossusRock::new, MobCategory.MISC)
                    .sized(0.8F, 0.8F)
                    .fireImmune()
                    .clientTrackingRange(6)
                    .updateInterval(2)   // (smooth in flight: a boulder you can see coming)
                    .build("colossus_rock"));
    public static final DeferredHolder<EntityType<?>, EntityType<LavaBlob>> LAVA_BLOB = ENTITY_TYPES.register("lava_blob",
            () -> EntityType.Builder.<LavaBlob>of(LavaBlob::new, MobCategory.MISC)
                    .sized(0.7F, 0.7F)
                    .fireImmune()
                    .clientTrackingRange(6)
                    .updateInterval(10)
                    .build("lava_blob"));

    /**
     * Villager area: the hub's two survivors in the Dross, the Blind Oracle and the Ragged Seeker (one type; their role,
     * saved on each, picks the skin and name). Spawned once per world at the hub by villager.SurvivorSpawner.
     */
    public static final DeferredHolder<EntityType<?>, EntityType<Survivor>> SURVIVOR = ENTITY_TYPES.register("survivor",
            () -> EntityType.Builder.of(Survivor::new, MobCategory.MISC)
                    .sized(0.6F, 1.95F)
                    .clientTrackingRange(10)
                    .build("survivor"));

    /**
     * Boss area: the Rat King, the Plague Necromancer's servant: his fight (spawn egg, /dross boss summon ratking) and
     * the design showcase (/dross showcase boss_designs ratking). About 1.5 blocks wide with his cape and staff, 3 to 4 tall.
     */
    public static final DeferredHolder<EntityType<?>, EntityType<RatKing>> RAT_KING = ENTITY_TYPES.register("rat_king",
            () -> EntityType.Builder.<RatKing>of(RatKing::new, MobCategory.MONSTER)
                    .sized(1.2F, 3.4F)
                    .fireImmune()   // (fire and lava never hurt him: the user, October 30)
                    .clientTrackingRange(10)
                    .build("rat_king"));

    // Boss area: the Rat King's rats, a regular rat and the enraged breed (he calls them in his fight; /dross showcase rats)
    public static final DeferredHolder<EntityType<?>, EntityType<Rat>> RAT = ENTITY_TYPES.register("rat",
            () -> EntityType.Builder.<Rat>of(Rat::new, MobCategory.MONSTER)
                    .sized(0.55F, 0.5F)
                    .clientTrackingRange(8)
                    .build("rat"));
    public static final DeferredHolder<EntityType<?>, EntityType<Rat>> ENRAGED_RAT = ENTITY_TYPES.register("enraged_rat",
            () -> EntityType.Builder.<Rat>of(Rat::new, MobCategory.MONSTER)
                    .sized(0.8F, 0.75F)
                    .clientTrackingRange(8)
                    .build("enraged_rat"));

    // Boss area: the Rat King's poison ball (his cast) and the poison cloud it bursts into
    public static final DeferredHolder<EntityType<?>, EntityType<PlagueBall>> PLAGUE_BALL = ENTITY_TYPES.register("plague_ball",
            () -> EntityType.Builder.<PlagueBall>of(PlagueBall::new, MobCategory.MISC)
                    .sized(0.5F, 0.5F)
                    .clientTrackingRange(6)
                    .updateInterval(10)
                    .build("plague_ball"));
    public static final DeferredHolder<EntityType<?>, EntityType<PoisonCloud>> POISON_CLOUD = ENTITY_TYPES.register("poison_cloud",
            () -> EntityType.Builder.<PoisonCloud>of(PoisonCloud::new, MobCategory.MISC)
                    .sized(1.0F, 0.5F)
                    .fireImmune()
                    .clientTrackingRange(6)
                    .updateInterval(Integer.MAX_VALUE)
                    .build("poison_cloud"));

    /**
     * Boss area: the Rimefall boss candidates, frozen models of the Ice Necromancer's 22 possible servants for
     * /dross showcase boss_designs rimefall. One type wears any of the 22 looks; its hitbox follows the look (from the
     * size of a player to about 15 blocks tall), so the size given here is only its first one.
     */
    public static final DeferredHolder<EntityType<?>, EntityType<RimefallCandidate>> RIMEFALL_CANDIDATE = ENTITY_TYPES.register("rimefall_candidate",
            () -> EntityType.Builder.<RimefallCandidate>of(RimefallCandidate::new, MobCategory.MISC)
                    .sized(2.0F, 2.6F)
                    .fireImmune()
                    .clientTrackingRange(12)
                    .build("rimefall_candidate"));

    /**
     * Boss area: the fire servant candidates (October 26, 2026), frozen models of the Fire Necromancer's possible
     * servants for /dross showcase boss_designs cinder_wastes. Their hitbox is set per design (FireCandidate).
     */
    public static final DeferredHolder<EntityType<?>, EntityType<FireCandidate>> FIRE_CANDIDATE = ENTITY_TYPES.register("fire_candidate",
            () -> EntityType.Builder.<FireCandidate>of(FireCandidate::new, MobCategory.MISC)
                    .sized(2.0F, 2.6F)
                    .fireImmune()
                    .clientTrackingRange(12)
                    .build("fire_candidate"));

    /**
     * Boss area: the Blightwood candidates (November 7, 2026), frozen models of the Plague Necromancer's possible
     * servants and Blightwood's possible regular mobs for /dross showcase boss_designs blightwood. Their hitbox is set
     * per design (BlightCandidate).
     */
    public static final DeferredHolder<EntityType<?>, EntityType<BlightCandidate>> BLIGHT_CANDIDATE = ENTITY_TYPES.register("blight_candidate",
            () -> EntityType.Builder.<BlightCandidate>of(BlightCandidate::new, MobCategory.MISC)
                    .sized(2.0F, 2.6F)
                    .fireImmune()
                    .clientTrackingRange(12)
                    .build("blight_candidate"));

    /**
     * Boss area: the trickster candidates (November 26, 2026), frozen models of the ideas for Blightwood's coming
     * trickster (the thing that hides in its dead fields and among copies of itself) for /dross showcase boss_designs
     * trickster. Their hitbox is set per design (TricksterCandidate).
     */
    public static final DeferredHolder<EntityType<?>, EntityType<TricksterCandidate>> TRICKSTER_CANDIDATE = ENTITY_TYPES.register(
            "trickster_candidate",
            () -> EntityType.Builder.<TricksterCandidate>of(TricksterCandidate::new, MobCategory.MISC)
                    .sized(2.0F, 2.6F)
                    .fireImmune()
                    .clientTrackingRange(12)
                    .build("trickster_candidate"));

    /**
     * Boss area: the Lord of the Flock (boss/trickster/Trickster; tools/trickster/BOSS_PLAN.md), Blightwood's trickster,
     * and his clones in the Field of Scarecrows (the same model): the hitbox is the coat, from its hem a block over the
     * ground to its hat. Positions every tick (he's fast: the Huntsman's lesson).
     */
    public static final DeferredHolder<EntityType<?>, EntityType<Trickster>> TRICKSTER = ENTITY_TYPES.register("trickster",
            () -> EntityType.Builder.<Trickster>of(Trickster::new, MobCategory.MONSTER)
                    .sized(TricksterTuning.WIDTH, TricksterTuning.HEIGHT)
                    .clientTrackingRange(12)
                    .updateInterval(1)
                    .build("trickster"));
    public static final DeferredHolder<EntityType<?>, EntityType<TricksterClone>> TRICKSTER_CLONE = ENTITY_TYPES.register("trickster_clone",
            () -> EntityType.Builder.<TricksterClone>of(TricksterClone::new, MobCategory.MISC)
                    .sized(TricksterTuning.WIDTH, TricksterTuning.HEIGHT)
                    .clientTrackingRange(12)
                    .updateInterval(1)
                    .build("trickster_clone"));
    // Boss area: the Plague Crow (his crows, and wild ones from its spawn egg), the size of a Plague Rat
    public static final DeferredHolder<EntityType<?>, EntityType<PlagueCrow>> PLAGUE_CROW = ENTITY_TYPES.register("plague_crow",
            () -> EntityType.Builder.<PlagueCrow>of(PlagueCrow::new, MobCategory.MONSTER)
                    .sized(TricksterTuning.CROW_WIDTH, TricksterTuning.CROW_HEIGHT)
                    .clientTrackingRange(10)
                    .updateInterval(1)
                    .build("plague_crow"));
    // Boss area: the Lord of the Flock's rotten pumpkin (boss/trickster/RotGourd)
    public static final DeferredHolder<EntityType<?>, EntityType<RotGourd>> ROT_GOURD = ENTITY_TYPES.register("rot_gourd",
            () -> EntityType.Builder.<RotGourd>of(RotGourd::new, MobCategory.MISC)
                    .sized(0.6F, 0.6F)
                    .clientTrackingRange(8)
                    .updateInterval(2)
                    .build("rot_gourd"));
    // Boss area: the Lord of the Flock's thrown scythe (boss/trickster/TricksterScythe), the boomerang
    public static final DeferredHolder<EntityType<?>, EntityType<TricksterScythe>> TRICKSTER_SCYTHE = ENTITY_TYPES.register("trickster_scythe",
            () -> EntityType.Builder.<TricksterScythe>of(TricksterScythe::new, MobCategory.MISC)
                    .sized(1.0F, 0.4F)
                    .fireImmune()
                    .clientTrackingRange(10)
                    .updateInterval(1)
                    .build("trickster_scythe"));

    /**
     * Boss area: the elemental knights on show (/dross showcase knights; November 7, 2026): frozen models, any design
     * (boss/knight/KnightDesigns); the hitbox follows the design, this is only the default.
     */
    public static final DeferredHolder<EntityType<?>, EntityType<KnightCandidate>> KNIGHT_CANDIDATE = ENTITY_TYPES.register("knight_candidate",
            () -> EntityType.Builder.<KnightCandidate>of(KnightCandidate::new, MobCategory.MISC)
                    .sized(2.5F, 4.5F)
                    .fireImmune()
                    .clientTrackingRange(12)
                    .build("knight_candidate"));

    /**
     * Boss area: the Emberdactyl fighting (CLAUDE.md step 16) and its young reborn: their body's hitbox (their head,
     * neck, wings and tail are parts of them); their egg in the nest (its hitbox its design's); and the fire tornadoes
     * their wings whip up. Seen from far (they're huge and fly fast), their positions sent every tick.
     */
    public static final DeferredHolder<EntityType<?>, EntityType<Emberdactyl>> EMBERDACTYL = ENTITY_TYPES.register("emberdactyl",
            () -> EntityType.Builder.<Emberdactyl>of(Emberdactyl::new, MobCategory.MONSTER)
                    .sized(5.0F, 11.0F)
                    .fireImmune()
                    .clientTrackingRange(16)
                    .updateInterval(1)
                    .build("emberdactyl"));
    public static final DeferredHolder<EntityType<?>, EntityType<EmberYoung>> EMBERYOUNG = ENTITY_TYPES.register("emberyoung",
            () -> EntityType.Builder.<EmberYoung>of(EmberYoung::new, MobCategory.MONSTER)
                    .sized(3.5F, 9.5F)
                    .fireImmune()
                    .clientTrackingRange(16)
                    .updateInterval(1)
                    .build("emberyoung"));
    public static final DeferredHolder<EntityType<?>, EntityType<EmberEgg>> EMBERDACTYL_EGG = ENTITY_TYPES.register("emberdactyl_egg",
            () -> EntityType.Builder.<EmberEgg>of(EmberEgg::new, MobCategory.MISC)
                    .sized(6.0F, 13.0F)
                    .fireImmune()
                    .clientTrackingRange(12)
                    .build("emberdactyl_egg"));
    public static final DeferredHolder<EntityType<?>, EntityType<FireTornado>> FIRE_TORNADO = ENTITY_TYPES.register("fire_tornado",
            () -> EntityType.Builder.<FireTornado>of(FireTornado::new, MobCategory.MISC)
                    .sized(3.0F, 7.0F)
                    .fireImmune()
                    .clientTrackingRange(10)
                    .updateInterval(2)
                    .build("fire_tornado"));

    /**
     * Boss area: Rimefall's animals (CLAUDE.md step 14), the only mobs that spawn there: the Rimehorn (a woolly rhino
     * about 4.5 blocks tall and 8 long, in packs; its square hitbox covers its body, its head and horn reach past it),
     * the wild moose (about 3.5-4 blocks tall with its antlers) and the Pond Skater (its body; each leg has a small
     * hitbox of its own, a PondSkaterPart).
     */
    public static final DeferredHolder<EntityType<?>, EntityType<Rimehorn>> RIMEHORN = ENTITY_TYPES.register("rimehorn",
            () -> EntityType.Builder.<Rimehorn>of(Rimehorn::new, MobCategory.CREATURE)
                    .sized(3.4F, 4.2F)
                    .clientTrackingRange(10)
                    .build("rimehorn"));
    public static final DeferredHolder<EntityType<?>, EntityType<Moose>> MOOSE = ENTITY_TYPES.register("moose",
            () -> EntityType.Builder.<Moose>of(Moose::new, MobCategory.CREATURE)
                    .sized(2.0F, 3.3F)
                    .clientTrackingRange(10)
                    .build("moose"));
    public static final DeferredHolder<EntityType<?>, EntityType<PondSkater>> POND_SKATER = ENTITY_TYPES.register("pond_skater",
            () -> EntityType.Builder.<PondSkater>of(PondSkater::new, MobCategory.MONSTER)
                    .sized(1.44F, 1.84F)   // its body at RimefallMobTuning.SKATER_SCALE (0.8) of the model's 1.8 x 2.3
                    .clientTrackingRange(10)
                    .build("pond_skater"));

    /**
     * Boss area: the Huntsman ({@code dross:huntsman}, about 4 blocks to his hood on foot) and his Alpha Moose
     * ({@code dross:alpha_moose}, about 5.3 to its antler tips), who rides it in stage 1 of his fight (CLAUDE.md step
     * 14): his fight (a spawn egg, {@code /dross boss summon huntsman}) and on show
     * ({@code /dross showcase boss_designs huntsman}).
     */
    public static final DeferredHolder<EntityType<?>, EntityType<Huntsman>> HUNTSMAN = ENTITY_TYPES.register("huntsman",
            () -> EntityType.Builder.<Huntsman>of(Huntsman::new, MobCategory.MONSTER)
                    .sized(1.1F, 4.0F)          // (1.2 x 4.4 until October 23, 2026: he's a tenth smaller)
                    .fireImmune()
                    .clientTrackingRange(12)
                    .updateInterval(1)
                    .build("huntsman"));
    public static final DeferredHolder<EntityType<?>, EntityType<AlphaMoose>> ALPHA_MOOSE = ENTITY_TYPES.register("alpha_moose",
            () -> EntityType.Builder.<AlphaMoose>of(AlphaMoose::new, MobCategory.MONSTER)
                    .sized(2.8F, 4.6F)
                    .fireImmune()
                    .clientTrackingRange(12)
                    .updateInterval(1)
                    .build("alpha_moose"));
    /**
     * Boss area: the Frostfolk, Rimefall's villagers ({@code dross:frostfolk_<calling>}, eleven callings,
     * {@link FolkRole}: five warriors, five workers and the elder), about 2 blocks tall (a pillager's build, blue
     * hoods). In Rimefall's villages, on show ({@code /dross showcase frostfolk}) and from their spawn eggs.
     */
    public static final Map<FolkRole, DeferredHolder<EntityType<?>, EntityType<Frostfolk>>> FROSTFOLK = frostfolk();

    private static Map<FolkRole, DeferredHolder<EntityType<?>, EntityType<Frostfolk>>> frostfolk()
    {
        Map<FolkRole, DeferredHolder<EntityType<?>, EntityType<Frostfolk>>> types = new EnumMap<>(FolkRole.class);
        for (FolkRole role : FolkRole.values())
        {
            types.put(role, ENTITY_TYPES.register(role.typeName(),
                    () -> EntityType.Builder.<Frostfolk>of((type, level) -> new Frostfolk(type, level, role), MobCategory.MISC)
                            .sized(0.6F, 2.0F)
                            .clientTrackingRange(10)
                            .build(role.typeName())));
        }
        return Collections.unmodifiableMap(types);
    }

    // Boss area: the Huntsman's bola (a weighted rope of ice he throws: it snares what it hits)
    public static final DeferredHolder<EntityType<?>, EntityType<Bola>> BOLA = ENTITY_TYPES.register("bola",
            () -> EntityType.Builder.<Bola>of(Bola::new, MobCategory.MISC)
                    .sized(0.4F, 0.4F)
                    .clientTrackingRange(6)
                    .updateInterval(10)
                    .build("bola"));
    // Boss area: the Huntsman's thrown spear (it flies back to his hand; drawn with the Moonsilver Spear's model)
    public static final DeferredHolder<EntityType<?>, EntityType<HuntSpear>> HUNT_SPEAR = ENTITY_TYPES.register("hunt_spear",
            () -> EntityType.Builder.<HuntSpear>of(HuntSpear::new, MobCategory.MISC)
                    .sized(0.5F, 0.5F)
                    .clientTrackingRange(6)
                    .updateInterval(20)
                    .build("hunt_spear"));
    // Boss area: the Huntsman's arrows (a plain arrow with a head of clear ice; as vanilla's arrow is tracked)
    public static final DeferredHolder<EntityType<?>, EntityType<IceArrow>> ICE_ARROW = ENTITY_TYPES.register("ice_arrow",
            () -> EntityType.Builder.<IceArrow>of(IceArrow::new, MobCategory.MISC)
                    .sized(0.5F, 0.5F)
                    .clientTrackingRange(4)
                    .updateInterval(20)
                    .build("ice_arrow"));

    // Boss area: a thrown Moonsilver Spear (a player's: it comes back to its thrower, like a trident with Loyalty)
    public static final DeferredHolder<EntityType<?>, EntityType<ThrownMoonsilverSpear>> MOONSILVER_SPEAR = ENTITY_TYPES.register("moonsilver_spear",
            () -> EntityType.Builder.<ThrownMoonsilverSpear>of(ThrownMoonsilverSpear::new, MobCategory.MISC)
                    .sized(0.5F, 0.5F)
                    .clientTrackingRange(4)
                    .updateInterval(20)
                    .build("moonsilver_spear"));

    /**
     * Boss area: the Cinder Wastes' two regular mobs (CLAUDE.md step 16), neutral, on the fire models: the Pallbearer
     * (9.6 blocks tall) and the Cinder Hermit (about 6 wide). Their hitboxes are their designs' own sizes (FireCandidate:
     * the hermit's its shell's, and its claws have one of their own); the sizes here are only the room natural spawning
     * looks for (the ash's bumps would nearly always keep their whole bodies out): each settles where it fits as it comes,
     * or doesn't come (CinderMob.settle, CinderMobEvents), and the Pallbearer needs its open air over it (CinderMobs).
     */
    public static final DeferredHolder<EntityType<?>, EntityType<Pallbearer>> PALLBEARER = ENTITY_TYPES.register("pallbearer",
            () -> EntityType.Builder.<Pallbearer>of(Pallbearer::new, MobCategory.MONSTER)
                    .sized(1.5F, 3.0F)
                    .fireImmune()
                    .clientTrackingRange(12)
                    .build("pallbearer"));
    public static final DeferredHolder<EntityType<?>, EntityType<CinderHermit>> CINDER_HERMIT = ENTITY_TYPES.register("cinder_hermit",
            () -> EntityType.Builder.<CinderHermit>of(CinderHermit::new, MobCategory.MONSTER)
                    .sized(1.5F, 2.0F)
                    .fireImmune()
                    .clientTrackingRange(10)
                    .build("cinder_hermit"));

    // Boss area: the Silverwood Giant (QUEST_PLAN.md), the Silverwood Forest's neutral giant warrior, and its boulder
    public static final DeferredHolder<EntityType<?>, EntityType<SilverwoodGiant>> SILVERWOOD_GIANT = ENTITY_TYPES.register("silverwood_giant",
            () -> EntityType.Builder.<SilverwoodGiant>of(SilverwoodGiant::new, MobCategory.MONSTER)
                    .sized(1.8F, 4.4F)
                    .clientTrackingRange(GiantTuning.TRACKING_CHUNKS)
                    .build("silverwood_giant"));
    public static final DeferredHolder<EntityType<?>, EntityType<GiantBoulder>> GIANT_BOULDER = ENTITY_TYPES.register("giant_boulder",
            () -> EntityType.Builder.<GiantBoulder>of(GiantBoulder::new, MobCategory.MISC)
                    .sized(1.0F, 1.0F)
                    .clientTrackingRange(6)
                    .updateInterval(10)
                    .build("giant_boulder"));


    /**
     * Boss area: the ten elemental knights ({@code dross:knight_<name>}, boss/knight/KnightKind; November 2026), two of
     * each element, hostile, each with its two moves; from their spawn eggs for now. The fire knights never burn.
     */
    public static final Map<KnightKind, DeferredHolder<EntityType<?>, EntityType<ElementalKnight>>> KNIGHTS = knights();

    private static Map<KnightKind, DeferredHolder<EntityType<?>, EntityType<ElementalKnight>>> knights()
    {
        Map<KnightKind, DeferredHolder<EntityType<?>, EntityType<ElementalKnight>>> types = new EnumMap<>(KnightKind.class);
        for (KnightKind kind : KnightKind.values())
        {
            types.put(kind, ENTITY_TYPES.register(kind.typeName(), () ->
            {
                EntityType.Builder<ElementalKnight> builder = EntityType.Builder.<ElementalKnight>of(
                                (type, level) -> new ElementalKnight(type, level, kind), MobCategory.MONSTER)
                        .sized(1.4F, 4.2F)
                        .clientTrackingRange(10);
                if (kind.element.fireproof())
                {
                    builder.fireImmune();
                }
                return builder.build(kind.typeName());
            }));
        }
        return Collections.unmodifiableMap(types);
    }

    // Boss area: Flamehand's fireballs, small and great (boss/knight/KnightFireball)
    public static final DeferredHolder<EntityType<?>, EntityType<KnightFireball>> KNIGHT_FIREBALL = ENTITY_TYPES.register("knight_fireball",
            () -> EntityType.Builder.<KnightFireball>of(KnightFireball::new, MobCategory.MISC)
                    .sized(0.5F, 0.5F)
                    .clientTrackingRange(8)
                    .updateInterval(2)
                    .build("knight_fireball"));
    // Boss area: the Wreck Knight's anchor, thrown on its chain (boss/knight/KnightAnchor)
    public static final DeferredHolder<EntityType<?>, EntityType<KnightAnchor>> KNIGHT_ANCHOR = ENTITY_TYPES.register("knight_anchor",
            () -> EntityType.Builder.<KnightAnchor>of(KnightAnchor::new, MobCategory.MISC)
                    .sized(0.8F, 0.8F)
                    .clientTrackingRange(8)
                    .updateInterval(1)
                    .build("knight_anchor"));

    private ModEntities() {}
}
