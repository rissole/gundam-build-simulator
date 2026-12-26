"""Bell-side internals of the calf engine. All shop dimensions are in mm."""
import sys
sys.path.insert(0, 'models/leg-engine/src')
from leg_engine import *
from math import cos, sin, radians, pi, sqrt

r = Run('engine_fire')
r.relieve(621, 623, 603)      # 603: its two oil grooves, in the middle of seats that bear on either side of them
r.together(620, 'stands on the guide before the plug comes down over it, on the same page')


def polar(radius, angle):
    a = radians(angle)
    return radius*cos(a), radius*sin(a)


def rotate(line, angle):
    c, s = polar(1, angle)
    return [(x*c-y*s, x*s+y*c) for x, y in line]


def mesh(o, points, faces):
    m = bpy.data.meshes.new('fire')
    m.from_pydata([r.local(o, (x/1000, y/1000, z/1000)) for x, y, z in points],
                  [], faces)
    bm = bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.normal_update()
    bm.to_mesh(m)
    bm.free()
    m.update()
    return m


def bridge(faces, a, b):
    """Stitch concentric loops, including changes of pitch at shoulders."""
    i = j = 0
    n, m = len(a), len(b)
    while i < n or j < m:
        left, right = (i+1)*m, (j+1)*n
        face = [a[i % n], b[j % m]]
        if right <= left:
            j += 1
            face.append(b[j % m])
        if left <= right:
            i += 1
            face.append(a[i % n])
        faces.append(face)


def turn(o, section, sides, phase=0, centre=0, solid=False):
    """One continuous section, closed round a bore or capped at both ends.

    A station may specify its own side count. Split flat annuli only twice
    so that a bolt circle doesn't cross dozens of radial edges.
    """
    points, faces, loops = [], [], []
    for radius, w, *pitch in section:
        n = pitch[0] if pitch else sides
        loop = []
        for i in range(n):
            x, y = polar(radius, phase+360*i/n)
            loop.append(len(points))
            points.append((centre+x, y, w))
        loops.append(loop)
    if solid:
        faces.extend([loops[0], loops[-1]])
    for i in range(len(loops)-int(solid)):
        j = (i+1) % len(loops)
        a, b = loops[i], loops[j]
        if section[i][1] == section[j][1] and len(a) % 2 == len(b) % 2 == 0:
            for k in (0, 1):
                def half(loop):
                    h = len(loop)//2
                    return (loop + loop[:1])[k*h:(k+1)*h+1]
                faces.append(half(a) + half(b)[::-1])
        else:
            bridge(faces, a, b)
    return mesh(o, points, faces)


def loft(o, stations, angle=0):
    points, faces, loops = [], [], []
    for w, line in stations:
        line = rotate(line, angle)
        loop = list(range(len(points), len(points)+len(line)))
        points.extend((x, y, w) for x, y in line)
        if loops:
            bridge(faces, loops[-1], loop)
        loops.append(loop)
    faces.extend([loops[0], loops[-1]])
    return mesh(o, points, faces)


def die(o, line, low, high, angle=0):
    return loft(o, [(low, line), (high, line)], angle)


def rectangle(x, X, half):
    return [(x, -half), (X, -half), (X, half), (x, half)]


def mirror(half):
    return half + [(x, -y) for x, y in reversed(half) if y]


def sector(inner, outer, start, end, steps):
    angles = [start+(end-start)*i/steps for i in range(steps+1)]
    return ([polar(outer, a) for a in angles] +
            [polar(inner, a) for a in reversed(angles)])


def drill(o, radius, pitch, angles, low, high):
    # Match the design's straight 14-sided bolt tools, in engine axes.
    tools = []
    for angle in angles:
        x, y = polar(pitch, angle)
        line = [(x+u, y+v) for u, v in (polar(radius, i*360/14) for i in range(14))]
        tools.append(die(o, line, low, high))
    r.cut(o, *tools)


def mating_fields(o, low, high):
    # Common die for the two sides of the joint. The bolt centres in this
    # frame are (91.46, +/-37.89). Even the counterbore keeps a broad land.
    line = mirror([(58, 0), (61, 11), (69, 15), (88, 9), (104, 10),
                   (119, 20), (145, 41), (157, 41), (165, 29), (168, 0)])
    r.cut(o, *(die(o, line, low, high, a) for a in (22.5+45*i for i in range(8))))


def triangulate(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def plug():
    o = r['621']
    # Turn both ring beds, the lip and the two opposing hub seats together.
    # Keep the spring track (59..73) on the unbroken w=82 plane.
    cup = [(182, 82), (182, 23), (185, 20), (190, 20),
           (190, 23.8), (186.5, 23.8), (186.5, 32.2), (190, 32.2),
           (190, 37.8), (186.5, 37.8), (186.5, 46.2), (190, 46.2),
           (190, 101), (33, 101, 32), (33, 88, 32), (18, 88, 32),
           (18, 72, 32), (24.2, 72, 32), (24.2, 64, 32),
           (41, 64, 32), (44, 67, 32), (44, 76, 32),
           (46, 80, 32), (51, 82, 32)]
    # Clock the skirt vertices with the 56-sided sliding rings.
    r.swap(o, turn(o, cup, 56, 3*360/56))

    def rib(draft):
        # Swell into the skirt on a radius, so the corners run into the
        # skirt wall but never project through it. Limit the inward flare
        # at the spring. The two foot facets run out into the web at w=82.
        return mirror([(79-.30*draft, 0), (82-.4*draft, 11+.48*draft),
                       (90, 18+.82*draft), (100, 20+draft),
                       (111, 17+draft), (121, 11+draft),
                       (168, 11+draft), (175, 14+draft),
                       polar(185, 7+draft*.30)])

    angles = range(0, 360, 45)
    levels = [(56, rib(0)), (71, rib(2)), (78, rib(5)), (83, rib(12))]
    r.join(o, *(loft(o, levels, a) for a in angles))
    triangulate(o)
    trough = mirror([(124, 2), (127, 5), (167, 5), (170, 2)])
    r.cut(o, *(die(o, trough, 53, 61, a) for a in angles))
    # Rounded toes to the fields between the ribs. The 5 and 4 mm opposing
    # recesses leave 10 mm out of the original 19.
    field = mirror([(105, 0), (109, 8), (121, 15), (156, 29),
                    (165, 27), (171, 18), (173, 0)])
    r.cut(o, *(die(o, field, 80, 87, a+22.5) for a in angles))
    triangulate(o)
    mating_fields(o, 97, 104)
    drill(o, 12, 99, angles, 54, 103)
    r.paint(o, 'K.Steel', lambda p, n:
            (n[2] < -.99 and abs(p[2]-.072) < .0001) or
            (n[2] > .99 and abs(p[2]-.088) < .0001))


def plug_face():
    o = r['623']
    # Keep the 45 degree closure and the cap's seating annulus. Sink the
    # front between them, then leave a separate tapered pad for each bolt.
    section = [(40.2, 101), (190, 101), (172, 119), (172, 126),
               (169, 129), (150, 129), (150, 119), (147, 116),
               (58, 116), (55, 119), (40.2, 119)]
    r.swap(o, turn(o, section, 72, 22.5))
    pads = []
    for a in range(0, 360, 45):
        def pad(rad):
            return [(99+x, y) for x, y in (polar(rad, i*18) for i in range(20))]
        pads.append(loft(o, [(114, pad(29)), (119, pad(24))], a))
    r.join(o, *pads)
    mating_fields(o, 99, 107)
    r.holes(o)
    r.paint(o, 'K.Steel', lambda p, n: n[2] > .99 and
            (abs(p[2]-.129) < .0001 or abs(p[2]-.108) < .0001))


plug()
plug_face()


def injector_ring():
    o = r['604']
    # Same pitch as the stock, including the two thin rails either side
    # of the brick feet. Nothing interrupts the back or outside cylinder.
    section = [(174, -110), (284, -110), (284, -76), (281, -76),
               (281, -84), (255.5, -84), (255.5, -79), (251, -79),
               (251, -84), (174, -84)]
    r.swap(o, turn(o, section, 60))
    # The inclined igniter bores emerge at r211.7, 150 and 330 degrees.
    # Stop both half-grooves 16 mm to either side of their centre lines.
    grooves = [die(o, sector(206.5, 218.5, a+4.5, a+175.5, 35), -90, -81)
               for a in (-30, 150)]
    r.cut(o, *grooves)
    rays = []
    for a in range(10, 360, 20):
        start = 226 if a in (150, 330) else 214
        rays.append(die(o, rectangle(start, 248, 4.5), -89, -81, a))
    r.cut(o, *rays)
    # Includes all 36 diagonal feed passages from the back.
    r.holes(o)


def throat_ring():
    o = r['627']
    # The two straight cones of the blank would reach r201.27 at the
    # shoulder, outside the r197.6 nose. Roll the approach in before the
    # shoulder, keeping the skirt clear through w101 and the pinch at 103.
    section = [(261.92, 62), (283, 62), (283, 95.8), (197.6, 95.8),
               (197.6, 118), (191.98, 118), (188.6, 103), (190.45, 101),
               (191, 95.8), (193.8, 92), (202, 86), (222, 77)]
    r.swap(o, turn(o, section, 96))
    # Bricks run 0.1..29.9 degrees. Centre each 18 degree pad at 15+30k.
    pocket = sector(272, 289, -6, 6, 3)
    r.cut(o, *(die(o, pocket, 70, 88, a) for a in range(0, 360, 30)))


def inner_wall():
    o = r['605']
    # The seal and the injector ring limit the whole insertion path to r204.
    # Centre the flat cutters on facets, leaving 3.81 mm below each flute.
    # At 60 sides the bore's flats are at 196.73, clear of the 196.7 rings.
    section = [(176, -84), (204, -84, 72),
               (204, 56, 72), (200, 56, 60), (197, 53, 60),
               (197, -78, 60), (176, -78)]
    r.swap(o, turn(o, section, 48))
    floor = 204*cos(radians(2.5))-3
    flute = rectangle(floor, 210, 6)
    r.cut(o, *(die(o, flute, -60, 36, a+2.5) for a in range(0, 360, 10)))
    r.holes(o)


def rod_guide():
    o = r['602']
    # The little retaining lip at the bottom stops the first bush. The
    # spring bears on the uninterrupted inner part of the flange, r59..73.
    section = [(30, -122), (44, -122), (44, -110), (96, -110),
               (96, -98), (56, -98), (56, -60), (53, -58),
               (53, -32), (56, -30), (56, -15), (53, -13.5),
               (53, -6.5), (56, -5), (56, 8), (54, 10),
               (40, 10), (40, -119), (30, -119)]
    r.swap(o, turn(o, section, 40))
    scallop = sector(77, 101, -19, 19, 5)
    r.cut(o, *(die(o, scallop, -103, -95, a) for a in range(0, 360, 60)))
    drill(o, 5.2, 83, range(30, 360, 60), -113, -96)


def carbon_brick():
    o = r['625']
    r.body(o)
    # Follow the two chords of each half brick. Clip the four corners of
    # a field, carrying its middle fold through to the floor of the press.
    def stamp(back, low, high, other):
        radius = 280 if back else 256
        floor = radius + (-3 if back else 3)
        outside = radius + (4 if back else -4)
        gap = 3.5*180/(pi*radius)
        first = 0.1+2*gap
        last = 15-gap
        mid = 7.55
        def point(rad, angle, w):
            # Intersect a radial line with the original seven-degree flat.
            centre = (0.1+mid)/2 if angle < mid else (15+mid)/2
            rho = rad*cos(radians(3.725))/cos(radians(angle-centre))
            x, y = polar(rho, 30-angle if other else angle)
            return x, y, w

        rim = [(first, low+2), (first+.45, low), (mid, low),
               (last-.45, low), (last, low+2), (last, high-2),
               (last-.45, high), (mid, high), (first+.45, high), (first, high-2)]
        points = [point(rad, a, w) for rad in (outside, floor) for a, w in rim]
        faces = []
        bridge(faces, list(range(10)), list(range(10, 20)))
        for k in (0, 10):
            faces.append([k+i for i in (0, 1, 2, 7, 8, 9)])
            faces.append([k+i for i in (2, 3, 4, 5, 6, 7)])
        return mesh(o, points, faces)

    tools = []
    for other in (False, True):
        for w in range(-74, 35, 27):
            tools.append(stamp(False, w, w+20, other))
        tools.append(stamp(True, 2, 54, other))
    r.cut(o, *tools)
    r.holes(o)


injector_ring()
throat_ring()
inner_wall()
rod_guide()
carbon_brick()


def plug_spring():
    o = r['620']
    # Five and a half turns from +s to -s; the end treatment is mirrored about
    # w=-8. Over its first 18 degrees the design's wire bears on the flange
    # (w -98): there it stays within 0.6 of its place, ground 0.5 deep. After
    # that the end turn lies up to 1.9 closer to the flange than the open coil.
    spans = 110
    lower = [.5, .55, 1.1, 1.6, 1.9, 1.8, 1.5, 1.1, .7, .3]
    inward = {0: 0, 1: 2, 2: 1}      # the design's coil runs in chords of 30 degrees, 2.3 inside the circle

    def height(i):
        if i > spans//2:
            return -16-height(spans-i)
        return -91+166*i/spans-(lower[i] if i < len(lower) else 0)

    points, faces = [], []
    # Clock the octagon half a facet: the innermost chord of the open coil is at r59.98,
    # and the ground flats intersect the round wire at +/-sqrt(49-dz^2).
    for i in range(spans+1):
        w = height(i)
        for j in range(8):
            dr, dz = polar(7, 22.5+45*j)
            z = min(82, max(-98, w+dz))
            if z != w+dz:
                dr = (1 if dr > 0 else -1)*sqrt(49-(z-w)**2)
            x, y = polar(67.2-inward.get(min(i, spans-i), 0)+dr, 18*i)
            points.append((x, y, z))
        if i:
            start = 8*i
            bridge(faces, list(range(start-8, start)), list(range(start, start+8)))
    faces.extend([list(range(8)), list(range(8*spans, 8*spans+8))])
    spring = mesh(o, points, faces)
    for f in spring.polygons:
        f.use_smooth = len(f.vertices) == 4 and abs(f.normal.z) < .9999
    r.swap(o, spring)


def nose_cap():
    o = r['624']
    # From inside the hollow, down the snap skirt, over the seat and
    # around the crown. The annular nick bottoms 2 mm below the shoulders.
    section = [(35, 122), (35, 112), (40, 112), (40, 119), (46, 119),
               (46, 124), (44.8, 127), (41, 130), (36, 131.5),
               (35, 129.5), (33, 129.5), (32, 131.5), (26, 133.1),
               (19, 134.1), (12, 134.5)]
    r.swap(o, turn(o, section, 24, 7.5, solid=True))
    # Break through both radii, retaining 2.2 of full skirt below the seat.
    slot = rectangle(32, 43, .55)
    r.cut(o, *(die(o, slot, 110, 116.8, a) for a in range(0, 360, 90)))


def injector():
    o = r['606']
    # One outline, including the actual hex flats, the waist and a blind
    # mouth with a central pintle. The shank matches the ring's thread tool.
    section = [(10, -100, 14), (10, -84, 14),
               (14.5, -84, 6), (14.5, -76, 6), (13.5, -75, 6),
               (8, -75), (8, -72), (10, -71), (7, -66),
               (5, -66), (4.6, -70.5), (1, -66.7)]
    r.swap(o, turn(o, section, 20, centre=235, solid=True))


def guide_bush():
    o = r['603']
    # Keep all thirteen stations aligned, including both groove shoulders.
    # 21 sides give 546 triangles and a minimum bore of r24.029.
    section = [(39.9, -119), (39.9, -106.5), (38.4, -105), (38.4, -103),
               (39.9, -101.5), (39.9, -89), (26.1, -89), (24.3, -91),
               (24.3, -102), (25.8, -104), (24.3, -106), (24.3, -117),
               (26.1, -119)]
    r.swap(o, turn(o, section, 21))


plug_spring()
nose_cap()
injector()
guide_bush()
r.finish()
