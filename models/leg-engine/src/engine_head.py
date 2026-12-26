"""Calf engine head. All dimensions in engine s, t, w coordinates, mm."""
import sys
sys.path.insert(0, 'models/leg-engine/src')
from leg_engine import *
import math
from math import cos, sin, radians, sqrt, hypot, atan2, pi

r = Run('engine_head')
E = design.engine
at = E.at


def polar(rad, deg):
    a = radians(deg)
    return rad*cos(a), rad*sin(a)


def xyz(axis, u, v, h):
    if axis == 'x':
        return h, u, v
    if axis == 'y':
        return u, h, v
    return u, v, h


def mesh(o, pts, faces):
    m = bpy.data.meshes.new('head')
    m.from_pydata([r.local(o, E.P(*p)) for p in pts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.normal_update()
    bm.to_mesh(m)
    bm.free()
    m.update()
    return m


def loft(o, axis, levels, hollow=False):
    """Close a stack of outlines, returning inside for a through bore.
    Split flat turned shoulders across a diameter, including eccentric ones.
    """
    pts, faces, rings = [], [], []
    for h, line in levels:
        rings.append(list(range(len(pts), len(pts)+len(line))))
        pts.extend(xyz(axis, u, v, h) for u, v in line)
    if not hollow:
        faces.extend([rings[0], rings[-1]])
    for i in range(len(rings)-int(not hollow)):
        j = (i+1) % len(rings)
        a, b = rings[i], rings[j]
        if levels[i][0] == levels[j][0]:
            def half(loop, k):
                n = len(loop)//2
                return (loop+loop[:1])[k*n:(k+1)*n+1]
            for k in (0, 1):
                faces.append(half(a, k)+half(b, k)[::-1])
        else:
            assert len(a) == len(b)
            faces.extend((a[k-1], a[k], b[k], b[k-1]) for k in range(len(a)))
    return mesh(o, pts, faces)


def turn(o, axis, centre, profile, sides=24, hollow=False, phase=0):
    # Stations are (axial distance, radius[, sides[, eccentricity in w]]).
    levels = []
    for h, rad, *args in profile:
        n = args[0] if args else sides
        dv = args[1] if len(args) > 1 else 0
        line = [polar(rad, phase+360*i/n) for i in range(n)]
        levels.append((h, [(centre[0]+x, centre[1]+dv+y) for x, y in line]))
    return loft(o, axis, levels, hollow)


def die(o, axis, a, b, line):
    return loft(o, axis, [(a, line), (b, line)])


def bevel(o, width, choose=lambda p, d: True):
    """Break the outside of the blank before drilling its seats."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.dissolve_limit(bm, angle_limit=.0002, verts=list(bm.verts),
                             edges=list(bm.edges))
    bm.normal_update()
    edges = []
    for e in bm.edges:
        if e.is_convex and e.calc_face_angle(0) > .55:
            a, b = [1000*(v.co+Vector(r.parts[o.name].at)) for v in e.verts]
            if choose((a+b)/2, (a-b).normalized()):
                edges.append(e)
    if edges:
        bmesh.ops.bevel(bm, geom=edges, offset=width/1000, segments=1,
                        affect='EDGES', clamp_overlap=True, profile=.5)
    bm.normal_update()
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def rounded(bounds, rad, steps=3, inset=0):
    a, b, c, d = bounds
    line = []
    for x, y, start in ((b-rad, d-rad, 0), (a+rad, d-rad, 90),
                        (a+rad, c+rad, 180), (b-rad, c+rad, 270)):
        for k in range(steps+1):
            u, v = polar(rad-inset, start+90*k/steps)
            line.append((x+u, y+v))
    return line


def field(o, axis, surface, depth, bounds, rad, draft, steps=3, place=None):
    # Continue the draft past the face, leaving no seam at the mouth.
    def line(inset):
        pts = rounded(bounds, rad, steps, inset)
        return [place(u, v) for u, v in pts] if place else pts
    return loft(o, axis, [(surface-math.copysign(2, depth), line(-2*draft/abs(depth))),
                          (surface+depth, line(draft))])


def valve():
    o = r['616']
    r.body(o)
    # 54 x 84 x 121. Rear flats take 18 by 15, still over 13 to the
    # r15 chamber. Extend both ends of each diagonal outside the casting.
    r.cut(o, *(die(o, 'z', -296, -230,
                  [(32+s*x, y) for x, y in [(30, 63), (5.4, 63), (30, 83.5)]])
               for s in (-1, 1)))
    bevel(o, 1.5)
    # Faces at 5 and 59. The floors at 10 and 54 leave 7 to the chamber,
    # 7.6 to the nearest screw counterbore in t and a 24-wide flow band.
    for face, depth in ((5, 5), (59, -5)):
        r.cut(o, *(field(o, 'x', face, depth, (64, 124, a, b), 5, 1.15)
                   for a, b in ((-288, -272), (-248, -237))))
    # At the nearer screw sqrt(7.6²+12²)-6-4.2 = 4.0. The central r7
    # passage keeps 4.44. Roll out 6 before the seal recess at -175.
    for t, start in ((150, -238), (122, -235)):
        section = [(start, 3), (start+1, 5), (start+3.75, 6),
                   (-185, 6), (-182.5, 5.3), (-181, 3)]
        r.cut(o, *(turn(o, 'z', (s, t), section, 14, phase=180/14)
                   for s in (21.6, 42.4)))
    r.holes(o)
    r.paint(o, 'K.Steel', lambda p, n:
            (n[1] > .999 and abs(p[1]-.150) < .0001) or
            (n[2] > .999 and abs(p[2]+.173) < .0001))


def stand():
    o = r['609']
    r.body(o)
    # 168 across the feet, 93 high, bridge 18 thick. Slope 5 by 7
    # from (53,-266) to (58,-259), above the r4 drilling at (48,-252).
    r.cut(o, *(die(o, 'y', 16, 40, [(s*x, z) for x, z in
                  ((51, -268.8), (61, -268.8), (61, -254.8))]) for s in (-1, 1)))
    bevel(o, 1.5)
    for s in (-1, 1):
        # A radiused 12 x 12 knee within the trial gusset, over t20..36.
        # Starts 7 outside the bearing and dies 3.5 before the leg fields.
        def knee(k):
            return [(s*x, z) for x, z in
                    [(28+k, -240), (42, -240), (42, -226-k),
                     (40, -226-k), (38.6+k*.35, -231-k*.65),
                     (35+k*.65, -234.8-k*.35), (28+k, -238)]]
        r.join(o, loft(o, 'y', [(20, knee(2)), (22, knee(0)),
                                (34, knee(0)), (36, knee(2))]))
        # 3.5 rails, 18-2*5 = 8 web. Stop 6 above the foot and 14
        # below the transverse screw wall. The bridge faces stay full.
        a, b = sorted((43.5*s, 54.5*s))
        r.cut(o, *(field(o, 'y', y, d, (a, b, -234, -187), 4.8, 1.3)
                   for y, d in ((19, 5), (37, -5))))
    r.holes(o)


def crankshaft():
    o = r['612']
    # 118 overall. Turn the blind r4 socket and both r10 journals with
    # their runouts. The eccentric r9 pin fits the disc by 22-12-9 = 1.
    # Split the web faces on the line of eccentricity, through both axes.
    section = [(-62, 9.05), (-61.05, 10), (-20, 10), (-19.3, 9),
               (-17.9, 9), (-17.2, 10), (-17, 10), (-17, 21.2),
               (-16.2, 22), (-9, 22), (-9, 9, 24, 12), (9, 9, 24, 12),
               (9, 22), (16.2, 22), (17, 21.2), (17, 10),
               (17.2, 10), (17.9, 9), (19.3, 9), (20, 10),
               (55.3, 10), (56, 9.3), (56, 4, 16), (26, 4, 16)]
    r.swap(o, turn(o, 'y', (0, -266), section, 24, phase=90))
    # Keep 2.5 solid behind the fan, at least 4 lateral to the pin,
    # and 3 clear of the journal. Round the root where the fan widens.
    for side in (-1, 1):
        r.cut(o, *(field(o, 'y', side*17, -side*5.5,
                         (13, 26, -268, -240), 3.6, .65, 2,
                         place=lambda x, z: (s*x, z)) for s in (-1, 1)))
    # The motor flat is 2 deep, ending 20 short of the relief.
    r.cut(o, r.solid('box', -.014, .014, -.064, -.040, -.280, -.274, on=o))
    r.paint(o, 'K.Chrome', lambda p, n: abs(p[1]) >= .020 and abs(n[1]) < .01
            and hypot(p[0], p[2]+.266) > .0097)


def connecting_rod():
    o = r['610']
    r.body(o)
    bevel(o, .85)
    # 50 x 16 big end, 14 x 16 shank. Leave 3 either side and 10
    # through the web, 6 to the crank bore and 6.5 to the hinge bore.
    r.cut(o, *(field(o, 'y', y, d, (-4, 4, -239, -219.5), 3.95, .7, 5)
               for y, d in ((-8, 3), (8, -3))))
    r.holes(o)


def rod_cap():
    o = r['614']
    r.body(o)
    bevel(o, .75)
    # Back 26 x 16, pocket 20 x 10. Leave 3 all round, 5 to the pin
    # at -263 and 3.8 laterally to the two r4.2 cap screws.
    r.cut(o, field(o, 'z', -273, 5, (-10, 10, -5, 5), 3.5, .9, 4))
    r.holes(o)


valve()
stand()
crankshaft()
connecting_rod()
rod_cap()


def yoke():
    o = r['608']
    # 8 thick. Draw the two arms and three round lands as one perimeter.
    # Each arm runs sqrt(26²+68²) along d from (6,28), with n to its right.
    length = hypot(26, 68)
    dx, dy = 26/length, 68/length

    def arm(u, v):
        return 6+dx*u+dy*v, 28+dy*u-dx*v

    def outline(k):
        # Parallel inset on the two 1.5 bevels. Re-intersect the eye
        # circles with the rails there, keeping the full r34 and r14 belts.
        width, hub, eye = 11-k, 34-k, 14-k
        u = sqrt(hub**2-(6*dy-28*dx+width)**2)-(6*dx+28*dy)
        root = arm(u, width)
        phi = atan2(root[1], root[0])
        half = [root]
        rail = [(14, 11), (18, 9.1), (22, 8),
                (45, 8), (49, 9.1), (52, 11)]
        half.extend(arm(a, b-k) for a, b in rail)
        start = -math.acos(width/eye)
        for j in range(18):
            angle = start+(pi-2*start)*j/17
            half.append(arm(length+eye*sin(angle), eye*cos(angle)))
        half.extend(arm(a, k-b) for a, b in reversed(
            [(28, 11), (32, 9.1), (36, 8)]+rail[3:]))
        crotch = arm((width*dy-6)/dx, -width)
        arc = [(hub*cos(a), hub*sin(a)) for a in
               (pi-phi+(pi+2*phi)*i/28 for i in range(1, 28))]
        return half+[(0, crotch[1])]+[(-x, y) for x, y in reversed(half)]+arc

    r.swap(o, loft(o, 'z', [(-193, outline(1.5)), (-191.5, outline(0)),
                            (-186.5, outline(0)), (-185, outline(1.5))]))
    # Waist is 16 across. The trough leaves two 4 rails and 6 through,
    # stops 13.8 before the M10 and starts over 21 beyond the r22.5 bore.
    for s in (-1, 1):
        def place(u, v):
            x, y = arm(u, v)
            return s*x, y
        r.cut(o, field(o, 'z', -185, -2, (16, 54, -4, 4), 3.8, .65, 3, place))
    # 90 points per perimeter, two 32-vertex fields and 176 bore
    # vertices. With three through holes this gives 1,208 triangles.
    r.cut(o, *(turn(o, 'z', centre, [(-196, q), (-182, q)], n)
               for centre, q, n in (((0, 0), 22.5, 40), ((32, 96), 5, 24),
                                     ((-32, 96), 5, 24))))


def throttle_rod():
    o = r['607']
    # 333 end to end. Full r24 at both bushes and right up to the
    # thread seat. The 1.9 ring track leaves r20.6 around the 17 slot.
    section = [(-198, 22.3), (-194.8, 22.3), (-194.8, 20.6),
               (-192.9, 20.6), (-192.9, 22.3), (-185, 22.3),
               (-185, 24), (-62, 24), (-59.5, 21.5), (-26.5, 21.5),
               (-24, 24), (72, 24), (72, 18), (115, 18), (116, 17)]
    r.swap(o, turn(o, 'z', (0, 0), section, 40))

    # Forge the cheeks as one before slitting. They overlap 2 into the
    # collar, 1.2 short of the track. Keep 4 beyond the pin, 7 beside it.
    def cheek(k):
        return [(-13+k, -196), (-13+k, -212+.4*k), (-8.8+.4*k, -217+k),
                (8.8-.4*k, -217+k), (13-k, -212+.4*k), (13-k, -196)]
    r.join(o, loft(o, 'y', [(-18, cheek(1.5)), (-16.5, cheek(0)),
                            (16.5, cheek(0)), (18, cheek(1.5))]))
    # 9.5 per cheek, 5 of uncut collar above the end of the slot.
    r.cut(o, r.solid('box', -.030, .030, -.0085, .0085, -.230, -.190, on=o))
    r.cut(o, turn(o, 'y', (0, -207), [(-21, 6), (21, 6)]))
    r.paint(o, 'K.Steel', lambda p, n: p[2] < -.185001)


def bearing_cap():
    o = r['613']
    r.body(o)
    # 48 crown, 84 across the lugs. Clip from (15,-293) to (24,-284),
    # leaving the joint and screw pads at -266 and -280 full.
    r.cut(o, *(die(o, 'y', 17, 39, [(s*x, z) for x, z in
                  ((13, -295), (27, -295), (27, -281))]) for s in (-1, 1)))
    # 27-3-21 = 3 above the bearing either side of a 5-wide spine.
    # Both tools run through the shoulders, 10 above the screws.
    r.cut(o, *(r.solid('box', -.027, .027, a, b, -.296, -.290, on=o)
               for a, b in ((.017, .0255), (.0305, .039))))
    bevel(o, .75)
    r.holes(o)


def hand_knob():
    o = r['615']
    # 14 thick. The dish leaves 3 outside the bore and 6 above the
    # slot floor at 47.5. Keep the thin back rim intact beside the stop.
    section = [(42, 10), (42, 29.5), (42.5, 30), (55, 30), (56, 29),
               (56, 23), (55.3, 22.3), (53.5, 21.9), (53.5, 14.1),
               (55.3, 13.7), (56, 13), (56, 10.6), (55.4, 10)]
    r.swap(o, turn(o, 'y', (0, -266), section, 32, hollow=True))
    # Cut the back track as a continuous sweep of the r3.2 stop,
    # centred on the dowel's (18,18) at shut. Preserve the end stops.
    pitch, radius = hypot(18, 18), 3.2
    track = []
    for end, direction in ((45, 1), (195, -1)):
        for i in range(31):
            track.append(polar(pitch+direction*radius, end+direction*5*i))
        angle = end+direction*150
        cx, cy = polar(pitch, angle)
        for i in range(1, 12):
            x, y = polar(direction*radius, angle+15*i)
            track.append((cx+x, cy+y))
    r.cut(o, die(o, 'y', 40, 47.5, [(x, z-266) for x, z in track]))
    # The eight grips bottom at r27, 4 clear of the dish. Stop 2.1
    # before the slot, easing the blind end into the rim.
    cutters = []
    for i in range(8):
        x, z = polar(35, 22.5+45*i)
        cutters.append(turn(o, 'y', (x, z-266),
                            [(49.6, 7.1), (50.5, 8), (58, 8)]))
    r.cut(o, *cutters)


yoke()
throttle_rod()
bearing_cap()
hand_knob()


def motor():
    o = r['630']
    # 93 can + 10 plate. A two-deep pressed end inside the lid rim,
    # then a 3-wide seam, 4 clear of the cooling slots. The blind shaft
    # socket stops at -66, leaving 72 behind it to the dished centre.
    section = [(-138, 20), (-140, 22), (-140, 28.5), (-138.5, 30),
               (-136, 30), (-136, 28), (-133, 28), (-133, 30), (-47, 30)]
    r.swap(o, turn(o, 'y', (0, -266), section))
    # The plate meets the can at -47. Keep the mounting plane, open
    # screw seats at s +/-48 and locating hole at (-18,-248) as drawn.
    plate = [(-52, -266.5), (-50.5, -268), (50.5, -268), (52, -266.5),
             (52, -239.5), (50.5, -238), (-50.5, -238), (-52, -239.5)]
    r.join(o, die(o, 'y', -47, -37, plate))
    # Slot floors at r26.6, 16.6 outside the socket. The pair beside
    # 180 degrees leave 60*sin(20.9°-asin(4.9/30)) = 12 for the cable.
    for i in range(10):
        angle, width = {4: (159.1, 9.8), 5: (200.9, 9.8)}.get(i, (18+36*i, 12.8))
        c, s = polar(1, angle)
        levels = []
        for q, draft in ((26.6, .65), (33, -.6)):
            line = rounded((-129, -72, -width/2, width/2), 2.35, 2, draft)
            levels.append((q, line))
        # Build in radial, axial and tangential coordinates.
        pts = [(q*c-v*s, t, -266+q*s+v*c) for q, line in levels for t, v in line]
        n = len(line)
        faces = [list(range(n)), list(range(n, 2*n))]
        faces.extend((j, (j+1) % n, n+(j+1) % n, n+j) for j in range(n))
        r.cut(o, mesh(o, pts, faces))
    r.holes(o)


def clipped(a, b, c, d, k):
    return [(a+k, c), (b-k, c), (b, c+k), (b, d-k),
            (b-k, d), (a+k, d), (a, d-k), (a, c+k)]


def igniter_box():
    o = r['633']
    # 48 x 60 moulding, 70 high. Keep 0.5 beyond each side of the
    # plug on the lid. Its two ends retreat 5, still 5 beyond the plug.
    def body(side=0, end=0, clip=1.5):
        return clipped(-140+side, -92-side, -72+end, -12-end, clip)
    levels = [(-243, body(1.5, 5, .7)), (-241.5, body(0, 3.5)),
              (-238, body()), (-236, body()), (-235.6, body(1.7, 1.7)),
              (-234.4, body(1.7, 1.7)), (-234, body()), (-173, body())]
    r.swap(o, loft(o, 'z', levels))
    # Two ears on the same deck. Each screw has 4.8 to the outer end
    # and 8.8 to either side. Overlap the moulding 4 inside each end.
    for t in (-88, -16):
        rim = clipped(-128, -104, t, t+20, 2.5)
        top = clipped(-127, -105, t+1, t+19, 1.9)
        r.join(o, loft(o, 'z', [(-179, top), (-178, rim), (-173, rim)]))
    # 5 slots leave 4 ribs of 6. Stop 4 before the lid seam, 7
    # before the deck. The floor is 15.8 outboard of either screw.
    r.cut(o, *(field(o, 'x', -140, 5, (a, a+5, -230, -180), 2.2, .65, 3)
               for a in range(-66, -21, 11)))
    r.holes(o)


def igniter():
    r.as_drawn(632, 'sealed ceramic, all of it seat or thread')
    o = r['632']
    # Keep the original slant and hex clocking. Only .5 off the rims
    # of the r13 hex, r7.9 shank and r5 tip. No internal cuts.
    r.body(o)
    bevel(o, .5)
    origin = Vector(E.IGN(150, -187))
    axis = (Vector(E.IGN(150, -82))-origin).normalized()
    length = (Vector(E.IGN(150, -181.5))-origin).length
    r.paint(o, 'K.Steel', lambda p, n: (Vector(p)-origin).dot(axis) <= length+.00001)


def cover_post():
    o = r['638']
    # Across flats 28*cos(30) = 24.25. The cones meet each actual
    # spanner flat on a curve. At the blind thread end (-268) the
    # minimum radius is 12.12, giving 4.12 wall. The far cone runs
    # out at -181.34, 8.34 before the r8 male thread.
    pts, rings, faces = [], [], []
    for w, radius, slope in [(-268, 8, 0), (-299.3, 8, 0), (-300, 8.7, 0),
                             (-300, -13.2, 0), (-299.2, -14, 0),
                             (-262, -14, -1), (-262, 9, 0),
                             (-190, 9, 0), (-190, -14, 1),
                             (-173.8, -14, 0), (-173, -13.2, 0),
                             (-173, 8, 0), (-154.8, 8, 0), (-154, 7.2, 0)]:
        # Four intervals per flat along the conical cut. Just the
        # corners on the four straight hexagonal rims (264 vertices).
        ring = []
        for angle in range(0, 360, 60 if radius < 0 and not slope else 15):
            q = radius if radius > 0 else -radius*cos(pi/6)/cos(radians(angle % 60-30))
            x, y = polar(q, angle)
            ring.append(len(pts))
            pts.append((159+x, y, w+slope*(q-9)*sqrt(3)))
        rings.append(ring)
    faces.extend((rings[0], rings[-1]))
    for a, b in zip(rings, rings[1:]):
        # The unequal pairs are planar shoulders or the six flats.
        # Span each flat with one polygon up to the cone intersection.
        count = min(len(a), len(b))
        for j in range(count):
            def span(loop):
                step = len(loop)//count
                return (loop+loop[:1])[j*step:(j+1)*step+1]
            faces.append(span(a)+span(b)[::-1])
    r.swap(o, mesh(o, pts, faces))


motor()
igniter_box()
igniter()
cover_post()

def swept(o, r, pts, sizes, bend=12, sides=8):
    """A cable through pts (mm), its corners rounded to `bend`; sizes: [(mm from its start, or from its end if below 0, radius), ...] in order, two at one place for a step."""
    pts = [Vector(p) for p in pts]; path = [pts[0]]
    for i in range(1, len(pts)-1):
        a, p, b = pts[i-1], pts[i], pts[i+1]; u, v = (a-p).normalized(), (b-p).normalized(); half = u.angle(v)/2
        cut = min(bend/math.tan(half), (a-p).length*(.9 if i == 1 else .48), (b-p).length*(.9 if i == len(pts)-2 else .48)); rad = cut*math.tan(half); mid = p+(u+v).normalized()*rad/math.sin(half)
        x, y = (p+u*cut-mid).normalized(), (p+v*cut-mid).normalized(); all_ = x.angle(y); n = max(1, math.ceil(math.degrees(all_)/20)); w = (y-x*x.dot(y)).normalized()
        path += [mid+rad*(x*math.cos(all_*k/n)+w*math.sin(all_*k/n)) for k in range(n+1)]
    path.append(pts[-1]); at_ = [0]
    for a, b in zip(path, path[1:]): at_.append(at_[-1]+(b-a).length)
    size = [(d if d >= 0 else at_[-1]+d, q) for d, q in sizes]+[(at_[-1], sizes[-1][1])]
    def radius(d):
        for (a, p), (b, q) in zip(size, size[1:]):
            if a <= d < b: return p+(q-p)*(d-a)/(b-a)
        return size[-1][1]
    stop = sorted(size+[(d, radius(d)) for d in at_ if all(abs(d-e) > .4 for e, _ in size)], key=lambda s: s[0]); rings, side = [], None      # sorted() keeps the two of a step in their order
    for d, q in stop:
        i = min(max(j for j in range(len(at_)) if at_[j] <= d+1e-6), len(path)-2); k = (path[i+1]-path[i]).normalized(); c = path[i]+k*(d-at_[i])
        if i and d-at_[i] < 1e-3: k = (k+(path[i]-path[i-1]).normalized()).normalized()
        side = (side or k.orthogonal()); side = (side-k*side.dot(k)).normalized(); up = k.cross(side)
        rings.append([c+q*(side*math.cos(2*math.pi*j/sides)+up*math.sin(2*math.pi*j/sides)) for j in range(sides)])
    bm = bmesh.new(); V_ = [[bm.verts.new(p/1000-Vector(r.parts[o.name].at)) for p in ring_] for ring_ in rings]; bm.faces.new(V_[0]); bm.faces.new(V_[-1])
    for a, b in zip(V_, V_[1:]):
        for j in range(sides): bm.faces.new((a[j], a[(j+1) % sides], b[(j+1) % sides], b[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); m = bpy.data.meshes.new('cable'); bm.to_mesh(m); bm.free(); return m


def arc(w, *degrees): return [tuple(1000*c for c in at(181, a, w)) for a in degrees]
def ig(a, w): return tuple(1000*c for c in E.IGN(a, w))
LEADS = [[(-98, -52, -252), (-84, -60, -254), (-62, -92, -264), (-50, -100, -266), (-30.1, -100, -266)],                                     # to the motor
         [(-128, -28, -252), (-130, -8, -252), (-132, 25, -225), ig(150, -200), ig(150, -187.2)],                                           # to the near igniter
         [(-134, -52, -252), (-150, -56, -250), *arc(-232, 202), *arc(-205, 218, 233, 248, 263, 278, 293, 308, 322), ig(330, -200), ig(330, -187.2)],      # round the edge to the far one
         [(-104, -28, -252), (-101, -8, -252), (-97, 60, -228), (-112, 125, -222), *arc(-222, 125, 112, 101), (-14, 167, -205), (-9.1, 167, -205)]]      # to the contact post


def loom(r):
    r.together(635, 'soft, and the last piece on its page')
    o = r['635']
    # 44 x 38 x 17.9. Three off the top all round. Keep the original
    # underside at -243.1 and the four tested sweep origins buried by 4.
    rim = clipped(-138, -94, -62, -24, 1.8)
    lid = clipped(-135, -97, -59, -27, .8)
    r.swap(o, loft(o, 'z', [(-261, lid), (-258, rim), (-243.1, rim)]))
    # 15.4 under the field. Grips leave 4 to its sides and 3.9 to
    # the underside, ending before the two cables on the opposite end.
    r.cut(o, field(o, 'z', -261, 2.5, (-131, -101, -55, -31), 4, .8))
    r.cut(o, *(field(o, 'x', face, depth, (-43, -29, -265, -247), 3.6, .7)
               for face, depth in ((-138, 3), (-94, -3))))
    sizes = [(0, 4), (2, 4), (2, 7), (5, 7), (15, 4.4), (15, 4),
             (-15, 4), (-15, 6.5), (-12, 6.5), (-12, 7.6), (-9, 7.6),
             (-9, 6.5), (-6, 6.5), (-6, 7.6), (-3, 7.6), (-3, 6.5)]
    r.join(o, *(swept(o, r, p, sizes) for p in LEADS))


def needle():
    o = r['618']
    # 78 overall. Match the drawn 12.1 head, 6-long cone and 4.95
    # shank. Waist ends 3 before the yoke, 26 beyond the sleeve.
    profile = [(-262, 11.55), (-261.45, 12.1), (-256, 12.1),
               (-250, 5.5), (-250, 4.95), (-206, 4.95), (-205, 4),
               (-197, 4), (-196, 4.95), (-184.5, 4.95), (-184, 4.45)]
    r.swap(o, turn(o, 'z', (32, 96), profile))
    # Slot 2.4 wide and 3 deep, through both edges. The nearest notch
    # leaves 10.4*sin(30)-2*cos(30)-1.2 = 2.27 beside it.
    r.cut(o, r.solid('box', .017, .047, .0948, .0972, -.265, -.259, on=o))
    tools = []
    for i in range(6):
        c, s = polar(1, 30+60*i)
        # Run through the rim and fade out in the first half millimetre
        # of the taper, well before the end of the trial notch at -255.
        def notch(q):
            return [(32+x*c-y*s, 96+x*s+y*c) for x, y in
                    ((q, -2), (16, -2), (16, 2), (q, 2))]
        tools.append(loft(o, 'z', [(-264, notch(10.4)), (-256.4, notch(10.4)),
                                   (-255, notch(12.8))]))
    r.cut(o, *tools)


def feed_pipe():
    o = r['640']
    # 81.9 through the cover. The r9 passage leaves 2 at the first
    # seal and 1.9 inside the face seal, so neither seal lip is bevelled.
    # Both 45-degree ramps lie within 156..178, 2.5 under the waist.
    section = [(133, 9.55), (133, 12.4), (133.6, 13),
               (137.8, 13), (137.8, 11), (141.2, 11), (141.2, 13),
               (156, 13), (157.5, 11.5), (176.5, 11.5), (178, 13),
               (207, 13), (207, 16.35), (207.65, 17), (214.25, 17),
               (214.9, 16.35), (214.9, 13.4), (212.4, 13.4),
               (212.4, 10.9), (214.9, 10.9), (214.9, 9), (133.55, 9)]
    r.swap(o, turn(o, 'y', (32, -260), section, hollow=True))


def valve_plug():
    o = r['619']
    # 6 hex + 6 thread. Dish leaves 4 before the thread, over 8 to
    # each spanner flat. Both round sections clocked to the hex corners.
    section = [(-298, 8.4), (-300, 9), (-300, 19.25, 6), (-299.25, 20, 6),
               (-294, 20, 6), (-294, 15), (-288.6, 15), (-288, 14.4)]
    r.swap(o, turn(o, 'z', (32, 96), section))


def contact_post():
    o = r['634']
    # 18 x 28 x 41. Draw the grooves round three faces, keeping the
    # inner face at 153. Screw at 159 retains 2.8 behind and 4.3 on
    # each flank. Start 3.8 past the r4.2 socket and past the loom tip.
    def band(inset=0, edge=0):
        d = inset+edge
        return clipped(-9+d, 9-d, 153+edge, 181-d, .9-.4*edge)
    levels = [(-214, band(edge=.6)), (-213.4, band())]
    for w in (-192, -183):          # the loom's tip bears on the outer face up to about -195
        levels.extend([(w-2, band()), (w-1.5, band(1.5)),
                       (w+1.5, band(1.5)), (w+2, band())])
    levels.extend([(-173.6, band()), (-173, band(edge=.6))])
    r.swap(o, loft(o, 'z', levels))
    r.holes(o)


def contact_plug():
    r.as_drawn(641, 'a plain plug, all of it seat')
    o = r['641']
    # 11 of r4 in the socket and 44 of r9 through the cover. Both
    # end rims broken .5, the locating shoulder full to the small stem.
    section = [(171, 3.5, 14), (171.5, 4, 14), (182, 4, 14),
               (182, 8.5), (182.5, 9), (225.5, 9), (226, 8.5)]
    r.swap(o, turn(o, 'y', (0, -205), section))


def rod_pin():
    o = r['611']
    # 42 x 12. No taper on the bearing surface. The drill leaves
    # 3.5 wall and each lead-in leaves 2.75 at its widest point.
    # The drilling has 14 sides: nobody looks down it once the rings are on.
    section = [(-21, 6), (21, 6), (21, 3.25, 14), (20.25, 2.5, 14),
               (-20.25, 2.5, 14), (-21, 3.25, 14)]
    r.swap(o, turn(o, 'y', (0, -207), section, hollow=True))
    r.holes(o)      # the two grooves of its retaining rings


def needle_sleeve():
    r.as_drawn(617, 'a plain sleeve 8 long')
    o = r['617']
    # 2.95 wall, 2.45 at the two .5 breaks. Full-length r5.05 bore.
    section = [(-240, 7.5), (-239.5, 8), (-232.5, 8), (-232, 7.5),
               (-232, 5.05, 22), (-240, 5.05, 22)]
    r.swap(o, turn(o, 'z', (32, 96), section, hollow=True))


loom(r)
needle()
feed_pipe()
valve_plug()
contact_post()
contact_plug()
rod_pin()
needle_sleeve()
r.finish(budgets={'LG-635': 3400})
