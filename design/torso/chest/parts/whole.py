#!/usr/bin/env python3
"""The whole chest: every sub-assembly's counts, the default order page by page, the ready-made list, hardware for the drawers, and whether neighbours fit each other.

    python3 design/torso/chest/parts/whole.py          prints it and writes whole.csv (one row a page, in the default order)
    python3 design/torso/chest/parts/whole.py fit      also checks every piece against every other sub-assembly's pieces (about a minute)
"""
import collections, csv, importlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import kit
# The default order. (sub-assembly, which of its pages) or a step of the chest itself: (title, control, where, seconds). None means the rest of its pages.
PEND = "pendant"
ORDER = [("base", None), ("mounts", None), ("neck", "bench"), ("skeleton", "not ties"), ("neck", None), ("dock", "lift down"), ("Bring the skeleton up", PEND, "lift", 15), ("dock", None), ("Send it down again", PEND, "lift", 15), ("sockets", None), ("backs", None),
         ("wheels", None), ("floor", None), ("cage", None), ("pedals", None), ("seat", None), ("sticks", None), ("door", None), ("screens", "bench"), ("Ride the cockpit in", "pilot's sticks", "cockpit", 20), ("Plug in the cockpit's two cables", "plug", "lift down", 20), ("screens", None),
         ("Shut the cockpit door", "swing down", "lift down", 6), ("skeleton", None), ("front", None), ("intake", None), ("hatch", None), ("top", None), ("Bring the chest up", PEND, "lift", 15), ("belly", None)]
JOINS = [("CH-426", "CH-469")]          # pairs of part numbers in different sub-assemblies meant to overlap: the release wire hooks through the brake's ring
REPEAT = {"screens": lambda page: 4 if page.id.startswith("s-") else 1}      # how often a page's work is done, where that isn't the whole sub-assembly's `units`
def times(n, sub, page): return REPEAT[n](page) if n in REPEAT else sub.units
SAYS = {"base": ("Base", "Waist flange, feet, legs, track and deck, from an empty lift", "Lift, up"), "mounts": ("Rubber mounts", "Four; each catches and holds a corner of the cockpit", "Bench"),
        "skeleton": ("Skeleton", "Ribs, spine, shoulder beam, rails, front ties", "Lift, down"), "neck": ("Neck mount", "The fixed seat of the head", "Bench"), "dock": ("Core dock and power", "The core's cradle, breakers and cables", "Lift, up"),
        "sockets": ("Shoulder sockets", "The bearings the arms hang from", "Bench"), "wheels": ("Cockpit wheels", "Two geared drives with brakes, two plain wheels", "Bench"), "floor": ("Cockpit floor", "Frame, battery, cables; drops onto its wheels", "Track"),
        "cage": ("Cockpit cage", "Posts, roof, wiring, panels, padding", "Track"), "seat": ("Pilot's seat", "Slide, crash struts, harness, belt reel", "Bench"), "sticks": ("Pilot's sticks", "Two; they drive the ride", "Bench"), "pedals": ("Pedals", "Two on one shaft, with dampers", "Bench"),
        "door": ("Cockpit door", "Hinges, gas springs, latch, seal", "Bench"), "screens": ("Screens", "Four side panels and the main screen", "Bench"), "intake": ("Intakes", "Ochre grille, vanes, filter, fan", "Bench"), "hatch": ("Hatch", "Armoured door, opener, catch", "Bench"),
        "front": ("Chest front", "Two armour boxes and the way in", "Stand"), "top": ("Top and collar", "Closes the chest round the neck", "Stand"), "backs": ("Back plates", "Two, hooked on the shoulder beam", "Stand"), "belly": ("Belly", "Sliding plates, panel, side covers", "Bench")}
def page_tables(rows, ready):
    """Keep the two tables on the direction page true: everything between the markers is written here."""
    p = os.path.join(HERE, "..", "direction.md"); s = open(p, encoding="utf-8").read()
    for k, t in (("whole", rows), ("ready", ready)):
        a, b = f"<!-- {k}: written by parts/whole.py -->", f"<!-- /{k} -->"
        if a in s: s = s[:s.index(a)+len(a)]+"\n"+"\n".join(t)+"\n"+s[s.index(b):]
    open(p, "w", encoding="utf-8").write(s)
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
    page_tables(["| Sub-assembly | What it is | Built | Pages | Pieces | Part numbers | Minutes |", "| --- | --- | --- | --- | --- | --- | --- |", *md], ["| Ready-made | In | Count | Longest side | Why |", "| --- | --- | --- | --- | --- |"]+merged(ready))
    print(f"{'whole':10} {tot['pieces']:6} {len({kit.short(p) for p in own})+len(hard):7} {tot['pages']:5} {tot['minutes']:7.0f}   own numbers {len({kit.short(p) for p in own})}, shared hardware {len(hard)}, hardware pieces {sum(hard.values())}")
    print("\nReady-made"); [print("  ", *r, sep=" | ") for r in ready]
    print("\nHardware: "+", ".join(f"{k} ×{v}" for k, v in sorted(hard.items())))
    names = collections.defaultdict(set); [names[kit.short(p.pn)].add(p.name) for s in S.values() for p in s.pieces]
    bad += [f"{k} has several names: {', '.join(sorted(v))}" for k, v in names.items() if len(v) > 1]
    if ORDER:
        rows = []; left = {n: list(s.pages) for n, s in S.items()}
        for o in ORDER:
            if len(o) == 2:
                if o[0] not in S: continue                     # not designed yet
                take = [g for g in left[o[0]] if o[1] is None or o[1] == g.where or o[1] == "not ties" and "tie" not in g.id.lower()]; left[o[0]] = [g for g in left[o[0]] if g not in take]
                rows += [(S[o[0]].title, g.id, g.title, g.control, g.where, times(o[0], S[o[0]], g)*sum(len(p.placed) for p in S[o[0]].on(g)), times(o[0], S[o[0]], g)*round(6+g.extra+sum(map(kit.seconds, S[o[0]].on(g))))) for g in take]
            else: rows.append(("The chest", "", o[0], o[1], o[2], 0, o[3]))
        bad += [f"neighbouring pages with the same control ({a[3]}): {a[0]} {a[1]} and {b[0]} {b[1]}" for a, b in zip(rows, rows[1:]) if a[3].split(",")[0] == b[3].split(",")[0]]+[f"{n}: page {g.id} isn't in the order" for n, l in left.items() for g in l]
        with open(os.path.join(HERE, "whole.csv"), "w", newline="", encoding="utf-8") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(("sub_assembly", "page", "title", "control", "where", "pieces", "seconds")); w.writerows(rows)
        print(f"\nIn the default order: {len(rows)} pages and steps, {sum(r[6] for r in rows)/3600:.1f} hours before walking")
        c = collections.Counter(r[3].split(",")[0].split(":")[0] for r in rows); print("Controls: "+", ".join(f"{k} {v}" for k, v in c.most_common()))
    if "fit" in sys.argv:
        h = fit(S); print(f"\nAgainst each other: {len(h)} overlaps nobody planned")
        for (a, b), (v, m, bn, n, qn) in sorted(h.items(), key=lambda t: -t[1][0]): print(f"   {v*1000:4.0f} mm or more: {a} / {b}   ({m} {bn} / {n} {qn})")
        bad += ["overlaps between sub-assemblies"]*bool(h)
    print(*(["\nFAILED"]+["  "+b for b in bad] if bad else ["\nAll checks pass."]), sep="\n"); sys.exit(bool(bad))
if __name__ == "__main__": main()
