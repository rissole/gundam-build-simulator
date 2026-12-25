"""C1 crane teleporter. Metres, Y up, player approaches from +Z."""
import importlib.util
import sys
from math import asin, cos, degrees, radians, sin, tau
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("rig_kit", HERE.parent/"rig-kit"/"build.py")
kit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kit)
Part, obj, V, rot = kit.Part, kit.obj, kit.V, kit.rot
kit.OUT = HERE/"output"
kit.PALETTE.update(gunmetal=("31363e", .3, .45, 0), copper=("aa6840", 1, .38, 0),
                   steel=("b3b9bf", .85, .32, 0), deck=("465359", .55, .52, 0),
                   glow=("f08a10", 0, .26, 1.0),
                   glass=("c96f0c", 0, .21, .75))

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
O = (0, 0, 0)
POSTS = (-72, -24, 24, 72)
BUTTON = (0, 1.176, -.462)
TILT = rot(X, 50)


def lamp_materials():
    # Keep the amber in the emitted light. A dark reflective base leaves
    # headroom for the workshop lighting and the glass highlights.
    for paint in ("glow", "glass"):
        mat = kit.MATS[paint]
        shader = mat.node_tree.nodes["Principled BSDF"]
        alpha = .64 if paint == "glass" else 1
        mat.diffuse_color = (*[c*.24 for c in mat.diffuse_color[:3]], alpha)
        shader.inputs["Base Color"].default_value = (*mat.diffuse_color[:3], 1)
        if paint == "glass":
            mat.surface_render_method = "BLENDED"
            shader.inputs["Alpha"].default_value = alpha

    # A lower drive on the same paint for the tread gaps and filaments.
    dim = kit.MATS["glow"].copy()
    dim.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .39
    return dim


def polar(a, r, y):
    t = radians(a)
    return V(r*sin(t), y, -r*cos(t))


def station(a, r, y=0):
    # Local X follows the rail and local +Z points into the pad.
    return kit.move(*polar(a, r, y)) @ rot(Y, -a)


def turned(p, paint, section, n, *, bore=False, curved=()):
    """Turn an (r, y) section. Keep the shoulders sharp at selected bands."""
    circles = [[polar(i*360/n, r, y) for i in range(n)] for r, y in section]
    first = len(p.bm.faces)
    p.loft(circles, paint, closed=bore)
    if curved:
        p.bm.faces.ensure_lookup_table()
        for j in curved:
            for i in range(n):
                p.bm.faces[first + j*n + i].smooth = True


def casting(p, paint, levels):
    """Stack octagons given as (height, half width, half depth, clipped corner)."""
    def ring(y, x, z, c):
        return [(u, y, v) for u, v in
                [(-x+c, -z), (x-c, -z), (x, -z+c), (x, z-c),
                 (x-c, z), (-x+c, z), (-x, z-c), (-x, -z+c)]]
    p.loft([ring(*level) for level in levels], paint)


def pad(p, floor):
    # One rolled channel with a rebate for the underside of the glass.
    turned(p, "gunmetal", [
        (.474, .020), (.577, .020), (.580, .023), (.580, .032),
        (.500, .032), (.500, .104), (.580, .104), (.580, .110),
        (.576, .116), (.566, .120), (.480, .120), (.480, .108), (.474, .108)
    ], 48, bore=True, curved=(2, 4, 6, 8, 10, 12))
    for a in (-140, 140):
        p.lathe("gunmetal", polar(a, .518, 0), Y,
                [(0, .036), (.006, .041), (.023, .032)], 8)
    turned(floor, "glow", [(.478, .101), (.478, .110)], 48, curved=(0,))


def treads(p):
    turned(p, "deck", [(.074, .109), (.074, .117), (.071, .120)], 24, curved=(0,))
    p.bolt((0, .120, 0), Y, .009, .0008)
    # The square edges of adjacent pieces are parallel, 8 mm either side of
    # the radial seam. A constant angle would pinch the inside of each gap.
    for count, ri, ro, phase, cuts in [(8, .090, .210, 0, 4),
                                       (12, .226, .342, 15, 3),
                                       (16, .358, .474, 0, 3)]:
        half = 180/count
        for i in range(count):
            centre = phase + 2*half*i

            def outline(y, bevel):
                points = []
                for radius, sign in ((ro-bevel, 1), (ri+bevel, -1)):
                    arc = half - degrees(asin((.008+bevel)/radius))
                    points.extend(polar(centre + sign*arc*(2*j/cuts-1), radius, y)
                                  for j in range(cuts+1))
                return points

            p.loft([outline(.109, 0), outline(.117, 0), outline(.120, .003)], "deck")
            p.bolt(polar(centre, (ri+ro)*.5, .120), Y, .008, .0008)


def sector(p, paint, start, end, cuts, section):
    p.loft([[polar(start+(end-start)*i/cuts, r, y) for r, y in section]
            for i in range(cuts+1)], paint)


def winding(p, start, end, cuts):
    # Six half-round wire crowns on a common buried backing. Share the
    # valleys, smoothing across each crown but never between turns.
    pitch = .070/6
    radius = pitch/2
    root = .568-radius
    profile = [(.495, .033), (root, .033)]
    for i in range(6):
        mid = .033 + (i+.5)*pitch
        for j in (-1, 0, 1, 2):
            t = j*tau/8
            profile.append((root+radius*cos(t), mid+radius*sin(t)))
    profile.append((.495, .103))
    first = len(p.bm.faces)
    sector(p, "copper", start, end, cuts, profile)
    p.bm.faces.ensure_lookup_table()
    for k in range(cuts):
        for i in range(6):
            for j in (3, 4):
                p.bm.faces[first+k*len(profile)+4*i+j].smooth = True


def rim(p, windows):
    for i in range(7):
        a = 96 + i*24
        if i % 2:
            winding(p, a, a+24, 3)
        else:
            sector(p, "graphite", a, a+24, 3, [
                (.495, .031), (.575, .031), (.575, .046), (.561, .046),
                (.561, .090), (.575, .090), (.575, .105), (.495, .105)])
            sector(windows, "glass", a+1.5, a+22.5, 3, [
                (.552, .044), (.570, .044), (.570, .092), (.552, .092)])
    # The rear gland fills the remaining eight degrees on either side of
    # zero. Omit the copper buried in that casting.
    for a, b in ((-72, -24), (24, 72)):
        winding(p, a+16, b-16, 2)
    winding(p, 88, 96, 1)
    winding(p, -96, -88, 1)

    for i in range(8):
        with p.frame(station(96+i*24, .576)):
            p.prism("steel", [(-.0145, .024), (.0145, .024), (.0175, .027),
                              (.0175, .108), (.0145, .111), (-.0145, .111),
                              (-.0175, .108), (-.0175, .027)], "z", -.003, .003)
            for y in (.042, .094):
                p.bolt((0, y, -.003), (0, 0, -1), .0065, .004)


def post(p, tubes, angle):
    with p.frame(station(angle, .530)):
        # Broad plinth below the tread, clipped shoulders above it. Even at
        # 72 degrees the inside corner of the shoulder stops at z = -72 mm.
        casting(p, "gunmetal", [(0, .095, .070, .020), (.050, .095, .070, .020),
                                (.055, .090, .065, .017), (.055, .084, .062, .025),
                                (.178, .084, .062, .025), (.186, .076, .054, .020)])
        # The sockets face one another and lap the ends of the cage.
        for y, sign in ((.180, 1), (1.070, -1)):
            p.lathe("gunmetal", (0, y, 0), (0, sign, 0),
                    [(-.004, .070), (.014, .075), (.034, .075), (.042, .069)], 12)
        for j in range(4):
            a = 45 + j*90
            p.rod("steel", polar(a, .063, .218), polar(a, .063, 1.032), .006, 8)
        for y in (.4025, .8475):
            turned(p, "steel", [(.071, y-.006), (.071, y+.006),
                                (.058, y+.006), (.058, y-.006)], 12,
                   bore=True, curved=(0, 2))
        for y in (.538, .693):
            p.rod("gunmetal", (0, y, 0), (0, y+.019, 0), .075, 12)
        coil = [(.065, .555)]
        pitch = .140/7
        for j in range(7):
            mid = .555 + (j+.5)*pitch
            coil.extend([(.074, mid-.003), (.074, mid+.003), (.065, mid+pitch/2)])
        turned(p, "copper", coil, 10, curved=range(1, 21, 3))
    for side in (-1, 1):
        x, y, z = polar(angle+side*degrees(.122/.542), .542, .032)
        p.anchor(x, y, z)
        p.rod("steel", (x, .053, z), (x, .060, z), .010, 8)
    tubes.rod("glass", polar(angle, .530, .180), polar(angle, .530, 1.070), .050, 16)
    tubes.rod("glow", polar(angle, .530, .190), polar(angle, .530, 1.060), .012, 10)


def saddle(p, half_length, width, depth, bolt_xs):
    # Two cast halves, with a 4 mm parting line through the projecting ears.
    # The rail passes through the centre of both.
    for side in (1, -1):
        section = [(width, .002), (width, .014), (.043, .014),
                   (.037, .032), (.024, depth), (-.024, depth),
                   (-.037, .032), (-.043, .014), (-width, .014), (-width, .002)]
        p.prism("gunmetal", [(z, side*y) for z, y in section], "x",
                -half_length, half_length)
    for x in bolt_xs:
        for z in (width-.010, .010-width):
            p.hexa("steel", (x, .014, z), Y, .008, .007, embed=.032)


def rail(p):
    # Circular tube swept through 156 degrees. Turn down the last 25 mm
    # of each end to close the tube with a shallow spun cap.
    def section(a, extension, radius):
        m = station(a, .530, 1.120)
        # Recess the buried run through the button clamp. The full 38 mm
        # tube otherwise grazes the back of the well near its two sides.
        if abs(a) < 15:
            m = kit.move(0, 0, -.010) @ m
        return [m @ V(extension, radius*cos(i*tau/12), radius*sin(i*tau/12))
                for i in range(12)]

    cap = [(.012, .033), (.021, .022), (.025, .009)]
    rings = [section(-78, -d, r) for d, r in reversed(cap)]
    rings += [section(-78+i*156/22, 0, .038) for i in range(23)]
    rings += [section(78, d, r) for d, r in cap]
    p.loft(rings, "steel", smooth=True)
    for a in POSTS:
        with p.frame(station(a, .530, 1.120)):
            saddle(p, .027, .064, .053, (0,))


def control(p, glass):
    with p.frame(kit.move(*BUTTON) @ TILT):
        # Split the saddle parallel to the button face. Its forward half
        # ends at -47 mm, and the four bolts lie outside the 103 mm bore
        # exclusion even at their innermost corners (114 - 8 = 106 mm).
        with p.frame(kit.move(0, -.094, 0)):
            saddle(p, .125, .063, .047, (-.114, .114))
        # Solid back, then a full depth cylindrical well. Even when pressed
        # the glass skirt ends at -44 mm, 6 mm clear of the back.
        turned(p, "gunmetal", [(.058, -.119), (.130, -.068), (.130, -.050)],
               32, curved=(0, 1))
        turned(p, "gunmetal", [(.130, -.050), (.130, -.009), (.142, -.005),
                               (.142, .010), (.137, .015), (.106, .015),
                               (.106, -.050)], 32, bore=True, curved=(0, 2, 5))
        turned(p, "graphite", [(.121, .014), (.121, .019),
                               (.115, .019), (.115, .014)], 32, bore=True, curved=(0,))
        turned(p, "steel", [(.116, .013), (.116, .027), (.113, .030),
                            (.105, .030), (.105, .013)], 32, bore=True, curved=(0, 3))
        for i in range(8):
            p.bolt(polar(22.5+i*45, .130, .015), Y, .008, .006)

    glass.rod("glow", (0, -.055, 0), (0, -.029, 0), .030, 12)
    turned(glass, "glow", [(.100, -.030), (.100, .010), (.096, .015),
                           (.080, .018), (.075, .022), (.070, .019),
                           (.045, .021), (.024, .022)], 32, curved=(0, 1, 2, 5, 6))


def wiring(p):
    # Two parallel hoses, the upper taking the longer bend around the elbow.
    with p.frame(station(-24, .530)):
        for s in (-1, 1):
            end_x = -.013*s
            p.sweep("rubber", [(.180, 1.130+.013*s, -.002),
                               (.138, 1.130+.013*s, -.023),
                               (.093, 1.130+.013*s, -.062),
                               (.052, 1.128+.013*s, -.084),
                               (.026-.009*s, 1.112+.009*s, -.090),
                               (.005-.012*s, 1.089+.005*s, -.090),
                               (end_x, 1.062, -.090), (end_x, .156, -.090)], .010, 8)
            p.hexa("steel", (end_x, .164, -.090), Y, .012, .012)
        with p.frame(kit.move(0, 0, -.080)):
            casting(p, "gunmetal", [(.114, .037, .027, .007), (.158, .037, .027, .007),
                                    (.164, .031, .021, .005)])
        # The folded clips bite into the two cage hoops and the upper socket.
        for y in (.4025, .8475, 1.050):
            p.prism("steel", [(-.030, -.054), (-.030, -.095), (-.023, -.105),
                              (.023, -.105), (.030, -.095), (.030, -.054),
                              (.025, -.054), (.025, -.093), (.020, -.1005),
                              (-.020, -.1005), (-.025, -.093), (-.025, -.054)],
                    "y", y-.006, y+.006)

    with p.frame(kit.move(0, 0, -.553)):
        casting(p, "gunmetal", [(.031, .077, .042, .009), (.098, .077, .042, .009),
                                (.105, .070, .035, .006)])
    for x in (-.036, .036):
        p.hexa("steel", (x, .070, -.595), (0, 0, -1), .021, .005)


def duct(p):
    # Rolled ramps at both sides. The rubber tongues bridge the 6 mm joints.
    cover = [(-.120, 0), (-.120, .005), (-.081, .0294),
             (.081, .0294), (.120, .005), (.120, 0)]
    for i in range(4):
        z = -.640 - .500*i
        near = [(x, y, z-(.003 if i else 0)) for x, y in cover]
        far = [(x, y, z-.500+(.268*x if i == 3 else .003)) for x, y in cover]
        p.loft([near, far], "gunmetal")
        for side in (-1, 1):
            p.bolt((.060*side, .0294, z-.250), Y, .009, .0006)
        if i:
            p.prism("rubber", [(-.112, .001), (-.112, .006), (-.080, .025),
                               (.080, .025), (.112, .006), (.112, .001)],
                    "z", z-.012, z+.012)

    def mouth(z, w, h):
        return [(-w, .017, z), (-w, h-.008, z), (.009-w, h, z),
                (w-.009, h, z), (w, h-.008, z), (w, .017, z)]

    p.loft([mouth(-.640, .076, .098), mouth(-.685, .076, .098),
            mouth(-.800, .068, .0294)], "gunmetal")
    for x in (-.036, .036):
        p.sweep("rubber", [(x, .070, -.560), (x, .070, -.606),
                           (x, .067, -.629), (x, .058, -.650),
                           (x, .042, -.665), (x, .023, -.674)], .012, 8)
        p.hexa("steel", (x, .062, -.640), Z, .020, .006)


def teleporter():
    dim = lamp_materials()
    p, floor, windows, tubes, glass, cover = (Part() for _ in range(6))
    pad(p, floor)
    rim(p, windows)
    treads(p)
    for a in POSTS:
        post(p, tubes, a)
    rail(p)
    control(p, glass)
    wiring(p)
    duct(cover)

    root = obj("CraneTeleporter", p)
    floor_node = obj("Lamp_Floor", floor, O, root)
    floor_node.data.materials[floor.slots.index("glow")] = dim
    obj("Lamp_Rim", windows, O, root)
    post_node = obj("Lamp_Posts", tubes, O, root)
    post_node.data.materials[tubes.slots.index("glow")] = dim
    button = obj("Button", glass, BUTTON, root, TILT)
    obj("Hand", None, (0, .022, 0), button)
    obj("Duct", cover, O, root)


if __name__ == "__main__":
    kit.reset()
    teleporter()
    kit.bpy.context.view_layer.update()
    kit.export("crane_teleporter")
    loose = {"__file__": str(HERE.parent/"rig-kit"/"check.py"), "__name__": "kit_check"}
    exec(compile(Path(loose["__file__"]).read_text().split("\ndef main():", 1)[0],
                 "check", "exec"), loose)
    got = loose["check"](kit.OUT/"crane_teleporter.glb")
    print("SOLID" if got["ok"] else "NO  loose", got["loose"])
