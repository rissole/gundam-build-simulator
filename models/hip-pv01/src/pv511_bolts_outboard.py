"""Flip the four PV-511 lug bolts and their washers to outboard heads (front review r2, fix 1).

Run on hip-pv01.blend (saves it; refuses a second run):
  /opt/homebrew/bin/blender --background models/hip-pv01/hip-pv01.blend \
      --python-exit-code 1 -P models/hip-pv01/src/pv511_bolts_outboard.py

Before: PV-H24080 + W-24 (6305/6306 left, 6311/6312 right) seated on the inboard face
of ctx_lug_511 (|X| 1.771), shank through the lug into PV-511, withdrawing inboard
into ctx_PV-110_crown. After: seated on PV-511's lug flange outboard face (|X| 1.875,
measured here), shank through PV-511's through bore into the lug, withdrawal, axis
and seat all point outboard (sX), so they come out once PV-510 is off. Object
transforms and extras only: shared meshes, materials and the finish are untouched.
"""
import math

import bmesh
import bpy
from mathutils import Euler, Vector
from mathutils.bvhtree import BVHTree

FLANGE_OUT = 1.875  # |X| of PV-511's lug flange outboard face (13L: lug 1.825 + 50 mm)
BORE_PROBE = 0.0125  # off-axis ray radius: inside the flange, outside the bore
SETS = {-1: ("PV-511__001", ("6305", "6306")), 1: ("PV-511__002", ("6311", "6312"))}

dg = bpy.context.evaluated_depsgraph_get()


def flange_face(owner, s, y, z):
    """Outermost face of the owner along sX at the bolt station, just off the bore."""
    o = bpy.data.objects[owner].evaluated_get(dg)
    bm = bmesh.new()
    bm.from_mesh(o.to_mesh())
    bm.transform(o.matrix_world)
    tree = BVHTree.FromBMesh(bm)
    bm.free()
    o.to_mesh_clear()
    hit = tree.ray_cast(Vector((s * 2.6, y, z + BORE_PROBE)), Vector((-s, 0, 0)), 2.0)[0]
    assert hit is not None, f"{owner}: no flange face at Y {y}"
    return abs(hit.x)


meshes = {n: bpy.data.meshes[n].users for n in ("PV-H24080", "W-24")}
for s, (owner, nums) in SETS.items():
    for num in nums:
        bolt, washer = bpy.data.objects[f"PV-H24080__{num}"], bpy.data.objects[f"W-24__{num}"]
        seat = list(bolt["seat"])
        x = flange_face(owner, s, seat[1], seat[2])
        assert abs(x - FLANGE_OUT) < 5e-4, f"{owner} flange at |X| {x:.4f}, expected {FLANGE_OUT}"
        for o in (bolt, washer):
            assert o["owner"] == owner and list(o["seat"]) == seat, o.name
            if list(o["withdrawal"]) != [-s, 0, 0]:
                raise SystemExit(f"FAIL {o.name}: withdrawal {list(o['withdrawal'])} is not inboard; already flipped?")
            new_seat = [s * FLANGE_OUT, seat[1], seat[2]]
            # Local +Z (head side) points along sX: Ry(s*90 deg) maps Z to (s, 0, 0).
            o.rotation_mode = "XYZ"
            o.rotation_euler = Euler((0.0, s * math.pi / 2, 0.0))
            o.location = new_seat
            o["withdrawal"] = [s, 0, 0]
            o["axis"] = [s, 0, 0]
            o["seat"] = new_seat
            print(f"{o.name}: seat {seat[0]:+.3f} -> {new_seat[0]:+.3f}, withdrawal/axis [{s:+d}, 0, 0]")

bpy.context.view_layer.update()
for s, (owner, nums) in SETS.items():
    for num in nums:
        for o in (bpy.data.objects[f"PV-H24080__{num}"], bpy.data.objects[f"W-24__{num}"]):
            z = o.matrix_world.col[2].xyz
            assert (z - Vector((s, 0, 0))).length < 1e-6 and abs(o.matrix_world.to_3x3().determinant() - 1) < 1e-6, o.name
assert {n: bpy.data.meshes[n].users for n in meshes} == meshes, "mesh sharing changed"
bpy.ops.wm.save_mainfile()
print("saved", bpy.data.filepath)
