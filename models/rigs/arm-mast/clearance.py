"""The arm through its whole motion against tower, carriage and head in fine steps, then the smallest gaps.

    blender -b --factory-startup --python-exit-code 1 --python models/rigs/arm-mast/clearance.py [-- --dir DIR]

Every 5 mm of height, 1 degree of elbow and 1 degree of jaw, where check.py's `motion` takes coarse steps. Run it before
accepting a carriage or head. `--dir DIR` reads the GLBs from another folder.
"""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np
from mathutils import Vector

HERE = Path(__file__).resolve().parent; sys.dont_write_bytecode = True
s = spec_from_file_location("mast_check", HERE/"check.py"); c = module_from_spec(s); s.loader.exec_module(c)
argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
if "--dir" in argv: c.OUT = Path(argv[argv.index("--dir")+1]).resolve()
mast = c.arm_module(); REACH = .15                                     # gaps wider than this are not looked for


def poses(_):
    notches = [3.0]+[4.5+.25*i for i in range(14)]
    for i in range(1363):                                              # at most 0.7 degrees of tip from one to the next
        B = round(.99+.005*i, 3); tip = mast.raising(B)[0]
        st = dict(B=B, tip=tip, dog=0 if B in notches else 12, pin=-.05 if tip > .05 else 0)
        if B <= 3: yield st, "bare bone", ["bone"], 90
        if 3 <= B <= 4.5: yield st, "motors and ring", ["bone", "motors", "ring"], 90
        if B >= 4.5 and i % 2 == 0: yield st, "whole arm", mast.ALL, 90
        if B < 3.05: yield dict(st, jaw=80, handle=0), "empty head, jaws open", [], 90
    for el in range(100, -1, -1): yield dict(B=7.8 if el < 90 else 4.5, dog=12 if el < 90 else 0), f"elbow {el}", mast.ALL, el
    for j in range(81):
        yield dict(B=7.8, jaw=j, handle=-90*(1-j/80)), f"jaws {j}, top", mast.ALL, 0
        yield dict(B=.99, tip=90, jaw=j, handle=-90*(1-j/80), pin=-.05), f"jaws {j}, lying", ["bone"], 90


def gaps():
    """From the corners, edge middles and face middles of the arm (without ball and neck) to the machine's surface."""
    rig, near = c.Rig(), {}
    heights = [(round(.99+.02*i, 2), ["bone"], 90) for i in range(101)]
    heights += [(B, mast.ALL, el) for B, el in ((4.5, 90), (4.5, 100), (7.8, 90), (7.8, 45), (7.8, 0))]
    for B, parts, el in heights:
        tip = mast.raising(B)[0]; T = rig.pose(B=B, tip=tip, dog=12, pin=-.05 if tip > .05 else 0)
        F = c.move(0, 0, B) @ c.turn("x", tip)
        for part in parts:
            for name, A in c.arm_parts(mast, part, el).items():
                if name in ("ball", "neck") or not len(A): continue
                for side in (1, -1):                                   # the left arm's faces mirrored: both arms hang here
                    q = A*np.array((side, 1, 1.))
                    q = c.apply(F, np.concatenate([q.reshape(-1, 3), q.mean(1), (q+np.roll(q, -1, 1)).reshape(-1, 3)/2]))
                    for n, b in rig.bodies.items():
                        if b.model not in ("mast_carriage", "mast_head", "mast_tower", "kit on mast_head"): continue
                        if "tree" not in b.__dict__: b.tree = c.bvh(b.t)
                        tree = b.tree; r = c.apply(c.inverse(T[n]), q)
                        close = np.maximum(np.maximum(b.tlo.min(0)-r, r-b.thi.max(0)), 0).max(1) < REACH
                        for p in np.unique(r[close].round(4), axis=0):
                            d = tree.find_nearest(Vector(p), REACH)[3]
                            if d is not None and d < near.get((n, name), (9,))[0]: near[(n, name)] = (d, B, el)
    return sorted(near.items(), key=lambda kv: kv[1][0])


c.motion_poses = poses; bad = []; c.motion(bad.append)
print(f"## {len(bad)} clashes")
for x in bad[:12]: print("   ", x[:260])
for (n, name), (d, B, el) in gaps()[:10]: print(f"## gap {n} to {name}: {d*1000:.0f} mm at B {B}, elbow {el}")
print("## CLEAR" if not bad else "## TOUCHES")
if bad: sys.exit(1)
