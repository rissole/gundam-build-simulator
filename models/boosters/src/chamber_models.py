"""Chamber groups 03 and 04. All dimensions in booster metres.

blender -b --factory-startup --python-exit-code 1 --python models/boosters/src/chamber_models.py -- chamber
Add drawing numbers after chamber for a check without export.
"""
import sys
sys.path.insert(0, 'models/boosters/src')
from boosters import *
import chamber as C
from curved import broken, field, steps, rings


def tracks():
    """Sweep the inner wall past each vertical slot, rising groove and end stop.

    At the entry the preceding roller's seat is directly above the next
    opening. Their top and bottom edges need matching vertices on both sides
    of each radial seam. The schematic omits those splits.
    """
    i, f, o = C.RIN, C.RFLOOR, C.ROUT
    z, top, h = C.Z0, C.Z1, C.H
    end, low, a = C.HOME, C.LOW, C.HALF
    def section(t, mouth):
        rim = [(o,z),(o,top),(i,top)]
        if mouth:
            return rim+[(i,end+h),(f,end+h),(f,end-h),(i,end-h),
                        (i,low+h),(f,low+h),(f,z)]
        d = C.climb(t)
        return rim+[(i,d+h),(f,d+h),(f,d-h),(i,d-h),(i,z)]

    faces = []
    def pt(t, p):
        return C.bell_pt(C.pol(t, *p))

    for start in C.ring_of(4):
        angles = [-a, 0, a, C.RISE[0], *steps(C.RISE[0], C.RISE[1], 4)[1:],
                  84, 90-a]
        # At a wall's end a neighbouring wall may meet halfway along an edge.
        def edge(t, u, v):
            extra = []
            if t in (a,90-a) and u[1] == v[1] == z and {u[0],v[0]} == {i,o}:
                extra.append((f,z))
            if t in (-a, a, 90-a) and u[0] == v[0]:
                for b in (low-h,low+h,end-h,end+h):
                    if min(u[1],v[1]) < b < max(u[1],v[1]):
                        if u[0] == i or (u[0] == f and b == low-h and t == a):
                            extra.append((u[0],b))
            return [pt(start+t,p) for p in [u,*sorted(extra,reverse=u>v),v]]
        for t, w in zip(angles, angles[1:]):
            left, right = (section(v,w<=a) for v in (t,w))
            for j in range(len(left)):
                faces.append(edge(t,left[j-1],left[j])+edge(w,right[j],right[j-1]))
        for t, b, e in ((-a,z,low+h),(a,z,low-h),(a,end-h,end+h)):
            faces.append(edge(t,(i,b),(i,e))+edge(t,(f,e),(f,b)))
    return ('faces',faces)


def prepare(ids):
    if 'BP-151' in ids:
        C.one('BP-151').add[0].spec = tracks()
    if 'BP-156' in ids:
        # The wedge's slant face seats across the whole width of BP-151.
        C.one('BP-156').add[0].spec = D.solid(C.wedge(96))


def screw_ring(o):
    # Shallow recesses above and below the helical tracks. Leave a continuous
    # rib underneath every roller, and full metal at the catch and dowel.
    def place(a,z,d):
        return C.bell_pt(C.pol(a,d,z))
    cutters = []
    for start in C.ring_of(4):
        for a,b,z,w in [(6,34,.164,.211),(56,84,.079,.126)]:
            cutters.append(field(r,o,lambda a,z,d:(a,z,d),
                                 steps(start+a,start+b,4),[z,w],
                                 .485,.496,(.6,.005),place))
    r.cut(o,*cutters)


def wedge_ring(o):
    # The heavy side is relieved between screw positions. The raised perimeter
    # and intervening ribs carry the flat seating lands around the entire rim.
    def place(a,z,d):
        x,y,_ = C.pol(a,d)
        return x+C.WO[0],y+C.WO[1],z
    cutters = []
    for a in C.ring_of(16,11.25):
        x,y,_ = place(a,-1.94,.50)
        n = C.BUP
        lo = C.BAX[0][2]+(.24-n[0]*x-n[1]*y)/n[2]
        if lo > -2.014: continue
        cutters.append(field(r,o,lambda a,z,d:(a,z,d),steps(a-8,a+8,4),
                              [lo+.027,-1.956],.490,.504,(.8,.006),place))
    r.cut(o,*cutters)

    def arrow(p,n):
        x,y,z = p
        theta = math.degrees(math.atan2(y,x))-C.ARROW
        return abs(theta)<3.4 and -1.951<z<-1.937 and math.hypot(x,y)>.474 and n.z>-.05
    r.paint(o,'K.Ochre',arrow)


def flange(o):
    """Dished seats between the screw pads on both flanges."""
    cutters = []
    def place(a,radius,z):
        return C.pol(a,radius,z)
    for n,lo,hi,z,d in [(16,.407,.466,-1.916,-1.925),(8,.188,.264,-1.369,-1.356)]:
        for a in C.ring_of(n,180/n if n==16 else 0):
            u = 180/n-4.4
            cutters.append(field(r,o,lambda a,r,z:(a,r,z),
                                  steps(a-u,a+u,4),[lo,hi],
                                  d,z,(1,.006),place))
    r.cut(o,*cutters)

    # The left wedge indexes nine positions further around the 16-hole
    # pattern. Its two stripes bracket the arrow. One stripe marks the right.
    def index(p,n):
        theta = math.degrees(math.atan2(p.y,p.x))-C.ARROW
        if not (-1.936 < p.z < -1.919 and math.hypot(p.x,p.y)>.477 and abs(n.z)<.05):
            return False
        distance = lambda deg:abs((theta-deg+180)%360-180)
        return distance(0)<2.4 or 2.6<distance(202.5)<7.2
    r.paint(o,'K.Ochre',index)


def jacket(o):
    # Ten raised ribs bridge the sloping wall. Leave space round the two
    # ports and start above the mating ring so the ears can still turn.
    def place(a,z,d):
        return C.pol(a,.173+(z+1.290)*(.100/.170)+d,z)
    ribs = [field(r,o,lambda a,z,d:(a,z,d),steps(a-8,a+8,4),[-1.232,-1.153],
                  .006,-.002,(1.7,.009),place)
            for a in C.ring_of(12) if a not in (C.SENSE,C.TAP)]
    r.join(o,*ribs)
    cutters = []
    # Leave broad lands at the eight radial feeds, the seal grooves and
    # bayonet ears. Sink the exposed web below the vanes between the feeds.
    for a in C.ring_of(8,22.5):
        cutters.append(field(r,o,lambda a,z,d:(a,z,d),steps(a-16,a+16,5),
                              [-1.329,-1.282],.200,.209,(1,.004),
                              lambda a,z,d:C.pol(a,d,z)))
    r.cut(o,*cutters)
    # Split the short faces at the junction with the cone into the triangles
    # used in export. On a non-planar rim a quad can otherwise turn inwards.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def vane(o):
    if o.name == 'BP-166':
        # The two flat tenons locate a double-tapered blade. Keep the
        # centre web at full stock thickness and taper the edges to 1.55 mm.
        u,v = math.sin(C.V6), math.cos(C.V6)
        # At full blade length the inclined trailing corner projects
        # 0.082 mm through both slot floors. Dress back to the tenon faces.
        section = [(-10.45,-.05),(-7,-.30),(-1,-1.5),(10.45,-1.5),
                   (10.45,.05),(7,.30),(1,1.5),(-10.45,1.5)]
        def place(x,a,b):
            y = (u*a+v*b)/1000
            return C.plus(C.pol(15,x), C.pol(105,y,-1.066+(v*a-u*b)/1000))
        r.swap(o,rings(r,o,[[(x,a,b) for a,b in section] for x in (.180,.258)],place))
        r.join(o,*[build(D.solid(g),r.parts[o.name].home) for g in C.one(o.name).add[1:]])
    else:
        # Leave the peg bosses, bottom rail and the two bearing faces intact.
        def place(x,z,y):
            return C.plus(C.pol(30,x),C.pol(120,y,z))
        for k in (-1,1):
            r.cut(o,field(r,o,lambda x,z,d:(x,z,d),[.309,.343],[-.923,-.908],
                          .002*k,.007*k,(.004,.004),place))


def valve(o):
    r.body(o)
    broken(o,.0018,least=.009)
    r.holes(o)
    # The shallow casting recesses leave two full-width radial webs along
    # the spindle. Both the staple and its saddle sit below these recesses.
    def place(a,z,d):
        return C.plus((*C.VALVE,0),C.pol(a,d,z))
    for a in (90,180,270,360):
        r.cut(o,field(r,o,lambda a,z,d:(a,z,d),steps(a-22,a+22,7),
                      [-.966,-.919],.041,.050,(5,.005),place))


SHAPES = {'151':screw_ring,'156':wedge_ring,'157':flange,'162':jacket,
          '166':vane,'178':vane,'185':valve}


if __name__ == '__main__':
    sys.stdout.reconfigure(line_buffering=True)
    name,*pick = sys.argv[sys.argv.index('--')+1:]
    sys.argv = sys.argv[:sys.argv.index('--')]
    assert name == 'chamber'
    ids = ['BP-'+k for k in pick or SHAPES]
    prepare(ids)
    r = Run('boosters_'+name,ids)
    r.relieve(*[pn for pn in ids if pn in ('BP-151','BP-156','BP-162')])
    for pn in ids:
        print('shape',pn)
        r.shape(pn,SHAPES[pn[3:]])
    if pick:
        bad = r.bad[:]
        for pn in ids:
            print(pn,triangles(r[pn].data),'limit',r.limit(pn))
            got = r.check(pn,r[pn].data)
            print(*got,sep='\n')
            bad.extend(got)
        ended(bad)
    else:
        r.finish(sheet=False)
