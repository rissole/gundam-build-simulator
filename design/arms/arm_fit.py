#!/usr/bin/env python3
"""The chosen arm (C's forearm under B's shoulder) folded: forearm against the pauldron, and the elbow rams inside the guard.

    python3 design/arms/arm_fit.py

Arm axes, metres: t down the arm from the shoulder ball, e out, f forward. Elbow t 3.0, wrist t 5.6. The pauldron is given in robot X and Z with the arm
hanging 18.5 degrees out, as in arm_reach.py. Skins are sampled points, the pauldron's pieces convex plates; the rooms given are never larger than the real ones.
"""
import math
R = math.radians
A1, A2, REST = (2.75, .20), (3.25, .20), 18.5                              # the elbow's two axles, (t, f)
# forearm, C's as painted: (t, e0, e1, f0, f1, chamfer, extra t per metre forward)
FORE = [(3.515, -.72, .84, -.78, .64, .2, .32), (3.90, -.925, 1.075, -.925, .925, .34, 0), (4.60, -.925, 1.075, -.925, .925, .34, 0), (5.20, -.76, .86, -.78, .80, .28, 0), (5.36, -.62, .66, -.64, .68, .22, 0)]
GUARD, GUARD_F, PLATE = [(-.80, 2.94), (-.52, 2.52), (.62, 2.52), (.92, 2.94), (1.02, 3.9), (-.90, 3.9)], (-.925, -.64), .05
TOP, EAR, RAM_E, RAM_R = (1.86, -.44), (3.02, -.68), .32, .13               # the rams' upper pin, the ear on the link (straight arm), how far from the middle, their radius
k = lambda x: x if x < 2.6 else 2.6+(x-2.6)*1.6/1.4
LEG = [(3.36, 14.44), (3.95, 14.30), (3.95, 13.34), (3.76, 13.10), (3.52, 13.28)]; TIP = [(4.0, 13.66), (4.0, 13.32), (3.77, 13.05), (3.58, 13.12), (3.66, 13.40)]
BROW = [(3.18, 15.45), (3.38, 15.45), (4.0, 14.72), (4.0, 14.38), (3.74, 14.52), (3.36, 15.04)]; FACE = [(2.60, 15.40), (3.34, 15.41), (3.95, 14.68), (3.95, 14.28), (3.20, 14.44), (2.60, 14.80)]
STRUT = [(2.60, 14.78), (2.80, 14.66), (3.46, 13.98), (3.46, 13.72), (3.28, 13.74), (2.60, 14.44)]
def pauldron(front, up=0):
    """Plates (name, outline, y0, y1). front: how far forward the front leg stands, its tip .05 more; up: how much higher its foot ends. The rear leg stays as painted."""
    lift = lambda P: [(x, z+up if z < 13.7 else z) for x, z in P]; out = []
    for s, leg, a, b in ((1, front, lift(LEG), lift(TIP)), (-1, .90, LEG, TIP)):
        out += [("leg", a, .48, leg, s), ("tip", b, .46, leg+.05, s), ("brow", BROW, .46, .95, s), ("face", FACE, .74, .90, s), ("strut", STRUT, .56, .68, s)]
    return [(n+(" front" if s > 0 else " rear"), [(k(x), z) for x, z in P], *sorted((s*a, s*b))) for n, P, a, b, s in out]
def outside(P, y0, y1, p):
    """At least this far outside a plate standing in X, Z between two Y (negative: inside)."""
    s = 1 if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(P, P[1:]+P[:1])) > 0 else -1; d = [y0-p[1], p[1]-y1]
    for a, b in zip(P, P[1:]+P[:1]): d.append(s*((b[1]-a[1])*(p[0]-a[0])-(b[0]-a[0])*(p[2]-a[1]))/math.dist(a, b))
    return max(d)
def octagon(w, h, c): return [(w/2-c, -h/2), (w/2, -h/2+c), (w/2, h/2-c), (w/2-c, h/2), (c-w/2, h/2), (-w/2, h/2-c), (-w/2, c-h/2), (c-w/2, -h/2)]
def skin(levels, n=8, m=8):
    rings = [[(t+j*((f0+f1)/2+q), (e0+e1)/2+p, (f0+f1)/2+q) for p, q in octagon(e1-e0, f1-f0, c)] for t, e0, e1, f0, f1, c, j in levels]
    return [tuple(x+(y-x)*u/n for x, y in zip(*[tuple(x+(y-x)*v/m for x, y in zip(r[i], r[(i+1) % 8])) for r in (a, b)])) for a, b in zip(rings, rings[1:]) for i in range(8) for u in range(n+1) for v in range(m)]
def plate(P, f0, f1, n=8): return [(a[1]+(b[1]-a[1])*i/n, a[0]+(b[0]-a[0])*i/n, f) for a, b in zip(P, P[1:]+P[:1]) for i in range(n) for f in (f0, (f0+f1)/2, f1)]
def spin(t, f, ax, g): c, s = math.cos(R(g)), math.sin(R(g)); u, v = t-ax[0], f-ax[1]; return ax[0]+u*c-v*s, ax[1]+u*s+v*c      # down swings forward
def fold(p, bend): t, f = spin(*spin(p[0], p[2], A2, bend/2), A1, bend/2); return t, p[1], f
def unfold(t, f, bend): return spin(*spin(t, f, A1, -bend/2), A2, -bend/2)
def world(p, roll):
    """Rolled about the bone (plus: the forearm's front turns in to the chest) and hung 18.5 out."""
    c, s = math.cos(R(roll)), math.sin(R(roll)); t, e, f = p[0], p[1]*c-p[2]*s, p[1]*s+p[2]*c; a, b = math.sin(R(REST)), math.cos(R(REST)); return 2.45+t*a+e*b, f, 14.40-t*b+e*a
SKIN = skin(FORE)+plate(GUARD, *GUARD_F)
def room(front, up, roll, bend): return min((min(outside(b, y0, y1, w) for w in [world(fold(p, bend), roll)]), n, tuple(round(v, 2) for v in p)) for p in SKIN for n, b, y0, y1 in PARTS[front, up])
PARTS = {}
def rams(r=RAM_R):
    """Room round each elbow ram over the bend: to the inside of the guard and of the shell; how far its middle passes from each axle."""
    out = []
    for bend in range(0, 141, 10):
        ear = spin(*EAR, A1, bend/2); line = [tuple(a+(b-a)*i/40 for a, b in zip(TOP, ear)) for i in range(41)]; g = s = 9
        for u, v in (unfold(*q, bend) for q in line):
            if 2.42 <= u <= 3.9: g = min(g, v+.925-PLATE-r)
            for a, b in zip(FORE, FORE[1:]):
                if a[0]+a[6]*v <= u <= b[0]: w = (u-a[0])/(b[0]-a[0]); s = min(s, v-(a[3]+(b[3]-a[3])*w)-PLATE-r, (a[4]+(b[4]-a[4])*w)-v-PLATE-r)
        out.append((bend, math.dist(TOP, ear), g, s, *(min(math.dist(p, q) for p in line) for q in (A1, spin(*A2, A1, bend/2)))))
    return out
FRONT, UP = .84, .11                                                        # chosen: the front leg stands 0.06 further back than painted and ends 0.11 higher, as C's front tail does
def helping(deep=.44):
    """The thicker hand on the helmet: palm 0.88 thick, fingers 0.44, its curled fingertips 2.0 from the wrist. Poses with 0.05 of room and the wrist within 45, head hanging 0.35 up and seated."""
    import arm_reach as A
    def hand(W, h): v = A.cross(h, (1, 0, 0)); return [add(add(add(W, h, r), v, .56*j), (1, 0, 0), x) for i in range(10) for r in [.2+1.8*i/9] for j in (-1, 0, 1) for x in ((-deep, deep) if r < .95 else (-.22, .22))]
    add = A.add; A.hand, A.PALM_X = hand, 1.0+deep+.03
    for up in (A.LIFT, 0):
        ok = []
        for A.GRIP_Z in (16.2, 16.4, 16.6): ok += [s for rz in range(102, 139, 6) for sp in (18, 20, 22, 24) for ro in range(-66, -23, 6) for s in A.solve(rz, sp, ro, up, elbow_max=140) if s["gap"] >= .05 and max(abs(s[k]) for k in ("flex", "side", "twist")) <= 45]
        print(f"thicker hand, head {up:.2f} above its seat: {len(ok)} poses"+(f"; the roomiest: {A.say(max(ok, key=lambda s: s['gap']))}" if ok else ""))
if __name__ == "__main__":
    PARTS[FRONT, UP] = pauldron(FRONT, UP); print("room between forearm and pauldron at 110, 120, 125, 130, 135, 140 degrees of bend")
    for roll in (-20, -10, 0, 20, 42, 60): print(f"  rolled in {roll:3}: "+" ".join("%5.2f" % room(FRONT, UP, roll, b)[0] for b in (110, 120, 125, 130, 135, 140))+"   nearest at 140: "+str(room(FRONT, UP, roll, 140)[1:]))
    for row in rams()[::2]: print("bend %3d: ram %.2f long, %.2f to the guard; its middle passes the axles at %.2f and %.2f" % (*row[:3], *row[4:]))
    helping()
