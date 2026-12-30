"""The pauldron's outer armour. Level axes: robot x, y, z in metres, as the brief's tables give them."""
import sys, math; sys.path.insert(0, 'models/arms/src')
from arms import *
from curved import *

r = Run('arms_pauldron_skins')
CO, SI = math.cos(math.radians(18.5)), math.sin(math.radians(18.5))


def at(x, y, z): x -= 2.45; z -= 14.4; return CO*x+SI*z, y, CO*z-SI*x            # a level place in arm axes


def boards(o, *keep):
    """Start from these of the drawing's solids, its flat plates: the functions below fold the walls, and the drawing has those too now."""
    p = r.parts[o.name]
    drawn = p.piece.add
    p.piece.add = [drawn[i] for i in keep]
    try:
        r.body(o)
    finally:
        p.piece.add = drawn


def even(o):
    """The same faces in fewer, wider triangles: beside slivers 3 mm wide and 900 long the check's search for the nearest point is 0.7 mm out."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.dissolve_limit(bm, angle_limit=1e-4, verts=list(bm.verts), edges=list(bm.edges))
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def slab(o, line, y0, y1, small=None):
    """A closed solid: the outline in level (x, z) from y0 to y1; small, of as many corners, is its outline at y1."""
    return rings(r, o, [[(x, y0, z) for x, z in line], [(x, y1, z) for x, z in small or line]], at)


def offsets(line, widths):
    """Mitres at the intersection of successive parallel wall faces."""
    edges = []
    for a,b,w in zip(line,line[1:]+line[:1],widths):
        x,z = (a[1]-b[1])/math.dist(a,b), (b[0]-a[0])/math.dist(a,b)
        edges.append((x,z,w))
    result = []
    for (x,z),(u,v,t),(a,b,w) in zip(line,edges[-1:]+edges[:-1],edges):
        det = u*b-v*a
        result.append((x+(t*b-v*w)/det,z+(u*w-t*a)/det))
    return result


def corner(o, outline, i, width, y0=-1, y1=1):
    """Cut a y-parallel corner back by equal distances on the adjoining edges, from y0 to y1."""
    x,z = outline[i]
    def point(j, d):
        a,b = outline[j % len(outline)]
        k = d/math.hypot(a-x,b-z)
        return x+k*(a-x), z+k*(b-z)
    a,b = point(i-1,width), point(i+1,width)
    r.cut(o, slab(o, [(2*x-a[0],2*z-a[1]),(2*x-b[0],2*z-b[1]),
                      (2*a[0]-b[0],2*a[1]-b[1]),(2*b[0]-a[0],2*b[1]-a[1])], y0,y1))


def facet(o, a, b, y, c, side=1, reach=.02, limit=None, runout=False, shelf=False):
    """Take c off the edge from a to b (the part to the left) at the outer face y; side is the way that face looks along Y.
    shelf: other metal lies outside the edge, more than c under the face, and stays whole."""
    e = math.hypot(b[0]-a[0], b[1]-a[1]); u = (b[0]-a[0])/e, (b[1]-a[1])/e; n = -u[1], u[0]; a, b = (a[0]-reach*u[0], a[1]-reach*u[1]), (b[0]+reach*u[0], b[1]+reach*u[1]); k = .01
    P = [(-k, side*k), (-k, -side*c), (0, -side*c), (c+k, side*k)] if shelf else [(-k, side*k), (-k, -side*(c+k)), (c+k, side*k)]
    def end(q,d,h):
        x,z = q[0]+n[0]*d, q[1]+n[1]*d
        if limit is not None and x > limit:
            z += (limit-x)*u[1]/u[0]
            x = limit
        if runout and q == b:
            x -= u[0]*d
            z -= u[1]*d
        return at(x, y+h, z)
    return rings(r, o, [[end(q,d,h) for d,h in P] for q in (a,b)], lambda *p: p)


def rounded(line, radius, steps, shrink=0):
    """Tangent arcs about fixed centres for the mouth and floor of a bay."""
    out = []
    for a, b, c in zip(line[-1:]+line[:-1], line, line[1:]+line[:1]):
        p = Vector(b)
        u, v = (Vector(a)-p).normalized(), (Vector(c)-p).normalized()
        half = u.angle(v)/2
        centre = p + (u+v).normalized()*(radius/math.sin(half))
        start = p + u*(radius/math.tan(half)) - centre
        turn = math.copysign(math.pi-2*half, v.cross(u))
        for i in range(steps+1):
            angle = math.atan2(start.y, start.x) + turn*i/steps
            out.append((centre.x+(radius-shrink)*math.cos(angle),
                        centre.y+(radius-shrink)*math.sin(angle)))
    return out


def bay(o, line, face, depth, radius=.024, steps=9, taper=.005, place=at):
    sign = math.copysign(1, depth)
    return rings(r, o, [[(x, face+sign*h, z) for x, z in rounded(line, radius, steps, d)]
                        for h, d in [(-.003, -.003*taper/abs(depth)), (abs(depth), taper)]], place)


def skirt(s, edge, lift):
    def make(o):
        boards(o, 0)
        L = [(4.126, 14.258), (3.552, 14.386), (3.707, 13.28+lift),
             (3.918, 13.11+lift), (4.126, 13.36+lift)]
        # The entire raised side is one blank. Mill back to the two rim depths.
        r.join(o, slab(o, L, s*.61, s*edge))
        # Fade the fold to a narrow edge break where the boot seats.
        r.cut(o, rings(r, o, [[(4.136, s*(edge+.01), z), (4.136, s*(edge-c-.01), z),
                               (4.116-c, s*(edge+.01), z)]
                              for z, c in [(13.2,.006), (13.61+lift,.006),
                                           (13.69+lift,.035), (14.40,.035)]], at))
        r.cut(o, *(facet(o, L[i], L[i+1], s*edge, .006, s, .06) for i in range(4)))
        for i in (0,2,3,4):
            corner(o, L, i, .005 if i==2 else .006)
        r.cut(o, facet(o, L[4], L[0], s*.61, .006, -s))
        broken(o, .006, angle=50)
        corner(o, L, 1, .007)
        r.cut(o, slab(o, [(3.5,13),(4.106,13),(4.106,14.5),(3.5,14.5)],
                      s*.60, s*(edge-.10)))
        r.cut(o, *(facet(o, L[i], L[i+1], s*(edge-.10), .006, -s, limit=4.106)
                   for i in range(4)))
        # The leg's lower end, inner side: a 39 degree edge.
        corner(o, [(4.106,14.0),(4.106,13.11+lift+.188*.25/.208),L[4]], 1, .004, s*.60, s*(edge-.10))
        r.cut(o, slab(o, offsets(L,[.014]*4+[.020]), s*.60, s*(edge-.04)))
        h = 13.69+lift
        bays = [[(3.61,14.265),(3.761,14.231),(3.761,h-.091),(3.726,h-.091)],
                [(3.795,14.043),(3.942,14.043),(3.942,h+.057),(3.795,h+.057)],
                [(3.979,14.181),(4.080,14.159),(4.080,h-.091),(3.979,h-.091)],
                [(3.748,h-.128),(4.075,h-.128),(4.075,h-.216),(3.981,h-.321),(3.748,h-.321)]]
        r.cut(o, *(bay(o, line, s*(edge-.04), s*.015, .018) for line in bays))
        r.holes(o)
    return make


def tip(s, edge, lift, deep):
    def make(o):
        boards(o, 0)
        def line(points):
            return [(x, z+lift) for x, z in points]
        L = line([(3.75,13.12),(3.94,13.05),(4.20,13.32),(4.20,13.66),(3.75,13.32)])
        back = s*(edge-deep)
        r.join(o, slab(o, L, back, s*(edge+.005)))
        r.cut(o, *(facet(o, L[i], L[(i+1)%5], s*(edge+.04), width, s, .06)
                   for i, width in enumerate([.020,.020,.020,.010,.006])))
        r.cut(o, *(facet(o, L[i], L[(i+1)%5], back, .006, -s, .04)
                   for i in range(5)))
        for i in (0,1,2,4):
            corner(o, L, i, .006)
        broken(o, .006, angle=50)
        corner(o, L, 3, .009)
        # Hollow after breaking the outside. Leave the sloping lid only over
        # the last 60 mm, meeting the plate on exactly the same plane.
        left, mid, right, top_right, _ = offsets(L,[.012]*4+[0])
        floor = 13.66+lift - .060*.34/.45 - .012*math.hypot(.45,.34)/.45
        opening = [(3.72,left[1]+.03*.07/.19),mid,right,top_right,
                   (4.14,floor),(4.14,13.70+lift),(3.72,13.70+lift)]
        r.cut(o, slab(o, opening, back-s*.01, s*edge))
        # The lid's free end: its lower edge along y, and its inner edge at the back.
        root = 4.188, floor+.048*.34/.45
        corner(o, [(4.14,14.5),(4.14,floor),root], 1, .004, back-s*.01, s*edge)
        r.cut(o, facet(o, (4.14,floor), root, back, .004, -s, limit=root[0]))
        # The ribs between pockets carry the three flush screws. Every pocket ends
        # 5 mm or more inside the skirt's flat, which starts 6 in from its outline.
        pockets = [
            [(3.782,13.236),(3.918,13.131),(3.912,13.207),(3.782,13.277)],
            [(3.848,13.343),(3.851,13.282),(3.985,13.217),(4.108,13.3475),
             (4.011,13.420),(3.965,13.420)],
            [(4.090,13.405),(4.114,13.405),(4.114,13.548),(4.090,13.530)]]
        r.cut(o, *(bay(o, line(p), s*edge, s*.014, k, 16, .004)
                   for p,k in zip(pockets,(.016,.016,.011))))
        r.holes(o)
    return make


def cheek(o):
    boards(o, 0)
    L = [(2.626,14.803),(3.31,14.474),(4.067,14.30),(4.067,14.672),
         (3.323,15.34),(2.626,15.335)]
    a,b,c = offsets(L,[.020,.020,0,0,0,.020])[:3]
    r.join(o, slab(o, [(2.626,15.31),*L[:3],c,b,a,(2.646,15.31)], .625,.76),
           slab(o, [(2.626,15.322),(3.31,15.322),(3.31,15.302),(2.626,15.302)], .680,.745),
           slab(o, [(3.298,15.322),(3.31,15.316),(4.055,14.613),
                    (4.041,14.598),(3.296,15.302)], .680,.745))
    r.cut(o, *(facet(o, a, b, .782, .030 if i<2 else .006)
               for i,(a,b) in enumerate(zip(L,L[1:]+L[:1]))))
    corner(o, L, 2, .007)
    broken(o, .006, angle=50)
    bays = [[(2.685,14.84),(2.959,14.71),(2.959,14.951),(2.685,15.092)],
            [(2.856,15.074),(3.070,14.964),(3.278,14.964),(3.278,15.26),(2.856,15.26)],
            [(3.026,14.679),(3.299,14.551),(3.299,14.899),(3.072,14.899)],
            [(3.357,14.768),(3.568,14.768),(3.568,14.988),(3.425,15.122),(3.357,15.122)],
            [(3.435,14.519),(3.567,14.489),(3.567,14.711),(3.435,14.711)],
            [(3.686,14.459),(3.858,14.420),(3.858,14.7),(3.686,14.858)],
            [(3.977,14.387),(4.034,14.374),(4.034,14.556),(3.977,14.556)]]
    r.cut(o, *(bay(o, p, .740, .020, .021, 7) for p in bays))
    r.holes(o)
    # The end wall grows out of the existing lower return. Leave its
    # last 20 mm alone where it meets the shelf.
    r.join(o, slab(o, [(4.047,14.338),(4.067,14.338),
                       (4.067,14.600),(4.047,14.600)], .625,.756),
           slab(o, [(4.047,14.316),(4.067,14.312),
                    (4.067,14.348),(4.047,14.348)], .631,.756))
    r.cut(o, facet(o,(4.047,14.596),(4.047,14.346),.625,.006,-1,reach=0),
          facet(o,(4.067,14.600),(4.047,14.600),.625,.004,-1,reach=0))
    even(o)


def brow(o):
    # The new stamping includes its top fold, sloping return and end block.
    r.body(o)
    fold_edges(o,.0035)
    r.holes(o)
    even(o)


r.as_drawn(683, "the roof return and the sloping return are already folded into the stamping")
r.plain(683, 'one ochre fold over the roof and the slope', '+Y -Y +X +Z')
r.plain(681, 'the cheek is a continuous stamping under the brow', '+Y -Y')
def clipped(x, X, y, Y, c):
    return [(x+c,y),(X-c,y),(X,y+c),(X,Y-c),(X-c,Y),(x+c,Y),(x,Y-c),(x,y+c)]


def roof(o, a, b, thickness):
    boards(o, 0, 4, 5, 6, 7)
    length = math.dist(a,b)
    u, v = (b[0]-a[0])/length, (b[1]-a[1])/length

    def place(t, d, y):
        return at(a[0]+u*t-v*d, y, a[1]+v*t+u*d)

    for s in [-1,1]:
        r.cut(o, facet(o, b, a, s*.694, .014, s, .06),
              facet(o, (a[0],a[1]-thickness), (b[0],b[1]-thickness), s*.694, .006, s, .06))
    # Cut each longitudinal arris in section, including the acute ridge.
    for (x,z), sign in [(a,1),(b,-1)]:
        for dz,k in [(0,-1),(-thickness,1)]:
            def point(t,h):
                return x+sign*u*t, z+dz+sign*v*t+k*h
            w = .010 if sign*v*k > 0 else .006
            r.cut(o, slab(o, [point(-.01,-.01),point(.01+w,-.01),point(-.01,.01+w)],
                          -.71,.71))
    broken(o, .006, angle=70 if v else 50)
    for lo, hi, low, high in [(-.14,.14,-.14,.14),(.43,.65,.45,.655),(-.65,-.43,-.655,-.45)]:
        r.join(o, rings(r, o, [[(t, d, y) for t,y in
                                clipped(.045+i,length-.045-i,lo+i,hi-i,.040-.586*i)]
                               for d,i in [(-.003,-.004667),(.009,.014)]], place))
        shift = -thickness*v
        r.cut(o, bay(o, [(.055+shift,low),(length-.055+shift,low),
                         (length-.055+shift,high),(.055+shift,high)],
                     -thickness*u, .036, .042, 6, .006, place))
    r.holes(o)


def slope(o):
    roof(o, (3.335,15.395), (4.048,14.722), .091)


def top(o):
    roof(o, (2.627,15.394), (3.329,15.394), .064)


def nose(o):
    r.body(o)
    for x,s in [(3.970,1),(4.026,-1)]:
        r.cut(o, slab(o, [(x-s*.01,14.63),(x+s*.022,14.63),(x-s*.01,14.598)], -.005,.49))
    outline = [(3.970,14.287),(4.026,14.287),(4.026,14.62),(3.970,14.62)]
    for i in (0,1):
        corner(o, outline, i, .006)
    for y,side in [(.003,-1),(.48,1)]:
        r.cut(o, *(facet(o,a,b,y,.006,side)
                   for a,b in zip(outline,outline[1:]+outline[:1])))
    broken(o, .006, angle=50)
    for x,s in [(3.970,1),(4.026,-1)]:
        def place(y, d, z):
            return at(d,y,z)
        r.cut(o, bay(o, clipped(.04,.445,14.51,14.60,.020), x, s*.010, .009, 10, .004, place),
              bay(o, [(.03,14.33),(.30,14.33),(.30,14.47),(.03,14.47)],
                  x, s*.004, .022, 16, .004, place))
    r.holes(o)


r.relieve(683, 690, 693, 696)
r.shape(690, tip(1, .84, .11, .20))
r.shape(693, tip(-1, .90, 0, .20))
r.shape(688, skirt(1, .84, .11))
r.shape(691, skirt(-1, .90, 0))
r.shape(683, brow)
r.shape(681, cheek)
r.shape(695, slope)
r.shape(694, top)
r.shape(696, nose)
r.plain(688, 'the leg keeps a calm side, and its boot covers the lower third', '+Y')
r.plain(691, 'the leg keeps a calm side, and its boot covers the lower third', '-Y')
r.finish(grow={'AR-683': .06, 'AR-681': .125, 'AR-688': .20, 'AR-691': .26, 'AR-690': .21, 'AR-693': .21})
