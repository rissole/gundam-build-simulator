"""Run 15. Dimensions are in mm in the closed door's frame."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *


budget = {
    '892-A': 2080, '892-B': 1960, '892-C': 1990,
    '893-A': 990, '893-B': 1020, '893-C': 680,
    '881-A': 2150, '881-B': 990, '881-C': 960, '881-D': 1020,
    '884': 1110, '895-A': 2200, '895-B': 760,
}
r = Run('chest_hatch', only=['CH-' + code for code in budget])
r.relieve('892-A', '892-B', '892-C', '893-A', '893-C', '884', '895-A')


def H(x, s, t):
    return (x / 1000, (2120 - .069756*s + .99756*t) / 1000,
            (14600 - .99756*s - .069756*t) / 1000)


def hull(o, points):
    return build(('hull', [H(*p) for p in points]), r.parts[o.name].at)


def rows(o, contours):
    return hull(o, [(x, s, t) for line, t in contours for x, s in line])


def across(o, line, x0, x1):
    return hull(o, [(x, s, t) for x in (x0, x1) for s, t in line])


def rect(a, b, c, d, clip=0):
    corners = [(a, c), (b, c), (b, d), (a, d)]
    return clipped(corners, clip) if clip else corners


def fillet(line, radius):
    # Subdivide each turn by at most 15 degrees. Flat tangents between arcs.
    out = []
    for i, p in enumerate(line):
        x, y = p
        prev, nxt = line[i-1], line[(i+1) % len(line)]
        a = math.atan2(x-prev[0], prev[1]-y)
        b = math.atan2(nxt[0]-x, y-nxt[1])
        sweep = (b-a) % math.tau
        n = max(1, math.ceil(sweep / rad(15) - 1e-6))
        reach = radius / math.cos(sweep/2)
        cx = x + reach * math.cos(a+sweep/2)
        cy = y + reach * math.sin(a+sweep/2)
        for j in range(n+1):
            angle = a + sweep*j/n
            out.append((cx - radius*math.cos(angle), cy - radius*math.sin(angle)))
    return out


def pad(o, line, t, out, height, slope, bite=3):
    r.join(o, rows(o, [(line, t-out*bite), (line, t),
                        (inset(line, slope), t+out*height)]))


def bay(o, line, t, out, depth, slope):
    # One taper from 1 mm outside: a ring exactly in the face can leave a
    # film of no thickness over the pocket, as it did on 895-A.
    r.cut(o, rows(o, [(line, t+out), (inset(line, slope), t-out*depth)]))


def cheeks(o, x0, x1, line, depth, slope):
    floor = inset(line, slope)
    for x, sign in ((x0, -1), (x1, 1)):
        r.cut(o, hull(o, [(x+d, s, t) for section, d in
                          ((line, sign*5), (line, 0), (floor, -sign*depth))
                          for s, t in section]))


def finish_part(o, tidy=False):
    r.holes(o)
    if tidy:
        # Two overlapping drills at each foot can subdivide the same
        # straight bore wall. Drop only redundant coplanar subdivisions.
        clean = bmesh.new()
        clean.from_mesh(o.data)
        bmesh.ops.dissolve_limit(clean, angle_limit=1e-4, verts=clean.verts,
                                 edges=clean.edges, delimit={'MATERIAL'})
        m = bpy.data.meshes.new('clean')
        clean.to_mesh(m)
        clean.free()
        if is_closed(m) and not folded(m) and triangles(m) < triangles(o.data):
            r.swap(o, m)
        else:
            bpy.data.meshes.remove(m)
    # Leave the generators of turned surfaces smooth. Split shading at both
    # edges of a draft, including the concave edges at the roots of the ribs.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for edge in bm.edges:
        if edge.is_manifold and edge.calc_face_angle(0) > rad(16):
            edge.smooth = False
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    count = triangles(o.data)
    limit = budget[o.name[3:]] * 95 // 100
    print(f'    {o.name}  {count} triangles, target <= {limit}')


def fold(o, sign, lo, hi, stations):
    # A shallow step follows the rake of the return, well short of its ends.
    ridge = rect(525, 575, lo, hi, 18)
    r.join(o, hull(o, [(sign*x, s, 150-.7*(x-500)+h)
                       for section, h in ((ridge, -3), (ridge, 0), (inset(ridge, 8), 5))
                       for x, s in section]))
    gussets(o, sign, stations)


def gussets(o, sign, stations):
    for s in stations:
        r.join(o, hull(o, [(sign*x, s+d, t) for d in (-4, 4)
                           for x, t in ((590, 20), (590, 80), (546, 111), (546, 104))]))


def welds(o, stations):
    # Short fillet welds overlap the web and the inside of the sloping skin.
    for sign in (-1, 1):
        for s in stations:
            for hand in (-1, 1):
                r.join(o, hull(o, [(sign*x, s+hand*d, 138-.7*(x-500)+h)
                                   for x in (555, 580)
                                   for d, h in ((2, 2), (10, 2), (2, -6))]))


def armour(o, fields, bays, ends, stations):
    r.body(o)
    for a, b in fields:
        pad(o, fillet(rect(-455, 455, a, b, 50), 34), 150, 1, 9, 14)
    for sign in (-1, 1):
        fold(o, sign, *ends, stations)
        for a, b in bays:
            x0, x1 = sorted((sign*25, sign*430))
            bay(o, fillet(rect(x0, x1, a, b), 30), 138, -1, 9, 10)
    broken(o, .004)
    welds(o, stations)
    finish_part(o)


def draft(o, line, sections, place, operation):
    # Offset each vertex along its interior bisector. Keep the same starting
    # corner and winding on every ring, including the ring inside the skin.
    offsets = []
    for i, (x, y) in enumerate(line):
        ax, ay = line[i-1]
        bx, by = line[(i+1) % len(line)]
        a, b = math.hypot(x-ax, y-ay), math.hypot(bx-x, by-y)
        u, v = (ay-y)/a, (x-ax)/a
        w, z = (y-by)/b, (bx-x)/b
        k = 1 + u*w + v*z
        offsets.append(((u+w)/k, (v+z)/k))
    tool = rings(r, o, [[(x+d*u, y+d*v, h)
                         for (x, y), (u, v) in zip(line, offsets)]
                        for d, h in sections], place)
    boolean(o.data, [tool], operation, solvers=('EXACT',))


def stamped_armour(o, fields, bays, ends, stations):
    r.body(o)
    for sign in (-1, 1):
        gussets(o, sign, stations)
    broken(o, .004)
    welds(o, stations)

    # Carry the draft straight through the skin instead of putting a
    # second loop of vertices on the face being cut. The side step bites
    # 4 mm in t (3.28 normal to the fold) and leaves the fold intact.
    for sign in (-1, 1):
        def rake(x, s, h):
            return H(sign*x, s, 150-.7*(x-500)+h)
        draft(o, rect(525, 575, *ends, 18), [(-6.4, -4), (8, 5)], rake, 'UNION')

    for a, b in fields:
        draft(o, fillet(rect(-455, 455, a, b, 50), 34),
              [(-14/3, 147), (14, 159)], H, 'UNION')
    for a, b in bays:
        for x0, x1 in ((-430, -25), (25, 430)):
            # Wide lip to the mill cut, then the steeper wall. Even the
            # deepest part of the floor is under the raised front field.
            draft(o, fillet(rect(x0, x1, a, b), 30),
                  [(-9, 134), (4.5, 140), (10, 147)], H, 'DIFFERENCE')
    finish_part(o)


def middle(o):
    stamped_armour(o, [(645, 862), (898, 1115)], [(735, 850), (910, 1025)],
                   (650, 1110), (760, 1000))


def upper(o):
    armour(o, [(330, 560)], [(390, 510)], (175, 555), (200, 330, 470))


def lower(o):
    stamped_armour(o, [(1200, 1440)], [(1255, 1385)], (1205, 1590), (1250, 1400, 1550))


def back_plate(o):
    r.body(o)
    # Keep each drawn recess inside a pressing. Full thickness across the
    # two horizontal channels, at the edge seal and beside the wire hole.
    panels = [(152, 680), (720, 1200), (1240, 1540)]
    windows = [(195, 330), (390, 510), (570, 665), (735, 870),
               (895, 1025), (1095, 1185), (1255, 1385), (1455, 1525)]
    for sign in (-1, 1):
        for a, b in panels:
            x0, x1 = sorted((sign*22, sign*478))
            pad(o, rect(x0, x1, a, b, 45), 4.5, -1, 7, 10)
    broken(o, .002)
    # The windows face the armour, which hides them: their mouths stay sharp.
    for sign in (-1, 1):
        for a, b in windows:
            x0, x1 = sorted((sign*45, sign*450))
            bay(o, rect(x0, x1, a, b, 30), 13.8, 1, 6, 4)
    finish_part(o)


def hook(o):
    r.body(o)
    # The two cuts are limited to the heel and leading edge. Keep both
    # striker faces, and leave the entire hub width for the return spring.
    r.cut(o, across(o, [(1600, -1), (1632, -1), (1605, 24), (1600, 24)], 280, 320))
    r.cut(o, across(o, [(1610, -90), (1646, -90), (1631, -68), (1610, -68)], 280, 320))
    r.join(o, across(o, [(1640, 20), (1658, 20), (1650, 48), (1640, 48)], 292, 308))
    # Long diagonal at the toe leaves a flange parallel to the nose cut.
    line = rect(1637, 1653, -77, 8, [7, 4, 4, 4])
    cheeks(o, 286.5, 313.5, line, 5, 2.5)
    broken(o, .0015)
    finish_part(o)


def handle_arm(o):
    r.body(o)
    r.join(o, across(o, [(1552, 53), (1570, 53), (1552, 72)], 165, 175))
    # The flare is confined to the outer side of the upright. The inner
    # side has to slide past the flat end of the inside lever at t=40.
    r.join(o, hull(o, [(170+sign*w, s, t) for s, w in ((1590, 6), (1609, 13))
                       for t in (42, 52) for sign in (-1, 1)]))
    cheeks(o, 163, 177, rect(1550, 1571, 38, 48, 4), 4, 1.5)
    # Shallow cheeks on the drilled limb retain 2.5 mm over the M6 bore.
    cheeks(o, 163, 177, rect(1540, 1550, 65, 99, 3), 1.5, 1.5)
    broken(o, .001)
    finish_part(o)


def inside_lever(o):
    r.body(o)
    # Stop the grooves before both the knob socket and the shaft boss.
    # Keep the full 14 mm envelope on the sweep past the hook.
    cheeks(o, -7, 7, fillet(rect(1598, 1608, -50, 24), 3), 3, 1.5)
    broken(o, .001)
    finish_part(o)


def spring_pocket(o):
    # Return the left edge round the blind spring socket at s=1625,
    # t=64. Its end is x=467, the nearest point on the floor is x=473.
    def outline(d):
        return [(468+d, 1601+d), (486-d, 1601+d), (493-d, 1608+d),
                (493-d, 1642-d), (486-d, 1649-d), (468+d, 1649-d),
                (461+d, 1642-d), (461+d, 1633+d), (466+d, 1633+d),
                (470+d, 1629+d), (470+d, 1621-d), (466+d, 1617-d),
                (461+d, 1617-d), (461+d, 1608+d)]
    r.cut(o, rings(r, o, [[(x, s, t) for x, s in outline(d)]
                          for d, t in ((3, 64), (0, 72), (0, 78))], H))


def shaft_block(o):
    r.body(o)
    # Break the four corners of the bearing outline all the way across X.
    # The counterbore and both M12 spot faces share the same flat land.
    for s, ds in ((1583, 1), (1667, -1)):
        for t, dt in ((16, 1), (72, -1)):
            r.cut(o, across(o, [(s-4*ds, t-4*dt), (s+11*ds, t-4*dt),
                                 (s-4*ds, t+11*dt)], 450, 505))
        # 13 to the fixing axis less 6 for the drill and 4 for the dish.
        rim = rect(463, 491, 31, 57, 6)
        r.cut(o, hull(o, [(x, s+ds*d, t) for line, d in
                          ((rim, -4), (rim, 0), (inset(rim, 3), 4)) for x, t in line]))
    bay(o, fillet(rect(461, 493, 1601, 1649), 9), 16, -1, 8, 3)
    spring_pocket(o)
    broken(o, .002)
    finish_part(o)


def tray(o):
    r.body(o)
    # The lip laps 3 mm into the rim. The mouth is opened only through the
    # lip, leaving the original deep draw and the armour seat behind it.
    pad(o, rect(-242, 242, 172, 279, 14), 155, 1, 3, 3)
    opening = rect(-223, 223, 187, 263, 6)
    r.cut(o, rows(o, [(opening, 151), (opening, 164)]))
    # Break the rolled rim now. The swages below have their own sloping
    # shoulders and need no second bevel around the edge of each land.
    broken(o, .0015)
    for sign in (-1, 1):
        x0, x1 = sorted((sign*140, sign*200))
        # The slots run to s=256.5. Carry the flat beyond the end of
        # each slot, including the 2 mm draft at the foot of the pad.
        pad(o, rect(x0, x1, 193, 261, 10), 88.5, 1, 3, 2, bite=2)
    # Maintain the original 3 mm sheet through the offset in the floor.
    pad(o, rect(-134, 66, 200, 250, 12), 88.5, 1, 3, 3, bite=2)
    bay(o, rect(-130, 62, 204, 246, 10), 85.5, -1, 3, 3)
    finish_part(o, tidy=True)


def lathe(o, profile, place, sides=24, phase=0):
    # Each row is one complete parallel. The two end caps close the
    # profile on the axis. rings recalculates outward normals as a shell.
    angles = [phase + math.tau*j/sides for j in range(sides)]
    return rings(r, o, [[(z, radius*math.cos(a), radius*math.sin(a)) for a in angles]
                        for z, radius in profile], place)


def along_x(o, s, t, half, sides=24, phase=0):
    profile = [(-x, radius) for x, radius in reversed(half)] + half
    r.swap(o, lathe(o, profile, lambda x, u, v: H(x, s+u, t+v), sides, phase))


def grip(o):
    r.body(o)
    # Three grip lands, a pair of raised rings and full-diameter ends
    # across the two foot screws. 16 parallels, 700 triangles before drills.
    # A vertex on -t keeps both adjacent generators outside the 3 mm drill.
    along_x(o, 225, 120.5, [(34, 8.9), (37, 11.2), (43, 11.2), (46, 8.9),
                            (128, 8.9), (131, 11.2), (198.5, 11.2), (200, 9.7)],
            sides=22, phase=-math.pi/2)
    finish_part(o, tidy=True)


def bar_foot(o):
    r.body(o)
    for x, dx in ((150, 1), (190, -1)):
        for s, ds in ((200, 1), (256, -1)):
            # Clip 6 mm. The seat reaches to about 7.5 mm from the
            # square corner measured along the two edges together.
            corner = [(x-3*dx, s-3*ds), (x+9*dx, s-3*ds), (x-3*dx, s+9*ds)]
            r.cut(o, rows(o, [(corner, 76), (corner, 89)]))
    # Run the small end of the cone into the stem to avoid a thin ledge.
    # The wide end finishes inside the plate, short of its flat seat.
    cone = [(65.3, 7.6 - 1.5*5.4/13), (79.8, 13), (81, 13)]
    r.join(o, lathe(o, cone, lambda t, u, v: H(170+u, 225+v, t)))
    broken(o, .0005)
    finish_part(o)


def shaft(o):
    r.body(o)
    # Keep full diameter across the five cross pins and both bushes.
    # 28 parallels, 1340 triangles before the five pin holes.
    along_x(o, 1625, 45, [(19, 9), (22, 7), (148, 7), (151, 9),
                          (189, 9), (192, 7), (277, 7), (280, 9),
                          (320, 9), (323, 7), (430, 7), (433, 9),
                          (476.5, 9), (477.5, 8)])
    finish_part(o)


def knob(o):
    r.body(o)
    # Crown towards the pilot. The groove bottoms at 11.8 and ends clear
    # of the lever seat, whose flat starts at t=-62.2.
    profile = [(-83.6, 3.4), (-82.5, 6.6), (-80.5, 9.4), (-77.7, 11.6),
               (-74.1, 13), (-73, 11.8), (-67, 11.8), (-65.9, 12.9),
               (-63.25, 11.69), (-60.45, 9.55), (-58.3, 6.75), (-57, 3.5)]
    r.swap(o, lathe(o, profile, lambda t, u, v: H(u, 1603+v, t)))
    finish_part(o)


r.shape('892-B', middle)
r.shape('892-A', upper)
r.shape('892-C', lower)
r.shape('895-A', back_plate)
r.shape('881-B', hook)
r.shape('881-D', handle_arm)
r.shape('881-C', inside_lever)
r.shape('884', shaft_block)
r.shape('893-A', tray)
r.shape('893-B', grip)
r.shape('893-C', bar_foot)
r.shape('881-A', shaft)
r.shape('895-B', knob)

r.finish(budgets={'CH-893-C': 680, 'CH-881-A': 2150, 'CH-895-B': 760},
         grow={'CH-892-A': .024, 'CH-892-B': .024, 'CH-892-C': .024})
