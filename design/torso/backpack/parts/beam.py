#!/usr/bin/env python3
"""The drop beam that locks both boosters shut: box beam, two catches worked by the grab bars, two carriages on guide rods, springs and over-centre struts. Page: beam.md. Run: see kit.py; `numbers` prints the hand calculation."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, gears
from kit import box, prism, rod, hexa, Page, Sub, turned
from gears import X, Y, Z, neg, flip, both

P = gears.Kitbag(); add, screws = P.add, P.screws
LIFT, SEAT, RX, RY = .62, 14.265, .35, -2.04                          # lift; hook seat; guide rods

# ==== 1 springs in the spine ====
foot = add("BP-481", "Guide foot", "springs", [rod((RX, RY, 13.200), Z, .006, .055, m=28), rod((RX, RY, 13.206), Z, .012, .055, .0505, m=28)], "a dish that keeps the spring's foot in line", "held down by the spring, round the guide rod", "lies on the spring shelf", way=[(0, -.45, .22), (0, 0, .22)], cut=[rod((RX, RY, 13.19), Z, .03, .021)], mirror="x", mat="dark", carry="pocket")
stop = add("BP-482", "Guide stop tube", "springs", [rod((RX, RY, 13.206), Z, .774, .032, .0245, m=24)], "takes the falling beam's blow and keeps the spring straight", "stands round the guide rod", "stands in the dish", way=[(0, -.45, .22), (0, 0, .22)], mirror="x", mat="steel")
buf = add("BP-483", "Guide buffer", "springs", [rod((RX, RY, 13.980), Z, .048, .033, .021, m=24), rod((RX, RY, 13.962), Z, .018, .0245, .021, m=24)], "rubber: squeezed 8 mm while the beam sits, so it lands softly", "its neck pressed into the stop tube", "its tight neck", way=[(0, -.45, .22), (0, 0, .22)], mirror="x", mat="rubber", made="rubber", carry="pocket")
def coil(r, w, z0, z1, n, seg=14):                                    # drawn as a coil, checked as a sleeve
    s = rod((RX, RY, z0), Z, z1-z0, r+w/2, r-w/2, m=20); f = []; at = lambda i, q, z: (RX+q*math.cos(2*math.pi*i/seg), RY+q*math.sin(2*math.pi*i/seg), z0+(z1-z0-w)*i/seg/n+z)
    for i in range(int(n*seg)): f += [[at(i, a, b), at(i, c, d), at(i+1, c, d), at(i+1, a, b)] for (a, b), (c, d) in (((r-w/2, 0), (r+w/2, 0)), ((r+w/2, 0), (r+w/2, w)), ((r+w/2, w), (r-w/2, w)), ((r-w/2, w), (r-w/2, 0)))]
    s.faces = f; return s
spring = add("BP-484", "Lift spring", "springs", [coil(.044, .009, 13.206, 14.020, 24)], "carries the beam: together both carry all its weight at half height", "caught between dish and carriage", "a wire loop holds it short until the carriage is on", way=[(0, -.45, .22), (0, 0, .22)], mirror="x", mat="ochre", made="spring steel", carry="two-hand")

# ==== 2 carriages and rods ====
car = add("BP-485", "Carriage", "rods", [rod((RX, RY, 14.020), Z, .180, .040, m=28), box(.302, .440, -2.170, -2.060, 14.050, 14.180), box(.290, .302, -2.275, -2.050, 14.110, 14.180)], "slides on a guide rod and carries one neck of the beam", "two bronze bushes on the guide rod", "one hand on the spring, until the rod drops through both its bushes", way=[(0, -.45, 0)],
    cut=[rod((RX, RY, 14.01), Z, .20, .025, m=28), box(.300, .392, -2.171, -2.150, 14.096, 14.124), rod((.28, -2.255, 14.150), X, .03, .006)], mirror="x", mat="green", carry="two-hand")
add("BP-486", "Carriage bush", "rods", [rod((RX, RY, 14.030), Z, .050, .025, .020, m=28)], "bronze, slides on the guide rod", "pressed into the carriage, one from each end", "its tight fit", way=[(0, 0, .30)], at=[(0, 0, 0), (0, 0, .118)], mirror="x", mat="brass", made="bronze", carry="pocket", tool="mallet")
add("BP-487", "Guide rod", "rods", [rod((RX, RY, 13.150), Z, 1.722, .020, m=24)], "keeps the beam level for the whole 0.62 m", "its foot in the rod cup, its head in the roof, the service lid over it", "its own weight", way=[(0, 0, 1.76)], mirror="x", mat="steel", carry="two-hand")

# ==== 3 over-centre struts ====
PV, AT = (-1.985, 14.460), (-2.255, 14.150)                           # strut's pin in the web's window; its pin on the carriage (beam down)
brk = add("BP-488", "Strut guide bracket", "struts", [box(.230, .240, -2.10, -1.955, 14.40, 14.52), box(.212, .230, -2.05, -1.981, 14.425, 14.495), box(.240, .244, -2.00, -1.970, 14.445, 14.475)], "gives the strut a fixed point in the web's window", "clamped to the web by a plate and two screws; no new hole", "its block sits against the window's front edge", way=[(0, -.30, 0)], mirror="x", mat="green", cut=[rod((.20, *PV), X, .06, .006)])
brk.way = [(.05, -.35, 0), (.05, 0, 0), (0, 0, 0)]
plate = add("BP-489", "Strut guide clamp", "struts", [box(.198, .210, -2.10, -1.955, 14.40, 14.52)], "grips the web from the inside", "two screws into the bracket", "one hand", way=[(-.05, -.35, 0), (-.05, 0, 0)], mirror="x", mat="dark", carry="pocket", cut=[rod((.19, *PV), X, .03, .009)])
screws("grip", "struts", [(.198, -2.032, z) for z in (14.445, 14.475)], X, 8, .04, "pulls clamp and bracket onto the web", [plate, brk], way=[(-.06, 0, 0)])
DY, DZ = PV[0]-AT[0], PV[1]-AT[1]; SL = math.hypot(DY, DZ); SD = (0, DY/SL, DZ/SL); on = lambda t: (.265, AT[0]+SD[1]*t, AT[1]+SD[2]*t)
def eye(p, r=.019): return rod((.2475, p[1], p[2]), X, .035, r, .006, m=20)
strut_way = [(0, -.45, 0)]
cup = add("BP-490", "Strut cup", "struts", [eye(on(0)), rod(on(.017), SD, .010, .021, m=20), rod(on(.027), SD, .200, .0125, .0085, m=16)], "lower half of a strut", "a pin on the carriage", "one hand", way=strut_way, mirror="x", mat="dark")
srod = add("BP-491", "Strut rod", "struts", [eye(on(SL)), rod(on(SL-.027), SD, .010, .021, m=20), rod(on(SL-.230), SD, .210, .0080, m=16)], "slides in the cup as the strut shortens", "a pin in the bracket", "slides in the cup", way=strut_way, mirror="x", mat="steel")
def coil2():
    L = SL-.054; s = rod(on(.027), SD, L, .0205, .0150, m=16); d, e, f = kit._basis(SD); q = []; at = lambda i, r, t: tuple(o+r*(math.cos(2*math.pi*i/10)*e[k]+math.sin(2*math.pi*i/10)*f[k])+t*d[k] for k, o in enumerate(on(.027+(L-.0045)*i/220)))
    for i in range(220): q += [[at(i, a, b), at(i, c, h), at(i+1, c, h), at(i+1, a, b)] for (a, b), (c, h) in (((.0205, 0), (.0205, .0045)), ((.0150, 0), (.0205, 0)))]
    s.faces = q; return s
add("BP-492", "Strut spring", "struts", [coil2()], "pushes the strut long: down below half way, up above it", "caught between both eyes' collars", "round the cup", way=strut_way, mirror="x", mat="ochre", made="spring steel", carry="pocket")
add("D-12045@low", "Pin 12×45", "struts", [rod((.243, *AT), X, .057, .006, m=14)], "joins a strut to the carriage", "pressed into the carriage, loose in the strut", "its close fit", way=[(0, 0, 0)], mirror="x", mat="steel", carry="pocket")
P[-1].add = [rod((.257, *AT), X, .045, .006, m=14)]; P[-1].way = [(-.02, 0, 0), (0, 0, 0)]; P[-1].tool = "mallet"
add("D-12045@high", "Pin 12×45", "struts", [rod((.238, *PV), X, .045, .006, m=14)], "joins a strut to its bracket", "pressed into the bracket, loose in the strut", "its tight fit", way=[(-.03, 0, 0)], mirror="x", mat="steel", carry="pocket", tool="mallet")

# ==== 4..8 the beam, on the bench: middle Y -2.78, Z 14.20 ====
YF, YB, ZB, ZT = -2.58, -2.98, 13.97, 14.43
front = add("BP-493", "Front plate", "box", [box(-.78, .78, YF-.008, YF, ZB+.006, ZT-.006)], "front of the box beam; the necks bolt to it", "screws into the four diaphragms", "the bench", way=[(0, .12, 0)], carry="two-hand")
dia = add("BP-494", "Diaphragm", "box", [box(.594, .602, YB+.008, YF-.008, ZB+.006, ZT-.006)], "keeps the box square; the pull rod runs through its hole", "a screw from the front plate and one from the rear plate", "stands on the front plate", way=[(0, -.20, 0)], at=[(0, 0, 0), (-.435, 0, 0)], mirror="x", mat="dark")
dia.cut = [rod((.58, -2.930, 14.2375), X, .04, .0105), box(.58, .62, -2.9405, -2.9195, 14.2375, 14.44), rod((.58, -2.78, 14.10), X, .04, .070), rod((.58, -2.78, 14.33), X, .04, .045)]
skin = add("BP-495-B", "Bottom plate", "box", [box(-.78, .78, YB, YF, ZB, ZB+.006)], "bottom of the box beam", "screws up into the diaphragms' edges", "stands under the box", way=[(0, 0, -.10)], mat="frame", carry="two-hand")
FX = (.598, .163)
screws("front", "box", [(x, YF, 14.02) for x in FX], neg(Y), 8, .02, "holds a diaphragm", [front]); dia.cut.append(rod((.598, YF-.03, 14.02), Y, .05, .004))
screws("bottom", "box", [(x, -2.70, ZB) for x in FX], Z, 8, .02, "holds the bottom plate", [skin]); dia.cut += [rod((.598, -2.70, ZB), Z, .03, .004), rod((.598, -2.70, ZT-.03), Z, .04, .004)]

rear = add("BP-496", "Rear plate", "works", [box(-.78, .78, YB, YB+.008, ZB+.006, ZT-.006)], "back of the beam; carries both bell cranks and lets the grab bars slide", "screws into the diaphragms", "lies on the bench, inside up", way=[(0, -.14, 0)], carry="two-hand", cut=both(*[box(x-.0165, x+.0165, -2.99, -2.96, 14.172, 14.236) for x in (.20, .42)]))
screws("rear", "works", [(x, YB, 14.02) for x in FX], Y, 8, .02, "holds the rear plate to a diaphragm", [rear]); dia.cut.append(rod((.598, YB-.01, 14.02), Y, .05, .004))
CP, CR = (.330, 14.1875), .05                                         # crank's pivot; its upright arm
slide = add("BP-502", "Lift slide", "works", [box(.176, .444, -2.971, -2.964, 14.170, 14.205), box(.358, .392, -2.964, -2.918, 14.155, 14.165), box(.358, .392, -2.971, -2.964, 14.155, 14.172)], "goes up with the grab bar and pushes the bell crank's arm", "two long screws into the grab bar", "one hand inside the plate", way=[(0, .06, 0)], mirror="x", mat="steel", cut=[rod((x, -2.99, 14.1875), Y, .03, .005) for x in (.20, .42)])
bar = add("BP-503", "Grab bar", "works", [rod((.160, -3.06, 14.20), X, .280, .030, m=20)], "both hands lift here; the first 30 mm draw the catch, then the beam comes", "two screws from inside the beam", "one hand", way=[(0, -.12, 0)], mirror="x", mat="ochre", made="steel, ochre rubber skin", cut=[rod((x, -3.10, 14.1875), Y, .08, .005) for x in (.20, .42)])
add("BP-504", "Slide sleeve", "works", [rod((.20, -3.030, 14.1875), Y, .059, .014, .005, m=16)], "runs in the rear plate's slot and keeps the bar 80 mm off", "gripped by its long screw", "the screw through it", way=[(0, -.08, 0)], at=[(0, 0, 0), (.22, 0, 0)], mirror="x", mat="brass", made="bronze", carry="pocket")
add("H-10100@bar", "Screw M10×100", "works", [rod((.20, -2.964, 14.1875), Y, .0075, .0075, m=12), rod((.20, -2.964, 14.1875), neg(Y), .100, .005, m=12)], "ties slide, sleeve and grab bar together", "M10 thread in the bar", "its thread, turned in by hand", way=[(0, .12, 0)], at=[(0, 0, 0), (.22, 0, 0)], mirror="x", mat="yellow", carry="pocket", tool="torque wrench")
b0 = P[-3]; P.remove(b0); P.insert(-1, b0)
crank = add("BP-500", "Bell crank", "works", [rod((CP[0], -2.9365, CP[1]), Y, .013, .016, m=20), box(CP[0], CP[0]+.045, -2.9365, -2.9235, CP[1]-.007, CP[1]+.007), rod((CP[0]+.045, -2.9365, CP[1]-.012), Y, .013, .010, m=16), box(CP[0]-.008, CP[0]+.008, -2.9365, -2.9235, CP[1], CP[1]+CR), rod((CP[0], -2.9365, CP[1]+CR), Y, .013, .011, m=16)], "turns the slide's lift into a pull along the beam", "turns on its shoulder pin", "its pin", way=[(0, .10, 0)], mirror="x", mat="steel", cut=[rod((CP[0], -2.95, CP[1]), Y, .05, .006), rod((CP[0], -2.95, CP[1]+CR), Y, .05, .004)])
piv = add("BP-501", "Crank pin", "works", [rod((CP[0], -2.9225, CP[1]), Y, .006, .012, m=16), rod((CP[0], -2.9625, CP[1]), Y, .040, .006, m=16), rod((CP[0], -2.9715, CP[1]), Y, .009, .005, m=12), rod((CP[0], -2.9625, CP[1]), Y, .025, .011, .006, m=16)], "smooth shoulder the bell crank turns on", "M10 thread in the rear plate", "its thread, turned in by hand", way=[(0, .10, 0)], mirror="x", mat="yellow", carry="pocket", tool="torque wrench")
rear.cut += both(rod((CP[0], -2.99, CP[1]), Y, .03, .005)); slide.cut.append(box(.300, .356, -2.98, -2.95, 14.160, 14.230))
P.remove(piv); P.insert(P.index(crank), piv)
piv.add = [rod((CP[0], -2.9625, CP[1]), Y, .040, .006, m=16), rod((CP[0], -2.9715, CP[1]), Y, .009, .005, m=12), rod((CP[0], -2.9625, CP[1]), Y, .025, .011, m=16)]; piv.cut = []

# ends: a tongue that lies in the hook, and the catch in its slot
TX = (.780, .860, .970); CV = (.838, 14.350)                          # catch pivot
end = add("BP-497", "End tongue", "ends", [box(TX[0], TX[1], -2.93, -2.63, 14.03, 14.37), box(TX[1], TX[2], -2.94, -2.62, 14.280, 14.420), box(.700, .780, -2.91, -2.65, 14.334, 14.364)], "lies in the arm's hook and holds the booster shut", "a tenon in the box, two screws through the top plate", "its tenon", way=[(.16, 0, 0)], mirror="x", mat="steel", carry="two-hand",
    cut=[box(.770, .905, -2.8, -2.76, 14.0, 14.43), box(.69, .79, -2.8, -2.76, 14.0, 14.43), rod((CV[0], -2.85, CV[1]), Y, .14, .008), box(.775, .800, -2.945, -2.755, 14.215, 14.260)])
add("BP-498", "Tongue pad", "ends", [box(.892, .968, -2.935, -2.815, SEAT, 14.280)], "bronze: slides into the hook and wears instead of the tongue", "one sunk screw from below", "one hand", way=[(0, 0, -.08)], at=[(0, 0, 0), (0, .190, 0)], mirror="x", mat="brass", made="bronze", carry="pocket", cut=[rod((.93, -2.875, 14.26), Z, .03, .004), rod((.93, -2.875, 14.26), Z, .0115, .007)])
pads = P[-1]; pads.placed = [kit.Placed(pads, (0, 0, 0)), kit.Placed(pads, (0, .190, 0)), *[kit.Placed(pads, (0, d, 0), ((-1, 0, 0), (0, 1, 0), (0, 0, 1))) for d in (0, .190)]]
screws("pad", "ends", [(.93, y, 14.2715) for y in (-2.875, -2.685)], Z, 8, .02, "holds a pad, head sunk", [end], way=[(0, 0, -.03)]); end.cut += [rod((.93, y, 14.27), Z, .03, .004) for y in (-2.875, -2.685)]
RZ = CP[1]+CR                                                         # the pull rod's height, 14.2375
catch = add("BP-499", "Catch", "ends", [box(.826, .850, -2.786, -2.774, 14.120, 14.362), prism([(.850, 14.183), (.924, 14.183), (.924, 14.168), (.862, 14.106), (.840, 14.106), (.840, 14.183)], "y", -2.796, -2.764)], "its slanted nose rides over the hook's edge and snaps under the seat", "swings on a pin in the end tongue", "its pin", way=[(0, 0, -.40)], mirror="x", mat="yellow", cut=[rod((CV[0], -2.80, CV[1]), Y, .05, .006), rod((CV[0], -2.80, RZ), Y, .05, .005)])
add("D-12150", "Pin 12×150", "ends", [rod((CV[0], -2.855, CV[1]), Y, .150, .006, m=14)], "axle of the catch", "pressed into the end tongue, loose in the catch", "its tight fit", way=[(0, -.20, 0)], mirror="x", mat="steel", carry="pocket"); end.cut += [box(.788, .852, y0, y1, 14.045, 14.325) for y0, y1 in ((-2.918, -2.875), (-2.735, -2.642))]+[box(.872, .980, y0, y1, 14.300, 14.408) for y0, y1 in ((-2.925, -2.812), (-2.748, -2.635))]+[rod((CV[0], -2.77, RZ), Y, .20, .008)]; end.cut[2] = rod((CV[0], -2.95, CV[1]), Y, .35, .006)

# pull rods: catch at one end, crank at the other; the rod lies at Y -2.93 and its yoke reaches the catch
RYY = -2.930
yoke = add("BP-506", "Rod yoke", "rodsin", [box(.722, .742, -2.944, -2.750, RZ-.011, RZ+.011), box(.742, .846, -2.762, -2.754, RZ-.009, RZ+.009)], "brings the pull across to the catch in the middle of the tongue", "M12 thread and a lock nut on the pull rod", "its thread", way=[(-.10, 0, 0)], mirror="x", mat="green", cut=[rod((.70, RYY, RZ), X, .06, .006), rod((CV[0], -2.77, RZ), Y, .03, .005)])
end.cut += [box(.69, .86, -2.765, -2.745, 14.215, 14.260)]
prod = add("BP-505", "Pull rod", "rodsin", [rod((.340, RYY, RZ), X, .420, .006, m=14), rod((CP[0], -2.9225, RZ), Y, .006, .011, m=16), box(CP[0], .352, -2.9225, -2.9165, RZ-.007, RZ+.007)], "draws the catch when the grab bar goes up", "a pin in the bell crank, a thread in the yoke", "lies in the diaphragm's slot", way=[(0, 0, .25)], mirror="x", mat="steel", cut=[rod((CP[0], -2.95, RZ), Y, .05, .004)])
add("N-12", "Nut M12", "rodsin", [hexa((.708, RYY, RZ), X, .010, .018)], "locks the yoke, so both catches draw together", "M12 thread on the pull rod", "its thread", way=[(0, .10, 0)], cut=[rod((.70, RYY, RZ), X, .03, .006)], mirror="x", mat="yellow", carry="pocket")
add("BP-507", "Spring collar", "rodsin", [rod((.690, RYY, RZ), X, .010, .015, .006, m=20)], "the return spring pushes on it", "a cross pin", "its close fit", way=[(0, .10, 0)], mirror="x", mat="dark", carry="pocket", cut=[rod((.695, RYY, RZ-.02), Z, .04, .002)])
add("D-04028", "Pin 4×28", "rodsin", [rod((.695, RYY, RZ-.014), Z, .028, .002, m=8)], "holds the collar on the pull rod", "pressed through both", "its tight fit", way=[(0, 0, .08)], mirror="x", mat="yellow", carry="pocket", tool="mallet"); prod.cut.append(rod((.695, RYY, RZ-.02), Z, .04, .002))
add("BP-508", "Return spring", "rodsin", [rod((.602, RYY, RZ), X, .088, .012, .0085, m=16)], "pushes the catch out and the grab bar down again", "caught between diaphragm and collar", "round the pull rod", way=[(0, .10, 0)], mirror="x", mat="ochre", made="spring steel", carry="pocket")
add("D-10032@catch", "Pin 10×32", "rodsin", [rod((CV[0], -2.7855, RZ), Y, .032, .005, m=12)], "joins yoke and catch", "pressed into the yoke, loose in the catch", "its tight fit", way=[(0, .10, 0)], mirror="x", mat="steel", carry="pocket")
add("D-08025@crank", "Dowel 8×25", "rodsin", [rod((CP[0], -2.938, RZ), Y, .025, .004, m=12)], "joins pull rod and bell crank", "pressed into the pull rod's eye, loose in the crank", "its tight fit", way=[(0, .10, 0)], mirror="x", mat="steel", carry="pocket")

top = add("BP-495-T", "Top plate", "lid", [box(-.78, .78, YB, YF, ZT-.006, ZT)], "shuts the box over cranks and rods", "screws into the diaphragms and both tenons", "lies on the box", way=[(0, 0, .10)], carry="two-hand")
screws("top", "lid", [(x, -2.70, ZT) for x in FX], neg(Z), 8, .02, "holds the top plate", [top])
screws("tenon", "lid", [(.740, -2.70, ZT)], neg(Z), 8, .09, "holds an end tongue's tenon", [end, top])
NX = (.310, .380)
neck = add("BP-509", "Neck", "necks", [box(.250, .410, YF, -2.560, 14.100, 14.340), box(*NX, -2.560, -2.330, 14.160, 14.280), box(*NX, -2.330, -2.190, 14.020, 14.280), box(.305, .455, -2.190, -2.170, 14.050, 14.180), box(.305, .388, -2.170, -2.152, 14.098, 14.122)], "carries the beam through the rear cover's slot to a carriage", "four screws in the beam; a tongue in the carriage and two screws", "one screw", way=[], mirror="x", mat="green", carry="two-hand")
neck.cut += [box(.320, .370, -2.520, -2.202, 14.170, 14.270), box(.320, .370, -2.318, -2.202, 14.030, 14.200), box(.300, .360, -2.590, -2.520, 14.150, 14.290)]   # a hollow forging
screws("neck", "necks", [(x, -2.560, z) for x in (.268, .392) for z in (14.125, 14.315)], neg(Y), 10, .025, "holds a neck to the beam", [neck, front])
screws("carriage", "hang", [(.420, -2.190, z) for z in (14.075, 14.155)], Y, 10, .04, "locks a neck to its carriage", [neck, car], way=[(0, -.10, 0)])

pages = [
    Page("springs", "Springs", "stand up", "rig", "Stand both lift springs on their shelves first.", "a dish, a tube, a rubber ring, and an ochre spring down over them, tied short", []),
    Page("rods", "Carriages and guide rods", "drop in", "rig", "Drop both guide rods in through the roof first.", "swing the service lid aside; a rod as tall as you slides down through carriage, spring and shelf. Pull the wire loops off and both carriages rise", extra=14),
    Page("struts", "Over-centre struts", "pin", "rig", "Pin both struts to their carriages first.", "push a carriage up with your hand: it fights you until half way, then jumps up by itself", extra=15),
    Page("box", "Box beam", "bolts", "bench", "Screw the diaphragms to the front plate first.", "an open box as wide as your arms can reach", []),
    Page("works", "Grab bars and cranks", "slide in", "bench", "Fit the grab bars and the bell cranks first.", "lift a grab bar: its slide pushes a crank round inside", extra=6),
    Page("ends", "Tongues and catches", "hang", "bench", "Push both end tongues into the beam first.", "a yellow catch swings in the slot of each tongue"),
    Page("rodsin", "Pull rods", "thread", "bench", "Join both pull rods to their catches first.", "turn the yoke until the catch stands right, lock it; lift the bar and both ends move", extra=12),
    Page("lid", "Close the box", "press on", "bench", "Shut the beam with its top plate first.", "one plate hides the works; only bars and catches show"),
    Page("necks", "Necks", "bolts", "bench", "Bolt both necks to the beam first.", "two green arms stand out in front"),
    Page("hang", "Hang the beam", "crane", "rig", "Hang the beam on its two carriages first.", "it comes in from behind; two tongues slip into the carriages and four screws lock them", ["struts", "necks"], extra=55),
    Page("test", "First drop", "heave", "rig", "Lift the beam and drop it once first.", "the catches draw, it is heavy, then light, then it stays up. Pull it past half way: boom, snap, snap. Lift it again and leave it up for the rear cover", kind="test", extra=40),
]
NECKWAY = (0, .14, 0)                                                 # on the bench there is no carriage in front of it: checked in own()
goes = "joined on the bench; they go in as one"
fits = [("BP-484", "BP-482", "tube and rubber stand in the tied spring; they go in as one"), ("BP-484", "BP-483", "tube and rubber stand in the tied spring; they go in as one"), ("BP-483", "BP-485", "rubber squeezed 8 mm when the beam is down"), ("BP-483", "BP-482", "neck pressed in"), ("BP-505", "BP-506", "thread"), ("BP-505", "N-12", "thread"), ("BP-505", "BP-507", goes), ("BP-505", "BP-508", goes), ("BP-508", "BP-507", "spring under load"), ("BP-484", "BP-485", "spring under load"), ("BP-508", "BP-494", "spring under load"),
        ("BP-490", "BP-491", "slides in it"), ("BP-492", "BP-490", "round it, under load"), ("BP-492", "BP-491", "round it, under load"), ("D-04028", "BP-507", "pressed"), ("D-04028", "BP-505", "pressed")]
MOVING_NOT = {"BP-481", "BP-482", "BP-483", "BP-484", "BP-487", "BP-488", "BP-489", "H-08040@grip", "BP-490", "BP-491", "BP-492", "D-12045@high"}      # what stays in the spine (springs and struts change length; own check)
rides = {p.pn for p in P}-MOVING_NOT
SUB = Sub("beam", "Drop beam", (481, 509), (-1.00, 1.00, -3.0905, -1.95, 13.149, 14.901), pages, P, fits=fits, view=(205, 24), units=1, moves=[("beam goes up", rides, lambda t: (0, 0, LIFT*t), {"BP-484", "BP-490", "BP-491", "BP-492"})])
off = lambda pn, *v: setattr(next(p for p in P if p.pn == pn), "apart", v)
for pn, v in {"BP-481": (.10, 0, -.16), "BP-482": (.62, 0, -.10), "BP-483": (.62, 0, .02), "BP-484": (.10, 0, .02), "BP-485": (.34, 0, -.10), "BP-486": (.34, 0, .06), "BP-487": (1.02, 0, -.35), "BP-488": (.72, 0, -.72), "BP-489": (.62, 0, -.72), "H-08040@grip": (.52, 0, -.72), "BP-490": (1.24, 0, -.45), "BP-491": (1.36, 0, -.32), "BP-492": (1.24, 0, -.10), "D-12045@low": (1.20, 0, -.62), "D-12045@high": (1.30, 0, -.20),
              "BP-493": (0, 0, 1.62), "BP-494": (0, 0, .95), "BP-495-B": (0, 0, 1.12), "BP-495-T": (0, 0, 1.36), "H-08020@front": (0, .06, 1.62), "H-08020@bottom": (0, 0, 1.00), "BP-496": (0, 0, .42), "H-08020@rear": (0, -.10, .42), "BP-502": (-.45, -.20, -.25), "BP-503": (-.45, -.60, -.40), "BP-504": (-.45, -.40, -.30), "H-10100@bar": (-.45, 0, -.20), "BP-500": (-.75, 0, .05), "BP-501": (-.90, 0, .05),
              "BP-497": (.35, 0, .55), "BP-498": (.35, 0, .42), "H-08020@pad": (.35, 0, .34), "BP-499": (.55, 0, .10), "D-12150": (.62, 0, .55), "BP-506": (.50, -.30, .28), "BP-505": (.25, 0, .74), "N-12": (.29, 0, .74), "BP-507": (.36, 0, .74), "D-04028": (.36, 0, .82), "BP-508": (.24, 0, .98), "D-10032@catch": (.62, -.30, .28), "D-08025@crank": (.42, 0, 1.06),
              "BP-509": (-.30, 0, -.02), "H-10025@neck": (-.30, .10, -.02), "H-10040@carriage": (-.02, -.10, -.02), "H-08020@top": (0, 0, 1.48), "H-08090@tenon": (.12, 0, 1.52)}.items():
    if any(p.pn == pn for p in P): off(pn, *v)
    else: print("no such piece:", pn)
for p in P:                                                          # the long plates to the left, so nothing hides behind them
    if p.pn in ("BP-493", "BP-494", "BP-495-B", "BP-495-T", "BP-496", "H-08020@front", "H-08020@bottom", "H-08020@top", "H-08020@rear"): a = p.apart; p.apart = (0, a[1], a[2]*(1.12 if p.pn != "BP-496" else 1)+(.35 if p.pn not in ("BP-496", "H-08020@rear") else .46))

# ==== this beam's own checks ====
def hook(s=1): return [kit._Wall(flip(s, g), "the arm's hook") for g in (box(.89, 1.00, -2.98, -2.58, 14.19, 14.2645), box(.89, 1.02, -3.02, -2.97, 14.19, 14.48), box(.89, 1.02, -2.60, -2.55, 14.19, 14.48))]     # arm()'s outline
def own():
    import spine
    bad = gears.past_spine(SUB); every = [q for p in P for q in p.placed]; beam_up = [q for q in every if q.key in rides]
    inside = [q for p in spine.SUB.pieces if p.page != "cover" and p.pn != "BP-358" for q in p.placed]; cover = [q for p in spine.SUB.pieces if p.page == "cover" for q in p.placed]
    hangs = [q for q in beam_up if q.piece.page in ("box", "works", "ends", "rodsin", "lid", "necks")]
    for o in kit._steps([(0, -.6, 0), (0, 0, 0)]):                    # the finished beam comes in from behind
        for q in hangs:
            for b in inside+[q for q in every if q not in hangs and q.piece.page != "hang"]:
                if kit.meet(q, b, o, 250) and (q.key, b.key) != ("BP-509", "H-10040@carriage"): bad.append(f"hanging: {q.key} meets {b.key} at {[round(v, 2) for v in o]}")
    wheel = [q for p in gears.P for q in p.placed]
    for o in kit._steps([NECKWAY, (0, 0, 0)]):
        for q in gears.get(SUB, "BP-509"):
            bad += [f"a neck meets {b.key} on the bench" for b in hangs if b.key != "BP-509" and b.key[:5] != "H-100" and kit.meet(q, b, o)]
    for i in range(32):
        o = (0, 0, LIFT*i/31)
        for q in beam_up:
            for b in inside+cover+wheel:
                if kit.meet(q, b, o, 250): bad.append(f"{q.key} meets {b.key} {b.piece.name} {o[2]:.2f} up")
        for q in beam_up:
            if q.key == "BP-499": continue
            for w in hook(1)+hook(-1):
                if kit.meet(q, w, o, 400): bad.append(f"{q.key} meets a hook {o[2]:.2f} up")
        a = (AT[0], AT[1]+o[2]); L = math.dist(a, PV)                 # strut as it swings and shortens
        if L < .266 or L-.230 > .227-.030: bad.append(f"strut is {L:.3f} long at {o[2]:.2f}")
        d = (0, (PV[0]-a[0])/L, (PV[1]-a[1])/L); s = kit._Wall(rod((.265, *a), d, L, .0205), "a strut"); s2 = kit._Wall(rod((.265, a[0], a[1]), d, .001, .0205), "x")
        for q in [q for q in every if q.key not in ("BP-490", "BP-491", "BP-492", "D-12045@low", "D-12045@high", "BP-488") and q.lo[0] > 0]+[q for q in inside+wheel if q.hi[0] > 0]:
            if kit.meet(q, s, o if q.key in rides else (0, 0, 0), 500): bad.append(f"a strut meets {q.key} {o[2]:.2f} up")
    for q in every:
        for b in wheel:
            if kit.meet(q, b): bad.append(f"{q.key} meets the drive's {b.key}")
    # the catch: which angle clears the hook on the way down, and is it caught at rest?
    c = gears.get(SUB, "BP-499")[0]; seat = hook(1)[0]; e = gears.get(SUB, "BP-497")[0]; need = 0
    def swing(a, o=0): return c.moved(turned((CV[0], 0, CV[1]), Y, a, (0, 0, o)))
    for i in range(60):
        o = .20*i/59; a = 0
        while kit.meet(swing(a, o), seat, budget=800) and a < 20: a += .5
        need = max(need, a)
    global OPENS; OPENS = need
    if not 4 < need < 12.4: bad.append(f"the catch must swing {need} degrees to pass the seat")
    if kit.meet(swing(0), seat): bad.append("the catch cuts into the seat at rest")
    if not kit.meet(swing(0, .012), seat): bad.append("the catch doesn't hold the beam down")
    lift = lambda a: CR*math.sin(math.radians(a))
    pulled = math.degrees(math.asin(CR*math.sin(math.radians(BARLIFT))/(CV[1]-RZ)))
    if pulled < need+.5: bad.append(f"a full lift of the bar swings the catch only {pulled:.1f} of {need} degrees")
    for a in (0, 3, 6, 9, 12):
        for b in [e]+[q for q in every if q.key in ("BP-498", "BP-495-B", "BP-495-T", "BP-493", "BP-496")]:
            if kit.meet(swing(a), b): bad.append(f"the catch meets {b.key} at {a} degrees")
    bad = list(dict.fromkeys(bad)); print(*(f"  FAIL own {b}" for b in bad), sep="\n") if bad else print(f"  Own checks pass: 0.62 up clear of spine, cover, drive and hooks; tongues in both hooks; the catch swings {need:.1f} degrees to pass the seat, the bar gives {pulled:.1f}, and it holds at rest."); return bad
BARLIFT = 34                                                          # degrees the bell crank turns over the bar's 25 to 30 mm

def numbers():
    W = sum(kit.weight(p)*len(p.placed) for p in P if p.pn in rides)*9.81; F0 = W/2; k = F0/1.20; ks = 4000; print(f"what rides up weighs {W/9.81:.0f} kg = {W:.0f} N; each lift spring {F0:.0f} N at half height, {k:.0f} N/m, {1.131+1.20:.2f} m long when free; 9 mm wire, {79e9*.009**4/(8*.088**3*k):.0f} coils, {8*(F0+.31*k)*.088/(math.pi*.009**3)*1.15/1e6:.0f} MPa when down")
    Fe = (.31*2*k+110)/2/(.31/math.hypot(.27, .31)); Lm, Le = .27, math.hypot(.27, .31); f = lambda z: Fe+ks*(Le-math.hypot(.27, z)); print(f"strut spring {f(0):.0f} N at half way, {Fe:.0f} N at both ends, {ks} N/m, 5 mm wire, {79e9*.005**4/(8*.036**3*ks):.0f} coils, {8*f(0)*.036/(math.pi*.005**3)*1.2/1e6:.0f} MPa")
    for h in (0, .10, .155, .25, .31, .37, .465, .52, .62):
        z = h-.31; s = 2*(F0-k*z); t = 2*f(z)*z/math.hypot(.27, z); print(f"  {h:.3f} up: springs {s:5.0f} N, struts {t:+5.0f} N, weight {-W:.0f}: hands must {'lift' if s+t-W < 0 else 'hold down'} {abs(s+t-W):.0f} N")
    E = sum(-(2*(F0-k*z)+2*f(z)*z/math.hypot(.27, z)-W)*.001 for z in [-.31+.001*i for i in range(311)]); print(f"falls from half way with {E:.0f} J, lands at {math.sqrt(2*E/(W/9.81)):.1f} m/s; over 15 mm of rubber {E/.015/2*2/1000:.0f} kN in all")

def pictures():
    from PIL import Image
    here = kit.HERE; a, b, c = [os.path.join(here, f"beam-{n}.tmp.jpg") for n in "abc"]
    kit.draw(gears.only(SUB, lambda q: q.hi[0] > .13 or q.lo[0] < -.7 and q.hi[0] > .5), os.path.join(here, "beam-apart.jpg"), size=(1900, 1500), fit=.66, title="Drop beam, apart. The left half is the same and not shown; counts are of what you see")
    kit.draw(SUB, a, 0, names=False, size=(1500, 660), title="Drop beam, down, from behind", fit=.6, extra=gears.pale(lambda q: q.piece.page in ("webs", "ribs") and q.key in ("BP-329", "BP-336"), 0))
    hide = {"BP-495-T", "BP-496", "H-08020@rear", "H-08020@top"}
    kit.draw(gears.only(SUB, lambda q: q.lo[0] > .1 and q.key not in hide), b, 0, only={p.pn for p in P if p.page in ("works", "ends", "rodsin")}, names={"BP-499", "BP-500", "BP-502", "BP-503", "BP-505", "BP-506", "BP-508", "BP-497"}, size=(800, 700), title="Bar, crank, pull rod, catch", view=(200, 25), fit=.38)
    kit.draw(gears.only(SUB, lambda q: q.lo[0] > .19), c, 0, only={p.pn for p in P if p.page in ("springs", "rods", "struts")}, names={"BP-484", "BP-485", "BP-487", "BP-488", "BP-490", "BP-491", "BP-492", "BP-481"}, size=(700, 700), title="Carriage, spring and strut", view=(232, 14), fit=.5)
    im = Image.new("RGB", (1500, 1360), kit.PAPER)
    for f, at in ((a, (0, 0)), (b, (0, 660)), (c, (800, 660))): im.paste(Image.open(f), at); os.remove(f)
    im.save(os.path.join(here, "beam-together.jpg"), quality=88)
if __name__ == "__main__":
    if "numbers" in sys.argv: numbers(); sys.exit()
    turn = kit._turn(); bad = kit.check(SUB); kit.table(SUB); bad += own()
    if "draw" in sys.argv: pictures()
    print("All checks pass." if not bad else f"{len(bad)} faults"); sys.exit(bool(bad))
