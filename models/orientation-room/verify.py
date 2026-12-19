"""Headless Blender round trip. Run after build.py from the same checkout."""
import json
import sys
from math import dist, pi, tau
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
PROPOSAL = json.loads((HERE/"placement-changes.json").read_text())
LX, LZ = PROPOSAL["lectern"]["x"], PROPOSAL["lectern"]["z"]
ASSETS = HERE.parents[1] / "game/workshop/assets"
ZERO = (0,0,0)
PIVOT = (-14.50,5.92,5.65)
PIN = (-14.64,6.14,5.10)
SEAT = (-14.434,6.52,5.8)
LAYOUT = json.loads((ASSETS/"workshop-layout.json").read_text())["workshop"]["orientation"]
WRECK = json.loads((ASSETS/"orientation-wreck.json").read_text())
PIECES = WRECK["pieces"]
CASE = dict(Case=(-13.645,1.30,17.14),CaseDoor=(-13.53,1.30,17.48),
            CaseGlass=(-13.52,1.30,17.14),BackupManual=(-13.60,1.30,17.14))
EXPECTED = {
    "annex": dict(Shell=ZERO, Services=ZERO, Portal=ZERO, Lights=ZERO, FlickerStrip=(-28.45,9.369,3.2),
                  Numeral=(-31.15,7.14,6.197)),
    "door": dict(Frame=ZERO, Leaf=(-14,6.79,3.2), Lamp=(-14,8.73,3.2)),
    "lock": dict(Housing=(-14.315,6.34,5.425), Glass=(-14.477,6.52,5.8),
                 Rack=(-14.438,6.52,4.916), Idler1=(-14.438,6.52,5.098),
                 Idler2=(-14.438,6.52,5.462), Shaft=SEAT, CogSeat=SEAT,
                 Pin=PIN, PinAxis=PIN, Lever=PIVOT, LeverPivot=PIVOT),
    "props": dict(Lectern=(LX,5.04,LZ), OrientationManual=(LX,6.042351,LZ)),
    "balcony": dict.fromkeys("Deck Rails Brackets Flight1 Landing Flight2 Posts StairLights".split(), ZERO) | CASE,
    "wreck": {p["node"]:p["boxes"][0]["center"] for p in PIECES}
             | dict(Impact=ZERO,TreadScars=ZERO),
}
EPS = 1e-5


def game(v):
    return (v.x,v.z,-v.y)


def bounds(points):
    return np.r_[points.min(axis=0),points.max(axis=0)]


def check(actual, expected):
    assert np.max(np.abs(np.asarray(actual)-expected)) < EPS, (actual,expected)


def imported():
    meshes, origins, trees, targets, structure = {}, {}, {}, {}, {}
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
            if name == "CaseGlass":
                assert obj.parent.name == "CaseDoor"
                assert mesh.materials[0].diffuse_color[3] < .15
            if asset == "wreck":
                assert ("WreckEye" in mesh.materials) == (name=="Head")
                for mat in mesh.materials:
                    shader = mat.node_tree.nodes.get("Principled BSDF")
                    assert not shader.inputs["Emission Strength"].default_value or not any(
                        shader.inputs["Emission Color"].default_value[:3])
            # Test the actual triangles with the door raised. Keep surface IDs
            # so a hit on the eye bezel cannot stand in for a hit on the eye.
            faces = [list(t.vertices) for t in mesh.loop_triangles]
            if name in ("Impact","TreadScars"):
                meshes[name+" triangles"] = pts[np.asarray(faces)]
            materials = [mesh.materials[t.material_index].name for t in mesh.loop_triangles]
            raised = pts+(0,3.5,0) if name=="Leaf" else pts
            trees[name] = BVHTree.FromPolygons(raised,faces,all_triangles=True),materials
            for part,finish in [("Head","WreckEye"),("Torso","Blue grey satin")]:
                if name == part:
                    idx = np.array(faces)[np.array(materials)==finish]
                    targets[part] = np.mean(pts[np.unique(idx)],axis=0)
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
            if name in ("Shell","Frame","Portal","Services","StairLights"):
                for tri in mesh.loop_triangles:
                    x,y,z,u,v,w = bounds(pts[list(tri.vertices)])
                    if w<=1.70+EPS or z>=4.70-EPS or v<=5.04+EPS:
                        continue
                    if y<8.54-EPS:
                        assert u<=-14.15+EPS or x>=-13.85-EPS
                    if y<12.04-EPS:
                        assert u<=-14.08+EPS or x>=-13.92-EPS
            if asset == "balcony" and name not in CASE:
                # Group whole triangles along the stair for conservative route
                # sweeps. Keep the full extents of spans crossing bin edges.
                triangles_xyz = pts[np.asarray(faces)]
                bins = np.floor(triangles_xyz[:,:,2].mean(axis=1))
                for i in np.unique(bins):
                    group = triangles_xyz[bins==i].reshape(-1,3)
                    structure[f"{name} {i}"] = tuple(bounds(group).round(5))
                # Test every triangle's bounds, including faces spanning the inside
                # corner where a single AABB would include the Foot Bay.
                for tri in mesh.loop_triangles:
                    x,y,z,u,v,w = bounds(pts[list(tri.vertices)])
                    assert z >= 5-EPS or y >= 2.1-EPS, name
                    if u > -11.5+EPS and w > 5+EPS:
                        assert name=="Rails" and y>5.04 and w<=5.2, name
        print(asset,triangles,'triangles')
        assert 0 < triangles < {"annex":40000,"wreck":18000}.get(asset,15000)
    return meshes,origins,trees,targets,structure


def placement(m):
    check(bounds(m["Leaf"]),(-14.08,5.04,1.7,-13.92,8.54,4.7))
    check(bounds(m["Housing"]),(-14.48,5.69,4.75,-14.15,6.99,6.10))
    check(bounds(m["Deck"]),(-13.85,4.84,1.45,-10.95,5.04,5.00))
    check(bounds(m["Landing"]),(-13.65,2.32,8.78,-11.85,2.52,10.78))
    check(bounds(m["BackupManual"]),(-13.66,1.075,16.965,-13.54,1.525,17.315))
    check(bounds(m["CaseGlass"])[3],-13.52)
    check(bounds(np.vstack([m[k] for k in CASE])),(-13.77,.85,16.79,-13.52,1.75,17.49))
    check(m["Lectern"][:,1].max(),6.14)
    check(m["Rails"][:,1].max(),6.14)
    for name,tip in (("Pin", PIN),("Shaft",(-14.58,6.52,5.8))):
        pts = m[name]
        face = bounds(pts[pts[:,0] < pts[:,0].min()+EPS])
        check((face[:3]+face[3:])/2,tip)
    grip = m["Lever"][abs(m["Lever"][:,2]-5.65)>.14]
    check((grip.min(axis=0)+grip.max(axis=0))/2,(-14.78,5.88,5.65))
    for x in (-13.56,-11.94):
        for z in (8.90,10.66):
            pts = m["Posts"]
            post = pts[(abs(pts[:,0]-x)<.08)&(abs(pts[:,2]-z)<.08)]
            check(bounds(post),(x-.07,0,z-.07,x+.07,2.32,z+.07))
    for name,y,z in (("Flight1",5.04,5.00),("Flight2",2.52,10.78)):
        pts = m[name]
        check(bounds(pts)[[0,2,3,4,5]],(-13.65,z,-11.85,y,z+3.78))
        for i in range(14):
            tread = pts[(abs(pts[:,0]+12.75)<.821)&(abs(pts[:,1]-y+.18*i)<EPS)]
            check(bounds(tread)[[0,2,3,5]],(-13.57,z+.27*i,-11.93,z+.27*(i+1)))
    rails = m["Rails"]
    for h,r in ((.55,.019),(1.075,.025)):
        for x,z in ((-10.99,4.96),(-11.42,5.16),(-11.89,5)):
            for sign in (-1,1):
                assert np.linalg.norm(rails-(x,5.04+h,z+sign*r),axis=1).min() < EPS
        for x,y,z in ((-13.78,5.04,5),(-13.61,2.52,8.78)):
            assert np.linalg.norm(rails-(x,y+h,z),axis=1).min() <= r+EPS
    stair = LAYOUT["stair"]
    check(stair["landing"],(8.78,10.78,2.52))
    for flight,name in zip(stair["flights"],("Flight1","Flight2")):
        box = bounds(m[name])
        check(flight["center"],(-12.75,box[4]-1.26,(box[2]+box[5])/2))
    check(stair["runout"],m["Flight2"][:,2].max()+2)
    check(stair["runout"],16.56)
    pts = m["Brackets"]
    for z in (1.7,4.75):
        check(bounds(pts[abs(pts[:,2]-z)<.09]),(-13.85,4.04,z-.08,-11.45,4.84,z+.08))
    print("28 treads, 2 m landing, 16.56 runout, guard and post placement passed")


def lighting(m):
    lights = json.loads((ASSETS/"orientation-lights.json").read_text())["lights"]
    layout = LAYOUT
    annex = [v for v in lights if v["group"]=="annex"]
    balcony = [v for v in lights if v["group"]=="balcony"]
    assert len(annex)+len(layout["lights"]) <= 6 and len(balcony)==5
    expected = {"deck":(2.12,1.45),"upper":(6.82,1.05),"turn":(9.78,1.2),
                "lower":(13.08,1.15),"under_landing":(9.78,.35)}
    for light in balcony:
        check((light["position"][2],light["energy"]),expected[light["id"]])
    assert len(annex)+len(balcony)==len(lights)==len({v["id"] for v in lights})
    for spec in lights:
        assert spec["shadow"] is False and spec["type"] in ("omni","spot")
        assert spec["energy"]>0 and spec["range"]>0
        color = spec["color"]
        assert len(color)==7 and color.startswith("#") and int(color[1:],16)>0
        assert len(spec["position"])==3
        if spec["type"]=="spot":
            assert abs(dist(spec["direction"],ZERO)-1)<.001 and 0<spec["spot_angle"]<90

    # Check actual fixture vertices over the walking surface. Ignore the
    # underside fixture below the landing and the in-guard light strips.
    for x,y,z in m["StairLights"]:
        if 8.78 < z < 10.78 and y < 2.52:
            assert y >= 2.10
            continue
        rise = sum(np.clip(z-head,0,3.78)*2/3 for head in (5,10.78))
        west = -13.78+.17*np.clip((z-5)/3.78,0,1)
        if min(abs(x-west),abs(x+11.89)) < .04 and abs(y-(5.04-rise+.515)) < .05:
            continue
        assert y-(5.04-rise) > 2.10, (x,y,z)

    # Every exterior source should sit just under its lens. Allow a small
    # tolerance for the chamfer. Evaluate the cone at both sides of each tread.
    for spec in balcony:
        x,y,z = spec["position"]
        delta = m["StairLights"]-[x,y,z]
        assert np.any((abs(delta[:,0])<.55) & (abs(delta[:,2])<.4)
                      & (delta[:,1]>.04) & (delta[:,1]<.08)),spec
    def covered(target):
        for spec in balcony:
            if spec["id"]=="under_landing":
                continue
            ray = np.array(target)-spec["position"]
            d = np.linalg.norm(ray)
            if d < spec["range"] and ray @ spec["direction"] > d*np.cos(np.deg2rad(spec["spot_angle"])):
                return True
        return False
    for y,z in ((5.04,5.00),(2.52,10.78)):
        for i in range(14):
            for x in (-13.50,-12.75,-12.00):
                assert covered((x,y-.18*i,z+.27*i+.135))
    for target in ((-11.33,5.04,1.83),(-12.75,2.52,9.78),(-12.75,0,16.56)):
        assert covered(target),target
    print("Light budgets, lens positions and 84 tread samples passed")


def approach(m):
    # The control uses the centre of the imported book bounds. The collision
    # box remains lower than the rest, so the pickup ray clears its top.
    book = bounds(m["OrientationManual"])
    at = (book[:3]+book[3:])/2
    x,y,z,_ = LAYOUT["start"]
    start = dist((x,y+1.63,z),at)
    assert start<2.35 and at[1]>5.04+.94
    assert m["Lectern"][:,2].max()+.26 < 3.2
    # +X rises on the rest, presenting the cover toward the starting eye.
    assert np.corrcoef(m["OrientationManual"][:,:2].T)[0,1]>.95
    print(f"Book from spawn {start:.3f} m")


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


def sightlines(m,trees,targets,study):
    def first(eye,target,ignore=()):
        ray = Vector(target)-Vector(eye)
        hits = []
        for name,(tree,materials) in trees.items():
            if name in ignore:
                continue
            point,_,index,d = tree.ray_cast(Vector(eye),ray.normalized(),ray.length+.035)
            if point is not None:
                hits.append((d,name,materials[index]))
        return min(hits,default=(None,None,None))[1:]

    glass,book = CASE["CaseGlass"],CASE["BackupManual"]
    pane = bounds(m["CaseGlass"])
    corners = [(glass[0],y,z) for y in pane[1::3] for z in pane[2::3]]
    for eye in (study.foot,study.pickup):
        for target in [glass,*corners]:
            # Aim 0.05 mm inside each corner to avoid a float32 edge miss.
            hit = first(eye,Vector(target).lerp(Vector(glass),.0001))
            assert hit[0]=="CaseGlass",(eye,target,hit)
        assert first(eye,book,{"CaseGlass"})[0]=="BackupManual"
    far = max(dist(study.pickup,t) for t in corners)
    assert far < 2.35 < dist(study.foot,glass)
    print(f"Case at toe {dist(study.foot,glass):.3f}, pickup {dist(study.pickup,glass):.3f}, "
          f"farthest pane corner {far:.3f}, book {dist(study.pickup,book):.3f}")

    # The recorded playthrough aims straight at the wreck on the descent.
    for name,eye in (study.eyes | {"Landing":(-12.75,4.14,9.89),
                                  "Stair foot":(-12.75,1.62,15.75)}).items():
        if name in study.eyes:
            assert first(eye,study.target)[0]=="Torso",name
        assert first(eye,targets["Torso"])[0]=="Torso",name
        assert first(eye,targets["Head"])==("Head","WreckEye"),name
        print(name,"to grille and WreckEye clear")

    # Rotation of the child pane and frame around the exported hinge.
    moving = np.vstack((m["CaseDoor"],m["CaseGlass"]))-CASE["CaseDoor"]
    for a in np.deg2rad(np.arange(0,-101,-1)):
        c,s = np.cos(a),np.sin(a)
        opened = moving @ np.array([[c,0,-s],[0,1,0],[s,0,c]])+CASE["CaseDoor"]
        assert opened[:,0].min()>m["Case"][:,0].max()
    assert opened[:,0].max()>-12.86 and opened[:,2].min()>17.46


def wreck_details(m,trees,targets,study,room):
    floor = m["Impact"]
    assert 0 <= floor[:,1].min() and floor[:,1].max() < .03
    fork = [(-10.5,study.pickup[2]),(-10.5,17.5)]
    paths = [study.pad,*study.corridor(study.path),*study.corridor(fork)]
    gap = min(room.gap(bounds(tri),box) for tri in m["Impact triangles"] for box in paths)
    assert gap > 0, gap
    # Every paint chip lies flat on a single closed strip of the second flight.
    for tri in m["TreadScars triangles"]:
        x,y,z,u,v,w = bounds(tri)
        check(y,v)
        i = int((z-study.LOW)/room.TREAD)
        assert 0<=i<14 and -13.57<=x<u<=-11.93 and w<study.TOE
        assert any(a<=z-study.LOW-i*room.TREAD and w-study.LOW-i*room.TREAD<=b
                   for a,b in [(0,.032),(.0645,.0855),(.1245,.1455),(.1845,.2055),(.238,.27)])
        hit,_,_,d = trees["Flight2"][0].ray_cast(Vector(tri.mean(axis=0)),Vector((0,-1,0)),.002)
        assert hit is not None and 0<d<.002
    effects = {e["type"]:e for e in WRECK["effects"]}
    assert set(effects)=={"flicker","sparks","smoke"}
    assert effects["flicker"]["material"]=="WreckEye"
    assert dist(effects["flicker"]["position"],targets["Head"])<.015
    assert effects["sparks"]["colors"]==["#69edff","#ffffff"]
    for k,e in effects.items():
        part = "Head" if k=="flicker" else "Torso"
        assert e["rate_hz"]>0 and trees[part][0].find_nearest(Vector(e["position"]))[3]<.035
    print(f"Floor details {floor[:,1].max()*1000:.1f} mm high, {gap:.3f} m clear of paths and runout")
    print("Tread paint supported, three effect anchors checked")


def placement_study(m,trees,targets,structure):
    # The original placement study computes the move relative to the old
    # return. Supply its baseline in memory only, then verify every new datum
    # against the live layout and the reimport. Do not regenerate design files.
    path = HERE.parents[1]/"design/game/orientation-room"
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(path),str(path/"intro")]
    import study as room
    current = room.w["orientation"]
    balcony,stair = current["balcony"],current["stair"]
    current["balcony"] = dict(balcony,extension=[room.WALL,-11.8,room.SOUTH,room.HEAD])
    current["stair"] = dict(stair,landing=[room.MID,room.LOW,room.H/2],runout=room.TOE+2)
    try:
        import placement_study as study
    finally:
        current.update(balcony=balcony,stair=stair)
    check((study.HEAD,study.MID,study.LOW,study.TOE,study.END),
          (5,8.78,10.78,14.56,16.56))
    assert len(PIECES)==len(study.pieces)==10
    assert {p["node"] for p in PIECES}==study.pieces.keys()
    wreck_details(m,trees,targets,study,room)
    for piece in PIECES:
        name = piece["node"]
        box, = piece["boxes"]
        assert box["yaw_degrees"]==0
        solid = room.box(box["center"],box["size"])
        check(solid,study.pieces[name])
        actual = bounds(m[name])
        check(actual[1],0)
        assert np.all(actual[:3]>=np.array(solid[:3])-EPS),name
        assert np.all(actual[3:]<=np.array(solid[3:])+EPS),name
        study.pieces[name] = solid
    study.extent = room.union(*study.pieces.values())
    study.target = room.center(study.extent)
    check(study.target,(-11.55,.60,17.70))
    measured = tuple(bounds(np.vstack([m[k] for k in CASE])).round(5))
    check(measured,study.case)
    check(measured,room.box(current["case"]["center"],current["case"]["size"]))
    check(current["case"]["pane"],CASE["CaseGlass"])
    check(current["case"]["book"],CASE["BackupManual"])
    study.groups["Case"]["case"] = study.case = measured
    study.groups["Structure"].update(structure)
    study.fixed_groups["Stair, posts and deck"].update(structure)
    result = study.check()
    print("10/10 grounded pieces inside their study solids")
    print(len(room.tasks),"routes, padded minima",
          {k:round(float(r["all"][0]),3) for k,r in result.items()})
    for k in ("empty","load","access"):
        d,task,_,kind,node,raw = result["Wreck"][k]
        print(f"{task} {kind} vs {node}: {raw:.3f} raw, {d:.3f} padded")
    for name,boxes in study.fixed_groups.items():
        print(name,"wreck %.3f case %.3f" % tuple(room.nearest(study.groups[k],boxes)[0]
                                                  for k in ("Wreck","Case")))
    fixed = study.fixed | study.pieces | study.posts | {"case":study.case}
    print("Walk %.3f fork %.3f wreck to case %.3f overhead %.3f" % (
        study.walk_gap(study.path,fixed)[0],
        study.walk_gap([(-10.5,15.65),(-10.5,17.5)],fixed)[0],
        room.nearest(study.pieces,study.groups["Case"])[0],study.overhead(study.lights)[0]))
    sightlines(m,trees,targets,study)


meshes, origins, trees, targets, structure = imported()
placement(meshes)
approach(meshes)
lighting(meshes)
placement_study(meshes,trees,targets,structure)
cog(meshes,origins)
