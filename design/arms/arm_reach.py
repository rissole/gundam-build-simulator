#!/usr/bin/env python3
"""Can the robot set its own head on its neck? Searches poses of the right arm; the left mirrors it.

    python3 design/arms/arm_reach.py [fold | reach | hinge | path | pauldron]

Robot axes: X out, Y forward, Z up, metres. Straight arm: u down and out, e across, f forward.
Joints from the chest outwards: raise (a turn about X, forward and up), splay (out from the body), roll (about the
upper arm's own length), elbow, wrist. Plain tapered blocks and sampled surfaces: good for ranges, not for fits.
"""
import math, sys
R = math.radians
C = (2.45, 0, 14.40); UP, FORE, GRIP = 3.00, 2.60, .70                       # shoulder to elbow, elbow to wrist, wrist to the palm's middle
PALM_X, GRIP_Z, LIFT = 1.30, 16.40, .35                                      # palm's middle beside the helmet (X 1.00), height once seated, how far above that it starts
def add(a, b, k=1): return tuple(x+k*y for x, y in zip(a, b))
def dot(a, b): return sum(x*y for x, y in zip(a, b))
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def turn(v, ax, deg):
    c, s = math.cos(R(deg)), math.sin(R(deg)); k = dot(ax, v)*(1-c); w = cross(ax, v); return tuple(v[i]*c+w[i]*s+ax[i]*k for i in range(3))
# tapered blocks along a member: (from, to, half width at each, half depth at each), the picture's sizes
UPPER = [(1.55, 1.80, .54, .64, .60, .60), (1.80, 2.70, .65, .60, .60, .56)]; ELBOW = [(2.70, 3.25, .45, .45, .30, .30)]
FORES = [(.25, 1.00, .70, .92, .64, .92), (1.00, 2.25, .92, .62, .92, .66), (2.25, 2.60, .37, .37, .37, .37)]
def points(o, d, w, f, blocks, n=5):
    out = []
    for r0, r1, a0, a1, b0, b1 in blocks:
        for i in range(n):
            k = i/(n-1); r, a, b = r0+(r1-r0)*k, a0+(a1-a0)*k, b0+(b1-b0)*k; q = add(o, d, r)
            for j in range(n):
                s = 2*j/(n-1)-1
                for x, y in ((s*a, b), (s*a, -b), (a, s*b), (-a, s*b)): out.append(add(add(q, w, x), f, y))
    return out
def lerp(z, T):
    for (z0, y0), (z1, y1) in zip(T, T[1:]):
        if z0 <= z <= z1: return y0+(y1-y0)*(z-z0)/(z1-z0)
FRONT = [(12.2, 1.40), (12.6, 2.10), (13.1, 2.18), (14.0, 2.30), (14.5, 2.30), (14.8, 1.88), (15.35, 1.10)]
def boxed(p, x0, x1, y0, y1, z0, z1): return min(p[0]-x0, x1-p[0], p[1]-y0, y1-p[1], p[2]-z0, z1-p[2])
def chest(p):
    x, y, z = abs(p[0]), p[1], p[2]; f = lerp(z, FRONT); d = -9
    if f: d = max(min(1.58-x, f-y, y+1.5), min(2.40-x, y-1.10, f-.21*max(0, x-.62)-y))
    return max(d, boxed((x, y, z), 0, 2.40, -1.50, -1.10, 12.6, 15.14), boxed((x, y, z), 0, 1.05, -.80, .90, 14, 15.62))
def helmet(p, up): return max(boxed(p, -1.0, 1.0, -.9, .9, 15.66+up, 17.4+up), boxed(p, -1.3, 1.3, .5, .9, 17.2+up, 18.0+up))
def shoulder(p): return .55-math.dist(p, C)
def pose(kind, raise_, splay, roll, hinge=0):
    """Elbow point, upper arm's length, elbow axle, forward. kind 'chest': the raise turns the whole shoulder about C; 'arm': it is a hinge `hinge` below C."""
    u, e, f = (math.sin(R(splay)), 0, -math.cos(R(splay))), (math.cos(R(splay)), 0, math.sin(R(splay))), (0, 1, 0)
    ax = (1, 0, 0) if kind == "chest" else e; pv = C if kind == "chest" else add(C, u, hinge)
    d, w, g = (turn(v, ax, raise_) for v in (u, e, f)); w, g = turn(w, d, roll), turn(g, d, roll)
    return pv, add(pv, d, UP-(0 if kind == "chest" else hinge)), d, w, g
SPREAD, AHEAD = .50, .20                                                       # the elbow's two axles: apart along the arm, in front of its middle; geared, so each turns half the bend
def elbow(E, d, w, g, el):
    """Forearm's middle line and front after bending: a point on it at the elbow, its direction, its front."""
    fd, fg = turn(d, w, el), turn(g, w, el); a = add(add(add(E, d, -SPREAD/2), g, AHEAD), turn(d, w, el/2), SPREAD); return add(add(a, fd, -SPREAD/2), fg, -AHEAD), fd, fg
def wrist(fore, axle, h):
    """Bend toward the palm, bend sideways, twist, for a hand along h with its palm on the helmet's side."""
    n = tuple(-v for v in axle); m = cross(fore, n); P = (-1, 0, 0)
    flex = math.degrees(math.asin(max(-1, min(1, dot(h, n))))); side = math.degrees(math.atan2(dot(h, m), dot(h, fore)))
    a = turn(fore, n, 0); n1 = add(n, h, -dot(n, h)); k = math.sqrt(dot(n1, n1)) or 1; n1 = tuple(v/k for v in n1)
    return flex, side, math.degrees(math.atan2(dot(cross(n1, P), h), dot(n1, P)))
def hand(W, h):
    """The open hand on the helmet's side: palm and fingers, 1.8 long, 1.1 wide, 0.54 thick, palm facing the middle."""
    v = cross(h, (1, 0, 0)); return [add(add(add(W, h, .2+1.6*i/8), v, .55*j), (1, 0, 0), .27*k) for i in range(9) for j in (-1, 0, 1) for k in (-1, 1)]
# pauldron: inside |X| 2.60 a round neck about the ball, which turns between the chest's front and back plates; outside it the box (|X|, half depth, bottom, top, bevel)
REST, NECK_X, NECK_R = 18.5, 2.60, 1.02                                        # REST: how far out the finished arm hangs; the pauldron is bolted on so that it stands upright there
CAP = [(2.60, .93, 13.10, 15.42, .22), (3.45, .95, 13.05, 15.35, .22), (4.20, .85, 13.20, 14.90, .30)]
def cap_at(x): return next([p+(q-p)*(x-a[0])/(b[0]-a[0]) for p, q in zip(a[1:], b[1:])] for a, b in zip(CAP, CAP[1:]) if a[0] <= x <= b[0])
def cap_in(p, raise_, splay):
    q = add(C, turn(turn(add(p, C, -1), (1, 0, 0), -raise_), (0, 1, 0), splay-REST))
    if not 1.95 <= q[0] <= CAP[-1][0]: return -9
    if q[0] < NECK_X: return NECK_R-math.hypot(q[1], q[2]-C[2])
    d, z0, z1, c = cap_at(q[0]); return min(d-abs(q[1]), q[2]-z0, z1-q[2], (d+z1-c-abs(q[1])-q[2])/1.414, CAP[-1][0]-q[0])
def cap_skin():
    P = [(x-C[0], NECK_R*math.cos(R(g)), NECK_R*math.sin(R(g))) for x in (1.95, 2.05, 2.15, 2.25, 2.35, 2.48, 2.60) for g in range(0, 360, 6)]
    for x in sorted({t[0] for t in CAP}|{2.60+.1*i for i in range(16)}):
        d, z0, z1, c = cap_at(x); b = .10; ring = [(d-b, z0), (d, z0+b), (d, z1-c), (d-c, z1), (c-d, z1), (-d, z1-c), (-d, z0+b), (b-d, z0)]
        for (y0, a0), (y1, a1) in zip(ring, ring[1:]): n = math.ceil(math.hypot(y1-y0, a1-a0)/.1); P += [(x-C[0], y0+(y1-y0)*i/n, a0+(a1-a0)*i/n-C[2]) for i in range(n+1)]
    return P+[(CAP[-1][0]-C[0], y/10, z/10-C[2]) for y in range(-8, 9, 2) for z in range(133, 149, 2)]
def solve(rz, sp, ro, up, fore=FORES, elbow_max=150):
    """Elbow and wrist that put the palm on the helmet's side, for one position of the shoulder; the least room to the chest, helmet, own pauldron and shoulder."""
    pv, E0, d, w, g = pose("chest", rz, sp, ro); out = []; last = None
    for el in range(20, elbow_max+1, 2):
        E, fd, fg = elbow(E0, d, w, g, el); W = add(E, fd, FORE); miss = W[0]-PALM_X
        if last is not None and last*miss <= 0 or abs(miss) < .02:
            hz = (GRIP_Z+up-W[2])/GRIP
            for sg in (1, -1) if abs(hz) <= 1 else ():
                h = (0, sg*math.sqrt(1-hz*hz), hz); y = W[1]+GRIP*h[1]
                if not 0 <= y <= .55: continue
                fx, sd, tw = wrist(fd, w, h); ups, fos, ha = points(C, d, w, g, UPPER+ELBOW), points(E, fd, w, fg, fore), hand(W, h)
                gap = -max(max(max(chest(p), helmet(p, up)) for p in ups+fos), max(max(shoulder(p), cap_in(p, rz, sp)) for p in fos+ha), max(chest(p) for p in ha))
                P = ups+fos+ha; out.append(dict(rz=rz, sp=sp, ro=ro, el=el, flex=fx, side=sd, twist=tw, gap=gap, reach=max(p[0] for p in P), front=max(p[1] for p in P), top=max(p[2] for p in P)))
        last = miss
    return out
say = lambda s: " ".join(f"{n} {s[n]:.0f}" for n in ("rz", "sp", "ro", "el", "flex", "side", "twist"))+f" | room {s['gap']:.2f}; reaches X{s['reach']:.2f} Y{s['front']:.2f} Z{s['top']:.2f}"
def reach():
    global GRIP_Z
    for up in (LIFT, 0):
        ok = []
        for GRIP_Z in (16.2, 16.4, 16.6, 16.8):
            ok += [s for rz in range(90, 151, 6) for sp in (16, 18, 20, 22, 24) for ro in range(-90, 91, 6) for s in solve(rz, sp, ro, up) if s["gap"] >= .05]
        for lim in ((60, 45, 45), (50, 40, 40), (45, 35, 35)):
            q = [s for s in ok if abs(s["flex"]) <= lim[0] and abs(s["side"]) <= lim[1] and abs(s["twist"]) <= lim[2]]
            print(f"head {up:.2f} above its seat, wrist within {lim}: {len(q)} poses"+(f"; least elbow: {say(min(q, key=lambda s: s['el']))}" if q else ""))
    GRIP_Z = 16.40; n = sum(1 for rz in range(-10, 11, 5) for sp in range(15, 31, 5) for ro in (-5, 0, 5) for up in (LIFT, 0) for s in solve(rz, sp, ro, up)); print(f"shoulder as the chest has it today: {n} poses")
def low_hinge():
    """The same raise as a hinge in the arm, under the pauldron: the best room any pose leaves to the chest and helmet."""
    for hinge in (1.1, 1.75):
        best = (-9, "")
        for rz in range(0, 181, 6):
            for sp in range(15, 31, 5):
                for ro in range(-90, 91, 10):
                    pv, E0, d, w, g = pose("arm", rz, sp, ro, hinge)
                    for el in range(20, 151, 6):
                        E, fd, fg = elbow(E0, d, w, g, el); W = add(E, fd, FORE); hz = (GRIP_Z-W[2])/GRIP
                        if abs(W[0]-PALM_X) > .12 or abs(hz) > 1: continue
                        P = points(add(pv, d, -hinge), d, w, g, [(max(1.55, hinge+.2), 2.70, .65, .60, .60, .56)]+ELBOW)+points(E, fd, w, fg, FORES)
                        best = max(best, (-max(max(chest(p), helmet(p, 0)) for p in P), f"raise {rz} splay {sp} roll {ro} elbow {el}"))
        print(f"hinge {hinge} below the ball, pauldron left out: best room {best[0]:.2f} ({best[1]})")
def at_height(z, goal, splay, up):
    global GRIP_Z
    GRIP_Z = z; return solve(goal[0], splay, goal[1], up)
def path(goal, up, splay=22):
    """Can the arm get there? Steps of raise, roll and elbow from hanging, hand open, the head `up` above its seat. Above Z11.5 it stays inside |X| 4.8; the gantry has nothing there."""
    pose_ = min((s for z in (16.2, 16.4, 16.6, 16.8) for s in at_height(z, goal, splay, up) if abs(s["el"]-goal[2]) <= 4 and s["gap"] >= .05 and max(abs(s[k]) for k in ("flex", "side", "twist")) <= 45), key=lambda s: abs(s["el"]-goal[2]), default=None); print(f"hands on the head {up:.2f} above its seat: "+(say(pose_) if pose_ else "NOT a pose"))
    from collections import deque
    S = lambda s: (s[0]*6, s[1]*6, 2+s[2]*8); memo = {}
    def free(s):
        if s not in memo:
            rz, ro, el = S(s); pv, E0, d, w, g = pose("chest", rz, splay, ro); E, fd, fg = elbow(E0, d, w, g, el)
            ups, fos, ha = points(C, d, w, g, UPPER+ELBOW, 4), points(E, fd, w, fg, FORES), points(E, fd, w, fg, [(2.7, 4.3, .27, .27, .55, .45)]); W = add(E, fd, FORE)
            hit = max([max(chest(p), helmet(p, up)) for p in ups+fos]+[max(chest(p), helmet(p, up) if W[0] > 2.2 else -9) for p in ha]+[cap_in(p, rz, splay) for p in fos+ha])      # the wrist bends the hand round the helmet at the end: solve() checks that
            memo[s] = hit < -.03, max(p[1] for p in ups+fos+ha), max([p[0] for p in ups+fos+ha if p[2] > 11.5] or [0])
        return memo[s]
    start, end = (0, 0, 0), (goal[0]//6, goal[1]//6, (goal[2]-2)//8); fronts = [3.6, 4.0, 4.4, 4.8, 5.4, 6.0]
    for lim in fronts:
        seen = {start: None}; q = deque([start])
        while q and end not in seen:
            s = q.popleft()
            for i in range(3):
                for k in (1, -1):
                    n = tuple(v+k*(j == i) for j, v in enumerate(s))
                    if n in seen or not (0 <= n[0] <= 23 and -10 <= n[1] <= 6 and 0 <= n[2] <= 17): continue
                    if (free(n)[0] and free(n)[1] <= lim and free(n)[2] <= 4.8): seen[n] = s; q.append(n)
        if end in seen:
            t, s = [], end
            while s: t.append(S(s)); s = seen[s]
            t = t[::-1]; keep = [t[0]]+[b for a, b, c in zip(t, t[1:], t[2:]) if tuple(y-x for x, y in zip(a, b)) != tuple(y-x for x, y in zip(b, c))]+[t[-1]]
            print(f"path within Y+{lim}: (raise, roll, elbow) "+" > ".join(map(str, keep))+f"; widest X{max(free(((a)//6, (b)//6, (c-2)//8))[2] for a, b, c in t[1:-1]):.2f}"); return
        print(f"no path within Y+{lim}: {len(seen)} positions reached")
def fold(spread, ahead, back, want=125, up=((.10, .56), (1.45, .60)), fore=((.20, .64), (1.05, .92), (2.2, .66))):
    """Elbow of two axles `spread` apart, `ahead` in front of the arm's middle, each bent half of `want`; the upper arm's front starts `back` above its lower edge. How far must the forearm's front edge be cut back? Distances from the elbow's middle."""
    at = lambda prof, r: next((y0+(y1-y0)*(r-x0)/(x1-x0) for (x0, y0), (x1, y1) in zip(prof, prof[1:]) if x0 <= r <= x1), None); half = R(want/2)
    def world(r, h):                                                          # forearm point (r down from the elbow's middle, h forward) with the upper arm still; t down, f forward
        t, f = r-spread/2, h-ahead; t, f = t*math.cos(half)-f*math.sin(half)+spread, t*math.sin(half)+f*math.cos(half)
        t, f = t*math.cos(half)-f*math.sin(half), t*math.sin(half)+f*math.cos(half); return t-spread/2, f+ahead
    last = fore[0][0]; r = last
    while r < fore[-1][0]:
        t, f = world(r, at(fore, r)); u = at(up, -t)
        if u is not None and -t > up[0][0]+back-.02 and f < u+.03: last = r+.01
        r += .01
    return last-fore[0][0]
def pauldron():
    """The pauldron, bolted to the arm, against the chest's plates and the backpack's real shape."""
    import os; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "..", "torso", "backpack"), os.path.join(H, "..", "torso")]
    import boosters as B, upper_body_clearances as T
    from booster_checks import cloud_gap
    P = cap_skin()
    pack = B.points(B.booster(1)); walls = {"front plates": T.FRONT_WING, "back plates": T.REAR_WING, "bay floor": T.BAY_FLOOR, "deck": (0, 1.58, -1.1, 1.1, 15.30, 15.62)}
    def show(n, Q): print(f"{n:34}"+", ".join(f"{k} {min(T.to_box(p, b) for p in Q):.2f}" for k, b in walls.items())+f", backpack {min(cloud_gap(Q, pack), .6):.2f}")
    pose_ = lambda rz, sp, tw=0: [add(C, turn(turn(turn(p, (math.sin(R(REST)), 0, -math.cos(R(REST))), tw), (0, 1, 0), REST-sp), (1, 0, 0), rz)) for p in P]
    show("hanging, finished", pose_(0, REST)); show("15 to 30 out, 10 forward and back", [q for rz in (-10, 0, 10) for sp in (15, 18.5, 24, 30) for tw in (-5, 0, 5) if (sp < 28 or not rz) for q in pose_(rz, sp, tw)])
    for sp in (15, 18.5, 21, 24): show(f"raised 0 to 126, {sp} out", [q for rz in range(0, 127, 14) for q in pose_(rz, sp)])
if __name__ == "__main__":
    A = sys.argv[1:] or ["fold", "reach", "hinge", "path", "pauldron"]
    if "fold" in A:
        for s, a in ((0, 0), (0, .3), (.4, .15), (.5, .2), (.6, .25)): print(f"bent 138, axles {s} apart, {a} ahead of the middle: forearm's front edge cut back "+", ".join(f"{fold(s, a, b, 138):.2f} with {b} off the upper arm's" for b in (0, .3, .5)))
    if "reach" in A: reach()
    if "hinge" in A: low_hinge()
    if "path" in A: path((114, -48, 130), LIFT); path((114, -48, 138), 0)
    if "pauldron" in A: pauldron()
