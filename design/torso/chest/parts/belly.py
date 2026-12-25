"""Belly plates with their telescoping rails, springs and catch; the under-chest panel; the two side covers. See kit.py.
Everything is drawn with the belly tucked UP, as it flies. The rails run along the belly's slope, so most shapes are given by height z and depth d behind the top plate's face.
"""
import importlib, math, os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import kit
from kit import Page, Piece, Shape, Sub, box, prism, rod
import chest_checks as K
S = K.SLOPE; UP = K.PLATES[0][0]; N = kit._unit((0, 1, -S)); BK = tuple(-a for a in N); Z = (0, 0, 1); X = (1, 0, 0)
face = lambda z: K.belly_y(z)                                         # the top plate's outer face
at = lambda x, z, d: (x, face(z)-d, z)
up = lambda h: (0, S*h, h)                                            # along the slope
off = lambda *vs: tuple(map(sum, zip(*vs)))
def thru(x, z, d0, d): return off(at(x, z, d0), [a*(d-d0)/math.hypot(1, S) for a in BK])     # on the line through at(x, z, d0) square to the belly, the point at depth d: that line climbs as it goes back
def solid(z0, z1, xa, xb, ya, yb):
    """Six flat sides; every limit is a number or runs straight with height."""
    f = [v if callable(v) else (lambda z, v=v: v) for v in (xa, xb, ya, yb)]
    r = [[(f[0](z), f[2](z), z), (f[1](z), f[2](z), z), (f[1](z), f[3](z), z), (f[0](z), f[3](z), z)] for z in (z0, z1)]; p = []
    for i, sg in ((0, 1), (1, -1), (2, 1), (3, -1)):
        m = (f[i](z1)-f[i](z0))/(z1-z0); p.append((f[i](z0)-m*z0, m, sg/math.hypot(1, m), i//2))
    def depth(q): return min(q[2]-z0, z1-q[2], *[(q[j]-c-m*q[2])*k for c, m, k, j in p])
    return kit._hull(r[0]+r[1], depth, r+[[r[0][i], r[0][(i+1) % 4], r[1][(i+1) % 4], r[1][i]] for i in range(4)])
def slab(x0, x1, d0, d1, z0, z1): return solid(z0, z1, x0, x1, lambda z: face(z)-d1, lambda z: face(z)-d0)
P, G = [], []
def page(id, title, control, where, tell, see, **k): G.append(Page(id, title, control, where, tell, see, **k))
def add(pn, name, add_, job, joint, holds, **k):
    k.setdefault("page", G[-1].id); pg = k.pop("page"); p = Piece(pn, name, pg, add_, job, joint, holds, **k); P.append(p); return p
WR = "torque wrench"
def bolt(pn, o, d, L, r, into, job, joint="thread", ats=((0, 0, 0),), sink=0, mirror="x", **k):
    """A screw into the face at o along d, its head on that face or sunk by `sink`; L- numbers have the low head. Its hole is cut in every piece of `into`."""
    h, hr = (1.4*r, 1.6*r) if pn[0] == "L" else (2*r, 1.5*r); face_, o = o, off(o, [a*sink for a in d]); sh = [rod(o, d, L, r), rod(off(o, [-a*h for a in d]), d, h, hr)]
    p = add(pn, "", sh, job, joint, "thread, by hand", way=[tuple(-a*(L+.02) for a in d)], at=ats, mirror=mirror, carry="pocket", tool=k.pop("tool", WR), mat=k.pop("mat", "steel"), label=k.pop("label", False), **k)
    for q in into:
        for a in ats:
            q.cut.append(rod(off(o, a, [-v*.001 for v in d]), d, L+.002, r+.0004))
            if sink: q.cut.append(rod(off(face_, a, [-v*.002 for v in d]), d, sink+.002, hr+.0005))
    return p
def nut(pn, o, d, r, h, ats, job): return add(pn, "", [rod(o, d, h, .0075, .0041)], job, "thread", "spun on by hand", way=[tuple(a*.05 for a in d)], at=ats, mirror="x", carry="pocket", tool=WR, mat="steel", label=False)

# --- the three plates, outside one first here only because the drawing is built from the front; each is bench work of its own ----------------------
KEYS = (11.86, 11.95, 12.06, 12.15); DROP = .015; HEAD = .0138                         # stud heights when hung; the plate goes on this much higher
w_ = lambda k: (lambda z: K.belly_w(z-UP+K.PLATES[k][0])); TOPZ = K.PLATES[0][1]
NAME = {0: "top", 1: "middle", 2: "bottom"}; STR = (.19, .21); RIBC = .05
def plate(k):
    d = K.BELLY_STEP*k; w = w_(k); n = NAME[k]; tag = "" if k == 0 else "@"+n
    page("p"+n, f"{n.capitalize()} plate", "press" if k != 2 else "lay in", "bench", f"Build the {n} belly plate first.", "A tray of three crossed ribs and folded edges; tap it and it no longer rings" if k == 0 else "The same frame in a narrower skin", waits=[])
    y0, y1 = (lambda z: face(z)-d-.025), (lambda z: face(z)-d); yi = lambda z: face(z)-d-.006
    skin = add("CH-951-"+"CBA"[k], f"{n.capitalize()} skin", [solid(UP, TOPZ, lambda z: -w(z), w, yi, y1), solid(UP, UP+.006, lambda z: -w(z), w, y0, yi), solid(TOPZ-.006, TOPZ, lambda z: -w(z), w, y0, yi)]
        +[solid(UP+.006, TOPZ-.006, *a, y0, yi) for a in ((lambda z: w(z)-.006, w), (lambda z: -w(z), lambda z: .006-w(z)))]
        +[rod(at(s*(w(z)-RIBC), z, d+.0055), (0, -1, 0), .0175, .004) for s in (1, -1) for z in (11.78, 12.105)], "The plate you see: folded edges all round, four studs inside", "hangs on four studs of its slides", "lies face down on the bench", way=[(0, -.35, 0)], carry="two-hand", mat="ivory", made="6 mm aluminium", apart=(0, .95-.42*k, -.12*k))
    c = lambda z: w(z)-RIBC
    rib = add("CH-952"+tag, "Slant rib", [solid(UP+.007, TOPZ-.007, lambda z: c(z)-.028, lambda z: c(z)+.028, y0, yi)], "Stiffens a side; its keyholes hang the plate", "two nuts on the skin's studs", "drops over the studs", way=[(0, -.25, 0)], mirror="x", hands=True, mat="frame", made="aluminium", apart=(.10, .82-.42*k, -.12*k))
    for z in KEYS:
        on = lambda e, h: off(thru(c(z), z, d+HEAD, d+e), up(h)); rib.cut += [kit.bar(on((a+b)/2, -DROP), on((a+b)/2, h), 2*w1, (b-a)/math.hypot(1, S), N) for a, b, w1, h in ((.005, .032, .0065, .0065), (.005, .0185, .0135, .0125))]+[rod(on(.030, -DROP), N, .03, .0135)]
    rib.cut += [rod(at(c(z), z, d+.03), (0, 1, 0), .03, .0045) for z in (11.78, 12.105)]+[rod(at(c(z), z, d+.0145), (0, -1, 0), .02, .010) for z in (11.78, 12.105)]
    add("CH-953"+tag, "Stringer", [slab(*STR, d+.0065, d+.025, UP+.0065, TOPZ-.0065)], "Keeps the flat skin from drumming", "sprung in under the folded edges", "its own spring", way=[(0, -.2, 0)], mirror="x", mat="frame", made="aluminium", apart=(0, .72-.42*k, -.12*k), cut=[rod(at(.2, 11.945, d+.053), N, .037, .0034)])      # the hole takes a bar ear's screw on the bottom plate
    nut("N-08"+tag, at(c(11.78), 11.78, d+.0162), (0, -1, 0), .004, .0065, [(0, 0, 0), off((.31*.325, 0, 0), up(.325))], "Holds a rib to the skin").apart = (.10, .66-.42*k, -.12*k)
    z = KEYS[0] if k == 2 else KEYS[2]; add("CH-979-B"+tag, "Snap leaf", [slab(c(z)-.007, c(z)+.007, d+.0075, d+.0185, z-DROP-.0105, z-DROP-.002)], "Jumps out under a stud when the plate is home, so it can't lift off", "its foot is trapped behind the rib", "friction", way=[tuple(.2*a for a in BK)], mirror="x", carry="pocket", mat="yellow", made="spring steel", apart=(.10, .56-.42*k, -.12*k))
    if k:
        b = add("CH-954"+tag, "Glide button", [rod(thru(.2, 12.15, d-.01, d-.0045), BK, .0043, .0115), rod(thru(.2, 12.15, d-.01, d-.0005), BK, .0060, .0081)], "Keeps the plates 5 mm apart and quiet", "its peg is pressed into the skin", "tight hole", way=[(0, 0, 0)], mirror="x", carry="pocket", mat="rubber", made="nylon", apart=(0, 1.08-.42*k, -.12*k)); skin.cut.append(rod(at(.2, 12.15, d-.01), BK, .017, .008)); skin.cut.append(rod(at(-.2, 12.15, d-.01), BK, .017, .008))
    return skin, rib
plate(0)
(uw0, uy0, uz0), (uw1, uy1, uz1), ut = K.UNDER; ug = (uy1-uy0)/(uz1-uz0); uw = lambda z: uw0+(uw1-uw0)*(z-uz0)/(uz1-uz0)
ub = lambda z: uy0+ut+(z-uz0)*ug; urear = lambda z: ub(z)-ut                        # front face; rear face. A depth e in y is e*.46 thick
page("pan", "Under-chest panel", "bolt", "bench", "Build the under-chest panel first.", "A shallow tray with two pegs behind and two slots near its front edge", waits=[])
usk = add("CH-977-A", "Panel skin", [solid(uz0, uz1, lambda z: -uw(z), uw, lambda z: ub(z)-.0135, ub)]+[solid(uz0, uz1, *a, urear, lambda z: ub(z)-.0135) for a in ((lambda z: uw(z)-.006, uw), (lambda z: -uw(z), lambda z: .006-uw(z)))]
    +[rod((s*.71, ub(z)-.012, z), kit._unit((0, -1/ug, 1)), .034, .004) for s in (1, -1) for z in (12.31, 12.45)], "The sloping plate you see, with folded sides and four studs", "hangs on two pegs, held by two turn studs", "lies face down on the bench", way=[(0, .3, 0)], carry="two-hand", mat="ivory", made="6 mm aluminium", apart=(0, .35, -.30))
UN = kit._unit((0, -1/ug, 1))
ube = add("CH-977-B", "Panel bearer", [solid(12.25, 12.475, .70, .80, lambda z: ub(z)-.055, lambda z: ub(z)-.0140), solid(12.285, 12.315, .73, .77, lambda z: ub(z)-.095, lambda z: ub(z)-.055)], "Carries a peg and a turn stud", "two nuts on the skin's studs", "drops over the studs", way=[tuple(.2*a for a in UN)], mirror="x", mat="frame", made="aluminium", apart=(0, .22, .12), cut=[rod((.71, ub(z)-.012, z), UN, .05, .0043) for z in (12.31, 12.45)])
ucb = add("CH-977-C", "Cross stiffener", [solid(12.36, 12.40, -.69, .69, lambda z: ub(z)-.070, lambda z: ub(z)-.0140)], "Stops the wide skin sagging", "its tongues are pressed into the bearers' notches", "tight notches", way=[tuple(.2*a for a in UN)], mat="frame", made="aluminium", apart=(0, .16, .20))
ucb.add.append(solid(12.37, 12.39, -.72, .72, lambda z: ub(z)-.045, lambda z: ub(z)-.030)); ucb.__init__(ucb.pn, ucb.name, ucb.page, ucb.add, ucb.job, ucb.joint, ucb.holds, way=ucb.way[:-1], mat="frame", made="aluminium", apart=ucb.apart)
ube.cut.append(solid(12.3695, 12.3905, .69, .7205, lambda z: ub(z)-.12, lambda z: ub(z)-.029))
z = 12.31; o = off((.71, ub(z)-.012, z), [a*.0262 for a in UN])
add("N-08@panel", "", [rod(off(o, [a*.0005 for a in UN]), UN, .0065, .0075, .0041)], "Holds a bearer to the skin", "thread", "spun on by hand", way=[tuple(a*.05 for a in UN)], at=[(0, 0, 0), (0, .14*ug, .14)], mirror="x", carry="pocket", tool=WR, mat="steel", apart=(0, .16, .24), label=False)
ube.cut += [rod(off((.71, ub(z)-.012, z), [a*.0265 for a in UN]), UN, .05, .0095) for z in (12.31, 12.45)]
yp = ub(12.30)-.095
add("CH-977-E", "Panel peg", [rod((.75, yp+.030, 12.30), (0, -1, 0), yp+.030-1.275, .0083), rod((.75, 1.275, 12.30), (0, -1, 0), .015, .0083, 0, .004)], "Carries the panel's lower edge", "thread in the bearer", "thread, by hand", way=[(0, -.2, 0)], mirror="x", carry="pocket", tool=WR, mat="steel", apart=(0, -.1, .02)); ube.cut.append(rod((.75, yp+.032, 12.30), (0, -1, 0), .05, .0085))
TY = 1.79; tz = uz0+(TY-ut-uy0)/ug                                       # skin's front face at the turn studs
ts = add("CH-977-G", "Turn stud", [rod((.75, TY, tz-.001), Z, .006, .013), rod((.75, TY, tz+.005), Z, 12.519-tz-.005, .0070), box(.739, .761, TY-.0035, TY+.0035, 12.506, 12.512)], "Push up and turn a quarter: its cross pin rides up the cup", "a spring ring keeps it in the panel", "loose in its hole", way=[(0, 0, -.12)], mirror="x", carry="pocket", mat="dark", apart=(0, .30, -.42))
usk.cut += [rod((s*.75, TY, tz-.02), Z, .06, .0076) for s in (1, -1)]+[rod((s*.75, TY, tz-.02), Z, .0255, .0135) for s in (1, -1)]; usk.cut += [box(*sorted((s*.738, s*.762)), TY-.0045, TY+.0045, tz-.02, tz+.05) for s in (1, -1)]; ube.cut += [box(.738, .762, TY-.0045, TY+.0045, tz-.02, 12.53), rod((.75, TY, tz-.02), Z, .12, .0076), rod((.75, TY, tz-.02), Z, .0255, .0135)]
ube.cut += [rod(off(o, (.08, 0, 0)), UN, L, q) for o, L, q in [((.71, ub(z)-.012, z), .05, .0043) for z in (12.31, 12.45)]+[(off((.71, ub(z)-.012, z), [a*.0265 for a in UN]), .05, .0095) for z in (12.31, 12.45)]]+[solid(12.3695, 12.3905, .7795, .81, lambda z: ub(z)-.12, lambda z: ub(z)-.029)]      # the same holes and notch on its other side: one bearer fits either hand
add("R-14", "", [rod((.75, TY, 12.4595+.018), Z, .0012, .0115, .0068)], "Keeps the stud in the panel", "snaps on", "snap", way=[(0, 0, .02)], mirror="x", carry="pocket", mat="steel", apart=(0, .30, .30), label=False)
plate(1); plate(2); DB = K.BELLY_STEP*2+.025           # the bottom plate's back

BAR = .098; BZ = 11.923                                             # the pull bar: depth and height
page("bar", "Pull bar", "screw", "bench", "Fit the pull bar and its strap first.", "Pull the strap: the bar gives 10 mm and springs back", waits=["pbottom"])
bar_ = add("CH-955", "Pull bar", [rod((-.225, face(BZ)-BAR, BZ), X, .45, .008)], "Takes your pull; its first 10 mm open the catch, then it takes the plate along", "trapped in the slots of its two ears", "lies in the ears", way=[(0, -.06, 0)], mat="steel", apart=(0, -.62, -.25))
ear = add("CH-956", "Bar ear", [slab(.186, .214, DB, .112, 11.89, 11.955)], "Carries the bar in a slot 10 mm longer than the bar needs", "a screw into the stringer, a toe in the rib's groove", "hand, then the screw", way=[(.06, 0, 0)], mirror="x", mat="dark", apart=(0, -.50, -.25), cut=[slab(.18, .22, BAR-.0088, .113, 11.904, 11.9318)])
bolt("H-06035@ear", at(.2, 11.945, .112), N, .035, .003, [ear], "Holds an ear").apart = (0, -.75, -.25)
add("CH-957", "Bar spring", [slab(.216, .222, BAR-.004, BAR+.004, 11.895, 11.9145)], "Pushes the bar back up", "hooked round the ear", "its own hook", way=[(.05, 0, 0)], mirror="x", carry="pocket", mat="steel", made="spring steel", apart=(.12, -.62, -.25))
strap_ = add("CH-958", "Pull strap", [slab(-.03, .03, BAR-.0105, BAR-.0085, 11.676, BZ), solid(11.676, BZ, -.03, .03, lambda z: face(z)-.0945-.014*(z-11.676)/(BZ-11.676), lambda z: face(z)-.0925-.014*(z-11.676)/(BZ-11.676)), slab(-.03, .03, .0875, .0945, 11.674, 11.678), slab(-.03, .03, BAR-.0105, BAR+.0105, BZ+.0092, BZ+.0112)], "The only thing you see: 26 mm of yellow under the plates' foot", "sewn round the bar", "loops over the bar's end before the ears", way=[(.3, 0, 0)], mat="yellow", made="webbing", apart=(0, -.62, -.42))
P.insert(P.index(ear), P.pop(P.index(strap_)))                        # the strap is on the bar before the ears close its ends

# --- rails: a slide in a channel in a channel -------------------------------------------------------------------------------------------------------
D0, D1 = .095, .143; DX = .032; RZ = (12.42, 12.20); MID = .120            # channel depth; one joint to the next; rollers
def channel(x0, z0, z1, web=.006): x1 = x0+.029; return [slab(x1-web, x1, D0, D1, z0, z1), slab(x0, x1-web, D0, D0+.010, z0, z1), slab(x0, x1-web, D1-.008, D1, z0, z1)]
two = [(0, 0, 0), (DX, 0, 0)]; four = [off(a, up(h)) for a in two for h in (0, RZ[0]-RZ[1])]
RA = lambda dx, h=0: (dx, -.55, h)
CZ = 11.84; tops = {}
def joint(j, inn, ch):
    """The same joint twice: rollers, pins and pick-up hook on `inn`, which runs in the channel `ch`."""
    t = "" if j == 0 else "@2"; o = DX*j; q = lambda *a: off((o, 0, 0), at(*a)); x = .12+.33*j; two = [(0, 0, 0), up(RZ[0]-RZ[1])]
    hook = add("CH-964"+t, "Pick-up hook", [slab(.6003+o, .6068+o, .110, .130, 12.155, 12.212), slab(.6068+o, .622+o, .108, .132, 12.155, 12.171)], "Lands on the rubber and drags the next slide along", "clamped by the lower roller's pin; its heel keeps it square", "the pin", way=[(.10, 0, 0)], mirror="x", mat="yellow", apart=RA(x+.08, -.14), hands=True)
    add("CH-965"+t, "Roller", [rod(q(.608, RZ[1], MID), X, .009, .0136, .0054)], "Runs between a channel's two flanges", "turns on its pin", "slips on the pin", way=[(.10, 0, 0)], at=two, mirror="x", carry="pocket", mat="brass", made="bronze", apart=RA(x+.10, 0))
    add("CH-966"+t, "Roller pin", [rod(q(.594, RZ[1], MID), X, .0235, .005), rod(q(.6175, RZ[1], MID), X, .0045, .0075)], "Axle for a roller", "thread in the slide", "thread, by hand", way=[(.10, 0, 0)], at=two, mirror="x", carry="pocket", tool=WR, mat="steel", apart=RA(x+.15, 0))
    inn.cut += [rod(q(.587, z, MID), X, .02, .0052) for z in RZ]; hook.cut.append(rod(q(.599, RZ[1], MID), X, .01, .0053)); ch()
    c = P[-1]; stop = add("CH-961"+t, "Stop block", [slab(.604+o, .624+o, .107, .133, 11.725, 11.747), slab(.610+o, .618+o, .116, .124, 11.747, 11.751)], "Ends the travel", "a screw through the channel's back", "sits in the channel", way=[up(-.06)], mirror="x", carry="pocket", mat="steel", apart=RA(x+.22, -.14))
    add("CH-962"+t, "Stop rubber", [slab(.604+o, .624+o, .107, .133, 11.747, 11.755)], "Turns a bang into a clack", "a hole pressed over the block's peg", "tight fit", way=[(0, 0, 0)], mirror="x", carry="pocket", mat="rubber", made="rubber", apart=RA(x+.22, -.09), cut=[slab(.6098+o, .6182+o, .1158, .1242, 11.746, 11.7512)])
    bolt("L-06016@stop"+t, q(.614, 11.736, .143), N, .016, .003, [stop, c], "Holds a stop block; low and sunk, because the slide runs past it", sink=.0044).apart = RA(x+.22, -.20)
    c.cut += [rod(off((o, 0, 0), thru(.614, 12.455, .1425, .15)), N, .06, .0042)]
    add("D-08045"+t, "", [rod(q(.614, 12.455, .1425), N, .045, .004)], "Stops a slide leaving at the top", "tight hole across the channel", "tight hole", way=[tuple(-.07*a for a in N)], mirror="x", carry="pocket", tool="mallet", mat="steel", apart=RA(x+.17, .22))
page("inner", "Inner slide", "screw in", "bench", "Screw the rollers onto the inner slides first.", "Two bronze wheels on a flat bar; spin each with a finger", waits=[])
inner = add("CH-963", "Inner slide", [slab(.588, .600, D0, .135, 11.82, 12.66)], "Carries the bottom plate; two notches in its back edge are for the catch", "rollers in the middle slide, a pin across the top", "lies on the bench", way=[(-.12, 0, 0)], mirror="x", carry="two-hand", mat="steel", apart=RA(.12, .10))
inner.cut += [slab(.587, .601, .1255, .136, z-.0068, z+.0068) for z in (CZ, CZ+.80)]
def mid_ch():
    page("middle", "Middle slide", "slide", "bench", "Slide the inner slides into the middle ones first.", "It runs, then stops on rubber: clack. A pin shuts the top", waits=["inner"], extra=10)
    add("CH-960", "Middle slide", channel(.603, 11.72, 12.48), "Carries the middle plate, and is a channel for the inner slide", "rollers in the fixed channel, a pin across the top", "lies on the bench", way=[up(-.9)], mirror="x", carry="two-hand", mat="dark", apart=RA(.42, .05), hands=True)
def fix_ch():
    page("fixed", "Fixed channel", "tap in", "bench", "Slide the middle slides into the fixed channels first.", "The same joint, one size out. Now it clacks twice, and the middle slide clicks up", waits=["middle"], extra=10)
    add("CH-959", "Fixed channel", channel(.635, 11.70, 12.50), "Stays put; the middle slide hangs in it", "bolted to both cross ties", "lies on the bench", way=[up(-.9)], mirror="x", carry="two-hand", apart=RA(.75), hands=True)
joint(0, inner, mid_ch); middle = next(p for p in P if p.pn == "CH-960"); joint(1, middle, fix_ch); fixed = next(p for p in P if p.pn == "CH-959")
leaf = add("CH-979-A", "Click spring", [slab(.655, .658, .108, .134, 12.345, 12.412), slab(.651, .655, .110, .127, 12.399, 12.411), slab(.651, .655, .1275, .134, 12.350, 12.366)], "A hump under the middle slide's pin: the middle plate stays up until it is dragged", "a screw through the channel's side", "sits in the channel", way=[(0, 0, 0)], mirror="x", carry="pocket", mat="yellow", made="spring steel", apart=RA(.95, .10), hands=True)
bolt("H-06010", at(.663, 12.358, .1308), (-1, 0, 0), .010, .003, [leaf, fixed], "Holds a click spring").apart = RA(1.02, .10); fixed.cut.append(rod(at(.663, 12.358, .1308), X, .002, .0050))

# --- frame that carries the rails -------------------------------------------------------------------------------------------------------------------
TZ = (12.42, 12.00)
page("ties", "Cross ties", "bolt", "bench", "Bolt both cross ties to the rails first.", "Two loose rails become one ladder", waits=["fixed"])
tie = add("CH-967", "Cross tie", [slab(-1.01, 1.01, .145, .165, TZ[0], TZ[0]+.05)], "Joins the rails and carries everything else", "a screw into each channel", "lies across the rails", way=[(0, -.25, 0)], at=[(0, 0, 0), up(TZ[1]-TZ[0])], carry="two-hand", mat="frame", apart=(0, -.75, .1))
bolt("H-08025@tie", at(.650, TZ[0]+.025, .165), N, .025, .004, [], "Holds a tie to a rail", sink=.002, ats=[(0, 0, 0), up(TZ[1]-TZ[0])]).apart = (0, -.95, .1)
tie.cut += [rod(at(s*.650, TZ[0]+.025, .1655), N, .03, .0044) for s in (1, -1)]+[rod(at(s*.650, TZ[0]+.025, .1655), N, .0025, .0065) for s in (1, -1)]; fixed.cut += [rod(at(.650, z+.025, .1655), N, .030, .0044) for z in TZ]
page("straps", "Straps", "screw", "bench", "Screw the joining arms onto the slides first.", "Each slide grows an arm, one reaching past the other", waits=["ties"])
cx = lambda k, z: w_(k)(z)-RIBC
s2 = add("CH-968-A", "Bottom strap", [slab(.585, .715, .087, D0, 11.835, 11.975)], "Joins the bottom plate to the inner slide", "two sunk screws", "hand, then a screw", way=[(-.3, 0, 0)], mirror="x", mat="steel", apart=(.02, .02, -.62), hands=True)
s1 = add("CH-968-B", "Middle strap", [slab(.603, .885, .087, D0, 12.035, 12.175)], "Joins the middle plate to the middle slide, round the outside of the bottom plate", "two sunk screws", "hand, then a screw", way=[(.45, 0, 0)], mirror="x", mat="steel", apart=(.62, .0, -.3))
def sunk(tag, x, z, q): p = bolt("L-06012@"+tag, at(x, z, .0870), BK, .012, .003, q, "Holds a strap; low and sunk, because the plates hang close in front", ats=[(0, 0, 0), up(.07)], sink=.0044); p.way = [(0, .0, 0)]; return p
sunk("s2", .594, 11.87, [s2, inner]).apart = (.02, .12, -.62); sunk("s1", .614, 12.07, [s1, middle]).apart = (.62, .12, -.3)
page("studs", "Top arms and studs", "screw in", "bench", "Screw in all twelve hang studs first.", "Yellow mushroom heads at three depths: two a side for each plate", waits=["straps"])
s0 = add("CH-968-C", "Top arm", [slab(.94, 1.01, .120, .145, 12.03, 12.47), slab(.94, 1.01, .027, .120, 12.03, 12.18)], "Holds the top plate still", "a screw through the cross tie", "hand, then a screw", way=[(.3, 0, 0)], mirror="x", mat="dark", apart=(.75, .05, 0), hands=True)
b0 = bolt("H-12040@arm", at(.975, 12.445, .165), N, .040, .006, [s0], "Holds a top arm"); b0.apart = (.75, -.95, .1); tie.cut += [rod(at(s*.975, 12.445, .166), N, .05, .0064) for s in (1, -1)]
stud = lambda x, z, d: [rod(at(x, z, d+HEAD), BK, .0040, .0095), rod(off(at(x, z, d+HEAD), [a*.0038 for a in BK]), BK, .0166, .0055)]
def studs(k, zs, q, tag):
    d = K.BELLY_STEP*k; back = {2: .087, 1: .087, 0: .027}[k]; z = zs[0]; dz = zs[1]-zs[0]
    add("CH-969"+tag, "Hang stud", stud(cx(k, z), z, d), "A mushroom head: the plate's keyhole goes over it and drops", "thread in its strap", "thread, by hand", way=[(0, 0, 0)], at=[(0, 0, 0), off((.31*dz, 0, 0), up(dz))], mirror="x", carry="pocket", tool=WR, mat="yellow", apart={2: (.02, .20, -.62), 1: (.62, .20, -.3), 0: (.75, .25, 0)}[k])
    q.cut += [rod(thru(cx(k, a), a, d+HEAD, back-.001), BK, .02, .0060) for a in zs]
studs(2, KEYS[:2], s2, ""); studs(0, KEYS[2:], s0, "@0")
# the middle plate's studs stand 30 mm further forward, on a boss of the strap
s1.add += [rod(thru(cx(1, z), z, K.BELLY_STEP+HEAD, .057), BK, .0305, .013) for z in KEYS[2:]]; s1.__init__(s1.pn, s1.name, s1.page, s1.add, s1.job, s1.joint, s1.holds, way=s1.way[:-1], cut=s1.cut, mirror="x", hands=True, mat="steel", apart=s1.apart)
z = KEYS[2]; dz = KEYS[3]-z
add("CH-969@1", "Hang stud", stud(cx(1, z), z, K.BELLY_STEP), "A mushroom head: the plate's keyhole goes over it and drops", "thread in its strap", "thread, by hand", way=[(0, 0, 0)], at=[(0, 0, 0), off((.31*dz, 0, 0), up(dz))], mirror="x", carry="pocket", tool=WR, mat="yellow", apart=(.62, .20, -.3))
s1.cut += [rod(thru(cx(1, a), a, K.BELLY_STEP+HEAD, .056), BK, .045, .0060) for a in KEYS[2:]]

# --- springs that carry the weight -------------------------------------------------------------------------------------------------------------------
page("lift", "Lift springs", "press", "bench", "Fit both lift springs first.", "Pull the inner slides down and let go: they climb back by themselves", waits=["studs"], extra=15)
DZ, DD = 12.525, .1545; bx = (.531, .584)
brk = add("CH-970-A", "Spring bracket", [slab(bx[0], bx[1], .1455, .1645, 12.47, 12.477), slab(bx[0], bx[0]+.006, .1455, .1645, 12.477, 12.537), slab(bx[1]-.006, bx[1], .1455, .1645, 12.477, 12.537), slab(.509, bx[0], .1455, .1645, 12.47, 12.480), slab(bx[1], .606, .1455, .1645, 12.47, 12.480)], "Holds the drum on top of the upper tie", "a screw each side, down into the tie", "stands on the tie", way=[(0, 0, .2)], mirror="x", mat="frame", apart=(-.12, -.6, .42), cut=[rod(at(.5, DZ, DD), X, .1, .0052)])
bolt("H-08025@brk", at(.518, 12.480, DD), (0, -S*.0, -1), .025, .004, [brk, tie], "Holds a spring bracket", ats=[(0, 0, 0), (.079, 0, 0)]).apart = (-.18, -.6, .60)
tie.cut += [rod((-x, face(12.48)-DD, 12.481), (0, 0, -1), .027, .0044) for x in (.518, .597)]
add("CH-970-B", "Spring drum", [rod(at(.539, DZ, DD), X, .037, .024, .0053), rod(at(.539, DZ, DD), X, .003, .040, .0053), rod(at(.573, DZ, DD), X, .003, .040, .0053)], "The spring winds up on it", "turns on its axle", "hand", way=[(0, 0, .2)], mirror="x", mat="brass", made="bronze", apart=(-.12, -.6, .62))
drum_y = face(DZ)-DD
tape = add("CH-970-C", "Lift spring", [rod(at(.5435, DZ, DD), X, .028, .038, .0243), slab(.5435, .5715, .1140, .1155, 12.350, 12.50)], "A flat spring that always wants to roll up: the same pull all the way, about the weight of two plates", "coiled on the drum; its loop goes over the peg", "its own coil", way=[up(.3)], mirror="x", mat="steel", made="spring steel", apart=(-.12, -.6, .80))
add("CH-970-D", "Drum axle", [rod(at(.527, DZ, DD), X, .061, .005), rod(at(.523, DZ, DD), X, .004, .008)], "Drum turns on it", "a spring ring in its groove", "slides through", way=[(-.12, 0, 0)], mirror="x", carry="pocket", mat="steel", apart=(-.32, -.6, .62), cut=[rod(at(.5857, DZ, DD), X, .0012, .02, .0042)])
add("R-10", "", [rod(at(.5858, DZ, DD), X, .0010, .0085, .0045)], "Keeps the axle in", "snaps into the groove", "snap", way=[(.02, 0, 0)], mirror="x", carry="pocket", mat="steel", apart=(.02, -.6, .62), label=False)
peg = add("CH-970-E", "Tape peg", [rod(at(.592, 12.343, .1195), (-1, 0, 0), .053, .005), rod(at(.5395, 12.343, .1195), (-1, 0, 0), .003, .009)], "The spring's loop pulls the inner slide up by it", "thread in the inner slide", "thread, by hand", way=[(-.12, 0, 0)], mirror="x", carry="pocket", tool=WR, mat="steel", apart=(-.3, -.45, .25)); inner.cut.append(rod(at(.587, 12.343, .1195), X, .014, .0052))

# --- the catch ---------------------------------------------------------------------------------------------------------------------------------------
page("catch", "Catch bolts", "drop in", "bench", "Fit both catch bolts first.", "A square nose fills each notch: up is locked", waits=["lift"])
SH = (11.944, .182)                                                  # the catch shaft
block = add("CH-971", "Catch block", [slab(.580, .664, .145, .169, 11.822, 11.963), slab(.632, .664, .165, .197, 11.923, 11.963)], "Guides the bolt; carries the shaft", "two screws into the fixed channel", "hand, then a screw", way=[(0, -.25, 0)], mirror="x", mat="dark", apart=(-.1, -.95, -.35), cut=[slab(.5882, .6008, .14, .175, CZ-.0067, CZ+.0067), rod(at(.62, *SH), X, .05, .0082), rod(at(.579, *SH), X, .053, .0150)], hands=True)
bolt("H-08030@block", at(.650, 11.845, .169), N, .030, .004, [block, fixed], "Holds a catch block", ats=[(0, 0, 0), up(.045)]).apart = (.02, -1.15, -.35)
cb = add("CH-972", "Catch bolt", [slab(.5885, .6005, .127, .194, CZ-.006, CZ+.006)], "Fills a notch in the inner slide: one notch for up, one for down", "slides in the block; the arm pulls it", "its square hole", way=[(0, -.12, 0)], mirror="x", carry="pocket", mat="yellow", apart=(-.1, -1.15, -.45), cut=[rod(at(.58, CZ, SH[1]), X, .03, .0032)])
page("shaft", "Catch shaft", "slide", "bench", "Push the catch shaft through both blocks first.", "One turn of the shaft draws both bolts", waits=["catch"])
arm = [slab(x, x+.004, SH[1]-.005, SH[1]+.005, CZ-.007, SH[0]-.007) for x in (.5835, .6015)]+[rod(at(.5835, *SH), X, .022, .014, .0082)]
crank = add("CH-973-A", "Catch arm", arm, "Draws a bolt back", "pinned to the shaft", "sits on the shaft", way=[(0, -.12, 0)], mirror="x", mat="steel", apart=(-.1, -1.2, -.25), cut=[slab(.58, .61, SH[1]-.0032, SH[1]+.0032, CZ-.0045, CZ+.0045)])
add("CH-973-C", "Shaft spring", [rod(at(.609, *SH), X, .019, .0135, .0083)], "Pushes both bolts forward: they snap in by themselves", "one leg on the arm, one on the block", "sits on the shaft", way=[(0, 0, 0)], mirror="x", carry="pocket", mat="steel", made="spring steel", apart=(.05, -1.2, -.25))
lever = add("CH-973-D", "Trip lever", [rod(at(.085, *SH), X, .020, .015, .0082), kit.bar(at(.095, SH[0]-.004, SH[1]-.012), at(.095, 11.9095, .0925), .012, .008, (0, 0, 1))], "The pull bar presses it down in its first 10 mm, then slips off", "pinned to the shaft", "sits on the shaft", way=[(0, -.12, 0)], mat="yellow", apart=(0, -1.2, -.3))
tab = add("CH-973-E", "Thumb tab", [rod(at(.962, *SH), X, .022, .015, .0082), slab(.965, .981, SH[1]-.005, SH[1]+.005, 11.862, SH[0]-.007)], "Hold it back and the belly climbs up again", "pinned to the shaft's end", "sits on the shaft", way=[(.05, 0, 0)], mirror="x", mat="yellow", apart=(.25, -1.2, -.1))
shaft = add("CH-973-B", "Catch shaft", [rod(at(-.985, *SH), X, 1.97, .008)], "Makes the two catches work as one", "turns in both blocks", "slides through", way=[(2.1, 0, 0)], mat="steel", apart=(0, -1.35, -.1))
page("cpins", "Shaft pins", "tap in", "bench", "Tap the pins into the catch shaft's arms first.", "Push a thumb tab: both bolts slip out of their notches together. Let go: clack", waits=["shaft"], extra=10)
add("D-06025", "", [rod(at(.582, CZ, SH[1]), X, .025, .003)], "Joins an arm to its bolt", "tight in the bolt, free in the arm's slots", "tight hole", way=[(-.06, 0, 0)], mirror="x", carry="pocket", tool="mallet", mat="steel", apart=(-.25, -1.15, -.45))
for tag, x, own in (("@arm", .5945, crank), ("@tab", .973, tab), ("@lever", .095, lever)):
    add("D-04030"+tag, "", [rod(at(x, SH[0]+.0160, SH[1]), (0, -S, -1), .030, .002)], "Pins it to the shaft", "tight hole", "tight hole", way=[up(.05)], mirror="" if own is lever else "x", carry="pocket", tool="mallet", mat="steel", label=False, apart=off(own.apart, (0, 0, .12)))
    c = rod(at(x, SH[0]+.02, SH[1]), (0, -S, -1), .045, .0022); own.cut.append(c); shaft.cut.append(c); shaft.cut += [] if own is lever else [rod(at(-x, SH[0]+.02, SH[1]), (0, -S, -1), .045, .0022)]

page("hook", "Floor hooks", "bolt", "bench", "Bolt both floor hooks to the upper tie first.", "The ladder grows two hooks", waits=["cpins"])
HX = (.890, .935); HM = .9125
fh = add("CH-974-A", "Floor hook", [box(*HX, 1.254, 1.284, 12.215, 12.42), box(*HX, 1.16, 1.254, 12.402, 12.420), prism([(1.16, 12.42), (face(12.42)-.166, 12.42), (face(12.47)-.166, 12.47), (1.16, 12.47)], "x", *HX)], "Hooks over the front edge of the chest's floor", "a screw through the tie; the jaw below", "hand, then the screw", way=[(0, -.25, 0)], mirror="x", carry="two-hand", mat="yellow", apart=(.2, -.95, .3))
b = bolt("H-12050@hook", at(HM, 12.445, .145), BK, .050, .006, [fh, tie], "Holds a floor hook"); b.apart = (.2, -.6, .3); b.way = [(0, 0, 0)]; tie.cut.append(rod(at(-HM, 12.445, .144), BK, .06, .0064))
page("parms", "Panel arms", "screw", "bench", "Screw both panel arms to the floor hooks first.", "Two arms reach out in front", waits=["hook"])
add("CH-977-H", "Turn cup", [rod((.75, TY, 12.4925), Z, .0285, .0152, .0125), rod((.75, TY, 12.4925), Z, .010, .0125, .0082)], "Two ramps inside pull the turn stud up tight", "pressed into the arm", "tight fit", way=[(0, 0, .3)], mirror="x", carry="pocket", mat="brass", made="bronze", apart=(0, .30, .42), cut=[box(.738, .762, TY-.0045, TY+.0045, 12.49, 12.5045)])
add("CH-977-F@hook", "Rubber ring", [rod((.75, 1.2545, 12.30), (0, 1, 0), .029, .0163, .0085)], "A quiet socket for a peg", "pressed into its hole", "tight fit", way=[(0, 0, .3)], mirror="x", carry="pocket", mat="rubber", made="rubber", apart=(-.1, -.25, .3))
uar = add("CH-977-D", "Panel arm", [box(.72, .935, 1.165, 1.30, 12.4715, 12.510), box(.72, .78, 1.23, 1.835, 12.492, 12.535), box(.72, .78, 1.258, 1.284, 12.275, 12.4925)], "Holds the panel from the belly's own frame: a rubber ring behind, a turn cup in front", "two screws into the floor hook", "lies on the hook", way=[(0, 0, .3)], mirror="x", mat="dark", apart=(.0, .1, .55), cut=[rod((.75, TY, 12.48), Z, .042, .0155), rod((.75, 1.20, 12.30), (0, 1, 0), .2, .0165)], hands=True)
bolt("H-12050@parm", (HM, 1.20, 12.510), (0, 0, -1), .050, .006, [uar, fh], "Holds a panel arm", ats=[(0, 0, 0), (0, .075, 0)]).apart = (0, .1, .75)
page("pull0", "First pull", "pull", "bench", "Pull the rails out once and push them home first.", "Clack, clack, and the bolts lock. Hold a tab: it all climbs back", waits=["parms"], kind="test", extra=45)
page("hang", "Hang the rails", "crane", "lift up", "Hang the belly rails on the floor's edge first.", "The hooks drop over the edge you walked on", waits=["pull0"], kind="carry", extra=60)
page("jaw", "Floor jaws", "bolt", "lift up", "Tighten both floor jaws first.", "Shake the rails: the whole chest shakes with them", waits=["hang"])
jaw = add("CH-974-B", "Floor jaw", [box(*HX, 1.168, 1.284, 12.150, 12.188), box(*HX, 1.168, 1.196, 12.188, 12.212)], "Grips the floor from below, with a toe behind its front arm", "a screw up into the hook", "hold it up until the screw bites", way=[off(up(-.09), (0, -.012, 0)), off(up(-.03), (0, -.009, 0))], mirror="x", mat="yellow", apart=(.2, -.95, -.35))
bolt("H-12080@jaw", (HM, 1.269, 12.150), Z, .080, .006, [jaw, fh], "Pulls the jaw up").apart = (.2, -.95, -.55)

# --- side covers --------------------------------------------------------------------------------------------------------------------------------------
CO = lambda z: K.along([(b, a) for a, b in K.COVER[:4]], z); cy0, cy1 = K.COVER_Y; RY = (.50, -.22)
yy = lambda a: (RY[0]-.015+a, RY[0]+.015+a)
page("chang", "Cover hangers", "quarter turn", "lift up", "Fit all four cover hangers under the ledges first.", "The T vanishes up the ledge's slot, turns and stays", waits=[])
add("CH-978-G", "T-bolt", [box(1.06, 1.24, RY[0]-.02, RY[0]+.02, 12.392, 12.416), rod((1.15, RY[0], 12.300), Z, .092, .008)], "Holds a hanger to the ledge without a new hole", "nut from below", "a quarter turn across the slot", way=[(0, 0, 0)], at=[(0, 0, 0), (0, RY[1]-RY[0], 0)], mirror="x", mat="steel", apart=(.05, 0, .28))
hg = add("CH-978-F", "Cover hanger", [box(1.10, 1.306, yy(0)[0]-.015, yy(0)[1]+.015, 12.352, 12.378), box(1.286, 1.306, yy(0)[0]-.015, yy(0)[1]+.015, 11.86, 12.352), box(1.286, 1.306, yy(0)[0]-.015, yy(0)[1]+.015, 12.378, 12.60)], "Hugs the ledge from outside: a window for the tongue, a rubber ring for the stud", "a T-bolt in the ledge's slot", "its slot slides over the T-bolt", way=[(.3, 0, 0)], at=[(0, 0, 0), (0, RY[1]-RY[0], 0)], mirror="x", carry="two-hand", mat="frame", apart=(.22, 0, -.1),
    cut=[box(1.28, 1.31, RY[0]-.0165, RY[0]+.0165, 12.5265, 12.5575), rod((1.28, RY[0], 11.90), X, .03, .0165), rod((1.15, RY[0], 12.34), Z, .05, .0085), box(1.09, 1.15, RY[0]-.0085, RY[0]+.0085, 12.34, 12.39)])
add("N-16", "", [rod((1.15, RY[0], 12.3388), Z, .013, .0135, .0083)], "Tightens a T-bolt", "thread", "spun on by hand", way=[(0, 0, -.06)], at=[(0, 0, 0), (0, RY[1]-RY[0], 0)], mirror="x", carry="pocket", tool=WR, mat="steel", apart=(.05, 0, -.30), label=False)
add("CH-977-F", "Rubber ring", [rod((1.2815, RY[0], 11.90), X, .029, .0163, .0085)], "A quiet socket for a stud", "pressed into its hole", "tight fit", way=[(.05, 0, 0)], at=[(0, 0, 0), (0, RY[1]-RY[0], 0)], mirror="x", carry="pocket", mat="rubber", made="rubber", apart=(.36, 0, -.1))
page("cribs", "Cover ribs", "screw in", "bench", "Screw the spring studs into the cover ribs first.", "Two bent ribs a side, joined by a strip at the bend", waits=[])
sst = add("CH-978-E", "Spring stud", [rod((1.3185, RY[0], 11.90), (-1, 0, 0), .040, .0083), rod((1.2835, RY[0], 11.90), (-1, 0, 0), .016, .0108, 0, .004), rod((1.3185, RY[0], 11.90), X, .012, .006)], "Its split nose squeezes through a rubber ring and opens behind: click", "thread in the rib", "thread, by hand", way=[(.35, 0, 0)], at=[(0, 0, 0), (0, RY[1]-RY[0], 0)], mirror="x", carry="pocket", tool=WR, mat="yellow", apart=(.48, 0, 0))
rb = lambda y: [solid(11.458, 12.30, lambda z: CO(z)-.04, lambda z: CO(z)-.0062, y-.015, y+.015), solid(12.30, 13.12, lambda z: CO(z)-.05, lambda z: CO(z)-.0074, y-.015, y+.015), box(1.96, 2.0125, y-.015, y+.015, 13.12, 13.20), box(1.20, 1.60, y-.015, y+.015, 12.528, 12.556)]
crib = add("CH-978-C", "Cover rib", rb(RY[0]), "Holds both sheets at their bend; its tongue carries the cover", "screws to both sheets", "lies in the bend", way=[(.35, 0, 0)], at=[(0, 0, 0), (0, RY[1]-RY[0], 0)], mirror="x", carry="two-hand", mat="frame", apart=(.62, 0, 0))
knee = add("CH-978-D", "Knee strip", [solid(12.262, 12.30, lambda z: CO(z)-.014, lambda z: CO(z)-.0062, RY[1]+.016, RY[0]-.016), solid(12.30, 12.338, lambda z: CO(z)-.0155, lambda z: CO(z)-.0074, RY[1]+.016, RY[0]-.016)], "Closes the seam between the sheets from behind", "four screws", "lies over the seam", way=[(.35, 0, 0)], mirror="x", mat="steel", apart=(.78, 0, 0))
crib.cut += [rod((1.30, RY[0], 11.90), X, .032, .0062), rod((1.28, RY[0], 11.90), X, .0390, .0088)]      # a flat seat for the stud in the leaning face
page("cover", "Cover sheets", "screw", "bench", "Screw both sheets onto the cover ribs first.", "Two bent sheets become one dark shell; no screw shows outside", waits=["cribs"])
clow = add("CH-978-A", "Lower cover skin", [solid(11.45, 12.30, lambda z: CO(z)-.006, CO, cy0, cy1), solid(11.45, 11.456, lambda z: CO(z)-.04, lambda z: CO(z)-.003, cy0, cy1)], "The lower dark sheet, bent in along its foot", "screws from inside, through ribs and knee strip", "lies on the bench", way=[(.3, 0, 0)], mirror="x", carry="two-hand", mat="dark", made="6 mm aluminium", apart=(.95, 0, -.35))
cup = add("CH-978-B", "Upper cover skin", [solid(12.30, 13.12, lambda z: CO(z)-.0072, CO, cy0, cy1), box(2.013, 2.02, cy0, cy1, 13.12, 13.22), solid(13.22, 13.25, lambda z: 1.98-(z-13.22)*9.3, lambda z: 2.02-(z-13.22)*10.667, cy0, cy1)], "The upper dark sheet, rolled in along its top", "screws from inside", "lies on the bench", way=[(.3, 0, 0)], mirror="x", carry="two-hand", mat="dark", made="6 mm aluminium", apart=(1.05, 0, .25))
for tag, z, y, q, ats, th in (("rl", 11.62, RY[0], (crib, clow), [(0, 0, 0), (0, RY[1]-RY[0], 0)], .04), ("ru", 12.95, RY[0], (crib, cup), [(0, 0, 0), (0, RY[1]-RY[0], 0)], .05), ("kl", 12.281, .30, (knee, clow), [(0, 0, 0), (0, -.32, 0)], .014), ("ku", 12.319, .30, (knee, cup), [(0, 0, 0), (0, -.32, 0)], .0155)):
    m = .306 if z < 12.30 else .6585; d = kit._unit((1, 0, -m)); L = {.04: .035, .05: .040, .014: .010, .0155: .010}[th]
    b = bolt(f"H-06{L*1000:03.0f}@{tag}", (CO(z)-th, y, z), d, L, .003, [], "Holds a sheet", ats=ats); b.apart = (.45 if tag[0] == "r" else .68, 0, 0)
    for p in q: p.cut += [rod(off((CO(z)-th, y, z), a, [-v*.002 for v in d]), d, L+.003, .0035) for a in (ats if p is not crib else ats[:1])]
page("covers", "Side covers on", "push", "lift up", "Fit both side covers first.", "Tongues find their windows, then two clicks. The legs are gone", waits=["cover", "chang"], kind="carry", extra=40)

# --- under-chest panel --------------------------------------------------------------------------------------------------------------------------------
page("panel", "Panel on", "quarter turn", "lift up", "Fit the under-chest panel first.", "Pegs go in, quarter turn, quarter turn; the chest front has a chin", waits=["jaw", "pan", "covers"], kind="carry", extra=25)
for n, w in (("bottom", "panel"), ("middle", "hbottom"), ("top", "hmiddle")):
    page("h"+n, f"Hang the {n} plate", {"bottom": "hang", "middle": "push", "top": "hang"}[n], "lift up", f"Fit the {n} belly plate first.", "On, down, click. All three feet are level" if n == "top" else "On, down, click", waits=[w, "p"+n]+(["bar", "covers"] if n == "bottom" else []), kind="carry", extra=20)
page("down", "Pull the belly down", "pull", "at the waist", "Pull the belly plates down first.", "Clack: the catch lets go. Clack: the middle plate comes along. Clack: home and locked", waits=["htop"], kind="move", extra=10)

FIT = [("CH-979-A", "CH-966", "the hump gives"), ("CH-977-F", "CH-978-E", "split nose squeezed by rubber"), ("CH-978-E", "CH-978-F", "split nose"), ("CH-970-C", "CH-970-B", "wound on the drum"), ("CH-977-F@hook", "CH-977-E", "rubber"), ("CH-977-F@hook", "CH-977-D", "pressed in"), ("CH-977-D", "CH-977-E", "bench only: the peg passes through a clear hole, checked when the panel goes on")]+[("CH-979-A", "CH-966@2", "the hump gives")]
NUM = (951, 979); ROOM = (-2.03, 2.03, -.81, 2.01, 11.44, 13.26)
kit.ways(P, {**{'CH-954@'+n: 'from the front, while its plate still lies alone on the bench' for n in ('middle', 'bottom')}, 'L-06012@s2': 'from the front, while the plates still lie on their own part of the bench', 'L-06012@s1': 'from the front, while the plates still lie on their own part of the bench', 'H-12050@hook': [(0, 0.094, -0.035)]})
def after(a, b):                                               # G holds the pages in order: put page a after page b
    p = next(g for g in G if g.id == a); G.remove(p); G.insert(next(i for i, g in enumerate(G) if g.id == b)+1, p)
for g in G:
    if g.id == "hook": g.waits = ["ties"]
    if g.id == "parms": g.waits = ["hook", "cpins"]
after("hook", "lift")
FIT = [*FIT, ("CH-977-C", "CH-977-B", "tongues pressed into tight notches")]
SUB = Sub("belly", "Belly, under-chest panel and side covers", NUM, ROOM, G, P, fits=FIT, view=(35, 16))

# --- the hanging, the pull and the neighbours -----------------------------------------------------------------------------------------------------------
Q = [(p, q) for p in P for q in p.placed]; short = lambda p: p.pn
IN2 = {"CH-963", "CH-964", "CH-965", "CH-966", "CH-968-A", "L-06012@s2", "CH-969", "CH-970-E"}
barset = {"CH-955", "CH-956", "H-06035@ear", "CH-957", "CH-958"}
def group(p, q):
    """Which of the moving lots a piece belongs to: 2 goes 0.8 m, 1 goes 0.4 m, 0 stays."""
    if p.was.endswith("@bottom") or p.was == "CH-951-A" or p.was in barset: return 2
    if p.was.endswith("@middle") or p.was == "CH-951-B" or p.was in ("CH-960", "CH-968-B", "L-06012@s1", "CH-969@1"): return 1
    if p.was in ("CH-961", "CH-962", "L-06016@stop", "D-08045", "CH-964@2", "CH-965@2", "CH-966@2"): return 1
    if p.was in IN2: return 2
    return 0
def fitset(): return {frozenset(f[:2]) for f in FIT if not f[2].startswith("bench only")}
def near(names):
    out = [(n, q) for n in names if os.path.exists(os.path.join(kit.HERE, n+".py")) for p in importlib.import_module(n).SUB.pieces for q in p.placed]
    return [(n, q) for n, q in out if q.hi[1] > -.9 and q.hi[2] > 10.8 and q.lo[2] < 13.4]
def run(title, lots, still, steps, skip=()):
    """lots: (pieces, function step -> offset) moved together against `still` and each other."""
    bad = {}; F = fitset()
    for i in range(steps+1):
        m = [(q, f(i/steps)) for qs, f in lots for q in qs]
        for j, (q, o) in enumerate(m):
            for b, ob in [(b, (0, 0, 0)) for b in still]+(m[j+1:] if len(lots) > 1 else []):
                if ob == o or frozenset((q.key, b.key)) in F or frozenset((q.key, b.key)) in {frozenset(s) for s in skip} or (q.key, b.key) in bad: continue
                r = tuple(u-v for u, v in zip(o, ob))
                if any(q.lo[a]+o[a] >= b.hi[a]+ob[a]-kit.TOL or q.hi[a]+o[a] <= b.lo[a]+ob[a]+kit.TOL for a in range(3)): continue
                class W: pass
                w = W(); w.lo = [v+u for v, u in zip(b.lo, ob)]; w.hi = [v+u for v, u in zip(b.hi, ob)]; w.depth = lambda p, _=None, b=b, ob=ob: b.depth(p, ob)
                v = kit.meet(q, w, o, 250)
                if v: bad[q.key, b.key] = f"{q.key} {q.piece.name} cuts {v*1000:.0f} mm into {b.key} {b.piece.name if hasattr(b, 'piece') else ''} at {i/steps:.2f}"
    print(f"{title}:", "clear" if not bad else ""); [print("  FAIL", b) for b in bad.values()]; return bad
def path(*w):
    w = [*w, (0, 0, 0)]; n = [math.dist(a, b) for a, b in zip(w, w[1:])]; T = sum(n)
    def f(t):
        s = t*T
        for a, b, m in zip(w, w[1:], n):
            if s <= m+1e-9: return tuple(p+(q-p)*s/m for p, q in zip(a, b))
            s -= m
        return (0, 0, 0)
    return f
def tests():
    bad = {}; others = near(("base", "skeleton", "dock", "mounts", "sockets", "front", "backs", "cage")); nb = [q for _, q in others]
    waist = [kit._Wall(box(-x1, x1, y0, y1, z0, z1), "waist band") for _, x1, y0, y1, z0, z1 in K.WAIST[:1]]
    panel = [q for p, q in Q if p.page == "pan"]; cover = [q for p, q in Q if p.page in ("cribs", "cover")]
    plates = {n: [q for p, q in Q if p.page == "p"+n or (n == "bottom" and p.page == "bar")] for n in ("top", "middle", "bottom")}; off_ = {id(q) for l in (panel, cover, *plates.values()) for q in l}
    works = [q for p, q in Q if id(q) not in off_ and p.pn not in ("CH-974-B", "H-12080@jaw") and p.page != "chang"]; rest = [q for p, q in Q if id(q) not in off_]
    jawset = [q for p, q in Q if p.pn in ("CH-974-B", "H-12080@jaw") or p.page == "chang"]
    bad |= run("In place, against the neighbours", [([q for _, q in Q], lambda t: (0, 0, 0.0000001))], nb+waist, 1)
    bad |= run("Rails hung on the floor's edge, 0.40 m back, then 0.03 m down the slope", [(works, path(off((0, .4, 0), up(.03)), up(.03)))], nb, 30)
    bad |= run("Cover hangers, in from the side over their T-bolts", [([q for p, q in Q if p.pn == "CH-978-F" and q.lo[0] > 0], path((.3, 0, 0)))], nb+[q for p, q in Q if p.pn == "CH-978-G"], 30)
    bad |= run("Floor jaws, in from the front between strap and top arm, then up", [([q for p, q in Q if p.pn == "CH-974-B"], path((0, .4, -.05), off(up(-.09), (0, -.012, 0)), off(up(-.03), (0, -.009, 0))))], nb+works, 50)
    bad |= run("Side covers straight in 0.60 m", [([q for q in cover if q.lo[0] > 0], path((.6, 0, 0)))], nb+rest, 50)
    bad |= run("Panel straight back 0.50 m", [(panel, path((0, .5, 0)))], nb+rest+cover, 50, skip=[("CH-977-H", "CH-977-G"), ("CH-977-D", "CH-977-G"), ("CH-977-E", "CH-977-F@hook")])
    on = nb+rest+cover+panel; L = up(DROP)
    for n in ("bottom", "middle", "top"):
        near_ = off(L, tuple(a*.05 for a in N)); bad |= run(f"{n.capitalize()} plate hung: back 0.50 m, onto the studs, down 15 mm", [(plates[n], path(off(near_, (0, .45, 0)), near_, L))], on, 60, skip=[(a, b) for a in ("CH-979-B@"+n, "CH-979-B") for b in ("CH-969", "CH-969@0", "CH-969@1")]); on = on+plates[n]
    lots = {k: [q for p, q in Q if group(p, q) == k and p.pn != "CH-970-C"] for k in (0, 1, 2)}
    f2 = lambda t: up(-.8*t); f1 = lambda t: up(-.8*max(0, t-.5)); cat = {"CH-972", "CH-973-D"}
    st = [q for q in lots[0] if q.key not in cat]; bad |= run("The pull, 0.80 m, bottom plate then both", [(lots[2], f2), (lots[1], f1)], st+nb+waist, 40, skip=[("CH-979-A", "CH-965@2")])
    rel = [min(q.lo[2] for q in lots[2] if q.key == "CH-964")-.4-max(q.hi[2] for q in lots[1] if q.key == "CH-962")]; print(f"  pick-up hook over its rubber after 0.40 m: {rel[0]*1000:.1f} mm; the same between middle slide and fixed channel")
    # the catch: bar, lever, bolt
    r = math.hypot(SH[1]-.0925, SH[0]-11.9095); worst = 9; a0 = math.atan2(SH[0]-11.9095, SH[1]-.0925)
    for mm in range(0, 60):
        b_low = BZ-.008-mm/1000                                     # the bar's lower edge
        a = max(a0, math.asin(min(1, max(-1, (SH[0]-b_low+.004)/r)))); tip = SH[1]-r*math.cos(a); draw_ = (SH[0]-CZ)*math.sin(a-a0)
        if mm == 10: print(f"  bar down 10 mm: catch bolt drawn {draw_*1000:.0f} mm (its notch is 10 deep)"); free = draw_ > .0085
        if tip-.004 > BAR+.0: print(f"  lever slips off the bar after {mm} mm, when the plate has moved {mm-10} mm (notch 14 high); bolt drawn {draw_*1000:.0f} mm"); break
    if not free or mm < 17: bad["catch"] = 1; print("  FAIL catch opens too late or shuts too early")
    e, t = (1.10-.5*.8, K.LINE_Y-.5, 11.90), (.84, .58, 11.46); d = math.dist(e, t); u = kit._unit([b-a for a, b in zip(e, t)]); hide = [q.key for _, q in Q for i in range(3, int(d*200)-4) for s in (1, -1) if q.depth((s*(e[0]+u[0]*i/200), e[1]+u[1]*i/200, e[2]+u[2]*i/200)) > -.02]
    print("Sight line to the front waist bolts, 20 mm clear all round:", "clear" if not hide else f"  FAIL {sorted(set(hide))}"); return bad or hide
def pictures():
    from PIL import Image
    pn = lambda f: [p.pn for p in P if f(p)]; tmp = os.environ.get("TMPDIR", "/tmp"); f = lambda n: os.path.join(tmp, "belly-"+n+".jpg")
    pl = {"ptop", "pmiddle", "pbottom", "bar"}; cv = {"cribs", "chang", "cover"}; pa = {"pan", "parms", "hook", "jaw"}
    one = lambda p: p.pn in ("CH-951-A", "CH-951-B", "CH-951-C") or p.page in ("pbottom", "bar")
    A = [("a", "Belly plates, from behind", one, (148, 14)), ("b", "Rails, springs and catch, from behind", lambda p: p.page not in pl | cv | {"pan", "parms", "jaw"}, (150, 16)), ("c", "Under-chest panel, floor hooks and jaws", lambda p: p.page in pa, (150, 24)), ("d", "Side covers, from behind", lambda p: p.page in cv, (150, 14))]
    size = {"a": (1300, 850), "b": (2600, 1500), "c": (1300, 850), "d": (2600, 850)}; spot = {"a": (0, 0), "c": (1300, 0), "b": (0, 850), "d": (0, 2350)}
    for p in P: p.label = True
    for n, t, s, v in A: kit.draw(SUB, f(n), 1, only=pn(s), view=v, title=t, size=size[n], fit=.74 if n == "b" else .60)
    im = Image.new("RGB", (2600, 3200), "white"); [im.paste(Image.open(f(n)), spot[n]) for n, *_ in A]; im.save(os.path.join(kit.HERE, "belly-apart.jpg"), quality=84)
    kit.draw(SUB, f("u"), 0, names=False, view=(35, 8), title="Tucked up, as it flies", size=(1100, 900))
    Q2 = [(p, q) for p in SUB.pieces for q in p.placed]
    for p, q in Q2: q.off = off(q.off, up({0: 0, 1: -.4, 2: -.8}[group(p, q)])); q.lo = off(q.lo, up({0: 0, 1: -.4, 2: -.8}[group(p, q)])); q.hi = off(q.hi, up({0: 0, 1: -.4, 2: -.8}[group(p, q)]))
    kit.draw(SUB, f("v"), 0, names=False, view=(35, 8), title="Pulled down", size=(1100, 900)); kit.draw(SUB, f("w"), 0, names=False, view=(150, 12), title="Pulled down, from behind", size=(1100, 900), only=pn(lambda p: p.page not in cv))
    im = Image.new("RGB", (2200, 1800), "white"); [im.paste(Image.open(f(n)), xy) for n, xy in (("u", (0, 0)), ("v", (1100, 0)), ("w", (0, 900)))]
    for p, q in Q2: g = {0: 0, 1: .4, 2: .8}[group(p, q)]; q.off = off(q.off, up(g)); q.lo = off(q.lo, up(g)); q.hi = off(q.hi, up(g))
    kit.draw(SUB, f("x"), 0, names=False, view=(150, 12), title="Tucked up, from behind", size=(1100, 900), only=pn(lambda p: p.page not in cv)); im.paste(Image.open(f("x")), (1100, 900)); im.save(os.path.join(kit.HERE, "belly-together.jpg"), quality=86)
if __name__ == "__main__":
    if "pick" in sys.argv: kit.main(SUB)
    bad = kit.check(SUB); kit.table(SUB); more = tests() if "quick" not in sys.argv else {}
    if "draw" in sys.argv: pictures()
    sys.exit(bool(bad or more))
