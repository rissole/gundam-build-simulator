"""The parts trolley, built from nothing in Blender 5.2, from the repository root:

    blender -b --factory-startup --python-exit-code 1 --python models/parts-trolley/build.py

Godot axes, metres, +Y up; the rig kit's Part, materials and export (models/rig-kit/build.py). Every size in SIZES comes from
game/workshop/scripts/parts_trolley.gd, which packs, steers and collides by them: don't change one here.
"""
import importlib.util
import sys
from math import cos, pi, radians, sin
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("rig_kit", HERE.parent/"rig-kit"/"build.py")
kit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kit)
Part, obj, V = kit.Part, kit.obj, kit.V
kit.OUT = HERE/"output"

# SIZES
X, BACK, FRONT = .65, -.41, .21         # both decks: half length, and their two long edges
TOP, LOW, THICK = .86, .30, .04         # the decks' upper faces and their thickness
POST_X, POST_Z = .62, (-.39, .19)       # corner posts, 0.04 square
RACK_X, RACK_Z = .45, .23               # uprights 0.05 along x, 0.04 along z
RACK_Y = (.18, 1.22)
HOLE_Y, PITCH, HOLES = .19, .02, 52     # pin holes: the middle of the lowest, their distance, how many
ARM = (.25, .45, .02)                   # an arm: from z, to z, thick
BAR_X, BAR_Y, BAR_Z = .625, 1.02, (-.36, .16)
BAR_POSTS = (-.34, .14)
LAMP = (.03, .03, .09)                  # the lens on the middle of each bar, its underside on the bar
CASTER_X, CASTER_Z, CASTER_Y = .54, (-.31, .11), .25     # each swivel's axis and the top of its head
TRAIL, WHEEL_R, WHEEL_W = .035, .07, .045


def corners(x, z, a, b, cut):
    """Plan of a folded or sheared rectangle, half widths a and b."""
    return [(x+u, z+v) for u, v in ((-a+cut, -b), (a-cut, -b), (a, -b+cut), (a, b-cut),
                                    (a-cut, b), (-a+cut, b), (-a, b-cut), (-a, -b+cut))]


def hat(p, top, bottom, axis, center, start, end):
    # Return flanges against the underside of the sheet, 3 mm web.
    h = top-.0045
    half = [(.014, bottom), (.018, bottom+.004), (.022, h-.003), (.032, h-.003),
            (.032, h), (.019, h), (.015, bottom+.005), (.013, bottom+.003)]
    outline = [(center+u, y) for u, y in half] + [(center-u, y) for u, y in reversed(half)]
    p.prism("deck", outline, axis, start, end)


def deck(p, top):
    # One continuous sheet from the load face, down the welded skirt and
    # around the inward return to the underside of the load face.
    profile = [(.003, 0), (0, .003), (0, THICK-.002), (.002, THICK),
               (.015, THICK), (.015, THICK-.005), (.005, THICK-.005), (.005, .005)]
    rings = []
    for inset, drop in profile:
        rim = corners(0, (FRONT+BACK)/2, X-inset, (FRONT-BACK)/2-inset, .003)
        rings.append([(x, top-drop, z) for x, z in rim])
    p.loft(rings, "deck")
    for z in CASTER_Z:
        hat(p, top, top-THICK, "x", z, -X+.006, X-.006)
    if top == LOW:
        for s in (-1, 1):
            for x, depth in ((s*CASTER_X, THICK), (s*.18, .075)):
                hat(p, top, top-depth, "z", x, CASTER_Z[0]+.020, CASTER_Z[1]-.020)


def posts(p, sx):
    x = sx*POST_X
    for z in POST_Z:
        p.prism("slate", corners(x, z, .020, .018, .0025), "y", LOW-.006, TOP-THICK+.002)
        # Foot buried against the underside of the skin. Bolt up into it
        # from inside the fold, keeping the entire packing face clear.
        inward = 1 if z == POST_Z[0] else -1
        p.prism("slate", corners(sx*(X-.038), z+inward*.018, .035, .035, .003),
                "y", LOW-.011, LOW-.005)
        for dx, dz in ((.028, .002), (.001, .043)):
            p.bolt((x-sx*dx, LOW-.011, z+inward*dz), (0, -1, 0), .008, .005)
        p.prism("slate", [(x+sx*dx, LOW+dy) for dx, dy in
                          ((.019, 0), (.024, 0), (.019, .005))], "z", z-.017, z+.017)
    x = sx*BAR_X
    for z in BAR_POSTS:
        p.loft([[(u, TOP+y, v) for u, v in corners(x, z, .023-d, .039-d, .004)]
                for y, d in ((-.001, 0), (.004, 0), (.006, .002))], "slate")
        for s in (-1, 1):
            p.bolt((x+sx*.009, TOP+.006, z+s*.027), (0, 1, 0), .0075, .005)
        p.prism("slate", corners(x, z, .015, .015, .002), "y", TOP+.005, BAR_Y-.012)
        p.rod("slate", (x, BAR_Y, z-.013), (x, BAR_Y, z+.013), .022, 12)


def upright(p, x):
    lo, hi = RACK_Y
    # A recessed web backs both rows. Each land connects the two flanges,
    # leaving a 10 mm square mouth and 9 mm of reveal on either side.
    p.box("deep_slate", (x, (lo+hi-.001)/2, RACK_Z), (.032, hi-lo-.005, .012))
    for s in (-1, 1):
        edge = RACK_Z+s*.020
        land = RACK_Z+s*.005
        section = [(x+u, z) for u, z in ((-.023, edge), (.023, edge), (.025, edge-s*.002),
                                         (.025, land), (-.025, land), (-.025, edge-s*.002))]
        p.prism("slate", section, "y", lo, hi-.003)
    for n in range(HOLES+1):
        y = HOLE_Y+PITCH*n
        bottom, top = max(lo, y-PITCH+.005), min(hi-.003, y-.005)
        p.box("slate", (x, (bottom+top)/2, RACK_Z), (.050, top-bottom, .010))
    p.prism("graphite", corners(x, RACK_Z, .025, .020, .003), "y", hi-.003, hi)
    for top in (LOW, TOP):
        y = top-THICK/2
        p.prism("slate", corners(x, y, .063, .017, .003), "z", FRONT-.003, FRONT+.002)
        for s in (-1, 1):
            p.bolt((x+s*.050, y, FRONT+.002), (0, 0, 1), .009, .006)


def body():
    """Everything that never moves."""
    p = Part()
    for top in (TOP, LOW):
        deck(p, top)
    for sx in (-1, 1):
        posts(p, sx)
        upright(p, sx*RACK_X)
        for z in CASTER_Z:
            x = sx*CASTER_X
            p.prism("slate", corners(x, z, .061, .054, .007), "y", CASTER_Y, LOW-THICK+.001)
            for dx in (-.046, .046):
                for dz in (-.039, .039):
                    p.bolt((x+dx, CASTER_Y, z+dz), (0, -1, 0), .009, .006)
    return p


def pull_pin(p, x, sx):
    y = HOLE_Y-.20
    axis = (sx, 0, 0)
    p.lathe("steel", (x, y, RACK_Z), axis,
            [(-.035, .0048), (.031, .0048), (.031, .008), (.039, .008)], 8)
    p.torus("steel", (x+sx*.039, y-.014, RACK_Z), axis, .013, .0024, 12, 4)
    # Four alternately turned wire links returning to the outer cheek.
    for i, (u, v, w) in enumerate(((.038, -.039, .230), (.036, -.044, .226),
                                   (.034, -.042, .220), (.032, -.036, .219))):
        p.torus("steel", (x+sx*u, v, w), axis if i%2 else (0, 0, 1), .004, .0011, 6, 3)


def arms():
    """Two arms, one on each upright; the parts lie on y = 0."""
    p = Part()
    for sx in (-1, 1):
        x = sx*RACK_X
        root, tip, depth = ARM
        rings = []
        for y, inset in ((-.007, 0), (-.002, 0), (0, .002)):
            r = .031-inset
            arc = [(x+r*cos(i*pi/6), y, tip-.031+r*sin(i*pi/6)) for i in range(7)]
            rings.append([(x-r, y, root), (x+r, y, root)] + arc)
        p.loft(rings, "steel")
        cheek = [(root, 0), (.218, 0), (.213, -.005), (.213, -.035),
                 (.222, -.044), (.239, -.044), (root, -depth)]
        for s in (-1, 1):
            u = x+s*.028
            p.loft([[(u+s*d, y+f*(-.020-y), z+f*(RACK_Z-z)) for z, y in cheek]
                    for d, f in ((-.003, 0), (.0015, 0), (.003, .08))], "steel")
            u = x+s*.024
            p.prism("steel", [(root, -.006), (tip-.026, -.006), (tip-.042, -depth),
                              (root, -depth)], "x", u-.004, u+.004)
        pull_pin(p, x, sx)
    return p


def bar():
    p = Part()
    half = (BAR_Z[1]-BAR_Z[0])/2
    p.rod("ochre", (0, 0, -half+.002), (0, 0, half-.002), .019, 12)
    for s in (-1, 1):
        axis = (0, 0, s)
        p.lathe("graphite", (0, 0, 0), axis, [(half-.006, .020), (half, .020)], 10)
        grip = [(.073, .019), (.077, .022)]
        for z in (.092, .104, .116):
            grip.extend([(z-.003, .022), (z, .024), (z+.003, .022)])
        grip.extend([(.203, .022), (.207, .019)])
        p.lathe("rubber", (0, 0, 0), axis, grip, 10)
    # The whole dark seat stays with the handle when the lens is hidden.
    p.box("graphite", (0, -.00075, 0), (.040, .0425, LAMP[2]+.014), .0025)
    return p


def lamp():
    p = Part()
    a, h, b = LAMP[0]/2, LAMP[1]-.002, LAMP[2]/2
    section = [(-a, 0), (a, 0), (a, h-.006), (a-.002, h-.002), (a-.006, h),
               (-a+.006, h), (-a+.002, h-.002), (-a, h-.006)]
    p.prism("lamp", section, "z", -b, b)
    for i in range(-2, 3):
        z = i*.015
        p.prism("lamp", [(z-.002, h-.001), (z, LAMP[1]), (z+.002, h-.001)], "x", -a+.005, a-.005)
    return p


def brake(p):
    # Pivot across the two stampings. The pedal rises behind the tyre.
    p.rod("steel", (-.042, -.071, -.036), (-.042, -.071, .036), .007, 8)
    p.prism("ochre", [(-.033, -.066), (-.044, -.062), (-.083, -.081),
                      (-.115, -.071), (-.117, -.079), (-.083, -.091),
                      (-.035, -.077)], "z", -.023, .023)
    for i in range(3):
        x, y = -.090-.009*i, -.079+.0028*i
        p.prism("ochre", [(x-.0025, y-.001), (x+.0025, y-.0015), (x, y+.003)], "z", -.020, .020)


def fork(has_brake):
    """Round the swivel's axis, the head's top at y 0; the axle TRAIL behind it."""
    p = Part()
    down = WHEEL_R-CASTER_Y
    p.lathe("steel", (0, 0, 0), (0, -1, 0),
            [(0, .044), (.008, .044), (.010, .042), (.010, .032),
             (.016, .032), (.016, .041), (.018, .043), (.025, .043)], 12, False)
    crown = [(-.052, -.028), (-.042, -.036), (.026, -.036), (.038, -.024),
             (.042, 0), (.038, .024), (.026, .036), (-.042, .036), (-.052, .028)]
    p.prism("deep_slate", crown, "y", -.042, -.023)
    # Broad shoulder under the race, narrowing to the trailing axle.
    outline = [(-.050, -.035), (.031, -.035), (.031, -.060), (.011, -.089),
               (-TRAIL+.017, down+.001), (-TRAIL+.012, down-.012),
               (-TRAIL, down-.017), (-TRAIL-.012, down-.012),
               (-TRAIL-.017, down), (-.046, -.089), (-.055, -.073)]
    for s in (-1, 1):
        p.loft([[(x+inset*(-.025-x), y+inset*.45*(-.105-y), s*z) for x, y in outline]
                for z, inset in ((.026, 0), (.033, 0), (.035, .056))], "deep_slate")
        # The shallow pressed rib runs out just above the axle flat.
        rib = [(-.033, -.057), (.009, -.057), (.006, -.071),
               (-.024, down+.026), (-.039, down+.026), (-.041, -.072)]
        p.loft([[(x+f*(-.024-x), y+f*(-.104-y)*.26, s*z) for x, y in rib]
                for z, f in ((.034, 0), (.039, .30))], "deep_slate")
        p.bolt((-TRAIL, down, s*.035), (0, 0, s), .013, .008 if s < 0 else .010)
    p.rod("steel", (-TRAIL, down, -.036), (-TRAIL, down, .048), .008, 8)
    if has_brake:
        brake(p)
    return p


def wheel():
    p = Part()
    center, axis = (0, 0, 0), (0, 0, 1)
    w, r = WHEEL_W/2, WHEEL_R
    p.ring_solid("rubber", center, axis, [(-w, r-.007), (-w+.004, r-.002),
                                        (0, r), (w-.004, r-.002), (w, r-.007)], .050, 24)
    # Roll the exposed inside edges of the rim out into the tyre bead.
    profile = [(-.015, .052), (.015, .052), (.015, .048),
               (.012, .045), (-.012, .045), (-.015, .048)]
    circle = [(cos(i*pi/10), sin(i*pi/10)) for i in range(20)]
    p.loft([[(radius*u, radius*v, z) for u, v in circle] for z, radius in profile],
           "steel", closed=True)
    for i in range(5):
        with p.frame(kit.rot(axis, i*72)):
            p.prism("steel", [(-.007, .013), (.007, .013), (.005, .047), (-.005, .047)],
                    "z", -.006, .006)
    p.lathe("steel", center, axis, [(-.025, .013), (-.020, .013), (-.014, .017),
                                    (.014, .017), (.020, .013), (.025, .013)], 10, False)
    return p


def trolley():
    root = obj("Body", body())
    for i in range(4):
        obj(f"Arms_{i+1}", arms(), (0, .20+.24*i, 0), root)
    for i, sx in enumerate((-1, 1)):
        obj(f"Bar_{i}", bar(), (sx*BAR_X, BAR_Y, sum(BAR_Z)/2), root)
        obj(f"Lamp_{i}", lamp(), (sx*BAR_X, BAR_Y+.02, sum(BAR_Z)/2), root)
    for i, (sx, z) in enumerate((s, z) for s in (-1, 1) for z in CASTER_Z):
        swivel = obj(f"Swivel_{i}", fork(i in (0, 3)), (sx*CASTER_X, CASTER_Y, z), root)
        obj(f"Wheel_{i}", wheel(), (-TRAIL, WHEEL_R-CASTER_Y, 0), swivel)


if __name__ == "__main__":
    kit.reset()
    trolley()
    kit.bpy.context.view_layer.update()
    print("BUILT parts_trolley", kit.triangles(), "triangles")
    kit.export("parts_trolley")
