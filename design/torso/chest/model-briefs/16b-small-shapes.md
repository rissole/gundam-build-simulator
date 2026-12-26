# Run 16b: the pull bar's spring, the arm's stop block and its rubber face, the shoulder's dust lip

**Plain test shapes with the numbers below passed for all four, export and all.** Take the numbers, not their plain look.

Read [README.md](README.md) first; with it this brief is complete. RUN is `chest_small_shapes`. Size: about 10 steps.

Four small parts the player holds close to the eye. The **spring** pushes the belly's pull bar back up. Two **stop blocks** stand on the shoulder's web, a third goes round with the arm and knocks against the **rubber faces** pushed over their ends. The **dust lip** is half a rubber ring in the shoulder's mouth; it wipes the arm's ball.
**Where they go,** view once: `design/torso/chest/parts/turn-apart.jpg` for the stops, `sockets-apart.jpg` for the lip.

## Parts

| Number | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| CH-957 | Bar spring | 2, one mirrored | Chrome | 20 × 15 × 6, with its hook 42 long | 420 | One bent strip of spring steel: two leaves folded under the bar, a long hook under the ear |
| CH-828 | Stop block | 3 | Ochre | 65 × 55 × 41 | 960 | A forged block, waisted between its two screws, on a flat foot |
| OR-828 | Rubber face | 2 | Rubber | 41 × 36 × 33 | 420 | A moulded cap: thick pad with crush grooves, two lips that grip, *relieve* |
| CH-843 | Dust lip | 2 | Rubber | 568 × 370 × 35 | 1100 | Half a ring with two wiping edges, grease grooves between them and an outer lip against dust |

`r['OR-828']` finds the rubber face: it is hardware, with a number of its own. The others go by 957, 828, 843.

## Numbers that passed, robot millimetres

**957.** The design draws a slanted bar as the room it takes; nothing of that need stay but its top under the pull bar. The ear beside it ends at X 214, its lower jaw at Z 11890.
- **Leaves:** a strip 1.5 thick, X 216 to 222, along this line of (Y, Z), corners bent to 2: (1195, 11889.2) (1181.5, 11889.2) (1200.5, 11897.6) (1181.5, 11905.8) (1186.5, 11913.75) (1200, 11913.75) (1202.6, 11911.6). Its top face must be flat at Z 11914.5 from Y 1190 to 1199 over the whole width: the bar lies there.
- **Hook:** the same strip, Y 1186 to 1194, along (X, Z), corners 1.6: (219, 11889.2) (184.2, 11889.2) (183.4, 11894.5) (181.6, 11896.5). It runs under the jaw and springs up behind it. Nothing of it may stand above Z 11890 between X 186 and 214.
- Thinner than 1.5 is refused. Each bend 3 facets a quarter turn; the strip in one go, all rows in one `rings`:

```python
def way(a, b): l = math.hypot(a[0]-b[0], a[1]-b[1]); return (a[0]-b[0])/l, (a[1]-b[1])/l       # from b to a
def strip(r, o, line, t, lo, hi, place):          # line: (u, v), its corners already bent; place(u, v, across) gives robot metres
    rows = []
    for i, p in enumerate(line):
        a, b = line[max(0, i-1)], line[min(len(line)-1, i+1)]; d = way(b, a); one = way(p, a) if i else d; k = t/2/max(.5, d[0]*one[0]+d[1]*one[1]); n = (-d[1]*k, d[0]*k)
        rows.append([(p[0]+s*n[0], p[1]+s*n[1], w) for s, w in ((1, lo), (1, hi), (-1, hi), (-1, lo))])
    return rings(r, o, rows, place)               # then r.swap(o, ...), and r.join(o, ...) for the hook
```

**828 and OR-828** are pieces of a ring round the line Y 0, Z 14400. `Q(R, q, x)` is the point X = x, Y = R cos q, Z = 14400 + R sin q.
- **828** runs from R 314 to 340 and q 208.1 to 218.7, X 1700 to 1741; its screws stand at R 327.5, q 210.2 and 216.5. **Must stay:** the back at X 1700, both ends, and the last 2 degrees of its inner and outer side, where the rubber grips.
- Waist: from the inner and from the outer side a `hull` cutter, at the side q 213.4 ± 2.75 from X 1707.5 up, at its floor 6 deep q 213.4 ± 1.05 from X 1711 up, open to the front. The foot at the back stays whole.
- Front: a valley between the screws, q 213.4 ± 2.1 at X 1743 down to ± .9 at X 1735.5.
- `broken(o, .0012)`, then `r.holes(o)`.
- **OR-828:** pad q 218.7 to 219.7, R 311.2 to 342.8, one lip 2.8 thick over either side of the block. **Its inside must stay, all of it.** In the pad's outer face two grooves along X at R 320.6 and 333.4: 5.8 wide at the face, from X 1704.5 to 1736.5; 2 wide at the floor, q 219.2, from X 1707 to 1734. A groove that runs out at the ends cuts its seat on the web: refused. Then `broken(o, .0008)`.

**843.** The design's solid could not be read until now; `facts.txt` has it. Its shape is settled here from what stands round it: the ring half outside it (a ball of radius 365), the bronze liner that ends at 224.5, the arm's ball of radius 345 it wipes.
- An outline of (along, radius) round the ring's line, turned: (224.5, 287.8) (232, 281.8) (239.8, 275.2) (247.5, 268.3) (255, 261.2), the back in the ring, **must stay**; (255, 257.5) (250.5, 255) (250.5, 251.5) (253.5, 246) (253.5, 240.5) (249.5, 238.5) the dust lip, leaning on the ball; (243, 247) (241, 247.5) groove; (237, 242.2) (234, 244.8) second wiping edge; (231.5, 254) (229.5, 254.5) groove; (225.6, 252.4) (224.5, 253.3) first wiping edge.
- Turned in the design's own place, with its two cut ends:

```python
def lip(o):
    p = r.parts[o.name]
    def swap(s): return (*s[:3], [(a/1000, b/1000) for a, b in LINE], 48) if s[0] == 'turn' else (s[0], swap(s[1]), *s[2:]) if s[0] in ('cut', 'moved') else s
    r.swap(o, p.face(build(swap(D.solid(p.piece.add[0])), p.home)))
```

- The wiping edges stand up to 6.5 mm into the ball: rubber, squeezed. Not further in than a ball of radius 338.5. Walls between grooves 6 mm or more. The two halves meet end to end, so nothing may differ from one end to the other.

## In this run

- `from curved import *` after `chest`: `build(('hull', [corners]), at)` for wedges in robot metres with `at = r.parts[o.name].at`, `rings`, `broken`.
- `r.relieve('OR-828')`; `r.hands('957', 'one bent for the right ear, one for the left')`; `r.together('957', "its hook springs over the ear's lower jaw")`. No `r.plain`, no `r.as_drawn`, no `r.coil`: the spring isn't a coil in a sleeve.
- **Where this run could stay dull:** the block's two broad sides, the back of the lip, the rubber's outer sides. Look at each.
- **Yours on top, within the triangles:** the spring's end rolled, its hook with a waist where it leaves the leaves; on the block a raised ring round each screw's end and forging draft on the foot; on the rubber small ribs along the outer sides and a lead-in at the lips' tips; on the lip a seam or a row of shallow grip notches in its outer end, the same at both ends.
- **Order:** 828, OR-828, 957, 843.

## Done

`r.finish(budgets={'CH-843': 1100}, grow={'CH-957': .036})` prints PASS for all 4, in at most 2 rounds. Report as the shared page says.

**Coordinator,** from the root of the worktree `swarm/M3`, one Blender at a time: `python3 models/chest/src/run.py chest_small_shapes start` draws `start.jpg` and `facts.txt` into `models/chest/work/chest_small_shapes/` (done, not in git). Each round `run.py chest_small_shapes`, then `run.py chest_small_shapes look 957 OR-828 843`.
**For Build Sequence:** the spring is left-handed on one side and right-handed on the other; it ought to be CH-957-R and CH-957-L.
