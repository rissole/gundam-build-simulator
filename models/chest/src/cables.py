"""The chest's cables, leads and straps (made.py, set cables).

A cable follows the design's own rods. Its corners become bends as wide as such a cable takes, or as its legs allow; the short knuckles the design draws in its corners go.
CABLE says what its ends are, in the order of the design's lines: b bare copper strands, p a small plug with ribs, s a slim one, n nothing (it ends inside something), x nothing and no boot either. What the design draws at an end,
a box or a thicker rod, becomes a plug with finger grooves, and the cable leaves it through a ribbed boot.
A strap is a woven band: ribs along it, thin edges, its ends doubled and stitched. STRAP gives the line of its middle and the way its width points, robot millimetres.
"""
import math
import numpy as np
from mathutils import Vector
import small as S
from chest import boolean
import outlines as O

CABLE = {                       # number: (radius of its bends in mm, its ends, sides)
    '194': (95, 'bb', 10), '192': (95, 'bb', 10), '193': (95, 'bb', 10), '191': (80, 'bb', 10), '190': (90, 'bb', 10), '193-F': (60, 'bb', 10), '906-E': (60, 'xp', 10), '906-H': (6, 'bb', 8),
    '846': (45, 'sp', 8), '847': (60, 'nx', 12), '829': (18, 'ss', 8), '824': (40, 'ss', 8), '466': (60, 'sn', 10), '467': (20, 'pn', 8), '469': (25, 'xx', 8), '524': (30, 'nn', 8), '544': (30, 'pp', 8),
    '749-B': (18, 'nn', 8), '778-B': (12, 'nnnn', 8), '778-A': (14, 'sn', 8), '778-C': (14, 'nn', 8), '798': (18, 'nnnn', 8), '674': (12, 'pp', 8), '675': (20, 'nn', 8), '688': (5, 'xx', 8), '879-D': (25, 'xxxxxs', 8), '894-C': (30, 'xsxxxx', 8)}

TIGHT = {'847': {0: {3: 20, 4: 20}}, '190': {0: {4: 40}}, '674': {0: {1: 3}}, '829': {0: {1: 9, 3: 6}}, '906-H': {0: {1: 6, 2: 6}}, '778-A': {0: {5: 5}}, '906-E': {0: {1: 12, 2: 20}}, '894-C': {2: {1: 4, 2: 4, 3: 4}}}          # corners that have no room for that: line, corner, its own radius

SMOOTH = {'675': (1,)}                               # plugs whose sides all bear on something: no finger grooves, counted as the design counts its boxes

THROUGH = {'191': (9, 19)}                           # a coil: the line goes round through the design's corners from the first to the second, not inside them

LAID = {'688'}                                       # it bends over the top of the tunnel's wall and leaves the drawn corners there

ASIDE = {'191': {15: 2, 16: 5, 17: 10, 18: 16, 19: 22}}      # mm along X: the coil's end lies beside its beginning, not in it


def bent(P, R, own=None, through=None):
    """The path with its bends."""
    if through:
        a, b = through; b = min(b, len(P)-2); P = [Vector(q) for q in P]; coil = []
        for i in range(a, b):
            p, q, r, s = P[i-1], P[i], P[i+1], P[i+2]; u, v = (r-p).normalized()*(r-q).length, (s-q).normalized()*(r-q).length
            for t in (0, 1/3, 2/3): coil.append(q*(2*t**3-3*t*t+1)+u*(t**3-2*t*t+t)+r*(3*t*t-2*t**3)+v*(t**3-t*t))
        return O.bend([*P[:a], coil[0]], R, 3)[:-1]+coil+O.bend(P[b:], R, 3)
    if not own: return O.bend(P, R, 3)
    P = [Vector(q) for q in P]; out = [P[0]]; mid = [P[0], *[(a+b)/2 for a, b in zip(P[1:], P[2:-1])], P[-1]]                    # each corner alone, between the middles of its legs
    for i in range(1, len(P)-1): out += O.bend([mid[i-1], P[i], mid[i]], own.get(i, 1000*R)/1000, 3)[1:-1]
    return out+[P[-1]]


def chains(rods):
    """The lines of a cable: [(radius, [points])] from its rods (start, end, radius), knuckles left out."""
    ends = [q for a, b, _ in rods for q in (a, b)]; far = lambda a, b: np.linalg.norm(a-b); out = []
    for i, (a, b, R) in enumerate(rods):
        if far(a, b) < 2.15*R and any(far((a+b)/2, q) < .0012 for j, (c, d, r) in enumerate(rods) if j != i and abs(r-R) < 1e-5 and far(c, d) > 2.2*R for q in (c, d)): continue
        for c in out:
            if abs(c[0]-R) > 1e-5: continue
            if far(c[1][-1], a) < .0025: c[1].append(b); break
            if far(c[1][-1], b) < .0025: c[1].append(a); break
        else: out.append((R, [a, b]))
    return out


def straight(P):
    """A path without the points that lie on the line between their neighbours."""
    P = [Vector(q) for q in P]; out = [P[0]]
    for a, b in zip(P[1:], P[2:]):
        u, v = a-out[-1], b-a
        if u.length > 1e-5 and v.length > 1e-5 and u.angle(v) > .02: out.append(a)
    return out+[P[-1]]


def strands(at, way, r, L, n=6):
    """The bare end of a cable: strands laid round one another, a little twisted."""
    way = Vector(way); side = way.cross(Vector((0, 0, 1)) if abs(way.z) < .9 else Vector((1, 0, 0))).normalized(); up = way.cross(side); rows = max(2, round(L/r/.45)); V = []
    for i in range(rows+1):
        for j in range(2*n): g = math.tau*j/2/n+.25*i; q = r*(.80 if j % 2 else .64)*(1 if i < rows else .93); V.append(Vector(at)+way*(L*i/rows)+q*(math.cos(g)*side+math.sin(g)*up))
    k = 2*n; return S.mesh(V, [t for i in range(rows) for j in range(k) for t in ((i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k), (i*k+j, (i+1)*k+(j+1) % k, (i+1)*k+j))]+[tuple(range(k)), tuple(range(rows*k, rows*k+k))])


def turned(at, way, line, n):
    """A lathe outline of (along, out) in metres, stood at `at` along `way`."""
    m = S.lathe(line, n); m.transform(Vector((0, 0, 1)).rotation_difference(Vector(way)).to_matrix().to_4x4()); m.transform(__import__('mathutils').Matrix.Translation(Vector(at))); return m


def boot(at, way, r, room):
    """Three ribs and a taper round the cable where it leaves its plug: bends there no tighter than it should."""
    L = min(5.*r, .8*room); q = [1.75, 1.6, 1.45]; line = [(-.4*r, 0), (-.4*r, 1.9*r)]
    for i, k in enumerate(q): a, b = L*(i+.12)/3.2, L*(i+.72)/3.2; line += [(a, k*r), (b, k*r), (b+.04*L, 1.18*r), (L*(i+1.05)/3.2, 1.18*r)]
    return turned(at, way, [*line, (L, 1.12*r), (L, 0)], 10), L


def plug(at, way, r, f=1., room=1.):
    """A small round plug on the end of a cable: grip ribs, and a shoulder it is pushed by."""
    L = min(5.2*r, .8*room); k_ = L/5.2/r; q = lambda k: r*(1+(k-1)*f); return turned(at, way, [(a if a == L else a*k_, b) for a, b in [(0, 0), (0, q(1.25)), (.12*r, q(1.4)), (1.2*r, q(1.4)), (1.2*r, q(1.7)), (1.7*r, q(1.7)), (1.85*r, q(1.45)), (2.1*r, q(1.45)), (2.25*r, q(1.7)), (2.75*r, q(1.7)), (2.9*r, q(1.45)), (3.15*r, q(1.45)), (3.3*r, q(1.7)), (3.8*r, q(1.7)), (L, q(1.15)), (L, 0)]], 12), L


def collar(L, R):
    """A thicker rod at a cable's end, as an outline for outlines.body, millimetres: a knurled sleeve, or a plain short one."""
    c = min(1.2, .1*R); return f'0/0 0/{R-c} {c}/{R} {L-c}/{R} {L}/{R-c} {L}/0' if L < .9*R else f'0/0 0/{R-c} {c}/{R} k{.22*L}..{.7*L}:{16 if R > 9 else 12},{.055*R},2 {.76*L}/{R} g{.84*L}:{.06*L},{.07*R} {L-c}/{R} {L}/{.86*R} {L}/0'


def grip(lo, hi, way):
    """Finger grooves across the two wide sides of a plug's box: the tools."""
    lo, hi, way = np.array(lo), np.array(hi), np.abs(np.array(way)); i = int(way.argmax()); j, k = sorted((q for q in range(3) if q != i), key=lambda q: hi[q]-lo[q]); L = hi[i]-lo[i]; w = max(.0008, min(.0018, .06*L)); out = []; deep = min(.0012, .07*(hi[j]-lo[j]))
    for f, s in ((lo[j], 1), (hi[j], -1)):
        for z in (.34, .47, .60):
            c = lo[i]+z*L; V = []
            for e, q in ((-w, f-s*.001), (w, f-s*.001), (.55*w, f+s*deep), (-.55*w, f+s*deep)):
                for t in (lo[k]-.001, hi[k]+.001): p = [0, 0, 0]; p[i], p[j], p[k] = c+e, q, t; V.append(p)
            out.append(S.mesh(V, [(0, 2, 4, 6), (1, 3, 5, 7), *((2*a, 2*a+1, (2*a+3) % 8, (2*a+2) % 8) for a in range(4))]))
    return out


# --- straps -------------------------------------------------------------------------------------------------------------
def ribbon(line, wide, thick, R=4., ribs=5, closed=False, steps=3):
    """A woven band: line is [(point, the way its width points)] in mm, corners bent by R. Ribs along it, thin edges."""
    P = [Vector(p) for p, _ in line]; W = [Vector(w).normalized() for _, w in line]; path = O.bend(P, R, steps) if len(P) > 2 else P; rows = []
    for q in path:
        best = min(range(len(P)-1), key=lambda i: near(q, P[i], P[i+1])[0]); t = near(q, P[best], P[best+1])[1]; rows.append((q, (W[best]*(1-t)+W[best+1]*t).normalized()))
    m = 2*ribs; h = thick/2; e = wide/2-min(1.2, .1*wide); top = [(-e+2*e*(i-1)/(m-2), h if i % 2 else h-.32) for i in range(1, m)]; section = [(-wide/2, .3*h), *top, (wide/2, .3*h), (wide/2, -.3*h), *[(a, -b) for a, b in reversed(top)], (-wide/2, -.3*h)]; n = len(section); V = []; N = len(rows)
    for i, (q, w) in enumerate(rows):
        a, b = (rows[i-1][0], rows[(i+1) % N][0]) if closed else (rows[max(0, i-1)][0], rows[min(N-1, i+1)][0]); t = (b-a).normalized(); w = (w-t*w.dot(t)).normalized(); up = t.cross(w); V += [(q+w*u+up*v)/1000 for u, v in section]
    return S.mesh(V, [(i*n+j, i*n+(j+1) % n, ((i+1) % N)*n+(j+1) % n, ((i+1) % N)*n+j) for i in range(N if closed else N-1) for j in range(n)]+([] if closed else [tuple(range(n)), tuple(range(n*N-n, n*N))]))


def wound(rin, rout, wide, pitch, turns, c, off, n=24):
    """A roll of band round X at c, mm: a full ring, so that spool and frame find their seats, and in both its faces the gap between the turns, which runs out where the band leaves it, `off` degrees up."""
    at = lambda x, r, q: (Vector(c)+Vector((x, r*math.cos(q), r*math.sin(q))))/1000; o = math.radians(off); V = [at(x, r, o+math.tau*i/n) for i in range(n) for x, r in ((-wide/2, rin), (wide/2, rin), (wide/2, rout), (-wide/2, rout))]
    half = lambda a, b, h: [4*(i % n)+a for i in range(h, h+n//2+1)]+[4*(i % n)+b for i in range(h+n//2, h-1, -1)]
    m = S.mesh(V, [(4*i+j, 4*i+j+1, 4*((i+1) % n)+j+1, 4*((i+1) % n)+j) for i in range(n) for j in (0, 2)]+[f for h in (0, n//2) for f in (half(2, 1, h), half(0, 3, h))]); cut = []         # each face in two halves: fewer splits
    for s in (-1, 1):
        V = []; k = 12*turns
        for i in range(k+1): q = o-math.tau*(1-i/k)*turns; r = rout-pitch*turns*(1-i/k)-.4; V += [at(s*(wide/2+a), r+b, q) for a, b in ((.3, -.75), (.3, .75), (-.9, 0))]
        cut.append(S.mesh(V, [(3*i+j, 3*i+(j+1) % 3, 3*i+3+(j+1) % 3, 3*i+3+j) for i in range(k) for j in range(3)]+[(0, 1, 2), (3*k, 3*k+1, 3*k+2)]))
    boolean(m, cut, 'DIFFERENCE'); return m


def near(q, a, b): d = b-a; t = max(0, min(1, (q-a).dot(d)/d.dot(d))); return (a+d*t-q).length, t


def stitches(at, along, across, wide, long, rows=2, step=4.8, out=.55):
    """Rows of thread across a sewn end, and one down either side: small wedges that stand out of the band. at is the middle of the seam on the band's face, mm."""
    at, u, w = Vector(at), Vector(along).normalized(), Vector(across).normalized(); up = u.cross(w); out_ = []
    def bar(c, d, L): s = up.cross(d); return S.mesh([(c+d*a+s*b+up*z)/1000 for a, b, z in ((-L/2, -.8, -.6), (L/2, -.8, -.6), (L/2, .8, -.6), (-L/2, .8, -.6), (-.3*L, 0, out), (.3*L, 0, out))], [(3, 2, 1, 0), (0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)])
    k = max(2, round((wide-6)/step)); out_ += [bar(at+u*(long*(j/(rows-1)-.5) if rows > 1 else 0)+w*((i+.5)/k-.5)*(wide-6), w, .66*(wide-6)/k) for j in range(rows) for i in range(k)]
    k = max(1, round((long-3)/step)); out_ += [bar(at+w*s*(wide/2-3)+u*((i+.5)/k-.5)*(long-3), u, .66*(long-3)/k) for s in (-1, 1) for i in range(k)] if rows > 1 else []
    return out_


X = (1, 0, 0); STEEL = 'K.Steel'
def fold(line, off, a, b, wide, thick, ribs):
    """A second layer from a to b mm along the band's first straight, `off` away from its middle, and the seam through both."""
    (p, w), (q, _) = line[:2]; p, q, w = Vector(p), Vector(q), Vector(w).normalized(); u = (q-p).normalized(); up = u.cross(w); s = 1 if off > 0 else -1; c = p+u*(a+b)/2+up*(off+s*thick/2)
    return [ribbon([(p+u*a+up*off, w), (p+u*b+up*off, w)], wide, thick, ribs=ribs), *stitches(c-up*s*.3, u, w*s, wide, b-a-5, 3)]


def straps(k):
    """(meshes in robot metres, the design's solids to keep, [(finish, low corner, high corner)]) of one strap."""
    if k == '721':
        w = (0, -.2588, .9659); c = (-98.7, 13058.3); a, b = [[((s*213, *c), w), ((0, *c), w), ((-s*213, *c), w)] for s in (-1, 1)]
        return [ribbon(a, 35.6, 3, ribs=4), *fold(a, 2.6, 2, 46, 35, 2.6, 4), *fold(b, -2.6, 2, 46, 35, 2.6, 4)], (1, 2), [(STEEL, (213.6, -130, 13000), (250, -80, 13100)), (STEEL, (-250, -130, 13000), (-213.6, -80, 13100))]
    if k == '729':
        line = [((0, -229.4, 13387.5), X), ((0, -159.18, 13121.42), X)]
        return [wound(11.2, 26, 40, 3.1, 4, (0, -184.14, 13118.25), 15), ribbon(line, 39.6, 2, ribs=5), *fold(line, 1.9, 1, 42, 39, 1.8, 5)], (2,), [(STEEL, (-80, -245, 13379), (80, -220, 13415))]
    if k == '738':
        u, w = Vector((0, .761, .649)), (0, -.649, .761); line = [(Vector((205, -68.1, 12890))+11*u, w), ((205, 75, 13012), (.04, -.45, .89)), ((106, 204, 13044), (0, 0, 1)), ((98.5, 204, 13044), (0, 0, 1))]
        return [ribbon(line, 29.4, 1.8, 30), *fold([line[0], (Vector((205, 0, 12948.1)), w)], 1.8, 4, 40, 29, 1.7, 5)], (0, 3), [*[(STEEL, (a, -83, 12875), (a+b, y, z)) for a, b, y, z in ((203.4, 3.2, -57, 12899), (203.4, .2, -53, 12905), (206.4, .2, -53, 12905))], (STEEL, (81, 202.9, 13028), (101.1, 205.1, 13060))]
    if k == '740':
        line = [((0, 180, 12879.4), X), ((0, 198, 12879.4), X), ((0, 198, 13020), X)]; back = [((0, 198, 13020), X), ((0, 198, 12950), X)]
        return [ribbon(line, 29.8, 2, 5), ribbon([((0, 155, 12879), X), ((0, 193, 12879), X)], 30, 3), *fold(back, -1.9, 2, 38, 29, 1.8, 5), turned((-.020, .198, 13.020), X, [(0, 0), (0, .0022), (.0008, .003), (.0392, .003), (.040, .0022), (.040, 0)], 10)], (), [(STEEL, (-20.2, 194.9, 13016.9), (-14.95, 201.1, 13023.1)), (STEEL, (14.95, 194.9, 13016.9), (20.2, 201.1, 13023.1))]
    if k == '739':
        line = [((18.5, 203.6, 13157.6), X), ((18.5, 203.6, 13164), X), ((55, 155, 13450), X), ((55, -130, 13700), X), ((55, -277, 13669), X), ((55, -298, 13656), X), ((55, -225.3, 13385.8), X)]
        return [ribbon(line, 29.6, 2, 18, 4, steps=2), *fold(line[1:], 1.8, 5, 41, 29, 1.7, 3), *fold(line[::-1], -1.8, 24, 60, 29, 1.7, 3)], (5,), [(STEEL, (3, 202.9, 13141), (34, 205.1, 13161.4))]
    if k == '958':
        c = (1198.1, 11923); line = [((0, 1112.5, 11675.1), X), ((0, 1110, 11675.1), X), *[((0, c[0]+r*math.cos(math.radians(q)), c[1]+r*math.sin(math.radians(q))), X) for q, r in ((172, 9.6), (145, 10.1), (120, 10.3), (99, 10.33), (81, 10.33), (60, 10.3), (35, 10.1), (8, 9.6))], ((0, 1115, 11675.1), X), ((0, 1113.7, 11675.1), X)]; low = [((0, 1115, 11676), X), ((0, 1207.6, 11923), X)]
        return [ribbon(line, 59.6, 2, 1.2, 5, True, 1), *stitches((0, 1123.6+.94, 11699-.35), (0, .3511, .9363), X, 59, 16, 3, 8)], (), []
    y = (0, 1, 0); line = [((x, 409.5, z), y) for x, z in ((-143.5, 12557), (-143.5, 12641.2), (143.5, 12641.2), (143.5, 12557))]                 # 464, over the battery
    box = lambda x0, x1, y0, y1, z0, z1, c: S.mesh([(a/1000, b/1000, z/1000) for a, z, e in ((x0+c, z0, 1), (x1-c, z0, 1), (x1, z0+c, 0), (x1, z1-c, 0), (x1-c, z1, 1), (x0+c, z1, 1), (x0, z1-c, 0), (x0, z0+c, 0)) for b in (y0, y1)], [tuple(range(0, 16, 2)), tuple(range(1, 16, 2)), *((2*i, 2*i+1, (2*i+3) % 16, (2*i+2) % 16) for i in range(8))])
    return [ribbon(line, 8.6, 2.4, 4, ribs=2), box(-13, 13, 404.2, 414.8, 12639.6, 12645.5, 1.2), box(-8.5, -2.5, 406, 413, 12644, 12647, .6), *[box(s*143.5-1.48, s*143.5+1.48, 404.6, 414.4, 12557, 12569, .6) for s in (-1, 1)]], (), [(STEEL, (-13.1, 404, 12639.4), (13.1, 415, 12648)), (STEEL, (-146, 404, 12556), (-141, 415, 12569.2)), (STEEL, (141, 404, 12556), (146, 415, 12569.2))]
