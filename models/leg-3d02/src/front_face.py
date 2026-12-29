"""Restore the plain LG-200 field on the L8 scene (77116e1a).
Run blender -b leg-3d02.blend --python-exit-code 1 -P src/front_face.py
"""
from pathlib import Path
import sys

import bmesh
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit/src"))
from finish import finish


def connected(faces):
    while faces:
        group = {faces.pop()}
        stack = list(group)
        while stack:
            for edge in stack.pop().edges:
                for face in edge.link_faces:
                    if face in faces:
                        faces.remove(face)
                        group.add(face)
                        stack.append(face)
        yield group


mesh = bpy.data.objects["LG-200__001"].data
bm = bmesh.new()
bm.from_mesh(mesh)
# Separate raised ivory insert. The recess below belongs to the continuous skin.
insert, = [g for g in connected(set(bm.faces))
           if min(v.co.z for f in g for v in f.verts) > 6.508
           and max(v.co.z for f in g for v in f.verts) < 7.650
           and max(v.co.y for f in g for v in f.verts) > .995]
bmesh.ops.delete(bm, geom=list(insert), context='FACES')
patches = []
for g in connected({f for f in bm.faces if mesh.materials[f.material_index].name == "K.Gap"}):
    verts = {v for f in g for v in f.verts}
    if min(v.co.x for v in verts) > -.35 or max(v.co.x for v in verts) < .35:
        continue
    # The panel and lowest slot have ivory sidewalls. Stop at the original lip.
    z = min(v.co.z for v in verts)
    for _ in range(2 if z < 7 else 1 if z < 8 else 0):
        g.update({h for f in g for e in f.edges for h in e.link_faces})
    rim = {v for f in g for v in f.verts if any(h not in g for h in v.link_faces)}
    patches.append((g, rim))
assert len(patches) == 4
for g, rim in patches:
    bmesh.ops.delete(bm, geom=list(g), context='FACES')
    # Follow the folds across the full width, including the crown bevels.
    left, right = [sorted((v for v in rim if v.co.x * side > 0), key=lambda v: v.co.z)
                   for side in (-1, 1)]
    assert len(left) == len(right)
    for a, b, c, d in zip(left, left[1:], right[1:], right):
        bm.faces.new((a, b, c, d))

# Use plane normals throughout the continuous shell, including narrow relief
# triangles. Keep the existing split normals and masks on all fittings.
bm.normal_update()
assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
shell = max(connected(set(bm.faces)), key=len)
for face in shell:
    face.smooth = False
bm.faces.index_update()
# Recompute cavities on both sides of each removed lip.
rims = set.union(*(rim for _, rim in patches))
fresh = [f.index for f in shell if any(v in rims for v in f.verts)]
bm.to_mesh(mesh)
bm.free()
mesh.update()
trial = mesh.copy()
finish(trial)
for index in fresh:
    for i in mesh.polygons[index].loop_indices:
        mesh.uv_layers["Detail"].data[i].uv = trial.uv_layers["Detail"].data[i].uv
        _, green, blue, _ = trial.color_attributes["COLOR_0"].data[i].color
        mesh.color_attributes["COLOR_0"].data[i].color = (.08, green, blue, 1)
bpy.data.meshes.remove(trial)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).resolve().parents[1] / "leg-3d02.blend"),
                            compress=True, relative_remap=False)
