"""Load frame inside the open pauldron. Level coordinates except for the ear feet."""
import sys, math; sys.path.insert(0, 'models/arms/src')
from arms import *
from curved import *

r = Run('arms_pauldron_frame')
CO, SI = math.cos(math.radians(18.5)), math.sin(math.radians(18.5))


def at(x, y, z): x -= 2.45; z -= 14.4; return CO*x+SI*z, y, CO*z-SI*x            # a level place in arm axes


def slab(o, line, y0, y1, small=None):
    """A closed solid: the outline in level (x, z) from y0 to y1; small, of as many corners, is its outline at y1."""
    return rings(r, o, [[(x, y0, z) for x, z in line], [(x, y1, z) for x, z in small or line]], at)


def offsets(line, widths):
    """Mitres at the intersection of successive parallel wall faces."""
    edges = []
    for a,b,w in zip(line,line[1:]+line[:1],widths):
        x,z = (a[1]-b[1])/math.dist(a,b), (b[0]-a[0])/math.dist(a,b)
        edges.append((x,z,w))
    result = []
    for (x,z),(u,v,t),(a,b,w) in zip(line,edges[-1:]+edges[:-1],edges):
        det = u*b-v*a
        result.append((x+(t*b-v*w)/det,z+(u*w-t*a)/det))
    return result

def facet(o, a, b, y, c, side=1, reach=.02, limit=None, runout=False):
    """Take c off the edge from a to b (the part to the left) at the outer face y; side is the way that face looks along Y."""
    e = math.hypot(b[0]-a[0], b[1]-a[1]); u = (b[0]-a[0])/e, (b[1]-a[1])/e; n = -u[1], u[0]; a, b = (a[0]-reach*u[0], a[1]-reach*u[1]), (b[0]+reach*u[0], b[1]+reach*u[1]); k = .01
    P = [(-k, side*k), (-k, -side*(c+k)), (c+k, side*k)]
    def end(q,d,h):
        x,z = q[0]+n[0]*d, q[1]+n[1]*d
        if limit is not None and x > limit:
            z += (limit-x)*u[1]/u[0]
            x = limit
        if runout and q == b:
            x -= u[0]*d
            z -= u[1]*d
        return at(x, y+h, z)
    return rings(r, o, [[end(q,d,h) for d,h in P] for q in (a,b)], lambda *p: p)


def rounded(line, radius, steps, shrink=0):
    """Tangent arcs about fixed centres for the mouth and floor of a bay."""
    out = []
    for a, b, c in zip(line[-1:]+line[:-1], line, line[1:]+line[:1]):
        p = Vector(b)
        u, v = (Vector(a)-p).normalized(), (Vector(c)-p).normalized()
        half = u.angle(v)/2
        centre = p + (u+v).normalized()*(radius/math.sin(half))
        start = p + u*(radius/math.tan(half)) - centre
        turn = math.copysign(math.pi-2*half, v.cross(u))
        for i in range(steps+1):
            angle = math.atan2(start.y, start.x) + turn*i/steps
            out.append((centre.x+(radius-shrink)*math.cos(angle),
                        centre.y+(radius-shrink)*math.sin(angle)))
    return out


def bay(o, line, face, depth, radius=.024, steps=9, taper=.005, place=at):
    sign = math.copysign(1, depth)
    return rings(r, o, [[(x, face+sign*h, z) for x, z in rounded(line, radius, steps, d)]
                        for h, d in [(-.003, -.003*taper/abs(depth)), (abs(depth), taper)]], place)


def rect(a,b,c,d):
    return [(a,c),(b,c),(b,d),(a,d)]


def truss(o):
    r.body(o)
    # Tangent haunches at the re-entrant corners of the two windows.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    origin = Vector(r.local(o,(0,0,0)))
    def level(v):
        x,y,z = v.co-origin
        return Vector((2.45+CO*x-SI*z,14.4+SI*x+CO*z))
    corners = []
    for e in bm.edges:
        if e.calc_face_angle_signed(0) >= -.30 or abs((e.verts[0].co-e.verts[1].co).y)<.039:
            continue
        v = max(e.verts,key=lambda v:v.co.y)
        p = level(v)
        if p.y<13.46 or not (3.10<p.x<3.67 or (p.x>2.87 and p.y>14.85 and p.y<15.03)):
            continue
        near = [level(k.other_vert(v))-p for k in v.link_edges if k!=e]
        if len(near)==2:
            a,b = [q.normalized()*min(q.length*.42,.06) for q in near]
            corners.append([p-.08*(a+b)]+[p+a*(1-i/6)**2+b*(i/6)**2 for i in range(7)])
    bm.free()
    for line in corners:
        r.join(o,slab(o,line,.51,.55))
    # Break the two plate faces independently so short mitres cannot
    # clamp the bevel along an entire chord.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    cuts = []
    for e in bm.edges:
        if e.calc_face_angle_signed(0)<.88 or e.calc_length()<.055:
            continue
        a,b = map(level,e.verts)
        if (a-b).length<.05:
            continue
        n = next(f.normal for f in e.link_faces if abs(f.normal.y)<.5)
        if (b-a).cross(Vector((CO*n.x-SI*n.z,SI*n.x+CO*n.z)))>0:
            a,b=b,a
        y = (e.verts[0].co-origin).y
        cuts.append((a,b,y))
    bm.free()
    for a,b,y in cuts:
        r.cut(o,facet(o,a,b,y,.006,1 if y>.53 else -1,reach=.002))
    U,P,E,L = (3.05,13.75716),(2.81,15.11),(3.84,14.31),(3.1642,13.41575)
    for name,A,B,w,lo,hi in [('UP',U,P,.051,.12,.90),('EL',E,L,.0625,.14,.88),
                             ('UE',U,E,.0475,.10,.84),('PE',P,E,.056,0,1)]:
        length = math.dist(A,B)
        u,v = ((b-a)/length for a,b in zip(A,B))
        def pt(t,n):
            return A[0]+t*u-n*v,A[1]+t*v+n*u
        def tx(x,n=0):
            return (x-A[0]+n*v)/u
        start,end = lo*length,hi*length
        for side in [-1,1]:
            n = side*w
            spans = [(start,end)]
            if name=='PE':
                spans = [(tx(a,n),tx(b,n)) for a,b in
                         ([(3.225,3.72)] if side>0 else [(2.88,2.95),(3.19,3.70)])]
            a,b = start,end
            if name=='PE':
                a,b = tx(2.93,n),tx(3.61 if side<0 else 3.71,n)
            if name=='UE':
                b = tx(3.61,n) if side>0 else length*.60
            if name=='EL':
                a = (13.96-A[1]-n*u)/v if side>0 else length*.32
            if side>0:
                a,b = b,a
            r.cut(o,facet(o,pt(a,n),pt(b,n),.55,.018,reach=0))
            for a,b in spans:
                def rail(d):
                    return [pt(t,side*(w-h)) for t,h in [(a+d,d+.00015),(b-d,d+.00015),(b-d,.016),(a+d,.016)]]
                r.join(o,slab(o,rail(0),.518,.426),slab(o,rail(0),.426,.42,rail(.006)))
        if name=='PE':
            start,end = tx(3.231),tx(3.602)
        if name=='UE':
            end = .7*length
        if name=='EL':
            start = .30*length
        mid = (start+end)/2
        for a,b in [(start,mid-.010),(mid+.010,end)]:
            if name=='PE':
                if a==start: b=tx(3.365)-.024
                else: a=tx(3.365)+.024
            line = [pt(t,h) for t,h in rect(a,b,.020-w,w-.020)]
            tool = bay(o,line,.51,.014,.015,6,.002)
            r.cut(o,tool)
        if name=='PE':
            mid=tx(3.365)
        r.join(o,slab(o,[pt(t,h) for t,h in rect(mid-.010,mid+.010,.013-w,w-.013)],.44,.512))
    r.holes(o)
    split_faces(o)


def split_faces(o):
    # Split nonplanar boolean faces without introducing seams across seats.
    mesh = o.data
    mesh.update()
    mesh.calc_loop_triangles()
    area = [0.0]*len(mesh.polygons)
    for tri in mesh.loop_triangles:
        area[tri.polygon_index] += tri.area
    bm = bmesh.new()
    bm.from_mesh(mesh)
    faces = [f for f in bm.faces if abs(f.calc_area()-area[f.index])>1.e-7]
    if faces:
        bmesh.ops.triangulate(bm,faces=faces)
        bm.to_mesh(mesh)
    bm.free()


def leg(sign, drop):
    def make(o):
        r.body(o)
        outline = [(3.63,14.435),(3.715,13.53-drop),(3.80,13.39-drop),
                   (4.035,13.58-drop),(3.96,14.435)]
        inner = offsets(outline,[.014]*4+[0])
        def trim(a,b,h):
            return (a[0]+(b[0]-a[0])*(h-a[1])/(b[1]-a[1]),h)
        def rim(line,left,right):
            return [trim(line[0],line[1],left),*line[1:4],trim(line[4],line[3],right)]
        for root,tip,left,right in [(.59,.68,14.25,14.25),(.55,.46,13.95,14.22)]:
            section = rim(outline,left,right)+rim(inner,left,right)[::-1]
            r.join(o,slab(o,section,sign*root,sign*tip))
        # Break the exposed perimeter only on the narrow returns.
        bm = bmesh.new()
        bm.from_mesh(o.data)
        y0 = r.local(o,(0,0,0))[1]
        edges = []
        for e in bm.edges:
            if e.calc_face_angle_signed(0)<math.radians(50):
                continue
            if abs(abs((e.verts[0].co.y+e.verts[1].co.y)*.5-y0)-.68)<.001 or abs(abs((e.verts[0].co.y+e.verts[1].co.y)*.5-y0)-.46)<.001:
                if any(abs(f.normal.y)>.99 for f in e.link_faces):
                    if min(math.dist((v.co.x,v.co.z),(p[0],p[2])) for v in e.verts
                           for p in [r.local(o,at(x,0,z)) for x,z in inner])<.001:
                        continue
            edges.append(e)
        bmesh.ops.bevel(bm,geom=edges,offset=.006,segments=1,affect='EDGES',clamp_overlap=True)
        bm.to_mesh(o.data)
        bm.free()
        low = 13.80-drop
        for face,depth,land in [(.59,-.013,.042),(.55,.013,.026)]:
            top = 14.102-land if face==.59 else 13.995
            fields = [[(3.758,low+land),(3.97,low+land),(3.95,top),(3.73,top)],
                      [(3.767,low-land),(3.794,13.524-drop),(3.985,13.633-drop),(3.985,low-land)]]
            if face==.59:
                fields += [[(3.696,14.152),(3.94,14.152),(3.922,14.252),(3.682,14.252)]]
            for line in fields:
                r.cut(o,bay(o,line,face*sign,depth*sign,.016,10,.003))
        r.holes(o)
    return make


def across(y,x,z):
    return at(x,y,z)


def vertical(x,z,y):
    return at(x,y,z)


def pocket(o,place,face,depth,a,b,c,d,radius=.012,steps=7):
    r.cut(o,bay(o,rect(a,b,c,d),face,depth,radius,steps,.003,place))


def ends(o):
    r.holes(o)
    split_faces(o)
    r.paint(o,'K.Steel',lambda p,n: abs(p[1])>.50999 and abs(n[1])>.999)


def beam(nose):
    def make(o):
        r.body(o)
        broken(o,.006,angle=50)
        bottom,top = (14.335,14.465) if nose else (14.838,14.952)
        centre = [(-.32,-.123),(-.103,.103),(.123,.32)]
        ends_y = [(-.45,-.395),(.395,.45)]
        sides = [(3.78,.045)] if nose else [(3.045,.045),(3.205,-.045)]
        for x,depth in sides:
            for a,b in centre+ends_y:
                small = a>.32 or b<-.32
                pocket(o,across,x,depth if nose or not small else depth*.025/.045,
                       a,b,bottom,top,.017 if small else .026,6)
        if nose:
            for sign in (-1,1):
                r.cut(o,r.solid('rod',at(3.8645,sign*.21,14.495),(-SI,0,-CO),.007,.01195,on=o))
                a,b=sorted((sign*.40,sign*.46))
                pocket(o,vertical,14.49,-.012,3.816,3.934,a,b,.014,1)
                pocket(o,across,3.97,-.012,a,b,14.34,14.46,.014,1)
            pocket(o,across,3.97,-.012,-.32,.32,bottom,top,.026,6)
            for a,b in [(-.32,.32)]+ends_y:
                pocket(o,vertical,14.31,.030,3.845,3.94,a,b,.018,1 if abs(a+b)>.1 else 6)
            pocket(o,vertical,14.49,-.012,3.81,3.94,-.165,.165,.024,6)
            for a,b in [(-.315,-.243),(.243,.315)]:
                pocket(o,vertical,14.49,-.012,3.82,3.91,a,b,.016,1)
        else:
            for z,d in [(14.81,.012),(14.98,-.012)]:
                for a,b in [(-.31,.31),(-.47,-.405),(.405,.47)]:
                    pocket(o,vertical,z,d,3.075,3.175,a,b,.017,6)
        ends(o)
    return make


def crosshead(o):
    r.body(o)
    # Keep the bevel clear of the 5 mm step over the lifting lugs.
    for a,b,z,h in [(2.62,2.66,15.072,15.221)]:
        for x,d in [(a,1),(b,-1)]:
            for base,k in [(z,1),(h,-1)]:
                line = [(x-d*.002,base-k*.002),(x+d*.008,base-k*.002),(x-d*.002,base+k*.008)]
                spans = [(-.52,.52)]
                if d<0:
                    spans = [(-.41,.41)] if k>0 else [(-.52,.52)]
                for lo,hi in spans:
                    r.cut(o,slab(o,line,lo,hi))
    end = [(2.62,15.072),(2.90,15.072),(2.90,15.14),(2.66,15.14),
           (2.66,15.221),(2.62,15.221)]
    for s in [-1,1]:
        for a,b in zip(end,end[1:]+end[:1]):
            r.cut(o,facet(o,a,b,.51*s,.006,s,reach=.001))
        for a,b in zip(end,end[1:4]):
            if a==end[0]:
                a=(2.66,15.072)
            r.cut(o,facet(o,a,b,.41*s,.006,-s,reach=.0005))
        for y,side in [(.16,-1),(.26,1)]:
            r.cut(o,facet(o,(2.66,15.095),(2.826,15.095),s*y,.006,s*side,reach=-.003))
            r.cut(o,facet(o,(2.812,15.216),(2.668,15.216),s*y,.006,s*side,reach=0))
        # A spotface opens the lifting hole cleanly through the forged surface.
        r.cut(o,r.solid('rod',at(2.76,s*.21,15.225),(-SI,0,-CO),.012,.020,on=o))
        r.cut(o,slab(o,[(2.79,15.227),(2.84,15.177),(2.84,15.24),(2.79,15.24)],s*.15,s*.27))
    for s in [-1,1]:
        # Set 5 into plate and arm, clear of the arm's broken edge: only touching them, it left a seam that counted as a hole.
        r.join(o,slab(o,[(2.655,15.08),(2.73,15.08),(2.66,15.13),(2.655,15.13)],s*.35,s*.415))
    for a,b in [(-.325,-.22),(-.20,.20),(.22,.325)]:
        pocket(o,across,2.62,.014,a,b,15.09,15.205,.019,6)
    pocket(o,across,2.66,-.014,-.14,.14,15.09,15.205,.018,6)
    for s in [-1,1]:
        for y,d in [(.16,.018),(.26,-.018)]:
            pocket(o,at,s*y,s*d,2.685,2.805,15.112,15.195,.016,6)
        pocket(o,at,s*.41,s*.04,2.68,2.88,15.088,15.124,.014,6)
    ends(o)


def foot(o):
    r.body(o)
    broken(o,.006,angle=50)
    for z in [-.90,-.98,-1.06]:
        r.join(o,r.solid('prism',[(.34,.33),(.40,.418),(.34,.418)],'z',z-.007,z+.007,on=o))
    pocket(o,lambda y,x,z:(x,y,z),.402,-.030,.434,.494,-1.07,-.89,.021,18)
    r.holes(o)
    r.paint(o,'K.Steel',lambda p,n: (p[0]<.30001 and n[0]<-.999) or (p[1]>.50999 and n[1]>.999))


r.relieve(678)
r.shape(676,truss)
r.shape(679,leg(1,0))
r.shape(680,leg(-1,.11))
r.shape(678,beam(True))
r.shape(677,beam(False))
r.shape(674,crosshead)
r.shape(675,foot)
r.plain(679,'The upper half bears on the side truss','-Y')
r.plain(680,'The upper half bears on the side truss','+Y')
r.finish(grow={'AR-676': .095, 'AR-679': .095, 'AR-680': .095, 'AR-675': .065, 'AR-674': .065})
