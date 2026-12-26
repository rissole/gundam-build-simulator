"""Hatch suspension, spring gear and the keyed frame. Dimensions in mm."""
import sys
import math
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *

r = Run('chest_hatch_lift')
r.relieve('888', '920', '899', '890-A', '890-C', '890-D', '889-E', '889-F', '889-G', '883')
r.coil('889-C', 'wound from round wire, its ends ground flat')
r.plain(920, 'the sole that lies on the tunnel roof', '-Z')
r.as_drawn('889-H', 'two link plates lie flat against each other')
r.as_drawn('889-D', 'a drawn guide tube')
r.as_drawn('889-F', 'a drawn bar with a thread')

def H(x, s, t):
    return x, 2120-.069756*s+.99756*t, 14600-.99756*s-.069756*t

def metres(x, y, z):
    return x/1000, y/1000, z/1000

def rect(a, b, c, d):
    return [(a,c), (b,c), (b,d), (a,d)]

def rounded(line, radius, steps):
    """Circular fillets on a counterclockwise convex outline."""
    result = []
    for i, p in enumerate(line):
        c = Vector(p)
        a = (Vector(line[i-1])-c).normalized()
        b = (Vector(line[(i+1)%len(line)])-c).normalized()
        half = math.acos(max(-1, min(1, a.dot(b))))/2
        centre = c + (a+b).normalized()*radius/math.sin(half)
        start = c + a*radius/math.tan(half) - centre
        angle = math.atan2(start.y, start.x)
        for j in range(steps+1):
            f = angle + (math.pi-2*half)*j/steps
            result.append((centre.x+radius*math.cos(f), centre.y+radius*math.sin(f)))
    return result

def offset(line, by):
    # Keep each point paired with its neighbour in the other section.
    out = []
    for i, p in enumerate(line):
        v = Vector(p)
        a = (v-Vector(line[i-1])).normalized()
        b = (Vector(line[(i+1)%len(line)])-v).normalized()
        out.append(tuple(v + Vector((-a.y-b.y, a.x+b.x))*(by/(1+a.dot(b)))))
    return out

def section(o, axis, levels):
    def place(u, v, w):
        if axis == 'x': return H(w,u,v)
        if axis == 's': return H(u,w,v)
        if axis == 't': return H(u,v,w)
        if axis == 'X': return w,u,v
        return u,v,w
    return rings(r, o, [[place(u,v,w) for u,v in line] for w,line in levels], place=metres)

def pocket(o, axis, face, out, line, depth, draft, radius, steps=6):
    # Continue the draft past the surface so no edge of the die lies in it.
    rim = rounded(turned(line), radius, steps)
    r.cut(o, section(o, axis, [(face+2*out, offset(rim, -2*draft/depth)),
                               (face-out*depth, offset(rim, draft))]))

def hinge_arm(o):
    r.body(o)
    # Shallow upset on the inboard end of the eye, clear of both link plates.
    def circle(radius):
        return [(radius*math.cos(i*math.pi/16), radius*math.sin(i*math.pi/16)) for i in range(32)]
    r.join(o, section(o, 'x', [(492.9,circle(18)), (496.5,circle(22))]))
    broken(o, .003)
    for x, out, depth, high in [(494.5,-1,9,62), (527.5,1,8,60)]:
        pocket(o, 'x', x, out, [(62,24),(130,24),(130,high),(104,high),(62,36)], depth, 3, 6)
    # Leave the slide flat all the way from the shelf to the spring seat.
    pocket(o, 'x', 503.5, -1, rect(188,222,33,64), 9, 3, 7)
    for s in (188,288):
        pocket(o, 'x', 527.5, 1, rect(s,s+64,25,61), 6, 3, 8)
    r.holes(o)

def hinge_lug(o):
    r.body(o)
    for lo, hi in [(431.5,467.5), (531,559)]:
        web = [(1922,14576), (1946,14576), (1946,14607)]
        r.join(o, section(o, 'X', [(lo,web), (hi,web)]))
    broken(o, .003)
    for x, out, depth in [(430.5,-1,9), (468.5,1,9), (530,-1,7), (560,1,7)]:
        pocket(o, 'X', x, out, rect(1985,2072,14581,14604), depth, 3, 8, 4)
    # A broad toe recess and a separate well between the two screw seats.
    pocket(o, 'Z', 14578, 1, rect(441,549,1859,1881), 7, 3, 8, 3)
    pocket(o, 'Z', 14578, 1, rect(475,505,1891,1965), 7, 3, 8, 3)
    r.holes(o)

def post(o):
    r.body(o)
    broken(o, .004)
    bays = [(395,515), (565,675), (725,865), (895,1035), (1085,1195),
            (1245,1285), (1315,1395), (1445,1515)]
    for a, b in bays:
        pocket(o, 'x', 540, 1, rect(a,b,24,66), 7, 4, 8)
    # Leave the full section at each key and on both sides of the spring channel.
    # Mill the narrow edge between keys, stopping short of the end fasteners.
    for a, b in [(163,331), (390,510), (569,671), (730,1030),
                 (1090,1190), (1250,1390), (1450,1570)]:
        pocket(o, 't', 90.5, 1, rect(509,531,a,b), 7, 3, 8, 4)
    r.holes(o)
    r.paint(o, 'K.Steel', lambda p,n: n.x < -.999 and abs(p.x-.500)<.0001)

def truss(o, s, out, half, count, low, high):
    # One continuous tapered zigzag, with a short flat across each knee.
    run = 2*half/count
    slope = (high-low)/run
    def rail(width, end):
        gap = width*.5*math.hypot(1,slope)
        rails = []
        for sign in (1,-1):
            row = []
            for i in range(count+1):
                x = -half+run*i
                top = i%2
                t = (high if top else low) + sign*gap
                if i == 0 or i == count:
                    row.append((x+(end if i == 0 else -end), t+end*slope))
                else:
                    k = 4 if top == (sign>0) else 2
                    row.extend([(x-k,t+(-k if top else k)*slope),
                                (x+k,t+(-k if top else k)*slope)])
            rails.append(row)
        return rails[0]+rails[1][::-1]
    r.join(o, section(o, 's', [(s-2*out,rail(9.8,-.5)), (s+7*out,rail(4.5,2))]))

def cross_rib(o):
    r.body(o)
    # The tenon starts only 2 mm above the back surface.
    broken(o, .003, least=.1)
    broken(o, .0012, angle=65)
    for s,out in [(340,-1), (380,1)]:
        truss(o, s, out, 484, 12, 81, 123)
    r.holes(o)

def head_rib(o):
    r.body(o)
    broken(o, .003)
    for s,out in [(118,-1), (150,1)]:
        truss(o, s, out, 340, 10, 82, 111)
        for sign in (-1,1):
            # A diagonal brace between each saddle and the root of its tongue.
            web = turned([(sign*x,t) for x,t in [(411,83),(425,83),(462,111),(448,111)]])
            r.join(o, section(o,'s',[(s-2*out,web),(s+6*out,offset(web,2))]))
    r.holes(o)

def spring(o):
    X, S0, T0, L, R, W, K, N, E = 481.5, 370.4, 43, 870, 21.25, 6.75, 16, 58.5, 2; rows = []
    e = lambda n: E+27*max(0, n-.5)                                                              # an end turn: half of it flat, then up beside the next
    c = lambda n: e(n) if n < 1 else E+13.5+(L-2*E-27)/(N-2)*(n-1) if n < N-1 else L-e(N-n)     # 1.4 of air between the others
    for i in range(round(N*K)+1):
        n = i/K; q = math.radians(90+360*n); h = c(n); m = []
        for j in range(5):
            a = math.radians(72*j); ra = R+W*math.cos(a); al = h+W*math.sin(a)
            for w, d in ((0, h), (L, L-h)):
                if (al < 0 if w == 0 else al > L): al = w; ra = R+math.copysign(math.sqrt(max(0, W*W-d*d)), math.cos(a))        # ground flat
            m.append(H(X+ra*math.cos(q), S0+al, T0+ra*math.sin(q)))
        rows.append(m)
    m = rings(r, o, rows, place=lambda x, y, z: (x/1000, y/1000, z/1000)); b = bmesh.new(); b.from_mesh(m)
    bmesh.ops.triangulate(b, faces=b.faces[:]); b.to_mesh(m); b.free(); r.swap(o, m)               # the twisted faces at the ends count as folded otherwise


def fork(o):
    r.body(o)
    broken(o, .0015)
    # Either rail can be the running surface. Relieve only the cheeks and heel.
    for x, out in [(460.5,-1), (502.5,1)]:
        pocket(o, 'x', x, out, rect(261,281,33,53), 3, 1, 5)
    for x in (464,492):
        pocket(o, 's', 287, 1, rect(x,x+7,32,54), 3, 1, 2.5, 4)
    r.holes(o)

def link(o):
    r.body(o)
    # Clear the seams between tangent plates before breaking the perimeter.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(.35), verts=bm.verts[:], edges=bm.edges[:])
    bm.to_mesh(o.data)
    bm.free()
    broken(o, .0015)
    r.holes(o)

def lathe(o, profile, place, sides=24, hollow=True):
    """Revolve a closed wall, or close a solid at the first and last circles."""
    bm = bmesh.new()
    rows = []
    for length, radius, *segments in profile:
        count = segments[0] if segments else sides
        row = []
        for i in range(count):
            angle = 2*math.pi*i/count
            p = place(length, radius*math.cos(angle), radius*math.sin(angle))
            row.append(bm.verts.new(r.local(o, metres(*p))))
        rows.append(row)
    for a, b in zip(rows, rows[1:] + (rows[:1] if hollow else [])):
        if len(a) == len(b):
            for i in range(len(a)):
                bm.faces.new((a[i-1],a[i],b[i],b[i-1]))
        else:
            # Stitch concentric loops at the bottom of the oil way by angle.
            i = j = 0
            while i < len(a) or j < len(b):
                if (i+1)*len(b) <= (j+1)*len(a):
                    bm.faces.new((a[i],a[(i+1)%len(a)],b[j%len(b)]))
                    i += 1
                else:
                    bm.faces.new((a[i%len(a)],b[(j+1)%len(b)],b[j]))
                    j += 1
    if not hollow:
        bm.faces.new(rows[0])
        bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bm.calc_volume(signed=True)<0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    m = bpy.data.meshes.new('turning')
    bm.to_mesh(m)
    bm.free()
    r.swap(o,m)

def along(s):
    return lambda d,u,v: H(481.5+u,s+d,43+v)

def pull_rod(o):
    # Measure along the shank from the underside of the captive head.
    profile = [(-2,7.9)]
    for d in range(964,1190,8):
        depth = .25 if 962 <= d <= 1012 else .9
        profile.extend([(d-1.9,7.9), (d,7.9-depth), (d+1.9,7.9)])
    profile.extend([(1191.5,7.9),(1193.2,6.2)])
    lathe(o, profile, along(270.8), 16, False)
    square = rect(470.7,492.3,32.2,53.8)
    corners = rounded(square, 1.8, 3)
    head = section(o,'s',[(263.5,offset(corners,1.1)), (264.6,corners),
                          (270.1,corners), (270.8,offset(corners,.7))])
    r.join(o,head)

def cap(o):
    # Spring face at zero. The nut sits on the raised central annulus.
    lathe(o, [(2,8.5),(2,12.2),(0,13.2),(0,26.1),(.7,26.8),
              (12.8,26.8),(14,25.6),(14,22.5),(12,21.5),(12,18),
              (14,17),(14,9.2),(13.3,8.5)], along(1240.6))

def pin(o):
    # Keep both square shoulders of the circlip seat within the long lead.
    lathe(o, [(483,4),(427.8,4),(427,4.8),(427,9.3),(427.6,9.9),
              (430,9.9),(430,9),(559,9),(560.3,8.8),(560.3,8),
              (562.7,8),(562.7,8.8),(563.5,6.8)],
          lambda x,u,v: (x,2120+u,14600+v), hollow=False)

def tube(o):
    lathe(o, [(0,9.8),(0,12.8),(.7,13.5),(839.3,13.5),
              (840,12.8),(840,9.8),(838.8,8.6),(1.2,8.6)], along(370.4), 32)

def wedge(o):
    # Full bearing edge at x=540.7. Draw down only the free arris at each end.
    def die(t, drop, clip):
        x = 552.8 - (t-50)*2.8/45.5 - drop
        return [(540.7,130.3),(541.3,129.7),(x-clip,129.7),
                (x,129.7+clip),(x,138.3-clip),(x-clip,138.3),
                (541.3,138.3),(540.7,137.7)]
    levels = [(50,3,2.6), (51,1.4,2.2), (53,.35,1.5), (55,0,1),
              (85.5,0,1), (95.5,4,2.6)]
    r.swap(o, section(o,'t',[(t,die(t,drop,clip)) for t,drop,clip in levels]))
    broken(o,.001)

def bush(o):
    # Square-bottom oil way. Keep 24 sides on both bearing surfaces.
    lathe(o, [(0,9.9),(0,13.2),(.8,14),(19.2,14),(20,13.2),
              (20,9.9),(19.3,9.2),(11.4,9.2),(11.4,10.4,22),
              (8.6,10.4,22),(8.6,9.2),(.7,9.2)],
          lambda d,u,v: (455.2+d,2051.5+u,12975.8+v))

def finish_edges(o):
    # Keep the arrises of drafted fields and shallow thread flanks distinct.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    for e in bm.edges:
        if not e.is_manifold:
            continue
        v = e.verts[1].co - e.verts[0].co
        across_rod = o.name == 'CH-889-F' and abs(.069756*v.y+.99756*v.z)<1e-6
        if across_rod or e.calc_face_angle() > math.radians(17):
            e.smooth = False
    bm.to_mesh(o.data)
    bm.free()

for number, make in [
    (888, hinge_arm), (920, hinge_lug), (899, post), ('890-A', cross_rib),
    ('890-D', head_rib), ('889-C', spring), ('889-G', fork), ('889-H', link),
    ('889-F', pull_rod), ('889-E', cap), (898, pin), ('889-D', tube),
    ('890-C', wedge), (883, bush)
]:
    r.shape(number, make)
    if number != '889-C':
        finish_edges(r[number])

r.finish(budgets={'CH-888': 2000, 'CH-920': 2200, 'CH-899': 2800,
                  'CH-890-D': 2000, 'CH-890-A': 1900, 'CH-889-C': 9600,
                  'CH-889-F': 3400, 'CH-889-H': 900, 'CH-889-G': 960,
                  'CH-889-E': 700, 'CH-889-D': 600, 'CH-898': 700,
                  'CH-890-C': 320, 'CH-883': 600})
