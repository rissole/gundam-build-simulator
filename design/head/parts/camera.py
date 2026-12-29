#!/usr/bin/env python3
"""The head's camera with its lamp ring and turning mount: the robot's right eye; the left one is the same parts again at X-0.30. Page: camera.md.
Run: see kit.py. `more` holds the camera's own checks (turning, leaves, lead, bayonet). v is forward from the turning axis, u to the right, w up from the lens middle."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import box, prism, rod, Shape, Piece, Page, Sub, Placed, turned
AX, AY, LZ, PL = .30, .41, 16.36, 16.204                          # turning axis, lens middle, top of the bridge plate
X, Y, Z, O = (1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, 0)
R = math.radians
# --- what moves in the game, t from 0 to 1 ---------------------------------------------------------------------------
TURN_END, FOCUS_WAY, RING_END, PITCH, TEETH = 30.0, .010, 24.0, .002, 110
def TURN(t): return (2*t-1)*TURN_END                              # degrees about the upright axis, 0.5 is straight ahead; + looks to the robot's left
def FOCUS(t): return FOCUS_WAY*t                                  # metres the lens group stands forward
def IRIS(t): return RING_END*t                                    # degrees of the slot ring, 0 open, 1 closed to a hole of 8 mm
def SCREW(t): return FOCUS(t)/PITCH*360                           # degrees of the focus screw: five turns
def WORM(t): return TURN(t)*TEETH                                 # degrees of the worm
# the iris: pivot circle, leaf's inner and outer edge, pivot to drive pin, leaf's ends in degrees from its pivot
RP, RI, RO, TAIL, A0, A1, HOLE, LEAVES = .044, .0265, .0415, .012, -8, 100, .004, 8
PHI = math.degrees(2*math.asin((RI-HOLE)/(2*RP)))                 # how far a leaf swings from open to closed
def spin(p, c, a): x, y = p[0]-c[0], p[1]-c[1]; k, s = math.cos(R(a)), math.sin(R(a)); return c[0]+k*x-s*y, c[1]+s*x+k*y
def drive(phi): return spin((RP, -TAIL), (RP, 0), phi)
SLOT = (drive(0), spin(drive(PHI), (0, 0), -RING_END))            # ends of the first slot, in the ring's own frame. The ring turns with the leaves
def LEAF(t):
    """Degrees every leaf has swung about its own pin with the ring at IRIS(t): where the drive pin lies on the middle line of its slot."""
    a, b = (spin(p, (0, 0), IRIS(t)) for p in SLOT); lo, hi = -1., PHI+1
    off = lambda f: (b[0]-a[0])*(drive(f)[1]-a[1])-(b[1]-a[1])*(drive(f)[0]-a[0]); s = off(lo) > 0
    for _ in range(40): m = (lo+hi)/2; lo, hi = (m, hi) if (off(m) > 0) == s else (lo, m)
    return (lo+hi)/2
# --- shapes ----------------------------------------------------------------------------------------------------------
def at(u, v, w=0): return AX+u, AY+v, LZ+w
def pol(r, a): return r*math.cos(R(a)), r*math.sin(R(a))
def T(v0, v1, r, r0=0, c=(0, 0), r2=None, m=36): return rod(at(c[0], v0, c[1]), Y, v1-v0, r, r0, r2, m=m)      # round the lens axis
def U(z0, z1, r, r0=0, c=(0, 0), r2=None, m=30): return rod((AX+c[0], AY+c[1], z0), Z, z1-z0, r, r0, r2, m=m)  # round the turning axis
def B(u0, u1, v0, v1, z0, z1): return box(AX+u0, AX+u1, AY+v0, AY+v1, z0, z1)
def PY(pts, v0, v1): return prism([(AX+u, LZ+w) for u, w in pts], "y", AY+v0, AY+v1)
def line(pts, r): return kit.pipe([at(*p) for p in pts], r, m=8)
def glass(v0, v1, r, front, back, n=5):
    """A lens: its edge from v0 to v1, its faces bulging by front and back (minus: hollow)."""
    f, g = AY+v1, AY+v0
    def cap(s): k = (r*r+s*s)/(2*abs(s)); return k
    kf, kb = cap(front), cap(back)
    def depth(p):
        x, y, z = p[0]-AX, p[1], p[2]-LZ; q = x*x+z*z; v = r-math.sqrt(q)
        v = min(v, kf-math.sqrt(q+(y-(f+front-kf))**2)) if front > 0 else min(v, f-y, math.sqrt(q+(y-(f+front+kf))**2)-kf)
        return min(v, kb-math.sqrt(q+(y-(g-back+kb))**2)) if back > 0 else min(v, y-g, math.sqrt(q+(y-(g-back-kb))**2)-kb)
    def ring(e, s, k, way, j): a = r*j/n; h = math.sqrt(k*k-a*a)-(k-abs(s)); return [(AX+a*math.cos(2*math.pi*i/36), e+way*math.copysign(h, s), LZ+a*math.sin(2*math.pi*i/36)) for i in range(37)]
    A = [ring(f, front, kf, 1, j) for j in range(n+1)]; C = [ring(g, back, kb, -1, j) for j in range(n+1)]
    fs = [("soft", [a[i], a[i+1], b[i+1], b[i]]) for S in (A, C) for a, b in zip(S, S[1:]) for i in range(36)]+[("soft", [A[n][i], A[n][i+1], C[n][i+1], C[n][i]]) for i in range(36)]
    return Shape((AX-r, g-max(back, 0), LZ-r), (AX+r, f+max(front, 0), LZ+r), depth, fs)
def gear(o, d, wide, n, m, phase=0, bore=0, span=None):
    """Spur teeth, n to the full round of module m, about d through o; phase: degrees to the middle of a tooth. span: (from, to) degrees keeps a sector of it, bore its inner radius."""
    e, f = ((1, 0, 0), (0, 0, 1)) if d == Y else ((1, 0, 0), (0, 1, 0)); r = n*m/2; root, tip = r-1.1*m, r+.95*m; half = math.pi*m/4*.97; T20 = math.tan(R(20)); p = 2*math.pi/n; f0 = R(phase)
    mid, wid = (R((span[0]+span[1])/2), R((span[1]-span[0])/2)) if span else (0, 9)
    def depth(q):
        q = [a-b for a, b in zip(q, o)]; x, y, h = kit._dot(q, e), kit._dot(q, f), kit._dot(q, d); rr = math.hypot(x, y); t = math.atan2(y, x); a = (t-f0+p/2) % p-p/2
        v = max(root-rr, min(tip-rr, (half-(rr-r)*T20-abs(rr*math.sin(a)))*.94)); v = min(v, h, wide-h, rr-bore if bore else 9)
        return min(v, (wid-abs((t-mid+math.pi) % (2*math.pi)-math.pi))*bore) if span else v
    P = lambda rr, a, h: tuple(o[i]+rr*math.cos(a)*e[i]+rr*math.sin(a)*f[i]+h*d[i] for i in range(3)); fs = []
    for i in range(n):
        a = f0+i*p
        if span and abs((a-mid+math.pi) % (2*math.pi)-math.pi) > wid-p/2: continue
        s, w = (half+1.1*m*T20)/root, (half-.95*m*T20)/tip; Q = [(root, a-s), (tip, a-w), (tip, a+w), (root, a+s), (root, a+p-s)]
        fs += [("soft", [P(*g, 0), P(*h, 0), P(*h, wide), P(*g, wide)]) for g, h in zip(Q, Q[1:])]
        for h in (0, wide): fs += [[P(*g, h) for g in Q[:4]], [P(bore, a-s, h), P(root, a-s, h), P(root, a+p-s, h), P(bore, a+p-s, h)]]
    ends = [mid+wid*s for s in (-1, 1)] if span else [0, math.pi/2, math.pi, 3*math.pi/2]; pts = [P(q, a+0*mid, h) for h in (0, wide) for q in (bore, tip) for a in ends+([mid] if span else [])]
    if not span: pts = [tuple(o[i]+s*tip*e[i]+u*tip*f[i]+h*d[i] for i in range(3)) for s in (1, -1) for u in (1, -1) for h in (0, wide)]
    shape = kit._hull(pts, depth, fs)
    if hasattr(rod(o, d, wide, tip), "spec"):
        # Drawings omit the bore wall. For manufacture walk one continuous
        # perimeter, closing the two ends of a sector through the bore.
        perimeter = []
        for i in range(n):
            a = f0+i*p
            if span and abs((a-mid+math.pi) % (2*math.pi)-math.pi) > wid-p/2:
                continue
            perimeter += [(root,a-s), (tip,a-w), (tip,a+w), (root,a+s)]
        if span:
            # The tooth at phase is in the middle, so the loop wraps
            # across the two end faces. Start at the first sector edge.
            perimeter.sort(key=lambda point:(point[1]-mid+math.pi) % math.tau)
            perimeter = [(root,mid-wid), *perimeter, (root,mid+wid)]
        outside = [[P(rr,a,h) for rr,a in perimeter] for h in (0,wide)]
        inside = [[P(bore,a,h) for _,a in perimeter] for h in (0,wide)]
        shape.spec = ("faces", annulus(outside, inside, bool(span)))
    return shape


def annulus(outer, inner, sector):
    faces = []
    for u, v in (outer, inner, *zip(outer,inner)):
        for i in range(int(sector),len(u)):
            faces.append([u[i-1],u[i],v[i],v[i-1]])
    if sector:
        for i in (0,-1):
            faces.append([outer[0][i],outer[1][i],inner[1][i],inner[0][i]])
    return faces


class Kitbag(list):
    def add(s, *a, **k): q = Piece(*a, **k); s.append(q); return q
P = Kitbag(); add = P.add
HEAD = {"H": (.0045, .006), "L": (.0048, .0042)}
def screws(tag, page, pts, d, mm, job, hosts, low=False, sunk=False, apart=None, way=None, mat="yellow"):
    """M6 cap screws, under side of the head at pts, driven along d (one way, or one a screw); cuts their holes in the hosts, and with sunk their heads' room."""
    D = [d]*len(pts) if not isinstance(d[0], tuple) else list(d); k = "L" if low else "H"; r, h = HEAD[k]; n = mm/1000; back = lambda e: tuple(-c for c in e)
    for p, e in zip(pts, D):
        for g in hosts: g.cut += [rod(tuple(a-.0005*b for a, b in zip(p, e)), e, n+.0015, .003, m=10)]+([rod(p, back(e), .03, r+.0008, m=14)] if sunk else [])
    for i, e in enumerate(dict.fromkeys(D)):
        ps = [p for p, g in zip(pts, D) if g == e]
        add(f"{k}-06{mm:03d}@{tag}{i or ''}", f"Cap screw M6 x {mm}"+(", low head" if low else ""), page, [rod(ps[0], back(e), h, r, m=12), rod(ps[0], e, n, .003, m=10)], job, "M6 thread", "its thread, turned in by hand", way=[way or tuple(-(n+.02)*c for c in e)],
            at=[tuple(a-b for a, b in zip(p, ps[0])) for p in ps], tool="torque wrench", mat=mat, carry="pocket", apart=apart)
MOTOR = "HD-620"; BOUGHT = "motor, gears of 0.3 mm teeth and turn counter, greased and sealed for life"
def motor(tag, page, o, d, side, job, apart, way):
    """The one geared motor all three drives share: its face at o, shaft along d, its two ears along side. Returns the places of its screws."""
    o, b = tuple(o), tuple(-c for c in d); e = [tuple(a+s*.017*c for a, c in zip(o, side)) for s in (1, -1)]; back = lambda p, q: tuple(a+q*c for a, c in zip(p, b))
    # Only the turning motor receives a transverse hole for the worm pin.
    stock = MOTOR+"-T" if tag=="turn" else MOTOR
    add(f"{stock}@{tag}", "Geared motor", page, [rod(back(o, .003), b, .043, .012, m=24), rod(o, b, .003, .012, m=24), kit.bar(back(e[0], .0015), back(e[1], .0015), .010, .003, d), *[rod(q, b, .003, .005, m=16) for q in e], rod(o, d, .020, .003, m=12)], job, "two screws through its ears", "its shaft in the hole",
        way=[way], cut=[rod(tuple(a-.01*c for a, c in zip(q, d)), d, .02, .0031, m=10) for q in e], mat="dark", made="steel can, magnets and copper inside", ready=BOUGHT, carry="pocket", apart=apart); return [back(q, .003) for q in e]

# ==== 1 foot ==========================================================================================================
RISE = .0865
def looppath(deg, n=28):
    """Middle line of the main lead with the camera turned by deg: from the socket one flat turn inside the foot's hub, out behind under the saddle, up into the housing. The turn opens or closes so that its length stays."""
    def turn(k): return [(k*(.0110+.0100*i/n), 270-(360+deg)*(1-i/n)+deg, 16.2055+.0280*i/n) for i in range(n+1)]
    P3 = lambda q: [(AX+r*math.cos(R(a)), AY+r*math.sin(R(a)), z) for r, a, z in q]
    size = lambda q: sum(math.dist(a, b) for a, b in zip(q, q[1:])); want = size([(AX+(.0110+.0100*i/n)*math.cos(R(270-360*(1-i/n))), AY+(.0110+.0100*i/n)*math.sin(R(270-360*(1-i/n))), 16.2055+.0280*i/n) for i in range(n+1)]); lo, hi = .5, 1.6
    for _ in range(40): m = (lo+hi)/2; lo, hi = (m, hi) if size(P3(turn(m))) < want else (lo, m)
    q = P3(turn(lo)); far = kit.turned((AX, AY, 0), Z, deg); go_ = lambda p: tuple(a+b for a, b in zip(kit._mv(far[0], p), far[1]))
    return [(*q[0][:2], 16.2005), *q, *[go_(at(0, v, w)) for v, w in ((-.0240, -.1160), (-.0290, -.1105), (-RISE, -.1105), (-RISE, -.0580), (-.0795, -.0580))]]
def loop(deg): return kit.pipe(looppath(deg), .0022, m=8)
LUGS = (60, 180, 300)
def lug(a): c, s = math.cos(R(a)), math.sin(R(a)); q = lambda r, t: (AX+r*c-t*s, AY+r*s+t*c); return prism([q(.030, -.0062), q(.0432, -.0062), q(.0432, .0062), q(.030, .0062)], "z", 16.180, 16.1915)
foot = add("HD-601", "Camera foot", "foot", [U(16.180, PL, .0345, .0152), U(PL, 16.211, .0620, .0152), U(16.211, 16.2145, .0335, .0258), U(16.2145, 16.2400, .030, .0258), *map(lug, LUGS)], "locks the camera on the bridge plate and carries the bearings", "three lugs under the bridge plate, a turn of 30 degrees", "lies on the bench on its lugs", way=[(0, 0, .15)], cut=[U(16.197, 16.22, .0186), U(16.2015, 16.2032, .0196), U(16.18, 16.215, .0062, c=(0, -.052))], mat="dark", made="aluminium, turned and milled, black", apart=(0, 0, -.10))
add("HD-602", "Main cable with its socket", "foot", [U(16.180, 16.197, .015, .0085), U(16.190, 16.2015, .0145), U(16.1975, 16.2014, .0182)]+kit.pipe([(AX+r*math.cos(R(a)), AY+r*math.sin(R(a)), z) for r, a, z in []], .002)+loop(0)+[B(-.0057, .0057, -.0990, -.0830, LZ-.0945, LZ-.0835)], "brings current and pictures through the hollow middle", "its flat finds a step, a spring ring over it", "lies in the step", way=[(0, 0, .12)], mat="green", ready="sealed contacts", made="plastic, contacts inside", carry="pocket", apart=(0, 0, .02))
add("R-38", "Spring ring 38", "foot", [U(16.2016, 16.2031, .0194, .0165)], "keeps the socket down when the bridge's plug is pushed on from below", "springs into its groove", "springs into its groove", way=[(0, 0, .08)], mat="steel", made="spring steel", carry="pocket", apart=(0, 0, .04))
add("HD-603", "Camera lock pin", "foot", [U(16.193, 16.212, .004, c=(0, -.052), m=16), U(16.212, 16.2145, .006, c=(0, -.052), m=16), rod((AX, AY-.054, 16.2132), (0, -1, 0), .020, .0013, m=10)], "drops into the plate's hole so the foot can't turn back; its handle lifts it out", "runs in the foot, pressed down by its spring", "stands in its hole", way=[(0, 0, .06)], mat="yellow", carry="pocket", apart=(0, -.03, .03))
add("HD-604", "Lock spring", "foot", [U(16.2146, 16.2255, .0048, .0032, c=(0, -.052), m=14)], "pushes the lock pin down", "squeezed under its cap", "stands on the pin", way=[(0, 0, .06)], mat="steel", made="spring steel", carry="pocket", apart=(0, -.03, .05))
cap = add("HD-605", "Pin cap", "foot", [U(16.211, 16.2285, .0065, c=(0, -.052), m=20), B(-.0205, .0205, -.0565, -.0475, 16.211, 16.2155)], "holds spring and pin, with a slot for the handle", "two screws into the foot", "sits over the spring", way=[(0, 0, .06)], cut=[U(16.205, 16.2262, .0062, c=(0, -.052), m=16), B(-.0018, .0018, -.07, -.054, 16.2105, 16.2275)], mat="frame", made="aluminium", carry="pocket", apart=(0, -.03, .08))
screws("cap", "foot", [(AX+s*.0150, AY-.052, 16.2155) for s in (1, -1)], (0, 0, -1), 10, "hold the pin cap", [cap, foot], low=True, apart=(0, -.03, .10))
STOP = 30+math.degrees(2*math.asin(.0040/.0525))                  # the stop pin of 8 mm and the stop bolts of 8 mm touch at exactly 30 degrees
add("HD-607", "Stop bolt", "foot", [U(16.205, 16.211, .003, c=pol(.0525, a), m=12) if k else U(16.211, 16.232, .004, c=pol(.0525, a), m=18) for a in (90+STOP,) for k in (0, 1)], "stops the camera 30 degrees to each side", "M6 thread into the foot", "its thread", way=[(0, 0, .06)], at=[O], around=(2, (AX, AY, 0), Z, -2*STOP), mat="yellow", made="steel with a rubber sleeve", carry="pocket", apart=(0, .04, .04))
foot.cut += [U(16.204, 16.22, .003, c=pol(.0525, 90+s*STOP), m=12) for s in (1, -1)]
# ==== 3 turning table =================================================================================================
table = add("HD-608", "Turning table", "table", [U(16.2130, 16.238, .046, .039), U(16.2345, 16.238, .0395, .0362), U(16.238, 16.246, .0605, .0362), B(-.086, -.044, -.044, .020, 16.238, 16.246)], "carries the camera round on the foot", "on two bearings", "lies on the bench", way=[(0, 0, .18)], cut=[U(16.20, 16.2345, .039), U(16.2130, 16.2146, .0400), U(16.23, 16.25, .0362)], mat="dark", made="aluminium, black", apart=(0, 0, .19))
add("HD-609", "Table bearing", "table", [U(16.2146, 16.2245, .039, .030)], "lets the table turn without rocking; two, one on the other", "pressed into the table, spring ring under them", "the press fit", way=[(0, 0, -.10)], at=[(0, 0, .010), O], mat="steel", ready="ground balls in sealed races, 60 by 78 by 10", tool="mallet", carry="pocket", apart=(0, 0, .09))
add("R-78", "Spring ring 78", "table", [U(16.2131, 16.2145, .0399, .0360)], "keeps both bearings in the table", "springs into its groove", "springs into its groove", way=[(0, 0, -.12)], mat="steel", made="spring steel", carry="pocket", apart=(0, 0, .07))
add("HD-610", "Stop pin", "table", [U(16.218, 16.2455, .004, c=(0, .0525), m=16)], "meets the stop bolts", "press fit in the table", "the press fit", way=[(0, 0, .05)], mat="steel", tool="mallet", carry="pocket", apart=(0, .05, .24))
table.cut.append(U(16.23, 16.25, .004, c=(0, .0525), m=16))
add("HD-611", "Ring nut", "table", [U(16.2346, 16.2400, .0345, .030)], "holds the table down on the foot", "thread 60 mm wide on the foot", "its thread", way=[(0, 0, .08)], cut=[B(-.04, -.032, -.003, .003, 16.23, 16.25), B(.032, .04, -.003, .003, 16.23, 16.25)], mat="yellow", carry="pocket", tool="torque wrench", apart=(0, 0, .23))
# ==== 4 worm drive ====================================================================================================
WU, WZ = -.0625, 16.224
seg = add("HD-606", "Gear segment", "worm", [gear((AX, AY, 16.211), Z, .0250, TEETH, .001, 180, .0475, (144.7, 215.3))], "stands still; the worm walks along its teeth and takes the camera round", "two screws from under the foot", "slides in under the table and lies on the foot", way=[(-.09, 0, 0)], mat="brass", made="bronze", carry="pocket", apart=(-.06, 0, .02))
screws("segment", "worm", [(AX+pol(.0508, a)[0], AY+pol(.0508, a)[1], 16.2087) for a in (152, 208)], Z, 20, "hold the gear segment", [seg, foot], low=True, sunk=True, apart=(-.06, 0, -.16))
def H(v0, v1, r, r0=0, m=18): return rod((AX+WU, AY+v0, WZ), Y, v1-v0, r, r0, m=m)
br = add("HD-612", "Worm bracket", "worm", [B(-.0860, -.0425, -.042, -.036, 16.2120, 16.238), B(-.0740, -.0535, .0135, .0195, 16.214, 16.238)], "holds motor and worm at the segment", "three screws through the table", "held up by hand", way=[(0, 0, 0), (-.06, 0, 0)][1:], cut=[H(-.05, -.03, .0080), H(.01, .03, .0050), rod((AX, AY, 16.2), Z, .04, .0586, m=48)], mat="frame", made="aluminium", carry="pocket", apart=(-.12, 0, .10))
br.add.append(B(-.0860, -.0740, -.042, .0195, 16.229, 16.238)); br.cut[-1] = U(16.20, 16.2375, .0586, m=48)
screws("bracket", "worm", [(AX-.080, AY-.020, 16.246), (AX-.080, AY+.004, 16.246)], (0, 0, -1), 16, "hold the worm bracket under the table", [table, br], apart=(-.12, 0, .26))
add("HD-613", "Worm bush", "worm", [H(.0130, .0195, .0050, .003)], "far bearing of the worm", "press fit in the bracket", "the press fit", way=[(0, .05, 0)], mat="brass", made="bronze", tool="mallet", carry="pocket", apart=(-.12, .07, .10))
add("HD-614", "Worm", "worm", [H(-.0345, -.0100, .0058, .0031), H(-.0100, .0100, .0052, 0), H(.0100, .0190, .003)]+[H(-.0095+i*.00314, -.0095+i*.00314+.0015, .0074, .004) for i in range(6)], "one turn of it moves the segment on by one tooth", "wound in from behind; cross pin to the motor's shaft", "its nose in the bush", way=[(0, -.09, 0)], mat="steel", made="steel, hardened", carry="pocket", cut=[rod((AX+WU-.02, AY-.0270, WZ), X, .04, .0015, m=8)], apart=(-.17, 0, .10))
c25 = (math.cos(R(25)), 0, -math.sin(R(25))); m1 = motor("turn", "worm", (AX+WU, AY-.042, WZ), Y, c25, "turns the worm", (-.12, -.10, .10), (0, -.09, 0))
screws("turn", "worm", m1, Y, 8, "hold the turning motor", [br], apart=(-.12, -.17, .10))
add("D-03012", "Pin 3×12", "worm", [rod((AX+WU-.006, AY-.0270, WZ), X, .012, .0015, m=8)], "makes motor and worm turn as one", "a push fit through both", "the push fit", way=[(-.04, 0, 0)], mat="yellow", carry="pocket", tool="mallet", apart=(-.21, -.03, .10))
next(p for p in P if p.pn == MOTOR+"-T@turn").cut.append(rod((AX+WU-.02, AY-.0270, WZ), X, .04, .0015, m=8))
# ==== 5 lens tube and its glasses =====================================================================================
IM, FM, SC = (0, .061), (.0262, -.0665), (0, -.066)               # iris motor, focus motor, focus screw, seen from the front (u, w)
GR = .0765                                                        # guide rods at u = +-GR
tube = add("HD-615", "Lens tube", "lens", [T(0, .046, .046, .0355), T(0, .004, .0357, .022), T(.004, .019, .0357, .0262), T(.019, .0335, .0357, .0302), T(.0335, .0435, .0357, .0342), T(.046, .053, .0665, .0355), PY([(-.024, .055), (.024, .055), (.024, .0695), (.010, .0735), (-.010, .0735), (-.024, .0695)], .046, .053), PY([(-.0105, -.060), (.0105, -.060), (.0105, -.0765), (-.0105, -.0765)], .046, .053)]+[PY([(s*.060, -.009), (s*.0838, -.009), (s*.0838, .009), (s*.060, .009)], .046, .053) for s in (1, -1)], "holds the three small glasses and slides on the two rods", "two bushes on the guide rods", "stands on the bench, open end up", way=[(0, .20, 0)], cut=[T(.04, .06, .0062, c=IM)]+[T(.04, .06, .0072, c=(s*GR, 0)) for s in (1, -1)]+[T(.04, .06, .0070, c=SC)], mat="dark", made="aluminium, black", apart=(0, -.02, 0))
rise = lambda d: (0, d, 0)
add("HD-616", "Small glass", "lens", [glass(.0065, .0115, .026, .0024, .0024)], "the last one before the picture board; thick, bulging both ways", "between step and spacer", "lies on the tube's step", way=[rise(.12)], mat="glass", made="glass", carry="pocket", apart=rise(.05))
add("HD-617", "Narrow spacer", "lens", [T(.0115, .019, .026, .0238)], "keeps the first two glasses apart", "squeezed between them", "stands on the small glass", way=[rise(.12)], mat="brass", made="brass", carry="pocket", apart=rise(.07))
add("HD-618", "Hollow glass", "lens", [glass(.0190, .0270, .030, -.0030, -.0015)], "spreads the light again; thin in the middle", "between two spacers", "lies on spacer and step", way=[rise(.12)], mat="glass", made="glass", carry="pocket", apart=rise(.095))
add("HD-619", "Wide spacer", "lens", [T(.0270, .0355, .030, .0275)], "keeps the next two glasses apart", "squeezed between them", "stands on the hollow glass", way=[rise(.12)], mat="brass", made="brass", carry="pocket", apart=rise(.115))
add("HD-621", "Middle glass", "lens", [glass(.0355, .0415, .034, .0040, -.0015)], "gathers what comes through the iris", "under the retaining ring", "lies on the spacer", way=[rise(.12)], mat="glass", made="glass", carry="pocket", apart=rise(.14))
add("HD-622", "Glass ring 71", "lens", [T(.0415, .0480, .0355, .0310)], "presses all three glasses together", "fine thread in the tube", "its thread", way=[rise(.12)], cut=[T(.0410, .0438, .0335)]+[kit.bar(at(-.04, .0475), at(.04, .0475), .003, .003, Y)], mat="yellow", made="brass", carry="pocket", apart=rise(.165))
# ==== 6 leaves ========================================================================================================
LV, LT = .0578, .0004                                             # first leaf's rear face, and from one leaf to the next
base = add("HD-623", "Iris base", "leaves", [T(.053, .0575, .0665, .0268), T(.0575, .0665, .0665, .0556)], "carries the eight leaves, each on its own pin", "clamped under the front barrel by its four screws", "two small studs in the lens tube", way=[rise(.12)], cut=[T(.052, .070, .0150, c=IM, m=30)]+[T(.0525, .058, .00135, c=pol(RP, 45*i), m=8) for i in range(8)]+[T(.0652, .0664, .0572, .05)], mat="dark", made="aluminium, black", apart=rise(.20))
base.add += [T(.0505, .053, .002, c=(s*.0605, .012), m=10) for s in (1, -1)]; tube.cut += [T(.0503, .054, .0021, c=(s*.0605, .012), m=10) for s in (1, -1)]
def leafshape():
    out = []; n = 9; st = (A1-A0)/n
    for i in range(n):
        a, b = A0+i*st, A0+(i+1)*st; k = 1/math.cos(R(st/2)); out.append(PY([pol(RI*(1 if i % 1 else 1), a), pol(RI, b), pol(RO, b), pol(RO, a)], LV, LV+.0003))
    out += [T(LV, LV+.0003, .0030, c=(RP, 0), m=12), PY([(RP-.002, .001), (RP-.0010, -TAIL), (RP+.0015, -TAIL-.0013), (RP+.0028, .001)], LV, LV+.0003)]
    return out+[T(LV-.0042, LV, .0012, c=(RP, 0), m=8), T(LV+.0003, LV+.0044, .0012, c=(RP, -TAIL), m=8)]
leaf = add("HD-624", "Iris leaf", "leaves", leafshape(), "eight of them close the hole; each lies on the last", "its rear pin turns in the base, its front pin runs in the slot ring", "its pin in the base", way=[rise(.10)], mat="steel", made="spring steel, 0.3 mm, two pins riveted in", carry="pocket", apart=rise(.235))
def leafmove(i, phi):
    """Where leaf i stands: swung phi about its pin, set round the lens, lifted to its level."""
    a, q = turned(at(RP, 0), (0, -1, 0), phi); b, r = turned(at(0, 0), (0, -1, 0), 45*i); return kit._mm(b, a), tuple(x+y+z for x, y, z in zip(kit._mv(b, q), r, (0, i*LT, 0)))
leaf.placed = [Placed(leaf, leafmove(i, 0)[1], leafmove(i, 0)[0]) for i in range(LEAVES)]
# ==== 7 slot ring: the hand closes the hole ===========================================================================
ring = add("HD-625", "Slot ring", "iris", [gear(at(0, .0612), Y, .0036, 108, .001, 90, .0452), T(.0612, .0648, .0455, .0268)], "eight slanting slots push eight pins: turn the ring and the hole closes", "runs in the iris base under its spring ring", "lies on the leaves, every pin in a slot", way=[rise(.08)], mat="brass", made="bronze", carry="pocket", apart=rise(.265))
for i in range(LEAVES):
    a, b = (spin(p, (0, 0), 45*i) for p in SLOT); ring.cut += [kit.bar(at(a[0], .063, a[1]), at(b[0], .063, b[1]), .0027, .010, Y)]+[T(.058, .068, .00135, c=c, m=8) for c in (a, b)]
add("R-113", "Spring ring 113", "iris", [T(.0653, .0663, .0568, .0535)], "keeps the slot ring in the base", "springs into its groove", "springs into its groove", way=[rise(.08)], cut=[T(.06, .07, .0150, c=IM, m=30)], mat="steel", made="spring steel", carry="pocket", apart=rise(.285))
# ==== 8 iris motor ====================================================================================================
m2 = motor("iris", "irismotor", at(IM[0], .046, IM[1]), Y, X, "turns the slot ring", (0, -.10, .06), rise(-.08))
screws("iris", "irismotor", m2, Y, 8, "hold the iris motor", [tube], low=True, apart=(0, -.16, .06))
tube.cut += [T(.045, .054, .003, c=(s*.017, IM[1]), m=10) for s in (1, -1)]
add("HD-626", "Pinion, 14 teeth", "irismotor", [gear(at(IM[0], .0600, IM[1]), Y, .0052, 14, .001, 90+180/14, .003)], "half a turn of it closes the iris", "pressed on the motor's shaft", "a tight fit on the shaft", way=[rise(.06)], mat="steel", made="hardened steel", carry="pocket", tool="mallet", apart=(0, .265, .05))
# ==== 9 front barrel, middle lamps, two glasses =======================================================================
W4 = (45, 135, 225, 315)
bar1 = add("HD-627", "Front barrel", "barrel", [T(.0665, .0725, .0665, .0445), T(.0725, .0880, .0665, .0605), T(.0880, .0940, .0820, .0605), T(.0940, .1290, .0820, .0772), T(.0940, .1050, .0775, .0735)], "carries the big front glass and slides in the lamp ring", "four long screws through the iris base into the lens tube", "sits on the iris base", way=[rise(.14)], mat="dark", made="aluminium, black", apart=rise(.34))
bar1.add += [T(.0725, .0880, .0074, c=pol(.0600, a), m=16) for a in W4]
TAIL_AT = pol(.0610, 115)
bar1.cut += [T(.066, .0672, .0150, c=IM, m=30)]
screws("barrel", "barrel", [at(pol(.0600, a)[0], .0725, pol(.0600, a)[1]) for a in W4], (0, -1, 0), 25, "hold front barrel, iris and lens tube together", [bar1, base, tube], low=True, sunk=True, apart=rise(.40))
bar1.cut += [kit.bar(at(pol(.042, 115)[0], .0685, pol(.042, 115)[1]), at(pol(.0635, 115)[0], .0685, pol(.0635, 115)[1]), .005, .005, Y)]
for g in (base, tube): g.cut.append(T(.040, .0670, .0019, c=TAIL_AT, m=10))
board = add("HD-628", "Middle lamps", "barrel", [T(.0666, .0690, .0444, .0275)]+[T(.0690, .0715, .0022, c=pol(.0350, 22.5+45*i), m=10) for i in range(8)]+kit.pipe([at(pol(.0430, 115)[0], .0680, pol(.0430, 115)[1]), at(TAIL_AT[0], .0680, TAIL_AT[1]), at(TAIL_AT[0], .0420, TAIL_AT[1])], .0014, m=8), "eight small lamps round the hole: the bright middle of the eye", "a snug fit in the barrel, under the glass's ring", "clicks into the barrel", way=[rise(-.05)], mat="ochre", ready="lamps soldered on a round board", made="plastic board, lamps", carry="pocket", apart=rise(.31))
add("HD-629", "Second glass", "barrel", [glass(.0745, .0800, .044, .0050, .0008)], "covers iris and lamps and gathers their light", "in its holder", "lies in its holder", way=[rise(.12)], mat="glass", made="glass", carry="pocket", apart=rise(.445))
add("HD-630", "Glass holder", "barrel", [T(.0725, .0745, .0470, .0400), T(.0745, .0860, .0470, .0441), T(.0800, .0830, .0442, .0415)], "holds the second glass over the lamps", "thread 94 mm wide in the barrel's floor", "stands on the barrel's floor", way=[rise(.12)], mat="dark", made="aluminium, black", carry="pocket", apart=rise(.43))
add("OR-1503", "Round seal 150", "barrel", [T(.1050, .1080, .0768, .0738)], "keeps rain out behind the front glass", "squeezed under the front glass", "lies on its step", way=[rise(.10)], mat="rubber", made="rubber", carry="pocket", apart=rise(.475))
add("HD-631", "Front glass", "barrel", [glass(.1080, .1170, .0768, .0110, -.0060)], "the eye itself, 0.15 across", "under its ring", "lies on its seal", way=[rise(.10)], mat="glass", made="glass, amber coat", carry="hand", apart=rise(.51))
add("HD-632", "Glass ring 154", "barrel", [T(.1172, .1285, .0772, .0750)], "presses the front glass on its seal", "fine thread in the front barrel", "its thread", way=[rise(.10)], cut=[kit.bar(at(-.09, .1280), at(.09, .1280), .004, .003, Y)], mat="yellow", made="brass", carry="hand", apart=rise(.555))
# ==== 10 rear plate with the picture board ============================================================================
CELL, FL = (90, 210, 330), (.0555, -.0400)                          # screws of the board plate; hole for the focus motor's lead
rear = add("HD-633", "Rear plate", "sensor", [T(-.050, -.042, .0840)], "rear end of the works: rods, focus drive and picture board stand on it", "a snug fit in the housing", "lies on the bench", way=[rise(-.10)], cut=[T(-.0501, -.0428, .0095, c=SC), T(-.0500, -.0488, .0101, c=SC), T(-.06, -.03, .0078, c=SC), T(-.06, -.03, .0062, c=FM), T(-.06, -.03, .010, c=(-.050, .042)), T(-.06, -.03, .005, c=FL), B(-.0075, .0075, -.06, -.03, LZ-.0055, LZ+.0055)], mat="dark", made="aluminium, black", apart=rise(-.13))
add("HD-634", "Set spring", "sensor", [T(-.042, -.0360, .0062, .0040, c=pol(.030, a), m=14) for a in CELL[:1]], "pushes the board's plate away from the rear plate", "squeezed round its screw", "stands on the rear plate", way=[rise(.06)], around=(3, at(0, 0), Y, 120), mat="steel", made="spring steel", carry="pocket", apart=rise(-.105))
cell = add("HD-635", "Board plate", "sensor", [T(-.0360, -.0320, .0370)], "three screws tilt and shift it until the picture is sharp in every corner", "three screws against three springs", "stands on the springs", way=[rise(.08)], cut=[B(-.0075, .0075, -.05, -.02, LZ-.0055, LZ+.0055)], mat="steel", made="aluminium", carry="pocket", apart=rise(-.085))
screws("cell", "sensor", [at(pol(.030, a)[0], -.0320, pol(.030, a)[1]) for a in CELL], (0, -1, 0), 16, "set the board's plate", [cell, rear], low=True, apart=rise(-.035))
add("HD-636", "Camera picture board", "sensor", [B(-.018, .018, AY*0-.0318, -.0298, LZ-.0165, LZ+.0165), B(-.012, .012, -.0299, -.0270, LZ-.009, LZ+.009), B(-.006, .006, -.0820, -.0317, LZ-.004, LZ+.004)], "turns the picture into signals", "four spring lips of the plate; its stem goes through both plates", "clicks on to its plate", way=[rise(.08)], mat="green", ready="picture chip soldered on its board", made="plastic board, chip", carry="pocket", apart=rise(-.06))
# ==== 11 rods and yoke ================================================================================================
def part(g, mid, wide):
    """What of a ring round the lens axis lies within wide degrees to each side of mid."""
    r = math.hypot(g.hi[0]-AX, 0)
    def ang(p): return abs((math.degrees(math.atan2(p[2]-LZ, p[0]-AX))-mid+180) % 360-180)
    def depth(p): return min(g.depth(p), R(wide-ang(p))*max(.02, math.hypot(p[0]-AX, p[2]-LZ))*.6)
    fs = [f for f in g.faces if ang([sum(v[i] for v in f[1])/len(f[1]) for i in range(3)]) < wide]
    shape = kit._hull([v for f in fs for v in f[1]], depth, fs)
    if hasattr(g, "spec"):
        # Use exact angular endpoints for the two square end faces.
        n = math.ceil(2*wide/5)
        def wall(radius):
            return [[at(radius*math.cos(a), y-AY, radius*math.sin(a))
                     for a in (R(mid-wide+2*wide*i/n) for i in range(n+1))]
                    for y in (g.lo[1],g.hi[1])]
        section = g.spec[3]
        shape.spec = ("faces", annulus(wall(section[0][1]), wall(section[-1][1]), True))
    return shape
GUIDES = [(GR, 0), pol(.0785, 55), (-GR, 0), pol(.0785, 235)]     # two guide the glasses, all four carry the yoke
add("HD-638", "Slide bush", "rods", [T(.0380, .0560, .0072, .0050, c=(GR, 0), m=20)], "lets the lens tube slide on the rod", "press fit in the tube's ear", "the press fit", way=[rise(-.06)], at=[O, (-2*GR, 0, 0)], mat="brass", made="bronze", tool="mallet", carry="pocket", apart=(0, -.05, 0))
nut = add("HD-640", "Focus nut", "rods", [T(.0260, .0530, .0070, .0040, c=SC, m=20)], "climbs along the focus screw and takes the glasses with it", "press fit in the tube's lower ear", "the press fit", way=[rise(-.06)], mat="brass", made="bronze", tool="mallet", carry="pocket", apart=(0, -.05, -.03))
yoke = add("HD-637", "Yoke half", "rods", [part(T(.0700, .0800, .0850, .0688, m=72), 27.5, 89.5)], "front end of the works; two halves, so it goes round the glasses", "a screw into each of two rods", "held by hand until its rods go in", way=[(.10*math.cos(R(27.5)), 0, .10*math.sin(R(27.5)))], around=(2, at(0, 0), Y), mat="dark", made="aluminium, black", apart=(.10*math.cos(R(27.5)), .05, .10*math.sin(R(27.5))))
yoke.cut += [T(.0690, .0810, .0030, c=c, m=10) for c in GUIDES]
add("HD-639", "Guide rod", "rods", [T(-.0420, .0700, .0050, c=GUIDES[0], m=16), T(.0700, .0790, .0030, c=GUIDES[0], m=10)], "two guide the glasses, all four carry the yoke", "its own M6 thread in the yoke, a screw through the rear plate", "its thread", way=[rise(-.17)], at=[(u-GR, 0, w) for u, w in GUIDES], cut=[T(-.043, -.030, .003, c=GUIDES[0], m=10)], mat="steel", made="steel, ground", carry="pocket", apart=(0, -.02, 0))
screws("rods", "rods", [at(u, -.0457, w) for u, w in GUIDES], Y, 12, "hold the rear plate on the rods", [rear], low=True, sunk=True, apart=rise(-.20))
# ==== 12 focus drive: turn the wheel by hand, then its motor ============================================================
m3 = motor("focus", "focus", at(FM[0], -.0420, FM[1]), (0, -1, 0), (math.cos(R(40)), 0, math.sin(R(40))), "turns the wheel", (.10, -.06, -.12), (0, .021, 0))
fm = P[-1]; fm.way = [(.05, .021, -.12), (0, .021, 0), O]
screws("focus", "focus", [(q[0], AY-.0458, q[2]) for q in m3], Y, 6, "hold the focus motor, from behind the plate", [rear, fm], low=True, sunk=True, apart=(.10, -.20, -.12))
add("HD-641", "Focus screw", "focus", [T(-.0645, .0525, .0040, c=SC, m=16), T(-.0428, -.0408, .0065, c=SC, m=16)], "one turn moves the glasses 2 mm", "through the bearing in the rear plate, into the nut", "its thread in the nut", way=[rise(-.14)], mat="steel", made="steel, ground", carry="pocket", apart=(0, -.24, -.06))
add("HD-642", "Focus bearing", "focus", [T(-.0488, -.0428, .0095, .0040, c=SC, m=20)], "carries the screw and takes its push", "pressed into the rear plate, spring ring behind it", "the press fit", way=[rise(-.08)], mat="steel", ready="ground balls in sealed races, 8 by 19 by 6", tool="mallet", carry="pocket", apart=(0, -.27, -.06))
add("R-19", "Spring ring 19", "focus", [T(-.0499, -.0489, .0100, .0075, c=SC, m=20)], "keeps the bearing in the plate", "springs into its groove", "springs into its groove", way=[rise(-.08)], mat="steel", made="spring steel", carry="pocket", apart=(0, -.29, -.06))
add("HD-643", "Wheel, 32 teeth", "focus", [gear(at(SC[0], -.0570, SC[1]), Y, .0050, 32, .001, 90, .0040)], "turn it with a finger and the glasses walk 10 mm", "a flat on the screw, a nut behind it", "sits on the screw's flat", way=[rise(-.08)], mat="brass", made="bronze", carry="pocket", apart=(0, -.31, -.06))
add("N-08@focus", "Nut M8", "focus", [rod(at(0, -.0570, SC[1]), (0, -1, 0), .0065, .0075, .0040, m=6)], "holds the wheel", "M8 thread on the screw", "its thread", way=[rise(-.07)], mat="yellow", carry="pocket", tool="torque wrench", apart=(0, -.335, -.06))
add("HD-644", "Pinion, 20 teeth", "focus", [gear(at(FM[0], -.0570, FM[1]), Y, .0050, 20, .001, 90+9, .0030)], "the last wheel in: it ties the hand-turned one to the motor", "pressed on the motor's shaft", "a tight fit on the shaft", way=[rise(-.06)], mat="steel", made="hardened steel", carry="pocket", tool="mallet", apart=(.10, -.25, -.12))
def soft(pn, name, page, pts, job, joint, ap, r=.0018): return add(pn, name, page, line(pts, r), job, joint, "clicks on its contacts", way=[ap], mat="green", made="plastic round copper", carry="pocket", apart=ap)
E1, E2, E3, E4 = (-.0420, .0340), (.0460, -.0340), pol(.0540, 100), (-.0220, -.0490)      # where the leads end on the signal board
# Include the lamp branch before Piece measures and places the cable.
add("HD-645", "Iris cable", "focus", line([(0, -.0003, .0610), (0, -.0100, .0600), (TAIL_AT[0], -.0100, TAIL_AT[1]), (-.0490, -.0400, .0410), (E1[0], -.0600, E1[1]), (E1[0], -.0840, E1[1])], .0018) + line([(TAIL_AT[0], .0440, TAIL_AT[1]), (TAIL_AT[0], -.0100, TAIL_AT[1])], .0019), "current for the iris motor and the middle lamps", "two plugs in front, one behind", "clicks on its contacts", way=[(-.10, -.12, .10)], mat="green", made="plastic round copper", carry="pocket", apart=(-.10, -.12, .10))
soft("HD-646", "Focus cable", "focus", [(.0262, .0042, -.0665), (.0262, .0085, -.0665), (.0555, .0085, -.0540), (.0565, -.0100, -.0420), (.0555, -.0420, -.0400), (E2[0], -.0620, E2[1]), (E2[0], -.0840, E2[1])], "current for the focus motor", "a plug at each end", (.16, -.06, -.06))
# ==== 13 saddle =======================================================================================================
def Q(pts, v0, v1): return prism([(AX+u, z) for u, z in pts], "y", AY+v0, AY+v1)
saddle = add("HD-647", "Saddle", "saddle", [B(-.036, .036, -.045, .045, 16.2460, 16.2535), Q([(-.036, 16.2535), (-.0227, 16.2535), (-.0176, 16.2635), (-.036, 16.2635)], -.045, .045), Q([(.036, 16.2535), (.0227, 16.2535), (.0176, 16.2635), (.036, 16.2635)], -.045, .045)], "its groove takes the housing's rail; the cable runs out under it", "four low screws into the turning table", "lies on the table over the cable", way=[(0, 0, .10)], cut=[B(-.0035, .0035, -.05, .010, 16.24, 16.2525), U(16.24, 16.2525, .0255)], mat="frame", made="aluminium", carry="pocket", apart=(0, 0, .30))
screws("saddle", "saddle", [(AX+a*.030, AY+b*.030, 16.2575) for a in (1, -1) for b in (1, -1)], (0, 0, -1), 20, "hold the saddle on the table", [saddle, table], low=True, sunk=True, apart=(0, 0, .37))
add("D-06014", "Pin 6×14", "saddle", [U(16.2465, 16.2605, .003, c=(.0125, -.0405), m=12)], "stops the housing's rail exactly over the axis", "press fit in the saddle", "the press fit", way=[(0, 0, .05)], mat="steel", tool="mallet", carry="pocket", apart=(0, 0, .34)); saddle.cut.append(U(16.24, 16.256, .003, c=(.0125, -.0405), m=12))
# ==== 14 housing ======================================================================================================
def rib(v):
    ring = T(v, v+.0030, .1010, .0945, m=48)
    segment = part(ring, 90, 143)
    # The diagram hides the ends of the fin. Cut the exact 74-degree wedge
    # out of the complete ring when the modeller needs a watertight solid.
    if hasattr(ring, "spec"):
        half = .15*math.tan(R(37))
        wedge = PY([(0,0),(-half,-.15),(half,-.15)], v-.001,v+.004)
        segment.spec = ("cut",ring.spec,[wedge.spec])
    return segment
YS = (25, 148, 205, 328); TUN = pol(.0895, 100)
shell = add("HD-648", "Camera housing", "housing", [T(-.100, .070, .0950, .0845, m=48), T(.070, .090, .0950, .0855, m=48), T(.0830, .0900, .0985, .0945, m=48), *[rib(-.090+.012*i) for i in range(13)],
    Q([(-.022, 16.2540), (.022, 16.2540), (.0172, 16.2635), (-.0172, 16.2635)], -.0370, .045), B(-.0172, .0172, -.0370, .045, 16.2634, 16.2690)], "closes round the works and carries away their heat; its rail slides into the saddle", "dovetail on the saddle, two clamp screws; four low screws hold the works", "its rail lies in the saddle", way=[rise(.14)],
    cut=[B(-.0060, .0060, -.11, -.0820, 16.25, 16.29), rod(at(TUN[0], -.062, TUN[1]), Y, .16, .0026, m=10), rod(at(TUN[0], -.110, TUN[1]), Y, .055, .0026, m=10)][:2]+[kit.bar(at(pol(.080, 100)[0], -.0590, pol(.080, 100)[1]), at(pol(.0915, 100)[0], -.0590, pol(.0915, 100)[1]), .006, .006, Y)], mat="ivory", made="aluminium, cast", carry="hand", apart=(0, -.05, .30))
out = lambda a, r, v: at(pol(r, a)[0], v, pol(r, a)[1])
screws("works", "housing", [out(a, .0905, .0750) for a in YS], [(-math.cos(R(a)), 0, -math.sin(R(a))) for a in YS], 16, "hold the works in the housing", [shell, yoke], low=True, sunk=True)
for k_ in range(4): P[-4+k_].apart = tuple(a+b for a, b in zip((0, -.05, .30), [.12*c for c in (math.cos(R(YS[k_])), 0, math.sin(R(YS[k_])))]))
YH = [kit.turned(at(0, 0), Y, 180)]                                # the yoke's second half has the first one's holes turned half round
yoke.cut += [rod(out(a+180, .0950, .0750), (math.cos(R(a)), 0, math.sin(R(a))), .024, .003, m=10) for a in YS]
screws("clamp", "housing", [(AX+.0360, AY+v, 16.2580) for v in (.012, -.012)], (-1, 0, 0), 16, "press the rail into its groove", [saddle], apart=(.14, 0, .20))
# ==== 15 lamp ring ====================================================================================================
A6, S4 = [60*i+10 for i in range(6)], (45, 135, 225, 315)
carrier = add("HD-649", "Lamp carrier", "lamps", [T(.0902, .0937, .0975, .0832, m=48), T(.0937, .1220, .0856, .0832, m=48), T(.0937, .1220, .0975, .0950, m=48), T(.0937, .0985, .0872, .0856, m=48), T(.0937, .0985, .0950, .0935, m=48)], "a round trough for the lamps; the big glass slides through its middle", "four low screws into the housing", "sits on the housing's front", way=[rise(.12)], cut=[T(.0937, .0986, .0055, c=pol(.0903, a), m=14) for a in S4]+[T(.0935, .0985, .0843, .08, m=48), rod(at(TUN[0], .08, TUN[1]), Y, .03, .0026, m=10)], mat="dark", made="aluminium, black", apart=rise(.40))
screws("carrier", "lamps", [at(pol(.0903, a)[0], .0937, pol(.0903, a)[1]) for a in S4], (0, -1, 0), 12, "hold the lamp carrier", [carrier, shell], low=True, apart=rise(.47))
add("OR-164", "Wiper 164", "lamps", [T(.0937, .0983, .0842, .0819, m=48)], "wipes the sliding barrel and keeps dust out", "squeezed into its groove", "springs into its groove", way=[rise(.10)], mat="rubber", made="rubber", carry="pocket", apart=rise(.44))
soft("HD-654", "Lamp ring cable", "lamps", [(TUN[0], .0975, TUN[1]), (TUN[0], -.0590, TUN[1]), (E3[0], -.0640, E3[1]), (E3[0], -.0840, E3[1])], "current for the ring of lamps", "threaded through the housing's wall, a plug at each end", (0, .33, .10))
strip = add("HD-651", "Camera lamp strip", "lamps", [part(T(.0986, .1001, .0934, .0874, m=72), A6[0], 27)]+[T(.1001, .1022, .0018, c=pol(.0903, A6[0]+d), m=8) for d in (-20, -7, 7, 20)], "four amber lamps; six strips make the ring", "their ends touch and pass the current on, the reflector holds them down", "lies on the carrier's two ledges", way=[rise(.10)], around=(6, at(0, 0), Y), mat="green", ready="lamps soldered on a bent board", made="plastic board, lamps", carry="pocket", apart=rise(.52))
add("HD-652", "Reflector", "lamps", [T(.1002, .1015, .0948, .0858, m=48), T(.1015, .1078, .0868, .0858, m=48), T(.1015, .1078, .0948, .0938, m=48)], "throws all light forward", "snug in the trough, under the light guide", "lies on the strips", way=[rise(.10)], cut=[T(.099, .104, .0026, c=pol(.0903, a+d), m=10) for a in A6 for d in (-20, -7, 7, 20)], mat="ivory", made="plastic, white", carry="pocket", apart=rise(.56))
add("HD-653", "Light guide", "lamps", [T(.1080, .1222, .0947, .0859, m=48), T(.1222, .1254, .0972, .0834, m=48)], "makes one even ring of light out of 24 lamps", "under the rim", "lies on the reflector", way=[rise(.10)], mat="ochre", made="plastic, clear amber", carry="hand", apart=rise(.61))
add("HD-655", "Lamp rim", "lamps", [T(.1080, .1256, .1005, .0977, m=48), T(.1256, .1295, .1005, .0935, m=48)], "closes the lamp ring", "fine thread round the carrier", "its thread", way=[rise(.10)], mat="steel", made="aluminium, bright", carry="hand", apart=rise(.66))
# ==== 16 signal board =================================================================================================
PIL, PLUGS = (45, 200, 335), [E1, E2, E3, E4, (0, -.0580)]
add("HD-657", "Pillar", "signal", [T(-.0750, -.0500, .0045, c=pol(.0565, PIL[0]), m=6), T(-.0500, -.0430, .0030, c=pol(.0565, PIL[0]), m=10), T(-.0805, -.0750, .0025, c=pol(.0565, PIL[0]), m=10)], "carries the signal board; its split head snaps through", "M6 thread into the rear plate", "its thread", way=[rise(-.06)], at=[at(a[0]-b[0]-AX, -AY, a[1]-b[1]-LZ) for a in [pol(.0565, k) for k in PIL] for b in [pol(.0565, PIL[0])]], mat="brass", made="brass", carry="pocket", apart=(0, -.20, .20)); rear.cut += [T(-.0505, -.0420, .003, c=pol(.0565, a), m=10) for a in PIL]
sig = add("HD-656", "Signal board", "signal", [T(-.0770, -.0750, .0622, m=48), B(.016, .030, -.0850, -.0770, LZ-.010, LZ+.018), B(-.034, -.014, -.0810, -.0770, LZ-.012, LZ+.012)], "drives the three motors and sends the picture on", "three pillars snap through it", "snaps on the pillars", way=[rise(-.08)], cut=[T(-.09, -.07, .0027, c=pol(.0565, a), m=10) for a in PIL]+[T(-.08, -.07, .0023, c=c, m=10) for c in PLUGS]+[B(-.0065, .0065, -.09, -.07, LZ-.0045, LZ+.0045)], mat="green", ready="parts soldered on a round board, 0.124 across", made="plastic board", carry="pocket", apart=(0, -.25, .20))
soft("HD-650", "Turning cable", "signal", [(WU, -.0880, -.1360), (WU, -.0930, -.1360), (-.030, -.0930, -.1110), (0, -.0945, -.1090), (0, -.0945, -.0700), (E4[0], -.0900, -.0560), (E4[0], -.0850, E4[1]), (E4[0], -.0790, E4[1])], "current for the turning motor", "through the main cable's rubber plug, a plug at each end", (-.10, -.25, .06))
next(p for p in P if p.pn == "HD-602").cut += [T(0, 0.001, .001), rod(at(0, -.0945, -.12), Z, .06, .0018, m=8)][1:]
add("HD-659", "Cable plug", "signal", [T(-.0850, -.0770, .0052, c=PLUGS[0], m=16)], "joins a cable to the board; a small lamp beside it goes green", "contacts and a snap", "snaps in", way=[rise(-.04)], at=[(u-E1[0], 0, w-E1[1]) for u, w in PLUGS], cut=[T(-.09, -.07, .0023, c=PLUGS[0], m=10)], mat="yellow", ready="sealed contacts", made="plastic", carry="pocket", apart=(0, -.32, .20))
# ==== 17 rear cap =====================================================================================================
rcap = add("HD-658", "Camera rear cap", "cap", [T(-.1060, -.1000, .0950, m=48), T(-.1000, -.0970, .0815, .0760, m=48)]+[T(-.1120, -.1060, r+.004, r, m=48) for r in (.030, .048, .066)], "closes the housing; its rings give off heat", "four low screws into the housing", "its rim sits in the housing", way=[rise(-.10)], mat="ivory", made="aluminium, cast", carry="hand", apart=(0, -.42, .20))
add("OR-169", "Round seal 169", "cap", [T(-.0999, -.0972, .0847, .0814, m=48)], "keeps rain out", "squeezed between cap and housing", "sits on the cap's rim", way=[rise(-.08)], mat="rubber", made="rubber", carry="pocket", apart=(0, -.37, .20)); P.insert(-2, P.pop())
screws("cap2", "cap", [at(pol(.0893, a)[0], -.1042, pol(.0893, a)[1]) for a in S4], Y, 16, "hold the rear cap", [rcap, shell], low=True, sunk=True, apart=(0, -.50, .20))

# ==== pages ===========================================================================================================
def G(id, title, control, tell, see, **k): return Page(id, title, control, "bench", tell, see, **k)
PAGES = [G("foot", "Camera foot with its lock pin", "spring ring", "Build the camera foot.", "A black foot with three lugs; lift the yellow pin and it snaps back down"),
  G("table", "Turning table", "press, then turn by hand", "Set the turning table on the camera foot.", "Push the table round by hand: it runs without a sound and stops at 30 degrees, both ways", extra=8),
  G("worm", "Worm drive", "wind in", "Fit the worm and the gear segment.", "A worm on a bronze arc: spin it and the table creeps; push the table and nothing moves", extra=6),
  G("saddle", "Saddle", "bolts", "Screw the saddle to the turning table.", "A dovetail groove over the turning table, the cable out behind"),
  G("lens", "Lens tube and three glasses", "drop in", "Drop the glasses into the lens tube.", "Glass, brass, glass, brass, glass; you look through and the bench is upside down", waits=[]),
  G("leaves", "Eight iris leaves", "lay in a fan", "Lay the iris leaves on the iris base.", "Eight thin blades round a hole, each lying on the last"),
  G("iris", "Slot ring", "turn with a finger", "Set the slot ring on the iris leaves.", "Eight pins in eight slots: turn the bronze ring and the hole closes", extra=8),
  G("irismotor", "Iris motor", "push through", "Screw the geared motor to the lens tube.", "A small wheel finds the ring's teeth", extra=4),
  G("barrel", "Front barrel and the big glass", "screw in", "Screw the front barrel to the lens tube.", "Eight lamps, a second glass, then the big amber one: now it is an eye"),
  G("sensor", "Camera picture board", "set screws", "Fit the camera picture board to the rear plate.", "Three screws against three springs; the green board clicks on top", waits=[]),
  G("rods", "Rods and yoke", "slide on", "Slide the guide rods through the lens tube.", "The whole eye glides on two rods", waits=["barrel", "sensor"], extra=6),
  G("focus", "Focus drive", "spin the wheel", "Fit the focus screw and its wheel.", "Turn the small wheel and the glasses walk out by a finger's width; then a pinion ties it to its motor", extra=8),
  G("housing", "Camera housing", "slide, then clamp", "Slide the camera housing onto the saddle.", "The works vanish into a ribbed housing; its rail finds the groove", waits=["focus", "saddle"], extra=6),
  G("lamps", "Ring of lamps", "lay in and wind on", "Lay the camera lamp strips in the lamp carrier.", "Six strips, white trough, one amber ring round the glass"),
  G("signal", "Signal board", "plug in", "Plug the cables into the signal board.", "Five yellow plugs, one after the other"),
  G("cap", "Camera rear cap, and a first look", "screws, then run", "Screw on the camera rear cap, then plug in the camera.", "On the bench plug the ring lights up, the hole closes and opens, the glasses walk, the eye turns to you", extra=40)]
have = {p.page for p in P}; PAGES = [p for p in PAGES if p.id in have]
OF = lambda *pages: [q for p in P if p.page in pages for q in p.placed]
SOFT = {"HD-602", "HD-645", "HD-646", "HD-650", "HD-654"}
key = lambda *names: {p.pn for p in P if kit.short(p.pn) in names or p.pn in names}
TABLE = key("HD-608", "HD-609", "R-78", "HD-610"); STILL = {p.pn for p in P if p.page == "foot"} | key("HD-606", "L-06020@segment")
BARREL = key("HD-627", "HD-628"); GLASSES = {p.pn for p in P if p.page in ("lens", "leaves", "iris", "irismotor", "barrel")} | key("HD-638", "HD-640")
WORKS = {p.pn for p in P if p.page in ("lens", "leaves", "iris", "irismotor", "barrel", "sensor", "rods", "focus")}
BASE = {p.pn for p in P if p.page in ("foot", "table", "worm", "saddle")}
pl = lambda s: [q for p in P if p.pn in s for q in p.placed]
PG = lambda *n: {p.pn for p in P if p.page in n}
LOADS = [("the base", "saddle", pl(BASE-SOFT-TABLE), [(0, 0, .15)]), ("the turning table", "table", pl(TABLE), [(0, 0, .18)]), ("the lens works", "rods", pl((GLASSES | PG("rods", "focus"))-BARREL-SOFT-key("L-06012@rods")), [rise(.17)]), ("the front barrel with its lamps", "barrel", pl(BARREL), [rise(.14)]),
         ("the rear plate with its board", "rods", pl((PG("sensor", "signal") | key("L-06012@rods"))-SOFT), [rise(-.12)]), ("the leads", "focus", pl(SOFT), [rise(.02)]), ("the housing", "housing", pl(PG("housing", "lamps")-SOFT), [rise(-.2)])]
FITS = [("HD-614", "HD-606", "teeth: the worm winds in"), ("OR-164", "HD-649", "squeezed"), ("OR-164", "HD-627", "squeezed")]
def bridge():
    """Stand-in for the bridge plate as the README has it: 12 mm, bore 70, three slots 14 by 9 at 90, 210 and 330 degrees, an 8 mm hole 0.052 behind."""
    bore = [U(16.18, 16.22, .035)]+[kit.bar((AX, AY, 16.198), (AX+pol(.044, a)[0], AY+pol(.044, a)[1], 16.198), .014, .04, Z) for a in (90, 210, 330)]+[U(16.18, 16.22, .0042, c=(0, -.052), m=16)]; p = box(AX-.13, AX+.13, .35-.02, .55, 16.192, PL)
    return Shape(p.lo, p.hi, lambda q: min(p.depth(q), *[-c.depth(q) for c in bore]), p.faces)
PLATE = bridge(); TURNS = lambda t: turned((AX, AY, 0), Z, TURN(t)); NOTURN = STILL | {"HD-602"}
MOVES = [("turning, side to side", {p.pn for p in P}-NOTURN, TURNS, {"HD-602"}), ("focus, back to front", GLASSES, lambda t: rise(FOCUS(t)), {"HD-645"}), ("iris, slot ring", {"HD-625"}, lambda t: turned(at(0, 0), (0, -1, 0), IRIS(t)), {"HD-624"})]
SUB = Sub("camera", "Camera", (601, 659), (.13, .47, .20, .575, 16.180, 16.462), PAGES, P, fits=FITS, fixed=[PLATE], moves=MOVES, loads=LOADS, view=(-35, 18), units=2, down={"bench": (0, 0, -1)})
def more():
    """The camera's own checks; returns what fails."""
    bad = []; pts = lambda q: [q.put(v) for a in q.piece.add for f in a.faces for v in (f[1] if f[0] == "soft" else f)]
    # 1 every way in that the bench loads leave out
    def ways(who, others, skip=(), way=None):
        for q in pl(who):
            for o in kit._steps(way or [q.turn(w) for w in q.piece.way]):
                for b in pl(others-{q.key}):
                    if (q.key, b.key) not in skip and frozenset((q.key, b.key)) not in {frozenset(f[:2]) for f in FITS} and kit.meet(q, b, o, 250): bad.append(f"{q.key} on its way at {[round(c, 3) for c in o]} hits {b.key}"); break
                else: continue
                break
    ways(PG("worm", "saddle")-SOFT, TABLE); ways(PG("focus")-SOFT-key("HD-644"), PG("sensor") | key("L-06012@rods")); ways(key("HD-644"), PG("sensor", "focus")-SOFT); ways(key("L-06012@rods"), PG("sensor")-SOFT); ways(PG("lamps")-SOFT, GLASSES); ways(PG("signal")-SOFT, WORKS | {"HD-648"}); ways(BARREL, GLASSES-BARREL-PG("rods")-key("HD-629", "HD-630", "HD-631", "HD-632", "L-06025@barrel", "OR-1503"), way=[rise(.14), O])
    # 2 works into the housing, housing on the saddle over the lead
    for i in range(21):
        o = rise(.20*(1-i/20)); hits = {(q.key, b.key) for q in pl(WORKS) for b in pl({"HD-648"}) if kit.meet(q, b, o, 250)} | {(q.key, b.key) for q in pl(WORKS | {"HD-648"}) for b in pl(BASE) if kit.meet(q, b, tuple(.7*c for c in o), 250)}
        bad += [f"sliding together, {o[1]:.2f} to go: {a} hits {b}" for a, b in hits]
    # 3 room, 21 turns by two focus ends
    lim = (.13, .47, .20, .575, PL, 16.462); lo, hi = [99]*3, [-99]*3
    cloud = [(p, q.key in GLASSES) for q in pl({p.pn for p in P}-NOTURN) for p in pts(q)]
    for i in range(21):
        M, t = TURNS(i/20)
        for f in (0, FOCUS(1)):
            for p, g in cloud:
                v = kit._mv(M, (p[0], p[1]+f*g, p[2])); lo = [min(a, b+c) for a, b, c in zip(lo, v, t)]; hi = [max(a, b+c) for a, b, c in zip(hi, v, t)]
    print("  room used, any turn and focus: "+", ".join(f"{n} {a:.3f}..{b:.3f}" for n, a, b in zip("XYZ", lo, hi)))
    bad += [f"leaves its room along {'XYZ'[k]}: {lo[k]:.4f}..{hi[k]:.4f}" for k in range(3) if lo[k] < lim[2*k]-1e-4 or hi[k] > lim[2*k+1]+1e-4]
    # 4 iris in its plane
    def on(q, phi):
        x, y = spin(q, (RP, 0), -phi); rr, a = math.hypot(x, y), math.degrees(math.atan2(y, x)); return RI <= rr <= RO and A0 <= a <= A1 or math.hypot(x-RP, y) < .0030
    holes = []
    for i in range(21):
        phi = LEAF(i/20); big = 0
        for k in range(90):
            first = None
            for j in range(1, 60):
                c = any(on(pol(j*.0005, k*.5-45*n), phi) for n in range(LEAVES))
                if c and first is None: first = j*.0005
                if first and not c and j*.0005 < .0290: bad.append(f"light gap in the iris at step {i}, radius {j*.5:.1f} mm"); break
            big = max(big, first or .03)
        holes.append(big); d = drive(phi)
        for n in range(1, LEAVES):
            if any(on(tuple(a+b for a, b in zip(spin(c, (0, 0), 45*n), pol(.0013, 15*e))), phi) for c in ((RP, 0), d) for e in range(24)): bad.append(f"iris step {i}: a pin of leaf {n} runs into leaf 0")
        a, b = (spin(p, (0, 0), IRIS(i/20)) for p in SLOT); L = math.dist(a, b); u = ((d[0]-a[0])*(b[0]-a[0])+(d[1]-a[1])*(b[1]-a[1]))/L
        if not -.0004 < u < L+.0004: bad.append(f"iris step {i}: the drive pin leaves its slot")
    print(f"  iris: hole {2000*holes[0]:.0f} mm open, {2000*holes[-1]:.0f} mm closed")
    if any(b > a+.0006 for a, b in zip(holes, holes[1:])): bad.append("the iris hole doesn't close steadily")
    if (LEAVES-1)*LT+.0003+LV > .0612 or LT < .0003: bad.append("the leaves' levels meet")
    # 5 the lead's loop at both ends of the turn
    size = []
    for deg in (-30, -15, 0, 15, 30):
        q = looppath(deg); size.append(sum(math.dist(a, b) for a, b in zip(q, q[1:]))); lead = loop(deg); M = turned((AX, AY, 0), Z, deg)
        for b in pl(BASE-{"HD-602"}):
            g = b if b.key in STILL else b.moved(M)
            for k_, w in enumerate(lead):
                if k_ and kit.meet(kit._Wall(w, "HD-602"), g, budget=250): bad.append(f"lead at {deg} degrees cuts {b.key}"); break
        c = q[1:30]
        if any(math.dist(a, b) < .0044 for i, a in enumerate(c) for b in c[i+8:]): bad.append(f"the lead touches itself at {deg} degrees")
    print(f"  main lead: {1000*min(size):.1f} to {1000*max(size):.1f} mm long over the turn")
    if max(size)-min(size) > .001: bad.append("the lead's length changes with the turn")
    # 6 bayonet: down turned 30 degrees, then 30 to the right, then the pin
    wall = kit._Wall(PLATE, "bridge plate"); low_ = [q for q in pl(PG("foot") | key("HD-606", "L-06020@segment")) if q.lo[2] < PL+.012 and q.key != "HD-602"]; pin = lambda q, k: k if q.key == "HD-603" else 0
    for i in range(41):
        deg, dz = (30, .10*(1-i/20)) if i <= 20 else (30-1.5*(i-20), 0)
        for q in low_:
            if kit.meet(q.moved(turned((AX, AY, 0), Z, deg, (0, 0, dz+pin(q, .0125)))), wall): bad.append(f"bayonet at {deg:.0f} degrees, {dz:.3f} up: {q.key} hits the plate")
    for up in (.0125, .006):
        q = pl({"HD-603"})[0]
        if any(kit.meet(q, b, (0, 0, up)) for b in pl(PG("foot")-{"HD-603", "HD-604"})): bad.append(f"the lock pin can't rise {up*1000:.1f} mm")
    if not any(kit.meet(q.moved(turned((AX, AY, 0), Z, 0, (0, 0, .004))), wall) for q in pl({"HD-601"})): bad.append("the lugs don't lock under the plate")
    if not kit.meet(pl({"HD-603"})[0].moved(turned((AX, AY, 0), Z, 6)), wall): bad.append("the lock pin doesn't stop the foot turning")
    return bad
if __name__ == "__main__":
    if not kit.ONLY:
        wrong = more(); print(*(f"  FAIL {b}" for b in wrong), sep="\n") if wrong else print("  own checks pass")
        if wrong: kit.check(SUB); sys.exit(1)
    kit.main(SUB)
