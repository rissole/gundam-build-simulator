"""Locate installed copies in the nine hand models, in arm coordinates."""
import os
import re

import bpy

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
RUNS = ('finger_bones', 'finger_ends', 'finger_armour', 'hand_grip', 'hand_armour',
        'palm_plate', 'palm_cases', 'palm_frame', 'thumb', 'hand_drive')


def models():
    return [os.path.join(ROOT, 'models/arms/arms_' + run + '.blend') for run in RUNS]


def finger_offset(y, short):
    # The two source fingers stand on the positive side of the palm.
    return (0, y - (.42 if short else .14), 0)


class HandMeshes:
    def __init__(self, files):
        self.parts = {}
        self.bounds = {}
        for path in files:
            with bpy.data.libraries.load(os.path.join(ROOT, path)) as (src, dst):
                dst.objects = list(src.objects)
            for obj in dst.objects:
                if not obj or obj.type != 'MESH':
                    continue
                match = re.fullmatch(r'(AR-\d+)(?:__\d+)?(?:\.\d+)?', obj.name)
                if match:
                    bpy.context.scene.collection.objects.link(obj)
                    obj.hide_render = True
                    self.parts.setdefault(match[1], []).append(obj)
        bpy.context.view_layer.update()
        for group in self.parts.values():
            for obj in group:
                points = [obj.matrix_world @ v.co for v in obj.data.vertices]
                self.bounds[obj] = tuple((min(axis), max(axis)) for axis in zip(*points))

    def nearest(self, number, placement, shift):
        def error(obj):
            return max(abs(x + shift[i] - y)
                       for i, bounds in enumerate(self.bounds[obj])
                       for x, y in zip(bounds, (placement.lo[i], placement.hi[i])))
        obj = min(self.parts[number], key=error)
        delta = error(obj)
        assert delta < .012, f'{placement.key} differs from its drawing by {delta*1000:.1f} mm'
        return obj, delta
