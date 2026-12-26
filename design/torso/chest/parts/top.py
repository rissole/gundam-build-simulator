"""The chest's top: frame, four armoured roof plates, collar of eight segments, nose cover. See armour.md. Run: see kit.py."""
import os, sys, kit
from kit import Page, Piece, Sub, box, prism, rod
from front import cell, plane, deep, thin, less, square, screw, hole, neg, hung, X, Y, Z

P = []
def add(pn, name, page, solids, job, joint, holds, way, cut=(), at=((0, 0, 0),), mirror="", **k): P.append(Piece(pn, name, page, solids, job, joint, holds, way, cut, at, mirror, **{"mat": "dark", **k}))
W, Y0, Y1, Z0, Z1, Z2 = 1.58, -1.00, 1.10, 15.20, 15.36, 15.44     # the slab, and the flat its four slopes rise to at |X| 1.12, Y-0.85..+0.95
C, T = (0, .05, 15.25), .020; q = lambda *a: plane(*a, C)
SIDE, FRONT, REAR = q((W, Y0, Z1), (W, Y1, Z1), (1.12, .95, Z2)), q((W, Y1, Z1), (-W, Y1, Z1), (1.12, .95, Z2)), q((W, Y0, Z1), (-W, Y0, Z1), (1.12, -.85, Z2))
FLAT, WS, WF, WR = ((0, 0, -1), Z2), ((-1, 0, 0), W), ((0, -1, 0), Y1), ((0, 1, 0), -Y0); LEFT = ((-SIDE[0][0], *SIDE[0][1:]), SIDE[1]); ALL = [SIDE, FRONT, REAR, FLAT, WS, WF, WR]
under = lambda b, t=T+.003: cell(b, *[deep(h, t) for h in (SIDE, LEFT, FRONT, REAR, FLAT)])       # a frame member, cut to lie below the armour and its rubber
PORT = [(1.15, .65), (1.15, -.65)]; XS = (.505, .545); RIB = [(.51, .79), (-.79, -.51)]; BOLTED = "torque wrench"
def recess(p, d, n, m=10): return hole(p, d, n, m, .02)
# the screws that hold the frame: all M10 x 60, heads sunk 12 mm: (point, direction, page)
fr = [((1.488, 1.02, 15.27), neg(X)), ((1.488, -.92, 15.27), neg(X)), ((1.488, .65, 15.225), neg(X)), ((1.488, -.65, 15.225), neg(X))]
inn = [((.517, -.92, 15.27), X), ((.517, .65, 15.225), X), ((.517, -.65, 15.225), X)]; fwd = ((.525, 1.048, 15.27), neg(Y))
cuts = lambda ps: [c for p, d in ps for c in recess(p, d, .06)]
back2 = lambda ps, x: [rod((x, *p[1:]), d if d[0]*(x-p[0]) > 0 else neg(d), .02, .0081) for p, d in ps]      # the same recess in the other face: the bar fits either side of the robot
add("CH-921", "Neck beam", "f1", [under((*XS, -.976, 1.02, Z0, 15.385))], "The notch for the neck lies between the two", "Tenon in the front beam, one screw; screws to the bars", "Lies on the stand", [(0, 0, .3)], cuts(inn)+back2(inn, .533)+[rod((.525, 1.06, 15.27), neg(Y), .08, .0051)], mirror="x", carry="two-hand", mat="frame", made="aluminium bar", apart=(0, -.35, 0))
add("CH-922", "Front beam", "f1", [under((-1.46, 1.46, .98, 1.06, Z0, 15.385))], "Ties the sides and carries the nose", "Screws into its ends", "Lies on the stand, the tenons in its sockets", [(0, .3, 0)], [box(s*.525-.0205, s*.525+.0205, .97, 1.0205, 15.1, 15.5) for s in (1, -1)]+[c for s in (1, -1) for c in recess((s*.525, 1.048, 15.27), neg(Y), .06)]+[c for s in (1, -1) for c in recess((s*1.488, 1.02, 15.27), (-s, 0, 0), .06)]+[rod((s*x, 1.07, 15.26), neg(Y), .08, .0061) for s in (1, -1) for x in (.20, .45)], carry="two-hand", mat="frame", made="aluminium bar", apart=(0, .30, 0))
add("CH-923", "Rear bar", "f1", [cell((XS[1], 1.46, -.96, -.88, Z0, 15.385), *[deep(h, T+.003) for h in (SIDE, REAR, FLAT, ((-SIDE[0][0], *SIDE[0][1:]), SIDE[1]+SIDE[0][0]*(XS[1]+1.46)))])], "Closes the frame at the back, either side of the neck", "A screw into each end", "Lies on the stand", [(0, 0, .3)], cuts(fr[1:2]+inn[:1]), mirror="x", mat="frame", made="aluminium bar", apart=(.25, -.35, 0))
add("CH-924", "Port plate", "f1", [box(XS[1], 1.46, *RIB[0], Z0, 15.25)], "Carries the ring a lifting post passes through", "A screw into each end", "Lies on the stand", [(0, 0, .3)], cuts([((1.488, .65, 15.225), neg(X)), ((.517, .65, 15.225), X)])+[rod((*PORT[0], 15.1), Z, .3, .1181)]+[c for y in (.56, .74) for c in recess((1.36, y, 15.21), Z, .06)], at=[(0, 0, 0), (0, -1.30, 0)], mirror="x", mat="frame", made="aluminium plate, 50 mm", apart=(.25, 0, 0))
add("CH-925", "Side beam", "f2", [cell((1.46, 1.50, -.976, 1.076, Z0, 15.4), *[deep(h, T+.003) for h in (SIDE, FRONT, REAR, FLAT, ((-SIDE[0][0], *SIDE[0][1:]), SIDE[1]+SIDE[0][0]*2.96))])], "Closes the frame; the side edge bolts to it", "Four screws into the bars' ends", "Two clamps of the stand, until its screws are in", [(.3, 0, 0)], cuts(fr)+back2(fr, 1.472)+[rod((1.45, y, 15.25), X, .1, .0061) for y in (.35, -.35, .84, -.80)]+[rod((1.48, y, 15.19), Z, .045, .0061) for y in (.75, -.75)], mirror="x", carry="two-hand", mat="frame", made="aluminium bar", apart=(.45, 0, 0))
add("H-10060", "Screw", "f2", screw(*fr[0], .06, 10), "Pulls the frame together", "Thread in the bar's end", "Thread", [(.2, 0, 0)], at=[tuple(a-b for a, b in zip(p, fr[0][0])) for p, _ in fr], mirror="x", carry="pocket", tool=BOLTED, mat="steel", apart=(.62, 0, 0))
add("H-10060@neck", "Screw", "f2", screw(*inn[0], .06, 10), "Pulls a bar onto a neck beam", "Thread in the bar's end", "Thread", [(-.2, 0, 0)], at=[tuple(a-b for a, b in zip(p, inn[0][0])) for p, _ in inn], mirror="x", carry="pocket", tool=BOLTED, mat="steel", apart=(-.15, 0, 0), label=False)
add("H-10060@front", "Screw", "f2", screw(*fwd, .06, 10), "Holds the front beam on a neck beam", "Thread in the neck beam", "Thread", [(0, .2, 0)], mirror="x", carry="pocket", tool=BOLTED, mat="steel", apart=(0, .5, 0), label=False)
add("CH-926", "Port ring", "f3", [rod((*PORT[0], 15.215), Z, .165, .118, .100), rod((*PORT[0], 15.25), Z, .02, .130, .100)], "Smooth steel ring: a lifting post slides up through it", "Pressed into the port plate up to its collar", "Tight hole", [(0, 0, .2)], at=[(0, 0, 0), (0, -1.30, 0)], mirror="x", tool="mallet", mat="steel", apart=(.25, 0, .25))
add("CH-927-B", "Foot", "f6", [rod((1.48, .75, 15.12), Z, .08, .0195), rod((1.48, .75, 15.20), Z, .03, .006)], "Stands on a lug of the frame, so the crane can let go before the side bolts are in", "Its own thread, M12, up to the stop", "Thread", [(0, 0, -.1)], at=[(0, 0, 0), (0, -1.5, 0)], mirror="x", carry="pocket", mat="steel", apart=(0, 0, -.35))
add("CH-927", "Side edge", "f4", [box(1.50, 1.56, -.95, .86, 14.96, 15.32)], "Hangs beside the chest's lugs; the four side bolts go through it", "Four screws into the side beam, hidden later by the armour", "Two clamps of the stand, until its screws are in", [(.3, 0, 0)], [c for y in (.35, -.35, .84, -.80) for c in hole((1.548, y, 15.25), neg(X), .06, 12, .02)+[rod((1.512, y, 15.25), neg(X), .02, .0096)]]+[rod((1.4, y, 15.08), X, .2, .0084) for y in (.75, -.75)], mirror="x", carry="two-hand", made="aluminium section", apart=(.75, 0, -.12))
add("H-12060", "Screw", "f4", screw((1.548, .35, 15.25), neg(X), .06, 12), "Holds the side edge", "Thread in the side beam", "Thread", [(.2, 0, 0)], at=[(0, y-.35, 0) for y in (.35, -.35, .84, -.80)], mirror="x", carry="pocket", tool=BOLTED, mat="steel", apart=(.98, 0, -.12))
add("CH-928", "Rubber strip", "f5", [cell((1.462, 1.498, -.85, .95, 15.2, 15.4), deep(SIDE, T+.0002), thin(SIDE, T+.003))], "Keeps the roof from rattling", "Squeezed by the roof", "Glue on its back", [(0, 0, .2)], mirror="x", carry="pocket", mat="rubber", made="rubber, 3 mm", apart=(.45, 0, .22))
add("CH-929", "Clamp ring half", "f5", [box(.80, 1.02, -.78, .88, 15.387, 15.417), box(.01, .80, -.78, -.72, 15.387, 15.417), box(.01, .80, .72, .88, 15.387, 15.417)], "Holds the collar from below, the roof plates between them", "Ten bolts up into the collar", "Lies on the beams", [(0, 0, .2)], [rod((x, y, 15.38), Z, .05, .0062) for x, y in ((.40, .80), (.40, -.75), (.91, .35), (.91, -.25), (.91, .05))], mirror="x", carry="two-hand", mat="steel", made="steel, 30 mm", apart=(0, 0, .30))
# roof: four plates, each folded from four facets and mitred with nothing left open; joints at X0 and Y+0.05
def roof(rear):
    ys = (Y0, .05-.0015) if rear else (.05+.0015, Y1); mine = [SIDE, FLAT, WS, *((REAR, WR) if rear else (FRONT, WF))]
    return [cell((.0015, W, *ys, Z0, Z2), thin(h, T), *[deep(o, 0) for o in ALL], *[less(h, o) for o in mine if o != h]) for h in mine]
BOLTS = [(.40, .80), (.40, -.75), (.91, .35), (.91, .05), (.91, -.25)]; CENTRE = box(-.80, .80, -.72, .72, 15, 15.5)
for rear, pn, name, yb in ((0, "CH-930", "Front roof plate", (.56, .74)), (1, "CH-931", "Rear roof plate", (-.74, -.56))):
    y = PORT[rear][1]
    add(pn, name, "r1", roof(rear)+[under((1.345, 1.375, v-.015, v+.015, 15.25, 15.45), .010) for v in yb], "Armour: the slopes, with a round window for the lifting post"+("; stays clear of the neck" if rear else ""), "Two screws from below, then clamped under the collar", "Lies on the frame", [(0, 0, .25)],
        [rod((1.15, y, 15.1), Z, .5, .1185), CENTRE]+[rod((x, v, 15.3), Z, .2, .0062) for x, v in BOLTS]+[rod((1.36, v, 15.2), Z, .078, .0051) for v in yb]+([box(-.1, .50, -1.1, .50, 15.1, Z1)] if rear else [box(x-.035, x+.035, 1.05, 1.2, 15.1, 15.295) for x in (.20, .45)]), mirror="x", hands=True, carry="two-hand", mat="dark", made="aluminium armour plate, 20 mm", apart=(.30, -.30 if rear else .30, .62))
add("H-10060@roof", "Screw", "r2", screw((1.36, .56, 15.21), Z, .06, 10), "Pulls a roof plate down, from below", "Thread in the roof plate's foot", "Thread", [(0, 0, -.2)], at=[(0, y-.56, 0) for y in (.56, .74, -.56, -.74)], mirror="x", carry="pocket", tool=BOLTED, mat="steel", apart=(.25, 0, -.2), label=False)
# collar: collar() in ch01_guides.py, standing on the roof
OUT = [(-.75, -.80), (.75, -.80), (1.05, -.50), (1.05, .60), (.75, .90), (-.75, .90), (-1.05, .60), (-1.05, -.50)]; INN = [(-.55, -.70), (.55, -.70), (.80, -.45), (.80, .45), (.55, .70), (-.55, .70), (-.80, .45), (-.80, -.45)]
seg = lambda k: [prism([OUT[k], OUT[(k+1) % 8], INN[(k+1) % 8], INN[k]], "z", Z2, 15.62)]; tap = lambda ps: [rod((x, y, 15.43), Z, .04, .0061) for x, y in ps]
CPIN = {1: ((.78, -.65), (.90, -.50)), 3: ((.80, .72), (.90, .60))}
CPS = [p for k in CPIN for p in CPIN[k]]
collar = dict(carry="two-hand", made="aluminium armour casting")
add("CH-932-A", "Front segment", "c1", seg(4), "The collar round the neck; the widest side is in front", "Two bolts from below", "Stands on the roof, between its neighbours", [(0, 0, .2)], tap([(.40, .80), (-.40, .80)]), apart=(0, .35, .95), **collar)
add("CH-932-B", "Rear segment", "c1", seg(0), "The narrow side, behind the neck", "Two bolts from below", "Stands on the roof", [(0, 0, .2)], tap([(.40, -.75), (-.40, -.75)]), apart=(0, -.35, .95), **collar)
add("CH-992", "Side segment", "c1", seg(2), "The long sides", "Three bolts from below", "Stands on the roof", [(0, 0, .2)], tap([(.91, .35), (.91, .05), (.91, -.25)]), mirror="x", hands=True, apart=(.40, 0, .95), **collar)
add("D-16080", "Pin", "c2", [rod((*CPS[0], 15.389), Z, .08, .008)], "Sets a corner exactly between its neighbours", "Tight in clamp ring and roof; the corner drops over", "Tight hole", [(0, 0, .2)], at=[(x-CPS[0][0], y-CPS[0][1], 0) for x, y in CPS], mirror="x", carry="pocket", tool="mallet", mat="steel", apart=(.25, 0, .80))
for pn, k, name in (("CH-993", 3, "Front corner"), ("CH-994", 1, "Rear corner")):
    (x0, y0), (x1, y1) = CPIN[k]; add(pn, name, "c2", seg(k), "Closes the ring", "Drops over two pins; bevelled ends keep it between its neighbours", "Its pins", [(0, 0, .2)], [rod((x, y, 15.4), Z, .08, .0081) for x, y in CPIN[k]], mirror="x", hands=True, apart=(.25, .30 if k == 3 else -.30, 1.15), carry="hand", made="aluminium armour casting")
    P[-1].apart = (.25, .30 if k == 3 else -.30, 1.15)
EXTRA = [rod((x, y, 15.38), Z, .1, .0081) for x, y in CPS]
for p in P:
    if p.pn in ("CH-929", "CH-930", "CH-931"): p.cut += EXTRA
add("H-12080", "Bolt", "c3", screw((*BOLTS[0], 15.387), Z, .08, 12), "Pulls collar, roof and clamp ring together", "Thread in the segment", "Thread", [(0, 0, -.2)], at=[(x-.40, y-.80, 0) for x, y in BOLTS], mirror="x", carry="pocket", tool=BOLTED, mat="yellow", apart=(0, 0, -.35))
# nose over the hatch: |X| 0.59, front edge Y+2.10 at Z14.67, 1.90 at 14.80, 1.18 at 15.33. The fold at 1.90 bends in by 3 degrees, so the two parts are separate solids
NC = (0, 1.4, 14.9); n0, n1 = plane((0, 2.10, 14.67), (.5, 2.10, 14.67), (0, 1.90, 14.80), NC), plane((0, 1.90, 14.80), (.5, 1.90, 14.80), (0, 1.18, 15.33), NC); NB = (1.14, 2.10, 14.67, 15.33); NX = (.20, .45)
fold = plane((0, 1.90, 14.80), (.5, 1.90, 14.80), (0, 1.90+n1[0][1], 14.80+n1[0][2]), (0, 2.1, 14.7)); back = (tuple(-v for v in fold[0]), -fold[1])
nn = n1[0]; onn = lambda x, y, t: tuple(a+t*b for a, b in zip((x, y, 14.80+(1.90-y)*.53/.72), nn)); NS = (1.30, 1.75)
add("CH-933-A", "Nose back plate", "n4", [cell((-.57, .57, 1.14, 1.16, 14.70, 15.33), deep(n1, T+.002))], "Carries the nose; first of it to go on, so no more than 40 kg is lifted by hand", "Four long bolts into the front beam", "Lies on the stand, then its first bolt", [(0, .3, 0)], [rod((s*x, 1.1, 15.26), Y, .1, .0062) for s in (1, -1) for x in NX]+[rod((s*.40, 1.1, 15.04), Y, .1, .0081) for s in (1, -1)], mat="frame", carry="two-hand", made="aluminium plate, 20 mm", apart=(0, .55, -.45))
add("CH-995", "Nose side plate", "n1", [cell((.57, .59, *NB), n0, fold), cell((.57, .59, *NB), n1, back), cell((.535, .57, 1.20, 1.84, 14.80, 15.3), deep(n1, T), thin(n1, T+.012))], "The nose's cheek, with a ledge for the nose plate", "Its ledge is screwed to the nose plate", "Slots on the back plate's edge", [(.3, 0, 0)], [rod(onn(.552, y, T-.012), nn, .05, .0042) for y in NS], mirror="x", hands=True, carry="hand", made="aluminium armour plate, 20 mm, ledge welded on", apart=(.35, .85, -.30))
add("CH-933-C", "Nose stiffener", "n1", [cell((-.57, .57, 1.55, 1.57, 14.72, 15.2), deep(n1, T+.013))], "Keeps the long plate from humming", "Slotted between the side plates", "Tight fit", [(0, 0, -.3)], mat="frame", made="aluminium plate, 20 mm", apart=(0, 1.0, -.60))
add("CH-934-A", "Nose buffer", "n4", [rod((.40, 1.125, 15.04), Y, .015, .03), rod((.40, 1.14, 15.04), Y, .025, .0083)], "Leans on the chest's front rail, so the nose can't nod", "Pulled through its hole", "Its own neck", [(0, -.1, 0)], mirror="x", carry="pocket", mat="rubber", made="rubber", apart=(0, .55, -.45))
add("CH-934-B", "Nose spacer", "f5", [rod((NX[0], 1.06, 15.26), Y, .08, .030, .0063)], "Holds the nose off the front beam", "Clamped by the nose's bolt", "Stuck on the front beam with grease", [(0, .15, 0)], at=[(0, 0, 0), (NX[1]-NX[0], 0, 0)], mirror="x", carry="pocket", mat="steel", apart=(0, .62, 0))
add("H-12150", "Bolt", "n5", screw((NX[0], 1.16, 15.26), neg(Y), .15, 12), "Hangs the nose on the front beam", "Thread in the front beam", "Thread", [(0, .3, 0)], at=[(0, 0, 0), (NX[1]-NX[0], 0, 0)], mirror="x", carry="pocket", tool=BOLTED, mat="yellow", apart=(0, 1.02, 0))
add("CH-933-D", "Nose plate", "n2", [cell((-.57, .57, *NB), n0, fold, thin(n0, T)), cell((-.57, .57, *NB), n1, back, thin(n1, T))], "The slope over the hatch", "Four screws from inside", "Lies on the side plates' ledges", [tuple(-.25*v for v in nn)], [rod(onn(s*.552, y, T-.012), nn, .05, .0042) for s in (1, -1) for y in NS], mat="ivory", carry="two-hand", made="aluminium armour plate, 20 mm, folded", apart=(0, 1.35, .25))
p0 = onn(.552, NS[0], T+.012); add("H-08020", "Screw", "n3", screw(p0, neg(nn), .02, 8), "Pulls the nose plate tight, from inside", "Thread in the nose plate", "Thread", [tuple(.05*v for v in nn)], at=[(0, 0, 0), tuple(a-b for a, b in zip(onn(.552, NS[1], T+.012), p0))], mirror="x", carry="pocket", tool=BOLTED, mat="steel", apart=(0, .80, -.75))
add("W-16", "Washer", "m2", [rod((1.56, .75, 15.08), X, .003, .015, .0083)], "Spares the paint", "Under the bolt", "On the bolt", [(.15, 0, 0)], at=[(0, 0, 0), (0, -1.5, 0)], mirror="x", carry="pocket", mat="steel", apart=(1.08, 0, -.25))
add("H-16120", "Bolt", "m2", screw((1.563, .75, 15.08), neg(X), .12, 16), "Holds the top on the chest", "Thread in the chest's lug", "Thread", [(.15, 0, 0)], at=[(0, 0, 0), (0, -1.5, 0)], mirror="x", carry="pocket", tool=BOLTED, mat="yellow", apart=(1.2, 0, -.25))
S_ = "stand"
PAGES = [
 Page("f1", "Beams", "lay out", S_, "Lay out the beams for the top first.", "A ladder with a gap for the neck", waits=[], up=(0, 0, 1)),
 Page("f2", "Side beams", BOLTED, S_, "Screw both side beams on first.", "Sixteen long screws, all sunk: you can lift the frame by one corner"),
 Page("f3", "Port rings", "mallet", S_, "Knock in the four port rings first.", "Four bright rings, one for each lifting post"),
 Page("f6", "Feet", "screw in by hand", S_, "Screw in the four feet under the side beams first.", "Four round feet, turned up to the stop: the finished top stands on the chest by itself"),
 Page("f4", "Side edges", BOLTED, S_, "Screw on both side edges first.", "Two long skirts hang down"),
 Page("f5", "Rubber, ring, spacers", "lay in", S_, "Lay in the rubber, the spacers and the clamp ring first.", "A flat steel ring in two halves lies loose on the beams"),
 Page("r1", "Roof", "lower over", S_, "Lay on the four roof plates first.", "Four folded plates close to one roof; the port rings show through"),
 Page("r2", "Roof screws", BOLTED, S_, "Pull down the roof plates from below first.", "Kneel and look up: each screw pulls a joint shut"),
 Page("c1", "Collar", "set down", S_, "Set the four straight collar segments down first.", "Four walls round the neck's hole"),
 Page("c2", "Collar corners", "mallet", S_, "Fit the four collar corners first.", "Each corner drops in between two walls and closes the ring"),
 Page("c3", "Collar bolts", BOLTED, S_, "Tighten the ten collar bolts first.", "Steel ring, roof and collar pull together"),
 Page("n4", "Nose back plate", "pull through", S_, "Pull in both nose buffers first.", "A long plate on the stand, two rubber feet at its back", waits=[]),
 Page("n5", "Back plate on", BOLTED, S_, "Bolt the nose's back plate to the top first.", "Four long bolts through four spacers: something to build the nose on", waits=["c3", "n4"]),
 Page("n1", "Nose frame", "slide together", S_, "Slide the nose's frame together first.", "Two cheeks and a stiffener slide on: a wedge-shaped box without a lid", up=(0, 0, 1)),
 Page("n2", "Nose plate", "lower over", S_, "Lay on the nose plate first.", "The top gets its face: one folded ivory plate"),
 Page("n3", "Nose screws", BOLTED, S_, "Screw the nose plate tight first.", "Reach in from below; nothing shows outside"),
 Page("m1", "Onto the chest", "crane", "lift down", "Lower the top on first.", "Four posts rise through the four rings", kind="move", extra=60),
 Page("m2", "Side bolts", BOLTED, "lift down", "Bolt the top down first.", "Four bolts, one near each corner")]
SUB = Sub("top", "Chest top", ((921, 934), (992, 995)), (-1.60, 1.60, -1.01, 2.11, 14.65, 15.63), PAGES, P, view=(150, 28))
if __name__ == "__main__":
    if "draw" in sys.argv:
        from PIL import Image
        sys.argv.remove("draw"); A, B = kit.HERE+"/top-apart.jpg", kit.HERE+"/top-b.jpg"; fr = [p.pn for p in P if p.page[0] == "f" or p.page == "m2"]
        kit.draw(SUB, A, 1, only=fr, size=(1300, 1150), view=(35, 30), title="Chest top: frame, seen from the front"); kit.draw(SUB, B, 1, only=[p.pn for p in P if p.pn not in fr], size=(1500, 1150), view=(35, 30), title="Roof, collar and nose")
        big = Image.new("RGB", (2800, 1150)); big.paste(Image.open(A), (0, 0)); big.paste(Image.open(B), (1300, 0)); big.save(A, quality=85); os.remove(B); kit.draw(SUB, kit.HERE+"/top-together.jpg", 0, names=False, size=(1100, 900), view=(35, 28))
    kit.main(SUB, hung(SUB, [(0, 0, .50)], ("skeleton", "neck", "cage", "front", "backs"), ("m2",)))
