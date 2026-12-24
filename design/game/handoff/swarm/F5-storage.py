"""F5: compare three ways to store the rest of the Gundam's parts.

    python3 design/game/handoff/swarm/F5-storage.py empties|room|now|rides|svg|all

Reads the generated layout, the game's part definitions and F3-space.py; writes only F5-A.svg,
F5-B.svg and F5-C.svg (svg, all). World metres: x east, z toward the gantry. One column is 0.8 m.
"""
import collections
import copy
import importlib.util
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parents[3] / "game/workshop/assets"
spec = importlib.util.spec_from_file_location("f3", HERE / "F3-space.py")
f3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(f3)
HALL, LAYOUT, zones = f3.HALL, f3.LAYOUT, f3.zones
AISLES = sorted(HALL["sections"], key=lambda s: s["n"])
read = lambda name: json.load(open(ASSETS / name))


# ------------------------------------------- the game's definitions, as workshop_content.gd merges them
def _fields(target, patch):
    for f in patch.get("remove", []): target.pop(f, None)
    target.update(copy.deepcopy(patch.get("set", {})))


def _apply(data, overlay):
    for s in ("parts", "assemblies"): data[s].update(copy.deepcopy(overlay.get(s, {})))
    for i, p in overlay.get("assembly_patches", {}).items():
        d = data["assemblies"][i]; _fields(d, p)
        for s, q in p.get("slots", {}).items(): _fields(d["slots"][s], q)
        d["slots"].update(copy.deepcopy(p.get("add_slots", {})))
        for n, q in p.get("manual_replace", {}).items(): d["manual"][int(n)] = copy.deepcopy(q)
        d["manual"] += copy.deepcopy(p.get("manual_append", []))
    for i, titles in overlay.get("manual_removals", {}).items():
        d = data["assemblies"][i]; d["manual"] = [q for q in d["manual"] if q.get("title", "") not in titles]


def definitions():
    """(definitions, stocked parts, {assembly id: definition id})."""
    cfg, data = read("pitch-workshop.json"), read("assembly-definitions.json")
    robot, room, hip, foot = read("robot-content.json"), read("orientation-content.json"), read("hip-workshop.json"), read("foot-build-content.json")
    for o in (read(cfg["definitions"].split("/")[-1]), read("leg-prototype-definitions.json"), read("robot-definitions.json"), read("foot-build-definitions.json"), room): _apply(data, o)
    for k in hip["retire_kinds"]: data["parts"].pop(k)
    _apply(data, hip)
    parts = [p for p in cfg["parts"]+robot["parts"]+room["items"] if p["instance_id"] not in hip["retire_items"]]+hip["items"]+foot["parts"]
    for name in ("leg-wiring.json", "leg-armour.json"):
        o = read(name); _apply(data, o); parts += o["items"]
    owners = robot["parents"]+room["parents"]+hip["parents"]+[cfg["parent"]]
    owners += [b for b in cfg["builds"]+robot.get("builds", [])+hip["builds"]+room["builds"] if b["id"] not in foot["remove_builds"]]+foot["builds"]
    return data, parts, {o["id"]: o["definition"] for o in owners}


# -------------------------------------------------------- when each column is empty
CHAPTERS = [c for c in read("manual-chapters.json")["chapters"] if "steps" in c]
ORDER = [c["id"] for c in CHAPTERS]
SUPPLIED = ("right_foot", "right_pad_1", "right_pad_2", "right_pitch")      # stock_policy.gd RIGHT_FOOT


def last_use():
    """(family -> index of the last chapter that fits one, families that can come off after docking, stock left over)."""
    data, parts, ids = definitions()
    page = {}
    for c in CHAPTERS:
        for owner, n in c["steps"]: page.setdefault((owner, n), ORDER.index(c["id"]))
    fam = {k: v["family"] for k, v in data["parts"].items()}
    last, open_after, slots = {}, collections.defaultdict(set), collections.Counter()
    for owner, d in ids.items():
        d = data["assemblies"][d]; at = {}
        for n, p in enumerate(d.get("manual", [])):
            for s in p.get("slots", []): at.setdefault(s, page.get((owner, n), -1))
        for sid, s in d["slots"].items():
            if "assembly" in s: continue
            f = fam[s["accepts"]]; slots[f] += 1
            if owner not in SUPPLIED: last[f] = max(last.get(f, -1), at.get(sid, -1))
            if s.get("access_policy", d.get("access_policy")) == "mounted": open_after[f].add(owner)
    stock = collections.Counter(fam[p["kind"]] for p in parts if p.get("location", "bin") == "bin")
    return last, open_after, {f: n-slots[f] for f, n in stock.items() if n > slots[f]}


def width(c): return f3.WIDTH.get(c["type"], 1)


def column_ends():
    last = last_use()[0]
    return [(c, max(last[f] for f in c["families"] if f)) for c in HALL["columns"]]


def empties():
    ends, (last, open_after, over) = column_ends(), last_use()
    print("EMPTIES  columns with no part left, after each chapter that empties any (aisles 1-6, then total of 126)")
    free = [f3.hall_use()[s["id"]]["free"] for s in AISLES]
    print("  free today        ", free, sum(free))
    for i, name in enumerate(ORDER):
        if any(e == i for _, e in ends):
            row = [sum(width(c) for c, e in ends if c["section"] == s["id"] and e <= i)+f for s, f in zip(AISLES, free)]
            print(f"  {name:18}", row, sum(row))
    print("  stock left over when the robot is finished:", over or "none, every stocked part is fitted")
    late = [(s["n"], c["type"], [f for f in c["families"] if f], ORDER[e]) for s in AISLES[:4] for c, e in ends if c["section"] == s["id"] and e > ORDER.index("pelvis_delivery")]
    print("  foot and hip columns still in use after the hip is delivered:")
    for row in late: print("   ", *row)
    groups = collections.Counter(o for s in AISLES[:5] for c in HALL["columns"] if c["section"] == s["id"] for f in c["families"] if f for o in open_after.get(f, ()))
    print("  groups whose parts can come off after their section is docked (part types on shelves):", dict(groups))


# --------------------------------------------------------- room against need
def need():
    """F3's estimate per section, in columns at today's density."""
    use = f3.hall_use(); parts = f3.leg_remaining(f3.glb_sizes()); pool = collections.Counter()
    leg = {k: f3.columns({m: len(f) for m, f in c.items()}) for k, (c, _) in parts.items()}
    for c, _ in parts.values(): pool.update({m: len(f) for m, f in c.items()})
    lane = f3.columns(pool); engines = leg["L3"]+leg["L4"]+leg["L5"]; arm = 17+lane-engines-leg["L6"]+12
    return collections.OrderedDict(left_leg=lane, right_leg=6, core=4, chest=use["hip_1"]["columns"]+use["hip_2"]["columns"], backpack=engines, left_arm=arm, right_arm=4, head=12)


REPLACED = dict(chest=1, backpack=2, left_arm=12, head=9)       # prototype columns each section replaces
DENSER = 102/120                                                # F3: third decks on the new bays


def staging_shelf():
    """Columns option C keeps once the crane ride platforms have their landing places."""
    x0, x1, z0, z1 = SHELF
    bays = [(z0+.8*i, z0+.8*(i+1)) for i in range(9)]
    return 2*sum(all(not (x0 < q[1] and q[0] < x1 and a < q[3] and q[2] < b) for q in platforms().values()) for a, b in bays)


def room():
    n, use = need(), f3.hall_use()
    today = sum(u["free"] for u in use.values())+13             # 13: F3's third decks on today's bays
    ends = column_ends()
    foot_hip = [(c, e) for c, e in ends if c["section"][:3] in ("foo", "hip")]
    early = sum(width(c) for c, e in foot_hip if e <= ORDER.index("hip_armour")); both = sum(width(c) for c, e in foot_hip)
    limbs = 17; legs = round(DENSER*(n["left_leg"]+n["right_leg"]))
    print("ROOM  columns, running total in the order the sections get built; need after third decks (F3), +-30%")
    print("  section     need  today+decks    A    B    C as drawn / clear of the crane")
    total = 0
    for s in n:
        total += n[s]-REPLACED.get(s, 0); t = round(DENSER*total)
        a = today+63 if s == "head" else today
        b = today+early if s in ("left_leg", "right_leg") else today+both+limbs+legs
        print(f"  {s:10} {t:4}  {today:11} {a:5} {b:4} {today+18:6} / {today+staging_shelf()}")
    print("B  each pair of aisles (42 columns): stock on it after the change, today's density / third decks / third decks +30%")
    for name, parts in (("1-2 after the foot", ("core", "chest")), ("3-4 after the hip and docking", ("left_arm", "right_arm")), ("5-6 after both legs", ("backpack", "head"))):
        k = sum(n[p] for p in parts); print(f"  {name:30} {'+'.join(parts):20} {k:3} / {k*DENSER:.0f} / {k*DENSER*1.3:.0f}")
    k = n["left_leg"]+n["right_leg"]
    print(f"  5-6 before that: today's leg stock 17 + the rest of both legs {k*DENSER:.0f} = {17+k*DENSER:.0f}, less 4 for five large places found in aisle 5 (now)")
    print(f"  shelves today's shoulder, head, chest and backpack stock must leave first: {sum(REPLACED.values())} columns; aisles 1-2 empty at least {sum(width(c) for c, e in ends if c['section'][:4]=='foot' and e<=ORDER.index('left_foot_sole'))} when the foot is done")


# ------------------------------------------------------------ what fits now
def on_shelf(size, degrees):
    """Width, height, depth of a part turned as the hall shows it (Godot's YXZ order)."""
    a, b, c = [math.radians(v) for v in degrees]
    x = [[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]
    y = [[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]
    z = [[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]
    mul = lambda p, q: [[sum(p[i][k]*q[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    m = mul(mul(y, x), z)
    return [round(sum(abs(m[i][k])*size[k] for k in range(3)), 2) for i in range(3)]


def now():
    """Aisle 5's large places: decks at 0.35 and 1.15 m; a third at 1.95 m needs the part below it under 0.78 m tall."""
    paths = sorted((f3.ROOT / "models").glob("leg-*/output/*.glb"))
    size = lambda f: next(filter(None, (_box(p, f) for p in paths)), None)
    print("NOW  aisle 5 large bays, lower and upper part as they lie: width, height, depth")
    for c in HALL["columns"]:
        if c["section"] == "limbs_torso" and c["type"] == "L":
            out = [(f, on_shelf(size(f), HALL["rotations"].get(f, [0, 0, 0]))) for f in c["families"]]
            print("  ", out, "third deck fits" if out[1][1][1] <= .78 else "no third deck")
    left = f3.leg_remaining(f3.glb_sizes())
    for k in ("L1", "L3"): print("  ", k, {m: [(f, [round(v, 2) for v in size(f)]) if m != "floor" and size(f) else f for f in fams] for m, fams in left[k][0].items()})
    spare = collections.Counter()
    for c in HALL["columns"]:
        if c["section"] == "limbs_torso" and c["type"] in "sc": spare[c["type"]] += f3.SLOTS[c["type"]]-sum(1 for f in c["families"] if f)
    print("   empty shelf places and drawers in aisle 5:", dict(spare))


def _box(path, family):
    data, _ = f3.glb_io.read(path); out = None
    for n in data.get("nodes", []):
        if n.get("name", "").startswith(family) and "mesh" in n:
            pts = [data["accessors"][p["attributes"]["POSITION"]] for p in data["meshes"][n["mesh"]]["primitives"]]
            s = tuple(max(a["max"][k] for a in pts)-min(a["min"][k] for a in pts) for k in range(3))
            if out is None or max(s) > max(out): out = s
    return out


# ---------------------------------------------------- crane ride platforms in staging
SHELF = (16.6, 17.8, -8.25, -1.05)          # F3's double-sided shelf: 1.5 m from the cassette and from the right foot store


def platforms():
    """The ride platform's square (crane_ride.gd DECK_HALF 0.75) where it lands beside each load in staging."""
    out = {}
    for key, end in (("cassette", "source"), ("right_foot", "source"), ("empty_pallet", "receiver")):
        t, r = LAYOUT["crane"]["tasks"][key], LAYOUT["crane"]["ride"]["routes"][key]
        p, m = t[end+"_pose"]["position"], list(t["magnetic_points"].values())
        x = p[0]+sum(q[0] for q in m)/len(m)+r["side"][0]*r["offset"]; z = p[2]+sum(q[2] for q in m)/len(m)
        out[key] = (x-.75, x+.75, z-.75, z+.75)
    return out


def rides():
    print("RIDES  option C's shelf x %.2f..%.2f against the crane platforms that land in staging" % SHELF[:2])
    for k, q in platforms().items(): print(f"  {k:13} x {q[0]:.2f}..{q[1]:.2f}, z {q[2]:.2f}..{q[3]:.2f}: overlaps the shelf by {min(q[1], SHELF[1])-max(q[0], SHELF[0]):.2f} m")
    print("  columns clear of all three:", staging_shelf(), "of 18")


# ------------------------------------------------------------------- pictures
COL = dict(foot="#e0a85a", hip="#5f9bd1", legs="#6fb39d", chest="#d77a61", arms="#8d7cc3", backhead="#c9a227", old="#c9c4d8")
K = 24


def strip(o, dy, fill, title, extra=None):
    X = lambda x: round((x+13.85)*K+12, 1); Z = lambda z: round((z+8.85)*K+dy, 1)
    o.append(f'<text x="12" y="{dy-10}" font-size="15" font-weight="bold">{title}</text>')
    o.append(f'<rect x="{X(-13.85)}" y="{dy}" width="{39.7*K}" height="{10.4*K}" fill="#fafafa" stroke="#444"/>')
    for s in AISLES:
        cells = [(s["x1"], s["x1"]+.6, s["z1"]-.8*(i+1), s["z1"]-.8*i) for i in range(9)]
        cells += [(s["x1"]-.1-.85*(i+1), s["x1"]-.1-.85*i, s["z0"]-.6, s["z0"]) for i in range(3)]
        cells += [(s["x0"]-.6, s["x0"], s["z0"]+.8*i, s["z0"]+.8*(i+1)) for i in range(9)]
        colours, label = fill[s["n"]]
        for q, c in zip(cells, colours+["#fff"]*21):
            o.append(f'<rect x="{X(q[0])}" y="{Z(q[2])}" width="{round((q[1]-q[0])*K,1)}" height="{round((q[3]-q[2])*K,1)}" fill="{c}" stroke="#888" stroke-width=".7"/>')
        for i, t in enumerate([str(s["n"])]+label): o.append(f'<text x="{X(s["cx"])}" y="{Z(-5.6)+i*15}" text-anchor="middle" font-size="{15 if i == 0 else 12}">{t}</text>')
    if extra: extra(o, X, Z)


def rect(o, X, Z, q, fill, stroke, dash="", w=1.5):
    o.append(f'<rect x="{X(q[0])}" y="{Z(q[2])}" width="{round((q[1]-q[0])*K,1)}" height="{round((q[3]-q[2])*K,1)}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"'+(f' stroke-dasharray="{dash}"' if dash else "")+"/>")


def text(o, X, Z, x, z, t, c="#222", a="middle"): o.append(f'<text x="{X(x)}" y="{Z(z)}" fill="{c}" text-anchor="{a}">{t}</text>')


def staging(o, X, Z, gone=False):
    for uid, name, dz in (("arm_cassette", "arm cassette", 0), ("right_foot_store", "right foot", 0), ("pallet_rest", "pallet", 0), ("right_arm_store", "right arm", 0)):
        q = f3.UNITS[uid].box(); rect(o, X, Z, q, "#f3b6b0" if gone else "#dcdcdc", "#b03a2e" if gone else "#999")
        for i, w in enumerate(name.split() if not gone else []): text(o, X, Z, (q[0]+q[1])/2, (q[2]+q[3])/2+.5*i, w)


def save(name, o, height):
    head = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 978 {height}" font-family="sans-serif" font-size="12"><rect width="978" height="{height}" fill="#fff"/>'
    (HERE / name).write_text("\n".join([head]+o+["</svg>"])+"\n")


def svg():
    use = f3.hall_use(); n = need(); t = lambda *k: round(DENSER*sum(n[i] for i in k))
    u = lambda sid, c: [c]*use[sid]["columns"]
    today = {1: (u("foot_1", COL["foot"]), ["Foot"]), 2: (u("foot_2", COL["foot"]), ["Foot"]), 3: (u("hip_1", COL["hip"]), ["Hip"]), 4: (u("hip_2", COL["hip"]), ["Hip"]),
             5: ([COL["legs"]]*17+[COL["old"]]*3, ["Legs"]), 6: ([COL["old"]]*21, ["Shoulders,", "head"])}

    def a(o, X, Z):
        staging(o, X, Z, True)
        for i in range(3):
            x = 12.8+4.05*i; rect(o, X, Z, (x, x+2.85, -8.25, -1.05), "none", "#2458c5", "7 4", 2.5); text(o, X, Z, x+1.42, -5.2, str(7+i), "#2458c5"); text(o, X, Z, x+1.42, -4.6, "new aisle", "#2458c5")
        text(o, X, Z, 19, .9, "red: must go first (cassette, right foot, pallet, right arm)", "#b03a2e")
    o = []; strip(o, 40, today, "A. Longer parts hall: 63 more columns, but only once the arms and right foot are built by hand", a); save("F5-A.svg", o, 305)

    def c(o, X, Z):
        staging(o, X, Z); rect(o, X, Z, SHELF, "none", "#2458c5", "7 4", 2.5)
        for q in platforms().values(): rect(o, X, Z, q, "#f3b6b088", "#b03a2e")
        text(o, X, Z, 17.2, .3, "blue: new shelf", "#2458c5"); text(o, X, Z, 17.2, .9, "red: where the crane platform lands", "#b03a2e")
    o = []; strip(o, 40, today, f"C. One double-sided shelf in staging: 18 columns drawn, {staging_shelf()} clear of the crane", c); save("F5-C.svg", o, 305)

    legs = 17+t("left_leg", "right_leg")-4; spill = max(0, legs-42)
    start = {**today, 4: (u("hip_2", COL["hip"])+[COL["legs"]]*spill, ["Hip"]), 5: ([COL["legs"]]*21, ["Legs"]), 6: ([COL["legs"]]*min(21, legs-21), ["Legs"])}
    pair = lambda k, colour: ([colour]*min(21, k), [colour]*max(0, k-21))
    ch, ar, bh = pair(t("core", "chest"), COL["chest"]), pair(t("left_arm", "right_arm"), COL["arms"]), pair(t("backpack", "head"), COL["backhead"])
    after = {1: (ch[0], ["Chest", "and core"]), 2: (ch[1], ["Chest"]), 3: (ar[0], ["Arms"]), 4: (ar[1], ["Arms"]), 5: (bh[0], ["Backpack"]), 6: (bh[1], ["Head"])}
    o = []; strip(o, 40, start, "B. Refill: no new shelves. At the start", staging); strip(o, 335, after, "The same shelves once both legs hang (white: room to spare)", staging); save("F5-B.svg", o, 600)


if __name__ == "__main__":
    todo = sys.argv[1:] or ["all"]
    for name in ("empties", "room", "now", "rides", "svg"):
        if name in todo or "all" in todo: globals()[name]()
