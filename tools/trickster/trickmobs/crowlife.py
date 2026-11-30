"""
The perched crows' own lives (tkit.record applies a Life to every animation): each crow, on its own clock, turns its
head in quick bird-like jerks and holds it there, cocks it, preens under a wing, ruffles its feathers, shuffles its
wings, flicks its tail and now and then hops round on its perch, never two of them together; and when its perch lurches
(the coat snapping round, the hat bouncing) it grips, crouches and flaps to keep its footing, its head held steady while
its body is thrown about. Everything repeats every loop, so loops join.

A crow's bones come from rig.Crow: its root (its feet) and, with crowkit's crows, "head", "wing_l", "wing_r", "tail"
(found by name). A crow that's one bone only gets the root's part of it (hops, turns, grips).

  Life(mood="alert")                       its everyday life: "calm" (slow, preening: dormant), "alert" (idle),
                                           "hunker" (into the wind: glide, dash), "still" (no life: a rest pose)
  Life(..., events=[...])                  what the animation makes them do:
      ("burst", t0, t1[, crows])           every crow (or those listed) bursts up off its perch at about t0, flaps
                                           over it, lands back at about t1 (staggered)
      ("flap", t0, t1, strength[, crows])  every crow (or those listed) flaps where it stands (an alarm), 0..1
      ("launch", i, t[, back[, crouch[, flare]]])   crow i crouches (crouch: how deep, 1 default) and springs off at t (the game sends it from there, if it's
                                           one he sends, and hides its perch: send_crows); a crow he kept flaps up over
                                           its perch and lands back `back` s later (0.62), flaring its wings and
                                           squashing as it lands (flare: how hard, 1 default)
      ("leave", i, t[, gone[, crouch]])    crow i springs off at t and away, hidden `gone` s later (0.15: death's
                                           scatter, where the game's crows take over); crouch as launch's
      ("hide", t[, crows])                 every crow (or those listed) is gone from t (scaled to nothing)
      ("neutral", t0, t1)                  every crow eases its head round to look ahead between about t0 and t1
                                           (staggered) and keeps it there (a once-animation's end, so the game's blend
                                           into the next never whips a head round from a far turn to another)
  Life(..., wind=Wind)                     the wind ruffling them (hunker)
  Life(..., steady=deg)                    each head held steady against its perch's turn up to about deg, eased
                                           (default: cut off at 25)
  Life(..., react_by={crow: share})        some crows react less (or more) to their perch's lurches
"""
import math

import numpy as np

from . import crowroom, tkit
from .crowroom import soft_clip

PERSONALITY = 0.25        # how much one crow's sizes of motion differ from another's (+-)
FLAP_HZ = 6.0              # (no faster: the game reads 40 keys a second, and a quicker flap would alias)


def _ease_snap(u):
    """A bird's head move: fast, a hair of overshoot, then dead still."""
    return tkit.overshoot(u, 0.08)


class Life:
    def __init__(self, mood="alert", events=(), wind=None, react=1.0, seed=0, steady=None, react_by=None):
        self.mood = mood
        # (react_by: {crow: share} of the reaction to its perch's lurches for some crows: one with no room to crouch
        # on its perch, like the one on the hat's crown)
        self.react_by = dict(react_by or {})
        # (steady: the most each crow's head is held steady against its perch's turn, eased into (no kink) rather than
        # cut off at 25 degrees: for a perch that turns far, like the hat when he throws his head back laughing)
        self.steady = steady
        self.events = list(events)
        self.wind = wind
        self.react = react
        self.seed = seed

    # ---------------------------------------------------------------- applying it to an animation's frames

    def apply(self, rig, frames, length, loop):
        if not rig.crows or not frames:
            return
        lurch = self._lurch(rig, frames, length, loop)
        rooms = crowroom.room(rig)
        for c in rig.crows:
            sched = self._schedule(c, length, loop)
            sched["room"] = rooms.of(c)
            if sched["room"]:
                # (a preen under a wing it has no room for is done under the other, or not at all)
                pr = sched["room"]["preen"]
                keep = []
                for e in sched["events"]:
                    if e[0] == "preen":
                        side = 1.0 if e[3] > 0 else -1.0
                        if not pr.get(side):
                            if pr.get(-side):
                                e[3] = -e[3]
                            else:
                                continue
                    keep.append(e)
                sched["events"] = keep
            for fi, (t, p) in enumerate(frames):
                self._pose(rig, c, sched, t, p, length, loop, lurch[c.i][fi])

    # ---------------------------------------------------------------- the perch's lurches

    def _lurch(self, rig, frames, length, loop):
        """{crow: [(strength 0..1, accel direction in its frame (3), perch turn from its mean (3 degrees))] per frame}"""
        m = rig.m
        out = {}
        n = len(frames)
        dt = tkit.STEP
        for c in rig.crows:
            pts = []
            rots = []
            for _t, p in frames:
                M = tkit.world(m, p, c.sits_on)
                q = M @ np.append(tkit._g(c.feet) / 16.0, 1.0)
                pts.append(q[:3] * 16.0)
                rots.append(M[:3, :3])
            pts = np.array(pts)
            acc = np.zeros_like(pts)
            for i in range(n):
                if loop:
                    a, b, cc = pts[(i - 1) % (n - 1)], pts[i % (n - 1)], pts[(i + 1) % (n - 1)]
                else:
                    a, b, cc = pts[max(i - 1, 0)], pts[i], pts[min(i + 1, n - 1)]
                acc[i] = (a - 2 * b + cc) / (dt * dt)
            spin = np.zeros(n)
            for i in range(n):
                j = (i + 1) % (n - 1) if loop else min(i + 1, n - 1)
                R = rots[j] @ rots[i].T
                spin[i] = math.degrees(math.acos(float(np.clip((np.trace(R) - 1.0) / 2.0, -1, 1)))) / dt
            # strength: past a calm sway (units/s^2, degrees/s)
            raw = np.clip((np.linalg.norm(acc, axis=1) - 60.0) / 260.0 + (spin - 40.0) / 220.0, 0.0, 1.0)
            env = self._envelope(raw, loop)
            acc = _lowpass(acc, loop, 0.12)
            mean = rots[0] if not loop else _mean_rot(rots[:-1])
            eul = np.array([_small_euler(mean.T @ R) for R in rots])
            if self.steady:
                eul = np.vectorize(lambda x: soft_clip(x, -self.steady, self.steady, 10.0))(_lowpass(eul, loop, 0.05))
            else:
                eul = np.clip(_lowpass(eul, loop, 0.05), -25.0, 25.0)
            res = []
            for i in range(n):
                local_acc = rots[i].T @ acc[i]
                res.append((float(env[i]) * self.react * self.react_by.get(c.i, 1.0), local_acc, eul[i]))
            out[c.i] = res
        return out

    @staticmethod
    def _envelope(raw, loop, attack=0.09, release=0.45):
        dt = tkit.STEP
        ka = 1.0 - math.exp(-dt / attack)
        kr = 1.0 - math.exp(-dt / release)
        env = np.zeros_like(raw)
        # (a loop's last frame is its first again: filtered once, round until it repeats itself)
        n = len(raw) - 1 if loop else len(raw)
        v = 0.0
        for _ in range(8 if loop else 1):
            for i in range(n):
                x = raw[i]
                v += (x - v) * (ka if x > v else kr)
                env[i] = v
        if loop:
            env[-1] = env[0]
        return env

    # ---------------------------------------------------------------- each crow's own clock

    def _schedule(self, c, length, loop):
        """The crow's everyday events over the animation: [(kind, start, duration, values...)], and its head's targets
        [(time, yaw, pitch, cock)]. Loops wrap round."""
        rng = np.random.default_rng(9173 + 131 * c.i + 7 * self.seed + {"calm": 1, "alert": 2, "hunker": 3,
                                                                        "still": 4}.get(self.mood, 0))
        k = 1.0 + PERSONALITY * (rng.random() * 2.0 - 1.0)
        mood = self.mood
        gap = {"calm": (1.4, 2.8), "alert": (0.55, 1.35), "hunker": (0.9, 1.8), "still": (99.0, 99.0)}[mood]
        yaw_span = {"calm": 40.0, "alert": 70.0, "hunker": 25.0, "still": 0.0}[mood] * k
        heads = []
        t = rng.random() * gap[0]
        while t < length - 0.2:
            heads.append([t, (rng.random() * 2 - 1) * yaw_span, (rng.random() * 2 - 1) * 10.0 * k,
                          (rng.random() * 2 - 1) * 16.0 * k if rng.random() < 0.5 else 0.0])
            t += gap[0] + rng.random() * (gap[1] - gap[0])
        if loop and heads:
            # (the head is where its last move left it when the loop comes round again)
            pass
        evs = []
        if mood != "still":
            chances = {"calm": dict(preen=0.55, ruffle=0.35, shuffle=0.4, hop=0.0, tail=0.8),
                       "alert": dict(preen=0.22, ruffle=0.3, shuffle=0.45, hop=0.35, tail=1.0),
                       "hunker": dict(preen=0.0, ruffle=0.5, shuffle=0.6, hop=0.0, tail=1.4)}[mood]
            per = length / 3.2
            for kind, dur in (("preen", 0.9), ("ruffle", 0.42), ("shuffle", 0.34), ("hop", 0.36), ("tail", 0.22)):
                count = chances[kind] * per
                nn = int(count) + (1 if rng.random() < count - int(count) else 0)
                for _ in range(nn):
                    room = length - (0.0 if (loop and kind != "hop") else dur + 0.1)
                    st = rng.random() * max(room, 0.05)
                    evs.append([kind, st, dur, rng.random() * 2 - 1, rng.random()])
            # (hops come in pairs a loop, one each way, so the crow ends facing as it began)
            hops = [e for e in evs if e[0] == "hop"]
            for j, e in enumerate(hops):
                e[3] = 1.0 if j % 2 == 0 else -1.0
            if len(hops) % 2 == 1:
                hops[-1][3] = 0.0
        # (no two events of a crow overlapping a preen: preening is all it does then)
        evs.sort(key=lambda e: e[1])
        clean = []
        busy_until = -1.0
        for e in evs:
            if e[0] in ("preen", "hop") and e[1] < busy_until:
                continue
            clean.append(e)
            if e[0] in ("preen", "hop"):
                busy_until = e[1] + e[2] + 0.1
        return dict(k=k, heads=heads, events=clean, phase=rng.random(), stagger=rng.random())

    # ---------------------------------------------------------------- one crow's pose

    def _pose(self, rig, c, sched, t, p, length, loop, lur):
        k = sched["k"]
        parts = c.parts
        head = _find(parts, "head")
        wl = _find(parts, "wing_l")
        wr = _find(parts, "wing_r")
        tail = _find(parts, "tail")
        root = c.root
        strength, local_acc, perch_rot = lur
        # the head's targets (yaw, pitch, cock), with loop wrap-round
        hy, hp, hc = _head_at(sched["heads"], t, length, loop)
        rm = sched.get("room")
        if rm:
            hy = soft_clip(hy, 0.9 * rm["yaw"][0], 0.9 * rm["yaw"][1], 6.0)
        ry = rx = rz = 0.0
        py = px = pz = 0.0
        wing = [0.0, 0.0]          # each wing's lift out (degrees)
        tail_x = 0.0
        scale = 1.0
        for kind, st, dur, a, b in sched["events"]:
            for shift in ((-length, 0.0, length) if loop else (0.0,)):
                u = (t - st - shift) / dur
                if not 0.0 <= u <= 1.0:
                    continue
                env = math.sin(math.pi * u) ** 2
                if kind == "preen":
                    side = 1.0 if a > 0 else -1.0
                    e2 = tkit.smooth(min(u / 0.25, 1.0)) * tkit.smooth(min((1.0 - u) / 0.25, 1.0))
                    hy = hy * (1.0 - e2) + side * 95.0 * e2
                    hp += 35.0 * e2 + 6.0 * e2 * math.sin(2 * math.pi * 5.0 * u * dur)
                    hc += side * 10.0 * e2
                    wing[0 if side > 0 else 1] += 14.0 * e2
                elif kind == "ruffle":
                    scale += 0.07 * env
                    rz += 6.0 * math.sin(2 * math.pi * 6.0 * u * dur) * env
                    wing[0] += 8.0 * env
                    wing[1] += 8.0 * env
                    tail_x += 12.0 * env
                elif kind == "shuffle":
                    lift = 18.0 * k * tkit.overshoot(min(u / 0.45, 1.0), 0.15) * (1.0 - tkit.smooth((u - 0.5) / 0.5))
                    wing[0] += lift
                    wing[1] += lift
                elif kind == "hop":
                    # a crouch, a hop up and round, a landing squash
                    up = math.sin(math.pi * min(max((u - 0.18) / 0.62, 0.0), 1.0))
                    crouch = tkit.bump(u, 0.0, 0.15, 0.15, 0.28) + 0.8 * tkit.bump(u, 0.78, 0.86, 0.86, 1.0)
                    py += 2.2 * k * up - 0.6 * crouch
                    wing[0] += 22.0 * up
                    wing[1] += 22.0 * up
                elif kind == "tail":
                    tail_x += (16.0 * k) * math.sin(math.pi * u) * (1.0 if b > 0.5 else -0.6)
        # turns from hops carried on after them (pairs a loop: one each way)
        ry += _hop_turn(sched["events"], t, length, loop) * 28.0
        # the wind (hunker): crouched, leaning into it, its feathers fluttering
        if self.mood == "hunker":
            py -= 0.6
            rx += 7.0
            flutter = math.sin(2 * math.pi * (_hz(6.0, length, loop) * t + sched["phase"]))
            wing[0] += 5.0 + 3.0 * flutter
            wing[1] += 5.0 - 3.0 * flutter
            tail_x += 6.0 * math.sin(2 * math.pi * (_hz(5.0, length, loop) * t + sched["phase"] * 0.7))
        # its perch lurching: it grips and crouches, leans against the shove, flaps for balance, its head kept steady
        lurch_wing = 0.0
        if strength > 1e-3:
            s = min(strength, 1.0)
            py -= 0.8 * s
            ax = local_acc / max(np.linalg.norm(local_acc), 1.0)
            rx += -6.0 * s * float(np.clip(ax[2], -1, 1))
            rz += 6.0 * s * float(np.clip(ax[0], -1, 1))
            beat = math.sin(2 * math.pi * (_hz(FLAP_HZ, length, loop) * t + sched["phase"]))
            lurch_wing = s * (38.0 + 26.0 * beat)
            tail_x += 14.0 * s
        # the animation's own events
        sched["air"] = 0.0
        for ev in self.events:
            ry, rx, rz, px, py, pz, wing, tail_x, scale, hy, hp = self._event(ev, c, sched, t, ry, rx, rz, px, py, pz,
                                                                            wing, tail_x, scale, hy, hp)
        # (its balancing flap only while it's on its perch: sprung off it (launch, leave) it beats its wings for its own
        # flight, and the two beats added up past its wings' room and were cut off)
        wing[0] += lurch_wing * (1.0 - sched["air"])
        wing[1] += lurch_wing * (1.0 - sched["air"])
        # kept inside the room it has on its perch (crowroom.py)
        if rm:
            rx = soft_clip(rx, 0.75 * rm["lean_x"][0], 0.75 * rm["lean_x"][1], 3.0)
            rz = soft_clip(rz, 0.75 * rm["lean_z"][0], 0.75 * rm["lean_z"][1], 3.0)
            up = min(max(py / crowroom.RISEN, 0.0), 1.0)
            for j, wn in ((0, "wing_l"), (1, "wing_r")):
                if f"{wn}_rest" in rm:
                    cap = rm[f"{wn}_rest"] + (rm[f"{wn}_up"] - rm[f"{wn}_rest"]) * up
                    wing[j] = soft_clip(wing[j], -10.0, max(cap, 2.0), 8.0)
            if "tail" in rm:
                tail_x = soft_clip(tail_x, -20.0, max(rm["tail"], 2.0), 4.0)
        # head steady against its perch's sway (birds hold their heads still)
        # (a crow crouches with its body, its feet kept on the perch: its root only ever goes up, to hop or fly; a
        # one-bone crow can't crouch)
        crouch = max(0.0, -py)
        py = max(0.0, py)
        if root:
            p.rot(root, rx, ry, rz)
            p.pos(root, px, py, pz)
            if abs(scale - 1.0) > 1e-6:
                p.scale(root, scale)
        if c.kit:
            kit = c.kit
            body = parts.get("body")
            legs = parts.get("legs")
            if body and crouch > 1e-6:
                p.pos(body, 0.0, -crouch, 0.0)
                if legs:
                    p.pos(legs, 0.0, crouch, 0.0)
            if head:
                e = kit.crow_euler("head", (-hp, -hy, -hc), c.yaw, c.pose)
                p.rot(head, e[0] - 0.55 * perch_rot[0], e[1] - 0.55 * perch_rot[1], e[2] - 0.55 * perch_rot[2])
            for wb, amount, sg, name in ((wl, wing[0], 1.0, "wing_l"), (wr, wing[1], -1.0, "wing_r")):
                if not wb or abs(amount) < 1e-6:
                    continue
                # (at most about 100 degrees, eased into it: a flap on top of a launch's beat that went past it was cut
                # off flat and dropped back, a kink in its wingbeat)
                phi = soft_clip(amount, -1.0e6, 100.0, 12.0)
                p.rot(wb, *kit.crow_euler(name, (0.0, 0.0, sg * phi), c.yaw, c.pose))
            if tail and abs(tail_x) > 1e-6:
                p.rot(tail, *kit.crow_euler("tail", (-tail_x, 0.0, 0.0), c.yaw, c.pose))
        else:
            if head:
                e = _crow_euler(c.yaw, hp, hy, hc)
                p.rot(head, e[0] - 0.55 * perch_rot[0], e[1] - 0.55 * perch_rot[1], e[2] - 0.55 * perch_rot[2])
            elif root:
                # (a one-bone crow turns its whole self a little with its head's turns)
                p.rot(root, 0.0, -0.25 * hy, 0.0)
        del crouch
        # the animation's carry events (a crow listed in one flies where it says: _carry)
        for ev in self.events:
            if ev[0] == "carry" and c.kit:
                self._carry(rig, c, sched, t, p, ev)

    def _event(self, ev, c, sched, t, ry, rx, rz, px, py, pz, wing, tail_x, scale, hy, hp):
        kind = ev[0]
        if kind == "burst":
            t0, t1 = ev[1], ev[2]
            if len(ev) > 3 and ev[3] is not None and c.i not in ev[3]:
                return ry, rx, rz, px, py, pz, wing, tail_x, scale, hy, hp
            st = t0 + 0.12 * sched["stagger"]
            land = t1 + 0.35 * ((sched["stagger"] + 0.37 * c.i) % 1.0)
            if st - 0.08 <= t <= land + 0.35:
                rise = tkit.smooth((t - st) / 0.22)
                fall = tkit.smooth((t - land) / 0.24)
                hover = rise * (1.0 - fall)
                crouch = tkit.bump(t, st - 0.08, st - 0.02, st - 0.02, st + 0.05)
                squash = tkit.bump(t, land + 0.2, land + 0.25, land + 0.25, land + 0.35)
                h = 5.0 + 3.5 * ((c.i * 0.618) % 1.0)
                py += h * hover + 0.6 * math.sin(2 * math.pi * 1.6 * (t - st)) * hover - 0.7 * crouch - 0.5 * squash
                # (each drifts out away from the coat as it rises, never in over it)
                out = np.array([c.feet[0], 0.0, c.feet[2] - 1.0])
                out = out / max(np.linalg.norm(out), 1e-6)
                drift = 2.5 * hover
                px += drift * out[0]
                pz += drift * out[2]
                beat = math.sin(2 * math.pi * (FLAP_HZ * (t - st) + sched["phase"]))
                flare = tkit.bump(t, land - 0.05, land + 0.12, land + 0.12, land + 0.32)
                w = hover * (40.0 + 34.0 * beat) + 55.0 * flare
                wing[0] += w
                wing[1] += w
                tail_x += 18.0 * hover + 20.0 * flare
                rx += -10.0 * hover
                hp += -10.0 * hover
        elif kind == "flap":
            t0, t1, strength = ev[1], ev[2], ev[3]
            if len(ev) > 4 and ev[4] is not None and c.i not in ev[4]:
                return ry, rx, rz, px, py, pz, wing, tail_x, scale, hy, hp
            env = tkit.bump(t, t0, t0 + 0.08, t1 - 0.12, t1) * strength
            if env > 0:
                beat = math.sin(2 * math.pi * (FLAP_HZ * (t - t0) + sched["phase"]))
                wing[0] += env * (32.0 + 24.0 * beat)
                wing[1] += env * (32.0 + 24.0 * beat)
                py += 0.6 * env
        elif kind in ("launch", "leave"):
            # launch: it crouches and springs off at tl (the game sends it from there when it's one of those he sends,
            # and hides its perch), flaps up over its perch and, if it was one he kept, lands back `back` s later;
            # leave: the same spring, then up and away (hidden `gone` s later: the game's crow has taken over)
            i, tl = ev[1], ev[2]
            if i == c.i:
                back = ev[3] if (kind == "launch" and len(ev) > 3) else (0.62 if kind == "launch" else None)
                crouch = tkit.bump(t, tl - 0.22, tl - 0.08, tl - 0.08, tl)
                if len(ev) > 4 and ev[4] is not None:
                    crouch *= ev[4]
                spring = tkit.smooth((t - tl) / 0.12)
                if back is not None:
                    land = tl + back
                    fall = tkit.smooth((t - (land - 0.24)) / 0.24)
                    up = spring * (1.0 - fall)
                    sched["air"] = max(sched.get("air", 0.0), up)
                    rise = 3.0 + 2.2 * tkit.smooth((t - tl - 0.1) / 0.2)
                    # (a 6th value: how hard it flares its wings and squashes as it lands, 1 default: less where
                    # its perch has little room round it)
                    fl = ev[5] if (kind == "launch" and len(ev) > 5 and ev[5] is not None) else 1.0
                    squash = fl * tkit.bump(t, land, land + 0.05, land + 0.05, land + 0.15)
                    flare = fl * tkit.bump(t, land - 0.22, land - 0.06, land - 0.06, land + 0.06)
                    py += -1.0 * crouch + rise * up - 0.5 * squash
                    beat = math.sin(2 * math.pi * (FLAP_HZ * (t - tl)))
                    w = 25.0 * crouch + up * (45.0 + 30.0 * beat) + 50.0 * flare
                    out = np.array([c.feet[0], 0.0, c.feet[2] - 1.0])
                    out = out / max(np.linalg.norm(out), 1e-6)
                    px += 1.8 * up * out[0]
                    pz += 1.8 * up * out[2]
                    rx += -8.0 * up
                    tail_x += 15.0 * crouch + 16.0 * up + 18.0 * flare
                else:
                    gone = ev[3] if len(ev) > 3 else 0.15
                    away = tkit.smooth((t - tl) / 0.3)
                    sched["air"] = max(sched.get("air", 0.0), spring)
                    py += -1.0 * crouch + 3.0 * spring + 6.0 * away
                    out = np.array([c.feet[0], 0.0, c.feet[2] - 1.0])
                    out = out / max(np.linalg.norm(out), 1e-6)
                    px += 5.0 * away * out[0]
                    pz += 5.0 * away * out[2]
                    beat = math.sin(2 * math.pi * (FLAP_HZ * (t - tl)))
                    w = 25.0 * crouch + spring * (45.0 + 30.0 * beat)
                    tail_x += 15.0 * crouch + 18.0 * spring
                    if t >= tl + gone:
                        scale = 0.0
                wing[0] += w
                wing[1] += w
        elif kind == "hide":
            if t >= ev[1] and (len(ev) < 3 or ev[2] is None or c.i in ev[2]):
                scale = 0.0
        elif kind == "neutral":
            t0, t1 = ev[1], ev[2]
            span = max(t1 - t0, 0.05)
            st = t0 + 0.3 * span * sched["stagger"]
            e = tkit.smooth((t - st) / (0.7 * span))
            hy *= 1.0 - e
            hp *= 1.0 - e
        return ry, rx, rz, px, py, pz, wing, tail_x, scale, hy, hp


    # ---------------------------------------------------------------- carry: a crow flown anywhere (the arm opening)

    def _carry(self, rig, c, sched, t, p, ev):
        """
        ("carry", crows, t0, t1, where[, opts]): each listed crow springs off its perch at t0, flies wherever where(t)
        puts it and lands back on its perch at t1 (it eases from its perch onto the path over opts["ease_in"] s and back
        over opts["ease_out"] s, a crouch before it springs, a flare and a squash as it lands). where(t) returns a list,
        one entry a listed crow: a dict {"at": its feet (Bedrock units, the model's frame), "face": the way it faces
        (optional: else along its flight), "scale": 0..1 (0 out of sight), "flap": its wingbeats' strength (about 1),
        "glide": 0..1 (its wings held out), "grip": 0..1 (its legs down, holding on: else tucked back in flight),
        "bank": extra roll (degrees)}, or None (on its perch: the event leaves it be). Each crow beats its wings on its
        own clock and banks into its turns; its head is held level.
        """
        crows, t0, t1, where = ev[1], ev[2], ev[3], ev[4]
        opts = ev[5] if len(ev) > 5 else {}
        if c.i not in crows or t < t0 - 0.25 or t > t1 + 0.22:
            return
        k = list(crows).index(c.i)
        kit = c.kit
        parts = c.parts
        root = c.root
        ease_in = opts.get("ease_in", 0.22)
        ease_out = opts.get("ease_out", 0.3)
        ph = sched["phase"]
        crouch = tkit.bump(t, t0 - 0.22, t0 - 0.08, t0 - 0.08, t0)
        squash = tkit.bump(t, t1, t1 + 0.05, t1 + 0.05, t1 + 0.18)
        flare = tkit.bump(t, t1 - 0.3, t1 - 0.1, t1 - 0.1, t1 + 0.08)
        body, legs = parts.get("body"), parts.get("legs")
        wl, wr, tail, head = _find(parts, "wing_l"), _find(parts, "wing_r"), _find(parts, "tail"), _find(parts, "head")
        w = 0.0
        e = None
        if t0 <= t <= t1:
            e = self._carry_at(where, t, k)
            if e is not None:
                w = tkit.smooth((t - t0) / ease_in) * tkit.smooth((t1 - t) / ease_out)
        if e is not None and w > 1e-6:
            m = rig.m
            P = tkit.world(m, p, c.sits_on)
            piv = tkit._g(c.feet) / 16.0
            life = p.get3(root)
            pos_life = tkit._g(life[1]) / 16.0
            perch_w = (P @ np.append(piv + pos_life, 1.0))[:3]
            tgt = tkit._g(np.asarray(e["at"], dtype=float)) / 16.0
            at_w = perch_w + (tgt - perch_w) * w
            local = (np.linalg.inv(P) @ np.append(at_w, 1.0))[:3] - piv
            # its facing in flight (Bedrock): along its path, nose following its climb, banking into its turns
            pa = self._carry_point(where, t - 0.05, k, e)
            pb = self._carry_point(where, t + 0.05, k, e)
            vel = (pb - pa) / 0.1
            prev_face = sched.get("carry_face")
            if e.get("face") is not None:
                f = tkit.unit(np.asarray(e["face"], dtype=float))
            elif np.linalg.norm(vel) > 8.0:
                hz = math.hypot(vel[0], vel[2])
                pitch = math.atan2(vel[1], max(hz, 1e-6)) * 0.55
                pitch = max(-0.6, min(0.6, pitch))
                hd = np.array([vel[0], 0.0, vel[2]]) / max(hz, 1e-6)
                f = tkit.unit(hd * math.cos(pitch) + np.array([0.0, math.sin(pitch), 0.0]))
            else:
                f = prev_face if prev_face is not None else np.array(
                    [math.sin(math.radians(c.yaw)), 0.0, -math.cos(math.radians(c.yaw))])
            sched["carry_face"] = f
            back = -f
            left = tkit.unit(np.cross([0.0, 1.0, 0.0], back))
            bank = float(e.get("bank", 0.0))
            if e.get("face") is None:
                # (banked into its turns: worked out from its path, only when the path also sets its facing)
                pc = self._carry_point(where, t - 0.1, k, e)
                pd = self._carry_point(where, t + 0.1, k, e)
                acc = (pd - 2.0 * self._carry_point(where, t, k, e) + pc) / 0.01
                bank += float(np.clip(-0.045 * float(np.dot(acc, left)), -38.0, 38.0))
            up = np.cross(back, left)
            ca, sa = math.cos(math.radians(bank)), math.sin(math.radians(bank))
            left, up = left * ca + up * sa, up * ca - left * sa
            F = np.diag([-1.0, 1.0, 1.0])
            Qg = F @ np.column_stack([left, up, back]) @ F
            Yg = F @ kit.yaw_turn(c.yaw) @ F
            L = P[:3, :3].T @ Qg @ Yg.T
            R_life = tkit.rot3(life[0])
            D = R_life.T @ L
            ang = math.acos(float(np.clip((np.trace(D) - 1.0) / 2.0, -1.0, 1.0)))
            if ang > 1e-9:
                ax = np.array([D[2, 1] - D[1, 2], D[0, 2] - D[2, 0], D[1, 0] - D[0, 1]]) / (2.0 * math.sin(ang))
                R = R_life @ tkit.axis_angle(ax, ang * w)
            else:
                R = R_life
            from kit.geo import euler_bedrock
            eul = euler_bedrock(R, sched.get("carry_prev"))
            sched["carry_prev"] = list(eul)
            life[0] = list(eul)
            life[1] = [-local[0] * 16.0, local[1] * 16.0, local[2] * 16.0]
            s = float(e.get("scale", 1.0))
            life[2] = [s, s, s]
        # (its own life's wings, tail and crouch handed over to these, and back, over a few frames at the edges)
        ov = tkit.smooth((t - (t0 - 0.25)) / 0.06) * tkit.smooth(((t1 + 0.22) - t) / 0.06)

        def put(bone, ch, val):
            g = p.get3(bone)
            old_v = np.array(g[ch], dtype=float)
            new_v = np.array(val, dtype=float)
            if ch == 0:
                new_v = new_v + 360.0 * np.round((old_v - new_v) / 360.0)
            g[ch] = list(old_v + (new_v - old_v) * ov)

        # its body: crouched to spring, squashed as it lands, level in flight
        dip = -1.0 * crouch - 0.55 * squash
        if body:
            put(body, 1, [0.0, dip, 0.0])
            if legs:
                put(legs, 1, [0.0, -dip, 0.0])
        # its wings: beating on its own clock (harder while it climbs or carries), held out to glide, flared to land
        beat_hz = _hz(FLAP_HZ * (1.0 + 0.08 * ((c.i * 0.37) % 1.0)), 1.0, False)
        beat = math.sin(2.0 * math.pi * (beat_hz * (t - t0) + ph))
        strength = float(e.get("flap", 1.0)) if e is not None else 0.0
        glide = float(e.get("glide", 0.0)) if e is not None else 0.0
        flying = w
        fl = float(opts.get("flare", 1.0))
        phi = (25.0 * crouch + flying * ((1.0 - glide) * (52.0 + 40.0 * strength * beat) + glide * (74.0 + 4.0 * beat))
               + 50.0 * fl * flare * (1.0 - flying) + 30.0 * fl * squash)
        for wb, sg, name in ((wl, 1.0, "wing_l"), (wr, -1.0, "wing_r")):
            if wb:
                put(wb, 0, kit.crow_euler(name, (0.0, 0.0, sg * min(phi, 100.0)), c.yaw, c.pose))
        if tail:
            tx = 14.0 * crouch + flying * (8.0 + 6.0 * glide) + 18.0 * flare + 10.0 * squash
            put(tail, 0, kit.crow_euler("tail", (-tx, 0.0, 0.0), c.yaw, c.pose))
        # its head: turned back to its body's front (whatever its perched pose) and held level against its pitch
        if head and flying > 1e-6:
            hq = kit.POSES.get(c.pose, {}).get("head") if isinstance(c.pose, str) else None
            Qh = kit.as_turn(hq).T if hq is not None else np.eye(3)
            pitch_deg = 0.0
            f = sched.get("carry_face")
            if f is not None:
                pitch_deg = math.degrees(math.asin(max(-1.0, min(1.0, float(f[1])))))
            look = kit.turn(x=-0.6 * pitch_deg + 4.0 * math.sin(2.0 * math.pi * (1.3 * t + ph)),
                            y=6.0 * math.sin(2.0 * math.pi * (0.9 * t + ph * 1.7)))
            hfly = np.array(kit.crow_euler("head", Qh @ look, c.yaw, c.pose))
            hlife = np.array(p.get3(head)[0])
            # (turned from its life's head to its flying one by a share of the turn between them, not by blending
            # angles: two ways of writing the same turn blend into different turns, and a switch between them jumps)
            from kit.geo import euler_bedrock
            Rl, Rf = tkit.rot3(list(hlife)), tkit.rot3(list(hfly))
            D = Rl.T @ Rf
            ang = math.acos(float(np.clip((np.trace(D) - 1.0) / 2.0, -1.0, 1.0)))
            if ang > 1e-9:
                ax = np.array([D[2, 1] - D[1, 2], D[0, 2] - D[2, 0], D[1, 0] - D[0, 1]]) / (2.0 * math.sin(ang))
                Rh = Rl @ tkit.axis_angle(ax, ang * flying)
            else:
                Rh = Rl
            p.get3(head)[0] = list(euler_bedrock(Rh, list(hlife)))
        # its legs: down holding on while it carries, else tucked back in flight
        if legs and flying > 1e-6:
            grip = float(e.get("grip", 0.0)) if e is not None else 0.0
            tuck = (1.0 - grip) * flying
            if tuck > 1e-6:
                p.get3(legs)[0] = list(kit.crow_euler("legs", (-55.0 * tuck, 0.0, 0.0), c.yaw, c.pose))

    @staticmethod
    def _carry_at(where, t, k):
        got = where(t)
        if got is None or k >= len(got):
            return None
        return got[k]

    def _carry_point(self, where, t, k, fallback):
        e = self._carry_at(where, t, k)
        if e is None:
            e = fallback
        return np.asarray(e["at"], dtype=float)


def _find(parts, key):
    if key in parts:
        return parts[key]
    for k, v in parts.items():
        kk = k.replace("_", "")
        if kk == key.replace("_", "") or (key == "head" and kk.endswith("head")):
            return v
    return None


def _head_at(heads, t, length, loop):
    """The head's (yaw, pitch, cock) at time t: each target reached in a quick snap (0.13 s) and held."""
    if not heads:
        return 0.0, 0.0, 0.0
    seq = heads
    if loop:
        prev = heads[-1]
        seq = [[prev[0] - length] + prev[1:]] + heads + [[h[0] + length] + h[1:] for h in heads[:1]]
    else:
        seq = [[-1.0, 0.0, 0.0, 0.0]] + heads
    cur = seq[0][1:]
    for i in range(1, len(seq)):
        st = seq[i][0]
        if t < st:
            break
        u = (t - st) / 0.13
        e = _ease_snap(u) if u < 1.0 else 1.0
        prev = cur
        cur = [prev[j] + (seq[i][1 + j] - prev[j]) * e for j in range(3)]
    return tuple(cur)


def _hop_turn(events, t, length, loop):
    """How far its hops so far have turned it (each hop's turn eased in over the hop)."""
    total = 0.0
    hops = [e for e in events if e[0] == "hop"]
    for kind, st, dur, a, b in hops:
        u = tkit.smooth((t - st) / dur)
        total += a * u
    if loop and hops:
        # (in a loop the turns cancel by the end; before the first hop the crow is where the last left it)
        pass
    return total


def _mean_rot(rots):
    M = sum(rots) / len(rots)
    U, _S, Vt = np.linalg.svd(M)
    R = U @ Vt
    if np.linalg.det(R) < 0:
        U[:, -1] *= -1
        R = U @ Vt
    return R


def _small_euler(R):
    """Bedrock-ish angles (x, y, z degrees) of a small turn (GeckoLib space), for steadying a head against it."""
    from kit.geo import euler_bedrock
    e = euler_bedrock(R)
    return np.array([(v + 180.0) % 360.0 - 180.0 for v in e])


def _rot3(e):
    from kit.geo import gecko_rotation
    return gecko_rotation(*e)[:3, :3]


def _turn(yaw, a, b, c):
    """The 3x3 turn (GeckoLib space) of a crow facing `yaw` (degrees to its own left of the model's front)."""
    return _rot3((0.0, -yaw, 0.0))


def _euler_of(R):
    from kit.geo import euler_bedrock
    return euler_bedrock(R)


def _crow_euler(yaw, pitch, turn_left, roll_left):
    """
    Bedrock angles (in the bone's frame, which is the model's) of a turn given in a crow's own frame: `pitch` tips its
    top towards its own front (a head nodding down, a tail flicking up when it points back), `turn_left` turns its front
    to its own left, `roll_left` rolls its top to its own left. (Its bones have no rest turn: their axes are the model's,
    so a crow facing sideways needs its pitch and roll turned round with it.)
    """
    Y = _turn(yaw, 0, 0, 0)
    L = _rot3((pitch, -turn_left, roll_left))
    return _euler_of(Y @ L @ Y.T)


def _lowpass(x, loop, tau):
    """Each column of x smoothed (a first-order filter run forwards, then back over that, so it doesn't lag). A loop's
    last frame is its first again: it's filtered once, round and round until it repeats itself."""
    dt = tkit.STEP
    k = 1.0 - math.exp(-dt / tau)
    src = np.array(x, dtype=float)
    n = len(src) - 1 if loop else len(src)
    passes = 6 if loop else 1

    def run(arr, order):
        out = arr.copy()
        v = arr[order[-1]].copy() if loop else arr[order[0]].copy()
        for _ in range(passes):
            for i in order:
                v += (arr[i] - v) * k
                out[i] = v
        return out

    fwd = run(src, list(range(n)))
    out = run(fwd, list(range(n - 1, -1, -1)))
    if loop:
        out[-1] = out[0]
    return out


def _hz(f, length, loop):
    """A frequency nudged so a loop holds a whole number of its cycles (its end then meets its start)."""
    if not loop or length <= 0:
        return f
    return max(1, round(f * length)) / length
