"""Chest, first-stage turned parts. Section coordinates and stations in mm."""
import sys
from math import atan2, cos, sin, pi, hypot
sys.path.insert(0, 'models/chest/src')
from chest import *


r = Run('chest_round_01')
TAU = 2 * pi


def local(o, p):
    return r.local(o, tuple(a / 1000 for a in p))


def install(o, points, faces):
    mesh = bpy.data.meshes.new('formed')
    mesh.from_pydata([local(o, p) for p in points], [], faces)
    mesh.update()
    r.swap(o, mesh)


def finish_edges(o, budget, angle=17):
    # Preserve the arrises after the drills as well as on the turned blank.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    for edge in bm.edges:
        if edge.is_manifold:
            a, b = edge.verts
            # Shallow compression grooves and thread roots also get a
            # crisp edge where the tool changes direction.
            ring = angle == 17 and abs(a.co.z-b.co.z) < 1e-7
            edge.smooth = edge.calc_face_angle() < (1 if ring else angle)*pi/180
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    count = sum(len(p.vertices) - 2 for p in o.data.polygons)
    assert 100 * count <= 95 * budget, (count, budget)


def circle(n, radius, phase=0):
    return [(radius * cos(phase + TAU*i/n), radius * sin(phase + TAU*i/n))
            for i in range(n)]


def register(o, centre, radius, n):
    # Use the angular datum of the original polygon, including reversed axes.
    x, y, _ = local(o, centre)
    bearings = []
    for v in o.data.vertices:
        u, w = (v.co.x - x)*1000, (v.co.y - y)*1000
        if abs(hypot(u, w) - radius) < .01:
            bearings.append(atan2(w, u))
    a = min(bearings, key=abs)
    a -= round(a*n/TAU)*TAU/n
    return 0 if abs(a) < .0001 else a


def flats(n, radius, half):
    return [(max(-half, min(half, x)), y) for x, y in circle(n, radius)]


def turn(o, centre, n, section, hollow=False, phase=0):
    """Walk up the outside and back down the bore. Only planar lands
    change sample count. Split twisted transitions to the wrench flats."""
    x, y, base = centre
    points, faces, loops = [], [], []
    for z, size in section:
        line = size if isinstance(size, list) else circle(n, size, phase)
        loops.append(list(range(len(points), len(points) + len(line))))
        points.extend((x+u, y+v, base+z) for u, v in line)
    for i in range(len(loops) if hollow else len(loops)-1):
        j = (i+1) % len(loops)
        a, b = loops[i], loops[j]
        if section[i][0] == section[j][0]:
            # Two planar half-annuli. Keep the seams away from the M8 drill.
            def halves(loop):
                k = len(loop)//4
                line = loop[k:] + loop[:k+1]
                h = len(loop)//2
                return line[:h+1], line[h:]
            for side, other in zip(halves(a), halves(b)):
                faces.append(side + other[::-1])
            continue
        assert len(a) == len(b)
        custom = isinstance(section[i][1], list) or isinstance(section[j][1], list)
        for k in range(len(a)):
            u, v, w, t = a[k-1], a[k], b[k], b[k-1]
            if custom:
                faces.extend([(u, v, w), (u, w, t)])
            else:
                faces.append((u, v, w, t))
    if not hollow:
        faces.extend([loops[0][::-1], loops[-1]])
    install(o, points, faces)


def tie_rod(o):
    # Three broad thread crests, then a full-diameter bearing length.
    # CH-107 bears between 25.8 and 77.2. The nut bears 25.8 from the top.
    def thread(length, root):
        path = [(0, root), (2.2, 18)]
        for z in (5, 11, 17):
            path.extend([(z, 18), (z+1.6, root), (z+3.2, 18)])
        return path + [(length, 18), (length+3, 14.3),
                       (length+8, 14.3), (length+11, 15.25)]

    grip = flats(24, 18, 13.7)
    profile = thread(101, 16.2) + [(845, 15.25), (861, 18), (868, grip),
                             (927, grip), (934, 18), (947, 15.25)]
    # Keep the full nut and washer stack on the shallow upper thread.
    profile += [(1030-z, rad) for z, rad in reversed(thread(57, 17.7))]
    c = (1200, -960, 11300)
    turn(o, c, 24, profile, phase=register(o, c, 18, 24))
    finish_edges(o, 2000)


def lifting_post(o):
    # The cross drill passes through an uninterrupted 36 mm journal.
    # Keep the 200 mm stem and the whole underside of the forged flange.
    c = (1150, 650, 14700)
    datum = register(o, c, 18, 24)
    stem = circle(24, 18, datum)
    jaw = flats(32, 61, 49)
    turn(o, c, 32, [
        (0, circle(24, 16, datum)), (2, stem), (200, stem),
        (200, 80), (230, 80), (235, 75), (235, 71),
        (237, 67), (242, 63), (250, 61),
        (263, 61), (274, jaw), (338, jaw), (349, 61),
        (364, 61), (391, 53), (413, 51), (570, 51),
        (592, 53), (609, 58), (622, 68), (628, 76),
        # Flat and whole on top: the crane's magnet stands there.
        (633, 80), (694, 80), (698, 77), (704, 77), (708, 80),
        (725, 80), (730, 75)])
    r.holes(o)
    finish_edges(o, 2230)


def slotted_nut(o):
    c = (1150, 650, 14725)
    bore = circle(20, 18, register(o, c, 18, 20))
    # Index the slot across a facet. Its cheeks clear both corners of
    # that facet, even at the larger diameter. Leave the washer end solid.
    turn(o, c, 24, [(0, 24), (1.5, 25.5), (28.75, 25.5), (29, 25.25),
                    (29, bore), (0, bore)], hollow=True, phase=pi/24)
    for lo, hi in [(-30, -21.5), (21.5, 30)]:
        for a, b, d, e in [(lo, hi, -4.7, 4.7), (-4.7, 4.7, lo, hi)]:
            r.cut(o, r.solid('box', (1150+a)/1000, (1150+b)/1000,
                             (650+d)/1000, (650+e)/1000, 14.722, 14.742, on=o))
    finish_edges(o, 420)


def ring_nut(o):
    # Six hook seats on the driving band. Each pair of short radial
    # cheeks is part of the outline, with no coincident slot corners.
    outline = []
    for i in range(42):
        a = TAU*i/42
        outline.append((195*cos(a), 195*sin(a)))
        if i % 7 == 3:
            for t in (a+.018, a+TAU/42-.018):
                outline.append((190.5*cos(t), 190.5*sin(t)))
    c = (0, 0, 14925)
    bore = circle(48, 150, register(o, c, 150, 48))
    # The face groove ends at R161.5, leaving 10.5 to the screw axis.
    turn(o, c, 32, [
        (0, 179), (3, 182), (8, 182), (8, outline), (35, outline),
        (35, bore), (0, bore), (0, 154.5), (3, 158), (0, 161.5)
    ], hollow=True)
    r.holes(o)
    finish_edges(o, 930)


def centre_bolt(o):
    # Project the head onto six wrench faces. The very corners stop
    # short of the theoretical hex tips, leaving six small corner flats.
    def head(scale):
        line = []
        for i in range(6):
            a = i*TAU/6
            for y in (-8, 8):
                line.append((scale*(17*cos(a)-y*sin(a)),
                             scale*(17*sin(a)+y*cos(a))))
        return line

    profile = [(0, 10.2), (1.8, 12)]
    for z in (4, 9, 14):
        profile.extend([(z, 12), (z+1.25, 11.7), (z+2.5, 12)])
    profile += [(22, 12), (22, 14), (40, 14), (40, 20), (41.6, 20),
                (41.6, head(1)), (45.1, head(1)), (46, head(.949))]
    c = (820, -300, 12408)
    turn(o, c, 24, profile, phase=register(o, c, 12, 24))
    finish_edges(o, 900)


def cable_ring(o):
    # Leave both cylinders unchanged through the plate. Roll the edge
    # of the free lip outwards between the two R64 bearing planes.
    c = (800, 0, 11376)
    turn(o, c, 28, [
        (0, 56), (24, 56), (24, 64), (25.5, 66), (27, 66.4),
        (28.5, 66), (30, 64), (30, 45.4), (27, 45), (0, 45)
    ], hollow=True, phase=register(o, c, 56, 28))
    finish_edges(o, 600)


def bore_bush(o):
    # The spoke grips the whole OD. Put the large radius change on the
    # free cable entrance, with a shallow groove in the pressed diameter.
    c = (0, 0, 15555)
    turn(o, c, 28, [(0, 62), (13, 62), (16, 61.5), (25, 62),
                    (25, 56), (18, 49), (0, 48)], hollow=True,
         phase=register(o, c, 62, 28))
    finish_edges(o, 420)


def rubber_pad(o):
    # Entire OD inside the skirt. Leave the ID and both loaded annuli
    # intact. The exposed band at the bottom belongs to the steel backing.
    c = (820, -300, 12410)
    turn(o, c, 24, [(0, 40), (1.8, 40), (2.2, 39.6), (3.1, 40),
                    (5.9, 39.45), (9.3, 40), (9.3, 21), (0, 21)],
         hollow=True, phase=register(o, c, 40, 24))
    r.paint(o, 'K.Steel', lambda at, normal: at[2] < 12.41181)
    finish_edges(o, 420)


def dust_skirt(o):
    # Two outward convolutions on the continuous dust seal. The root
    # clears the pad by 0.2 and retains 1.9 radial stock before faceting.
    c = (820, -300, 12410)
    turn(o, c, 24, [(0, 42.5), (9, 43.55), (13, 42.1), (15, 42.1),
                    (19, 43.55), (28, 42.5), (28, 40.2), (0, 40.2)],
         hollow=True, phase=register(o, c, 40.2, 24))
    finish_edges(o, 420)


def extrusion(o, line, y0, y1, z0):
    # CCW as drawn on the X,Z plane, hence the first cap faces -Y.
    n = len(line)
    pts = [(x, y, z0+z) for y in (y0, y1) for x, z in line]
    faces = [list(range(n)), list(reversed(range(n, 2*n)))]
    for i in range(n):
        j = (i+1) % n
        faces.append((i, i+n, j+n, j))
    install(o, pts, faces)


def gap_strip(o):
    # Both sides are used across the four placements. Keep the entire
    # 700..703 squeeze against CH-136 and flute the unconfined crown.
    extrusion(o, [(691, 0), (703, 0), (703, 28), (698.5, 28),
                  (696.7, 25.5), (693, 25.5), (691, 26.5)],
              -490, 290, 12372)
    finish_edges(o, 420)


def cable_tray(o):
    # The blocked-out floor, the cheeks and the grip under both M6 heads
    # all measure 5. Tighten the lower bends to keep the bearing face.
    def bend(cx, cz, radius, a, b, steps):
        return [(cx+radius*cos(t), cz+radius*sin(t))
                for t in (a+(b-a)*i/steps for i in range(steps+1))]

    side = (bend(44.5, 5.5, 5.5, -pi/2, 0, 6)
            + bend(43, 14, 7, 0, pi, 12)
            + [(36, 12), (41, 12)]
            + bend(43, 14, 2, pi, 0, 12)
            + bend(44.5, 5.5, .5, 0, -pi/2, 3)
            + [(26, 5), (22, 8.5), (18, 8.5), (14, 5)])
    extrusion(o, side + [(-x, z) for x, z in reversed(side)],
              -640, -250, 14875)

    # The underside sits directly on CH-363. Punch the free upright
    # cheeks so ties can still be threaded after the tray is screwed down.
    # The two runners keep the cable bundle off the screw heads.
    slot = (bend(-550, 14885, 2, pi/2, 3*pi/2, 12)
            + bend(-350, 14885, 2, -pi/2, pi/2, 12))
    for lo, hi in [(-.053, -.043), (.043, .053)]:
        r.cut(o, r.solid('prism', [(u/1000, v/1000) for u, v in slot],
                         'x', lo, hi, on=o))
    r.holes(o)
    finish_edges(o, 960)


coil_budgets = {'CH-306': 830, 'CH-311': 1230}


def spring(o, origin, axis, length, radius, diameter, turns, budget):
    # Twelve chords per turn, octagonal wire and two closed caps:
    # 4*12*16+12 = 780 triangles, 6*12*16+12 = 1164 triangles.
    wire = diameter/2
    count = 12*turns
    step = TAU/12
    # Grind three quarters of each end turn. Close the first turn to
    # just over one wire diameter, then use the remaining axial length
    # for the active turns. Mirror the lead to land square at both ends.
    lead = [wire*(.23 + .045*i) for i in range(10)]
    lead.extend(wire*f for f in (1.05, 1.65, 2.35))
    pitch = (length-2*lead[-1])/(count-24)
    points, faces = [], []

    def height(i):
        if i > count//2:
            return length-height(count-i)
        if i <= 12:
            return lead[i]
        return lead[-1]+(i-12)*pitch

    for i in range(count+1):
        a, z = step*i, height(i)
        ca, sa = cos(a), sin(a)
        slope = ((height(min(i+1, count))-height(max(i-1, 0)))
                 / (2*radius*step))
        scale = 1/hypot(1, slope)
        # Cross sections normal to the helix. Grind the end turns in the
        # axial direction, retaining a broad planar bearing on both ends.
        for k in range(8):
            rho = radius+wire*cos(k*TAU/8)
            rise = wire*sin(k*TAU/8)*scale
            tangent = -rise*slope
            u, v = rho*ca-tangent*sa, rho*sa+tangent*ca
            w = min(length, max(0, z+rise))
            p = (u, v, w) if axis == 'z' else (w, u, v)
            points.append(tuple(b+d for b, d in zip(origin, p)))
        if i:
            for k in range(8):
                a = 8*(i-1)+k
                b = 8*(i-1)+(k+1)%8
                faces.extend([(a, a+8, b+8), (a, b+8, b)])

    # The wire section goes from radial out towards axial up, so its
    # positive winding looks back along the direction of travel.
    for k in range(1, 7):
        end = count*8
        faces.extend([(0, k, k+1), (end, end+k+1, end+k)])
    install(o, points, faces)
    finish_edges(o, budget, 60)


def click_spring(o):
    spring(o, (850, -270, 12455.3), 'z', 7.3, 2.5, 1.4, 4,
           coil_budgets['CH-306'])


def click_ball(o):
    # Preserve the original 24 meridians, both poles and the dimple fit.
    finish_edges(o, 700, 30)


def return_spring(o):
    spring(o, (862, -273, 12474), 'x', 26, 3.4, 1.5, 6,
           coil_budgets['CH-311'])


r.as_drawn(307, 'Ground bearing ball fitted to the cam dimple and latch bore')
r.as_drawn(302, 'Both pad faces carry load and the skirt surrounds the entire rim')
r.plain(261, 'The crane\'s magnet stands on the whole top', '+Z')
r.plain(366, 'The full underside bears on the bottom plate between the two fixing tabs', '-Z')
r.coil(306, 'Four turns of 1.4 mm wire between the latch pocket and click ball')
r.coil(311, 'Six turns of 1.5 mm wire between the slide and end cap')
r.shape(130, tie_rod)
r.shape(261, lifting_post)
r.shape(262, slotted_nut)
r.shape(358, ring_nut)
r.shape(305, centre_bolt)
r.shape(302, rubber_pad)
r.shape(303, dust_skirt)
r.shape(372, bore_bush)
r.shape(140, cable_ring)
r.shape(139, gap_strip)
r.shape(306, click_spring)
r.shape(307, click_ball)
r.shape(311, return_spring)
r.shape(366, cable_tray)
r.finish(budgets=coil_budgets)
