"""Thrust box. All sections in booster millimetres, h measured out from the web."""
import sys
sys.path.insert(0, 'models/boosters/src')
from boosters import *
from math import sin, cos, pi, hypot, atan2, tan, acos, radians

r = Run('boosters_thrust_forged')
r.relieve(202, 208, 209)


def mesh(o, rows):
    # Closed tool, including the two end caps. Rows follow the same outline.
    n = len(rows[0])
    verts = [r.local(o, tuple(x*.001 for x in p)) for row in rows for p in row]
    faces = [tuple(range(n)), tuple(range(len(verts)-n, len(verts)))]
    for j in range(0, len(verts)-n, n):
        for i in range(n):
            a, b = j+i, j+(i+1)%n
            faces.append((a, b, b+n, a+n))
    m = bpy.data.meshes.new('die')
    m.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(m)
    bm.free()
    return m


def die(o, place, sections):
    return mesh(o, [[place(u, z, h) for u, z in loop] for h, loop in sections])


def rect(a, b, c, d):
    return [(a,c), (b,c), (b,d), (a,d)]


def roundoff(line, radius, count=2):
    result = []
    for i, p in enumerate(line):
        v = Vector(p)
        a = (Vector(line[i-1])-v).normalized()
        b = (Vector(line[(i+1)%len(line)])-v).normalized()
        half = acos(max(-1, min(1, a.dot(b))))/2
        rad = radius[i] if isinstance(radius, tuple) else radius
        if not rad:
            result.append(p)
            continue
        centre = v + (a+b).normalized()*(rad/sin(half))
        start = v+a*(rad/tan(half))-centre
        t = atan2(start.y, start.x)
        step = (pi-2*half)*(1 if b.cross(a)>0 else -1)/count
        for j in range(count+1):
            result.append((centre.x+rad*cos(t+j*step), centre.y+rad*sin(t+j*step)))
    return result


def offset(line, d):
    def normal(a,b):
        return Vector((b[1]-a[1], a[0]-b[0])).normalized()
    result = []
    for i, p in enumerate(line):
        a, b = normal(line[i-1],p), normal(p,line[(i+1)%len(line)])
        result.append(Vector(p)+(a+b)*(d/(1+a.dot(b))))
    return result


def section(o, place, line, levels, radius=0, steps=2):
    return die(o, place, [(h, roundoff(offset(line,d),radius,steps)) for h,d in levels])


def field(o, place, line, floor, depth=3, radius=13):
    return section(o, place, line, [(floor,-1.5),(floor+depth+2,2)], radius,1 if depth==3 else 2)


def trough(o, place, a, b, z, top, depth=5, width=14):
    # Round ends in the die, a slight draw on both sides.
    def slot(rad):
        return [(u+rad*cos(t*pi/4), z+rad*sin(t*pi/4))
                for u,start in ((b-width/2,-2),(a+width/2,2))
                for t in range(start,start+5)]
    return die(o, place, [(top-depth,slot(width/2-1)),(top+2,slot(width/2+.4))])


def blank(o, keep):
    # Retain the drawing's web, flange feet, keys, knee and internal webs.
    p = r.parts[o.name]
    base, *rest = [build(D.solid(q),p.at) for q in p.piece.add if keep(q)]
    r.swap(o,base)
    r.join(o,*rest)


def bay(o, place, aft):
    # One forged panel. Sink the spaces between members first, then strike
    # the lands at three heights. Shared radii leave full knots at the X's.
    mid, half, pitch = (282,160,87) if aft else (274,188,101)
    L, R = mid-half, mid+half
    start = L-36
    end = 458 if aft else 478
    panel = section(o,place,rect(start,end,-340,96),
                    [(-2,0),(29.5,-3.5),(32,-6)],10)
    # All dies are local to the panel, so that the original skin below the
    # rounded roots stays at full thickness.
    cuts = []
    slope = (half+9)/364
    def x(z):
        return half+9-slope*(z+306)
    def z(u):
        return (half+9-u)/slope-306
    w = 13*hypot(1,slope)
    post = pitch+10
    inner = pitch-10
    lo, hi = -296,56
    middle = [(-inner,lo),(inner,lo),(inner,z(inner+w)),(0,z(w)),(-inner,z(inner+w))]
    # Seven rounded wells make both junctions integral with each brace.
    outer = [(post,z(post-w)),(half,z(half-w)),(half,hi),(post,hi)]
    upper = [(x(hi)+w,hi),(inner,z(inner-w)),(inner,hi)]
    lower = [(post,lo),(x(lo)-w,lo),(post,z(post+w))]
    cells = [(middle,10)]
    for s in (-1,1):
        for line,rad in ((outer,9),(upper,7),(lower,7)):
            cells.append(([(s*u,v) for u,v in (line if s>0 else line[::-1])],rad))
    border = rect(L-6,R+6,lo-6,hi+6)
    boolean(panel,[section(o,place,border,[(26,0),(29.5,.5),(35,6)],10)],'DIFFERENCE')
    for line,rad in cells:
        line = [(mid+u,v) for u,v in line]
        # Two facets of an R11 foot, draft, then a 2.5 mm broken edge.
        cuts.append(section(o,place,line,[(0,-10),(3,-2.6),(10,.5),
                                          (23.5,2),(28,6.5)],rad,1))
    boolean(panel,cuts,'DIFFERENCE')
    # The diagonal land runs into the rail at both ends. One continuous
    # chevron leaves no seam at the crown.
    def ridge(w):
        dx = w*hypot(1,slope)
        bottom, top = lo-10,hi+10
        u = x(bottom)
        return [(mid-u-dx,bottom),(mid-u+dx,bottom),(mid,z(dx)),
                (mid+u-dx,bottom),(mid+u+dx,bottom),(mid+max(0,x(top))+dx,top),
                (mid-max(0,x(top))-dx,top)]
    cap = die(o,place,[(25,ridge(9)),(28,ridge(6))])
    boolean(panel,[cap],'UNION')
    r.join(o,panel)


def wing(o, side, aft, sign, y):
    # Local plane of the return. The back beam has a much longer return.
    x0, y1 = (460,285) if aft else (480,262)
    length = hypot(628-x0,y-y1)
    dx, dy = (628-x0)/length,(y1-y)/length
    def place(u,z,h):
        return side*(x0+u*dx-h*dy), sign*(y+u*dy+h*dx),z
    h = 28 if aft else 26
    rim = section(o,place,rect(3,length-8,-340,96),
                  [(-3,0),(h-2.5,-3),(h,-5.5)],9)
    end = length-41
    opening = rect(26,end,-296,56)
    # A pair of lower lands form the corner webs under the leaning knee.
    well = [(28,-208),(end-2,-293),(end-2,53),(28,-32)]
    boolean(rim,[section(o,place,opening,[(16,-1),(h-2.5,1),(h+3,6.5)],10,1)],'DIFFERENCE')
    boolean(rim,[section(o,place,well,[(0,-10),(3,-3),(10,0),(19,4)],9,1)],'DIFFERENCE')
    r.join(o,rim)
    # The post bridges both parting lines at the bend.
    plan = ([(436,477),(474,457),(498,484),(478,511),(438,512)] if aft else
            [(454,357),(500,342),(516,374),(492,393),(458,392)])
    def vertical(u,v,z):
        return side*u,sign*v,z
    r.join(o,section(o,vertical,plan,[(-340,-3),(-337,0),(93,0),(96,-3)],(0,0,9,9,0)))
    if not aft:
        # The short return still has a visible inside face. Keep a land
        # at the bend and stop well before the thin lip of the key.
        span = hypot(118,91.5)
        def short_inside(u,z,h):
            return side*(480+(118*u-91.5*h)/span),342-(91.5*u+118*h)/span,z
        r.cut(o,field(o,short_inside,rect(24,125,-290,80),-3,3,16))
    else:
        def inside(u,z,h):
            return side*(460+.5465*u+.8376*h),-462+.8376*u-.5465*h,z
        line = roundoff(rect(40,205,-290,80),16,1)
        r.cut(o,mesh(o,[[inside(u,z,3+5*(u-40)/165) for u,z in line],
                        [inside(u,z,-4) for u,z in offset(line,4)]]))


def beam(o, aft):
    y, sign, bend = (480,-1,460) if aft else (360,1,480)
    def original(q):
        # Exclude only the drawn outer rib set and its bend posts.
        furthest = max(sign*q.lo[1],sign*q.hi[1])*1000
        if furthest > y+.1:
            return False
        return (min(abs(q.lo[0]),abs(q.hi[0]))*1000 < bend-.1 or
                q.hi[2] > .099 or furthest < 251)
    blank(o,original)
    for side in (-1,1):
        def place(u,z,h):
            return side*u,sign*(y+h),z
        bay(o,place,aft)
        wing(o,side,aft,sign,y)
        intervals = [(194,273),(309,400)]
        if not aft:
            intervals.append((66,158))
        def inside(u,z,h):
            return place(u,z,-12-h)
        r.cut(o,*[field(o,inside,rect(a,b,-298,95),-3) for a,b in intervals])
        # Fillet the inside stiffeners into the skin and into the base.
        for centre in (176,291):
            profile = [(centre-17,-11),(centre-10,-15),(centre-6,-23),
                       (centre+6,-23),(centre+10,-15),(centre+17,-11)]
            r.join(o,mesh(o,[[place(u,z,h) for u,h in profile] for z in (-313,146)]))
        r.cut(o,*[trough(o,place,123 if aft else 90,413 if aft else 433,z,32)
                  for z in (-318,76)])
    if aft:
        # Continue both lands over and under the socket. Bury the ends
        # in the centre posts, leaving the plug and screw seats clear.
        def bridge(x,z,h):
            return x,-480-h,z
        for lo,hi in ((-340,-296),(56,96)):
            r.join(o,section(o,bridge,rect(-105,105,lo,hi),
                             [(-2,-1),(29.5,-4.5),(32,-7)]))
        rear_boss(o)
    else:
        channel(o)
    r.holes(o)
    r.paint(o,'K.Steel',lambda p,n: (n.z>.999 and p.z>.1649) or
            (n.z<-.999 and p.z<-.3399 and sign*p.y<y*.001+.001))


def channel(o):
    # Radius 30 tangent to the two guide walls, running right out both ends.
    def plan(u,v,z):
        return u,v,z
    line = [(-32,304),(32,304),(32,337),(30,337)]
    line += [(30*cos(i*pi/16),336-30*sin(i*pi/16)) for i in range(17)]
    line += [(-30,337),(-32,337)]
    r.join(o,die(o,plan,[(-340,line),(165,line)]))
    def back(u,z,h):
        return u,285-h,z
    for a,b in ((-311,-107),(-85,138)):
        r.cut(o,field(o,back,rect(-32,32,a,b),-6,6,15))


def fore_beam(o):
    beam(o,False)


def rear_boss(o):
    def inside(x,z,h):
        return x,-468+h,z
    # A turned shoulder behind the four screw pads. The design bore
    # finishes the inside diameter along with the holes in the ears.
    def circle(radius):
        return [(radius*cos(i*pi/16),-180+radius*sin(i*pi/16)) for i in range(32)]
    boss = die(o,inside,[(-2,circle(78)),(3.5,circle(76)),(5,circle(74.5))])
    r.join(o,boss)
    for s in (-1,1):
        def handed(u,z,h):
            return inside(s*u,z,h)
        for line in ([(46,-312),(118,-312),(67,-235),(51,-235)],
                     [(50,-118),(67,-118),(171,98),(171,145),(150,145)]):
            r.join(o,section(o,handed,line,[(-2,2),(3,0),(5,-2)]))
    # Recess the outside between the rails, with a crown over the plug.
    def rear(x,z,h):
        return x,-480-h,z
    crown = [(-72,-90),(-44,-90),(0,-80),(44,-90),(72,-90),(72,34),(-72,34)]
    r.cut(o,field(o,rear,crown,-3,3,(12,0,0,0,12,15,15)))


def aft_beam(o):
    beam(o,True)


def horseshoe(o):
    # Keep the exact relief diameters at the two steps of the axle.
    part = r.parts[o.name]
    ref = next(q for q in part.piece.add if q.hi[0] > .673)
    points = []
    for spec in D.solid(ref)[1]:
        original = build(spec,part.at)
        points.extend((v.co+Vector(part.at))*1000 for v in original.vertices)
        bpy.data.meshes.remove(original)
    def opening(x):
        return round(min(hypot(v.y,v.z) for v in points if abs(v.x-x)<.1),2)
    seat, lip = opening(637), opening(674)
    # Traverse the bore, the two turned lands, the groove and the draft
    # back to the web. One continuous profile, closed at both horns.
    profile = [(637,seat),(666,seat),(666,lip),(672,lip),(674,lip+2),
               (674,172),(668,172),(668,188),(674,188),(674,198),
               (671,201),(647,204),(637,207)]
    if abs(lip-seat)<.1:
        del profile[1:3]
    return mesh(o,[[(x,rad*sin(t),-rad*cos(t)) for x,rad in profile]
                   for t in [radians(-114+i*6) for i in range(39)]])


def spoke(o, place, a, b, height):
    # Across the rib, two R11 facets into the web. In plan the sides
    # flute out to both bearing points, leaving a narrower land halfway.
    length = hypot(b[0]-a[0],b[1]-a[1])
    ux, uz = (b[0]-a[0])/length,(b[1]-a[1])/length
    def line(w):
        flare = min(9,length*.12)
        pts = [(0,-w-flare),(.14,-w-2),(.32,-w),(.68,-w),(.86,-w-2),(1,-w-flare)]
        return [(a[0]+t*length*ux-v*uz,a[1]+t*length*uz+v*ux)
                for t,v in pts+[(t,-v) for t,v in pts[::-1]]]
    return die(o,place,[(h,line(w)) for h,w in
                        [(-2,24),(3,14),(10,11),(height-2.5,9),(height,6.5)]])


def side_plate(o):
    blank(o,lambda q: q.hi[0]<.641)
    def out(y,z,h):
        return 640+h,y,z
    # Both posts and the sill are one U, with round outside corners and
    # larger radii where the inside of the forging changes direction.
    u = [(-249,-309),(-219,-339),(219,-339),(249,-309),(249,96),(213,96),(213,-298),
         (-213,-298),(-213,96),(-249,96)]
    r.join(o,section(o,out,u,[(-2,0),(27.5,-3.5),(30,-6)],
                     (10,10,10,10,9,9,14,14,9,9)))
    r.join(o,horseshoe(o))
    r.join(o,spoke(o,out,(0,-196),(0,-309),29))
    for s in (-1,1):
        def hand(y,z,h):
            return out(s*y,z,h)
        def inside(y,z,h):
            return 620-h,s*y,z
        for a,b,h in [((91,-174),(162,-308),28),((163,-108),(225,-150),27),
                      ((174,71),(224,78),26)]:
            r.join(o,spoke(o,hand,a,b,h))
        def boss(rad):
            return [(229+rad*cos(i*pi/12),-120+rad*sin(i*pi/12)) for i in range(24)]
        r.join(o,die(o,hand,[(-2,boss(21)),(25,boss(21)),(30,boss(18))]))
        def post(z,y,h):
            return hand(y,z,h)
        r.cut(o,*[trough(o,post,a,b,231,30,6,12) for a,b in ((-287,-154),(-86,68))])
        # Keep a web behind each leg of the fan on the lock-plate side.
        r.cut(o,field(o,inside,[(42,-291),(136,-291),(79,-181),(42,-181)],-6,6,10),
              field(o,inside,[(164,-291),(199,-291),(199,-162),(103,-175)],-6,6,10),
              field(o,inside,[(131,-139),(199,-139),(199,61),(178,61),(174,-72)],-6,6,8))
    r.cut(o,trough(o,out,-195,195,-319,30,6))
    def bottom(y,x,h):
        return x,y,-340-h
    r.cut(o,*[trough(o,bottom,a,b,620,0,6,16)
              for a,b in ((-147,-93),(-47,47),(93,147))])
    r.holes(o)
    def turned(p,n):
        radius = hypot(p.y,p.z)
        return ((p.z>.1649 and n.z>.999) or
                (p.x>.6739 and n.x>.999) or
                (.5449<p.x<.6401 and radius<.151 and
                 p.y*n.y+p.z*n.z<-.10))
    r.paint(o,'K.Steel',turned)


r.shape(208,fore_beam)
r.shape(209,aft_beam)
r.shape(202,side_plate)
r.finish()
