import sys
from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.dont_write_bytecode = True
s = spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit/build.py"); kit = module_from_spec(s); s.loader.exec_module(kit)
kit.OUT = HERE/"output"; Part, obj, move, rot = kit.Part, kit.obj, kit.move, kit.rot

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
SIDES = ((-1, "L"), (1, "R"))
S, D, M, B = "slate", "deep_slate", "steel", "bronze"
G, R, A = "graphite", "rubber", "yellow"


def arc(u, v, r, start, end, steps):
    return [(u+r*cos(t), v+r*sin(t))
            for t in ((start+(end-start)*i/steps)*pi/180 for i in range(steps+1))]


def offset(pt, axis, d):
    return tuple(a+b*d for a, b in zip(pt, axis))


def bolt(p, at, axis, r=.010, h=.007):
    p.rod(M, offset(at, axis, -.003), offset(at, axis, .002), 1.26*r, 8)
    p.hexa(M, offset(at, axis, .002), axis, r, h, .003)


def weld(p, a, b, paint=S):
    p.sweep(paint, [a, b], .003, 6)


def channel(p, side, inner=False):
    # Section through the rolled toes and the two radiused web roots.
    if inner:
        paint, low, high = A, .21, 1.93
        edge, web, back, half, wall = .155, .206, .215, .059, .012
    else:
        paint, low, high = S, .117, 1.943
        edge, web, back, half, wall = .22, .306, .32, .070, .013
    gap = half-wall
    top = [(back, half), (edge+.003, half), (edge, half-.003),
           (edge, gap+.003), (edge+.003, gap), (web-.006, gap),
           (web-.002, gap-.002), (web, gap-.006)]
    section = top + [(x, -z) for x, z in reversed(top)]
    p.prism(paint, [(side*x, z-.55) for x, z in section], 'y', low, high)
    # The mast's strips stop short of the foot tie and the head plates.
    bottom, top = (.273, 1.847) if inner else (low+.006, high-.006)
    for face in (-1, 1):
        for depth in ([gap+.001, half-.001] if inner else [gap+.001]):
            p.box(M, (side*(.179 if inner else .27), (bottom+top)/2, -.55+face*depth),
                  (.032 if inner else .045, top-bottom, .004))


def wheel(radius, width):
    p = Part()
    w = width/2
    rim = radius*.67
    p.ring_solid(R, (0, 0, 0), X,
                 [(-w, radius*.90), (-w*.62, radius),
                  (w*.62, radius), (w, radius*.90)], rim-.004, 24)
    p.ring_solid(S, (0, 0, 0), X, [(-w+.002, rim), (w-.002, rim)], rim-.009, 12)
    for k in range(6):
        with p.frame(rot(X, k*60)):
            p.prism(S, [(-.009, .013), (.009, .013), (.005, rim-.002),
                        (-.005, rim-.002)], 'x', -w*.65, w*.65)
    p.lathe(S, (0, 0, 0), X, [(-w, .019), (0, .026), (w, .019)], 12)
    p.rod(B, (-w-.002, 0, 0), (w+.002, 0, 0), .014, 12)
    return p


def caster():
    p = Part()
    p.box(M, (0, -.005, 0), (.118, .010, .106), .002)
    for i, _ in SIDES:
        for j, _ in SIDES:
            p.hexa(M, (.045*i, -.010, .039*j), (0, -1, 0), .008, .006, .003)
    p.lathe(D, (0, 0, 0), Y, [(-.043, .032), (-.034, .045), (-.025, .045),
                              (-.022, .039), (-.018, .045), (-.007, .045)], 12)
    p.rod(M, (0, -.025, 0), (0, -.019, 0), .043, 12)
    for i, _ in SIDES:
        p.prism(S, [(-.033, -.032), (.031, -.032), (.059, -.109),
                    (.058, -.13), (.047, -.14), (.03, -.14), (.019, -.128)],
                'x', .027*i-.006, .027*i+.006, .002)
        p.hexa(M, (i*.033, -.120, .04), (i, 0, 0), .012, .007, .004)
    p.rod(M, (-.036, -.12, .04), (.036, -.12, .04), .009, 8)
    return p


def chassis(p, i):
    # Folded rail, with the lower return cut back around the wheel.
    def rail(x, y, z, w, h, length, bevel=0):
        p.box(S, (i*x, y, z), (w, h, length), bevel)
    rail(.395, .195, -.175, .11, .010, .95, .002)
    rail(.395, .065, -.061, .11, .010, .722, .002)
    rail(.445, .13, -.032, .010, .136, .65)
    rail(.395, .13, .294, .106, .134, .012)
    rail(.395, .13, -.644, .106, .134, .012)
    rail(.395, .065, -.611, .11, .010, .078)
    for j, _ in SIDES:
        x = i*.395+j*.038
        p.prism(S, [(-.65, .196), (-.35, .196), (-.35, .064), (-.54, .064),
                    (-.65, .095)], 'x', x-.005, x+.005)
        bolt(p, (x+j*.005, .095, -.50), (j, 0, 0), .015, .009)
    p.rod(M, (i*.347, .095, -.5), (i*.443, .095, -.5), .012, 12)
    channel(p, i)
    rail(.2715, 1.9445, -.55, .097, .009, .14)
    p.box(M, (i*.223, 1.9435, -.55), (.006, .013, .136))
    for z in (-.598, -.502):
        # Low heads in the channel cap.
        p.hexa(M, (.289*i, 1.946, z), Y, .012, .005, .003)
    p.prism(S, [(-.60, .194), (-.60, .743), (-.566, .743),
                (-.108, .226), (-.108, .20), (-.46, .20), (-.47, .194)], 'x', i*.327-.008, i*.327+.008, .003)
    rail(.333, .207, -.314, .024, .014, .410)
    rail(.3425, .199, -.314, .005, .01, .407)
    weld(p, (.32*i, .213, -.481), (.32*i, .64, -.481))
    weld(p, (.316*i, .201, -.614), (.223*i, .201, -.614))


def ram(p, i):
    x = i*.27
    with p.frame(move(x, 0, -.44)):
        p.rod(S, (0, .164, 0), (0, 1.77, 0), .032, 16)
        p.ring_solid(M, (0, 0, 0), Y, [(1.755, .034), (1.784, .034),
                                       (1.79, .029)], .013, 12)
        p.ring_solid(B, (0, 0, 0), Y, [(1.786, .024), (1.796, .024)], .013, 12)
        p.box(S, (0, .177, -.009), (.075, .050, .068), .008)
        p.rod(M, (-.04, .176, 0), (.04, .176, 0), .013, 12)
        for y in (.45, 1.62):
            p.box(S, (0, y, -.035), (.065, .045, .023))
            p.rod(M, (0, y-.012, 0), (0, y+.012, 0), .036, 12)
        p.rod(B, (.017*i, .225, 0), (.036*i, .225, 0), .014, 8)
        p.rod(B, (.048*i, .225, 0), (.048*i, .225, .044), .014, 8)
        p.hexa(B, (.048*i, .225, .026), Z, .018, .015, .004)
        p.rod(B, (.03*i, .225, .014), (.054*i, .225, .014), .013, 8)


def plumbing(p, i):
    x = i*.318
    start, end = (.255, .40) if i > 0 else (-.26, .42)
    path = [(start, .54, end-.003), (start, .54, .34), (x, .54, .26),
            (x, .54, .16), (x, .225, .16), (x, .225, -.411)]
    p.sweep(R, kit.fillet(path, .046, 4), .010, 8)
    for u, y, z, d in [(start, .54, end, -1), (x, .225, -.405, 1)]:
        p.lathe(M, (u, y, z), (0, 0, d), [(0, .013), (.027, .013),
                                           (.03, .0115), (.041, .0115)], 8)
    for z in (-.334, -.094, .116):
        p.prism(M, [(i*u, v) for u, v in [(.304, .203), (.343, .203), (.343, .191),
                                          (.352, .191), (.352, .197), (.342, .197),
                                          (.342, .208), (.329, .208), (.329, .22),
                                          (.307, .22), (.304, .216)]], 'z', z-.013, z+.013)
        p.rod(M, (x, .225, z-.009), (x, .225, z+.009), .013, 8)
        p.hexa(M, (i*.338, .207, z), Y, .006, .006, .003)


def ballast(p):
    p.box(S, (0, .184, .39), (.8, .008, .38), .002)
    for k, inset in enumerate((.002, .004, .001, .003, .002)):
        y = .188+k*.059
        if k:
            p.box(D, (0, y-.0015, .39), (.778, .009, .358))
        if k == 4:
            break
        p.box(D, (0, y+.028, .39), (.8-2*inset, .056, .38-2*inset), .006)
    for i, _ in SIDES:
        for j, _ in SIDES:
            # Four quadrants of the cap slab, each with an actual counterbore.
            x, z = i*.359, .39+j*.145
            def rim(y, d):
                a, b = .398-d, .188-d
                return [(i*u, y, .39+j*v) for u, v in
                        [(a, .145), (a, b), (.359, b), (0, b),
                         (0, .145), (0, 0), (.359, 0), (a, 0)]]
            def bore(y):
                return [(x+i*u, y, z+j*v) for u, v in arc(0, 0, .023, 0, 360, 8)[:-1]]
            p.loft([rim(.424, .006), rim(.430, 0), rim(.474, 0), rim(.48, .006),
                    bore(.48), bore(.424)], D, closed=True)
            p.rod(M, (x, .183, z), (x, .478, z), .011, 8)
            p.rod(G, (x, .421, z), (x, .465, z), .026, 8)
            p.hexa(M, (x, .462, z), Y, .017, .013, .003)
    # Crossover line, held down to the ballast by a saddle.
    p.sweep(M, [(-.14, .51, .48), (-.026, .51, .48), (.04, .51, .46), (.12, .51, .46)], .006, 8)
    for i, _ in SIDES:
        p.hexa(M, ((.101 if i > 0 else -.121), .51, .46 if i > 0 else .48), (i, 0, 0), .011, .018, .003)
    p.box(S, (0, .493, .472), (.018, .032, .018), .003)
    p.rod(M, (-.012, .51, .476), (.012, .51, .468), .009, 8)


def push_bar(base):
    p, bail = Part(), Part()
    p.lathe(M, (0, 0, 0), X, [(-.37, .014), (-.366, .019), (.366, .019), (.37, .014)], 12)
    profile = [(.08, .021), (.084, .024)]
    for t in (.115, .155, .225, .265):
        profile.extend([(t-.0025, .024), (t-.0025, .022), (t+.0025, .022), (t+.0025, .024)])
    profile.extend([(.296, .024), (.30, .021)])
    for i, _ in SIDES:
        p.lathe(R, (0, 0, 0), (i, 0, 0), profile, 12)
        bail.rod(M, (i*.32, 0, 0), (i*.32, -.010, .058), .007, 12)
        bail.rod(M, (i*.309, 0, 0), (i*.33, 0, 0), .010, 12)
    bail.rod(M, (-.325, -.010, .055), (.325, -.010, .055), .007, 12)
    obj("Bar", p, at=(0, 1.03, .59), parent=base)
    obj("Brake", bail, at=(0, .975, .545), parent=base)


def hoist_base():
    p = Part()
    p.box(S, (0, .13, -.645), (.704, .14, .01), .002)
    for y in (.065, .195):
        p.box(S, (0, y, -.55), (.702, .01, .2), .002)
    for y, h, depth in [(.52, .1, .04), (1.74, .06, .03)]:
        p.box(S, (0, y+h/2, -.478), (.46, h, .010), .002)
        p.box(S, (0, y+.005, -.48+depth/2), (.458, .010, depth))
    ballast(p)
    for i, _ in SIDES:
        chassis(p, i)
        ram(p, i)
        plumbing(p, i)
        for y, h in [(.525, .09), (1.744, .052)]:
            weld(p, (.229*i, y, -.478), (.229*i, y+h, -.478))
        for j, _ in SIDES:
            p.box(M, (i*.125+j*.011, .59, -.497), (.007, .051, .056))
        p.rod(M, (i*.110, .60, -.514), (i*.14, .60, -.514), .008, 8)
        x = i*.35
        p.box(S, (x, .486, .560), (.04, .018, .040), .003)
        bolt(p, (x, .495, .550), Y, .007, .005)
        p.lathe(S, (x, 0, .59), Y, [(.486, .020), (.517, .020), (.523, .016),
                                    (1.001, .016), (1.005, .020), (1.045, .020)], 12)
        p.prism(S, [(.542, .97), (.546, .962), (.587, .957), (.587, .991), (.542, .985)],
                'x', x-.018, x+.018, .003)
        p.rod(M, (i*.325, .975, .545), (i*.369, .975, .545), .006, 8)
    base = obj("Base", p, at=(0, 0, 0))
    push_bar(base)
    for i, side in SIDES:
        obj("Wheel_"+side, wheel(.095, .045), at=(i*.395, .095, -.50), parent=base)
        swivel = obj("Caster_"+side, caster(), at=(i*.33, .18, .45), parent=base)
        obj("Roller_"+side, wheel(.06, .036), at=(0, -.12, .04), parent=swivel)
        obj("Anchor_"+side, None, at=(i*.125, .6, -.514), parent=base)


def guide(p, i, y, foot=False):
    r, x, width = (.055, .265, .028) if foot else (.045, .176, .032)
    root, tip = (.209, .302) if foot else (.110, .20)
    with p.frame(move(i*x, y, -.55)):
        axis = (i, 0, 0)
        d = width/2
        p.lathe(M, (0, 0, 0), axis, [(-d, r-.005), (-d+.003, r),
                                      (d-.003, r), (d, r-.005)], 24 if foot else 16)
        p.rod(B, (i*(-d-.003), 0, 0), (i*(d+.003), 0, 0), .021, 12)
        p.rod(M, (i*(root-x), 0, 0), (i*(tip-x-.005), 0, 0), .014, 12)
        p.hexa(M, (i*(tip-x-.008), 0, 0), axis, .016, .008, .003)
        if not foot:
            p.hexa(M, (i*(root-x+.008), 0, 0), (-i, 0, 0), .017, .008, .003)


def hoist_mast():
    p = Part()
    for i, _ in SIDES:
        channel(p, i, True)
        guide(p, i, .265, True)
        p.box(A, (i*.223, .258, -.55), (.03, .083, .081), .008)
        for z in (-.581, -.519):
            bolt(p, (.206*i, .249, z), (-i, 0, 0), .008, .005)
        # Head pulley carried by a pair of short hangers, clear below the axle.
        with p.frame(move(i*.125, 1.885, -.55)):
            p.lathe(M, (0, 0, 0), X,
                    [(-.015, .033), (-.014, .034), (-.011, .034), (-.010, .030),
                     (.010, .030), (.011, .034), (.014, .034), (.015, .033)], 16)
            p.rod(M, (-.046, 0, 0), (.046, 0, 0), .009, 12)
            for j, _ in SIDES:
                p.prism(A, [(-.054, .042), (.054, .042), (.054, .025),
                            (.014, -.010), (0, -.016), (-.014, -.010), (-.054, .025)],
                        'x', j*.035-.005, j*.035+.005, .002)
                p.hexa(M, (j*.039, 0, 0), (j, 0, 0), .012, .008, .003)
        # Rear outrigger and its undercut web over the cylinder.
        p.prism(A, [(i*x, z) for x, z in [(.152, -.498), (.211, -.498),
                (.214, -.469), (.276, -.469), (.302, -.451), (.302, -.422),
                (.282, -.403), (.19, -.403), (.152, -.43)]], 'y', 1.88, 1.916, .008)
        p.prism(A, [(i*x, y) for x, y in [(.158, 1.891), (.289, 1.891),
                (.272, 1.872), (.19, 1.851), (.158, 1.851)]], 'z', -.463, -.449, .003)
        p.box(A, (i*.18, 1.875, -.477), (.049, .049, .046), .008)
        p.rod(M, (i*.27, .25, -.44), (i*.27, 1.926, -.44), .012, 16)
        p.lathe(A, (i*.27, 0, -.44), Y, [(1.85, .021), (1.86, .025), (1.888, .029)], 12)
        bolt(p, (i*.27, 1.916, -.44), Y, .019, .01)
        weld(p, (.16*i, 1.86, -.491), (.16*i, 1.91, -.491), A)
    for j, _ in SIDES:
        z = -.55+j*.052
        p.prism(A, [(-.213, 1.93), (.213, 1.93)] +
                arc(.193, 1.87, .020, 0, -90, 4) + arc(-.193, 1.87, .020, -90, -180, 4), 'z', z-.006, z+.006, .003)
    # Keep the four spacers between the pulley bays, clear of the belts.
    for x in (-.052, .052):
        for y in (1.872, 1.91):
            p.rod(M, (x, y, -.607), (x, y, -.493), .009, 8)
            for j, _ in SIDES:
                p.rod(M, (x, y, -.55+j*.055), (x, y, -.55+j*.059), .015, 8)
                p.hexa(M, (x, y, -.55+j*.058), (0, 0, j), .012, .003, .004)
    p.prism(A, [(-.213, .21), (.213, .21)] + arc(.196, .253, .017, 0, 90, 4) +
            arc(-.196, .253, .017, 90, 180, 4), 'z', -.610, -.591, .003)
    p.box(A, (0, .217, -.581), (.397, .012, .042), .003)
    mast = obj("Mast", p, at=(0, 0, 0))
    for i, side in SIDES:
        obj("Sheave_"+side, None, at=(i*.125, 1.885, -.55), parent=mast)


def bow(p, stations, n):
    # Each station is (z, height, stock radius in the bend, half width).
    rings = []
    for k, (z, y, r, w) in enumerate(stations):
        a, b = stations[max(0, k-1)], stations[min(len(stations)-1, k+1)]
        dz, dy = b[0]-a[0], b[1]-a[1]
        length = (dz*dz+dy*dy)**.5
        rings.append([(w*cos(t), y+r*sin(t)*dz/length, z-r*sin(t)*dy/length)
                      for t in (2*pi*j/n for j in range(n))])
    p.loft(rings, M, smooth=True)


def hook():
    p = Part()
    stations = [(0, .117, .010, .010), (0, .093, .010, .010),
                (-.002, .081, .011, .011), (-.007, .071, .013, .012),
                (-.018, .060, .013, .012), (-.025, .047, .012, .011),
                (-.028, .033, .011, .011)]
    for k, (z, y) in enumerate(arc(0, .018, .029, 180, 360, 12)):
        t = max(0, k-6)/6
        stations.append((z, y, .011-.004*t, .013-.006*t))
    stations += [(.029, .027, .006, .006), (.027, .035, .004, .004),
                 (.026, .038, .002, .002)]
    bow(p, stations, 10)
    p.lathe(M, (0, 0, 0), Y, [(.098, .010), (.134, .010), (.14, .018),
                              (.154, .018), (.157, .012), (.17, .012)], 16)
    for j, _ in SIDES:
        p.prism(M, [(-.006, .087), (.014, .083), (.019, .075), (.016, .068),
                    (.003, .063), (-.011, .072)], 'x', j*.006-.002, j*.006+.002, .001)
    p.rod(M, (-.011, .075, .012), (.011, .075, .012), .004, 12)
    p.prism(M, [(.006, .075), (.011, .080), (.016, .077), (.026, .034),
                (.022, .031), (.012, .063)], 'x', -.004, .004, .001)
    p.torus(M, (0, .075, .012), X, .005, .0015, 12, 6)
    return p


def boom(p):
    start, end = -1.61, -.625
    def top(z):
        return .235+.065*(z-start)/(end-start)
    p.box(A, (0, .166, (start+end)/2), (.1, .012, end-start), .003)
    p.prism(A, [(start, .223), (end, .288), (end, .30), (start, .235)],
            'x', -.05, .05, .003)
    p.box(A, (0, .197, -1.603), (.088, .066, .014), .002)
    # Perforated webs. Run straight out from each bore to the four edges
    # of its tapered panel, keeping the circular opening through both webs.
    cuts = [start, -1.257, -.981, end]
    for k, z in enumerate((-1.398, -1.12, -.844)):
        a, b = cuts[k:k+2]
        y = (top(z)+.16)/2
        perimeter = [(b, y), (b, top(b)-.009), (z, top(z)-.009),
                     (a, top(a)-.009), (a, y), (a, .169), (z, .169), (b, .169)]
        bore = arc(z, y, .014, 0, 360, 8)[:-1]
        for i, _ in SIDES:
            p.loft([[(i*x, v, u) for u, v in profile] for x, profile in
                    [(.038, perimeter), (.046, perimeter), (.046, bore), (.038, bore)]],
                   A, closed=True)
        p.ring_solid(B, (0, y, z), X,
                     [(-.049, .018), (-.044, .017), (.044, .017), (.049, .018)], .010, 12)
    for i, _ in SIDES:
        p.prism(A, [(i*x, z) for x, z in [(.041, -.918), (.054, -.918),
                (.141, -.687), (.141, -.674), (.041, -.674)]], 'y', .176, .19, .002)
        weld(p, (i*.046, .19, -.91), (i*.046, .19, -.687), A)
        weld(p, (i*.048, .19, -.68), (i*.134, .19, -.68), A)
    with p.frame(move(0, 0, -1.55)):
        p.lathe(M, (0, 0, 0), Y, [(.161, .039), (.165, .042), (.180, .042),
                (.185, .036), (.224, .036), (.23, .042), (.242, .042), (.245, .038)], 16)
        p.rod(B, (0, .242, 0), (0, .253, 0), .031, 16)
        p.hexa(M, (0, .25, 0), Y, .025, .018, .003)
        for k in range(6):
            with p.frame(rot(Y, k*60)):
                p.box(M, (0, .271, .016), (.012, .013, .011))
        p.rod(M, (0, .265, 0), (0, .282, 0), .012, 12)
        p.rod(M, (-.032, .273, 0), (.032, .273, 0), .0025, 8)
        p.torus(M, (-.034, .273, 0), Z, .004, .0015, 10, 6)


def hoist_carriage():
    p = Part()
    p.box(A, (0, -.08, -.644), (.298, .04, .023), .003)
    p.box(A, (0, .196, -.6665), (.298, .072, .021), .003)
    p.box(A, (0, .224, -.602), (.289, .015, .144), .003)
    p.box(A, (0, .193, -.541), (.291, .066, .017), .003)
    for i, _ in SIDES:
        p.prism(A, [(-.68, -.074), (-.657, -.10), (-.55, -.10), (-.53, -.08),
                    (-.53, .232), (-.55, .252), (-.66, .252), (-.68, .23)],
                'x', i*.133-.01, i*.133+.01, .004)
        p.box(A, (i*.125, .076, -.663), (.05, .311, .018), .004)
        for y in (-.055, .215):
            guide(p, i, y)
            bolt(p, (i*.112, y, -.672), (0, 0, -1), .009, .006)
        p.box(M, (i*.125, .241, -.586), (.048, .026, .047), .003)
        for j, _ in SIDES:
            bolt(p, (i*.125, .253, -.586+j*.014), Y, .007, .005)
    boom(p)
    frame = obj("Carriage", p, at=(0, 0, 0))
    obj("Hook", hook(), at=(0, 0, -1.55), parent=frame)
    for i, side in SIDES:
        obj("Belt_"+side, None, at=(i*.125, .25, -.586), parent=frame)


def pump_casting():
    p = Part()
    p.prism(S, [(-.098, -.063), (-.076, -.092), (.076, -.092), (.098, -.063),
                (.094, .062), (.07, .087), (-.07, .087), (-.094, .062)],
            'y', 0, .021, .004)
    for i, _ in SIDES:
        for j, _ in SIDES:
            x, z = i*.076, j*.066
            p.rod(S, (x, 0, z), (x, .024, z), .022, 12)
            bolt(p, (x, .024, z), Y, .011, .01)
    p.lathe(S, (0, 0, -.01), Y, [(.016, .058), (.032, .058), (.046, .046),
                                 (.056, .040), (.129, .040), (.136, .043),
                                 (.147, .043), (.153, .037)], 16)
    # Cored reservoir with rolled shoulder, breather and filler plug.
    p.box(S, (0, .079, -.049), (.077, .126, .062), .011)
    p.box(S, (0, .075, -.049), (.079, .006, .064), .002)
    p.rod(S, (0, .136, -.059), (0, .151, -.059), .019, 16)
    p.hexa(M, (0, .15, -.059), Y, .018, .012, .003)
    p.lathe(B, (0, 0, -.059), Y, [(.159, .008), (.167, .008), (.169, .011),
                                   (.174, .011), (.177, .008)], 12)
    p.hexa(M, (0, .15, -.01), Y, .032, .02, .004)
    p.ring_solid(B, (0, 0, -.01), Y, [(.166, .026), (.173, .026)], .022, 16)
    # Forged fulcrum cheeks and the rib tying them to the rear of the casting.
    p.box(S, (0, .085, .041), (.061, .135, .057), .010)
    for i, _ in SIDES:
        cheek = [(.015, .117), (.070, .117), (.068, .160), (.054, .24)]
        cheek += arc(.04, .24, .014, 22.5, 180, 7)
        cheek += [(.021, .174)]
        p.prism(S, cheek, 'x', i*.0225-.0055, i*.0225+.0055, .002)
        p.rod(B, (i*.016, .24, .04), (i*.031, .24, .04), .011, 12)
        p.prism(S, [(.056, .02), (.079, .02), (.063, .148), (.042, .148)],
                'x', i*.019-.005, i*.019+.005, .003)
    p.rod(B, (.027, .06, -.026), (.063, .06, -.026), .013, 12)
    p.rod(B, (.055, .06, -.02), (.055, .06, -.08), .012, 12)
    p.hexa(B, (.055, .06, -.06), (0, 0, -1), .014, .015, .003)
    p.rod(M, (-.085, .03, 0), (-.033, .03, 0), .009, 12)
    p.hexa(M, (-.067, .03, 0), X, .013, .013, .003)
    p.lathe(S, (-.047, 0, 0), Y, [(.018, .021), (.081, .021), (.09, .017)], 12)
    bolt(p, (-.047, .09, 0), Y, .014, .012)
    return p


def plunger():
    p = Part()
    p.lathe(M, (0, 0, 0), Y, [(-.13, .022), (-.030, .022), (-.027, .013),
                              (-.012, .013), (-.008, .009)], 16)
    # Stadium-shaped through slot in a flattened eye. Equal vertex counts
    # allow the inner and outer radii to follow the two end centres.
    def stadium(a, b, r):
        return arc(b, 0, r, -90, 90, 6)+arc(a, 0, r, 90, 270, 6)
    outer = stadium(.001, .021, .013)
    slot = stadium(-.0005, .0245, .0045)
    p.loft([[(x, y, z) for z, y in profile] for x, profile in
            [(-.006, outer), (.006, outer), (.006, slot), (-.006, slot)]], M, closed=True)
    return p


def pump_lever():
    p = Part()
    for i, _ in SIDES:
        cheek = arc(-.05, 0, .011, 90, 270, 6)
        cheek += [(.003, -.013), (.013, -.006), (.016, .029),
                  (-.014, .035), (-.021, .017)]
        p.prism(S, cheek, 'x', i*.0115-.004, i*.0115+.004, .0015)
        p.hexa(M, (i*.028, 0, 0), (i, 0, 0), .011, .009, .004)
    p.rod(M, (-.035, 0, 0), (.035, 0, 0), .008, 12)
    p.rod(M, (-.018, 0, -.05), (.018, 0, -.05), .004, 8)
    p.lathe(S, (0, 0, 0), Y, [(.025, .017), (.03, .021), (.045, .021),
                              (.068, .017), (.075, .020), (.084, .020), (.087, .017)], 16)
    bolt(p, (0, .078, .018), Z, .007, .007)
    p.rod(M, (0, .078, 0), (0, .533, 0), .013, 16)
    grip = [(.410, .015), (.413, .017), (.418, .017), (.422, .0155)]
    for k in range(7):
        y = .426+k*.016
        grip += [(y, .0155), (y+.002, .017), (y+.006, .017), (y+.008, .0155)]
    grip += [(.536, .017), (.542, .016), (.547, .012), (.550, .006)]
    p.lathe(G, (0, 0, 0), Y, grip, 12)
    return p


def hoist_pump():
    body = obj("Pump", pump_casting(), at=(0, 0, 0))
    obj("Handle", pump_lever(), at=(0, .24, .04), parent=body)
    obj("Plunger", plunger(), at=(0, .24, -.01), parent=body)


def gauge(p):
    # Dial normal points upwards and back towards the operator.
    p.rod(S, (0, .243, 0), (0, .243, .043), .012, 12)
    p.rod(M, (0, .237, .034), (0, .273, .034), .009, 12)
    with p.frame(move(0, .285, .05) @ rot(X, -45)):
        p.lathe(M, (0, 0, 0), Z, [(-.02, .033), (-.016, .041),
                                  (-.004, .042), (-.002, .041)], 24)
        p.ring_solid(M, (0, 0, 0), Z, [(-.009, .042), (.001, .042),
                                       (.003, .040)], .037, 24)
        p.rod(G, (0, 0, -.006), (0, 0, -.001), .039, 24)
        for k in range(10):
            with p.frame(rot(Z, 225-30*k)):
                length = .009 if k in (0, 3, 6, 9) else .006
                p.box(M, (.035-length/2, 0, -.0018), (length, .0022, .0028))
    needle = Part()
    with needle.frame(rot(X, -45) @ rot(Z, 225)):
        needle.prism(A, [(-.007, -.003), (.025, -.0006), (.025, .0006), (-.007, .003)],
                     'z', 0, .002)
        needle.rod(M, (0, 0, -.004), (0, 0, .004), .004, 12)
    return needle


def handwheel():
    p = Part()
    # Scallops blended into a heavy rounded rim.
    rings = []
    for y, r in [(-.02, .040), (-.016, .045), (.014, .045), (.020, .039)]:
        ring = []
        for k in range(40):
            t = 2*pi*k/40
            radius = r-(0, .001, .006, .006, .001)[k % 5]
            ring.append((radius*cos(t), y, radius*sin(t)))
        rings.append(ring)
    p.loft(rings, G, smooth=True)
    p.rod(G, (0, -.025, 0), (0, -.016, 0), .021, 12)
    p.rod(A, (0, .016, .032), (0, .0215, .032), .004, 12)
    bolt(p, (0, .020, 0), Y, .012, .011)
    return p


def hoist_valve():
    p = Part()
    p.box(D, (0, .049, 0), (.116, .098, .112), .010)
    for i, _ in SIDES:
        for j, _ in SIDES:
            bolt(p, (i*.043, .098, j*.041), Y, .008, .007)
        bolt(p, (i*.029, .047, .056), Z, .014, .008)
    p.rod(B, (-.05, .06, -.039), (-.05, .06, -.07), .013, 12)
    p.hexa(B, (-.05, .06, -.053), (0, 0, -1), .016, .012, .004)
    p.hexa(B, (.054, .03, 0), X, .014, .016, .003)
    p.hexa(B, (.03, .096, 0), Y, .012, .022, .003)
    p.sweep(B, kit.fillet([(.03, .111, 0), (.03, .115, -.018), (.022, .137, -.018),
                           (.022, .227, -.018), (0, .24, -.01)], .008, 3), .004, 8)
    p.lathe(S, (0, 0, 0), Y, [(.094, .027), (.112, .027), (.12, .017),
                              (.402, .017), (.409, .022), (.422, .022)], 16)
    p.rod(M, (0, .227, 0), (0, .251, 0), .022, 12)
    p.rod(M, (0, .419, 0), (0, .46, 0), .011, 12)
    needle = gauge(p)
    valve = obj("Valve", p, at=(0, 0, 0))
    obj("Knob", handwheel(), at=(0, .48, 0), parent=valve)
    obj("Needle", needle, at=(0, .285, .05), parent=valve)


def eye_bolt():
    p = Part()
    p.torus(M, (0, .026, 0), Z, .021, .006, 28, 8)
    p.lathe(M, (0, 0, 0), Y, [(-.021, .005), (-.020, .006), (.001, .006),
                               (.001, .015), (.007, .015), (.008, .014),
                               (.010, .011), (.013, .008)], 12)
    eye = obj("Eye", p, at=(0, 0, 0))
    obj("Hang", None, at=(0, .041, 0), parent=eye)


def link(p, top, bottom, radius=.0073, wire=.0032, sides=6):
    # Closed sweep around two half circles with straight parallel flanks.
    rings = []
    for centre, start in ((top+radius, 0), (bottom-radius, 180)):
        for k in range(6):
            t = (start+36*k)*pi/180
            rings.append([((radius+u)*cos(t), (radius+u)*sin(t)-centre, v)
                          for u, v in arc(0, 0, wire, 0, 360, sides)[:-1]])
    p.loft(rings, M, smooth=True, closed=True)


def sling_leg(p):
    with p.frame(rot(Y, 90)):
        link(p, -.005, .037, .011, .0045)
    p.rod(M, (0, -.037, -.016), (0, -.037, .016), .005, 10)
    for k in range(8):
        with p.frame(rot(Y, 90*(k % 2))):
            top = .029+k*.026
            link(p, top, top+.026+.0064, sides=8)
    # Forged end eye turned across the last link, then a latched hook.
    link(p, .237, .274, .010, .005)
    stations = [(0, -.264, .005, .006), (0, -.28, .006, .006),
                (-.003, -.292, .006, .006), (-.012, -.306, .006, .006),
                (-.016, -.318, .006, .006)]
    for k, (z, y) in enumerate(arc(0, -.329, .016, 180, 360, 10)):
        stations.append((z, y, .005-max(0, k-5)*.0003, .006-max(0, k-5)*.0005))
    stations += [(.015, -.319, .003, .003), (.012, -.313, .0015, .0015)]
    bow(p, stations, 8)
    p.prism(M, [(-.003, -.291), (.002, -.287), (.015, -.316), (.011, -.318)],
            'x', -.002, .002)
    p.rod(M, (-.008, -.29, 0), (.008, -.29, 0), .003, 8)


def chain_sling():
    p = Part()
    p.torus(M, (0, -.022, 0), Z, .028, .006, 24, 8)
    ring = obj("Ring", p, at=(0, 0, 0))
    for i, side in SIDES:
        p = Part()
        with p.frame(rot(Z, i*32)):
            sling_leg(p)
        leg = obj("Leg_"+side, p, at=(i*.012, -.044, 0), parent=ring)
        obj("End_"+side, None, at=(i*.18, -.28844410203711916, 0), parent=leg)


def lift_pin():
    p = Part()
    p.lathe(M, (0, 0, 0), X, [(-.125, .008), (-.123, .010), (.105, .010),
             (.106, .015), (.107, .016), (.112, .016), (.113, .014),
             (.117, .014), (.118, .016), (.123, .016), (.125, .014)], 12)
    # Spring keeper. The chord passes through the shaft and the loop
    # sweeps round the far side, with the free tip tucked past the chord.
    path = [(-.100, -.014, 0), (-.100, .011, 0), (-.102, .014, 0)]
    path += [(x, y, .0105) for x, y in arc(-.110, 0, .014, 75, 300, 13)]
    path += [(-.098, -.011, .006), (-.097, -.009, .003)]
    p.sweep(M, path, .0016, 6)
    obj("Pin", p, at=(0, 0, 0))


MODELS = {make.__name__: make for make in (
    hoist_base, hoist_mast, hoist_carriage, hoist_pump, hoist_valve,
    eye_bolt, chain_sling, lift_pin,
)}
for name, make in MODELS.items():
    kit.reset()
    make()
    kit.export(name)
