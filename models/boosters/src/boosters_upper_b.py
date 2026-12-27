"""Upper suspension fittings and infill panels, in robot millimetres."""
import sys
sys.path.insert(0, 'models/boosters/src')
from boosters import *
from math import atan2, acos, cos, sin, pi, radians, tan, sqrt

r = Run('boosters_upper_b')
r.relieve(346, 349, 348, 351)
r.as_drawn(325, 'a pressed bush: seat inside, outside and at both ends')


# Same loft and outline construction as the lower eye, BP-324.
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


def arc(y, z, radius, start, end, steps=3):
    return [(y+radius*cos(t), z+radius*sin(t))
            for j in range(steps+1)
            for t in [radians(start+(end-start)*j/steps)]]


def reflected(line, x=880):
    return [(2*x-u, v) for u, v in reversed(line)]


def field(o, axis, face, depth, line, radius=10, steps=2, lip=0):
    # Keep even the outermost edge of the break inside the allowed outline.
    edge = rounded(line, radius, steps)
    if lip:
        s = 1 if depth > 0 else -1
        die = loft(o, axis, [(face-2*s, offset(edge, 2)),
                             (face+lip*s, offset(edge, -lip)),
                             (face+depth, offset(edge, -lip-.6))])
    else:
        die = pocket(o, axis, face, depth, edge, min(2, abs(depth)*.48))
    r.cut(o, die)


def tenon(o, z):
    # The wedge slot is pierced after forging. A small root radius must
    # stay inside the entrance of the square mortise.
    line = clip(855, 905, z-25, z+25, 3)
    r.join(o, loft(o, 'y', [
        (-1600, offset(line, -3)), (-1597, line), (-1511.5, line),
        (-1510.44, offset(line, .44)), (-1509, offset(line, 2.88))]))


def hook(o, t, bottom, pin, back):
    # The pad is square to its very top. Recess the arc tangencies a
    # little so even the middle facet clears (-1460,T) and (-1420,T).
    toe = [(-1507, bottom), (-1477, bottom), (-1473.88, bottom+3),
           (-1460, 14128)] if t == 14600 else [
               (-1507, bottom), (-1463, bottom), (-1460, bottom+3)]
    profile = (toe + [(-1460, t-15)]
               + arc(-1454.75, t-5.25, 8, 180, 90)
               + [(-1446, t), (-1430, t)]
               + arc(-1424, t-6, 8, 90, 0)
               + [(-1416, t-40.42), (-1405.71, t-55),
                  (-1378.33, t-55), (-1366, t-36.5)]
               + arc(-1381, t+25, 15, 0, 90)
               + (arc(-1493, t+23, 17, 90, 180) if t == 14600 else
                  arc(-1488, t+23, 17, 90, 180) + [(-1510, back)])
               + [(-1510, bottom+3)])
    side = offset(profile, -3)
    r.swap(o, loft(o, 'x', [(760, side), (763, profile),
                             (997, profile), (1000, side)]))
    # Widen the back arrises only above the beam. Let the cut run out
    # gradually into the ordinary 3 mm break.
    for sign in (-1, 1):
        def bevel_line(d):
            return [(880+sign*x, y) for x, y in
                    [(125, -1515), (125, -1515+d+10), (115-d, -1515)]]
        r.cut(o, loft(o, 'z', [(back, bevel_line(1)),
                               (back+12, bevel_line(8)), (t+45, bevel_line(8))]))
    tenon(o, pin)
    field(o, 'z', t+40, -5, rect(786, 974, -1484, -1432), 11, 3, 2)
    field(o, 'y', -1366, -4, rect(786, 974, t-22, t+14), 10, 3, 1.6)


def upper_hook(o):
    hook(o, 14600, 14040, 14125, 14262)
    # Stagger the high pair across the shank, preserving the central
    # gusset seat and the full wall behind each opposing recess.
    rear = [(926, 14392), (984, 14392), (984, 14570),
            (966, 14588), (931, 14588)]
    front = [(904, 14392), (922, 14392), (927, 14582), (904, 14582)]
    for mirror in (lambda p: p, reflected):
        field(o, 'y', -1510, 5, mirror(rear), 9, 2, 2)
        field(o, 'y', -1460, -3, mirror(front), 8)
        field(o, 'y', -1510, 3, mirror(rect(916, 984, 14058, 14190)))
        field(o, 'y', -1510, 3, mirror(rect(910, 984, 14266, 14316)))
    field(o, 'y', -1460, -3, rect(784, 976, 14196, 14236))
    r.holes(o)


def lower_hook(o):
    hook(o, 12980, 12720, 12885, 12992)
    line = rounded(rect(784, 976, 12840, 12962), 12, 6)
    r.cut(o, prism(o, 'y', -1463, -1458, line))
    r.holes(o)


r.shape(349, upper_hook)
r.shape(348, lower_hook)


def top(x):
    return 14240 - 190*(x-1050)/1450


def bottom(x):
    return 14020 - 170*(x-1050)/1450


def slope(line, height, dz=0):
    return [(x, y, height(x)+dz) for x, y in line]


def upper_eye(o):
    # The end rings, bearing and both collars are one closed turning.
    # Each shoulder runs into the barrel on two facets.
    half = [(13850, 83), (13850, 102), (13853, 105), (13872, 105),
            (13874.3, 110.7), (13876.6, 113), (13893.4, 113),
            (13895.7, 110.7), (13898.4, 107.3), (13904, 105)]
    profile = half + [(27900-z, q) for z, q in reversed(half)]
    r.swap(o, turn(o, 'z', 2450, -1620, profile, 24))

    # Finish-bore through the high end of the tongue and the boss together.
    tongue = clip(2100, 2420, -1688, -1530, 3)
    edge = offset(tongue, -3)
    r.join(o, skin(o, [slope(edge, bottom), slope(tongue, bottom, 3),
                       slope(tongue, top, -3), slope(edge, top)]))
    r.cut(o, prism(o, 'z', 13840, 14100, circle(2450, -1620, 87, 36)))
    for cheek in ([(2356, -1686), (2362, -1688), (2369, -1690),
                   (2377, -1696), (2392, -1690), (2380, -1674)],
                  [(2366, -1532), (2372, -1530), (2384, -1528),
                   (2403, -1526), (2410, -1537), (2393, -1544)]):
        r.join(o, prism(o, 'z', 13880, 14020, cheek))

    # Crest and splayed roots of four cast ribs. Flare into both
    # collars, leaving the radial grease port between the inner pair.
    foot = [(18, 101), (10, 105.9), (7, 109), (4.6, 111)]
    for angle in (-75, -32, 32, 75):
        a = radians(angle)
        def rib(extra):
            return [(2450+q*cos(a)-w*sin(a), -1620+q*sin(a)+w*cos(a))
                    for side in (1, -1)
                    for b, q in (foot if side == 1 else reversed(foot))
                    for w in [side*(b+extra)]]
        r.join(o, loft(o, 'z', [(13890, rib(4)), (13900, rib(0)),
                                (14000, rib(0)), (14010, rib(4))]))

    # Core with radiused corners, following the inner faces of the box.
    def core(x, lead=0):
        low = 13928.1-(x-2090)*24.7/210
        high = 14073.7-(x-2090)*27.5/210
        # Round the mouth generously, then use a small tool radius down
        # the length of the socket. Relieve only the last few mm of each
        # wall so the original square section passes between the radii.
        path = []
        for y, z, sy, sz in [(-1660, low, 1, 1), (-1560, low, -1, 1),
                             (-1560, high, -1, -1), (-1660, high, 1, -1)]:
            corner = [(6, -lead)] + arc(.9, .9, 1.35+lead, -90, -180, 2) + [(-lead, 6)]
            if sy == sz:
                corner.reverse()
            path.extend((y+sy*u, z+sz*v) for u, v in corner)
        return path
    r.cut(o, loft(o, 'x', [(2096, core(2096, 9)), (2105, core(2105)),
                            (2300, core(2300))]))
    # Single stepped field on each cheek. The two returns wrap the dowels.
    step = [(2196, 13904), (2322, 13890), (2322, 13985),
            (2260, 13992.4), (2240, 14012), (2240, 14070),
            (2116, 14086), (2116, 14006), (2176, 13999.2), (2196, 13978)]
    for y, depth in [(-1688, 5), (-1530, -5)]:
        field(o, 'y', y, depth, step, 10)
    outline = rounded(rect(2130, 2320, -1660, -1560), 10)
    for height, s in ((bottom, 1), (top, -1)):
        r.cut(o, skin(o, [slope(offset(outline, .8), height, -2*s),
                           slope(offset(outline, -2), height, 5*s)]))
    r.cut(o, drill(o, 'x', 2543, 2560, -1620, 13950, 11),
          drill(o, 'x', 2531, 2560, -1620, 13950, 4))
    for x, z in ((2170, 13946), (2270, 14023.6)):
        r.cut(o, drill(o, 'y', -1701, -1509, x, z, 10))

    def machined(at, normal):
        x, y, z = [v*1000 for v in at]
        radius = sqrt((x-2450)**2+(y+1620)**2)
        if radius < 89 or (radius < 106 and abs(normal.z) > .99 and
                           (z < 13851 or z > 14049)):
            return True
        return x < 2401 and ((abs(normal.y) > .999 and
                              min(abs(y+1688), abs(y+1530)) < .1) or
                             (abs(normal.z) > .98 and
                              min(abs(z-top(x)), abs(z-bottom(x))) < .1))
    r.paint(o, 'K.Steel', machined)


r.shape(346, upper_eye)


def gusset(o):
    # Cast the web through the centre of the sole. Only the outer edges
    # break away from the hook and the flange.
    web = [(-1660, 14255), (-1510, 14255), (-1510, 14597),
           (-1513, 14600), (-1557, 14600), (-1562, 14594),
           (-1660, 14300)]
    r.swap(o, loft(o, 'x', [(868, offset(web, -2.4)), (870.4, web),
                            (889.6, web), (892, offset(web, -2.4))]))
    sole = [(845, -1660), (915, -1660), (928, -1647),
            (928, -1530), (832, -1530), (832, -1647)]
    r.join(o, loft(o, 'z', [(14240, sole), (14252, sole),
                            (14255, offset(sole, -3))]))
    fillet = [(891, 14253), (905, 14253), (905, 14255),
              (901, 14256.3), (893.3, 14264), (892, 14268), (891, 14268)]
    for line in (fillet, reflected(fillet)):
        r.join(o, prism(o, 'y', -1598, -1534, line))
    bays = [[(-1556, 14330), (-1635, 14330), (-1646, 14298),
             (-1646, 14270), (-1556, 14270)],
            [(-1524, 14452), (-1595, 14452), (-1630, 14346), (-1524, 14346)],
            [(-1524, 14586), (-1550, 14586), (-1576, 14508), (-1524, 14508)]]
    for x, depth in [(868, 5), (892, -5)]:
        for bay in bays:
            field(o, 'x', x, depth, bay, 8)
    field(o, 'z', 14240, 3, rect(864, 896, -1648, -1572), 9)
    r.holes(o)
    r.paint(o, 'K.Steel', lambda p, n:
            (n.y > .999 and abs(p.y+1.510) < .0001) or
            (n.z < -.999 and abs(p.z-14.240) < .0001))


r.shape(351, gusset)


def panel(o, line):
    edge = offset(line, -1.5)
    r.swap(o, loft(o, 'y', [(-1545, edge), (-1543.5, line),
                            (-1536.5, line), (-1535, edge)]))


def fold(o, x, end, low, high):
    # Fold turned away from the ribbed face. Leave the screw seats flat.
    shelf = [(x+5, -1570), (end-5, -1570), (end, -1565),
             (end, -1541), (x, -1541), (x, -1565)]
    edge = offset(shelf, -1)
    r.join(o, loft(o, 'z', [(low, edge), (low+1, shelf),
                            (high-1, shelf), (high, edge)]))


def panel_bay(o, x, end, low, high, cut):
    line = clip(x, end, low, high, cut)
    r.cut(o, prism(o, 'y', -1547, -1542, line))


def upright(o, x, low, high):
    line = rounded(rect(x-7, x+7, low, high), 5, 3)
    r.join(o, loft(o, 'y', [(-1537, offset(line, 4)),
                            (-1533, offset(line, .7)),
                            (-1528.5, line),
                            (-1527, offset(line, -1.5))]))


def cross_rail(o, z):
    # Each cross rail swells around the uprights in four radiused returns.
    side = [(625, z-7)]
    for x in (740, 880):
        side.extend([(x-7, z-7), (x-7, z-17),
                     (x+7, z-17), (x+7, z-7)])
    side.append((995, z-7))
    line = side + [(x, 2*z-v) for x, v in reversed(side)]
    edge = rounded(line, (5, 7, 0, 0, 7, 7, 0, 0, 7, 5)*2, 2)
    r.join(o, loft(o, 'y', [(-1537, offset(edge, 3.5)),
                            (-1530.5, edge),
                            (-1529, offset(edge, -1.5))]))


def back_plate(o):
    panel(o, [(600, 13008), (608, 13000), (680, 13000),
              (680, 12982), (684, 12978), (756, 12978), (760, 12982),
              (760, 13000), (930, 13000), (930, 12982), (934, 12978),
              (1006, 12978), (1010, 12982), (1010, 13000), (1020, 13000),
              (1020, 14005), (600, 14005)])
    fold(o, 600, 1020, 13995, 14005)
    for low, high in ((13040, 13330), (13370, 13650), (13690, 13960)):
        panel_bay(o, 655, 965, low, high, 30)
    for x in (740, 880):
        upright(o, x, 13033, 13972)
    for z in (13350, 13670):
        cross_rail(o, z)
    r.holes(o)


def filler(o):
    panel(o, [(590, 14240), (710, 14240), (710, 14613),
              (703, 14620), (597, 14620), (590, 14613)])
    fold(o, 590, 710, 14240, 14250)
    panel_bay(o, 608, 692, 14300, 14602, 18)
    upright(o, 650, 14265, 14599)
    foot = [(-1560, 14248), (-1543, 14248),
            (-1543, 14273.8), (-1560, 14250)]
    # Run the brace into both legs of the fold.
    edge = offset(foot, -1)
    r.join(o, loft(o, 'x', [(644, edge), (645, foot), (655, foot), (656, edge)]))
    r.holes(o)


r.shape(352, back_plate)
r.shape(354, filler)
r.finish()
