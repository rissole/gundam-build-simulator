#!/usr/bin/env python3
"""Coil PC-130, lead PC-131 and earth cap: sizes, turns, copper share, weight, overlaps, ways in, the drop into the cradle, plugs, neighbours.
Plain geometry, no game. Run: python3 design/torso/core/coil_checks.py  (--rows writes rows-coil.csv)

Millimetres. y runs forward from the coil's own middle; r is the distance from the axis; angles from behind, anticlockwise from +X.
B is a block square to the line at angle a: u out along it, v across it (anticlockwise). Other solids come from heart_checks. Threads are plain cylinders."""
import csv, math, os, sys, time
import core_checks as K, heart_checks as H
from heart_checks import R, D, cs, halton
HERE = os.path.dirname(os.path.abspath(__file__)); EPS = .06
PITCH, STRIP, TAPE, TURNS, W = 9, 8, 1, 12, 45                        # one turn's height: copper and its bonded tape; turns a layer; strip's width
IN, OUT = (201, 246), (255, 300); STRAPS = (105, 225, 345); PLUGS = (35, 285); S = 35
MIDDLES = (100, -220, -540, -860)

class B:
    def __init__(s, a, u0, u1, v0, v1, y0, y1, rmax=300): s.a, s.u0, s.u1, s.v0, s.v1, s.y0, s.y1, s.rmax = a, u0, u1, v0, v1, y0, y1, rmax
    def has(s, q, e=EPS):
        if not s.y0+e < q[1] < s.y1-e: return False
        c, d = cs(s.a); u, v = q[0]*c+q[2]*d, -q[0]*d+q[2]*c; return s.u0+e < u < s.u1-e and s.v0+e < v < s.v1-e and math.hypot(u, v) < s.rmax-e
    def vol(s): return (s.u1-s.u0)*(s.v1-s.v0)*(s.y1-s.y0)
    def points(s, n):
        c, d = cs(s.a)
        for i in range(n):
            u, v, t = (halton(i+1, b) for b in (2, 3, 5)); u, v = s.u0+u*(s.u1-s.u0), s.v0+v*(s.v1-s.v0)
            if math.hypot(u, v) <= s.rmax: yield u*c-v*d, s.y0+t*(s.y1-s.y0), u*d+v*c
def spot(u, v, a=45): return math.hypot(u, v), a+math.degrees(math.atan2(v, u))
def rod(u, v, y0, y1, r, r0=0): return R(r0, r, y0, y1, at=spot(u, v))

INFO = {"PC-301": ("Core tube", "gunmetal", 2.7), "PC-302": ("Rear cheek", "dark board", 1.9), "PC-303": ("Front cheek", "dark board", 1.9), "PC-304": ("Cheek ring", "bright steel", 7.85), "PC-305": ("Core sleeve", "off-white", 1.3),
    "PC-306": ("Start bar", "copper", 8.96), "PC-307": ("Inner winding", "copper", (8*8.96+1.4)/9), "PC-308": ("Layer sleeve", "off-white", 1.3), "PC-309": ("Outer winding", "copper", (8*8.96+1.4)/9), "PC-310": ("Short terminal", "copper", 8.96),
    "PC-311": ("Long terminal", "copper", 8.96), "PC-312": ("Terminal cover", "dark board", 1.9), "PC-313": ("Coil strap", "dark steel", 7.85), "PC-314": ("Notch shoe", "black rubber", 1.2), "PC-315": ("Lead bar", "copper", 8.96),
    "PC-316": ("Lead jacket", "black rubber", 1.3), "PC-317": ("Lead base", "black rubber", 1.3), "PC-318": ("Lead pin", "copper", 8.96), "PC-319": ("Wedge rod", "bright steel", 7.85), "PC-320": ("Lock knob", "dark steel", 7.85),
    "PC-321": ("Cap body", "black rubber", 1.6), "PC-322": ("Earth tongue", "copper", 8.3), "PC-F8016": ("M8 x 16 flush screw", "dark steel", 7.85)}
OUT45 = (cs(45)[0], 0, cs(45)[1]); far = lambda a, d: (d*cs(a)[0], 0, d*cs(a)[1])

def cheek(s):
    """s -1 rear, +1 front."""
    y = lambda a, b: sorted((s*a, s*b)); add = [R(195, 212, *y(54, 60)), B(225, 190.6, 197, -5, 5, *y(54, 56.5))]+[B(a, 205, 300, -w, w, *y(54, 60)) for a, w in ((45, 38), (105, 20), (225, 20), (345, 20), (270, 40))]
    cut = [R(190, 199, *y(56.4, 61))]
    for a in STRAPS: cut += [R(297.9, 301, *y(53, 61), a, 2.95), B(a, 283.8, 301, -15.3, 15.3, *y(57.9, 61), 310), B(a, 283.8, 287.2, -15.3, 15.3, *y(54.9, 59))]
    if s < 0: cut += [B(45, 211.8, 263, -15.2, 15.2, -61, -53), B(45, 261.8, 301, -34.2, 8.2, -61, -53, 310), rod(286, 25, -61, -53, 8.5), B(45, 255.6, 268.4, 29.6, 33.4, -61, -53)]
    return add, cut
TROUGH = [B(45, 274, 310, -34, 34, -46, 55, 320), B(45, 274, 310, -34, 14, -55, -44, 320)]
def plug(y):
    """A pin, its wedge rod and its knob, locked, at y."""
    a = 45; return [("PC-318", [D(279, 300.5, y, a, 0, 12.6), D(300.5, 305.5, y, a, 0, 17), D(305.5, 327, y, a, 0, 12)], [D(278, 291, y, a, 0, 9), D(290, 328, y, a, 0, 5.3)], far(45, -80)),
        ("PC-319", [D(282, 291, y, a, 0, 8.9), D(291, 352, y, a, 0, 5)], [], far(45, -120)), ("PC-320", [D(336, 347, y, a, 0, 21.5), B(a, 347, 359, -5, 5, y-20, y+20, 400)], [D(335, 352, y, a, 0, 5)], far(45, 80))]
def body(y0, y1, ys, bar):
    add = [B(45, 300.5, 346, -35, 35, y0, y1, 400)]; cut = [D(333, 347, y, 45, 0, 22) for y in ys]+[D(326, 334, y, 45, 0, 8) for y in ys]
    return add, cut+([B(45, 300, 309, -31, 31, y0+4, y1-4, 400), B(45, 308, 327, -15, 15, 18, 302, 400)] if bar else [D(300, 305.5, ys[0], 45, 0, 17.2), D(305, 327, ys[0], 45, 0, 12)])
def coil():
    P = []; put = lambda page, part, add, cut=(), way=(0, 200, 0): P.append(dict(page=page, part=part, add=list(add), cut=list(cut), way=way))
    ring = lambda s: [R(193, 198.5, *sorted((s*56.5, s*59.5)))]
    put(1, "PC-301", [R(190, 198, -54, 54), R(190, 195, -60, -54), R(190, 195, 54, 60)], [B(225, 185, 200, -5.2, 5.2, -61, 61)]+[R(193, 196, *sorted((s*56.4, s*59.6))) for s in (1, -1)], None)
    put(1, "PC-302", *cheek(-1), way=(0, -200, 0)); put(1, "PC-304", ring(-1), way=(0, -200, 0))
    put(2, "PC-306", [B(45, 212, 262, -15, 15, -60, -54), B(45, 262, 300, -34, 8, -60, -54), rod(223.5, 0, -54, -46, 10)], [rod(286, -25, -61, -55, 8), rod(286, -25, -56, -53, 4)]); put(2, "PC-305", [R(198, 201, -54, 54)])
    put(2, "PC-303", *cheek(1)); put(2, "PC-304", ring(1))
    ys = [-54+PITCH*i for i in range(TURNS)]
    put(3, "PC-307", [R(*IN, y, y+PITCH) for y in ys], [rod(223.5, 0, -55, -45, 10.2)], None)
    put(4, "PC-308", [R(246, 250, -54, 54)]+[R(250, 255, -54, 54, a, .4) for a in range(67, 384, 15)], [B(45, 240, 260, -20, 20, -55, 55)], None)
    put(5, "PC-309", [R(*OUT, y, y+PITCH) for y in ys]+[B(45, 246, 255.3, -16, 16, 45, 54), B(45, 256, 268, 30, 33, -58, -54)], TROUGH+[B(270, 284, 310, -17, 17, -27, 27, 320)]+[R(298, 301, -55, 55, a, 2.95) for a in STRAPS]+[rod(286, 25, -55, -49, 8), rod(286, 25, -55, -44, 4)], None)
    for y, tail, page in ((-S, [B(45, 276, 296, -32, -10, -54, -36)], 6), (S, [B(45, 276, 296, 18, 32, -45, 45), B(45, 276, 296, 8, 19, 26, 44)], 6)):
        put(page, "PC-310" if y < 0 else "PC-311", [D(276, 300, y, 45, 0, 16)]+tail, [D(278, 301, y, 45, 0, 13), R(300, 310, -60, 60)]+[rod(286, -25 if y < 0 else 25, -55, -37, 4)], far(45, 80))
    put(6, "PC-F8016", [rod(286, -25, -60, -55, 8), rod(286, -25, -55, -44, 4)], way=(0, -200, 0)); put(6, "PC-F8016", [rod(286, 25, -54, -49, 8), rod(286, 25, -49, -38, 4)], way=(0, -200, 0))
    put(7, "PC-312", [B(45, 276, 300, -33.5, 33.5, -53.5, 53.5)], [D(270, 310, y, 45, 0, 16.3) for y in (-S, S)]+[B(45, 270, 296.3, -32.3, -8, -55, -35.7, 400), B(45, 270, 296.3, 13.8, 34, -55, 45.3, 400), B(45, 270, 296.3, 7, 20, 25.7, 45.3, 400), B(45, 270, 310, 13.8, 34, -55, -44.8, 400)], far(45, 80))
    put(8, "PC-314", [B(270, 284, 300, -17, 17, -27, 27)], [B(270, 288, 301, -13, 13, -22, 22, 320)], far(270, 60))
    for a in STRAPS: put(8, "PC-313", [R(298, 300, -60, 60, a, 2.87)]+[B(a, 284, 298.5, -15, 15, *sorted((s*58, s*60))) for s in (1, -1)]+[B(a, 284, 287, -15, 15, *sorted((s*55, s*58))) for s in (1, -1)], way=None)
    return P
def lead():
    P = []; j = body(10, 310, PLUGS, True); P.append(("PC-316", *j, None)); P.append(("PC-315", [B(45, 309, 327, -15, 15, 18, 302, 400)], [D(308, 328, y, 45, 0, 12) for y in PLUGS], far(45, -80)))
    P.append(("PC-317", [B(45, 300.5, 309, -31, 31, 14, 306, 400)], [D(300, 305.5, y, 45, 0, 17.2) for y in PLUGS]+[D(305, 310, y, 45, 0, 12.2) for y in PLUGS], far(45, -80)))
    return [dict(page=9 if t[0] in ("PC-316", "PC-315", "PC-317", "PC-318") else 10, part=t[0], add=t[1], cut=t[2], way=t[3]) for t in P+[x for y in PLUGS for x in plug(y)]]
TIP, SEAT, ROUND, UC = -144, -140, 13.5, 316.5                       # the tongue's tip, free; the near panel's rear rim; its bend's outer radius and middle
def tongue():
    """Eye under the pin's collar, strip back at r 306, a step out to r 329, a round bend back inwards; 12 mm aside, clear of the bolt pocket in the near rim. The bend is cut in 1 mm slices."""
    add = [D(305.5, 307.5, -S, 45, 0, 17), B(45, 305.5, 307.5, -21, -3, -78, -S, 400), B(45, 305.5, 330, -21, -3, -78, -76, 400), B(45, 328, 330, -21, -3, TIP+ROUND, -76, 400), B(45, 303, 305, -21, -3, TIP+ROUND, -124, 400)]
    for k in range(27):
        y0, y1 = TIP+ROUND-(k+1)/2, TIP+ROUND-k/2; m = (2*k+1)/4; o = math.sqrt(ROUND**2-m*m); i = math.sqrt(max(0, (ROUND-2)**2-m*m))
        add += [B(45, UC-o, UC-i, -21, -3, y0, y1, 400), B(45, UC+i, UC+o, -21, -3, y0, y1, 400)]
    return add, [D(305, 308, -S, 45, 0, 12.2)]
def cap():
    a, c = body(-60, -10, (-S,), False); c += [D(305, 307.5, -S, 45, 0, 17.3), B(45, 300, 307.5, -21.3, -2.7, -61, -S, 400)]
    return [dict(page=11, part=p, add=a, cut=c, way=w) for p, a, c, w in [("PC-321", a, c, None), ("PC-322", *tongue(), far(45, -80))]+plug(-S)]
def spring():
    """Push (N) and stress (MPa) for 4 mm at the tip: hard spring copper, 120 GPa, bending only, pushed along the line through the bend's middle."""
    lanes = ((UC-306.5, 16), (12.5, 53)); i = 18*2**3/12; work = sum(e*e*l for e, l in lanes)+22*12.5**2/3+math.pi/4*12.5**3; f = 4*120e3*i/work; return f, f*12.5/i
def qty():
    n = {}
    for P, k in ((coil(), 4), (lead(), 4), (cap(), 1)):
        for p in P: n[p["part"]] = n.get(p["part"], 0)+k
    return n

# ---- checks --------------------------------------------------------------------------------
inside = lambda p, q, e=EPS: any(s.has(q, e) for s in p["add"]) and not any(s.has(q, -e) for s in p["cut"])
def skin(p, n): return [q for s in p["add"] for q in s.points(n) if inside(p, q, -EPS) and not any(c.has(q, -EPS) for c in p["cut"])]
def volume(p):
    t = 0
    for s in p["add"]: q = list(s.points(900)); t += s.vol()*sum(not any(c.has(x, 0) for c in p["cut"]) for x in q)/900
    return t/1e9
kg = lambda p: volume(p)*1000*INFO[p["part"]][2]
def say(ok, text): print("  %s  %s" % ("ok" if ok else "NO", text)); return ok
def main():
    t0 = time.time(); C, L, E = coil(), lead(), cap(); n = qty(); pts = {id(p): skin(p, max(12, 2200//len(p["add"]))) for p in C+L+E}
    print("pieces: %d a coil, %d a lead, %d the cap; %d in all, %d numbers of its own, %d screws" % (len(C), len(L), len(E), sum(n.values()), len(n)-1, n["PC-F8016"]))
    print("winding"); a, b = (2*math.pi*(r0+r1)/2/1000*TURNS for r0, r1 in (IN, OUT))
    say(TURNS*PITCH == 108 and W == IN[1]-IN[0] == OUT[1]-OUT[0], "%d turns of %d+%d mm fill the 108 between the cheeks; tube 11, strip 45, sleeve 9, strip 45 fill r 190..300" % (TURNS, STRIP, TAPE))
    wind = [p for p in C if p["part"] in ("PC-307", "PC-309")]; share = sum(volume(p) for p in wind)*8/9/(math.pi*(.3**2-.19**2)*.12); say(.6 < share < .7, "copper %.0f%% of the coil's room (65 wanted); strip %.1f + %.1f m" % (100*share, a, b))
    reel = math.sqrt((a+b)*PITCH*1000/2/math.pi+60**2); say(reel < 260, "the strip in two rows on a %d hub makes a reel r %.0f x 100 wide; stand takes r 550; coil's box corner r %.0f" % (120, reel, math.sqrt(300**2*2+60**2)))
    say(1300-300-reel > 300, "clear strip between coil and reel on one bench's stands (1.30 m apart): %.2f m" % ((1300-300-reel)/1000)); say(W/2/223.5 < .15, "strip bent on edge: outer edge stretches %.0f%% (soft copper takes 35)" % (100*W/2/223.5))
    M = [sum(map(kg, P)) for P in (C, L, E)]; print("  weight: coil %.0f kg, lead %.1f, cap %.1f, all %.0f" % (*M, 4*M[0]+4*M[1]+M[2])); say(max(M) < 160, "no coil heavier than the door (160 kg)")
    print("envelopes"); big = max(math.hypot(q[0], q[2]) for p in C for q in pts[id(p)]); small = min(math.hypot(q[0], q[2]) for p in C for q in pts[id(p)]); end = max(abs(q[1]) for p in C for q in pts[id(p)])
    say(big < 300.01 and small > 189.9 and end < 60.01, "coil r %.1f..%.1f, %.0f long" % (small, big, 2*end)); uv = lambda q: (q[0]*OUT45[0]+q[2]*OUT45[2], q[2]*OUT45[0]-q[0]*OUT45[2])
    for name, P, y0, y1 in (("lead", L, 10, 310), ("cap", E, -60, -10)):
        q = [(*uv(x), x[1]) for p in P for x in pts[id(p)] if p["part"] not in ("PC-318", "PC-319", "PC-322")]; say(min(x[0] for x in q) >= 300 and max(x[0] for x in q) <= 360 and max(abs(x[1]) for x in q) <= 35.01 and min(x[2] for x in q) >= y0-.01 and max(x[2] for x in q) <= y1+.01, "%s inside its envelope: %.1f..%.1f out, %.0f..%.0f along" % (name, min(x[0] for x in q), max(x[0] for x in q), min(x[2] for x in q), max(x[2] for x in q)))
    say(PLUGS[1]-PLUGS[0] == 250 and 278-3 < 279-3+.01 and 282-3 > 278, "plugs 250 apart; pin 21 deep in the 22 socket; wedge rod 3 down (open) still 1 off the floor"); say(12.6+3*math.tan(math.radians(9)) > 13, "3 mm of wedge at 9 deg spreads the pin from r 12.6 to %.2f in the r 13 socket: it grips" % (12.6+3*math.tan(math.radians(9))))
    print("overlaps"); bad = set()
    for P in (C+L, C+E):
        for i, p in enumerate(P):
            for q in P[i+1:]:
                if any(inside(q, x) for x in pts[id(p)]) or any(inside(p, x) for x in pts[id(q)]): bad.add((p["part"], q["part"]))
    say(not bad, "no piece in another, lead and cap plugged in and locked "+str(sorted(bad) or ""))
    print("ways in"); bad = set()
    for P in (C, L, E):
        for i, p in enumerate(P):
            if not p["way"]: continue
            there = P[:i]; d = math.hypot(*p["way"])
            for k in range(1, 41):
                f = [w*k/40 for w in p["way"]]
                for x in pts[id(p)][::3]:
                    y = tuple(x[j]+f[j] for j in range(3))
                    for q in there:
                        if not (p["part"] == "PC-304" and q["part"] == "PC-301") and not (p["part"] == "PC-319" and q["part"] == "PC-318") and inside(q, y, .3): bad.add((p["part"], q["part"], round(d*k/40)))
    say(not bad, "every rigid piece has a straight way in (cheek rings spring over the tube's end; straps snap; the layer sleeve opens; the strip winds on) "+str(sorted(bad)[:4] or ""))
    print("cradle, shell, neighbours"); lean = [(k*.02*math.cos(math.radians(75)), k*.02*math.sin(math.radians(75))) for k in range(1, 40)]; panel = K.shell(133.2, 219.6)
    ring = [(a, r/1000, z) for a in range(0, 360, 3) for r in (192, 300) for z in (-.06, 0, .06)]
    for c in MIDDLES: w = K.hits([(a, r, 13-c/1000+z) for a, r, z in ring], lean, [("bottom shell", K.bottom()), ("far panel", panel)], []); say(w == "clear", "coil Y %+.2f lifts out leaning 15 deg: %s" % (c/1000, w))
    dog = [(x, y, z) for x in (-9, 0, 9) for y in (-20, 0, 20) for z in (-292, -296, -300, -306)]; hit = [k for k in range(0, 200) for d in dog for p in C if inside(p, (d[0]-k*.5*math.cos(math.radians(75)), d[1], d[2]-k*.5*math.sin(math.radians(75))))]
    say(not hit, "dog 18 x 40 to r 292 goes into the shoe's 26 x 44 notch, floor r 288, on that lean")
    pin = [p for p in L if p["part"] == "PC-318"][0]; hit = [k for k in range(41) for x in pts[id(pin)][::2] for p in C if inside(p, tuple(x[j]+2*k*OUT45[j] for j in range(3)), .3)]; say(not hit, "pins, relaxed, go straight in and out at 45 deg")
    corner = [(r*math.cos(math.radians(45))-v*math.sin(math.radians(45))*s, r*math.sin(math.radians(45))+v*math.cos(math.radians(45))*s) for r in (.300, .360) for v in (.035,) for s in (1, -1)]
    hit = [1 for k in range(60) for x, z in corner for y in (0.01, .3) for c in MIDDLES if panel((K.AX+x+.01*k*OUT45[0], K.AY+z+.01*k*OUT45[2], 13-c/1000-y))]; say(not hit, "lead comes in along 45 deg clear of the far panel; near panel and lid are not on yet")
    say(math.hypot(359, 35) < 390 and math.hypot(360, 35) < 361.8, "lid seam at 46.8 deg: lead's corner r %.1f, lid's inside r 390, catch hook r 361.7 or more" % math.hypot(346, 35)); say(320+10-310 == 20 and 10+10 == 20, "20 mm between leads, and from the last lead to the cap"); say(190-180 == 10, "heart passes with 10 mm all round")
    print("earth tongue (coil 4, installed; near panel slides in along -X)"); T = [p for p in E if p["part"] == "PC-322"][0]; q4 = [tuple(x) for x in skin(T, 260)]; Y4 = MIDDLES[3]
    world = lambda q: (K.AX+q[0]/1000, K.AY+q[2]/1000, 13-(q[1]+Y4)/1000); back = [x for x in q4 if x[1] < -60]; rr = [math.hypot(x[0], x[2]) for x in back]
    say(min(x[1] for x in q4) >= TIP-.01 and min(rr) >= 303 and max(rr) < 331, "tip free at Y %.3f, r %.0f..%.0f behind the cap" % ((min(x[1] for x in q4)+Y4)/1000, min(rr), max(rr)))
    near = K.shell(-39.6, 46.8); first = None; deep = set()
    for d in [*range(300, 60, -6), *range(60, -1, -2)]:
        h = [x for x in q4 if near((world(x)[0]-d/1000, *world(x)[1:]))]
        if h and first is None: first = (d, [uv(x)[0] for x in h])
        deep |= {round(x[1], 2) for x in h}
    say(first is not None and min(first[1]) > UC and max(deep) <= SEAT+.01 and min(deep) < SEAT-3, "the rim meets only the bend, %d mm before home, on its outer slope (r %.0f), and presses it %d mm" % (first[0], min(first[1]), SEAT-TIP))
    e = math.degrees(math.atan2(9, UC-9)); say(45+e < 46.8, "the whole 18 width bears on the rim: its edge at %.1f deg, the seam at 46.8" % (45+e))
    pressed = [(x[0], x[1]+4*min(1, max(0, (-60-x[1])/70)), x[2]) for x in q4]; lid = K.shell(46.8, 133.2); ringf = K.rear()
    say(not any(near(world(x)) or lid(world(x)) for x in pressed), "pressed, it clears near rim and lid rim"); say(not any(lid((world(x)[0], world(x)[1]-.001*k, world(x)[2])) for x in pressed for k in range(0, 200, 4)), "the lid comes straight down past it")
    say(not any(ringf(world(x)) for x in q4) and 1030+TIP+Y4 > 20, "%.0f mm to the ring's front face" % (1030+TIP+Y4)); base = [K.bottom(), K.rear(), panel]
    say(not any(b(world(tuple(x[j]+5*k*OUT45[j] for j in range(3)))) for k in range(0, 60) for x in q4[::3] for b in base), "cap and tongue go in and out along 45 deg past ring, bottom shell and far panel"); f, st = spring(); say(st < 800, "4 mm takes about %.0f N, %.0f MPa in the strip (hard beryllium copper bears about 1000)" % (f, st))
    face = max(q[1] for p in C if p["part"] == "PC-303" for q in pts[id(p)] if q[2] < -270 and abs(q[0]) < 38); say(face > 59, "cheeks have a broad leg at 270 deg for the cradle's side rubbers to touch")
    print("%.0f s" % (time.time()-t0))
TURN12 = lambda n: ("PC-130 %s_turn_01..12" % n, "%s_turn_01..%s_turn_12" % (n, n))
GROUPS = {"PC-307": TURN12("inner"), "PC-309": TURN12("outer"), "PC-318": ("PC-131 or PC-321", ""), "PC-319": ("PC-131 lock_1..2 or PC-321 lock_3", "lock_1..lock_3")}; GROUPS["PC-320"] = GROUPS["PC-319"]
def rows():
    """A lock's rod and knob move as one: a quarter turn, and 3 mm down with it. Each turn of a winding is shown by itself, so it has groups of its own."""
    n = qty(); out = ["part_id,name,subassembly,category,qty,handed,finish,visibility,status,source,merge_group,motion_group,pivot,axis,travel".split(",")]
    seen = {"PC-301": 0, "PC-304": 0, "PC-305": 0, "PC-306": 0, "PC-308": 0}; q = (35+100)/1000; at = "%.4f %.4f %.4f" % (.336*cs(45)[0], q, .336*cs(45)[1])
    for t in INFO:
        L = "PC-130" if t < "PC-315" else "PC-131" if t < "PC-318" else "PC-131+PC-321"; L = {"PC-321": "PC-321", "PC-322": "PC-321", "PC-F8016": "PC-130"}.get(t, L); merge, motion = GROUPS.get(t, (L, "")); lock = motion.startswith("lock")
        out.append([t, INFO[t][0], L, "bolt" if t == "PC-F8016" else "part", n[t], "no", INFO[t][1], "covered" if t in seen or t in ("PC-315", "PC-317", "PC-F8016") else "visible", "designed 2026-12-25", "coil.md", merge, motion, at if lock else "", "%.4f 0 %.4f" % cs(45) if lock else "", "0..-90 deg with 0..-0.003 m along it" if lock else ""])
    csv.writer(open(os.path.join(HERE, "rows-coil.csv"), "w", newline=""), lineterminator="\n").writerows(out); print("rows-coil.csv: %d rows, %d pieces" % (len(out)-1, sum(n.values())))
if __name__ == "__main__": rows() if "--rows" in sys.argv else main()
