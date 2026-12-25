"""F3: measure whether the torso, arm and head breakdown fits the workshop.

    python3 design/game/handoff/swarm/F3-space.py core|hall|routes|frees|svg|all

Reads the generated layout, the part lists and the accepted GLBs; writes only
F3-space.svg (svg, all). World metres: x east, z toward the gantry, y up.
"""
import csv
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "game/workshop/tools"))
import glb_io                      # noqa: E402
import workshop_zones as zones     # noqa: E402

LAYOUT, HIP = zones.load()
W = LAYOUT["workshop"]
HALL = W["parts_hall"]
UNITS = zones.units(LAYOUT, HIP)
WIDTH = {"L": 2, "P": 2}           # storage columns (0.8 m) a module takes; others take 1
SLOTS = {"L": 2, "P": 1, "s": 3, "d": 3, "c": 12}
AISLE_COLUMNS = 9 + 3 + 9          # two 7.2 m sides and three whole columns on the 2.65 m back
EYE, CROUCH, REACH, BODY = 1.63, .93, 2.35, .26


# ------------------------------------------------------------------ part sizes
def glb_sizes():
    """Family -> size (m, sorted large to small) from the accepted leg GLBs."""
    out = {}
    for path in sorted((ROOT / "models").glob("leg-*/output/*.glb")):
        data, _ = glb_io.read(path)
        nodes = data.get("nodes", [])

        def corners(i):
            n = nodes[i]
            pts = []
            if "mesh" in n:
                for p in data["meshes"][n["mesh"]]["primitives"]:
                    a = data["accessors"][p["attributes"]["POSITION"]]
                    lo, hi = a["min"], a["max"]
                    pts += [[(lo, hi)[k >> j & 1][j] for j in range(3)] for k in range(8)]
            for c in n.get("children", []):
                pts += corners(c)
            s, q, t = n.get("scale", [1, 1, 1]), n.get("rotation", [0, 0, 0, 1]), n.get("translation", [0, 0, 0])
            x, y, z, w = q
            m = [[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                 [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]
            return [[sum(m[r][k]*p[k]*s[k] for k in range(3))+t[r] for r in range(3)] for p in pts]
        for i, n in enumerate(nodes):
            m = re.match(r"(LG-[A-Z]?\d+(?:-[ABCLR])?)", n.get("name", ""))
            if not m:
                continue
            pts = corners(i)
            if pts:
                size = sorted((max(p[k] for p in pts)-min(p[k] for p in pts) for k in range(3)), reverse=True)
                old = out.get(m[1])
                if old is None or size[0] > old[0][0]:
                    out[m[1]] = (size, path.name)
    return out


def module_for(size):
    """The hall module a part needs: compact drawer, shelf, large bay, panel rack or a floor stand."""
    a, b, c = size
    if a <= .55 and b <= .37 and c <= .28: return "c"
    if a <= .78 and b <= .60 and c <= .50: return "s"
    if a <= 1.70 and b <= .75 and c <= .60: return "L"
    if a <= 2.15 and b <= .60 and c <= .40: return "L"      # overhangs its bay, as the foot rails do
    if a <= 1.75 and b <= 1.60 and c <= .60: return "P"
    return "floor"


def columns(count):
    """Whole columns for a count of families per module."""
    return sum(math.ceil(n / SLOTS[m]) * WIDTH.get(m, 1) for m, n in count.items() if m in SLOTS)


# ----------------------------------------------------------------- parts hall
def hall_use():
    out = {}
    for s in HALL["sections"]:
        cols = [c for c in HALL["columns"] if c["section"] == s["id"]]
        used = sum(WIDTH.get(c["type"], 1) for c in cols)
        fams = sum(1 for c in cols for f in c["families"] if f)
        out[s["id"]] = dict(n=s["n"], columns=used, free=AISLE_COLUMNS-used, families=fams, large=sum(c["type"] == "L" for c in cols))
    return out


# Leg parts still to come, from design/legs/build-steps.csv, by packet.
LEG_STEPS = {"L1": ["A13-A23"], "L3": ["C01-C05"], "L4": ["B01-B07", "K01-K10"], "L5": ["B08-B13", "E01-E05"],
             "L6": ["H04-H05", "C04-C04", "V01-V14", "E03-E06"], "L7": ["H08-H08", "A26-A29"], "L8": ["H06-H07", "D04-D05"]}


def leg_remaining(sizes):
    rows = list(csv.DictReader(open(ROOT / "design/legs/build-steps.csv")))
    stocked = {f for c in HALL["columns"] for f in c["families"] if f} | {d["family"] for d in HALL["fasteners"]["drawers"] if d["family"]}
    seen, out = set(stocked), {}
    for packet, spans in LEG_STEPS.items():
        fams = []
        for span in spans:
            a, b = span.split("-")
            for r in rows:
                sid = r["step_id"]
                if sid[0] == a[0] and int(a[1:]) <= int(sid[1:]) <= int(b[1:]):
                    for item in (r["parts"]+";"+r["hardware"]).split(";"):
                        f = item.split("×")[0].strip()
                        if f and f not in seen:
                            seen.add(f); fams.append(f)
        count, unknown = {}, []
        for f in fams:
            size = sizes.get(f, (None,))[0]
            if size is None and re.search(r"-[A-Z]{1,2}\d{2,}", f): m = "c"      # bolts, pins, keepers
            elif size is None: m = "s"; unknown.append(f)
            else: m = module_for(size)
            count.setdefault(m, []).append(f)
        out[packet] = (count, unknown)
    return out


def hall():
    use = hall_use()
    print("HALL  aisle: columns used / free of %d, families, large bays" % AISLE_COLUMNS)
    for s, u in sorted(use.items(), key=lambda i: i[1]["n"]):
        print(f"  {u['n']} {s:12} {u['columns']:3} / {u['free']}  {u['families']:3} families  {u['large']} L")
    sizes = glb_sizes()
    print("LEG LANE still to stock (sizes from the GLBs)")
    total = {}
    for packet, (count, unknown) in leg_remaining(sizes).items():
        n = {m: len(f) for m, f in count.items()}
        for m, k in n.items(): total[m] = total.get(m, 0)+k
        print(f"  {packet}: {n} = {columns(n)} columns; floor: {count.get('floor', [])}; large: {count.get('L', [])+count.get('P', [])}" + (f"; no model, taken as shelf: {unknown}" if unknown else ""))
    print("  together", total, "=", columns(total), "columns")


# ----------------------------------------------------------------- power core
# Finished core, from backpack-and-power.md, on the rig's core saddles: the axis
# lies along z at y 1.30, nose toward the hall, flange toward the gantry.
CORE = dict(axis=(3.25, 1.30), z=(12.35, 14.16), body=(12.43, 14.03), r=.42, flange_r=.47)


def blocked(x, z, rects):
    return any(a-BODY < x < b+BODY and c-BODY < z < d+BODY for a, b, c, d in rects)


def core():
    rig = [zones.world_box(s, W["groups"]) for s in W["solids"]
           if s["id"].startswith(("bulky_insert_core", "bulky_jaw_core", "bulky_foot", "bulky_screw", "bulky_inner", "bulky_crossbeam"))]
    solid = [(lo[0], hi[0], lo[2], hi[2]) for lo, hi in rig if hi[1] > .05 and lo[1] < 1.8]
    cx, cy = CORE["axis"]
    solid.append((cx-CORE["flange_r"], cx+CORE["flange_r"], *CORE["z"]))
    for uid, u in UNITS.items():
        if uid != "heavy_module_rig": solid += u.rects
    stand = [(1+.1*i, 10.5+.1*j) for i in range(46) for j in range(56)]
    stand = [p for p in stand if not blocked(*p, solid)]
    print("CORE on the rig saddles: axis y %.2f, z %.2f..%.2f, bottom y %.2f, top y %.2f" % (cy, *CORE["z"], cy-CORE["flange_r"], cy+CORE["flange_r"]))
    west = min(cx-CORE["flange_r"]-b for a, b, c, d in UNITS["hip_galleries"].rects if b < cx and d > 12.4)
    east = min(a-cx-CORE["flange_r"] for a, b, c, d in UNITS["hip_galleries"].rects if a > cx and d > 12.4)
    feet = [(lo[0], hi[0]) for lo, hi in rig if hi[0]-lo[0] > .7 and hi[1] < .3]
    print("  floor beside it: %.2f m west and %.2f m east from core to hip galleries; %.2f / %.2f m past the rig's feet" % (
        west, east, min(f[0] for f in feet)-.96, 5.54-max(f[1] for f in feet)))
    dark = []
    for k in range(72):
        t = math.radians(5*k)
        ds = [best((cx+.42*math.cos(t), cy+.42*math.sin(t), z), (math.cos(t), math.sin(t), 0), stand, eye) for z in (12.6, 13.2, 13.9) for eye in (EYE, CROUCH)]
        if min(ds) > REACH: dark.append(5*k)
    top, low = [t for t in dark if t < 180], [t for t in dark if t >= 180]
    print("  body arcs no floor spot sees, standing or crouched: top %d deg wide, underside %d deg wide" % (
        max(top)-min(top)+5 if top else 0, max(low)-min(low)+5 if low else 0))
    for name, eye in (("standing", EYE), ("crouched", CROUCH)):
        far, seen, total = 0, 0, 0
        for k in range(36):
            t = math.radians(10*k)
            for z in [CORE["body"][0]+.1*j for j in range(17)]:
                p = (cx+.42*math.cos(t), cy+.42*math.sin(t), z); n = (math.cos(t), math.sin(t), 0)
                total += 1
                d = best(p, n, stand, eye)
                if d <= REACH: seen += 1; far = max(far, d)
        ends = []
        for z, nz in ((CORE["z"][0], -1), (CORE["z"][1], 1)):
            pts = [(cx+r*math.cos(a), cy+r*math.sin(a), z) for r in (0, .2, .445) for a in [math.pi/4*i for i in range(8)]]
            ends.append(max(best(p, (0, 0, nz), stand, eye) for p in pts))
        print(f"  {name}: {100*seen/total:.0f}% of the body skin faces a standing spot within {REACH} m (farthest {far:.2f}); nose end {ends[0]:.2f} m, flange end {ends[1]:.2f} m")
    bench = HALL["benches"][0]["span"]
    print("  bench long hold: sphere radius %.2f; whole core needs %.2f, bare body %.2f; longest Ø0.84 unit it takes %.2f m" % (
        bench["radius"], math.hypot((CORE["z"][1]-CORE["z"][0])/2, CORE["flange_r"]), math.hypot(.8, .42), 2*math.sqrt(bench["radius"]**2-.42**2)))
    mouth = next(s for s in HALL["sections"] if s["id"] == "limbs_torso")
    b3 = next(b for b in HALL["benches"] if b["id"] == "bench_3")
    d = lambda a, b: math.hypot(a[0]-b[0], a[1]-b[1])
    m, rigp, bp = (mouth["cx"], mouth["z1"]), (cx, 13), ((b3["x0"]+b3["x1"])/2, b3["z1"])
    print("  straight walks: aisle 5 mouth to rig %.1f m, aisle 5 to Workbench 3 %.1f m, Workbench 3 to rig %.1f m" % (d(m, rigp), d(m, bp), d(bp, rigp)))
    s = W["core_storage"]["position"]
    q = UNITS["core_store"].box()
    print("  prepared core store: stand %.2f x %.2f m; its crane trip to the rig %.1f m" % (q[1]-q[0], q[3]-q[2], d((s[0], s[2]), rigp)))
    gaps = {u: min(zones.gap(q, r) for r in UNITS[u].rects) for u in UNITS if u != "core_store"}
    near = sorted(gaps.items(), key=lambda i: i[1])[:2]
    print("  neighbours of the core store:", ", ".join(f"{u} {g:.2f} m" for u, g in near))


def best(p, n, stand, eye):
    """Shortest eye distance to a surface point from a spot its face looks at."""
    out = 99
    for x, z in stand:
        v = (x-p[0], eye-p[1], z-p[2])
        d = math.sqrt(sum(a*a for a in v))
        if d < out and sum(a*b for a, b in zip(v, n)) > .17*d: out = d
    return out


# ------------------------------------------------------- envelopes and routes
# Boxes from each load's origin, world axes (dx0, dx1, dy0, dy1, dz0, dz1).
# "before" is the prepared load in the game (chest 5.30 wide over its sockets,
# final-assembly-plan.md) or the silhouette before 2026-11-01; "after" is
# proportions.md 96-122. The sockets keep their 0.45 m overhang past the
# shoulder centre (estimate until F1), which moves from 2.20 to 2.45.
MARGIN = .10
CHEST = dict(before=[(-2.65, 2.65, 0, 4.28, -1.20, 1.35)],
             after=[(-2.40, 2.40, 0, 4.32, -1.65, 1.20), (-2.90, 2.90, 2.6, 3.6, -.45, .45)])
PAULDRON = dict(before=[(-.59, .59, -.70, .70, -.65, .65)], after=[(-.835, .835, -1.10, 1.10, -.95, .95)])


def arm(state, side):
    """The hanging arm from its shoulder centre, at 15 degrees: upper arm, forearm, hand."""
    up, fore, palm = dict(before=(.50, .55, .45), after=(.56, .725, .54))[state]
    pts = [((0, -.35), (.78, -2.90), up), ((.78, -2.90), (1.45, -5.41), fore), ((1.45, -5.41), (1.92, -7.15), palm)]
    out = []
    for (x0, y0), (x1, y1), h in pts:
        a, b = sorted((side*(x0-h), side*(x1+h)))
        out.append((a, b, y1-(h if h == palm else 0)*.2, y0, -h, h))
    return out


# Proposed stand centres for the larger pauldrons (section 2).
PAULDRON_AFTER = dict(left=(-4.55, 5.55), right=(-10.35, 7.35))      # from stands()


def solids(skip):
    """Fixed solids and coarse units as (id, box), without the crane and the named prefixes."""
    out = []
    for s in W["solids"]:
        parent, on = s["parent"], s.get("solid", True)
        chain = [s["id"]]
        while parent:
            on = on and W["groups"][parent].get("enabled", True)
            chain.append(parent); parent = W["groups"][parent]["parent"]
        if not on or any(c.startswith(("crane_bridge", "crane_trolley", "crane_ho", "floor", "bulky_")+tuple(skip)) for c in chain):
            continue
        lo, hi = zones.world_box(s, W["groups"])
        out.append((s["id"] if not s["parent"] else chain[-1]+"/"+s["id"], (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])))
    for uid in ("parts_hall", "hip_galleries", "leg_rig", "leg_rig_parked", "tailstock", "headstock", "thigh_plate_stand", "bay_towers", "left_lift", "right_lift", "crane_console"):
        for q in UNITS[uid].rects:
            top = UNITS[uid].top
            out.append((uid, (q[0], q[1], 0, top, q[2], q[3])))
    for name in ("balcony",):
        d = W["orientation"][name]["deck"]
        out.append(("orientation_balcony", (d[0], d[1], 4.8, 6.2, d[2], d[3])))
    return out


def distance(a, b):
    gaps = [max(b[2*i]-a[2*i+1], a[2*i]-b[2*i+1]) for i in range(3)]
    if max(gaps) < 0: return max(gaps)
    return math.sqrt(sum(max(g, 0)**2 for g in gaps))


def sweep(route, boxes, things):
    """Closest things to the load along a route: {id: (gap, at)}."""
    out = {}
    for a, b in zip(route, route[1:]):
        n = max(1, int(math.dist(a, b)/.1))
        for i in range(n+1):
            at = [a[k]+(b[k]-a[k])*i/n for k in range(3)]
            for box in boxes:
                w = (at[0]+box[0], at[0]+box[1], at[1]+box[2], at[1]+box[3], at[2]+box[4], at[2]+box[5])
                for uid, thing in things:
                    g = distance(w, thing)
                    if g < 1.2 and g < out.get(uid, (9,))[0]: out[uid] = (g, [round(v, 1) for v in at])
    return out


def routes():
    T = LAYOUT["crane"]["tasks"]
    cases = []
    for key, skip in (("chest_store", ("chest_store",)), ("chest", ())):
        cases += [(key, st, T[key]["route_positions"], CHEST[st], skip) for st in ("before", "after")]
    for side, sx in (("left", -1), ("right", 1)):
        r0 = T[side+"_pauldron"]["route_positions"]
        end = [13+sx*2.785, 15.80, 26]
        r1 = r0[:3]+[[end[0], *q[1:]] for q in r0[3:-1]]+[end]
        cases += [(side+"_pauldron", "before", r0, PAULDRON["before"], (side+"_pauldron_store",)),
                  (side+"_pauldron", "after", r1, PAULDRON["after"], (side+"_pauldron_store",))]
        a0 = T[side+"_arm"]["route_positions"][-4:]
        a1 = [[q[0]+sx*.25, *q[1:]] for q in a0]
        cases += [(side+"_arm hanging", "before", a0, arm("before", sx), ()), (side+"_arm hanging", "after", a1, arm("after", sx), ())]
    print("ROUTES  closest fixed things to the load (negative: overlap of coarse boxes), margin wanted %.2f" % MARGIN)
    for key, state, route, boxes, skip in cases:
        near = sorted(sweep(route, boxes, solids(skip)).items(), key=lambda i: i[1][0])[:4]
        print(f"  {key:18} {state:6}", "; ".join(f"{u} {g:.2f} at {at}" for u, (g, at) in near) or "nothing within 1.2 m")
    print("STORES  gaps between loads as they stand")
    P = {s["id"]: (s["x"], s["z"]) for s in HALL["stands"]}
    for state in ("before", "after", "moved"):
        if state == "moved": P = {k: PAULDRON_AFTER[k.split("_")[0]] for k in P}
        b = PAULDRON["before" if state == "before" else "after"][0]
        rects = {k: (x+b[0], x+b[1], z+b[4], z+b[5]) for k, (x, z) in P.items()}
        gaps = []
        for k, q in rects.items():
            for uid, u in list(UNITS.items()):
                if uid != "pauldron_stores": gaps.append((min(zones.gap(q, r) for r in u.rects), k, uid))
            sx, sz = zones.SX, zones.SZ
            gaps.append((zones.gap(q, (sx-1, sx+1, sz-1, sz+1)), k, "spawn square"))
        a, b2 = rects.values()
        print("  pauldrons", state, "between them %.2f;" % zones.gap(a, b2), "; ".join(f"{k} | {u} {g:.2f}" for g, k, u in sorted(gaps)[:3]))
        if state == "moved": continue
        c = W["chest_storage"]["position"]
        boxes = [(c[0]+q[0], c[0]+q[1], c[2]+q[4], c[2]+q[5]) for q in CHEST[state]]
        z = zones.ZONES["assembly_stores"]["rects"][0]
        print("  chest", state, "to west wall %.2f, zone's east edge %.2f, north edge %.2f" % (min(q[0] for q in boxes)-z[0], z[1]-max(q[1] for q in boxes), min(q[2] for q in boxes)-z[2]))
    g = [q for q in UNITS["hip_galleries"].rects]
    half = max(q[1] for q in CHEST["after"])
    print("RIG  chest sockets reach x %.2f..%.2f at y %.2f..%.2f; gallery decks x 0.00..0.90 / 5.60..6.50, a standing head at y 2.90" % (3.25-half, 3.25+half, .85+2.6, .85+3.6))


# ------------------------------------------------------- needs and what frees
# Estimates: hall columns a section needs, from the measured columns of the
# finished component most like it (name, columns, basis). Read as +-30%.
def needs():
    use = hall_use()
    parts = leg_remaining(glb_sizes())
    leg = {k: columns({m: len(f) for m, f in c.items()}) for k, (c, _) in parts.items()}
    pool = {}
    for c, _ in parts.values():
        for m, f in c.items(): pool[m] = pool.get(m, 0)+len(f)
    lane = columns(pool)
    hip = use["hip_1"]["columns"]+use["hip_2"]["columns"]
    engines = leg["L3"]+leg["L4"]+leg["L5"]
    legs = 17+lane                       # aisle 5 without its 3 CH and BP columns
    rows = list(csv.DictReader(open(ROOT / "design/legs/leg-components-detailed.csv")))
    hands = sum(r["handed"] == "yes" for r in rows)/len(rows)
    arm1 = legs-engines-leg["L6"]+12                  # a leg without engines, cylinders and pipes; the hand like the foot's drives
    est = [("leg lane, left", lane, "measured from GLBs"), ("right leg, handed parts", round(legs*hands), "%.0f%% of leg rows are handed" % (100*hands)),
           ("power core", 4, "budget"), ("chest and cockpit", hip, "the hip"), ("backpack", engines, "engines, cradle and knee cylinders"),
           ("left arm and pauldron", arm1, "leg without engines and pipes, plus foot drives"), ("right arm, handed parts", round(arm1*hands), "as the legs"),
           ("head", use["head"]["columns"]-9, "today's 12 head columns")]
    replaced = 3+use["head"]["columns"]               # prototype CH, BP and all of aisle 6
    free = sum(u["free"] for u in use.values())
    bays = sum(u["large"] for u in use.values())
    total = sum(n for _, n, _ in est)
    print("NEEDS  hall columns (0.8 m)")
    for name, n, why in est: print(f"  {name:26} {n:3}  {why}")
    print(f"  total {total}, less {replaced} replaced prototype columns = {total-replaced}; free now {free}")
    share = 2*sum(use[a]["large"] for a in ("hip_1", "hip_2"))/hip      # large bays' share of the hip's columns
    net = total-replaced
    # A third deck 1.95 m up leaves 0.76 m over the second. 16 of today's 32 bays keep a taller part
    # there on purpose (sizes from the GLBs; 7 of the other 16 are half empty or have no model), so
    # at most half take one: 2.5 large parts a bay on average, for today's bays and the new stock.
    third = bays//2
    thin = round(net*(1-share*.2))
    gain = round(third*2/2.5)
    print(f"  third deck on {third} of {bays} bays: {third} more large parts, worth {gain} columns; the new stock then needs {thin}, not {net} ({100*share:.0f}% of it large); +-30%: {thin*.7:.0f}..{thin*1.3:.0f}")
    for n in (0, 2, 3): print(f"  third decks and {n} new aisles of {AISLE_COLUMNS}: room for {free+gain+n*AISLE_COLUMNS} against {thin}")
    return total-replaced


def frees():
    needs()
    print("FREES  when a delivery is built by hand (floor with its load standing on it)")
    T = LAYOUT["crane"]["tasks"]
    c = PAULDRON["before"][0]
    for name, uids, load, trips in (("core", ["core_store"], .94*1.81, ["core_store"]), ("chest", ["chest_store"], 5.3*2.55, ["chest_store"]),
                                    ("backpack", ["backpack_store"], 2.5*2.8, ["backpack_store"]), ("arms", ["arm_cassette", "right_arm_store"], 0, ["cassette", "right_arm_store"]),
                                    ("pauldrons", ["pauldron_stores"], 2*(c[1]-c[0])*(c[5]-c[4]), []),
                                    ("head", [u for u in UNITS if u.startswith("head_")], 0, [k for k in T if k.startswith("head_") and k.endswith("fixture")])):
        area = 0
        for u in uids:
            q = UNITS[u].box(); area += (q[1]-q[0])*(q[3]-q[2])
        if name == "pauldrons": area = 0
        trip = sum(math.dist(T[k]["source_pose"]["position"], T[k]["receiver_pose"]["position"]) for k in trips)
        zone = UNITS[uids[0]].zone
        print(f"  {name:10} {max(area, load):5.1f} m2 in {zone}; {len(trips)} crane trips, {trip:.0f} m straight")


def svg():
    k = 20; X = lambda x: round((x+14.4)*k, 1); Z = lambda z: round((z+9.6)*k+26, 1)
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 815 1000" font-family="sans-serif" font-size="12">', '<rect width="815" height="1000" fill="#fff"/>',
         '<text x="10" y="18" font-size="15">Workshop from above. Grey: today. Red: goes. Green: new or moved. Blue dashes: needs the user. 1 m = 20 units</text>']
    def box(q, fill, stroke="#666", dash="", w=1): o.append(f'<rect x="{X(q[0])}" y="{Z(q[2])}" width="{round((q[1]-q[0])*k,1)}" height="{round((q[3]-q[2])*k,1)}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"' + (f' stroke-dasharray="{dash}"' if dash else "")+'/>')
    def text(x, z, t, c="#222", a="start"): o.append(f'<text x="{X(x)}" y="{Z(z)}" fill="{c}" text-anchor="{a}">{t}</text>')
    i = zones.INTERIOR; box(i, "#fafafa", "#222", w=2)
    for zid, z in zones.ZONES.items():
        for q in z["rects"]: box(q, "none", "#bbb", "3 3")
        q = z["rects"][0]; text(q[0]+.15, q[3]-.2, z["title"], "#888")
    gone = {"core_store", "chest_store", "backpack_store", "arm_cassette", "right_arm_store", "pauldron_stores"}
    for uid, u in UNITS.items():
        for q in u.rects: box(q, "#f3b6b0" if uid in gone else "#dcdcdc", "#b03a2e" if uid in gone else "#aaa")
    for name in ("chest", "core", "backpack"): text(-4.4, W[name+"_storage"]["position"][2]+.3, name+" store goes", "#b03a2e")
    text(16, -8, "arm cassette and stores go last", "#b03a2e")
    cx = CORE["axis"][0]
    box((cx-.47, cx+.47, *CORE["z"]), "#58b368", "#1e6b34", w=2); text(cx+.7, 11.6, "core built here", "#1e6b34")
    s = next(q for q in HALL["sections"] if q["id"] == "limbs_torso")
    box((s["x0"]-.6, s["x0"], s["z0"], s["z0"]+1.6), "#58b368", "#1e6b34"); box((s["x0"]+.1, s["x0"]+.9, s["z0"]-.6, s["z0"]), "#58b368", "#1e6b34"); box((s["x1"], s["x1"]+.6, s["z1"]-.8, s["z1"]), "#58b368", "#1e6b34")
    text(s["cx"], -4.5, "core parts", "#1e6b34", "middle")
    for n, q in enumerate(HALL["sections"]): text(q["cx"], -1.3, str(q["n"]), "#444", "middle")
    b = PAULDRON["after"][0]
    for x, z in PAULDRON_AFTER.values(): box((x+b[0], x+b[1], z+b[4], z+b[5]), "#bfe5c6", "#1e6b34", w=2)
    text(-11.2, 4.3, "pauldrons, new size and place", "#1e6b34")
    for n in range(3):
        a = 12.8+n*4.05; box((a, a+2.85, -8.25, -1.05), "none", "#2458c5", "8 5", 3); text(a+1.4, -4.6, "aisle %d" % (7+n), "#2458c5", "middle")
    c = W["chest_storage"]["position"]
    for q in CHEST["after"]: box((c[0]+q[0], c[0]+q[1], c[2]+q[4], c[2]+q[5]), "none", "#1e6b34", "", 2)
    text(-13.6, 25.2, "chest at its new size (outline)", "#1e6b34")
    text(9.5, 36, "robot and gantry: unchanged")
    o.append("</svg>")
    (HERE / "F3-space.svg").write_text("\n".join(o)+"\n")


# ---------------------------------------- pauldron stands with their platforms
def stand_gaps(left, right, state="after"):
    """Smallest gap to: other equipment, each other, spawn square, and for the ride platforms
    (1.5 m square, hung outboard of each load) the other pauldron and the other equipment."""
    b = PAULDRON[state][0]
    load = {k: (x+b[0], x+b[1], z+b[4], z+b[5]) for k, (x, z) in (("left", left), ("right", right))}
    T, R = LAYOUT["crane"]["tasks"], LAYOUT["crane"]["ride"]["routes"]
    deck = {}
    for k, (x, z) in (("left", left), ("right", right)):
        pts = T[k+"_pauldron"]["magnetic_points"].values()
        c = x+sum(q[0] for q in pts)/2+R[k+"_pauldron"]["side"][0]*R[k+"_pauldron"]["offset"]
        deck[k] = (c-.75, c+.75, z-.75, z+.75)
    others = [q for uid, u in UNITS.items() if uid != "pauldron_stores" for q in u.rects]
    others.append(tuple(W["orientation"]["balcony"]["deck"]))
    near = lambda a: min(zones.gap(a, q) for q in others)
    spawn = zones.KEEP_CLEAR["hangar_spawn"]
    return dict(equipment=min(near(q) for q in load.values()), each_other=zones.gap(*load.values()), spawn=min(zones.gap(q, spawn) for q in load.values()),
                platform_to_load=min(zones.gap(deck["left"], load["right"]), zones.gap(deck["right"], load["left"])), platform_to_equipment=min(near(q) for q in deck.values()))


def stands():
    today = [(s["x"], s["z"]) for s in HALL["stands"]]
    fmt = lambda g: ", ".join(f"{k} {v:.2f}" for k, v in g.items())
    print("PAULDRON STANDS with ride platforms")
    print("  today:       ", fmt(stand_gaps(*today, "before")))
    print("  bigger only: ", fmt(stand_gaps(*today)))
    x0, x1, z0, z1 = zones.ZONES["stores"]["rects"][0]
    spots = [(round(x0+.85+.2*i, 2), round(z0+.95+.2*j, 2)) for i in range(33) for j in range(64)]
    spots = [q for q in spots+today if q[0]+.835 <= x1 and q[1]+.95 <= z1]
    far, good = (99, 99), {}
    for k in (0, 1):          # first each stand on its own, then the pairs, nearest to today's places first
        single = []
        for q in spots:
            g = stand_gaps(*((q, far) if k == 0 else (far, q)))
            if g["equipment"] >= .75 and g["spawn"] > 0 and g["platform_to_equipment"] >= .20: single.append((math.dist(q, today[k]), q))
        good[k] = sorted(single)
    best_move = None
    for m, a in good[0]:
        for n, b in good[1]:
            if best_move and m+n >= best_move[0]: break
            g = stand_gaps(a, b)
            if g["each_other"] >= .75 and g["platform_to_load"] >= .40: best_move = (m+n, a, b, g)
    print("  smallest move that clears:", best_move and (best_move[1], best_move[2], fmt(best_move[3])))


def big_parts():
    """Leg parts too big for a shelf: floor lying flat and standing on edge with 0.75 m to walk past."""
    sizes = glb_sizes()
    fams = [f for c, _ in leg_remaining(sizes).values() for f in c.get("floor", [])]
    flat = sum(sizes[f][0][0]*sizes[f][0][1] for f in fams)
    edge = sum(sizes[f][0][0]*sizes[f][0][2] for f in fams)
    print("BIG PARTS  leg: %d parts, %.0f m2 lying flat, %.0f m2 standing on edge" % (len(fams), flat, edge))
    # Estimate for the rest: the same share of each envelope's outer surface as the leg's (1.5 x 1.5 x 8.2 m).
    skin = lambda a, b, c: 2*(a*b+b*c+a*c)
    rate = edge/skin(1.5, 1.5, 8.2)
    est = dict(chest=skin(4.80, 2.85, 4.32), backpack=skin(2.4, 1.0, 2.8), arms=2*(skin(1.25, 1.25, 5.5)+skin(1.67, 1.90, 2.20)), head=skin(2, 1.8, 2))
    est = {k: rate*v for k, v in est.items()}
    est["right leg"] = edge
    print("  estimate on edge:", ", ".join(f"{k} {v:.0f}" for k, v in est.items()), "; all with the left leg %.0f m2" % (edge+sum(est.values())))
    for z in ("stores", "assembly_stores", "structural_stock", "staging"):
        area = sum((q[1]-q[0])*(q[3]-q[2]) for q in zones.ZONES[z]["rects"])
        print("  zone %-17s %4.0f m2" % (z, area))


if __name__ == "__main__":
    todo = sys.argv[1:] or ["all"]
    for name in ("core", "hall", "routes", "stands", "frees", "big_parts", "svg"):
        if (name in todo or "all" in todo) and name in globals():
            globals()[name]()
