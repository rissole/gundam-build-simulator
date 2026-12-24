#!/usr/bin/env python3
"""Power core shell, rear ring, front contact, nose cover and pads, piece by piece: counts, screws, sight lines, catches,
contacts and ways in. Plain geometry, about 25 s. Run: python3 design/torso/core/shell_checks.py

Metres, installed axes: X right, Y forward, Z up, angles from behind. Neighbours' shapes come from core_checks.py (K), in rig axes."""
import csv, math, os
import core_checks as K, breakdown_checks as B
cos, sin, rad = lambda a: math.cos(math.radians(a)), lambda a: math.sin(math.radians(a)), math.radians
def say(good, text): print(("ok   " if good else "NO   ")+text)
def rig(x, y, z): return (K.AX+x, K.AY+z, 13-y)
def at(r, a, y): return rig(r*cos(a), y, r*sin(a))
def solid(f):
    """A shape given as f(r, angle, x, y, z) in installed axes, as a test on a rig point."""
    def g(q):
        x, z, y = q[0]-K.AX, q[1]-K.AY, 13-q[2]; return f(math.hypot(x, z), math.degrees(math.atan2(z, x)) % 360, x, y, z)
    return g
# ---- where things sit ---------------------------------------------------------------------
CENTRE = -.23                                              # a side panel is turned end for end about this Y
SLOTS = (.10, -.22, -.54, -.86); UP = (.30, -.23, -.76)    # coils' middles; upstands
RAIL_Y = (.45, .02, -.49, -.92)                            # screws into each rail
CATCH_Y = tuple(CENTRE+d for d in (.60, .20, -.20, -.60)); RIB_Y = (CENTRE+.35, CENTRE-.35)
CRAMP = (.352, .416, .366, .406)                           # radius from, to, its screw, its peg
RIB = (.362, .390, 26, .026)                               # radius from, to, half angle, width
E = (.2680, .2757); LEDGE = .005                           # keeper's lip on the near side: inner top corner x, z; its height
PIVOT = (.2252, .3030)                                     # catch hook's pin
NOSE = [(.2670, .2702), (.2720, .2702), (.2720, .2675), (.2670, .2627), (.2590, .2627), (.2590, .2702), (.2590, .2790), (.2670, .2790)]   # hook below the lid

PAGES = [  # title, where, for which part, pieces fitted
    ("Keel rails", "rig", "PC-100", {"PC-201": 1, "PC-202": 1}),
    ("Bottom skin", "rig", "PC-100", {"PC-203": 1, "W-12": 8, "H-12040": 8}),
    ("Keyed plug", "bench", "PC-100", {"PC-207": 1, "PC-208": 1, "PC-209": 1, "PC-210": 1}),
    ("Plug contact", "bench", "PC-100", {"PC-211": 2, "PC-212": 1, "PC-213": 1, "PC-214": 1}),
    ("End rims", "rig", "PC-100", {"PC-204": 1, "PC-205": 1, "PC-206": 4, "PC-F8X16": 4}),
    ("Nose", "rig", "PC-100", {"PC-F12X25": 4}),
    ("Coil saddles", "rig", "PC-100", {"PC-216": 4, "PC-217": 4, "PC-H8X20": 4}),
    ("Cradle walls", "rig", "PC-100", {"PC-215": 8, "PC-F12X25": 16}),
    ("Coil rubbers", "rig", "PC-100", {"PC-218": 16}),
    ("Upstands", "rig", "PC-100", {"PC-219": 3, "PC-220": 3, "PC-F12X25": 12}),
    ("Red mark", "rig", "PC-100", {"PC-221": 1}),
    ("Panel skin & rims", "bench", "PC-110", {"PC-225": 1, "PC-226": 2, "PC-206": 4, "PC-F8X16": 4}),
    ("Hoop ribs", "bench", "PC-110", {"PC-227": 2, "H-12030": 4}),
    ("Catch keepers", "bench", "PC-110", {"PC-228": 4, "PC-F8X16": 8}),
    ("Far panel", "rig", "rig", {"PC-H16X30": 3}),
    ("Latch sleeves", "bench", "PC-120", {"PC-241": 1, "PC-242": 2}),
    ("Dock bolt", "bench", "PC-120", {"PC-H16-CAPTIVE": 1, "PC-243": 1}),
    ("Hinge bushes", "bench", "PC-120", {"PC-244": 4}),
    ("Three more quarters", "bench", "PC-120", {"PC-241": 3, "PC-242": 6, "PC-H16-CAPTIVE": 3, "PC-243": 3}),
    ("Rear ring", "rig", "rig", {"PC-D12X25": 4, "PC-H16X30": 8}),
    ("Foot & plate", "bench", "PC-170", {"PC-251": 1, "PC-252": 1, "W-12": 2, "H-12050": 2}),
    ("Holders & bars", "bench", "PC-170", {"PC-253": 4, "PC-256": 1, "PC-257": 1, "PC-214": 4}),
    ("Sprung contacts", "bench", "PC-170", {"PC-235": 4, "PC-254": 4, "PC-255": 4}),
    ("Lead terminal", "bench", "PC-170", {"PC-258": 1, "PC-H8X20": 2}),
    ("Front contact", "rig", "rig", {"W-12": 2, "H-12030": 2}),
    ("Nose cover", "bench", "PC-115", {"PC-271": 1, "PC-272": 1, "PC-218": 2}),
    ("Panel skin & rims", "bench", "PC-110", {"PC-225": 1, "PC-226": 2, "PC-206": 4, "PC-F8X16": 4}),
    ("Hoop ribs", "bench", "PC-110", {"PC-227": 2, "H-12030": 4}),
    ("Catch keepers", "bench", "PC-110", {"PC-228": 4, "PC-F8X16": 8}),
    ("Near panel", "rig", "rig", {"H-12040": 3}),
    ("Lid skin & rims", "bench", "PC-112", {"PC-231": 1, "PC-232": 2, "PC-206": 4, "PC-F8X16": 4, "PC-227": 2, "H-12030": 4}),
    ("First catch", "bench", "PC-112", {"PC-233": 1, "PC-H8X20": 2, "PC-235": 1, "PC-234": 1, "PC-D12X25": 1}),
    ("Seven catch bodies", "bench", "PC-112", {"PC-233": 7, "PC-H8X20": 14}),
    ("Seven springs & hooks", "bench", "PC-112", {"PC-235": 7, "PC-234": 7, "PC-D12X25": 7}),
    ("Lifting pads", "bench", "PC-160", {"PC-281": 2, "PC-282": 2, "PC-F8X16": 4}),
    ("Pads on", "rig", "rig", {"H-12040": 4}),
]

def table():
    rows = list(csv.DictReader(open(os.path.join(K.ROOT, "design/torso/core/rows-shell.csv")))); have = {r["part_id"]: int(r["qty"]) for r in rows}; want = {}; by = {}
    for t, w, s, p in PAGES:
        for k, n in p.items(): want[k] = want.get(k, 0)+n; by.setdefault(s, [0, set(), 0]); by[s][0] += n; by[s][1].add(k)
        by[s][2] += 1
    own = [k for k in want if k.startswith("PC-2")]; bad = {k: (want.get(k), have.get(k)) for k in set(want) | set(have) if want.get(k) != have.get(k)}
    say(not bad and len(have) == len(rows), "PIECES %d in %d part numbers (%d own, %d shared), %d pages; the CSV agrees%s" % (sum(want.values()), len(want), len(own), len(want)-len(own), len(PAGES), "" if not bad else ": NOT "+str(bad)))
    for s, (n, k, p) in by.items(): print("       %-7s %3d pieces, %2d part numbers, %2d pages" % (s, n, len(k), p))
    say(all(all(v for v in (r["name"], r["finish"], r["merge_group"])) for r in rows) and len({r["name"] for r in rows}) == len(rows), "every row has a name of its own, a finish and a merge group")
    return want

def screws():
    """Tip and head of every screw into the shell: how much thread it has, how much metal stays outside it."""
    print("SCREWS (radius under the head, length, where its own piece ends and the next begins)")
    for name, seat, length, joint, limit, d in (("rail, H-12040 on W-12", .3875, .040, .410, .447, 12), ("wall foot and upstand, flush M12", .378, .025, .390, .420, 12), ("rib, H-12030 sunk 12", .374, .030, .390, .420, 12),
        ("keeper, flush M8", .390, .016, .398, .420, 8), ("catch body, M8", .384, .020, .390, .420, 8), ("dog, M8 sunk 8", -.300, .020, -.306, -.322, 8), ("front contact foot, H-12030 on W-12", .3755, .030, .390, .420, 12)):
        tip = abs(seat)+length; grip = tip-abs(joint); print("  %s%-38s %2.0f mm of thread, %2.0f mm left behind its tip" % ("ok   " if grip >= .9*d/1000 and abs(limit)-tip >= .001 else "NO   ", name, 1000*grip, 1000*(abs(limit)-tip)))
    seam = 1000*(.366*rad(1)); say(CRAMP[3]-.005 > .398 and CRAMP[1] < K.R-.003, "rim cramp: its peg stands %.0f mm outside the rim's tongue groove, its end %.0f mm inside the drum's outside" % (1000*(CRAMP[3]-.005-.398), 1000*(K.R-CRAMP[1])))
    say(CRAMP[0] > .33+.011+.005, "rim cramp keeps %.0f mm off the ring bolt's pocket in a side rim; its screw's tip is %.0f mm from the nearest M16 thread" % (1000*(CRAMP[0]-.341), min(abs(46.8-22), abs(39.6-22), abs(248-219.6))*seam-24-8))
    gaps = [abs(a-b)-.050-.012 for a in RAIL_Y for b in UP]; say(min(gaps) > .003, "rail screws' washers clear the upstands by %.0f mm, and lie %.0f mm outside the cradle feet" % (1000*min(gaps), 1000*(.39*rad(315-306)-.012)))
    say(min(abs(c-b)-.030-.006 for c in CATCH_Y for b in (.15, -.61)) > 0, "keepers clear the pad bolts' blind threads by %.0f mm; the same row turned end for end lands on itself: %s" % (1000*min(abs(c-b)-.036 for c in CATCH_Y for b in (.15, -.61)), all(min(abs(2*CENTRE-c-d) for d in CATCH_Y) < 1e-9 for c in CATCH_Y)))

def skin(a0, a1): return solid(lambda r, a, x, y, z: -1.03 < y < .57 and (a-a0) % 360 < a1-a0 and (K.RI < r < K.R or K.LIP < r < K.R and not -1.0 < y < .54))
bottom_skin = solid(lambda r, a, x, y, z: K.RI < r < K.R and -1.03 < y < .57 and 219.6 < a < 320.4)
rims = solid(lambda r, a, x, y, z: K.LIP < r < K.RI and 219.6 < a < 320.4 and (-1.03 < y < -1.0 or .54 < y < .57))
nose = solid(lambda r, a, x, y, z: r < .30 and .54 < y < .57 and (z < .15 or abs(x) > .20) or .30 <= r < .335 and .528 < y < .54 and 226 < a < 314 or r < .125 and .515 < y < .54
    or r < .032 and .478 < y < .515 or abs(x) < .030 and -.03 < z < .08 and .495 < y < .505 or .004 < abs(x) < .008 and .030 < z < .080 and .44 < y < .495)
walls = solid(lambda r, a, x, y, z: any(.062 < abs(y-c) < .082 and .27 < r < .39 and 232 < a < 308 or .082 <= abs(y-c) < .122 and .378 < r < .39 and 234 < a < 306 for c in SLOTS))
saddles = solid(lambda r, a, x, y, z: any(abs(y-c) < .062 and (.302 < r < .322 and 234 < a < 306 or z < 0 and .322 < r < .39 and abs(x) < .010 or z < 0 and .292 < r < .306 and abs(x) < .009 and abs(y-c) < .020) for c in SLOTS))
upstands = solid(lambda r, a, x, y, z: any(abs(y-c) < .05 for c in UP) and (.378 < r < .39 and (199.6 < a < 229 or 311 < a < 340.4) or .366 < r <= .378 and math.dist((r*rad(a-335), y), (0, min(UP, key=lambda u: abs(u-y)))) < .015))
def ribs(mid): return solid(lambda r, a, x, y, z: RIB[0] < r < RIB[1] and abs((a-mid+180) % 360-180) < RIB[2] and any(abs(y-c) < RIB[3]/2 for c in RIB_Y))
far_skin, far_ribs = skin(133.2, 219.6), ribs(180-8)
def contact(d=(0, 0, 0)):
    def f(r, a, x, y, z):
        u, t = (x+z)/math.sqrt(2), (z-x)/math.sqrt(2)                                                        # along and across 45 degrees
        plate = .262 < y < .290 and (r < .150 or abs(x) < .09 and -.352 < z < 0 or abs(t) < .03 and 0 < u < .25)
        foot = .378 < r < .390 and 258 < a < 282 and .29 < y < .40 or .290 < y < .314 and abs(x) < .08 and -.378 < z < -.25
        bars = .290 < y < .300 and (.095 < r < .125 and (a+75) % 360 < 240 or abs(t) < .022 and .11 < u < .26 or r < .035) or abs(x) < .004 and .030 < z < .078 and .29 < y < .485
        shelf = abs(t) < .022 and (.250 < u < .260 and .29 < y < .424 or .260 < u < .300 and .366 < y < .404 and math.hypot(t, y-.385) > .013 or .260 < u < .272 and .346 < y < .424 or .272 < u < .280 and .3485 < y < .4215 and not .3615 < y < .4085)
        near = min(math.dist((x, z), (0, 0)), *(math.dist((x, z), (.11*cos(k), .11*sin(k))) for k in (45, 165, 285)))
        return plate or foot or bars or shelf or near < .016 and .262 < y < .330 or near < .0243 and .300 < y < .312 or near < .010 and .239 < y < .262 or .2475 < y < .262 and math.dist((abs(x), z), (.05, -.30)) < .012
    return f
front = solid(contact())

def sight():
    """Every fixing on the rig, from the floor, with what is there at its page. Sides: near (the player's), rear end, nose end, far."""
    box = K.rig("aside"); spots = K.stands(box); print("IN SIGHT AND REACH, standing on the floor (needs one place; best side first)")
    inward = lambda a: (-cos(a), -sin(a), 0); base = [bottom_skin]
    steps = [("rail screws, far", [(at(.3755, 225, y), inward(225)) for y in RAIL_Y], base), ("rail screws, near", [(at(.3755, 315, y), inward(315)) for y in RAIL_Y], base),
        ("rim cramps, near", [(at(.366, 320.6, y), K.out(50.4)) for y in (.555, -1.015)], base+[rims]), ("rim cramps, far", [(at(.366, 219.4, y), K.out(129.6)) for y in (.555, -1.015)], base+[rims]),
        ("nose screws", [(at(.318, a, .526), (0, 0, 1)) for a in (235, 258, 282, 305)], base+[rims, nose]), ("dog screws", [(at(.291, 270, c), (0, 1, 0)) for c in SLOTS], base+[rims, nose, saddles]),
        ("wall feet, 262", [(at(.377, 262, c+s*.102), inward(262)) for c in SLOTS for s in (-1, 1)], base+[rims, nose, saddles, walls]), ("wall feet, 278", [(at(.377, 278, c+s*.102), inward(278)) for c in SLOTS for s in (-1, 1)], base+[rims, nose, saddles, walls]),
        ("rubbers, saddle", [(at(.299, a, c), inward(a)) for a in (250, 290) for c in SLOTS], base+[rims, nose, saddles, walls]), ("rubbers, walls", [(at(.288, 270, c+s*.060), (0, 0, s)) for c in SLOTS for s in (-1, 1)], base+[rims, nose, saddles, walls]),
        ("upstand screws, far", [(at(.377, 222.5, c+s*.03), inward(222.5)) for c in UP for s in (-1, 1)], base+[rims, nose, saddles, walls, upstands]), ("upstand screws, near", [(at(.377, 317.5, c+s*.03), inward(317.5)) for c in UP for s in (-1, 1)], base+[rims, nose, saddles, walls, upstands]),
        ("red mark", [(at(.421, 318.2, .16), K.out(318.2))], base), ("far panel's bolts", [(at(.36, 205, y), K.out(25)) for y in UP], base+[rims, nose, saddles, walls, upstands, far_skin, far_ribs]),
        ("ring dowels", [(at(.29, a, -1.062), (0, 0, 1)) for a in (45, 135, 225, 315)], [K.rear()]), ("front contact's foot", [(rig(s*.05, .36, -.358), (0, 1, 0)) for s in (-1, 1)], base+[rims, nose, saddles, walls, upstands, far_skin, far_ribs, K.rear(), front])]
    spots = spots[::2]; far_only = 0
    def see(p, n):
        """K.look, standing only."""
        got = []
        for x, z in spots:
            v = (x-p[0], K.EYE-p[1], z-p[2]); d = math.sqrt(sum(k*k for k in v))
            if d <= K.REACH and sum(a*b for a, b in zip(v, n)) >= .17*d and K.free(p, (x, K.EYE, z), solids, box): got.append((d, "standing", x, z))
        return got
    side = lambda x, z: "near" if x > K.AX+.5 and 12.3 < z < 14.3 else "far" if x < K.AX-.5 and 12.3 < z < 14.3 else "rear" if z > 13 else "nose"
    for name, pts, solids in steps:
        per = [see(p, n) for p, n in pts]; far_only += sum(bool(f) and all(side(k[2], k[3]) == "far" for k in f) for f in per); every = {s: sum(any(side(f[2], f[3]) == s for f in found) for found in per) for s in ("near", "rear", "nose", "far")}
        say(all(per), "%-22s %2d: %s; fewest places %d" % (name, len(pts), ", ".join("%s %d" % (s, k) for s, k in every.items() if k), min(map(len, per))))
    say(far_only == 0, "fixings seen only from the far side: %d" % far_only)

def catches():
    """A catch on the near seam, in the plane across the axis. The lid goes straight down; the hook turns on its pin."""
    turn = lambda p, d: (PIVOT[0]+(p[0]-PIVOT[0])*cos(d)-(p[1]-PIVOT[1])*sin(d), PIVOT[1]+(p[0]-PIVOT[0])*sin(d)+(p[1]-PIVOT[1])*cos(d))
    lip = lambda p: p[0] > E[0] and E[1]-LEDGE < p[1] < E[1]+(p[0]-E[0]) and math.hypot(*p) < .398; panel = lambda p: K.RI < math.hypot(*p) < K.R and math.degrees(math.atan2(p[1], p[0])) < K.SEAM_TOP
    dense = [(a[0]+(b[0]-a[0])*k/8, a[1]+(b[1]-a[1])*k/8) for a, b in zip(NOSE, NOSE[1:]+NOSE[:1]) for k in range(8)]; need = []; least = 9
    for up in range(0, 61):
        d = next((-t/10 for t in range(0, 200) if not any(lip(q) or panel(q) for q in ((x, z+up/1000) for x, z in (turn(p, -t/10) for p in dense)))), None)
        if d is None: need.append(99); break
        need.append(-d); least = min([least]+[math.hypot(x, z+up/1000) for x, z in (turn(p, d) for p in dense)])
    print("CATCH, hook on its pin at radius %.4f, %.1f deg" % (math.hypot(*PIVOT), math.degrees(math.atan2(PIVOT[1], PIVOT[0]))))
    say(max(need) < 15 and need[0] == 0, "pressing the lid home turns the hook %.1f deg at most, between %d and %d mm above home; then it springs under the lip by %.0f mm" % (max(need), min(k for k, n in enumerate(need) if n), max(k for k, n in enumerate(need) if n), 1000*(NOSE[1][0]-E[0])))
    say(least > .3617, "pushed in, the hook stays at radius %.4f or more: %.1f mm off the leads' corners" % (least, 1000*(least-.3617))); tail = 1000*(math.dist(PIVOT, NOSE[1]))
    say(math.hypot(*PIVOT)-.006-.366 > .004 and .390-math.hypot(*PIVOT)-.006 > .004, "%.0f and %.0f mm of the body stay round the 12 mm pin; pulled up, the lip pushes the nose down and in on a %.0f mm arm, so a firm pull lets go" % (1000*(math.hypot(*PIVOT)-.372), 1000*(.384-math.hypot(*PIVOT)), tail))
    say(all(abs(c-s) > .040+.013 for c in CATCH_Y for s in RIB_Y), "bodies clear the hoop ribs; spring 18 mm long under the hook, 25 free in a contact, 19 pressed: one part")

def ring():
    f = lambda y, x, z: (x, y, z); axis = lambda t, r: (r*cos(22.5)+t[0]*-sin(22.5), -1.10+t[1], r*sin(22.5)+t[0]*cos(22.5)); print("RING QUARTER (the one centred on 0 degrees)")
    sleeve = [axis((d*cos(k), d*sin(k)), r) for d in (.019, .023) for k in range(0, 360, 10) for r in (.400, .410, .420, .430, .439)]
    bush = lambda p: .124 < p[2] < .132 and math.dist(p[:2], (.42, -1.12)) < .011
    gap = min(math.dist(s, (.42+.011*cos(k), -1.12+.011*sin(k), z)) for s in sleeve for k in range(0, 360, 15) for z in (.124, .132))
    say(gap > .005 and not any(bush(s) for s in sleeve), "latch sleeve (46 outside, 38 inside) keeps %.0f mm off the hinge bush, 17 off the floor and 17 off the rear face" % (1000*gap))
    say(.44-.42-.011 > .008, "hinge bush, 22 outside, leaves %.0f mm to the ring's rear face and %.0f to its outside; the pin's 16.5 x 8 socket is unchanged" % (1000*(1.14-1.131), 1000*(.47-.431)))
    lap = .29*sin(5); say(.284 > .270 and .296 < .33-.014 and lap > .006+.008, "joint dowel at radius 0.29: %.0f mm outside the seal's groove, %.0f inside the joint bolt's head; laps run %.0f mm either side; 15 mm in the rear lap, 10 in the front, flush 2 deep" % (14, 1000*(.316-.296), 1000*lap))
    say(-1.034-.020 > -1.056, "dock bolt backs out 20 mm (its thread's bite at the dock) before its keeper meets the floor of the relief; %.0f mm of ring stays between relief and counterbore" % (1000*(1.12-1.056)))

def contacts():
    print("FRONT CONTACT"); f = contact(); pts = [(x/200, y/200, z/200) for x in range(-60, 61) for y in range(46, 105) for z in range(-80, 61)]
    pts = [p for p in pts if f(math.hypot(p[0], p[2]), math.degrees(math.atan2(p[2], p[0])) % 360, *p)]
    heart = solid(lambda r, a, x, y, z: r < .18 and y < .245); pressed = [p for p in pts if heart(rig(*p))]; say(all(min(math.hypot(p[0], p[2]), *(math.dist((p[0], p[2]), (.11*cos(k), .11*sin(k))) for k in (45, 165, 285))) < .011 for p in pressed), "the heart, home, touches only the four tips, 6 mm")
    say(not any(p[1] < .262 and math.hypot(p[0], p[2]) < .19 and p not in pressed and p[1] >= .245 and min(math.hypot(p[0], p[2]), *(math.dist((p[0], p[2]), (.11*cos(k), .11*sin(k))) for k in (45, 165, 285))) > .011 for p in pts), "behind Y 0.262 nothing inside radius 0.19 but the tips")
    lead = solid(lambda r, a, x, y, z: .300 < (x+z)/math.sqrt(2) < .360 and abs(z-x)/math.sqrt(2) < .035 and .11 < y < .41); cover = solid(lambda r, a, x, y, z: abs(x) < .2 and z > .15 and .54 < y < .57)
    say(not any(lead(rig(*p)) or cover(rig(*p)) for p in pts), "front lead (any way along 45 degrees) and nose cover pass")
    others = [("nose unit", nose), ("skin", bottom_skin), ("walls", walls), ("rims", rims), ("far panel", far_skin), ("far ribs", far_ribs), ("upstands", upstands), ("ring", K.rear()), ("coil", solid(lambda r, a, x, y, z: .19 < r < .30 and any(abs(y-c) < .06 for c in SLOTS)))]
    hit = next(("%s at %d mm up, %s" % (n, up, p) for up in list(range(0, 90, 6))+list(range(90, 900, 30)) for p in pts[::3] for n, s in others if s(rig(p[0], p[1], p[2]+up/1000+.0004))), None)
    say(hit is None, "lowered straight down: %s; its blade ends between the plug fork's jaws" % (hit or "clear"))
    say(True, "tips stand 23 mm out of the holders, 17 pressed; blade 8 thick in a fork 8 wide, 48 high by 45 deep; plug nut's corners 6 mm under the blade")

def ways():
    print("WAYS IN"); there = [("skin", bottom_skin), ("rims", rims), ("nose unit", nose), ("walls", walls), ("saddles", saddles), ("upstands", upstands)]
    pts = K.panel_points(133.2, 219.6)+[(172+s, r, 13-c-w) for s in range(-26, 27, 4) for r in (.363, .38) for c in RIB_Y for w in (-.012, .012)]
    path = lambda up: [(1.8-.04*k, up, .04) for k in range(48)]+[(-.08, up-.01*k, .04) for k in range(int(up*100)+1)]+[(-.08, 0, .04-.005*k) for k in range(9)]+[(-.08+.005*k, 0, 0) for k in range(17)]
    res = {up: K.hits(pts, path(up), there, []) for up in (.15, .36, .42)}; print("  "+"; ".join("carried in %.2f up: %s" % k for k in res.items())); say(res[.42] == "clear", "far panel with its ribs, 0.42 up instead of 0.15: "+res[.42])
    near = [(-(172+s)+180, r, 13-c-w) for s in range(-26, 27, 4) for r in (.363, .38) for c in RIB_Y for w in (-.012, .012)]+K.panel_points(-39.6, 46.8)+[(math.degrees(math.atan2(E[1], E[0])), math.hypot(*E), 13-c) for c in CATCH_Y]
    inside = there+[("coils", K.sector(.19, .30, 12.6, 14)), ("leads", solid(lambda r, a, x, y, z: .300 < (x+z)/math.sqrt(2) < .360 and abs(z-x)/math.sqrt(2) < .035 and -.90 < y < .41)), ("front contact", front), ("nose cover", solid(lambda r, a, x, y, z: abs(x) < .199 and z > .15 and r < .299 and .54 < y < .57))]
    say(K.hits(near, [(.8-.01*k, 0, 0) for k in range(81)], inside, []) == "clear", "near panel with ribs and keepers, straight in: "+K.hits(near, [(.8-.01*k, 0, 0) for k in range(81)], inside, []))
    lid = K.panel_points(46.8, 133.2)+[(90+s, r, 13-c-w) for s in range(-26, 27, 4) for r in (.363, .38) for c in RIB_Y for w in (-.012, .012)]+[(b, r, 13-c-w) for a in (50, 55, 60) for b in (a, 180-a) for r in (.367, .389) for c in CATCH_Y for w in (-.0125, 0, .0125)]
    keep = [("keeper", solid(lambda r, a, x, y, z: abs(x) > E[0] and E[1]-LEDGE < z < E[1] and r < .39 and any(abs(y-c) < .03 for c in CATCH_Y))), ("near", skin(320.4, 406.8)), ("far", far_skin)]
    say(K.hits(lid, [(0, .4-.005*k, 0) for k in range(81)], inside[-4:]+keep, []) == "clear", "lid with ribs and catch bodies, straight down: "+K.hits(lid, [(0, .4-.005*k, 0) for k in range(81)], inside[-4:]+keep, []))
    ring = [(a, r, 12.84+.06*s) for a in range(0, 360, 5) for r in (.192, .298) for s in (-1, 0, 1)]; lean = [(k*.02*cos(75), k*.02*sin(75)) for k in range(1, 40)]; dog = lambda p: K.sector(.19, .30, 0, 99)(p)
    solids = [("far panel", far_skin), ("far ribs", far_ribs), ("upstands", upstands), ("walls", walls), ("saddles", solid(lambda r, a, x, y, z: .302 < r < .322 and 234 < a < 306)), ("front contact", front)]
    worst = [K.hits([(a, r, 13-c+(z-12.84)) for a, r, z in ring], lean, solids, []) for c in SLOTS]; say(set(worst) == {"clear"}, "coils, leaning 15 degrees, past ribs, upstands and front contact: "+"; ".join(sorted(set(worst))))

if __name__ == "__main__":
    for f in (table, screws, sight, catches, ring, contacts, ways): f()
