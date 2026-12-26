"""The hoist's eyes and the crane's magnets on the real models: python3 design/torso/chest/parts/eyes_on_models.py FOLDER [CH-222 ...]
FOLDER holds the exported chest_*.glb, each part standing at its place in the robot (x, z, -y). For every copy of a part that hangs on eyes it looks along each eye:
steel under 84 % of its foot or more (on the edge of a plate it looks over a little on either side), steel as deep as the thread and 4 mm more all round it. Then it turns each copy back into the first one's place: every thread a number needs, whichever way up the copy hangs.
kit.py's shapes can be fuller than the models (a recess cast for looks); this is the check on the steel that is really there. Run it again when a model comes back.
A magnet: 75 % of its face or more on one plane, steel under its middle (a bolt hole may be there), nothing of the part in its place, the load's middle between the magnets. It prints the places in the part's own frame, as its GLB has it: x, y up, z."""
import glob, json, math, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
FLANGE = {12: .015, 16: .0175, 24: .025}                    # radius of an eye's foot, DIN 580
BORNE = .84                                                 # the least share of its foot, its own thread counted in, that must stand on steel; CH-367's edge, 25 wide, has 0.85 and is accepted
def models(folder):
    """name of a copy: (triangles in the robot's axes, its place, how it is turned)"""
    out = {}
    for f in sorted(glob.glob(os.path.join(folder, "*.glb")), key=os.path.getmtime, reverse=True):      # a part in two files: the newer one
        b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20+n]); data = b[28+n:]
        def read(i, j=j, data=data):
            a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; at = v.get("byteOffset", 0)+a.get("byteOffset", 0); k = {"SCALAR": 1, "VEC3": 3}[a["type"]]; t, w = {5121: ("B", 1), 5123: ("H", 2), 5125: ("I", 4), 5126: ("f", 4)}[a["componentType"]]; step = v.get("byteStride", k*w)
            return [struct.unpack_from(f"<{k}{t}", data, at+q*step) for q in range(a["count"])]
        for nd in j["nodes"]:
            if "mesh" not in nd or nd.get("name", "") in out: continue
            t = nd.get("translation", (0, 0, 0)); x, y, z, w = nd.get("rotation", (0, 0, 0, 1)); s = nd.get("scale", (1, 1, 1))
            R = ((1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)), (2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)), (2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y))); tris = lambda nd=nd, read=read, R=R, t=t, s=s, j=j: _tris(j, nd, read, R, t, s)
            out[nd["name"]] = (tris, t, R)
    return out
def _tris(j, nd, read, R, t, s):
    out = []
    for m in j["meshes"][nd["mesh"]]["primitives"]:
        P = []
        for v in read(m["attributes"]["POSITION"]): v = [a*b for a, b in zip(v, s)]; g = [sum(R[i][k]*v[k] for k in range(3))+t[i] for i in range(3)]; P.append((g[0], -g[2], g[1]))
        I = [i[0] for i in read(m["indices"])]; out += [(P[a], P[b], P[c]) for a, b, c in zip(I[::3], I[1::3], I[2::3])]
    return out
def steel(tris, at, look):
    """The stretches of steel along a line through `at`, seen from the side the eye stands on: [(from, to)] as heights along `look`."""
    k = max(range(3), key=lambda i: abs(look[i])); s = look[k]; u, v = [i for i in range(3) if i != k]; x, y = at[u]+1.3e-5, at[v]+.7e-5; hits = []
    for a, b, c in tris:
        d = (b[u]-a[u])*(c[v]-a[v])-(c[u]-a[u])*(b[v]-a[v])
        if abs(d) < 1e-14: continue
        p = ((b[u]-x)*(c[v]-y)-(c[u]-x)*(b[v]-y))/d; q = ((c[u]-x)*(a[v]-y)-(a[u]-x)*(c[v]-y))/d
        if p >= 0 and q >= 0 and p+q <= 1:
            n = d if k != 1 else -d; hits.append((s*(p*a[k]+q*b[k]+(1-p-q)*c[k]), 1 if n*s > 0 else -1))
    hits.sort(key=lambda h: (-h[0], -h[1])); out, deep, top = [], 0, 0
    for h, w in hits:
        if deep == 0 and w > 0: top = h
        deep += w
        if deep == 0: out.append((top, h))
    return [(a, b) for i, (a, b) in enumerate(out)]
def tried(tris, at, look, d):
    """What is wrong under one eye, or nothing; and the height of its face."""
    k = max(range(3), key=lambda i: abs(look[i])); u, v = [i for i in range(3) if i != k]; need = kit.EYE[d][1]+.004
    def ray(r, a): p = list(at); p[u] += r*math.cos(a*math.pi/4); p[v] += r*math.sin(a*math.pi/4); return steel(tris, p, look)
    near = [ray(d/2000+.004, i) for i in range(8)]                # not in the middle: there the thread may be cut already
    if any(not s for s in near): return "no steel beside its thread", None
    face = max(s[0][0] for s in near); thick = min(face-s[0][1] for s in near); foot = [ray(math.sqrt((d/2000)**2+(FLANGE[d]**2-(d/2000)**2)*(i+.5)/120), i*3.0557) for i in range(120)]      # evenly over the ring its foot covers
    held = 1-(1-sum(bool(s) and abs(s[0][0]-face) < .001 for s in foot)/len(foot))*(1-(d/2000/FLANGE[d])**2)
    return "; ".join([f"steel bears only {100*held:.0f} % of its foot"]*(held < BORNE)+[f"steel only {1000*thick:.0f} mm deep, {1000*need:.0f} needed"]*(thick < need)), face*look[k]
def middle(tris):
    V, c = 0, [0, 0, 0]
    for a, b, d in tris:
        v = (a[0]*(b[1]*d[2]-b[2]*d[1])-a[1]*(b[0]*d[2]-b[2]*d[0])+a[2]*(b[0]*d[1]-b[1]*d[0]))/6; V += v
        for i in range(3): c[i] += v*(a[i]+b[i]+d[i])/4
    return [v/V for v in c]
def borne(tris, at, look, n=24):
    """The share of a magnet's face on steel, the share of its middle 40 mm, and whether something of the part stands in its place."""
    k = max(range(3), key=lambda i: abs(look[i])); u, v = [i for i in range(3) if i != k]; h = at[k]*look[k]; s = kit.MAGNET[0]; near = [t for t in tris if all(min(p[i] for p in t) < at[i]+s/2 and max(p[i] for p in t) > at[i]-s/2 for i in (u, v))]; on = mid = 0; over = False
    for i in range(n):
        for j in range(n):
            p = list(at); p[u] += s*((i+.5)/n-.5); p[v] += s*((j+.5)/n-.5); g = steel(near, p, look); yes = any(abs(a-h) < .0012 for a, _ in g); on += yes; mid += yes and n//3 <= i < n-n//3 and n//3 <= j < n-n//3; over |= any(a > h+.0012 and b < h+kit.MAGNET[1]+.10 for a, b in g)
    return on/n/n, mid/(n-2*(n//3))**2, over
def magnets(M, subs, only=()):
    bad = 0
    for p in [p for s in subs for p in s.pieces+s.lefts]:
        pn = kit.short(p.pn); e = kit.magnets_of(pn); mine = sorted(n for n in M if n.split("__")[0] == pn); seen = {}
        if not e or only and pn not in only: continue
        if not mine: print(f"{pn} {p.name}: no model"); continue
        for n in mine:
            tris, t, R = M[n][0](), *M[n][1:]; c = middle(tris); q = min(p.placed, key=lambda q: math.dist([(a+b)/2 for a, b in zip(q.lo, q.hi)], c)); at = [tuple(v*f+o for v, f, o in zip(a, q.flip, q.off)) for a in e[1]]; look = tuple(a*f for a, f in zip(e[0], q.flip)); k = max(range(3), key=lambda i: abs(look[i])); flat = [i for i in range(3) if i != k]; got = [borne(tris, a, look) for a in at]
            off = math.dist([sum(a[i] for a in at)/len(at) for i in flat], [c[i] for i in flat]); wrong = [f"{100*s:.0f} % of a face on steel" for s, _, _ in got if s < kit.MAGNET[2]]+["a recess under its middle" for _, m, _ in got if m < .6]+["something of the part in its place" for *_, o in got if o]+[f"{1000*off:.0f} mm off the middle of the weight"]*(off > kit.MAGNET[3]+.0005); bad += bool(wrong)
            if wrong: print(f"  FAIL {n}: {'; '.join(wrong)}")
            own = tuple(sorted(tuple(round(sum(R[j][i]*((a[0], a[2], -a[1])[j]-t[j]) for j in range(3)), 3)+0. for i in range(3)) for a in at)); seen.setdefault(own, []).append((n[-3:], min(s for s, *_ in got), off))
        print(f"{pn} {p.name}: "+"; ".join(f"{'+'.join(c for c, *_ in v)} own frame {' / '.join(' '.join('%.3f' % x for x in a) for a in own)}, {100*min(s for _, s, _ in v):.0f} % borne, {1000*max(o for *_, o in v):.0f} mm off" for own, v in seen.items()))
    return bad
def units(M):
    """The finished units' magnets on the parts under them; whole.py's `flown` has the middle of their weight."""
    bad = 0
    for _, page, name, many, _, how, _, host, at, _ in kit.UNITS:
        for s in (1, -1)[:many]*(how == "magnet"):
            on = [n for n in M if n.split("__")[0] in [h.replace("-R", "-L") if s < 0 else h for h in host]]; tris = [t for n in on for t in M[n][0]()]; got = [borne(tris, (s*a[0], *a[1:]), (0, 0, 1)) for a in at]; wrong = any(g[0] < kit.MAGNET[2] or g[1] < .6 or g[2] for g in got); bad += wrong
            print(f"{'  FAIL ' if wrong else ''}{name}{' (left)' if s < 0 else ''}, {page}: "+", ".join(f"{100*g[0]:.0f} %{' something in its place' if g[2] else ''}" for g in got)+" of each magnet's face borne")
    return bad
def main(folder, only=()):
    M = models(folder); import base, skeleton, neck; bad = magnets(M, (base.SUB, skeleton.SUB, neck.SUB), only)+(0 if only else units(M))
    for s in (base.SUB, skeleton.SUB, neck.SUB):
        for p in s.pieces+s.lefts:
            pn = kit.short(p.pn); e = kit.EYES.get(kit.eyed(pn))
            if not e or only and pn not in only and kit.eyed(pn) not in only: continue
            _, d, look, pts = e; top = max(a.hi[2] for a in p.add); mine = sorted(n for n in M if n.split("__")[0] == pn); need = {}
            if not mine: print(f"{pn} {p.name}: no model"); continue
            seen = [tuple(v*f+o for v, f, o in zip((*t[:2], top if len(t) < 3 else t[2]), q.flip, q.off)) for q in p.placed for t in pts]; G = {n: (M[n][0](), M[n][1], M[n][2]) for n in mine}; first = G[mine[0]]
            for n, (tris, t, R) in G.items():
                lo, hi = [min(v[i] for a in tris for v in a) for i in range(3)], [max(v[i] for a in tris for v in a) for i in range(3)]; own = [a for a in seen if all(lo[i]-.02 < a[i] < hi[i]+.02 for i in range(3))]
                if len(own) != len(pts): bad += 1; print(f"  FAIL {n}: {len(own)} of its {len(pts)} eyes stand on it")
                for a in own:
                    wrong, face = tried(tris, a, look, d); bad += bool(wrong); k = max(range(3), key=lambda i: abs(look[i])); b = list(a); b[k] = face if face is not None else a[k]
                    if wrong: print(f"  FAIL {n}, eye at {' '.join('%.3f' % v for v in a)}: {wrong}")
                    back = lambda v, o: [sum(R[j][i]*((v[0], v[2], -v[1])[j]-(t[j] if o else 0)) for j in range(3)) for i in range(3)]; g = back(b, True); w = back(look, False)      # where that thread is on the part itself, and then on the first copy
                    f = [sum(first[2][i][j]*g[j] for j in range(3))+first[1][i] for i in range(3)]; h = [sum(first[2][i][j]*w[j] for j in range(3)) for i in range(3)]; key = (*(round(v, 3)+0. for v in (f[0], -f[2], f[1])), *(round(v)+0 for v in (h[0], -h[2], h[1]))); need.setdefault(key, []).append(n[-3:])
            print(f"{pn} {p.name}: M{d}, threads in {mine[0]}'s place: "+"; ".join(f"{' '.join('%.3f' % v for v in k[:3])} looking {' '.join(map(str, k[3:]))} ({'+'.join(dict.fromkeys(v))})" for k, v in sorted(need.items())))
    print("  All eyes and magnets stand on steel." if not bad else f"  {bad} wrong"); return bad
if __name__ == "__main__": sys.exit(bool(main(sys.argv[1], sys.argv[2:])))
