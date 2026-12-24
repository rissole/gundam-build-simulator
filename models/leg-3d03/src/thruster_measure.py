import bpy,numpy as np,math
from mathutils import Matrix,Vector
R=Matrix.Rotation(math.radians(102),3,'X')
def check(label,a,b):
 a=np.asarray(a)
 print(name,label,np.round(a,4))
 assert np.max(np.abs(a-np.array(b)))<=.5,(name,label,a,b)
def radius(w,r):
 k=np.argmin(np.hypot(rad-r,z-w))
 check('w,r',[z[k],rad[k]],[w,r])
def bore(x,y,r,start,end,axis=1):
 # Fit circles independently at seat and bottom from boundary vertices.
 u,v,h=np.roll(points,1,axis=1).T if axis==1 else points.T
 if axis==1:u,v=v,u
 for station in [start,end]:
  use=(np.abs(h-station)<.1)&(np.abs(np.hypot(u-x,v-y)-r)<.1)
  a,b=u[use],v[use]
  assert len(a)>=6,(name,x,y,station,len(a))
  cx,cy,k=np.linalg.lstsq(np.c_[2*a,2*b,np.ones(len(a))],a*a+b*b,rcond=None)[0]
  check('centre, diameter, station',[cx,cy,2*math.sqrt(k+cx*cx+cy*cy),h[use].mean()],[x,y,2*r,station])
for collection in ['unit_1','rings','unit_2']:
 if collection not in bpy.data.collections:continue
 objects=bpy.data.collections[collection].objects
 assert len(objects)==(26 if collection=='rings' else 29)
 for o in objects:
  name=o.name;p=o['part_id']
  assert name==o['instance_id'] and o['owner'] in bpy.data.objects
  points=np.array([v.co[:] for v in o.data.vertices])*1000
  x,y,z=points.T;rad=np.hypot(x,y)
  assert len(o.data.loop_triangles)<={'LG-451':9000,'LG-452':12000,'LG-441':4500}.get(p,3000)
  lower=collection=='unit_2' or collection=='rings' and (o if p=='LG-441' else bpy.data.objects[o['owner']]).name.endswith('002')
  center=Vector((0,-.865296,2.875538 if lower else 4.025538))
  basis=R@Matrix.Rotation(math.pi if collection=='unit_2' else 0,3,'Z')
  if collection!='rings':
   local=np.array([basis.transposed()@(o.matrix_world@v.co-center)*1000 for v in o.data.vertices])
   r=np.linalg.norm(local[:,:2],axis=1);w=local[:,2]
   print(name,'max radius',round(max(r),4))
   assert max(r)<=425.5 and max(r[w<51.4],default=0)<=318.5
   if not p=='LG-453' and not o['owner'].startswith('LG-453'):
    assert max(r[(w>96.6)&(w<500)],default=0)<=340.5
  if 'seat' in o:
   seat=basis.transposed()@(o.location-center)*1000
   check('seat world',np.array(o.location)*1000,np.array(o['seat'])*1000)
   check('axis',np.array(o.matrix_world.to_3x3().col[2])*1000,np.array(o['axis'])*1000)
   if collection=='rings':
    check('seat r,w',[seat.xy.length,seat.z],[385,115])
   elif o['owner'].startswith('LG-454'):check('seat', [abs(seat.x),seat.y,seat.z],[88,235,min([-285,-185],key=lambda w:abs(w-seat.z))])
   else:
    target={'LG-453':(350,20,140),'LG-455-A':(368.5,16,560),'LG-455-B':(402.5,16,640)}[o['owner'].split('__')[0]]
    check('seat',np.abs(seat),target)
   check('reach',-z.min(),{'LG-H24100':96,'H-12040':37.5,'H-12030':27.5}.get(p,0))
  elif p=='LG-441':
   for j in range(6):
    a=math.pi/6+j*math.pi/3
    u,v=385*math.cos(a),385*math.sin(a)
    bore(u,v,13,50,115,2)
    dist=np.hypot(x-u,y-v)
    check('boss radius',np.median(dist[(abs(dist-26)<.1)&(abs(z-112)<.1)]),26)
  elif p in ('LG-451','LG-454'):
   for a in (-88,88):
    for w in (-285,-185):bore(a,w,*((6.25,174.9,214.9) if p=='LG-451' else (7,215.5,235)))
   if p=='LG-454':
    for a in (-32,32):bore(a,-260,17,263,283)
    bore(0,-205,12,263,283)
   else:
    for pair in [(-310,200),(-165,200),(-61,318),(-39,318),(54.5,352),(93.5,352),(96.5,300),(118,262),(127.5,262),(127.5,290),(139.5,290),(120,206)]:radius(*pair)
  elif p=='LG-452':
   for pair in [(126,205),(140.5,205),(140.5,290),(152.5,290),(200,210),(260,225),(520,316),(530,322),(590,322),(610,356),(670,356),(700,385),(200,185),(520,300),(595,309),(660,343),(700,373)]:radius(*pair)
   section=np.c_[z[::96],rad[::96]]
   outer,inner=np.split(section,[np.argmax(section[:,0])+1])
   def distance(a,b):
    d=np.diff(b,axis=0);q=a[:,None,:]-b[:-1]
    t=np.clip((q*d).sum(2)/(d*d).sum(1),0,1)
    return np.linalg.norm(q-t[:,:,None]*d,axis=2).min()
   wall=min(distance(outer,inner),distance(inner,outer))*math.cos(math.pi/96)
   print('minimum wall',wall);assert wall>=10
  else:
   a,w,h={'LG-453':(350,140,20),'LG-455-A':(368.5,560,16),'LG-455-B':(402.5,640,16)}[p]
   bore(a,w,7,6,h);bore(-a,w,6.25,6,h)
   if p=='LG-453':
    for pair in [(118.5,266),(161.5,266),(127,290.5),(153,290.5),(128.5,330),(151.5,330)]:radius(*pair)
   else:
    for sign in (1,-1):
     radius(w+25*sign,a-46);radius(w+20*sign,a-16.5)
print('PASS mesh measurements in mm')
