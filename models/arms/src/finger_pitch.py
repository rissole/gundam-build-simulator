"""Check the exported tooth triangles, including the phases of all three seats.

blender -b --factory-startup --python-exit-code 1 -P models/arms/src/finger_pitch.py
"""
import math
import sys

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
sys.path.insert(0, 'design/arms/parts')
import finger


def teeth(number, station, offset):
    origin = Vector((.06, .14, -6.60-station-offset))
    candidates = [o for o in bpy.context.scene.objects if o.get('part_id') == f'AR-{number}'
                  and o['page'].startswith('finger.')]
    obj = min(candidates, key=lambda o: abs(o.location.z-origin.z))
    assert abs(obj.location.z-origin.z) < (.034 if number == 548 else .00001)
    points = [obj.matrix_world @ v.co - origin for v in obj.data.vertices]
    faces = [tuple(p.vertices) for p in obj.data.polygons]
    axis = 'Y' if number == 548 else 'X'

    def at(angle):
        rotation = Matrix.Rotation(angle, 3, axis)
        return BVHTree.FromPolygons([rotation @ v + origin for v in points], faces)
    return at


def sweep(station, driver, driven, turns, count):
    # One driver tooth (one full revolution for the single-start worm).
    # Hold the link still, turning its quadrant backwards in the link frame.
    for sample in range(97):
        fraction = sample/96
        a = driver(math.tau*fraction/turns)
        for error in (0, -.11, .11):
            b = driven(math.tau*(error-fraction)/count)
            assert bool(a.overlap(b)) == bool(error), (station, count, sample, error)


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='models/arms/output/arms_finger_drive.glb')
bpy.context.view_layer.update()
for station in finger.SUB.at_:
    sweep(station, teeth(545, station, finger.WS), teeth(548, station, 0), 1, finger.NQ)
    sweep(station, teeth(546, station, finger.MOT), teeth(547, station, finger.WS),
          finger.NP, finger.NG)
    print('PASS', station, 'both meshes at 97 positions, contact either side at 11% pitch')
