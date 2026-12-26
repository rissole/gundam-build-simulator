#!/usr/bin/env python3
"""The whole chest: every sub-assembly's counts, the default order page by page, the ready-made list, hardware for the drawers, and whether neighbours fit each other.

    python3 design/torso/chest/parts/whole.py          prints it and writes whole.csv (one row a page, in the default order)
    python3 design/torso/chest/parts/whole.py fit      also runs each sub-assembly's own check (kit.check), looks for empty screw holes and pieces with two shapes, turns the shoulder and its motors (sockets.py more), then checks every piece against every other sub-assembly's pieces, what each finished unit rests on, plugs, screw tips and cable clips (some minutes)
"""
import collections, csv, importlib, itertools, math, multiprocessing, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import kit
# The default order: (sub-assembly, "first page..last page") or (…, …, n) for n of its units on this pass; or a step of the chest itself: (title, control, where, seconds).
# Bench builds sit between the lift steps, and a pair is built one at a time, so no stretch of small work goes on long without a carry, a test, a lift or a first movement.
PEND = "pendant"
ORDER = [("base", "first..spinenut"), ("mounts", "base..stud", 1), ("base", "brackets..railbolts"), ("mounts", "base..stud", 3), ("base", "bearers..seals"), ("neck", "nest..window"), ("mounts", "carry..deck"),
         ("skeleton", "feet..caps"), ("wheels", "w1..w12"), ("skeleton", "front..lids"), ("neck", "carry..land"), ("dock", "neck..coil"),
         ("Bring the skeleton up", PEND, "lift", 15), ("dock", "shoes..service"), ("floor", "f1..f2"), ("floor", "f4..f4"), ("floor", "f3..f3"), ("floor", "f5..f14"), ("coreframe", "p1..p5"), ("dock", "box..power"), ("coreframe", "c1..l6"), ("Send it down again", PEND, "lift", 15),
         ("hubmotor", "m1..m10", 1), ("turn", "web..close", 1), ("hubmotor", "m11..m11", 1), ("turn", "brake..brake", 1), ("sockets", "rim..power", 1), ("screens", "s-frame..s-test", 1), ("cage", "c1..c15"), ("hubmotor", "m1..m10", 1), ("turn", "web..close", 1), ("hubmotor", "m11..m11", 1), ("turn", "brake..brake", 1), ("sockets", "rim..power", 1), ("backs", "b1..m1"),
         ("pedals", "piston..heel"), ("sticks", "bearing..grip", 1), ("seat", "blocks..tug"), ("screens", "s-frame..s-test", 1), ("seat", "reelon..feet"), ("door", "piston..charge"), ("seat", "drop..bolt"),
         ("sticks", "second..second"), ("sticks", "bearing..grip", 1), ("sticks", "rail..live"), ("door", "posts..throw"), ("screens", "s-frame..s-test", 1), ("door", "cover..shut"), ("screens", "s-frame..s-test", 1), ("screens", "m-frame..m-glass", 1),
         ("Ride the cockpit in", "pilot's sticks", "cockpit", 20), ("Plug in the cockpit's two cables", "plug", "lift down", 20), ("screens", "s-lower..s-upper"), ("screens", "m-hang..m-hang"), ("Shut the cockpit door", "swing down", "lift down", 6), ("skeleton", "tiebuild..wind"),
         ("front", "r1..r12"), ("intake", "frame..seal", 1), ("front", "l1..m2"), ("intake", "frame..seal", 1), ("Stand the intakes on the front's stands", "crane", "stand", 110), ("Press the intakes in", "push", "lift down", 60), ("hatch", "hooks..shut"), ("belly", "inner..pull0"), ("coreframe", "k1..k4"), ("top", "f1..m2"), ("belly", "ptop..bar"), ("belly", "cribs..cover"),
         ("Bring the chest up", PEND, "lift", 15), ("Try the intakes and the hatch", "push", "lift up", 30), ("belly", "hang..chang"), ("belly", "covers..htop"), ("Fly the chest to the waist", "crane", "waist", 120), ("Four waist bolts", "torque wrench", "waist", 64), ("Two service plugs", "plug", "waist", 20), ("coreframe", "m1..m1"), ("belly", "down..down")]
# What a page or chest step waits for outside its own sub-assembly, as on the direction page. "sub.page" or a step's title.
CROSS = {"skeleton.feet": ["mounts.deck", "base.seals"], "neck.carry": ["skeleton.lids"], "dock.neck": ["neck.land"], "Bring the skeleton up": ["dock.coil"], "dock.shoes": ["Bring the skeleton up"], "coreframe.l1": ["dock.power"], "coreframe.m1": ["Four waist bolts"], "Send it down again": ["base.seals"],
         "sockets.side": ["coreframe.l6"], "hubmotor.m11": ["turn.close"], "turn.brake": ["hubmotor.m11"], "sockets.box": ["turn.brake"], "backs.m1": ["sockets.bolt"], "floor.f1": ["wheels.w12"], "cage.c1": ["floor.f14"], "pedals.carry": ["cage.c15"], "seat.carry": ["cage.c15"], "sticks.rail": ["cage.c15"], "door.plates": ["cage.c15"],
         "Ride the cockpit in": ["coreframe.l6", "door.shut", "seat.bolt", "sticks.live", "pedals.heel"], "Plug in the cockpit's two cables": ["Ride the cockpit in"], "screens.s-lower": ["Ride the cockpit in"], "screens.m-hang": ["Ride the cockpit in"],
         "Shut the cockpit door": ["screens.m-hang", "screens.s-upper"], "skeleton.ties": ["Ride the cockpit in"], "front.m1": ["Plug in the cockpit's two cables", "Shut the cockpit door", "skeleton.wind"], "Stand the intakes on the front's stands": ["front.m1", "intake.seal"], "Press the intakes in": ["front.m2", "Stand the intakes on the front's stands"],
         "hatch.hang": ["front.m2"], "top.m1": ["backs.m1", "hatch.shut"], "Bring the chest up": ["Press the intakes in", "top.m2"], "Try the intakes and the hatch": ["Bring the chest up"], "belly.hang": ["Bring the chest up"], "belly.covers": ["Bring the chest up"],
         "belly.panel": ["Bring the chest up"], "Fly the chest to the waist": ["belly.htop", "belly.covers", "belly.panel"], "Four waist bolts": ["Fly the chest to the waist"], "Two service plugs": ["Fly the chest to the waist"], "belly.down": ["Four waist bolts"]}
LIFT = {"Bring the skeleton up": 1, "Send it down again": 0, "Bring the chest up": 1}
JOINS = [("CH-426", "CH-469")]          # pairs of part numbers in different sub-assemblies meant to overlap: the release wire hooks through the brake's ring
REPEAT = {"screens": lambda page: 2 if page.id in ("s-lower", "s-upper") else 4 if page.id.startswith("s-") else 1, "sticks": lambda page: 1 if page.id == "second" else 2}      # how often a page's work is done, where that isn't the whole sub-assembly's `units`
def times(n, sub, page): return REPEAT[n](page) if n in REPEAT else sub.units
SAYS = {"base": ("Base", "Waist flange, feet, legs, track and deck, from an empty lift", "Lift, up"), "mounts": ("Rubber mounts", "Four; each catches and holds a corner of the cockpit", "Bench"),
        "skeleton": ("Skeleton", "Ribs, spine, shoulder beam, rails, front ties", "Lift, down"), "neck": ("Neck mount", "The fixed seat of the head", "Bench"), "dock": ("Core dock and power", "The core's cradle, breakers and cables", "Lift, up"),
        "coreframe": ("Core frame", "Gunmetal frame, ivory side plates and sill round the core's door; two corner covers", "Stand, then lift, up"),
        "hubmotor": ("Shoulder hub motors", "Motor and brake in the middle of each turning joint", "Bench"), "turn": ("Shoulders' turning joints", "Ball ring, planet gears, stops and tongue: the whole arm turns on them", "Socket stand"),
        "sockets": ("Shoulder sockets", "The bearings the arms hang from", "Socket stand"), "wheels": ("Cockpit wheels", "Two geared drives with brakes, two plain wheels", "Bench"), "floor": ("Cockpit floor", "Frame, battery, cables; drops onto its wheels", "Track"),
        "cage": ("Cockpit cage", "Posts, roof, wiring, panels, padding", "Track"), "seat": ("Pilot's seat", "Slide, crash struts, harness, belt reel", "Bench"), "sticks": ("Pilot's sticks", "Two; they drive the ride", "Bench"), "pedals": ("Pedals", "Two on one shaft, with dampers", "Bench"),
        "door": ("Cockpit door", "Hinges, gas springs, latch, seal", "Bench"), "screens": ("Screens", "Four side panels and the main screen", "Bench"), "intake": ("Intakes", "Ochre grille, vanes, filter, fan", "Bench"), "hatch": ("Hatch", "Armoured door, opener, catch", "Bench"),
        "front": ("Chest front", "Two armour boxes and the way in", "Stand"), "top": ("Top and collar", "Closes the chest round the neck", "Stand"), "backs": ("Back plates", "Two, hooked on the shoulder beam", "Stand"), "belly": ("Belly", "Sliding plates, panel, side covers", "Bench")}
def page_tables(**tables):
    """Keep the two tables on the direction page true: everything between the markers is written here."""
    p = os.path.join(HERE, "..", "direction.md"); s = open(p, encoding="utf-8").read()
    for k, t in tables.items():
        a, b = f"<!-- {k}: written by parts/whole.py -->", f"<!-- /{k} -->"
        if a in s: s = s[:s.index(a)+len(a)]+"\n"+"\n".join(t)+"\n"+s[s.index(b):]
    open(p, "w", encoding="utf-8").write(s)
def blocks(S):
    """The default order in one line a stretch: what, how many of a set, minutes."""
    out, seen = [], collections.Counter()
    for o in ORDER:
        if o[0] not in S: out.append(f"**{o[0]}**"); continue
        s = S[o[0]]; ids = [g.id for g in s.pages]; a, b = [ids.index(x) for x in o[1].split("..")]; pg = s.pages[a:b+1]; seen[o[0]] += 1
        t = sum((o[2] if len(o) > 2 else times(o[0], s, g))*(6+g.extra+sum(map(kit.seconds, s.on(g)))) for g in pg)/60; part = "" if len(pg) == len(ids) else f": {pg[0].title}" if a == b else f": {pg[0].title} to {pg[-1].title}"
        out.append(f"{SAYS[o[0]][0]}{part}{f', {o[2]} of {times(o[0], s, pg[0])}' if len(o) > 2 and times(o[0], s, pg[0]) > 1 else ''} ({t:.0f})")
    return [" → ".join(out)+"."]
def merged(ready):
    """One row a part number; all the leads together."""
    g = collections.OrderedDict()
    for n, k, name, c, size, why in ready:
        lead = why.startswith("Lead"); q = g.setdefault("Lead" if lead else k, [name if not lead else "Leads", [], 0, size if not lead else "coiled", why if not lead else "Soft cables with their plugs on"]); q[2] += c
        if SAYS[n][0] not in q[1]: q[1].append(SAYS[n][0])
    return [f"| {a} | {', '.join(b)} | {c} | {d} | {e} |" for a, b, c, d, e in g.values()]
def subs():
    names = ("base", "mounts", "skeleton", "neck", "dock", "coreframe", "hubmotor", "turn", "sockets", "wheels", "floor", "cage", "seat", "sticks", "pedals", "door", "screens", "intake", "hatch", "front", "top", "backs", "belly")
    got = {n: getattr(importlib.import_module(n), "SUB", None) for n in names if os.path.exists(os.path.join(HERE, n+".py"))}; return {n: v for n, v in got.items() if v}
def walk(sub):
    """Every order the pages allow: each refusal names a page that can be done now, or leads to one that can."""
    ids = [p.id for p in sub.pages]; w = {p: sub.waits(i) for i, p in enumerate(ids)}; seen, todo, bad = {frozenset()}, [frozenset()], []
    if len({p.tell for p in sub.pages}) != len(ids): bad.append("two pages share a refusal")
    while todo and len(seen) < 20000:
        s = todo.pop()
        for p in ids:
            if p in s: continue
            miss = next((q for q in w[p] if q not in s), None)
            if miss is None:
                n = s | {p}
                if n not in seen: seen.add(n); todo.append(n)
                continue
            for _ in ids:                     # follow what the refusal says down to something that can be done
                deeper = next((q for q in w[miss] if q not in s), None)
                if deeper is None: break
                miss = deeper
            else: bad.append(f"{p} is never answered")
    return len(seen), bad
def bolting(g, on):
    """Does the page end with the wrench? By its control's words or by the tool of its last screws and nuts."""
    last = [p.tool for p in on if p.pn[:2] in ("H-", "C-", "N-")][-1:]
    return bool(re.search(r"(bolts?|nuts?|wrench|torque.*|bolts?,.*|nuts?,.*|bolts from below)$", g.control)) or bool(last and "wrench" in last[0] and re.search("screw|bolt", g.control) and "hand" not in g.control)
def outside(S, done, me, share=1):
    """What page or step `me` waits for in other sub-assemblies and hasn't got. A pair may go one unit at a time: the first shoulder socket needs only what the first needs."""
    bad = []
    for w in CROSS.get(me, []):
        if "." not in w: ok = done[w]
        else:
            n, g = w.split("."); k = next(p for p in S[n].pages if p.id == g); ok = done[n, g] >= share*times(n, S[n], k)
        if not ok: bad.append(f"{me} comes before {w}")
    return bad
# How finished things leave the place they were built in. Pages say it themselves by `where` and `waits`; LEAVES names the step for what waits for a page of another sub-assembly or a chest step.
MADE = ("bench", "socket stand", "stand", "floor")
LEAVES = {"wheels": "floor.f7", "hubmotor": "hubmotor.m11", "turn": "sockets.side", "intake": "Stand the intakes on the front's stands", **dict.fromkeys(("floor", "cage", "seat", "sticks", "pedals", "door"), "Ride the cockpit in")}
WHEELED = {"front.t4", "Ride the cockpit in"}                  # rolls there itself, on its stand or on the cockpit's own wheels
FREES = {("sockets.ringhalf", "marry")}      # it waits for a place to get free, the trestles once the cup has left; what was built there doesn't go on
STAYS = {"base.down", "floor.f8", "coreframe.l1", "belly.down", "skeleton.wind", "Press the intakes in", "Plug in the cockpit's two cables", "Shut the cockpit door", "Try the intakes and the hatch", "Four waist bolts", "Two service plugs"}      # a move on the lift, its wheels, its rails or the stand the crane set it on, or nothing is carried
LIFTED = 6                                                     # that many pieces in a row by crane or by hoist, no more; then something else
def lifts(S):
    """How the heavy pieces come, in the default order: the longest runs of crane or hoist without a break by the other, the trolley or ten minutes of lighter work."""
    runs, now, light = [], [None, 0, ""], 0
    for o in ORDER:
        if o[0] not in S: now = [None, 0, ""]; continue
        s = S[o[0]]; ids = [g.id for g in s.pages]; a, b = o[1].split(".."); n = o[2] if len(o) > 2 else None
        for g in s.pages[ids.index(a):ids.index(b)+1]:
            u = n or times(o[0], s, g)
            for p in s.on(g):
                if p.carry in ("crane", "hoist", "trolley"):
                    if p.carry != now[0] or light > 600: now = [p.carry, 0, f"{o[0]}.{g.id}"]; runs.append(now)
                    now[1] += round(u*len(p.placed)*p.share); light = 0
                else: light += u*kit.seconds(p)
    c = collections.Counter(); [c.update({w: k}) for w, k, _ in runs]; print("\nHeavy pieces: "+", ".join(f"{k} by {w}" for w, k in c.most_common())+"; longest runs: "+", ".join(f"{k} by {w} from {at}" for w, k, at in sorted(runs, key=lambda r: -r[1])[:6]))
    return [f"{k} pieces in a row by {w} from {at}, over {LIFTED}" for w, k, at in runs if w != "trolley" and k > LIFTED]
def goes(S):
    """What was built in one place and goes on in another: (page or step it goes on at, control, sub-assembly, pages that built it). Read off the pages: where two things meet, the one that isn't there yet moves, or the lighter one."""
    out, steps = [], {**{f"{n}.{g.id}": g.control for n, s in S.items() for g in s.pages}, **{o[0]: o[1] for o in ORDER if o[0] not in S}}
    for n, s in S.items():
        group = {}; rough = {g.id: sum(math.prod(p.size)*kit.density(p)*len(p.placed) for p in s.on(g)) for g in s.pages}
        loose = lambda on: not any(f"{n}.{p}" in CROSS for p in on)      # put together beside the lift: a page that waits for another sub-assembly is one that fits it to the chest
        for i, g in enumerate(s.pages):
            here = "lift" if g.where.startswith("lift") else g.where; met = sorted({id(group[w]): group[w] for w in s.waits(i) if (f"{n}.{g.id}", w) not in FREES}.values(), key=lambda t: (t[0] != here, -sum(rough[p] for p in t[1])))
            out += [(f"{n}.{g.id}", g.control, n, t[1]) for t in met[bool(met) and met[0][0] == here:] if t[0] in MADE or loose(t[1])]
            all_ = (here, [p for t in met for p in t[1]]+[g.id]); group.update({p: all_ for p in all_[1]})
        for w, on in {id(t): t for t in group.values()}.values():
            if w not in MADE and (n in ("base", "mounts") or not loose(on)): continue      # it is on the chest; the chest starts with these two
            at = LEAVES.get(n, "")
            if at in WHEELED and w == "bench": at = ""                # only what stands in the cockpit rides in with it
            out.append((at or f"{n}, pages {on[0]} to {on[-1]}: nothing says how what they build goes on the chest from the {w}; fit it on a page or put it in LEAVES", steps.get(at, ""), n, on))
    return out
def heaviest(s, pages):
    """The heaviest single thing among what these pages built: (kg, how many things, its first number). Pieces whose boxes come within 4 mm hang together."""
    q = [(z, p) for p in s.pieces if p.page in pages for z in p.placed]; m = {id(p): kit.kg(p)*p.share for _, p in q}; lump = list(range(len(q)))
    for i, (a, _) in enumerate(q):
        for j, (b, _) in enumerate(q[:i]):
            if lump[i] != lump[j] and all(a.lo[k]-.004 < b.hi[k] and b.lo[k]-.004 < a.hi[k] for k in range(3)): old, new = lump[i], lump[j]; lump = [new if v == old else v for v in lump]
    t = {v: sum(m[id(p)] for w, (_, p) in zip(lump, q) if w == v) for v in set(lump)}; v = max(t, key=t.get); return t[v], len(t), next(z.key for w, (z, _) in zip(lump, q) if w == v)
OFF = re.compile(r"\b(un(hook|clip|hitch|sling|shackle)\w*|(let|lets|letting)( the)?( \w+)? go|leav\w+|push\w* away|send\w*|without|no|lock\w*|park\w*|free|release)\b[^,;.]*", re.I)
def lifter(control, what="crane|hoist"):
    """Does this control name a machine at work? Unhooking the crane, letting it go or locking the wheel lifts and turns nothing."""
    return re.search(what, OFF.sub("", control))
def units(S):
    """The same for what is finished before it goes on: over 60 kg the page's or step's own control has to name the crane or the hoist, or the thing rolls."""
    bad, got, on = [], {}, goes(S); there = {t[0] for t in on}
    for at, control, n, pages in on:
        if "nothing says" in at: bad.append(at); continue
        if lifter(control, "crane") or at in WHEELED: continue
        m, k, first = heaviest(S[n], pages); got[at] = max(m, got.get(at, 0)); most = kit.ON_HOIST if lifter(control, "hoist") else kit.BY_HAND
        if m > most: bad.append(f"{at}: {'one of '*(k > 1)}what {n} {pages[0]} to {pages[-1]} built ({first} and what is on it) weighs {m:.0f} kg, and its control, \"{control}\", names nothing that lifts it")
    moves = {**{f"{n}.{g.id}": g.control for n, s in S.items() for g in s.pages if g.kind in ("carry", "move")}, **{o[0]: o[1] for o in ORDER if o[0] not in S}}
    bad += [f"{at} moves something and nobody weighed it: put it in STAYS or LEAVES" for at, c in moves.items() if not lifter(c) and c != PEND and at not in there | STAYS | WHEELED]
    bad += [f"{at} is in STAYS, WHEELED or LEAVES and isn't there or moves nothing" for at in {*STAYS, *WHEELED, *LEAVES.values()}-{*moves, *there}]
    print(f"\nFinished things that go on somewhere else: {len(on)}, {sum('crane' in t[1] for t in on)} by crane; the others: "+", ".join(f"{a} {m:.0f} kg{' by hoist'*('hoist' in c)}" for a, m, c in sorted({(a, got[a], c) for a, c, *_ in on if a in got}, key=lambda t: -t[1])))
    return bad
STANDS = "socket stand"
TURNED = re.compile(r"\b((turn|tip|toppl|roll|heav|swing|swung|tilt|lay|laid|stand|stood|set|spin|rotat)\w*( [\w'-]+){0,5}? ((on|onto|on to) (its|the|their) (back|side|face|head|edge|end|front|other \w+)|face (up|down)|end for end|the other way (up|round))|(turn|tip|toppl|roll|heav)\w*( [\w'-]+){0,5}? over|flip(s|ped|ping)?|upside down|the other (way|side) up|roll(s|ed|ing)?( (it|them|both|the( \w+){1,2}))?(?=[.,;|]|$))", re.I)      # rolls on wheels, a track or a stand: ROLLS
ROLLS = re.compile(r"\broll\w*(?=[^.;]*\b(wheels?|track|stand|one hand)\b)", re.I)
DOWN = re.compile(r"\b(lay|laid|lower|drop|set down)\b", re.I)
WAYS = [tuple(c/math.sqrt(sum(d*d for d in v)) for c in v) for v in itertools.product((-1, 0, 1), repeat=3) if any(v)]
def turnovers(S, order=None):
    """Nobody turns over more than 60 kg with bare hands. Follows every separate thing put together off the chest: what a page's pieces touch, among what that page waits for. A page may name which way of the drawing lies up (`up`). One that doesn't leaves the thing in any of the WAYS that suit all its pages so far: no piece of 15 kg or more comes up from below, and most of what is laid on or lowered, from 5 kg, ends its way downward. What is finished elsewhere and joins here comes the way its `mount` says.
    Refused, unless the control names the crane, the hoist or the socket stand's hand wheel: a page that names another way than the thing can have lain in; one whose pieces leave no way at all, or come from two opposite sides, 15 kg and more, while no page names the way it lies; one that names no way and whose words say it is turned over; and more than 60 kg from below in a way the page names."""
    bad, things, behind, memo, n = [], [], {}, {}, 0; unit = lambda v: tuple(c/(math.sqrt(sum(d*d for d in v)) or 1) for c in v)
    touch = lambda a, b: any(all(x[0][k]-.004 < y[1][k] and y[0][k]-.004 < x[1][k] for k in range(3)) for x in a["box"] for y in b["box"])
    def kg(p):
        k = kit.short(p.pn); box = math.prod(p.size)*kit.density(p); memo[k] = memo.get(k) or (kit.kg(p, 20000) if box > 5 else box*.6); return memo[k]
    def join(new, all_):
        """`new` and what it touches in all_ become one thing, which lies as its heaviest part does."""
        near = [t for t in all_ if touch(new, t)]; top = max(near+[new], key=lambda t: (t["old"], t["kg"])); return [t for t in all_ if not any(t is x for x in near)]+[{"kg": sum(t["kg"] for t in near+[new]), "box": sum((t["box"] for t in near), [])+new["box"], "on": new["on"].union(*(t["on"] for t in near)), "up": top["up"], "old": top["old"], "sides": top["sides"]}]
    for o in order or ORDER:
        if o[0] not in S: continue
        s = S[o[0]]; ids = [g.id for g in s.pages]; a, b = o[1].split("..")
        for i in range(ids.index(a), ids.index(b)+1):
            g = s.pages[i]; me = f"{o[0]}.{g.id}"
            if me in behind: continue
            waits = {f"{o[0]}.{w}" for w in s.waits(i) if (me, w) not in FREES} | {w for w in CROSS.get(me, []) if "." in w}; behind[me] = waits.union(*(behind.get(w, set()) for w in waits))
            if g.where not in MADE: continue
            on = [(p, q) for p in s.on(g) for q in p.placed]; ways = [(kg(p), unit(tuple(p.way[0][k]*q.flip[k] for k in range(3)))) for p, q in on if len(p.way) > 1 and any(p.way[0])]
            ways += [(max(t["kg"] for t in things if any(x.startswith(m+".") for x in t["on"])), unit(S[m].mount[0])) for m, at in LEAVES.items() if at == me and m in S and S[m].mount]
            last = [(kg(p), unit(tuple(p.way[-2][k]*q.flip[k] for k in range(3)))) for p, q in on if len(p.way) > 1 and any(p.way[-2])]; down = [max(last, key=lambda t: sum(m for m, d in last if kit._dot(d, t[1]) > .9))[1]] if last and DOWN.search(g.control) and max(last)[0] >= 5 else []; fits = lambda u: all(kit._dot(d, u) > -.7 for m, d in ways if m >= 15) and all(kit._dot(d, u) > .7 for d in down)
            own = [unit(g.up)] if g.up else [u for u in WAYS if fits(u)] or WAYS; says = not g.up and TURNED.search(ROLLS.sub("", f"{g.title} | {g.control} | {g.see}")); parts = []; heavy = [d for m, d in ways if m >= 15]
            for p, q in on: parts = join({"kg": kg(p), "box": [(q.lo, q.hi)], "on": {me}, "up": own, "old": False, "sides": None if g.up else heavy}, parts)      # a right and a left one stay two things
            mine = [t for t in things if t["on"] & behind[me] and (any(touch(x, t) for x in parts) or (g.up or not on) and t["on"] & waits)]; why = []; things = [t for t in things if not any(t is x for x in mine)]
            for t in mine:
                left = [u for u in t["up"] if any(kit._dot(u, v) > .93 for v in own)]
                both = not g.up and not says and any(kit._dot(d, e) < -.9 for d in heavy for e in t["sides"] or ())
                if t["kg"] > kit.BY_HAND and (says or both or not left): why.append((t["kg"], "says it is turned over" if says else "names another way up than before" if g.up else "takes heavy pieces from two opposite sides, and no page names the way it lies"))
                t.update(up=own if g.up or says else left or t["up"], old=True, on=t["on"] | {me}, sides=None if g.up else None if t["sides"] is None else heavy if says else t["sides"]+heavy)      # lifted and set down on what comes from below, it lies as before
            low = max([m for m, d in ways if g.up and kit._dot(d, own[0]) < -.7], default=0); lifted = lifter(g.control); n += bool(why)
            if why and not (lifted or g.where == STANDS and lifter(g.control, "hand wheel")): bad.append(f"{me}: the work, {max(why)[0]:.0f} kg, {max(why)[1]}, and its control, \"{g.control}\", names nothing that turns it")
            if low > kit.BY_HAND and not lifted: bad.append(f"{me}: a piece of {low:.0f} kg comes up from below, and its control, \"{g.control}\", names nothing that lifts it")
            for t in parts: mine = join(t, mine)
            things += [{**t, "old": False} for t in mine]
    print(f"\nTurned over, more than {kit.BY_HAND} kg: {n} pages, {len(bad)} without a machine")
    return bad
def weigh(S):
    """Nothing over 25 kg is carried in one hand, nothing over 60 kg is lifted by hand, nothing over 125 kg or too big stands on the trolley, nothing over 400 kg hangs on the hoist."""
    bad, seen = [], set()
    for n, s in S.items():
        for p in s.pieces:
            k = kit.short(p.pn); box = math.prod(p.size)*kit.density(p)
            if k in seen or box < kit.ONE_HAND: continue
            seen.add(k); m = kit.kg(p) if box >= kit.BY_HAND else kit.kg(p, 20000)
            if m > kit.BY_HAND and p.carry in ("pocket", "hand", "two-hand"): bad.append(f"{k} {p.name} weighs {m:.0f} kg and is carried by hand")
            elif m > kit.ONE_HAND and p.carry in ("pocket", "hand"): bad.append(f"{k} {p.name} weighs {m:.0f} kg and takes both hands")
            elif p.carry == "trolley" and (m > kit.ON_TROLLEY or not kit.on_trolley(p.size)): bad.append(f"{k} {p.name}, {m:.0f} kg, {' × '.join(f'{v:.2f}' for v in p.size)}, is too much for the trolley")
            elif p.carry == "hoist" and m > kit.ON_HOIST: bad.append(f"{k} {p.name} weighs {m:.0f} kg, too much for the hoist")
            elif p.carry in ("trolley", "hoist") and m < kit.BY_HAND-8 and p.carry not in p.holds: bad.append(f"{k} {p.name} weighs only {m:.0f} kg and needs no {p.carry}")
    return bad
def in_order(S):
    """The default order as rows, with what is wrong with it: a page before one it waits for, a page left out or done too often, the lift in the wrong place, neighbours with the same control."""
    rows, kinds, bad, ends = [], [], [], []; done = collections.Counter(); up = True                       # the lift starts up and empty
    for o in ORDER:
        if o[0] not in S:
            bad += outside(S, done, o[0]); done[o[0]] = 1; rows.append(("The chest", "", o[0], o[1], o[2], 0, o[3])); kinds.append("move"); ends.append("bolt" in o[0].lower()); up = LIFT.get(o[0], up); continue
        s = S[o[0]]; ids = [g.id for g in s.pages]; a, b = o[1].split(".."); n = o[2] if len(o) > 2 else None
        for i in range(ids.index(a), ids.index(b)+1):
            g = s.pages[i]; all_ = times(o[0], s, g); u = n or all_; done[o[0], g.id] += u; on = s.on(g)
            bad += [f"{o[0]}: page {g.id} comes before {w}" for w in s.waits(i) if done[o[0], w] < min(done[o[0], g.id], times(o[0], s, s.pages[ids.index(w)]))]
            some = lambda p, d=done[o[0], g.id], u=u: math.ceil(d*p.share-1e-9)-math.ceil((d-u)*p.share-1e-9)      # one cable to two panels comes with the first of them
            bad += outside(S, done, f"{o[0]}.{g.id}", min(done[o[0], g.id], all_)/all_)
            if g.where in ("lift up", "lift down") and (g.where == "lift up") != bool(up): bad.append(f"{o[0]}: page {g.id} needs the {g.where}")
            if o[0] == "base" and g.id == "down": up = False
            rows.append((s.title, g.id, g.title, g.control, g.where, sum(some(p)*len(p.placed) for p in on), round(u*(6+g.extra)+sum(some(p)*kit.seconds(p) for p in on)))); kinds.append(g.kind); ends.append(bolting(g, on))
    bad += [f"{n}: page {g.id} is in the order {done[n, g.id]} times, not {times(n, s, g)}" for n, s in S.items() for g in s.pages if done[n, g.id] != times(n, s, g)]
    bad += [f"neighbouring pages with the same control ({a[3]}): {a[0]} {a[1]} and {b[0]} {b[1]}" for a, b in zip(rows, rows[1:]) if a[3].split(",")[0] == b[3].split(",")[0]]
    runs, now = [], [0, None]                                  # small work: anything at the bench, a stand or the track, until a carry, a test, a lift or a first movement
    for r, k in zip(rows, kinds):
        if k != "build" or "crane" in r[3] or "hoist" in r[3] or r[0] == "The chest" or r[4].startswith("lift"): runs.append((now[0], now[1], f"{r[0]} {r[1] or r[2]}")); now = [0, None]; continue
        now = [now[0]+r[6], now[1] or f"{r[0]} {r[1]}"]
    print("\nLongest small work without a carry, test, lift or first movement: "+"; ".join(f"{t/60:.0f} min from {a} to {b}" for t, a, b in sorted(runs, key=lambda x: -x[0])[:8]))
    place, now = [], [0, None]                                 # and the longest time at one place
    for r in rows:
        w = "bench" if r[4] in ("bench", "socket stand", "stand") else "lift and track"
        if w != now[1]: place.append(tuple(now)); now = [0, w, r[0]]
        now[0] += r[6]
    print("Longest at one place: "+"; ".join(f"{p[0]/60:.0f} min at the {p[1]} from {p[2]}" for p in sorted(place, key=lambda x: -x[0])[:8]))
    pairs = [(a, b) for a, b, x, y in zip(rows, rows[1:], ends, ends[1:]) if x and y]
    print(f"Bolting: {sum(ends)} of {len(rows)} pages end in it; {len(pairs)} neighbouring pairs: "+"; ".join(f"{a[0]} {a[1]} ({a[3]}) / {b[1]} ({b[3]})" for a, b in pairs))
    return rows, bad, kinds
def fit(S):
    parts = [(n, q) for n, s in S.items() for p in s.pieces if not (n == "screens" and p.page.startswith("m-")) for q in p.placed]+[(n, q) for n, s in S.items() if s.second == "mirror" for q in kit.across(s)]; hit = {}      # the main screen is drawn on its bench
    parts.sort(key=lambda t: t[1].lo[0]); live = []
    for n, q in parts:
        live = [t for t in live if t[1].hi[0] > q.lo[0]+kit.TOL]
        for m, b in live:
            if m == n: continue
            k = tuple(sorted((q.key, b.key)))
            if k in hit or any({kit.short(x) for x in k} == set(j) for j in JOINS): continue
            v = kit.meet(q, b)
            if v: hit[k] = (v, m, b.piece.name, n, q.piece.name)
        live.append((n, q))
    return hit
# What a finished unit rests on before its last bolts: (sub-assembly, pages not done yet, which way it bears, its neighbours, how far a stop may be off).
RESTS = [("top", ("m2",), (0, 0, -1), ("skeleton",), .004), ("front", ("m2",), (0, 0, -1), ("skeleton",), .024), ("backs", (), (0, 0, -1), ("skeleton", "base"), .010), ("intake", (), (0, -1, 0), ("front",), .012)]
CRANED = [("neck", "carry", "land", (0, 0, -1), ("skeleton",)), ("sockets", "side", "bolt", (-1, 0, 0), ("skeleton",))]      # their weight hangs out past their seat, so the crane holds them from the first page to the last one named; the seat only stops them
WITH = {"sockets": ("turn", "hubmotor")}      # what is already built into it, and hangs on the crane too
REACH = [("CH-906-D", "CH-198-E", 2, .010), ("CH-879-E", "CH-906-B", 1, -.002), ("CH-897", "CH-919-J", 0, -.002)]      # plugs: how far one must reach into the other along an axis; -.002: they meet end to end
def centre(ps):
    """Mass centre of these pieces, from 300 points in each."""
    r = random.Random(1); M, c = 0, [0, 0, 0]
    for q in ps:
        made = q.piece.made+q.piece.mat; w = math.prod(h-l for l, h in zip(q.lo, q.hi))*(2.7 if "alumin" in made else 1.2 if re.search("rubber|nylon|plastic|leather", made) else 7.85)
        for x in ([r.uniform(l, h) for l, h in zip(q.lo, q.hi)] for _ in range(300)):
            if q.depth(x) > 0: M += w; c = [a+w*b for a, b in zip(c, x)]
    return [a/M for a in c]
def bears(mine, there, o):
    """Where these pieces press on their neighbours when they move by o: points spread over each contact."""
    out = []
    for q in mine:
        for b in there:
            if not kit.meet(q, b, o): continue
            lo, hi = [max(q.lo[i]+o[i], b.lo[i]) for i in range(3)], [min(q.hi[i]+o[i], b.hi[i]) for i in range(3)]; n = [math.ceil((h-l)/.002) if v else min(12, max(3, math.ceil((h-l)/.02))) for l, h, v in zip(lo, hi, o)]
            out += [x for t in itertools.product(*map(range, n)) for x in [[l+(h-l)*(k+.5)/m for l, h, k, m in zip(lo, hi, t, n)]] if q.depth(x, o) > 0 and b.depth(x) > 0]
    return out
def topples(mine, there, way, far):
    """Which way a unit falls off what it rests on. Its rests must lie on both sides of its centre; if they are all on one side it hangs like a coat on a hook, and then needs a stop at its foot and a grip at the hook."""
    k = next(i for i in range(3) if way[i]); c = centre(mine); on = bears(mine, there, [.004*v for v in way]); push = lambda i, s: bears(mine, there, [s*far if j == i else 0 for j in range(3)]); bad = []
    if not on: return ["rests on nothing"]
    for i in range(3):
        if i == k: continue
        lo, hi = min(x[i] for x in on), max(x[i] for x in on)
        if lo < c[i]-.02 and hi > c[i]+.02: continue
        s = 1 if c[i] > (lo+hi)/2 else -1; seat = min(x[k]*-way[k] for x in on)
        foot = k == 2 and any(x[2] < seat-.5 for x in push(i, -s)); grip = k == 2 and any(x[2] > seat-.2 for x in push(i, s))
        if not (foot and grip): bad.append(f"rests at {'XYZ'[i]} {lo:.2f} to {hi:.2f} only, its centre is at {c[i]:.2f}"+("" if k != 2 else ", and nothing stops its foot" if not foot else ", and nothing grips at the hook"))
    return bad
def supports(S):
    """A finished unit has to stand without its last bolts and not topple, or hang on the crane until they are in; and its plugs have to meet."""
    bad = []; got = lambda on: [q for m in on for p in S[m].pieces for q in p.placed]
    for n, leave, way, on, far in RESTS:
        ps = [q for p in S[n].pieces if p.page not in leave for q in p.placed]
        for side, mine in ([("right ", [q for q in ps if q.lo[0]+q.hi[0] > 0]), ("left ", [q for q in ps if q.lo[0]+q.hi[0] < 0])] if n == "backs" else [("", ps)]): bad += [f"{side}{n} {b}" for b in topples(mine, got(on), way, far)]      # the back plates are two separate things
    for n, a, z, way, on in CRANED:
        ids = [g.id for g in S[n].pages]; stay = S[n].pages[ids.index(a):ids.index(z)+1]
        if not bears([q for p in S[n].pieces if p.page not in ids[ids.index(a):] for q in p.placed]+got(WITH.get(n, ())), got(on), [.004*v for v in way]): bad.append(f"nothing stops {n} on its way {way}")
        if not lifter(stay[0].control, "crane") or any("crane" in g.control for g in stay[1:]) or "crane" not in stay[-1].see: bad.append(f"{n}: the crane has to hold it from {a} to {z}, and page {z} has to say when it lets go")
        if any(o[0] == n and a in ids[ids.index((x := o[1].split(".."))[0]):ids.index(x[1])+1] and ids.index(x[1]) < ids.index(z) for o in ORDER): bad.append(f"{n}: something else comes between {a} and {z}")
    find = lambda k: [q for s in S.values() for p in s.pieces if kit.short(p.pn) == k for q in p.placed]
    for a, b, i, deep in REACH:
        for q in find(a):
            if not any(min(q.hi[i], c.hi[i])-max(q.lo[i], c.lo[i]) >= deep and all(min(q.hi[j], c.hi[j])-max(q.lo[j], c.lo[j]) > 0 for j in range(3) if j != i) for c in find(b)): bad.append(f"{q.key} doesn't reach {b}")
    return bad
STAND_TURNS = [("land", "bands"), ("bandpins", "railbuild")]       # beam, bands and front rail use the skeleton's two floor stands one after the other
def trestles(S):
    """The floor stands' turns. The neck at the bench: on every page its centre is between the two trestles, and nothing that goes on meets them. The foot and its straps come up from below, past everything."""
    k = S["skeleton"]; ids = [g.id for g in k.pages]; before = lambda p: {p}.union(*[before(w) for w in k.waits(ids.index(p))])
    late = [f"skeleton.{new} can start while the two floor stands still carry what {off} takes away" for off, new in STAND_TURNS if off not in before(new)]
    N = importlib.import_module("neck"); s = S["neck"]; bad, on, step = [f"neck.{g.id}: the crane has to lift the nest or the foot" for g in s.pages if g.id in ("plates", "footup") and not lifter(g.control, "crane")], [], [g.id for g in s.pages]; wall = lambda bs, n: [kit._Wall(b, n) for b in bs]
    for g in s.pages[:step.index("carry")]:
        early = step.index(g.id) < step.index("plates"); top = wall(N.trestles(14.875 if early else 14.85), "a trestle")+wall(N.shoes(14.875) if early else [], "a shoe"); new = [q for p in s.pieces if p.page == g.id for q in p.placed if g.id != "foot"]
        if g.id == "footup": new += [q for p in s.pieces if p.page == "foot" for q in p.placed]
        for q in new:
            way = [(0, 0, -.12)] if q.piece.page == "foot" else [tuple(o[i]*q.flip[i] for i in range(3)) for o in q.piece.way]      # the foot rises this far behind the trestles
            if q.piece.pn != "CH-363" and any(kit.meet(q, b, o, 250) for o in [*kit._steps([*way, (0, 0, 0)]), (0, 0, 0)] for b in top): bad.append(f"neck.{g.id}: {q.key} {q.piece.name} meets a trestle or a shoe")      # the bottom plate is laid on them while the crane has the nest
            if q.piece.page == "foot" and any(kit.meet(q, b, o, 250) for o in kit._steps([(0, 0, -.12), (0, 0, 0)]) for b in on): bad.append(f"neck.{g.id}: {q.key} {q.piece.name} doesn't come up from below")
        on += new
        if g.id != "foot": bad += [f"neck on its trestles, page {g.id}: {b}" for b in topples(on, top, (0, 0, -1), .004)]
        if g.id == "footup": bad += [f"neck: a strap meets {q.key} {q.piece.name}" for q in on if any(kit.meet(w, q, (0, 0, 0), 400) for w in wall(N.STRAPS, "a strap"))]
    return bad+late
SLING = (1.77, (.85, -.66), 13.26, 15.50, 1.80)      # the side covers' crane sling: two straps hooked under the rolled top edge at |X|, at these Y, up from the edge to a bar 2.0 m long above everything; it comes in from this far outside
def sling(S):
    """What hangs close to other parts passes them with its straps, from outside to home, and the straps with 20 mm of air (they are drawn that much thicker). The side covers, under the shoulder: straps and bar only. A front tie on the floor hoist, which stands in front with its hook 2.70 up, from 0.6 m in front: one strap choked round the turnbuckle, held by the upper bar's shoulders, up in front of the rail to the hook."""
    hit = {}; wall = lambda shape, name: kit._Wall(shape, name); placed = lambda n, u: [(n, q) for q in [q for p in u.pieces for q in p.placed]+(kit.across(u) if u.second == "mirror" else [])]
    def tried(what, gear, there, far, n):
        for g in gear:
            for m, q in there:
                for i in range(n+1):
                    o = tuple(v*i/n for v in far)
                    if kit.meet(g, q, o, 200): hit[what, g.key, q.key] = f"{what}, {g.key}, meets {m} {q.key} {q.piece.name} {math.hypot(*o):.2f} m from home"; break
    x, ys, z, top, far = SLING; mid = sum(ys)/2; U, T = importlib.import_module("skeleton").U, importlib.import_module("skeleton").T; on = [t for n, u in S.items() if n not in ("belly", "screens") for t in placed(n, u)]
    bare = [(n, q) for n, q in on if n not in ("front", "intake", "hatch", "top") and q.piece.page not in ("tiebuild", "ties")]
    for s in (1, -1):
        side = lambda ps: [(n, q) for n, q in ps if s*(q.lo[0]+q.hi[0]) >= 0]
        tried("the side cover's sling", [wall(kit.box(*sorted((s*(x-.045), s*(x+.045))), y-.07, y+.07, z, top), f"strap at Y{y}") for y in ys]+[wall(kit.box(*sorted((s*(x-.05), s*(x+.05))), mid-1.02, mid+1.02, top, top+.12), "bar")], [t for t in side(on) if t[1].hi[2] >= z], (s*far, 0, 0), 36)
        a, u, h = [(s*v[0], *v[1:]) for v in (T(1.335), U, T(1.36))]
        tried("a front tie on the hoist", [wall(kit.rod(a, u, .05, .061), "loop"), wall(kit.bar((h[0], 1.128, 13.93), (h[0], 1.17, 15.08), .09, .046, (0, 1, 0)), "strap"), wall(kit.box(h[0]-.05, h[0]+.05, 1.12, 1.24, 15.06, 15.20), "hook"), wall(kit.box(h[0]-.07, h[0]+.07, 1.10, 2.12, 15.20, 15.38), "hoist's arm")]+[q for p in S["skeleton"].pieces if p.page == "tiebuild" for q in p.placed if s*q.lo[0] > 0], bare, (0, .6, 0), 30)
    return list(hit.values())
# Which cable each clip holds, by the clip's number; the combs hold a flat row where they stand on the flange.
CLIPS = [(r"CH-195(@\d)?", "CH-193"), (r"CH-195@coil", "CH-191"), (r"CH-195@f\d", "CH-193-F"), (r"CH-195@p\d", "CH-906-E"), (r"CH-195@lp\d", "CH-906-E@l"), (r"CH-906-J(@1)?", "CH-906-H")]
COMBS = {1: ("CH-190", "CH-191", "CH-192", "CH-193"), -1: ("CH-191", "CH-192", "CH-193")}      # front combs, rear combs
LOOSE = {"CH-193-F": (.062, 2.778), "CH-193": (.092, 6.684), "CH-906-E": (.142, 2.208), "CH-906-E@l": (.142, 2.208), "CH-906-H": (.088, 1.920)}      # how far off anything solid a bend of these may hang, and the length each is cut to: a cable led another way ends short of its plug, or slack
def clips(S):
    """Every clip has its own cable in its jaws, no bend of a clipped cable hangs in the air, and each run is as long as its cable. Drawn as straight runs from bend to bend."""
    every = [q for s in S.values() for p in s.pieces for q in p.placed]; bad = []; runs = collections.defaultdict(list); put = lambda q, x: [x[i]*q.flip[i]+q.off[i] for i in range(3)]
    for q in every:
        if q.piece.name.endswith(" length"):
            rods = [a.rod for a in q.piece.add if hasattr(a, "rod")]; runs[q.key].append((q, [put(q, r[0]) for r in rods]+[put(q, [a+rods[-1][2]*b for a, b in zip(*rods[-1][:2])])]))
    def off(x, a, b): d = [q-p for p, q in zip(a, b)]; t = max(0, min(1, sum((x[i]-a[i])*d[i] for i in range(3))/(sum(v*v for v in d) or 1))); return math.dist(x, [p+t*v for p, v in zip(a, d)])
    for q in every:
        want = next((c for r, c in CLIPS if re.fullmatch(r, q.key)), None)
        if want:
            o, d, n, _ = next(a.rod for a in q.piece.add if hasattr(a, "rod")); m = n/2 if "906" in q.key else .035; x = put(q, [a+m*b for a, b in zip(o, d)])      # a web clip is a ring
            if not any(off(x, a, b) < .002 for _, pts in runs[want] for a, b in zip(pts, pts[1:])): bad.append(f"{want} isn't in its clip {q.key} at {[round(v, 2) for v in x]}")
        elif kit.short(q.key) == "CH-195": bad.append(f"{q.key} holds no cable")
        if q.key == "CH-196":
            y = (q.lo[1]+q.hi[1])/2
            for k in COMBS[1 if y > 0 else -1]:
                if not any((a[1]-y)*(b[1]-y) < 0 and q.lo[0] < (x := a[0]+(b[0]-a[0])*(t := (y-a[1])/(b[1]-a[1]))) < q.hi[0] and a[2]+t*(b[2]-a[2]) < q.hi[2] for _, pts in runs[k] for a, b in zip(pts, pts[1:])): bad.append(f"{k} isn't under its comb at {[round(v, 2) for v in q.lo]}")
    solid = [q for q in every if not q.piece.name.endswith(" length") and kit.short(q.key) != "CH-195" and not q.key.startswith("CH-199")]
    for k, (far, cut) in LOOSE.items():
        for q, pts in runs[k]:
            long = sum(map(math.dist, pts, pts[1:]))
            if abs(long-cut) > .01: bad.append(f"{k}: its run is {long:.3f} m, but it is cut to {cut:.3f} m")
            bad += [f"{k}: its bend at {[round(v, 2) for v in x]} hangs in the air" for x in pts if not any(b.depth(x) > -far for b in solid if all(b.lo[i]-far < x[i] < b.hi[i]+far for i in range(3)))]
    return bad
def pins(S):
    """The backpack's plug goes into both power sockets, by the table in README.md: air all round each pin and the key and before their tips, and metal just past each hole, so none is too wide, too deep or in the wrong place."""
    rows = {r.split("|")[1].split(",")[0].strip(): [[float(v) for v in re.findall(r"\d+(?:\.\d+)?", c)] for c in r.split("|")[1:4]] for r in open(os.path.join(HERE, "README.md"), encoding="utf-8").read().split("## The backpack's power plugs")[1].splitlines() if r.startswith("| ") and "---" not in r}
    (_, (d, r, out), (hole, r2, deep)), (_, angles, _), ((up,), (w, h, kout), (sw, sh, sdeep)) = rows["Five contacts"], rows["Angles"], rows["Key"]; bad = []; face = -1.120
    if len(angles) != 5 or r != r2: bad.append("the plug's table doesn't add up")
    discs = lambda k, c: [(math.cos(math.radians(a))*r+c/2*math.cos(t*.7854), math.sin(math.radians(a))*r+c/2*math.sin(t*.7854)) for a in [k] for t in range(8)]; slab = lambda a, b: [(x*a/2, up+z*b/2) for x in (-1, 0, 1) for z in (-1, 0, 1) if x or z]
    tries = [(f"pin at {a:.0f}°", discs(a, d), discs(a, hole+1), (r*math.cos(math.radians(a)), r*math.sin(math.radians(a))), out, deep) for a in angles]+[("key", slab(w, h), [p for p in slab(sw+1, sh+1)], (0, up), kout, sdeep)]
    for q in (q for p in S["dock"].pieces if p.pn == "CH-198" for q in p.placed):
        mid = .35 if q.lo[0] > 0 else -.35; at = lambda p, y: q.depth((mid+p[0]/1000, face+y/1000, 12.82+p[1]/1000))
        for name, inside, wall, c, o, dp in tries:
            if any(at(p, y) > 0 for p in [*inside, c] for y in (.5, o/2, o)) or any(at(p, y) < 0 for p in wall for y in (.5, dp-.5)) or at(c, dp-.3) > 0 or at(c, dp+.3) < 0: bad.append(f"the backpack plug's {name} doesn't fit the {'right' if mid > 0 else 'left'} CH-198")
    return bad
THIN = {"H-06025@block", "H-06025@upper", "H-06025@bar", "H-06025@panbar", "H-10035@leg"}      # seat screws that thread into a tube's wall or right through a bar: looked at one by one, the tip hangs free
def tips(S):
    """Every screw needs material round its tip, in whatever sub-assembly that is."""
    every = sorted([q for s in S.values() for p in s.pieces if p.pn[:2] not in ("H-", "C-", "L-", "W-") for q in p.placed], key=lambda q: q.lo[0]); bad = []
    for n, s in S.items():
        for p in s.pieces:
            rods = sorted((a.rod for a in p.add if hasattr(a, "rod")), key=lambda t: t[3])
            if p.pn[:2] not in ("H-", "C-", "L-") or not rods or p.pn in THIN: continue
            o, d, m, rad = rods[0]; ends = [tuple(o[i]+t*d[i] for i in range(3)) for t in (0, m)]; head = [sum(c)/2 for c in zip(rods[-1][0], [rods[-1][0][i]+rods[-1][2]*rods[-1][1][i] for i in range(3)])]
            tip, back = sorted(ends, key=lambda e: -math.dist(e, head)); u = [(b-a)/m for a, b in zip(tip, back)]; e, f = kit._basis(u)[1:]
            for q in p.placed:
                hold = 0
                for t in (.002, .006, .012, .35*m, .5*m):              # a thread in a thin wall sits further back than the tip
                    ring = [[(tip[i]+t*u[i]+(rad+.0014)*(math.cos(k*.7854)*e[i]+math.sin(k*.7854)*f[i]))*q.flip[i]+q.off[i] for i in range(3)] for k in range(8)]
                    hold = max(hold, sum(any(b.depth(x) > 0 for b in every if all(b.lo[i] <= x[i] <= b.hi[i] for i in range(3))) for x in ring))
                if hold < 5: bad.append(f"{n}: {p.pn} has nothing round its tip at {[round(v, 3) for v in q.lo]}")
    return bad
def alone(n):
    """One sub-assembly's own check: its pieces against each other, their ways in, its room and its moving parts."""
    return [f"{n}: {b}" for b in kit.check(importlib.import_module(n).SUB, quiet=True)]
SEAT_UP = 1.10                                                  # the trolley's deck is 0.86 up: you tip one end of a part, half its weight, up to a seat this high and push the rest after it; higher, and the crane or the hoist brings it
def held(S, n, s, p, page):
    """One of the crane's parts on its magnets: steel under each face, the load's middle, and magnets, rods and beam clear of what is built, from above to home."""
    look, pts = kit.magnets_of(p.pn); face, tall, share, near = kit.MAGNET; q = p.placed[0]; m = kit.kg(p); pn, bad = kit.short(p.pn), []; k = max(range(3), key=lambda i: abs(look[i])); u, v = [i for i in range(3) if i != k]
    if p.carry != "crane": bad.append(f"{pn} comes by {p.carry}, its magnets are the crane's")
    to = lambda q, t: tuple(a*f+o for a, f, o in zip(t, q.flip, q.off)); at = [to(q, t) for t in pts]; G = [g for g in (tuple(q.lo[i]+(q.hi[i]-q.lo[i])*(c[i]+.5)/40 for i in range(3)) for c in ((a, b, c) for a in range(40) for b in range(40) for c in range(40))) if q.depth(g) > 0]; c = [sum(g[i] for g in G)/len(G) for i in range(3)]; c[:2] = kit.MIDDLE.get(pn, c[:2])
    off = math.dist(*[[w[u], w[v]] for w in ([sum(a[i] for a in at)/len(at) for i in range(3)], c)]); least = 1
    if off > near+.0005: bad.append(f"{pn}: its magnets stand {off*1000:.0f} mm off the middle of its weight")
    for n_, a in enumerate(at):
        steel = lambda x, y, z: q.depth([a[i]+look[i]*z+(x if i == u else y if i == v else 0) for i in range(3)]) > 0; spots = [(face*((i+.5)/16-.5), face*((j+.5)/16-.5)) for i in range(16) for j in range(16)]; rise = next((r/1000 for r in range(int(kit.SLACK*1000)+1) if not any(steel(x, y, r/1000+.001) for x, y in spots)), 0)
        if rise: a = at[n_] = tuple(v+rise*w for v, w in zip(a, look)); pts = [tuple((v-o)*f for v, f, o in zip(b, q.flip, q.off)) for b in at]      # the finished face lies this much lower than this shape
        least = min(least, sum(steel(x, y, -.002) for x, y in spots)/len(spots))
        if any(steel(x, y, z) for x, y in spots for z in (.004, .02, .05, .085)): bad.append(f"{pn}: something of its own stands in a magnet's place")
    if least < share: bad.append(f"{pn}: only {100*least:.0f} % of a magnet's face on steel")
    built = s.pieces[:s.pieces.index(p)]; order = [g.id for g in s.pages]; there = [r for t in s.pieces if order.index(t.page) < order.index(p.page) or t.page == p.page and t in built for r in t.placed]
    if n == "skeleton": there = [r for t in (t for j in ("base", "mounts") for t in S[j].pieces) for r in t.placed]+there
    if p.page in STANDS_: there = [r for t in built if t.page == p.page for r in t.placed]
    hit = set()
    for q in p.placed:
        there_ = there+p.placed[:p.placed.index(q)]; g = kit.gear([to(q, t) for t in pts], tuple(a*f for a, f in zip(look, q.flip)))
        for a, b in zip(p.way, [*p.way[1:], (0, 0, 0)]):
            for i in range(9):
                o = [a_+(b_-a_)*i/8 for a_, b_ in zip(a, b)]; o = tuple(x*f for x, f in zip(o, q.flip))
                for t in g: hit |= {f"{pn}, on its way in {math.hypot(*o):.2f} from home, its {t.key} meets {r.key} {r.piece.name}" for r in there_ if kit.meet(t, r, o, 200)}
    bad += sorted(hit)[:3]
    return bad, [pn, p.name, n, p.page, "magnets on", "magnets off", "crane", "magnet", len(pts), f"{face:.2f} x {face:.2f}", "; ".join("%.3f %.3f %.3f" % t for t in at), f"{m/len(at):.0f}", f"no thread; {100*least:.0f} % of a face on steel as drawn", round(m), "", ""]
def flown(S, n, page, name, many, by, how, made, host, at, words):
    """A finished unit on its magnets or straps: the load's middle between them, steel under each face, and nothing in the gear's way at home and 0.3 m above it."""
    s = S[n]; order = [g.id for g in s.pages]; mine = lambda q: many == 1 or q.lo[0]+q.hi[0] > 0; unit = [q for p in s.pieces if p.page in made for q in p.placed if mine(q)]; bad = []; M, c = 0, [0, 0, 0]
    for q in unit:
        G = [[q.lo[i]+(q.hi[i]-q.lo[i])*(t[i]+.5)/22 for i in range(3)] for t in ((a, b, c_) for a in range(22) for b in range(22) for c_ in range(22))]; G = [g for g in G if q.depth(g) > 0] or [[(a+b)/2 for a, b in zip(q.lo, q.hi)]]; m = kit.kg(q.piece); M += m
        g = [sum(g[i] for g in G)/len(G) for i in range(3)]; g[:2] = kit.MIDDLE.get(kit.short(q.key), g[:2]); c = [a+m*b for a, b in zip(c, g)]
    c = [v/M for v in c]; gear, least, wall = [], 1, lambda b, t: kit._Wall(b, t); own = [q for q in unit if kit.short(q.key) in (host or ())]; steel = lambda p: any(q.depth(p) > 0 for q in own)
    if how == "magnet":
        off = math.dist([sum(a[i] for a in at)/len(at) for i in (0, 1)], c[:2]); spots = [(kit.MAGNET[0]*((i+.5)/16-.5), kit.MAGNET[0]*((j+.5)/16-.5)) for i in range(16) for j in range(16)]; up = []
        if off > kit.MAGNET[3]+.0005: bad.append(f"{name}: its magnets stand {off*1000:.0f} mm off the middle of its weight, X {c[0]:.3f} Y {c[1]:.3f}")
        for a in at: rise = next((r/1000 for r in range(int(kit.SLACK*1000)+1) if not any(steel((a[0]+x, a[1]+y, a[2]+r/1000+.001)) for x, y in spots)), 0); up.append((*a[:2], a[2]+rise)); least = min(least, sum(steel((a[0]+x, a[1]+y, a[2]+rise-.002)) for x, y in spots)/len(spots))
        if least < kit.MAGNET[2]: bad.append(f"{name}: only {100*least:.0f} % of a magnet's face on steel")
        gear = kit.gear(up, (0, 0, 1))
    elif name == "Shoulder beam":
        x, long = kit.BAR; top = max(q.hi[2] for q in unit)
        if abs(c[0]) > kit.MAGNET[3]: bad.append(f"{name}: its middle stands {1000*c[0]:.0f} mm beside the lifting bar's")
        for e in (1, -1): gear += [wall(kit.box(e*x-.025, e*x+.025, y, y+.006, 14.17, top+.02), "strap") for y in (-1.112, -.648)]+[wall(kit.box(e*x-.03, e*x+.03, c[1]-.03, c[1]+.03, top+.25, top+long), "chain")]
        gear.append(wall(kit.box(-x-.10, x+.10, c[1]-.06, c[1]+.06, top+long, top+long+.12), "lifting bar"))
    there = [q for t in s.pieces if order.index(t.page) < order.index(page) and t.page not in made for q in t.placed] if n == "skeleton" else []
    if n == "neck" and page == "land": there = [q for p in S["skeleton"].pieces if p.page not in ("tiebuild", "ties", "wind") for q in p.placed]
    if n == "skeleton": there += [q for j in ("base", "mounts") for t in S[j].pieces for q in t.placed]
    hit = {f"{name}, {up_:.1f} m above its place: its {g.key} meets {r.key} {r.piece.name}" for up_ in (0, .3) for g in gear for r in there+unit*(how == "magnet") if kit.meet(g, r, (0, 0, up_ if r not in unit else 0), 200)}
    bad += sorted(hit)[:4]; on = {"magnet": ("magnets on", "magnets off"), "bar": ("hung on the bar", "off the bar"), "strap": ("strap on", "strap off")}[how]
    return bad, ["", name, n, page, *on, by, how, len(at), f"{kit.MAGNET[0]:.2f} x {kit.MAGNET[0]:.2f}" if at else "", "; ".join("%.3f %.3f %.3f" % a for a in at), f"{M/len(at):.0f}" if at else "", words+(f"; {100*least:.0f} % of a face on steel as drawn" if at else ""), round(M), "", ""]
STANDS_ = ("beam", "bands", "railbuild")                        # the skeleton's pages built on the floor stands, with nothing of the lift near
def eyes(S):
    """kit.EYES and kit.MAGNETS against the pieces: metal round every thread, the hook over the middle of the weight, the load of an eye, what closes the thread later, and no trolley where the seat is too high for it. Writes eyes.csv and lift-actions.csv."""
    import csv; bad, rows, work = [], [], collections.defaultdict(lambda: [0]*5); first = [(n, S[n]) for n in ("base", "skeleton", "neck")]; every = [q for s in S.values() for p in s.pieces for q in p.placed]
    for n, s in first:
        lifted = {p.pn for p in s.pieces if kit.heavy(p.pn) in ("hoist", "crane") or p.carry in ("hoist", "crane")}
        for p in s.pieces:
            pn = kit.short(p.pn); base = kit.eyed(pn); page = next(g for g in s.pages if g.id == p.page); once = pn == kit.BY_HAND_ONCE
            up = min(q.lo[2] for q in p.placed)-{"lift up": 10.30, "lift down": 12.40}.get(page.where, 13.85) if n == "neck" or page.where.startswith("lift") else .80
            if p.carry == "trolley" and up > SEAT_UP: bad.append(f"{pn} {p.name} comes on the trolley, but sits {up:.2f} up, over {SEAT_UP}")
            if p.pn in lifted and base not in kit.EYES and base not in kit.NO_EYE and not kit.magnets_of(pn): bad.append(f"{pn} comes by {p.carry}, but has neither eye, magnet nor strap in kit")
            if base in kit.NO_EYE: work[n, p.page][0] += len(p.placed); work[n, p.page][3] += len(p.placed); rows.append([pn, p.name, n, p.page, "comes in it", "with the hook", p.carry, "", 0, "", "", "", kit.NO_EYE[base], round(kit.kg(p)), "", ""]); continue
            if kit.magnets_of(pn): w = work[n, p.page]; k = len(p.placed); w[0] += k; w[3] += k; wrong, row = held(S, n, s, p, page); bad += wrong; rows.append(row); continue
            if base not in kit.EYES: continue
            by, d, look, pts = kit.EYES[base]; w = work[n, p.page]; k = len(p.placed); w[0] += k; w[1] += 2*len(pts) if once else 0; w[2] += len(pts)*k*(base in kit.PLUGGED); w[3] += k; w[4] += 2*len(pts)*k; num, deep, straight, angled = kit.EYE[d]; q = p.placed[0]; m = kit.kg(p); top = max(a.hi[2] for a in p.add);
            if by != p.carry: bad.append(f"{pn} comes by {p.carry}, its eyes are for the {by}")
            G = [g for g in (tuple(q.lo[i]+(q.hi[i]-q.lo[i])*(k[i]+.5)/20 for i in range(3)) for k in ((a, b, c) for a in range(20) for b in range(20) for c in range(20))) if q.depth(g) > 0]; c = [sum(g[i] for g in G)/len(G) for i in range(3)]
            at = [tuple(v*w+o for v, w, o in zip((*t[:2], top if len(t) < 3 else t[2]), q.flip, q.off)) for t in pts]; flat = [i for i in range(3) if not look[i]]; off = max(abs(sum(t[i] for t in at)/len(at)-c[i]) for i in flat)
            half = math.dist(*[[t[i] for i in flat] for t in at])/2 if len(at) > 1 else 0; slant = math.degrees(math.asin(max(0, half-.012)/.34 if by == "hoist" else abs(kit.BAR[0]-half)/kit.BAR[1])); each = m/len(at)/math.cos(math.radians(slant))
            if off > .04: bad.append(f"{pn}: its eyes stand {off*1000:.0f} mm off the middle of its weight")
            if slant > 45 or each > (angled if slant > 1 else straight): bad.append(f"{pn}: {each:.0f} kg on an M{d} eye at {slant:.0f} degrees")
            thread = kit.threads(base) or [((*t[:2], top if len(t) < 3 else t[2]), look, d) for t in pts]; least = 9; open_ = 0; cover, naked = set(), set()
            for q in p.placed:
                for t, l, _ in thread:
                    a = (*t[:2], top if t[2] is None else t[2]); u = [i for i in range(3) if not l[i]]
                    for k in range(8):
                        for z in (.001, .007, deep-.006, deep, deep+.002):
                            b = [a[i]-l[i]*z for i in range(3)]; b[u[0]] += (d/2000+.004)*math.cos(k*math.pi/4); b[u[1]] += (d/2000+.004)*math.sin(k*math.pi/4); least = min(least, q.depth([b[i]*q.flip[i]+q.off[i] for i in range(3)]) if q.piece is p else 9)
                    over = next((r.key for z in (.0015, .012, .03, *[.012*k for k in range(4, 84)]) for b in [[(a[i]+l[i]*z)*q.flip[i]+q.off[i] for i in range(3)]] for r in every if r is not q and not r.key.startswith("L-12016") and all(r.lo[i] <= b[i] <= r.hi[i] for i in range(3)) and r.depth(b) > 0), None); cover |= {over}-{None}; open_ += not over; naked |= {l} if not over else set()
            if least <= 0: bad.append(f"{pn}: less than 4 mm of metal beside or under an eye's thread")
            if naked-set(kit.PLUGGED.get(base, ())) and base not in kit.BARE: bad.append(f"{pn}: {open_} of its threads look at open air in the finished chest, without a plug")
            if base in kit.PLUGGED and not open_: bad.append(f"{pn} has plugs, but all its threads lie under {sorted(cover)}")
            rows.append([pn, p.name, n, p.page, "by hand on the first, then fitted" if once else "comes fitted", "by hand on the first, then with the hook" if once else "with the hook", by, num, len(pts), f"M{d} x {deep*1000:.0f}", "; ".join("%.3f %.3f %.3f" % t for t in at), f"{each:.0f} of {angled if slant > 1 else straight}", ("closed by L-12016" if base in kit.PLUGGED else "under "+" ".join(sorted(cover)[:3])+(f"; {kit.BARE[base]}" if naked else "") if cover else kit.BARE.get(base, "")), round(m), "; ".join("%.3f %.3f %.3f" % t for t, l, _ in thread if l != look), "__001 by the upper set, __002, turned over, by the second" if base in kit.TURNED else ""])
    for u in kit.UNITS: work[u[0], u[1]][0] += u[3]; work[u[0], u[1]][3] += u[3]; wrong, row = flown(S, *u); bad += wrong; rows.append(row)
    with open(os.path.join(kit.HERE, "eyes.csv"), "w", newline="", encoding="utf-8") as f: w = csv.writer(f, lineterminator="\n"); w.writerow("part_no,name,list,page,eye_in,eye_out,lifted_by,eye_no,eyes,thread,where_x_y_z,kg_on_each_of_allowed,thread_afterwards_or_other_gear,kg,second_set_on_its_underside,which_piece_hangs_by_which".split(",")); w.writerows(rows)
    with open(os.path.join(kit.HERE, "lift-actions.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow("list,page,lifts,hook_or_magnets_on,let_go,eyes_by_hand,plugs_by_hand,bar_on_and_off,actions,with_every_eye_by_hand,which_threads".split(",")); T = [[n, g.id, a, a, a, b, c, r, 2*a+b+c+r, 2*a+e+c+r, "; ".join(f"{kit.short(p.pn)}__001 upper set, __002 the set on its underside, which then lies on top" for p in s.on(g) if kit.eyed(p.pn) in kit.TURNED)] for n, s in first for g in s.pages for a, b, c, d, e in [work.get((n, g.id), [0]*5)] for r in [2*((n, g.id) in kit.BAR_PAGES)] if a]; T.append(["all", "", *[sum(r[i] for r in T) for i in range(2, 10)], ""]); w.writerows(T); print("Lifts and actions by hand:", dict(zip("lifts hook_on let_go eyes plugs bar actions with_every_eye_by_hand".split(), T[-1][2:10])))
    print(f"Lifting eyes: {sum(bool(r[6]) and bool(r[0]) for r in rows)} parts, {len(bad)} wrong"); return bad
def main():
    S = subs(); own, hard, ready, md = set(), collections.Counter(), [], []; bad = []; tot = collections.Counter()
    print(f"{'':10} pieces numbers pages minutes  states")
    for n, s in S.items():
        c = kit.counts(s); pg = {g.id: times(n, s, g) for g in s.pages}; c.update(pieces=round(sum(len(p.placed)*pg[p.page]*p.share for p in s.pieces)), minutes=(sum(kit.seconds(p)*pg[p.page]*p.share for p in s.pieces)+sum((6+g.extra)*pg[g.id] for g in s.pages))/60); k, b = walk(s); bad += [f"{n}: {x}" for x in b]; tot.update({a: v for a, v in c.items() if a != "numbers"}); print(f"{n+(f' x{s.units}' if s.units > 1 else ''):10} {c['pieces']:6} {c['numbers']:7} {c['pages']:5} {c['minutes']:7.0f} {k:7}")
        for p, many in kit.needed(s, pg.get):
            (own.add(p.pn) if p.pn.startswith("CH-") else hard.update({kit.short(p.pn): many}))
            if p.ready: ready.append((n, kit.short(p.pn), p.name, many, f"{p.size[0]*1000:.0f} mm", p.ready))
        md.append(f"| [{SAYS[n][0]}](parts/{'hull' if n in ('wheels', 'floor', 'cage') else 'armour' if n in ('front', 'top', 'backs') else n}.md) | {SAYS[n][1]} | {SAYS[n][2]} | {c['pages']} | {c['pieces']} | {c['numbers']} | {c['minutes']:.0f} |")
    md.append(f"| **All** | | | **{tot['pages']}** | **{tot['pieces']}** | **{len({kit.short(p) for p in own})+len(hard)}** | **{tot['minutes']:.0f}** |")
    page_tables(whole=["| Sub-assembly | What it is | Built | Pages | Pieces | Part numbers | Minutes |", "| --- | --- | --- | --- | --- | --- | --- |", *md], ready=["| Ready-made | In | Count | Longest side | Why |", "| --- | --- | --- | --- | --- |"]+merged(ready))
    print(f"{'whole':10} {tot['pieces']:6} {len({kit.short(p) for p in own})+len(hard):7} {tot['pages']:5} {tot['minutes']:7.0f}   own numbers {len({kit.short(p) for p in own})}, shared hardware {len(hard)}, hardware pieces {sum(hard.values())}")
    print("\nReady-made"); [print("  ", *r, sep=" | ") for r in ready]
    print("\nHardware: "+", ".join(f"{k} ×{v}" for k, v in sorted(hard.items())))
    told = collections.defaultdict(list); [told[g.tell].append(f"{n}.{g.id}") for n, s in S.items() for g in s.pages]; bad += [f"the same refusal in {' and '.join(v)}: {k}" for k, v in told.items() if len(v) > 1]
    names = collections.defaultdict(set); [names[kit.short(p.pn)].add(p.name) for s in S.values() for p in s.pieces]
    bad += [f"{k} has several names: {', '.join(sorted(v))}" for k, v in names.items() if len(v) > 1]
    if ORDER:
        rows, bad_, kinds = in_order(S); bad += bad_+lifts(S); n = sum(r[5] for r in rows); bad += [f"whole.csv counts {n} pieces, the sub-assemblies {tot['pieces']}"]*(n != tot["pieces"]); page_tables(order=blocks(S))
        with open(os.path.join(HERE, "whole.csv"), "w", newline="", encoding="utf-8") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(("sub_assembly", "page", "title", "control", "where", "pieces", "seconds")); w.writerows(rows)
        print(f"\nIn the default order: {len(rows)} pages and steps, {sum(r[6] for r in rows)/3600:.1f} hours before walking")
        c = collections.Counter(r[3].split(",")[0].split(":")[0] for r in rows); print("Controls: "+", ".join(f"{k} {v}" for k, v in c.most_common()))
    home = {kit.short(p.pn) for s in S.values() for p in s.pieces if (m := re.match(r"CH-(\d{3})", p.pn)) and kit.within(s.numbers, m[1])}
    bad += [f"{p.pn} in {n} is outside its numbers and no other sub-assembly has it" for n, s in S.items() for p in s.pieces if p.pn.startswith("CH-") and kit.short(p.pn) not in home]
    for n, s in S.items():                    # a parts list is written by its own NAME.py: say so when that wasn't run after a change
        with open(os.path.join(HERE, n+".csv"), encoding="utf-8") as f: listed = {r["part_no"] for r in csv.DictReader(f) if not r["part_no"].startswith("E-")}-{""}
        if odd := sorted(listed ^ {kit.short(p.pn) for p in s.pieces+s.lefts}): bad.append(f"{n}.csv is out of date ({', '.join(odd[:4])}): run {n}.py")
    if "turns" in sys.argv: bad += turnovers(S)
    if "eyes" in sys.argv: bad += eyes(S)
    if "fit" in sys.argv:
        import shapes
        pairs, twins = shapes.look(S); bad += [f"{k} {name} is {what}" for k, name, what, _ in pairs]+[f"{a} {x} and {b} {y} are the same shape" for a, x, b, y in twins]; print(f"\nOne number, one shape: {len(pairs)} numbers with two shapes or a wrong side, {len(twins)} shapes with two numbers")
        import joints
        w = weigh(S)+units(S)+turnovers(S); bad += w; print(f"\nWeights: {len(w)} wrong")
        bad += joints.holes(S); bad += [f"{n}, turning: {b}" for n in ("turn", "sockets") for b in importlib.import_module(n).more()]
        own_ = sum(map(alone, S), [])
        bad += own_; print(f"\nEach sub-assembly by itself: {len(S)} checked, {len(own_)} wrong"); t = supports(S)+trestles(S)+sling(S)+tips(S)+clips(S)+pins(S); bad += t; print(f"\nSupports, plugs, screw tips, clips and pins: {len(t)} wrong"); h = fit(S); print(f"\nAgainst each other: {len(h)} overlaps nobody planned")
        for (a, b), (v, m, bn, n, qn) in sorted(h.items(), key=lambda t: -t[1][0]): print(f"   {v*1000:4.0f} mm or more: {a} / {b}   ({m} {bn} / {n} {qn})")
        bad += ["overlaps between sub-assemblies"]*bool(h)
    print(*(["\nFAILED"]+["  "+b for b in bad] if bad else ["\nAll checks pass."]), sep="\n"); sys.exit(bool(bad))
if __name__ == "__main__": main()
