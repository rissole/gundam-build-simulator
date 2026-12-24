"""F6: sums for the deep parts hall and the armour's places (F6-storage.md).

    python3 design/game/handoff/swarm/F6-storage.py room|depth|moves|legs|walks|sight|trips|floor|islands|svg|all

Reads the generated layout, the part lists and models through F3-space.py and F5-storage.py; writes only
F6-plan.svg (svg, all). World metres: x east, z toward the gantry, y up. One column is 0.8 m of shelf.
Nothing here runs the game: walks and trips are coarse boxes.
"""
import heapq
import importlib.util
import math
import sys
from collections import OrderedDict
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("f5", HERE / "F5-storage.py")
f5 = importlib.util.module_from_spec(spec); spec.loader.exec_module(f5)
f3, HALL, LAYOUT, zones = f5.f3, f5.HALL, f5.LAYOUT, f5.zones
UNITS, W = f3.UNITS, f3.W
AISLE = {s["n"]: s for s in HALL["sections"]}
MOUTH, WALL = HALL["hall"]["z1"], HALL["hall"]["z0"]       # front of the shelving; the wall behind it
COL, UNIT, BACK = .8, .6, 3                                # a column, a shelf's depth, whole columns on an end wall
DEEP = 16                                                  # more columns on each side of every aisle
END = lambda deep: round(WALL-COL*deep, 2)                 # inner face of the new back wall
GROWTH = 1.3

# --------------------------------------------------------------- columns needed
# F5's count with three changes: L1's last two tall parts have end bays already; the leg parts F3 put on the
# floor that hands can carry (LG-452, 503, 510, 506-B) lie in two long bays of three columns; the core's round
# pressure door (0.94 m across at most) takes a panel rack.
NEW = OrderedDict(f5.need())
NEW["left_leg"] += -2+6
NEW["core"] += 2
# User, 2026-12-25: the chest is about 3.8 m deep again and the backpack much bigger and taller. Packet T1 settles the sizes;
# until then: the chest's shelves and armour grow with its outer surface; the backpack is taken as 3.4 x 1.6 x 4.2 m
# (was 2.4 x 1.0 x 2.8), its armour growing with the surface and its shelves by half (bigger pieces, not as many more).
skin = lambda a, b, c: 2*(a*b+b*c+a*c)
CHEST, PACK = (4.80, 3.8, 4.32), (3.4, 1.6, 4.2)
CHEST_UP, PACK_UP = skin(*CHEST)/skin(4.80, 2.85, 4.32), skin(*PACK)/skin(2.4, 1.0, 2.8)
NEW["chest"] = math.ceil(NEW["chest"]*CHEST_UP); NEW["backpack"] = math.ceil(NEW["backpack"]*1.5)
DRIVES = 17                                                # knee cylinders and engines (L4, L5), built on the workbenches
NEED = OrderedDict(drives=DRIVES, legs=NEW["left_leg"]+NEW["right_leg"]-DRIVES, core=NEW["core"], chest=NEW["chest"], backpack=NEW["backpack"], arms=NEW["left_arm"]+NEW["right_arm"], head=NEW["head"])
# Prototype stock each section replaces when its own parts are made: aisle -> columns.
GOES = dict(chest={5: 1}, backpack={5: 2}, arms={6: 12}, head={6: 9})
# Where each section goes, first choice first.
HOME = dict(drives=[1], legs=[5], core=[3], chest=[3, 4], backpack=[4, 6, 5], arms=[2, 1, 6], head=[6])


def back_used(n): return sum(f5.width(c) for c in HALL["columns"] if c["section"] == AISLE[n]["id"] and c["face"] == "back")


def free_now(): return {n: f3.hall_use()[s["id"]]["free"] for n, s in AISLE.items()}


def homes(deep, factor):
    """Columns of each section in each aisle, in build order; what found no place."""
    free = {n: k+2*deep for n, k in free_now().items()}       # the end wall moves back whole, so it adds nothing
    out, left = OrderedDict(), {}
    for s, k in NEED.items():
        k = math.ceil(factor*k)
        for n, gone in GOES.get(s, {}).items(): free[n] += gone
        out[s] = {}
        for n in HOME[s]:
            take = min(k, free[n]); free[n] -= take; k -= take
            if take: out[s][n] = take
        left[s] = k
    return out, left, free


def room():
    now = sum(free_now().values()); add = 2*DEEP*len(AISLE)
    print(f"ROOM  columns: {now} free today + {add} new ({DEEP} more on each side of {len(AISLE)} aisles) = {now+add}")
    print("  section    needs  +30%   running total (less prototypes gone)  +30%   room then   homes: aisle x columns, at +30%")
    total, plus = 0, 0
    nominal, high = homes(DEEP, 1), homes(DEEP, GROWTH)
    for s, k in NEED.items():
        gone = sum(GOES.get(s, {}).values()); h = math.ceil(GROWTH*k)
        total += k-gone; plus += h-gone
        text = lambda r: ", ".join(f"{n}x{v}" for n, v in r[0][s].items())+(f" SHORT {r[1][s]}" if r[1][s] else "")
        print(f"  {s:9} {k:5} {h:5}   {total:5} {plus:36}   {now+add:5}       {text(nominal)}  |  {text(high)}")
    print("  spare columns by aisle at the end:", nominal[2], "; at +30%:", high[2])


def depth():
    print("DEPTH  new columns on each side of every aisle -> room, and what finds no place in its own aisles at +30%")
    for d in range(9, 18):
        r = homes(d, GROWTH); short = {s: k for s, k in r[1].items() if k}
        print(f"  {d:2} ({COL*d:.1f} m): {sum(free_now().values())+12*d} columns; short: {short or 'nothing'}; spare {sum(r[2].values())}")
    storey = 6*f3.AISLE_COLUMNS; net = sum(math.ceil(GROWTH*k) for k in NEED.values())-sum(sum(g.values()) for g in GOES.values())
    print(f"  an upper storey over the whole hall instead: {storey} columns before its stair is cut in, with today's free {storey+sum(free_now().values())}, against {sum(NEED.values())-24} ({net} at +30%)")


# ----------------------------------------------------- positions in a deep aisle
def deep_columns(n):
    """The new side columns, nearest the mouth first: (side, k, x0, x1, z0, z1)."""
    a, out = AISLE[n], []
    z = MOUTH-9*COL
    for k in range(DEEP):
        z1 = round(z-k*COL, 2); z0 = round(z1-COL, 2)
        out.append(("east", k, a["x1"], round(a["x1"]+UNIT, 2), z0, z1)); out.append(("west", k, round(a["x0"]-UNIT, 2), a["x0"], z0, z1))
    return out


def moves():
    print(f"MOVES  the wall behind the hall opens from z {WALL} to {END(DEEP)}: aisles {MOUTH-WALL-UNIT:.1f} -> {MOUTH-END(DEEP)-UNIT:.1f} m; only the bins on today's back walls move")
    total = 0
    for n in sorted(AISLE):
        a = AISLE[n]; at = MOUTH-9*COL
        for c in [c for c in HALL["columns"] if c["section"] == a["id"] and c["face"] == "back"]:
            w = f5.width(c)*COL; total += 1
            print(f"  aisle {n}: {c['type']} {'/'.join(f for f in c['families'] if f):40} -> east side x {a['x1']}..{a['x1']+UNIT:.2f}, z {at-w:.2f}..{at:.2f}")
            at = round(at-w, 2)
    print("  columns that move:", total, "of", len(HALL["columns"]))


# Bays by aisle and side, nearest the mouth first: (packet, module, families). L4 and L5 are built on the workbenches,
# so they take aisle 1; the rest of the leg stays in its own aisle.
LEG_BAYS = {
    (1, "west"): [("L4", "L", ["LG-341", "LG-343"]), ("L4", "L", ["LG-346-A", "LG-346-B"]), ("L4", "L", ["LG-353", None]), ("L4", "s", ["LG-340", "LG-345-A", "LG-345-B"]),
                  ("L4", "c", ["LG-342", "LG-344", "LG-347", "LG-348", "LG-349", "LG-350", "LG-351", "LG-352", "LG-354", "LG-P95280", "LG-K95", None]),
                  ("L5", "L", ["LG-451", "LG-455-B"]), ("L5", "P", ["LG-441"]), ("L5", "s", ["LG-450", "LG-453", "LG-455-A"])],
    (1, "east"): [("moved", "L", ["FA-105", "FA-401-L"]), ("L5", "L", ["LG-452", None]), ("L5", "c", ["LG-454", "LG-506-A"])],
    (5, "west"): [("L3", "L", ["LG-444", None]), ("L6", "long", ["LG-503-L", "LG-510"]), ("L6", "long", ["LG-506-B", None])],
}


def bays():
    out = []
    for (n, side), rows in LEG_BAYS.items():
        a = AISLE[n]; z = MOUTH-9*COL; x = (round(a["x0"]-UNIT, 2), a["x0"]) if side == "west" else (a["x1"], round(a["x1"]+UNIT, 2))
        for packet, kind, fams in rows:
            w = {"L": 2, "P": 2, "long": 3}.get(kind, 1)*COL
            out.append((n, side, packet, kind, x, round(z-w, 2), round(z, 2), fams)); z = round(z-w, 2)
    return out


def legs():
    print("LEGS  first new bays, from the old wall line back")
    parts = f3.leg_remaining(f3.glb_sizes()); listed = {f for b in bays() for f in b[7] if f}
    for n, side, packet, kind, x, z0, z1, fams in bays():
        print(f"  aisle {n} {side} {packet:6}{kind:5} x {x[0]}..{x[1]}, z {z0}..{z1}  {', '.join(f or '(free)' for f in fams)}")
    for p in ("L4", "L5"):
        print(f"  {p} parts with no place here:", sorted({f for fams in parts[p][0].values() for f in fams}-listed) or "none")
    print("  end of the longest run z %.2f; the end wall's shelves start at %.2f" % (min(b[5] for b in bays()), END(DEEP)+UNIT))
    print("  columns used by L4 and L5: %d (planned %d)" % (sum(round((b[6]-b[5])/COL) for b in bays() if b[2] in ("L4", "L5")), DRIVES))


# ------------------------------------------------------------------------ walks
STEP = .2


def grid(deep):
    """Free cells of the walk plan with a 0.27 m player; deep: the hall as designed."""
    rects = []
    for uid, u in UNITS.items():
        if uid != "parts_hall": rects += u.rects
    for u in HALL["units"]:
        if deep and u["id"].endswith("_back"): rects.append((u["x0"], u["x1"], END(DEEP), END(DEEP)+UNIT)); continue
        rects.append((u["x0"], u["x1"], END(DEEP) if deep else u["z0"], u["z1"]))
    for c in HALL["end_bays"]+[HALL["fasteners"]]: rects.append((c["x0"], c["x1"], c["z0"], c["z1"]))
    i = zones.INTERIOR; back = END(DEEP) if deep else WALL
    rects += [(i[0]-1, HALL["hall"]["x0"], back-1, WALL), (HALL["hall"]["x1"], i[1]+1, back-1, WALL), (i[0]-1, i[1]+1, back-1, back)]
    R = .27; blocked = set()
    for a, b, c, d in rects:
        for p in range(math.ceil((a-R)/STEP), math.floor((b+R)/STEP)+1):
            for q in range(math.ceil((c-R)/STEP), math.floor((d+R)/STEP)+1): blocked.add((p, q))
    return blocked, (i[0], i[1], back, i[3])


def reach(start, blocked, box):
    s = (round(start[0]/STEP), round(start[1]/STEP))
    s = min(((p, q) for p in range(s[0]-8, s[0]+9) for q in range(s[1]-8, s[1]+9) if (p, q) not in blocked), key=lambda c: math.dist(c, s))
    dist, heap = {s: 0}, [(0, s)]
    hops = [(a, b, math.hypot(a, b)) for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2) if (a, b) != (0, 0) and math.gcd(a, b) == 1]
    while heap:
        d, c = heapq.heappop(heap)
        if d > dist[c]: continue
        for a, b, k in hops:
            n = (c[0]+a, c[1]+b)
            if n in blocked or (abs(a)+abs(b) == 3 and (c[0]+round(a/2+1e-9), c[1]+round(b/2+1e-9)) in blocked): continue
            if not (box[0] < n[0]*STEP < box[1] and box[2] < n[1]*STEP < box[3]): continue
            if d+k < dist.get(n, 1e9): dist[n] = d+k; heapq.heappush(heap, (d+k, n))
    return dist


STATIONS = OrderedDict(drives=("workbenches", (20.6, 2.95)), legs=("leg rig", (10.6, 14.5)), core=("module rig", (3.25, 11)), chest=("module rig", (3.25, 11)), backpack=("module rig", (3.25, 11)), arms=("limb bay", (11, 9.6)), head=("module rig", (3.25, 11)))


def spots():
    """The floor in front of every column each section uses, nominal count, nearest the mouth first."""
    taken = {n: back_used(n) for n in AISLE}; out = OrderedDict()
    for s, use in homes(DEEP, 1)[0].items():
        out[s] = []
        for n, k in use.items():
            a = AISLE[n]; cells = deep_columns(n)
            if s in ("arms", "head") and n == 6:      # the prototype's own columns in the front half
                cells = [("east", j, 0, 0, MOUTH-COL*(j//2+1), MOUTH-COL*(j//2)) for j in range(18)]
                free = 0 if s == "head" else 9
                cells = cells[free:]+deep_columns(n)
            else: cells = cells[taken[n]:]; taken[n] += k
            for side, _, _, _, z0, z1 in (cells+cells[-1:]*k)[:k]:
                out[s].append((a["x1"]-.4 if side == "east" else a["x0"]+.4, (z0+z1)/2))
    return out


def walks():
    deep, today = grid(True), grid(False)
    print("WALKS  one way, metres (2.8 m/s walking, 4.5 running), from the build place to the section's own shelves")
    at = lambda d, p: min((d.get((round(p[0]/STEP)+i, round(p[1]/STEP)+j), 1e9) for i in (-1, 0, 1) for j in (-1, 0, 1)))*STEP
    cache = {}
    for s, pts in spots().items():
        name, xz = STATIONS[s]
        if xz not in cache: cache[xz] = (reach(xz, *deep), reach(xz, *today))
        d = [at(cache[xz][0], p) for p in pts]
        front = [at(cache[xz][1], (AISLE[n]["cx"], MOUTH-3.6)) for n in HOME[s][:1]]
        # Upper storey: to a stair beside the hall's east end, 5.5 m of treads, then level to the same bin's place above.
        foot = at(cache[xz][1], (12.65, .5)); up = [foot+5.5+(12.65-p[0])+abs((p[1]+8.25)*.6) for p in pts]
        print(f"  {s:9} {name:10}: mean {sum(d)/len(d):4.1f}, farthest {max(d):4.1f}; the middle of the same aisle today {front[0]:4.1f}; on an upper storey about {sum(up)/len(up):4.1f}")
    d = reach((20.6, 2.95), *deep)
    far = [at(d, (AISLE[5]["x0"]+.4, MOUTH-9*COL-COL*(k+.5))) for k in range(8)]
    print(f"  L4 in the legs' own aisle instead: {min(far):.1f} to {max(far):.1f} from the workbenches")
    wide = min(a["x1"]-a["x0"] for a in HALL["sections"]); print(f"  narrowest walkway in the new half: {wide:.2f} m; the hall stays one island, so no layout count rises")


def sight():
    """From where a standing eye reads the second header (at the old wall line) under the first one."""
    lo, hi = HALL["header"]; eye = f3.EYE; z2 = round(MOUTH-9*COL-.04, 2)
    ok = []
    for k in range(1, 200):
        z = MOUTH+.1*k; under = eye+(lo-eye)*(z-z2)/(z-MOUTH)      # ray under the first header's lower edge
        if under >= lo+.33+.1: ok.append(z)                        # clears the title line's top
    print(f"SIGHT  second header at z {z2} (where the new half starts): its title shows whole under the first header from the aisle itself out to z {max(ok):.1f} ({max(ok)-MOUTH:.1f} m in front of the shelving)" if ok else "SIGHT none")


# ------------------------------------------------------------------ crane trips
DECK = .80


def deck_box(task, ride):
    """The ride platform with a standing rider, from the load's origin (service_crane.gd, crane_route.gd: beam over the lifting points)."""
    pts = task["points"]; side, off = ride["side"], ride["offset"]
    x = sum(p[0] for p in pts)/len(pts)+side[0]*off; z = sum(p[2] for p in pts)/len(pts)+side[2]*off
    y = max(p[1] for p in pts)+task["clearance"]+ride["deck_y"]
    return (x-DECK, x+DECK, y-.12, y+1.9, z-DECK, z+DECK)


HAND = lambda x: dict(side=[x, 0, 0], offset=3.15, deck_y=-1.72)
SHELL = lambda x: dict(points=[[x*.18, .727, -.52], [x*.18, .727, .58]], clearance=.6)
FAR = lambda x: dict(side=[x, 0, 0], offset=4.15, deck_y=-1.72)
HIGH = dict(points=[[-.49, .95, 0], [.49, .95, 0]], clearance=1.4)
# Tops of the shelving, as (load, place, box from the origin, seat at the leg rig, platform, what the crane grips, crossing height).
TOPS = OrderedDict([
    ("outer shell", ((-8.05, 2.9, -2.75), (-.45, .45, -.75, .80, -1.5, 1.5), (13.47, 1.98, 12.52), HAND(-1), SHELL(-1), 7.1)),
    ("engine cradle LG-440", ((-8.05, 2.82, -6.0), (-.66, .66, -.66, .95, -1.15, 1.15), (14.1, 4.37, 12.74), FAR(-1), HIGH, 7.7)),
    ("inner shell", ((-4.0, 2.9, -2.75), (-.45, .45, -.75, .80, -1.5, 1.5), (14.73, 1.98, 12.52), HAND(1), SHELL(1), 7.1)),
    ("front plates LG-400, both legs", ((-4.0, 2.4, -6.0), (-.84, .84, -.2, .75, -1.48, 1.48), None, None, None, 0)),
    ("R inner shell", ((4.1, 2.9, -2.75), (-.45, .45, -.75, .80, -1.5, 1.5), (13.47, 1.98, 12.52), HAND(-1), SHELL(-1), 7.7)),
    ("shrouds LG-420, both legs", ((4.1, 2.75, -6.05), (-.93, .93, -.5, 1.45, -1.46, 1.46), (14.1, 4.4, 12.6), FAR(-1), dict(points=[[-.49, .5, 0], [.49, .5, 0]], clearance=1.4), 7.7)),
    ("R outer shell", ((8.15, 2.9, -2.75), (-.45, .45, -.75, .80, -1.5, 1.5), (14.73, 1.98, 12.52), HAND(1), SHELL(1), 7.7)),
    ("R engine cradle", ((8.15, 2.82, -6.0), (-.66, .66, -.66, .95, -1.15, 1.15), (14.1, 4.37, 12.74), FAR(1), HIGH, 7.7)),
])
# The front thigh plates (LG-200, 2.15 wide, 2.78 tall) stand upright on one frame closed up to the crane column's foot.
THIGH = OrderedDict([("L", (21.84, 1.6, 19.9)), ("R", (24.0, 1.6, 19.9))])
THIGH_BOX = (-1.075, 1.075, -1.4, 1.4, -.5, .5)


def placed(p, b): return tuple(p[i//2]+b[i] for i in range(6))


def trips():
    print("TRIPS  closest thing to the load and to its platform (coarse boxes; negative is overlap), landing at the rig left out")
    low = min(min(q[2] for q in t["route_positions"]) for t in LAYOUT["crane"]["tasks"].values() if t.get("route_positions"))
    print(f"  northernmost point any crane trip reaches today: z {low:.2f}; the wall is at {WALL}, so none flies over the new half")
    fixed = f3.solids(("inner_shell", "outer_shell"))
    stock = {k: placed(v[0], v[1]) for k, v in TOPS.items()}
    names = list(stock)
    for i, a in enumerate(names):
        for b in names[i+1:]:
            g = f3.distance(stock[a], stock[b])
            if g < .15: print(f"  on the shelving: {a} | {b} {g:.2f}")
    for k, (src, box, seat, ride, grip, high) in TOPS.items():
        if seat is None: continue
        things = fixed+[(n, q) for n, q in stock.items() if n != k]
        over = [seat[0], high, seat[2]]; line = [list(src), [src[0], high, src[2]], over, [seat[0], max(seat[1]+1.2, 5.6), seat[2]]]
        out = []
        for label, b in (("load", box), ("platform", deck_box(grip, ride))):
            near = {u: g for u, g in f3.sweep(line, [b], things).items() if not (label == "load" and u == "parts_hall")}
            u, (g, at) = min(near.items(), key=lambda i: i[1][0]) if near else ("nothing within 1.2 m", (9, None))
            out.append(f"{label} {u} {g:.2f} at {at}" if near else f"{label} {u}")
        print(f"  {k:28} {math.dist(src[::2], seat[::2]):4.1f} m: "+"; ".join(out))
    for side, p in THIGH.items():
        q = placed(p, THIGH_BOX); rect = (q[0], q[1], q[4], q[5])
        near = sorted((min(zones.gap(rect, r) for r in u.rects), uid) for uid, u in UNITS.items())[:3]
        hip = W["robot"]["hips"][0 if side == "L" else 1]
        line = [list(p), [p[0], 17.3, p[2]], [hip, 17.3, 23.6]]
        s = sorted(f3.sweep(line, [THIGH_BOX], f3.solids(())).items(), key=lambda i: i[1][0])[:3]
        print(f"  LG-200 {side} upright at x {q[0]:.2f}..{q[1]:.2f}, z {q[4]:.2f}..{q[5]:.2f}, top {q[3]:.2f}: "+", ".join(f"{u} {g:.2f}" for g, u in near)+f"; {math.dist(p[::2], (hip, 25)):.1f} m to its hip; carry: "+("; ".join(f"{u} {g:.2f} at {at}" for u, (g, at) in s) or "nothing within 1.2 m"))
    print("  walkway behind the thigh plates to the zone's edge %.2f m, to the parked leg rig %.2f m" % (21.2-20.4+0, 19.4-18.5))


# ------------------------------------------------------------ floor for armour
# Rows for armour standing on edge, 1.2 m deep: (section, rect, what stands there today). 80% of a row is usable.
# The crane's runways are at x -12.5 and 25.3, so no row's centre lies past -11.5 or 24.3.
ROWS = [
    ("torso", (-12.1, -10.9, 24.4, 35.85), "chest_store"), ("torso", (-4.55, -3.35, 30.4, 38.1), "chest_store"), ("torso", (-1.2, .3, 26.6, 38.1), ""), ("torso", (1.95, 4.35, 26.6, 38.1), ""),
    ("arms", (13.5, 14.7, -8.85, .2), "arm_cassette"), ("arms", (16.95, 18.15, -8.85, .2), "arm_cassette"), ("arms", (22.6, 23.8, -8.85, .2), "right_arm_store"),
    ("right thigh", (-8.75, -7.5, 1.85, 4.6), ""), ("pauldrons", (-11.35, -10.15, 1.25, 7.8), ""), ("pauldrons", (-8.75, -7.55, 5.35, 7.98), "pauldron_stores"), ("pauldrons", (19.2, 25.85, 8.4, 9.4), ""),
    ("head", (-5.3, -4.1, 5.5, 15.7), "head stores, pauldron stand"),
]
# The finished chest (5.98 m over its sockets, F1) and backpack keep a stand each; rows that take the chest stand's floor if it goes.
STANDS = dict(chest=(-7-2.99, -7+2.99, 27.5-1.9, 27.5+1.9), backpack=(-7-1.7, -7+1.7, 35-.9, 35+.9))
LATER = [(x, x+1.2, 24.4, 29.65) for x in (-7.75, -4.55)]
# Trips that end with the section whose rows they would meet.
ENDED = dict(torso=("core",), arms=("core", "cassette", "left_arm", "right_arm"), pauldrons=("core", "cassette", "left_", "right_arm", "right_pauldron"), head=("core", "cassette", "left_", "right_arm", "right_pauldron", "head_"))


def gaps(section, q):
    """Gaps too narrow to walk (0.05 to 0.75 m) and ride platforms (1.5 m square) that meet a row."""
    i, out = zones.INTERIOR, []
    for name, g in (("west wall", q[0]-i[0]), ("east wall", i[1]-q[1]), ("back wall", q[2]-i[2]), ("gantry wall", i[3]-q[3])):
        if zones.CLOSED <= g < zones.WALKWAY: out.append(f"{name} {g:.2f}")
    for t, r, _ in ROWS:
        if r != q and zones.CLOSED <= zones.gap(q, r) < zones.WALKWAY: out.append(f"{t} row {zones.gap(q, r):.2f}")
    for k, t in LAYOUT["crane"]["tasks"].items():
        ride = LAYOUT["crane"]["ride"]["routes"].get(k)
        if ride is None or k.startswith(ENDED.get(section, ())): continue
        m = list(t["magnetic_points"].values())
        for end in ("source", "receiver"):
            c = t[end+"_pose"]["position"]
            if c[1] > 5: continue
            x = c[0]+ride["side"][0]*ride["offset"]; z = c[2]+ride["side"][2]*ride["offset"]
            if zones.overlap(q, (x-.75, x+.75, z-.75, z+.75)): out.append(f"platform of {k} at its {end}")
    return out


# m2 on edge (F3): chest and backpack grown as above, the arms' figure split by outer surface.
FLOOR = OrderedDict(torso=round(30*CHEST_UP+8*PACK_UP), arms=20, pauldrons=14, head=7)


def floor():
    print("FLOOR  armour standing on edge, m2 (estimate): need, +30%, rows (80% usable)")
    for s, k in FLOOR.items():
        have = sum((q[1]-q[0])*(q[3]-q[2])*.8 for t, q, _ in ROWS if t == s); print(f"  {s:9} {k:3} {GROWTH*k:5.1f} {have:5.1f}{'' if have >= GROWTH*k else '  under +30%' if have >= k else '  SHORT'}")
    total = sum((q[1]-q[0])*(q[3]-q[2])*.8 for _, q, _ in ROWS)
    print("  torso = chest %.0f + backpack %.0f; without the chest's finished stand its rows gain %.1f" % (30*CHEST_UP, 8*PACK_UP, sum((q[1]-q[0])*(q[3]-q[2])*.8 for q in LATER)))
    print("  the backpack's stand can grow to %.1f x %.1f m between the rows and the chest's ride platform" % (-4.55+10.9-1.5, 37.3-32.7))
    for k, q in STANDS.items(): print(f"  finished {k} stand x {q[0]:.2f}..{q[1]:.2f}, z {q[2]:.2f}..{q[3]:.2f}: nearest row %.2f, other stand %.2f" % (min(zones.gap(q, r) for _, r, _ in ROWS), zones.gap(*STANDS.values())))
    print(f"  together {sum(FLOOR.values())} ({GROWTH*sum(FLOOR.values()):.0f}) against {total:.0f}; the legs' 34 go on the shelving tops, the end bays, the long bays and the thigh frame")
    keep = {u: q for u, q in UNITS.items()}
    for s, q, goes in ROWS:
        gone = [g.strip() for g in goes.split(",")]
        hit = []
        for uid, u in keep.items():
            if any(uid.startswith(g[:-1] if g.endswith("s") else g) for g in gone if g) or (goes.startswith("head") and uid.startswith(("head_", "pauldron"))) or uid == "pauldron_stores": continue      # broken down with it
            g = min(zones.gap(q, r) for r in u.rects)
            if zones.CLOSED <= g < .75: hit.append(f"{uid} {g:.2f}")
        cross = [a for a, r in zones.AISLES.items() if zones.overlap(q, r)]+(["hangar spawn"] if zones.overlap(q, zones.KEEP_CLEAR["hangar_spawn"]) else [])
        print(f"  {s:9} x {q[0]}..{q[1]}, z {q[2]}..{q[3]}: too narrow or in the way: {', '.join(hit+gaps(s, q)) or 'nothing'}; crosses {cross or 'no walkway'}")


def islands():
    def count(rects):
        p = list(range(len(rects)))
        def f(i):
            while p[i] != i: i = p[i]
            return i
        for i in range(len(rects)):
            for j in range(i):
                if zones.gap(rects[i], rects[j]) < zones.CLOSED: p[f(i)] = f(j)
        return len({f(i) for i in range(len(rects))})
    n = {k: count(u.rects) for k, u in UNITS.items()}
    print("ISLANDS  coarse, in build order: given back (stores that go; stands that get one foot frame, as the thigh plate stand has) and taken by new rows")
    heads = [u for u in UNITS if u.startswith("head_")]
    back = {"right thigh": 0}|dict(torso=n["core_store"]+n["chest_store"]-1+n["backpack_store"]-1, arms=n["arm_cassette"]+n["right_arm_store"], pauldrons=n["pauldron_stores"], head=sum(n[u] for u in heads))
    total = 0
    for k, gives in back.items():
        takes = sum(t == k and min(zones.gap(q, r) for u in ("thigh_plate_stand",) for r in UNITS[u].rects) >= zones.CLOSED for t, q, _ in ROWS); total += takes-gives
        print(f"  {k:9} -{gives} +{takes}   running {total:+d}")
    foot = [q for q in UNITS["crane_columns"].rects]; q = placed(THIGH["R"], THIGH_BOX)
    print("  thigh frame to the crane column's foot: %.2f m (under 0.05 joins it, so no island is added)" % min(zones.gap((q[0], q[1], 19.4, 20.4), r) for r in foot))


# --------------------------------------------------------------------- picture
TITLE = dict(drives="Leg drives", legs="Legs", core="Core", chest="Chest", backpack="Backpack", arms="Arms", head="Head")
FILL = dict(drives="#3f8f78", legs="#6fb39d", core="#f0b429", chest="#d77a61", backpack="#c9a227", arms="#8d7cc3", head="#b3609b", foot="#e0a85a", hip="#5f9bd1", old="#c9c4d8")
K = 12


def svg():
    o = []
    def view(dx, dy, x0=-14.6, z0=-22.6): return (lambda x: round((x-x0)*K+dx, 1)), (lambda z: round((z-z0)*K+dy, 1))
    def box(V, q, fill, stroke="#777", w=.7, dash=""): o.append(f'<rect x="{V[0](q[0])}" y="{V[1](q[2])}" width="{round((q[1]-q[0])*K, 1)}" height="{round((q[3]-q[2])*K, 1)}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"'+(f' stroke-dasharray="{dash}"' if dash else "")+"/>")
    def text(V, x, z, t, c="#222", a="middle", size=11): o.append(f'<text x="{V[0](x)}" y="{V[1](z)}" fill="{c}" text-anchor="{a}" font-size="{size}">{t}</text>')
    kind = {1: "foot", 2: "foot", 3: "hip", 4: "hip", 5: "legs", 6: "old"}
    def hall(V, moved):
        for c in HALL["columns"]:
            n = next(s["n"] for s in HALL["sections"] if s["id"] == c["section"])
            if moved and c["face"] == "back": continue
            old = any(f and f[:2] in ("CH", "BP", "SH", "PD", "HD") for f in c["families"])
            box(V, (c["x0"], c["x1"], c["z0"], c["z1"]), FILL["old" if old else kind[n]])
    def rest(V, skip=()):
        for uid, u in UNITS.items():
            if uid != "parts_hall" and not uid.startswith(tuple(skip) or ("~",)):
                for q in u.rects: box(V, q, "#dcdcdc", "#aaa")
        text(V, 14.1, 14.6, "leg rig"); text(V, 3.2, 13.4, "module rig"); text(V, 20.6, 3.4, "workbenches"); text(V, 13, 32, "gantry")
    i = zones.INTERIOR
    V = view(10, 60); box(V, i, "#fafafa", "#222", 2); hall(V, False); rest(V); o.append('<text x="10" y="24" font-size="16" font-weight="bold">Before</text>')
    text(V, 0, -10, "the wall behind the hall", "#666"); text(V, 18.6, -9.3, "arm deliveries", "#666"); text(V, -7, 24.6, "chest, core, backpack", "#666"); text(V, -7.5, 4.4, "", "#666")
    V = view(520, 60); box(V, i, "#fafafa", "#222", 2); x0, x1 = HALL["hall"]["x0"], HALL["hall"]["x1"]
    box(V, (x0-.3, x1+.3, END(DEEP)-.3, WALL), "#eef4ef", "#222", 2); hall(V, True)
    o.append('<text x="530" y="24" font-size="16" font-weight="bold">After: hall 12.8 m deeper, armour under the crane</text>')
    use = homes(DEEP, 1)[0]
    for n, a in AISLE.items():
        cells = [c[2:] for c in deep_columns(n)]+[(round(a["x1"]-.1-.85*(k+1), 2), round(a["x1"]-.1-.85*k, 2), END(DEEP), END(DEEP)+UNIT) for k in range(BACK)]
        cells.sort(key=lambda q: -q[3]); fills = [FILL[kind[n]]]*back_used(n); names = []
        for s, by in use.items():
            k = by.get(n, 0)
            if n == 6 and s in ("arms", "head"): k = 0
            if n in (3, 4): k = min(k, len(cells)-len(fills))
            if k: names.append(s)
            fills += [FILL[s]]*k
        if n == 6: fills += []; names.append("head")
        for q, c in zip(cells, fills+["#fff"]*99): box(V, q, c)
        for j, s in enumerate(names): text(V, a["cx"], -18.2+j*1.3+(n % 2)*.6, TITLE[s])
        text(V, a["cx"], -4.6, str(n), "#444", size=14)
    rest(V, ("core_store", "chest_store", "backpack_store", "arm_cassette", "right_arm", "head_", "pauldron"))
    for name, v in TOPS.items(): b = placed(v[0], v[1]); box(V, (b[0], b[1], b[4], b[5]), "#2f6f5e", "#123", .8)
    for p in THIGH.values(): b = placed(p, THIGH_BOX); box(V, (b[0], b[1], b[4], b[5]), "#2f6f5e", "#123", .8)
    tone = dict([("right thigh", "legs")], torso="chest", arms="arms", pauldrons="arms", head="head")
    for s, q, _ in ROWS: box(V, q, FILL[tone[s]]+"99", FILL[tone[s]], 1.2, "4 2")
    for k, q in STANDS.items(): box(V, q, "none", FILL[k], 1.6); text(V, (q[0]+q[1])/2, (q[2]+q[3])/2+.3, k, size=10)
    text(V, 21.9, 22.3, "front thigh plates", "#2f6f5e", size=10)
    S = lambda x, y: (round(10+(x+22.6)*K*1.45, 1), round(1010-y*K*1.45, 1)); P = K*1.45
    def bar(z0, z1, y0, y1, fill, stroke="#777", w=.8, dash=""): a, b = S(z0, y1); o.append(f'<rect x="{a}" y="{b}" width="{round((z1-z0)*P, 1)}" height="{round((y1-y0)*P, 1)}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"'+(f' stroke-dasharray="{dash}"' if dash else "")+"/>")
    def note(z, y, t, a="middle", c="#222"): x, q = S(z, y); o.append(f'<text x="{x}" y="{q}" text-anchor="{a}" fill="{c}" font-size="11">{t}</text>')
    o.append('<text x="10" y="832" font-size="16" font-weight="bold">Section through the legs aisle, looking west</text>')
    bar(-22.6, 21, -.25, 0, "#bbb"); bar(END(DEEP)-.3, END(DEEP), 0, 3.4, "#888"); bar(END(DEEP)-.3, WALL-.3, 3.4, 3.65, "#888"); bar(WALL-.3, WALL, 3.2, 9.5, "#888")
    bar(MOUTH-7.2, MOUTH, 0, 2.1, FILL["legs"]); bar(END(DEEP), MOUTH-7.2, 0, 2.1, "#cfe6dd", FILL["legs"], 1.4)
    for name in ("outer shell", "engine cradle LG-440"): b = placed(*TOPS[name][:2]); bar(b[4], b[5], max(b[2], 2.15), b[3], "#2f6f5e")
    for z in (MOUTH-.08, MOUTH-9*COL-.08): bar(z, z+.08, 2.4, 2.9, "#123", "#123")
    bar(10.2, 18.5, 0, 2.6, "#dcdcdc", "#aaa"); bar(6.8, 7.95, 0, 6.4, "#e6e6e6", "#aaa"); bar(12, 15, 7.0, 8.2, "none", "#2f6f5e", 1.4, "5 3")
    note(-15, 1, "new half, hand parts"); note(-4.7, 1, "today's shelves"); note(-3.6, 4.6, "crane armour on top"); note(14.3, 1.2, "leg rig"); note(13.5, 8.6, "crane crosses at 7.1 to 7.7 m"); note(-15, 2.85, "roof 3.4 m, own lamps"); note(-8.3, 5, "wall above the opening", "end")
    head = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1030 1025" font-family="sans-serif" font-size="11"><rect width="1030" height="1025" fill="#fff"/>'
    (HERE / "F6-plan.svg").write_text("\n".join([head]+o+["</svg>"])+"\n")


if __name__ == "__main__":
    todo = sys.argv[1:] or ["all"]
    for name in ("room", "depth", "moves", "legs", "walks", "sight", "trips", "floor", "islands", "svg"):
        if (name in todo or "all" in todo) and name in globals(): globals()[name]()
