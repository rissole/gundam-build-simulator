"""Run 18. The door surround. Dimensions below are robot millimetres."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from math import pi, sin, cos, sqrt, atan2, acos, tan, hypot, radians

r = Run('chest_core_frame')
r.relieve(321, 323, 327, 333, 343, 344, 345)
r.as_drawn(343, 'the design draws its ribs and ring')
r.as_drawn(330, 'the design draws its truss')
r.as_drawn(346, 'a turned bush with a flange')
r.together(330, 'its two screws go in after it')
r.plain(330, 'lies on both frame plates', '+Y')


def triangles():
    return sum(len(f.vertices) - 2 for f in o.data.polygons)


def begin(obj, number, body=True):
    global o, origin, initial, limit
    o = obj
    origin = Vector(r.parts['CH-' + str(number)].at)
    initial = triangles()
    limit = budgets['CH-' + str(number)]
    if body:
        r.body(o)


def world(v):
    return (v.co + origin) * 1000


def mesh(points, faces):
    die = bpy.data.meshes.new('die')
    die.from_pydata([r.local(o, tuple(x * .001 for x in p)) for p in points], [], faces)
    bm = bmesh.new()
    bm.from_mesh(die)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(die)
    bm.free()
    die.update()
    return die


def loft(axis, sections, transform=None):
    points, faces = [], []
    n = len(sections[0][1])
    for w, line in sections:
        j = len(points)
        assert len(line) == n
        for u, v in line:
            p = [u, v]
            p.insert('xyz'.index(axis), w)
            points.append(transform(*p) if transform else p)
        if j:
            for i in range(n):
                k = (i + 1) % n
                faces.append((j-n+i, j-n+k, j+k, j+i))
    faces += [list(range(n)), list(range(j, j+n))]
    return mesh(points, faces)


def prism(axis, a, b, line):
    return loft(axis, [(a, line), (b, line)])


def rect(a, b, c, d):
    return [(a, c), (b, c), (b, d), (a, d)]


def circle(x, z, radius, n):
    return [(x+radius*cos(2*pi*i/n), z+radius*sin(2*pi*i/n)) for i in range(n)]


def corners(line):
    for i, (x, z) in enumerate(line):
        a, b = line[i-1]
        c, d = line[(i+1) % len(line)]
        u, v = hypot(a-x, b-z), hypot(c-x, d-z)
        yield x, z, (a-x)/u, (b-z)/u, (c-x)/v, (d-z)/v


def inset(line, width):
    # Parallel offsets keep the long diagonal walls planar.
    ccw = sum(x*d-z*c for (x,z),(c,d) in zip(line, line[1:]+line[:1])) > 0
    out = []
    for x,z,a,b,c,d in corners(line):
        f = (width if ccw else -width) / (1-a*c-b*d)
        out.append((x+(b-d)*f, z+(c-a)*f))
    return out


def rounded(line, radius, steps):
    out = []
    for i, (x,z,a,b,c,d) in enumerate(corners(line)):
        rad = radius[i] if isinstance(radius, tuple) else radius
        if not rad:
            out.append((x,z))
            continue
        half = acos(max(-1, min(1, a*c+b*d))) / 2
        f = rad / sin(2*half)
        u, v = (a+c)*f, (b+d)*f
        start = atan2(b*rad/tan(half)-v, a*rad/tan(half)-u)
        turn = (pi-2*half) * (1 if b*c > a*d else -1)
        for j in range(steps+1):
            t = start + turn*j/steps
            out.append((x+u+rad*cos(t), z+v+rad*sin(t)))
    return out


def pocket(axis, face, depth, line, slope, radius=0, steps=5, transform=None):
    lip = rounded(line, radius, steps) if radius else line
    # Extend the same draft through the surface. No coincident rim edges.
    return loft(axis, [(face-.15*depth, inset(lip, -.15*slope)),
                       (face+depth, inset(lip, slope))], transform)


def clean(bm):
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=.000002)
    bmesh.ops.dissolve_degenerate(bm, dist=.000001, edges=list(bm.edges))
    bmesh.ops.dissolve_limit(bm, angle_limit=.0003, verts=list(bm.verts),
                             edges=list(bm.edges))
    bm.normal_update()


def edit(size=0, select=None, sharp=False):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    clean(bm)
    if size:
        chosen = []
        for e in bm.edges:
            if not e.is_convex or e.calc_face_angle(0) < .53:
                continue
            a, b = map(world, e.verts)
            if select is None or select((a+b)/2, (a-b).normalized()):
                chosen.append(e)
        if chosen:
            bmesh.ops.bevel(bm, geom=chosen, offset=size*.001, segments=1,
                            affect='EDGES', clamp_overlap=True, profile=.5)
            clean(bm)
    if sharp:
        for e in bm.edges:
            # Split normals at even a shallow change of pitch across a flat.
            if e.calc_face_angle(0) > radians(15.5) or (
                    e.calc_face_angle(0) > .015 and
                    any(abs(f.normal.y) > .98 or abs(f.normal.z) > .9999
                        or abs(f.normal.x) > .9999 for f in e.link_faces)):
                e.smooth = False
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def done(holes=True):
    if holes:
        r.holes(o)
    edit(sharp=True)
    print(o.name, 'triangles', triangles(), '/', limit)


def forge(tops):
    edit(2, lambda p,d: abs(d.y) < .0003 and min(abs(p.y-t) for t in tops) < .02)
    done()


def fillet(x, z, a, b, radius, top, web):
    # Concave circular return between rays a and b. A single die, with
    # both tails buried in the adjacent walls and its base in the web.
    half = acos(a[0]*b[0] + a[1]*b[1])/2
    t = radius/tan(half)
    def point(u, v):
        return (x + u*a[0] + v*b[0], z + u*a[1] + v*b[1])
    bite = 3.2/sin(2*half)
    line = [point(-bite,-bite), point(t,-bite)]
    arc = rounded([point(t+1,0), (x,z), point(0,t+1)], (0,radius,0), 3)
    line.extend(arc[1:-1])
    line.append(point(-bite,t))
    r.join(o, prism('y', top, web+1.6, line))


def at_ring(z, direction, radius, top, web, offset=0, half=7.5):
    u, v = direction
    for side in (-1, 1):
        across = offset + side*(half-.45)
        along = sqrt(radius**2 - across**2) - .9
        x0, z0 = along*u-across*v, along*v+across*u
        length = hypot(x0,z0)
        fillet(745+x0, z+z0, (u,v), (-side*z0/length,side*x0/length),
               16, top, web)


def frame_edges(blank, clearance):
    # Keep bevel mitres away from short splits at the post and the ends
    # of the ribs. Leave the web alone, including the two thin arms.
    bm = blank.copy()
    bm.normal_update()
    edges = []
    for e in bm.edges:
        a,b = map(world,e.verts)
        if abs(a.y-b.y) > .002 or min(abs(a.y-t) for t in (-1145,-1142,-1138,-1126)) > .02:
            continue
        if not e.is_convex or e.calc_face_angle(0) < .53:
            continue
        if min(h.calc_length()*1000 for v in e.verts for h in v.link_edges) < clearance:
            continue
        if e.calc_length()*1000 > 2*clearance:
            edges.append(e)
    if edges:
        bmesh.ops.bevel(bm,geom=edges,affect='EDGES',offset=.002,
                        segments=1,clamp_overlap=True,profile=.5)
    if not frame_shell(bm):
        bm.free()
        return False
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    return True


def frame_shell(bm):
    # The returns meet at (940,-1100,11800). Keep the Boolean's separate
    # corner vertices there. Welding them gives four faces on one edge.
    if not bm.faces or not all(e.is_manifold for e in bm.edges):
        return False
    if not all(e.is_contiguous for e in bm.edges):
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.normal_update()
    if not all(e.is_contiguous for e in bm.edges):
        return False
    unseen = set(bm.faces)
    stack = [unseen.pop()]
    while stack:
        for edge in stack.pop().edges:
            for face in edge.link_faces:
                if face in unseen:
                    unseen.remove(face)
                    stack.append(face)
    if unseen:
        return False
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
        bm.normal_update()
    return bm.calc_volume(signed=True) > 0


def frame_passages(bm):
    import mathutils
    tree = mathutils.bvhtree.BVHTree.FromBMesh(bm)
    # Probe all the actual drill axes from the front, including the
    # three rectangular slots. The eight blind drills stop at -1109.
    for tool in r.parts['CH-323'].piece.cut:
        x,y,z = [(a+b)*.5 for a,b in zip(tool.lo,tool.hi)]
        start = Vector(r.local(o,(x,-1.090,z)))
        hit = tree.ray_cast(start,Vector((0,-1,0)),.065)[0]
        if y < -1.080:  # Through cutters centre on -1100, blind on -1059.
            if hit is not None:
                return False
        elif hit is None or abs(hit.y+origin.y+1.109) > .0001:
            return False
    return True


def pierce_frame():
    # Drill the untouched closed casting first and retain it while trying
    # the two edge clearances. Each trial starts again before drilling.
    blank = bmesh.new()
    blank.from_mesh(o.data)
    r.holes(o)
    drilled = bmesh.new()
    drilled.from_mesh(o.data)
    closed = frame_shell(drilled) and frame_passages(drilled)
    result = drilled
    clearance = None
    for size in (2.1,5.0):
        try:
            if not frame_edges(blank,size):
                continue
            r.holes(o)
        except (RuntimeError,ValueError) as error:
            print(o.name,'skipping bevel at clearance',size,error)
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        if triangles() <= limit and frame_shell(bm) and frame_passages(bm):
            result = bm
            closed = True
            clearance = size
            break
        bm.free()
    for edge in result.edges:
        if edge.calc_face_angle(0) > radians(15.5):
            edge.smooth = False
    result.to_mesh(o.data)
    o.data.update()
    if result is not drilled:
        result.free()
    drilled.free()
    blank.free()
    print(o.name,'triangles',triangles(),'/',limit,'edge clearance',clearance,
          'closed and drilled',closed)
    return closed and triangles() <= limit


def frame(obj):
    begin(obj, 323)
    # The left diagonal lies on x+z=13025, the right on z-x=11535.
    # Terminate below the four triangular gussets. The bottom two dies
    # stop above the whole swept seat of the transverse rib.
    fields = [
        [(510,12479),(594,12395),(717,12436),
         (717,12498),(672,12546),(575,12546)],
        [(773,12436),(896,12395),(980,12479),
         (915,12546),(818,12546),(773,12498)],
        [(900,12321),(1175,12321),(1175,12544),(1045,12544),(900,12399)],
        [(652,11985),(717,11985),(717,12122),(652,12144)],
        [(773,11985),(938,11985),(938,12163),(857,12163),(773,12122)],
        [(590,12284),(597,12350),(559,12429),(446,12542),(335,12542)],
        rect(965,1175,11640,12150),
    ]
    q = sqrt(.5)
    # Set the fillet roots inside the minor radius of the faceted ring.
    # Sink each base into the web. If a root hits a facet junction,
    # re-cut with a deeper overlap and a coarser pocket corner.
    for root,steps in [(134.5, 3 if initial < 3400 else 2),(133.6,2)]:
        if root < 134:
            r.body(o)
        for i,line in enumerate(fields):
            r.cut(o,pocket('y',-1110,3,line,4,13 if i != 6 else 24,steps))
        for axis in [(-q,q),(0,1),(q,q),(0,-1)]:
            at_ring(12280,axis,root,-1137,-1110)
        if pierce_frame():
            return


def cover(obj):
    begin(obj, 343)
    # The recess for the corner rubber begins just below the lower field.
    for line in [
        [(475,11445),(593,11539),(593,11610),(475,11492)],
        [(579,11444),(684,11444),(702,11462),(635,11498),(579,11453)],
        [(660,11751),(699,11766),(699,11808),(682,11802),(660,11802)],
        [(751,11770),(819,11753),(837,11759),(808,11808),
         (793,11802),(769,11802),(751,11811)]
    ]:
        r.cut(o, pocket('y', -1118, 3, line, 3, 4, 3))
    length = hypot(245,195)
    at_ring(11620, (-245/length,-195/length), 129, -1138, -1118)
    at_ring(11620, (0,1), 129, -1138, -1118, 20, 7)
    for s in (-1,1):
        fillet(725+6.6*s,11846.1,(s,0),(0,-1),15,-1138,-1118)
    forge((-1144,-1142,-1139))


def kerb(obj):
    begin(obj, 330)
    q = sqrt(.5)
    # Two toes, both shoulders of the apex and the outboard toe per half.
    for s in (-1,1):
        for x,z,dx,dz in [(31.6,12468.6,1,1), (218.5,12468.6,-1,1),
                          (116.6,12569.4,-1,-1), (135.5,12569.4,1,-1),
                          (332.9,12468.3,-1,1)]:
            fillet(s*x,z,(s*dx,0),(s*dx*q,dz*q),6.5,
                   -1140 if x > 300 else -1137,-1116)
    forge((-1141,-1138))


def outline():
    # Convex footprint of the unpierced blank, before its factory edge slope.
    pts = sorted({(round(world(v).x,2), round(world(v).z,2)) for v in o.data.vertices})
    def chain(seq):
        h = []
        for x,z in seq:
            while len(h) >= 2:
                a,b = h[-2]
                c,d = h[-1]
                if (c-a)*(z-b)-(d-b)*(x-a) > .035*hypot(x-a,z-b):
                    break
                h.pop()
            h.append((x,z))
        return h[:-1]
    return chain(pts) + chain(reversed(pts))


def band(line, low, high):
    for z, sign in [(low,1),(high,-1)]:
        out = []
        for i, (x1,z1) in enumerate(line):
            x0,z0 = line[i-1]
            if (z0-z)*(z1-z) < 0:
                out.append((x0+(x1-x0)*(z-z0)/(z1-z0),z))
            if (z1-z)*sign >= 0:
                out.append((x1,z1))
        line = out
    return line


def break_back():
    # The outer slope is already present. Only break its arris on the back.
    face = max((p for p in o.data.polygons if p.normal.y < -.93),key=lambda p:p.area)
    normal = face.normal.copy()
    anchor = world(o.data.vertices[face.vertices[0]])
    edit(2, lambda p,d: abs((p-anchor).dot(normal)) < .025 and abs(d.dot(normal)) < .001)
    return anchor, normal


def skin(obj):
    begin(obj,335)
    blank = outline()
    p, n = break_back()
    # Depth w measured normal to the sheet, z always in robot coordinates.
    def lean(x,w,z):
        return x, p.y - (w + (z-p.z)*n.z)/n.y, z
    front = max(-(world(v)-p).dot(n) for v in o.data.vertices)
    lip = inset(blank,60)
    field = pocket('y',0,2.9,lip,9,transform=lean)
    # Keep all five seats at full skin height. A land cut by the margin
    # becomes a scallop in the margin, with the same slope either way.
    pads = [(1056,12545.4),(1510,12545.4),(845,11950),(1110,11550),(1270,11550)]
    for x,z in pads:
        boss = loft('y',[(w,circle(x,z,24+9*w/2.9,24)) for w in (-1,4)],lean)
        boolean(field,[boss],'DIFFERENCE')
    r.cut(o,field)

    # A single branching cutter avoids a second bevel at either T.
    # Clip its ends against the perimeter. The grooves flare from 6 to 16.
    close = max(x for x,z in band(inset(lip,10),11759,11761)) < 1374
    def channels(h):
        end = ([(1360+h,11760-h)] if close else
               [(1510,11760-h),(1510,11760+h),(1360+h,11760+h)])
        return [(775,11760-h)] + end + [(1360+h,12640),(1360-h,12640),
                (1360-h,12140+h),(775,12140+h),(775,12140-h),
                (1360-h,12140-h),(1360-h,11760+h),(775,11760+h)]
    # Where the sloping margin meets the upright, carry just the elbow
    # into the margin. The cutter must start above the unsunk surface.
    def ends(w):
        line = inset(lip,10+1.25*(w-2.9))
        return [(x+80 if close and x>1200 else x,z) for x,z in line]
    grooves = loft('y',[(-.3,channels(12)),(6.9,channels(3))],lean)
    stop = loft('y',[(w,ends(w)) for w in (-1,8)],lean)
    boolean(grooves,[stop],'INTERSECT')
    r.cut(o,grooves)
    # The four full-width rails carry all the blind threads and rubber.
    # Allow for the projected offset between a thread's start and its seat.
    clear = inset(blank,22)
    for low, high in [(12332,12518),(11982,12268),(11582,11918)]:
        line = band(clear,low,high)
        steps = 6 if initial < 1820 else (3 if initial < 2050 else 2)
        r.cut(o,pocket('y',front,-6,line,3.5,20,steps,lean))
    done()


def sill(obj):
    begin(obj,333)
    blank = outline()
    break_back()
    r.cut(o,pocket('y',-1140,2.9,inset(blank,25),9))
    # Full-height lands under the strip. Its projected clear spans sum to
    # 664 mm over a 1200 mm seat. Leave an end cell outside each last screw.
    cells = [rect(-64,64,11282,11388)]
    for s in (-1,1):
        for a,b in [(136,294),(356,386),(464,544)]:
            cells.append(rect(min(s*a,s*b), max(s*a,s*b),11282,11388))
        cells.append([(s*x,z) for x,z in [(606,11282),(684,11282),
                                          (655,11388),(606,11388)]])
    for line in cells:
        r.cut(o,pocket('y',-1120,-6,line,3.2,12,6 if initial < 750 else 5))
    done()


def corner(obj):
    begin(obj,345)
    blank = outline()
    break_back()
    r.cut(o,pocket('y',-1140,2.8,inset(blank,25),9))
    # The deep rectangular core already in the design ends at -1134.
    # Leave a continuous rail around it and around the four fasteners.
    for line in [
        [(714,11288),(750,11288),(750,11454),(687,11397)],
        [(763,11286),(893,11286),(938,11330),(907,11330),(899,11336),
         (841,11336),(837,11309),(803,11309),(799,11336),(763,11336)],
        [(930,11368),(977,11368),(1004,11395),(1004,11417),
         (968,11417),(968,11453),(1004,11453),(1004,11544),(930,11544)],
        [(831,11528),(872,11528),(872,11546),(849,11546)]
    ]:
        r.cut(o,pocket('y',-1120,-4,line,2.3,6,4 if initial < 460 else 3))
    done()


def clamp(obj):
    begin(obj,321)
    # Break the exposed corner of the short return above the spine.
    r.cut(o,prism('z',11480,11620,[(1068,-1074),(1082,-1088),(1082,-1074)]))
    edit(2.4)
    # Waist open to the rear, ending nine short of the ground face.
    for sign in (-1,1):
        edge = 11550 + 60*sign
        line = [(1206,-1140),(1300,-1140),(1300,-1109),(1206,-1109)]
        r.cut(o,pocket('z',edge,-12*sign,line,7,(0,0,11,11),7))
    # Do not interrupt the foot rubber at its upper and lower edges.
    r.cut(o,pocket('y',-1130,12,rect(1140,1240,11531,11569),5,15,8))
    r.cut(o,pocket('y',-1100,-5,rect(1140,1240,11513,11587),3,17,8))
    done()

    def machined(at, normal):
        x,y,z = (a*1000 for a in at)
        if abs(y+1100) < .03 and abs(normal[1]) > .999:
            return True
        return any(abs(hypot(x-c,z-11550)-8.3) < .3 and abs(normal[1]) < .02
                   for c in (1000,1334))
    r.paint(o,'K.Steel',machined)


def hanger(obj):
    begin(obj,338)
    for s in (-1,1):
        x = 1190+110*s
        r.cut(o,prism('y',-1300,-1200,[(x-12*s,12342),(x+4*s,12326),(x+4*s,12342)]))
    # The slot arches and their full-height cheeks carry the two posts.
    bridge = [(1133,12209),(1142,12245),(1238,12245),(1247,12209)]
    r.cut(o,prism('y',-1230,-1204,rounded(bridge,(0,9,9,0),7)))
    edit(1.6)
    for x,X in [(1091,1137),(1163,1217),(1243,1289)]:
        # Back of the leaning seat at the pocket floor is -1282.9.
        # The two webs left between the cells are centred on the screw axes.
        mouth = rounded(rect(x,X,-1274,-1223),9,7)
        foot = rounded(rect(x+.7,X-.7,-1267,-1223.7),8.3,7)
        r.cut(o,loft('z',[(12340,inset(mouth,-2.6)),(12336,inset(mouth,1.4)),
                          (12296,foot)]))
    r.cut(o,pocket('y',-1210,-3.5,rect(1092,1288,12268,12295),2,10,8))
    done()


def rib(obj):
    begin(obj,327)
    for s in (-1,1):
        z = 11950+22.5*s
        r.cut(o,prism('y',-1150,-1120.4,[(859,z+4*s),(874,z-11*s),(874,z+4*s)]))
    # The two faces of the web draft at 3 in 35. Roll a five radius
    # into the neck on all four sides of the circular screw boss.
    for s in (-1,1):
        for side in (-1,1):
            def neck(y):
                h = 8 + (y+1145)*3/35
                radius = h+11.5
                cx = sqrt((radius+5)**2-(h+5)**2)
                arc = atan2(cx,h+5)
                line = [(cx-6,h-2),(cx,h-2)]
                for j in range(6):
                    t = arc*j/5
                    line.append((cx-5*sin(t), h+5-5*cos(t)))
                line.append((cx-6,h+3.6))
                return [(680+side*x,11950+s*z) for x,z in line]
            r.join(o,loft('y',[(y,neck(y)) for y in (-1145,-1118)]))
    edit(1.2,lambda p,d: abs(p.y+1145)<.01 and abs(d.y)<.001)
    for s in (-1,1):
        def draft(x,y,w):
            return x,y,11950+s*(8+(y+1145)*3/35+w)
        r.cut(o,pocket('z',0,-4,rect(707,793,-1141,-1123),3,6,6,draft))
    done()


def turned(x,z,profile,n,phase=0,solid=False):
    # Parallel rings. The last segment closes the bore for annular work.
    pts, faces = [], []
    for y,radius in profile:
        for j in range(n):
            a = phase+2*pi*j/n
            pts.append((x+radius*cos(a),y,z+radius*sin(a)))
    for i in range(len(profile)-int(solid)):
        a, b = i*n, (i+1)*n % len(pts)
        for j in range(n):
            k = (j+1) % n
            faces.append((a+j,a+k,b+k,b+j))
    if solid:
        faces.extend([list(range(n)), list(range(len(pts)-n,len(pts)))])
    r.swap(o,mesh(pts,faces))


def indexing(x,z,y,radius):
    ring = [world(v) for v in o.data.vertices]
    angles = [atan2(p.z-z,p.x-x) for p in ring if abs(p.y-y)<.02
              and abs(hypot(p.x-x,p.z-z)-radius)<.02]
    return (len(angles),min(angles)) if len(angles)>=24 else (24,0)


def grip(angle,line,start,end):
    a,b = cos(angle),sin(angle)
    r.cut(o,prism('y',start,end,[(745+a*u-b*v,12280+b*u+a*v) for u,v in line]))


def rim(obj):
    begin(obj,325,False)
    n, phase = indexing(745,12280,-1084,95)
    # Preserve the drawn barrel and its facet phase through the seat.
    # Only a blank finer than 40 sides would exceed the turning budget.
    outer = 95
    if n > 40:
        outer = min(95,95.2*cos(pi/n)-.012)
        n = 40
    profile = [(-1122,92),(-1122,98),(-1119,98),(-1119,105),
               (-1110,105),(-1110,outer)]
    # Leave a full cylinder to -1089.7, 1.3 past the last contact.
    # Three consecutive V's share their crests. At 40 sides let the
    # last crest form the arris of the end face (15 rings, 1200 tris).
    pitch = 1.5 if n <= 38 else 1.9
    for i in range(7):
        profile.append((-1089.7+i*pitch/2,outer-(.26 if i%2 else 0)))
    if n <= 38:
        profile.append((-1084,outer))
    profile += [(-1084,90),(-1120,90)]
    turned(745,12280,profile,n,phase)
    # The recesses run through the turned step, leaving a continuous
    # 5 mm shoulder at the frame. Two splayed cheeks in each finger scallop.
    for i in range(8):
        grip(phase+pi*i/4,[(100,-8),(100,8),(108,16),(108,-16)],-1124,-1115)
    done(False)


def nut(obj):
    begin(obj,326,False)
    edit(1,lambda p,d: abs(p.y+1092)<.02 and hypot(p.x-745,p.z-12280)>99)
    for i in range(14):
        grip(2*pi*i/14,rect(98.8,106,-9,9),-1096,-1090)
    done(False)


def guide(obj):
    begin(obj,346,False)
    n,phase = indexing(435,11455,-1130,12.5)
    # Ease only the outside of the thin nose at the plate.
    turned(435,11455,[(-1130,6.7),(-1130,12),(-1129.5,12.5),(-1121.5,12.5),
                      (-1121.5,17.5),(-1121,18),(-1118.5,18),(-1118,17.5),
                      (-1118,12.5),(-1110.5,12.5),(-1110,12),(-1110,11.4),
                      (-1126.5,11.4),(-1126.5,6.2)],min(32,n),phase)
    done(False)


def key(obj):
    begin(obj,347)
    # The central wing stands 4 above the two thumb rests. Keep the
    # spring bearing, cross-pin slot and the guide neck as drawn.
    turned(435,11455,[(-1142,12),(-1136,12),(-1136,6),
                      (-1120,6),(-1119,5),(-1117,5),(-1116,6),
                      (-1088.1,6),(-1087,4.8)],24,phase=.061,solid=True)
    q = sqrt(.5)
    line = rounded(rect(-18,18,-5,5),4.5,5)
    wing = [(435+q*(a-b),11455+q*(a+b)) for a,b in line]
    r.join(o,prism('y',-1146,-1138,wing))
    done()


def wedge(obj):
    begin(obj,334)
    # Struck end beyond x=470, clear of the plate throughout insertion.
    def head(x):
        f = -1089.5+(x-385)/23+3
        return [(-1101,11338),(f-2,11338),(f,11340),(f,11350),
                (f-2,11352),(-1101,11352),(-1103,11350),(-1103,11340)]
    r.join(o,loft('x',[(488,head(488)),(499,head(499)),(500,inset(head(500),1))]))
    # Preserve both slope faces and both flats in the peg slot.
    for z,d in [(11341,1),(11349,-1)]:
        for a,b in [(390,408),(437,483)]:
            line = [(a,-1097.6),(b,-1097.6),
                    (b,-1092+(b-385)/23),(a,-1092+(a-385)/23)]
            r.cut(o,pocket('z',z,d,line,.8,2.4,4))
    done()


def hook(obj):
    begin(obj,344)
    r.cut(o,prism('x',660,680,[(-1100,11838),(-1087,11825),(-1087,11838)]))
    r.cut(o,prism('x',660,680,[(-1102,11803),(-1094,11795),(-1102,11795)]))
    edit(.55)
    # Shallow dies leave 2.2 mm to the tapped hole at its nearest point.
    line = [(-1107,11818),(-1107,11832),(-1098.5,11832),
            (-1092.6,11826.1),(-1092.6,11801),(-1096.4,11801),(-1096.4,11818)]
    for x,d in [(663,1.5),(677,-1.5)]:
        r.cut(o,pocket('x',x,d,line,.65,1.45,3))
    done()


budgets = {'CH-335':2800,'CH-333':1840,'CH-345':1050,'CH-323':4800,
           'CH-343':3000,'CH-325':1400,'CH-326':900,'CH-327':1020,'CH-330':1200,
           'CH-321':1780,'CH-338':1840,'CH-346':900,'CH-347':600,'CH-334':420,
           'CH-344':450}
for number, shape in [(323,frame),(343,cover),(335,skin),(333,sill),(345,corner),
                      (321,clamp),(338,hanger),(327,rib),(330,kerb),(325,rim),
                      (326,nut),(346,guide),(347,key),(334,wedge),(344,hook)]:
    r.shape(number,shape)

r.finish(budgets={'CH-335': 2800, 'CH-323': 4800, 'CH-343': 3000, 'CH-325': 1400,
                  'CH-346': 900, 'CH-347': 600},
         grow={'CH-333': .001, 'CH-335': .001, 'CH-345': .001, 'CH-347': .001,
               'CH-323': .008, 'CH-343': .008, 'CH-327': .008, 'CH-330': .012})

