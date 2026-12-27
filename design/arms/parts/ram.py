"""Twin double-acting elbow cylinders. Run with draw for the list and diagrams.
Machine stations run down the shaft from the fixed pin. P and moving() use arm coordinates.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Page, Piece, Sub, rod
from motor import Kitbag, X, Y, Z, O, cyl, pol

LOW, HIGH = 1.180, 1.904
PORTS = ((.218, 1.89), (.300, 1.97))
P = Kitbag()
add = P.add
UP, DOWN = [(0, 0, -.18)], [(0, 0, .18)]
SLIDE = [(0, 0, .99)]
SIDE = [(-.16, 0, 0)]
BUSH = rod((-.040, 0, 0), X, .080, .046, .0302)
EYE = rod((-.040, 0, 0), X, .080, .074, .046)
HOLE = rod((-.045, 0, 0), X, .090, .046)
FAR = (0, 0, LOW)
TIES = [pol(.114, a+22.5) for a in range(0, 360, 45)]
SEAL = dict(made="oil resistant rubber", mat="rubber")
PRESS = dict(tool="mallet", made="sintered bronze", mat="brass")

# Draw a bare rod in the bench V blocks. Piston threads onto its short end.
add("AR-301", "Piston rod", "rod",
    [cyl(.206, .234, .018), cyl(.234, 1.042, .033), cyl(1.042, 1.086, .018)],
    "carries thrust out past the gland", "M36 ends", "bench V blocks",
    way=[(0, .21, 0)], cut=[rod((-.04, 0, 1.064), X, .08, .005)],
    made="chrome plated steel", mat="steel", carry="two-hand", apart=(0, .18, 0))
add("AR-302", "Piston", "rod",
    [cyl(.202, .234, .067), cyl(.202, .205, .074), cyl(.211, .213, .074),
     cyl(.223, .225, .074), cyl(.231, .234, .074)],
    "divides the two oil chambers", "M36 locking thread against rod shoulder", "first turns of thread",
    way=UP, cut=[cyl(.206, .236, .018)], mat="dark", tool="torque wrench", apart=(0, .18, -.17))
for a, tag in [(.225, "rod"), (.205, "cap")]:
    add("AR-303@"+tag, "Wear band", "bands", [cyl(a, a+.006, .0749, .067)],
        "keeps piston metal off the bore", "split band around outer groove", "spring tension",
        way=UP, made="plastic composite", mat="ivory", apart=(0, .18, a*5-1.115))
add("AR-304", "Piston seal", "bands", [cyl(.213, .223, .075, .067)],
    "stops transfer between chambers", "centre groove", "elastic grip", way=UP, apart=(0, .18, -.037), **SEAL)

# Split band at the far end first. Stretch the centre seal before fitting the near band.
P[-1], P[-2] = P[-2], P[-1]
FITS = [(p.pn, "AR-302", "open split band or stretch lip over 74 mm land into groove")
        for p in P if p.page == "bands"]

# Wall drillings end in recessed galleries in the end plates. No external long pipe.
def gallery(start, stop):
    return cyl(start, stop, .005, c=(-.085, 0))
def cross(z, x, stop, radius):
    return rod((x, 0, z), X, stop-x, radius)
portholes = [s for z, _ in PORTS for s in (cross(z, -.14, -.105, .012), cross(z, -.106, -.083, .005))]
add("AR-305", "Honed barrel", "tube",
    [cyl(.190, .970, .103, .075)]+[cross(z, -.130, -.097, .022) for z, _ in PORTS],
    "guides the piston and takes oil to both ends", "trapped by eight tie rods",
    "bench hoist in two slings", way=SLIDE, carry="crane", tool="hoist", mat="dark",
    cut=portholes+[gallery(.188, .219), gallery(.299, .972)], apart=(0, -.22, 0))

for page, end, way in (("head", .188, UP), ("nose", .970, DOWN)):
    add("AR-306@"+page, "Face gasket", page, [cyl(end, end+.002, .103, .092)],
        "keeps the end gallery sealed", "compressed between barrel and end plate",
        "oil tack on the ground face", way=way if page=="head" else SLIDE,
        apart=(0, -.22, way[0][2]*.4), made="rubber coated steel", mat="rubber")
    if page == "head":
        add("AR-307", "Cylinder head", page, [EYE, cyl(.050, .160, .039), cyl(.160, .188, .130)],
            "anchors the cylinder to the upper pin", "eight M16 sockets for tie rods",
            "bench clamp under eye", way=UP,
            cut=[HOLE, cyl(.182, .19, .091)]+[cyl(.163, .19, .008, c=p[:2]) for p in TIES],
            carry="two-hand", mat="frame", apart=(0, -.22, -.19))
        add("AR-308@head", "Pin bush", "pivot", [BUSH], "lets the head turn on the fixed pin",
            "press fit in eye", "interference fit", way=SIDE, apart=(-.18, -.22, -.19), **PRESS)
    else:
        add("AR-309", "Gland", page, [cyl(.972, 1.000, .130, .0335)],
            "supports the sliding rod", "clamped by eight nuts", "bench V blocks",
            way=SLIDE, cut=[cyl(.970, .977, .091), cyl(.976, 1.002, .042), cyl(.994, 1.002, .048)]
                           +[cyl(.970, 1.002, .0086, c=p[:2]) for p in TIES],
            carry="two-hand", apart=(0, -.22, .17))
        # Insert the pack from the rod end and trap it with a threaded retainer.
        for pn, name, z, end, r, job, way, mat in (
                (311, "Rod seal", .977, .985, .042, "holds return pressure", SLIDE, SEAL),
                (310, "Rod bush", .985, .994, .042, "centres the shaft", SLIDE, PRESS),
                (312, "Dust lip", 1.000, 1.006, .040, "scrapes the rod clean", DOWN, SEAL)):
            if pn == 312:
                add("AR-315", "Packing nut", "retainer", [cyl(.994, 1.006, .048, .034)],
                    "backs the gland pack", "threaded gland bore", "first turns",
                    cut=[cyl(1.000, 1.010, .040)], way=DOWN, tool="torque wrench",
                    mat="ochre", apart=(0, -.22, .345))
            add("AR-"+str(pn), name, "lip" if pn==312 else "packing", [cyl(z, end, r, .0331 if pn==310 else .033)],
                job, "pressed into packing nut" if pn==312 else "pressed into gland counterbore", "snug rim", way=way,
                apart=(0, -.22, {310:.295,311:.246,312:.398}[pn]), **mat)

add("AR-313", "Tie rod", "studs", [cyl(.164, 1.019, .008)],
    "joins the head to the gland", "M16 both ends", "first thread in head",
    way=SLIDE, at=TIES, mat="steel", apart=(0, -.53, 0))
add("W-16", "M16 washer", "washers", [cyl(1, 1.003, .015, .0083)],
    "spreads nut load over gland", "under M16 nut", "stud through centre", way=DOWN, at=TIES,
    carry="pocket", mat="steel", apart=(0, -.53, .080))
add("N-16", "M16 nut", "nuts", [cyl(1.003, 1.016, .0135, .0083, m=6)],
    "pulls both end faces tight", "M16 thread", "started by hand", way=DOWN, at=TIES,
    carry="pocket", mat="yellow", tool="torque wrench", apart=(0, -.53, .13))
add("AR-314", "Rod eye", "eye", [EYE, cyl(-.138, -.050, .039)],
    "pushes and pulls the elbow link", "M36 socket and cross pin", "first threads",
    cut=[HOLE, cyl(-.14, -.092, .018), cross(-.116, -.04, .04, .005)],
    way=DOWN, at=[FAR], apart=(0, .18, .14))
add("D-10076", "Lock pin", "lock", [cross(1.064, -.038, .038, .005)],
    "stops the eye unscrewing", "press fit across stem", "first tap", way=SIDE,
    tool="mallet", mat="steel", carry="pocket", apart=(-.15, .18, .14))
add("AR-308@eye", "Pin bush", "lock", [BUSH], "turns on link pin", "press fit in eye",
    "first tap", way=SIDE, at=[FAR], apart=(-.18, .18, .14), **PRESS)
ROD = {p.pn for p in P if p.page in ("rod", "bands", "eye", "lock")}

def seat(side, bend):
    a = math.radians(bend/2)
    t = .89 + .27*math.cos(a) + .88*math.sin(a)
    f = .64 + .27*math.sin(a) - .88*math.cos(a)
    length = math.hypot(t, f)
    z = (0, f/length, -t/length)
    x = (side, 0, 0)
    return tuple(zip(x, kit._cross(z, x), z)), (side*.320, -.440, -1.860), length-LOW

def place(q, side, bend):
    R, root, stroke = seat(side, bend)
    offset = kit._mv(R, (0, 0, stroke)) if q.key in ROD else O
    return q.moved((R, tuple(a+b for a, b in zip(root, offset))))

LOCAL = [q for p in P for q in p.placed]
for p in P:
    p.placed = [place(q, 1, 0) for q in p.placed]

def hoses(side, bend, i):
    """Two slack loops behind the bone. Vary the rear fold to keep the cut length."""
    z, t = PORTS[i]
    R, root, _ = seat(side, bend)
    _, y, h = kit._mv(R, (0, 0, z))
    f, u = root[1]+y, root[2]+h
    def path(back):
        lane = (.088, .137)[i]
        pts = [(.145, -.428, -t), (.145, -.51, -t), (lane, -.56, -t),
               (lane, back, -t-.035), (lane, back, u+.045), (lane, -.54, u),
               (.133, min(f-.035, -.405), u), (.135, f, u), (.162, f, u)]
        return [(side*x, y, z) for x,y,z in pts]
    lo, hi = -.85, -.56
    for _ in range(22):
        m = (lo+hi)/2
        pts = path(m)
        length = sum(map(math.dist, pts, pts[1:]))
        target = (.664, .574)[i]
        if length < target:
            hi = m
        else:
            lo = m
    assert abs(length-target) < 1e-5, (bend, i, length)
    return pts

def plumbing(side, bend):
    R, root, _ = seat(side, bend)
    for i, (station, t) in enumerate(PORTS):
        tap = tuple(a+b for a,b in zip(root, kit._mv(R, (-.130, 0, station))))
        for tag, at, axis in (("barrel", tap, (side,0,0)), ("bone", (side*.145,-.400,-t), Y)):
            end = tuple(a-.04*b for a,b in zip(at, axis))
            way = tuple(-.08*b for b in axis)
            yield Piece(f"AR-316@{tag}{i}", "Quick coupling", "ports",
                [rod(at, axis, .024, .012, .005), rod(end, axis, .040, .021, .005)],
                "connects one oil hose", "M24 port and spring latch", "first turns",
                cut=[rod(end, axis, .012, .0112)], way=[way], mat="ochre", tool="torque wrench", ready="sealed ball lock and check valve",
                apart=(-side*.33, -.03, 0) if tag=="bone" else (-side*.28, 0, 0))
        yield Piece(f"AR-{317+i}", ("Head hose", "Gland hose")[i], "hoses",
            kit.pipe(hoses(side, bend, i), .011),
            ("feeds the head chamber", "feeds the gland chamber")[i],
            "push both moulded ends into spring sockets", "one hand then first socket",
            mat="rubber", made="braided rubber", way=[],
            apart=(-side*.46,-.22,0))

P.extend(sorted(plumbing(1, 0), key=lambda p: p.page=="hoses"))
def moving(angle):
    """Both cylinders in arm coordinates. The elbow supplies both pin pairs."""
    return [q for side in (1,-1) for q in
            [*[place(g, side, angle) for g in LOCAL],
             *[p.placed[0] for p in plumbing(side, angle)]]]

def page(key, name, control, tell, see, where="bench"):
    return Page(key, name, control, where, tell, see)

pages = [
    page("rod", "Piston and rod", "wind on", "Tighten the piston.", "Piston seats against shoulder"),
    page("bands", "Wear bands", "wrap", "Fit both bands and the seal.", "Black centre lip between pale bands"),
    page("tube", "Cylinder barrel", "slide", "Slide the barrel over the piston.", "Piston glides in the bore"),
    Page("glide", "Open bore", "pull", "bench", "Pull the rod through the barrel.",
         "Wear bands disappear into bore", kind="test", extra=12),
    page("head", "Cylinder head", "clamp", "Seat the cylinder head.", "Fixed eye across the barrel"),
    page("pivot", "Fixed eye", "press", "Press in the head bush.", "Bronze flush on both sides"),
    page("nose", "Gland", "slide", "Seat the gland.", "Rod emerges from the end plate"),
    page("packing", "Rod seal", "press", "Fit the seal and bush.", "Guide behind the black lip"),
    page("retainer", "Packing nut", "thread", "Tighten the packing nut.", "Ring traps the bush"),
    page("lip", "Dust lip", "push", "Fit the dust lip.", "Black edge closes on the rod"),
    page("studs", "Tie rods", "screw in", "Thread in the tie rods.", "Eight tips above the gland"),
    page("washers", "Nut seats", "drop on", "Fit the washers.", "Eight flat seats"),
    page("nuts", "End clamp", "torque", "Tighten the tie nuts.", "Three millimetres of thread showing"),
    page("eye", "Rod eye", "wind on", "Thread on the rod eye.", "Both eyes line up"),
    page("lock", "Eye lock", "tap", "Fit the cross pin and bush.", "Rod moves with the eye"),
    page("ports", "Oil ports", "thread", "Fit the oil couplings.", "Two on each face", "mast"),
    Page("lift", "Ram sling", "hoist", "mast", "Lift the ram into the forks.",
         "Both eyes align with the fork holes", kind="carry", extra=55),
    page("hoses", "Oil loops", "plug", "Connect both hoses.", "Two loops behind the bone", "mast"),
]
initial = seat(1, 0)[2]
SUB = Sub("ram", "Elbow ram", (301,329), (-.01,.48,-.925,-.1,-3.14,-1.74),
          pages, P, fits=FITS, units=2, view=(-46, 16),
          moves=[("Stroke", ROD, lambda u: (0,0,(HIGH-LOW)*u-initial))])

def more():
    """Check assembled cylinders against the elbow and keep the pin checks independent of kit tolerances."""
    import elbow
    kit._turn()
    errors = {}
    def check(a, b, when, shift=O):
        pair = a.key, b.key
        if pair not in errors and kit.meet(a,b,shift,budget=120):
            errors[pair] = when

    base = moving(0)
    fixed = [q for q in elbow.moving(0) if q.piece.page not in ("upper","lower")]
    # Block sockets thread on before the ram arrives from the rear.
    fixed.extend(q for q in base if q.key.startswith("AR-316@bone"))
    for ram in base:
        if ram.key.startswith("AR-316@bone"):
            for step in kit._steps(ram.piece.way):
                for g in fixed:
                    if g is not ram:
                        check(ram,g,"block socket",step)
        elif ram.piece.page != "hoses":
            for i in range(1,31):
                for g in fixed:
                    check(ram, g, "rear entry", (0,-i*.01,0))

    for pin in (q for q in elbow.moving(0) if q.piece.page in ("upper","lower")):
        for step in kit._steps([pin.turn(v) for v in pin.piece.way]):
            for ram in base:
                if ram.piece.page != "hoses":
                    check(pin, ram, "pin entry", step)

    # Seat the two flexible ends separately from the exposed side of each socket.
    for side in (-1,1):
        for i in (0,1):
            path = hoses(side, 0, i)
            for a,b,d in ((path[0],path[1],Y),(path[-1],path[-2],(side,0,0))):
                tip = kit._Wall(rod(a, tuple(v-u for u,v in zip(a,b)), .022, .011), "hose tip")
                for mm in (12,8,4,0):
                    for part in fixed+base:
                        if part.piece.page != "hoses":
                            check(tip, part, "hose entry", tuple(-mm*.001*v for v in d))

    spans = []
    for angle in range(0,141,5):
        arms = moving(angle)
        spans.append(seat(1,angle)[2]+LOW)
        assert LOW <= spans[-1] <= HIGH
        neighbours = elbow.moving(angle)
        for q in arms:
            for g in neighbours:
                check(q, g, angle)
            if q.piece.page == "hoses":
                for g in arms:
                    if g is not q:
                        check(q, g, angle)
        # Pin axis, bush inside and outside at both ends, on both sides.
        for b in (q for q in arms if q.key.startswith("AR-308")):
            pin = min((q for q in neighbours if q.key.startswith("AR-262")),
                      key=lambda q: math.dist(tuple((a+c)/2 for a,c in zip(q.lo,q.hi)),b.off))
            for dx in (-.039,.039):
                for r in (.0299,.0301,.0303):
                    point = (b.off[0]+dx,b.off[1]+r,b.off[2])
                    assert (pin.depth(point)>0) == (r<.030)
                    assert (b.depth(point)>0) == (r>.0302)
    print(f"Two rams, {len(spans)} poses and 30 entry stations. Eye spacing {min(spans)*1000:.3f}..{max(spans)*1000:.3f} mm.")
    print(errors or "All checks pass.")
    return bool(errors)


if __name__ == "__main__":
    if "more" in sys.argv:
        sys.exit(more())
    kit.main(SUB)
