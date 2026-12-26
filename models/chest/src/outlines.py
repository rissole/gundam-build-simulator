"""How the chest's round parts look: for each number its outline, measured along and out from the design's own rod, in millimetres. made.py turns them (sets round_1 to round_3).

A part is one or more bodies, joined. A body: `ROD: outline | features`; ROD is which of the design's solids gives the start and the direction, 0 if left out.
Outline, once round the section, outside first and back along the bore (0 is the axis):
    20/12      a corner 20 along, 12 out;  20/12c1.5 broken by 1.5;  20/12r3 rounded by 3
    g30:4,1.5  a groove 4 wide and 1.5 deep round the face the outline is just running along, in a bore too
    t40..60:3,1.2     a thread: pitch 3, 1.2 deep
    n24 in front      so many corners round, whatever its size
    k4..14:12,1.5,2   lengthwise grooves for the fingers: 12 of them, 1.5 deep; 2 points each is a knurl, 4 a row of hollows
Features, each cut from the body:
    f10..20:27,6[,90] six flats 27 across (2 flats if the number is left out), turned by 90 degrees
    s40:3,2    a slot for the screwdriver in the end at 40, 3 wide, 2 deep;   h40:10,6  a hexagon socket 10 across, 6 deep
    x25:3[,n]  a hole of radius 3 across, right through, or n of them from the middle outward
    o0:3,30,6,5[,90]  six holes of radius 3 on a circle of radius 30, 5 deep, in the end at 0
    y0:12,2,1,30,50   twelve radial slots in the end at 0, 2 wide, 1 deep, from radius 30 to 50
    p0..9:K.Chrome    another finish from 0 to 9;  p0..9:K.Steel,20 only further out than 20
Other bodies: `~R r: x,y,z x,y,z ...` a bar of radius r bent with radius R through points measured from the start of rod 0, `~R r/i` a tube, `~R r+i` one that is hollow only where it is straight;  `+2` the design's solid 2, its edges broken.
"""
import math, re
import bmesh
from mathutils import Matrix, Vector
import small as S


def corner(a, b, c, w, round_):
    """Corner b between a and c, broken or rounded by w."""
    u, v = [(q[0]-b[0], q[1]-b[1]) for q in (a, c)]; lu, lv = math.hypot(*u), math.hypot(*v); wu, wv = min(w, .49*lu), min(w, .49*lv); p, q = (b[0]+u[0]*wu/lu, b[1]+u[1]*wu/lu), (b[0]+v[0]*wv/lv, b[1]+v[1]*wv/lv)
    return [p, tuple(.25*p[i]+.25*q[i]+.5*b[i] for i in (0, 1)), q] if round_ else [p, q]


def outline(text):
    """[(along, out, how the points round it go in and out)], and how many of those points the grooves need."""
    corners = []; between = {}; n = 0
    for w in text.split():
        if w[0] == 'n': continue
        m = re.fullmatch(r'(-?[\d.]+)/([\d.]+)(?:([cr])([\d.]+))?', w)
        if m: corners.append((float(m[1]), float(m[2]), m[3], float(m[4] or 0)))
        else: between.setdefault(len(corners)-1, []).append(w)
    out = []
    for i, (z, r, how, w) in enumerate(corners):
        a, b = corners[i-1], corners[(i+1) % len(corners)]; out += [(*p, None) for p in (corner(a, (z, r), b, w, how == 'r') if how else [(z, r)])]
        to = b; way = 1 if to[0] > z else -1; R = lambda x: r+(to[1]-r)*(x-z)/(to[0]-z)
        for g in between.get(i, ()):
            kind, at, args = re.fullmatch(r'([gtk])([-\d.]+):([\d.,]+)', g).groups(); args = [float(x) for x in args.split(',')]; at = [float(x) for x in at.split('..')]
            if kind == 'g': wide, deep = args; e = min(.3*wide, deep); out += [(at[0]+way*x, R(at[0])-way*y, None) for x, y in ((-wide/2, 0), (-wide/2+e, deep), (wide/2-e, deep), (wide/2, 0))]
            elif kind == 't':
                pitch, deep = args; k = round((at[1]-at[0])/pitch); at = at[::way]; pitch = (at[1]-at[0])/k
                out.append((at[0], R(at[0]), None))
                for j in range(k): out += [(at[0]+(j+.5)*pitch, R(at[0])-way*deep, None), (at[0]+(j+1)*pitch, R(at[0]), None)]
            else:
                many, deep, p = int(args[0]), args[1], int(args[2]); n = many*p; form = {2: (0, 1), 3: (0, 1, 1), 4: (0, .75, 1, .75)}[p]; at = at[::way]; e = way*deep; form = [deep*f for f in form]
                out += [(at[0], R(at[0]), None), (at[0]+e, R(at[0]), form), (at[1]-e, R(at[1]), form), (at[1], R(at[1]), None)]
    return out, n


def sides(r, many=False):
    """Corners round by size: 12 or 16 under 15 mm across, 24 up to 60, then 32 and more, as few as leave its seats within half a millimetre. `many`: a part with a thread, or one that stands in dozens."""
    return 12 if r < 4.5 or many and r < 7.5 else 16 if r < 7.5 or many and r < 15 else 24 if r < 30.1 else 32 if r < 110 else 36 if r < 150.1 else 40 if r < 190 else 48


def body(text, many=False):
    """The closed mesh of one outline, along +Z, metres; its corners start on +X."""
    first = re.match(r'n(\d+) ', text); rows, need = outline(text); n = int(first[1]) if first else need or sides(max(r for _, r, _ in rows), many or ' t' in text); verts = []; at = []; faces = []
    for z, r, form in rows:
        if r < 1e-6: at.append([len(verts)]*n); verts.append((0, 0, z/1000)); continue
        at.append(list(range(len(verts), len(verts)+n)))
        for i in range(n): q = (r-(form[i % len(form)] if form else 0))/1000; g = math.tau*i/n; verts.append((q*math.cos(g), q*math.sin(g), z/1000))
    for a, b, p, q in zip(at, at[1:]+at[:1], rows, rows[1:]+rows[:1]):
        split = p[2] is not q[2]                                  # where the grooves for the fingers run out no face is flat
        for i in range(n):
            f = list(dict.fromkeys((a[i-1], a[i], b[i], b[i-1])))
            if len(f) == 4 and split: faces += [f[:3], [f[0], *f[2:]]]
            elif len(f) > 2: faces.append(f)
    return S.mesh(verts, faces)


def slab(x0, x1, y0, y1, z0, z1, turn=0.):
    m = S.mesh([(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [(0, 1, 2, 3), (4, 5, 6, 7), *((i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4))]); m.transform(Matrix.Rotation(turn, 4, 'Z')); return m


def rod(r, a, b, n=0, turn=0.): m = S.lathe([(a, 0), (a, r), (b, r), (b, 0)], n or max(8, sides(1000*r)//2)); m.transform(Matrix.Rotation(turn, 4, 'Z')); return m


def features(text, lo, hi):
    """(the tools to cut, the finishes) of a body that runs from lo to hi, out to `wide`."""
    tools, paint = [], []
    for w in text.split():
        kind, at, args = re.fullmatch(r'([fshxoyp])([-\d.]+):(.*)', w).groups(); at = [float(x)/1000 for x in at.split('..')]; z = at[0]
        if kind == 'p': k = args.split(','); paint.append((at[0], at[1], k[0], float(k[1])/1000 if k[1:] else 0)); continue
        a = [float(x) for x in args.split(',')]; mm = [x/1000 for x in a]; into = lambda deep: (z-.002, z+deep) if abs(1000*z-lo) < abs(1000*z-hi) else (z-deep, z+.002)
        if kind == 'f':
            many = int(a[1]) if a[1:] else 2; tools += [slab(mm[0]/2, mm[0]/2+.05, -.1, .1, at[0], at[1], math.tau*(i+.5)/many+math.radians(a[2] if a[2:] else 0)) for i in range(many)]
        elif kind == 's': tools.append(slab(-.1, .1, -mm[0]/2, mm[0]/2, *into(mm[1])))
        elif kind == 'h': tools.append(rod(mm[0]/2/math.cos(math.pi/6), *into(mm[1]), 6))
        elif kind == 'x':
            many = int(a[1]) if a[1:] else 0
            for i in range(many or 1): m = rod(mm[0], 0 if many else -.4, .4); m.transform(Matrix.Rotation(math.radians(a[2] if a[2:] else 0)+math.tau*i/max(1, many), 4, 'Z')@Matrix.Translation((0, 0, z))@Matrix.Rotation(math.pi/2, 4, 'Y')); tools.append(m)
        elif kind == 'o':
            for i in range(int(a[2])): g = math.tau*i/a[2]+math.radians(a[4] if a[4:] else 0); m = rod(mm[0], *into(mm[3])); m.transform(Matrix.Translation((mm[1]*math.cos(g), mm[1]*math.sin(g), 0))); tools.append(m)
        elif kind == 'y': tools += [slab(mm[3], mm[4], -mm[1]/2, mm[1]/2, *into(mm[2]), math.tau*i/a[0]) for i in range(int(a[0]))]
    return tools, paint


def bend(points, R, steps=4):
    """The points of a path, every corner a bend of radius R, or as wide as its legs allow."""
    P = [Vector(p) for p in points]; out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = (a-b), (c-b); g = u.angle(v); cut = min(R/math.tan(g/2), .48*u.length if a is not P[0] else .95*u.length, .48*v.length if c is not P[-1] else .95*v.length)
        if math.pi-g < .02: out.append(b); continue
        r = cut*math.tan(g/2); u.normalize(); v.normalize(); mid = b+(u+v).normalized()*r/math.sin(g/2); k = max(2, math.ceil((math.pi-g)/(math.pi/2)*steps)); s, e = b+u*cut-mid, b+v*cut-mid; turn = s.angle(e)
        out += [mid+(s*math.sin((1-i/k)*turn)+e*math.sin(i/k*turn))/math.sin(turn) for i in range(k+1)]
    return out+[P[-1]]


def bar(points, r, R, n=0, over=0., steps=4, tip=True):
    """A round bar along a path, its ends broken. `over`: how far it runs past both ends."""
    P = bend(points, R, steps) if R else [Vector(p) for p in points]; d, e = (P[0]-P[1]).normalized(), (P[-1]-P[-2]).normalized(); P[0] = P[0]+d*over; P[-1] = P[-1]+e*over; w = min(.15*r, .0015) if tip else 0; n = n or sides(1000*r, True); radius = [r]*len(P)
    if w: P = [P[0], P[0]-d*w, *P[1:-1], P[-1]-e*w, P[-1]]; radius = [r-w, r, *[r]*(len(radius)-2), r, r-w]
    side = None; verts = []
    for i, p in enumerate(P):
        t = ((p-P[max(0, i-1)]).normalized()+(P[min(len(P)-1, i+1)]-p).normalized()).normalized(); side = (t.cross(Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))) if side is None else side-t*side.dot(t)).normalized(); out = side.cross(t)
        verts += [p+radius[i]*(out*math.cos(math.tau*(j+.5)/n)+side*math.sin(math.tau*(j+.5)/n)) for j in range(n)]
    return S.mesh(verts, [(i*n+j, i*n+(j+1) % n, i*n+n+(j+1) % n, i*n+n+j) for i in range(len(P)-1) for j in range(n)]+[list(range(n)), list(range(n*(len(P)-1), n*len(P)))])


def legs(points, r, wide):
    """Straight bores for the long legs of a bent bar: out through its two ends, short of every bend."""
    P = [Vector(p) for p in points]; out = []
    for i, (a, b) in enumerate(zip(P, P[1:])):
        d = (b-a).normalized()
        if (b-a).length > 8*wide: out.append(bar([a if not i else a+2*wide*d, b if i == len(P)-2 else b-2*wide*d], r, 0, 12, tip=False)); m = out[-1]; m.transform(Matrix.Translation(d*(-.002 if not i else .002 if i == len(P)-2 else 0)))
    return out


ROUND_1 = {
    '284': '0/24.5 2.5/27.5 g10.5:3,1.8 18/27.5 21/22.8 27/22.8c1 27/18c1.2 0/18c1.2 | f-1..19.5:47.63,6',
    '155': '0/20c1.5 g18:3,1.2 44/20 48/17.6 892/17.6 896/20 g922:3,1.2 940/20c1.5 940/12.6 0/12.6',
    '156': '0/20c1.5 g18:3,1.2 40/20 44/17.6 356/17.6 360/20 g382:3,1.2 400/20c1.5 400/12.6 0/12.6',
    '154': '0/0 0/12c2 t2.2..6.6:2.2,.9 t1593.4..1597.8:2.2,.9 1600/12c2 1600/0',
    '159': '0/0 0/15c1.5 75/15 75/19c1 g80:3,1.6 85/19c1.5 85/13 82.5/11 82.5/0',
    '160': '0/0 0/7 1.2/10.4 3.6/12 18/12c.8 18/0 | o0:2.5,0,1,3',
    '177': '0/0 0/3 0.9/5 2.2/6 3.8/6 4.6/4.9 8/4.9 9/6 9/9c.8 13/9c.8 13/6 70/6c.5 70/0 | p-1..8.9:K.Chrome o70:3.4,0,1,4',
    '189': '-20/0 -20/6c1 0/6 0/12c1.2 g10:3,1.5 22/12 25/9.8 84/9.8 87/12 116/12c1.5 116/0 | f92..106:20',
    '193-E': '0/0 0/10.5 1/12.8 3/14.2 g8:2,1.2 g13:2,1.2 20/14.2c.8 20/0',
    '193-D': ['0/0 0/16 2.5/19 k3.5..13.5:8,2,4 15/19 18/14 18/0', '-53/0 -53/4.9c.8 t-46..-26:5,.4 4/4.9 4/0'],
    '198-C': '-10.5/0 -10.5/6c1 0/6 0/19.5 2/22 g8.5:7,3 15.5/22 17.5/19.5 31.5/19.5c1.2 31.5/0',
    '198-E': 'n24 0/0 0/29 3/32 58/32 72/22 72/15.5 90/15.5 93/13.9 155/13.9 158/15.5 168/15.5 180/10.5 180/0',
    '197': '0/70c2 20/70 20/59.5 54/59.5 57/57.1 262/57.1 265/59.5 314/59.5c2 314/50c2 0/50c3',
    '322-A': ['0/0 0/8c1 t42..60:3.6,.8 66/8 66/0', '~20 8: 0,60,0 0,527,0 45,527,0'],
    '322-B': ['0/0 0/8c1 t50..65:3.75,.8 68/8 68/0', '~20 8: 0,62,0 0,335,0 -50,335,0'],
    '329': '-5/0 -5/3 -3.9/6.2 -1.8/8 0/8c.6 0/4 15.5/4c.7 15.5/0 | s-5:2.2,1.8',
    '340': '0/0 0/14 41/14 44/11.2 57/11.2 60/14 82/14c1.5 82/0',
    '341': '0/14c.8 0/18c1 g6:2.6,1.5 g12:2.6,1.5 18.5/18 20.5/15 27/15 29/18 30.5/18 30.5/0 18/0 18/14',
    '342': '-105.5/0 -105.5/12 -102.5/15 -93.5/15c1 -93.5/9 -79.5/9 -79.5/15c1 -62/15 -59/11.5 -24/11.5 -21/15 0/15c1.2 0/8 28/8c1.2 28/0 | f-17..-4:25',
    '349-G': '0/11.8c.6 14/11.8c.6 14/9c.4 0/9c.4',
    '480': '-4/34 -4/69.5 0/69.5 0/150c3 14/150c3 14/124 g31:11,9 g55:11,9 80/124c3 80/105 32/105 32/102 14/102 14/57 22/57 22/50 14/50 14/34',
    '481': '0/42c.6 5.5/42c.6 5.5/32.5c.4 0/32.5c.4',
    '485': ['0/100c1 4/100c1 4/76c1 0/76c1', '1: 0/0 0/5 g8:2,1 g13:2,1 24/5c.5 24/0'],
    '488': '0/63c.6 3/63c.6 3/58 1.9/56.5 1.9/44 3/42 3/39 6/39c.6 6/32.5 0/32.5',
    '491': '0/62c.5 g4:2.6,2.4 8/62c.5 8/28 0/28c.5 | p-1..9:K.Steel,58.5',
    '492': '0/6c.7 g4:2,.9 17/6c.7 17/3.2c.5 0/3.2c.5',
    '493': '0/84c1 7/84c1 7/36c1 0/36c1',
    '495': '0/57c.5 9/57c.5 9/43c.5 0/43c.5',
    '496': '0/84c1.5 g10:9,3.2 20/84c1.5 20/34c1.5 0/34',
    '497': '0/0 0/3c.6 45/3 45/8.8 46.2/10 g49:1.8,1.1 52.2/10 54.4/8 55/4.6 55/0',
    '498': '0/28 0/54c1 5/54 5/40 g9.5:5,3 15/40c1.5 15/28',
    '489-B': '0/17.5c.4 318/17.5c.4 318/16.2 0/16.2',
    '807': 'n56 0/228c1.5 41/228c1.5 41/178 32/184 9/184 0/178',
    '816': '0/275c3 16/275 20/272 100/272 104/275 120/275c3 120/215c3 0/215c3',
    '809': '0/241c1 33.6/241c1 33.6/229c1 0/229c1',
    '808': 'n64 0/297 8/300 14/295 28/295 34/300 39/300 42/297 42/242 0/242',
    '810': 'ball',
    '815': '0/0 0/16.3 47.5/16.3c1.5 47.5/0 | h47.5:14,7',
    '818': '0/155c2 g38:26,8 76/155c2 76/56c2 0/56',
    '820': '0/25.2c1 50/25.2c1 50/20.2c1 0/20.2c1',
    '826': '0/0 0/5c.8 t44..58:2.8,.5 61/5 61/8.6 62.2/10 65.5/10 66.5/6.6 71/6.6c.5 71/0 | f61..66:17.32,6',
    '832': '0/40c2 78/40 84/37 494/37 500/40 572/40c2 572/26.5c2 0/26.5c2',
    '836': 'n20 0/23.2c.8 3/23.2 3/26.5c.7 6.5/26.5c.7 6.5/23.8 22.5/23.8c.8 22.5/20.2c.6 g13:5,1 0/20.2c.6 | x13:2,2',
    '840': 'n20 0/23.2c.8 21/23.2 21/26.5c.7 24.5/26.5c.7 24.5/23.8 40.5/23.8c.8 40.5/20.2c.6 g12:5,1 0/20.2c.6 | x12:2,2',
    '837': '0/0 0/20c1.5 47/20 50/17 82/17 85/20 131/20c1.5 131/0',
    '403': '0/13.5c.6 3/13.5c.6 3/10c.5 0/10c.5',
    '405': '0/9c.6 g9:5,.9 18/9c.6 18/6c.5 0/6c.5',
    '406': '0/21c.5 4/21c.5 4/13.5c.4 0/13.5c.4',
}

ROUND_2 = {
    '415': '0/0 0/16c1.2 8/16c1.2 8/10 89/10c.8 89/8 102.5/8c1.2 102.5/0 | f-1..5:28 h0:14,5',
    '416': '0/13c.5 2.5/13c.5 2.5/8c.4 0/8c.4',
    '417': '0/12.6 1.4/14 8.6/14 10/12.6 10/8c.8 0/8c.8 | f-1..11:25.87,8 y10:4,3,2.6,6,16',            # castle nut: the tab of its washer bends into a slot
    '422': '0/0 0/25c.6 g3:2.6,1.8 6/25c.6 6/0 | p-1..7:K.Steel,23.5',
    '431': '0/15.5c.7 g5:3.4,.9 10/15.5c.7 10/12.5c.5 0/12.5c.5',
    '433': '0/23.5c1 4/23.5c1 4/15.5c.8 0/15.5c.8',
    '452': '0/0 0/14.2 0.8/15 8/15c1 8/9 14/9 14.8/7.6 18.2/7.6 19/9 30/9c.8 30/8 72/8c1.3 72/0 | h72:8,5',
    '474': '0/0 0/4.3 1.8/5.8 40/5.8 40/12c.7 43/12c1 43/0 | s43:2.6,1.4 x6:1.5',
    '523': '0/35.8 1.5/38 6.5/38 8/35.8 8/30c.8 0/30c.8 | f-1..9:70.21,8 y0:4,8,4,33,40',
    '543': '-2/0 -1.8/18 -1.2/34 -0.6/42 0.2/46 1.6/47 25.8/47c.8 25.8/44.5 2/44.5 1.6/40 0.9/31 0.2/16 0/0',
    '561': '0/0 0/3.8 1.8/5.2 42.5/5.2 42.5/11c.6 45/11c.9 45/7.5 44.2/7 44.2/0 | h44.2:5,3',
    '534': '0/0 0/20 2.5/23 2.5/42 0/45 0/61 3/64 9/64 12/61 12/50 9.4/48 9.4/36 12/34 12/20 9.4/18 9.4/0',
    '715': '~25 12.5/10.2: 0,0,0 0,-183.8,685.8 -60,-199.3,743.8 -390,-199.3,743.8 -450,-183.8,685.8 -450,0,0',
    '716': '~25 12.5+10.2: 0,0,0 0,385.1,0 -35,422.1,0 -415,422.1,0 -450,385.1,0 -450,0,0',
    '719': '0/18.5c1 40/18.5c1 40/15c.8 g20:6,1.2 0/15c.8 | x20:2,2',
    '723': '0/0 0/28c.6 2.5/28 2.5/11 55.5/11 55.5/28 58/28c.6 58/0 | o0:5.6,19.3,4,3 o58:5.6,19.3,4,3',
    '724': '0/0 0/5c.7 94/5c.7 94/0 | o94:1.5,0,1,3',
    '728': '0/0 0/22c.6 g3.2:2,.9 g7.2:2,.9 10.8/22 12.7/19.6 12.7/0',
    '713': ['0/0 0/6c1 g70:3,1 g78:3,1 346/6 354/8.6 371/8.6 371/0', '1: n16 0/0 0/12c1.2 20/12c1.2 20/0'],
    '714': '0/0 0/11c.8 25/11 25/13.5c.6 31/13.5c1.2 31/10.6 30/10.2 30/7.8 31/7.4 31/0 | f26.5..32:23.4,6',
    '712': '0/0 0/10.8c.7 g4:2.4,1 g11:2.4,1 15/10.8c.7 15/0',
    '711': '0/10.5c.4 30/10.5c.4 30/8.5c.4 0/8.5c.4',
    '710': ['n20 0/0 0/9 3/13.5 60/13.5 63/16 97/16 100/13.5 154/13.5 155.5/15 172.6/15 174/13.6 174/0', '1: n16 0/0 0/12c1.2 20/12c1.2 20/0'],
    '704': '0/0 0/2.9 1.6/4.5 24/4.5 24/7.5c.7 28/7.5c.7 28/4.5 g73:4,1.2 100.5/4.5 102/3 102/0',
    '706': '0/0 0/7.8c.7 7/7.8 7/10.5c.5 g9.4:1.8,.9 12/10.5c.8 12/0',
    '708': '0/15c1.2 60/15 63/13 236/13 239/15 620/15c1.2 620/0 585/0 585/11 0/11c.8',
    '733': '0/0 0/1.8 .9/3.2 2.4/4 7.5/4 7.5/7.5c.5 11.5/7.5c.5 11.5/4 12/4 12/0',
    '731': 'n16 0/0 0/8c1.5 600/8c1.5 600/0',
    '754': '0/0 0/8c.8 24/8 24/10 35/10 35/16c.8 38/16c.8 38/12 62.2/12 62.2/10 185/10 185/8 219/8c1.2 219/0',
    '760': '-20/0 -20/4c.7 0/4 0/7c.6 12/7 14/5.7 80/5.7 82/7 136/7c.6 136/0 | f-.5..9:12',
    '761': '0/0 0/7c.8 8/7 9.5/5.8 20.5/5.8 22/7 30/7c.8 30/0',
    '755': '0/19c.3 1.4/19c.3 1.4/12c.3 0/12c.3',
    '762': 'n20 0/12c1 g9:5,2 g18:5,2 g27:5,2 36/12c1 36/7c.6 0/7c.6',
    '765': '0/0 0/6c.7 10/6c.8 10/0',
    '767': '0/0 0/36c1 5/36c1 5/0 | o0:4.5,24,6,6',
    '769': '0/0 0/20c.8 4/20c.8 4/17 k6..22:8,2,4 25/17c1.6 25/0',
    '773': '~14 13.9: 0,0,0 0,0,90 0,170,236 0,170,296',
    '779-B': '0/51c1 4.5/51c1 4.5/48c.5 0/48c.5',
    '790': '-14/0 -14/3c.5 0/3 0/4c.6 45/4 46/3.2 64/3.2 65/4 98/4c.8 98/0',
    '791': '0/0 0/4.6 1.2/5.2 1.2/8.2 0/8.8 0/9.9c.6 11.8/9.9c.6 11.8/8.8 10.6/8.2 10.6/6 11.8/5.4 11.8/0',
    '792': '0/0 0/9.9c.7 18/9.9 18/13 24/13c.6 24/11 22.4/10.4 22.4/7 24/6.4 24/0 | o24:1,8.7,4,3',
    '795': '0/0 0/1.6 2.4/3 10/3 10/6c.6 k11.2..16.8:8,.8,2 18/6c.9 18/0 | s18:1.6,1.4',
    '782': '0/0 0/4c.7 9.5/4 9.5/7c.7 g20:3,1.2 42/7 48/9 61.5/9c1 61.5/0 | p-1..41.9:K.Steel',
    '787': '0/12.5c.7 21/12.5c.7 21/10c.5 g14.5:4,.8 0/10c.5 | x14.5:1.5,2',
    '785': '0/0 0/10c1 194/10 198/7.8 308/7.8 312/10 506/10c1 506/0',
}

ROUND_3 = {
    '607': '0/20c1 7/20c1 7/12 38/12c.8 38/8c.6 g18:6,1 0/8c.6',
    '639': '0/18c.5 2.6/18 2.9/15 4/15 4.3/18 10.8/18 12/16.4 12/12c.5 0/12c.5 | f3.5..13:31.18,6',
    '619': '0/0 0/4c.7 24/4 25.5/3.2 170/3.2 171.5/4 196/4c.7 196/0',
    '640': '0/0 0/2.2 1/3 18/3 18/5c.5 20/5c.6 20/0 | s20:1.4,.9',
    '627': '0/10c.6 31/10c.6 31/8c.4 g15.5:5,.5 0/8c.4 | x15.5:1.5,2',
    '625': 'n20 -4/0 -4/5 -3/7.5 -1.4/9 0/9c.5 0/5 6/5 6/10c.6 10/10c.6 10/5 24/5c.9 24/0 | h-4:7,3.6',
    '624': '1.3/0 1.3/5.6 0/6.6 0/7.4 1.2/9 4/9c.6 4/4 19.6/4 20.3/4.6 21/3.4 21.8/4.2 24/2.2 24/0 | s24:1.4,3.6',
    '635': '-32/0 -32/4c.7 0/4 0/8c1 30/8 32/6.9 120/6.9 122/8 347.1/8c1 347.1/0',
    '634': '0/0 0/13.2 1.8/15 18.2/15 20/13.2 20/0 | o0:2,9.5,4,4',
    '632': '0/21.2c.8 20/21.2 23/18 307/18 310/21.2 330/21.2c.8 330/15.5c.4 0/15.5c.4',
    '633': ['n20 0/0 0/12c1.2 20/12c1.2 20/0', '1: n20 0/0 0/10 14/10 14/18c1.2 g19:3,1.4 24/18c1.2 24/15.5 34/15.5c.8 34/0'],
    '636': '0/0 0/15.5c.8 25/15.5 25/18 33.6/18 35/16.4 35/0 | f25..36:31.18,6',
    '630': '0/16c.5 2.5/16c.5 2.5/8c.4 0/8c.4',
    '629': '0/0 0/5.6 3/8 68/8 70/6.7 105/6.7 107/8 166/8 166/11c.8 172/11c1.3 172/0 | s172:2.6,1.8',
    '641': '0/0 0/5c.9 43/5 43/8c.6 47/8c1.1 47/0 | s47:2.2,1.5',
    '662': '0/0 0/5c.6 4.6/5 5.4/3.9 8/3.9 8.8/5 12/5c.6 12/3 15.5/3c.6 15.5/0 | f-1..12.5:8.7,6',
    '660': '2/0 2/4 0/4.6 0/6c.4 8/6c.6 8/3.5 38/3.5 38/5.5 41.5/3.6 41.5/0',
    '677': '0/0 0/3.5c.5 10/3.5 10/6c.5 g15:2,1 21.6/6 23.6/5 24.5/3.2 24.5/0',
    '855': '0/8c.6 12/8c.6 12/5.1c.5 g6:2.6,.7 0/5.1c.5',
    '879-L': '-3/0 -3/7c.8 0/7c.5 0/4 20/4c.8 20/0 | s-3:1.8,1.2',
    '861': '0/0 0/9.5c.9 6/9.5c.9 6/7.2 5/6.8 5/0 | o5:1.3,4.4,2,2',
    '867-A': '0/0 0/4c.7 t4..24:4,.4 54/4 56/3.3 345/3.3 347/4 363.7/4c.7 363.7/0',
    '867-B': '0/0 0/4c.7 t4..20:4,.4 42/4 44/3.3 252/3.3 254/4 276/4c.7 276/0',
    '874': '0/0 0/10c1 80/10 80/13 84.5/13 84.5/10 117/10 119/8.5 148/8.5 150/10 206.5/10 206.5/0',
    '879-C': '0/12c.6 315/12 315/16c1 325.7/16c1 325.7/12 340/12c.6 340/9c.5 0/9c.5 | f314.9..326:29',
    '906-A': 'n20 0/22c1 14/22 t18..138:20,4.5 149/22c1.5 149/12c1 0/12c1',
    '918-E': '0/35c1.5 13/35 17/27 88/27 92/35 105/35c1.5 105/8.5c1.2 0/8.5c1.2',
    '906-C': '0/0 0/18.6c1 84/18.6c1 84/0',
    '906-D': 'n20 0/0 0/2.2 1/3.3 6/6 g39.3:2.6,1.2 48/6 48/10.5c.8 60/10.5c.8 60/0 | p-1..5.9:K.Chrome',
    '906-G': '0/0 0/4.8 1.6/6 17.5/6c1.2 17.5/0 | o17.5:1.8,0,1,6',
    '919-K': '0/0 0/12 3/14 g11:3,1.2 g19:3,1.2 35/14c1.2 35/0 | o35:4,0,1,12',
    '926': '0/118c1.5 35/118 35/130c2 55/130c2 55/112 146/112 151/118 165/118c2 165/100 0/100',
    '927-B': '0/0 0/19.5c1.5 80/19.5c1.5 80/6 110/6c1 110/0',
    '934-A': '0/0 0/8 2/10 2/15 0/17 0/23 2/27.6 5/30 15/30c1.5 15/8.3 40/8.3c1.2 40/0',
    '934-B': '0/30c1.5 12/30 16/23.5 64/23.5 68/30 80/30c1.5 80/6.3c1.2 0/6.3c1.2',
    '946': '-38/0 -38/10c1.2 0/10 0/22c2 24/22 28/18.5 238/18.5 242/22 315/22c2 315/0 | f3..20:38',
    '947': 'n20 0/22.1 0/30c1.5 g12:6,2.6 g26:6,2.6 44/30 51.5/27.5 55/21 55/16 52.8/15 52.8/9 55/8 55/0 38/0 38/22.1',
    '977-E': '0/0 0/8.3c1.2 51/8.3 54/6.3 199/6.3 202/8.3 214.8/8.3 229.8/4c1 229.8/0',
    '954': '0/0 0/8.6 1.2/10.8 2.6/11.5 4.3/11.5 4.3/8.1 9.7/8.1c.8 9.7/0',
    '955': '0/0 0/5.4 2.6/8 k50..170:16,.5,2 k345..400:16,.5,2 447.4/8 450/5.4 450/0',
    '965': '0/5.4c.4 0/13.6c.7 9/13.6c.7 9/12.4 7.9/11.8 7.9/9.9 9/9.4 9/5.4c.4',
    '966': '0/0 0/5c.7 23.5/5 23.5/7.5c.5 28/7.5c1 28/0 | s28:1.9,1.5',
    '969': '0/0 0/3.8 1.2/7.5 2.6/9.5 4/9.5c.5 4/5.5 20.4/5.5c1 20.4/0 | h0:6,3.8',
    '970-D': '-4/0 -4/5 -2.4/8 0/8c.5 0/5 61/5c.8 61/0 | h-4:6,6',
    '970-E': '0/0 0/5c.7 8/5 9.5/4.1 48/4.1 49.5/5 52.5/5 52.5/9c.6 55.5/9c.9 55.5/0 | s55.5:2,1.3',
    '973-B': '0/0 0/8c1.2 430/8 434/6.7 1050/6.7 1054/8 1110/8 1114/6.7 1536/6.7 1540/8 1970/8c1.2 1970/0',
    '977-H': 'n20 0/15.2c.8 g5:3,1.2 g19:5,1.15 28.5/15.2c.8 28.5/12.5c.6 10/12.5 10/8.2 0/8.2c.6',
    '977-F': '0/14.4 3/16.3 g10:3,1.4 g19:3,1.4 29/16.3c1.2 29/8.5c.7 0/8.5c.7',
    '978-E': '-12/0 -12/6c.8 0/6 0/8.3c.8 35/8.3 35/10.8 36.6/10.8 51/4c1 51/0 | s51:3,12',
}

SETS = [ROUND_1, ROUND_2, ROUND_3]
ALL = {k: v for s in SETS for k, v in s.items()}
SEATS = '836 840 719 712 767 787 607 627 855 919-K 977-H 977-F'.split()         # bushes and what else sits all over: a groove for grease or a grip may take some of the seat
PLAIN = r'\b(bush|spacer|sleeve|washer|dowel|pin|liner|ball|seal|coil|felt ring|boot ring|contact ring|crush ring|brake plate|cable tube|cable pipe|pull bar|glide button|(?<!rubber )foot$|plug|plunger|hoop|stick tube|headrest post|rod|shaft)\b'          # kinds that are plain in reality too: broken edges, a real bore, and a bush its groove for oil
