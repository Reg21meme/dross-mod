# Animating the Lord of the Flock

How to make one of the boss's animations with the kit in this folder. The fight's contract (every animation's name,
length, moments, and the bones the game reads) is `tools/trickster/BOSS_PLAN.md`; the generator is
`tools/trickster/mobs.py`. Read `a_move.py` first: it has the six movement animations made with everything below.

## The files

| File | What it is |
|---|---|
| `rig.py` | the skeleton: the gallery design (`trickdesigns/crowcoat_base.py` + a face module, 5G1 by default) built onto bones; `rig.Rig` lists its springs and crows |
| `tkit.py` | the kit: curves, posing helpers, the spring baker, `record()` |
| `crowlife.py` | the perched crows' own lives (`Life`), and what an animation makes them do (events) |
| `face.py` | his face: its numbers, the expressions, and every animation's face over time (`FACES`; `record()` keys it) |
| `audit.py` | the checks run on every build (clipping, the floor, snaps, loop seams, spins in blends) |
| `a_move.py` | dormant, wake, idle, glide, dash, hurt (done) and the shared poses `idle_pose`, `dormant_pose`, `glide_pose` |
| `a_melee.py` | swipe, swipe3 (placeholders) |
| `a_cast.py` | send_crows, lob, laugh (placeholders) |
| `a_field.py` | sink, rise, rest, pop (placeholders) |
| `a_death.py` | death (placeholder) |
| `a_torrent.py`, `a_crowline.py` | torrent; crow_line (the crow line: a fling and a point, the crows out of his right cuff; `CROW_LINE_FROM`) |

A placeholder holds idle's first pose for the contract's length, with the right moments, so the game always finds it.
Replace one by writing the function (same name) and deleting `PLACEHOLDER = True` once the module has no placeholders
left (the previews' captions read it).

## Building and looking

```
python tools/trickster/mobs.py --no-gif            # everything but the GIFs: model, all 16 animations, audit, Java, strips
python tools/trickster/mobs.py --gif swipe,swipe3  # and GIFs of just these
python tools/trickster/mobs.py --no-audit --no-gif # quickest, while trying things
```

Previews go to `boss-previews/blightwood/trickster/animations/` (`index.html`, `trickster_animations.png`, a GIF each).
The GIFs are sampled from the keyframes the game reads, 20 frames a second. Look at them closely; a filmstrip hides a
snap. Never run `build.py` without `--board` or `--quick`, and never Gradle.

## The skeleton

Bedrock units (16 a block), y up, the front faces -z, its own left is +x. The entity stands on the ground; the coat
floats about a block up in the model itself.

```
root                         the entity's feet. Don't move it (the game moves him), except sink/rise/death.
  float      (0, 60, 1)      the hover: bob it (position y), lean the whole coat (its rotation)
    body     (0, 62, 1)      the upper coat; twist and lean it against float for an S-curve
      skirt  (0, 58, 0.5)    SPRING: the lower coat, swinging under the body
        tail_<k>[_<j>]       SPRING chains: the hem's tails (0-3 back, long, 2-3 pieces; 4-7 front; 8-11 sides)
        sash_knot > sash_rag_<k>_<j>    SPRING chains
      mantle_rag_<k>         SPRING: the mantle's tatters (0-5 back, 6-9 sides)
      fringe_l, fringe_r     SPRING: the epaulettes' fringes
      head   (0, 79, -0.5)   the face, pivoting at the neck. Its painted features are on the face rig's bones (all
                             keyed by face.py through record(); rig._face_rig made them from 5G7's materials):
        brow_l, brow_r       each brow: lift (position y), tilt (rotation z: + raises its inner end), knit (position x)
        eye_l, eye_r         each eye's smear of paint, its rest rotation along the eye's slant: scale y squints,
                             blinks and widens it (along its slant); rotation z tilts it
          glow_l, glow_r     the eye's green glow: scale (0,0,0) puts that eye's light out (dormant, death)
        mouth_l, mouth_r     the leer's corners (their upper lip, red and teeth): rotation z turns a corner up or down
        jaw                  the lower lip, the lower teeth and the mouth's dark inside: position y down opens the mouth
          jaw_l, jaw_r       the corners' lower lip: turned with its corner, and back up as the jaw drops (pinch)
        hat  (0, 96, 0.5)    SPRING (rotation and a little position): rocks and bounces on the head
          hat_rag_l, _r      SPRING
      arm_<s>  (+-11, 71, 1)     the sleeve's upper part (s = l, r); key it
        fore_<s> (+-19, 66, -3)  SPRING with your keyed pose as its target: the forearm, lagging the arm a little
          hand_<s> (+-27, 63, -9) SPRING (target keyed): the cuff
            mist_<s><k>_a, _b    SPRING (target keyed): the four fingers of mist, two pieces each
            lantern_chain > lantern   (left hand) SPRING pendulum: the lantern, always hanging
            gourd                (right hand) the rotten gourd: kept at scale 0 except where record(gourd=...) shows it
      crow_<i>               each perched crow's root (its feet), on the bone it sits on (body, hat, fore_l...), with
                             crow_<i>_body, _head, _beak, _wing_l, _wing_r, _tail, _legs (crowkit). Leave them to
                             crowlife (below).
```

Rotation signs, as written in the file (Bedrock degrees on top of rest):

* rot x + tips a bone's top towards the front (-z); a part that hangs swings its bottom back.
* rot y + turns its front to its own right (-x). So turning to its own LEFT is rot y -.
* rot z + rolls its top to its own left (+x).

`tkit.lean(p, bone, fwd=, left=, turn_left=)` says it in words: use it.

## An animation, step by step

```python
from . import a_move, crowlife, tkit
from .tkit import Pose, curve, lean, ring, Wind

def swipe(rig):
    T = 1.3
    base = a_move.idle_pose(rig, 0.0)              # start and end at idle's first pose

    def frame(t):
        p = a_move.copy(base)
        # the left rake: wind up (anticipation), hold, strike (a "hit" key arrives at full speed), follow through
        r = curve(t, [(0.0, 0.0), (0.22, -1.0), (0.3, -1.0), (0.42, 1.0, "hit"), (0.6, 0.8), (0.9, 0.0)])
        lean(p, "body", turn_left=-14.0 * r)
        ...
        return p

    return tkit.record(rig, "swipe", T, frame, loop=False, start="idle", end="idle",
                       crows=crowlife.Life("alert"),
                       meta=dict(hit1=0.42, hit2=0.78, hits=[0.42, 0.78]))
```

`frame(t)` returns a Pose of the bones YOU drive. Everything else is added by `record()`:

1. **Springs** follow their parents: every spring bone is baked from its parent's real motion towards the pose you
   gave it (rest if you gave it none), pulled by gravity and the wind, swung by its pivot's acceleration. You get the
   lag, overshoot and settle for free; key only the primary motion. On a spring bone (`fore_*`, `hand_*`, `mist_*`,
   `hat`) your keyed rotation is its *target*: it gets there a little late and overshoots.
2. **Crows** live on their own (`crows=crowlife.Life(mood)`), and react to your lurches by themselves.
3. **The gourd** is hidden (`gourd=lambda t: ...` returns its scale where you show it).
4. **Keys**: 40 frames a second, each angle written so nothing turns the long way round, thinned to keyframes.

`record()` arguments:

| argument | meaning |
|---|---|
| `loop` | True: a loop (simulated until it repeats itself, so it joins seamlessly). False: plays once |
| `start` | a once-animation's springs begin as that loop's are at its start (`"idle"`, `"glide"`, `"rest"`...) |
| `end`, `settle` | its springs ease onto that loop's first pose over the last `settle` seconds |
| `wind` | a `Wind(base=(x, y, z), gust=, cycles=, period=)`: a steady push (a glide's rush of air: +z is back) and a breeze. Keep `period` = the loop's length so the loop joins |
| `overrides` | `{kind or bone: {setting: value}}`, e.g. `{"mist": dict(freq=5.0)}` to make the fingers snappier in a rake, `{"hat": dict(limit=20)}` |
| `pinned` | spring bones taken exactly as you keyed them (no spring) |
| `crows` | a `crowlife.Life` |
| `gourd` | `t -> scale` (0 hidden, 1 shown) |
| `meta` | the moments the game reads (the contract's names: `hit1`, `release`, `crow_3`...) plus `hits` ([seconds] where a blow is meant to stop dead: the snap check skips them) and `gourd_inside` ((from, to): the gourd may be inside the coat then) |
| `face` | `t -> his face` (face.py's numbers); by default `face.FACES[name]`, the animation's own |

Spring settings are `tkit.SPRINGS` (freq Hz, zeta damping, g gravity, wind, inertia, limit degrees...). Change them
there only for all animations; per animation use `overrides`.

## The helpers

* `tkit.curve(t, keys)`: a smooth curve through keys `[(time, value), ...]`; it eases out of its first key, into its
  last, slows only where it turns round. `(time, value, "hit")`: arrives at full speed (a blow landing). Build every
  move from these: anticipation key, hold (two keys with the same value), strike, follow-through key past the end
  value, settle.
* `tkit.loop_curve(t, keys, length)`: the same, looping (for loops).
* `tkit.overshoot(u, amount)`: 0..1 from rest, overshooting and settling back at rest.
* `tkit.ring(t, t0, freq, decay, amp)`: a decaying shake that starts from rest (a shudder). Keep freq under 6 Hz: the
  game reads 40 keys a second, quicker shakes alias.
* `tkit.wave(t, period, phase)`, `tkit.smooth`, `tkit.ramp`, `tkit.bump`.
* `a_move.sleeve(rig, p, side, upper_dir, fore_dir)`: points a sleeve's upper and fore parts along model-frame
  directions (the left's; the right's are mirrored), e.g. `(0.62, -0.62, 0.48)` out, down and back.
* `a_move.curl(rig, p, bone, deg)`: curls a finger of mist down (negative: opens it). `a_move.fingers(...)`: all four,
  in a ripple.
* `a_move.blend(pa, pb, w, bones)`: one pose turned towards another (shortest way; w > 1 overshoots).
* `tkit.aim(m, p, bone, rest_dir, to_dir)`: points any bone's rest direction along a model-frame direction.
* `tkit.point(m, pose, bone, p)`: where a bind point ends up in a pose (for a release point).

## His face

`face.py` has his face as a few numbers (`FACE`: each brow's lift and tilt, the knit, how open each eye is, the eyes'
slant, the glow, the light, each corner's grin, the jaw, the pinch, the jaw's tilt), the expressions (`NEUTRAL` is the
face as designed: idle's; `SLY`, `GLEE`, `GRIN`, `MAD`, `SNARL`, `ROAR`, `SHOUT`, `WIDE`, `PAIN`, `SHOCK`, `SAD`,
`SCREAM`, `BLANK`, `DORMANT`, `WINK`), and every animation's face (`face_<name>(t)`, in `FACES`): expressions eased one
into the next with `track([(t, expression[, "hit"]), ...])` (the kit's curves), with `blink()` and a jaw working open
and shut (`beats()`) on top. `record()` keys it on every frame. A new animation: add its `face_<name>` (start and end
on `NEUTRAL`, as idle is at its start; a loop's face must repeat), and time its beats to the body's (the mouth open on
the blow, the shout, the cackle). Keep the jaw under `JAW_MAX`.

## Crows

`crowlife.Life(mood, events=[...])`. Moods: `"calm"` (preening), `"alert"` (head turns, hops), `"hunker"` (into the
wind), `"still"`. Events:

* `("burst", t0, t1)`: all burst up off their perches at about t0, flap over them, land back about t1 (staggered).
* `("flap", t0, t1, strength)`: an alarm flap where they stand.
* `("launch", i, t)`: crow i crouches and springs off at t (send_crows: the game takes it from there and hides its
  perch; set `meta["crow_<i>"] = t` to match).
* `("hide", t)`: all gone from t (death, after its scatter).

Each crow is on its own clock: never key them in sync. A crow's root never goes down (its feet stay on its perch; it
crouches with its body).

## The quality rules (BOSS_PLAN.md; the audit checks the first four)

1. Nothing passes through anything: sleeves, cuffs and fingers never into the coat or the head; the lantern never into
   the coat; crows never into anything; the gourd only inside the coat while the sleeve reaches into its dark
   (`gourd_inside`). If a sleeve must cross the body, swing it out in front of it.
2. No snaps: no frame where a part's speed jumps (keys from curves; a "hit" only at a real impact, listed in `hits`).
3. Loops join (record does it for springs; your own motion must be periodic: `loop_curve`, `wave` with whole cycles).
4. A once-animation starts and ends at idle's first pose (`base = a_move.idle_pose(rig, 0.0)` and keys back to 0), or
   ends running into idle as `wake` does; nothing written a turn away (the audit's SPIN).
5. Anticipation before every big move, a short hold on each key pose, follow-through and overshoot after; the body
   leads, the head and sleeves lag a beat; vary the timing between the two sides.
6. No root travel; keep `float` within a couple of units except sink/rise/death.

## After editing

Run `python tools/trickster/mobs.py --no-gif` and read the audit lines (`CLIP`, `FLOOR`, `SNAP`, `SEAM`, `SPIN`): fix
every one in your animations. Then render your GIFs and look at them frame by frame. `TricksterAnims.java` is
regenerated from the `meta` you gave (keep the contract's moment names).
