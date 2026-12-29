"""Compare saved quarter turns to the axes of their bores. No writes.

blender -b --factory-startup --python-exit-code 1 -P models/head/src/guard_stud_fit.py
"""
import sys
sys.path.insert(0, 'models/head/src')


from design import stud_place

if __name__ == '__main__':
    import bpy
    import numpy as np
    from head import Run, design

    run = Run('head_guards', ['HD-121'])
    part = run.parts['HD-121']
    with bpy.data.libraries.load('models/head/head_guards.blend') as (_, dst):
        dst.collections = ['head_guards']
    collection = dst.collections[0]
    bpy.context.scene.collection.children.link(collection)
    bpy.context.view_layer.update()
    _, centre, direction, *_ = design.solid(part.piece.add[0])
    # Both ends, in metres. Inspect the vector too: the centre alone can
    # lie close to the bore even when the tip has missed the shank hole.
    source = np.array([centre, np.array(centre)+.025*np.array(direction)])
    wrong = []
    for i, (_, q) in enumerate(design.of('HD-121'), 1):
        name = f'HD-121__{i:03d}'
        _, p, n, *_ = design.solid(q.piece.add[0])
        target = np.array([q.put(p), q.put(np.array(p)+.025*np.array(n))])
        transform = np.array(collection.objects[name].matrix_world)
        saved = (source-part.at)@transform[:3,:3].T+transform[:3,3]
        R, t, _, _ = stud_place(part.q, q)
        candidate = source@np.array(R).T+t
        assert np.max(abs(candidate-target)) < 1e-8, name
        miss = np.linalg.norm(saved-target, axis=1).max()
        print(name, 'largest endpoint error (mm)', round(1000*miss, 4))
        if miss > .00001:
            wrong.append(name)
    print('Exact frame trial aligned all ten axes.')
    assert not wrong, ('Saved axes differ from the drawing', wrong)
