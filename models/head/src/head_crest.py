import sys
sys.path.insert(0, 'models/head/src')
from head import *
from math import sin, cos, pi, hypot, sqrt

r = Run('head_crest')
k = hypot(1, .28)
outline = [(75,75),(140,-97),(274,-17),(1294,868),(1300,1014),(1190,1014)]
screws = [(440,274.7),(660,462.4),(880,650),(1100,837.7)]

# Millimetres from stud centre. Skins are sheared along Y while the
# turned parts use an orthonormal frame about the stud.
def blade(x,z,d):
    return x, d-.28*z, z

def axis(x,u,n):
    return x,(n-.28*u)/k,(u+.28*n)/k

def mesh(o, faces, main=False):
    target = o.data if main else r.solid('box',0,.01,0,.01,0,.01,on=o)
    bm = bmesh.new()
    verts = {}
    for face in faces:
        loop = []
        for p in face:
            key = tuple(round(c,5) for c in p)
            if key not in verts:
                x,y,z = p
                verts[key] = bm.verts.new(r.local(o,(x*.001,.878+y*.001,16.986+z*.001)))
            if verts[key] not in loop:
                loop.append(verts[key])
        if len(loop)>2:
            bm.faces.new(loop)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if o == r["412"]:
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    bm.to_mesh(target)
    bm.free()
    target.update()
    return target

def loft(o, rows, main=False, closed=False):
    faces = [] if closed else [rows[0],rows[-1]]
    for a,b in zip(rows,rows[1:]+rows[:int(closed)]):
        faces.extend([a[i-1],a[i],b[i],b[i-1]] for i in range(len(a)))
    return mesh(o,faces,main)

def circle(n):
    return [(cos(i*2*pi/n),sin(i*2*pi/n)) for i in range(n)]

def drill(o,x,z,profile):
    return loft(o,[[(x+a*rad,y,z+b*rad) for a,b in circle(32)] for y,rad in profile])

def edge(poly,i):
    x,z = poly[i]
    a,b = poly[(i+1)%len(poly)]
    l = hypot(a-x,b-z)
    return lambda X,Z: ((a-x)*(Z-z)-(b-z)*(X-x))/l

def clip(poly,h):
    result = []
    for a,b in zip(poly[-1:]+poly[:-1],poly):
        u,v = h(*a),h(*b)
        if (u<0)!=(v<0):
            result.append(tuple(x+(y-x)*u/(u-v) for x,y in zip(a,b)))
        if v>=0:
            result.append(b)
    return result

def inset(poly,d):
    if d <= 0:
        if not d:
            return poly
        inside = inset(poly,-d)
        return [(2*x-a,2*z-b) for (x,z),(a,b) in zip(poly,inside)]
    out = poly
    for i in range(len(poly)):
        out = clip(out,lambda x,z: edge(poly,i)(x,z)-d)
    j = min(range(len(out)),key=lambda i:hypot(out[i][0]-poly[0][0],out[i][1]-poly[0][1]))
    return out[j:]+out[:j]

# Intersect the roof planes with each other and their edge bevels.
def roof(o,sign,planes,start):
    domain = clip(outline,lambda x,z:x-start)
    for h in planes:
        domain = clip(domain,lambda x,z:h(x,z)+2)
    def pt(x,z,t):
        return blade(x,z,sign*(45+t))
    bottom = list(domain)
    faces = []
    for h in planes:
        field = domain
        for g in planes:
            if g is not h:
                field = clip(field,lambda x,z:g(x,z)-h(x,z))
        if not field:
            continue
        faces.append([pt(x,z,h(x,z)) for x,z in field])
        for a,b in zip(field[-1:]+field[:-1],field):
            if any(abs(f(*a))+abs(f(*b))<1e-6 for f in
                   [lambda x,z:x-start]+[edge(outline,i) for i in range(6)]):
                bottom.extend([a,b])
                faces.append([pt(*a,-2),pt(*b,-2),pt(*b,h(*b)),pt(*a,h(*a))])
    from math import atan2
    cx,cz = [sum(v)/len(domain) for v in zip(*domain)]
    faces.append([pt(x,z,-2) for x,z in sorted(bottom,key=lambda p:atan2(p[1]-cz,p[0]-cx))])
    r.join(o,mesh(o,faces))

def base(o,s):
    loft(o,[[blade(x,z,s*d) for x,z in inset(outline,w)] for d,w in ([(37,0),(40,0),(45,5)] if s>0 else [(37,2.6),(39.6,0),(40,0),(45,5)])],True)

def offset(x,z):
    return z-38.1-(x-145)*.853

def front(o):
    base(o,1)
    low = lambda x,z:17+12*offset(x,z)/102
    high = lambda x,z:17-11*offset(x,z)/69
    lower = lambda x,z:5+7*(offset(x,z)+102)/34
    upper = lambda x,z:.43*(edge(outline,5)(x,z)-5)
    planes = [lower,low,high,upper]
    for i in (3,4):
        planes.extend(lambda x,z,h=h,e=edge(outline,i):h(x,z)+e(x,z)-5 for h in planes[:4])
    planes.append(lambda x,z:edge(outline,1)(x,z)-5)
    planes.append(lambda x,z:1.15*(edge(outline,5)(x,z)-5.08))
    roof(o,1,planes,150.2)
    for x,z in screws:
        y = 38-.28*z
        r.join(o,drill(o,x,z,[(y-72,15),(y,15)]))
    groove = [(6,48),(6,60.4),(7.2,61.6),(7.2,80),(-7.2,80),(-7.2,61.6),(-6,60.4),(-6,48)]
    r.cut(o,loft(o,[[blade(x,v-offset(x,0),d) for v,d in groove] for x in (142,1320)]))
    for x,z in [(205,32),(260,80)]:
        y = 45+low(x,z)-.28*z
        rows = []
        for rad,d in [(18,None),(18,-.9),(19.2,.3),(19.2,15)]:
            rows.append([(x+a*rad,y-7 if d is None else
                          45+low(x+a*rad,z+b*rad)-.28*(z+b*rad)+d,z+b*rad)
                         for a,b in circle(32)])
        r.cut(o,loft(o,rows))
    r.holes(o)

r.shape(402,front)
r.as_drawn(402,"the longitudinal fold follows the design")


def rear(o):
    base(o,-1)
    planes = [lambda x,z:6+.047*offset(x,z),lambda x,z:6-.068*offset(x,z),
              lambda x,z:(x-400)*.24]
    for i in (2,3,4,5):
        planes.append(lambda x,z,e=edge(outline,i):1.1*(e(x,z)-5.1))
    roof(o,-1,planes,394)
    for x,z in screws:
        y = -45-.28*z
        r.cut(o,drill(o,x,z,[(y-14,11),(y,11)]))
    r.holes(o)

def turn(o,profile,count=48,main=False,closed=False):
    return loft(o,[[axis(rad*a,rad*b,n) for a,b in circle(count)]
                   for n,rad in profile],main,closed)

def nut(o):
    rows = []
    for n,rad,cut in [(45.5,147-3*2/sqrt(3),0),(48.5,147,3),
                      (111.5,147,3),(127.5,147-16*2/sqrt(3),0)]:
        points = circle(6)
        rows.append([axis(rad*b+cut*(d-b),rad*a+cut*(c-a),n)
                     for i,(a,b) in enumerate(points)
                     for c,d in (points[i-1],points[(i+1)%6])])
    loft(o,rows,True)
    r.join(o,turn(o,[(42.3,50),(47,50)]))
    r.cut(o,turn(o,[(39,25),(42.3,25),(43.3,24),(105.5,24)]))

r.shape(403,rear)
r.plain(403,"calm rear fold and flat yoke seat","+Y -Y")
r.shape(413,nut)
r.plain(413,"unmarked hexagonal cap","+Y -Y +X -X +Z -Z")


def saddle(o):
    # Keep the bowl edge on the line between the lower and upper stations.
    outer = [(-112,-106),(112,-106),(112,55),(0,99),(-112,55)]
    inner = [(-99.7,-94.3),(99.7,-94.3),(99.7,48.9),(0,88.1),(-99.7,48.9)]
    def back(z):
        return -101.7-(z+106)*70.1/205
    def lip(z):
        return max(-70,-22-.298*(z+106))-.28*z
    def ring(poly,fn,shift):
        return [(x,fn(z)+shift,z) for x,z in poly]
    def corners(poly,d):
        pts = []
        for i,p in enumerate(poly):
            for q in (poly[i-1],poly[(i+1)%len(poly)]):
                f = (.9 if i==3 else d)/hypot(q[0]-p[0],q[1]-p[1])
                pts.append(tuple(a+f*(b-a) for a,b in zip(p,q)))
        return pts
    rim = corners(outer,5)
    # Each end terminates on a mitred pentagon.
    rows = [ring(inset(outer,5),back,0),ring(rim,back,5),
            ring(rim,lip,-5),ring(inset(outer,5),lip,0)]
    faces = [rows[0],rows[-1]]
    for i in range(5):
        j = i*2
        for a,b in [(rows[0],rows[1]),(rows[3],rows[2])]:
            faces.extend([[a[i],b[j],b[j+1]],[a[i-1],a[i],b[j],b[j-1]]])
    for i in range(10):
        faces.append([rows[1][i-1],rows[1][i],rows[2][i],rows[2][i-1]])
    mesh(o,faces,True)
    r.cut(o,loft(o,[ring(inset(inner,-3),back,-10),ring(inset(inner,-3),back,0),ring(inner,back,3),ring(inner,lip,-3),ring(inset(inner,-3),lip,0),ring(inset(inner,-3),lip,12)]))

def yoke(o):
    saddle(o)
    r.join(o,turn(o,[(-100,50),(-95,55),(37,55),(42,50),(42,27.6),(39,24.6),(-97,24.6),(-100,27.6)],closed=True))
    arm = [(40,-31),(200,-41),(385,74),(355,184),(230,164),(40,84)]
    for s in (-1,1):
        def depth(x):
            return -71.2+12*(x-40)/345
        r.join(o,loft(o,[[blade(s*x,z,-45.4) for x,z in inset(arm,3)],
                         [blade(s*x,z,-48.4) for x,z in arm],
                         [blade(s*x,z,depth(x)) for x,z in arm],
                         [blade(s*x,z,depth(x)-2.5) for x,z in inset(arm,2.5)]]))
        ridge = [(42,1),(370,110),(362,139),(42,32)]
        r.join(o,loft(o,[[blade(s*x,z,depth(x)+d) for x,z in line]
                         for d,line in [(1,ridge),(-6,ridge),(-9,inset(ridge,3))]]))
        gusset = [(34,-21),(86,-21),(86,38),(34,26)]
        r.join(o,loft(o,[[blade(s*x,z,-48) for x,z in gusset],
                         [blade(s*x,z,-80+.26*(x-34)) for x,z in gusset]]))
    r.holes(o)

r.shape(412,yoke)
r.plain(412,"planar bearing faces for both blades","+Y")
def core(o):
    loft(o,[[blade(x,z,d) for x,z in inset(outline,w)]
            for d,w in [(-36.8,3),(-33.8,0),(33.8,0),(36.8,3)]],True)
    inside = inset(outline,16)
    for i in range(4):
        window = inside
        for j,s in [(i-1,1),(i,-1)]:
            if j<0 or j>2:
                continue
            x = 475+j*220+s*14
            z = [410,595.1,780.4][j]+s*11.8
            dz = [289.55,480.45,671.35][j]+s*12.15-z
            window = clip(window,lambda a,b:s*((b-z)*150-(a-x)*dz))
        r.cut(o,loft(o,[[blade(x,z,d) for x,z in inset(window,w)]
                       for d,w in [(-40,-6.7),(-33.3,0),(33.3,0),(40,-6.7)]]))
    for i,(top,bot) in enumerate([(398.1,277.4),(583.3,468.3),(768.6,659.2)]):
        for s in (-1,1):
            x = 475+i*220+s*14
            z = top+(1+s)*11.8
            dz = bot+(1+s)*12.15-z
            length = hypot(150,dz)
            def pocket(t,d,w):
                return blade(x+(150*t-dz*s*w)/length,z+(dz*t+150*s*w)/length,d)
            a,b = 14,length-14
            path = [(a,-15),(a+7,-22),(b-7,-22),(b,-15),
                    (b,15),(b-7,22),(a+7,22),(a,15)]
            r.cut(o,loft(o,[[pocket(t,d,w) for t,d in path] for w in (-6,4)]))
    r.holes(o)

def stud(o):
    def thread(first,count):
        return [(first+5*i+d,rad) for i in range(count)
                for d,rad in [(-1.5,24),(0,22),(1.5,24)]]
    # HD-581 bears along the rear shank. Keep its full 48 mm land.
    profile = [(-400,20),(-396,24)]
    profile += [(-300,24),(-300,46),(-296,50),(-103.5,50),(-100.5,47),(-100.5,24)]
    profile += thread(58,7)+[(96,24),(100,20)]
    turn(o,profile,24,True)
    for sign in (-1,1):
        r.cut(o,loft(o,[[axis(x,u*sign,n) for x,u in
                         [(-55,42),(55,42),(55,60),(-55,60)]]
                        for n in (-170.5,-130.5)]))

r.shape(401,core)
r.relieve(231)
r.shape(231,stud)
r.as_drawn(231,"turned shaft with shallow thread rings and wrench flats")
r.finish()

