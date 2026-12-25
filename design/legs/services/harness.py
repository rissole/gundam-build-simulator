"""The thigh harness, LG-510, from single pieces: one cable and two sensor leads in a braided sleeve, 2.7 m from the service block to the knee.

Built as a coil on the bench (one turn, r 0.22, both ends and both branches standing out straight); it becomes the accepted mesh when it leaves the bench.
Bench axes, mm: X along the bench, Z up, zero in the middle of the coil at the lower strand. s runs along the trunk from the top end. The two sensor plugs are one another turned half round.
    python3 design/legs/services/harness.py              checks it; writes harness.csv
"""
import math
import common as c
from common import B, P, R, X, Y, Z, Page, Piece, Sub, kit, neg
kit.TOL = .0006
TOP, RAD, LIFT, LONG = -650, 220, 26, 2694                      # x of the top end; the coil; how far the upper strand lies above the lower; the accepted length behind the block
TURN = 2*math.pi*RAD; END = LONG+TOP-TURN                        # x of the bottom end
def on(s, n=0, z=0):
    """The point s along the trunk, n towards the coil's middle and z up from its centre line; and the way it runs there."""
    if s <= -TOP: return (TOP+s, -RAD+n, z), X
    s += TOP
    if s >= TURN: return (s-TURN, -RAD+n, LIFT+z), X
    a = s/RAD; return ((RAD-n)*math.sin(a), -(RAD-n)*math.cos(a), LIFT*a/2/math.pi+z), kit._unit((math.cos(a), math.sin(a), LIFT/TURN))
def run(s0, s1, n=0, z=0):
    stops = [-TOP+TURN*i/40 for i in range(41)]; return [on(s, n, z)[0] for s in [s0]+[q for q in stops if s0 < q < s1]+[s1]]
def T(o, d, t0, t1, r, r0=0, r2=None, m=28): return R(tuple(p+t0*q for p, q in zip(o, d)), d, t1-t0, r, r0, r2, m)
A, Z0, MID = (TOP, -RAD, 0), neg(X), (END, -RAD, LIFT)           # the two ends
B1, B2 = LONG-308, LONG-228                                      # where the two sensor leads leave the trunk (accepted)
x1, x2, yo, yi = on(B1)[0][0], on(B2)[0][0], -RAD+60, -RAD-60
G, D, V = (x1+140, yo, LIFT), X, Y                               # first sensor plug: its cable end, the way it points, the way its elbow turns; accepted 200 mm from the trunk
twin = (2, P((x1+140+x2-435)/2, -RAD, LIFT), Z)
def lead(s, x, side, far):
    pts = [on(s-20, 2.9*side, 3.2)[0], (x-3, -RAD+4*side, LIFT+2), (x, -RAD+9*side, LIFT), (x, -RAD+60*side, LIFT), (far, -RAD+60*side, LIFT)]; bend = [p for p in c.fillet([[v/1000 for v in p] for p in pts[2:]], .03)]
    return run(2.2, s-20, 2.9*side, 3.2)+pts[1:2], bend
l1, l2 = lead(B1, x1, 1, x1+140+132), lead(B2, x2, -1, x2-435-132)
def sheath(line, x, side, far): return c.tube([(x, -RAD+10*side, LIFT)]+line[1:-1]+[(far, -RAD+60*side, LIFT)], 6, 2.95)
s1, s1k = sheath(l1[1], x1, 1, x1+140+14); s2, s2k = sheath(l2[1], x2, -1, x2-435-14)
up, upk = c.tube(run(12.8, B1-8), 10, 8.7, 16); low, lowk = c.tube(run(B2+8, LONG-14.4), 10, 8.7, 16)
def insert(o, d): return [T(o, d, 0, 11.9, 8.5), T(o, d, 11.9, 18, 6.9), T(o, d, 5, 7, 9)], [R(tuple(p+q for p, q in zip(o, (0, 4.5*math.cos(math.radians(72*i)), 4.5*math.sin(math.radians(72*i))))), d, 7, .7, m=8) for i in range(5)]
i1, i1k = insert((TOP-15.9, -RAD, 0), X); i2, i2k = insert((END-.2, -RAD, LIFT), Z0); E = tuple(p+136.8*q for p, q in zip(G, D)); box = lambda x: (x, -RAD, LIFT)
def lug(a): return kit.prism([(( -RAD+r*math.cos(math.radians(a+b)))/1000, r*math.sin(math.radians(a+b))/1000) for r, b in ((10.5, -20), (14.2, -16), (14.2, 16), (10.5, 20))], "x", (TOP-8.2)/1000, (TOP-5)/1000)
ties = [150*i for i in range(1, 18) if i != 16]; SLIDE = "Pulled along the coil by hand; it stretches wide as it is bunched up"
black, metal = dict(mat="rubber", made="plastic braid"), dict(mat="frame", made="aluminium")
HARNESS = Sub("harness", "Thigh harness", (790, 799), [-.7, .7, -.36, .26, -.03, .07], [
    Page("h1", "Cable core", "lay in a coil, pull over", "bench", "Pull the braided sleeves over the harness cables first.", "One cable and two thin leads lie side by side in a coil; a braided sleeve slides over them and leaves a gap where the leads come out."),
    Page("h2", "End plugs", "push till it clicks", "bench", "Click both contact inserts into the harness's end plugs first.", "The top end gets a ring for a quarter turn, the knee end a round plug with a clamp nut."),
    Page("h3", "Branch box", "close two halves", "bench", "Close the branch box round the harness first.", "Two equal halves click together where the sensor leads leave, one to each side."),
    Page("h4", "Sensor plugs", "thread on, screw up", "bench", "Screw both sensor plugs together first.", "Sleeve, nut, bush, grip, ring and elbow go on each lead in a row, like beads; the nut squeezes the bush."),
    Page("h5", "Ties", "one sweep", "bench", "Close every tie along the harness first.", "One tie every hand's breadth, all along the coil."),
    Page("h6", "Lamp test", "clip a lamp on each end", "bench", "Light the test lamp on all three harness ends first.", "A test lamp clips onto each lower end in turn, the battery onto the top: all three light up.", kind="test", extra=15)], [
    Piece("LG-790", "Trunk cable", "h1", c.tube(run(2.2, LONG-17.9, 0, -3.4), 3.6, m=10), "Power and data down to the shin", "Its pins sit in both contact inserts", "Lies on the bench", mat="yellow", made="copper and rubber", ready="Loom: a soft cable", apart=(0, 0, -.06)),
    Piece("LG-791-1", "Sensor lead, short", "h1", c.tube(l1[0]+l1[1], 2.8, m=8), "Reads the outer knee cylinder's sensor", "Its pins sit in the contact inserts", "Lies on the bench", mat="copper", made="copper and rubber", ready="Loom: a soft lead", apart=(0, 0, -.03)),
    Piece("LG-791-2", "Sensor lead, long", "h1", c.tube(l2[0]+l2[1], 2.8, m=8), "Reads the inner knee cylinder's sensor", "Its pins sit in the contact inserts", "Lies on the bench", mat="copper", made="copper and rubber", ready="Loom: a soft lead", apart=(0, 0, -.03)),
    Piece("LG-792-1", "Trunk sleeve, long", "h1", up, "Guards the cables from chafing", "A tie on the top plug's tail; the branch box on the other end", SLIDE, cut=upk, apart=(0, 0, .05), **black),
    Piece("LG-792-2", "Trunk sleeve, short", "h1", low, "Guards the cable from chafing", "The branch box on one end, the clamp nut on the other", SLIDE, cut=lowk, apart=(0, 0, .05), **black),
    Piece("LG-793", "Quarter-turn ring", "h2", [R((TOP-8.2, -RAD, 0), X, 8.6, 12.4), kit.hexa(P(TOP+.4, -RAD, 0), X, .0086, .02425), R((TOP+9, -RAD, 0), X, 3, 14, r2=11), lug(0), lug(180)], "Two lugs lock the harness to the service block", "Turns freely between the plug's flange and the sleeve", "Slips on the harness", cut=[R((TOP-9, -RAD, 0), X, 22, 10.1)], way=[P(-60, 0, 0)], mat="yellow", made="aluminium", carry="pocket", apart=P(-40, 0, 0)),
    Piece("LG-794", "Top plug", "h2", [T(A, X, -16, -8.4, 12), T(A, X, -8.4, 12.7, 10), T(A, X, 12.7, 32, 8.6)], "Holds the contacts in the service block's socket", "Its tail sits in the sleeve under a tie", "Tight in the sleeve", cut=[T(A, X, -17, -4, 8.6), T(A, X, -5, 33, 7.2), T(A, X, -11.1, -8.7, 9.1)], way=[P(-80, 0, 0)], carry="pocket", apart=P(-85, 0, 0), **metal),
    Piece("LG-798@top", "Contact insert", "h2", i1, "The harness's contacts", "Clicks into a groove in its plug", "Its own spring tongues", cut=i1k, way=[P(-30, 0, 0)], mat="rubber", made="plastic and gold contacts", ready="Sealed contact insert, 18 mm", carry="pocket", apart=P(-125, 0, 0)),
    Piece("LG-796-B", "Clamp nut", "h2", [T(MID, Z0, 9.1, 13, 17, r2=13), T(MID, Z0, 13, 19, 13)], "Squeezes the sleeve onto the knee plug's tail", "Threads onto the knee plug", "Slips on the sleeve", cut=[T(MID, Z0, 9, 14.2, 11.5), T(MID, Z0, 14, 20, 10.05)], way=[P(60, 0, 0)], mat="steel", made="steel", carry="pocket", apart=P(40, 0, 0)),
    Piece("LG-796-A", "Knee plug", "h2", [T(MID, Z0, .4, 9, 17), T(MID, Z0, 9, 14.1, 11.5), T(MID, Z0, 14.1, 34, 8.6)], "Hands power and data on to the crossover at the knee", "Its tail sits in the sleeve; the clamp nut holds it", "Tight in the sleeve", cut=[T(MID, Z0, -1, 12, 8.6), T(MID, Z0, 11, 35, 7.2), T(MID, Z0, 4.6, 7, 9.1)], way=[P(80, 0, 0)], carry="pocket", apart=P(75, 0, 0), **metal),
    Piece("LG-798", "Contact insert", "h2", i2, "The harness's contacts", "Clicks into a groove in its plug", "Its own spring tongues", cut=i2k, way=[P(30, 0, 0)], mat="rubber", made="plastic and gold contacts", ready="Sealed contact insert, 18 mm", carry="pocket", apart=P(115, 0, 0)),
    Piece("LG-795", "Branch box half", "h3", [R(box(x1-20), X, x2-x1+40, 11.5)], "Lets a sensor lead out and closes the gap in the sleeve", "Clicks to its twin over both sleeve ends", "Its clicks", cut=[R(box(x1-21), X, 13.1, 10.02), R(box(x2+7.9), X, 13.1, 10.02), R(box(x1-9), X, x2-x1+18, 8.9), B(x1-30, x2+30, -RAD-20, -RAD, LIFT-20, LIFT+20), R((x1, -RAD+2, LIFT), Y, 20, 5.6)], around=(2, P((x1+x2)/2, -RAD, LIFT), Z), way=[P(0, 22, 0)], mat="rubber", made="plastic", carry="pocket", apart=(0, .04, 0)),
    Piece("LG-792-3", "Branch sleeve, short", "h4", s1, "Guards the lead from chafing", "Squeezed in the branch box and by the bush", "Pulled over the lead by hand", cut=s1k, apart=(0, .04, .04), **black),
    Piece("LG-792-4", "Branch sleeve, long", "h4", s2, "Guards the lead from chafing", "Squeezed in the branch box and by the bush", "Pulled over the lead by hand", cut=s2k, apart=(0, -.04, .04), **black),
    Piece("LG-797-A", "Gland nut", "h4", [T(G, D, 0, 24, 14, m=8)], "Squeezes the bush onto the lead", "Threads onto the grip", "Slips on the lead", cut=[T(G, D, -1, 5, 6.4), T(G, D, 4.4, 25, 9.1)], around=twin, way=[P(180, 0, 0)], mat="steel", carry="pocket", apart=P(20, 0, 0)),
    Piece("OR-012", "Bush", "h4", [T(G, D, 4.5, 13.5, 9, 6)], "Grips the lead and keeps water out", "Squeezed between nut and grip", "Slips on the lead", around=twin, way=[P(170, 0, 0)], mat="copper", made="rubber", carry="pocket", apart=P(45, 0, 0)),
    Piece("LG-797-B", "Grip", "h4", [T(G, D, 13.6, 24.2, 9.05), T(G, D, 24.2, 84, 10)], "What the hand holds when the plug goes onto the sensor", "Threads into the nut and onto the elbow", "Slips on the lead", cut=[T(G, D, 13, 85, 7.4)], around=twin, way=[P(160, 0, 0)], carry="pocket", apart=P(75, 0, 0), **metal),
    Piece("LG-797-C", "Finger ring", "h4", [T(G, D, 84.3, 90, 10, r2=13), T(G, D, 90, 106, 13), T(G, D, 106, 109.8, 13, r2=10)], "Two fingers pull here to take the plug off", "Trapped between grip and elbow", "Slips on the lead", cut=[T(G, D, 84, 110, 8.6)], around=twin, way=[P(110, 0, 0)], mat="yellow", made="aluminium", carry="pocket", apart=P(105, 0, 0)),
    Piece("LG-797-D", "Elbow", "h4", [T(G, D, 72, 84.2, 7.35), T(G, D, 84.2, 110, 8.55), T(G, D, 110, 123, 10, r2=9), T(G, D, 123, 136.8, 9), kit.ball(P(*E), .009, n=8), T(E, V, 0, 21.6, 9)], "Turns the plug square onto the sensor", "Threads into the grip", "Its thread", cut=[T(G, D, 71, 136.8, 6), T(E, V, -4, 22, 6.6), kit.ball(P(*E), .006, n=6)], around=twin, way=[P(100, 0, 0)], carry="pocket", apart=P(150, 0, 0), **metal),
    Piece("LG-798-S", "Sensor contact insert", "h4", [T(E, V, 9, 21, 6.55), T(E, V, -3, 9, 2.8), T(E, V, 14, 16, 6.9)], "Meets the sensor's pins", "Clicks into the elbow", "Its own spring tongues", cut=[R(tuple(p+q for p, q in zip(E, (3*math.cos(math.radians(120*i)), 16, 3*math.sin(math.radians(120*i))))), V, 6, .7, m=8) for i in range(3)], around=twin, way=[P(0, 30, 0)], mat="rubber", made="plastic and gold contacts", ready="Sealed contact insert, 24 mm", carry="pocket", apart=P(150, 40, 0)),
    Piece("LG-799-S", "Small tie", "h4", [R((x, y, LIFT), X, 10, 7.3, 5.95) for x, y in ((x1+85, yo),)], "Holds the sleeve tight on the lead", "Its tail locks in its head", "Its lock", at=[(0, 0, 0)]+[P(x2-90-150*i-x1-90, -120, 0) for i in range(3)], mat="frame", made="plastic", carry="pocket", apart=(0, 0, .09)),
    Piece("LG-799", "Band", "h5", [R((-5, 0, 0), X, 10, 11.3, 9.9)], "Keeps sleeve and cables one bundle; the first clamps the sleeve on the top plug's tail", "Springs shut round the harness", "Its own spring", mat="frame", made="spring steel", carry="pocket", apart=(0, 0, .1))],
    fits=[("LG-794", "LG-798@top", "its tongues spring in"), ("LG-796-A", "LG-798", "its tongues spring in"), ("LG-797-D", "LG-798-S", "its tongues spring in"), ("LG-799", "LG-792-1", "the band squeezes the sleeve"), ("LG-799", "LG-792-2", "the band squeezes the sleeve"), ("LG-795", "LG-792-3", "the box grips the sleeve"), ("LG-795", "LG-792-4", "the box grips the sleeve")], view=(35, 45))
BANDS = HARNESS.pieces[-1]; BANDS.placed = [kit.Placed(BANDS, P(*o), kit.turned((0, 0, 0), Z, math.degrees(math.atan2(d[1], d[0])))[0]) for o, d in map(on, [24]+ties)]
SUBS = [HARNESS]
def extra():
    every = [q for g in HARNESS.pieces for q in g.placed]; bad = []; mid = (TOP+END)/2
    if max(abs(1000*v-mid) for q in every for v in (q.lo[0], q.hi[0])) > 800: bad.append("longer than a bench's long hold")
    prof = lambda s: 14 if s <= 9 else 14-(s-9) if s <= 12 else 17 if s >= LONG-9 else 17-(LONG-9-s) if s > LONG-13 else 13 if s >= LONG-19 else 11.3
    for q in every:                                              # the trunk's radius against the accepted harness; the branch box is the one thing new
        if kit.short(q.key) in ("LG-792-3", "LG-792-4", "LG-799-S", "LG-791-1", "LG-791-2") or kit.short(q.key)[:6] == "LG-797" or q.key in ("OR-012", "LG-798-S"): continue
        for f in q.faces():
            for v in f[0]:
                p = tuple(1000*a for a in v)
                if abs(p[0]) > 95 and TOP <= p[0] <= END and (d := math.dist(p[1:], (-RAD, 0 if p[0] < 0 else LIFT))) < 19 and (d := d-prof(p[0]-TOP+(TURN if p[0] > 0 else 0))) > .3: bad.append(f"{q.key} stands {d:.1f} mm out of the accepted trunk at x {p[0]:.0f}")
    return sorted(set(bad))
if __name__ == "__main__": raise SystemExit(bool(c.run(SUBS, extra, "harness")))
