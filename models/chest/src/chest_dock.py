"""Power core mounting castings and the nose mechanism. Dimensions in mm."""
import sys
from math import sin, cos, tan, pi, acos, atan2, radians, hypot, sqrt
sys.path.insert(0, 'models/chest/src')
from chest import *

r = Run('chest_dock')
r.relieve(151, 157, 158, 162, 170, 171, '199-A', '199-B', '199-C')
r.as_drawn(173, 'a ground cam sleeve: the three swept slots of the design are its form')
r.as_drawn('199-B', 'a turned contact, stepped as the design draws it')
Z = 11950


def begin(number):
    global o, at
    key = 'CH-' + str(number)
    o = r[key]
    at = Vector(r.parts[key].at) * 1000
    r.body(o)


def work(mesh, action):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    action(bm)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


def clean(mesh):
    def simplify(bm):
        bmesh.ops.dissolve_limit(bm, angle_limit=.0003,
                                 verts=list(bm.verts), edges=list(bm.edges))
    work(mesh, simplify)


def bevel(width, test=lambda p, d: True):
    def chamfer(bm):
        bm.normal_update()
        edges = []
        for e in bm.edges:
            a,b = [v.co*1000 + at for v in e.verts]
            if e.calc_face_angle(0) > .45 and test((a+b)*.5, (b-a).normalized()):
                edges.append(e)
        bmesh.ops.bevel(bm, geom=edges, offset=width/1000, segments=1,
                        affect='EDGES', clamp_overlap=False)
    work(o.data, chamfer)


def mesh(points, faces):
    m = bpy.data.meshes.new('die')
    m.from_pydata([r.local(o, tuple(v/1000 for v in p)) for p in points], [], faces)
    work(m, lambda bm: bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)))
    return m


def shell(rows, closed=False):
    n = len(rows[0])
    verts = [p for row in rows for p in row]
    faces = []
    for j in range(0, len(verts) if closed else len(verts)-n, n):
        k = (j+n) % len(verts)
        for i in range(n):
            h = (i+1) % n
            faces.append((j+i,j+h,k+h,k+i))
    if not closed:
        faces.extend((list(range(n)),list(range(len(verts)-n,len(verts)))))
    return mesh(verts,faces)


def loft(axis, sections):
    def point(w,u,v):
        if callable(axis):
            return axis(w,u,v)
        xyz = [u,v]
        xyz.insert('xyz'.index(axis),w)
        return xyz
    return shell([[point(w,*p) for p in line] for w,line in sections])


def rect(x,X,y,Y):
    return [(x,y),(X,y),(X,Y),(x,Y)]


def rounded(line, radius, steps=3):
    result = []
    for i,p in enumerate(line):
        c = Vector(p)
        a = (Vector(line[i-1])-c).normalized()
        b = (Vector(line[(i+1)%len(line)])-c).normalized()
        half = acos(max(-1,min(1,a.dot(b)))) / 2
        rad = radius[i] if isinstance(radius,tuple) else radius
        if not rad:
            result.append(p)
            continue
        centre = c + (a+b).normalized()*rad/sin(half)
        start = c+a*rad/tan(half)-centre
        angle = atan2(start.y,start.x)
        turn = (pi-2*half)*(1 if b.cross(a)>0 else -1)
        for t in range(steps+1):
            f = angle+turn*t/steps
            result.append((centre.x+rad*cos(f),centre.y+rad*sin(f)))
    return result


def pocket(axis, face, depth, outline, radius=0, steps=2, draft=2):
    line = rounded(outline,radius,steps) if radius else outline
    centre = [sum(c)/len(line) for c in zip(*line)]
    half = [max(abs(p[i]-centre[i]) for p in line) for i in (0,1)]
    def inset(a):
        return [tuple(m+(v-m)*(1-a/h) for v,m,h in zip(p,centre,half)) for p in line]
    r.cut(o,loft(axis,[(face-depth*.1,inset(-draft*.1)),(face+depth,inset(draft))]))


def crown(sign, side, face, depth, start=23, inner=443):
    # Sweep from the centre boss to the solid diagonal joint.
    arc = [(inner*sin(radians(a)),inner*cos(radians(a))) for a in (27,21,15,9)]
    profile = [(start,sqrt(inner**2-start**2)),(start,485),(225,485),
               (259,469),(278,456),(225,inner*.861)] + arc
    if sign>0 and face>0:
        profile = rounded([profile[i] for i in (0,1,2,4,5,6,8,9)],(10,10,0,9,9,0,0,0),1)
    else:
        profile = rounded(profile,(10,10,10,0,9,9,0,0,0,0),1)
    pocket('y',face,depth,[(side*x,Z+sign*z) for x,z in profile])


def hoop(number):
    begin(number)
    low = number == 152
    sign = -1 if low else 1
    if not low:
        clean(o.data)
        # Combine adjacent facets on the free inside rim. Keep the outside
        # outline, split lines and diagonal attachment seats at full resolution.
        def inner(bm):
            remove = []
            for e in bm.edges:
                a,b = [v.co*1000+at for v in e.verts]
                angle = round(atan2(a.z-Z,a.x)*60/pi)
                if (abs(a.y-b.y)>59 and abs(hypot(a.x,a.z-Z)-427.5)<.05
                        and angle%2 and angle not in (11,19,41,49)):
                    remove.append(e)
            bmesh.ops.dissolve_edges(bm,edges=remove,use_verts=True)
        work(o.data,inner)
    # Break the rims, leaving the chair seats square where the feet meet the web.
    bevel(4,lambda p,d: abs(d.y)<.1 and abs(p.z-Z)>1 and (not low or
           (min(abs(p.y-450),abs(p.y-510)) < .01 and
            (abs(p.z-Z)>499 and abs(p.x)<240 or
             (abs(p.z-Z)<290 and hypot(p.x,p.z-Z)>546)))))
    for side in (-1,1):
        for face,depth in ((450,15),(510,-15)):
            crown(sign,side,face,depth)
            # Leave a bridge over the clamp window and a saddle around the tie rod.
            profile = [(442,28),(476,28),(475,104),(467,123),(465,144),
                       (474,160),(498,168),(475,214),(437,264),
                       (378,224),(402,181),(422,132),(435,81)]
            if low:
                path = rounded(profile,(9,9,0,0,0,0,10,0,10,10,0,0,0),1)
            else:
                path = rounded([profile[i] for i in (0,1,2,4,5,6,8,9,10,12)],
                               (9,9,0,0,0,10,10,10,0,0),1)
            pocket('y',face,depth,[(side*x,Z+sign*z) for x,z in path])
    if low:
        # Clip the ends of the pin lugs and carry the corner up to the shoulder.
        for x in (-380,380):
            for side in (-1,1):
                path = [(x+side*u,11435+v) for u,v in ((31,-1),(48,-1),(48,16))]
                r.cut(o,loft('y',[(445,path),(515,path)]))
    r.holes(o)
    if not low:
        clean(o.data)
    r.paint(o,'K.Steel',lambda p,n: abs(p[2]-11.95)<.0002 and abs(n[2])>.999)


def quarter(number):
    begin(number)
    side = number == 157
    # The land for the centre hole only has 5 mm of stock at the inside.
    def rim(p,d):
        rho = hypot(p.x,p.z-Z)
        u,v = (p.x,p.z-Z) if side else (p.z-Z,p.x)
        if min(abs(p.y+1030),abs(p.y+950))>.01 or abs(d.y)>.01:
            return False
        if side and p.y < -1000 and abs(v)>165:
            return False
        return (rho>539 or not side and u>499 or (rho<430 and abs(v)>48))
    bevel(4,rim)

    def web(face,path,radii,steps=2):
        line = rounded(path,radii,steps)
        for hand in (-1,1):
            outline = [(u,Z+hand*v) if side else (hand*v,Z+u) for u,v in line]
            pocket('y',face,15 if face==-1030 else -15,outline)
    if side:
        # Front: two saddles continue past the tie rods to the lap shoulders.
        web(-950,[(438,29),(534,29),(530,80),(522,111),(499,105),
                  (479,111),(468,131),(474,151),(503,178),(486,218),
                  (455,269),(385,220),(401,183),(421,128),(434,78)],
            (12,12,0,8,10,10,10,10,10,0,12,12,0,0,0))
        # Back: set the web down on the outside of the turned track.

        web(-1030,[(479,10),(535,10),(531,71),(524,107),(493,101),
                   (472,110),(468,99),(475,59)],(9,9,0,10,10,7,0,0))
        web(-1030,[(460,152),(475,165),(477,245),(455,281),(412,253),
                   (436,202)],(6,9,9,9,10,0))
    else:
        for hand in (-1,1):
            crown(1,hand,-950,-15,32,440)
        web(-1030,[(482,76),(488,76),(488,223),(469,261),
                   (452,279),(413,253),(431,211),(449,166),(464,122)],
            (2,2,8,0,9,9,0,0,0))
    r.holes(o)
    def lands(p,n):
        x,y,z = p[0]*1000,p[1]*1000,p[2]*1000-Z
        rho = hypot(x,z)
        return (abs(y+990)<.05 and abs(n[1])>.999 or
                abs(y+1030)<.05 and n[1]<-.999 and rho<488 or
                abs(n[1])<.01 and abs(abs(x)-abs(z))<73 and rho>499 and
                abs(abs(n[0]*x+n[2]*z))<1)
    r.paint(o,'K.Steel',lands)


def turn(profile, n=36, closed=True, centre=(0,Z), axis='y'):
    def point(w,rad,i):
        a = 2*pi*i/n
        u = centre[0]+rad*cos(a)
        v = centre[1]+rad*sin(a)
        return (u,w,v) if axis=='y' else (u,v,w)
    return shell([[point(w,rad,i) for i in range(n)] for w,rad in profile],closed)


def hub():
    begin(171)
    # Turn the mouth, barrel waist and flange together. Draw the perimeter
    # back between the four bolting flats, with a bevel on the forward edge.
    sections = [(580,105.7),(580,120),(583,123),(583,136),(587,140),
                (620,140),(620,190),(632,190),(635,187),
                (635,141),(643,132),(674,132),(682,140),(702,140),
                (705,137),(705,105),(580.7,105)]
    rows = []
    for y,rad in sections:
        row = []
        for i in range(44):
            a = i*pi/22
            rho = rad
            if rad>180:
                rho -= (25,23,17,6,0,0)[min(i%11,11-i%11)]
            row.append((rho*cos(a),y,Z+rho*sin(a)))
        rows.append(row)
    r.swap(o,shell(rows,True))
    for k in range(4):
        a = k*pi/2
        def across(w,u,v):
            return (u*cos(a)-w*sin(a),v,Z+u*sin(a)+w*cos(a))
        # Radial webs at the valleys between the arms.
        for path in ([(136,609),(146,610),(157,615),(157,622),(136,622)],
                     [(129,633),(159,633),(159,639),(146,645),(137,663),(129,665)]):
            r.join(o,loft(across,[(-8,path),(8,path)]))
    r.holes(o)
    clean(o.data)
    def turned(p,n):
        x,y,z = p[0]*1000,p[1]*1000,p[2]*1000-Z
        return ((abs(y-580)<.05 and n[1]<-.99) or
                (hypot(x,z)<106 and n[0]*x+n[2]*z < -55))
    r.paint(o,'K.Steel',turned)


def diagonal(s,t,y):
    return ((t-s)/sqrt(2),y,Z-(t+s)/sqrt(2))


def arm():
    begin(170)
    # Sections normal to the spoke. The light end retains a full-depth eye.
    def section(s,half,back,front,c):
        return (s,[(-half+c,back),(half-c,back),(half,back+c),(half,front-c),
                   (half-c,front),(-half+c,front),(-half,front-c),(-half,back+c)])
    beam = loft(diagonal,[section(*row) for row in [
        (142,19,584,617,4),(146,23,580,620,4),(155,27,580,620,5),
        (180,27,580,620,5),(204,24,587,619,4),(237,24,586,618,4),
        (283,26,585,620,5),(324,26,584,620,5),(464,27,580,620,5),
        (483,27,580,620,5),(498,27,580,620,5),(548,27,580,620,5)]])
    r.swap(o,beam)
    pad = loft(diagonal,[section(*row) for row in [
        (498,27,513,581,4),(501,27,510,581,4),
        (545,27,510,581,4),(548,27,513,581,4)]])
    r.join(o,pad)
    # Forging dies leave a broad spine round the centre fixing.
    def axial(y,s,t):
        return diagonal(s,t,y)
    for s,S,t in ((187,285,13),(324,502,15)):
        path = [(s,-t+4),(s+14,-t),(S-13,-t),(S,-t+5),
                (S,t-5),(S-13,t),(s+14,t),(s,t-4)]
        pocket(axial,621,-11,path,7,2,2)
    for s,S in ((194,284),(325,486)):
        pocket(axial,578,16,[(s,-10),(S,-12),(S,12),(s,10)],7,3,2)
    def side(t,s,y):
        return diagonal(s,t,y)
    for hand in (-1,1):
        pocket(side,hand*28,-hand*8,[(201,597),(459,591),(486,592),
                                    (486,607),(201,607)],4,3,1.5)
    for s,depth in ((548,-7),(498,7)):
        pocket(diagonal,s,depth,rect(-16,16,523,558),7,3,1)
    r.holes(o)
    clean(o.data)


def nose_ring():
    begin(172)
    # Open the lead cone towards the core. Keep the straight register at the sleeve.
    profile = [(580,99),(580,103.8),(580.7,104.5),(583,104.5),
               (584,104.1),(594.5,104.1),(595,103.6),(595,95.5),(588,95.5)]
    rows = []
    for i in range(57):
        a = radians(20+320*i/56)
        rows.append([(radius*cos(a),y,Z+radius*sin(a)) for y,radius in profile])
    r.swap(o,shell(rows))


def cam_tool(start):
    # Develop each side of the cam track at its own radius. The dwell is axial.
    # Round the bend on the outside and intersect the two tangents on the inside.
    rows = []
    for radius,width in ((93,5.75),(95.45,4.31),(104.2,4.31),(107,5.93)):
        end = radius*pi/8
        a = atan2(35.75,end)

        path = []
        def arc(x,y,angle,sweep,count):
            for i in range(count+1):
                t = angle+sweep*i/count
                path.append((x+width*cos(t),y+width*sin(t)))
        arc(0,602,a+pi/2,pi,14)
        for i in range(1,17):
            path.append((end*i/17+width*sin(a),602+35.75*i/17-width*cos(a)))
        arc(end,637.75,a-pi/2,pi/2-a,5)
        arc(end,667,0,pi,14)
        for i in range(17,0,-1):
            path.append(((end-width)*i/17 - width*sin(a)*(1-i/17),
                         602+width*cos(a)+(35.75+width*tan((pi/2-a)/2)-width*cos(a))*i/17))
        rows.append([(radius*cos(start+s/radius),y,Z+radius*sin(start+s/radius))
                     for s,y in path])
    die = shell(rows)
    work(die,lambda bm: bmesh.ops.triangulate(bm,faces=list(bm.faces)))
    return die


def sleeve():

    begin(173)
    r.swap(o,turn([(595,95.5),(595,104.5),(595.5,105),(704.5,105),
                   (705,104.5),(705,95.5),(704.5,95),(595.5,95)]))
    r.cut(o,r.solid('box',.08,.1155,.570,.690,11.916,11.984,on=o),
          r.solid('box',-.074,.074,.6885,.730,11.790,11.920,on=o))
    for i in (1,2,3):
        r.cut(o,cam_tool(i*pi/2))
    clean(o.data)



def shutter():
    begin(174)
    # Dished centre, with a raised peripheral wipe ring and full stock at the pins.
    profile = [(589,27),(587.4,39),(587.4,65),(585,68),(585,76),
               (587,93),(610,93),(610,84),(593,84)]
    # Use a lighter tessellation on the dished centre than the sliding rim.
    points,faces = [],[]
    start = 0
    for j,(y,rho) in enumerate(profile):
        count = 24 if j<5 else 36
        base = len(points)
        points.extend((rho*cos(i*2*pi/count),y,Z+rho*sin(i*2*pi/count))
                      for i in range(count))
        if not j:
            faces.append(list(range(count)))
        else:
            prev = base-start
            for i in range(count):
                a,b = i*prev//count,(i+1)*prev//count
                row = [base+i,base+(i+1)%count,start+b%prev]
                if a!=b:
                    row.append(start+a)
                faces.append(row)
        start = base
    faces.append(list(range(start,len(points))))
    r.swap(o,mesh(points,faces))
    for v in o.data.vertices:
        if v.co.y*1000+at.y>609:
            # Leave high lands on the rim at each of the three radial pins.
            a = atan2(v.co.z,v.co.x)*180/pi % 360
            if min(abs(a-t) for t in (90,180,270))>11:
                v.co.y -= .003
    o.data.update()
    r.holes(o)
    clean(o.data)
    bevel(.65,lambda p,d: abs(p.y-587.4)<.01 and 43<hypot(p.x,p.z-Z)<64 and abs(d.y)<.01)


def insulator():
    begin(176)
    # A shallow mould cavity around the four contact bosses.
    die = turn([(669,65),(675,64)],32,False)
    for x in (-38.89,38.89):
        for z in (-38.89,38.89):
            boss = turn([(668,16),(676,17)],24,False,(x,Z+z))
            boolean(die,[boss],'DIFFERENCE')
    r.cut(o,die)
    bevel(1.6,lambda p,d: p.y>712 and hypot(p.x,p.z-Z)>130)
    r.holes(o)
    clean(o.data)


def shoe():
    begin(151)
    # The rear ear carries two extra fixings. Keep shoulders around them.
    pad = [(305,400),(455,400),(460,405),(460,555),
           (455,560),(305,560),(300,555),(300,405)]
    def inset(d):
        return [(x+d*(1 if x<380 else -1),y+d*(1 if y<480 else -1)) for x,y in pad]
    r.swap(o,loft('z',[(11400,inset(2.5)),(11403,pad),(11426,pad),(11430,inset(4))]))
    for hand in (-1,1):
        face = 480+52*hand
        flank = [(75,27),(75,38)]
        if hand<0:
            flank += [(75,124),(70,130),(50,130),(36,125)]
        else:
            flank += [(42,103)]
        flank += [(40*cos(radians(i)),90+40*sin(radians(i))) for i in range(45,91,15)]
        path = [(380+x,11400+z) for x,z in flank]+[(380-x,11400+z) for x,z in flank[-2::-1]]
        ear = loft('y',[(face,path),(face-20*hand,path)])
        r.join(o,ear)
        # The two buttresses die out below the pin's washer.
        rib = [(face+hand*s,11400+z) for s,z in ((-3,27),(9,27),(9,39),(5,66),(-3,71))]
        r.join(o,loft('x',[(369,rib),(391,rib)]))
    clean(o.data)
    bevel(2.4,lambda p,d: p.z>11431 and abs(d.y)<.01 and abs(p.y-480)>30)
    for x,X in ((318,364),(396,442)):
        for y,Y in ((418,459),(501,542)):
            path = rect(x,X,y,Y)
            pocket('z',11400,9,path,9)
    r.holes(o)
    clean(o.data)


def chair():
    begin(162)
    clean(o.data)
    bevel(1.35,lambda p,d: abs((2*p.x-(p.x+p.z-Z))/sqrt(2))>40 or abs(p.y-480)>27)
    for t in (-1,1):
        path = [(t*u,480+y) for u,y in ((15,-21),(36,-21),(36,21),(15,21),(14,0))]
        pocket(diagonal,495,-7,path,5,3,.8)
        pocket(diagonal,475,3.5,[(t*u,480+y) for u,y in
                                ((18,-18),(34,-18),(34,18),(18,18))],4,2,.5)
    r.holes(o)
    clean(o.data)


def plug_body():
    begin('199-A')
    # Three grip grooves run round behind the nose, which lies in its socket and the junction box's wall.
    grip = [(z,rad) for k in range(3) for z,rad in [(14596.6+4.8*k,14.2),(14599+4.8*k,13)]]+[(14611,14.2)]
    r.swap(o,turn([(14588,11.3),(14588,14.2),*grip,(14632,14.2),(14634,12.6),
                   (14634,8.3),(14612,8.3),(14612,11.3)],24,True,(0,-900),'z'))
    clean(o.data)


def contact():
    begin('199-B')
    # Swaged shoulder, relief at the shank and the shallow contact cup.
    r.swap(o,turn([(14600,5.2),(14600,11),(14612,11),(14612,7.1),
                   (14614,8),(14638,8)],24,False,(0,-900),'z'))

    def dish(bm):
        end = next(f for f in bm.faces if len(f.verts)==24 and f.calc_center_median().z<0)
        c = bmesh.ops.poke(bm,faces=[end])['verts'][0]
        c.co.z += .003
    work(o.data,dish)


def collar():
    begin('199-C')
    # Mill a vee in every alternate flat, running out into two untouched bands.
    points,faces = [],[]
    def point(i,z,rho):
        a = i*pi/12
        points.append((rho*cos(a),-900+rho*sin(a),14572+z))
        return len(points)-1
    rings = [[point(i,z,rho) for i in range(24)]
             for z,rho in ((0,11.3),(0,14.2),(16,14.2),(16,11.3))]
    for i in range(24):
        j = (i+1)%24
        for k in (0,2,3):
            a,b = rings[k],rings[(k+1)%4]
            faces.append((a[i],b[i],b[j],a[j]))
    a,b = rings[1:3]
    low = [point(i,3.5,14.2) for i in range(0,24,2)]
    high = [point(i,12.5,14.2) for i in range(0,24,2)]
    for h in range(12):
        i,j,k = 2*h,2*h+1,(2*h+2)%24
        l,L = low[h],low[(h+1)%12]
        u,U = high[h],high[(h+1)%12]
        root,end = point(j,4.3,13),point(j,11.7,13)
        faces.extend([(a[i],a[j],l),(a[j],a[k],L),(l,a[j],L),
                      (l,L,root),(l,root,end,u),(root,L,U,end),(u,end,U),
                      (b[i],u,b[j]),(b[j],U,b[k]),(u,U,b[j])])
    r.swap(o,mesh(points,faces))


def build(number, func, *args):
    if 'only' in sys.argv and str(number) not in sys.argv[sys.argv.index('only')+1:]:
        return
    func(*args)


for number in (152,153):
    build(number,hoop,number)

for number in (157,158):
    build(number,quarter,number)

build(171,hub)
build(170,arm)

build(172,nose_ring)
build(173,sleeve)

build(174,shutter)
build(176,insulator)

build(151,shoe)
build(162,chair)
build('199-A',plug_body)
build('199-B',contact)
build('199-C',collar)

# Keep reruns confined to the named outputs.
bpy.context.preferences.filepaths.save_version = 0
r.finish(budgets={'CH-199-A': 680})
