import sys
sys.path.insert(0, 'models/arms/src')
from arms import *
from math import cos, sin, pi, radians, sqrt

r = Run('arms_cooler_core')
tank_axis = (822, -310)
fan_axis = (25, -4440)


def loft(o, axis, sections, loop=False, body=False):
    verts, faces = [], []
    n = len(sections[0][1])
    for w, ring in sections:
        j = len(verts)
        for a, b in ring:
            xyz = [a, b]
            xyz.insert(axis, w)
            verts.append(r.local(o, tuple(x/1000 for x in xyz)))
        if j or loop:
            for i in range(n):
                h = (i+1) % n
                k = (j-n) % (len(sections)*n)
                faces.append((k+i, k+h, j+h, j+i))
    if not loop:
        faces.extend([list(range(n)), list(range(j,j+n))])
    m = o.data if body else bpy.data.meshes.new('die')
    m.clear_geometry()
    m.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(m)
    if axis == 1 and body is False and len(sections)>3:
        bmesh.ops.triangulate(bm, faces=list(bm.faces))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(m)
    bm.free()
    return m


def circle(center, rad, n):
    a,b = center
    return [(a+rad*cos(i*2*pi/n), b+rad*sin(i*2*pi/n)) for i in range(n)]


def turned(o, axis, center, profile, n, loop=False, body=True):
    return loft(o, axis, [(z,circle(center,d,n)) for z,d in profile], loop, body)


def corners(a,b,c,d,t):
    return [(a+t,c),(b-t,c),(b,c+t),(b,d-t),
            (b-t,d),(a+t,d),(a,d-t),(a,c+t)]


def tank(o):
    r.body(o)
    profile = [(-4620,26),(-4616.5,28),(-4616.5,60),(-4620,62),
               (-4620,70),(-4616.5,72),(-4616.5,96),(-4620,98),
               (-4620,105.5),(-4617.5,108)]
    feet = [-4144,-4007.5,-3835]
    for a,b in zip([-4590,-4449,-4289]+[z+24 for z in feet],
                   [-4471,-4311]+[z-24 for z in feet]+[-3790]):
        profile.extend([(a,108),(a+3.5,104.5),(b-3.5,104.5),(b,108)])
    profile.extend([(-3762.5,108),(-3760,105.5)])
    turned(o,2,tank_axis,profile,40)
    for z in feet:
        r.join(o,loft(o,0,[(x,corners(-340-e,-280+e,z-20-e,z+20+e,t))
                          for x,e,t in [(700,-2.5,1),(702.5,0,3.5),
                                        (709,0,3.5),(717,8,8),(733,8,8)]]))
    r.cut(o,turned(o,2,tank_axis,[(-3761.2,96.8),(-3759,99)],64,False,False))
    r.holes(o)
    r.paint(o,'K.Steel',lambda p,n: n[0] < -.999 and p[0] < .7001)


r.shape(447,tank)


def bevel(o, mm):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    edges = [e for e in bm.edges if e.calc_face_angle() > .7 and e.is_convex]
    bmesh.ops.bevel(bm, geom=edges, offset=mm/1000, segments=1,
                    affect='EDGES', clamp_overlap=False)
    bm.to_mesh(o.data)
    bm.free()


def rounded(a,b,c,d,t=6,steps=3):
    return [(u+t*cos(q),v+t*sin(q))
            for i,(u,v) in enumerate([(b-t,d-t),(a+t,d-t),(a+t,c+t),(b-t,c+t)])
            for j in range(steps+1) for q in [(i+j/steps)*pi/2]]


def bay(o,x,depth,a,b,c,d,left=0,right=0):
    def line(e):
        pts = rounded(a+e,b-e,c+e,d-e,6-e)
        return [(y,z+(left if z<(c+d)/2 else right)*(y-(a+b)/2)) for y,z in pts]
    r.cut(o,loft(o,0,[(x-depth*.1,line(-.2)),(x+depth,line(2))]))


def split_faces(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bm.to_mesh(o.data)
    bm.free()


def header(o,sign):
    r.body(o)
    bevel(o,2)
    y = sign*165
    for i in range(4):
        bay(o,720,-20,y-13,y+13,-4602+76*i,-4534+76*i,
            .49 if i else 0,.49 if i<3 else 0)
    for c,d in [(-4604,-4564),(-4556,-4484),(-4476,-4404),
                (-4396,-4324),(-4316,-4262)]:
        bay(o,640,4.5,y-12,y+12,c,d)
    # Leave the sockets proud of the floor, with a common break along
    # the rib and the exposed arcs. Keep the tie screw lands flat.
    def outline(e):
        from math import acos
        x = 664-e
        rad = 14-e
        angle = acos((x-660)/rad)
        clip = 14+(2-sqrt(2))*e
        top, bottom, edge = -4262+e, -4604-e, 692+e
        line = [(edge,top-clip),(edge-clip,top),(x,top)]
        for z in range(-4280,-4561,-40):
            for j in range(11):
                q = angle*(1-j/5)
                line.append((660+rad*cos(q),z+rad*sin(q)))
        return line+[(x,bottom),(edge-clip,bottom),(edge,bottom+clip)]
    r.cut(o,loft(o,1,[(sign*185.5,outline(1.8)),(sign*183.7,outline(0)),
                      (sign*180,outline(0))]))
    r.holes(o)
    split_faces(o)


r.shape('443-A',lambda o: header(o,-1))
r.shape('443-B',lambda o: header(o,1))


def rotate(center,deg,pts):
    a,b = center
    q = radians(deg)
    return [(a+u*cos(q)-v*sin(q),b+u*sin(q)+v*cos(q)) for u,v in pts]


def scallop(o,angles,radius,depth,width,x,X,axis=0,center=fan_axis):
    for angle in angles:
        pts = rotate(center,angle,circle((radius-depth+width,0),width,32))
        r.cut(o,loft(o,axis,[(x,pts),(X,pts)]))


def bridge(o):
    r.body(o)
    section = [(-85,-4180),(100,-4180),(100,-4220),(52,-4220),
               (42,-4230),(42,-4384),(52,-4394),(52,-4410),
               (-2,-4410),(-2,-4394),(8,-4384),(8,-4230),
               (-2,-4220),(-85,-4220)]
    loft(o,0,[(730,section),(753,section)],body=True)
    bevel(o,2)
    r.join(o,turned(o,0,fan_axis,[(730,48),(732,50),(752,50),(754,48)],48,False,False))
    scallop(o,[22.5,-22.5,-67.5,-112.5,-157.5,157.5],50,4,16,729,755)
    for a,b in [(-51,11),(39,66)]:
        bay(o,753,-10,a,b,-4213,-4187)
    for x,dep in [(753,-12),(730,4.5)]:
        for i in range(3):
            bay(o,x,dep,14,36,-4384+54*i,-4336+54*i)
    for x,d in [(730,1),(754,-1)]:
        r.cut(o,turned(o,0,fan_axis,[(x-d,15.5),(x+d*2,12.5)],32,False,False))
    r.holes(o)


def wheel(o):
    r.body(o)
    turned(o,0,fan_axis,[(835,7),(835,15),(836.5,16.5),(840,16.5),(840,25.5),(836.5,25.5),(835,27),
                          (835,49),(837,51),(852.6,51),(854,49.6),(854,7)],24,True)

    for a in range(30,360,60):
        r.cut(o,loft(o,0,[(x,rotate(fan_axis,a,circle((54,0),rad,16)))
                          for x,rad in [(834,13),(837,10),(855,10)]]))
        def wedge(e):
            return rotate(fan_axis,a,[(36+e,-1),(35+e,0),(36+e,1),
                                      (58,13.7-e),(58,-13.7+e)])
        r.cut(o,loft(o,0,[(855,wedge(-.3)),(848,wedge(1.8))]))
    r.holes(o)


def blade(o):
    r.body(o)
    # The back flares into the underside just beyond the hub seat.
    pad = [(854,52),(861,52),(861,82),(846,97),(842,97),
           (842,80.1),(851.9,80.1),(854,78)]
    loft(o,2,[(z,pad) for z in (-4455,-4425)],body=True)
    # Bury the back of the flare inside the pitched section.
    back = [(835,-4457),(841,-4457),(854,-4432),(854,-4422),(835,-4422)]
    r.cut(o,loft(o,1,[(y,back) for y in (77,100)]))
    side = [(88,-4456),(100,-4444),(100,-4460),(88,-4460)]
    r.cut(o,loft(o,0,[(x,side) for x in (838,865)]))
    # Break only the exposed pad perimeter. The buried edges will
    # disappear into the wing and the rear must run flush to the seat.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    edges = [e for e in bm.edges if e.is_convex and e.calc_face_angle() > .7
             and (((e.verts[0].co+e.verts[1].co)*.5).y < r.local(o,(0,.077,0))[1]
                  or ((e.verts[0].co+e.verts[1].co)*.5).x > r.local(o,(.855,0,0))[0])]
    bmesh.ops.bevel(bm, geom=edges, offset=.00135, segments=1, affect='EDGES')
    bm.to_mesh(o.data)
    bm.free()
    # Chord coordinate from nose to trailing edge. Offset the thin tail aft.
    sections = []
    for y in [80,81.3,85,90,185,189,193,196,197]:
        cut = 12-sqrt(144-max(0,y-185)**2) if y < 197 else 8.7
        if y <= 90:
            cut = 10-sqrt(100-(90-y)**2) if y > 80 else 8.7
        pts = []
        for side in [1,-1]:
            stations = [(0,1,2),(1,3.5,2),(3,5.2,2),(6,6,2.2),
                        (10,6.7,1.6),(15,7,1),(21,6.6,0),(29,5.4,-2),
                        (36,4,-4),(42,2.6,-3),(44.6,1.8,-3),(46,1.5,-3)]
            for t,h,m in stations[::side]:
                u = 23-t-(1-t/23)*cut
                v = m+side*(h-(h-1.5)*.23*max(15,y-80)/117)
                if y == 80:
                    v -= side*min(1.3,h*.65)
                q = radians(21)
                pts.append((851.5+u*sin(q)+v*cos(q),-4440+u*cos(q)-v*sin(q)))
        sections.append((y,pts))
    r.join(o,loft(o,1,sections))
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    bmesh.ops.dissolve_limit(bm,angle_limit=radians(1),verts=list(bm.verts),
                             edges=list(bm.edges))
    bm.to_mesh(o.data)
    bm.free()
    split_faces(o)
    r.holes(o)


r.shape(451,bridge)
r.shape(454,wheel)
r.shape(455,blade)



def head(o):
    r.body(o)
    profile = [(-3768.6,9),(-3770,10.4),(-3770,95.5)]
    profile += [(-3768.5+8*i/6,95 if i%2 else 97) for i in range(7)]
    profile += [(-3760,97),(-3760,102),(-3758,104),
                (-3750,104),(-3748,102),(-3748,9)]
    turned(o,2,tank_axis,profile,40,True)
    for a in range(0,360,45):
        def sector(e):
            pts = []
            for rad,s in [(92-e,1),(30+e,-1)]:
                half = pi/8-(4.5+e)/rad
                for j in range(7):
                    q = s*half*(j/3-1)
                    pts.append((rad*cos(q),rad*sin(q)))
            return rotate(tank_axis,a,pts)
        r.cut(o,loft(o,2,[(-3747,sector(-.4)),(-3753,sector(2))]))
        slot = rotate(tank_axis,a+22.5,[(100,-5),(108,-5),(108,5),(100,5)])
        r.cut(o,loft(o,2,[(-3747,slot),(-3761,slot)]))
    r.holes(o)


def bladder(o):
    r.body(o)
    def fold(h):
        return [rotate(tank_axis,45*i+q,[(79+h*k,0)])[0]
                for i in range(8)
                for q,k in [(-5,0),(-2.5,.7),(0,1),(2.5,.7),(5,0),(15,0)]]
    profile = [(-4593,15),(-4592.6,42),(-4591.5,79)]
    sections = [(z,fold(h)) for z,h in [(-4560,0),(-4530,5),(-3830,5),(-3800,0)]]
    neck = [(-3781,79),(-3778,79.8),(-3775.8,82),(-3775,85),
            (-3775,97),(-3770,97),(-3770,76),(-4588.5,76),(-4589.6,42),(-4590,15)]
    def rings(p):
        return [(z,[(822+(x-822)*d/79,-310+(y+310)*d/79) for x,y in fold(0)]) for z,d in p]
    loft(o,2,rings(profile)+sections+rings(neck),body=True)
    r.holes(o)
    split_faces(o)


def tube(o):
    r.body(o)
    for y,s in [(145,1),(-145,-1)]:
        for z,t in [(-4296,-1),(-4264,1)]:
            pts = [(y+s,z+t),(y-7*s,z+t),(y+s,z-7*t)]
            r.cut(o,loft(o,0,[(649,pts),(711,pts)]))
    r.holes(o)


r.shape(449,head)
r.plain(448,'The 1.5 mm crown keeps the closed end three millimetres thick','-Z')
r.shape(448,bladder)
r.as_drawn(444,'an extruded finned tube')
r.shape(444,tube)


def spindle(o):
    r.body(o)
    verts,faces = [],[]
    def band(x,n,d,spline=False):
        j = len(verts)
        for i in range(n):
            q = 2*pi*i/n
            radius = d-(.5 if spline and i%2 else 0)
            verts.append(r.local(o,(x/1000,(25+radius*cos(q))/1000,(-4440+radius*sin(q))/1000)))
        if not j:
            faces.append(list(reversed(range(n))))
        else:
            m = band.prev
            a = b = 0
            while a<m or b<n:
                f = [j-m+a%m]
                l,h = (a+1)*n,(b+1)*m
                if l<=h:
                    a += 1
                    f.append(j-m+a%m)
                if l>=h:
                    f.append(j+(b+1)%n)
                f.append(j+b%n)
                b += int(l>=h)
                faces.append(f)
        band.prev = n
    band(730,8,5.7)
    band(731.3,16,7)
    for a,b in [(756,808),(836,852)]:
        band(a-.5,16,7)
        band(a,32,7,True)
        band(b,32,7,True)
        if b == 808:
            band(b+.5,16,7)
    band(853.5,10,5.62)
    band(854.5,10,5.62)
    for i in range(9):
        band(855+11.5*i/8,24,4.5 if i%2 else 6)
    band(868,24,4.5)
    faces.append(list(range(len(verts)-24,len(verts))))
    o.data.clear_geometry()
    o.data.from_pydata(verts,[],faces)
    split_faces(o)
    r.holes(o)


def nut(o):
    r.body(o)
    turned(o,0,fan_axis,[(854,6),(854,10.5),(855.5,12),(864.5,12),
                          (866,10.5),(866,6)],16,True)
    for a in range(45,360,90):
        line = rotate(fan_axis,a,[(10,-2),(14,-2),(14,2),(10,2)])
        r.cut(o,loft(o,0,[(853,line),(867,line)]))
    r.holes(o)


r.as_drawn(453,'a ground spindle')
r.shape(453,spindle)
r.shape(456,nut)

r.finish()


