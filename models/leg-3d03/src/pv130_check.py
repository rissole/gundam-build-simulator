"""Clearance of the spar's service arm and service block to the hip stop cage PV-130, docked and
over the hip's travel. Run on spar.blend or thigh-services.blend. The cage is not modelled: its
size is design/torso/pelvis-and-waist.md's (and the game's): Z 8.380-8.600, radius 0.335-0.460, with
seam ears at X +-0.520."""
import bpy,sys
import numpy as np
from math import radians,cos,acos,degrees
H=9.2;GAP=.010
def surface(o,keep,step=.006):
    m=o.data;m.calc_loop_triangles();v=np.array([o.matrix_world@x.co for x in m.vertices]);out=[v[keep(v)]]
    for t in m.loop_triangles:
        p=v[list(t.vertices)]
        if not keep(p).any():continue
        n=max(1,int(np.ceil(max(np.linalg.norm(p[i]-p[i-1]) for i in range(3))/step)))
        i,j=np.meshgrid(range(n+1),range(n+1));q=(i+j<=n);a,b=i[q]/n,j[q]/n
        out.append(p[0]+a[:,None]*(p[1]-p[0])+b[:,None]*(p[2]-p[0]))
    return np.unique(np.concatenate(out).round(5),axis=0)-[0,0,H]
def cage(p):
    r=np.hypot(p[:,0],p[:,1]);z=p[:,2]
    d=np.hypot(np.maximum(0,np.maximum(.335-r,r-.46)),np.maximum(0,np.maximum(-.82-z,z+.60)))
    for x in (-.515,.515):
        for h in (-.65,-.77):
            d=np.minimum(d,np.linalg.norm(np.maximum(0,abs(p-[x,0,h])-[.030,.040,.025]),axis=1))
    return d
def turn(f,s,t):
    f,s,t=map(radians,(f,s,t));X=np.array([[1,0,0],[0,np.cos(f),-np.sin(f)],[0,np.sin(f),np.cos(f)]])
    Y=np.array([[np.cos(s),0,-np.sin(s)],[0,1,0],[np.sin(s),0,np.cos(s)]]);Z=np.array([[np.cos(t),-np.sin(t),0],[np.sin(t),np.cos(t),0],[0,0,1]])
    return Y@X@Z
parts={'arm':('LG-120-L__001',lambda p:(p[...,1]>.20)&(p[...,2]>7.9)&(p[...,2]<8.6)),'block':('LG-250-L__001',lambda p:p[...,2]>7.9)}
bad=0
for label,(name,keep) in parts.items():
    if name not in bpy.data.objects:continue
    p=surface(bpy.data.objects[name],keep);d=cage(p);i=d.argmin()
    inside=p[d<=0];deep=0 if not len(inside) else (.46-np.hypot(inside[:,0],inside[:,1])).max()
    print(label,'top Z',round(p[:,2].max()+H,4),'docked gap mm',round(d[i]*1000,1),'at',(p[i]+[0,0,H]).round(3),'inside mm',round(deep*1000,1))
    p=p[np.linalg.norm(p,axis=1)<1.06];best=(9,);n=0
    # Both signs of splay, so the result also holds for the mirrored right leg.
    for f in range(-10,16):
        for s in range(-15,16):
            if degrees(acos(cos(radians(f))*cos(radians(s))))>16:continue
            for t in (-10,-5,0,5,10):
                n+=1;g=cage(p@turn(f,s,t).T).min()
                if g<best[0]:best=(g,f,s,t)
    print(label,'over the travel,',n,'poses: least gap mm',round(best[0]*1000,1),'at forward, splay, twist',best[1:])
    bad+=d.min()<GAP or best[0]<GAP
print('FAIL' if bad else 'PASS');sys.exit(bool(bad))
