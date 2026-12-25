"""Form for the chest's parts that need no modeller, read from the design itself: fields between ribs, bosses, relieved seats, grooves, broken edges. The families' scripts use it: plain_flat.py.

shape(r, o, how) works on any part made of flat faces. For every flat face it lays a grid, asks the check's own `kept` which cells touch a neighbour, a screw or a hole, and sinks
fields into what is left: ribs run through the bolts, a boss stays round each hole, long beams get diagonals. Then it is checked; what fails is tried again with less, and the caller is told.
"""
import contextlib, io, math, sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import broken, clipped, inset, parted, turned

SPECIAL = {}                                                       # part number: what its body gets before anything else, plain_flat.py fills it
quiet = lambda: contextlib.redirect_stdout(io.StringIO())
mid = lambda lo, v, hi: max(lo, min(hi, v))


class How:
    """How a kind of part is made. bay: length of a bay against its width; truss: beams get diagonals; deep: share of the thickness a field may take; most: its greatest depth;
    seats: fields under neighbours too; rows: a face is split in that many strips across; draft: how far a field's floor is smaller, as a share of its depth.
    split: the most fields one free stretch between two rows of bolts is parted into; few: a face's further fields must be that share of its first; share: of the part's surface that gets fields, on the faces with
    most room and on those that would stay bare; round: field corners as arcs; corner: the outline's own corners rounded by that share of the part's middle size, where nobody touches them."""
    def __init__(s, bay=1.5, truss=False, deep=.32, most=.014, seats=True, rows=1, draft=.45, clip=.16, least=.10, fine=1, steel=True, margin=.13, wide=0, split=99, few=0, share=9, round=False, corner=0):
        s.__dict__.update({k: v for k, v in locals().items() if k != 's'})
    def but(s, **k): return How(**{**{a: b for a, b in s.__dict__.items()}, **k})


def flats(m):
    """The flat faces of a mesh: (normal, a point, axes u and v, triangles in uv, rim edges in uv), u along the longest edge."""
    bm = bmesh.new(); bm.from_mesh(m); bm.faces.ensure_lookup_table(); m.calc_loop_triangles(); T = {}; seen = set(); out = []
    for t in m.loop_triangles: T.setdefault(t.polygon_index, []).append([np.array(m.vertices[i].co) for i in t.vertices])
    for f in sorted(bm.faces, key=lambda f: -f.calc_area()):
        if f.index in seen: continue
        n, c = f.normal.copy(), f.verts[0].co.copy(); own, todo = {f}, [f]
        while todo:
            for e in todo.pop().edges:
                for g in e.link_faces:
                    if g not in own and g.index not in seen and g.normal.dot(n) > .99995 and all(abs((v.co-c).dot(n)) < 1e-4 for v in g.verts): own.add(g); todo.append(g)
        seen |= {g.index for g in own}; rim = [e for g in own for e in g.edges if sum(k in own for k in e.link_faces) == 1]
        if not rim: continue
        tris = np.array([t for g in own for t in T[g.index]]); a, b = max(([np.array(v.co) for v in e.verts] for e in rim), key=lambda p: np.linalg.norm(p[1]-p[0])); n = np.array(n)
        u = (b-a)/np.linalg.norm(b-a); u -= n*(u@n); u /= np.linalg.norm(u); v = np.cross(n, u); O = np.array(c); flat = lambda P: np.stack([(P-O)@u, (P-O)@v], -1)
        area = np.linalg.norm(np.cross(tris[:, 1]-tris[:, 0], tris[:, 2]-tris[:, 0]), axis=1).sum()/2
        out.append(dict(n=n, o=O, u=u, v=v, tris=flat(tris), rim=np.array([flat(np.array([w.co for w in e.verts])) for e in rim]), area=area))
    bm.free(); return out


def within(tris, P):
    hit = np.zeros(len(P), bool)
    for a, b, c in tris:
        d = np.array([b-a, c-a]).T
        if abs(np.linalg.det(d)) < 1e-12: continue
        s = (P-a)@np.linalg.inv(d).T; hit |= (s[:, 0] > -1e-6) & (s[:, 1] > -1e-6) & (s.sum(1) < 1+1e-6)
    return hit


def near(rim, P):
    out = np.full(len(P), 9.)
    for a, b in rim:
        d = b-a; h = np.clip(((P-a)@d)/(d@d+1e-18), 0, 1); out = np.minimum(out, np.linalg.norm(P-a-h[:, None]*d, axis=1))
    return out


def widest(ok, least):
    """The largest rectangle of free cells at least `least` = (cells along, cells across), or None: (i0, i1, j0, j1)."""
    nu, nv = ok.shape; H = np.zeros(nv, int); best = (0, None)
    for i in range(nu):
        H = np.where(ok[i], H+1, 0); stack = []
        for j in range(nv+1):
            h = H[j] if j < nv else 0; start = j
            while stack and stack[-1][1] >= h:
                s, k = stack.pop(); wide = j-s
                if min(k, wide) >= least and k*wide > best[0]: best = (k*wide, (i-k+1, i+1, s, j))
                start = s
            if h: stack.append((start, h))
    return best[1]


def rooms(r, o, f, how, size):
    """The free rectangles of one flat face, the bosses standing in them, and how deep a field may go there."""
    p = r.parts[o.name]; lo, hi = f['tris'].reshape(-1, 2).min(0), f['tris'].reshape(-1, 2).max(0); L, W = hi-lo; w = min(L, W)
    f['open'] = w/2
    if w < .012 or f['area'] < .0004: return []
    step = max(w/22, max(L, W)/150, .0008); nu, nv = max(3, math.ceil(L/step)), max(3, math.ceil(W/step)); us, vs = lo[0]+(np.arange(nu)+.5)*L/nu, lo[1]+(np.arange(nv)+.5)*W/nv; du, dv = L/nu, W/nv
    P = np.array([(a, b) for a in us for b in vs]); at = lambda q, d: f['o']+q[:, :1]*f['u']+q[:, 1:]*f['v']-d*f['n']
    inn = within(f['tris'], P); edge_ = near(f['rim'], P); margin = mid(.0022, how.margin*w, .022)
    f['open'] = float(edge_[inn].max()) if inn.any() else 0; keep, seat = np.zeros(len(P), bool), np.full(len(P), -1); k, s = r.kept(p, at(P[inn], 0)); keep[inn], seat[inn] = k, s
    # how thick it is behind the face, on the part as it is now
    now = tree(o.data); thick = np.full(len(P), 0.)
    for i in np.nonzero(inn)[0][::max(1, inn.sum()//400)]: hit = now.ray_cast(Vector(at(P[i:i+1], 2e-5)[0]), Vector(-f['n']))[3]; thick[i] = hit or 0
    t = thick[thick > 0]
    if not len(t): return []
    t = float(np.percentile(t, 20)); deep = min(how.most, how.deep*t, .3*w)
    if t > 3*w and w < .06*size: return []                         # the edge of a plate
    margin = max(margin, min(deep+wall(size), .24*w))
    if deep < max(.0008, .0105*min(size, .25)) or t-deep < .0012: return []
    # holes: cells a field may not reach at its floor; those of small ones may be left as bosses
    F, home = p.F, np.array(p.home); wall_ = mid(.0025, .012*size+.002, .012); void = np.zeros(len(P), bool); holes = []
    for c in p.piece.cut:
        lo3, hi3 = np.array(c.lo)-wall_, np.array(c.hi)+wall_; hit = np.zeros(len(P), bool)
        def reach(d, gap=wall_):
            X = at(P, d)*F+home; got = np.zeros(len(P), bool)
            for i in np.nonzero(inn & ((X > lo3) & (X < hi3)).all(1))[0]: got[i] = c.depth(tuple(X[i])) > -gap
            return got
        if not reach(1e-4, 0).any():                               # it runs under the face and doesn't open in it, like a tube's bore: it limits how deep, not where
            low = next((d for d in np.linspace(deep, 0, 9)[:-1] if reach(d+wall_*.6).sum() < .02*inn.sum()), 0)
            if low >= max(.0012, .0105*min(size, .25)): deep = min(deep, low)
        for d in (0, deep*.5, deep+wall_*.6): hit |= reach(d)
        if hit.any(): void |= hit; q = P[hit]; holes.append((q.mean(0), (np.ptp(q, axis=0).max()+step)/2))
    hard = keep & (seat < 0); grid = lambda a: a.reshape(nu, nv)
    out = []; base = inn & (edge_ > margin); small = mid(.006, .3*w, max(.034, .12*w)); least = max(2, math.ceil(small/max(du, dv)))
    def grow(mask, by):                                            # cells within `by` of the mask
        n = int(round(by/step)); g = grid(mask).copy()
        for _ in range(n): h = g.copy(); h[1:] |= g[:-1]; h[:-1] |= g[1:]; h[:, 1:] |= g[:, :-1]; h[:, :-1] |= g[:, 1:]; g = h
        return g.ravel()
    seats = [k for k in set(seat[inn])-{-1}]; land_ = land(size)
    masks = [(base & ~grow(keep, margin*.6) & ~void, base & ~grow(keep & (seat >= 0), margin*.6), deep, None)]
    if how.seats:
        for k in seats:
            q = (seat == k); rimless = q & ~grow(inn & ~q & ~hard & ~void, land_+.002)
            masks.append((base & rimless & ~grow(hard, .003) & ~void, base & (rimless | hard | void), min(deep, .008), k)); r.relieved.add(o.name)
    for strict, soft, d, k in masks:
        used = np.zeros(len(P), bool); taken = 0; whole = max(1, (seat == k).sum()) if k is not None else 0
        for _ in range(14):
            R = widest(grid(strict & ~used), least); S = widest(grid(soft & ~used), least) if holes else None; pick = []
            if R: pick.append((R, []))
            if S:                                                  # a big one round some bosses: drawn in until every boss is clear of its rim or outside
                i0, i1, j0, j1 = S
                for _ in range(40):
                    a = (lo[0]+i0*du, lo[0]+i1*du, lo[1]+j0*dv, lo[1]+j1*dv); bad = None; ins = []
                    for q, ra in holes+[(P[i], step/2) for i in np.nonzero(hard & ~void & inn)[0][::3]]:
                        ra2 = ra+.003; gap = [q[0]-a[0], a[1]-q[0], q[1]-a[2], a[3]-q[1]]
                        if min(gap) > -ra2:
                            if min(gap) < ra2+small*.6: bad = (int(np.argmin([gap[0]*(a[3]-a[2]), gap[1]*(a[3]-a[2]), gap[2]*(a[1]-a[0]), gap[3]*(a[1]-a[0])])), q, ra2); break
                            if ra > step: ins.append((q, ra2))
                    if not bad: break
                    side, q, ra2 = bad
                    if side == 0: i0 = max(i0+1, math.ceil((q[0]+ra2-lo[0])/du))
                    if side == 1: i1 = min(i1-1, math.floor((q[0]-ra2-lo[0])/du))
                    if side == 2: j0 = max(j0+1, math.ceil((q[1]+ra2-lo[1])/dv))
                    if side == 3: j1 = min(j1-1, math.floor((q[1]-ra2-lo[1])/dv))
                    if min(i1-i0, j1-j0) < least: break
                if min(i1-i0, j1-j0) >= least and not bad: pick.append(((i0, i1, j0, j1), ins))
            if not pick: break
            net = lambda c: (c[0][1]-c[0][0])*(c[0][3]-c[0][2])*du*dv-sum(3.3*ra*ra for _, ra in c[1]); (i0, i1, j0, j1), ins = max(pick, key=net); g = np.zeros((nu, nv), bool)
            pad = max(1, round(rib(size)/step)); g[max(0, i0-pad):i1+pad, max(0, j0-pad):j1+pad] = True; used |= g.ravel(); cells = (i1-i0)*(j1-j0)
            if k is not None and taken+cells > .5*whole:           # at least half of a seat stays
                f2 = math.sqrt(max(0, .5*whole-taken)/cells); 
                if f2 < .45: break
                di, dj = (i1-i0)*(1-f2)/2, (j1-j0)*(1-f2)/2; i0, i1, j0, j1 = i0+di, i1-di, j0+dj, j1-dj; cells = (i1-i0)*(j1-j0)
                a = (lo[0]+i0*du, lo[0]+i1*du, lo[1]+j0*dv, lo[1]+j1*dv)
                if any(min(q[0]-a[0], a[1]-q[0], q[1]-a[2], a[3]-q[1]) < ra+.004 for q, ra in ins): continue
            taken += cells
            if cells*du*dv < max(.0001, .02*f['area'], how.few*(out[0][3] if out else 0)): break
            out.append(((lo[0]+i0*du, lo[0]+i1*du, lo[1]+j0*dv, lo[1]+j1*dv), ins, d, cells*du*dv))
    return [t[:3] for t in out]


def rib(size): return mid(.0035, .004+.0095*size, .018)


def bays(a, holes, deep, how, size, n=0):
    """One free rectangle as fields: ribs across it at its bolts and between, diagonals in beams."""
    u0, u1, v0, v1 = a; L, W = u1-u0, v1-v0; flip = W > L; g = rib(size)
    if flip: u0, u1, v0, v1 = v0, v1, u0, u1; L, W = W, L; holes = [(q[::-1], ra) for q, ra in holes]
    out = []; rows = how.rows if W/how.rows > 1.6*g else 1; rows = max(rows, math.ceil(W/how.wide)) if how.wide else rows; one = (W-(rows-1)*g)/rows; want = how.bay*one
    lines = []                                                     # a rib runs through a row of bolts, if there is one
    for q, ra in sorted(holes, key=lambda h: h[0][0]):
        if lines and q[0]-lines[-1][-1] < .35*W: lines[-1].append(q[0])
        else: lines.append([q[0]])
    cut = [u0-g/2, *[float(np.mean(l)) for l in lines if len(lines) < 9 and rows == 1], u1+g/2]; ends = [cut[0]]
    for x, y in zip(cut, cut[1:]): k = min(how.split, max(1, round((y-x)/want))) if y-x > 1.7*want else 1; ends += [x+(y-x)*(i+1)/k for i in range(k)]
    ends = [e for i, e in enumerate(ends) if i in (0, len(ends)-1) or (e-ends[0] > .3*W and ends[-1]-e > .3*W)]
    for i, (x, y) in enumerate(zip(ends, ends[1:])):
        for j in range(rows):
            x0, x1, y0, y1 = x+g/2, y-g/2, v0+j*(one+g), v0+j*(one+g)+one
            if min(x1-x0, y1-y0) < 1.2*deep: continue
            box = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; k = mid(.0012, how.clip*min(x1-x0, y1-y0), .045); ins = [(q, ra) for q, ra in holes if x0-ra < q[0] < x1+ra and y0-ra < q[1] < y1+ra]
            free = not any(x0+ra*.6 < q[0] < x1-ra*.6 for q, ra in ins)
            if how.truss and free and rows == 1 and .55 < (x1-x0)/(y1-y0) < 2.6 and min(x1-x0, y1-y0) > .11: c = (box[0], box[2]) if (i+n) % 2 else (box[3], box[1]); out += [(clipped(turned(t), k*.7), ins, deep) for t in parted(box, *c, g)]
            else: out.append((arcs(box, mid(.002, .3*min(x1-x0, y1-y0), .06)) if how.round else clipped(box, k), ins, deep))
    return [(turned([q[::-1] for q in l]), [(b[::-1], ra) for b, ra in h], d) for l, h, d in out] if flip else out


def arcs(line, k):
    """An outline with round corners, three short sides each."""
    out = []; n = len(line); P = [np.array(q, float) for q in line]
    for i in range(n):
        a, b, c = P[i-1], P[i], P[(i+1) % n]; q = min(k, .45*np.linalg.norm(a-b), .45*np.linalg.norm(c-b)); s, e = b+(a-b)*q/np.linalg.norm(a-b), b+(c-b)*q/np.linalg.norm(c-b)
        out += [tuple(s*(1-t)**2+2*b*t*(1-t)*.98+b*.04*t*(1-t)+e*t*t) for t in (0, 1/3, 2/3, 1)]
    return out


def corners(o, k, held):
    """Round the corners of a plate's outline by k: the edges across its thickness, but those where a neighbour, a screw or a hole's wall needs the face."""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.dissolve_limit(bm, angle_limit=1e-3, verts=bm.verts, edges=bm.edges); n = max(bm.faces, key=lambda f: f.calc_area()).normal.copy(); pick = []
    for e in bm.edges:
        a, b = (np.array(v.co) for v in e.verts); d = b-a; L = np.linalg.norm(d)
        if not e.is_manifold or abs(Vector(d/L).dot(n)) < .9995 or not math.radians(50) < e.calc_face_angle_signed(0) < math.radians(130): continue
        if any(min(g.calc_length() for g in f.edges if g is not e and abs(((g.verts[1].co-g.verts[0].co).normalized()).dot(n)) < .5) < 2.6*k for f in e.link_faces if len(f.edges) > 3): continue
        h = np.clip((held-a)@d/(d@d), 0, 1) if len(held) else np.zeros(0)
        if len(held) and (np.linalg.norm(held-a-h[:, None]*d, axis=1) < .75*k).any(): continue
        pick.append(e)
    old = o.data.copy()
    if pick: bmesh.ops.bevel(bm, geom=pick, offset=k, segments=3, profile=.5, affect='EDGES', clamp_overlap=True); bm.to_mesh(o.data)
    bm.free()
    if pick and (not is_closed(o.data) or folded(o.data)): o.data.clear_geometry(); b = bmesh.new(); b.from_mesh(old); b.to_mesh(o.data); b.free(); pick = []
    bpy.data.meshes.remove(old); return len(pick)


def prism(f, rows):
    return build(('hull', [tuple(f['o']+u*f['u']+v*f['v']-d*f['n']) for line, d in rows for u, v in line]), (0, 0, 0))


def ring(q, ra, n=8):
    k = ra/math.cos(math.pi/n); return [(q[0]+k*math.cos(math.pi*(2*i+1)/n), q[1]+k*math.sin(math.pi*(2*i+1)/n)) for i in range(n)]


def tool(f, line, holes, deep, how):
    """A field as a cutter: walls with draft, and the bosses standing in it. One taper from 1 mm outside: a ring of corners exactly in the face can leave a film over the field."""
    line = turned(list(map(tuple, line))); small = inset(line, how.draft*deep); m = prism(f, [(line, -.001), (small, deep)])
    for q, ra in holes:
        if ra > .45*min(np.ptp(np.array(line), axis=0)): return None
        boolean(m, [prism(f, [(ring(q, ra+.0005), -.01), (ring(q, ra+how.draft*deep+.0005), deep+.01)])], 'DIFFERENCE')
    return m if is_closed(m) and len(m.polygons) and volume(m) > 0 else None


def sharp(m):
    """Metres of outward edge nobody has broken."""
    bm = bmesh.new(); bm.from_mesh(m); s = sum(e.calc_length() for e in bm.edges if e.is_manifold and e.calc_face_angle_signed(0) > math.radians(60)); bm.free(); return s


def edges(r, o, c, body):
    """Break the body's edges by c, or by the smaller size that leaves fewest of them sharp."""
    body(); raw = o.data.copy(); all_ = sharp(raw); got = []
    for k, cut in ((c, 0), (.6*c, 0), (c, 1), (.6*c, 1), (.35*c, 0)):
        if k < .00025: continue
        r.swap(o, raw.copy())
        if cut: bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
        with quiet(): broken(o, k)
        got.append((sharp(o.data)/max(all_, 1e-9), k))
        if got[-1][0] < .15: break
    bpy.data.meshes.remove(raw); left, k = min(got, default=(1, 0)); k = next((b for a, b in got if a < left+.1), 0)
    if left > .25: print(f'    {o.name}: {100*left:.0f}% of its edges stay sharp at {1000*k:.1f}')
    return k


def shape(r, o, how, budget=None):
    """Returns what the check still says of the part, [] when it passes with form."""
    p = r.parts[o.name]; size, thinn = max(p.piece.size), min(p.piece.size); p.where = getattr(p, 'where', None) or p.places(); limit = budget or round(r.limit(o.name)*(1.25 if len(p.where) < 3 and size > 1 else 1)); how = how.but(wide=(.97 if how.few else .72)*max(.070, .45*sorted(p.piece.size)[1])*FLOOR); best = None
    r.bare = False; r.tried(o.name, r.parts[o.name].solid, limit, GROW); r.bare = True; held = np.concatenate([p.dots.reshape(-1, 3), p.under.reshape(-1, 3), *p.walls]); done_ = 0
    def body():
        nonlocal done_
        r.body(o)
        if how.corner: done_ = corners(o, mid(.003, how.corner*sorted(p.piece.size)[1], .05), held)
        if o.name in SPECIAL: SPECIAL[o.name](r, o)
    def base(c):
        body()
        if c:
            with quiet(): broken(o, c)
    c = min(edge(size), .14*thinn, .005); c = edges(r, o, c, body) if c > .00025 else 0; body(); raw = o.data.copy(); F = flats(raw); all_ = []; base(c); r.holes(o); plain_n = triangles(o.data); base(c)
    cost = lambda t: 4*len(t[0])+6+34*len(t[1])
    free = [(f, rooms(r, o, f, how, size)) for f in F]; whole = sum(f['area'] for f in F); got = 0; area = lambda R: sum((a[1]-a[0])*(a[3]-a[2]) for a, *_ in R); most_ = max(.070, .45*sorted(p.piece.size)[1])
    if how.share < 1:
        for f, R in sorted(free, key=lambda t: -area(t[1])):
            if 2*f['open'] < .98*most_ and got > how.share*whole: R.clear()
            got += area(R)
    for h in (how, how.but(bay=1.5*how.bay), how.but(bay=1.8*how.bay, truss=False), how.but(bay=2.6*how.bay, truss=False)):
        all_ = [(*t, f) for f, R in free for i, (a, ins, d) in enumerate(R) for t in bays(a, ins, d, h, size, i)]
        if sum(map(cost, all_)) < .94*limit-plain_n: break
    big = lambda t: -abs(sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(t[0], t[0][1:]+t[0][:1])))
    all_.sort(key=big)
    out = lambda line, P: np.array([max(-((b[0]-a[0])*(q[1]-a[1])-(b[1]-a[1])*(q[0]-a[0]))/math.hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(line, line[1:]+line[:1])) for q in P])
    def lost(P, l, h, d, f):                                       # which of these points on the design's surface a field would take away
        X = P-f['o']; e = -(X@f['n']); hit = (e > -.0008) & (e < d+.0008); q = np.stack([X@f['u'], X@f['v']], -1)
        for i in np.nonzero(hit)[0]: hit[i] = out(l, q[i:i+1])[0] < .0012 and not any(np.linalg.norm(q[i]-c) < ra for c, ra in h)
        return hit
    def fine(l, h, d, f, gone, bored):
        """Does a field leave the seats, the bores and a wall round itself? Asked before it is cut."""
        if len(p.under) and lost(p.under, l, h, d, f).any(): return False
        g = lost(p.dots, l, h, d, f) if len(p.dots) else np.zeros(0, bool); hard = (p.seat < 0) | (p.near < land(size)) if o.name in r.relieved else np.ones(len(g), bool)
        if (g & hard).any(): return False
        for k in set(p.seat[g]): 
            if (gone | g)[p.seat == k].mean() > .55: return False
        for i, W in enumerate(p.walls):
            w = lost(W, l, h, d, f)
            if (bored[i] | w).mean() > .4: return False
            bored[i] |= w
        t, least = tree(o.data), wall(size)*1.05; line = inset(l, .3*d); Q = [((a[0]*(1-s)+b[0]*s), (a[1]*(1-s)+b[1]*s), (b[1]-a[1], a[0]-b[0])) for a, b in zip(line, line[1:]+line[:1]) for s in (.05, .35, .65, .95)]
        for u, v, w in Q:
            m = math.hypot(*w); side = f['u']*w[0]/m+f['v']*w[1]/m; at = f['o']+u*f['u']+v*f['v']
            for e, way, need in ((d*.97, -f['n'], least), (d*.9, side, least+.3*d), (d*.3, side, least+.3*d)):
                q = Vector(at-e*f['n']); hit = t.ray_cast(q, Vector(way))[3]
                if hit is not None and hit < need and inside(t, q): return False
        gone |= g; return True
    all_.sort(key=big)
    for k in (1, .7, .4):
        room = .97*limit-plain_n; base(c); done = no = 0; gone = np.zeros(len(p.dots), bool); bored = [np.zeros(len(W), bool) for W in p.walls]
        for l, h, d, f in all_:
            d *= k; wide = min(np.ptp(np.array(l), axis=0))
            def smaller():
                yield l, d
                for by, e in ((.006+.02*wide, d), (.006+.02*wide, .6*d), (.05*wide+.01, .7*d), (.12*wide+.01, .7*d), (.2*wide+.01, .6*d)):
                    try: yield clipped(inset(l, by), .1*(wide-2*by)), e
                    except ValueError: return
            got = next(((a, e) for a, e in smaller() if room >= cost((a, h)) and e > max(.0008, .0105*min(size, .25)) and fine(a, h, e, f, gone, bored)), None)
            if not got: no += 1; continue
            l, d = got
            try: t = tool(f, l, h, d, how)
            except ValueError: t = None
            if t is None: no += 1; continue
            v = abs(volume(t)); was_v = volume(o.data); old = o.data.copy(); boolean(o.data, [t], 'DIFFERENCE')
            if not is_closed(o.data) or folded(o.data) or pieces(o.data) > pieces(old) or volume(o.data) < was_v-1.2*v: r.swap(o, old); no += 1
            else: bpy.data.meshes.remove(old); done += 1; room -= cost((l, h))
        if not done: break
        r.holes(o); says = r.tried(o.name, o.data, limit, GROW); soft = [s for s in says if 'a bare ' in s or 'still the block-out' in s]
        if best is None or (len(says)-len(soft), len(says)) < best[0]: best = ((len(says)-len(soft), len(says)), o.data.copy(), says, done)
        if len(says) == len(soft): break
        print(f'    {o.name}: with {done} fields, {k} deep: '+' | '.join(t[len(o.name)+2:170] for t in says if t not in soft))
    if best is None or best[0][0]:                                 # nothing fits, or nothing passes: edges alone
        for e in (c, c/2, c/4, 0):
            base(e); r.holes(o); says = r.tried(o.name, o.data, limit, GROW); soft = [s for s in says if 'a bare ' in s or 'still the block-out' in s]
            if best is None or (len(says)-len(soft), len(says)) < best[0]: best = ((len(says)-len(soft), len(says)), o.data.copy(), says, 0)
            if len(says) == len(soft): break
    r.swap(o, best[1])
    if how.steel and o.data.materials[0].name == 'K.Frame' and size > .3: machined(r, o, F)
    r.most = getattr(r, 'most', {}); r.most[o.name] = limit; print(f'    {o.name}: {best[3]} of {len(all_)} fields, edges {1000*c:.1f}, {triangles(o.data)} of {limit} triangles, plain {plain_n}'); return best[2]


def machined(r, o, F):
    """Whole flat faces that another part lands on, in machined steel."""
    p = r.parts[o.name]
    for f in F:
        q = f['tris'].mean(1); a = np.abs(np.cross(f['tris'][:, 1]-f['tris'][:, 0], f['tris'][:, 2]-f['tris'][:, 0])); rng = np.random.default_rng(2); k = rng.choice(len(q), 160, p=a/a.sum()); w = rng.dirichlet((1, 1, 1), 160); P = (f['tris'][k]*w[:, :, None]).sum(1)
        X = f['o']+P[:, :1]*f['u']+P[:, 1:]*f['v']; keep, seat = r.kept(p, X)
        if (seat >= 0).mean() < .6: continue
        n, d = Vector(f['n']), f['o']@f['n']
        def on(at, normal):
            v = at-o.location
            return normal.dot(n) > .9999 and abs(v.dot(n)-d) < 2e-4 and within(f['tris'], np.array([[(np.array(v)-f['o'])@f['u'], (np.array(v)-f['o'])@f['v']]]))[0]
        r.paint(o, 'K.Steel', on)
