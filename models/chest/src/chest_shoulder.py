"""The shoulder cup and its split retaining ring, in arm coordinates."""
import sys

sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *


r = Run('chest_shoulder')
budgets = {
    'CH-811': 10000, 'CH-812': 4000, 'CH-813': 3400, 'CH-814': 3600,
    'CH-822': 1200, 'CH-821': 2600, 'CH-841': 5200, 'CH-842': 2200,
}


def finish_part(o, number, steel=None):
    r.holes(o)
    if steel:
        r.paint(o, 'K.Steel', steel)

    # Catch both convex lips and concave roots, including the edges of holes.
    # Keep the long sweeps of the castings and the bearing surfaces smooth.
    mesh = o.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.normal_update()
    for edge in bm.edges:
        if edge.is_manifold and edge.calc_face_angle(0) > rad(16):
            edge.smooth = False
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    key = f'CH-{number}'
    count = sum(len(p.vertices) - 2 for p in mesh.polygons)
    print(f'    {key} shaped: {count} / {budgets[key]} triangles')


def arm_coords(p):
    x, y, z = (v - c for v, c in zip(p, BALL))
    return S*x - K*z, K*x + S*z, y


def axial(n):
    return S*n[0] - K*n[2]


def petal_land(p, n):
    t, a, b = arm_coords(p)
    nt = abs(axial(n))
    if nt > .9999:
        return min(abs(t + .040), abs(t + .400)) < .0001
    if nt > .001:
        return False
    # The two radial joints and the two diameters of the crown register.
    if abs(abs(a) - abs(b)) < .0015:
        return True
    radius = math.hypot(a, b)
    return min(abs(radius - .0905), abs(radius - .1305)) < .001


def rim_land(p, n):
    t, _, _ = arm_coords(p)
    return abs(axial(n)) > .9999 and any(
        abs(t - h) < .0001 for h in (-.055, -.040, .080, .086))


def ring_joint(p, n):
    # The mating flange and the two ends of the split, on the hanging peg.
    b = -S1*(p[0] - PEG[0]) + C1*(p[2] - PEG[2])
    return ((abs(n[1]) > .9999 and abs(p[1] - PEG[1] - .080) < .0001)
            or (abs(-S1*n[0] + C1*n[2]) > .9999 and abs(b) < .001))


def turned_tool(o, profile, sides, point=disc):
    """Revolve one closed (radius, station) profile, leaving the centre intact."""
    bm = bmesh.new()
    circles = [[bm.verts.new(r.local(o, arm(*point(radius, 360*i/sides, t))))
                for i in range(sides)] for radius, t in profile]
    for a, b in zip(circles, circles[1:] + circles[:1]):
        for i in range(sides):
            bm.faces.new((a[i-1], a[i], b[i], b[i-1]))
    return cutter_mesh(bm)


def cutter_mesh(bm):
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    mesh = bpy.data.meshes.new('shoulder tool')
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def rim_boss(o, g, centre, radius):
    # A round nose, then two tangent reverse arcs running down into the web.
    # The last chord is buried below the 443 mm waist, even at the wide end.
    def nose(angle):
        return centre + radius*math.cos(rad(angle)), radius*math.sin(rad(angle))

    x, y = nose(48)
    blend = (x - .439)/(math.cos(rad(16)) - math.cos(rad(48)))
    flank = [(x - blend*(math.cos(rad(u)) - math.cos(rad(48))),
              y + blend*(math.sin(rad(48)) - math.sin(rad(u))))
             for u in (40, 32, 24, 16)]
    curve = ([(u, -v) for u, v in reversed(flank)]
             + [nose(u) for u in range(-48, 49, 8)] + flank)
    c, s = math.cos(rad(g)), math.sin(rad(g))
    return rings(r, o, [[(t, c*u - s*v, s*u + c*v) for u, v in curve]
                        for t in (-.027, .071)])


def rim(o):
    r.body(o)
    # Leave the full section behind the saddle, including its approach.
    r.cut(o, field(r, o, band, [-.022, .066], steps(218.5, 501.5, 4.5),
                   .443, .480, (.012, 1.5)))
    for g in (22, 68, 112, 248, 292, 338):
        r.join(o, rim_boss(o, g, .434, .026))
    for g in (45, 135, 225, 315):
        r.join(o, rim_boss(o, g, .428, .033))
    broken(o, .004)
    # The eight counterbores end exactly in the face at t=80. Break their
    # mouths by 1 mm first, or a ring of no thickness stays across some.
    for x, y in ((149.1, 369), (369, 149.1)):
        for sx in (-1, 1):
            for sy in (-1, 1):
                r.cut(o, build(('turn', arm(.0785, sx*x/1000, sy*y/1000), (S, 0, -K),
                                [(0, 0), (0, .0125), (.0055, .018), (.0055, 0)], 24),
                               r.parts[o.name].at))
    finish_part(o, 811, rim_land)


def shell_fields(o, q0, q1, spans, floor=.412, slope=(1.2, 2)):
    for g0, g1 in spans:
        r.cut(o, field(r, o, ball, steps(q0, q1, 8), steps(g0, g1, 8),
                       floor, .450, slope))


def side_petal(o):
    r.body(o)
    for q0, q1 in ((24, 42), (48, 73)):
        shell_fields(o, q0, q1, ((52, 83), (97, 128)))

    # Stand the grease boss proud of a recessed annulus. The fitting still
    # bears on the original sphere, with no added metal in its way.
    q = rad(66.74)
    c, s = math.cos(q), math.sin(q)

    def port(radius, g, d):
        _, a, transverse = band(0, g, radius)
        return -c*d + s*transverse, a, s*d + c*transverse

    r.cut(o, turned_tool(o, [(.022, .444), (.026, .419),
                             (.038, .419), (.042, .444)], 28, port))
    broken(o, .004)
    finish_part(o, 813, petal_land)


def back_petal(o):
    r.body(o)
    shell_fields(o, 23, 37, ((140, 176), (184, 220)))
    shell_fields(o, 44, 79, ((136.8, 141.8), (218.2, 223.2)),
                 .416, (1.5, .8))
    broken(o, .004)
    finish_part(o, 812, petal_land)


def crown(o):
    r.body(o)
    for g in (45, 135, 225, 315):
        r.cut(o, r.solid('rod', arm(*band(-.440, g, .152)), (S, 0, -K),
                         .026, .045, on=o))
    r.cut(o, turned_tool(o, [(.028, -.440), (.028, -.420),
                             (.075, -.420), (.075, -.440)], 56))
    broken(o, .002)
    finish_part(o, 814)


def ring_half(o):
    r.body(o)
    r.cut(o, field(r, o, band, [.105, .225], steps(32, 172, 7),
                   .455, .500, (.012, 1), hung))
    # The peg at 20 degrees has a full pad. The 45 and 135 degree bolts
    # have counterbores extending above the 246 mm floors.
    for lo, hi in ((27, 41), (50, 86), (94, 130), (139, 172)):
        r.cut(o, field(r, o, disc, [.292, .452], steps(lo, hi, 7),
                       .246, .280, (.004, 1), hung))
    broken(o, .004)
    finish_part(o, 841, ring_joint)


def ring_liner(o):
    r.body(o)
    broken(o, .002)

    def inside(t, g, d):
        return band(t, g, math.sqrt(d*d - t*t))

    r.cut(o, field(r, o, inside, [.143, .157], steps(8, 172, 5),
                   .348, .330, (0, 0), hung))
    finish_part(o, 842)


def oil_cross(o, surface, centre, arms, floor):
    """One closed cut. Each arm grows out of one edge of the central quad."""
    bm = bmesh.new()

    def column(uv):
        return [bm.verts.new(r.local(o, arm(*surface(*uv, d))))
                for d in (floor, .330)]

    def wall(a, b):
        bm.faces.new((a[0], b[0], b[1], a[1]))

    middle = [column(uv) for uv in centre]
    for layer in (0, 1):
        bm.faces.new([v[layer] for v in middle])
    for i, path in enumerate(arms):
        a, b = middle[i], middle[(i+1) % 4]
        for left, right in path:
            c, d = column(left), column(right)
            for layer in (0, 1):
                bm.faces.new((a[layer], b[layer], d[layer], c[layer]))
            wall(a, c)
            wall(b, d)
            a, b = c, d
        wall(a, b)
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    r.cut(o, cutter_mesh(bm))


def cup_liner(o):
    r.body(o)
    broken(o, .002)
    # In a section at constant longitude the diagonal groove looks wider
    # towards the pole. Correct for both its slope and the shrinking parallel.
    k = 50/92

    def half_width(q):
        return math.degrees(.007/.348 * math.hypot(1, k/math.sin(rad(q))))

    h = half_width(55)
    centre = [(55, 45+h/k), (55+h, 45), (55, 45-h/k), (55-h, 45)]
    arms = []
    for dg, dq in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        path = []
        for u in steps(5.5, 46, 4.5):
            g, q = 45 + dg*u, 55 + dq*k*u
            w = dg*half_width(q)
            path.append(((q-w, g), (q+w, g)))
        arms.append(path)
    oil_cross(o, ball, centre, arms, .348)
    finish_part(o, 821)


def crown_button(o):
    r.body(o)
    # The same break leads the 40 mm stub into the crown bore.
    broken(o, .0015)

    def hollow(a, b, d):
        return -math.sqrt(d*d - a*a - b*b), a, b

    h = .004
    centre = [(h, -h), (h, h), (-h, h), (-h, -h)]
    arms = []
    for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        arms.append([((x*u + y*h, y*u - x*h), (x*u - y*h, y*u + x*h))
                     for u in steps(.014, .074, .010)])
    oil_cross(o, hollow, centre, arms, .3472)
    finish_part(o, 822)


r.together(841, 'the halves close round the ball')
r.as_drawn(821, 'oil grooves')
r.as_drawn(842, 'oil grooves')
r.shape(813, side_petal)
r.shape(812, back_petal)
r.shape(811, rim)
r.shape(814, crown)
r.shape(841, ring_half)
r.shape(842, ring_liner)
r.shape(821, cup_liner)
r.shape(822, crown_button)
r.finish(budgets=budgets)
