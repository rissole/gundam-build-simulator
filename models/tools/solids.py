"""A design kit's shapes as data, for modelling: every solid a sub-assembly draws, read back as something a mesh can be built from exactly.

The design draws with one of two kits, design/torso/chest/parts/kit.py and design/torso/backpack/parts/kit.py: import that folder's `kit` before this module, and this module
before any sub-assembly. Used by models/chest/src/design.py and models/boosters/src/design.py. Pure Python; Blender is not needed.

A solid is ('hull', points), ('turn', origin, axis, [(along, radius), ...], sides) or ('faces', polygons), ('cut', solid, [solids])
for one drilled in the design, ('join', [solids]) for several drawn as one, or ('moved', solid, matrix, offset): the solid's point for a point of the piece.
"""
import itertools, math, random, sys
import kit

MEANT = 12          # a round thing drawn with fewer sides than this is meant to have them, as a hexagon; more only make the drawing rounder
FLATS = False       # a design that sets this has such a bar tested by its real flats too: the kit's own test takes a hexagon for the round bar through its corners, 13% too wide across the flats


def _keep(name, spec):
    """Wrap one of the kit's solids so the result remembers what it was made from."""
    plain = getattr(kit, name)

    def made(*a, **k):
        s = plain(*a, **k)
        s.spec = spec(s, *a, **k)
        if FLATS and name == 'rod': _by_flats(s, *a, **k)
        return s
    setattr(kit, name, made)


def _corners(s, *a, **k):
    return ('hull', list(dict.fromkeys(tuple(v) for f in s.faces for v in f)))


def _rod(s, o, d, n, r, r0=0, r2=None, m=20):
    r2 = r if r2 is None else r2
    if m < MEANT and r0:                            # a nut: few sides outside, a round bore
        return ('cut', ('turn', tuple(o), kit._unit(d), [(0, r), (n, r2), (n, 0), (0, 0)], m), [('turn', tuple(o), kit._unit(d), [(-.001, r0), (n+.001, r0), (n+.001, 0), (-.001, 0)], 0)])
    line = [(0, r), (n, r2), (n, r0), (0, r0)]
    return ('turn', tuple(o), kit._unit(d), line, m if m < MEANT else 0)      # few sides are meant: a hexagon


def _by_flats(s, o, d, n, r, r0=0, r2=None, m=20):
    """Give a bar that is meant to have few sides the test of its flats, standing as the kit draws them: a corner lies on the first of its two cross axes. A bore through it stays round."""
    if m >= MEANT: return
    way, *cross = kit._basis(d); far = r if r2 is None else r2; c = math.cos(math.pi/m); slope = (far-r)/n*c; lean = 1/math.hypot(1, slope); out = [((2*i+1)*math.pi/m) for i in range(m)]; out = [(math.cos(t), math.sin(t)) for t in out]

    def depth(p):
        q = tuple(a-b for a, b in zip(p, o)); t = kit._dot(q, way); x, y = (kit._dot(q, e) for e in cross); v = min(t, n-t, (r*c+slope*t-max(a*x+b*y for a, b in out))*lean)
        return min(v, math.hypot(x, y)-r0) if r0 else v
    s.depth = depth


def _ball(s, c, r, r0=0, half=None, n=12):
    # a hollow whole ball is the bend of a bent tube: solid here, nobody sees inside
    m = max(12, math.ceil((math.pi/2 if half else math.pi)/(2*math.acos(1-.0003/max(r, .001))))); arc = lambda q, a, b: [(q*math.sin(t), q*math.cos(t)) for t in (a+(b-a)*i/m for i in range(m+1))]
    low = 0 if half else -math.pi/2
    line = arc(r, low, math.pi/2)
    if half: line += arc(r0, math.pi/2, 0) if r0 else [(0, 0)]
    return ('turn', tuple(c), kit._unit(half) if half else (0, 0, 1), line, 0)


def _prism(s, pts, axis, lo, hi):
    """The kit takes a point as inside if it is inside every edge's line. An outline with a dent in it is therefore smaller than drawn: the part all lines leave."""
    k = 'xyz'.index(axis); side = 1 if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(pts, pts[1:]+pts[:1])) > 0 else -1; left = [tuple(p) for p in pts]
    for a, b in zip(pts, pts[1:]+pts[:1]):
        n = math.dist(a, b); d = lambda p: side*((b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0]))/n; out = []
        for p, q in zip(left, left[1:]+left[:1]):
            u, v = d(p), d(q)
            if u >= -1e-9: out.append(p)
            if min(u, v) < -1e-9 and max(u, v) > 1e-9: out.append(tuple(x+(y-x)*u/(u-v) for x, y in zip(p, q)))
        left = out
    return ('hull', [(*p[:k], t, *p[k:]) for t in (lo, hi) for p in left])


for _n, _s in (('box', _corners), ('bar', _corners), ('prism', _prism), ('rod', _rod), ('ball', _ball)):
    _keep(_n, _s)


def _where(outer, inner):
    """How a Shape hands points on to the one inside it: rows of a matrix and an offset, or None where it passes them unchanged."""
    real, seen = inner.depth, []
    inner.depth = lambda p: seen.append(tuple(p)) or 0
    try:
        got = [(outer.depth(p), seen[-1])[1] if not seen.clear() else 0 for p in ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1))]
    except Exception: got = None
    finally: inner.depth = real
    if got is None or got == [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)]: return None
    return [[got[k+1][i]-got[0][i] for k in range(3)] for i in range(3)], got[0]


def _sector(v):
    """The dock's ring sector, every 3 degrees and at the corners of its flats."""
    A0, A1, r0, r1, xc, zc, CZ = v['A0'], v['A1'], v['r0'], v['r1'], v['xc'], v['zc'], 11.95
    n = math.ceil((A1-A0)/math.radians(3)-1e-6); T = [A0+(A1-A0)*i/n for i in range(n+1)]
    for r in (r0, r1):
        T += [k+s*t for q, f in ((zc, math.asin), (xc, math.acos)) if q < r for t in [f(q/r)] for k in (-2*math.pi, -math.pi, 0, math.pi, 2*math.pi) for s in (1, -1)]
    T = sorted({round(t, 9) for t in T if A0-1e-9 <= t <= A1+1e-9})
    def pt(r, t, y): k = min(1, zc/max(1e-9, r*abs(math.sin(t))), xc/max(1e-9, r*abs(math.cos(t)))); return (r*k*math.cos(t), y, CZ+r*k*math.sin(t))
    y0, y1 = v['y0'], v['y1']; fs = [[pt(r0, t, y0), pt(r1, t, y0), pt(r1, t, y1), pt(r0, t, y1)] for t in (T[0], T[-1])]
    for a, b in zip(T, T[1:]):
        fs += [[pt(r, a, y0), pt(r, b, y0), pt(r, b, y1), pt(r, a, y1)] for r in (r0, r1)]+[[pt(r0, a, y), pt(r1, a, y), pt(r1, b, y), pt(r0, b, y)] for y in (y0, y1)]
    return ('faces', fs)


def _arc(r, a, b):
    """(along, out) on a circle of radius r from angle a to b, close enough that the chords stay within 0.3 mm."""
    n = max(2, math.ceil(abs(b-a)/(2*math.acos(1-.0003/r)))); return [(r*math.cos(a+(b-a)*i/n), r*math.sin(a+(b-a)*i/n)) for i in range(n+1)]


def _round(v, world):
    """The shoulder's shapes about its ball's centre C and the arm's line U: part of a hollow ball, a cap of one, or part of a flat ring, turned and then cut at its ends."""
    C, U, at = world['C'], world['U'], world['L']; r0, r1, line = v['r0'], v['r1'], []
    if 'c0' in v: line = [(v['t0'], r0), (v['t0'], r1), (v['t1'], r1), (v['t1'], r0)]; ends = [(v['c0'], v['s0'], 0), (-v['c1'], -v['s1'], 0)]
    elif 't0' in v:
        rho, ends = v['rho'], [(c*k, s*k, v['gap']/2) for (c, s), k in zip(v['w'], (1, -1))]; how = []
        for r, turn in ((r1, 1), (r0, -1)):
            top = math.sqrt(max(0, r*r-rho*rho)); lo, hi = max(v['t0'], -top), min(v['t1'], top); how.append((lo == v['t0'], hi == v['t1'])); line += _arc(r, *[math.acos(q/r) for q in (lo, hi)][::turn])
            if turn == 1 and how == [(how[0][0], True)] and math.sqrt(max(0, r0*r0-rho*rho)) < v['t1']: line.append((v['t1'], rho))      # its flat end runs in to the bore, the bore back to the inner ball
        if how[0][0] != how[1][0] or how[1][1] and not how[0][1]: raise ValueError('a piece of a ball that ends on its bore outside and on a flat inside: add that corner')
    else: rho, ends = v['rho'], []; line = [(-t, q) for r, k in ((r1, 1), (r0, -1)) for t, q in _arc(r, 0, math.asin(rho/r))[::k]]
    far, wide = 2*r1, [min(t for t, _ in line)-r1, max(t for t, _ in line)+r1]
    # what lies beyond an end: points where b*c-a*s is less than half the gap
    beyond = [('hull', [at(t, *(c*u-s*w, s*u+c*w)) for t in wide for u in (-far, far) for w in (gap, -far)]) for c, s, gap in ends]
    body = ('turn', tuple(C), tuple(U), line, 0); return ('cut', body, beyond) if beyond else body


def _flats(s, v, world):
    """A round bar with two flats, h from its middle."""
    k = world['CZ']+world['PZ']/1000; h = v['h']/1000; far = .5
    return ('cut', s.spec, [('hull', [(x, y, z) for x in (s.lo[0]-.01, s.hi[0]+.01) for y in (s.lo[1]-.01, s.hi[1]+.01) for z in q]) for q in ((k+h, k+far), (k-far, k-h))])


def _planes(H, faces):
    """A solid between two outlines, which the kit tests as the room behind all its flats: smaller than drawn where the outline has a dent."""
    drawn = [list(f[1]) if f[0] == 'soft' else list(f) for f in faces]; dot = kit._dot; deep = lambda p: min(dot(m, p)-d for m, d in H)
    if min(deep(p) for f in drawn for p in f) > -1e-4: return ('faces', drawn)
    pts = []
    for (a, p), (b, q), (c, r) in itertools.combinations(H, 3):
        v = dot(a, kit._cross(b, c))
        if abs(v) < 1e-6: continue
        x = tuple((p*i+q*j+r*k)/v for i, j, k in zip(kit._cross(b, c), kit._cross(c, a), kit._cross(a, b)))
        if deep(x) > -1e-7: pts.append(tuple(round(t, 7) for t in x))
    return ('hull', list(dict.fromkeys(pts)))


def carried(spec, R, t):
    """A solid turned (or mirrored) by the rows R and then shifted by t, as data."""
    at = lambda p: tuple(kit._dot(r, p)+q for r, q in zip(R, t)); kind = spec[0]
    if kind == 'hull': return ('hull', [at(p) for p in spec[1]])
    if kind == 'faces': return ('faces', [[at(p) for p in f] for f in spec[1]])
    if kind == 'turn' and not spec[4]: return ('turn', at(spec[1]), tuple(kit._dot(r, spec[2]) for r in R), *spec[3:])
    if kind in ('cut', 'join'): return (kind, *[[carried(x, R, t) for x in a] if isinstance(a, list) else carried(a, R, t) for a in spec[1:]])
    T = tuple(zip(*R)); return ('moved', spec, T, tuple(-kit._dot(r, t) for r in T))


def _plate(v):
    """The booster's flat plate with a round hole: its outline, whose lower edge may rise at 15 degrees from `slope` in."""
    E = dict(zip(v['inside'].__code__.co_freevars, (c.cell_contents for c in v['inside'].__closure__)))['E']; r, z0, z1, slope = v['r'], v['z0'], v['z1'], v['slope']
    def corners(d):
        out = []
        for (u, w, a), (x, y, b) in zip(E, E[1:]+E[:1]):
            m, n, k = u*a[0]+w*a[1]+d, x*b[0]+y*b[1]+d, u*y-w*x; out.append(((m*y-w*n)/k, (u*n-m*x)/k))
        return out
    pts = [(*p, z) for p in corners(0) for z in (z0+slope*v['t'], z1)]+[(*p, z0) for p in corners(slope)]
    return ('cut', ('hull', list(dict.fromkeys(pts))), [('turn', (0, 0, z0-.001), (0, 0, 1), [(0, r), (z1-z0+.002, r), (z1-z0+.002, 0), (0, 0)], 0)])


def _lathe(v):
    """The booster's turned stretches, all round, or a sector of them. Every sector has its edges on one grid of 4 or 6 degrees and its ends on the chords between, so that neighbours in a part share their flats."""
    S, c, sec = v['S'], v['c'], v['sec']; out = []
    for z0, z1, i0, si, _, o0, so, _, _ in S:
        i1, o1 = i0+si*(z1-z0), o0+so*(z1-z0); line = [(z0, o0), (z1, o1), (z1, i1), (z0, i0)]
        if not sec or sec[1] >= 180: out.append(('turn', (*c, 0), (0, 0, 1), line, 0)); continue
        g = 4 if max(o0, o1) > .18 else 6; a, b = sec[0]-sec[1], sec[0]+sec[1]; A = [a]+[g*k for k in range(math.floor(a/g)+1, math.ceil(b/g)) if a+1e-6 < g*k < b-1e-6]+[b]
        def pt(t, r, z): m = g*(math.floor(((a+b)/2 if len(A) == 2 else min(max(t, a+1e-6), b-1e-6))/g)+.5); r *= math.cos(math.radians(g/2))/math.cos(math.radians(t-m)); return (c[0]+r*math.cos(math.radians(t)), c[1]+r*math.sin(math.radians(t)), z)
        ring = [[pt(t, r, z) for z, r in line] for t in A]; fs = [ring[0], ring[-1]]
        for p, q in zip(ring, ring[1:]): fs += [[p[k], q[k], q[(k+1) % 4], p[(k+1) % 4]] for k in range(4)]
        out.append(('faces', fs))
    return out[0] if len(out) == 1 else ('join', out)


def _limits(held):
    """The planes a shape's test keeps to beside the solid it was made from: a pocket milled down to a depth. Each is (normal, distance), and dot(normal, p)+distance is how far inside p lies."""
    number = lambda v: isinstance(v, (int, float)); return [h for h in held if isinstance(h, tuple) and len(h) == 2 and isinstance(h[0], (tuple, list)) and len(h[0]) == 3 and all(map(number, h[0])) and number(h[1])]


def _kept(faces, plane):
    """The corners of what a plane leaves of a convex solid."""
    far = lambda p: kit._dot(plane[0], p)+plane[1]; rings = [[tuple(p) for p in (f[1] if f[0] == 'soft' else f)] for f in faces]; out = [p for f in rings for p in f if far(p) >= 0]
    for p, q in ((p, q) for f in rings for p, q in zip(f, f[1:]+f[:1])):
        a, b = far(p), far(q)
        if a*b < 0: p, q, a, b = (p, q, a, b) if p < q else (q, p, b, a); out.append(tuple(round(u+(v-u)*a/(a-b), 9) for u, v in zip(p, q)))
    return list(dict.fromkeys(out))


def _same(s, base, move, planes, holes):
    """Whether a shape's test says what its data says. One that knew of a limit nobody read lost the front's 12 mm lip round the intake, in the block-out and so in the check too."""
    rng = random.Random(1); at = lambda p: p if move is None else tuple(kit._dot(r, p)+o for r, o in zip(*move))
    for _ in range(400):
        p = tuple(rng.uniform(a, b) for a, b in zip(s.lo, s.hi)); d = min([base.depth(at(p))]+[kit._dot(n, p)+k for n, k in planes]+[-h.depth(p) for h in holes]); e = s.depth(p)
        if min(abs(d), abs(e)) > 1e-4 and (d > 0) != (e > 0): return False
    return True


def solid(s):
    """A Shape as data. One made by hand is read from its faces, and what was drilled out of it or how it was moved from what its test remembers."""
    names = dict(zip(s.depth.__code__.co_freevars, (c.cell_contents for c in s.depth.__closure__ or ()))); world = s.depth.__globals__
    if set(names) == {'d', 'h'} and hasattr(s, 'spec'): return _flats(s, names, world)
    if hasattr(s, 'spec'): return s.spec
    if set(names) == {'T', 'o'} and isinstance((s.depth.__defaults__ or (0,))[0], kit.Shape): return carried(solid(s.depth.__defaults__[0]), tuple(zip(*names['T'])), names['o'])
    if set(names) == {'S', 'c', 'sec'}: return _lathe(names)
    if {'inside', 'slope', 'r', 't'} <= set(names): return _plate(names)
    if set(names) == {'M', 'o', 's'}: return ('moved', solid(names['s']), *_where(s, names['s']))
    if set(names) == {'H'}: return _planes(names['H'], s.faces)
    if set(names) == {'g'} and s.depth.__qualname__.startswith('half_ring.'): x, y, z = s.hi; return ('cut', solid(names['g']), [('hull', [(a, b, c) for a in (-x-.01, 0) for b in (s.lo[1]-.01, y+.01) for c in (s.lo[2]-.01, z+.01)])])      # the arm's half ring: drawn in 24 flats, 1.3 mm off its own round test on the cuff
    if {'r0', 'r1'} <= set(names) and {'loc', 'U'} <= set(world) and 'loc' in s.depth.__code__.co_names: return _round(names, world)
    if {'A0', 'A1', 'xc', 'zc'} <= set(names): return _sector(names)
    held = list(names.values())+list(s.depth.__defaults__ or ())
    inner = [h for h in held if isinstance(h, kit.Shape)]
    holes = [x for h in held if isinstance(h, (list, tuple)) for x in h if isinstance(x, kit.Shape)]
    same = next((h for h in inner if h.faces is s.faces), None)
    base = solid(same) if same is not None else ('faces', [list(f[1]) if f[0] == 'soft' else list(f) for f in s.faces])
    move = _where(s, same) if same is not None else None
    planes = _limits(held) if same is not None else []
    if same is not None and not hasattr(s, 'read'): s.read = _same(s, same, move, planes, holes)
    if same is not None and not s.read: raise ValueError(f'a shape between {s.lo} and {s.hi} has a test that says more than its data: {sorted(names)}')
    if planes:
        if move or base[0] != 'hull' or len(planes) > 1: raise ValueError(f'a limit on a shape that is moved, not convex or has another: add that to solid(), {sorted(names)}')
        base = ('hull', _kept(s.faces, planes[0]))
    if move: base = ('moved', base, *move)
    return ('cut', base, [solid(h) for h in holes]) if holes else base


def solids(piece):
    """A piece's solids and holes as data. A whole ball round the middle of something turned gets that thing's axis, so that both have their edges in the same rings: crossed, they leave slivers."""
    def turns(s): return turns(s[1]) if s[0] in ('moved', 'cut') else [t for x in s[1] for t in turns(x)] if s[0] == 'join' else [s] if s[0] == 'turn' else []
    def whole_ball(t): r = math.hypot(*t[3][0]); return t[4] == 0 and abs(t[3][0][0]+r) < 1e-9 and all(abs(math.hypot(*q)-r) < 1e-9 for q in t[3])
    add, cut = [solid(a) for a in piece.add], [solid(c) for c in piece.cut]; wide = [t for s in add+cut for t in turns(s) if not whole_ball(t)]
    def lean(s):
        if s[0] in ('moved', 'cut'): return (s[0], lean(s[1]), *s[2:])
        if s[0] != 'turn' or not whole_ball(s): return s
        for t in sorted(wide, key=lambda t: -max(r for _, r in t[3])):
            o = [a-b for a, b in zip(s[1], t[1])]; k = kit._dot(o, t[2])
            if math.dist(o, [k*v for v in t[2]]) < 1e-6: return (*s[:2], t[2], *s[3:])
        return s
    flat = lambda v: [x for s in v for x in (flat(s[1]) if s[0] == 'join' else [s])]                # stretches drawn as one are joined with the rest
    return stacked([lean(s) for s in flat(add)]), [lean(s) for s in flat(cut)]


def stacked(add):
    """Turned pieces standing end to end on one axis as one outline: joined as solids, their ring-shaped faces leave flaps."""
    if len(add) < 2 or any(s[0] != 'turn' or s[4] or len(s[3]) != 4 for s in add): return add
    o, d = add[0][1:3]; segs = []
    for _, p, e, line, _ in add:
        k = kit._dot([a-b for a, b in zip(p, o)], d); same = kit._dot(d, e)
        if abs(abs(same)-1) > 1e-9 or math.dist([a-b for a, b in zip(p, o)], [k*v for v in d]) > 1e-6: return add
        (a, r), (b, r2), (_, q2), (_, q) = [(k+t*same, r) for t, r in line]; segs.append((a, b, r, r2, q, q2) if a < b else (b, a, r2, r, q2, q))
    segs.sort()
    for a, b in zip(segs, segs[1:]):
        if abs(a[1]-b[0]) > 1e-6 or max(a[5], b[4]) > min(a[3], b[2])-1e-4: return add
    line = [p for a, b, r, r2, _, _ in segs for p in ((a, r), (b, r2))]+[p for a, b, _, _, q, q2 in reversed(segs) for p in ((b, q2), (a, q))]
    return [('turn', o, d, [p for i, p in enumerate(line) if math.dist(p, line[i-1]) > 1e-9], 0)]
