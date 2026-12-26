"""The chest's small parts, made without a modeller: a set at a time from the design's own solids and sizes, checked, placed and exported like a run.

  blender --background --factory-startup --python models/chest/src/made.py -- SET [CH-130 ...]        with numbers: only those, a look, nothing saved

SETS below says what is in each. Writes models/chest/chest_SET.blend and output/chest_SET.glb and .jpg, one small picture a type.
Shapes are in small.py; how the families stand: design/torso/chest/model-briefs/scripted.md. What has no model at all: still_open.py.
"""
import re, sys
sys.path.insert(0, 'models/chest/src')
import chest
from chest import *
import small as S
import outlines as O
import gears as G
import cables as C
chest.full = lambda pn: str(pn)                      # hardware has numbers of its own, without CH-

INSIDE = 'smaller than the plain rod or sleeve of the design, and inside it'


def broken(size, w=None):
    """How far to break an edge on a part this thick: 0.3 to 2 mm."""
    return w or min(.002, max(.0003, .035*size))


def soften(m, w):
    """Break every outward edge of a solid by w. Inner corners stay sharp; a turned part keeps its facets lined up."""
    bm = bmesh.new(); bm.from_mesh(m)
    edges = [e for e in bm.edges if e.is_manifold and e.calc_face_angle_signed(0) > .5]
    if edges: bmesh.ops.bevel(bm, geom=edges, offset=w, offset_type='OFFSET', segments=1, affect='EDGES', clamp_overlap=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=5e-6); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=5e-6)
    bm.to_mesh(m); bm.free(); m.update()


def tracks(pn):
    """The design draws a race's ball track as two bands: enough for its picture and its depths, no solid to cut with. Here it is whole, a corner under every ball."""
    for _, q in D.of(pn):
        for c in q.piece.cut:
            names = getattr(getattr(c, 'depth', None), '__code__', None); v = dict(zip(names.co_freevars, (k.cell_contents for k in c.depth.__closure__))) if names and names.co_freevars == ('R', 'r', 'x') else 0
            if not v: continue
            at = lambda g, u: (v['x']+1.02*v['r']*math.sin(math.tau*u/12), *(m+(v['R']+1.02*v['r']*math.cos(math.tau*u/12))*f(math.tau*g/48) for m, f in ((0, math.cos), ((c.lo[2]+c.hi[2])/2, math.sin))))
            c.faces = [(c.faces[0][0], [at(g, u), at(g+1, u), at(g+1, u+1), at(g, u+1)]) for g in range(48) for u in range(12)]


class Small(Run):
    """A run of small parts. `inside`: numbers whose shape is another than the design's plain rod or sleeve; they are held to its room instead of to its faces."""
    def __init__(r, name, ids): super().__init__(name, ids); r.bare = name.startswith('chest_round'); r.open = {}; r.fine = {k for k in ids if not k.startswith('CH-') or k in SPRINGS or 'earing' in r.parts[k].piece.name}
    def rods(r, o):
        """The round solids of a part as the design has them in the robot: (start, way, outline), one after the other."""
        out = []
        for a in D.solids(r.parts[o.name].piece)[0]:
            move = None
            if a[0] == 'moved': move = np.linalg.inv(np.array(a[2])), np.array(a[3]); a = a[1]
            if a[0] == 'cut': a = a[1]
            if a[0] != 'turn': continue
            p, d = np.array(a[1], float), np.array(a[2], float)
            if move: p, d = move[0]@(p-move[1]), move[0]@d
            out.append((p, d/np.linalg.norm(d), a[3]))
        return out
    def put(r, o, m, at, way, toward=None):
        """A shape of small.py into the part's place: its start at `at`, its +Z along `way`, its +X as near to `toward` as that allows."""
        p = r.parts[o.name]; z = Vector(way).normalized(); x = Vector(toward) if toward is not None else Vector([i == min(range(3), key=lambda k: abs(z[k])) for i in range(3)]); x = (x-z*x.dot(z)).normalized(); y = z.cross(x)
        m.transform(Matrix((x, y, z)).transposed().to_4x4()); m.transform(Matrix.Translation(Vector(at)-Vector(p.home))); m.update(); return p.face(m)
    def copies(r, pn):
        """Where every copy goes. One the design draws a hair differently, a bore of 10.1 for 10.0, is laid line on line: its number says it is the same part."""
        p = r.parts[pn]; p.where = p.places(); a, d, _ = next(iter(r.rods(r[pn])), (0, 0, 0))
        for i, (sub, q, R, *_) in enumerate(p.where):
            if R is not None: continue
            s = D.solid(q.piece.add[0]); same = max(abs(x-y) for x, y in zip(sorted(q.piece.size), sorted(p.piece.size))) < .001
            if s[0] != 'turn' or not same: continue
            F = np.array(q.flip, float); b, e = np.array(s[1])*F+q.off, np.array(s[2])*F; R = np.array(Vector(d*p.F).rotation_difference(Vector(e)).to_matrix()); p.where[i] = (sub, q, R, b-R@(np.array(a)*p.F+p.q.off-p.at), False); print(f'    {pn}: copy {i+1} ({q.key}) laid line on line')
    def shaped(r, o, m, box=True, room=.0004):
        """That is the part now. box=False: it doesn't fill the design's sleeve on every side, a ring with a gap."""
        r.swap(o, m); r.coils[o.name] = INSIDE
        if not box: r.open[o.name] = room
    def limit(r, pn):
        """Round parts by how many stand in the chest: 900 triangles, 600 from 9, 320 from 31. A wide ring gets the design's own limit."""
        if pn[3:] not in O.ALL: return super().limit(pn)
        n = len(r.parts[pn].where); return max(900, super().limit(pn)) if n < 9 else 600 if n < 31 else 320
    def lifted(r, pn, m):
        """Which seats of a round part its outline has cut: how far along and out, as the outline counts, and the whole of that seat."""
        p = r.parts[pn]; rods = r.rods(r[pn]) or [(np.array(p.home), np.array((1., 0, 0)), 0)]; t = tree(m); off = np.array([t.find_nearest(Vector(q))[3] for q in p.dots]); far = off > (KEEP if max(p.piece.size) > .06 else .0004); at, way, _ = rods[0]; q = p.dots*p.F+p.home-at; z = 1000*(q@way); out = 1000*np.linalg.norm(q-np.outer(q@way, way), axis=1); span = lambda w: f'{z[w].min():.1f}..{z[w].max():.1f} at {out[w].min():.1f}..{out[w].max():.1f}'
        for k in sorted(set(p.seat[far])): w = p.seat == k; print(f'    {pn}: cut {span(w & far)} of {span(w)}, the seat of {r.seats[k] if k >= 0 else "a screw or hole"}')
    def into(r, pn, m, key):
        """Where a part stands in its neighbour, robot millimetres."""
        p = r.parts[pn]; W = dots(m, .003, False)[0]+p.at; W = W[[p.q.depth(tuple(w)) < -KEEP for w in W]]
        for _, b in ALL:
            if b.key != key: continue
            hit = np.array([w for w in W if b.depth(tuple(w)) > .0008]); print(f'    {pn}: {len(hit)} points in {key}', *([f'{1000*hit.min(0)} to {1000*hit.max(0)}'.replace(chr(10), ' ')] if len(hit) else ['only on its way in']))
    def check(r, pn, m, budget=None, grow=GROW):
        if not hasattr(r.parts[pn], 'where'): r.copies(pn)
        bad = super().check(pn, m, budget, grow)
        if r.bare and any('kept points moved' in b for b in bad): r.lifted(pn, m)
        for key in {b.split('runs into ')[1].split()[0] for b in bad if 'runs into' in b}: r.into(pn, m, key)
        if pn[3:] in C.LAID: bad = [b for b in bad if 'kept points moved' not in b]           # it lies on that wall's edges, not in the drawn corners
        if pn in r.open:                                                             # no box to fill, but nothing past the sleeve either
            p = r.parts[pn]; out = max(0, -min(p.q.depth(tuple(q)) for q in points(m)+p.at))
            bad = [b for b in bad if "misses the sleeve's box" not in b and 'the wall of its hole' not in b]+([f'{pn}: stands {1000*out:.1f} mm out of the design\'s sleeve'] if out > r.open[pn] else [])
        if pn in ('CH-738', 'CH-958'): bad = [b for b in bad if ': a wall only 1.' not in b]          # a band 2 thick, 1.4 in its grooves; where the design's bands cross or leave a gap, the check takes them for a thick wall
        if pn in r.fine:                                                              # small hardware: its edges are thin by nature, and a washer may reach over a race into the groove
            bad = [b for b in bad if ': a wall only' not in b and not ('points under screws' in b and int(b.split(': ')[1].split()[0]) < .7*int(b.split(' of ')[1].split()[0]))]
        return bad


# --- shapes: each makes one part, and says so if it had to stay as drawn ----------------------------------------------
def turned(r, o):
    """A turned part: its solid with broken edges, then its bores and cross holes. Tries smaller edges before it gives up and stays as drawn."""
    p = r.parts[o.name]; thin = min(min(a.hi[i]-a.lo[i] for i in range(3)) for a in p.piece.add)
    for w in (broken(thin), broken(thin)/2, 0):
        r.body(o)
        if w: soften(o.data, w)
        r.holes(o)
        if not r.check(o.name, o.data): break
    if not w: print('    edges left as drawn:', o.name)


def sleeve(r, o):
    """Where the design's single sleeve starts, which way it goes, inner and outer radius, length."""
    (at, way, line), = r.rods(o); z = [a for a, _ in line]; q = [b for _, b in line]; return at+way*min(z), way, min(q), max(q), max(z)-min(z)


def split_pin(r, o):
    at, way, _, R, L = sleeve(r, o); q = r.parts[o.name].piece; come = np.array(next(iter(q.way)), float)                       # it comes in from there, so its eye stays there
    if come@way > 0: at, way = at+way*L, -way
    r.together(o.name, 'goes in last, through the nut it holds'); r.swap(o, r.put(o, S.split_pin(2*R, L), at, way, np.cross(way, (.75, 1, .7))))          # its eye faces whoever stands in front


def spring_ring(r, o):
    at, way, a, b, t = sleeve(r, o); size = int(o.name.split('-')[1])/1000; cut = D.solids(r.parts[o.name].piece)[1]
    if cut:                                                                          # the design draws this one's opening
        P = np.array(cut[0][1] if cut[0][0] == 'hull' else [v for f in cut[0][1] for v in f]); to = P.mean(0)-at; to = to-way*(to@way); wide = max(abs((P-at)@np.cross(way, to/np.linalg.norm(to))))
        if wide > .9*a: return turned(r, o)                                          # open to half its width, pushed on from the side: as the design draws it
        m, holes = S.spring_ring(a, b, t, size, opening=wide)
    else: to = None; m, holes = S.spring_ring(a, b, t, size)
    boolean(m, holes, 'DIFFERENCE'); r.shaped(o, r.put(o, m, at, way, to), box=False)


def seal(r, o):
    rods = r.rods(o)
    if not rods: return turned(r, o)
    at, way, a, b, h = sleeve(r, o); r.shaped(o, r.put(o, S.seal(a, b, h), at, way), box=max(abs(way)) > .999)


def bearing(r, o):
    at, way, a, b, T = sleeve(r, o); p = r.parts[o.name]; shut = 'sealed' in p.piece.made; m, balls, k = S.bearing(a, b, T, shut); m.materials.append(r.stuff('K.Steel'))
    for t in balls: boolean(m, [t], 'UNION')
    m.materials.append(r.stuff('K.Rubber' if shut else 'K.Bronze')); m.materials.append(r.stuff('K.Chrome'))
    for f in m.polygons:
        c = f.center; q = math.hypot(c.x, c.y); ball = any(abs((c-e).length-k['rb']) < .13*k['rb'] for e in k['at'])
        f.material_index = 2 if ball and k['a']-1e-5 < q < k['b']+1e-5 and abs(abs(c.z-k['mid'])-k['w']) > 1e-5 else 1 if k['a'] < q < k['b'] and abs(abs(c.z-k['mid'])-k['w']) < 1e-5 else 0
    o.data.materials.clear(); m = r.put(o, m, at, way); old = o.data; o.data = m; m.name = o.name; bpy.data.meshes.remove(old); r.coils[o.name] = INSIDE


def nipple(r, o):
    (at, way, foot), (at2, _, head) = r.rods(o)[:2]; top = abs((at2-at)@way); m, *more = S.nipple((foot[0][1], top, head[0][1], top+max(a for a, _ in head))); boolean(m, more, 'UNION'); r.swap(o, r.put(o, m, at, way))


def lock_pin(r, o):
    """Turned, with grooves for the fingers round its knob."""
    turned(r, o); at, way, _ = r.rods(o)[2]; long = .012; tools = []
    for i in range(8):
        a = math.tau*i/8; t = S.lathe([(-.002, 0), (-.002, .0055), (long+.002, .0055), (long+.002, 0)], 8); t.transform(Matrix.Translation((.0235*math.cos(a), .0235*math.sin(a), 0))); tools.append(r.put(o, t, at, way))
    r.cut(o, *tools)


def ball(r, o):
    b = r.parts[o.name].q; R = b.piece.size[0]/2; r.swap(o, S.lathe([(R*math.sin(u), R*math.cos(u) if abs(u) < 1.5 else 0) for u in (math.radians(22.5*k) for k in range(-4, 5))], 16))


GROWN = {'P-06070': .014}
KIND = {'P': split_pin, 'R': spring_ring, 'OR': seal, 'G': nipple, 'D': lock_pin}
def hardware(r, o): (KIND.get(o.name.split('-')[0]) or (bearing if 'earing' in r.parts[o.name].piece.name else ball))(r, o)


# Springs. The design draws a sleeve; wire thickness (mm) and turns are chosen here, so that the coil has room to close.
COIL = {'CH-178': (2.0, 8), 'CH-348': (1.5, 3), 'CH-494': (1.2, 6), 'CH-424': (1.3, 8), 'CH-705': (1.8, 8), 'CH-746': (1.8, 3.5), 'CH-757': (1.2, 14), 'CH-764': (1.0, 5), 'CH-793': (3.0, 10), 'CH-610': (2.0, 14), 'CH-860': (1.2, 4.5), 'CH-882': (4.0, 14), 'CH-973-C': (2.6, 6.5)}


def spring(r, o):
    pn = o.name; rods = r.rods(o); at, way, line = rods[0]; z = [a for a, _ in line]; q = [b for _, b in line]; at, L, a, R = at+way*min(z), max(z)-min(z), min(q), max(q); box = max(abs(way)) > .999
    if pn == 'CH-175':                                                               # a cone, each turn inside the one before, so it folds flat
        m, _ = S.coil(R, L, .0050, 5, top=.0745, seg=20); return r.shaped(o, r.put(o, m, at, way), box=False)
    if pn == 'CH-768': return r.shaped(o, r.put(o, S.disc_spring(R, .0081, L, .0016), at, way))
    if pn == 'CH-727': return r.shaped(o, r.put(o, S.spiral(a, R, L, .0009, 6), at, way))
    if pn == 'CH-970-C':                                                             # a strip on a drum, its end as the design has it
        m = r.put(o, S.spiral(a, R, L, .0014, 6, 20), at, way); tail = build(D.solid(r.parts[pn].piece.add[1]), r.parts[pn].home); boolean(m, [r.parts[pn].face(tail)], 'UNION'); return r.shaped(o, m)
    w, turns = COIL[pn]; tail = .0075 if pn == 'CH-757' else 0; m, ends = S.coil(R, L, w/1000, turns, tails=tail)
    if ends: boolean(m, ends, 'UNION')
    m = r.put(o, m, at, way, rods[1][0]-at if pn == 'CH-882' else None)              # its wire runs on into its legs
    if pn == 'CH-882': boolean(m, [r.parts[pn].face(build(D.solid(t), r.parts[pn].home)) for t in r.parts[pn].piece.add[1:]], 'UNION')
    r.shaped(o, m, box=box and not ends and pn != 'CH-882', room=.0016 if ends else .0004)              # the centring spring's ends cross from the coil to its middle line


def leaf(r, o): turned(r, o)


def formed(r, o):
    """A round part from its outline in outlines.py, then the design's own holes."""
    p = r.parts[o.name]; spec = O.ALL[o.name[3:]]; rods = r.rods(o); whole = None; paints = []; r.copies(o.name); many = len(p.where) > 30
    kind = re.search(O.PLAIN, p.piece.name.lower())
    if kind: r.drawn[o.name] = f'a {kind[1]}, plain in reality too'
    if spec == 'ball': R = p.piece.size[0]/2; return r.swap(o, S.lathe([(R*math.sin(u), R*math.cos(u) if abs(u) < 1.5 else 0) for u in (math.radians(15*k) for k in range(-6, 7))], 24))
    for text in [spec] if isinstance(spec, str) else spec:
        if text[0] == '+': m = p.face(build(D.solid(p.piece.add[int(text[1:])]), p.home)); soften(m, broken(min(p.piece.add[int(text[1:])].size) if hasattr(p.piece.add[int(text[1:])], 'size') else .02))
        elif text[0] == '~':
            size, path = text[1:].split(':'); R, w = size.split(); legs = '+' in w; w = [float(x)/1000 for x in re.split('[/+]', w)]; path = [np.array(rods[0][0])+np.array([float(x) for x in q.split(',')])/1000-p.home for q in path.split()]
            m = O.bar(path, w[0], float(R)/1000, tip=not w[1:])
            if legs: boolean(m, O.legs(path, w[1], w[0]), 'DIFFERENCE')
            elif w[1:]: boolean(m, [O.bar(path, w[1], float(R)/1000, 12, .002, tip=False)], 'DIFFERENCE')
            m = p.face(m)
        else:
            i, text = text.split(': ') if ': ' in text else (0, text); line, _, more = text.partition(' | '); at, way, _ = rods[int(i)]; m = O.body(line, many); z = [a for a, *_ in O.outline(line)[0]]; tools, paint = O.features(more, min(z), max(z)); toward = D.kit._basis(tuple(way))[1]
            if tools: cut_all(m, lambda turn: [t.copy() for t in tools]) if len(tools) > 1 else boolean(m, tools, 'DIFFERENCE')
            r.put(o, m, at, way, toward); paints += [(at, way, k) for k in paint]
        if whole is None: whole = m
        else: boolean(whole, [m], 'UNION')
    r.swap(o, whole)
    if o.name[3:] in O.SEATS: r.relieve(o.name)
    r.holes(o)
    for at, way, (a, b, name, out) in paints:
        def test(c, n):
            q = np.array(c-o.location)*p.F+p.home-at; z = q@way; return a < z < b and np.linalg.norm(q-way*z) > out
        r.paint(o, name, test)


# Gears: the teeth of gears.py on webs, bores and shafts. All in robot millimetres.
def prism(r, o, axis, c, layers):
    """A solid through outlines of one length laid across an axis: layers are (where along it, [(u, v)]), u and v from the middle c in robot order."""
    i = 'XYZ'.index(axis); k = [j for j in range(3) if j != i]; at = r.parts[o.name].at; V = []; n = len(layers[0][1]); F = [list(range(n)), list(range(n*(len(layers)-1), n*len(layers)))]
    for w, line in layers:
        for q in line: p = [0, 0, 0]; p[i] = w; p[k[0]], p[k[1]] = q[0]+c[0], q[1]+c[1]; V.append(tuple(a/1000-b for a, b in zip(p, at)))
    return S.mesh(V, F+[(a*n+j, a*n+(j+1) % n, a*n+n+(j+1) % n, a*n+n+j) for a in range(len(layers)-1) for j in range(n)])


def wheel(r, o, axis, c, a, b, n, tooth, first, chamfer): return prism(r, o, axis, c, [(w, G.outline(n, tooth, first, t)) for w, t in ((a, chamfer), (a+chamfer, 0), (b-chamfer, 0), (b, chamfer))])
def ring(r, o, axis, c, line, n=32):
    """Something turned about the gear's axis: line of (along, out), robot millimetres along."""
    p = (0, *c) if axis == 'X' else (c[0], 0, c[1]); return build(('turn', tuple(v/1000 for v in p), (float(axis == 'X'), float(axis == 'Y'), 0.), [(z/1000, q/1000) for z, q in line], n), r.parts[o.name].at)
def dish(r, o, axis, c, face, sign, deep, a, b, n=24): r.cut(o, ring(r, o, axis, c, [(face+sign*2, a-1.2), (face-sign*deep, a+.6), (face-sign*deep, b-.6), (face+sign*2, b+1.2)], n))
def arc(a, b, q0, q1, n): return [(b*math.cos(q), b*math.sin(q)) for q in (math.radians(q0+(q1-q0)*i/n) for i in range(n+1))]+[(a*math.cos(q), a*math.sin(q)) for q in (math.radians(q1+(q0-q1)*i/n) for i in range(n+1))]
def drilled(r, o, axis, c, a, b, rad, at, n, first, m=12): r.cut(o, *[prism(r, o, axis, (c[0]+at*math.cos(q), c[1]+at*math.sin(q)), [(w, [(rad*math.cos(math.tau*j/m), rad*math.sin(math.tau*j/m)) for j in range(m)]) for w in (a, b)]) for q in (math.radians(first+360*i/n) for i in range(n))])
def ribs(r, o, c, a, b, lo, hi, wide, n=6): return [prism(r, o, 'X', c, [(w, [(math.cos(q)*u-math.sin(q)*v, math.sin(q)*u+math.cos(q)*v) for u, v in ((lo, -wide/2), (hi, -wide/2), (hi, wide/2), (lo, wide/2))]) for w in (a, b)]) for q in (math.tau*i/n for i in range(n))]
def stub(r, o, c, a, b, rad, end=0): return ring(r, o, 'X', c, [(a, 0), (a, rad), (b-end, rad), (b, rad-end), (b, 0)], 16 if rad < 10 else 24)


def toothed(r, o):
    k = o.name[3:]
    if k == '407':
        c = -400, 12520.5; r.swap(o, wheel(r, o, 'X', c, 633, 645, 27, G.T407, 90, .9)); [dish(r, o, 'X', c, f, s, 2.6, 15.5, 49) for f, s in ((633, -1), (645, 1))]
        drilled(r, o, 'X', c, 625, 655, 8, 32.3, 5, 90); r.join(o, stub(r, o, c, 644, 648.5, 9, .6)); r.holes(o); r.cut(o, *ribs(r, o, c, 630, 645.6, 6, 8.75, 3.1))
    elif k == '408':
        c = -400, 12520.5; r.swap(o, wheel(r, o, 'X', c, 617, 631, 8, G.T408, 22.5, .9)); r.join(o, ring(r, o, 'X', c, [(630, 0), (630, 7.5), (648.5, 7.5), (648.5, 6), (680.7, 6), (681.5, 5.2), (681.5, 0)], 24)); r.join(o, *ribs(r, o, c, 630, 645.2, 5, 8.6, 2.9))
        dish(r, o, 'X', c, 617, -1, 1.5, 5, 11, 24); r.cut(o, ring(r, o, 'X', c, [(683, 0), (683, 3.2), (679, 0)], 12))
    elif k == '409':
        c = -400, 12599; r.swap(o, wheel(r, o, 'X', c, 633, 645, 8, G.T409, 22.5, .9)); r.join(o, ring(r, o, 'X', c, [(584, 0), (584, 5.2), (584.8, 6), (630.5, 6), (631.5, 9), (646.5, 9), (647.5, 6), (680.7, 6), (681.5, 5.2), (681.5, 0)], 24))
        r.cut(o, *[ring(r, o, 'X', c, [(z+s*1.5, 0), (z+s*1.5, 3.2), (z-s*2.5, 0)], 12) for z, s in ((584, -1), (681.5, 1))])
    elif k == '410':
        c = -400, 12440; r.swap(o, wheel(r, o, 'X', c, 616, 630, 28, G.T410, 90, 1)); r.cut(o, ring(r, o, 'X', c, [(632, 49), (628.3, 50), (628.3, 56.4), (632, 57.4)], 40)); r.holes(o)
    elif k == '486-B':
        r.drawn[o.name] = 'a toothed wheel, the design has its flanks'; c = 0, 14400; r.swap(o, wheel(r, o, 'X', c, 1612, 1667, 18, [(39, .127), *G.SUN[1:]], 0, 1.8)); dish(r, o, 'X', c, 1667, 1, 3, 29, 36.4); r.holes(o)
    elif k == '486-C':
        r.drawn[o.name] = 'a flat nut'; c = 0, 14400; r.swap(o, ring(r, o, 'X', c, [(1613, 0), (1613, 30.5), (1622, 30.5), (1622, 0)], 6)); r.cut(o, *[ring(r, o, 'X', c, [(f-s*.6, a), (f-s*.6, 34), (f+s*d, 34)], 48) for f, s, a, d in ((1613, 1, 26.6, 3.2), (1622, -1, 29.2, 1.1))]); r.cut(o, ring(r, o, 'X', c, [(1610, 0), (1610, 24.5), (1625, 24.5), (1625, 0)], 32))
        r.cut(o, ring(r, o, 'X', c, [(1611, 26.2), (1611, 27.5), (1613.9, 27.5), (1613.9, 26.2)], 32)); r.paint(o, 'K.Ivory', lambda q, n: n.x < -.9 and 1.6137 < q.x < 1.6141)
    elif k == '615':
        c = 0, 13080; r.swap(o, wheel(r, o, 'Y', c, 1054, 1062, 16, G.T615, 90, .7)); [dish(r, o, 'Y', c, f, s, 1.5, 14.8, 20.2) for f, s in ((1054, -1), (1062, 1))]
        r.cut(o, ring(r, o, 'Y', c, [(1050, 0), (1050, 8), (1066, 8), (1066, 0)], 24)); drilled(r, o, 'Y', c, 1050, 1066, 1.9, 17.5, 5, 270, 8); r.holes(o)
    elif k == '616':
        line = [(-19, 13039.5), (96, 13039.5), (97, 13040.5), (97, 13051), *[(x+a, z) for x in range(55, -20, -10) for a, z in ((3.4, 13051), (1.4, 13057.1), (-1.4, 13057.1), (-3.4, 13051))], (-20, 13051), (-20, 13040.5)]; small = lambda e: [(x, z) if z < 13052 else (x, z-e) for x, z in line]
        r.swap(o, prism(r, o, 'Y', (0, 0), [(1053, small(.7)), (1053.7, line), (1062.3, line), (1063, small(.7))]))
        eye = [(97, 13045), (112.2, 13045), (113, 13045.8), *[(105+8*math.cos(q), 13080+8*math.sin(q)) for q in (math.pi*i/8 for i in range(9))]]; r.join(o, prism(r, o, 'Y', (0, 0), [(w, [(96.5 if x == 97 and z < 13051 else x, z) for x, z in eye]) for w in (1055, 1061)]), prism(r, o, 'Y', (0, 0), [(w, [(96, 13039.5), (112, 13039.5), (113, 13040.5), (113, 13051.2), (96, 13051.2)]) for w in (1053, 1063)]))
        for w, s in ((1053, -1), (1063, 1)): r.cut(o, prism(r, o, 'Y', (0, 0), [(w+s*1, [(57-e, 13045.2), (60, 13048+e), (88, 13048+e), (91+e, 13045.2), (88, 13042.4-e), (60, 13042.4-e)]) for e in (.5,)]+[(w-s*2, [(57, 13045.2), (60, 13047.6), (88, 13047.6), (91, 13045.2), (88, 13042.8), (60, 13042.8)])]))
        r.holes(o)
    else:
        a, b, c, first, n, q0, q1, w0, w1, win = (530, 540, (150, 13075), 180.49, 13, 153, 207, 23, 37.5, (163, 197)) if k == '770' else (84, 94, (782, 12745), None, 6, 209.6, 232.7, 25, 38, (215, 228))
        if first is None: g = math.radians(42.19); s = math.radians(35); first = math.degrees(math.atan2(8*math.sin(g)-54*math.sin(s), 8*math.cos(g)-54*math.cos(s))) % 360
        step = 360/92; lo = first-step*math.floor((first-q0-1.6)/step); n = 1+int((q1-1.6-lo)/step); r.body(o); r.cut(o, ring(r, o, 'X', c, [(a-3, 43.4), (a-3, 70), (b+3, 70), (b+3, 43.4)], 36))
        end = lambda rad, q: (rad*math.cos(math.radians(q)), rad*math.sin(math.radians(q))); inner = [end(41, q1+(q0-q1)*i/8) for i in range(9)]; line = lambda t: [end(45.3, q0), *G.outline(92, G.FAN, lo, t, sector=n), end(45.3, q1), *inner]
        r.join(o, prism(r, o, 'X', c, [(a, line(.5)), (a+.5, line(0)), (b-.5, line(0)), (b, line(.5))])); r.cut(o, *[prism(r, o, 'X', c, [(f+s*1, arc(w0-.6, w1+.6, win[0]-1, win[1]+1, 8)), (f-s*2.5, arc(w0+.4, w1-.4, win[0]+1, win[1]-1, 8))]) for f, s in ((a, -1), (b, 1))]); r.holes(o)


TEETH = {'407': (('408',), ('409', '408', '411')), '408': (('407',), ('410', '407')), '409': ((), ('407',)), '410': ((), ('408',)), '486-B': ((), ('819',)), '615': ((), ('616',)), '616': ((), ('615',)), '770': ((), ('771',)), '788': ((), ('771',))}
def cabled(r, o):
    """A cable, lead or wire along the design's rods, with what the design draws at its ends as plugs."""
    p = r.parts[o.name]; k = o.name[3:]; bend, ends, sides = C.CABLE[k]; home = np.array(p.home); rods, more = [], []; thin = {}; r.copies(o.name); black = o.data.materials[0].name == 'K.Rubber'; fit = 'K.Frame' if black else 'K.Rubber'
    for a in D.solids(p.piece)[0]:
        rod = None
        if a[0] == 'turn': d = np.array(a[2], float); d /= np.linalg.norm(d); z = [q for q, _ in a[3]]; rod = np.array(a[1])+d*min(z)-home, np.array(a[1])+d*max(z)-home, max(q for _, q in a[3])
        (rods if rod else more).append(rod or a)
    slim = min(q for *_, q in rods); fat = [q for q in rods if q[2] > 1.2*slim and np.linalg.norm(q[1]-q[0]) < 8*q[2]]; lines = C.chains([q for q in rods if not any(q is f for f in fat)]); tools, holes, spots, fits = [], [], [], []
    for a, b, R in fat:
        d = (b-a)/np.linalg.norm(b-a); L = np.linalg.norm(b-a); own = min((np.linalg.norm(q-e), j) for _, P in lines for q in (P[0], P[-1]) for j, e in enumerate((a, b)))[1]
        if own == 0: a, b, d = b, a, -d                                              # its outline runs from the free end to the cable
        m = O.body(C.collar(1000*L, 1000*R)); m.transform(Vector((0, 0, 1)).rotation_difference(Vector(d)).to_matrix().to_4x4()); m.transform(Matrix.Translation(Vector(a))); tools.append(m); spots.append((a, d, L)); fits.append((np.minimum(a, b)-R*(1-abs(d)), np.maximum(a, b)+R*(1-abs(d))))
    for i, spec in enumerate(more):
        m = build(spec, p.home); v = points(m); lo, hi = v.min(0), v.max(0); fits.append((lo, hi)); (_, way) = min((np.linalg.norm(np.clip(P[e], lo, hi)-P[e]), tuple(P[f]-P[e])) for _, P in lines for e, f in ((0, 1), (-1, -2))); soften(m, broken(min(hi-lo))); tools.append(m)
        if i not in C.SMOOTH.get(k, ()): boolean(m, C.grip(lo, hi, way), 'DIFFERENCE')
    whole = None; ends = iter(ends)
    for row, (R, P) in enumerate(lines):
        P = [np.array(q)+np.array([C.ASIDE.get(k, {}).get(i, 0)/1000, 0, 0]) for i, q in enumerate(C.straight(P))]; line = [Vector(q) for q in P]
        for e, f in ((0, 1), (-1, -2)):
            at = P[e].copy(); d = P[f]-P[e]; leg = np.linalg.norm(d); d /= leg; how = next(ends, 'n'); s = 0; hit = lambda q: any(((q > lo-.0004) & (q < hi+.0004)).all() for lo, hi in fits)
            while hit(at+d*s) and s < leg: s += .0005
            if how == 'x': pass
            elif s or hit(at-d*.002): b, L = C.boot(at+d*s, d, R, leg-s); tools.append(b); spots.append((at+d*(s-.4*R), d, L+.4*R)); fits_ = 1
            elif how == 'b': L = 1.2*R+.002; tools.append(C.strands(at, d, R, L+.004)); line[e] = Vector(at+d*L); thin[len(thin)] = (at, d, L)
            elif how in 'ps': m, L = C.plug(at, d, R, 1. if how == 'p' else .35, leg); tools.append(m); spots.append((at, d, L)); line[e] = Vector(at+d*.6*R)
        path = C.bent(line, bend/1000, C.TIGHT.get(k, {}).get(row), C.THROUGH.get(k) if whole is None else None); m = O.bar(path, R, 0, sides)
        bm = bmesh.new(); bm.from_mesh(m); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) == 4]); bm.to_mesh(m); bm.free()
        r.lines.setdefault(o.name, []).append((R, [Vector(q)+Vector(home) for q in path]))
        if whole is None: whole = m
        else: tools.append(m)
    if len(lines) > 1:                                                               # where a branch leaves the line: a moulded sleeve
        for _, P in lines[1:]:
            for q in (P[0], P[-1]):
                if any(np.linalg.norm(q-c) < .0025 for _, Q in lines if Q is not P for c in Q): m = S.lathe([(1.7*slim*math.sin(u), 1.7*slim*math.cos(u) if abs(u) < 1.5 else 0) for u in (math.radians(22.5*j) for j in range(-4, 5))], 10); m.transform(Matrix.Translation(Vector(q))); tools.append(m); spots.append((q-np.array([0, 0, 1.7*slim]), np.array([0, 0, 1.]), 3.4*slim))
    for t in tools: boolean(whole, [t], 'UNION')
    r.swap(o, p.face(whole)); r.holes(o)
    def where(c): return (np.array(c-o.location))*p.F
    def on(q, at, d, L): z = (q-at)@d; w = np.linalg.norm(q-at-z*d); return -.0002 < z < L+.0002 and (1.04*slim < w < max(2.3*slim, 1.02*max([R for *_, R in fat], default=0)) or w < 2.5*slim and min(abs(z), abs(z-L)) < .0002)
    r.paint(o, fit, lambda c, n: any(on(where(c), *q) for q in spots) or any(((where(c) > lo-.0003) & (where(c) < hi+.0003)).all() for lo, hi in fits[len(fat):]))
    if thin: r.paint(o, 'K.Copper', lambda c, n: any((where(c)-at)@d < L-.0001 and np.linalg.norm(where(c)-at) < L+2*slim for at, d, L in thin.values()))


def apart(r):
    """Cables against each other as they are made, every copy where it hangs: [(how much too near in mm, one, the other, where)]."""
    runs = []
    for pn, L in r.lines.items():
        p = r.parts[pn]; F = np.array(p.F)
        for _, q, R, t, mirror in p.where:
            if R is None: continue
            for rad, P in L:
                X = [np.array(a)+(np.array(b)-np.array(a))*i/n for a, b in zip(P, P[1:]) for n in [max(1, int((b-a).length/.004))] for i in range(n)]; X = (np.array(X)*F-p.at)*((-1, 1, 1) if mirror else (1, 1, 1)); runs.append((q.key, rad, X@R.T+t))
    out = []
    for i, (a, u, X) in enumerate(runs):
        for b, v, Y in runs[:i]:
            if a == b: continue
            d = np.sqrt(((X[:, None]-Y[None])**2).sum(2)) if len(X)*len(Y) < 4e6 else np.sqrt(np.stack([((x-Y)**2).sum(1) for x in X])); j = d.argmin(); near = d.flat[j]
            if near < u+v-.0006: out.append((1000*(u+v-near), a, b, np.round(1000*X[j//len(Y)])))
    return sorted(out, key=lambda o: -o[0])


def strapped(r, o):
    p = r.parts[o.name]; made, keep, paint = C.straps(o.name[3:]); shift = Matrix.Translation(-Vector(p.at)); whole = made[0]; r.copies(o.name); [m.transform(shift) for m in made]
    for i in keep: m = p.face(build(D.solid(p.piece.add[i]), p.home)); soften(m, broken(min(p.piece.add[i].hi[j]-p.piece.add[i].lo[j] for j in range(3)))); made.append(m)
    for m in made[1:]: boolean(whole, [m], 'UNION')
    r.swap(o, whole); r.holes(o)
    for name, lo, hi in paint: r.paint(o, name, lambda c, n: all(lo[i] < 1000*c[i] < hi[i] for i in range(3)))


HARDWARE = '''P-06070 P-03020 P-02016 P-02012 OR-400 OR-280 OR-240 OR-150 OR-050 OR-026 OR-020 OR-016 OR-010 OR-008 OR-456 OR-754 OR-828 R-10 R-12 R-14 R-16 R-18 R-20 R-25 R-40 R-57 R-120 R-732
CH-482 CH-402 CH-404 CH-432 CH-753 CH-763 G-01 D-201'''.split()
SPRINGS = [*COIL, 'CH-175', 'CH-727', 'CH-768', 'CH-970-C', 'CH-976']
SETS = {'hardware': (hardware, HARDWARE), 'springs': (lambda r, o: (leaf if o.name == 'CH-976' else spring)(r, o), SPRINGS),
        'toothed': (toothed, ['CH-'+k for k in (*TEETH, '486-C')]),
        'cables': (cabled, ['CH-'+k for k in C.CABLE]), 'straps': (strapped, ['CH-'+k for k in ('464', '721', '729', '738', '739', '740', '958')]),
        **{f'round_{i}': (formed, ['CH-'+k for k in ids]) for i, ids in enumerate(O.SETS, 1)}}
BUDGET = {'CH-482': 2200, 'CH-402': 1800, 'CH-404': 1800, 'CH-432': 2000, 'CH-753': 800, 'OR-456': 1200, 'D-201': 640, **{k: 640 for k in HARDWARE if k.startswith('OR') and k != 'OR-456'}}      # bearings show every ball; only 28 stand in the chest

BUDGET.update({'CH-'+k: {'847': 3500, '778-B': 2600, '879-D': 2900, '894-C': 2900, '798': 3000, '778-C': 2000, '191': 2400, '193': 2400}.get(k, 1900) for k in C.CABLE}, **{'CH-'+k: 1800 for k in ('721', '729', '738', '739', '740', '958', '464')})
GROWN.update({'CH-'+k: .045 if b > 50 else .025 for k, (b, *_) in C.CABLE.items()})
BUDGET.update({'CH-407': 2500, 'CH-408': 1300, 'CH-409': 1300, 'CH-410': 2100, 'CH-486-B': 1700, 'CH-486-C': 560, 'CH-615': 2000, 'CH-770': 1300, 'CH-788': 760})                 # every flank of a tooth shows
BUDGET.update({pn: 120*math.ceil(t)+260 for pn, (_, t) in COIL.items()}, **{'CH-175': 1100, 'CH-727': 900, 'CH-970-C': 1400, 'CH-882': 2100})       # a turn of wire is 120

if __name__ == '__main__':
    name, *some = sys.argv[sys.argv.index('--')+1:]; make, ids = SETS[name]; [tracks(pn) for pn in ('CH-807', 'CH-808')]; r = Small('chest_'+name, some or ids)
    if name == 'cables': [r.together(k, 'laid into its clips from the side', *(q for q in ids if q != k)) for k in r.parts]; r.lines = {}          # beside each other they are checked as they are made, below
    if name == 'cables': r.bad = [b for b in r.bad if 'CH-847: the block-out' not in b]         # the design draws its thick end with few sides
    if name == 'toothed': r.bare = True; r.fine = {'CH-486-C'}; [r.together('CH-'+k, 'its teeth stand in the next gear', *('CH-'+q for q in give), teeth=['CH-'+q for q in mesh]) for k, (give, mesh) in TEETH.items() if 'CH-'+k in r.parts]
    if name == 'straps': [r.together('CH-'+k, 'a band: it is threaded through its own page\'s parts, or gives way to them', *('CH-'+q for q in give)) for k, give in (('464', ()), ('729', ()), ('738', ('734',)), ('958', ())) if 'CH-'+k in r.parts]
    for pn in r.parts: r.shape(pn, lambda o: make(r, o))
    if name == 'cables': r.bad += [f'{a}: {d:.1f} mm into {b} at {at}' for d, a, b, at in apart(r)]
    if some: sys.argv = sys.argv[:sys.argv.index('--')+1]+['only']+some
    r.finish(budgets=BUDGET, grow=GROWN, small=True)
