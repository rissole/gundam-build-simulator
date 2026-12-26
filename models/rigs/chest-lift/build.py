import sys
from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
s = spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit/build.py")
kit = module_from_spec(s)
s.loader.exec_module(kit)
kit.OUT = HERE/"output"
Part, obj, move, rot = kit.Part, kit.obj, kit.move, kit.rot

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
LEFT, DOWN, FRONT = (-1, 0, 0), (0, -1, 0), (0, 0, -1)
SIGNS = (-1, 1)
PAINT, FRAME, BASE = "yellow", "slate", "deep_slate"
METAL, DARK, RUB, BUSH = "steel", "graphite", "rubber", "bronze"


def circle(n, r, phase=0):
    for i in range(n):
        a = 2*pi*i/n + phase
        yield r*cos(a), r*sin(a)


def offset(point, axis, distance):
    return tuple(v + d*distance for v, d in zip(point, axis))


def fasten(p, point, axis, r=.014, h=.011):
    p.rod(METAL, offset(point, axis, -.001), offset(point, axis, .003), r*1.22, 8)
    p.bolt(offset(point, axis, .003), axis, r, h-.003)


def flush(p, point, axis=Y, r=.015, mat=METAL, sides=8):
    p.rod(mat, offset(point, axis, -.003), offset(point, axis, .001), r, sides)


def clipped(x, z, a, b, cut):
    return [(x+i, z+j) for i, j in (
        (-a+cut, -b), (a-cut, -b), (a, -b+cut), (a, b-cut),
        (a-cut, b), (-a+cut, b), (-a, b-cut), (-a, -b+cut))]


def girder(p, length, width, ribs, twin):
    # Open pockets outside the longitudinal webs, with scalloped stiffeners.
    edge = width/2
    for y in (-.11, -.27):
        p.box(PAINT, (0, y, 0), (2*length, .02, width), .003)
    if twin:
        for side in SIGNS:
            p.box(PAINT, (0, -.19, side*(edge-.0375)), (2*length-.036, .144, .015), .002)
    else:
        p.box(PAINT, (0, -.19, .0025), (2*length-.036, .144, .03), .003)
    for side in SIGNS:
        reach = edge-.032 if twin else .012
        for x in ribs:
            p.prism(PAINT, [(side*z, y) for z, y in (
                (reach, -.119), (edge-.012, -.119), (edge-.004, -.129),
                (edge-.004, -.251), (edge-.012, -.261), (reach, -.261))],
                'x', x-.007, x+.007)
        p.box(PAINT, (side*(length-.01), -.19, 0), (.02, .18, width), .003)
        for z in ((-.125, 0, .125) if twin else (-.041, .041)):
            for y in (-.148, -.232):
                fasten(p, (side*(length-.02), y, z), (-side, 0, 0), .012, .011)


def lift_head():
    p = Part()
    for side in SIGNS:
        with p.frame(move(0, 0, side*.58)):
            girder(p, .72, .28, (-.48, -.24, 0, .24, .48), True)
        with p.frame(move(side*.9325, 0, 0) @ rot(Y, -side*90)):
            girder(p, .44, .135, (-.10, 0, .10), False)

        for end in SIGNS:
            x, z = side*.86, end*.58
            p.prism(PAINT, clipped(x, z, .14, .14, .012), 'y', -.28, -.10, .003)
            p.box(PAINT, (x, -.065, z), (.20, .074, .20), .008)
            p.box(METAL, (x, -.015, z), (.28, .03, .28), .003)
            for i in SIGNS:
                for j in SIGNS:
                    flush(p, (x+i*.105, 0, z+j*.105), mat=DARK)
            for angle in range(0, 360, 90):
                with p.frame(move(x, 0, z) @ rot(Y, angle)):
                    p.prism(PAINT, [(.096, -.101), (.136, -.101), (.136, -.088),
                                    (.11, -.03), (.096, -.03)], 'z', -.009, .009)

            p.rod(METAL, (x, -1.30, z), (x, -.272, z), .11, 32)
            p.lathe(PAINT, (x, -.305, z), Y, [(0, .166), (.004, .17), (.025, .17)], 32)
            for u, v in circle(8, .141, pi/8):
                fasten(p, (x+u, -.305, z+v), DOWN, .018, .015)

            for y in (-.28, -.18):
                p.prism(PAINT, [(side*a, end*b) for a, b in
                                ((.60, .44), (.866, .44), (.866, .28))], 'y', y, y+.02, .002)
            p.prism(PAINT, [(side*a, end*b) for a, b in
                            ((.625, .441), (.656, .441), (.867, .314), (.867, .296))],
                    'y', -.262, -.178, .002)

            # Square locating dog, with a replaceable ground cap.
            x, z = side*.92, end*.25
            p.box(PAINT, (x, -.186, z), (.105, .172, .158), .008)

            def dog(y, shrink):
                return [(a, y, b) for a, b in clipped(x, z, .039-shrink, .059-shrink, .004)]

            p.loft([dog(-.10, 0), dog(0, 0), dog(.105, .00875)], PAINT)
            p.loft([dog(.105, .00875), dog(.116, .00967), dog(.12, .01367)], METAL)
    obj("Head", p, at=(0, 0, 0))


def plate(p, mat, a, b, c, d, low, high, bevel=.003):
    """Rolled plate with a break along the four exposed top edges."""
    def rim(y, inset):
        return [(u, y, v) for u, v in (
            (a+inset, c+inset), (b-inset, c+inset),
            (b-inset, d-inset), (a+inset, d-inset))]
    p.loft([rim(low, 0), rim(high-bevel, 0), rim(high, bevel)], mat)


def lift_plate():
    p = Part()
    # Continuous longitudinals and short cross members leave four through sockets.
    for a, b in ((-1.635, -.978), (-.742, .742), (.978, 1.635)):
        plate(p, BASE, a, b, -1.285, 1.435, -.12, -.012)
    for side in SIGNS:
        x = side*.86
        for a, b in ((-1.285, -.698), (-.462, .462), (.698, 1.435)):
            plate(p, BASE, x-.118, x+.118, a, b, -.12, -.012)
        p.box(METAL, (side*1.6225, -.006, .075), (.025, .012, 2.72))
    for z in (-1.2725, 1.4225):
        p.box(METAL, (0, -.006, z), (3.22, .012, .025))

    def panel(a, b, c, d):
        plate(p, "deck", a+.003, b-.003, c+.003, d-.003, -.012, 0)

    panel(-.54, .54, -1.26, 1.41)
    for z in (-1.22, 1.36):
        flush(p, (0, 0, z))
    for z in (-.62, .62):
        flush(p, (0, 0, z), r=.055, sides=24)
    for side in SIGNS:
        for z in (-1.22, -.86, -.51, -.16, .19, .54, .89, 1.36):
            flush(p, (side*1.56, 0, z))
        for z in (-1.22, -.87, -.52, -.17, .18, .53, .88, 1.36):
            flush(p, (side*.50, 0, z))
        x = side*.86
        with p.frame(move(x, 0, 0)):
            panel(-.32, .32, -.26, .26)
            panel(-.32, .32, -1.26, -.90)
            panel(-.32, .32, .90, 1.41)
            panel(*sorted((side*.32, side*.75)), -1.26, 1.41)
            for end in SIGNS:
                z = end*.58
                for half in SIGNS:
                    panel(*sorted((half*.115, half*.32)), z-.32, z+.32)
                    a, b = sorted((z+half*.115, z+half*.32))
                    panel(-.115, .115, a, b)
                    for v in (-.28, .28):
                        flush(p, (half*.28, 0, z+v))

                base = (0, 0, z)
                p.ring_solid(METAL, base, Y, [(0, .17), (.03, .17)], .113, 24)
                p.ring_solid(PAINT, base, Y, [(.03, .142), (.085, .142)], .113, 24)
                p.ring_solid(RUB, base, Y, [(.085, .158), (.092, .165),
                                           (.113, .165), (.12, .158)], .113, 24)
                for u, v in circle(8, .150, pi/8):
                    p.bolt((u, .03, z+v), Y, .012, .011)
        for end in SIGNS:
            z = end*.9
            plate(p, METAL, side*1.615-.095, side*1.615+.095, z-.041, z+.041, -.202, -.1, .004)
            for k in SIGNS:
                p.box(BUSH, (side*1.662, -.151, z+k*.045), (.096, .093, .01))
                p.bolt((side*1.615+k*.055, -.202, z), DOWN, .015, .018)
    obj("Plate", p, at=(0, 0, 0))


def lining(p, face, joints):
    # In local coordinates +x goes into the wall. The fasteners finish flush.
    plate(p, BASE, face+.02, face+.12, joints[0], joints[-1], -1.8, -.02)
    for a, b in zip(joints, joints[1:]):
        for y in (-1.8, -1.2, -.6):
            p.span(BASE, (face+.001, y+.003, a+.003),
                   (face+.02, min(y+.597, -.02), b-.003))
            for h in (.065, .53):
                flush(p, (face+.001, y+h, a+.046), LEFT, .014, METAL, 6)


def pit_edge(p, face, start, finish, joints):
    # Each return grows by its distance from the lip, giving a 45 degree mitre.
    def strip(mat, inner, outer, top, cuts):
        limits = [start] + cuts + [finish]
        for a, b in zip(limits, limits[1:]):
            def ends(d):
                return [(face+d, a-d if a == start else a+.002),
                        (face+d, b+d if b == finish else b-.002)]
            p.prism(mat, ends(inner)+ends(outer)[::-1], 'y', -.02, top, .002 if mat == PAINT else 0)
            if mat == PAINT:
                for z in (a+.08, b-.08):
                    flush(p, (face+.06, top, z), r=.013)

    strip(METAL, 0, .02, .001, [])
    strip(PAINT, .02, .10, .003, joints)
    strip(BASE, .10, .12, 0, [])


def lift_pit():
    p = Part()
    for side in SIGNS:
        with p.frame(rot(Y, 0 if side == 1 else 180)):
            a, b = (-1.30, 1.45) if side == 1 else (-1.45, 1.30)
            pit_edge(p, 1.65, a, b, [a+.89, b-.89])
            lining(p, 1.65, [a, -1.0])
            lining(p, 1.65, [1.0, b])
            if side == 1:
                lining(p, 1.65, [-.80, -.41])
                lining(p, 1.65, [-.19, .43, .80])
                p.span(BASE, (1.735, -1.8, -.41), (1.77, -.02, -.19), .003)
                for z in (-.35, -.25):
                    p.rod(RUB, (1.699, -1.8, z), (1.699, -.02, z), .02, 12)
                    for y in (-1.56, -1.11, -.66, -.21):
                        p.rod(METAL, (1.699, y-.017, z), (1.699, y+.017, z), .026, 12)
                        p.box(METAL, (1.724, y, z), (.026, .032, .032))
            else:
                lining(p, 1.65, [-.8, 0, .8])

            for z in (-.90, .90):
                p.box(METAL, (1.7425, -.91, z), (.055, 1.78, .20), .003)
                for k in SIGNS:
                    p.box(METAL, (1.683, -.91, z+k*.08), (.066, 1.78, .04), .003)
                    flush(p, (1.651, -.06, z+k*.03), LEFT, .012)
                p.box(METAL, (1.684, -.06, z), (.066, .08, .12), .004)

        with p.frame(rot(Y, -90*side)):
            face = 1.45 if side == 1 else 1.30
            lining(p, face, [-1.77, -.90, 0, .90, 1.77])
            pit_edge(p, face, -1.65, 1.65, [-.95, -.12, .80])
    obj("Pit", p, at=(0, 0, 0))


def cover(p, half, ends):
    for a, b in zip(ends, ends[1:]):
        plate(p, "deck", -half+.012, half-.012, a+.002, b-.002, -.026, .004)
        for z in (a+.036, b-.036):
            for side in SIGNS:
                flush(p, (side*(half-.032), .004, z), r=.009, sides=6)
        for z in (a+.107, b-.107):
            p.box(DARK, (0, .004, z), (.062, .002, .016))
    for side in SIGNS:
        p.box(METAL, (side*(half-.006), -.0135, (ends[0]+ends[-1])/2),
              (.012, .033, ends[-1]-ends[0]))


def lift_ground():
    p = Part()
    for x in (-.635, .635):
        with p.frame(move(x, 0, 0)):
            for i in range(3):
                a = -4.9+i*1.16
                plate(p, METAL, -.055, .055, a+.0015, a+1.1585, -.04, .002)
                for side in SIGNS:
                    flush(p, (side*.028, .002, a+.58), r=.011, sides=6)
            p.box(FRAME, (0, .009, -4.85), (.15, .014, .10))
            p.box(FRAME, (0, .054, -4.892), (.15, .092, .016))
            for side in SIGNS:
                p.prism(FRAME, [(-4.886, .015), (-4.812, .015), (-4.886, .094)],
                        'x', side*.061-.006, side*.061+.006)
            p.lathe(RUB, (0, .057, -4.885), Z,
                    [(0, .039), (.048, .039), (.056, .032)], 12)
    with p.frame(move(3.62, 0, 0)):
        cover(p, .10, [-2.75, -2.09, -1.40, -.79, -.19])
    with p.frame(move(0, 0, -.30) @ rot(Y, 90)):
        cover(p, .11, [1.77, 2.35, 2.935, 3.52])
    obj("Ground", p, at=(0, 0, 0))


def line(p, points, radius, bend, mat=RUB, sides=8):
    path = kit.fillet(points, bend, 4)
    p.sweep(mat, path, radius, sides)
    for start, along in ((points[0], points[1]), (points[-1], points[-2])):
        axis = tuple(b-a for a, b in zip(start, along))
        p.lathe(METAL, start, axis, [(-.001, radius*1.22),
                                     (radius*2, radius*1.22), (radius*2.25, radius)], 8)


def column(p):
    kit.base_plate(p, .30, .30)
    p.box(FRAME, (0, 1.25, 0), (.10, 2.43, .10), .006)
    for angle in range(0, 360, 90):
        with p.frame(rot(Y, angle)):
            p.prism(FRAME, [(.046, .039), (.139, .039), (.139, .067),
                            (.068, .19), (.046, .19)], 'z', -.01, .01, .003)
    p.lathe(BASE, (0, 2.40, 0), Y, [(0, .054), (.04, .068), (.046, .08),
                                   (.062, .08), (.065, .075)], 24)
    p.lathe(METAL, (0, 2.465, 0), Y, [(0, .069), (.006, .078),
                                     (.032, .078), (.035, .075)], 24)
    for x in (-.016, .016):
        p.rod(METAL, (x, .036, -.073), (x, 2.45, -.073), .010, 12)
        for y in (.21, .71, 1.21, 1.71, 2.21, 2.43):
            p.box(BASE, (0, y, -.067), (.059, .022, .04), .003)
    p.box(BASE, (-.101, 1.545, 0), (.102, .115, .107), .009)
    p.prism(BASE, [(-.175, 1.608), (-.05, 1.59), (-.05, 1.607),
                   (-.175, 1.635)], 'z', -.069, .069, .003)
    p.prism(FRAME, [(-.05, 1.48), (-.05, 1.533), (-.133, 1.533)],
            'z', -.019, .019, .003)
    p.rod(METAL, (-.149, 1.56, 0), (-.16, 1.56, 0), .032, 16)
    p.lens((-.16, 1.56, 0), LEFT, .02)
    # Junction behind the signal, inside the post.
    p.box(BASE, (0, 1.56, -.06), (.060, .07, .054), .006)


def tank(p):
    for x in (-.214, .214):
        for z in (-.576, -.279):
            p.lathe(RUB, (x, 0, z), Y, [(0, .04), (.02, .04), (.026, .036)], 12)
        for y in (.03, .066):
            p.box(BASE, (x, y, -.43), (.095, .01, .435))
        p.box(BASE, (x, .048, -.43), (.012, .038, .43), .002)
    p.span(FRAME, (-.284, .07, -.622), (.284, .410, -.212), .010)
    p.span(BASE, (-.294, .397, -.637), (.294, .42, -.203), .004)
    # Rolled tank lip and six cover studs.
    for x in (-.26, 0, .26):
        for z in (-.61, -.23):
            fasten(p, (x, .42, z), Y, .009, .009)
    with p.frame(move(-.055, .235, -.622)):
        p.rod(RUB, (0, 0, .002), (0, 0, -.007), .145, 32)
        p.lathe(BASE, (0, 0, -.007), FRONT, [(0, .139), (.012, .139),
                                            (.017, .134), (.017, .106), (.023, .10)], 32)
        for x, y in circle(8, .122, pi/8):
            fasten(p, (x, y, -.024), FRONT, .012, .012)
    p.box(BASE, (.174, .248, -.63), (.069, .225, .022), .007)
    p.rod(METAL, (.174, .16, -.643), (.174, .336, -.643), .012, 12)
    for y in (.16, .336):
        p.rod(BUSH, (.174, y, -.636), (.174, y, -.643), .021, 12)
        p.bolt((.174, y, -.643), FRONT, .015, .013)
    p.hexa(BUSH, (-.233, .122, -.622), FRONT, .026, .017)
    p.bolt((-.233, .122, -.639), FRONT, .015, .012)
    p.lathe(METAL, (.176, .42, -.574), Y, [(0, .032), (.013, .032),
                                            (.018, .023), (.05, .023)], 16)
    p.lathe(DARK, (.176, .47, -.574), Y, [(0, .041), (.024, .041), (.029, .034)], 16)


def motor(p):
    # Turned shaft assembly with cast end bells and longitudinal blade fins.
    with p.frame(move(0, .565, -.412)):
        for x in (-.035, .138):
            p.box(BASE, (x, -.136, 0), (.055, .021, .271), .004)
            p.prism(FRAME, [(-.109, -.127), (-.065, -.062),
                            (.065, -.062), (.109, -.127)], 'x', x-.016, x+.016, .006)
            for z in (-.118, .118):
                fasten(p, (x, -.1255, z), Y, .011, .01)
        p.lathe(FRAME, (0, 0, 0), X, [(-.10, .069), (-.073, .105),
                                      (-.055, .105), (-.05, .10), (.166, .10),
                                      (.172, .105), (.185, .105)], 32)
        for i in range(16):
            with p.frame(rot(X, i*22.5)):
                p.prism(FRAME, [(-.052, .098), (-.038, .118),
                                (.149, .118), (.167, .098)], 'z', -.004, .004)
        p.lathe(DARK, (0, 0, 0), X, [(.185, .115), (.245, .115),
                                     (.268, .099), (.268, .087), (.257, .077)], 32)
        for k in range(-3, 4):
            h = (.091**2 - (.023*k)**2)**.5
            p.box(FRAME, (.269, k*.023, 0), (.012, .008, h*2))
        p.rod(DARK, (.256, 0, 0), (.279, 0, 0), .026, 16)
        # Terminal housing and its cable gland.
        p.box(BASE, (.055, .133, 0), (.117, .086, .103), .01)
        p.box(FRAME, (.055, .179, 0), (.128, .015, .112), .004)
        for x in (.011, .099):
            for z in (-.04, .04):
                p.bolt((x, .1865, z), Y, .007, .006)
        p.hexa(BUSH, (.055, .138, .051), Z, .018, .025)
        line(p, [(.055, .138, .076), (.055, .138, .165),
                 (.055, -.145, .165)], .010, .052)
        p.lathe(BASE, (0, 0, 0), LEFT, [(.083, .092), (.102, .092), (.109, .082),
                                        (.158, .067), (.16, .078), (.174, .078)], 24)
        p.lathe(FRAME, (0, 0, 0), LEFT, [(.174, .066), (.247, .066),
                                         (.258, .055), (.258, .041), (.268, .036)], 24)
        for y, z in circle(4, .052, pi/4):
            fasten(p, (-.258, y, z), LEFT, .009, .009)
        p.hexa(BUSH, (-.213, -.052, 0), DOWN, .035, .093)


def plumbing(p):
    # Return filter and bourdon gauge on separate tank bosses.
    p.lathe(BASE, (-.205, .42, -.549), Y, [(0, .045), (.028, .045),
                                           (.034, .037), (.18, .037), (.19, .03)], 16)
    p.hexa(METAL, (-.205, .61, -.549), Y, .02, .013)
    p.hexa(BUSH, (-.07, .42, -.586), Y, .019, .13)
    p.lathe(DARK, (-.07, .59, -.557), FRONT, [(0, .051), (.01, .061),
                                              (.049, .061), (.055, .056)], 24)
    p.rod(METAL, (-.07, .59, -.612), (-.07, .59, -.615), .05, 24)
    p.prism(DARK, [(-.077, .59), (-.063, .587), (-.048, .625)], 'z', -.618, -.614)
    p.rod(BUSH, (-.07, .59, -.617), (-.07, .59, -.62), .006, 12)
    for i in range(-4, 5):
        with p.frame(move(-.07, .59, -.616) @ rot(Z, 30*i)):
            p.box(DARK, (0, .042, 0), (.003, .009, .003))

    p.span(BASE, (-.36, .124, -.224), (-.064, .319, -.125), .009)
    for x in (-.287, -.148):
        p.hexa(BUSH, (x, .319, -.169), Y, .035, .026)
        p.lathe(DARK, (x, .345, -.169), Y, [(0, .034), (.063, .034),
                                              (.067, .029), (.075, .029)], 16)
        p.bolt((x, .42, -.169), Y, .016, .014)
    p.prism(BASE, [(.12, 0), (.12, .059), (.15, .099),
                   (.253, .099), (.28, .056), (.28, 0)], 'x', -.38, -.18, .004)
    for i in range(4):
        x = -.34+.04*i
        y = .278-.028*i
        p.hexa(BUSH, (x, y, -.125), Z, .02, .034)
        line(p, [(x, y, -.091), (x, y, .178), (x, .096, .178)], .015, .056+.012*(3-i))
        p.hexa(BUSH, (x, .099, .178), Y, .019, .016)
    for x in (-.352, -.208):
        p.bolt((x, .099, .154), Y, .009, .008)
    p.box(METAL, (-.28, .019, .279), (.176, .025, .004))


def lift_power():
    p = Part()
    column(p)
    tank(p)
    # The feed crosses the gap between the skid and the post inside a low chase.
    p.span(BASE, (-.029, .054, -.23), (.015, .118, -.044), .004)
    motor(p)
    plumbing(p)
    root = obj("Power", p, at=(0, 0, 0))
    obj("Lamp", kit.lens_part((0, 0, 0), LEFT, .02), at=(-.16, 1.56, 0), parent=root)


def boom_link(p):
    p.rod(PAINT, (0, .18, 0), (0, .42, 0), .030, 16)
    p.lathe(PAINT, (0, .171, 0), Y, [(0, .046), (.024, .046),
                                    (.029, .035)], 16)
    p.prism(PAINT, [(-.056, .387), (-.041, .405), (0, .405), (0, .355)],
            'x', -.010, .010)
    p.rod(METAL, (0, .388, -.04), (0, .184, -.58), .008, 8)
    for y, z, angle in ((.388, -.04, 20.7), (.184, -.58, 200.7)):
        with p.frame(move(0, y, z) @ rot(X, -angle)):
            for x in (-.015, .015):
                p.prism(METAL, [(.012, -.008), (.012, .008), (0, .016),
                                (-.04, .009), (-.04, -.009), (0, -.016)],
                        'x', x-.004, x+.004)
            p.rod(METAL, (0, 0, -.03), (0, 0, -.066), .013, 12)
            p.rod(METAL, (-.036, 0, 0), (.036, 0, 0), .009, 8)
            for sgn in SIGNS:
                p.hexa(DARK, (sgn*.028, 0, 0), (sgn, 0, 0), .013, .006)
    p.prism(PAINT, [(-.615, .155), (-.599, .19), (-.578, .202),
                    (-.562, .194), (-.544, .155)], 'x', -.011, .011)


def reel(p):
    with p.frame(move(0, -.03, -.835)):
        for side in SIGNS:
            p.lathe(PAINT, (0, 0, 0), (side, 0, 0), [(.044, .11), (.055, .11),
                                                      (.059, .106)], 24)
            p.prism(PAINT, [(-.055, .147), (.055, .147), (.031, -.013),
                            (0, -.037), (-.031, -.013)], 'x',
                    side*.065-.006, side*.065+.006)
        p.rod(DARK, (-.045, 0, 0), (.045, 0, 0), .069, 24)
        # Five continuous turns seated on the drum between the cheek plates.
        winding = [(-.04+.08*i/60, -.076*cos(2*pi*i/12), -.076*sin(2*pi*i/12))
                   for i in range(61)]
        p.sweep(RUB, winding, .008, 6)
        p.sweep(RUB, [winding[-1], (.03, -.092, -.005),
                      (0, -.113, -.005), (0, -.14, -.005)], .008, 6)
        p.lathe(BASE, (0, 0, 0), X, [(.069, .064), (.092, .064),
                                     (.101, .052), (.101, .026), (.107, .022)], 24)
        p.rod(METAL, (-.085, 0, 0), (-.067, 0, 0), .024, 12)
        p.bolt((-.085, 0, 0), LEFT, .018, .012)
        p.box(METAL, (0, -.107, -.005), (.113, .016, .054))
        p.ring_solid(METAL, (0, -.14, -.005), Y,
                     [(0, .025), (.008, .025), (.026, .018)], .010, 12)


def lift_boom():
    p = Part()
    p.rod(METAL, (0, 0, 0), (0, .022, 0), .082, 24)
    p.lathe(PAINT, (0, 0, 0), Y, [(.022, .085), (.047, .085), (.057, .073),
                                   (.141, .073), (.153, .085), (.174, .085)], 24)
    p.rod(PAINT, (0, .174, 0), (0, .19, 0), .081, 24)
    for x, z in circle(6, .062, pi/6):
        p.bolt((x, .19, z), Y, .01, .01)
    p.prism(PAINT, [(-.04, .04), (-.891, .10), (-.891, .16), (-.04, .16)],
            'x', -.041, .041, .004)
    p.box(PAINT, (0, .13, -.893), (.09, .075, .014))
    p.box(PAINT, (0, .097, -.078), (.09, .133, .014))
    p.prism(PAINT, [(-.077, .004), (-.235, .057), (-.067, .057)],
            'x', -.012, .012)
    boom_link(p)
    p.sweep(RUB, kit.fillet([(.03, .17, -.044), (.03, .17, -.79),
                             (.03, .036, -.79)], .038, 4), .008, 8)
    for z in (-.17, -.40, -.69):
        p.box(BASE, (.03, .17, z), (.028, .024, .022))
    p.box(PAINT, (0, .104, -.835), (.146, .03, .11), .003)
    reel(p)
    root = obj("Boom", p, at=(0, 0, 0))
    obj("Cable_Out", None, at=(0, -.17, -.84), parent=root)


def switch(direction):
    p = Part()
    p.lathe(DARK, (0, 0, 0), Z, [(-.008, .021), (.003, .021), (.006, .018),
                                  (.008, .011)], 16)
    p.prism(METAL, [(x, direction*y) for x, y in
                    ((-.004, -.011), (.004, -.011), (.004, .001), (.011, .001),
                     (0, .012), (-.011, .001), (-.004, .001))], 'z', .006, .009)
    return p


def pendant_case(p):
    def shape(z, inset):
        edge = [(.034-inset, -.134+inset), (.05-inset, -.118+inset),
                (.05-inset, -.074), (.042-inset, -.027),
                (.042-inset, .037), (.05-inset, .083),
                (.05-inset, .118-inset), (.034-inset, .134-inset)]
        return [(x, y, z) for x, y in edge] + [(-x, y, z) for x, y in reversed(edge)]

    for side in SIGNS:
        p.loft([shape(side*.0015, 0), shape(side*.028, 0), shape(side*.036, .008)], PAINT)
        p.box(RUB, (0, side*.13, 0), (.098, .020, .082), .008)
        for y in (-.10, .10):
            flush(p, (side*.032, y, -.036), FRONT, .005)
        for y in (-.018, .005, .028):
            p.box(RUB, (side*.042, y, 0), (.009, .01, .059), .003)
    p.loft([shape(-.002, .001), shape(.002, .001)], RUB)
    p.loft([shape(.035, .011), shape(.041, .011), shape(.043, .013)], DARK)
    for y in (.055, -.045):
        p.ring_solid(PAINT, (0, y, .042), Z, [(0, .029), (.007, .029),
                                               (.009, .027)], .0225, 16)
    p.lens((0, .112, .045), Z)
    p.rod(METAL, (0, .112, .043), (0, .112, .045), .015, 16)
    # Bent wire hanger between the two rear bumpers.
    path = kit.fillet([(-.016, .054, -.033), (-.016, .054, -.041),
                       (-.016, .098, -.041), (.016, .098, -.041),
                       (.016, .054, -.041), (.016, .054, -.033)], .009, 3)
    p.sweep(METAL, path, .004, 8)
    p.hexa(METAL, (0, .14, 0), Y, .022, .015)
    profile = [(.155, .018)]
    for i in range(5):
        y, r = .155+i*.014, .018-i*.0015
        profile.extend([(y+.008, r), (y+.010, r-.003), (y+.013, r-.003)])
    p.lathe(RUB, (0, 0, 0), Y, profile+[(.24, .009)], 12)


def lift_pendant():
    p = Part()
    pendant_case(p)
    root = obj("Pendant", p, at=(0, 0, 0))
    obj("Up", switch(1), at=(0, .055, .045), parent=root)
    obj("Down", switch(-1), at=(0, -.045, .045), parent=root)
    obj("Lamp", kit.lens_part((0, 0, 0), Z, .009), at=(0, .112, .045), parent=root)
    obj("Cable", None, at=(0, .24, 0), parent=root)
    obj("Hand", None, at=(0, 0, 0), parent=root)


MODELS = {
    "lift_head": lift_head,
    "lift_plate": lift_plate,
    "lift_pit": lift_pit,
    "lift_ground": lift_ground,
    "lift_power": lift_power,
    "lift_boom": lift_boom,
    "lift_pendant": lift_pendant,
}

for name, make in MODELS.items():
    kit.reset()
    make()
    kit.export(name)
