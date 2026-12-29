"""Reopen the chamber hardware and check both installed sets against GLBs.

blender -b --factory-startup --python-exit-code 1 --python models/boosters/src/chamber_hardware_check.py
The offline booster register must include the chamber seals. For pre-transfer
checks append -- PATH_TO_TRIAL_REGISTER.json PATH_TO_PUBLIC_CHECKOUT.
"""
from collections import Counter
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

sys.dont_write_bytecode = True
sys.path.insert(0, 'models/boosters/src')
from pump_hardware_check import OUT, read, tree
import chamber as C

NAME = 'boosters_chamber_hardware'
ASSETS = 'game/workshop/assets'
UP = Vector((0,0,1))
COUNTS = {'OR-037':4, 'OR-068':1, 'OR-327':2, 'OR-410':2, 'H-06016':8, 'H-08025':8}
LIMIT = {'OR-037':260, 'OR-068':320, 'OR-327':620, 'OR-410':620}


def load():
    if '--' in sys.argv:
        register, checkout = map(Path, sys.argv[sys.argv.index('--')+1:])
    else:
        checkout = Path('.')
        register = Path(ASSETS)/'boosters/rest/booster-rest.json'
    ledger = json.loads(register.read_text())
    bpy.ops.wm.open_mainfile(filepath=str((OUT.parent/(NAME+'.blend')).resolve()))
    for image in bpy.data.images:
        if image.type == 'IMAGE':
            assert not image.packed_file and image.filepath.startswith('//')
            assert Path(bpy.path.abspath(image.filepath)).is_file()
    assert all(o.type=='MESH' and len(o.data.materials)==1 and
               o.data.materials[0].name=='K.Rubber' for o in bpy.data.objects)
    print('Relative textures', [i.filepath for i in bpy.data.images if i.type=='IMAGE'])
    meshes = read(OUT/(NAME+'.glb'))
    assert set(meshes) == set(LIMIT) | {'OR-327__cover','OR-410__turn'}
    volumes = {}
    for name, (verts, faces) in meshes.items():
        number = name.split('__')[0]
        assert bpy.data.objects[name]['part_id'] == number
        assert len(faces) <= LIMIT[number]
        pts = [tuple(v) for v in verts]
        edges = Counter((pts[f[i-1]],pts[f[i]]) for f in faces for i in range(3))
        assert all(a!=b and n==edges[b,a]==1 for (a,b),n in edges.items())
        volumes[name] = math.fsum(verts[a].dot(verts[b].cross(verts[c]))/6 for a,b,c in faces)
        assert volumes[name]>0
    for name, v in volumes.items():
        assert abs(v/volumes[name.split('__')[0]] - 1) < .0001, volumes
    for group, number in [('chest','H-06016'),('leg-engine','H-08025')]:
        meshes.update(read(checkout/ASSETS/group/'hardware.glb',number))
    common = read(checkout/'models/hardware/output/boosters.glb')
    meshes.update({n:common[n] for n in ('D-10030','H-10035','H-12035')})
    for group in ('chamber','small_chamber'):
        meshes.update(read(OUT/f'boosters_{group}.glb'))
    return ledger, meshes


def pose(data):
    x,y,z = data['position']
    i,j,k,w = data['quaternion']
    return Matrix.Translation((x,-z,y)) @ Quaternion((w,i,-k,j)).normalized().to_matrix().to_4x4()


def shape(node, transform, inset=False):
    verts, faces = meshes[node]
    if inset:
        verts = [v.copy() for v in verts]
        lo, hi = min(v.z for v in verts), max(v.z for v in verts)
        mid = (hi+lo)/2
        r = [v.xy.length for v in verts]
        mean = (min(r)+max(r))/2
        for v in verts:
            if node.startswith('H-'):
                # Keep the shank within the core of its tapped bore.
                thread = .00283 if node=='H-06016' else .00378
                if v.z<=.000001 and v.xy.length < thread*1.07:
                    v.xy *= min(1,thread/max(1e-8,v.xy.length))
                v.z += .00001
            else:
                v.xy += v.xy.normalized()*(.00001 if v.xy.length<mean else -.00001)
                v.z += max(-.00001,min(.00001,mid-v.z))
    return tree(([transform@v for v in verts],faces))



def contacts(seat, node, at, seated, visits):
    """Probe the actual two sealing faces or the underside of the cap."""
    radial = {'OR-410':(162,159), 'OR-327@liner':(163,162),
              'OR-068':(174,185), 'OR-037':(173,169 if at.translation.z > -1.1 else 162)}
    screws = {'catch':154, 'cross':173, 'disc':187, 'valve':189, 'cover':169, 'band':172}
    obj = shape(node, at)
    count = 192 if seat in radial else 24
    for i in range(count):
        a = math.tau*(i+.25)/count
        d = Vector((math.cos(a),math.sin(a),0))
        if seat in radial:
            r = {'OR-327':.1626,'OR-410':.2036,'OR-037':.017,'OR-068':.0327}[node]
            start = d*r + UP*(.00175 if node=='OR-327' else .002)
            targets = [(-d,radial[seat][0]),(d,radial[seat][1])]
        elif seat=='OR-327@cover':
            # Follow the centre of the flat even between the polygon tips.
            start = d*(.163*math.cos(math.pi/48)/math.cos(a%(math.tau/48)-math.pi/48)) + UP*.00125
            targets = [(-UP,167),(UP,169)]
        else:
            start = d*(.0038 if node=='H-06016' else .0052)
            targets = [(-UP,screws[seat.split('@')[1]])]
        for direction,number in targets:
            ray = at.to_3x3() @ direction
            pt = at @ start
            if seat.startswith('H-'):
                land = obj.ray_cast(pt+ray*.0004,-ray)[0]
                pt -= ray*.0002
            else:
                land = obj.ray_cast(pt,ray)[0]
            assert land, (seat,i)
            hits = [b.ray_cast(pt,ray)[0] for k,b in seated.items() if k.startswith(f'BP-{number}__')]
            gap = min(((land-hit).length for hit in hits if hit), default=1)
            assert gap < .00001, (seat,number,i,gap)
            visits['contacts'] += 1


def slide(v):
    return Matrix.Translation(v)


def travel(seat, node, at, seated, faults, visits):
    """The ring rides the grooved part. The valve moves over its seal."""
    def sweep(name, path, against, stage):
        targets = {k:b for k,b in seated.items() if int(k[3:6]) in against}
        assert targets
        for i, transform in enumerate(path):
            item = shape(name, transform @ at, True)
            for k,b in targets.items():
                if item.overlap(b):
                    faults.setdefault((seat,stage,k), i)
            visits[stage] += 1

    def linear(delta):
        return (slide(delta*(i/60)) for i in range(61))

    if seat in ('OR-410','OR-327@liner','OR-037','OR-068'):
        # Stretch over the free lip before mounting its carrier. Upper
        # jacket groove first. The fuel elbow is already on the chamber.
        # Compensate the radial scale along the axis for constant volume.
        carrier,scale,travel_mm = {
            'OR-410':(162,1.025,-90), 'OR-327@liner':(163,1.035,-25),
            'OR-037':(173,1.19,-24), 'OR-068':(174,1.11,150)}[seat]
        name = node+'__turn' if seat=='OR-410' else node
        targets = [body for key,body in seated.items() if key.startswith(f'BP-{carrier}__')]
        if seat=='OR-068':
            targets = [body for key,body in seated.items() if 157<=int(key[3:6])<=184]
        assert targets
        mid = UP*(.00175 if seat=='OR-327@liner' else .002)
        for i in range(81):
            s = 1+(scale-1)*min(1,i/20)
            offset = UP*(travel_mm*.001*max(0,i-20)/60)
            matrix = at @ slide(mid+offset) @ Matrix.Diagonal((s,s,s**-2,1)) @ slide(-mid)
            piece = shape(name,matrix,True)
            if any(piece.overlap(b) for b in targets):
                faults.setdefault((seat,'stretch'),i)
            visits['stretch'] += 1

    if seat=='OR-410':
        spin = lambda i: Matrix.Rotation(math.radians(i),4,'Z')
        sweep(node+'__turn', (slide(UP*(.4*i/60))@spin(-30) for i in range(61)),
              range(157,162),'jacket')
        sweep(node+'__turn', (spin(-i) for i in range(31)), range(157,162),'bayonet')
    elif seat=='OR-327@liner':
        sweep(node,linear(UP*.4),range(157,163),'liner')
    elif seat=='OR-327@cover':
        sweep(node,linear(UP*.2),range(157,169),'cover groove')
        sweep(node,linear(-UP*.2),[169],'cover')
    elif seat=='OR-037':
        sweep(node,linear(at.to_3x3()@UP*.25),range(157,173),'crossover')
    elif seat=='OR-068':
        sweep(node,linear(-UP*.2),[185],'valve')
    else:
        label = seat.split('@')[1]
        stop = {'catch':154,'cover':169,'band':172,'cross':173,'disc':188,'valve':189}[label]
        run = {'catch':.1,'cover':.12,'band':.08,'cross':.036,'disc':.1,'valve':.08}[label]
        sweep(node,linear(at.to_3x3()@UP*run),range(151 if label=='catch' else 157,stop+1),'screw')
        if label=='disc':
            def turn(i):
                R, t = C.turned(C.pol(C.FUEL,C.VP,C.SP),C.pol(C.FUEL,1),i)
                return slide(t) @ Matrix(R).to_4x4()
            sweep(node,(turn(i) for i in range(91)),[185,174],'disc turn')


def check(unit):
    frame = 'booster.right' if unit==1 else 'booster.left'
    main = pose(ledger['frames'][frame])
    left = pose(ledger['frames']['booster.left.wedge'])
    turned = main.inverted() @ left if unit==2 else Matrix.Identity(4)
    wanted = Matrix.Rotation(math.radians(202.5 if unit==2 else 0),4,'Z')
    assert all(abs(turned[i][j]-wanted[i][j]) < .000005 for i in range(4) for j in range(4))
    rows = {uid:v for uid,v in ledger['sources'].items() if v['sub']=='chamber' and v['unit']==unit}
    assert len(rows)==159
    seated, hardware, others, faults = {}, {}, {}, {}
    for uid, row in rows.items():
        node = row['node']
        if row['family'] in COUNTS:
            assert node == ('OR-327__cover' if row['seat']=='OR-327@cover' else row['family'])
        if row['frame']!=frame:
            assert unit==2 and row['frame']=='booster.left.wedge'
        if node.startswith('BP-'):
            at = turned if row['frame']!=frame else Matrix.Identity(4)
            seated[node] = shape(node, at)
        else:
            at = (turned if row['frame']!=frame else Matrix.Identity(4)) @ pose(row)
            others[uid] = shape(node,at)
            if node.split('__')[0] in COUNTS:
                hardware[uid] = (row['seat'],node,at)
    assert Counter(rows[u]['family'] for u in hardware) == COUNTS
    for uid,(seat,node,at) in hardware.items():
        piece = shape(node, at, True)
        for key,body in (seated | others).items():
            if key==uid:
                continue
            hits = piece.overlap(body)
            if hits:
                faults[seat,uid,key]=len(hits)
    assert len(seated)==89 and len(others)==70
    visits = Counter()
    for uid,(seat,node,at) in hardware.items():
        contacts(seat,node,at,seated,visits)
        travel(seat,node,at,seated,faults,visits)
    print('Paths and contacts',visits)
    print('Set', unit, len(seated), 'body meshes',len(hardware),'hardware, seated faults',faults)
    return faults


if __name__=='__main__':
    ledger, meshes = load()
    faults = [check(n) for n in [1,2]]
    assert not any(faults)
