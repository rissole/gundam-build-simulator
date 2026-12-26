"""Cockpit fittings. Dimensions below are robot millimetres."""
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, 'models/chest/src')
from chest import *
from math import pi, sin, cos, atan2, acos, tan, sqrt

r = Run('chest_cockpit')
r.relieve(455, 456, 501, 511, 541, 571, 575, 577, 579)
r.hands(571, 'the soft face looks into the cockpit on both sides, and the suit socket sits at the same Y on both')


def begin(number):
    global o
    o = r['CH-%d' % number]


def edit(mesh, operation):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    operation(bm)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


def bevel(width, minimum=9):
    def work(bm):
        bm.normal_update()
        edges = [e for e in bm.edges if e.calc_face_angle_signed(0) > .65
                 and e.calc_length()*1000 >= minimum]
        bmesh.ops.bevel(bm, geom=edges, offset=width/1000, segments=1,
                        affect='EDGES', clamp_overlap=True)
    edit(o.data, work)


def mesh(rows, closed=False, twist=False):
    n = len(rows[0])
    verts = [r.local(o, tuple(t/1000 for t in p)) for row in rows for p in row]
    faces = []
    for j in range(len(rows) if closed else len(rows)-1):
        a, b = j*n, ((j+1) % len(rows))*n
        for i in range(n):
            h = (i+1) % n
            q = (a+i, a+h, b+h, b+i)
            if twist:
                faces.extend((q[:3], (q[0], q[2], q[3])))
            else:
                faces.append(q)
    if not closed:
        faces.extend((tuple(range(n)), tuple(range(len(verts)-n, len(verts)))))
    m = bpy.data.meshes.new('die')
    m.from_pydata(verts, [], faces)
    edit(m, lambda bm: bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)))
    return m


def loft(axis, sections, closed=False):
    i = 'xyz'.index(axis)
    return mesh([[tuple(p[:i])+(w,)+tuple(p[i:]) for p in points]
                 for w, points in sections], closed)


def rect(x, X, y, Y):
    return [(x,y), (X,y), (X,Y), (x,Y)]


def rounded(line, radius, steps=2):
    result = []
    for i, p in enumerate(line):
        c = Vector(p)
        a = (Vector(line[i-1])-c).normalized()
        b = (Vector(line[(i+1)%len(line)])-c).normalized()
        half = acos(max(-1,min(1,a.dot(b)))) / 2
        rad = radius[i] if isinstance(radius, tuple) else radius
        if not rad:
            result.append(p)
            continue
        centre = c + (a+b).normalized()*rad/sin(half)
        start = c + a*rad/tan(half) - centre
        angle = atan2(start.y, start.x)
        turn = (pi-2*half)*(1 if b.cross(a)>0 else -1)
        for t in range(steps+1):
            f = angle + turn*t/steps
            result.append((centre.x+rad*cos(f), centre.y+rad*sin(f)))
    return result


def boxline(bounds, radius, inset=0, steps=2):
    x,X,y,Y = bounds
    return rounded(rect(x+inset,X-inset,y+inset,Y-inset),radius-inset,steps)


def pocket(axis, face, depth, bounds, radius=11, lip=True, steps=2):
    s = 1 if depth > 0 else -1
    profile = [(-2,0), (abs(depth),2)]
    if lip:
        profile = [(-1,-1), (2,2), (abs(depth),3)]
    r.cut(o, loft(axis, [(face+s*d, boxline(bounds,radius,i,steps)) for d,i in profile]))


def circle(x, y, radius, n=24):
    return [(x+radius*cos(i*2*pi/n), y+radius*sin(i*2*pi/n)) for i in range(n)]


def turned(axis, x, y, profile, n=24, closed=False):
    return loft(axis, [(w,circle(x,y,rad,n)) for w,rad in profile], closed)


def seats(test):
    r.paint(o, 'K.Steel', lambda p,n: test(Vector(p)*1000, Vector(n)))


def rear():
    begin(455)
    r.body(o)
    bevel(4)
    # Two cast stringers under the six millimetre oil tray, spanning the cheeks.
    for x in (395, 495):
        r.join(o, loft('z', [(12543,rect(x-4,x+4,-501,-299)),
                             (12546,rect(x-7,x+7,-504,-296)),
                             (12552,rect(x-8,x+8,-510,-290))]))
    # Paired recesses stop either side of the axle. The web below the axle
    # carries its thrust to the floor and into the inboard beam flange.
    for face,sign in [(-550,1),(-250,-1)]:
        for a,b in [(339,461),(515,590)]:
            pocket('y',face,sign*12,(a,b,12563,12646),12,False)
        for a,b in [(357,462),(512,577)]:
            pocket('z',12550,12,(a,b,min(face+sign*12,face+sign*41),
                                  max(face+sign*12,face+sign*41)),10,False)
        # Core the ledge between the two pairs of drive screws.
        a,b = sorted([face+sign*18,face+sign*42])
        pocket('z',12600,-12,(366,462,a,b),10,False,1)
    for a,b in [(-483,-428),(-372,-317)]:
        pocket('x',345,-11,(a,b,12569,12644),11)
    pocket('x',285,12,(-427,-373,12611,12647))
    pocket('z',12658,-12,(296,328,-428,-372),10,False,1)
    # Tapped holes of the panel screws come down inside the pockets: a whole boss each.
    for y in (-262.4,-537.6):
        r.join(o,turned('z',420,y,[(12606,5),(12614,12.3),(12648,12.3)],24))
    r.holes(o)
    seats(lambda p,n: (n.z>.999 and p.z>12657)
          or (abs(n.z)>.999 and p.x<326 and (p.z>12657 or abs(p.z-12600)<.1))
          or (abs(n.z)>.999 and p.x>632 and min(abs(p.z-12560),abs(p.z-12594))<.1))


def front():
    begin(456)
    r.body(o)
    bevel(3.5)
    edit(o.data, lambda bm: bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts)>3]))
    # Two deep sand cores. The outer cheek only has a full section
    # between the rail sockets. Leave transverse webs at their inner ends.
    for y,Y in [(821,894),(906,979)]:
        pocket('z',12550,76,(512,560,y,Y),12)
    pocket('z',12550,78,(644,679,862,938),12)
    pocket('z',12600,33,(583,621,861,939),11)
    pocket('z',12658,-12,(515,569,815,985),13)
    pocket('z',12658,-12,(585,686,862,938),13)
    for face,s in [(800,1),(1000,-1)]:
        pocket('y',face,s*11,(512,559,12562,12645),11)
    pocket('x',700,-11,(862,938,12564,12645),12)
    pocket('x',500,6,(834,966,12561,12590),10,False)
    pocket('x',460,11,(883,917,12610,12648),10,False)
    r.holes(o)
    seats(lambda p,n: (n.z>.999 and p.z>12657) or (n.z<-.999 and
          (abs(p.z-12600)<.1 or abs(p.z-12594)<.1))
          or (n.z>.999 and abs(p.z-12560)<.1))


def foot():
    begin(501)
    r.body(o)
    bevel(3)
    # Keep the post seat at design height. Lower the flange beyond its
    # 12 mm step, rising again at the washer lands on both ends.
    a,b = -407,-275
    r.cut(o,loft('x',[(x,[(a,12674),(a+3,12672),
                                  (b-14,12672),(b,12678),(b,12683),(a,12683)])
                              for x in (576,704)]))
    pocket('z',12672,-6,(595,685,-397,-306),12)
    for x,d in [(614,14),(666,-14)]:
        # Split the flute at the pin boss, leaving full-width end flanges.
        for a,b in [(12688,12714),(12746,12769)]:
            pocket('x',x,d,(-505,-445,a,b),10)
    for y,d in [(-516,10),(-434,-10)]:
        pocket('y',y,d,(624,656,12690,12766),10,False)
    # Cored from below, up into the plug.
    pocket('z',12658,15,(612,668,-512,-438),14)
    r.holes(o)
    seats(lambda p,n: (n.z<-.999 and p.z<12659) or (n.z>.999 and abs(p.z-12678)<.1))




PILLOW = [(0,9), (2,8.7), (5,6.9), (10,5.3), (18,4), (30,2.8), (46,1.3), (62,0)]     # from a seam's middle: how far the leather lies below its crown


def pad(number, axis, front, back, bounds, us, vs, flat=None):
    """Leather over foam on a board: a hem folded round the board, a round pipe along the edge, and cushions pulled down into sewn seams.
    us and vs are the seams; `flat` names the cells one level land takes the place of. Heights from the face the pilot sees, inwards."""
    begin(number)
    direction = 'xyz'.index(axis)
    r.plain(number, 'The board lies on posts and rails', '+'+'XYZ'[direction])
    x,X,y,Y = bounds
    verts,faces,ids = [],[],{}
    def point(a,b,w):
        key = (round(a,4),round(b,4),round(w,4))
        if key not in ids:
            ids[key] = len(verts); p = [a,b]; p.insert(direction,w)
            verts.append(r.local(o,tuple(t/1000 for t in p)))
        return ids[key]
    def rim(a,A,b,B,w): return [point(*q,w) for q in rect(a,A,b,B)]
    def stitch(one,two):
        for i in range(4): faces.append((one[i-1],one[i],two[i],two[i-1]))
    # The hem folds round the board half a millimetre proud; the seats may be off by six tenths.
    hem = [(15,15,back-.5), (14,14,back+.5), (1,1,back+.5), (0,0,back-.5), (0,0,front+3), (1.5,1.5,front+.8), (5,5,front), (8.5,8.5,front+1.5), (10,10,front+5)]
    if number==575:                        # its ends lie on the window pads: level there, the pipe runs beside them
        hem = [(26,15,back-.5), (25,14,back+.5), (1,1,back+.5), (0,0,back-.5), (0,0,front+3), (1,1,front+.4), (19,2.5,front+.4), (22.5,5,front), (26,8.5,front+1.5), (27.5,10,front+5)]
    rows = [rim(x+i,X-i,y+j,Y-j,w) for i,j,w in hem]
    faces.append(rows[0])
    for one,two in zip(rows,rows[1:]): stitch(one,two)
    low = front+9; a,A,b,B = us[0],us[-1],vs[0],vs[-1]
    side = [[(u,b) for u in us],[(A,v) for v in vs],[(u,B) for u in reversed(us)],[(a,v) for v in reversed(vs)]]
    for i,line in enumerate(side): faces.append([rows[-1][i],rows[-1][(i+1)%4]]+[point(*q,low) for q in line][::-1])
    def cushion(a,A,b,B,ring,steps,cap=True):
        for d,h in steps: two = rim(a+d,A-d,b+d,B-d,front+h); stitch(ring,two); ring = two
        faces.append(ring)
    for j,(b,B) in enumerate(zip(vs,vs[1:])):
        for i,(a,A) in enumerate(zip(us,us[1:])):
            if flat and j==flat[2] and flat[0]<=i<flat[1]: continue
            cushion(a,A,b,B,rim(a,A,b,B,low),PILLOW[1:])
    if flat:
        i,k,j = flat; a,A,b,B = us[i],us[k],vs[j],vs[j+1]; seam = us[i:k+1]
        two = rim(a+3,A-3,b+3,B-3,front+6)
        faces.append([point(u,b,low) for u in seam]+[two[1],two[0]]); faces.append([point(A,b,low),point(A,B,low),two[2],two[1]])
        faces.append([point(u,B,low) for u in reversed(seam)]+[two[3],two[2]]); faces.append([point(a,B,low),point(a,b,low),two[0],two[3]])
        cushion(a,A,b,B,two,[(6,1.4),(9,0)])
    m = bpy.data.meshes.new('upholstery')
    m.from_pydata(verts,[],faces)
    edit(m,lambda bm:bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)))
    r.swap(o,m)


def even(a, A, n): return [a+(A-a)*i/n for i in range(n+1)]


def low_pad():
    # Ten cushions wide: the plug's hole then lies inside one. The land carries the stick's rail and socket.
    pad(571,'x',580.5,599.5,(-430,880,12690,13298),even(-419,869,10),[12701,12922,13106,13287],(1,9,1))
    r.holes(o)


def roof_pad():
    pad(575,'z',14631,14648.5,(-599,599,226,920),even(-570.5,570.5,9),[237,909])
    # The middle cushion sinks towards a second pipe round the lamp.
    r.cut(o,turned('z',0,470,[(14625,63),(14631,63),(14638,58),(14638,48),(14625,48)],28,True))
    r.join(o,turned('z',0,470,[(14639,47),(14632.5,47),(14631,50),(14630.6,53),(14632.5,56.5),(14639,59)],28,True))
    r.holes(o)


def high_pad():
    pad(577,'x',580.5,599.5,(-430,880,14452,14630),even(-419,869,9),[14463,14619])


def kick():
    begin(579)
    r.plain(579, 'Moulded backing against the sill', '+Y')
    x,X,y,Y,front,back = -579,579,12672,12998,920.5,934.5
    r.swap(o,loft('y',[(w,rect(x+i,X-i,y+i,Y-i)) for i,w in ((0,back),(0,front),(3,front-3),(12,front-3),(15,front))]))
    for x in [0]+[s*a for s in (-1,1) for a in (33,66,99,132,165,198,235,283,344,418,509)]:
        line = (x-7,x+7,12699,12971)
        r.join(o,loft('y',[(921,boxline(line,6,0,1)),(917.5,boxline(line,6,3,1))]))


def duct():
    begin(531)
    # Rolled return at the filter and a flared intake bell at the rotor.
    r.swap(o,turned('y',0,14300,[(-529,66),(-529,71.5),(-526.5,72.8),(-523,69.6),
           (-463,69.6),(-460,74.5),(-456,75.5),(-453,73),(-453,68),(-456.5,66)],32,True))
    r.join(o,turned('y',0,14300,[(-512,23.5),(-506,23.5)]))
    for j in range(3):
        angle = 2*pi*j/3
        # A folded edge running up one side of each radial arm.
        section = [(-4,-506),(4,-506),(4,-512),(-2,-512),(-4,-510)]
        r.join(o,mesh([[(d*sin(angle)+x*cos(angle),y,
                         14300+d*cos(angle)-x*sin(angle)) for x,y in section]
                       for d in (21,68)]))
    for x in [-35,35]:
        # Draw the bead and both folded edges in the strap section.
        # Fold the nose back at the roof tab.
        strap = [(-8,-504),(-4,-504),(-2.5,-510),(2.5,-510),(4,-504),(8,-504),
                 (8,-481),(3,-475),(-3,-475),(-8,-481)]
        line = [(x+a,b) for a,b in strap]
        crown = [(x+a,min(b,-477.5)) for a,b in strap]
        # Its foot follows the ring all the way across, so it is welded on over its whole width.
        strap_mesh = mesh([[(a,b,14300+sqrt(67.6**2-a*a)) for a,b in line], [(a,b,14646.5) for a,b in line], [(a,b,14649.5) for a,b in crown]])
        edit(strap_mesh, lambda bm: bmesh.ops.triangulate(bm, faces=list(bm.faces)))
        r.join(o,strap_mesh)
    r.holes(o)


def rotor():
    begin(533)
    r.swap(o,turned('y',0,14300,[(-472,20),(-464.5,20),(-456,10)]))
    for j in range(5):
        t = j*2*pi/5
        sections = []
        # Steep at the hub, flat at the tip; the nose leads, the tail thins out, the tip's corners are taken off.
        for d,sweep,half,pitch in [(17,0,9,-.86),(33,1,11.5,-.62),(56,3,12.5,-.42),(62,4.5,8.5,-.40)]:
            row = []
            for u,v in [(-1,-1.6),(-1,1.6),(-.25,2.7),(1,1.25),(1,-1.05),(-.25,-1.1)]:
                offset = sweep+u*half*cos(pitch)-v*sin(pitch)
                y = -464+u*half*sin(pitch)+v*cos(pitch)
                row.append((d*cos(t)-offset*sin(t),y,14300+d*sin(t)+offset*cos(t)))
            sections.append(row)
        r.join(o,mesh(sections,twist=True))
    r.holes(o)


def grille():
    begin(535)
    r.swap(o,turned('y',0,14300,[(-540.25-8.75*cos(k*pi/11),67-8.75*sin(k*pi/11)) for k in range(12)]
            +[(-531.5,73.5),(-546.7,73.5),(-549,71.2)],28,True))       # a full round inside: steps fine enough to shade as one
    for z in [14264,14288,14312,14336]:
        line = [(-545,z-4),(-534,z),(-534,z+4),(-545,z)]
        r.join(o,loft('x',[(-60,line),(60,line)]))
    # A spine across the four slats' inner edges.
    r.join(o,loft('z',[(14241,rect(-4,4,-540,-533)),(14359,rect(-4,4,-540,-533))]))


def release():
    begin(468)
    # Four finger hollows between the rounded ends.
    sections = [(-55,0,3),(-52,0,0),(-46,0,0)]
    sections += [(-44+22*k+5.5*j,2.6*sin(pi*j/4),0) for k in range(4) for j in range(4)]
    sections += [(44,0,0),(52,0,0),(55,0,3)]
    r.swap(o,loft('x',[(x,boxline((322,336,12628+dent,12642),5.5,inset,2)) for x,dent,inset in sections if x!=-46]))
    for x in (-50,50):
        leg = boxline((x-4,x+4,325,333),2,steps=1)
        r.join(o,loft('z',[(12600,leg),(12631,leg)]))
    # The cable bears in a radiused longitudinal groove in the foot.
    footline = [(324,12593),(325,12592),(333,12592),(334,12593),(334,12601),
                (333,12602),(331,12602),(330,12600),(328,12600),(327,12602),
                (325,12602),(324,12601)]
    r.join(o,loft('x',[(-56,footline),(56,footline)]))


def latch():
    begin(477)
    # The perimeter is the bearing journal. Two dished cuts leave a bar
    # aligned with the tongue to show the position of the latch.
    r.swap(o,turned('z',170,420,[(12658.5,9.8),(12669.2,9.8),(12670,9)],28))
    for sign in (-1,1):
        line = [(170+7.9*cos(t),420+sign*7.9*sin(t))
                for t in [.27+(pi-.54)*j/8 for j in range(9)]]
        r.cut(o,loft('z',[(z,[(170+(x-170)*s,420+(y-420)*s) for x,y in line])
                           for z,s in [(12666.5,.72),(12671,1.1)]]))
    # The tongue: square to the slot at its root, a round nose, thinner below towards its tip.
    nose = [(199+6*cos(t),420+6*sin(t)) for t in [pi*i/8-pi/2 for i in range(9)]]
    eye = [(170+8*cos(t),420+8*sin(t)) for t in [pi/3+k*pi/12 for k in range(17)]]        # round the neck, as wide as it
    line = [(182,414)]+nose+[(182,426)]+eye
    r.join(o,loft('z',[(12647.5,line),(12657.5,line)]), turned('z',170,420,[(12656.5,8),(12659,8)],28))
    r.cut(o,loft('y',[(y,[(179,12646),(208,12646),(208,12651.5),(179,12647.5)])
                       for y in (410,430)]))


def grab():
    begin(583)
    # One continuous mandrel bend, radius 25 at the centreline. The last
    # fraction of each bend dies inside the flattened attachment tab.
    n = 24
    def bend(sign):
        rings = []
        for j in range(4):
            t = j*pi/6
            rings.append([(530+x,913-(25+y)*cos(t),13700+sign*(115+(25+y)*sin(t)))
                          for x,y in circle(0,0,10,n)])
        return rings
    rows = list(reversed(bend(-1)))
    # The grip: seven turned grooves, eight rings left between them.
    line = [(-101,10),(-99.5,12.3)]+[(28*k+a,rad) for k in range(-3,4) for a,rad in ((-2.6,12.3),(0,9.8),(2.6,12.3))]+[(99.5,12.3),(101,10)]
    for z,rad in line: rows.append([(530+x,888-y,13700+z) for x,y in circle(0,0,rad,n)])
    rows.extend(bend(1))
    r.swap(o,mesh(rows))
    for z in [13552.5,13847.5]:
        sign = 1 if z<13700 else -1
        toe = rounded(rect(-18,18,-37.5,37.5),(14,14,0,0),2)[:6]
        line = [(530+x,z+sign*h) for x,h in toe+[(18,31),(11,37.5),(-11,37.5),(-18,31)]]
        r.join(o,loft('y',[(912,line),(920.5,line)]))
    r.holes(o)


def hinge():
    begin(511)
    r.body(o)
    # On both faces a groove runs round three sides of each outer screw's land; the middle screws keep theirs.
    for y,s in [(980,1),(1000,-1)]:
        for side in (-1,1):
            for u,U,z,Z in [(17.2,24.4,14440.4,14499.6),(17.2,69.4,14440.4,14447),(17.2,69.4,14493,14499.6)]:
                a,b = sorted((380+side*u,380+side*U))
                pocket('y',y,s*4,(a,b,z,Z),3,False,1)
    r.holes(o)


def lamp():
    begin(541)
    # Leave the lens bore and the screw seats to the common hole tools.
    profile = [(14632,43.8),(14633.2,45),(14636,45),(14636,43),
               (14638,43),(14639.2,41),(14640.4,43),(14642.5,43),
               (14643.7,41),(14644.9,43),(14649.8,43)]
    r.swap(o,turned('z',0,470,profile))
    r.holes(o)


if __name__ == '__main__':
    rear()
    front()
    foot()
    low_pad()
    roof_pad()
    high_pad()
    kick()
    duct()
    rotor()
    grille()
    release()
    latch()
    grab()
    hinge()
    lamp()
    page = 'on this page the ring comes first, then the motor, the rotor last, from the cabin'
    r.together(531, page, 532, 533); r.together(533, page, 531, 532)
    r.together(535, 'it goes on after the filter, whose way its slats close already', 534)
    r.finish(budgets={'CH-541': 760, 'CH-571': 1900, 'CH-575': 1660, 'CH-577': 900, 'CH-583': 1900, 'CH-468': 800, 'CH-533': 700, 'CH-535': 1260, 'CH-531': 1240, 'CH-511': 700, 'CH-477': 600})
