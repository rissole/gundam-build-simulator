# Run 15: the hatch, its handles, catch, hinge arm and back plate

**Plain test shapes with the numbers below passed for all 15 parts, export and all.** Take the numbers, not their plain look.

Read [README.md](README.md) first; with it this brief is complete. RUN is `chest_hatch`. Size: about 35 steps.

The door in the robot's breast. Three dark plates are bolted to a frame from behind, so no screw shows. Two ochre bars lie in ochre recesses; the lower one turns a shaft with two hooks, which let go of the strikers. A motor climbs round the yellow hinge gear and lifts the door. The player builds it lying on trestles, sees every part from both sides, and pulls it shut by hand.
**Look once** at `design/torso/images/ch01-armour.jpg`, "sternum hatch": dark, calm, heavy broken edges, only the recesses ochre. **Where they go,** once: `design/torso/chest/parts/hatch-apart.jpg`.

## Parts

| CH- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 892-A, -B, -C | Armour, top, middle, bottom | 1 each | Frame | 1200 × 560 × 180 | 2080, 1960, 1990 | Plate 12 thick, folded back at the sides: raised fields, milled bays behind, gussets in the folds |
| 893-A | Handle recess | 2 | Ochre | 560 × 150 × 78 | 990 | Pressed tray: lip round its mouth, swaged floor |
| 893-B | Handle bar | 2 | Ochre | 400 × 22 | 1020 | Turned grip with rings |
| 893-C | Bar foot | 2 | Steel | 40 × 56 × 54 | 680 | Turned stub on a plate, a cone behind |
| 881-A | Catch shaft | 1 | Steel | 955 × 18 | 2150 | Ground shaft, waisted between its hubs |
| 881-B | Hook | 2 | Ochre | 149 × 64 × 32 | 990 | Forged hook, two teeth, I-section arm |
| 881-C | Inside lever | 1 | Steel | 125 × 57 × 30 | 960 | Hub and flat arm |
| 881-D | Handle arm | 2 | Frame | 89 × 109 × 30 | 1020 | Forged elbow on a hub |
| 884 | Shaft block | 2 | Frame | 62 × 88 × 44 | 1110 | Cast bearing block |
| 888 | Hinge arm | 2, one mirrored | Frame | 136 × 343 × 55 | 1900 | Forged arm: eye, bearing, ribbed foot |
| 895-A | Back plate | 1 | Grey | 1174 × 1672 × 126 | 2200 | Pressed inner skin, six panels |
| 895-B | Red knob | 1 | Red | 27 | 760 | Turned knob |
| 896 | Hinge gear | 1 | Ochre | 112 × 27 | 2000 | Spur gear, real teeth, sunk web |

## Numbers that passed, in the hatch's own millimetres

The hatch leans, so everything here is **(x, s, t): s down from the hinge line, t out from the rim's plane.**

```python
H = lambda x, s, t: (x, 2120-.069756*s+.99756*t, 14600-.99756*s-.069756*t)      # robot mm; tools take metres
# back again: s = -((Y-2120)*.069756+(Z-14600)*.99756), t = (Y-2120)*.99756-(Z-14600)*.069756
OUT = (0, .99756, -.069756)
def hull(o, P): return build(('hull', [tuple(v/1000 for v in p) for p in P]), r.parts[o.name].at)
def rows(o, R): return hull(o, [H(x, s, t) for l, t in R for x, s in l])
def rect(x0, x1, s0, s1, k=0): l = [(x0, s0), (x1, s0), (x1, s1), (x0, s1)]; return clipped(l, k) if k else l
def pad(o, l, t, out, high, sl, bite=3): r.join(o, rows(o, [(l, t-out*bite), (l, t), (inset(l, sl), t+out*high)]))
def bay(o, l, t, out, deep, sl, over=20): r.cut(o, rows(o, [(l, t+out*over), (l, t), (inset(l, sl), t-out*deep)]))
def side(o, x, out, l, deep, sl):               # a pocket in a face across X; l is an outline of (s, t)
    r.cut(o, hull(o, [H(x+d, s, t) for q, d in ((l, out*5), (l, 0), (inset(l, sl), -out*deep)) for s, t in q]))
```
`out` is 1 or -1, the way the face looks. A hull doesn't care which way its corners run. Where no slope is given it was 2 to 4, on 881-C and -D 1.5.

- **892.** Fields, 9 proud, sides sloped 14, corners 50, X ±455: A s 330..560; B 645..862 and 898..1115; C 1200..1440. Bays behind, from t 138, 9 deep, slope 10, corners 30, X 25..430 and mirrored: A s 390..510; B 735..850 and 910..1025; C 1255..1385. Gussets 8 thick in each fold, (|x|, t) = (590, 20) (590, 80) (546, 111) (546, 104), at s A 200, 330, 470; B 760, 1000; C 1250, 1400, 1550.
- **893-A,** upper copy. Lip: rect ±242, s 172..279, corners 14, from t 152 to 158, sloped 3, then its mouth cut free, X ±223, s 187..263. Floor, t 88.5: pads 3 high round the slots, |x| 140..200, s 193..257; a swage X -134..66, s 200..250, 3 high, and 3 sunk behind it (X -130..62, s 204..246, from t 85.5).
- **893-B.** Turned down to radius 8.9 over X -128..-46, -34..34, 46..128: three grips, two rings.
- **893-C.** Behind the plate a cone, radius 13 at t 79.8 down to 7.6 over 13. Corners cut 8.
- **881-A.** Radius 7 over |x| 22..148, 192..277, 323..430; between them sit the hubs.
- **881-B.** Arm, both sides (X 286.5, 313.5), 5 deep: s 1637..1653, t -77..8. The block's back corner cut from (s 1632, t -1) to (1605, 24), the nose from (1646, -90) to (1631, -68); a web (1640, 20) (1658, 20) (1650, 48) (1640, 48).
- **881-C.** Arm, X ±7, 3 deep: s 1598..1608, t -50..24, corners 3.
- **881-D.** Upright, X 163 and 177, 4 deep: s 1550..1571, t 38..48. Gusset in the elbow (1552, 53) (1570, 53) (1552, 72). At the hub it widens from ±6 at s 1590 to ±13 at s 1609, t 42..52.
- **884.** Faces t 16 and 72: a pocket 8 deep, X 461..493, s 1601..1649. Its four long edges cut 7.
- **888,** the right one. Face X 445, 10 deep: (s, t) = (190, 27) (250, 27) (250, 78) (190, 92) and (118, 72) (172, 72) (172, 96) (118, 102). Face X 490, 7 deep: (66, 84) (150, 88) (150, 102) (66, 104). Face t 14.8, 9 deep: X 456..479, s 132..300. Outer edge, from (s 310, t 80) to (115, 116), as a `Face`, 8 deep: X 455..480, s 124..205 and 215..300.
- **895-A.** Panels towards the pilot, from t 4.5, 7 proud, slope 10, corners 45, |x| 22..478: s 152..680, 720..1200, 1240..1540. Bays on the works' side, from t 13.8, 6 deep, slope 4, corners 30, |x| 45..450: s 195..330, 390..510, 570..665, 735..870, 895..1025, 1095..1185, 1255..1385, 1455..1525.
- **895-B.** A groove round it 6 wide, down to radius 11.8.
- **896. 32 teeth, module 3.5:** root radius 51.8, pitch 56, tip 59.3; half a tooth's width, in pitches: .31, .245, .135. **A gap, not a tooth, points at the pinion,** (Y, Z) direction (57.5, -66.2). Both webs sunk 6 between radius 26 and 45. Bore 9.5 cut by you: the design has it in its outline, not as a hole.

## Traps

- **Shallow doesn't count:** 893-B with grooves 1.6 deep had 0% form, with 2.3 it passed; 881-A needs 2.
- **A plate vanishes where front and rear fields disagree.** Under every field's channel only the bare plate is left: 3.3 on 895-A, 3 on 892. So bays end inside the field's **top,** not its outline. On 895-A the channels lie on the ribs at s 700 and 1220 for that reason.
- **A cutter wound the wrong way eats the part and leaves its own inside.** Build tools with `hull`, `r.solid` or `Face`; for a mesh of your own `recalc_face_normals`. After each part ask: is its volume still 73 to 122% of the design's?
- **The gear's end can't be one face of 192 corners,** it folds: each tooth's end by itself, then one face through the roots.
- **892's gussets** stay 20 clear of s 360, 540, 700, 1060, 1220 and 1420, where the ribs' tongues are; the posts reach X 540, t 90.5.
- **881-C:** the hook passes it on the shaft: nothing below the arm (s 1612) and nothing wider than ±7. The red knob covers it to t -57.
- **881-D:** the pin's hole runs up the middle, from s 1577: no side pocket below 1571. A screw's head sits on the corner at s 1545, t 36: that corner stays. Its wedge starts at t 42, or it hits the lever on its way in.
- **884, 893-C:** corners cut 10 moved kept points; 7 and 8 didn't.
- **888:** break the bare body's edges by 3 **first,** then the pockets, nothing after: the other way round 81 of 92 edges stayed sharp.
- Dark clouds in 895-A's bays on the sheet are its light: those faces are flat.

## In this run

- `from curved import *` after `chest`. Each part: `r.body(o)`, joins, pockets, `broken(o, c)`, `r.holes(o)` last. `broken` with 4 on 892, 2 on 884 and 895-A, 1.5 on 893-A and 881-B, 1 on 881-C and 881-D, .8 on 893-C; none on 893-B, 881-A, 895-B, 896: chamfer their ends yourself.
- `r.relieve('892-A', '892-B', '892-C', '893-A', '893-C', '884', '888', '895-A')`. No `r.plain`, no `r.as_drawn`, no second finish.
- `r.together(896, 'on the chest before the hatch comes', '888-R', '883', '887-B', teeth=['889-B'])`: those aren't checked against it, so keep the gear inside radius 59.3 and X 496.5 to 523.5.
- **Where this run could stay a box:** 892's side folds, 893-A's rim, 881-D's upper arm, 884's ends. Look at each.
- **Yours on top:** weld beads at 892's gussets, a step along its folds, rounder inner corners in all pockets, a shoulder where 881's arms leave their hubs, a boss round 888's screws, a crowned knob.
- **Order:** 892-B, A, C, 895-A, 888, 881-B, 881-D, 881-C, 884, 893-A, 893-B, 893-C, 896, 881-A, 895-B.

## Done

`r.finish(budgets={'CH-893-C': 680, 'CH-881-A': 2150, 'CH-895-B': 760, 'CH-896': 2000}, grow={'CH-892-A': .024, 'CH-892-B': .024, 'CH-892-C': .024})` prints PASS for all 15, in at most 2 rounds. Report as the shared page says.

**Coordinator,** from the root of the worktree `swarm/M3`, one Blender at a time: `start.jpg` and `facts.txt` in `models/chest/work/chest_hatch/` are drawn on this data (not in git). Each round `python3 models/chest/src/run.py chest_hatch`, then `run.py chest_hatch look 892-B 888 896` to see parts large.
