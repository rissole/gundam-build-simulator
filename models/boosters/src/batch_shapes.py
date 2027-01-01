"""Recover the closed shapes behind the boosters' drawing conventions."""
from boosters import *


# Radius and slope along each hot tube's crest at the three hoop heights.
LANDS = ((.611242, 45/133), (.6801515, .2278955), (.7316785, .2))


def prepare(mine):
    # The strap drawing stops at the centre of each end. Its depth test uses
    # distance from a segment, so the missing tip is round on both leaves.
    if '301' in mine:
        import band
        ribbon = D.of('BP-301')[0][1].piece.add[0]
        ends = [tuple((f[0][i]+f[1][i])/2 for i in range(2)) for f in ribbon.faces[-2:]]
        caps = [D.solid(band.post(*point, *band.TALL, band.TH/2, m=12)) for point in ends]
        ribbon.spec = ('join', [D.solid(ribbon), *caps])

    if '302' in mine:
        import band
        shoe = D.of('BP-302')[0][1].piece
        # Each half-jaw omits its mating face along the bend. Close the
        # convex legs separately before joining the two halves.
        for leg in shoe.add[:6]:
            leg.spec = ('hull', list(dict.fromkeys(v for f in leg.faces for v in f)))
        # band.channel is a distance test with no faces. It cuts everything
        # outside the round back between the two ears.
        slot = shoe.cut[0]
        box = D.kit.box(*(x for a in zip(slot.lo, slot.hi) for x in a))
        radius = band.R-band.TH/2-.0003
        back = ('turn', (*band.BACK, slot.lo[2]-.001), band.UP,
                [(0, radius), (.052, radius), (.052, 0), (0, 0)], 128)
        slot.spec = ('cut', D.solid(box), [back])

    # The 11.9 mm shoulder and 10 mm nose of the pivot screw have only
    # 0.1 mm radial clearance. At 32 facets the flats of both bores
    # leave at least 0.042 mm at every angle, with unchanged radii.
    for key in ('303', '309'):
        if key in mine:
            pivot = D.of('BP-'+key)[0][1].piece.cut[0]
            pivot.spec = (*D.solid(pivot)[:-1], 32)

    if '386' in mine:
        # The 12-degree chords of the drawn liner cut into the 150 mm axle.
        # Match the 6-degree cup and cap chords. At the same design radii
        # even the middle of a bore flat now clears the axle by 0.094 mm.
        import arms
        shell = D.of('BP-386')[0][1].piece
        def point(a, radius):
            return tuple(v*radius for v in arms.cs(a))
        wedges = [arms.prism([point(a, .1503), point(a, .1549),
                              point(a-6, .1549), point(a-6, .1503)],
                             'x', .765, .860) for a in range(0, -180, -6)]
        shell.add[:] = D.kit.on_booster(wedges)

    # bell.drilled describes all 72 ports by one distance function and
    # supplies no faces. Preserve each port and check its own wall.
    for key in ('257', '261', '266'):
        if key in mine:
            import bell
            p = D.of('BP-'+key)[0][1].piece
            ports = p.cut[0]
            row = bell.foot if key == '266' else bell.seat
            p.cut[:1] = [bell.post(a+step, radius, ports.lo[2], ports.hi[2], bore)
                         for step in range(0, 360, 30) for a, radius, bore in row]

    # Include the contact lands in the machined hoop reference, so
    # the seat and wall checks measure their final bearing surfaces.
    for i, key in enumerate(('263', '264', '265')):
        if key not in mine:
            continue
        import bell
        piece = D.of('BP-'+key)[0][1].piece
        # Twelve contact lands per half. Match each outside hot tube's
        # crest in the exported BP-262, including the relieved bend at
        # 800 mm. Each plane sits within one micron of the tube.
        radius, slope = LANDS[i]
        z = bell.HOOPS[i]
        section = [(radius + d*slope + width, z-d)
                   for d, width in ((-.008, 0), (.008, 0), (.008, .0035), (-.008, .0035))]
        land = bell.prism(section, 'y', -.003, .003)
        pads = [bell.spin([land], bell.LUG[i]+step+a)[0]
                for step in range(0, 180, 30) for a in (11.25, 18.75)]
        piece.add.extend(pads)

    # At the tank wall, 7.5-degree chords lose 1.03 mm. Recover both
    # radii at each end of a spun sheet, including the taper of the inner
    # wall and its matching seat. The outer wall already uses turned rods.
    for key in ('565', '566', '569'):
        if key not in mine:
            continue
        piece = D.of('BP-'+key)[0][1].piece
        for shape in [piece.add[0]] + [c for c in piece.cut if D.solid(c)[0] == 'faces']:
            _, faces = D.solid(shape)
            a, b = shape.lo[2], shape.hi[2]
            ends = {a: set(), b: set()}
            for face in faces:
                for x, y, z in face:
                    ends[z].add(round(math.hypot(x, y), 9))
            inner_a, outer_a = sorted(ends[a])
            inner_b, outer_b = sorted(ends[b])
            shape.spec = ('turn', (0, 0, 0), (0, 0, 1),
                          [(a, outer_a), (b, outer_b), (b, inner_b), (a, inner_a)], 0)

    if '574' in mine:
        # Halve the angular step on this rolled quarter. With the drawing's
        # 7.5-degree chords the inner wall protrudes into the fan seat path.
        from topframe import cone
        panel = D.of('BP-574')[0][1].piece.add[0]
        _, faces = D.solid(panel)
        ring = [(z, math.hypot(x, y), math.degrees(math.atan2(y, x)))
                for face in faces for x, y, z in face]
        a, b = panel.lo[2], panel.hi[2]
        def radius(fn):
            lo, hi = (fn(r for z, r, _ in ring if z == level) for level in (a, b))
            return lambda z: lo+(z-a)*(hi-lo)/(b-a)
        angles = [phi for _, _, phi in ring]
        panel.spec = D.solid(cone(min(angles), max(angles), a, b, radius(min), radius(max), step=3.75))

    if '681' in mine:
        # The catch spring drawing uses six spaced rings connected by four
        # straight wires. Check the helix in the same annular sleeve used for
        # the lift springs, spanning the ring stack and the wires' ends.
        p = D.of('BP-681')[0][1].piece
        _, at, way, profile, _ = D.solid(p.add[0])
        h = max(a.hi[0] for a in p.add)-at[0]
        p.add = [D.kit.rod(at, way, h, profile[0][1], profile[-1][1], m=18)]


def finish_exposed(r, o):
    """Leave each sleeve's full bore against the rings and air passage.
    Break the jaws and cheeks but keep both brackets’ hinge ends flat."""
    import bmesh
    p = r.parts[o.name]
    first = p.piece.add[0]
    if o.name == 'BP-303':
        def exposed(v):
            return (v.co[:] * p.F + p.home)[0] >= first.lo[0]-1e-6
    elif o.name == 'BP-304':
        def exposed(v):
            return (v.co[:] * p.F + p.home)[0] <= first.hi[0]+1e-6
    else:
        _, _, _, profile, _ = D.solid(first)
        bore = min(rad for _, rad in profile)
        def exposed(v):
            x, y, _ = v.co[:] * p.F + p.home
            return math.hypot(x, y) > bore + .0001
    r.body(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    edges = [e for e in bm.edges if e.is_manifold and e.calc_face_angle_signed(0) > .5
             and all(exposed(v) for v in e.verts)]
    bmesh.ops.bevel(bm, geom=edges, offset=.0004, segments=1, affect='EDGES', clamp_overlap=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=5e-6)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=5e-6)
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    r.holes(o)


# The straight portions of each wire, by index in the design's added solids.
# A range stops before the balls used to draw its bends. Some leads have a
# second branch or a short straight tail through the connector.
WIRES = {
    '176': [(2, 5)],
    '564': [(2, 6)],
    '572': [(2, 4)],
    '588': [(2, 7), (11, 12)],
    '432': [(0, 3), (5, 13), (22, 23)],
    '433': [(0, 3)],
    '616': [(3, 7), (10, 13)],
    '732': [(0, 10)],
    '740': [(0, 14)],
}


def wired(r, o, bend, sides, O, C):
    """Bend the wire but preserve the actual plugs and their mating bores."""
    p = r.parts[o.name]
    add = D.solids(p.piece)[0]
    ends = set(range(len(add)))
    tools = []
    r.copies(o.name)
    for start, stop in WIRES[o.name[3:]]:
        line = []
        for i in range(start, stop):
            _, at, way, section, _ = add[i]
            a = Vector(at)
            b = a + Vector(way)*section[1][0]
            R = section[0][1]
            if line and (a-line[-1]).length > .0001:
                raise ValueError(f'disconnected wire at {i}')
            if not line:
                line.append(a)
            line.append(b)
        for i in range(stop, stop+(stop-start)-1):
            if add[i][0] != 'turn' or len(add[i][3]) < 10:
                raise ValueError(f'missing round bend at {i}')
        ends.difference_update(range(start, stop+(stop-start)-1))
        path = O.bend(C.straight(line), bend/1000, 3)
        r.lines.setdefault(o.name, []).append((R, path))
        # The vertical cable ends exactly on the face of the nose socket.
        # Bury 0.4 mm of it so the shared end face disappears at union.
        leg = [v-Vector(p.home) for v in path]
        if o.name == 'BP-588' and start == 2:
            leg[-1] += (leg[-1]-leg[-2]).normalized()*.0004
        m = O.bar(leg, R, 0, sides, tip=False)
        bm = bmesh.new()
        bm.from_mesh(m)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) == 4])
        bm.to_mesh(m)
        bm.free()
        tools.append(m)
    body, *more = [build(add[i], p.home) for i in sorted(ends)] + tools
    if more:
        boolean(body, more, 'UNION')
    r.swap(o, p.face(body))
    r.holes(o)


def bell_seats(r, o):
    """Machine the seats left clear in the bell's assembly drawing."""
    import bell
    if o.name == 'BP-276':
        # Put the compressed neck seal on the groove floor. Its engine
        # face and the two spring reliefs stay at their drawn heights.
        for v in o.data.vertices:
            if abs(v.co.z + o.location.z - .2147) < .00001:
                v.co.z = .2145 - o.location.z
    elif o.name == 'BP-274':
        # Extend the bearing face of the rib foot and its edge break
        # to the lower ring, retaining the original tip inside the lip.
        for v in o.data.vertices:
            if abs(v.co.z + o.location.z + 1.4455) < .0001:
                v.co.z += .0005
    elif o.name == 'BP-264':
        # The overlap needed to join both stiffening flanges grows
        # each middle lug by 0.063 mm and the contact lands by 0.04.
        # Face both back after drilling, leaving the flanges intact.
        tangent = Vector(bell.pol(bell.LUG[1]+90, 1))
        for v in o.data.vertices:
            y = (v.co + o.location).dot(tangent)
            for face in (.004, .018):
                if abs(y-face) < .0001:
                    v.co += tangent*(face-y)
        radius, slope = LANDS[1]
        for step in range(0, 180, 30):
            for offset in (11.25, 18.75):
                a = bell.LUG[1]+step+offset
                normal = Vector(bell.pol(a, 1))
                across = Vector(bell.pol(a+90, 1))
                for v in o.data.vertices:
                    p = v.co + o.location
                    dr = radius + (bell.HOOPS[1]-p.z)*slope - p.dot(normal)
                    if abs(p.dot(across)) < .0031 and abs(dr) < .0001:
                        v.co += normal*dr
    o.data.update()
