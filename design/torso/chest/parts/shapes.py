"""One number, one shape: is every copy of a part number the same solid, only turned and moved? A mirror image is another shape. And does one shape ever have two numbers? Where a sub-assembly draws one unit and the second is its mirror image, every piece has to be its own mirror image too, soft, laid the other way about (`alike`) or split into right and left.

    python3 design/torso/chest/parts/shapes.py [NAME ...]          a minute or two; whole.py fit runs it too
    python3 design/torso/chest/parts/shapes.py [NAME ...] why      where a piece differs from its own mirror image
"""
import itertools, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import _cross, _dot, _unit
NEAR = .00015                                 # a surface further off than this is another shape
def _poly(f): return f[1] if f[0] == "soft" else f
def _normal(f):
    f = _poly(f); a = f[0]; best = (0, None)
    for b, c in zip(f[1:], f[2:]):
        n = _cross([q-p for p, q in zip(a, b)], [q-p for p, q in zip(a, c)]); m = math.sqrt(_dot(n, n))
        if m > best[0]: best = (m, n)
    return _unit(best[1]) if best[0] > 1e-12 else None
class Solid:
    """A piece as drawn: its depth, points on its surface, and the directions of its flats and bores."""
    def __init__(s, piece, flip=(1, 1, 1)):
        s.q = kit.Placed(piece, (0, 0, 0), flip); s.key = piece.pn; dirs = []; R = random.Random(1); s.pts = []
        s.rods = [a.rod for a in piece.add if hasattr(a, "rod")]; s.corners = [v for a in piece.add if not hasattr(a, "rod") for f in a.faces for v in _poly(f)]
        for a in [*piece.add, *piece.cut]:
            ns = [_unit(a.rod[1])] if hasattr(a, "rod") else [_normal(f) for f in a.faces if f[0] != "soft"]
            for n in [*ns, *getattr(a, "dirs", ())]:       # a solid drawn by hand may say which way it points
                if n and not any(abs(_dot(n, d)) > .99995 for d in dirs): dirs.append(n)
        if len(dirs) == 1:                    # everything lies along one axis: the way from one bore to another is a direction too
            ax = [a.rod for a in [*piece.add, *piece.cut] if hasattr(a, "rod")]
            for (o, _, _, _), (q, _, _, _) in itertools.combinations(ax, 2):
                g = [y-x for x, y in zip(o, q)]; t = _dot(g, dirs[0]); g = [x-t*y for x, y in zip(g, dirs[0])]
                if math.sqrt(_dot(g, g)) > .0005 and not any(abs(_dot(_unit(g), d)) > .99995 for d in dirs[1:]): dirs.append(_unit(g))
        fl = lambda v: tuple(x*y for x, y in zip(v, flip)); s.dirs = [fl(d) for d in dirs]; s.rods = [(fl(o), fl(d), n, r) for o, d, n, r in s.rods]; s.corners = [fl(v) for v in s.corners]
        sure = []                             # always tried: the middle of every solid and hole, and near its ends and corners, so no small pocket is missed
        for a in [*piece.add, *piece.cut]:
            if hasattr(a, "rod"): o, d, n, r = a.rod; sure += [fl([x+t*y for x, y in zip(o, d)]) for t in (.0012, n*.25, n*.5, n*.75, n-.0012)]
            else:
                V = [v for f in a.faces for v in _poly(f)]; c = [sum(v[i] for v in V)/len(V) for i in range(3)]; U = list(dict.fromkeys(tuple(v) for v in V))
                sure += [fl(c)]+[fl([x+k*(y-x) for x, y in zip(c, v)]) for v in (U if len(U) <= 16 else R.sample(U, 16)) for k in (.5, .93)]
            fs = [(f, _normal(f)) for f in a.faces]; fs = [f for f in fs if f[1]]
            for f, n in (fs if len(fs) <= 24 else R.sample(fs, 24)):
                f = _poly(f)
                for _ in range(3):
                    w = [R.random()**2 for _ in f]; t = sum(w); p = [sum(k*v[i] for k, v in zip(w, f))/t for i in range(3)]
                    for e in (.0004, -.0004): s.pts.append(fl([a+e*b for a, b in zip(p, n)]))
        R.shuffle(s.pts); s.pts = sure+s.pts[:1500]; s.at = [s.q.depth(p) for p in s.pts]; s.wide = {}
    def reach(s, u):
        """How far it goes along u, both ways."""
        k = tuple(round(x, 6) for x in u)
        if k not in s.wide:
            v = [_dot(c, u) for c in s.corners]
            for o, d, n, r in s.rods: e = r*math.sqrt(max(0, 1-_dot(d, u)**2)); t = _dot(o, u); w = t+n*_dot(d, u); v += [min(t, w)-e, max(t, w)+e]
            s.wide[k] = (min(v), max(v))
        return s.wide[k]
def _frame(a, b): e = _unit(_cross(a, b)); return a, e, _cross(a, e)
def same(A, B, why=None):
    """Can A be turned and moved onto B? Tries every way of laying A's flats and bores on B's. why: a list that gets (points off, where on A, where on B) of each try."""
    wide = lambda S, u: (lambda r: r[1]-r[0])(S.reach(u))
    if not A.dirs or not B.dirs: return not A.dirs and not B.dirs and abs(wide(A, (1, 0, 0))-wide(B, (1, 0, 0))) < NEAR       # balls
    def group(S, d): return [e for e in S.dirs if abs(wide(S, e)-wide(A, d)) < NEAR]
    first = min(A.dirs, key=lambda d: len(group(A, d))); others = [d for d in A.dirs if abs(_dot(d, first)) < .999]
    if others: second = min(others, key=lambda d: (len(group(A, d)), abs(_dot(d, first))))
    else: second = kit._basis(first)[1]
    FA = _frame(first, second); c = _dot(first, second)
    for b in group(B, first):
        for x in (1, -1):
            u = tuple(x*v for v in b)
            for d in (group(B, second) if others else [kit._basis(u)[1]]):
                for y in (1, -1):
                    w = tuple(y*v for v in d)
                    if abs(_dot(u, w)-c) > 1e-4: continue
                    FB = _frame(u, w)
                    if any(abs(wide(A, p)-wide(B, q)) > NEAR for p, q in zip(FA, FB)): continue
                    ma, mb = [[sum(S.reach(p))/2 for p in F] for S, F in ((A, FA), (B, FB))]
                    def go(p, F=FA, m=ma, G=FB, n=mb): t = [_dot(p, f)-k for f, k in zip(F, m)]; return [sum((t[j]+n[j])*G[j][i] for j in range(3)) for i in range(3)]
                    back = lambda p: go(p, FB, mb, FA, ma)
                    off = lambda S, T, f: ((p, q) for p, v in zip(S.pts, S.at) for q in [f(p)] for w in [T.q.depth(q)] if v > NEAR and w < -NEAR or v < -NEAR and w > NEAR)
                    if why is None:
                        if next(off(A, B, go), None) is None and next(off(B, A, back), None) is None: return True
                    else: l, m = list(off(A, B, go)), [(q, p) for p, q in off(B, A, back)]; why.append((len(l)+len(m), (l+m)[:3]))
    return False
def soft(p): return p.ready.startswith("Lead") or p.name.endswith(" length") or bool(getattr(p, "soft", ""))      # a cable or strap is the same one however it lies
def look(subs):
    """Every number once: (what is wrong with one number, numbers that share a shape)."""
    by = {}
    for n, s in subs.items():
        for p in s.pieces: by.setdefault(kit.short(p.pn), []).append((n, p))
    bad, reps = [], {}
    for pn, ps in by.items():
        if all(soft(p) for _, p in ps): continue
        forms = []
        for n, p in ps:
            kinds = {}
            for q in p.placed: kinds.setdefault((id(q.piece), q.flip[0]*q.flip[1]*q.flip[2]), []).append(q)      # a place may show the piece drawn anew, turned
            for (_, hand), qs in sorted(kinds.items(), key=lambda t: -t[0][1]):
                S = Solid(qs[0].piece, (hand, 1, 1)); k = len(qs); hit = next((f for f in forms if same(S, f[0])), None)
                if hit: hit[1].append((n, p.pn, k))
                else: forms.append([S, [(n, p.pn, k)], hand])
        reps[pn] = (forms[0][0], ps[0][1])
        if len(forms) > 1:
            mirror = len(forms) == 2 and same(Solid(forms[0][0].q.piece, (-forms[0][2], 1, 1)), forms[1][0])
            bad.append((pn, ps[0][1].name, "a mirrored pair" if mirror else f"{len(forms)} shapes", [[(a, b, k) for a, b, k in f[1]] for f in forms]))
    for n, s in subs.items():                 # the second unit isn't drawn: what would it need that the first one hasn't got?
        if s.second != "mirror": continue
        for p in {kit.short(p.pn): p for p in reversed(s.pieces)}.values():
            if soft(p) or p.alike is not None and not p.hands: continue
            own = same(Solid(p), Solid(p, (-1, 1, 1)))
            if own == p.hands: bad.append((kit.short(p.pn), p.name, "its own mirror image, and needs no left and right" if own else "one-sided, but the second unit is a mirror image", [[(n, p.pn, len(p.placed))]]))
    for pn in [k for k in reps if k.endswith("-L") and k[:-2]+"-R" in reps]:       # Modelling makes a left by mirroring its right
        r = reps[pn[:-2]+"-R"][0].q
        if not same(reps[pn][0], Solid(r.piece, (-r.flip[0], 1, 1))): bad.append((pn, reps[pn][1].name, "not the mirror image of its -R", [[(n, p.pn, len(p.placed)) for n, p in by[pn]]]))
    twins = []; ks = [k for k in reps if k.startswith("CH-")]; size = lambda k: sorted(round(v, 4) for v in reps[k][1].size)
    for a, b in itertools.combinations(ks, 2):
        if reps[a][1].mat != reps[b][1].mat or any(abs(x-y) > .02+.3*y for x, y in zip(size(a), size(b))): continue
        if same(reps[a][0], reps[b][0]): twins.append((a, reps[a][1].name, b, reps[b][1].name))
    return bad, twins
def differ(p):
    """Where a piece and its mirror image part, in the best way of laying one on the other: places on the piece as drawn."""
    w = []; same(Solid(p), Solid(p, (-1, 1, 1)), w); n, at = min(w, key=lambda t: t[0]) if w else (0, [])
    return f"{n} points off, first at "+", ".join(str([round(v, 3) for v in a]) for a, _ in at) if w else "not even the same size any way round"
def main():
    import whole
    S = whole.subs(); S = {k: v for k, v in S.items() if k in sys.argv[1:] or not set(sys.argv[1:])-{'why'}}; bad, twins = look(S)
    drawn = {p.pn: p for s in S.values() for p in s.pieces}
    for pn, name, what, forms in bad:
        if "why" in sys.argv: print(f"  {pn} {name}: {what}; {differ(drawn[forms[0][0][1]])}"); continue
        print(f"  FAIL {pn} {name} is {what}: "+" / ".join(", ".join(f"{a} {b} x{k}" for a, b, k in f) for f in forms))
    for a, x, b, y in twins: print(f"  FAIL {a} {x} and {b} {y} are the same shape")
    print(f"One number, one shape: {len(bad)} numbers with two shapes or a wrong side, {len(twins)} shapes with two numbers."); sys.exit(bool(bad or twins))
if __name__ == "__main__": main()
