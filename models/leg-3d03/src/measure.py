import numpy as np
def check(o,holes,lands):
 pts=np.array([o.matrix_world@v.co for v in o.data.vertices])*1000
 errs=[]
 for a,t,u,v,r in holes:
  z,x,y=np.roll(pts,-a,axis=1).T
  mask=(abs(z-t)<.5)&(abs(np.hypot(x-u,y-v)-r)<.1)
  if mask.sum()<20:
   print('MISS',a,t,u,v,mask.sum(),sorted(set(z[np.abs(np.hypot(x-u,y-v)-r)<.1].round(2)))[:4]);errs.append(999);continue
  p=np.array([(q[mask].min()+q[mask].max())/2 for q in (z,x,y)])
  print('hole XYZ',np.roll(p,a).round(3))
  errs.append(max(abs(p-[t,u,v])))
 for a,t,u,v in lands:
  p=list(np.roll([t,u,v],a)/1000)
  p[a]+=copysign(.001,t)
  ray=Vector((0,0,0));ray[a]=-copysign(1,t)
  ok,pt,_,_=o.ray_cast(Vector(p),ray)
  assert ok
  print('land','XYZ'[a],round(pt[a]*1000,4))
  errs.append(abs(pt[a]*1000-t))
 print('max error mm',max(errs));assert max(errs)<.5
check(s,holes,lands)
