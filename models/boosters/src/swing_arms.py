"""Booster swing arm forgings and split bearings, groups 13 and 14.

blender -b --factory-startup --python-exit-code 1 --python models/boosters/src/swing_arms.py -- arm_blocks
Use arm_bearings for the axle end. Add drawing numbers for a check without saving.
Dimensions in mm. The shop machines the beam and cups in booster axes. The
hinge sleeve and drop beam seats stand upright in robot axes.
"""
import sys
sys.path.insert(0, 'models/boosters/src')
from boosters import *
from curved import rings, broken
import arms


def pocket(o, axis, level, depth, extents, clip=10, booster=False):
    """Octagonal lightening pocket, sloping into the floor. Depth has a sign."""
    u, v, a, b = extents
    bevel = min(4, abs(depth)*.6)
    def place(s, x, y):
        p = [x/1000, y/1000]
        p.insert(axis, s/1000)
        return D.kit.to_robot(tuple(p)) if booster else tuple(p)
    def row(h, side):
        x, y, l, t = u+side, v-side, a+side, b-side
        c = clip-side*.55
        return [(h, i, j) for i,j in [(x+c,l),(y-c,l),(y,l+c),(y,t-c),
                                      (y-c,t),(x+c,t),(x,t-c),(x,l+c)]]
    return rings(r, o, [row(level-math.copysign(2,depth),0),
                         row(level+depth,bevel)], place)


def corners(o):
    """Matching tangs pushed into the two ends of the box girder."""
    r.body(o)
    broken(o, .002, least=.018)
    outer = o.name == 'BP-371'
    s = 1 if outer else -1
    dies = []
    for y, d in ((480, 7), (600, -7), (527, 5), (583, -5)):
        a, b = (720, 838) if abs(d) == 7 else (560, 680)
        lo, hi = sorted((s*a,s*b))
        # Leave the face unbroken at each dowel, the stop and both screw rows.
        area = (-815,-753,-169,-84) if y == 600 and not outer else (lo,hi,-190,-47)
        dies.append(pocket(o,1,y,d,area,16,True))
    if outer:
        for x,d in ((2606,8),(2700,-8)):
            dies.append(pocket(o,0,x,d,(-1697,-1601,13722,13843),16))
            for z in (13100,13320):
                dies.append(pocket(o,0,x,d,(-1693,-1603,z+36,z+184),14))
        # The foot and elbow keep their full section on both returns.
        for z in (13096,13319,13542):
            dies.append(pocket(o,1,-1810,8,(2620,2686,z,z+168),11))
    r.cut(o,*dies)
    r.holes(o)


def hook(o):
    """Lead the beam into the lips, keeping the hardened seat replaceable."""
    r.body(o)
    broken(o,.004,least=.023)
    dies = []
    for y,d in ((-3020,7),(-2550,-7)):
        dies.append(pocket(o,1,y,d,(905,990,14279,14457),15))
    # Two screw ears on the high side. The third screw enters lower down.
    dies.append(pocket(o,0,-920,7,(-633,-517,-89,-22),12,True))
    for y in (-2970,-2797):
        dies.append(pocket(o,2,14190,8,(902,972,y,y+155),12))
    for y in (-2943,-2778):
        dies.append(pocket(o,0,890,6,(y,y+144,14204,14237),9))
    r.cut(o,*dies)
    r.holes(o)


def hinge(o):
    """Three relieved arcs in the barrel leave a rib to each long screw.
    Keep both bush bores and the central gear flange undisturbed."""
    r.body(o)
    broken(o,.0015,least=.03)
    dies = []
    for z in (13100,13320):
        dies.append(pocket(o,0,2590,-6,(-1691,-1550,z+39,z+181),15))
    # Radial milling paths on the free half, away from the grease nipple.
    for z in (13077,13370):
        for start in (66,128,190):
            def place(h,a,rad):
                u,v=arms.cs(a)
                return (arms.HX+u*rad/1000,arms.HY+v*rad/1000,h/1000)
            dies.append(rings(r,o,[[(h,a,rad) for a,rad in
                         ((start,124),(start+4,104),(start+44,104),(start+48,124))]
                         for h in (z,z+168)],place))
    r.cut(o,*dies)
    r.holes(o)


def cheek(o):
    """Paired ribs on either side of the beam. Keep a wide bridge over the
    axle, and machine lands at the through screws on the outer face."""
    r.body(o)
    broken(o, .0016, least=.020)
    outer = o.name == 'BP-383'
    s = 1 if outer else -1
    dies = []
    for p,d in ((s*900,-s*5),(s*860,s*5)):
        for z in (-254,-112):
            dies.append(pocket(o,0,p,d,(302,466,z,z+118),19,True))
    if not outer:
        dies.append(pocket(o,0,-900,5,(-404,-234,-34,52),15,True))
    r.cut(o,*dies)
    r.holes(o)
    # Leave machined rings around the counterbores.
    r.paint(o, 'K.Steel', lambda point,n:
            abs(n.dot(Vector(arms.bv(arms.X)))) > .995 and
            abs(abs((point-Vector(arms.MID)).dot(Vector(arms.bv(arms.X)))) - .882) < .003)


def bearing_sections(pn):
    """Sew the separate drawing wedges of each axial slice into a single
    sleeve section. Keep the original depths and all planes of the outline.
    Sample the inside arc at every liner corner and halfway between them."""
    piece = D.of(pn)[0][1].piece
    sections = []
    if pn == 'BP-385':
        centre = [(.20,-.024),(-.20,-.085),(-.20,-.30),(.20,-.30)]
        layers = [(arms.cupline,180,360), (arms.cupline,180,360), (centre,209,351)]
        ends = [(.76,.797),(.823,.86),(.797,.823)]
    else:
        layers = [(arms.capline,8,180),(arms.capline,8,180),(arms.capmid,0,180)]
        ends = [(.76,.797),(.823,.86),(.7975,.8225)]
    i = 0
    for (polygon,start,end),(lo,hi) in zip(layers,ends):
        n = len(arms.shoe(lo,hi,polygon,start,end))
        slices = piece.add[i:i+n]
        i += n
        outline = [polygon[j] for j in range(len(polygon)) if
                   start < math.degrees(math.atan2(polygon[j][1],polygon[j][0]))%360 < end]
        a = lambda q: math.degrees(math.atan2(q[1],q[0]))%360
        def radial(angle,radius):
            return tuple(radius*v for v in arms.cs(angle))
        outer = [radial(start,arms.ray(polygon,start+.0001)),
                 *sorted(outline,key=a), radial(end,arms.ray(polygon,end-.0001))]
        arc = [radial(t,.155) for t in reversed([start,*[t for t in range(0,360,6) if start<t<end],end])]
        rows = [[D.kit.to_robot((p,q,z)) for q,z in outer+arc] for p in (lo,hi)]
        faces = rows+[[v,w,y,x] for (v,w),(x,y) in zip(*[zip(row,row[1:]+row[:1]) for row in rows])]
        section = D.kit._hull(rows[0]+rows[1],lambda p,cells=slices:max(c.depth(p) for c in cells), faces)
        section.spec = ('faces',faces)
        sections.append(section)
    piece.add[:i] = sections


def axle_end(o):
    """Machine a single 310 mm bore through all three webs. Six-degree
    chords register with the twelve-degree chords of the bronze liners."""
    r.body(o)
    broken(o,.0009,least=.030)
    r.holes(o)
    dies = []
    if o.name == 'BP-385':
        # Keep the cheek contact lands beyond 80 mm either side of centre.
        # The two pockets leave a 60 mm rib below the axle.
        for p,d in ((760,6),(860,-6)):
            for y in (-80,30):
                dies.append(pocket(o,0,p,d,(y,y+50,-251,-193),9,True))
        for q,d in ((-200,7),(200,-7)):
            dies.append(pocket(o,1,q,d,(776,844,-225,-143),10,True))
        for y in (-126,12):
            dies.append(pocket(o,2,-300,7,(774,846,y,y+114),13,True))
    else:
        # The flat on the short ear is the washer seat. Only the crown and
        # the triangular shoulders on each side can be relieved.
        for y in (-106,10):
            dies.append(pocket(o,2,190,-6,(768,852,y,y+105),12,True))
        for p,d in ((760,4),(860,-4)):
            for y in (-129,92):
                dies.append(pocket(o,0,p,d,(y,y+42,137,166),8,True))
        dies.append(pocket(o,1,200,-5,(772,848,46,86),9,True))
    r.cut(o,*dies)


BEARINGS = {'383':cheek, '384':cheek, '385':axle_end, '387':axle_end}
BLOCKS = {'371':corners, '382':corners, '375':hinge, '395':hook}


if __name__ == '__main__':
    sys.stdout.reconfigure(line_buffering=True)
    name, *pick = sys.argv[sys.argv.index('--')+1:]
    sys.argv = sys.argv[:sys.argv.index('--')]
    group = {'arm_blocks':BLOCKS, 'arm_bearings':BEARINGS}[name]
    ids = ['BP-'+k for k in pick or group]
    for pn in ids:
        if pn in ('BP-385','BP-387'):
            bearing_sections(pn)
    r = Run('boosters_'+name, ids)
    r.relieve(*ids)
    for pn in ids:
        r.shape(pn, group[pn[3:]])
    if pick:
        bad = r.bad[:]
        for pn in ids:
            print(pn,triangles(r[pn].data),'limit',r.limit(pn))
            got = r.check(pn, r[pn].data)
            print(*got,sep='\n')
            bad.extend(got)
        ended(bad)
    else:
        r.finish(sheet=False)
