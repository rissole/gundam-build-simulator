"""Plant faults on each guard edge allowed to recede at the foot.
Run with blender -b --factory-startup --python-exit-code 1 -P models/head/src/guard_faults.py
"""
import sys
sys.path.insert(0, 'models/head/src')
from head import *

r = Run('head_guards')
r.bare = False
for pn, faces in design.ENDED.items():
    if pn not in r.parts:
        continue
    p = r.parts[pn]
    for way, limit in faces.items():
        axis = 'XYZ'.index(way[1])
        sign = 1 if way[0]=='+' else -1
        end = (sign*points(p.solid)[:,axis]).max()+sign*p.at[axis]
        for local in (False,True):
            if local and not any(depth==limit for _,_,depth in design.STEPPED.get(pn,())):
                continue
            bounds = [[-2,2],[-2,2],[15,18]]
            bounds[axis][0 if sign==1 else 1] = sign*(end-limit-.001)
            if local:
                bounds[1-axis] = [.15,.45] if axis else [-.25,.25]
            mesh = p.solid.copy()
            boolean(mesh,[r.solid('box',*sum(bounds,[]),on=r[pn])],'DIFFERENCE')
            want = ('back from' if local else 'short of')+' its drawn size facing '+way
            faults = r.check(pn,mesh)
            assert any(want in fault for fault in faults), (pn,want,faults)
            print('refused',pn,want)
