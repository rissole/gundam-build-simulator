"""Sealed electrics, second tray. Work in mm from the design's box or shaft."""
import sys
from math import sin, cos, pi, hypot
sys.path.insert(0, 'models/chest/src')
from chest import *

r = Run('chest_sealed_b')
r.relieve('749-A', 673, 676, 776, '906-B', '919-J', '879-E', 897)
r.plain(665, 'a display', '-X')
r.plain(661, 'the solder side', '+X')


def begin(obj, number, datum=None):
    global o, p, base, basis
    o, p = obj, r.parts['CH-' + str(number)]
    if datum is None:
        block = p.piece.add[0]
        datum = (Vector(block.lo) + Vector(block.hi)) * .5
    base, basis = Vector(r.local(o, datum)) * 1000, None


# The dies and case edges of the first tray.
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


def split_sides(mesh):
    # Sections with variable-radius flutes make skew quads across the ramps.
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)==4])
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return mesh


def rotate(line, angle):
    c, s = cos(angle), sin(angle)
    return [(c*u-s*v, s*u+c*v) for u,v in line]


def teeth(count, root, crest):
    # Parallel end planes, identical lands on each tooth.
    return [(d*cos(t), d*sin(t)) for i in range(4*count)
            for t in [i*pi/(2*count)] for d in [crest if i%4 in (1,2) else root]]


def tile(obj):
    begin(obj, 665)
    # Parting groove behind the lens. Leave a continuous 1.5 bezel.
    install(case('x',116,116,2,[(-9,0),(-5,0),(-4.5,.8),(-4,0),
                                (2,0),(3,1)],steps=1))
    r.cut(o,bar('x',-11,-8.6,113,113,rad=1,steps=1))
    r.join(o,case('x',44,116,3,[(1,0),(8,0),(9,1)],steps=1))
    for s in (-1,1):
        for y in (33,47):
            rib = [(2,y-2.8),(7.8,y-1.6),(7.8,y+1.6),(2,y+2.8)]
            r.join(o,loft('z',[(z,[(x,s*u) for x,u in rib]) for z in (-51,51)]))
    for z in (-40,-24,-8,8,24,40):
        r.cut(o,bar('x',8.6,11,16,8,0,z))
    paint('BlueGlass',lambda x,y,z: abs(x+8.6)<.02)
    paint('Copper',lambda x,y,z: abs(x-8.6)<.02 and abs(y)<8.1)


def board(obj):
    begin(obj, 661)
    install(bar('x',2,4.5,120,90,rad=3,steps=1))
    # Two banks of ICs, with the power stage under the comb.
    for y,z,w,h in [(-40,17,24,24),(-40,-11,24,20),(31,23,22,14),
                    (31,3,22,14),(31,-17,22,14)]:
        r.join(o,bar('x',-1.4,3,w,h,y,z,1.6,1))
    r.join(o,bar('x',-.4,3,38,44,-5,1))
    for y in range(-20,11,5):
        r.join(o,bar('x',-4.5,.6,2.6,42,y,1))
    for z in (-19,0,19):
        r.join(o,turned('x',[(-4.5,4.1),(-3.8,4.8),(3,4.8)],51,z))
    for s in (-1,1):
        r.join(o,bar('x',-4.5,3,10,12,0,s*39))
        # One connector well leaves 2.6 mm side walls and 3 mm end walls.
        r.cut(o,bar('x',-6,-1,4.8,6,0,s*39))
        r.join(o,bar('x',-3,3,30,6,-30,35*s))
    paint('Frame',lambda x,y,z: x<1.99)
    paint('Steel',lambda x,y,z: x<1.99 and -24.1<y<14.1 and abs(z-1)<22.1)
    paint('Ivory',lambda x,y,z: x<1.99 and abs(z)>31 and y<5.1)


def fan(obj):
    begin(obj, 659)
    install(case('x',80,80,7,[(-13,.7),(-12.3,0),(13,0)],steps=6))
    # Reduce the outlet behind the tips, before the three stator arms.
    r.cut(o,turned('x',[(-15,37.5),(-10.5,33.7),(4.6,33.7),
                         (6.6,30),(14,30)]))
    # Stator spider is recessed from the mounting plane, behind the rotor.
    for i in range(3):
        arm = rotate([(7,-3),(22,-3),(36,2),(36,7),(21,2),(7,2)],2*pi*i/3+.2)
        r.join(o,loft('x',[(7,arm),(11,arm)]))
    r.join(o,turned('x',[(-11,14),(-9.5,15.5),(4,15.5),
                          (4,13),(11.5,13),(11.5,8),(12,7)]))
    # Each blade sweeps aft towards the tip and has pitch across the chord.
    # Loft the pressure and suction skins together, then split twisted quads.
    for i in range(7):
        verts, faces = [], []
        for j,(rad,sweep,width) in enumerate([(13,0,.50),(19,.05,.58),
                                              (26,.20,.66),(32,.42,.71)]):
            for k in range(3):
                angle = i*2*pi/7+sweep+(k-1)*width/2
                for dx in (-2,2):
                    verts.append(local((-8+4.8*k+dx,rad*cos(angle),rad*sin(angle))))
            if j:
                a = j*6
                for u,v in [(0,2),(2,4),(4,5),(5,3),(3,1),(1,0)]:
                    faces.append((a-6+u,a-6+v,a+v,a+u))
        for a in (0,18):
            for k in (a,a+2):
                faces.append((k,k+1,k+3,k+2))
        mesh = bpy.data.meshes.new('impeller die')
        mesh.from_pydata(verts,[],faces)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        r.join(o,split_sides(mesh))
    r.holes(o)


r.shape(665, tile)
r.shape(661, board)
r.shape(659, fan)


def opener(obj):
    global basis
    begin(obj, '885-A', r.parts['CH-885-A'].piece.add[0].rod[0])
    # Brake dust cover, drum, cooling jacket, front bearing and mounting flange.
    # Keep the last 10 mm behind the flange empty at the screw circle.
    install(turned('x',[(1.7,10),(0,12),(0,24),(1.5,25.5),(7,25.5),
                        (7,32),(9,34),(22,34),(22.7,32.8),(23.4,34),
                        (29,34),(29,29),(88,29),(88,34),(94,34),
                        (94,28),(100,28),(100,45.2),(109,45.2),
                        (109,6),(123.3,6),(124,5.3)]))
    # Clock the terminal box halfway between two screw paths. Only the
    # jacket detail turns, leaving the shaft, flange and holes on datum.
    angle = pi/3-.068
    basis = (Vector((1,0,0)),Vector((0,cos(angle),sin(angle))),
             Vector((0,-sin(angle),cos(angle))))
    for j in range(11):
        rib = rotate([(27,-2.7),(34.6,-1.7),(34.6,1.7),(27,2.7)],
                     .65+j*(2*pi-1.3)/10)
        r.join(o,loft('x',[(30,rib),(87,rib)]))
    r.join(o,case('y',32,27,3,[(23,0),(36,0),(36.5,1),(37,0),
                               (41,0),(42,1)],54,0,1))
    r.join(o,bar('y',41,43,21,12,54,0,1.5,1))
    r.join(o,turned('x',[(69,6),(76,6),(76,4),(80,4)],34))
    r.holes(o)
    paint('Steel',lambda x,y,z: x>99.99 or x<1.71 and hypot(y,z)<24.1)


def vane(obj):
    global basis
    part = r.parts['CH-863'].piece
    start, shaft, _, _ = part.add[1].rod
    begin(obj, 863, start)
    w = -Vector(shaft).normalized()
    u = -Vector(part.cut[0].rod[1]).normalized()
    v = w.cross(u).normalized()
    basis = (v.cross(w),v,w)
    # In this frame the casting spans x +/-20, y +/-16, z -0.5 to 45.
    # Carry the whole bracket face through to a thin rear cover.
    install(case('x',32,45.5,2,[(-20,0),(-16,0),(-15.6,.75),
                                (-15.2,0),(-14,.6)],0,22.25,1))
    cheek = [(-16,2),(-13.5,-.5),(11,-.5),(16,4.5),(16,16),
             (11,21),(-2,21),(-6,25),(-6,42),(-9,45),(-14,45),(-16,43)]
    r.join(o,loft('x',[(-16.6,cheek),(14,cheek),(14.5,[(y*.94,22+(z-22)*.96)
                for y,z in cheek]),(15,cheek),(17,cheek)]))
    # Locate bosses on the actual screw axes, including the small inclination.
    for hole in part.cut:
        point = Vector(r.local(o,hole.rod[0]))*1000-base
        y,z = point.dot(v),point.dot(w)
        r.join(o,turned('x',[(-17,6),(20,6)],y,z))
    # Offset can beside the upper lug. The rim clears both screw seats.
    r.join(o,turned('x',[(-17,10.3),(-10,10.3),(-10,9.5),(12,9.5),
                          (12,10.3),(16,10.3),(17,9.3),(17,5),(19,5)],5.4,32.6))
    # Embossed bearing cover on the output end.
    r.join(o,turned('x',[(15,7.8),(18,7.8),(18.7,7.1)],-5.5,10))
    spline = teeth(10,4.5,5)
    r.join(o,loft('z',[(-20.5,spline),(-5,spline),(-5,circle(5.3,n=40)),
                       (1,circle(5.3,n=40))]))
    r.holes(o)
    paint('MotorGreen',lambda x,y,z: x>-13.99 and hypot(y-5.4,z-32.6)<10.35
          and z>21.1 and y>-5.2)


r.shape('885-A', opener)
r.shape(863, vane)


# Both couplings use four poles. The body coordinate increases from the
# mating plane into the plug. The sockets open towards increasing Y or X.
def poles(axis, pitch, floor, tip, radius, a=0, b=0):
    sign = 1 if tip>floor else -1
    for u,v in circle(pitch,a,b,n=4,phase=pi/4):
        r.join(o,turned(axis,[(floor-sign,radius),(tip-sign*.35,radius),
                              (tip,radius-.28)],u,v,n=8))


def notches(axis, lo, hi, root, outer, half):
    for i in range(4):
        slot = rotate([(root,-half),(outer,-half),(outer,half),(root,half)],
                      pi/4+i*pi/2)
        r.cut(o,loft(axis,[(lo,slot),(hi,slot)]))


def intake(obj):
    begin(obj, '906-B')
    # The stepped transverse socket comes to x=-8.5 at y=12.
    # Leave 1.75 mm to it. Keep full stock across both bung seats.
    install(turned('y',[(-20,24.8),(-18.8,26),(-17.7,26),(-17.7,23.8),
                        (-16.6,23.8),(-16.6,26),(16.6,26),(16.6,23),
                        (17.6,23),(17.6,26),(19,26),(20,25),(20,14),
                        (19,13),(19,9),(20,9),(20,6.75),(12,6.75)]))
    notches('y',17.2,22,20,29,5)
    poles('y',4.3,12,15.2,1.6)
    r.holes(o)
    paint('Frame',lambda x,y,z: y>16.61 and hypot(x,z)>8.99
          or -17.69<y<-16.61)


def grip(axis, profile, root, crest):
    # A step onto a smaller round neck at both ends of the eight grooves.
    # Two facets across each high land and a flat bottom to each flute.
    section = [(u*d,v*d) for i,(u,v) in enumerate(circle(1,n=40))
               for d in [root if i%5 in (0,1) else crest]]
    return loft(axis,[(w,section if rad is None else circle(rad,n=40))
                      for w,rad in profile])


def intake_plug(obj):
    start = r.parts['CH-879-E'].piece.add[0].rod[0]
    begin(obj, '879-E', start)
    install(grip('y',[(6.8,7.5),(1,7.5),(0,8.5),(0,19),(.9,20),(5,20),
                       (5,15),(7,15),(7,None),(26,None),(26,15),
                       (28,15),(28,20),(34,20)],16.2,19.9))
    # Register with the panel centre rather than the slightly eccentric cable.
    a = 1514-start[0]*1000
    b = 13673-start[2]*1000
    # The pins stand inside the guard, 0.2 behind the mating plane.
    poles('y',4.3,6.8,.2,1.25,a,b)
    r.holes(o)
    paint('Frame',lambda x,y,z: .99<y<6.81 and hypot(x,z)<7.6
          or 5.01<y<6.99 or 26.01<y<27.99)
    paint('Copper',lambda x,y,z: .19<y<6.79 and hypot(x-a,z-b)<6)


def hatch_socket(obj):
    begin(obj, '919-J')
    # Through the tunnel the two pilot lands and the central support retain
    # full diameter. The locking notches are entirely inside the front land.
    install(turned('x',[(-17.5,13.4),(-16.9,14),(-12,14),(-12,11.5),
                        (-6,11.5),(-6,14),(3,14),(3,11.5),(9,11.5),
                        (9,14),(16.9,14),(17.5,13.4),(17.5,9),(16.5,8),
                        (16.5,7),(17.5,7),(17.5,5.6),(9.5,5.6)]))
    notches('x',11.5,19,10,17,2)
    poles('x',3.5,9.5,12.7,1.4)
    r.holes(o)
    paint('Frame',lambda x,y,z: x>9.01 and hypot(y,z)>6.99 or -11.99<x<-6.01)


def hatch_plug(obj):
    begin(obj, 897, (-.5595,2.015,14.36))
    install(grip('x',[(6.3,6.3),(1,6.3),(0,7.3),(0,13.2),(.8,14),(5,14),
                       (5,10),(7,10),(7,None),(26,None),(26,10),
                       (28,10),(28,12),(31,12),(32,11),(32,7),
                       (34.3,7),(35,6.3)],11,14))
    poles('x',3.5,6.3,.2,1.1)
    paint('Frame',lambda x,y,z: .99<x<6.31 and hypot(y,z)<6.4
          or 5.01<x<6.99 or x>31.99)
    paint('Copper',lambda x,y,z: .19<x<6.29 and hypot(y,z)<5)


r.shape('906-B', intake)
r.shape('879-E', intake_plug)
r.shape('919-J', hatch_socket)
r.shape(897, hatch_plug)


def angle_sensor(obj):
    begin(obj, 771)
    # Both ears and the lid register on the same uninterrupted back plane.
    install(case('x',38,34,3,[(-6,0),(2,0),(2.45,.85),(2.9,0),
                              (5.2,0),(6,.8)],steps=1))
    r.join(o,bar('x',-6,0,16,62,rad=3,steps=3))
    # Keep the side lands full width. Step the blank plate into the lid
    # beside the pinion, 1.3 below the face and 2 above the pocket floor.
    r.cut(o,bar('x',2.7,7,8,23,-10.6,0,1.5,1))
    r.join(o,bar('x',1.9,4.7,5.6,20,-10.6,0,.9,1))
    r.join(o,turned('x',[(5,4),(9,4)]))
    wheel = teeth(16,7.5,8)
    r.join(o,loft('x',[(8,wheel),(18,wheel)]))
    r.cut(o,turned('x',[(16.5,4.5),(20,4.5)]))
    r.holes(o)
    paint('Bronze',lambda x,y,z: x>7.99)
    paint('Frame',lambda x,y,z: 2.01<x<2.89 or 6.01<x<7.99)


def button(obj):
    begin(obj, 776)
    install(case('y',16,14,1,[(-7,.4),(-6.6,0),(-3,0),(-2.5,1.1),
                               (2.8,1.1),(3.3,0),(6.4,0),(7,.6)],steps=1))
    # Opposite the push cap, a moulded well between the grip halves.
    r.cut(o,bar('y',-9,-4.8,8,8))
    for x in (-2.6,0,2.6):
        r.join(o,bar('y',-7,-4,1.5,5,x))
    r.join(o,turned('y',[(6,2.5),(9,2.5),(9.5,2)]))
    green = o.data.polygons[0].material_index
    paint('Red',lambda x,y,z: y>7.01)
    paint('Copper',lambda x,y,z: -7.01<y<-4.81 and abs(x)<3.4 and abs(z)<2.6)
    # A concave face around the well can have its centre on a terminal.
    # Only the three terminal footprints can carry copper at the back.
    for face in o.data.polygons:
        points = [o.data.vertices[i].co*1000-base for i in face.vertices]
        if all(v.y < -4.81 for v in points) and not any(
                all(abs(v.x-x)<.76 and abs(v.z)<2.51 for v in points)
                for x in (-2.6,0,2.6)):
            face.material_index = green


def valve(obj):
    begin(obj, 638)
    # The last two millimetres (+X) are the spring tube seat.
    install(turned('x',[(-10,3.3),(-9.3,4),(-7,2.8),
                        (7,2.8),(7,5),(10,5)]))
    # Each pair of adjacent teeth shares a single valley vertex.
    knurl = [(u*d,v*d) for i,(u,v) in enumerate(circle(1,n=72))
             for d in [4.15 if i%3==0 else 4.95]]
    r.join(o,loft('x',[(-9,knurl),(-2.6,knurl)]))
    r.join(o,turned('x',[(2.5,5),(6.5,5)],n=6))
    paint('Bronze',lambda x,y,z: x>-1.99)


def screen_socket(obj):
    begin(obj, 673)
    # Mouth faces the screen cable or the back of the bridge. Full pilot
    # diameters at the two ends, nut flats between the lands.
    install(turned('x',[(-14.5,4.7),(-22.5,4.7),(-22.5,8.6),(-22.1,9),
                        (-16,9),(-16,7),(-6,7),(-6,9),(2,9),(2,7.1),
                        (9,7.1),(9,9),(15,9),(15,7.4),(18,7.4),(18,9),
                        (22.5,9),(22.5,6.5),(21.4,6.5),(21.4,4),(22.5,4)]))
    r.join(o,turned('x',[(-15,8.4),(-14.4,9),(-7.6,9),(-7,8.4)],n=6))
    poles('x',2.85,-14.5,-21.95,1.12)
    paint('Frame',lambda x,y,z: 2.01<x<8.99 or 15.01<x<17.99 or
          -22.49<x<-14.49 and hypot(y,z)<4.8)
    paint('Copper',lambda x,y,z: -22<x<-14.51 and hypot(y,z)<4.05 or
          x>21.41 and hypot(y,z)<4.1)


def bridge(obj):
    begin(obj, 676)
    # The rail touches x=5. Leave a 3 mm continuous sole at both thumb cuts.
    def section(z, blade=0, corner=0):
        y = 20-corner
        x = -5+blade
        return z,[(5,-y),(5,y),(x+1,y),(x,y-1),(x,-y+1),(x+1,-y)]
    install(loft('z',[section(-41,1.5,2),section(-39,1.5),section(-23,1.5),
                      section(-21.5),section(21.5),section(23,1.5),
                      section(39,1.5),section(41,1.5,2)]))
    for s in (-1,1):
        waist = [(22,-20),(16.5,-10),(16.5,10),(22,20)]
        r.cut(o,loft('x',[(x,[(s*y,z) for y,z in waist]) for x in (-7,2)]))
    for z in (-6,0,6):
        r.cut(o,bar('x',-7,-3.2,24,2.6,0,z,1,1))
    paint('Copper',lambda x,y,z: abs(z)>22.99)


def suit_socket(obj):
    begin(obj, '749-A')
    # A saddle for the seat hoop above the square foot. The design bore
    # cuts this last, together with the M6 fixing through the base.
    install(case('z',40,36,2.5,[(-14,.7),(-13.3,0),(-9,0),(-8.5,1),
                                (-8,0),(13,0),(14,1)],steps=1))
    for side in (-1,1):
        r.cut(o,bar('x',side*16,side*22,25,13,0,2,2,2))
    r.join(o,turned('y',[(16,9.5),(21,9.5),(21,8.1),(24,8.1),(24,9.5),
                          (31.4,9.5),(32,8.9),(32,6.5),(31.4,5.9),(20,5.9)],0,-4))
    # J-shaped openings through opposite sides of the bayonet sleeve.
    for s in (-1,1):
        path = [(26,-5.6),(34,-5.6),(34,-2.4),(29,-2.4),(29,.6),(26,.6)]
        r.cut(o,loft('x',[(s*4,path),(s*12,path)]))
    poles('y',3.6,20,28.5,1.3,0,-4)
    r.holes(o)
    paint('Frame',lambda x,y,z: 20.01<y<31.39 and hypot(x,z+4)<6.01
          or -8.99<z<-8.01 and (abs(x)>18 or abs(y)>16))
    paint('Copper',lambda x,y,z: 20.01<y<28.51 and hypot(x,z+4)<5)


r.shape(771, angle_sensor)
r.shape(776, button)
r.shape(638, valve)
r.shape(673, screen_socket)
r.shape(676, bridge)
r.shape('749-A', suit_socket)


def inclined(obj, number, index):
    global basis
    start, direction, _, _ = r.parts['CH-'+number].piece.add[index].rod
    begin(obj, number, start)
    u = Vector((1,0,0))
    v = Vector(direction).normalized()
    basis = (u,v,u.cross(v))


def shut_switch(obj):
    inclined(obj, '894-A', 1)
    # Offset of the actuator below the centre of the 36 x 26 case.
    block = p.piece.add[0]
    centre = Vector(r.local(o,(Vector(block.lo)+Vector(block.hi))*.5))*1000-base
    y,z = centre.dot(basis[1]), centre.dot(basis[2])
    install(case('y',30,26,2.5,[(y-18,1),(y-17,0),(y-12,0),
                  (y-11.5,1),(y-11,0),(y+12,0),(y+13,1.5),
                  (y+17,1.5),(y+18,2.5)],0,z,1))
    for side in (-1,1):
        r.cut(o,bar('x',side*12,side*17,16,13,y,z,1.5,1))
    # The rear face around the wire stays at the case datum.
    r.cut(o,bar('y',y+16,y+20,18,6,0,z-5,1,1))
    # Carry the full 4 mm guide radius through the back plate to the case.
    r.join(o,turned('y',[(3,3.5),(3.5,4),(y-16,4)]))
    # Roller flush with the end of the fork. Its rear arc bites into the stem.
    r.join(o,turned('x',[(-3.35,1.8),(-2.95,2.2),(2.95,2.2),(3.35,1.8)],2.2,0))
    paint('Steel',lambda x,y,z: y<2.99 or y<4.41 and abs(x)>2.65 and
          hypot(y-2.2,z)<2.23)


def shut_lamp(obj):
    inclined(obj, '894-B', 0)
    # Wire enters the wide rear land. The smaller end faces out of the panel.
    profile = [(0,8),(.8,9),(0,10),(0,11.5),(.5,12),(8,12),(9,11),
               (9,8),(10,8)]
    for i in range(6):
        a = 10+i
        profile.extend([(a+.32,7.6),(a+.64,8),(a+1,8)])
    profile.extend([(21,8),(21,12),(22.6,12),(23.2,11.4),(23.2,8),
                    (28.5,8),(29.2,7.3),(29.2,6.7)])
    # Spherical cap of height 3.8 on a 13.4 mm seat.
    radius = (6.7**2+3.8**2)/7.6
    for t in (.86,.68,.50,.32,.14):
        profile.append((33-radius*(1-cos(t)),radius*sin(t)))
    install(turned('y',profile))
    r.join(o,turned('y',[(16.3,11.2),(16.9,11.9),(21.6,11.9)],n=6,phase=pi/6))
    paint('Steel',lambda x,y,z: 16.29<y<29.21 or y<.81 and hypot(x,z)<9.05)
    paint('Ivory',lambda x,y,z: y>29.21)


r.shape('894-A', shut_switch)
r.shape('894-B', shut_lamp)

r.finish(budgets={'CH-665': 400, 'CH-659': 1700, 'CH-885-A': 1950, 'CH-863': 1600, 'CH-771': 1150, 'CH-638': 800, 'CH-673': 1850, 'CH-749-A': 1550, 'CH-906-B': 2100, 'CH-879-E': 1750, 'CH-919-J': 1600, 'CH-897': 1950, 'CH-894-A': 900, 'CH-894-B': 2150})
