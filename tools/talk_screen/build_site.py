"""Builds the talk-screen showcase website: a plain local site, no server needed.

    python tools/talk_screen/build_site.py

Reads the designs (tools/talk_screen/designs/Dnn-*.dc.html, written for the design canvas, and Dnn-*.html, plain pages:
the picked design, 21 and 22, run by talk_pick.js and talk_pick.css) and the shared pictures (tools/talk_screen/assets/),
and writes quest-previews/talk_screen/:
  index.html        every design as a live preview, by group
  view.html         one design full-window, with Prev / Next (the arrow keys too)
  designs/*.html    each design as its own page, run by support.js (a stand-in for the canvas's runtime)
  assets/*.png      the backdrop and the NPCs' faces
Open quest-previews/talk_screen/index.html in a browser. A design not written yet shows as "Being made".
"""
import html
import json
import os
import re
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
SRC = os.path.join(HERE, "designs")
ASSETS = os.path.join(HERE, "assets")
OUT = os.path.join(REPO, "quest-previews", "talk_screen")

# The canvas's uploaded pictures, by id, and the local file each one is.
BLOBS = {
    "dbc437b58eba8caeb05a3ad9acb28a8b": "backdrop.png",
    "1bc7d16526357488a7b9514825ffd793": "oracle_full.png",
    "438267ce85b488e99c7e2c84e4d24df4": "oracle_bust.png",
}

GROUPS = [
    ("Your pick: 20 with 1's colours and face", range(21, 23)),
    ("Classic dialogue screens", range(1, 7)),
    ("Made from the Dross", range(7, 13)),
    ("New layouts", range(13, 19)),
    ("Two more", range(19, 21)),
]

DESIGNS = {
    1: ("Rift Box", "A wide box across the bottom with his portrait in a cobalt frame and the replies at its right."),
    2: ("Cinematic Letterbox", "Film-style black bars; he stands in the world, his line a subtitle with the replies beside it."),
    3: ("Speech Bubble", "A pixel speech bubble from his head; your replies stack at the bottom right."),
    4: ("Dross Guide Book", "The Dross Guide Book open: him and his line on the left page, your replies on the right."),
    5: ("Cathedral Stone Tablet", "A cracked Fallen Cathedral slab with the words carved in and glowing blue."),
    6: ("Compact Card", "A small card in the middle, quick to read, the world barely dimmed."),
    7: ("Rift Portal", "Framed by a Dross portal: dark stone and an electric-blue rift edge."),
    8: ("Ward Rune Ring", "A ring of glowing ward runes around him; the replies are rune-stones."),
    9: ("Cathedral Window", "A cathedral window with him in the centre pane, the words on a stone sill."),
    10: ("Moonsilver Nameplate", "An engraved moonsilver panel with rivets; the replies are smaller plates."),
    11: ("Blindfold Band", "His blue blindfold stretched across the screen holds his line; the replies hang like tags."),
    12: ("Fate Cards", "The replies are tall pixel cards fanned along the bottom."),
    13: ("Side Panel", "A full-height panel on the right; he stands clear in the world on the left."),
    14: ("Rift Split Halves", "His half and your half, a jagged rift crack between them."),
    15: ("Halo Radial Ring", "The replies sit around him on a pixel ring; his line below."),
    16: ("Record Ledger", "A record-keeper's terminal: [1] [2] [3] key caps, a blinking cursor, [Q] Quests, [Esc] Close."),
    17: ("Moonsilver Scroll", "A dark-blue cloth scroll between moonsilver rods, a rune hem at the bottom."),
    18: ("Hotbar Slots", "Everything low, just above the hotbar: bevelled slots with number keys."),
    19: ("Echo", "No box at all: he stands in the world and his words float beside him."),
    20: ("Camp Frame", "A frame of silverwood planks, a cloth name banner and a blue lantern."),
    21: ("Camp Frame \u00b7 Rift", "20's frame, banner and lantern in 1's colours, with 1's glowing face frame; the replies in a "
         "row. It slides up, the lantern lights, the line types out; X, Goodbye. or Esc slides it away."),
    22: ("Camp Frame \u00b7 Rift Column", "The same, with 1's own layout inside: the line in the middle, a divider, the "
         "replies in a column on the right."),
}
SHARED = ["support.js", "talk_pick.js", "talk_pick.css"]  # copied next to the design pages

PAGE_HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Pixelify+Sans:wght@400;600&family=Silkscreen&display=swap">
<style>
body{{margin:0;background:#050C22;color:#DCE6FF;font-family:'Pixelify Sans',monospace}}
a{{color:#FFFFFF}}
{style}
</style>
</head>
"""

INDEX_STYLE = """
header{padding:36px 48px 6px}
h1{font-family:Silkscreen,monospace;font-weight:400;font-size:42px;margin:0;color:#FFFFFF;text-shadow:3px 3px 0 #0B2A9E}
header p{font-size:20px;line-height:1.45;max-width:1000px}
h2{font-family:Silkscreen,monospace;font-weight:400;font-size:24px;color:#7FA8FF;margin:36px 48px 15px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(390px,1fr));gap:24px;padding:0 48px}
.card{display:block;text-decoration:none;color:inherit;background:#0E1E58;border:3px solid #0B2A9E;box-shadow:3px 3px 0 #02060F}
a.card:hover,a.card:focus-visible{border-color:#2E6BFF;outline:none}
.thumb{position:relative;width:100%;aspect-ratio:16/9;overflow:hidden;background:#02060F}
.thumb iframe{position:absolute;left:0;top:0;width:1280px;height:720px;border:0;transform-origin:0 0;pointer-events:none}
.soon .thumb{display:flex;align-items:center;justify-content:center;font-size:20px;color:#9DB4F0}
.meta{padding:12px 15px 15px}
.name{font-size:22px;color:#FFFFFF}
.name b{color:#7FA8FF;font-weight:600;margin-right:9px}
.blurb{font-size:17px;line-height:1.35;color:#9DB4F0;margin-top:6px}
footer{padding:48px;font-size:16px;color:#9DB4F0}
"""

VIEW_STYLE = """
html,body{height:100%}
body{display:flex;flex-direction:column;background:#02060F}
nav{display:flex;align-items:center;gap:15px;padding:9px 15px;background:#0E1E58;border-bottom:3px solid #0B2A9E;flex-wrap:wrap}
nav a,nav button{font:inherit;font-size:20px;color:#FFFFFF;background:#0B2A9E;border:3px solid #2E6BFF;padding:3px 12px;text-decoration:none;cursor:pointer}
nav a:hover,nav button:hover{background:#2E6BFF}
#title{font-size:22px;color:#FFFFFF}
#title b{color:#7FA8FF;margin-right:9px}
#blurb{font-size:17px;color:#9DB4F0;flex:1;min-width:240px}
#stage{flex:1;position:relative;overflow:hidden}
#frame{position:absolute;width:1280px;height:720px;border:0;transform-origin:0 0}
"""


def design_files():
    found = {}
    if os.path.isdir(SRC):
        for name in os.listdir(SRC):
            m = re.match(r"D(\d\d)-[a-z0-9-]+\.(?:dc\.)?html$", name)
            if m:
                found[int(m.group(1))] = name
    return found


def copy_design(name):
    text = open(os.path.join(SRC, name), encoding="utf-8").read()
    for blob, png in BLOBS.items():
        text = text.replace("/_blob/" + blob, "../assets/" + png)
    out_name = name.replace(".dc.html", ".html")
    with open(os.path.join(OUT, "designs", out_name), "w", encoding="utf-8") as f:
        f.write(text)
    return out_name


def main():
    os.makedirs(os.path.join(OUT, "designs"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
    for old in os.listdir(os.path.join(OUT, "designs")):
        os.remove(os.path.join(OUT, "designs", old))
    for name in SHARED:
        shutil.copy(os.path.join(HERE, name), os.path.join(OUT, "designs", name))
    for png in sorted(os.listdir(ASSETS)):
        if png.endswith(".png"):
            shutil.copy(os.path.join(ASSETS, png), os.path.join(OUT, "assets", png))

    found = design_files()
    pages = {n: copy_design(name) for n, name in found.items()}
    listing = [{"n": n, "file": pages[n], "title": DESIGNS[n][0], "blurb": DESIGNS[n][1]} for n in sorted(pages)]

    body = ["<body>", "<header>", "<h1>Talk screen designs</h1>",
            "<p>Right-clicking an NPC opens a screen like these instead of lines in chat. Every design runs the same "
            "short talk with the Blind Oracle: two questions, Goodbye, one Quests button and an X. Click a design to "
            "open it full size and try it; Prev and Next (or the arrow keys) go through them.</p>",
            "<p>Your pick comes first: 20 in 1's colours, typing each line, with an open and close animation. Close "
            "it and you can talk to the Ragged Seeker (no quests) or the Dross Trader (three questions) instead.</p>",
            "</header>"]
    for group, numbers in GROUPS:
        body.append(f"<h2>{html.escape(group)} · {numbers[0]:02d}–{numbers[-1]:02d}</h2>")
        body.append('<div class="grid">')
        for n in numbers:
            title, blurb = DESIGNS[n]
            meta = (f'<div class="meta"><div class="name"><b>{n:02d}</b>{html.escape(title)}</div>'
                    f'<div class="blurb">{html.escape(blurb)}</div></div>')
            if n in pages:
                body.append(f'<a class="card" href="view.html?d={n}"><div class="thumb">'
                            f'<iframe src="designs/{pages[n]}" loading="lazy" tabindex="-1" aria-hidden="true" '
                            f'title="{html.escape(title)}"></iframe></div>{meta}</a>')
            else:
                body.append(f'<div class="card soon"><div class="thumb">Being made</div>{meta}</div>')
        body.append("</div>")
    body.append(f"<footer>{len(pages)} designs. Built by tools/talk_screen/build_site.py.</footer>")
    body.append("""<script>
function fit(){document.querySelectorAll('.thumb iframe').forEach(function(f){f.style.transform='scale('+(f.parentElement.clientWidth/1280)+')';});}
addEventListener('resize',fit);fit();
</script>""")
    body.append("</body>\n</html>\n")
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write(PAGE_HEAD.format(title="Dross talk screen designs", style=INDEX_STYLE) + "\n".join(body))

    view = PAGE_HEAD.format(title="Dross talk screen", style=VIEW_STYLE) + """<body>
<nav>
<a href="index.html">All designs</a>
<button type="button" id="prev">&lt; Prev</button>
<button type="button" id="next">Next &gt;</button>
<button type="button" id="again">Start again</button>
<span id="title"></span>
<span id="blurb"></span>
</nav>
<div id="stage"><iframe id="frame" title="Design"></iframe></div>
<script>
var D = """ + json.dumps(listing) + """;
var stage = document.getElementById('stage'), frame = document.getElementById('frame');
var want = new URLSearchParams(location.search).get('d');
var i = Math.max(0, D.findIndex(function (d) { return String(d.n) === want; }));
function fit() {
  var s = Math.min(stage.clientWidth / 1280, stage.clientHeight / 720);
  frame.style.transform = 'scale(' + s + ')';
  frame.style.left = ((stage.clientWidth - 1280 * s) / 2) + 'px';
  frame.style.top = ((stage.clientHeight - 720 * s) / 2) + 'px';
}
function show() {
  var d = D[i];
  frame.src = 'designs/' + d.file;
  document.getElementById('title').innerHTML = '<b>' + String(d.n).padStart(2, '0') + '</b>' + d.title;
  document.getElementById('blurb').textContent = d.blurb;
  document.title = d.title + ': Dross talk screen';
  history.replaceState(null, '', '?d=' + d.n);
  fit();
}
document.getElementById('prev').onclick = function () { i = (i + D.length - 1) % D.length; show(); };
document.getElementById('next').onclick = function () { i = (i + 1) % D.length; show(); };
document.getElementById('again').onclick = function () { frame.src = frame.src; };
addEventListener('keydown', function (e) {
  if (e.key === 'ArrowLeft') document.getElementById('prev').click();
  if (e.key === 'ArrowRight') document.getElementById('next').click();
});
addEventListener('resize', fit);
show();
</script>
</body>
</html>
"""
    with open(os.path.join(OUT, "view.html"), "w", encoding="utf-8") as f:
        f.write(view)
    print(f"{len(pages)} designs -> {OUT}")


if __name__ == "__main__":
    main()
