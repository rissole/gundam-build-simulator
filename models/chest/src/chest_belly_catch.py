"""Run 17b. Upper side pressing, rail catch, sliding bolt and spring spool."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import Face, broken, turned
import curved
import math


r = Run('chest_belly_catch')
r.relieve(971, '970-B')
budgets = {'CH-978-B': 1720, 'CH-971': 1050, 'CH-972': 450, 'CH-970-B': 1900}


def mm(x, y, z):
    return x / 1000, y / 1000, z / 1000


def rect(a, b, c, d):
    return [(a, c), (b, c), (b, d), (a, d)]


def loft(o, rows):
    """One closed shell. Keep both planar caps whole and each ring distinct."""
    bm = bmesh.new()
    prev = None
    for row in rows:
        ring = [bm.verts.new(r.local(o, p)) for p in row]
        if prev is None:
            bm.faces.new(ring[::-1])
        else:
            assert len(prev) == len(ring)
            for i in range(len(ring)):
                bm.faces.new((prev[i-1], prev[i], ring[i], ring[i-1]))
        prev = ring
    bm.faces.new(prev)
    return curved._done(bm)


def tool(o, place, line, a, b):
    line = turned(line)
    return loft(o, [[place(u, v, t) for u, v in line] for t in (a, b)])


def add(o, make):
    curved._safe(o, 'UNION', lambda: [make()])


def cut(o, make):
    curved._safe(o, 'DIFFERENCE', lambda: [make()])


def finish_part(o, c=0, angle=35, least=0):
    if c:
        broken(o, c, angle=angle, least=least)
    r.holes(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    for e in bm.edges:
        if e.calc_face_angle(0) > math.radians(18):
            e.smooth = False
    bm.to_mesh(o.data)
    bm.free()
    n = len(o.data.loops) - 2 * len(o.data.polygons)
    limit = int(.95 * budgets[o.name])
    print(f'    {o.name}  {n} triangles before export, target <= {limit}')


def fillets(line, radius, steps):
    """Centres and rays shared by the two dies of a pressing."""
    line = turned(line)
    rays = []
    for i, (x, y) in enumerate(line):
        a, b = line[i-1], line[(i+1) % len(line)]
        start = math.atan2(y-a[1], x-a[0]) - math.pi/2
        end = math.atan2(b[1]-y, b[0]-x) - math.pi/2
        turn = (end-start) % math.tau
        assert 0 < turn < math.pi
        d = radius / math.cos(turn/2)
        cx = x - d*math.cos(start+turn/2)
        cy = y - d*math.sin(start+turn/2)
        for k in range(steps+1):
            t = start + turn*k/steps
            rays.append((cx, cy, math.cos(t), math.sin(t)))

    def outline(offset):
        assert radius > offset
        return [(x+(radius-offset)*u, y+(radius-offset)*v) for x, y, u, v in rays]
    return outline


def draw(o, f, line, radius, steps, start, end, slope, offset=0):
    outline = fillets(line, radius, steps)
    bite = .002 / abs(end-start)
    return loft(o, [[f.at(u, v, start + t*(end-start))
                     for u, v in outline(offset + t*slope)] for t in (-bite, 1)])


def press(o, f, t, line, radius, beads=(), steps=3):
    # As on 978-A, with parallel dies even around the short swage ends.
    # 2.6 lateral offset keeps >= 6 normal to the drafted corner facets.
    h, q, offset = .008, .005, .0026
    add(o, lambda: draw(o, f, line, radius, steps, 0, -h, .010))
    cut(o, lambda: draw(o, f, line, radius, steps, t, t-h, .010, offset))
    for bead in beads:
        add(o, lambda: draw(o, f, bead, .012, 2, t-h, t-h+q, .006))
        cut(o, lambda: draw(o, f, bead, .012, 2, -h, -h+q, .006, offset))


def projected(f, axis, line):
    return f.seen(axis, [(u/1000, v/1000) for u, v in line])


def upper_cover(o):
    r.body(o)
    # Form the entire bent blank with the thickened lid in its section.
    # Intersect the two inner planes with the upright at X 2013. This
    # replaces the zero-gauge wedge without a thin strip at either mitre.
    slope = 540/820
    rise = 30/(2019.9-1699.8)

    def top(x):
        return 13250.3 - (x-1699.8)*rise

    section = [(1472.8, 12300), (1480, 12300), (2020, 13120),
               (2020, top(2020)), (1699.8, top(1699.8)),
               (1699.8, top(1699.8)-6.5), (2013, top(2013)-6.5),
               (2013, 12300+(2013-1472.8)/slope)]
    r.swap(o, tool(o, lambda x, z, y: mm(x, y, z), section, -800, 1080))

    f = Face(mm(1480, -800, 12300), mm(1480, 1080, 12300),
             mm(2020, 1080, 13120), mm(2020, -800, 13120),
             inside=mm(1472.8, 0, 12300))
    # Both rib lanes remain 72 wide through the full +X removal stroke.
    for a, b in ((-765, -256), (-184, 464), (536, 1045)):
        field = projected(f, 'x', rect(a, b, 12362, 13085))
        beads = [projected(f, 'x', rect(a+48, b-48, z-17, z+17))
                 for z in (12603, 12844)]
        press(o, f, .0072/math.hypot(1, slope), field, .050, beads)

    # One longitudinal stiffener in the return, drawn away from the leg.
    lid = Face(*(mm(x, y, top(x)) for x, y in rect(1699.8, 2020, -800, 1080)),
               inside=mm(1800, 0, top(1800)-6.5))
    bead = projected(lid, 'z', rect(1818, 1894, -750, 1030))
    press(o, lid, .0065/math.hypot(1, rise), bead, .032, steps=2)
    finish_part(o, .0015, angle=52, least=.003)


def B(x, z, d):
    return mm(x, 1400 + .375*(z-12200) - d, z)


def across(z, d, x):
    return B(x, z, d)


def casting_pocket(o, line, radius, face, floor):
    # Continue the draft 6 past the face. No boundary ring at the mouth.
    outline = fillets(line, radius, 3)
    extra = 6 / abs(floor-face)
    cut(o, lambda: loft(o, [[B(x, z, face+t*(floor-face))
                             for x, z in outline(2*t)] for t in (-extra, 1)]))


def catch_block(o):
    r.body(o)
    # Haunch runs into both the cheek of the bearing and the plate.
    web = [(11925, 167), (11925, 178.5), (11858, 171), (11858, 167)]
    add(o, lambda: tool(o, across, web, 632, 638))
    for clip in ([(11965, 199), (11952, 199), (11965, 185)],
                 [(11921, 199), (11934, 199), (11921, 185)]):
        cut(o, lambda: tool(o, across, clip, 630, 666))
    for clip in ([(578, 11965), (600, 11965), (578, 11943)],
                 [(666, 11820), (654, 11820), (666, 11832)]):
        cut(o, lambda: tool(o, B, clip, 139, 175))

    # Leave the square guide solid, a spine 6 wide between front cores,
    # and 11 in d between the opposed floors (10.3 normal to the plate).
    casting_pocket(o, rect(609, 629, 11832, 11916), 6, 169, 161)
    casting_pocket(o, rect(586, 603, 11857, 11916), 5, 169, 161)
    casting_pocket(o, rect(604, 638, 11858, 11914), 8, 145, 150)
    # The spring leg channel runs into the long core and the shaft relief.
    cut(o, lambda: tool(o, B, rect(613.5, 616.5, 11912, 11938), 166.5, 175))
    finish_part(o, .0015, angle=52)


def catch_bolt(o):
    r.body(o)
    # Each section is (depth, half width, half height). The block sees
    # the full square from 130 through 169.7, also on the way in.
    sections = [(127, 4.5, 4.5), (130, 6, 6), (169.7, 6, 6),
                (172.5, 6, 4.2), (176, 6, 4.2), (178.8, 6, 6)]
    # Tangent arcs from the flats to the tail. Use the two intersections
    # of the 7-to-2.6 taper with the stock as the endpoints of each arc.
    start = 185 + 10/4.4
    drop = 6 - (2.6 + 4.4/10)
    radius = ((194-start)**2 + drop**2) / (2*drop)
    sweep = math.asin((194-start)/radius)
    for i in range(5):
        a = sweep*i/4
        sections.append((start+radius*math.sin(a), 6, 6-radius*(1-math.cos(a))))
    r.swap(o, loft(o, [[B(594.5+x, 11840+z, d) for x, z in rect(-w, w, -h, h)]
                       for d, w, h in sections]))
    finish_part(o, .0006)


def Q(radius, angle):
    a = math.radians(angle)
    return radius*math.cos(a), radius*math.sin(a)


def spool_at(y, z, x):
    return mm(x, 1367.4+y, 12525+z)


def turned_spool(o):
    # Trace the entire section, including the axle bore, once. The two
    # 45-degree bands are the intersections of the rim with the .8 cones.
    profile = [(539, 5.3), (539, 39.2), (539.8, 40), (542, 40), (542, 24),
               (573, 24), (573, 40), (575.2, 40), (576, 39.2), (576, 5.3)]
    bm = bmesh.new()
    rings = [[bm.verts.new(r.local(o, spool_at(*Q(rad, 15*i), x)))
              for i in range(24)] for x, rad in profile]

    # Five planar faces on each annulus. Skew the seams through the
    # spokes so none crosses a pocket, a window or its opposite lip.
    rim = [2, 7, 12, 17, 22, 26]
    hub = [4, 8, 12, 16, 20, 28]
    for j, a in enumerate(rings):
        b = rings[(j+1) % len(rings)]
        if j in (0, 3, 5, 8):
            u = hub if j == 0 else rim
            v = hub if j == 8 else rim
            for k in range(5):
                outer = [a[i % 24] for i in range(u[k], u[k+1]+1)]
                inner = [b[i % 24] for i in range(v[k+1], v[k]-1, -1)]
                bm.faces.new(outer + inner)
        else:
            for i in range(24):
                bm.faces.new((a[i-1], a[i], b[i], b[i-1]))
    return curved._done(bm)


def spring_drum(o):
    r.body(o)
    r.swap(o, turned_spool(o))
    for angle in range(0, 360, 72):
        corners = [Q(rad, angle+a) for rad, a in
                   ((9.5, -22), (20.5, -31), (20.5, 31), (9.5, 22))]
        cy, cz = (sum(col)/4 for col in zip(*corners))
        mouth = fillets(corners, 1.8, 3)(0)
        for face, sign in ((539, 1), (576, -1)):
            # Nine deep from either end leaves 19 between floors.
            cut(o, lambda: loft(o, [[spool_at(cy+s*(y-cy), cz+s*(z-cz), face+sign*d)
                                     for y, z in mouth]
                                    for d, s in ((-6, 1.10), (9, .85))]))
        window = [Q(rad, angle+a) for rad, a in
                  ((31.4, -17), (34.3, -19), (34.3, 0), (34.3, 19), (31.4, 17))]
        cut(o, lambda: tool(o, spool_at, window, 533, 582))

    # Mill across the barrel between spokes, 7 clear of either flange.
    c, s = Q(1, 36)
    slot = [(c*h-s*w, s*h+c*w) for h, w in rect(20, 30, -1.2, 1.2)]
    cut(o, lambda: tool(o, spool_at, slot, 549, 566))
    finish_part(o)


r.shape('978-B', upper_cover)
r.shape(971, catch_block)
r.shape(972, catch_bolt)
r.shape('970-B', spring_drum)
r.finish(budgets={'CH-970-B': 1900})
