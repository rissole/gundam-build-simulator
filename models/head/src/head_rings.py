"""Bent guard hoops and bowl rings. All profile dimensions are in mm."""
import sys
sys.path.insert(0, 'models/head/src')
from head import *

r = Run('head_rings')


def bar(o, number, base, height, width, foot, top, bays):
    guard = number < 200
    last = len(foot) - 1
    bm = bmesh.new()

    def vertex(p):
        return bm.verts.new(r.local(o, tuple(v / 1000 for v in p)))

    def face(*points):
        # Explicit diagonals also keep the exact hole cutter off twisted quads.
        for i in range(1, len(points)-1):
            bm.faces.new((points[0], points[i], points[i+1]))

    def strip(a, b):
        for i in range(len(a)-1):
            face(a[i], b[i], b[i+1], a[i+1])

    def normal(t):
        return Vector((-t.y, t.x, 0))

    def plan(points, z):
        path = [Vector((x, y, z)) for x, y in points]
        along = [(b-a).normalized() for a, b in zip(path, path[1:])]
        if guard:
            path[0] += 20 * along[0]
            path[-1] -= 15 * along[-1]
        offsets = [normal(along[0])]
        for u, v in zip(along, along[1:]):
            offsets.append(normal(u+v) / (1 + u.dot(v)))
        return path, along, offsets + [normal(along[-1])]

    low, u, nl = plan(foot, base)
    high, v, nh = plan(top, base+height)

    def point(i, z, depth, shift=0, side=0):
        a = low[i] + nl[i]*depth + u[side]*shift
        b = high[i] + nh[i]*depth + v[side]*shift
        return a.lerp(b, z/height)

    # On the steep upper bowl measure the break along the leaning face.
    # Share the projected height of the two incident facets at a mitre.
    def rise(i, distance):
        if number != 212:
            return distance
        slopes = [(high[i]-low[i]).dot(normal(u[k])) / height
                  for k in (i-1, i) if 0 <= k < last]
        slope = sum(slopes) / len(slopes)
        return distance / (1 + slope*slope)**.5

    # Each section runs from the outside round the foot to the inside,
    # and back across the top. The two broad faces are filled separately.
    def section(i, side):
        def edge(z, d):
            if i in (0, last):
                sign = 1 if i == 0 else -1
                if guard:
                    s = 12 if d in (3, width-3) else 12 + 2*2**.5 - 3
                else:
                    s = 1
                return vertex(point(i, z, d, sign*s, side))
            if number == 111 and i == 3 and d == 0:
                return vertex(point(i, z, d, -4 if side == 2 else 4, side))
            return vertex(point(i, z, d))

        return [[edge(z, 0), edge(end, 3), edge(end, width-3), edge(z, width)]
                for z, end in ((rise(i, 3), 0), (height-rise(i, 3), height))]

    def close_end(i, section):
        bottom, upper = section
        side = 0 if i == 0 else last-1
        if not guard:
            # A one mm inset follows the entire octagon at the centre seam.
            rim = bottom + upper[::-1]
            lip = rise(i, 3.414)
            cap = [vertex(point(i, z, d)) for z, d in (
                (lip, 1), (1, 3.414), (1, width-3.414), (lip, width-1),
                (height-lip, width-1), (height-1, width-3.414),
                (height-1, 3.414), (height-lip, 1))]
            strip(rim + rim[:1], cap + cap[:1])
            face(*cap)
            return [], []

        sign = 1 if i == 0 else -1
        mid = []
        for z, direction in ((12, 1), (height-12, -1)):
            inset = z + direction*(2*2**.5-2)
            mid.append([vertex(point(i, inset, 0, sign*2, side)),
                        vertex(point(i, z, 2, 0, side)),
                        vertex(point(i, z, width-2, 0, side)),
                        vertex(point(i, inset, width, sign*2, side))])
        strip(bottom, mid[0])
        strip(*mid)
        strip(mid[1], upper)
        return [row[0] for row in mid], [row[-1] for row in mid]

    def recesses(side, left, right, spans):
        # Stations use the outer foot datum even where the top mitre moves.
        t = u[side]
        start = Vector((*foot[side], base))
        def station(s, z, depth):
            p = point(side, z, depth)
            return vertex(p + t*(s - (p-start).dot(t)))

        lower, upper = [left[0]], [left[-1]]
        prev = left
        for a, b in spans:
            mouth = [[station(s, z, width) for z in (10, height-10)] for s in (a,b)]
            floor = [[station(s, z, width-4) for z in (13, height-13)] for s in (a+3,b-3)]
            face(mouth[0][0], *prev, mouth[0][1])
            for edge, bed in zip(mouth, floor):
                strip(edge, bed)
            for j in (0, 1):
                face(mouth[0][j], mouth[1][j], floor[1][j], floor[0][j])
            strip(*floor)
            lower.extend(row[0] for row in mouth)
            upper.extend(row[1] for row in mouth)
            prev = mouth[1]
        face(prev[0], *right, prev[1])
        # Fan from the far corner, keeping the collinear mouth vertices.
        face(right[0], *lower)
        face(right[-1], *upper)

    a = section(0, 0)
    extras = close_end(0, a)
    for side in range(last):
        b = section(side+1, side)
        ends = close_end(last, b) if side+1 == last else ([], [])
        for bottom, upper in zip(a, b):
            strip(bottom, upper)
        for index, j in enumerate((0, 3)):
            left = [a[0][j], *extras[index], a[1][j]]
            right = [b[0][j], *ends[index], b[1][j]]
            if j and bays.get(side):
                recesses(side, left, right, bays[side])
            elif guard and side == 3 and j:
                face(left[-1], left[0], *right)
            else:
                face(left[0], *right, *left[:0:-1])
        a = b
        extras = ([], [])
        if number == 111 and side == 2:
            c = section(3, 3)
            for row, new in zip(a, c):
                face(row[0], new[0], row[1])
                bm.verts.remove(new[1])
                bm.verts.remove(new[2])
                bm.verts.remove(new[3])
                new[1:] = row[1:]
            face(a[0][0], a[1][0], c[1][0], c[0][0])
            a = c

    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges), [
        tuple(tuple(v.co) for v in e.verts) for e in bm.edges if not e.is_contiguous][:3]
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    r.holes(o)


def middle(o):
    bar(o, 112, 16515, 60, 14,
        [(0,-1034.9),(543.4,-1034.9),(984.5,-527.6),(984.5,366.9),(823.4,400.6)],
        [(0,-1023),(532.3,-1023),(968.3,-521.5),(968.3,363.9),(823.2,397.5)],
        {0: [(50,213),(275,425)], 1: [(35,304),(366,470)], 2: [(35,194),(256,644)]})


def upper(o):
    bar(o, 111, 16660, 215, 14,
        [(0,-1081.5),(581.1,-1081.5),(1029.3,-566.1),(1029.3,443.5),(849.5,477.3)],
        [(0,-1054),(560.6,-1054),(998.8,-550.1),(998.8,437.3),(849.2,470.9)],
        {0: [(60,230),(292,425)], 1: [(35,310),(372,480)],
         2: [(35,293),(362,527),(592,760)]})


def lower(o):
    bar(o, 113, 16115, 60, 14,
        [(0,-1064),(592.4,-1064),(1050.2,-537.5),(1050.2,322.1),(808.9,356.1)],
        [(0,-1045.5),(583.1,-1045.5),(1029.7,-532),(1029.7,318.4),(808.8,352.4)],
        {0: [(50,235),(297,425)], 1: [(35,317),(528,663)], 2: [(35,185),(247,617)]})


def lower_ring(o):
    bar(o, 211, 17010, 60, 16,
        [(0,-882.2),(385.5,-882.2),(783.5,-524),(783.5,453.8),(459.1,713.3),(0,713.3)],
        [(0,-857.7),(391,-857.7),(770.1,-516.5),(770.1,440.9),(455.1,692.8),(0,692.8)],
        {0: [(129,264)], 2: [(35,163),(225,751)], 3: [(131,279)], 4: [(193,336)]})


def upper_ring(o):
    b = design.bowl
    def profile(z):
        return [(1000*x, 1000*y) for x,y in b.up(z, .026)]
    bottom, top = b.HIGH
    bar(o, 212, 1000*bottom, 1000*(top-bottom), 30, profile(bottom), profile(top), {})


for number, build in ((111, upper), (112, middle), (113, lower), (211, lower_ring)):
    r.plain(number, 'its outer face carries the armour', '+X -X +Y -Y +Z -Z')
    r.shape(number, build)
r.as_drawn(212, 'a bent bar with broken edges')
r.shape(212, upper_ring)
r.finish()
