"""Do the calf engine's briefs and the check agree? Rerun it whenever either changes. The boosters' twin: models/boosters/src/probe.py.

  blender --background --factory-startup --python models/leg-engine/src/probe.py -- raw RUN       every untouched block-out, through the check as a run meets it: each must fail for want of form, and for nothing else
  blender --background --factory-startup --python models/leg-engine/src/probe.py -- shaped RUN [604 ...]    a few parts roughly shaped by the words of their brief: they should pass
  blender --background --factory-startup --python models/leg-engine/src/probe.py -- look RUN 604 ...        the same rough shapes, unchecked, drawn to work/RUN/rough.jpg for the brief
"""
import os, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from leg_engine import *
from made import soften
from accepted import Shell, lathe, pocket
at = design.engine.at                                       # radius mm, degrees, w mm


def rods(r, o, places, z0, z1, rad, r0=0): return [r.solid('rod', at(R, a, z0), (0, 0, 1), (z1-z0)/1000, rad/1000, r0/1000, on=o) for R, a in places]


def plug(r):
    """Fields 5 deep in the web between the ribs, a groove 3 deep down the middle of every rib."""
    o = r['621']; r.body(o); r.cut(o, *rods(r, o, [(140, 22.5+45*i) for i in range(8)], 81, 87, 26), *rods(r, o, [(104, 22.5+45*i) for i in range(8)], 81, 87, 17))
    r.cut(o, *[r.solid('bar', at(124, 45*i, 56), at(172, 45*i, 56), .010, .006, on=o) for i in range(8)]); r.holes(o); return '621'


def groove(r, o, z0, z1, r0, r1): return r.solid('rod', at(0, 0, z0), (0, 0, 1), (z1-z0)/1000, r1/1000, r0=r0/1000, on=o)
def fields(r, o, places, wide, high): return [r.solid('bar', at(a, g, w), at(b, g, w), wide/1000, high/1000, on=o) for a, b, g, w in places]      # radial, from r a to r b


def ring(r):
    """A groove 12 wide and 6 deep between copper wall and injectors; from it a spur 9 wide and 5 deep out between each two injectors."""
    o = r['604']; r.body(o); r.cut(o, groove(r, o, -90, -80, 206.5, 218.5)); r.cut(o, *fields(r, o, [(212, 248, 20*i+10, -84) for i in range(18)], 9, 10)); r.holes(o); return '604'


def inner(r):
    """Thirty-six flat-floored flutes 12 wide and 3 deep."""
    o = r['605']; r.body(o); r.cut(o, *fields(r, o, [(201, 212, 10*i, -12) for i in range(36)], 12, 96)); r.holes(o); return '605'


def face(r):
    """Behind, eight pockets 6 deep between the bosses; in front, a step 3 deep inside the raised ring."""
    o = r['623']; r.body(o); r.cut(o, *rods(r, o, [(135, 22.5+45*i) for i in range(8)], 95, 107, 26)); r.cut(o, groove(r, o, 116, 125, 126, 146)); r.holes(o); return '623'


def guide(r):
    """The flange 5 lower between its bolts, two undercuts 3 deep round the tube."""
    o = r['602']; r.body(o); r.cut(o, *fields(r, o, [(77, 100, 60*i, -98) for i in range(6)], 44, 10), groove(r, o, -60, -30, 53, 60), groove(r, o, -15, -5, 53, 60)); r.holes(o); return '602'


def brick(r):
    """Fields 3 deep on the fire side, two across and five high; two on the back above the hoop."""
    o = r['625']; r.body(o); r.cut(o, *fields(r, o, [(240, 257.5, a, w) for a in (8.5, 21.5) for w in (-64, -37, -10, 17, 44)], 46, 20), *fields(r, o, [(276.5, 292, a, 28) for a in (8.5, 21.5)], 50, 44)); r.holes(o); return '625'


def throat(r):
    """Twelve pockets 11 deep in the outer flank, a pad over the middle of every brick between them."""
    o = r['627']; r.body(o); r.cut(o, *[build(D.solid(b), r.parts['LG-627'].at) for i in range(12) for b in design.engine.sector(272, 290, 30*i+18, 30*i+42, 70, 88, 1)]); r.holes(o); return '627'


# --- engine_head: the same words the design is drawn with, all in mm --------------------------------------------------------
E = design.engine; B, V, T, Yr, P = E.B, E.V, E.T, E.Yr, E.P
def flat(pts, axis, lo, hi): return E.prism([(a/1000, b/1000) for a, b in pts], axis, lo/1000, hi/1000)      # a convex outline, (x, w) for axis y, (y, w) for x, (x, y) for z
def made(r, o, shapes): return [build(D.solid(s), r.parts[o.name].at) for s in shapes]
def shaped(r, pn, *cuts, add=()):
    o = r[pn]; r.body(o)
    if add: r.join(o, *made(r, o, add))
    r.cut(o, *made(r, o, cuts)); r.holes(o); return pn


def valve(r):
    """Sides 5 deep above and below the flow's bore, 7 left to the cavity; the two rear edges off by 16; between the leg's three bores grooves r 6 on both faces, 4 left to each bore."""
    side = [B(*sorted(x), 64, 124, *w) for x in ((3, 10), (54, 61)) for w in ((-288, -272), (-248, -237))]
    edge = [flat([(x, 64), (32+s*11, 64), (x, 82)], 'z', -296, -230) for s, x in ((-1, 3), (1, 61))]
    return shaped(r, '616', *side, *edge, *[V(x, 150, -238, -181, 6) for x in (21.6, 42.4)], *[V(x, 122, -235, -181, 6) for x in (21.6, 42.4)])


def stand(r):
    """Legs an I, fields 9 wide and 5 deep on both faces, 8 of web; corners under the bridge filled 12 by 12; shoulders off by 9 beside the motor's flange."""
    legs = [B(*sorted((43.5*s, 54.5*s)), a, b, -234, -187) for s in (1, -1) for a, b in ((17, 24), (32, 39))]
    top = [flat([(51*s, -268), (60*s, -268), (60*s, -257)], 'y', 17, 39) for s in (1, -1)]
    return shaped(r, '609', *legs, *top, add=[flat([(28*s, -240), (42*s, -240), (42*s, -226), (40*s, -226), (28*s, -238)], 'y', 20, 36) for s in (1, -1)])


def crank(r):
    """Beside the pin each web is 26 wide on its outer side, 5.5 deep; the 2.5 next to the connecting rod stay round. The fan stays on the other side. An undercut 1 deep at each journal."""
    return shaped(r, '612', *[B(*sorted((13*s, 24*s)), *y, -268, -240) for s in (1, -1) for y in ((11.5, 19), (-19, -11.5))], *[Yr(0, -266, *y, 12, 24, 9) for y in ((17.2, 20), (-20, -17.2))])


def conrod(r):
    """A field 8 wide and 3 deep down both faces, 10 left between them, a flange 3 wide on either side, 6 left to the big eye."""
    return shaped(r, '610', *[B(-4, 4, *y, -239, -219.5) for y in ((5, 9), (-9, -5))])


def rodcap(r):
    """A pocket 20 by 10 and 5 deep in its back, 5 left over the pin, 3 all round. All four sides stay: the crank's webs and the screw heads run past them."""
    return shaped(r, '614', B(-10, 10, -5, 5, -275, -268))


def yoke(r):
    """Arms waisted by 3 a side, a field 8 wide and 2 deep on the bulkhead's side, 6 left."""
    def arm(s, a, b, off, wide, w0, w1):
        d, n = (.357, .934), (.934, -.357); p = [((6+t*d[0]+off*n[0])*s, 28+t*d[1]+off*n[1], (w0+w1)/2) for t in (a, b)]; return E.bar(P(*p[0]), P(*p[1]), wide/1000, (w1-w0)/1000)
    return shaped(r, '608', *[g for s in (1, -1) for g in (arm(s, 16, 54, 0, 8, -187, -183), arm(s, 14, 52, 14, 12, -195, -183), arm(s, 28, 52, -14, 12, -195, -183))])


def throttle(r):
    """A waist 2.5 deep where neither bush runs, w -62 to -24; the fork's cheeks rounded, 7 left round the pin."""
    return shaped(r, '607', T(-62, -24, 28, 21.5, m=40), *[flat([(7*s, -219), (15*s, -219), (15*s, -210)], 'y', -20, 20) for s in (1, -1)])


def bearing_cap(r):
    """Crown's shoulders off by 11, a rib 5 wide along it, 3 left over the bearing."""
    return shaped(r, '613', *[flat([(13*s, -295), (26*s, -295), (26*s, -282)], 'y', 17, 39) for s in (1, -1)], *[B(-26, 26, *y, -295, -290) for y in ((17, 25.5), (30.5, 39))])


def knob(r):
    """Eight scallops 3 deep in front of the slot, 2 left to it; the face dished 2.5 deep, r 13 to 23."""
    return shaped(r, '615', *[Yr(35*math.cos(a), -266+35*math.sin(a), 49.6, 58, 8, 12) for a in (math.radians(22.5+45*i) for i in range(8))], Yr(0, -266, 53.5, 58, 23, 24, 13))


def motor(r):
    """Ten fins along the can, slots 3.4 deep and 12.8 wide between them, 9.8 beside the fin at s -30: it is 12 wide and carries the loom's plug. The lid's line 2 deep, 4 from the slots' ends."""
    o = r['630']; r.body(o); c = lambda a, q: P(q*math.cos(a), -100.5, -266+q*math.sin(a))
    slots = [(159.1, .0098), (200.9, .0098)]+[(18+36*i, .0128) for i in range(10) if i not in (4, 5)]
    r.cut(o, *made(r, o, [E.bar(c(math.radians(a), 26.2), c(math.radians(a), 34), .057, w, up=(-math.sin(math.radians(a)), 0, math.cos(math.radians(a)))) for a, w in slots]+[Yr(0, -266, -136, -133, 34, 24, 28)])); r.holes(o); return '630'


def box(r):
    """Four ribs 6 wide on the side away from the crank, 5 deep; the lid's line 1.5 deep, its two ends off by 7."""
    line = [B(-142, -138.5, -74, -10, -236, -234), B(-93.5, -90, -74, -10, -236, -234), B(-142, -90, -74, -70.5, -236, -234), B(-142, -90, -13.5, -10, -236, -234)]
    return shaped(r, '633', *[B(-142, -135, -66+11*i, -61+11*i, -230, -180) for i in range(5)], *line, *[flat([(e, -245), (e+s*9, -245), (e, -236)], 'x', -142, -90) for e, s in ((-74, 1), (-10, -1))])


def post(r): return shaped(r, '638', V(159, 0, -262, -190, 17, 24, 9))                 # a waist 3 deep, clear of both threads
def needle(r):
    """Six notches 4 wide and 1.7 deep in the head's rim, clear of the screwdriver's slot; a waist 1 deep in the stem."""
    turn = lambda a, q: P(32+q*math.cos(a), 96+q*math.sin(a), -259.5)
    return shaped(r, '618', *[E.bar(turn(a, 10.4), turn(a, 14), .004, .009) for a in (math.radians(30+60*i) for i in range(6))], V(32, 96, -206, -196, 7, 20, 4))
def feed(r): return shaped(r, '640', Yr(32, -260, 156, 178, 16, 24, 11.5))             # a waist 1.5 deep between valve and cover, which touches from t 178 on
def stopper(r): return shaped(r, '619', V(32, 96, -302, -298, 9, 20))                  # a dimple 2 deep
def contact(r): return shaped(r, '634', *[B(*x, 150, 184, *w) for x in ((-11, -7.5), (7.5, 11)) for w in ((-198, -193), (-187, -182))], *[B(-11, 11, 179.5, 184, *w) for w in ((-194, -190), (-185, -181))])
def pin(r): return shaped(r, '611', Yr(0, -207, -23, 23, 2.5, 16))                     # drilled hollow


def swept(o, r, pts, sizes, bend=12, sides=8):
    """A cable through pts (mm), its corners rounded to `bend`; sizes: [(mm from its start, or from its end if below 0, radius), ...] in order, two at one place for a step."""
    pts = [Vector(p) for p in pts]; path = [pts[0]]
    for i in range(1, len(pts)-1):
        a, p, b = pts[i-1], pts[i], pts[i+1]; u, v = (a-p).normalized(), (b-p).normalized(); half = u.angle(v)/2
        cut = min(bend/math.tan(half), (a-p).length*(.9 if i == 1 else .48), (b-p).length*(.9 if i == len(pts)-2 else .48)); rad = cut*math.tan(half); mid = p+(u+v).normalized()*rad/math.sin(half)
        x, y = (p+u*cut-mid).normalized(), (p+v*cut-mid).normalized(); all_ = x.angle(y); n = max(1, math.ceil(math.degrees(all_)/20)); w = (y-x*x.dot(y)).normalized()
        path += [mid+rad*(x*math.cos(all_*k/n)+w*math.sin(all_*k/n)) for k in range(n+1)]
    path.append(pts[-1]); at_ = [0]
    for a, b in zip(path, path[1:]): at_.append(at_[-1]+(b-a).length)
    size = [(d if d >= 0 else at_[-1]+d, q) for d, q in sizes]+[(at_[-1], sizes[-1][1])]
    def radius(d):
        for (a, p), (b, q) in zip(size, size[1:]):
            if a <= d < b: return p+(q-p)*(d-a)/(b-a)
        return size[-1][1]
    stop = sorted(size+[(d, radius(d)) for d in at_ if all(abs(d-e) > .4 for e, _ in size)], key=lambda s: s[0]); rings, side = [], None      # sorted() keeps the two of a step in their order
    for d, q in stop:
        i = min(max(j for j in range(len(at_)) if at_[j] <= d+1e-6), len(path)-2); k = (path[i+1]-path[i]).normalized(); c = path[i]+k*(d-at_[i])
        if i and d-at_[i] < 1e-3: k = (k+(path[i]-path[i-1]).normalized()).normalized()
        side = (side or k.orthogonal()); side = (side-k*side.dot(k)).normalized(); up = k.cross(side)
        rings.append([c+q*(side*math.cos(2*math.pi*j/sides)+up*math.sin(2*math.pi*j/sides)) for j in range(sides)])
    bm = bmesh.new(); V_ = [[bm.verts.new(p/1000-Vector(r.parts[o.name].at)) for p in ring_] for ring_ in rings]; bm.faces.new(V_[0]); bm.faces.new(V_[-1])
    for a, b in zip(V_, V_[1:]):
        for j in range(sides): bm.faces.new((a[j], a[(j+1) % sides], b[(j+1) % sides], b[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); m = bpy.data.meshes.new('cable'); bm.to_mesh(m); bm.free(); return m


def arc(w, *degrees): return [tuple(1000*c for c in at(181, a, w)) for a in degrees]
def ig(a, w): return tuple(1000*c for c in E.IGN(a, w))
LEADS = [[(-98, -52, -252), (-84, -60, -254), (-62, -92, -264), (-50, -100, -266), (-30.1, -100, -266)],                                     # to the motor
         [(-128, -28, -252), (-130, -8, -252), (-132, 25, -225), ig(150, -200), ig(150, -187.2)],                                           # to the near igniter
         [(-134, -52, -252), (-150, -56, -250), *arc(-232, 202), *arc(-205, 218, 233, 248, 263, 278, 293, 308, 322), ig(330, -200), ig(330, -187.2)],      # round the edge to the far one
         [(-104, -28, -252), (-101, -8, -252), (-97, 60, -228), (-112, 125, -222), *arc(-222, 125, 112, 101), (-14, 167, -205), (-9.1, 167, -205)]]      # to the contact post
def loom(r):
    """Plug: top edges off by 3, a field 2.5 deep in its top, two finger grips 14 wide and 3 deep. Each lead one sweep: a boot r 7 to 4.4 where it leaves the plug, at its end a sleeve r 6.5, 15 long, with two rings r 7.6."""
    r.together(635, 'soft, and the last piece on its page: igniters and box stand before it goes on'); o = r['635']; r.swap(o, made(r, o, [B(-138, -94, -62, -24, -261, -243.1)])[0])
    r.cut(o, *made(r, o, [B(-131, -101, -55, -31, -263, -258.5), B(-140, -135, -43, -29, -263, -247), B(-97, -92, -43, -29, -263, -247)]
        +[flat([(x, -262), (x-s*5, -262), (x, -257)], 'y', -64, -22) for x, s in ((-139, -1), (-93, 1))]+[flat([(y, -262), (y-s*5, -262), (y, -257)], 'x', -140, -92) for y, s in ((-63, -1), (-23, 1))]))
    r.join(o, *[swept(o, r, p, [(0, 4), (2, 4), (2, 7), (5, 7), (15, 4.4), (15, 4), (-15, 4), (-15, 6.5), (-12, 6.5), (-12, 7.6), (-9, 7.6), (-9, 6.5), (-6, 6.5), (-6, 7.6), (-3, 7.6), (-3, 6.5)]) for p in LEADS]); return '635'


def plain_ring(pn, w):
    """A plain ring: the design's own solid with every outer edge broken by w mm, its split or groove too."""
    def make(r): soften(r[pn].data, w/1000); return pn
    return make


# --- engine_shell: the body turned with the accepted outside, its inner side shaped, then the holes ------------------------------------------
def shell(r, pn, *cuts, core=None):
    """cuts: solids of the design's kind, ('hull', points), ('turned', outline) or a dict for pocket(). core: the line where two halves of the core met, 1 proud on the floors of a row of pockets, as an outline: taken out of the pockets' tools before they cut, a join afterwards folds faces."""
    o = r[pn]; r.body(o); fields = [pocket(o, **c) for c in cuts if isinstance(c, dict)]
    for t in fields if core else (): boolean(t, [lathe(o, core)], 'DIFFERENCE')
    if cuts: r.cut(o, *made(r, o, [c for c in cuts if not isinstance(c, (dict, tuple))]), *[build(c, r.parts[o.name].at) if c[0] == 'hull' else lathe(o, c[1], 48) for c in cuts if isinstance(c, tuple)], *fields)
    r.holes(o); return pn
def line(pts): return lambda w: next(a[1]+(b[1]-a[1])*(w-a[0])/(b[0]-a[0]) for a, b in zip(pts, pts[1:]) if a[0] <= w <= b[0] and b[0] > a[0])
def tray(s0, s1, t0, t1, face, floor, corner=9, draft=3, foot=3, over=2):
    """One closed tool for a field with round corners in a flat across the axis, mm: walls lean in by draft, a facet foot at the floor; it stands `over` out of the face."""
    up = math.copysign(1, face-floor); ring = lambda e, w: [((x+(corner-e)*sx*c)/1000, (y+(corner-e)*sy*d)/1000, w/1000) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)) for x, y in [((s1-corner) if sx > 0 else (s0+corner), (t1-corner) if sy > 0 else (t0+corner))] for c, d in ((1, 0), (.866, .5), (.5, .866), (0, 1))]
    return ('hull', ring(0, face+up*over)+ring(draft, floor+up*foot)+ring(draft+foot, floor))
def bends(pts, lo, hi): return [w for w, _ in pts if lo+9 < w < hi-9]


def bulkhead(r):
    """Fire side: twelve pockets 20 deep between guide and injector ring, r 104 to 164, floor w -130, ribs of 8 degrees between them; 12 left to the valve screws' ends at w -142, 10 to the igniters' bores. Deck: seven fields 12 deep, round every foot by 5 or more, ribs of 10 to 12 between them; 31 of metal between the two sides."""
    return shell(r, '601', *[dict(a=30*i, wide=22, lo=104, hi=164, mouth=-107, face=-110, floor=-130, corner=10, draft=3, foot=4, lip=1.5, axial=True) for i in range(12)], *[tray(*f, -173, -161) for f in DECK], core=[(-133, 132.6), (-129, 133.2), (-129, 134.8), (-133, 135.4)])
DECK = [(5, 58, -150, -56), (-58, -5, -150, -56), (68, 106, -120, -58), (92, 140, -46, 16), (92, 144, 28, 96), (6, 80, 57, 114), (-80, -6, 57, 114)]      # s, s, t, t of each field
def chamber(r):
    """In the bore twelve fields 12 deep, w -28 to 30, 14 left; behind the flange twelve 34 deep, w 56 to 88, 29 left to its rim, 8 to the end wall; ribs of 8 degrees run through both."""
    return shell(r, '628', *[dict(a=30*i, wide=22, lo=u, hi=v, mouth=282, face=286, floor=f, corner=10, draft=d, foot=t, lip=1.5, step=45) for i in range(12) for u, v, f, d, t in ((-28, 30, 298, 2, 3), (56, 88, 320, 3, 4))])
def cover(r):
    """End wall, 14 thick, 20 in the ledge the posts bear on: six fields r 62 to 132, floor w -312, 8 left, ribs of 14 degrees from the hub to each post; in the ledge between the posts six more, 10.5 deep, 9.5 left; the hub dished 5 deep. Side wall: ten flutes 5 deep, 7 left, none behind the valve flat."""
    dish = ('turned', [(-303, 0), (-303, 42), (-311, 37), (-311, 0)])
    return shell(r, '639', *[dict(a=60*i+30, wide=46, lo=62, hi=132, mouth=-297, floor=-312, corner=10, draft=2, foot=3, axial=True) for i in range(6)], *[dict(a=60*i+30, wide=26, lo=122, hi=165, mouth=-297, floor=-310.5, corner=10, draft=2, foot=3, axial=True, step=45) for i in range(6)], dish,
                 *[dict(a=30*i+15, wide=18, lo=-292, hi=-182, mouth=184, face=188, floor=193, foot=2, lip=1, step=45) for i in range(12) if not 45 < 30*i+15 < 135])
def bell(r):
    """Inside, under the blanket, three rows of six fields 5 deep, 5.4 or more left; ribs of 8 degrees between them. The first begins at w 212: the step at w 200 is a seat, 10 of it stay."""
    f = line(E.SIN); return shell(r, '644', *[dict(a=-75+30*i, wide=22, lo=u, hi=v, mouth=lambda w: f(w)-4, face=f, floor=lambda w: f(w)+5, draft=3, lip=1, step=45, knots=bends(E.SIN, u, v)) for u, v in ((212, 250), (262, 318), (330, 386)) for i in range(6)])
def blanket(r):
    """Quilted, as one swept mesh: seams 1 deep in the outer face, .6 below w 300 where it bends, 3 wide at the bottom and 6 at the top, four round it and eight along it; a plain hem 10 wide at all four edges."""
    f, g = line(E.WRAP), line(E.WIN); o = r['643']; across, along = (260, 340, 420, 480), [-78.75+22.5*i for i in range(8)]
    ws = sorted({200, 210, 510, 520, *(w for w, _ in E.WRAP if all(abs(w-c) > 6 for c in across)), *(c+d for c in across for d in (-3, -1.5, 1.5, 3))}); turns = sorted({-94, -87, -86, 86, 87, 94, *(c+d for c in along for d in (-.7, -.35, .35, .7)), *(c+d for c in along[:-1] for d in (7.5, 15))})
    seam = lambda a, w: float(abs(a) <= 86 and 210 < w < 510 and (min(abs(w-c) for c in across) < 2 or min(abs(a-c) for c in along) < .5))
    r.swap(o, lathe(o, lambda a: [(w, f(w)-seam(a, w)*(1 if w > 300 else .6)) for w in ws]+[(w, g(w)) for w, _ in E.WIN[::-1]], turns)); r.cut(o, *made(r, o, [B(-400, .3, -400, 400, 100, 700)])); return '643'
def whole(pn, holes=False):
    """Finished as r.body gives it: the accepted form."""
    def make(r):
        o = r[pn]; r.body(o)
        if holes: r.holes(o)
        return pn
    return make


SHAPED = {'engine_shell': {601: bulkhead, 628: chamber, 639: cover, 644: bell, 643: blanket, 642: whole('642'), 629: whole('629'), 454: whole('454', True)},
          'engine_simple': {622: plain_ring('622', .5), 626: plain_ring('626', .4), 631: lambda r: '631', 645: plain_ring('645', .5)},
          'engine_fire': {621: plug, 604: ring, 627: throat, 605: inner, 623: face, 602: guide, 625: brick},
          'engine_head': {616: valve, 609: stand, 612: crank, 610: conrod, 614: rodcap, 608: yoke, 607: throttle, 613: bearing_cap, 615: knob, 630: motor, 633: box, 638: post, 618: needle, 640: feed, 619: stopper, 634: contact, 611: pin, 635: loom}}
BARE = {'engine_simple'}                                       # plain rings, which the check for form can't judge
RELIEVE = {'engine_shell': (643, 644), 'engine_simple': (), 'engine_fire': (621, 623, 603), 'engine_head': ()}      # as each brief's table says
LIMIT = {'engine_shell': {601: 15800, 628: 15000, 639: 8600, 644: 9600, 643: 4300, 642: 9600, 629: 2200, 454: 2500}}      # triangles, where the brief gives its own
DRAWN = {'engine_head': (632, 641, 617)}                       # and what it says stays as drawn
if __name__ == '__main__':
    what, run, *only = sys.argv[sys.argv.index('--')+1:]; r = (Shell if run == 'engine_shell' else Run)(run, ['LG-'+k for k in only] or None); r.bare = run not in BARE
    if what == 'raw':
        easy, odd, own = [], [], ('a bare ', 'still the block-out')          # the faults a modeller answers; any other is the design's or the tool's
        for pn, p in r.parts.items():
            got = r.check(pn, r[pn].data); form = [g for g in got if any(w in g for w in own)]; rest = [g for g in got if g not in form]; easy += [] if form or run in BARE else [pn]; odd += [] if p.sound and not rest else [pn]
            print(f'    {pn} {p.piece.name}: block-out {triangles(p.solid)} triangles of {r.limit(pn)}, {len(form)} for want of form{"" if p.sound else "; not joined or drilled quite as drawn"}')
            for g in rest: print('NO ', g)
        print(f'{"PASS" if not easy+odd else "FAIL"} raw {run}: of {len(r.parts)} untouched parts pass: {" ".join(easy) or "none"}; with another fault: {" ".join(odd) or "none"}')
    elif what == 'look':
        for pn, make in SHAPED[run].items():
            if 'LG-%d' % pn in r.parts: make(r); print(f'    LG-{pn}: {triangles(r[str(pn)].data)} triangles')
        r.sheet(os.path.join(ROOT, 'models/leg-engine/work', run, 'rough.jpg'), keep=True)
    else:
        r.relieve(*[k for k in RELIEVE[run] if 'LG-%d' % k in r.parts])
        for k in DRAWN.get(run, ()):
            if 'LG-%d' % k in r.parts: r.as_drawn(k, 'as its brief says')
        for pn, make in [*SHAPED[run].items(), *[(k, lambda r, k=k: str(k)) for k in DRAWN.get(run, ())]]:
            if 'LG-%d' % pn not in r.parts: continue
            try: pn = make(r); got = r.check('LG-'+pn, r[pn].data, LIMIT.get(run, {}).get(int(pn)))
            except Exception as e: traceback.print_exc(); print(f'FAIL {pn} broke: {type(e).__name__}: {e}'); continue
            for g in got: print('NO ', g)
            print(f'{"PASS" if not got else "FAIL"} {pn} shaped by its brief: {triangles(r[pn].data)} triangles')
