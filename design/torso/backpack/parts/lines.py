#!/usr/bin/env python3
"""Power: two plug carriers in the spine's tubes, the spine's wiring, side sockets, a coiled line to each engine, a lead to each swivel motor. Page: lines.md. Run: see kit.py. Robot axes, right side written, mirror "x" makes the left. Drawn at home: carriers pushed in, boosters shut."""
import copy, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import box, prism, rod, pipe, turned, to_robot, Shape, Piece, Placed, Page, Sub

X, Y, Z, O = (1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, 0)
P = []
def add(*a, **k): k.setdefault("mirror", "x"); q = Piece(*a, **k); P.append(q); return q
FX = ((-1, 0, 0), (0, 1, 0), (0, 0, 1))
def place(q, *frames):
    """Put a piece written in plug axes (x out of the socket, y toward the cable's outlet) at each frame, and mirrored."""
    q.placed = [Placed(q, o, R) for R, o in frames]+[Placed(q, kit._mv(FX, o), kit._mm(FX, R)) for R, o in frames]; return q
def frame(x, y, o): x = kit._unit(x); d = kit._dot(x, y); y = kit._unit(tuple(b-d*a for a, b in zip(x, y))); return tuple(zip(x, y, kit._cross(x, y))), tuple(o)
sub = lambda a, b: tuple(q-p for p, q in zip(a, b)); along = lambda p, d, n: tuple(a+n*b for a, b in zip(p, d))
RB = kit.BOOSTER[1][0]; bv = lambda v: kit._mv(RB, v)

# ==== the four places where a plug or block sits: chest, side socket, line at the spine, line at the engine ====
CARRY, NOSE, TRAVEL = (.35, 12.82), -1.12, .40                          # the carrier's axis (X, Z), its front face when home, and its way
SIDE, FACE = (-2.10, 13.35), .5795
F_NOSE = frame((0, -1, 0), (1, 0, 0), (CARRY[0], NOSE, CARRY[1]))       # block's front looks at -x of its frame
F_CAN = frame((-1, 0, 0), (0, -1, 0), (FACE-.001, *SIDE))
F_SPINE = frame(X, (0, -1, .10), (FACE+.0005, *SIDE)); B_SPINE = frame(X, Y, (FACE+.0005, *SIDE))      # F_ the shell with its slanted outlet, B_ its pin block, always first pin up
OUT_A = -.05
F_ENG = frame(bv((0, -1, 0)), bv((-1, 0, OUT_A)), to_robot((0, -.5715, -.18))); B_ENG = frame(bv((0, -1, 0)), bv(X), to_robot((0, -.5715, -.18)))

# ==== 1 pin blocks into their shells ====
LIP = .034
nose = add("BP-721", "Nose shell", "blocks", [rod((.35, NOSE-.080, 12.82), Y, .080, .058, .0498, m=28), rod((.35, NOSE-.115, 12.82), Y, .035, .0598, .0498, m=28), rod((.35, NOSE-.044, 12.82), Y, .008, .0498, .044, m=28)], "front of a carrier: its rim meets the chest's socket", "fine thread into the carrier tube", "the bench", way=[(0, 0, .2)], cut=[rod((.35, NOSE-.0075, 12.82), Y, .003, .0515, m=28)], mat="steel", apart=(0, .62, 0))
can = add("BP-722", "Side can", "wings", [rod((.478, *SIDE), X, .090, .0560, .0498, m=28), rod((.478, *SIDE), X, .004, .0498, .013, m=28), rod((.568, *SIDE), X, .0115, .076, .0498, m=32), rod((FACE-.045, *SIDE), X, .008, .0498, .044, m=28)], "the spine's side socket and its junction box in one: the inner cable ends here; it goes in empty, so that the cable can be closed outside", "two spring wings behind the side plate", "the bench", way=[(0, 0, .2)], cut=[rod((FACE-.0085, *SIDE), X, .003, .0515, m=28), *[box(.488, .500, SIDE[0]-.012, SIDE[0]+.012, *sorted((SIDE[1]+s*.045, SIDE[1]+s*.06))) for s in (1, -1)]], mat="steel", apart=(.50, 0, 0))
shell = place(add("BP-723", "Plug shell", "blocks", [rod(O, X, .100, .060, .0498, m=28), rod((.100, 0, 0), X, .005, .057, m=28), rod((.036, 0, 0), X, .008, .0498, .044, m=28), rod((.065, .056, 0), Y, .030, .026, .0112, m=20), rod((.065, 0, .056), Z, .020, .013, .0065, m=16)], "elbow of a line's plug: the cable leaves sideways; the small outlet feeds the swivel motor's lead", "a locking ring over the socket", "the bench", way=[(0, 0, .2)],
    cut=[rod((.005, 0, 0), X, .003, .0515, m=28), rod((.065, .040, 0), Y, .03, .0125, m=16), rod((.065, 0, .040), Z, .03, .0065, m=12)], mat="ochre", made="aluminium"), F_SPINE, F_ENG)
OUT = kit.CONTACT[2]
block = place(add("BP-724", "Pin block", "blocks", [rod((.009, 0, 0), X, .026, .0495, m=28), *kit.contacts((-OUT, 0, 0), X, .0585, Y, Z)], "five pins and a flat key in one hard plastic disc; the same block in every plug here", "a spring ring in front of it", "a lip behind it, its close fit", way=[(-.10, 0, 0)], mat="copper", made="plastic and brass", ready="Sealed contact block, 99 mm: pins are moulded in", carry="pocket", apart=(-.14, 0, 0)), F_NOSE, B_SPINE, B_ENG)
place(add("BP-744", "Socket disc", "loom", [rod((.009, 0, 0), X, .026, .0495, m=28), rod((.0005, 0, 0), X, .0085, .042, m=28), rod((.035, 0, 0), X, .0165, .036, m=20)], "its raised face has five holes and a slot: the pins and key of a plug go in; the inner cable is closed on its back outside the spine, then it is pushed into the can", "a spring ring round its raised face", "a lip behind it, its close fit", way=[(-.10, 0, 0)], cut=kit.contacts((-.001, 0, 0), X, .0015+kit.CONTACT[3], Y, Z, kit.CONTACT[4]), mat="ochre", made="plastic and brass", ready="Sealed contact block, 99 mm: its contacts are moulded in", carry="pocket", apart=(-.14, 0, 0)), F_CAN)
ring = place(add("R-100", "Spring ring Ø100", "blocks", [rod((.0053, 0, 0), X, .0023, .0512, .043, m=28)], "keeps a pin block in its shell", "sprung into the shell's groove", "its spring", way=[(-.10, 0, 0)], mat="yellow", carry="pocket", apart=(-.21, 0, 0)), F_NOSE, F_SPINE, F_ENG)
place(add("R-100@can", "Spring ring Ø100", "loom", [rod((.0053, 0, 0), X, .0023, .0512, .043, m=28)], "keeps the socket disc in its can", "sprung into the can's groove", "its spring", way=[(-.10, 0, 0)], mat="yellow", carry="pocket", apart=(-.21, 0, 0)), F_CAN)      # the last thing in the spine's side: from outside

# ==== 2 carriers ====
at = lambda y0, n, r, r0=0, m=28: rod((.35, y0, 12.82), Y, n, r, r0, m=m)
YS = -1.600                                                             # the lock shoes' rear edge, home
tube = add("BP-725", "Carrier tube", "carrier", [at(-1.700, .500, .072, .060)], "slides through the spine's power tube with the plug in front", "slide rings outside, the nose shell's thread in front", "the bench", way=[(0, -.6, 0)], mat="dark", carry="two-hand", apart=(0, .06, 0))
tube.cut += [box(.329, .371, YS-.001, YS+.046, 12.70, 12.94)]+[at(y-.0005, .021, .09, .0665) for y in (-1.290, -1.660)]+[at(-1.6995, .003, .0615)]
add("BP-726", "Slide ring", "carrier", [at(-1.290, .020, .0793, .067)], "split plastic ring: the carrier glides on two of them", "sprung into a groove round the tube", "its spring", way=[(0, .20, 0)], at=[O, (0, -.370, 0)], mat="ivory", made="plastic", carry="pocket", apart=(-.0, .06, .30))
bush = add("BP-727", "Cam bearing", "carrier", [at(-1.550, .014, .0597, .0224)], "disc the cam shaft turns in, one at each end", "pressed into the carrier tube", "its tight fit", way=[(0, -.6, 0)], at=[O, (0, -.145, 0)], mat="brass", made="bronze", carry="pocket", apart=(0, -.22, 0))
bush.way = [(0, -.25, 0), O]
arc = [(.0795*math.sin(a), 12.82+.0795*math.cos(a)) for a in [i*.0838 for i in range(-3, 4)]]
arc = [(.35+x, z) for x, z in arc]
shoe = add("BP-729", "Lock shoe", "carrier", [prism([(.330, 12.8562), (.330, 12.88)]+arc+[(.370, 12.88), (.370, 12.8562)], "y", YS, YS+.045)], "pressed against the power tube, it holds the carrier fast", "the cam behind it, the window round it", "drops into its window", way=[(0, 0, .12)], around=(2, (.35, 0, 12.82), Y, 180), mat="copper", made="bronze", carry="pocket", apart=(0, 0, .16))
oval = [(.35+x, 12.82+z) for x, z in ((.010, .0355), (-.010, .0355), (-.029, .012), (-.029, -.012), (-.010, -.0355), (.010, -.0355), (.029, -.012), (.029, .012))]
cam = add("BP-728", "Cam shaft", "carrier", [at(-1.800, .270, .022, .0125, 24), prism(oval, "y", YS+.002, YS+.043)], "a quarter turn pushes both shoes out and clicks over the top; the cable runs through its middle", "turns in both cam bearings", "the front cam bearing", way=[(0, -.30, 0)], cut=[at(-1.9, .5, .0125, 0, 24)], mat="steel", apart=(0, -.52, 0))
grip = add("BP-730", "Twist grip", "carrier", [at(-1.795, .030, .050, .0222), rod((.302, -1.780, 12.82), (-1, 0, 0), .016, .010, m=12), rod((.398, -1.780, 12.82), X, .016, .010, m=12)], "what the hand pushes and twists, a forearm deep in the tube", "a screw into the cam shaft's flat", "its close fit on the shaft", way=[(0, -.2, 0)], mat="yellow", apart=(0, -.72, 0))
add("H-06025@grip", "Screw M6×25", "carrier", [rod((.35, -1.780, 12.8645), Z, .0045, .0045, m=12), rod((.35, -1.780, 12.8395), Z, .025, .003, m=10)], "locks the grip to the cam shaft, head sunk", "M6 thread in the grip", "its thread, turned in by hand", way=[(0, 0, .06)], mat="yellow", carry="pocket", tool="torque wrench", apart=(0, -.72, .12))
grip.cut += [rod((.35, -1.780, 12.835), Z, .035, .003), rod((.35, -1.780, 12.8645), Z, .02, .0052)]; cam.cut += [rod((.35, -1.780, 12.8393), Z, .01, .003)]

# ==== 3 side socket's wings ====
add("OR-120", "Round seal Ø120", "wings", [rod((.5655, *SIDE), X, .0025, .0745, .0665, m=32)], "keeps water out of the spine, and keeps the wings tight", "squeezed between flange and side plate", "its grip on the can", way=[(-.12, 0, 0)], mat="rubber", made="rubber", carry="pocket", apart=(.36, 0, 0))
WING = lambda *tip: [box(.489, .499, SIDE[0]-.010, SIDE[0]+.010, 13.4015, 13.4076), prism([(.499, 13.4061), (.499, 13.4076), *tip], "y", SIDE[0]-.010, SIDE[0]+.010)]      # foot and blade, 1.5 thick
wing = add("BP-731", "Spring wing", "wings", WING((.5510, 13.4240), (.5520, 13.4228)), "folds flat through the round hole, then springs out behind the side plate and holds the socket", "its foot clicks into a slot in the can", "its foot", way=[(0, 0, .05)], around=(2, (0, *SIDE), X, 180), mat="yellow", made="spring steel", carry="pocket", apart=(.50, 0, .10))

# ==== 4 inside the spine ====
CABLE = [(.35, -1.166, 12.82), (.35, -2.104, 12.82), (.405, -2.104, 12.840), (.434, -2.100, 12.876), (.464, -2.030, 12.940), (.488, -2.015, 13.06), (.500, -2.022, 13.20), (.500, -2.060, 13.27), (.495, -2.10, 13.33), (.500, *SIDE), (.528, *SIDE)]
add("BP-732", "Inner cable", "carrier", pipe(CABLE, .0105, m=10), "joins a carrier to its side can; it is pulled into the tube as the plug goes home", "clamped to its pin block at the bench, to the socket disc beside the spine: neither carrier nor socket would pass with the other end closed", "two clips", way=[], mat="rubber", made="copper wire in rubber", apart=(0, 0, 0))
CL = (.5015, 13.19)
add("BP-733", "Shelf clip", "loom", [box(.480, .523, -1.996, -1.950, 13.2005, 13.2045), box(.480, .523, -1.996, -1.950, 13.1755, 13.1795), box(.480, .523, -1.9995, -1.9715, 13.1795, 13.2005), box(.480, .4855, -2.040, -1.9995, 13.182, 13.198), box(.5145, .520, -2.040, -1.9995, 13.182, 13.198)], "holds the inner cable off the springs of the drop beam", "bites the spring shelf's edge", "its spring", way=[(0, -.05, 0)], mat="ochre", made="plastic", carry="pocket", apart=(.0, -.42, 0))
ca = lambda a, r: (.35+r*math.cos(math.radians(a)), 12.82+r*math.sin(math.radians(a)))
add("BP-734", "Tube clip", "loom", [prism([ca(a, .0865), ca(a, .0895), ca(a+15, .0895), ca(a+15, .0865)], "y", -2.050, -2.030) for a in range(-60, 105, 15)], "a spring clip round the power tube's end, under the cable's bend", "snaps round the tube", "its spring", way=[(0, -.05, 0)], mat="ochre", made="spring steel", carry="pocket", apart=(0, -.42, .0))
# port caps, built at the bench: a turned body round the tube's end, a bar across its open back, a rubber strip that grips the tube
CAPR, CAPY = .095, (-2.26, -2.00); slot = kit._put([box(.40, .47, -2.118, -1.99, 12.803, 12.837)], turned((.35, 0, 12.82), Y, -31.5))
add("BP-735", "Port cap", "caps", [at(CAPY[0], CAPY[1]-CAPY[0], CAPR, .0903, m=36), at(-2.130, .008, CAPR, m=36)], "a straight round end for the power port, where it comes out of the folded chin; the inner cable leaves through its slot", "a tight rubber fit on the power tube's end", "lies on the bench on its rim", way=[(0, -.30, 0)], cut=[at(-2.0761, .0062, .0926, .080), *slot, *[rod((.35-.12, -2.225, 12.82), X, .24, .0071, m=14)]], mat="dark", made="aluminium", apart=(0, -.36, 0))
add("BP-746", "Grip bar", "caps", [rod((.2565, -2.225, 12.82), X, .187, .007, m=14)], "sunk in the cap's back, for two fingers", "a tight fit through both sides of the rim", "its tight fit", way=[(.22, 0, 0)], mat="dark", tool="mallet", apart=(.26, -.36, 0))
add("BP-747", "Grip strip", "caps", [at(-2.076, .006, .0925, .0861, m=36)], "grips the power tube's end, so the cap stays on and still comes off by hand; open where the cable leaves", "pressed into the cap's groove", "its groove", way=[(0, .16, 0)], cut=slot, mat="rubber", made="rubber", carry="pocket", apart=(0, -.16, 0))

# ==== 5 coiled line ====
spot = lambda F, x, y, z=0: tuple(a+b for a, b in zip(kit._mv(F[0], (x, y, z)), F[1]))
HINGE = (2.45, -1.62, 0); BOOT = .175
def swing(d): return turned(HINGE, Z, d)
def move(T, p): return tuple(a+b for a, b in zip(kit._mv(T[0], p), T[1]))
RING = (-.70, -.79, -.36)                                             # middle of the line ring, booster axes; it hangs on the hook arm and turns with it
LA, H1, H2, E, SB, WB = .50, .40, .15, .22, .10, .15
def route(d=0, tilt=0, n=72):
    """The line's middle when the arm stands at d degrees and the engine is tipped back: two easy curves that meet in the line ring."""
    eng = lambda p: move(swing(d), move(turned(to_robot(O), bv(X), -tilt), p)); bez = lambda c, t: tuple(sum(w*p[j] for w, p in zip(((1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3), c)) for j in range(3))
    a, b, r = spot(F_SPINE, .065, BOOT), eng(spot(F_ENG, .065, BOOT)), move(swing(d), to_robot(RING)); u, v = kit._unit(sub(a, r)), kit._unit(sub(r, b)); w = kit._unit(tuple(p+q for p, q in zip(u, v))); w = kit._unit(along(w, kit._mv(swing(d)[0], bv(Y)), WB))
    one, two = (a, spot(F_SPINE, .065, BOOT+LA), along(r, w, -H1), r), (r, along(r, w, H2), eng(spot(F_ENG, .065+E, BOOT+SB)), b); m = n*2//3
    return [bez(one, i/m) for i in range(m)]+[bez(two, i/(n-m)) for i in range(n-m+1)]
length = lambda q: sum(math.dist(a, b) for a, b in zip(q, q[1:]))
COIL, CR, TURNS = .040, .0105, 44
def line_shape(path, turns=TURNS, m=6, step=12, room=0):
    """The wound cable as faces; for the checks it counts as a full hose of the coil's outside."""
    L = [0]
    for a, b in zip(path, path[1:]): L.append(L[-1]+math.dist(a, b))
    def on(s):
        i = max(0, min(len(path)-2, next((j for j, v in enumerate(L) if v > s), len(L)-1)-1)); t = (s-L[i])/(L[i+1]-L[i]); return tuple(p+(q-p)*t for p, q in zip(path[i], path[i+1])), kit._unit(sub(path[i], path[i+1]))
    pts, n = [], turns*step
    for k in range(n+1):
        p, d = on(.06+(L[-1]-.12)*k/n); e = kit._unit(kit._cross(d, (.3, .2, 1))); f = kit._cross(d, e); w = 2*math.pi*k/step; r = COIL*min(1, k/step*1.3, (n-k)/step*1.3); pts.append(tuple(p[i]+r*(math.cos(w)*e[i]+math.sin(w)*f[i]) for i in range(3)))
    pts = [on(0)[0], *pts, on(L[-1])[0]]; rings = []
    for i, p in enumerate(pts):
        d = kit._unit(sub(pts[max(0, i-1)], pts[min(len(pts)-1, i+1)])); _, e, f = kit._basis(d, (.31, .2, .93)); rings.append([tuple(p[j]+CR*(math.cos(2*math.pi*q/m)*e[j]+math.sin(2*math.pi*q/m)*f[j]) for j in range(3)) for q in range(m)])
    fs = [("soft", [a[q], a[(q+1) % m], b[(q+1) % m], b[q]]) for a, b in zip(rings, rings[1:]) for q in range(m)]; seg = list(zip(path, path[1:]))
    def depth(p):
        best = 9
        for a, b in seg:
            u = sub(a, b); w = sub(a, p); t = max(0, min(1, kit._dot(u, w)/kit._dot(u, u))); best = min(best, math.dist(p, along(a, u, t)))
        end = min(math.dist(p, path[0]), math.dist(p, path[-1])); return min(COIL, CR+end*.6)+CR*(end > .05)+room-best
    v = [q for r in rings for q in r]; return Shape([min(q[i] for q in v)-.01-room for i in range(3)], [max(q[i] for q in v)+.01+room for i in range(3)], depth, fs)
WAY = route()
add("BP-736", "Coiled line", "wind", [line_shape(WAY), *[rod(spot(F, .065, .066), kit._mv(F[0], Y), BOOT-.066+.002, CR, m=8) for F in (F_SPINE, F_ENG)]], "power to an engine; its coils open as the boosters swing apart and pull it short again, so it never hangs down", "its ends go through the boots into the plugs", "wound tight round the bench's bar, it keeps its shape", way=[(0, -.6, 0)], mat="dark", made="copper wire in rubber", carry="two-hand", apart=(0, -.55, 0))
# Bore the outlet seat only to Y .096. Its radius exceeds the tapered tip.
place(add("BP-737", "Strain relief", "ends", [rod((.065, .078, 0), Y, .095, .034, r2=.020, m=20)], "ribbed rubber sleeve: the cable bends here, not at its wires", "pushed over the plug's outlet and the cable", "its grip", way=[(0, .10, 0)], cut=[rod((.065, .07, 0), Y, .026, .0268, m=20), rod((.065, .09, 0), Y, .10, .0110, m=14)], mat="rubber", made="rubber", carry="pocket", apart=(0, .24, 0)), F_SPINE, F_ENG)
place(add("BP-738", "Locking ring", "ends", [rod((.002, 0, 0), X, .035, .069, .0605, m=12)], "turned by hand; its three ramps pull the plug onto the socket", "a quarter turn on the socket's rim", "loose on the shell, a wire keeps it there", way=[(-.12, 0, 0)], mat="yellow", made="aluminium", carry="pocket", apart=(-.30, 0, 0)), F_SPINE, F_ENG)
place(add("BP-739", "Blind cap", "ends", [rod((.065, 0, .0762), Z, .012, .015, m=6), rod((.065, 0, .058), Z, .0182, .0063, m=10)], "closes the small outlet of the plug at the engine, where no lead is needed", "M12 thread in the plug shell", "its thread", way=[(0, 0, .06)], mat="yellow", carry="pocket", tool="torque wrench", apart=(0, 0, .12)), F_ENG)

# ==== 6 swivel leads ====
LE = kit.to_robot((.805, .40, .10)); TOP = spot(F_SPINE, .065, 0, .076); sg = 1 if TOP[2] > SIDE[1] else -1
RUN = [(TOP[0], TOP[1], TOP[2]-.017), (TOP[0], TOP[1], 13.48), (.600, -2.02, 13.60), (.600, -1.90, 14.16), (.605, -1.716, 14.262), (.72, -1.682, 14.262), (1.04, -1.682, 14.262), (1.12, -1.655, 14.250), (2.20, -1.655, 14.098), (2.30, -1.65, 14.125), (2.45, -1.62, 14.185), (2.56, -1.70, 14.170), (2.62, -1.80, 14.175), (2.665, -1.89, 14.170), LE]
HOLD = 9                                                                # RUN from here on turns with the arm
add("BP-740", "Swivel lead", "lead", pipe(RUN, .0055, m=8), "power for the motor that tips the bells back; it crosses right over the hinge's middle, so it only twists", "leaves the plug's small outlet, ends in its own plug", "magnet clips", way=[], mat="rubber", made="copper wire in rubber", apart=(0, 0, .30))
def zt(x): return 14.24-.19*(x-1.05)/1.45 if x > 1.05 else 14.24
CLIPS = [(.70, -1.682), (1.20, -1.655), (1.65, -1.655), (2.08, -1.655)]
place(add("BP-741", "Magnet clip", "lead", [rod((0, 0, .0004), Z, .0085, .015, m=18), box(-.006, .006, -.0085, -.0062, .0089, .026), box(-.006, .006, .0062, .0085, .0089, .026)], "holds the lead on the frame's steel; no holes, so any of them can be moved", "a strong magnet in its foot", "its magnet", way=[(0, 0, .06)], mat="ochre", made="magnet in plastic", carry="pocket", ready="Sealed magnet, 30 mm", apart=(0, 0, .12)),
      *[(tuple(zip(kit._unit((1, 0, (zt(x+.01)-zt(x-.01))/.02)), Y, kit._unit((-(zt(x+.01)-zt(x-.01))/.02, 0, 1)))), (x, y, zt(x))) for x, y in CLIPS])
place(add("BP-742", "Lead plug", "lead", [rod((.800, .40, .10), X, .0985, .0155, m=16), rod((.8985, .40, .10), X, .0125, .008, m=14)], "plugs into the swivel drive's back", "clicks into the drive's plug", "its click", way=[(-.03, 0, 0)], cut=[rod((.79, .40, .10), X, .02, .0056, m=10)], mat="ochre", made="plastic and brass", carry="pocket", ready="Sealed connector, 111 mm", apart=(0, -.15, .30)), kit.BOOSTER[1])
P[-1].size = [.111, .031, .031]
place(add("BP-745", "Dust plug", "lead", [rod((.888, -.40, .10), X, .0115, .0155, m=16), rod((.8995, -.40, .10), X, .010, .0082, m=14)], "closes the drive's other plug, behind, where no lead goes", "pressed into the drive's plug, a tight rubber fit", "its grip", way=[(-.05, 0, 0)], mat="rubber", made="rubber", carry="pocket", apart=(0, -.15, .10)), kit.BOOSTER[1])

RP, RQ, RA = RING
place(add("BP-743", "Line ring", "lead", [rod((RP, RQ-.012, RA), Y, .024, .066, .0545, m=28), box(-.858, -.802, -.698, -.640, -.158, -.1505), kit.bar((-.812, -.690, -.156), (RP-.050, RQ, RA+.034), .014, .010)], "carries the coiled line round the armour's corner, so it can't rub or fall into the gap", "a strong magnet in its foot, under the hook arm", "its magnet", way=[(0, 0, -.10)], mat="ochre", made="magnet in a steel foot", apart=(0, 0, -.2)), kit.BOOSTER[1])

pages = [
    Page("blocks", "Pin blocks", "press and snap", "bench", "Snap the pin blocks into their shells first.", "Six discs with pins go into two kinds of shell. A ring clicks in front of each."),
    Page("carrier", "Plug carriers", "fit and twist", "bench", "Build both plug carriers first.", "Bearings, cam, two bronze shoes in their windows. The cable goes through the cam's middle onto the pin block, then the nose is screwed on. Twist the yellow grip: the shoes come out and click.", extra=10),
    Page("wings", "Side cans", "clip on", "bench", "Clip the wings onto both side cans first.", "Two springs stand out like ears; squeeze them and they fold flat.", waits=[]),
    Page("loom", "Wiring in the spine", "press into clips", "rig", "Clip the wiring into the spine first.", "Each carrier waits in its tube with a loop of cable hanging out behind. An empty can goes through the spine's side: click. Its cable comes out through it into your hand; the socket disc goes on its end, and both go back in behind a ring.", waits=["carrier", "wings"], extra=12),
    Page("wind", "Wind the lines", "wind", "bench", "Wind both coiled lines first.", "Turn the bar and straight cable becomes a coil, turn against turn. Pull it, let go: it jumps back.", waits=["blocks"], extra=50),
    Page("ends", "Plug ends", "screw on", "bench", "Fit the plugs to both coiled lines first.", "Rubber sleeve over the bend, locking ring over the shell, a blind cap on one end only."),
    Page("lead", "Swivel leads", "stick on", "rig", "Lay both swivel leads along the frame first.", "Magnets snap onto the upper beam. The lead goes straight over the hinge pin; swing the arm and it hardly moves. Its plug goes into the drive in front; a dust plug shuts the hole behind. A ring under the hook arm waits for the coil.", waits=["loom", "ends"], extra=8),
    Page("caps", "Port caps", "tap through", "bench", "Build both port caps first.", "A round cup with a bar across its open back, and a rubber strip that hides in a groove.", waits=[]),
    Page("home", "Power on", "push and twist", "robot", "Push both plugs into the chest and twist the grips.", "Arm deep in the spine you push, the loop behind you shrinks, the plug lands. A quarter turn, a click; then a port cap goes over each tube's end.", waits=["loom", "caps"], kind="move", extra=30),
    Page("plugin", "Plug in the engines", "plug and turn", "robot", "Plug a coiled line into each engine.", "Hook one end into the spine, walk back and the coil opens in your hand. Turn both rings. When the boosters shut, the coils close behind them.", waits=["home", "lead"], kind="move", extra=40),
]
fits = [("BP-724", "BP-722", "only its way in: drawn mated, but on the bench plug and socket lie apart; own check at rest"), ("BP-724", "BP-723", "the same"), ("BP-724", "BP-744", "the same: pins in holes"), ("BP-744", "BP-722", "the same"), ("BP-744", "BP-723", "the same"), ("BP-738", "BP-732", "the same"), ("OR-120", "BP-732", "only its way in: at the bench no cable is near the can; own check at rest"), *[("R-100@can", b, "only its way in: the line's plug comes last, on the robot; own check at rest") for b in ("BP-723", "BP-724", "BP-744", "BP-722")], *[("R-100", b, "the same") for b in ("BP-722", "BP-723", "BP-724", "BP-744")], ("BP-738", "OR-120", "the same"), ("BP-738", "BP-722", "the same"),
        ("BP-726", "BP-725", "the split ring springs open over the tube into its groove; own check at rest"), ("BP-728", "BP-727", "the rear bearing goes on after the cam; own check at rest"), ("BP-731", "BP-722", "the wing's foot sits in the can's slot"), ("BP-737", "BP-723", "rubber sleeve, a tight fit"), ("BP-737", "BP-736", "the cable goes through the sleeve"), ("BP-736", "BP-723", "the plug is pushed onto the cable's end, not the wound line into the plug; own check at rest"), ("BP-741", "BP-740", "the clip's two fingers grip the cable"), ("BP-742", "BP-740", "the lead ends in its plug"),
        ("BP-734", "BP-732", "the cable is pressed into the clip"), ("BP-733", "BP-732", "the cable is pressed into the clip"), ("BP-732", "BP-724", "the cable's wires end in the pin block"), ("BP-732", "BP-744", "and at the other end in the socket block"), ("BP-732", "BP-722", "the cable passes the can's back"), ("BP-747", "BP-735", "the strip is pressed small to pass the cap's edge, then springs into its groove"), ("BP-747", "BP-734", "only its way in: the cap is built at the bench, away from the clip; own check at rest and on the way"),
        ("BP-743", "BP-736", "the coil runs through the ring with 4 mm all round; it is threaded through, not pushed from below"), ("BP-740", "BP-723", "the lead goes into the plug's small outlet"), ("BP-740", "BP-737", "leaves beside the sleeve")]
kit.HANDED_ALSO |= {"BP-723", "BP-740"}                                          # the plug shell's two outlets and the lead's bends make a right and a left one
SUB = Sub("lines", "Power lines", (721, 749), (-2.90, 2.90, -3.45, -1.10, 12.70, 14.45), pages, P, fits=fits, view=(212, 22), units=1)
ONARM = {"BP-742", "BP-743"}                                                      # goes with the arm; BP-740 and BP-736 stretch, the plug at the engine moves with it
CARRIER = ("BP-721", "BP-725", "BP-726", "BP-727", "BP-728", "BP-729", "BP-730", "H-06025@grip")

# --- own checks --------------------------------------------------------------------------------------------------
class W(kit._Wall): pass
right = lambda q: q.lo[0]+q.hi[0] > 0
# What the bench built goes in as whole loads, right and left: the carrier from behind into its tube, the empty can and the plug from outside through and onto the side plate. The socket disc and its ring follow into the can with the cable's end, each on its own way. Wings lie flat on the can until they are through.
FLAT = Piece("BP-731", "Spring wing, held flat", "wings", WING((.5525, 13.4076), (.5525, 13.4061)), "", "", "", around=(2, (0, *SIDE), X, 180), mirror="x")
for q in FLAT.placed: q.stands_for = min(wing.placed, key=lambda w: math.dist(w.lo, q.lo))
def loads():
    out = []; low = lambda q: q.hi[2] < 13; out_ = lambda q: abs(q.lo[0]+q.hi[0])/2 > FACE
    for s in (1, -1):
        mine = [q for p in P for q in p.placed if right(q) == (s > 0) and max(abs(q.lo[0]), abs(q.hi[0])) < 1.05]; get = lambda *k: [q for q in mine if kit.short(q.key) in [kit.short(x) for x in k]]
        out += [("plug carrier", "loom", get(*CARRIER)+[q for q in get("BP-724", "R-100") if low(q)], [(0, -1.10, 0)]),
                ("side socket", "loom", get("BP-722", "OR-120")+[q for q in FLAT.placed if right(q) == (s > 0)], [(s*.25, 0, 0)]),
                ("plug at the spine", "plugin", get("BP-723", "BP-737", "BP-738")+[q for q in get("BP-724", "R-100") if out_(q)], [(s*.25, 0, 0)])]
    return out
SUB.loads = loads()
def plugs(chest=None):
    """All six plugs reach their sockets: the chest's (its shape in the README, or the real one if given), the spine's side can, the engine's rear socket."""
    import thrust
    n = kit.CONTACT; bad = []; count = 0; all_ = [q for p in P for q in p.placed]; rear = next(q for p in thrust.SUB.pieces if p.pn == "BP-224" for q in p.placed)
    for s in (1, -1):
        near = lambda pn, o: min((q for q in all_ if q.key == pn), key=lambda q: math.dist([(a+b)/2 for a, b in zip(q.lo, q.hi)], o))
        RS = kit.BOOSTER[s][0]; oc, os_, oe = (s*.35, NOSE, 12.82), (s*(FACE+.0005), *SIDE), to_robot((0, -.5715, -.18), s)
        sock = chest(s) if chest else Placed(Piece("CH-198", "chest's socket", "", [rod((s*.35, -1.12, 12.82), Y, .075, .0495)], "", "", "", cut=kit.contacts((s*.35, -1.121, 12.82), Y, .001+n[3], play=n[4])), O)
        for name, o, d, side, up, q in (("chest", oc, Y, X, Z, sock), ("spine's side", os_, (-s, 0, 0), Y, Z, near("BP-744", os_)), ("engine", oe, kit._mv(RS, Y), kit._mv(RS, X), kit._mv(RS, Z), rear.moved(kit.BOOSTER[s]))):
            r = kit.reaches(near("BP-724", o), q, o, d, side, up); count += 1; bad += [f"{'right' if s > 0 else 'left'} plug at the {name}: {x}" for x in r]
    print(f"  {count} plugs reach their sockets, five pins and a key 5 mm deep each: {'ok' if not bad else 'FAIL'}"); return bad
def own():
    import arms, beam, spine
    bad = []
    def sweep(name, mine, rest, moves=((kit.I3, O),), skip=()):
        hit = set()
        for i, T in enumerate(moves):
            for q in mine:
                g = q.moved(T) if hasattr(q, "piece") else q
                for w in rest:
                    if (q.key, w.key) in hit or (q.key, w.key) in skip: continue
                    v = kit.meet(g, w, budget=600)
                    if v: hit.add((q.key, w.key)); bad.append(f"{name}: {q.key} cuts {v*1000:.0f} mm into {w.key} {getattr(getattr(w, 'piece', None), 'name', '')} at step {i}")
        print(f"  {name}: {'ok' if not hit else 'FAIL'}"); return not hit
    every = [q for p in P for q in p.placed if right(q)]; get = lambda *k: [q for q in every if q.key in k]
    sp = [q for p in spine.SUB.pieces for q in p.placed if q.hi[0] > .1]; arm = [q for p in arms.SUB.pieces for q in p.placed if right(q)]
    car = get(*CARRIER)+[q for q in get("BP-724", "R-100") if q.hi[1] > -1.6 and q.hi[2] < 13]
    push = [(kit.I3, (0, -TRAVEL+.02*i, 0)) for i in range(21)]; loose = [q for q in car if q.key != "BP-729"]; shoes = [q for q in car if q.key == "BP-729"]
    sweep("carriers pushed 0.40 through the power tubes", loose, sp, push)
    for q in shoes: s = 1 if (q.lo[2]+q.hi[2])/2 > 12.82 else -1; sweep("a lock shoe, drawn in, on the same way", [q.moved((kit.I3, (0, 0, -s*.006)))], sp, push)
    f, b = max(q.hi[1] for q in car), min(q.lo[1] for q in car); tip = max(q.hi[1] for q in get("BP-721")); print(f"  plug's rim at Y {tip:.4f} when home, front of all at {f-TRAVEL:.4f} when parked; the back end parked at {b-TRAVEL:.3f}")
    if abs(tip+1.12) > .001 or f-TRAVEL > -1.51: bad.append("the carrier misses the chest's socket or stands out while parked")
    bad += plugs()
    camq, sh = get("BP-728")[0], shoes; T = lambda a: turned((.35, 0, 12.82), Y, a)
    out = [q.moved((kit.I3, (0, 0, (1 if q.lo[2] > 12.82 else -1)*-.006))) for q in sh]
    if any(kit.meet(camq.moved(T(90)), q) for q in out): bad.append("the cam doesn't let the shoes in")
    print("  lock: cam across, shoes 6 mm in; cam upright, shoes out on the tube, 0.5 mm of play taken up by the bronze")
    fixed = get("BP-722", "BP-744", "R-100@can", "OR-120", "BP-732", "BP-733", "BP-734", "BP-735", "BP-746", "BP-747", "BP-731")
    cap = get("BP-735", "BP-746", "BP-747"); sweep("a port cap pushed on from behind, past the hanging cable", cap, sp+get("BP-732", "BP-734"), [(kit.I3, (0, -.30+.01*i, 0)) for i in range(31)])
    sweep("wiring and side socket at rest in the spine", fixed, sp)
    hand = FACE+.15-CABLE[-1][0]; print(f"  inner cable: a parked carrier leaves {TRAVEL:.2f} of loop, {hand:.2f} bring its end 0.15 out of the can, where the socket disc is closed on it; its bare end is {2000*.0105:.0f} thick, the can's hole {2000*.013:.0f}")
    if hand > TRAVEL-.10: bad.append("the inner cable is too short to be closed outside the spine")
    for name, page, mine, way in SUB.loads:
        if right(mine[0]): sweep(f"{name}, {len(mine)} pieces as one, on its way in", [q for q in mine if q.key != "BP-729"], sp, [(kit.I3, tuple(o)) for o in (*kit._steps([*way, O]), O)])
    sets = {"BP-736": ("BP-723",), "BP-724": ("BP-721", "BP-722", "BP-723", "BP-724", "BP-744"), "BP-744": ("BP-722", "BP-723", "BP-738"), "BP-738": ("BP-732", "BP-722", "OR-120"), "R-100": ("BP-721", "BP-722", "BP-723", "BP-724", "BP-744"), "BP-726": ("BP-725",), "BP-728": ("BP-727",), "R-100@can": ("BP-722", "BP-744")}
    for a, bs in sets.items():
        for q in get(a): sweep(f"{q.piece.name} at rest", [q], [w for w in get(*bs) if w is not q])
    rooms = [W(box(.24, .46, -2.33, -1.95, 13.201, 14.86), "beam room"), W(box(0, .20, -2.35, -1.55, 13.15, 13.80), "worm box"), W(rod((.20, -1.62, 13.42), X, 2.2, .045), "cross shaft")]
    sweep("nothing in the rooms for beam and gears", fixed, rooms)
    # coiled line and leads
    ends = [q for q in get("BP-723", "BP-724", "R-100", "BP-737", "BP-738") if q.lo[0] > .5]; atS = [q for q in ends if q.hi[0] < 1 and q.lo[0] > .56]; atE = [q for q in ends if q.lo[0] > 1.2]+get("BP-739")
    spb = [q for q in sp if q.hi[2] > 13.05 and q.hi[0] < 1.05]
    sweep("plugs at the spine and leads against the frame", atS+get("BP-740", "BP-741"), sp); sweep("leads against the arm, shut", get("BP-740", "BP-742", "BP-743"), arm)
    hose = lambda path: W(line_shape(path, 2), "coiled line")
    solid = lambda n, sh, T: [Placed(Piece("BP-0", n, "", kit.on_booster(sh, 1), "", "", ""), O, key=n).moved(t) if t else None for t in T]
    arma = lambda: {"lower armour": arms.SKIN["lower armour"], "top armour": arms.SKIN["top armour"], "band": arms.SKIN["band"], "engine": arms.BODY["thrust frame"]}
    wheel = [W(rod((0, -2.78, 13.62), Y, .18, .335, m=32), "hand wheel")]
    back = [q for q in arm if q.key in ("BP-394", "BP-395", "BP-384", "H-20120@lap", "N-20", "BP-385", "BP-387", "D-16100", "BP-388")]; report = []; ok = True
    hookq = [q for q in arm if q.key in ("BP-395", "BP-396")]; beamq = [q for p in beam.SUB.pieces for q in p.placed if q.hi[0] > .5 and q.lo[1] < -2.5]; lifted = [q.moved((kit.I3, (0, 0, h))) for q in beamq for h in (0, .2, .4, .62)]; n0 = len(bad)
    for tilt in (0, 14):
        for d in ((0, 6, 12, 18, 24, 30, 36, 42, 48) if not tilt else (0,)):
            path = route(d, tilt); h = hose(path); report.append((d, tilt, length(path), math.dist(path[0], path[-1]), min(p[2] for p in path))); tp = turned(to_robot(O), bv(X), -tilt)
            skin = [Placed(Piece("BP-0", n, "", kit.on_booster(sh, 1), "", "", ""), O, key=n).moved(tp).moved(swing(d)) for n, sh in arma().items()]
            for w in skin+[q.moved(swing(d)) for q in back]+spb+wheel:
                v = kit.meet(h, w, budget=600)
                if v: bad.append(f"coiled line at {d} degrees, tipped {tilt}: {v*1000:.0f} mm into {w.key}")
            if d in (0, 48):
                wide = W(line_shape(path, 2, room=.03), "coiled line")
                for w in [q.moved(swing(d)) for q in hookq]+(lifted if d == 0 else []):
                    if kit.meet(wide, w, budget=600): bad.append(f"coiled line at {d} degrees, tipped {tilt}, is less than 30 mm from {w.key} {w.piece.name}")
    print(f"  coiled line, 0 to 48 degrees and tipped 14 when shut, against armour, arm, spine and wheel, and 30 mm clear of hook, beam (down to lifted) and its catch: {'ok' if len(bad) == n0 else 'FAIL'}")
    for d, t, L, D, z in report:
        if d in (0, 48): print(f"    {d} degrees, tipped {t}: {L:.2f} m along the line, sockets' boots {D:.2f} m apart, lowest at Z {z:.2f}")
    soc = to_robot((0, -.57, -.18)); a = (FACE, *SIDE); print(f"    socket to socket {math.dist(a, soc):.2f} m shut, {math.dist(a, move(swing(48), soc)):.2f} m open")
    s0, s1 = report[0][2], max(r[2] for r in report); pitch = (s0-.12)/TURNS; print(f"    {TURNS} turns, {pitch*1000:.0f} mm apart shut, {(s1-.12)/TURNS*1000:.0f} open; cable {TURNS*math.hypot(2*math.pi*COIL, pitch):.1f} m")
    if pitch < 2*CR: bad.append("the coil's turns don't fit when shut")
    gap = min(kit.to_robot((-.89, 0, a))[0] for a in (-.9, -.42)); print(f"    between spine and armour: plug and coil reach X {max(max(q.hi[0] for q in atS), max(p[0]+COIL+CR for p in WAY if p[1] > -2.40)):.3f}, armour starts at {gap:.3f}")
    arm_end = RUN[HOLD+2:]; f0 = RUN[HOLD-1]; m0 = RUN[HOLD+2]; ln = length(RUN[HOLD-1:HOLD+3]); far = max(math.dist(f0, move(swing(d), m0)) for d in range(0, 49, 4)); print(f"  swivel lead over the hinge: {ln*1000:.0f} mm of lead for at most {far*1000:.0f} mm")
    if far > ln: bad.append("the swivel lead is pulled tight over the hinge")
    tail = [Placed(Piece("BP-0", "lead's end", "", pipe(arm_end, .0055, m=8), "", "", ""), O, key="lead's end")]+get("BP-742")
    sweep("lead's end and plug swing with the arm", tail, [q for q in sp if q.hi[2] > 13.8 and q.hi[0] > 1.5], [swing(d) for d in range(0, 49, 6)])
    top_ = [Placed(Piece("BP-0", "top armour", "", kit.on_booster(arms.SKIN["top armour"]+arms.SKIN["band"]+arms.SKIN["lower armour"], 1), "", "", ""), O, key="top armour and band").moved(turned(to_robot(O), bv(X), -t_)) for t_ in (0, 5, 10, 14)]
    sweep("armour tips past lead and ring", get("BP-740", "BP-742", "BP-743"), top_)
    print(*(f"  FAIL {b}" for b in bad), sep="\n") if bad else None; return bad

DOT = {"BP-732": CABLE[5], "BP-740": RUN[7], "BP-734": (*ca(45, .088)[:1], -2.04, ca(45, .088)[1])}
def some(pns, keep=lambda q: True, extra=()):
    s = copy.copy(SUB); s.pieces = []
    for p in [p for p in P if p.pn in pns]+list(extra):
        q = copy.copy(p); q.placed = [copy.copy(c) for c in p.placed if keep(c)]; [setattr(c, "piece", q) for c in q.placed]
        if p.pn in DOT and not extra:                                    # a name's dot on the cable itself, not in the middle of its bend
            q.label, q.pn = False, "wire"+p.pn; s.pieces.append(Piece(p.pn, p.name, "", [kit.ball(DOT[p.pn], .003)], "", "", "", mat=p.mat, apart=p.apart))
        if q.placed: s.pieces.append(q)
    return s
def pictures():
    from PIL import Image
    import arms, spine
    t = lambda n: os.path.join(os.environ.get("SCRATCH") or __import__("tempfile").gettempdir(), n); size = (1800, 900)
    was = {p.pn: p.apart for p in P}
    AP = {"BP-721": (0, .30, 0), "BP-724": (.24, 0, 0), "R-100": (-.0, 0, 0), "BP-726": (0, .02, .26), "BP-725": O, "BP-727": (0, -.25, 0), "BP-728": (0, -.42, 0), "BP-729": (0, 0, .13), "BP-730": (0, -.60, 0), "H-06025@grip": (0, -.60, .10)}
    for p in P: p.apart = AP.get(p.pn, p.apart)
    one = lambda q: right(q); front = lambda q: right(q) and (q.key not in ("BP-724", "R-100") or q.hi[1] > -1.6)
    P2 = {"BP-724": (-.52, 0, 0), "R-100": (-.62, 0, 0)}
    for p in P: p.apart = P2.get(p.pn, p.apart)
    kit.draw(some([*CARRIER, "BP-724", "R-100"], front), t("a.png"), view=(118, 20), size=size, title="1  One plug carrier (front at the right; two alike)", fit=.64)
    for p in P: p.apart = {"BP-722": (.30, 0, 0), "BP-731": (.30, 0, .10), "OR-120": (.14, 0, 0), "BP-732": O, "BP-733": (0, -.22, .0), "BP-734": (0, -.22, 0), "BP-735": (0, -.36, 0), "BP-746": (.24, -.36, 0), "BP-747": (0, -.20, 0), "BP-744": (-.46, 0, 0), "R-100@can": (-.54, 0, 0)}.get(p.pn, O)
    kit.draw(some(["BP-722", "BP-731", "OR-120", "BP-732", "BP-733", "BP-734", "BP-735", "BP-746", "BP-747", "BP-744", "R-100@can"], one), t("b.png"), view=(212, 20), size=size, title="2  Wiring in the spine, right side, from behind", fit=.60)
    for p in P: p.apart = {"BP-736": (-.34, 0, -.10), "BP-737": (0, .15, 0), "BP-738": (-.14, 0, 0), "BP-724": (-.27, 0, 0), "R-100": (-.34, 0, 0), "BP-739": (0, 0, .10)}.get(p.pn, O)
    eng = lambda q: right(q) and (q.key not in ("BP-724", "R-100") or q.lo[0] > 1.2 or q.lo[0] > .575); line = lambda q: right(q) and not (q.key in ("BP-723", "BP-737", "BP-738", "BP-724", "R-100") and q.lo[0] < 1.2)
    kit.draw(some(["BP-736", "BP-723", "BP-737", "BP-738", "BP-724", "R-100", "BP-739"], line), t("c.png"), view=(222, 18), size=size, title="3  Coiled line with its plug at the engine; the plug at the spine is the same without the blind cap", fit=.62)
    for p in P: p.apart = {"BP-741": (0, 0, .12), "BP-742": (.16, 0, 0), "BP-745": (.16, 0, 0)}.get(p.pn, O)
    kit.draw(some(["BP-740", "BP-741", "BP-742", "BP-745", "BP-743"], one), t("d.png"), view=(205, 24), size=(1800, 700), title="4  Swivel lead, right side: spine at the left, over the hinge, to the drive", fit=.62)
    for p in P: p.apart = was[p.pn]
    im = Image.new("RGB", (1800, 3400)); y = 0
    for n in ("a.png", "b.png", "c.png", "d.png"): i = Image.open(t(n)); im.paste(i, (0, y)); y += i.height
    im.resize((1500, 2833), Image.LANCZOS).save(os.path.join(kit.HERE, "lines-apart.jpg"), quality=88)
    hide = ("BP-345", "BP-344", "BP-323", "BP-337", "BP-338", "BP-330"); back = [p for p in spine.SUB.pieces if p.pn.startswith("BP") and p.pn not in hide]; ar = [p for p in arms.SUB.pieces if p.pn.startswith("BP") and p.pn not in arms.FIXED]
    def skin(T):
        out = []
        for n, sh in (("lower armour", arms.SKIN["lower armour"]), ("engine", arms.BODY["thrust frame"])): q = Piece("BP-0-"+n, n, "", [*kit.on_booster(sh, 1), *(kit.on_booster(sh, -1))], "", "", "", mat="ivory" if n == "lower armour" else "frame"); out.append(q)
        return out
    all_ = [p.pn for p in P]; kit.draw(some(all_, extra=back+ar+skin(0)), t("e.png"), 0, names=False, view=(196, 12), size=(1800, 1050), title="Shut, from behind: the coils lie behind the armour's inner corners, held there by a ring under each hook arm (tops, beam and wheel left out)", fit=.92)
    s = some([q for q in all_ if q not in ("BP-736", "BP-740")], extra=back); new = []
    T = {1: swing(48), -1: turned((-2.45, -1.62, 0), Z, -48)}
    for p in some(["BP-723", "BP-724", "BP-737", "BP-738", "BP-739", "BP-742", "BP-743"], extra=ar+skin(0)).pieces:
        far = [c for c in p.placed if p.pn not in ("BP-723", "BP-724", "BP-737", "BP-738") or abs(c.lo[0]+c.hi[0]) > 2.6]; q = copy.copy(p)
        if p.pn.startswith("BP-0"):
            for sg_ in (1, -1): k = Piece(p.pn+str(sg_), p.name, "", p.add[:len(p.add)//2] if sg_ == 1 else p.add[len(p.add)//2:], "", "", "", mat=p.mat); k.placed = [k.placed[0].moved(T[sg_])]; k.placed[0].piece = k; new.append(k)
            continue
        q.placed = [c.moved(T[1 if right(c) else -1]) for c in far]; [setattr(c, "piece", q) for c in q.placed]; new.append(q)
    for p in s.pieces: p.placed = [c for c in p.placed if not (p.pn in ("BP-739", "BP-742", "BP-743") or (p.pn in ("BP-723", "BP-724", "BP-737", "BP-738") and abs(c.lo[0]+c.hi[0]) > 2.6))]
    o = Piece("BP-736", "Coiled line", "", [line_shape(route(48))], "", "", "", mirror="x", mat="dark"); s.pieces = [p for p in s.pieces if p.placed]+[q for q in new if q.placed]+[o]
    kit.draw(s, t("f.png"), 0, names=False, view=(196, 12), size=(1800, 950), title="Open, 48 degrees: the coils have stretched", fit=.92)
    im = Image.new("RGB", (1800, 2000)); im.paste(Image.open(t("e.png")), (0, 0)); im.paste(Image.open(t("f.png")), (0, 1050)); im.save(os.path.join(kit.HERE, "lines-together.jpg"), quality=86)
if __name__ == "__main__":
    if "pictures" in sys.argv: pictures(); sys.exit()
    turn = kit._turn(); bad = own()+kit.check(SUB); kit.table(SUB)
    if "draw" in sys.argv: pictures()
    print("All checks pass." if not bad else f"{len(bad)} FAILED"); sys.exit(bool(bad))
