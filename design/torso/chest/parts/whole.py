#!/usr/bin/env python3
"""The whole chest: every sub-assembly's counts, the default order page by page, the ready-made list, hardware for the drawers, and whether neighbours fit each other.

    python3 design/torso/chest/parts/whole.py          prints it and writes whole.csv (one row a page, in the default order)
    python3 design/torso/chest/parts/whole.py fit      also checks every piece against every other sub-assembly's pieces (about a minute)
"""
import collections, csv, importlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import kit
# The default order. (sub-assembly, which of its pages) or a step of the chest itself: (title, control, where, seconds). None means the rest of its pages.
ORDER = []
JOINS = [("CH-426", "CH-469")]          # pairs of part numbers in different sub-assemblies meant to overlap: the release wire hooks through the brake's ring
REPEAT = {"screens": lambda page: 4 if page.id.startswith("s-") else 1}      # how often a page's work is done, where that isn't the whole sub-assembly's `units`
def times(n, sub, page): return REPEAT[n](page) if n in REPEAT else sub.units
def subs():
    names = ("base", "mounts", "skeleton", "neck", "dock", "sockets", "wheels", "floor", "cage", "seat", "sticks", "pedals", "door", "screens", "intake", "hatch", "front", "top", "backs", "belly")
    return {n: importlib.import_module(n).SUB for n in names if os.path.exists(os.path.join(HERE, n+".py"))}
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
    S = subs(); own, hard, ready = set(), collections.Counter(), []; bad = []; tot = collections.Counter()
    print(f"{'':10} pieces numbers pages minutes  states")
    for n, s in S.items():
        c = kit.counts(s); pg = {g.id: times(n, s, g) for g in s.pages}; c.update(pieces=sum(len(p.placed)*pg[p.page] for p in s.pieces), minutes=(sum(kit.seconds(p)*pg[p.page] for p in s.pieces)+sum((6+g.extra)*pg[g.id] for g in s.pages))/60); k, b = walk(s); bad += [f"{n}: {x}" for x in b]; tot.update({a: v for a, v in c.items() if a != "numbers"}); print(f"{n+(f' x{s.units}' if s.units > 1 else ''):10} {c['pieces']:6} {c['numbers']:7} {c['pages']:5} {c['minutes']:7.0f} {k:7}")
        for p in s.pieces:
            (own.add(p.pn) if p.pn.startswith("CH-") else hard.update({kit.short(p.pn): len(p.placed)*pg[p.page]}))
            if p.ready: ready.append((n, kit.short(p.pn), p.name, len(p.placed)*pg[p.page], f"{p.size[0]*1000:.0f} mm", p.ready))
    print(f"{'whole':10} {tot['pieces']:6} {len({kit.short(p) for p in own})+len(hard):7} {tot['pages']:5} {tot['minutes']:7.0f}   own numbers {len({kit.short(p) for p in own})}, shared hardware {len(hard)}, hardware pieces {sum(hard.values())}")
    print("\nReady-made"); [print("  ", *r, sep=" | ") for r in ready]
    print("\nHardware: "+", ".join(f"{k} ×{v}" for k, v in sorted(hard.items())))
    names = collections.defaultdict(set); [names[kit.short(p.pn)].add(p.name) for s in S.values() for p in s.pieces]
    bad += [f"{k} has several names: {', '.join(sorted(v))}" for k, v in names.items() if len(v) > 1]
    if ORDER:
        rows = []; left = {n: list(s.pages) for n, s in S.items()}
        for o in ORDER:
            if o[0] in S:
                take = [g for g in left[o[0]] if o[1] is None or g.id in o[1]]; left[o[0]] = [g for g in left[o[0]] if g not in take]
                rows += [(S[o[0]].title, g.id, g.title, g.control, g.where, times(o[0], S[o[0]], g)*sum(len(p.placed) for p in S[o[0]].on(g)), times(o[0], S[o[0]], g)*round(6+g.extra+sum(map(kit.seconds, S[o[0]].on(g))))) for g in take]
            else: rows.append(("The chest", "", o[0], o[1], o[2], 0, o[3]))
        bad += [f"neighbouring pages with the same control ({a[3]}): {a[0]} {a[1]} and {b[0]} {b[1]}" for a, b in zip(rows, rows[1:]) if a[3] == b[3]]+[f"{n}: page {g.id} isn't in the order" for n, l in left.items() for g in l]
        with open(os.path.join(HERE, "whole.csv"), "w", newline="", encoding="utf-8") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(("sub_assembly", "page", "title", "control", "where", "pieces", "seconds")); w.writerows(rows)
        print(f"\nIn the default order: {len(rows)} pages and steps, {sum(r[6] for r in rows)/3600:.1f} hours before walking")
        c = collections.Counter(r[3] for r in rows); print("Controls: "+", ".join(f"{k} {v}" for k, v in c.most_common()))
    if "fit" in sys.argv:
        h = fit(S); print(f"\nAgainst each other: {len(h)} overlaps nobody planned")
        for (a, b), (v, m, bn, n, qn) in sorted(h.items(), key=lambda t: -t[1][0]): print(f"   {v*1000:4.0f} mm or more: {a} / {b}   ({m} {bn} / {n} {qn})")
        bad += ["overlaps between sub-assemblies"]*bool(h)
    print(*(["\nFAILED"]+["  "+b for b in bad] if bad else ["\nAll checks pass."]), sep="\n"); sys.exit(bool(bad))
if __name__ == "__main__": main()
