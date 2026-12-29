#!/usr/bin/env python3
"""The mast's glove: numbers, checks and sketches behind mast_glove.md.

    python3 -B design/game/rig-redesign/mast_glove.py            checks
    python3 -B design/game/rig-redesign/mast_glove.py pictures   mast-glove-*.jpg beside this file

Mast metres (x, f, h) as in mast.py, for the right arm; the left is its mirror in x. The glove is the robot's hand at SCALE:
glove metres = SCALE * (e, f, 5.80 - t), so +x is the back of the hand, +y the thumb's side, -z the fingertips, 0 the wrist.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "../../arms/parts")]
import finger as fg, thumb as th, mast as M
from finger import kit
SCALE, WRIST = .15, 5.80
STAND, FEET, EYE = (-1.7075, 4.25), (-2.18, 4.90), 1.63                    # the player stands outside the stand, facing the robot's palm
REST = dict(at=(-1.7075, 4.13, 1.02), yaw=180, tilt=0, roll=0)                 # lying in its cradle, thumb up
HELD = dict(at=(-1.5875, 4.15, 1.20), yaw=180, tilt=20, roll=0)               # on your hand
FIST, BAR3 = (66, 84, 84), {"long": (7, 90, 62), "short": (7, 80, 74)}
LAG, TPART = .12, .60                                                       # each finger starts this much of a finger's travel after the last; the thumb's bar pose on its way
clamp = lambda v, a=0., b=1.: max(a, min(b, v)); mix = lambda a, b, u: tuple(p+(q-p)*u for p, q in zip(a, b))
# ---- what the hand does with the mouse: m closes the fingers, s swings the thumb, 0 to 1 --------------
def each(m): return [clamp(m*(1+3*LAG)-i*LAG) for i in range(4)]            # little finger first
def bends(p, bar=None): return tuple(a*p for a in FIST) if not bar else (BAR3[bar][0]*clamp(p/.2), BAR3[bar][1]*p, BAR3[bar][2]*p)
def swing(s): return mix((0, 0, 0), (41, 0, 30), s/TPART) if s <= TPART else mix((41, 0, 30), (49, 2, 70), (s-TPART)/(1-TPART))
SQUEEZE = lambda u: mix((41, 0, 30), th.GRIP, u)                             # the last of the pull with the bar in: the thumb comes back on it
# ---- frames ------------------------------------------------------------------------------------------
def turn(p, k, deg):
    a, b = [(1, 2), (2, 0), (0, 1)][k]; c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); q = list(p); q[a], q[b] = p[a]*c-p[b]*s, p[a]*s+p[b]*c; return tuple(q)
def place(p, P):
    """Glove metres to mast metres: forward is -f, thumb up, the palm towards the robot's hand; then rolled palm down, tipped up, turned inwards."""
    x, y, z = p; q = turn(turn(turn((-x, z, y), 1, P["roll"]), 0, -P["tilt"]), 2, P["yaw"]); return tuple(a+b for a, b in zip(q, P["at"]))
robot = lambda p: (p[0], -p[2]-2.696447, p[1]+1.196447)                       # (e, f, -t) on the mast at 4.50, elbow at 90
small = lambda p: (p[0]*SCALE, p[1]*SCALE, (p[2]+WRIST)*SCALE)
FOUR = [fg.sub(abs(f0) > .3, f0) for f0 in fg.ROW]; KIND = ["short", "long", "long", "short"]
def points(m, s, bar=False, squeeze=0):
    """Every outer corner of the robot's fingers and thumb, (e, f, -t)."""
    out = [v for i, p in enumerate(each(m)) for _, q in fg.body(FOUR[i], bends(p, KIND[i] if bar else None)) for v in fg.corners(q)]
    return out+[v for j, q in th.body(SQUEEZE(squeeze) if bar else swing(s)) if j for v in fg.corners(q)]
# ---- blocks: one hand at two sizes --------------------------------------------------------------------
def cube(lo, hi): return [tuple((lo, hi)[k >> i & 1][i] for i in range(3)) for k in range(8)]
SEG = [(-.165, .155, .06, .10), (-.135, .150, .06, .06), (-.125, .110, .06, 0)]                      # each segment: palm face, back face, from and short of its ends
def hand(m, s, bar=False, squeeze=0):
    """(node, 8 corners) in (e, f, -t): palm, twelve finger blocks, two thumb blocks."""
    out = [("palm", cube((-.42, -.56, -6.46), (.58, .56, -5.86)))]
    for i, p in enumerate(each(m)):
        T = fg.pose(FOUR[i].at_, bends(p, KIND[i] if bar else None)); L = [fg.SHORT if KIND[i] == "short" else fg.LONG, fg.L2, fg.L3]
        for j, (a, b, c, d) in enumerate(SEG):
            z = -6.60-FOUR[i].at_[j]; q = cube((.06+a, fg.ROW[i]-.125, z-L[j]+d*.5), (.06+b, fg.ROW[i]+.125, z-c*.5)); out.append((f"F{i+1}{'ABC'[j]}", [mv(T[j+1], v) for v in q]))
    T = th.pose(SQUEEZE(squeeze) if bar else swing(s))
    for n, j, lo, hi in (("TA", 2, (-.17, th.Y0-.125, -6.66), (.09, th.Y0+.125, -6.06)), ("TB", 3, (-.17, th.Y0-.12, -7.00), (.08, th.Y0+.12, -6.72))): out.append((n, [mv(T[j], v) for v in cube(lo, hi)]))
    return out
mv = lambda T, v: tuple(a+b for a, b in zip(kit._mv(T[0], v), T[1]))
def sleeve():
    """The glove behind the wrist, and its loom's boot: rings along +z."""
    return [(-.012, .050), (.026, .051), (.030, .058), (.070, .058), (.140, .072), (.180, .072), (.240, .080)]
def glove(P, m, s, bar=False, squeeze=0):
    out = [(n, [place(small(v), P) for v in q]) for n, q in hand(m, s, bar, squeeze)]; r = sleeve()
    for (z0, r0), (z1, r1) in zip(r, r[1:]): out.append(("sleeve", [place((x*R, y*R, z), P) for z, R in ((z0, r0), (z1, r1)) for y in (-1, 1) for x in (-1, 1)]))
    return out
def stand(side=-1):
    x, f = abs(STAND[0]), STAND[1]
    return [((side*c[0], c[1], c[2]), d, n) for c, d, n in (((x, f, .0125), (.19, .24, .025), "slate"), ((x, f, .46), (.09, .09, .87), "slate"), ((x, f-.17, .885), (.10, .30, .03), "slate"),
        ((x, f-.17, .925), (.17, .03, .05), "slate"), ((x, f-.28, .915), (.19, .03, .03), "slate"), ((x-.085, f-.17, .985), (.015, .03, .10), "graphite"), ((x+.085, f-.17, .985), (.015, .03, .10), "graphite"))]
# ---- checks -------------------------------------------------------------------------------------------
def grid(q, n=5):
    """Points over the six faces of a block given by its eight corners (bit i of the index is axis i)."""
    out = []
    for a in range(3):
        b, c = [i for i in range(3) if i != a]
        for hi in (0, 1):
            k = lambda i, j: q[(hi << a) | (i << b) | (j << c)]
            for u in range(n+1):
                for v in range(n+1): out.append(mix(mix(k(0, 0), k(1, 0), u/n), mix(k(0, 1), k(1, 1), u/n), v/n))
    return out
def off(p, box): return math.sqrt(sum(max(abs(p[i]-box[0][i])-box[1][i]/2, 0)**2 for i in range(3)))
def between(A, B, u): return dict(at=mix(A["at"], B["at"], u), **{k: A[k]+(B[k]-A[k])*u for k in ("yaw", "tilt", "roll")})
def taking(u):
    """Off the cradle and on to your hand: straight up first, then round."""
    up = dict(REST, at=(REST["at"][0], REST["at"][1], REST["at"][2]+.10)); return between(REST, up, u/.5) if u <= .5 else between(up, HELD, (u-.5)/.5)
def angle(a, b): return math.degrees(math.acos(clamp(sum(x*y for x, y in zip(a, b))/math.hypot(*a)/math.hypot(*b), -1, 1)))
def checks(fine=1):
    ok = True
    def say(good, text): nonlocal ok; ok &= bool(good); print(("  ok    " if good else "  FAULT ")+text)
    idx = FOUR[3]; meet = th.meet; N, K = 84//fine, 49//fine; hits = 0
    thumbs = [[q for j, q in th.body(swing(k/K)) if j] for k in range(K+1)]
    for n in range(N+1):
        F = [q for _, q in fg.body(idx, bends(n/N))]; hits += sum(any(meet(a, b, budget=300) for a in T for b in F) for T in thumbs)
    say(not hits, f"thumb against first finger, every {fine} degree of each: {(N+1)*(K+1)} poses, {hits} touch")
    F = [q for _, q in fg.body(idx, bends(1))]; say(any(meet(a, b, budget=300) for j, a in th.body(th.OPPOSE) if j for b in F), "the same test refuses the thumb folded across a closed fist")
    rubber = lambda q: q.key.startswith("AR-559"); hard = soft = 0
    for i in (0, 1):
        for n in range(90//fine+1):
            for _, q in fg.body(FOUR[i], bends(n*fine/90, KIND[i])):
                d = meet(q, th.BAR, budget=400); hard, soft = (hard, max(soft, d)) if rubber(q) else (max(hard, d), soft)
    say(hard == 0 and soft < .004, f"closing on the tie bar, every {fine} degree: hard parts {hard*1000:.1f} mm into it, rubber pads {soft*1000:.1f} mm")
    say(any(meet(q, th.BAR, budget=400) for _, q in fg.body(FOUR[1], tuple(b+3 for b in BAR3["long"])) if not rubber(q)), "the same test refuses three degrees more")
    press = max(meet(q, th.BAR, budget=8000) for u in range(13) for j, q in th.body(SQUEEZE(u/12)) if j); say(0 < press < .004, f"thumb coming back on the bar: {press*1000:.1f} mm of rubber")
    far = min(robot(v)[0] for m in range(0, 91, 2) for v in points(m/90, 0)); T = min(robot(v)[0] for s in range(51) for j, q in th.body(swing(s/50)) if j for v in fg.corners(q))
    dock = min(robot(v)[0] for f in FOUR for a in range(0, 91, 2) for _, q in fg.body(f, (a, 0, 0)) for v in fg.corners(q))
    way = [taking(u/40) for u in range(41)]; near = lambda P, m, s: max(p[0] for _, q in glove(P, m, s) for p in grid(q, 2))
    mine = max([near(P, m, s) for P in way for m in (0, .5, 1) for s in (0, 1)]+[near(HELD, m/45, s/10) for m in range(46) for s in range(0, 11, 2)])
    for name, x in (("closing fingers", far), ("swinging thumb", T), ("one finger opened from its dock", dock)): say(x-mine > .06, f"{name} come out to x {x:.3f}, the glove in to {mine:.3f}: {1000*(x-mine):.0f} mm apart")
    S = stand(); low = min((off(p, b), round(u, 2)) for u, P in enumerate(way) for n, q in glove(P, 0, 0) if n != "sleeve" for p in grid(q, 4) for b in S)
    say(low[0] > .004, f"the hand itself clears the stand on the way up by {1000*low[0]:.0f} mm at worst")
    low = min(off(p, b) for m in range(46) for s in (0, .6, 1) for n, q in glove(HELD, m/45, s) for p in grid(q, 4) for b in S); say(low > .03, f"worn, through all it does, it clears the stand by {1000*low:.0f} mm")
    low = min(off(p, b) for m in range(46) for s in (0, .6, 1) for n, q in glove(REST, m/45, s) if n != "sleeve" for p in grid(q, 4) for b in S); say(low > .004, f"lying in the cradle with any pose of the fingers: {1000*low:.0f} mm")
    foot = lambda at, side: min([max(math.dist(at, (clamp(at[0], c[0]-d[0]/2, c[0]+d[0]/2), clamp(at[1], c[1]-d[1]/2, c[1]+d[1]/2))), 0) for c, d, _ in stand(side)]+[math.dist(at, (p[0]*side*-1, p[1])) for _, q in glove(REST, 0, 0) for p in grid(q, 4)])-M.BODY
    for at in ((1.11, 4.32), (1.24, 3.76), (-1.11, 4.32), (-1.24, 3.76)): say(foot(at, 1 if at[0] > 0 else -1) > 0, f"standing at {at} for the hand cart, {1000*foot(at, 1 if at[0] > 0 else -1):.0f} mm free to the parked glove")
    say(foot(FEET, -1) > .10, f"standing at {FEET} to wear it, {1000*foot(FEET, -1):.0f} mm free")
    eye = (*FEET, EYE); grip = place((0, 0, -.06), HELD); say(math.dist(eye, grip) < 1.0, f"the glove is {math.dist(eye, grip):.2f} from the eye, {math.dist(eye[:2], grip[:2]):.2f} across the floor (reach {M.REACH})")
    look = [tuple(a-b for a, b in zip(p, eye)) for P in (REST, HELD) for m in (0, .5, 1) for _, q in glove(P, m, 1) for p in grid(q, 4)]; behind = 0; goals = [robot(v) for m in (0, .5, 1) for n, q in hand(m, .6, True) if n != "palm" for v in grid(q, 2)]+[robot((-.24, f/10, -6.86)) for f in range(-10, 12)]
    say(min(angle(tuple(a-b for a, b in zip(p, eye)), l) for p in goals[::9] for l in look[::7]) > 3, "the glove never stands in front of the robot's fingers, thumb or the bar's middle")
    span = [math.degrees(math.atan2(p[0]-eye[0], eye[1]-p[1])) for p in goals]; g = [math.degrees(math.atan2(l[0], -l[1])) for l in look]; say(max(span)-min(g) < 107-8, f"across the view: glove {min(g):.0f} to {max(g):.0f}, robot's fingers {min(span):.0f} to {max(span):.0f} degrees right to left; the view is 107 wide")
    return ok
if __name__ == "__main__":
    if sys.argv[1:] == ["pictures"]: import mast_glove_pictures; mast_glove_pictures.main()
    else: good = checks(); print("ALL PASS" if good else "FAULTS"); sys.exit(not good)
