"""Pictures of mast_glove.py: python3 -B design/game/rig-redesign/mast_glove.py pictures. Plain blocks, not the look."""
import math, os
import mast as M, mast_glove as G
from PIL import Image, ImageDraw
F = M.K.F if hasattr(M.K, "F") else None
YEL, PAD, IRON, WHITE, SLATE, INK = (246, 173, 34), (44, 47, 52), (104, 108, 114), (226, 219, 206), (93, 106, 120), (32, 36, 42)
COL = {"slate": SLATE, "graphite": PAD}
def faces(q, c):
    m = [sum(p[i] for p in q)/8 for i in range(3)]; out = []
    for a in range(3):
        b, d = [i for i in range(3) if i != a]
        for hi in (0, 1): out.append(([q[(hi << a) | k] for k in (0, 1 << b, (1 << b) | (1 << d), 1 << d)], c, m))
    return out
def halves(q, u=.45): return [G.mix(q[i & 6], q[i | 1], (0, u)[i & 1]) for i in range(8)], [G.mix(q[i & 6], q[i | 1], (u, 1)[i & 1]) for i in range(8)]     # palm side, back side
def hand(blocks, back, front):
    out = []
    for n, q in blocks:
        if n == "sleeve": out += faces(q, PAD); continue
        a, b = halves(q); out += faces(a, front)+faces(b, PAD if n.endswith("C") or n == "TB" else back)
    return out
def box(c, d, col): return faces(G.cube([c[i]-d[i]/2 for i in range(3)], [c[i]+d[i]/2 for i in range(3)]), col)
def loom(a, b, sag, n=14, r=.012):
    p = [tuple(a[i]+(b[i]-a[i])*t/n-(sag*4*(t/n)*(1-t/n) if i == 2 else 0) for i in range(3)) for t in range(n+1)]
    return [f for u, v in zip(p, p[1:]) for f in faces([tuple((u, v)[k & 1][i]+((0, 0, 0), (0, r, r))[1][i]*(1 if (k >> (1 if i == 1 else 2)) & 1 else -1) for i in range(3)) for k in range(8)], PAD)]
def robot(m, s, bar): return hand([(n, [G.robot(v) for v in q]) for n, q in G.hand(m, s, bar, m if bar else 0)], WHITE, IRON)+M.arm(["bone", "motors", "ring", "lower", "link", "spine", "upper", "wrist", "shells"]+(["tie"] if bar else []), 4.5)+M.RIG(4.5)
stand = lambda side=-1: [f for c, d, n in G.stand(side) for f in box(c, d, COL[n])]
def shot(fs, eye, aim, wide, size, floor=(168, 172, 178)):
    W, H = size[0]*2, size[1]*2; im = Image.new("RGB", (W, H), (205, 210, 216)); d = ImageDraw.Draw(im)
    f = [a-b for a, b in zip(aim, eye)]; n = math.hypot(*f); f = [v/n for v in f]; r = (f[1], -f[0], 0); k = math.hypot(*r); r = tuple(v/k for v in r); u = (r[1]*f[2]-r[2]*f[1], r[2]*f[0]-r[0]*f[2], r[0]*f[1]-r[1]*f[0]); z = W/2/math.tan(math.radians(wide/2))
    dot = lambda a, b: sum(x*y for x, y in zip(a, b))
    d.rectangle([0, H/2+z*math.tan(math.asin(-f[2])*-1) if abs(f[2]) < .9 else 0, W, H], fill=floor); todo = []
    for face in fs:
        pts, col = face[0], face[1]; v = [[a-b for a, b in zip(p, eye)] for p in pts]; c = [(dot(p, r), dot(p, u), dot(p, f)) for p in v]
        if min(p[2] for p in c) < .04: continue
        a, b = [q-p for p, q in zip(pts[0], pts[1])], [q-p for p, q in zip(pts[0], pts[2])]; nrm = (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]); L = math.hypot(*nrm) or 1
        mid = [sum(p[i] for p in pts)/len(pts) for i in range(3)]; nrm = [x/L for x in nrm]
        if dot(nrm, [e-m for e, m in zip(eye, mid)]) < 0: nrm = [-x for x in nrm]
        if len(face) > 2 and len(face[2]) == 3 and dot([m-c0 for m, c0 in zip(mid, face[2])], [e-m for e, m in zip(eye, mid)]) < 0: continue
        g = .62+.38*max(0, dot(nrm, (-.35, .45, .82))); todo.append((sum(math.hypot(*p) for p in c)/len(c), [(W/2+z*p[0]/p[2], H/2-z*p[1]/p[2]) for p in c], tuple(int(q*g) for q in col[:3])))
    for _, p, c in sorted(todo, key=lambda t: -t[0]): d.polygon(p, fill=c, outline=tuple(int(q*.7) for q in c))
    return im.resize(size, Image.LANCZOS)
def worn(eye, aim):
    """Option B: the glove on your hand, low on the right of whatever you look at."""
    yaw = math.degrees(math.atan2(aim[0]-eye[0], eye[1]-aim[1])); c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); fwd, right = (s, -c), (-c, -s)
    return dict(at=(eye[0]+fwd[0]*.42+right[0]*.24, eye[1]+fwd[1]*.42+right[1]*.24, eye[2]-.30), yaw=yaw+12, tilt=28, roll=35)
def main():
    eye = (*G.FEET, G.EYE); gland = (-1.7075, 4.195, .62); boot = lambda P: G.place((0, -.05, .20), P); size = (900, 560); out = []
    A = lambda m, s, bar: shot(robot(m, s, bar)+hand(G.glove(G.HELD, m, s, bar, m if bar else 0), YEL, PAD)+stand()+loom(boot(G.HELD), gland, .10), eye, (-.65, 4.00, 1.28), 100, size)
    walk = (-1.35, 5.45, 1.63); aim = (-.25, 4.10, 1.05); B = lambda m, s, bar: shot(robot(m, s, bar)+hand(G.glove(worn(walk, aim), m, s, bar, m if bar else 0), YEL, PAD)+stand()+loom(boot(worn(walk, aim)), gland, .25), walk, aim, 100, size)
    side = lambda P: shot(hand(G.glove(P, .15 if P is G.REST else .55, .3), YEL, PAD)+stand()+loom(boot(P), gland, .10), (-2.50, 5.05, 1.75), (-1.68, 4.16, .92), 40, size)
    for name, tiles in (("a", [A(0, 0, False), A(.75, .4, False), A(1, 0, False), A(1, .6, True)]), ("b", [B(0, 0, False), B(1, .6, True)]), ("stand", [side(G.REST), side(G.HELD)])):
        page = Image.new("RGB", (size[0]*2+30, (size[1]+10)*((len(tiles)+1)//2)+10), (248, 247, 243))
        for i, t in enumerate(tiles): page.paste(t, (10+(size[0]+10)*(i % 2), 10+(size[1]+10)*(i//2)))
        page.save(os.path.join(G.HERE, f"mast-glove-{name}.jpg"), quality=86)
