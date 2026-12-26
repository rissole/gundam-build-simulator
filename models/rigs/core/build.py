"""Run from the repository root with blender -b --factory-startup --python-exit-code 1 -P models/rigs/core/build.py"""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from math import asin, cos, pi, radians, sin
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location("rig_kit", HERE.parents[1] / "rig-kit/build.py")
kit = module_from_spec(spec)
spec.loader.exec_module(kit)
kit.OUT = HERE / "output"
Part, obj, move, rot = kit.Part, kit.obj, kit.move, kit.rot
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
ARM_Z = (-.35, .75)


def transfer(part, source, adapt):
    """Copy whole selected islands, including the kit's bevels, shading and material slots."""
    mesh = source.data
    edges = [[] for v in mesh.vertices]
    for e in mesh.edges:
        a, b = e.vertices
        edges[a].append(b)
        edges[b].append(a)
    points = [(v.co.x, v.co.z, -v.co.y) for v in mesh.vertices]
    mapping = {}
    for i in range(len(points)):
        if i in mapping:
            continue
        group, stack = {i}, [i]
        while stack:
            for j in edges[stack.pop()]:
                if j not in group:
                    stack.append(j)
                    group.add(j)
        bounds = [(min(c), max(c)) for c in zip(*(points[j] for j in group))]
        transform = adapt(*bounds)
        for j in group:
            if transform:
                v = part.stack[-1] @ Vector(transform(*points[j]))
                mapping[j] = part.bm.verts.new(kit.xyz(v))
            else:
                mapping[j] = None
    if adapt is barrel_shape and "slate" not in part.slots:
        part.slots.append("slate")
    bore = []
    for poly in mesh.polygons:
        verts = [mapping[j] for j in poly.vertices]
        if verts[0] is None:
            continue
        if adapt is barrel_shape and len(verts) == 20:
            # Retain the kit shell but open both caps for the sliding piston.
            center = sum((v.co for v in verts), Vector())/len(verts)
            inside = [part.bm.verts.new(center + (v.co-center)*(.032/.045)) for v in verts]
            bore.append(inside)
            for i in range(len(verts)):
                f = part.bm.faces.new((verts[i-1], verts[i], inside[i], inside[i-1]))
                f.material_index = part.slots.index("slate")
            continue
        face = part.bm.faces.new(verts)
        face.smooth = poly.use_smooth
        mat = mesh.materials[poly.material_index].name
        if mat == "yellow":
            mat = "slate"
        if mat not in part.slots:
            part.slots.append(mat)
        face.material_index = part.slots.index(mat)

    if adapt is barrel_shape:
        a, b = bore
        b = [min(b, key=lambda w: (w.co.xy-v.co.xy).length) for v in a]
        for i in range(len(a)):
            f = part.bm.faces.new((a[i-1], a[i], b[i], b[i-1]))
            f.material_index = part.slots.index("slate")


def barrel_shape(x, y, z):
    # Turn the kit barrel upright. Keep the foot, stretch the barrel and
    # its four through-studs. Replace the clevis and head with rail mount and bored gland.
    a, b = (round(-v, 5) for v in reversed(z))
    if (a, b) == (.141, .413):
        return lambda x, y, z: (x*45/46, -.666 + (-z-.141)*.93/.272, y*45/46)
    if (a, b) == (.085, .14):
        return lambda x, y, z: (x, -.71 + (-z-.085)*.05/.055, y)
    if (a, b) == (.088, .458):
        return lambda x, y, z: (x, -.68 + (-z-.088)*.958/.37, y)


def rod_shape(x, y, z):
    if round(z[1]-z[0], 4) == .52:
        return lambda x, y, z: (x*30/22, .3998-(z-.03)*.8/.52, y*30/22)


def bored(p, mat, x0, x1, z0, z1, bottom, top, radius, bevel):
    """Broken-edge rectangular flange, with a clear vertical bearing bore at 0,0."""
    def section(h, d):
        left, right, front, back = x0+d, x1-d, z0+d, z1-d
        c = .005 - d*.5
        points = [(right, 0), (right, back*.55), (right, back-c), (right-c, back),
                  (0, back), (left*.55, back), (left+c, back), (left, back-c),
                  (left, 0), (left, front*.55), (left, front+c), (left+c, front),
                  (0, front), (right*.55, front), (right-c, front), (right, front+c)]
        return [(x, h, z) for x, z in points]
    def hole(h):
        return [(radius*cos(i*pi/8), h, radius*sin(i*pi/8)) for i in range(16)]
    p.loft([hole(bottom), section(bottom, bevel), section(bottom+bevel, 0),
            section(top-bevel, 0), section(top, bevel), hole(top)], mat, closed=True)


def sleeve(p):
    transfer(p, bpy.data.objects["Barrel"], barrel_shape)
    bored(p, "slate", -.056, .056, -.056, .056, .26, .28, .032, .002)
    p.ring_solid("deep_slate", (0, 0, 0), Y, [(.279, .042), (.292, .042), (.296, .039)], .032, 20)
    p.ring_solid("rubber", (0, 0, 0), Y, [(.295, .036), (.3, .036)], .031, 20)
    for s in (-1, 1):
        for t in (-1, 1):
            for h in (.28, -.66):
                p.bolt((s*.046, h, t*.046), Y, .009, .008)
    # Rail face at local x=.17. Welded shelf with twin triangular gussets.
    p.span("deep_slate", (.154, -.709, -.102), (.17, -.591, .102), .002)
    p.span("slate", (.048, -.704, -.055), (.157, -.688, .055), .002)
    for s in (-1, 1):
        for h in (-.685, -.616):
            p.bolt((.154, h, s*.08), (-1, 0, 0), .012, .009)
        p.prism("slate", [(.052, -.69), (.156, -.69), (.156, -.602), (.135, -.602),
                          (.052, -.659)], 'z', s*.039-.007, s*.039+.007, .0015)
    p.prism("slate", [(.146, -.689), (.155, -.689), (.155, -.68)], 'z', -.052, .052)


def plumbing(p):
    p.span("deep_slate", (-.409, -.59, .058), (-.291, -.574, .342), .002)
    p.span("slate", (-.403, -.575, .095), (-.303, -.487, .305), .004)
    p.span("deep_slate", (-.405, -.49, .093), (-.301, -.475, .307), .002)
    for sign, z in zip((1, -1), ARM_Z):
        for x in (-.39, -.31):
            p.bolt((x, -.574, .2-sign*.123), Y)
            p.bolt((x, -.475, .2-sign*.091), Y, .008, .005)
        for upper in (False, True):
            h, x = (.228, -.606) if upper else (-.623, -.555)
            axis = (0, 0, sign)
            port = -.51 if upper else -.552
            end = .2-sign*(.036 if upper else .077)
            p.hexa("steel", (-.403, port, end), (-1, 0, 0), .014, .025)
            p.rod("steel", (x, h, z+sign*.034), (x, h, z+sign*.066), .012)
            p.hexa("steel", (x, h, z+sign*.055), axis, .015, .029)
            # Leave each crimp straight before bending round to the port.
            a = Vector((-.425, port, end))
            b = Vector((x, h, z+sign*.081))
            c, d = a+Vector((-.315 if upper else -.16, 0, 0)), b+Vector((0, 0, sign*.265))
            path = [a-Vector((.004, 0, 0))]
            for i in range(1, 14):
                t = i/14
                path.append(a*(1-t)**3+c*(3*t*(1-t)**2)+d*(3*t*t*(1-t))+b*t**3)
            path.append(b)
            p.sweep("rubber", path, .009, 8)


def arm(p):
    # Recess the pivot shoulder under the cap. Its steel face stays at 540 mm.
    p.lathe("yellow", (-.58, 0, 0), Y, [(.4, .052), (.403, .055), (.5365, .055), (.5376, .0535)], 24)
    p.lathe("steel", (-.58, .537, 0), Y, [(0, .036), (.003, .036)], 16)
    # Box girder, with a pressed-in panel on each flank and a rising lower chord.
    outer = [(-.552, .42), (-.155, .42), (-.1, .482), (-.093, .482),
             (-.093, .539), (-.10, .54), (-.156, .52), (-.552, .52)]
    pocket = [(-.498, .437), (-.169, .437), (-.15, .458), (-.137, .473),
              (-.137, .495), (-.155, .503), (-.497, .503), (-.508, .49)]
    def wall(profile, s, inset):
        return [(x, y, s*(.05-.01*(x+.552)/.459-inset)) for x, y in profile]
    # Cap the recessed panels separately from the bevels around their mouths.
    p.loft([wall(pocket, -1, .013), wall(pocket, -1, 0), wall(outer, -1, 0),
            wall(outer, 1, 0), wall(pocket, 1, 0), wall(pocket, 1, .013)], "yellow", bevel=.0018)
    bored(p, "yellow", -.10, .05, -.04, .04, .482, .54, .015, .002)
    p.span("steel", (-.06, .47, -.075), (.06, .482, .075), .0015)
    p.span("rubber", (-.06, .42, -.075), (.06, .47, .075), .004)
    for s in (-1, 1):
        p.prism("yellow", [(s*.038, .481), (s*.046, .481), (s*.038, .490)],
                'x', -.053, .042)
        for x in (-.041, .041):
            p.bolt((x, .482, s*.057), Y, .009, .007)
        p.prism("yellow", [(-.554, .461), (-.506, .421), (-.554, .421)], 'z',
                s*.046-.006, s*.046+.006, .001)


def clamps():
    kit.cylinder()
    kit.t_bar()
    base, lift, bar = Part(), Part(), Part()
    for z in ARM_Z:
        with base.frame(move(-.58, 0, z)):
            sleeve(base)
        with lift.frame(move(-.58, 0, z)):
            transfer(lift, bpy.data.objects["Rod"], rod_shape)
        bar.lathe("steel", (0, 0, z), Y, [(.483, .013), (.564, .013)], 16)
        bar.lathe("steel", (0, 0, z), Y, [(.541, .023), (.56, .023), (.563, .021)], 16)
        bar.lathe("deep_slate", (0, .619, z), Y, [(0, .024), (.005, .024)], 16)
        bar.bolt((0, .624, z), Y, .017, .011)
    plumbing(base)
    bar.span("yellow", (-.03, .56, -.66), (.03, .62, .75), .003)
    bar.lathe("yellow", (0, .56, .75), Y, [(0, .026), (.002, .028), (.058, .028), (.06, .026)], 16)
    bar.span("yellow", (-.015, .20, -.66), (.015, .567, -.63), .002)
    bar.prism("yellow", [(-.636, .562), (-.558, .562), (-.636, .484)], 'x', -.008, .008, .002)
    with bar.frame(move(0, .36, -.645) @ rot(X, -90)):
        transfer(bar, bpy.data.objects["TBar"], lambda *bounds: lambda x, y, z: (x, y, z))
    for o in list(bpy.context.scene.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    root = obj("Base", base)
    slide = obj("Lift", lift, parent=root)
    for i, z in enumerate(ARM_Z, 1):
        p = Part()
        with p.frame(move(.58, -.47, 0)):
            arm(p)
        obj(f"Arm_{i}", p, (-.58, .47, z), slide)
    obj("Hand", None, (0, .36, -.645), obj("Bar", bar, parent=slide))


def polar(r, angle, z):
    return (r*cos(radians(angle)), r*sin(radians(angle)), z)


def sector(p, mat, lo, hi, a, b, front, back, count, bevel=0):
    def arc(t):
        r, z = t
        return [polar(r, a+(b-a)*j/count, z) for j in range(count+1)]
    # Radial sections keep the broad faces flat and the rolled edges continuous.
    d = bevel
    profile = [(lo, front+d), (lo+d, front), (hi-d, front), (hi, front+d),
               (hi, back-d), (hi-d, back), (lo+d, back), (lo, back-d)] if d else [
                   (lo, front), (hi, front), (hi, back), (lo, back)]
    p.loft(list(zip(*(arc(t) for t in profile))), mat)


def finger(p):
    # Upper bearing edge lies on the 52 degree notch plane at +8 mm.
    def section(z, lead):
        def edge(r):
            end = 52 - asin(.008*cos(radians(52))/r)*180/pi
            inset = asin(lead/r)*180/pi
            return [polar(r, 38.6+inset+(end-38.6-2*inset)*j/8, z) for j in range(9)]
        return edge(.424+lead) + edge(.466-lead)[::-1]
    p.loft([section(1.04, .006), section(1.046, 0), section(1.16, 0)], "steel")
    sector(p, "yellow", .424, .501, 38.6, 51.4, 1.16, 1.2, 9, .0015)
    # Retaining bolts enter the ends of the fingers through the web.
    for a in (42, 48):
        p.bolt(polar(.445, a, 1.2), Z, .01, .007)


def yoke():
    p = Part()
    sector(p, "yellow", .4996, .5904, 38.6, 141.4, 1.16, 1.20, 48, .0008)
    for s in (-1, 1):
        with p.frame(kit.Matrix.Diagonal((s, 1, 1, 1))):
            finger(p)
    p.span("deep_slate", (-.06, .485, 1.20), (.06, .605, 1.29), .003)
    for s in (-1, 1):
        for h in (.517, .572):
            p.bolt((s*.042, h, 1.16), (0, 0, -1), .010, .008)
    p.lathe("steel", (0, .604, 1.245), Y, [(0, .021), (.005, .021), (.006, .018)], 16)
    p.ring_solid("deep_slate", (0, .622, 1.245), Z,
                 [(-.008, .016), (-.006, .018), (.006, .018), (.008, .016)], .01, 24)
    obj("Line", None, (0, .545, 1.245), obj("Yoke", p))


def bridge():
    p = Part()
    p.span("yellow", (-.35, .55, -.17), (.35, .61, -.13), .003)
    for s in (-1, 1):
        with p.frame(kit.Matrix.Diagonal((s, 1, 1, 1))):
            sector(p, "deep_slate", .458, .466, 41, 53, -.17, -.07, 10, .0008)
            sector(p, "yellow", .4658, .480, 41, 53, -.17, -.07, 10, .0015)
            # Cope the leg to the curved shoe and brace the overhanging heel.
            foot = [(x, (.478**2-x*x)**.5) for x in (.28, .295, .31, .325, .34)]
            p.prism("yellow", foot+[(.34, .553), (.28, .553)], 'z', -.17, -.13, .002)
            p.prism("yellow", [(-.133, .368), (-.08, .368), (-.08, .39), (-.133, .462)],
                    'x', .299, .313, .0015)
            p.prism("yellow", [(.282, .552), (.217, .552), (.282, .487)], 'z', -.158, -.142, .002)
            p.prism("yellow", [(.281, .551), (.272, .551), (.281, .542)], 'z', -.168, -.132)
            for a in (43.2, 50.8):
                p.bolt(polar(.479, a, -.094), polar(1, a, 0), .008, .006)
            # Through bolts at the beam ends, nuts on the back.
            for h in (.567, .593):
                p.bolt((.31, h, -.13), Z, .009, .006)
    p.prism("yellow", [(.331, .347), (.362, .292), (.378, .292),
                       (.378, .344), (.337, .387)], 'z', -.166, -.134, .002)
    p.span("deep_slate", (.36, .29, -.17), (.381, .35, -.13), .002)
    p.lathe("graphite", (.377, .32, -.15), X, [(0, .015), (.008, .018),
            (.091, .018), (.094, .02), (.101, .02), (.103, .017)], 16)
    p.prism("yellow", [(.369, .328), (.387, .341), (.458, .342), (.46, .347),
                       (.454, .35), (.38, .35), (.368, .342)], 'z', -.157, -.143, .001)
    p.bolt((.37, .339, -.131), Z, .006, .001)
    root = obj("Bridge", p)
    obj("Line", None, (0, .58, -.15), root)
    obj("Hand", None, (.42, .32, -.15), root)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    for name, build in [("core_clamps", clamps), ("core_yoke", yoke), ("core_bridge", bridge)]:
        if argv and name not in argv:
            continue
        kit.reset()
        build()
        bpy.context.view_layer.update()
        kit.export(name)
        print(f"BUILT {name} {kit.triangles()} tris", flush=True)
