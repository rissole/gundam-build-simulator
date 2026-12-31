"""Core dock and the power that runs from it. Built on the lift, inside the finished skeleton. See dock.md.
    python3 design/torso/chest/parts/dock.py [draw]     also slides the settled core in, turns the shutter and drops the bench-built units into place"""
import math, sys
import kit
from kit import Page, Piece, Placed, Shape, Sub, _Wall, bar, box, meet, rod
import base, skeleton
HEAD = {6: 4.5, 8: 6, 10: 7.5, 12: 9, 16: 12, 20: 15}
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); BK, DN = (0, -1, 0), (0, 0, -1)
CZ = 11.95                                                    # the core's axis: X0, Z11.95, along Y
def screw(o, d, n, m): e = kit._unit(d); return [rod(o, d, n/1000, m/2000), rod([a-m/1000*b for a, b in zip(o, e)], d, m/1000, HEAD[m]/1000)]
def hole(o, d, n, m, back=0): e = kit._unit(d); return [rod([a-.001*b for a, b in zip(o, e)], d, n/1000+.003, m/2000+.0003)]+([rod([a-back*b for a, b in zip(o, e)], d, back, HEAD[m]/1000+.0008)] if back else [])
def pol(r, a, y=0): t = math.radians(a); return (r*math.cos(t), y, CZ+r*math.sin(t))
def arc(r0, r1, a0, a1, y0, y1, zc=9, xc=9):
    """Ring sector round the core's axis from angle a0 to a1 (0 is the robot's right, 90 is up), cut flat at zc above and below and xc beside."""
    A0, A1 = math.radians(a0), math.radians(a1); w = A1-A0
    def depth(p):
        x, z = p[0], p[2]-CZ; r = math.hypot(x, z); u, v = -math.sin(A0)*x+math.cos(A0)*z, math.sin(A1)*x-math.cos(A1)*z
        return min(r-r0, r1-r, p[1]-y0, y1-p[1], zc-abs(z), xc-abs(x), min(u, v) if w <= math.pi+1e-9 else max(u, v))
    n = max(2, round((a1-a0)/6)); T = [A0+w*i/n for i in range(n+1)]
    def pt(r, t, y): k = min(1, zc/max(1e-9, r*abs(math.sin(t))), xc/max(1e-9, r*abs(math.cos(t)))); return (r*k*math.cos(t), y, CZ+r*k*math.sin(t))
    fs = [[pt(r0, T[0], y0), pt(r1, T[0], y0), pt(r1, T[0], y1), pt(r0, T[0], y1)], [pt(r0, T[-1], y0), pt(r1, T[-1], y0), pt(r1, T[-1], y1), pt(r0, T[-1], y1)]]
    for a, b in zip(T, T[1:]):
        fs += [("soft", [pt(r, a, y0), pt(r, b, y0), pt(r, b, y1), pt(r, a, y1)]) for r in (r0, r1)]+[("soft", [pt(r0, a, y), pt(r1, a, y), pt(r1, b, y), pt(r0, b, y)]) for y in (y0, y1)]
    P = [p for f in fs for p in (f[1] if f[0] == "soft" else f)]; s = [min(q[i] for q in P)-.002 for i in range(3)], [max(q[i] for q in P)+.002 for i in range(3)]
    return Shape(*s, depth, fs)
def rb(a, r0, r1, t0, t1, y0, y1):
    """Bar along Y on the ray at angle a: from r0 to r1 outward, t0 to t1 sideways."""
    t = math.radians(a); c = lambda y: ((r0+r1)/2*math.cos(t)-(t0+t1)/2*math.sin(t), y, CZ+(r0+r1)/2*math.sin(t)+(t0+t1)/2*math.cos(t))
    return bar(c(y0), c(y1), t1-t0, r1-r0, up=(math.cos(t), 0, math.sin(t)))
def ray(r, a, y, t=0): u = math.radians(a); return (r*math.cos(u)-t*math.sin(u), y, CZ+r*math.sin(u)+t*math.cos(u))
def out(a, s=1): u = math.radians(a); return (s*math.cos(u), 0, s*math.sin(u))
def line(pts, r): return [rod(a, [q-p for p, q in zip(a, b)], math.dist(a, b), r, m=8) for a, b in zip(pts, pts[1:])]+[kit.ball(p, r, n=4) for p in pts[1:-1]]
P = []
def add(*a, **k): p = Piece(*a, **{"carry": "pocket", **k}); P.append(p); return p
def also(p, *spots):
    for off, flip in spots: p.placed.append(Placed(p, off, flip))
    return p
W, BR = "torque wrench", [(0, -.35, 0)]
A = (0, 1.0, 0); FR = (A, (0, 0, 0)); LOW, DIAG = (-135, -45), (-135, -45, 45, 135)     # front frame first, rear second; the rails' two angles; all four corners

# --- frames: shoes, cradles, bows ------------------------------------------------------------------------------------
add("CH-151", "Shoe", "shoes", [box(.30, .46, -.60, -.44, 11.40, 11.43), box(.305, .455, -.572, -.552, 11.43, 11.53), box(.305, .455, -.488, -.468, 11.43, 11.53)], "Foot of the dock; a frame stands between its two ears", "one screw into the flange, head sunk", "own weight", way=[(0, -.5, .1), (0, 0, .1)], at=FR, mirror="x", carry="hand", mat="dark", apart=(.12, 0, -.35),
    cut=[*hole((.38, -.52, 11.41), DN, 30, 20, .03), rod((.38, -.62, 11.49), Y, .2, .0101), *[c for x in (.437, .323) for c in hole((x, -.575, 11.505), Y, 30, 8)]])
add("H-20060@shoe", "M20 × 60 screw", "shoes", screw((.38, -.52, 11.41), DN, 60, 20), "Holds a shoe on the flange", "thread in the flange", "thread", way=[(0, 0, .15)], at=FR, mirror="x", tool=W, mat="yellow", apart=(.12, 0, -.20))
RS = [(a, y) for a in LOW for y in (-.538, -.502)]                                      # rail screws in the rear frame
RODS = [(s*.4975, z) for s in (1, -1) for z in (11.817, 12.083)]
rodcut = [rod((x, -1.10, z), Y, 1.8, .0125) for x, z in RODS]
JK = [rod((s*.455, -.551, CZ), Y, .062, .0080) for s in (1, -1)]
frame = lambda s: [arc(.4275, .55, *sorted((s*0, s*33)), -.55, -.49, .50, .555), arc(.495, .55, *sorted((s*33, s*57)), -.55, -.49, .50, .555), arc(.4275, .55, *sorted((s*57, s*123)), -.55, -.49, .50, .555), arc(.495, .55, *sorted((s*123, s*147)), -.55, -.49, .50, .555), arc(.4275, .55, *sorted((s*147, s*180)), -.55, -.49, .50, .555)]
armcut = [c for a in DIAG for t in (-.0145, .0145) for c in hole(ray(.523, a, -.44, t), BK, 80, 12)]                                # arms' screws, 1 m behind their place at the front frame
postcut = rod((0, -.511, 11.487), Y, .03, .006)
def pocket(s): return [*hole((s*.505, -.52, 11.97), DN, 50, 16), box(*sorted((s*.492, s*.57)), -.54, -.50, 11.97, 12.06)]
add("CH-152", "Cradle", "cradles", frame(-1)+[box(*sorted((s*.335, s*.425)), -.55, -.49, 11.435, 11.575) for s in (1, -1)], "Lower half of a frame: carries the core's rails", "a pin through both ears of each shoe", "stands between the ears", way=[(0, -.6, .12), (0, 0, .12)], at=FR, carry="crane", tool="crane", apart=(0, 0, -.05),
    cut=[rod((s*.38, -.62, 11.49), Y, .2, .0101) for s in (1, -1)]+JK+rodcut+armcut+[postcut]+[c for a, y in RS for c in hole(ray(.49, a, y), out(a), 40, 10)]+[rod(ray(.49, a, -.52), out(a), .03, .0062) for a in LOW]+[c for s in (1, -1) for c in pocket(s)]+hole((-.4625, -.556, 11.69), Y, 20, 8))
add("D-20110", "Ø20 × 110 pin", "cradles", [rod((.38, -.575, 11.49), Y, .11, .010)], "Pins a cradle in its shoe", "tapped through a tight hole", "tight in its hole", way=[(0, -.2, 0)], at=FR, mirror="x", tool="mallet", mat="yellow", apart=(.12, -.22, -.17))
add("CH-153", "Bow", "bows", frame(1), "Upper half of a frame; closes it to a hoop", "two keys along the joint, two screws down", "lies on the cradle's flat ends", way=[(0, -.6, 0)], at=FR, carry="two-hand", apart=(0, 0, .30), cut=JK+rodcut+armcut+[c for s in (1, -1) for c in pocket(s)])
add("D-16060", "Ø16 × 60 pin", "bows", [rod((.455, -.55, CZ), Y, .06, .008)], "Lies half in each half, so they can't slip apart", "tapped in along the joint", "tight in its hole", way=[(0, -.2, 0)], at=FR, mirror="x", tool="mallet", mat="steel", apart=(.12, -.15, .12))
add("H-16050@bow", "M16 × 50 screw", "bows", screw((.505, -.52, 11.97), DN, 50, 16), "Pulls the two halves together", "thread in the cradle", "thread", way=[(.1, 0, .05), (0, 0, .05)], at=FR, mirror="x", tool=W, mat="yellow", apart=(.25, 0, .16))
# --- tie rods ----------------------------------------------------------------------------------------------------------
rods4 = lambda y: [(0, y, 0), (0, y, .266)]
add("CH-154", "Tie rod", "rods", [rod((.4975, -1.06, 11.817), Y, 1.60, .012)], "One of four long bolts that string the dock together", "a nut at each end", "rests in the frames' holes", way=[(0, -1.7, 0)], at=rods4(0), mirror="x", carry="two-hand", mat="steel", made="steel, M24 at both ends", apart=(.42, -.10, 0))
add("CH-155", "Long tube", "rods", [rod((.4975, -.49, 11.817), Y, .94, .020, .0126)], "Holds the two frames exactly apart", "squeezed between the frames", "on its rod", way=[(-.05, 0, 0)], at=rods4(0), mirror="x", carry="hand", apart=(.26, 0, 0))
P.insert(-1, P.pop())                                         # the tube is held up first, then the rod goes through
add("CH-156", "Short tube", "tubes", [rod((.4975, -.95, 11.817), Y, .40, .020, .0126)], "Holds the rear ring off the frame", "squeezed between frame and ring", "on its rod", way=[(0, -.6, 0)], at=rods4(0), mirror="x", carry="hand", apart=(.26, 0, 0))
nut = lambda y, d: [rod((.4975, y, 11.817), d, .019, .0205, .0122, m=6)]; wash = lambda y, d: [rod((.4975, y, 11.817), d, .004, .022, .0123)]
add("W-24@front", "M24 washer", "rods", wash(.51, Y), "Spreads the nut's load", "under the nut", "on the rod", way=[(0, .1, 0)], at=rods4(0), mirror="x", mat="steel", apart=(.42, .10, 0))
add("N-24@front", "M24 nut", "rods", nut(.514, Y), "Front end of a tie rod", "thread", "thread", way=[(0, .1, 0)], at=rods4(0), mirror="x", tool=W, mat="yellow", apart=(.42, .16, 0))
# --- rear ring, built on the bench ---------------------------------------------------------------------------------------
R0, R1 = -1.03, -.95; MID = -.99
LAPS = [(a+t) for a in DIAG for t in (-2.5, 2.5)]
BUMP = [(q+t) for q in (0, 90, 180, 270) for t in (-25, 25)]
seal = lambda q, g=0: arc(.462-g, .468+g, q-29-g*50, q+29+g*50, R0-.003, R0+.006+g)
SERV = [(s*.52, 12.18+z) for s in (1, -1) for z in (-.036, .036)]
ringcut = [c for a in LAPS for c in hole(pol(.523, a, -1.02), Y, 60, 10, .02)]+[rod(pol(.443, a, R0-.01), Y, .025, .0121) for a in BUMP]+[seal(q, .0003) for q in (0, 90, 180, 270)]+[rod(pol(.445, q, R0-.01), Y, .1, .0151) for q in (0, 90, 180, 270)]+rodcut
ringcut += [c for a in DIAG for y in (-1.008, -.972) for c in hole(ray(.49, a, y), out(a), 40, 10)]+[rod(ray(.49, a, MID), out(a), .03, .0062) for a in DIAG]+[c for x, z in SERV for v in (z, 2*CZ-z) for c in hole((x, R0-.01, v), Y, 40, 8)]+[bar(ray(.480, a, MID), ray(.4952, a, MID), .0904, .0804, up=Y) for a in DIAG]      # the service holes are in the lower pads too, and all four corners have a flat for a rail chair: both sides are one part
def seg(q, zc, lap): return [arc(.425, .55, q-33, q+33, R0, R1, zc, .555)]+[arc(.495, .55, *sorted((q+s*33, q+s*40)), R0, R1, zc, .555) for s in (1, -1)]+[arc(.495, .55, *sorted((q+s*40, q+s*50)), *lap, zc, .555) for s in (1, -1)]
side = lambda q: ([arc(.425, .55, -33, 33, R0, R1, .50, .555)]+[arc(.495, .55, *sorted((s*33, s*40)), R0, R1, .50, .555) for s in (1, -1)]+[arc(.495, .55, *sorted((s*40, s*50)), MID, R1, .50, .555) for s in (1, -1)]+[box(.485, .545, R0-.008, R0, *sorted((CZ+s*.184, CZ+s*.276))) for s in (1, -1)])
sym = dict(way=[(0, -.35, 0)], carry="two-hand")
add("CH-157", "Ring side", "ring", side(0), "Side quarter of the ring the core's flange lands on", "laps over its neighbours, two screws a corner", "lies on the bench", mirror="x", apart=(.30, -.55, 0), cut=ringcut, **sym)
add("CH-158", "Ring end", "ring", seg(90, .50, (R0, MID)), "Top and bottom quarter: flat outside, to clear floor and flange", "laps over the side quarters", "lies on the side quarters' laps", at=((0, 0, 0),), apart=(0, -.55, .12), cut=ringcut, **sym)
also(P[-1], ((0, 0, 2*CZ), (1, 1, -1)))
add("H-10060@lap", "M10 × 60 screw", "ring", [s for s in screw(pol(.523, LAPS[4], -1.02), Y, 60, 10)], "Joins two quarters, head sunk", "thread in the side quarter", "thread", way=BR, tool=W, mat="yellow", apart=(.17, -.85, .10))
p0 = pol(.523, LAPS[4]); d5 = pol(.523, LAPS[5]); P[-1].placed = [Placed(P[-1], (0, 0, 0) if z > 0 else (0, 0, 2*CZ), (x, 1, z)) for x in (1, -1) for z in (1, -1)]
q = add("H-10060@lap2", "M10 × 60 screw", "ring", screw(pol(.523, LAPS[5], -1.02), Y, 60, 10), "Joins two quarters, head sunk", "thread in the side quarter", "thread", way=BR, tool=W, mat="yellow", apart=(.17, -.85, .10), label=False)
q.placed = [Placed(q, (0, 0, 0) if z > 0 else (0, 0, 2*CZ), (x, 1, z)) for x in (1, -1) for z in (1, -1)]
def ringset(pn, name, page, f, spots, *a, **k):
    """The same part at several angles round the ring: the kit can't turn a piece, so each angle is its own entry with the same number."""
    for i, s in enumerate(spots): add(pn+(f"@{i}" if "@" not in pn and i else f"{i}" if i else ""), name, page, f(s), *a, label=not i, **{b: c(s) if callable(c) else c for b, c in k.items()})
ringset("CH-159", "Boss", "bosses", lambda q: [rod(pol(.445, q, -1.025), Y, .075, .015), rod(pol(.445, q, R1), Y, .010, .019)], (0, 90, 180, 270), "The thread one of the core's four big bolts screws into", "pressed in from the front, so the bolt pulls it tighter", "tight in its hole", cut=[rod(pol(.445, q, -1.03), Y, .1, .008) for q in (0, 90, 180, 270)], way=[(0, .2, 0)], tool="mallet", mat="brass", made="bronze, M16 inside", apart=(0, -.28, 0))
ringset("CH-160", "Bumper", "seal", lambda a: [rod(pol(.443, a, R0-.003), Y, .018, .012)], BUMP, "Takes the bump when the core lands", "pushed into its hole", "its own grip", way=[(0, -.2, 0)], mat="rubber", made="hard rubber", apart=(0, -.80, 0))
ringset("CH-161", "Edge seal", "seal", lambda q: [seal(q)], (0, 90, 180, 270), "Keeps dust out round the core's edge", "pressed into a groove, a quarter each", "its own grip", way=[(0, -.2, 0)], mat="rubber", made="rubber cord", apart=(0, -.70, 0))
add("W-24", "M24 washer", "hang", wash(R0, BK), "Spreads the nut's load", "under the nut", "on the rod", way=[(0, -.1, 0)], at=rods4(0), mirror="x", mat="steel", apart=(.42, -.62, 0), label=False)
add("N-24", "M24 nut", "hang", nut(R0-.004, BK), "Pulls ring, tubes and frames into one stiff cage", "thread", "thread", way=[(0, -.1, 0)], at=rods4(0), mirror="x", tool=W, mat="yellow", apart=(.42, -.70, 0), label=False)
# --- rails -----------------------------------------------------------------------------------------------------------------
YR = (-1.10, .55); LS = (-1.06, -.70, -.275, .15, .51)
chairs = [(a, y) for a in LOW for y in (.48, -.52, MID)]
def chair(a, y):
    # A flat rail seat and a cylindrical underside concentric with the cradle.
    flat = bar(ray(.475, a, y), ray(.495, a, y), .09, .06, up=Y)
    profile = [(.475, -.045), (.475, .045)]
    for t in (.045, .03, .015, 0, -.015, -.03, -.045):
        profile.append((math.sqrt(.495**2-t*t), t))
    ends = [[ray(r, a, y+d, t) for r, t in profile] for d in (-.03, .03)]
    u, v = ends
    faces = ends + [[u[i-1], u[i], v[i], v[i-1]] for i in range(len(u))]
    return kit._hull(u+v, lambda p: min(flat.depth(p), .495-math.hypot(p[0], p[2]-CZ)), faces)

ringset("CH-162", "Rail chair", "chairs", lambda s: [chair(*s), rod(ray(.494, *s), out(s[0]), .016, .006)], chairs, "The seat a rail lies on; its holes are wide, so the rail can still shift 2 mm", "a peg in the frame, then the rail's screws", "its peg", way=lambda s: [out(s[0], -.09)], mat="steel", apart=(0, 0, .08), cut=[rod(ray(.47, a, y+d), out(a), .03, .007) for a, y in chairs for d in (-.018, .018)])
for a, w, nm, b, l, s, ap in ((-135, .04, "Narrow", "CH-163", "CH-165", "CH-167", (-.10, -1.5, .02)), (-45, .06, "Wide", "CH-164", "CH-166", "CH-168", (.10, -1.5, .02))):
    h = w/2; ls = [ray(.469, a, y, t*(h+.010)) for y in LS for t in (1, -1)]; rs = [(a, y+d) for y in (.48, -.52, MID) for d in (-.018, .018)]
    sc = [c for o in ls for c in hole(o, out(a, -1), 40, 6, .01)]; up = lambda z: tuple(ap[i]+(0, 0, z)[i] for i in range(3)); way = [(0, -1.75, 0)]
    add(b, nm+" rail", "rails", [rb(a, .4555, .475, -h-.016, h+.016, *YR), *[rb(a, .432, .4555, *sorted((t*(h+.004), t*(h+.016))), *YR) for t in (1, -1)]], f"The groove the core's {w*1000:.0f} mm key runs in", "six screws from inside the groove", "lies in its three chairs", way=way, carry="two-hand", made="ground steel", apart=ap,
        cut=sc+[c for q, y in rs for c in hole(ray(.4655, q, y), out(q), 60, 10, .012)]+hole(ray(.4655, a, -1.10), Y, 16, 6))
    add(l, nm+" lip", "rails", [rb(a, .424, .432, .014, h+.016, *YR)], "Hooks over the key, so the core can't lift or tip", "five screws from the back of the rail", "clamped on the bench", way=way, carry="hand", mat="steel", made="hardened steel", apart=up(.12), cut=sc)
    P[-1].placed.append(Placed(P[-1], (0, -.55, 0), (1, 1, 1))); P[-1].placed.pop()
    add(l+"@2", nm+" lip", "rails", [rb(a, .424, .432, -h-.016, -.014, *YR)], "Hooks over the key, so the core can't lift or tip", "five screws from the back of the rail", "clamped on the bench", way=way, carry="hand", mat="steel", made="hardened steel", apart=up(.12), cut=sc, label=False)
    ringset("H-06040"+("" if a == -45 else "@n"), "M6 × 40 screw", "lips", lambda o: screw(o, out(a, -1), 40, 6), ls, "Holds a lip on its rail", "thread in the lip", "thread", way=[out(a, .10)], tool=W, mat="yellow", apart=up(-.14))
    ringset("H-10060"+("@w" if a == -45 else "@v"), "M10 × 60 screw", "railin", lambda s: screw(ray(.4655, *s), out(a), 60, 10), rs, "Holds a rail in its chair; loose until the gauge has been through", "thread in the frame", "thread", way=[out(a, -.12)], tool=W, mat="yellow", apart=(0, 0, .22))
    add(s, nm+" strip", "strips", [rb(a, .450, .4555, -h-.003, h+.003, *YR)], "Slippery floor of the groove; the part that wears, so it slides out", "slid in over the rail's screws; a stop at the end", "in the groove", way=[(0, -1.7, 0)], carry="hand", mat="brass", made="bronze with graphite plugs", apart=up(-.45))
    add("CH-169"+("" if a == -45 else "@n"), "Strip stop", "strips", [rb(a, .4505, .474, -.015, .015, -1.104, -1.10)], "Keeps a strip in", "one screw", "held by hand, then the screw", way=[(0, -.1, 0)], mat="steel", apart=up(-.45)[:1]+(-1.75,)+up(-.45)[2:], cut=hole(ray(.4655, a, -1.104), Y, 5, 6), label=a == -45)
    add("H-06016@s"+("" if a == -45 else "n"), "M6 × 16 screw", "strips", screw(ray(.4655, a, -1.104), Y, 16, 6), "Holds a strip stop", "thread in the rail", "thread", way=[(0, -.1, 0)], tool=W, mat="yellow", apart=up(-.45)[:1]+(-1.85,)+up(-.45)[2:], label=False)
# --- nose socket ---------------------------------------------------------------------------------------------------------------
ringset("CH-170", "Nose arm", "arms", lambda a: [rb(a, .498, .548, -.027, .027, .51, .58), rb(a, .142, .548, -.027, .027, .58, .62)], DIAG, "Reaches in from the front frame to hold the nose socket", "two long screws into the frame, one into the socket", "held by hand until a screw bites", way=lambda a: [out(a, .02)], carry="hand", apart=(0, .30, 0),
    cut=[c for a in DIAG for t in (-.0145, .0145) for c in hole(ray(.523, a, .56, t), BK, 80, 12, .07)]+[c for a in DIAG for c in hole(pol(.165, a, .635), BK, 50, 12)]+[c for s in (1, -1) for z in (11.735, 2*CZ-11.735) for c in hole((s*.215, .63, z), BK, 40, 10)])      # all four arms have the thread, so they are one part
ringset("H-12080", "M12 × 80 screw", "arms", lambda s: screw(ray(.523, s[0], .56, s[1]), BK, 80, 12), [(a, t) for a in DIAG for t in (-.0145, .0145)], "Holds an arm on the front frame; head deep in the arm", "thread in the frame", "thread", way=[(0, .14, 0)], tool=W, mat="yellow", apart=(0, .48, 0))
KEYWAY = box(.08, .1155, .57, .69, CZ-.034, CZ+.034); SLOT = box(-.074, .074, .6885, .73, 11.79, 11.920)
nose = lambda t: (0, .75+t, 0)
add("CH-171", "Nose hub", "hub", [rod((0, .58, CZ), Y, .125, .14, .105), rod((0, .62, CZ), Y, .015, .19, .105)], "The socket the core's nose goes into; a groove on one side takes its key", "one screw into each arm", "slides over the sleeve", way=[(0, -.3, 0)], carry="hand", mat="dark", made="cast steel", apart=nose(-.30), cut=[KEYWAY, SLOT]+[c for a in DIAG for c in hole(pol(.165, a, .635), BK, 50, 12)]+[c for a in DIAG for c in hole(pol(.123, a, .711), BK, 25, 8)])
P[-1].page = "cam"
ringset("C-12050@hub", "M12 × 50 screw", "hub", lambda a: screw(pol(.165, a, .635), BK, 50, 12), DIAG, "Holds the hub; loose until the gauge has been through", "thread in the arm", "thread", way=[(0, .2, 0)], tool=W, mat="yellow", apart=nose(-.18))
add("CH-172", "Nose ring", "cam", [arc(.0955, .1045, 20, 340, .58, .595)], "Leads the nose in; its mouth is a cone", "pressed into the hub", "tight in the hub", way=[(0, -.2, 0)], tool="mallet", mat="brass", made="bronze", apart=nose(-.42))
TURN = 22.5; REST = .602
cam = lambda t: (.065*t, TURN*min(1, t/.55))                                          # how far in, how far round: it turns on the first 36 mm, then goes straight
PINS = (90, 180, 270)
camslot = [rod(pol(.090, a+cam(t/16)[1], REST+cam(t/16)[0]), out(a+cam(t/16)[1]), .02, .0044, m=8) for a in PINS for t in range(17)]
add("CH-173", "Cam sleeve", "cam", [rod((0, .595, CZ), Y, .11, .105, .095)], "Three slanting slots make the shutter turn as it goes in", "caught between nose ring and contact block", "slides into the hub", way=[(0, -.25, 0)], mat="steel", made="hardened steel", apart=nose(.14), cut=[KEYWAY, SLOT]+camslot+[rod(pol(.090, a+cam(t/120)[1], REST+cam(t/120)[0]), out(a+cam(t/120)[1]), .02, .0044, m=8) for a in PINS for t in range(0, 66, 3)])
pinhole = [pol(.055, 45+90*i-TURN) for i in range(4)]; CP = [pol(.055, a) for a in DIAG]
add("CH-174", "Shutter", "cam", [rod((0, .585, CZ), Y, .008, .093), rod((0, .593, CZ), Y, .017, .093, .084)], "Blind over the contacts until the nose pushes it in; then its four holes line up with them", "three pins in the sleeve's slots", "slides into the sleeve", way=[(0, -.25, 0)], mat="ochre", made="nylon", apart=nose(.0), cut=[rod((x, .58, z), Y, .02, .0085) for x, _, z in pinhole]+[rod(pol(.082, a, REST), out(a), .02, .0040) for a in PINS])
ringset("D-08020", "Ø8 × 20 pin", "cam", lambda a: [rod(pol(.0845, a, REST), out(a), .020, .004)], PINS, "Runs in a slot and turns the shutter", "tight in the shutter's rim, through the slot", "tight in the rim", way=lambda a: [out(a, .06)], tool="mallet", mat="yellow", apart=nose(.07))
add("CH-175", "Shutter spring", "cam", [rod((0, .593, CZ), Y, .079, .0775, .068)], "Shuts the shutter again when the core comes out", "squeezed between shutter and contact block", "in the shutter's rim", way=[(0, -.25, 0)], mat="steel", made="spring steel, cone-shaped, so it folds flat", apart=nose(.26))
add("CH-176", "Contact block", "contact", [rod((0, .672, CZ), Y, .018, .082), rod((0, .686, CZ), Y, .019, .0945, .0812), rod((0, .705, CZ), Y, .008, .135, .085)], "Holds the four contacts apart and closes the hub", "four screws into the hub", "pushed by hand against the spring", way=[(0, .2, 0)], mat="ivory", made="glass-fibre plastic", apart=nose(.44),
    cut=[SLOT]+[c for x, _, z in CP for c in (rod((x, .67, z), Y, .03, .0064), rod((x, .67, z), Y, .014, .0095))]+[c for a in DIAG for c in hole(pol(.123, a, .711), BK, 25, 8, .02)]+[c for s in (1, -1) for c in hole((s*.060, .702, 11.905), BK, 16, 6)])
ringset("CH-177", "Contact", "contact", lambda a: [rod(pol(.055, a, .630), Y, .070, .006), rod(pol(.055, a, .639), Y, .004, .009)], DIAG, "Carries the core's power; gives 20 mm", "slides in the block; a spring ring behind", "in its hole", way=[(0, -.15, 0)], mat="copper", made="copper, silver on its tip", apart=nose(.33))
ringset("CH-178", "Contact spring", "contact", lambda a: [rod(pol(.055, a, .643), Y, .041, .0088, .0066)], DIAG, "Pushes a contact against the core", "caught between block and the contact's collar", "on the contact", way=[(0, -.15, 0)], mat="steel", made="spring steel", apart=nose(.38))
add("CH-181", "Contact bar", "contact", [arc(.030, .080, -78, 78, .690, .696)], "Joins two contacts; one bar is plus, one is minus", "the contacts pass through its spring fingers", "in the block's hollow", way=[(0, .1, 0)], mirror="x", mat="copper", made="copper", apart=nose(.54), cut=[rod((x, .68, z), Y, .03, .0064) for x, _, z in CP]+[c for s in (1, -1) for c in hole((s*.060, .702, 11.905), BK, 16, 6)])
ringset("R-12", "Ø12 spring ring", "contact", lambda a: [rod(pol(.055, a, .6965), Y, .0013, .0095, .0057)], DIAG, "Stops a contact falling out", "snaps into the contact's groove", "its snap", way=[(0, .1, 0)], mat="steel", apart=nose(.60))
ringset("H-08025", "M8 × 25 screw", "cam", lambda a: screw(pol(.123, a, .711), BK, 25, 8), DIAG, "Holds the block in the hub", "thread in the hub", "thread", way=[(0, .1, 0)], tool=W, mat="yellow", apart=nose(.66))
# --- rear service faces, earth -------------------------------------------------------------------------------------------------
sv = dict(mirror="", way=[(0, -.2, 0)])
def service(s, pn, name, job, extra, mat, made, why):
    z = 12.18; c = sorted((s*.483, s*.557)); add(pn, name, "service", [box(*c, -1.148, R0-.008, z-.048, z+.048), extra], job, "two screws into the ring; its lead plugs in behind", "held by hand, then the screws", mat=mat, made=made, ready=why, apart=(s*.55, -.95, .10), cut=[c for x, zz in SERV for c in hole((x, R0-.022, zz), Y, 40, 8, .1)], **sv)
service(1, "CH-179", "Start switch", "A key-shaped knob: core power on or off", box(.512, .528, -1.16, -1.148, 12.165, 12.195), "yellow", "aluminium and nylon", "Sealed switch, 122 mm")
service(-1, "CH-180", "Status lamp", "Green when power is on and safe to leave", rod((-.52, -1.148, 12.18), BK, .012, .020), "green", "glass and aluminium", "Sealed lamp, 122 mm")
ringset("H-08040", "M8 × 40 screw", "service", lambda s: screw((s[0], R0-.022, s[1]), Y, 40, 8), SERV, "Holds switch or lamp", "thread in the ring", "thread", way=[(0, -.2, 0)], tool=W, mat="yellow", apart=(0, -1.15, .10))
E1, E2 = (-.4625, -.553, 11.69), (-.437, -.575, 11.505)
add("CH-199", "Earth strap", "service", [bar(E1, (-.4625, -.553, 11.655), .026, .006, up=Y), bar((-.4625, -.553, 11.66), (-.445, -.575, 11.55), .024, .005, up=Y), bar((-.445, -.575, 11.555), (-.437, -.575, 11.49), .024, .005, up=Y), box(-.4755, -.4495, -.556, -.55, 11.69, 11.703)], "Lets stray current run into the frame, past the greased pins", "a screw at each end", "held by hand, then the screws", way=[(0, -.15, 0)], mat="copper", made="woven copper", apart=(-.35, -.25, -.12), cut=[*hole((E1[0], -.556, E1[2]), Y, 16, 8), *hole((E2[0], -.5775, E2[2]), Y, 16, 8)])
ringset("H-08016", "M8 × 16 screw", "service", lambda o: screw(o, Y, 16, 8), [(E1[0], -.556, E1[2]), (E2[0], -.5775, E2[2])], "Holds an end of the earth strap", "thread in cradle or shoe", "thread", way=[(0, -.15, 0)], tool=W, mat="yellow", apart=(-.35, -.42, -.12))
# --- junction box ------------------------------------------------------------------------------------------------------------------
BX = lambda z: (0, .55+z, -.42); PORT = [(s*x, .672) for x in (.04, .08, .12, .16) for s in (1, -1)]+[(0, .672)]
LID = [(s*.176, .712, z) for s in (1, -1) for z in (11.54, 11.745)]; POST = (0, .51, 11.487); EARS = [(s*.215, .63, 11.735) for s in (1, -1)]; TAP = [(s*.060, .702, 11.73) for s in (1, -1)]
add("CH-189", "Box post", "box", [rod(POST, Y, .116, .012), rod((0, .49, 11.487), Y, .02, .006)], "Holds the box's lower edge off the frame", "screws into the front frame", "thread", way=[(0, .15, 0)], mat="steel", apart=(0, .20, -.30), cut=hole((0, .63, 11.487), BK, 25, 10))
add("CH-183", "Junction box", "box", [box(-.185, .185, .626, .630, 11.53, 11.755), box(-.185, .185, .630, .708, 11.53, 11.534), box(-.185, .185, .630, .708, 11.751, 11.755), box(-.185, -.181, .630, .708, 11.53, 11.755), box(.181, .185, .630, .708, 11.53, 11.755)]+[box(*sorted((s*.185, s*.235)), .626, .630, 11.715, 11.755) for s in (1, -1)]+[box(-.018, .018, .626, .630, 11.47, 11.53)]+[box(x-.006, x+.006, .686, .708, z-.006, z+.006) for x, _, z in LID], "Where the core's power splits three ways", "two ears on the lower arms, one on the post", "hangs on the post's end", way=[(0, .25, 0)], carry="hand", mat="dark", made="folded steel", apart=BX(0),
    cut=[rod((x, y, 11.52), Z, .02, .0145) for x, y in PORT]+[c for o in EARS for c in hole(o, BK, 40, 10)]+[c for o in LID for c in hole(o, BK, 16, 6)]+[box(-.074, .074, .684, .709, 11.75, 11.76), *hole((0, .63, 11.487), BK, 25, 10)]+[c for x in (-.145, .145) for c in hole((x, .637, 11.655), BK, 16, 6)])
ringset("H-10040@ear", "M10 × 40 screw", "box", lambda o: screw(o, BK, 40, 10), EARS, "Holds an ear", "thread in the nose arm", "thread", way=[(0, .15, 0)], tool=W, mat="yellow", apart=(0, .78, -.42))
add("H-10025@post", "M10 × 25 screw", "box", screw((0, .63, 11.487), BK, 25, 10), "Holds the lower edge", "thread in the post", "thread", way=[(0, .15, 0)], tool=W, mat="yellow", apart=(0, .78, -.42))
add("CH-185", "Breaker rail", "bars", [box(-.155, .155, .630, .637, 11.64, 11.67)], "The breakers click onto it", "two screws into the box", "held by hand, then the screws", way=[(0, .2, 0)], mat="steel", apart=BX(.18), cut=[c for x in (-.145, .145) for c in hole((x, .637, 11.655), BK, 16, 6)])
ringset("H-06016@rail", "M6 × 16 screw", "bars", lambda x: screw((x, .637, 11.655), BK, 16, 6), (-.145, .145), "Holds the breaker rail", "thread in the box", "thread", way=[(0, .15, 0)], tool=W, mat="yellow", apart=BX(.24), )
add("CH-187", "Return bar", "bars", [box(-.171, -.145, .690, .696, 11.552, 11.745), box(-.145, -.050, .690, .696, 11.720, 11.745), box(-.145, .171, .690, .696, 11.552, 11.566)], "The minus side: every cable's return ends here", "the minus feed bar's screw; its foot in clips", "its clips on the box floor", way=[(0, .2, 0)], mat="copper", made="copper, blue sleeve", apart=BX(.30), cut=[c for o in TAP for c in hole(o, BK, 16, 6)])
add("CH-186", "Feed comb", "bars", [box(-.13, .13, .655, .690, 11.712, 11.7155), box(.050, .072, .655, .696, 11.712, 11.745)], "The plus side: one tooth into each breaker", "the plus feed bar's screw", "lies on the breakers' jaws", way=[(0, .2, 0)], mat="copper", made="copper", apart=BX(.38), cut=[c for o in TAP for c in hole(o, BK, 16, 6)])
add("CH-182", "Feed bar", "bars", [box(.050, .072, .696, .702, 11.715, 11.918)], "Takes power down from the contacts into the box", "a screw at each end", "held by hand, then the screws", way=[(0, .15, 0)], mirror="x", mat="copper", made="copper bar", apart=(0, 1.28, -.22), cut=[c for s in (1, -1) for z in (11.905, 11.73) for c in hole((s*.060, .702, z), BK, 16, 6)])
ringset("H-06016@lead", "M6 × 16 screw", "bars", lambda o: screw(o, BK, 16, 6), TAP+[(s*.060, .702, 11.905) for s in (1, -1)], "Clamps a feed bar", "thread in the bar behind", "thread", way=[(0, .12, 0)], tool=W, mat="yellow", apart=(0, 1.40, -.22), )
add("CH-184", "Breaker", "breakers", [box(-.0375, .0375, .6375, .688, 11.600, 11.7115), box(-.012, .012, .688, .706, 11.655, 11.690)], "Switches one third of the chest, and trips if a cable is damaged; lamp in its button", "clicks onto the rail; its jaws grip the comb", "its click", way=[(0, .15, 0)], at=[(x, 0, 0) for x in (-.10, 0, .10)], mat="ivory", made="plastic, copper inside", ready="Sealed breaker, 112 mm", apart=BX(.50), cut=[box(-.2, .2, .629, .6373, 11.6395, 11.6705)])
add("CH-188", "Box lid", "lid", [box(-.185, .185, .708, .712, 11.53, 11.755)], "Closes the box; three windows for the breakers' buttons", "four screws", "hangs on its two top screws", way=[(0, .2, 0)], carry="hand", mat="ivory", made="folded steel", apart=BX(.66), cut=[box(x-.014, x+.014, .70, .72, 11.652, 11.693) for x in (-.1, 0, .1)]+[c for o in LID for c in hole(o, BK, 16, 6)])
ringset("H-06016@lid", "M6 × 16 screw", "lid", lambda o: screw(o, BK, 16, 6), LID, "Holds the lid", "thread in the box", "thread", way=[(0, .12, 0)], tool=W, mat="yellow", apart=BX(.76))
# --- cables: each is a cut length, laid, not slid, so it has no way in; the player puts a plug on both ends -----------------------------
F = 11.4125; RC = .011
def lane(i, tail, z=F): x = .04+.04*i; y = .585+.0255*i; e = .585+.0255*i; return [(x, .672, BOXEND), (x, .672, z), (x, y, z), (e, y, z)]+tail(e)
RING = [(.84+.030*math.cos(t), -.90+.030*math.sin(t)) for t in (math.radians(d) for d in (150, 240, 60, 330))]; TURNS = (-.68, -.71, -.62, -.65)   # backpack, shoulder, cockpit, neck
up = lambda k: (lambda e: [(e, TURNS[k], F if k < 3 else F+.027), (*RING[k], 12.34), (*RING[k], 12.47)])
BOXEND = 11.503                                               # where a cable ends under the box: its plug goes on up from here
def cable(pn, name, page, pts, job, joint, mir="x", **k): add(pn, name+" length", page, line(pts, RC), job, joint, "clips and its own stiffness", mirror=mir, carry="hand", mat="rubber", made="copper in rubber, cut to length, bare at both ends", **k)
def end(e, d):
    """The three pieces of one cable end, the same at every end of the thick cable: the cable stops at e, the socket lies towards d. front.py uses it too."""
    at = lambda t: tuple(a+t*b for a, b in zip(e, d))
    return (("CH-199-C", "Plug collar", [rod(at(-.028), d, .016, .0142, .0113, m=12)], "Squeezes a rubber lip on the cable, so a pull never reaches the contact", "screws up into the plug body", "hangs loose on the cable", "brass", "brass, rubber lip inside"),
            ("CH-199-B", "Cable contact", [rod(at(0), d, .012, .0110, m=12), rod(at(.012), d, .026, .0080, m=12)], "Joins the bare wire to the socket", "pressed on: teeth in its cup bite the wire", "its teeth", "copper", "copper, silver on its tip"),
            ("CH-199-A", "Plug body", [rod(at(-.012), d, .0242, .0142, .0113, m=12), rod(at(.012), d, .022, .0142, .0083, m=12)], "Covers the contact and guides it into its socket", "the collar screws up into its tail", "a push fit over the contact's shoulder", "ochre", "nylon, thread in its tail"))
def plug(tag, page, e, d, off, mir="x", slid=True):
    """slid: the three come on past the cable's end; if not, the end is made up in the hand and then plugged (motion() moves it)."""
    tag = tag and "@"+tag; way = [tuple(.06*c for c in d)] if slid else ()
    for i, (pn, name, sh, job, joint, holds, mat, made) in enumerate(end(e, d)):
        add(pn+tag, name, page, sh, job, joint, holds, way=way, mirror=mir, mat=mat, made=made, apart=tuple(o+(.05+.07*i)*c for o, c in zip(off, d)), label=not tag)
def clip(o, d, e):
    """A magnet clip stuck on at o, standing off along d; its jaws spread along e. The cable's middle is 35 mm off the steel."""
    return [rod(o, d, .0225, .014)]+[bar([a+s*.0145*c for a, c in zip(o, e)], [a+.043*b+s*.0145*c for a, b, c in zip(o, d, e)], .012, .004, up=e) for s in (1, -1)]
CLIP = ("Holds a cable on bare steel; no hole needed", "its magnet; the cable snaps in", "its magnet"); CLIPK = dict(mat="yellow", made="magnet in a steel cup, nylon jaws", ready="Sealed magnet, 45 mm")
cable("CH-194", "Neck cable", "neck", [(0, .672, BOXEND), (0, .672, F+.027), (0, .598, F+.027), (.598, .598, F+.027)]+up(3)(.598)+[(.80, -.762, 12.606), (.385, -.765, 12.80), (.370, -.80, 12.845), (.33, -.955, 12.848), (.03, -.955, 12.85), (0, -.955, 12.97), (0, -.955, 14.27), (0, -.90, 14.42), (0, -.90, 14.60)], "Power and signals for the head", "pulled through on the cable line, up the spine", "", apart=(0, -.25, .10))
plug("", "plug", (0, -.90, 14.60), Z, (0, -.25, .10), "")
cable("CH-192", "Backpack cable", "sockets", lane(0, up(0))+[(.82, -.72, 12.58), (.42, -.72, 12.75), (.350, -.795, 12.795), (.35, -1.015, 12.795)], "Power for one of the backpack's engines", "plugs into the back of the power socket", apart=(.20, -.25, 0))
plug("pack", "sockets", (.35, -1.015, 12.795), BK, (.20, -.25, 0))
cable("CH-193", "Shoulder cable", "shoulder", lane(1, up(1))+[(.80, -.79, 12.56), (.62, -.785, 12.66), (.22, -.785, 12.715), (.20, -.785, 12.95), (.20, -.785, 14.145), (1.30, -.785, 14.145), (1.36, -.68, 14.10), (1.36, -.54, 14.10)], "Power for one arm", "magnet clips; its plug waits by the shoulder", apart=(.45, -.10, 0))
plug("arm", "shoulder", (1.36, -.54, 14.10), Y, (.45, -.10, 0))
coil = [(1.0, -.60+.095*math.cos(t), 12.80+.095*math.sin(t)) for t in [math.pi*(-.5+i/5) for i in range(11)]]
cable("CH-191", "Cockpit cable", "coil", lane(2, up(2))+[(.95, -.80, 12.60), (.996, -.66, 12.66), *[(1.0035+.004*i/10-.002, y, z) for i, (_, y, z) in enumerate(coil)], (1.03, -.585, 12.70), (1.03, -.545, 12.70)], "Power for one side of the cockpit; 1 m spare in the coil", "waits coiled on a magnet clip until the cockpit is in", apart=(.45, 0, .10))
plug("cockpit", "coil", (1.03, -.545, 12.70), Y, (.45, 0, .10))
cable("CH-190", "Waist cable", "waist", [(.16, .672, BOXEND), (.16, .672, F), (.663, .6615, F), (.663, .0, F), (.80, 0, F+.008), (.80, 0, 11.188)], "Power for the waist and legs", "hangs through the flange to meet the waist's own socket", apart=(.35, 0, -.35))
plug("waist", "waist", (.80, 0, 11.188), DN, (.35, 0, -.35))
for i, (tag, page) in enumerate((("box0", "ends"), ("box1", "ends"), ("box2", "ends"), ("box3", "waist"))): plug(tag, page, (.04+.04*i, .672, BOXEND), Z, ((.20, -.25, 0), (.45, -.10, 0), (.45, 0, .10), (.35, 0, -.35))[i], slid=False)
plug("box", "ends", (0, .672, BOXEND), Z, (0, -.25, .10), "", slid=False)
MAG = [((.20, -.82, z), Y) for z in (13.25, 13.95)]+[((x, -.785, 14.18), DN) for x in (.45, .85, 1.25)]
for i, (o, d) in enumerate(MAG): add("CH-195"+(f"@{i}" if i else ""), "Magnet clip", "shoulder", clip(o, d, X if d is Y else Y), *CLIP, way=[tuple(.08*c for c in d)], mirror="x", apart=(.45, .15, 0), label=not i, **CLIPK)
also(add("CH-195@coil", "Magnet clip", "coil", clip((1.0385, -.60, 12.895), (-1, 0, 0), Z), "Holds a cable on bare steel; no hole needed", "its magnet; the cable snaps in", "its magnet", mirror="x", mat="yellow", made="magnet in a steel cup, nylon jaws", ready="Sealed magnet, 45 mm", apart=(.45, .15, .1), label=False))
# --- the chest front's share: a branch on each shoulder cable, a cable up to the top band, and a socket the front drops onto ------------------
BX, BY, BZ, TAP = 1.08, -.785, 14.145, 14.105                 # the branch's middle, the shoulder cable's line, and the front cable's line under it
SX, SY, BAND = 1.49, .915, 14.85                              # the front socket's axis (Z) and the top band's face it stands on
FP = SX-.0165                                                 # where the front cable's plug stops, inside the socket
cable("CH-193-F", "Front cable", "frontrun", [(BX-.05, BY, TAP), (BX+.09, BY, TAP), (1.225, -.70, 14.145), (1.24, -.615, 14.158), (1.24, -.615, 14.64), (1.30, -.56, 14.70), (1.47, -.48, 14.705), (1.47, .78, 14.705), (1.385, .84, 14.712), (1.38, SY, 14.76), (1.38, SY, BAND+.0675), (FP-.034, SY, BAND+.0675)],
      "Takes a share of the arm's power to the intake, and on the left to the hatch", "bitten by the branch at one end, a plug at the other", apart=(.45, .10, -.05))
twin = lambda p: also(p, ((0, 2*BY, 0), (1, -1, 1)), ((0, 2*BY, 0), (-1, -1, 1)))                # the same piece turned round, on the back
add("CH-193-E", "End cap", "branch", [rod((BX-.062, BY, TAP), X, .020, .0142)], "Covers the front cable's bare end", "pushed on", "its own grip", way=[(-.05, 0, 0)], mirror="x", mat="rubber", made="rubber", cut=[rod((BX-.0505, BY, TAP), X, .02, .0113)], apart=(.25, 0, -.05))
twin(add("CH-193-C", "Toothed plate", "branch", [box(BX-.015, BX+.015, BY+.0085, BY+.0135, TAP-.010, BZ+.010)], "Its teeth go through both rubbers and join copper to copper", "lies in a pocket of the branch half; the knob presses it home", "its pocket", way=[(0, .10, 0)], mirror="x", mat="copper", made="copper, two rows of teeth", cut=[rod((BX, BY-.03, BZ-.020), Y, .06, .0058)], apart=(.45, .13, 0)))
twin(add("CH-193-B", "Branch half", "branch", [box(BX-.040, BX+.040, BY+.0003, BY+.026, TAP-.022, BZ+.022)], "One half of the shell round both cables", "the knob pulls the two halves together", "your other hand", way=[(0, .12, 0)], mirror="x", mat="dark", made="nylon",
         cut=[rod((BX-.05, BY, z), X, .10, .0113) for z in (BZ, TAP)]+[box(BX-.0152, BX+.0152, BY-.03, BY+.0137, TAP-.0102, BZ+.0102), rod((BX, BY-.03, BZ-.020), Y, .06, .0053), rod((BX, BY+.018, BZ-.020), Y, .02, .0100)], apart=(.45, .24, 0)))
add("N-10", "Nut", "branch", [rod((BX, BY-.018, BZ-.020), BK, .008, .0095, .0051, m=6)], "The knob winds into it", "sits in a six-sided pocket of the rear half", "its tight pocket", way=[(0, -.10, 0)], mirror="x", mat="steel", apart=(.45, -.36, 0))
add("CH-193-D", "Branch knob", "branch", [rod((BX, BY+.0265, BZ-.020), Y, .018, .019), rod((BX, BY+.0265, BZ-.020), BK, .053, .0049)], "Pulls the teeth through the rubber; it slips with a click when they are home", "M10 thread in the nut", "its thread", way=[(0, .14, 0)], mirror="x", mat="yellow", made="nylon on an M10 stud, slipping clutch", apart=(.45, .40, 0))
FC = [((1.24, -.65, 14.40), Y), *[((1.47, y, 14.74), DN) for y in (-.30, .15, .60)]]
for i, (o, d) in enumerate(FC): add(f"CH-195@f{i}", "Magnet clip", "frontrun", clip(o, d, X), *CLIP, way=[tuple(.08*c for c in d)], mirror="x", apart=(.45, .25, -.12), label=False, **CLIPK)
plug("front", "frontrun", (FP-.034, SY, BAND+.0675), X, (.25, .10, 0), slid=False)
add("CH-198-B", "Round magnet", "frontpost", [rod((1.432, SY, BAND), Z, .008, .014, m=16)], "Holds the socket's foot down on the band; no hole needed", "pressed into the foot from below", "tight pocket", way=[(0, 0, .06)], at=[(0, 0, 0), (.094, 0, 0)], mirror="x", mat="steel", made="magnet, nickel on it", ready="Sealed magnet, 28 mm", apart=(.45, .15, .02))
add("CH-198-A", "Socket foot", "frontpost", [box(1.398, 1.546, .8715, .9585, BAND, BAND+.012), box(1.398, 1.4092, .8715, .9585, 14.800, BAND+.012)], "Sets the socket in its place: one edge hooks over the band's inner side, one butts against the rail riser", "two magnets under it", "its magnets", way=[(0, 0, .10)], mirror="x", mat="steel", made="aluminium angle", cut=[rod((x, SY, BAND-.001), Z, .0092, .0141, m=16) for x in (1.432, 1.526)]+[rod((SX, SY, BAND+.001), Z, .02, .0062)], apart=(.45, .15, .12))
add("CH-198-C", "Rubber foot", "frontpost", [rod((SX, SY, BAND+.0125), Z, .0175, .022), rod((SX, SY, BAND+.002), Z, .011, .006), rod((SX, SY, BAND+.030), Z, .014, .0195)], "Lets the socket lean a few millimetres to meet the plug; its top closes the socket", "a steel stud in the foot, a nylon thread in the socket", "its thread", way=[(0, 0, .12)], mirror="x", mat="rubber", made="rubber between a steel stud and a nylon thread", apart=(.45, .15, .24))
add("CH-198-D", "Spring contact", "frontpost", [box(SX-.016, SX+.015, SY-.0115, SY+.0115, BAND+.045, BAND+.084), rod((SX, SY, BAND+.084), Z, .108, .0100, .0063)], "One block: the cable's plug goes in at its side, the chest front's pin between the springy fingers at its top", "shut in by the rubber foot", "a push fit in the socket", way=[(0, 0, .16)], mirror="x", mat="copper", made="copper, slit into fingers, silver inside", cut=[rod((SX-.03, SY, BAND+.0675), X, .0185, .0083)], apart=(.45, .15, .42))
add("CH-198-E", "Front socket", "frontpost", [rod((SX, SY, BAND+.030), Z, .072, .032), rod((SX, SY, BAND+.102), Z, .096, .0155), rod((SX, SY, BAND+.198), Z, .012, .0155, r2=.0105)], "The chest front's plug drops onto it. A cone outside and a funnel inside find each other; the copper is 18 mm down, out of reach", "screws onto the rubber foot", "its thread", way=[(0, 0, .40)], mirror="x", mat="ochre", made="nylon",
    cut=[rod((SX, SY, BAND+.029), Z, .0555, .0198), rod((SX, SY, BAND+.084), Z, .1085, .0102), rod((SX, SY, BAND+.1920), Z, .010, .0068), rod((SX, SY, BAND+.2010), Z, .0095, .0068, r2=.0095), rod((SX-.04, SY, BAND+.0675), X, .035, .0146)], apart=(.45, .15, .62))
add("CH-196", "Cable comb", "combs", [box(.572, .682, -.012, .012, 11.4265, 11.4265+.026)]+[box(x-.0125, x+.0125, -.012, .012, 11.4525, 11.4545) for x in (.60,)], "Presses four or five cables flat on the flange, in order", "two magnets in its feet", "its magnets", way=[(0, 0, .1)], at=[(0, y, 0) for y in (.45, -.45)], mirror="x", mat="yellow", made="nylon with magnets", ready="Moulded comb, 110 mm", apart=(.40, 0, .12), cut=[rod((.598, -.02, F+.027), Y, .04, .0125), box(.584, .612, -.02, .02, F+.02, 11.46)])
add("CH-197", "Socket sleeve", "sockets", [rod((.35, -1.12, 12.82), Y, .02, .070, .050), rod((.35, -1.10, 12.82), Y, .294, .0595, .050)], "Carries a power socket through both walls of the header", "its rim behind, a spring ring in front", "slides in from behind over the cables, slot first", way=[(0, -.4, 0)], mirror="x", carry="hand", mat="steel", apart=(.20, -.50, 0), cut=[box(.28, .36, -1.02, -.79, 12.775, 12.865)])
add("R-120", "Ø120 spring ring", "sockets", [rod((.35, -.8195, 12.82), Y, .004, .068, .0575)], "Stops the sleeve sliding out", "snaps into the sleeve's groove", "its snap", mirror="x", mat="steel", apart=(.20, .20, 0), cut=[box(.27, .345, -.83, -.80, 12.775, 12.865)])
add("CH-198", "Power socket", "sockets", [rod((.35, -1.12, 12.82), Y, .075, .0495)], "The backpack plugs in here: five blind contact holes take its five pins, a flat slot its key", "quarter turn in the sleeve", "slides into the sleeve", way=[(0, -.2, 0)], mirror="x", mat="copper", made="brass and nylon", ready="Sealed socket, 99 mm", apart=(.20, -.80, 0), cut=[rod((.35, -1.054, 12.795), Y, .02, .0146)]+[rod((.35+.030*math.cos(a), -1.121, 12.82+.030*math.sin(a)), Y, .009, .0065) for a in (math.radians(90+72*i) for i in range(5))]+[box(.3425, .3575, -1.121, -1.112, 12.8295, 12.8355)])      # blind, 8 mm deep: five holes for the backpack plug's pins, a slot for its key
P0 = {id(p): i for i, p in enumerate(P)}; NOSE = next(p for p in P if p.pn == "CH-171")
PG = lambda *a, **k: Page(*a, **k)
UP, LO, BE = "lift up", "lift down", "bench"
_o = ["CH-176", "CH-178", "CH-177", "CH-181", "R-12", "CH-175", "CH-173", "CH-174", "D-08020", "CH-171", "CH-172", "H-08025"]             # the order they go together on the bench
P.sort(key=lambda p: (P0[id(p)], 0) if kit.short(p.pn) not in _o else (P0[id(NOSE)], 1+_o.index(kit.short(p.pn))))
for n in ("CH-195",): P.sort(key=lambda p: 0 if kit.short(p.pn) == n else 1)
PAGES = [
 PG("neck", "Neck cable", "pull", LO, "Pull the neck cable through first.", "Tie the cable to the line and pull: its bare end comes out on top of the beam", waits=[]),
 PG("plug", "The first plug", "screw up by hand", LO, "Put a plug on the neck cable first.", "Collar on first, or you start again. Push the contact on until its teeth bite. Slip the body over it and screw the collar up: the rubber grips", extra=20),
 PG("sockets", "Backpack sockets", "slide and snap", LO, "Fit both backpack sockets first.", "The same plug on each cable, then two round sockets look back from the spine", extra=10),
 PG("shoulder", "Shoulder cables", "press on magnets", LO, "Clip up both shoulder cables first.", "Each clip jumps onto the steel; a cable climbs the spine and runs out along the beam"),
 PG("frontpost", "Front sockets", "screw together", LO, "Stand both front sockets on the top bands first.", "A socket on a rubber foot snaps down behind the front rail. Lean on it: it gives and comes back", extra=10),
 PG("frontrun", "Front cables", "clip up, then plug", LO, "Clip up and plug in both front cables first.", "Under the band and up beside it; the same plug as before clicks into the new socket. The other end hangs bare beside the shoulder cable"),
 PG("branch", "Branches", "squeeze, then twist", LO, "Clamp a branch on both shoulder cables first.", "The bare end lies under the shoulder cable and a shell closes round both. Twist the knob: the teeth go through the rubber, then it clicks round and round", extra=10),
 PG("coil", "Cockpit coils", "wind", LO, "Hang up both cockpit coils first.", "Two neat coils beside the way in. All bare ends drop through the rubber rings in the floor", extra=15),
 PG("shoes", "Shoes", "torque wrench", UP, "Screw down the four shoes first.", "Four feet in a square, each with two ears", waits=["coil"]),
 PG("cradles", "Cradles", "crane, then mallet", UP, "Pin both cradles in their shoes first.", "Two open half rings: the shape of the core, from below"),
 PG("bows", "Bows", "slide, then torque wrench", UP, "Bolt both bows on first.", "They pass under the floor with nothing to spare and close the hoops"),
 PG("rods", "Tie rods", "push through", UP, "Fit the four tie rods first.", "Each rod threads hoop, tube, hoop; a nut stops it at the front", extra=10),
 PG("tubes", "Short tubes", "slide on", UP, "Slide on the four short tubes first.", "Four sleeves on four rods, waiting for the ring"),
 PG("ring", "Rear ring", "torque wrench", BE, "Screw the rear ring together first.", "Four quarters lap into a ring 1.1 m across; screw heads sink", waits=[]),
 PG("bosses", "Bosses", "mallet", BE, "Tap in the four bosses first.", "A thread at each side, at the top and at the bottom: the core's four bolts go here"),
 PG("seal", "Bumpers and seal", "press in", BE, "Press in the bumpers and the seal first.", "The ring gets a soft face"),
 PG("hang", "Hang the ring", "crane, then torque wrench", UP, "Bolt the rear ring on first.", "Four nuts, crosswise: every tube goes tight and the dock stops ringing", waits=["tubes", "seal"], extra=20),
 PG("chairs", "Rail chairs", "drop in", UP, "Set in the six rail chairs first.", "Six flat seats, three in a row each side", waits=["hang"]),
 PG("rails", "Rails", "clamp", BE, "Clamp the lips on both rails first.", "Two grooves, one narrow, one wide, so the core fits one way only", waits=[]),
 PG("lips", "Lip screws", "torque wrench", BE, "Screw on the rails' lips first.", "Turned over: a row of screws from the back. The lips stay smooth"),
 PG("railin", "Rails in", "slide, then hand-tighten", UP, "Put both rails in first.", "Each long rail runs in over its chairs. The screws stay loose: it still rattles", waits=["chairs", "lips"]),
 PG("contact", "Contacts", "push and screw", BE, "Fit the contacts in their block first.", "Four copper pins bob on springs", waits=[]),
 PG("cam", "Shutter", "push and turn", BE, "Put the shutter together first.", "Push the plate with your thumb: it turns as it goes in and four copper tips look out. Let go: blind again", extra=10),
 PG("arms", "Nose arms", "torque wrench", UP, "Bolt on the four nose arms first.", "From the front: four arms reach for the middle", waits=["railin"]),
 PG("hub", "Nose socket", "set in, hand-tighten", UP, "Hang the nose socket on its arms first.", "Look through from behind: ring, hoops, then an ochre eye at the far end", waits=["arms", "cam"]),
 PG("gauge", "The round gauge", "push", UP, "Push the gauge right through first.", "A disc the size of the core on two keys. It drags, the rails shift, it runs free. Its nose centres the socket and the eye opens", kind="test", extra=60),
 PG("tight", "Tighten by the gauge", "torque wrench", UP, "Tighten the rails beside the gauge first.", "Hub first, then draw the gauge back: front frame, rear frame, ring. Four turns of the wrench at each", kind="test", extra=60),
 PG("strips", "Wear strips", "slide in", UP, "Slide in both wear strips first.", "Bronze runs in over the screw heads and hides them"),
 PG("service", "Switch, lamp and earth", "screwdriver", UP, "Fit the switch, the lamp and the earth strap first.", "A yellow knob right, a dark green lamp left"),
 PG("box", "Junction box", "hook on, bolt", UP, "Hang the junction box first.", "An empty box under the eye, at chest height, open towards you", waits=["tight"]),
 PG("bars", "Copper bars", "screwdriver", UP, "Screw in the copper bars first.", "Copper from the contacts to a comb with three teeth"),
 PG("ends", "Seven ends", "screw up by hand", UP, "Put plugs on the seven cable ends first.", "The bare ends come round from the rear. Seven in a row, quick by now: collar, contact, body, twist", waits=["bars", "coil"], extra=20),
 PG("waist", "Plug in", "plug", UP, "Plug all nine cables into the box first.", "The two waist cables are new: feed each down through the flange and put on its two plugs. Then nine clicks, each cable's stripe to the stripe at its hole", waits=["ends"], extra=45),
 PG("combs", "Cable combs", "press on magnets", UP, "Press on the four cable combs first.", "The tangle becomes a flat ribbon"),
 PG("breakers", "Breakers", "click in", UP, "Click in the three breakers first.", "Click, click, click. Their buttons stand out: off", waits=["bars"]),
 PG("lid", "Box lid", "torque wrench", UP, "Screw on the box lid first.", "Copper gone; three buttons in three windows", waits=["breakers", "waist"]),
 PG("power", "First light", "push", UP, "Push in the three breakers first.", "Gauge in again, now with the workshop's power lead on its tail. The eye opens. Breaker one: a lamp. Two, three: lamps. Behind you the status lamp turns green. Pull the gauge out: dark again, and the lift is free to move", waits=["lid", "strips", "service", "combs"], kind="test", extra=60),
]
order = {p.id: i for i, p in enumerate(PAGES)}
near = lambda q: q.hi[1] > -1.75 and q.lo[2] < 15.07 and q.lo[1] < 1.2
WALLS = [q for M in (base, skeleton) for p in M.SUB.pieces for q in p.placed if near(q)]
fits = [("CH-160", "CH-157", "pushed in"), ("CH-177", "R-12", "ring in its groove"), ("CH-197", "R-120", "ring in its groove"), ("CH-194", "CH-197", "lies in the sleeve's slot")]
LATER = [(b, c) for b in ("CH-189", "CH-183", "H-10025@post", "CH-196") for c in ("CH-190", "CH-191", "CH-192", "CH-193", "CH-194")]
fits += [(b, c, "the cable's end still hangs at the rear when the box goes on; motion() checks them at rest") for b, c in LATER]
fits += [("CH-193-C", c, "its teeth bite through the rubber") for c in ("CH-193", "CH-193-F")]
kit.ways(P, {'R-120': 'opened and slipped round the two cables, then along the sleeve', 'CH-195@coil': [(-0.08, 0, 0)]})
SUB = Sub("dock", "Core dock and its power", (151, 199), (-1.70, 1.70, -1.16, .96, 11.10, 15.07), PAGES, P, fits=fits, fixed=WALLS, view=(215, 22))

# --- what moves: the core in, the shutter round -----------------------------------------------------------------------------------------------
class Turned:
    """A placed piece turned by a degrees about the core's axis and moved y along it."""
    def __init__(s, q, a, y):
        s.q, s.y, s.key, s.piece = q, y, q.key, q.piece; s.c, s.s = math.cos(math.radians(a)), math.sin(math.radians(a))
        C = [(x*s.c-(z-CZ)*s.s, CZ+x*s.s+(z-CZ)*s.c) for x in (q.lo[0], q.hi[0]) for z in (q.lo[2], q.hi[2])]
        s.lo = (min(c[0] for c in C), q.lo[1]+y, min(c[1] for c in C)); s.hi = (max(c[0] for c in C), q.hi[1]+y, max(c[1] for c in C))
    def depth(s, p, o=(0, 0, 0)): x, z = p[0]-o[0], p[2]-o[2]-CZ; return s.q.depth((x*s.c+z*s.s, p[1]-o[1]-s.y, CZ-x*s.s+z*s.c))
def sections(g):
    """The settled core (backpack-and-power.md, author_core.py) as outlines it sweeps along Y, grown by g: name, points across, how far forward each gets."""
    circ = lambda r, spans: [pol(r, a) for lo, hi in spans for a in range(lo, hi+1, 2)]; full = [(0, 359)]
    disc = lambda r1: [pol(r, a) for r in [r1*k/12 for k in range(1, 7)] for a in range(0, 360, 6)]
    rect = lambda a, r0, r1, t: [ray(r0+(r1-r0)*i/6, a, 0, t*k/6) for i in range(7) for k in range(-6, 7)]
    pad = [(s*(.30+(.05+g)*k/8), 0, 12.27+(.02+g)*m/4) for s in (1, -1) for k in range(-8, 9) for m in range(-4, 5)]
    return [("drum", circ(.42+g, full), .57+g), ("drum face", disc(.42+g), .57+g), ("nose", circ(.09+g, full), .65), ("nose face", disc(.09+g), .65), ("flange", circ(.47+g, ((-38, 38), (52, 128), (142, 218), (232, 308))), -1.03-.0005), ("lifting pads", pad, .25+g),
            ("narrow key", rect(-135, .42, .438, .010)+rect(-135, .435, .447, .020), .57), ("wide key", rect(-45, .42, .438, .010)+rect(-45, .435, .447, .030), .57), ("nose key", [(.08+.005*k, 0, CZ+.005*m) for k in range(7) for m in range(-4, 5)], .65)]
def slide(g=.005):
    """Every place the core's outline passes on its way in from behind, against every piece. Sampled every 5 mm (20 mm on parts longer than 0.2 m)."""
    every = [q for p in P for q in p.placed]+[w for w in WALLS if w.lo[0] < .5 and w.hi[0] > -.5 and w.lo[2] < 12.42 and w.hi[2] > 11.48 and w.lo[1] < .6]; bad = {}; n = lambda q: kit.short(q.key)
    for name, pts, front in sections(g-.0002):
        skip = SOFT | (EYE if name.startswith("nose") else set()) | (GROOVE if name.startswith("drum") else set())
        for q in every:
            if q not in WALLS and n(q) in skip: continue
            near_ = [p for p in pts if q.lo[0] <= p[0] <= q.hi[0] and q.lo[2] <= p[2] <= q.hi[2]]
            if not near_ or q.lo[1] > front: continue
            y0, y1 = max(q.lo[1], front-.02 if "face" in name else -1.6), min(q.hi[1], front); k = max(1, math.ceil((y1-y0)/(.02 if y1-y0 > .2 else .005)))
            if y1 <= y0: continue
            for x, _, z in near_:
                if any(q.depth((x, y0+(y1-y0)*(i+.5)/k, z)) > .0001 for i in range(k)) or q.depth((x, y1, z)) > .0001: bad[(name, q.key)] = bad.get((name, q.key), 0)+1
    return [f"{a} meets {b}" for a, b in bad]
SOFT = {"CH-160", "CH-161"}; EYE = {"CH-174", "D-08020", "CH-175", "CH-177", "CH-178"}; GROOVE = {"CH-163", "CH-164", "CH-165", "CH-166"}
def motion():
    every = [q for p in P for q in p.placed]; n = lambda q: kit.short(q.key); bad = set()
    bad |= set(slide())
    if not slide(.0075): bad.add("the sliding check is blind: a core 7.5 mm bigger should touch the ring")
    turning = [q for q in every if n(q) in ("CH-174", "D-08020")]; still = [q for q in every if n(q) in ("CH-171", "CH-172", "CH-173", "CH-176", "H-08025")]
    for i in range(66):                                        # the shutter, 1 mm at a time, with the contacts pushed back once the nose has reached them
        y, a = cam(i/65); push = max(0, y-.045)
        for q in turning:
            t = Turned(q, a, y)
            for b in still+[Turned(c, 0, push) for c in every if n(c) == "CH-177"]:
                if n(b) == "CH-177" and push == 0 and y+.593 < .6295: continue
                if meet(b, t, budget=500): bad.add(f"shutter: {q.key} meets {b.key}, {y*1000:.0f} mm in")
    for a, b in LATER:                                         # laid round to the box last
        for q in every:
            for c in every:
                if (q.key, c.key) == (a, b) and meet(q, c): bad.add(f"{a} touches {b} at rest")
    for q in every:                                            # a made-up end goes up through its hole in the box
        if "@box" in q.key:
            for b in every:
                if b.piece.page in ("box", "bars", "arms", "hub") and any(meet(q, b, (0, 0, -.005*i), 400) for i in range(13)): bad.add(f"{q.key} meets {b.key} on its way into the box")
    made = [q for q in every if q.key.endswith("@front")]; round_ = [q for q in every if q.piece.page in ("frontrun", "frontpost") and q not in made and q.key != "CH-193-F"]+[w for w in WALLS if w.hi[2] > 14.6]
    for q in made:                                             # the front cable's end, made up, goes into the side of its socket
        for b in round_:
            if any(meet(q, b, (-.004*i*q.flip[0], 0, 0), 400) for i in range(18)): bad.add(f"{q.key} meets {b.key} on its way into the front socket")
    unit = [q for q in every if q.piece.page in ("contact", "cam")]; there = [q for q in every if q.piece.page in ("shoes", "cradles", "bows", "rods", "rails", "lips", "arms", "railin")]+WALLS
    for i in range(26):                                        # the nose socket, closed on the bench, goes in from the front
        for q in unit:
            for b in there:
                if meet(q, b, (0, .01*i, 0), 200): bad.add(f"nose socket: {q.key} meets {b.key}, {i*10} mm out")
    for q in every:                                            # an arm, from the front, while the nose socket is still on the bench
        if n(q) == "CH-170":
            for b in there:
                if n(b) not in ("CH-170", "H-12080") and any(meet(q, b, (0, .01*i, 0), 300) for i in range(1, 11)): bad.add(f"{q.key} meets {b.key} on its way in from the front")
    blind = all(math.dist(pinhole[i][::2], c[::2]) > .0085+.006+.004 for i in range(4) for c in CP)
    if not blind: bad.add("the shut shutter doesn't cover the contacts")
    print(f"  Core: slides 2.2 m in, 5 mm clear all round, keys in their grooves. Shutter: {TURN} degrees in the first 36 mm, open 28 mm before the core is home." if not bad else "\n".join("  FAIL "+b for b in sorted(bad))); return bad
def pictures():
    """Apart: four panels by stage, then the cables. Together: from the front, where the box is, and from behind, where the core goes in."""
    import copy, os, tempfile
    from PIL import Image
    on = lambda *pages: {p.pn for p in P if p.page in pages}; tmp = tempfile.mkdtemp(); W0, H0 = 1500, 1050
    sets = [("Frames and tie rods, from behind", on("shoes", "cradles", "bows", "rods", "tubes"), (215, 24), 1.0),
            ("Rear ring with switch, lamp and earth strap, from behind", on("ring", "bosses", "seal", "hang", "service"), (215, 18), 1.0),
            ("Rails, from behind", on("rails", "lips", "railin", "chairs", "strips"), (215, 30), 1.0),
            ("Nose socket and shutter, from the front", on("arms", "hub", "cam", "contact"), (55, 18), 1.0),
            ("Junction box, from the front", on("box", "bars", "breakers", "lid"), (40, 16), 1.0),
            ("One cable end, the same everywhere", {"CH-199-A", "CH-199-B", "CH-199-C"}, (35, 14), 1.0),
            ("Cables and sockets, from behind", on("neck", "plug", "sockets", "shoulder", "coil", "ends", "waist", "combs"), (205, 18), .6)]
    one = copy.copy(SUB); one.pieces = [copy.copy(p) for p in P if p.page in ("branch", "frontrun", "frontpost") or p.pn == "CH-193"]          # the right side of the run to the chest front
    for p in one.pieces: p.placed = [copy.copy(q) for q in p.placed if q.lo[0] > 0]; p.label = True; [setattr(q, "piece", p) for q in p.placed]
    for p in one.pieces: p.apart = tuple(a-b for a, b in zip(p.apart, (.45, 0, 0))) if p.page in ("branch", "frontpost") else p.apart
    alone = lambda *pages: {p.pn for p in one.pieces if p.page in pages}
    sets += [("One branch, one a side", alone("branch"), (40, 18), 1.0, one), ("One front socket, one a side", alone("frontpost"), (-40, 14), 1.0, one), ("The run to the chest front, right side: branch, clips, socket", alone("branch", "frontrun", "frontpost", "shoulder") | {"CH-193"}, (-50, 16), 0, one)]
    def sheet(sets, cols, name, w, h, names, fit=.62):
        rows = -(-len(sets)//cols); im = Image.new("RGB", (w*cols, h*rows), (247, 246, 240))
        for i, (t, pns, v, a, *of) in enumerate(sets):
            f = os.path.join(tmp, f"{i}.png"); kit.draw(of[0] if of else SUB, f, a, only=pns, view=v, size=(w, h), title=t, names=names, fit=fit); im.paste(Image.open(f), (i % cols*w, i//cols*h))
        im.save(os.path.join(kit.HERE, name), quality=84)
    sheet(sets, 2, "dock-apart.jpg", W0, H0, True, .60)
    every = {p.pn for p in P}; low = every-on("neck", "plug", "sockets", "shoulder", "frontpost", "frontrun", "branch", "coil", "ends")
    sheet([("Together, from the front", low, (35, 14), 0), ("Together, from behind: the core's way in", low, (212, 14), 0), ("With all its cables, from behind", every, (212, 14), 0)], 3, "dock-together.jpg", 900, 900, False, .9)
def tidy():
    """One row a part number and page: the same part at several angles is several entries here."""
    import csv, os
    f = os.path.join(kit.HERE, "dock.csv"); rows = list(csv.reader(open(f, encoding="utf-8"))); out_, at = [rows[0]], {}
    for r in rows[1:]:
        k = (r[0], r[4], r[9])
        if r[4] and k in at: at[k][6] = str(int(at[k][6])+int(r[6]))
        else: at[k] = r; out_.append(r)
    with open(f, "w", newline="", encoding="utf-8") as h: csv.writer(h, lineterminator="\n").writerows(out_)
if __name__ == "__main__":
    bad = kit.check(SUB); kit.table(SUB); tidy(); bad = list(bad)+list(motion())
    if "draw" in sys.argv: pictures()
    sys.exit(bool(bad))
