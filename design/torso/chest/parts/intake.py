"""One chest intake (robot's right; the left one is its mirror image but for the fan, which turns the same way), as a cartridge that presses in: ochre frame, vanes and their motor, box, filter drawer, fan. `python3 intake.py [draw]`; the vanes and the fan are turned at the end.
The box runs along Y; the front follows the chest's slanted skin, so front parts are given as (x, k, z) with k metres in front of the skin, and the vanes in a square frame of their own (across, up, out)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Piece, Page, Placed, Shape, box, rod, bar, prism, _unit, _cross, _dot, _hull
IN_O = [(1.36, 13.50), (1.98, 13.64), (2.18, 14.70), (1.46, 14.54)]        # approved outline of the ochre frame, and of the hole in the chest's skin
IN_I = [(1.46, 13.62), (1.90, 13.72), (2.06, 14.58), (1.55, 14.44)]
FY = lambda x, z: 2.22-.20*(x-.62)+.05*(z-14.2)

# --- shapes any way round ---------------------------------------------------------------------------------------------
def loft(a, b):
    """Solid between two outlines with the same number of corners, any way round, as long as it is convex with flat sides."""
    n = len(a); c = tuple(sum(p[i] for p in a+b)/2/n for i in range(3)); faces = [a, b]+[[a[i], a[(i+1) % n], b[(i+1) % n], b[i]] for i in range(n)]; H = []
    for f in faces:
        m = _unit(_cross([q-p for p, q in zip(f[0], f[1])], [q-p for p, q in zip(f[0], f[2])])); o = f[0]
        if _dot(m, [q-p for p, q in zip(o, c)]) < 0: m = tuple(-v for v in m)
        H.append((m, _dot(m, o)))
    return _hull(a+b, lambda p: min(m[0]*p[0]+m[1]*p[1]+m[2]*p[2]-d for m, d in H), faces)
class Axes:
    """A square frame of its own: pt(a, b, c) is a place, vec(a, b, c) a direction."""
    def __init__(s, o, ex, ey, ez): s.o, s.e = o, (ex, ey, ez)
    def vec(s, *v): return tuple(sum(v[k]*s.e[k][i] for k in range(3)) for i in range(3))
    def pt(s, *v): return tuple(p+q for p, q in zip(s.o, s.vec(*v)))
    def to(s, p): return [_dot([a-b for a, b in zip(p, s.o)], e) for e in s.e]
    def box(s, a0, a1, b0, b1, c0, c1): return loft(*[[s.pt(a, b, c) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))] for c in (c0, c1)])
    def rod(s, p, d, n, r, *k): return rod(s.pt(*p), s.vec(*d), n, r, *k)
class Spin(Placed):
    """A placed piece turned by `deg` about the line through o along d, then moved by `off`."""
    def __init__(s, q, o, d, deg, off=(0, 0, 0)):
        s.q, s.o, s.d, s.a, s.o2, s.key, s.piece = q, o, _unit(d), math.radians(deg), off, q.key, q.piece
        C = q.pts if hasattr(q, "pts") else [tuple(v*f_+o_ for v, f_, o_ in zip(v, q.flip, q.off)) for sh in q.piece.add for f in sh.faces for v in (f[1] if f[0] == "soft" else f)]
        P = [s.turn(c, s.a) for c in C]; s.pts = [tuple(p[i]+off[i] for i in range(3)) for p in P]
        s.lo = tuple(min(p[i] for p in P)+off[i]-.001 for i in range(3)); s.hi = tuple(max(p[i] for p in P)+off[i]+.001 for i in range(3))
    def turn(s, p, a):
        v = [x-y for x, y in zip(p, s.o)]; c, n = math.cos(a), math.sin(a); w = _cross(s.d, v); k = _dot(s.d, v)*(1-c); return tuple(s.o[i]+v[i]*c+w[i]*n+s.d[i]*k for i in range(3))
    def depth(s, p, o=(0, 0, 0)): return s.q.depth(s.turn([p[i]-o[i]-s.o2[i] for i in range(3)], -s.a))
def inset(poly, *d):
    """Outline (counter-clockwise) moved inwards, each side by its own distance."""
    n = len(poly); d = d*n if len(d) == 1 else d; L = []
    for i in range(n):
        a, b = poly[i], poly[(i+1) % n]; m = math.dist(a, b); u = ((b[0]-a[0])/m, (b[1]-a[1])/m); L.append(((a[0]-u[1]*d[i], a[1]+u[0]*d[i]), u))
    out = []
    for i in range(n):
        (p, u), (q, v) = L[i-1], L[i]; t = ((q[0]-p[0])*v[1]-(q[1]-p[1])*v[0])/(u[0]*v[1]-u[1]*v[0]); out.append((p[0]+u[0]*t, p[1]+u[1]*t))
    return out
def sk(pts, k): return [(x, FY(x, z)+k, z) for x, z in pts]                # on the slanted skin, k in front of it
def sq(pts, k): w = _unit((.20, 1, -.05)); return [tuple(a+k*w[1]*b for a, b in zip(p, w)) for p in sk(pts, 0)]     # as deep as k, but square to the skin, so what is made between two of these can be turned over
def fl(pts, y): return [(x, y, z) for x, z in pts]                         # square to the box
def side(a, b, i): return [a[i], a[(i+1) % 4], b[(i+1) % 4], b[i]]         # mitred strip between two outlines, side i: 0 bottom, 1 outer, 2 top, 3 inner
def ringof(a, b): return [side(a, b, i) for i in range(4)]
def solid(q): return loft(fl(q, 1.0), fl(q, 2.6))

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); back = lambda d: (0, -d, 0)
P, FITS = [], []
def add(*a, **k): p = Piece(*a, **k); P.append(p); return p
def drill(pns, *cuts):
    for p in P:
        if p.pn in pns: p.cut += cuts
def screw(pn, page, pts, d, into, length, targets, way=.05, holds="Its thread, started by hand", job="Holds it down", tool="torque wrench"):
    """Cap screws, underside of the head at each point, pointing `into` (one direction, or one for each); drills the targets, which must be there already."""
    r, h = d/2000, d/1000; dirs = into if isinstance(into, list) else [into]*len(pts); base = pn.split("@")
    for i, (q, v) in enumerate(zip(pts, dirs)):
        b = tuple(-c for c in v); drill(targets, rod(tuple(c-w*.0005 for c, w in zip(q, v)), v, length+.002, r)); drill(targets, rod(q, b, h+.05, .75*h+.0006)) if holds.startswith("Sunk") else None
        add(f"{base[0]}@{page}{base[1] if len(base) > 1 else ''}{i}", "screw", page, [rod(q, b, h, .75*h), rod(q, v, length, r)], job, "bolt", holds, [tuple(way*c for c in b)], carry="pocket", tool=tool, mat="steel")
def spread(pn, n, first, f, *a, **k):
    """n of the same piece round the fan's axis; f(radial, tangent) gives add, cut, way."""
    for i in range(n):
        t = math.radians(first+360*i/n); ra, ta = (math.cos(t), 0, math.sin(t)), (-math.sin(t), 0, math.cos(t)); s, c, w = f(ra, ta); add(f"{pn}@{i}", a[0], a[1], s, *a[2:], way=w, cut=c, **k)
def fits(a, b, why):
    for p in P:
        for q in P:
            if p.pn.split("@")[0] == a and q.pn.split("@")[0] == b: FITS.append((p.pn, q.pn, why))

# --- the ochre frame, face down on the bench ----------------------------------------------------------------------------
LIP = inset(IN_I, .028); N = _unit((.20, 1, -.05)); lean = _unit((.146, 0, .989)); U = _unit((lean[0], -.20*lean[0]+.05*lean[2], lean[2])); E1 = _cross(N, U)
mid0 = [(IN_I[0][i]+IN_I[1][i])/2 for i in (0, 1)]; V = Axes((mid0[0], FY(*mid0), mid0[1]), E1, U, N)       # vanes' frame: origin at the middle of the hole's bottom edge
mix = lambda t: [tuple(a+(b-a)*t for a, b in zip(p, q)) for p, q in zip(IN_I, IN_O)]
GROOVE = [loft(sk(q, -.01), sk(q, .0085)) for q in ringof(inset(IN_I, .0024), inset(IN_I, .0076))]; SEALCUT = [loft(sq(q, -.01), sq(q, .0083)) for q in ringof(mix(.27), mix(.12))]
ROD = inset(IN_I, .0178); NAMES = ("bottom", "outer", "top", "inner"); RAILS = [f"CH-{n}" for n in (981, 982, 983, 984)]; WALLS = [f"CH-{n}" for n in (987, 988, 989, 990)]
# Mitres in the frame may touch; a paper's thickness between them.
for i, n in enumerate(NAMES):
    q, l = side(IN_O, IN_I, i), side(inset(IN_I, -.0005), LIP, i); m = [sum(p[j] for p in q)/4-1.77*(j == 0)-14.1*(j == 1) for j in (0, 1)]; w = math.hypot(*m)
    add(RAILS[i], f"Ochre frame, {n}", "frame", [loft(sk(q, .004), sk(q, .05)), loft(sk(l, .004), sk(l, .018))], "The edge the world sees; its dark inner lip carries everything else", "corner key", "The felt on the bench, face down", [(.05*m[0]/w, 0, .05*m[1]/w), ], mat="ochre", tool="hand", carry="two-hand", cut=[*GROOVE, *SEALCUT], made="aluminium, painted", hands=True)
for i in range(4):
    a, b = IN_I[i], IN_O[i]; m = [p+(q-p)*.66 for p, q in zip(a, b)]; w = _unit((b[0]-a[0], 0, b[1]-a[1])); t = (w[2], 0, -w[0]); c = (m[0], FY(*m)+.0065, m[1]); t = _unit((t[0], .05*t[2]-.20*t[0], t[2])); e = [tuple(c[j]+s*.03*t[j] for j in range(3)) for s in (-1, 1)]      # 60 mm along the slanted skin, so all four keys are one part
    key = lambda g, d: [rod(tuple(v-g*n for v, n in zip(p, N)), N, .016+g+d, .012+d) for p in e]+[bar(*[tuple(v+(.008-(g-d)/2)*n for v, n in zip(p, N)) for p in e], .010+2*d, .016+g+d, up=N)]
    drill(RAILS, *key(.03, .0005))
    add(f"CH-852@{i}", "Corner key", "frame-keys", key(0, 0), "A bone shape across each corner: it can't pull out sideways", "key", "Its pocket", [tuple(-.05*v for v in N)], carry="pocket", mat="steel")
    screw(f"H-06012@{i}", "frame-keys", [tuple(v+.0105*n for v, n in zip(p, N)) for p in e], 6, N, .012, [f"CH-852@{i}", *RAILS], holds="Sunk in the key")
# --- pull strap, vane rails, vanes ---------------------------------------------------------------------------------------
loc = lambda p: V.to((p[0], FY(*p), p[1]))[:2]
def edge(i, d):
    """Line of side i moved in by d, in the vanes' frame: up as a function of across."""
    a, b = [loc(p) for p in (lambda q: (q[i], q[(i+1) % 4]))(inset(IN_I, d))]; s = (b[1]-a[1])/(b[0]-a[0]); return lambda e: a[1]+(e-a[0])*s
R, PV, CV, REST = .08, (-.12, 0, .12), -.02, 35                             # arm length, vane pivots across, their depth, and the angle they stand at
lo, hi = edge(0, .028), edge(2, .028); BOT = [lo(p)+.0055 for p in PV]; LEN = min(hi(p)-lo(p) for p in PV)-.0055-.006-.0225; TOPS = [b+.0095+.013+LEN for b in BOT]
def rail(f0, f1, back=0): return loft(*[[V.pt(e, f(e)-d, c) for e, f, d in ((-.155, f0, 0), (.155, f0, 0), (.155, f1, k), (-.155, f1, k))] for c, k in ((-.034, back), (.003, 0))])      # back: the top edge leans down towards the back, clear of the wall
ES = _unit((1, lo(1)-lo(0), 0)); strap = lambda a, h, c: V.pt(a*ES[0]-h*ES[1], lo(0)+a*ES[1]+h*ES[0], c); plank = lambda h0, h1, c0, c1: loft(*[[strap(a, h, c) for a, h in ((-.04, h0), (.04, h0), (.04, h1), (-.04, h1))] for c in (c0, c1)])      # square to the frame's sloping edge, so it is the same strap in both intakes
add("CH-853", "Pull strap", "strap", [plank(.017, .021, .006, .04), plank(.0005, .0205, .0065, .0165)], "Tucked in behind the frame: a hard tug here brings the whole intake out again", "screw", "Your thumb", [V.vec(0, .04, 0)], mat="rubber", carry="pocket", made="webbing on a steel foot")
screw("H-06030@s", "strap", [strap(0, .0215, .0115)], 6, V.vec(ES[1], -ES[0], 0), .030, ["CH-853", RAILS[0]], way=.04)
add("CH-985", "Lower vane rail", "vane-rail", [rail(edge(0, .0085), lo), *[V.rod((p, b, CV), (0, -1, 0), .017, .0125) for p, b in zip(PV, BOT)]], "Three round feet for the vanes to turn on", "bolt", "It lies on the frame's lip", [V.vec(0, 0, -.1)], mat="dark", cut=[V.rod((p, b+.001, CV), (0, -1, 0), .0131, .0081) for p, b in zip(PV, BOT)], hands=True)
for p, b in zip(PV, BOT): add(f"CH-855@b{p}", "Vane bush", "vane-rail", [V.rod((p, b, CV), (0, -1, 0), .012, .008, .0051)], "A slippery sleeve, so a vane turns at a touch", "press", "A tight hole", [V.vec(0, .03, 0)], mat="brass", carry="pocket", tool="mallet", made="bronze")
SC = [(e, (lo(e)+edge(0, .0085)(e))/2) for e in (-.145, .145)]; screw("H-06050@b", "vane-rail", [V.pt(*q, -.034) for q in SC], 6, N, .050, ["CH-985", RAILS[0]])
def arm(e, b, c, cut=.0052): return [V.rod((e, b, c), (0, 1, 0), .008, .011), V.box(e-.005, e+.005, b, b+.008, c-R, c-.008), V.rod((e, b, c-R), (0, 1, 0), .008, .008)], [V.rod((e, b-.01, c), (0, 1, 0), .03, cut), V.rod((e, b-.01, c-R), (0, 1, 0), .03, .0042)]
cs, sn = math.cos(math.radians(REST)), math.sin(math.radians(REST))
for i, (p, b, t) in enumerate(zip(PV, BOT, TOPS)):
    s, c = arm(p, b+.001, CV); add(f"CH-857@{i}", "Vane arm", "vanes", s, "Turns its vane: a flat in the hole fits the flat on the pin", "flat on the pin", "It lies on the rail's foot", [V.vec(0, 0, -.12)], cut=c, mat="steel", carry="pocket")
    b0, b1 = b+.0095, t-.013; f = lambda a, h, d: V.pt(p+a*cs-d*sn, h, CV+a*sn+d*cs); g = .2
    blade = loft(*[[f(a, h+a*g, d) for a, h in ((-.055, b0+.013), (.055, b0+.013), (.055, b1), (-.055, b1))] for d in (-.003, .003)])
    add(f"CH-858@{i}", "Vane", "vanes", [blade, V.rod((p, b0, CV), (0, 1, 0), t-.002-b0, .007), V.rod((p, b-.0115, CV), (0, 1, 0), .022, .005), V.rod((p, t-.003, CV), (0, 1, 0), .0145, .005)], "Opens and shuts the mouth; the dark bars you see from outside", "pin in a bush", "It stands in its foot", [V.vec(0, .0235, -.12), V.vec(0, .0235, 0)], mat="dark", carry="two-hand")
up = .0135
for p, t in zip(PV, TOPS): add(f"CH-855@t{p}", "Vane bush", "vane-top", [V.rod((p, t, CV), (0, 1, 0), .012, .008, .0051)], "A slippery sleeve, so a vane turns at a touch", "press", "A tight hole", [V.vec(0, .0155, -.12), V.vec(0, .0155, 0)], mat="brass", carry="pocket", tool="mallet", made="bronze")
add("CH-986", "Upper vane rail", "vane-top", [rail(hi, edge(2, .0085), .0045), *[V.rod((p, t, CV), (0, 1, 0), hi(p)-t+.012, .0125) for p, t in zip(PV, TOPS)]], "Holds the vanes' other ends", "bolt", "The three pins", [V.vec(0, .0155, -.12), V.vec(0, .0155, 0)], mat="dark", cut=[V.rod((p, t-.001, CV), (0, 1, 0), .0181, .0081) for p, t in zip(PV, TOPS)], hands=True)
SC = [(e, (hi(e)+edge(2, .0085)(e))/2) for e in (-.145, .145)]; screw("H-06050@t", "vane-top", [V.pt(*q, -.034) for q in SC], 6, N, .050, ["CH-986", RAILS[2]])
# --- box: four walls, catches, vane motor and link ------------------------------------------------------------------------
YP = 1.725; W0, W1 = inset(IN_I, .003), inset(IN_I, .007); Dw = lambda s, b=.075, t=.003: inset(IN_I, b, s, t, s)
for i, n in enumerate(NAMES): add(WALLS[i], f"Box wall, {n}", "walls", [loft(sk(side(W0, W1, i), .0083), fl(side(W0, W1, i), YP-.0035))], "Keeps the air going through the filter", "groove, then tie rods", "A groove in the frame's lip", [back(.12)], mat="dark", carry="two-hand", made="sheet steel, 4 mm", hands=True)
P[-2].cut.append(loft(fl(inset(IN_I, .075, .0235, -.02, .0235), YP+.0008), fl(inset(IN_I, .075, .0235, -.02, .0235), 1.7908)))   # the drawer's slot, top wall
def on(i, t):                                                                  # a point on side i of the hole, and the way in from it
    a, b = IN_I[i], IN_I[(i+1) % 4]; m = math.dist(a, b); return (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t), (-(b[1]-a[1])/m, 0, (b[0]-a[0])/m)
for j, (i, t) in enumerate(((1, .22), (1, .80), (3, .20), (3, .78))):
    (x, z), d = on(i, t); at = lambda s: (x+d[0]*s, FY(x, z)-.0225, z+d[2]*s); w = WALLS[i]; out = tuple(-v for v in d)
    [q.add.append(rod(at(.0065), d, .0205, .0135)) for q in P if q.pn == w]; drill([w], rod(at(-.01), d, .05, .0062), rod(at(.0115), d, .05, .0096))
    go = [(.10*d[0], -.08, .10*d[2]), tuple(.03*v for v in d)]
    al = (-d[2], 0, d[0]) if i == 3 else (0, 0, 0); al = tuple(.05*v*(1 if al[2] > 0 else -1) for v in al)      # past the motor bracket, then along the wall
    slip = lambda k: [tuple(k*u+v+w for u, v, w in zip(d, al, (0, -.08, 0))), tuple(k*u+v for u, v in zip(d, al)), tuple(k*u for u in d)]      # close along the wall, behind the first vane's edge
    add(f"CH-859@{j}", "Catch nose", "catches", [rod(at(.0145), out, .0145, .006), rod(at(0), out, .006, .006, 0, .002), rod(at(.0117), d, .003, .0092)], "Springs out behind the chest's skin and holds the intake in", "spring", "Its hole", go, mat="yellow", carry="pocket")
    add(f"CH-860@{j}", "Catch spring", "catches", [rod(at(.0149), d, .0065, .0075, .005)], "Pushes the nose out", "spring", "The nose's collar", slip(.014), mat="steel", carry="pocket")
    add(f"CH-861@{j}", "Catch cap", "catches", [rod(at(.0216), d, .006, .0095)], "Shuts the spring in", "thread", "Its thread", slip(.008), mat="brass", carry="pocket", tool="hand", made="brass")
SE, SCc, SB = -.11, -.125, BOT[0]+.014                                          # vane motor: shaft across, out, and where its arm sits
WALLIN = loft(sk([(1.0, 13.4), W1[0], W1[3], (1.0, 14.6)], .1), fl([(1.0, 13.4), W1[0], W1[3], (1.0, 14.6)], 1.5))
MB = V.box(SE-.02, SE+.02, SB+.0205, SB+.066, SCc-.016, SCc+.016)
add("CH-862", "Motor bracket", "vane-motor", [V.box(-.207, SE-.0203, SB+.0205, SB+.106, SCc-.022, SCc+.022)], "Holds the vane motor off the wall", "bolt", "Your hand", [(.05, -.25, 0), (.004, 0, 0)], cut=[WALLIN], mat="frame", carry="pocket", hands=True)
wx = lambda b, c: V.pt(SE-.0303, b, c); drv = V.vec(-1, 0, 0)
screw("H-06060@w", "vane-motor", [wx(SB+.086, SCc+s*.012) for s in (-1, 1)], 6, drv, .060, ["CH-862", WALLS[3]], way=.04, holds="Sunk in the bracket, its thread started by hand")
add("CH-863", "Vane motor", "vane-motor", [MB, V.rod((SE, SB+.021, SCc), (0, -1, 0), .0205, .005)], "Turns all three vanes at once", "bolt", "Its bracket", [(.02, -.25, 0), (.004, 0, 0)], mat="steel", carry="pocket", ready="A sealed gear motor the size of a matchbox; the fan's big motor is the one you build")
screw("H-06050@m", "vane-motor", [V.pt(SE+.02, SB+b, SCc+c) for b, c in ((.028, .0105), (.058, -.0105))], 6, drv, .050, ["CH-863", "CH-862"], way=.04)
s, c = arm(SE, SB+.0005, SCc); add("CH-857@m", "Vane arm", "link", s, "The same arm again, on the motor", "flat on the shaft", "The shaft", [V.vec(0, -.024, -.2), V.vec(0, -.024, 0)], cut=c, mat="steel", carry="pocket")
TIPS = [(p, b+.0095, CV-R) for p, b in zip(PV, BOT)]+[(SE, BOT[0]+.0095, SCc-R)]; mv = lambda q, h: V.pt(q[0], q[1]+h, q[2])
step = lambda a0, h0, a1, h1, c: loft(*[[V.pt(a, h, k) for a, h in ((a0, h0), (a1, h1), (a1, h1+.004), (a0, h0+.004))] for k in (c-.0045, c+.0045)])
t0, t1, t2, t3 = TIPS; FLAT = ((t0[0], t0[0]+.0225), (t1[0]-.013, t1[0]+.010), (t2[0]-.013, t2[0]))      # the bar lies flat over each arm, half a millimetre above it, and climbs only between them
add("CH-864", "Link bar", "link", [V.rod(q, (0, 1, 0), .004, .0085) for q in TIPS]+[step(a, t[1], b, t[1], t[2]) for (a, b), t in zip(FLAT, TIPS)]+[step(f[1], a[1], g[0], b[1], a[2]) for f, g, a, b in zip(FLAT, FLAT[1:], TIPS, TIPS[1:])]+[bar(mv(t0, .002), mv(t3, .002), .009, .004, up=U)], "Joins the three vanes and the motor, so they all move as one", "pins", "It lies on the arms", [V.vec(0, 0, -.2)], cut=[V.rod((a, b-.01, c), (0, 1, 0), .03, .0042) for a, b, c in TIPS], mat="yellow", carry="hand", made="steel strip, bent", hands=True)
for j, (a, b, c) in enumerate(TIPS):
    b += .009*(j == 3)
    add(f"CH-879-L@{j}", "Link pin", "link", [V.rod((a, b+.0043, c), (0, -1, 0), .020, .004), V.rod((a, b+.0043, c), (0, 1, 0), .003, .007)], "A joint of the link", "pin", "Its head", [V.vec(0, .03, 0)], cut=[V.rod((a-.02, b-.0125, c), (1, 0, 0), .04, .0011)], mat="steel", carry="pocket")
    add(f"P-02016@{j}", "split pin", "link", [V.rod((a-.008, b-.0125, c), (1, 0, 0), .016, .001)], "Stops the pin from working out", "split pin", "Its bent legs", [V.vec(0, 0, -.03)] if j == 9 else [V.vec(-.02, 0, 0)], mat="steel", carry="pocket")
# --- fan plate, filter runs, tie rods -----------------------------------------------------------------------------------
FC = max(((min(((b[0]-a[0])*(z-a[1])-(b[1]-a[1])*(x-a[0]))/math.dist(a, b) for a, b in zip(IN_I, IN_I[1:]+IN_I[:1])), x, z) for x in [1.70+.004*i for i in range(25)] for z in [13.9+.01*i for i in range(40)])); FR, FX, FZ = FC; fy = lambda y: (FX, y, FZ)
PL0 = 1.711; add("CH-865", "Fan plate", "plate", [loft(fl(q, PL0), fl(q, YP)) for q in ringof(W0, inset(IN_I, .0265))]+[loft(fl(inset(IN_I, .0265), PL0), fl(inset(IN_I, .0265), YP))], "Back of the box, with one round hole for the fan", "groove, then tie rods", "It drops on the walls' edges", [back(.1)], mat="dark", carry="two-hand",
    cut=[rod(fy(1.6), Y, .3, .196)]+[loft(fl(q, YP-.0037), fl(q, 1.8)) for q in ringof(inset(IN_I, .0028), inset(IN_I, .0072))]+[loft(fl(q, PL0-.1), fl(q, PL0+.0037)) for q in ringof(inset(IN_I, .0028), inset(IN_I, .0072))]+[rod((x, 1.6, z), Y, .3, .0045) for x, z in ROD])      # the same groove in both faces and every hole right through: turned over, it is the other intake's
P.insert(len(P)-1, P.pop())
for j, i in enumerate((1, 3)):
    a, b = [on(i, .5)[0], on(i, .5)[1]]; t = (b[2], -b[0]); q = lambda s0, s1: [(a[0]+b[0]*s+t[0]*l, a[1]+b[2]*s+t[1]*l) for s, l in ((s0, -.30), (s0, .30), (s1, .30), (s1, -.30))]
    add(f"CH-866@{j}", "Filter run", "plate-runs", [loft(fl(q(.0085, .0235), YP), fl(q(.0085, .0235), 1.797)), loft(fl(q(.0235, .034), 1.7915), fl(q(.0235, .034), 1.797))], "A track for the filter drawer to slide in", "bolt", "Your hand, from inside the plate", [(0, .03, 0)], mat="frame")
    screw(f"H-06030@r{j}", "plate-runs", [(a[0]+b[0]*.0165+t[0]*l, PL0, a[1]+b[2]*.0165+t[1]*l) for l in (-.27, .27)], 6, Y, .030, ["CH-865", f"CH-866@{j}"])
for j, (x, z) in enumerate(ROD):
    y1 = FY(x, z)+.0155; long = j in (0, 3); y0 = y1-(.3637 if long else .2760); drill(RAILS, rod((x, 1.6, z), Y, y1-1.6+.0005, .004))
    add(f"CH-867-{'A' if long else 'B'}@{j}", f"{'Long' if long else 'Short'} tie rod", "rods", [rod((x, y0, z), Y, y1-y0, .004)], "Pulls the frame and the plate together, with the walls between them", "thread", "Its thread in the frame", [back(.35)], mat="steel", tool="hand")
    add(f"W-08@{j}", "washer", "rods", [rod((x, PL0-.0018, z), Y, .0016, .008, .0042)], "Spreads the load", "nut", "The rod", [back(.03)], mat="steel", carry="pocket")
    add(f"N-08@{j}", "nut", "rods", [rod((x, PL0-.0085, z), Y, .0065, .0075, .0041)], "Squeezes the box together", "thread", "The rod's thread", [back(.03)], mat="yellow", carry="pocket", tool="torque wrench")
# --- duct ring ------------------------------------------------------------------------------------------------------------
polar = lambda r, a, y: (FX+r*math.cos(math.radians(a)), y, FZ+r*math.sin(math.radians(a)))
LUGS = (45, 135, 225, 315)
lug = lambda a: bar(polar(.168, a, 1.604), polar(.197, a, 1.604), .03, .008, up=Y)
add("CH-868", "Duct ring", "ring", [rod(fy(1.600), Y, PL0-1.600-.0003, .200, .194, m=40), rod(fy(1.703), Y, PL0-1.703-.0003, .212, .199, m=40), *map(lug, LUGS)], "A close round wall, so the blades push air and don't just stir it", "bolt", "Its own weight", [back(.15)], mat="frame", carry="two-hand", cut=[rod(polar(.181, a, 1.5), Y, .2, .0075) for a in LUGS])
screw("H-06016@ring", "ring", [polar(.206, a, 1.703) for a in range(0, 360, 60)], 6, Y, .016, ["CH-868", "CH-865"]); drill(["CH-865"], *[rod(polar(.206, a, 1.6), Y, .3, .003) for a in range(0, 360, 60)])
for a in LUGS: add(f"CH-869@{a}", "Rubber mount", "ring-rubbers", [rod(polar(.181, a, 1.5943), Y, .021, .0072), rod(polar(.181, a, 1.5943), Y, .0054, .011), rod(polar(.181, a, 1.6083), Y, .006, .011)], "Keeps the fan's hum out of the chest", "snap in", "Its waist in the hole", [back(.03)], mat="rubber", carry="pocket", made="rubber round a steel thread")
fits("CH-869", "CH-868", "the rubber's far lip squeezes through its hole")
# --- fan motor: case, coils, magnet drum --------------------------------------------------------------------------------
yr = lambda y0, y1, r, r0=0, m=24: rod(fy(y0), Y, y1-y0, r, r0, m=m)
v3 = lambda r, a, ra, ta, y: (FX+r*ra[0]+a*ta[0], y, FZ+r*ra[2]+a*ta[2]); rb = lambda ra, ta, r0, r1, a, y0, y1: loft(*[[v3(r, s*a, ra, ta, y) for r, s in ((r0, -1), (r1, -1), (r1, 1), (r0, 1))] for y in (y0, y1)])
STAT = [yr(1.505, 1.565, .0543, .045)]
for i in range(6): t = math.radians(60*i); STAT.append(rb((math.cos(t), 0, math.sin(t)), (-math.sin(t), 0, math.cos(t)), .0345, .0462, .006, 1.512, 1.558))
add("CH-870", "Iron core", "coils", STAT, "Six teeth that become magnets when the coils are on", "slide", "The bench", [back(.2)], mat="dark", made="iron sheets, stacked")
spread("CH-871", 6, 0, lambda ra, ta: ([rb(ra, ta, .0365, .0447, .011, 1.507, 1.563)], [rb(ra, ta, .02, .06, .0063, 1.5117, 1.5583)], [tuple(-.02*c-(.2 if j == 1 else 0)*0 for j, c in enumerate(ra))]), "Coil", "coils", "Copper wire: switch the current on and its tooth pulls", "push on", "A tight fit on its tooth", mat="copper", carry="pocket", made="copper wire")
fits("CH-871", "CH-870", "the coil presses onto its iron tooth")
add("CH-872", "Motor case", "case", [yr(1.480, 1.592, .064, .0546), yr(1.588, 1.600, .064, .0115), yr(1.572, 1.589, .026, .0211)], "Holds the core still and the front bearing in line", "press", "It drops over the core", [back(.0), (0, .10, 0)], mat="frame", carry="hand", made="aluminium")
add("CH-402@fan", "Bearing 20×42", "case", [yr(1.5757, 1.5877, .021, .0101)], "Lets the shaft spin and holds it in line", "press", "Its seat", [back(.2)], mat="steel", carry="pocket", tool="mallet", ready="A sealed ball bearing, 42 mm")
add("CH-874", "Fan shaft", "drum", [yr(1.4835, 1.690, .010), yr(1.5635, 1.568, .013)], "Carries the magnets at one end, the blades at the other", "slide", "Your hand", [back(.25)], mat="steel")
KEY = lambda y: [box(FX-.003, FX+.003, y, y+.03, FZ+.0065, FZ+.0123)]; KC = lambda y0, y1: box(FX-.0032, FX+.0032, y0, y1, FZ+.0063, FZ+.0128)
drill(["CH-874"], KC(1.5198, 1.5502), KC(1.6498, 1.6802), rod((FX, 1.691, FZ), (0, -1, 0), .026, .004))
add("CH-759@fan", "Shaft key", "drum", KEY(1.52), "Makes the drum turn the shaft", "key", "Its slot", [(0, -.2, .02), (0, 0, .02)], mat="yellow", carry="pocket")
add("CH-876", "Magnet drum", "drum", [yr(1.507, 1.563, .033, .0102)], "The coils pull these magnets round", "key", "The shaft's collar", [back(.25)], cut=[KC(1.4, 1.6)], mat="red", carry="hand", made="steel and magnets")
def sring(page, y, w): drill(["CH-874"], yr(y-.0002, y+.0016, .02, .0092)); add(f"R-20@{page}", "ring", page, [yr(y, y+.0014, .013, .0093)], "Stops it from sliding off", "spring ring", "Its groove", [w], mat="steel", carry="pocket")
sring("drum", 1.5053, back(.2)); fits("R-20", "CH-874", "the ring opens to pass over the shaft"); fits("R-20", "CH-876", "slides over")
add("CH-402@fanrear", "Bearing 20×42", "motor-shut", [yr(1.4838, 1.4958, .021, .0101)], "The same bearing for the other end", "press", "The shaft", [back(.1)], mat="steel", carry="pocket", ready="A sealed ball bearing, 42 mm")
add("CH-877", "Motor cap", "motor-shut", [yr(1.470, 1.4798, .064), yr(1.4797, 1.496, .026, .0211)], "Shuts the motor and holds the rear bearing", "bolt", "The bearing", [back(.1)], cut=[rod(polar(.04, 270, 1.46), Y, .03, .0048)], mat="frame", made="aluminium")
screw("H-06020@cap", "motor-shut", [polar(.0594, a, 1.470) for a in LUGS], 6, Y, .020, ["CH-877", "CH-872"])
# --- fan ----------------------------------------------------------------------------------------------------------------
sring("hub", 1.6353, (0, .03, 0)); HUBCUT = []
for i in range(7):
    t = math.radians(90/7+360*i/7); ra, ta = (math.cos(t), 0, math.sin(t)), (-math.sin(t), 0, math.cos(t)); HUBCUT += [rb(ra, ta, .0357, .0453, .0128, 1.6397, 1.8), rb(ra, ta, .045, .07, .0073, 1.6397, 1.8)]
add("CH-759@fanhub", "Shaft key", "hub", KEY(1.65), "The same key again", "key", "Its slot", [(0, .06, .02), (0, 0, .02)], mat="yellow", carry="pocket")
add("CH-878-A", "Hub", "hub", [yr(1.637, 1.693, .055, .0102, 28)], "Seven slots, one for each blade", "key", "The spring ring behind it", [(0, .08, 0)], cut=HUBCUT+[KC(1.6, 1.6804)], mat="frame", made="aluminium")
PIT = math.radians(35)
def bladef(ra, ta):
    w = tuple(t*math.cos(PIT)+y*math.sin(PIT) for t, y in zip(ta, Y)); return [rb(ra, ta, .036, .045, .0125, 1.640, 1.6925), rb(ra, ta, .0449, .058, .007, 1.640, 1.6925), bar(v3(.0565, 0, ra, ta, 1.666), v3(.189, 0, ra, ta, 1.666), .005, .055, up=w)], [], [(0, .07, 0)]
spread("CH-878-B", 7, 90/7, bladef, "Fan blade", "blades", "Pushes the air through. Its wide foot can't pull out of the hub", "wide foot in a slot", "Its slot", mat="steel", carry="pocket", made="aluminium", alike=FX)      # both fans turn the same way round, so blades and guard are the same in both
add("CH-878-C", "Nose plate", "nose", [yr(1.6933, 1.6973, .054, .0045)], "Shuts all seven slots and holds the hub on", "bolt", "The screw", [(0, .05, 0)], mat="yellow", carry="pocket")
screw("H-08030@nose", "nose", [fy(1.6973)], 8, (0, -1, 0), .030, ["CH-874", "CH-878-C"])
# --- arms, guard, wiring --------------------------------------------------------------------------------------------------
def armf(ra, ta): return [rb(ra, ta, .0642, .072, .013, 1.545, 1.594), rb(ra, ta, .0715, .192, .009, 1.582, 1.594)], [rod(v3(.181, 0, ra, ta, 1.5), Y, .2, .0032)], [tuple(.12*c for c in ra) if 0 else back(.12)]
spread("CH-879-A", 4, 45, armf, "Fan arm", "arms", "Carries the motor in the middle of the ring", "bolt", "Its rubber mount", mat="frame", carry="hand")
RA = [(math.cos(math.radians(a)), 0, math.sin(math.radians(a))) for a in LUGS]
screw("H-06012@foot", "arms", [polar(.072, a, 1.558) for a in LUGS], 6, [tuple(-c for c in r) for r in RA], .012, ["CH-872"]+[f"CH-879-A@{i}" for i in range(4)], way=.03)
drill([f"CH-869@{a}" for a in LUGS], *[rod(polar(.181, a, 1.5), Y, .2, .003) for a in LUGS]); screw("H-06030@rub", "arms", [polar(.181, a, 1.582) for a in LUGS], 6, Y, .030, [f"CH-879-A@{i}" for i in range(4)])
GR = (.087, .121, .155, .190); hook = []
for a in LUGS: t = a+7.0; hook.append(bar(polar(.150, t, 1.574), polar(.150, t, 1.598), .008, .014, up=RA[LUGS.index(a)])); hook.append(bar(polar(.150, t, 1.5965), polar(.1505, a+3.6, 1.5965), .012, .0035, up=Y))
add("CH-879-B", "Fan guard", "guard", [yr(1.574, 1.578, r, r-.004, 36) for r in GR]+[bar(polar(.084, a, 1.576), polar(.189, a, 1.576), .005, .004, up=Y) for a in (0, 90, 180, 270)]+[bar(polar(.12, a+7, 1.576), polar(.156, a+7, 1.576), .008, .004, up=Y) for a in LUGS], "Keeps cables and fingers out of the blades", "quarter turn", "Four hooks behind the arms", [back(.1)], mat="yellow", carry="hand", made="steel wire", alike=FX)
P[-1].add += hook
wire = lambda a, b, r: rod(a, [q-p for p, q in zip(a, b)], math.dist(a, b)-.0005, r)
CP = inset(IN_I, .040, .1, .1, .048)[0]; cy = lambda y: (CP[0], y, CP[1])
drill(["CH-865"], rod(cy(1.6), Y, .3, .0121))
add("CH-879-C", "Cable pipe", "wiring", [rod(cy(1.385), Y, YP-1.385, .012, .009), rod(cy(1.700), Y, .0107, .016, .009)], "Carries the wires to the back, where the chest's socket waits", "thread", "Its thread in the plate", [back(.1)], mat="frame")
sv, sw, sx = V.pt(SE-.012, SB+.045, SCc-.016), V.pt(-.15, .028, -.2125), V.pt(-.15, -.03, -.218); add("CH-879-D", "Wires", "wiring", [rod(cy(1.372), Y, .44, .005), wire(cy(1.812), sx, .003), wire(sx, sw, .003), wire(sw, sv, .003), wire(cy(1.379), polar(.04, 270, 1.4600), .004), rod(polar(.04, 270, 1.4585), Y, .021, .004)], "One lead to the fan, one to the vane motor", "plug", "The pipe", [back(.5)], mat="rubber", carry="pocket", made="wire")
[fits("CH-879-D", n, "the soft wires are threaded past, not pushed straight") for n in ("CH-865", "CH-866", "CH-990")]; FITS += [("CH-879-D", p.pn, "soft wires, threaded past") for p in P if p.pn.startswith("H-06030@plate")]; fits("CH-879-D", "CH-879-C", "the fan's lead leaves through a notch in the pipe's end")
add("CH-879-E", "Plug", "wiring", [rod(cy(1.350), Y, .034, .020)], "Finds the chest's socket by itself when the intake is pressed in", "quarter turn", "The pipe's end", [back(.1)], cut=[rod(cy(1.366), Y, .1, .0055)], mat="yellow", carry="pocket", ready="A sealed connector, 40 mm across"); fits("CH-879-E", "CH-879-D", "the wires end inside the plug")
# --- filter drawer, seal --------------------------------------------------------------------------------------------------
F0, F1 = Dw(.0245), Dw(.0385, .089, .030); y0, y1 = YP+.0015, 1.7900
add("CH-873", "Filter drawer", "drawer", [loft(fl(q, y0), fl(q, y1)) for q in ringof(F0, F1)]+[loft(fl(q, 1.7862), fl(q, y1)) for q in ringof(Dw(.038, .0885, .0295), Dw(.045, .096, .037))], "Slides out of the top, so the filter can be cleaned", "slide", "The bench; at last, the chest's own edge over it", [tuple(.95*c for c in lean)], mat="frame", carry="two-hand", made="aluminium", cut=[loft(fl(q, 1.735), fl(q, 1.775)) for q in [[(m[0]+a, m[1]+b) for m in [((IN_I[2][0]+IN_I[3][0])/2, (IN_I[2][1]+IN_I[3][1])/2)] for a, b in ((-.05, -.06), (.05, -.034), (.05, .02), (-.05, -.006))]]], hands=True)
IN = Dw(.0392, .0897, .0307)
# Load the loose drawer from behind before sliding it down the runs.
wy = [back(.065)]
add("CH-879-G", "Stone mesh", "drawer", [loft(fl(IN, 1.7818), fl(IN, 1.7858))], "Stops stones and birds", "slide", "The drawer's edge", wy, mat="dark", carry="hand", made="woven wire")
add("CH-879-H", "Filter", "drawer", [loft(fl(IN, 1.738), fl(IN, 1.7814))], "Folded paper: stops dust", "slide", "The drawer", wy, mat="ivory", carry="hand", made="folded paper")
add("CH-879-J", "Wire spring", "drawer", [loft(fl(q, 1.7335), fl(q, 1.7376)) for q in ringof(IN, Dw(.0432, .0937, .0347))], "Springs into the drawer and holds the filter down", "spring wire", "It pushes outwards", wy, mat="yellow", carry="pocket", made="spring wire")
[fits(n, "CH-873", "goes into the drawer from behind, before the drawer slides in") for n in ("CH-879-G", "CH-879-H", "CH-879-J")]
[fits(n, "CH-858", "turned aside: the vanes swing open to let this past") for n in ("CH-859",)]
add("CH-879-K", "Rubber seal", "seal", [loft(sq(q, .0002), sq(q, .0082)) for q in ringof(mix(.265), mix(.125))], "Presses on the chest's skin, so no air sneaks round the frame; turned over, it fits the other intake", "groove", "Its groove", [tuple(-.05*v for v in N)], mat="rubber", carry="hand", made="rubber")

T = lambda what: f"{what} first."
PAGES = [Page("frame", "The ochre frame", "lay out", "bench", "Lay out the four ochre frame pieces first.", "A slanted picture frame, face down", waits=[]),
    Page("frame-keys", "Corner keys", "bolts, small wrench", "bench", "Fit the four corner keys first.", "The corners lock: pick it up and nothing moves"),
    Page("strap", "Pull strap", "screw in", "bench", "Fit the pull strap first.", "A dark loop at the bottom edge"),
    Page("vane-rail", "Three round feet", "mallet, then two screws", "bench", "Fit the lower vane rail first.", "Three bronze holes in a row", waits=["frame-keys"]),
    Page("vanes", "Three vanes", "stand up", "bench", "Stand the three vanes in their feet first.", "Arm, then vane: each turns with a finger"),
    Page("vane-top", "The other ends", "push on", "bench", "Fit the upper vane rail first.", "Dark bars in an ochre frame: it looks like the intake already"),
    Page("walls", "A box round them", "slide", "bench", "Stand the four box walls in the frame first.", "The mouth gets a throat", waits=["vane-top", "strap"]),
    Page("vane-motor", "Vane motor", "bolts, long wrench", "bench", "Fit the vane motor first.", "A small motor in the corner", waits=["walls"]),
    Page("link", "One bar for all", "pin", "bench", "Pin the link bar to the vane arms first.", "Four arms on one yellow bar"),
    Page("try-vanes", "Work the vanes", "push and pull", "bench", "Push the link bar and try the vanes first.", "All three open and shut together", waits=["link"], kind="test", extra=10),
    Page("plate-runs", "Fan plate and filter runs", "bolts, small wrench", "bench", "Bolt the filter runs to the fan plate first.", "A plate with a big round hole and two tracks", waits=[]),
    Page("catches", "Spring catches", "wind in", "bench", "Fit the four spring catches first.", "Press a yellow nose: it jumps back out", waits=["walls"]),
    Page("ring", "Duct ring", "bolts, all round", "bench", "Bolt on the duct ring first.", "A short round tunnel", waits=["plate-runs"]),
    Page("ring-rubbers", "Rubber mounts", "squeeze in", "bench", "Push in the four rubber mounts first.", "Four black dots", waits=["ring"]),
    Page("rods", "Pull it together", "nuts, torque wrench", "bench", "Tighten the four tie rods first.", "The box goes stiff", waits=["try-vanes", "catches", "ring"]),
    Page("coils", "Six coils", "push on", "bench", "Push the six coils onto the iron core first.", "A copper flower", waits=[]),
    Page("case", "Motor case", "mallet", "bench", "Press the core into the motor case first.", "The copper disappears into a case"),
    Page("drum", "Magnet drum", "key and ring", "bench", "Fit the magnet drum to the shaft first.", "Key, drum, ring", waits=[]),
    Page("motor-shut", "Shut the motor", "bolts, small wrench", "bench", "Shut the fan motor first.", "The magnets tug at your hand on the way in", waits=["case", "drum"]),
    Page("hub", "Hub", "key and slide", "bench", "Slide the hub onto the shaft first.", "It drags a little: magnets"),
    Page("blades", "Seven blades", "drop in, one by one", "bench", "Slide the seven blades into the hub first.", "A fan grows, blade by blade"),
    Page("nose", "Nose plate", "one big screw", "bench", "Screw on the nose plate first.", "One plate holds all seven"),
    Page("arms", "Hang the fan", "bolts, small wrench", "bench", "Bolt the fan into the duct ring first.", "It floats on rubber", waits=["nose", "ring-rubbers", "rods"]),
    Page("try-fan", "Spin it", "spin", "bench", "Spin the fan by hand first.", "It runs on for ten seconds, tick by tick, and touches nothing", kind="test", extra=12),
    Page("guard", "Fan guard", "quarter turn", "bench", "Turn the fan guard onto the arms first.", "Click: safe to touch"),
    Page("wiring", "Pipe and plug", "plug", "bench", "Fit the cable pipe and plug first.", "Two wires go in, one plug comes out"),
    Page("drawer", "Filter drawer", "slide", "bench", "Slide in the filter drawer first.", "Mesh, paper, wire: then it drops in from the top", waits=["rods"]),
    Page("seal", "Seal", "press", "bench", "Press the rubber seal into the frame first.", "A black line all round: done", waits=["frame-keys"])]
for p in P:
    if p.page == "plate": p.page = "plate-runs"
ids = [g.id for g in PAGES]; P.sort(key=lambda p: ids.index(p.page))
def frontskin():
    far = inset(IN_I, -.25); return [loft(sk(q, -.012), sk(q, 0)) for q in ringof(far, IN_I)]
SOCK = rod(cy(1.20), Y, .149, .026)
FIXED = frontskin()+[box(1.36, 2.18, 1.12, 1.20, 13.4, 14.8), rod((1.55, 1.20, 13.85), Y, .024, .018), rod((1.60, 1.20, 14.30), Y, .024, .018), SOCK]
for p in list(P):
    if p.pn.startswith("CH-859"): FITS += [(p.pn, f"neighbour {i}", "the nose springs in as it passes the skin's edge") for i in (1, 2, 3, 4)]
FITS = [*FITS, *[(f"CH-859@{k}", "neighbour 2", "a sprung nose: the opening's edge pushes it back as the intake goes in, and it jumps out behind") for k in range(4)]]
FITS.extend((n, "CH-873-L", why) for n, receiver, why in list(FITS) if receiver == "CH-873")
SUB = kit.Sub("intake", "Intake (one of two)", ((851, 879), (981, 990)), (1.359, 2.181, 1.349, 2.13, 13.499, 14.701), PAGES, P, fits=FITS, fixed=FIXED, mount=[(0, .75, 0)], view=(35, 20), units=2, second="mirror")
def turning():
    every = [q for p in P for q in p.placed]; ok = {frozenset(f[:2]) for f in FITS if not f[2].startswith("turned aside")}; bad = set(); base = lambda q: q.key.split("@")[0]
    def go(move, rest, label):
        for m in move:
            for r in rest:
                if frozenset((m.key, r.key)) not in ok and kit.meet(m, r, budget=300): bad.add(f"{label}: {m.key} meets {r.key}")
    pivots = {f"CH-857@{i}": V.pt(p, 0, CV) for i, p in enumerate(PV)} | {f"CH-858@{i}": V.pt(p, 0, CV) for i, p in enumerate(PV)} | {"CH-857@m": V.pt(SE, 0, SCc)}
    slide = {"CH-864"} | {f"{n}@{j}" for n in ("CH-879-L", "P-02016") for j in range(4)}; still = [q for q in every if q.key not in pivots and q.key not in slide]
    for d in range(-35, 36, 5):
        t = math.radians(d); off = V.vec(R*math.sin(t)*-1, 0, R*(1-math.cos(t)))
        A = [Spin(q, pivots[q.key], U, -d) for q in every if q.key in pivots]; e = A[0].turn(V.pt(PV[0], 0, CV-R), A[0].a); off = tuple(a-b for a, b in zip(e, V.pt(PV[0], 0, CV-R)))
        B = [Spin(q, (0, 0, 0), Z, 0, off) for q in every if q.key in slide]; S = [q for q in still if q.key != "CH-863"]; go(A+B, S, f"vanes {d+35} deg"); go(B, A+[q for q in still if q.key == "CH-863"], f"link {d+35} deg")
        for i, a in enumerate(A): go([a], [b for b in A[i+1:] if base(b) == base(a) == "CH-858"], f"vanes {d+35} deg")
    rot = {"CH-874", "CH-876", "CH-878-A", "CH-878-C", "H-08030@nose0", "R-20@hub", "R-20@drum", "CH-759@fan", "CH-759@fanhub"} | {f"CH-878-B@{i}" for i in range(7)}
    near = [q for q in every if q.key not in rot and q.piece.page in ("coils", "case", "ring", "ring-rubbers", "arms", "guard", "motor-shut", "drawer", "plate-runs")]
    second = [q for p in kit.other(SUB).pieces for q in p.placed]
    for name, all_ in (("fan", every), ("second fan", second)):
        for d in range(5, 60, 9): go([Spin(q, fy(0), Y, d) for q in all_ if q.key in rot], near if all_ is every else [q for q in second if q.key in {n.key for n in near}], f"{name} {d} deg")
    print("  Vanes through 70 degrees and the fan through a full turn: "+("clear" if not bad else "")); [print("  FAIL", b) for b in sorted(bad)]; return bad
def panels(sub, path, groups, across=2, size=(1250, 960)):
    """One picture from several: (title, view, {part number: offset}). A part number without its @ means every place of it; `out` spreads a ring of pieces away from the middle."""
    from PIL import Image
    ims = []
    for n, (title, view, off, *more) in enumerate(groups):
        keep = {}; only = set()
        for p in sub.pieces:
            o = off.get(p.pn, off.get(p.was, off.get(kit.short(p.pn))))
            if o is None: continue
            only.add(p.pn); keep[p] = p.apart; p.apart = tuple(o(p) if callable(o) else o)
        im = os.path.join(os.environ.get("TMPDIR", "/tmp"), f"{sub.name}-{n}.jpg"); kit.draw(sub, im, 1, only=only, view=view, size=size, title=title, fit=more[0] if more else .6, extra=more[1] if len(more) > 1 else ()); ims.append(Image.open(im).copy()); os.remove(im)
        for p, a in keep.items(): p.apart = a
    w, h = size; pic = Image.new("RGB", (w*across, h*math.ceil(len(ims)/across)), (255, 255, 255))
    for n, im in enumerate(ims): pic.paste(im, (n % across*w, n//across*h))
    pic.save(path, quality=82)
def out(c, r, y=0, ax=(0, 2)):
    """Offset away from the point c by r, and y along the build direction."""
    def f(p):
        q = p.placed[0]; m = [(a+b)/2 for a, b in zip(q.lo, q.hi)]; d = [m[i]-c[i] if i in ax else 0 for i in range(3)]; k = r/max(1e-6, math.hypot(*d)); return [d[i]*k+(y if i == 1 else 0) for i in range(3)]
    return f
def pictures():
    c, f = (1.77, 2, 14.1), (FX, 0, FZ); B = lambda y, x=0, z=0: (x, y, z); fold = lambda s: V.vec(*s)
    panels(SUB, os.path.join(kit.HERE, "intake-apart.jpg"), [
        ("1  Ochre frame and vanes, seen from behind", (215, 18), {**{n: out(c, .07, .30) for n in RAILS}, "CH-879-K": B(.17), "CH-852": out(c, .07, .08), **{p.pn: out(c, .07, 0) for p in P if p.pn.startswith("H-06012@frame")}, "CH-853": B(-.02, 0, -.06), "H-06030@straps0": B(-.02, 0, .02),
            "CH-985": B(-.02, 0, -.17), "CH-855": lambda p: B(-.02, 0, -.09) if "@b" in p.pn else B(-.02, 0, .10), "CH-857@0": B(-.10, 0, -.04), "CH-857@1": B(-.10, 0, -.04), "CH-857@2": B(-.10, 0, -.04), "CH-858": B(-.02), "CH-986": B(-.02, 0, .17), "H-06050@vane-railb0": B(-.14, 0, -.17), "H-06050@vane-railb1": B(-.14, 0, -.17), "H-06050@vane-topt0": B(-.14, 0, .17), "H-06050@vane-topt1": B(-.14, 0, .17)}),
        ("2  Box, catches and the vanes' drive, seen from behind", (215, 18), {**{n: out(c, .20) for n in WALLS}, "CH-859": out(c, .02), "CH-860": out(c, -.02), "CH-861": out(c, -.06), "CH-862": B(-.02, .12), "CH-863": B(-.02, .22, .03), "H-06050@vane-motorw0": B(-.02, .30), "H-06050@vane-motorw1": B(-.02, .30), "H-06050@vane-motorm0": B(-.02, .33, .03), "H-06050@vane-motorm1": B(-.02, .33, .03), "CH-857@m": B(-.02, .22, -.04), "CH-857@0": B(.10), "CH-857@1": B(.10), "CH-857@2": B(.10), "CH-864": B(-.08, 0, -.12), "CH-879-L": B(-.08, 0, -.05), "P-02016": B(-.08, 0, -.17),
            "CH-866": B(-.30), "CH-865": B(-.44), "H-06030@plate-runsr00": B(-.52), "H-06030@plate-runsr01": B(-.52), "H-06030@plate-runsr10": B(-.52), "H-06030@plate-runsr11": B(-.52), "CH-867-A": B(-.62), "CH-867-B": B(-.62), "W-08": B(-.68), "N-08": B(-.72)}, .66, [([polar(.196, a, PL0-.442) for a in range(0, 360, 12)], (34, 34, 36))]),
        ("3  Fan and its motor, seen from in front", (42, 16), {"CH-879-B": B(-.62), "CH-877": B(-.36), "H-06020": B(-.42), "CH-402@fanrear": B(-.29), "R-20@drum": B(-.21), "CH-876": B(-.18), "CH-759@fan": B(-.12, 0, .07), "CH-874": B(-.02), "CH-870": B(.12), "CH-871": out(f, .05, .12), "CH-402@fan": B(.17), "CH-872": B(.24), "CH-879-A": out(f, .05, .28), **{p.pn: out(f, .10, .28) for p in P if p.pn.startswith("H-06012@arms")}, **{p.pn: out(f, .05, .20) for p in P if p.pn.startswith("H-06030@arms")},
            "R-20@hub": B(.36), "CH-759@fanhub": B(.38, 0, .07), "CH-878-A": B(.46), "CH-878-B": out(f, .07, .46), "CH-878-C": B(.60), "H-08030": B(.68), "CH-869": out(f, .02, .92), "CH-868": B(1.02), "H-06016": B(.94)}, .66),
        ("4  Filter drawer; pipe and plug", (215, 18), {"CH-873": B(0), "CH-879-G": B(-.14), "CH-879-H": B(-.24), "CH-879-J": B(-.34), "CH-879-C": B(-.10, .16, -.12), "CH-879-D": B(-.10, .16, -.22), "CH-879-E": B(-.20, .16, -.12)}, .5)])
    kit.draw(SUB, os.path.join(kit.HERE, "intake-together.jpg"), 0, names=False, size=(1100, 900), view=(28, 14))
    a, b = os.path.join(os.environ.get("TMPDIR", "/tmp"), "a.jpg"), os.path.join(kit.HERE, "intake-together.jpg"); from PIL import Image
    kit.draw(SUB, a, 0, names=False, size=(1100, 900), view=(222, 20), title="and from behind"); w = Image.new("RGB", (2200, 900)); w.paste(Image.open(b), (0, 0)); w.paste(Image.open(a), (1100, 0)); w.save(b, quality=84); os.remove(a)
if __name__ == "__main__":
    print(f"fan centre {FX:.3f}, {FZ:.3f}, room {FR:.3f}; vane {LEN:.3f} long"); kit.check(SUB) if "quick" in sys.argv else None; turning()
    if "draw" in sys.argv: pictures(); sys.argv.remove("draw")
    if "quick" not in sys.argv: kit.main(SUB)
