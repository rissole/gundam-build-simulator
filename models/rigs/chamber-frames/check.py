"""The crane's two turning frames, the guide pad and the flare marks: the brief's sizes, checked. Plain Python 3:

    python3 -B models/rigs/chamber-frames/check.py [FOLDER]     # FOLDER holds the five GLBs, output/ if none is named
    ... check.py --static [FOLDER]                              # without the motion checks, when in a hurry

Prints PASS, or each fault as "NO  Node: what, how much at (x, y, z)", and both balance points; exit code 1 on a fault.
Godot axes, metres. Sizes are read from spec.json; the ones only brief.md states are written here.
First every model by itself, then the models moved as spec.json's `game` says among the real chamber and rings.
"""
import ctypes
from array import array
from functools import cache
import json
import struct
import sys
from math import atan2, cos, degrees, floor, hypot, radians, sin
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT/"models"/"workshop"), str(ROOT/"design"/"game"/"workshop-upper-body")]
from crane_teleporter_check import points, read, solids                 # noqa: E402
from chamber_check import shared                                        # noqa: E402
import fit as F                                                         # noqa: E402
B = F.B

SPEC = json.loads((HERE/"spec.json").read_text())
M = SPEC["models"]
GAME = SPEC["game"]
TOL = .0005
TOUCH = .0006                                    # solids of one node nearer than this are joined
FINGERS, HOOKS = GAME["fingers"]["bearings"], GAME["hooks"]["bearings"]
FOLD = SPEC["fit"]["pair"]["hook"]["fold"]
UPPER_PIN, LOWER_PIN = GAME["fingers"]["upper"], GAME["fingers"]["lower"]
HOOK_R, HOOK_Y, AXIS_Z = .542, -.155, .040       # the hook's place while it holds; the ring pair's axis
LINING = (.0125, .0135)                          # a sleeve's bronze lining: bore, outside
SHAFT = .012


class Faults(dict):
    def no(self, node, what, size="", p=None):
        self.setdefault((node, what), (size, p))

    def lines(self):
        for (node, what), (size, p) in self.items():
            yield f"{node}: {what}" + (f", {size}" if size else "") + ("" if p is None else "  at (%.4f, %.4f, %.4f)" % tuple(p))


def mm(v):
    return "%.1f mm" % (1000*v)


def add(a, b):
    return (a[0]+b[0], a[1]+b[1], a[2]+b[2])


def sub(a, b):
    return (a[0]-b[0], a[1]-b[1], a[2]-b[2])


def dot(a, b):
    return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def rx(p, a):
    c, s = cos(radians(a)), sin(radians(a))
    return (p[0], p[1]*c-p[2]*s, p[1]*s+p[2]*c)


def ry(p, a):
    c, s = cos(radians(a)), sin(radians(a))
    return (p[0]*c+p[2]*s, p[1], -p[0]*s+p[2]*c)


def rz(p, a):
    c, s = cos(radians(a)), sin(radians(a))
    return (p[0]*c-p[1]*s, p[0]*s+p[1]*c, p[2])


def about_x(a):
    """rx by one angle, its cosine and sine taken once: the turning asks millions of times."""
    c, s = cos(radians(a)), sin(radians(a))
    return lambda p: (p[0], p[1]*c-p[2]*s, p[1]*s+p[2]*c)


def about_z(a):
    c, s = cos(radians(a)), sin(radians(a))
    return lambda p: (p[0]*c-p[1]*s, p[0]*s+p[1]*c, p[2])


def span(a, b, n):
    return [a+(b-a)*i/(n-1) for i in range(n)]


# ---------------------------------------------------------------- triangles

class Mesh:
    """Triangles and their paints, asked about by place."""

    def __init__(self, faces, painted=None):
        self.faces = list(faces)
        self.paint = list(painted) if painted is not None else [""]*len(self.faces)
        self.box = [(tuple(map(min, zip(*f))), tuple(map(max, zip(*f)))) for f in self.faces]
        self.made = {}

    def cloud(self, step):
        """cloud() of this surface, made once: the turning asks for the same ones many times."""
        if step not in self.made:
            self.made[step] = cloud(self.faces, step)
        return self.made[step]

    def solid(self):
        if "solid" not in self.made:
            self.made["solid"] = Solid(self)
        return self.made["solid"]

    def __len__(self):
        return len(self.faces)

    def where(self, keep):
        got = [(f, p) for f, p in zip(self.faces, self.paint) if keep(f, p)]
        return Mesh([g[0] for g in got], [g[1] for g in got])

    def near(self, lo, hi):
        got = [i for i, (a, b) in enumerate(self.box) if all(a[k] <= hi[k] and b[k] >= lo[k] for k in range(3))]
        return Mesh([self.faces[i] for i in got], [self.paint[i] for i in got])

    def moved(self, turn):
        return Mesh([tuple(turn(p) for p in f) for f in self.faces], self.paint)

    def with_(self, other):
        return Mesh(self.faces+other.faces, self.paint+other.paint)

    def verts(self):
        return [p for f in self.faces for p in f]

    def bounds(self):
        if "bounds" not in self.made:
            v = self.verts()
            self.made["bounds"] = tuple(map(min, zip(*v))), tuple(map(max, zip(*v)))
        return self.made["bounds"]

    def hits(self, o, d, most=10.0):
        """(distance, paint) of every face the ray from o along the unit d crosses, nearest first."""
        o = (o[0]+1.3e-7, o[1]+2.1e-7, o[2]+1.7e-7)             # off every edge and vertex
        lo = tuple(min(o[k], o[k]+d[k]*most)-1e-6 for k in range(3))
        hi = tuple(max(o[k], o[k]+d[k]*most)+1e-6 for k in range(3))
        out = []
        for f, paint, (a, b) in zip(self.faces, self.paint, self.box):
            if a[0] > hi[0] or b[0] < lo[0] or a[1] > hi[1] or b[1] < lo[1] or a[2] > hi[2] or b[2] < lo[2]:
                continue
            e1, e2 = sub(f[1], f[0]), sub(f[2], f[0])
            h = cross(d, e2)
            det = dot(e1, h)
            if abs(det) < 1e-14:
                continue
            s = sub(o, f[0])
            u = dot(s, h)/det
            if u < 0 or u > 1:
                continue
            q = cross(s, e1)
            v = dot(d, q)/det
            if v < 0 or u+v > 1:
                continue
            t = dot(e2, q)/det
            if 1e-9 < t <= most:
                out.append((t, paint))
        return sorted(out)

    def first(self, o, d, most=10.0):
        got = self.hits(o, d, most)
        return got[0] if got else (None, None)


def point_tri(p, f):
    """Distance from a point to a triangle."""
    a, b, c = f
    ab, ac, ap = sub(b, a), sub(c, a), sub(p, a)
    d1, d2 = dot(ab, ap), dot(ac, ap)
    if d1 <= 0 and d2 <= 0:
        q = a
    else:
        bp = sub(p, b)
        d3, d4 = dot(ab, bp), dot(ac, bp)
        cp = sub(p, c)
        d5, d6 = dot(ab, cp), dot(ac, cp)
        va, vb, vc = d3*d6-d5*d4, d5*d2-d1*d6, d1*d4-d3*d2
        if d3 >= 0 and d4 <= d3:
            q = b
        elif d6 >= 0 and d5 <= d6:
            q = c
        elif vc <= 0 and d1 >= 0 and d3 <= 0:
            v = d1/(d1-d3)
            q = (a[0]+ab[0]*v, a[1]+ab[1]*v, a[2]+ab[2]*v)
        elif vb <= 0 and d2 >= 0 and d6 <= 0:
            w = d2/(d2-d6)
            q = (a[0]+ac[0]*w, a[1]+ac[1]*w, a[2]+ac[2]*w)
        elif va <= 0 and d4-d3 >= 0 and d5-d6 >= 0:
            w = (d4-d3)/((d4-d3)+(d5-d6))
            q = (b[0]+(c[0]-b[0])*w, b[1]+(c[1]-b[1])*w, b[2]+(c[2]-b[2])*w)
        else:
            k = 1/(va+vb+vc)
            v, w = vb*k, vc*k
            q = (a[0]+ab[0]*v+ac[0]*w, a[1]+ab[1]*v+ac[1]*w, a[2]+ab[2]*v+ac[2]*w)
    return hypot(*sub(p, q))


class Solid:
    """Closed, outward-facing solids, overlapping or not: is a point inside, and how near their skin."""
    CELL = .008

    def __init__(self, mesh):
        self.faces = mesh.faces
        c = self.CELL
        self.columns, self.skin, self.close = {}, set(), None
        for f, (a, b) in zip(mesh.faces, mesh.box):
            ys = range(floor(a[1]/c), floor(b[1]/c)+1)
            zs = range(floor(a[2]/c), floor(b[2]/c)+1)
            for j in ys:
                for k in zs:
                    self.columns.setdefault((j, k), []).append(f)
            for i in range(floor((a[0]-.002)/c), floor((b[0]+.002)/c)+1):
                for j in range(floor((a[1]-.002)/c), floor((b[1]+.002)/c)+1):
                    for k in range(floor((a[2]-.002)/c), floor((b[2]+.002)/c)+1):
                        self.skin.add((i, j, k))
        self.lo, self.hi = mesh.bounds() if mesh.faces else ((0, 0, 0), (-1, -1, -1))

    def on_skin(self, p):
        c = self.CELL
        return (floor(p[0]/c), floor(p[1]/c), floor(p[2]/c)) in self.skin

    def inside(self, p):
        x, y, z = p[0], p[1]+1.3e-7, p[2]+2.9e-7
        wound = 0
        for a, b, d in self.columns.get((floor(y/self.CELL), floor(z/self.CELL)), ()):
            e1y, e1z, e2y, e2z = b[1]-a[1], b[2]-a[2], d[1]-a[1], d[2]-a[2]
            det = e1y*e2z-e2y*e1z                                   # the face's normal along X
            if abs(det) < 1e-14:
                continue
            u = ((y-a[1])*e2z-e2y*(z-a[2]))/det
            v = (e1y*(z-a[2])-(y-a[1])*e1z)/det
            if u < 0 or v < 0 or u+v > 1:
                continue
            if a[0]+u*(b[0]-a[0])+v*(d[0]-a[0]) > x:
                wound += 1 if det > 0 else -1
        return wound > 0

    def near(self, p, most=TOL):
        if self.close is None or self.most < most:
            self.most, self.close = most, {}
            c = self.CELL
            for f in self.faces:
                a, b = tuple(map(min, zip(*f))), tuple(map(max, zip(*f)))
                for i in range(floor((a[0]-most)/c), floor((b[0]+most)/c)+1):
                    for j in range(floor((a[1]-most)/c), floor((b[1]+most)/c)+1):
                        for k in range(floor((a[2]-most)/c), floor((b[2]+most)/c)+1):
                            self.close.setdefault((i, j, k), []).append(f)
        c = self.CELL
        return any(point_tri(p, f) <= most for f in self.close.get((floor(p[0]/c), floor(p[1]/c), floor(p[2]/c)), ()))

    def deep(self, p):
        return self.inside(p) and not self.near(p)


def cloud(faces, step):
    """Points all over the faces, not many in one place."""
    seen, out, k = set(), [], 2.5/step
    for p in points(faces, step):
        key = (round(p[0]*k), round(p[1]*k), round(p[2]*k))
        if key not in seen:
            seen.add(key)
            out.append(p)
    return out


def clipped(mesh, spans):
    """(polygon, paint) of what of each face lies in the box; None leaves that side open."""
    spans = [(-9 if lo is None else lo, 9 if hi is None else hi) for lo, hi in spans]
    for f, paint, (a, b) in zip(mesh.faces, mesh.paint, mesh.box):
        if any(a[k] > spans[k][1] or b[k] < spans[k][0] for k in range(3)):
            continue
        poly = B.window(list(f), spans)
        if poly:
            yield poly, paint


def area_of(poly):
    total = (0, 0, 0)
    for i in range(1, len(poly)-1):
        total = add(total, cross(sub(poly[i], poly[0]), sub(poly[i+1], poly[0])))
    return hypot(*total)/2


def entered(mesh, spans, keep=lambda poly, paint: True):
    """A place of the surface inside the box (more than a corner touching it), or None."""
    for poly, paint in clipped(mesh, spans):
        if keep(poly, paint) and area_of(poly) > 1e-8:
            return tuple(sum(p[k] for p in poly)/len(poly) for k in range(3))
    return None


def flat_dist(poly, at):
    """Distance from a point to a convex polygon, both flat (2D)."""
    signs, best = [], 9.0
    for i, q in enumerate(poly):
        p = poly[i-1]
        dx, dy, ax, ay = q[0]-p[0], q[1]-p[1], at[0]-p[0], at[1]-p[1]
        turn = dx*ay-dy*ax
        if abs(turn) > 1e-12:
            signs.append(turn > 0)
        t = max(0.0, min(1.0, (ax*dx+ay*dy)/(dx*dx+dy*dy or 1)))
        best = min(best, hypot(ax-t*dx, ay-t*dy))
    area = sum(poly[i-1][0]*poly[i][1]-poly[i][0]*poly[i-1][1] for i in range(len(poly)))
    if abs(area) > 1e-10 and (all(signs) or not any(signs)):
        return 0.0
    return best


def line_gap(mesh, axis, at, along=(None, None), keep=lambda poly, paint: True):
    """The least distance from the line parallel to `axis` through `at` (the other two coordinates, in order) to the
    faces within `along`; returns (distance, place)."""
    others = [k for k in range(3) if k != axis]
    spans = [(None, None)]*3
    spans[axis] = along
    for k, v in zip(others, at):
        spans[k] = (v-.06, v+.06)
    best = (9.0, None)
    for poly, paint in clipped(mesh, spans):
        if not keep(poly, paint):
            continue
        d = flat_dist([(p[others[0]], p[others[1]]) for p in poly], at)
        if d < best[0]:
            best = (d, tuple(sum(p[k] for p in poly)/len(poly) for k in range(3)))
    return best


def least_radius(mesh, centre=(0, 0)):
    """The least distance of any face from the Y axis through (x, z) = centre: (distance, place, index)."""
    best = (9.0, None, -1)
    for i, (f, (a, b)) in enumerate(zip(mesh.faces, mesh.box)):
        dx = max(a[0]-centre[0], centre[0]-b[0], 0)
        dz = max(a[2]-centre[1], centre[1]-b[2], 0)
        if hypot(dx, dz) >= best[0]:
            continue
        d = flat_dist([(p[0], p[2]) for p in f], centre)
        if d < best[0]:
            best = (d, tuple(sum(p[k] for p in f)/3 for k in range(3)), i)
    return best


def pieces(mesh):
    """The faces of each separate solid, joined by shared corners."""
    ids, root, rows = {}, [], []

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i

    for f in mesh.faces:
        k = []
        for p in f:
            key = tuple(round(v*2e5) for v in p)
            if key not in ids:
                ids[key] = len(root)
                root.append(len(root))
            k.append(ids[key])
        for i in (1, 2):
            a, b = find(k[0]), find(k[i])
            root[b] = a
        rows.append(k[0])
    out = {}
    for i, k in enumerate(rows):
        out.setdefault(find(k), []).append(i)
    return [Mesh([mesh.faces[i] for i in g], [mesh.paint[i] for i in g]) for g in out.values()]


def joined(a, sa, b, sb):
    lo = [max(a.bounds()[0][k], b.bounds()[0][k])-TOUCH for k in range(3)]
    hi = [min(a.bounds()[1][k], b.bounds()[1][k])+TOUCH for k in range(3)]
    if any(lo[k] > hi[k] for k in range(3)):
        return False
    for one, other in ((a, sb), (b, sa)):
        near = one.near(lo, hi)
        for p in points(near.faces, .004):
            if all(lo[k] <= p[k] <= hi[k] for k in range(3)) and (other.inside(p) or other.near(p, TOUCH)):
                return True
    return False


def floating(bad, node, mesh):
    parts = pieces(mesh)
    if len(parts) < 2:
        return
    parts.sort(key=len, reverse=True)
    boxes = [p.bounds() for p in parts]
    made = {}

    def solid(i):
        if i not in made:
            made[i] = Solid(parts[i])
        return made[i]

    held, waiting = [0], set(range(1, len(parts)))
    for i in held:                                               # grows as it goes
        for j in sorted(waiting):
            if all(boxes[i][0][k] <= boxes[j][1][k]+TOUCH and boxes[i][1][k] >= boxes[j][0][k]-TOUCH for k in range(3)) \
                    and joined(parts[i], solid(i), parts[j], solid(j)):
                waiting.discard(j)
                held.append(j)
    for j in sorted(waiting)[:3]:
        lo, hi = boxes[j]
        bad.no(node, "a floating solid", "%s across (%s)" % (mm(max(sub(hi, lo))), "/".join(sorted(set(parts[j].paint)))),
               tuple((a+b)/2 for a, b in zip(lo, hi)))


# ---------------------------------------------------------------- every model

FILES = {"frame_hanger": ("Bridge", "Yoke", "Index"), "frame_rim": ("Collar", "Upper", "Lower"),
         "frame_ring": ("Collar", "Hook", "Tooth"), "guide_pad": ("Pad",), "flare_marks": ("Mark_1", "Mark_2")}


def load(folder, bad, files=FILES):
    """{file: {node: Mesh}}, with everything that holds for any node checked on the way."""
    out = {}
    for file in files:
        names = FILES[file]
        path = folder/(file+".glb")
        if not path.exists():
            bad.no(file+".glb", "no such file")
            continue
        data = path.read_bytes()
        doc = json.loads(data[20:20+struct.unpack_from("<I", data, 12)[0]])
        listed = [n.get("name", "?") for n in doc["nodes"]]
        for name in names:
            if listed.count(name) != 1:
                bad.no(name, f"no node of that name in {file}.glb")
        for n in doc["nodes"]:
            name = n.get("name", "?")
            if name not in names:
                bad.no(name, f"not a node {file}.glb asks for")
            if n.get("children"):
                bad.no(name, "has children: no parents allowed")
            moved = [k for k, rest in (("translation", [0, 0, 0]), ("rotation", [0, 0, 0, 1]), ("scale", [1, 1, 1]),
                                       ("matrix", [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]))
                     if k in n and any(abs(a-b) > 1e-5 for a, b in zip(n[k], rest))]
            if moved:
                bad.no(name, "has a transform", "/".join(moved), n.get("translation"))
            if "mesh" not in n:
                bad.no(name, "no mesh")
        out[file] = {}
        for name, got in read(path).items():
            if name not in names or not got["faces"]:
                continue
            mesh = out[file][name] = Mesh(got["faces"], got["painted"])
            entry = M[file][name]
            label = name if name != "Collar" else file+" Collar"
            stray = got["paints"]-set(SPEC["materials"])
            if stray:
                i = next(i for i, p in enumerate(mesh.paint) if p in stray)
                bad.no(label, "paint not on the list", "/".join(sorted(stray)), mesh.faces[i][0])
            if len(mesh) > entry["tris"]:
                bad.no(label, "too many triangles", f"{len(mesh)} of {entry['tris']}")
            open_, turned = solids(mesh.faces)
            if open_:
                bad.no(label, "not closed", f"{open_} edges")
            for p in turned[:2]:
                bad.no(label, "a solid inside out", "", p)
            for paints, p, area in shared(mesh.faces, mesh.paint):
                bad.no(label, f"two paints in one plane ({paints})", "%.1f cm2" % (area*1e4), p)
            if file != "flare_marks" and not open_:
                floating(bad, label, mesh)
    return out


def boxed(bad, node, mesh, box):
    """Stays in the box and reaches every side of it."""
    v = mesh.verts()
    for k, axis in enumerate("xyz"):
        for side, pick in ((0, min), (1, max)):
            p = pick(v, key=lambda q: q[k])
            out = (p[k]-box[k][side])*(1 if side else -1)
            if out > TOL:
                bad.no(node, f"outside the box at {axis} {box[k][side]:+.3f}", "by "+mm(out), p)
            elif out < -TOL:
                bad.no(node, f"short of the box side {axis} {box[k][side]:+.3f}", "by "+mm(-out), p)


def flat(bad, node, mesh, what, spots, start, way, want, paints):
    """Every spot (x, z) meets, coming from `start` along y, a face at y = want in one of `paints`."""
    for x, z in spots:
        t, paint = mesh.first((x, start, z), (0, way, 0), .3)
        y = None if t is None else start+way*t
        if y is None or abs(y-want) > TOL:
            bad.no(node, f"{what} not true at y {want:+.3f}", "nothing there" if y is None else "off by "+mm(y-want), (x, want if y is None else y, z))
            return
        if paint not in paints:
            bad.no(node, f"{what} painted {paint}, not {'/'.join(paints)}", "", (x, y, z))
            return


# ---------------------------------------------------------------- the hanger

def bridge(bad, mesh):
    e = M["frame_hanger"]["Bridge"]
    boxed(bad, "Bridge", mesh, e["box"])
    r, top = e["land_r"], e["land_y"]
    for lx, lz in e["lands"]:
        spots = [(lx, lz)]+[(lx+k*cos(radians(a)), lz+k*sin(radians(a))) for k in (.035, r-.0007) for a in range(0, 360, 22)]
        flat(bad, "Bridge", mesh, f"land at ({lx:+.2f}, {lz:+.2f})", spots, .95, -1, top, ("steel",))
        for a in range(0, 360, 22):
            x, z = lx+(r+.003)*cos(radians(a)), lz+(r+.003)*sin(radians(a))
            t, paint = mesh.first((x, .95, z), (0, -1, 0), .3)
            if t is not None and .95-t > top-TOL and paint == "steel":
                bad.no("Bridge", f"land at ({lx:+.2f}, {lz:+.2f}) wider than radius {r}", "", (x, top, z))
                break
    low = Mesh([tuple(p) for poly, _ in clipped(mesh, [(None, None), (None, e["plate_from"]-TOL), (None, None)])
                for p in [(poly[0], poly[i], poly[i+1]) for i in range(1, len(poly)-1)]])
    inner, outer = e["ring"]
    if not low.faces:
        bad.no("Bridge", "no slewing ring under the plate")
        return
    d, p, _ = least_radius(low)
    if abs(d-inner) > .0006:
        bad.no("Bridge", f"slewing ring's inside not radius {inner}" if d > inner else f"under y {e['plate_from']} inside the ring's radius {inner}", mm(d-inner), p)
    far = max(low.verts(), key=lambda q: hypot(q[0], q[2]))
    if abs(hypot(far[0], far[2])-outer) > .0008:
        bad.no("Bridge", f"under y {e['plate_from']} past the ring's radius {outer}" if hypot(far[0], far[2]) > outer else f"slewing ring not out to radius {outer}", mm(hypot(far[0], far[2])-outer), far)


def yoke(bad, mesh):
    e = M["frame_hanger"]["Yoke"]
    boxed(bad, "Yoke", mesh, e["box"])
    (x0, x1), (y0, y1), _ = e["keep_out"]
    p = entered(mesh, [(x0+TOL, x1-TOL), (None, y1-TOL), (None, None)])
    solid = Solid(mesh)
    if p:
        bad.no("Yoke", "inside the keep-out where the load turns", mm(min(x1-abs(p[0]), y1-p[1])), p)
    elif solid.inside((0, .4, 0)):
        bad.no("Yoke", "fills the keep-out where the load turns", "", (0, .4, 0))
    boss, boss_top = e["boss"]
    for q in (p for poly, _ in clipped(mesh, [(None, None), (e["beam_top"]+TOL, None), (None, None)]) for p in poly):
        if hypot(q[0], q[2]) > boss+TOL:
            bad.no("Yoke", f"over y {e['beam_top']} outside the boss radius {boss}", "by "+mm(hypot(q[0], q[2])-boss), q)
    if not any(abs(q[1]-boss_top) <= TOL and hypot(q[0], q[2]) > boss-.0012 for q in mesh.verts()):
        bad.no("Yoke", f"no boss of radius {boss} up to y {boss_top}")
    if not any(abs(q[1]-e["beam_top"]) <= TOL and hypot(q[0], q[2]) > .09 for q in mesh.verts()):
        bad.no("Yoke", f"the beam's top is not at y {e['beam_top']}")
    for s in (-1, 1):
        side = "+X" if s > 0 else "-X"
        lo, hi = sorted((s*.5895, s*.6155))
        for y in span(.15, .75, 7):
            if not entered(mesh, [(lo, hi), (y-.006, y+.006), (None, None)]):
                bad.no("Yoke", f"no {side} arm plate at x .590 to .615", "", (s*.6, y, 0))
        inner = [s*q[0] for poly, _ in clipped(mesh, [tuple(sorted((s*.5, s*.66))), (.2, .7), (None, None)]) for q in poly]
        if inner and abs(min(inner)-.590) > TOL:
            bad.no("Yoke", f"{side} arm's inner face not at x .590", mm(min(inner)-.590), (s*min(inner), .45, 0))
        # The trunnion's bore: bushed, open through the inner plate, capped outside.
        along = tuple(sorted((s*.580, s*.6115)))
        d, q = line_gap(mesh, 0, (0, 0), along)
        if d < e["axis_r"]-TOL:
            bad.no("Yoke", f"{side} hub bore closed or too small for the trunnion", "radius "+mm(d), q)
        for x in (.594, .601, .608):
            for a in range(0, 360, 30):
                d3 = (0, cos(radians(a)), sin(radians(a)))
                t, paint = mesh.first((s*x, 0, 0), d3, .2)
                if t is None or not e["axis_r"]-TOL <= t <= .034+TOL:
                    bad.no("Yoke", f"{side} hub bore not between radius .026 and .034", "none" if t is None else mm(t), (s*x, d3[1]*.03, d3[2]*.03))
                elif paint != "bronze":
                    bad.no("Yoke", f"{side} hub bore without a bronze bush", paint, (s*x, d3[1]*t, d3[2]*t))
        for a in (20, 140, 260):
            t, _ = mesh.first((s*.6, .012*cos(radians(a)), .012*sin(radians(a))), (s, 0, 0), .1)
            if t is None or .6+t > .6405:
                bad.no("Yoke", f"{side} hub bore not capped outside", "", (s*.62, 0, 0))
        # The index pin's hole and sleeve, in both arms.
        pin_y = M["frame_hanger"]["Index"]["pin"][0]
        bore = M["frame_hanger"]["Index"]["bore"]
        d, q = line_gap(mesh, 0, (pin_y, 0), tuple(sorted((s*.585, s*.641))))
        if d < bore-TOL:
            bad.no("Yoke", f"{side} arm has no pin hole of radius {bore}", "radius "+mm(d), q)
        for x in (.600, .622, .636):
            for a in range(15, 360, 45):
                t, _ = mesh.first((s*x, pin_y, 0), (0, cos(radians(a)), sin(radians(a))), .05)
                if t is None or t > bore+.0006:
                    bad.no("Yoke", f"{side} arm has no sleeve round the pin hole out to x .640", "open at x %.3f" % x, (s*x, pin_y, 0))
        reach = max((s*q[0] for q in mesh.verts() if hypot(q[1]-pin_y, q[2]) <= .024), default=0)
        if abs(reach-.640) > TOL:
            bad.no("Yoke", f"{side} pin sleeve does not end at |x| .640", mm(reach-.640), (s*reach, pin_y, 0))


def index(bad, mesh):
    e = M["frame_hanger"]["Index"]
    boxed(bad, "Index", mesh, e["box"])
    y, z, r = e["pin"]
    off = lambda q: hypot(q[1]-y, q[2]-z)
    for poly, paint in clipped(mesh, [(None, .5995), (None, None), (None, None)]):
        for q in poly:
            if off(q) > r+TOL:
                bad.no("Index", f"the pin thicker than radius {r}", mm(off(q)), q)
            if paint != "steel" and q[0] < .599 and area_of(poly) > 1e-7:
                bad.no("Index", "the pin is not steel", paint, q)
    for a in (10, 100, 190, 280):
        t, _ = mesh.first((.58, y, z), (0, cos(radians(a)), sin(radians(a))), .05)
        if t is None or abs(t-r) > TOL:
            bad.no("Index", f"the pin not radius {r}", "none" if t is None else mm(t), (.58, y, z))
    neck = [q for poly, _ in clipped(mesh, [(.6005, .6445), (None, None), (None, None)]) for q in poly]
    most = max((off(q) for q in neck), default=0)
    if most > e["neck_r"]+TOL:
        bad.no("Index", f"the neck thicker than radius {e['neck_r']}", mm(most), max(neck, key=off))
    elif most < e["neck_r"]-TOL:
        bad.no("Index", f"the neck thinner than radius {e['neck_r']}", mm(most))
    rings = mesh.where(lambda f, p: p in ("marking", "stripe"))
    if {"marking", "stripe"}-set(rings.paint):
        bad.no("Index", "marking and stripe rings missing on the neck", "has "+("/".join(sorted(set(rings.paint))) or "neither"))
    else:
        lo, hi = rings.bounds()
        for got, want, p in ((lo[0], e["rings"][0], lo), (hi[0], e["rings"][1], hi)):
            if abs(got-want) > .001:
                bad.no("Index", f"the neck's rings not at x {e['rings'][0]} to {e['rings'][1]}", "from %.3f to %.3f" % (lo[0], hi[0]), p)
    for poly, paint in clipped(mesh, [(.6465, None), (None, None), (None, None)]):
        if paint != "yellow":
            bad.no("Index", "the T-head is not yellow", paint, poly[0])


# ---------------------------------------------------------------- collars

def shell(bad, node, mesh, e, centre=(0, 0), lining=()):
    """Between two radii about a vertical axis, between two heights; the discs, pins and arrows have their own limits."""
    r0, r1 = e["shell"]["r"]
    y0, y1 = e["shell"]["y"]
    disc = e["shell"]["disc_r"]
    pin_r, pin_out = e["trunnion"]["r"], e["trunnion"]["out"]
    pin = lambda q, p: p == "steel" and hypot(q[1], q[2]) <= pin_r+TOL and abs(q[0]) <= pin_out+TOL
    reach = [9, -9, 9, -9]
    for f, paint in zip(mesh.faces, mesh.paint):
        for q in f:
            r = hypot(q[0]-centre[0], q[2]-centre[1])
            reach[2], reach[3] = min(reach[2], q[1]), max(reach[3], q[1])
            if hypot(q[1], q[2]) > e["swing"]+TOL:
                bad.no(node, f"over {e['swing']} from the X axis", "by "+mm(hypot(q[1], q[2])-e["swing"]), q)
            if pin(q, paint):
                continue
            reach[1] = max(reach[1], r)
            is_disc = hypot(q[1], q[2]) <= .130+TOL and abs(q[0]) >= .54
            most = disc if is_disc else r1
            if r > most+TOL:
                bad.no(node, f"outside radius {most}" + (" (a disc)" if is_disc else ""), "by "+mm(r-most), q)
            x_most = .588 if paint == "marking" else .586
            if abs(q[0]) > x_most+TOL:
                bad.no(node, f"past |x| {x_most}", "by "+mm(abs(q[0])-x_most), q)
    in_lining = lambda f: any(all(hypot(q[0]-a[0], q[2]-a[1]) <= LINING[1]+TOL for q in f) for a in lining)
    main = mesh.where(lambda f, p: not (p == "bronze" and in_lining(f)))
    d, p, _ = least_radius(main, centre)
    reach[0] = d
    if d < r0-TOL:
        bad.no(node, f"inside radius {r0}", "by "+mm(r0-d), p)
    elif d > r0+.0012:
        bad.no(node, f"short of the inner radius {r0}", "by "+mm(d-r0))
    if reach[1] < r1-TOL:
        bad.no(node, f"short of the outer radius {r1}", "by "+mm(r1-reach[1]))
    for got, want, sign in ((reach[2], y0, -1), (reach[3], y1, 1)):
        if (got-want)*sign > TOL:
            bad.no(node, f"outside the height y {want}", "by "+mm((got-want)*sign))
        elif (got-want)*sign < -TOL:
            bad.no(node, f"short of the height y {want}", "by "+mm((want-got)*sign))


def section(mesh, bearing, centre=(0, 0), chamber=True):
    """(radius, y) of the points where the faces cross the upright half plane at that bearing."""
    b = radians(bearing)
    out_, side = ((cos(b), -sin(b)), (sin(b), cos(b))) if chamber else ((sin(b), cos(b)), (cos(b), -sin(b)))
    got = []
    for f in mesh.faces:
        s = [(q[0]-centre[0])*side[0]+(q[2]-centre[1])*side[1]+1e-9 for q in f]
        if min(s) > 0 or max(s) < 0:
            continue
        for i in range(3):
            if (s[i-1] < 0) != (s[i] < 0):
                t = s[i-1]/(s[i-1]-s[i])
                q = tuple(a+t*(c-a) for a, c in zip(f[i-1], f[i]))
                r = (q[0]-centre[0])*out_[0]+(q[2]-centre[1])*out_[1]
                if r > 0:
                    got.append((r, q[1]))
    return got


def hoop(bad, node, mesh, bearing, r, y, centre=(0, 0), chamber=True):
    got = [(a, b) for a, b in section(mesh, bearing, centre, chamber) if r[0]-.004 <= a <= r[1]+.004 and y[0]-.003 <= b <= y[1]+.003]
    if not got:
        bad.no(node, "no hoop all round", f"none at bearing {bearing:.1f}")
        return
    lo_r, hi_r = min(a for a, _ in got), max(a for a, _ in got)
    lo_y, hi_y = min(b for _, b in got), max(b for _, b in got)
    if lo_r > r[0]+.0022 or hi_r < r[1]-.0017 or lo_y > y[0]+TOL or hi_y < y[1]-TOL:
        bad.no(node, "the hoop's section short", "r %.4f to %.4f, y %.4f to %.4f at bearing %.1f" % (lo_r, hi_r, lo_y, hi_y, bearing))


def discs(bad, node, mesh, e, head_up):
    """Both cheeks' discs: outline, face, trunnion, bushed holes and the turning arrow."""
    for s in (1, -1):
        side = "+X" if s > 0 else "-X"
        near = mesh.near((min(s*.53, s*.62), -.14, -.14), (max(s*.53, s*.62), .14, .14))
        dots = cloud(near.faces, .004)
        for a in (0, 45, 135, 180, 225, 315):
            y, z = .1275*sin(radians(a)), .1275*cos(radians(a))
            if not any(abs(q[1]-y) < .004 and abs(q[2]-z) < .004 and s*q[0] >= .55 for q in dots):
                bad.no(node, f"the {side} disc not of radius .130", f"nothing at {a} degrees", (s*.57, y, z))
        seen = []
        for a in range(0, 360, 20):
            for rho in (.05, .065, .08):
                y, z = rho*sin(radians(a)), rho*cos(radians(a))
                t, _ = near.first((s*.64, y, z), (-s, 0, 0), .1)
                if t is not None:
                    seen.append(.64-t)
        if not seen or abs(max(seen)-.585) > .001+TOL:
            bad.no(node, f"the {side} disc's face not at |x| .584 or .586", "at %.4f" % max(seen) if seen else "no face", (s*.585, 0, .065))
        pin = [q for f, p in zip(near.faces, near.paint) if p == "steel" for q in f if hypot(q[1], q[2]) <= .0255 and s*q[0] >= .587]
        if not pin:
            bad.no(node, f"no {side} trunnion pin", "", (s*.6, 0, 0))
        else:
            out = max(s*q[0] for q in pin)
            if abs(out-e["trunnion"]["out"]) > TOL:
                bad.no(node, f"the {side} trunnion pin does not end at |x| .612", mm(out-e["trunnion"]["out"]), (s*out, 0, 0))
            wide = max(hypot(q[1], q[2]) for q in pin)
            if abs(wide-e["trunnion"]["r"]) > TOL:
                bad.no(node, f"the {side} trunnion pin not radius .025", mm(wide), (s*out, 0, 0))
        for a in e["holes"]:
            y, z = e["hole_at"]*sin(radians(a)), e["hole_at"]*cos(radians(a))
            what = f"the {side} disc's hole at {a:g} degrees"
            d, q = line_gap(near, 0, (y, z), tuple(sorted((s*.5601, s*.5859))))
            if d < .0095-TOL:
                bad.no(node, what+" blocked or not there", "clear only to radius "+mm(d), (s*.573, y, z))
                continue
            for x in (.566, .574, .580):
                got = []
                for k in range(0, 360, 45):
                    t, paint = near.first((s*x, y, z), (0, cos(radians(k)), sin(radians(k))), .04)
                    got.append((t, paint))
                if any(t is None or not .009 <= t <= .0101 for t, _ in got):
                    far = max((t or .04) for t, _ in got)
                    bad.no(node, what+" not radius .0095 there", "wall at up to "+mm(far), (s*x, y, z))
                elif any(p != "bronze" for _, p in got):
                    bad.no(node, what+" not bushed in bronze", "/".join(sorted({p for _, p in got})), (s*x, y, z))
        arrow(bad, node, mesh, s, side, head_up)


def arrow(bad, node, mesh, s, side, head_up):
    marks = mesh.where(lambda f, p: p == "marking" and min(s*q[0] for q in f) >= .575 and max(hypot(q[1], q[2]) for q in f) <= .14)
    if not marks.faces:
        bad.no(node, f"no turning arrow on the {side} disc", "", (s*.586, 0, .11))
        return
    got = [(hypot(q[1], q[2]), degrees(atan2(q[1], q[2])), q) for q in points(marks.faces, .002)]
    for rho, a, q in got:
        if not .094-TOL <= rho <= .124+TOL:
            bad.no(node, f"the {side} arrow outside radius .094 to .124", mm(rho), q)
        if not -77 <= a <= 32:
            bad.no(node, f"the {side} arrow outside 75 below to 30 above +Z", "%.0f degrees" % a, q)
    lo, hi = min(a for _, a, _ in got), max(a for _, a, _ in got)
    if lo > -72 or hi < 27:
        bad.no(node, f"the {side} arrow not from -75 to 30 degrees", "%.0f to %.0f" % (lo, hi))
    wide = lambda rows: max((max(r for r, a, _ in rows if floor(a/4) == k)-min(r for r, a, _ in rows if floor(a/4) == k)
                             for k in {floor(a/4) for _, a, _ in rows}), default=0)
    third = (hi-lo)/3
    bottom, top = wide([g for g in got if g[1] < lo+third]), wide([g for g in got if g[1] > hi-third])
    head, tail = (top, bottom) if head_up else (bottom, top)
    if head < tail+.005:
        bad.no(node, f"the {side} arrow's head not at its {'upper' if head_up else 'lower'} end", "%s wide there, %s at the other" % (mm(head), mm(tail)))


def chevrons(bad, node, mesh):
    marks = mesh.where(lambda f, p: p == "marking" and min(q[2] for q in f) > .52 and max(abs(q[0]) for q in f) < .2)
    got = pieces(marks) if marks.faces else []
    if len(got) != 3:
        bad.no(node, "not three chevrons at bearing 270", f"{len(got)} found", (0, -.39, .556))
        return
    for one in got:
        lo, hi = one.bounds()
        mid, half = (lo[0]+hi[0])/2, (hi[0]-lo[0])/2
        dots = list(points(one.faces, .0015))
        apex = max((q[1] for q in dots if abs(q[0]-mid) < .12*half), default=-9)
        ends = max((q[1] for q in dots if abs(q[0]-mid) > .9*half), default=9)
        if apex < ends+.003:
            bad.no(node, "a chevron does not point up", "middle %s over its ends" % mm(apex-ends), (mid, apex, hi[2]))


def lugs(bad, node, mesh, notch):
    stripes = {}
    pins = {"upper": (UPPER_PIN[1], .024, .036), "lower": (LOWER_PIN[1], .032, .044)}
    for b in FINGERS:
        c, s_ = cos(radians(b)), sin(radians(b))
        local = mesh.moved(lambda q: (q[0]*c-q[2]*s_, q[1], q[0]*s_+q[2]*c)).near((.45, -.49, -.11), (.6, -.29, .11))
        solid = Solid(local)
        for which, (y, t0, t1) in pins.items():
            what = f"{which} lugs at {b}"
            at = lambda a, r, t: (.545+r*cos(radians(a)), y+r*sin(radians(a)), t)
            world = lambda q: (q[0]*c+q[2]*s_, q[1], -q[0]*s_+q[2]*c)
            for t in (0, -.018, .018):
                for a in range(10, 360, 60):
                    d, paint = local.first((.545, y, t), (cos(radians(a)), sin(radians(a)), 0), .04)
                    if d is None or not .0085 <= d <= .0096 or paint != "steel":
                        bad.no(node, f"{what}: no steel pin of radius .009", "nothing" if d is None else f"{paint} at {mm(d)}", world((.545, y, t)))
            drive = []
            for side in (-1, 1):
                mid = side*(t0+t1)/2
                if sum(solid.inside(at(a, .012, mid)) for a in range(5, 360, 45)) < 6:
                    bad.no(node, f"{what}: no lug at {mm(t0)} to {mm(t1)}", "", world((.545, y, mid)))
                    continue
                first = [local.first(at(a, .0115, 0), (0, 0, side), .06)[0] for a in range(5, 360, 45)]
                first = [d for d in first if d is not None]
                if not first or min(first) < t0-TOL or sorted(first)[len(first)//2] > t0+.001:
                    bad.no(node, f"{what}: inner face not at {mm(t0)} from the middle", "none" if not first else mm(min(first)), world((.545, y, side*t0)))
                for d3 in ((1, 0, 0), (0, 1 if which == "upper" else -1, 0)):
                    exits = local.hits((.545, y, mid), d3, .0175)
                    far = max((d for d, _ in exits), default=None)
                    if far is None or far < .0145:
                        bad.no(node, f"{what}: lug not of radius .015", "none within 17 mm" if far is None else mm(far), world((.545, y, mid)))
                if not local.where(lambda f, p: p == "stripe" and min(side*q[2] for q in f) >= t0-.001 and max(side*q[2] for q in f) <= t1+.001
                                   and min(q[0] for q in f) >= .553 and all(abs(q[1]-y) <= .016 for q in f)).faces:
                    bad.no(node, f"{what}: no stripe on the outer edge", "", world((.56, y, mid)))
                out = local.where(lambda f, p: p == "graphite" and min(side*q[2] for q in f) >= t0 and all(hypot(q[0]-.545, q[1]-y) <= .0165 for q in f))
                if out.faces:
                    drive.append(out)
            got = local.where(lambda f, p: p == "stripe" and min(q[0] for q in f) >= .553 and all(abs(q[1]-y) <= .016 for q in f))
            if got.faces:
                lo, hi = got.bounds()
                stripes[(b, which)] = (lo[1], hi[1])
            if len(drive) != 1:
                bad.no(node, f"{what}: not one graphite drive on one outer side", f"{len(drive)} found", world((.545, y, t1+.02)))
            else:
                lo, hi = drive[0].bounds()
                long_, wide = hi[2]-lo[2], max(hypot(q[0]-.545, q[1]-y) for q in drive[0].verts())
                if not .030 <= long_ <= .050 or abs(wide-.015) > .001:
                    bad.no(node, f"{what}: drive not radius .015 and about .040 long", f"radius {mm(wide)}, {mm(long_)} long", world((.545, y, (lo[2]+hi[2])/2)))
        for which, (wide, edge) in notch.items():
            y = pins[which][0]
            spans = [(.45, .62), (edge+TOL, -.30) if which == "upper" else (-.5, edge-TOL), (-wide+TOL, wide-TOL)]
            spin = lambda poly, paint: not (paint == "steel" and all(hypot(q[0]-.545, q[1]-y) <= .0095 for q in poly))
            p = entered(local, spans, spin)
            if p:
                bad.no(node, f"something in the {which} finger notch at {b}", "%s from the lug's middle" % mm(abs(p[2])),
                       (p[0]*c+p[2]*s_, p[1], -p[0]*s_+p[2]*c))
    return stripes


def feet(bad, node, mesh, e, centre=(0, 0), chamber=True):
    (r0, r1), (y,), bearings = e["feet"]
    rubber = mesh.where(lambda f, p: p == "rubber")
    for b in bearings:
        got = []
        for q in rubber.verts():
            x, z = q[0]-centre[0], q[2]-centre[1]
            a = degrees(atan2(-z, x) if chamber else atan2(x, z))
            if abs((a-b+180) % 360-180) <= 5:
                got.append((q[1], hypot(x, z), q))
        if not got:
            bad.no(node, f"no rubber foot at bearing {b}", "")
            continue
        low = min(got)
        if abs(low[0]-y) > TOL:
            bad.no(node, f"the foot at {b} does not stand at y {y}", mm(low[0]-y), low[2])
        sole = [g for g in got if g[0] < y+.012]
        lo, hi = min(g[1] for g in sole), max(g[1] for g in sole)
        if abs(lo-r0) > .001 or abs(hi-r1) > .001:
            bad.no(node, f"the foot at {b} not radius {r0} to {r1}", "%.4f to %.4f" % (lo, hi), low[2])


def rim_collar(bad, mesh):
    e = M["frame_rim"]["Collar"]
    node = "frame_rim Collar"
    shell(bad, node, mesh, e)
    for i in range(48):
        b = i*7.5+.4
        if all(abs((b-f+180) % 360-180) > 5 for f in FINGERS):
            hoop(bad, node, mesh, b, (.524, .556), (-.425, -.355))
    discs(bad, node, mesh, e, True)
    chevrons(bad, node, mesh)
    feet(bad, node, mesh, e)
    return lugs(bad, node, mesh, e["notch"])


def ring_collar(bad, mesh):
    e = M["frame_ring"]["Collar"]
    node = "frame_ring Collar"
    axes = {b: (HOOK_R*sin(radians(b)), AXIS_Z+HOOK_R*cos(radians(b))) for b in HOOKS}
    shell(bad, node, mesh, e, (0, AXIS_Z), list(axes.values()))
    g0, g1 = e["gap"]["bearings"]
    below = e["gap"]["below"]
    for poly, _ in clipped(mesh, [(None, None), (None, below-TOL), (None, None)]):
        for a, sign in ((g0, 1), (g1, -1)):                     # the wedge between the two bearings
            n = (cos(radians(a))*sign, -sin(radians(a))*sign)
            poly = B.cut(poly, [q[0]*n[0]+(q[2]-AXIS_Z)*n[1]-TOL for q in poly]) if poly else []
        if poly and area_of(poly) > 1e-8:
            q = poly[0]
            bad.no(node, f"something in the gap b {g0} to {g1} below y {below}", "%s under" % mm(below-min(p[1] for p in poly)), q)
    for b in (125, 135, 145):
        got = [(a, y) for a, y in section(mesh, b, (0, AXIS_Z), False) if y > below-.003]
        if not got or abs(min(y for _, y in got)-below) > .001 or abs(max(y for _, y in got)-e["shell"]["y"][1]) > TOL:
            bad.no(node, "no arch over the gap from y .085 to .150", f"at bearing {b}: " + ("nothing" if not got else "y %.3f to %.3f" % (min(y for _, y in got), max(y for _, y in got))))
        elif b == 135 and (abs(min(a for a, _ in got)-.556) > .0012 or abs(max(a for a, _ in got)-.600) > .0012):
            bad.no(node, "the arch not radius .556 to .600", "%.4f to %.4f" % (min(a for a, _ in got), max(a for a, _ in got)))
    b = 151.5
    while b < 360+118.6:
        hoop(bad, node, mesh, b, (.554, .580), (-.050, .020), (0, AXIS_Z), False)
        b += 7.5
    discs(bad, node, mesh, e, False)
    feet(bad, node, mesh, e, (0, AXIS_Z), False)
    sleeve = {}
    y0, y1 = e["sleeve_y"]
    for b, a in axes.items():
        what = f"sleeve at {b}"
        d, q = line_gap(mesh, 1, a)
        if d < LINING[0]-TOL:
            bad.no(node, f"{what}: bore under radius {LINING[0]}", "radius "+mm(d), q)
        near = mesh.near((a[0]-.05, -.2, a[1]-.05), (a[0]+.05, .2, a[1]+.05))
        for y in (-.045, -.02, 0, .012):
            for k in range(5, 360, 30):
                t, paint = near.first((a[0], y, a[1]), (cos(radians(k)), 0, sin(radians(k))), .04)
                if t is None or not LINING[0]-TOL <= t <= LINING[1] or paint != "bronze":
                    bad.no(node, f"{what}: no bronze lining of bore {LINING[0]}", "nothing" if t is None else f"{paint} at {mm(t)}", (a[0], y, a[1]))
        line = [q for f, p in zip(near.faces, near.paint) if p == "bronze" and all(hypot(q[0]-a[0], q[2]-a[1]) <= LINING[1]+TOL for q in f) for q in f]
        if line:
            lo, hi = min(q[1] for q in line), max(q[1] for q in line)
            sleeve[b] = (lo, hi)
            if abs(lo-y0) > .001 or abs(hi-y1) > .001:
                bad.no(node, f"{what}: not from y {y0} to {y1}", "%.4f to %.4f" % (lo, hi), (a[0], lo, a[1]))
    return sleeve


# ---------------------------------------------------------------- fingers, hook, tooth, pad

def eye(bad, node, mesh, r=.0095):
    d, q = line_gap(mesh, 2, (0, 0))
    if d < r-TOL:
        bad.no(node, f"eye's bore blocked or under radius {r}", "radius "+mm(d), q)
        return
    for z in (0, .008, -.008, .015, -.015, .019, -.019):
        got = [mesh.first((0, 0, z), (cos(radians(a)), sin(radians(a)), 0), .03)[0] for a in range(5, 360, 30)]
        if all(t is not None and .009 <= t <= .0101 for t in got):
            return
    bad.no(node, f"no eye of bore radius {r} round the pin", "", (0, 0, 0))


def finger_stripe(bad, node, mesh, lug, pin_y, b):
    mine = mesh.where(lambda f, p: p == "stripe" and min(q[0] for q in f) >= .010 and max(q[0] for q in f) >= .0145)
    if not mine.faces:
        bad.no(node, "no stripe line across the eye's outer face (x .016)", "", (.016, 0, 0))
    elif lug:
        lo, hi = mine.bounds()
        if min(hi[1]+pin_y, lug[1])-max(lo[1]+pin_y, lug[0]) < .002:
            bad.no(node, "eye's stripe not in line with the lugs'", "y %.4f, lugs %.4f at %s" % ((lo[1]+hi[1])/2+pin_y, (lug[0]+lug[1])/2, b), (.016, (lo[1]+hi[1])/2, 0))


def upper(bad, mesh, stripes):
    e = M["frame_rim"]["Upper"]
    boxed(bad, "Upper", mesh, e["box"])
    for x in ((.0165, None), (None, -.0165)):
        p = entered(mesh, [x, (TOL, None), (None, None)])
        if p:
            bad.no("Upper", "over y 0 further than .016 from the pin", mm(abs(p[0])), p)
    (x0, x1), y, (z0, z1) = e["sole"]
    flat(bad, "Upper", mesh, "sole", [(x, z) for x in span(x0+.0004, x1, 5) for z in span(z0+.0002, z1-.0002, 5)], -.1, 1, y, ("worn", "steel"))
    eye(bad, "Upper", mesh, .0095)
    for b in FINGERS:
        finger_stripe(bad, "Upper", mesh, stripes.get((b, "upper")), UPPER_PIN[1], b)


def lower(bad, mesh, stripes):
    e = M["frame_rim"]["Lower"]
    boxed(bad, "Lower", mesh, e["box"])
    for x in ((.0165, None), (None, -.0165)):
        p = entered(mesh, [x, (None, .0025), (None, None)])
        if p:
            bad.no("Lower", "below y .003 further than .016 from the pin", mm(abs(p[0])), p)
    (x0, x1), y, (z0, z1) = e["sole"]
    x0, x1 = -.100, -.045                                        # brief.md asks more than the bearing patch
    for side in (-1, 1):
        flat(bad, "Lower", mesh, "sole", [(x, side*z) for x in span(x0+.0005, x1-.0005, 9) for z in span(z0+.0003, z1-.0003, 4)], .1, -1, y, ("worn", "steel"))
        got = [mesh.first((x, .1, side*z), (0, -1, 0), .2)[0] for x in span(-.119, -.101, 7) for z in span(.0165, .0295, 7)]
        top = max((.1-t for t in got if t is not None), default=0)
        if abs(top-.056) > TOL:
            bad.no("Lower", "a tine does not rise to y .056", mm(top-.056), (-.11, top, side*.023))
    for poly, _ in clipped(mesh, [(None, None), (.035+TOL, None), (None, None)]):
        if area_of(poly) > 1e-8 and any(q[0] > -.0995 or abs(q[2]) < .0155-TOL for q in poly):
            q = max(poly, key=lambda q: q[0])
            bad.no("Lower", "over y .035 outside the two tines", mm(max(p[1] for p in poly)-.035), q)
    (sx0, sx1), (sy0, _), (sz0, sz1) = e["slot"]
    p = entered(mesh, [(sx0, sx1-TOL), (sy0, None), (sz0+TOL, sz1-TOL)])
    if p:
        bad.no("Lower", f"something between the tines (z +-{sz1})", "%s from the middle" % mm(abs(p[2])), p)
    eye(bad, "Lower", mesh, .0095)
    for b in FINGERS:
        finger_stripe(bad, "Lower", mesh, stripes.get((b, "lower")), LOWER_PIN[1], b)


def hook(bad, mesh, sleeve):
    e = M["frame_ring"]["Hook"]
    boxed(bad, "Hook", mesh, e["box"])
    for y in (-.03, -.008, .012, .05, .09, .14, .19, .25, .31):
        for a in (0, 45, 90, 270, 315) if y < .0 else (0, 45, 90, 135, 180, 225, 270, 315):
            got = mesh.hits((0, y, 0), (cos(radians(a)), 0, sin(radians(a))), .0145)
            far = max((d for d, _ in got), default=None)
            if far is None or not SHAFT-.0007 <= far <= SHAFT+TOL:
                bad.no("Hook", "shaft not round, radius .012", "nothing within 14 mm" if far is None else mm(far), (0, y, 0))
    for q in mesh.verts():
        if q[1] > .3405 and hypot(q[0], q[2]) > e["nut_r"]+TOL:
            bad.no("Hook", f"the nut wider than radius {e['nut_r']}", mm(hypot(q[0], q[2])), q)
        if q[0] <= -.015 and q[1] > .145+TOL:
            bad.no("Hook", "blade over y .145", "by "+mm(q[1]-.145), q)
    (x0, x1), y, (z0, z1) = e["heel"]
    low = mesh.where(lambda f, p: max(q[1] for q in f) < .05)
    flat(bad, "Hook", low, "heel", [(x, z) for x in span(x0, x1, 5) for z in span(z0+.0002, z1-.0002, 5)], .06, -1, y, ("steel",))
    sy, sz = e["slot"]["y"], e["slot"]["z"]
    p = entered(mesh, [(-.111, -.060), (sy+TOL, None), (-sz+TOL, sz-TOL)])
    if p:
        bad.no("Hook", f"the tooth's slot not open (from y {sy}, z +-{sz})", "%s from its middle" % mm(abs(p[2])), p)
    t, _ = mesh.first((-.094, sy+.02, 0), (0, -1, 0), .06)
    if not p and (t is None or abs(sy+.02-t-sy) > .001):
        bad.no("Hook", f"the slot's floor not at y {sy}", "none" if t is None else mm(.02-t), (-.094, sy, 0))
    for side in (-1, 1):
        t, _ = mesh.first((-.094, .2, side*.0111), (0, -1, 0), .2)
        if t is None or abs(.2-t-.145) > .001:
            bad.no("Hook", "no cheek beside the slot up to y .145", "none" if t is None else "top at %.4f" % (.2-t), (-.094, .145, side*.0111))
    for f, paint in zip(mesh.faces, mesh.paint):
        if all(q[1] > .021 and hypot(q[0], q[2]) <= SHAFT+TOL for q in f) and paint not in ("steel", "stripe") and area_of(f) > 1e-7:
            bad.no("Hook", "shaft not steel above y .02", paint, f[0])
    ring = mesh.where(lambda f, p: p == "stripe" and all(hypot(q[0], q[2]) <= .0135 for q in f))
    y0, y1 = e["stripe"]
    if not ring.faces:
        bad.no("Hook", "no stripe ring on the shaft", "", (0, y0, 0))
        return
    lo, hi = ring.bounds()
    if abs(lo[1]-y0) > .001 or abs(hi[1]-y1) > .001 or min(hi[0], -lo[0], hi[2], -lo[2]) < .0095:
        bad.no("Hook", f"stripe ring not round the shaft at y {y0} to {y1}", "y %.3f to %.3f" % (lo[1], hi[1]), (0, lo[1], 0))
    for b, (s0, s1) in sleeve.items():
        if lo[1]+HOOK_Y < s0-TOL or hi[1]+HOOK_Y > s1+TOL:
            bad.no("Hook", f"stripe ring shows out of the sleeve at {b} with the hook up", "y %.3f to %.3f, sleeve %.3f to %.3f" % (lo[1]+HOOK_Y, hi[1]+HOOK_Y, s0, s1), (0, hi[1], 0))


def tooth(bad, mesh):
    e = M["frame_ring"]["Tooth"]
    boxed(bad, "Tooth", mesh, e["box"])
    if set(mesh.paint) != {"steel"}:
        bad.no("Tooth", "not all steel", "/".join(sorted(set(mesh.paint))))
    bite = SPEC["fit"]["pair"]["hook"]["bite"]
    spots = [(x, z) for x in span(bite[0]-HOOK_R+.0004, bite[1]-HOOK_R-.0004, 5) for z in span(-.0096, .0096, 5)]
    flat(bad, "Tooth", mesh, "upper face", spots, .2, -1, e["box"][1][1], ("steel",))
    flat(bad, "Tooth", mesh, "lower face", spots, .06, 1, e["box"][1][0], ("steel",))


def pad(bad, mesh):
    e = M["guide_pad"]["Pad"]
    foot, post = e["boxes"]
    v = mesh.verts()
    for k, want, pick in ((0, foot[0][0], min), (0, foot[0][1], max), (2, foot[2][0], min), (2, foot[2][1], max), (1, 0, min), (1, post[1][1], max)):
        got = pick(q[k] for q in v)
        if abs(got-want) > TOL:
            bad.no("Pad", f"{'xyz'[k]} reaches {got:+.4f}, not {want:+.3f}", mm(got-want), pick(v, key=lambda q: q[k]))
    for q in points(mesh.faces, .002):
        if not any(all(box[k][0]-TOL <= q[k] <= box[k][1]+TOL for k in range(3)) for box in (foot, post)):
            bad.no("Pad", "outside its two boxes", mm(max(abs(q[0]), abs(q[2]))), q)
    if not any(abs(q[1]-foot[1][1]) <= TOL and (q[0] < post[0][0]-.002 or abs(q[2]) > post[2][1]+.002) for q in v):
        bad.no("Pad", "the foot with its bolts does not reach y .020")
    r, y = e["face"]
    flat(bad, "Pad", mesh, "rubber face", [(0, 0)]+[(k*cos(radians(a)), k*sin(radians(a))) for k in (r*.6, r) for a in range(3, 360, 30)],
         .2, -1, y, ("rubber",))
    for paint, what in (("yellow", "post"), ("steel", "cup")):
        if paint not in mesh.paint:
            bad.no("Pad", f"no {paint} {what}")


# ---------------------------------------------------------------- marks on the real flare

def flare():
    verts, tris = B.mesh("BP-157__001")
    v = [(p[0], p[2]+1.935, -p[1]) for p in verts]
    return Mesh([tuple(v[i] for i in t) for t in tris])


def marks(bad, name, mesh, real, bearing):
    e = M["flare_marks"][name]
    b = radians(bearing)
    local = lambda q: (q[0]*cos(b)-q[2]*sin(b), q[1], q[0]*sin(b)+q[2]*cos(b))       # (out, up, across)
    world = lambda q: (q[0]*cos(b)+q[2]*sin(b), q[1], -q[0]*sin(b)+q[2]*cos(b))
    mine = mesh.moved(local)
    bars = e["bars"]
    rim = real.near((-.6, -.01, -.6), (.6, .03, .6)).moved(local).near((.43, -.01, -.06), (.52, .03, .06))
    if set(mesh.paint) != {"marking"}:
        bad.no(name, "not all in marking paint", "/".join(sorted(set(mesh.paint))))
    if min(q[0] for q in mine.verts()) < .42:
        bad.no(name, f"not at bearing {bearing}", "", mesh.faces[0][0])
        return
    facet = M["flare_marks"]["facet"][0]
    across = [q[2] for q in mine.verts()]
    off = (min(across)+max(across))/2-(bars[0][0]+bars[-1][1])/2
    if abs(off) > .0015:
        bad.no(name, f"not at bearing {bearing}", "%.1f degrees off" % degrees(off/facet), world((facet, .015, off)))
        return

    def gap(q):
        return min(point_tri(q, f) for f, (lo, hi) in zip(rim.faces, rim.box) if all(lo[k]-.008 <= q[k] <= hi[k]+.008 for k in range(3))) \
            if any(all(lo[k]-.008 <= q[k] <= hi[k]+.008 for k in range(3)) for lo, hi in rim.box) else .008

    worst = max(((gap(q), q) for q in cloud(mine.faces, .0015)), key=lambda g: g[0])
    if worst[0] > .00065:
        bad.no(name, "stands off the real flare (skin .0003, never over .0006)", mm(worst[0]), world(worst[1]))
    def widths(plane, value, pick):
        """The stretches across that the mark covers where the plane coordinate = value cuts it."""
        got = []
        for f in mine.faces:
            s = [q[plane]-value for q in f]
            if min(s) > 0 or max(s) < 0:
                continue
            ends = []
            for i in range(3):
                if (s[i-1] < 0) != (s[i] < 0):
                    t = s[i-1]/(s[i-1]-s[i])
                    ends.append(tuple(a+t*(c-a) for a, c in zip(f[i-1], f[i])))
            if len(ends) == 2 and all(pick(q) for q in ends):
                got.append(tuple(sorted((ends[0][2], ends[1][2]))))
        got.sort()
        out = []
        for lo, hi in got:
            if out and lo <= out[-1][1]+.0008:
                out[-1][1] = max(out[-1][1], hi)
            else:
                out.append([lo, hi])
        return out

    for plane, values, pick, where in ((1, (.0047, .0093, .0128), lambda q: q[0] > .47, "up the edge"),
                                       (0, (.4652, .4703, .4747), lambda q: q[1] > .0145, "over the top")):
        for value in values:
            got = widths(plane, value, pick)
            if len(got) != len(bars):
                bad.no(name, f"not {len(bars)} bar{'s' if len(bars) > 1 else ''} {where}", f"{len(got)} found", world((facet, value, 0) if plane else (value, .015, 0)))
                break
            off = max(abs(a-c) for g, want in zip(got, bars) for a, c in zip(g, want))
            if off > .0006:
                bad.no(name, f"bar's sides not where stated, {where}", "off by "+mm(off), world((facet, value, got[0][0]) if plane else (value, .015, got[0][0])))
                break
    for lo, hi in bars:
        for across in (lo+.0012, (lo+hi)/2, hi-.0012):
            for y in (.0045, .009, .013):
                a, _ = mine.first((.52, y, across), (-1, 0, 0), .1)
                r, _ = rim.first((.52, y, across), (-1, 0, 0), .1)
                if a is None or r is None or not .0002 <= r-a <= .0004:
                    bad.no(name, "skin on the edge not .0003 proud", "bare" if a is None else mm((r or a)-a), world((facet, y, across)))
            for u in (.4645, .470, .476):
                a, _ = mine.first((u, .05, across), (0, -1, 0), .1)
                r, _ = rim.first((u, .05, across), (0, -1, 0), .1)
                if a is None or r is None or not .0002 <= r-a <= .0004:
                    bad.no(name, "skin on the top not .0003 proud", "bare" if a is None else mm((r or a)-a), world((u, .015, across)))
    v = mine.verts()
    low = min(q[1] for q in v)
    if not .001-TOL <= low <= .004:
        bad.no(name, "bar does not start at y .001", "starts at %.4f" % low, world(min(v, key=lambda q: q[1])))
    # The flat ends where the chamfer begins.
    inwards = M["flare_marks"]["inwards"]
    inner = min((q[0] for q in v if q[1] > .0095), default=9)
    if abs(inner-inwards) > TOL:
        bad.no(name, f"bar over the upper face does not end at radius {inwards}", "ends at %.4f" % inner, world((inner, .015, bars[0][0])))


# ---------------------------------------------------------------- moving, among the real parts

@cache
def accelerator():
    """Build the optional local sweep helper once. Plain Python still works without a compiler."""
    import shutil
    import subprocess
    import tempfile
    if not shutil.which("c++"):
        return None
    with tempfile.TemporaryDirectory() as tmp:
        lib = Path(tmp)/"sweep.so"
        try:
            subprocess.run(["c++", "-std=c++17", "-O3", "-shared", "-fPIC", str(HERE/"sweep.cpp"), "-o", str(lib)], check=True)
            run = ctypes.CDLL(str(lib)).sweep
        except (OSError, subprocess.CalledProcessError):
            return None
        ptr = ctypes.POINTER(ctypes.c_double)
        run.argtypes = [ptr, ctypes.c_int]*3 + [ctypes.c_double, ctypes.c_double, ptr, ctypes.c_int]
        return run


def accelerated(run, moving, static, poses, step):
    def pack(values):
        row = array("d", values)
        return (ctypes.c_double*len(row)).from_buffer(row)

    def faces(mesh):
        if "packed" not in mesh.made:
            mesh.made["packed"] = pack(x for f in mesh.faces for p in f for x in p)
        return mesh.made["packed"]

    def matrix(fn):
        origin = fn((0, 0, 0))
        yield from origin
        for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
            yield from sub(fn(v), origin)

    turn = callable(poses)
    if turn:
        poses = poses(max(hypot(y, z) for _, y, z in moving.verts()+static.verts()))
    best, point = len(poses), None
    for i, src, dst in ((1, moving, static), (2, static, moving)):
        transforms = pack(x for pose in poses[:best] for x in matrix(pose[i]))
        hit = (ctypes.c_double*3)()
        n = run(faces(src), len(src), faces(dst), len(dst), transforms, best, step, TOL, hit, turn)
        if n < best:
            best, point = n, tuple(hit) if i == 1 else poses[n][1](hit)
            if not best:
                break
    if point is not None:
        return poses[best][0], point


def clash(moving, static, poses, step=.004, axis=None, only=lambda q: True):
    """The first pose at which the moving surface is in the static solid, or the static in the moving one, deeper than
    TOL. poses: (label, rest -> static's frame, back). With `axis`, poses turn about that axis through the origin."""
    if accelerator():
        return accelerated(accelerator(), moving, static, poses, step)
    movers, stays = moving.cloud(step), [q for q in static.cloud(step) if only(q)]
    if axis is not None:
        movers, stays = same_radii(movers, stays, axis), same_radii(stays, movers, axis)
    if not movers and not stays:
        return None
    if callable(poses):                                     # as fine as the farthest of what could meet needs
        others = [k for k in range(3) if k != axis]
        poses = poses(max(hypot(q[others[0]], q[others[1]]) for q in movers+stays))
    a, b = moving.solid(), static.solid()
    for n, (label, fwd, back) in enumerate(poses):
        for p in movers:
            q = fwd(p)
            if (b.on_skin(q) or n == 0) and b.deep(q):
                return label, q
        for q in stays:
            p = back(q)
            if (a.on_skin(p) or n == 0) and a.deep(p):
                return label, q
    return None


def same_radii(mine, theirs, axis):
    """Those of `mine` that could meet `theirs` as they turn about the axis: same place along it, same distance from it."""
    others = [k for k in range(3) if k != axis]
    bins = {}
    for p in theirs:
        k, r = floor(p[axis]/.004), hypot(p[others[0]], p[others[1]])
        lo, hi = bins.get(k, (9, -9))
        bins[k] = (min(lo, r), max(hi, r))
    out = []
    for p in mine:
        k, r = floor(p[axis]/.004), hypot(p[others[0]], p[others[1]])
        if any(k+i in bins and bins[k+i][0]-.004 <= r <= bins[k+i][1]+.004 for i in (-1, 0, 1)):
            out.append(p)
    return out


def same(p):
    return p


def still(label=""):
    return [(label, same, same)]


def placed(mesh, at, yaw=0.0):
    return mesh.moved(lambda q: add(ry(q, yaw), at))


def finger_at(mesh, b, pin):
    r, y = pin
    return placed(mesh, (r*cos(radians(b)), y, -r*sin(radians(b))), b)


def hook_at(mesh, b):
    return placed(mesh, (HOOK_R*sin(radians(b)), HOOK_Y, AXIS_Z+HOOK_R*cos(radians(b))), b-90)


def clear_turn(mesh, fixed):
    """Enclose the spinning mesh in coaxial cylinders, splitting off the two
    projecting pins. A clear cylinder proves the entire turn in one test."""
    if "sweep" not in mesh.made:
        cylinders = []
        for interval in ((None, -.589), (-.589, .589), (.589, None)):
            pts = [p for poly, _ in clipped(mesh, [interval, (None, None), (None, None)]) for p in poly]
            if pts:
                xs = [p[0] for p in pts]
                cylinders.append((min(xs), max(xs), max(hypot(y, z) for _, y, z in pts)))
        mesh.made["sweep"] = cylinders
    for lo, hi, r in mesh.made["sweep"]:
        # Leave the cap contact plane out by one micron, well inside TOL.
        box = [(lo+1e-6, hi-1e-6), (-r, r), (-r, r)]
        if hi-lo <= 2e-6 or any(flat_dist([(y, z) for _, y, z in poly], (0, 0)) <= r
                                for poly, _ in clipped(fixed, box)):
            return False
        if fixed.solid().inside(((lo+hi)/2, 0, 0)):
            return False
    return True


def turning(bad, frame, parts, hanger, angle):
    """The loaded collar about X in the yoke, with both lock pins pulled; and both pins home at either end."""
    travel = M["frame_hanger"]["Index"]["travel"][0]
    fixed = {}
    for name in ("Yoke", "Bridge"):
        if name in hanger:
            fixed[name] = hanger[name]
    if "Index" in hanger:
        fixed["Index pulled"] = placed(hanger["Index"], (travel, 0, 0))
        fixed["-X Index pulled"] = placed(hanger["Index"], (-travel, 0, 0), 180)
    for what, other in fixed.items():
        for node, mesh in parts:
            if clear_turn(mesh, other):
                continue

            def poses(radius):
                n = int(abs(angle)/min(3.0, degrees(.004/max(radius, .08))))+2
                return [("%.0f degrees turned" % abs(t), about_x(t), about_x(-t)) for t in span(0, angle, n)]

            got = clash(mesh, other, poses, axis=0)
            if got:
                bad.no(node, f"the {frame} turning fouls the {what}", got[0], got[1])
    collar = parts[0][1]
    if "Index" not in hanger:
        return
    pin_y, _, pin_r = M["frame_hanger"]["Index"]["pin"]
    solid = Solid(collar)
    for s, mesh in ((1, hanger["Index"]), (-1, placed(hanger["Index"], (0, 0, 0), 180))):
        side = "+X" if s > 0 else "-X"
        near = mesh.where(lambda f, p: max(s*q[0] for q in f) < .602)
        for when, t in (("start", 0), ("end", angle)):
            what = f"the {side} index pin not home in a hole at the {when} of the turn"
            for p in cloud(near.faces, .003):
                if solid.deep(rx(p, -t)):
                    bad.no(f"{frame} Collar", what, "fouls the collar", p)
                    break
            # A hole round it: collar close all round the pin.
            axis = rx((0, pin_y, 0), -t)
            for k in range(0, 360, 45):
                d3 = rx((0, cos(radians(k)), sin(radians(k))), -t)
                d, _ = collar.first((s*.573, axis[1], axis[2]), d3, .04)
                if d is None or not pin_r-.0002 <= d <= pin_r+.0022:
                    bad.no(f"{frame} Collar", what, "nothing round the pin" if d is None else "wall "+mm(d)+" from its axis", (s*.573, pin_y, 0))
                    break


def local_obstacle(mesh, centre, yaw, lo, hi):
    """Keep whole triangles intersecting the local box or a +X winding ray.
    Cull by height before rotating the real engine into each grip's axes."""
    c, s = cos(radians(yaw)), sin(radians(yaw))
    x, y, z = centre
    faces = []
    for f, (a, b) in zip(mesh.faces, mesh.box):
        if a[1] > hi[1]+y or b[1] < lo[1]+y:
            continue
        local = tuple(((i-x)*c+(k-z)*s, j-y, (k-z)*c-(i-x)*s) for i, j, k in f)
        if max(q[0] for q in local) >= lo[0] and min(q[2] for q in local) <= hi[2] and max(q[2] for q in local) >= lo[2]:
            faces.append(local)
    return Mesh(faces)


def fingers(bad, rim, body):
    collar = rim.get("Collar")
    # Winding uses +X rays. Keep the entire ray beyond the swept box.
    for b in FINGERS:
        cx, cz = .545*cos(radians(b)), -.545*sin(radians(b))
        for which, pin in (("Upper", UPPER_PIN), ("Lower", LOWER_PIN)):
            if which not in rim:
                continue
            mesh = rim[which]
            c = (cx, pin[1], cz)
            far = max(hypot(q[0], q[1]) for q in mesh.verts())+.004
            wide = max(abs(q[2]) for q in mesh.verts())+.001
            fits = lambda q: hypot(q[0], q[1]) <= far and abs(q[2]) <= wide
            turn = M["frame_rim"][which]["open"]
            n = int(abs(turn)/1.8)+2
            poses = [("%.0f degrees open" % abs(t), about_z(t), about_z(-t)) for t in span(0, turn, n)]
            for what, other in (("its Collar", collar), ("the real chamber", body)):
                if other is None:
                    continue
                static = local_obstacle(other, c, -b, (-far, -far, -wide), (None, far, wide))
                if not static.faces:
                    continue
                got = clash(mesh, static, poses, .003, only=fits)
                if got:
                    bad.no(which, f"at {b} fouls {what}", got[0], add(ry(got[1], b), c))
            opened = [add(ry(rz(q, turn), b), c) for q in mesh.verts()]
            q = min(opened, key=lambda q: hypot(q[0], q[2]))
            if hypot(q[0], q[2]) < .501:
                bad.no(which, f"open at {b} does not clear the armour ring (radius .500)", mm(hypot(q[0], q[2])-.5), q)


def hooks(bad, ring, rings):
    collar = ring.get("Collar")
    if "Hook" not in ring:
        return
    mesh, tooth_ = ring["Hook"], ring.get("Tooth")
    back = M["frame_ring"]["Tooth"]["back"]
    rise = M["frame_ring"]["Hook"]["drop"]
    drawn = tooth_.moved(lambda q: (q[0]+back, q[1], q[2])) if tooth_ else None
    both = mesh.with_(drawn) if drawn else mesh
    for b in HOOKS:
        c = (HOOK_R*sin(radians(b)), HOOK_Y, AXIS_Z+HOOK_R*cos(radians(b)))
        home = lambda q: add(ry(q, b-90), c)
        others = [(what, local_obstacle(m, c, 90-b, (-.16, -.21, -.16), (None, .36, .16))) for what, m in (("its Collar", collar), ("the real rings", rings)) if m is not None]

        def pose(label, swing, drop):
            return (label, lambda q: add(ry(q, swing), (0, -drop, 0)), lambda q: ry(add(q, (0, drop, 0)), -swing))

        fold = -90*FOLD[str(b)]
        poses = [pose("%.0f degrees from shut, down" % abs(fold*k), fold*k, rise) for k in span(1, 0, 37)]
        poses += [pose("%.0f mm below home" % (1000*d), 0, d) for d in span(rise, 0, int(rise/.004)+2)]
        for what, static in others:
            if not static.faces:
                continue
            got = clash(both, static, poses, .004)
            if got:
                bad.no("Hook", f"at {b} fouls {what}", got[0], home(got[1]))
        if tooth_:
            slide = [("%.0f mm drawn" % (-1000*d), (lambda d: lambda q: (q[0]+d, q[1], q[2]))(d), (lambda d: lambda q: (q[0]-d, q[1], q[2]))(d)) for d in span(back, 0, 9)]
            for what, static in others+[("the Hook", mesh)]:
                if not static.faces:
                    continue
                got = clash(tooth_, static, slide, .002)
                if got:
                    bad.no("Tooth", f"at {b} fouls {what}", got[0], home(got[1]))


def proven(bad, models):
    """The moving parts stay inside the shapes fit.py tried against the real parts."""
    f = SPEC["fit"]
    jobs = []
    rim, ring = models.get("frame_rim", {}), models.get("frame_ring", {})
    for which, pin in (("Upper", f["body"]["upper"]["pin"]), ("Lower", f["body"]["lower"]["pin"])):
        boxes = [[(x0-pin[0], x1-pin[0]), (a0-pin[1], a1-pin[1]), (t0, t1)] for (x0, x1), (t0, t1), (a0, a1) in f["body"][which.lower()]["boxes"]]
        jobs.append((which, rim.get(which), boxes, 0))
    h = f["pair"]["hook"]
    for which, rows in (("Hook", h["boxes"]), ("Tooth", [h["tooth"]])):
        boxes = [[(x0-h["shaft_r"], x1-h["shaft_r"]), (w0-.06, w1-.06), (t0, t1)] for (x0, x1), (t0, t1), (w0, w1) in rows]
        # fit.py's three boxes stand for the round shaft and leave slivers of it out: the shaft itself is allowed.
        jobs.append((which, ring.get(which), boxes, SHAFT if which == "Hook" else 0))
    jobs.append(("Pad", models.get("guide_pad", {}).get("Pad"), f["landing"]["pad"], 0))
    for name, mesh, boxes, shaft in jobs:
        if mesh is None:
            continue
        for q in points(mesh.faces, .0025):
            if any(all(box[k][0]-TOL <= q[k] <= box[k][1]+TOL for k in range(3)) for box in boxes):
                continue
            if shaft and hypot(q[0], q[2]) <= shaft+TOL and -.036-TOL <= q[1] <= .35+TOL:
                continue
            out = min(max(max(box[k][0]-q[k], q[k]-box[k][1], 0) for k in range(3)) for box in boxes)
            bad.no(name, "outside the shape fit.py proved (spec.json fit)", "by "+mm(out), q)
            break


def weight(mesh, density=7850):
    m, c = 0.0, [0.0, 0.0, 0.0]
    for a, b, e in mesh.faces:
        v = density*dot(a, cross(b, e))/6
        m += v
        c = [x+v*(i+j+k)/4 for x, i, j, k in zip(c, a, b, e)]
    return m, c


def balance(bad, label, load, load_at, meshes):
    m, c = load, [load*v for v in load_at]
    for mesh in meshes:
        dm, dc = weight(mesh)
        m += dm
        c = [x+y for x, y in zip(c, dc)]
    at = [x/m for x in c]
    off = hypot(at[1], at[2])
    print("balance %s: %.0f kg of which frame %.0f kg, %.0f mm from the turning axis (up %+.0f, z %+.0f)" % (label, m, m-load, 1000*off, 1000*at[1], 1000*at[2]))
    if off > .045:
        bad.no(label, "balance point over 45 mm from the turning axis", mm(off), (0, at[1], at[2]))


def check(folder, static=False):
    bad = Faults()
    models = load(folder, bad)
    hanger, rim, ring = (models.get(k, {}) for k in ("frame_hanger", "frame_rim", "frame_ring"))
    print("triangles", " ".join(f"{file[6:] if file.startswith('frame_') else ''}{'.' if file.startswith('frame_') else ''}{n} {len(m)}"
                                 for file, got in models.items() for n, m in got.items()))
    if "Bridge" in hanger:
        bridge(bad, hanger["Bridge"])
    if "Yoke" in hanger:
        yoke(bad, hanger["Yoke"])
    if "Index" in hanger:
        index(bad, hanger["Index"])
    stripes, sleeve = {}, {}
    if "Collar" in rim:
        stripes = rim_collar(bad, rim["Collar"])
    if "Upper" in rim:
        upper(bad, rim["Upper"], stripes)
    if "Lower" in rim:
        lower(bad, rim["Lower"], stripes)
    if "Collar" in ring:
        sleeve = ring_collar(bad, ring["Collar"])
    if "Hook" in ring:
        hook(bad, ring["Hook"], sleeve)
    if "Tooth" in ring:
        tooth(bad, ring["Tooth"])
    if "Pad" in models.get("guide_pad", {}):
        pad(bad, models["guide_pad"]["Pad"])
    real = None
    for name, bearing in (("Mark_1", GAME["marks"]["engine_1"]), ("Mark_2", GAME["marks"]["engine_2"])):
        if name in models.get("flare_marks", {}):
            real = real or flare()
            marks(bad, name, models["flare_marks"][name], real, bearing)
    proven(bad, models)
    if not static:
        moving(bad, hanger, rim, ring)

    m, c = F.balance("body")
    meshes = [rim["Collar"]] if "Collar" in rim else []
    meshes += [finger_at(rim[which], b, pin) for b in FINGERS for which, pin in (("Upper", UPPER_PIN), ("Lower", LOWER_PIN)) if which in rim]
    balance(bad, "chamber side", m, (c[0], c[2]+1.36, -c[1]), meshes)
    m, c = F.balance("pair")
    c = B.W.level(c)
    meshes = [ring["Collar"]] if "Collar" in ring else []
    meshes += [hook_at(ring["Hook"], b) for b in HOOKS if "Hook" in ring]
    meshes += [hook_at(ring["Tooth"], b) for b in HOOKS if "Tooth" in ring]
    balance(bad, "ring side", m, (c[1], c[2]-.215, c[0]+AXIS_Z), meshes)
    return bad


def moving(bad, hanger, rim, ring):
    # Among the real parts: the chamber in the body frame, the ring pair in the pair frame.
    body = Mesh([tuple((p[0], p[2]+1.36, -p[1]) for p in t) for _, t in F.solid("body")])
    rings = Mesh([tuple((p[1], p[2]-.215, p[0]+AXIS_Z) for p in t) for _, t in F.solid("pair")])
    if "Collar" in rim:
        parts = [("frame_rim Collar", rim["Collar"])]
        parts += [(which, finger_at(rim[which], b, pin)) for b in FINGERS for which, pin in (("Upper", UPPER_PIN), ("Lower", LOWER_PIN)) if which in rim]
        turning(bad, "frame_rim", parts, hanger, GAME["turn_about_x"]["body"])
    if "Collar" in ring:
        parts = [("frame_ring Collar", ring["Collar"])]
        parts += [("Hook", hook_at(ring["Hook"], b)) for b in HOOKS if "Hook" in ring]
        parts += [("Tooth", hook_at(ring["Tooth"], b)) for b in HOOKS if "Tooth" in ring]
        turning(bad, "frame_ring", parts, hanger, GAME["turn_about_x"]["pair"])
    fingers(bad, rim, body)
    hooks(bad, ring, rings)


if __name__ == "__main__":
    named = [a for a in sys.argv[1:] if a != "--static"]
    folder = Path(named[0]) if named else HERE/"output"
    faults = check(folder, "--static" in sys.argv)
    for line in faults.lines():
        print("NO ", line)
    print("FAIL, %d faults" % len(faults) if faults else "PASS")
    sys.exit(bool(faults))
