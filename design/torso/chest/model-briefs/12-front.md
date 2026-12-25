# Run 12: the front armour, ten folded plates round the intake

**Plain test shapes with the numbers below passed for all ten plates, export and all.** Take the numbers, not their plain look.

Read [README.md](README.md) first; with it this brief is complete. RUN is `chest_front`. Size: about 25 steps.

This is the robot's breast, seen from outside for the whole game. The player hangs each plate on a rib frame, by hand or hoist, and locks it with yellow cams from behind: he sees both sides. You shape the right half; a script mirrors the left.
**Look once** at `design/torso/images/ch01-armour.jpg`, the approved look: the pectoral plates are calm, heavy facets with strong broken edges, not a mosaic of panels. **Where they go,** once: `design/torso/chest/parts/front-together.jpg`.

## Parts

All in `Ivory`, one copy each side, aluminium plate 20 thick with lugs welded on behind. No second finish.

| CH- | Part | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- |
| 908 | Chin plate | 1357 × 1017 × 620 | 2260 | Lower front, folded once, with its floor, which is seen from below |
| 909 | Corner plate | 762 × 620 × 599 | 1660 | Lower outer corner: a triangle in front, a long wall outside |
| 910 | Lower side plate | 897 × 766 × 285 | 1660 | Side below the seam at Z 14 |
| 911 | Upper side plate | 797 × 768 × 300 | 1660 | Side above it |
| 912 | Shoulder plate | 840 × 710 × 423 | 1660 | Round the shoulder, folded once |
| 913 | Lower face plate | 1474 × 897 × 398 | 1840 | Big front below the seam, a corner cut out for the intake |
| 914 | Upper face plate | 1616 × 777 × 351 | 1840 | Big front above it, reaching round the intake |
| 915 | Lower cheek strip | 1396 × 346 × 84 | 1660 | Edge beside the hatch, which the pilot climbs past |
| 916 | Upper cheek strip | 976 × 385 × 64 | 1660 | The same above the seam |
| 917 | Brow plate | 1428 × 1100 × 559 | 2320 | Slope on top, folded once |

## The form: raised fields, one band, bays behind

- **Outside** calm fields stand 9 proud, their sides sloped over 14, corners cut off 50 at 45°, 45 in from every edge. Between two plates that leaves a channel 90 wide, and **one upright band 70 wide at x 1.31 to 1.38** runs from the chin's floor over the face to the brow. It has to read from a few metres: no thin grooves, no more fields than listed.
- **Behind each field** a milled bay, 12 deep, sides sloped over 10, corners cut off 30; ribs stay where the frame's webs (x .705 to .735, 1.28 to 1.31) and shelves (Z 12.69, 13.31, 14.77, 15.19) carry the plate.
- **The cheek strips** have a neighbour 30 beside them: sunk fields instead, 7 deep outside and 6 deep behind, the same outline smaller by 12. That leaves 7 of 20: no deeper.
- **Yours on top of that:** rounder inner corners in the bays, a weld bead 4 wide where a lug meets its plate, a gusset at the lugs where the fields leave room, and the far arms of 913 and 914 round the intake, which the test left bare.

## Tool: `Face`

`from curved import *` after `chest`; read `class Face`, `inset`, `clipped`, `parted` in `models/chest/src/curved.py` (120 lines). A Face is one slanted face, flat or folded, from its corners in robot metres; fields follow the fold by themselves.

```python
FY = lambda x, z: 2.22-.20*(x-.62)+.05*(z-14.2)
F = [(x, FY(x, z), z) for x, z in ((.68, 13.10), (1.98, 13.22), (2.30, 14.62), (1.98, 14.78), (.68, 14.78))]
R = [(.62, 1.95, 12.60), (1.60, 1.82, 12.60), (2.05, 1.66, 13.10), (2.40, 1.45, 14.80), (2.05, 1.17, 15.33), (.62, 1.17, 15.33)]
MID = (1.4, 1.5, 14); back = lambda p: (p[0], 1.135, p[2]); on = lambda *P: Face(*P, inside=MID)
face, chin, floor = on(*F), on(R[0], R[1], F[1], F[0]), on(R[0], R[1], back(R[1]), back(R[0]))
corner, cornerw = on(R[1], R[2], F[1]), on(R[1], R[2], back(R[2]), back(R[1]))
side, sidew = on(R[2], R[3], F[2], F[1]), on(R[2], R[3], back(R[3]), back(R[2]))
sh, shw = on(R[3], R[4], F[3], F[2]), on(R[3], R[4], back(R[4]), back(R[3]))
brow, cheek = on(R[4], R[5], F[4], F[3]), on(R[0], F[0], F[4], R[5])
pad = lambda o, f, line, k=.05: f.proud(r, o, clipped(line, k), .009, .014)
bay = lambda o, f, line, k=.03: f.sunk(r, o, clipped(line, k), .012, .010, back=.020)
def cutz(f, line, z, gap, ax='y', X=(1, 2)):            # part an outline at height z, lower part first; X: two places on the other axis
    mid = lambda l: sum(f.at(*p, 0)[2] for p in l)/len(l)
    return sorted([l for l in parted(line, *f.seen(ax, [(X[0], z), (X[1], z)]), gap) if len(l) > 2], key=mid)
def level(P, Q, z=14.0): k = (z-P[2])/(Q[2]-P[2]); return tuple(p+(q-p)*k for p, q in zip(P, Q))
def half(f, A, B, upper):                               # side and sidew below or above the seam; A, B: the two edges it crosses
    mid = lambda l: sum(f.at(*p, 0)[2] for p in l)/len(l)
    return sorted([l for l in parted(f.line, f.uv(level(*A)), f.uv(level(*B)), .0001) if len(l) > 2], key=mid)[upper]
```

**Fields and bays that passed.** `in .045` is `inset(f.line, .045)`; four or five pairs are an outline for `f.seen`.

| CH- | Fields outside | Bays behind |
| --- | --- | --- |
| 908 | chin in .045, parted along `chin.seen('y', [(1.345, 12.7), (1.345, 13.1)])` by .07. Floor in .045, parted at x 1.345 and at y 1.50 by .07 | chin in .070 without what lies left of x .77, parted at x 1.295 by .10. Floor, seen z: (.765, 1.17) (1.25, 1.17) (1.25, 1.78) (.765, 1.84); (1.34, 1.17) (1.53, 1.17) (1.53, 1.74) (1.34, 1.76) |
| 909 | corner in .045. Wall: `cutz(cornerw, in .045, 12.86, .06, 'x', (1.2, 1.6))`, corners .04 | wall only: `cutz(cornerw, in .075, 12.735, .09, 'x', (1.2, 1.6))[1]`. **None behind the triangle:** a wall of 0.3 is left at (1.781, 1.753, 12.802) |
| 910 | both faces: `half(f, (R[2], R[3]), B, 0)`, in .045, `cutz` at 13.50 by .06, seen x, X (1.2, 1.5). B is (F[1], F[2]) for `side`, (back(R[2]), back(R[3])) for `sidew` | the same half in .075, `cutz` at 13.31 by .08, upper part |
| 911 | the same with 1 for the upper half, `cutz` at 14.36 | in .075, `cutz` at 14.77 by .08, lower part |
| 912 | sh in .045. shw in .045, `cutz` at 15.06 by .06, seen x, X (1.15, 1.4), corners .04 | sh in .075, `cutz` at 14.80 by .08, X (2.05, 2.3), upper part. shw in .08 |
| 913 | seen y: (.735, 13.155) (1.31, 13.208) (1.31, 13.52) (.735, 13.52); (.735, 13.58) (1.31, 13.58) (1.31, 13.945) (.735, 13.945); (1.38, 13.215) (1.93, 13.265) (1.99, 13.47) (1.38, 13.47) | seen y: (.765, 13.165) (1.25, 13.212) (1.25, 13.275) (.765, 13.275); (.765, 13.35) (1.25, 13.35) (1.25, 13.63) (.765, 13.63); (.765, 13.67) (1.25, 13.67) (1.25, 13.935) (.765, 13.935); (1.345, 13.35) (1.80, 13.35) (1.80, 13.60) (1.345, 13.515) |
| 914 | seen y: (.735, 14.055) (1.31, 14.055) (1.31, 14.36) (.735, 14.36); (.735, 14.42) (1.31, 14.42) (1.31, 14.725) (.735, 14.725) | seen y: (.765, 14.065) (1.25, 14.065) (1.25, 14.37) (.765, 14.37); (.765, 14.41) (1.25, 14.41) (1.25, 14.725) (.765, 14.725); (1.345, 14.55) (1.48, 14.55) (1.95, 14.665) (1.95, 14.725) (1.345, 14.725) |
| 917 | brow in .045, parted along `brow.seen('z', [(1.345, 1.2), (1.345, 1.9)])` by .07, each `cutz` at 15.10 by .06 | seen z: (.775, 1.23) (1.245, 1.23) (1.245, 1.80) (.775, 1.95); (1.345, 1.23) (1.88, 1.23) (1.72, 1.80) (1.345, 1.88) |

**915 and 916,** on `cheek`, seen x as (y, z), corners .03, outside `cheek.sunk(r, o, l, .007, .010)`, behind `cheek.sunk(r, o, inset(l, .012), .006, .004, back=.020)`:
- 915: (1.89, 12.65) (1.935, 12.65) (2.06, 12.96) (2.06, 13.05) (1.89, 13.05); (1.89, 13.11) (2.00, 13.11) (2.00, 13.50) (1.89, 13.50); (1.89, 13.56) (2.01, 13.56) (2.01, 13.95) (1.89, 13.95)
- 916: (1.89, 14.05) (2.05, 14.05) (2.05, 14.34) (1.89, 14.34); (1.89, 14.40) (2.05, 14.40) (2.05, 14.68) (1.89, 14.68); (1.89, 14.74) (2.12, 14.74) (2.12, 14.78) (1.89, 14.885)

## In this run

- **Broken edges: 4,** with `broken(o, .004)` before `r.holes(o)`. It leaves out what would tear and says how much. In the test 910, 911 and 916 kept many sharp edges (911: 5 of 13 m, 916: 11 of 12): try the same on the bare `r.body` **before** the fields there. The outer edges are what makes this armour look like the picture, so they matter more than any field.
- **The intake's ochre frame** lies on the face over X 1.36 to 2.18, Z 13.50 to 14.70: nothing stands out there. Behind the hole's edge the design has already milled the plate to 12, from (1.42, 13.575) (1.935, 13.69) (2.105, 14.635) (1.52, 14.49) inwards: no bay may reach it.
- **Four tapped holes** beside the seam, at Z 13.977 and 14.027, x .83 and 1.17, end 7 under the outside: nothing is sunk there.
- **Lugs behind** stand at x .736 to .751 and 1.311 to 1.326 (seen from the front) and near (2.0, 13.33), (2.3, 14.75), (2.2, 14.79): bays stay 15 clear, or the check reports kept points moved.
- **A sunk field that would cut a bay's floor under 6** fails: the test has none on the raised plates.
- `r.relieve(908, 909, 910, 911, 912, 913, 914, 915, 916, 917)`. No `r.plain`, no `r.as_drawn`.
- **Order:** 913 with 914, 908, 917, 912, 909, 910 with 911, 915 with 916.

## Done

`r.finish()` prints PASS for all ten, in at most 2 rounds. Report as the shared page says.

**Coordinator,** from the root of the worktree `swarm/M3`, one Blender at a time: `start.jpg` and `facts.txt` in `models/chest/work/chest_front/` are drawn on this data (not in git). Each round `python3 models/chest/src/run.py chest_front`, then `run.py chest_front look 913 917` to see parts large.
