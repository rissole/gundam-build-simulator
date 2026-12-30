"""Arm shell paths, guide transfer and driver clearance. Called by shells.py."""
import math

import kit
from kit import rod, turned
import frame_fit as fit
import wrist
from wrist import X, Y, Z, O, add, scale
import services_fit as service


def check_span(s, a, b, text, d=O, budget=85):
    for q in a:
        for p in b:
            if (q.key,p.key) in s:
                continue
            if any(q.hi[i]+d[i]<p.lo[i]+kit.TOL or q.lo[i]+d[i]>p.hi[i]-kit.TOL
                   for i in range(3)):
                continue
            hit=kit.meet(q,p,d,budget)
            if hit:
                print(f"FAIL {text} {q.key} into {p.key} by {1000*hit:.2f} mm at {d}",flush=True)
                s.add((q.key,p.key))


def bodies():
    import elbow
    import ram
    import cooler
    import tray
    import wram
    import palm
    import thumb
    fixed=elbow.moving(90)+ram.moving(90)
    upperbase=fit.FRAME+[service.PAD]
    lower=fit.parts(cooler.SUB)+fit.parts(tray.SUB)+wram.moving(0,0,0)+fit.parts(wrist.SUB)
    hand=fit.parts(palm.SUB)+fit.parts(thumb.SUB)
    return fixed,upperbase,lower,hand


def access(g,s,fixed,upperbase,lower,hand):
    import elbow
    lowerbase = upperbase+service.local_at(90,fixed+g.upper())
    upperwork = fixed+[p.moved(elbow.pose(90)) for p in upperbase]
    early = {"clamp","clampbars","clampbolts"}
    tag = lambda x: x.split("@")[0]
    built=[]
    shafts=0
    for page in g.pages:
        for p in g.SUB.on(page):
            if p.group=="upper":
                there=upperwork
            elif page.id in early:
                there=lowerbase
            else:
                there=lowerbase+lower+hand
            for q in p.placed:
                if p.pn.startswith("AR-") and p.group in ("first","second","skirt","outer","inner"):
                    for d in kit._steps([q.turn(a) for a in p.way]):
                        check_span(s,[q],there,"approach",d)
                if p.pn.startswith("H-") or p.pn.startswith("C-"):
                    shafts+=1
                    size=int(tag(p.pn)[2:4])
                    head,thread=p.add
                    d=kit._unit(tuple(b-a for a,b in zip(p.way[0],O)))
                    pos=q.put(tuple((a+b)/2 for a,b in zip(head.lo,head.hi)))
                    axis=q.turn(d)
                    # Reach from the outside of the head with a straight bit.
                    root=add(pos,scale(axis,-size*.0005))
                    probe=fit.gauge(q.key+" bit",[rod(root,scale(axis,-1),.135,size*.00060)])
                    check_span(s,[probe],built+there,"driver",budget=140)
                built.append(q)
    print(shafts,"screw approaches with a 135 mm straight driver")


def swing(g,s,stationary):
    slides=g.parts(["latch"])
    rigid=g.parts(["inner","outer"])
    for i in range(21):
        shift=scale(g.U,-.076*i/20)
        check_span(s,slides,rigid,"latch stroke",shift,180)
    poses=0
    slide_open=[p.moved(shift) for p in slides]
    for i in range(23):
        angle=i*2
        inside=g.door(-1,angle)+[p.moved(turned((-g.HINGE,g.F,0),Z,angle)) for p in slide_open]
        outside=g.door(1,angle)
        check_span(s,inside,stationary+outside,"inner swing")
        check_span(s,outside,stationary,"outer swing")
        poses+=1
    print(poses,"paired opening angles to 44 degrees and 21 runner poses")


def slide(g,s,stationary):
    stations=sorted({i*.029 for i in range(21)}|{.190,.380})
    for d in stations:
        moving=g.forearm(d)
        groups=[[q for q in moving if q.piece.group==name] for name in ("skirt","second","first","springs","pins")]
        fixed=stationary+g.parts(["inner","outer","latch","locks"])
        for group in groups:
            check_span(s,group,fixed,f"withdrawal {d:.3f}",budget=100)
            fixed+=group
    print(len(stations),"stations for both shutters, eight carriage shoes and the skirt")


def covers(g,s,stationary):
    # Withdraw service pieces after removing their own locks. Keep all
    # other fittings in place, including the runner at its closed stop.
    closed=g.forearm()
    for part,fastener in ((g.lid,"skinlid"),(g.hatch,"skinhatch"),(g.trim,"skinband")):
        fixed=stationary+[q for q in closed if q.piece!=part and fastener not in q.key]
        for q in part.placed:
            for i in range(21):
                check_span(s,[q],fixed,"cover removal",q.turn(scale(part.way[0],i/20)),180)
    print("21 removal positions for both covers and each half ring")


def check(g):
    seen=set()
    fixed,upperbase,lower,hand=bodies()
    covers(g,seen,upperbase+lower+hand)
    access(g,seen,fixed,upperbase,lower,hand)
    stationary=g.parts(["guard"])+upperbase+lower+hand
    # The shoes, studs and final apron buttons go on after closing.
    before=[q for q in g.parts(["skirt","first","second"]) if q.piece.page not in ("shoes","studs","outerbolts")]
    swing(g,seen,stationary+before+g.keys(0,True))
    slide(g,seen,stationary)
    seats(g,seen)
    assert not seen, seen


def threads(g):
    done=[]
    count=0
    bad=[]
    for page in g.pages:
        for p in g.SUB.on(page):
            for q in p.placed:
                if p.pn.startswith(("H-","C-")):
                    diameter=int(p.pn[2:4])*.001
                    length=int(p.pn[4:7])*.001
                    d=q.turn(kit._unit(scale(p.way[0],-1)))
                    head=p.add[0]
                    mid=q.put(tuple((a+b)/2 for a,b in zip(head.lo,head.hi)))
                    face=add(mid,scale(d,diameter/2))
                    _,u,v=kit._basis(d)
                    locations=[]
                    for depth in (.002,length-.005):
                        at=add(face,scale(d,depth))
                        annulus=[add(at,scale(w,.0008+diameter/2))
                                 for w in (u,v,scale(u,-1),scale(v,-1))]
                        near=[r for r in done if all(r.lo[i]-.001<=at[i]<=r.hi[i]+.001 for i in range(3))]
                        if any(r.depth(at)>.0001 for r in near):
                            bad.append((q.key,at,"blocked"))
                        locations.append({r.key for r in near if all(r.depth(a)>0 for a in annulus)})
                    count+=1
                    if any(not x for x in locations):
                        bad.append((q.key,face,locations))
                done.append(q)
    print(count, "screw seats and taps probed.",flush=True)
    for item in bad:
        print("FAIL bearing",item,flush=True)
    assert not bad


def seats(g,seen):
    import elbow
    import ram
    hooks = [q for q in g.parts(["guard"]) if q.key=="AR-725"]
    for angle in range(0,141,5):
        work=[q.moved(elbow.pose(angle)) for q in hooks]
        check_span(seen,work,elbow.moving(angle)+ram.moving(angle)+g.upper(),
                   f"rail stop {angle}",budget=200)
    for sign in (-1,1):
        point=(sign*.207,0,-3.755)
        assert any(q.depth(add(point,(0,0,-.001)))>0 for q in fit.FRAME)
        assert any(q.depth(add(point,(0,0,.001)))>0 for q in hooks)
    seats=[g.spine.placed[0],g.doors[-1].placed[0]]
    for d in (0,.58):
        pins=g.keys(d,False)[:4]
        assert len(pins)==4
        check_span(seen,pins,seats,"engaged")
        for q in pins:
            centre=add(q.off,q.turn((0,.855,0)))
            assert q.depth(centre)>.005
            assert any(p.depth(add(centre,(.011,0,0)))>.001 for p in seats)
        assert all(any(kit.meet(q,p,(0,0,.05)) for p in seats) for q in pins)
    print("Both rail shoulders through 29 bends, four locking pins at both stops")
