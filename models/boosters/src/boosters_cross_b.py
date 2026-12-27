"""Lower cross beam fittings. Dimensions in robot millimetres."""
import sys
sys.path.insert(0, 'models/boosters/src')
from boosters import *
from math import atan2, acos, cos, sin, pi, radians, tan, sqrt

r = Run('boosters_cross_b')
r.relieve(324, 323, 330)


def section(axis, w, line):
    result = []
    for u, v in line:
        p = [u, v]
        p.insert('xyz'.index(axis), w)
        result.append(p)
    return result


def skin(o, rows, closed=False):
    """Loft parallel loops. Turned sections close back onto the first loop."""
    n = len(rows[0])
    vertices = [r.local(o, tuple(v/1000 for v in p)) for row in rows for p in row]
    faces = []
    for j in range(len(rows) if closed else len(rows)-1):
        a, b = n*j, n*((j+1) % len(rows))
        for i in range(n):
            k = (i+1) % n
            faces.append((a+i, a+k, b+k, b+i))
    if not closed:
        faces.extend([list(range(n)), list(range(len(vertices)-n, len(vertices)))])
    m = bpy.data.meshes.new('die')
    m.from_pydata(vertices, [], faces)
    bm = bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(m)
    bm.free()
    return m


def loft(o, axis, rows):
    return skin(o, [section(axis, w, line) for w, line in rows])


def prism(o, axis, a, b, line):
    return loft(o, axis, [(a, line), (b, line)])


def circle(x, y, radius, count):
    return [(x+radius*cos(i*2*pi/count), y+radius*sin(i*2*pi/count))
            for i in range(count)]


def turn(o, axis, x, y, profile, count):
    return skin(o, [section(axis, w, circle(x, y, q, count))
                    for w, q in profile], True)


def drill(o, axis, a, b, x, y, radius):
    return prism(o, axis, a, b, circle(x, y, radius, 24))


def rect(x, X, y, Y):
    return [(x, y), (X, y), (X, Y), (x, Y)]


def clip(x, X, y, Y, c):
    return [(x+c, y), (X-c, y), (X, y+c), (X, Y-c),
            (X-c, Y), (x+c, Y), (x, Y-c), (x, y+c)]


def rounded(line, radii, steps=2):
    out = []
    for i, p in enumerate(line):
        rad = radii[i] if isinstance(radii, tuple) else radii
        if not rad:
            out.append(p)
            continue
        c = Vector(p)
        a = (Vector(line[i-1])-c).normalized()
        b = (Vector(line[(i+1) % len(line)])-c).normalized()
        h = acos(max(-1, min(1, a.dot(b))))/2
        centre = c + (a+b).normalized()*rad/sin(h)
        start = c + a*rad/tan(h) - centre
        angle = atan2(start.y, start.x)
        sweep = (pi-2*h)*(1 if b.cross(a) > 0 else -1)
        for j in range(steps+1):
            t = angle+sweep*j/steps
            out.append((centre.x+rad*cos(t), centre.y+rad*sin(t)))
    return out


def offset(line, distance):
    """Parallel offset, positive outwards for counterclockwise outlines."""
    out = []
    for i, p in enumerate(line):
        c = Vector(p)
        a = (c-Vector(line[i-1])).normalized()
        b = (Vector(line[(i+1) % len(line)])-c).normalized()
        out.append(c + Vector((a.y+b.y, -a.x-b.x))*distance/(1+a.dot(b)))
    return out


def pocket(o, axis, face, depth, line, draft):
    sign = 1 if depth > 0 else -1
    return loft(o, axis, [(face-sign*2, offset(line, draft*2/abs(depth))),
                          (face+depth, offset(line, -draft))])


def eye(o):
    # A continuous bearing bore, two broad collars and coved shoulders.
    lower = [(12700, 87), (12700, 102), (12703, 105), (12722, 105),
             (12725, 113), (12745.5, 113),
             (12748, 110.5), (12750.4, 107.3), (12756, 105)]
    upper = [(25706-z, q) for z, q in reversed(lower[3:])]
    r.swap(o, turn(o, 'z', 2450, -1620, lower+upper+[
        (12997, 105), (13000, 102), (13000, 87)], 28))

    # End the box inside the shell of the boss, clear of the through bore.
    tongue = [(2100, -1688), (2380, -1688), (2356, -1654),
              (2356, -1588), (2399, -1530), (2100, -1530)]
    tongue = rounded(tongue, (8, 0, 0, 0, 0, 8))
    r.join(o, loft(o, 'z', [(12715, offset(tongue, -3)), (12718, tongue),
                             (12972, tongue), (12975, offset(tongue, -3))]))
    block = clip(2145, 2300, -1688, -1530, 11)
    r.join(o, loft(o, 'z', [(12969, block), (12997, block),
                             (13000, offset(block, -3))]))
    # Sweep each cheek out to the tangent on the bearing housing.
    for flank in ([(2350, -1686), (2356, -1688), (2366, -1690),
                   (2377, -1696), (2392, -1690), (2380, -1674)],
                  [(2366, -1532), (2372, -1530), (2384, -1528),
                   (2403, -1526), (2410, -1537), (2393, -1544)]):
        r.join(o, prism(o, 'z', 12730, 12969, flank))

    # Full length ribs with a flat crest, broken edges and a spreading foot.
    half = [(15, 102), (15, 104.2), (9.4, 106.4), (7, 109), (4.6, 111)]
    for angle in (-75, -32, 32, 75):
        a = radians(angle)
        rib = [(2450+q*cos(a)-w*sin(a), -1620+q*sin(a)+w*cos(a))
               for s in (1, -1) for t, q in (half if s == 1 else reversed(half))
               for w in [s*t]]
        r.join(o, prism(o, 'z', 12740, 12965, rib))

    throat = rounded(rect(-1660, -1560, 12740, 12955), 6, 2)
    r.cut(o, loft(o, 'x', [(2096, offset(throat, 9)), (2105, throat),
                            (2300, throat)]))
    # The two steps curl around the opposed dowel lands.
    field = rounded([(2114, 12814), (2170, 12814), (2202, 12782),
                     (2202, 12733), (2326, 12733), (2326, 12866),
                     (2274, 12866), (2242, 12898), (2242, 12957), (2114, 12957)],
                    (0, 17, 17, 10, 0, 10, 17, 17, 0, 10))
    r.cut(o, pocket(o, 'y', -1688, 5, field, 2),
          pocket(o, 'y', -1530, -5, field, 2),
          pocket(o, 'z', 12715, 5, clip(2150, 2250, -1650, -1568, 10), 2))
    r.cut(o, drill(o, 'x', 2543, 2560, -1620, 12850, 11),
          drill(o, 'x', 2531, 2560, -1620, 12850, 4))
    for y in (-1660, -1580):
        r.cut(o, drill(o, 'z', 12961, 13004, 2220, y, 6))
    for x, z in ((2170, 12780), (2270, 12900)):
        r.cut(o, drill(o, 'y', -1701, -1509, x, z, 10))

    def ground(at, normal):
        x, y, z = [v*1000 for v in at]
        radius = sqrt((x-2450)**2+(y+1620)**2)
        if radius < 89 or (radius < 106 and abs(normal.z) > .99
                            and (z < 12701 or z > 12999)):
            return True
        return x < 2401 and ((abs(normal.y) > .999 and
                (abs(y+1688) < .1 or abs(y+1530) < .1)) or
                (abs(normal.z) > .999 and min(abs(z-h) for h in (12715, 12975, 13000)) < .1))
    r.paint(o, 'K.Steel', ground)


r.shape(324, eye)

def diaphragm(o):
    # Extrude one continuous section through the wall and both post fillets.
    quadrant = [(22*cos(radians(a)), 22*sin(radians(a))) for a in (0, 15, 30, 45)]
    quadrant += [(12.4, 17.4), (10.7, 19), (10, 21.6), (10, 79)]
    side = [(x, -y) for x, y in reversed(quadrant[1:])] + quadrant
    profile = [(600+x, -1609+y) for x, y in side]
    profile += [(600-x, -1609+y) for x, y in reversed(side)]
    r.swap(o, prism(o, 'z', 12715, 12975, profile))
    tab = rect(590, 610, 12820, 12870)
    r.join(o, loft(o, 'y', [(-1534, tab), (-1512, tab), (-1510, offset(tab, -2))]))

    # Core the corners instead of adding height on the insertion path.
    # The land between each core and its window forms one arm of the X.
    for s in (-1, 1):
        for end in (-1, 1):
            triangle = [(-1609+s*y, 12845+end*z)
                        for y, z in ((25, 59), (61, 117), (25, 117))]
            line = triangle[::s*end]
            for face in (-1, 1):
                r.cut(o, loft(o, 'x', [(600+face*x, offset(line, d))
                      for x, d in ((12, 3), (9, 0), (7, -1), (6, -3))]))
    for outer, inner in ((-1674, -1641), (-1548, -1577)):
        window = [(outer, 12750), (outer, 12940), (inner, 12880), (inner, 12810)]
        r.cut(o, prism(o, 'x', 575, 625, rounded(window, (4, 4, 10, 10), 2)))
    r.holes(o)


r.shape(323, diaphragm)


def tube(o):
    # Keep the full six millimetres from end to end. The ear straddles
    # the tube and only bites into the outside of the unbroken shell.
    r.swap(o, turn(o, 'y', 350, 12820, [(-2085, 80), (-2085, 86),
                                         (-1510, 86), (-1510, 80)], 36))
    def ear(d):
        arch = [(350+83*cos(i*pi/16), 12820+83*sin(i*pi/16))
                for i in range(17)]
        return [(255+d, 12820), (255+d, 12931-d*.4), (269+d*.4, 12945-d),
                (431-d*.4, 12945-d), (445-d, 12931-d*.4), (445-d, 12820)] + arch
    r.join(o, loft(o, 'y', [(-1712, ear(3)), (-1709, ear(0)), (-1700, ear(0))]))
    for y in (-1975, -1895, -1815):
        # Rolled half bands with a flat top and two bevels.
        profile = [(83, y), (90, y), (92, y+2),
                   (92, y+12), (90, y+14), (83, y+14)]
        rows = []
        for i in range(22):
            a = radians(-15+10*i)
            rows.append([(350+q*cos(a), v, 12820+q*sin(a)) for q, v in profile])
        r.join(o, skin(o, rows))
    for angle in (45, 135):
        a = radians(angle)
        rows = []
        for y, top in ((-1890, 91), (-1705, 95.5)):
            outline = [(-6, 83), (-6, top-1.5), (-4.5, top),
                       (4.5, top), (6, top-1.5), (6, 83)]
            rows.append([(350+q*cos(a)-w*sin(a), y, 12820+q*sin(a)+w*cos(a))
                         for w, q in outline])
        r.join(o, skin(o, rows))
    for x in (272, 428):
        r.cut(o, drill(o, 'y', -1720, -1690, x, 12930, 5))


r.shape(331, tube)


def cleat(o):
    # Continuous rolled heel. Keep both screw-bearing planes at full thickness.
    angle = [(130, -1700), (210, -1700), (210, -1790),
             (198, -1790), (198, -1712), (130, -1712)]
    angle = rounded(angle, (0, 2, 0, 3, 0, 3), 3)
    r.swap(o, prism(o, 'z', 12800, 12940, angle))
    for z, sign in ((12800, 1), (12940, -1)):
        # The free side of each gusset rolls into the inside of the fold.
        def gusset(leg):
            return [(200, -1710), (198-leg, -1710), (200, -1712-leg)]
        r.join(o, loft(o, 'z', [(z+sign*h, gusset(length)) for h, length in
                                 ((0, 17.5), (1.3, 19.5), (6, 19.5),
                                  (7, 18), (8.4, 14), (11, 12.5))]))
        r.cut(o, prism(o, 'x', 190, 205, [(-1792, z-sign*2),
                (-1792, z+sign*31), (-1767, z-sign*2)]))
    # Stop the two root fillets either side of the web screw's approach.
    for a, b in ((12805, 12842), (12898, 12935)):
        r.join(o, prism(o, 'z', a, b, [(199, -1711), (191, -1711),
               (193, -1712), (196.5, -1713.5), (198, -1717), (199, -1719)]))
    # Open the beam leg at mid-height, flaring towards each screw.
    bay = rounded([(125, 12845), (146, 12858), (146, 12882), (125, 12895)],
                  (0, 5, 5, 0))
    r.cut(o, pocket(o, 'y', -1712, 4, bay, 1.5))
    field = [(152, 12844), (169, 12844), (178, 12836), (198, 12836),
             (198, 12904), (178, 12904), (169, 12896), (152, 12896)]
    r.cut(o, pocket(o, 'y', -1700, -2.5, rounded(field, 4), 1))
    for s in (-1, 1):
        # Leave a round pad under the web screw and a full land at the toes.
        line = [(-1778, 14), (-1764, 14), (-1755, 18), (-1746, 14),
                (-1737, 9), (-1712, 9), (-1712, 56), (-1767, 56), (-1778, 40)]
        loop = [(y, 12870+s*z) for y, z in rounded(line, (5, 5, 10, 0, 6, 5, 5, 5, 5))]
        r.cut(o, pocket(o, 'x', 210, -2.5, loop[::s], 1))
    r.holes(o)


r.shape(330, cleat)


def floor_plate(o):
    r.body(o)
    for s in (-1, 1):
        # Broad milled fields on the underside, clear of each foot.
        for x, X, y in ((8, 196, -2050), (244, 420, -1970)):
            field = rounded(rect(*sorted((s*x, s*X)), y, -1715), 19, 4)
            r.cut(o, pocket(o, 'z', 12720, 3, field, 1.5))

        # Raised side rims run beside the feet. The web must be able
        # to travel right through the two open ends as it slides home.
        for x in (193, 247):
            rail = clip(*sorted((s*(x-6), s*(x+6))), -1961, -1839, 4)
            r.join(o, loft(o, 'z', [(12730, offset(rail, 2)), (12734, rail),
                                    (12737, offset(rail, -1)), (12739, offset(rail, -3))]))

    # The middle three stiffeners spread from the tongue. The outboard
    # pair turn around the slots, ending short of the rear port caps.
    paths = [[(0, -2055), (0, -1715)]]
    for s in (-1, 1):
        paths += [[(150*s, -2055), (95*s, -1715)],
                  [(300*s, -1970), (280*s, -1830), (257*s, -1715)]]
    for path in paths:
        rib = [(-12, 12730), (12, 12730), (8, 12734), (7, 12737),
               (5, 12739), (-5, 12739), (-7, 12737), (-8, 12734)]
        tip = [(w*.58, 12730+(h-12730)*.58) for w, h in rib]
        rows = []
        for i, (x, y) in enumerate(path):
            dy = 8 if i == 0 else -8 if i == len(path)-1 else 0
            if dy > 0:
                rows.append(section('y', y, [(x+w, h) for w, h in tip]))
            rows.append(section('y', y+dy, [(x+w, h) for w, h in rib]))
            if dy < 0:
                rows.append(section('y', y, [(x+w, h) for w, h in tip]))
        r.join(o, skin(o, rows))
    r.holes(o)


r.shape(328, floor_plate)


def shaft_seat(o):
    # One lathe section, including the snap-ring groove and the relieved face.
    profile = [(201, 45), (201, 55), (204.5, 55), (204.5, 52.5),
               (208.5, 52.5), (208.5, 55), (230, 55), (230, 68),
               (243.5, 68), (245, 66.5), (245, 60), (242.3, 59),
               (242.3, 51), (245, 50), (245, 45)]
    r.swap(o, turn(o, 'x', -1620, 13420, profile, 36))
    for i in range(6):
        a = radians(30+60*i)
        r.cut(o, drill(o, 'x', 225, 249, -1620+88*cos(a), 13420+88*sin(a), 23))


r.shape(332, shaft_seat)
r.finish()
