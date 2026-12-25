"""Pilot's seat, harness and inertia reel. Shop dimensions in mm."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from math import sin, cos, pi, atan2, acos, tan, radians

r = Run('chest_seat')
r.relieve(734, 735, 736, 737, 730, 717, 722, 744)
r.together(748, 'the latch plate goes in before the cover', 745)
C, S = cos(pi/12), sin(pi/12)
REEL = (-184.139374, 13118.250604)

def begin(number, y=0, z=0, tilted=False):
    global o, origin, y0, z0, c, s
    o = r['CH-'+str(number)]
    origin = Vector(r.parts['CH-'+str(number)].at)
    y0, z0 = y, z
    c, s = (C, S) if tilted else (1, 0)

def local(pt):
    x,y,z = pt
    return r.local(o, (x/1000, (y0+c*y-s*z)/1000, (z0+s*y+c*z)/1000))

def space(at):
    x,y,z = [v*1000 for v in at]
    return Vector((x,c*(y-y0)+s*(z-z0),c*(z-z0)-s*(y-y0)))

def edit(m, fn):
    bm = bmesh.new()
    bm.from_mesh(m)
    fn(bm)
    bm.to_mesh(m)
    bm.free()
    m.update()

def bevel(amount, test=lambda p,d:True, steps=1):
    def do(bm):
        def choose(e):
            a,b = [space(v.co+origin) for v in e.verts]
            return e.calc_face_angle(0)>.55 and test((a+b)/2,b-a)
        edges = [e for e in bm.edges if choose(e)]
        if edges:
            bmesh.ops.bevel(bm,geom=edges,offset=amount/1000,segments=steps,affect='EDGES')
    edit(o.data, do)

def steel(test):
    r.paint(o,'K.Steel',lambda p,n:test(space(p),Vector(n)))

def mesh(verts,faces):
    m = bpy.data.meshes.new('form')
    m.from_pydata([local(v) for v in verts],[],faces)
    edit(m,lambda bm:bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)))
    return m

def pos(axis,w,a,b):
    return ((w,a,b),(a,w,b),(a,b,w))['xyz'.index(axis)]

def loft(axis,sections,closed=False):
    verts, faces = [], []
    n = len(sections[0][1])
    for w,line in sections:
        j=len(verts)
        assert len(line)==n
        verts.extend(pos(axis,w,*p) for p in line)
        if j or closed:
            for i in range(n):
                h=(i+1)%n
                k=(j-n)%(len(sections)*n)
                faces.append((k+i,k+h,j+h,j+i))
    if not closed:
        faces.extend([list(range(n)),list(range(j,j+n))])
    return mesh(verts,faces)

def rect(a,b,d,e):
    return [(a,d),(b,d),(b,e),(a,e)]

def arc(x,y,rad,angle,end,count):
    return [(x+rad*cos(t),y+rad*sin(t)) for i in range(count+1)
            for t in [radians(angle+(end-angle)*i/count)]]

def circle(x,y,rad,n=24):
    return arc(x,y,rad,0,360,n)[:-1]

def turned(axis,x,y,profile,n=24,closed=False):
    return loft(axis,[(w,circle(x,y,rad,n)) for w,rad in profile],closed)

def rounded(line, radius, steps=6):
    result = []
    for i,p in enumerate(line):
        v=Vector(p)
        a=(Vector(line[i-1])-v).normalized()
        b=(Vector(line[(i+1)%len(line)])-v).normalized()
        half=acos(max(-1,min(1,a.dot(b))))/2
        rad=radius[i] if isinstance(radius,tuple) else radius
        if not rad:
            result.append(p)
            continue
        centre=v+(a+b).normalized()*rad/sin(half)
        start=v+a*rad/tan(half)-centre
        angle=atan2(start.y,start.x)
        turn=(pi-2*half)*(1 if b.cross(a)>0 else -1)
        for j in range(steps+1):
            t=angle+turn*j/steps
            result.append((centre.x+rad*cos(t),centre.y+rad*sin(t)))
    return result

def plate(axis,a,b,outline):
    return loft(axis,[(a,outline),(b,outline)])

def box(x,X,y,Y,z,Z):
    return plate('z',z,Z,rect(x,X,y,Y))

def cover(number, axis, width, length, depth):
    # Roll the skin over the backing and trap a six mm welt in the join.
    r.plain(number,'Flat return of the sewn cover bears against the supporting web or plate',
            '-Z' if axis=='z' else '-Y')
    verts,faces,ids=[],[],{}
    def point(x,y,w):
        key = (round(x,4),round(y,4),round(w,4))
        if key not in ids:
            ids[key]=len(verts)
            verts.append(pos(axis,w,x,y))
        return ids[key]
    def stitch(a,b):
        for i in range(len(a)):
            faces.append((a[i-1],a[i],b[i],b[i-1]))
    head = number==736
    # Rounded corners continue through the underside hem and the welt.
    last=None
    for d,h in [(16,0),(14,.5),(12,0),(6,0),(3,1),(1,4),(1,7),
                (-1,8),(-2,10),(-1.5,12),(1,13.3),(1,depth-16),
                (3,depth-11),(7,depth-7),(11,depth-5)]:
        if number==734 and h>=4: d+=2.2
        ring=[point(x,y,h) for x,y in rounded(rect(-width+d,width-d,d,length-d),max(3,(11 if head and h<6 else 17)-d),4 if head else 3)]
        if last: stitch(last,ring)
        else: faces.append(ring)
        last=ring
    # The corners of each sewn field soften away from the stitch line.
    low=depth-9
    us=[-width+16,width-16] if head else [-179,-138,-69,0,69,138,179]
    vs=[16,length-16] if head else [16,length-56,length-16]
    def seam(x,y): return point(x,y,low)
    sides=[[seam(x,vs[0]) for x in us], [seam(us[-1],y) for y in vs],
           [seam(x,vs[-1]) for x in us[::-1]], [seam(us[0],y) for y in vs[::-1]]]
    for i,line in enumerate(sides):
        m=5 if head else 4
        j=i*m
        faces.append([last[j+m-1],last[(j+m)%len(last)]]+line[::-1])
        for k in range(m-1):
            faces.append([last[j+k],last[j+k+1],line[0]])
    def pillow(a,A,b,B,edge,high,base):
        xmid,ymid=(a+A)/2,(b+B)/2
        path=[(1.9,.3),(5,2.1),(10,3.9),(16,5.1)]
        if head:
            # The rounded border flows into an oval crown.
            path.extend([(23,5.85),(32,6.65),(43,7.4),(55,8.1),(65,8.5),(71,8.6)])
        elif high>21: path.extend([(19 if high<30 else 24,5.8),(high,6.2)])
        else: path.append((high,5.7))
        for i,(d,rise) in enumerate(path):
            u,v=a+d,b+d
            U,V=A-d,B-d
            t=min(2+d*.28,(U-u)*.24,(V-v)*.24)
            roll=base*min(d/18,1)
            h=low+rise+roll
            corners=[(u+t,v),(U-t,v),(U,v+t),(U,V-t),(U-t,V),(u+t,V),(u,V-t),(u,v+t)]
            if head:
                corners=rounded(rect(u,U,v,V),min(3+d*.61,(V-v)*.48),4)
                h=low+rise+base*(1-(1-d/76)**2)
                two=[point(x,y,h) for x,y in corners]
                if not i:
                    for j,line in enumerate(edge):
                        start=j*5
                        faces.append(line+[two[(start+5)%20],two[start+4]])
                        for k in range(4):
                            faces.append([line[0],two[start+k+1],two[start+k]])
                else: stitch(one,two)
                one=two
                continue
            two=[point(x,y,h) for x,y in corners]
            if not i:
                for j,line in enumerate(edge):
                    faces.append(line+[two[2*j+1],two[2*j]])
                    faces.append([line[0],two[2*j],two[2*j-1]])
            else: stitch(one,two)
            one=two
        # Crown, including the long direction, without a level plateau.
        mid=point(xmid,ymid,h+(.14 if head else 1.1))
        for i in range(len(one)): faces.append((one[i-1],one[i],mid))
    if head:
        pillow(us[0],us[-1],vs[0],vs[-1],sides,48,5)
    else:
        b,B,T=vs
        for i,(a,A) in enumerate(zip(us,us[1:])):
            loop=[seam(x,y) for x,y in rect(a,A,b,B)]
            outer=i in (0,5)
            pillow(a,A,b,B,[[loop[j],loop[(j+1)%4]] for j in range(4)],
                   19 if outer else 31,2 if outer and number==734 else 6 if outer else ((-5.4 if number==734 else -2.3) if i in (2,3) else .4))
        pillow(us[0],us[-1],B,T,[[seam(x,B) for x in us],
               [seam(us[-1],B),seam(us[-1],T)],sides[2],[seam(us[0],T),seam(us[0],B)]],18,2 if number==734 else 4)
    r.swap(o,mesh(verts,faces))

def back():
    begin(735,-71.714196,12967.201508,True)
    cover(735,'y',195,630,45.5)
    for x in (-150,150):
        bend=[(0,617),(4,617)]+arc(-3,720,7,0,90,6)+[(-26,727),(-26,723.5)]+arc(-3,720,3,90,0,6)
        r.join(o,plate('x',x-10,x+10,bend),
               plate('z',723.5,727,rounded(rect(x-10,x+10,-32.5,-21),(6,6,0,0))))
    steel(lambda p,n:p.z>630 or (p.z>616 and abs(abs(p.x)-150)<10.01 and p.y<4.1))

def seat():
    begin(734,12,12906)
    cover(734,'z',195,380,44)
    # Folded apron over the front rail and binding around the crotch strap.
    apron=[(374.5,6),(374.5,-20),(382,-20),(385,-17),(386,-11),(386,0),
           (380,1),(376,10),(375,10)]
    r.join(o,plate('x',-170,170,apron))
    r.join(o,loft('z',[(z,rounded(rect(-w,w,186-h,186+h),rad,3))
                   for z,w,h,rad in [(25,32,18,9),(39,32,18,9),(42,29,15,7),(42,26,12,5),(40,24,10,3)]]))
    r.holes(o)

def bolster():
    begin(737,188,12908)
    # A flat saddle and an elliptical cap. Each end of the roll turns down.
    rows=[]
    for d,k in [(-150,.47),(-148,.65),(-143,.78),(-133,.86),(-70,.97),
                (0,1),(70,.97),(133,.86),(143,.78),(148,.65),(150,.47)]:
        line=[(-14,0),(14,0),(18,2),(19,5),(19,9),(21,10),(22,12),(21,14),(19,15)]
        line += [(21*cos(a),17+57*sin(a)) for a in [pi*i/16 for i in range(17)]]
        line += [(-x,z) for x,z in line[2:9][::-1]]
        rows.append((d,[(266.5+x*k, 26*(1-k)+z*k) for x,z in line]))
    r.swap(o,loft('y',rows))
    for d in (-64,64):
        # Form the strip around the tube, with a broad return under the pad.
        outline=[(225.5,-33.5),(231,-33.5),(238,-30),(243,-24),(245,-12),
                 (256,-6),(264,-3),(264,7),(252,7),(249,-1),(242,-2.5),(225.5,-2.5)]
        r.join(o,plate('y',d-8,d+8,outline))
    r.holes(o)
    steel(lambda p,n:p.z<.6 and (p.x<249 or abs(abs(p.y)-64)<8.1))

def head():
    begin(736,-303,13752)
    cover(736,'y',120,179,35)
    r.join(o,box(-110,110,-29,4,173,179),box(-110,110,-29,-24,153,179))

back()
seat()
bolster()
head()


def buckle():
    begin(744,190,13058)
    r.body(o)
    # Forged corners run out at the thin rim that registers the cover.
    for sign in (-1,1):
        for end in (-1,1):
            r.cut(o,loft('y',[(y,[(sign*x,end*z) for x,z in
                           [(44-d,44),(44,44-d),(48,44-d),(48,48),(44-d,48)]])
                        for y,d in [(-1,3.5),(23,3.5)]]))

    # Shallow swage on the back under the spring. Four ribs run into the seat.
    r.join(o,turned('y',0,2,[(-1.8,14),(1,17)]))
    for a in (45,135,225,315):
        co,si=cos(radians(a)),sin(radians(a))
        r.join(o,loft('y',[(y,[(u*co-v*si,2+u*si+v*co) for u,v in rect(13,lim,-w,w)])
                        for y,lim,w in [(2,39,2.7),(4.7,33,1.6)]]))
    r.join(o,turned('y',0,2,[(2,15.5),(4.7,14.5),(4.7,12),(2,12)],closed=True))
    # Flared entries, open full width to the stamped slots.
    for sign in (-1,1):
        for ax,mid in [('z',sign*18.5),('x',-14)]:
            def mouth(w):
                if ax=='z': return [(mid-w,11),(mid+w,11),(mid+w,20.9),(mid-w,20.9)]
                return [(11,mid-w),(11,mid+w),(20.9,mid+w),(20.9,mid-w)]
            direction=1 if ax=='z' else sign
            lip=loft(ax,[(direction*t,mouth(w)) for t,w in [(43.5,15.5),(45.8,14.8)]])
            r.join(o,lip)
            if ax=='z':
                r.cut(o,box(mid-12.5,mid+12.5,15,22,44,48))
            else:
                r.cut(o,box(*sorted((44*sign,48*sign)),15,22,mid-12.5,mid+12.5))
        r.join(o,plate('x',sign*16 if sign>0 else -19,19 if sign>0 else -16,
                     [(4,-43),(7,-46),(18,-46),(20,-43)]))
    r.holes(o)

    edit(o.data,lambda bm:bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>=4]))

def lid():
    begin(748,211,13058)
    r.body(o)
    r.join(o,turned('y',0,2,[(2,23),(6,25),(6,29),(2,31)],closed=True))
    r.cut(o,turned('y',0,2,[(4,32),(1.8,36.5),(4,41)],closed=True))
    r.holes(o)
    bevel(.62,lambda p,d:abs(p.x)>32 and -40<p.z<-32 and p.y>2.99 and d.length<3)

def button():
    begin(747,204,13060)
    # Machine the flange and the hidden cylindrical guide in one turning.
    verts, faces = [], []
    def course(y, outline):
        j=len(verts)
        verts.extend((x,y,z) for x,z in outline)
        if j==0:
            faces.append(list(range(24)))
        elif len(outline)==72 and j==144:
            for i in range(24):
                h=(i+1)%24
                faces.append((j-24+i,j-24+h,j+3*h,j+3*i+2,j+3*i))
                faces.append((j+3*i,j+3*i+1,j+3*i+2))
        elif j==288:
            for i in range(24):
                h=(i+1)%24
                faces.append((j+i,j+h,j-72+3*h,j-72+3*i+2,j-72+3*i+1,j-72+3*i))
        else:
            n=len(outline)
            for i in range(n):
                h=(i+1)%n
                faces.append((j-n+i,j-n+h,j+h,j+i))
    for y,rad in [(0,6),(4.6,6),(5.5,5.15),(5.5,15),(7,15)]:
        course(y,circle(0,0,rad))
    # Constant pitch on both edges. The dish has a narrow flat striking rim.
    teeth=[]
    for i in range(24):
        for angle,radius in [(0,13),(5,12),(10,13*cos(pi/24)/cos(pi/72))]:
            a=radians(i*15+angle)
            teeth.append((radius*cos(a),radius*sin(a)))
    course(7,circle(0,0,13))
    course(12,teeth)
    course(17,teeth)
    course(17,circle(0,0,10.8))
    course(15.3,circle(0,0,4.5))
    faces.append(list(range(312,336)))
    r.swap(o,mesh(verts,faces))
    edit(o.data,lambda bm:bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)==6]))

def tongue():
    begin(742,206,13044)
    edge=rounded([(56,-11),(66,-11),(72.5,-6.3),(79,-11),(84.7,-11),(84.7,-17),(106,-17),(106,17),
                  (84.7,17),(84.7,11),(79,11),(72.5,6.3),(66,11),(56,11)],(9,0,0,0,0,2.5,6,6,2.5,0,0,0,0,9),4)
    r.swap(o,plate('y',0,3,edge))
    bevel(.45,lambda p,d:abs(d.y)<.1)
    # Matching die impressions leave a square shoulder all round the catch.
    for sign in (-1,1):
        r.cut(o,plate('y',1.65,4,[(x,sign*z) for x,z in
                [(60.5,5.3),(69.5,5.3),(69.5,6.2),(67,8.5),(63,8.5),(60.5,6.2)]]))
    r.holes(o)
    bevel(.42,lambda p,d:89.4<p.x<96.6 and abs(p.z)<10.8 and abs(d.y)<.1,1)

buckle()
lid()
button()
tongue()



def lug():
    begin(717,-68.111135,12890)
    # Two lipped sockets. Sweep across the heel only, leaving one continuous
    # gusset on the inside of the bend. Thicken the cheeks at each pin.
    verts,faces=[],[]
    def station(up,length,rad,extra=0):
        ring=[]
        for i in range(24):
            a=pi*i/12
            x=(rad+extra)*cos(a)
            v=rad*sin(a)
            t=length
            if up: y,z=C*v-S*t,S*v+C*t
            else: y,z=t,v
            ring.append(len(verts))
            verts.append((225+x,y,z))
        return ring
    def band(first,next_):
        for i in range(24):
            h=(i+1)%24
            f=list(dict.fromkeys([first[i],first[h],next_[h],next_[i]]))
            if len(f)>2: faces.append(f)
    middle=[]
    for j in range(5):
        row=[]
        angle=radians(75*j/4)
        for i in range(24):
            a=pi*i/12
            if i<=12 and j:
                row.append(middle[0][i])
                continue
            row.append(len(verts))
            v=17*sin(a)
            if i<=12:
                y,z=v*tan(radians(37.5)),v
            else:
                y,z=v*sin(angle),v*cos(angle)
            verts.append((225+18*cos(a),y,z))
        if j: band(middle[-1],row)
        middle.append(row)
    for up,end,pin in [(False,70,48.111),(True,70.504,45.504)]:
        last=middle[-1 if up else 0]
        for t,rad,extra in [(pin-10,16,0),(pin,16.5,2.1),(end-9,16,0),(end-6,18.4,0),
                            (end,18.4,0)]:
            ring=station(up,t,rad,extra)
            band(last,ring)
            last=ring
        faces.append(last)
    r.swap(o,mesh(verts,faces))
    r.join(o,plate('x',220.5,229.5,[(4,10),(39,11),(39,15.9),(30,18),
                       (22,22),(17,28),(12,40),(1,39)]))
    r.holes(o)
    steel(lambda p,n:abs(p.x-225)<12.6)

def guide_block():
    begin(730,-315,13648.738)
    # Flanged post guide, flat across the rail saddle.
    def rim(d):
        return rounded(rect(92+d,128-d,-18+d,43.587-d),(15-d,15-d,0,0))
    r.swap(o,loft('z',[(z,rim(d)) for z,d in
           [(-34,1.5),(-32.5,0),(-26,0),(-23,2),(23,2),(26,0),(32.5,0),(34,1.5)]]))
    r.join(o,turned('x',0,0,[(118,16),(123,15),(125,12.8),(128,10.3),
                             (139,10.15),(163,10.15),(164,9.5)]))
    for sign in (-1,1):
        r.join(o,plate('y',-3,3,[(x,sign*z) for x,z in
               [(120,6),(145,7),(139,10.4),(130,16),(126,26),(120,26)]]))
    # Core the cheek around the cross drilling, retaining a milled pad.
    r.cut(o,loft('x',[(x,rounded(rect(5+d,36-d,-18+d,18-d),5,3))
                      for x,d in [(93,0),(95,2),(100,3)]]))
    r.join(o,loft('x',[(x,rect(7,33,-w,w)) for x,w in [(94,5),(95,6),(101,7)]]))
    r.holes(o)
    steel(lambda p,n:((p.x-110)**2+p.y**2<8.2**2 or
                       (p.x>110 and p.y**2+p.z**2<8**2) or
                       (p.y>30 and (p.y-43.587)**2+p.z**2<12.6**2) or
                       (p.y>13 and (p.x-110)**2+p.z**2<3.2**2)))

lug()
guide_block()


def reel_frame():
    begin(722,*REEL,True)
    # The hoop is folded out of the central web, the two ears continue
    # on the mounting plane. Keep the pivot high on the right cheek.
    r.swap(o,plate('y',29.5,32.5,rounded(rect(-51,51,-40,40),6,2)))
    for sign in (-1,1):
        wing=rounded([(-30,-13),(-5,-40),(30,-40),(30,40),(-30,40) if sign>0 else (-5,40),(-30,14)],(6,7,0,0,6,0 if sign>0 else 6),3)
        r.join(o,plate('x',sign*31,sign*36,wing))
        fold=[(sign*x,y) for x,y in [(31,29.8),(26,29.8)]+arc(26,24.5,5,90,0,3)]
        r.join(o,plate('z',-39.9,-7,fold),plate('z',7,39.9,fold))
        r.join(o,plate('y',24.5,31,rounded(rect(*sorted((sign*38,sign*50)),-15,5),3,2)))
        R=27 if sign<0 else 15
        # Pressed seat, turned up from the side plate at the spindle.
        r.cut(o,turned('x',0,0,[(sign*(34.3 if sign<0 else 35.5),R),(sign*37,R+4),(sign*37,R-4)],closed=True))
    for end in (-1,1):
        r.cut(o,loft('y',[(y,rounded(rect(-w,w,*sorted((end*(27-h),end*(27+h)))),3,1))
                    for y,w,h in [(31,21,6),(33,22,7)]]))
    r.holes(o)
    steel(lambda p,n:(abs(p.x)>30 and p.y*p.y+p.z*p.z<5.3**2)
          or (abs(p.x-33.5)<2.6 and (p.y+22)**2+(p.z-33)**2<3.1**2))

def ratchet():
    begin(725,*REEL,True)
    rim=[]
    for i in range(12):
        a=-i*pi/6
        for y,z in [(-3,16.35),(-3.25,20.5),(2.7,16.4)]:
            rim.append((y*cos(a)-z*sin(a),y*sin(a)+z*cos(a)))
    r.swap(o,plate('x',36.5,41.5,rim))
    r.cut(o,turned('x',0,0,[(40.1,10.3),(40.1,15),(42,15),(42,10.3)],closed=True))
    for i in range(3):
        t=i*2*pi/3
        port=[(12.4,-1.4),(14,-1.8),(14,1.8),(12.4,1.4)]
        r.cut(o,plate('x',38.3,43,[(u*cos(t)-v*sin(t),u*sin(t)+v*cos(t)) for u,v in port]))
    r.holes(o)

def pawl():
    begin(726,*REEL,True)
    # The almost vertical locking face bears against the steep tooth flank.
    arm=[(-23.15,30.23),(-1.001,20.997),(1.6,20.8),(3,17.7),(4.8,17.7),(5.306,20.535),(6.076,22.381),(1.3,26.54),(-21,36)]
    r.swap(o,plate('x',36.5,41.5,arm))
    r.join(o,turned('x',-22,33,[(36.5,6),(41.5,6)]))
    tail=rounded([(-39.078,33.617),(-28,29),(-23.384,40.077),(-34.461,44.694)],(5.5,2.5,2.5,5.5))
    r.join(o,plate('x',36.5,41.5,tail))
    r.cut(o,plate('x',40,43,[(-33,34),(-29,32.5),(-27,38),(-31,40)]))
    bevel(.45,lambda p,d:abs(d.x)<.1 and p.y<-34)
    edit(o.data,lambda bm:bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]))
    r.holes(o)

reel_frame()
ratchet()
pawl()


def strap_guide():
    begin(741,-271.413,13648.738,True)
    # Full radius on the underside of both belt runs.
    crown=rounded(rect(-12,12,26.5,33),(5,5,1.35,1.35))
    r.swap(o,plate('x',-88,88,crown))
    for lo,hi in [(-88,-75),(-35,35),(75,88)]:
        foot=rounded(rect(lo,hi,-12,12),5)
        r.join(o,plate('z',4,32,foot))
    # Sweep the four returns up into the underside of the bar.
    for x,sign in [(-75,1),(-35,-1),(35,1),(75,-1)]:
        path=[(x-sign,27.5),(x+5*sign,27.5)]
        path.extend((x+sign*u,v) for u,v in arc(5,21.5,5,90,180,6))
        path.append((x-sign,21.5))
        r.join(o,plate('y',-7,7,path))
    for sign in (-1,1):
        r.join(o,loft('z',[(z,[(sign*x,y) for x,y in rounded(rect(a,b,-w,w),rad,3)])
                           for z,a,b,w,rad in [(32,27,86,10,6),(36.8,34,80,6,5)]]))
    r.holes(o)

def adjuster():
    begin(707,0,12769)
    # Turn one corrugated hand span between the two plain journals.
    profile=[(-181,8),(-64,8),(-60,11.9),(-40,8.8),(-20,11.9),
             (0,8.8),(20,11.9),(40,8.8),(60,11.9),(64,8),(181,8)]
    r.swap(o,turned('x',335,0,profile))
    for sign in (-1,1):
        x=sign*171
        arm=[(x+sign*u,y) for u,y in [(-10,335),(10,335),(10,28),(5,28),
                    (-7,41),(-10,48)]]
        r.join(o,plate('z',-3,3,arm))
        eye=rounded(rect(10,30,-12,12),(8,5,5,8),4)
        r.join(o,plate('x',176*sign,183.5*sign,eye))
        r.join(o,loft('z',[(z,rect(x-w,x+w,120+d,327-d)) for z,w,d in [(2,6,0),(5.4,3,5)]]))
    r.holes(o)

strap_guide()
adjuster()

r.finish(budgets={'CH-735': 1700, 'CH-734': 1600, 'CH-737': 1000, 'CH-736': 1200, 'CH-747': 700, 'CH-748': 640})
