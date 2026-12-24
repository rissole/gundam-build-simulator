"""Sweep sections in millimetres, with parallel transport through the bends."""
from mathutils import Vector
from math import sin,cos,tau
from service_routes import fillet,ROUTES,RADIUS,LOOPS,s_loop
import numpy as np

def route(n):
    # On the long rigid pair use mid-interval rings (half a step from tangency).
    corners=list(map(Vector,ROUTES[n][0]))
    out=[corners[0]];bends=straight=0
    for a,b,c in zip(corners,corners[1:],corners[2:]):
        if (a-b).angle(c-b)>np.pi-.02:
            out.append(b);straight+=1;continue
        count=max(1,int(np.ceil(np.degrees((b-a).angle(c-b))/8)))
        mid=n.startswith('503') and bends>=3
        seg=count*2 if mid else count
        arc=fillet(*ROUTES[n],seg=seg)[0]
        k=1+bends*(seg+1)+straight
        out.extend(arc[k+int(mid):k+seg+1:1+int(mid)])
        bends+=1
    return [p*1000 for p in out+[corners[-1]]]

def split(n):
    P=route(n)
    y=290 if n.startswith('501') else 150
    def at(y):
        for i,(a,b) in enumerate(zip(P,P[1:])):
            if a.y>=y>=b.y:return i,a.lerp(b,(y-a.y)/(b.y-a.y))
        raise ValueError(n)
    i,a=at(y+.25);j,b=at(y-.25)
    return P[:i+1]+[a],[b]+P[j+1:]

def lengths(P):
    return np.cumsum([0]+[(b-a).length for a,b in zip(P,P[1:])])

def point(P,L,t):
    i=min(len(P)-1,max(1,L.searchsorted(t)))
    return P[i-1].lerp(P[i],(t-L[i-1])/(L[i]-L[i-1]))

def sweep(P,r,n=16,start=None,end=None):
    V=[];F=[]
    for i,p in enumerate(P):
        if i==0:d=Vector(start) if start else (P[1]-p).normalized()
        elif i==len(P)-1:d=Vector(end) if end else (p-P[i-1]).normalized()
        else:d=((P[i+1]-p).normalized()+(p-P[i-1]).normalized()).normalized()
        if not i:u=d.orthogonal().normalized()
        else:
            u=prev.rotation_difference(d)@u
            u=(u-d*u.dot(d)).normalized()
        v=d.cross(u);prev=d
        R=r[i] if isinstance(r,list) else r
        for k in range(n):
            t=tau*k/n
            V.append(p+(u*cos(t)+v*sin(t))*R)
            if i:
                a=(i-1)*n+k;b=(i-1)*n+(k+1)%n
                F.append((a,b,b+n,a+n))
    return V,[list(reversed(range(n))),*F,list(range(len(V)-n,len(V)))]

def sleeve(p,d,profile,n=16):
    return sweep([p+Vector(d)*t for t,r in profile],[r for t,r in profile],n)

def bands(P,r,bind):
    L=lengths(P)
    for t in (np.arange(150,L[-1]-60,150) if bind else [.28*L[-1],.72*L[-1]]):
        yield (*sweep([point(P,L,t-5),point(P,L,t+5)],r+1.3,12),0)

def crossover(n,shin):
    A,B,l,r,_=LOOPS[n]
    pts,R,angle=s_loop(A,shin@Vector(B),l)
    P=[p*1000 for p in pts]
    parts=[(*sweep([P[0]+Vector((.4,0,0)),*P[1:-1],P[-1]-Vector((.4,0,0))],r*1000),3),*bands(P,r*1000,n=='511')]
    for p,s in [(P[0],1),(P[-1],-1)]:
        d=(s,0,0)
        for prof,k,m in [([(.4,15),(3,16),(9,16)],16,1), ([(9,17),(23,17)],6,0), ([(23,14),(45,14),(50,12.5)],16,1)]:
            parts.append((*sleeve(p,d,prof,k),m))
    return parts,R,lengths(P)[-1]-l*1000

# Flexible runs whose far end rides on a knee cylinder's barrel (-1 outer, 1 inner).
GRIP=lambda s:Vector((225*s,-527,6157))
FLEX={**{'502'+h+k:s for s,h in((-1,'o'),(1,'i')) for k in '12'},'510o':-1,'510i':1}
# Sensor plug: straight from the grip to ELBOW, then square onto LG-352's inner face at x 340.
ELBOW=lambda s:Vector((318*s,-510.1,6058))
LEAVE={'510o':95,'510i':345}
# Arc length (mm) over which each run bends: rigid with the thigh before, with the barrel after.
SPAN={'502':(40,85),'510o':(0,112),'510i':(280,None)}

def nearest(P,L,p):
    """Arc length of the point of polyline P nearest to p."""
    best=(1e9,0)
    for i,(a,b) in enumerate(zip(P,P[1:])):
        e=b-a;t=min(1,max(0,(p-a).dot(e)/e.length_squared));d=(p-a-e*t).length
        best=min(best,(d,L[i]+t*e.length))
    return best[1]

def run(n):
    """Route n as built: a sensor branch leaves its route for the plug's grip."""
    P=route(n)
    if not n.startswith('510') or n=='510':return P
    g=GRIP(FLEX[n]);d=(ELBOW(FLEX[n])-g).normalized();L=lengths(P);s=LEAVE[n]
    a=point(P,L,s);u=(a-point(P,L,s-3)).normalized();h=(g-a).length*.4;c=[a,a+u*h,g-d*h,g]
    def curve(t):
        q=c
        while len(q)>1:q=[x.lerp(y,t) for x,y in zip(q,q[1:])]
        return q[0]
    return [p for p,l in zip(P,L) if l<s-4]+[curve(k/12) for k in range(13)]+[g+d*20]

def follow(n,points=None):
    """How far each point of run n follows the barrel, 0 to 1. Move it by
    p + w * (barrel @ p - p), barrel from knee_motion.pose()."""
    P=run(n);L=lengths(P)
    if n.startswith('502'):a,b=SPAN['502'];b=L[-1]-b
    else:a,b=SPAN[n];b=b or L[-1]-20
    out=[]
    for p in points or P:
        t=min(1,max(0,(nearest(P,L,p)-a)/(b-a)));out.append(t*t*(3-2*t))
    return out
