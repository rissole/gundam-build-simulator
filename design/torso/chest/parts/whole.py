#!/usr/bin/env python3
"""The whole chest: every sub-assembly's counts, the default order page by page, the ready-made list, hardware for the drawers, and whether neighbours fit each other.

    python3 design/torso/chest/parts/whole.py          prints it and writes whole.csv (one row a page, in the default order)
    python3 design/torso/chest/parts/whole.py fit      also checks every piece against every other sub-assembly's pieces (about a minute)
"""
import collections, csv, importlib, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import kit
# The default order: (sub-assembly, "first page..last page") or (…, …, n) for n of its units on this pass; or a step of the chest itself: (title, control, where, seconds).
# Bench builds sit between the lift steps, and a pair is built one at a time, so no stretch of small work goes on long without a carry, a test, a lift or a first movement.
PEND = "pendant"
ORDER = [("base", "first..spinenut"), ("mounts", "base..stud", 1), ("base", "brackets..railbolts"), ("mounts", "base..stud", 3), ("base", "bearers..seals"), ("neck", "nest..window"), ("mounts", "carry..deck"),
         ("skeleton", "feet..caps"), ("wheels", "w1..w12"), ("skeleton", "front..lids"), ("neck", "carry..land"), ("dock", "neck..coil"),
         ("Bring the skeleton up", PEND, "lift", 15), ("dock", "shoes..service"), ("floor", "f1..f2"), ("floor", "f4..f4"), ("floor", "f3..f3"), ("floor", "f5..f14"), ("dock", "box..power"), ("Send it down again", PEND, "lift", 15),
         ("sockets", "rim..power", 1), ("screens", "s-frame..s-test", 1), ("cage", "c1..c15"), ("sockets", "rim..power", 1), ("backs", "b1..m1"),
         ("pedals", "piston..heel"), ("sticks", "bearing..grip", 1), ("seat", "blocks..tug"), ("screens", "s-frame..s-test", 1), ("seat", "reelon..feet"), ("door", "piston..charge"), ("seat", "drop..bolt"),
         ("sticks", "second..second"), ("sticks", "bearing..grip", 1), ("sticks", "rail..live"), ("door", "posts..throw"), ("screens", "s-frame..s-test", 1), ("door", "cover..shut"), ("screens", "s-frame..s-test", 1), ("screens", "m-frame..m-glass", 1),
         ("Ride the cockpit in", "pilot's sticks", "cockpit", 20), ("Plug in the cockpit's two cables", "plug", "lift down", 20), ("screens", "s-lower..s-upper"), ("screens", "m-hang..m-hang"), ("Shut the cockpit door", "swing down", "lift down", 6), ("skeleton", "tiebuild..ties"),
         ("front", "r1..r12"), ("intake", "frame..seal", 1), ("front", "l1..m2"), ("intake", "frame..seal", 1), ("Press the intakes in", "push", "lift down", 40), ("hatch", "hooks..shut"), ("belly", "inner..pull0"), ("top", "f1..m2"), ("belly", "ptop..bar"), ("belly", "cribs..cover"),
         ("Bring the chest up", PEND, "lift", 15), ("Try the intakes and the hatch", "push", "lift up", 30), ("belly", "hang..chang"), ("belly", "covers..htop"), ("Fly the chest to the waist", "crane", "waist", 120), ("Four waist bolts", "torque wrench", "waist", 64), ("Two service plugs", "plug", "waist", 20), ("belly", "down..down")]
# What a page or chest step waits for outside its own sub-assembly, as on the direction page. "sub.page" or a step's title.
CROSS = {"skeleton.feet": ["mounts.deck", "base.seals"], "neck.carry": ["skeleton.lids"], "dock.neck": ["neck.land"], "Bring the skeleton up": ["dock.coil"], "dock.shoes": ["Bring the skeleton up"], "Send it down again": ["base.seals"],
         "sockets.side": ["dock.power"], "backs.m1": ["sockets.bolt"], "floor.f1": ["wheels.w12"], "cage.c1": ["floor.f14"], "pedals.carry": ["cage.c15"], "seat.carry": ["cage.c15"], "sticks.rail": ["cage.c15"], "door.plates": ["cage.c15"],
         "Ride the cockpit in": ["dock.power", "door.shut", "seat.bolt", "sticks.live", "pedals.heel"], "Plug in the cockpit's two cables": ["Ride the cockpit in"], "screens.s-lower": ["Ride the cockpit in"], "screens.m-hang": ["Ride the cockpit in"],
         "Shut the cockpit door": ["screens.m-hang", "screens.s-upper"], "skeleton.ties": ["Ride the cockpit in"], "front.m1": ["Plug in the cockpit's two cables", "Shut the cockpit door", "skeleton.ties"], "Press the intakes in": ["front.m2", "intake.seal"],
         "hatch.hang": ["front.m2"], "top.m1": ["backs.m1", "hatch.shut"], "Bring the chest up": ["Press the intakes in", "top.m2"], "Try the intakes and the hatch": ["Bring the chest up"], "belly.hang": ["Bring the chest up"], "belly.covers": ["Bring the chest up"],
         "belly.panel": ["Bring the chest up"], "Fly the chest to the waist": ["belly.htop", "belly.covers", "belly.panel"], "Four waist bolts": ["Fly the chest to the waist"], "Two service plugs": ["Fly the chest to the waist"], "belly.down": ["Four waist bolts"]}
LIFT = {"Bring the skeleton up": 1, "Send it down again": 0, "Bring the chest up": 1}
JOINS = [("CH-426", "CH-469")]          # pairs of part numbers in different sub-assemblies meant to overlap: the release wire hooks through the brake's ring
REPEAT = {"screens": lambda page: 4 if page.id.startswith("s-") else 1, "sticks": lambda page: 1 if page.id == "second" else 2}      # how often a page's work is done, where that isn't the whole sub-assembly's `units`
def times(n, sub, page): return REPEAT[n](page) if n in REPEAT else sub.units
SAYS = {"base": ("Base", "Waist flange, feet, legs, track and deck, from an empty lift", "Lift, up"), "mounts": ("Rubber mounts", "Four; each catches and holds a corner of the cockpit", "Bench"),
        "skeleton": ("Skeleton", "Ribs, spine, shoulder beam, rails, front ties", "Lift, down"), "neck": ("Neck mount", "The fixed seat of the head", "Bench"), "dock": ("Core dock and power", "The core's cradle, breakers and cables", "Lift, up"),
        "sockets": ("Shoulder sockets", "The bearings the arms hang from", "Bench"), "wheels": ("Cockpit wheels", "Two geared drives with brakes, two plain wheels", "Bench"), "floor": ("Cockpit floor", "Frame, battery, cables; drops onto its wheels", "Track"),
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
    names = ("base", "mounts", "skeleton", "neck", "dock", "sockets", "wheels", "floor", "cage", "seat", "sticks", "pedals", "door", "screens", "intake", "hatch", "front", "top", "backs", "belly")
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
    last = [p.tool for p in on if p.pn[:2] in ("H-", "N-")][-1:]
    return bool(re.search(r"(bolts?|nuts?|wrench|torque.*|bolts?,.*|nuts?,.*|bolts from below)$", g.control)) or bool(last and "wrench" in last[0] and re.search("screw|bolt", g.control) and "hand" not in g.control)
def outside(S, done, me, share=1):
    """What page or step `me` waits for in other sub-assemblies and hasn't got. A pair may go one unit at a time: the first shoulder socket needs only what the first needs."""
    bad = []
    for w in CROSS.get(me, []):
        if "." not in w: ok = done[w]
        else:
            n, g = w.split("."); k = next(p for p in S[n].pages if p.id == g); ok = done[n, g] >= times(n, S[n], k)
        if not ok: bad.append(f"{me} comes before {w}")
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
            bad += outside(S, done, f"{o[0]}.{g.id}", min(done[o[0], g.id], all_)/all_)
            if g.where in ("lift up", "lift down") and (g.where == "lift up") != bool(up): bad.append(f"{o[0]}: page {g.id} needs the {g.where}")
            if o[0] == "base" and g.id == "down": up = False
            rows.append((s.title, g.id, g.title, g.control, g.where, u*sum(len(p.placed) for p in on), u*round(6+g.extra+sum(map(kit.seconds, on))))); kinds.append(g.kind); ends.append(bolting(g, on))
    bad += [f"{n}: page {g.id} is in the order {done[n, g.id]} times, not {times(n, s, g)}" for n, s in S.items() for g in s.pages if done[n, g.id] != times(n, s, g)]
    bad += [f"neighbouring pages with the same control ({a[3]}): {a[0]} {a[1]} and {b[0]} {b[1]}" for a, b in zip(rows, rows[1:]) if a[3].split(",")[0] == b[3].split(",")[0]]
    runs, now = [], [0, None]                                  # small work: anything at the bench, a stand or the track, until a carry, a test, a lift or a first movement
    for r, k in zip(rows, kinds):
        if k != "build" or "crane" in r[3] or r[0] == "The chest" or r[4].startswith("lift"): runs.append((now[0], now[1], f"{r[0]} {r[1] or r[2]}")); now = [0, None]; continue
        now = [now[0]+r[6], now[1] or f"{r[0]} {r[1]}"]
    print("\nLongest small work without a carry, test, lift or first movement: "+"; ".join(f"{t/60:.0f} min from {a} to {b}" for t, a, b in sorted(runs, key=lambda x: -x[0])[:8]))
    place, now = [], [0, None]                                 # and the longest time at one place
    for r in rows:
        w = "bench" if r[4] in ("bench", "stand") else "lift and track"
        if w != now[1]: place.append(tuple(now)); now = [0, w, r[0]]
        now[0] += r[6]
    print("Longest at one place: "+"; ".join(f"{p[0]/60:.0f} min at the {p[1]} from {p[2]}" for p in sorted(place, key=lambda x: -x[0])[:8]))
    pairs = [(a, b) for a, b, x, y in zip(rows, rows[1:], ends, ends[1:]) if x and y]
    print(f"Bolting: {sum(ends)} of {len(rows)} pages end in it; {len(pairs)} neighbouring pairs: "+"; ".join(f"{a[0]} {a[1]} ({a[3]}) / {b[1]} ({b[3]})" for a, b in pairs))
    return rows, bad, kinds
def fit(S):
    parts = [(n, q) for n, s in S.items() for p in s.pieces if not (n == "screens" and p.page.startswith("m-")) for q in p.placed]; hit = {}      # the main screen is drawn on its bench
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
RESTS = [("top", ("m2",), (0, 0, -.004), ("skeleton",)), ("backs", (), (0, 0, -.004), ("skeleton",)), ("front", ("m2",), (0, 0, -.004), ("skeleton",)), ("neck", ("land",), (0, 0, -.004), ("skeleton",)), ("sockets", ("bolt", "locate", "power"), (-.004, 0, 0), ("skeleton",)), ("intake", (), (0, -.012, 0), ("front",))]
REACH = [("CH-906-D", "CH-198-E", 2, .010), ("CH-879-E", "CH-906-B", 1, -.002), ("CH-897", "CH-919-J", 0, -.002)]      # plugs: how far one must reach into the other along an axis; -.002: they meet end to end
def supports(S):
    """A finished unit has to stand on something without its last bolts, and its plugs have to meet."""
    bad = []
    for n, leave, o, on in RESTS:
        mine = [q for p in S[n].pieces if p.page not in leave for q in p.placed]; there = [q for m in on for p in S[m].pieces for q in p.placed]
        if not any(kit.meet(q, b, o) for q in mine for b in there): bad.append(f"nothing stops {n} when it moves {[round(1000*v) for v in o]} mm")
    find = lambda k: [q for s in S.values() for p in s.pieces if kit.short(p.pn) == k for q in p.placed]
    for a, b, i, deep in REACH:
        for q in find(a):
            if not any(min(q.hi[i], c.hi[i])-max(q.lo[i], c.lo[i]) >= deep and all(min(q.hi[j], c.hi[j])-max(q.lo[j], c.lo[j]) > 0 for j in range(3) if j != i) for c in find(b)): bad.append(f"{q.key} doesn't reach {b}")
    return bad
THIN = {"H-06025@block", "H-06025@upper", "H-06025@bar", "H-06025@panbar", "H-10035@leg"}      # seat screws that thread into a tube's wall or right through a bar: looked at one by one, the tip hangs free
def tips(S):
    """Every screw needs material round its tip, in whatever sub-assembly that is."""
    every = sorted([q for s in S.values() for p in s.pieces if p.pn[:2] not in ("H-", "W-") for q in p.placed], key=lambda q: q.lo[0]); bad = []
    for n, s in S.items():
        for p in s.pieces:
            rods = sorted((a.rod for a in p.add if hasattr(a, "rod")), key=lambda t: t[3])
            if p.pn[:2] != "H-" or not rods or p.pn in THIN: continue
            o, d, m, rad = rods[0]; ends = [tuple(o[i]+t*d[i] for i in range(3)) for t in (0, m)]; head = [sum(c)/2 for c in zip(rods[-1][0], [rods[-1][0][i]+rods[-1][2]*rods[-1][1][i] for i in range(3)])]
            tip, back = sorted(ends, key=lambda e: -math.dist(e, head)); u = [(b-a)/m for a, b in zip(tip, back)]; e, f = kit._basis(u)[1:]
            for q in p.placed:
                hold = 0
                for t in (.002, .006, .012, .35*m, .5*m):              # a thread in a thin wall sits further back than the tip
                    ring = [[(tip[i]+t*u[i]+(rad+.0014)*(math.cos(k*.7854)*e[i]+math.sin(k*.7854)*f[i]))*q.flip[i]+q.off[i] for i in range(3)] for k in range(8)]
                    hold = max(hold, sum(any(b.depth(x) > 0 for b in every if all(b.lo[i] <= x[i] <= b.hi[i] for i in range(3))) for x in ring))
                if hold < 5: bad.append(f"{n}: {p.pn} has nothing round its tip at {[round(v, 3) for v in q.lo]}")
    return bad
def main():
    S = subs(); own, hard, ready, md = set(), collections.Counter(), [], []; bad = []; tot = collections.Counter()
    print(f"{'':10} pieces numbers pages minutes  states")
    for n, s in S.items():
        c = kit.counts(s); pg = {g.id: times(n, s, g) for g in s.pages}; c.update(pieces=sum(len(p.placed)*pg[p.page] for p in s.pieces), minutes=(sum(kit.seconds(p)*pg[p.page] for p in s.pieces)+sum((6+g.extra)*pg[g.id] for g in s.pages))/60); k, b = walk(s); bad += [f"{n}: {x}" for x in b]; tot.update({a: v for a, v in c.items() if a != "numbers"}); print(f"{n+(f' x{s.units}' if s.units > 1 else ''):10} {c['pieces']:6} {c['numbers']:7} {c['pages']:5} {c['minutes']:7.0f} {k:7}")
        for p in s.pieces:
            (own.add(p.pn) if p.pn.startswith("CH-") else hard.update({kit.short(p.pn): len(p.placed)*pg[p.page]}))
            if p.ready: ready.append((n, kit.short(p.pn), p.name, len(p.placed)*pg[p.page], f"{p.size[0]*1000:.0f} mm", p.ready))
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
        rows, bad_, kinds = in_order(S); bad += bad_; page_tables(order=blocks(S))
        with open(os.path.join(HERE, "whole.csv"), "w", newline="", encoding="utf-8") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(("sub_assembly", "page", "title", "control", "where", "pieces", "seconds")); w.writerows(rows)
        print(f"\nIn the default order: {len(rows)} pages and steps, {sum(r[6] for r in rows)/3600:.1f} hours before walking")
        c = collections.Counter(r[3].split(",")[0].split(":")[0] for r in rows); print("Controls: "+", ".join(f"{k} {v}" for k, v in c.most_common()))
    if "fit" in sys.argv:
        t = supports(S)+tips(S); bad += t; print(f"\nSupports, plugs and screw tips: {len(t)} wrong"); h = fit(S); print(f"\nAgainst each other: {len(h)} overlaps nobody planned")
        for (a, b), (v, m, bn, n, qn) in sorted(h.items(), key=lambda t: -t[1][0]): print(f"   {v*1000:4.0f} mm or more: {a} / {b}   ({m} {bn} / {n} {qn})")
        bad += ["overlaps between sub-assemblies"]*bool(h)
    print(*(["\nFAILED"]+["  "+b for b in bad] if bad else ["\nAll checks pass."]), sep="\n"); sys.exit(bool(bad))
if __name__ == "__main__": main()
