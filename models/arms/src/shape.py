"""What the chest's check lets through on a big part, asked of every part from the design's own solid: arms.py calls more() at the end of its check.

    holes    as many ways through the part as the design has: a drilled hole more, or a pocket that breaks into a passage, changes the count
    walls    what is left between two faces: at least LEFT of the wall the design has there or SLIM of the part's length, whichever is less
    ends     from end to end the part is as long, wide and high as drawn, a small pin too (ends(), for any script that makes parts)
    size     cut across at any height, the part is as wide as drawn, each way: a face may have a pocket with metal round it, but not step back as a whole
    seats    `relieve` in a script counts only for the seats named in RELIEVED; every other face that lies on a part stays, and so do the places in KEPT
    shown    a sunk place in such a seat stays HIDDEN or more inside the flat of the part that lies on it, so nobody sees it from beside that part, but for those in OPEN: a note for whoever judges the part, not a refusal
    edges    no single outer edge stays square for long, however good the share of the whole (edges.py)

    blender --background --factory-startup --python models/arms/src/shape.py -- faults [252]    every planted fault must be refused and the finished parts must pass; writes nothing
    blender --background --factory-startup --python models/arms/src/shape.py -- measure RUN     the numbers behind it, from the saved .blend, or from the starting solids when nothing is saved
"""
import os, re, sys
sys.dont_write_bytecode = True
_HERE = os.path.dirname(os.path.abspath(__file__))
if __name__ == '__main__': sys.path.insert(0, _HERE); import arms
from chest import *
from mathutils.kdtree import KDTree
import edges

LEFT, SLIM = .25, .01       # of the drawn wall, of the part's length
STEP_BACK = .001            # m: how far the outline may stand inside the drawing
SHORT = .0015              # m: how much shorter than drawn it may be from end to end, for a rounded end
HIDDEN = .005               # m: how far inside the other part's flat a sunk place of a seat ends
FINE = .0025                # m between the places looked at for that
LONG = .10                  # of the part's length: the longest piece of one outer edge that may stay square; never asked under 40 mm
# Which seats a brief lets a part sink the middle of: number -> the parts that lie there. One line a brief, '*' for all of them; a part not named here keeps every seat.
RELIEVED = {
    'AR-159': {'AR-153', 'AR-156', 'AR-157', 'AR-158'},      # 01b: the ring of pockets under the walls' feet
    'AR-252': {'AR-254'},                                    # 02: the blade's flanks between rim and ribs, behind the gears
    'AR-723': {'AR-722'}, 'AR-724': {'AR-721-R', 'AR-721-L'},                # 12b: behind the rails and the jaw
    'AR-678': {'AR-696'},                                    # 07b: the outer face behind the nose plate
    'AR-690': {'AR-688'}, 'AR-693': {'AR-691'},              # 07a: three pockets 14 deep between the screws, each ending 5 or more inside the skirt's edge
    'AR-683': {'AR-681-R'}, 'AR-696': {'AR-678'},            # 07a: bays 12 deep behind and between the screws on the cheek; the nose's back 4 deep inside its rim
    'AR-731': {'AR-730'}, 'AR-730': set(),                   # 12a: three shallow pockets in the brow's back; the shield's own bays keep clear of every part that lies on it
    'AR-346': {'AR-333-O', 'AR-431'},                        # 05: the middles of both pads' backs
    'AR-331': {'AR-254'}, 'AR-345': set(),                   # 05b, measured: the web behind the gear's rim; the wheel of bays sinks no seat
    'AR-381': '*',                                           # brief 10 relieves it without saying where: every seat, until measured
}
# Sunk seats that may show beside the part lying on them, because their brief asks for it: number -> the parts that lie there.
OPEN = {'AR-252': {'AR-254'}}                                 # 02: the bays run on past the gears, deep between them and the ribs
# Where the workshop bears on a part: the design says so in words only, so no neighbour shows it. Boxes (lo, hi) in the run's axes.
KEPT = {'AR-159': [((-.0605, -.2506, -9), (.0605, -.2494, 9))],      # its solid rear edge rolls on the cart
        # The hand bench's shoes and clamps, from holds() in design/game/rig-redesign/hand_cart.py
        'AR-638': [((.569, -.621, -6.085), (.591, -.590, -6.035)), ((.569, -.621, -6.405), (.591, -.590, -6.355)), ((.569, .590, -6.260), (.591, .621, -6.200))],
        'AR-639': [((.569, y-.025, -6.621), (.601, y+.025, -6.439)) for y in (-.25, .25)],
        'AR-621': [((-.145, -.551, -5.825), (-.095, -.520, -5.799)), ((.215, -.551, -5.825), (.265, -.520, -5.799)), ((.410, .070, -5.825), (.441, .130, -5.799))],
        'AR-624': [((-.391, -.145, z), (-.364, -.095, z+.031)) for z in (-5.911, -6.181)],
        'AR-626': [((-.081, -.031, -6.411), (.041, .031, -6.374)), ((-.071, -.561, -6.411), (.031, -.534, -6.349))],
        'AR-627': [((.289, -.031, -6.411), (.441, .031, -6.374)), ((.315, -.561, -6.411), (.415, -.534, -6.349))],
        'AR-629': [((.244, -.211, -5.917), (.297, -.109, -5.849))]}
# Where a brief's own shape ends short of the drawing: number -> {the end: metres at most}. Every other end, and every part not named, keeps SHORT.
ENDED = {'AR-433': {'-X': .0028, '+X': .0028},      # 11a: a hexagon on radius 20 with two corners along Y is 17.3 to its flats
         'AR-455': {'-X': .0068, '+X': .0046}}      # 11b: a wing section cut from a slab that stands at 21 degrees: its square trailing edge, 3 thick, ends 6.5 short, its nose, 10 thick at 3 behind the edge, 4.4
# Where a brief lets the outline step in all round or a whole face go back: boxes (lo, hi[, metres at most]) in the run's axes. design.GROOVED counts too.
STEPPED = {'AR-255': [((-9, .3, -3.31), (9, .39, -2.69))],      # 02: a waist between the two eyes
           'AR-454': [((-9, -9, z-.002), (9, 9, z+.002), .0071) for z in (-4.491, -4.389)],      # 11b: the two scallops at its lowest and highest point
           'AR-447': [((-9, -9, a), (9, 9, b), .0036) for a, b in ((-4.590, -4.471), (-4.449, -4.311), (-4.289, -4.168), (-4.120, -4.031), (-3.983, -3.859), (-3.811, -3.790))],      # 11b: the barrel turned down 3.5 between its hoops
           'AR-723': [((-9, .478, z), (9, .502, z+.022)) for z in (-2.411, -1.801)],      # 12b: 20 broken off the lips' outer edges
           'AR-724': [((.614, .403, -9), (.637, .447, 9)), ((.614, -.091, -9), (.637, -.068, 9)), *[((-9, -9, z), (9, 9, z+.022)) for z in (-2.431, -1.801)]]}      # 12b: 25 on the upright fold, 20 on the rear edge and the lips' outer edges


def ways(m):
    """Ways through a closed mesh: 0 a ball, 1 a ring, 2 a plate with two holes. Counted on triangles, and a corner where two sheets only touch counts once for each sheet."""
    m.calc_loop_triangles(); T = np.array([t.vertices[:] for t in m.loop_triangles]); n = len(T); half = {}; corner, face = np.arange(3*n), np.arange(n)
    def head(up, i):
        while i != up[i]: up[i] = up[up[i]]; i = up[i]
        return i
    for f, t in enumerate(T.tolist()):
        for i in range(3):
            a, b = t[i], t[(i+1) % 3]; g = half.pop((b, a), None)
            if g is None: half[a, b] = (f, i); continue
            g, j = g; face[head(face, f)] = head(face, g); corner[head(corner, 3*f+i)] = head(corner, 3*g+(j+1) % 3); corner[head(corner, 3*f+(i+1) % 3)] = head(corner, 3*g+j)
    v = len({head(corner, i) for i in range(3*n)}); return len({head(face, i) for i in range(n)})-(v-n//2)//2


def through(p, m):
    """Where the finished part is open straight through metal the design has."""
    t, d = tree(m), tree(p.solid); size = max(p.piece.size); P, N, near = dots(p.solid, min(.006, size/150))
    for q, n, e in zip(P, N, near):
        if e < edge(size) or any(all(l < v < h for l, v, h in zip(lo, q+p.at, hi)) for lo, hi, *_ in STEPPED.get(p.pn, ())): continue
        q, n = Vector(q), Vector(n); far = d.ray_cast(q-n*2e-5, -n)[3]
        if far is None or inside(t, q-n*min(.001, far/2)): continue
        hit = t.ray_cast(q+n*1e-4, -n, far+2e-4)[0]
        if hit is None: return [round(float(v), 3) for v in q+Vector(p.at)]


def walls(p, m):
    """(area in m2 under what is asked, the thinnest: metres left, metres drawn, where)."""
    t, d = tree(m), tree(p.solid); size = max(p.piece.size); most = SLIM*size; P, N, near = dots(m, min(.009, max(.002, size/130))); step = min(.009, max(.002, size/130)); out = []
    for q, n, e in zip(P, N, near):
        if e < .3*most: continue                                                # beside an edge everything is thin
        q, n = Vector(q), Vector(n); hit, back, _, far = t.ray_cast(q-n*2e-5, -n, most)
        if hit is None or back.dot(n) > -.85: continue
        mid = q-n*far/2; a, b = d.ray_cast(mid, n), d.ray_cast(mid, -n)
        if not (a[0] and b[0] and a[1].dot(n) > 0): continue                    # it stands out of the drawing: the chest's own check has that
        was = a[3]+b[3]
        if far < min(most, LEFT*was)-1e-4: out.append((far, was, [round(float(v), 3) for v in mid+Vector(p.at)]))
    return len(out)*step*step/2, min(out, default=None)


def slices(m, k, S):
    """The part cut across axis k at the places S: for each, how far it reaches (-, + along the two other axes) and whether a face lies there square to that way, not just an edge."""
    m.calc_loop_triangles(); v = points(m); T = np.array([t.vertices[:] for t in m.loop_triangles]); N = np.array([t.normal[:] for t in m.loop_triangles]); others = [i for i in range(3) if i != k]
    reach, flat = np.full((len(S), 4), -9.), np.zeros((len(S), 4), bool); lo, hi = v[T][:, :, k].min(1), v[T][:, :, k].max(1)
    for i, s in enumerate(S):
        w = np.nonzero((lo < s) & (hi > s))[0]
        if not len(w): continue
        c = v[T[w]]; X = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            u, x = c[:, a, k]-s, c[:, b, k]-s; on = u*x <= 0; h = np.where(on, u/np.where(u == x, 1, u-x), 0); q = c[:, a]+(c[:, b]-c[:, a])*h[:, None]; X.append(np.where((on & (u != x))[:, None], q, np.nan))
        X = np.array(X)
        for j, (o, sign) in enumerate((o, sign) for o in others for sign in (-1, 1)):
            far = np.nanmax(sign*X[:, :, o], axis=0); reach[i, j] = np.nanmax(far); flat[i, j] = (far[(sign*N[w][:, o] > .97)] > reach[i, j]-1e-4).any()
    return reach, flat


def ends(drawn, m, most={}):
    """Which of its six sides stand back by more than SHORT from those of the drawn mesh: (metres, which way). Where the drawing ends in an edge or a point and not in a face, breaking that edge may take more; most: a part's line in ENDED."""
    v, w, out = points(drawn), points(m), []; room = .017*np.ptp(v, axis=0).max()
    for k in range(3):
        for sign in (-1, 1):
            end = (sign*v[:, k]).max(); face = any(sign*f.normal[k] > .97 and max(sign*v[i, k] for i in f.vertices) > end-1e-4 for f in drawn.polygons); short = end-(sign*w[:, k]).max()
            way = '-+'[sign > 0]+'XYZ'[k]
            if short > most.get(way, SHORT if face else SHORT+room): out.append((float(short), way))
    return out


def outline(p, m):
    """Where the part, cut across, is not as wide as drawn: (metres short, metres long, which way, where)."""
    size = max(p.piece.size); room = max(2.2*edge(size), .017*size); v = points(p.solid); out = []
    if not hasattr(p, 'cuts'):
        p.cuts = []
        for k in range(3):
            lo, hi = v[:, k].min(), v[:, k].max(); n = max(8, min(260, int((hi-lo)/.0025))); S = lo+(np.arange(n)+.4871)*(hi-lo)/n; reach, flat = slices(p.solid, k, S); r = math.ceil(room/((hi-lo)/n)); low = np.full((n+2*r, 4), -9.); low[r:n+r] = reach
            p.cuts.append((S, (hi-lo)/n, np.min([low[i:n+i] for i in range(2*r+1)], axis=0), flat))      # as narrow as it gets within a broken edge's reach
    for k, (S, step, low, flat) in enumerate(p.cuts):
        got = slices(m, k, S)[0]; short = np.where(flat & (low > -8), low-got, 0); others = [(o, s) for o in range(3) if o != k for s in (-1, 1)]
        for j, (o, sign) in enumerate(others):
            for lo, hi, *deep in (*getattr(D, 'GROOVED', {}).get(p.pn, ()), *STEPPED.get(p.pn, ())): at, end = S+p.at[k], sign*low[:, j]+p.at[o]; short[(at > lo[k]) & (at < hi[k]) & (end > lo[o]) & (end < hi[o]) & (short[:, j] <= (deep or [9])[0]), j] = 0
            i = 0
            while i < len(S):
                a = i
                while i < len(S) and short[i, j] > STEP_BACK: i += 1
                if i-a > 1: q = short[a:i, j].argmax()+a; at = [None]*3; at[k] = round(float(S[q]+p.at[k]), 3); at[o] = round(float(sign*low[q, j]+p.at[o]), 3); out.append((float(short[q, j]), (i-a)*step, '-+'[sign > 0]+'XYZ'[o], ' '.join(f'{"XYZ"[c]} {1000*x:.0f}' for c, x in enumerate(at) if x is not None)))
                i += 1
    return sorted(out, key=lambda o: -o[0]*o[1])


def grooved(p, W):
    """Which of the places W, in the run's axes, lie in a box of design.GROOVED and not in the bore that stays inside it."""
    w = np.zeros(len(W), bool)
    for lo, hi, *more in D.GROOVED.get(p.pn, ()):
        i = ((W > lo) & (W < hi)).all(1)
        for axis, u, v, b in more[1:]: j, k = [n for n in range(3) if 'xyz'[n] != axis]; i &= np.hypot(W[:, j]-u, W[:, k]-v) > b
        w |= i
    return w


def too_deep(p, m):
    """Where a groove that design.GROOVED allows goes deeper than it may: (metres allowed, how many places, one of them)."""
    if not hasattr(p, 'cutting'):
        p.cutting = []
        for box in D.GROOVED.get(p.pn, ()):
            if len(box) > 2: P, N, near = dots(p.solid, .0006); w = ((P+p.at > box[0]) & (P+p.at < box[1])).all(1) & grooved(p, P+p.at) & (near > .0016); p.cutting.append((box[2], P[w], N[w]))      # a lead-in of 1.5 at the end is no groove
    t = tree(m); out = []
    for most, P, N in p.cutting:
        gone = [q for q, n in zip(P, N) if not inside(t, Vector(q-n*most))]
        if gone: out.append((most, len(gone), [round(float(v), 3) for v in gone[len(gone)//2]+p.at]))
    return out


def seats(r, p, m):
    """For each part that lies on this one: (its number, points of the seat, how many moved, by how much, where); and the same for the places in KEPT."""
    t = tree(m); slack = KEEP if max(p.piece.size) > .06 else .0004; out = []; off = np.array([t.find_nearest(Vector(q))[3] for q in p.dots])
    for k in sorted(set(p.seat)-{-1}): w = p.seat == k; i = (off*w).argmax(); out.append((r.seats[k], int(w.sum()), int((off[w] > slack).sum()), float(off[i]), [round(float(v), 3) for v in p.dots[i]+p.at]))
    if not hasattr(p, 'still'):
        P, _, near = dots(p.solid, min(.008, max(.0015, max(p.piece.size)/150))); W = P+p.at; w = np.zeros(len(P), bool)
        for lo, hi in KEPT.get(p.pn, ()): w |= ((W >= lo) & (W <= hi)).all(1)
        p.still = P[w & (near > 1.6*edge(max(p.piece.size)))]
    if len(p.still): off = np.array([t.find_nearest(Vector(q))[3] for q in p.still]); i = off.argmax(); out.append(('', len(off), int((off > slack).sum()), float(off[i]), [round(float(v), 3) for v in p.still[i]+p.at]))
    return out


def spread(m, step, lo, hi):
    """Points of m between lo and hi and the way out at each, evenly spread however large a triangle is."""
    m.calc_loop_triangles(); v = points(m); P, N = [], []
    for f in m.loop_triangles:
        a, b, c = v[list(f.vertices)]
        if (np.max((a, b, c), axis=0) < lo).any() or (np.min((a, b, c), axis=0) > hi).any(): continue
        k = np.arange(1, 2+int(f.area/step**2)); u, w = k*.7548776662 % 1, k*.5698402910 % 1; over = u+w > 1; u[over], w[over] = 1-u[over], 1-w[over]
        q = a+u[:, None]*(b-a)+w[:, None]*(c-a); q = q[((q > lo) & (q < hi)).all(1)]; P.append(q); N.append(np.tile(f.normal[:], (len(q), 1)))
    return (np.concatenate(P), np.concatenate(N)) if P else (np.zeros((0, 3)), np.zeros((0, 3)))


def rims(r, p):
    """For each part named in RELIEVED for this one: its number and the points of the seat less than HIDDEN from a place beside it that one can see, on any copy. Everything that lies on this part hides together: where two walls meet, a pocket may run on from one to the next.
    A flat is the finished part's where this run makes it (r.made) or has read it (r.read), else the drawn one, and then HIDDEN counts from the edge it will have broken. A part that is sunk there itself counts as drawn: its own pocket hides nothing less."""
    names, out = RELIEVED.get(p.pn, ()), {}; ways_out = [Vector((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e))) for e in (.4, .8, 1.3) for a in np.arange(12)*math.pi/6]
    for _, q, R, t, mirror in p.where if names else ():
        if R is None: continue
        flip = np.array((-1., 1, 1) if mirror else (1., 1, 1)); near = [(b, b.key.split('__')[0].split('@')[0]) for _, b in around(q) if b.key.startswith(D.PREFIX) and D.kit.short(b.key) not in getattr(p, 'teeth', ())]
        asked = [b for b, name in near if (names == '*' or name in names) and name not in OPEN.get(p.pn, ())]
        if not asked: continue
        c = np.array([[(b.lo, b.hi)[i][0], (b.lo, b.hi)[j][1], (b.lo, b.hi)[k][2]] for b in asked for i in (0, 1) for j in (0, 1) for k in (0, 1)]); c = ((c-t)@R)*flip; P, N = spread(p.solid, FINE, c.min(0)-.02, c.max(0)+.02)
        W, way = (P*flip)@R.T+t, (N*flip)@R.T; hid, whose, drawn, over = np.zeros(len(P), bool), np.full(len(P), -1), np.zeros(len(P), bool), []
        for k, (b, name) in enumerate(near):
            on = ((W > np.array(b.lo)-.0016) & (W < np.array(b.hi)+.0016)).all(1); gap = np.full(len(P), 9.)
            for i in np.nonzero(on)[0]: gap[i] = -b.depth(tuple(W[i]))
            on = gap < .0015; pk = r.parts.get(D.both(D.kit.short(b.key))); s = None
            mesh = on.any() and pk and pk is not p and not RELIEVED.get(pk.pn) and (getattr(r, 'read', {}).get(pk.pn) or pk.pn in r.made and r[pk.pn].data)
            if mesh:
                if not hasattr(pk, 'where'): pk.where = pk.places()
                s = next((h for h in pk.where if h[1] is b and h[2] is not None), None)
            if s:
                into = lambda X: ((X-s[3])@s[2])*((-1, 1, 1) if s[4] else (1, 1, 1)); f = tree(mesh); L = into(W); over.append((f, s))
                for i in np.nonzero(on)[0]: on[i] = f.find_nearest(Vector(L[i]), max(gap[i], 0)+KEEP)[0] is not None
            else: drawn |= on
            hid |= on
            if b in asked: whose[on] = k
        seat = np.nonzero(whose >= 0)[0]; room = np.where(drawn, HIDDEN+.006, HIDDEN); kd = KDTree(len(P)); bare = {}
        for i in np.nonzero(~hid)[0]: kd.insert(P[i], int(i))
        kd.balance()
        def seen(i):
            """Whether light falls on the bare place i past the finished parts that stand over it: a groove between two broken edges is dark."""
            if i not in bare:
                z = Vector(way[i]); turn = z.to_track_quat('Z', 'Y'); at = Vector(W[i])+z*1e-4; bare[i] = True
                if over:
                    def free(d, f, s):
                        a, b = (((np.array(v)-o)@s[2])*((-1, 1, 1) if s[4] else (1, 1, 1)) for v, o in ((at, s[3]), (d, 0))); return f.ray_cast(Vector(a), Vector(b), .06)[0] is None
                    bare[i] = any(all(free(turn@d, f, s) for f, s in over) for d in ways_out)
            return bare[i]
        for i in seat:
            if any(N[j]@N[i] > .9 and seen(j) for _, j, _ in kd.find_range(P[i], room[i])): out.setdefault(near[whose[i]][1], []).append(P[i])
    for name, P in out.items():
        P = np.array(P); w = from_edge(p.solid, P) > max(edge(max(p.piece.size)), .0025)
        for lo, hi, *_ in getattr(D, 'GROOVED', {}).get(p.pn, ()): w &= ~((P+p.at > lo) & (P+p.at < hi)).all(1)
        out[name] = P[w]
    return out


def shown(r, p, m):
    """Sunk places of its seats that show beside the part lying there: (its number, how many of how many looked at, the deepest, where)."""
    if not hasattr(p, 'open'): p.open = rims(r, p)
    t = tree(m); slack = KEEP if max(p.piece.size) > .06 else .0004; out = []
    for name, P in p.open.items():
        off = np.array([t.find_nearest(Vector(q))[3] for q in P]); n = int((off > slack).sum())
        if n > 2: i = off.argmax(); out.append((name, n, len(P), float(off[i]), [round(float(v), 3) for v in P[i]+p.at]))
    return out


def long_square(p, m):
    """Outer edges left square for more than LONG in one piece, longest first: (metres, one end, the other, its number). What a neighbour covers counts too when at least 40 mm of the same edge shows: a saddle hides most of a corner that starts in plain sight."""
    boxes = D.SQUARE.get(p.pn, ()); least = max(.04, LONG*max(p.piece.size)); edges.square(p, m, boxes, p.pn not in D.LOOSE)
    if not hasattr(p, 'rims'): p.rims = edges.drawn(p, boxes, False)
    (P, L, G), (Q, K, H) = p.rims, p.rim; on, seen = edges.left_square(m, P), edges.left_square(m, Q); out = []
    for g in set(G[on]):
        w = on & (G == g)
        if L[w].sum() > least and K[seen & (H == g)].sum() >= .04: at = P[w]+p.at; out.append((float(L[w].sum()), *([round(float(v), 3) for v in f(0)] for f in (at.min, at.max)), g))
    return sorted(out, key=lambda o: -o[0])


def square_line(pn, a, b, c, *_): return f'{pn}: one outer edge is square for {1000*a:.0f} mm, between {b} and {c}: break it like the others'


def more(r, pn, m):
    """What is wrong with mesh m as part pn beyond the chest's check, as a list of lines."""
    p, bad = r.parts[pn], []; size = max(p.piece.size)
    if pn in r.coils or not is_closed(m) or volume(m) <= 0: return bad
    n, was = ways(m), ways(p.solid); torn = was > len(p.piece.add)+len(p.piece.cut)+1; at = through(p, m) if n > was or torn else None      # torn: the starting solid has slits where turned lengths meet, AR-259's 108, so its count says nothing and the rays decide
    if at or n > was: bad.append(f'{pn}: a hole too many{f" at {at}" if at else ", or a pocket that breaks into a passage"}: {n} ways through it, the design has {"none there" if torn else was}')
    elif n < was and not torn: bad.append(f'{pn}: {n} ways through it, the design has {was}: one is closed')
    bad += [f'{pn}: {1000*d:.1f} mm short of its drawn size facing {way}' for d, way in ends(p.solid, m, ENDED.get(pn, {}))]
    bad += [f'{pn}: a groove deeper than the {1000*most:.1f} mm its brief allows, {n} places, one at {at}' for most, n, at in too_deep(p, m)]
    if not getattr(p, 'teeth', None):
        area, worst = walls(p, m)
        if worst and area > max(1.2e-4, 2*(SLIM*size)**2): bad.append(f'{pn}: only {1000*worst[0]:.1f} mm left at {worst[2]} of a wall drawn {1000*worst[1]:.0f}, {1e6*area:.0f} mm2 of it: leave at least {1000*min(SLIM*size, LEFT*worst[1]):.0f}')
        bad += [f'{pn}: stands {1000*d:.1f} mm back from its drawn size facing {way}, for {1000*long:.0f} mm, at {at}' for d, long, way, at in outline(p, m)]
    for k, n, gone, far, at in seats(r, p, m):
        if k and (pn not in r.relieved or RELIEVED.get(pn) == '*' or k.split('@')[0] in RELIEVED.get(pn, ())): continue      # the chest's check asks for an unrelieved part's seats already
        if gone > .002*n or far > .001: bad.append(f'{pn}: its seat {f"on {k}" if k else "that the workshop bears on"} is cut, {gone} of {n} points, worst {1000*far:.1f} mm at {at}')
    p.notes = []                                                               # a note, no refusal: what a player sees of such a place depends on more than this rule knows, and it refused two accepted parts
    if pn in r.relieved: p.notes = [f'{pn}: a sunk place of its seat on {k} shows beside that part, {n} of {of} places looked at, {1000*far:.1f} mm deep at {at}: end it {1000*HIDDEN:.0f} or more inside the flat of {k}' for k, n, of, far, at in shown(r, p, m)]; print(*(f'note  {q}' for q in p.notes), sep='\n', end='\n' if p.notes else '', flush=True)
    if r.bare and pn not in r.drawn and D.SQUARE_LEFT.get(pn, 0) < 1:
        bad += [square_line(pn, *q) for q in long_square(p, m)]
    return bad


# --- proof -------------------------------------------------------------------------------------------------------------
def finished(run):
    path = os.path.join(ROOT, D.FOLDER, run+'.blend')
    if not os.path.exists(path): return {}
    with bpy.data.libraries.load(path) as (src, dst): names = list(src.meshes); dst.meshes = list(names)
    return dict(zip(names, dst.meshes))


def as_script(r):
    """What a run's script asks for: its `relieve`, `plain` and `as_drawn` lines are applied to r, its `grow` is given back."""
    s = open(os.path.join(_HERE, r.name+'.py'), encoding='utf-8').read(); g = re.search(r'grow=(\{.*?\})', s)
    for what, a in re.findall(r'^r\.(relieve|plain|as_drawn)\((.*)\)\s*(?:#.*)?$', s, re.M):
        a = eval(f'({a},)')
        if what == 'relieve' or full(a[0]) in r.parts: getattr(r, what)(*a)
    return eval(g[1]) if g else {}


def meshes(r):
    kept = finished(r.name); r.read = {pn: m for pn, m in kept.items() if pn in r.parts}
    for pn, p in r.parts.items():
        m = kept.get(pn) or next((m for k, m in kept.items() if k.startswith(pn) and '-L' not in k), None); yield pn, p, m or p.solid, not m


def beside(run, pns):
    """These numbers, and the ones of the same run whose finished flats have to hide what is sunk in them."""
    return pns and [k for k in D.RUN[run] if k in pns or any(RELIEVED.get(pn) == '*' or k in map(D.both, RELIEVED.get(pn, ())) for pn in pns)]


def measure(run, *pns):
    pns = ['AR-'+k for k in pns]; r = arms.Run(run, beside(run, pns) or None); r.bare = False
    for pn, p, m, plain in meshes(r):
        if pns and pn not in pns: continue
        r.check(pn, m); area, worst = walls(p, m); left = long_square(p, m); size = max(p.piece.size)
        print(f'SHAPE {pn}{" as drawn" if plain else ""}: ways {ways(m)} of {ways(p.solid)} | walls {1e6*area:.0f} mm2 under, worst {worst} | outline {[(round(1000*a, 1), round(1000*b), c, d) for a, b, c, d in outline(p, m)[:3]]} | seats moved {[(k or "kept", n, g, round(1000*f, 1)) for k, n, g, f, _ in seats(r, p, m) if g]} | sunk places that show {shown(r, p, m)} of {[(k, len(P)) for k, P in p.open.items()]} | square {[(round(1000*a), b, c) for a, b, c, _ in left[:3]]}, {1000*max(.04, LONG*size):.0f} allowed', flush=True)


# (part, what is done to the finished one, its tool in mm: box x0 x1 y0 y1 z0 z1, or turned at, axis, long, radius, inner radius, a bar from, to, wide, high along Y or the way given, or a pocket: outline X Z, y0 y1; cut or added, the word the refusal must have)
_pilot, _socket = (-202, -3916), (-138.6, -3965)
def _ring(at, y, long, r, bottom): return ('rod', (at[0], y, at[1]), 'y', long, r, bottom)
PLANTED = {'arms_frame': [
    ('AR-338', 'one turn 2.2 deep', _ring(_pilot, 190, 2, 11, 7.8), 'DIFFERENCE', 'a groove deeper'), ('AR-340', 'one turn 2 deep', _ring(_socket, 198, 2, 22, 19), 'DIFFERENCE', 'a groove deeper'),
    ('AR-338', 'the hexagon turned down 2.5 beside the thread', _ring(_pilot, 213, 8, 27, 19.5), 'DIFFERENCE', 'back from its drawn size'), ('AR-340', "a groove 1 deep in the packing's seat", _ring(_socket, 205.4, 2.4, 22, 20), 'DIFFERENCE', 'kept points moved'),
    ('AR-338', 'its free end cut back 2', ('box', -215, -189, 178, 181, -3930, -3902), 'DIFFERENCE', 'short of its drawn size'), ('AR-340', 'its bore opened 1.2 behind the thread', _ring(_socket, 203, 5, 12.4, 0), 'DIFFERENCE', 'kept points moved')],
    'arms_bone_box': [
    ('AR-159', 'rear bar cut back 5', ('box', -50, 50, -251, -245, -1581, -1549), 'DIFFERENCE', 'back from its drawn size'), ('AR-159', 'groove along the rear bar', ('box', -50, 50, -251, -244, -1570, -1560), 'DIFFERENCE', 'the workshop bears on'),
    ('AR-152', 'groove round the jaw land', ('rod', (0, 0, -380), 'z', 20, 112, 107), 'DIFFERENCE', 'back from its drawn size')], 'arms_elbow_forged': [
    ('AR-255', 'eye plate cut to 6 thick', ('box', 186, 231, -20, 120, -3090, -2910), 'DIFFERENCE', 'mm left'), ('AR-255', 'a hole too many by the eye', ('rod', (170, 20, -3000), 'x', 70, 9, 0), 'DIFFERENCE', 'a hole too many at'),
    ('AR-252', 'roll plate seat pocketed 8', ('box', 170, 220, 60, 140, -1768, -1750), 'DIFFERENCE', 'its seat on'), ('AR-252', 'saddle seat X 360 pocketed 8', ('box', 352, 365, 60, 200, -2020, -1900), 'DIFFERENCE', 'its seat on'),
    ('AR-252', 'passage broken into from the flank', ('box', 40, 112, -100, -60, -2230, -2190), 'DIFFERENCE', 'a hole too many'), ('AR-252', 'one upright edge square again', ('box', 330, 360, 260, 300, -2059.5, -1760.5), 'UNION', 'outer edge is square for'),
    ('AR-259', 'a hole too many through the flank', ('rod', (480, 200, -2540), 'x', 140, 9, 0), 'DIFFERENCE', 'a hole too many at'), ('AR-261', 'lip shortened 4', ('rod', (584, 200, -2750), 'x', 5, 130, 0), 'DIFFERENCE', 'back from its drawn size')], 'arms_pauldron_skins': [
    ('AR-681', 'the fold along its lower edge square again', ('bar', (330.2, 762, 319.8), (831.5, 762, -167.5), 40, 40), 'UNION', 'outer edge is square for'),
    ('AR-688', "the leg's outer fold square again", ('bar', (1289.6, 825, -1380.5), (1520.6, 825, -690.2), 30, 30), 'UNION', 'outer edge is square for'),
    # known.csv lists lines of these two parts: 7.1 at X 1520 on 688; 3.9 at Z -1169 on 690
    ('AR-688', 'a listed facet cut 1.5 deeper', ('bar', (1382.2, 832.4, -1126.8), (1546.6, 832.4, -635.6), 60, 30, (0.6706, 0.7071, -0.2244)), 'DIFFERENCE', 'back from its drawn size facing +Y'),
    ('AR-690', 'another listed facet cut 1.5 deeper', ('bar', (1342.1, 879.9, -1503.6), (1469.0, 879.9, -1124.2), 60, 30, (0.6706, 0.7071, -0.2244)), 'DIFFERENCE', 'back from its drawn size facing +Y'),
    ('AR-690', 'a listed fault again, 50 lower', ('box', 600, 1700, 876.1, 900, -1222, -1216), 'DIFFERENCE', 'at Y 880 Z -12'),
    ('AR-690', 'old pocket 3 back', ('pocket', [(1283.0, -1365.7), (1329.7, -1427.7), (1402.0, -1211.5), (1326.1, -1236.7)], 837, 854), 'DIFFERENCE', 'of its seat on AR-688 shows'),
    ('AR-690', 'old pocket 1 back', ('pocket', [(902.7, -1499.9), (1019.0, -1593.7), (1042.8, -1490.9), (941.7, -1383.3)], 837, 854), 'DIFFERENCE', 'of its seat on AR-688 shows'),
    ('AR-688', 'a pocket in a seat nobody named', ('box', 1080, 1110, 832, 845, -1400, -1370), 'DIFFERENCE', 'kept')]}

# The threads of brief 13. Run, part, a place on the axis at the free end and the way into the part, radius, how far behind that end a turn is cut: one .7 deeper than its box allows is refused, and so is a free end cut back 2. That a thread as briefed passes shows on the finished parts, 338 and 340 first.
for _run, _pn, _at, _ax, _in, _r, _y in (
        ('arms_bone_box', 'AR-152', (0, 0, 284), 'z', -1, 60, 10), ('arms_elbow_forged', 'AR-261', (585, 200, -2750), 'x', 1, 125, 6),
        ('arms_tray', 'AR-382', (-138.6, 267, -3965), 'y', -1, 12, 3), ('arms_tray', 'AR-390', (82, 480, -3870), 'x', 1, 18, 3), ('arms_tray', 'AR-390', (161, 480, -3870), 'x', -1, 18, 3), ('arms_tray', 'AR-395', (-169, 330, -3814), 'y', 1, 8, 6),
        ('arms_cooler_pump', 'AR-433', (660, -100, -3910), 'z', 1, 16, 5), ('arms_cooler_core', 'AR-449', (822, -310, -3770), 'z', 1, 97, 2.5), ('arms_cooler_core', 'AR-453', (868, 25, -4440), 'x', -1, 6, 4)):
    def _cut(a, long, bottom): a, b = sorted((_in*a, _in*(a+long))); return ('rod', tuple(v+a*(k == _ax) for k, v in zip('xyz', _at)), _ax, b-a, _r+2, bottom)
    _most = max(q[2] for q in D.GROOVED[_pn])*1000
    PLANTED.setdefault(_run, []).extend([
        (_pn, 'one turn .7 too deep', _cut(_y, 2, _r-_most-.7), 'DIFFERENCE', 'a groove deeper'), (_pn, 'its free end cut back 2', _cut(-1, 3, 0), 'DIFFERENCE', 'its drawn size')])


def planted(r, pn, kind, *a):
    if kind == 'box': return r.solid('box', *(v/1000 for v in a), on=r[pn])
    if kind == 'bar': return r.solid('bar', *(tuple(v/1000 for v in q) for q in a[:2]), a[2]/1000, a[3]/1000, up=(a[4:] or [(0, 1, 0)])[0], on=r[pn])
    if kind == 'rod': return r.solid('rod', tuple(v/1000 for v in a[0]), {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[a[1]], a[2]/1000, a[3]/1000, r0=a[4]/1000, on=r[pn])
    line, lo, hi = a; n = len(line); m = bpy.data.meshes.new('pocket')                    # 'pocket': its outline (X, Z), from Y lo to Y hi
    m.from_pydata([tuple(np.array((x, y, z))/1000-r.parts[pn].at) for y in (lo, hi) for x, z in line], [], [tuple(range(n)), tuple(range(2*n-1, n-1, -1)), *((i, i+n, (i+1) % n+n, (i+1) % n) for i in range(n))])
    if volume(m) < 0: m.flip_normals()
    return m


def faults(*pick):
    """Every planted fault refused for its own reason, by the whole check; every finished part let through."""
    missed = 0
    for run in PLANTED:
        pns = [f'AR-{k}' for k in pick if f'AR-{k}' in D.RUN[run]]
        if pick and not pns: continue
        r = arms.Run(run, beside(run, pns) or None); grow = as_script(r)
        for pn, p, m, plain in list(meshes(r)):
            if pns and pn not in pns: continue
            for _, what, tool, how, want in [(pn, 'as finished', None, '', '')]+[f for f in PLANTED[run] if f[0] == pn]:
                k = m.copy()
                for one in [tool] if type(tool) is tuple else tool or (): boolean(k, [planted(r, pn, *one)], how)
                got = r.check(pn, k, None, grow.get(pn, GROW)); got += p.notes if 'shows' in want else []
                ok = not plain and (any(want in g for g in got) if want else not got); missed += not ok
                for g in got if not want and got else [next((g for g in got if want in g), (got or ['no fault'])[0])]: print('ok  ' if ok else 'NO  ', pn, what, '->', g[:230], flush=True)
    if not pick:                                                                 # a plain pin: too small for the cuts across to say much
        r = arms.Run('arms_elbow_forged', ['AR-262']); r.bare = False; p = r.parts['AR-262']; k = int(np.argmax(p.piece.size)); hi = points(p.solid)[:, k].max()
        for what, d, want in (('as drawn', 0, ''), ('3 mm short', .003, 'short of its drawn size')):
            m = p.solid.copy(); v = points(m); v[v[:, k] > hi-1e-5, k] -= d; m.vertices.foreach_set('co', v.astype(np.float32).ravel()); m.update(); got = r.check('AR-262', m); ok = any(want in g for g in got) if want else not got; missed += not ok
            print('ok  ' if ok else 'NO  ', 'AR-262 a plain pin', what, '->', next((g for g in got if want in g), (got or ['no fault'])[0])[:200], flush=True)
    print('PASS planted faults' if not missed else f'FAIL {missed}')


if __name__ == '__main__':
    what, *rest = sys.argv[sys.argv.index('--')+1:]
    {'measure': measure, 'faults': faults}[what](*rest)
