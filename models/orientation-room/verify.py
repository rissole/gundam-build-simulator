"""Headless Blender round trip. Run after build.py from the same checkout."""
import json
from math import dist, pi, tau
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ASSETS = Path(__file__).resolve().parents[2] / "game/workshop/assets"
ZERO = (0,0,0)
PIVOT = (-14.50,5.92,5.65)
PIN = (-14.64,6.14,5.10)
SEAT = (-14.434,6.52,5.8)
EXPECTED = {
    "annex": dict(Shell=ZERO, Lights=ZERO, FlickerStrip=(-28.45,9.369,3.2),
                  Numeral=(-31.15,7.14,6.197)),
    "door": dict(Frame=ZERO, Leaf=(-14,6.79,3.2), Lamp=(-14,8.73,3.2)),
    "lock": dict(Housing=(-14.315,6.34,5.425), Glass=(-14.477,6.52,5.8),
                 Rack=(-14.438,6.52,4.916), Idler1=(-14.438,6.52,5.098),
                 Idler2=(-14.438,6.52,5.462), Shaft=SEAT, CogSeat=SEAT,
                 Pin=PIN, PinAxis=PIN, Lever=PIVOT, LeverPivot=PIVOT),
    "props": dict(Lectern=(-31.8,5.04,1.85), OrientationManual=(-31.8,6.042351,1.85),
                  RobotManualTable=(-13.52,5.04,5.2), RobotManual=(-13.52,5.94,5.2)),
    "balcony": dict.fromkeys("Deck Rails Brackets Flight1 Landing Flight2 Posts".split(), ZERO),
}
EPS = 1e-5


def game(v):
    return (v.x,v.z,-v.y)


def bounds(points):
    return np.r_[points.min(axis=0),points.max(axis=0)]


def check(actual, expected):
    assert np.max(np.abs(np.asarray(actual)-expected)) < EPS, (actual,expected)


def imported():
    meshes, origins = {}, {}
    for asset, expected in EXPECTED.items():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(ASSETS/f"orientation-{asset}.glb"))
        bpy.context.view_layer.update()
        objects = bpy.context.scene.objects
        assert set(objects.keys()) == set(expected), list(objects.keys())
        triangles = 0
        for obj in sorted(objects,key=lambda x:x.name):
            mat = obj.matrix_world
            name = obj.name
            origin = np.array(game(mat.translation))
            origins[name] = origin
            check(origin,expected[name])
            check(mat.to_scale(),(1,1,1))
            axis = game(mat.to_3x3() @ Vector((1,0,0)))
            outward = name in ('Pin','PinAxis','CogSeat','Shaft','Idler1','Idler2')
            check(axis,(-1 if outward else 1,0,0))
            if name in ("CogSeat","LeverPivot","PinAxis"):
                assert obj.type == 'EMPTY'
                print(name,origin.round(6),'empty')
                continue
            mesh = obj.data
            triangles += len(mesh.loop_triangles)
            pts = np.array([game(mat @ v.co) for v in mesh.vertices])
            meshes[name] = pts
            print(name,origin.round(6),'bounds',bounds(pts).round(5))
            if name=="Shell":
                start = Vector((-34.62,-1.1,6.67))
                for axis,(lo,hi) in enumerate(((-36.15,-14.15),(5.04,9.54),(.2,6.2))):
                    for sign,plane in ((-1,lo),(1,hi)):
                        direction = [0,0,0]
                        direction[axis] = sign
                        x,y,z = direction
                        hit,loc,_,_ = obj.ray_cast(start,Vector((x,-z,y)))
                        assert hit
                        check(game(loc)[axis],plane)
                print("Six interior shell planes verified")
            if name in ("Shell","Frame"):
                for tri in mesh.loop_triangles:
                    x,y,z,u,v,w = bounds(pts[list(tri.vertices)])
                    if w<=1.70+EPS or z>=4.70-EPS or v<=5.04+EPS:
                        continue
                    if y<8.54-EPS:
                        assert u<=-14.15+EPS or x>=-13.85-EPS
                    if y<12.04-EPS:
                        assert u<=-14.08+EPS or x>=-13.92-EPS
            if asset == "balcony":
                # Test every triangle's bounds, including faces spanning the inside
                # corner where a single AABB would include the Foot Bay.
                for tri in mesh.loop_triangles:
                    x,y,z,u,v,w = bounds(pts[list(tri.vertices)])
                    assert z >= 5-EPS or y >= 2.1-EPS, name
                    assert u <= -11.5+EPS or w <= 5+EPS, name
        print(asset,triangles,'triangles')
        assert 0 < triangles < (30000 if asset=='annex' else 15000)
    return meshes,origins


def placement(m):
    check(bounds(m["Leaf"]),(-14.08,5.04,1.7,-13.92,8.54,4.7))
    check(bounds(m["Housing"]),(-14.48,5.69,4.75,-14.15,6.99,6.10))
    check(bounds(m["Deck"]),(-13.85,4.84,1.45,-10.95,5.04,6.30))
    check(bounds(m["Landing"]),(-13.65,2.32,10.08,-11.85,2.52,12.08))
    check(bounds(m["RobotManualTable"]),(-13.795,5.04,4.875,-13.245,5.94,5.525))
    check(bounds(m["RobotManual"]),(-13.695,5.94,4.975,-13.345,6.06,5.425))
    check(m["Lectern"][:,1].max(),6.14)
    check(m["Rails"][:,1].max(),6.14)
    for name,tip in (("Pin", PIN),("Shaft",(-14.58,6.52,5.8))):
        pts = m[name]
        face = bounds(pts[pts[:,0] < pts[:,0].min()+EPS])
        check((face[:3]+face[3:])/2,tip)
    grip = m["Lever"][abs(m["Lever"][:,2]-5.65)>.14]
    check((grip.min(axis=0)+grip.max(axis=0))/2,(-14.78,5.88,5.65))
    for x in (-13.56,-11.94):
        for z in (10.20,11.96):
            pts = m["Posts"]
            post = pts[(abs(pts[:,0]-x)<.08)&(abs(pts[:,2]-z)<.08)]
            check(bounds(post),(x-.07,0,z-.07,x+.07,2.32,z+.07))
    for name,y,z in (("Flight1",5.04,6.30),("Flight2",2.52,12.08)):
        pts = m[name]
        check(bounds(pts)[[0,2,3,4,5]],(-13.65,z,-11.85,y,z+3.78))
        for i in range(14):
            tread = pts[(abs(pts[:,0]+12.75)<.821)&(abs(pts[:,1]-y+.18*i)<EPS)]
            check(bounds(tread)[[0,2,3,5]],(-13.57,z+.27*i,-11.93,z+.27*(i+1)))
    deck = m["Deck"]
    check(deck[deck[:,2]>5+EPS,0].max(),-11.8)
    pts = m["Brackets"]
    for z in (1.7,4.75):
        check(bounds(pts[abs(pts[:,2]-z)<.09]),(-13.85,4.04,z-.08,-11.45,4.84,z+.08))
    print("Placement checks passed")


def rolling_check(teeth, m, origins):
    # Use the exported outlines. Compare convex teeth with the separating-axis
    # test over a quarter turn (the drive pattern repeats every 90 degrees).
    def profile(name):
        pts = m[name]-origins[name]
        rim = pts[(pts[:,0]>.03199)&(np.linalg.norm(pts[:,1:],axis=1)>.159),1:]
        rim = np.unique(rim.round(6),axis=0)
        angle = np.arctan2(rim[:,0],rim[:,1])
        nearest = np.round((angle-(pi/14 if name=='Idler2' else 0))*14/tau)
        phase = (angle-(pi/14 if name=='Idler2' else 0))-nearest*tau/14
        mask = abs(phase)<.12
        # Sort by angle around each individual tooth.
        order = np.lexsort((phase,nearest%14))
        return rim[order[mask[order]]].reshape(14,6,2)

    def rotated(poly,a,z):
        rot = np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
        return poly @ rot.T + (0,z)

    def separation(a,b):
        # Reject pairs too far from the pitch point.
        i,j = np.where(np.linalg.norm(a.mean(1)[:,None]-b.mean(1),axis=2)<.07)
        if len(i)==0:
            return 1
        a,b = a[i],b[j]
        def normals(p):
            d = np.roll(p,1,axis=1)-p
            return d[:,:,::-1]*[1,-1]/np.linalg.norm(d,axis=2)[:,:,None]
        axes = np.concatenate((normals(a),normals(b)),axis=1)
        x,y = a @ axes.transpose(0,2,1),b @ axes.transpose(0,2,1)
        return np.maximum(x.min(1)-y.max(1),y.min(1)-x.max(1)).max(1).min()

    # Match LegSourceGeometry's partial tubes. Split the concave inner arc
    # into convex sectors for the separating-axis test. CogSeat flips Z.
    drive = []
    for i,tooth in enumerate(teeth):
        assert tooth["shape"] == "tube" and tooth["axis"] == "x"
        check(tooth["center"],(.026,0,0))
        check((tooth["length"],tooth["inner"],tooth["outer"]),(.05,.135,.173))
        start,end = np.deg2rad([tooth["start_degrees"],tooth["end_degrees"]])
        check((start+end)/2,i*tau/12)
        check(2*.156*np.sin((end-start)/2),.034)
        count = int(64*(end-start)/tau)
        angles = np.linspace(start,end,count+1)
        rays = np.column_stack((-np.cos(angles),-np.sin(angles)))
        inner,outer = rays*tooth["inner"],rays*tooth["outer"]
        for j in range(count):
            drive.append([inner[j],outer[j],outer[j+1],inner[j+1]])
    drive = np.array(drive)
    first,second = profile("Idler1"),profile("Idler2")
    gaps = []
    for a in np.linspace(0,pi/2,901):
        g = rotated(drive,-a,.338)
        b = rotated(second,a*12/14,0)
        c = rotated(first,-a*12/14,-.364)
        gaps.append((separation(g,b),separation(b,c)))
    print("901 poses, minimum tooth separating distances",np.min(gaps,axis=0))
    assert np.min(gaps)>0


def cog(m,origins):
    data = json.loads((ASSETS/"orientation-cog-sources.json").read_text())
    assert list(data) == ["OR-100__001","OR-110__001","H-12030__OR1","H-12030__OR2","OR-120__001"]
    hub,ring,top,bottom,cell = data.values()
    for uid,part in data.items():
        assert part['family'] == uid.split('__')[0]
    check(hub['position'],ZERO)
    check(ring['position'],(.014,0,0))
    check(cell['position'],(.171,0,0))
    check(hub["primitives"][0]["length"],.014)
    check(ring["primitives"][0]["length"],.018)
    for bolt in (top,bottom):
        check(bolt["rotation_degrees"],(0,0,90))
        x,y,z = bolt["position"]
        check(x-.009,0)
        for part in (hub,ring):
            holes = part["primitives"][0]["holes"]
            assert [-y,z,.007] in holes
    pts = []
    teeth = ring["primitives"][3:]
    for source in data.values():
        for p in source['primitives']:
            center = np.array(p["center"],dtype=float)
            if source["family"] == "H-12030":
                center = np.array([-center[1],center[0],center[2]])
            center += source["position"]
            if p["shape"]=="box":
                half = np.array(p["size"])/2
                for i in (-1,1):
                    for j in (-1,1):
                        for k in (-1,1):
                            pts.append(center+half*[i,j,k])
            else:
                for i in (-1,1):
                    for u,v in ((0,1),(0,-1),(1,0),(-1,0)):
                        pts.append(center+[i*p['length']/2,u*p['outer'],v*p['outer']])
    # Check the key corners and its clearance along the full insertion path.
    key = hub['primitives'][-1]
    key_top = key['center'][1]+key['size'][1]/2
    half = key['size'][2]/2
    assert np.hypot(key_top,half)<.086
    assert half<.074*np.sin(np.deg2rad(11))
    assert max(dist(p[1:],SEAT[1:]) for p in m['Shaft'])<.044
    assert abs(m["Shaft"][:,0].min()-SEAT[0]) < .148
    assert len(teeth) == 12
    rolling_check(teeth,m,origins)
    box = bounds(np.array(pts))
    center = (box[:3]+box[3:])/2
    radius = max(dist(p,center) for p in pts)
    print("Cog",box,"size",box[3:]-box[:3],"centre",center,"radius",radius)
    assert radius <= .55
    check(box,(-.012,-.173,-.173,.192,.173,.173))
    outer = max(np.linalg.norm(p[1:]) for p in pts)
    assert outer < .19*np.cos(pi/48)
    assert outer+.160 < .338 and .135+.199 < .338
    check(m["Idler2"][:,0].min(),-14.475)
    for a,b,teeth_sum in (("CogSeat","Idler2",26),("Idler2","Idler1",28)):
        delta = dist(origins[a][1:],origins[b][1:])-.013*teeth_sum
        print(a,b,"tangency error",delta)
        assert abs(delta) < .005
    for key in ("Idler1","Idler2"):
        pts = m[key]-origins[key]
        r = np.linalg.norm(pts[:,1:],axis=1)
        # Two crest points per tooth on the back profile.
        tips = pts[(r>.19899)&(pts[:,0]>.03199),1:]
        assert len(np.unique(tips.round(5),axis=0)) == 28
    check(origins["Idler1"][2]-origins["Rack"][2],.182)
    print("Pitch",pi*.026,"bolt shank radius .006, bore .007, penetration",.03-.014)


meshes, origins = imported()
placement(meshes)
cog(meshes,origins)
