import sys
sys.path.insert(0, 'models/arms/src')
from arms import *
from math import pi, sin, cos, hypot, radians

r = Run('arms_cooler_pump')
Z = -4007.5


def point(axis, t, u, v):
    return ((t,u,v), (u,t,v), (u,v,t))[axis]


def mesh(o, verts, faces, base):
    bm = bmesh.new()
    vs = [bm.verts.new(r.local(base, tuple(x*.001 for x in p))) for p in verts]
    for face in faces:
        bm.faces.new([vs[i] for i in face])
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    data = o.data if o is base else o
    bm.to_mesh(data)
    bm.free()
    data.update()


def loft(o, axis, rows, replace=False):
    n = len(rows[0][1])
    verts = [point(axis,t,u,v) for t,row in rows for u,v in row]
    k = len(verts)-n
    faces = [list(range(n)), list(range(k,k+n))]
    for base in range(0,k,n):
        for i in range(n):
            a,b = base+i,base+(i+1)%n
            faces.append((a,b,b+n,a+n))
    tool = o if replace else r.solid('box', .64,.65,0,.01,-4,-3.99,on=o)
    mesh(tool,verts,faces,o)
    return tool


def circle(u,v,rad,n=32,phase=0):
    return [(u+rad*cos(phase+i*2*pi/n), v+rad*sin(phase+i*2*pi/n)) for i in range(n)]


def turn(o,axis,u,v,profile,n=32,phase=0,replace=False):
    return loft(o,axis,[(t,circle(u,v,d,n,phase)) for t,d in profile],replace)


def rounded(a,b,c,d,R,n=6):
    return [(u+R*cos((k+j/n)*pi/2),v+R*sin((k+j/n)*pi/2))
            for k,(u,v) in enumerate(((b-R,d-R),(a+R,d-R),(a+R,c+R),(b-R,c+R)))
            for j in range(n+1)]


def bay(o,axis,t,depth,a,b,c,d,R=9,lean=0,draft=2,n=4):
    def section(h):
        q = draft*h/depth
        return [(u+lean*(v-(c+d)/2),v)
                for u,v in rounded(a+q,b-q,c+q,d-q,R-q,n)]
    out = -1 if depth>0 else 1
    r.cut(o,loft(o,axis,[(t+h,section(h)) for h in (out,depth)]))


def block(o,x0,x1,y0,y1,z0,z1,d=4,back=None,replace=False):
    back = d if back is None else back
    def row(x,h):
        return x,rounded(y0+h,y1-h,z0+h,z1-h,max(.45,d-.8*h),1)
    return loft(o,0,[row(x0,back),row(x0+back,0),row(x1-d,0),row(x1,d)],replace)


def casting(o):
    r.body(o)
    block(o,640,700,-342,-278,-4165,-3814,4,1.6,True)
    for bounds in [
        (640,662,-324,245,-3856,-3814,4,1.6),
        (640,662,-324,245,-4165,-4123,4,1.6),
        (640,700,-330,-162,-4027,-3988),
        (640,700,-175,260,-4085,-3930),
        (640,676,-24,0,-4123,-3856),
        (640,764,78,260,-4075,-3940),
        (640,730,144,186,-4240,-4060,1.6),
        (640,730,-186,-144,-4240,-4165,1.6),
        (640,730,-186,186,-4220,-4180),
        (720,730,-183,-147,-4300,-4230,1.6),
        (720,730,147,183,-4300,-4230,1.6)]:
        if bounds[2]==-24:
            r.join(o,block(o,640,662,-24,0,-4140,-3840))
        if bounds[2]==-186 and bounds[3]==-144:
            r.join(o,block(o,640,662,-186,-144,-4190,-4140))
        r.join(o,block(o,*bounds))
    for z in (-3965,-4050):
        r.join(o,turn(o,0,165,z,[(615,9.6),(616.4,11),(645,11)],24))
    barrel = block(o,640,700,-134,-42,-4115,-3890,4,1.6)
    r.join(o,barrel)
    for y,s in ((-134,1),(-42,-1)):
        tri = [(701,y-s),(681,y-s),(701,y+19*s)]
        for a,b in ((-4116,-4085),(-3930,-3889)):
            r.cut(o,loft(o,2,[(a,tri),(b,tri)]))
    for y,sy,levels,end in [
            (-278,1,[(-3856,-1),(-4123,1)],659),
            (-278,1,[(-3988,1),(-4027,-1)],696),
            (-175,-1,[(-3988,1),(-4027,-1)],696),
            (-24,-1,[(-3930,1),(-4085,-1)],672),
            (0,1,[(-3930,1),(-4085,-1)],672),
            (144,-1,[(-4085,-1),(-4123,1)],659),
            (186,1,[(-4085,-1),(-4123,1)],659)]:
        for z,sz in levels:
            pts = [(y-sy*5,z-sz*5),(y+sy*13,z-sz*5),(y-sy*5,z+sz*13)]
            r.join(o,loft(o,0,[(644,pts),(end,pts)]))
    for z,spans in [(-3835,[(-68,6),(44,232)]),
                    (-4144,[(-268,-170),(-132,6),(44,138),(192,232)])]:
        for a,b in spans:
            bay(o,0,662,-5,a,b,z-13,z+13,10)
    for a,b in [(-3980,-3862),(-4116,-4035)]:
        for x,h in [(700,-24),(640,22)]:
            bay(o,0,x,h,-332,-288,a,b,13)
    bay(o,0,700,-20,-266,-186,Z-11,Z+11)
    for a,b in [(-4077,-4038),(-4028,-3987),(-3977,-3938)]:
        bay(o,0,700,-24,-32,68,a,b,12)
    for a,b in [(-54,0),(11,63),(74,128)]:
        bay(o,0,640,20,a,b,-4033,-3982,10,.23)
    for z,h,b,c in [(-3940,-10,144,188),(-4075,10,138,192)]:
        for a,d in [(88,b),(c,250)]:
            bay(o,2,z,h,706,737,a,d,10)
    bay(o,1,78,10,706,737,-4061,-3954,10)
    bay(o,1,186,-12,674,696,-4166,-4092)
    for a,b in [(-138,-78),(-66,-6),(6,66),(78,138)]:
        bay(o,0,640,42,a,b,-4212,-4188,9)
    r.holes(o)
    def machined(at,n):
        x,y,z = at*1000
        rad = min(hypot(y-u,z-Z) for u in (133,197))
        return (x>763.95 and n.x>.99) or (x>=729.95 and rad<36.1 and
                (n.x>.99 or abs(n.x)<.01))
    r.paint(o,'K.Steel',machined)


r.shape(431,casting)


def cover(o):
    r.body(o)
    block(o,766,790,80,250,-4072,-3943,2.2,1.7,True)
    r.join(o,block(o,764,771,94,236,-4047,-3968,1.5))
    # A continuous gasket flange under scallops tangent to the screw pads.
    for axis,a,b,side,s in [(1,92,165,-3955,1),(1,165,238,-3955,1),
                             (1,92,165,-4060,-1),(1,165,238,-4060,-1),
                             (2,-4060,-3955,92,-1),(2,-4060,-3955,238,1)]:
        def scallop(h):
            rad = 12+h
            pts = [(a,side+s*18)]
            for j in range(7):
                t = j*pi/18
                pts.append((a+rad*sin(t),side+s*rad*cos(t)))
            for j in reversed(range(7)):
                t = j*pi/18
                pts.append((b-rad*sin(t),side+s*rad*cos(t)))
            pts.append((b,side+s*18))
            return pts if axis==1 else [(v,u) for u,v in pts]
        r.cut(o,loft(o,0,[(770,scallop(0)),(788,scallop(0)),(791,scallop(-3))]))
    # Blind boss with four diagonal webs to the screw rows.
    for sign in (-1,1):
        outline = [(181,42),(184,45),(226,45),(228,43)]
        outline += [(197+19*cos(radians(a)),19*sin(radians(a))) for a in range(62,125,6)]
        outline += [(181,29)]
        pts = [(y,Z+sign*z) for y,z in outline]
        r.cut(o,loft(o,0,[(780,pts),(791,pts)]))
    # arc around the idler
    pts = [(238,Z-29),(238,Z+29),(235,Z+32)] + [
            (197+19*cos(j*pi/36),Z+19*sin(j*pi/36)) for j in range(9,-10,-1)] + [(235,Z-32)]
    r.cut(o,loft(o,0,[(780,pts),(791,pts)]))
    r.holes(o)


r.shape(439,cover)


def hollow(o,axis,rows,replace=False):
    n = len(rows[0][1])
    verts = [point(axis,t,u,v) for t,row in rows for u,v in row]
    faces = []
    for k in range(len(rows)):
        for j in range(n):
            a,b = k*n+j,k*n+(j+1)%n
            faces.append((a,b,(b+n)%len(verts),(a+n)%len(verts)))
    tool = o if replace else r.solid('box',.64,.65,0,.01,-4,-3.99,on=o)
    mesh(tool,verts,faces,o)
    return tool


def journals(o,y):
    for x,s in [(730.1,-1),(763.9,1)]:
        rows = [(x+s*t,circle(y,Z,d,24)) for t,d in
                [(0,10),(1,10),(1,8.5),(0,8.5)]]
        r.cut(o,hollow(o,0,rows))


def drive(o):
    journals(o,133)
    for j in range(16):
        a = j*pi/8
        pts = [(133+u*cos(a)-v*sin(a),Z+u*sin(a)+v*cos(a))
               for u,v in [(6.5,-.54),(6.5,.54),(8,.9),(8,-.9)]]
        r.cut(o,loft(o,0,[(794,pts),(846,pts)]))
    for x,s in [(713,1),(865,-1)]:
        r.cut(o,turn(o,0,133,Z,[(x-s,2.1),(x+2*s,.25)],24))
    for x,s in [(854,1),(865,-1)]:
        r.cut(o,hollow(o,0,[(x+s*t,circle(133,Z,d,24)) for t,d in
                            [(0,7.6),(.9,7.6),(.9,7),(0,5.95)]]))


def idler(o):
    journals(o,197)


r.as_drawn(436,'a ground pump gear')
r.as_drawn(437,'a ground pump gear')
r.shape(436,drive)
r.shape(437,idler)


def skin(o,axis,rows,loop=False):
    # Stitch rings of different resolution, keeping flat shoulders planar.
    verts = [point(axis,t,u,v) for t,row in rows for u,v in row]
    faces = []
    k = 0
    for idx,(_,row) in enumerate(rows):
        m = len(row)
        if idx==len(rows)-1 and not loop:
            faces.extend([list(range(len(rows[0][1]))),list(range(k,k+m))])
            break
        n = len(rows[(idx+1)%len(rows)][1])
        h = (k+m)%len(verts)
        i = j = 0
        while i<m or j<n:
            face = [k+i%m]
            left,right = (i+1)*n,(j+1)*m
            if left<=right:
                i += 1
                face.append(k+i%m)
            if right<=left:
                face.append(h+(j+1)%n)
            face.append(h+j%n)
            if right<=left:
                j += 1
            faces.append(face)
        k += m
    mesh(o,verts,faces,o)
    if not loop:
        return
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.dissolve_limit(bm,angle_limit=.0001,verts=list(bm.verts),edges=list(bm.edges))
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def winding(o):
    r.body(o)
    def ring(kind,pad=False):
        if isinstance(kind,(int,float)):
            return circle(133,Z,kind,24)
        pts = []
        for j in range(96):
            if kind=='head':
                d = [41.3,41.25,41,40.3,38.3,40.3,41,41.25][j%8]
                a = j*pi/48
            elif kind=='core':
                d = [42,42,39.5,39.5][j%4]
                a = (j-.5)*pi/48
                if pad and j in (2,3,94,95):
                    d = 42

            pts.append((133+d*cos(a),Z+d*sin(a)))
        return pts
    # Join bands directly at each shoulder. Split the core at the lead pad.
    rows = [(790,ring(42)),(793,ring(42)),(793,ring('head')),(799,ring('head')),
            (799,ring(36.8)),(799.2,ring('core')),(818,ring('core')),
            (819.5,ring('core',True)),(837.8,ring('core',True)),(838,ring(36.8)),
            (838,ring('head')),(845,ring('head')),(846,ring(42)),
            (851.8,ring(42)),(854,ring(39.8)),(854,ring(18)),(852,ring(16)),(846,ring(16)),
            (846,ring(23)),(790,ring(23))]
    skin(o,0,rows,True)
    r.holes(o)
    r.paint(o,'K.Frame',lambda p,n: .799<=p.x<=.838 or p.x>=.84599 or p.x<=.793)


r.shape(442,winding)


def junction(o):
    r.body(o)
    block(o,707,760,260,350,-4026,-3974,2.25,2,True)
    # Recess the back around the pair of longitudinal screw columns.
    profile = [(705,-4022),(714,-4022)]
    for z in (-4014,-3986):
        profile.extend((714-6.8*cos(i*pi/8),z+7*sin(i*pi/8)) for i in range(-4,5))
    profile.extend([(714,-3978),(705,-3978)])
    r.cut(o,loft(o,1,[(264,profile),(334,profile)]))
    groove = [(337.25,rounded(704,763,-4029,-3971,4,1)),
              (338.75,rounded(704,763,-4029,-3971,4,1)),
              (338.75,rounded(708.5,758.5,-4024.5,-3975.5,2,1)),
              (337.25,rounded(708.5,758.5,-4024.5,-3975.5,2,1))]
    r.cut(o,hollow(o,1,groove))
    for z,s in [(-3974,-1),(-4026,1)]:
        for j in range(3):
            a = 269+j*22
            bay(o,2,z,2.6*s,713,754,a,a+12,3,draft=.65,n=1)
    for axis,t,u,d in [(0,760,320,9),(1,350,743,11)]:
        r.cut(o,hollow(o,axis,[(t+h,circle(u,-4000,rad,20)) for h,rad in
                                 [(1,d),(-3,d),(-3,d-1.4),(1,d-1.4)]]))
    r.holes(o)
    def copper(p,n):
        x,y,z = p*1000
        return ((x>=756.95 and hypot(y-320,z+4000)<9.1 and n.x<.99) or
                (y>=346.95 and hypot(x-743,z+4000)<11.1 and n.y<.99) or
                (abs(x-757)<.02 and n.x>.99) or (abs(y-347)<.02 and n.y>.99))
    r.paint(o,'K.Copper',copper)


r.shape(457,junction)


def stop(o):
    r.body(o)
    profile = [(-3910,14.5)]
    profile += [(-3908.5+17.5*i/10,14.4 if i%2 else 16) for i in range(11)]
    profile.append((-3890,16))
    rows = [(z,circle(660,-100,rad,24,pi/2)) for z,rad in profile]
    rows += [(z,circle(660,-100,rad,6,pi/2))
             for z,rad in [(-3890,20),(-3882.4,20),(-3881,17.575)]]
    skin(o,2,rows)
    r.holes(o)
    r.paint(o,'K.Steel',lambda p,n: p.z < -3.8901)


r.shape(433,stop)


def shuttle(o):
    r.body(o)
    rows = []
    for z,s in [(-4077,1),(-3938,-1)]:
        profile = [(0,13)]
        for t in (18,26,34):
            profile.extend([(t-.5,13),(t,12.5),(t+.5,13)])
        profile.extend([(40,13),(43,5)])
        half = [(z+s*t,circle(660,-100,d,12)) for t,d in profile]

        rows.extend(half if s==1 else half[::-1])
    skin(o,2,rows)
    r.holes(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.dissolve_limit(bm,angle_limit=.0008,verts=list(bm.verts),edges=list(bm.edges))
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


r.as_drawn(432,'a ground shuttle')
r.shape(432,shuttle)
r.finish()

