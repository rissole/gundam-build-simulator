"""Run with kit.blend loaded in background, from models/kit."""
import bpy as b,os,math,sys
from mathutils import Vector,Matrix
D=b.data;S=b.context.scene
S.collection.children.unlink(D.collections['Gallery'])
S.world.node_tree.nodes.get('Background').inputs[1].default_value=.37
S.render.engine='CYCLES';S.cycles.samples=int(os.getenv('SPP','10'));S.cycles.use_denoising=True
S.cycles.max_bounces=5
S.render.film_transparent=True
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA'
S.render.resolution_percentage=100
S.view_settings.view_transform='Khronos PBR Neutral';S.view_settings.look='None';S.view_settings.exposure=-.62
def add(n,d):
 o=D.objects.new(n,d);S.collection.objects.link(o);return o
def aim(o,v):
 o.location=v;o.rotation_euler=Vector(v).to_track_quat('Z','Y').to_euler()
for n,v,a,h,p,c in [('Key',(-2,3,3),2.3,1.05,420,(1,.953,.916)),('Strip',(3,1,1.2),.32,4,242,(.87,.913,1)),('Rim',(-1,1,-2),2,.46,315,(1,.94,.85)),('Top strip',(0,3.7,-.1),5,.42,270,(1,.95,.94)),('Bounce',(-3,-2,.65),.32,4,108,(1,.95,.88))]:
 l=D.lights.new(n,'AREA');l.shape='RECTANGLE';l.size=a;l.size_y=h;l.energy=p;l.color=c
 aim(add(n,l),v)
cam=add('Optics',D.cameras.new('Optics'));S.camera=cam;cam.data.type='ORTHO'
def shot(key,width,axis,items,center=(0,0,0),roll=0):
 if os.environ.get('ONLY') and key not in os.environ['ONLY'].split():return
 size=int(os.getenv('SIZE','540'))
 S.render.resolution_x=size;S.render.resolution_y=int(size*(.33 if key.startswith('Chip') else 1 if key in style else .73))
 cam.data.ortho_scale=width
 q=Vector((0,0,1)).rotation_difference(Vector(axis).normalized()).to_matrix().to_4x4()@Matrix.Rotation(math.radians(roll),4,'Z')
 cam.matrix_world=Matrix.Translation(Vector(center)+Vector(axis).normalized()*4)@q
 objects=[]
 if key=='ChipFrame':
  l=D.lights.new('Softbox reflection','AREA')
  l.shape='DISK';l.size=3.4;l.energy=65
  fill=add('Softbox reflection',l);aim(fill,(0,0,3.2));objects.append(fill)
 if key in ['joint','actuation','spar','service','runs','axle','bracket','bearing']:
  l=D.lights.new('Front fill','AREA')
  l.shape='RECTANGLE';l.size=3;l.size_y=1.5;l.energy=285 if key in ("spar","bracket") else 155
  fill=add('Front fill',l);aim(fill,(.5,-3,1.45));objects.append(fill)
 if key=='actuation':
  l=D.lights.new('Rod strip','AREA')
  l.shape='RECTANGLE';l.size=4;l.size_y=2.85;l.energy=262
  spec=add('Rod strip',l);aim(spec,(0,.95,3.2));objects.append(spec)
 for item in items:
  if isinstance(item,str):item=(item,(0,0,0),0)
  n,v,angle=item
  o=add(n,None);o.instance_collection=D.collections[n];o.instance_type='COLLECTION'
  o.location=v;o.rotation_euler.z=math.radians(angle)
  if key=='joint':
   o.location=q.to_3x3()@Vector(v)
   if n=='Pin':o.rotation_euler=(q.to_3x3()@Matrix.Rotation(math.radians(-63),3,'Y')).to_euler()
   if n=='Keeper':o.rotation_euler=(q.to_3x3()@Matrix.Rotation(.18,3,'Z')).to_euler()
  objects.append(o)
 S.render.filepath=os.path.abspath('work/'+key+'.png')
 b.ops.render.render(write_still=True)
 for o in objects:D.objects.remove(o,do_unlink=True)
style=['edge','wells','hatch','rail','stencil','intake','bells']
for m in ['Ivory','Frame','Ochre','Red']:shot('Chip'+m,.5,(0,0,1),['Chip '+m])
shot('edge',.9,(-.58,-.47,1),['Overlap'],(-.55,-.47,-.092),-68)
shot('wells',.362,(-.28,-.23,1),['Well sample'],(.018,-.003,0),-10)
shot('hatch',1.002,(.2,-.14,1),['Hatch sample'])
shot('rail',.774,(-.74,-1.04,1),['Rail sample'],(0,0,.12),-30)
shot('stencil',.752,(.25,-.44,1),['Mark sample'],(0,.025,0),6)
shot('intake',1.055,(.44,-.46,1),['Intake sample'],(0,0,-.018),1)
shot('bells',1.65,(.6,.23,1),['Bell sample'],(0,0,-.02))
shot('actuation',1.98,(-.48,-.55,1),[('Cylinder',(-.69,.29,0),-90),('Retracted',(-.61,-.29,0),-90)],roll=-18)
shot('joint',.91,(.48,-.7,1),[('Clevis',(-.196,.068,0),0),('Eye',(.181,.125,0),-17),('Pin',(-.157,-.224,0),0),('Keeper',(.155,-.219,.13),0)])
shot('bearing',.72,(.56,-.6,1),['Bearing'],(0,0,-.06))
shot('axle',.625,(-.66,.25,1),['Axle cap'])
shot('bracket',.9,(1.4,-.65,.81),['Bracket'],(0,0,.15),-105)
shot('spar',1.54,(-.81,-1.26,1),['Spar'],roll=-31)
shot('runs',1.79,(-.15,-.38,1),[('Harness',(0,-.245,0),0),('Hose',(0,.245,0),0)])
shot('service',.79,(.5,-.49,1),['Service'])
shot('hardware',.31,(.04,-1,.87),[(k+' M'+str(d),(x,0,0 if k=='Bolt' else -.012),0) for d,x in [(12,-.098),(24,-.02),(36,.082)] for k in ('Bolt','Washer')],(0,0,-.045))
