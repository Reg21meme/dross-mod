/* The picked talk screen, both versions: <div id="stage" class="pick" data-layout="row|column">.
   Works for any NPC: a name, a title, a face, a greeting, any number of topics, a quest or none.
   Open: the frame slides up from below, the banner unrolls, the tabs rise, the lantern lights, then the line types out.
   Close (X, Goodbye., Esc): the same backwards. Space or a click on the box finishes the line at once. */
(function () {
  'use strict';

  var NPCS = {
    oracle: {
      name: 'The Blind Oracle', title: 'Survivor of the Dross \u00b7 The Hub', face: '../assets/oracle_bust.png',
      greet: "Footsteps I don't know, and the hum of the rift on you. Welcome, traveller. No one has walked in from outside in a very long time.",
      topics: [
        ['Who are you?', "They call me the Oracle, though my eyes went dark long ago. We were on the wrong side of the door when it shut."],
        ['What is this place?', "The Dross. A world of endless night. Long ago it went to war on the other worlds, and we locked it away. Now it is waking again."]
      ],
      quest: { name: 'The Forest Giants', text: 'Giants walk the silver forest around us, tall as its trees. Bring down three of them.', done: 1, need: 3, unit: 'fallen' }
    },
    seeker: {
      name: 'The Ragged Seeker', title: "The Oracle's student \u00b7 The Hub", face: '../assets/seeker_bust.png',
      greet: "Oh! You're real. Sorry. Talk to enough rocks out here and you stop expecting answers.",
      topics: [
        ['What is he teaching you?', "He's teaching me to listen to the Dross. When the hum drops low, something's coming. So far I've mostly learned to run."],
        ['How long have you been here?', "How long have we been out here? I stopped counting the nights. It's hard when they never end."]
      ],
      quest: null
    },
    trader: {
      name: 'The Dross Trader', title: 'Keeper of the Rift Chapel', face: '../assets/trader_bust.png',
      greet: "Another traveller with an old friend's letter. Come in, come in. You've come about the rift.",
      topics: [
        ['What is the Dross?', "The Dross is a world of endless night on the other side of the rift. Long ago it tried to swallow ours, and it very nearly did."],
        ['Who are the knights?', "When the Dross was locked away, not all of it went back through the door. Its knights were left on our side, and they still guard the broken portals they came through, waiting for orders that will never come."],
        ['What can you make?', "Their souls still carry the Dross's magic. With enough of them, I could make something to wake the last whole portal left on our side."]
      ],
      quest: { name: 'Knightfall', text: 'Bring down both knights at three of their ruins, and their souls will follow you back to me.', done: 1, need: 3, unit: 'ruins cleared' }
    }
  };
  var WHO = [['oracle', 'Talk to the Blind Oracle'], ['seeker', 'Talk to the Ragged Seeker'], ['trader', 'Talk to the Dross Trader']];

  var ARROW = '<svg aria-hidden="true" width="12" height="21" viewBox="0 0 4 7" shape-rendering="crispEdges" fill="currentColor"><rect x="0" y="0" width="1" height="7"/><rect x="1" y="1" width="1" height="5"/><rect x="2" y="2" width="1" height="3"/><rect x="3" y="3" width="1" height="1"/></svg>';
  var BACK = '<svg aria-hidden="true" width="12" height="21" viewBox="0 0 4 7" shape-rendering="crispEdges" fill="currentColor"><rect x="3" y="0" width="1" height="7"/><rect x="2" y="1" width="1" height="5"/><rect x="1" y="2" width="1" height="3"/><rect x="0" y="3" width="1" height="1"/></svg>';
  var BOOK = '<svg aria-hidden="true" width="21" height="21" viewBox="0 0 7 7" shape-rendering="crispEdges"><rect x="1" y="0" width="5" height="7" fill="#DCE6FF"/><rect x="0" y="0" width="7" height="1" fill="#7FA8FF"/><rect x="0" y="6" width="7" height="1" fill="#7FA8FF"/><rect x="2" y="2" width="3" height="1" fill="#0B2A9E"/><rect x="2" y="4" width="3" height="1" fill="#0B2A9E"/></svg>';
  var CROSS = '<svg aria-hidden="true" width="24" height="24" viewBox="0 0 8 8" shape-rendering="crispEdges" fill="#FFFFFF"><rect x="0" y="0" width="2" height="1"/><rect x="6" y="0" width="2" height="1"/><rect x="1" y="1" width="2" height="1"/><rect x="5" y="1" width="2" height="1"/><rect x="2" y="2" width="4" height="1"/><rect x="3" y="3" width="2" height="2"/><rect x="2" y="5" width="4" height="1"/><rect x="1" y="6" width="2" height="1"/><rect x="5" y="6" width="2" height="1"/><rect x="0" y="7" width="2" height="1"/><rect x="6" y="7" width="2" height="1"/></svg>';
  var TALK = '<svg aria-hidden="true" width="21" height="21" viewBox="0 0 7 7" shape-rendering="crispEdges" fill="#DCE6FF"><rect x="0" y="0" width="7" height="5"/><rect x="1" y="5" width="2" height="1"/><rect x="1" y="6" width="1" height="1"/><rect x="1" y="2" width="1" height="1" fill="#0B2A9E"/><rect x="3" y="2" width="1" height="1" fill="#0B2A9E"/><rect x="5" y="2" width="1" height="1" fill="#0B2A9E"/></svg>';

  // The lantern, 16 x 20 pixels, lit from the left: a moonsilver loop and peaked roof, a glass cage dark until lit,
  // a blue-white flame in three frames on a little holder, and a ward rune on its base that glows when it's lit.
  var LANTERN = {
    metal: [[6, 0, 4, 1, '#DCE6FF'], [5, 1, 1, 2, '#9DB4F0'], [10, 1, 1, 2, '#5A6688'],
      [5, 3, 6, 1, '#DCE6FF'],
      [4, 4, 4, 1, '#DCE6FF'], [8, 4, 4, 1, '#9DB4F0'],
      [3, 5, 5, 1, '#9DB4F0'], [8, 5, 5, 1, '#5A6688'],
      [2, 6, 12, 1, '#5A6688'],
      [3, 7, 1, 9, '#9DB4F0'], [12, 7, 1, 9, '#5A6688'], [4, 7, 8, 1, '#5A6688'],
      [3, 16, 10, 1, '#9DB4F0'],
      [2, 17, 12, 1, '#5A6688'], [2, 18, 12, 1, '#9DB4F0'], [3, 19, 10, 1, '#5A6688'],
      [7, 18, 2, 1, '#2E6BFF']],
    off: [[4, 8, 8, 8, '#0E1E58'], [4, 8, 1, 8, '#050C22'], [11, 8, 1, 8, '#050C22'], [6, 15, 4, 1, '#5A6688']],
    on: [[4, 8, 8, 8, '#2E6BFF'], [5, 9, 6, 6, '#7FA8FF'], [4, 8, 1, 8, '#0B2A9E'], [11, 8, 1, 8, '#0B2A9E'],
      [6, 15, 4, 1, '#5A6688'], [7, 18, 2, 1, '#DCE6FF']],
    sp: [[7, 13, 2, 2, '#DCE6FF']],
    f1: [[6, 13, 4, 2, '#DCE6FF'], [7, 11, 2, 4, '#FFFFFF'], [7, 10, 1, 1, '#DCE6FF']],
    f2: [[6, 13, 4, 2, '#DCE6FF'], [7, 12, 2, 3, '#FFFFFF'], [8, 10, 1, 2, '#DCE6FF']],
    f3: [[6, 12, 4, 3, '#DCE6FF'], [7, 11, 2, 4, '#FFFFFF'], [7, 9, 1, 2, '#DCE6FF'], [8, 10, 1, 1, '#DCE6FF']]
  };
  function group(cls, rects) {
    return '<g class="' + cls + '">' + rects.map(function (r) {
      return '<rect x="' + r[0] + '" y="' + r[1] + '" width="' + r[2] + '" height="' + r[3] + '" fill="' + r[4] + '"/>';
    }).join('') + '</g>';
  }
  var LANTERN_SVG = '<svg aria-hidden="true" width="48" height="60" viewBox="0 0 16 20" shape-rendering="crispEdges">' +
    group('off', LANTERN.off) + group('metal', LANTERN.metal) + group('on', LANTERN.on) + group('sp', LANTERN.sp) +
    group('fl f1', LANTERN.f1) + group('fl f2', LANTERN.f2) + group('fl f3', LANTERN.f3) + '</svg>';

  // ---------------------------------------------------------------- the page
  var stage = document.getElementById('stage');
  var COLUMN = stage.getAttribute('data-layout') === 'column';
  if (COLUMN) stage.classList.add('col');
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  function el(tag, cls, parent, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }
  function button(cls, parent, html, text) {
    var b = el('button', cls, parent);
    b.type = 'button';
    b.innerHTML = html || '';
    if (text) b.appendChild(document.createTextNode(text));
    return b;
  }
  function q3(v) { return Math.round(v / 3) * 3; }

  var world = el('img', 'world', stage); world.src = '../assets/backdrop.png'; world.alt = '';
  var ui = el('div', 'ui', stage); ui.hidden = true;
  var halo = el('div', 'halo', ui); halo.innerHTML = '<i class="h2"></i><i class="h1"></i>';
  var tabs = el('div', 'tabs', ui);
  var questTab = button('tab', tabs, BOOK, 'Quests');
  var closeTab = button('tab x', tabs, CROSS); closeTab.setAttribute('aria-label', 'Close');
  var frame = el('div', 'frame', ui);
  ['tl', 'tr', 'bl', 'br'].forEach(function (c) { el('i', 'nail ' + c, frame); });
  el('div', 'patch', frame);
  var inset = el('div', 'inset', frame);
  var face = el('div', 'face', inset); var faceImg = el('img', '', face);
  var body = el('div', 'body', inset);
  var lantern = el('div', 'lantern', ui); lantern.innerHTML = LANTERN_SVG;
  var banner = el('div', 'banner', ui);
  var cloth = el('div', 'cloth', banner);
  var bName = el('div', 'b-name', cloth); var bTitle = el('div', 'b-title', cloth);
  el('div', 'teeth t1', banner); el('div', 'teeth t2', banner); el('div', 'teeth t3', banner);
  var closed = el('div', 'closed', stage); closed.hidden = true;
  el('p', 'hint', closed, 'In the game you right-click someone. Here, pick who to talk to:');
  var who = el('div', 'who', closed);
  WHO.forEach(function (w) { button('', who, TALK, w[1]).onclick = function () { open(w[0]); }; });

  // ---------------------------------------------------------------- state
  var S = { npc: null, view: 'talk', asked: {}, text: '', n: 0, open: false, y: 300, tabY: 45, clip: 1 };
  var seq = 0, typingTimer = null, typedEl = null, restEl = null, cursorEl = null, replyButtons = [];

  function setY(v) { S.y = v; ui.style.transform = 'translateY(' + q3(v) + 'px)'; }
  function setTabs(v) { S.tabY = v; tabs.style.transform = 'translateY(' + q3(v) + 'px)'; }
  function setClip(f) { // f: 0 = fully unrolled, 1 = rolled up
    S.clip = f;
    banner.style.clipPath = f <= 0 ? 'none' : 'inset(0 0 ' + q3(f * banner.offsetHeight) + 'px 0)';
  }
  function setLight(level) { // 0 out, 1 a spark, 2 lit, 3 lit and shining on the world
    ui.classList.toggle('spark', level === 1);
    ui.classList.toggle('lit', level >= 2);
    ui.classList.toggle('glow', level >= 3);
  }

  // ---------------------------------------------------------------- views
  function render() {
    body.innerHTML = '';
    questTab.classList.toggle('on', S.view === 'quests');
    if (S.view === 'talk') renderTalk(); else renderQuests();
  }

  function renderTalk() {
    var npc = S.npc;
    var say = el('div', 'say', body);
    var p = el('p', 'line', say);
    typedEl = el('span', 'typed', p);
    restEl = el('span', 'rest', p);
    cursorEl = el('div', 'cursor', say);
    cursorEl.hidden = true;
    if (COLUMN) el('div', 'divider', body);
    var rep = el('div', 'replies', body);
    npc.topics.forEach(function (t, i) {
      button('reply' + (S.asked[i] ? ' asked' : ''), rep, ARROW, t[0]).onclick = function () { ask(i); };
    });
    button('reply', rep, ARROW, 'Goodbye.').onclick = close;
    replyButtons = rep.children;
  }

  function renderQuests() {
    var q = S.npc.quest;
    var col = el('div', 'q', body);
    el('div', 'q-name', col, q.name);
    el('p', 'q-text', col, q.text);
    var segW = q3((327 - (q.need - 1) * 6) / q.need);
    function progress(parent) {
      var segs = el('div', 'segs', parent);
      for (var i = 0; i < q.need; i++) el('div', 'seg' + (i < q.done ? ' done' : ''), segs).style.width = segW + 'px';
    }
    var label = q.done + ' / ' + q.need + ' ' + q.unit;
    if (COLUMN) {
      el('div', 'divider', body);
      var side = el('div', 'side', body);
      el('p', '', side, label);
      progress(side);
      button('reply', side, BACK, 'Back').onclick = toggleQuests;
    } else {
      var row = el('div', 'q-prog', col);
      progress(row);
      el('span', '', row, label);
      button('reply', el('div', 'replies', body), BACK, 'Back').onclick = toggleQuests;
    }
    typedEl = restEl = cursorEl = null;
    replyButtons = [];
  }

  // ---------------------------------------------------------------- typing
  function drawText() {
    if (!typedEl) return;
    typedEl.textContent = S.text.slice(0, S.n);
    restEl.textContent = S.text.slice(S.n);
    var typing = S.n < S.text.length;
    cursorEl.hidden = !typing;
    if (typing) placeCursor();
  }

  // The cursor sits just after the last letter typed (it is drawn on top, so it never pushes words about).
  function placeCursor() {
    var say = cursorEl.parentNode, box = say.getBoundingClientRect();
    var k = box.width / say.offsetWidth || 1, range = document.createRange(), rect = null, after = true;
    var node = typedEl.firstChild;
    if (node && node.length) {
      range.setStart(node, node.length - 1); range.setEnd(node, node.length);
      var rs = range.getClientRects(); rect = rs.length ? rs[rs.length - 1] : null;
    }
    if ((!rect || !rect.height) && restEl.firstChild) {
      range.setStart(restEl.firstChild, 0); range.setEnd(restEl.firstChild, 1);
      rect = range.getClientRects()[0] || null; after = false;
    }
    if (!rect) return;
    var x = ((after ? rect.right : rect.left) - box.left) / k + (after ? 3 : 0);
    var y = (rect.top - box.top) / k + (rect.height / k - 21) / 2;
    cursorEl.style.left = q3(x) + 'px';
    cursorEl.style.top = q3(y) + 'px';
  }

  function typeLine(text, instant) {
    clearTimeout(typingTimer);
    S.text = text;
    S.n = instant || reduce ? text.length : 0;
    drawText();
    if (S.n < text.length) typingTimer = setTimeout(tick, 120);
  }
  function tick() {
    S.n++;
    drawText();
    if (S.n >= S.text.length) return;
    var c = S.text.charAt(S.n - 1), wait = 27;
    if ('.!?'.indexOf(c) >= 0) wait = 230; else if (',;:'.indexOf(c) >= 0) wait = 110;
    typingTimer = setTimeout(tick, wait);
  }
  function finishTyping() {
    if (!typedEl || S.n >= S.text.length) return false;
    clearTimeout(typingTimer);
    S.n = S.text.length;
    drawText();
    return true;
  }

  // ---------------------------------------------------------------- what you do
  function ask(i) {
    S.asked[i] = true;
    if (replyButtons[i]) replyButtons[i].classList.add('asked');
    typeLine(S.npc.topics[i][1]);
  }
  function toggleQuests() {
    if (!S.open || !S.npc.quest) return;
    finishTyping();
    S.view = S.view === 'quests' ? 'talk' : 'quests';
    render();
    if (S.view === 'talk') typeLine(S.text, true);
  }
  questTab.onclick = toggleQuests;
  closeTab.onclick = function () { close(); };
  inset.addEventListener('click', function (e) { if (!e.target.closest('button')) finishTyping(); });
  addEventListener('keydown', function (e) {
    if (!S.open) return;
    if (e.key === 'Escape') { e.preventDefault(); close(); }
    else if (e.key === ' ') { if (finishTyping()) e.preventDefault(); }
    else if (/^[1-9]$/.test(e.key) && S.view === 'talk') { var b = replyButtons[+e.key - 1]; if (b) b.click(); }
    else if (e.key === 'q' || e.key === 'Q') toggleQuests();
  });

  // ---------------------------------------------------------------- moving
  function tween(ms, ease, fn, token) {
    return new Promise(function (done) {
      if (reduce || ms <= 0) { fn(1); done(); return; }
      var t0 = performance.now();
      (function frameStep(now) {
        if (token !== seq) { done(); return; }
        var p = Math.min(1, Math.max(0, (now - t0) / ms));
        fn(ease(p));
        if (p < 1) setTimeout(function () { frameStep(performance.now()); }, 16); else done();
      })(t0);
    });
  }
  function wait(ms) { return new Promise(function (done) { setTimeout(done, reduce ? 0 : ms); }); }
  function linear(p) { return p; }
  function outCubic(p) { return 1 - Math.pow(1 - p, 3); }
  function inCubic(p) { return p * p * p; }
  function outBack(p) { var c1 = 1.2, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); }

  var fonts = document.fonts ? Promise.all([document.fonts.load('21px Silkscreen'), document.fonts.load('24px "Pixelify Sans"')]).catch(function () {}) : Promise.resolve();

  async function open(id) {
    var token = ++seq;
    clearTimeout(typingTimer);
    var npc = NPCS[id];
    S.npc = npc; S.view = 'talk'; S.asked = {}; S.open = true;
    closed.hidden = true;
    faceImg.src = npc.face; faceImg.alt = npc.name;
    bName.textContent = npc.name; bTitle.textContent = npc.title;
    questTab.hidden = !npc.quest;
    render();
    S.text = npc.greet; S.n = 0; drawText(); cursorEl.hidden = true;
    setLight(0); setY(300); setTabs(45);
    ui.hidden = false;
    await fonts;
    if (token !== seq) return;
    cloth.style.width = '';
    cloth.style.width = Math.ceil(cloth.offsetWidth / 18) * 18 + 'px'; // the hem's teeth come out even
    setClip(1);
    // 1. The frame slides up from below the screen, overshooting a pixel or two.
    await tween(280, outBack, function (p) { setY(300 * (1 - p)); }, token);
    if (token !== seq) return;
    // 2. The banner unrolls, the tabs rise from behind the frame, the lantern catches, the face's rim flashes.
    face.classList.add('flash');
    setLight(1);
    var unroll = tween(150, linear, function (p) { setClip(1 - p); }, token);
    var rise = tween(150, outCubic, function (p) { setTabs(45 * (1 - p)); }, token);
    await wait(75);
    if (token !== seq) return;
    setLight(2);
    await Promise.all([unroll, rise]);
    if (token !== seq) return;
    setClip(0);
    face.classList.remove('flash');
    setLight(3);
    // 3. The line types out.
    typeLine(npc.greet);
  }

  async function close() {
    if (!S.open) return;
    S.open = false;
    var token = ++seq;
    clearTimeout(typingTimer);
    if (cursorEl) cursorEl.hidden = true;
    face.classList.remove('flash');
    setLight(1);
    var c0 = S.clip, t0 = S.tabY, y0 = S.y;
    var roll = tween(120, linear, function (p) { setClip(c0 + (1 - c0) * p); }, token);
    var sink = tween(120, inCubic, function (p) { setTabs(t0 + (45 - t0) * p); }, token);
    await wait(60);
    if (token !== seq) return;
    setLight(0);
    await Promise.all([roll, sink]);
    if (token !== seq) return;
    await tween(220, inCubic, function (p) { setY(y0 + (300 - y0) * p); }, token);
    if (token !== seq) return;
    ui.hidden = true;
    await wait(260);
    if (token !== seq) return;
    closed.hidden = false;
  }

  setTimeout(function () { open('oracle'); }, 350);
})();
