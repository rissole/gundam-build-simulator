"""Could both manifolds be bolted on before their beam and cradle are lifted? Their accepted models are moved along those two lifts past everything that already stands there. `python3 design/legs/services/rides.py`"""
import json, struct
from common import *
FORK = "../../leg-3d02/output/leg-3d02-knee"            # the knee fork is in an older run
def nodes(glb):
    d = open(os.path.join(LEG, "output", glb+".glb"), "rb").read(); return sorted({n["name"] for n in json.loads(d[20:20+struct.unpack("<I", d[12:16])[0]])["nodes"] if "mesh" in n})
def there(*glbs):
    """Every piece of these models as its own mesh; a turned one can't be read here and is named."""
    out, left = {}, []
    for g in glbs:
        for n in nodes(g):
            if n.startswith(("H-", "W-")): continue
            try: out[n] = Mesh(g, n)
            except AssertionError: left.append(n)
    return out, left
def sweep(title, part, axis, far, others):
    pts = list({tuple(round(sum(t[j][i] for j in k)/len(k), 1) for i in range(3)) for t in part.tris for k in ((0,), (0, 1), (0, 1, 2))}); worst = {}
    boxes = {n: ([min(v[i] for t in m.tris for v in t) for i in range(3)], [max(v[i] for t in m.tris for v in t) for i in range(3)]) for n, m in others.items()}
    for s in range(0, far+1, 10):
        for p in pts:
            q = tuple(c+s*a for c, a in zip(p, axis))
            for n, m in others.items():
                lo, hi = boxes[n]
                if n not in worst and all(l < c < h for l, c, h in zip(lo, q, hi)) and m.inside(q) and m.off(q) > 1.5: worst[n] = (s, [round(c) for c in q])
    print(title, "CLEAR" if not worst else worst)
if __name__ == "__main__":
    o, left = there("shin-left", "spar-left", "knee-drive-left", FORK); print(len(o), "pieces; can't be read:", left)
    sweep("feed manifold on the cradle, lowered from behind:", Mesh("knee-crossover", "LG-505__001"), neg(Y), 900, o)
    o = {n: m for n, m in o.items() if not n.startswith(("LG-120", "LG-24"))}      # the beam and what is bolted to it move along
    sweep("knee manifold on the beam, lowered onto the fork:", Mesh("thigh-channel", "LG-500__001"), Z, 900, o)
