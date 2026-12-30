#!/usr/bin/env python3
"""All files of head A against each other: at rest, with the face swinging, the eyes turning, the bridge sliding in and the range finder's mast coming up. Each file checks only itself; this one checks what lies between them.
    python3 -B design/head/parts/inside_fit.py            everything (a few minutes)
    python3 -B design/head/parts/inside_fit.py rest       at rest only
    python3 -B design/head/parts/inside_fit.py weight     weights, centre of mass, and what the neck carries"""
import importlib, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
ARGS = set(sys.argv[1:]); sys.argv = sys.argv[:1]          # the files read sys.argv too
NAMES = [n for n in ("guards", "bowl", "crest", "face", "frame", "latch", "top", "camera", "range", "bridge", "wiring") if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), n+".py"))]
M = {n: importlib.import_module(n) for n in NAMES}
LEFT = (-.60, 0, 0)                                       # the second camera: the same parts, moved, not mirrored
PUT = {n: [q for p in M[n].SUB.pieces for q in p.placed] for n in NAMES}
PUT["camera left"] = [q.moved(LEFT) for q in PUT["camera"]]
import armour_inside; PUT["inner metal"] = armour_inside.placed()      # the armour's own: tried against the inside only
PUT["mask collars"] = armour_inside.swinging()                          # the mask's: they swing with it, and are tried against the inside and the faceplate
STANDINS = ("inner metal", "mask collars")
ARMOUR = {"guards", "bowl", "crest", "face", *STANDINS}
# Planned touches between two files: (file, number, file, number or "" for any, why)
PLAN = []
for n in NAMES: PLAN += getattr(M[n], "MEETS", [])
def planned(fa, a, fb, b):
    s = lambda k: kit.short(k); f = lambda n: n.split()[0] if n != "inner metal" else n
    return any((f(fa) == p[0] and f(fb) == p[2] and p[1] in ("", s(a)) and p[3] in ("", s(b))) or (f(fb) == p[0] and f(fa) == p[2] and p[1] in ("", s(b)) and p[3] in ("", s(a))) for p in PLAN)
def against(A, B, what, seen, budget=300):
    """A and B: lists of (file, Placed)."""
    bad = []
    for fa, a in A:
        for fb, b in B:
            if fa == fb or (fa, a.key, fb, b.key) in seen or any(min(a.hi[i], b.hi[i])-max(a.lo[i], b.lo[i]) <= kit.TOL for i in range(3)) or planned(fa, a.key, fb, b.key): continue
            v = kit.meet(a, b, budget=budget)
            if v: seen.add((fa, a.key, fb, b.key)); bad.append(f"{what}: {fa} {a.key} {a.piece.name} cuts {v*1000:.0f} mm or more into {fb} {b.key} {b.piece.name}")
    return bad
def group(*names): return [(n, q) for n in names if n in PUT for q in PUT[n]]
def move(items, T): return [(n, q.moved(T)) for n, q in items]
EVERY = list(PUT)
def rest():
    seen, bad = set(), []
    for i, a in enumerate(EVERY):
        for b in EVERY[i+1:]:
            A = group(a)
            if b == "mask collars" and a == "face": A = [(n, q) for n, q in A if q.key in M["face"].FACE_SET]      # the mask carries them
            elif b in STANDINS and a in ARMOUR: continue
            bad += against(A, group(b), "at rest", seen, 700)
    return bad, seen
def moves(seen):
    bad = []; F = M["face"]; still = [e for e in EVERY if e not in ("face", *STANDINS)]
    half = lambda s: [("face", q) for q in PUT["face"] if q.key in s]
    for t in [i/19 for i in range(20)]:
        L = M["latch"]; hook = lambda n, q: q.moved(L.HOLD(L.hold_at(F.OPEN*(1-t)))) if q.key == "HD-548" else q      # the hold-open hook rides under the fork's arm; its spring gives way
        bad += against(move(half(F.FACE_SET+F.MASK_SET)+group("mask collars"), F.swing(t)), [(n, hook(n, q)) for n, q in group(*still) if q.key != "HD-549"], f"face {100*t:.0f} % shut", seen)
        bad += against(move(group("mask collars"), F.swing(t)), half(F.FACE_SET), f"mask {100*t:.0f} % shut over the faceplate", seen)
        closing = [(n, q.moved(L.HOLD(L.shut_at(F.OPEN*(1-t)))) if q.key=="HD-548" else q) for n,q in group("latch") if q.key!="HD-549"]
        bad += against(move(half(F.MASK_SET)+group("mask collars"), F.swing(t)), closing, f"mask releasing {100*t:.0f} % shut", seen)
    C = M["camera"]
    for n, x in (("camera", .30), ("camera left", -.30)):
        turns = {p for m in C.SUB.moves if m[0].lower().startswith("turn") or " turn" in m[0].lower() for p in m[1]}
        mine = [(n, q) for q in PUT[n] if q.key in turns]
        if not mine: bad.append("camera: found no pieces that turn")
        for i in range(13): bad += against(move(mine, kit.turned((x, .41, 0), (0, 0, 1), -30+5*i)), group(*[e for e in EVERY if e != n]), f"{n} turned {-30+5*i}", seen)
    if "bridge" in M:
        load = group("bridge", "camera", "camera left"); R = M.get("range"); mast = group("range")
        if R:
            up, swing = R.SUB.moves[0][1:3]; T = swing(0); mast = [(n, q.moved(T) if q.key in up else q) for n, q in mast if q.key != "HD-663"]     # the soft lead is drawn upright only; range.py checks its bow
        around = group(*[e for e in EVERY if e in ("frame", "latch", "top", "wiring", "guards", "bowl", "crest", "inner metal")])
        B = M["bridge"]; load = [(n, q) for n, q in load if q.piece.page != "keepers"]     # the keepers are screwed to the rails already; bridge.py tries the bridge against them
        for i in range(31):
            y = 1.0*(1-i/30)**1.5; pull = B.LATCH(B.latch_at(y))                            # the rail's edge holds the bolts in on the way
            drawn = [(n, q.moved((-pull if q.lo[0] > 0 else pull, 0, 0)) if q.key == "HD-710" else q) for n, q in load]
            bad += against(move(drawn+mast, (0, y, 0)), around, f"bridge {1000*y:.0f} mm out", seen)
        if R:
            for i in range(21): T = swing(i/20); bad += against([("range", q.moved(T)) for q in PUT["range"] if q.key in up], group(*[e for e in EVERY if e != "range"]), f"mast {5*i} % up", seen)
    return bad
def heavy():
    tot = {}
    for n, Q in PUT.items():
        if n in STANDINS: continue
        m = s = 0; c = [0, 0, 0]
        for q in Q:
            w = _kg(q.piece); g = kit.centre(q, 800); m += w; c = [a+w*b for a, b in zip(c, g)]
        tot[n] = (m, [a/m for a in c]); print(f"  {n:12} {len(Q):4} pieces {m:7.1f} kg  middle X{tot[n][1][0]:+.2f} Y{tot[n][1][1]:+.2f} Z{tot[n][1][2]:.2f}")
    m = sum(v[0] for v in tot.values()); c = [sum(v[0]*v[1][i] for v in tot.values())/m for i in range(3)]
    print(f"  whole head   {sum(len(Q) for n, Q in PUT.items() if n not in STANDINS):4} pieces {m:7.1f} kg  middle X{c[0]:+.3f} Y{c[1]:+.3f} Z{c[2]:.2f}; the neck was worked out for 5,000 kg")
_W = {}
def _kg(p):
    if id(p) not in _W: _W[id(p)] = kit.weight(p, 2000)
    return _W[id(p)]
if __name__ == "__main__":
    print("Files: "+", ".join(NAMES))
    if "weight" in ARGS: heavy(); sys.exit()
    bad, seen = rest()
    if "rest" not in ARGS: bad += moves(seen)
    print(*(f"  FAIL {b}" for b in bad), sep="\n") if bad else print("  Everything fits together."); sys.exit(bool(bad))
