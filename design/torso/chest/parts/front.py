"""The chest front: two armoured boxes on inner frames, joined over the tunnel. See armour.md. Run: see kit.py. top.py and backs.py borrow its helpers."""
import math, sys, kit
from dock import CLIP, CLIPK, clip, end, line               # the power run ends here: the same cable end and magnet clip as in the dock
from kit import Page, Piece, Placed, Sub, box, rod

# --- solids cut by slanted planes: a half-space is (n, d), inside where n.p + d >= 0 ---
def cell(b, *hs):
    """Box b = (x0,x1,y0,y1,z0,z1) cut by half-spaces: one convex solid with flat faces."""
    P = [((1, 0, 0), -b[0]), ((-1, 0, 0), b[1]), ((0, 1, 0), -b[2]), ((0, -1, 0), b[3]), ((0, 0, 1), -b[4]), ((0, 0, -1), b[5]), *hs]; at = lambda h, p: h[0][0]*p[0]+h[0][1]*p[1]+h[0][2]*p[2]+h[1]; faces, keep = [], []
    for i, h in enumerate(P):
        n, e, f = kit._basis(h[0]); c = [(b[2*k]+b[2*k+1])/2 for k in range(3)]; t = at(h, c); c = [c[k]-t*h[0][k] for k in range(3)]; g = [tuple(c[k]+6*(u*e[k]+v*f[k]) for k in range(3)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for j, o in enumerate(P):
            if i == j or not g: continue
            out = []
            for p, q in zip(g, g[1:]+g[:1]):
                a, z = at(o, p), at(o, q)
                if a >= -1e-9: out.append(p)
                if (a > 1e-9 and z < -1e-9) or (a < -1e-9 and z > 1e-9): out.append(tuple(u+(v-u)*a/(a-z) for u, v in zip(p, q)))
            g = out
        if len(g) > 2: faces.append(g); keep.append((*h[0], h[1]))
    assert faces, f"nothing left of {b}"
    pts = [p for f in faces for p in f]; return kit._hull(pts, lambda p: min([a*p[0]+b*p[1]+c*p[2]+d for a, b, c, d in keep]), faces)
def plane(a, b, c, inside):
    n = kit._unit(kit._cross([q-p for p, q in zip(a, b)], [q-p for p, q in zip(a, c)])); d = -kit._dot(n, a); return (n, d) if kit._dot(n, inside)+d > 0 else (tuple(-k for k in n), -d)
deep = lambda h, t: (h[0], h[1]-t)                             # at least t inside the plane
thin = lambda h, t: (tuple(-k for k in h[0]), t-h[1])          # at most t inside it
def less(a, b, g=0):                                          # nearer to plane a than to b, with half a seam g kept free: the mitre between two skins
    n = tuple(q-p for p, q in zip(a[0], b[0])); m = math.hypot(*n); return tuple(k/m for k in n), (b[1]-a[1])/m-g
def square(h, axis, lo, hi, t):                               # the same plane for a flat plate cut square to its faces, t inside
    k = "xyz".index(axis); n = list(h[0]); d = h[1]-t+min(n[k]*lo, n[k]*hi); n[k] = 0; m = math.hypot(*n); return tuple(v/m for v in n), d/m
def screw(p, d, n, m):                                        # head on p, shank n long along d
    return [rod(p, d, n, m/2000), rod([a-m/1000*b for a, b in zip(p, d)], d, m/1000, .75*m/1000)]
def hole(p, d, n, m, back=.012): return [rod(p, d, n+.001, m/2000+.0003), rod([a-back*b for a, b in zip(p, d)], d, back, .75*m/1000+.0006)]
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); neg = lambda d: tuple(-k for k in d)

# --- the outside, as approved: fronts() in chest_pictures.py ---
FY = lambda x, z: 2.22-.20*(x-.62)+.05*(z-14.2)
F = [(x, FY(x, z), z) for x, z in ((.68, 13.10), (1.98, 13.22), (2.30, 14.62), (1.98, 14.78), (.68, 14.78))]
O = [(.62, 12.60), (1.60, 12.60), (2.05, 13.10), (2.40, 14.80), (2.05, 15.33), (.62, 15.33)]
R = [(x, y, z) for (x, z), y in zip(O, (1.95, 1.82, 1.66, 1.45, 1.17, 1.17))]; MID = (1.4, 1.5, 14)
pl = lambda *a: plane(*a, MID); wall = lambda i: pl(R[i], R[(i+1) % 6], (R[i][0], 0, R[i][2]))
FACE = [pl(*F[:3])]
CHIN = [pl(R[1], F[1], F[0]), pl(R[1], F[0], R[0]), wall(0)]; CORNER = [pl(R[1], R[2], F[1]), wall(1)]
SIDE = [pl(R[2], R[3], F[2]), pl(R[2], F[2], F[1]), wall(2)]; SHOULDER = [pl(R[4], F[3], F[2]), pl(R[4], F[2], R[3]), wall(3)]
BROW = [pl(R[4], R[5], F[4]), pl(R[4], F[4], F[3]), wall(4)]; CHEEK = [pl(R[0], F[0], F[4]), pl(R[0], F[4], R[5])]
ALL = [*FACE, *CHIN, *CORNER, *SIDE, *SHOULDER, *BROW, *CHEEK]
T, RUB, SEAM, BELT = .020, .003, .0015, 14.0                  # skin, rubber under it, half a gap between skins, height of the seam across the middle
G = T+RUB
def skin(group, z0=12.5, z1=15.4, y0=1.135):
    """A folded armour plate: one solid a facet, mitred against every other plate's facets."""
    return [cell((.62, 2.5, y0, 2.4, z0, z1), *ALL, thin(h, T), *[less(h, o, 0 if o in group else SEAM) for o in ALL if o != h]) for h in group]
def flat(axis, lo, hi, b, t=G):
    b = {"x": (lo, hi, *b), "z": (*b, lo, hi)}[axis]; return cell(b, *[square(h, axis, lo, hi, t) for h in ALL if abs(h[0]['xyz'.index(axis)]) < .999])
def tag(b): return cell(b, *[deep(h, .0195) for h in ALL])     # a lug welded behind a skin

P = []; LEFT = {}
def add(pn, name, page, solids, job, joint, holds, way, cut=(), at=((0, 0, 0),), handed=False, **k):
    """The right side's piece, and the same or the mirrored one on the left side's page."""
    k = {"mat": "frame", **k}; r = Piece(pn+("-R" if handed else ""), name, page, solids, job, joint, holds, way, cut, at, **k); base, _, use = pn.partition("@")
    l = Piece(base+"-L" if handed else f"{base}@l{use}", name, LEFT[page], solids, job, joint, holds, way, cut, at, **{**k, "label": False}); l.placed = [Placed(l, (-o[0], o[1], o[2]), (-1, 1, 1)) for o in at]; P.extend([r, l])
LEFT.update({p: q for q, ps in {"l1": "r1 r2 r3", "l2": "r4 r5", "l2b": "r5b", "l3": "r6 r7 r8", "l4": "r9 r10 r11 r12"}.items() for p in ps.split()})

WI, WM, SH = (.705, .735), (1.28, 1.31), {"s1": (12.68, 12.70), "s2": (13.30, 13.32), "s3": (14.76, 14.78), "s4": (15.18, 15.20)}
POSTX = (1.46, 1.70); side = SIDE[2]; MIDY = {"s1": 1.45, "s2": 1.60, "s3": 1.50, "s4": 1.25}
HOOKX = (.80, 1.42); PINS = {"facel": (2.00, 13.88), "faceu": (2.00, 14.66), "brow": (1.55, 14.98)}
BOSS = [(1.30, 13.00), (1.70, 13.00), (1.30, 14.30), (1.70, 14.30)]; DOWEL = [(1.50, 13.00), (1.50, 14.30)]

# cams: skin, page, member's axis, the lug's box, the pin's start and direction (head on the lug or on the member, always inside the box)
LG = .015
def cam_x(y, z, web, inner=False):                            # flat on a web; inner: on the tunnel side of the inner web, head still inside the box
    lo, hi = web; return ((lo-LG-.001, lo-.001, y-.05, y+.055, z-.035, z+.035), (hi, y, z), neg(X)) if inner else ((hi+.001, hi+LG+.001, y-.05, y+.30, z-.035, z+.035), (hi+LG+.001, y, z), neg(X))
CAMS = {"chin": [cam_x(1.98, 12.86, WI), cam_x(1.72, 12.80, WM)],
        "corner": [((1.50, 1.80, 1.43, 1.50, 12.701, 12.716), (1.62, 1.465, 12.716), neg(Z)), ((1.45, 1.80, 1.66, 1.73, 12.701, 12.716), (1.57, 1.695, 12.716), neg(Z))],
        "sidel": [((1.95, 2.30, 1.40, 1.47, 13.321, 13.336), (2.02, 1.435, 13.336), neg(Z)), ((2.08, 2.35, 1.201, 1.216, 13.865, 13.935), (2.155, 1.216, 13.90), neg(Y))],
        "sideu": [((2.10, 2.40, 1.201, 1.216, 14.115, 14.185), (2.205, 1.216, 14.15), neg(Y)), ((2.25, 2.45, 1.28, 1.35, 14.744, 14.759), (2.31, 1.315, 14.78), neg(Z))],
        "shoulder": [((2.15, 2.45, 1.40, 1.47, 14.781, 14.796), (2.21, 1.435, 14.76), Z), ((2.12, 2.45, 1.62, 1.69, 14.781, 14.796), (2.18, 1.655, 14.76), Z)],
        "facel": [cam_x(2.02, 13.60, WI), ((1.84, 1.90, 1.80, 2.10, 13.321, 13.336), (1.87, 1.84, 13.336), neg(Z))],
        "faceu": [cam_x(2.02, 14.30, WI), cam_x(2.00, 14.22, WM)],
        "cheekl": [cam_x(2.075, 13.35, WI, True), cam_x(2.09, 13.80, WI, True)], "cheeku": [cam_x(2.10, 14.12, WI, True), cam_x(2.10, 14.55, WI, True)],
        "brow": [cam_x(1.47, 14.98, WI), cam_x(1.72, 14.88, WM)]}
def cam(c):
    b, p, d = c; return [rod([a+.012*-k for a, k in zip(p, d)], d, .012, .024), rod(p, d, .055, .010)]
camhole = lambda c: rod([a+.03*-k for a, k in zip(c[1], c[2])], c[2], .12, .0105)
pin_hole = lambda y, z: rod((WM[0]-.05, y, z), X, .12, .0081)
cams = [camhole(c) for q in CAMS.values() for c in q]
near = lambda s, holes: [c for c in holes if all(min(a.hi[i] for a in [s])-max(c.lo[i], s.lo[i]) > 0 and c.hi[i] > s.lo[i] for i in range(3))]
SW = [(1.58, z[0]+.01) for k, z in SH.items() if k != "s4"]   # post screws, at mid shelf
post = cell((*POSTX, 1.12, 1.17, 12.66, 15.11), *[square(h, "y", 1.12, 1.17, T+.004) for h in ALL if abs(h[0][1]) < .999]); sidepost = cell((1.9, 2.4, 1.12, 1.20, 13.16, 14.72), deep(side, G), thin(side, G+.05))
sx = lambda z: (side[1]-G-.025+side[0][2]*z+side[0][1]*1.15)/-side[0][0]
IS = [(1.30, 12.69), (1.60, 13.31), (1.45, 14.77), (1.235, 15.19)]                                                  # inner web's screws into the shelves' edges

w = flat("x", *WM, (1.12, 2.4, 12.62, 15.32))
add("CH-901", "Middle web", "r1", [w], "The frame's backbone: a flat plate cut to the shape of the armour", "Slotted into four shelves", "The stand's two forks", [(0, 0, .5)],
    [box(WM[0]-.01, WM[1]+.01, MIDY[k], 2.4, z0-.0005, z1+.0005) for k, (z0, z1) in SH.items()]+near(w, cams)+[pin_hole(*p) for p in PINS.values()]+[rod((1.2, 1.45, z), X, .2, .19) for z in (13.65, 14.40)]+[box(1.2, 1.4, 1.1, 1.301, 15.1295, 15.4)], carry="two-hand", made="aluminium plate, 30 mm", apart=(0, -.75, 0))
for n, (k, (z0, z1)) in enumerate(SH.items()):
    s = flat("z", z0, z1, (WI[1], 2.5, 1.12, 2.3)); q = [box(WM[0]-.0005, WM[1]+.0005, 1.1, MIDY[k], z0-.01, z1+.01), box(POSTX[0]-.001, POSTX[1]+.001, 1.1, 1.171, z0-.01, z1+.01)]
    if k in ("s2", "s3"): a, b = sx(z0), sx(z1); q.append(box(min(a, b)-.030, 2.5, 1.1, 1.201, z0-.01, z1+.01))
    if k in ("s2", "s3"): q += [rod((sx(13.31), 1.195, 13.31), Y, .05, .0051)]*(k == "s2")+[rod((x, 1.42, z0-.01), Z, .05, .13) for x in ((1.0, 1.66) if k == "s2" else (1.0, 1.58))]
    if k == "s4": q += [rod((x+dx, 1.235, z0-.01), Z, .05, .0083) for x in HOOKX for dx in (.035, .105)]
    q += [rod((x, 1.17, z), Y, .05, .0051) for x, z in SW if z0 < z < z1]+[rod((WI[1], y, z), X, .05, .0051) for y, z in IS if z0 < z < z1]
    add(f"CH-902-{'ABCD'[n]}", ["Bottom shelf", "Lower shelf", "Upper shelf", "Top shelf"][n], "r1", [s], ["Carries the chin and the corner", "Floor of the space behind the intake", "Its roof", "Carries both rail hooks"][n], "Half-slots with the middle web, then screws into its edges", "Tight slot", [(0, .9, 0)], q+near(s, cams), carry="two-hand" if n in (1, 2) else "hand", made="aluminium plate, 20 mm", apart=(0, .55, (n-1.5)*.10))
LY = 1.329                                                     # the middle of the intake's socket, where its lead arrives
add("CH-903", "Bolt post", "r2", [post], "The chest front hangs on the rail and is pulled tight here, by two big bolts", "Three screws into the shelves", "Sits in the shelves' notches", [(0, -.4, 0)], [rod((x, 1.1, z), Y, .1, .0135) for x, z in ((1.55, 13.85), (1.60, 14.30))]+[rod((1.514, y, 13.673), Y, .02, .0222) for y in (1.11, 1.16)]+[c for x, z in SW for c in hole((x, 1.132, z), Y, .06, 10)+[rod((x, 1.158, z), Y, .02, .0081)]], carry="two-hand", made="steel, 50 mm", mat="steel", apart=(0, -1.15, 0))
SP = [(sx(z), z) for z in (13.31, 14.70)]
add("CH-904", "Side post", "r2", [sidepost], "Backs up the side armour", "A screw into the lower shelf, then the side plates' own cams", "Sits in the shelves' notches", [(0, -.4, 0)], [rod((CAMS[k][i][1][0], 1.1, CAMS[k][i][1][2]), Y, .12, .0105) for k, i in (("sidel", 1), ("sideu", 0))]+hole((SP[0][0], 1.132, 13.31), Y, .09, 10)+[rod((SP[0][0], 1.188, 13.31), Y, .02, .0081)], made="aluminium bar", apart=(.25, -.75, 0))
add("H-10060", "Screw", "r2", [f for x, z in SW[:1] for f in screw((x, 1.132, z), Y, .06, 10)], "Pulls the post onto a shelf", "Thread in the shelf's edge", "Thread", [(0, -.4, 0)], at=[(0, 0, z-SW[0][1]) for _, z in SW], carry="pocket", tool="torque wrench", mat="steel", apart=(0, -1.35, 0))
add("H-10090", "Screw", "r2", screw((SP[0][0], 1.132, 13.31), Y, .09, 10), "Pulls the side post onto its shelf", "Thread in the shelf's edge", "Thread", [(0, -.4, 0)], carry="pocket", tool="torque wrench", mat="steel", apart=(.25, -.95, 0))
add("CH-906-A", "Socket stalk", "r2", [rod((1.514, 1.160, 13.673), Y, .149, .022, .012)], "Holds the intake's socket out where its plug arrives; it gives a few millimetres", "Its own thread, in the bolt post", "Thread", [(0, .3, 0)], carry="pocket", mat="rubber", made="rubber on a threaded steel foot", apart=(0, .30, .55))
add("CH-906-B", "Intake socket", "r2", [rod((1.514, 1.309, 13.673), Y, .040, .026)], "The intake's plug finds it as the intake is pushed in; the lead goes in at its side", "Screws onto the stalk", "Thread", [(0, .3, 0)], [rod((1.48, LY, 13.673), X, .0255, .0146), rod((1.48, LY, 13.673), X, .0300, .0083), rod((1.514, LY, 13.646), Z, .016, .0062), rod((1.514, LY, 13.684), Z, .016, .0062)], carry="pocket", mat="copper", made="sealed connector", ready="a sealed electrical connector, 52 mm", apart=(0, .55, .55))
w = flat("x", *WI, (1.12, 2.4, 12.62, 15.32))
add("CH-905", "Inner web", "r3", [w], "Closes the frame towards the tunnel and joins the two halves", "Four screws into the shelves", "Knocked onto the shelves' ends", [(-.4, 0, 0)], [c for y, z in IS for c in hole((WI[0]+.012, y, z), X, .05, 10)+[rod((WI[1]-.012, y, z), X, .02, .0081)]]+near(w, cams)+[rod((.6, y, z), X, .2, .0081) for y, z in BOSS]+[rod((.6, y, z), X, .2, .0151) for y, z in DOWEL]+[rod((.6, 1.5, z), X, .2, .17) for z in (13.55, 13.95)], carry="two-hand", made="aluminium plate, 30 mm", tool="mallet", apart=(-.55, -.2, 0))
add("H-10050", "Screw", "r3", screw((WI[0]+.012, *IS[0]), X, .05, 10), "Pulls the inner web onto a shelf", "Thread in the shelf's edge", "Thread", [(-.4, 0, 0)], at=[(0, y-IS[0][0], z-IS[0][1]) for y, z in IS], carry="pocket", tool="torque wrench", mat="steel", apart=(-.75, -.2, 0))
add("CH-918-E", "Spacer tube", "r3", [rod((.60, *BOSS[0]), X, .105, .035, .0085)], "Keeps the armour clear of the tunnel wall; a joining bolt runs through each", "Clamped when the halves are joined", "Pressed into a shallow seat", [(-.3, 0, 0)], at=[(0, y-BOSS[0][0], z-BOSS[0][1]) for y, z in BOSS], mat="steel", carry="pocket", tool="mallet", apart=(-.85, -.2, 0))
yz = [pin_hole(*p) for p in PINS.values()]
add("D-16060", "Pin", "r4", [rod((WM[0], *PINS["facel"]), X, .060, .008)], "A skin hangs on it by its hook", "Tight in the middle web", "Tight hole", [(.3, 0, 0)], at=[(0, y-PINS["facel"][0], z-PINS["facel"][1]) for y, z in PINS.values()], carry="pocket", tool="mallet", mat="yellow", apart=(.12, -.75, 0))
for u, (lo, hi) in {"": WI, "@mid": WM}.items():
    add("CH-918-D"+u, "Rubber strip", "r4", [cell((lo, hi, 1.8, 2.3, 13.34, 14.74), deep(FACE[0], T+.0002), thin(FACE[0], G))], "Stops the armour rattling on the web", "Squeezed by the armour", "Glued on its back", [(0, .3, 0)], mat="rubber", made="rubber, 3 mm", apart=(0, .95 if not u else .15, 0), label=not u)
hb = lambda x: [box(x, x+.14, .89, 1.30, 15.13, 15.18), box(x, x+.14, .89, .94, 15.02, 15.13)]
HP = (.87, .915); SIT = 15.066                                 # the plug's hole through a hook, and the step in it the sleeve stands on. The inner hooks have it too: one part
LEADWAY = [rod((*HP, 15.0190), Z, .008, .0225, r2=.0175), rod((*HP, 15.01), Z, .06, .0175), rod((*HP, SIT), Z, .13, .0190), box(HP[0]-.0115, HP[0]+.0115, HP[1], 1.31, 15.1535, 15.20), box(HP[0]-.0205, HP[0]+.0205, .88, 1.217, 15.1780, 15.20)]
add("CH-907", "Rail hook", "r5", hb(.80), "Hangs the whole chest front on the chest's front rail; its lip drops behind", "Two bolts from above", "Held up under the shelf", [(0, -.4, 0)], [rod((.80+dx, 1.235, 15.12), Z, .07, .0083) for dx in (.035, .105)]+[rod((.80+dx, 1.04, 15.125), Z, .025, .0061) for dx in (.03, .11)]+[rod((x, .915, 15.16), Z, .03, .0083) for x in (.825, .915)]+LEADWAY, at=[(x-.80, 0, 0) for x in HOOKX], mat="steel", apart=(0, -.45, .12))
add("CH-907-S", "Wear shoe", "r5", [box(.81, .93, .96, 1.12, 15.12, 15.13)]+[rod((.80+dx, 1.04, 15.13), Z, .012, .006) for dx in (.03, .11)], "Soft metal rides on the rail, so the hook never wears it", "Two studs pressed into the hook", "Tight studs", [(0, 0, -.1)], at=[(x-.80, 0, 0) for x in HOOKX], carry="pocket", tool="mallet", mat="brass", made="bronze", apart=(0, -.45, 0))
add("H-16030", "Bolt", "r5", screw((.835, 1.235, 15.20), neg(Z), .03, 16), "Holds a rail hook under the top shelf", "Thread in the hook", "Thread", [(0, 0, .2)], at=[(x-.80+dx, 0, 0) for x in HOOKX for dx in (0, .07)], carry="pocket", tool="torque wrench", mat="yellow", apart=(0, .3, .40))

# the lead: the front socket's other half in the outer hook's lip, over the hook, down beside the bolt post, into the intake's socket
HX = HP[0]+HOOKX[1]-HOOKX[0]; EZ = SIT+.0525; PX = 1.425      # the hole in the outer hook, where the cable ends in it, and the lead's line beside the post
LEAD = [(HX, .915, EZ), (HX, .915, 15.166), (HX, 1.325, 15.166), (1.52, 1.36, 14.92), (1.52, 1.36, 14.70), (PX, 1.145, 14.52), (PX, 1.145, 13.86), (PX, LY, 13.72), (PX, LY, 13.673), (1.471, LY, 13.673)]
for i, z in enumerate((14.40, 13.98)): add(f"CH-195@p{i}", "Magnet clip", "r5b", clip((1.46, 1.145, z), neg(X), Y), *CLIP, [(-.08, 0, 0)], carry="pocket", label=not i, apart=(-.10, -.55, 0), **CLIPK)
add("CH-906-C", "Hook sleeve", "r5b", [rod((HX, .915, SIT), Z, .084, .0186)], "Keeps the power off the steel hook", "Stands on a step in the hook's hole", "Its own weight", [(0, 0, .15)], [rod((HX, .915, SIT-.01), Z, .1, .0064), rod((HX, .915, SIT+.006), Z, .1, .0108), rod((HX, .915, SIT+.0183), Z, .1, .0146)], carry="pocket", mat="ochre", made="nylon", apart=(0, -.55, .55))
add("CH-906-D", "Hook pin", "r5b", [rod((HX, .915, SIT-.042), Z, .006, .003, r2=.006), rod((HX, .915, SIT-.036), Z, .042, .006), rod((HX, .915, SIT+.006), Z, .012, .0105)], "Goes between the front socket's springy fingers when the chest front drops onto the rail; its tip stays inside the hook, out of harm", "Its head lies in the sleeve; the cable's plug stands on it", "Its head", [(0, 0, .18)], [rod((HX, .915, SIT+.0135), Z, .01, .0083)], carry="pocket", mat="copper", made="copper, silver on its tip", apart=(0, -.55, .72))
add("CH-906-E", "Intake lead length", "r5b", line(LEAD, .011), "Power for one intake", "a plug at each end, two clips", "The hook's groove and the clips", (), carry="hand", mat="rubber", made="copper in rubber, cut to length, bare at both ends", apart=(0, -.55, 0))
for t, e, d in (("hook", LEAD[0], neg(Z)), ("in", LEAD[-1], X)):
    for i, (pn, name, sh, job, joint, holds, mat, made) in enumerate(end(e, d)): add(f"{pn}@{t}", name, "r5b", sh, job, joint, holds, (), carry="pocket", mat=mat, made=made, apart=(0, -.55, 0) if t == "hook" else (-.30+.09*i, -.45, -.10), label=t == "in")
add("CH-906-G@top", "Rubber bung", "r5b", [rod((1.514, LY, 13.6845), Z, .0175, .006)], "Closes the socket's upper small hole: one socket fits both sides, turned half over, so it has a hole each way", "Pushed in", "Tight hole", [(0, 0, .06)], (), carry="pocket", mat="rubber", made="rubber", apart=(0, .55, .75))
add("CH-906-F", "Lead cover", "r5b", [box(HX-.020, HX+.020, .8866, 1.215, 15.1782, 15.180), box(HX-.020, HX+.020, .8866, .8896, 15.150, 15.180)], "Shuts the groove and keeps the plug down when the front socket pushes", "Its front end under the shelf, its bent end snapped over the hook's back edge", "Its snap", [(0, -.35, 0)], carry="pocket", mat="yellow", made="spring steel", apart=(0, -.75, .90))
P.append(Piece("CH-906-G", "Rubber bung", "r5b", [rod((1.514, LY, 13.644), Z, .0175, .006)], "Closes the small hole in the right intake's socket; the left one feeds the hatch", "Pushed in", "Tight hole", [(0, 0, -.06)], (), carry="pocket", mat="rubber", made="rubber", apart=(0, .55, .35)))
# the hatch's thin lead, on the left only: along the edges of the round holes in the webs, into the gap beside the tunnel
A1, A2 = [(y+r*math.cos(math.radians(a)), z+r*math.sin(math.radians(a))) for y, z, r, a in ((1.45, 13.65, .178, 225), (1.5, 13.55, .158, 45))]; GAP = -.628
HATCH = [(-1.514, LY, 13.6605), (-1.514, LY, 13.60), (-1.40, *A1), (-1.20, *A1), (-.82, *A2), (-.665, *A2), (GAP, 1.85, 14.12), (GAP, 2.015, 14.28), (GAP, 2.015, 14.36), (-.584, 2.015, 14.36)]
def webclip(web, y, z, a):                                    # over the edge of a round hole; a: the way from the hole's middle to its edge
    u = (0, math.cos(math.radians(a)), math.sin(math.radians(a))); at = lambda x, t: (x, y+t*u[1], z+t*u[2]); lo, hi = -web[1], -web[0]
    return [rod(at(lo-.004, 0), X, hi-lo+.008, .0098, .0063), kit.bar(at(lo-.004, .0105), at(hi+.004, .0105), .024, .0024, up=u)]+[kit.bar(at(a_, .021), at(b_, .021), .024, .0234, up=u) for a_, b_ in ((lo-.004, lo-.0002), (hi+.0002, hi+.004))], [-.05*k for k in u]
WC = [webclip(WM, *A1, 225), webclip(WI, *A2, 45)]
P.append(Piece("CH-906-H", "Hatch lead length", "l2b", line(HATCH, .006), "Power for the hatch's opener and lamp", "one bare end pushed into the left intake's socket until it clicks, the other into the hatch's socket", "Two web clips", (), (), carry="hand", mat="rubber", made="copper in rubber, cut to length, bare at both ends", apart=(.10, -.45, 0)))
for i, (sh, w) in enumerate(WC): P.append(Piece("CH-906-J"+(f"@{i}" if i else ""), "Web clip", "l2b", sh, "Keeps the hatch's lead off the edge of a web", "Springs over the edge of the round hole", "Its spring", (), (), carry="pocket", mat="yellow", made="nylon", apart=(.10, -.60, .15), label=not i))

IN_I = [(1.46, 13.62), (1.90, 13.72), (2.06, 14.58), (1.55, 14.44)]; WIDE = [(1.42, 13.575), (1.935, 13.69), (2.105, 14.635), (1.52, 14.49)]   # the intake's hole; behind its edge the skin is milled down to 12 mm over the wider outline
opening = [kit.prism(IN_I, "y", 1.7, 2.4), kit._hull(*(lambda a, h: ([p for f in a.faces for p in f], lambda p: min(a.depth(p), kit._dot(h[0], p)+h[1]), a.faces))(kit.prism(WIDE, "y", 1.7, 2.4), deep(FACE[0], .012)))]
def hang(k):                                                  # hook over a pin: a slot open downwards; a face plate's leans with the face, so the plate slides down along its rubber strips and never scrapes them
    y, z = PINS[k]; s = SLIDE if k in ("facel", "faceu") else 0; return tag((WM[1]+.001, WM[1]+.001+LG, y-.035, y+.32, z-.035, z+.035)), kit.prism([(y-.0085-s, z-.05), (y+.0085-s, z-.05), (y+.0085, z), (y-.0085, z)], "x", WM[1], WM[1]+.05), pin_hole(y, z)
SLIDE = .0025                                                  # the face leans this much over the slot's 50 mm
SKINS = [("chin", "CH-908", "Chin plate", "r6", CHIN, {}, (0, .30, -.15)), ("corner", "CH-909", "Corner plate", "r7", CORNER, {}, (.45, .1, -.20)), ("sidel", "CH-910", "Lower side plate", "r7", SIDE, dict(z1=BELT-SEAM), (.75, 0, -.05)),
         ("cheekl", "CH-915", "Lower cheek strip", "r8", CHEEK, dict(z1=BELT-SEAM, y0=1.85), (-.25, .95, -.1)), ("facel", "CH-913", "Lower face plate", "r8", FACE, dict(z1=BELT-SEAM), (0, 1.35, -.12)),
         ("sideu", "CH-911", "Upper side plate", "r9", SIDE, dict(z0=BELT+SEAM), (.75, 0, .10)), ("cheeku", "CH-916", "Upper cheek strip", "r10", CHEEK, dict(z0=BELT+SEAM, y0=1.85), (-.25, .95, .15)), ("faceu", "CH-914", "Upper face plate", "r10", FACE, dict(z0=BELT+SEAM), (0, 1.35, .10)),
         ("shoulder", "CH-912", "Shoulder plate", "r12", SHOULDER, {}, (.55, 0, .35)), ("brow", "CH-917", "Brow plate", "r12", BROW, {}, (0, .15, .60))]
STRAPS = [(u, v) for u in (-.1735, .1735) for v in (-.025, .025)]
fn = FACE[0][0]; onface = lambda x, z, t: tuple(a+t*b for a, b in zip((x, FY(x, z), z), fn))
ALONG = kit._unit((1, -.20, 0)); UPFACE = tuple(k*(1 if kit._cross(ALONG, fn)[2] > 0 else -1) for k in kit._cross(ALONG, fn)); seam = lambda u, v, t: tuple(p+u*a+v*b for p, a, b in zip(onface(1.01, BELT, t), ALONG, UPFACE))      # u along the seam, v up the face, t inside it
HUNG = set(PINS); n = 0
for k, pn, name, page, group, z, apart in SKINS:
    solids = skin(group, **z); cut = [camhole(c) for c in CAMS[k]]
    if k in ("facel", "faceu"): cut += opening+[rod(seam(u, v, T+.012), neg(fn), .025, .0042) for u, v in STRAPS if (v > 0) == (k == "faceu")]
    solids += [tag(c[0]) for c in CAMS[k]]+[tag((.655, .691, c[1][1]+.030, c[1][1]+.12, *c[0][4:])) for c in CAMS[k] if k[:4] == "chee"]      # a cheek strip is narrow: its lugs reach it by a foot
    if k in HUNG: a, b, c = hang(k); solids.append(a); cut += [b, c]
    out = {"side": (.25, 0, 0), "corn": (.20, 0, 0), "shou": (.12, .06, .12), "chee": (-.15, 0, 0), "chin": (0, .35, 0)}.get(k[:4], (0, .35, .05))
    add(pn, name, page, solids, "Armour, "+{"chin": "the lower front with its floor", "corner": "the lower outer corner", "sidel": "the side, below the seam", "sideu": "the side, above the seam", "shoulder": "round the shoulder", "facel": "the big front, below the seam", "faceu": "the big front, above the seam", "cheekl": "the edge beside the hatch, below the seam", "cheeku": "the edge beside the hatch, above the seam", "brow": "the slope on top"}[k],
        "Two cams from inside"+(", and its hook" if k in HUNG else ""), "Its hook over a pin" if k in HUNG else "The floor hoist, until the first cam bites" if k == "chin" else "One hand, until the first cam bites", [out, (0, SLIDE if k != "brow" else 0, .05)] if k in HUNG else [out], cut, handed=True, carry="two-hand", mat="ivory", made="aluminium armour plate, 20 mm, lugs welded on", apart=apart)
    for i, c in enumerate(CAMS[k]):
        n += 1; add(f"CH-918-A@{n}", "Cam", page, cam(c), "A quarter turn pulls the armour's lug tight on the frame", "Quarter turn", "Pushed through lug and frame", [tuple(-.10*v for v in c[2])], carry="pocket", mat="yellow", label=n == 1, apart=tuple(a*.55-.16*v for a, v in zip(apart, c[2])))
add("CH-918-B", "Seam strap", "r11", [kit.bar(seam(-.228, 0, T+.005), seam(.228, 0, T+.005), .10, .010, fn)], "Bridges the seam from behind and keeps both face plates level", "Four screws into the armour, none through it", "By hand", [(0, -.3, 0)], [rod(seam(u, v, T+.012), neg(fn), .025, .0042) for u, v in STRAPS], mat="steel", apart=(0, .62, 0))
p0 = seam(*STRAPS[0], T+.010); add("H-08020", "Screw", "r11", screw(p0, neg(fn), .020, 8), "Holds the seam strap", "Thread in the armour", "Thread", [tuple(.06*a for a in fn)], at=[tuple(a-b for a, b in zip(seam(u, v, T+.010), p0)) for u, v in STRAPS], carry="pocket", tool="torque wrench", mat="steel", apart=(0, .48, 0))
add("CH-918-C", "Edge trim", "r12", [cell((1.9, 2.5, 1.12, 1.1345, 13.14, 14.76), side, thin(side, T))], "Soft edge between armour and frame", "Pressed on", "Its own grip", [(0, -.2, 0)], mat="rubber", made="rubber", apart=(.75, -.35, 0))

# --- the tunnel, between the two halves ---
def mid(pn, name, page, solids, job, joint, holds, way, cut=(), at=((0, 0, 0),), mirror="", **k): P.append(Piece(pn, name, page, solids, job, joint, holds, way, cut, at, mirror, **{"mat": "dark", **k}))
RIM = plane((0, 2.00, 12.90), (.5, 2.00, 12.90), (0, 2.12, 14.60), (0, 1.5, 13.7)); to = lambda *b: cell(b, RIM)      # the hatch closes on this slanted plane
VS = [(.58, 1.30), (.58, 1.75)]; JOINT = BOSS+DOWEL; STR = (.30, 1.9925)
mid("CH-919-A", "Tunnel floor", "t1", [to(-.60, .60, 1.12, 2.1, 12.82, 12.86)], "What you step on, climbing in", "Four screws up into the walls", "Lies on the stand", [(0, .9, 0)], [c for x, y in VS for s in (1, -1) for c in hole((s*x, y, 12.832), Z, .05, 12)]+[rod((s*.30, 1.925, 12.85), Z, .02, .0051) for s in (1, -1)], carry="two-hand", made="aluminium plate, 40 mm", apart=(0, 1.0, -.55))
mid("CH-919-B", "Tunnel wall", "t1", [to(.56, .60, 1.12, 2.2, 12.86, 14.50)], "Side of the way in; each armoured half bolts to one", "Screws from floor and roof", "Stands on the floor plate between two clamps of the stand, until floor and roof are screwed on", [(0, .9, 0)], [c for y, z in BOSS for c in hole((.577, y, z), X, .15, 16, .02)+[rod((.583, y, z), X, .02, .0126)]]+[rod((.55, y, z), X, .1, .0151) for y, z in DOWEL]+[rod((.55, 2.015, 14.36), X, .1, .0141)]+[rod((x, y, z), Z, .06, .0061) for x, y in VS for z in (12.85, 14.45)], mirror="x", carry="two-hand", made="aluminium plate, 40 mm", apart=(-.12, 1.0, 0))
mid("CH-919-C", "Tunnel roof", "t1", [box(-.60, .60, 1.12, 2.0, 14.50, 14.56), to(-.60, .60, 1.95, 2.2, 14.50, 14.54)], "Closes the way in and carries the hatch", "Four screws down into the walls", "Lies on the walls", [(0, .9, 0)], [c for x, y in VS for s in (1, -1) for c in hole((s*x, y, 14.548), neg(Z), .05, 12)]+[rod((s*x, y, 14.52), Z, .05, .0061) for s in (1, -1) for x in (.455, .525) for y in (1.90,)]+[c for x in (-.25, .25) for c in hole((x, 2.06, 14.509), Z, .06, 8)], carry="two-hand", made="aluminium plate, 60 mm", apart=(0, 1.0, .5))
mid("C-12050", "Screw", "t1", screw((*VS[0], 14.548), neg(Z), .05, 12), "Pulls the roof onto a wall", "Thread in the wall", "Thread", [(0, 0, .2)], at=[(0, y-VS[0][1], 0) for _, y in VS], mirror="x", carry="pocket", tool="torque wrench", mat="steel", apart=(0, 1.0, .75))
mid("C-12050@low", "Screw", "t1", screw((*VS[0], 12.832), Z, .05, 12), "Pulls the floor onto a wall", "Thread in the wall", "Thread", [(0, 0, -.2)], at=[(0, y-VS[0][1], 0) for _, y in VS], mirror="x", carry="pocket", tool="torque wrench", mat="steel", apart=(0, 1.0, -.8))
mid("CH-919-D", "Damping sheet", "t2", [box(-.56, .56, 1.12, 1.95, 12.86, 12.865)], "Takes the clang out of your boots", "Trapped under the sill plate", "Lies on the floor", [(0, .9, 0)], cut=[rod((s*.30, 1.925, 12.82), Z, .1, .0061) for s in (1, -1)], mat="rubber", made="rubber, 5 mm", apart=(0, 1.55, -.45))
mid("CH-919-E", "Sill plate", "t2", [box(-.56, .56, 1.12, 1.95, 12.865, 12.90), to(-.56, .56, 1.95, 2.1, 12.86, 12.90)], "Ribbed step; its front edge is the hatch's sill", "The two strikers' screws go through it", "Lies on the rubber", [(0, .9, .02)], [rod((s*.30, 1.925, 12.82), Z, .1, .0051) for s in (1, -1)], mat="steel", carry="two-hand", made="ribbed steel", apart=(0, 1.55, -.25))
mid("CH-919-F", "Hatch striker", "t3", [box(.27, .33, 1.905, 1.993, 12.90, 12.906)]+[box(a, b, 1.977, 1.993, 12.90, 12.935) for a, b in ((.265, .2715), (.3285, .335))]+[rod((.27, 1.985, 12.935), X, .06, .008)], "A round bar for the hatch's hook", "One screw through the sill into the floor", "Stands on the sill", [(0, 0, .2)], [rod((.30, 1.925, 12.88), Z, .04, .0051)], mirror="x", carry="pocket", mat="yellow", apart=(0, 1.55, 0))
mid("H-10050@sill", "Screw", "t3", screw((.30, 1.925, 12.906), neg(Z), .05, 10), "Holds a striker and the sill", "Thread in the floor", "Thread", [(0, 0, .2)], mirror="x", carry="pocket", tool="torque wrench", mat="steel", apart=(0, 1.55, .15))
_c, _s = math.cos(math.radians(4)), math.sin(math.radians(4)); LUGF = lambda s, t: (2.12-_s*s+_c*t, 14.60-_c*s-_s*t)      # hatch.py's frame: s down the hatch from the hinge line, t outwards
_FP = LUGF(-.056*math.cos(math.radians(10)), -.056*math.sin(math.radians(10)))      # the hole for the link's pin, 56 mm from the hinge line (FE, FD in hatch.py)
mid("CH-920", "Hinge lug", "t3", [box(.4305, .56, 1.85, 1.975, 14.56, 14.578)]+[g for a, b, r in ((.4305, .4685, .037), (.53, .56, .024)) for g in (box(a, b, 1.94, 2.105, 14.573, 14.612), rod((a, 2.12, 14.60), X, b-a, r), rod((a, *_FP), X, b-a, .019), kit.bar(((a+b)/2, 2.12, 14.60), ((a+b)/2, *_FP), b-a, .030, up=(0, 1, 0)))], "Two strong plates: the hatch's arm hangs between them on one pin, its lifting link on the other", "Two screws into the roof", "Sits on the roof", [(0, .3, 0)], [rod((.40, *q), X, .2, .0092) for q in ((2.12, 14.60), _FP)]+[rod((x, 1.90, 14.55), Z, .05, .0061) for x in (.455, .525)]+[rod((.42, *LUGF(.030*math.cos(math.radians(a)), .030*math.sin(math.radians(a)))), X, .0275, .0041) for a in (0, 60, 120, 180)], mirror="x", hands=True, mat="steel", apart=(0, 1.25, .55))
mid("C-12040", "Screw", "t3", screw((.455, 1.90, 14.578), neg(Z), .04, 12), "Holds a hinge lug", "Thread in the roof", "Thread", [(0, 0, .2)], at=[(0, 0, 0), (.07, 0, 0)], mirror="x", carry="pocket", tool="torque wrench", mat="steel", apart=(0, 1.25, .75))
mid("CH-919-H", "Rain bar", "t4b", [rod((-.40, 2.06, 14.60), X, .80, .05, .030)], "The round bar over the hatch: rain runs off it, and it hides the gap", "Two screws from below", "Lies on the roof's lip", [(0, .3, 0)], [rod((x, 2.06, 14.54), Z, .035, .0042) for x in (-.25, .25)]+[cell((-.41, .41, 2.0, 2.12, 14.5, 14.5401))], mat="steel", made="steel tube", apart=(0, 1.55, .70))
mid("H-08060", "Screw", "t4b", screw((-.25, 2.06, 14.509), Z, .06, 8), "Holds the rain bar", "Thread in the bar", "Thread", [(0, 0, -.2)], at=[(0, 0, 0), (.5, 0, 0)], carry="pocket", tool="torque wrench", mat="steel", apart=(0, 1.55, .45))
mid("CH-919-J", "Hatch socket", "t7", [rod((-.56, 2.015, 14.36), neg(X), .035, .014)], "The hatch's plug goes in here", "Clicks onto the hatch's lead, then pressed into the wall", "Tight hole", [(.2, 0, 0)], [rod((-.60, 2.015, 14.36), X, .017, .0063)], carry="pocket", mat="copper", made="sealed connector", ready="a sealed electrical connector, 28 mm", apart=(.10, 1.30, 0))
mid("CH-919-K", "Blank plug", "t4b", [rod((.56, 2.015, 14.36), X, .035, .014)], "Closes the same hole in the right wall, so both walls are one part", "Pressed in", "Tight hole", [(-.2, 0, 0)], carry="pocket", mat="rubber", made="rubber", apart=(-.10, 1.30, 0))
mid("D-30150", "Pin", "t5", [rod((.58, *DOWEL[0]), X, .15, .015)], "Sets a half exactly on the tunnel", "Tight in wall and web", "Tight hole", [(-.4, 0, 0)], at=[(0, y-DOWEL[0][0], z-DOWEL[0][1]) for y, z in DOWEL], mirror="x", tool="mallet", mat="steel", apart=(-.30, .85, 0))
mid("H-16150", "Bolt", "t6", screw((.577, *BOSS[0]), X, .15, 16), "Joins a half to the tunnel: through wall and spacer, into the inner web", "Thread in the inner web", "Thread", [(-.4, 0, 0)], at=[(0, y-BOSS[0][0], z-BOSS[0][1]) for y, z in BOSS], mirror="x", carry="pocket", tool="torque wrench", mat="yellow", apart=(-.36, .85, 0))
mid("W-24", "Washer", "m2", [rod((1.55, 1.17, 13.85), Y, .004, .022, .0123)], "Spreads the big bolt's load", "Under the bolt", "On the bolt", [(.2, .5, 0), (.2, .12, 0), (0, .12, 0)][2:], at=[(0, 0, 0), (.05, 0, .45)], mirror="x", carry="pocket", mat="steel", apart=(0, -1.55, 0))
mid("H-24100", "Bolt", "m2", screw((1.55, 1.174, 13.85), neg(Y), .10, 24), "Pulls the chest front against the chest's rib", "Thread in the rib", "Thread", [(0, .12, 0)], at=[(0, 0, 0), (.05, 0, .45)], mirror="x", carry="pocket", tool="torque wrench", mat="yellow", apart=(0, -1.75, 0))

W = "torque wrench"; B_ = "stand"
PAGES = [
 Page("r1", "Egg-crate frame", "slide", B_, "Slide the four shelves into the middle web first.", "Four shelves click into one upright plate; you can already see the armour's shape", waits=[], up=(0, 0, 1)),
 Page("r2", "Posts", W, B_, "Bolt on both posts of the frame first.", "The frame stops wobbling; a rubber stalk with the intake's socket looks forward"),
 Page("r3", "Inner web", "mallet, then wrench", B_, "Knock on the inner web first.", "A strong open box with four short tubes on its side"),
 Page("r4", "Rubber and pins", "press on, mallet", B_, "Fit the rubber strips and hang pins first.", "Black strips on the edges, three yellow pins"),
 Page("r5", "Rail hooks", W, B_, "Bolt on both rail hooks first.", "Two hooks with bronze shoes stick out at the back"),
 Page("r5b", "Intake lead", "drop in, clip up", B_, "Lay the lead from the outer hook to the intake's socket first.", "A sleeve, a copper pin and a plug drop into the hole in the hook, one on the other; a steel strip snaps shut over them. The other end plugs in beside the socket"),
 Page("r6", "Chin", "slide", B_, "Slide the chin plate under the frame first.", "Its floor slips under both webs; two cams pull it tight"),
 Page("r7", "Lower side", "quarter turn, by hand", B_, "Fit the corner and the lower side plate first.", "The open box starts to look like armour"),
 Page("r8", "Lower face", "hang", B_, "Hang the lower face plate and cheek strip first.", "Half of the intake's opening appears"),
 Page("r9", "Upper side", "quarter turn, by hand", B_, "Fit the upper side plate first.", "One dark line where the two halves of the side meet"),
 Page("r10", "Upper face", "hang", B_, "Hang the upper face plate and cheek strip first.", "The opening is whole"),
 Page("r11", "Seam strap", W, B_, "Screw the seam strap on first.", "Reach in from behind: the two plates pull level"),
 Page("r12", "Shoulder and brow", "lower over", B_, "Fit the shoulder and brow plates first.", "Shut on every side but the back", extra=8),
 Page("l1", "Left frame", "slide", B_, "Build the left frame first.", "The same flat plates, turned over", waits=["r12"], up=(0, 0, 1)),
 Page("l2", "Left hooks", W, B_, "Bolt on the left rail hooks first.", "Its hooks point the same way as the right half's"),
 Page("l2b", "Left leads", "drop in, clip up", B_, "Lay the left half's two leads first.", "The same again, quicker, and a thin second lead from the left socket through both webs; its bare end hangs out beside the frame"),
 Page("l3", "Left lower armour", "hang", B_, "Hang the left lower plates first.", "Five plates, bottom up"),
 Page("l4", "Left upper armour", "quarter turn, by hand", B_, "Fit the left upper plates first.", "Now there are two"),
 Page("t1", "Tunnel", W, B_, "Bolt the tunnel together first.", "A short square corridor you can walk through", waits=[]),
 Page("t2", "Step", "lay in", B_, "Lay the rubber and the sill plate first.", "Stamp on it: a thud, no clang"),
 Page("t3", "Hatch fittings", W, B_, "Screw on the hinge lugs and strikers first.", "Two lugs above, two yellow strikers below"),
 Page("t4b", "Rain bar", "push in, wrench", B_, "Fit the rain bar first.", "A round bar over the way in. A rubber plug shuts the small hole in the right wall; the one in the left stays open"),
 Page("t4", "Bring the halves together", "push", B_, "Push both halves against the tunnel first.", "Each half rolls in on its stand, until four tubes a side touch the tunnel. It is suddenly 4.8 m wide", waits=["r12", "l4", "t4b"], kind="move", extra=30),
 Page("t5", "Joining pins", "mallet", B_, "Drive in the four joining pins first.", "From inside the tunnel: the halves jump into line"),
 Page("t6", "Joining bolts", W, B_, "Tighten the eight joining bolts first.", "One big piece"),
 Page("t7", "Hatch socket", "pull through, press in", B_, "Press the hatch's socket into the left wall first.", "The thin lead waits in the gap beside the tunnel. Poke its end through the small hole, push the socket on until it clicks, press it home"),
 Page("m1", "Onto the rail", "crane", "lift down", "Hook on the chest front first.", "Four hooks drop over the rail, clonk. A softer click just before it, left and right: the plugs in the outer hooks have found their sockets", kind="move", extra=60),
 Page("m2", "Bolts behind the intakes", W, "lift down", "Tighten the bolts in both intakes first.", "Your arm goes in up to the shoulder", extra=10)]
OWN = [p.pn for p in P if p.pn.startswith("CH-") and not 901 <= int(p.pn[3:6]) <= 920 and kit.short(p.pn) not in ("CH-195", "CH-199-A", "CH-199-B", "CH-199-C")]; assert not OWN, OWN
NUM, ROOM = (195, 920), (-2.41, 2.41, .885, 2.36, 12.58, 15.34)
for p in P:                                                    # up to 1.4 x 1.0 m: the stand's clamps hold a plate while its cams are turned
    if kit.short(p.pn).split("-")[1] in ("908", "909", "910", "911", "912", "915", "916"): p.holds = "Two clamps of the stand, until its cams are turned"
kit.ways(P, {'CH-906-J': 'springs over the edge of its hole, squeezed', 'CH-906-J@1': 'springs over the edge of its hole, squeezed'})
SUB = Sub("front", "Chest front", NUM, ROOM, PAGES, P, fits=[("CH-906-H", b, "its free end still hangs loose when they go on; atrest() checks them in place") for b in ("CH-915-L", "CH-916-L", "CH-919-B")], view=(150, 18))
def hung(sub, way, names, leave=()):
    """Move the finished thing along its way in against the real pieces of its neighbours, those of `names` that exist."""
    import importlib, os
    walls = [(n, q) for n in names if os.path.exists(os.path.join(kit.HERE, n+".py")) for p in importlib.import_module(n).SUB.pieces for q in p.placed]; bad = {}
    for o in [*kit._steps([*way, (0, 0, 0)]), (0, 0, 0)]:
        for p in sub.pieces:
            if p.page in leave: continue
            for q in p.placed:
                for n, b in walls:
                    if (q.key, b.key) not in bad and kit.meet(q, b, o, 200): bad[q.key, b.key] = f"{q.key} {q.piece.name} meets {n}'s {b.key} {b.piece.name}, {[round(v, 2) for v in o]} from its place"
    print(f"{sub.title} on its way in, against {len(walls)} pieces of {', '.join(names)}:", "clear" if not bad else ""); [print("  FAIL", v) for v in bad.values()]; return bad
def atrest():
    """What the kit's order can't check: the hatch's lead in place among what went on after it, and made-up cable ends going into their sockets."""
    every = [q for p in P for q in p.placed]; bad = set()
    for a in every:
        if a.key == "CH-906-H": bad |= {f"{a.key} touches {b.key} in place" for b in every if b is not a and b.key in ("CH-915-L", "CH-916-L", "CH-919-B") and kit.meet(a, b)}
    r, l = (next(q for q in every if q.key == k) for k in ("CH-906-B", "CH-906-B@l")); c = (1.514, LY, 13.673); g = [tuple(i*.0021 for i in v) for v in kit.itertools.product(range(-13, 14), repeat=3)]
    if any((r.depth([a+b for a, b in zip(c, v)]) > 0) != (l.depth((-c[0]-v[0], c[1]+v[1], c[2]-v[2])) > 0) for v in g): bad.add("CH-906-B: the left socket isn't the right one turned half over, plug side still in front")
    near_ = [q for q in every if q.piece.page in ("r1", "r2", "r3", "r5", "l1", "l2") or q.key.startswith(("CH-906-C", "CH-906-D"))]
    for a in every:
        if not a.key.startswith("CH-199"): continue
        d = (0, 0, .006) if "hook" in a.key else (-.006*a.flip[0], 0, 0)
        bad |= {f"{a.key} meets {b.key} on its way into its socket" for b in near_ if any(kit.meet(a, b, tuple(i*v for v in d), 400) for i in range(1, 13))}
    print("Leads in place, cable ends into their sockets:", "clear" if not bad else ""); [print("  FAIL", v) for v in sorted(bad)]; return bad
def mouth(half=False, off=((0, 0, 0), (0, 0, 0))):
    """The kit draws no holes: the intake's opening as dark patches, lower and upper face plate apart."""
    a = [(1.46+(1.55-1.46)*(14-13.62)/.82, 14.0), (1.90+.16*(14-13.72)/.86, 14.0)]; parts = [([IN_I[0], IN_I[1], a[1], a[0]], off[0]), ([a[0], a[1], IN_I[2], IN_I[3]], off[1])]
    return [([(k*(x+d[0]), FY(x, z)+.004+d[1], z+d[2]) for x, z in q], (34, 34, 36)) for q, d in parts for k in ((1,) if half else (1, -1))]
def pictures():
    """The left half is left out of the exploded picture: it is the right one mirrored."""
    import os
    right = [p.pn for p in P if "@l" not in p.pn and "-L" not in p.pn]; frame = {p.pn for p in P if p.page in ("r1", "r2", "r3", "r4", "r5", "m2")}; run = {p.pn for p in P if p.page == "r5b"}; thin_ = {"CH-906-H", "CH-906-J", "CH-906-J@1"}
    from PIL import Image
    A, B = kit.HERE+"/front-apart.jpg", kit.HERE+"/front-b.jpg"
    kit.draw(SUB, A, 1, only=[k for k in right if k in frame], size=(1300, 1500), view=(35, 20), title="Chest front: the right half's frame, with hooks and rail bolts")
    kit.draw(SUB, B, 1, only=[k for k in right if k not in frame | run | thin_], size=(1500, 1500), view=(35, 20), title="Its armour, and the tunnel that joins the halves", extra=mouth(True, ((0, 1.35, -.12), (0, 1.35, .10))))
    big = Image.new("RGB", (2800, 2350), (247, 246, 240)); big.paste(Image.open(A), (0, 0)); big.paste(Image.open(B), (1300, 0))
    kit.draw(SUB, B, 1, only=[k for k in right if k in run]+["CH-907", "CH-906-A", "CH-906-B"], size=(1400, 850), view=(150, 14), title="The intake's lead, one a side: from the hook to the socket"); big.paste(Image.open(B), (0, 1500))
    kit.draw(SUB, B, 1, only=[*thin_, "CH-919-J", "CH-906-B@l"], size=(1400, 850), view=(20, 16), title="The hatch's thin lead, left half only"); big.paste(Image.open(B), (1400, 1500)); big.save(A, quality=85)
    kit.draw(SUB, B, 0, names=False, size=(1000, 900), view=(35, 18), title="Finished", extra=mouth()); C = Image.open(B).copy(); kit.draw(SUB, B, 0, names=False, size=(1000, 900), view=(200, 18), title="From behind")
    big = Image.new("RGB", (2000, 900)); big.paste(C, (0, 0)); big.paste(Image.open(B), (1000, 0)); big.save(kit.HERE+"/front-together.jpg", quality=85); os.remove(B)
def grows():
    """Eight stages with a person beside each."""
    import os, top, backs, chest_pictures as C
    from PIL import Image
    f = kit.HERE+"/grow.jpg"; big = Image.new("RGB", (2400, 1240))
    to = lambda S, *pg: [p for p in S.pieces if p.page in pg]; r = [f"r{i}" for i in range(1, 13)]; l, t = ["l1", "l2", "l3", "l4"], ["t1", "t2", "t3", "t4b"]
    stages = [("1  Frame of one half", to(SUB, *r[:5]), 12.5), ("2  Lower armour on", to(SUB, *r[:8]), 12.5), ("3  One half done", to(SUB, *r), 12.5), ("4  Two halves, joined over the tunnel", to(SUB, *r, *l, *t, "t5", "t6"), 12.5),
              ("5  The top's frame", to(top.SUB, "f1", "f2", "f3", "f4", "f5"), 14.2), ("6  Roof, collar and nose", [p for p in top.P if p.page != "m2"], 14.2), ("7  A back plate's frame and hook", to(backs.SUB, "b1", "b2", "b3", "b4"), 12.5), ("8  The pair of back plates", backs.P, 12.5)]
    for i, (name, ps, g) in enumerate(stages):
        az = 208 if i == 6 else 28; x0 = min(q.lo[0] for p in ps for q in p.placed); x1 = max(q.hi[0] for p in ps for q in p.placed); px = x0-.45 if i != 6 else x0-.4; y = 1.9 if i < 4 else .2 if i < 6 else -1.2
        ground = [([(x0-.8, y-1.3, g-.004), (x1+.3, y-1.3, g-.004), (x1+.3, y+1.0, g-.004), (x0-.8, y+1.0, g-.004)], (226, 224, 216))]
        kit.draw(kit.Sub("x", name, (0, 0), (), [], ps), f, 0, view=(az, 14), size=(600, 620), names=False, fit=.94, extra=ground+C.person(px, y, g, 180)+(mouth(i == 2) if i in (2, 3) else mouth(True)[:1] if i == 1 else [])); big.paste(Image.open(f), (600*(i % 4), 620*(i//4)))
    big.save(kit.HERE+"/armour-grows.jpg", quality=86); os.remove(f)
if __name__ == "__main__":
    if "draw" in sys.argv: sys.path[:0] = [kit.HERE+"/../../images", kit.HERE+"/.."]; pictures(); grows(); sys.argv.remove("draw")
    bad = atrest() | set(hung(SUB, [(0, .30, .15), (0, 0, .15)], ("base", "skeleton", "neck", "cage", "dock"), ("m2",)))      # the dock's front sockets: the plugs in the outer hooks drop onto them
    if bad: kit.table(SUB); sys.exit(1)
    kit.main(SUB)
