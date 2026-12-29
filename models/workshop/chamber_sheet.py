"""Six views of the chamber ring stand or of the low bed, with the rings the game puts on them.

    blender -b --factory-startup --python-exit-code 1 --python models/workshop/chamber_sheet.py -- stand|bed [FOLDER] [big N ...]

Writes FOLDER/ring_stand.jpg or FOLDER/chamber_bed.jpg (output/ if no folder is named); with big, views N alone at 1600 wide as
FOLDER/<name>-N.png. pose() is how the game turns the stand.
"""
import json
import sys
from math import atan2, cos, radians, sin
from pathlib import Path
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
kit = {"__file__": str(HERE.parent/"rig-kit"/"render.py"), "__name__": "kit_render"}
exec(compile(Path(kit["__file__"]).read_text().split("\nTILES = [", 1)[0], "render", "exec"), kit)
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

C4, C4I = kit["C4"], kit["C4"].inverted()
PARTS = ROOT/"game"/"workshop"/"assets"/"boosters"
RINGS = json.loads((PARTS/"chamber.json").read_text())["assemblies"]["booster_ring_1"]["slots"]
STOOLS = [(x, a) for x in (-1.785, -.605) for a in (45, 165, 285)]


def rot(axis, deg):
    return Matrix.Rotation(radians(deg), 4, axis)


def pose(ring, arm=Vector((-1, 0, 0))):
    """The four parts' turns for a ring turned by `ring` (4x4). `arm` is where the arm pointed last."""
    up = (ring.to_3x3() @ Vector((0, 1, 0))).normalized()
    side = Vector((0, 1, 0)).cross(up)
    if side.length > .02:
        side.normalize()
        arm = side if side.dot(arm) >= 0 else -side
        if arm.z > .35:                                          # never between the player and the ring
            arm = -arm
    x = (-arm-up*up.dot(-arm)).normalized()
    yoke = Matrix((x, up, x.cross(up))).transposed().to_4x4()
    return {"Base": Matrix.Identity(4), "Arm": Matrix.Rotation(atan2(arm.z, -arm.x), 4, (0, 1, 0)), "Yoke": yoke, "Cradle": ring}


def bring(path, at):
    """Put a GLB's nodes in the scene. at(name) gives each its Godot transforms, one copy for each."""
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    for o in [o for o in bpy.data.objects if o not in old]:
        places = at(o.name.split(".")[0]) if o.type == 'MESH' else []
        if places and path.parent == PARTS:                      # the robot's parts in one plain steel: only the equipment is judged
            tint = "a33a30" if "BP-155" in o.name else "8f9499" if "BP-156" in o.name else "4c5257"
            o.data.materials.clear()
            o.data.materials.append(kit["mat"]("Robot "+tint, tint, .5, .3))
            for polygon in o.data.polygons:
                polygon.material_index = 0
        for i, m in enumerate(places):
            c = o if i == 0 else o.copy()
            if i:
                bpy.context.scene.collection.objects.link(c)
            c.parent = None
            c.matrix_world = C4 @ m @ C4I
        if not places:
            bpy.data.objects.remove(o)


def seat(name):
    slot = RINGS[name]
    x, y, z = (radians(v) for v in slot["snap_rotation_degrees"])
    turn = Matrix.Rotation(y, 4, (0, 1, 0)) @ Matrix.Rotation(x, 4, (1, 0, 0)) @ Matrix.Rotation(z, 4, (0, 0, 1))
    return Matrix.Translation(slot["snap_position"]) @ turn


def ring_parts(turn, wedge):
    ids = {f"BP-{n}__001" for n in (151, 152, 153, 154, 155)} | ({"BP-156__001"} if wedge else set())
    for file in ("boosters_chamber", "boosters_small_chamber"):
        bring(PARTS/(file+".glb"), lambda name: [turn @ seat(name)] if name in ids else [])


def hall():
    kit["reset"]()
    for m in bpy.data.materials:
        if m.name.startswith("Floor") and m.use_nodes:
            m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.045, .055, .070, 1)


def stand(folder, turn, wedge=False, ring=True):
    """The pivot stands at 1.45, as in the hall."""
    hall()
    kit["block"]((-.65, .74, -.4), (1.95, .80, .4), "b9b6ad")
    kit["block"]((-.25, .80, -.16), (.25, .85, .16), "233940")
    lift = Matrix.Translation((0, 1.45, 0))
    turns = pose(turn)
    bring(folder/"ring_stand.glb", lambda name: [lift @ turns[name]])
    if ring:
        ring_parts(lift @ turn, wedge)


def bed(folder, rings=True):
    hall()
    here = Matrix.Identity(4)
    bring(folder/"chamber_bed.glb", lambda name: [here])
    bring(folder/"bed_stool.glb", lambda name: [Matrix.Translation((x, .300, 0)) @ rot((0, 1, 0), a) @ Matrix.Translation((.450, 0, 0))
                                                for x, a in STOOLS])
    if rings:
        spot = [Matrix.Translation((x+.018, .440-.033, 0)) for x in (-1.785, -.605)]
        bring(PARTS/"boosters_chamber.glb", lambda name: [m @ seat(name) for m in spot] if name == "BP-156__001" else [])


Y = (0, 1, 0)
KNOB = rot(Y, 225)                      # the catch knob to the player
VIEWS = {
    "stand": ("ring_stand", [
        (lambda f: stand(f, KNOB), (.10, 1.62, 1.55), (0, 1.25, 0), 52),
        (lambda f: stand(f, rot((1, 0, 0), 50) @ KNOB), (-.75, 1.75, 1.45), (0, 1.25, 0), 48),
        (lambda f: stand(f, rot((0, 0, 1), 88) @ KNOB), (.35, 1.70, 1.75), (0, 1.35, 0), 50),
        (lambda f: stand(f, KNOB, True), (1.05, 2.0, 1.25), (0, 1.32, 0), 46),
        (lambda f: stand(f, KNOB, False, False), (-.35, 1.85, 1.15), (-.12, 1.12, 0), 50),
        (lambda f: stand(f, KNOB), (-.95, 1.02, .85), (-.25, 1.12, 0), 48),
        (lambda f: stand(f, rot(Y, 0), False, False), (.62, 1.62, .55), (.30, 1.28, -.30), 28),
        (lambda f: stand(f, KNOB), (-1.15, 1.62, .55), (-.60, 1.38, 0), 34),
        (lambda f: stand(f, KNOB, False, False), (-.05, 1.25, .75), (0, .90, 0), 38)]),
    "bed": ("chamber_bed", [
        (lambda f: bed(f), (-1.225, 1.62, -1.95), (-.9, .30, 0), 62),
        (lambda f: bed(f), (-3.6, 1.15, 1.75), (-1.2, .20, 0), 46),
        (lambda f: bed(f), (-.05, .95, 1.10), (-.55, .38, .25), 36),
        (lambda f: bed(f, False), (-.15, .80, .95), (-.49, .36, .43), 26),
        (lambda f: bed(f), (3.6, 1.35, 2.9), (.6, .12, .3), 52),
        (lambda f: bed(f), (-2.95, .42, 1.05), (-2.05, .16, .50), 40)]),
}
W, H = 533, 420


def shoot(view, folder, path, size):
    build, eye, at, fov = view
    build(folder)
    kit["camera"](eye, at, fov, size)
    kit["render"](path)


def main():
    args = sys.argv[sys.argv.index("--")+1:]
    big = [int(n) for n in args[args.index("big")+1:]] if "big" in args else []
    args = args[:args.index("big")] if "big" in args else args
    name, views = VIEWS[args[0]]
    folder = Path(args[1]).resolve() if len(args) > 1 else HERE/"output"
    for n in big:
        shoot(views[n-1], folder, folder/f"{name}-{n}.png", (1600, 1000))
    if big:
        return
    with TemporaryDirectory() as temp:
        tiles = []
        for i, view in enumerate(views[:6]):
            path = Path(temp)/f"{i}.png"
            shoot(view, folder, path, (W, H))
            im = bpy.data.images.load(str(path))
            pixels = np.empty(W*H*4, np.float32)
            im.pixels.foreach_get(pixels)
            tiles.append(pixels.reshape(H, W, 4))
            bpy.data.images.remove(im)
    # Blender counts rows from below.
    board = np.vstack([np.hstack(tiles[3:]), np.hstack(tiles[:3])])
    im = bpy.data.images.new("sheet", 3*W, 2*H)
    im.pixels.foreach_set(board.ravel())
    im.file_format = "JPEG"
    im.filepath_raw = str(folder/f"{name}.jpg")
    im.save()
    print("sheet", im.filepath_raw)


if __name__ == "__main__":
    main()
