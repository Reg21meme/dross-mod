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

**350 health** (the user, December 16, 2026; 300 before). Every boss rule applies (`boss/BossRules`, `DrossBoss`: the hit cap, more players, the 3-minute reset).
**Very fast and hits hard** (the user). A hit never skips a stage: the health stops at the line.

| Stage | Health | What it has |
|---|---|---|
| 1 | 100-80% (350-280) | glide, swipe, send the crows, rotten pumpkin (1 bomb), the scythe boomerang |
| 2 | 80-37.5% (280-131.25) | adds the Field of Scarecrows (4 clones; 3 before round 3) or the Scarecrow Posts in turn, the corn rising, the fake laugh, the line of crows, two bombs at once (round 4) |
| 3 | 37.5-0% (131.25-0) | 8 clones (5 before round 3), all three bombs at once, a third swipe, the crow torrent, two clones stalking the corn with him (round 4), blood red (round 4), faster still; the Last Laugh once at 10% |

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
   round for 5 s (Poison II; the Rat King's `PoisonCloud`). Stage 2: a fan of two (`lob2`, round 4); stage 3: three.
4. **Field of Scarecrows** (stages 2-3; about every 25 s, and at each stage line): he laughs and every crow on him bursts
   into the air, swirling over the field as one flock; he sinks into the ground in a burst of straw; then he and his
   clones (3; stage 3: 5) rise out of the ground together in a ring about 7 blocks round his target, all looking alike.
   The flock lands **only on the real one** (back on his own perches; the clones are bare: the user, December 16, 2026,
   "crows go only on the real one"; until then it was the other way round). Some clones attack (glide and swipe, 2.5 a hit); the others stand still in the scarecrow's rest pose, like him.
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
Rage Wand: he is a `RageLeader`; his clones and crows join his team. Boss bar ("Lord of the Flock", shown within 48
blocks): since December 18, 2026 the user's three drawn looks, one a stage (his head under his hat; his crows come; his
eyes burn red, the fill blood red), `tools/trickster/bossbars.py` writing `textures/gui/trickster_bar.png` and the
generated `boss/client/TricksterBarArt`, the bar named `boss.dross.trickster.bar.stage<n>` and renamed as his stage
changes (`TricksterTuning.barKey`), drawn by `boss/client/DrossBossBars`; `/dross showcase bossbars trickster` shows the
three (`TricksterBarShowcase`). Advancement and trophy: later.

## Round 2 (December 16, 2026): the laughs in time, the new moves, his home

The user, after playing the first fight: "why is the fight so basic", "his laugh animation needs to match the sound of
his laugh". Their picks of my list: **M1, M4, M5, M6, M7, M9, M11** and **his home** (a dead rotting crop field that
spawns in the world, him as the scarecrow in its centre, and a showcase); **350 health**; in the clone moves **the crows
go only on the real one**. Everything else is my judgement (the user: "you do what is best, make your own judgement");
each number is a labeled constant in `TricksterTuning`, easy to change. This section beats anything older above.

### The laughs, in time with their sounds
The old `laugh` (2.0 s) is gone: his laughs are 3-5 s long and his body stopped laughing while they went on. Now **one
animation per laugh the user picked**, each exactly as long as its sound's voice (not the echo tail), every syllable a
movement on its beat, the beats read from the shipped `.ogg` files themselves (`assets/dross/sounds/trickster/
laugh_<n>.ogg`, so they can't drift; written to `tools/trickster/trickmobs/laugh_beats.json`):

| Name | Its sound | About | Moments |
|---|---|---|---|
| `laugh_whisper` | `laugh.v4`, the whisper-scream | 3.10 s | `laugh` 0.0, `scream` 1.742 (the scream's start) |
| `laugh_rising` | `laugh.v1`, the rising cackle | 5.35 s | `laugh` 0.0, `peak` 2.175 (the long trill's start) |
| `laugh_manic` | `laugh.v3`, the manic stutter | 4.10 s | `laugh` 0.0, `split` 0.959 (its second squeak: the first burst ends at 0.278, too early for the copies to burst out) |

The sound starts on the animation's first tick (`laugh` 0.0). Whispered giggles: small shakes, the jaw just parting; each
"HA": a jolt of the shoulders and hat, the jaw snapping open on the beat and shut after; the trill and the scream: head
thrown back, jaw wide, the coat shaking; wheezes and squeaks: doubled over, a sleeve at his middle, gasping. The opening
plays `laugh_whisper`, stage 2's line `laugh_rising`, stage 3's line and the Last Laugh `laugh_manic`; any other laugh
(the field's, the posts') one of the three at random, with its own sound. He can't be hurt while he laughs (as before).
The showcase gets a button for each.

### The new moves
Damage in hearts (x1.15 in stage 2, x1.3 in stage 3, as before); cooldowns x `COOLDOWN_SCALE` by stage.

**M1 The scythe boomerang** (stages 1-3; his target 6-24 blocks off; cooldown 7 s). `throw_scythe`: he snatches the
floating scythe, winds it back over his shoulder and flings it; at `throw` it leaves him as an entity
(`dross:trickster_scythe`, drawn with the scythe's own model, spinning flat about its middle, its blade's poison-green
edge glowing, the rag streaming) from `SCYTHE_THROW_AT`, flying at about 1.1 blocks a tick to just past where his target
will be (leading it; at most 26 blocks; past it never more than `SCYTHE_OVERSHOOT_DIP`, 0.4 blocks, under its middle:
December 17, 2026, it carried on down its line into the ground), then back to him at about 1.0 a tick, homing on wherever he is. Blocks don't
stop it but a solid wall turns it back early; it goes through creatures, hitting each one once each way: 3 hearts, a
small knockback, Poison I for 2 s. Never his clones, crows or team. While it's out the renderer hides his scythe's bones
(a synced flag) and he can't swipe (the other moves go on). Back, it vanishes into his float spot and he plays
`catch_scythe` (if he's free; else it just reappears floating). After 5 s out it comes back whatever.

**M4 The corn rises** (stages 2-3; cooldown 30 s). `raise_corn`: he spreads his sleeves low and sweeps them up; at `corn`
dead corn bursts out of the ground in a disc 12 blocks round his target: `dross:blight_corn`, three blocks tall (parts
bottom, middle, top), on about two in three columns with room (solid ground, three blocks of air; it only replaces air
and soft plants, never a block entity, never in water). It's **fleeting** (block state `fleeting=true`): it withers away
from the disc's edge inwards after 20 s (stage 3: 25 s), on scheduled block ticks that are saved with the chunk (the
Colossus's `CinderLavaBlock` way), and at once when he dies, resets or the fight ends. Drops nothing. While the corn
stands he **stalks** it: `sink` into the corn, then the `stalk` loop (his whole body sunk into the ground so only the top
of his hat shows over the corn, gliding fast, the corn rustling and shedding where he passes), circling his target 5-8
blocks out for 2-4 s, then `stalk_out` (bursting up out of the corn) straight into a swipe; two or three lunges while it
stands, nothing else meanwhile. He can be hit while stalking (swing at where the hat is): a hit throws him out of it
(`stalk_out`, `hurt`). The corn is also the home field's crop, there with `fleeting=false` (permanent, decorative).

**M5 The fake laugh** (stages 2-3; target 4-16 blocks off; cooldown 20 s). He `sink`s in a burst of straw; 1.2 s later a
short giggle (`fake_laugh`) comes from a decoy spot 5 blocks to one side of his target, with a puff of straw and a few
feathers there; 0.6 s after it he bursts up 3 blocks behind his target on the other side (`burst_out`: fast, from fully
under the ground) and swipes at once. No room there: the nearest spot that has it.

**M6 The scarecrow posts** (stages 2-3): the clone moves now take turns, the Field of Scarecrows and the Posts (a stage
line is always the Field). He laughs (a random laugh), sinks, and in a ring 7 blocks round his target scarecrow posts
come up out of the ground (block displays: a weathered post of stripped dark oak and a crossbar, the same size as his
home's post, `POST_*` below; no blocks placed), 5 in stage 2 and 7 in stage 3, him on one, his clones on the others, all
rising (`rise`) then hanging on them (`posted`: like the dormant scarecrow, but eyes lit and a sly grin), **their heads
turning to follow the nearest player** (the renderer turns the `head` bone, smoothed, at most 75 degrees either way).
**Only he has crows** (his flock lands back on him). Posted clones don't attack. He heals as in the field. A clone hit:
it pops, and a puff of spores where it stood (a small `PoisonCloud`, 2 blocks for 3 s). Him hit: he tears off his post
with a shriek (`spring`, `hurt`), every post and clone goes and he fights on. Nobody finds him in 12 s (stage 3: 10):
everyone `spring`s off their posts at once and lunges at his target, the clones gliding and swiping for 4 s before they
pop. The posts sink away after.

**M7 The bombs** (the rotten pumpkin): stage 1 one bomb (`lob`, as now: he plucks `bomb_0` off his bandolier);
stage 2 two (`lob2`, round 4, December 18, 2026: `bomb_0` and `bomb_1`, a fan 18 degrees apart from `LOB2_RELEASE`);
stage 3 **all three at once**: `lob3` (his sleeve sweeps along the bandolier and takes all three, winds up and throws
them in a fan 18 degrees apart: three `RotGourd`s from `LOB3_RELEASE`); the bombs grow back on the bandolier after.

**M9 The crow torrent** (stage 3; target 3-14 blocks off; cooldown 15 s). `torrent`: he rears back, grips his lapels,
rips his coat open wide (the dark inside), leans in; from `pour` to `stop` a stream of crows bursts out of the coat at
his target from `TORRENT_FROM`: short-lived Plague Crows (a new `TORRENT` mode: no AI, flying straight out in a cone
about 22 degrees round his aim at 1.2 blocks a tick, gone in a puff of feathers after about a second; two a tick, never
more than 40 out) with feather and dark smoke particles. Every 4 ticks everything in the cone (12 blocks long) takes 1
heart and is pushed back a little; he turns after his target at most 3 degrees a tick while he pours, so it can be
side-stepped. The coat closes at the end.

**M11 The Last Laugh** (once, at 10% health, 35 of 350: the health stops there the first time, like a stage line). He
plays `laugh_manic` (he can't be hurt) and at `split` 7 copies of him burst out of him in a ring 6 blocks round
(TricksterClone attackers, each in a puff of straw), all of them carrying on the same laugh in time with his one sound.
**Only he has crows.** All 7 copies glide and swipe at his target. Hit him within 8 s: every copy pops, he shrieks, the
fight goes on (no second Last Laugh). 8 s pass: the copies burst into straw and spores and he heals 50.

### New animations (`animation.trickster.<name>`)
Same quality rules as below (curves, anticipation, follow-through, springs, crows alive, face, no clipping, clean
blends, the audit clear). Lengths are targets; the generated `TricksterAnims` is the truth. Every one ends where the
game goes next (idle, or as noted).

| Name | Loop | About | Moments | What happens |
|---|---|---|---|---|
| `throw_scythe` | once | 1.1 | `snatch` 0.16, `throw` 0.62 | his right hand snatches the floating scythe, winds it back over his shoulder, flings it spinning; from `throw` the scythe is gone from his model (scaled to 0); ends in idle without it |
| `catch_scythe` | once | 0.9 | `catch` 0.3 | the scythe whirls in from in front into his raised right hand, he twirls it once and lets it float (idle's float). As built: it starts where the thrown scythe vanishes, upright in its float spot, spinning its last turn about its middle and slowing; his right sleeve clamps on it as the spin runs out (`catch`), the catch knocking his sleeve up; he lifts it, twirls it once over in his fist and lets it float (a flat scythe there at the start would turn over in the game's blend from idle or glide) |
| `raise_corn` | once | 1.6 | `corn` 0.95 | sleeves spread low over the ground, then swept up (the corn bursts up at `corn`), a grin |
| `stalk` | loop | 1.2 | | his whole body far under the ground, only the top of his hat above the corn (its top 3 blocks over his ground): gliding, the hat cutting along like a fin, a little sway |
| `stalk_out` | once | 0.5 | `out` 0.16 | from `stalk`'s depth up out of the corn into his hover, scythe snatched, ending swipe-ready (the swipe follows at once). As built: he unscrews a turn as he bursts out, sleeves flung up, the scythe brandished in his fist, and lets it float again as he lands: it ends on idle's first pose, the swipe's own start (the swipe snatches it at its `snatch`) |
| `burst_out` | once | 0.6 | `out` 0.16 | from fully under the ground (`sink`'s end) up into his hover, fast and aggressive, scythe snatched, swipe-ready. As built: `rise` faster and harder (a lunge as he comes), ending on idle's first pose as `stalk_out` |
| `posted` | loop | 3.0 | | hanging on a post: arms out over its crossbar (`POST_CROSSBAR_Y`), head up, eyes lit, a sly grin, a slow sway; the head left free for the game's turn |
| `spring` | once | 0.7 | `free` 0.24 | tears free of the post and leaps forward into his hover |
| `lob3` | once | 2.0 | `reach` 0.35, `gourds` 0.9, `release` 1.45 | as `lob` but the sleeve sweeps the whole bandolier taking all three bombs (`bomb_0..2` shrink as he takes them, three gourds in his hand from `gourds`), a fan throw at `release`; the bombs grow back after |
| `lob2` | once | 1.9 | `reach` 0.35, `gourds` 0.66, `release` 1.3 | (round 4, stage 2's pair) as `lob3` cut short: the sleeve takes `bomb_0` then `bomb_1` (`bomb_2` stays on the rope), two gourds in his hand (`gourd`, `gourd_1`) from `gourds`, a quicker wind-up and the throw at `release` (two `RotGourd`s from `LOB2_RELEASE`); the two grow back after |
| `torrent` | once | 2.6 | `open` 0.6, `pour` 0.9, `stop` 2.0 | rears back, grips his lapels, rips the coat open (the coat's front parts wide: new bones as the animator needs), leans in, shaking as the crows pour out, then closes the coat |
| `crow_line` | once | 1.5 | `launch` 0.56, `stop` 0.96 | (the user, December 17, 2026: a later stage's line of crows that knock you back and fly back to him) his free right sleeve (the left carries the lantern) draws back across his chest as the coat coils to its left and leans back, his head held on his prey; the coat uncoils and the sleeve whips out to point straight ahead, the cuff flicking up, the fingers of mist flung open; he holds the point, the sleeve shaking a little, while the game sends one crow a tick from `launch` to `stop` out of the cuff's mouth (`CROW_LINE_FROM`), his head leaning in after it and the hat's brim tipping; then he lowers it into his hover. The scythe floats beside him throughout; his perched crows only ruffle (none leaves) |

The old `laugh` is removed (`laugh_whisper`, `laugh_rising`, `laugh_manic` above). `dormant` hangs on his home's real
post: its arms over the crossbar at `POST_CROSSBAR_Y`, as `posted`.

**Generated points** (blocks, the model's frame as `GOURD_RELEASE`): `SCYTHE_THROW_AT` (the scythe's middle at `throw`),
`SCYTHE_FLOAT_AT` (the floating scythe's middle in `idle`, where it comes back to), `LOB3_RELEASE` (the three gourds'
middle at `release`), `LOB2_RELEASE` (`lob2`'s two gourds' middle at its `release`), `TORRENT_FROM` (the open coat's middle at `pour`), `CROW_LINE_FROM` (his right cuff's
mouth at `crow_line`'s `launch`), `POST_CROSSBAR_Y` (the crossbar's height over
the ground in `posted`/`dormant`) and `POST_BEHIND` (how far behind his middle the post stands). The scythe's own model
(`geo|textures/entity/trickmob/trickster_scythe`, its pivot at its middle, lying flat) is exported with the boss's.
As built: `SCYTHE_THROW_AT` (-1.658, 4.003, -2.472), `SCYTHE_FLOAT_AT` (-1.616, 4.933, -2.022), `LOB3_RELEASE`
(-0.872, 5.572, -1.464), `TORRENT_FROM` (0.010, 3.941, -0.433), `POST_CROSSBAR_Y` 3.5, `POST_BEHIND` 1.8125, and three
more for the post: `POST_BAR_BEHIND` 0.8125, `POST_HALF` 1.0, `POST_TOP_Y` 7.0. The scythe's own model: its middle at its
origin, its snath along +x, its blade towards -z, lying flat (its spin a turn about the vertical).

**The post as built** (`trickmobs/post.py`, every block whole so the field builds exactly what he's fitted to; the
audit's `POST` check holds him and his crows out of it): a column of stripped dark oak logs from his ground up 7
blocks (`POST_TOP_Y`; a dark oak fence on top as a cap), its middle `POST_BEHIND` (1.8125) blocks behind his middle;
the crossbar three dark oak fences side by side (the middle one and one either side, `POST_HALF` 1) in the row one
block in front of the column (their middle `POST_BAR_BEHIND`, 0.8125, behind his middle), from 3 to 4 blocks over
his ground (`POST_CROSSBAR_Y` 3.5 their middle). He hangs with his sleeves over its end fences, his feet over his
ground (the entity at its usual hover). So in the field's template (its ground layer 0) the fences go in layer 4,
not 5, and nothing (cobwebs) in front of or under the crossbar's ends.

### His home: the Rotting Field
**Where**: Blightwood's second boss (the boss-site planner's slot 1, as the Emberdactyl's volcano is the Cinder Wastes'):
one in every group of 3 Blightwood patches, never the Rat King's patch, out forever (`BossSites.TRICKSTER_FIELD`; the
other kept patch still rolls for a regular sewer). Its fit test from the noise: Blightwood all round, gentle ground.
**What**: about 56 x 56 blocks of dead, rotting farmland (`tools/trickster/field.py` writes its template
`data/dross/structures/trickster_field/rotting_field.nbt` and its previews `boss-previews/blightwood/trickster/home/`):
rows of dead corn (`dross:blight_corn`, permanent) with paths between, withered patches of coarse and rooted dirt and
Sporeloam, rotting pumpkins and hay bales, a broken fence round it with gaps, a collapsed shed, a dry well, an
overturned cart, Blightcaps and cobwebs, **5-7 ordinary scarecrows** (fence posts, a hay bale body, a carved pumpkin
head, crossbar arms) dotted about as decoys, and at its centre **his post** (stripped dark oak logs and a crossbar, the
size in `POST_*`), where he hangs dormant facing the way in. Nothing floating, plants on soil, the lava and water rules
of the other templates. Built with the land (a structure piece fitted to the ground like the knight ruins': cut and fill
to its level, a block-a-step blend, trees that grew into it felled once).
**Him there** (`boss/trickster/home/`): a player (not a spectator) within 96 blocks, its land loaded, not beaten, not
Peaceful: he comes once, dormant on his post (the keeper, saved per field: beaten never again; removed without dying,
he comes again). He wakes as always (16 blocks, or a hit) and the opening plays: hooked on his post (not turning) until
his wake's `free` moment, then he floats `POST_DRIFT` (1 block) off it over 12 ticks, so `arm` and his laugh clear it
(December 17, 2026: at the post his hat went 5.4 units into its logs during `arm`, a crow 8 during `laugh_whisper`;
`Trickster.tickPostDrift`, only when a log stands where his post should be behind him). His reset takes him back onto his post,
dormant. **Locked** like the other bosses at home (`DrossBoss.lockedAs`, his own Oracle quest, below): a locked player
doesn't wake him and can't hurt him; the field's blocks are protected until he's beaten (`BossGrounds`).
**Commands**: `/dross showcase trickster_field` (the field built in front of you, him frozen on his post),
`/dross boss arena trickster` (the field built at once in front of you with a real dormant Lord of the Flock on his
post, never locked: for testing), `/dross goto lair trickster` (the nearest field's way in).

### His Oracle quest
Every boss has a quest (CLAUDE.md, step 19). **"The Lord of the Flock"** (`the_last_laugh`), a boss quest; since December 19,
2026 right after the Emberdactyl's ("Wings Clipped") and before "Defeat the Dross" (the user: "this boss is going to be
after the Emberdactyl"; first after the Rat King); Blightwood is already scouted, so no kill quest. He's "it" in every
line; the lines are the user's edits;
`OracleBoss.TRICKSTER`; its advancement **"The Last Laugh"** (challenge: "Silence the Lord of the Flock.", icon L1:
his hat with a crow on it), granted on his death to the player credited with it and everyone within 48 blocks (never `/kill`); his offer's
"Stand back..." line casts the medium spell that opens his home; the Ragged Seeker's three jokes about him and his line
once he's beaten. First drafts of every line; the user edits them.

### Round 3 (December 17, 2026): the user's look at round 2
The user, after playing round 2 (fight only: "don't spend time on" the quest and the field's spawning in the world):
- **Clones never attack** ("sometimes the clones attack me fix that"; `TricksterTuning.CLONES_ATTACK` false): in the
  Field they stand in the rest pose; in the Posts they stay on their posts, and when nobody finds him they pop
  (`TricksterClone.pop`) instead of springing off at you. The Last Laugh's 7 copies still attack (a picked move, M11:
  they're copies bursting out of him, not the field's clones).
- **The Field's poison** ("once he heals back a certain amount of health his clones explode into a poison floor ... or
  even if you hit the regular one"): once he has healed `FIELD_POISON_HEAL` (24) in the Field, or after
  `FIELD_POISON_AFTER_TICKS` (the time that takes, 8 s), every clone bursts into a poison cloud on the ground
  (`FIELD_POISON_RADIUS` 3 blocks, `FIELD_POISON_CLOUD_TICKS` 6 s, the Rat King's `PoisonCloud`, Poison I) and the
  field ends; **hitting a clone does the same to all of them** (`Trickster.wrongOneHit`, `poisonField`). Hitting him
  still pops them all harmlessly, as before.
- **The line of crows** (new, `CROW_LINE`, stages 2-3, target 6-22 blocks off, cooldown 13 s; "a later stage attack
  where he sends a line of crows that knock you back and go back to him"): `crow_line`: he flings his sleeve out and
  from `launch` to `stop` a straight line of crows streams out of it at his target's spot (locked at the first crow, led
  like the scythe), 1.5 blocks a tick, straight through his target's middle and on past it (6 blocks at most; coming
  down from his cuff, it ends where a crow would be 0.3 over the target's feet, `CROW_LINE_LOW`: the line is never
  tilted up, December 18, 2026, as tilted it flew over a crouching player or a cow 6-7 blocks off); each crow hurts
  what it touches once (1.5 hearts) and pushes it back and a little up, then turns round and flies back to him and goes
  into his coat in a puff of feathers (`PlagueCrow.Mode.LINE`, `TricksterTuning.CROW_LINE_*`; tests
  `crowLineHitsPushesAndComesHome` at 12 blocks and `crowLineHitsCloseIn` at 6). The 2-3 crows he sends to peck you
  stay as they were.
- **He laughs only at the stage lines** ("make sure he doesn't laugh randomly, he only laughs when he reaches a stage,
  each has its own laugh"): the whisper-scream as the fight starts, the rising cackle at stage 2, the manic stutter at
  stage 3. The Field and the Posts started on his own have no laugh (his crows burst off and he sinks at once), and his
  idle sounds lost their giggle (`sounds.py`, ambient picks 1 and 2). Kept: the Last Laugh's manic laugh (M11) and the
  fake laugh's decoy giggle (M5), both picked moves.
- **No wooden posts** ("they spawn in with the wood bar in the back, which I don't like, remove that, they just hang in
  the air"; `POSTS_WOOD` false): in the Posts he and his clones hang in the air in the `posted` pose; no post or
  crossbar rises. **More of them** ("stage 3 is a lot, stage 2 is less, maybe half"): the Field 4 clones in stage 2, 8
  in stage 3 (`FIELD_CLONES`); the Posts 5 and 9 in all with him (`POSTS_TOTAL`).
- **The animation row** ("in a row all of his animations being played on a loop"): `/dross showcase boss_animations
  trickster row`: a copy of him for every animation, in rows of 10 in front of you, each with a hay bale and a sign, each
  playing its own over and over (quietly; right-click one to see it again with its sounds; `Trickster.loopShowcase`).

### Round 4 (December 18, 2026): the user's look at round 3
The user, after playing round 3 (the fight only):
- **The Field's crows circle you** ("remove the crows for his clone standing still phase, it's a little too easy right
  now, just have them circle around above you then go towards him once you hit him"): from his field's laugh until it
  ends (the Field and the Posts), the flock circles over his target, following it (`Trickster.flockOverTarget`,
  `FLOCK_FOLLOW_EVERY`), and sits on nobody, him included (`fieldUnderway` now covers the rising, the Field and the
  Posts); once it's over (hit, or its time) they fly home to his perches. Until then they came down onto him alone,
  which gave him away.
- **A clone you hit pops alone, into poison** ("when I hit a clone it shouldn't ... break the others, I think it should
  drop a poison effect"; "the clones when they pop ... it should be the rat thing, his ability to spawn in poison ... on
  the ground where you hit the fake clone"): any clone hit bursts into the Rat King's `PoisonCloud` where it stood (the
  Field's 3 blocks round, 6 s; the Posts' and the others' 2 blocks, 3 s: `TricksterClone.popHit`), the rest standing
  on. The Field's timer (24 healed, or 8 s) still sets all of them off at once; hitting him still pops them harmlessly.
- **The stalk** ("make his stalk a 2 round thing instead of 3"; "when he does the circle thing in the maze make it so he
  doesn't have his scythe, since it's easy to tell where he is"; "after the first corn maze, for only the one where
  there is one, he is faster"; "for the harder version have clones of him that when you hit them have an area of
  poison, like the standing clones"): always 2 lunges (`STALK_LUNGES_MAX`); circling in the corn he has no scythe
  (`TricksterBody.isScytheStowed`, the renderer hides it; back as he bursts out); in stage 2 every corn after his
  first he stalks about 30% faster (`STALK_SPEED_FAST`, `STALK_TURN_FAST`); in stage 3 two clones come up in the corn
  with him, spread round his circle, without scythes, shedding corn and rustling like him (`STALK_CLONES`,
  `TricksterClone.spawnStalker`); one hit bursts into a poison cloud, and they burst up out of the corn with him and
  pop.
- **Bombs by stage** ("stage 1 he can throw 1 bomb, stage 2 he throws 2, and 3 he throws 3"): `lob` (1), the new
  `lob2` (2, a fan 18 degrees apart) and `lob3` (3).
- **His looks** (tools/trickster/looks.py, preview `boss-previews/blightwood/trickster/looks.png`): asleep on his post
  and dead, what glows green on him (his eyes, his claw, his lantern, his bombs, his scythe's edge) is the dead corn's
  hay beige, lit by the world (`trickster_dead.png`, `trickster_clear_dead.png`; "they should be that beige dead, like
  the color of the hay and dead crops, then it lights up"; "when he dies make the green ... disappear into gray or into
  the dead crop colour"); it lights up green as he wakes (his `glow`) and goes back to beige as he dies. In **stage 3**
  his green turns an evil blood red over 1.5 s during the manic laugh ("make the crows have red eyes, so does the boss,
  make all his green in his body and the scythe turn a greenish red evil"; `trickster_glow_red.png`,
  `trickster_clear_red.png`, `TricksterBody.isEvil`/`evil`, `EVIL_FADE_TICKS`), and with him his clones, his crows'
  eyes (`plague_crow_blight_glow_red.png`, `PlagueCrow.hasRedEyes`), his thrown scythe and his thrown gourds
  (`trickster_scythe_glow_red.png`, `rot_gourd_glow_red.png`); his poison stays green. Back to green at a reset.
- **When the torrent and the line of crows come** (the user asked): the torrent only in stage 3, at a target 3-14
  blocks off, every 15 s at most; the line of crows in stages 2-3 at 6.5-22 blocks, every 13 s at most.

### December 19, 2026: decisions and his trophies
- Kept in the fight: the Last Laugh and the fake laugh; the stage 3 poison ring has no gaps.
- His tears thinner (T1), his spawn egg F2-2, his advancement icon L1, his head the mod's icon and logo.
- His trophies (`dross:trickster_trophy`, `boss/trickster/trophy/`): the user's five picks of fifteen candidates,
  baked still by `tools/trickster/trophy_game.py` (CLAUDE.md, step 20): 1 Hanging Asleep, 2 Tornado of Crows, 3 The
  Split, 4 The Fallen Coat, 5 The Harvest; No. 1 for each victor.

### Who builds what tonight (worktrees, merged into trickster-designs)
- **Animator** (Opus): `tools/trickster/trickmobs/`, `mobs.py`, the generated model, animations, textures and
  `TricksterAnims.java`, the scythe's own model, the laugh beats, the previews and GIFs.
- **Fight** (Sonnet): `Trickster.java`, `TricksterClone.java`, `TricksterBody.java`, `TricksterTuning`, `TricksterMove`,
  `client/`, the scythe entity, `dross:blight_corn` (block, its texture from `tools/trickster/corn.py`, its assets),
  the posts' displays, the torrent crows, the Last Laugh, the field's crows, 350 health, the new sounds in
  `tools/trickster/sounds.py`, the fight's GameTests.
- **Home** (Sonnet): `tools/trickster/field.py`, the field's structure, piece, placement and planner use, `home/` (keeper,
  data, `TricksterHome`), `BossGrounds`, the three commands, its GameTests.
- **Quest** (Sonnet): the quest, its lines, advancement, Seeker jokes, `OracleBoss.TRICKSTER`, the quest tests.
- **Glue** (me, at the merge): `Trickster.lockedAs()`, his reset at home and his death calling `TricksterHome`.

## Animations (the boss): `animation.trickster.<name>`

Lengths are targets (the animator may change them by up to about 20%; the generated `TricksterAnims` is the truth).
Moments are seconds from the start; the game acts on the generated values.

| Name | Loop | Length | Moments | What happens |
|---|---|---|---|---|
| `dormant` | loop | 4.0 | | hanging still as a scarecrow on his post (round 2: the real post, trickmobs/post.py), his sleeves over its crossbar, head bowed, hem stirring in a breeze, crows preening; no scythe |
| `wake` | once | 2.4 | `eyes` 0.5, `crows` 0.8, `free` 1.9 | head snaps up, eyes light, a shudder runs down the coat, crows flap up and resettle, sleeves drop into guard, lifts off |
| `idle` | loop | 3.2 | | hovering: a slow bob, sleeves drifting, hem rippling, hat settling, each crow alive on its own |
| `glide` | loop | 1.6 | | leaning into the glide, sleeves trailing back, hem and tails streaming behind |
| `dash` | loop | 0.8 | | the fast lunge: leaning hard, sleeves swept back, the coat whipping |
| `swipe` | once | 1.3 | `hit1` 0.42, `hit2` 0.78 | the scythe drawn back, swept across his front, then back the other way, follow-through, back to guard |
| `swipe3` | once | 1.9 | `hit1` 0.42, `hit2` 0.78, `hit3` 1.18 | as `swipe`, then a full spin with the scythe at arm's length and a twirl back into guard |
| `send_crows` | once | 1.6 | `crows` 0.6 (each crow's own moment from 0.6 to 1.0: `crow_<i>`) | the coat flares, arms flung up and out, the crows launch one after another |
| `lob` | once | 1.8 | `reach` 0.35, `gourd` 0.7, `release` 1.25 | sleeve plunges into the coat's dark, pulls out the gourd (the `gourd` bone shows from 0.7), winds up, lobs, follows through |
| `laugh` | (removed in round 2) | | | replaced by `laugh_whisper` 3.10 s, `laugh_rising` 5.35 s and `laugh_manic` 4.10 s (round 2's laughs, above), each in time with its sound |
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

## December 19, 2026: close-up shares and poison

The user's shares for his moves close up (under 6.5 blocks; mid, far and very far unchanged; `TricksterTuning.*_WEIGHTS`):
- Stage 1: swipe 55, send crows 25, scythe throw 10, gourd bomb 10.
- Stage 2: swipe 44, send crows 15, gourd bombs 11, corn 10, fake laugh 10, crow line 10.
- Stage 3: swipe 37, crow torrent 25, crow line 10, fake laugh 10, gourd bombs 9, corn 9 (no sending crows close up or mid;
  its mid share went to the crow line too, which is 50 there).
For this the scythe throw and the crow line can start from 3 blocks (`SCYTHE_MIN`, `CROW_LINE_MIN`; 6 before).
Poison never takes hold of it (`Trickster.canBeAffected`).
Very far (over 24 blocks; the user, December 19, 2026): he dashes in from there too, so a player who keeps back isn't only
rained on with bombs: stage 1 send crows 40, gourd bomb 40, dash 20; stage 2 send crows 40, gourd bombs 45, dash 15;
stage 3 send crows 35, gourd bombs 40, dash 25. The dash reaches 40 blocks now (`DASH_MAX`; 20 before) and lasts up to
3 s (`DASH_MAX_TICKS` 60; 2 s before), about 40 blocks at its speed.
His crows out flying (circling, going home, going for someone) pass through blocks (`PlagueCrow.phasesThroughBlocks`;
the user: one got stuck on a fence post in the corn); wild crows don't. The corn's stalk 20% faster in every stage
(`STALK_SPEED` 0.6, `STALK_TURN` 0.108, `STALK_SPEED_FAST` 0.78, `STALK_TURN_FAST` 0.1404, `STALK_LUNGE_SPEED` 0.66).
Damage (the user, December 19, 2026): gourd bomb 4.5 hearts (+0.5) and Poison II 5 s on whatever it hits; scythe throw
4.2 (+1.2) and its poison Poison II; crow line 2 (+0.5); crow peck 2.5 (+1); the Last Laugh's copies' rakes Poison II
6 s, and the clouds they leave Poison II for 8 s (Poison I, 3 s before).
His swipe's rakes +0.5 hearts (4 / 4.5 / 5); stage 2's damage x1.2 (x1.15 before), stage 3 x1.3 (the user, December 19, 2026).
