import sys
from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.dont_write_bytecode = True
s = spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit/build.py"); kit = module_from_spec(s); s.loader.exec_module(kit)
kit.OUT = HERE/"output"; Part, obj, move, rot = kit.Part, kit.obj, kit.move, kit.rot

UP = (0, 1, 0)
SIDES = (-1, 1)


# Shop dimensions in millimetres.
def mm(*values):
    return tuple(v / 1000 for v in values)


def profile(points):
    return [mm(*point) for point in points]


def plate(p, mat, x, y, z, bevel=0):
    p.span(mat, mm(min(x), min(y), min(z)), mm(max(x), max(y), max(z)), bevel/1000)


def screw(p, centre, r, axis=UP, proud=1):
    def at(d):
        return mm(*(v + d*a for v, a in zip(centre, axis)))
    p.rod("steel", at(-2), at(proud), r/1000, 6)


def bead(p, mat, a, b, r=4):
    p.sweep(mat, [mm(*a), mm(*b)], r/1000, 6)


def frame(p, mat, x, z, width, bottom, top, bevel):
    for d in SIDES:
        u, v = x-width, z-width
        for outline in ([(d*u, -v), (d*x, -z), (d*x, z), (d*u, v)],
                        [(-u, d*v), (-x, d*z), (x, d*z), (u, d*v)]):
            p.prism(mat, profile(outline), 'y', bottom/1000, top/1000, bevel/1000)


def bolt_circle(p, y, radius, direction, r, h):
    for i in range(6):
        a = i*pi/3
        p.bolt(mm(radius*cos(a), y, radius*sin(a)), (0, direction, 0), r/1000, h/1000)


def ram(p):
    p.rod("steel", (0, -.32, 0), (0, .67, 0), .05, 32)
    p.lathe("yellow", (0, 0, 0), UP, profile([
        (632, 58), (634, 60), (649.7, 60), (650, 60.3),
        (650, 78), (652, 80), (663, 80), (665, 78)]), 24)
    bolt_circle(p, 650, 70, -1, 8, 9)


def girder(p):
    for y in (664, 806):
        plate(p, "yellow", (-98, 98), (y, y+20), (-348, 348), 2)
    frame(p, "yellow", 98, 348, 10, 825, 842, 2)
    for d in SIDES:
        plate(p, "yellow", (58*d, 70*d), (683, 807), (-340, 340), 2)
        plate(p, "steel", (97*d, 99*d), (810, 822), (-300, 300))
        plate(p, "yellow", (-94, 94), (683, 807), (330*d, 342*d), 2)
        for x in (-70, 70):
            for y in (705, 785):
                p.bolt(mm(x, y, 342*d), (0, 0, d), .011, .008)
        rib = profile([(d*x, y) for x, y in [
            (69, 683), (84, 683), (94, 693), (94, 797), (84, 807), (69, 807)]])
        start = -331
        for z in (-290, -190, -95, 0, 95, 190, 290):
            p.prism("yellow", rib, 'z', (z-5)/1000, (z+5)/1000, 0)
            bead(p, "yellow", (70*d, 684, start), (70*d, 684, z-4))
            start = z+4
        bead(p, "yellow", (70*d, 684, start), (70*d, 684, 331))


def pad():
    p = Part()
    plate(p, "rubber", (-86, 86), (0, 20), (-336, 336), 2)
    for i in range(-3, 4):
        plate(p, "rubber", (-86, 86), (17, 25), (96*i-45, 96*i+45), 2.5)
    return p


def gland(p):
    for mat, rings, n in [
        ("steel", [(-281, 86), (-267, 86), (-266, 85)], 24),
        ("yellow", [(-267, 64), (-250, 64), (-248, 62)], 24),
        ("rubber", [(-249, 66), (-247, 68), (-234, 68), (-232, 66)], 32)
    ]:
        p.ring_solid(mat, (0, 0, 0), UP, profile(rings), .0505, n)
    bolt_circle(p, -266, 75.5, 1, 7.5, 6)


def shaft(p, inward):
    frame(p, "steel", 120, 370, 11, -20, 1, 0)
    frame(p, "yellow", 150, 400, 30, -20, 3, 2)
    plate(p, "deep_slate", (-115, 115), (-299, -280), (-365, 365))
    for d in SIDES:
        for z in (-385, -130, 130, 385):
            screw(p, (135*d, 3, z), 8, proud=.8)
        plate(p, "slate", (110*d, 122*d), (-300, -16), (-360, 360))
        plate(p, "slate", (-122, 122), (-300, -16), (360*d, 372*d))
        for y in (-50, -250):
            screw(p, (0, y, 360*d), 6, (0, 0, -d))
            for z in (-320, -80, 80, 320):
                screw(p, (110*d, y, z), 6, (-d, 0, 0))
        for z in (-240, 240):
            plate(p, "steel", (108.5*d, 112*d), (-275, -30), (z-15, z+15))
        for z in (-360, 360):
            bead(p, "slate", (110*d, -281, z), (110*d, -16, z), 3.5)
        bead(p, "deep_slate", (110*d, -280, -360), (110*d, -280, 360))
        bead(p, "deep_slate", (-110, -280, 360*d), (110, -280, 360*d))
        with p.frame(move(0, 0, .24*d)):
            gland(p)
        p.hexa("steel", mm(0, -262, 144*d), (0, 0, d), .012, .010)
    plate(p, "graphite", (-15, 15), (-281, -247), (-15, 15), 2)
    p.rod("steel", mm(0, -262, -178), mm(0, -262, 178), .007, 12)
    p.rod("steel", mm(0, -262, 0), mm(111*inward, -262, 0), .007, 12)
    p.hexa("steel", mm(100*inward, -262, 0), (inward, 0, 0), .012, .010)


def cover(p):
    # Turn the same plate pattern across the head of the T.
    for bar, joints, start, end in [
        (False, [-2880, -2330, -1780, -1230, -600], -3430, -92),
        (True, [-100, 100], -638, 638)
    ]:
        with p.frame(rot(UP, 90 if bar else 0)):
            edge = start
            for joint in joints:
                plate(p, "deck", (-88, 88), (-26, 4), (edge, joint-2), 2)
                edge = joint+2
                for d in SIDES:
                    for x in (-68, 68):
                        screw(p, (x, 4, joint+36*d), 9)
                    if not bar or joint*d > 0:
                        z = joint+107*d
                        plate(p, "deep_slate", (-31, 31), (2, 5), (z-8, z+8))
            plate(p, "deck", (-88, 88), (-26, 4), (edge, end), 2)
    for d in SIDES:
        plate(p, "steel", (88*d, 100*d), (-30, 3), (-3430, -100))
        plate(p, "steel", (100*d, 637*d), (-30, 3), (-100, -88))
    plate(p, "steel", (-637, 637), (-30, 3), (88, 100))


def pedal(ground):
    plate(ground, "deep_slate", (-115, 115), (0, 10), (-948, -652), 2)
    cheek = profile([(-945, 9), (-945, 26), (-944, 30), (-941, 33),
                     (-937, 34), (-664, 48), (-660, 47), (-656, 44),
                     (-655, 40), (-655, 9)])
    for lo in (-112, 104):
        ground.prism("slate", cheek, 'x', lo/1000, (lo+8)/1000, .001)
    ground.rod("steel", mm(-113, 20, -925), mm(113, 20, -925), .005, 16)
    ground.rod("rubber", mm(0, 9, -700), mm(0, 20.5, -700), .012, 16)

    p = Part()
    with p.frame(rot((1, 0, 0), -5)):
        fold = [(6, -3), (249, -3), (249, -11), (255, -11),
                (255, -2), (254, 1), (252, 2.6), (250, 3), (6, 3)]
        p.prism("yellow", profile(fold), 'x', -.098, .098, .001)
        p.ring_solid("yellow", (0, 0, 0), (1, 0, 0),
                     profile([(-98, 9), (98, 9)]), .0052, 20)
        for z in (50, 90, 130, 170, 230):
            plate(p, "rubber", (-80, 80), (2, 4.5), (z-5, z+5), .5)
    obj("Pedal", p, at=mm(0, 20, -925))


def chest_stands():
    ground = Part()
    cover(ground)
    pedal(ground)
    for d, side in [(-1, "L"), (1, "R")]:
        with ground.frame(move(.787*d, 0, 0)):
            shaft(ground, -d)
        p = Part()
        girder(p)
        for z in (-.24, .24):
            with p.frame(move(0, 0, z)):
                ram(p)
        stand = obj("Stand_"+side, p, at=(.787*d, 0, 0))
        obj("Pad_"+side, pad(), at=(0, .825, 0), parent=stand)
        obj("Seat_"+side, None, at=(0, .85, 0), parent=stand)
    obj("Ground", ground)


def test_stud():
    p = Part()
    origin = (0, 0, 0)
    # One turning, including the recessed annulus on the jaw face.
    p.lathe("steel", origin, UP, profile([
        (0, 13), (.268, 14), (1, 14.732), (2, 15),
        (7.7, 15), (8, 15), (8, 13.5),
        (6.5, 13.5), (6.5, 10.5), (8, 10.5),
        (8, 9), (8.3, 9),
        (29.7, 9), (30, 9), (30, 9.3), (30, 27.7),
        (30.3, 28), (35.7, 28), (36, 27.7), (36, 9.3),
        (36, 9), (36.3, 9), (105, 9)]), 32)
    p.ring_solid("graphite", origin, UP, profile([(6.5, 13.5), (8, 13.5)]), .0105, 32)
    half = [(8, 13), (29, 11.5), (36, 11.5), (50, 13),
            (56, 13), (58.83, 11.83), (60, 9)]
    grip = [(-z, r) for z, r in reversed(half)] + half
    p.lathe("yellow", (0, .11, 0), (0, 0, 1), profile(grip), 24)
    p.rod("steel", mm(-13.3, 110, 0), mm(13.3, 110, 0), .003, 16)
    obj("Stud", p)

    socket = Part()
    socket.lathe("slate", origin, UP, profile([
        (0, 29.5), (1.5, 31), (32.5, 31), (34, 29.5),
        (34, 19.3), (34, 19), (3, 19)]), 32)
    socket.ring_solid("steel", origin, UP, profile([(2, 19.2), (33, 19.2)]), .016, 32)
    obj("Socket", socket, at=(.12, 0, 0))


for name, make in {"chest_stands": chest_stands, "test_stud": test_stud}.items():
    kit.reset()
    make()
    kit.export(name)
