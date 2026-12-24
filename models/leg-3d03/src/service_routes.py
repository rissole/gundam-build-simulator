"""Tested centre lines for the leg's hoses, rigid lines and harnesses (model briefs 06a, 06b).

ROUTES[name] = (corner points, bend radius); RADIUS[name] = tube radius. Smooth them with
fillet(points, radius)[0]. LOOPS[name] = (A in the thigh, B in the shin, length, tube radius,
side): build with s_loop(A, shin @ B, length)[0] at any knee angle. Leg-local metres.
"""
import math
import numpy as np
from mathutils import Matrix, Vector
W=Vector((0,-.978148,-.207912));X=Vector((1,0,0));TT=Vector((0,-.207912,.978148))
Cs=[Vector((0,-.865296,4.025538)),Vector((0,-.865296,2.875538))]
def fillet(P,R,seg=8):
    P=[Vector(p) for p in P];o=[P[0]];mr=9
    for i in range(1,len(P)-1):
        a,b,c=P[i-1],P[i],P[i+1];u=(a-b);w=(c-b);la,lc=u.length,w.length;u.normalize();w.normalize();th=u.angle(w)
        if th>math.pi-.02: o.append(b);continue
        la*=1 if i==1 else .5;lc*=1 if i==len(P)-2 else .5
        r=R[i-1] if isinstance(R,(list,tuple)) else R;t=min(r/math.tan(th/2),la*.99,lc*.99);r=t*math.tan(th/2);mr=min(mr,r)
        cc=b+(u+w).normalized()*(r/math.sin(th/2));p0=b+u*t;p1=b+w*t
        ax=(p0-cc).cross(p1-cc).normalized();an=(p0-cc).angle(p1-cc)
        for k in range(seg+1): o.append(cc+Matrix.Rotation(an*k/seg,3,ax)@(p0-cc))
    o.append(P[-1]);return o,mr
def dense(p,s=.006):
    o=[]
    for a,b in zip(p,p[1:]):
        n=max(1,int((b-a).length/s));o+=[a.lerp(b,k/n) for k in range(n)]
    return o+[p[-1]]
RMAX=.13
def s_loop(A, B, L, ue=.05, sg=1):
    """Knee crossover at one bend angle: leaves A along sg*X, reaches B along sg*X, always L long.
    B is already moved by the shin. Returns points, bend radius, turn angle."""
    A,B=Vector(A),Vector(B);D=(B.x-A.x)*sg;c=B-A;c.x=0;H=c.length;c.normalize();ph=np.linspace(.4,3.6,6400);s=np.sin(ph);k=np.cos(ph)
    with np.errstate(all='ignore'):
        R=(L-D-(1-k)*H/s)/(2*(ph-s)-2*(1-k)**2/s);m=(H-2*R*(1-k))/s;u=(L-2*R*ph-m)/2
    ok=(R>.01)&(R<.6)&(m>=0)&(u>=ue)
    if not ok.any(): raise ValueError("no S shape")
    i=np.where(ok,np.minimum(R,RMAX)-.02*u,-9).argmax();R,ph,m,ue=(float(v[i]) for v in(R,ph,m,u))
    q=[(0,0),(ue,0)]
    q+=[(ue+R*math.sin(t),R*(1-math.cos(t))) for t in np.linspace(0,ph,30)[1:]]
    x,y=q[-1];x+=m*math.cos(ph);y+=m*math.sin(ph);q.append((x,y))
    q+=[(x+R*(math.sin(ph)-math.sin(ph-t)),y+R*(math.cos(ph-t)-math.cos(ph))) for t in np.linspace(0,ph,30)[1:]]
    q.append((q[-1][0]+ue,q[-1][1]))
    P=[A+Vector((sg*a,0,0))+c*b for a,b in q];return P,R,ph
ROUTES={};RADIUS={}
def a(n,P,r,k): ROUTES[n]=(P,r);RADIUS[n]=k
YA=(-.468,-.506,-.544);YB=(-.722,-.762,-.802);AZ=6.06;BZ=4.60
z1=(7.816,7.846,7.876);zc=(7.174,7.202,7.230);px=(-.02,-.06,-.10);yd=(-.130,-.160,-.190);cx=(.028,0,-.028)
for i,n in enumerate(('503a','503b','510')):
    a(n,[(px[i],.560,8.10),(px[i],.560,z1[i]),(.322,.180,z1[i]),(.322,yd[i],z1[i]),(.345,yd[i],7.33+.03*i),(.388,-.380,zc[i]+.045),(.29,-.380,zc[i]),(.165,-.380,zc[i]),(.09,-.452,zc[i]),(cx[i],-.452,zc[i]),(cx[i],-.452,6.72),(cx[i],YA[i],6.58),(-.15,YA[i],6.40),(-.15,YA[i],AZ),(-.10,YA[i],AZ)],.05,.010)
for i in(0,1):
    zz=(7.022,7.080)[i];zq=(7.044,7.076)[i]
    a('501'+'ab'[i],[(-.03-.06*i,.645,8.10),(-.03-.06*i,.645,7.62),(.34,.36,7.32+.06*i),(.456,.30,zz+.03),(.445,.235,zz),(.445,.105,zz),(.445,-.380,zq),(.145,-.380,zq)],.05,.010)
for s in(1,-1):
    for j in(0,1):
        a('502%s%d'%('i' if s>0 else 'o',j+1),[(s*.145,-.395,6.86-.06*j),(s*(.222-.030*j),-.400,6.86-.06*j),(s*(.222-.030*j),-.51,6.52),(s*(.222-.030*j),-.53,6.30-.055*j),(s*.295,-.53,6.30-.055*j)],.04,.010)
a('512',[(.343,-.075,1.41),(.343,-.17,1.41),(.22,-.19,1.50),(.13,-.122,1.58),(.13,-.122,2.04),(.17,-.29,2.30),(.36,-.36,2.45),(.468,-.23,2.68),(.468,-.23,3.86)],.05,.013)
a('512x',[(.468,-.23,3.24),(.468,-.34,3.36),(.40,-.42,3.44),(.14,-.42,3.52),(.14,-.42,4.40),(.14,-.62,4.60),(.14,-.70,4.60)],.05,.011)
Q=Cs[1];pt=lambda s,t,w:tuple(Q+X*s-TT*t+W*w)
for j,s in enumerate((-.032,.032)):
    a('506B%d'%(j+1),[(s*.9,-.70,4.56),(s*.9,-.50,4.56),(s*.9,-.445,4.40),(s*.9,-.430,2.62),(s*.9,-.430,2.47),pt(s*.9,.42,-.26)],.05,.010)
    p=Cs[0]+X*s+TT*.283+W*-.26;u=1 if s>0 else -1;a('506A%d'%(j+1),[tuple(p),tuple(p+TT*.07),(u*.15,-.69,4.435),(u*.255,-.72,4.47),(u*.255,-.79,4.50),(u*.17,-.79,4.50)],.035,.010)
a('ignL',[(.468,-.23,2.86),(.468,-.33,2.72),(.40,-.42,2.50),pt(.18,.46,-.24),pt(.075,.435,-.24)],.035,.007)
i_=Cs[0]+W*-.205;a('ignU',[(.14,-.42,4.10),(.0,-.42,4.30),tuple(i_+TT*.36),tuple(i_+TT*.283)],.03,.007)
a('255',[(-.08,.69,8.30),(-.08,.84,8.30),(-.08,.84,8.66),(.32,1.02,8.60),(.32,1.02,9.05),(.32,.80,9.05)],.12,.025)
LOOPS={n:((-.10,YA[i],AZ),(.10,YB[i],BZ),1.78,r,1) for i,(n,r) in enumerate((('504a',.012),('504b',.012),('511',.011)))}
# LG-510's sensor branches, to the top inner corner of each LG-352
a('510o',[(-.15,YA[2],6.34),(-.20,YA[2],6.24),(-.262,-.495,6.145),(-.340,-.512,6.090)],.03,.006)
a('510i',[(-.15,YA[2],6.26),(-.10,-.455,6.26),(.19,-.455,6.26),(.215,-.460,6.20),(.262,-.485,6.145),(.340,-.512,6.090)],.03,.006)
# LG-255 as the player leaves it at H05: free end down through both LG-256 clips. '255' is the coupled shape.
a('255_parked',[(-.08,.69,8.30),(-.08,.83,8.30),(.18,.83,8.30),(.18,.225,8.30),(.18,.225,7.70)],.12,.025)
