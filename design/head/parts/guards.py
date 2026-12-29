#!/usr/bin/env python3
"""The three guards round the head's sides and back, right and left halves, on the frame's hoops. Robot axes, metres."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Page, Piece, Sub, box, chunk
from shell import Shell, go, hole, inset, low, sink, tap
WALL, SEAM = .008, .003
def outline(x, yb, yf, c, t): return [(0, -yb), (x-c, -yb), (x, -yb+c*1.15), (x, yf-.035), ({1:.851, 2:.825, 3:.810}[t], yf)]      # rear seam, rear, corner, side, front return
# guard: top and bottom as (|X| of the side, rear, front edge, corner cut, height). Each lower guard starts behind the edge of the one above.
TIERS = {1: ((.999, 1.055, .477, .44, 16.930), (1.060, 1.110, .49, .46, 16.500)),
         2: ((.975, 1.030, .405, .44, 16.580), (1.104, 1.125, .430, .48, 16.100)),
         3: ((1.036, 1.052, .360, .45, 16.180), (1.200, 1.200, .390, .54, 15.700))}
def ring(t, z, h=WALL, grow=0, flat=False):
    """The guard's outline at height z. As TIERS has it the front return is twisted: the inside and the hoop keep that. flat: the outside, whose front corner moves forward, by up to 16 at the top, so that the return is one plane."""
    a, b = TIERS[t]; k = (z-b[4])/(a[4]-b[4]); o = outline(*[q+(p-q)*k for p, q in zip(a[:4], b[:4])], t)
    if flat: (x, _), (xf, yf) = o[3:]; o[3] = (x, yf-.035*(x-xf)/(b[0]-xf))
    return (inset(o, grow) if grow else o), z, h, 0
def skin(t):
    z = [q[4] for q in TIERS[t][::-1]]; s, d = [Shell(*[ring(t, h, flat=f) for h in z]) for f in (True, False)]
    # Keep the folded inside at 3 and the square end normal to the new return at 4.
    s.inn = [a[:4]+b[4:] for a, b in zip(d.inn, s.inn)]
    return s
RIM = {1: .020, 2: .024, 3: .034}
def guard(t):
    lo, hi = TIERS[t][1][4], TIERS[t][0][4]; s = skin(t); r = Shell(*[ring(t, z, RIM[t]-.004, .004, True) for z in (lo, lo+.030)])
    # Join the continuous skin before the fold, foot and uprights. Starting
    # with disconnected uprights opens the first union on 101 before drilling.
    def fields(shell):
        return [part for i in range(4) for part in shell.facet(i, SEAM if i == 0 else 0)]
    out = fields(s)
    ends = []
    for i, j, a in ((0, 1, SEAM), (4, 3, 0)):                                       # the plate's two upright ends turn in as deep as the foot, up to under the hoop
        P = []
        for z in (lo, HZ[t][0]-.010):
            for h in (.004, RIM[t]): o = ring(t, z, 0, h, True)[0]; n = math.dist(o[i], o[j]); P += [(*(p+(q-p)*w/n for p, q in zip(o[i], o[j])), z) for w in (a, a+.012)]
        ends.append(chunk(P))
    if t == 1:
        # Fold the upper edge back to follow the bowl, with a narrow shadow joint.
        outer = ring(1, 16.930, flat=True)[0]
        inner = [(0,-.925),(.390,-.925),(.817,-.541),(.817,.477)]
        for i in range(3):
            out.append(chunk([(max(x,SEAM),y,z-d) for j in (i,i+1)
                              for (x,y),z in ((outer[j],16.930),(inner[j],16.960))
                              for d in (0,WALL)]))
        out.append(chunk([(x,y,z-d) for (x,y),z in ((outer[3],16.93),(outer[4],16.93),
                          (inner[3],16.960)) for d in (0,WALL)]))
    return out + fields(r) + ends
HZ = {1: (16.66, 16.875), 2: (16.515, 16.575), 3: (16.115, 16.175)}                # the frame's hoops, on which the guards lie
def hoop(t):
    s = Shell(*[ring(t, z, .014, WALL) for z in HZ[t]]); return [f for i in range(4) for f in s.facet(i, .02 if i == 0 else 0, .015 if i == 3 else 0)]
SCREW = {1: [(0, .45, 16.72), (1, .5, 16.72)]+[(2, u, z) for u in (.32, .55, .78) for z in (16.683, 16.846)],
         2: [(0, .45, 16.545), (1, .5, 16.545), (2, .25, 16.545), (2, .75, 16.545), (3, .5, 16.545)],
         3: [(0, .45, 16.145), (1, .5, 16.145), (2, .25, 16.145), (2, .75, 16.145), (3, .5, 16.145)]}
# The frame's own screws through the hoops, L-10030, three a side: the place of the head's top and the way out (front, corner, rear).
SEATS = {1: [((1.0235, .2700, 16.6904), (.9724, 0, .2334)), ((.9142, -.6889, 16.6904), (.7338, -.6380, .2334)), ((.4600, -1.0761, 16.6904), (0, -.9724, .2334))],
         2: [((.9748, .2700, 16.5453), (.9724, 0, .2334)), ((.8670, -.6479, 16.5453), (.7338, -.6380, .2334)), ((.4600, -1.0273, 16.5454), (0, -.9724, .2334))],
         3: [((1.0383, .2700, 16.1453), (.9724, 0, .2334)), ((.9082, -.6837, 16.1453), (.7338, -.6380, .2334)), ((.4600, -1.0531, 16.1453), (0, -.9724, .2334))]}
def spots(t): s = skin(t); return [s.spot(*q) for q in SCREW[t]]
pieces = []
for t, name, pg in ((3, "Lower guard", "low"), (2, "Middle guard", "mid"), (1, "Upper guard", "top")):
    pieces.append(Piece(f"HD-10{t}", name, pg, guard(t), "Turns a blow away from the neck and the head's side", "Its screws, into the hoop", "The floor hoist, until two screws are in",
        way=[(.30, 0, 0)], cut=[c for p, n in spots(t) for c in hole(p, n, 10)], mirror="x", carry="crane", tool="floor hoist", mat="ivory", made="steel plate 8 mm, folded and welded"))
    pieces.append(Piece(f"HD-11{t}", f"{name} hoop", "hoops", hoop(t), "Carries the guard all round", "Bolted to the posts (frame.py)", "The posts' ledges", way=[(.30, 0, 0)],
        cut=[c for p, n in spots(t) for c in tap(p, n, 10)]+[c for p, n in SEATS[t] for c in hole(p, n, 10)], mirror="x", carry="two-hand", mat="dark", made="steel flat bar 215 x 14, bent" if t==1 else "steel flat bar 60 x 14, bent"))
    for k, (p, n) in enumerate(spots(t)):
        pieces.append(Piece(f"HD-121@{k}" if t == 2 else f"H-10020F@g{t}{k}" if t==1 and k>=2 else f"L-10020@g{t}{k}", "Quarter-turn stud" if t == 2 else "Flanged bolt M10 x 20" if t==1 and k>=2 else "Cap screw M10 x 20, low head", pg, low(p, n, 10, 20)+([kit.hexa(p,n,.010,.032)] if t==1 and k>=2 else []), "Holds the guard on its hoop", "A quarter turn" if t == 2 else "Thread", "Its own catch", way=[sink(n)], mirror="x", carry="pocket", tool="driver", mat="dark", label=k == 0))
pages = [Page("hoops", "Hoops", "hang", "stand", "Hang the hoops.", "Three hoops round the frame"), Page("low", "Lower guard", "hoist, then bolts", "stand", "Fit the lower guard.", "The widest guard closes round the back"),
         Page("mid", "Middle guard", "hoist, then quarter turns", "stand", "Fit the middle guard.", "It hides the lower one's screws"), Page("top", "Upper guard", "hoist, then bolts", "stand", "Fit the upper guard.", "The side is shut")]
COLLAR = [box(-1.05, 1.05, -.80, .90, 15.42, 15.62)]
SUB = Sub("guards", "Guards", (101, 129), [-1.20, 1.20, -1.20, .50, 15.70, 16.96], pages, pieces, fixed=COLLAR, view=(150, 14), borne={f"HD-11{t}" for t in (1, 2, 3)})
if __name__ == "__main__": kit.main(SUB)
