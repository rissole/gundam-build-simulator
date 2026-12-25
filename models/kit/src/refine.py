"""Give the small parts of accepted .blend files the finer finish of skin.py, without touching their shape.

  blender --background --factory-startup --python models/kit/src/refine.py -- FILE.blend [FILE.blend ...]

Every mesh skin.share() calls small gets new Detail UVs and COLOR_0; its points, faces, finishes and normals stay
as they were, compared before and after. Wear painted by hand stays too, with only the relief lowered. Saves in place.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from skin import share, skin


def grab(items, key, n):
    a = np.empty(len(items)*n, np.float32)
    items.foreach_get(key, a)
    return a.reshape(-1, n)


def shape(m):
    return [grab(m.vertices, 'co', 3), grab(m.loops, 'vertex_index', 1), grab(m.polygons, 'loop_total', 1), grab(m.polygons, 'material_index', 1), grab(m.corner_normals, 'vector', 3)]


def colours(m): return grab(m.color_attributes['COLOR_0'].data, 'color', 4)


def refine(o):
    m = o.data
    a = share([tuple(v.co) for v in m.vertices])
    if a == 1 or 'COLOR_0' not in m.color_attributes or colours(m)[:, 3].min() < 1: return None
    before, worn = shape(m), colours(m)
    skin(o)
    own = abs(colours(m)-worn).max() > .002            # its wear isn't what skin() gives: painted by its script
    skin(o, fine=True)
    if own:
        worn[:, 3] = a*a
        m.color_attributes['COLOR_0'].data.foreach_set('color', worn.ravel())
    m.normals_split_custom_set(before[-1].tolist())
    m.update()
    after = shape(m)
    assert all(len(p) == len(q) for p, q in zip(before, after)), m.name
    off = [abs(p-q).max() for p, q in zip(before, after)]
    assert max(off[:4]) == 0 and off[4] < 2e-3, (m.name, off)
    return a, own


for path in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(path))
    done = {}
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.data.name not in done: done[o.data.name] = refine(o)
    small = {k: v for k, v in done.items() if v}
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_mainfile(compress=True)
    print('refined', os.path.basename(path), len(small), 'of', len(done), 'meshes; shape unchanged; own wear kept on', [k for k, v in small.items() if v[1]])
