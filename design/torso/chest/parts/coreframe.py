"""The core frame: gunmetal frame, ivory side plates and sill round the core's door, clamped to the spine legs. See coreframe.md. Run: see kit.py; `tests` also runs only the checks against the neighbours and the core, `quick` only the kit's own, `pictures` only redraws."""
import math, os, sys
import kit
from kit import Page, Piece, Placed, Sub, bar, box, prism, rod
from front import cell, plane, deep, thin, X, Y, Z, neg

P = []
def add(pn, name, page, solids, job, joint, holds, way, cut=(), at=((0, 0, 0),), mirror="x", **k): P.append(Piece(pn, name, page, solids, job, joint, holds, way, cut, at, mirror, **{"mat": "frame", **k})); return P[-1]
def low(p, d, n, m): return [rod(p, d, n, m/2000), rod([a-.0007*m*b for a, b in zip(p, d)], d, .0007*m, .0008*m)]      # low screw: head on p, shank n long along d
def lhole(p, d, n, m, back=.012): return [rod(p, d, n+.001, m/2000+.0003), rod([a-back*b for a, b in zip(p, d)], d, back, .0008*m+.0006)]
def xz(y0, y1, *polys):
    for q in polys: t = [(b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0]) for a, b, c in zip(q, q[1:]+q[:1], q[2:]+q[:2])]; assert min(t) > -1e-9 or max(t) < 1e-9, f"not convex: {q}"
    return [prism(list(q), "y", y0, y1) for q in polys]
def sq(x0, x1, z0, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
off = lambda p, d, t: tuple(a+t*b for a, b in zip(p, d))
S_, B_, W, L_ = "stand", "bench", "torque wrench", "lift up"
BK, FR = -1.110, -1.100                                       # rear and front of the frame's plate, 10 mm
# Forged, not sheet (build-detail.md): what stands proud of a plate's rear face. The core slides in past it, so nothing here goes behind Y-1.147.
EDGE_H, RIB_H, GUS_H, FOOT = .032, .028, .016, .006
def boss(poly, h, y=BK, hard=(), draft=.004, foot=FOOT, sink=.003):
    """A forged body on the rear face y over a convex outline (x, z), h proud: drafted sides, a foot that swells into the plate. hard: the outline's sides, by number, that stay square: an edge of the plate, or where it runs into the next body. It is one with its plate, sunk 3 mm into it; sink 0 for a piece of its own."""
    c = [sum(q[i] for q in poly)/len(poly) for i in (0, 1)]; up, low_ = [], []
    for i, (a, b) in enumerate(zip(poly, poly[1:]+poly[:1])):
        m = math.dist(a, b); n = ((b[1]-a[1])/m, (a[0]-b[0])/m); n = n if n[0]*(c[0]-a[0])+n[1]*(c[1]-a[1]) > 0 else (-n[0], -n[1]); d = -(n[0]*a[0]+n[1]*a[1]); k = 0 if i in hard else draft/h; m = math.hypot(1, k)
        up.append(((n[0]/m, k/m, n[1]/m), (d-k*y)/m)); m = 1 if i in hard else math.sqrt(2); low_.append(((n[0]/m, 0 if i in hard else 1/m, n[1]/m), (d+(0 if i in hard else foot-y))/m if i not in hard else d))
    x0, x1, z0, z1 = min(q[0] for q in poly)-.01, max(q[0] for q in poly)+.01, min(q[1] for q in poly)-.01, max(q[1] for q in poly)+.01
    out = [cell((x0, x1, y-h, y+sink, z0, z1), *up)]; return out+[cell((x0, x1, y-foot, y, z0, z1), *low_)] if foot and len(hard) < len(poly) else out
def rib(a, b, w, h, y=BK, **k):                                # along a line from a to b, both ends running into something
    m = math.dist(a, b); n = (-(b[1]-a[1])/m*w/2, (b[0]-a[0])/m*w/2); return boss([(a[0]+n[0], a[1]+n[1]), (b[0]+n[0], b[1]+n[1]), (b[0]-n[0], b[1]-n[1]), (a[0]-n[0], a[1]-n[1])], h, y, hard=(1, 3), **k)
def ring(x, z, r0, r, h, y=BK): return [rod((x, y-h, z), Y, h+.003, r-.004, r0, r, m=32), rod((x, y-FOOT, z), Y, FOOT, r, r0, r+FOOT, m=32)]
def post(x, z, r, h, y=BK, sink=.003): return [rod((x, y-h, z), Y, h+sink, r-.003, r2=r, m=24)]
behind = lambda x, z, r, y=BK: rod((x, y-.1, z), Y, .1, r)     # a round pocket in the ribs, down to the plate: room for a screw's head and its key

# --- clamps: a bar behind the spine leg, two hook rods round it. The leg is |X| 1.08..1.32, Y-1.10..-0.82; the lower leg stands in front of it at |X| 1.02..1.18, to Y-0.60 ---
ZL, ZU = 11.55, 12.24; TWO = ((0, 0, 0), (0, 0, ZU-ZL)); HX, OX, BX = 1.000, 1.334, (1.11, 1.27)
add("CH-321", "Clamp bar", "c1", [box(1.04, 1.36, -1.130, -1.100, ZL-.06, ZL+.06), box(.965, 1.078, -1.100, -1.078, ZL-.06, ZL+.06)], "Lies across the back of the spine leg and carries frame and side plate; its step sits against the leg's inner side", "Two hook rods round the leg", "Lies on the bench", [(0, -.2, 0)],
    [rod((HX, -1.2, ZL), Y, .2, .0083), rod((OX, -1.2, ZL), Y, .2, .0083)]+[rod((x, -1.2, ZL), Y, .2, .0083) for x in BX]+[rod((HX, -1.2, ZL+s*.040), Y, .2, .0053) for s in (1, -1)], TWO, carry="two-hand", made="steel, 30 mm", apart=(.25, -.15, 0))
def rods(x, y0, y1, tip, turn=0):                               # turn: degrees back from hooked on; 90 = the hook points up
    a = math.radians(turn); return [rod((x, y0, ZL), Y, y1-y0+.008, .008), rod((x, y1, ZL), (tip/abs(tip)*math.cos(a), 0, math.sin(a)), abs(tip), .008)]
LONG, SHORT = (HX, -1.119, -.592, .045), (OX, -1.147, -.812, -.050)
add("CH-322-A", "Long hook rod", "c1", rods(*LONG), "Reaches past the spine leg and hooks round the lower leg in front of it", "A quarter turn behind the leg, then its nut", "Hangs in the bar", [(0, .3, 0)], at=TWO, mat="steel", made="steel, Ø16, threaded", apart=(.25, .35, 0))
add("CH-322-B", "Short hook rod", "c1", rods(*SHORT), "Hooks round the spine leg's outer front edge", "A quarter turn behind the leg, then its nut", "Hangs in the bar", [(0, .3, 0)], at=TWO, mat="steel", made="steel, Ø16, threaded", apart=(.25, .20, 0))
for x, y, u in ((HX, FR, ""), (OX, -1.130, "@outer")):
    add("W-16"+u, "Washer", "c2", [rod((x, y-.003, ZL), Y, .003, .015, .0083)], "Spreads the nut's load", "Under the nut", "On the rod", [(0, -.05, 0)], at=TWO, carry="pocket", mat="steel", label=not u, apart=(.25, -.28, 0))
    add("N-16"+u, "Nut", "c2", [rod((x, y-.016, ZL), Y, .013, .0135, .0083, m=6)], "Pulls the hook against the leg", "Thread on the rod", "Thread", [(0, -.06, 0)], at=TWO, carry="pocket", tool=W, mat="yellow", label=not u, apart=(.25, -.36, 0))

# --- heart frame: one plate a side, turned over for the other ---
ZC, F, K = 11.95, .60, .60*math.tan(math.pi/8); lo8 = lambda x, t=0: x+ZC-F-K-t*math.sqrt(2)      # the opening's lower slope, t outside it
WIN, WX = [(.745, 12.28), (.745, 11.62)], .745; OPEN = [(.47, 11.30), (.47, lo8(.47, .055)), (.641, lo8(.641, .055)), (.641, 11.80), (.94, 11.80), (.94, 11.30)]
PLATE = [sq(0, K, 12.55, 12.60), [(K, 12.55), (F, ZC+K), (1.036, ZC+K), (1.036, 12.60), (K, 12.60)], sq(1.036, 1.20, ZU+.06, 12.60), sq(F, 1.036, 11.80, ZC+K), sq(1.036, 1.20, 11.80, ZU-.062),
         sq(0, K, 11.30, 11.35), [(K, 11.30), (.47, 11.30), (.47, lo8(.47)), (K, 11.35)], [(.47, lo8(.47, .055)), (.641, lo8(.641, .055)), (.641, ZC-K), (F, ZC-K), (.47, lo8(.47))], sq(F, .641, ZC-K, 11.80), sq(.94, 1.036, 11.39, 11.80), sq(1.036, 1.20, ZL+.063, 11.80)]
through = lambda x, z, r: rod((x, -1.2, z), Y, .2, r)
def side8(n, t, y, s=0):                                       # a point t outside the opening's side n (0 lower slope, 1 upright, 2 upper slope), s along it from its middle, upward
    a = math.radians((-45, 0, 45)[n]); N, T = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); return (N[0]*(F+t)+T[0]*s, y, ZC+N[1]*(F+t)+T[1]*s)
STRIP = {"A": [(0, -.232, .232), (1, -.232, .232)], "B": [(2, -.232, .048)]}
def strip(n, a, b): return [bar(side8(n, .0025, -1.05, a), side8(n, .0025, -1.05, b), .005, .100, Y), bar(side8(n, .0125, FR+.003, a), side8(n, .0125, FR+.003, b), .025, .006, Y)]
ES = {"A": (-.19, 0, .19), "B": (-.187, .003)}; SP = [side8(n, .015, FR+.006, s) for k, v in STRIP.items() for n, *_ in v for s in ES[k]]
PEG, TOPS = (.353, 12.47), (.06, 12.575); SPEG = (.42, 11.345); LOCK = (.435, 11.455); D45 = kit._unit((1, 0, 1)); HOOKS = [(.67, 11.815), (.78, 11.815), (.985, 11.425)]
RIBZ, RS = (ZC-.0225, ZC+.0225), (.68, .82); blind = lambda p: rod((p[0], FR-.009, p[2]), Y, .1, .0043)      # the edge screws end inside the plate, so no holes show in its ribs
T8 = math.tan(math.pi/8); WU, WL = WIN
FORGED = [*boss([(F, 11.896), (F, ZC+K), (F+.036, ZC+K+.036*T8), (F+.036, 11.896)], EDGE_H, hard=(0, 1, 3)), *boss([(F, ZC+K), (.3545, 12.444), (.4054, 12.444), (F+.036, ZC+K+.036*T8)], EDGE_H, hard=(0, 1, 3)), *boss([(.326, 12.562), (.288, 12.600), (1.07, 12.600), (1.07, 12.562)], EDGE_H, hard=(1,)),
          *post(F+.024, ZC+K+.010, .0235, .035), *ring(*WU, .109, .139, EDGE_H), *rib((.653, 12.372), (.459, 12.566), .023, RIB_H), *rib((.745, 12.41), (.745, 12.566), .023, RIB_H), *rib((.837, 12.372), (1.031, 12.566), .023, RIB_H), *rib((.745, 12.15), (.745, 11.980), .023, RIB_H),
          *[b for q in ([(.465, 12.570), (.565, 12.570), (.522, 12.510)], [(1.025, 12.570), (.925, 12.570), (.968, 12.510)], [(.752, 12.570), (.812, 12.570), (.752, 12.500)], [(.738, 12.570), (.678, 12.570), (.738, 12.500)]) for b in boss(q, GUS_H, foot=0)]]
TP = lambda s: (LOCK[0]+s*D45[0], -1.095, LOCK[1]+s*D45[2])
add("CH-323", "Frame plate", "h1", xz(BK, FR, *PLATE)+FORGED, "Closes the belly round the core's ring; its open lower corner lets the wrench through to the rear waist bolt", "Two screws into each clamp bar; tied to the other half by kerb strip and sill", "Lies on the stand", [(0, .2, 0)],
    [through(*WIN[0], .0955), through(HX, ZL, .0175), through(HX, ZU, .0175)]+[through(HX, z+s*.040, .0053) for z in (ZL, ZU) for s in (1, -1)]+[blind(p) for p in SP]+[through(x, ZC, .0043) for x in RS]
    +[through(*PEG, .0043), through(*TOPS, .0043), through(*SPEG, .0105), through(*LOCK, .0118)]+[through(TP(s)[0], TP(s)[2], .0033) for s in (.019, -.019)]+[box(x-.009, x+.009, -1.2, -1.0, z, z+.042) for x, z in HOOKS], hands=True, carry="two-hand", made="aluminium forging: 10 mm web, edge and window ring 32 proud, ribs 28, gussets 16; gunmetal paint", apart=(.10, 0, 0))
for k, v in STRIP.items():
    n, a, b = v[-1]; e = add(f"CH-324-{k}", ["Long edge strip", "Short edge strip"][k == "B"], "h1", strip(n, a, b), "The opening's edge, folded in toward the dock's ring"+("; short, it ends under the cockpit floor" if k == "B" else ""), f"{len(ES[k])} screws into the plate", "Lies on the plate", [(0, .15, 0)],
        [c for s in ES[k] for c in lhole(side8(n, .015, FR+.006, s), neg(Y), .012, 8)], made="aluminium angle, 5 mm, gunmetal paint", apart=(.10, .22, 0))
    if k == "A":                                               # the lower slope takes the very same strip, turned an eighth
        n, a, b = v[0]; q = Piece("CH-324-A@slope", e.name, "h1", strip(n, a, b), e.job, e.joint, e.holds, [(0, .15, 0)], [c for s in ES[k] for c in lhole(side8(n, .015, FR+.006, s), neg(Y), .012, 8)], mirror="x", mat="frame", made=e.made, apart=(.10, .22, 0), label=False); P.append(q)
add("L-08012", "Screw", "h2", low(SP[0], neg(Y), .012, 8), "Holds an edge strip", "Thread in the plate", "Thread", [(0, .05, 0)], at=[tuple(a-b for a, b in zip(p, SP[0])) for p in SP], carry="pocket", tool=W, mat="steel", apart=(.10, .36, 0))
def rim(x, z, y): return [rod((x, y-.012, z), Y, .012, .105, .090, m=32), rod((x, y, z), Y, .026, .095, .090, m=32)]
def nut(x, z, y): return [rod((x, y, z), Y, .008, .102, .0952, m=32)]
for u, (x, z), y, t, pg, ap in (("", WIN[0], BK, .010, "h3", (.10, 0, 0)), ("@cover", WIN[1], -1.118, .008, "k3", (.12, -.30, -.28))):
    add("CH-325"+u, "Window rim", pg, rim(x, z, y), "A turned edge round the window", "Its own fine thread, into the ring nut", "Stands in its hole", [(0, -.06, 0)], mat="frame", made="aluminium, turned, dark", label=not u, apart=off(ap, Y, -.14))
    add("CH-326"+u, "Ring nut", pg, nut(x, z, y+t), "Pulls the rim tight", "Fine thread", "Thread", [(0, .06, 0)], mat="steel", made="aluminium, turned", label=not u, apart=off(ap, Y, .14))
add("CH-327", "Rib", "h4", [box(.645, .87, -1.120, BK, *RIBZ), *boss([(.645, ZC-.011), (.645, ZC+.011), (.82, ZC+.011), (.82, ZC-.011)], .035, hard=(0, 2), draft=.003, foot=0, sink=0), *post(RS[0], ZC, .0225, .035, sink=0), box(.80, .87, -1.145, BK, *RIBZ)], "Stiffens the plate beside the door; the side plate's buffer leans on its outer end", "Two screws through the plate", "Rests on the plate", [(0, 0, -.05)], [c for x in RS for c in lhole((x, FR, ZC), neg(Y), .030, 8)], mat="frame", made="aluminium forging, 35 mm deep: foot 45 wide, web 22, a boss and a pad; gunmetal paint", apart=(.10, -.12, 0))
add("L-08030", "Screw", "h4", low((RS[0], FR, ZC), neg(Y), .030, 8), "Holds the rib", "Thread in the rib", "Thread", [(0, .05, 0)], at=[(x-RS[0], 0, 0) for x in RS], carry="pocket", tool=W, mat="steel", apart=(.10, .16, 0))
slot = lambda: [rod((LOCK[0], -1.2, LOCK[1]), Y, .2, .0066), bar((LOCK[0]-.0118*D45[0], -1.0975, LOCK[1]+.0118*D45[2]), (LOCK[0]+.0118*D45[0], -1.0975, LOCK[1]-.0118*D45[2]), .0072, .02, Y)]
add("CH-328", "Turn plate", "h4", [bar(off(TP(-.026), Y, -.0025), off(TP(.026), Y, -.0025), .026, .005, Y)], "Its slot lets the corner cover's key in; a quarter turn later the key is behind it", "Two screws into the plate", "Rests on the plate", [(0, .05, 0)], slot()+[c for s in (.019, -.019) for c in lhole(TP(s), neg(Y), .012, 6)], mat="steel", carry="pocket", made="steel, 5 mm", apart=(.10, .10, 0))
add("L-06012", "Screw", "h4", low(TP(.019), neg(Y), .012, 6), "Holds the turn plate", "Thread in the plate", "Thread", [(0, .04, 0)], at=[(0, 0, 0), tuple(-.038*v for v in D45)], carry="pocket", tool=W, mat="steel", apart=(.10, .20, 0))
add("CH-329", "Strip peg", "h4", [rod((PEG[0], -1.1165, PEG[1]), Y, .0155, .004), rod((PEG[0], -1.1215, PEG[1]), Y, .005, .008)], "The kerb strip slides down behind its head", "Its own thread, M8", "Thread", [(0, -.03, 0)], mat="steel", carry="pocket", made="steel, turned", apart=(.10, -.10, 0))
add("L-10025", "Screw", "l2", low((HX, BK, ZL-.040), Y, .025, 10), "Holds a frame half on a clamp bar", "Thread in the clamp bar", "Thread", [(0, -.06, 0)], at=[(0, 0, z) for z in (0, .080, ZU-ZL, ZU-ZL+.080)], carry="pocket", tool=W, mat="yellow", apart=(.10, -.20, 0))
# kerb strip: hides the yellow kerb where the opening leaves it bare, and ties the halves together at the top
KS = [(-.385, 12.448), (.385, 12.448), (.235, 12.598), (-.235, 12.598)]
SK = -1.116; HEADS = [box(*sorted((s*.342, s*.40)), SK-.1, SK, 12.43, 12.4815) for s in (1, -1)]+[behind(s*TOPS[0], TOPS[1], .011, SK) for s in (1, -1)]      # free behind the two pegs' heads and round the two screws
STRIPS = [*boss([(-.385, 12.448), (.385, 12.448), (.361, 12.472), (-.361, 12.472)], .025, SK, hard=(0, 1, 3)), *boss([(-.267, 12.566), (.267, 12.566), (.235, 12.598), (-.235, 12.598)], .025, SK, hard=(1, 2, 3)), *[b for s in (1, -1) for b in boss([(s*.385, 12.448), (s*.235, 12.598), (s*.198, 12.598), (s*.348, 12.448)], .025, SK, hard=(0, 1, 3))],
          *rib((0, 12.468), (0, 12.570), .024, .022, SK), *[b for s in (1, -1) for p, q in (((.022, 12.468), (.126, 12.570)), ((.228, 12.468), (.126, 12.570))) for b in rib((s*p[0], p[1]), (s*q[0], q[1]), .022, .022, SK)]]
add("CH-330", "Kerb strip", "l3", xz(SK, BK, KS)+STRIPS, "Ties the frame's halves together and hides the yellow kerb", "Two slots under the pegs' heads, two screws", "Hangs on the two pegs", [(0, 0, .04)], HEADS+[box(s*PEG[0]-.0043, s*PEG[0]+.0043, -1.2, -1.1, 12.44, PEG[1]) for s in (1, -1)]+[rod((s*PEG[0], -1.2, PEG[1]), Y, .1, .0043) for s in (1, -1)]+[through(s*TOPS[0], TOPS[1], .0043) for s in (1, -1)], mirror="", carry="hand", made="aluminium forging: 6 mm web, edge 25 proud, ribs 22; gunmetal paint", apart=(0, -.16, .12))
add("L-08012@strip", "Screw", "l3", low((TOPS[0], -1.116, TOPS[1]), Y, .012, 8), "Keeps the kerb strip down", "Thread in the plate", "Thread", [(0, -.05, 0)], carry="pocket", tool=W, mat="steel", label=False, apart=(0, -.28, .12))

# --- sill: Y-1.140..-1.110, 7 mm more room for the core than the look asked ---
def bevel(a, b, t): n = [p+q for p, q in zip(a[0], b[0])]; m = math.hypot(*n); return tuple(v/m for v in n), (a[1]+b[1]-t)/m
def pl2(a, b, inside): return plane((a[0], 0, a[1]), (b[0], 0, b[1]), (a[0], 1, a[1]), (inside[0], .5, inside[1]))
BACK = ((0, 1, 0), 1.140); SE = [pl2((.665, 11.40), (.70, 11.27), (0, 11.3)), pl2((-.665, 11.40), (-.70, 11.27), (0, 11.3)), ((0, 0, 1), -11.27), ((0, 0, -1), 11.40)]; SX = (.10, .33, .58)
add("CH-331", "Sill bar", "s1", [box(-.66, .66, -1.118, BK, 11.285, 11.385)], "Carries the sill and ties the frame's halves together at the bottom", "Two pegs through the frame, each with a wedge", "Lies on the stand", [(0, .2, 0)], [c for s in (1, -1) for x in SX for c in lhole((s*x, -1.1142, 11.335), neg(Y), .016, 6)]+[through(s*SPEG[0], SPEG[1], .0102) for s in (1, -1)], mirror="", carry="two-hand", made="steel flat, 8 mm", apart=(0, -.18, -.12))
sp = lambda y0, y1, h: box(SPEG[0]-h, SPEG[0]+h, y0, y1, SPEG[1]-h, SPEG[1]+h)
add("CH-332", "Sill peg", "s1", [sp(-1.124, -1.118, .014), rod((SPEG[0], -1.118, SPEG[1]), Y, .050, .010)], "Goes through the frame; the wedge in its slot pulls the sill tight", "Square head caught behind the bar", "Stands in its hole", [(0, -.08, 0)], [box(SPEG[0]-.02, SPEG[0]+.02, -1.1005, -1.0868, SPEG[1]-.0043, SPEG[1]+.0043)], mat="steel", carry="pocket", made="steel, turned", apart=(0, -.30, -.12))
RUBS = [through(s*x, 11.335, .0036) for s in (1, -1) for x in SX]
add("CH-349-E", "Sill rubber", "s1", [box(-.65, .65, -1.120, -1.118, 11.290, 11.380)], "Between bar and skin, against rattle", "Squeezed by the skin", "Tacky at once", [(0, -.1, 0)], [k for s in (1, -1) for k in [box(s*SPEG[0]-.0145, s*SPEG[0]+.0145, -1.2, -1, SPEG[1]-.0145, SPEG[1]+.0145)]]+RUBS, mirror="", mat="rubber", made="rubber, 2 mm", apart=(0, -.38, -.12))
add("CH-333", "Sill skin", "s1", [cell((-.8, .8, -1.140, -1.120, 11.2, 11.5), *SE, *[bevel(e, BACK, .010) for e in SE])], "The ivory edge under the core's door", "Six screws from inside", "Lies on the bar", [(0, -.15, 0)], [box(s*SPEG[0]-.0145, s*SPEG[0]+.0145, -1.1246, -1.1, SPEG[1]-.0145, SPEG[1]+.0145) for s in (1, -1)]+[rod((s*x, -1.1315, 11.335), Y, .02, .0033) for s in (1, -1) for x in SX], mirror="", carry="two-hand", mat="ivory", made="aluminium armour, 20 mm", apart=(0, -.50, -.12))
add("L-06016", "Screw", "s1", low((SX[0], -1.1142, 11.335), neg(Y), .016, 6), "Pulls the sill's skin on", "Thread in the skin", "Thread", [(0, .04, 0)], at=[(x-SX[0], 0, 0) for x in SX], carry="pocket", tool=W, mat="steel", apart=(0, -.08, -.12))
add("CH-334", "Sill wedge", "l4", [cell((.385, .500, -1.100, -1.08, SPEG[1]-.004, SPEG[1]+.004), plane((.385, -1.0895, 11), (.500, -1.0845, 11), (.385, -1.0895, 12), (.44, -1.10, 11.3)))], "Pulls the sill against the frame; reached through the open corner", "Its own slow taper", "Its taper", [(.15, 0, 0)], mat="yellow", carry="pocket", tool="mallet", made="steel", apart=(.28, .10, -.05))

# --- side plates: rear face leans from Y-1.19 at Z11.44 to Y-1.39 at Z12.65; skin 20, rubber 3, ribs 25, posts 10 ---
SL = .2/1.21; C = 1/math.hypot(1, SL); N = (0, C, C*SL); yr = lambda z: -1.19-SL*(z-11.44); RP = (N, -(C*yr(11.44)+C*SL*11.44)); PT = lambda x, z, t: (x, yr(z)+t/C, z)
Q = lambda x, z, t: off(PT(x, z, .0355), N, t-.0355)          # on the line square to the plate through a rib's middle at height z, t from the rear face
IN2 = (1.2, 12.0); EDGE = [pl2((1.03, 12.65), (.76, 12.06), IN2), ((1, 0, 0), -.76), pl2((.76, 11.86), (1.02, 11.44), IN2), pl2((1.32, 11.44), (1.60, 12.65), IN2), ((0, 0, 1), -11.44)]
ZR = {"A": 12.55, "B": 12.30, "C": 11.95, "D": 11.55}; RX = {"A": (1.01, 1.535), "B": (.90, 1.485), "C": (.79, 1.415), "D": (1.036, 1.328)}; px = lambda side, z: 1.056 if side == "A" else 1.31+.20*(z-11.55)
CROSS = [(px(s, ZR[k]), ZR[k]) for k in "BCD" for s in "AB"]; PLAIN = [(.95, ZR["B"]), (1.38, ZR["B"]), (.95, ZR["C"]), (1.22, ZR["C"]), (1.30, ZR["A"])]; TOP = [(px(s, ZR["A"]), ZR["A"]) for s in "AB"]; NOSE = .845; HS, FS = (1.15, 1.23), (1.16, 1.22)
nh = lambda x, z, r: rod(Q(x, z, -.02), N, .2, r)
skincut = [nh(x, z, .0043) for x, z in []]+[rod(Q(x, z, .007), N, .05, .0043) for x, z in CROSS+PLAIN]+[c for x, z in TOP for c in lhole(Q(x, z, .009), N, .045, 10)]+lhole((NOSE, yr(ZC)+.010, ZC), Y, .060, 10, .03)+[c for x in BX for c in lhole((x, yr(ZL)+.0125, ZL), Y, .09, 16, .03)]+[box(1.172, 1.228, -1.6, -1.1, 12.605, 12.7)]
add("CH-335", "Side skin", "p1", [cell((.7, 1.7, -1.45, -1.1, 11.44, 12.65), *EDGE, RP, thin(RP, .020), *[bevel(e, RP, .015) for e in EDGE])], "Carries the back plate's outline down to the waist and hides the spine leg", "Screws into ribs and posts, from inside, two from outside", "Lies face down on the stand", [(0, -.2, 0)], skincut, hands=True, carry="two-hand", mat="ivory", made="aluminium armour, 20 mm", apart=(.55, -.45, 0))
RH = {k: [nh(x, z, .0043) for x, z in CROSS+PLAIN if z == ZR[k]] for k in ZR}; RH["A"] += [nh(x, z, .0053) for x, z in TOP]; RH["B"] += [nh(x, ZR["B"], .0053) for x in HS]; RH["C"] += [nh(NOSE, ZC, .0078)]; RH["D"] += [nh(x, ZL, .0110) for x in BX]+[nh(x, ZL, .0043) for x in FS]
for k, nm in {"A": "Top rib", "B": "Hanger rib", "C": "Nose rib", "D": "Foot rib"}.items():
    a, b = RX[k]; z = ZR[k]
    add(f"CH-349-{k}", "Rubber strip", "p1", [bar(Q(a, z, .0215), Q(b, z, .0215), .038, .003, N)], "Between skin and rib, against rattle", "Squeezed by the rib", "Tacky at once", [(0, .04, 0)], [nh(x, z, .012 if k == "D" else .0055 if k != "C" else .0085) for x in sorted({x for x, y in CROSS+PLAIN+TOP if y == z}|({NOSE} if k == "C" else set())|(set(BX) if k == "D" else set()))], mat="rubber", carry="pocket", made="rubber, 3 mm", label=k == "B", apart=(.55, -.30, 0))
    add(f"CH-336-{k}", nm, "p2", [bar(Q(a, z, .0355), Q(b, z, .0355), .040, .025, N)], {"A": "Holds the plate's top edge", "B": "Carries the hanger", "C": "Carries the buffer in the plate's inner corner", "D": "Carries the foot block"}[k], "Screws through it into the skin", "Lies on its rubber", [(0, .04, 0)], RH[k], made="aluminium flat, 40 × 25", apart=(.55, -.17, 0))
for k, nm in {"A": "Inner post", "B": "Outer post"}.items():
    a, b = Q(px(k, ZR["D"]), ZR["D"], .053), Q(px(k, ZR["A"]), ZR["A"], .053); d = kit._unit([q-p for p, q in zip(a, b)])
    add(f"CH-337-{k}", nm, "p2", [bar(off(a, d, -.018), off(b, d, .018), .036, .010, N)], "Ties the ribs together"+(", across the plate's slanted side" if k == "B" else ""), "A screw at each rib", "Lies on the ribs", [(0, .03, 0)], [nh(px(k, z), z, .0043 if r != "A" else .0053) for r, z in ZR.items()], made="aluminium flat, 36 × 10", apart=(.55, .02, 0))
add("L-08050", "Screw", "p3", low(Q(*CROSS[0], .058), neg(N), .050, 8), "Pulls post, rib and skin together", "Thread in the skin", "Thread", [tuple(.055*v for v in N)], at=[tuple(q-p for p, q in zip(Q(*CROSS[0], .058), Q(x, z, .058))) for x, z in CROSS], carry="pocket", tool=W, mat="steel", apart=(.55, .16, 0))
add("L-08040", "Screw", "p3", low(Q(*PLAIN[0], .048), neg(N), .040, 8), "Pulls a rib and the skin together", "Thread in the skin", "Thread", [tuple(.045*v for v in N)], at=[tuple(q-p for p, q in zip(Q(*PLAIN[0], .048), Q(x, z, .048))) for x, z in PLAIN], carry="pocket", tool=W, mat="steel", apart=(.55, .16, 0))
RF = thin(RP, 0); front = deep(RP, .048); HM = (1.080, 1.300)
add("CH-338", "Hanger", "p4", [box(*HM, -1.222, -1.210, 12.215, 12.338), cell((*HM, -1.32, -1.222, 12.283, 12.338), front)], "Two slots, open downward, drop over the hanger posts and carry the side plate", "Two screws into the hanger rib", "Stands on the rib", [(0, .04, 0)], [c for x in HS for c in lhole(Q(x, ZR["B"], .110), neg(N), .085, 10, .03)]+[c for x in BX for c in (rod((x, -1.3, ZU), Y, .2, .0121), box(x-.0121, x+.0121, -1.3, -1.1, 12.2, ZU))], mat="steel", carry="two-hand", made="steel", apart=(.55, .08, 0))
add("L-10085", "Screw", "p4", low(Q(HS[0], ZR["B"], .110), neg(N), .085, 10), "Holds the hanger", "Thread in the rib", "Thread", [tuple(.09*v for v in N)], at=[(x-HS[0], 0, 0) for x in HS], carry="pocket", tool=W, mat="steel", apart=(.55, .26, 0))
FX = (1.0945, 1.2855); FH = lambda: [through2(x) for x in BX]
def through2(x): return rod((x, -1.3, ZL), Y, .3, .0086)
add("CH-339", "Foot block", "p4", [cell((*FX, -1.18, -1.136, ZL-.025, ZL+.025), front)], "Square seat for the two bolts at the bottom, though the plate leans", "Two screws into the foot rib", "Lies on the rib", [(0, .04, 0)], FH()+[c for x in FS for c in lhole(Q(x, ZL, .064), neg(N), .040, 8, .03)], carry="hand", made="aluminium", apart=(.55, .08, 0))
add("L-08040@foot", "Screw", "p4", low(Q(FS[0], ZL, .064), neg(N), .040, 8), "Holds the foot block", "Thread in the rib", "Thread", [tuple(.045*v for v in N)], at=[(x-FS[0], 0, 0) for x in FS], carry="pocket", tool=W, mat="steel", label=False, apart=(.55, .20, 0))
add("CH-349-H", "Foot pad", "p4", [box(*FX, -1.136, -1.130, ZL-.025, ZL+.025)], "Soft seat on the clamp bar", "Squeezed by the two bolts", "Tacky at once", [(0, .03, 0)], FH(), carry="pocket", mat="rubber", made="rubber, 6 mm", apart=(.55, .30, 0))
add("CH-340", "Buffer stalk", "p5", [rod((NOSE, -1.240, ZC), Y, .082, .014)], "Reaches from the plate's inner corner to the frame's rib", "One screw from outside", "The screw's first turns", [(0, .03, 0)], [cell((.7, 1.0, -1.35, -1.1, 11.8, 12.1), thin(RP, .048)), rod((NOSE, -1.26, ZC), Y, .057, .0053)], carry="pocket", made="aluminium, turned", apart=(.55, .10, 0))
add("CH-341", "Buffer cap", "p5", [rod((NOSE, -1.176, ZC), Y, .018, .018, .014), rod((NOSE, -1.158, ZC), Y, .0125, .018)], "Leans on the rib, so the plate's inner corner can't swing or rattle", "Pushed on", "Its own grip", [(0, .02, 0)], carry="pocket", mat="rubber", made="rubber", apart=(.55, .24, 0))
add("L-10060", "Screw", "p5", low((NOSE, yr(ZC)+.010, ZC), Y, .060, 10), "Holds the buffer; the dark dot in the plate's inner corner", "Thread in the stalk", "Thread", [(0, -.07, 0)], carry="pocket", tool=W, mat="dark", apart=(.55, -.60, 0))
add("L-10045", "Screw", "p5", low(Q(*TOP[0], .009), N, .045, 10), "Pulls skin, top rib and post together; the dark dots in the upper corners", "Thread in the post", "Thread", [tuple(-.055*v for v in N)], at=[(x-TOP[0][0], 0, 0) for x, _ in TOP], carry="pocket", tool=W, mat="dark", apart=(.55, -.60, 0))
add("CH-342", "Hanger post", "l5", [rod((BX[0], -1.130, ZU), Y, .028, .008), rod((BX[0], -1.2095, ZU), Y, .0795, .015), rod((BX[0], -1.2235, ZU), Y, .014, .009), rod((BX[0], -1.2355, ZU), Y, .012, .015)], "The side plate hangs on its neck; the head keeps the plate from coming off", "Its own thread, M16, in the clamp bar", "Thread", (), at=[(x-BX[0], 0, 0) for x in BX], mat="steel", made="steel, turned", apart=(.55, .36, 0)); P[-1].turned = "is screwed in before the side plate hangs there; tests() tries its way"
add("CH-349-G", "Post sleeve", "l5", [rod((BX[0], -1.2235, ZU), Y, .014, .0118, .009)], "Rubber between post and hanger: no knock", "Its own grip in the groove", "Its own grip", at=[(x-BX[0], 0, 0) for x in BX], way=(), carry="pocket", mat="rubber", made="rubber", apart=(.55, .27, 0)); P[-1].turned = "is stretched over the post's head"
add("L-16090", "Bolt", "l6", low((BX[0], yr(ZL)+.0125, ZL), Y, .090, 16), "Holds the side plate's foot; the dark dots in the lower corners", "Thread in the clamp bar", "Thread", [(0, -.12, 0)], at=[(x-BX[0], 0, 0) for x in BX], carry="pocket", tool=W, mat="dark", apart=(.55, -.60, 0))

# --- corner covers ---
CY = (-1.118, BK); in8 = lambda x: lo8(x, .012); sx = lambda z: .76+(11.86-z)*.26/.42+.045      # 45 mm further out than the side plate's inner edge
CP = [[(.37, 11.405), (.612, 11.405), (.612, in8(.612)), (.37, in8(.37))], [(.612, 11.405), (.955, 11.405), (.955, 11.6176), (sx(11.872), 11.872), (.612, 11.872)], sq(.795, .955, 11.30, 11.405), sq(.955, 1.012, 11.40, 11.475)]
ES3 = [(.820, 11.325), (.930, 11.345), (.890, 11.535)]; IE = [(.669, 11.40), (.845, 11.56), (1.02, 11.56), (1.02, 11.39), (.90, 11.27), (.704, 11.27)]; IP = [pl2(a, b, (.86, 11.42)) for a, b in zip(IE, IE[1:]+IE[:1])]
CE = CY[0]; COVERS = [*boss([(.37, in8(.37)), (.612, in8(.612)), (.644, in8(.612)-.032*T8), (.37, lo8(.37, .044))], .024, CE, hard=(0, 1, 3)), *boss([(.612, in8(.612)), (.612, 11.872), (.644, 11.872), (.644, in8(.612)-.032*T8)], .024, CE, hard=(0, 1, 3)), *boss([(.612, 11.842), (.612, 11.872), (.796, 11.872), (.814, 11.842)], .024, CE, hard=(0, 1, 2)), *boss([(.37, 11.405), (.37, 11.429), (.72, 11.429), (.72, 11.405)], .024, CE, hard=(0, 2, 3)),
          *post(.632, 11.688, .020, .026, CE), *ring(*WL, .109, .133, .024, CE), *rib((.647, 11.542), (.500, 11.425), .023, .021, CE), *rib((.725, 11.745), (.725, 11.846), .022, .021, CE)]
FREE = [behind(*LOCK, .029, CE), cell((.6, 1.2, CE-.1, CE, 11.2, 11.7), *[deep(e, -.003) for e in IP])]+[behind(x, z+.010, .010, CE) for x, z in HOOKS]      # the ribs stop at the key, the ivory corner and the hooks' screws
add("CH-343", "Cover plate", "k1", xz(*CY, *CP)+COVERS, "Closes the frame's open lower corner and the way to the waist bolt", "Three hooks and one key", "Lies on the bench", [(0, -.05, 0)], [through(*WIN[1], .0955), through(*LOCK, .0127)]+[through(x, z+.010, .0033) for x, z in HOOKS]+[through(*p, .0043) for p in ES3]+FREE, hands=True, made="aluminium forging: 8 mm web, edge and window ring 24 proud, ribs 21; gunmetal paint", apart=(.12, -.30, -.28))
hk = lambda x, z: [box(x-.007, x+.007, BK, -1.090, z, z+.020), box(x-.007, x+.007, -1.099, -1.090, z-.018, z)]
add("CH-344", "Cover hook", "k1", hk(*HOOKS[0]), "Goes through a slot in the frame and drops 20 mm behind its edge", "One screw through the cover", "The screw's first turns", [(0, .05, 0)], [rod((HOOKS[0][0], -1.12, HOOKS[0][1]+.010), Y, .023, .0033)], at=[(x-HOOKS[0][0], 0, z-HOOKS[0][1]) for x, z in HOOKS], mat="steel", carry="pocket", made="steel", apart=(.12, -.16, -.28))
add("L-06020", "Screw", "k1", low((HOOKS[0][0], CY[0], HOOKS[0][1]+.010), Y, .020, 6), "Holds a hook", "Thread in the hook", "Thread", [(0, -.04, 0)], at=[(x-HOOKS[0][0], 0, z-HOOKS[0][1]) for x, z in HOOKS], carry="pocket", tool=W, mat="dark", apart=(.12, -.40, -.28))
HB = HOOKS[2]; hh = rod((HB[0], -1.1245, HB[1]+.010), Y, .02, .0056)
add("CH-349-F", "Corner rubber", "k2", [cell((.6, 1.1, -1.120, -1.118, 11.2, 11.6), *[deep(e, .006) for e in IP])], "Between cover and ivory corner, against rattle", "Squeezed by the ivory corner", "Tacky at once", [(0, -.05, 0)], [through(*p, .0046) for p in ES3]+[hh], mat="rubber", carry="pocket", made="rubber, 2 mm", apart=(.12, -.46, -.28))
add("CH-345", "Sill corner", "k2", [cell((.6, 1.1, -1.140, -1.120, 11.2, 11.6), *IP, *[bevel(e, BACK, .010) for e in IP])], "The sill's raised ivory end; it hides the frame's foot", "Three screws from inside", "Lies on its rubber", [(0, -.08, 0)], [rod((x, -1.1335, z), Y, .02, .0043) for x, z in ES3]+[box(.765, .915, -1.134, -1.1, 11.350, 11.515), hh], hands=True, mat="ivory", made="aluminium armour, 20 mm, hollow inside", apart=(.12, -.58, -.28))
add("L-08020", "Screw", "k2", low((ES3[0][0], BK, ES3[0][1]), neg(Y), .020, 8), "Holds the ivory corner", "Thread in the ivory corner", "Thread", [(0, .04, 0)], at=[(x-ES3[0][0], 0, z-ES3[0][1]) for x, z in ES3], carry="pocket", tool=W, mat="steel", apart=(.12, -.16, -.28))
ly = lambda y0, n, r, r0=0: rod((LOCK[0], y0, LOCK[1]), Y, n, r, r0)
add("CH-346", "Key guide", "k4", [ly(-1.130, .020, .0125, .0062), ly(-1.1215, .0035, .018, .0062)], "Guides the key; the drawn-back key hides in it", "Pressed into the cover, up to its flange", "Tight in its hole", [(0, -.05, 0)], [ly(-1.1265, .03, .0114)], mat="steel", carry="pocket", tool="mallet", made="steel, turned", apart=(.12, -.46, -.28))
add("CH-348", "Key spring", "k4", [ly(-1.136, .006, .011, .0075)], "Pushes the key back out when it isn't turned; keeps it tight when it is", "Between key and guide", "On the key", [(0, -.05, 0)], mat="steel", carry="pocket", made="spring steel", apart=(.12, -.54, -.28))
add("CH-347", "Cover key", "k4", [ly(-1.146, .010, .012), bar((LOCK[0]-.018*D45[0], -1.142, LOCK[1]-.018*D45[2]), (LOCK[0]+.018*D45[0], -1.142, LOCK[1]+.018*D45[2]), .010, .008, Y), ly(-1.136, .049, .006)], "Push in, a quarter turn: the cover can't rise off its hooks", "Its cross pin behind the turn plate", "Stands in its guide", [(0, -.06, 0)], [bar((LOCK[0]-.02*D45[0], -1.0915, LOCK[1]-.02*D45[2]), (LOCK[0]+.02*D45[0], -1.0915, LOCK[1]+.02*D45[2]), .006, .006, Y)], mat="yellow", carry="pocket", made="steel, turned", apart=(.12, -.64, -.28))
def keypin(turn=0, back=0): a = math.radians(45+turn); d = (math.cos(a), 0, math.sin(a)); return [rod(off((LOCK[0], -1.0915-back, LOCK[1]), d, -.011), d, .022, .003)]
add("D-06022", "Pin", "k4", keypin(), "Makes the key a key: it passes the slot one way only", "Tapped through the key, tight", "Tight in its hole", [tuple(.05*v for v in D45)], carry="pocket", tool="mallet", mat="steel", apart=(.12, -.20, -.28))

for p in P:                                                    # what the kit asks of big pieces: no holding by hand
    if p.pn == "CH-331": p.holds = "Lies on the stand"
PAGES = [
 Page("p1", "Side skins", "press on", S_, "Press the rubber onto both side skins first.", "Two ivory skins, face down", waits=[]),
 Page("p2", "Ribs and posts", "lay out", S_, "Lay ribs and posts on the side skins first.", "Four ribs, two posts across them"),
 Page("p3", "Side plate screws", W, S_, "Screw ribs and posts onto the side skins first.", "One screw goes through post, rib and rubber into the skin"),
 Page("p4", "Hanger and foot", "set in, wrench", S_, "Fit the hanger and the foot block on both side plates first.", "Two slots open downward: the plate will hang by them"),
 Page("p5", "Corner buffer", "turn over, screw", S_, "Fit the buffers and corner screws of the side plates first.", "Turned over: three dark dots in the ivory, and a rubber foot under one"),
 Page("c1", "Hook rods", "slide in", B_, "Slide the hook rods into the four clamp bars first.", "Four bars, each with a long and a short hook", waits=[]),
 Page("c2", "Clamp nuts", "spin on by hand", B_, "Spin the nuts onto the hook rods first.", "Four clamps, still loose"),
 Page("h1", "Frame halves", "lay on", S_, "Lay the edge strips on both frame plates first.", "Two like plates, one turned over: half an eight-sided opening each, a corner missing at the bottom", waits=[]),
 Page("h2", "Edge screws", W, S_, "Screw the edge strips onto the frame plates first.", "The opening gets a deep edge"),
 Page("h3", "Upper windows", "screw together by hand", S_, "Screw a rim into each upper window first.", "A turned rim from one side, its ring nut from the other"),
 Page("h4", "Ribs and turn plates", "hold, wrench", S_, "Fit the ribs, turn plates and strip pegs first.", "A rib outside; inside, a plate with a slot: remember that slot"),
 Page("s1", "Sill", "stack, wrench", B_, "Build the sill first.", "Bar, rubber, ivory; two pegs look out of the back", waits=[]),
 Page("l1", "Clamps on the legs", "turn the hooks, wrench", L_, "Clamp the four bars onto the rear legs first.", "Each hook goes past the leg pointing up, then a quarter turn, and it has the leg", waits=["c2"], kind="move", extra=100),
 Page("l2", "Frame on", "hang on, wrench", L_, "Screw both frame halves onto the clamp bars first.", "Each half hangs on the upper bar by itself. The belly closes; the core's round mouth stays open", waits=["l1", "h4"], extra=40),
 Page("l3", "Kerb strip", "slide down, wrench", L_, "Slide the kerb strip onto its two pegs first.", "The last yellow disappears behind gunmetal"),
 Page("l4", "Sill on", "mallet", L_, "Wedge the sill onto the frame first.", "Reach through the open corners: one wedge each side, and the two halves are one", waits=["l3", "s1"], extra=20),
 Page("l5", "Hanger posts", "screw in by hand", L_, "Screw the four hanger posts into the upper clamp bars first.", "Two posts a side, a rubber sleeve in each groove"),
 Page("l6", "Side plates", "crane, wrench", L_, "Hang on both side plates first.", "Down over the posts, a soft stop, two bolts at the foot", waits=["l5", "p5"], extra=110),
 Page("k1", "Cover plates", "hold, wrench", B_, "Screw the hooks onto both corner covers first.", "The missing corners, with three hooks each", waits=[]),
 Page("k2", "Sill corners", "lay on, wrench", B_, "Screw the ivory corners onto the corner covers first.", "The sill's raised ends"),
 Page("k3", "Lower windows", "screw together by hand", B_, "Screw a rim into each corner cover first.", "The same rim and nut as above"),
 Page("k4", "Cover key", "press, tap", B_, "Fit the keys in both corner covers first.", "Push, turn, let go: it springs back", extra=10),
 Page("m1", "Corner covers", "hook on, push, quarter turn", "waist", "Hook on both corner covers first.", "Both hands, in the window and on the ivory corner: three hooks in, drop, and it hangs by itself. Then one hand on the key: push, turn", waits=["l6", "k4"], kind="move", extra=30)]
fits = [("CH-341", "CH-327", "the buffer is squeezed a little")]
SUB = Sub("coreframe", "Core frame", (321, 349), (-1.61, 1.61, -1.40, -.57, 11.26, 12.66), PAGES, P, fits=fits, view=(150, 14))

# --- checks against the neighbours and the core ---------------------------------------------------------------------------
UNIT = {"clamps": ("c1", "c2"), "frame": ("h1", "h2", "h3", "h4"), "strip": ("l3",), "sill": ("s1",), "posts": ("l5",), "side plates": ("p1", "p2", "p3", "p4", "p5"), "corner covers": ("k1", "k2", "k3", "k4")}
def of(*names): return [q for p in P if p.page in {g for n in names for g in UNIT[n]} for q in p.placed]
EXTRA = {"frame": ("l2",), "sill": ("l4",), "side plates": ("l6",)}
def later(*names): return [q for p in P if p.page in {g for n in names for g in EXTRA.get(n, ())} for q in p.placed]
def like(pn, solids, side): p = Piece(pn+"*", pn, "", solids, "", "", ""); p.pn = pn; return Placed(p, (0, 0, 0), (side, 1, 1))
def walls_of(*names, leave=()):
    import importlib
    return [(n, q) for n in names for p in importlib.import_module(n).SUB.pieces if p.page not in leave for q in p.placed]
def travel(title, mine, path, walls, flipped=True):
    """path: offsets for the right side; the left one goes mirrored."""
    bad = {}; steps = [*kit._steps([*map(tuple, path), (0, 0, 0)]), (0, 0, 0)]
    for q in mine:
        side = 1 if not flipped or q.lo[0]+q.hi[0] > 0 else -1; D = [(o[0]*side, o[1], o[2]) for o in steps]; lo = [q.lo[i]+min(d[i] for d in D) for i in range(3)]; hi = [q.hi[i]+max(d[i] for d in D) for i in range(3)]
        close = [(n, b) for n, b in walls if all(lo[i] < b.hi[i] and b.lo[i] < hi[i] for i in range(3))]
        for o, d in zip(steps, D):
            for n, b in close:
                if (q.key, b.key) not in bad and kit.meet(q, b, d, 250 if any(o) else 700): bad[q.key, b.key] = f"{title}: {q.key} {q.piece.name} meets {n}'s {b.key}, {[round(v, 3) for v in o]} from its place"
    print(f"{title}, against {len(walls)} pieces:", "clear" if not bad else ""); [print("  FAIL", v) for v in bad.values()]; return list(bad.values())
def say(title, value, good=True): print(("" if good else "  FAIL ")+f"{title}: {value}"); return [] if good else [title]
def edge_points(qs, step=.02):
    """Points on the pieces' surfaces, about `step` apart."""
    out = []
    for q in qs:
        for f in q.faces():
            v = f[0]
            for a, b, c in ((v[0], v[i], v[i+1]) for i in range(1, len(v)-1)):
                n = max(1, math.ceil(max(math.dist(a, b), math.dist(a, c), math.dist(b, c))/step))
                out += [(q, tuple(a[k]+(b[k]-a[k])*i/n+(c[k]-a[k])*j/n for k in range(3))) for i in range(n+1) for j in range(n+1-i)]
    return out
kg = kit.kg
def tests():
    bad = []; every = [q for p in P for q in p.placed]; low_ = [*UNIT][:-1]; big = [q for n in low_ for q in of(n)+later(n)]; cover = of("corner covers"); near = ("base", "dock", "skeleton")
    W0 = walls_of(*near); mine = lambda *n: [("this frame", q) for k in n for q in of(k)+later(k)]
    # ways in, in the order they go on
    base_ = [q for q in of("clamps") if not q.key.startswith("CH-322")]; up = [like(k, rods(*v, turn=90), s) for k, v in (("CH-322-A", LONG), ("CH-322-B", SHORT)) for s in (1, -1)]
    up += [Placed(q.piece, (0, 0, ZU-ZL), q.flip) for q in up]; bad += travel("Clamps from behind, hooks up", base_+up, [(0, -.75, 0)], W0)
    swept = [like(k, rods(*v, turn=t), s) for k, v in (("CH-322-A", LONG), ("CH-322-B", SHORT)) for s in (1, -1) for t in range(0, 91, 9)]; swept += [Placed(q.piece, (0, 0, ZU-ZL), q.flip) for q in swept]
    bad += travel("Hooks turning behind the legs", swept, [], W0)
    bad += travel("Frame halves", of("frame"), [(0, -.4, 0)], W0+mine("clamps")); bad += travel("Kerb strip", of("strip")[:1], [(0, -.3, .04), (0, 0, .04)], W0+mine("clamps", "frame")); bad += travel("Sill", of("sill"), [(0, -.3, 0)], W0+mine("clamps", "frame", "strip"))
    bad += travel("Hanger posts", of("posts"), [(0, -.05, 0)], W0+mine("clamps", "frame")); bad += travel("Sill wedges", later("sill")[:2], [(.15, 0, 0)], W0+mine("clamps", "frame")+[("this frame", q) for q in of("sill")]); bad += travel("Side plates, 0.055 up, then down over the posts", of("side plates"), [(0, -.4, .055), (0, 0, .055)], W0+[w for w in mine("clamps", "frame", "strip", "sill", "posts") if w[1].key != "CH-349-G"])
    bad += travel("All of it in place, with the chest's back plates and side covers", every, [], walls_of("backs", "belly"))
    import backs
    w = [("this frame", q) for q in big]; bad += travel("Back plates coming down from 0.75 above", [q for p in backs.SUB.pieces for q in p.placed if q.lo[2]-.76 < 12.7 or True], [(0, 0, .75)], w, False)
    # the wrench, the head and the line of sight through the open corner
    import base
    head = [like("bolt", [box(.807, .873, -.613, -.547, 11.40, 11.46)], s) for s in (1, -1)]+[like("wrench", [rod((.84, -.58, 11.46), Z, .89, .09)], s) for s in (1, -1)]
    bad += travel("Rear waist bolts and their wrench", head, [], [("this frame", q) for q in big])
    e, t = (.60, -2.0, 11.90), (.84, -.58, 11.46); line = [tuple(a+(b-a)*k/300 for a, b in zip(e, t)) for k in range(296)]; free = min(-q.depth(p) for p in line for q in big); bad += say("From the rear rope to the waist bolt's head, free all round the line (mm)", round(free*1000), free > .08)
    poly = OPEN; g = [(x/200, z/200) for x in range(80, 200) for z in range(2255, 2365)]; best = max((min(-q.depth((x, -1.105, z)) for q in big if q.lo[1]-.02 < -1.105 < q.hi[1]+.04), x, z) for x, z in g if .47 < x < .94 and 11.40 < z < 11.80)
    area = sum(1 for x, z in ((.40+i*.005, 11.25+j*.005) for i in range(130) for j in range(125)) if .45 < x < .96 and z > 11.30 and z < 11.81 and all(q.depth((x, y, z)) < 0 for q in big for y in (-1.105, -1.13)))*.005**2
    print(f"Open corner: {1000*(OPEN[4][0]-OPEN[2][0]):.0f} mm wide at the top, {1000*(OPEN[4][0]-OPEN[0][0]):.0f} at the bottom, {1000*(OPEN[3][1]-11.40):.0f} high above the sill; largest round thing through it Ø{2000*best[0]:.0f} mm at |X| {best[1]:.2f}, Z{best[2]:.2f}; {area*1e4:.0f} cm² in all")
    # the core
    bad += travel("Round gauge Ø0.84", [like("gauge", [rod((0, -2.2, ZC), Y, 1.25, .42)], 1)], [], [("this frame", q) for q in every])
    spare = min((q.lo[1], q.key) for q in every if q.lo[0] < .65 and q.hi[0] > -.65); bad += say("Core's way in: rearmost piece inside |X| 0.65, and its room to Y-1.15 (mm)", (spare[1], round((spare[0]+1.15)*1000, 1)), spare[0] >= -1.147)
    sys.path.insert(0, os.path.join(kit.HERE, "..", "..", "core")); import core_checks as K
    toq = lambda p: (K.AX+p[0], K.AY+p[2]-ZC, 13-p[1]); tor = lambda q: (q[0]-K.AX, 13-q[2], q[1]-K.AY+ZC); inbox = [q for q in every]; pts = edge_points([q for q in every if q.lo[0] < 1.05 and q.hi[0] > -1.05 and q.key[0] == "C"], .015)
    hit = set(); worst = 9
    def dist(p):
        d = 9
        for q in inbox:
            g = max(max(q.lo[i]-p[i], p[i]-q.hi[i], 0) for i in range(3))
            if g < d: d = min(d, max(g, -q.depth(p)))
        return d
    dp = K.door_points()
    for deg in range(0, 101, 4):
        for a in dp:
            d = dist(tor(K.swing(a, deg))); worst = min(worst, d)
            if d <= 0: hit.add(f"door at {deg}°")
        for lev in (K.UP, K.SHUT):
            s = K.door(deg, lev); hit |= {f"{q.key} in the door at {deg}°" for q, p in pts if s(toq(p))}
    bad += say("Core's door, 0 to 100°, real shape: nearest piece (mm)", (round(worst*1000), sorted(hit) or "clear"), not hit)
    ring, yo = K.rear(), K.yoke; hit = set(); worst = 9; shell = [K.polar(r, a, z) for a in range(0, 360, 5) for r, zs in ((K.RF, (K.Z1, K.Z2)), (K.R, (K.Z0, K.Z1)), (K.PAD_R, (K.Z0+.05, 13.0))) for z in zs]+[K.polar(.437, a, K.LZ) for a in range(0, 360, 5)]
    for k in range(0, 34):
        b = k*.06
        for n, ps in (("core", shell), ("yoke", K.yoke_points())):
            for a in ps:
                p = tor(a); d = dist((p[0], p[1]-b, p[2])); worst = min(worst, d)
                if d <= 0: hit.add(f"{n} {b:.2f} m out")
        hit |= {f"{q.key} in ring or yoke {b:.2f} m out" for q, p in pts for a in [toq((p[0], p[1]+b, p[2]))] if ring(a) or yo(a)}
    bad += say("Core and the crane's yoke sliding in, real shapes: nearest piece (mm)", (round(worst*1000), sorted(hit) or "clear"), not hit)
    # corner covers from the rope: key drawn back 22 mm and not turned
    drawn = [q for q in cover if q.key not in ("CH-347", "D-06022", "CH-348")]
    for s in (1, -1): drawn += [like("CH-347", [ly(-1.168, .010, .012), ly(-1.158, .049, .006)], s), like("D-06022", keypin(90, .022), s)]
    W1 = W0+[("this frame", q) for q in big]+walls_of("backs", "belly")
    core_ = [like("the core's ring", [rod((0, K and -1.14, ZC), Y, .11, .47)], 1), like("the core's door and lever", [rod((0, -1.30, ZC), Y, .17, .415)], 1)]; W1 += [("the core", q) for q in core_]
    PATH = [(-.085, -.40, .020), (-.085, -.0225, .020), (0, -.0225, .020), (0, 0, .020)]; bad += travel("Corner covers past the core's door, out under the side plate, in, down 20 mm", drawn, PATH, W1)
    pushed = [like("CH-347", [ly(-1.146, .010, .012), ly(-1.136, .049, .006)], s) for s in (1, -1)]+[like("D-06022", keypin(90), s) for s in (1, -1)]; bad += travel("Key pushed in before its turn", pushed, [(0, -.022, 0)], [w for w in W1 if w[1].key != "CH-347"]+[("this frame", q) for q in cover if q.key not in ("CH-347", "D-06022", "CH-348")])
    grip = kit.meet(like("x", keypin(), 1), next(q for q in of("frame") if q.key == "CH-328" and q.flip[0] > 0), (0, -.003, 0)); bad += say("Turned key holds behind the turn plate, and the hooks stop the cover coming back", bool(grip), bool(grip))
    lift = [q for q in of("frame") if q.key.startswith("CH-323")]; bad += say("Hooks hold: pulled back 5 mm they meet the frame", all(any(kit.meet(q, b, (0, -.005, 0)) for b in lift) for q in cover if q.key == "CH-344"), all(any(kit.meet(q, b, (0, -.005, 0)) for b in lift) for q in cover if q.key == "CH-344"))
    hold = [q for q in of("side plates") if q.key == "CH-338"]; post = [q for q in of("posts") if q.key == "CH-342"]
    for n, o in (("back", (0, -.012, 0)), ("down", (0, 0, -.012)), ("sideways", (.012, 0, 0))): v = all(any(kit.meet(h, b, o) for b in post) for h in hold); bad += say(f"Hanger stops the side plate going {n}", v, v)
    # both hands and the key from the rear rope: the game reaches 2.35 m from the eye; a real arm 0.70 from a shoulder 0.25 under it, once you have pulled yourself in
    grips = {"window rim": (.745, -1.131, 11.715), "ivory corner": (.930, -1.142, 11.562), "key": (LOCK[0], -1.147, LOCK[1])}; other_ = [q for q in big if q.key != "CH-341"]; shut = core_
    for s in (1, -1):
        eye = (s*.60, -2.0, 11.90)
        for n, g in grips.items():
            g = (s*g[0], *g[1:]); d = math.dist(eye, g); ray = [tuple(a+(b-a)*k/200 for a, b in zip(eye, g)) for k in range(196)]; hid = sorted({q.key for p in ray for q in other_+shut if q.depth(p) > 0}); sh = math.sqrt(max(0, .70**2-(eye[0]-g[0])**2-(eye[2]-.25-g[2])**2)); pull = max(0, g[1]-sh-eye[1])
            bad += say(f"Corner cover, {'right' if s > 0 else 'left'}: {n} from the rear rope, from the eye (m), in sight, pull yourself in by (m)", (round(d, 2), hid or "clear", round(pull, 2)), d < 2.35 and not hid and pull < .35 and sh > 0)
    # no yellow of the kerb from behind
    kerb = [q for p in base.SUB.pieces if p.pn == "CH-135" for q in p.placed]; seen = {}; screen = [q for q in every if q.hi[2] > 11.9]
    for ex in (-2.0, -1.2, -.6, 0, .6, 1.2, 2.0):
        for ey in (-2.0, -2.3, -3.5):
            for ez in (10.9, 11.4, 11.9, 12.4, 12.6):
                for i in range(-53, 54, 2):
                    for z in (12.455, 12.475, 12.51, 12.55, 12.597):
                        a = (i*.02, -1.0995, z)
                        if (a[0], z) not in seen and any(q.depth((a[0], a[1]+.002, z)) > 0 for q in kerb) and not any(q.depth(tuple(a[k]+(v-a[k])*(y-a[1])/(ey-a[1]) for k, v in enumerate((ex, ey, ez)))) > 0 for y in (-1.1045, -1.109, -1.1125, -1.1145) for q in screen if q.lo[0]-.02 < a[0] < q.hi[0]+.02): seen[a[0], z] = (ex, ey, ez)
    bad += say("Yellow of the kerb's rear face seen from behind and from the ropes, eye Z10.9 to 12.6", len(seen) and dict(list(seen.items())[:4]), not seen)
    # weights
    total = 0; w = {p.pn: kg(p) for p in P}
    for n in UNIT: m = sum(w[p.pn]*len(p.placed) for p in P if p.page in UNIT[n]+EXTRA.get(n, ())); total += m; two = n in ("clamps", "frame", "side plates", "corner covers"); each = m/(4 if n == "clamps" else 2 if two else 1); print(f"  {n}: {m:.1f} kg"+(f", {each:.1f} each" if two else ""))
    print(f"  All together {total:.0f} kg, {total-sum(w[p.pn]*len(p.placed) for p in P if p.page in UNIT['corner covers']):.0f} of it before the waist"); return bad
def pictures():
    """Apart: one side at a time. Together: from behind, open corner and closed. The kit draws no holes, so the windows are dark patches."""
    import copy
    from PIL import Image
    half = copy.copy(SUB); half.pieces = []
    for p in SUB.pieces: q = copy.copy(p); q.placed = [Placed(q, z.off, z.flip) for z in p.placed if z.lo[0]+z.hi[0] > -.01]; half.pieces += [q] if q.placed else []
    for p in half.pieces: p.label = True
    tmp = os.environ.get("TMPDIR", "/tmp"); f = lambda n: os.path.join(tmp, f"coreframe-{n}.jpg"); pick = lambda *u: [p.pn for p in half.pieces if p.page in {g for n in u for g in UNIT[n]+EXTRA.get(n, ())}]
    hole_ = lambda zs, y: [([(s*x+.09*math.cos(math.pi*k/16), y, z+.09*math.sin(math.pi*k/16)) for k in range(32)], (24, 25, 27)) for x, z in zs for s in (1, -1)]
    A = [("a", "Clamps and frame half, right side", pick("clamps", "frame"), (1500, 1150), (0, 0)), ("b", "Side plate, right, and its hanger posts", pick("side plates", "posts"), (1500, 1150), (1500, 0)), ("c", "Corner cover, right", pick("corner covers"), (1500, 950), (0, 1150)), ("d", "Sill and kerb strip", pick("sill", "strip"), (1500, 950), (1500, 1150))]
    for n, t, o, z, at in A: kit.draw(half if n != "d" else SUB, f(n), 1.6 if n in "cd" else 1.3, only=o, view=(140, 16), size=z, title=t, fit=.56)
    im = Image.new("RGB", (3000, 2100), "white"); [im.paste(Image.open(f(n)), at) for n, *_, at in A]; im.save(os.path.join(kit.HERE, "coreframe-apart.jpg"), quality=84)
    no = [p.pn for p in P if p.page not in UNIT["corner covers"]]
    for n, o, v, t, h in (("u", no, (165, 6), "Before the waist: open corners", hole_(WIN[:1], -1.1225)), ("v", None, (165, 6), "Corner covers on", hole_(WIN[:1], -1.1225)+hole_(WIN[1:], -1.1305))): kit.draw(SUB, f(n), 0, only=o, view=v, names=False, size=(1400, 850), title=t, extra=h, fit=.9)
    im = Image.new("RGB", (1400, 1700), "white"); [im.paste(Image.open(f(n)), (0, y)) for n, y in (("u", 0), ("v", 850))]; im.save(os.path.join(kit.HERE, "coreframe-together.jpg"), quality=86)
if __name__ == "__main__":
    if "pictures" in sys.argv: sys.exit(pictures())
    if "pick" in sys.argv: kit.main(SUB)
    if "tests" in sys.argv: sys.exit(bool(tests()))
    if "quick" in sys.argv: sys.exit(bool(kit.check(SUB)))
    bad = kit.check(SUB); kit.table(SUB); more = tests()
    if "draw" in sys.argv: pictures()
    sys.exit(bool(bad or more))
