#!/usr/bin/env python3
"""Heart, PC-140: every piece's size, the stack along Y, overlaps, ways in, key room, weight and balance.
Plain geometry, no game. Run: python3 design/torso/core/heart_checks.py  (--rows writes rows-heart.csv)

Millimetres, in the core's axes: Y forward along the heart, installed. A solid is R(r0, r1, y0, y1): a tube round the heart's axis,
or part of one between two angles (from behind, anticlockwise from +X), or round a line parallel to the axis at (radius, angle).
A piece is its solids less its cuts. Threads are plain cylinders at their outer size."""
import csv, math, os, sys, time
import core_checks as K
HERE = os.path.dirname(os.path.abspath(__file__)); EPS = .06
FRONT, REAR = 245, -1055; BARS = [30+60*k for k in range(6)]; POSTS = (30, 150, 270); BETWEEN = (90, 210, 330)
RINGS = (-220, -380, -540); GAPS = (-690, -530, -370, -210); SEAMS = (30, 150, 270)      # iron, getter, iron, with a hoop round each; spacers' rear ends; the bar each hoop closes on
cs = lambda a: (math.cos(math.radians(a)), math.sin(math.radians(a)))

class R:
    def __init__(s, r0, r1, y0, y1, mid=None, half=None, at=None):
        s.r0, s.r1, s.y0, s.y1, s.mid, s.half = r0, r1, y0, y1, mid, half; s.at = at; s.c = tuple(at[0]*k for k in cs(at[1])) if at else (0, 0)
    def has(s, q, e=EPS):
        if not s.y0+e < q[1] < s.y1-e: return False
        x, z = q[0]-s.c[0], q[2]-s.c[1]; r = math.hypot(x, z)
        if not (r < s.r1-e and (s.r0 == 0 or r > s.r0+e)): return False
        return s.mid is None or abs((math.degrees(math.atan2(z, x))-s.mid+180) % 360-180) < s.half-math.degrees(e/max(r, 1))
    def vol(s): return math.pi*(s.r1**2-s.r0**2)*(s.y1-s.y0)*(1 if s.mid is None else s.half/180)
    def points(s, n):
        k = 0; w = 360 if s.mid is None else 2*s.half
        for i in range(n):                                                                       # even over the volume (a Halton set), plus the skin
            u, v, t = [halton(i+1, b) for b in (2, 3, 5)]
            if i % 3 == 0: u, v, t = [(u, v, t), (round(u), v, t), (u, v, round(t))][i//3 % 3]
            r = math.sqrt(s.r0**2+u*(s.r1**2-s.r0**2)); c, d = cs((s.mid or 0)-w/2+v*w); yield s.c[0]+r*c, s.y0+t*(s.y1-s.y0), s.c[1]+r*d
class X:
    """A bar along X, round (radius r at y, z) or square, cut to stay inside radius 149."""
    def __init__(s, x0, x1, y, z, r=None, h=None): s.x0, s.x1, s.y, s.z, s.r, s.h = x0, x1, y, z, r, h
    def has(s, q, e=EPS):
        if not s.x0+e < q[0] < s.x1-e: return False
        dy, dz = q[1]-s.y, q[2]-s.z
        return math.hypot(dy, dz) < s.r-e if s.r else abs(dy) < s.h[0]-e and abs(dz) < s.h[1]-e and math.hypot(q[0], q[2]) < 149-e
    def vol(s): return (s.x1-s.x0)*(math.pi*s.r**2 if s.r else 4*s.h[0]*s.h[1])
    def points(s, n):
        for i in range(n):
            u, v, t = [halton(i+1, b) for b in (2, 3, 5)]; x = s.x0+t*(s.x1-s.x0)
            if s.r: c, d = cs(360*v); yield x, s.y+s.r*math.sqrt(u)*c, s.z+s.r*math.sqrt(u)*d
            else: yield x, s.y+(2*u-1)*s.h[0], s.z+(2*v-1)*s.h[1]
class D:
    """A pin pointing at the axis at angle a, set sideways by off: from radius r1 in to r0."""
    def __init__(s, r0, r1, y, a, off, r): s.r0, s.r1, s.y, s.a, s.off, s.r = r0, r1, y, a, off, r
    def loc(s, q): c, d = cs(s.a); return q[0]*c+q[2]*d, -q[0]*d+q[2]*c
    def has(s, q, e=EPS): u, v = s.loc(q); return s.r0+e < u < s.r1-e and math.hypot(v-s.off, q[1]-s.y) < s.r-e
    def vol(s): return math.pi*s.r**2*(s.r1-s.r0)
    def points(s, n):
        c, d = cs(s.a)
        for i in range(n):
            u, v, t = [halton(i+1, b) for b in (2, 3, 5)]; g, h = cs(360*v); w = s.r0+t*(s.r1-s.r0); o = s.off+s.r*math.sqrt(u)*g; yield w*c-o*d, s.y+s.r*math.sqrt(u)*h, w*d+o*c
def halton(i, b):
    f, r = 1, 0
    while i: f /= b; r += f*(i % b); i //= b
    return r

STEEL, ALLOY, COPPER, CERAMIC, GLASS, RUBBER, GRAPHITE = 7.85, 2.7, 8.96, 3.9, 2.23, 1.2, 1.8
def pin(r, a, y0, y1, rr, r0=0): return R(r0, rr, y0, y1, at=(r, a))
SCREW = {"H-12030": 30, "H-12050": 50}
def screw(n, r, a, y, up=1): """Under its head at y, pointing to the rear."""; return [pin(r, a, y-SCREW[n], y, 6), pin(r, a, y, y+12, 9)]
SEAL = lambda y, s: [R(140, 149, *sorted((y, y+5*s))), R(137, 140, *sorted((y, y+11*s)))]        # an L in section: flat on the glass's end, lip into its bore
GRAB = [(sx, z) for sx in (1, -1) for z in (22, -22)]; side = lambda sx, a, b: sorted((sx*a, sx*b))

def pieces():
    """In building order: page, part, solids, cuts, the way it comes in (mm, from where)."""
    P = []; put = lambda page, part, add, cut=(), way=(0, 300, 0): P.append(dict(page=page, part=part, add=list(add), cut=list(cut), way=way))
    put(1, "PC-401", [R(125, 180, -835, -775), R(155, 180, -935, -835), R(132, 180, -950, -935), R(150, 180, REAR, -950)]+[R(103, 125, -800, -775, a, 8) for a in BETWEEN],
        [R(137, 151, -795, -775), R(136.8, 140.2, -950, -943.8)]+[R(163.5, 181, -792, -775, a, 4) for a in BARS]+[R(159.5, 181, -815.5, -792, a, 7.3) for a in BARS]
        +[pin(118, a, -792, -775, 6) for a in BETWEEN]+[X(*side(s, 162, 181), -1035, z, 13) for s, z in GRAB]+[X(*side(s, 140, 162), -1035, z, 6.5) for s, z in GRAB], None)
    put(1, "PC-402", [R(104, 135, -775, -763), R(30, 100, -710, -690)]+[R(90, 112, -763, -710, a, 9) for a in POSTS], [R(42, 94, -711, -689, a, 32) for a in BETWEEN]+[pin(80, a, -711, -689, 8) for a in POSTS]+[pin(118, a, -776, -762, 6.5) for a in BETWEEN])
    for a in BETWEEN: put(1, "W-12", [pin(118, a, -763, -760.5, 12, 6.2)])
    for a in BETWEEN: put(1, "H-12030", screw("H-12030", 118, a, -760.5))
    put(2, "PC-403", [R(0, 30, -710, -690), R(0, 60, -690, -676), R(0, 34, -676, -600)], [R(0, 13, -645, -599)]); put(2, "PC-404", [R(0, 13, -645, -597)]); put(2, "PC-405", [R(34, 46, -676, -672)])
    for a in POSTS: put(3, "PC-406", [pin(80, a, -710, 40, 8)], way=(0, 800, 0))
    for y, ring in zip(GAPS, (-540, -380, -220, None)):
        for a in POSTS: put(4, "PC-407", [pin(80, a, y, y+140, 14, 8.5)], way=(0, 800, 0))
        if ring: r0, r1 = (45.5, 100) if ring == -380 else (48, 130); put(4, "PC-409" if ring == -380 else "PC-408", [R(r0, r1, ring-10, ring+10)], [pin(80, a, ring-11, ring+11, 9) for a in POSTS]+([R(56, 92, ring-11, ring+11, a, 32) for a in BETWEEN] if ring == -380 else []), (0, 800, 0))
    put(5, "PC-410", [R(48, 100, -70, -50)], [pin(80, a, -71, -49, 9) for a in POSTS])
    for a in POSTS: put(5, "PC-411", [pin(80, a, -50, -20, 14, 9)])
    for a in POSTS: put(5, "PC-412", [pin(80, a, -20, -6, 13.5, 8)])
    put(6, "PC-413", [R(36, 45, -672, -70)], way=(0, 700, 0))
    put(7, "PC-405", [R(34, 46, -70, -66)]); put(7, "PC-414", [R(0, 34, -140, -66), R(0, 46, -66, -52), R(0, 11, -52, -10)]); put(7, "PC-417", [R(12, 18, -52, 5)])
    for a in POSTS: put(7, "PC-418", [pin(80, a, 5, 35, 13, 8)])
    put(8, "PC-415", SEAL(-795, 1)); put(8, "PC-416", [R(140, 150, -790, 20)], way=(0, 850, 0)); put(8, "PC-415", SEAL(25, -1))
    put(8, "PC-419", [R(52, 146, 30, 55), R(131, 146, 25, 30), R(146, 180, 5, 78), R(131, 137, 15, 25)]+[pin(80, a, 3, 30, 18) for a in POSTS],
        [R(146, 151, 5, 25)]+[pin(80, a, 3, 45, 13) for a in POSTS]+[R(154.5, 181, 4, 42, a, 7.3) for a in BARS]+[pin(164, a, 42, 60, 6.5) for a in BARS]+[pin(164, a, 60, 79, 13) for a in BARS]
        +[pin(75, a, 41, 56, 6) for a in BETWEEN]+[pin(110, a, 38, 56, 8) for a in BETWEEN]+[pin(118, 30, 35, 56, 14), pin(118, 30, 29, 35, 3)])
    for a in BARS: c, d = cs(a); put(9, "PC-420", [R(164, 180, -775, 5, a, 7), R(164, 180, -792, -775, a, 3.8), R(160, 180, -815, -792, a, 7), R(155, 180, 5, 42, a, 7)],
        [R(172, 181, y-12.1, y+12.1, a, 8) for y in RINGS]+[pin(164, a, 12, 43, 6)]+[D(162.4, 173, y, a, o, 4) for y in RINGS for o in (11, -11)], (80*c, 0, 80*d))
    for a in BARS: put(9, "W-12", [pin(164, a, 60, 62.5, 12, 6.2)])
    for a in BARS: put(9, "H-12050", screw("H-12050", 164, a, 62.5))
    for y, a in zip(RINGS, SEAMS):
        put(10, "PC-421", [R(172, 180, y-12, y+12, a+180, 179.7)], [t for o in (11, -11) for t in (D(170, 174, y, a, o, 4.2), D(173.7, 181, y, a, o, 8))], "spring")
    for y, a in zip(RINGS, SEAMS):
        for o in (11, -11): c, d = cs(a); put(10, "PC-F8016", [D(162.9, 173.9, y, a, o, 4), D(173.9, 178.9, y, a, o, 6)], way=(80*c, 0, 80*d))
    put(11, "PC-415", SEAL(-955, 1), way=(0, -200, 0)); put(11, "PC-427", [R(0, 149.5, -973, -955)], way=(0, -200, 0)); put(11, "PC-428", [R(138, 150, -985, -973)], [R(143, 151, -986, -979, a, 3) for a in (45, 135, 225, 315)], (0, -200, 0))
    put(12, "PC-423", [R(54, 64, 55, 59)]); put(12, "PC-422", [R(20, 50, 3, 92), R(50, 90, 55, 70), R(42, 50, 92, 195)], [R(54, 64, 54, 59), R(41, 45.2, 179.9, 183.2)]+[pin(75, a, 54, 71, 6.5) for a in BETWEEN])
    for a in BETWEEN: put(12, "W-12", [pin(75, a, 70, 72.5, 12, 6.2)])
    for a in BETWEEN: put(12, "H-12030", screw("H-12030", 75, a, 72.5))
    put(13, "PC-425", [R(22, 36, 92, 96)]); put(13, "PC-424", [R(0, 18, 5, 96), R(0, 38, 96, 106), R(31, 38, 106, 180), R(38, 41.5, 172, 180)], [R(30.5, 36.5, 158, 181, a, 9) for a in (90, 270)]+[R(30.5, 36.5, 158, 170, a, 54) for a in (135, 315)])
    put(13, "PC-426", [R(37, 45, 180, 183)], way="snap")
    put(14, "PC-429", [X(-132, 132, -1035, 0, h=(13, 13))]+[X(*side(s, 132, 149), -1035, 0, h=(13, 35)) for s in (1, -1)], [X(*side(s, 134, 150), -1035, z, 6) for s, z in GRAB], (0, -200, 0))
    for s, z in GRAB: put(14, "W-12", [X(*side(s, 162, 164.5), -1035, z, 12)], [X(*side(s, 161, 165), -1035, z, 6.2)], (100*s, 0, 0))
    for s, z in GRAB: put(14, "H-12030", [X(*side(s, 134.5, 164.5), -1035, z, 6), X(*side(s, 164.5, 176.5), -1035, z, 9)], way=(100*s, 0, 0))
    for a in BETWEEN: put(15, "PC-431", [pin(110, a, 39, 55, 8), pin(110, a, 55, 235, 13)], [pin(110, a, 218, 236, 6)])
    put(15, "PC-432", [R(160, 180, 78, 221), R(166, 180, 221, FRONT), R(134, 160, 78, 84), R(134, 145.8, 60, 78)])
    put(16, "PC-430", [pin(118, 30, 35, 55, 14), pin(118, 30, 55, 86, 12), pin(118, 30, 86, 180, 25)])
    put(17, "PC-433", [R(31.5, 165.5, 221, FRONT)], [R(90, 130, 235, 246)]+[pin(110, a, 220, 236, 13.2) for a in BETWEEN]+[R(31, 36.5, 220, 246, a, 9) for a in (90, 270)])
    put(17, "PC-434", [R(90, 130, 235, FRONT)], [pin(110, a, 234, 239, 6.5) for a in BETWEEN]+[pin(110, a, 238, 246, 12) for a in BETWEEN])
    for a in BETWEEN: put(17, "PC-F12025", [pin(110, a, 220, 238, 6), pin(110, a, 238, FRONT, 9)])
    put(18, "PC-435", [R(0, 30, 108, FRONT)]+[R(30, 36, 160, 168, a, 7) for a in (0, 180)], [pin(20, a, 237, 246, 5) for a in (90, 270)], "quarter turn")
    n = {}
    for p in P: n[p["part"]] = n.get(p["part"], 0)+1; p["id"] = "%s__%03d" % (p["part"], n[p["part"]]); r = p.get("add"); p["y"] = (min(getattr(s, "y0", getattr(s, "y", 0)-13) for s in r), max(getattr(s, "y1", getattr(s, "y", 0)+13) for s in r))
    return P

INFO = {  # name, finish, density or None, material
    "PC-401": ("Rear drum", "gunmetal", ALLOY), "PC-402": ("Carrier", "copper", COPPER), "PC-403": ("Rear electrode", "bright steel", COPPER), "PC-404": ("Sodium capsule", "red", 3.0), "PC-405": ("Graphite ring", "dark steel", GRAPHITE),
    "PC-406": ("Post", "copper", COPPER), "PC-407": ("Spacer", "white ceramic", CERAMIC), "PC-408": ("Iron ring", "gunmetal", STEEL), "PC-409": ("Getter ring", "bright steel", 4.5), "PC-410": ("Front plate", "white ceramic", CERAMIC),
    "PC-411": ("Post spring", "bright steel", 2.5), "PC-412": ("Post nut", "bright steel", STEEL), "PC-413": ("Arc tube", "amber glass", CERAMIC), "PC-414": ("Front electrode", "bright steel", COPPER), "PC-415": ("Glass seal", "black rubber", RUBBER),
    "PC-416": ("Glass tube", "amber glass", GLASS), "PC-417": ("Electrode spring", "copper", 3.0), "PC-418": ("Post sleeve", "copper", COPPER), "PC-419": ("Front head", "gunmetal", STEEL), "PC-420": ("Tie bar", "gunmetal", STEEL), "PC-421": ("Hoop", "gunmetal", STEEL),
    "PC-422": ("Feed-through", "white ceramic", CERAMIC), "PC-423": ("Feed-through seal", "black rubber", RUBBER), "PC-424": ("Starter socket", "copper", COPPER), "PC-425": ("Socket seal", "black rubber", RUBBER), "PC-426": ("Socket spring ring", "bright steel", STEEL),
    "PC-427": ("Rear glass", "amber glass", GLASS), "PC-428": ("Rear glass ring", "bright steel", STEEL), "PC-429": ("Heart grab bar", "ochre", STEEL), "PC-430": ("Gas flask", "bright steel", 2.0), "PC-431": ("Contact pillar", "copper", COPPER),
    "PC-432": ("Front sleeve", "gunmetal", STEEL), "PC-433": ("Front face", "dark steel", 1.9), "PC-434": ("Ring contact", "copper", COPPER), "PC-435": ("Starter cartridge", "dark steel with a copper button", 4.0),
    "H-12030": ("M12 x 30 screw", "dark steel", STEEL), "H-12050": ("M12 x 50 screw", "dark steel", STEEL), "W-12": ("M12 washer", "dark steel", STEEL), "PC-F8016": ("M8 x 16 flush screw", "dark steel", STEEL), "PC-F12025": ("M12 x 25 flush screw", "dark steel", STEEL)}
PAGES = ("Rear drum", "Rear electrode", "Three posts", "Rings & spacers", "Spring the stack", "Arc tube", "Front electrode", "Glass tube", "Tie bars", "Hoops", "Rear glass", "Feed-through", "Starter socket", "Grab bar", "Front sleeve", "Gas flask", "Ring contact", "First glow")
SHOW = {"PC-401", "PC-416", "PC-419", "PC-420", "PC-421", "PC-427", "PC-428", "PC-429", "PC-432", "PC-433", "PC-434", "PC-435", "PC-F8016", "PC-F12025", "PC-413", "PC-407", "PC-408", "PC-409", "PC-410"}

inside = lambda p, q: any(s.has(q) for s in p["add"]) and not any(s.has(q, -EPS) for s in p["cut"])
def samples(p, n=420):
    k = max(60, n//len(p["add"])); return [q for s in p["add"] for q in s.points(k) if inside(p, q)]
def hit(pts, move, others):
    for q in pts:
        w = (q[0]+move[0], q[1]+move[1], q[2]+move[2])
        for o in others:
            if o["y"][0] < w[1] < o["y"][1] and inside(o, w): return o["id"], tuple(round(k) for k in w)
STEP = 3                                                                                         # mm between the columns the ways in are tested on
def box(p):
    """Its rectangle across the axis: x0, x1, z0, z1."""
    b = [(min(s.x0, s.x1), max(s.x0, s.x1), s.z-(s.r or s.h[1]), s.z+(s.r or s.h[1])) if isinstance(s, X) else (-s.r1-s.r, s.r1+s.r)*2 if isinstance(s, D) else (s.c[0]-s.r1, s.c[0]+s.r1, s.c[1]-s.r1, s.c[1]+s.r1) for s in p["add"]]
    return min(k[0] for k in b), max(k[1] for k in b), min(k[2] for k in b), max(k[3] for k in b)
def span(s, x, z, e):
    """Where a line along Y at (x, z) runs inside a solid shrunk by e: exact, no steps."""
    if not s.has((x, (s.y0+s.y1)/2 if isinstance(s, R) else s.y, z), e): return
    if isinstance(s, R): return s.y0+e, s.y1-e
    w = s.h[0]-e if isinstance(s, X) and not s.r else math.sqrt((s.r-e)**2-(z-s.z if isinstance(s, X) else s.loc((x, 0, z))[1]-s.off)**2); return s.y-w, s.y+w
def column(p, x, z):
    out = [k for s in p["add"] for k in [span(s, x, z, EPS)] if k]
    for c in p["cut"] if out else ():
        k = span(c, x, z, -EPS)
        if k: out = [n for a, b in out for n in ((a, min(b, k[0])), (max(a, k[1]), b)) if n[1] > n[0]]
    return out
def columns(p, turn=None, wide=1):
    """Every column of the piece on one grid that all pieces share. `turn` maps a place on the grid to a place in the piece as drawn."""
    b = [k*wide for k in box(p)]; b = [-max(map(abs, b)), max(map(abs, b))]*2 if turn else b; turn = turn or (lambda x, z: (x, z)); n = [math.floor(k/STEP) for k in b]
    return {(i, j): c for i in range(n[0], n[1]+2) for j in range(n[2], n[3]+2) for c in [column(p, *turn(i*STEP+.37, j*STEP+.61))] if c}
def along(mine, dy, before, cols):
    """A straight way along Y: every column swept in one piece, so nothing slips between two steps."""
    for o in before:
        there = cols[o["id"]]; few, many = sorted((mine, there), key=len)
        for k in few:
            if k in many and any((d > a and c < b+dy) if dy > 0 else (c < b and d > a+dy) for a, b in mine[k] for c, d in there[k]): return o["id"], (round(k[0]*STEP), round(k[1]*STEP))
def across(p, w, before, reach):
    """A straight way outwards: 3000 points of the piece, every 2 mm."""
    pts = samples(p, 3000); near = min(math.hypot(q[0], q[2]) for q in pts); m = math.hypot(*w); n = math.ceil(m/2); near = [o for o in before if reach[o["id"]] > near and o["y"][0] < p["y"][1] and o["y"][1] > p["y"][0]]
    return next((k for j in range(1, n+1) for k in [hit(pts, [c*j/n for c in w], near)] if k), None)
def blocked(p, before, cols, reach):
    w = p["way"]
    if w is None: return
    if w == "spring": return along(columns(p, lambda x, z: (x*172/180.5, z*172/180.5), 180.5/172), 700, [o for o in before if o["part"] != "PC-421"], cols)
    if w == "snap": return along(columns(p, lambda x, z: (x*45/41.5, z*45/41.5)), 300, before, cols)
    if w == "quarter turn": return along(columns(p, lambda x, z: (z, -x)), 300, before, cols)
    return across(p, w, before, reach) if w[0] or w[2] else along(cols[p["id"]], w[1], before, cols)

def weight(p, n=600):
    return 1e-6*INFO[p["part"]][2]*sum(s.vol()*len([1 for q in s.points(n) if (not isinstance(s, X) or s.r or s.has(q, 0)) and not any(c.has(q, 0) for c in p["cut"])])/n for s in p["add"])
def say(good, text): print(("ok   " if good else "NO   ")+text); return good

def main():
    P = pieces(); t0 = time.time(); types = list(dict.fromkeys(p["part"] for p in P)); good = []
    print("PC-140: %d pieces, %d part numbers of its own and %d shared, %d pages: %s" % (len(P), sum(t[3:].isdigit() and t[:2] == "PC" for t in types), sum(not t[3:].isdigit() or t[:2] != "PC" for t in types), len(PAGES), " ".join(str(sum(p["page"] == k+1 for p in P)) for k in range(len(PAGES)))))
    pts = {p["id"]: samples(p) for p in P}
    # envelope, against the core's own numbers
    r = max(math.hypot(q[0], q[2]) for v in pts.values() for q in v); ys = [q[1] for v in pts.values() for q in v]
    home = lambda y: 13-y/1000
    good += [say(r < 180.01 and min(ys) >= REAR and max(ys) <= FRONT, "envelope: r %.1f, Y %.0f..%.0f; core_checks has r %.0f, %.0f long, back at Y %.0f" % (r, min(ys), max(ys), 1000*K.HEART[0], 1000*K.HEART[1], 1000*(13-K.HEART_IN)))]
    neighbours = [("coil", c) for c in K.coils()]+[("ring", K.rear())]; out = [n for v in pts.values() for q in v for n, s in neighbours if s((K.AX+q[0]/1000, K.AY+q[2]/1000, home(q[1])))]
    good += [say(not out, "clear of the four coils and the rear ring, bore gap %.0f mm" % (1000*(K.BORE-K.HEART[0])))]
    say(K.DISH == (.15, .07), "hollow r 150, 70 deep: the rear glass ring's back at Y -985, the glass 12 mm deeper, clear of rim r 150..180 for the door's rubber")
    # the stack along Y
    S = [("carrier, foot to hub", 85), ("spacer", 140), ("iron ring", 20), ("spacer", 140), ("getter ring", 20), ("spacer", 140), ("iron ring", 20), ("spacer", 140), ("front plate", 20), ("spring, pressed", 30), ("nut", 14)]; y = -775; line = []
    for n, l in S: y += l; line.append("%s %.0f" % (n, y))
    good += [say(y == -6, "stack from the drum's face, Y -775: "+", ".join(line)+"; the post ends at +40")]
    y = -690; line = []
    for n, l in (("electrode flange", 14), ("graphite", 4), ("arc tube", 602), ("graphite", 4), ("electrode flange", 14), ("electrode spring, pressed", 57), ("starter socket", 175), ("starter cartridge's pins and face", 65)): y += l; line.append("%s %.0f" % (n, y))
    good += [say(y == FRONT, "middle, from the carrier's hub, Y -690: "+", ".join(line))]
    good += [say(-795+5+810+5 == 25, "glass 810 long between seals 5 thick when pressed (7 free): Y -790..+20; the bars bottom on the head at Y +42, so the squeeze is always 2 mm each end")]
    f = [(weight(p), sum(q[1] for q in pts[p["id"]])/len(pts[p["id"]])) for p in P if p["part"] in ("PC-419", "PC-432")]; f = sum(w*y for w, y in f)/sum(w for w, _ in f)
    irons = (("front end", f), ("front iron ring", RINGS[0]), ("rear iron ring", RINGS[2])); under = [[n for n, y in irons if any(abs(y-1000*s-(13000-1000*c)) < 25 for c in K.COILS)] for s in K.STOPS]
    good += [say([len(u) for u in under] == [0, 2, 3, 3], "iron (Y %+.0f, %+d, %+d) under a coil with %s m to go: %s" % (f, RINGS[0], RINGS[2], ", ".join("%.2f" % s for s in K.STOPS), ", ".join(str(len(u)) for u in under)))]
    # overlaps, ways in, key room: each piece against all that is already there
    clash, stuck, key = [], [], []; cols = {p["id"]: columns(p) for p in P}; reach = {i: max(math.hypot(q[0], q[2]) for q in v)+3 for i, v in pts.items()}
    for i, p in enumerate(P):
        before = P[:i]; h = hit(pts[p["id"]], (0, 0, 0), before) or next((k for o in before if o["y"][0] < p["y"][1] and o["y"][1] > p["y"][0] for k in [hit(pts[o["id"]], (0, 0, 0), [p])] if k), None)
        if h: clash.append((p["id"], h))
        h = blocked(p, before, cols, reach)
        if h: stuck.append((p["id"], h))
        if p["part"] in SCREW or p["part"].startswith("PC-F"):
            head = p["add"][1]; w = p["way"]; m = math.sqrt(sum(c*c for c in w)); rod = [q for q in pts[p["id"]] if head.has(q, -.5)]; c = [(min(q[k] for q in rod)+max(q[k] for q in rod))/2 for k in range(3)]
            line = [[c[k]+w[k]/m*(12+10*j) for k in range(3)] for j in range(19)]; h = hit(line, (0, 0, 0), before)
            if h: key.append((p["id"], h))
    good += [say(not clash, "nothing overlaps in place" if not clash else "overlap: %s" % clash[:6]), say(not stuck, "every piece has a straight way in past what is already there (hoops sprung open 8.5 mm, spring ring squeezed 3.5 mm, starter turned 90 deg)" if not stuck else "stuck: %s" % stuck[:6]),
             say(blocked(next(p for p in P if p["part"] == "PC-432"), [p for p in P if p["part"] == "PC-430"], cols, reach), "the flask goes in after the front sleeve: the same test finds it in the sleeve's way the other way round"),
             say(not key, "a straight 190 mm key reaches every screw" if not key else "key blocked: %s" % key[:6])]
    d = min(math.dist([110*c for c in cs(a)], [110*c for c in cs(b)]) for a in BETWEEN for b in (45, 165, 285)); good += [say(d > 12+11, "the shell's three sprung tips (r 110 at 45, 165, 285 deg) land %.0f mm from the ring's flush screws; its middle tip lands between the button's two finger holes" % d)]
    # loads
    p = .101; a = math.pi*138**2*p; s = 3*3.22/8*p*(138/18)**2; e = 4*(1/176-1/184.5)*210e3
    good += [say(s < 20, "empty, the air pushes %.1f kN on each end; rear glass 18 thick %.0f MPa, tube wall %.1f MPa" % (a/1000, s, p*145/10)), say(e < 900, "a hoop sprung open by 8.5 mm: %.0f MPa in spring steel" % e),
             say(10e3/(8*42) < 150, "tie bar at 10 kN: %.0f MPa where a hoop crosses it; the six press %.0f MPa on the tube's end" % (10e3/(8*42), 6*10e3/(math.pi*(150**2-140**2))))]
    # weight
    W = [(weight(p), sum(q[1] for q in pts[p["id"]])/len(pts[p["id"]])) for p in P]; m = sum(w for w, _ in W); good += [say(True, "weight %.0f kg, balance at Y %.0f, %.0f mm ahead of its middle" % (m, sum(w*y for w, y in W)/m, sum(w*y for w, y in W)/m+405))]
    one = {}
    for (w, _), p in zip(W, P): one[p["part"]] = w
    print("     each, kg: "+", ".join("%s %.2f" % (INFO[t][0], one[t]) for t in types))
    big = [t for t in types if t in ("PC-404", "PC-430", "PC-435")]; print("     bought sealed: "+", ".join(INFO[t][0] for t in big)+"; at most 60 across or 145 long")
    if "--rows" in sys.argv: rows(P, types)
    print("%s in %.0f s" % ("ALL OK" if all(good) else "FAILED", time.time()-t0)); return not all(good)

def rows(P, types):
    import join_parts as J
    with open(os.path.join(HERE, "rows-heart.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(J.HEAD)
        for t in types:
            q = [p for p in P if p["part"] == t]; s = q[0]["add"][0]; own = t[:2] == "PC" and t[3:].isdigit(); c = getattr(s, "c", (0, 0)); y = sum(q[0]["y"])/2
            w.writerow([t, INFO[t][0], "PC-140", "part" if own else "hardware" if t == "W-12" else "bolt", len(q), "no", INFO[t][1], "visible" if t in SHOW else "covered", "designed 2026-12-25", "heart.md", "PC-140", "heart" if own else ""]
                +(["%.3f %.4f %.3f" % (c[0]/1000, y/1000, c[1]/1000), "0 1 0", "0..-0.845 m"] if own else ["", "", ""]))
if __name__ == "__main__": sys.exit(main())
