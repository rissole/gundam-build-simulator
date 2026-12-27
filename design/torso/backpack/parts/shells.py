#!/usr/bin/env python3
"""The boosters' armour: lower back, top front and top back half shells, the lower front in two quarters, and their latch rails. Page: shells.md.

Booster axes. Everything is written for the front half on the +P side and set in its other places by mirroring; only parts that are the same after mirroring share a number.
`python3 shells.py` checks, `draw` also draws, `pictures` only draws. A part used on several pages is written BP-631@2, as the kit does with screws.
"""
import copy, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Page, Piece, Placed, Sub, box, prism, rod, turned

I3, O = kit.I3, (0, 0, 0)
UP = (0, 0, 1)
def lerp(a, b, t): return tuple(x+(y-x)*t for x, y in zip(a, b))
def diag(p, q): return ((p, 0, 0), (0, q, 0), (0, 0, 1))
def flipped(shapes, p=-1, q=1): return kit._put(shapes, (diag(p, q), O))
def both(shapes): return list(shapes)+flipped(list(shapes))
def cat(T, S): return kit._mm(T[0], S[0]), tuple(a+b for a, b in zip(kit._mv(T[0], S[1]), T[1]))
def setin(piece, Ts): piece.placed = [Placed(piece, o, R) for R, o in Ts]; return piece

# --- the outline, as quarter sections: height, half width, |Q| where side and corner meet, |P| where corner and front meet, |Q| of the front ---
OUT = {"low": [(-2.30, .62, .245, .34, .525), (-1.55, .81, .23, .45, .59), (-.42, .89, .33, .53, .69), (-.36, .82, .30, .48, .64)],
       "back": [(.24, .83, .33, .49, .67), (.30, .90, .369, .54, .729), (2.02, .92, .45, .56, .81), (2.08, .85, .41, .51, .75)],
       "front": [(.24, .83, .33, .49, .53), (.30, .90, .369, .54, .5694), (.95, .90756, .39961, .54756, .60), (2.02, .92, .45, .56, .81), (2.08, .85, .41, .51, .75)],
       "crease": [(.95, .90756, .24, .54756, .60), (2.02, .92, .45, .56, .81)]}                     # the big flat of the front top's creased corner
def sec(k, a):
    t = OUT[k]
    for p, q in zip(t, t[1:]):
        if a <= q[0] or q is t[-1]: return lerp(p[1:], q[1:], (a-p[0])/(q[0]-p[0]))
def at(k, fac, a, v):
    """A point of the outline: on the side (v from the seam to the corner), the corner (from side to front) or the front (from -P to +P)."""
    w, s, x, f = sec(k, a)
    return {"S": (w, s*v, a), "C": (w+(x-w)*v, s+(f-s)*v, a), "F": (x*(2*v-1), f, a)}[fac]
def spot(k, fac, a, v):
    """Frame at that point: outward, along the facet, up it."""
    e = .004 if a+.004 < OUT[k][-1][0] else -.004; o = at(k, fac, a, v); z = kit._unit([(q-p)/e for p, q in zip(o, at(k, fac, a+e, v))]); y = [q-p for p, q in zip(at(k, fac, a, 0), at(k, fac, a, 1))]
    n = kit._unit(kit._cross(y, z)); n = n if n[0]*o[0]+n[1]*o[1] > 0 else tuple(-c for c in n); y = kit._unit(y); z = kit._cross(n, y); y, z = (y, z) if z[2] > 0 else (tuple(-c for c in y), tuple(-c for c in z)); return tuple(zip(n, y, z)), o
def poly(pts, n0, n1, inset=0):
    """Flat plate under a flat piece of the outline, from depth n0 to n1, each edge drawn in by inset (one number, or one an edge)."""
    u = kit._unit([b-a for a, b in zip(pts[0], pts[1])]); n = kit._unit(kit._cross(u, [b-a for a, b in zip(pts[0], pts[2])])); m = [sum(c)/len(pts) for c in zip(*pts)]
    if n[0]*m[0]+n[1]*m[1] > 0: n = tuple(-c for c in n)                                          # n points into the armour
    v = kit._cross(n, u); q = [(kit._dot(d, u), kit._dot(d, v)) for d in ([b-a for a, b in zip(pts[0], p)] for p in pts)]; N = len(q); inset = [inset]*N if isinstance(inset, (int, float)) else inset
    area = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, q[1:]+q[:1])); s = 1 if area > 0 else -1; L = []
    for a, b, g in zip(q, q[1:]+q[:1], inset): d = math.dist(a, b); e = (-(b[1]-a[1])/d*s, (b[0]-a[0])/d*s); L.append((*e, e[0]*a[0]+e[1]*a[1]+g))
    c = []
    for i in range(N): (a, b, k), (d, e, l) = L[i-1], L[i]; z = a*e-b*d; c.append(((k*e-b*l)/z, (a*l-k*d)/z))
    return kit._put(prism(c, "z", n0, n1), (tuple(zip(u, v, n)), tuple(pts[0])))
def facet(k, fac, a0, a1, v0=0, v1=1): return [at(k, fac, a0, v0), at(k, fac, a0, v1), at(k, fac, a1, v1), at(k, fac, a1, v0)]
SK = (.0045, .0085)                                                                                # the skin's depth under the outline; the seam strips' outer lips use the 3 mm above it
GAP = .0045                                                                                       # half an open panel line at a corner
SEAM = .009                                                                                       # half the groove the latch runner's keel runs in
def low_edge(a0): return -.0005 if a0 == -1.5475 else .0035                                           # the lower armour's top row reaches down to the floor of the bend strip's groove
def skin(k, fac, a0, a1, hole=None):
    """One flat panel. hole: (middle height, half height, half width) of a window."""
    e = [low_edge(a0), GAP, .0035, GAP]; q = facet(k, fac, a0, a1)
    if fac == "S": q = [(p[0], max(p[1], SEAM), p[2]) for p in q]; e[3] = 0
    if not hole: return [poly(q, *SK, e)]
    R, o = spot(k, fac, hole[0], .5); T = tuple(zip(*R)); loc = [kit._mv(T, [a-b for a, b in zip(p, o)]) for p in q]; h, w = hole[1:]
    if loc[0][1] > loc[1][1]: loc = [(x, -y, z) for x, y, z in loc]; R = tuple((r[0], -r[1], r[2]) for r in R)
    z0, z1 = loc[0][2]+e[0], loc[2][2]-.0035; side = lambda i, j, z: loc[i][1]+(loc[j][1]-loc[i][1])*(z-loc[i][2])/(loc[j][2]-loc[i][2])
    lo, hi = (lambda z: side(0, 3, z)+GAP), (lambda z: side(1, 2, z)-GAP); X = (-SK[1], -SK[0]); strip = lambda f, g, a, b: prism([(f(a), a), (g(a), a), (g(b), b), (f(b), b)], "x", *X)
    return kit._put([strip(lo, hi, z0, -h), strip(lo, hi, h, z1), strip(lo, lambda z: -w, -h, h), strip(lambda z: w, hi, -h, h)], (R, o))
DEEP, RUN = .012, .014                                                                              # a pressed bay: how far its floor lies further in, and how far its slanting wall runs
FOLD = {-.42: -.384, .30: .264, 2.02: 2.056}                                                       # where an open end folds in over the outline's chamfer, and where that return stops
RIM = .014                                                                                         # the raised rim round a slot
def grown(c, d):
    """A convex outline drawn in by d."""
    s = 1 if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(c, c[1:]+c[:1])) > 0 else -1; L = []
    for a, b in zip(c, c[1:]+c[:1]): g = math.dist(a, b); e = (-(b[1]-a[1])/g*s, (b[0]-a[0])/g*s); L.append((*e, e[0]*a[0]+e[1]*a[1]+d))
    out = []
    for i in range(len(c)): (a, b, k), (d_, e, l) = L[i-1], L[i]; z = a*e-b*d_; out.append(((k*e-b*l)/z, (a*l-k*d_)/z))
    return out
def cutcorners(q, c):
    out = []
    for i, p in enumerate(q):
        for o in (q[i-1], q[(i+1) % len(q)]): g = math.dist(p, o); out.append(lerp(p, o, c/g))
    return out
def ring(c, d, x0, x1):
    """A band d wide inside a convex outline, one plate an edge."""
    i = grown(c, d); return [prism([c[k], c[(k+1) % len(c)], i[(k+1) % len(c)], i[k]], "x", x0, x1) for k in range(len(c))]
def turnin(k, a, b):
    """Half the bend at a fold, as the length each plate stops short of it per metre of depth: the return from a to b against the flat on the other side of a."""
    return lambda fac: math.tan(math.acos(min(1, kit._dot([r[0] for r in spot(k, fac, a-.01*(1 if b > a else -1), .5)[0]], [r[0] for r in spot(k, fac, (a+b)/2, .5)[0]])))/2)
def formed(k, fac, a0, a1, cols, v0=0, edge=(), scoop=False):
    """One armour panel, pressed: a 4 mm plate whose bays lie DEEP further in behind slanting walls, a rib behind its free edges, an open end folded in over the outline's chamfer.
    cols: columns from edge to edge, each (left line, right line, bays). A line: ('lo' or 'hi', distance from that edge) or ('mid', place). A bay: (kind, height from, height to, margin left, margin right, corner cut); kind 'bay', or 'slot' and 'cup' for windows.
    edge: the ribs behind the edges, each (line, height from, height to). v0 .5: a quarter's half of the flat."""
    end = {a: FOLD[a] for a in (a0, a1) if a in FOLD}; m = {a: SK[0]*turnin(k, a, b)(fac) for a, b in end.items()}
    e = [m.get(a0, low_edge(a0)), GAP, m.get(a1, .0035), 0 if fac == "S" else MID if v0 else GAP]; q = facet(k, fac, a0, a1, v0)
    if fac == "S": q = [(p[0], max(p[1], SEAM), p[2]) for p in q]
    R, o = spot(k, fac, (a0+a1)/2, .5); T = tuple(zip(*R)); mine = lambda p: kit._mv(T, [a-b for a, b in zip(p, o)]); loc = [mine(p) for p in q]; s = 1
    if loc[0][1] > loc[1][1]: s = -1; loc = [(x, -y, z) for x, y, z in loc]; R = tuple((r[0], -r[1], r[2]) for r in R)
    Z = lambda a: (a-o[2])/R[2][2]; z0, z1 = loc[0][2]+e[0], loc[2][2]-e[2]; side = lambda i, j, z: loc[i][1]+(loc[j][1]-loc[i][1])*(z-loc[i][2])/(loc[j][2]-loc[i][2])
    line = lambda w: {"lo": lambda z: side(0, 3, z)+e[3]+w[1], "hi": lambda z: side(1, 2, z)-GAP-w[1], "mid": lambda z: w[1]}[w[0]]
    X = (-SK[1], -SK[0]); flat = lambda f, g, a, b, x=X: prism([(f(a), a), (g(a), a), (g(b), b), (f(b), b)], "x", *x); L = []
    for l, r, bays in cols:
        l, r = line(l), line(r); z = z0
        for kind, a, b, ml, mr, c in bays:
            y = s*mine(spot(k, fac, (a+b)/2, .5)[1])[1]
            if kind in ("slot", "cup"):
                centre, half = Z((a+b)/2), (b-a)/2
                a, b = centre-half, centre+half
            else:
                a, b = Z(a), Z(b)
            L.append(flat(l, r, z, a)); z = b
            p, g = ((lambda t, y=y: y-GRIP[1]), (lambda t, y=y: y+GRIP[1])) if kind == "cup" else ((lambda t, l=l, ml=ml: l(t)+ml), (lambda t, r=r, mr=mr: r(t)-mr))
            L += [flat(u, v, a, b) for u, v in ((l, p), (g, r)) if v(a)-u(a) > 1e-6]; q4 = [(p(a), a), (g(a), a), (g(b), b), (p(b), b)]
            if kind == "cup": continue
            q8 = cutcorners(q4, c); L += [prism([q4[i], q8[2*i+1], q8[2*i]], "x", *X) for i in range(4)]
            if kind == "slot":
                # Leave the bottom end of the lower slot clear of the 14 mm bend strip.
                outer = [(u, max(z0+.013, v)) for u, v in grown(q8, -RIM)]
                L += [prism([outer[i-1], outer[i], q8[i], q8[i-1]], "x", -SK[0], -.0005) for i in range(8)]
                continue
            i8 = grown(q8, RUN); L += [kit.chunk([(x-d, *c_) for x in X for d, c_ in ((0, q8[i]), (0, q8[(i+1) % 8]), (DEEP, i8[i]), (DEEP, i8[(i+1) % 8]))]) for i in range(8)]+[prism(i8, "x", X[0]-DEEP, X[1]-DEEP)]
        if scoop:
            # One continuous top edge in this panel's own plane up to the axle.
            # The seam edge is the centreline of the circle plus SEAM.
            y0 = o[1]
            radius = lambda y: Z(-math.sqrt(SCOOP**2-(y+y0)**2))
            ye = math.sqrt(SCOOP**2-(o[2]+z1*R[2][2])**2)-y0
            ys = [l(z)+(ye-l(z))*i/8 for i in range(9)]
            L += [prism([(a, z), (b, z), (b, radius(b)), (a, radius(a))], "x", *X) for a, b in zip(ys, ys[1:])]
            L.append(flat(lambda _: ye, r, z, z1))
        else:
            L.append(flat(l, r, z, z1))
    for w, za, zb in edge: f, g = sorted((line(w), line((w[0], w[1]+.005))), key=lambda h: h(0)); L.append(flat(f, g, Z(za), Z(zb), (-SK[1]-.0095, -SK[1])))
    return kit._put(L, (R, o))+[returned(k, fac, a, b, m[a], v0) for a, b in end.items()]
def returned(k, fac, a, b, m, v0=0):
    q = facet(k, fac, a, b, v0); q = [(p[0], max(p[1], SEAM), p[2]) for p in q] if fac == "S" else q; return poly(q, *SK, [m, GAP, 0, 0 if fac == "S" else MID if v0 else GAP])

# --- the latch, in the rail's own axes: x outward (0 at the armour's face), y forward from the seam, z up from the rail's foot ------
RL, HK, PIL = .952, [.101+.25*i for i in range(4)], [.226, .476, .726]
PY, SWING = .042, 80                                                                  # pivot line; a hook's swing; a hook's swing
NOSE = .0282; LIFT = 2*NOSE*math.tan(math.radians(40))                                            # the lock bar's nose sits this far in front of the last hook's pivot; the bar's travel
PO, LAY, PI = (-.016, -.010), (-.027, -.017), (-.034, -.028)                                       # outer plate, hooks, inner plate
STR = -.033                                                                                       # the striker pins' line, behind the seam
def frame(k, a0):
    R, o = spot(k, "S", a0, 0); return R, o
RAIL = {"low": frame("low", -1.525), "top": frame("back", .445)}
FOOT = {"low": frame("low", -1.85), "top": frame("back", 1.72)}
def polar(r, a, y=0, z=0): return y+r*math.cos(math.radians(a)), z+r*math.sin(math.radians(a))
def limb(r0, r1, w, a, x=LAY):
    """A flat arm of a hook, from r0 to r1 along bearing a (0 forward, 90 up), w to each side."""
    c, s = polar(1, a); return prism([(PY+r*c-t*s, r*s+t*c) for r, t in ((r0, -w), (r1, -w), (r1, w), (r0, w))], "x", *x)
def dot(y, z, r, x=LAY, m=20, r0=0): return rod((x[0], y, z), (1, 0, 0), x[1]-x[0], r, r0, m=m)
def pin(y, z, r): return rod((-.04, y, z), (1, 0, 0), .04, r, m=16)
HOOK = [dot(PY, 0, .016), limb(0, .048, .008, 98), limb(0, .090, .008, 198), prism([(PY-.094, -.030), (PY-.0818, -.034), (PY-.0818, .014), (PY-.086, .016), (PY-.094, .016)], "x", *LAY)]
EAR = {0: -40, 1: 20}                                                                               # where the spring pushes, hook shut: plain hooks, last hook
def ear(last): return [limb(0, .022, .006, EAR[last]), dot(*polar(.022, EAR[last], PY), .006)]
def fork():
    """The last hook's crank: two short teeth that hold the lock bar's nose between them."""
    c, t = polar(1, -40); return [prism([(PY+r*c-q*t, r*t+q*c) for r, q in ((.010, g*.0055), (.0375, g*.0055), (.0375, g*.0105), (.010, g*.0105))], "x", *LAY) for g in (1, -1)]
YOKE = fork()
PHI = 61.5                                                                                           # the spring's end swings this far to each side in its notch
def notch(last):
    """The mouth of the ear's notch: open away from the pivot, wide enough for the spring's wire at both ends of the swing. What is left is a cup that the spring always pushes into."""
    c, s = polar(1, EAR[last]); k = math.tan(math.radians(PHI)); o = -.0018/math.sin(math.radians(PHI))
    return prism([(PY+(.022+r)*c-q*s, (.022+r)*s+q*c) for r, q in ((o, 0), (o+.012/k, .012), (.011, .012), (.011, -.012), (o+.012/k, -.012))], "x", -.04, 0)
PEG = lambda last: polar(.053, 60 if last else 0, PY)                                                 # the spring's fixed end
def spring(last, open_=0):
    """Hairpin spring from the notch in the hook's ear to its hole in the plates: at each end 8 mm straight at the other end, then a leg to the coil beside them. It is shortest half way, so it throws the hook either way."""
    a = polar(.022, EAR[last]+open_, PY); b = PEG(last); m = lerp(a, b, .5); d = math.dist(a, b); s = -1 if not last else 1; c = tuple(p+s*q for p, q in zip(m, (-(b[1]-a[1])/d*.012, (b[0]-a[0])/d*.012)))
    x = sum(LAY)/2; wire = lambda p, q: rod((x, *p), (0, q[0]-p[0], q[1]-p[1]), math.dist(p, q), .0015, m=8); ka, kb = lerp(a, b, .008/d), lerp(b, a, .008/d)
    return [wire(a, ka), wire(ka, c), wire(b, kb), wire(kb, c), dot(*c, .006, (x-.0036, x+.0036), r0=.0026), dot(*b, .0032, (-.033, -.011), 10), dot(*a, .0032, (-.0265, -.0175), 10)]
def lockbar():
    s = [box(*LAY, .103, .127, .150, .868)]
    for z in HK[:3]: s += [box(*LAY, PY-.0305, .104, z+.050, z+.060), box(*LAY, PY-.0305, PY-.0185, z+.0035, z+.051), box(*LAY, PY-.0186, PY-.0172, z+.020, z+.051)]           # an arm over each hook, its prong beside the tail
    z = HK[3]-LIFT/2; s += [dot(PY+NOSE, z, .005), box(*LAY, PY+NOSE, .104, z-.0035, z+.0035)]                       # the nose in the last hook's fork
    return s, [box(-.03, -.01, .1045, .1195, p-LIFT-.0075, p+.0075) for p in PIL]
def cone(x, d, y, z): return [rod((x, y, z), (d, 0, 0), .0035, .0066, r2=.003, m=12), rod((x, y, z), (d, 0, 0), .012, .003, m=10)]            # flat screw M6 x 12
def turned_about(z, deg): return turned((0, PY, z), (1, 0, 0), deg)

# --- pieces ----------------------------------------------------------------------------------------------------------
P = []
def add(*a, Ts=None, **k):
    p = Piece(*a, **k); P.append(p); return setin(p, Ts) if Ts else p
SIDES = [(diag(p, 1), O) for p in (1, -1)]
RAILS = [("1", "low", 0), ("2", "low", 1), ("3", "top", 0), ("4", "top", 1)]
XO = lambda d: (d, 0, 0)                                                                            # a way in from outside
def rail(n, k, side):
    g = ("r1", "r2") if n == "1" else (f"r{int(n)+2}",)*2; tag = "" if n == "1" else "@"+n; T = cat(SIDES[side], RAIL[k]); go = lambda zs: [cat(T, (I3, (0, 0, z))) for z in zs]
    far = dict(tool="hand"); plate = lambda x: box(*x, SEAM, .130, 0, RL)
    holes = [rod((-.04, PY, z), (1, 0, 0), .04, .005, m=16) for z in HK]+[rod((-.04, .112, z), (1, 0, 0), .04, .003, m=10) for z in PIL]+[rod((-.04, *q), (1, 0, 0), .04, .0033, m=10) for z in HK for q in (((PEG(0)[0], z)),)]
    holes += [rod((-.04, PEG(1)[0], z), (1, 0, 0), .04, .0033, m=10) for z in (HK[3]+PEG(1)[1], HK[0]-PEG(1)[1])]+[rod((-.04, .07, .476), (1, 0, 0), .04, .009, m=16)]+[rod((-.04, .045, z), (1, 0, 0), .04, .004, m=10) for z in (.04, RL-.04)]
    sunk = [c for z in PIL for c in (rod((-.0100, .112, z), (-1, 0, 0), .0036, .0067, r2=.003, m=12), rod((-.0340, .112, z), (1, 0, 0), .0036, .0067, r2=.003, m=12))]
    add("BP-631"+(tag or ""), "Rail plate", g[0], [plate(PI)], "One of the two sides of the latch rail; every hole is in it twice, end for end, so one plate fits everywhere", "Three pillars, a screw each", "Lies on the bench", cut=holes+sunk, way=[XO(.25)], made="aluminium", Ts=[T], apart=XO(-.20))
    add("D-10024"+(tag and tag), "Dowel 10×24", g[0], [rod((-.034, PY, 0), (1, 0, 0), .024, .005, m=14)], "A hook turns on it", "Pressed into both plates", "Stands in the plate", way=[XO(.10)], mat="steel", made="hardened steel", carry="pocket", Ts=go(HK), apart=XO(-.10))
    bore = [rod((-.04, PY, 0), (1, 0, 0), .04, .0051, m=16)]
    eh = lambda l: [rod((-.04, *polar(.022, EAR[l], PY)), (1, 0, 0), .04, .0033, m=10), notch(l)]
    add("BP-632"+tag, "Hook", g[0], HOOK+ear(0), "The runner's keel lifts its tail; it swings a quarter turn and pulls the striker in", "On its pin, between the plates", "Drops over its pin", cut=bore+eh(0), way=[XO(.12)], mat="yellow", made="forged steel", carry="pocket", Ts=go(HK[:3]), apart=XO(0))
    add("BP-633"+tag, "Last hook", g[0], HOOK+ear(1)+YOKE, "Shuts last; its crank pulls the lock bar down over the other three", "On its pin, between the plates", "Drops over its pin", cut=bore+eh(1), way=[XO(.12)], mat="ochre", made="forged steel", carry="pocket", Ts=go(HK[3:]), apart=XO(0))
    bs, bc = lockbar()
    add("BP-635"+tag, "Lock bar", g[1], bs, "Its prongs stop three hooks from swinging back; one hook left open holds it up, so the last one can't go home", "Slides on the three pillars; the last hook's crank moves it", "Lies on the plate, its fork round the crank", cut=bc, way=[XO(.12)], mat="steel", made="steel", Ts=[T], apart=XO(.09))
    for l, zs in ((0, HK[:3]), (1, HK[3:])):
        if l: continue
        add("BP-634"+tag, "Hairpin spring", g[1], spring(0), "Shortest half way: it throws its hook open or shut, never between", "One end in a hole of the plates; it pushes the other into the notch of the hook's ear", "Its long end drops into the plate's hole, its short end pushes into the hook's notch", way=[XO(.10)], mat="copper", made="spring steel", carry="pocket", Ts=go(HK[:3]), apart=XO(.045))
    # the last hook's spring is the same spring turned over: the same shape set 45 degrees 
    (ay, az), (by, bz) = polar(.022, -40, PY), PEG(0); d = math.dist((ay, az), (by, bz)); c, t = (by-ay)/d, (bz-az)/d; M = ((1, 0, 0), (0, c*c-t*t, 2*c*t), (0, 2*c*t, t*t-c*c)); m = kit._mv(M, (0, ay, az))
    P[-1].placed.append(Placed(P[-1], *reversed(cat(go(HK[3:])[0], cat(turned((0, PY, 0), (1, 0, 0), 60), (M, (0, ay-m[1], az-m[2])))))))
    add("BP-636"+tag, "Pillar", g[1], [dot(.112, 0, .007, (-.028, -.016))], "Holds the plates 12 mm apart and guides the lock bar", "A flat screw from each side", "Stands in the lock bar's slot", way=[XO(.10)], mat="steel", carry="pocket", Ts=go(PIL), apart=XO(.13), cut=[rod((-.04, .112, 0), (1, 0, 0), .04, .003, m=10)])
    add("BP-631"+("@1b" if n == "1" else tag+"b"), "Rail plate", g[1], [plate(PO)], "The other side: the same plate, laid the other way round", "Three pillars, a screw each", "Drops over pins and pillars", cut=holes+sunk, way=[XO(.20)], made="aluminium", Ts=[T], apart=XO(.22))
    half = cat((((-1, 0, 0), (0, 1, 0), (0, 0, -1)), (-.044, 0, 0)), (I3, O))
    add("BP-668@rail"+n, "Flat screw M6×12", g[1], cone(-.010, -1, .112, 0), "Joins plate and pillar; its head lies flush", "M6 thread in the pillar", "Its thread", way=[XO(.10)], mat="yellow", carry="pocket", tool="torque wrench", apart=XO(.30), Ts=go(PIL)+[cat(t, half) for t in go(PIL)])

# ribs. The lower front comes in two quarters: what belongs to one is written for +P and mirrored; TAB is where a rib's end plate stands beside the middle strip
TAB = (.0365, .0445)
def onF(a, d0, d1, p0, p1, z0, z1):
    """A block behind the lower front's flat: from depth d0 to d1, sideways from p0 to p1, z0 to z1 along the slope from height a."""
    return kit._put(box(-d1, -d0, -p1, -p0, z0, z1), spot("low", "F", a, .5))
def ring2(k, a, d):
    w, s, x, f = sec(k, a); n = kit._unit((f-s, w-x, 0)); c = n[0]*w+n[1]*s-d; return (w-d, (c-n[0]*(w-d))/n[1]), ((c-n[1]*(f-d))/n[0], f-d)
FX = {"641": [("S", .56, "b"), ("S", .86, "b"), ("C", .16, "b"), ("C", .84, "b"), ("F", .14, "b"), ("F", .86, "")], "643": [("S", .7, "b"), ("C", .16, "b"), ("C", .84, "b"), ("F", .14, ""), ("F", .86, "")]}     # screws round a rib
FX = {k: [(f, v) for f, v, _ in l] for k, l in FX.items()}; FX["644"] = [("S", .7*sec("back", 1.90)[1]/sec("crease", 1.90)[1])]+FX["643"][1:]; FX["641-F"] = FX["641"][:4]+[("F", .86), ("F", .572)]
def lug(k, a, f, v): return kit._put(box(-.0175, -.0095, -.017, .017, -.017, .017), spot(k, f, a, v))
def rib(k, a, deep, c, foot, tab, fx, half=False):
    """deep: how far in each facet's strip goes. c: the middle of a claw on the ring. foot: the frame of the seam piece its tab lies on, and the tab's heights."""
    z = (a-.004, a+.004); w, s, x, f = sec(k, a); o = ring2(k, a, .0112); iC = ring2(k, a, deep["C"]); iS = ring2(k, a, deep["S"]); iF = ring2(k, a, deep["F"]); u = math.sqrt(.5)
    add2 = [prism([(o[0][0], .135), o[0], (w-deep["S"], iS[0][1]), (w-deep["S"], .135)], "z", *z), prism([(w-.040, .0006), (w-.040, .14), (w-deep["S"], .14), (w-deep["S"], .0006)], "z", *z), prism([o[0], o[1], iC[1], iC[0]], "z", *z)]
    reach = lambda t: (kit._dot((c[0]+t*u, c[1]+t*u, a), kit._unit((f-s, w-x, 0)))-kit._dot((w, s, a), kit._unit((f-s, w-x, 0))))
    t = next(i*.002 for i in range(400) if reach(i*.002) > -.020); add2.append(prism([(c[0]+p*u-q*u, c[1]+p*u+q*u) for p, q in ((.0015, -.034), (t, -.034), (t, .034), (.0015, .034))], "z", *z))
    add2 += [kit._put(box(-.044, -.034, .012, .080, *tab[1]), foot)]+[lug(k, a, *q) for q in fx if q[0] != "F"]
    if half: return add2+[prism([o[1], iF[1], (TAB[0], iF[1][1]), (TAB[0], o[1][1])], "z", *z), onF(a, .0115, .052, *TAB, -.022, .022)]+[lug(k, a, *q) for q in fx if q[0] == "F"]
    return both(add2)+[prism([o[1], (-o[1][0], o[1][1]), (-iF[1][0], iF[1][1]), iF[1]], "z", *z)]+[lug(k, a, *q) for q in fx if q[0] == "F"]
CLAWS = {"641": (.5*math.sqrt(.5), .5*math.sqrt(.5)), "642": (.5*math.sqrt(.5), .5*math.sqrt(.5)), "643": (.655, .355), "644": (.655, .475), "645": (.655, .495), "646": (.655, .535)}
RIBS = {"641": ("low", -.55, dict(S=.075, C=.075, F=.075), RAIL["low"], (RL-.04, (RL-.067, .985)), FX["641"]), "642": ("low", -1.75, dict(S=.075, C=.070, F=.055), FOOT["low"], (.118, (.088, .148)), []),
        "643": ("front", .50, dict(S=.079, C=.070, F=.054), RAIL["top"], (.04, (.012, .068)), FX["643"]), "644": ("crease", 1.90, dict(S=.090, C=.075, F=.075), FOOT["top"], (.118, (.088, .188)), FX["644"]),
        "645": ("back", .50, dict(S=.079, C=.070, F=.070), RAIL["top"], (.04, (.012, .068)), FX["643"]), "646": ("back", 1.90, dict(S=.090, C=.075, F=.075), FOOT["top"], (.118, (.088, .188)), FX["643"])}
CLAWS |= {n+"-F": CLAWS[n] for n in ("641", "642")}; RIBS |= {n+"-F": (*RIBS[n][:5], FX.get(n+"-F", [])) for n in ("641", "642")}
# tubes: straight from the lower end to the upper, inside the corner of side and front
TL = 1.609                                                                                         # from the collar on the upper rib down past the lower rib; the tops' lower end stops level with the skins
def tubeline(k):
    pt = lambda a: tuple(p-.034*q for p, q in zip(at(k, "C", a, 1), (.383, .924, 0))); a, b = {"low": (pt(-2.232), pt(-.53)), "back": (pt(.302), pt(2.017)), "front": (pt(.302), pt(.95))}[k]
    return a, kit._unit([q-p for p, q in zip(a, b)])
def tube(k):
    """The tube's lower end and its line: its flared collar stands on the upper rib."""
    a, d = tubeline(k); n = ({"low": -.546}.get(k, 1.904)+.0013-a[2])/d[2]-TL+.004; return tuple(p+n*q for p, q in zip(a, d)), d
TUBE = [rod((0, 0, 0), UP, TL, .010, .008, m=16), rod((0, 0, TL-.004), UP, .004, .014, .008, m=16)]
def tubeT(k, p=1, q=1):
    a, d = tube(k); e = kit._unit(kit._cross((0, 1, 0), d)); return cat((diag(p, q), O), (tuple(zip(e, kit._cross(d, e), d)), a))
def tubehole(k): a, d = tube(k); return both([rod(tuple(p-.05*q for p, q in zip(a, d)), d, TL+.1, .0103, m=16)])
HALF = {"a": ("low", 1, "low"), "b": ("low", -1, "low"), "c": ("front", 1, "top"), "d": ("back", -1, "top")}
NAME = {"a": "front", "b": "back", "c": "front", "d": "back"}
def claw(T): return T
CLAW = [box(-.022, .030, -.030, .030, *z) for z in ((.0156, .027), (-.027, -.0156))]+[box(.001, .030, -.030, .030, *z) for z in ((.0043, .016), (-.016, -.0043))]
SMALL = [box(-.014, .030, -.021, .021, *z) for z in ((.0156, .027), (-.027, -.0156))]+[box(.001, .030, -.021, .021, *z) for z in ((.0043, .016), (-.016, -.0043))]      # shorter lips: the outer quarter has only 14 mm of room in front while it lets go of the rings
u_ = math.sqrt(.5)
def clawT(n, a, p, q): c = CLAWS[n]; return cat((diag(p, q), O), (((u_, -u_, 0), (u_, u_, 0), (0, 0, 1)), (*c, a)))
KEYHOLE = [box(-.0225, -.009, -.0027, .0027, -.0079, .0079), rod((-.0225, 0, 0), (1, 0, 0), .005, .0082, m=16)]     # in a stud's lug: an upright slot for its cross bar, and behind it a round pocket where the bar turns flat
def tubeear():
    """The front top leans out, its tube doesn't: from the top rib an arm reaches back to each tube, clear of the topframe's rim."""
    a, d = tube("front"); x, y = (p+(1.90-a[2])/d[2]*q for p, q in zip(a[:2], d[:2])); return both([prism([(x+p, y+q) for p, q in ((-.018, -.0046), (-.0046, -.018), (.018, -.018), (.022, .12), (-.022, .12))], "z", 1.896, 1.904)])
def frame_of(h, page, numbers, names):
    k, q, r = HALF[h]; tag = "@"+h
    for n, nm in zip(numbers, names):
        rk, a, deep, foot, tab, fx = RIBS[n]; cut = tubehole(k)+[c for s in (1, -1) for c in kit._put([rod((-.045, .045, tab[0]), (1, 0, 0), .012, .0042, m=10)], cat((diag(s, 1), O), foot))]
        cut += [c for f, v in fx for c in (both if f != "F" else list)([kit._put(rod((-.02, 0, 0), (1, 0, 0), .02, .0032 if n == "641" else .0043, m=10), spot(rk, f, a, v))]+([] if n == "641" else [kit._put(g, spot(rk, f, a, v)) for g in KEYHOLE]))]
        have = next((p for p in P if p.pn == "BP-"+n), None)
        add("BP-"+n+("@"+h if have else ""), nm, page, rib(rk, a, deep, CLAWS[n], foot, tab, fx)+(tubeear() if n == "644" else []), "Gives the shell its shape and carries it on the ring", "Tubes through its corners, a screw into each seam piece", "Stands on edge in the trestles", cut=cut, way=[(0, .30, 0)], carry="two-hand", made="aluminium", Ts=[(diag(1, q), O)], apart=(0, .25, 0))
    add("BP-637"+tag, "Claw", page, CLAW, "Grips over the ring as the shell goes on; two of them make a V, so the shell centres itself", "Tapped onto the rib's edge; the ring only ever pushes it tighter", "Grips the rib", way=[(-.09, 0, 0)], mat="steel", made="bronze", tool="mallet", Ts=[clawT(n, RIBS[n][1], p, q) for n in numbers for p in (1, -1)], apart=(-.16, 0, 0))
    lean = add("BP-638"+tag, "Long tube", page, TUBE, "Ties the ribs together behind the armour's edge", "Pressed through both ribs"+(" into the bottom lip" if k == "low" else ""), "Its flared end rests on the upper rib", way=[(0, 0, .30)], mat="steel", made="aluminium", tool="mallet", Ts=[tubeT(k, p, q) for p in (1, -1)], apart=(0, 0, .45)); return lean
def quarter(page):
    """The two lower front quarters' ribs, claws and tubes."""
    for n, nm in (("641-F", "Quarter rib, upper"), ("642-F", "Quarter rib, lower")):
        rk, a, deep, foot, tab, fx = RIBS[n]; cut = tubehole("low")+kit._put([rod((-.045, .045, tab[0]), (1, 0, 0), .012, .0042, m=10)], foot)+[kit._put(rod((-.02, 0, 0), (1, 0, 0), .02, .0032, m=10), spot(rk, f, a, v)) for f, v in fx]+[midhole(a, .013, .0415)]
        add("BP-"+n, nm, page, rib(rk, a, deep, CLAWS[n], foot, tab, fx, True), "Gives the quarter its shape and carries it on the ring", "The tube through its corner, a screw into the middle strip and one into the seam piece", "Its end plate stands on the ledge of the strip's lug, its outer end on a trestle", cut=cut, way=[(0, .30, 0)], carry="two-hand", made="aluminium", Ts=SIDES, apart=(.12, .25, 0))
    add("H-08016@mid", "Screw M8×16", page, midscrew(0), "Holds a rib to the middle strip", "M8 thread in the strip's lug", "Its thread", way=[(.05, 0, 0)], mat="yellow", tool="torque wrench", carry="pocket", Ts=[cat(t, (I3, at("low", "F", a, .5))) for t in SIDES for a in (-.55, -1.75)], apart=(.10, 0, 0))
    add("BP-637-F", "Small claw", page, SMALL, "Grips over the ring as the quarter goes on; the two quarters' claws make a V, so the shell centres itself", "Tapped onto the rib's edge; the ring only ever pushes it tighter", "Grips the rib", way=[(-.09, 0, 0)], mat="steel", made="bronze", tool="mallet", Ts=[clawT(n, RIBS[n][1], p, 1) for n in ("641-F", "642-F") for p in (1, -1)], apart=(-.16, 0, 0))
    add("BP-638@a", "Long tube", page, TUBE, "Ties the ribs together behind the armour's edge", "Pressed through both ribs into the bottom lip", "Its flared end rests on the upper rib", way=[(0, 0, .30)], mat="steel", made="aluminium", tool="mallet", Ts=[tubeT("low", p, 1) for p in (1, -1)], apart=(0, 0, .45))
# the middle joint, along P 0 from the lip to the top: a groove strip on the +P quarter, a tongue strip on the other, a soft lining between
MZ = {"low": (-.728, 0), "up": (0, 1.128)}                                                             # its two lengths along the slope from the bend at A -1.55
def midrow(d0, d1, p0, p1, foot=0): return [onF(-1.55-b, d0, d1, p0, p1, MZ[z][0]+(foot if z == "low" else 0), MZ[z][1]) for z, b in (("low", .0001), ("up", -.0001))]
LUGS = [g for a in (-.55, -1.75) for g in (onF(a, .0265, .052, .030, .036, -.028, .022), onF(a, .0265, .052, .030, .0445, -.028, -.0222))]     # a lug for the rib's screw, with a ledge under the rib's end plate
def midhole(a, z, d, r=.0042): return kit._put(rod((-d, -.06, z), (0, 1, 0), .04, r, m=10), spot("low", "F", a, .5))
def midscrew(up):
    """Along P from the quarter's own side: head on the plate, thread in the strip. Written from the flat's middle at the rib's height."""
    R, _ = spot("low", "F", -.55, .5); d, z = (.0200, 0) if up else (.0415, .013); return kit._put([rod((-d, -TAB[1], z), (0, 1, 0), .016, .004, m=12), rod((-d, -TAB[1], z), (0, -1, 0), .008, .006, m=12)], (R, O))
ENDZ = .052                                                                                            # the strips' solid foot, where the lip is screwed on
FOOTS = onF(-1.55, .013, .027, .002, .036, MZ["low"][0], MZ["low"][0]+ENDZ)
LIPA = at("low", "F", -1.55, .5)[2]+(MZ["low"][0]+.030)*spot("low", "F", -1.9, .5)[0][2][2]             # height of the lip's screw
def middle(page):
    holes = [midhole(a, .013, .0415, .0038) for a in (-.55, -1.75)]+[midhole(LIPA, 0, .0200, .0038)]
    g = midrow(.013, .016, .002, .036, ENDZ)+midrow(.024, .027, .002, .036, ENDZ)+midrow(.0155, .0245, .030, .036, ENDZ)
    add("BP-652-G", "Groove strip", page, g+[FOOTS]+LUGS, "The middle edge of one front quarter: its panels lie on it", "A screw into each rib and one into the lip", "Lies in the trestles", cut=holes, way=[(0, .30, 0)], made="aluminium", Ts=[SIDES[0]], apart=(.05, .10, 0))
    s = midrow(.016, .0175, .003, .030, ENDZ+.003)+midrow(.0225, .024, .003, .030, ENDZ+.003)+midrow(.017, .023, .028, .030, ENDZ+.003)
    add("BP-652-S", "Soft strip", page, s, "Lines the groove, so the joint can't rattle", "Its own grip in the groove", "Pushed in by thumb", way=[(-.06, 0, 0)], mat="rubber", made="rubber", Ts=[SIDES[0]], apart=(-.02, .10, 0))
    add("BP-652-T", "Tongue strip", page, midrow(.013, .027, .002, .036, ENDZ)+[FOOTS]+midrow(.0175, .0225, -.026, .0025, ENDZ+.006)+LUGS, "The other quarter's middle edge: its tongue goes into the groove, so the two quarters stay in line", "A screw into each rib and one into the lip", "In the groove", cut=holes, way=[(.12, 0, 0)], mat="steel", made="aluminium", Ts=[SIDES[1]], apart=(.08, .10, 0))
def feet(h, page):
    k, q, r = HALF[h]; Ts = [cat((diag(p, q), O), FOOT[r]) for p in (1, -1)]; hole = lambda z: rod((-.04, .045, z), (1, 0, 0), .04, .004, m=10)
    add("BP-639@"+h, "Seam foot", page, [box(-.034, -.026, .0006, .095, -.24, .24), rod((-.034, .07, 0), (1, 0, 0), .020, .018, m=20)], "Closes the end of the seam that has no hooks, and is the groove's floor", "One screw through a rib's tab", "Held on the tab by hand", cut=[hole(.118), hole(-.118), rod((-.05, .07, 0), (1, 0, 0), .05, .009, m=16)], way=[(.12, 0, 0)], mat="steel", made="aluminium", Ts=Ts, apart=(.20, 0, 0))
def seamscrews(h, page):
    k, q, r = HALF[h]; z = {"low": (RL-.04, .118), "top": (.04, .118)}[r]
    Ts = [cat((diag(p, q), O), cat(F, (I3, (0, .045, a)))) for p in (1, -1) for F, a in ((RAIL[r], z[0]), (FOOT[r], z[1]))]
    add("H-08016@"+h, "Screw M8×16", page, [rod((-.044, 0, 0), (1, 0, 0), .016, .004, m=12), rod((-.044, 0, 0), (-1, 0, 0), .008, .006, m=12)], "Holds a rib to the "+("latch rail and the seam foot" if q > 0 else "striker bar and the seam foot"), "M8 thread in the rail's plate or the foot", "Its thread", way=[(-.05, 0, 0)], mat="yellow", tool="torque wrench", carry="pocket", Ts=Ts, apart=(-.10, 0, 0))
def strikers(h, page):
    k, q, r = HALF[h]; Ts = [cat((diag(p, q), O), RAIL[r]) for p in (1, -1)]                             # written for +Q, so y here runs away from the seam
    hs = [rod((-.04, .033, z), (1, 0, 0), .04, .006, m=14) for z in HK]+[rod((-.04, .07, .476), (1, 0, 0), .04, .009, m=16)]+[rod((-.04, .045, z), (1, 0, 0), .04, .004, m=10) for z in (.04, RL-.04)]
    add("BP-640@"+h, "Striker bar", page, [box(*PO, SEAM, .095, 0, RL), box(*PI, -.0075, .095, 0, RL), box(-.029, -.015, .088, .095, 0, RL)], "Carries four strikers; its tongue closes the seam behind the hooks", "One screw through a rib's tab", "Held on the tab by hand", cut=hs, way=[(0, .20, 0)], mat="steel", made="aluminium", Ts=Ts, apart=(.10, .12, 0))
    add("D-12024@"+h, "Dowel 12×24", page, [rod((-.034, .033, 0), (1, 0, 0), .024, .006, m=16)], "A striker: a hook pulls on it", "Pressed through both walls of the bar", "Stands in its hole", way=[(-.06, 0, 0)], mat="yellow", made="hardened steel", tool="mallet", carry="pocket", Ts=[cat(t, (I3, (0, 0, z))) for t in Ts for z in HK], apart=(.03, .12, 0))

# strips that hold the lower skins at their ends, and the skins
FACS = [("S", 1), ("C", 1), ("F", 1)]
MID = .003                                                                                         # half the panel line down the middle of the lower front
def strip(k, a0, a1, n0, n1, seam=SEAM, half=False, on="SCF"):
    out = []
    for f in on:
        q = facet(k, f, a0, a1, .5 if half and f == "F" else 0); q = [(p[0], max(p[1], seam), p[2]) for p in q] if f == "S" else q; m = .42*n0 if n0 > .005 else 0; g = poly(q, n0, n1, [0, m, 0, 0 if f == "S" else MID if half and f == "F" else m]); out += [g] if f == "F" or half else both([g])
    return out
def lip(half=False):
    put = (lambda q: list(q)) if half else both
    return strip("low", -2.2935, -2.280, .0005, .0042, half=half)+strip("low", -2.2935, -2.280, .0088, .013, half=half)+strip("low", -2.2935, -2.2885, .001, .012, half=half)+put([rod(tuple(p-.012*d for p, d in zip(*tubeline("low"))), tube("low")[1], math.dist(tube("low")[0], tubeline("low")[0])+.040, .015, m=18)])+[bridge(1)]+([onF(LIPA, .0096, .027, *TAB, -.0445, .012)] if half else [bridge(-1)])
def bridge(s):
    a = tubeline("low")[0]; b = at("low", "C", -2.283, 1); return kit._put(kit.bar((a[0], a[1], -2.250), (b[0]-.383*.021, b[1]-.924*.021, -2.285), .022, .008), (diag(s, 1), O))
def bend(k, a, half=False): return [g for a0, a1, n0, n1, s in ((-.014, 0, .0005, .0034, SEAM), (0, .014, .0005, .0034, SEAM), (-.013, 0, .0090, .0125, .14), (0, .013, .0090, .0125, .14), (-.0012, .0012, .001, .012, SEAM)) for g in strip(k, a+a0, a+a1, n0, n1, s, half)]
SCOOP = .52                                                                                         # the lower front's side panel is cut to this radius round the axle, so it can go in under the round waist disc, which hides it
def scooped(a0, a1):
    """The upper side panel of a front quarter, its top edge an arc round the axle."""
    return formed("low", "S", a0, a1, WHOLE(rows(*HIGH, l=SM, c=.018)),
                  edge=FR(-1.49, -.612, "hi"), scoop=True)
PG = {}
def panel(n, nm, k, fac, a0, a1, h, hole=None, Ts=None, shapes=None, **kw):
    """h: the halves that use it."""
    for i, g in enumerate(h):
        if g == "a" and fac == "F": Ts = SIDES
        q = HALF[g][1]; t = Ts or ([(diag(p, q), O) for p in ((1,) if fac == "F" else (1, -1))]); page = SKINS[g]; o = [sum(c)/4 for c in zip(*facet(k, fac, a0, a1))]; nrm = tuple(r[0] for r in spot(k, fac, (a0+a1)/2, .5)[0])
        up = tuple(r[2] for r in spot(k, fac, (a0+a1)/2, .5)[0]); l = -.016 if (n in ("658", "659")) else .016 if g in "ab" or n in ("660-R", "660-L", "661") else 0; slide = [tuple(.16*c+l*u for c, u in zip(nrm, up))]+([tuple(l*u for u in up)] if l else [])
        cut = []
        for rk, a, fx, r in ((RIBS[m][0], RIBS[m][1], RIBS[m][5], .0066 if g in "ab" else .0092) for m in {"a": ("641-F",), "b": ("641",), "c": ("643", "644"), "d": ("645", "646")}[g]):
            if a0 < a < a1: cut += [kit._put(rod((-.02, 0, 0), (1, 0, 0), .02, r, m=12), spot(rk, f, a, v)) for f, v in fx if f == fac]
        if fac == "S": cut += [rod((.5, .07, a), (1, 0, 0), .5, .0095, m=16) for a in (-1.05, -1.85) if a0 < a < a1]
        low = g in "ab"; upper = low and a0 > -1.6
        joint = "Its lower edge in the bend strip's groove, two flat screws into the upper rib" if upper else "Trapped between the bottom lip's groove and the bend strip's" if low else "Quarter-turn studs into the ribs"
        page = "a4" if page == "a3" and upper else page
        p = add("BP-"+n+("@"+g if i else ""), nm, page, shapes or FORMS[n](), "Armour", joint, ("Its lower edge in the groove, a hand against it" if upper else "Stands in the groove; it leans out, and the two lips, 8 mm deep, keep it from falling") if low else "Held on by hand", cut=cut, way=slide, mat="ivory", made="composite", Ts=t, apart=tuple(c*d for c, d in zip(nrm, (.45,)*3)), **kw); PG[n] = p; p.plain = skin(k, fac, a0, a1) if hole else None
SKINS = {"a": "a3", "b": "b2", "c": "c2", "d": "d2"}
GRIP = (.024, .067); SLOT = (.45, .080)
def fasten(h):
    """The screws or studs that hold the skins of one half."""
    k, q, r = HALF[h]; Ts = []
    for n in {"a": ("641-F",), "b": ("641",), "c": ("643", "644"), "d": ("645", "646")}[h]:
        rk, a, *_, fx = RIBS[n]; Ts += [cat((diag(p, q), O), spot(rk, f, a, v)) for f, v in fx for p in ((1, -1) if f != "F" or h == "a" else (1,))]
    if h in "ab": add("BP-668@"+h, "Flat screw M6×12", "a4" if h == "a" else SKINS[h], cone(-.0045, -1, 0, 0), "Holds an armour panel; its head lies flush", "M6 thread in a lug of the rib", "Its thread", way=[XO(.10)], mat="yellow", tool="torque wrench", carry="pocket", Ts=Ts, apart=XO(.62))
    else: add("BP-669"+("@d" if h == "d" else ""), "Quarter-turn stud", SKINS[h], [rod((-.0045, 0, 0), (-1, 0, 0), .004, .009, m=16), rod((-.0085, 0, 0), (-1, 0, 0), .0125, .004, m=12), box(-.0209, -.0179, -.0075, .0075, -.0025, .0025)], "Holds an armour panel, and lets it off in a second", "Its cross bar goes through a slot in the rib's lug; a push and a quarter turn, and it lies behind the lug", "Its spring", way=[XO(.10)], mat="yellow", carry="pocket", Ts=Ts, apart=XO(.62))
def insert(h, a):
    R, o = spot("low" if h == "b" else "back", "F", a, .5); H, W = SLOT; n = "BP-664"+("@d" if h == "d" else ""); t = grown(cutcorners([(-W, -H), (W, -H), (W, H), (-W, H)], .036), .001)
    s = [prism(grown(t, .004), "x", -.030, -.026)]+ring(t, .005, -.030, -.005)+ring(grown(t, -.012), .013, -.013, -.0096)          # a tray with cut corners, its rim behind the panel
    s += [prism([(-.027, z+.011), (-.027, z+.017), (-.009, z-.009), (-.009, z-.015)], "y", -W+.005, W-.005) for z in (.075*i for i in range(-5, 6))]      # eleven louvres that shed water
    add(n, "Slot tray", SKINS[h], s, "The dark slot in the back; heat from inside leaves between its louvres", "Snaps through the panel's window, its rim behind", "Its own snap edges", way=[XO(-.10)], mat="dark", made="composite", Ts=[cat((diag(1, -1), O), (R, o))], apart=XO(.80))
def build():
    rail(*RAILS[0])
    middle("am"); quarter("a1")
    rail(*RAILS[1]); feet("a", "a2"); seamscrews("a", "a2")
    def lipbend(h, pl, pb):
        q = HALF[h][1]; f = h == "a"; t = "-F" if f else ""; Ts = SIDES if f else [(diag(1, q), O)]; put = list if f else both; nm = "Quarter " if f else ""
        add("BP-647"+t, nm+"bottom lip" if f else "Bottom lip", pl, lip(f), "Holds the lower ends of the skins; two sleeves stand up from it for the tubes; the bell's mouth sits inside it" if not f else "Holds the lower ends of the skins; a sleeve stands up from it for the tube; the bell's mouth sits inside it", "Pressed onto its tube, a screw into the middle strip" if f else "Pressed onto both tubes; the sleeves open like funnels, since the tubes lean apart", "Pushed on by hand", cut=put([rod(tube("low")[0], tube("low")[1], .009, .0101, m=16), rod(tuple(p+.008*q for p, q in zip(*tube("low"))), tube("low")[1], .022, .0101, r2=.0136, m=16), rod(tubeline("low")[0], tube("low")[1], .12, .008, m=16)])+([midhole(LIPA, 0, .0200)] if f else []), way=[(0, 0, -.12)], mat="dark", made="aluminium", carry="two-hand", tool="mallet", Ts=Ts, apart=(0, 0, -.35))
        if f: add("H-08016@lip", "Screw M8×16", pl, midscrew(1), "Holds the lip to the middle strip", "M8 thread in the strip's foot", "Its thread", way=[(.05, 0, 0)], mat="yellow", tool="torque wrench", carry="pocket", Ts=[cat(t, (I3, at("low", "F", LIPA, .5))) for t in SIDES], apart=(.10, 0, 0))
        return lambda: add("BP-648"+t, nm+"bend strip" if f else "Bend strip", pb, bend("low", -1.55, f), "Joins the lower row of skins to the upper one where the armour bends", "Trapped between the two rows of skins", "Pushed down over five edges", cut=[] if f else [kit._put(box(-.0135, -.0088, -.094, .094, .0016, .02), spot("low", "F", -1.5499, .5))], way=[(0, .30, .016), (0, 0, .016)], mat="dark", made="aluminium", Ts=Ts, apart=(0, .72, 0))
    def low(h):
        t = lipbend(h, "a2" if h == "a" else "b2", SKINS[h]); return t
    b = low("a")
    # lower skins, front half first
    for h in "ab":
        if h == "b":
            frame_front = [p for p in P]
            order_b()
            b = low("b")
        one = lambda n, nm, f, a0, a1, hole=None, shapes=None: panel_one(h, n, nm, "low", f, a0, a1, hole, None, shapes)
        one("654", "Lower side panel", "S", -2.2915, -1.5525); one("655", "Lower corner panel", "C", -2.2915, -1.5525); one(*(("656-F", "Quarter end panel") if h == "a" else ("656", "Lower end panel")), "F", -2.2915, -1.5525); b()
        one("650", "Side panel", "S", -1.5475, -.4215) if h == "b" else one("650-F", "Scooped side panel", "S", -1.5475, -.4215, None, scooped(-1.5475, -.4215)); one("651", "Corner panel", "C", -1.5475, -.4215, (-1.0, *GRIP)); one("652", "Front panel", "F", -1.5475, -.4215) if h == "a" else one("653", "Slotted back panel", "F", -1.5475, -.4215, (-1.08, SLOT[0], SLOT[1]))
        if h == "b": insert("b", -1.08)
        fasten(h)
    rail(*RAILS[2]); rail(*RAILS[3])
    frame_of("c", "c1", ("643", "644"), ("Front rib, bottom", "Front rib, top")); feet("c", "c1"); seamscrews("c", "c1")
    add("BP-649", "Top bend strip", "c1", topbend(), "Joins two rows of skins where the top's front leans out", "Trapped between the two rows of skins", "Its two clips snap round the tubes", cut=clipcut(), way=[(0, .30, 0)], mat="dark", made="aluminium", Ts=[(diag(1, 1), O)], apart=(0, .62, 0))
    f = lambda n, nm, k, fac, a0, a1, h, hole=None, **kw: panel_one(h, n, nm, k, fac, a0, a1, hole, **kw)
    f("657", "Top side panel", "back", "S", .3015, 2.0185, "c"); f("658", "Top foot corner", "front", "C", .3015, .9475, "c", (.74, *GRIP)); f("659", "Top foot panel", "front", "F", .3015, .9475, "c")
    B1, B2, T1, T2 = (at("front", "C", a, v) for a, v in ((.9525, 0), (.9525, 1), (2.02, 0), (2.02, 1))); cr = [poly([B1, B2, T1], *SK, [.0035, 0, GAP]), poly([B2, T2, T1], *SK, [GAP, SK[0]*turnin("front", 2.02, FOLD[2.02])("C"), 0]), returned("front", "C", 2.02, FOLD[2.02], SK[0]*turnin("front", 2.02, FOLD[2.02])("C"))]
    for s, l in ((1, "R"), (-1, "L")): panel_one("c", "660-"+l, "Creased corner, "+("right" if s > 0 else "left"), "front", "C", .9525, 2.0185, None, shapes=cr, Ts=[(diag(s, 1), O)])
    f("661", "Top front panel", "front", "F", .9525, 2.0185, "c"); fasten("c")
    strikers("d", "d1"); frame_of("d", "d1", ("645", "646"), ("Back rib, bottom", "Back rib, top")); feet("d", "d1"); seamscrews("d", "d1")
    f("657", "Top side panel", "back", "S", .3015, 2.0185, "d"); f("662", "Top back corner", "back", "C", .3015, 2.0185, "d", (1.20, *GRIP)); f("663", "Slotted top panel", "back", "F", .3015, 2.0185, "d", (1.16, SLOT[0], SLOT[1])); insert("d", 1.16); fasten("d")
    edges()
def topbend():
    out = []
    for lo, hi, n0, n1 in ((-.014, 0, .0005, .0034), (0, .014, .0005, .0034), (-.013, 0, .0096, .0125), (0, .013, .0096, .0125), (-.0012, .0012, .001, .012)):
        for f in "CF":
            k = "front" if f == "F" or hi <= .0012 else "front"; q = facet(k, f, .95+lo, .95+hi); m = .42*n0 if n0 > .005 else .0052 if n1 > .005 else 0; g = poly([q[1], q[0], q[3], q[2]] if hi > .0012 else q, n0, n1, [0, m, 0, m]); out += [g] if f == "F" else both([g])
    x, y, _ = CLIP; return out+both([box(x-.0135, x+.0125, y-.008, at("front", "F", .95, .5)[1]-.0105, .940, .960)])
CLIP = (lambda a, d: tuple(p+(.95-a[2])/d[2]*q for p, q in zip(a, d)))(*tube("front"))                 # where the top bend strip's clip snaps round a tube
def clipcut(): x, y, z = CLIP; d = tube("front")[1]; return both([rod(tuple(p-.03*q for p, q in zip(CLIP, d)), d, .06, .0102, m=16), box(x-.0088, x+.0088, y-.02, y, .93, .97)])
M, SM = .042, .132                                                                                 # a bay's distance from a panel line, and from the seam, where the latch rail lies behind the side panels
def rows(*zs, l=M, r=M, c=.030): return [("bay", a, b, l, r, c) for a, b in zs]
WHOLE = lambda b: [(("lo", 0), ("hi", 0), b)]
def slotted(a, zs): w = SLOT[1]; return [(("lo", 0), ("mid", -w-RIM-.026), rows(*zs, r=0)), (("mid", -w-RIM-.026), ("mid", w+RIM+.026), [("slot", a-SLOT[0], a+SLOT[0], RIM+.026, RIM+.026, .036)]), (("mid", w+RIM+.026), ("hi", 0), rows(*zs, l=0))]
LOW, HIGH = [(-2.225, -1.80)], [(-1.490, -1.045), (-.955, -.612)]
TOPS = [(.560, 1.155), (1.245, 1.840)]
def cupped(a, zs): b, t = rows(*zs); return [b, ("cup", a-GRIP[0], a+GRIP[0], 0, 0, 0), t]
FR = lambda a, b, *w: [((s, .0145), a, b) for s in w]
FORMS = {"654": lambda: formed("low", "S", -2.2915, -1.5525, WHOLE(rows(*LOW, l=.104, c=.018)), edge=FR(-2.225, -1.80, "hi")),
         "655": lambda: formed("low", "C", -2.2915, -1.5525, WHOLE(rows(*LOW)), edge=FR(-2.225, -1.80, "lo", "hi")),
         "656": lambda: formed("low", "F", -2.2915, -1.5525, WHOLE(rows(*LOW)), edge=FR(-2.075, -1.80, "lo", "hi")),
         "656-F": lambda: formed("low", "F", -2.2915, -1.5525, WHOLE(rows(*LOW, l=.054)), .5, FR(-2.075, -1.80, "hi")),
         "650": lambda: formed("low", "S", -1.5475, -.42, WHOLE(rows(*HIGH, l=SM, c=.018)), edge=FR(-1.49, -.612, "hi")),
         "651": lambda: formed("low", "C", -1.5475, -.42, WHOLE(cupped(-1.0, HIGH)), edge=FR(-1.49, -.612, "lo", "hi")),
         "652": lambda: formed("low", "F", -1.5475, -.42, WHOLE(rows(*HIGH, l=.054)), .5, FR(-1.49, -.612, "hi")),
         "653": lambda: formed("low", "F", -1.5475, -.42, slotted(-1.08, HIGH), edge=FR(-1.49, -.612, "lo", "hi")),
         "657": lambda: formed("back", "S", .30, 2.02, WHOLE(rows(*TOPS, l=SM, c=.018)), edge=FR(.56, 1.84, "hi")),
         "662": lambda: formed("back", "C", .30, 2.02, WHOLE(cupped(1.20, TOPS)), edge=FR(.56, 1.84, "lo", "hi")),
         "663": lambda: formed("back", "F", .30, 2.02, slotted(1.16, TOPS), edge=FR(.56, 1.84, "lo", "hi")),
         "658": lambda: formed("front", "C", .30, .9475, WHOLE(cupped(.74, [(.555, .690), (.790, .905)])), edge=FR(.555, .905, "lo", "hi")),
         "659": lambda: formed("front", "F", .30, .9475, WHOLE(rows((.555, .905))), edge=FR(.555, .905, "lo", "hi")),
         "661": lambda: formed("front", "F", .9525, 2.02, WHOLE(rows((1.005, 1.840), c=.060)), edge=FR(1.005, 1.84, "lo", "hi"))}
def panel_one(h, n, nm, k, fac, a0, a1, hole=None, Ts=None, shapes=None):
    had = any(p.pn == "BP-"+n for p in P); panel(n, nm, k, fac, a0, a1, h, hole, Ts, shapes)
    if had: P[-1].pn += "@"+h; [setattr(z, "key", P[-1].pn) for z in P[-1].placed]
def order_b():
    strikers("b", "b1"); frame_of("b", "b1", ("641", "642"), ("Lower shell's upper rib", "Lower shell's lower rib")); feet("b", "b1"); seamscrews("b", "b1")
def edges():
    LT, LB, TT, TB = (FOLD[-.42], FOLD[-.42]+.012), (-2.2998, -2.2940), (FOLD[2.02], FOLD[2.02]+.012), (FOLD[.30]-.012, FOLD[.30])
    for n, nm, k, (a0, a1), on, Ts in (("-F", "Quarter top seal", "low", LT, "CF", SIDES), ("-FB", "Quarter bottom seal", "low", LB, "SCF", SIDES), ("", "Lower back top seal", "low", LT, "SCF", [(diag(1, -1), O)]), ("-B", "Lower back bottom seal", "low", LB, "SCF", [(diag(1, -1), O)]),
                                       ("-T", "Neck seal", "back", TT, "SCF", [(diag(1, 1), O), (diag(1, -1), O)]), ("-TF", "Top front lower seal", "front", TB, "SCF", [(diag(1, 1), O)]), ("-TB", "Top back lower seal", "back", TB, "SCF", [(diag(1, -1), O)])):
        up = 1 if a0 in (LT[0], TT[0]) else -1; add("BP-665"+n, nm, "e", strip(k, a0, a1, .0008, .012 if a0 < -2 else .006, half=n[:2] == "-F", on=on), "Soft edge against the next part; cut to length from one roll", "Its groove pushed over the skins' ends", "Grips by itself", way=[(0, 0, .06*up)], mat="rubber", made="rubber", Ts=Ts, apart=(0, 0, .30 if up > 0 else -.55))
    Ts = [cat((diag(p, HALF[h][1]), O), spot(k, "C", a, .5)) for h, k, a in (("a", "low", -1.0), ("b", "low", -1.0), ("c", "front", .74), ("d", "back", 1.20)) for p in (1, -1)]; H, W = GRIP[0]-.001, GRIP[1]-.001
    add("BP-666", "Grip cup", "e", [box(-.045, -.041, -W, W, -H, H)]+[box(-.045, -.0045, *b) for b in ((-W, -W+.004, -H, H), (W-.004, W, -H, H), (-W, W, -H, -H+.004), (-W, W, H-.004, H))], "A hand hold on each side, flush with the armour", "Snaps into the corner panel's window", "Its own snap edges", way=[XO(.10)], mat="dark", made="rubber", Ts=Ts, apart=XO(.75))
    sp = [(1, q, a) for q in (1, -1) for a in (-1.05, -1.85)]
    def stud(a):
        tip = {-1.05: .875, -1.85: .765}[a]; base = {-1.05: .814, -1.85: .702}[a]; return (I3, (tip, .07, a))
    s = [rod((-.008, 0, 0), (1, 0, 0), .008, .015, m=20), rod((-.0605, 0, 0), (1, 0, 0), .0525, .009, m=16)]
    add("BP-667", "Fin stud", "e", s, "The fin hangs on four of them", "Thread through the side panel into both walls of the rail or striker bar, or into the seam foot's boss", "Its thread", way=[XO(.10)], mat="yellow", tool="torque wrench", Ts=[cat((diag(1, q), O), stud(a)) for _, q, a in sp], apart=XO(.45))
build()
kit.HANDED_ALSO |= {"BP-648-F", "BP-651", "BP-654", "BP-665-FB"}                                                   # a bend that isn't the same above and below, and panels with a finished outside: right and left differ by a few millimetres and their holes

pages = [
    Page("r1", "Hooks on pins", "drop onto pins", "bench", "Put the four hooks on their pins first.", "Four pins, four hooks. Flick one: it swings freely. The top one is ochre and has a crank."),
    Page("r2", "Springs and lock bar", "hook in springs, screws", "bench", "Close the first latch rail first.", "Now each hook jumps open or shut and won't stay between. The bar's fork takes the crank; the second plate closes the rail."),
    Page("r3", "Thumb test", "thumb", "bench", "Test the first latch rail with your thumb first.", "Run a thumb up the rail: clack, clack, clack, and the ochre hook pulls the bar down with a thud. Now none will open. Pull the ochre one back and all four are free.", kind="test", extra=25),
    Page("am", "Tongue and groove", "slide together", "trestles", "Slide the tongue strip into the groove strip first.", "The lower front comes in two quarters. Their middle edges are two strips: line the groove, slide the tongue in and out once. No screw, and no rattle."),
    Page("a1", "Ribs and claws", "bolts, mallet", "trestles", "Tap the claws and tubes into the lower front ribs first.", "Two bent ribs on each side, a screw into the middle strip, a claw tapped on each, then a long tube driven through: two skeletons, one the other's mirror image."),
    Page("r4", "Second rail", "stack the rail", "bench", "Build the second latch rail first.", "The same rail stacked as its mirror image, on one page, pieces in order on the tray."),
    Page("a2", "Rails in", "bolts from inside", "trestles", "Screw both latch rails to the lower front ribs first.", "A rail down each outer edge, a plain foot under it, a lip over each tube's end and one screw through it into the middle strip.", waits=["a1", "r4"]),
    Page("a3", "Lower front, bottom row", "stand in grooves", "trestles", "Stand the bottom row of lower front panels in the lip first.", "Three flats stand in each lip; a strip goes over their tops and holds them.", waits=["a2"]),
    Page("a4", "Lower front, top row", "hold on, flat screws", "trestles", "Screw on the top row of lower front panels first.", "Three more on each side stand in the strip. The side ones have a round bite out of the top, for the waist disc. Twelve screws, then the two quarters slide apart."),
    Page("b1", "Lower back frame", "press and drive", "trestles", "Finish the lower back frame first.", "Almost the same skeleton without help, but in one piece from side to side. In place of rails it gets bars with four strikers each."),
    Page("r5", "Third rail", "stack the rail", "bench", "Build the third latch rail first.", "For the top: the same rail once more. Or take it finished from the store.", waits=["r4"]),
    Page("b2", "Lower back skin", "stand in grooves, snap, screws", "trestles", "Finish the lower back skin first.", "The same ten flats but one, which has a window: the dark slot tray snaps into it.", waits=["b1"]),
    Page("r6", "Fourth rail", "stack the rail", "bench", "Build the fourth latch rail first.", "The last rail, or the finished one from the store.", waits=["r5"]),
    Page("c1", "Top front frame", "mallet, bolts from inside", "trestles", "Finish the top front frame first.", "Two new ribs, the upper one deeper: this side leans out. Claws, tubes, rails and feet as before.", waits=["r5", "r6"]),
    Page("c2", "Top front skin", "quarter turn", "trestles", "Finish the top front skin first.", "Eight flats, two of them creased. Each stud goes in with a push and a quarter turn.", waits=["c1"]),
    Page("d1", "Top back frame", "press and drive", "trestles", "Finish the top back frame first.", "Two ribs, two striker bars, eight strikers."),
    Page("d2", "Top back skin", "hold on, quarter turn, snap", "trestles", "Finish the top back skin first.", "Only five flats, each as tall as you; the second slot tray."),
    Page("e", "Edges and studs", "push on, screw in", "trestles", "Fit the edge seals, grip cups and fin studs first.", "Black edges, a hand hold in every corner, and four yellow studs for the fin on the outer side.", waits=["a4", "b2", "c2", "d2"])]
ORDER = {p.id: i for i, p in enumerate(pages)}; P.sort(key=lambda p: ORDER[p.page])
def short(p): return kit.short(p.pn)
FITS = [("BP-638", "BP-647", "press fit"), ]
def allfits():
    out = []
    pns = [p.pn for p in P]; pair = lambda a, b, why: out.extend((x, y, why) for x in pns for y in pns if kit.short(x) == a and kit.short(y) == b)
    pair("BP-667", "BP-631", "the stud's thread, set at the armour's slope"); pair("BP-667", "BP-640", "the stud's thread, set at the armour's slope"); pair("BP-667", "BP-639", "the stud's thread, set at the armour's slope")
    return out
SUB = Sub("shells", "Armour shells and latch rails, one booster", (631, 669), (-.925, .925, -.812, .812, -2.301, 2.09), pages, P, fits=allfits(), view=(35, 14), units=2,
          borne=[p.pn for p in P if kit.short(p.pn) in ("BP-638", "BP-654", "BP-655")])      # BP-638 hangs by its collar in a slanting hole, so its middle isn't over the collar; the holes of two ribs stop it tipping, and seats() checks every collar all round.
          # BP-654 and BP-655 stand in a groove and lean out over its edge, like a plank in a slot: the slot's two sides hold them, not their weight. seats() checks floor at both ends and that the lips stop each one within 5 degrees
def for_kit():
    """The same thing with BP-631@2 spelt BP-631-X2: the kit takes '@' only on shared hardware. Nothing is left out or loosened."""
    ren = lambda n: n.replace("-L@", "-L").replace("-R@", "-R").replace("@", "-X" if n.startswith("BP") else "@").upper().replace("-X", "-X") if n.startswith("BP") and "@" in n else n
    s = copy.copy(SUB); s.pieces = []
    for p in SUB.pieces:
        q = copy.copy(p); q.pn = ren(p.pn); q.placed = [copy.copy(z) for z in p.placed]
        for z in q.placed: z.piece, z.key = q, q.pn
        s.pieces.append(q)
    s.fits = [(ren(a), ren(b), w) for a, b, w in SUB.fits]; s.borne = {ren(n) for n in SUB.borne}; return s

# --- extra checks and the hand sums -----------------------------------------------------------------------------------
OF = {"a": ("am", "a1", "a2", "a3", "a4", "r1", "r2", "r4"), "b": ("b1", "b2"), "c": ("c1", "c2", "r5", "r6"), "d": ("d1", "d2")}
def half_of(z):
    """Which shell a placed piece belongs to."""
    for h, g in OF.items():
        if z.piece.page in g: return h
    low = (z.lo[2]+z.hi[2])/2 < 0; front = z.lo[1]+z.hi[1] > 0; return ("a" if front else "b") if low else ("c" if front else "d")
def shell_kilos():
    out = dict.fromkeys("abcd", 0)
    for p in P:
        w = kit.weight(p, 12000)
        for z in p.placed: h = half_of(z); out[h] += w; out["aR" if z.lo[0]+z.hi[0] > 0 else "aL"] = out.get("aR" if z.lo[0]+z.hi[0] > 0 else "aL", 0)+w*(h == "a")
    return out
def outline():
    """No corner of any piece may stand out of the armour's outline, taken level by level. The studs may, as agreed."""
    bad = {}; worst = 9
    for p in P:
        if p.pn == "BP-667": continue
        for z in p.placed:
            for f in z.faces():
                for v in f[0]:
                    k = "low" if v[2] < 0 else "front" if v[1] > 0 else "back"; t = OUT[k]
                    if not t[0][0]-.001 <= v[2] <= t[-1][0]+.001: bad[p.pn] = f"{p.pn} {p.name} ends at A {v[2]:.3f}"; continue
                    w, s, x, y = sec(k, v[2]); a, b = abs(v[0]), abs(v[1]); m = math.hypot(y-s, w-x); g = min(w-a, y-b, ((y-s)*(w-a)+(w-x)*(s-b))/m); worst = min(worst, g)
                    if g < -.0012: bad[p.pn] = f"{p.pn} {p.name} stands {-g*1000:.1f} mm out at {[round(c, 3) for c in v]}"
    return list(bad.values()), worst
def touching(q, b, down=UP, d=.004, n=1500):
    """Like kit.bears, but solid by solid, so a narrow seat on a long slanting piece is found."""
    import random
    rnd = random.Random(3); out = []; down = tuple(-c for c in down)
    B = lambda z: [([min(c) for c in zip(*V)], [max(c) for c in zip(*V)]) for a in z.piece.add for V in [[z.put(v) for f in a.faces for v in (f[1] if f[0] == "soft" else f)]]]
    for l1, h1 in B(q):
        for l2, h2 in B(b):
            lo, hi = [max(l1[i], l2[i]-d*down[i]) for i in range(3)], [min(h1[i], h2[i]-d*down[i]) for i in range(3)]
            if any(h <= l for l, h in zip(lo, hi)): continue
            out += [p for p in (tuple(rnd.uniform(l, h) for l, h in zip(lo, hi)) for _ in range(n)) if q.depth(p) > 0 and b.depth(tuple(c+d*e for c, e in zip(p, down))) > 0]
    return out
def caught(q, low, lips, deg):
    """True when a panel turned out by deg about its lower edge runs 0.3 mm into a lip."""
    a, b = max(((u, v) for u in low for v in low), key=lambda t: math.dist(*t)); e = kit._unit((b[0]-a[0], b[1]-a[1], 0)); o = [sum(v[i] for v in low)/len(low) for i in range(3)]
    if e[1]*o[0]-e[0]*o[1] < 0: e = tuple(-c for c in e)                                              # so that a right-hand turn about e takes the top outward
    g = q.moved(turned(o, e, deg)); out = sum((x+y)/2*n for x, y, n in zip(g.lo, g.hi, (e[1], -e[0])))-sum((x+y)/2*n for x, y, n in zip(q.lo, q.hi, (e[1], -e[0]))); t = kit.TOL
    if out < 0: g = q.moved(turned(o, e, -deg))
    kit.TOL = .0003
    try: return any(kit.meet(g, z, budget=3000) for z in lips)
    finally: kit.TOL = t
def seats():
    """Every copy: a tube's collar has rib under it all round; a lower panel's edge has the groove's floor under it near both ends, and the lips stop a panel of the bottom row before it leans out 5 degrees; a quarter rib's end plate has its ledge."""
    bad = []; find = lambda q, *n: [z for p in P if kit.short(p.pn) in n for z in p.placed if half_of(z) == half_of(q)]
    for p in P:
        n = kit.short(p.pn)
        for q in p.placed:
            if n == "BP-638":
                c = q.put((0, 0, TL)); on = [s for b in find(q, "BP-641", "BP-641-F", "BP-644", "BP-646") for s in touching(q, b) if s[2] > c[2]-.02]
                if len({(s[0] > c[0], s[1] > c[1]) for s in on}) < 4: bad.append(f"{p.pn} {p.name}: its collar isn't borne all round")
            elif n in ("BP-654", "BP-655", "BP-656", "BP-656-F", "BP-650", "BP-650-F", "BP-651", "BP-652", "BP-653"):
                on = [s for b in find(q, *(("BP-647", "BP-647-F") if n[:6] in ("BP-654", "BP-655", "BP-656") else ("BP-648", "BP-648-F"))) for s in touching(q, b)]; low = [v for f in q.faces() for v in f[0] if v[2] < q.lo[2]+.004]
                k = max((0, 1), key=lambda i: max(v[i] for v in low)-min(v[i] for v in low)); l, h = min(v[k] for v in low), max(v[k] for v in low)
                if not on or min(s[k] for s in on) > l+.15*(h-l) or max(s[k] for s in on) < h-.15*(h-l): bad.append(f"{p.pn} {p.name}: the groove's floor doesn't bear both ends of its edge")
                if n[:6] in ("BP-654", "BP-655", "BP-656") and not caught(q, low, find(q, "BP-647", "BP-647-F"), 5): bad.append(f"{p.pn} {p.name}: leans out more than 5 degrees before the lips stop it")
            elif n in ("BP-641-F", "BP-642-F"):
                if not any(abs(s[0]) < TAB[1] for b in find(q, "BP-652-G", "BP-652-T") for s in touching(q, b)): bad.append(f"{p.pn} {p.name}: no ledge under its end plate")
    return bad
def loc(shapes, *T, cut=()):
    p = Piece("BP-631", "x", "r1", shapes, "x", "x", "x", cut=cut); R, o = I3, O
    for t in T: R, o = cat(t, (R, o))
    return Placed(p, o, R)
def hook_at(i, deg): last = i == 3; return loc(HOOK+ear(last)+(YOKE if last else []), (I3, (0, 0, HK[i])), turned_about(HK[i], deg))
def bar_at(up): s, c = lockbar(); return loc(s, (I3, (0, 0, up)), cut=c)
def crank(deg): return NOSE*(math.tan(math.radians(deg-40))+math.tan(math.radians(40)))                    # how far the last hook's fork has lifted the bar
def latch():
    """The rail in its own axes: hooks swing past everything, the lock holds, an open hook stops the lock bar, the runner's keel throws each hook past half way and gets by."""
    bad = []; pins = [loc([pin(PY, HK[i], .005)]) for i in range(4)]; pil = [loc([dot(.112, z, .007)]) for z in PIL]; st = [loc([pin(STR, z, .006)]) for z in HK]; stud_ = loc([pin(.07, .476, .009)]); web = loc([box(*LAY, -.095, -.088, 0, RL)])
    def spr(i, deg):
        last = i == 3; s = spring(last, deg) if not last else spring(1, deg); return loc(s, (I3, (0, 0, HK[i])))
    m = lambda a, b: kit.meet(a, b, budget=1500)
    for deg in range(0, SWING+1, 5):
        for i in range(4):
            h = hook_at(i, deg); b = bar_at(LIFT if i < 3 else crank(deg))
            for n, o in (("pillar", pil), ("striker", st), ("fin stud", [stud_]), ("striker bar's back", [web]), ("lock bar", [b]), ("next hook, open", [hook_at(j, SWING) for j in range(4) if j != i]), ("next hook, shut", [hook_at(j, 0) for j in range(4) if j != i])):
                if any(m(h, x) for x in o): bad.append(f"hook {i+1} meets the {n} at {deg} degrees")
            e = loc(HOOK+ear(i == 3)+(YOKE if i == 3 else []), (I3, (0, 0, HK[i])), turned_about(HK[i], deg), cut=[rod((-.04, *polar(.022, EAR[i == 3], PY)), (1, 0, 0), .04, .0033, m=10), notch(i == 3)])
            if m(spr(i, deg), e): bad.append(f"hook {i+1}'s spring meets its own hook at {deg} degrees")
            if any(m(spr(i, deg), hook_at(j, o)) for j in range(4) if j != i for o in (0, SWING)): bad.append(f"hook {i+1}'s spring meets another hook at {deg} degrees")
            if any(m(spr(i, deg), x) for x in [b, stud_, *pil]): bad.append(f"hook {i+1}'s spring meets a neighbour at {deg} degrees")
    for u in (0, .012, .024, .036, LIFT):
        if any(m(bar_at(u), x) for x in pil+[stud_]+[loc(HOOK+ear(0), (I3, (0, 0, HK[i]))) for i in range(3)]): bad.append(f"lock bar meets something shut, {u*1000:.0f} mm up")
    for i in range(3):
        if not any(m(hook_at(i, d), bar_at(0)) for d in range(2, 26, 2)): bad.append(f"the lock bar doesn't hold hook {i+1}")
        if not m(hook_at(i, SWING), bar_at(0)): bad.append(f"the lock bar goes home with hook {i+1} open")
    slack = next(d for d in range(0, 26) if m(hook_at(0, d), bar_at(0)))
    # the keel: a round nose 14 mm wide coming up the groove, 25 mm deep under the armour's face
    far = {}
    for way, seq in (("up", 1), ("down", -1)):
        for i in (0, 3):
            deg = SWING if seq > 0 else 0; free = False
            for k in range(-60, 61):
                keel = loc([rod((-.025, 0, HK[i]+seq*k*.002), (1, 0, 0), .025, .007, m=16)])
                if free: continue
                while m(hook_at(i, deg), keel) and 0 <= deg-seq <= SWING: deg -= seq
                if (deg < SWING/2-2 if seq > 0 else deg > SWING/2+2):
                    free = True; far[(way, i)] = (deg, k*2)
                    if m(hook_at(i, 0 if seq > 0 else SWING), keel): bad.append(f"hook {i+1} snaps onto the keel going {way}")
            if not free: bad.append(f"the keel going {way} leaves hook {i+1} at {deg} degrees")
    return bad, slack, far
def engine():
    out = []
    for n in ("thrust", "chamber", "bell", "topframe"):
        if not os.path.exists(os.path.join(kit.HERE, n+".py")): continue
        try: s = __import__(n).SUB
        except Exception as e: print(f"  ({n}.py can't be read just now: {type(e).__name__})"); continue
        for p in s.pieces:
            for z in p.placed:
                for g in ([z.moved(kit.BELL[1]), z.moved(kit.BELL[-1])] if n == "bell" else [z]): g.key = f"{n} {p.pn} {p.name}"; out.append((n, g))
    return out
def rims():
    """The two armour rims as the README gives them, for as long as topframe isn't there."""
    out = []
    for a, q0, q1 in ((.50, -.66, .52), (1.90, -.70, .64)):
        oct_ = lambda d: [(.82-d, q0+.33-d*.4), (.82-d, q1-.33+d*.4), (.49-d*.4, q1-d), (-.49+d*.4, q1-d), (-.82+d, q1-.33+d*.4), (-.82+d, q0+.33-d*.4), (-.49+d*.4, q0+d), (.49-d*.4, q0+d)]
        i, o = oct_(.03), oct_(0)
        for j in range(8): out.append(("rims", loc([prism([o[j], o[(j+1) % 8], i[(j+1) % 8], i[j]], "z", a-.015, a+.015)]))); out[-1][1].key = f"README rim A {a}"
    return out
def closing():
    """The tops slide home along Q over the real rims, hooks open, the lower shells by their own ways (ways_in); then front against back, and the bell into the mouth."""
    bad = {}; E = engine(); have = {n for n, _ in E}; E += [] if "topframe" in have else rims(); halves = {h: [] for h in "abcd"}
    for p in P:
        if p.pn == "BP-667": continue                                                                   # studs, then hooks, are treated apart
        for z in p.placed:
            if kit.short(p.pn) in ("BP-632", "BP-633", "BP-635", "BP-634"): continue
            halves[half_of(z)].append(z)
    for (n, k, s) in RAILS:
        for i in range(4): z = hook_at(i, SWING).moved(cat(SIDES[s], RAIL[k])) if False else None
    for (n, k, s) in RAILS:
        T = cat(SIDES[s], RAIL[k])
        for i in range(4):
            h = hook_at(i, SWING); z = Placed(h.piece, *reversed(cat(T, (h.rot, h.off)))); z.key = f"open hook {i+1} of rail {n}"; halves["a" if k == "low" else "c"].append(z)
    steps = [.30, .24, .18, .13, .10, .08, .06, .045, .03, .02, .01, .005, 0]
    for h, zs in halves.items():
        s = 1 if h in "ac" else -1
        for d in steps if h in "cd" else [0]:
            for z in zs:
                for n, g in E:
                    if (z.key, g.key) in bad or z.hi[2] < g.lo[2] or z.lo[2] > g.hi[2] or n == "bell" and h in "cd" or n == "topframe" and h in "ab" or n in ("thrust", "chamber") and h in "cd": continue
                    if n == "bell" and d: continue
                    v = kit.meet(z, g, (0, s*d, 0), 300)
                    if v: bad[(z.key, g.key)] = f"{z.key} {z.piece.name if z.piece.name != 'x' else ''} meets {g.key} by {v*1000:.0f} mm, {d*1000:.0f} mm from home"
        if h in "ac":
            other = halves["b" if h == "a" else "d"]
            for d in steps:
                for z in zs:
                    for g in other:
                        if (z.key, g.key) not in bad and kit.meet(z, g, (0, d, 0), 300): bad[(z.key, g.key)] = f"{z.key} meets {g.key} {d*1000:.0f} mm before the halves close"
    b, least = ways_in(halves); return list(bad.values())+b+bell_up(halves), have, least
# --- the lower shells' ways in, past everything that is on the rig by then ------------------------------------------------
class Convex:
    """One solid of a piece in place, its holes filled: corners, and how far a drawn round side lies under the true one."""
    def __init__(s, V, sl, key): s.V, s.sl, s.key = V, sl, key; s.lo, s.hi = [min(c)-sl for c in zip(*V)], [max(c)+sl for c in zip(*V)]
    def moved(s, T):
        (a, b, c), (x, y, z) = T; return Convex([(a[0]*p+a[1]*q+a[2]*r+x, b[0]*p+b[1]*q+b[2]*r+y, c[0]*p+c[1]*q+c[2]*r+z) for p, q, r in s.V], s.sl, s.key)
def solids(z): return [Convex(list({tuple(round(c, 6) for c in z.put(v)) for f in a.faces for v in (f[1] if f[0] == "soft" else f)}), max([a.depth(tuple(sum(c)/len(f[1]) for c in zip(*f[1]))) for f in a.faces if f[0] == "soft"]+[0]), z.key) for a in z.piece.add]
def apart(a, b, want, v=None):
    """A distance two solids surely have between them, by a plane that parts them; stops once that is over want. Gives the plane too, to start from next time."""
    s = a.sl+b.sl; best, keep, x = -9, None, None; v = v or tuple((p+q-r-t)/2 for p, q, r, t in zip(a.lo, a.hi, b.lo, b.hi)); dot = kit._dot
    for _ in range(160):
        m = math.sqrt(dot(v, v))
        if m < 1e-6: break
        w = tuple(p-q for p, q in zip(min(a.V, key=lambda c: c[0]*v[0]+c[1]*v[1]+c[2]*v[2]), max(b.V, key=lambda c: c[0]*v[0]+c[1]*v[1]+c[2]*v[2]))); g = dot(w, v)/m-s
        if g > best: best, keep = g, tuple(c/m for c in v)
        if best > want: break
        if x is None: x = w
        else:
            d = tuple(p-q for p, q in zip(w, x)); dd = dot(d, d)
            if dd < 1e-14: break
            t = min(1, max(0, -dot(x, d)/dd)); x = tuple(p+t*q for p, q in zip(x, d))
            if math.sqrt(dot(x, x))-s <= best+.0002: break
        v = x
    return best, keep
def around(side, deg):
    """Everything round one booster on the rig when its lower armour goes on, in that booster's axes, the boosters swung deg apart: engine, frame, arms, gears, band, beam and wiring. No bell yet, and no covers."""
    import whole; out = []; R, o = kit.BOOSTER[side]; B = tuple(zip(*R)); back = (B, tuple(-c for c in kit._mv(B, o))); H = (whole.HINGE[0]*side, *whole.HINGE[1:])
    for n in ("thrust", "chamber", "band", "arms", "swivel", "spine", "gears", "beam", "lines"):
        m = __import__(n)
        for p in m.SUB.pieces:
            if p.pn in ("BP-736", "BP-740"): continue                                                   # the coiled line isn't plugged in yet
            for z in p.placed:
                if n not in whole.AXES:
                    x = (z.lo[0]+z.hi[0])*side/2; rides = n == "arms" and p.pn not in m.FIXED and x > 0 or n == "gears" and p.pn in m.ARMGEAR and x > 2 or n == "lines" and p.pn in m.ONARM and x > 0
                    if deg and n == "beam" and p.pn not in getattr(m, "MOVING_NOT", ()): z = z.moved((0, 0, .62))            # nobody swings them apart before the beam is up
                    if deg and not rides: z = z.moved(kit.turned(H, (0, 0, 1), -deg*side))
                    z = z.moved(back)
                elif side < 0 and (n == "swivel" or n == "chamber" and p.page in ("c1", "c2")): z = z.moved(kit.turned(O, UP, 180 if n == "swivel" else 202.5))     # on the left the drive sits turned half round and the wedge pair nine holes further
                if z.lo[2] > -.30 or z.hi[2] < -3 or z.hi[1] < -2.2 or z.lo[1] > 1.3 or abs(z.lo[0]+z.hi[0]) > 5: continue
                z = Placed(z.piece, z.off, z.rot, f"{n} {p.pn} {p.name}"); out.append((z, solids(z)))
    return out
# turn about the booster's own line, then P, Q, A; written for the +P side, mirrored for the other. Home first: the way in is this read backwards
OUTER = [(0, 0, 0, 0), (-.2, .0175, .0047, 0), (-.36, .0190, .0005, -.030), (-.36, .0190, -.0002, -.044), (-.4, .0166, -.0034, -.064), (-.55, .0154, -.0124, -.15), (-16, .226, -.061, -.183), (-16, 1.25, -.30, -.25)]
INNER, BACK = [(0, 0, 0, 0), (0, 1.20, 0, 0)], [(0, 0, 0, 0), (0, 0, -.13, 0), (0, 0, -.20, -.08), (0, 0, -1.20, -.08)]
def stations(way):
    """Along a way: every 4 mm close to home, every 25 mm further out."""
    for a, b in zip(way, way[1:]):
        n = math.ceil(math.dist(a[1:], b[1:])/(.004 if max(map(abs, a[1:])) < .16 and math.dist(a[1:], b[1:]) < .25 else .025)) if a[1:] != (0, 0, 0) or math.dist(a[1:], b[1:]) < .1 else 60
        for i in range(n): t = (i/n)**(2 if n == 60 else 1); yield tuple(p+(q-p)*t for p, q in zip(a, b))
    yield way[-1]
GRIPS = ("BP-637", "BP-641", "BP-642")
def ways_in(halves):
    """The two quarters and the back half, each along its whole way, on both boosters; then the second quarter against the first. Contact is allowed only on the rings."""
    bad, least = [], {}
    quarter = lambda s: [z for z in halves["a"] if (z.lo[0]+z.hi[0])*s > 0]
    for side in (1, -1):
        for name, zs, way, sg, deg in (("outer quarter", quarter(side), OUTER, side, 0), ("inner quarter", quarter(-side), INNER, -side, 48), ("back half", halves["b"], BACK, 1, 48)):
            E = around(side, deg); mine = [(z, solids(z)) for z in zs]; low, seen, plane = (.05, ""), set(), {}
            for turn, *at_ in stations(way):
                T = kit.turned(O, UP, turn*sg, (at_[0]*sg, at_[1], at_[2]))
                for i, (z, cs) in enumerate(mine):
                    g = None; near = [(j, e) for j, e in enumerate(E) if all(z.lo[k]-.5 < e[0].hi[k]-at_[k]*(sg if k == 0 else 1)+(abs(turn)*.02) and z.hi[k]+.5 > e[0].lo[k]-at_[k]*(sg if k == 0 else 1)-(abs(turn)*.02) for k in range(3))]
                    if not near: continue
                    mv = [c.moved(T) for c in cs]
                    for j, (e, es) in near:
                        if (z.key, e.key) in seen: continue
                        if z.key[:6] in GRIPS and ("rmour" in e.key or "@arc" in e.key):                 # what grips the ring: the exact shapes
                            g = g or z.moved(T); v = kit.meet(g, e, budget=300)
                            if v: seen.add((z.key, e.key)); bad.append(f"{name}, {'right' if side > 0 else 'left'} booster: {z.key} {z.piece.name} cuts {v*1000:.0f} mm into {e.key} at {[round(c, 3) for c in at_]}")
                            continue
                        for a, c in enumerate(mv):
                            for b, d in enumerate(es):
                                w = low[0]
                                if any(c.lo[k]-w > d.hi[k] or c.hi[k]+w < d.lo[k] for k in range(3)): continue
                                v, p = apart(c, d, w, plane.get((i, a, j, b))); plane[(i, a, j, b)] = p
                                if v < w: low = (v, f"{z.piece.name if z.piece.name != 'x' else z.key} to {e.key.split(' ', 2)[2]}, {math.dist((0, 0, 0), at_)*1000:.0f} mm from home, {'right' if side > 0 else 'left'} booster")
                        if low[0] < .001: seen.add((z.key, e.key)); bad.append(f"{name}: {low[1]}: no gap"); low = (.05, "")
            if name not in least or low[0] < least[name][0]: least[name] = low
    A, B = quarter(1), quarter(-1); hit = set()
    for _, d, *_ in stations(INNER):
        for a in A:
            for b in B:
                if (a.key, b.key) not in hit and kit.meet(b, a, (-d, 0, 0), 300): hit.add((a.key, b.key)); bad.append(f"second quarter: {b.key} meets {a.key} {d*1000:.0f} mm from home")
    return bad, least
def bell_up(halves):
    """The bell comes up from 0.60 below into the finished mouth and is turned the last quarter, on both engines."""
    bad = {}; import bell; mouth = [z for h in "ab" for z in halves[h] if z.lo[2] < -1.6]
    for s in (1, -1):
        for turn, z in [(-90*s, -.10-.05*i) for i in range(11)]+[(-90*s*i/9, -.10*i/9) for i in range(10)]:
            R, o = kit.BELL[s]; T = cat((R, o), kit.turned(O, UP, turn, (0, 0, z)))
            for g in (g.moved(T) for p in bell.SUB.pieces for g in p.placed):
                for m in mouth:
                    if (m.key, g.key) not in bad:
                        v = kit.meet(m, g, budget=200)
                        if v: bad[(m.key, g.key)] = f"bell {g.key} {g.piece.name} meets {m.key} {m.piece.name}, {-z*1000:.0f} mm below home"
    return list(bad.values())
def arm_gap():
    """Least distance from the swing arm to the armour's outline, over the 14 degrees."""
    sys.path.insert(1, os.path.join(kit.HERE, "..")); import boosters as B
    best = (9, 0, "")
    for s in (1, -1):
        R, o = kit.BOOSTER[s]; T = tuple(zip(*R)); back = (diag(s, 1), O)
        for deg in (0, 3.5, 7, 10.5, 14):
            for p in B.points(B.arm(s).turn(B.PIVOT(s), B.frame(s)[2], deg), .06):                       # the armour swings back; seen from it, the arm swings the other way
                q = kit._mv(T, [a-b for a, b in zip(p, o)]); k = "low" if q[2] < 0 else "front" if q[1] > 0 else "back"; t = OUT[k]; a = min(max(q[2], t[0][0]), t[-1][0]); w, sd, x, y = sec(k, a); m = math.hypot(y-sd, w-x)
                g = min(w-abs(q[0]), y-abs(q[1]), ((y-sd)*(w-abs(q[0]))+(w-x)*(sd-abs(q[1])))/m); d = -g if q[2] == a else math.hypot(max(0, -g), q[2]-a)
                if d < best[0]: best = (d, deg, k, [round(c, 3) for c in q])
    return best
def sums():
    K = shell_kilos(); print("  One shell: "+", ".join(f"{('lower' if h in 'ab' else 'top')} {NAME[h]} {v:.0f} kg" for h, v in K.items() if len(h) == 1)+f"; the front's quarters {K['aR']:.0f} and {K['aL']:.0f} kg")
    for t, h in (("lower", "ab"), ("top", "cd")): m = sum(K[x] for x in h); f = m*9.81*3/8; print(f"  Hooks, {t} pair of {m:.0f} kg at 3 g, all of it pulling the halves apart: {f:.0f} N a hook; striker Ø12 in double shear {f/(2*math.pi*36):.1f} MPa; hook arm 16 x 10 bent over 30 mm {f*30/(10*16**2/6):.0f} MPa")
def own(full=True):
    bad, g = outline(); bad += seats(); print(f"  Nearest to the outline: {g*1000:.1f} mm inside it."); b, slack, far = latch(); bad += b
    print(f"  Latch: locked, a hook can move {slack} degrees of its {SWING}; the keel leaves each hook at {', '.join(f'{d[0]}' for d in far.values())} degrees (half way is {SWING//2}).")
    if full:
        c, have, least = closing(); bad += c; [print(f"  Way in, {n}: {g*1000:.1f} mm at the least ({t}).") for n, (g, t) in least.items()]; print(f"  Closed over: {', '.join(sorted(have))}{'' if 'topframe' in have else ', and the rims as the README gives them'}.")
        d = arm_gap(); print(f"  Swing arm to armour: {d[0]*1000:.0f} mm at the least ({d[2]}, {d[1]} degrees, near {d[3]}).")
        if d[0] < .005: bad.append("the armour meets the swing arm")
    sums(); return bad
# --- pictures ----------------------------------------------------------------------------------------------------------
DARK = (40, 42, 45)
def dress(group, title, view, where=None, T=None, pin_=False):
    """A copy to draw: where gives each part number its place in the pulled-apart picture, T lays it another way, pin_ is for named pictures."""
    ps = []
    for p in group:
        q = copy.copy(p); key = p.pn.split("@")[0]; q.placed = [copy.copy(z) if T is None else z.moved(T) for z in p.placed]
        for z in q.placed:
            z.piece = q
            if pin_: c = [(a+b)/2 for a, b in zip(z.lo, z.hi)]; z.lo = z.hi = min(([sum(v[i] for v in f[0])/len(f[0]) for i in range(3)] for f in z.faces() if len(f[0]) > 2), key=lambda m: math.dist(m, c))    # so its name points at metal
        if where is not None:
            w = where.get(p.pn, where.get(key)); q.apart = w if w is not None else p.apart
        ps.append(q)
    return Sub("shells", title, SUB.numbers, SUB.room, pages, ps, view=view)
def discs(q, off, r_min=.0028):
    """Dark patches where round holes open on a flat plate seen from outside."""
    out = []; hi = max(a.hi[0] for a in q.piece.add)
    for c in q.piece.cut:
        r = (c.hi[1]-c.lo[1])/2; y, z = (c.hi[1]+c.lo[1])/2, (c.hi[2]+c.lo[2])/2
        if r < r_min or c.hi[0] < hi-.002: continue
        out.append(([tuple(a+b for a, b in zip(q.put((hi+.0004, y+r*math.cos(t*math.pi/8), z+r*math.sin(t*math.pi/8))), off)) for t in range(16)], DARK))
    return out
def on(ids): return [p for p in P if p.page in ids]
def pictures():
    from PIL import Image
    S = os.environ.get("SCRATCH") or __import__("tempfile").mkdtemp(); n = [0]
    def shot(sub, apart, names, size, fit, extra=()):
        n[0] += 1; f = f"{S}/shells-{n[0]}.jpg"; kit.draw(sub, f, apart, view=sub.view, size=size, names=names, fit=fit, extra=extra); return Image.open(f).copy()
    def sheet(name, rows):
        W = max(sum(i.width for i in r) for r in rows); out = Image.new("RGB", (W, sum(max(i.height for i in r) for r in rows)), kit.PAPER); y = 0
        for r in rows:
            x = 0
            for i in r: out.paste(i, (x, y)); x += i.width
            y += max(i.height for i in r)
        out.save(os.path.join(kit.HERE, name), quality=84)
    inv = lambda T: (tuple(zip(*T[0])), tuple(-c for c in kit._mv(tuple(zip(*T[0])), T[1])))
    lay = cat((((0, 0, 1), (0, 1, 0), (1, 0, 0)), O), inv(cat(SIDES[0], RAIL["low"])))                       # the rail lying on the bench: its outside up, its foot on the left
    rail1 = on(("r1", "r2")); up = lambda d: (d, 0, 0)
    W1 = {"BP-631": up(-.12), "D-10024": up(-.055), "BP-632": up(0), "BP-633": up(0), "BP-634": up(.055), "BP-635": up(.105), "BP-636": up(.16), "BP-631@1b": up(.235), "BP-668": up(.29)}
    if "together" not in sys.argv:
        r = dress(rail1, "The latch rail, enlarged: 24 pieces, four of these in one booster", (16, 34), W1, lay, True); ex = [f for p in r.pieces if p.pn.startswith("BP-631") for z in p.placed for f in discs(z, z.turn(p.apart))]
        top = shot(r, 1, True, (2100, 1000), .68, ex); cells = []
        ttl = {"a": "Lower front, two quarters", "b": "Lower back", "c": "Top front", "d": "Top back"}
        for h in "abcd":
            low = h in "ab"; g = []; fr = h in "ac"; out = {"C": (.30, .30, 0), "F": (0, .42, 0), "S": (.40, 0, 0)}
            for p in P:
                zs = [z for z in p.placed if half_of(z) == h]
                if zs: c = copy.copy(p); c.placed = zs; g.append(c)
            skins, bones = [], []; wide = .16 if h == "a" else 0                                         # the two quarters stand apart
            for p in g:
                m = p.pn.split("@")[0]; m = "BP-665" if m[:6] == "BP-665" else m[:-2] if m[-2:] == "-F" else m; mid = {"BP-652-G": (0, .22, 0), "BP-652-S": (0, .22, 0), "BP-652-T": (.10, .22, 0), "H-08016@mid": (.14, 0, 0), "H-08016@lip": (.14, 0, -.30)}.get(p.pn); rl = p.page in ("r1", "r2", "r4", "r5", "r6"); top_ = p.pn in ("BP-665", "BP-665-F", "BP-665-T"); dn = -.16 if m in ("BP-654", "BP-655", "BP-656", "BP-658", "BP-659") else 0
                if rl:
                    if p.pn.endswith("b") or m == "BP-668": continue
                    p.label = m == "BP-631"; p.name = "Latch rail"; p.apart = (.24+wide, 0, 0); bones.append(p); continue
                if mid: p.apart = (mid[0]+wide*(m[-1] not in "GS"), *mid[1:]); bones.append(p); continue
                face = {"BP-654": "S", "BP-650": "S", "BP-657": "S", "BP-655": "C", "BP-651": "C", "BP-658": "C", "BP-660-R": "C", "BP-660-L": "C", "BP-662": "C"}.get(m, "F")
                if 650 <= int(m[3:6] if m[:2] == "BP" else 0) <= 663:
                    x, y, _ = out[face]; p.apart = (x*(-1 if m == "BP-660-L" else 1)+wide, y, dn)
                    if p.plain: p.plain = None
                    skins.append(p)
                elif m in ("BP-664", "BP-665", "BP-666", "BP-667", "BP-668", "BP-669"):
                    p.apart = {"BP-664": XO(.75), "BP-665": (0, 0, .20 if top_ else -.40 if low else -.34), "BP-666": XO(.62), "BP-667": (.70, 0, 0), "BP-668": XO(.55), "BP-669": XO(.55)}[m]
                    if wide and m == "BP-665": p.apart = (wide*(1 if p.placed[0].hi[0] > .1 else -1), 0, p.apart[2])
                    skins.append(p)
                else:
                    p.apart = {"BP-638": (0, 0, .50), "BP-637": (-.20, 0, 0), "BP-647": (0, 0, -.30), "BP-648": (0, .30, 0), "BP-649": (0, .30, 0), "BP-639": (.24, 0, 0), "BP-640": (.24, 0, 0), "D-12024": (.13, 0, 0), "H-08016": (-.13, 0, 0)}.get(m, (0, 0, 0)); p.apart = (p.apart[0]+wide, *p.apart[1:]) if m != "BP-637" else p.apart; bones.append(p)
            cells.append(shot(dress(bones, ttl[h]+": frame, from inside", (208 if fr else 28, 20), pin_=True), 1, True, (1050, 900), .50))
            cells.append(shot(dress(skins, ttl[h]+": skin, from outside", (28 if fr else 152, 16), pin_=True), 1, True, (1050, 900), .56))
        sheet("shells-apart.jpg", [[top]]+[cells[i:i+2] for i in range(0, 8, 2)])
    if "apart" not in sys.argv:
        waist = [Piece("BP-631", "waist", "e", [prism([(.73, -.29), (.73, .17), (.45, .45), (-.45, .45), (-.73, .17), (-.73, -.29), (-.45, -.57), (.45, -.57)], "z", -.375, .225), rod((.73, 0, 0), (1, 0, 0), .24, .50, m=40), rod((.60, 0, 2.02), UP, .0001, .001)], "x", "x", "x", mat="dark"), Piece("BP-632", "disc", "e", [rod((.97, 0, 0), (1, 0, 0), .06, .26, m=32)], "x", "x", "x", mat="ochre")]
        seen = []
        for p in P:                                                                                    # outside views: what lies close behind the skin would show its ink through it
            m = p.pn.split("@")[0]
            if m in ("BP-632", "BP-633", "BP-639", "BP-645", "BP-641", "BP-644", "BP-646", "BP-637") or m[:2] == "BP" and 647 <= int(m[3:6]) <= 669 and p.pn[:11] != "BP-668@rail" or m == "D-12024":
                if m in ("BP-641", "BP-644", "BP-645", "BP-646", "BP-637", "BP-652-G", "BP-652-S", "BP-652-T"): continue
                q = copy.copy(p)
                if getattr(p, "plain", None): q.add, q.cut = p.plain, []; q.placed = [Placed(q, z.off, z.rot) for z in p.placed]
                if m in ("BP-664", "BP-666"): H, W = SLOT if m == "BP-664" else GRIP; q.add = [box(-.0044, -.0015, -W, W, -H, H)]+([box(-.0015, -.0005, -W, W, z-.004, z+.004) for z in (-.30, -.15, 0, .15, .30)] if m == "BP-664" else []); q.placed = [Placed(q, z.off, z.rot) for z in p.placed]    # drawn as a dark patch
                seen.append(q)
        a = shot(dress(seen+waist, "Closed, from behind and outside", (146, 12)), 0, False, (900, 1500), .84); b = shot(dress(seen+waist, "From the front", (34, 12)), 0, False, (900, 1500), .84)
        front = on(OF["a"]); quarter = lambda sg, T: [w for w in (copy.copy(p) for p in front) if setattr(w, "placed", [z.moved(T) for z in w.placed if (z.lo[0]+z.hi[0])*sg > 0]) is None and w.placed]
        c = shot(dress(quarter(1, (.07, 0, 0))+quarter(-1, (-.07, 0, 0)), "Lower front from inside: two quarters, tongue and groove", (200, 16)), 0, False, (900, 1500), .84)
        ring = lambda a: rod((0, 0, a-.015), UP, .03, .50, .47, m=48)
        core = [Piece("BP-631", "waist", "e", waist[0].add[:1], "x", "x", "x", mat="dark"), Piece("BP-634", "drive", "e", [rod((.90, 0, 0), (1, 0, 0), .098, .50, m=48)], "x", "x", "x", mat="frame"), waist[1], Piece("BP-635", "engine", "e", [rod((0, 0, -1.35), UP, .98, .44, m=48), rod((0, 0, -1.95), UP, .60, .478, r2=.36, m=48), rod((0, 0, -2.25), UP, .30, .49, m=48)], "x", "x", "x", mat="frame"), Piece("BP-633", "rings", "e", [ring(-.55), ring(-1.75)], "x", "x", "x", mat="copper")]
        go = lambda w, sg: kit.turned(O, UP, w[0]*sg, (w[1]*sg, w[2], w[3])); half = tuple((x+y)/2 for x, y in zip(OUTER[-2], OUTER[-1])); way = lambda v: dress(core+quarter(1, go(half, 1))+quarter(-1, go((0, .60, 0, 0), -1)), v[0], v[1])
        ways = [shot(way(v), 0, False, (1350, 1000), .84) for v in (("Going on, from behind: outer quarter (right) low and turned, under the disc", (180, 8)), ("The same from above", (180, 62)))]
        show = [p for p in rail1 if p.pn not in ("BP-631@1b", "BP-668@rail1")]; bars = []
        for p in on(("b1",)):
            if p.pn.split("@")[0] in ("D-12024",):
                q = copy.copy(p); q.placed = [z for z in p.placed if z.lo[0] > 0]; bars.append(q)
        bar = Piece("BP-640", "bar", "b1", [box(*PI, -.095, .0075, 0, RL), box(-.029, -.015, -.095, -.088, 0, RL)], "x", "x", "x", mat="dark"); setin(bar, [RAIL["low"]])
        l1 = dress(show+bars+[bar], "The latch shut, outer plate off: hooks round their strikers, prongs beside their tails", (4, 62), None, lay)
        op = []
        for i in range(4):
            h = hook_at(i, SWING); q = Piece("BP-632", "open", "r1", h.piece.add, "x", "x", "x", mat="yellow" if i < 3 else "ochre"); q.placed = [Placed(q, *reversed(cat(lay, cat(RAIL["low"], (h.rot, h.off)))))]; op.append(q)
            sp_ = Piece("BP-634", "spring", "r1", spring(i == 3, SWING), "x", "x", "x", mat="copper"); op.append(setin(sp_, [cat(lay, cat(RAIL["low"], (I3, (0, 0, HK[i]))))]))
        lb = Piece("BP-635", "bar", "r1", lockbar()[0], "x", "x", "x", mat="steel"); setin(lb, [cat(lay, cat(RAIL["low"], (I3, (0, 0, LIFT))))])
        rest = dress([p for p in show if p.pn.split("@")[0] not in ("BP-632", "BP-633", "BP-634", "BP-635")]+bars+[bar], "x", (4, 62), None, lay).pieces
        l2 = Sub("shells", "Open: tails lie across the groove, waiting for the runner; the lock bar is up", SUB.numbers, SUB.room, pages, rest+op+[lb], view=(4, 62))
        sheet("shells-together.jpg", [[a, b, c], ways, [shot(l1, 0, False, (2700, 620), .93)], [shot(l2, 0, False, (2700, 620), .93)]])

def kitcheck():
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()): return kit.check(for_kit())
if __name__ == "__main__":
    if "own" in sys.argv: print(*("  FAIL "+b for b in own("fast" not in sys.argv)), sep="\n"); sys.exit()
    if "pictures" in sys.argv: pictures(); sys.exit()
    turn = kit._turn(); bad = own()+kitcheck(); c = kit.counts(SUB); print(f"{SUB.title}: {c['pieces']} pieces, {c['numbers']} part numbers, {c['pages']} pages, {c['minutes']:.0f} minutes; ready-made: "+(", ".join(p.name for p in P if p.ready) or "nothing")); kit.table(SUB)
    if "draw" in sys.argv: pictures()
    print("\n".join("  FAIL "+b for b in bad) if bad else "  All checks pass."); sys.exit(bool(bad))
