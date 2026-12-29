"""Read back the booster pump and verify rotation, fits, assembly and service.

blender --background --factory-startup --python-exit-code 1 --python models/boosters/src/pump_check.py
"""
from collections import Counter
from pathlib import Path
import math
import sys
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode=True
sys.path.insert(0,'design/torso/backpack/parts')
import pump as P
import thrust as T


def name(number,i=1):
    return f'BP-{number}__{i:03d}'


def up(z):
    return Matrix.Translation((0,0,z))


def turn(a):
    return Matrix.Rotation(math.radians(a),4,'Z')


def read():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    out=Path('models/boosters/output')
    expected={name(k,i+1):seat for k in (101,102,106,108,117,120,123,125,126,129,130)
              for i,seat in enumerate(P.place('BP-'+str(k)).placed)}
    result={}
    for module in ('pump','small_pump','barrel_a','barrel_b','small_chamber','chamber'):
        bpy.ops.import_scene.gltf(filepath=str((out/f'boosters_{module}.glb').resolve()))
        bpy.context.view_layer.update()
        for obj in bpy.data.objects:
            if obj.type!='MESH' or obj.name in result:
                continue
            verts=[obj.matrix_world@v.co for v in obj.data.vertices]
            faces=[tuple(f.vertices) for f in obj.data.polygons]
            result[obj.name]=verts,faces
        if module in ('pump','small_pump'):
            if module=='small_pump':
                expected={f'{part.pn}__{i:03d}':seat for part in P.pieces
                          if part.pn.startswith('BP-')
                          for i,seat in enumerate(part.placed,1)}
            assert set(result)==set(expected),(set(result)^set(expected))
            for key,seat in expected.items():
                verts,faces=result[key]
                assert all(math.isfinite(t) for p in verts for t in p)
                assert all(seat.lo[i]-.002 < t < seat.hi[i]+.002
                           for p in verts for i,t in enumerate(p)),key
                points=[tuple(p) for p in verts]
                edges=Counter(tuple(sorted((points[f[i-1]],points[f[i]])))
                              for f in faces for i in range(3))
                assert all(a!=b and n==2 for (a,b),n in edges.items()),key
            print('Pump',len(expected),'nodes',sum(len(f) for v,f in result.values()),'placed triangles')
    return result


def tree(key,pose):
    verts,faces=geo[key]
    return BVHTree.FromPolygons([pose@v for v in verts],faces,all_triangles=True)


def motion(label,items,poses,others):
    """Transform the smaller group in the common booster frame."""
    for i,pose in enumerate(poses):
        for key in items:
            moving=tree(key,pose)
            for part in others:
                hits=moving.overlap(still[part])
                if hits:
                    bad.setdefault((label,key,part),(i,len(hits)))
    print(label,len(items),'pieces at',len(poses),'positions')


def rotor():
    # The collar rubs on the carbon ring, so test the sliding faces by
    # height instead of rejecting their intended coplanar contact.
    moving=[k for k in geo if k.split('__')[0] in P.ROTOR]
    watch=[k for k in geo if 101<=int(k[3:6])<=132 and k not in moving
           and k!=name(115)]
    assert len(moving)==33,len(moving)
    poses=[turn(i) for i in range(0,360,3)]
    motion('Spin',moving,poses,watch)
    motion('Carbon ring',[k for k in moving if k!=name(114)],poses,[name(115)])
    collar=geo[name(114)][0]
    assert abs(min(v.z for v in geo[name(115)][0])+.679)<.0001
    assert abs(max(v.z for v in collar if v.xy.length>.022)+.679)<.0001
    shaft=max(v.xy.length for v in collar if v.z>-.678)
    ring=min(v.xy.length for v in geo[name(115)][0])
    assert .0005 < ring-shaft < .0009, (ring,shaft)


def sensor():
    # Check the bearing spacer's shaft bore at and above the speed marks.
    # The two bearing lands sit 30 mm apart. Opposed 6 by 16 mm notches
    # leave a continuous 2 mm web around the 30 mm shaft.
    spacer=still[name(110)]
    points=geo[name(110)][0]
    assert abs(min(p.z for p in points)-(P.B1+.016))<.0001
    assert abs(max(p.z for p in points)-P.B2)<.0001
    for z in (-.729,-.720,-.708):
        for a in range(0,360,5):
            normal=Vector(P.at(1,a,0))
            shaft,bore=(still[name(k)].ray_cast(Vector((0,0,z)),normal)[3]
                        for k in (104,110))
            assert abs(bore-shaft)<.00001,(z,a,shaft,bore)
    for sign in (-1,1):
        for y in (-.0035,-.0025,0,.0025,.0035):
            for z in (-.729,-.727,-.720,-.713,-.711):
                at=Vector((sign*.025,y,z))
                dist=spacer.ray_cast(at,Vector((-sign,0,0)))[3]
                if abs(y)<.003 and -.728<z<-.712:
                    assert abs(dist-.008)<.0001,(at,dist)
                else:
                    assert .0059<dist<.0066,(at,dist)
    print('Both speed marks, bearing lands and continuous shaft seat')


def blade_slots():
    blades=[name(102,i) for i in range(1,21)]
    motion('Blade roots',blades,[up(.0001+.001*i) for i in range(31)],[name(101)])
    for blade in blades:
        assert abs(min(v.z for v in geo[blade][0] if v.xy.length<.101)+.829)<.0001
        assert tree(blade,up(.001)).overlap(still[name(103)]),blade
        assert not still[blade].overlap(still[name(103)]),blade
    print('All 20 blades seated and retained by spring ring')


def elbow():
    watch=[name(k) for k in (117,120,121,122,125)]
    motion('Inlet elbow drop',[name(126)],[up(.0001+.001*j)@turn(-90) for j in range(61)],watch)
    motion('Inlet elbow swing',[name(126)],[up(.0001)@turn(j-90) for j in range(91)],watch)
    assert tree(name(126),up(.004)).overlap(still[name(125)]),'elbow not retained'
    assert tree(name(126),up(.004)@turn(90)).overlap(still[name(125)]), 'wide lug went in backwards'


def mount():
    moving=[name(k) for k in (101,106,108,123,125,126,129,130)]
    watch=[key for key in geo if key.startswith(('BP-214','BP-212','BP-220'))]
    motion('Pump brackets and inlet',moving,[up(-.0001-.01*j) for j in range(61)],watch)
    # At t13 the two chamber flanges approach the pump from below.
    motion('Chamber approach',[name(175),name(185)],
           [up(-.0001-.01*j) for j in range(61)],moving)
    # The pump goes on at t10. The barrel closes around it at t14.
    for i in (1,2):
        poses=[Matrix.Translation(T.pol(T.MID+180*(i-1),.01*j))
               for j in range(55,-1,-1)]
        motion('Close barrel',[name(231,i)],poses,moving)
    for a in P.FEET:
        axis=Vector(P.at(.34,a,-.610))
        for i in range(12):
            d=still[name(108)].ray_cast(axis,Vector(P.at(1,30*i,0)))[3]
            assert .0061<d<.0066,(a,d)
    print('Three pump foot bores on 340 mm pitch radius')


def stack():
    # The lower and upper impellers slide onto the splines in that order.
    # The spacer goes on between them. Measure its ends directly to avoid treating
    # its end contact with the flat hub as interference.
    lift=[up(.005*j+.0001) for j in range(61)]
    motion('Lower impeller',[name(117)],lift,[name(104)])
    motion('Spacer spline',[name(118)],lift,[name(104),name(117)])
    motion('Upper impeller',[name(117,2)],lift,[name(104),name(118)])
    # The six square spline tips project beyond the root cylinder.
    # Sample between flats as well as on the corners of the round bore.
    origin=Vector((0,0,P.IMP+.048))
    gaps=[]
    for j in range(3600):
        ray=Vector(P.at(1,j/10,0))
        shaft,bore=(still[name(k)].ray_cast(origin,ray)[3] for k in (104,118))
        gaps.append(bore-shaft)
    print('Spacer minimum radial gap',round(min(gaps)*1000,4),'mm')
    assert .0001 < min(gaps) < .0003,min(gaps)
    motion('Inducer', [name(120)], [up(.005*j+.0001) for j in range(41)],
           [name(117),name(117,2),name(118),name(119)])
    for k in (121,122):
        motion('Tab washer' if k==121 else 'Locknut',[name(k)],
               [up(.005*j+.0001) for j in range(31)],
               [name(i) for i in range(120,k)])
    # The keyed bore has a nominal metal-to-metal fit on the 22 mm
    # shaft. Measure its flats away from the open keyway.
    for z in (-.551,-.541,-.531):
        for a in range(30,360,15):
            axis=Vector((0,0,z))
            normal=Vector(P.at(1,a,0))
            for k in (104,120):
                d=still[name(k)].ray_cast(axis,normal)[3]
                assert d and abs(d-.011)<.00012,(k,z,a,d)
    spacer=geo[name(118)][0]
    for i,z in ((1,min(v.z for v in spacer)),(2,max(v.z for v in spacer))):
        hub=[v.z for v in geo[name(117,i)][0] if v.xy.length<.025]
        edge=max(hub) if i==1 else min(hub)
        assert abs(z-edge)<.0001,(i,edge,z)
    print('Matched both spacer ends and inducer journal')
    for i in (1,2):
        half=name(124,i)
        radial=Vector(P.at(.115,-45+180*(i-1),0))
        poses=[Matrix.Translation(radial+Vector((0,0,.15-.005*j))) for j in range(31)]
        poses.extend(Matrix.Translation(radial*((30-j)/30)) for j in range(1,31))
        motion('Return half',[half],poses,
               [name(117),name(117,2),name(118),name(123),name(104)])


def ducts():
    def clear_line(number,a,b,radius):
        delta=Vector(b)-Vector(a)
        u=delta.normalized()
        e=u.orthogonal().normalized()
        f=u.cross(e)
        for k in range(12):
            c,s=P.cs(k*30)
            start=Vector(a)+(c*e+s*f)*radius
            d=still[name(number)].ray_cast(start,u,delta.length)[3]
            assert d is None,(number,a,b,k,d)
    # Follow both scrolls along the actual chords of the castings.
    # Stop within the last chord, just short of its blind end.
    for number,r,z,start,end,n in [(129,P.CS,P.ZS,P.AS,P.AS+330,20),
                                  (123,P.C,P.ZV,360+P.AV,12,22)]:
        port=Vector(P.at(r,start,z))
        for j in range(1,n+1):
            bend=Vector(P.at(r,start+(end-start)*j/n,z))
            clear_line(number,port,port.lerp(bend,.9 if j==n else 1),.004)
            port=bend
    # Up to the annular window under the thirteen nozzle vanes.
    for j in range(P.NV):
        a=360*(j+.5)/P.NV
        clear_line(129,P.at(P.CS,a,P.ZS),P.at(P.CS,a,-.851),.003)
    clear_line(129,P.HOT,(-.18,-.18,-.869),.012)
    clear_line(129,(-.18,-.18,-.869),(-.18,-.18,-.910),.012)
    clear_line(123,P.out(0),P.out(P.LV),.013)
    clear_line(123,P.out(P.LV),(.18,.18,-.74),.013)
    clear_line(130,(.18,.18,-.73),(.18,.18,-.91),.026)
    print('Clear inlet, both scrolls, nozzle window, delivery and outlet, twelve rays each')


def lands():
    # The machined faces on the two group 05 castings meet those on 06.
    # Sample opposite the bolt pattern, clear of the studs and groove.
    def touch(upper,lower,at):
        point=Vector(at)
        for key,sign in [(upper,1),(lower,-1)]:
            axis=Vector((0,0,sign))
            d=still[key].ray_cast(point-axis*.001,axis)[3]
            assert d and abs(d-.001)<.0001,(key,point,d)
    for a in range(0,360,45):
        touch(name(106),name(127),P.at(.145,a+22.5,-.840))
        touch(name(106),name(129),P.at(.157,a+22.5,-.845))
        touch(name(123),name(108),P.at(.115,a+11.25,-.660))
        touch(name(123),name(130),Vector((.18,.18,0))+Vector(P.at(.038,a,P.LIP)))
    for a in range(30,360,60):
        touch(name(120),name(117,2),P.at(.0175,a,-.560))
        touch(name(121),name(120),P.at(.0125,a,-.516))
        touch(name(122),name(121),P.at(.0125,a,-.514))
    for i,a in enumerate(T.FEET,1):
        touch(name(214,i),name(108),P.at(.326,a,-.600))
    print('Three bracket seats, four casing contacts and three impeller stack lands')


def flanges():
    # The pump sits on the two chamber castings. Sample every flange bore
    # at two levels and measure the gap on both sides of each flange.
    for number,seat,xy,angles in [(129,175,-.18,(90,210,330)),(130,185,.18,(45,135,225,315))]:
        top,bottom=still[name(number)],still[name(seat)]
        for a in angles:
            for height in (-.897,-.889):
                centre=Vector((xy,xy,height))+Vector(P.at(.055,a,0))
                for j in range(12):
                    d=top.ray_cast(centre,Vector(P.at(1,30*j,0)))[3]
                    assert .0049<d<.0054,(number,a,j,height,d)
            centre=Vector((xy,xy,-.900))+Vector(P.at(.037,a,0))
            z=Vector((0,0,.005))
            above=top.ray_cast(centre-z,z.normalized())[3]
            below=bottom.ray_cast(centre+z,-z.normalized())[3]
            assert above and below and abs(above+below-.010)<.0001,(number,a,above,below)
    print('All seven flange bores and chamber lands')


if __name__=='__main__':
    sys.stdout.reconfigure(line_buffering=True)
    geo=read()
    still={k:tree(k,Matrix.Identity(4)) for k in geo}
    bad={}
    rotor()
    sensor()
    blade_slots()
    elbow()
    mount()
    stack()
    ducts()
    lands()
    flanges()
    print('Crossings',bad)
    assert not bad
