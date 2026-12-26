"""Run 8. Dimensions here are robot millimetres, including the inclined pedal frames."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import broken
from math import cos, sin, pi, sqrt, radians

r = Run('chest_sticks_pedals')
r.relieve(751, 752, 783, 786, 794, 796)
r.plain(796, 'the whole back lies on the pedal', '+Y')
r.plain(797, 'the underside of one sheet, nobody sees it', '-Z')


def die(o, vertices, faces, simplify=False):
    # Indexed topology throughout. In particular, no spatial weld at the
    # ends of the chequering. Correct orientation also after a reflection.
    mesh = bpy.data.meshes.new('die')
    mesh.from_pydata([r.local(o, tuple(a / 1000 for a in p)) for p in vertices],
                     [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    if simplify:
        # Remove coplanar construction diagonals before cutting the bores.
        bmesh.ops.dissolve_limit(bm, angle_limit=.0002,
                                 verts=list(bm.verts), edges=list(bm.edges))
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def loft(o, rows, split=False):
    n = len(rows[0])
    faces = [tuple(reversed(range(n)))]
    for k in range(1, len(rows)):
        assert len(rows[k]) == n
        for i in range(n):
            a = (k - 1) * n + i
            b = (k - 1) * n + (i + 1) % n
            if split:
                faces.extend(((a, b, b+n), (a, b+n, a+n)))
            else:
                faces.append((a, b, b+n, a+n))
    faces.append(tuple(range(n * (len(rows)-1), n * len(rows))))
    return die(o, [p for row in rows for p in row], faces, simplify=split)


def section(axis, w, line):
    return [p[:axis] + (w,) + p[axis:] for p in line]


def push(o, axis, a, b, line):
    return loft(o, [section(axis, w, line) for w in (a, b)])


def arc(u, v, radius, start, end, steps):
    return [(u+radius*cos(t), v+radius*sin(t))
            for i in range(steps+1)
            for t in [radians(start + (end-start)*i/steps)]]


def circle(u, v, radius, n=24):
    return arc(u, v, radius, 0, 360-360/n, n-1)


def rounded(bounds, radius, inset, steps):
    a, b, c, d = bounds
    corners = [(b-radius, c+radius), (b-radius, d-radius),
               (a+radius, d-radius), (a+radius, c+radius)]
    return [p for i, (x, y) in enumerate(corners)
            for p in arc(x, y, radius-inset, 90*i-90, 90*i, steps)]


def pocket(o, axis, face, depth, bounds, radius, steps):
    # Extend the draft 1 mm beyond the face. The given outline is at
    # the mouth, with the same four centres at the smaller floor.
    outside = -1 if depth > 0 else 1
    return loft(o, [section(axis, face+h, rounded(bounds, radius, inset, steps))
                    for h, inset in ((outside, -2/abs(depth)), (depth, 2))])


def edges(o):
    # Retain smooth circumferences. Split the normals across landings,
    # including the two sides of a shallow ramp and the bellows returns.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for e in bm.edges:
        if e.calc_face_angle(0) > radians(17):
            e.smooth = False
    bm.to_mesh(o.data)
    bm.free()


def part(number, make, budget, levels=(0,)):
    # Count after the design bores. If needed trade corner samples or
    # chequering density for the extra intersections, never a seat or hole.
    def shape(o):
        for level in levels:
            r.body(o)
            make(o, level)
            r.holes(o)
            if number == '774-B':
                r.cut(o, push(o, 2, 13350, 13397.5, circle(400, 320, 13.6)))
            count = sum(len(p.vertices)-2 for p in o.data.polygons)
            if count * 100 <= 95 * budget:
                break
        edges(o)
        print(f'    {o.name}: {count} triangles, target <= {budget*95//100}')
    r.shape(number, shape)


# Hand controls -------------------------------------------------------------

def thumb_field(o, side, columns, rows):
    # One continuous die. The low lattice is made of cell corners and
    # centres. Each interior grid edge supports a flat-topped diamond.
    points, faces = [], []
    def node(i, j, depth):
        y = 311.5 + 17*i/columns
        z = 13411.5 + 42*j/rows + .18*(y-320)
        points.append((400+side*(22-depth), y, z))
        return len(points)-1

    p = {(i,j): node(i,j,1.6) for i in range(columns+1) for j in range(rows+1)}
    c = {(i,j): node(i+.5,j+.5,1.6) for i in range(columns) for j in range(rows)}

    def diamond(i, j, rim):
        crown = [node(i+u, j+v, .22) for u, v in
                 ((0,-.27), (.27,0), (0,.27), (-.27,0))]
        faces.append(tuple(crown))
        for k in range(4):
            faces.append((rim[k-1], rim[k], crown[k], crown[k-1]))

    for i in range(columns):
        for j in range(1, rows):
            diamond(i+.5, j, [c[i,j-1], p[i+1,j], c[i,j], p[i,j]])
        faces.extend(((p[i,0], p[i+1,0], c[i,0]),
                      (p[i+1,rows], p[i,rows], c[i,rows-1])))
    for j in range(rows):
        for i in range(1, columns):
            diamond(i, j+.5, [p[i,j], c[i,j], p[i,j+1], c[i-1,j]])
        faces.extend(((p[0,j+1], p[0,j], c[0,j]),
                      (p[columns,j], p[columns,j+1], c[columns-1,j])))

    corners = [(0,0), (columns,0), (columns,rows), (0,rows)]
    cap = [node(i,j,-1) for i,j in corners]
    faces.append(tuple(reversed(cap)))
    for k in range(4):
        a,b = corners[k-1]
        x,y = corners[k]
        n = abs(x-a)+abs(y-b)
        chain = [p[a+(x-a)*t//n, b+(y-b)*t//n] for t in range(n+1)]
        faces.append(tuple(chain[::-1]+[cap[k-1], cap[k]]))
    return die(o, points, faces)


def handle(o, side, level):
    # Preserve the central 20 mm of the joint. The two wings flare only
    # outside it. The palm swell runs out before the upper screw seat.
    def band(z, flare=0, palm=0, roll=0):
        line = []
        for end in (-1, 1):
            bulge = palm if end < 0 else 0
            quarter = [(0,20), (10.25,20),
                       (12.2+.6*flare, 19.95+.65*flare+bulge*.42-.08*roll),
                       (14.1+.8*flare, 19.5+flare+bulge*.8-.28*roll),
                       (15.6+flare, 18.4+flare+bulge-.5*roll),
                       (20.4+flare-.6*roll, 13.6+flare+bulge-.6*roll),
                       (21.55+flare-.85*roll, 11.9+.5*flare+bulge*.55-.4*roll),
                       (22+flare-roll, 10+.2*flare)]
            line.extend([(400+side*x, 320+end*y, z) for x,y in
                         (quarter if end < 0 else quarter[::-1])])
        return line

    # Two radiused transitions at the heel and the crown, clear of the
    # X screw counterbores and of the switch directly under the crown.
    bands = [band(13360,2), band(13360.85,3), band(13363,3),
             band(13366), band(13381, palm=2.2), band(13397),
             band(13458), band(13461.5, roll=1), band(13463, roll=3)]
    r.swap(o, loft(o, bands, split=True))

    # A single scalloped edge across both halves. Ease the central crest
    # instead of leaving a knife edge where the two R14 arcs meet.
    front = [(341,13365.5), (340.15,13366.6)]
    for z in (13375, 13390):
        if z == 13390:
            front.append((339.36,13382.5))
        front.extend((351.5-sqrt(196-d*d), z+d) for d in (-6.5,-4.5,-2.3,0,2.3,4.5,6.5))
    front.extend([(340.15,13398.4), (341,13399.5),
                  (346,13399.5), (346,13365.5)])
    r.cut(o, push(o, 0, 370, 430, front))
    r.cut(o, thumb_field(o, side, *level))


def right_grip(o, level):
    handle(o, 1, level)


def left_grip(o, level):
    handle(o, -1, level)


def trigger(o, level):
    # Leave a hooked toe and a short lead onto the crown of the trigger.
    profile = [(355,13411), (351,13411), (354.6,13415)] + \
              arc(363,13431,14,232,128,12) + [
                  (354.6,13444), (350,13448), (357,13448)]
    r.cut(o, push(o, 0, 393, 407, profile))
    broken(o, .0008)


def button(o, level):
    # One turn from the captive flange to the centre of the concave cap.
    # 14 rings at 24 sides and one pole = 670 triangles with the base.
    rim = sqrt(16**2 - 14.8**2)
    profile = [(7.8,13457.5), (8,13457.7), (8,13459.8), (7.8,13460),
               (7,13460), (7,13464.5), (6.3,13464.8), (6.3,13465.6),
               (7,13465.9), (7,13468.5), (6.5,13469), (rim,13469)]
    profile.extend((a, 13483.8-sqrt(256-a*a)) for a in (4, 1.6))
    vertices = [(x,y,z) for a,z in profile for x,y in circle(400,310,a)]
    pole = len(vertices)
    vertices.append((400,310,13467.8))
    faces = [tuple(reversed(range(24)))]
    for j in range(0,pole,24):
        for i in range(24):
            a,b = j+i, j+(i+1)%24
            faces.append((a,b,pole) if j == pole-24 else (a,b,b+24,a+24))
    r.swap(o, die(o, vertices, faces))


checks = ((3,6), (2,6), (2,5))
part('774-A', right_grip, 1410, checks)
part('774-B', left_grip, 1410, checks)
part(775, trigger, 450)
part(777, button, 750)


# Pedal and tread ----------------------------------------------------------

def back(x, s, d):
    return x, 788.1+.1388*s+.9903*d, 12752.2+.9903*s-.1388*d


def front(x, s, d):
    return x, 778.2+.1388*s-.9903*d, 12753.6+.9903*s+.1388*d


def sole(x, s, d):
    return x, 775.6+.1388*s-.9903*d, 12778.2+.9903*s+.1388*d


def pedal(o, level):
    # Roof narrows from an 8 mm root, with a knee at the bridge.
    for x in (146,174):
        rib = []
        for s,h in ((4,13), (120,11), (226,4)):
            rib.append([back(x+a,s,d) for a,d in
                        ((-4,-2),(4,-2),(3,h),(-3,h))])
        r.join(o, loft(o, rib, split=True))
    r.join(o, loft(o, [[back(x,s,d) for s,d in
                        ((108,-2),(118,-2),(117,9),(109,9))]
                       for x in (148,172)]))

    # Follow the clevis pin with the bottom corners of the hanging lug.
    toe = [(772,12696)] + arc(787,12698,11.3,192,348,12)
    toe.extend([(802,12696), (802,12683), (772,12683)])
    r.cut(o, push(o, 0, 152, 168, toe))
    broken(o, .0015)
    # The stud rows lie at s ~52 and 212. Keep the 20 mm spine and
    # 12 mm side lands, with 7.5 mm of metal at both floors.
    for x in (118,170):
        bounds = (x,x+32,72,196)
        r.cut(o, loft(o, [[front(u,v,d) for u,v in rounded(bounds,8,i,level)]
                          for d,i in ((1,-.8),(-2.5,2))]))


def tread(o, level):
    # One continuous die across the rubber. The shallow chevron sheds
    # water to both edges. The open ends extend beyond X 104 and 216.
    grooves = []
    for x in (100,160,220):
        line = [(0,2)]
        for i in range(10):
            s = 15+21*i + (2 if x == 160 else -2)
            # Continue the flank through the face at s +/- 6.
            if level:
                flank = ((-7.5,1.4),(-3,-2.8),(3,-2.8),(7.5,1.4))
            else:
                flank = ((-6.75,.55),(-5.25,-.55),(-3,-2.8),
                         (3,-2.8),(5.25,-.55),(6.75,.55))
            line.extend((s+a,d) for a,d in flank)
        line.extend([(217,2),(217,5),(0,5)])
        grooves.append([sole(x,s,d) for s,d in line])
    r.cut(o, loft(o, grooves))
    # Nip the four exposed corners back from the boot and the heel.
    for x, hand in ((104,1),(216,-1)):
        for s, up in ((0,1),(218,-1)):
            r.cut(o, loft(o, [[sole(x+hand*a,s+up*b,d)
                               for a,b in ((-3,-3),(9,-3),(-3,9))]
                              for d in (-9,2)]))


part(786, pedal, 1900, (5,3,2))
part(796, tread, 800, (0,1))


# Stick mounting -----------------------------------------------------------

def waist(o):
    # An annular turning tool. The inner profile is traversed in reverse
    # on the return from the outside. No seam or coincident end caps.
    line = [(432,26), (462,26), (462,22.6), (460,19.5),
            (434,19.5), (432,22.6)]
    n = 24
    verts = [(x,y,z) for x,a in line for y,z in circle(150,13075,a,n)]
    faces = []
    for j in range(len(line)):
        k = (j+1) % len(line)
        for i in range(n):
            h = (i+1) % n
            faces.append((n*j+i,n*j+h,n*k+h,n*k+i))
    return die(o, verts, faces)


def yoke(o, level):
    r.join(o, push(o, 0, 471, 480, [(131,13066),(169,13066),
                                     (159,13030),(141,13030)]))
    for side in (-1,1):
        r.cut(o, push(o, 0, 468, 483,
                      [(150+side*a,z) for a,z in
                       ((2,13000.2),(12,13000.2),(12,13014.2))]))
    # Run the four long flats out into the square root above the pivot.
    for dx in (-1,1):
        for dy in (-1,1):
            def corner(z, size):
                return [(400+dx*(22-u),150+dy*(20-v),z)
                        for u,v in ((-3,-3),(size+3,-3),(-3,size+3))]
            r.cut(o, loft(o, [corner(13088,-1), corner(13098,9), corner(13158,9)]))
    broken(o, .001)
    r.cut(o, waist(o))


def plate(o, x, high, low, steps):
    broken(o, .001)
    for face,depth,fields in ((x+10,-4,high), (x,4,low)):
        for bounds in fields:
            radius = min(7, (bounds[3]-bounds[2])*.4)
            r.cut(o, pocket(o, 0, face, depth, bounds, radius, steps))


def inner_cheek(o, level):
    # Separate the two levels on opposite faces by 12 vertically.
    # The lower pair straddles the lead hole. Keep the two key slots.
    plate(o, 360, [(182,226,13064,13115), (74,118,13064,13115),
                   (92,130,12986,13000), (170,208,12986,13000)],
          [(182,226,13006,13052), (74,118,13006,13052)], level)


def wall_cheek(o, level):
    # Stop the transverse field six short of the long one so the two
    # cutters don't intersect at Y 182..186, Z 13106..13115.
    plate(o, 506, [(182,226,13064,13115), (114,176,13106,13141),
                   (102,137,12987,13036), (163,206,12987,13000)],
          [(182,226,13006,13052)], level)


part(758, yoke, 1600)
part(752, inner_cheek, 1700, (4,3,2,1))
part(751, wall_cheek, 1300, (3,2,1))


# The pedal support and its sheet-metal cover ------------------------------

def bracket(o, level):
    for sign in (-1,1):
        # Both roots overlap by 1. The diagonal crosses the inside faces
        # at 16 on the sole and 26 on the cheek.
        line = [(sign*x,z) for x,z in
                ((45.3846,12689),(63,12689),(63,12717.625))]
        for y in (700,752,798):
            r.join(o, push(o, 1, y-3, y+3, line))
    broken(o, .0015)
    for sign in (-1,1):
        for bounds in ((764,800,12694,12726), (691,714,12694,12742)):
            r.cut(o, pocket(o, 0, 70*sign, -3*sign, bounds, 6, level))
        lo,hi = sorted((9*sign,46*sign))
        r.cut(o, pocket(o, 2, 12680, 3, (lo,hi,754,800), 7, level))


def heel(o, level):
    # Fillet welds run along the inside of the outer returns. They stop
    # short of both the folded front and the two slots at the open edge.
    for sign in (-1,1):
        bead = [(sign*x,z) for x,z in
                ((278.5,12766),(279.5,12764.5),(281.5,12762.5),
                 (283,12761.5),(283,12766))]
        r.join(o, push(o, 1, 530, 746, bead))
    # Broad flat crests with a run-out at each end. M6 heads are in
    # the channels between the innermost two bars on each side.
    for sign in (-1,1):
        for offset in (28,75,117,159,201,243):
            x = sign*offset
            bounds = (x-9,x+9,548,738)
            r.join(o, loft(o, [section(2,z,rounded(bounds,7,inset,level))
                               for z,inset in ((12767,-.75),(12772,3))]))


part(783, bracket, 1400, (4,3,2,1))
part(797, heel, 1020, (2,1))


# Linkage ------------------------------------------------------------------

def centring_arm(o, level):
    # Recess the web on both faces of the eye. Y >= 147 all the way
    # down to the shank leaves the reversed arm its assembly path.
    r.join(o, push(o, 0, 494.5, 502.8, [(147,13057),(174,13064),
                                         (166,13036),(156,13036)]))
    r.join(o, push(o, 0, 490, 496, [(165,13003),(182,13003),(165,13026)]))
    broken(o, .0008)


def pin_end(o, forward, x0, x1, y):
    # A single die goes over both tines. The slight overrun in radius
    # takes the cutter cleanly across the two Z faces, even at tangency.
    sign = 1 if forward else -1
    line = [(y+sign*u,12698+v) for u,v in
            ([(0,-13)] + arc(0,0,10.05,-83,83,14) +
             [(0,13),(15,13),(15,-13)])]
    r.cut(o, push(o, 0, x0, x1, line))


def cylinder(o, level):
    # Flats horizontal above and below. Even at full size the top is
    # 12711.86, below the air-screw pad. Lead-ins at both wrench ends.
    sections = [(590,15.25),(590.8,16),(617.2,16),(618,15.25)]
    r.join(o, loft(o, [section(1,y,circle(160,12698,a,6)) for y,a in sections]))
    pin_end(o, False, 152, 168, 565)


def fork(o, level):
    pin_end(o, True, 147, 173, 787)
    broken(o, .0008)
    # Each flank still has 11 - 2.5 - 4 = 4.5 beside the tapped bore.
    for x,d in ((149,2.5),(171,-2.5)):
        r.cut(o, pocket(o, 0, x, d, (745,760,12691,12705), 4, level))


def boot(o, level):
    # The two returns and the lip on the tube are already moulded in.
    # Only the normal breaks at their edges are added by part().
    r.as_drawn('779-A', 'a moulded bellows')


part(756, centring_arm, 990)
part(789, cylinder, 990)
part(794, fork, 960, (5,3,2))
part('779-A', boot, 1560)

r.finish(budgets={'CH-786': 1900, 'CH-796': 800, 'CH-783': 1400,
                  'CH-758': 1600, 'CH-752': 1700, 'CH-751': 1300,
                  'CH-777': 750}, grow={'CH-786': .014})
