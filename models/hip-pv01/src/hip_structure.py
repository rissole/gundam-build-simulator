"""Add frame and keel to the armoured PV-01, in robot metres."""
from pathlib import Path
import bpy as b, bmesh,sys,math,csv
from mathutils import Vector as V, Matrix as M
from math import pi,sin,cos
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parent/'kit/src'))
from finish import finish
D=b.data; sc=b.context.scene; C=b.context
rows={r['part_id']:r for r in csv.DictReader(open(root.parents[1]/'design/torso/hip-components.csv'))}
for o in list(D.objects):
 if o.name.startswith(('ctx_PV-100','ctx_PV-101','ctx_PV-103','ctx_PV-104_','ctx_PV-105','ctx_standoff_','ctx_so_')):D.objects.remove(o,do_unlink=True)
if 'hip_structure' in D.collections:
 for o in list(D.collections['checks'].objects):D.objects.remove(o,do_unlink=True)
 for o in list(D.collections['hip_structure'].all_objects): D.objects.remove(o,do_unlink=True)
 for n in ['hip_frame','hip_keel','hip_structure','checks']:
  if n in D.collections:D.collections.remove(D.collections[n])
 b.ops.outliner.orphans_purge(do_recursive=True)
def coll(name,parent):
 c=D.collections.new(name);parent.children.link(c);return c
allparts=coll('hip_structure',sc.collection); frame=coll('hip_frame',allparts); keel=coll('hip_keel',allparts)
checks=coll('checks',sc.collection)
Z=V((0,0,1));Y=V((0,1,0));X=V((1,0,0))
F='Frame';S='Steel';G='Gap';O='Ochre';B='Bronze';R='Rubber'
def obj(me,col=frame):
 o=D.objects.new('cast',me);col.objects.link(o);return o
def shape(v,f,m=F):
 a=D.meshes.new('casting');a.from_pydata(v,[],f);a.materials.append(D.materials['K.'+m])
 bm=bmesh.new();bm.from_mesh(a);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(a);bm.free()
 return obj(a)
def sweep(rings,m=F,closed=False):
 v=sum(rings,[]);n=len(rings[0]);k=len(v)
 f=[(i*n+j,i*n+(j+1)%n,((i+1)*n+(j+1)%n)%k,((i+1)*n+j)%k) for i in range(len(rings)-int(not closed)) for j in range(n)]
 if not closed:f+=[tuple(range(n)),tuple(range(k-n,k))]
 return shape(v,f,m)
def prism(p,a,h,m=F,axis='Z'):
 return sweep([[{'Z':(x,y,z),'Y':(x,z,y),'X':(z,x,y)}[axis] for x,y in p] for z in (a,h)],m)
def rect(x,u,y,v,c=0):
 x,u=sorted((x,u));y,v=sorted((y,v))
 if not c:return [(x,y),(u,y),(u,v),(x,v)]
 return [(x+c,y),(u-c,y),(u,y+c),(u,v-c),(u-c,v),(x+c,v),(x,v-c),(x,y+c)]
def box(x,u,y,v,z,w,c=0,m=F):return prism(rect(x,u,y,v,c),z,w,m)
def lathe(x,y,prof,m=F,n=24,axis='Z',ring=False):
 def circ(r,z):
  return [(x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n),z) for i in range(n)]
 a=sweep([circ(*p) for p in prof],m,ring)
 if axis=='Y':a.data.transform(M(((1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1))));a.data.flip_normals()
 if axis=='X':a.data.transform(M(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1))))
 return a
def cyl(x,y,a,h,r,m=F,n=16,axis='Z',bore=0):
 return lathe(x,y,[(r,a),(r,h)]+([(bore,h),(bore,a)] if bore else []),m,n,axis,bool(bore))
def active(o):
 C.view_layer.objects.active=o;o.select_set(True)
def apply(o,t,**args):
 mod=o.modifiers.new(t,t)
 for k,v in args.items():setattr(mod,k,v)
 active(o);b.ops.object.modifier_apply(modifier=mod.name);o.select_set(False)
 return o
def cut(o,*tools):
 for tool in tools:
  apply(o,'BOOLEAN',operation='DIFFERENCE',solver='MANIFOLD',object=tool)
  D.objects.remove(tool,do_unlink=True)
  assert len(o.data.vertices)
 return o
def edge(o,r=.003,seg=2):
 apply(o,'BEVEL',width=r,segments=seg,limit_method='ANGLE',angle_limit=.69,use_clamp_overlap=True,harden_normals=True)
 return o
def join(lst):
 b.ops.object.select_all(action='DESELECT')
 for o in lst:o.select_set(True)
 o=lst[0];active(o)
 if len(lst)>1:b.ops.object.join()
 o.select_set(False)
 return o
def part(lst,pid,i=1,tag='frame',d=Z,owner=None,seat=None):
 o=join(lst);row=rows[pid];o.name=f'{pid}__{i:03}'
 if tag=='keel':
  frame.objects.unlink(o);keel.objects.link(o)
 for k,v in dict(instance_id=o.name,part_id=pid,part_name=row['name'],finish=row['finish'],armor=False,category=row['category'],subassembly=row['subassembly'],motion_group='pelvis',merge_group=tag,render_frame='hip_keel' if tag=='keel' else 'pelvis',withdrawal=list(d),provisional=row['status'].startswith('provisional')).items():o[k]=v
 if owner:o['owner']=owner.name;o['axis']=list(Z);o['seat']=list(seat);o.location=seat
 else:
  o.data.name=pid
  if o.data.users==1:apply(o,'WEIGHTED_NORMAL',keep_sharp=True,weight=65)
 return o
# Keep the original kit profiles and bearing heights. Shorten only the plain shanks.
hardware={}
with D.libraries.load(str(root.parent/'kit/kit.blend')) as (a,d):
 d.collections=[f'{t} M{k}' for t in ('Bolt','Washer') for k in [24,36]]
for c in d.collections:
 k=int(c.name[-2:]);ls=[]
 for src in c.objects:
  o=obj(src.data.copy());o.data.transform(src.matrix_basis)
  for j,m in enumerate(o.data.materials):o.data.materials[j]=D.materials[m.name[:m.name.rfind('.')]]
  if src.name.startswith('Plain'):
   for v in o.data.vertices:
    if v.co.z<-.05:v.co.z+=.01 if k==24 else .02
  ls.append(o)
 o=join(ls);o.data.name=c.name+' frame';hardware[c.name]=o.data;D.objects.remove(o,do_unlink=True);D.collections.remove(c)
def fast(owner,k,i,x,y,z):
 for typ,pid in [('Bolt','PV-H36120' if k==36 else 'PV-H24080'),('Washer',f'W-{k}')]:
  part([obj(hardware[f'{typ} M{k}'])],pid,i,owner['merge_group'],Z,owner,(x,y,z))
def holes(o,pts,a,h,r=.020):
 for x,y in pts:cut(o,cyl(x,y,a,h,r,n=12))
 return o
def badge(x,y,z,w=.06,m=O):
 return edge(box(x-w/2,x+w/2,y-.001,y+.001,z-.009,z+.009,0,m),.0007,1)
def plug(x,z,y,side=1,r=.019):
 return [cyl(x,z,y,y+side*.002,r,G,20,'Y'),edge(cyl(x,z,y+side*.002,y+side*.006,r*.69,S,6,'Y'),.001,1)]
sides=(-1,1)
saddle=[(s*x,y) for s in sides for x in (.068,.185) for y in (-.72,-.59)]
base=[(s*.477,y) for s in sides for y in (-.70,-.61)]
upper=[(s*x,.205) for s in sides for x in (.375,.465)]
drawer=[(s*.153,y) for s in sides for y in (-.316,.137)]
plate=[(s*x,y) for s in sides for x,y in [(.082,-.47),(.195,-.47),(.211,-.238),(.211,-.046),(.192,.22),(.080,.22)]]
eye=[(x,y) for x in (-.123,.123) for y in (-.026,.026)]
beam=box(-1.80,1.80,-.80,-.50,9.57,9.83,.019)
holes(beam,saddle,9.748,9.86);holes(beam,base,9.72,9.85)
ls=[beam]
for s in sides:
 # Lower the pocket's rear lip beneath the lifting-hook envelope.
 cut(beam,box(s*.866,s*1.334,-.755,-.45,9.74,9.9),box(s*.965,s*1.326,-.83,-.748,9.782,9.88),
     box(s*.425,s*.529,-.751,-.505,9.80,9.88))
 holes(beam,[(s*x,-.6) for x in (.95,1.25)],9.577,9.76)
 holes(beam,[(s*1.15+x,-.70+y) for x,y in eye],9.679,9.75,.014)
 # Machined wear lands in rebates.
 for y in (-.55,-.75):
  cut(beam,box(s*.626,s*.814,y-.083,y+.083,9.815,9.87))
  ls.append(edge(box(s*.63,s*.81,y-.08,y+.08,9.815,9.83,.009,S),.002))
 cut(beam,box(s*.527,s*.773,-.783,-.517,9.54,9.582))
 ls.append(edge(box(s*.53,s*.77,-.78,-.52,9.57,9.582,.012,S),.002))
 # Horn nose, shoe, two hold-downs.
 ls.append(edge(box(s*1.35,s*1.80,-.509,-.47,9.57,9.83,.014),.009))
 cut(beam,box(s*1.655,s*1.84,-.82,-.49,9.54,9.585))
 ls.append(edge(box(s*1.66,s*1.8,-.8,-.5,9.57,9.585,.017,S),.003))
 for y,v in [(-.8,-.731),(-.66,-.578)]:
  cut(beam,box(s*1.693,s*1.82,y-.005,v+.005,9.813,9.85))
  ls.append(edge(box(s*1.70,s*1.80,y,v,9.813,9.83,.012,S),.003))
 for x in (1.385,1.618):
  ls.append(edge(box(s*x,s*(x+.014),-.792,-.512,9.829,9.831,.005,O),.0006,1))
 ls.extend(plug(s*1.56,9.70,-.47,1,.037))
 for z in (9.62,9.78):ls.append(edge(box(s*1.385,s*1.715,-.47,-.466,z-.008,z+.008,.003,G),.001,1))
 for x,foot in [(.52,.465),(.68,.875),(1.35,1.49)]:
  for z,t in [(9.1,9.62),(10.3,9.78)]:
   a=V((s*foot,t));p=V((s*x,z));u=(p-a).normalized();l=V((-u.y,u.x))*.04
   arm=prism([tuple(q) for q in [a+l,a-l,p-u*.031-l,p-u*.031+l]],-.886,-.844,F,'Y')
   ls.extend([edge(arm,.005),edge(cyl(s*foot,t,-.888,-.80,.046,F,24,'Y'),.003),edge(cyl(s*x,z,-.90,-.84,.053,F,24,'Y',.014),.002)])
   ls.append(edge(cyl(s*foot,t,-.8898,-.881,.031,G,24,'Y'),.001))
   ls.append(edge(cyl(s*foot,t,-.8899,-.886,.019,S,6,'Y'),.001))
edge(beam,.0025,1)
for s in sides:
 ls.extend(plug(s*.326,9.7,-.5,1,.026))
 ls.append(badge(s*.24,-.5,9.70,.05))
part(ls,'PV-100')
# Pedestal. The bridge wings receive the top ends of the raking struts.
shell=box(-.24,.24,-.5,.25,9.75,10.35,.018)
cut(shell,box(-.26,.26,-.53,-.497,9.7,9.84))
cut(shell,box(-.183,.183,-.44,.191,9.80,10.42,.022))
holes(shell,drawer,9.72,9.82,.014)
flange=holes(box(-.24,.24,-.789,-.48,9.83,9.894,.022),saddle,9.82,9.91)
ls=[shell,edge(flange,.005)]
for s in sides:
 wing=holes(box(s*.23,s*.52,.062,.25,10.194,10.275,.018),upper,10.182,10.31)
 ls.append(edge(wing,.005))
 ls.append(edge(prism([(s*.23,10.01),(s*.43,10.194),(s*.23,10.204)],.115,.16,F,'Y'),.007))
 for z in [9.822,10.285]:
  ls.extend(plug(s*.175,z,.25,1,.024))
  ls.extend(plug(s*.17,max(9.94,z),-.50,-1,.021))
 for y in (-.38,.115):
  ls.append(edge(box(s*.237,s*.256,y-.031,y+.031,9.80,10.335,.008),.004))
 ls.append(edge(cyl(s*.22,10.2,.25,.860,.048,F,32,'Y',.014),.002))
 for y in [.254,.805]:
  ls.append(edge(cyl(s*.22,10.2,y,y+.036,.055,S,24,'Y',.046),.003))
 ls.append(edge(cyl(s*.22,10.2,.788,.798,.049,G,24,'Y',.046),.001))
# Drill the rim and its inward flanges together.
for x,y in plate:
 cut(shell,cyl(x,y,10.291,10.37,.014,n=12))
for a in ls:
 if a==shell or min(v.co.z for v in a.data.vertices)<10.30:continue
 holes(a,plate,10.29,10.38,.014)
edge(shell,.003,1)
cut(shell,cyl(0,0,9.732,9.825,.076))
ls.extend([edge(cyl(0,0,9.75,10.41,.072,F,36,'Z',.044),.003),
 edge(cyl(0,0,10.354,10.41,.089,S,36,'Z',.066),.003),
 edge(cyl(0,0,9.797,9.845,.094,B,24,'Z',.065),.003),
 edge(cyl(0,0,9.75,9.78,.045,B,24,'Z',.025),.002)])
ls.extend([edge(prism(rect(-.144,.144,9.875,10.271,.028),.249,.255,G,'Y'),.002),
 edge(prism(rect(-.137,.137,9.882,10.264,.024),.255,.266,F,'Y'),.004),
 badge(0,.266,9.932,.105,'Red')])
ped=part(ls,'PV-101')
for i,(x,y) in enumerate(saddle,1):fast(ped,36,i,x,y,9.894)
for i,(x,y) in enumerate(drawer,17):fast(ped,24,i,x,y,9.80)
for j,s in enumerate(sides):
 low=holes(box(s*.43,s*.524,-.74,-.518,9.80,9.863,.009),base,9.78,9.89)
 high=holes(box(s*.33,s*.51,.069,.25,10.275,10.35,.012),upper,10.25,10.37)
 for x,y in upper:cut(high,cyl(x,y,10.316,10.37,.039,n=20))
 ls=[edge(low,.003),edge(high,.004)]
 def rake(a,h,m=F):
  # The neck clears the rig jaw and widens above it.
  return sweep([[(s*(x+w*t),y,z) for t,z in [(-1,z0),(1,z0),(1,z1),(-1,z1)]] for x,w,y,z0,z1 in [
   (.477,.047,-.565,9.854+a,9.878+h),(.477,.047,-.44,9.905+a,9.96+h),
   (.493,.079,-.375,9.946+a,10.005+h),(.42,.081,.045,10.204+a,10.312+h),(.42,.081,.061,10.286+a,10.315+h),(.42,.081,.128,10.288+a,10.325+h)]],m)
 ls.append(edge(rake(-.008,.016),.006))
 # Machined rails and witness stripe on the inclined web.
 for t in sides:
  ls.append(edge(sweep([[(s*(x+t*.062+w),y,z+h) for w,h in [(-.009,0),(.009,0),(.009,.012),(-.009,.012)]] for x,y,z in [(.493,-.375,10.017),(.42,.045,10.324)]]),.002))
 ls.append(edge(sweep([[(s*(.455+w),y,z+h) for w,h in [(-.069,0),(.069,0),(.069,.003),(-.069,.003)]] for y,z in [(-.16,10.177),(-.142,10.1901)]] ,O),.0008,1))
 brace=part(ls,'PV-102-'+('L' if s<0 else 'R'))
 for i,(x,y) in enumerate(base[2*j:2*j+2]+upper[2*j:2*j+2],9+4*j):fast(brace,36,i,x,y,9.863 if y<0 else 10.316)
# Recessed heads sit below the bearing plane.
deck=box(-.73,.73,-.73,.73,10.35,10.41,.218)
cut(deck,cyl(0,0,10.30,10.44,.093,n=40))
for x,y in plate:cut(deck,lathe(x,y,[(.014,10.34),(.014,10.381),(.027,10.381),(.027,10.405),(.032,10.41),(.032,10.43)],n=20))
# Turned seat with a recessed registration line and a narrow machined rim.
def track(ri,ro,z,h,m):
 return lathe(0,0,[(ri,z),(ro,z),(ro,h),(ri,h)],m,96,'Z',True)
cut(deck,track(.631,.678,10.404,10.43,F))
ls=[edge(deck,.002,1),track(.632,.677,10.404,10.405,G),edge(track(.639,.674,10.405,10.410,S),.001)]
for a in range(0,360,45):
 mark=box(-.009,.009,.683,.717,10.409,10.41,.003,O)
 mark.data.transform(M.Rotation(a*pi/180,4,'Z'))
 # Locate flush witness paint in its pocket.
 tool=obj(mark.data.copy());tool.data.transform(M.Translation((0,0,.0005)));cut(deck,tool)
 ls.append(mark)
for s in sides:

 ls.append(badge(0,s*.73,10.38,.045))
p=part(ls,'PV-103',tag='waist-base')
for i,(x,y) in enumerate(plate,21):fast(p,24,i,x,y,10.381)
# A common forged lifting eye, with low inboard and outboard flanges.
for j,(s,t) in enumerate([(s,t) for s in sides for t in sides]):
 x=s*1.15;y=t*.70
 if not j:
  sole=holes(box(-.156,.156,-.054,.054,9.76,9.788,.013),eye,9.74,9.80,.014)
  for u,v in eye:cut(sole,cyl(u,v,9.768,9.80,.024,n=20))
  ear=prism([(-.089,9.78),(.089,9.78),(.089,9.832)]+[(.095*cos(i*pi/20),9.95+.095*sin(i*pi/20)) for i in range(21)]+[(-.089,9.832)],-.018,.018,F,'Y')
  cut(ear,cyl(0,9.95,-.04,.04,.050,F,36,'Y'))
  ls=[edge(sole,.0014,1),edge(ear,.005)]
  for a in sides:
   ls.extend([badge(0,a*.018,9.85,.052),edge(cyl(0,9.95,a*.017,a*.019,.069,S,36,'Y',.05),.0007,1),
    edge(prism([(0,9.78),(a*.053,9.78),(a*.053,9.798),(a*.017,9.83),(0,9.83)],-.085,.085,F,'X'),.004)])
  lug=part(ls,'PV-104');common=lug.data
 else:lug=part([obj(common)],'PV-104',j+1)
 lug.location=(x,y,0)
 for i,(u,v) in enumerate(eye,1+j*4):fast(lug,24,i,x+u,y+v,9.768)
# Keel drawer with folded returns, captive threaded pylons and skid shoes.
tray=box(-.32,.32,-.40,.80,8.975,9.75,.064)
cut(tray,box(-.276,.276,-.356,.753,9.026,9.79,.047))
# Recess the two service panels into the casting, inside the guard throat.
ls=[tray]
for s in sides:
 cut(tray,prism(rect(-.294,.688,9.061,9.673,.070),s*.301,s*.35,F,'X'))
 ls.append(prism(rect(-.289,.683,9.066,9.668,.068),s*.301,s*.305,G,'X'))
 ls.append(edge(prism(rect(-.281,.675,9.074,9.66,.064),s*.305,s*.314,F,'X'),.004))
 for y in (-.213,.607):
  for z in (9.139,9.595):
   ls.append(cyl(y,z,s*.314,s*.316,.026,G,20,'X'))
   ls.append(edge(cyl(y,z,s*.316,s*.32,.016,S,6,'X'),.001))
 for y in (-.117,.475):
  ls.append(edge(prism([ (y-.019,9.12),(y+.019,9.12),(y+.094,9.61),(y+.056,9.61)],s*.313,s*.32,F,'X'),.0025))
 for j in range(5):
  y=.061+j*.068
  ls.append(edge(prism([(y,9.38),(y+.029,9.38),(y+.057,9.56),(y+.028,9.56)],s*.314,s*.316,G,'X'),.0008,1))
  ls.append(edge(prism([(y+.007,9.388),(y+.031,9.388),(y+.056,9.553),(y+.033,9.553)],s*.315,s*.32,F,'X'),.0015))
 ls.append(edge(prism(rect(.123,.291,9.180,9.202,.005),s*.314,s*.315,O,'X'),.0004,1))
edge(tray,.006)
for x,y in drawer:
 ls.append(edge(cut(box(x-.05,x+.05,y-.05,y+.05,9.02,9.75,.012),cyl(x,y,9.709,9.78,.014)),.004))
for s in sides:
 ls.append(edge(box(s*.194,s*.286,-.343,.747,8.95,8.982,.022,S),.005))
 ls.append(edge(box(s*.253,s*.282,-.336,.749,9.712,9.75,.01),.004))
 ls.append(edge(cyl(s*.22,9.60,.80,.860,.048,F,32,'Y',.014),.002))
 for z in [9.057,9.494]:ls.extend(plug(s*.187,z,.80,1,.022))
 for y in (-.263,.292,.655):
  ls.append(edge(box(s*.258,s*.294,y-.042,y+.042,9.06,9.732,.011),.006))
ls.append(edge(prism(rect(-.155,.155,9.045,9.513,.041),.798,.806,G,'Y'),.003))
ls.append(edge(prism(rect(-.146,.146,9.054,9.504,.036),.805,.816,F,'Y'),.004))
for x in [-.115,.115]:
 for z in [9.088,9.47]:ls.extend(plug(x,z,.816,1,.016))
ls.append(badge(0,.816,9.155,.131,'Red'))
for z in [9.31,9.352,9.394]:
 ls.append(edge(prism(rect(-.10,.10,z,z+.015,.006),.815,.818,G,'Y'),.001))
part(ls,'PV-105',tag='keel',d=Y)
# Vertical lift cartridge. Lobes between pillars keep the extraction path clear.
ls=[edge(box(-.093,.093,-.339,.683,9.026,9.652,.024),.009)]
for y,v in [(-.25,.08),(.237,.68)]:
 ls.append(edge(box(-.184,.184,y,v,9.06,9.634,.029),.009))
 for s in sides:
  for u in (y+.062,v-.062):
   x=s*.135
   ls.extend([edge(cyl(x,u,9.63,9.659,.037,S,6),.003),edge(cyl(x,u,9.659,9.677,.028,B,20,'Z',.017),.002),cyl(x,u,9.659,9.662,.017,G)])
  for z in [9.167,9.323,9.479]:
   ls.extend([edge(cyl((v+y)/2,z,s*.181,s*.226,.062,S,6,'X'),.005),edge(cyl((v+y)/2,z,s*.226,s*.248,.049,B,24,'X',.028),.003),cyl((v+y)/2,z,s*.226,s*.228,.028,G,16,'X')])
for y in [-.202,.262,.574]:
 ls.append(edge(box(-.083,.083,y,y+.049,9.651,9.669,.01,S),.003))
ls.extend([edge(cyl(0,0,9.652,9.688,.088,F,24),.003),edge(cyl(0,0,9.688,9.728,.063,S,12,'Z',.027),.003),edge(cyl(0,0,9.728,9.75,.047,B,32,'Z',.025),.003),cyl(0,0,9.726,9.729,.055,R,24,'Z',.026)])
part(ls,'PV-400',tag='keel')
for me in set(o.data for o in allparts.all_objects):finish(me)
tubes=[]
for q in list(D.objects):
 if q.name.startswith('ko_bolt_tube_'):
  o=obj(q.data.copy(),checks);o.data.transform(q.matrix_world);tubes.append(o)
o=join(tubes);o.name='chk_tubes';o.hide_render=True;o.hide_set(True)
for m in D.materials:
 if m.name.startswith('K.') and m.name.endswith('.001'):m.user_remap(D.materials[m.name[:-4]])
b.ops.outliner.orphans_purge(do_recursive=True)
C.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(root/'hip-pv01.blend'))
