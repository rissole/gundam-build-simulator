#!/usr/bin/env python3
"""Writes spec_palm.json: places, rooms, free ways and moves of the palm's holders, from the design's own solids.
Run it again when hand_cart.py or hand_cart_frame.py changes: python3 -B models/rigs/hand-bench/spec_palm.py
nodes() also gives plain blocks for every node, so that the check can be tried without a finished model."""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]/"design/game/rig-redesign"))
import hand_cart as C, hand_cart_frame as F
H, Q = C.H, F.WAIT
KEEL, SILL = .4145, .7645                       # half a millimetre off keel and sill
BARE = .0145                                    # half of a slide's bush
def box(a, b, c, d, e, f): return ("box", (min(a, b), c, e), (max(a, b), d, f))
def rod(a, axis, long, r, bore=0): return ("rod", a, axis, long, r, bore)
def bounds(p):
    if p[0] == "box": return p[1], p[2]
    _, a, way, long, r, _ = p; n = math.hypot(*way); b = [a[i]+way[i]/n*long for i in range(3)]; e = [r*math.sqrt(max(0, 1-(way[i]/n)**2)) for i in range(3)]
    return [min(a[i], b[i])-e[i] for i in range(3)], [max(a[i], b[i])+e[i] for i in range(3)]
def room(ps):
    q = [bounds(p) for p in ps]; return [[round(f(v[k][i] for v in q), 4) for i in range(3)] for k, f in ((0, min), (1, max))]
def mirror(p):
    if p[0] == "box": return box(-p[1][0], -p[2][0], p[1][1], p[2][1], p[1][2], p[2][2])
    return ("rod", (-p[1][0], *p[1][1:]), (-p[2][0], *p[2][1:]), *p[3:])
def moved(p, d):
    add = lambda v: tuple(v[i]+d[i] for i in range(3)); return ("box", add(p[1]), add(p[2])) if p[0] == "box" else ("rod", add(p[1]), *p[2:])
def solid(q, d=(0, 0, 0)): return moved(("box", tuple(q.lo), tuple(q.hi)), d)      # a design solid as a block
def pipe(x, s, z0, z1, w, t):                   # a square tube as four walls
    return [box(x-w, x+w, s-w, s-w+t, z0, z1), box(x-w, x+w, s+w-t, s+w, z0, z1), box(x-w, x-w+t, s-w+t, s+w-t, z0, z1), box(x+w-t, x+w, s-w+t, s+w-t, z0, z1)]
Z, X, Y = (0, 0, 1), (1, 0, 0), (0, 1, 0)
MODELS = {k: {} for k in ("hand_bench_under", "hand_bench_slots", "hand_bench_side_arm")}
def node(model, name, parent, at, groups, spare=(), move=None):
    """groups: lists of blocks; each list fills one room."""
    MODELS[model][name] = dict(parent=parent, at=[round(v, 4) for v in at], groups=groups, spare=[room([p]) for p in spare], move=move)
def grip(lo, hi, back):
    """The part's own place between a shoe's two lips, in front of what joins them."""
    lo, hi, back = room([lo]), room([hi]), room([back]); u = next(i for i in range(3) if lo[1][i] <= hi[0][i]+1e-6 or hi[1][i] <= lo[0][i]+1e-6); a, b = (lo, hi) if lo[0][u] < hi[0][u] else (hi, lo)
    v = [[max(a[0][i], b[0][i]) for i in range(3)], [min(a[1][i], b[1][i]) for i in range(3)]]; v[0][u], v[1][u] = a[1][u], b[0][u]
    for i in range(3):
        if i != u and back[0][i] < v[1][i]-1e-4 and back[1][i] > v[0][i]+1e-4 and back[1][i]-back[0][i] < .0125:
            if abs(back[1][i]-v[1][i]) < .001: v[1][i] = back[0][i]
            elif abs(back[0][i]-v[0][i]) < .001: v[0][i] = back[1][i]
    return v
def whole(ps): return ("box", *map(tuple, room(ps)))
def keep(name, *voids): MODELS["hand_bench_under" if name.startswith("Shoe") else "hand_bench_side_arm"][name]["void"] = [list(v) for v in voids]
def cylinder(x, s, collar=True):
    top = [rod((x, s, .295), Z, .006, .021, .0155), rod((x, s, .257), Z, .008, .021, .0155)] if collar else []
    return [rod((x, s, .035), Z, .277, .016, .0125), rod((x, s, .312), Z, .012, .016, .0085), rod((x, s, .035), Z, .008, .013)], top
def kids(key): return C.head(*key, C.holders()[key][0][0])
def of(qs, name): return [q for q in qs if q.key.startswith(name)]

def under():
    m = "hand_bench_under"; bars = [q for q in F.under_table() if q.key == "cross bar"]; rods = [q for q in F.under_table() if q.key == "slide rod"]
    clip = lambda q: box(max(q.lo[0], -KEEL), min(q.hi[0], KEEL), q.lo[1], q.hi[1], q.lo[2], q.hi[2])
    front = {}
    for q in bars:
        if max(abs(q.lo[0]), abs(q.hi[0])) < .42: front.setdefault((round(q.lo[1], 4), q.lo[0] > .3 or (-.3 > q.hi[0] and q.hi[1]-q.lo[1] < .055)and -1), []).append(clip(q))
    groups = [g for g in front.values() if len(g) > 1 or g[0][1][1] > 3.1]                                          # the front bar is drawn deeper than the design's
    for g in groups:                            # the bored bar runs on past its bores
        if len(g) > 2: g += [box(-KEEL, KEEL, 3.444, 3.4565, .265, .295), box(-KEEL, KEEL, 3.4905, 3.504, .265, .295)]
    groups += [[box(-KEEL, KEEL, 3.078, 3.096, .235, .295)]]
    for k in (-1, 1):
        groups += [[box(k*.4025, k*KEEL, 3.078, 3.655, .25, .31)], [box(k*.4025, k*KEEL, 3.935, 4.07, .25, .31)], [box(k*.068, k*.080, 3.096, 3.444, .25, .31)]]
        for s in (3.2136, 3.4236):              # the heel pins' cylinders, each in a clamp on its bracket
            groups += [cylinder(k*.335, s, False)[0], [rod((k*.335, s, .265), Z, .03, .023, .0155)]]
        for x in (.1175, .2875): groups += list(cylinder(k*x, 3.4736))
    groups += [[rod((( q.lo[0]+q.hi[0])/2, q.lo[1], .28), Y, q.hi[1]-q.lo[1], (q.hi[0]-q.lo[0])/2)] for q in rods]
    lift = of(kids(("AR-623", 0, 2)), "lift"); foot = lift[0]; top = .460                                          # 12 short of the design's, so that the spider's arms clear them
    groups += [[solid(foot)], pipe(0, 3.36, foot.hi[2], top, .068, .006), [box(-.09, .09, 3.53, 3.605, .262, .302)], [box(-.03, .03, 3.494, 3.641, .255, .2655)]]
    hoses = [box(-.41, .41, 3.504, 3.63, .235, .3245), box(-.41, .41, 3.0965, 3.1, .2, .31)] + [box(k*.255, k*.4025, 3.10, 3.655, .03, .25) for k in (-1, 1)] + [box(k*.0815, k*.148, 3.10, 3.53, .03, .31) for k in (-1, 1)] + [box(k*.068, k*.148, 3.10, 3.53, .03, .25) for k in (-1, 1)]
    hoses += [box(-KEEL, KEEL, 3.935, 4.07, .23, .3245), box(-KEEL, KEEL, 3.625, 3.6595, .2, .3245)] + [box(k*.38, k*KEEL, 3.0965, 3.655, .245, .315) for k in (-1, 1)]
    hoses += [box(-KEEL, KEEL, 3.4395, 3.504, .25, .3245), box(-KEEL, KEEL, 3.078, 3.1, .228, .31)] + [box(k*.300, k*.365, s-.030, s+.030, .255, .305) for k in (-1, 1) for s in (3.2136, 3.4236)]
    node(m, "Under_Frame", None, (0, 0, 0), groups, hoses)
    for k, n in ((1, "R"), (-1, "L")):
        g = [[box(k*.4755, k*.4875, 3.285, 3.765, .25, .31)], [box(k*.7525, k*SILL, 3.285, 3.765, .25, .31)]]
        for s in (3.3636, 3.6836):
            g += [[box(k*.4755, k*.5635, s-.025, s+.025, .265, .295), box(k*.5965, k*SILL, s-.025, s+.025, .265, .295), box(k*.5635, k*.5965, s-.025, s-.0165, .265, .295), box(k*.5635, k*.5965, s+.0165, s+.025, .265, .295)]] + list(cylinder(k*.58, s))
        node(m, "Under_Shelf_"+n, None, (0, 0, 0), g, [box(k*.4755, k*.7385, 3.285, 3.765, .04, .3245), box(k*.7385, k*SILL, 3.285, 3.765, .245, .3245)])
    # the slides, and every shoe on its rod
    def shoe(name, parent, boxes, x, s, drop, extra=(), **move):
        low = min(b[1][2] for b in boxes) if boxes else move.pop("tip"); bottom = .29-drop
        node(m, name, parent, (x, s, low), ([[b] for b in boxes]+[[rod((x, s, bottom), Z, low-bottom, .008)]]), [*extra, *([whole(boxes)] if boxes else []), *([box(x-.014, x+.014, s-.014, s+.014, low-.012, low)] if name.startswith("Shoe") else [])], dict(z=round(drop, 4), **move))
        if name.startswith("Shoe"): keep(name, grip(boxes[1], boxes[2], boxes[0]))
    for pn, tag, ahead, back in (("AR-621", "621", .074, .016), ("AR-626", "626", .048, .020), ("AR-627", "627", .048, .020)):
        qs = kids((pn, 0, 2)); xs = [-.2, .2] if pn == "AR-621" else [0] if pn == "AR-626" else [.365, -.365]
        for x in xs:
            k = 1 if x >= 0 else -1; n = tag+("" if x == 0 else "_R" if x > 0 else "_L"); s = 3.1156 if tag == "621" else 3.6836
            mine = [solid(q) for q in of(qs, "shoe")]
            if pn == "AR-627" and x < 0: mine = [mirror(b) for b in mine]
            if pn == "AR-621": mine = [b for b in mine if (b[1][0]+b[2][0])*x > 0]
            i, o, long = x-k*.035, x+k*.033, ahead+back
            slide = [rod((i, s-back, .28), Y, long, BARE, .0103), rod((o, s-back, .28), Y, long, .0115, .0063),
                     box(x-k*.0215, x-k*.0145, s-back, s+ahead, .268, .292), box(x+k*.0145, x+k*.0225, s-back, s+ahead, .268, .292), box(i, o, s+.0165, s+ahead, .2925, .298)]
            node(m, "Slide_"+n, "Under_Frame", (x, s, .28), [cylinder(x, s, False)[0], slide], [box(i, o, s-back, s+ahead, .262, .298)], dict(s=C.RIDES[pn]))
            shoe("Shoe_"+n, "Slide_"+n, mine, x, s, C.SINK)
    for q in of(kids(("AR-622", 0, 2)), "stem"):
        x, s = (q.lo[0]+q.hi[0])/2, (q.lo[1]+q.hi[1])/2
        if s < 3.45 and abs(x) > .3: shoe("Pin_622_%s%s" % ("F" if s < 3.3 else "B", "R" if x > 0 else "L"), "Under_Frame", [], x, s, C.SINK, tip=q.hi[2])
    for q in of(kids(("AR-622", 0, 2)), "shoe"):
        x = (q.lo[0]+q.hi[0])/2; low = H-.53-C.CHEEK-C.SINK
        shoe("Block_622_%s%s" % ("O" if abs(x) > .2 else "I", "R" if x > 0 else "L"), "Under_Frame", [box(q.lo[0], q.hi[0], q.lo[1], q.hi[1], low, low+.037)], x, 3.4736, C.SINK, soft=.028)
    for k, n in ((1, "R"), (-1, "L")):
        for s, e in ((3.3636, "F"), (3.6836, "B")):
            mine = [solid(q) if k > 0 else mirror(solid(q)) for q in of(kids(("AR-638", 0, 2)), "shoe") if abs((q.lo[1]+q.hi[1])/2-s) < .04]
            shoe("Shoe_638_%s%s" % (e, n), "Under_Shelf_"+n, mine, k*.58, s, .15)
    # the lift: four more tubes, each a quarter of the way on its parent, the last with the spider
    parent = "Under_Frame"
    for i, w in enumerate((.060, .051, .0425)):
        node(m, "Lift_%d" % (i+2), parent, (0, 3.36, foot.hi[2]), [pipe(0, 3.36, foot.hi[2]+.002, top, w, .006)], (), dict(lift=.25)); parent = "Lift_%d" % (i+2)
    hub = max(q.hi[2] for q in lift[1:]); qs = kids(("AR-623", 0, 2)); hub = of(qs, "spider hub")[0].lo[2]+.0114
    g = [pipe(0, 3.36, foot.hi[2]+.002, top, .034, .006), [solid(of(qs, "spider hub")[0])], [solid(of(qs, "spider cover")[0])], *([solid(q)] for k in ("arm", "eye", "boss") for q in of(qs, "spider "+k))]; pegs = {}
    for q in of(qs, "spider pin"):
        x, s = (q.lo[0]+q.hi[0])/2, (q.lo[1]+q.hi[1])/2
        if abs(x) < .05: pegs[x] = (x, s, q.hi[2])
        else: g += [[rod((x, s, hub+.0111), Z, q.hi[2]-hub-.0111, .0095)]]
    lip = max(of(qs, "shoe"), key=lambda q: q.hi[0]-q.lo[0]); g += [[solid(lip)]]
    node(m, "Spider", parent, (0, 3.36, hub), g, [box(-.102, .102, 3.2666, 3.4536, hub-.0079, hub+.0146)], dict(lift=.25))
    for x, s, _ in pegs.values():
        up = hub+.043; node(m, "Peg_623_"+("R" if x > 0 else "L"), "Spider", (x, s, up), [[rod((x, s, up), Z, .030, .0165)], [rod((x, s, hub-.0065), Z, up-hub+.0065, .0065)]], (), dict(soft=.028))

def slots():
    m = "hand_bench_slots"
    def plate(name, at, x0, x1, s0, s1, holes):
        ss = sorted({s0, s1, *(v for h in holes for v in h[2:])}); g = []
        for a, b in zip(ss, ss[1:]):
            x = x0
            for h in sorted(h for h in holes if h[2] <= a and h[3] >= b): g.append(box(x, h[0], a, b, .353, .365)); x = h[1]
            g.append(box(x, x1, a, b, .353, .365))
        node(m, name, None, at, [g])
        MODELS[m][name]["void"] = [[[h[0], h[2], .35], [h[1], h[3], .37]] for h in holes]
    plate("Cover_Near", (0, 3.5, .353), -.424, .424, 3.056, 3.944, F.SLOTS["near cover"])
    for k, n in ((1, "R"), (-1, "L")): plate("Shelf_"+n, (k*.6025, 3.52, .353), *sorted((k*.442, k*.763)), 3.281, 3.759, [h for h in F.SLOTS["shelf"] if h[0]*k > 0])

# Which box of a head's shoe is the jaw that opens, and which way (x as on the arm its hand uses), metres.
JAWS = {"AR-621": (1, (0, .004, 0)), "AR-629": (0, (-.004, 0, 0)), "AR-627": (0, (-.004, 0, 0)), "AR-638": (0, (-.004, 0, 0)), "AR-639": (0, (0, -.004, 0))}
HEADS = ("AR-621", "AR-629", "AR-640", "AR-624", "AR-627", "AR-638", "AR-639")
SLEEVE, TUBE_A, TUBE_B = (.023, .021), (.02075, .0185), (.01825, .01625)
STEP = .012                                     # the liner's crosshead waits in a step of its bosses
def reach(pn): return abs(C.holders()[pn, 0, 0][0][0][0])+(.025 if pn == "AR-639" else 0)
def long(pn): return reach(pn)/3+.05
def stem_places(pn):
    """(s, height off the arm's middle) of a head's stems, at rest."""
    row = F.ROW.get(pn, 0); ss = F.BOSS.get(pn) or {"AR-629": (3.2036,), "AR-638": (3.5336,)}[pn]
    exact = sorted({round(C.F+p[0][1], 4) for h in C.group(pn, 0, 0) for p in h[2]}) if pn != "AR-639" else list(ss)
    if pn == "AR-624": exact = [round(C.F+v, 4) for v in (5.889, 5.965, 6.171)]
    assert len(exact) == len(ss) and all(abs(a-b) < .002 for a, b in zip(exact, sorted(ss))), (pn, exact, ss)
    return [(s+C.holders()[pn, 0, 0][0][0][1], row) for s in exact]
def side_arm(k, n):
    m = "hand_bench_side_arm"; side = lambda p: p if k > 0 else mirror(p); arm = "Arm_"+n; B = lambda *v: side(box(*v))
    put = lambda name, parent, at, groups, spare=(), move=None: node(m, name+"_"+n, parent, (k*at[0], *at[1:]), [[side(p) for p in g] for g in groups], [side(p) for p in spare], {a: v*k if a == "x" else v for a, v in (move or {}).items()})
    walls = [box(.8465, .905, 2.98, 3.90, Q-.05, Q-.044), box(.8465, .905, 2.98, 3.90, Q+.044, Q+.05)]
    gaps = (3.178, 3.310), (3.5096, 3.5576); at = 2.98
    for a, b in (*gaps, (3.90, 0)): walls += [box(.8465, .8525, at, a, Q-.044, Q+.044), box(.899, .905, at, a, Q-.044, Q+.044)]; at = b
    groups = [walls, [box(.856, .892, 3.164, 3.172, Q-.044, Q+.044)], [box(.856, .892, 3.316, 3.324, Q-.044, Q+.044)]]
    for q in of(F.side_arm(1, Q), "arm carriage"): groups.append([solid(q)])
    groups += [[box(.799, .811, 3.0545, 3.082, Q-.08, Q+.08)]]                                                     # the lug through the leg's slot
    groups += [[rod((.875, 3.17, Q+z), Y, .148, .006)] for z in (-.035, .035)]                                      # the socket bar's clamp slides on these
    groups += [[rod((.875, 3.668, Q+z), Y, .152, .006)] for z in (.072, .118)] + [[box(.86, .89, s, s+.008, Q+.049, Q+.13)] for s in (3.664, 3.816)]
    ribs = [[solid(q)] for name in ("arm rib", "arm valve") for q in of(F.side_arm(1, Q), name)]; lanes = [solid(q) for q in of(F.side_arm(1, Q), "arm hose")]
    def boss(pn, s, row, x0=.8455):            # cheeks, end and a sleeve standing out as far as the stem needs
        up = 1 if row >= 0 else -1; far = .905 if pn == "AR-639" else x0+long(pn); bore = .0165 if pn == "AR-639" else SLEEVE[1]
        g = [[rod((x0, s, Q+row), X, far-x0, SLEEVE[0], bore)]]
        if row: g += [[box(x0, .905, s+a, s+b, *sorted((Q+up*.049, Q+row+up*.025))) for a, b in ((-.025, -.0231), (.0231, .025))]]
        else: g += [[box(x0, .905, s+a, s+b, Q-.03, Q+.03) for a, b in ((-.025, -.0231), (.0231, .025))]]
        return g
    stub = lambda pn, s, row: box(.8455+(STEP if pn == "AR-624" else 0), (.905 if pn == "AR-639" else .8455+(STEP if pn == "AR-624" else 0)+long(pn))+.010, s-.033, s+.033, Q+row-.033, Q+row+.033)      # caps, air stubs, clamp screws
    for pn in HEADS:
        if pn not in ("AR-629", "AR-627"): groups += [g for s, row in stem_places(pn) for g in boss(pn, s, row, .8455+(STEP if pn == "AR-624" else 0))]
    put("Arm", None, (.805, 3.03, Q), groups+ribs, [box(.754, .8645, 2.9595, 3.1005, Q-.14, Q+.14), *lanes, box(.905, .9165, 3.5216, 3.5456, Q, Q+.05), box(.905, .9165, 3.085, 3.1456, Q+.025, Q+.05), box(.905, .9165, 3.085, 3.1456, Q-.05, Q-.025)] + [stub(pn, s, row) for pn in HEADS if pn not in ("AR-629", "AR-627") for s, row in stem_places(pn)] + [box(.8465, .915, s-.03, s+.03, *sorted((Q, Q+row+math.copysign(.026, row)))) for pn in HEADS if pn not in ("AR-629", "AR-627") for s, row in stem_places(pn)], dict(z=1))
    for pn in ("AR-629", "AR-627"):
        (s, row), = stem_places(pn); tag = pn[3:]; pair = (-.035, .035) if tag == "629" else (.072-row, .118-row)
        drop, rise, sides = (.027, .027, ((.8455, .905),)) if tag == "629" else (.105, .025, ((.8455, .8655), (.8845, .905)))      # the taller cheeks leave the rods' way free
        g = boss(pn, s, row)[:1]+[[box(x0, x1, s+a, s+b, Q+row-drop, Q+row+rise) for x0, x1 in sides for a, b in ((-.025, -.0231), (.0231, .025))]]
        g += [[rod((.875, s-.025, Q+row+z), Y, .05, .0088, .0063)] for z in pair]
        if tag == "627": g += [[box(.864, .886, s-.0231, s+.0231, Q+row-.0785, Q+row-.0508)], [box(.864, .886, s-.0231, s+.0231, Q+row-.0332, Q+row-.0228)]]
        put("Boss_"+tag, "Arm_"+n, (.875, s, Q+row), g, [stub(pn, s, row)], dict(s=-.08))
    for pn in HEADS:
        tag = pn[3:]; key = pn, 0, 0; own = C.side_of(key); L = long(pn); places = stem_places(pn); x0 = .8455+(STEP if pn == "AR-624" else 0); s, row = places[0]
        parent = ("Boss_"+tag if tag in ("629", "627") else "Arm")+"_"+n; third = reach(pn)/3
        if pn != "AR-639":
            for t, (r, bore) in (("A", TUBE_A), ("B", TUBE_B)):
                put("Tube%s_%s" % (t, tag), parent, (x0, s, Q+row), [[rod((x0, s_, Q+z), X, L, r, bore)] for s_, z in places], (), dict(x=round(-third, 5))); parent = "Tube%s_%s_%s" % (t, tag, n)
        shoes = [[solid(q, (0, 0, Q)) for q in C.shoe_boxes(h, pn, (0, 0, -C.arm_height(pn)))] for h in C.group(pn, 0, 0)]
        shoes = [[moved(b if own > 0 else mirror(b), (C.holders()[key][0][0][0]*own, C.holders()[key][0][0][1], 0)) for b in q] for q in shoes]
        tip = lambda x, l: [[rod((x, s_, Q+z), X, l, .016)] for s_, z in places]
        body, jaws = [], []
        if pn == "AR-624":
            for j, q in enumerate(shoes[:2]): jaws.append(("Jaw_624_"+"FB"[j], [moved(b, (0, (-.035, .035)[j], 0)) for b in q], (0, (.035, -.035)[j], 0)))
            pegs = [q for q in C.shoe_boxes(C.group(pn, 0, 0)[2], pn)]; a = pegs[0]; px = .845; pz = Q+places[1][1]+(a.lo[2]+a.hi[2])/2-H+.12
            body += [[rod((.815, places[1][0], pz), X, .031, .0075)]] + [[box(.8453, .857, s_-.032, s_+.032, Q+z-.025, Q+z+.025)] for s_, z in (places[0], places[2])]
            body += [[rod((.857, s_, Q+z), X, L-.012, .016)] for s_, z in (places[0], places[2])] + [[rod((.8455, places[1][0], Q+row), X, L, .016)]]
        elif pn == "AR-640":
            q = shoes[0]; low, wall, fixed, slant = q[0], q[1], q[2:5], q[5:7]; z0, z1 = low[1][2], low[2][2]; a, b = 3.2476, 3.3946; X1 = low[2][0]
            jaws.append(("Catch_640", [box(wall[1][0], wall[2][0], a, b, z1, wall[2][2]), *slant], None)); body += [[box(low[1][0], X1-.0155, low[1][1], low[2][1], z0, z1), box(X1-.0155, X1, low[1][1], a-.002, z0, z1), box(X1-.0155, X1, b+.002, low[2][1], z0, z1)], *[[b_] for b_ in fixed]]
            body += tip(.845, L)
        else:
            i, way = JAWS[pn]
            if pn == "AR-639": shoes = [[*q[:2], ("box", (q[2][1][0], 3.744, q[2][1][2]), q[2][2])] for q in shoes]
            for j, q in enumerate(shoes): jaws.append(("Jaw_"+tag+("" if len(shoes) == 1 else "_"+"DU"[j]), [moved(q[i], way)], tuple(-v for v in way)))
            if pn in ("AR-621", "AR-639"):      # this jaw leaves its body when it opens: two pins 8 thick on it run in rings between the body's three pieces
                for (name, q_, way_), q in zip(jaws, shoes):
                    b = q[2]; up = 1 if way[1] > 0 else -1; mid, x_ = (b[1][2]+b[2][2])/2, (b[1][0]+b[2][0])/2; s0, s1 = b[1][1], b[2][1]; face = q_[0][1][1] if up > 0 else q_[0][2][1]
                    cut = [b[1][2], mid-.0185, mid-.0065, mid+.0065, mid+.0185, b[2][2]]; plate = [box(b[1][0], b[2][0], s0, s1, cut[j], cut[j+1]) for j in (0, 2, 4)] + [rod((x_, s0, mid+d), Y, s1-s0, .0061, .0045) for d in (-.0125, .0125)]
                    q_ += [rod((x_, face+.001*up, mid+d), (0, -up, 0), .021, .004) for d in (-.0125, .0125)]; body += [plate, [q[1-i]]]
            else: body += [[b] for q in shoes for b_i, b in enumerate(q) if b_i != i]
            if pn == "AR-639": x1 = max(b[2][0] for q in shoes for b in q); bar = C.F+6.53; body += [[box(x1, x1+.025, bar-.02, bar+.02, Q+row-.275, Q+row+.275)], [box(x1, x1+.025, s-.025, bar-.02, Q+row-.025, Q+row+.025)], [rod((x1+.025, s, Q+row), X, reach(pn)-.025+.06, .016)]]
            else: body += tip(.845, L)
        castings, voids = [], []
        if pn == "AR-640": castings, voids = [whole([low, *fixed])], [room([box(*sorted((low[1][0]+.012, wall[1][0])), 3.1736, 3.4676, z1, wall[2][2])])]
        elif pn != "AR-624":
            for q in shoes: castings.append(whole([b for j, b in enumerate(q[:3]) if j != i])); voids.append(grip(*q[:3]))
        d = -third if pn != "AR-639" else -(reach(pn)-.025)
        put("Head_"+tag, parent, (.845, s, Q+row), body, castings, dict(x=round(d, 5)))
        if voids: keep("Head_%s_%s" % (tag, n), *voids)
        for name, q, way in jaws:
            c = [sum(v)/2 for v in zip(*room(q))]
            if name == "Catch_640": c = [low[2][0]-.006, (a+b)/2, (z0+z1)/2]
            put(name, "Head_%s_%s" % (tag, n), c, [[p] for p in q], [box(c[0]-.0085, c[0]+.0085, a, b, z0-.002, z1+.004)] if name == "Catch_640" else [whole(q[:3])], dict(shut=[round(v*(k if i_ == 0 else 1), 4) for i_, v in enumerate(way)]) if way else dict(turn=["s", 90*k]))
            if pn == "AR-624": keep(name+"_"+n, grip(q[1], q[2], q[0]))

    links = [box(x, x+.002, 3.0455, 3.0540, .52, 2.42) for x in (.7985, .8095)] + [box(.8004, .8096, 3.0467, 3.0528, .5295+i*PITCH-.003, .5295+i*PITCH+.003) for i in range(99)]
    put("Chain", None, (.805, 3.05, .52), [links], (), dict(pitch=PITCH))

PITCH = .01905                                  # the arm's chain: its pattern repeats, so the game slides it by this much at most
under(); slots(); side_arm(1, "R"); side_arm(-1, "L")
LIMITS = {"hand_bench_under": [5000, 36000, 2200], "hand_bench_slots": [100, 3500, 250], "hand_bench_side_arm": [15000, 70000, 3000]}
MOST = dict(Under_Frame=12000, Under_Shelf=2500, Slide=1300, Shoe=500, Pin=250, Block=350, Lift=250, Spider=5000, Peg=450, Cover=2200, Shelf=700, Arm=12000, Boss=1600, Tube=900, Head=2200, Jaw=900, Catch=900, Chain=1700)      # triangles per node
def most(n): return next(v for k, v in MOST.items() if n.startswith(k))
def long_one(g):
    """Rooms of tubes and rods that slide in each other: these want their whole length."""
    lo, hi = room(g); return max(b-a for a, b in zip(lo, hi)) > .1 and (all(p[0] == "rod" for p in g) or len(g) == 4 and all(p[0] == "box" and .0055 < min(p[2][i]-p[1][i] for i in range(3)) < .0065 for p in g))
def spec():
    out = {}
    for m, ns in MODELS.items():
        out[m] = dict(limits=LIMITS[m], nodes={n: dict(parent=d["parent"], at=d["at"], rooms=[room(g) for g in d["groups"]], spare=d["spare"], most=most(n), full=[i for i, g in enumerate(d["groups"]) if long_one(g)], **({"move": d["move"]} if d["move"] else {})) for n, d in ns.items()}, empties={},
                      void={n: [[[round(v+.0005, 4) for v in lo], [round(v-.0005, 4) for v in hi]] for lo, hi in d["void"]] for n, d in ns.items() if d.get("void")})
    return out
# What each holder must touch when its part is home, on the left hand: [nodes, point, way its face looks]. The right hand is the mirror image.
UNDER = {"AR-621": ["Shoe_621_L", "Shoe_621_R"], "AR-626": ["Shoe_626"], "AR-627": ["Shoe_627_R"], "AR-638": ["Shoe_638_FR", "Shoe_638_BR"],
         "AR-622": ["Pin_622_FL", "Pin_622_BL", "Pin_622_FR", "Pin_622_BR", "Block_622_IL", "Block_622_OR"], "AR-623": ["Spider", "Peg_623_L"]}
def pads():
    out = {}
    for pn in ("AR-621", "AR-622", "AR-623", "AR-626", "AR-627", "AR-638", *HEADS[1:5], "AR-639"):
        for way, name in ((2, "under"), (0, "side")):
            got = [[*(round(v, 5) for v in C.mast_point(p[0])), *p[1]] for h in C.group(pn, 0, way) for p in h[0]]
            if got: out[pn+" "+name] = dict(arm=None if way else ("R" if C.side_of((pn, 0, 0)) > 0 else "L"), nodes=UNDER[pn] if way else None, at=got)
    return out
def paths():
    """Every side head's way from where it waits to its part and back, on its own arm: x and s off home, height off arm_works, open."""
    return {k[0]: [[[round(abs(p[0])+(.025 if k[0] == "AR-639" and i == 0 else 0), 5), p[1], round(p[2], 5), p[3]] for i, p in enumerate(way)] for way in v] for k, v in C.holders().items() if k[2] == 0}
def heights(): return {pn: round(C.arm_height(pn), 4) for pn in HEADS}
def loads():
    """The slides, bars, arm stems and chains by a short sum each: 120 MPa and 2 mm are the limits. N, m, MPa."""
    E_, said = F.E, []; kg = {p.pn: C.kit.weight(p, 1500) for p in C.palm.SUB.pieces if "%s under" % p.pn in PAD_KEYS or p.pn in HEADS}
    def say(what, stress, give): said.append("%s %.0f MPa %.2f mm" % (what, stress, give*1000)); assert stress < F.STRESS and give < F.SAG, said[-1]
    tube = lambda d, i: math.pi*(d**4-i**4)/64
    # slide: half the plate's weight and a 100 N push along it, 0.40 above the rods, taken as a couple by both rods over 0.348
    i1, i2, span = tube(.020, .016), tube(.012, .006), .348; w = 9.81*kg["AR-621"]/2; share = i1/(i1+i2); M = 100*.40/2+w*span/4
    say("slide tube", M*share*.010/i1/1e6, w*span**3/(48*E_*(i1+i2))); say("slide rod", M*(1-share)*.006/i2/1e6, 100*.40*span/(12*E_*(i1+i2))*.40)
    # front bar 18 x 60: the lift with its part, both shoes' halves, and 200 N leant on the lift's top 1.17 over the bars, 0.387 apart
    i, f = .018*.060**3/12, (46+kg["AR-623"])*9.81/2+200*1.17/.387+w; say("front bar", f*.83/4*.030/i/1e6, f*.83**3/(48*E_*i))
    i = .027*.030**3/12; f = (46+kg["AR-623"])*9.81/2+200*1.17/.387; say("bored bar", f*.34/2*.015/i/1e6, f/2*.34*(3*.83**2-4*.34**2)/(24*E_*i))
    # lift: each tube alone carries the 200 N at the top
    say("lift tube", F.Beam(.068, .068, .006).bend(200*.30), 200*.30**3/(3*E_*F.RAM.i))
    # side stems: three tubes in one, 50 N at the jaw and half the part's weight on one of them
    for pn in ("AR-629", "AR-640", "AR-627"):
        third, load = reach(pn)/3, 50+9.81*kg[pn]/len(stem_places(pn)); give = slope = 0
        for n, i, r in ((0, tube(.0415, .037), .02075), (1, tube(.0365, .0325), .01825), (2, tube(.032, 0), .016)):
            arm = reach(pn)-n*third; m1, m0 = load*arm, load*(arm-third)
            slope_ = (m1+m0)/2*third/(E_*i); give += slope_*(arm-third/2); stress = m1*r/i/1e6; slope = max(slope, stress)
        say("stem "+pn, slope, give)
    foot = (200+9.81*kg["AR-639"])*(C.F+6.53-F.BOSS["AR-639"][0]); say("guard's foot, 25 x 50", foot*6/(.025*.050**2)/1e6, 0)
    # arm at the window for the socket bar's clamp: two flanges of 60 x 6 and what is left of the sides
    hung = 24+F.SIDE_ARM.mass(.92); m = (200+9.81*kg["AR-639"])*(3.834-3.20); i = 2*.0585*.006*.047**2; say("arm at its window", m*.05/i/1e6, m*.13*.63/(E_*i))
    pull = 9.81*hung+200; said.append("arm %.0f kg, chain pulls %.0f N of 8900, %.0f times" % (hung, pull, 8900/pull)); say("chain's lug, 10 x 27", pull/(.010*.027)/1e6+pull*.0135*6/(.010*.027**2)/1e6, 0)
    bolts = 200*1.17/.387/2+300; said.append("M12 in shear %.0f N of 10100" % bolts)
    print("Loads: "+", ".join(said)); print({k: round(v, 1) for k, v in kg.items()})
PAD_KEYS = {"%s under" % k for k in UNDER}
if __name__ == "__main__":
    loads()
    text = json.dumps(dict(arm_waits=Q, arm_works=heights(), sink=C.SINK, lift=C.DOWN, over=.24, pads=pads(), paths=paths(), **spec()), separators=(", ", ": "))
    for m in MODELS.values():
        for n in m: text = text.replace('"%s": {"parent"' % n, '\n"%s": {"parent"' % n)
    for m in MODELS: text = text.replace('"%s"' % m, '\n"%s"' % m)
    for k in ('"pads"', '"paths"', '"AR-6'): text = text.replace(k, "\n"+k)
    (HERE/"spec_palm.json").write_text(text.replace('"void"', '\n"void"')+"\n")
    print("spec_palm.json: %d nodes, %d rooms" % (sum(map(len, MODELS.values())), sum(len(d["groups"]) for m in MODELS.values() for d in m.values())))
