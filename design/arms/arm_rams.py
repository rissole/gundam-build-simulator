#!/usr/bin/env python3
"""The arm's rams over their range: length, lever and room.

    python3 design/arms/arm_rams.py

Shoulder: three motors from the chest's C-bridge to lugs on the arm bone, above the roll ring.
Elbow: from the upper arm to the link between the two axles. Wrist: two, one behind and one on the outer side.
For the wrist, its ball is 0, 0, 0; t runs down the arm, e out, f forward. A ring in the forearm carries both rams, so twist
doesn't matter here. Straight centre lines with a radius; no eyes, hoses or strength.
"""
import math
from arm_reach import R, SPREAD, AHEAD, add, dot, cross, turn
TOP, NECK, BODY = -1.25, .24, .62                                             # upper ends above the ball, the bare neck's radius, body's share of the shortest length
def line_gap(a, b, p, q, n=24):
    """Shortest distance between two straight pieces, sampled."""
    P = [tuple(x+(y-x)*i/n for x, y in zip(a, b)) for i in range(n+1)]; Q = [tuple(x+(y-x)*i/n for x, y in zip(p, q)) for i in range(n+1)]
    return min(math.dist(x, y) for x in P for y in Q)
def study(ear, thick, top, neck=NECK):
    poses = [(a, b) for a in range(-45, 46, 9) for b in range(-45, 46, 9)]; out = []
    dirs = [(0, 0, -1), (0, 1, 0)]; T = [(TOP, top*d[1], top*d[2]) for d in dirs]; rams = []
    for flex, side in poses:
        # side: about the forward axis f; flex: about the axle e
        q = [turn(turn((0, ear*d[1], ear*d[2]), (0, 0, 1), side), (0, 1, 0), flex) for d in dirs]; ax = [turn((0, 1, 0), (0, 0, 1), 0), (0, 0, 1)]
        L = [math.dist(a, b) for a, b in zip(T, q)]; u = [tuple((y-x)/l for x, y in zip(a, b)) for a, b, l in zip(T, q, L)]
        lever = [math.sqrt(dot(cross(p, v), cross(p, v))) for p, v in zip(q, u)]; rams.append((L, u, q, lever))
    lo, hi = min(l for r in rams for l in r[0]), max(l for r in rams for l in r[0]); body = lo*BODY; room = 9; pair = 9
    for L, u, q, lever in rams:
        for k in (0, 1):
            m = add(T[k], u[k], body)
            room = min(room, line_gap(T[k], m, (-.78, 0, 0), (-.05, 0, 0))-neck-thick/2, line_gap(m, q[k], (-.78, 0, 0), (-.05, 0, 0))-neck-thick*.27)
        pair = min(pair, line_gap(T[0], add(T[0], u[0], body), T[1], add(T[1], u[1], body))-thick)
    return dict(short=lo, long=hi, stroke=hi-lo, spare=lo-(hi-lo), lever=min(min(r[3]) for r in rams), rest=ear, neck=room, pair=pair, wide=2*(ear+.07))
def shoulder():
    """Do all three motors work everywhere? Their pushes must stay independent: the determinant may not reach 0 or change sign."""
    def frame(sp, fo, tw):
        a = R(sp); u, e, f = (turn(v, (1, 0, 0), fo) for v in ((math.sin(a), 0, -math.cos(a)), (math.cos(a), 0, math.sin(a)), (0, 1, 0))); return u, turn(e, u, tw), turn(f, u, tw)
    def at(F, t, r, g): return tuple(t*F[0][i]+r*math.cos(R(g))*F[1][i]+r*math.sin(R(g))*F[2][i] for i in range(3))
    top = [at(frame(15, 0, 0), .64, .46, g) for g in (100, 180, 260)]; L, det, lev = [], [], [[], [], []]
    for sp in (15, 18.5, 22, 26, 30):
        for fo in (-10, -5, 0, 5, 10):
            for tw in (-5, 0, 5):
                if math.hypot(sp-15, fo) > 15: continue
                F = frame(sp, fo, tw); J = []
                for a, g in zip(top, (145, 225, 305)): b = at(F, 1.5, .34, g); d = add(b, a, -1); n = math.sqrt(dot(d, d)); L.append(n); J.append(cross(b, tuple(v/n for v in d)))
                det.append(dot(J[0], cross(J[1], J[2])))
                for k, ax in enumerate((F[2], F[1], F[0])): lev[k].append(max(abs(dot(j, ax)) for j in J))
    print(f"shoulder motors: {min(L):.2f} to {max(L):.2f} long, determinant {min(det):.3f} to {max(det):.3f}; least lever out {min(lev[0]):.2f}, forward {min(lev[1]):.2f}, twist {min(lev[2]):.2f}")
def elbow(top=(1.86, -.44), ear=(3.02, -.68)):
    """Points are (down the arm, forward). The ear rides on the link, which turns half the bend about the first axle."""
    ax = (3-SPREAD/2, AHEAD); out = []
    for half in range(0, 71, 5):
        c, s = math.cos(R(half)), math.sin(R(half)); t, f = ear[0]-ax[0], ear[1]-ax[1]; q = (ax[0]+t*c-f*s, ax[1]+t*s+f*c); d = (q[0]-top[0], q[1]-top[1]); n = math.hypot(*d); out.append((n, abs(d[0]*(ax[1]-top[1])-d[1]*(ax[0]-top[0]))/n))
    lo, hi = min(o[0] for o in out), max(o[0] for o in out); print(f"elbow rams from t{top[0]}: {lo:.2f} to {hi:.2f} long, {2*lo-hi:.2f} left over for piston and ends; lever {min(o[1] for o in out):.2f} to {max(o[1] for o in out):.2f}")
if __name__ == "__main__":
    shoulder(); elbow(); elbow((1.66, -.44))
    print("upper end, ears out, thick, upper ends out, neck thick | shortest, longest, left over for piston and ends | push against 0.19 rams with ears 0.50 out | room to the neck, between the rams | boot across")
    base = study(.50, .19, .44)["lever"]*.19**2
    for name, TOP, ear, thick, top, neck in (("first drawn", -1.25, .50, .19, .44, .24), ("look B", -1.45, .50, .24, .46, .24), ("looks A and C", -1.25, .36, .24, .44, .18), ("slimmest boot", -1.25, .33, .24, .44, .16)):
        s = study(ear, thick, top, neck); print(f"{name:14} t{5.6+TOP:.2f} {ear:.2f} {thick:.2f} {top:.2f} {2*neck:.2f} | {s['short']:.2f} {s['long']:.2f} {s['spare']:.2f} | {s['lever']*thick**2/base:.2f} | {s['neck']:.2f} {s['pair']:.2f} | {s['wide']:.2f}")
