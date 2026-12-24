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
    stocked = {f for c in HALL["columns"] for f in c["families"] if f} | set(HALL["fasteners"]["families"])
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


if __name__ == "__main__":
    todo = sys.argv[1:] or ["all"]
    for name in ("core", "hall", "routes", "frees", "svg"):
        if (name in todo or "all" in todo) and name in globals():
            globals()[name]()
