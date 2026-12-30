"""Upper armour and folded skirt. Only the shutter stripe interrupts the ivory."""
import sys
sys.path.insert(0, 'models/arms/src')
from arms import *

r = Run('arms_shells_upper')
r.relieve(723, 724)
r.as_drawn(747, 'a moulded gaiter, sectioned by the design')


def gaiter(o):
    """AR-747 in one turn: the design's section (gaiter() in shells.py, 28 plain rings) walked round once, twelve folds 1.5 thick. Heights in mm down the arm."""
    inside, outside = [(5431, 568.5), (5440.5, 568.5)], [(5431, 587), (5442, 587)]          # the rim that runs in the cuff's groove
    for i in range(12):
        t = 5442+4.5*i
        if i % 2 == 0: inside += [(t-1.5, 456), (t+4.5, 456)]; outside += [(t, 457.5), (t+3, 457.5)]
        else: inside += [(t, 568.5), (t+3, 568.5)]; outside += [(t-1.5, 570), (t+4.5, 570)]
    inside += [(5494.5, 430), (5500, 430), (5522.5, 424)]; outside += [(5496, 433), (5522.5, 433)]          # the lip bonded round AR-480
    line = [(-t/1000, q/1000) for t, q in inside+outside[::-1]]
    o.data = turned(('turn', (0, 0, 0), (0, 0, 1), line, 72), r.parts[o.name].at, o)


def turned(spec, at, o):
    m = build(spec, at); m.name = o.name
    for k in o.data.materials: m.materials.append(k)
    return m


r.shape(747, gaiter)

from math import sqrt, cos, sin, radians


def blank(o, width):
    """One flat per bend. Weight by the original edge midpoint, before drilling."""
    r.body(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=.00001)
    bmesh.ops.dissolve_limit(bm, angle_limit=.0001, verts=list(bm.verts), edges=list(bm.edges))
    bm.normal_update()
    weights = bm.edges.layers.float.new('bevel_weight_edge')
    cutters = []
    for e in bm.edges:
        if e.is_convex and e.calc_face_angle() > .32:
            p, q = [v.co for v in e.verts]
            mid = (p+q)*500 - r.local(o, (0,0,0))*1000
            x,y,z = (round(c,2) for c in mid)
            size = width(x,y,z)
            if not size:
                continue
            if o.name == 'AR-750' or (o.name == 'AR-748' and z >= -5315 and
                    (z > -5315 or abs(x) >= 710 or y >= 730 or abs(x)+y > 1200)):
                # Trim each convex fold with its own plane. Extend the mill through
                # both ends so unequal offsets never twist the adjoining faces.
                n,m = (f.normal for f in e.link_faces)
                bisect = (n+m).normalized()
                across = (n-m).normalized()
                axis = (q-p).normalized()
                d = size*abs(across.dot(n))
                over = 2*size+1
                cutters.append([[v*1000-r.local(o,(0,0,0))*1000+axis*t+
                                 bisect*j+across*i for i,j in
                                 [(-over,-d),(over,-d),(over,over),(-over,over)]]
                                for v,t in [(p,-over),(q,over)]])
            else:
                e[weights] = size/25
    bm.to_mesh(o.data)
    bm.free()
    mod = o.modifiers.new('Fold', 'BEVEL')
    mod.limit_method = 'WEIGHT'
    mod.width = .025
    mod.use_clamp_overlap = False
    mod.segments = 1
    bpy.context.view_layer.update()
    obj = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = bpy.data.meshes.new_from_object(obj)
    o.modifiers.remove(mod)
    o.data = mesh
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(mesh)
    bm.free()
    for rings in cutters:
        r.cut(o,loft(o,rings))


def loft(o, rings):
    tool = r.solid('box', 0, .01, 0, .01, 0, .01, on=o)
    n = len(rings[0])
    verts = [r.local(o, Vector(p)*.001) for ring in rings for p in ring]
    faces = [list(range(n)), list(range(len(verts)-n, len(verts)))]
    for start in range(0, len(verts)-n, n):
        for i in range(n):
            a, b = start+i, start+(i+1)%n
            faces.append((a, b, b+n, a+n))
    tool.clear_geometry()
    tool.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(tool)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(tool)
    bm.free()
    return tool


def panel(o, face, u, v, depth, slope=0, corner=None):
    # Signed depth along the face normal. Diagonal faces use distance from the first end.
    if isinstance(face[0], tuple):
        (x,y),(s,t) = face
        length = sqrt((s-x)**2+(t-y)**2)
        a,b = (s-x)/length,(t-y)/length
        def point(i,j,h):
            return x+a*i+b*h, y+b*i-a*h, j
    else:
        axis, origin = face
        def point(i,j,h):
            return {'x':(origin+h,i,j), 'y':(i,origin+h,j), 'z':(i,j,origin+h)}[axis]
    l,h = sorted(u)
    m,k = sorted(v)
    small = min(h-l,k-m)
    c = corner if corner is not None else 10 if small < 60 else 30 if small < 140 else 40

    def ring(z,d):
        a,b,e,f = l+d,h-d,m+d,k-d
        w = c-(2-sqrt(2))*d
        return [point(i,j,z) for i,j in ((a+w,e),(b-w,e),(b,e+w),(b,f-w),
                                         (b-w,f),(a+w,f),(a,f-w),(a,e+w))]
    bite = -1 if depth > 0 else 1
    rings = [ring(bite, slope*bite/depth), ring(depth,slope)]
    # Small radii on the tooling for the blind bays, with a broken rim and floor.
    if not slope and small >= 30 and o.name not in ('AR-748','AR-746'):
        steps = 7 if o.name in ('AR-750','AR-752') else 4
        radius = min(c, small*.35)
        sign = -bite
        def rounded(z,d):
            loop = []
            for x,y,start in [(h-radius,k-radius,0),(l+radius,k-radius,90),
                              (l+radius,m+radius,180),(h-radius,m+radius,270)]:
                for i in range(steps+1):
                    t = radians(start+90*i/steps)
                    loop.append(point(x+(radius-d)*cos(t),y+(radius-d)*sin(t),z))
            return loop
        rings = [rounded(bite,-1),rounded(2*sign,2),rounded(depth-2*sign,2),rounded(depth,4)]
    (r.join if slope and (depth > 0 or face == ("x",-760)) else r.cut)(o, loft(o,rings))


def cuff(o):
    def edge(x,y,z):
        if y == 0 or (abs(x) < 600 and y < 70 and -5499 < z < -5301): return 0
        return 2 if x*x+y*y < 595**2 else 5
    blank(o,edge)
    for s in (-1,1):
        panel(o,('x',654*s),(14,51),(-5420,-5375),-14*s)
        for a,b in [(10,24),(36,56),(62,80)]:
            rings = []
            for i in range(9):
                t = radians(a+(b-a)*i/8)
                rings.append([(s*q*cos(t),q*sin(t),z)
                              for q,z in [(600,-5485),(616,-5485),(616,-5390),(600,-5390)]])
            r.cut(o,loft(o,rings))
    r.holes(o)
    def steel(p,n):
        x,y,z = p*1000
        return (x*x+y*y < 589**2 and -5442.1 <= z <= -5430.9 or
                x*x+(z+5400)**2 < 20.3**2 and abs(n.y) < .01)
    r.paint(o,'K.Steel',steel)



def sheet(o):
    r.body(o)
    if o.name in ('AR-724','AR-750','AR-752'):
        trim_rims(o,.003)
    elif o.name == 'AR-748':
        dressed(o,.002)
        trim_rims(o,.002)
        # The guide tabs stand one millimetre apart. Cut the two adjacent
        # edges together without touching the centre line of either track.
        for side in (-1,1):
            bevel = [(x,y,z) for x,y in ((.260,.781),(.2635,.7775),(.267,.781))
                     for z in (-4.911,-4.483)]
            r.cut(o,build(('hull',[(side*x,y,z) for x,y,z in bevel]),r.parts[o.name].home))
    else:
        fold_edges(o,.003)
    r.holes(o)


def stripe(o):
    """Split faces at paint boundaries without changing the sliding envelope."""
    sheet(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for i, v in ((2,-5.173),(2,-5.147),(1,-.170),(1,.170)):
        point = Vector((0,0,0))
        point[i] = v
        axis = Vector((0,0,0))
        axis[i] = 1
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                               plane_co=r.local(o,point),plane_no=axis,dist=.000001)
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    r.paint(o,'K.Red',lambda p,n: abs(p.y)<.170 and abs(p.z+5.160)<.013 and n.x>.9)



r.as_drawn(723,'The accepted front shield turns directly into its cheeks without a raised field')
r.plain(723,'the front shield has no raised fields','+Y -Y')
r.plain(724,'one side fold returning to the front shield','+X -X +Y')
r.plain(748,'uninterrupted taper into the wrist ring','-X +X +Y -Y -Z')
r.plain(750,'only the red stripe breaks the shutter','+X -X +Z -Z')
r.plain(752,'plain folded apron under the intake','+X -X')
r.plain(758,'continuous ochre wrist band','+X -X +Y -Y')
r.as_drawn(758,'split ring with exact ear clearances')
for number in (723,724,748,752,758):
    r.shape(number,sheet)
r.shape(750,stripe)
r.shape(746,cuff)
r.finish()
