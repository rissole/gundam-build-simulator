#!/usr/bin/env python3
"""The crest: two ochre blades on a yoke, slid on one stud in the brow and held by the six-sided boss, a big nut: the robot's last piece. Robot axes, metres."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Page, Piece, Sub, chunk, rod
from shell import go, hole, low, sink, tap
AX = 16.986                                               # height of the stud
LEAN = .28                                                # the blades lean back 0.28 for each 1 up
N = kit._unit((0, 1, LEAN)); mid = lambda z: .878-LEAN*(z-AX)
def slab(pts, d0, d1): return chunk([(x, mid(z)+d, z) for x, z in pts for d in (d0, d1)])
BLADE = [(.075,17.061),(.140,16.889),(.274,16.969),(1.294,17.854),(1.300,18.000),(1.190,18.000)]
def shrink(h):
    n = len(BLADE); E = []
    for a, b in zip(BLADE, BLADE[1:]+BLADE[:1]): m = kit.math.dist(a, b); d = ((b[0]-a[0])/m, (b[1]-a[1])/m); E.append(((a[0]-d[1]*h, a[1]+d[0]*h), d))
    out = []
    for i in range(n): (p, d), (q, e) = E[i-1], E[i]; k = d[0]*e[1]-d[1]*e[0]; t = ((q[0]-p[0])*e[1]-(q[1]-p[1])*e[0])/k; out.append((p[0]+d[0]*t, p[1]+d[1]*t))
    return out
INN = shrink(.016); D, T = .045, .008                     # half the blade's depth, the skins' thickness
walls = [slab([a, b, d, c], -(D-T-.0002), D-T-.0002) for a, b, c, d in zip(BLADE, BLADE[1:]+BLADE[:1], INN, INN[1:]+INN[:1])]
def across(x, w=.014):
    """A rib square across the blade at x on its middle line."""
    lo = lambda q: 16.969+(q-.274)*.86765; hi = lambda q: 17.061+(q-.075)*.84215; a, b = x+.075, x-.075
    return slab([(a-w, lo(a-w)+.002), (a+w, lo(a+w)+.002), (b+w, hi(b+w)-.002), (b-w, hi(b-w)-.002)], -(D-T-.0002), D-T-.0002)
pt = lambda x: (x, 17.056+(x-.200)*.853)
BOSS = [pt(x) for x in (.44, .66, .88, 1.10)]; ROOT = [(.205, 17.018), (.260, 17.066)]
P = lambda q, d: (q[0], mid(q[1])+d, q[1]); Yp = (0, 1, 0); Ym = (0, -1, 0)
A = lambda d: go((0, .878, AX), N, d); B = tuple(-c for c in N); nd = lambda d: tuple(c*d for c in N)      # along the stud: square to the blades, so the nut lies flat on them
UP = kit._cross((1, 0, 0), N)
def nut(a, b, r=.147): return kit.loft(*[[tuple(c+r*(kit.math.cos(t)*u+kit.math.sin(t)*x) for c, u, x in zip(A(d), UP, (1, 0, 0))) for t in [k*kit.math.pi/3 for k in range(6)]] for d in (a, b)])      # a point of the six up, as in the picture
# Clip the two bevels and the fold to the blade, including the slanted end.
def section(offset, height):
    pts = []
    for a,b in zip(BLADE,BLADE[1:]+BLADE[:1]):
        def dist(q): return q[1]-17.055-.853*(q[0]-.2)-offset
        da, db = dist(a),dist(b)
        if da*db<0:
            x,z = (v+(w-v)*da/(da-db) for v,w in zip(a,b))
            # The boss bears on a flat land at the root.
            if x < .145:
                x = .145
                z = 17.055+.853*(x-.2)+offset
            pts.append(P((x,z),D+height))
    assert len(pts)==2
    return pts
fold = [section(u,h) for u,h in ((-.120,-.002),(-.086,.005),(.016,.017),(.085,.006),(.101,-.001))]
front = [slab(BLADE,D-T,D)]
for a,b in zip(fold,fold[1:]):
    front.append(chunk(a+b+[(x,mid(z)+D-.003,z) for x,y,z in a+b]))
seam = chunk([v for u in (.010,.022) for h in (.003,.03) for v in section(u,h)])
# Hollow saddle. The aft bevel follows the bowl, the forward rim backs the yoke.
seat = []
for sign in (-1,1):
    for a,b in zip([(0,16.880),(.112,16.880),(.112,17.041)],[(.112,16.880),(.112,17.041),(0,17.085)]):
        seat.append(chunk([(sign*(x*k),y,z2) for x,z in (a,b) for k in (1,.89)
                           for z2 in (AX+(z-AX)*k,)
                           for y in (.790-.342*(z2-16.84),mid(z2)-.070 if z2>16.90 else mid(z2)-.022)]))
pieces = [
 Piece("HD-401", "Blade core", "core", walls+[across(x) for x in (.55, .77, .99)], "Gives the blade its depth", "Between the two skins", "The front skin's bosses", way=[(0, -.15, 0)], cut=[rod(P(q, .10), Ym, .2, .010) for q in ROOT], mirror="x", mat="ochre", made="steel plate 16 and 14 mm, welded"),
 Piece("HD-402", "Front skin", "core", front+[rod(P(q, D-T+.001), Ym, 2*(D-T)-.002, .015, m=14) for q in BOSS], "The side you see", "Four screws from behind", "Lies on its face", way=[(0, .15, 0)],
       cut=[seam]+[c for q in ROOT for c in hole(P(q, D), Yp, 12, .1)]+[rod(P(q, -.06), Yp, .085, .004) for q in BOSS], mirror="x", carry="two-hand", mat="ochre", made="steel plate 8 mm with longitudinal rib and welded bosses"),
 Piece("HD-403", "Rear skin", "skin", [slab(BLADE, -D, -(D-T))], "Shuts the blade", "The same four screws", "Lies on the core", way=[(0, -.20, 0)], cut=[c for q in BOSS for c in hole(P(q, -D), Ym, 8, .02)]+[rod(P(q, .1), Ym, .2, .0066) for q in ROOT], mirror="x", carry="two-hand", mat="ochre", made="steel plate 8 mm"),
 *[Piece(f"L-08050@{j}", "Cap screw M8 x 50, low head", "skin", low(P(q, -D), Ym, 8, 50), "Pulls both skins onto the core", "Thread in the front skin's boss", "Its thread", way=[(0, -.12, 0)], mirror="x", carry="pocket", tool="driver", mat="dark", label=j == 0) for j, q in enumerate(BOSS)],
 Piece("HD-412", "Yoke", "yoke", seat+[rod(A(-.100), N, .142, .055, .0245, m=24)]+[chunk([(s*x, mid(z)+d, z) for x, z in [(.040, 16.955), (.200, 16.945), (.385, 17.060), (.355, 17.170), (.230, 17.150), (.040, 17.070)] for d in (-D-.0002, -D-.026)]) for s in (1, -1)], "Joins the two blades and sits on the stud", "The big nut", "The stud", way=[(0, -.20, 0)],
       cut=[rod(A(-.3), N, .5, .0245)]+[rod(P((s*q[0], q[1]), .05), Ym, .2, .006) for s in (1, -1) for q in ROOT], carry="two-hand", mat="dark", made="forged steel"),
 *[Piece(f"L-12100@{j}", "Cap screw M12 x 100, low head", "yoke", low(P(q, D), Yp, 12, 100), "Holds the blade on the yoke", "Thread in the yoke", "Its thread", way=[(0, .16, 0)], mirror="x", carry="pocket", tool="torque wrench", mat="dark", label=j == 0) for j, q in enumerate(ROOT)],
 Piece("HD-413", "Crest nut", "nut", [nut(.0455, .1275)], "Holds the crest: the robot's last piece", "Thread, M48", "Its thread", way=[nd(.30)], cut=[rod(A(-.05), N, .155, .024, m=20)], carry="two-hand", tool="hands, then the wheel wrench", mat="ochre", made="forged steel")]
pages = [Page("core", "Blade core", "lay in", "bench", "Lay the cores into the front skins.", "A blade has depth", waits=[]), Page("skin", "Rear skin", "bolts", "bench", "Shut the blades.", "Two blades"),
         Page("yoke", "Yoke", "torque", "bench", "Join the blades.", "A crest 2.6 metres wide"), Page("nut", "The last nut", "wind", "rope", "Turn the crest nut home.", "The robot is finished")]
pages.insert(4, Page("fly", "Crest on", "crane", "rope", "Lower the crest onto its stud.", "It slides on and stops against the brow", kind="move"))
whole = [q for p in pieces if p.page in ("core", "skin", "yoke") for q in p.placed]
import bowl
SUB = Sub("crest", "Crest", (401, 449), [-1.31, 1.31, .55, 1.11, 16.80, 18.02], pages, pieces, fixed=[s for p in bowl.pieces if p.pn in ("HD-221", "HD-231") for s in p.add], view=(-28, 14), loads=[("the crest", "fly", whole, [nd(.35)])], borne={"HD-401", "HD-402", "HD-412"})
if __name__ == "__main__": kit.main(SUB)
