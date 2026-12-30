"""blender -b --factory-startup --python-exit-code 1 -P models/head/src/whole_head.py -- fit

Enclose each camera casting, glass and lamp stack in a vertical cylinder
about its yaw pivot. A separating direction for every triangle suffices.
Turn the pivot back into door coordinates. Subtract the maximum arc travel
to the nearest sample, so the lower bound also covers intermediate angles.
"""
import math
import numpy as np
from head import D


def vertices(o):
    return np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])


def triangles(objects):
    for o in objects:
        o.data.calc_loop_triangles()
        yield vertices(o)[[tuple(t.vertices) for t in o.data.loop_triangles]]


def clearance(tris, pivot, radius, moving):
    hinge = np.array(D.face.HINGE)
    step = math.radians(.5)
    a = np.arange(0,math.radians(D.face.OPEN)+step/2,step) if moving else np.zeros(1)
    x,y = pivot-hinge
    path = hinge + np.column_stack((x*np.cos(a)-y*np.sin(a),x*np.sin(a)+y*np.cos(a)))
    margin = math.hypot(x,y)*step/2 if moving else 0
    # Choose the best of 64 support planes for each triangle and pose.
    angles = np.arange(64)*math.pi/32
    normals = np.array([np.cos(angles),np.sin(angles)])
    projected = path @ normals
    # AABB rejection with a 50 mm cap on the reported clearance.
    cap = .05
    xy = tris[:,:,:2]
    keep = ((xy.max(1)>=path.min(0)-radius-margin-cap) &
            (xy.min(1)<=path.max(0)+radius+margin+cap)).all(1)
    bound = cap
    for chunk in np.array_split(xy[keep],1+keep.sum()//128):
        if not len(chunk):
            continue
        support = (chunk @ normals).min(1)
        bound = min(bound,(support[:,None,:]-projected).max(2).min()-radius-margin)
    return bound


def check(parts):
    camera = [o for o in parts if o['part_id'] in
              {'HD-631','HD-632','HD-648','HD-649','HD-653','HD-655','HD-658'}]
    assert len(camera)==14
    front = {group:np.concatenate(list(triangles(
             o for o in parts if o['page'].startswith(group+'.'))))
             for group in ('face','guards','bowl')}
    for sign in (1,-1):
        pivot = np.array([sign*D.camera.AX,D.camera.AY])
        v = np.concatenate([vertices(o) for o in camera if sign*o.location.x>0])
        r = np.linalg.norm(v[:,:2]-pivot,axis=1).max()
        for group,tri in front.items():
            active = tri[(tri[:,:,2].min(1)<=v[:,2].max()) & (tri[:,:,2].max(1)>=v[:,2].min())]
            gap = clearance(active,pivot,r,group=='face')
            print('Yaw cylinder',sign,round(1000*r,2),'mm against',group,
                  'horizontal bound in overlapping Z band',round(1000*gap,2),'mm',flush=True)
            assert gap>0
    # The complete web and liner blank of the three collars, before cutting slots.
    # Y(t) = hinge.y + (hinge.x-x) sin t + (y-hinge.y) cos t.
    # Both coefficients are positive, so the minimum is at one end.
    angle = math.radians(D.face.OPEN)
    x,y = D.face.HINGE
    rear = .998-(16.188-15.768)*68/457-.062
    low = min(rear,y+(x-.113)*math.sin(angle)+(rear-y)*math.cos(angle))
    for name,objects in [('guards', [o for o in parts if o['page'].startswith('guards.')]),
                          ('door',[o for o in parts if o['page'] in ('face.door','face.strap','face.hangf')])]:
        gap = low-max(vertices(o)[:,1].max() for o in objects)
        print('Vent web ahead of',name,round(1000*gap,2),'mm')
        assert gap>0
    # Separate mesh check of the folded returns at the hinge and both
    # guard ends. These poses are sampled, unlike the cylinder bound.
    from mathutils.bvhtree import BVHTree
    from mathutils import Matrix
    def tree(o, transform):
        return BVHTree.FromPolygons([transform @ v.co for v in o.data.vertices],
                                    [t.vertices[:] for t in o.data.polygons])
    mask, = [o for o in parts if o['part_id']=='HD-311']
    fixed = [(o.name,tree(o,o.matrix_world)) for o in parts
             if o['part_id'][:6] in ('HD-101','HD-102','HD-103','HD-542')]
    assert len(fixed)==7
    for step in range(381):
        R,t = D.face.swing(1-step/380)
        moved = tree(mask,Matrix.Translation(t) @ Matrix(R).to_4x4() @ mask.matrix_world)
        for name,other in fixed:
            assert not moved.overlap(other),(step/4,name)
    print('Mask clears the lug and all six guards at 381 poses')

    # Saved contact checks on each hand, with the cable and lock pin
    # installed, and the tapered rear ledge beside the ring diagonal.
    for a,b in [('HD-602','HD-603'),('HD-592','HD-212')]:
        def pair(number):
            objects = [o for o in parts if o['part_id'].split('-')[:2]==number.split('-')]
            assert len(objects)==2,(number,len(objects))
            return sorted(objects,key=lambda o:o.location.x)
        for first,second in zip(pair(a),pair(b)):
            assert not tree(first,first.matrix_world).overlap(tree(second,second.matrix_world)), (first.name,second.name)
        print(a,b,'no mesh crossing on either side')
