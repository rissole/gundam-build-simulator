"""One of the four knee hoses, LG-502-A (outer pair) and -B (inner pair), from single pieces: 19 pieces, and all four hoses are built alike.

A union nut, wound by hand onto the knee manifold, at the top; a push-on coupler that locks itself with four balls at the knee cylinder. Leg axes, mm, in the hose's final, preformed shape.
The accepted barrel of the coupler is longer than the hose's straight end: the hose already bends inside it. So the works fill its first 21 mm and the rest is a bend guard, a trough the hose leaves through its open side.
The accepted line leaves the manifold 4 to 6 degrees off square and, in the second row (502x2), bends inside its own nut. Here the first 13 mm stand square, with a 34 mm bend in the second row: at most 5 mm from the accepted line.

What carries over, without geometry here:
  LG-504 crossover hoses and LG-506-A/-B shin hoses: ferrule LG-786, nut LG-787 (their hexagon) and nipple LG-788 with strainer LG-789 and seal OR-015 at EACH end, two bands LG-799. Their hoses are their own.
  Only the knee cylinder's end has the coupler: LG-780 to LG-782, LG-784, LG-785, balls, ring and seal are used nowhere else.
    python3 design/legs/services/hoses.py                checks all four hoses against the accepted model; writes hoses.csv (one hose)
"""
import math
import common as c
from common import H, P, R, L, Page, Piece, Sub, kit
kit.TOL = .0006
PAGES = [
    Page("k1", "Ball lock", "drop in, then snap", "bench", "Snap the collar onto the hose coupler first.", "Four steel balls drop into four holes. A sprung collar slides over them and shuts them in."),
    Page("k2", "Collar test", "pull back, let go", "bench", "Pull the hose coupler's collar back once first.", "Pull the collar back and the balls fall outwards; let go and it snaps forward and pushes them in.", kind="test", extra=8),
    Page("k3", "Hose", "push and twist", "bench", "Push the hose onto its coupler first.", "The bend guard hangs on the hose, then the coupler's ribbed tail goes in."),
    Page("k4", "Bend guard", "push a wire staple", "bench", "Pin the bend guard to the hose coupler first.", "The guard slides back over the joint; one wire staple goes through both and nothing can pull apart. Two bands go round the hose."),
    Page("k5", "Union nut", "tap in", "bench", "Tap the nipple into the hose first.", "Ferrule, nut, nipple: the nut spins freely but can never come off again. A gauze thimble goes in its mouth."),
    Page("k6", "The other three", "one sweep, or from the store", "bench", "Finish all four knee hoses first.", "Two left, two right. Build them in one sweep, or take them finished.", kind="choice")]
def path(n):
    pts, r = c.ROUTES[n]; pts = [pts[0], (pts[1][0], *pts[0][1:]), *pts[2:]]; return c.fillet(pts, [.034 if n[-1] == "2" else r, r, r])
def hose(n):
    """Every piece of hose n, e.g. 502o1. t: mm along the run from the manifold's face; k: mm back from the cylinder's face."""
    pts = path(n); a, b = pts[0], pts[-1]; s = 1 if a[0] > 0 else -1; d, e = (s, 0, 0), (-s, 0, 0)
    t = lambda v: (a[0]+s*v, a[1], a[2]); k = lambda v: (b[0]-s*v, b[1], b[2])
    corner = [1000*v for v in c.ROUTES[n][0][2]]; q = [1000*v for v in c.ROUTES[n][0][3]]; u = kit._unit([x-y for x, y in zip(corner, q)]); w = kit._cross(e, u)                # u: the way the hose leaves its guard
    k2 = lambda v, f=0, g=0: tuple(p+f*x+g*y for p, x, y in zip(k(v), u, w)); K = lambda v0, v1, r, r0=0, r2=None, m=32: R(k(v0), e, v1-v0, r, r0, r2, m); T = lambda v0, v1, r, r0=0, r2=None, m=32: R(t(v0), d, v1-v0, r, r0, r2, m)
    line = [t(8.6)]+pts[1:-1]+[k(21)]; add, cut = c.tube(line, 10, 6, 16); size = c.length(pts)
    def along(v):
        for x, y in zip(pts, pts[1:]):
            m = math.dist(x, y)
            if v <= m: g = [(q-p)/m for p, q in zip(x, y)]; return tuple(p+v*h for p, h in zip(x, g)), g
            v -= m
    def band(v): o, g = along(v); return R(tuple(p-5*h for p, h in zip(o, g)), g, 10, 11.3, 9.9, m=24)
    off = lambda v: P(s*v, 0, 0); balls = [((45+90*i), tuple(math.cos(math.radians(45+90*i))*x+math.sin(math.radians(45+90*i))*y for x, y in zip(u, w))) for i in range(4)]
    guardcut = [K(16, 21, 11.25), K(20.9, 86, 9.7), kit.bar(P(*k2(31, 8)), P(*k2(86, 8)), .0204, .016, u)]; staple = lambda v0, v1, r: [L(k2(19, v0, g), k2(19, v1, g), r, 10) for g in (11, -11)]
    rubber = dict(mat="rubber", made="rubber")
    return [
        Piece("LG-780", "Coupler body", "k1", [K(1, 12.6, 9.6), K(12.6, 20.8, 11.2), K(20.8, 32, 6.4)], "Slips over the knee cylinder's stub and carries the hose", "Four balls lock it on the stub", "Lies on the bench", cut=[K(0, 13, 7.05), K(12, 33, 4.5), K(8.4, 9.9, 8.1, 7), K(2.2, 3.4, 9.7, 8.9)]+[R(k(5), g, 10, 1.55, m=10) for _, g in balls]+staple(-14, 14, .85), mat="steel", made="stainless steel", carry="pocket", apart=off(60)),
        Piece("OR-014", "Coupler seal", "k1", [K(8.45, 9.85, 8.05, 6.75)], "Seals on the cylinder's stub", "Lies in a groove in the coupler body", "Tight in its groove", way=[off(25)], carry="pocket", apart=off(150), **rubber),
        Piece("LG-782", "Collar spring", "k1", c.coil(k(7.1), e, 5.4, 10.45, .9, 2), "Pushes the collar over the balls", "Squeezed between collar and coupler body", "Lies on the coupler body", way=[off(25)], mat="yellow", made="spring steel", carry="pocket", apart=off(80)),
        Piece("B-003", "Steel ball Ø3", "k1", [kit.ball(P(*[p+7.9*g for p, g in zip(k(5), balls[0][1])]), .0015, n=6)], "Drops into the stub's groove and locks the coupler", "Shut in by the collar", "Lies in its hole on a dab of grease", around=(4, P(*k(5)), e), way=[tuple(.02*g for g in balls[0][1])], mat="steel", made="bearing steel", carry="pocket", ready="Steel ball, 3 mm", apart=tuple(.02*g+h for g, h in zip(balls[0][1], off(60)))),
        Piece("LG-781", "Release collar", "k1", [K(.5, 10, 14), K(10, 13, 14, r2=12)], "Holds the balls in; pulled back, it lets them out", "Slides on the coupler body between spring and ring", "Its spring", cut=[K(0, 3.5, 11.2), K(3, 7.1, 9.65), K(7, 14, 11.3)], way=[off(25)], mat="yellow", made="aluminium", carry="pocket", apart=off(110)),
        Piece("R-19", "Spring ring Ø19", "k1", [K(2.3, 3.3, 10.9, 9)], "Keeps the collar on", "Snaps into the coupler body's groove", "Its own spring", way=[off(20)], mat="steel", made="spring steel", carry="pocket", tool="ring pliers", apart=off(135)),
        Piece("LG-784", "Bend guard", "k3", [K(16.9, 62, 12), H(k(62), e, 22, 20.7)], "Stops the hose kinking where it leaves the coupler and squeezes it onto its tail", "Slides over the coupler body; a wire staple locks both", "Hangs on the hose", cut=guardcut+staple(-14, 14, .85), mat="steel", made="stainless steel", carry="pocket", apart=off(20)),
        Piece("LG-783-"+{"o1": "1", "o2": "2", "i1": "3", "i2": "4"}[n[3:]], "Knee hose", "k3", add, "Carries oil past the bending knee", "Pushed over a ribbed tail at each end", "Tight on the coupler's tail", cut=cut, mat="rubber", made="rubber", apart=(0, 0, 0)),
        Piece("LG-785", "Wire staple", "k4", staple(-6.5, 11, .8)+[L(k2(19, -12.8*math.cos(math.radians(a)), 12.8*math.sin(math.radians(a))), k2(19, -12.8*math.cos(math.radians(a+17)), 12.8*math.sin(math.radians(a+17))), .8, 10) for a in range(-59, 51, 17)], "Locks guard and coupler body together", "Pushed through both", "Tight in its holes", way=[tuple(-.03*g for g in u)], mat="steel", made="spring steel", carry="pocket", apart=tuple(-.04*g+h for g, h in zip(u, off(35)))),
        Piece("LG-799@hose", "Band", "k4", [band(.28*size)], "Keeps the hose from rubbing on its neighbour", "Springs shut round the hose", "Its own spring", mat="frame", made="spring steel", carry="pocket", apart=(0, -.05, 0)),
        Piece("LG-799@hose2", "Band", "k4", [band(.72*size)], "Keeps the hose from rubbing on its neighbour", "Springs shut round the hose", "Its own spring", mat="frame", made="spring steel", carry="pocket", apart=(0, -.05, 0)),
        Piece("LG-786", "Ferrule", "k5", [T(8, 17.3, 10.8), T(17.3, 24, 12)], "Stops the hose swelling off the nipple", "Squeezed between nipple and hose", "Slips on the hose's end", cut=[T(7, 17.5, 9.6), T(17.4, 25, 9.6, r2=11.2)], way=[off(-40)], mat="copper", made="copper", carry="pocket", apart=off(-45)),
        Piece("LG-787", "Union nut", "k5", [T(-6.5, .5, 10.9), T(.5, 6, 14), H(t(6), d, 11, 24.2)], "Pulls the nipple tight into the manifold", "Threads into the manifold by hand; the nipple's flare traps it", "Slips on over the ferrule", cut=[T(-7, 8, 7.4), T(7.3, 18, 10.95)], way=[off(-60)], mat="yellow", made="steel", carry="pocket", apart=off(-75)),
        Piece("LG-788", "Nipple", "k5", [T(-9.9, -6.6, 9.6), T(-6.6, 7.6, 7.2), T(7.6, 20, 6.4)], "Carries the oil from the manifold into the hose", "Its ribbed tail sits in the hose", "Tight in the hose", cut=[T(-10, 21, 4.5), T(-10, -9.1, 5.6), T(-10, -8.8, 8.4, 6.6)], way=[off(-80)], mat="brass", made="bronze", carry="pocket", tool="mallet", apart=off(-105)),
        Piece("LG-789", "Strainer", "k5", [T(-9.8, -9.1, 5.5), T(-9.1, 9, 4.4)], "Catches grit before it reaches the cylinder's valve", "Lies in the nipple's mouth, trapped by the manifold", "Tight in the nipple", cut=[T(-10, 8, 3.7)], way=[off(-40)], mat="copper", made="bronze gauze", carry="pocket", apart=off(-130)),
        Piece("OR-015", "Nipple seal", "k5", [T(-10, -8.85, 8.3, 6.7)], "Seals the nipple in the manifold", "Lies in the nipple's groove", "Tight in its groove", way=[off(-30)], carry="pocket", apart=off(-148), **rubber)]
FITS = [("LG-780", "LG-783-1", "the tail swells the hose"), ("LG-780", "LG-783-2", "the tail swells the hose"), ("LG-788", "LG-783-1", "the tail swells the hose"), ("LG-788", "LG-783-2", "the tail swells the hose"), ("LG-784", "LG-783-1", "the guard squeezes the hose"), ("LG-784", "LG-783-2", "the guard squeezes the hose"),
        ("LG-786", "LG-783-1", "the ferrule squeezes the hose"), ("LG-786", "LG-783-2", "the ferrule squeezes the hose"), ("LG-780", "R-19", "the ring springs over the body's edge"), ("OR-014", "LG-780", "the seal bends into its groove")]
FITS += [(*(x.replace("783-1", "783-3").replace("783-2", "783-4") for x in f[:2]), f[2]) for f in FITS if "LG-783" in f[0]+f[1]]
def sub(n):
    s = -1 if n[3] == "o" else 1; r = [-.40, -.12] if s < 0 else [.12, .40]
    return Sub("hoses", "Knee hose "+n[3:], (780, 799), [*r, -.56, -.37, 6.2, 6.9], PAGES, hose(n), fits=FITS, units=4, view=(30, 15), borne={"LG-784"})
FOUR = {n: sub(n) for n in ("502o1", "502o2", "502i1", "502i2")}
SUBS = [FOUR["502o1"]]

def extra():
    bad = []                                                     # nut nose, nipple, strainer and seal lie inside the manifold's port
    for n, s in FOUR.items():
        if n != "502o1": bad += [f"{n}: {b}" for b in kit.check(s, quiet=True)]
        ps = {q.key: q for q in [q for g in s.pieces for q in g.placed]}; every = [q for g in s.pieces for q in g.placed]; side = 1 if n[3] == "i" else -1
        x = 1000*c.ROUTES[n][0][-1][0]; y, z = c.route(n)[-1][1:]; k = lambda v: (x-side*v, y, z); e = (-side, 0, 0)
        stub = kit.Placed(Piece("STUB", "Cylinder stub", "k", [R(k(-4), e, 16.5, 6.95)], "", "", "", cut=[R(k(3.4), e, 3.2, 7.1, 6.3)]), (0, 0, 0))
        for q in every: bad += [f"{n}: {q.key} is in the stub's way"] if q.key not in ("OR-014", "B-003") and kit.meet(q, stub) else []
        bad += [f"{n}: a ball misses the stub's groove"] if any(kit.meet(q, stub) for q in every if q.key == "B-003") else []
        for q in every:                                          # collar pulled back 3.5 mm: the balls must have room to leave the groove
            if q.key == "B-003":
                g = kit._unit([m-o for m, o in zip([(i+j)/2 for i, j in zip(q.lo, q.hi)], P(*k(5)))]); out = tuple(.0011*v for v in g)
                bad += [f"{n}: a ball can't leave the stub: {b.key}" for b in every if b.key not in ("B-003",) and kit.meet(q, b.moved(P(-side*3.5, 0, 0)) if b.key == "LG-781" else b, out)]
        # the way for the oil
        a = c.route(n)[0]; t = lambda v: (a[0]+side*v, *a[1:]); bad += c.open_way(n, [t(-9.7), t(7.5)], every)+c.open_way(n, [t(9.5), *path(n)[1:-1], k(14), k(.6)], every)
        pull = lambda q, m: q.moved(P(-side*m, 0, 0))            # the guard drawn back along the hose while the coupler goes in, then home over it
        for m in range(1, 16, 2): bad += [f"{n}: the guard, {m} mm back, meets {b.key}" for b in every if b.key in ("LG-780", "LG-781") and kit.meet(pull(ps["LG-784"], m), b)]
    for g, names in (("LG-502-A", ("502o1", "502o2")), ("LG-502-B", ("502i1", "502i2"))):
        bad += [f"{g}: {b}" for b in c.outline([q for n in names for p in FOUR[n].pieces for q in (p.placed if p.pn != "LG-787" else Piece(p.pn, p.name, p.page, p.add[1:], "", "", "", cut=p.cut).placed) if q.key not in ("LG-788", "LG-789", "OR-015")], c.Mesh("thigh-channel", g), 5)]
    return bad
if __name__ == "__main__": raise SystemExit(bool(c.run(SUBS, extra, "hoses")))
