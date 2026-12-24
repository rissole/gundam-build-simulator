import bpy,sys,os,math,bmesh
from math import *
from mathutils import Vector,Matrix
D=os.path.abspath('models/leg-3d03')
sys.path[:0]=[D+'/src',os.path.abspath('models/kit/src')]
from finish import finish
b=bpy.data
bpy.ops.wm.read_factory_settings(use_empty=True)
with b.libraries.load(os.path.abspath('models/kit/kit.blend')) as (src,dst):
 dst.materials=[m for m in src.materials if m.startswith('K.')]
with b.libraries.load(os.path.abspath('models/leg-3d02/leg-3d02.blend')) as (src,dst):
 dst.collections=['thigh_armour','knee','context']
for c in dst.collections:bpy.context.scene.collection.children.link(c)
for o in list(b.collections['context'].all_objects):
 if o.name.startswith(tuple('LG-'+s for s in ['120.spar-','240.','242.','244.','230.','250.','340.','345.','346.'])): b.objects.remove(o,do_unlink=True)
bpy.context.view_layer.update()
for m in list(b.materials):
 if m.name.startswith('K.') and m.name[-4]=='.' and m.name[-3:].isdigit() and m.name[:-4] in b.materials:m.user_remap(b.materials[m.name[:-4]])
def collection(n,parent):
 c=b.collections.new(n);parent.children.link(c);return c
spar=collection('spar',bpy.context.scene.collection)
fit=collection('fittings',spar)
def raw(v,f,steel=0,bev=0):
 m=b.meshes.new('casting');m.from_pydata([Vector(p)*.001 for p in v],[],f)
 for mat in ['K.Frame','K.Steel']:m.materials.append(b.materials[mat])
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 if bev:bmesh.ops.bevel(bm,geom=list(bm.edges)+list(bm.verts),offset=bev*.001,segments=1,affect='EDGES',clamp_overlap=True)
 bm.to_mesh(m);bm.free()
 for p in m.polygons:p.material_index=steel
 o=b.objects.new('cast',m);spar.objects.link(o);return o
def loft(rows,a=2,**kw):
 v=[];f=[];n=len(rows[0][1])
 for t,ps in rows:
  for u,w in ps:v.append([(t,u,w),(w,t,u),(u,w,t)][a])
 for j in range(0,len(v)-n,n):
  for i in range(n):
   k=j+i;l=j+(i+1)%n;f.append((k,l,l+n,k+n))
 return raw(v,[list(range(n)),list(range(len(v)-n,len(v)))]+f,**kw)
def rect(x,X,y,Y,c=0):
 if not c:return [(x,y),(X,y),(X,Y),(x,Y)]
 return [(x+c,y),(X-c,y),(X,y+c),(X,Y-c),(X-c,Y),(x+c,Y),(x,Y-c),(x,y+c)]
def extr(p,z,Z,a=2,**kw):return loft([(z,p),(Z,p)],a,**kw)
def box(x,X,y,Y,z,Z,c=0,**kw):return extr(rect(x,X,y,Y,c),z,Z,**kw)
def ring(u,v,r,n=24):return [(u+r*cos(i*tau/n),v+r*sin(i*tau/n)) for i in range(n)]
def cyl(a,u,v,r,t,T,n=24,**kw):return extr(ring(u,v,r,n),t,T,a,**kw)
def op(o,q,cut=False):
 mod=o.modifiers.new('forge','BOOLEAN');mod.operation='DIFFERENCE' if cut else 'UNION';mod.object=q;mod.solver='MANIFOLD'
 bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name)
 b.objects.remove(q,do_unlink=True);assert len(o.data.vertices)
def flat(m,least=.01):
 # Broad planes keep their own normal; the edge breaks carry the shading turn.
 # Corner-to-corner shade and grime would draw the triangulation across them, so
 # they take one even value each: the shin's averages for casting and bare land.
 bm=bmesh.new();bm.from_mesh(m);bm.normal_update();left=set(bm.faces);broad={}
 while left:
  q=[left.pop()]
  for f in q:
   for e in f.edges:
    for g in e.link_faces:
     if g in left and g.normal.dot(q[0].normal)>.999999:left.remove(g);q.append(g)
  if sum(f.calc_area() for f in q)>least:broad.update({f.index:q[0].normal.copy() for f in q})
 bm.free()
 n=[c.vector.copy() for c in m.corner_normals]
 k=m.color_attributes['COLOR_0'].data
 for f in m.polygons:
  if f.index in broad:
   steel=m.materials[f.material_index].name=='K.Steel'
   for l in f.loop_indices:
    n[l]=broad[f.index];k[l].color=(.08,.06,.17,1) if steel else (.08,.32,.29,1)
 m.normals_split_custom_set(n);m.update()
 print('flat faces',len(broad),'of',len(m.polygons))
def unwear(m,wall):
 # Whole curved walls take the plain finish; only their edge breaks stay worn.
 k=m.color_attributes['COLOR_0'].data
 for f in m.polygons:
  if wall(f.center*1000,f.normal):
   for l in f.loop_indices:
    r,a,g,w=k[l].color;k[l].color=(.08,a,g-.21*(r-.08),w)
def done(o,p,i,title,d,owner,hw=False,wall=None):
 name=p+'__%03d'%i;o.name=name
 joint=p=='LG-125'
 for k,v in dict(instance_id=name,part_id=p,part_name=title,finish='steel' if hw else 'gunmetal',subassembly='thigh-frame',category='hardware' if hw else 'joint' if joint else 'structure',armor=False,provisional=hw or joint,motion_group='thigh',merge_group='thigh_frame',withdrawal=d,owner=owner).items():o[k]=v
 if not hw and o.data.users==1:
  m=o.data;m.name=p
  bm=bmesh.new();bm.from_mesh(m)
  bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001)
  bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.0000005)
  print('bad',[(tuple(e.verts[0].co),len(e.link_faces)) for e in bm.edges if not e.is_contiguous][:6])
  assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0,name
  bm.to_mesh(m);bm.free()
  for f in m.polygons:f.use_smooth=True
  for uv in list(m.uv_layers):m.uv_layers.remove(uv)
  finish(m)
  if wall:unwear(m,wall)
  # Bias normals toward broad machined faces across the bevels.
  mod=o.modifiers.new('Face weighting','WEIGHTED_NORMAL')
  mod.keep_sharp=True;mod.weight=75;mod.mode='FACE_AREA_WITH_ANGLE'
  bpy.context.view_layer.objects.active=o
  bpy.ops.object.modifier_apply(modifier=mod.name)
  flat(m)
  print(name,len(m.loop_triangles))
 if p!='LG-120-L' and spar in o.users_collection:spar.objects.unlink(o);fit.objects.link(o)
def save():
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=D+'/spar.blend')
