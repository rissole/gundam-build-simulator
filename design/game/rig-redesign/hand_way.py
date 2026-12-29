#!/usr/bin/env python3
"""Can the player get to every side of the pushed-in hand bench, empty handed, with a finger and with the thumb across the arms?

    python3 design/game/rig-redesign/hand_way.py [how far west the mast went, 0.41] [workbenches 3 and 4, 0.91]

Floor: hand_cart.md. Stands: mast metres (x, f). The body is 0.30 in radius (the game's is 0.26), the load 0.10 off it.
The side arms' stems, the cords and the glove stands are in the way as they are at work.
Prints for each stand the room to spare all round on the widest way, and its length, or NO WAY. Nobody walks under the forearm: it hangs 0.61 to 0.81 above the floor.
"""
import sys, math, heapq
import mast_place as P                     # brings the hall's tools along
MAST,BENCHES=(float(a) for a in (sys.argv[1:3] if __name__=="__main__" and len(sys.argv)>2 else (.41,.91))); AT=(P.EAST[0]-MAST,P.EAST[1]); PI=math.pi; BODY=.30; AIR=.10
lay,hip=P.layout(); U=P.units(lay,hip,AT)
def obstacles(bench):
    out=[]
    for k,u in U.items():
        if k in('mast_glove_1','mast_glove_2'): continue
        for q in u.rects:
            q=list(q)
            if k in('bench_3','bench_4'): q[0]-=BENCHES;q[1]-=BENCHES
            out.append((k,tuple(q)))
    # The two glove stands at (1.7075, 4.25) to either side (mast_glove.md), and the wall.
    out+=[(k,(AT[0]+w*1.7075-.0925,AT[0]+w*1.7075+.0925,AT[1]+4.13,AT[1]+4.37)) for k,w in (('glove_w',-1),('glove_e',1))]+[('wall',(25.85,27,-12,9))]
    if BENCHES-MAST<.51: out.append(('guard_w',(22.70-BENCHES+.5,22.815-MAST,1.35,2.15)))
    if bench=='in': out.append(('forearm',(23.2-MAST,24.2-MAST,-4.7,-1.8)))
    if not MAST: out.append(('guard_e',(24.585,24.90,.32,1.40)))
    # At work the side arms' stems reach x 1.113 on both sides, and the lifting head's cords hang at 0.9475.
    if bench=='in': out+=[('stems',(AT[0]-1.113,AT[0]+1.113,AT[1]+3.06,AT[1]+3.85)),('cords',(AT[0]-.98,AT[0]+.98,AT[1]+4.10,AT[1]+5.23))]
    z=-1.82 if bench=='in' else .48
    out+=[('bench',(22.845-MAST,24.555-MAST,z,z+2.34)),('handles',(22.73-MAST,24.67-MAST,z+1.92,z+1.995))]
    return [(k,q) for k,q in out if q[1]>14 and q[0]<26.5 and q[2]<9 and q[3]>-9]
def pt(q,x,z): return math.hypot(max(q[0]-x,x-q[1],0),max(q[2]-z,z-q[3],0))
def turned(q,cx,cz,c,s,hw,hd):
    cs=[(cx+c*a*hw+s*b*hd,cz-s*a*hw+c*b*hd) for a,b in((1,1),(1,-1),(-1,-1),(-1,1))]; qs=[(q[0],q[2]),(q[1],q[2]),(q[1],q[3]),(q[0],q[3])]
    if max(max(min(p[0]*a+p[1]*b for p in cs)-max(p[0]*a+p[1]*b for p in qs),min(p[0]*a+p[1]*b for p in qs)-max(p[0]*a+p[1]*b for p in cs)) for a,b in((1,0),(0,1),(c,-s),(s,c)))<=0: return 0
    def seg(p,a,b):
        l=(b[0]-a[0])**2+(b[1]-a[1])**2; t=max(0,min(1,((p[0]-a[0])*(b[0]-a[0])+(p[1]-a[1])*(b[1]-a[1]))/l)); return math.hypot(p[0]-a[0]-t*(b[0]-a[0]),p[1]-a[1]-t*(b[1]-a[1]))
    return min(min(seg(p,qs[i],qs[i-1]) for p in cs for i in range(4)),min(seg(p,cs[i],cs[i-1]) for p in qs for i in range(4)))
def search(load,obs,start,goals,h=.1,N=16):
    """Widest way (metres free all round) from a stand to each goal's floor spot, and its length. A goal is reached with the body on it, whichever way it faces."""
    w,d=load; off=BODY+AIR+d/2; memo={}; X0,Z0=AT[0]-round((AT[0]-14)/h)*h,-8.8; nx,nz=round(11.9/h),round(17/h); Q=[q for _,q in obs]
    def free(n):
        if n not in memo:
            i,j,k=n; x,z=X0+i*h,Z0+j*h; a=k*2*PI/N; s,c=math.sin(a),math.cos(a); m=1.0
            for q in Q:
                m=min(m,pt(q,x,z)-BODY)
                if m<=0: break
            if m>0 and w:
                cx,cz=x+s*off,z+c*off; r=math.hypot(w,d)/2
                for q in Q:
                    if pt(q,cx,cz)>m+r: continue
                    m=min(m,turned(q,cx,cz,c,s,w/2,d/2))
                    if m<=0: break
            memo[n]=max(m,0)
        return memo[n]
    cell=lambda x,z:(round((x-X0)/h),round((z-Z0)/h))
    starts=[(*cell(*start[:2]),k) for k in(range(N) if start[2] is None else [start[2]])]; best={}; heap=[]
    for s in starts:
        if free(s)>0: best[s]=free(s); heapq.heappush(heap,(-best[s],s))
    if not best: return {name:'start blocked' for name in goals}
    # Two targets can share a grid cell. Keep both, and check the last step
    # to the requested coordinates, including the load in its arrival pose.
    G={}
    possible=0
    for name,(x,z) in goals.items():
        exact=((x-X0)/h,(z-Z0)/h)
        if any(free((*exact,k))>0 and free((*cell(x,z),k))>0 for k in range(N)):
            G.setdefault(cell(x,z),[]).append((name,exact))
            possible+=1
    out={}; seen=set()
    def nb(n):
        i,j,k=n
        for a in(-1,0,1):
            for e in(-1,0,1):
                if(a or e)and 0<=i+a<nx and 0<=j+e<nz: yield (i+a,j+e,k),h*math.hypot(a,e)
        yield (i,j,(k+1)%N),.05
        yield (i,j,(k-1)%N),.05
    while heap and possible:
        g,n=heapq.heappop(heap)
        if n in seen: continue
        seen.add(n)
        for nm,exact in G.get(n[:2],()):
            v=min(-g,free((*exact,n[2])))
            if v>out.get(nm,0): out[nm]=v
        if len(out)==possible and min(out.values())>=-g: break
        for m,_ in nb(n):
            if m not in seen:
                v=min(-g,free(m))
                if v>best.get(m,0): best[m]=v; heapq.heappush(heap,(-v,m))
    res={}
    for nm,g in out.items():
        lim=min(g,.12)-1e-9; D={s:0 for s in starts if free(s)>=lim}; hp=[(0,s,0,None) for s in D]; dn={}
        while hp:
            t,n,L,pr=heapq.heappop(hp)
            if n in dn: continue
            dn[n]=pr
            if any(name==nm and free((*exact,n[2]))>=lim for name,exact in G.get(n[:2],())):
                tr=[];m=n
                while m: tr.append((round(X0+m[0]*h,2),round(Z0+m[1]*h,2)));m=dn[m]
                res[nm]=(round(g,4),round(L,1),tr[::-1][::12]+[tr[0]]); break
            for m,c in nb(n):
                if m not in dn and free(m)>=lim and t+c<D.get(m,1e9): D[m]=t+c; heapq.heappush(hp,(t+c,m,L+(c if m[2]==n[2] else 0),n))
    return {nm:res.get(nm,'NO WAY') for nm in goals}
W=lambda x,f:(AT[0]-x,AT[1]+f)
def markers():
    """Page markers with all stem positions reserved, in mast coordinates."""
    points = {'rear':(0,5.65),'thumb beside':(1.30,4.65),
              'mirror hub':(.20,5.65),'thumb reset':(.50,5.65),'thumb hang':(0,5.66)}
    for side in (-1,1):
        for label,x,f in [('post',.30,5.65),('park',.62,5.65),('feed',1.30,4.85),
                          ('release',1.30,4.70),('hub',.40,5.65),('feed end',1.30,5.65),('glove',2.18,4.90),
                          ('wrist',1.44,3.20),('liner',1.44,3.35),('rails',1.44,3.70),
                          ('block',1.30,4.60),('plug',1.44,3.50),('driver',1.44,3.85)]:
            points[f'{label} {side:+d}'] = side*x,f
    return points


def audit(obs):
    start = (21.9-BENCHES,2.6,None)
    def check(q,points):
        paths = search((0,0),q,start,{k:W(*v) for k,v in points.items()},.05,1)
        failed = [k for k,v in paths.items() if isinstance(v,str)]
        assert not failed,failed
        print(len(points),'markers, least room',min(v[0] for v in paths.values()),flush=True)
    idle = [(k,q) for k,q in obs if k!='tail']
    check(idle,markers())
    # The beam projects behind the bail while drawn back. Cross behind its
    # tail only after hanging the finger. Stay off the centreline to push.
    check(obs,{'detour':(0,5.95),'hang L':(-1.30,4.60),'hang R':(1.30,4.60),
               'push L':(1.30,4.85),'push R':(-1.30,4.85)})
    # These actions are interlocked with both side arms at the top.
    locked = [(k,q) for k,q in idle if k not in ('stems','cords','bridge','handles')]
    # At the front stop both handles and the cord grips have moved forward.
    locked.append(('front',(AT[0]-.98,AT[0]+.98,AT[1]+3.78,AT[1]+4.24)))
    check(locked,{'thumb release':(1.24,4.63),'right plug':(1.30,4.30),'right seat':(1.30,4.60),
                  'thumb approach':(1.24,2.85),'thumb screws':(1.24,3.60),'left seat':(1.24,3.00),
                  'free holes':(1.24,2.80),'rear holes':(1.24,2.90)})
    check([(k,q) for k,q in idle if k!='stems'],{'heel':(1.40,3.70)})
    rear = [(k,q) for k,q in idle if k not in ('locked','stems','cords')]
    check(rear,{'last screws':(1.24,3.60),'last pair':(1.24,2.80),'last seat':(1.24,2.90)})


def exports(bounds):
    """Supplement the sweep with projected bounds from the GLBs."""
    obs = obstacles('in')
    for kind,x,y,f,g in bounds:
        obs.append((kind,(AT[0]-y,AT[0]-x,AT[1]+f,AT[1]+g)))
    audit(obs)
    x = 21.9-BENCHES
    for load,start,ends in [((.45,1.39),(x,2.8,4),[(-1.30,4.60),(1.30,4.60)]),
                            ((1.11,.65),(x,3.40,8),[(0,5.95)])]:
        result = search(load,[(k,q) for k,q in obs if k!="tail" or load[0]==.45],start,{q:W(*q) for q in ends})
        for q,v in result.items():
            assert not isinstance(v,str),(load,q,v)
            print(load,q,v[:2])


if __name__=='__main__':
    o=obstacles('in'); b4=21.9-BENCHES; load={'finger, end first':(.45,1.39),'finger':(1.39,.45),'thumb':(1.11,.65)}
    audit(o+[('tail',(AT[0]-.84,AT[0]+.84,AT[1]+3.04,AT[1]+5.595))])
    stands={k:W(*v) for k,v in {'push, player side':(1.30,4.85),'screws, player side':(1.38,3.70),'finger post, player side':(1.30,4.45),'mat':(1.40,3.7),
        'push, far side':(-1.30,4.85),'screws, far side':(-1.38,3.70),'screws, far side, back':(-1.38,3.90),'finger post, far side':(-1.30,4.45),'mat, far side':(-1.40,3.7),'behind':(0,5.65)}.items()}
    for side in (-1,1):
        stands[f'outside stems {side:+d}']=W(side*1.44,3.70)
        stands[f'block screws {side:+d}']=W(side*1.30,4.60)
        stands[f'finger plug {side:+d}']=W(side*1.44,3.50)
        stands[f'finger screws {side:+d}']=W(side*1.44,3.85)
    for k,v in search((0,0),o,(b4,2.6,None),stands,.05,1).items(): print('empty handed ->',k,v if isinstance(v,str) else v[:2],flush=True)
    to={'player side, front':W(1.38,3.75),'behind':W(0,5.95)}
    hang={'left at -1.35':W(-1.35,4.6),'right at +1.35':W(1.35,4.6)}
    for side in (-1,1):
        hang[f'hang near glove {side:+d}']=W(side*1.30,4.60)
    for nm,l in load.items():
        for k,v in search(l,o,(b4,2.8,4) if 'end' in nm else (b4,2.15+.6+l[1],8),hang if 'end' in nm else to).items(): print(nm,'from workbench 4 ->',k,v if isinstance(v,str) else v[:2],flush=True)
