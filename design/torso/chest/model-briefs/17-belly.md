# Run 17: the belly's sheets, its catch arm, and the yellow hooks and levers the player works

**Plain test shapes with the numbers below passed for all 11 parts, export and all.** Take the numbers, not their plain look.

Read [README.md](README.md) first; with it this brief is complete. RUN is `chest_belly`. Size: about 30 steps.

Three ivory **belly plates** hang one behind the other, each 30 further in than the one above. The player pulls the lowest down 0.8 m and the others follow: clack, clack, clack. A sloping ivory **panel** closes the gap under the breast, dark **covers** hide the legs. A long shaft behind the plates carries two **catch arms**, the **trip lever** that the pull bar presses, and at each end a **thumb tab** that lets the belly rise again. Each plate is built face down on the bench, so the player sees both sides of every sheet.
**Where they go,** view once: `design/torso/chest/parts/belly-apart.jpg`.

## Parts

| CH- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 951-A | Bottom skin | 1 | Ivory | 1604 × 213 × 500 | 1900 | Pressed sheet: three sunk fields, a swage across each |
| 951-B | Middle skin | 1 | Ivory | 1852 × 213 × 500 | 1900 | The same, wider |
| 951-C | Top skin | 1 | Ivory | 2100 × 213 × 500 | 1900 | The same, widest |
| 977-A | Panel skin | 1 | Ivory | 2200 × 700 × 310 | 1780 | Pressed sheet: raised fields, like the breast's |
| 978-A | Lower cover skin | 2 | Frame | 300 × 1880 × 850 | 1720 | Pressed sheet: three raised fields, two swages across each |
| 973-A | Catch arm | 2 | Steel | 22 × 61 × 125 | 1000 | Forged fork: two legs with an eye each, a web between them, a hub |
| 973-D | Trip lever | 1 | Ochre | 20 × 93 × 53 | 930 | Forged lever: fluted sides, a rib under its root, a heel at its tip |
| 973-E | Thumb tab | 2 | Ochre | 22 × 51 × 97 | 1120 | Lever with a thumb pad: grip ridges, a narrow neck |
| 974-A | Floor hook | 2, *relieve* | Ochre | 45 × 175 × 255 | 1720 | Heavy forged hook that carries the ladder of rails: I-section stem, gusset in its throat |
| 964 | Pick-up hook | 4, two mirrored, *relieve* | Ochre | 22 × 43 × 57 | 930 | Forged claw with a gusset in its corner |
| 977-G | Turn stud | 2 | Frame | ⌀ 26 × 99 | 560 | Quarter-turn stud: a slot in its head, a waist |

## The sheets: one press for all five

Real sheet keeps its thickness: what is sunk on one side stands up on the other. The check for bare flats sees both sides, and a raised side may be only 225 wide on the 951s and 382 on 978-A: that is why the fields carry swages. `from curved import *` and `import curved` after `chest`; read `class Face`, `inset`, `clipped` in `curved.py`.

```python
def on(o, f, rows): return build(('hull', [f.at(u, v, d) for l, d in rows for u, v in l]), r.parts[o.name].at)
J = lambda o, m: curved._safe(o, 'UNION', lambda: [m()]); C = lambda o, m: curved._safe(o, 'DIFFERENCE', lambda: [m()])
def press(o, f, line, t, h=.008, s=.010, beads=(), q=.005, w=.006):      # sheet t thick, pressed out through face f by h; each bead goes back in by q
    L = turned(line); M = inset(L, .002)
    J(o, lambda: on(o, f, [(L, .002), (L, 0), (inset(L, s), -h)])); C(o, lambda: on(o, f, [(M, t+.02), (M, t), (inset(M, s), t-h)]))
    for b in beads:
        b = turned(b); c = inset(b, .002)
        J(o, lambda: on(o, f, [(b, t-h-.002), (b, t-h), (inset(b, w), t-h+q)])); C(o, lambda: on(o, f, [(c, -h-.02), (c, -h), (inset(c, w), -h+q)]))
```

**Plain `r.join` and `r.cut` tore 978-A;** with `curved._safe` as above none tore. An outline is `clipped(f.seen('y', [(x, z), ...]), corner)`, robot metres.

**951-A, B, C.** `B(x, z, d) = (x, 1400-.375*(12200-z)-d, z)`, millimetres: d is the depth behind the top plate's outer face. Outer faces: C at d 0, B at 30, A at 60. Half width `w(z) = (647, 771, 895)[A, B, C]+.31*(z-11700)`.
- They slide 5 apart: **nothing outwards.** Press **inwards:** f is the sheet's back face, d 6 behind the outer one, corners x ±w at Z 11700 and 12200, `inside` a point in front; t .0056.
- Fields Z 11752 to 12098, corners .035: the middle one X ±182, one each side from X 218 to w(z)-84. Between them lie the stringers at X ±190 to 210, outside them the slant ribs.
- One swage a field, Z 11904 to 11946, corners .012: X ±135; X 265 to w(z)-131. It makes one line across all three plates when they hang down.

**977-A.** Outer face `Y = 1400+(z-12220)*600/310`, half width `860+240*(z-12220)/310`, t .0062, pressed **outwards.**
- Two long fields X ±685, Z 12234 to 12352 and 12408 to 12517, corners .04; the stiffener lies between them. One each side, X 818 to 32 short of the edge, Z 12250 to 12515, corners .03. No swages.
- Bearers lie behind X 700 to 800: nothing there.

**978-A.** Outer face `X = 1220+(z-11450)*260/850`, t .0057, pressed **outwards,** `f.seen('x', [(y, z), ...])`.
- Fields Y -765 to -256, -184 to 464, 536 to 1045, Z 11490 to 12240, corners .05. Between them stand the ribs.
- Two swages a field, 40 high, middles at Z 11740 and 11990, ends 48 short of the field, corners .012.
- Its upper half, 978-B, comes in run 22 with the same three fields: keep these outlines.

**Yours on the sheets:** round corners in three steps instead of one, a relief notch where two folds meet, a hem on 978-A's foot.

## The small parts, robot millimetres

**973-A,** in the frame `B`. The legs lie at d 177 to 187.
- Web between the legs: X 587 to 602, Z 11864 to 11928, d 184 to 187. With d 183 and a longer web it had 132% volume, 130 is the end.
- Eyes round the slots, on each leg (z, d): (11830, 179) (11830, 185) (11835, 189) (11846, 189) (11856, 187) (11856, 177) (11846, 175) (11835, 175). The bolt runs between the legs at Z 11834 to 11846.

**973-D,** `L(x, t, h) = (x, 1132.5+.908*t+.4193*h, 11940-.4193*t+.908*h)`: t along the lever from its root, h upwards; the bar is h ±4.
- Flutes in both sides, 3 deep, t 10 to 56, h ±2. At h ±2.6 the lips were 1.5 thick, too thin.
- Rib under the root, X 91.5 to 98.5: (t -3, h -3), (34, -3), (-3, -13). Heel under the tip, full width: (60, -3), (72.5, -3), (70, -8), (64, -8).
- The bar presses on its top near the tip: nothing there.

**973-E,** in the frame `B`; the tab is d 177 to 187, the thumb pushes on d 177.
- Pad X 960 to 986, Z 11862 to 11890, running into the neck by Z 11902. Three grooves across its front, 2 deep, 3 wide, at Z 11868, 11875, 11882.
- Neck: both sides cut in to X 973 ±4.5 between Z 11908 and 11922, running out at 11902 and 11930.

**974-A**
- Pockets in both sides, X 890 and 935, (Y, Z): stem 1261 to 1277, 12246 to 12392, 9 deep; arm 1212 to 1261 and 1168 to 1188, 12412 to 12460, 8 deep. The screws stand in the middle, X 912.5, at Y 1200 and 1275 from above, Y 1269 from below.
- Gusset in the throat, X 899 to 926, (Y, Z): (1282, 12422) (1306, 12422) (1282, 12350). One to Y 1312 and Z 12330 stood 21 out.

**964,** in the frame `B`
- Gusset d 116.5 to 123.5: (X 606, Z 12170), (618, 12170), (606, 12182). Top corners cut off, 6 × 7. Outer top edge of the foot bevelled, 5 × 6. Its sole lands on rubber: leave it.

**977-G**
- Slot across the head from below, along X: Y 1788 to 1792, 3.5 deep of 6. Waist, radius 5.5, Z 12456 to 12472. **At Z 12474 to 12479 sits its spring ring:** a waist up to 12486 took that seat away.
- Yours: a bevel on its tip. The block-out has 264 triangles, the test 526.

## In this run

- **Order in each part:** `r.body(o)`, joins, cuts, `broken(o, c)`, `r.holes(o)` last. c: .0015 on the sheets and 974-A, .0008 on the 973s, .0006 on 964, none on 977-G.
- `broken` left edges sharp on 974-A (2.5 of 3.4 m) and 964 (0.1 of 0.5): the hook is handled in both hands, so bevel its outer edges yourself, with cuts, before the pockets.
- `r.relieve('974-A', 964)`. No `r.plain`, no `r.as_drawn`, no second finish.
- **Where this run could stay a box:** 974-A's front and back, 964's plate, the hubs of the three 973s. Look at each.
- **Order of parts:** 951-C, B, A, 978-A, 977-A, 974-A, 973-E, D, A, 964, 977-G.

## Done

`r.finish(budgets={'CH-951-A': 1900, 'CH-951-B': 1900, 'CH-951-C': 1900, 'CH-973-A': 1000, 'CH-973-E': 1120, 'CH-977-G': 560}, grow={'CH-974-A': .02})` prints PASS for all 11, in at most 2 rounds. Report as the shared page says.

**Coordinator,** from the root of the worktree `swarm/M3`, one Blender at a time: `start.jpg` and `facts.txt` in `models/chest/work/chest_belly/` are drawn on this data (not in git). Each round `python3 models/chest/src/run.py chest_belly`, then `run.py chest_belly look 951-C 974-A` to see parts large.
