"""14La. Run on the 13L scene with hip_back and hip_side traces loaded."""
from pathlib import Path
from math import sin,cos,pi,radians
import sys,csv
import bpy as b,bmesh
from mathutils import Vector, Matrix

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parent/'kit/src'))
from finish import finish
D=b.data
scene=b.context.scene
with (root.parents[1]/'design/torso/hip-components.csv').open() as f:
    parts={r['part_id']:r for r in csv.DictReader(f)}
for name in ('Trace hip_side.001','Ortho hip_side.001'):
    if name in D.objects:D.objects.remove(D.objects[name],do_unlink=True)
assert 'armour_rear' not in D.collections
def branch(parent,name):
    col=D.collections.new(name)
    parent.children.link(col)
    return col
rear=branch(branch(scene.collection,'armour_rear'),'hip_armour_rear')
ctx,ko=[D.collections[n] for n in ('context_hip','keep_clear')]
ivory,frame,ochre,gap=[D.materials['K.'+n] for n in ('Ivory','Frame','Ochre','Gap')]
Z=Vector((0,0,1))
aft=Vector((0,-1,0))
rx=Matrix.Rotation(pi/2,4,'X')
def mesh(name,v,f,col=ctx,mat=frame):
    m=D.meshes.new(name)
    m.from_pydata(v,[],f)
    m.materials.append(mat)
    bm=bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(m)
    bm.free()
    m.update()
    o=D.objects.new(name,m)
    col.objects.link(o)
    if col==ko:
        o.display_type='WIRE'
        o.hide_render=True
        o.hide_set(True)
    return o

def loft(name,rows,col=ctx,mat=frame,closed=False):
    n=len(rows[0])
    faces=[] if closed else [tuple(reversed(range(n))),tuple(range(n*(len(rows)-1),n*len(rows)))]
    for j in range(len(rows) if closed else len(rows)-1):
        a,b=j*n,(j+1)%len(rows)*n
        faces.extend((a+i,a+(i+1)%n,b+(i+1)%n,b+i) for i in range(n))
    return mesh(name,[v for row in rows for v in row],faces,col,mat)

def rect(x,X,y,Y,c=0):
    if not c:return [(x,y),(X,y),(X,Y),(x,Y)]
    return [(x+c,y),(X-c,y),(X,y+c),(X,Y-c),(X-c,Y),(x+c,Y),(x,Y-c),(x,y+c)]
def level(poly,z):return [(x,y,z) for x,y in poly]
def box(name,x,X,y,Y,z,T,col=ctx,c=0):
    return loft(name,[level(rect(x,X,y,Y,c),h) for h in (z,T)],col)
def turn(name,x,y,profile,col=ctx,n=32,ring=False):
    return loft(name,[[(x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n),z) for i in range(n)] for r,z in profile],col,closed=ring)
def tube(name,x,y,ri,ro,z,T,n=32):
    return turn(name,x,y,[(ri,z),(ro,z),(ro,T),(ri,T)],n=n,ring=True)
def sphere(name,x,y,z,r):
    bm=bmesh.new()
    bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=16,radius=r,matrix=Matrix.Translation((x,y,z)))
    bm.verts.index_update()
    mesh(name,[v.co[:] for v in bm.verts],[tuple(v.index for v in f.verts) for f in bm.faces],ko)
    bm.free()

def apply(o,mod):
    b.context.view_layer.objects.active=o
    b.ops.object.modifier_apply(modifier=mod.name)
    assert len(o.data.polygons),o.name
def cut(o,cutter):
    cutter.data.materials[0]=o.data.materials[0]
    mod=o.modifiers.new('Machine','BOOLEAN')
    mod.object=cutter
    mod.solver='EXACT'
    mod.operation='DIFFERENCE'
    apply(o,mod)
    D.objects.remove(cutter,do_unlink=True)
def finish_edges(o,width=.002):
    mod=o.modifiers.new('Edge break','BEVEL')
    mod.width=width
    mod.segments=2
    mod.limit_method='ANGLE'
    mod.angle_limit=radians(27)
    mod.harden_normals=True
    apply(o,mod)
    mod=o.modifiers.new('Face weighted','WEIGHTED_NORMAL')
    mod.keep_sharp=True
    apply(o,mod)

# Rear beam, socket envelopes and service access.
box('ctx_PV-100',-1.35,1.35,-.80,-.50,9.57,9.83)
for s,h in [(-1,'L'),(1,'R')]:
    x=s*1.10
    box('ctx_PV-100_horn_'+h,s*1.35,s*1.80,-.80,-.47,9.57,9.83)
    shell=[(.46,8.92),(.53,8.92)]
    shell+=[(.53*cos(i*pi/32),9.2+.53*sin(i*pi/32)) for i in range(16)]
    shell += [(.001,9.73),(.001,9.656)]
    shell += [(.456*cos(i*pi/32),9.2+.456*sin(i*pi/32)) for i in reversed(range(16))]
    turn('ctx_PV-110_'+h,x,0,shell,n=48,ring=True)
    tube('ctx_PV-110_flange_'+h,x,0,.49,.68,8.815,8.885,48)
    box('ctx_PV-110_tongue_'+h,x-.23,x+.23,-.70,-.30,9.56,9.80)
    box('ko_horn_window_'+h,s*1.625,s*1.80,-1.10,-.47,8.90,10.50,ko)
    box('ko_rig_clamp_'+h,s*.53,s*.81,-.83,-.45,9.47,9.93,ko)
    pin=turn('ko_rear_pin_'+h,s*.71,8.60,[(.08,.675),(.08,1.015)],ko)
    pin.data.transform(rx)
    for a,k in [(-1,'back'),(1,'front')]:
        tag=h+'_'+k
        eye=tube('ctx_PV-104_eye_'+tag,s*1.15,9.95,.05,.11,-a*.70-.04,-a*.70+.04)
        eye.data.transform(rx)
        box('ctx_PV-104_bar_'+tag,s*1.08,s*1.22,a*.71-.035,a*.71+.035,9.76,9.86)
        sphere('ko_lift_eye_'+tag,s*1.15,a*.70,9.95,.16)
        u=x+a*.15
        turn('ctx_PV-110_bolt_'+tag,u,-.60,[(.03,9.74),(.03,9.78)],n=6)
        turn('ko_bolt_tube_'+tag,u,-.60,[(.08,9.90),(.08,10.50)],ko)
    # Crown saddle between the spherical socket and the two rows of cast lands.
    box('ctx_PV-110_crown_'+h,s*1.255,s*1.65,-.41,.41,9.61,9.85,c=.045)

def identify(o,pid,idx,tag,d):
    row=parts[pid]
    o.name=f'{pid}__{idx:03d}'
    for k,v in dict(instance_id=o.name,part_id=pid,part_name=row['name'],finish=row['finish'],
        armor=row['category']=='armor',category=row['category'],subassembly=row['subassembly'],
        merge_group=tag,motion_group='pelvis',render_frame='pelvis',withdrawal=list(d),
        provisional=row['status'].startswith('provisional')).items():o[k]=v

# Kit meshes appended in 13L, local +Z points out of each seat.
index=6400
def mounting(o,centres,cap=False):
    global index
    base=10.30 if cap else .90
    d=Z if cap else aft
    for x,y in centres:
        index+=1
        # Countersink, dark socket wall, washer shoulder and 28 mm clearance bore.
        cutter=turn('drill',x,y,[(.014,base-.015),(.014,base+.054),(.034,base+.054),
            (.034,base+.092),(.042,base+.100),(.042,base+.113)],n=24)
        cut(o,cutter)
        if cap:
            turn('ctx_PV-110_land_'+str(index),x,y,[(.014,9.85),(.050,9.85),(.043,10.29),(.039,10.30),(.014,10.30)],ring=True)
        else:
            land=tube('ctx_PV-100_land_'+str(index),x,y,.014,.053,.80,.90)
            land.data.transform(rx)
        for pid in ('W-24','S-24090'):
            bolt=D.objects.new(pid,D.objects[pid+'__6301'].data)
            rear.objects.link(bolt)
            identify(bolt,pid,index,o['merge_group'],d)
            seat=Vector((x,y,base+.054))
            if not cap:seat=rx@seat
            bolt.location=seat
            bolt.rotation_euler=Z.rotation_difference(d).to_euler()
            bolt['seat']=list(seat)
            bolt['axis']=list(d)
            bolt['owner']=o.name
            if pid=='S-24090':
                bolt['captive']=True
                bolt['release_mm']=32
    for f in o.data.polygons:
        p=f.center
        if p.z>base+.055 and any((p.x-x)**2+(p.y-y)**2<.041**2 for x,y in centres):
            f.material_index=o.data.materials.find(gap.name)

# Skirt drawings in X,Z with depth positive aft. Folded bottom facets run
# into a clipped corner. Split the side face along the ochre break line.
def skirt(s,h):
    pid='PV-521-'+h if s else 'PV-520'
    def profile(t):
        if s:
            return [(s*x,y) for x,y in [(.607+t,9.023+t),(.669+t,8.95+t),
                (1.414-t,8.991+t),(1.62-t,9.203+t),(1.62-t,10.252-t),
                (1.442-t,10.45-t),(.673+t,10.45-t),(.607+t,10.384-t)]]
        return rect(-.594+t,.594-t,8.95+t,10.45-t,.067)
    o=loft(pid,[level(profile(t),z) for t,z in ((.011,.90),(0,.913),(0,.966),(.029,.996),(.038,1))],rear,ivory)
    identify(o,pid,1,'hip-'+h if s else 'armour',aft)
    # Inside pockets leave a deep perimeter, mounting web and longitudinal ribs.
    spans=[(.658,1.01),(1.042,1.38)] if s else [(-.533,-.391),(-.164,.164),(.391,.533)]
    for a,bx in spans:
        if s<0:a,bx=-bx,-a
        for lo,hi in [(9.054,9.531),(9.869,10.386)]:
            cut(o,box('pocket',a,bx,lo,hi,.88,.971,c=.026))
    if not s:
        # Dark inset channel bottoms with sloped, ivory entry bevels.
        o.data.materials.append(gap)
        for x in [-.274,.274]:
            slot=[level(rect(x-r,x+r,9.717-l,9.717+l,c),z)
                  for z,r,l,c in [(.95,.055,.344,.021),(.987,.055,.344,.021),
                                  (1,.068,.357,.027),(1.02,.068,.357,.027)]]
            cut(o,loft('slot',slot))
            for f in o.data.polygons:
                p=f.center
                if abs(p.x-x)<.057 and abs(p.y-9.717)<.347 and .949<p.z<.989:
                    f.material_index=o.data.materials.find(gap.name)
    else:
        # Narrow pressed reveal between the enamel colours.
        cut(o,box('reveal',s*1.413,s*1.421,8.92,10.48,.991,1.01))
        o.data.materials.append(ochre)
        o.data.materials.append(gap)
        bm=bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
            dist=1e-6,plane_co=(s*1.417,0,0),plane_no=(1,0,0))
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()
        for f in o.data.polygons:
            p=f.center
            if abs(p.x)>1.417:f.material_index=o.data.materials.find(ochre.name)
            if 1.4129<abs(p.x)<1.4211 and p.z>.990:f.material_index=o.data.materials.find(gap.name)
    mounting(o,[(u,z) for u in ([s*.89,s*1.328] if s else [-.45,.45]) for z in (9.61,9.79)])
    o.data.transform(rx)
    finish_edges(o,.0025)

def cap(s,h):
    # Edge strip steps over the relieved outboard sill.
    def loop(t,z,rise=0):
        a,bx=1.24+t*.45,1.80-t
        y=.45-t*.40
        c=.102-t*.42
        return [(s*x,v,z+k*rise) for x,v,k in [
            (a+.045,-y,0),(bx-c,-y,0),(bx,-y+c,0),(bx,-.286,0),
            (bx,-.219,1),(bx,.219,1),(bx,.286,0),(bx,y-c,0),
            (bx-c,y,0),(a+.045,y,0),(a,y-.045,0),(a,-y+.045,0)]]
    rings=[(.012,9.85,0),(0,9.862,0),(0,9.918,.061),
           (.007,9.925,.061),(.007,9.932,.061),(0,9.939,.061),
           (.072,10.368,0),(.097,10.40,0)]
    o=loft('PV-530-'+h,[loop(*r) for r in rings],rear,frame)
    identify(o,'PV-530-'+h,1,'armour',Z)
    o.data.materials.append(ochre)
    o.data.materials.append(gap)
    for i,f in enumerate(o.data.polygons):
        if i==0 or 2<=i<38:f.material_index=1
        elif 38<=i<62:f.material_index=2
    # Cut the raised sill through the flat return so its bottom stays planar.
    arch=[(-.31,9.80),(.31,9.80),(.286,9.85),(.219,9.911),(-.219,9.911),(-.286,9.85)]
    cut(o,loft('sill',[[(s*x,y,z) for y,z in arch] for x in (1.665,1.85)]))
    # Hollow underside with a transverse stiffener and two side walls.
    for a,bx in [(-.421,-.017),(.017,.421)]:
        cut(o,loft('core',[level([(s*u,v) for u,v in rect(x,X,y,Y,.035)],z)
            for x,X,y,Y,z in [(1.268,1.762,a,bx,9.81),
                              (1.307,1.684,max(a,-.395),min(bx,.395),10.30)]]))
    mounting(o,[(s*x,y) for x in (1.369,1.566) for y in (-.35,.35)],True)
    finish_edges(o,.002)

skirt(0,'')
for s,h in [(-1,'L'),(1,'R')]:
    skirt(s,h)
    cap(s,h)
for m in {o.data for o in rear.objects}:finish(m)
b.context.view_layer.objects.active=None
b.context.view_layer.update()
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(root/'hip-pv01.blend'))
