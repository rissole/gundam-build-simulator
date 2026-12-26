# Run 15c: what carries the hatch: hinge arm and lug, the big spring and its rod, posts and ribs

**Plain test shapes of all 14 parts passed, through the export too.** Take the numbers, not the plain look.

Read [README.md](README.md) first; with it this brief is complete. RUN is `chest_hatch_lift`. Size: about 25 steps.

The chest's armoured door weighs 207 kg and still floats in the hand: two yellow **springs** as long as an arm lie in the side posts and pull it up through a **rod**, a **fork** and two bent yellow **links** on the chest's **lug**. The door hangs on two **hinge arms.** Behind the armour stands a light ladder: two long **posts** and seven **ribs,** joined by tongues and ochre **wedges** driven in with a mallet. The player lays every spring, winds it up by hand and stands beside the open door afterwards.
**Where they go,** view once: `design/torso/chest/parts/hatch-apart.jpg`.

## Parts

| CH- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 888 | Hinge arm | 2, one mirrored | Frame | 401 × 91 × 73 | 2000 | Forged arm: eye, bent neck, long leg, a shelf the fork slides on, a heavy foot |
| 920 | Hinge lug | 2, one mirrored | Steel | 307 × 130 × 115 | 2200 | Forged foot with two cheeks, two eyes in each |
| 899 | Side post | 2, one mirrored | Frame | 1588 × 77 × 40 | 2800 | Milled aluminium channel: bays between the seven slots |
| 890-D | Head rib | 1 | Frame | 1132 × 55 × 48 | 2000 | Hollow rib, ribbed outside, two saddles for the roller |
| 890-A | Cross rib | 6 | Frame | 1132 × 62 × 44 | 1900 | Hollow rib, a zigzag of ribs on its flanks |
| 889-C | Lifting spring | 2 | Ochre | 872 × 56 | 9600 | Round wire wound 58.5 times, ends ground flat |
| 889-F | Pull rod | 2 | Steel | 1199 × 22 | 3400 | Turned rod, square head, a real thread at the other end |
| 889-H | Swan-neck link | 4 | Ochre | 341 × 68 × 10 | 900 | Thick plate link, bent once, two eyes |
| 889-G | Rod fork | 2 | Frame | 58 × 42 × 36 | 960 | Small forged fork: two cheeks on a thick bridge |
| 889-E | Spring cap | 2 | Steel | 18 × 54 | 700 | Turned cap: a rim, a step into the spring, a pad for the nut |
| 889-D | Guide tube | 2 | Steel | 840 × 27 | 600 | Drawn tube, both mouths opened out |
| 898 | Hinge pin | 4 | Ochre | 136 × 20 | 700 | Ground pin: low head, ring groove, a long lead-in |
| 890-C | Wedge | 14 | Ochre | 46 × 12 × 12 | 320 | Forged wedge, its head struck round |
| 883 | Bush | 8 | Bronze | 20 × 28 | 600 | Sleeve with chamfered ends and an oil groove inside |

## Numbers that passed, in the hatch's own millimetres

The hatch leans, so everything but the lug is **(x, s, t): s down from the hinge line, t out from the rim's plane.**

```python
H = lambda x, s, t: (x, 2120-.069756*s+.99756*t, 14600-.99756*s-.069756*t)      # robot mm; tools take metres
# back again: s = -((Y-2120)*.069756+(Z-14600)*.99756), t = (Y-2120)*.99756-(Z-14600)*.069756
def hull(o, P): return build(('hull', [tuple(v/1000 for v in p) for p in P]), r.parts[o.name].at)
def side(o, x, out, l, deep, sl):               # a pocket in a face across X; l is an outline of (s, t); out is 1 or -1, the way the face looks
    r.cut(o, hull(o, [H(x+d, s, t) for q, d in ((l, out*5), (l, 0), (inset(l, sl), -out*deep)) for s, t in q]))
def bar(o, s, out, a, b, w, h):                  # a rib standing on a face across s, from a to b, each (x, t); w wide, h high
    dx, dt = b[0]-a[0], b[1]-a[1]; n = math.hypot(dx, dt); u = (-dt/n*w/2, dx/n*w/2)
    r.join(o, hull(o, [H(p[0]+k*u[0]*f, q, p[1]+k*u[1]*f) for q, f in ((s-out*2, 1), (s, 1), (s+out*h, .5)) for p in (a, b) for k in (-1, 1)]))
```

- **888,** the right one. Pockets sloped 3, corners 6 to 8. Face X 494.5, 9 deep: (62, 24) (130, 24) (130, 62) (104, 62) (62, 36). Face X 503.5, 9 deep: s 188..222, t 33..64. Face X 527.5: 8 deep (62, 24) (130, 24) (130, 60) (104, 60) (62, 36); 6 deep s 188..252 and s 288..352, t 25..61: the post lies on this face, and 10 along its edge must stay.
  **Plain stay:** the leg's face X 503.5 from s 225 to 341, where the fork slides past; its front t 71.5; the underside t 14.8; a ring 10 wide round both M12 threads (s 170 and 270, t 46).
- **920,** in robot (Y, Z), the right one. Pockets in all four cheek faces, X 430.5 and 468.5 9 deep, X 530 and 560 7 deep: Y 1985..2072, Z 14581..14604, sloped 3. A gusset from foot to cheek, X 431.5..467.5 and 531..559: (Y, Z) (1922, 14577) (1945, 14577) (1945, 14606). Two screw heads and washers sit at Y 1900, X 455 and 525: nothing new within 14 of them.
- **899,** the right one. Bays in the outer face X 540, 7 deep, sloped 4, corners 8, t 24..66, s 395..515, 565..675, 725..865, 895..1035, 1085..1195, 1245..1285, 1315..1395, 1445..1515. Its back holds the spring's groove: 12 of metal are left there, no more.
- **890-A.** The flanks' walls are 5 thick and the hollow behind them is a hole of the design: **nothing can be cut, all form stands out.** On s 340 and s 380 a zigzag of `bar`s 9 wide, 7 high: x -484..484 in twelve strokes between t 81 and 123. Short single bars broke off. Its outer side t 131.8 carries the rubber sheet: leave it.
- **890-D.** The same on s 150 and s 118: x -340..340, ten strokes, t 82 to 111. The saddles at |x| 356..400 carry the roller.
- **889-C.** See below.
- **889-G.** In both outer sides, X 460.5 and 502.5, a pocket 3 deep, s 261..281, t 33..53, sloped 1, corners 5; in the bridge's end, s 287, two pockets 3 deep, X 464..471 and 492..499, t 32..54. **Both sides t 27 and t 59 slide on the arm's shelf:** the left fork stands turned over. No corner cut off there, only the broken edge.
- **889-H** as drawn, edges broken 1.5: two lie flat against each other, face to face, and any link may be either.
- **889-F.** Shank radius 7.9, 16 sides. The thread on the last 230: V-grooves every 8, no spiral, .9 deep, but **only .25 deep from 962 to 1012** along the rod, where cap and nuts sit.
- **889-E.** Both faces sunk 2: towards the spring inside radius 13.2, towards the nut between radius 17 and 22.5. No spigot: the cap comes in from the side, past the spring's end.
- **898.** A blind bore in the head's end, radius 4, 56 deep: such pins are hollow, and this one bore is allowed. The far end tapers to radius 6.8 over 4.5.
- **889-D.** Both mouths opened 1.2 at 45°.
- **890-C.** Face X 540.7 bears on the post nearly to both ends: there the sides s come in by .6 at most. On the free face X 552.8 head and tip are drawn in, 2.6 on each side s, and 3 down at the head over 5, 4 at the tip over 10.
- **883.** An oil groove inside, radius 10.4, 2.8 wide, in the middle.

**The spring.** (al along the spring from its upper end, wire radius 6.75, five corners, 16 steps a turn.) Turned another way or with fewer turns it misses the box the check wants by 2 mm, because the ends are ground flat over a sloping axis; with E under 2 the ground ends get thinner than 6:

```python
def spring(o):
    X, S0, T0, L, R, W, K, N, E = 481.5, 370.4, 43, 870, 21.25, 6.75, 16, 58.5, 2; rows = []
    e = lambda n: E+27*max(0, n-.5)                                                              # an end turn: half of it flat, then up beside the next
    c = lambda n: e(n) if n < 1 else E+13.5+(L-2*E-27)/(N-2)*(n-1) if n < N-1 else L-e(N-n)     # 1.4 of air between the others
    for i in range(round(N*K)+1):
        n = i/K; q = math.radians(90+360*n); h = c(n); m = []
        for j in range(5):
            a = math.radians(72*j); ra = R+W*math.cos(a); al = h+W*math.sin(a)
            for w, d in ((0, h), (L, L-h)):
                if (al < 0 if w == 0 else al > L): al = w; ra = R+math.copysign(math.sqrt(max(0, W*W-d*d)), math.cos(a))        # ground flat
            m.append(H(X+ra*math.cos(q), S0+al, T0+ra*math.sin(q)))
        rows.append(m)
    m = rings(r, o, rows, place=lambda x, y, z: (x/1000, y/1000, z/1000)); b = bmesh.new(); b.from_mesh(m)
    bmesh.ops.triangulate(b, faces=b.faces[:]); b.to_mesh(m); b.free(); r.swap(o, m)               # the twisted faces at the ends count as folded otherwise
```

## In this run

- `from curved import *` after `chest`. Each part: `r.body(o)`, joins, pockets, `broken(o, c)`, `r.holes(o)` last. `broken` with 3 on 888, 920, 890-A and 890-D, 4 on 899, 1.5 on 889-H and 889-G, 1 on 890-C; none on the spring and on turned parts: chamfer in the profile.
- `r.relieve('888', '920', '899', '890-A', '890-C', '890-D', '889-E', '889-F', '889-G', '883')`; `r.coil('889-C', 'wound from round wire, its ends ground flat')`; `r.plain(920, 'the sole that lies on the tunnel roof', '-Z')`.
- `r.as_drawn`: 889-H (two link plates lie flat against each other), 889-D (a drawn tube), 889-F (a drawn bar with a thread). No more: the check takes three.
- **Copies:** 888, 920 and 899 have a mirrored left one with a number of its own; the ribs' two ends are alike, and 890-A stands at six heights: keep it the same left and right.
- **Where this run could stay dull:** the lug's foot, the posts' long sides, the ribs' ends, the rod. Look at each.
- **Yours on top, within the triangles:** a raised boss round the arm's eye and round each bolt, a fillet where the neck bends, a lightening step at the lug's foot, a pad under each wedge's slot on the posts, the struck head of the wedge, forged eyes on the fork.
- **Order:** 888, 920, 899, 890-A, 890-D, 889-C, 889-G, 889-H, 889-F, 889-E, 898, 889-D, 890-C, 883.

## Done

`r.finish(budgets={'CH-888': 2000, 'CH-920': 2200, 'CH-899': 2800, 'CH-890-D': 2000, 'CH-890-A': 1900, 'CH-889-C': 9600, 'CH-889-F': 3400, 'CH-889-H': 900, 'CH-889-G': 960, 'CH-889-E': 700, 'CH-889-D': 600, 'CH-898': 700, 'CH-883': 600})` prints PASS for all 14, in at most 2 rounds. Report as the shared page says.

**Coordinator,** from the root of the worktree `swarm/M3`, one Blender at a time: `start.jpg` and `facts.txt` in `models/chest/work/chest_hatch_lift/` are drawn on this data (not in git). Each round `python3 models/chest/src/run.py chest_hatch_lift`, then `run.py chest_hatch_lift look 888 920 890-A` to see parts large.
