"""Sealed electrics. Dimensions below are millimetres in each part's own frame."""
import sys
from math import sin, cos, pi, hypot
sys.path.insert(0, 'models/chest/src')
from chest import *

r = Run('chest_sealed_a')
r.relieve(198, 478, 585, 582, 584, 586, 830)
r.as_drawn('198-B', 'a plain magnet')


def begin(number, offset=(0, 0, 0)):
    global o, p, base, basis
    name = 'CH-' + str(number)
    o, p = r[name], r.parts[name]
    base, basis = Vector(offset), None


def axial():
    # The sensor and motor connector follow inclined axes in the design.
    global base, basis
    start, direction, _, _ = p.piece.add[0].rod
    base = Vector(r.local(o, start)) * 1000
    w = Vector(direction)
    u = Vector((0, 1, 0)).cross(w).normalized()
    basis = (u, w.cross(u), w)


def local(xyz):
    if basis:
        xyz = sum((d * a for d, a in zip(basis, xyz)), Vector())
    return (base + Vector(xyz)) * .001


def paint(finish, where):
    def select(at, normal):
        v = Vector(r.local(o, at)) * 1000 - base
        return where(*(d.dot(v) for d in basis)) if basis else where(*v)
    r.paint(o, 'K.' + finish, select)


def loft(axis, sections):
    verts, faces = [], []
    for w, line in sections:
        j = len(verts)
        if j:
            assert n == len(line)
        n = len(line)
        for i, (a, b) in enumerate(line):
            xyz = [a, b]
            xyz.insert('xyz'.index(axis), w)
            verts.append(local(xyz))
            if j:
                h = (i+1) % n
                faces.append((j-n+i, j-n+h, j+h, j+i))
    faces.extend([list(range(n)), list(range(j, j+n))])
    mesh = bpy.data.meshes.new('die')
    mesh.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return mesh


def circle(rad, a=0, b=0, n=24, phase=0):
    return [(a+rad*cos(2*pi*i/n+phase), b+rad*sin(2*pi*i/n+phase)) for i in range(n)]


def turned(axis, profile, a=0, b=0, n=24, phase=0):
    return loft(axis, [(w, circle(rad, a, b, n, phase)) for w, rad in profile])


def rect(width, height, radius=0, a=0, b=0, steps=2):
    if not radius:
        return [(a+i*width/2, b+j*height/2) for i,j in [(1,1),(-1,1),(-1,-1),(1,-1)]]
    line = []
    for k, (i,j) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        for t in range(steps+1):
            angle = (k+t/steps)*pi/2
            line.append((a+i*(width/2-radius)+radius*cos(angle),
                         b+j*(height/2-radius)+radius*sin(angle)))
    return line


def case(axis, width, height, radius, levels, a=0, b=0, steps=2):
    return loft(axis, [(w, rect(width-2*d, height-2*d, max(.25,radius-d), a,b,steps))
                       for w,d in levels])


def bar(axis, lo, hi, width, height, a=0, b=0, rad=0, steps=2):
    outline = rect(width, height, rad, a, b, steps)
    return loft(axis, [(lo, outline), (hi, outline)])


def install(body, *tools):
    r.swap(o, body)
    if tools:
        r.join(o, *tools)


def motor():
    begin(421, (0,-8.5,0))
    # The rear bolt circle runs almost to the OD. Keep full stock there.
    rear = turned('x', [(-60.5,5.2),(-59.7,6),(-48.5,6),(-48.5,14),(-51.5,15),(-51.5,35),(-36,35),(-36,28.5),
                        (11.5,28.5),(11.5,35),(23.5,35),(23.5,6),(60.5,6)])
    # Long cooling webs with tapered roots. Leave a gap for the junction box.
    install(rear)
    for j in range(8):
        angle = pi*(1/3+j*4/21)
        rib = [(v*cos(angle)-w*sin(angle),v*sin(angle)+w*cos(angle))
               for v,w in [(27,-2.7),(34,-1.7),(34,1.7),(27,2.7)]]
        r.join(o, loft('x', [(-39,rib),(12,rib)]))
    cap = case('y',26,26,3,[(24,0),(46,0),(46.4,1),(46.8,0),(52,1.5)],-23.5,0,1)
    r.join(o,cap)
    r.cut(o,bar('x',-34,-13,10,4,39,13))
    r.join(o,bar('x',-30,-17,6,2,39,11.5))
    r.holes(o)
    paint('Steel', lambda x,y,z: x>=11.49 or x<=-51.49 or (x<-37 and hypot(y,z)<33 and x<-38.1))


def breaker():
    begin(184)
    # Two catches straddle the rail. The terminal ledge at the top stays full size.
    install(case('y',75,111.5,4,[(-34.3,1.5),(-32.8,0),(-26,0),(-24,2.5),
                (5,2.5),(7,0),(7.4,1),(7.8,0),(14.7,0),(16.2,1.5)],0,-.05,1))
    for v in o.data.vertices:
        if v.co.z>.049:
            v.co.x = (.036 if v.co.z>.052 else .0375) * (1 if v.co.x>0 else -1)
            v.co.z = .0557 if v.co.z>.052 else .0517
    o.data.update()
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if any(v.co.z>.048 for v in f.verts)])
    bm.to_mesh(o.data)
    bm.free()

    for sign in [-1,1]:
        for y in [-17,-6]:
            r.join(o,bar('x',sign*33,sign*37.5,3.5,82,y,-1))
        claw = [(-33,17),(-39,17),(-39,22),(-34,27),(-33,27)]
        r.join(o,loft('x',[(x,[(y,sign*z-.8) for y,z in claw]) for x in [-24,24]]))
    r.join(o,case('y',40,51,5,[(10,0),(18,0),(19.5,1.5)],0,16,1))
    r.join(o,case('y',26,36,3,[(17,0),(22,0),(23.5,1.5)],0,16,1))
    paddle = [(22,0),(27,0),(34.2,31),(33,34),(22,34)]
    r.join(o,loft('x',[(-11,paddle),(11,paddle)]))
    r.join(o,bar('y',30,34.3,13,4,0,25),bar('y',15,18,36,12,0,-28))
    r.holes(o)
    paint('Frame', lambda x,y,z: y>18.51 or y<-34.31)
    paint('Ochre', lambda x,y,z: y>23.51 and abs(x)<11.1)
    paint('MotorGreen', lambda x,y,z: y>32 and abs(x)<7 and 22.9<z<27.1)


def panel():
    begin(522)
    # Real thread for the ring nut and through the bracket: shallower where those two bear. A collar with a hexagon to hold it by.
    line = [(-44,28.2)]
    for k in range(11):
        x = -42.4+3*k
        d = 1.1 if x<-26 else .5
        line += [(x,30),(x+.5,30),(x+1.75,30-d)]
    line += [(-9.4,30),(-9,30),(-9,40),(-4.6,40),(-4,39.2),(-4,33)]
    line += [(1,33),(1.6,35.2),(38,36),(39,34.4),(44,32),(44,27),(43,26),(2,26),(2,4)]
    install(turned('x',line))
    r.join(o,loft('x',[(-5,circle(38.8,n=6)),(.2,circle(38.8,n=6)),(1,circle(37.6,n=6))]))
    for k in range(4):
        angle = pi*(1/4+k/2)
        r.join(o,turned('x',[(0,3.6),(9.4,3.6),(10.8,2.2)],14*cos(angle),14*sin(angle),10))
    r.join(o,bar('x',1,10,4,4,0,23.5))
    paint('Frame',lambda x,y,z: 1.05<x<38.01 or (x<2.2 and x>1.9) or (x>1.05 and hypot(y,z)<26.2))
    paint('Copper',lambda x,y,z: 2.01<x<11 and hypot(y,z)<19)


def instrument(number):
    begin(number)
    # Common draw mould. The two counterbores continue through the cover.
    install(case('y',74,96,5,[(-49,1.5),(-47.5,0),(-40,0),(-39.6,1.4),
                (-39.2,0),(-35,2),(55,2),(61,0)],steps=1))
    for sign in [-1,1]:
        for z in [-14,14]:
            r.join(o,bar('x',sign*34,sign*37,65,8,9,z))
    r.join(o,bar('z',45,48,38,28,0,7,3,1))
    if number == 179:
        r.join(o,turned('y',[(-48,25),(-53.5,24),(-53.5,17.5)]))
        key = [(-7,-16),(7,-16),(7,4),(11,7),(11,14),(8,17),
               (-8,17),(-11,14),(-11,7),(-7,4)]
        r.join(o,loft('y',[(-52,key),(-61,key),(-62.5,[(x*.85,z*.9) for x,z in key])]))
    else:
        r.join(o,turned('y',[(-48,25),(-54.5,24),(-54.5,20),(-59,16),(-62,7)]))
    r.holes(o)
    if number == 179:
        paint('Frame',lambda x,y,z: y>-39.6 or y<-49.01 or hypot(x,abs(z)-36)<7)
        paint('Red',lambda x,y,z: y<-52.1 and abs(x)<11.1 and abs(z)<17.1 and y<-53.51)
    else:
        paint('Steel', lambda x,y,z: y<-49.01)
        paint('Ivory', lambda x,y,z: y<-54.51)



def split_sides(mesh):
    # Sections with variable-radius flutes make skew quads across the ramps.
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)==4])
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return mesh


def clip():
    begin(195)
    # Taper the flexures outward into rolled tips. Don't narrow the wire path.
    install(turned('y',[(-21.5,14),(-16,14),(-12,12.3),(1,12.3)]))
    for s in (-1,1):
        outline = [(12.5,-21.5),(16.5,-21.5),(16.5,-16),(15,-12),(15,3),
                   (16.5,18.5),(16,21),(14.8,21.5),(13.6,21),
                   (12.5,18),(12.5,4),(13,-12),(12.5,-16)]
        r.join(o,loft('z',[(z,[(x*s,y) for x,y in outline]) for z in (-6,6)]))


def comb():
    begin(196)
    # A saddle with two hooks above the trough and a relieved bridge to the foot.
    line = [(-55,-12),(-53,-14),(52,-14),(55,-11),(55,8),(54,10),(51,12),
            (36,12),(31,8),(28,3),(23,1),(3,1),(-3,4),(-7,11),(-11,12),
            (-14.5,12),(-15,14),(-41,14),(-44,12),(-52,12),(-54,11),(-55,8)]
    install(loft('y',[(y,line) for y in [-12,12]]))
    r.holes(o)
    # Shallow steel insert in the wider landing foot.
    r.cut(o,turned('z',[(10,10),(15,10)],43,0))
    r.join(o,turned('z',[(9,9),(11.5,9),(12,8.5)],43,0))
    for side in (-1,1):
        r.cut(o,bar('y',side*8,side*13,39,7,12,-6,3))
    paint('Steel',lambda x,y,z: z>10.01 and hypot(x-43,y)<9.1)


def magnet():
    begin('198-B')
    install(turned('z',[(-4,13.5),(-3.5,14),(3.5,14),(4,13.5)]))


def power():
    begin(198)
    # Preserve both ends of the sleeve. Interrupted hand grips between lands.
    lip = circle(49.5,n=28)
    flutes = [((.905 if i%4 in (1,2) else 1)*x,
               (.905 if i%4 in (1,2) else 1)*z) for i,(x,z) in enumerate(lip)]
    install(split_sides(loft('y',[(-37.5,circle(42,n=28)),(-39,lip),(-21,lip),
                  (-17,flutes),(17,flutes),(21,lip),(37.5,lip)])))
    r.join(o,turned('y',[(36,19.5),(42,19.5)],0,-25,n=6))
    r.holes(o)
    paint('Frame',lambda x,y,z: y<-37.49 or y>-28.99 or hypot(x,z)>39)
    paint('Copper',lambda x,y,z: -37.49<y<-29.4 and hypot(x,z)<38 and
          (abs(x)>8 or z>17 or z<8))


def sensor():
    begin(823)
    axial()
    # The pilot runs into a saw thread. A 0.65 mm leading flank rises
    # 1 mm to a flat a third of a pitch wide. Run the last crest right
    # up to the hex so the nut bears on the full OD from 62.65 to 72.
    nose = [(0,4.5),(4,4.5)]
    pitch = 9.6
    for i in range(7):
        root = 4.4+i*pitch
        crest = root+.65
        nose.extend([(root,4),(crest,5),(crest+pitch/3 if i<6 else 72,5)])

    # Four points round each wrench corner, centred on the matching four
    # samples of the shaft. The flats meet the shoulder at the last crest.
    flats = [(25*cos(a)+3*cos(a+b),25*sin(a)+3*sin(a+b))
             for a in (k*pi/3 for k in range(6))
             for b in (-pi/6,-pi/18,pi/18,pi/6)]
    can = [(81,28),(96,28),(97,26.5),(98,28),(104,28),(104,6),(110,5)]
    def rings(line):
        return [(z,circle(rad,phase=-pi/8)) for z,rad in line]
    install(split_sides(loft('z',rings(nose)+[(72,flats),(80,flats)]+rings(can))))
    # Each ring is a complete set of 24 vertices, including the root
    # and both edges of each crest. Keep the flanks smooth around the axis.
    for edge in o.data.edges:
        a,b = edge.vertices
        edge.use_edge_sharp = a//24 == b//24
    paint('Steel', lambda x,y,z:z<71.99)
    paint('Frame',lambda x,y,z: z>104.01 or 96.01<z<97.99)


def motor_plug():
    begin(839)
    axial()
    # Leave the two opposite lands wide enough for the spring windows.
    # A common polar grid gives all six flutes a square stop at 49.
    def section(radius, fluted=False):
        line = []
        for k in range(8):
            for deg in (-17,-10,-7,7,10,17):
                a = (45*k+deg)*pi/180
                rad = radius*.85 if fluted and k%4 != 2 and abs(deg)==7 else radius
                line.append((rad*cos(a),rad*sin(a)))
        return line
    levels = [(0,19),(1,20),(49,20),(49,15.5),(52,15.5),(52,20),
              (71,20),(71,29),(72,30),(78,30),(79,29)]
    install(loft('z',[(z,section(rad,i<3)) for i,(z,rad) in enumerate(levels)]))

    # Each tongue springs from the flange end of a blind pocket. The ramp
    # faces the insertion end and even the hook stays inside radius 20.
    for s in (-1,1):
        r.cut(o,bar('y',s*10,s*23,12,36,0,27))
        spring = [(13.5,12),(16,12),(19.5,19),(19.5,22),(16.5,22),
                  (16.5,41),(18,46),(13.5,46)]
        r.join(o,loft('x',[(x,[(s*y,z) for y,z in spring]) for x in (-4,4)]))

    # Three radial contact shoes share the face of the insulated plug.
    for j in range(3):
        angle = j*2*pi/3
        shoe = [(rad*cos(angle+i*pi/12),rad*sin(angle+i*pi/12))
                for rad,i in [(14,-1.5),(14,-.5),(14,.5),(14,1.5),(6,1.5),(6,-1.5)]]
        r.join(o,loft('z',[(-1.2,shoe),(1,shoe)]))
    paint('Frame',lambda x,y,z: 49.01<z<70.99 or
          (9.01<z<44.99 and abs(x)<5.99 and 9.99<abs(y)<10.01))
    paint('Copper',lambda x,y,z:z<-.01)
    for edge in o.data.edges:
        a,b = (o.data.vertices[i].co for i in edge.vertices)
        # Break the rims and the longitudinal corners of the flutes and hooks.
        if abs(basis[2].dot(b-a)) < 1e-6 or min(basis[2].dot(v-base*.001) for v in (a,b)) < .0489:
            edge.use_edge_sharp = True


def junction_box():
    # Work from the low corner of the casting. The plate is at x=0,
    # the cable at x=120, and the lug continues past the front at y=79.
    begin(830,Vector(r.local(r['CH-830'],(1.765,-.274,14.5475))) * 1000)

    def outline(edge, seam):
        # Stop the lid groove at the mounting flange. Keep its back flat
        # and the full 8 mm thickness round both screws.
        d = edge+seam
        return [(edge,3+seam),(3,d),(117,d),(120-d,3),(120-d,76),
                (117,79-d),(10,79-d),(8-edge,81-seam),(8-edge,117),
                (6,119-edge),(2,119-edge),(edge,117)]
    levels = [(0,1.5,0),(1.5,0,0),(103,0,0),(104,0,1.4),
              (105,0,0),(113.5,0,0),(115,1.5,0)]
    install(loft('z',[(z,outline(edge,seam)) for z,edge,seam in levels]))

    def field(axis, face, depth, u,U,v,V, steps=1):
        # Continue the draft out through the skin. The bounds are the
        # opening at the face, and the floor is inset 3 on each side.
        def line(d):
            return rect(U-u-2*d,V-v-2*d,6-d,(U+u)/2,(V+v)/2,steps)
        r.cut(o,loft(axis,[(face-depth/2,line(-1.5)),(face+depth,line(3))]))

    field('x',0,2.5,11,68,11,93,2)
    field('y',0,3,20,72,11,96,2)
    field('y',79,-4,20,78,11,49,2)
    field('y',79,-4,20,109,59,96,2)
    for z,Z in [(11,46),(69,96)]:
        field('x',120,-3,10,69,z,Z)
    for z,d in [(0,3),(115,-3)]:
        field('z',z,d,19,109,11,68)

    # Sink the webs around the glands so their crowns bear on the
    # original planes. Nothing projects into the leads' approach paths.
    field('y',0,3,75,113,11,45)
    for x in (84.5,99.5):
        r.join(o,turned('y',[(0,6),(4,6)],x,28))
    field('y',79,-3,82,112,11,45)
    r.join(o,turned('y',[(75,10),(79,10)],96,27))
    r.holes(o)
    for edge in o.data.edges:
        edge.use_edge_sharp = True


def arm_plug():
    begin(849)
    # All 24 teeth span 15 degrees, from R37 to R38. Scale the entire
    # outline for a 1 mm break at each peak so each bevel is one planar
    # quad, with no diagonal for the wear pass to pick out.
    def ring(rad):
        return circle(rad,n=48)
    grip = [((38-i%2)*u,(38-i%2)*v) for i,(u,v) in enumerate(ring(1))]
    rim = [(x*37/38,z*37/38) for x,z in grip]
    install(loft('y',[(-31.5,ring(27)),(-6.5,ring(27)),
              (-6.5,rim),(-5.5,grip),(.5,grip),(1.5,rim),
              (1.5,ring(27)),(31.5,ring(30)),(31.5,ring(20)),(1.5,ring(20))]))
    # The pins now reach 9.25 mm in from the R20 wall, with 2.75 mm
    # clear behind them. The key sits between the two highest pins.
    for k in range(5):
        a = (k*2+1.5)*pi/5
        r.join(o,turned('y',[(0,3.25),(18,3.25),(19,2.25)],
                        14*cos(a),14*sin(a)))
    r.join(o,bar('y',0,21,6,6,0,18))
    paint('Frame',lambda x,y,z: y>1.49 and hypot(x,z)<20.1)
    paint('Copper',lambda x,y,z: y<-6.51 or
          (1.51<y<19.01 and hypot(x,z)<17.5 and z<14.8))
    for edge in o.data.edges:
        a,b = (o.data.vertices[i].co for i in edge.vertices)
        if abs(a.y-b.y)<1e-6 or min(hypot(v.x,v.z) for v in (a,b))>.035:
            edge.use_edge_sharp = True


def brake():
    begin(425)
    # Leave full-radius lugs around the through bolts. The coil faces the rotor.
    outline = [(x*(1 if i%8 in (0,1,7) else .86),z*(1 if i%8 in (0,1,7) else .86))
               for i,(x,z) in enumerate(circle(34.5))]
    install(loft('x',[(-16.8,circle(12)),(-14.2,circle(13)),(-14.2,circle(21)),
                       (-16.8,circle(22)),(-16.8,outline),(16.7,outline)]))
    r.holes(o)
    paint('Copper',lambda x,y,z: -14.3<x<-14.1 and 12<hypot(y,z)<22)


def battery():
    begin(462)
    install(case('z',120,62,5,[(-39.5,1.5),(-38,0),(-32,0),(-29,3),(17,3),
            (20,0),(22,0),(22.4,1.4),(22.8,0),(29,0),(30.5,1.5)],steps=1))
    for side in (-1,1):
        for x in [-45,-30,-15,0,15,30,45]:
            r.join(o,bar('y',side*27,side*31,4,45,x,-6))
        r.join(o,bar('x',side*55,side*60,42,7,0,12))
        r.join(o,turned('z',[(29,10),(33.5,9),(33.5,4.78),(39.5,4.78)],side*40,-1))
    r.join(o,bar('z',29,32,45,23,0,0,3,1))
    paint('Copper',lambda x,y,z:z>33.51)
    paint('Frame',lambda x,y,z:30.51<z<33.51 and abs(x)>26 or 22.01<z<22.79)


def drive():
    begin(465,(0,4,0))
    install(case('z',105,60,4,[(-31.2,1.5),(-29.7,0),(15,0),(15.4,1),(15.8,0),
                (21,0),(22.5,1.5)],steps=1))
    for y in [-20,-10,0,10,20]:
        r.join(o,bar('y',y-1.8,y+1.8,87,11,0,25))
    r.join(o,turned('y',[(-38,12),(-34,12),(-34,14),(-29,14)],0,1.3))
    r.join(o,bar('y',29,32,43,22,0,-7))
    paint('Frame',lambda x,y,z:y<-30.01 or 15.01<z<15.79)


def pedal():
    begin(478,(0,.05,12.5))
    # Face the player across the thin dimension, with the tail below the flange.
    install(case('y',36,50,3,[(-7.25,1),(-6.25,0),(-3,0),(5.75,0),(7.25,1.5)],steps=1))
    r.join(o,turned('z',[(-50,6),(-42,6),(-40,4.8),(-23,6)],0,-.25))
    r.cut(o,bar('y',-9,2,19,22,0,3,3,1))
    r.join(o,turned('y',[(-4,3),(3,3)],0,3))
    r.cut(o,bar('y',5.5,9,15,4,0,-15))
    paint('Frame',lambda x,y,z: -7.24<y<2.01 and abs(x)<12.51 and -11.01<z<17.01)
    paint('Copper',lambda x,y,z: -4.01<y<1.99 and hypot(x,z-3)<3.01)


def suit():
    begin(586)
    install(turned('x',[(-15,30),(-5,30),(-5,12),(5,10.95),(15,12)]))
    r.cut(o,bar('x',-16,-6.9,33,29,0,0,6,1))
    for s in (-1,1):
        r.cut(o,bar('x',-16,-11,10,7,s*28,0))
    r.join(o,turned('x',[(-13,4),(-6,4)]))
    paint('Frame',lambda x,y,z: -14.99<x<-6.89 and hypot(y,z)<20)
    paint('Frame',lambda x,y,z: -4.99<x<14.99)
    paint('Copper',lambda x,y,z: -13.5<x<-6.91 and hypot(y,z)<4.1)


def window():
    begin(584)
    # The spigot is offset. Sink the socket into the centre of the thin disc.
    install(turned('x',[(7,22),(15,22),(15,45),(5,45)]))
    r.join(o,turned('x',[(-15,12),(6,12)],25,-20))
    r.cut(o,bar('x',-8,-4,4,6,25,-32))
    for j in range(3):
        # Three curved wipers follow the ring. Break the circuit between sectors.
        arc = [(rad*cos((8*j+i)*pi/12),rad*sin((8*j+i)*pi/12))
               for rad,indices in [(16,range(-2,3)),(8,(2,.66,-.66,-2))] for i in indices]
        r.join(o,loft('x',[(6,arc),(13,arc)]))
    paint('Frame',lambda x,y,z: 6.99<x<14.99 and hypot(y,z)<22.1)
    paint('Copper',lambda x,y,z: 7.01<x<13.01 and hypot(y,z)<17)


def fan():
    begin(532)
    install(turned('y',[(-25.5,22),(-20,22),(-19,20),(-18,22),
                         (4.5,22),(6.5,20),(6.5,3),(25.5,3)]))
    for s in (-1,1):
        r.cut(o,bar('z',17,24,4,14,7*s,-7))
    paint('Steel',lambda x,y,z: y>6.51)
    paint('Frame',lambda x,y,z: -19.99<y<-18.01 or (17<=z<21 and abs(x)<9.01 and -14.01<y<.01))


def door():
    begin(585)
    install(turned('y',[(-24.7,20),(-10.7,20),
                        (-10.7,12),(7,10.5),(10,12),(24.8,12)]))
    r.cut(o,bar('y',-26,-16,22,18,0,0,4,1))
    r.join(o,turned('y',[(-22,4),(-15,4)]))
    paint('Frame',lambda x,y,z: -10.69<y<10 or (-24.69<y<-15.99 and hypot(x,z)<13))
    paint('Copper',lambda x,y,z:-22.01<y<-16.01 and hypot(x,z)<4.01)


def light():
    begin(542)
    install(turned('z',[(-5,5),(-4.6,11),(-3.5,16),(-2,17),(-2.8,19),
                         (-2,21.3),(-1.3,22),(5,22)]))
    paint('Steel',lambda x,y,z:z>-1.4 or hypot(x,y)>19)


def stick():
    begin(582,(.05,0,.05))
    install(case('x',40,34.5,3,[(-9.25,1),(-8.25,0),(-1,0),(0,1.1),
                        (2,1.1),(3,0),(8.25,0),(9.25,1)],steps=1))
    r.cut(o,bar('x',-11,1,25,18,0,0,4))
    for y in [-7,7]:
        r.join(o,turned('x',[(-6,3),(2,3)],y))
    paint('Frame',lambda x,y,z: -9.24<x<1.01 and abs(y)<14.51 and abs(z)<10.51)
    paint('Copper',lambda x,y,z: -6.01<x<.99 and hypot(abs(y)-7,z)<3.01)

if __name__ == '__main__':
    motor()
    breaker()
    panel()
    instrument(179)
    instrument(180)
    clip()
    comb()
    magnet()
    power()
    sensor()
    motor_plug()
    junction_box()
    arm_plug()
    brake()
    battery()
    drive()
    pedal()
    suit()
    window()
    fan()
    door()
    light()
    stick()
    bpy.context.preferences.filepaths.save_version = 0
    r.finish(budgets={'CH-198': 760, 'CH-522': 2700, 'CH-421': 1300,
                      'CH-823': 1600, 'CH-830': 1200, 'CH-839': 1600, 'CH-849': 1800})
