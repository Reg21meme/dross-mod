# Lord of the Flock: the fight and its animations (the contract)

The Blightwood trickster boss (step 20). The user, November 28, 2026: "I want pristine animation work ... I want this
boss fight to feel smooth as hell ... nothing sloppy, nothing choppy". This file is what every agent works from: the
fight's rules and numbers, every animation's name, length and moments, the bone names the game reads, and who owns which
files. Change it only by asking the lead (the main session).

- Code id **`trickster`** (entity `dross:trickster`, package `boss/trickster/`); in-game name **Lord of the Flock**.
- Its look: round 3's **Coat of Crows** (round 2's 5G) with an evil scarecrow face in its collar. Seven faces are being
  made (5G1-5G7, `tools/trickster/trickdesigns/t05_g<N>_*.py`); the fight wears **5G7** in 5G3's bleached sack colour (the
  user, November 29, 2026: "5G3's face colour and 5G7's face is the match"; `trickmobs/rig.py` `DEFAULT_FACE`). The face sits under the `head` bone (its painted features on the face rig's bones: "His face" below).
- Its crows: the **Plague Crow** (`dross:plague_crow`), a mob the size of a Plague Rat (about 0.65 blocks from beak tip to
  tail tip, hitbox about 0.5 x 0.45), never the Plague Ravager's size. **The crows perched on the boss are the same crow,
  the same size and look**: when he sends them, each one leaves from exactly where it sat on him.

## The fight

**300 health.** Every boss rule applies (`boss/BossRules`, `DrossBoss`: the hit cap, more players, the 3-minute reset).
**Very fast and hits hard** (the user). A hit never skips a stage: the health stops at the line.

| Stage | Health | What it has |
|---|---|---|
| 1 | 100-80% (300-240) | glide, swipe, send the crows, rotten pumpkin |
| 2 | 80-37.5% (240-112.5) | adds the Field of Scarecrows (3 clones) |
| 3 | 37.5-0% (112.5-0) | 5 clones, three pumpkins at once, a third swipe, faster still |

At each stage line he laughs (can't be hurt while he laughs), then at once does the Field of Scarecrows.

**Moving.** He floats, never walks: about a block over the ground, no gravity, steps over anything 2 high, never into
blocks. Chasing he glides at about 7 blocks a second (a sprinting player is 5.6), stage 3 about 8.5; the `dash` (a fast
lunge in from 8-20 blocks) about 14 a second. He turns smoothly (at most about 20 degrees a tick), leaning into the
`glide`/`dash` loops played at his real speed. His position is sent every tick (`updateInterval(1)`, the Huntsman's lesson).
Pause between moves about 8 ticks (stage 3: 5).

**Moves** (damage in hearts; stage 2 x1.15, stage 3 x1.3):
1. **Swipe**: two sweeps of his scythe, across and back (3.5, then 4), everything within 4.5 blocks in a 150-degree arc in
   front, knocked back. Stage 3: `swipe3`, a third blow, a full spin with the scythe at arm's length (4.5).
2. **Send the crows**: 4 crows (stage 2: 6, stage 3: 8) lift off his perches (the ones still there), circle once and dive
   at his target, pecking (1.5 a peck). A Plague Crow has 4 health: one hit swats it. After about 10 s, or when it has
   pecked 3 times, a crow flies back to its perch and lands (the perch shows a crow again).
3. **Rotten pumpkin**: his right sleeve plunges into the dark inside his empty coat, pulls out a glowing rotten gourd and
   lobs it on a high arc, leading his target. Where it lands it bursts: 4 within 1.5 blocks, and a poison cloud 3 blocks
   round for 5 s (Poison II; the Rat King's `PoisonCloud`). Stage 3: a fan of three.
4. **Field of Scarecrows** (stages 2-3; about every 25 s, and at each stage line): he laughs and every crow on him bursts
   into the air, swirling over the field as one flock; he sinks into the ground in a burst of straw; then he and his
   clones (3; stage 3: 5) rise out of the ground together in a ring about 7 blocks round his target, all looking alike.
   The flock lands **only on the clones** (2-3 crows each), so **the real one is the one with no crows** (the user's
   tell). Some clones attack (glide and swipe, 2.5 a hit); the others stand still in the scarecrow's rest pose, like him.
   **The real one stands still in the rest pose and heals** 3 health a second, at most 30 in one go. A clone dies to any
   one hit (it pops into straw and a flutter of crows). **Hitting the real one pops every clone at once**, stops the heal
   and ends the field (he screeches and fights on). If nobody finds him, after 20 s the clones pop by themselves, his
   crows come back to him and the fight goes on.
5. **The start** (the user, November 29-30, 2026: "he wakes up, then gets his scythe, then does his laugh and starts the
   fight"): he hangs dormant like an ordinary scarecrow, arms out, head bowed, face dark, **no scythe**. A player (not
   creative or spectator) within 16 blocks, or a hit, wakes him: `wake` (head snaps up, eyes light, his crows burst up,
   he lifts off), then `arm` (his crows fly up off his hat, the scythe appears among them in a puff of green smoke
   (`puff`, `PUFF_AT`: the game's smoke), they bring it to him, he catches it, twirls it and lets it float beside him),
   then `laugh` with his whisper-scream (`laugh.v4`), then the fight. He can't be hurt from waking until that laugh
   ends. From a spawn egg or `/dross boss summon trickster` the opening plays at once.
   **His laughs** (the user's picks): the whisper-scream (v4) starts the fight, the rising cackle (v1) as stage 2 begins,
   the manic stutter (v3) as stage 3 begins; any of the three at random otherwise.
6. **Death**: a long shriek; every crow bursts off him and flies away in every direction; the coat sags and drops empty to
   the ground, the hat drifting down after it; the face's light goes out. He lies there 10 s, then goes in a puff of straw.

**His scythe** (the user, November 29, 2026: "make him have a scythe rather than just his hands; he twirls his scythe
around and stuff"): every move after `arm` holds and uses it (the swipes are scythe swings; in `lob` it hangs in the air
beside him while his right sleeve pulls the gourd out, then he snatches it back; in `death` it slips from his fingers and
clatters to the ground). A crooked old snath bound with rags and twine, a rusted notched blade with a faint poison-green
edge, a blood-red rag streamer under the blade; about as tall as his coat. Its prop is `trickmobs/scythe.py` (made with
the boss's model by `mobs.py`).

The user will think of extra moves later; leave room for them (a move table, not hard-wired branches).
Rage Wand: he is a `RageLeader`; his clones and crows join his team. Boss bar: plain for now ("Lord of the Flock"), shown
within 48 blocks; the user picks a drawn one later. Advancement and trophy: later.

## Animations (the boss): `animation.trickster.<name>`

Lengths are targets (the animator may change them by up to about 20%; the generated `TricksterAnims` is the truth).
Moments are seconds from the start; the game acts on the generated values.

| Name | Loop | Length | Moments | What happens |
|---|---|---|---|---|
| `dormant` | loop | 4.0 | | hanging still as a scarecrow on an unseen pole, arms out, head bowed, hem stirring in a breeze, crows preening; no scythe |
| `wake` | once | 2.4 | `eyes` 0.5, `crows` 0.8, `free` 1.9 | head snaps up, eyes light, a shudder runs down the coat, crows flap up and resettle, sleeves drop into guard, lifts off |
| `idle` | loop | 3.2 | | hovering: a slow bob, sleeves drifting, hem rippling, hat settling, each crow alive on its own |
| `glide` | loop | 1.6 | | leaning into the glide, sleeves trailing back, hem and tails streaming behind |
| `dash` | loop | 0.8 | | the fast lunge: leaning hard, sleeves swept back, the coat whipping |
| `swipe` | once | 1.3 | `hit1` 0.42, `hit2` 0.78 | the scythe drawn back, swept across his front, then back the other way, follow-through, back to guard |
| `swipe3` | once | 1.9 | `hit1` 0.42, `hit2` 0.78, `hit3` 1.18 | as `swipe`, then a full spin with the scythe at arm's length and a twirl back into guard |
| `send_crows` | once | 1.6 | `crows` 0.6 (each crow's own moment from 0.6 to 1.0: `crow_<i>`) | the coat flares, arms flung up and out, the crows launch one after another |
| `lob` | once | 1.8 | `reach` 0.35, `gourd` 0.7, `release` 1.25 | sleeve plunges into the coat's dark, pulls out the gourd (the `gourd` bone shows from 0.7), winds up, lobs, follows through |
| `laugh` | once | 2.0 | `laugh` 0.2 | rears back, head thrown back, shoulders shaking, a sleeve clutching its middle, the hat bobbing |
| `arm` | once | about 3.2 | `crows`, `deliver`, `catch`, `twirl`, `ready` (generated) | the opening's last part: a few crows fly off him, come back carrying the scythe between them and deliver it into his right hand; he catches it, twirls it round and settles into his guard; the crows land back on their perches |
| `sink` | once | 0.9 | `gone` 0.85 | sinks down into the ground, the coat folding in on itself |
| `rise` | once | 1.0 | | rises up out of the ground and unfolds into its hover (clones and the real one alike) |
| `rest` | loop | 3.0 | | the scarecrow's rest: arms out straight, head lolled to one side, hem hanging, the faintest sway |
| `hurt` | once | 0.5 | | a sharp flinch (played only from idle, glide and rest) |
| `pop` | once | 0.5 | `pop` 0.35 | a clone crumples inward and bursts (the entity goes at `pop`) |
| `death` | once (last pose stays) | 4.5 | `scream` 0.3, `scatter` 0.9, `thud` 2.6, `hat` 3.4 | shriek, the crows scatter, the coat sags and drops empty, the hat drifts down onto it |

**Bones the game reads** (the rest are the animator's own):
- `crow_<i>` for i = 0 .. N-1: each perched crow's root bone (its feet). The game hides a crow (the renderer hides the bone
  and its children) while that perch is empty, and launches each crow from that bone's position (GeckoLib bone tracking).
  N is about 10-12; the generator writes N.
- `gourd`: the pumpkin prop in his right sleeve's fingers, hidden (scaled to 0) except in `lob` from `gourd` to `release`.
- `head`: the face (so a face can be swapped without touching the animations).
- `scythe` (child of `hand_r`, its pivot at the grip) and its rag streamer `scythe_rag_0`, `scythe_rag_1`: hidden (scaled
  to 0) in `dormant` and `wake`, and at the start of `arm` until the crows bring it in (the animation does it); in the
  opening's `laugh` the game hides it (the renderer skips the bone), since `laugh` in the fight shows it. Shown in every
  other animation.

**Animation quality rules** (all of them, every animation):
1. Keys from smooth curves (the knights' `kanims.curve` style): ease in and out, an anticipation before every big move,
   follow-through and overshoot after it, short holds on the key poses so each move reads.
2. Secondary motion on everything that hangs or perches: the hem's flaps and tails, the sleeves' cuffs and mist fingers,
   the mantle's and sash's rags, the hat, the lantern on its chain, the crows' heads and tails. Baked from a damped spring
   following its parent (lag, overshoot, settle). Loops are simulated until steady so they join seamlessly.
3. Each crow perched on him lives its own life in every animation (head turns, a preen, a ruffle, a little hop or wing
   shuffle), staggered so no two move together, and reacts to his big moves (they grip and flap when he lurches).
4. A once-animation starts and ends near the pose it comes from and goes back to (idle or glide), so the game's short
   blend is clean; no angle written the long way round (a bone never spins through a blend).
5. No root travel (the game moves him), except `sink`/`rise` going down and up, and `death` dropping to the ground.
6. Checked on every build: nothing passes through anything in any frame (arms through the coat, crows through the coat or
   hat or each other, the gourd through the body except while the sleeve reaches into the coat's dark on purpose); no
   snaps (a frame whose angular speed jumps far above its neighbours'); loops join; the hem never goes under the ground.
7. Previews for every animation: a GIF and a filmstrip, all on one page (`boss-previews/blightwood/trickster/animations/`).

**His face** (the user, November 30, 2026: "I want to make his face more animated, like his death and stuff: he should
open and close his mouth for stuff, make sad and mad faces"): 5G7's painted features are rigged (`trickmobs/rig.py`
`_face_rig`; the game reads none of these bones): `brow_l`/`brow_r` (lift, tilt, knit), `eye_l`/`eye_r` (each eye's
smear: squint, blink, widen along its slant) with `glow_l`/`glow_r` (its light: out = scaled to nothing), `mouth_l`/
`mouth_r` (the leer's corners up or down), `jaw` (the lower lip drops to open the mouth, a dark inside and lower teeth,
hidden at rest, showing) with `jaw_l`/`jaw_r` (the corners' lower lip pinching shut). Each moves only in the face's plane,
so nothing leaves the sack or flickers; at rest the face is exactly 5G7's. Every animation's face is `trickmobs/face.py`
(`FACES`, keyed by `tkit.record`), starting and ending on idle's (the sly leer as designed):
`dormant` slack and dark, a sad droop; `wake` a twitch, the eyes light and snap open wide as the head snaps up, the leer
spreads and the mouth cackles open, settling into the leer; `idle` the leer, a slow blink as the head turns, the raised
brow arching, a twitch of the scowling one; `glide`/`dash` a snarl (brows down, eyes narrowed, teeth bared; the dash's
wider); `hurt` a flinch (brows up, eyes squeezed, a gasp); `swipe`/`swipe3` mad (squinting in the wind-up, teeth
clenched), a roar on each blow, the biggest on the last; `swipe`'s ends sly, `swipe3`'s in a wide grin as he twirls;
`send_crows` glaring as he gathers, eyes flaring wide, a shout on the command; `lob` a sly grin and a wink as he lobs;
`laugh` eyes squeezed with glee, brows up, the jaw flapping open and shut with each cackle; `arm` eager, delighted at the
puff, a "heh" at the catch, a wide grin on the twirl; `sink` a breath in, a grin going down; `rise` eyes wide and a gasp
coming up; `rest` a slack, blank scarecrow's face, the mouth ajar; `pop` shock, then screwed up as it crumples; `death`
pain, a gaping, quivering scream, then sorrow (brows up in the middle, corners down, the mouth sagging open) as the eyes
close and their light goes out.

## The Plague Crow: `animation.plague_crow.<name>`

| Name | Loop | Length | Moments | What happens |
|---|---|---|---|---|
| `idle` | loop | 3.0 | | standing: head tilts and jerks, a preen, a ruffle, a little hop round |
| `hop` | loop | 0.5 | | hopping along the ground |
| `takeoff` | once | 0.5 | | a crouch, a spring and the first big wingbeats |
| `fly` | loop | 0.45 | | flapping flight |
| `glide` | loop | 1.2 | | wings out, small corrections, a flap now and then |
| `peck` | once | 0.45 | `hit` 0.25 | in the air or on the ground: rears back, stabs with its beak |
| `land` | once | 0.4 | | flare, feet forward, settles its wings |

No dive or death animation (the user, November 28, 2026: "it's just a regular crow, make it have a regular Minecraft death"): it dives in its `glide` and dies the vanilla way (tips over, flashes red).

**The regular crow is neutral** (the user, November 28, 2026): wild ones (its spawn egg) never attack first; they hop about and fly off when a player comes close; hurt, they peck back. **The boss's crows will get a buff later** (the user): keep their numbers (health, peck damage, speed) separate from the wild crow's in `TricksterTuning`, so they can be raised on their own. The boss's crows
attack his target, and crumble into a puff of feathers when he dies or is gone.

**The wild crow steals and sits up high** (the user, November 29, 2026: "neutral mob, doesn't do too much damage; make it
also steal items when you die, from your corpse, and hold it in its mouth and place it on top of trees; make it go on top
of mushroom caps and tree branches, or at the edge of the top of those mushroom caps and trees, to hang out"; only
`Mode.WILD`, never the boss's crows; every number `WILD_CROW_*` in `TricksterTuning`). Still neutral: it never attacks
first, and hurt it pecks back for half a heart. **Perching**: it mostly sits up high, on the top block of a tree
(`#minecraft:leaves`, `#minecraft:logs`), a branch (a log under a tree's top with air over it and on two sides) or a
giant mushroom's cap (vanilla's red and brown and Blightwood's Blightcaps), all in the block tag
`#dross:plague_crow_perches`, and above all **at the edge of the top** (a top block with open air beside it: the rim of a
cap, the edge of a canopy), standing a little out towards the edge and facing out. It looks round 20 blocks for one,
120 columns a tick, never loading a chunk (`CrowPerchSearch`), checks it fits there and has a clear way in (from the
open side, else from above; through a point straight over itself when the straight way is blocked), flies there
(takeoff, fly/glide, a slow descent and its `land`), sits 20-60 s looking about, sometimes hops along the top, then
moves to another perch (55%) or comes down to the ground (30%). On the ground it looks for a perch again after 10-30 s.
A player within 6 blocks still scares it off (to a perch at least 10 blocks from them if it finds one). **Stealing**
(`PlagueCrowLoot`): a dead player's dropped things are tagged `dross.corpse_loot` (not with keepInventory, nor if a
gravestone mod took them first); a wild crow within 48 blocks of the death (it needn't have seen it), on the ground or
perched, carrying nothing, claims the nearest item no other crow has, flies to it, lands beside it and pecks it up (the
whole stack). At most 3 crows steal from one death; the rest stays for the player. It **carries it in its bill**
(drawn on its `beak` bone in every animation: `client/PlagueCrowHeldItemLayer`; synced and saved as `Held`), only a
player within 3 blocks scaring it then, flies to a treetop or a cap's edge (the same search) and **sets it down there**:
an item lying on the leaves or the cap that never despawns and no crow takes again (tagged `dross.crow_stash`), then it
sits there like on any perch. With no treetop it can get to after 3 tries it puts it down where it is. Hit, it lets go
of its loot; dying, it drops it (both never despawn); carrying, it never despawns. It steals again only a minute after
putting its loot down.

**It circles over a hurt player** (the user, November 29, 2026: "crows will fly near, in a 10 block radius, to a low
player and glide above him for a bit; don't make it so you can get 100 crows on you, just a small feature"): a wild crow
carrying nothing, on the ground, perched or flying about, notices a survival or adventure player within 10 blocks at or
under 30% of their health (`WILD_CROW_LOW_*`; such a player doesn't scare it), and if fewer than 2 crows are over that
player already (`WILD_CROW_CIRCLE_CAP`) it flies over and glides in slow circles 3.5 blocks wide, 4 over them (over the
treetops there, at most 12 up), facing along its circle, for 8-15 s. It leaves when its time is up or the player heals
over 30%, goes 24 blocks off or dies (then it goes straight for their things), and goes back to its perching; it won't
circle again for a minute. It never attacks for this.

**It spawns by itself** (the user, November 29, 2026) in **Blightwood, the Silverwood Forest and the Cinder Wastes**, only
those: in their monster lists (`tools/terrain/worldgen.py`, "the Plague Crow": weights 16, 4 and 5 (about 1 monster spawn in 16, 11 and 20), groups of 1-3, on top
of each biome's own mobs' shares, no spawn cost in the Cinder Wastes), with its own rule (`PlagueCrowSpawns`): in any
light, on solid ground or leaves with room over it, on the land (not in caves, lairs or the sewers), never in the hub's
safe zone, never while 4 wild crows are within 64 blocks (`WILD_CROW_SPAWN_CAP`, `_AREA`). The Silverwood Forest's lower
monster limit (`dimension/DrossMonsterLimit`) doesn't count crows, so they never take the giants' room. Magma never burns
its feet. Its eyes follow where it spawns (Blightwood's oily green, else purple).

**Its eyes** (the user, November 28, 2026, like the moose's coat): a crow that comes into the world in Blightwood (or the
sewers under it) has **oily green** eyes, one anywhere else **glowing purple**, each eye **one flat colour** from every side (no shading or glint: the user, November 29; black in the texture, the colour in its `_glow` drawn unlit, `RenderType.eyes`); only the eyes differ (textures
`plague_crow.png` and `plague_crow_blight.png`, each with its `_glow`; `crowkit.materials(eyes="purple"|"oily")`). The same
spawn egg makes either, by where it's used; the boss's crows always Blightwood's (green), like the crows drawn on his coat. No mould on it (the user: its
"weird green spots"). (The boss's own perched crows are drawn in his texture: when his model is next built they should
get the eyes of where he lives.)

## Sound events

All original (the Rat King's `tools/ratking/ratkit/synth.py`, the Huntsman's `tools/huntsman/voicekit.py` for voices), in
`assets/dross/sounds/trickster/` and `.../plague_crow/`, each with a subtitle. The Java side looks each one up by name
(`ForgeRegistries.SOUND_EVENTS.getValue(new ResourceLocation("dross", name))`, skipping a missing one), so neither side
waits for the other.

- Boss, `entity.trickster.<name>`: `ambient` (a dry rasping breath, rustling straw, a low giggle), `laugh` (his cackle:
  the signature sound, several versions for the user to pick), `wake`, `hurt`, `shriek` (the real one found in the field),
  `death`, `swipe`, `glide` (cloth fluttering), `dash`, `send_crows`, `lob_pull` (a wet pull out of the coat), `lob_throw`,
  `gourd_burst` (a rotten splat and a poison hiss), `sink`, `rise`, `rest` (a slow creak of the pole, straw settling),
  `heal`, `clone_pop` (a puff of straw and a flutter of crows), `thud` (the empty coat dropping).
- Crow, `entity.plague_crow.<name>`: `ambient` (caws), `hurt`, `death`, `flap`, `takeoff`, `dive`, `peck`.

## Files and who owns them

| What | Owner | Files |
|---|---|---|
| Faces 5G1-5G7 (the frozen gallery) | face agents | `tools/trickster/trickdesigns/t05_g<N>_*.py` |
| Mobs 13, 16, 18 (frozen gallery) | mob agents | their `trickdesigns/tNN_*.py` |
| The crow's look | crow agent | `tools/trickster/trickkit/crowkit.py`; the flock on the coat in `trickdesigns/crowcoat_base.py` (`crows()` only) |
| The crow mob's rig, animations | crow agent | `tools/trickster/trickmobs/plague_crow.py` |
| The boss's rig, animation kit, generator | lead animator | `tools/trickster/mobs.py`, `tools/trickster/trickmobs/` (but `plague_crow.py`), `trickdesigns/crowcoat_base.py` (adding `s.part(...)` routing only) |
| Animation outputs | the generator | `assets/dross/{geo,textures,animations}/entity/trickmob/`, `boss/trickster/TricksterAnims.java`, `boss-previews/blightwood/trickster/animations/`, `.../crow/` |
| The fight (Java) | Java agent | `boss/trickster/` (but `TricksterAnims.java` and `TricksterSounds.java`), registrations, commands, GameTests |
| Sounds | sound agent | `tools/trickster/sounds.py`, `assets/dross/sounds/trickster/`, `.../plague_crow/`, `sounds.json`, `boss/trickster/TricksterSounds.java`, `command/TricksterSoundShowcase.java` |

`TricksterAnims.java` (generated by `tools/trickster/mobs.py`; the Java agent writes a hand-made placeholder of the same
shape until the generator runs):

```java
public final class TricksterAnims {
    public record Anim(String name, float seconds, boolean loop, boolean holdLast, java.util.Map<String, Float> cues) {
        public int ticks() { return Math.round(seconds * 20.0F); }
        public float cue(String key) { return cues.getOrDefault(key, 0.0F); }
        public int cueTick(String key) { return Math.round(cue(key) * 20.0F); }
    }
    public static final String MODEL = "trickster";           // geo/entity/trickmob/<MODEL>.geo.json
    public static final int CROWS = 12;                         // perched crow bones crow_0 .. crow_<CROWS-1>
    // where each perched crow's feet are at rest, in blocks in the model's frame (x its own left, y up, z its back;
    // the front is -z), so the server can launch a crow from its perch and land one back on it
    public static final float[][] CROW_PERCHES = { {x, y, z}, ... };
    // where the gourd is at the lob's release, the same frame
    public static final float[] GOURD_RELEASE = {x, y, z};
    public static final Anim DORMANT = ..., WAKE = ..., IDLE = ..., GLIDE = ..., DASH = ..., SWIPE = ..., SWIPE3 = ...,
            SEND_CROWS = ..., LOB = ..., LAUGH = ..., SINK = ..., RISE = ..., REST = ..., HURT = ..., POP = ..., DEATH = ...;
    public static final String CROW_MODEL = "plague_crow";
    public static final Anim CROW_IDLE = ..., CROW_HOP = ..., CROW_TAKEOFF = ..., CROW_FLY = ..., CROW_GLIDE = ...,
            CROW_PECK = ..., CROW_LAND = ...;
}
```

Commands (World site's `command/DrossCommand`, add-only): `/dross boss summon trickster`, a [Summon the Lord of the Flock]
button in `/dross boss arena bedrock`, `/dross showcase boss_animations trickster` (the boss frozen with a button per
animation), `/dross showcase crows` (Plague Crows, a button per animation), `/dross showcase boss_sounds trickster`.

Rules for everyone: Forge 1.20.1 / Java 17; colours from `DrossColors` (the plague's greens, decaying reds, bone beige;
never the Dross blue); shared files add-only; don't commit; only the Java agent runs Gradle (the others never do).
