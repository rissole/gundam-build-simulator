"""Booster barrel and retainers. Dimensions in mm, bearings relative to the half."""
import sys
sys.path.insert(0, 'models/boosters/src')
from boosters import *
from math import cos, sin, radians, degrees, hypot, sqrt, pi

r = Run('boosters_barrel_b')


def sweep(o, sections):
    """Connect consecutive sections without any internal caps."""
    verts, faces = [], []
    for section in sections:
        n = len(section)
        j = len(verts)
        verts.extend(r.local(o, tuple(a / 1000 for a in p)) for p in section)
        if j:
            for i in range(n):
                h = (i + 1) % n
                faces.append((j-n+i, j-n+h, j+h, j+i))
    faces.extend((list(range(n)), list(range(j, j+n))))
    m = bpy.data.meshes.new('sweep')
    m.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    bm.to_mesh(m)
    bm.free()
    return m


def turned(o, centre, axis, profile, n):
    return build(('turn', tuple(a/1000 for a in centre), axis,
                  [(x/1000, y/1000) for x, y in profile], n), r.parts[o.name].at)


def polar(b, radius, z, side=0):
    a = radians(60 + b)
    return (radius*cos(a) - side*sin(a), radius*sin(a) + side*cos(a), z)


def arc(o, a, b, profile):
    count = max(2, round((b-a)/5.6))
    return sweep(o, ([polar(a+(b-a)*i/count, g, z) for g, z in profile]
                     for i in range(count+1)))


def band(o, a, b, low, high, crown=463.999, lower=False, upper=False):
    # Broad bearing surfaces on both sides of the channel. The dies turn
    # through a quarter circle where the flanks flow back into the shell.
    line = [(435, low-1)]
    if lower:
        line += [(438, low-14), (443.3, low-4), (451, low)]
    else:
        line += [(440, low)]
    line += [(crown-2.8, low), (crown, low+2.8),
             (crown, high-2.8), (crown-2.8, high)]
    if upper:
        line += [(451, high), (443.3, high+4), (438, high+14)]
    else:
        line += [(440, high)]
    line += [(435, high+1)]
    return arc(o, a, b, line)


def header(o):
    # Ease the upper edge down under the 45 degree armour post. The root
    # blends back to full depth on either side of its 52 mm seating area.
    def section(b):
        scale = min(1, max(0, (abs(b+15)-2.5)/4))
        high = -605.5 + 5.5*scale
        f = .22 + .78*scale
        line = [(435, -627), (440, -626), (459.2, -626), (462, -623.2),
                (462, high-2.8), (459.2, high), (440+11*f, high),
                (440+3.3*f, high+4*f), (438, high+14*f), (435, high+1)]
        return [polar(b, g, z) for g, z in line]
    return sweep(o, (section(b) for b in (-30, -26, -21.5, -19.5, -17.5,
                                          -12.5, -10.5, -8.5, -4, 2, 8, 14, 20, 26, 30)))


def web(o, bottom, top, z0, z1, half, height, divisions, limit=88):
    """One die following a helix. Thicken the ends into the cross rails."""
    def station(z, swell):
        t = (z-z0)/(z1-z0)
        b = bottom + (top-bottom)*t
        if bottom == 83:
            # Bow the web away from the second post, retaining both knots.
            b -= .73*sin(pi*t)
        w = half+swell
        flank = [(437, w+13), (443.1, w+3.7), (451, w+.5),
                 (height-2.5, w), (height, w-2.5)]
        def point(g, x):
            u = max(-limit, min(limit, b+degrees(x/450)))
            return polar(u, g, z)
        return ([point(g, -x) for g, x in flank] +
                [point(g, x) for g, x in reversed(flank)])
    if bottom == top:
        stops = [(z0, 0), (z1, 0)]
    else:
        stops = [(z0, 8), (z0+10, 2.5)]
        stops += [(z0+24+(z1-z0-48)*i/divisions, 0) for i in range(divisions+1)]
        stops += [(z1-10, 2.5), (z1, 8)]
    return sweep(o, (station(z, w) for z, w in stops))


def upright(o, b):
    flank = [(434, 18), (429, 9.4), (421, 6.2), (404.4, 5.9), (402, 3.5)]
    return sweep(o, [[polar(b, g, z, s*x) for s in (-1, 1)
                      for g, x in (flank if s < 0 else reversed(flank))]
                     for z in (-907, -398)])


def knuckle(o, sign, lo, hi):
    # D section. The straight tail reaches into the wall, the nose wraps
    # around the pin but clears the opposite half even between knuckles.
    line = [(422, -13.9), (440, -13.9), (440, 1)]
    line += [(431+9*cos(i*pi/12), 1+9*sin(i*pi/12)) for i in range(1, 13)]
    return sweep(o, [[polar(sign*90, g, z, sign*x) for g, x in line]
                     for z in (lo, hi)])


def barrel(o):
    # Keep the drawing's exact stepped grip, skin, notched flange and ledge.
    stock = r.parts[o.name].piece.add
    def blanks(indices):
        for i in indices:
            spec = D.solid(stock[i])
            for s in (spec[1] if spec[0] == 'join' else [spec]):
                yield build(s, r.parts[o.name].at)
    body, *rest = blanks([*range(10), *range(17, 25)])
    r.swap(o, body)
    r.join(o, *rest)

    # The lower band bridges the socket with a short, shallower arch.
    r.join(o, band(o, -88, 88, -450, -414, lower=True, upper=True),
           band(o, -88, 23.5, -903, -864), band(o, 36.5, 88, -903, -864),
           band(o, 23, 37, -878.5, -864), header(o))
    for a, b in [(-83, -31), (31, 83)]:
        r.join(o, arc(o, a, b, [(436, -868), (455, -868), (451, -864),
                               (443.2, -860), (438, -849), (436, -849)]))

    for sign in (-1, 1):
        r.join(o, web(o, sign*84.6, sign*84.6, -870, -444, 10.6, 462, 1, 87.8),
               web(o, sign*29.2, sign*29.2, -869, -444, 9.8, 462, 1))
    # Each pair of haunches spreads into the band. A shorter tie carries the
    # window header, staying on the far side of the armour post's seat.
    for foot, tip in [(-83, -60.12), (-34, -54.24), (37.5, 54.66), (83, 60.12)]:
        r.join(o, web(o, foot, tip, -868, -446, 10, 460, 6))
    r.join(o, web(o, 26, 3, -605, -446, 12.4, 460, 5))

    for lo, hi in [(-499.4, -420.6), (-719.4, -610.6), (-899.4, -830.6)]:
        r.join(o, knuckle(o, 1, lo, hi))
    for lo, hi in [(-609.4, -500.6), (-829.4, -720.6)]:
        r.join(o, knuckle(o, -1, lo, hi))

    hoop = [(434, -579), (429, -568.3), (421, -565), (406.5, -565),
            (404, -562.5), (404, -537.5), (406.5, -535), (421, -535),
            (429, -531.7), (434, -521)]
    r.join(o, arc(o, -88.3, 88.3, hoop))
    r.join(o, *(upright(o, b) for b in (-86, -60, -37, 37, 60, 86)))
    r.join(o, *blanks([30, 31]))

    def groove(a, b, floor, outside, low, high):
        return arc(o, a, b, [(floor, low), (outside, low), (outside, high), (floor, high)])
    r.cut(o, groove(-84, 84, 459, 469, -439, -425),
          groove(-84, 20, 459, 469, -892, -876), groove(41, 84, 459, 469, -892, -876),
          groove(-27, -22, 457, 468, -617, -609), groove(-8, 27, 457, 468, -617, -609),
          groove(-84, -21, 409.5, 395, -556, -544), groove(-9, 69, 409.5, 395, -556, -544))
    def tidy():
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.dissolve_limit(bm, angle_limit=.006, verts=list(bm.verts),
                                 edges=list(bm.edges))
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()
        o.data.calc_loop_triangles()
        areas = [0.] * len(o.data.polygons)
        for t in o.data.loop_triangles:
            areas[t.polygon_index] += t.area
        bent = [p.index for p, a in zip(o.data.polygons, areas)
                if abs(a-p.area) > 1e-7 + .01*p.area]
        if bent:
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bm.faces.ensure_lookup_table()
            bmesh.ops.triangulate(bm, faces=[bm.faces[i] for i in bent])
            bm.to_mesh(o.data)
            bm.free()
            o.data.update()
    tidy()
    r.holes(o)
    tidy()

    def machined(at, normal):
        x, y, z = (v*1000 for v in at)
        g = hypot(x, y)
        if z >= -400 and g < 439:
            return True
        if z <= -904.9 and (g < 431 or normal.z < -.99):
            return True
        return -873 < z < -617 and 416 < g < 431.5 and abs(degrees(math.atan2(y, x))-60) < 27.7
    r.paint(o, 'K.Steel', machined)


def strip(o, path, bearing=0):
    # Both radii of each fold share a centre. Taper the edges of the strip
    # into its waist before turning the corner.
    def loop(x, z, u, v, width):
        return [polar(bearing-60, a, h, w) for a, h, w in
                [(x,z,-width), (x,z,width), (u,v,width), (u,v,-width)]]
    return sweep(o, (loop(*section) for section in path))


def fold(x, z, outside, inside, start, end, count, width):
    result = []
    for i in range(count+1):
        a = radians(start+(end-start)*i/count)
        result.append((x+outside*cos(a), z+outside*sin(a),
                       x+inside*cos(a), z+inside*sin(a), width))
    return result


def clip(o):
    # Full-width ends, a narrow spring over the wire and a rolled toe.
    path = [(370.45, -512, 373.95, -512, 6),
            (370.45, -511, 373.95, -511, 7),
            (370.45, -509, 373.95, -509, 7),
            (370.45, -507, 373.95, -507, 5),
            (370.45, -494, 373.95, -494, 5)]
    path += fold(373.95, -492.75, 3.75, .25, 180, 90, 4, 7)
    path += [(375, -489, 375, -492.5, 7),
             (376.5, -489, 376.5, -492.5, 5),
             (385.8, -489, 385.8, -492.5, 5)]
    path += fold(386.9, -493.85, 4.85, 1.35, 90, 0, 3, 7)
    path += [(391.75, -495.5, 388.25, -495.5, 5),
             (391.75, -503.8, 388.25, -503.8, 5),
             (391.75, -505, 388.25, -505, 6.5),
             (391.85, -505.6, 388.45, -506.5, 7),
             (392.1, -506.1, 389.1, -507.9, 7),
             (393.8, -508.1, 391.1, -510.35, 5.5)]
    r.swap(o, strip(o, path))
    r.join(o, turned(o, (0, 0, -498.5), (1, 0, 0),
                     [(356.5, 0), (356.5, 3.45), (357.05, 4), (371, 4), (371, 0)], 18))


def clip_nut(o):
    path = [(173, -902.5, 175.5, -902.5, 4.5),
            (173, -903.5, 175.5, -903.5, 5.5),
            (173, -904.5, 175.5, -904.5, 5.5),
            (173, -906, 175.5, -906, 3.4),
            (173, -914, 175.5, -914, 3.4)]
    path += fold(176.25, -917.75, 3.25, .75, 180, 270, 6, 5.5)
    path += [(178, -921, 178, -918.5, 3.4),
             (189, -921, 189, -918.5, 3.4),
             (191.5, -921, 191.5, -918.5, 5.5),
             (194, -921, 194, -918.5, 5.5)]
    r.swap(o, strip(o, path, 45))
    centre = D.solid(r.parts[o.name].piece.add[0])[1][1]
    axis = (0, 0, 1)
    pos = (centre[0]*1000, centre[1]*1000, 0)
    r.join(o, turned(o, pos, axis, [(-921, 0), (-921, 7.5), (-914.9, 7.5),
                                    (-914.2, 6.7), (-914.2, 0)], 6))
    r.cut(o, turned(o, pos, axis, [(-922, 0), (-922, 4), (-914.65, 4),
                                   (-914, 4.65), (-913, 4.65), (-913, 0)], 18))


def armour_post(o):
    # Hexagonal stock is clocked before the post turns to bearing 45.
    head = [(440.3, 14.35), (441, 15), (468.95, 15), (469.8, 14.05)]
    r.swap(o, sweep(o, [[polar(-15, x, -550+g*sin(i*pi/3), g*cos(i*pi/3))
                         for i in range(6)] for x, g in head]))
    r.join(o, turned(o, (0, 0, -550), (sqrt(.5), sqrt(.5), 0),
                     [(412, 0), (412, 7.2), (412.8, 8), (441.5, 8), (441.5, 0)], 24))
    r.holes(o)


def quarter_turn(o):
    r.swap(o, turned(o, (0, 0, 0), (1, 0, 0),
                     [(412, 0), (412, 4), (435.5, 4), (435.5, 7.65),
                      (435.85, 8), (439.15, 8), (439.9, 7.25), (439.9, 0)], 24))
    r.join(o, turned(o, (415, 0, 0), (0, 1, 0),
                     [(-9, 0), (-9, 2.6), (-8.6, 3), (8.6, 3), (9, 2.6), (9, 0)], 16))
    r.cut(o, r.solid('box', .4379, .441, -.0016, .0016, -.010, .010, on=o))


def screw(o):
    x, y, _ = D.solid(r.parts[o.name].piece.add[0])[1]
    pos = (1000*x, 1000*y, 0)
    axis = (0, 0, 1)
    r.swap(o, turned(o, pos, axis, [(-920, 0), (-920, 6.6), (-919.2, 7.5),
                                    (-914.4, 7.5), (-914, 7.05), (-914, 0)], 6))
    # At the mouth the two breaks leave 1.6 mm even at a socket corner.
    r.join(o, turned(o, pos, axis, [(-915, 0), (-915, 5), (-886.35, 5),
                                    (-886, 4.7), (-886, 0)], 24))
    r.cut(o, turned(o, pos, axis, [(-892, 0), (-892, 2.9), (-886.2, 2.9),
                                   (-885.7, 3.4), (-885, 3.4), (-885, 0)], 6))


r.as_drawn(236, 'Hexagonal spacer bearing between shell and armour, threaded at both ends.')
r.as_drawn(240, 'The full stem runs in the cover and the pin locks behind the ledge.')
r.as_drawn(228, 'Fitted flange screw with a hex socket in the shank end.')
r.shape(231, barrel)
r.shape(226, clip)
r.shape(241, clip_nut)
r.shape(236, armour_post)
r.shape(240, quarter_turn)
r.shape(228, screw)
r.finish()
