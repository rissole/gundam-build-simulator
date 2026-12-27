"""Reopen pump hardware, check its public screw, fits and insertion paths.

blender -b --factory-startup --python-exit-code 1 --python models/boosters/src/pump_hardware_check.py
For the standalone study, append -- PATH_TO_CHEST_HARDWARE.glb.
"""
from collections import Counter
from pathlib import Path
import math
import sys

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
sys.path.insert(0, 'design/torso/backpack/parts')
import pump as P

OUT = Path('models/boosters/output')
CHEST = (Path(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv
         else Path('game/workshop/assets/chest/hardware.glb'))
HARDWARE = 'boosters_pump_hardware'
SCREW = 'H-06016'
NUMBERS = {'B-30062': 2, 'R-62': 1, 'OR-072': 2, 'OR-098': 1, 'OR-218': 3}
# Blender Z up. The register uses upright([0,1,0]) for all these seats.
ORIENT = Matrix.Rotation(-math.pi/2, 3, 'Z')
UP = Vector((0,0,1))


def read(path, only=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
    bpy.context.view_layer.update()
    result = {}
    for obj in bpy.data.objects:
        if obj.type != 'MESH' or (only and obj.name != only):
            continue
        verts = [obj.matrix_world@v.co for v in obj.data.vertices]
        faces = [tuple(f.vertices) for f in obj.data.polygons]
        if path.stem == HARDWARE:
            assert obj['part_id'] == obj.name.split('__')[0]
            pts = [tuple(v) for v in verts]
            pairs = Counter((pts[f[i-1]],pts[f[i]]) for f in faces for i in range(3))
            assert all(a != b and n == pairs[b,a] == 1 for (a,b),n in pairs.items())
            assert all(math.isfinite(t) for v in verts for t in v)
            assert len(faces) <= {'OR-098':520, 'OR-218':620}.get(obj['part_id'],420)
        result[obj.name] = verts, faces
    return result


def tree(geo):
    return BVHTree.FromPolygons(*geo, all_triangles=True)


def moved(geo, delta):
    return [v + delta for v in geo[0]], geo[1]


def install(q):
    name = q.key.split('@')[0]
    if q.key == 'OR-072@pipe':
        name = 'OR-072__pipe'
    if q.key == 'OR-218@return':
        name = 'OR-218__return'
    pos = (Vector(q.lo)+Vector(q.hi))/2
    pos.z = q.hi[2]-.006 if name == SCREW else q.lo[2]
    return name, pos


def placed(name, pos, inset=False):
    verts, faces = stock[name]
    local = [ORIENT@v for v in verts]
    if inset:
        # Keep coplanar end contacts out of BVH. Keep thread tips out
        # of intentional thread engagement in the ten-sided tapped holes.
        z = max(v.z for v in local)/2
        for v in local:
            if name == SCREW and v.z <= .000001 and v.xy.length <= .00301:
                v.xy *= min(1, .00283/v.xy.length) if v.xy.length else 1
            if name == SCREW:
                v.z += .00001
            else:
                v.z += .00001 if v.z < z else -.00001
    return moved((local, faces), pos)


def routes():
    existing, numbers = {}, Counter()
    faults = {}
    order = [p for p in P.pieces if p.pn in
             ('B-30062','BP-110','BP-111','BP-112','B-30062@upper','R-62')]
    assert [p.pn for p in order] == ['B-30062','BP-110','BP-111','BP-112','B-30062@upper','R-62']
    for piece in P.pieces:
        number = piece.pn.split('@')[0]
        if number.startswith('BP-'):
            for i, q in enumerate(piece.placed, 1):
                key = f'{number}__{i:03}'
                existing[key] = seated[key]
        if number not in NUMBERS and number != SCREW:
            continue
        for q in piece.placed:
            numbers[number] += 1
            name, pos = install(q)
            full = placed(name, pos)
            points = full[0]
            assert abs(min(v.z for v in points)-q.lo[2]) < .00001, (name,q.lo)
            rise = .0002 if name == 'OR-218__return' else 0
            assert abs(max(v.z for v in points)-q.hi[2]-rise) < .00001, (name,q.hi)
            state = 'R-62__squeezed' if name == 'R-62' else name
            delta = Vector(q.turn(piece.way[0]))
            for i in range(61):
                obj = tree(placed(state, pos+delta*(i/60), True))
                for other, bvh in existing.items():
                    if obj.overlap(bvh):
                        faults.setdefault((q.key, 'insert', other), i)
            obj = tree(placed(name, pos, True))
            for other, bvh in seated.items():
                if obj.overlap(bvh):
                    faults.setdefault((q.key, 'seated',other), 0)
            existing[f'{q.key}.{numbers[number]}'] = tree(full)
    print('Each pump, 61 heights', numbers, 'crossings', faults)
    assert numbers == Counter(NUMBERS) + Counter({SCREW:11})
    return faults


def check_sections():
    def volume(name):
        verts, faces = stock[name]
        return sum(verts[a].dot(verts[b].cross(verts[c]))/6 for a,b,c in faces)
    for seat in ('OR-218__return','OR-072__pipe'):
        base = seat.split('__')[0]
        assert volume(seat) > 0
        assert abs(volume(seat)/volume(base)-1) < .0001
    assert max(v.xy.length for v in stock['R-62__squeezed'][0]) < .03061
    assert min(v.xy.length for v in stock['R-62'][0]) > .02849
    print('Both compression volumes and circlip radii checked')


def key(n, i=1):
    return f'BP-{n}__{i:03}'


def contacts():
    # Both axial faces, down to the lands and up to the covers. A seam
    # between BP-124's two halves is deliberately between probes.
    faces = {
        'OR-072': (108, 116, .0345),
        'OR-072@pipe': (130, 123, .0345),
        'OR-098': (125, 126, .04725),
        'OR-218': (108, 123, .1077),
        'OR-218@return': (123, 124, .1077),
        'OR-218@first': (124, 125, .1077),
        'B-30062': (105, 110, .017),
        'B-30062@upper': (110, 114, .017),
    }
    def axial(n, point, up):
        candidates = [b.ray_cast(point-up*.001, up)[3] for k, b in seated.items()
                      if k.startswith(f'BP-{n}__')]
        gap = min((abs(x-.001) for x in candidates if x is not None),default=1)
        assert gap < .00001, (n,point,gap)
    probes = 0
    for k, (lo, hi, r) in faces.items():
        name, pos = install(P.place(k).placed[0])
        obj = tree(placed(name, pos))
        for i in range(24):
            offset = Vector(P.at(r, 15*i+7.5, 0))
            for body_id, up in ((lo,-UP),(hi,UP)):
                p = obj.ray_cast(pos+offset+up*.020,-up)[0]
                assert p is not None, (k,i)
                axial(body_id,p,up)
                probes += 1
    # The common 9 mm cap bears on an annulus in every location.
    screw = stock[SCREW][0]
    assert abs(max(v.xy.length for v in screw) - .0045) < .000001
    assert abs(max(v.z for v in screw) - .006) < .000001
    for slot, support in [('shaft',104),('seal',116),('elbow',125)]:
        for q in P.place(SCREW+'@'+slot).placed:
            name, pos = install(q)
            obj = tree(placed(name,pos))
            for angle in range(0,360,30):
                at = pos + Vector(P.at(.0038, angle, 0))
                p = obj.ray_cast(at-UP*.001, UP)[0]
                assert p and abs(p.z-pos.z) < .00001, (slot, angle,p)
                axial(support,p,-UP)
                probes += 1
    print('Land contacts', probes)


def motion():
    # Check the closing travel of the plier ears and the turn of the shaft
    # against the installed stationary pieces. At the two faces of a bearing
    # the 10 µm backing-off is only to exclude coincident end contacts.
    pos = install(P.place('R-62').placed[0])[1]
    for i in range(61):
        blend = i/60
        radius = 27.95 + 3.2*blend
        points = []
        verts, triangles = stock['R-62'][0], stock['R-62'][1]
        for p in verts:
            theta = math.atan2(p.y,p.x) % math.tau
            angle = math.pi+(theta-math.pi)*31.15/radius
            v = Vector(P.at(p.xy.length + .001*(radius-31.15), math.degrees(angle), p.z))
            points.append(pos+ORIENT@v)
        obj = tree((points, triangles))
        for n in (104,108,114):
            assert not obj.overlap(seated[key(n)]), (i,n)
    fixed = [tree(placed(*install(P.place(k).placed[0]), inset=True))
             for k in ('B-30062','B-30062@upper','R-62','OR-072')]
    for i in range(120):
        rot = Matrix.Rotation(math.radians(i*3), 3, 'Z')
        for n in (104,105,110,114):
            verts, faces = body[key(n)]
            moving = tree(([rot@v for v in verts],faces))
            assert not any(moving.overlap(other) for other in fixed), (i,n)
    print('Spring release 61 radii, shaft assembly 120 angles')


if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=str((OUT.parent/(HARDWARE+'.blend')).resolve()))
    for image in bpy.data.images:
        if image.type == 'IMAGE':
            assert not image.packed_file and image.filepath.startswith('//')
            assert Path(bpy.path.abspath(image.filepath)).is_file(), image.filepath
    stock = read(OUT/(HARDWARE+'.glb'))
    assert set(stock) == set(NUMBERS) | {'OR-072__pipe','OR-218__return','R-62__squeezed'}
    stock.update(read(CHEST, SCREW))
    body = read(OUT/'boosters_pump.glb') | read(OUT/'boosters_small_pump.glb')
    assert len(body) == 54
    seated = {k:tree(g) for k, g in body.items()}
    assert not routes()
    check_sections()
    contacts()
    motion()
