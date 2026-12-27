"""How far a rib may stand out of the spine box's plates (runs boosters_spine_a and _b): a grid off each face against every piece at rest, on its way in, and the drop beam on its way up.

    python3 models/boosters/src/room.py          a map of every face in F: web 329, side plate 339, front 333, corners 335 and 340, shelf 336, rib 338; upper beam 341 and 347, top front plate 356
    python3 models/boosters/src/room.py 333out 335out .025   those alone, every 25 mm
    python3 models/boosters/src/room.py meets             the drawn pieces against all of that, piece by piece; what a bench built comes as a load (Sub.loads), its parts' own ways stay on the bench
It doesn't know what the plate itself passes on its own way in: whole.py ways and spine.py ask that.
"""
import os, sys, time
sys.dont_write_bytecode=True; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../design/torso/backpack/parts')); ARGS=sys.argv[1:]; sys.argv=['x']
import kit, whole, beam, spine
S=whole.subs(); H=(4,8,12,16,20,26,32)
BOX=((-.60,-2.40,12.70),(.60,-1.40,14.90))
class Q:                                        # one piece at one place on its way
    def __init__(s,q,o,why): s.q,s.o,s.why=q,o,why; s.lo=[q.lo[i]+o[i] for i in range(3)]; s.hi=[q.hi[i]+o[i] for i in range(3)]
    def has(s,p): return all(s.lo[i]<p[i]<s.hi[i] for i in range(3)) and s.q.depth([p[i]-s.o[i] for i in range(3)])>.0005
def pieces(skip,me,BOX=BOX):
    out=[]; pages=[g.id for g in S['spine'].pages]; when=pages.index(me.page)
    for n,s in S.items():
        if n in ('bell',): continue
        bench={g.id for g in s.pages if g.where=='bench'}
        for name,page,load,way in s.loads:                                    # what the bench built goes in as one thing
            out+=[a for q in load for o in kit._steps([*way,(0,0,0)]) for a in [Q(q,tuple(o),f'{q.key} with the {name}~')] if q.key not in skip and all(a.lo[k]<BOX[1][k] and a.hi[k]>BOX[0][k] for k in range(3))]
        for p in s.pieces:
            if p.pn in skip: continue
            for q in p.placed:
                for side in ((1,-1) if s.units==2 or n in whole.AXES else (1,)):
                    g=whole.in_place(n,q,side) if n in whole.AXES or s.units==2 else q
                    ofs=[(0,0,0)]
                    if n in ('gears','beam','lines') and p.page not in bench or n=='spine' and pages.index(p.page)>=when:      # what is in before the plate has gone by
                        w=[g.turn(o) for o in p.way]; ofs+=kit._steps(w) if w else []
                    if n=='beam' and p.pn not in getattr(beam,'MOVING_NOT',()): ofs+=[(0,0,.62*k/8) for k in range(1,9)]
                    for i,o in enumerate(ofs):
                        a=Q(g,o,p.pn+('' if i==0 else '~'))
                        if all(a.lo[k]<BOX[1][k] and a.hi[k]>BOX[0][k] for k in range(3)): out.append(a)
    return out
def face(pn,o,u,v,n,ur,vr,step=.025,skip=(),back=False):
    """free height over a face: o a point of it, u and v along it, n outward (robot metres); rows of v from the top, columns of u"""
    me=[p for p in S['spine'].pieces if p.pn==pn][0].placed[0]; at=lambda i,j,h: [o[k]+u[k]*i+v[k]*j+n[k]*h for k in range(3)]
    C=[at(i,j,h) for i in ur for j in vr for h in (0,.034)]; lo=[min(c[k] for c in C) for k in range(3)]; hi=[max(c[k] for c in C) for k in range(3)]
    W=[a for a in pieces({pn,*skip},next(p for p in S['spine'].pieces if p.pn==pn),(lo,hi)) if all(a.lo[k]<hi[k] and a.hi[k]>lo[k] for k in range(3))]; rows=[]; who={}
    for j in range(int((vr[1]-vr[0])/step+.5),-1,-1):
        z=vr[0]+j*step; row=''
        for i in range(int((ur[1]-ur[0])/step+.5)+1):
            y=ur[0]+i*step
            if me.depth(at(y,z,-.002))<=0: row+=' '; continue
            best=9
            for k,h in enumerate(H):
                q=at(y,z,h/1000); hit=next((a for a in W if a.has(q)),None)
                if hit: best=k; who[(k,hit.why)]=who.get((k,hit.why),0)+1; break
            row+='.' if best==9 else str(best)
        rows.append(f'{z:.3f} '+row)
    return rows,who
D=2**-.5; Y_,Z_=(0,1,0),(0,0,1)
F={'329in':('BP-329',(.21,0,0),Y_,Z_,(-1,0,0),(-2.35,-1.55),(12.74,14.86)),'329out':('BP-329',(.23,0,0),Y_,Z_,(1,0,0),(-2.35,-1.55),(12.74,14.86)),
   '339out':('BP-339',(.568,0,0),Y_,Z_,(1,0,0),(-2.20,-1.675),(13.10,14.80)),'339in':('BP-339',(.553,0,0),Y_,Z_,(-1,0,0),(-2.20,-1.675),(13.10,14.80)),
   '333out':('BP-333',(0,-1.535,0),(1,0,0),Z_,Y_,(0,.425),(13.00,14.02)),'333in':('BP-333',(0,-1.55,0),(1,0,0),Z_,(0,-1,0),(0,.425),(13.00,14.02)),
   '335out':('BP-335',(.43,-1.55,0),(D,-D,0),Z_,(D,D,0),(0,.174),(13.02,14.00)),'335in':('BP-335',(.4194,-1.5606,0),(D,-D,0),Z_,(-D,-D,0),(0,.174),(13.02,14.00)),
   '340out':('BP-340',(.463,-2.322,0),(D,D,0),Z_,(D,-D,0),(0,.127),(13.10,14.80)),'340in':('BP-340',(.463,-2.305,0),(D,D,0),Z_,(-D,D,0),(0,.127),(13.10,14.80)),
   '336up':('BP-336',(0,0,13.20),(1,0,0),Y_,Z_,(.235,.56),(-2.295,-1.785)),'336down':('BP-336',(0,0,13.18),(1,0,0),Y_,(0,0,-1),(.235,.56),(-2.295,-1.785)),
   '341out':('BP-341',(0,-1.70,0),(1,0,0),Z_,(0,-1,0),(0,2.35),(13.86,14.245)),'347out':('BP-347',(0,-1.51,0),(1,0,0),Z_,Y_,(0,2.35),(13.86,14.245)),
   '341in':('BP-341',(0,-1.688,0),(1,0,0),Z_,Y_,(0,2.35),(13.86,14.245)),'347in':('BP-347',(0,-1.53,0),(1,0,0),Z_,(0,-1,0),(0,2.35),(13.86,14.245)),
   '356out':('BP-356',(0,-1.535,0),(1,0,0),Z_,Y_,(0,.44),(14.24,14.80)),'356in':('BP-356',(0,-1.55,0),(1,0,0),Z_,(0,-1,0),(0,.44),(14.24,14.80)),
   '355rear':('BP-355-R',spine.lean(0,0,0),(1,0,0),(0,-.25/spine.K1,.38/spine.K1),(0,-.38/spine.K1,-.25/spine.K1),(0,.46),(0,.455)),'355side':('BP-355-R',spine.leanside(0,0,0),Y_,(.12/spine.K2,0,.38/spine.K2),(.38/spine.K2,0,-.12/spine.K2),(-2.25,-1.70),(0,.40)),
   '338up':('BP-338',(0,0,13.6675),(1,0,0),Y_,Z_,(.235,.56),(-1.925,-1.575)),'338down':('BP-338',(0,0,13.6525),(1,0,0),Y_,(0,0,-1),(.235,.56),(-1.925,-1.575))}
def meets(run='329 333 334 335 336 337 338 339 340'):
    """Every piece of the run at its place, right and left, against every other sub-assembly's pieces at rest, on their way in and with the beam on its way up."""
    mine=[(p,q) for p in S['spine'].pieces if p.pn[3:6] in run.split() for q in p.placed]; out={}; n=0
    for a in pieces({p.pn for p in S['spine'].pieces},mine[0][0]):
        for p,q in mine:
            if any(a.lo[k]>q.hi[k]-.001 or a.hi[k]<q.lo[k]+.001 for k in range(3)): continue
            n+=1; v=kit.meet(a.q,q,a.o,400)
            if v: k=(p.pn,a.why); out[k]=max(out.get(k,(0,)),(round(v*1000,1),[round((max(x,y)+min(z,w))/2,3) for x,y,z,w in zip(a.lo,q.lo,a.hi,q.hi)]))
    print(f'{n} pairs near each other, {len(out)} meet'); [print(' ',*k,*v) for k,v in sorted(out.items())]
if __name__=='__main__':
    if 'meets' in ARGS: raise SystemExit(meets())
    step=float(next((a for a in ARGS if a[0]=='.'),'.05'))
    print('free height: 0 under 4, 1 under 8, 2 under 12, 3 under 16, 4 under 20, 5 under 26, 6 under 32, . more')
    for k in [a for a in ARGS if a in F] or F:
        rows,who=face(*F[k],step); print(k,F[k][5],*rows,sorted(((c,H[h],pn) for (h,pn),c in who.items()),reverse=True)[:8],sep='\n')
