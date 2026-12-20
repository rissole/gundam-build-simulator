"""Sensitivity control for the whole-robot mannequin. Only save to scratch."""

from pathlib import Path

import bpy

scratch = Path(__file__).resolve().parents[1] / "work/mannequin-wide.blend"
scene = bpy.context.scene
parent = bpy.data.objects.new("World X sensitivity", None)
scene.collection.objects.link(parent)
for obj in [o for o in scene.objects if o.parent is None and o is not parent]:
    obj.parent = parent
parent.scale.x = 1.10
bpy.ops.wm.save_as_mainfile(filepath=str(scratch))
