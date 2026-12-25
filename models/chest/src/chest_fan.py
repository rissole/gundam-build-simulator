"""Intake fan. Dimensions in robot mm, with +Y towards the nose plate."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *
import math


r = Run('chest_fan')
r.relieve(870, 872, 876, 877, '878-A', '879-A')
pitch = 360 / 7
limits = {'CH-870': 2100, 'CH-872': 2200, 'CH-876': 1000,
          'CH-877': 1500, 'CH-878-A': 1700, 'CH-878-B': 600, 'CH-879-A': 1170}


def P(radius, q, y, a=0):
    t = math.radians(q)
    c, s = math.cos(t), math.sin(t)
    return ((1760 + radius*c - a*s) / 1000, y / 1000,
            (14230 + radius*s + a*c) / 1000)


def shell(o, loops, *, closed=False, foil=False):
    """Join corresponding corners only. Keep even very close corners distinct."""
    n = len(loops[0])
    assert all(len(line) == n for line in loops)
    points = [r.local(o, p) for line in loops for p in line]
    faces = []
    end = len(points) - n
    for j in range(0, len(points) if closed else end, n):
        k = (j+n) % len(points)
        for i in range(n):
            h = (i+1) % n
            faces.append((j+i, j+h, k+h, k+i))
    if foil:
        # The circular tip isn't planar. Bridge pressure and suction surfaces
        # across their thickness, all the way to the single leading edge.
        for j in (0, end):
            for i in range(n//2 - 1):
                faces.append((j+i, j+i+1, j+n-2-i, j+n-1-i))
            m = j + n//2
            faces.append((m-1, m, m+1))
    elif not closed:
        faces.extend([tuple(reversed(range(n))), tuple(range(end, end+n))])
    mesh = bpy.data.meshes.new('Fan profile')
    mesh.from_pydata(points, [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    if foil:
        bmesh.ops.triangulate(bm, faces=list(bm.faces), quad_method='FIXED')
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return mesh


def lathe(o, profile, sides=24, solid=False):
    # A blind end finishes with two disks, never a stack of vertices on axis.
    r.swap(o, shell(o, [[P(rad, i*360/sides, y) for i in range(sides)]
                        for y, rad in profile], closed=not solid))


def hull(o, q, corners):
    return build(('hull', [P(rad, q, y, a) for rad, y, a in corners]),
                 r.parts[o.name].at)


def rectangle(y0, y1, half, clip=0):
    if not clip:
        return [(y0, -half), (y1, -half), (y1, half), (y0, half)]
    return [(y0, -half+clip), (y0+clip, -half), (y1-clip, -half),
            (y1, -half+clip), (y1, half-clip), (y1-clip, half),
            (y0+clip, half), (y0, half-clip)]


def radial(o, q, sections):
    return shell(o, [[P(rad, q, y, a) for y, a in line] for rad, line in sections])


def sector(o, q, face, floor, inner, outer, alpha, beta, steps, draft):
    # Both curved edges follow the boss. A convex hull here would bite
    # through the seat on the inner arc. Extend the draft beyond the mouth.
    def line(y, d):
        angles = [2*i/steps - 1 for i in range(steps+1)]
        return ([P(outer-d, q+t*(beta-d*57/outer), y) for t in angles] +
                [P(inner+d, q+t*(alpha-d*57/inner), y) for t in reversed(angles)])
    return shell(o, [line(face-(floor-face)/3, -draft/3), line(floor, draft)])


def finish(o, threshold=19):
    r.holes(o)
    # Mark both lips of every recess and shoulder, leaving the long facets
    # of the 24- and 28-sided turned surfaces smooth.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    for e in bm.edges:
        if e.is_manifold and e.calc_face_angle() > math.radians(threshold):
            e.smooth = False
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    count = sum(len(face.vertices)-2 for face in o.data.polygons)
    target = limits[o.name]*95//100
    print(o.name, count, 'triangles, target', target, 'margin', target-count)


def blade(o):
    r.body(o)
    q = pitch/4
    # Preserve the fitted T, including its 0.3 side and end clearance.
    # The old flat paddle starts at 56.5. Trim on the solid neck below it.
    r.cut(o, radial(o, q, [(rad, rectangle(1620, 1710, 50))
                           for rad in (56.1, 205)]))
    # Skew the table with the chord, so both edges grow out of its top.
    # The underside clears the hub by 0.5 and bites 0.6 into the neck.
    def table(inset):
        return [(y, a+2.25+.34*(y-1666)) for y, a in
                rectangle(1641+inset, 1691.5-inset, 15-inset, 4.2-.5*inset)]
    platform = radial(o, q, [(55.5, table(1)), (57.5, table(0)),
                              (59.5, table(0)), (61.5, table(1))])
    r.join(o, platform)

    def section(rad, angle, chord, thick, camber, blend=0, flat=False):
        t = math.radians(angle)
        c, s = math.cos(t), math.sin(t)
        samples = [(-.5, 2.8), (-.28, .84*thick), (-.02, thick),
                   (.22, .95*thick), (.4, max(3, .72*thick)), (.47, 2.9)]

        def point(x, offset):
            w = x*(chord + 2*blend)
            normal = camber*(.4-4*x*x) + offset
            a = w*c - normal*s
            y = 1666 + w*s + normal*c
            return P(rad if flat else math.sqrt(rad*rad-a*a), q, y, a)

        return ([point(x, h/2+blend) for x, h in samples] + [point(.5, .2)] +
                [point(x, -h/2-blend) for x, h in reversed(samples)])

    # Bury a planar root in the table. The two extra stations roll the
    # thickened root down to the free blade without a crease across the nose.
    lines = [section(59, 46, 44, 7, 5, 2.4, True),
             section(62.8, 45, 45, 6.9, 5, .55, True),
             section(65.5, 44.4, 45.7, 6.8, 5, 0, True)]
    lines.extend(section(*spec) for spec in [
        (72, 43, 47, 6.6, 5), (100, 38.5, 51, 6, 4.6),
        (130, 34.5, 54, 5.4, 4), (160, 31, 55, 4.8, 3.4),
        (184, 28.5, 52, 4.3, 3), (190.5, 28, 46, 3.8, 2.4)])
    r.join(o, shell(o, lines, foil=True))
    finish(o, 28)


def motor_case(o):
    r.body(o)
    # One casting from the cap seat to the front web and back down the
    # inside of the bearing cup. The two bearing shoulders stay square.
    lathe(o, [(1480, 64), (1596, 64), (1600, 60), (1600, 11.5),
              (1588, 11.5), (1588, 21.1), (1572, 21.1), (1572, 26),
              (1588, 26), (1588, 54.6), (1480, 54.6)])
    for axis in range(0, 360, 90):
        for off in (-22.4, -10.8, 0, 10.8, 22.4):
            # Flared channels leave the full wall behind all four arm feet.
            # Clip the ends on the central group of fins.
            clip = 1.6 if abs(off) < 20 else 0
            r.cut(o, radial(o, axis+off, [
                (59, rectangle(1490, 1588, 2.6, clip)),
                (68, rectangle(1490, 1588, 4, clip*1.5))]))
        r.cut(o, sector(o, axis+45, 1600, 1594, 30, 55, 33, 38, 4, 1.5))
    finish(o)


def core(o):
    r.body(o)
    # Continuous rolled lands at either end, with three recessed seams.
    line = [(1505, 53.2), (1506.2, 54.3)]
    for y in (1519, 1533, 1547):
        line.extend([(y, 54.3), (y+1, 52.6), (y+3, 52.6), (y+4, 54.3)])
    line.extend([(1563.8, 54.3), (1565, 53.2), (1565, 45), (1505, 45)])
    lathe(o, line)
    for q in range(0, 360, 60):
        # Straight-sided winding posts. The six copper bobbins slide on
        # from the bore, so there can be neither pole shoes nor raised tips.
        r.join(o, radial(o, q, [(rad, rectangle(1512, 1558, 6))
                                for rad in (34.5, 46.2)]))
        r.cut(o, radial(o, q+30, [(51.5, rectangle(1513, 1557, 1.2)),
                                   (56, rectangle(1513, 1557, 3.5))]))
        # Through scallops expose the coil returns between poles. Even
        # under a weld groove the back iron remains 4.5 mm thick.
        r.cut(o, radial(o, q+30, [(41, rectangle(1502, 1568, 9.5)),
                                   (47, rectangle(1502, 1568, 4.5))]))
    finish(o)


def drum(o):
    r.body(o)
    # Mirror the dished ends about the rotor mid-plane. The annulus at
    # the shaft is wide enough for the key and the spring ring together.
    end = [(1507, 10.2), (1507, 17), (1516, 17.8), (1516, 26),
           (1507, 26.8), (1507, 31.8), (1508.2, 33)]
    lathe(o, end + [(3070-y, rad) for y, rad in reversed(end)])
    for i in range(8):
        r.cut(o, radial(o, 22.5 + i*45, [(rad, rectangle(1504, 1566, 1.7))
                                          for rad in (28.5, 36)]))
    finish(o)
    r.paint(o, 'K.Steel', lambda at, n: math.hypot(at.x-1.76, at.z-14.23) < .0287)


def cap(o):
    r.body(o)
    # Solid web behind the bearing, with a raised annulus on the outside.
    # The wire boss sits between the two shorter webs at the bottom.
    lathe(o, [(1470, 22), (1465.5, 22), (1465.5, 28), (1470, 28),
              (1470, 64), (1479.8, 64), (1479.8, 26), (1491.4, 26),
              (1496, 23.8), (1496, 21.1), (1479.8, 21.1)], solid=True)
    for q in (0, 90, 180, 270):
        r.cut(o, radial(o, q, [(rad, rectangle(1467, 1474.5, 17))
                               for rad in (58.5, 68)]))
    for q in (0, 90, 180):
        r.cut(o, sector(o, q, 1470, 1475, 30.5, 55.5, 28, 28, 4, 1.2))
    for q in (247, 293):
        r.cut(o, sector(o, q, 1470, 1475, 30.5, 55.5, 9, 13, 2, 1))
    finish(o)


def hub(o):
    r.body(o)
    lathe(o, [(1637, 10.2), (1637, 18), (1647, 18), (1647, 32),
              (1637, 32), (1637, 55), (1693, 55), (1693, 26.8),
              (1688, 26.8), (1688, 18.2), (1693, 18.2), (1693, 10.2)], 28)
    for i in range(7):
        q = (i+.75)*pitch
        r.join(o, radial(o, q, [(rad, rectangle(1640, 1649, 1.8))
                                for rad in (16.5, 33.5)]))
        # The wide corner of a T slot projects to (46.37, 8.12) in this
        # frame. Keep the pocket floor outboard of it, above the undercut.
        r.cut(o, radial(o, q, [(49, rectangle(1648, 1682, 7.3, 2.5)),
                               (58, rectangle(1645, 1685, 11.35, 4))]))
    finish(o)


def arm(o):
    r.body(o)
    q = 45
    # Forge the eye, shank and foot together. The eye follows the rubber
    # pad, but the waist clears the sweep of the guard behind it.
    half = [(71, 11.5), (78, 10.8), (84, 9), (100, 6.4), (140, 5.6),
            (168, 9), (174, 10.25), (178, 10.95), (181, 11),
            (183, 10.8), (185.5, 9.7), (187.7, 8.1), (189.5, 6),
            (191.1, 4.3), (192.2, 2.4), (193, .2)]
    line = half + [(rad, -a) for rad, a in reversed(half)]
    shank = shell(o, [[P(rad, q, y, a) for rad, a in line] for y in (1582, 1594)])
    r.swap(o, shank)
    r.join(o, radial(o, q, [(rad, rectangle(1545, 1594, 13))
                             for rad in (64.2, 72)]))
    for side in (-1, 1):
        r.join(o, hull(o, q, [(rad, y, side*a) for a in (9.3, 12.4)
                               for rad, y in ((71, 1549), (72.5, 1549),
                                              (79.5, 1583), (71, 1583))]))
    r.join(o, hull(o, q, [(rad, y, a) for rad, high in
                           ((82, 1602), (112, 1602), (143, 1595))
                           for y, w in ((1592, 3.3), (high, 1.8))
                           for a in (-w, w)]))
    # Broad shallow recess on the foot, with a full pad under the screw.
    r.cut(o, radial(o, q, [(69.5, rectangle(1569, 1579.5, 6.5, 2)),
                           (74.5, rectangle(1567, 1581.5, 8.5, 3))]))
    # Leave 2.5 mm of rail either side at the narrowest station.
    r.cut(o, shell(o, [[P(rad, q, y, a) for rad, a in rectangle(lo, hi, w, chip)]
                       for y, lo, hi, w, chip in [(1580, 91.4, 160.6, 3.55, 2.25),
                                                  (1586, 93.2, 158.8, 2.2, 1.5)]]))
    broken(o, .0015)
    finish(o)


r.shape('878-B', blade)
r.shape(872, motor_case)
r.shape(870, core)
r.shape(876, drum)
r.shape(877, cap)
r.shape('878-A', hub)
r.shape('879-A', arm)
r.finish(budgets={key: value for key, value in limits.items() if key != 'CH-879-A'})
