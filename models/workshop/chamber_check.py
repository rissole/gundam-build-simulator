"""The chamber ring stand's and the low bed's sizes and check. Plain Python, no Blender:

    python3 models/workshop/chamber_check.py stand|bed [FOLDER]          # FOLDER holds the GLBs, output/ if none is named

Prints PASS, or each fault with its place. Godot axes, metres, +Y up, the player on +Z.
Stand: origin at the point the ring turns about, .600 over the bench pad. At rest the arm stands to the player's left (-X).
Bed: origin on the floor under the bed's middle. Stool: origin on the bed's top under its pad's middle, +X away from the ring's axis.
Briefs: design/game/workshop-look/model-briefs/WM1-ring-stand.md and WM1-chamber-bed.md
"""
import sys
from math import atan2, cos, degrees, floor, hypot, radians, sin
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from crane_teleporter_check import highest, points, read, solids                        # noqa: E402

# ---------------------------------------------------------------- stand
PAD_Y, PAD_X, PAD_Z = -.600, .240, .150       # the bench pad's face, and how far the foot reaches on it
SPHERE = .545                                 # the ring, turned any way with its knob pulled, stays inside .529
SPUN = .545                                   # the same ring spinning level, from below its lower edge up
REACH, HIGH = .645, .075                      # the next stand's arm is as long as this; and how high the arm reaches
SLIM = .090                                   # half the arm's and the yoke's thickness, outside the bearings
AXIS_X, SEAT_Y, SEAT_R = -.018, -.147, .477   # the ring's own axis, its lower edge, the middle of that edge
BORE, LAND = .4643, .465                      # inside its wall, and where its lower edge begins
JAWS = (45, 165, 285)                         # degrees from +X towards -Z
NOSE = (.436, -.1225, 6)                      # a jaw's nose in the bore: no further in, no higher (the catch pin is over it), degrees to each side
BALL = .540                                   # the cradle turns any way too, inside the arm
JAW = .496                                    # a jaw's outer end
LOW, UNDER = -.592, -.281                     # the lowest of the arm and of the yoke
STAND_MOST = 7000
KIT = {"slate", "deep_slate", "yellow", "steel", "bronze", "rubber", "graphite", "worn", "marking", "stripe"}
CELL = .004
DEPTH, PATCH = .0005, .0001                   # two paints this close in one plane flicker, over a patch of 1 cm2

# ---------------------------------------------------------------- bed
HALF, WIDE, TOP = 2.365, .560, .300           # half its length and width, and its true top
BASE = .100                                   # the foot frame's height
TIE = (.735, .915, .560, 1.850)               # x and z of the floor tie, .100 high
BEAMS = (-2.265, -1.195, -.015, 1.190, 2.265) # the middles of the cross beams
RINGS = (-1.785, -.605)                       # the wedge rings' axes, z 0
STOOL_R, STOOL_Y = .450, .140                 # a stool's distance from there, and its pad's face over the bed
FOOT = (.075, .055)                           # half its foot, along and across the radius
PAD = (.020, .024)                            # half the pad's true face, at least
TONGUE = (-.074, -.060, .154)                 # the stop inside the ring: from, to, no higher
GAP_FOOT = .012                               # nothing of the bed is higher than this under a stool's foot: .300 less a slot
BED_MOST, TIE_MOST, STOOL_MOST = 5000, 600, 500


class Faults(list):
    def __init__(self):
        super().__init__()
        self.seen = set()

    def no(self, what, p=None):
        if what not in self.seen:
            self.seen.add(what)
            self.append(what+("" if p is None else "  at (%.3f, %.3f, %.3f)" % tuple(p)))


def common(model, nodes, bad):
    for name in nodes:
        if name not in model or not model[name]["faces"]:
            bad.no(f"no mesh called {name}")
    for name, got in model.items():
        if name not in nodes:
            bad.no(f"{name}: not asked for")
        if max(abs(v) for v in got["at"]) > .0005 or abs(got["up"][1]-1) > 1e-5:
            bad.no(f"{name}: its origin is not the model's own, unturned", got["at"])
        if got["paints"]-KIT:
            bad.no(f"{name}: paint {sorted(got['paints']-KIT)}")
        open_, turned = solids(got["faces"])
        if open_:
            bad.no(f"{name}: {open_} edges don't close")
        for p in turned[:3]:
            bad.no(f"{name}: a solid inside out", p)
        for pair, p, area in shared(got["faces"], got["painted"]):
            bad.no(f"{name}: {pair} share a face, {area*1e4:.1f} cm2", p)
    return not any(line.startswith("no mesh") for line in bad)


def shared(faces, painted):
    """Where two paints lie in one plane, both seen: [(paints, place, area)]. The game's own test is
    workshop_paint_test.gd; this finds the same before the model gets there."""
    def cross(u, v):
        return (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])

    def dot(u, v):
        return u[0]*v[0]+u[1]*v[1]+u[2]*v[2]

    def less(u, v):
        return (u[0]-v[0], u[1]-v[1], u[2]-v[2])

    flat, bins = [], {}
    for face, paint in zip(faces, painted):
        n = cross(less(face[1], face[0]), less(face[2], face[0]))
        size = dot(n, n)**.5
        if size < 1e-12:
            continue
        n = tuple(v/size for v in n)
        axis = max(range(3), key=lambda i: abs(n[i]))
        low, high = ([f(p[i] for p in face) for i in range(3)] for f in (min, max))
        mine = (face, paint, n, axis, low, high)
        flat.append(mine)
        for k in range(floor((low[axis]-DEPTH)/.01), floor((high[axis]+DEPTH)/.01)+1):
            bins.setdefault((axis, n[axis] > 0, k), []).append(mine)

    def cut(a, b, axis):
        """The part of triangle a over triangle b, seen along the axis."""
        i, j = [k for k in range(3) if k != axis]
        out, other = list(a), [(p[i], p[j]) for p in b]
        turn = (other[1][0]-other[0][0])*(other[2][1]-other[0][1])-(other[1][1]-other[0][1])*(other[2][0]-other[0][0])
        for k in range(3):
            (x, y), (u, v) = other[k], other[(k+1) % 3]
            side = [((u-x)*(p[j]-y)-(v-y)*(p[i]-x))*(1 if turn > 0 else -1) for p in out]
            kept = []
            for m, p in enumerate(out):
                q, s, t = out[m-1], side[m-1], side[m]
                if (s < 0) != (t < 0):
                    kept.append(tuple(c+(d-c)*s/(s-t) for c, d in zip(q, p)))
                if t >= 0:
                    kept.append(p)
            out = kept
            if len(out) < 3:
                return []
        return out

    def buried(p, n):
        """Whether the first face met going out from there is another solid's inner side."""
        start, first = tuple(v+w*.00052 for v, w in zip(p, n)), None
        for (a, b, c), _, m, *_ in flat:
            d = dot(m, n)
            if abs(d) < 1e-9:
                continue
            t = dot(m, less(a, start))/d
            if t < 0 or first and t >= first[0]:
                continue
            q = tuple(v+w*t for v, w in zip(start, n))
            if all(dot(cross(less(v, u), less(q, u)), m) >= 0 for u, v in ((a, b), (b, c), (c, a))):
                first = (t, d)
        return bool(first) and first[1] > 0

    found, done = {}, set()
    for row in bins.values():
        row.sort(key=lambda f: f[4][(f[3]+1) % 3])
        for i, a in enumerate(row):
            along = (a[3]+1) % 3
            for b in row[i+1:]:
                if b[4][along] > a[5][along]:
                    break
                if a[1] == b[1] or (id(a), id(b)) in done or dot(a[2], b[2]) < .9999:
                    continue
                done.add((id(a), id(b)))
                if abs(dot(a[2], less(b[0][0], a[0][0]))) > DEPTH+1e-6:
                    continue
                piece = cut(a[0], b[0], a[3])
                if not piece:
                    continue
                sides = [cross(less(piece[k], piece[0]), less(piece[k+1], piece[0])) for k in range(1, len(piece)-1)]
                area = abs(sum(dot(s, a[2]) for s in sides))/2
                middle = tuple(sum(p[k] for p in piece)/len(piece) for k in range(3))
                if area > 1e-8:
                    key = (" and ".join(sorted((a[1], b[1]))), tuple(round(v, 2) for v in a[2]), round(dot(a[2], middle), 3))
                    found.setdefault(key, []).append((middle, area, a[2]))
    out = []
    for (pair, *_), rows in found.items():
        # Looking outwards takes longest: only for a patch that is large enough.
        if sum(r[1] for r in rows) > PATCH:
            rows = [r for r in rows if not buried(r[0], r[2])]
        if sum(r[1] for r in rows) > PATCH:
            out.append((pair, max(rows, key=lambda r: r[1])[0], sum(r[1] for r in rows)))
    return out


def swept(cloud, along):
    """The cells a part passes through when it turns about X or Y: (place on the axis, distance from it)."""
    out = {}
    for x, y, z in cloud:
        u, r = (x, hypot(y, z)) if along == "x" else (y, hypot(x, z))
        out.setdefault((floor(u/CELL), floor(r/CELL)), (x, y, z))
    return out


def meet(a, b, allowed):
    """A place where two swept parts come within 4 to 8 mm of each other, outside the bearing."""
    for (i, j), p in a.items():
        if not allowed(i*CELL, j*CELL) and any((i+di, j+dj) in b for di in (-1, 0, 1) for dj in (-1, 0, 1)):
            return p
    return None


def stand(folder):
    bad, model = Faults(), read(folder/"ring_stand.glb")
    if not common(model, ("Base", "Arm", "Yoke", "Cradle"), bad):
        return bad, model
    count = sum(len(got["faces"]) for got in model.values())
    if count > STAND_MOST:
        bad.no(f"triangles: {count} of {STAND_MOST}")
    cloud = {name: list(points(got["faces"], .0035)) for name, got in model.items()}
    low = min(p[1] for p in cloud["Base"])
    if abs(low-PAD_Y) > .001:
        bad.no(f"Base: stands at y {low:.3f}, not {PAD_Y:.3f}")
    for name in ("Base", "Arm"):
        for p in cloud[name]:
            if hypot(*p) < SPHERE-.001:
                bad.no(f"{name}: in the turning ring's way", p)
    for p in cloud["Base"]:
        if abs(p[0]) > PAD_X+.001 or abs(p[2]) > PAD_Z+.001:
            bad.no("Base: past the bench pad's edge", p)
    for name in ("Arm", "Yoke", "Cradle"):
        for p in cloud[name]:
            if hypot(p[0], p[2]) > REACH+.001 or p[1] > HIGH+.001:
                bad.no(f"{name}: reaches too far out or up", p)
            if name != "Cradle" and abs(p[2]) > (SLIM if hypot(p[0], p[2]) > .150 else .150)+.001:
                bad.no(f"{name}: thicker than {SLIM:.3f} to a side", p)
    for name, y in (("Arm", LOW), ("Yoke", UNDER)):
        for p in cloud[name]:
            if p[1] < y-.001:
                bad.no(f"{name}: too low", p)
    for p in cloud["Yoke"]:
        if p[1] > -.205 and hypot(p[0], p[2]) < SPUN-.001:
            bad.no("Yoke: in the spinning ring's way", p)
    hit = meet(swept(cloud["Yoke"], "x"), swept(cloud["Arm"], "x"), lambda x, r: x <= -.569 and r <= .095)
    if hit:
        bad.no("Yoke and Arm: too close as the yoke tilts, outside the tilt bearing", hit)
    hit = meet(swept(cloud["Arm"], "y"), swept(cloud["Base"], "y"), lambda y, r: r <= .150 and y <= -.555)
    if hit:
        bad.no("Arm and Base: too close as the arm swings, outside the slewing ring", hit)
    hit = meet(swept(cloud["Cradle"], "y"), swept(cloud["Yoke"], "y"), lambda y, r: r <= .110 and y <= -.190)
    if hit:
        bad.no("Cradle and Yoke: too close as the cradle spins, outside its bearing", hit)
    # Bearings that carry: both halves come into the same place.
    for name, a, b, along, zone in (("tilt bearing", "Yoke", "Arm", "x", lambda x, r: x <= -.569 and r <= .095),
                                    ("slewing ring", "Arm", "Base", "y", lambda y, r: r <= .150 and y <= -.555),
                                    ("cradle bearing", "Cradle", "Yoke", "y", lambda y, r: r <= .110 and y <= -.190)):
        one, two = ({k for k in swept(cloud[n], along) if zone(k[0]*CELL, k[1]*CELL)} for n in (a, b))
        if not one & two:
            bad.no(f"{name}: {a} and {b} don't meet in it")
    for p in cloud["Cradle"]:
        x, y, z = p
        r, a = hypot(x-AXIS_X, z), degrees(atan2(-z, x-AXIS_X)) % 360
        off = min(abs((a-j+180) % 360-180) for j in JAWS)
        if y > SEAT_Y+.0006:
            if not (NOSE[0]-.001 <= r <= BORE and y <= NOSE[1]+.001 and off <= NOSE[2]):
                bad.no("Cradle: in the ring, or in its bore away from a jaw's nose", p)
        elif r > JAW+.001 or hypot(*p) > BALL+.0005:
            bad.no("Cradle: a jaw stands out too far", p)
        elif y > -.160 and off > 12:
            bad.no("Cradle: under the ring's edge away from a jaw", p)
    spots = [(j, AXIS_X+r*cos(radians(j))-w*sin(radians(j)), -r*sin(radians(j))-w*cos(radians(j)))
             for j in JAWS for r in (LAND+.003, SEAT_R, .487) for w in (-.014, 0, .014)]
    for (j, x, z), y in zip(spots, highest(model["Cradle"]["faces"], [(x*1.00001, z*1.00001) for _, x, z in spots])):
        if y is None or abs(y-SEAT_Y) > .0006:
            bad.no(f"Cradle: the jaw at {j} degrees doesn't carry the ring's edge", (x, y or 0, z))
    for j in JAWS:
        at = [p for p in cloud["Cradle"] if p[1] > -.135 and hypot(p[0]-AXIS_X, p[2]) > BORE-.004
              and abs((degrees(atan2(-p[2], p[0]-AXIS_X))-j+180) % 360-180) < NOSE[2]]
        if not at:
            bad.no(f"Cradle: no nose holds the ring's wall at {j} degrees")
    return bad, model


def bed(folder):
    bad, model = Faults(), read(folder/"chamber_bed.glb")
    if not common(model, ("Bed", "Tie"), bad):
        return bad, model
    for name, most in (("Bed", BED_MOST), ("Tie", TIE_MOST)):
        if len(model[name]["faces"]) > most:
            bad.no(f"{name}: {len(model[name]['faces'])} triangles of {most}")
    reach = [9, -9, 9, -9, 9, -9]
    for p in points(model["Bed"]["faces"]):
        reach = [f(v, w) for f, v, w in zip((min, max)*3, reach, (p[0], p[0], p[1], p[1], p[2], p[2]))]
        if not -.001 < p[1] < TOP+.0006 or abs(p[0]) > HALF+.001 or abs(p[2]) > WIDE+.001:
            bad.no("Bed: outside its room", p)
    for name, got, want in zip(("x", "x", "y", "y", "z", "z"), reach, (-HALF, HALF, 0, TOP, -WIDE, WIDE)):
        if abs(got-want) > .0015:
            bad.no(f"Bed: reaches {name} {got:.3f}, not {want:.3f}")
    low, high = 9, -9
    for p in points(model["Tie"]["faces"]):
        low, high = min(low, p[2]), max(high, p[2])
        if not (TIE[0]-.001 <= p[0] <= TIE[1]+.001 and -.001 <= p[1] <= BASE+.001 and TIE[2]-.021 <= p[2] <= TIE[3]+.001):
            bad.no("Tie: outside its room", p)
    if low > TIE[2]+.001 or high < TIE[3]-.0015:
        bad.no(f"Tie: runs from z {low:.3f} to {high:.3f}, not {TIE[2]:.3f} to {TIE[3]:.3f}")
    # The top is true, but for joints and slots, and whole all round under every stool's foot.
    step = .0231
    spots = [(-HALF+.03+step*i, -WIDE+.03+step*k) for i in range(int((2*HALF-.06)/step)) for k in range(int((2*WIDE-.06)/step))]
    tops = highest(model["Bed"]["faces"], spots)
    for s, y in zip(spots, tops):
        if y is None or y < TOP-.030:
            bad.no("Bed: a hole in the top", (s[0], y or 0, s[1]))
    true = sum(1 for y in tops if y is not None and abs(y-TOP) < .0006)
    if true < .86*len(spots):
        bad.no(f"Bed: only {true/len(spots):.0%} of its top is true, not 86%")
    for x in RINGS:
        for a in JAWS:
            at = [(x+(STOOL_R+u)*cos(radians(a))-v*sin(radians(a)), -(STOOL_R+u)*sin(radians(a))-v*cos(radians(a)))
                  for u in (-.065, 0, .065) for v in (-.045, 0, .045)]
            level = [y is not None and abs(y-TOP) < .0006 for y in highest(model["Bed"]["faces"], at)]
            if sum(level) < 6:
                bad.no(f"Bed: the stool {a} degrees round from x {x:.3f} has no true ground")
    # Cross beams carry the top, and the foot frame has a plate over it, where the game has a solid one.
    sides = [p for p in points(model["Bed"]["faces"], .02) if .13 < p[1] < .23 and abs(p[2]) < .5]
    for x in BEAMS:
        if not any(abs(p[0]-x) < .042 for p in sides):
            bad.no(f"Bed: no cross beam at x {x:.3f}")
    between = [p for p in points(model["Bed"]["faces"], .018) if .13 < p[1] < .23]
    for x in BEAMS:
        for s in (-1, 1):
            if not .515 < max((s*p[2] for p in between if abs(p[0]-x) < .042), default=0) < .5565:
                bad.no(f"Bed: the cross beam at x {x:.3f} doesn't reach the side")
    full = {floor(p[0]/.02) for p in between}
    for a, b in zip(BEAMS, BEAMS[1:]):
        bins = range(floor((a+.05)/.02), floor((b-.05)/.02))
        if sum(1 for i in bins if i in full) > .5*len(bins):
            bad.no(f"Bed: no way to look through between the beams at x {a:.3f} and {b:.3f}")
    under = [p for p in points(model["Bed"]["faces"], .02) if BASE-.012 <= p[1] <= BASE+.001 and abs(p[2]) < .5]
    for i in range(-22, 23):
        if not any(abs(p[0]-i*.1) < .06 for p in under):
            bad.no("Bed: no plate on the foot frame", (i*.1, BASE, 0))

    more = read(folder/"bed_stool.glb")
    if common(more, ("Stool",), bad):
        faces = more["Stool"]["faces"]
        if len(faces) > STOOL_MOST:
            bad.no(f"Stool: {len(faces)} triangles of {STOOL_MOST}")
        low = 9
        for x, y, z in points(faces, .005):
            low = min(low, y)
            tongue = TONGUE[0]-.001 <= x <= TONGUE[1]+.0005 and y <= TONGUE[2]+.0005 and abs(z) <= .030
            if abs(x) > FOOT[0]+.001 or abs(z) > FOOT[1]+.001 or y > .022 and (abs(x) > .062 or abs(z) > .040) and not tongue:
                bad.no("Stool: outside its room", (x, y, z))
            if y > STOOL_Y+.0005 and not tongue:
                bad.no("Stool: in the wedge ring", (x, y, z))
        if abs(low) > .001:
            bad.no(f"Stool: stands at y {low:.3f}, not 0")
        spots = [(u*PAD[0]+.0001, v*PAD[1]+.0001) for u in (-1, -.5, 0, .5, 1) for v in (-1, -.5, 0, .5, 1)]
        for (x, z), y in zip(spots, highest(faces, spots)):
            if y is None or abs(y-STOOL_Y) > .0005:
                bad.no(f"Stool: the pad's face is not at {STOOL_Y:.3f}", (x, y or 0, z))
        stop = [p[2] for p in points(faces, .005) if p[0] < TONGUE[1]+.0005 and p[1] > STOOL_Y+.006]
        if not stop or max(stop)-min(stop) < .030:
            bad.no("Stool: no stop stands up inside the ring")
    model.update(more)
    return bad, model


if __name__ == "__main__":
    folder = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE/"output"
    faults, found = {"stand": stand, "bed": bed}[sys.argv[1]](folder)
    print("triangles", {name: len(got["faces"]) for name, got in found.items()}, "in all", sum(len(got["faces"]) for got in found.values()))
    for line in faults:
        print("NO ", line)
    print("FAIL" if faults else "PASS", sys.argv[1])
    sys.exit(bool(faults))
