"""Blender mesh and site checks. No registration or game startup."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from parts import *
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

EPS = 3e-6  # WB4 shared-face float precision


def read(file):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(file))
    return {o.name:o for o in bpy.context.scene.objects}


def geometry(o):
    data = o.data
    a = np.empty(3*len(data.vertices),'f')
    data.vertices.foreach_get('co',a)
    m = np.array(o.matrix_world)
    v = a.reshape(-1,3)@m[:3,:3].T+m[:3,3]
    v = v[:,[0,2,1]]*[1,1,-1]
    t = np.empty(3*len(data.polygons),'i')
    data.loops.foreach_get('vertex_index',t)
    return v,t.reshape(-1,3)


def tree(v,t):
    return BVHTree.FromPolygons(v.tolist(),np.asarray(t).tolist(),all_triangles=True)


def site():
    w = b.W
    z = w.zones
    l,h = z.load()
    work = l['workshop']
    stands = [(-1.54,1.21,20.60,21.10),(.77,2.43,20.11,20.65)]
    cart = z.rect(*w.CART,1.4,1.4)
    assert min(z.gap(cart,r) for r in stands) >= .9
    obstacles = [(k,r) for k,u in z.units(l,h).items() for r in u.rects]
    for item in work['solids']:
        if item['solid'] and item['parent'] not in ('crane_bridge','crane_trolley'):
            lo,hi = z.world_box(item,work['groups'])
            if hi[1]>.02 and lo[1]<4.4:
                obstacles.append((item['id'],(lo[0],hi[0],lo[2],hi[2])))
    for r in stands+[cart]:
        assert z.inside(r,z.ZONES['module']['rects'])
        for k,q in obstacles:
            assert z.gap(r,q)>=.90,(r,k,q)
    print('Layout floor neighbours and cart aisle clear')


def pockets():
    nodes = read(OUT/'axle_block.glb')
    v,t = geometry(nodes['AxleBlock'])
    v -= BLOCK
    bed = tree(v,t)
    assert abs(v[:,1].min())<EPS and v[:,1].max()<.590
    prev = -10
    for i,x in enumerate(XS):
        side = (-1)**i
        assert np.allclose(nodes['Shoulder%d'%i].location,[x,0,.58],atol=EPS)
        group = list(axle(side,unit=1+i//2))
        assert len(group)==12
        pieces = {uid:np.array(a) for uid,a,_ in group}
        all_v = np.vstack(list(pieces.values()))
        assert x+all_v[:,0].min()-prev>.18
        prev = x+all_v[:,0].max()
        shaft = next(v for k,v in pieces.items() if k.startswith('BP-203'))
        assert group[0][0].startswith('BP-203')
        tongue = shaft[shaft[:,1]<.58-EPS]
        assert np.all(np.abs(tongue[:,[0,2]])<=[.052,.143])
        assert abs(tongue[:,1].min()-.55)<EPS
        for dx,dz,y in [(0,0,.55),(-.1,0,.58),(.1,0,.58)]:
            assert abs(bed.ray_cast((x+dx,1,dz),(0,-1,0))[0].y-y)<EPS
        # Above the shoulder, the 150 mm journal clears the outboard bolts. Sweep the tongue.
        for dy in np.linspace(EPS,.031,32):
            assert not bed.overlap(tree(shaft+[x,dy,0],group[0][2]))
        # Nut sweep and socket extension to clear the lip, then 300 mm handle.
        nut = next(v for k,v in pieces.items() if k.startswith('BP-206'))
        plate = next(v for k,v in pieces.items() if k.startswith('BP-202'))
        neighbour = .69-np.abs(plate[:,0]).max()
        assert np.linalg.norm(nut[:,[0,2]],axis=1).max()+.05 < neighbour
        assert np.abs(plate[:,0]).max()+.075<neighbour
        for uid,a in pieces.items():
            if uid.startswith(('H-10040','H-08040')):
                c = (a.min(0)+a.max(0))/2
                r = np.linalg.norm(c[[0,2]])
                assert r-.014>.10 and abs(c[0])+.014<.69-.25
                y = a[:,1].max()+.09
                assert y>all_v[:,1].max()+.025
                for swing in np.radians(np.arange(-45,46)):
                    assert abs(c[0]+.30*np.sin(swing))+.05<neighbour
                    assert c[2]+.30*np.cos(swing)-.05>-.34
        assert abs(all_v[:,1].max()-.974)<EPS
    print('Four complete axle sets, shoulder and tongue seats, vertical sweeps, tool envelopes')


def meshset(nodes):
    bpy.context.view_layer.update()
    return {name:geometry(o) for name,o in nodes.items() if o.type=='MESH'}


def combined(parts):
    vertices,faces = [],[]
    offset = 0
    for v,t in parts:
        vertices.append(v)
        faces.append(np.asarray(t)+offset)
        offset += len(v)
    return np.vstack(vertices),np.vstack(faces)


def clear(nodes,load,label,dy=0):
    for name,(v,t) in nodes.items():
        hits = load.overlap(tree(v+[0,dy,0],t))
        if hits:
            raise AssertionError((label,name,len(hits),v[t[hits[0][1]]]))


def bounds(v,lo,hi,name):
    assert np.all(v.min(0)>=np.array(lo)-EPS) and np.all(v.max(0)<=np.array(hi)+EPS),(name,v.min(0),v.max(0))


def deck():
    nodes = read(OUT/'engine_cart.glb')
    load = tree(*combined((v,t) for _,v,t in engine()))
    v,t = b.mesh('BP-201__001')
    flange = tree(np.array(v),t)
    for x in (-.5,.5):
        for z in (-.27,.17):
            assert abs(flange.ray_cast((x,z,.24),(0,0,-1))[0].z-.19)<EPS
    for f in np.linspace(0,1,9):
        pose(nodes,dock=f)
        controls(nodes,f)
        meshes = meshset(nodes)
        # At full expansion a collet touches radially. Back off the same
        # shared-face epsilon normal to that contact, not along the bore.
        for name,(v,t) in meshes.items():
            if f==1 and name.startswith('Collet'):
                a = np.radians(11.25+90*int(name[-1]))
                normal = np.array([np.cos(a),0,-np.sin(a)])
                assert min(load.find_nearest(pt)[3] for pt in v)<EPS
                clear({name:(v-EPS*normal,t)},load,'expanded pin')
            else:
                clear({name:(v,t)},load,'dock',-EPS)
        for k,(v,t) in meshes.items():
            bounds(v,(-.7,0,-.7),(.7,1.37,.7),k)
            if v[:,1].max()>.50:
                bounds(v,(.25,.18,-.69),(.525,1.37,-.538),k)
    base = tree(*meshes['Chassis'])
    for x in (-.5,.5):
        for z in (-.27,.17):
            assert abs(base.ray_cast((x,1,z),(0,-1,0))[0].y-.45)<EPS
    print('Cart supports, four castors and feet, occupied pin travel and panel')


def stations():
    for cart in (True,False):
        height = 2.56 if cart else 2.72
        for file in (('tower_a','tower_b') if cart else ('service_bed',)):
            nodes = read(OUT/(file+'.glb'))
            for unit in (1,2):
                items = [(np.array(v)+[0,height-2.56,0],t) for uid,v,t in engine(unit,None if cart else ('chamber',))]
                load = tree(*combined(items))
                if cart:
                    for j in range(3):
                        for f in np.linspace(0,1,17):
                            pose(nodes,*([1]*j+[f]))
                            meshes = meshset(nodes)
                            for name,(v,t) in meshes.items():
                                bounds(v,(-.7,0,-.7),(.7,3,.7),name)
                            clear(meshes,load,(file,j,f))
                # Empty receiver with load at pilot, descent, and load transfer.
                for f in np.linspace(0,1,19):
                    if cart:
                        pose(nodes,1,1,1,f,f)
                    else:
                        for name,o in nodes.items():
                            if name.startswith('Slide'):
                                o.location.x = .597-.087*f
                            if name.startswith('Ram'):
                                o.location.x = -.058-.087*f
                    meshes = meshset(nodes)
                    clear(meshes,load,('slide',file,f),-.030)
                    if cart:
                        clear(meshes,load,('return',file,f),-.024)
                for dy in np.linspace(EPS,.03,16):
                    clear(meshes,load,('seat',file,dy),-dy)
                for name,(v,t) in meshes.items():
                    if name.startswith('Sole'):
                        assert abs(v[:,1].max()-height)<EPS
                        patch = v[v[:,1]>height-EPS]
                        for x,y,z in patch:
                            hit = load.ray_cast((x,y-.001,z),(0,1,0))[0]
                            assert hit and abs(hit.y-y)<EPS,(file,name,x,y,z,hit)
                print('Shoe seats, stops, release and folding',file,unit)



def tools(kind):
    return read(OUT/(('plate' if kind.isdigit() else kind)+'_head.glb'))


def lifts():
    for kind in ('201','212','axle','transfer'):
        parts = list(load_parts(kind))
        v,t = combined((v,t) for uid,v,t in parts)
        load = tree(v,t)
        nodes = tools(kind)
        for f in np.linspace(0,1,26):
            grip(nodes,f)
            mesh = meshset(nodes)
            if not f:
                for dy in np.linspace(0,.55,45):
                    clear(mesh,load,(kind,'withdraw',dy),dy)
            if f<1:
                clear(mesh,load,(kind,'close',f))
        # Check the middle of each individual rubber or steel seat.
        for name,(pv,pt) in mesh.items():
            if name.startswith(('Grip','Chuck','Upper','Lower')):
                samples = pv
                if kind=='transfer':
                    angle = np.radians(56.25+90*int(name[-1]))
                    c,s = np.cos(angle),np.sin(angle)
                    samples = [[.485*c-z*s,.115 if name.startswith('Upper') else .145,.485*s+z*c]
                               for z in ((0,) if name.startswith('Upper') else (-.022,.022))]
                    for p in samples:
                        assert tree(pv,pt).find_nearest(p)[3]<EPS and load.find_nearest(p)[3]<EPS,(name,p)
                gap = min(load.find_nearest(p)[3] for p in samples)
                assert gap < EPS,(kind,name,gap)
        # For a touching surface distinguish float noise from penetration.
        for name,(pv,pt) in mesh.items():
            for j,k in load.overlap(tree(pv,pt)):
                for point in pv[pt[k]]:
                    hit,normal,_,dist = load.find_nearest(point)
                    if (point-hit)@normal < -EPS:
                        raise AssertionError((kind,name,point,hit,dist))
        print('Lift grip and release',kind)


def transfer():
    fixtures = []
    for file in ('tower_a','tower_b','service_bed'):
        nodes = read(OUT/(file+'.glb'))
        if file.startswith('tower'):
            pose(nodes,1,1,1,1,1)
            dy = 2.26
        else:
            for k,o in nodes.items():
                if k.startswith('Slide'):
                    o.location.x = .510
                if k.startswith('Ram'):
                    o.location.x = -.145
            dy = 2.42
        fixtures.extend((v-[0,dy,0],t) for v,t in meshset(nodes).values())
    steel = tree(*combined(fixtures))
    nodes = tools('transfer')
    for f in np.linspace(0,1,31):
        grip(nodes,f)
        mesh = meshset(nodes)
        clear(mesh,steel,'grip')
        if f==0 or f==1:
            for y in np.linspace(0,.55,56):
                clear(mesh,steel,('withdraw/land',f,y),y)
    print('Open frame at both seats, finger sweep, approach and withdrawal')


def turnover():
    nodes = tools('axle')
    # Machine reaches over adjacent finished work, picks straight up and
    # turns only once the lowest corner has cleared the entire row.
    occupied = tree(*combined((np.array(v)+[i*.69,-.738,0],t)
                    for i in (-1,1) for _,v,t in axle(i)))
    for f in np.linspace(0,1,15):
        grip(nodes,f)
        mesh = meshset(nodes)
        for dy in (np.linspace(0,.5,26) if f in (0,1) else [0]):
            clear(mesh,occupied,'row neighbours',dy)
    body = tree(*mesh['AxleHead'])
    v,t = combined((v,t) for _,v,t in load_parts('axle'))
    for a in np.linspace(0,np.pi/2,46):
        c,s = np.cos(a),np.sin(a)
        moved = v@np.array([[1,0,0],[0,c,s],[0,-s,c]])
        assert moved[:,1].min()+.738+.70>.974
        clear({'axle':(moved,t)},body,'turn')
    for side in (-1,1):
        # Horizontal journal above flange and beside the air way.
        neighbours = tree(*combined((v,t) for uid,v,t in engine(1,('thrust',))
                          if uid.split('__')[0] in ('BP-201','BP-210','BP-215','BP-222')))
        for f in np.linspace(0,1,20):
            grip(nodes,f,90)
            fixture = {k:(v[:,[2,1,0]]*[-side,1,side]+[side*.712,.64,0],t)
                       for k,(v,t) in meshset(nodes).items()}
            for dy in (np.linspace(0,.6,31) if f in (0,1) else [0]):
                clear(fixture,neighbours,'axle drop',dy)
    print('Axle neighbour clearance, quarter turn, two flange-side releases')


def sink():
    parts = []
    for name in ('service_bed','axle_block'):
        parts.extend(meshset(read(OUT/(name+'.glb'))).values())
    pit = meshset(read(OUT/'bed_pit.glb'))
    covers = {k:pit[k] for k in ('Cover0','Cover1')}
    well = tree(*pit['Well'])
    for name,(v,t) in covers.items():
        assert abs(v[:,1].max())<EPS
        for f in np.linspace(0,1,25):
            d = f*(-2.72 if name=='Cover0' else .73)
            assert not well.overlap(tree(v+[0,0,d],t)),(name,d)
    for v,t in parts:
        assert v[:,1].max()-2.82<-.05
        # Inside the L-shaped well through the complete vertical stroke.
        assert np.all((v[:,0]>-.86)|(v[:,2]>1.95))
        bounds(v,(-3.18,0,-.74),(.86,2.77,2.65),'service pit')
    v,t = pit['Platen']
    for d in np.linspace(0,2.82,32):
        assert not well.overlap(tree(v+[0,d,0],t)),d
    assert abs(v[:,1].max()+2.82)<EPS
    print('Covers flush, well and ram travel, bed inside openings')


def seals():
    hardware = meshset(read(ROOT/'models/boosters/output/boosters_thrust_hardware.glb'))
    seats = [('OR-038',0,.34,.1775,[215,216,218]),
             ('R-80',0,.34,.1657,[201,215]),('R-80__squeezed',0,.34,.1657,[201,215]),
             ('OR-028',0,.34,.1035,[215,219]),('OR-028',0,.34,-.368,[220,219]),
             ('OR-066',0,.18,-.459,[126,220]),
             ('OR-552__flange',0,0,.168,[201,210]),('OR-552',0,0,-.354,[212,210]),
             ('OR-080',.18,.18,-.9013,[130,185])]
    bad = []
    for key,x,q,a,loads in seats:
        v,t = hardware[key]
        world = v[:,[0,2,1]]*[1,-1,1]+[x,q,a]
        for n in loads:
            pv,pt = b.mesh('BP-%d__001'%n)
            part = tree(np.array(pv),pt)
            depths = []
            for p in world:
                hit,normal,_,distance = part.find_nearest(p)
                if distance<.003 and (p-hit)@normal < -EPS:
                    depths.append(distance)
            if depths:
                bad.append((key,n,round(1000*max(depths),4)))
    print('Seal vertex intrusions in mm',bad)
    assert not bad,bad


def pickup():
    # Lift the whole engine through the two parked heads after t18.
    fixed = {}
    for file in ('tower_a','tower_b','engine_cart'):
        nodes = read(OUT/(file+'.glb'))
        fixed.update(meshset(nodes))
    near = {k:m for k,m in fixed.items() if m[0][:,1].max()>.45+EPS}
    for unit in (1,2):
        load = tree(*combined((v,t) for _,v,t in engine(unit)))
        for dy in np.linspace(EPS,2.5,101):
            clear(near,load,('pickup',unit,dy),-dy)
    print('Both finished engines pass folded forks and north panel')


def sliding():
    for file in ('tower_a','tower_b'):
        nodes = read(OUT/(file+'.glb'))
        tag = file[-1].upper()
        for f in np.linspace(0,1,21):
            for hub,roll,jack,shoe,pin in [(f,0,0,0,0),(1,f,0,0,0),(1,1,f,0,0),
                                          (1,1,1,f,0),(1,1,1,1,f)]:
                pose(nodes,hub,roll,jack,shoe,pin)
                mesh = meshset(nodes)
                cross = tree(*mesh['Roll'+tag])
                for j in '01':
                    for k in ('Sole','Slide','Ram','Contact'):
                        assert not tree(*mesh[k+tag+j]).overlap(cross),(file,k,f)
                    assert not tree(*mesh['Latch'+tag+j]).overlap(tree(*mesh['Slide'+tag+j])),(file,'latch',f)
                for a,bname in [('Hub','Jack'),('Roll','Stage'),('Stage','Jack')]:
                    assert not tree(*mesh[a+tag]).overlap(tree(*mesh[bname+tag])),(file,a,bname,f)
    print('Slide slots, crossheads and paired telescope strokes clear')


if __name__=='__main__':
    selected = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    cases = [sink,sliding,pickup,transfer,turnover,lifts,pockets,site,deck,stations,seals]
    assert set(selected)<={case.__name__ for case in cases}
    for case in cases:
        if not selected or case.__name__ in selected:
            case()
