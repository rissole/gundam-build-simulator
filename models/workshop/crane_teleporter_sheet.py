"""Six views of output/crane_teleporter.glb for the C1 review."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
kit = {"__file__": str(HERE.parent/"rig-kit"/"render.py"), "__name__": "kit_render"}
exec(compile(Path(kit["__file__"]).read_text().split("\nTILES = [", 1)[0], "render", "exec"), kit)
kit["OUT"] = HERE/"output"
import bpy
import numpy as np

W, H = 533, 420
EYES = [
    ((1.7, 1.63, 5.0), (0, .65, 0), 36),
    ((-.6, 1.63, 2.1), (0, .70, -.15), 50),
    ((0, 1.75, .12), (0, 1.10, -.46), 75),
    ((-1.9, 1.63, -3.0), (0, .50, -.6), 46),
    ((.34, 1.60, .10), (0, 1.16, -.46), 34),
    ((1.05, .75, .95), (.32, .12, .10), 38),
]


def hall(first):
    kit["reset"]()
    floor = bpy.data.materials.get("Floor")
    if floor is None:
        floor = bpy.data.objects["Floor"].active_material
    colour = (.082, .122, .194, 1)
    floor.diffuse_color = colour
    if floor.node_tree:
        for node in floor.node_tree.nodes:
            if node.type == "BSDF_PRINCIPLED":
                node.inputs["Base Color"].default_value = colour
    kit["block"]((-6, 0, -7.2), (6, 6, -7), "2a4361")
    kit["place"]("crane_teleporter")
    if first:
        kit["block"]((.76, 0, -.14), (1.21, 1.70, .14), "8d9498")


def sheet():
    rows = []
    with TemporaryDirectory(dir=kit["OUT"]) as temp:
        for i, (eye, at, fov) in enumerate(EYES):
            hall(i == 0)
            kit["camera"](eye, at, fov, (W, H))
            path = Path(temp)/f"{i}.png"
            kit["render"](path)
            im = bpy.data.images.load(str(path))
            pixels = np.empty(W*H*4, np.float32)
            im.pixels.foreach_get(pixels)
            rows.append(pixels.reshape(H, W, 4))
            bpy.data.images.remove(im)
    # Blender counts rows from below.
    board = np.vstack([np.hstack(rows[3:]), np.hstack(rows[:3])])
    im = bpy.data.images.new("sheet", 3*W, 2*H)
    im.pixels.foreach_set(board.ravel())
    im.file_format = "JPEG"
    im.filepath_raw = str(kit["OUT"]/"crane_teleporter.jpg")
    im.save()
    print("sheet", im.filepath_raw)


if __name__ == "__main__":
    sheet()
