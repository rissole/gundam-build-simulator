"""Every plain screw, washer and dowel of the power core against the holes in its
models: the shank has room, both pieces have a hole centred on it, and its head sits
on its seat, within 0.5 mm. Whole check, 15 s:

    python3 game/workshop/tools/core_hole_check.py

tests/test_core_parts.py runs centred() alone.
"""
import glb_io
import math
import struct
import sys
from collections import defaultdict

import author_core_parts as author
from core_shell_hardware import WASHER

# Misses that are the model's or the shape's, not the seat's: (screw, piece under its head).
KNOWN = {
    ("PC-F8X16", "PC-228"): "model: the keeper's countersinks are cut in its outer face, against the skin; the screws go in from the inner one",
    ("W-12", "PC-252"): "model: the contact foot has no flat round its two holes; its curved base leaves the washer 3 mm open on one side",
    ("H-12030", "PC-252"): "as its washer",
    ("PC-F8X16", "PC-513"): "design: each window frame has half the countersink; the screw holds two",
    ("PC-H8X20", "PC-520"): "shape: the ear's edge is broken inside the head's rim",
    ("PC-F8X16", "PC-421"): "shape: flush in a round hoop, 1 mm below its crown",
    ("PC-F8X16", "PC-309"): "shape: the winding's end is a block of its last turn; not measured",
}


# ---- self-check against the meshes --------------------------------------------------------
# part: shank radius, head (washer, countersink) radius, length (flush: overall), kind
SIZES = {'PC-F8X16': (.004, .0082, .016, 'flush'), 'PC-F12X25': (.006, .0122, .025, 'flush'),
         'PC-H8X20': (.004, .0065, .020, 'cap'), 'H-12030': (.006, .009, .030, 'cap'),
         'H-12040': (.006, .009, .040, 'cap'), 'H-12050': (.006, .009, .050, 'cap'),
         'W-12': (.006, .012, None, 'washer'), 'PC-H16X30': (.008, .012, .030, 'cap'),
         'PC-D12X25': (.006, None, .025, 'pin')}
TOLERANCE = .0005                      # centring and seats
FACETS = .0001                         # a round wall modelled as flats may come this far inside its circle


def _sub(a, b): return tuple(x - y for x, y in zip(a, b))
def _dot(a, b): return sum(x * y for x, y in zip(a, b))
def _cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _meshes(pieces):
    """{instance id: triangles in design metres} for the pieces the hardware joins."""
    wanted = {p[k] for p in pieces.values() if p["model"] == "hardware" for k in ("of", "into")}
    formats, glbs, out = {5121: "B", 5123: "H", 5125: "I", 5126: "f"}, {}, {}
    for uid in wanted:
        piece = pieces[uid]; stem = author.FILES[piece["model"]]
        if stem not in glbs: glbs[stem] = glb_io.read(author.MODELS / (stem + ".glb"))
        data, binary = glbs[stem]

        def values(index):
            a = data["accessors"][index]; view = data["bufferViews"][a["bufferView"]]
            row = struct.Struct("<%d%s" % ({"SCALAR": 1, "VEC3": 3}[a["type"]], formats[a["componentType"]]))
            start = view.get("byteOffset", 0) + a.get("byteOffset", 0); stride = view.get("byteStride", row.size)
            return [row.unpack_from(binary, start + i * stride) for i in range(a["count"])]

        node = next(n for n in data["nodes"] if n["name"] == piece["node"]); triangles = []
        for primitive in data["meshes"][node["mesh"]]["primitives"] if "mesh" in node else ():
            points = []
            for p in values(primitive["attributes"]["POSITION"]):
                q = author.act(piece["A"], p); points.append((q[0] + piece["at"][0], -q[2] - piece["at"][2], q[1] + piece["at"][1]))
            order = [i[0] for i in values(primitive["indices"])]
            triangles += [tuple(points[i] for i in order[j:j + 3]) for j in range(0, len(order), 3)]
        out[uid] = triangles
    return out


class _Hole:
    """The triangles of one piece near one screw, in its frame: u, v across the axis, t along it from `at`."""

    def __init__(self, triangles, at, axis, low, high):
        length = math.sqrt(_dot(axis, axis))
        a = tuple(c / length for c in axis)
        u = _cross(a, (0, 0, 1) if abs(a[2]) < .9 else (1, 0, 0))
        u = tuple(c / math.sqrt(_dot(u, u)) for c in u)
        v = _cross(a, u)
        ends = [[at[i] + t * a[i] for i in range(3)] for t in (low, high)]
        box = [(min(e[i] for e in ends) - .02, max(e[i] for e in ends) + .02) for i in range(3)]
        self.triangles = []
        for tri in triangles:
            if all(max(p[i] for p in tri) >= box[i][0] and min(p[i] for p in tri) <= box[i][1] for i in range(3)):
                rel = [_sub(p, at) for p in tri]
                self.triangles.append([(_dot(p, u), _dot(p, v), _dot(p, a)) for p in rel])

    def nearest(self, low, high):
        """Least distance from the axis of any surface between t = low and t = high."""
        best = 1.0
        for tri in self.triangles:
            polygon = tri
            for limit, sign in ((low, 1), (high, -1)):
                cut = []
                for p, q in zip(polygon, polygon[1:] + polygon[:1]):
                    dp, dq = sign * (p[2] - limit), sign * (q[2] - limit)
                    if dp >= 0:
                        cut.append(p)
                    if dp * dq < 0:
                        cut.append(tuple(i + (j - i) * dp / (dp - dq) for i, j in zip(p, q)))
                polygon = cut
                if not polygon:
                    break
            if not polygon:
                continue
            signs, near = set(), 1.0
            for p, q in zip(polygon, polygon[1:] + polygon[:1]):
                du, dv = q[0] - p[0], q[1] - p[1]
                long = du * du + dv * dv
                s = max(0, min(1, -(p[0] * du + p[1] * dv) / long)) if long else 0
                near = min(near, math.hypot(p[0] + s * du, p[1] + s * dv))
                side = p[0] * q[1] - p[1] * q[0]
                if abs(side) > 1e-12:
                    signs.add(side > 0)
            area = sum(p[0] * q[1] - p[1] * q[0] for p, q in zip(polygon, polygon[1:] + polygon[:1]))
            best = min(best, 0 if len(signs) == 1 and abs(area) > 1e-10 else near)
        return best

    def ring(self, radius, low, high):
        """(how far off the axis, fitted radius) of the hole wall round a screw of this radius, or None."""
        points = {(round(u, 6), round(v, 6)) for tri in self.triangles for u, v, t in tri
                  if low - .0005 <= t <= high + .0005 and radius - .0006 <= math.hypot(u, v) <= radius + .0022}
        if len(points) < 8:
            return None
        angles = sorted(math.atan2(v, u) for u, v in points)
        if max(b - a for a, b in zip(angles, angles[1:] + [angles[0] + 2 * math.pi])) > math.pi / 3:
            return None
        rows = [(2 * u, 2 * v, 1, u * u + v * v) for u, v in points]        # least squares circle
        m = [[sum(r[i] * r[j] for r in rows) for j in range(4)] for i in range(3)]
        for i in range(3):
            for k in range(3):
                if k != i:
                    f = m[k][i] / m[i][i]
                    m[k] = [a - f * b for a, b in zip(m[k], m[i])]
        cu, cv, c = (m[i][3] / m[i][i] for i in range(3))
        return math.hypot(cu, cv), math.sqrt(c + cu * cu + cv * cv)

    def face(self, rho, phi):
        """(height, tilt in degrees) of the first surface met coming down the axis at this offset, or None."""
        x, y = rho * math.cos(phi), rho * math.sin(phi)
        best = None
        for (ax, ay, at), (bx, by, bt), (cx, cy, ct) in self.triangles:
            det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
            if abs(det) < 1e-12:
                continue
            s = ((x - ax) * (cy - ay) - (cx - ax) * (y - ay)) / det
            r = ((bx - ax) * (y - ay) - (x - ax) * (by - ay)) / det
            if s < -1e-6 or r < -1e-6 or s + r > 1 + 1e-6:
                continue
            t = at + s * (bt - at) + r * (ct - at)
            if t <= .003 and (best is None or t > best[0]):
                n = _cross((bx - ax, by - ay, bt - at), (cx - ax, cy - ay, ct - at))
                best = t, math.degrees(math.acos(min(1, abs(n[2]) / math.sqrt(_dot(n, n)))))
        return best


def _check_record(h, screw_under, meshes):
    """Its failures as (size in mm, text), its worst centring and seat errors in mm."""
    radius, head, length, kind = SIZES[h['part']]
    if kind == 'washer':
        length = SIZES[screw_under['part']][2] - WASHER
    low, high = (-length / 2, length / 2) if kind == 'pin' else (-length, 0)
    holes = {name: _Hole(meshes[h[name]], h['at'], h['axis'], low, high) for name in ('of', 'into')}
    misses, centring, seat = [], 0.0, 0.0
    for name, hole in holes.items():                                       # (1) the shank's room
        deep = radius - hole.nearest(low + FACETS, high - FACETS)
        if deep > FACETS:
            misses.append((deep * 1000, '%s is in the shank by %.2f mm' % (h[name], deep * 1000)))
    rings = {name: hole.ring(radius, low, high) for name, hole in holes.items()}
    for name, found in rings.items():                                      # (2) a hole in both, centred
        if not found:
            misses.append((99, 'no hole wall round the axis in %s' % h[name]))
            continue
        centring = max(centring, found[0] * 1000)
        if found[0] > TOLERANCE:
            misses.append((found[0] * 1000, 'hole in %s is %.2f mm off the axis' % (h[name], found[0] * 1000)))
    if kind == 'pin':
        return misses, centring, seat
    around = [i * math.pi / 18 for i in range(36)]                         # (3) the seat
    if kind == 'flush':
        hole_radius = radius + .0005
        mid = (hole_radius + head) / 2
        samples = [('face round the countersink', head + .0004, 0), ('countersink', mid, mid - head)]
    else:
        level = -WASHER if screw_under and kind == 'cap' else 0
        samples = [('seat', head - .0003, level), ('seat', head - .0009, level)]
    for what, rho, level in samples:
        found = [holes['of'].face(rho, phi) for phi in around]
        if None in found:
            misses.append((99, 'no %s in %s at %d of 36 points' % (what, h['of'], found.count(None))))
            continue
        worst = max((t - level for t, _ in found), key=abs) * 1000
        tilt = max(t for _, t in found)
        seat = max(seat, abs(worst))
        if abs(worst) > TOLERANCE * 1000:
            misses.append((abs(worst), '%s of %s is %+.2f mm from `at` (tilt %.1f deg)'
                           % (what, h['of'], worst, tilt)))
    return misses, centring, seat


def records(once=False):
    """The pieces and their screws; `once` leaves out the later copies of a sub-assembly, whose seats the generator proves."""
    pieces, _ = author.load_models(); author.place_hardware(pieces); groups = author.group_pieces(pieces)
    if once:
        first = {id(p) for copies in groups.values() for p in copies[0]["pieces"]}
        pieces = {uid: p for uid, p in pieces.items() if p["model"] != "hardware" or id(p) in first}
    design = lambda v: [v[0], -v[2], v[1]]  # noqa: E731
    return pieces, [dict(p, at=design(p["at"]), axis=design(p["axis"])) for p in pieces.values() if p["model"] == "hardware"]


def centred():
    """Of one copy a sub-assembly: pieces whose hole is missing or lies more than 0.5 mm off its screw."""
    pieces, screws = records(once=True); meshes = _meshes(pieces); out = []
    for h in screws:
        radius, _, length, kind = SIZES[h["part"]]
        if (h["part"], author.number(h["of"])) in KNOWN and author.number(h["of"]) in ("PC-513", "PC-309"): continue
        low, high = (-length / 2, length / 2) if kind == "pin" else (-(length or .03), 0)
        for uid in (h["of"], h["into"]):
            ring = _Hole(meshes[uid], h["at"], h["axis"], low, high).ring(radius, low, high)
            if ring is None or ring[0] > TOLERANCE: out.append(f'{h["uid"]} in {uid}')
    return out


def main():
    pieces, screws = records(); meshes = _meshes(pieces); groups = defaultdict(list); failed = 0

    def stacked(w):
        """The washer under a screw, or the screw on a washer."""
        side = -1 if w["part"] != "W-12" else 1
        return next((h for h in screws if (h["part"] == "W-12") != (w["part"] == "W-12") and math.dist(
            h["at"], [c + side * WASHER * n for c, n in zip(w["at"], w["axis"])]) < 1e-4), None)
    for h in screws: groups[h["part"], author.number(h["of"]), author.number(h["into"])].append(h)
    for key, members in groups.items():
        results = [_check_record(h, stacked(h), meshes) for h in members]
        bad = [r for r in results if r[0]]; known = KNOWN.get(key[:2]); failed += 0 if known else len(bad)
        print("%s %-10s %s into %s x%d: centring %.2f, seat %.2f mm%s" % ("ok   " if not bad else "known" if known else "NO   ", *key, len(members),
              max(r[1] for r in results), max(r[2] for r in results), "" if not bad else "; " + (known or max(bad[0][0])[1])))
    print("%d screws, washers and dowels, %d miss" % (len(screws), failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
