import sys
sys.path.insert(0, 'models/arms/src')
from arms import *
from math import sin, cos, pi, atan2, acos, tan, hypot

r = Run('arms_frame')
r.relieve(331,345,346)
r.as_drawn(338,'a turned post')
r.as_drawn(340,'a turned union')
r.plain(332,'the cart pad bears here','-Y')
r.plain(345,'the wrist bolts on here','-Z')


def work(mesh, op):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.normal_update()
    op(bm)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


def start(obj, bevel=0, prepare=None):
    global o
    o = obj
    r.body(o)
    if prepare:
        prepare()
    if bevel:
        def edges(bm):
            bmesh.ops.dissolve_limit(bm,angle_limit=.001,verts=list(bm.verts),edges=list(bm.edges))
            bm.normal_update()
            es = [e for e in bm.edges if e.is_convex and e.calc_face_angle(0)>.45]
            bmesh.ops.bevel(bm,geom=es,offset=bevel*.001,segments=1,affect='EDGES',clamp_overlap=False)
        work(o.data,edges)


def loft(axis, sections, transform=None):
    verts, faces = [], []
    n = len(sections[0][1])
    for w,line in sections:
        j = len(verts)
        for a,b in line:
            v = [a,b]
            v.insert('xyz'.index(axis),w)
            if transform:
                v = transform(*v)
            verts.append(r.local(o, tuple(x*.001 for x in v)))
        if j:
            for i in range(n):
                h = (i+1)%n
                faces.append((j-n+i,j-n+h,j+h,j+i))
    faces.extend([list(range(n)),list(range(j,j+n))])
    m = bpy.data.meshes.new('die')
    m.from_pydata(verts,[],faces)
    work(m,lambda bm:bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)))
    return m


def rect(a,b,c,d):
    return [(a,c),(b,c),(b,d),(a,d)]


def rounded(line,rad,n):
    out = []
    for i,p in enumerate(line):
        c = Vector(p)
        a = (Vector(line[i-1])-c).normalized()
        b = (Vector(line[(i+1)%len(line)])-c).normalized()
        h = acos(max(-1,min(1,a.dot(b))))/2
        if h>1.45:
            out.append(p)
            continue
        radius = min(rad,.44*min((Vector(q)-c).length for q in (line[i-1],line[(i+1)%len(line)]))*tan(h))
        centre = c+(a+b).normalized()*radius/sin(h)
        start = c+a*radius/tan(h)-centre
        angle = atan2(start.y,start.x)
        turn = (pi-2*h)*(1 if b.cross(a)>0 else -1)
        for j in range(n+1):
            t = angle+turn*j/n
            out.append((centre.x+radius*cos(t),centre.y+radius*sin(t)))
    return out


def inset(line,d):
    out = []
    for i,p in enumerate(line):
        c = Vector(p)
        a = (c-Vector(line[i-1])).normalized()
        b = (Vector(line[(i+1)%len(line)])-c).normalized()
        out.append(c+Vector((-a.y-b.y,a.x+b.x))*d/(1+a.dot(b)))
    return out


def field(axis,f,d,line,rad=15,n=3,lip=2,draft=2.5,transform=None):
    s = 1 if d>0 else -1
    if len(line)==4 and isinstance(line[0],(int,float)):
        line = rect(*line)
    line = rounded(line,rad,n)
    r.cut(o,loft(axis,[(f-s*lip,line),(f+s*lip,inset(line,lip)),(f+d,inset(line,lip+draft))],transform))


def circle(a,b,radius,n=48):
    return [(a+radius*cos(i*2*pi/n),b+radius*sin(i*2*pi/n)) for i in range(n)]


def eye(obj):
    start(obj,5)
    for s in (-1,1):
        # Remove the shoulder on the free arc, fading into the forged web.
        def shoulder(radius):
            return [(200+radius*cos(t*pi/180),-3250+radius*sin(t*pi/180))
                    for t in range(-24,205,6)]+[(-130,-3380),(-130,-2900),(520,-2900),(520,-3370)]
        r.cut(o,loft('x',[(s*x,shoulder(rad)) for x,rad in [(94,191),(99,186),(108.5,186),(112,182.5)]]))
        r.cut(o,loft('x',[(s*x,circle(200,-3250,rad,40)) for x,rad in [(106,79),(112,85)]]))
        # Three wells share a shallow rebate over the two fan ribs.
        outline = [(-194,-3545),(222,-3545),(249,-3449),(194,-3456),
                   (141,-3448),(89,-3425),(56,-3408),(-150,-3450)]
        field('x',110*s,-4*s,outline,14,2,1,1)
        for bay in [
                [(-184,-3541),(-103,-3541),(8,-3423),(-145,-3456)],
                [(-75,-3541),(89,-3541),(99,-3437),(46,-3417),(35,-3419)],
                [(111,-3541),(218,-3541),(241,-3457),(185,-3462),(121,-3449)]]:
            field('x',106*s,-39*s,bay,13,3)
        field('x',160*s,-10*s,(-280,200,-3622,-3580))
        for a,b in [(-278,-95),(-65,112)]:
            field('x',170*s,-28*s,(a,b,-3745,-3658))
    for a,b in [(-130,-56),(-34,34),(56,130)]:
        field('y',135,-24,(a,b,-3822,-3660))
    for y,z,Y,Z,end in [(235,-3600,300,-3370,165),(-170,-3425,-250,-3600,120),
                         (100,-3370,-170,-3425,251)]:
        length = hypot(Y-y,Z-z)
        a,b = (Y-y)/length,(Z-z)/length
        field('y',0,-12,(-84,84,26 if y!=100 else 82,end),transform=lambda x,w,t:(x,y+a*t+b*w,z+b*t-a*w))
    work(o.data,lambda bm:bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]))
    r.holes(o)
    r.paint(o,'K.Steel',lambda p,n:hypot(p[1]-.2,p[2]+3.25)<.085 or
            (abs(n[0])>.999 and abs(abs(p[0])-.110)<.0001 and p[2]>-3.48))


def rail(obj,s):
    start(obj,4)
    for a,b in [(38,121),(-240,-193)]:
        field('x',250*s,-12*s,(a,b,-4102,-3878),16,7)
    if s<0:
        field('x',-250,12,(-282,118,-3842,-3816),12,7)
        field('x',-250,12,(-240,118,-4195,-4119),16,7)
    for a,b in [(-4194,-4036),(-4014,-3856)]:
        field('x',170*s,20*s,(38,121,a,b),16,7)
    field('x',170*s,14*s,(-212,18,-4195,-4119),16,7)
    for a,b in [(-4194,-4082),(-4064,-3952),(-3934,-3822)]:
        field('y',-300,12,(210*s-22,210*s+22,a,b),16,7)
    for x,sign in [(250*s,s),(170*s,-s)]:
        r.cut(o,loft('x',[(x+sign*t,rect(-182-t,27+t,-4108-t,-3860+t)) for t in (-3,2)]))
    r.holes(o)


def outer(obj):
    rail(obj,1)


def inner(obj):
    rail(obj,-1)


def bridge(obj):
    start(obj,4)
    # Leave full-height bosses and routes in both sand cores.
    for y,depth in [(135,20),(206,-14)]:
        rear = y==135
        def mask(line,rad=10):
            if len(line)==4 and isinstance(line[0],(int,float)):
                line = rect(*line)
            band = rounded(line,rad,4) if rad else line
            boolean(mesh,[loft('y',[(y-depth*.3,band),(y+depth*1.2,inset(band,-3))])],'DIFFERENCE')
        def boss(x,z,radius):
            mask(circle(x,z,radius,32),0)
        def strap(x,z,X,Z,width):
            angle = atan2(Z-z,X-x)
            a,b = cos(angle),sin(angle)
            mask([(x+a*u-b*v,z+b*u+a*v) for u,v in rect(-6,hypot(X-x,Z-z)+6,-width/2,width/2)],5)
        line = rounded(rect(-164,164,-4194,-3858),16,6)
        mesh = loft('y',[(y-depth*.15,line),(y+depth,inset(line,4))])
        if rear:
            boss(-80,-4050,21)
            boss(-138.6,-3965,21)
            for x in (65,125):
                boss(x,-3875,26)
            for x,z,Z in [(-138.6,-3981,-4208),(-80,-4066,-4208),(125,-3981,-3875),(65,-4066,-3875)]:
                mask((x-14,x+14,z,Z) if z<Z else (x-14,x+14,Z,z))
            for x,z in [(109,-3965),(49,-4050)]:
                mask((x,185,z-14,z+14))
            boss(0,-4143,42)
            strap(0,-4143,-24,-3846,23)
            strap(0,-4143,0,-4210,24)
        else:
            for x,z in [(-138.6,-3965),(-80,-4050),(125,-3965),(65,-4050)]:
                boss(x,z,32)
                strap(x,z,x,-3840 if z==-3965 else -4143,24)
            boss(0,-4143,60)
            for sign in (-1,1):
                strap(0,-4143,sign*74,-4050,28)
                strap(sign*74,-4050,sign*133,-3965,26)
            strap(-80,-4050,65,-4050,22)
        r.cut(o,mesh)
    for a,b in [(-180,-70),(-48,48),(70,182)]:
        field('z',-3840,-10,(a,b,152,190),14,5)
    for s in (-1,1):
        for a,b in ([(-4192,-4083),(-4017,-3998),(-3932,-3856)] if s>0 else
                    [(-4192,-4092),(-4074,-3983),(-3963,-3914),(-3898,-3856)]):
            field('x',s*250,-8*s,(150,191,a,b),12,5)
    r.holes(o)


def seat(obj):
    start(obj,4)
    def arc(x,y,rad,a,b,n=5):
        return [(x+rad*cos(t),y+rad*sin(t)) for t in
                (a+(b-a)*i/n for i in range(n+1))]

    def sector(inner,outer,angle,offset,fillet):
        # Centres lie on the offset end line and concentric tangent circles.
        y = offset+fillet
        x = ((inner+fillet)**2-y*y)**.5
        u = ((outer-fillet)**2-y*y)**.5
        a,b = atan2(y,x),atan2(y,u)
        lower = arc(x,y,fillet,pi+a,1.5*pi)+arc(u,y,fillet,-pi/2,b)
        upper = [(x*cos(angle)+y*sin(angle),x*sin(angle)-y*cos(angle))
                 for x,y in reversed(lower)]
        return (lower+arc(0,0,outer,b,angle-b,6)[1:-1]+upper+
                arc(0,0,inner,angle-a,a,6)[1:-1])

    def bay(line,depth):
        # Extend the lip out of the casting so the mouth is at the nominal line.
        r.cut(o,loft('z',[(-4209,inset(line,-1)),(-4211,inset(line,1)),
                          (-4210-depth,inset(line,3.5))]))

    for line,angles,depth in [
            (sector(298,370,pi/6,14,14),(330,0,60,90,150,180),14),
            (sector(96,126,pi/4,10,10),range(0,360,45),6)]:
        for degrees in angles:
            t = degrees*pi/180
            bay([(x*cos(t)-y*sin(t),x*sin(t)+y*cos(t)) for x,y in line],depth)

    # At the heel the straight seat replaces the inner arc.
    a,b = [acos(x/356) for x in (28,131)]
    rear = (arc(28,-328,14,pi/2,pi)+arc(28,-356*sin(a),14,pi,2*pi-a)+
            arc(0,0,370,-a,-b,6)[1:-1]+arc(131,-356*sin(b),14,-b,0)+
            arc(131,-328,14,0,pi/2))
    bay(rear,14)
    bay([(-x,y) for x,y in reversed(rear)],14)
    r.holes(o)
    r.paint(o,'K.Steel',lambda p,n:abs(n[2])<.1 and hypot(p[0],p[1])<.082)


def heel(obj):
    start(obj,4)
    for s in (-1,1):
        for line in [[(-105,140),(105,140),(0,27)],
                     [(-130,119),(-130,11),(-28,11)],
                     [(130,11),(130,119),(28,11)]]:
            field('y',-228,-40,[(x,-4052+s*z) for x,z in line[::s]],16,7)
    field('y',-228,-36,(-130,25,-3893,-3855),16,7)
    r.holes(o)


def arm(obj):
    def roots():
        for x,s in [(280,1),(610,-1)]:
            for y,t in [(-76,-1),(-50,1)]:
                line = [(x-s,y-t),(x+21*s,y-t),(x-s,y+21*t)]
                r.join(o,loft('z',[(-3861,line),(-3809,line)]))
        for x,s,length,ends in [(280,1,9,(-221,95)),(610,-1,14,(-193,67))]:
            for y,t in zip(ends,(-1,1)):
                line = [(x+s,y-t*(length+2)),(x+s,y+t*2),(x-s*(7+14/length),y+t*2)]
                r.cut(o,loft('z',[(-3865,line),(-3805,line)]))
    start(obj,2.5,roots)
    for y,d in [(-76,6),(-50,-6)]:
        for line in [[(306,-3853),(412,-3853),(453,-3817),(306,-3817)],
                     [(437,-3853),(584,-3853),(584,-3817),(478,-3817)]]:
            field('y',y,d,line,12,5,1,2)
    for x,d,a,b in [(250,4,-109,-16),(640,-4,-129,3)]:
        field('x',x,d,(a,b,-3851,-3819),12,6,1,1.8)
    r.holes(o)
    r.paint(o,'K.Steel',lambda p,n:abs(n[0])>.999 and (p[0]<.2501 or p[0]>.6399))


def fitting(obj,x,z,root,crest,depth,turns,hex_start,hex_end,R):
    start(obj)
    vertices, faces = [], []
    rows = []
    def row(y,rad,n):
        ring = []
        for i in range(n):
            t = i*2*pi/n
            ring.append(len(vertices))
            vertices.append(r.local(o,((x+rad*cos(t))*.001,y*.001,(z+rad*sin(t))*.001)))
        rows.append(ring)
    pilot_part = turns==6
    n = 24 if pilot_part else 30
    row(root,crest-1.5,n)
    first = root+1.5
    pitch = (204-first)/turns
    for j in range(2*turns+1):
        row(first+pitch*j/2,crest-(depth if j%2 else 0),n)
    if pilot_part:
        row(204,crest-depth,n)
    row(hex_start,crest-depth if pilot_part else crest,n)
    hex_face = len(rows)
    flat = R*cos(pi/6)
    rise = (R-flat+.25)*tan(pi/6)
    row(hex_start,flat-.25,n)
    # Trim 2 mm along each adjoining flat, retaining the wrench faces.
    for y in (hex_start+rise,hex_end-rise):
        ring = []
        for i in range(6):
            t = i*pi/3
            for side in (-1,1):
                dx,dz = R-1,side*2*cos(pi/6)
                ring.append(len(vertices))
                vertices.append(r.local(o,((x+dx*cos(t)-dz*sin(t))*.001,
                                            y*.001,(z+dx*sin(t)+dz*cos(t))*.001)))
        rows.append(ring)
    row(hex_end,flat-.25,n)
    if pilot_part:
        for y,rad in [(250,14.71),(256,14.71),(257,15),(292.7,15),(299.45,10.4),(300,9.4),
                      (300,6),(261,6)]:
            row(y,rad,n)
        faces.extend([rows[0],rows[-1]])
    else:
        # Return down the bore, including the spigot seal recess.
        for y,rad in [(249,26.4),(250,25.4),(250,12.2),(249,11.2),
                      (241,11.2),(241,14),(235,14),(235,11.2),(root,11.2)]:
            row(y,rad,n)
        rows.append(rows[0])
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        if j in (hex_face,hex_face+2):
            corners,end = (b,a) if j==hex_face else (a,b)
            step = len(end)//6
            for i in range(6):
                l,h,k = corners[2*i],corners[2*i+1],corners[(2*i+2)%12]
                arc = [end[(i*step+t)%len(end)] for t in range(step+1)]
                faces.append((l,arc[0],h))
                for t in range(step):
                    faces.append((h if t<step/2 else k,arc[t],arc[t+1]))
                faces.append((h,arc[(step+1)//2],k))
        else:
            for i in range(len(a)):
                faces.append((a[i-1],b[i-1],b[i],a[i]))
    o.data.clear_geometry()
    o.data.from_pydata(vertices,[],faces)
    work(o.data,lambda bm:bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)))
    if pilot_part:
        r.paint(o,'K.Steel',lambda at,normal: at[1]<hex_start*.001-1e-6)


def pilot(obj):
    fitting(obj,-202,-3916,179,10,1.2,6,206,250,25.4)


def union_body(obj):
    fitting(obj,-138.6,-3965,193,21,1.0,4,209,241,30.6)


r.shape(331,eye)
r.shape('333-O',outer)
r.shape('333-I',inner)
r.shape(337,bridge)
r.shape(345,seat)
r.shape(332,heel)
r.shape(346,arm)
r.shape(338,pilot)
r.shape(340,union_body)
r.finish()
