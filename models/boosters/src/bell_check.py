"""Read back group 07 with both engine indexes. Bell metres throughout.

blender -b --factory-startup --python-exit-code 1 --python models/boosters/src/bell_check.py
"""
from collections import Counter
from pathlib import Path
import json
import math
import sys
import bpy
import numpy as np
from mathutils import Matrix, Vector, Quaternion
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode=True
sys.path.insert(0,'design/torso/backpack/parts')
import bell as B
import chamber as C


def key(number,copy=1):
    return f'BP-{number}__{copy:03d}'


def up(z):
    return Matrix.Translation((0,0,z))


def turn(a):
    return Matrix.Rotation(math.radians(a),4,'Z')


def read():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    out=Path('models/boosters/output')
    expected={f'{piece.pn}__{j:03d}':seat for piece in B.pieces
              if piece.pn.startswith('BP-') for j,seat in enumerate(piece.placed,1)}
    geo={}
    for source in ('bell','small_bell','chamber','small_chamber','shells_b','shells_e',
                   'small_shells','small_seals','barrel_b'):
        bpy.ops.import_scene.gltf(filepath=str((out/f'boosters_{source}.glb').resolve()))
        bpy.context.view_layer.update()
        for obj in bpy.data.objects:
            if obj.type!='MESH' or obj.name in geo:
                continue
            verts=[obj.matrix_world@v.co for v in obj.data.vertices]
            faces=[tuple(f.vertices) for f in obj.data.polygons]
            geo[obj.name]=verts,faces
        if source=='bell':
            pn={251,255,256,259,262,267,271,272,275}
            assert set(geo)=={k for k in expected if int(k[3:6]) in pn}
        if source=='small_bell':
            assert set(geo)==set(expected),set(geo)^set(expected)
            for name,seat in expected.items():
                verts,faces=geo[name]
                assert all(math.isfinite(x) and seat.lo[i]-.002<x<seat.hi[i]+.002
                           for v in verts for i,x in enumerate(v)),name
                points=list(map(tuple,verts))
                edges=Counter(tuple(sorted((points[f[i-1]],points[f[i]])))
                              for f in faces for i in range(3))
                assert all(a!=b and n==2 for (a,b),n in edges.items()),name
            print(len(expected),'bell BP meshes, bounds and welded edges,',
                  sum(len(f) for v,f in geo.values()),'placed triangles')
    return geo


def tree(name,pose=Matrix.Identity(4)):
    verts,faces=geo[name]
    return BVHTree.FromPolygons([pose@v for v in verts],faces,all_triangles=True)


def travel(label,group,poses,watch):
    for i,pose in enumerate(poses):
        for name in group:
            moving=tree(name,pose)
            for target,fixed in watch.items():
                hits=moving.overlap(fixed)
                if hits:
                    bad.setdefault((label,name,target),(i,len(hits)))
    if label!='Insert':
        print(label,len(group),'pieces',len(poses),'positions')


def stock():
    """Read the two installed sets from the register. Keep true spring
    clearances and separate only the flat seal contacts by ten microns."""
    reg=json.loads(Path('game/workshop/assets/boosters/rest/booster-rest.json').read_text())
    name='boosters_bell_hardware'
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(Path(reg['models'][name]).resolve()))
    bpy.context.view_layer.update()
    parts={}
    for obj in bpy.data.objects:
        if obj.type!='MESH':
            continue
        assert obj['part_id']==obj.name.split('__')[0]
        verts=[obj.matrix_world@v.co for v in obj.data.vertices]
        faces=[tuple(f.vertices) for f in obj.data.polygons]
        pts=list(map(tuple,verts))
        edges=Counter((pts[f[i-1]],pts[f[i]]) for f in faces for i in range(3))
        assert all(a!=b and n==edges[b,a]==1 for (a,b),n in edges.items())
        assert math.fsum(verts[a].dot(verts[b].cross(verts[c])) for a,b,c in faces)>0
        parts[obj.name]=verts,faces

    clips={}
    for unit in (1,2):
        counts=Counter()
        for uid,row in reg['sources'].items():
            if row['model']!=name or row['unit']!=unit or row['sub']!='bell':
                continue
            number=row['family']
            counts[number]+=1
            x,y,z=row['position']
            i,j,k,w=row['quaternion']
            pose=Matrix.Translation((x,-z,y))@Quaternion((w,i,-k,j)).normalized().to_matrix().to_4x4()
            x,y,z=reg['ways'][uid][0]
            way=Vector((x,-z,y))
            verts,faces=parts[row['node']]
            if number=='R-16':
                assert row['insertion_node']=='R-16__spread'
                copy=counts[number]
                local=[pose@v for v in verts]
                if unit==1:
                    clips[uid]=(local,faces)
                fixed=BVHTree.FromPolygons(local,faces,all_triangles=True)
                pin=key(253,copy)
                wheel=key(254,copy)
                axis=way.normalized()
                assert not fixed.overlap(still[pin]) and not fixed.overlap(still[wheel]),uid
                # The ring catches both pin shoulders. The roller cannot
                # come off the pin while that ring is seated.
                for shift in (-.0005,.0005):
                    assert fixed.overlap(tree(pin,Matrix.Translation(axis*shift))),uid
                assert fixed.overlap(tree(wheel,Matrix.Translation(axis*.001))),uid
                opened,tri=parts[row['insertion_node']]
                # glTF can split normals and reorder vertices. Follow
                # each point by its distance along the spring instead.
                def spread(v,t):
                    r=.00955+.00065*t
                    arc=math.atan2(-v.y,-v.x)*.00955
                    angle=math.pi+arc/r
                    radius=v.xy.length+.00065*t
                    return Vector((radius*math.cos(angle),radius*math.sin(angle),v.z))
                def points(vs):
                    return {tuple(round(c,6) for c in v) for v in vs}
                assert points(spread(v,1) for v in verts)==points(opened)
                for t in np.linspace(0,1,21):
                    shape=[pose@spread(v,t) for v in verts]
                    assert not BVHTree.FromPolygons(shape,faces,all_triangles=True).overlap(still[pin]),uid
                moving=[pose@v for v in opened]
                faces=tri
                watch=[pin,wheel,key(251)]
            else:
                before,after=(251,256) if number=='OR-898' else (256,257)
                watch=[key(before)]
                assert abs(max(v.z for v in verts)-.004)<1.e-6
                moving=[pose@Vector((v.x,v.y,min(.00399,max(.00001,v.z)))) for v in verts]
                fixed=BVHTree.FromPolygons(moving,faces,all_triangles=True)
                assert not fixed.overlap(still[key(after)]),uid
                # Move the seal just past each side of the space and
                # require material there, including behind its groove.
                for part,shift in ((before,-.0001),(after,.0001)):
                    assert fixed.overlap(tree(key(part),up(shift))),uid
            for step in range(41):
                shape=[p+way*(step/40) for p in moving]
                mesh=BVHTree.FromPolygons(shape,faces,all_triangles=True)
                for target in watch:
                    assert not mesh.overlap(still[target]),(uid,step,target)
        assert counts=={'R-16':4,'OR-898':1,'OR-884':1,'OR-1050':1},counts
    print('Both sets of roller clips and seals seated, retained and checked through insertion')
    return clips,parts


def source_files(hardware):
    # Reload the clean editable files. The shared kit image lives on
    # disk beside the kit, even when the scene was first saved packed.
    numbers={p.pn for p in B.pieces if p.pn.startswith('BP-')}
    checked=set()
    for name in ('boosters_bell','boosters_small_bell','boosters_bell_hardware'):
        bpy.ops.wm.open_mainfile(filepath=str(Path('models/boosters',name+'.blend').resolve()))
        for image in bpy.data.images:
            if image.type=='IMAGE':
                assert not image.packed_file and image.filepath.startswith('//'),image.filepath
                assert Path(bpy.path.abspath(image.filepath)).samefile('models/kit/textures/surface.png')
        for obj in bpy.data.objects:
            if obj.type!='MESH' or 'part_id' not in obj:
                continue
            assert obj.name not in checked and obj['part_id']==obj.name.split('__')[0]
            checked.add(obj.name)
            points=(geo if obj['part_id'] in numbers else hardware)[obj.name][0]
            # The exporter splits vertices at hard edges and material
            # boundaries. Match every point in each direction instead.
            source=[obj.matrix_world@v.co for v in obj.data.vertices]
            for a,b in ((source,points),(points,source)):
                tree=KDTree(len(a))
                for j,v in enumerate(a):
                    tree.insert(v,j)
                tree.balance()
                assert all(tree.find(v)[2]<1.e-6 for v in b),obj.name
    assert checked=={k for k in geo if k.split('__')[0] in numbers}|set(hardware)
    print(len(checked),'source meshes match exports, relative kit texture, no packed images')


def screw_home(side,clips):
    # A 202.5 degree shift indexes the left wedge. Bring both engines back
    # into bell space. Hold the pin out 13.5 mm through the climb.
    R,off=B.kit.BELL[side]
    back=(Matrix.Translation(off)@Matrix(R).to_4x4()).inverted()
    align=back@turn(0 if side==1 else 202.5)
    # The nominal left frame differs from the real screw-ring axes by
    # 0.158 degrees around Z and 0.025 degrees of tilt. The neck, seal,
    # catch and rollers seat as a single assembly on the actual ring.
    reference,origin=B.kit.BELL[1]
    index=align@Matrix.Translation(origin)@Matrix(reference).to_4x4()
    # The drive and armour do not take the left ring's extra turn.
    # Test the unrotated flare, barrel mounts, armour and their seals.
    watch={name:tree(name,back) for name,(vs,_) in geo.items()
           if name not in clips and (int(name[3:6])==157 or 200<=int(name[3:6])<251 or 630<=int(name[3:6])<670)
           and min(p.z for p in vs)<-1.89}
    watch.update({key(k):tree(key(k),align) for k in (151,153,154,155,156)})
    watch[key(152)]=tree(key(152),align@Matrix.Translation(C.away(.0135)))
    group=[name for name,(v,f) in geo.items() if name in clips or (251<=int(name[3:6])<=276
           and max(p.z for p in v)>-.05)]
    approach=[up(-.30+j*.01)@turn(-90) for j in range(21)]
    climb=[up(C.climb(j)-C.HOME)@turn(j-90) for j in range(91)]
    travel('Lift '+str(side),group,[index@p for p in approach],watch)
    travel('Turn '+str(side),group,[index@p for p in climb],watch)
    # Check the nominal armour envelope and the vertical separation
    # of the remaining meshes below the armour at every rotation.
    engine=back.inverted()@index
    low=[k for k in geo if k not in group and 251<=int(k[3:6])<=276]
    zmin=min(v.z for k in watch if int(k[3:6])>=630 for v in geo[k][0])
    def cloud(group):
        return np.unique(np.array([tuple(p)+(1,) for k in group for p in geo[k][0]]),axis=0)
    neck=cloud(group)
    lower=cloud(low)
    xy=np.hypot(lower[:,0],lower[:,1])
    vertical=engine[2]
    # The bounding cylinder covers the continuous revolution between samples.
    zmax=(lower[:,2]*vertical[2]+xy*math.hypot(*vertical[:2])+vertical[3]).max()
    clearance=10.
    for pose in approach+climb:
        x,y,z,_=(neck@np.asarray(engine@pose).T).T
        inside=z>=-2.30
        if not inside.any():
            continue
        x=np.abs(x[inside])
        y=np.abs(y[inside])
        t=(z[inside]+2.30)/.75
        w,d,c=.620+.190*t,.525+.065*t,.280+.080*t
        clearance=min(clearance,min((w-x).min(),(d-y).min(),
                                    ((w+d-c-x-y)/math.sqrt(2)).min())-.025)
    assert clearance>.008 and zmin-zmax>.010,(clearance,zmin-zmax)
    print(side,len(watch),'neighbours, armour clearance mm',
          round(1000*clearance,3),'vertical',round(1000*(zmin-zmax),3))
    pin=key(152)
    # Tip travels along the radial axis of the eye at 45 degrees.
    seated={name:tree(name,index) for name in group}
    for i in range(28):
        moving=tree(pin,align@Matrix.Translation(C.away(.0005*i)))
        for name in group:
            assert not seated[name].overlap(moving),('catch',side,i,name)
    assert tree(key(251),index@turn(-6)).overlap(tree(pin,align)),('reverse',side)
    for j in range(1,5):
        assert tree(key(254,j),index@up(-.006)).overlap(watch[key(151)]),('roller',side,j)


def studs():
    for j in range(12):
        axis=Vector(B.pol(15+j*30,1))
        centre=up(B.STUD)
        def spin(a):
            return centre@Matrix.Rotation(math.radians(a),4,axis)@up(-B.STUD)
        stud=key(273,j+1)
        watch={k:still[k] for k in [key(259,j+1),key(271+j%2,j//2+1)]}
        poses=[Matrix.Translation(-axis*(.002*i))@spin(90) for i in reversed(range(41))]
        poses.extend(spin(a) for a in reversed(range(90)))
        travel('Stud '+str(j+1),[stud],poses,watch)
        assert tree(stud,Matrix.Translation(-axis*.004)).overlap(watch[key(259,j+1)])


def lines():
    # Probe all six paths in each header, not only the clear centre of the
    # upper seal. Each bore must remain open through both bends and the
    # brazed bars. Check the 2.2 mm wall at the riser and return ends.
    upper=[still[key(k)] for k in (256,257,261)]
    lower=[still[key(k)] for k in (266,267)]
    for j in range(12):
        bank=still[key(262,j+1)]
        for a,offset,radius in B.TUBES:
            a+=30*j
            line=[B.pol(a,B.RT,z) for z in (-.180,-.262)]
            line.extend(B.pol(a,B.W(z)+offset,z) for z in
                        (-.30,-.40,-.517,-.65,-.8,-1.,-1.2,-1.33))
            line.append(B.pol(a,B.RB+offset,-1.41))
            for i,(u,v) in enumerate(zip(line,line[1:])):
                section=upper if i==0 else lower if i==len(line)-2 else []
                vec=Vector(v)-Vector(u)
                for shift in (0,radius*.48,-radius*.48):
                    origin=Vector(u)+Vector(B.pol(a+90,shift))
                    for part in [bank,*section]:
                        assert part.ray_cast(origin,vec.normalized(),vec.length)[0] is None,('bank',j,a,i,shift)
            for z,x in [(-.256,B.RT),(-1.38,B.RB+offset)]:
                p=Vector(B.pol(a,x,z))
                for k in range(0,360,30):
                    d=Vector(B.pol(k,1))
                    inner=bank.ray_cast(p,d)[3]
                    outer=.012-bank.ray_cast(p+d*.012,-d)[3]
                    assert abs(inner-(radius-.0022))<.0007 and abs(outer-radius)<.0006,(j,a,z,k,inner,outer,radius)
                    assert outer-inner>.0015,(j,a,z,k,inner,outer,radius)
    print('72 open flow paths, two sets of end walls and both seal patterns')


def build():
    # Follow each part's hand or crane approach, in page order, against
    # already fitted parts. The spring ring contracts first and studs have
    # a separate insertion-and-turn test. Shared stock stays in kit.check.
    watch={}
    for piece in B.pieces:
        if not piece.pn.startswith('BP-'):
            continue
        for i,q in enumerate(piece.placed,1):
            name=f'{piece.pn}__{i:03d}'
            if piece.pn not in ('BP-258','BP-273'):
                poses=[]
                # Keep the rib foot 1 mm out as the hook passes the
                # sloping underside of the hoop. Seat the tip last.
                way=piece.way
                if piece.pn=='BP-274':
                    way=[way[0],(.001,0,-.025),(.001,0,-.004),B.O]
                for a,b in zip(way,way[1:]):
                    n=max(4,math.ceil(math.dist(a,b)/.005))
                    for j in range(n):
                        d=tuple(x+(y-x)*j/n for x,y in zip(a,b))
                        poses.append(Matrix.Translation(q.turn(d)))
                if piece.pn=='BP-268':
                    # The wedge slides flush along the roof of its slot.
                    # Confirm the common plane, then test with a 10 micron
                    # shim to distinguish contact from actual obstruction.
                    roof=max(p.z for p in geo[name][0])
                    assert abs(roof-B.RING[0])<1e-6
                    poses=[up(-.00001)@pose for pose in poses]
                travel('Insert',[name],poses,watch)
            watch[name]=still[name]


def seats():
    # Coplanar shoulders can share triangles at a bearing face. Test
    # one 10 micron separation along the seat normal where they do.
    from itertools import combinations
    planes={(251,276):.2145,(251,255):-.1568,(251,256):-.160,(255,256):-.160,(256,257):-.2165,
            (257,261):-.2345,(261,262):-.236,(259,268):-1.445,(262,266):-1.345,(266,267):-1.3475,
            (267,274):-1.445,(267,275):-1.4465}
    members=sorted(k for k in geo if 251<=int(k[3:6])<=276)
    for a,b in combinations(members,2):
        if not still[a].overlap(still[b]):
            continue
        numbers=(int(a[3:6]),int(b[3:6]))
        if numbers in planes:
            z=planes[numbers]
            assert all(any(abs(p.z-z)<1.e-6 for p in geo[item][0]) for item in (a,b)),(a,b)
            shift=up(.00001 if numbers==(251,276) else -.00001)
        elif numbers[0]==262 and numbers[1] in (263,264,265):
            # Back away along the half's insertion path. Both ends
            # glide nearly tangentially off their bearing lands.
            angle=B.LUG[numbers[1]-263]+(90 if b.endswith('001') else 270)
            shift=Matrix.Translation(B.pol(angle,.00001))
        elif numbers==(251,253):
            copy=int(b[-3:])
            shift=Matrix.Translation(B.pol((copy-1)*90,-.00001))
        else:
            bad['seat',a,b]='unplanned contact'
            continue
        if tree(b,shift).overlap(still[a]):
            bad['seat',a,b]='interference'
    print('All',len(members),'seated BP meshes compared')


def access():
    # Pilot and near-edge paths for every shared screw. The holes in
    # the heel of the lip pass the head before its shank reaches the seat.
    def clear(parts,a,x,z,h,radius):
        for n in range(8):
            radial=radius*math.cos(n*math.pi/4)
            tangent=radius*math.sin(n*math.pi/4)
            start=Vector(B.pol(a,x+radial,z))+Vector(B.pol(a+90,tangent))
            for k in parts:
                assert still[k].ray_cast(start,Vector(B.UP),h)[0] is None,(k,a,x,z)
    for j in range(12):
        a=j*30
        clear([key(251),key(256)],a,B.BOLT,-.18,.041,.006)
        clear([key(257),key(261),key(262,j+1)],a+15,B.RS,-.251,.027,.004)
        origin=Vector(B.pol(a+15,.426,-.2255))
        for k in [key(259,j+1),key(257)]:
            assert still[k].ray_cast(origin,Vector(B.pol(a+15,1)),.0235)[0] is None,(k,a)
    for j in range(6):
        rim=key(275,j+1)
        for a,x in B.liphole:
            clear([rim,key(267)],a+j*60,x,-1.46,.029,.004)
            clear([rim],a+j*60,x,-1.538,.081,.00625)
        for i in range(119):
            a=B.SEG+j*60+(i-59)*.5
            p=Vector(B.pol(a,.800,-1.55))
            hit=still[rim].ray_cast(p,Vector(B.UP))[0]
            assert hit and abs(hit.z+1.530)<1.e-6,(rim,a,hit)
    print('54 screw paths, 18 head clearances, 714 samples of the roller track')


def fittings():
    """Compare both registries and fit the same hardware Integration uses.

    Measure actual surface intersections at either end of each joint. The
    installed screw axis and its effective length come from the shared GLB,
    independent of the stock instance consumed to fill the slot.
    """
    sys.path.insert(0,'game/workshop/tools')
    from core_passage import placed
    from glb_io import read
    reg=json.loads(Path('game/workshop/assets/boosters/rest/booster-rest.json').read_text())
    pages=[p for p in reg['order'] if p['sub']=='bell']
    slots={u:[uid for page in pages if page['unit']==u for uid in page['slots']] for u in (1,2)}
    assert len(set(slots[1]+slots[2]))==len(slots[1])+len(slots[2])
    nodes={}
    for model in ('boosters_bell','boosters_small_bell'):
        doc,_=read(Path(reg['models'][model]))
        nodes.update({n['name']:n for n in doc['nodes']})
    hardware={}
    identity=('model','node','family','seat','position','quaternion')
    for a,b in zip(slots[1],slots[2],strict=True):
        u,v=reg['sources'][a],reg['sources'][b]
        assert all(u[k]==v[k] for k in identity),(a,b)
        if u['family'].startswith('BP-'):
            node=nodes[u['node']]
            assert node['extras']['part_id']==u['family']
            assert math.dist(u['position'],node['translation'])<1.e-6,a
            rot=node.get('rotation',[0,0,0,1])
            assert min(math.dist(u['quaternion'],[s*v for v in rot]) for s in (1,-1))<1.e-6,a
        if u['family'] not in ('H-08025','W-10','H-10050','N-10'):
            continue
        path='res://assets/chest/hardware.glb'
        if u['family']=='H-08025':
            path=str(Path(reg['models'][u['model']]).resolve())
        faces=placed(u,path)
        vertices=[Vector((x,-z,y)) for face in faces for x,y,z in face]
        geo[a]=vertices,[tuple(range(j,j+3)) for j in range(0,len(vertices),3)]
        still[a]=tree(a)
        hardware.setdefault(u['seat'],[]).append(a)
    print('Both bell registries:',len(slots[1]),'distinct slots per bell with matching local poses')

    offsets=[]
    def contact(a,b,point,normal):
        # Opposed rays through the two fitted surfaces within 1 micron.
        hits=[]
        for name,sign in ((a,1),(b,-1)):
            direction=normal*sign
            hit=still[name].ray_cast(point+direction*.0002,-direction,.0004)[0]
            assert hit is not None,(name,point)
            hits.append((hit-point).dot(normal))
        offsets.append(abs(hits[0]-hits[1]))
        assert max(*map(abs,hits),offsets[-1])<.000001,(a,b,point,hits)

    def path(uid,watch,way,length):
        # Move the actual shared mesh at 1 mm intervals as far as a
        # 10 micron shim before its bearing. Keep preceding hardware.
        poses=[]
        for start,end in zip(way,way[1:]):
            n=math.ceil((end-start).length/.001)
            poses.extend(Matrix.Translation(start.lerp(end,j/n)) for j in range(n))
        poses.append(Matrix.Translation(way[-2].normalized()*.00001))
        travel('Insert',[uid],poses,{k:still[k] for k in watch})
        # Measure under-head datum to thread tip and the opposite face.
        axis=way[-2].normalized()
        bounds=[p.dot(axis) for p in geo[uid][0]]
        assert abs(max(bounds)-min(bounds)-length)<.000001,(uid,length)

    def ray(a,r,z):
        return Vector(B.pol(a,r,z))

    vertical=Vector(B.UP)
    zero=Vector(B.O)
    banks=hardware['H-08025@bank']
    lips=hardware['H-08025@lip']
    assert len(banks)==12 and len(lips)==18
    for j,uid in enumerate(banks):
        a=15+j*30
        bank=key(262,j+1)
        for local,shift,radius in B.TUBES:
            angle=local+30*j
            # Touch both sides of each of the 72 openings on each bar.
            for sign in (-1,1):
                offset=Vector(B.pol(angle+90,sign*(radius+.001)))
                contact(bank,key(261),ray(angle,B.RT,-.236)+offset,vertical)
                contact(key(266),bank,ray(angle,B.RB+shift,-1.345)+offset,vertical)
        for delta in (-11.25,11.25):
            for i,(z,r) in enumerate(zip(B.HOOPS,(.611242,.6801515,.7316785))):
                copy=1 if (a+delta-B.LUG[i])%360<180 else 2
                contact(bank,key(263+i,copy),ray(a+delta,r,z),Vector(B.pol(a+delta,1)))
        for sign in (-1,1):
            contact(uid,bank,ray(a,B.RS,-.249)+Vector(B.pol(a+90,sign*.005)),vertical)
        # Leave a millimetre between the screw tip and the bar while
        # traversing. A 25 mm lift drags the tip across the bearing.
        path(uid,[bank,key(257),key(261),key(259,j+1)],
             [ray(a,.1,-.026),-.026*vertical,zero],.033)
        for radius in (.81,.82):
            contact(key(274,j+1),key(267),ray(30*j,radius,-1.445),vertical)
    for j,uid in enumerate(lips):
        angle,r=B.liphole[j%3]
        angle+=60*(j//3)
        lip=key(275,j//3+1)
        for sign in (-1,1):
            side=Vector(B.pol(angle+90,sign*.005))
            contact(uid,lip,ray(angle,r,-1.456)+side,vertical)
            contact(lip,key(267),ray(angle,r,-1.4465)+side,vertical)
        path(uid,[lip,key(267)],[-.12*vertical,zero],.033)

    stacks=list(zip(hardware['W-10'],hardware['H-10050'],hardware['N-10'],strict=True))
    assert len(stacks)==6
    for j,(washer,bolt,nut) in enumerate(stacks):
        i=j//2
        angle=B.LUG[i]+180*(j%2)
        tangent=Vector(B.pol(angle+90,1))
        z=B.HOOPS[i]
        centre=ray(angle,B.W(z)+.0455,z)
        near,far=key(263+i,1+j%2),key(263+i,2-j%2)
        for sign in (-1,1):
            point=centre+vertical*(sign*.006)
            contact(near,washer,point+tangent*.018,tangent)
            contact(washer,bolt,point+tangent*.020,tangent)
            contact(nut,far,point-tangent*.018,tangent)
        watch=[near,far,key(262,int(angle//30)+1)]
        path(washer,watch,[tangent*.08,zero],.002)
        path(bolt,watch+[washer],[tangent*.08,zero],.060)
        path(nut,watch+[washer,bolt],[-tangent*.08,zero],.008)
        tip=min((v-centre).dot(tangent) for v in geo[bolt][0])
        assert abs(tip+.030)<.000001,(bolt,tip)
    print('12 bank, 18 lip and 6 washer/bolt/nut paths. Maximum bearing error',
          round(max(offsets)*1000,6),'mm at',len(offsets),'probe pairs')


def retention():
    # Check the expanded spring ring in the groove. The spring's
    # contraction and the seal's compliance are not rigid insertions.
    spring=key(258)
    points=geo[spring][0]
    assert abs(max(v.xy.length for v in points)-.5494)<1.e-5
    assert abs(min(v.z for v in points)+.2385)<1.e-5
    assert abs(max(v.z for v in points)+.2347)<1.e-5
    assert tree(spring,up(-.001)).overlap(still[key(256)])
    assert tree(key(257),up(-.001)).overlap(still[spring])
    # The compressed seal rests on the groove floor.
    seal=geo[key(276)][0]
    bottom=min(v.z for v in seal)
    top=max(v.z for v in seal)
    assert abs(top-.2398)<1.e-5 and abs(bottom-.2145)<1.e-5
    for a in range(0,360,15):
        base=Vector(B.pol(a,.426,.24))
        groove=still[key(251)].ray_cast(base,Vector((0,0,-1)))[0]
        assert groove and abs(bottom-groove.z)<1.e-5
    print('Plate retained in groove, neck seal seated in its 24 sampled sections')


if __name__=='__main__':
    sys.stdout.reconfigure(line_buffering=True)
    geo=read()
    still={k:tree(k) for k in geo}
    bad={}
    seats()
    clips,hardware=stock()
    geo.update(clips)
    screw_home(1,clips)
    screw_home(-1,clips)
    studs()
    lines()
    build()
    access()
    retention()
    fittings()
    assert not bad,bad
    source_files(hardware)
    print('PASS bell')
