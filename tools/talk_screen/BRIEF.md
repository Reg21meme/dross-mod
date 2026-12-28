# Dross talk screen: the design brief (shared by every designer)

## What we're making
Dross is a Minecraft mod (Minecraft 1.21.1). Today you talk to its NPCs (the Blind Oracle, the Dross Trader, and more later) through lines in chat. The user wants a dialogue SCREEN instead. You make DESIGN MOCKUPS only, no Java. They are interactive artboards on a Design canvas, and the user will pick one of 20.

## What every design must do (keep it basic)
- It opens when the player right-clicks an NPC.
- It's built for ANY NPC, now and later. It shows:
  - the NPC's name and a short title line;
  - the NPC itself (a picture, or its live 3D model);
  - the NPC's current line;
  - the player's replies (each gives a different answer);
  - ONE "Quests" button;
  - a way to close: an X button plus a "Goodbye" reply. In the game, Esc also closes it.
- Nothing else: no trading, no inventory, no chat log.

## The sample script
Use these words exactly in every design, so the designs compare fairly.
- NPC name: `The Blind Oracle`. Title line: `Survivor of the Dross · The Hub`
- Greeting: `Footsteps I don't know, and the hum of the rift on you. Welcome, traveller. No one has walked in from outside in a very long time.`
- Replies:
  - `Who are you?` → `They call me the Oracle, though my eyes went dark long ago. We were on the wrong side of the door when it shut.`
  - `What is this place?` → `The Dross. A world of endless night. Long ago it went to war on the other worlds, and we locked it away. Now it is waking again.`
  - `Goodbye.` → closes the screen.
- The `Quests` button opens the quest view:
  - quest name `The Forest Giants`;
  - text `Giants walk the silver forest around us, tall as its trees. Bring down three of them.`;
  - progress `1 / 3 fallen`, ideally with a small pixel progress bar;
  - a `Back` button to the talk view.
- Closed view: the screen is gone. Only the world (the backdrop) is left, with one small button, `Talk to the Oracle`, that opens it again so viewers can replay.

## Making it work on the canvas (interactive)
- **State.** The logic class keeps two values:
  - `view`: `'talk'`, `'quests'` or `'closed'`;
  - `line`: `'greet'`, `'who'` or `'place'`.
- **What each control does.**

  | Control | Sets |
  |---|---|
  | A reply | `line` |
  | "Goodbye." and X | `view: 'closed'` |
  | Quests | `view: 'quests'` |
  | Back | `view: 'talk'` |
  | Reopen button | `view: 'talk'` and `line: 'greet'` |

- **What `renderVals()` returns:**
  - one flag per view: `isTalk`, `isQuests`, `isClosed`;
  - `npcLine`, the current line's text;
  - the handlers.
- **Views.** Each view sits in its own `<sc-if>`.
- **Optional.** The reply just picked may look "already asked", for example dimmer. To do it, precompute per-reply style strings or flags in `renderVals()`.

## A Minecraft-ready look
The real screen will be drawn with pixel textures and Minecraft's font.

**Grid**
- The artboard is a 1280×720 game window at GUI scale 3: 1 GUI pixel = 3 CSS px.
- Every size, position, border and gap is a multiple of 3 px.

**Hard pixel edges**
- No `border-radius`. Stepped corners made of 3-px notches are fine.
- No blurred shadows. Hard offset shadows are fine, e.g. `box-shadow: 3px 3px 0 #02060F`.
- No smooth gradients: use flat colours, or 2–4 hard bands.
- No CSS `filter`, `blur` or `backdrop-filter`.
- Flat translucent fills are fine (Minecraft can draw them).

**Text**
- The Google Font "Pixelify Sans" stands in for Minecraft's font:
  - body text: font-size 24px, line-height 27px;
  - big titles may be 48px.
- Minecraft draws text with a hard shadow: `text-shadow: 3px 3px 0 <a dark colour>`.
- You may use "Silkscreen" for names or titles only. It stands for a custom Dross bitmap font.
- Load the fonts with exactly this one line in `<helmet>`:
  `<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Pixelify+Sans:wght@400;600&family=Silkscreen&display=swap">`
- Width budget: at 24px Pixelify Sans a character averages about 13 px, so a 600-px-wide box holds about 45 characters a line.

**Colours** (the Dross's electric blue)
- Main `#2E6BFF`, deep cobalt `#0B2A9E`, highlight `#7FA8FF`.
- Night darks `#050C22`, `#0E1E58`, `#02060F`.
- Text `#FFFFFF` or `#DCE6FF`. Muted text no dimmer than `#9DB4F0` on the darks.
- NOT cyan or teal.
- Text contrast at least 4.5:1.

**The world behind**
- The artboard's bottom layer is the backdrop picture: an `<img>` at `position: absolute; inset: 0`.
- Decide how much your screen dims it. Minecraft 1.21 normally blurs and darkens the world behind a screen; a talk screen may leave it clear. It's your call; say which in your report.

**The NPC**
- In the real game the screen can draw the NPC's live 3D model, like the player in the inventory, turning to follow the mouse.
- In the mockup, use the pictures below, always with `image-rendering: pixelated`:
  - the full figure for a "live model";
  - the bust for a portrait.
- Scale them by whole numbers or simple halves only (e.g. 96×211, 192×422, 288×633).

**Buttons and icons**
- Buttons are real `<button type="button">` elements. Hover styles go through a class in `<helmet>`.
- Icon-only buttons get an `aria-label`.
- Icons are inline SVG made of `<rect>`s with `shape-rendering="crispEdges"`, never emoji.

**No design notes on the artboard**
- No "Design 07", no notes, no rationale: just the game screen.

## The pictures
They're already uploaded. Use these exact URLs in `src`. Look at the local copies with your Read tool.

| Picture | URL | Local copy |
|---|---|---|
| The backdrop, the game world (1280×720) | `/_blob/dbc437b58eba8caeb05a3ad9acb28a8b` | `assets/backdrop.png` |
| The Oracle, full figure, transparent (192×422) | `/_blob/1bc7d16526357488a7b9514825ffd793` | `assets/oracle_full.png` |
| The Oracle, head and shoulders, transparent (192×198) | `/_blob/438267ce85b488e99c7e2c84e4d24df4` | `assets/oracle_bust.png` |

The Oracle is an old villager-shaped figure in white and grey robes with electric-blue bands. He wears a blue blindfold band over his eyes.

## The file format (a Design canvas artboard, `.dc.html`): follow it exactly

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Rift Box: Dross talk screen</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Pixelify+Sans:wght@400;600&family=Silkscreen&display=swap">
<style>
body{margin:0}
.d01 button{cursor:pointer}
.d01 .reply:hover{background:#2E6BFF}
</style>
</helmet>
<div class="d01" style="position: relative; width: 1280px; height: 720px; overflow: hidden; font-family: 'Pixelify Sans', monospace; color: #FFFFFF">
<img src="/_blob/dbc437b58eba8caeb05a3ad9acb28a8b" alt="" style="position: absolute; inset: 0; width: 1280px; height: 720px; image-rendering: pixelated">
<sc-if value="{{ isTalk }}" hint-placeholder-val="{{ true }}">
  <div style="position: absolute; left: 96px; bottom: 48px; ...">
    <p style="margin: 0; font-size: 24px; line-height: 27px">{{ npcLine }}</p>
    <button type="button" class="reply" onClick="{{ askWho }}" style="...">Who are you?</button>
  </div>
</sc-if>
<sc-if value="{{ isQuests }}" hint-placeholder-val="{{ false }}">
  ...
</sc-if>
<sc-if value="{{ isClosed }}" hint-placeholder-val="{{ false }}">
  ...
</sc-if>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":1280,"height":720}}'>
class Component extends DCLogic {
  constructor(props) { super(props); this.state = { view: 'talk', line: 'greet' }; }
  renderVals() {
    const lines = {
      greet: "Footsteps I don't know, and the hum of the rift on you. Welcome, traveller. No one has walked in from outside in a very long time.",
      who: "They call me the Oracle, though my eyes went dark long ago. We were on the wrong side of the door when it shut.",
      place: "The Dross. A world of endless night. Long ago it went to war on the other worlds, and we locked it away. Now it is waking again."
    };
    const s = this.state;
    return {
      isTalk: s.view === 'talk', isQuests: s.view === 'quests', isClosed: s.view === 'closed',
      npcLine: lines[s.line],
      askWho: () => this.setState({ line: 'who' }),
      askPlace: () => this.setState({ line: 'place' }),
      openQuests: () => this.setState({ view: 'quests' }),
      back: () => this.setState({ view: 'talk' }),
      close: () => this.setState({ view: 'closed' }),
      reopen: () => this.setState({ view: 'talk', line: 'greet' })
    };
  }
}
</script>
</body>
</html>
```

Rules that fail silently if broken:
1. **The file's skeleton**
   - Keep `<script src="./support.js"></script>` in `<head>` EXACTLY.
   - Close every non-void element and quote every attribute.
   - The root is fixed at 1280×720 px.
2. **Holes**
   - `{{ hole }}` is a dotted lookup into what `renderVals()` returns, and nothing else.
   - Never an expression: `{{ !x }}`, `{{ a + b }}` and `{{ fn() }}` fail silently. Compute the value in `renderVals()` and return it by name.
3. **Literal text**
   - Fixed copy stays literal markup: button labels, the name, the title line, the quest text.
   - Only the changing NPC line (and any per-state style) comes from `renderVals()`.
4. **Events**
   - Write `onClick="{{ handler }}"`: camelCase, the whole value, and the handler is a function from `renderVals()`.
5. **Branches and repeats**
   - Branch with `<sc-if value="{{ flag }}" hint-placeholder-val="{{ true }}">`.
   - Repeat with `<sc-for list="{{ items }}" as="item" hint-placeholder-count="3">` and `{{ item.x }}` inside.
   - Always set the `hint-*` attributes.
   - A per-item handler is a function on each item: `onClick="{{ item.pick }}"`.
6. **Styles**
   - Inline `style="…"` for each element's look.
   - `<helmet><style>` holds only the page basics, hover states and a few shared classes. Keep it under 25 lines besides the font link.
   - Lay out groups with flex or grid plus `gap`.
7. **The logic class**
   - Always include the `<script type="text/x-dc" data-dc-script>` block.
   - Classic JS: `class Component extends DCLogic`, no imports.
   - All UI is markup inside `<x-dc>`, never built by script (no `innerHTML`, no `appendChild`).
8. **`data-props`**
   - It's single-quoted JSON and must include `"$preview":{"width":1280,"height":720}`.
   - Add at most one tweak, such as one accent colour, and only if useful.
   - Escapes inside it: `&amp;` for &, `&#39;` for a single quote.
9. **Network and embeds**
   - Nothing over the network except that one Google Fonts link and the `/_blob/` URLs.
   - No `<iframe>`, `<object>` or `<embed>`, and no global keydown handlers.
10. **Animation**
    - Subtle CSS animation (a rift shimmer, a blinking cursor) is allowed.
    - Stop it under `@media (prefers-reduced-motion: reduce)`.
    - Give every element its finished look in its own style: nothing starts hidden.
11. **Accessibility**
    - Real `<button>`s.
    - The Oracle's images get `alt="The Blind Oracle"`; the backdrop gets `alt=""`; decorative SVG gets `aria-hidden="true"`.
12. **Class prefix**
    - Prefix your classes with your design number (`.d07 …`) so none clash.

## Your job
1. Write each design to `project/Dnn-<short-name>.dc.html` in this folder, where nn is one of your numbers.
   - The short name is lower case with hyphens, e.g. `D07-rift-portal.dc.html`.
   - Write ONLY your own files. Never write `canvas.json`, and never publish anything: the main session publishes.
2. Make each design a clearly different idea, and make them good.
   - They're for a dark-fantasy Minecraft mod. Dross motifs: the electric-blue rift, the Fallen Cathedral (a cracked stone church), the Shattered Spire (the hub's broken tower), silverwood trees (pale silver-blue), moonsilver (a silver-blue metal), the land wards' glowing runes, and the Oracle's blindfold.
   - Every design must still be buildable as a Minecraft screen: pixel textures, a 9-slice frame, Minecraft's font.
3. Keep each file under about 14,000 characters.
4. Fit pass once all your files are written. For each view of each file:
   - add up the heights (padding, gaps, wrapped lines × 27 px) and the widths;
   - nothing may overflow its box or the 1280×720 frame, and nothing may overlap by accident;
   - fix problems with small edits.
5. Check that:
   - every `{{ hole }}` and every `<sc-if>` value exists in `renderVals()`;
   - every tag is closed and every attribute quoted;
   - the `data-props` JSON is valid.
6. Report back with one line per design:
   - its file name;
   - its short title (2–4 words);
   - the idea in one sentence;
   - whether it dims or blurs the world behind.
