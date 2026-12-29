"""Verify the exported chamber, roller travel and retaining features.

blender -b --factory-startup --python-exit-code 1 --python models/boosters/src/chamber_check.py
Uses gameplay mesh nodes in booster metres and bell metres. The bell neck
and its seals have separate design checks. No rendering.
"""
from collections import Counter
from pathlib import Path
import math
import sys
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,'design/torso/backpack/parts')
import chamber as C


def frame(t):
    return Matrix.Translation(t[1]) @ Matrix(t[0]).to_4x4()


def rotation(degrees):
    return Matrix.Rotation(math.radians(degrees),4,'Z')


def up(z):
    return Matrix.Translation((0,0,z))


def key(part,copy=1):
    return f'BP-{part}__{copy:03d}'


def load():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    out = Path('models/boosters/output')
    expected = Counter({C.one(f'BP-{k}').pn:len(C.one(f'BP-{k}').placed)
                        for k in (151,156,157,162,166,178,185)})
    objects = {}
    for name in ('chamber','small_chamber','small_bell'):
        bpy.ops.import_scene.gltf(filepath=str((out/f'boosters_{name}.glb').resolve()))
        bpy.context.view_layer.update()
        for o in bpy.data.objects:
            if o.type != 'MESH' or o.name in objects:
                continue
            vertices = [o.matrix_world@v.co for v in o.data.vertices]
            faces = [list(f.vertices) for f in o.data.polygons]
            objects[o.name] = (vertices,faces)
        if name == 'chamber':
            assert Counter(k.split('__')[0] for k in objects) == expected
            for pn in expected:
                for copy,seat in enumerate(C.one(pn).placed,1):
                    points = objects[key(pn[3:],copy)][0]
                    assert all(math.isfinite(v) for p in points for v in p)
                    assert all(seat.lo[i]-.002 < v < seat.hi[i]+.002
                               for p in points for i,v in enumerate(p)), (pn,copy)
            print('Checked chamber positions',len(objects))
    return objects


def tree(name,transform=Matrix.Identity(4)):
    verts,faces = geo[name]
    return BVHTree.FromPolygons([transform@p for p in verts],faces)


def clear(group,pose,watch,step):
    for name in group:
        moving = tree(name,pose)
        for fixed,target in watch.items():
            overlaps = moving.overlap(target)
            if overlaps:
                bad.setdefault((name,fixed),(step,len(overlaps)))


def climb(side):
    # The second engine indexes its wedge nine of the sixteen screws further.
    alignment = frame(C.kit.BELL[side]).inverted() @ rotation(0 if side==1 else 202.5)
    still = {key(n):tree(key(n),alignment) for n in (151,156)}
    rollers = [key(n,i) for n in (253,254) for i in range(1,5)]
    for j in range(21):
        clear(rollers,up(-.30+j*.01)@rotation(-90),still,('lift',side,j))
    for j in range(91):
        clear(rollers,up(C.climb(j)-C.HOME)@rotation(j-90),still,('turn',side,j))
    for part in rollers[4:]:
        assert tree(part,up(-.006)).overlap(still[key(151)]), ('unretained',side,part)
    print('Bell side',side,'four rollers and pins, 21 heights and 91 angles, four stops')


def bayonet():
    other = {key(159):tree(key(159))}
    for j in range(31):
        clear([key(162)],up(.15-.005*j)@rotation(-30),other,('lower',j))
        clear([key(162)],rotation(-30+j),other,('bayonet',j))
    assert tree(key(162),up(.006)).overlap(other[key(159)]), 'bayonet does not hold'
    print('Jacket, 31 heights and 31 angles, lift restrained')


def armour():
    """The armour ring comes down over the eight spokes, its lip lands on their tips and every
    screw has a clear way through it into its spoke."""
    spokes = {key(160,i):tree(key(160,i)) for i in range(1,9)}
    for j in range(56):
        clear([key(161)],up(.55-.01*j),spokes,('armour ring',j))
    resting = [n for n,t in spokes.items() if tree(key(161),up(-.001)).overlap(t)]
    assert len(resting) == 8, ('armour ring rests on',resting)
    ring = tree(key(161))
    for a in C.ring_of(8,11.25):
        start,end = (Vector(C.pol(a,r,-1.75)) for r in (.55,.456))
        for x,y in ((0,0),(.0045,0),(-.0045,0),(0,.0045),(0,-.0045)):
            side = Vector((-math.sin(math.radians(a))*x,math.cos(math.radians(a))*x,y))
            hit = ring.ray_cast(start+side,(end-start).normalized(),(end-start).length)[0]
            assert hit is None, ('armour screw blocked',a,hit)
    print('Armour ring, 56 heights, rests on eight spokes, eight clear screw holes')


def vanes():
    seats = {key(n):tree(key(n)) for n in (164,165)}
    blades = [key(166,j) for j in range(1,13)]
    for j in range(31):
        clear(blades,up(.15-j*.005),seats,('slots',j))
    # The guide pegs bear against their holes. Check the axis and depth
    # directly because the two sides of a driven fit touch along the bore.
    ring = tree(key(177))
    for j in range(6):
        vertices = geo[key(178,j+1)][0]
        assert abs(max(p.z for p in vertices)+.900)<.0001
        for d in (.316,.336):
            centre = Vector(C.pol(30+60*j,d,-.940))
            peg = [p for p in vertices if p.z<-.949 and (p.xy-centre.xy).length<.008]
            # Triangulation leaves a centre vertex on each circular end.
            radii = [(p.xy-centre.xy).length for p in peg]
            assert sum(r>.0049 for r in radii)>=12
            assert all(r<.0001 or abs(r-.005)<.0001 for r in radii)
            for i in range(12):
                gap = ring.ray_cast(centre,Vector(C.pol(i*30,1)))[3]
                assert .0047 < gap < .0051,(j,d,i,gap)
            stop = ring.ray_cast(centre,Vector((0,0,-1)))[3]
            assert abs(stop-.011)<.0001,(j,d,stop)
    print('Twelve blades, 31 heights. Six guide lands and twelve press fits')


def valve():
    body = {key(185):tree(key(185))}
    for j in range(91):
        axis = C.turned(C.pol(C.FUEL,C.VP,C.SP),C.pol(C.FUEL,1),j)
        clear([key(187),key(188)],frame(axis),body,('valve',j))
    print('Disc and spindle, 91 angles')


if __name__ == '__main__':
    geo = load()
    bad = {}
    climb(1)
    climb(-1)
    bayonet()
    armour()
    valve()
    vanes()
    assert not bad,bad
    print('PASS chamber travel')
