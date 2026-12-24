#!/usr/bin/env python3
"""Power core breakdown: the parts table, latch draw, seals, weights, the ring under the crane, the crane's slide, the dock bolts
from the real ropes, the new clamps, and refusals when parts come off again. Run: python3 design/torso/core/breakdown_checks.py

Sizes come from core_checks.py (K), in its rig axes. Densities and loads are this file's own choices."""
import csv, math, os
import core_checks as K
AX, AY, pi = K.AX, K.AY, math.pi
ok = lambda c: "ok  " if c else "NO  "
TAPER, NOSE = .007, .014                                   # latch bolt nose: how much thinner at its tip, how long
SEAL = (.241, .263, .013, .240, .270, .010)                # outer seal: from, to, thick; its groove: from, to, deep
BUFF = (.155, .178, .018, .153, .180, .008)                # heart's rubber ring, the same way
WALL, GAP, SLOT_R = .020, .002, .27                        # coil slot walls: thick, clearance each side, how far in they reach
POST, ARM, TURN, BAR = 2.67, .58, 100, .12                 # clamp posts' x, arm length, how far they turn aside, the bar's middle over the arms'
STEP = (.48, .012, .07)                                    # over the head the arm steps up, clear of the rubber and its plate: from here out; underside, top, over the arm's middle
SHOE = (.458, .480, 41, 53, 12.83, 12.93)                  # front bridge's shoe on each pad: radius, angle, depth
ROPES = (-2.0, -.6, .6, 2.0); ROPE_Y = -2.30               # rear ropes, robot X and Y (workshop-layout.json: rear_*)

def table():
    rows = list(csv.DictReader(open(os.path.join(K.ROOT, "design/torso/core/core-components.csv"))))
    n = lambda c: sum(int(r["qty"]) for r in rows if r["category"] == c)
    print("PARTS %s%d loose parts, %d loose bolts, %d captive; %d part types, %d bolt types; ids unique: %s" % (ok((n("part"), n("bolt"), n("captive")) == (23, 18, 4)), n("part"), n("bolt"), n("captive"),
        sum(r["category"] == "part" for r in rows), sum(r["category"] == "bolt" for r in rows), len({r["part_id"] for r in rows}) == len(rows)))

def latch():
    radius = lambda tip, r: K.LR-TAPER*max(0, 1-(tip-r)/NOSE)                                              # the bolt's radius where it passes r
    hole = K.LR+.001; proud = max(SEAL[2]-SEAL[5], BUFF[2]-BUFF[5]-(K.SEAT-K.HEART_IN)); turn = K.UP-K.SHUT
    pull = lambda left: hole-radius(K.TIP-K.bolt(left), K.WELL)                                            # how far off its seat the door may still stand
    first = next(v/10 for v in range(1200) if K.TIP-K.bolt(turn-v/10) >= K.WELL); done = next(v/10 for v in range(1200) if K.TIP-K.bolt(turn-v/10) >= K.WELL+NOSE)
    print("LATCH %sthe rubbers hold the door %.0f mm off its seat; a bolt's nose still enters at up to %.0f mm; the noses draw it on from %.0f to %.0f deg of the pull, before the snatch at %.0f" % (
        ok(hole-K.LR+TAPER > proud and done < turn-K.SNAP), 1000*proud, 1000*pull(turn-first-.01), first, done, turn-K.SNAP))
    for name, s in (("outer seal", SEAL), ("heart's rubber", BUFF)): print("  %s: %.0f x %.0f mm in a %.0f x %.0f groove, %.0f mm proud, %.0f mm of the door's 20 left behind it, %s" % (name, 1000*(s[1]-s[0]), 1000*s[2], 1000*(s[4]-s[3]), 1000*s[5], 1000*(s[2]-s[5]), 20-1000*s[5], "fills %.0f%%%% of the groove once shut" .replace("%%%%","%%") % (100*(s[1]-s[0])*s[2]/((s[4]-s[3])*s[5])) if s is SEAL else "squeezed 5 of 18 mm, free to bulge"))
    skin = [K.polar(r, a, K.SEAT-s[2]+s[5]) for s in (SEAL, BUFF) for r in s[:2] for a in range(0, 360, 6)]; solids = [("ring", K.rear()), ("heart", K.heart())]
    touch = [t/10 for t in range(0, 1001) for q in skin if any(s(K.swing(q, t/10)) for _, s in solids)]
    print("  %swith both rubbers on, the swing first touches at %.1f deg and is clear from there to 100" % (ok(max(touch) < 2), max(touch)))
    force = 4e6*(pi*(SEAL[0]+SEAL[1])*.010+pi*(BUFF[0]+BUFF[1])*.010)/10; print("  squeezing both rubbers takes about %.0f kN, %.1f kN a bolt (0.4 MPa on a 10 mm line)" % (force/1000, force/8000))

def weights():
    tube = lambda r0, r1, l, share=1: pi*(r1*r1-r0*r0)*l*share; s, al, cu = 7850, 2700, 8960*.65; mid = (K.Z0+K.Z1)/2
    out = lambda cell: [("shell, panels and lid", al*(tube(K.RI, K.R, 1.6)+tube(K.LIP, K.RI, .06)+tube(0, K.LIP, .03)+4*tube(K.LIP, K.RI, .164, 76/360)), mid), ("nose plug and rails", s*(tube(0, .09, .08)+2*.0009*1.6), 13.1),
        ("ring", s*(tube(K.BORE, K.RF, .03)+tube(K.WELL, K.RF, .08, .93)), 14.09), ("coils", 4*cu*tube(.19, .30, .12), 13.38), ("heart ends", s*.5*(tube(0, .18, .52)), 13.4),
        ("heart cell", cell*tube(0, .175, .78), 13.39), ("door", s*(tube(0, K.DOOR, .02)+tube(K.RIM, K.DOOR, .06, .8)+8*tube(0, K.LR, .23)+tube(0, K.BOSS, .13)+.0014), 14.12)]
    print("WEIGHT (steel ring, door and heart ends; light-alloy shell; copper coils 65% full; the cell's density is a guess)"); worst = 0
    for cell in (2000, 4000, 8000):
        p = out(cell); m = sum(a[1] for a in p); y = 13-sum(a[1]*a[2] for a in p)/m; rear = (.15-y)/1.395; worst = max(worst, m*rear)
        print("  cell %d kg/m3: %.2f t, balance at Y %+.2f; the yoke carries %.0f%%, %.1f kN" % (cell, m/1000, y, 100*rear, m*rear*9.81/1000))
        if cell == 4000: print("    "+", ".join("%s %.0f kg" % a[:2] for a in p)); door = p[-1][1]
    W = 2*worst*9.81; n = W/(2*math.cos(math.radians(52)))                                                    # twice the heaviest case, for the crane's start
    print("RING UNDER THE YOKE, at twice the heaviest load (%.0f kN)" % (W/1000))
    bolt = 157*.6*640; print("  each finger presses %.0f kN on its notch side (%.1f MPa) and is pushed outwards %.0f kN; each top joint's M16 takes %.0f kN of its %.0f; %.0fx to spare" % (n/1000, n/(42*120), n*math.sin(math.radians(52))/1000, W/2000, bolt/1000, bolt/(W/2)))
    spread, arm = n*math.sin(math.radians(52)), 1000*(.545-.445*math.sin(math.radians(52))); print("  the yoke's arch, 90 x 40 mm: bent by %.1f kNm, %.0f MPa (mild steel yields at 250)" % (spread*arm/1e6+W/2*.17/1000, (spread*arm+W/2*170)/(40*90**2/6)))
    f = door*9.81*.42/.167; print("HINGE door %.0f kg, hanging open: %.1f kN on each barrel; its two 16 mm pin ends see %.0f MPa shear, %.0f MPa in 8 mm sockets; %.1f mm of ring stays behind an outer socket" % (door, f/1000, math.hypot(f, door*4.9)/2/201, math.hypot(f, door*4.9)/2/128, 1000*(K.WELL*math.sin(math.radians(22.5))-K.LR*math.cos(math.radians(22.5))-K.BARREL[1])-8))

def shoes():
    r0, r1, a0, a1, z0, z1 = SHOE; p = [K.polar(r0+(r1-r0)*i/2, b, z0+(z1-z0)*k/5) for i in range(3) for a in range(a0, a1+1, 2) for b in (a, 180-a) for k in range(6)]
    leg = [(AX+s*x, AY+y, z) for s in (-1, 1) for x in (.28, .34) for y in (.40, .47, .55, .61) for z in (12.83, 12.87)]; grip = [(AX+x, AY+y, z) for x in (.36, .42, .48) for y in (.29, .35) for z in (12.83, 12.87)]
    return p+leg+grip+[(AX+.05*i, AY+y, z) for i in range(-7, 8) for y in (.55, .61) for z in (12.83, 12.87)]
def clamp(turn, lift=K.JAW_LIFT):
    """Sampled points on both arms, the hubs, the heads and the joining bar with its grip."""
    p = []; t = math.radians(turn); c, n = math.cos(t), -math.sin(t); y = 1.77+lift
    for z in (12.65, 13.75):
        p += [(POST+u*c-w*n, y+v, z+u*n+w*c) for u in [ARM*k/20 for k in range(21)] for w in (-.05, .05) for v in ((-.05, .05) if u < STEP[0] else STEP[1:])]+[(POST+.055*math.cos(k), y+v, z+.055*math.sin(k)) for k in range(7) for v in (-.07, .07)]
        p += [(POST+(ARM+i)*c-w*n, y-.05, z+(ARM+i)*n+w*c) for i in (-.06, .06) for w in (-.075, .075)]
    x, dz = POST+ARM*c, ARM*n; p += [(x+i, y+BAR, z+dz) for i in (-.03, .03) for z in [12.34+.047*k for k in range(31)]]+[(x+i, y-.27+.04*k, 12.36+dz) for i in (-.015, .015) for k in range(9)]
    return p

def crane():
    solids = [("ring", K.rear()), ("shut door", K.door(0, K.SHUT)), ("shell", K.sector(-1, K.R, K.Z0, K.Z1)), ("front pad", K.sector(K.R, K.PAD_R, 12.75, 12.95, K.SEAM_TOP-7.5, K.SEAM_TOP+7.5)), ("front pad", K.sector(K.R, K.PAD_R, 12.75, 12.95, 172.5-K.SEAM_TOP, 187.5-K.SEAM_TOP))]
    rigging = shoes()+K.yoke_points(); aside = clamp(TURN)
    path = [(k*.02, .14) for k in range(40, -1, -1)]+[(0, .14-.005*k) for k in range(29)]
    hit = next((("%s at %.2f up, %.2f behind" % (n, dy, dz)) for dy, dz in path for q in rigging for n, s in solids if s((q[0], q[1]+dy, q[2]+dz))), "clear")
    near = min(math.dist(a, (q[0], q[1]+dy, q[2]+dz)) for dy, dz in path[::4]+path[-1:] for q in rigging[::3] for a in aside)
    print("CRANE both ends down 0.14 m behind, then forward together: %s%s; nearest the turned clamps %.2f m" % (ok(hit == "clear"), hit, near))
    y = lambda q, back=.14: 13-(q[2]+back); up = max(y(q) for q in K.yoke_points()); print("  in the dock the yoke backs off 0.14 m and rises at Y %.2f: %s%.2f m behind the chest frame (Y -1.12), and %.2f m inside each backpack rail (X 0.76)" % (up, ok(up < -1.12), -1.12-up, .76-max(abs(q[0]-AX) for q in K.yoke_points())))

def ropes():
    print("DOCK BOLTS FROM THE REAR ROPES (Y %.2f; eye from 0.6 below the axis to 1.2 above; hanging still)" % ROPE_Y); shut = K.door(0, K.SHUT)
    for name, a in (("right", 0), ("top", 90), ("left", 180), ("bottom", 270)):
        p = K.polar(.445, a, K.Z2+.005); line = []
        for x in ROPES:
            eyes = [(AX+x, AY-.6+.1*k, 13-ROPE_Y) for k in range(19)]; e = [q for q in eyes if math.dist(q, p) < K.REACH]
            line.append("%+.1f: %s" % (x, "%.0f%%/%.0f%%" % tuple(100*sum(K.free(p, q, s, []) for q in e)/len(e) for s in ([shut], [shut, K.yoke])) if e else "out of reach"))
        print("  %-6s in sight, yoke off/on, from X %s" % (name, "; ".join(line)))

def clamps():
    down, aside = clamp(0, 0), clamp(TURN); side = max(q[0] for q in aside)
    print("CLAMPS posts at x %.2f: sleeves %.2f m off the shell; aside, everything %.2f m off it" % (POST, AX-K.R-POST-.045, AX-K.R-side))
    core = [("lid on its catches", K.sector(-1, K.R+K.PROUD, K.Z0, K.Z1)), ("ring", K.sector(-1, K.RF, K.Z1, K.Z2)), ("nose", K.sector(-1, .09, 12.35, K.Z0))]
    under = BAR-.03-.07; lap = [t for t in range(TURN+1) if abs(ARM*math.cos(math.radians(t))) < .085]                     # hubs are 0.14 high
    print("  %sat the head the arm runs %.0f mm over the rubber, for its steel plate, and %.0f mm under the bar" % (ok(STEP[1] >= .012 and BAR-.03 > STEP[2]), 1000*STEP[1], 1000*(BAR-.03-STEP[2]))); print("  %sthe bar passes over the front hub from %d to %d deg, %.0f mm above it and %.0f mm above the arms" % (ok(under > .01), lap[0], lap[-1], 1000*under, 1000*(BAR-.08)))
    print("  turning over the raised lid: %s" % next(("HITS "+n for t in range(0, TURN+1, 4) for q in clamp(t) for n, s in core if s(q)), "clear"))
    g = lambda t, l: (POST+ARM*math.cos(math.radians(t)), 1.66+l, 12.36-ARM*math.sin(math.radians(t))); eye = (4.55, K.EYE, 12.15); print("  the bar's grip from (4.55, 12.15): %.2f m over the lid, %.2f m aside (reach %.2f); %.2f m up" % (math.dist(eye, g(0, .25)), math.dist(eye, g(TURN, .25)), K.REACH, 1.91))

def inside():
    pitch = K.COILS[1]-K.COILS[0]; w = K.COIL[2]+2*(GAP+WALL); print("COIL SLOTS %.0f mm walls, %.0f mm clear each side, up to radius %.2f: %.0f mm along each, %.0f mm between them; heart passes %.0f mm inside them" % (1000*WALL, 1000*GAP, SLOT_R, 1000*w, 1000*(pitch-w), 1000*(SLOT_R-K.HEART[0])))
    walls = [K.sector(SLOT_R, K.RI, z+s*(K.COIL[2]/2+GAP)-(WALL if s < 0 else 0), z+s*(K.COIL[2]/2+GAP)+(WALL if s > 0 else 0), 232, 308) for z in K.COILS for s in (-1, 1)]; box = K.rig("aside"); spots = K.stands(box)
    for z in (12.70, 13.23, 13.76): f = K.look(K.polar(K.RI-.03, 205, z), K.out(25), [K.bottom(), K.far()]+walls, box, spots); print("  %sfar panel bolt at z %.2f past the higher walls: %d standing places, nearest %.2f m" % (ok(any(k[1] == "standing" for k in f)), z, sum(k[1] == "standing" for k in f), min(f)[0] if f else 9))
    corner = max(math.hypot(.20, y) for y in (.15, .2235)); rim = K.LIP*math.sin(math.radians(K.SEAM_TOP-90))
    print("NOSE COVER 0.40 wide, cut straight across 0.15 above the axis: %scorners at radius %.3f in the 0.30 hole; slid down it clears the far panel's rim by %.0f mm" % (ok(corner <= .3003), corner, 1000*(abs(rim)-.20)))

def upstands(q):
    x, y, z = q[0]-AX, q[1]-AY, q[2]; r, a = math.hypot(x, y), math.degrees(math.atan2(y, x)) % 360
    return .378 < r < .390 and (320.4 <= a < 340.4 or 199.6 < a <= 219.6) and any(abs(z-w) < .05 for w in (12.70, 13.23, 13.76))
def quarter(m, out=0):
    """A ring quarter centred on m degrees, slid `out` from its place: floor laps to radius 0.42, walls, notches."""
    dx, dy = out*math.cos(math.radians(m)), out*math.sin(math.radians(m))
    def inside(q):
        x, y, z = q[0]-AX-dx, q[1]-AY-dy, q[2]; r = math.hypot(x, y); a = (math.degrees(math.atan2(y, x))-m+180) % 360-180
        if not (K.BORE < r < K.RF and K.Z1 < z < K.Z2): return False
        if z < K.SEAT: return abs(a) < 38 or r < .42 and (-50 < a < 40 if z < K.Z1+.013 else -40 < a < 50)
        return r > K.WELL and abs(a) < (38 if r > .42 else 45)
    return inside
def ways():
    pts = [K.polar(r, a, z) for r in (.20, .27, .33, .39, .405, .415, .43, .465) for a in range(0, 360, 1) for z in (K.Z1+.003, K.Z1+.010, K.Z1+.016, K.Z1+.027, K.SEAT+.005, K.Z2-.005)]
    print("WAYS IN"); bad = []
    for n, m in enumerate((180, 270, 0, 90)):
        here = [quarter(k) for k in (180, 270, 0, 90)[:n]]; me = quarter(m); mine = [q for q in pts if me(q)]; c, s = math.cos(math.radians(m)), math.sin(math.radians(m))
        bad += [(m, o) for o in range(0, 201, 4) for q in mine if any(h((q[0]+c*o/1000, q[1]+s*o/1000, q[2])) for h in here)]
    print("  %sring quarters, each sliding in from outside, in the order far, bottom, near, top: %s" % (ok(not bad), "clear" if not bad else sorted(set(bad))[:3]))
    walls = [("slot wall", K.sector(SLOT_R, K.RI, z+s*(K.COIL[2]/2+GAP+WALL/2)-WALL/2, z+s*(K.COIL[2]/2+GAP+WALL/2)+WALL/2, 232, 308)) for z in K.COILS for s in (-1, 1)]; base = [("bottom shell", K.bottom()), ("upstand", upstands)]+walls
    path = [(1.8-.04*k, .15, .04) for k in range(48)]+[(-.08, .15-.005*k, .04) for k in range(31)]+[(-.08, 0, .04-.005*k) for k in range(9)]+[(-.08+.005*k, 0, 0) for k in range(17)]; aside = clamp(TURN)
    print("  far panel over the empty bottom shell 0.15 up and 0.04 to the rear, 0.08 past its place, down, forward, then back in: %s; nearest it comes to the turned clamps %.0f mm" % (K.hits(K.panel_points(180-K.SEAM_TOP, 180-K.SEAM_LOW), path, base, []), 1000*(AX-K.R-.08-max(q[0] for q in aside))))
    skin = [(a, r, z) for a in range(0, 360, 4) for r in (K.COIL[0]+.002, K.COIL[1]-.002) for z in (13.54-.058, 13.54, 13.54+.058)]; lean = lambda d: [(k*.02*math.cos(math.radians(d)), k*.02*math.sin(math.radians(d))) for k in range(40)]
    for d in (90, 75): print("  coil in from %d deg: %s" % (d, K.hits(skin, lean(d), base+[("far panel", K.far())], [])))

OFF = {  # taking things off again: what must go first, and what the player is told while it is still on
    ("docked", 1): ("Slide the core into the dock first.", ("hooked", 1)),
    ("docked", 0): ("Crane the core back to the rig first.", ("bolted", 0), ("hooked", 1)),
    ("bolted", 1): ("Bolt the core into the dock first.", ("docked", 1)),
    ("bolted", 0): ("Undo the four dock bolts first.", ("cable", 0), ("hooked", 1)),
    ("cable", 1): ("Plug in the core's power cable first.", ("bolted", 1)),
    ("cable", 0): ("Unplug the core's power cable first.", ("pack", 0), ("hooked", 1)),
    ("pack", 1): ("", ("cable", 1), ("latched", 1), ("hooked", 0)),                                        # an open door swings through its place
    ("pack", 0): ("Take the backpack off first.", ("hooked", 0)),
    ("latched", 0): ("Pull the door lever up first.", ("hooked", 0), ("pack", 0)),
    ("hooked", 0): ("Unhook the crane first.", ("bolted", 1, "docked")),                                   # in the dock the crane holds the core until its bolts are in
    ("hooked", 1): ("Hook the crane onto the core first.", ("pack", 0), ("latched", 1), ("front pads", 1), ("over", 0)),
    ("over", 1): ("Swing the clamps over the lid first.", ("docked", 0), ("hooked", 0), ("lid", 1)),
    ("front pads", 0): ("Take off the front lifting pads first.", ("docked", 0), ("hooked", 0)),
    ("lid", 0): ("Take the lid off first.", ("front pads", 0), ("over", 0)),
    ("near", 0): ("Take off the near panel first.", ("lid", 0)),
    ("shut", 0): ("Open the door first.", ("latched", 0)),
    ("home", 0): ("Pull the heart back first.", ("docked", 0), ("hooked", 0), ("shut", 0)),
    ("in", 0): ("Take the heart out first.", ("home", 0)),
    ("nose", 0): ("Slide the nose cover up first.", ("near", 0)),
    ("leads", 0): ("Unplug the coil leads first.", ("nose", 0)),
    ("coils", 0): ("Take out the four coils first.", ("in", 0), ("leads", 0)),
    ("hung", 0): ("Take the door off first.", ("in", 0)),
    ("ring", 0): ("Take off the rear ring first.", ("hung", 0)),
    ("far", 0): ("Take off the far panel first.", ("ring", 0)),
    ("shell", 0): ("", ("coils", 0), ("far", 0)),
    ("joined", 0): ("", ("in", 0))}

if __name__ == "__main__":
    for f in (table, latch, weights, crane, ropes, clamps, inside, ways): f()
    print("ON AND OFF AGAIN: ", end=""); K.refusals({**K.WAITS, **OFF})
