"""Build the captive bell attachment. From the repository root run

blender -b --factory-startup --python-exit-code 1 -P models/rigs/bell-turnover/build.py

Source coordinates are Blender metres relative to the common gimbal centre.
Use the kit constructors that produce rig-kit/output, including their finishes.
"""
import runpy
import sys
from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, radians, sin, tau
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MODELS = HERE.parents[1]
spec = spec_from_file_location("rig_kit", MODELS / "rig-kit/build.py")
kit = module_from_spec(spec)
spec.loader.exec_module(kit)
kit.OUT = HERE
T, R = kit.move, kit.rot
O, X, Y, Z = (0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)
S, D, M, A, G, B = "slate", "deep_slate", "steel", "yellow", "graphite", "rubber"
HUB = (-.55, -1.71, 2.05)
HANDS = (16, 46, 76)
DOG = (.91075, -.034, -.8285)


class Part(kit.Part):
    """Make the kit's primitives accept native XYZ throughout this file."""
    def __init__(self):
        super().__init__()
        self.stack[0] = kit.C4I

    def prism(self, mat, outline, axis, lo, hi, bevel=0):
        # Profiles in this file always list the two remaining axes in XYZ
        # order. The kit expects its X-normal sections in Z,Y order.
        if axis == "x":
            outline = [(z, y) for y, z in outline]
        super().prism(mat, outline, axis, lo, hi, bevel)

    def bolts(self, centre, axis, r, count, size=.009, phase=0):
        n, u, v = kit.basis(axis)
        for k in range(count):
            a = phase + tau*k/count
            site = Vector(centre) + r*(cos(a)*u + sin(a)*v)
            self.rod(M, site-.0005*n, site+.0015*n, size*1.28, 10)
            self.bolt(site+.0015*n, n, size, .65*size)


def node(name, part=None, parent=None, m=Matrix.Identity(4)):
    return kit.obj(name, part, parent=parent, m=kit.C4I @ m @ kit.C4)


def reuse(builder, mapping):
    """Bake individual kit islands into their rigid carriers, retaining pivots.

    Each frame maps the named stock mesh's own workshop coordinates to this
    carrier's Blender frame. The rig has no linked libraries or runtime scales.
    """
    before = set(bpy.data.objects)
    builder()
    for obj in sorted(set(bpy.data.objects) - before, key=lambda o: o.name):
        if obj.type == 'MESH':
            carrier, transform = mapping[obj.name]
            # Transfer material indices before appending the BMesh.
            me = obj.data
            for mat in me.materials:
                if mat.name not in carrier.slots:
                    carrier.slots.append(mat.name)
            slot = [carrier.slots.index(mat.name) for mat in me.materials]
            me.transform(kit.C4 @ carrier.stack[-1] @ transform @ kit.C4I)
            start = len(carrier.bm.faces)
            carrier.bm.from_mesh(me)
            carrier.bm.faces.ensure_lookup_table()
            for face in carrier.bm.faces[start:]:
                face.material_index = slot[face.material_index]
        bpy.data.objects.remove(obj, do_unlink=True)


def bridge():
    fixed, slew, drive = Part(), Part(), Part()
    # Motor against the starboard cheek of the bridge, pinion above the
    # fore-and-aft suspension spars. Only the inner ring turns with the load.
    bearing = T(0, 0, 1.526) @ R(Z, -90) @ R(X, 180) @ Matrix.Scale(.30, 4)
    reuse(kit.slewing_ring, {
        "SlewingRing": (fixed, bearing), "Rotor": (slew, bearing),
        "Pinion": (drive, R(X, 180) @ Matrix.Scale(.30, 4)),
    })
    fixed.ring_solid(M, (0, 0, 1.525), Z, [(0, .152), (.018, .152)], .061, 40)
    fixed.span(S, (-.737, -.078, 1.534), (.737, .078, 1.583), .006)
    for sign in (-1, 1):
        with fixed.frame(R(Z, 90*(1-sign))):
            fixed.span(D, (.657, -.405, 1.526), (.743, .405, 1.586), .005)
            for y in (-.35, .35):
                fixed.box(M, (.70, y, 1.593), (.100, .100, .014))
                fixed.box(S, (.70, y, 1.522), (.083, .094, .018), .003)
                fixed.bolts((.70, y, 1.513), (0, 0, -1), .032, 4, .0065, pi/4)
            for s in (-1, 1):
                with fixed.frame(Matrix.Diagonal((1, s, 1, 1))):
                    fixed.prism(D, [(.475, .072), (.665, .072), (.665, .265)],
                                'z', 1.54, 1.557, .003)
                    fixed.sweep(M, [(.48, .079, 1.558), (.659, .079, 1.558)], .002)
    # The rider's gearbox hangs on a dedicated strut off the stationary
    # bridge. Centre and both drop pads stay free.
    fixed.prism(S, [(-.740, -.394), (-.660, -.394), (-.502, -1.558),
                    (-.502, -1.645), (-.597, -1.645)], 'z', 1.515, 1.581, .005)
    root = node("Bridge", fixed)
    for i, (x, y) in enumerate(((-.7, -.35), (.7, -.35), (.7, .35), (-.7, .35))):
        node(f"Magnet_{i}", parent=root, m=T(x, y, 1.60))
    node("Pinion", drive, root, T(*(bearing @ Vector((0, .426, 0)))))
    control(root)

    slew.lathe(M, (0, 0, 1.382), Z, [(0, .107), (.010, .107), (.022, .085),
                                      (.102, .085), (.103, .105), (.114, .105)], 32)
    slew.box(D, (0, 0, 1.365), (.682, .177, .049), .005)
    # Open forks leave the middle of the near handhold in view.
    for s in (-1, 1):
        with slew.frame(R(Z, 90*(1-s))):
            for x in (-.298, .298):
                slew.prism(S, [(0, 1.444), (1.281, 1.444), (1.396, 1.34),
                               (1.396, .053), (1.334, .053), (1.334, 1.277),
                               (1.233, 1.369), (0, 1.369)], 'x', x-.041, x+.041, .006)
                slew.prism(D, [(1.108, 1.37), (1.336, 1.141), (1.336, 1.285),
                               (1.236, 1.373)], 'x', x-.015, x+.015, .003)
                slew.box(D, (x, 1.365, .088), (.095, .076, .076), .004)
                for z in (.076, .105):
                    slew.bolt((x, 1.402, z), Y)
            slew.prism(S, [(-.339, .070), (.339, .070), (.339, -.012),
                           (.182, -.018), (.089, -.073), (-.089, -.073),
                           (-.182, -.018), (-.339, -.012)],
                       'y', 1.334, 1.393, .005)
            slew.ring_solid(D, (0, 1.324, 0), Y, [(0, .093), (.074, .093),
                                                  (.084, .073)], .034, 32)
            slew.bolts((0, 1.398, 0), Y, .081, 8, .007, pi/8)
            slew.lathe(M, (0, 1.406, 0), Y, [(0, .055), (.012, .055), (.015, .049)], 24)
            for x in (.278, .301):
                slew.sweep(B, [(x, .053, 1.392), (x, .104, 1.367), (x, 1.128, 1.362),
                               (x, 1.237, 1.349), (x, 1.319, 1.275), (x, 1.329, 1.162),
                               (x, 1.329, .155), (x, 1.325, .067),
                               (.18, 1.324, .029), (.065, 1.339, .019)], .006, 8)
    return node("Slew", slew, root)


def support(fixed):
    # Raise the spindle on a haunched seat inside the deck's vertical path.
    # This keeps both pin arcs and the complete support off the inboard rail.
    fixed.prism(D, [(-1.644, 1.560), (-1.550, 1.560), (-1.534, 1.837),
                    (-1.566, 2.065), (-1.644, 2.065)], 'x', -.587, -.513, .005)
    for x in (-.581, -.529):
        fixed.prism(S, [(-1.577, 1.569), (-1.295, 1.569), (-1.295, 1.603),
                        (-1.553, 1.901)], 'x', x-.009, x+.009, .003)
    for z in (1.619, 1.812):
        fixed.box(S, (-.55, -1.642, z), (.089, .013, .044), .003)
        for x in (-.577, -.523):
            fixed.bolt((x, -1.648, z), (0, -1, 0), .007, .005)
    for x in (-.721, -.686):
        fixed.sweep(B, [(x, -.389, 1.548), (x+.127, -1.32, 1.558),
                        (x+.136, -1.375, 1.614), (x+.139, -1.520, 1.785),
                        (x+.139, -1.526, 1.859), (x+.139, -1.514, 1.942),
                        (x+.139, -1.573, 2.013)], .006, 8)
    fixed.box(D, (-.55, -1.602, 2.027), (.109, .093, .129), .006)


def control(root):
    # The same sector, spoke, tie and grip construction as kit.tip_ring.
    # Gear ratio 2:1. Shorter radius, exact pitch and full-size hand grips.
    mount = Part()
    with mount.frame(T(*(-Vector(HUB)))):
        support(mount)
    mount.lathe(D, O, Y, [(.004, .063), (.013, .082), (.084, .082),
                           (.091, .073), (.105, .073)], 32)
    mount.ring_solid(M, O, Y, [(0, .046), (.009, .046)], .026, 24)
    mount.bolts((0, .008, 0), (0, -1, 0), .066, 8, .006, pi/8)
    hub = node("Hub", mount, root, T(*HUB))
    wheel, pins = Part(), Part()
    wheel.rod(M, (0, -.011, 0), (0, .0035, 0), .023, 20)
    with wheel.frame(kit.C4):
        wheel.lathe(D, O, Z, [(.005, .039), (.009, .044), (.041, .044), (.046, .038)], 24)
        wheel.bolts((0, 0, .046), Z, .028, 4, .005, pi/4)
        wheel.lathe(M, (0, 0, .045), Z, [(0, .018), (.008, .018), (.011, .014)], 12)
        kit.arc_bar(wheel, A, .277, .323, .012, .035, 10, 82, 24)
        for a in (20, 72):
            kit.bar_between(wheel, A, kit.polar(.035, a), kit.polar(.295, a), .029, .015, .031)
        kit.bar_between(wheel, A, kit.polar(.189, 20), kit.polar(.189, 72), .019, .017, .029)
    sector = node("Sector", wheel, hub)
    hands = []
    for a in HANDS:
        c = kit.C4 @ kit.polar(.30, a)
        axis = (0, -1, 0)
        pins.lathe(M, c, axis, [(.033, .022), (.040, .022), (.044, .015)], 16)
        pins.lathe(G, c, axis, [(.043, .014), (.047, .017), (.086, .017),
                                (.093, .020), (.097, .020), (.100, .016)], 16)
        for t in (.052, .079):
            pins.torus(B, c+Vector((0, -t, 0)), axis, .0168, .0012, 16, 6)
        hands.append(c+Vector((0, -.068, 0)))
    grips = node("Pins", pins, sector)
    for i, point in enumerate(hands, 1):
        node(f"Hand_{i}", parent=grips, m=T(*point))


def gimbal(slew):
    rake, roll = Part(), Part()
    # Thin open yoke between two fore/aft stub journals. Turn the entire
    # hoop about Y without changing its clearance from the rolling load.
    rake.ring_solid(S, (0, 0, -.046), Z, [(0, 1.307), (.007, 1.315), (.085, 1.315),
                                         (.092, 1.307)], 1.283, 128)
    for z in (-.039, .030):
        rake.ring_solid(D, (0, 0, z), Z, [(0, 1.319), (.009, 1.319)], 1.279, 128)
    for s in (-1, 1):
        with rake.frame(R(Z, 90*(1-s))):
            rake.lathe(D, (0, 1.28, 0), Y, [(0, .064), (.006, .074), (.038, .074),
                                             (.043, .066)], 32)
            rake.rod(M, (0, 1.32, 0), (0, 1.333, 0), .031, 24)
            rake.bolts((0, 1.280, 0), (0, -1, 0), .050, 6, .006)
            # Split bearing seat, with a grease gallery and a bolted cap.
            rake.ring_solid(D, (1.046, 0, 0), X, [(0, .090), (.008, .098), (.028, .098),
                                                  (.034, .088), (.056, .088)], .056, 36)
            rake.ring_solid(M, (1.045, 0, 0), X, [(0, .062), (.010, .062)], .053, 32)
            rake.bolts((1.046, 0, 0), (-1, 0, 0), .079, 8, .0065, pi/8)
            rake.lathe(S, (1.10, 0, 0), X, [(0, .081), (.022, .081), (.133, .067),
                                            (.156, .088), (.190, .088)], 24)
            rake.ring_solid(D, (1.13, 0, 0), X, [(0, .084), (.015, .084)], .073, 24)
            for t in (-1, 1):
                with rake.frame(R(X, 90*(1-t))):
                    rake.prism(S, [(1.15, .060), (1.273, .185), (1.29, .171),
                                   (1.29, .054)], 'z', -.016, .016, .003)
                    rake.box(D, (1.291, .16, 0), (.035, .061, .072), .004)
                    rake.bolt((1.308, .160, 0), X, .009, .005)
            rake.sweep(B, [(1.157, .041, .051), (1.17, .058, .074),
                           (1.217, .075, .081), (1.251, .071, .066),
                           (1.27, .049, .041)], .006, 8)
        with roll.frame(R(Z, 90*(1-s))):
            roll.lathe(D, (.942, 0, 0), X, [(0, .076), (.007, .087), (.018, .087),
                                            (.020, .108), (.069, .108), (.081, .088),
                                            (.084, .059)], 32)
            roll.rod(M, (1.022, 0, 0), (1.099, 0, 0), .051, 32)
            roll.bolts((.942, 0, 0), (-1, 0, 0), .062, 8, .0075, pi/8)
            roll.lathe(M, (.932, 0, 0), X, [(0, .029), (.003, .035), (.012, .035)], 20)
            # The fork toes skirt the slotted slide covers and carry load
            # into the side cheeks of the collar, leaving both guides visible.
            roll.prism(S, [(-.091, -.019), (-.088, -.074), (-.046, -.178),
                           (-.043, -.582), (-.068, -.744), (.068, -.744),
                           (.043, -.582), (.046, -.178), (.088, -.074), (.091, -.019)],
                       'x', .953, 1.002, .005)
            for t in (-1, 1):
                with roll.frame(Matrix.Diagonal((1, t, 1, 1))):
                    roll.prism(D, [(.94, -.79), (.918, -.79), (.933, -.656),
                                   (.954, -.556), (.976, -.52), (1.000, -.594),
                                   (.955, -.771)], 'y', .042, .067, .003)
                    roll.box(S, (.919, .057, -.785), (.047, .043, .023), .003)
                    roll.bolt((.912, .058, -.7735), Z, .006, .004)
                    roll.box(S, (.979, .042, -.372), (.079, .012, .45), .003)
                    roll.prism(D, [(.949, -.107), (.957, -.071), (1.004, -.071),
                                   (1.011, -.142), (.985, -.239), (.951, -.187)],
                               'y', .044, .057, .003)
            roll.ring_solid(M, (1.010, 0, 0), X, [(0, .067), (.009, .067)], .059, 24)
            for t in (-1, 1):
                roll.sweep(B, [(1.006, t*.030, -.042), (1.018, t*.022, -.095),
                               (1.016, t*.018, -.156), (1.012, t*.018, -.53),
                               (.987, t*.019, -.635), (.962, t*.035, -.702),
                               (.941, t*.050, -.736), (.926, t*.052, -.781)], .0075, 8)
            for z in (-.205, -.496):
                roll.box(M, (1.011, 0, z), (.023, .072, .016), .003)
                roll.bolt((1.022, 0, z), X, .006, .004)
    outer = node("Rake", rake, slew)
    inner = node("Roll", roll, outer)
    for i, side in enumerate((-1, 1)):
        node(f"RakeBearing_{i}", parent=outer, m=T(0, side*1.32, 0))
        node(f"Trunnion_{i}", parent=inner, m=T(side*1.045, 0, 0))
    return inner


def race(p):
    # The four cartridge mouths are genuine gaps in an otherwise welded
    # annulus. Each sector has 24 flats and two narrow weld lands. Its faces lie
    # 2 mm inside the lands, tags and housings, which set the collar's height.
    for i in range(4):
        with p.frame(R(Z, 90*i)):
            rings = []
            for k in range(25):
                a = radians(6.5 + 77*k/24)
                rings.append([(r*cos(a), r*sin(a), z) for r, z in
                              ((.880, -.846), (.882, -.848), (.938, -.848), (.940, -.846),
                               (.940, -.794), (.938, -.792), (.882, -.792), (.880, -.794))])
            p.loft(rings, S)
            for a in (10, 25, 45, 65, 80):
                with p.frame(R(Z, a)):
                    p.box(D, (.914, 0, -.846), (.036, .025, .007), .002)
                    p.bolt((.913, 0, -.846), (0, 0, -1), .006, .004)
            for a in (7.5, 82.5):
                with p.frame(R(Z, a)):
                    p.box(D, (.911, 0, -.820), (.052, .016, .060), .001)


def housing(p, i):
    # Four lands flank the radial slot and transverse keyway.
    for s in (-1, 1):
        with p.frame(Matrix.Diagonal((1, s, 1, 1))):
            if s < 0:
                # Recess the ram under a slotted cover at pickup.
                p.span(D, (.881, .064, -.850), (.932, .112, -.840), .001)
                for x0, x1 in ((.881, .897), (.923, .932)):
                    p.span(D, (x0, .0235, -.850), (x1, .065, -.840), .001)
            else:
                # A relieved seat behind the lens keeps the lower edge
                # of the round face visible from the deck.
                p.span(D, (.882, .025, -.829), (.932, .112, -.811), .001)
            p.span(S, (.881, .0235, -.813), (.932, .112, -.790), .001)
            p.span(D, (.882, .083, -.843), (.932, .112, -.811), .002)
            for x in (.883, .931):
                p.span(S, (x-.002, .024, -.842 if s < 0 else -.830),
                       (x+.004, .084, -.810), .001)
            # The dog passes between the two exposed steel guide lips.
            for z in (-.836, -.821):
                p.box(M, (.908, .025, z), (.053, .004, .006), .0005)
            for z in (-.841, -.816):
                p.box(D, (.909, .024, z), (.050, .004, .003), .00025)
            for y in (.034, .078):
                p.bolt((.891, y, -.793), Z, .004, .003)
    # The top web has a viewing port down its centre.
    for x in (.885, .931):
        p.box(S, (x, 0, -.799), (.008, .05, .018), .001)
    # Clevis and barrel share the fixed cartridge. Its travelling rod is
    # baked into the yellow transverse dog below.
    ram, rod = Part(), Part()
    scale = .064
    direction = kit.C4 @ Matrix.Scale(scale, 4)
    cylinder = T(DOG[0], DOG[1]-.66*scale, DOG[2]) @ direction
    reuse(kit.cylinder, {"BaseClevis": (ram, cylinder), "Barrel": (ram, cylinder),
                         "Rod": (rod, direction)})
    p.box(D, (.910, -.075, -.838), (.024, .015, .008), .001)
    for j in (-1, 1):
        p.sweep(B, [(.912, -.061+j*.010, -.825), (.915, -.061+j*.010, -.820),
                    (.921, -.061+j*.010, -.820), (.924, -.061+j*.011, -.826),
                    (.926, -.061+j*.011, -.832), (.929, -.061+j*.011, -.832)], .0012, 6)
    # Pilot on the underside faces up at pickup. Aim it at the eye in
    # unrolled coordinates. A separate lens receives the kit state material.
    # At the far contact the seated lip cuts across the line of sight.
    # Move that pilot onto the outside edge of its cartridge. Maintain
    # the same 16 mm face, aim and radial limit with a shorter bezel.
    far = i == 3
    radius = .928 if far else .908
    lamp = (radius, .055, -.83825 if far else -.8355)
    target = R(Z, -90*i) @ Vector((0, 2.30, -2.23))
    direction = (target-Vector(lamp)).normalized()
    seat = .009 if far else .018
    p.lathe(D, (radius, .055, -.827), (0, 0, -1), [(0, seat), (.004, seat)], 16)
    depth, bezel = (.0045, .0108) if far else (.010, .013)
    p.ring_solid(G, lamp, direction, [(-depth, bezel), (.004, bezel)], .00975, 16)
    lens = Part()
    lens.lathe("red", O, direction, [(.0038, .010), (.006, .010), (.008, .008)], 16)
    rod.box(A, (0, .001, 0), (.008, .008, .0075), .0006)
    rod.rod(M, (-.005, 0, 0), (.005, 0, 0), .0015)
    return ram, rod, lens, lamp


def jaw(parent, i, ram, rod, lens, lamp):
    # One double-acting ram closes the physical key after the intermediate
    # rail has dropped past it. Key stroke .016, rail stroke .0275.
    axes = R(Z, 90*i)
    node(f"Barrel_{i}", ram, parent, axes)
    node(f"Lock_{i}", rod, parent, axes @ T(*DOG))
    node(f"Lens_{i}", lens, parent, axes @ T(*lamp))
    guide = Part()
    for s in (-1, 1):
        with guide.frame(Matrix.Diagonal((1, s, 1, 1))):
            guide.span(M, (.896, .018, -.839), (.933, .0229, -.818), .0006)
            for z in (-.838, -.819):
                guide.box(D, (.914, .022, z), (.033, .0015, .0018), .0003)
    node(f"Guide_{i}", guide, parent, axes)
    # Lower and upper retainers ride both rails. Inside the throat only
    # the 32 mm split blade advances. The transverse head stays outside.
    head = Part()
    head.span(A, (.921, -.0177, -.845), (.933, .0177, -.812), .0007)
    for z in (-.8405, -.8165):
        head.box(A, (.927, 0, z), (.010, .043, .002), .0003)
    head.box(D, (.920, 0, -.8285), (.003, .024, .004), .0004)
    for y in (-.011, .011):
        head.bolt((.927, y, -.812), Z, .0023, .0017)
    slide = node(f"Slide_{i}", head, parent, axes)
    for suffix, s in (("Near", -1), ("Far", 1)):
        pad = Part()
        with pad.frame(T(0, 0, -.8285) @ Matrix.Diagonal((1, 1, s, 1))):
            pad.prism(A, [(.880, .005), (.882, .003), (.921, .003),
                          (.921, .011), (.881, .011), (.880, .010)],
                      'y', -.016, .016)
            pad.box(B, (.9045, 0, .01175), (.003, .032, .0015))
            pad.box(M, (.918, 0, .011), (.005, .019, .0006))
        node(f"Pad{suffix}_{i}", pad, slide)


def collar(roll):
    raceway = Part()
    race(raceway)
    cartridges = []
    for i in range(4):
        with raceway.frame(R(Z, 90*i)):
            cartridges.append(housing(raceway, i))
    collar = node("Collar", raceway, roll)
    for i, parts in enumerate(cartridges):
        jaw(collar, i, *parts)


def finish():
    # The sharp edges and area-weighted normals from knee_build.skin,
    # retaining the kit's plain, single-sided rig finishes.
    for obj in bpy.context.scene.objects:
        if obj.type != 'MESH':
            continue
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.normal_update()
        for face in bm.faces:
            face.smooth = True
        for edge in bm.edges:
            edge.smooth = edge.is_manifold and edge.calc_face_angle() < .53
        bm.to_mesh(obj.data)
        bm.free()
        mod = obj.modifiers.new("Weighted", 'WEIGHTED_NORMAL')
        mod.keep_sharp, mod.weight, mod.mode = True, 75, 'FACE_AREA_WITH_ANGLE'
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.context.view_layer.objects.active = None
    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.scene.render.filepath = "//"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.view_layer.update()


if __name__ == "__main__":
    kit.PALETTE["red"] = ("f04830", 0, .3, 1.2)
    kit.reset()
    collar(gimbal(bridge()))
    finish()
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "bell-turnover.blend"),
                                relative_remap=False, compress=True)
    kit.export("bell-turnover")
    print(len(bpy.context.scene.objects), "nodes", kit.triangles(), "triangles")
    # Factory browser history can retain a local directory. Scrub the saved file.
    sys.argv = ["blender", "--", str(HERE / "bell-turnover.blend")]
    runpy.run_path(str(MODELS / "tools/blend_clean.py"))
