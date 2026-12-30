#!/usr/bin/env python3
"""The two elbow hoses and the elbow cable through the whole bend: how tight
each bend is and whether the line slides round it, the lengths cut, the centre
lines for a model and the gap to every neighbour. Metres, forearm axes.

    python3 lines_move.py          radii and cuts at every degree, with the refusals (quick)
    python3 lines_move.py table    writes lines-paths.csv, the centre lines at 0, 90 and 140 degrees
    python3 lines_move.py gaps     the smallest gap to every neighbour through the bend (minutes)
"""
import csv
import heapq
import math
from pathlib import Path
import sys

import kit
import armour_fit as armour
import elbow
import lines

NAMES = ("Return hose", "Pump hose", "Elbow cable")
POSES = (0, 90, 140)
STILL = .005          # a bend whose place along the line shifts less than this doesn't slide
# Shortest and longest working lengths of the follower springs, AR-377-B.
SPRING = (.0056, .0265)


def along(path):
    out = [0]
    for p,q in zip(path,path[1:]):
        out.append(out[-1]+math.dist(p,q))
    return out


def bend_table(i, bends=armour.BENDS, cut=None):
    """name: [least radius, sharpest turn, least and greatest place of its middle along the line]"""
    got = {}
    for a in range(0,141,5):
        path,named = armour.elbow_route(i,a,armour.travel(i,a,cut,bends),bends)
        s = along(path)
        way = [kit._unit([y-x for x,y in zip(p,q)]) for p,q in zip(path,path[1:])]
        for name,_,first,last in named:
            # Measured on the points themselves, not taken from the table.
            turns = [math.acos(min(1,kit._dot(way[j-1],way[j]))) for j in range(first,last+1)]
            least = min([math.dist(path[j-1],path[j+1])/2/math.sin(t)
                         for j,t in zip(range(first,last+1),turns) if t>1e-3]+[1])
            place = (s[first]+s[last])/2
            r,most,lo,hi = got.get(name,(1,0,9,0))
            got[name] = min(r,least),max(most,math.degrees(sum(turns))),min(lo,place),max(hi,place)
    return got


def tight(i, bends=armour.BENDS, cut=None):
    """Every bend the line slides round that is tighter than the shoes."""
    return [f"{NAMES[i]}: slides {1000*(hi-lo):.0f} mm round {name} at {1000*r:.0f} mm radius"
            for name,(r,turn,lo,hi) in bend_table(i,bends,cut).items()
            if hi-lo > STILL and r < armour.CARRIED-1e-6]


def short(i, cut):
    """What stops a line cut to this length from working through the whole bend."""
    for a in range(141):
        try:
            out = armour.travel(i,a,cut)
        except ValueError as why:
            return str(why)
        pin = armour.travel(1,a)
        for k in range(2):
            x = abs((.02 if i==1 else -.01 if i==2 else .02)+lines.SIDE[k]*(.119+out))
            if i==1 and not .080 < x-.012 < x+.012 < .560:
                return f"{NAMES[i]}: pin {k} leaves its track at {a} degrees"
            if i!=1:
                c = (-.01 if i==2 else .02)+lines.SIDE[k]*(.119+out)
                edge = .02+lines.SIDE[k]*(.119+pin+.006)
                stroke = lines.SIDE[k]*(c+lines.pocket(i,k)-edge)
                if not SPRING[0] < stroke < SPRING[1]:
                    return f"{NAMES[i]}: follower spring at {1000*stroke:.1f} mm at {a} degrees"
    return ""


def window(i):
    """Shortest and longest cut that works, to the millimetre."""
    cut = round(armour.CUTS[i]*1000)
    lo = next(c for c in range(cut,0,-1) if short(i,(c-1)/1000))
    hi = next(c for c in range(cut,9999) if short(i,(c+1)/1000))
    return lo,hi


def check():
    with open(PATHS,newline="",encoding="utf-8") as f:
        assert list(csv.reader(f))==stations(), "lines-paths.csv is out of date: run lines_move.py table"
    old = tuple(tuple((name,.055 if i==2 else .045) for name,_ in b) for i,b in enumerate(armour.BENDS))
    for i in range(3):
        faults = tight(i)+[why for why in [short(i,armour.CUTS[i])] if why]
        assert not faults, faults
        # The corner as it was drawn, on an otherwise good line, is refused.
        one = [tuple((n,old[i][0][1] if n=="saddle" else r) for n,r in b) for b in armour.BENDS]
        found = tight(i,one,armour.CUTS[i]+.036)
        assert len(found)==1 and " saddle " in found[0], found
        assert len(tight(i,old,armour.CUTS[i]+.036)) >= 3
        lo,hi = window(i)
        assert lo <= armour.CUTS[i]*1000 <= hi and short(i,(lo-1)/1000) and hi < 4650
        print(f"{NAMES[i]}: cut {armour.CUTS[i]*1000:.0f}, works from {lo} to {hi}. Refused: {found[0]}; {short(i,(lo-1)/1000)}")
        for name,(r,turn,a,b) in bend_table(i).items():
            print(f"   {name:13} radius {1000*r:4.0f}  turn {turn:4.0f}  slides {1000*(b-a):5.0f}")


def at(path, s, d):
    """The point this far along the line."""
    j = max(1,next((j for j,v in enumerate(s) if v>=d-1e-9),len(s)-1))
    k = (d-s[j-1])/(s[j]-s[j-1])
    return tuple(p+(q-p)*k for p,q in zip(path[j-1],path[j]))


def held(i, a):
    """Where along the cut the line is held or carried at this bend: [(what, from, to)]"""
    path = lines.run(i,a)
    s = along(path)
    named = {name:(first,last) for name,_,first,last in armour.elbow_route(i,a,armour.travel(i,a))[1]}
    link, back = elbow.carrier(a), elbow.pose(a)
    comb = [kit._mv(tuple(zip(*back[0])),[p-d for p,d in zip(armour.put(link,(lines.COMB[i],-.515,-t)),back[1])])
            for t in (3.006,3.054)]
    first = named["comb in"][1]
    out = [("comb",*(s[first]+math.dist(path[first],p) for p in comb))]
    if i != 2:
        lo,hi = named["bridge in"][1],named["bridge out"][0]
        spare = (math.dist(path[lo],path[hi])-.052)/2
        out[:0] = [("bridge",s[lo]+spare,s[hi]-spare)]
    out += [(name,s[named[name][0]],s[named[name][1]]) for name in ("saddle","upper shoe","lower shoe")]
    return [("upper end",0,(.016,.016,.287)[i])]+out+[("lower end",s[-1]-(.016,.016,.220)[i],s[-1])]


PATHS = Path(__file__).with_name("lines-paths.csv")


def stations():
    """One row for a place on the cut line: where that same place is at each bend."""
    rows = [["line","along_mm"]+[f"{v}_{a}" for a in POSES for v in "eft"]]
    for i in range(3):
        paths = [lines.run(i,a) for a in POSES]
        far = [along(p) for p in paths]
        assert all(abs(s[-1]-armour.CUTS[i])<1e-6 for s in far)
        for mm in [*range(0,round(armour.CUTS[i]*1000),20),round(armour.CUTS[i]*1000)]:
            row = [NAMES[i],str(mm)]
            for p,s in zip(paths,far):
                e,f,z = at(p,s,mm/1000)
                row += ["%.1f"%(1000*v+0) for v in (e,f,-z)]
            rows.append(row)
    return rows


def table():
    rows = stations()
    with open(PATHS,"w",newline="",encoding="utf-8") as f:
        csv.writer(f,lineterminator="\n").writerows(rows)
    print(len(rows)-1,"stations in",PATHS.name)
    for i in range(3):
        print(NAMES[i])
        for places in zip(*(held(i,a) for a in POSES)):
            print("|",places[0][0],"|"," | ".join(f"{1000*lo:.0f}–{1000*hi:.0f}" for _,lo,hi in places),"|")


# What each line is meant to touch or run through: its two ends, its own shoes
# and saddle, and the throats of the bridge and the comb.
SEATS = ({"AR-360-B","AR-360-C","AR-360-E","AR-360-F","AR-360-D"},)*2+(
         {"AR-360-A","AR-359-A","AR-359-B","AR-353","AR-356","AR-360-D"},)
# The cable runs down the middle of these two bores. Leave out the last 100 mm outside.
BORES = {"AR-252","AR-331"}


FLOOR = .040


class Near:
    """What lies within FLOOR of a line in one placed solid, in the solid's own axes."""
    def __init__(self, path, r, q):
        def meets(lo, hi, run):
            return [w for w in run if all(min(x,y)-r-FLOOR<=h and max(x,y)+r+FLOOR>=l
                                          for x,y,l,h in zip(*w,lo,hi))]
        run = meets(q.lo,q.hi,list(zip(path,path[1:])))
        self.run = [tuple(kit._mv(q.back,[x-o for x,o in zip(p,q.off)]) for p in w) for w in run]
        self.add = [g for g in q.piece.add if meets(g.lo,g.hi,self.run)] if run else []
        self.cut = [g for g in q.piece.cut if meets(g.lo,g.hi,self.run)] if run else []
        self.q = q

    def depth(self, p):
        v = max(g.depth(p) for g in self.add)
        for g in self.cut:
            v = min(v,-g.depth(p))
        return v

    def box(self):
        return [min(v) for v in zip(*(g.lo for g in self.add))],[max(v) for v in zip(*(g.hi for g in self.add))]

    def key(self):
        return tuple(round(v,6) for w in self.run for p in w for v in p)


def quick(q, r, best, tol=.001):
    """Least gap this could be, if under best. A solid's depth is never more than the
    true distance, so the real gap is this or more."""
    for a,b in q.run:
        todo = [(a,b)]
        while todo:
            a,b = todo.pop()
            half = math.dist(a,b)/2
            m = tuple((x+y)/2 for x,y in zip(a,b))
            v = -q.depth(m)-r
            best = min(best,v)
            if half > tol/2 and v-half < best-tol:
                todo += [(a,m),(m,b)]
    return best


def exact(q, r, best, tol=.0002):
    """(gap, where) between a round line and a solid, if under best: the smallest distance
    from any point of the solid, halving its box and dropping halves with nothing in them."""
    run = [(a,[y-x for x,y in zip(a,b)]) for a,b in q.run]
    def away(p):
        out = 9
        for a,u in run:
            k = min(1,max(0,kit._dot([y-x for x,y in zip(a,p)],u)/kit._dot(u,u)))
            out = min(out,math.dist(p,[x+k*y for x,y in zip(a,u)]))
        return out-r
    where,n,heap = None,0,[]
    def push(lo, hi):
        nonlocal best,where,n
        c = tuple((x+y)/2 for x,y in zip(lo,hi))
        half,deep = math.dist(lo,hi)/2,q.depth(c)
        if deep < -half:
            return
        d = away(c)
        if deep >= 0 and d < best:
            best,where = d,c
        if d-half < best-tol:
            n += 1
            heapq.heappush(heap,(d-half,n,lo,hi))
    push(*q.box())
    while heap and heap[0][0] < best-tol and n < 60000:
        _,_,lo,hi = heapq.heappop(heap)
        k = max(range(3),key=lambda j:hi[j]-lo[j])
        m = (lo[k]+hi[k])/2
        push(lo,[m if j==k else v for j,v in enumerate(hi)])
        push([m if j==k else v for j,v in enumerate(lo)],hi)
    if heap and heap[0][0] < best-.001:
        best = heap[0][0]          # out of patience: say what is certain
    return best,where and q.q.put(where)


def apart(p, q, best):
    """Least distance between two centre lines, if under best."""
    for a,b in zip(p,p[1:]):
        lo,hi = [min(v)-best for v in zip(a,b)],[max(v)+best for v in zip(a,b)]
        u = [y-x for x,y in zip(a,b)]
        for c,d in zip(q,q[1:]):
            if any(min(x,y)>h or max(x,y)<l for x,y,l,h in zip(c,d,lo,hi)):
                continue
            v = [y-x for x,y in zip(c,d)]
            w = [y-x for x,y in zip(c,a)]
            uu,uv,vv,uw,vw = kit._dot(u,u),kit._dot(u,v),kit._dot(v,v),kit._dot(u,w),kit._dot(v,w)
            det = uu*vv-uv*uv
            s = min(1,max(0,(uv*vw-vv*uw)/det)) if det > 1e-15 else 0
            t = min(1,max(0,(uv*s+vw)/vv))
            s = min(1,max(0,(uv*t-uw)/uu))
            best = min(best,math.dist([x+s*y for x,y in zip(a,u)],[x+t*y for x,y in zip(c,v)]))
    return best


def look(angles):
    """{(line, part): (gap, bend, where, exact)} over these bends, for all under FLOOR."""
    import lines_fit
    from frame_fit import gauge
    got,done,lows = {},set(),{}
    for a in angles:
        ctx,rigid = lines_fit.pose(a)
        paths = [lines.run(i,a) for i in range(3)]
        for i,path in enumerate(paths):
            r = lines.RADII[i]
            # From one radius inside each end, so that the round gauge stays within the cut.
            s = along(path)
            clear = [at(path,s,r),*(p for p,d in zip(path,s) if r<d<s[-1]-r),at(path,s,s[-1]-r)]
            outside = [p for p,d in zip(path,s) if .387<d<s[-1]-.320]
            for q in ctx+rigid+lines_fit.INSTALLED:
                name = q.key.split("@")[0]
                if name in SEATS[i] or name in (f"AR-{365+2*i}",f"AR-{366+2*i}"):
                    continue
                if name=="AR-361":
                    # The track and the two other saddles, without the line's own.
                    first = len(q.piece.add)-9+3*i
                    q = gauge(name,[g for j,g in enumerate(q.piece.add) if not 0<=j-first<3])
                near = Near(outside if i==2 and name in BORES else clear,r,q)
                # Much of each line and its neighbours stands still against the other.
                same = i,name,tuple(round(v,6) for v in q.piece.add[0].lo),near.key()
                if not near.add or same in done:
                    continue
                done.add(same)
                old = got.get((i,name),(FLOOR,))[0]
                least = quick(near,r,old)
                if least < .012:
                    # The exact search is slow: at every tenth degree, and wherever
                    # the quick bound comes nearer than it has yet.
                    if a%10 and least > lows.get((i,name),1)-.0002:
                        continue
                    lows[i,name] = min(least,lows.get((i,name),1))
                    best,where = exact(near,r,old)
                    if where:
                        got[i,name] = best,a,where
                elif least < old:
                    got[i,name] = least,a,()
            for j in range(i):
                old = got.get((i,NAMES[j]),(FLOOR,))[0]
                best = apart(paths[i],paths[j],old+r+lines.RADII[j])-r-lines.RADII[j]
                if best < old-1e-7:
                    got[i,NAMES[j]] = best,a,()
    return got


def gaps():
    """The nearest each line comes to everything around it: every degree, then every
    fifth of a degree on either side of the closest."""
    got = look(range(141))
    near = sorted({round(a+k/5,1) for _,a,_ in got.values() for k in range(-4,5) if k and 0<=a+k/5<=140})
    for key,found in look(near).items():
        if key not in got or found[0] < got[key][0]-1e-6:
            got[key] = found
    for (i,name),(best,a,where) in sorted(got.items(),key=lambda v:(v[0][0],v[1][0])):
        spot = " at e %.0f f %.0f t %.0f"%(1000*where[0],1000*where[1],-1000*where[2]) if where else ""
        print(f"{NAMES[i]:12} {name:14} {1000*best:6.1f} mm, bend {a:g}{spot}")
    assert min(found[0] for found in got.values()) > .0025, "A line comes too near its neighbour"


if __name__=="__main__":
    kit._turn()
    {"table":lambda: table(),"gaps":lambda: gaps()}.get((sys.argv+[""])[1],check)()
