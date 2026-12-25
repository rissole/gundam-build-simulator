"""What an Astra run starts from: the sheet of its block-outs, and as FACT lines what only Blender can measure, for facts.txt. Called by run.py RUN start.

    limits   triangles, the widest bare flat the check lets through, the least depth that counts as form
    touch    what lies against a face on ANY copy, in the place of the one that is modelled
    room     the largest rectangles of a flat face that nothing touches, 8 mm or more clear of its edges, holes and seats; behind it the metal's thickness
    under    the same in the middle of a seat, free only for a part named in r.relieve
"""
import sys
sys.dont_write_bytecode = True; sys.path.insert(0, 'models/chest/src')
from chest import *
MOST = 4            # rooms named a face


def largest(free):
    """The largest rectangle of free cells: rows from, to, columns from, to."""
    best = (0, None); high = np.zeros(free.shape[1], int)
    for i, row in enumerate(free):
        high = np.where(row, high+1, 0); stack = []
        for j, h in enumerate([*high, 0]):
            k = j
            while stack and stack[-1][1] >= h:
                k, g = stack.pop()
                if g*(j-k) > best[0]: best = (g*(j-k), (i-g+1, i+1, k, j))
            stack.append((k, h))
    return best[1]


def measure(r, pn, p):
    size = sorted(p.piece.size); at = np.array(p.at); say = lambda t: print('FACT', pn, t); mm = lambda v: '%.0f' % (1000*v); bare_ = max(.070, .45*size[1])
    n = triangles(p.solid); say(f'limits {r.limit(pn)} triangles (block-out {n}); bare flat {mm(bare_)} wide, on a pocket floor {mm(1.7*bare_)}; form counts from {1000*scratch(size[2]):.1f} deep; wall {1000*wall(size[2]):.1f}; land {mm(land(size[2]))}')
    p.where = p.places(); t = tree(p.solid); pts = points(p.solid); lo, hi = pts.min(0), pts.max(0); m = p.solid; m.calc_loop_triangles(); planes = {}
    for f in m.polygons:
        i = max(range(3), key=lambda k: abs(f.normal[k]))
        if abs(f.normal[i]) > .9995: planes[i, f.normal[i] > 0, round(float(f.center[i]), 4)] = planes.get((i, f.normal[i] > 0, round(float(f.center[i]), 4)), 0)+f.area
    whole = sum(f.area for f in m.polygons); touch = {}
    for (i, up, c), area in sorted(planes.items(), key=lambda k: -k[1]):
        if area < .01*whole: continue
        u, v = [k for k in range(3) if k != i]; step = max(.0008, (hi[u]-lo[u])/150, (hi[v]-lo[v])/150, min(hi[u]-lo[u], hi[v]-lo[v])/40); nu, nv = max(3, math.ceil((hi[u]-lo[u])/step)), max(3, math.ceil((hi[v]-lo[v])/step)); du, dv = (hi[u]-lo[u])/nu, (hi[v]-lo[v])/nv
        P = np.zeros((nu*nv, 3)); P[:, i] = c; P[:, u] = np.repeat(lo[u]+(np.arange(nu)+.5)*du, nv); P[:, v] = np.tile(lo[v]+(np.arange(nv)+.5)*dv, nu); out = Vector([(1 if up else -1)*(k == i) for k in range(3)])
        on = np.array([(lambda h: h[0] is not None and h[3] < 2e-5*2 and h[1].dot(out) > .99)(t.ray_cast(Vector(q)+out*2e-5, -out, .001)) for q in P])
        if on.sum() < 6: continue
        keep, seat = np.zeros(len(P), bool), np.full(len(P), -1); keep[on], seat[on] = r.kept(p, P[on]); name = f'{"-+"[up]}{"XYZ"[i]} at {1000*(c+at[i]):.1f}'
        for s in sorted(set(seat[seat >= 0])):
            W = P[seat == s]
            if len(W) >= max(4, .01*on.sum()): touch.setdefault(name, []).append(f'{r.seats[s]} {"XYZ"[u]} {mm(W[:, u].min()+at[u])} to {mm(W[:, u].max()+at[u])}, {"XYZ"[v]} {mm(W[:, v].min()+at[v])} to {mm(W[:, v].max()+at[v])}')
        rim = min(.008, max(.0015, .12*min(hi[u]-lo[u], hi[v]-lo[v])))
        for word, ok in (('room', on & ~keep), ('under', on & keep & (seat >= 0))):
            free = ok.reshape(nu, nv); a, b = math.ceil(rim/du), math.ceil(rim/dv); wide = np.pad(free, ((a, a), (b, b))); free = np.logical_and.reduce([np.roll(wide, (x, y), (0, 1)) for x in (-a, 0, a) for y in (-b, 0, b)])[a:-a or None, b:-b or None].copy(); got = []
            for _ in range(MOST):
                q = largest(free)
                if not q or (q[1]-q[0])*(q[3]-q[2])*du*dv < .04*area or min((q[1]-q[0])*du, (q[3]-q[2])*dv) < max(.004, .05*size[1]): break
                free[q[0]:q[1], q[2]:q[3]] = False; x0, x1, y0, y1 = lo[u]+q[0]*du, lo[u]+q[1]*du, lo[v]+q[2]*dv, lo[v]+q[3]*dv; back = []
                for x in np.linspace(x0+du/2, x1-du/2, 7):
                    for y in np.linspace(y0+dv/2, y1-dv/2, 7): o = Vector((0, 0, 0)); o[i], o[u], o[v] = c, x, y; h = t.ray_cast(o-out*2e-5, -out); back += [h[3]] if h[0] is not None else []
                got.append(f'{"XYZ"[u]} {mm(x0+at[u])} to {mm(x1+at[u])}, {"XYZ"[v]} {mm(y0+at[v])} to {mm(y1+at[v])}, metal {1000*min(back or [0]):.0f}')
            if got: say(f'{word} {name}: '+' | '.join(got))
    if len(p.where) > 1:
        for name, L in touch.items(): say(f'touch {name}: '+' | '.join(L[:8])+(f' | and {len(L)-8} more' if len(L) > 8 else ''))


if __name__ == '__main__':
    name = sys.argv[sys.argv.index('--')+1]; start(name); r = Run(name)
    for pn, p in r.parts.items():
        try: measure(r, pn, p)
        except Exception as e: print('FACT', pn, f'NO  not measured: {type(e).__name__}: {e}')
