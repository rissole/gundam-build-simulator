#!/usr/bin/env python3
"""The whole backpack: every sub-assembly's counts, the default order page by page, the ready-made list, hardware for the drawers, weights, and whether neighbours fit each other.

    python3 design/torso/backpack/parts/whole.py          prints it and writes whole.csv (one row a page, in the default order)
    python3 design/torso/backpack/parts/whole.py fit      also checks every piece against every other sub-assembly's pieces, shut, on the right booster's side (a few minutes)
    python3 design/torso/backpack/parts/whole.py wires    every end of every wire in its plug, right and left, and the frame onto the chest's pads (a minute; `fit` does it too)
    python3 design/torso/backpack/parts/whole.py ways     every real piece of an engine down into the cups and of a top down onto it (a few minutes)
    python3 design/torso/backpack/parts/whole.py past     every other piece on its way in past the thrust frame's forged box, at 0, 7 and 14 degrees (`ways` does it too)
    python3 design/torso/backpack/parts/whole.py draw     also draws ../boosters-parts.jpg
    python3 design/torso/backpack/parts/whole.py fit 48   the same with the boosters swung that far apart and the beam up
"""
import collections, csv, importlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import kit
NAMES = ("pump", "chamber", "thrust", "spine", "arms", "swivel", "gears", "beam", "lines", "bell", "band", "topframe", "fan", "shells", "nose", "fins", "neck", "brow")
AXES = {n: "booster" for n in ("pump", "chamber", "thrust", "swivel", "band", "topframe", "fan", "shells", "nose", "fins")} | {"bell": "bell"}
HINGE = (2.45, -1.62, 0)
# A module may name what moves: arms.FIXED and the neck plate stay on the frame, gears.ARMGEAR swings with the arm, beam.MOVING_NOT stays down.
try: from order import ORDER, JOINS
except ImportError: ORDER, JOINS = [], {}
def subs(): return {n: importlib.import_module(n).SUB for n in NAMES if os.path.exists(os.path.join(HERE, n+".py"))}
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
            for _ in ids:
                deeper = next((q for q in w[miss] if q not in s), None)
                if deeper is None: break
                miss = deeper
            else: bad.append(f"{p} is never answered")
    return len(seen), bad
def in_place(n, q, side=1):
    """A piece in robot axes."""
    if side < 0 and (n in ("swivel", "fins") or n == "chamber" and q.piece.page in ("c1", "c2")): q = q.moved(kit.turned((0, 0, 0), (0, 0, 1), 180 if n != "chamber" else 202.5))      # on the left the drive and the fin sit turned half round, the wedge and screw rings nine holes further
    if AXES.get(n) == "bell": q = q.moved(kit.BELL[side])
    if n in AXES: q = q.moved(kit.BOOSTER[side])
    return q
def fit(S, deg=0, side=1):
    """Every piece against the other sub-assemblies, on the right (side 1) or the left (-1): engines and swivel drives aren't mirror images, so both are run."""
    parts = []; turn = kit.turned((side*HINGE[0], *HINGE[1:]), (0, 0, 1), side*deg); mod = lambda n, k: getattr(sys.modules.get(n), k, set())
    for n, s in S.items():
        for p in s.pieces:
            for q in p.placed:
                g = in_place(n, q, side)
                if max(side*g.lo[0], side*g.hi[0]) < -.05: continue      # this side and the middle
                if deg:
                    if n == "lines":
                        if p.pn in ("BP-736", "BP-740"): continue                      # the coil and the lead stretch: lines.py checks them open
                        if p.pn in mod(n, "ONARM") or all(abs((a+b)/2-c) < .3 for a, b, c in zip(g.lo, g.hi, (side*1.88, -2.95, 14.12))): parts.append((n, g.moved(turn))); continue
                    if n in AXES or n == "arms" and p.pn not in mod(n, "FIXED") or p.pn in mod("gears", "ARMGEAR") and side*(g.lo[0]+g.hi[0]) > 4: g = g.moved(turn)
                    elif n == "beam" and p.pn not in mod(n, "MOVING_NOT"): g = g.moved((0, 0, .62))
                parts.append((n, g))
    parts.sort(key=lambda t: t[1].lo[0]); live, hit = [], {}
    for n, q in parts:
        live = [t for t in live if t[1].hi[0] > q.lo[0]+kit.TOL]
        for m, b in live:
            if m == n: continue
            k = tuple(sorted((q.key, b.key)))
            if k in hit or any({kit.short(x) for x in k} == set(j) for j in JOINS): continue
            v = kit.meet(q, b, budget=400)
            if v: hit[k] = (v, m, b.piece.name, n, q.piece.name, [round((max(x, y)+min(z, w))/2, 2) for x, y, z, w in zip(q.lo, b.lo, q.hi, b.hi)])
        live.append((n, q))
    return hit
# Every wire and what its ends must touch, once for each end: (sub-assembly, part) ... A wire that isn't here, or an end that hangs in the air on either booster, is a fault.
WIRES = {("lines", "BP-732"): [("lines", "BP-724"), ("lines", "BP-744")], ("lines", "BP-736"): [("lines", "BP-723")]*2, ("lines", "BP-740"): [("lines", "BP-723"), ("lines", "BP-742")], ("lines", "BP-742"): [("swivel", "BP-432")], ("lines", "BP-745"): [("swivel", "BP-432")],
         ("swivel", "BP-432"): [("swivel", "BP-422"), ("swivel", "BP-433")], ("swivel", "BP-433"): [("swivel", "BP-431")],
         ("thrust", "BP-225"): [("thrust", "BP-222"), ("thrust", "BP-224"), ("thrust", "BP-227")], ("thrust", "BP-227"): [("thrust", "BP-221"), ("thrust", "BP-229"), ("thrust", "BP-233")], ("thrust", "BP-221"): [("pump", "BP-113")], ("thrust", "BP-229"): [("chamber", "BP-189")],
         ("thrust", "BP-234"): [("thrust", "BP-233"), ("chamber", "BP-176")], ("thrust", "BP-235"): [("thrust", "BP-233"), ("chamber", "BP-184")], ("chamber", "BP-176"): [("chamber", "BP-170")],
         ("topframe", "BP-561"): [("thrust", "BP-222")], ("topframe", "BP-564"): [("topframe", "BP-561"), ("topframe", "BP-572"), ("topframe", "BP-588")], ("topframe", "BP-572"): [("topframe", "BP-571")], ("topframe", "BP-588"): [("fan", "BP-538"), ("nose", "BP-616")],
         ("fan", "BP-537"): [("fan", "BP-538"), ("fan", "BP-517")], ("fan", "BP-540"): [("fan", "BP-538"), ("fan", "BP-539")], ("nose", "BP-616"): [("nose", "BP-613"), ("nose", "BP-615")]}
WIRE = kit.re.compile(r"\b(lead|loom|cable|coiled line)$", kit.re.I)
def touch(a, b, gap=.002, budget=4000):
    """True when a and b come within gap of each other (or overlap)."""
    import heapq, itertools, math
    lo = [max(p, q)-gap for p, q in zip(a.lo, b.lo)]; hi = [min(p, q)+gap for p, q in zip(a.hi, b.hi)]; n = itertools.count(); heap = []
    if any(h < l for l, h in zip(lo, hi)): return False
    def push(l, h):
        c = [(p+q)/2 for p, q in zip(l, h)]; v = min(a.depth(c), b.depth(c)); r = math.dist(l, h)/2
        if v > -gap/2: return True
        if v+r > -gap/2: heapq.heappush(heap, (-(v+r*.5), next(n), l, h))
        return False
    if push(lo, hi): return True
    while heap and budget:
        _, _, l, h = heapq.heappop(heap); budget -= 1; i = max(range(3), key=lambda k: h[k]-l[k]); m = (l[i]+h[i])/2; h2, l2 = list(h), list(l); h2[i] = l2[i] = m
        if push(l, h2) or push(l2, h): return True
    return False
def wires(S):
    """Every end of every wire against what it plugs into, on the right and on the left booster."""
    bad = [f"{n}: {p.pn} {p.name} is a wire whose ends nobody checks" for n, s in S.items() for p in s.pieces if WIRE.search(p.name) and (n, kit.short(p.pn)) not in WIRES]; ends = 0
    for side, name in ((1, "right"), (-1, "left")):
        put = {}
        def get(n, pn):
            if (n, pn) not in put: put[(n, pn)] = [g for p in S[n].pieces if kit.short(p.pn) == pn for g in (in_place(n, q, side) for q in p.placed) if max(side*g.lo[0], side*g.hi[0]) > .05]
            return put[(n, pn)]
        for (n, pn), mates in WIRES.items():
            for k, (m, mpn) in enumerate(mates):
                want = mates[:k+1].count((m, mpn)); there = get(m, mpn); mine = get(n, pn); ends += 1
                if not mine or not there: bad.append(f"{name}: {pn} or {mpn} isn't there"); continue
                for q in mine:
                    if sum(touch(q, b) for b in there) < want: bad.append(f"{name}: {n} {pn} {q.piece.name} doesn't reach {m} {mpn} {there[0].piece.name}")
    print(f"  {ends} wire ends reach their plugs, right and left: {'ok' if not bad else 'FAIL'}"); return bad
def chest(S):
    """The frame on its way onto the chest: level and 80 mm high from behind, then straight down, past the chest's four pads and its two rubber side buffers."""
    walls = [kit._Wall(kit.box(*sorted((s*.76, s*1.00)), -1.46, -1.42, *z), "a chest pad") for s in (1, -1) for z in ((12.72, 12.98), (14.15, 14.60))]+[kit._Wall(kit.box(*sorted((s*1.002, s*1.04)), -1.476, -1.41, 12.80, 12.90), "a chest side buffer") for s in (1, -1)]
    near = [(n, q) for n in ("spine", "arms", "swivel", "gears", "beam", "lines", "neck") for p in S[n].pieces if p.pn not in ("BP-721", "BP-724@c") for q in (in_place(n, q) for q in p.placed) if q.hi[1] > -1.56 and q.lo[2] < 14.8 and q.hi[2] > 12.6 and max(abs(q.lo[0]), abs(q.hi[0])) > .7]; bad = {}
    for o in [(0, -.30+.02*i, .08) for i in range(16)]+[(0, 0, .08-.004*i) for i in range(21)]:
        for n, q in near:
            for b in walls:
                v = kit.meet(q, b, o, 400)
                if v and (q.key, b.key) not in bad: bad[(q.key, b.key)] = f"{n} {q.key} {q.piece.name} meets {b.key} by {v*1000:.0f} mm, {[round(1000*c) for c in o]} mm from its place"
    print(f"  onto the chest: {len(near)} pieces past pads and side buffers: {'ok' if not bad else 'FAIL'}"); return list(bad.values())
TOP = ("topframe", "fan", "shells", "nose")
def ways(S, out=print):
    """Big loads on their way in, with every real piece, each 20 mm and each 2 mm over the last 20: a whole engine down into the cups; a whole top down onto it. The engine's armour (shells.py), bell, band, fan, nose, fins and neck plate check their own."""
    A = tuple(r[2] for r in kit.BOOSTER[1][0]); mod = lambda n, k: getattr(sys.modules.get(n), k, set()); bad = []
    def put(names, deg, keep=lambda n, p, q: True):
        res = []
        for n in names:
            for p in S[n].pieces:
                for q in (in_place(n, q) for q in p.placed):
                    if q.hi[0] < -.05 or not keep(n, p, q): continue
                    swings = n in AXES or n == "arms" and p.pn not in mod(n, "FIXED") or p.pn in mod("gears", "ARMGEAR") and q.lo[0] > 2
                    res.append((n, q if swings or not deg else q.moved(kit.turned(HINGE, (0, 0, 1), -deg))))
        return res
    upper = lambda n, p, q: n != "shells" or p.page[0] in "cde" and all(q.lo[2] > .1 for q in p.placed)
    engine, frame = ("pump", "chamber", "thrust"), ("arms", "swivel", "spine", "gears")
    up = lambda q: sum(((l+h)/2-c)*a for l, h, c, a in zip(q.lo, q.hi, kit.BOOSTER[1][1], A)); caps = lambda n, p, q: n == "arms" and p.page in ("caps", "shut") and up(q) > -.02 or n == "arms" and p.pn == "BP-388"      # stand open while the engine comes down
    for name, load, there, deg, far in (("engine into the cups", put(engine, 0), put(frame, 0, lambda n, p, q: not caps(n, p, q)), 0, 1.2), ("top onto the engine", put(TOP, 48, upper), put(engine+("arms", "swivel", "spine", "gears", "neck"), 48), 48, .42)):
        hit = {}
        for mm in [*range(round(far*1000), 19, -20), *range(18, -1, -2)]:
            o = tuple(a*mm/1000 for a in A)
            for n, q in load:
                for m, b in there:
                    if (q.key, b.key) in hit or any({kit.short(q.key), kit.short(b.key)} == set(j) for j in JOINS): continue
                    v = kit.meet(q, b, o, 150)
                    if v: hit[(q.key, b.key)] = f"{name}, {mm} mm off its seat: {n} {q.piece.name} meets {m} {b.piece.name}"
        out(f"{name}: {len(load)} pieces past {len(there)}, {len(hit)} meet"); bad += list(hit.values())
    return bad
FORGED = ("BP-202", "BP-208", "BP-209", "BP-212", "BP-231", "BP-237")          # the box of the thrust frame, whose ribs stand 26 to 34 out of its old outline, and what closes it below: barrel, base plate, armour ring
def past(S, out=print):
    """Every other piece at rest, and on its own way in if it goes in on the engine or the robot (what is built on a bench or rig meets the engine as a load: ways()), past the thrust frame's forged box, upright and turned 7 and 14 degrees both ways in its cups, right and left. Pieces that swing with the booster only see it upright; pump and chamber are thrust.py's own business."""
    back = {s: (tuple(zip(*kit.BOOSTER[s][0])), tuple(-c for c in kit._mv(tuple(zip(*kit.BOOSTER[s][0])), kit.BOOSTER[s][1]))) for s in (1, -1)}; frame = [q for p in S["thrust"].pieces if p.pn in (kit.ONLY or FORGED) for q in p.placed]; lo, hi = ([f(getattr(b, e)[i] for b in frame) for i in range(3)] for f, e in ((min, 'lo'), (max, 'hi'))); hit = {}; near = set(); way = set()
    for side in (1, -1):
        for n, s in S.items():
            if n in ("thrust", "pump", "chamber"): continue
            where = {g.id: g.where for g in s.pages}
            for p in s.pieces:
                for q in p.placed:
                    for o in [*(kit._steps([q.turn(w) for w in p.way]) if where[p.page] in ("engine", "robot") else ()), (0, 0, 0)]:
                        way.add((n, q.key)) if any(o) else None; g = in_place(n, q.moved(tuple(o)), side).moved(back[side])
                        if any(g.hi[i] < lo[i]-.10 or g.lo[i] > hi[i]+.10 for i in range(3)): continue
                        plug = n == "lines" and all(abs((a+b)/2-c) < .3 for a, b, c in zip(g.lo, g.hi, (0, -.63, -.18)))                 # the plug in the engine's own rear socket swings with it
                        for t in (0,) if n in AXES and n != "swivel" or plug else (0, 7, -7, 14, -14):
                            z = g.moved(kit.turned((0, 0, 0), (1, 0, 0), t)) if t else g; near.add((n, q.key))
                            for b in frame if t >= 0 else [b for b in frame if b.piece.pn not in FORGED[3:]]:          # the bells only swing back; a piece turned -14 is the engine turned forward
                                k = (n, q.key, b.key, t)
                                if k in hit or any({kit.short(q.key), kit.short(b.key)} == set(j) for j in JOINS): continue
                                v = kit.meet(z, b, budget=200)
                                if v: hit[k] = f"{n} {q.key} {p.name} meets {b.key} {b.piece.name} by {v*1000:.0f} mm, {[round(1000*c) for c in o]} mm from its place, turned {t}, {'right' if side > 0 else 'left'}"
    out(f"past the forged frame: {len(near)} part numbers come near it, {len(near & way)} of them on their way in, {len(hit)} meet"); return list(hit.values())
def storage(S):
    """storage.csv: one row a part number for the whole backpack, for the workshop's drawers, shelves and stands."""
    rows = {}
    for n, s in S.items():
        for p in s.pieces:
            for pn in kit.names(p):
                c = len(p.placed)//len(kit.names(p))*s.units; big = p.size[0]
                where = "drawer" if p.carry == "pocket" and big <= .20 else "shelf" if big <= .60 and p.carry in ("pocket", "hand", "two-hand") else "rack" if p.carry != "crane" else "crane stand"
                e = rows.setdefault(pn, [pn, p.name, 0, "x".join(f"{v*1000:.0f}" for v in p.size), round(kit.weight(p), 2), p.carry, where, "hardware" if not pn.startswith("BP-") else "bought sealed" if p.ready else "own part", set()]); e[2] += c; e[8].add(n)
    order = {k: i for i, k in enumerate(("drawer", "shelf", "rack", "crane stand"))}
    with open(os.path.join(HERE, "storage.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(("part_no", "name", "count", "size_mm", "kg_each", "carry", "keep_in", "kind", "used_by")); w.writerows([*e[:8], " ".join(sorted(e[8]))] for e in sorted(rows.values(), key=lambda e: (order[e[6]], e[7], e[0])))
    for k in order: v = [e for e in rows.values() if e[6] == k]; print(f"  {k}: {len(v)} part numbers, {sum(e[2] for e in v)} pieces")
def draw(S):
    """boosters-parts.jpg: the real pieces from behind, with and without the armour. The left side is the right one mirrored."""
    from PIL import Image
    flip = ((-1, 0, 0), (0, 1, 0), (0, 0, 1)); w, h = 860, 1240; out = []
    for title, off in (("Every piece, armour left off", {"shells", "fins", "neck", "nose"}), ("Finished", set())):
        fs = []
        for n, s in S.items():
            if n in off: continue
            for q in (q for p in s.pieces for q in p.placed if not (off and n == "topframe" and "skin" in p.name.lower())):
                g = in_place(n, q)
                for z in ([g, g.moved((flip, (0, 0, 0)))] if n in AXES else [g]): fs += list(z.faces((0, 0, -14.3)))
        g = kit.Panel(w, h); G = g.G; g.draw(fs, G.View(205, 14, 116, (w/2, h/2+24), (0, -2.2, 0))); g.say(18, 14, title, 24, bold=True); out.append(g.im.resize((w, h), Image.LANCZOS))
    im = Image.new("RGB", (2*w+12, h), "white"); [im.paste(p, (i*(w+12), 0)) for i, p in enumerate(out)]; im.save(os.path.join(HERE, "..", "boosters-parts.jpg"), quality=86)
def documents(S, tot, numbers, hard):
    """The counts written on each page and on the direction page against the real ones."""
    bad = []; read = lambda *p: open(os.path.join(HERE, *p), encoding="utf-8").read(); page = read("..", "direction.md"); num = lambda t: int(t.replace(",", ""))
    for n, s in S.items():
        c = kit.counts(s); real = (c["pieces"], c["numbers"], c["pages"], round(c["minutes"])); m = kit.re.search(r"([\d,]+) pieces, (\d+) part numbers", read(n+".md")); g = kit.re.search(r"^\|[^|]*\(parts/"+n+r"\.md\)[^|]*\| ([\d,]+) \| (\d+) \| (\d+) \| (\d+) \|", page, kit.re.M)
        if not m or (num(m[1]), int(m[2])) != real[:2]: bad.append(f"{n}.md says {m and m.groups()}, it is {real[:2]}")
        if not g or tuple(map(num, g.groups())) != real: bad.append(f"direction.md says {g and g.groups()} for {n}, it is {real}")
    want = f"| **{tot['pieces']:,}** | **{numbers}** ({hard} shared hardware) | **{tot['pages']}** | **about {tot['minutes']/60:.0f} hours** |"
    if want not in page: bad.append(f"direction.md's last row should read: {want}")
    want = f"One of each: {tot['onepieces']:,} pieces, {tot['one']} pages, {tot['onemin']/60:.1f} hours."
    if want not in page: bad.append(f"direction.md should say: {want}")
    want = f"{('Sixteen', 'Seventeen', 'Eighteen', 'Nineteen', 'Twenty')[len(S)-16]} sub-assemblies"
    if want not in page: bad.append(f"direction.md should say: {want}")
    return bad
def main():
    turn = kit._turn()
    S = subs(); own, hard, ready, kg = set(), collections.Counter(), [], {}; bad = []; tot = collections.Counter()
    print(f"{'':10} pieces numbers pages minutes  states units   kg each | for all units: pieces, pages, minutes")
    for n, s in S.items():
        c = kit.counts(s); k, b = walk(s); bad += [f"{n}: {x}" for x in b]; kg[n] = kit.kilos(s); u = s.units; tot.update({"pieces": c["pieces"]*u, "pages": c["pages"]*u, "minutes": c["minutes"]*u, "one": c["pages"], "onemin": c["minutes"], "onepieces": c["pieces"]})
        print(f"{n:10} {c['pieces']:6} {c['numbers']:7} {c['pages']:5} {c['minutes']:7.0f} {k:7} {u:5} {kg[n]:9.0f} | {c['pieces']*u} {c['pages']*u} {c['minutes']*u:.0f}")
        for p in s.pieces:
            own.update(kit.names(p)) if p.pn.startswith("BP-") else hard.update({kit.short(p.pn): len(p.placed)*u})
            if p.ready: ready.append((n, kit.short(p.pn), p.name, len(p.placed)*u, f"{p.size[0]*1000:.0f} mm", p.ready))
    print(f"whole: {tot['pieces']} pieces, {len(own)+len(hard)} part numbers ({len(own)} own, {len(hard)} shared hardware, {sum(hard.values())} pieces of it), {tot['pages']} pages, {tot['minutes']/60:.1f} hours; building every unit once: {tot['onepieces']} pieces, {tot['one']} pages, {tot['onemin']/60:.1f} hours")
    bad += documents(S, tot, len(own)+len(hard), len(hard))
    print("\nReady-made"); [print("  ", *r, sep=" | ") for r in ready]
    print("\nHardware: "+", ".join(f"{k} ×{v}" for k, v in sorted(hard.items())))
    names = collections.defaultdict(set); [names[kit.short(p.pn)].add(p.name) for s in S.values() for p in s.pieces]
    bad += [f"{k} has several names: {', '.join(sorted(v))}" for k, v in names.items() if len(v) > 1]
    if ORDER:
        rows = []; left = {n: [g for g in s.pages] for n, s in S.items()}
        for o in ORDER:
            if o[0] in S:
                take = [g for g in left[o[0]] if o[1] is None or g.id in o[1]]; left[o[0]] = [g for g in left[o[0]] if g not in take]
                rows += [(S[o[0]].title, g.id, g.title, g.control, g.where, sum(len(p.placed) for p in S[o[0]].on(g)), round(6+g.extra+sum(map(kit.seconds, S[o[0]].on(g)))), S[o[0]].units) for g in take]
            else: rows.append(("On the robot or rig", "", *o[:3], 0, o[3], 1))
        bad += [f"neighbouring pages with the same control ({a[3]}): {a[0]} {a[1]} {a[2]} and {b[0]} {b[1]} {b[2]}" for a, b in zip(rows, rows[1:]) if a[3] == b[3]]+[f"{n}: page {g.id} isn't in the order" for n, l in left.items() for g in l]
        with open(os.path.join(HERE, "whole.csv"), "w", newline="", encoding="utf-8") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(("sub_assembly", "page", "title", "control", "where", "pieces", "seconds", "units")); w.writerows(rows)
        c = collections.Counter(r[3] for r in rows); print(f"\nIn the default order: {len(rows)} pages and steps\nControls: "+", ".join(f"{k} {v}" for k, v in c.most_common()))
    print("\nWhere they are kept (storage.csv)"); storage(S)
    if "draw" in sys.argv: draw(S)
    if "wires" in sys.argv: import lines; bad += lines.plugs()+wires(S)+chest(S)
    if "past" in sys.argv: print(); bad += past(S)
    if "ways" in sys.argv: print(); bad += ways(S)+past(S)
    if "fit" in sys.argv:
        deg = next((float(a) for a in sys.argv[1:] if a.replace(".", "").isdigit()), 0); done = set()
        for name, side in (("right", 1), ("left", -1)):
            h = {k: v for k, v in fit(S, deg, side).items() if k not in done}; done |= set(h); print(f"\nAgainst each other, {name} side, {deg:.0f} degrees apart: {len(h)} overlaps nobody planned"+(" beside the right side's" if side < 0 and len(done) > len(h) else ""))
            for (a, b), (v, m, bn, n, qn, at) in sorted(h.items(), key=lambda t: -t[1][0]): print(f"   {v*1000:4.0f} mm or more: {a} / {b}   ({m} {bn} / {n} {qn}) near {at}")
        import lines; bad += lines.plugs()+wires(S)+chest(S)
        bad += ["overlaps between sub-assemblies"]*bool(done)
    print(*(["\nFAILED"]+["  "+b for b in bad] if bad else ["\nAll checks pass."]), sep="\n"); sys.exit(bool(bad))
if __name__ == "__main__": main()
