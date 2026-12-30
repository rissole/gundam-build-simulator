"""Do the frames fit? Real triangles of the chamber, the wedge pair and the ring stand against the
shapes of spec.json. Metres. Engine axes P, Q, A; the pair in its level bell axes U, V, W.
python3 -B models/rigs/chamber-frames/fit.py"""
import csv, json, math, struct, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT/"design/game/workshop-upper-body"))
import WB4 as B
S = json.loads((HERE/"spec.json").read_text())["fit"]
DENSITY = (("rubber", 1200), ("ceramic", 3800), ("alumin", 2700), ("titan", 4500), ("copper", 8900), ("bronze", 8800), ("brass", 8500), ("", 7850))
MATERIAL = {r["part_no"]: r["material"] for r in csv.DictReader(open(ROOT/"design/torso/backpack/parts/chamber.csv"))}
bad = []
def ask(ok, say):
    print("  " if ok else "NO", say)
    if not ok: bad.append(say)

def parts(group):
    """Pieces of the first engine: 'body' is pages 3 to 14, 'pair' pages 1 and 2."""
    for uid, s in B.REG["sources"].items():
        if s["sub"] != "chamber" or s["unit"] != 1: continue
        seat = s["seat"]; pn = seat.split("@")[0]
        q = next((q for q in B.C.pieces if q.pn in (seat, pn)), None)
        page = "c1" if "@track" in seat or "@catch" in seat else q.page
        if (page in ("c1", "c2")) == (group == "pair") and page != "c15": yield uid, MATERIAL.get(pn, "steel")
def balance(group):
    m, c = 0., [0., 0., 0.]
    for uid, material in parts(group):
        v, tris = B.mesh(uid); d = next(d for k, d in DENSITY if k in material)
        for t in tris:
            a, b, e = (v[i] for i in t)
            w = d*(a[0]*(b[1]*e[2]-b[2]*e[1])-a[1]*(b[0]*e[2]-b[2]*e[0])+a[2]*(b[0]*e[1]-b[1]*e[0]))/6
            m += w; c = [x+w*(i+j+k)/4 for x, i, j, k in zip(c, a, b, e)]
    return m, [x/m for x in c]
def solid(group):
    out = []
    for uid, _ in parts(group):
        v, tris = B.mesh(uid); v = [B.W.level(p) for p in v] if group == "pair" else v
        out += [(uid, tuple(v[i] for i in t)) for t in tris]
    return out
def hits(tris, boxes, move):
    """Which pieces enter the boxes, once `move` has brought them into the boxes' own frame."""
    found = set()
    for uid, t in tris:
        if uid in found: continue
        t = [move(p) for p in t]
        for box in boxes:
            if all(min(p[i] for p in t) < box[i][1]-1e-5 and max(p[i] for p in t) > box[i][0]+1e-5 for i in range(3)):
                if B.window(t, [(lo+1e-5, hi-1e-5) for lo, hi in box]): found.add(uid); break
    return sorted(found)
def beside(tris, az, inner):
    """Only what can come near a finger or hook at that bearing: the sweeps try the rest for nothing."""
    out = []
    for u, t in tris:
        q = [B.local(p, az) for p in t]
        if max(p[0] for p in q) > inner and min(p[1] for p in q) < .2 and max(p[1] for p in q) > -.2: out.append((u, t))
    return out
def turn2(x, y, deg): c, s = B.trig(deg); return x*c-y*s, x*s+y*c

def body():
    tris = solid("body"); f = S["body"]; pivot = f["pivot_A"]
    m, c = balance("body"); print("chamber %.0f kg, balance point P %.3f Q %.3f A %.3f, %.0f mm above the axis" % (m, *c, 1000*(c[2]-pivot)))
    reach = max(math.hypot(p[1], p[2]-pivot) for _, t in tris for p in t)
    ask(reach < f["swing"], "turning, the chamber reaches %.3f from the axis" % reach)
    wide = max(math.hypot(*p[:2]) for _, t in tris for p in t)
    ask(f["collar_r"][0]-wide > .015, "collar on and off: %.0f mm round the widest piece" % (1000*(f["collar_r"][0]-wide)))
    near = [(u, t) for u, t in tris if min(p[2] for p in t) < -1.60]
    for az in f["bearings"]:
        by = beside(near, az, .36)
        for name in ("upper", "lower"):
            g = f[name]; pr, pa = g["pin"]
            for step in range(0, g["open"]+1, 5):
                turn = step*g["way"]
                def move(p):
                    r, t, a = B.local(p, az); x, y = turn2(r-pr, a-pa, -turn); return x+pr, t, y+pa
                got = hits(by, g["boxes"], move)
                if got: ask(False, f"{name} finger at {az}, {step} open, runs into {got}")
            r, t = g["seat"]; faces = [q for u in B.group("BP-161") for q in (lambda v, ts: [[B.local(v[i], az) for i in k] for k in ts])(*B.mesh(u))]
            for side in ((t,) if name == "upper" else (t, [-t[1], -t[0]])):
                try: B.bearing(faces, r, side, g["face"])
                except AssertionError as e: ask(False, f"{name} finger at {az} bears on {e.args[0][-1]:.2f} of its pad")
            out = min(turn2(x-pr, y-pa, g["open"]*g["way"])[0]+pr for b in g["boxes"] for x in b[0] for y in b[2])
            if az == f["bearings"][0]: ask(out > .505, "%s finger open: %.0f mm outside the armour ring" % (name, 1000*(out-.5)))
    print("  fingers swept every 5 degrees at", f["bearings"])

def landing():
    tris = [(u, t) for u, t in solid("body") if max(p[2] for p in t) > -1.05]; l = S["landing"]
    for az in l["bearings"]:
        rim = [x for u in B.group("BP-178") for x in (lambda v, ts: [[B.local(v[i], az) for i in k] for k in ts])(*B.mesh(u))]
        try: B.bearing(rim, [l["r"]-.006, l["r"]+.006], [-.006, .006], -.9)
        except AssertionError as e: ask(False, f"guide pad {az}: {e.args[0][-1]:.2f} borne")
        # Turned over, height over the bed is .140 + (-.9 - A). 3 mm more than each solid is tried.
        for name, boxes in (("pad", l["pad"]), ("stool", l["stool"])):
            r0 = l["r"] if name == "pad" else .425
            grown = [[[b[0][0]+r0-.003, b[0][1]+r0+.003], [b[2][0]-.003, b[2][1]+.003], [b[1][0]-.003, b[1][1]+(0 if b[1][1] == .14 else .003)]] for b in boxes]
            got = hits(tris, grown, lambda p: (*B.local(p, az)[:2], .14-.9-p[2]))
            if got: ask(False, f"{name} at {az} is within 3 mm of {got}")
    inside = [math.hypot(*p[:2]) for u in B.group("BP-157") for p in B.mesh(u)[0] if p[2] < -1.90]
    ask(min(inside) > l["r"]+l["pad"][0][0][1]+.003, "the upright flare stands %.0f mm clear round the guide pads" % (1000*(min(inside)-l["r"]-l["pad"][0][0][1])))

def stand(bearing):
    """The ring stand under a level ring, its arm at that bearing, in U, V, W."""
    d, blob = B.W.read(ROOT/"models/workshop/output/ring_stand.glb"); out = []
    for n in d["nodes"]:
        mesh = d["meshes"][n["mesh"]]; v = []
        for p in mesh["primitives"]:
            a = d["accessors"][p["attributes"]["POSITION"]]; w = d["bufferViews"][a["bufferView"]]
            at = w.get("byteOffset", 0)+a.get("byteOffset", 0)
            v += [struct.unpack_from("<3f", blob, at+i*w.get("byteStride", 12)) for i in range(a["count"])]
        by = bearing-180 if n["name"] in ("Arm", "Yoke") else 0
        v = [(*[a+b for a, b in zip(turn2(x, -z, by), (.018, 0))], y+.207) for x, y, z in v]
        out += [("stand "+n["name"], tuple(v[i] for i in t)) for t in B.indices_for(d, blob, n, len(v))]
    return out
def pair():
    f = S["pair"]; tris = solid("pair"); st = stand(f["stand_arm"]); u0, w0 = f["pivot"]
    m, c = balance("pair"); c = B.W.level(c); print("pair %.0f kg, balance point U %.3f V %.3f W %.3f, %.0f mm from the axis" % (m, *c, 1000*math.hypot(c[0]-u0, c[2]-w0)))
    reach = max(math.hypot(p[0]-u0, p[2]-w0) for _, t in tris for p in t); ask(reach < f["swing"], "turning, the pair reaches %.3f from the axis" % reach)
    h = f["hook"]; R = h["shaft_r"]
    def moved(az, swing, drop):
        swing *= h["fold"][str(az)]
        def move(p):
            r, t, w = B.local(p, az); x, y = turn2(r-R, t, swing); return x+R, y, w+drop
        return move
    poses = [(s, h["rise"]) for s in range(0, h["swing"]+1, 5)]+[(0, h["rise"]*k/8) for k in range(8)]
    for az in f["bearings"]:
        by = beside(tris+st, az, .36)
        for swing, drop in poses:
            got = hits(by, h["boxes"], moved(az, swing, drop))
            if got: ask(False, f"hook {az}, swung {swing}, {1000*drop:.0f} down, runs into {got}")
        # Folded, straight down past everything from .7 above.
        folded = [[b[0], b[1], [b[2][0], b[2][1]+.55]] for b in h["boxes"]]
        got = hits(by, folded, moved(az, h["swing"], h["rise"]))
        if got: ask(False, f"folded hook {az} on its way down meets {got}")
        tooth = hits([x for x in by if x[0][:5] != "stand"], [h["tooth"]], moved(az, 0, 0))
        if tooth: ask(False, f"tooth {az} meets {tooth}")
        ring = B.faces("BP-151", az, True)
        for r, at in ((h["heel"], .06), (h["bite"], .17), (h["bite"], .21)):
            try: B.bearing(ring, r, h["width"], at)
            except AssertionError as e: ask(False, f"hook {az} at W {at} bears on {e.args[0][-1]:.2f}")
    print("  hooks swept through swing and rise at", f["bearings"], "with the ring stand's arm at", f["stand_arm"])
    # The collar: its sector boxes, down over the wedge ring and the stand with 8 mm round it.
    lo, hi = f["collar_r"]; w1, w2 = f["collar_w"]; gap = f["gap"]; worst = 9
    for _, t in tris+st:
        n = 6
        for i in range(n+1):
            for j in range(n+1-i):
                k = n-i-j; p = [(i*a+j*b+k*e)/n for a, b, e in zip(*t)]
                if p[2] < w1-.008: continue
                r, az = math.hypot(*p[:2]), math.degrees(math.atan2(p[1], p[0])) % 360
                if gap[0] < az < gap[1]: worst = min(worst, r*math.radians(min(az-gap[0], gap[1]-az))) if lo-.008 < r else worst
                else: worst = min(worst, lo-r) if r < hi+.02 else worst
    ask(worst > .008, "collar going down: %.0f mm to the pair and the stand" % (1000*worst))
    # Coming off it goes straight up while the ring leans 8.85 degrees.
    lean = math.tan(math.radians(8.85)); off = min(lo-math.hypot(p[0]-(-(w1-p[2])*lean if p[2] < w1 else 0), p[1]) for _, t in tris for p in t if p[2] <= w2)
    ask(off > .008, "collar coming off: %.0f mm" % (1000*off))

def marks():
    for az in S["marks"]["bearings"]:
        w = S["marks"]["half"]; n = 0
        for u in B.group("BP-157"):
            v, ts = B.mesh(u)
            for k in ts:
                t = [B.local(v[i], az) for i in k]
                if B.window(t, [(.4775, .4785), (-w, w), (-1.96, -1.80)]): zs = [p[2] for p in t]; n += 1; top = max(zs)
        holes = [abs((a-az+180) % 360-180) for a in B.C.holes16]
        ask(n and min(holes) > 8, f"mark {az}: flange edge up to A {top:.3f}, next screw hole {min(holes):.2f} degrees off")
if __name__ == "__main__":
    for part in (body, landing, pair, marks): print(part.__name__); part()
    print("PASS" if not bad else f"{len(bad)} FAULTS"); sys.exit(bool(bad))
