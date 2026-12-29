"""Shapes of the head's armour, shared by guards.py, bowl.py and face.py. A facet is a flat plate between outlines; neighbours share one mitre line, so plates never overlap and a seam is the gap asked for."""
import math
import kit
from kit import chunk, rod

def inset(pts, h):
    """An open outline (x, y) moved h inwards, corners mitred; inwards is to the left of the way it runs."""
    L = []
    for a, b in zip(pts, pts[1:]):
        n = math.dist(a, b); d = ((b[0]-a[0])/n, (b[1]-a[1])/n); L.append(((a[0]-d[1]*h, a[1]+d[0]*h), d))
    out = [L[0][0]]
    for (p, d), (q, e) in zip(L, L[1:]):
        k = d[0]*e[1]-d[1]*e[0]; t = ((q[0]-p[0])*e[1]-(q[1]-p[1])*e[0])/k; out.append((p[0]+d[0]*t, p[1]+d[1]*t))
    (q, d), n = L[-1], math.dist(pts[-2], pts[-1]); out.append((q[0]+d[0]*n, q[1]+d[1]*n)); return out

class Shell:
    """rings: from the lowest to the highest, each (outline, z, h, v): the outline (x, y) of the outside, its height (one number or one per corner), and how far the inside is moved in (h) and down (v)."""
    def __init__(s, *rings):
        zs = lambda z, n: list(z) if hasattr(z, "__len__") else [z]*n
        s.out = [[(*p, z) for p, z in zip(o, zs(z, len(o)))] for o, z, h, v in rings]
        s.inn = [[(*p, z-v) for p, z in zip(inset(o, h), zs(z, len(o)))] for o, z, h, v in rings]
    def facet(s, i, a=0, b=0, bands=None, flip=False):
        """Side i from corner i to i+1, shortened by a and b at its two ends (half a seam). flip: its mirror image at -X."""
        def cut(ring): p, q = ring[i], ring[i+1]; n = math.dist(p, q); f = lambda t: tuple(u+(w-u)*t/n for u, w in zip(p, q)); return f(a), f(n-b)
        r = [cut(x)+cut(y) for x, y in zip(s.out, s.inn)]
        if flip: r = [[(-x, y, z) for x, y, z in q] for q in r]
        return [chunk([*lo, *hi]) for k, (lo, hi) in enumerate(zip(r, r[1:])) if bands is None or k in bands]
    def spot(s, i, t, z, band=0):
        """A place on the outside of side i: t from 0 to 1 along it at height z; gives the place and the way straight out."""
        lo, hi = s.out[band], s.out[band+1]; p, q, u, w = lo[i], lo[i+1], hi[i], hi[i+1]
        a = [m+(n-m)*t for m, n in zip(p, q)]; b = [m+(n-m)*t for m, n in zip(u, w)]; k = (z-a[2])/(b[2]-a[2])
        n = kit._unit(kit._cross([m-l for l, m in zip(p, q)], [m-l for l, m in zip(p, u)])); return tuple(m+(o-m)*k for m, o in zip(a, b)), n

def plan_gap(piece, c):
    """Smallest distance in plan from the upright line through c to a placed piece; 0 inside. Each of its shapes counts as the hull of its corners."""
    def one(P):
        P = sorted({(round(p[0], 5), round(p[1], 5)) for p in P}); H = []
        for Q in (P, P[::-1]):
            o = []
            for p in Q:
                while len(o) > 1 and (o[-1][0]-o[-2][0])*(p[1]-o[-2][1])-(o[-1][1]-o[-2][1])*(p[0]-o[-2][0]) <= 0: o.pop()
                o.append(p)
            H += o[:-1]
        best, inside = 9, True
        for a, b in zip(H, H[1:]+H[:1]):
            d, w = (b[0]-a[0], b[1]-a[1]), (c[0]-a[0], c[1]-a[1]); inside &= d[0]*w[1]-d[1]*w[0] >= 0
            t = max(0, min(1, (w[0]*d[0]+w[1]*d[1])/((d[0]**2+d[1]**2) or 1))); best = min(best, math.hypot(w[0]-t*d[0], w[1]-t*d[1]))
        return 0 if inside else best
    return min(one([piece.put(v) for f in a.faces for v in (f[1] if f[0] == "soft" else f)]) for a in piece.piece.add)

def go(p, n, d): return tuple(a+b*d for a, b in zip(p, n))
HEADS = {8: (.0065, .0044), 10: (.008, .0055), 12: (.009, .0066)}           # low heads: radius, height
def low(p, n, d, l, proud=0):
    """A low-head cap screw in from outside: its head sunk so its face is level with the plate at p, or `proud` of it."""
    r, h = HEADS[d]; back = tuple(-c for c in n)
    return [rod(go(p, n, proud), back, h, r, m=16), rod(go(p, n, proud-h+.0005), back, l/1000, d/2000, m=12)]
def hole(p, n, d, through=.05):
    """Its counterbore and clearance hole in the plate."""
    r, h = HEADS[d]; back = tuple(-c for c in n)
    return [rod(go(p, n, .03), back, .03+h, r+.001, m=16), rod(go(p, n, .02), back, .02+through, d/2000+.0006, m=12)]
def tap(p, n, d, deep=.05): return [rod(go(p, n, .02), tuple(-c for c in n), .02+deep, d/2000, m=12)]
def sink(n, d=.12): return tuple(c*d for c in n)
