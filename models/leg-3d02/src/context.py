"""Append LG-01 structure once into the clean trace_setup scene."""

from pathlib import Path

import bmesh
import bpy

root = Path(__file__).resolve().parents[1]
assert Path(bpy.data.filepath) == root / "leg-3d02.blend"
assert not bpy.data.collections.get("context")
source = root.parent / "leg-lg01/output/leg-lg01.blend"
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
context = bpy.data.collections.new("context")
context["exclude_from_export"] = True
context["source"] = "//../leg-lg01/output/leg-lg01.blend"
scene.collection.children.link(context)
with bpy.data.libraries.load(str(source), link=False) as (lib, loaded):
    loaded.objects = [
        n
        for n in lib.objects
        if n.split(".")[0]
        in {
            "LG-110",
            "LG-120",
            "LG-230",
            "LG-240",
            "LG-242",
            "LG-244",
            "LG-250",
            "LG-340",
        }
    ]
assert len(loaded.objects) == 9
for o in loaded.objects:
    context.objects.link(o)
    o["exclude_from_export"] = True
    o.hide_select = True
    if o["part_id"] != "LG-110":
        continue
    # Retire complete loose solids only. Leave the fork data and transform intact.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    pool = set(bm.verts)
    pads = []
    while pool:
        island = []
        todo = [pool.pop()]
        while todo:
            v = todo.pop()
            island.append(v)
            for edge in v.link_edges:
                near = edge.other_vert(v)
                if near in pool:
                    todo.append(near)
                    pool.remove(near)
        if (
            max(abs(v.co.x) for v in island) > 0.74
            and min(v.co.z for v in island) > 5.66
        ):
            pads.extend(v.index for v in island)
    bm.free()
    assert len(pads) == 144
    group = o.vertex_groups.new(name="Transport faces, backing and stays")
    group.add(pads, 1.0, "REPLACE")
    mask = o.modifiers.new("Omit retired transport hardware", "MASK")
    mask.vertex_group = group.name
    mask.invert_vertex_group = True

bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath, compress=True)
