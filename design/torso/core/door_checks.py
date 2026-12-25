#!/usr/bin/env python3
"""PC-150, the pressure door, piece by piece: do its 200 pieces fit, go in, and move? Plain geometry, no game.
Run: python3 design/torso/core/door_checks.py

Millimetres on the door: x right and y up from behind, d the depth behind the seat (Y = -1.06 - d/1000).
A piece is a function of (u, w, d) in its own frame: u outwards along its angle, w across, anticlockwise.
"""
import csv, math, os, random
import core_checks as K
HERE = os.path.dirname(os.path.abspath(__file__)); hyp, cos, sin, rad = math.hypot, math.cos, math.sin, math.radians
LATCH = [22.5+45*k for k in range(8)]; TURN = K.UP-K.SHUT
ANCHOR, PIN, DEAD = 92, 26, 51                             # snatch struts: fixed pins' radius, crank pins' radius, dead centre in degrees short of shut
SLOT, ROLLER = 5.25, 5                                     # half width of the disc's slots; radius of the bolts' rollers
RETURN = dict(wire=2.5, dia=31.5, turns=10, free=147)      # return spring: 106 long drawn, 56 home
STRUT = dict(wire=2.5, dia=12.5, turns=14, free=66)        # snatch spring
draw = lambda t: 1000*K.bolt(t)                            # mm a bolt stands back, t degrees short of shut

def ring(u, w, a, b): return a < hyp(u, w) < b
def tube(p, q, a, b): return a <= hyp(p, q) < b
def sect(u, w, a, b, h): return u > 0 and a < hyp(u, w) < b and abs(math.degrees(math.atan2(w, u))) < h
def hull(u, w, r0, c, r1):
    """Two circles, r0 in the middle and r1 at c along u, and the straight sides that join them (both ways along u)."""
    u = abs(u); w = abs(w); s = (r0-r1)/c; k = math.sqrt(1-s*s)
    if u*k-w*s < 0: return hyp(u, w) < r0
    if (u-c)*k-w*s > 0: return hyp(u-c, w) < r1
    return u*s+w*k < r0
def cone(r, d, head, depth, shank, end, top=0): return top <= d < end and r < max(shank, head-(d-top) if d-top < depth else 0)
def screw(r, h, head, tall, shank, long): return -tall < h <= 0 and r < head or 0 < h < long and r < shank   # h from under the head
def turn(x, y, a): c, s = cos(rad(a)), sin(rad(a)); return x*c+y*s, y*c-x*s

RIM_DOWEL, RIM_SCREW = (361, 14.6), (372, 16.4)
def holes(u, w, d, pair):
    q = [(rr*cos(rad(a)), rr*sin(rad(a))) for rr, a in (RIM_DOWEL, (RIM_DOWEL[0], -RIM_DOWEL[1]))]
    s = [(RIM_SCREW[0]*cos(rad(a)), RIM_SCREW[0]*sin(rad(a))) for a in ((RIM_SCREW[1], -RIM_SCREW[1]) if pair else (0,))]
    return any(hyp(u-a, w-b) < 6 and 7.5 < d < 33 for a, b in q) or any(cone(hyp(u-a, w-b), d, 12, 7, 6, 40) for a, b in s)
def plate(x, y, d):
    r = hyp(x, y)
    if r >= 395 or not 0 < d < (32 if r < 36 else 20) or r < 31: return False
    if x > 0 and abs(y) < 80 and r > 345: return False
    if 240 < r < 270 and d < 10 or 153 < r < 180 and d < 8: return False
    u, w = turn(x, y, 67.5)
    if d < 14 and hull(u, w, 41, ANCHOR, 10.5): return False
    if d < 19 and hyp(abs(u)-ANCHOR, w) < 6: return False
    if any(hyp(r*cos(rad(b))-88, r*sin(rad(b))) < 4 and d < 8 for b in [math.degrees(math.atan2(w, u))-c for c in (60, 120, 240, 300)]): return False
    a = math.degrees(math.atan2(y, x)); k = round(a/45)*45; u, w = turn(x, y, k)
    if 105 < r < 150 and (d < 3 or abs(a-k) < 18 and d < 17 and r > 106.5 or abs(a-k) < 15 and r > 110): return False
    if r > 350 and holes(u, w, d, k in (0, 180, -180)): return False
    j = math.floor(a/45)*45+22.5; u, w = turn(x, y, j)
    if cone(hyp(u-130, w), d, 8, 4, 4, 16): return False
    return not (288 < u < 332 and abs(w) < 32 and d > 18 or hyp(u-310, abs(w)-25.3) < 4 and d > 8)
def rim(u, w, d, pair=False):
    r = hyp(u, w); a = 22.5-math.degrees(math.atan2(abs(w), u))
    return 350 < r < 395 and 20 < d < 80 and r*sin(rad(a)) > 20 and not holes(u, w, d, pair)
def bar_block(u, w, d):
    if 325 < u < 345 and abs(w) < 100 and 20 < d < 60: return hyp(abs(w)-62, d-40) > 6 and not holes(u, w, d, True)
    return (rim(u, w, d, True) or 345 <= u and hyp(u, w) <= 350 and 80 < abs(w) < 100 and 20 < d < 60 and not holes(u, w, d, True)) and not (abs(w) < 80 and hyp(u, w) > 345)
def hinge_block(u, w, d):
    y = abs(w)
    if 115 < y < 165 and hyp(u, w) > 393: return False      # eased, or it passes the ring's rear edge by half a millimetre
    if not rim(u, w, d, True) or y < 45 and d > 40 and hyp(u, w) > 388 or 45 < y < 122 and d > 35 and u > 366: return False
    h = min(hyp(y-64.5, d-57.5), hyp(y-102.5, d-57.5)); return h > 13 if u < 350 else h > 6
def grab_bar(u, w, d):
    y = abs(w)
    return (y < 62 and hyp(u-375, d-40) < 14 or 345 < u < 375 and hyp(y-62, d-40) < 14 or math.dist((u, y, d), (375, 62, 40)) < 14) and not (u < 363 and hyp(y-62, d-40) < 6)
def barrel(u, w, d):                                       # w from the barrel's own middle
    if abs(w) > 38.5: return False
    h = hyp(u-420, d-60)
    if h < 8.25 or d > 60 and abs(u-420) < 4.5 and 9.5 < abs(w) < 26.5: return False
    return h < 25 or 366 < u < 420 and 35 < d < 80 and not (hyp(abs(w)-19, d-57.5) < 6 and u < 388)
def glass(u, w, d, back=False): e = d-14 if back else 6-d; return 0 < e <= 3 and sect(u, w, 107.5, 149, 17.5) or 3 < e < 6 and sect(u, w, 110.2, 149, 14.9)
def gasket(u, w, d): return 3 < d < 17 and sect(u, w, 106.5, 150, 18) and not (sect(u, w, 107.5, 149, 17.5) if d < 6 or d > 14 else sect(u, w, 112, 146, 13.5))
def frame(u, w, d): return 0 < d < 3 and sect(u, w, 105.2, 150, 22.3) and not sect(u, w, 110, 150, 15) and all(hyp(u-130*cos(rad(22.5)), abs(w)-130*sin(rad(22.5))) > 8-d for _ in (0,))
def guide(u, w, d): y = abs(w); return 288 < u < 332 and 18 < d < (64 if y < 18.5 else 28) and y < 32 and hyp(w, d-40) > 15 and hyp(u-310, y-25.3) > 4
def latch_bolt(u, w, d): h = hyp(w, d-40); return (214 < u <= 382.2 and h < 12 or 382.2 < u < 437 and h < (18 if u < 423 else 18-(u-423)/2)) and not (hyp(u-223, w) < 6 and d < 46)      # the dowel's hole, blind, from the door's side
def tail(u, w, d):
    h = hyp(w, d-40)
    if 210 < u < 232: return (h < 18 or abs(w) < 14 and 20.5 < d < 40) and not (u > 214 and h < 12) and not (hyp(u-223, w) < 6 and d < 40)
    return 22 < d < 34 and abs(w) < 7 and 95 < u <= 210 and hyp(u-95, w) > 4 or 22 < d < 34 and 4 < hyp(u-95, w) < 7
def follower(u, w, d): return hyp(u-95, w) < (4 if d < 34 else ROLLER) and 22.5 < d < 50
PATH = [[(((95-draw(t/2))*cos(rad(45*k-t/2)), (95-draw(t/2))*sin(rad(45*k-t/2)))) for t in range(int(2*TURN)+1)] for k in range(8)]   # slots, in the frame of a bolt with the disc home
FAN = [p for q in PATH for p in q]
def disc(u, w, d):                                         # frame along the lever: home at -22.5
    r = hyp(u, w)
    if not 36 < d < 50 or not 30 < r < 106 or d < 40 and r < 35 or u < 0 and r < 36 and abs(w) < 8: return False
    k = math.degrees(math.atan2(w, u)); return all(math.dist((r*cos(rad(k+45*j)), r*sin(rad(k+45*j))), p) > SLOT for j in (0,) for p in FAN if abs(hyp(*p)-r) < SLOT)
def shaft(u, w, d):
    r = hyp(u, w)
    if d < 25 and r < 6 or 41 < d and abs(w) < 8 and u < -22.5 or 50.2 < d < 53.2 and r > 28.5: return False
    return 8 < d <= 13.5 and r < 18 and abs(turn(u, w, 90-DEAD)[0]) < 14 or any(a < d <= b and r < c for a, b, c in ((13.5, 36, 26), (36, 40, 35), (40, 58, 30), (58, 194, 27), (194, 218, 25)))
def boss(u, w, d):
    r = hyp(u, w); s = hyp(u-57, abs(w)-14)
    if not 27 < r < 75 or not 58 < d < 204 or u < 0 and abs(w) < 8 and r < 36 or d > 194 and r < 45.5: return False
    return not (38 < u and abs(w) < 25 and 140 < d < 180) and not (s < (9.5 if d < 128 else 6) and d < 180)
def arm(u, w, d):
    if 38 < u and hyp(u, w) <= 75: return abs(w) < 25 and 140 < d < 180 and not (hyp(u-57, abs(w)-14) < 6 and d < 178)
    if hyp(u, w) > 75 and 0 < u <= 250: h = 1000*K.arm(u/1000); return abs(w) < h and 130 < d < 190 and not (92 < u < 234 and abs(w) < h-16 and d > 154)
    return 250 < u < 402 and hyp(w, d-175) < 17 or 402 <= u < 413 and hyp(w, d-175) < 15
def grip_ring(u, w, d): h = hyp(w, d-175); return 0 < u < 28.8 and 23.2 < h < (31 if u < 20 else 27.5)
def hexed(u, w): return max(abs(u*cos(rad(60*k))+w*sin(rad(60*k))) for k in range(3)) < 38.1
def eye(u, w, d, r, hole): return hole <= hyp(u, w) < r and -.5 < d < 7.9

# id: (name, count, box in its own frame (u0,u1,w0,w1,d0,d1), shape)
S = {
 "PC-501": ("Door plate", 1, (-395, 395, -395, 395, 0, 32), plate),
 "PC-502": ("Rim block", 6, (320, 395, -140, 140, 20, 80), rim),
 "PC-503": ("Grab-bar block", 1, (320, 395, -140, 140, 20, 80), bar_block),
 "PC-504": ("Hinge block", 1, (320, 395, -140, 140, 20, 80), hinge_block),
 "PC-505": ("Door grab bar", 1, (345, 389, -76, 76, 26, 54), grab_bar),
 "PC-506": ("M12 x 40 flush screw", 10, (360, 384, -12, 12, 0, 40), lambda u, w, d: cone(hyp(u-372, w), d, 12, 7, 6, 40)),
 "PC-507": ("Hinge barrel", 2, (366, 445, -38.5, 38.5, 35, 85), barrel),
 "PC-508": ("Hinge pin", 4, (412, 428, 14.5, 46.5, 52, 68), lambda u, w, d: 14.5 < w < 46.5 and hyp(u-420, d-60) < 8 and not (hyp(u-420, w-22) < 4 and d > 54)),
 "PC-509": ("Hinge spring", 2, (412.5, 427.5, -14.5, 14.5, 52.5, 67.5), lambda u, w, d: abs(w) < 14.5 and tube(u-420, d-60, 5.9, 7.5)),
 "PC-510": ("Finger stud", 4, (413, 427, 15, 29, 54, 96), lambda u, w, d: 54 < d < 96 and hyp(u-420, w-22) < (4 if d < 86 else 7)),
 "PC-511": ("Window glass", 16, (100, 150, -46, 46, 0, 20), glass),
 "PC-512": ("Window gasket", 8, (100, 150, -48, 48, 3, 17), gasket),
 "PC-513": ("Window frame", 8, (95, 150, -58, 58, 0, 3), frame),
 "PC-514": ("Outer seal", 1, (-266, 266, -266, 266, -3, 10), lambda u, w, d: -3 < d < 10 and ring(u, w, 244, 266)),
 "PC-515": ("Heart rubber", 1, (-178, 178, -178, 178, -10, 8), lambda u, w, d: -10 < d < 8 and ring(u, w, 155, 178)),
 "PC-520": ("Guide block", 8, (288, 332, -32, 32, 18, 64), guide),
 "PC-521": ("Guide bush", 8, (288, 332, -15, 15, 25, 55), lambda u, w, d: 288 < u < 332 and tube(w, d-40, 12, 15)),
 "PC-522": ("Latch bolt", 8, (214, 437, -18, 18, 22, 58), latch_bolt),
 "PC-523": ("Return spring", 8, (232, 288, -17, 17, 23, 57), lambda u, w, d: tube(w, d-40, 14.5, 17)),
 "PC-524": ("Bolt tail", 8, (88, 232, -18, 18, 20.5, 58), tail),
 "PC-525": ("Cam follower", 8, (90, 100, -5, 5, 22.5, 50), follower),
 "PC-530": ("Shaft bush", 1, (-36, 36, -36, 36, 13.5, 35.5), lambda u, w, d: 13.5 < d < 35.5 and ring(u, w, 26, 31 if d < 32 else 36)),
 "PC-531": ("Lever shaft", 1, (-35, 35, -35, 35, 8, 218), shaft),
 "PC-532": ("Long key", 1, (-34.7, -22.5, -8, 8, 41, 191), lambda u, w, d: -34.7 < u < -22.5 and abs(w) < 8 and 41 < d < 191),
 "PC-533": ("Slotted disc", 1, (-106, 106, -106, 106, 36, 50), disc),
 "PC-534": ("Retaining ring", 1, (-37, 37, -37, 37, 50.2, 53.2), lambda u, w, d: 50.2 < d < 53.2 and ring(u, w, 28.5, 37) and not (u < 0 and abs(w) < 9)),
 "PC-540": ("Snatch crank", 1, (-35, 35, -35, 35, -.5, 13.4), lambda u, w, d: 8 < d < 13.4 and hull(u, w, 21.5, PIN, 7.5) and (abs(u) > 14 or hyp(u, w) > 18) or -.5 < d <= 8 and hyp(abs(u)-PIN, w) < 5),
 "PC-541": ("Shaft end cap", 1, (-17, 17, -17, 17, 0, 8), lambda u, w, d: 0 < d < 8 and hyp(u, w) < 17 and not cone(hyp(u, w), d, 12, 7, 6, 25)),
 "PC-542": ("Strut rod", 2, (-8, 54, -8, 8, -.5, 11), lambda u, w, d: eye(u, w, d, 8, 5) or 10 < u < 12 and hyp(w, d-4) < 7 and d < 7.9 or 7 < u < 54 and hyp(w, d-4) < 3),
 "PC-543": ("Strut tube", 2, (-9.5, 54, -9.5, 9.5, -.5, 11), lambda u, w, d: eye(u, w, d, 9.5, 6) or 9.5 < u < 11.5 and hyp(w, d-4) < 7 and hyp(w, d-4) > 3.2 or 11.5 <= u < 54 and tube(w, d-4, 3.2, 4.8)),
 "PC-544": ("Strut spring", 2, (12, 66.8, -7.5, 7.5, -3.5, 11.5), lambda u, w, d: 12 < u and tube(w, d-4, 5, 7.5)),
 "PC-545": ("Front cover", 1, (-104, 104, -104, 104, -8, 0), lambda u, w, d: -8 < d < 0 and hyp(u, w) < 104 and not (d > -4 and hull(u, w, 41.5, ANCHOR, 10.5)) and not (d > -6 and hyp(abs(u)-ANCHOR, w) < 6)
            and not any(cone(hyp(u-88*cos(rad(c)), w-88*sin(rad(c))), d, 8, 4, 4, 8, -8) for c in (60, 120, 240, 300))),
 "PC-550": ("Lever boss", 1, (-75, 75, -75, 75, 58, 204), boss),
 "PC-551": ("Lever arm", 1, (38, 413, -50, 50, 130, 192), arm),
 "PC-552": ("Grip sleeve", 1, (250, 402, -31, 31, 144, 206), lambda u, w, d: 250 < u < 402 and tube(w, d-175, 17.2, 31 if u < 258 else 23)),
 "PC-553": ("Grip ring", 5, (0, 28.8, -31, 31, 144, 206), grip_ring),
 "PC-554": ("Grip collar", 1, (402, 415, -35, 35, 140, 210), lambda u, w, d: 402 < u < 415 and hyp(w, d-175) < 35 and not (u < 413 and hyp(w, d-175) < 15)),
 "PC-555": ("Lock washer", 1, (-44, 44, -44, 44, 194, 206), lambda u, w, d: 194 < d < 197 and (ring(u, w, 25.2, 44) or -26 < u < -23 and abs(w) < 7) or 197 <= d < 206 and 38.2 < u < 41 and abs(w) < 12),
 "PC-556": ("Lever nut", 1, (-44, 44, -44, 44, 197, 220), lambda u, w, d: 197 < d < 220 and hexed(u, w) and hyp(u, w) >= 25),
}
SHARED = {"PC-D12025": ("12 x 25 dowel pin", 26), "PC-F8016": ("M8 x 16 flush screw", 12), "PC-F12025": ("M12 x 25 flush screw", 1), "PC-H8020": ("M8 x 20 screw", 16),
          "H-12040": ("M12 x 40 screw", 6), "W-12": ("M12 washer", 6), "H-12050": ("M12 x 50 screw", 2)}
# page: what is fitted on it. A number in brackets was counted on an earlier page.
PAGES = [
 ("Hinge barrels", {"PC-507": 2, "PC-509": 2, "PC-508": 4, "PC-510": 4}),
 ("Plate and rim", {"PC-501": 1, "PC-502": 6, "PC-D12025": 12}),
 ("Grab bar", {"PC-503": 1, "PC-505": 1, "W-12": 2, "H-12040": 2, "PC-D12025": 2}),
 ("Hinge side", {"PC-504": 1, "W-12": 4, "H-12040": 4, "PC-D12025": 2}),
 ("First latch", {"PC-520": 1, "PC-521": 1, "PC-522": 1, "PC-523": 1, "PC-524": 1, "PC-D12025": 1, "PC-525": 1, "PC-H8020": 2}),
 ("Seven guides", {"PC-520": 7, "PC-521": 7}),
 ("Seven tails", {"PC-524": 7, "PC-525": 7}),
 ("Bolts and springs", {"PC-522": 7, "PC-523": 7, "PC-D12025": 7}),
 ("Round the clock", {"PC-H8020": 14}),
 ("Lever shaft", {"PC-530": 1, "PC-531": 1, "PC-532": 1}),
 ("Slotted disc", {"PC-533": 1, "PC-534": 1}),
 ("Rim screws", {"PC-506": 10}),
 ("First window", {"PC-511": 2, "PC-512": 1, "PC-513": 1, "PC-F8016": 1}),
 ("Snatch springs", {"PC-540": 1, "PC-541": 1, "PC-F12025": 1, "PC-D12025": 2, "PC-542": 2, "PC-543": 2, "PC-544": 2}),
 ("Glass and gaskets", {"PC-511": 14, "PC-512": 7}),
 ("Window frames", {"PC-513": 7, "PC-F8016": 7}),
 ("Two rubbers", {"PC-514": 1, "PC-515": 1}),
 ("Front cover", {"PC-545": 1, "PC-F8016": 4}),
 ("Lever arm", {"PC-550": 1, "PC-551": 1, "H-12050": 2}),
 ("Grip", {"PC-552": 1, "PC-553": 5, "PC-554": 1}),
 ("Lever on", {"PC-555": 1, "PC-556": 1}),
 ("Bench test", {})]

def strut(t):
    """Length between a strut's two pins, and the crank arm it works on, t degrees short of shut."""
    p = rad(DEAD-t); L = math.sqrt(ANCHOR**2+PIN**2-2*ANCHOR*PIN*cos(p)); return L, ANCHOR*PIN*sin(p)/L
def rate(s): return 79000*s["wire"]**4/(8*s["dia"]**3*s["turns"])
def solid(s): return (s["turns"]+2)*s["wire"]
def stress(s, F): c = s["dia"]/s["wire"]; return 8*F*s["dia"]/(math.pi*s["wire"]**3)*((4*c-1)/(4*c-4)+.615/c)

def pieces(t):
    """Every solid of the door with the lever t degrees short of shut: (id, angle, slide along u, slide along w, box, shape, group)."""
    out = []; add = lambda i, a=0, s=0, y=0, f=None, box=None, g="door": out.append((i, a, s, y, box or S[i][2], f or S[i][3], g))
    lev, back, L = K.SHUT+t, -draw(t), strut(t)[0]
    add("PC-501"); add("PC-503"); add("PC-504", 180); add("PC-505"); add("PC-514"); add("PC-515"); add("PC-530")
    for k in range(8):
        a = 45*k; a2 = a+22.5; add("PC-512", a); add("PC-513", a)
        for b in (0, 1): add("PC-511", a, f=lambda u, w, d, b=b: glass(u, w, d, b))
        add("PC-F8016", a2, box=(122, 138, -8, 8, 0, 16), f=lambda u, w, d: cone(hyp(u-130, w), d, 8, 4, 4, 16))
        if k % 4: add("PC-502", a); add("PC-506", a)
        else: [add("PC-506", a+s*RIM_SCREW[1]) for s in (-1, 1)]
        for s in (-1, 1):
            add("PC-D12025", a+s*RIM_DOWEL[1], box=(355, 367, -6, 6, 7.5, 32.5), f=lambda u, w, d: hyp(u-361, w) < 6)
            add("PC-H8020", a2, y=s*25.3, box=(303.5, 316.5, -6.5, 6.5, 8, 36), f=lambda u, w, d: screw(hyp(u-310, w), 28-d, 6.5, 8, 4, 20))
        add("PC-520", a2); add("PC-521", a2); g = "latch_%d" % (k+1)
        for i in ("PC-522", "PC-524", "PC-525"): add(i, a2, back, g=g)
        add("PC-D12025", a2, back, box=(217, 229, -6, 6, 21, 46), f=lambda u, w, d: hyp(u-223, w) < 6, g=g)
        add("PC-523", a2, box=(232+back, 288, -17, 17, 23, 57), g=g)
    for s in (-1, 1):
        add("PC-507", 180, y=s*83.5); add("PC-509", 180, y=s*83.5)
        for e in (0, 1):
            for i in ("PC-508", "PC-510"):
                b = S[i][2]; add(i, 180, y=s*83.5, box=b if e else (b[0], b[1], -b[3], -b[2], b[4], b[5]), f=S[i][3] if e else lambda u, w, d, i=i: S[i][3](u, -w, d))
            y = s*(64.5 if e else 102.5)
            add("H-12040", 180, y=y, box=(335.5, 387.5, -9, 9, 48.5, 66.5), f=lambda u, w, d: screw(hyp(w, d-57.5), u-347.5, 9, 12, 6, 40))
            add("W-12", 180, y=y, box=(347.5, 350, -12, 12, 45.5, 69.5), f=lambda u, w, d: 6 < hyp(w, d-57.5) < 12)
        add("H-12040", 0, y=s*62, box=(310.5, 362.5, -9, 9, 31, 49), f=lambda u, w, d: screw(hyp(w, d-40), u-322.5, 9, 12, 6, 40))
        add("W-12", 0, y=s*62, box=(322.5, 325, -12, 12, 28, 52), f=lambda u, w, d: 6 < hyp(w, d-40) < 12)
    for i in ("PC-531", "PC-532", "PC-533", "PC-534", "PC-550", "PC-551", "PC-552", "PC-554", "PC-555", "PC-556"): add(i, lev, g="lever")
    for k in range(5): add("PC-553", lev, 258+28.8*k, g="lever")
    for s in (-1, 1): add("H-12050", lev, y=s*14, box=(48, 66, -9, 9, 116, 178), f=lambda u, w, d: screw(hyp(u-57, w), d-128, 9, 12, 6, 50), g="lever")
    add("PC-545", 67.5); add("PC-540", 67.5+t-DEAD, g="lever"); add("PC-541", g="lever")
    add("PC-F12025", box=(-12, 12, -12, 12, 0, 25), f=lambda u, w, d: cone(hyp(u, w), d, 12, 7, 6, 25), g="lever")
    for c in (60, 120, 240, 300): add("PC-F8016", 67.5+c, box=(80, 96, -8, 8, -8, 8), f=lambda u, w, d: cone(hyp(u-88, w), d, 8, 4, 4, 8, -8))
    for s in (0, 180):
        add("PC-D12025", 67.5+s, box=(86, 98, -6, 6, -6, 19), f=lambda u, w, d: hyp(u-ANCHOR, w) < 6)
        p = (PIN*cos(rad(t-DEAD)), PIN*sin(rad(t-DEAD))); q = (ANCHOR, 0); a = math.degrees(math.atan2(-p[1], ANCHOR-p[0]))
        for i, o, b in (("PC-542", p, a), ("PC-543", q, a+180), ("PC-544", p, a)):
            su, sw = turn(o[0], o[1], b)                   # the pin in the strut's own frame
            add(i, 67.5+s+b, su, sw, g="strut", box=(12, L-11.5, *S[i][2][2:]) if i == "PC-544" else None)
    return out
def local(p, x, y): u, w = turn(x, y, p[1]); return u-p[2], w-p[3]
def world(p, u, w): return turn(u+p[2], w+p[3], -p[1])
def within(p, x, y, d):
    b = p[4]
    if not b[4] <= d <= b[5]: return False
    u, w = local(p, x, y); return b[0] <= u <= b[1] and b[2] <= w <= b[3] and p[5](u, w, d)
def holds(part, X, Y, Z, t=0, slack=.5):
    """For the models' own check: is this point (metres, in the robot) inside a piece of that number, or within `slack` mm of it? Lever t degrees short of shut."""
    if t not in PLACED: PLACED[t] = pieces(t)
    x, y, d = 1000*X, 1000*Z, -1000*Y-1060; s = slack; near = [(0, 0, 0), (s, 0, 0), (-s, 0, 0), (0, s, 0), (0, -s, 0), (0, 0, s), (0, 0, -s)]+[(a*s*.7, b*s*.7, 0) for a in (1, -1) for b in (1, -1)]
    return any(p[0] == part and within(p, x+a, y+b, d+c) for p in PLACED[t] for a, b, c in near)
PLACED = {}
def cloud(p, n, rnd):
    b = p[4]; out = []
    for _ in range(12*n):
        u, w, d = [rnd.uniform(b[2*i], b[2*i+1]) for i in range(3)]
        if p[5](u, w, d): out.append((*world(p, u, w), d))
        if len(out) >= n: break
    return out
def clashes(P, n, rnd, only=None, shift=(0, 0, 0), against=None):
    bad = {}
    for p in P:
        if only and not only(p): continue
        c = cloud(p, n, rnd)
        for q in against if against is not None else P:
            if q is p: continue
            for x, y, d in c:
                if within(q, x+shift[0], y+shift[1], d+shift[2]): bad.setdefault((p[0], q[0]), (round(x), round(y), round(d, 1))); break
    return bad
def latch_ways(one, plate_, rnd):
    """One latch in building order: what goes in, which way it comes out again (u, w, d) and how far."""
    get = lambda *ids: [p for p in one if p[0] in ids]; bad = {}; there = get("PC-520"); a = rad(22.5)
    for ids, (u, w, d), far in ((["PC-521"], (1, 0, 0), 60), (["PC-522"], (1, 0, 0), 220), (["PC-523"], (-1, 0, 0), 140), (["PC-525"], (0, 0, 1), 40), (["PC-524", "PC-525"], (-1, 0, 0), 60), (["PC-D12025"], (0, 0, -1), 40), (None, (0, 0, 1), 60), (["PC-H8020"], (0, 0, 1), 60)):
        me = there if ids is None else get(*ids); against = plate_ if ids is None else get("PC-524") if ids == ["PC-525"] else there
        for s in range(1, far, 2): bad.update(clashes(me, 300, rnd, shift=(s*u*cos(a), s*u*sin(a), s*d), against=against))
        if ids is None: there = there+plate_
        elif ids != ["PC-525"]: there = there+me
    return bad
def torque(t, W):
    """What turns the lever, in Nm: return springs (up), weight and snatch struts (home). Above 0 it goes back up."""
    F = rate(RETURN)*(RETURN["free"]-56-draw(t)); L, a = strut(t); G = rate(STRUT)*max(0, STRUT["free"]-(L-23.5))
    return 8*F*.5*180/math.pi/1000*(t > K.CAM[3])-W*cos(rad(K.SHUT+t))-2*G*a/1000, F, G

def main():
    rnd = random.Random(150); ok = lambda good, text: print(("ok  " if good else "NO  ")+text)
    # counts
    got = {}; [got.__setitem__(i, got.get(i, 0)+n) for _, page in PAGES for i, n in page.items()]
    want = {**{i: v[1] for i, v in S.items()}, **{i: v[1] for i, v in SHARED.items()}}; there = {}
    for p in pieces(0): there[p[0]] = there.get(p[0], 0)+1
    ok(got == want == there, "%d pieces, %d numbers of its own and %d shared, on %d pages; pages, table and model agree %s" % (sum(want.values()), len(S), len(SHARED), len(PAGES), {i: (want.get(i), got.get(i), there.get(i)) for i in want if not want.get(i) == got.get(i) == there.get(i)} or ""))
    try:
        rows = list(csv.DictReader(open(os.path.join(HERE, "rows-door.csv")))); r = {x["part_id"]: x for x in rows}
        ok({i: int(x["qty"]) for i, x in r.items()} == want and all(None not in x.values() and None not in x for x in rows) and all(r[i]["name"] == v[0] for i, v in list(S.items())+list(SHARED.items())), "rows-door.csv has the same numbers, names and counts")
    except FileNotFoundError: ok(False, "rows-door.csv is missing")
    # the slot law
    gap = min(math.dist(p, q) for p in PATH[0] for q in PATH[1])-2*SLOT; edge, hub = 106-95-SLOT, 45-SLOT-35
    ok(min(gap, edge, hub) > 3, "disc: %.1f mm of metal between slots, %.1f outside them, %.1f to the shaft's collar" % (gap, edge, hub))
    key = min(hyp(max(0, -36-p[0], p[0]+30), max(0, abs(p[1])-8)) for p in FAN)-SLOT
    ok(key > 3, "disc: the key's slot, opposite the lever, keeps %.1f mm or more from the bolts' slots" % key)
    # everything against everything, all through the pull
    for t in (112.5, 90, 67.5, DEAD, 45, 30, 12.5, 0):
        P = pieces(t); full = t in (112.5, 0); b = clashes(P, 60 if full else 40, rnd, only=None if full else lambda p: p[6] != "door" and p[6] not in ("latch_3", "latch_5", "latch_6"))
        ok(not b, "no two pieces overlap with the lever %5.1f deg short of shut %s" % (t, b or ""))
    worst = 9
    for t in range(0, 226):
        t /= 2; c, s = 95-draw(t), -t; x, y = c*cos(rad(s)), c*sin(rad(s)); worst = min(worst, SLOT-min(math.dist((x, y), p) for p in PATH[0])-ROLLER)
    ok(worst > .2, "every half degree each roller keeps %.2f mm in its slot; bolts travel %.1f mm; a bolt's stop is %.1f mm further in, so the springs hold the disc" % (worst, draw(TURN), 382.2-332-draw(TURN)))
    # springs and torque
    lever = [p for p in pieces(0) if p[6] == "lever" and p[0] not in ("PC-531", "PC-532", "PC-533", "PC-540", "PC-541")]; W = 0; mass = {}
    for p in pieces(0):
        b = p[4]; n = 4000; v = (b[1]-b[0])*(b[3]-b[2])*(b[5]-b[4])/n; c = [q for q in ((rnd.uniform(b[0], b[1]), rnd.uniform(b[2], b[3]), rnd.uniform(b[4], b[5])) for _ in range(n)) if p[5](*q)]
        rho = 1.2e-6 if p[0] in ("PC-512", "PC-514", "PC-515") else 2.5e-6 if p[0] == "PC-511" else 2e-6 if p[0] in ("PC-523", "PC-509", "PC-544") else 7.85e-6
        mass[p[0]] = mass.get(p[0], 0)+rho*v*len(c)
        if p in lever or any(p[0] == q[0] and p[6] == "lever" for q in lever): W += 9.81*rho*v*sum(q[0]+p[2] for q in c)/1000
    print("    door %.0f kg, lever %.0f kg; the lever's weight pulls with %.1f Nm when level" % (sum(mass.values()), sum(mass[i] for i in ("PC-550", "PC-551", "PC-552", "PC-553", "PC-554", "PC-556")), W))
    T = [(t/2, *torque(t/2, W)) for t in range(0, 226)]; up = [x for x in T if x[0] >= 48]; home = [x for x in T if x[0] <= 42]; turn0 = next((x[0] for x in T if x[1] > 0), None)
    ok(min(x[1] for x in up) > 0 and max(x[1] for x in home) < 0, "let go before %.1f deg short of shut it goes back up (%.1f to %.1f Nm), after it runs home (%.1f to %.1f Nm)" % (turn0, min(x[1] for x in up), max(x[1] for x in up), -max(x[1] for x in home), -min(x[1] for x in home)))
    f0, f1, g1, l0 = T[-1][2], T[0][2], max(x[3] for x in T), min(strut(t/2)[0] for t in range(226))-21.5; top = strut(TURN)[0]-23.5
    ok(solid(RETURN) < 54 and stress(RETURN, f1) < 850, "return spring %.2f N/mm: %.0f N drawn, %.0f N home, %.0f long when solid, %.0f MPa" % (rate(RETURN), f0, f1, solid(RETURN), stress(RETURN, f1)))
    ok(solid(STRUT) < l0-1 and stress(STRUT, g1) < 900 and STRUT["free"] > top, "snatch spring %.1f N/mm: %.0f N at dead centre, %.0f N when it is put on, %.1f long at least, %.0f solid, %.0f MPa; its rod stays %.0f mm in the tube" % (rate(STRUT), g1, T[-1][3], l0, solid(STRUT), stress(STRUT, g1), 108-strut(TURN)[0]))
    # ways in: each group moved out along its way against what is there before it
    P = pieces(TURN); has = lambda ids: [p for p in P if p[0] in ids]
    order = [("grab-bar block, whole", ["PC-503", "PC-505"], (0, 0, 1)), ("hinge block, whole", ["PC-504", "PC-507"], (0, 0, 1)), ("latch units, whole", ["PC-520", "PC-522", "PC-523", "PC-524", "PC-525"], (0, 0, 1)), ("latch screws and their key", ["PC-H8020"], (0, 0, 1)),
             ("shaft bush", ["PC-530"], (0, 0, 1)), ("shaft and key", ["PC-531", "PC-532"], (0, 0, 1)), ("disc over eight rollers", ["PC-533"], (0, 0, 1)), ("rim screws", ["PC-506"], (0, 0, -1)), ("glass, back and front", ["PC-511"], (0, 0, -1)), ("window frames", ["PC-513"], (0, 0, -1)),
             ("crank and cap", ["PC-540", "PC-541"], (0, 0, -1)), ("struts", ["PC-542", "PC-543", "PC-544"], (0, 0, -1)), ("cover", ["PC-545"], (0, 0, -1)), ("lever, whole, over the key", ["PC-550", "PC-551", "PC-552"], (0, 0, 1)), ("washer and nut", ["PC-555", "PC-556"], (0, 0, 1))]
    one = [p for p in P if p[1] == 22.5 and (p[6] == "latch_1" or p[0] in ("PC-520", "PC-521", "PC-523", "PC-H8020"))]; bad = latch_ways(one, has(["PC-501"]), rnd)      # the first latch, piece by piece, every 2 mm
    ok(not bad, "way in: a latch's bush, bolt, spring, follower, tail, dowel, the whole onto its seat, two screws %s" % (bad or ""))
    old = [p if p[0] not in ("PC-524", "PC-D12025") else (*p[:4], (217, 229, -12.5, 12.5, 34, 46), lambda u, w, d: hyp(u-223, d-40) < 6, p[6]) if p[0] != "PC-524" else (*p[:5], lambda u, w, d: hyp(w, d-40) < 18 and not (u > 214 and hyp(w, d-40) < 12) and not (hyp(u-223, d-40) < 6 and abs(w) < 12.5), p[6]) for p in one]
    ok(("PC-D12025", "PC-524") in latch_ways(old, [], rnd), "the same test finds a dowel shut in at both ends")
    done = has(["PC-501", "PC-502"])
    for name, ids, way in order:
        me = has(ids); bad = {}
        if name.startswith("glass"): me = [p for p in me if p[5](130, 0, 19)]
        for s in (1, 3, 8, 15, 30, 60, 120): bad.update(clashes(me, 30, rnd, shift=tuple(s*v for v in way), against=done))
        ok(not bad, "way in: %s %s" % (name, bad or "")); done += has(ids)
    done = has(["PC-501", "PC-502", "PC-503", "PC-504", "PC-505", "PC-507"]); b = {}
    for s in (10, 25, 50, 100, 170): b.update(clashes([p for p in P if p[0] in ("H-12040", "W-12")], 40, rnd, against=done, only=lambda p: p[1] == 180, shift=(s, 0, 0))); b.update(clashes([p for p in P if p[0] in ("H-12040", "W-12")], 40, rnd, against=done, only=lambda p: p[1] == 0, shift=(-s, 0, 0)))
    ok(not b, "way in: the hinge's and grab bar's screws, from the middle of the door outwards, before any latch %s" % (b or ""))
    # against the ring and the heart
    q3 = lambda x, y, d: (K.AX+x/1000, K.AY+y/1000, K.SEAT+d/1000); ring_, solid_heart = K.rear(), K.heart()
    heart = lambda q: solid_heart(q) and not (hyp(q[0]-K.AX, q[1]-K.AY) < K.DISH[0] and q[2] > K.SEAT-.012)      # hollow behind its grab bar
    pts = {TURN: [(p[0], q3(*c)) for p in pieces(TURN) for c in cloud(p, 40, rnd)], 0: [(p[0], q3(*c)) for p in pieces(0) for c in cloud(p, 40, rnd)]}
    skin = [("PC-507", q3(-420+25*cos(a/2), s*y, 60+25*sin(a/2))) for a in range(13) for s in (-1, 1) for y in (45.1, 83, 121.9)]+[("PC-510", q3(-420+7*cos(a), s*(83.5+e*22)+7*sin(a), 95.9)) for a in range(7) for s in (-1, 1) for e in (-1, 1)]
    bad = sorted({(i, t) for t in range(0, K.OPEN+1, 2) for i, q in pts[TURN]+skin if i != "PC-508" and not (t < 1.5 and i in ("PC-514", "PC-515")) for z in [K.swing(q, t)] if ring_(z) or heart(z)})
    ok(not bad, "swings 0..%d deg clear of ring and heart with every piece on, rubbers excepted when shut %s" % (K.OPEN, bad[:4] or ""))
    bad = sorted({i for i, q in pts[0] if i not in ("PC-508", "PC-514", "PC-515") and (ring_(q) or heart(q))}); ok(not bad, "shut and latched, nothing bites the ring or heart %s" % (bad or ""))
    env = K.door(0, K.SHUT); mm = lambda q: (1000*(q[0]-K.AX), 1000*(q[1]-K.AY), 1000*(q[2]-K.SEAT))
    lim = sorted({i for i, q in pts[0]+skin for x, y, d in [mm(q)] if i not in ("PC-507", "PC-508", "PC-509", "PC-510", "PC-522", "PC-514", "PC-515", "H-12040") if hyp(x, y) > (416.6 if d > 100 else 395.05) or d > 220 or d < (-8 if hyp(x, y) < 105 else -.01)})
    ok(not lim, "all inside the door's envelope: r 395, back to 220, at most 8 proud in front inside r 105 %s" % (lim or ""))
    reach = max(hyp(x, d-60) for i, q in skin if i == "PC-510" for x, y, d in [mm(q)] for x in [x+420]); print("    finger studs stand %d mm behind the barrels, Y -1.156; they turn within %.0f mm of the hinge line, inside the ring's open pockets" % (11, reach))
if __name__ == "__main__": main()
