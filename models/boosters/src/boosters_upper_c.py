"""Closing plates of the booster spine. Shop dimensions in robot millimetres."""
import sys
sys.path.insert(0, 'models/boosters/src')
from boosters import *
from math import atan2, cos, sin, pi, hypot, sqrt, tan, acos

r = Run('boosters_upper_c')
r.relieve(356, 357, 358)


def horizontal(x, y, z):
    return x, y, z


def front(x, z, h):
    return x, -1535 + h, z


def rear(x, z, h):
    return x, -2358 - h, z


def rectangle(a, b, c, d):
    return [(a, c), (b, c), (b, d), (a, d)]


def clipped(a, b, c, d, cut):
    return [(a+cut, c), (b-cut, c), (b, c+cut), (b, d-cut),
            (b-cut, d), (a+cut, d), (a, d-cut), (a, c+cut)]


def shift(line, distance):
    # Parallel offset, positive outwards on a counterclockwise outline.
    result = []
    for i, p in enumerate(line):
        a = (Vector(p)-Vector(line[i-1])).normalized()
        b = (Vector(line[(i+1) % len(line)])-Vector(p)).normalized()
        d = distance/(1+a.dot(b))
        result.append((p[0]+(a.y+b.y)*d, p[1]-(a.x+b.x)*d))
    return result


def rounded(line, radius, steps):
    result = []
    for i, p in enumerate(line):
        a = (Vector(line[i-1])-Vector(p)).normalized()
        b = (Vector(line[(i+1) % len(line)])-Vector(p)).normalized()
        half = acos(max(-1, min(1, a.dot(b))))/2
        c = Vector(p)+(a+b).normalized()*(radius/sin(half))
        v = Vector(p)+a*(radius/tan(half))-c
        start = atan2(v.y, v.x)
        sweep = (pi-2*half)*(1 if b.cross(a) > 0 else -1)
        for j in range(steps+1):
            t = start+sweep*j/steps
            result.append((c.x+radius*cos(t), c.y+radius*sin(t)))
    return result


def mesh(o, vertices, faces):
    m = bpy.data.meshes.new('die')
    m.from_pydata([r.local(o, tuple(v/1000 for v in p)) for p in vertices], [], faces)
    bm = bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    bm.to_mesh(m)
    bm.free()
    m.update()
    return m


def sweep(o, rows, closed=False):
    n = len(rows[0])
    end = (len(rows)-1)*n
    faces = [] if closed else [list(range(n)), list(range(end, end+n))]
    for j in range(0 if closed else n, end+1, n):
        a = j-n if j else end
        for i in range(n):
            k = (i+1) % n
            faces.append((a+i, a+k, j+k, j+i))
    return mesh(o, [p for row in rows for p in row], faces)


def loft(o, plane, line, profile):
    return sweep(o, [[plane(x, y, h) for x, y in shift(line, d)] for h, d in profile])


def field(o, plane, line, face, floor, radius=11, steps=1, lip=0):
    # The flare continues through the surface. No tool edge ends in the skin.
    s = 1 if floor > face else -1
    if radius:
        line = rounded(line, radius, steps)
    profile = [(face-s, 1), (floor, 0)]
    if lip:
        depth = abs(floor-face)
        if depth <= 3.01:
            profile = [(face-s, lip*(depth+1)/depth), (floor, 0)]
        else:
            profile = [(face-s, lip+1), (face+s*lip, 0), (floor, -.3)]
    return loft(o, plane, line, profile)


def finish_edges(o):
    # Keep broad lands planar. Split the narrow returns where the changing
    # normal of the bend or a boolean intersection makes them non-planar.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.dissolve_limit(bm, angle_limit=.001, verts=list(bm.verts),
                             edges=list(bm.edges), delimit={'MATERIAL'})
    bm.normal_update()
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3 and
                          (f.calc_area() < .0004 or any(abs((v.co-f.verts[0].co).dot(f.normal))
                                                       > .00002 for v in f.verts))])
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def bevel(o, size, select, count=1):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    def pos(v):
        return (v.co+o.location)*1000
    edges = [e for e in bm.edges if e.is_manifold and e.calc_face_angle() > .12
             and select(*[pos(v) for v in e.verts])]
    if edges:
        bmesh.ops.bevel(bm, geom=edges, offset=size/1000, segments=count,
                        affect='EDGES', clamp_overlap=False)
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


# Section through one side of a forging. Two chords on the quarter circle
# at the root, a short draft, then the broken edge of the flat crown.
def section(width, height, radius, edge):
    toe = width+radius
    return [(-1, toe), (0, toe), (radius*(1-sqrt(.5)), toe-radius*sqrt(.5)),
            (radius, width), (height-edge, width-.6), (height, width-.6-edge)]


def brace(o, plane, start, end, profile):
    x, y = start
    dx, dy = end[0]-x, end[1]-y
    length = hypot(dx, dy)
    a, b = -dy/length, dx/length
    cross = profile+[(h, -w) for h, w in reversed(profile)]
    return sweep(o, [[plane(u+a*w, v+b*w, h) for h, w in cross]
                     for u, v in (start, end)])


def surround(o, plane, box, profile, corner):
    # A continuous rail, with radiused inside returns at the four junctions.
    outside = clipped(*box, 5)
    inside = rounded(rectangle(*box), corner, 1)
    rows = []
    for h, w in profile:
        rows.append([plane(u, v, h) for u, v in shift(outside, w)])
    for h, w in reversed(profile):
        rows.append([plane(u, v, h) for u, v in shift(inside, -w)])
    return sweep(o, rows, True)


def fold(sign):
    def place(u, z, h):
        return sign*(430+(u+h)*sqrt(.5)), -1550+(h-u)*sqrt(.5), z
    return place


def top_front(o):
    # Bent blank, including the two returns which bear on the side plates.
    # The relieved side starts 15 behind the front, measured normal to each leg.
    side = [(418, -1535), (424, -1536.608), (428.392, -1541), (430, -1547),
            (430, -1550), (549.192, -1669.192), (552.03, -1673.45),
            (553, -1678.385), (553, -1740), (538, -1740),
            (538, -1679.2132), (408.7868, -1550)]
    # Inside plane of the diagonal crosses the rear of the flat at x=408.787.
    line = side+[(-x, y) for x, y in reversed(side)]
    r.swap(o, loft(o, horizontal, line, [(14240, 0), (14800, 0)]))
    bevel(o, 1.4, lambda a, b: abs(a.z-b.z) < .1 and min(a.y, b.y) > -1739)

    rail = section(12, 24, 8, 2.5)
    rib = section(10, 20, 9, 2)
    r.join(o, surround(o, front, (-392, 392, 14262, 14778), rail, 14))
    r.join(o, brace(o, front, (0, 14262), (0, 14778), rib))
    for k in (-1, 1):
        r.join(o, brace(o, front, (0, 14761.5), (k*392, 14496), rib),
               brace(o, front, (0, 14281), (k*392, 14485.5), rib))
        at = fold(k)
        r.join(o, surround(o, at, (20, 154, 14256, 14784), section(8, 12, 5, 1.5), 11))
        low = section(7, 10, 5, 1.5)
        r.join(o, brace(o, at, (20, 14518), (154, 14518), low),
               brace(o, at, (26, 14256), (148, 14518), low),
               brace(o, at, (148, 14518), (26, 14784), low))
        # Low saddle across the rounded shoulder, under both end rails.
        for z, end in ((14262, 14256), (14778, 14784)):
            stations = [(399, -1535, 0, 1, z),
                        (426.5, -1538.5, .7071, .7071, z),
                        (430, -1550, .92388, .38268, end),
                        (442.73, -1562.73, .7071, .7071, end)]
            saddle = [(-8, -2), (-8, 6), (-6.5, 7.5), (6.5, 7.5), (8, 6), (8, -2)]
            r.join(o, sweep(o, [[(k*(x+nx*h), y+ny*h, v+d) for d, h in saddle]
                                for x, y, nx, ny, v in stations]))

    face = [[(366, 14752), (59, 14752), (366, 14544)],
            [(200, 14596), (26, 14714), (26, 14322), (200, 14413)],
            [(366, 14444), (68, 14288), (366, 14288)]]
    cheeks = [[(41, 14336), (116, 14497), (41, 14497)],
              [(133, 14277), (133, 14438), (58, 14277)],
              [(116, 14539), (41, 14703), (41, 14539)],
              [(58, 14763), (133, 14599), (133, 14763)]]
    cuts = []
    for k in (-1, 1):
        at = fold(k)
        place = lambda x, z, h: front(k*x, z, h)
        cuts.extend(field(o, place, p, 0, -4.5, 12) for p in face)
        cuts.extend(field(o, at, p, 0, -4.5, 10) for p in cheeks)
        for a, b in ((14258, 14506), (14532, 14782)):
            cuts.append(field(o, at, rectangle(26, 146, a, b), -15, -10.5))
            cuts.append(field(o, place, rectangle(246, 412, a, b), -15, -10.5))
    for a, b in ((14258, 14506), (14532, 14782)):
        cuts.append(field(o, front, rectangle(-188, 188, a, b), -15, -10.5))
    r.cut(o, *cuts)
    finish_edges(o)
    r.holes(o)
    finish_edges(o)


r.shape(356, top_front)

def chin_back(x, v, h):
    h -= 9.5
    k = hypot(250, 380)
    return x, -2100-(250*v+380*h)/k, 12720+(380*v-250*h)/k


def chin_side(y, v, h):
    h -= 9.5
    k = hypot(120, 380)
    return 460+(120*v+380*h)/k, y, 12720+(380*v-120*h)/k


def collar(o):
    # One horseshoe swept over the bend in projection along the power tube.
    # Both flanks stay outside the 97.5 bore, including at the chord midpoints.
    def surface(x, z, h):
        a = -2088.63-250/380*z-h*hypot(250, 380)/380
        b = x-2442-.86825*z-h*sqrt(2+.86825**2)
        return x, max(a, b), 12720+z
    profile = [(100, -2), (102.6, 1.46), (104, 5),
               (104.5, 7.5), (106, 9), (116, 9), (117.5, 7.5),
               (118, 5), (119.46, 1.46), (125.4, -1)]
    rows = []
    for i in range(-1, 14):
        t = pi*(1-min(12, max(0, i))/12)
        base = 25 if i == -1 else 90 if i == 13 else 100
        rows.append([surface(350+d*cos(t), base+d*sin(t), h) for d, h in profile])
    return sweep(o, rows)


def chin_half(o):
    # Each station is a transverse section through the bent sheet. Inner
    # edges are the intersections of the two offset planes at each fold.
    outer = [(.5, -2088.63), (353.37, -2088.63), (450.04, -1991.96), (450.04, -1713)]
    upper = [(.5, -2337.31), (432.88, -2337.31), (569.41, -2200.78), (569.41, -1713)]
    def row(i):
        x, y = outer[i]
        u, v = upper[i]
        dx, dy, dz = [(0, 8.354, 5.497), (-3.48, 8.354, 5.497),
                      (-9.536, 4.45, 3.011), (-9.536, 0, 3.011)][i]
        return [(x, y, 12720), (u, v, 13098), (u+dx, v+dy, 13098+dz),
                (x+dx, y+dy, 12720+dz)]
    r.swap(o, sweep(o, [row(i) for i in range(4)]))
    bevel(o, 5.2, lambda a, b: abs(a.z-b.z) > 370 and min(a.z, b.z) < 12721
          and min(a.x, b.x) > 300 and max(a.y, b.y) < -1900, 3)
    ear = [(280, 13094), (438, 13094), (438, 13410)]
    r.join(o, loft(o, rear, ear, [(-25, -1.5), (-23.5, 0), (-14.5, 0), (-13, -1.5)]))

    rail = section(8.3, 9, 5, 1.5)
    rib = section(7.2, 8, 5, 1.5)
    def run(plane, path, profile):
        r.join(o, *[brace(o, plane, a, b, profile) for a, b in zip(path, path[1:])])

    run(chin_back, [(399, 432), (18, 432), (18, 24), (242, 24)], rail)
    r.join(o, collar(o))
    run(chin_back, [(18, 408), (257, 209)], rib)
    run(chin_back, [(18, 36.5), (241, 102)], rib)
    run(chin_side, [(-1738, 287), (-1738, 36), (-1990, 36),
                    (-2172, 376), (-1765, 376), (-1738, 287)], rail)
    run(chin_side, [(-1738, 38.5), (-2167, 376)], rib)

    # Flat spanner land below the upper rear screw.
    seat = [(220+17.7*cos(i*pi/12), 407+17.7*sin(i*pi/12)) for i in range(24)]
    r.cut(o, loft(o, chin_back, seat, [(-.1, 0), (11, 1.5)]))
    back = [rectangle(241, 388, 266, 413), [(222, 215), (37, 369), (37, 61), (222, 115)],
            [(222, 78), (104, 43), (222, 43)]]
    side = [[(-1788, 55), (-2117, 314), (-1979, 55)],
            [(-1779, 357), (-2114, 357), (-1757, 76), (-1757, 283)]]
    r.cut(o, *[field(o, plane, p, 0, -3, 10, 2, 1.15)
               for plane, paths in ((chin_back, back), (chin_side, side)) for p in paths])
    finish_edges(o)
    r.holes(o)
    finish_edges(o)
    r.plain(355, 'its inside is shut for good by its own screws', '-X')


r.shape(355, chin_half)

def circle(x, y, radius, count):
    return [(x+radius*cos(2*pi*i/count), y+radius*sin(2*pi*i/count)) for i in range(count)]


def rim(o, plane, x, y, face, radius, count):
    # Skim four millimetres around the bore before drilling through.
    return loft(o, plane, circle(x, y, radius+4, count), [(face-.35, 0), (face+1, .6)])


def roof(o):
    r.body(o)
    bevel(o, 1.8, lambda a, b: abs(a.z-b.z) < .1 and
          (max(abs(a.x), abs(b.x)) < 456 and abs(a.x-b.x) > 90
           or min(abs(a.x), abs(b.x)) > 549 and abs(a.y-b.y) > 300))
    # Shed water at the ends, down the two wings at the sides.
    for y, d in ((-1545, -1), (-2158, 1)):
        section_line = [(y-3*d, 14865), (y-3*d, 14878), (y+10*d, 14878)]
        r.cut(o, loft(o, lambda y, z, x: (x, y, z), section_line, [(-330, 0), (330, 0)]))

    tools = []
    def underneath(line, boss=None):
        tool = field(o, horizontal, line, 14860, 14864.5, 13, 3, 1.75)
        if boss:
            # The original blind threads end one millimetre above the bottom.
            # Keep an island of full gauge under each one.
            boolean(tool, [loft(o, horizontal, circle(*boss, 18, 24),
                                [(14857, 0), (14866, 2)])], 'DIFFERENCE')
        tools.append(tool)

    underneath(rectangle(-196, 196, -1728, -1562))
    underneath(rectangle(-196, 196, -2142, -2022), (0, -2070))
    for k in (-1, 1):
        underneath(rectangle(*sorted((246*k, 440*k)), -2004, -1684), (360*k, -1700))
        tools.append(field(o, horizontal, rectangle(*sorted((204*k, 330*k)), -2000, -1740),
                           14875, 14872, 12, 3, 1.35))
        tools.append(rim(o, horizontal, k*350, -2040, 14875, 21, 32))
    r.cut(o, *tools)
    finish_edges(o)
    r.holes(o)
    finish_edges(o)
    r.paint(o, 'K.Steel', lambda p, n: n.z > .999 and abs(p.z*1000-14874.65) < .03
            and hypot(abs(p.x*1000)-350, p.y*1000+2040) < 26)


r.shape(357, roof)

def band(o, outline, ends, sign=1):
    # Draw each branching strip as one outline, including its mitres.
    # At a runout the top is ten shorter and the slope continues into the skin.
    rows = []
    for h, inset in ((-1, 0), (3.5, 0), (5, 1.5)):
        row = shift(outline, -inset)
        for i, axis, direction in ends:
            p = list(row[i])
            p[axis] = outline[i][axis]+direction*2*h
            row[i] = p
        rows.append([rear(sign*x, z, h) for x, z in row])
    return sweep(o, rows)


def rear_cover(o):
    r.body(o)
    # Leave the folded edges at full width where they turn into the returns.
    bevel(o, 3, lambda a, b: abs(a.y+2358) < .1 and abs(b.y+2358) < .1)
    bevel(o, 1.4, lambda a, b: abs(a.y+2341) < .1 and abs(b.y+2341) < .1
          and abs(a.z-b.z) > 500)
    branch = [(238, 13113), (296, 13113), (452, 13404), (452, 14122),
              (263, 14122), (263, 14849), (241, 14849), (241, 14100),
              (430, 14100), (430, 13426), (238, 13426), (238, 13404),
              (427, 13404), (283, 13135), (238, 13135)]
    ends = [(i, 0, 1) for i in (0, 14, 10, 11)]+[(i, 1, -1) for i in (5, 6)]
    r.join(o, *[band(o, branch, ends, k) for k in (-1, 1)])
    # Both screw tracks remain open for the entire 280 mm slide.
    ends = [(0, 0, 1), (1, 0, -1), (2, 0, -1), (3, 0, 1)]
    r.join(o, *[band(o, rectangle(-204, 204, z, z+22), ends)
                for z in (13113, 13404, 14827)])
    finish_edges(o)
    r.holes(o)
    finish_edges(o)
    r.plain(361, 'its inside, 8 thick, lies on the webs and is shut for good', '+Y')


r.shape(361, rear_cover)


def service_lid(o):
    outline = [(-410, -2020), (-335, -2095), (335, -2095),
               (410, -2020), (410, -1665), (-410, -1665)]
    r.swap(o, loft(o, horizontal, outline, [(14875, -1.5), (14876.5, 0),
                                           (14884, 0), (14887, -3)]))
    tools = [field(o, horizontal, clipped(-300, 300, -2023, -1725, 38),
                   14887, 14884, 0, lip=2)]
    for a, b, c, d in ((-162, 162, -1986, -1754), (206, 326, -1996, -1744),
                       (-326, -206, -1996, -1744)):
        tools.append(field(o, horizontal, clipped(a, b, c, d, 16),
                           14875, 14878, 0, lip=2))
    r.cut(o, *tools)
    finish_edges(o)
    r.holes(o)
    finish_edges(o)


r.shape(358, service_lid)


def wheel_plate(o):
    outline = [(-100, 13530), (100, 13530), (100, 13950),
               (60, 13990), (-60, 13990), (-100, 13950)]
    r.swap(o, loft(o, rear, outline, [(0, -1.25), (1.25, 0), (7.5, 0), (10, -2.5)]))
    bay = [(-62, 13694), (62, 13694), (62, 13900),
           (40, 13922), (-40, 13922), (-62, 13900)]
    r.cut(o, field(o, rear, bay, 10, 7, 10, 3, 1.5),
          rim(o, rear, 0, 13620, 10, 50, 40))
    finish_edges(o)
    r.holes(o)
    finish_edges(o)
    r.paint(o, 'K.Steel', lambda p, n: n.y < -.999 and abs(p.y*1000+2367.65) < .03
            and hypot(p.x*1000, p.z*1000-13620) < 55)
    r.plain(362, 'it lies on the rear cover', '+Y')


r.shape(362, wheel_plate)
r.finish()
