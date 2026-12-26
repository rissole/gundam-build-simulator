import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from math import pi, sin, cos, tan, atan2, acos, hypot, radians
r = Run('chest_wheels')
r.as_drawn(413, 'a tyre with its grooves')
r.as_drawn(420, 'the moulded star of a coupling')
r.as_drawn(434, 'a ground axle with its shoulder')
r.relieve(401, 418, 423, 427, 435, 436, 451)

# All profiles below are dimensioned in robot millimetres.
def begin(n):
    global o
    o = r['CH-'+str(n)]


def mesh(points, faces):
    m = bpy.data.meshes.new('die')
    m.from_pydata([r.local(o, tuple(v/1000 for v in p)) for p in points], [], faces)
    bm = bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(m)
    bm.free()
    return m


def loft(axis, sections, closed=False):
    verts, faces = [], []
    n = len(sections[0][1])
    for w, line in sections:
        assert len(line) == n
        for p in line:
            a = list(p)
            a.insert('xyz'.index(axis), w)
            verts.append(a)
    size = len(verts)
    for j in range(0 if closed else n, size, n):
        for i in range(n):
            h = (i+1)%n
            faces.append(((j-n+i)%size, (j-n+h)%size, j+h, j+i))
    if not closed:
        faces.extend([list(range(n)), list(range(size-n,size))])
    return mesh(verts, faces)


def circle(u,v,radius,n=32):
    return [(u+radius*cos(i*2*pi/n), v+radius*sin(i*2*pi/n)) for i in range(n)]


def turn(axis,u,v,profile,bore=False,n=32):
    return loft(axis, [(w,circle(u,v,a,n)) for w,a in profile], bore)


def rounded(line,radius,steps=3):
    result = []
    for i,p in enumerate(line):
        c = Vector(p)
        a = (Vector(line[i-1])-c).normalized()
        b = (Vector(line[(i+1)%len(line)])-c).normalized()
        half = acos(max(-1,min(1,a.dot(b))))/2
        rad = radius[i] if isinstance(radius,tuple) else radius
        if not rad:
            result.append(p)
            continue
        centre = c + (a+b).normalized()*rad/sin(half)
        start = c + a*rad/tan(half) - centre
        angle = atan2(start.y,start.x)
        arc = (pi-2*half)*(1 if b.cross(a)>0 else -1)
        for t in range(steps+1):
            f = angle + arc*t/steps
            result.append((centre.x+rad*cos(f), centre.y+rad*sin(f)))
    return result


def prism(axis,a,b,line):
    return loft(axis,[(a,line),(b,line)])


def rect(x,X,y,Y):
    return [(x,y),(X,y),(X,Y),(x,Y)]


def wheel(drive):
    begin(411 if drive else 412)
    # A conical back to the web, and a broad flat land for the tooth ring.
    if drive:
        y = -400
        profile = [(598,22),(602,30),(600,47),(600,60),(582,60),
                   (582,70.5),(583.5,72),(614,72),(614,45.5),(620,45.5),
                   (620,22),(630,22),(630,13.2),(651.3,13.2),(652,12.5)]
        window = [(28,-6),(40.7,-15),(40.7,15),(28,6)]
    else:
        y = 900
        profile = [(643,28),(664,28),(660,60),
                   (652,60),(652,70.5),(653.5,72),(684,72),(685.5,73.5),
                   (684,60),(676,60),(671,28),(685,28)]
        window = [(32,-8),(52,-20),(52,20),(32,8)]
    r.swap(o,turn('x',y,12440,profile))
    # Lightening windows sit inside the bolt circle on the driven casting.
    dies = []
    for j in range(5):
        a = pi*(.5+j*.4)
        line = [(y+u*cos(a)-v*sin(a),12440+u*sin(a)+v*cos(a))
                for u,v in rounded(window,3 if drive else 5,2)]
        dies.append(prism('x',580,690,line))
    r.cut(o,*dies)
    r.holes(o)
    r.paint(o,'K.Steel',lambda p,n: abs(n.x)<.01 and hypot(p.y*1000-y,p.z*1000-12440)>71)


wheel(True)
wheel(False)


def plate(axis,low,high,x,X,y,Y,corner,edge,steps=3):
    return loft(axis,[(w,rounded(rect(x+d,X-d,y+d,Y-d),corner-d,steps))
                      for w,d in [(low,edge),(low+edge,0),(high-edge,0),(high,edge)]])


def pocket(axis,face,depth,line,radius=4,steps=2,lip=1.5):
    sign = depth/abs(depth)
    line = rounded(line,radius,steps)
    centre = [(min(c)+max(c))/2 for c in zip(*line)]
    scale = [max(c)-min(c) for c in zip(*line)]
    def inset(a):
        return [tuple(m+(v-m)*(1-2*a/h) for v,m,h in zip(p,centre,scale)) for p in line]
    r.cut(o,loft(axis,[(face-sign*2,inset(-lip)),(face+sign*lip,line),
                       (face+depth,inset(.6))]))


shafts = [(12440,27.8),(12520.5,21),(12599,21)]


def housing():
    begin(401)
    r.swap(o,plate('x',648,682,-445,-355,12412,12640,6,1,1))
    # Swept ears end in full-height lands for the two mounting bolts.
    for s in (-1,1):
        def ear(d):
            return [(-400+s*y,z) for y,z in [(42,12591+d),(99,12600+d),
                    (120-d,12600+d),(125-d,12605+d),(125-d,12620-d),
                    (120-d,12625-d),(95,12625-d),(42,12631-d)]]
        r.join(o,loft('x',[(x,ear(d)) for x,d in [(648,2),(650,0),(680,0),(682,2)]]))
    # Inside tray steps around the cover screws. The back has a shallower
    # casting core, leaving a spine between bearing seats.
    side = [(9,12474),(19,12470),(31,12459),(31,12614),(19,12626)]
    outline = [(-400+y,z) for y,z in side]+[(-400-y,z) for y,z in side[::-1]]
    pocket('x',682,-13,outline,5,2,1)
    pocket('x',648,9,rect(-436,-364,12420,12632),9,2)
    r.join(o,loft('x',[(x,rect(-400-w,-400+w,12448,12595))
                      for x,w in [(649,4),(650.5,5.5),(659,7)]]))
    for z,a in shafts:
        r.join(o,turn('x',-400,z,[(648,a),(682,a)]))
    r.holes(o)
    def machined(p,n):
        x,y,z = p*1000
        return ((x>681.98 and n.x>.99 and abs(y+400)<46) or
                any(hypot(y+400,z-h)<a-3 for h,a in shafts))
    r.paint(o,'K.Steel',machined)


def split_folds():
    m = o.data
    bad = {t.polygon_index for t in m.loop_triangles
           if t.normal.dot(m.polygons[t.polygon_index].normal)<.1}
    bad.update(f.index for f in m.polygons if len(f.vertices)>4 and f.center.x*1000>7.49)
    if bad:
        bm = bmesh.new()
        bm.from_mesh(m)
        bm.faces.ensure_lookup_table()
        bmesh.ops.triangulate(bm,faces=[bm.faces[i] for i in bad],ngon_method='BEAUTY')
        bm.to_mesh(m)
        bm.free()


def cover():
    begin(427)
    r.swap(o,prism('x',682,697,rounded(rect(-445,-355,12412,12640),7,2)))
    # Mill the bays either side of the spine. The transverse webs tie each
    # bearing to the edge flange. Leave the four lugs at full thickness.
    for side in (-1,1):
        for path in [[(3,12443),(39,12443),(39,12517.5),(3,12517.5)],
                     rect(3,39,12523.5,12596),
                     [(3,12602),(39,12602),(39,12619),(26,12622),(25,12634),(3,12634)],
                     [(3,12418),(25,12418),(26,12432),(39,12434),(39,12437),(3,12437)]]:
            r.cut(o,prism('x',693,698,[(-400+side*u,v) for u,v in path]))
    for z,rad in [(12440,26),(12520.5,19),(12599,19)]:
        # The ear begins at 700 over the two smaller bearings.
        high = 705 if z==12440 else 699.8
        r.join(o,turn('x',-400,z,[(692,rad+1),(698,rad),(high,rad-4)],n=24))
    # Behind, the seat is milled back between the bores: six fields, a land round every bore, a cross of ribs as in front.
    for lo,hi in [(12478,12499),(12542,12578)]:
        for y,Y in [(-434.5,-403),(-397,-365.5)]:
            line = lambda d: rounded(rect(y+d,Y-d,lo+d,hi-d),5-d,2)
            r.cut(o,loft('x',[(681,line(-.4)),(684.6,line(1))]))
    r.holes(o)
    split_folds()


housing()
cover()


def polar(y,z,pattern,count):
    return [(y+radius*cos(a),z+radius*sin(a)) for j in range(count)
            for angle,radius in pattern for a in [radians(angle)+j*2*pi/count]]


def motor_bracket():
    begin(418)
    r.swap(o,prism('x',541,546,rounded(rect(-445,-355,12558,12642),6,2)))
    # The flange tapers to four pads at the screw circle.
    def pads(d):
        return polar(-400,12599,[(a,w-d) for a,w in [
            (0,28),(11.25,28.5),(22.5,31),(33.75,35),
            (45,36),(56.25,35),(67.5,31),(78.75,28.5)]],4)
    r.join(o,loft('x',[(545,pads(-3)),(556,pads(0))]))
    for s in (-1,1):
        # The shoulder behind each arm is cut back for the motor.
        def side(d):
            return [(x,-400+s*y) for x,y in [
                (541.2,32),(556-d,33),(556-d,80),(571,97+d),(609,97+d),
                (644-d,99+d),(648-d,103+d),(648-d,119-d),(642-d,125-d),
                (522+d,125-d),(516+d,119-d),(516+d,48),(519+d,45),(541.2,45)]]
        r.join(o,loft('z',[(z,side(d)) for z,d in [(12600,1.6),(12601.6,0),
                                                    (12623.4,0),(12625,1.6)]]))
        # A gusset inside each shoulder stays above the motor's swept path.
        r.join(o,prism('z',12608,12617,[(x,-400+s*y) for x,y in
               [(553,43),(553,102),(600,102),(564,88)]]))
        pocket('z',12625,-8,rect(540,585,-409+s*111,-391+s*111),4,1)
    r.holes(o)
    r.paint(o,'K.Steel',lambda p,n: n.x<-.99 and abs(p.x-.541)<.0001)
    split_folds()


motor_bracket()


def wheel_bracket():
    begin(435)
    # The bearing end follows the counterbore. A pair of flanges broadens
    # into the T foot and a narrow rib stands in the middle of each cheek.
    arm = [(874,12440),(926,12440),(945,12538),
           (945,12550),(855,12550),(855,12538)]
    r.swap(o,prism('x',575,636,arm))
    r.join(o,plate('z',12550,12567,590,620,820,980,6,1.5,1),
           plate('z',12566,12596,575,630,820,980,10,2,2))
    for x,depth in [(575,12),(636,-12)]:
        for s in (-1,1):
            line = [(900+s*y,z) for y,z in [(4,12472),(22,12463),(36,12542),(4,12542)]]
            pocket('x',x,depth,line,4,1)
    # Draw the cheeks back from the axle, retaining the full boss length.
    for vertex in o.data.vertices:
        z = vertex.co.z*1000 + 12504
        vertex.co.x *= 1-.24*min(1,max(0,(12550-z)/110))
    o.data.update()
    r.join(o,turn('x',900,12440,[(575,28),(636,28)]))
    # Foot retains bolt pads and a raised spine.
    for s in (-1,1):
        pocket('z',12596,-10,rect(584,621,900+5*s,900+44*s),6,1)
    r.holes(o)
    split_folds()
    r.paint(o,'K.Steel',lambda p,n: abs(n.x)>.999 and p.z<12.469 and
            hypot(p.y*1000-900,p.z*1000-12440)<29)


wheel_bracket()


def ear():
    begin(451)
    # Continuous folded toe on the exposed edge of the shelf.
    section = [(700,12509),(703,12506),(914,12506),(918,12508),
               (920,12512),(920,12532),(917,12534),(908,12534),
               (905,12531),(905,12529),(901,12525),(724,12525),
               (720,12529),(720,12597),(717,12600),(703,12600),(700,12597)]
    r.swap(o,prism('y',-400,800,section))
    # The exposed toe of each shear web curves down into the lower plate.
    web = [(719,12523),(900,12523),(900,12534)]
    web += [(810+90*cos(i*pi/24),12534+61*sin(i*pi/24)) for i in range(1,13)]
    web += [(719,12595)]
    for y in (-392,50,350,792):
        r.join(o,prism('y',y-6,y+6,web))
    for y in (-300,700):
        r.join(o,turn('z',820,y,[(12500,84),(12507,87)]))
    # The die forms two long beads, the same draw on both sides of the sheet.
    for x in (767,858):
        def swage(z):
            return loft('z',[(z+h,rounded(rect(x-a,x+a,-160-a,560+a),a-1,4))
                             for h,a in [(-1,27),(6,20),(8,16)]])
        r.cut(o,swage(12506))
        r.join(o,swage(12525))
    r.holes(o)


ear()


def tyre():
    begin(413)
    # Flat tread, two narrow relief grooves, quarter-round shoulders.
    r.swap(o,turn('x',-400,12440,[(582,72),(582,86),(583.17,88.83),(586,90),
        (591,90),(593,88),(595,90),(601,90),(603,88),
        (605,90),(610,90),(612.83,88.83),(614,86),(614,72)],True))


def coupling():
    begin(419)
    r.turn(419,'Y')
    r.together(419,'half, star and motor with its half slide together along the shaft, one after the other',420)
    # Bored hub with a turned step on its outer end. Three teeth reach over the
    # star's flats; the other half, turned round, fills the three between.
    r.swap(o,turn('x',-400,12599,[(583,14.6),(584,16),(590.6,16),(591.2,15.3),
        (592,16),(598.8,16),(600,14.8),(600,12.4),(598.4,11.8),
        (598.4,8.6),(600,8),(600,3)],n=32))
    for j in range(3):
        a = radians(30+120*j)
        def tooth(d):
            line = [(13.65+d*.3,-5.6+d),(13.65+d*.3,5.6-d),(14.9-d*.5,5.6-d),(15.9-d,3.2),(15.9-d,-3.2),(14.9-d*.5,-5.6+d)]
            return [(-400+u*cos(a)-v*sin(a),12599+u*sin(a)+v*cos(a)) for u,v in line]
        r.join(o,loft('x',[(577.6,tooth(.7)),(578.4,tooth(0)),(585,tooth(0))]))
    # Clamp saw cut and milled screw flat.
    r.cut(o,prism('x',592.2,601,rect(-400.4,-399.6,12603,12618)),
          prism('x',593.4,597.9,rect(-386.2,-380,12590,12608)))
    r.holes(o)


def star():
    begin(420)
    lobes = polar(-400,12599,[(-30,13.3),(-19,13.6),(-11,14.4),(-6,15.15),
                              (0,15.5),(6,15.15),(11,14.4),(19,13.6)],6)
    def shrink(d):
        return [(-400+(u+400)*d,12599+(v-12599)*d) for u,v in lobes]
    r.swap(o,loft('x',[(577,shrink(.976)),(577.4,lobes),(582.6,lobes),(583,shrink(.976))]))


def brake():
    begin(423)
    # Three radiused spring seats projecting beyond the friction track.
    def ray(a,u,v):
        return (-400+u*cos(a)-v*sin(a),12599+u*sin(a)+v*cos(a))
    line = polar(-400,12599,[(-56,34.5),(-38,34.5),(-20,34.5),
        (-9,35.4),(0,37.3),(9,35.4),(20,34.5),(38,34.5),
        (56,34.5),(60,32.5)],3)
    r.swap(o,prism('x',450,456,line))
    # A field between hub and rim. Round each spring a cup stays, joined to its ear by a rib.
    die = turn('x',-400,12599,[(449,8.5),(452.5,9.6),(452.5,29.4),(449,30.5)],True,20)
    keep = []
    for j in range(3):
        a = 2*pi*j/3
        keep.append(turn('x',*ray(a,17,0),[(448,7.1),(449.9,7.1),(453,8.2)],n=16))
        keep.append(turn('x',*ray(a,29.5,0),[(448,8.4),(449.9,8.4),(453,8.9)],n=16))
        keep.append(loft('x',[(w,[ray(a,u,v) for u,v in rect(15,31,-b,b)]) for w,b in [(448,2.2),(449.9,2.2),(453,3.2)]]))
    boolean(die,keep,'DIFFERENCE')
    r.cut(o,die)
    r.cut(o,turn('x',-400,12599,[(454.5,5.9),(457,5.9)],n=24))
    for j in range(6):
        a = pi*(j+.5)/3
        r.cut(o,prism('x',454.5,457,[ray(a,u,v) for u,v in rect(12.75,25,-1.5,1.5)]))
    r.holes(o)


tyre()
coupling()
star()
brake()


def release():
    begin(426)
    # Round-edged pull ring welded to a turned shoulder; only the ring is red.
    r.swap(o,turn('y',392,12599,[(-404,10.1),(-404,12.7),(-402.7,14),(-397.3,14),
        (-396,12.7),(-396,10.1),(-397.1,9),(-402.9,9)],True,28))
    r.join(o,turn('x',-400,12599,[(403,3.4),(406.6,3.6),(408,5.8),(410.4,5.8),
        (411.2,4.5),(449.2,4.5),(450,3.7)],n=28))
    split_folds()
    r.paint(o,'K.Steel',lambda p,n: p.x>.4069)


def hood():
    begin(428)
    # Sweep the folded edge section around the two bends of the U.
    cross = [(-6.5,0),(6.5,0),(6.5,4.5),(6.15,5.75),(5,6.65),(3.75,6.65),
             (2.6,5.9),(1.8,4.5),(-1.8,4.5),(-2.6,5.9),(-3.75,6.65),
             (-5,6.65),(-6.15,5.75),(-6.5,4.5)]
    path = [(-72,12470,-1,0)]
    for s in (-1,1):
        for i in (range(6) if s<0 else reversed(range(6))):
            a = i*pi/10
            path.append((s*(70+2*cos(a)),12617+2*sin(a),s*cos(a),sin(a)))
    path.append((72,12470,1,0))
    verts,faces = [],[]
    n = len(cross)
    for y,z,dy,dz in path:
        j = len(verts)
        verts.extend((640+x,-400+y+dy*d,z+dz*d) for x,d in cross)
        if j:
            for i in range(n):
                k = (i+1)%n
                faces.append((j-n+i,j-n+k,j+k,j+i))
    faces.extend([list(range(n)),list(range(j,j+n))])
    r.swap(o,mesh(verts,faces))


def axle():
    begin(434)
    r.swap(o,turn('x',900,12440,[(576,9),(577,10),(597,10),(597.4,9.5),
        (598.6,9.5),(599,10),(636,10),(636,17),(642,17),
        (642,15.5),(647,15.5),(647,12.5),(682.7,12.5),(683.5,11.7)]))


def cap():
    begin(436)
    # Pressed cap: flat rim, a groove, and a fluted crown round the nipple.
    r.swap(o,turn('x',900,12440,[(683.5,20),(685,20.3),(685,21.1),
        (683.5,21.5),(683.5,22.8),(684.2,23.5),(687.9,23.5),(688.5,22.9),
        (688.5,20.4),(687.4,19.6),(687.4,18.6),(690.2,15.4),(691.4,11.5),(691.4,8.2),
        (690.7,7.2),(688.5,6.6),(688.5,2)],n=24))
    # Six pressings leave a full collar and radial lands to the return.
    for j in range(6):
        a = radians(30+60*j)
        r.cut(o,prism('x',683,686,[(900+u*cos(a)-v*sin(a),12440+u*sin(a)+v*cos(a))
                       for u,v in [(7.4,-2.5),(9.9,-4),(10.9,0),(9.9,4),(7.4,2.5)]]))
        r.cut(o,r.solid('rod',(.6929,.9+.0095*cos(a),12.44+.0095*sin(a)),
                        (-.0036,.011*cos(a),.011*sin(a)),.012,.0026,m=8,on=o))
    r.holes(o)


release()
hood()
axle()
cap()


# Over the design's rule on purpose: teeth, a turned step, a round pull ring and a pressed crown need it, and there are two or four of each.
r.finish(budgets={'CH-419':1100,'CH-423':920,'CH-426':900,'CH-427':1700,'CH-436':1300})
