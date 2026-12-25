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


def body():
    """Everything that never moves. Grey boxes so far."""
    p = Part()
    for top in (TOP, LOW):
        p.span("deck", (-X, top-THICK, BACK), (X, top, FRONT))
    for sx in (-1, 1):
        for z in POST_Z:
            p.box("slate", (sx*POST_X, (LOW+TOP-THICK)/2, z), (.04, TOP-THICK-LOW, .04))
        p.span("slate", (sx*RACK_X-.025, RACK_Y[0], RACK_Z-.02), (sx*RACK_X+.025, RACK_Y[1], RACK_Z+.02))
        for z in BAR_POSTS:
            p.box("slate", (sx*BAR_X, (TOP+BAR_Y)/2, z), (.03, BAR_Y-TOP, .03))
        for z in CASTER_Z:
            p.box("slate", (sx*CASTER_X, CASTER_Y+.005, z), (.12, .01, .10))
    return p


def arms():
    """Two arms, one on each upright; the parts lie on y = 0."""
    p = Part()
    for sx in (-1, 1):
        p.span("steel", (sx*RACK_X-.025, -ARM[2], ARM[0]), (sx*RACK_X+.025, 0, ARM[1]))
        for s in (-1, 1):                                    # the fork that takes the upright between its cheeks
            p.span("steel", (sx*RACK_X+s*.028-.003, -.045, .212), (sx*RACK_X+s*.028+.003, 0, .25))
        p.rod("steel", (sx*RACK_X-.036, HOLE_Y-.20, RACK_Z), (sx*RACK_X+.036, HOLE_Y-.20, RACK_Z), .005, 8)
    return p


def bar():
    p = Part()
    p.rod("ochre", (0, 0, BAR_Z[0]-sum(BAR_Z)/2), (0, 0, BAR_Z[1]-sum(BAR_Z)/2), .019, 12)
    p.span("graphite", (-.019, .010, -.050), (.019, .0205, .050))                  # the lens sits in this
    return p


def lamp():
    p = Part()
    p.span("lamp", (-LAMP[0]/2, 0, -LAMP[2]/2), (LAMP[0]/2, LAMP[1], LAMP[2]/2))
    return p


def fork():
    """Round the swivel's axis, the head's top at y 0; the axle TRAIL behind it."""
    p = Part()
    down = WHEEL_R-CASTER_Y
    p.lathe("steel", (0, -.03, 0), (0, 1, 0), [(0, .035), (.0305, .035)], 16)
    p.span("deep_slate", (-TRAIL-.03, -.04, -.032), (.03, -.03, .032))
    for s in (-1, 1):
        p.span("deep_slate", (-TRAIL-.02, down-.015, s*.029-.003), (-TRAIL+.02, -.03, s*.029+.003))
    p.rod("steel", (-TRAIL, down, -.036), (-TRAIL, down, .036), .008, 10)
    return p


def wheel():
    p = Part()
    p.ring_solid("rubber", (0, 0, -WHEEL_W/2), (0, 0, 1), [(0, WHEEL_R), (WHEEL_W, WHEEL_R)], .05, 24)
    p.ring_solid("steel", (0, 0, -.018), (0, 0, 1), [(0, .0505), (.036, .0505)], .0075, 24)
    return p


def trolley():
    root = obj("Body", body())
    for i in range(4):
        obj(f"Arms_{i+1}", arms(), (0, .20+.24*i, 0), root)
    for i, sx in enumerate((-1, 1)):
        obj(f"Bar_{i}", bar(), (sx*BAR_X, BAR_Y, sum(BAR_Z)/2), root)
        obj(f"Lamp_{i}", lamp(), (sx*BAR_X, BAR_Y+.02, sum(BAR_Z)/2), root)
    for i, (sx, z) in enumerate((s, z) for s in (-1, 1) for z in CASTER_Z):
        swivel = obj(f"Swivel_{i}", fork(), (sx*CASTER_X, CASTER_Y, z), root)
        obj(f"Wheel_{i}", wheel(), (-TRAIL, WHEEL_R-CASTER_Y, 0), swivel)


if __name__ == "__main__":
    kit.reset()
    trolley()
    kit.bpy.context.view_layer.update()
    print("BUILT parts_trolley", kit.triangles(), "triangles")
    kit.export("parts_trolley")
