"""Fit circles to mesh rims at section planes. Report leg-local mm."""
import bpy,sys,os,numpy as np
from mathutils import Matrix,Vector
sys.path.insert(0,os.path.dirname(__file__))
from drill_knee_holes import pattern
data=bpy.data
errors=[]
def xyz(o):
 return np.array([o.matrix_world@v.co for v in o.data.vertices])*1000
def check(name,actual,target):
 err=np.linalg.norm(actual-target)
 print(name,*np.round(actual,4),'error',round(err,5))
 errors.append(err)
def rim(name,p,axis,r):
 o=data.objects[name]
 a=np.array(axis);a=a/np.linalg.norm(a)
 u=np.cross(a,[0,1,0] if abs(a[1])<.9 else [1,0,0]);u/=np.linalg.norm(u)
 mat=np.array([u,np.cross(a,u),a])
 pts=(xyz(o)-p)@mat.T
 x,y,z=pts.T
 q=pts[(abs(z)<.7)&(abs(np.hypot(x,y)-r)<.55)]
 if len(q)<6:
  print('MISSING',name,p,r,len(q));errors.append(999);return
 x,y,z=q.T
 dx,dy,c=np.linalg.lstsq(np.stack([2*x,2*y,np.ones_like(x)],1),x*x+y*y,rcond=None)[0]
 check(name+' rim '+str(2*r),np.array([dx,dy,z.mean()])@mat+p,np.array(p))
for j,s in enumerate((-1,1)):
 X=(s,0,0)
 for top in (True,False):
  name=('LG-345-' if top else 'LG-346-')+'AB'[j]+'__001'
  host='LG-120-L__001' if top else 'LG-100-L__001'
  axis=(0,-1,0) if top else X
  for p in pattern(top,s):
   for t in (0,-50):rim(host,np.array(p)+np.array(axis)*t,axis,12.25)
   rim(name,np.array(p)+np.array(axis)*(45 if top else 45.5),axis,13)
  y,z,h=(-560,6550,55) if top else (-380,4780,-55)
  for x in (345,405,515,572):rim(name,[s*x,y,z],X,48)
  rim(name,[s*572,y,z],X,65.5)
  for x in (558,580):rim(name,[s*x,y+55,z+h],X,6.25)
  rim('LG-K95__%03d'%(1+j+2*(not top)),[s*588.5,y+55,z+h],X,7)
 d=Vector((0,180,-1770)).normalized()
 R=Matrix(((s,0,0),(0,s*d.z,-s*d.y),d)).transposed()
 def hole(n,x,y,z,r,a=0,i=None):
  rim('LG-%s__%03d'%(n,i or j+1),np.array(R@Vector((x,y,z)))+[s*460,-560,6550],R.col[a],r)
 for k,n in enumerate((341,344)):
  a=k*1779
  for x,r in [(50,75),(-35.5,75),(-50,66)]:hole(n,x,0,a,r)
  for x in (-49.5,49.5):hole(347,x,0,a,48,i=j*2+k+1)
  hole(348,40,0,a,66,i=j*2+k+1)
 for n,a,r in [(341,925,62),(341,190,62),(342,875.5,45.5),(342,970,55),(351,985,45.5),(344,1629.5,35.5),(350,1617,46.5)]:
  hole(n,0,0,a,r,2)
 for y in (-66,66):
  hole(344,0,y,1629.5,6.25,2);hole(350,0,y,1617,7,2)
 for a in (215,365):
  for y in (-45,45):
   hole(349,-119.5,y,a,7);hole(341,-100,y,a,6.25)
 for a in (455,855):
  hole(352,-98.5,0,a,7);hole(341,-84,0,a,6.25)
 for a in (1555,1595):
  hole(350,115,0,a,6.25);hole(353,129.5,0,a,7)
 hole(353,129.5,0,840,10.5);hole(341,115,0,840,10.5)
for c in ('drive','cylinder_1','cylinder_2'):
 if c not in data.collections:continue
 for o in data.collections[c].objects:
  if 'seat' not in o:continue
  p=np.array(o['seat'])*1000;d=np.array(o['axis'])
  pts=xyz(o);z=pts@d
  reach={'H-24070':66,'H-12030':27.5,'H-12040':37.5}.get(o['part_id'],0)
  end=pts[z<z.min()+.01]
  check(o.name+' seat',(end.min(0)+end.max(0))/2+d*reach,p)
print('PASS' if max(errors)<=.5 else 'FAIL',len(errors),'measurements, max error mm',max(errors))
