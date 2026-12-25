"""Run 17. Belly pressings and the hardware that holds and releases them."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *
import curved
import math


r = Run('chest_belly')
r.relieve('974-A', 964)


# The drawings below are in robot mm. Face alone works in metres.
def mm(x, y, z):
    return x / 1000, y / 1000, z / 1000


def B(x, z, d):
    return mm(x, 1400 + .375 * (z - 12200) - d, z)


def L(t, h, x):
    return mm(x, 1132.5 + .908*t + .4193*h, 11940 - .4193*t + .908*h)


def along_x(y, z, x):
    return mm(x, y, z)


def along_y(x, z, y):
    return mm(x, y, z)


def rect(a, b, c, d):
    return [(a, c), (b, c), (b, d), (a, d)]


def loft(o, rows):
    """Join corresponding vertices, leaving the two planar caps whole."""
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


def finish_part(o, c, angle=35, least=0):
    if c:
        broken(o, c / 1000, angle=angle, least=least / 1000)
    r.holes(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    for e in bm.edges:
        if e.calc_face_angle(0) > math.radians(24):
            e.smooth = False
    bm.to_mesh(o.data)
    bm.free()
    count = len(o.data.loops) - 2 * len(o.data.polygons)
    limit = int(.95 * budgets[o.name])
    print(f'    {o.name}  {count} triangles before export, target <= {limit}')


def fillets(line, radius, steps):
    """Return the circular centres and unit rays for parallel die outlines."""
    line = turned(line)
    rays = []
    for i, (x, y) in enumerate(line):
        a, b = line[i-1], line[(i+1) % len(line)]
        start = math.atan2(y-a[1], x-a[0]) - math.pi/2
        end = math.atan2(b[1]-y, b[0]-x) - math.pi/2
        turn = (end-start) % (2*math.pi)
        assert 0 < turn < math.pi
        rad = radius[i] if isinstance(radius, tuple) else radius
        d = rad / math.cos(turn/2)
        cx = x - d*math.cos(start+turn/2)
        cy = y - d*math.sin(start+turn/2)
        for k in range(steps+1):
            t = start + turn*k/steps
            rays.append((cx, cy, rad, math.cos(t), math.sin(t)))

    def outline(offset):
        assert all(rad > offset for _, _, rad, _, _ in rays)
        return [(x+(rad-offset)*u, y+(rad-offset)*v) for x, y, rad, u, v in rays]
    return outline


def draw(o, f, line, radius, steps, start, end, slope, offset=0):
    # Carry the draft straight through the face by 2 mm. This keeps a second,
    # nearly coincident ring off the sheet even at the steep panel angle.
    outline = fillets(line, radius, steps)
    bite = .002 / abs(end-start)
    return loft(o, [[f.at(u, v, start + t*(end-start))
                     for u, v in outline(offset + t*slope)] for t in (-bite, 1)])


def press(o, f, t, line, radius, beads=(), reverse_steps=3):
    # Offset the two dies laterally as well as normally so the inclined walls
    # keep their gauge. Each return swage is pressed from the opposite face.
    h, q = .008, .005
    add(o, lambda: draw(o, f, line, radius, 3, 0, -h, .010))
    cut(o, lambda: draw(o, f, line, radius, 3, t, t-h, .010, .002))
    for bead in beads:
        add(o, lambda: draw(o, f, bead, .012, reverse_steps, t-h, t-h+q, .006))
        cut(o, lambda: draw(o, f, bead, .012, 3, -h, -h+q, .006, .002))


def projected(f, axis, line):
    return f.seen(axis, [(u/1000, v/1000) for u, v in line])


def belly(o, base, depth):
    r.body(o)

    def width(z):
        return base + .31*(z-11700)

    def strip(side, a, b, low, high):
        if not side:
            return rect(-a, a, low, high)
        return [(side*a, low), (side*(width(low)-b), low),
                (side*(width(high)-b), high), (side*a, high)]

    f = Face(*(B(x, z, depth+6) for x, z in
               [(-base, 11700), (base, 11700), (base+155, 12200), (-base-155, 12200)]),
             inside=B(0, 11950, depth))
    for side in (0, -1, 1):
        field = strip(side, 218 if side else 182, 84, 11752, 12098)
        bead = strip(side, 265 if side else 135, 131, 11904, 11946)
        press(o, f, .006 / math.hypot(1, .375), projected(f, 'y', field),
              .035, [projected(f, 'y', bead)])

    # Clip the free ends of the two meeting returns, well behind the skin.
    for side in (-1, 1):
        for z, dz in ((11700, 1), (12200, -1)):
            notch = [(side*(width(z+dz*v)-u), z+dz*v)
                     for u, v in [(-6, -6), (14, -6), (14, 8), (8, 14), (-6, 14)]]
            cut(o, lambda: tool(o, B, notch, depth+13, depth+32))
    finish_part(o, 1.5, angle=52, least=3)


def top_skin(o):
    belly(o, 895, 0)


def middle_skin(o):
    belly(o, 771, 30)


def bottom_skin(o):
    belly(o, 647, 60)


def lower_cover(o):
    r.body(o)
    f = Face(mm(1220, -800, 11450), mm(1220, 1080, 11450),
             mm(1480, 1080, 12300), mm(1480, -800, 12300),
             inside=mm(1214, 0, 11450))
    # The ribs start at Z 11458, only 2 above the flat foot. Interrupt the
    # return at the same Y limits as the fields. Both rib lanes stay clear
    # by 21 on each side for the full X travel, including the fold.
    hem = [(1184, 11453), (1196, 11453), (1196, 11460),
           (1193, 11462), (1189, 11462), (1186, 11459)]
    bays = ((-765, -256), (-184, 464), (536, 1045))
    for a, b in bays:
        add(o, lambda: tool(o, along_y, hem, a, b))
    for a, b in bays:
        field = projected(f, 'x', rect(a, b, 11490, 12240))
        beads = [projected(f, 'x', rect(a+48, b-48, z-20, z+20))
                 for z in (11740, 11990)]
        press(o, f, .006 / math.hypot(1, 260/850), field, .050, beads, reverse_steps=2)
    finish_part(o, 1.5, angle=52, least=3)


def panel(o):
    r.body(o)
    f = Face(mm(-860, 1400, 12220), mm(860, 1400, 12220),
             mm(1100, 2000, 12530), mm(-1100, 2000, 12530),
             inside=mm(0, 1386.5, 12220))
    t = .0135 / math.hypot(1, 600/310)
    for low, high in ((12234, 12352), (12408, 12517)):
        press(o, f, t, projected(f, 'y', rect(-685, 685, low, high)), .040)
    for side in (-1, 1):
        wing = [(side*x, z) for x, z in [(818, 12250), (828+240*30/310, 12250),
                                         (828+240*295/310, 12515), (818, 12515)]]
        # Only 33 mm across at the narrow end. Shorten both lower arcs.
        line = projected(f, 'y', wing)
        press(o, f, t, line, tuple(.016 if v < .1 else .030 for u, v in line))
    finish_part(o, 1.5, angle=52, least=3)


def pocket(o, place, face, depth, line, radius, lip, draft, steps=3):
    """Closed die with a 45 degree mouth and a drafted wall below it."""
    outline = fillets(line, radius, steps)
    sign = 1 if depth > 0 else -1
    rows = [(-2, -2), (lip, lip), (abs(depth), lip+draft)]
    cut(o, lambda: loft(o, [[place(u, v, face+sign*d) for u, v in outline(k)]
                            for d, k in rows]))


def floor_hook(o):
    r.body(o)
    # Broad root of the triangular brace bites into both legs by 2.
    add(o, lambda: tool(o, along_x, [(1282, 12422), (1306, 12422), (1282, 12350)],
                        899, 926))

    # Plane the long corners before sinking the cheeks. Stop the stem
    # chamfers flush with the underside of the arm on each side.
    for x, s in ((890, 1), (935, -1)):
        for y, direction, top, width in ((1254, 1, 12402, 2.75),
                                         (1284, -1, 12420, 2.75),
                                         (1160, 1, 12480, 3.5),
                                         (1316.5, -1, 12480, 3.5)):
            def corner(z):
                edge = y + (.375*(z-12420) if y == 1316.5 else 0)
                return [mm(x+s*u, edge+direction*v, z)
                        for u, v in [(-5, -5), (width+5, -5), (-5, width+5)]]
            cut(o, lambda: loft(o, [corner(12410 if y == 1316.5 else 12205), corner(top)]))

    # Side cores leave 27 across the web and wide uncut pillars at the screws.
    for x, s in ((890, 1), (935, -1)):
        pocket(o, along_x, x, s*9, rect(1261, 1277, 12246, 12392), 7, 2, 1)
        pocket(o, along_x, x, s*8, rect(1212, 1261, 12412, 12460), 10, 2, 1)
        pocket(o, along_x, x, s*8, rect(1168, 1188, 12412, 12460), 7, 2, 1)

    # The two axial hollows leave 6 between each side core and the mouth.
    # Shorten the forward one below the foot of the gusset.
    for y, depth, top in ((1254, 6, 12389), (1284, -6, 12342)):
        pocket(o, along_y, y, depth, rect(905, 920, 12248, top), 6, 1.8, .8)
    pocket(o, along_y, 1160, 7, rect(904, 921, 12414, 12458), 7, 2, 1)
    finish_part(o, 1.5, angle=52)


def thumb_tab(o):
    r.body(o)
    pad = [(963, 11862), (983, 11862), (986, 11865), (986, 11890),
           (980, 11902), (966, 11902), (960, 11890), (960, 11865)]
    add(o, lambda: tool(o, B, pad, 177, 187))
    for side in (-1, 1):
        trim = [(973+side*w, z) for w, z in
                [(11, 11898), (4.5, 11908), (4.5, 11922), (9, 11928), (16, 11928), (16, 11898)]]
        cut(o, lambda: tool(o, B, trim, 172, 192))

    def across(z, d, x):
        return B(x, z, d)

    for z in (11868, 11875, 11882):
        grip = [(z-2.25, 174), (z+2.25, 174), (z+1, 179), (z-1, 179)]
        cut(o, lambda: tool(o, across, grip, 956, 990))
    # Back of the pad, 5.5 left beneath the grip grooves.
    pocket(o, B, 187, -2.5, rect(964, 982, 11866, 11888), 4, .9, .4)
    finish_part(o, .8, angle=50, least=2.6)


def trip_lever(o):
    r.body(o)
    add(o, lambda: tool(o, L, [(-3, -3), (34, -3), (-3, -13)], 91.5, 98.5))
    # Keep the heel below the contact face, with a land before the end.
    heel = [(60, -3), (71, -3), (69, -8), (64, -8)]
    add(o, lambda: tool(o, L, heel, 89, 101))
    for x, depth in ((89, 3), (101, -3)):
        pocket(o, L, x, depth, rect(10, 56, -2, 2), 1.5, .55, .25)
    finish_part(o, .8, angle=50, least=2.6)


def catch_arm(o):
    r.body(o)

    def across(z, d, x):
        return B(x, z, d)

    # Continue each taper inside its leg so there is no knife edge at 11856.
    eye = [(11830, 179), (11830, 185), (11835, 189), (11846, 189),
           (11861, 186), (11861, 178), (11846, 175), (11835, 175)]
    for x in (583.5, 601.5):
        add(o, lambda: tool(o, across, eye, x, x+4))
    # The pin runs down to Z 11921.9. Leave the last stretch of the fork
    # open at the root as well as the full working length of the bolt slots.
    add(o, lambda: tool(o, B, rect(586.5, 602.5, 11864, 11918), 184, 187))
    finish_part(o, .8, angle=45, least=2.6)


def pick_up_hook(o):
    r.body(o)
    # End the brace 2 mm before the top bevel starts at X 617.
    add(o, lambda: tool(o, B, [(606, 12170), (616, 12170), (606, 12180)],
                        116.5, 123.5))

    def across(d, z, x):
        return B(x, z, d)

    def upright(x, d, z):
        return B(x, z, d)

    # Knock the two ears back to a short crown over the pin. Plane the
    # outer arrises of the upright down to the top of the foot.
    for s in (-1, 1):
        crown = [(120+s*w, z) for w, z in [(16, 12198), (16, 12219), (-2, 12219)]]
        cut(o, lambda: tool(o, across, crown, 597, 611))
        edge = [(x, 120+s*w) for x, w in [(603.6, 12), (609, 12), (609, 6.6)]]
        cut(o, lambda: tool(o, upright, edge, 12171, 12216))
    # The 5 by 6 bevel runs through both sides, clear of the rubber sole.
    cut(o, lambda: tool(o, B, [(612, 12177), (627, 12177), (627, 12159)], 104, 136))

    # Keep a full bearing ring above the relieved slide land.
    pocket(o, across, 600.3, 2, rect(114.5, 125.5, 12163, 12189), 4, .8, .3)
    for d, depth in ((108, 2.5), (132, -2.5)):
        pocket(o, B, d, depth, rect(610, 618.5, 12158.5, 12166.5), 3, .9, .35)
    finish_part(o, .6, angle=52)


def turn_stud(o):
    r.body(o)
    # A single turned blank. Phase the shank half a facet from the head
    # so the edges of the cross key fall between vertices on the shank.
    profile = [(12420.5, 13), (12426.5, 13), (12426.5, 7),
               (12454.5, 7), (12456, 5.5), (12472, 5.5), (12473.5, 7),
               (12517.5, 7), (12519, 5.5)]
    rows = []
    for z, radius in profile:
        phase = 0 if radius == 13 else .5
        angles = [math.tau*(i+phase)/24 for i in range(24)]
        rows.append([mm(750+radius*math.cos(a), 1790+radius*math.sin(a), z)
                     for a in angles])
    r.swap(o, loft(o, rows))
    add(o, lambda: tool(o, mm, rect(739, 761, 1786.5, 1793.5), 12506, 12512))
    cut(o, lambda: tool(o, mm, rect(733, 767, 1788, 1792), 12417, 12424))
    finish_part(o, 0)


budgets = {'CH-951-A': 1900, 'CH-951-B': 1900, 'CH-951-C': 1900,
           'CH-978-A': 1720, 'CH-977-A': 1780, 'CH-974-A': 1720,
           'CH-973-E': 1120, 'CH-973-D': 930, 'CH-973-A': 1000,
           'CH-964': 930, 'CH-977-G': 560}

r.shape('951-C', top_skin)
r.shape('951-B', middle_skin)
r.shape('951-A', bottom_skin)
r.shape('978-A', lower_cover)
r.shape('977-A', panel)
r.shape('974-A', floor_hook)
r.shape('973-E', thumb_tab)
r.shape('973-D', trip_lever)
r.shape('973-A', catch_arm)
r.shape(964, pick_up_hook)
r.shape('977-G', turn_stud)

r.finish(budgets={key: budgets[key] for key in
                  ('CH-951-A', 'CH-951-B', 'CH-951-C', 'CH-973-A', 'CH-973-E', 'CH-977-G')},
         grow={'CH-974-A': .02})
