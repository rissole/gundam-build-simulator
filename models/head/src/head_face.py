"""Folded socket, light guides and door hardware. Dimensions in metres."""
import sys
sys.path.insert(0, 'models/head/src')
from head import *
import math

r = Run('head_face')


def loft(o, rings):
    """Solid through matching outlines in robot coordinates."""
    bm = bmesh.new()
    loops = [[bm.verts.new(r.local(o, p)) for p in ring] for ring in rings]
    bm.faces.new(loops[0])
    bm.faces.new(loops[-1])
    for a, b in zip(loops, loops[1:]):
        for i in range(len(a)):
            bm.faces.new((a[i-1], a[i], b[i], b[i-1]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    mesh = bpy.data.meshes.new('fold')
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def at(x, z, depth):
    return (x, .755-.300*abs(x)-1.044*depth, z)


def eye(o):
    axis = np.array([.3, 1., 0.]) / math.hypot(.3, 1)
    across = np.array([axis[1], -axis[0], 0.])
    centre = np.array(at(.300, 16.360, .021))
    profile = [(38,21), (40,19), (40,13), (38.5,11.5), (36.7,11.5),
               (34,14.5), (25,14.5), (23.5,-3), (17,-10), (13,-12), (10,-12.6), (8,-13)]
    rays = [math.cos(a)*across + np.array([0,0,math.sin(a)])
            for a in (i*math.tau/32 for i in range(32))]
    r.swap(o, loft(o, [[centre+((21-d)*axis+radius*v)/1000 for v in rays]
                       for radius, d in profile]))

    # Mark the turned bands before joining. The cut through the dome splits
    # facets unevenly, so choosing colours by centre afterwards breaks the arc.
    def radius(c):
        v = np.array(c)-centre
        return math.hypot(v@across, v[2])

    r.paint(o, 'K.Gap', lambda c,m: radius(c) > .0236 and
            not (.0363 < radius(c) < .0386 and np.array(m)@axis > .99)
            or np.array(m)@axis < .1)
    r.paint(o, 'K.CoreHot', lambda c,m: radius(c) < .0171 and np.array(m)@axis > .8)

    # A taper within the taper. The hot ridge dies away before the amber
    # shoulders reach the tips. Kit colours are fixed in the workshop.
    def blade(x, h, front, rear, white):
        z = 16.360+.19*(x-.300)
        slope = [(-1,.83), (-white,white/2), (0,0), (white,white/2), (1,.83)]
        return [at(x, z+k*h, front+e*h*.70) for k,e in slope] + [
            at(x, z+k*h, rear-e*h*.70) for k,e in reversed(slope)]

    sections = []
    for end, steps in [(.160, [1,.73,.30,0]), (.548, [.30,.73,1])]:
        for t in steps:
            sections.append(blade(.300+(end-.300)*t,.016-.013*t,
                                  -.003+.004*t,.026-.008*t,.48-.18*t))
    def coloured(mesh, select):
        for mat in o.data.materials:
            mesh.materials.append(mat)
        for f in mesh.polygons:
            f.material_index = mesh.materials.find(select(f.center+o.location, f.normal))
        return mesh

    def stripe(c, m):
        if np.array(m)@axis < .1:
            return 'K.Gap'
        if abs(m.z) < .44 and .16 < c.x < .548:
            return 'K.CoreHot'
        return 'K.CoreGlow'

    r.join(o, coloured(loft(o, sections), stripe))
    foot = r.solid('chunk', [at(x,z,d) for x in (.2955,.3045)
            for z in (16.342,16.378) for d in (.019,.029)], on=o)
    r.join(o, coloured(foot, lambda c,m: 'K.Gap'))


def breaks(o, rules):
    """Bevel selected connected edges together, so their corners share a mitre."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.dissolve_limit(bm, angle_limit=.001, verts=list(bm.verts), edges=list(bm.edges))
    bm.normal_update()
    for width, select in rules:
        edges = [e for e in bm.edges if e.is_manifold and e.calc_face_angle_signed(0) > .45
                 and select(*(v.co+o.location for v in e.verts))]
        if edges:
            bmesh.ops.bevel(bm, geom=edges, offset=width, segments=1, affect='EDGES')
            bm.normal_update()
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    bm.to_mesh(o.data)
    bm.free()


def offset(path, width):
    """Right-hand offset on the tilted face, mitred at each corner."""
    q = np.array(path)*[1.044,1]
    d = np.roll(q,-1,axis=0)-q
    normals = d[:,::-1]*[1,-1]/np.linalg.norm(d,axis=1)[:,None]
    bisect = normals+np.roll(normals,1,axis=0)
    return (q+width*bisect/(normals*bisect).sum(axis=1)[:,None])/[1.044,1]


def plate(o):
    r.body(o)

    def depth(p):
        return (.755-.3*abs(p.x)-p.y)/1.044

    # Profile cutters run the full length of each straight edge.
    for sign in (-1,1):
        def edge(path, profile):
            r.cut(o, loft(o, [[at(sign*x, z+dz, d) for dz,d in profile] for x,z in path]))

        for path in [[(-.002,15.980),(.460,15.980)],[(.460,15.980),(.640,16.052)]]:
            edge(path, [(-.003,-.003),(.007,-.003),(-.003,.007)])
            edge(path, [(-.003,.005),(.005,.013),(-.003,.013)])
        edge([(-.002,16.458),(.631,16.458)], [(.002,-.070),(-.006,-.070),(.002,-.062)])
        edge([(-.002,16.448),(.631,16.448)], [(-.002,-.070),(.006,-.070),(-.002,-.062)])
        edge([(-.002,16.458),(.636,16.458)], [(.001,.007),(-.003,.011),(.001,.011)])
        r.cut(o, loft(o, [[at(sign*x,z,d) for x,d in
                         [(.629,-.002),(.637,-.002),(.637,.006)]] for z in (16.040,16.460)]))
        for x,dx in [(.635,-1),(.625,1)]:
            r.cut(o, r.solid('prism', [(sign*(x+dx*a),.420+b) for a,b in
                  [(-.001,-.001),(.003,-.001),(-.001,.003)]], 'z',16.318,16.460,on=o))
    r.cut(o, r.solid('box', -.020,.020,.7535,.80,15.9,16.448, on=o))
    r.holes(o)
    for s in (1,-1):
        r.cut(o, loft(o, [[at(s*x,z,d) for x,z in offset(design.face.SOCKET,.005-d)]
                          for d in (-.001,.006)]))
    for z in (16.030,16.100):
        for start,end in [(-.001,.002),(.011,.008)]:
            r.cut(o, loft(o, [[at(-.530+i*(.016+k),z+j*(.004+k),d)
                              for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
                              for d,k in [(start,.002),(end,-.001)]]))
    # Select the facets on the mouth itself, independent of triangulation.
    r.paint(o, 'K.Grey', lambda c,m: .0001 < depth(c) < .005 and
            .04 < abs(c.x) < .61 and c.z > 16.22 and abs(m.z) > .05)
    r.paint(o, 'K.Gap', lambda c,m: depth(c) > .005 and c.z > 16.22 and
            .04 < abs(c.x) < .61 and abs(c.z-16.36-.19*(abs(c.x)-.30)) < .115)


def fork(o):
    x0, y0, levels = .632, .755-.3*.632-.0105*1.044-.030, (16.180,16.285)
    r.body(o)
    # Break convex edges before machining the shallow side pockets.
    def rim(a,b):
        return (a-b).length > .005 and (abs(a.z-b.z) < .00001 or a.x < .566)

    breaks(o, [(.003, rim)])
    # The outside of the spine continues down the front of both arms.
    x, y = x0, .755-.3*x0-.0102*1.044
    r.cut(o, r.solid('prism', [(x-.006,y+.003),(x+.003,y-.006),
                              (x+.009,y+.008),(x-.006,y+.008)],
                     'z',levels[0]-.030,levels[1]+.030,on=o))
    for u,i in ((.622,1),(x0,-1)):
        for j in (1,-1):
            if u == x0 and j == 1:
                continue
            v = .755-.3*u-1.044*(.0102+(.016 if j < 0 else 0))
            r.cut(o,r.solid('prism',[(u+i*a,v-.3*i*a-j*b) for a,b in
                     [(-.001,-.001),(.004,-.001),(-.001,.004)]],
                     'z',levels[0]+.024,levels[1]-.024,on=o))
    for z in levels:
        # Break the exposed ends of the arm at the barrel shoulders.
        for y,cut in [(.452,[(-6,3),(6,0),(6,-7),(-6,-7)]),
                      (.488,[(-6,9),(.3,-2.6),(.3,9)])]:
            r.cut(o,r.solid('prism',[(.742+dx/1000,y+dy/1000) for dx,dy in cut],
                            'z',z-.026,z+.026,on=o))
        for side in (-1,1):
            a = np.array([x0,y0+(.030 if side > 0 else 0)])
            b = np.array([.742,.470+.018*side])
            along = (b-a)/np.linalg.norm(b-a)
            normal = np.array([-along[1],along[0]])*side
            if side == 1:
                for dz in (-1,1):
                    r.cut(o, loft(o, [[(*(p+normal*d),z+dz*(.025+e)) for d,e in
                          [(-.004,.001),(.001,-.004),(.001,.001)]]
                          for p in (a+.002*along,b-.008*along)]))
            r.cut(o, r.solid('chunk', [(*(p+normal*d),z+dz)
                  for p in (a+.008*along,b-.016*along)
                  for d in (-.004,.002) for dz in (-.017,.017)], on=o))
    r.holes(o)
    for z in levels:
        for sign in (-1,1):
            r.cut(o,r.solid('rod',(.770,.470,z+sign*.026),(0,0,-sign),
                            .004,.0167,r2=.0127,m=20,on=o))


def pin(o):
    r.body(o)
    breaks(o, [(.0015, lambda a,b: abs(a.z-b.z) < .00001 and (a-b).length > .007),
               (.002, lambda a,b: abs(a.z-b.z) < .00001 and a.z < 16.157)])
    r.holes(o)


def strap(o):
    r.body(o)
    breaks(o, [(.00138, lambda a,b: (a-b).length > .005)])
    # A shallow fold between the two bends of the webbing.
    y = .596+.0165*1.044
    r.cut(o,r.solid('prism',[(y+.002,16.030),(y-.0009,16.046),
                            (y-.0009,16.084),(y+.002,16.100)],'x',-.55,-.51,on=o))
    r.holes(o)


def bar(o):
    r.body(o)
    breaks(o, [(.00131, lambda a,b: True)])
    for i in (-1,1):
        for j in (-1,1):
            r.cut(o,r.solid('prism',[(-.530+i*x,16.065+j*z) for x,z in
                           [(.016,.009),(.024,.001),(.024,.009)]],'y',.56,.58,on=o))
    r.holes(o)


r.shape(306, eye)
r.shape(301, plate)
r.shape(302, fork)
r.shape(303, pin)
r.shape(304, strap)
r.shape(305, bar)
r.as_drawn(303, 'turned pin')
r.plain(301, 'dark calm socket', '+Y -Y +X -X')
r.as_drawn(301, 'a folded plate with broken edges')
r.as_drawn(306, 'finished light guide')
r.finish(grow={'HD-306': .012})
