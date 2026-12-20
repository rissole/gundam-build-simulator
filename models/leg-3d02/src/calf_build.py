"""Build on the saved leg with LG-01 context appended in work/q5L/context.py."""
import bpy as b, bmesh, sys, csv, math
from mathutils import Vector as V, Matrix as M
from pathlib import Path
from math import sin,cos,pi
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parent/'kit/src'))
from finish import finish
D=b.data
parts_table=[r for r in csv.DictReader(open(root.parents[1]/'design/legs/leg-components-detailed.csv')) if r['subassembly']=='calf-armor']
C=D.collections.new('calf_armour')
b.context.scene.collection.children.link(C)
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
I,F,G,O,S,R='Ivory Frame Gap Ochre Steel Red'.split()
kit={}
with D.libraries.load(str(root.parent/'kit/kit.blend')) as (a,d):
 d.collections=[k+' M'+str(m) for m in (12,24,36) for k in ('Bolt','Washer')]
for c in d.collections:
 b.context.scene.collection.children.link(c)
 kit[c.name]=c
b.context.view_layer.update()
deps=b.context.evaluated_depsgraph_get()
def raw(v,f,mat=I):
 m=D.meshes.new('fold')
 m.from_pydata(v,[],f); m.materials.append(D.materials['K.'+mat])
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
 o=D.objects.new('fold',m);C.objects.link(o)
 return o

def bevel(o,w=.004,n=2):
 if w:
  mod=o.modifiers.new('Break edges','BEVEL')
  mod.width=w;mod.segments=n;mod.limit_method='ANGLE';mod.angle_limit=.26
 return o

def pack(obs,name):
 b.context.view_layer.update()
 vs=[];fs=[];mats=[];idx=[]
 for o in obs:
  m=o.evaluated_get(deps).data
  offset=len(vs)
  vs.extend(o.matrix_world@v.co for v in m.vertices)
  for p in m.polygons:
   fs.append(tuple(offset+i for i in p.vertices))
   mat=m.materials[p.material_index].original
   if mat not in mats:mats.append(mat)
   idx.append(mats.index(mat))
 m=D.meshes.new(name);m.from_pydata(vs,[],fs)
 for mat in mats:m.materials.append(mat)
 for p,k in zip(m.polygons,idx):p.material_index=k
 for o in obs:D.objects.remove(o,do_unlink=True)
 m.update()
 finish(m)
 return m

def part(pid,geo,pull,tag='',motion='shin',group=True,**extra):
 r=next(r for r in parts_table if r['part_id']==pid and tag in r['name'])
 i=1
 while D.objects.get(f'{pid}__{i:03}'):i+=1
 name=f'{pid}__{i:03}'
 m=pack(geo,name) if isinstance(geo,list) else geo
 o=D.objects.new(name,m);C.objects.link(o)
 for k,v in dict(instance_id=name,part_id=pid,part_name=r['name'],finish=r['finish'],category=r['category'],subassembly=r['subassembly'],armor=r['category']=='armor',provisional=r['status'].startswith('provisional'),motion_group=motion,merge_group='calf_armour_shell' if group else '',withdrawal=list(pull),**extra).items():o[k]=v
 return o

# Local plane axes are aligned with the drawing, depth is measured along n.
def basis(n):
 u=Y if abs(n.x)>.9 else X
 return u,(Y if abs(n.z)>.9 else (Z-n*n.z).normalized())
def loop(p,n,pts):
 u,v=basis(n)
 return [V(p)+u*a+v*h for a,h in pts]
def loft(rings,mat=I,closed=False):
 k=len(rings[0]);v=sum(rings,[]);l=len(v)
 f=[(j+i,j+(i+1)%k,(j+k+(i+1)%k)%l,(j+k+i)%l) for j in range(0,l if closed else l-k,k) for i in range(k)]
 if not closed:f+=[tuple(range(k)),tuple(range(l-k,l))]
 return raw(v,f,mat)
def octa(w,h,t):
 a=w/2;c=h/2
 return [(-a+t,-c),(a-t,-c),(a,-c+t),(a,c-t),(a-t,c),(-a+t,c),(-a,c-t),(-a,-c+t)]
def poly(p,n,points,a,h,mat=I,w=.003):
 return bevel(loft([loop(V(p)+n*d,n,points) for d in (a,h)],mat),w)
def rect(p,n,x,z,a,h,t=.01,mat=I,w=.003):
 return poly(p,n,octa(x,z,t),a,h,mat,w)
def circle(r,k):
 return [(r*cos(i*2*pi/k),r*sin(i*2*pi/k)) for i in range(k)]
def tube(p,n,r,a,h,mat=S,hole=0,w=.001,k=24):
 rings=[loop(V(p)+n*d,n,circle(rad,k)) for rad,d in ([(r,a),(r,h),(hole,h),(hole,a)] if hole else [(r,a),(r,h)])]
 return bevel(loft(rings,mat,bool(hole)),w)
def rim(p,n,x,z,t,a,h,band,mat=G,w=.002):
 return bevel(loft([loop(V(p)+n*d,n,octa(x-j*2,z-j*2,t-j*.55)) for j,d in ((0,a),(0,h),(band,h),(band,a))],mat,True),w)
def cut(o,tool):
 mod=o.modifiers.new('Pierce','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=tool
 b.context.view_layer.update()
 m=D.meshes.new_from_object(o.evaluated_get(deps))
 o.modifiers.clear();o.data=m
 D.objects.remove(tool,do_unlink=True)
def panel(grid,inside,mat=I):
 # Paired outside and inside grids for the formed wall
 ny,nx=len(grid),len(grid[0]);k=ny*nx
 v=[p for g in (grid,inside) for row in g for p in row]
 f=[]
 for j in range(ny-1):
  for i in range(nx-1):
   a=j*nx+i
   for q in (a,a+k):f.append((q,q+1,q+1+nx,q+nx))
 edge=list(range(nx))+list(range(2*nx-1,k,nx))+list(range(k-2,k-nx-1,-1))+list(range(k-2*nx,0,-nx))
 for a,h in zip(edge,edge[1:]+edge[:1]):f.append((a,h,h+k,a+k))
 return raw(v,f,mat)

cache={}
def hardware(owner,p,n,bolt,tag):
 size=int(bolt[2:4])
 for pid in ('W-'+str(size),bolt):
  if pid not in cache:
   obs=[]
   for src in kit[('Washer' if pid[0]=='W' else 'Bolt')+' M'+str(size)].objects:
    o=src.copy();o.data=src.data.copy();C.objects.link(o)
    if src.name.startswith('Plain shank'):
     length=int(bolt[-3:])*.001
     o.data=D.meshes.new('Shank')
     D.objects.remove(o,do_unlink=True)
     o=tube((0,0,src.location.z),Z,size*.000483,-length,0,S,w=.0004,k=12)
    else:
     for i in range(len(o.data.materials)):o.data.materials[i]=D.materials['K.Steel']
    obs.append(o)
   cache[pid]=pack(obs,pid)
  o=part(pid,cache[pid],n,tag,group=owner['part_id']!='LG-461',owner=owner.name,seat=list(p),axis=list(n))
  o.location=p;o.rotation_mode='QUATERNION';o.rotation_quaternion=Z.rotation_difference(n)
  if pid[0]=='S':o['captive']=True

def well(obs,skin,p,n,small=False):
 # Drawn cup with a flat annular seat and a turned dark bezel
 r=.046 if small else .062; hole=.014 if small else .020
 depth=.023 if small else .032
 cut(skin,tube(p,n,r-.005,-.14,.12,w=0,k=32))
 obs.extend([tube(p,n,r,-depth-.024,-depth,F,hole,.001,32),
             tube(p,n,r+.004,-depth-.01,.005,G,r-.010,.0015,32),
             tube(p,n,r+.009,-.006,.007,I,r+.002,.001,32)])
 return p-n*depth

def stud(obs,p,n,r=.032):
 obs.extend([tube(p,n,r,-.004,.003,G,w=.001),tube(p,n,.74*r,.002,.005,S,.28*r,.0008,12)])
def warning(obs,p,n,w=.36):
 for z,h in [(0,.032),(-.029,.009)]:
  for u,l in [(-.42,.13),(0,.68),(.42,.13)]:
   obs.append(rect(V(p)+X*(u*w)+Z*z,n,w*l,h,0,.0015,.001,R,.0003))
# z, flank, forward bevel, return, back seam, tip, fascia half-width
levels=[
 (1.650,.386,.336,.263,-.475,.461,.241),
 (2.050,.744,.670,.352,-.973,.566,.405),
 (2.120,.757,.682,.352,-1.048,.600,.411),
 (2.650,.925,.844,.352,-1.048,.600,.466),
 (2.700,.931,.850,.352,-1.048,.600,.472),
 (4.035,.931,.850,.352,-1.048,.600,.536),
 (4.380,.864,.795,.352,-1.048,.600,.492)]
def surface(z,i):
 for a,h in zip(levels,levels[1:]):
  if z<=h[0]:return a[i]+(h[i]-a[i])*(z-a[0])/(h[0]-a[0])

def decoration(obs,grid,offset,mat):
 obs.append(bevel(panel(grid,[[V(p)+offset for p in row] for row in grid],mat),.002))
# LG-01's exported pad is blank. Drill only the local stand-in at the specified datum.
beam=next(o for o in D.collections['calf_context'].objects if o.name.startswith('LG-100.'))
beam.data=beam.data.copy()
# The imported beam is a set of overlapping solids. Pierce its pad plates individually.
bm=bmesh.new();bm.from_mesh(beam.data)
for low in (-.800,-.795):
 seed=next(f for f in bm.faces if abs(f.calc_center_median().x-low)<.00001 and abs(f.calc_center_median().y)<.01 and abs(f.calc_center_median().z-2.8)<.01)
 faces=set();stack=[seed]
 while stack:
  face=stack.pop()
  if face in faces:continue
  faces.add(face);stack.extend(g for e in face.edges for g in e.link_faces)
 vs=list({v for f in faces for v in f.verts})
 piece=raw([v.co.copy() for v in vs],[[vs.index(v) for v in f.verts] for f in faces])
 idx=seed.material_index
 bmesh.ops.delete(bm,geom=vs,context='VERTS')
 cut(piece,tube((-.800,0,2.8),X,.050,-.024,.065,G,w=0,k=48))
 for f in piece.data.polygons:f.material_index=idx
 bm.from_mesh(piece.data);D.objects.remove(piece,do_unlink=True)
bm.to_mesh(beam.data);bm.free();beam.data.update()
beam['local_pad_bore_m']=.100
# The saddle's shoulders rise ahead of the guard sweep.
def front(d):
 grid=[]
 for z,x,a,y,bk,f,w in levels:
  top=z==4.380
  h=4.36 if top else z
  q=4.60 if top else z
  half=[(min(w*.72,.280),f-d,h),(w-.009*d/.032,f-d,q),
        (a-.012-d,y+.014,q)]
  grid.append([(-u,v,t) for u,v,t in half[::-1]]+half)
 return grid
skin=panel(front(0),front(.032));obs=[skin];seats=[]
for s in (-1,1):
 for z,x in [(2.245,.322),(4.205,.416)]:
  seats.append(well(obs,skin,V((x*s,.60,z)),Y))
 # folded edge, inboard reinforcement and corner flash
 edge=[[(s*(a-.045),y+.017,z if z<4.38 else 4.58),(s*(a-.100),y+.017,z if z<4.38 else 4.58)] for z,x,a,y,bk,f,w in levels]
 decoration(obs,edge,-Y*.012,F)
 obs.append(rect((s*.21,.568,3.28),Y,.040,1.91,-.043,.002,.012,F))
 stripe=[]
 for z in (2.19,2.65,2.70,4.035,4.31):
  l=surface(z,6);a=surface(z,2)-.012
  stripe.append([(s*(l+(a-l)*k),.603-.234*k,z) for k in (.65,.97)])
 decoration(obs,stripe,-Y*.010,O)
 # Black recoil strip canted along the forward arris
 def bumper(z,t,h):
  l=surface(z,6);a=surface(z,2)-.012
  return (s*(l+(a-l)*t+.59*h),.600-.234*t+.81*h,z)
 for start,end,w,depth,mat in [(2.724,3.854,.226,.041,G),(2.753,3.825,.187,.059,F)]:
  obs.append(bevel(loft([[bumper(z,t,h) for t,h in ((.45-w,-.009),(.45+w,-.009),(.45+w,depth),(.45-w,depth))] for z in (start,end)],mat),.012,3))
 for z in (2.811,3.765):
  stud(obs,V(bumper(z,.45,.060)),V((s*.59,.81,0)).normalized(),.015)
obs.append(rect((0,.6,2.254),Y,.495,.202,-.008,.011,.042,G))
obs.append(rect((0,.6,2.254),Y,.479,.185,.006,.018,.037,I))
warning(obs,V((0,.618,2.285)),Y)
obs.append(rect((0,.6,2.205),Y,.365,.016,.018,.020,.005,F,.0005))
bevel(skin,.006)
frontpart=part('LG-400',obs,Y)
for p in seats:hardware(frontpart,p,Y,'S-36140','calf plates')

def side(s,d):
 grid=[]
 for z,x,a,y,bk,f,w in levels:
  top=z==4.380
  grid.append([(s*(u-d),v,t) for u,v,t in [
   (x,bk,4.335 if top else z),(x,.182 if not top else .180,z),
   (a,.237,4.428 if top else z),(a,y,4.600 if top else z)]])
 return grid
for s in (-1,1):
 n=X*s
 skin=panel(side(s,0),side(s,.032));obs=[skin];seats=[]
 hp=V((s*.931,-.604,3.437))
 cut(skin,rect(hp,n,.616,1.086,-.14,.14,.060,w=0))
 obs.append(rim(hp,n,.660,1.130,.073,-.060,-.045,.050,G))
 obs.append(rim(hp,n,.666,1.136,.076,-.046,.004,.027,G))
 obs.append(rim(hp,n,.693,1.163,.084,-.006,.008,.014,I))
 if s<0:
  wp=V((-.931,0,2.800))
  cut(skin,rect(wp,n,.338,.296,-.14,.14,.020,w=0))
  obs.extend([rim(wp,n,.371,.330,.028,-.099,.008,.020,G),
              rim(wp,n,.401,.36,.042,-.017,.016,.018,F),
              rim(wp,n,.405,.365,.043,.009,.020,.009,O)])
  for y in (-.175,.175):
   for z in (2.64,2.96):stud(obs,V((-.947,y,z)),n,.011)
 for z in (2.427,4.166):
  for y in (-.81,.035):
   p=V((s*surface(z,1),y,z))
   seats.append(well(obs,skin,p,n))
 # narrow forward and aft folds, longitudinal inner stiffeners
 for pos in (3,4):
  rows=[]
  for z,x,a,y,bk,f,w in levels:
   u=(a if pos==3 else x)-.024
   v=y-.012 if pos==3 else bk+.012
   rows.append([(s*u,v,z),(s*(u-.054),v,z)])
  decoration(obs,rows,Y*(.010 if pos==3 else -.010),F)
 for y in (-.52,-.27):
  for lo,hi in [(2.16,2.82),(4.036,4.285)]:
   rows=[[(s*(surface(z,1)-.027),j,z) for j in (y-.014,y+.014)] for z in [lo]+[z for z,*_ in levels if lo<z<hi]+[hi]]
   decoration(obs,rows,-n*.038,F)
 # The upper return stands outside the swept guard.
 rows=[]
 for y,h in [(-1.046,4.461),(-.670,4.548),(-.387,4.591),(.102,4.599),(.180,4.530)]:
  rows.append([(s*.872,y,4.319),(s*.859,y,h)])
 decoration(obs,rows,-n*.025,I)
 for y,z in [(-.911,4.375),(.04,4.496)]:stud(obs,V((s*.866,y,z)),n,.019)
 # Close the rear seam below the engine corridor
 rows=[]
 for z,x,a,y,bk,f,w in levels[:3]:
  rows.append([(s*(x-.103),bk+j,z) for j in (-.054,.02)])
 decoration(obs,rows,-n*.013,F)
 # amber heel gusset
 rows=[]
 for z,t in ((1.844,.042),(2.05,.112),(2.12,.127),(2.65,.185),(2.70,.19),(2.80,.201)):
  x=surface(z,1)
  rows.append([(s*(x+.003),-.148-j,z) for j in (0,t)])
 decoration(obs,rows,-n*.009,O)
 # drilled pads on the inset face
 for z in (3.075,3.900):
  p=V((s*.850,.293,z))
  cut(skin,tube(p,n,.014,-.10,.08,w=0))
  obs.append(tube(p,n,.046,-.065,0,F,.014))
 # hinge posts with clearance through the pin bore
 pivot=V((s*.970,-.955,0))
 for z in (2.997,3.865):
  obs.append(tube(pivot,Z,.032,z,z+.117,F,.014,.002))
  obs.append(rect((s*.931,-.955,z+.0585),n,.057,.110,-.012,.019,.010,F))
 # keeper tab is trapped under the M12 washer
 kp=pivot-Y*.062+Z*4.014
 obs.append(tube(kp,Z,.020,-.064,-.026,F,.007))
 obs.append(rect((s*.931,-1.017,3.964),n,.044,.042,-.008,.029,.005,F))
 bevel(skin,.004)
 owner=part('LG-410-L' if s<0 else 'LG-415-L',obs,n)
 for p in seats:hardware(owner,p,n,'S-36140','calf plates')
 # through-pin with keyed head
 if s<0:
  cap=rect((0,-.030,4),Z,.043,.098,-.012,.014,.012,S,.001)
  cut(cap,tube((0,-.062,4),Z,.007,-.04,.04,w=0))
  pinmesh=pack([tube((0,0,0),Z,.012,2.978,3.993,S,w=.001),cap],'LG-461')
 pin=part('LG-461',pinmesh,Z,group=False,hinge_axis=list(Z),hinge_origin=list(pivot+Z*2.978))
 pin.location=pivot
 hardware(pin,kp,Z,'H-12030','hatch hinge')
 # separate service leaf with recessed latch and hinge webs
 obs=[rect(hp,n,.592,1.061,-.026,.012,.056,I,.008),
      rect(hp,n,.550,1.016,-.033,-.025,.053,F)]
 for z in (3.125,3.737):
  obs.append(tube(pivot,Z,.031,z,z+.117,S,.014,.002))
  obs.append(rect((s*.949,-.905,z+.0585),n,.090,.100,-.006,.006,.012,I))
 for y in (-.837,-.372):
  for z in (2.976,3.898):stud(obs,V((s*.943,y,z)),n,.035)
 lp=V((s*.943,-.376,3.41))
 obs.extend([rect(lp,n,.085,.212,-.003,.005,.019,G),
             rect(lp,n,.052,.150,.003,.018,.014,F),
             rect(lp+Z*.051,n,.048,.025,.017,.020,.004,R,.0005)])
 part('LG-460-A' if s<0 else 'LG-460-B',obs,n,motion='hatch_outer' if s<0 else 'hatch_inner',group=False,hinge_axis=list(Z),hinge_origin=list(pivot+Z*2.978))
 # same casting on both sides, rotated about Z
 if s<0:
  obs=[]
  for z in (3.075,3.900):
   p=V((0,0,z))
   block=rect(p,X,.102,.124,.002,.057,.020,O,.006)
   cut(block,tube(p,X,.014,-.03,.09,w=0))
   obs.extend([block,tube(p,X,.048,0,.003,G,.014)])
   sign=1 if z<3.5 else -1
   obs.append(bevel(loft([loop(p+Z*(j*sign)+X*u,Z,octa(w,h,t)) for j,u,w,h,t in [(.032,.035,.048,.092,.012),(.084,.096,.106,.088,.014),(.124,.119,.064,.078,.012)]],O),.005))
  obs.append(rect((.119,0,3.4875),Z,.064,.078,-.302,.302,.015,O,.005))
  for z in (3.212,3.763):obs.append(rect((.119,0,z),Z,.067,.081,-.008,.008,.014,F,.001))
  railmesh=pack(obs,'LG-470')
 rail=part('LG-470',railmesh,n)
 rail.location=(s*.85,.293,0);rail.rotation_euler.z=pi if s<0 else 0
 for z in (3.075,3.90):hardware(rail,V((s*.907,.293,z)),n,'H-24070','grab rails')
# Shroud is removable along Y. The aperture tunnels follow the exhaust axes.
back=[(1.650,.386,-.490,.224,-.690),(2.050,.744,-.988,.512,-1.414),
      (2.120,.757,-1.063,.565,-1.582),(2.650,.925,-1.063,.565,-1.582),
      (2.700,.931,-1.063,.565,-1.582),(4.035,.931,-1.063,.565,-1.582),
      (4.335,.864,-1.063,.565,-1.582),(4.481,.706,-1.139,.492,-1.545)]
def rear(d):
 grid=[]
 for z,x,y,w,f in back:
  a=[(w-d*.54,f+d,z),(.63*w+.37*x-d*.84,.82*f+.18*y+d*.52,z),(x-d,y,z)]
  grid.append([(-u,v,h) for u,v,h in a[::-1]]+a)
 return grid
skin=panel(rear(0),rear(.032));obs=[skin];seats=[]
n=V((0,-.978,-.208)).normalized()
for z in (2.730,3.880):
 p=V((0,-1.55,z))+n*(.019 if z<3 else .075)
 cut(skin,tube(p,n,.473,-.40,.32,w=0,k=64))
 obs.extend([tube(p,n,.484,-.19,.012,F,.462,.004,64),
             tube(p,n,.509,-.121,.002,I,.482,.005,64),
             tube(p,n,.471,-.196,.018,G,.461,.002,64)])
for s in (-1,1):
 for z in (2.296,4.232):
  seats.append(well(obs,skin,V((s*.473,-1.582,z)),-Y))
 for z in (2.62,3.872):
  obs.append(rect((s*.665,-1.302,z),Y,.056,.178,-.101,.18,.018,F))
  obs.append(rect((s*.627,-1.302,z-.071),Y,.072,.039,-.095,.18,.008,S))
 grid=[]
 for z,x,y,w,f in back[1:-1]:
  a=.63*w+.37*x;v=.82*f+.18*y
  grid.append([(s*(a+(x-a)*t)+s*.005,v+(y-v)*t-.004,z) for t in (.54,.96)])
 decoration(obs,grid,V((-s*.012,.006,0)),O)
 # Backing strip slides beneath the aft shell fold.
 grid=[[(s*(x-.135),y-.032,z),(s*(x-.135),y+.053,z)] for z,x,y,w,f in back[1:-1]]
 decoration(obs,grid,-s*X*.014,F)
 # Y-facing returns at the shroud joint
 grid=[[(s*(x-t),y,z) for t in (.013,.085)] for z,x,y,w,f in back]
 decoration(obs,grid,-Y*.018,F)
# rectangular socket behind the bridge
obs.append(rect((0,-1.596,3.284),-Y,.663,.138,-.029,.098,.026,F))
# Folded shoulders over the engine cradle. Keep outboard of the open drive well.
for s in (-1,1):
 rows=[[(s*.841,-1.067,4.327),(s*.690,-1.152,4.476),(s*.486,-1.542,4.476)],
       [(s*.823,-1.068,4.412),(s*.638,-1.120,4.511),(s*.450,-1.530,4.535)],
       [(s*.595,-1.068,4.521),(s*.523,-1.120,4.533),(s*.412,-1.530,4.548)]]
 decoration(obs,rows,-Z*.027,I)
 # Soft shadow return outboard of the swept knee drive.
 rows=[[(s*.780,y,4.325),(s*.782,y,h)] for y,h in [(-1.125,4.41),(-1.07,4.435),(-.870,4.47)]]
 decoration(obs,rows,-s*X*.021,F)
# cap above the upper cradle, stopping short of the knee well
obs.append(rect((0,-1.207,4.529),Z,.862,.762,0,.032,.091,F,.005))
obs.append(rect((0,-1.491,4.481),Z,.925,.118,-.027,.078,.025,I,.008))
warning(obs,V((0,-1.550,4.523)),-Y,.347)
# doghouse under the bridge
bp=V((0,-1.763,3.285))
bridge=rect(bp,-Y,.900,.220,-.052,0,.036,I,.007)
bo=[bridge,rect(bp,-Y,.929,.244,-.068,-.051,.030,G)]
bs=[]
for s in (-1,1):
 for t in (-1,1):
  p=bp+X*(s*.365)+Z*(t*.055)
  bs.append(well(bo,bridge,p,-Y,True))
  cut(bo[1],tube(p,-Y,.018,-.14,.02,w=0))
  cut(skin,tube(p,-Y,.018,-.14,.02,w=0))
  obs.append(tube(p,-Y,.036,-.212,-.068,F,.014))
bevel(skin,.005)
shroud=part('LG-420',obs,-Y)
for p in seats:hardware(shroud,p,-Y,'S-36140','calf plates')
bridgepart=part('LG-430',bo,-Y)
for p in bs:hardware(bridgepart,p,-Y,'S-24090','bridge panel')
for c in kit.values():D.collections.remove(c)
for mat in list(D.materials):
 if mat.name.startswith('K.') and mat.name.endswith('.001'):mat.user_remap(D.materials[mat.name[:-4]]);D.materials.remove(mat)
D.collections['Clearance | LG-01 calf'].hide_viewport=True
b.context.view_layer.update()
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(root/'leg-3d02.blend'))
