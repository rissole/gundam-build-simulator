"""The engine's accepted outside, put on the parts of run engine_shell. The user accepted models/leg-3d03/thruster.blend; the parts may not drift from it.

    from accepted import *                  # everything of leg_engine, and:
    r = Shell('engine_shell')               # a Run that also refuses an outside more than 0.3 mm off the accepted one
    o = r['628']; r.body(o)                 # the part turned with 96 sides, its outside the accepted one, every groove round the engine's axis already in it
    r.cut(o, pocket(o, ...), ...)           # pockets round that axis, see below
    r.holes(o)                              # the design's other holes, last
So for 601, 628, 639 and 644. 629 and 642 are finished after r.body(o); 454 is the accepted mesh itself, r.body(o) and r.holes(o).
"""
import copy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from leg_engine import *
E, DRIFT = design.engine, .0003
IN = E.BELL_IN[:19]+[p for p in E.BELL_IN if p[0] > 670]
BULK, BODY = [p for p in E.OUT_BULK if p[0] < -65]+[(-65, 312)], [(-35, 312)]+E.OUT_BODY[1:]        # under the belt, w -65 to -35, the accepted mesh is the belt
LINE = {'LG-601': ('LG-451', BULK), 'LG-628': ('LG-451', BODY), 'LG-629': ('LG-451', [(-61, 318), (-39, 318)]), 'LG-639': ('LG-451', E.OUT_CAN), 'LG-644': ('LG-452', E.BELL_OUT), 'LG-642': ('LG-452', IN), 'LG-454': ('LG-454', None)}
def dip(w, r0, r1, deep): return [(w, r1), (deep, r1), (deep, r0), (w, r0)]                          # a groove in a flat across the axis, from outside inwards
# Each part's outline, (w, r) in mm, the accepted mesh's own stations: up its outside and back along its inside. In the design the same surfaces are rods and bores of 56 and 60 sides.
OUTLINE = {
    'LG-601': [(-173, 0), (-173, 187.5), (-171, 187.5), (-171, 184.5), (-167, 184.5), (-167, 187.5), (-165, 187.5), *E.OUT_BULK, (-42, 297.7), (-110, 297.7), *dip(-110, 266, 270, -112.5), *dip(-110, 240, 262, -126), *dip(-110, 233, 237, -112.5), *dip(-110, 210, 230, -126), *dip(-110, 203.9, 207.6, -112.5), (-110, 0)],
    'LG-628': [(-106, 285), (-106, 297.5), (-98.2, 297.5), (-98.2, 294), (-93.8, 294), (-93.8, 297.5), (-42, 297.5), (-42, 312), (-40.2, 312), (-40.2, 308.5), (-36.8, 308.5), (-36.8, 312), *E.OUT_BODY[1:], (139.5, 206), (120, 206), (120, 198), (96, 198), (96, 286), (-42, 286), (-42, 285)],
    'LG-629': [(-65, 312.2), (-65, 312.9), (-61, 318), (-38.5, 318), (-35, 315.6), (-35, 312.2), (-36, 312.2), (-36, 314), (-41, 314), (-41, 312.2)],        # its edge over the wire's groove is slacker than the accepted one: 2 of metal stay there
    'LG-639': [(-320, 0), *E.OUT_CAN, (-165, 188), (-300, 188), (-300, 138), (-306, 138), (-306, 0)],
    'LG-642': [*E.LIN, *E.LIP, *E.BELL_IN[::-1]],
    'LG-644': [*E.BELL_OUT, *E.SIN[::-1]]}
# The valve block's flat on bulkhead and cover: corners round, its edge 4 off. In the design it is a plain box.
FLAT = ('hull', [(s*x/1000, t/1000, (-227.5+k*(w+227.5))/1000) for s in (1, -1) for k in (1, -1) for t, line in ((150, 0), (210.9, 0), (214.9, 1)) for x, w in (((110, -292), (107.2, -298.8), (103.8, -302.2), (97, -305)), ((106, -294.3), (99.3, -301)))[line]])
KNOWN, WHERE_ = {}, {}
def round_axis(c): return c.hi[0]-c.lo[0] > .2 and abs(c.lo[0]+c.hi[0]) < 1e-6 and abs(c.lo[1]+c.hi[1]) < 1e-6
def hollow(pn, c):
    """The big bore the design makes a casting hollow with. It is no hole: its wall stays only where another piece touches it."""
    return pn in ('LG-601', 'LG-628') and c.hi[0] > .18 and c.hi[2]-c.lo[2] > .06 or pn == 'LG-639' and round_axis(c) or pn == 'LG-644' and c.hi[2]-c.lo[2] < .5


def source(name):
    if name not in KNOWN:
        with bpy.data.libraries.load(os.path.join(ROOT, 'models/leg-3d03/thruster.blend')) as (a, b): b.objects = [name+'__001']
        m = b.objects[0].data; m.calc_loop_triangles(); KNOWN[name] = (points(m), [tuple(p.vertices) for p in m.polygons], [tuple(t.vertices) for t in m.loop_triangles]); print(f'    {name}: accepted mesh, {triangles(m)} triangles, closed {is_closed(m)}')
    return KNOWN[name]


def mesh(P, F):
    m = bpy.data.meshes.new('accepted'); m.from_pydata([tuple(p) for p in P], [], F); m.update(); return m


def reach(line, w, d):
    """Least and most radius of a profile within d of w."""
    out = []
    for (a, p), (b, q) in zip(line, line[1:]):
        lo, hi = max(a, w-d), min(b, w+d)
        if lo <= hi: out += [p, q] if b == a else [p+(q-p)*(v-a)/(b-a) for v in (lo, hi)]
    return min(out), max(out)


def pocket(o, a, wide, lo, hi, mouth, floor, corner=8, draft=2, foot=0, lip=0, face=None, knots=(), axial=False, step=30):
    """One closed tool for a pocket round the engine's axis, in mm and degrees: its middle at angle a, `wide` degrees at the mouth, corners rounded, its walls leaning in by `draft` down to the floor; with `foot`, a facet that size at 45 degrees where walls and floor meet; with `lip`, the edge at the mouth broken by that much, `face` being where the part's surface is.
    Into a wall round the axis: lo to hi along w; mouth and floor are radii, or functions of w, with `knots` the w where those bend. axial=True, into a wall across the axis: lo to hi are radii; mouth and floor are w. step=45 rounds the corners in two facets, not three: a fifth fewer triangles. The mouth 2 or more out in the open."""
    f = lambda v: v if callable(v) else lambda w: v
    at_, mid = WHERE_[o.name], (lo+hi)/2; rm = mid if axial else f(mouth)(mid); down = math.copysign(foot, f(floor)(mid)-f(mouth)(mid)); n = max(1, math.ceil((wide-math.degrees(2*corner/rm))/5)); bm = bmesh.new(); levels = []
    for deep, inset in ([(f(mouth), -lip), (f(face), -lip), (lambda w: f(face)(w)+math.copysign(lip, f(floor)(w)-f(mouth)(w)), 0)] if lip else [(f(mouth), 0)])+[(lambda w: f(floor)(w)-down, draft)]*(foot > 0)+[(f(floor), draft+foot)]:
        half, l, h = math.radians(wide/2)*rm-inset, lo+inset, hi-inset; turns = [math.radians(t) for t in range(0, 91, step)]; cols = [(-half+corner*(1-math.cos(t)), corner*(1-math.sin(t))) for t in turns]
        cols += [(-half+corner+2*(half-corner)*i/n, 0) for i in range(1, n)]+[(-u, e) for u, e in cols[::-1]]; level = []
        for u, e in cols:
            c, s = math.cos(math.radians(a)+u/rm), math.sin(math.radians(a)+u/rm); place = (lambda q: (q*c, q*s, deep(q))) if axial else (lambda w: (deep(w)*c, deep(w)*s, w))
            level.append([bm.verts.new([v/1000-k for v, k in zip(place(q), at_)]) for q in (l+e, *knots, h-e)])
        levels.append(level)
    k = len(levels[0][0]); pairs = list(zip(levels, levels[1:]))
    for x, y in ((i, i+1) for i in range(len(levels[0])-1)):
        for L in (levels[0], levels[-1]):
            for j in range(k-1): bm.faces.new((L[x][j], L[y][j], L[y][j+1], L[x][j+1]))
        for m_, f_ in pairs:
            for j in (0, k-1): bm.faces.new((m_[x][j], m_[y][j], f_[y][j], f_[x][j]))
    for m_, f_ in pairs:
        for x in (0, -1):
            for j in range(k-1): bm.faces.new((m_[x][j], m_[x][j+1], f_[x][j+1], f_[x][j]))
    return done(bm)


def lathe(o, line, sides=96):
    """A solid turned round the engine's axis from its outline, a closed loop of (w, r) in mm; it may begin and end on the axis, r 0. sides: how many all round; or a list of angles, for a piece of the round with an end at the first and the last. line may be a function of the angle: as many points at each."""
    at_ = WHERE_[o.name]; bm = bmesh.new(); whole = isinstance(sides, int); turns = [360*i/sides for i in range(sides)] if whole else sides; lines = [line(a) if callable(line) else line for a in turns]; k, n = len(lines[0]), len(turns)
    V_ = [[bm.verts.new((q*math.cos(math.radians(a))/1000-at_[0], q*math.sin(math.radians(a))/1000-at_[1], w/1000-at_[2])) if q or not i else None for w, q in l] for i, (a, l) in enumerate(zip(turns, lines))]; V_ = [[v or V_[0][j] for j, v in enumerate(ring_)] for ring_ in V_]
    for i in range(n if whole else n-1):
        for j in range(k):
            f = list(dict.fromkeys((V_[i][j], V_[i][(j+1) % k], V_[(i+1) % n][(j+1) % k], V_[(i+1) % n][j])))
            if len(f) > 2: bm.faces.new(f)
    if not whole: bm.faces.new(V_[0]); bm.faces.new(V_[-1])
    bm.normal_update(); bmesh.ops.dissolve_verts(bm, verts=[v for v, (_, q) in zip(V_[0], lines[0]) if not q])      # a flat end is one face, not 96
    return done(bm)


def done(bm):
    """The mesh of a tool: faces that aren't flat split into triangles, all of them facing out."""
    bm.normal_update(); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3 and max(abs((v.co-f.verts[0].co).dot(f.normal)) for v in f.verts) > 1e-6])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bm.calc_volume(signed=True) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    m = bpy.data.meshes.new('tool'); bm.to_mesh(m); bm.free(); return m


class Shell(Run):
    def __init__(r, name, only=None):
        super().__init__(name, only); WHERE_.update({pn: p.at for pn, p in r.parts.items()}); r.plain(639, 'the accepted face', '-Z'); r.plain(454, 'its seat on the head cover', '-Y')
        r.drawn |= {pn: why for pn, why in (('LG-454', 'accepted whole'), ('LG-629', 'accepted, 6 thick'), ('LG-642', 'accepted, 5 thick'), ('LG-643', 'felt 5 thick: its quilting is too fine to count')) if pn in r.parts}
        for pn, p in r.parts.items():                                                # what the check measures against: the turned body, clean, not the design's rods and bores of 56 sides, whose slivers count as edges
            if pn not in OUTLINE: continue
            r.body(r[pn]); r.holes(r[pn]); was, t = p.solid, tree(r[pn].data); off = np.array([t.find_nearest(Vector(q))[3] for q in dots(was, .02, False)[0]]); p.solid = r[pn].data.copy(); far = off > KEEP
            print(f'    {pn}: turned with the accepted outside, {triangles(p.solid)} triangles, {100*far.mean():.1f}% of it more than {1000*KEEP:.1f} mm off the design\'s solid, worst {1000*off.max():.1f}')
            if far.mean() > (.1 if pn == 'LG-629' else .02) or not is_closed(p.solid): r.bad.append(f'{pn}: its outline in accepted.py is not the design\'s part')      # the belt is 30 wide and a plain tube in the design: its two broken edges are 8% of it
    def body(r, o):
        pn = o.name; made = lambda *shapes: [build(D.solid(q), r.parts[pn].at) for q in shapes]
        if pn == 'LG-454': P, F, _ = source(pn); return r.swap(o, mesh(P-np.array(r.parts[pn].at), F))
        if pn not in OUTLINE: return super().body(o)
        r.swap(o, lathe(o, OUTLINE[pn], [-93.75+3.75*i for i in range(51)] if pn == 'LG-644' else 96))
        if pn in ('LG-601', 'LG-639'):
            flat = build(FLAT, r.parts[pn].at); boolean(flat, [lathe(o, [(-330, 0), (-330, 194), (-140, 194), (-140, 0)]), *made(E.B(-120, 120, 100, 230, *((-320, -165) if pn == 'LG-601' else (-165, -140))))], 'DIFFERENCE'); r.join(o, flat)
        if pn == 'LG-601': r.cut(o, lathe(o, [(-176, 0), (-176, 30), (-100, 30), (-100, 0)], 32))
    def holes(r, o):
        """Without those round the engine's axis, which are in the outline."""
        r.without(r.parts[o.name], lambda: Run.holes(r, o), lambda pn, c: pn in OUTLINE and round_axis(c))
    def without(r, p, call, which=hollow):
        """call() with some cuts, the big bores as a rule, left out of the part's holes."""
        was = p.piece; p.piece = copy.copy(was); p.piece.cut = [c for c in was.cut if not which(p.pn, c)]
        try: return call()
        finally: p.piece = was
    def kept(r, p, P): return r.without(p, lambda: Run.kept(r, p, P))
    def walls(r, p): return r.without(p, lambda: Run.walls(r, p))
    def drift(r, pn, m):
        """How far the part's outside is off the accepted one, at the accepted mesh's own points and the middles of its triangles, away from the design's holes and seams."""
        name, line = LINE[pn]; p = r.parts[pn]; P, _, F = source(name); Q = np.array([*P, *(P[list(f)].mean(0) for f in F)])*1000; q = np.hypot(Q[:, 0], Q[:, 1])
        if line is not None:
            a, b = line[0][0], line[-1][0]; keep = [a+.5 < w < b-.5 and (lambda lo, hi: lo-.4 < v < hi+.4)(*reach(line, w, .05)) for w, v in zip(Q[:, 2], q)]; Q = Q[np.array(keep)]
        Q = Q/1000; Q = Q[[max((c.depth(tuple(v)) for c in p.piece.cut if pn != 'LG-642'), default=-1) < -.0015 for v in Q]]; t = tree(m); at_ = np.array(p.at)
        off = np.array([t.find_nearest(Vector(v-at_))[3] for v in Q]); far = off > DRIFT
        return off, Q, far
    def check(r, pn, m, budget=None, grow=GROW):
        bad = super().check(pn, m, budget, grow)
        if pn in LINE:
            off, Q, far = r.drift(pn, m); print(f'    {pn}: accepted outside kept at {len(off)-far.sum()} of {len(off)} points, worst {1000*off.max(initial=0):.2f} mm')
            if not len(off): bad.append(f'{pn}: no point of the accepted outside found')
            if far.any(): i = off.argmax(); bad.append(f'{pn}: {far.sum()} of {len(off)} points of the accepted outside moved, worst {1000*off[i]:.1f} mm at {[round(float(v), 3) for v in Q[i]]}')
        return bad


if __name__ == '__main__':                  # blender --background --factory-startup --python models/leg-engine/src/accepted.py -- start | 601 ...: the starting sheet; or untouched parts through the check: what fails is want of form only
    import chest; a = sys.argv[sys.argv.index('--')+1:]
    if a == ['start']: chest.Run = Shell; chest.start('engine_shell')
    else:
        r = Shell('engine_shell', ['LG-'+k for k in a]); r.relieve(*[k for k in (643, 644) if f'LG-{k}' in r.parts])
        for pn in r.parts:
            print(f'{pn} {r.parts[pn].piece.name}: {triangles(r[pn].data)} triangles of {r.limit(pn)}')
            for g in r.check(pn, r[pn].data): print('NO ', g)
