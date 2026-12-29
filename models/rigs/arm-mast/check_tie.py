"""Check the finished bar, both locks, moving holders and the loaded left upright."""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0,str(HERE))
import check as C
from check_hooks import Thing, cut, mesh, UP
import check_hold as H

SPEC = json.loads((HERE/"tie_spec.json").read_text())
travel = SPEC["travel"]
zero = np.zeros(3)


def storage():
    return {
        "rack": ("tie_rack",np.eye(4)),
        "low": ("end_seat",C.move(-.74,-1.54,1.05) @ C.turn("h",180)),
        "high": ("end_seat",C.move(-.74,-1.54,1.80) @ C.turn("h",180)),
        "outer": ("bar_holder",C.move(-.9025,-1.73,2.32-1.4796)),
        "inner": ("bar_holder",C.move(-.8475,-1.73,2.32-1.4796)),
        "front": ("cuff_pin_front",C.move(-.775,-1.58,2.42-.47) @ UP),
        "rear": ("cuff_pin_rear",C.move(-.775,-1.47,2.42-.32) @ UP)
    }


def triangles(name,T=np.eye(4),moves=None):
    return np.concatenate([C.apply(T @ (moves or {}).get(n,np.eye(4)),t)
                           for n,(t,_) in mesh(C.OUT/(name+".glb")).items()])


def test(bad):
    def compare(a,b,d=zero,must=False):
        hit = cut(a,b,np.array(d))
        if hit and not must: bad(f"{a.name} cuts {b.name} at {C.fmt(hit[1])}, offset {C.fmt(d)}")
        if not hit and must: bad(f"{a.name} fails to hold {b.name}")
        return hit
    bar = Thing("bar",triangles("tie_bar"))
    for x,r in [(.015,.035),(.20,.05),(2,.05),(2.145,.035)]+[(x,.08) for x in np.arange(.70,1.41,.025)]:
        for a in np.arange(0,360,15) if r!=.035 else (0,180):
            d = C.turn("x",a)[:3,1]
            distance = bar.tree.ray_cast((x,0,0),tuple(d))[3]
            if distance is None or abs(distance-r)>.0006: bad(f"bar radius at {x}, {a} degrees: {distance}"); break
    for x,sign in ((.04,-1),(2.12,1)):
        pose = C.move(x,0,0) @ C.turn("h",90-90*sign)
        free = {"Pin":C.move(0,0,travel["Pin"])}
        loose = Thing("released seat",triangles("end_seat",pose,free))
        home = Thing("locked seat",triangles("end_seat",pose))
        for i in range(19):
            if compare(loose,bar,(sign*i*.005,0,0)): break
        compare(home,bar)
        compare(home,bar,(sign*.004,0,0),True)
        compare(Thing("inverted",triangles("end_seat",pose @ C.turn("x",180),free)),bar,must=True)
        tip = mesh(C.OUT/"end_seat.glb")["Pin"][0][...,2].max()
        if abs(tip+.025)>.0002: bad("short seat pin")
    parts = mesh(C.OUT/"bar_holder.glb")
    def swing(node,a):
        at = np.array(SPEC["models"]["bar_holder"]["nodes"][node]["at"])
        return C.apply(C.move(*at) @ C.turn("x",a) @ C.move(*-at),parts[node][0])
    catch = Thing("catch",swing("Catch",0))
    compare(Thing("jaw at ten degrees",swing("Jaw",-10)),catch,must=True)
    for x in (.24,1.99):
        for angle in range(0,travel["Jaw"]-1,-5):
            jaw = swing("Jaw",angle)
            out = swing("Catch",travel["Catch"])
            if compare(Thing("jaw",jaw),Thing("released catch",out)): break
            holder = Thing("holder",np.concatenate([parts["Holder"][0],jaw,out]))
            if compare(holder,bar,(x,0,0)): break
        else:
            for i in range(1,41):
                if compare(holder,bar,(x,0,i*.005)): break
    stored = {n:Thing(n,triangles(m,T)) for n,(m,T) in storage().items()}
    fixed = [Thing(n,triangles(n)) for n in ("mast_tower","mast_step","mast_hooks","elbow_hold_l")]
    fixed.append(Thing("collar",triangles("ram_collar",C.move(-.85,-1.17,1.63) @ C.turn("h",180))))
    for n,p in stored.items():
        for other in fixed+list(stored.values()):
            if other is not p: compare(p,other)
        if n=="rack": continue
        take = p
        if n in ("low","high"):
            m,T = storage()[n]
            take = Thing("unlocked "+n,triangles(m,T,free))
        lift = {"front":.48,"rear":.33}.get(n,0)
        route = [(0,0,z) for z in np.arange(0,lift,.005)]+[(-i*.005,0,lift) for i in range(81)]
        for other in fixed+list(stored.values()):
            if other is p or (n=="inner" and other.name=="outer"): continue
            for d in route:
                if compare(take,other,d): break
    # The left hold is checked in mirrored mast coordinates.
    _,P,_ = H.read("elbow_hold_l",C.OUT,[])
    bodies = H.Bodies(P,True)
    for label,state,_ in H.journey():
        W = H.pose(**state)
        for n in bodies.P:
            if n=="Hold": continue
            t = bodies.at(W,n)*[-1,1,1]
            for item in stored.values():
                if (t.max((0,1))<item.lo).any() or (t.min((0,1))>item.hi).any(): continue
                if C.bvh(t).overlap(item.tree): bad(f"{n} strikes {item.name} {label}"); return


if __name__=="__main__":
    errors = []
    C.SPEC["models"].update(SPEC["models"])
    for name in SPEC["models"]:
        print(name,C.check_model(name,lambda msg:errors.append(name+" "+msg)))
    test(errors.append)
    for e in dict.fromkeys(errors): print("FAULT",e)
    if errors: raise SystemExit(1)
    print("ALL PASS")
