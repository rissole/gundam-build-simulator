"""Sensitivity control for the unparented LG-01 mesh set. Only save to scratch."""

from pathlib import Path

import bpy

scratch = Path(__file__).resolve().parents[1] / "work/wide.blend"
scene = bpy.context.scene
parent = bpy.data.objects.new("World X sensitivity", None)
scene.collection.objects.link(parent)
meshes = [o for o in scene.objects if o.type == "MESH"]
assert len(meshes) == 813 and all(o.parent is None for o in meshes)
for obj in meshes:
    obj.parent = parent
parent.scale.x = 1.10
bpy.ops.wm.save_as_mainfile(filepath=str(scratch))
