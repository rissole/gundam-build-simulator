# Run 13: the intake, its ochre frame, vanes, catches and filter drawer

**Plain test shapes with the numbers below passed for all 15 parts, export and all.** Take the numbers, not their plain look.

Read [README.md](README.md) first; with it this brief is complete. RUN is `chest_intake`. Size: about 35 steps.

The chest breathes through two intakes. A slanted **ochre frame** of four mitred rails is what the world sees; three dark **vanes** turn in it, joined by a **link bar** to a small motor. Behind it a **filter drawer** slides out of the top and a fan blows through the **duct ring.** Four sprung **noses** hold the whole box in the chest, a **strap** pulls it out. Frame, vanes and link are looked at from close by, over and over: put your work there.
**Where they go,** view once: `design/torso/chest/parts/intake-apart.jpg`.

## Parts

| CH- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 981 | Ochre frame, bottom | 1, *relieve* | Ochre | 620 × 163 × 243 | 1800 | Cast aluminium rail, painted: a crisp front that slopes into the opening, hollow between ribs behind |
| 982 | Ochre frame, outer | 1, *relieve* | Ochre | 304 × 77 × 1060 | 1800 | The same rail, longer |
| 983 | Ochre frame, top | 1, *relieve* | Ochre | 720 × 182 × 282 | 1800 | The same |
| 984 | Ochre frame, inner | 1, *relieve* | Ochre | 216 × 97 × 1040 | 1800 | The same |
| 858 | Vane | 3 | Frame | 110 wide, 735 high | 1600 | Aerofoil slat: thick at its pivot, thin at both edges, an end rib top and bottom |
| 873 | Filter drawer | 1, *relieve* | Frame | 539 × 64 × 865 | 1630 | Cast tray without a floor, pockets round its grip |
| 868 | Duct ring | 1 | Frame | ⌀ 424 × 111 | 2600 | Spun tube: rolled rim, a hoop, a gusset beside each screw |
| 864 | Link bar | 1 | Ochre | 274 × 122 × 65 | 1080 | Bent steel strip, one edge folded up into a stiff flange |
| 862 | Motor bracket | 1, *relieve* | Frame | 95 × 60 × 97 | 630 | Milled block, pockets between its four screws |
| 857 | Vane arm | 4, *relieve* | Steel | 36 × 98 × 15 | 640 | Forged lever: two eyes, an I-section between them |
| 852 | Corner key | 4 | Steel | 72 × 32 × 63 | 800 | Milled dog bone: two round ends standing above a sunk waist |
| 853 | Pull strap | 1 | Rubber | 84 × 49 × 38 | 450 | Webbing with grip ribs on a steel foot |
| 859 | Catch nose | 4 | Ochre | ⌀ 18 × 24 | as drawn | Turned pin with a cone |
| 869 | Rubber mount | 4 | Rubber | ⌀ 22 × 21 | as drawn | Moulded bobbin |
| 879-K | Rubber seal | 1 | Rubber | 660 × 125 × 1024 | as drawn | Moulded strip, alike on both faces: it is turned over for the other intake |

## Two frames to work in

Nothing here stands square to the robot. Millimetres; divide by 1000 for the tools.

```python
FY = lambda x, z: 2220-.2*(x-620)+.05*(z-14200)       # the chest's skin. A rail reaches from FY+4 (behind) to FY+50 (in front), its thin inner lip from FY+4 to FY+18
IN = [(1460,13620), (1900,13720), (2060,14580), (1550,14440)]      # x, z: corners of the opening. Rail 981 runs from corner 0 to 1, 982 from 1 to 2, 983 from 2 to 3, 984 from 3 to 0
def pt(i, l, k, h):                                    # on rail i: l along the opening's edge from its first corner, k outwards from it (the rail's outer edge lies at 88 to 117, not quite parallel), h in front of the skin
    a, b = IN[i], IN[(i+1) % 4]; L = math.dist(a, b); d = [(b[j]-a[j])/L for j in (0, 1)]
    x, z = a[0]+d[0]*l+d[1]*k, a[1]+d[1]*l-d[0]*k; return x, FY(x, z)+h, z
E, U, N = (.969697,-.200891,-.139037), (.146011,.020252,.989076), (.195881,.979404,-.04897)
V = lambda a, b, c: tuple(o+a*e+b*u+c*n for o, e, u, n in zip((1680, 1981.5, 13670), E, U, N))      # the vanes' frame: a across the opening, b up, c out of the chest
```

`build(('hull', points in metres), r.parts[o.name].at)` makes every tool below. **`inset` of `curved.py` only makes an outline smaller;** lines that run round the opening at a distance need a helper of your own that moves each side and cuts it with the next, so that the four rails meet in clean mitres.

## Numbers that passed

**981 to 984,** one function for all four; every number holds for each rail. h is in front of the skin.
- Front, inner edge: a slope from (k 0, h 36) to (k 20, h 50), from mitre to mitre and past it. Steeper than that (k 24, h 32) took the mitre's own corner on 981 and 983.
- Front, outer edge: a chamfer from (14 in from the outer edge, h 50) to (the edge, h 36), past both mitres.
- Front: a panel 8 deep between k 31 and 20 in from the outer edge, its ends parallel to the mitres and 44 short of them.
- Behind: a row of pockets from h 4 to h 24, k 36 to 82, l 5 to L-5, ribs 12 between them: 3 on 981, 4 on 983, 6 on 982 and 984. In the corners sit the keys' pockets, between k 11 and 26 the seal's groove: stay out of both.
- The lip, k below 0, carries the vane rails, four rods and the strap: leave it.
- **Give all tools of one rail to a single `r.cut(o, *tools)`.** One after another, a pocket of 983 closed over and a splinter stayed at its corner.
- Yours: rounded corners in the pockets behind, a drain notch in 981, a step or a second line in the panel. All four must look like one casting set: nothing on one rail that the next doesn't take up at the mitre.

**858,** drawn at a = -120; w runs across the blade, t out of it: `V(-120+.8192*w-.5736*t, b+.2*w, -20+.5736*w+.8192*t)`. The blade is w ±55, t ±3, b 12.9 to 748.2; its pivot is round, radius 7, the pins at its ends radius 5.
- Both faces: a body from t 7 at w ±5 down to t 3 at w ±28, b 13.4 to 747.7.
- Both long edges, both faces: thinned from t 3 at w ±47 to about 1.2 at ±55.
- Front face, t 3: long flutes 2.6 deep, w ±31 to ±46, b 60 to 280, 300 to 520, 540 to 700. The blade is only 6 thick: no flute behind these.
- End ribs: w ±40, t ±5.5, b 13.4 to 25 and 736 to 747.7.
- The pins at both ends stay as they are. The vanes swing through 70° and pass 10 from each other: nothing beyond w ±55, nor beyond t 7 outside w ±10.
- Its back is a face of its own: give it something other than the front's flutes.

**873**
- Top bar, outer face from (1575.1, 14443.8) to (2033.1, 14569.5): pockets 12 deep, 30 to 160 and 312 to 445 along it, Y 1735 to 1781. The finger slot sits between them: keep 20 of metal round it, break its mouth well.
- Bottom bar, outer face from (1493.9, 13704.6) to (1888.9, 13794.4): pockets 6 deep, 22 to 140, 150 to 255 and 265 to 382 along it, Y 1735 to 1781.
- The two long sides run in tracks and stay flat outside; Y 1726.5 and 1790 have 2 of air: nothing outwards. The inner walls hold mesh, filter and wire.

**868,** axis X 1760, Z 14230
- Rim, Y 1600 to 1612, radius 206. Hoop, Y 1630 to 1638, radius 205. Join both from radius 197.
- Gussets at 15° and every 30° on: 5 wide, from radius 201 at Y 1657 to 210 at Y 1698, into the flange.
- **The six screws come from behind at radius 206, at 0° and every 60°:** a hoop between Y 1640 and 1703 stood in their way. Inside, the blades pass 2 from the wall: nothing inside radius 194 but the four ears.
- The block-out itself has 1468 triangles: each ring costs about 300, a gusset 20.

**864,** a strip 4 thick, 9 wide (c -104.5 to -95.5)
- Flange on the edge c -98 to -95.5, up to 11 above the strip's underside: from (a -93.5, b 2) to (a -17, b 43), and from (a 14, b 47) to (a 103, b 88); at its top 8 shorter at each end.
- Low ribs 3 high on its middle didn't count as form. On the short piece towards the motor, c below -110, **nothing on top:** the motor's arm and its pin stand in the way in.
- The eyes keep their thickness: they lie on the arms.

**862,** a -207 to -130.3, b 24.9 to 110.4, c -147 to -103, cut slanting by the wall at its back
- Pockets: face c -103, 9 deep, a -172 to -138, b 43 to 80. Face c -147, 9 deep, a -168 to -138, b 29 to 53. Top, 8 deep, a -172 to -155, c -137 to -113. Underneath, 8 deep, a -172 to -138, c -142 to -121.
- The top edge on the motor's side cut off, (a -130, b 99) to (a -150, b 110). Further back than a -172 the pockets leave no wall.

**857,** first arm: a -120, the pivot at c -20, the far eye at c -100, underside b -8.6
- Slot from above between the eyes, 2.6 deep, 6 wide, c -89 to -34. The underside has 2 of air: nothing there. Yours: a shallow waist in the arm's two flanks.

**852,** the first key, in the vanes' frame: ends at (a -245.1, b -183.9) and (-296.6, -152.9), c 6.4 (behind, free) to 22.4
- Between the ends, 12.5 from each centre, the whole width sunk 2 from behind; in that a pocket 3 deeper, 6 wide, from 15 to 15 before the centres.
- Flanks and front fit their pocket: leave them. A groove turned round each screw made 1,670 triangles.

**853,** along the slope: `V(.93602*a-.35195*h, 30.04+.35195*a+.93602*h, c)`. Its foot is a ±40, h 0.5 to 20.5, c 6.5 to 16.5; the tab h 17 to 21, c 6 to 40.
- Tab's free corners cut off, 13 × 13. Two grip ribs on top, 1.8 high, a ±26, c 20 to 24 and 26.5 to 30.5.
- Foot, both sides of its screw: pockets from the front face c 6.5, 3 deep, a ±10 to ±32, h 4 to 14.
- Yours: stitches or a woven look only as real form, two or three rows, not a pattern.

## In this run

- **Order in each part:** `r.body(o)`, joins, cuts, `broken(o, c)` from `curved.py`, `r.holes(o)` last. `broken` with 2 on the rails, 1.5 on 873 and 862, 0.8 on 857, 0.6 on 852; none elsewhere. `from curved import *` after `chest`.
- `r.relieve(981, 982, 983, 984, 873, 862, 857)`. No `r.plain`.
- `r.as_drawn(859, 'a turned nose')`, `r.as_drawn(869, 'a moulded bobbin')`, `r.as_drawn('879-K', 'a moulded strip, both faces alike')`: that is all three.
- No second finish.
- **Facts:** `facts.txt` lists every hole of the whole frame under each of the four rails. Skip those pages, the numbers are above; read the other eleven.
- **Where this run could stay a box:** 862 from behind, 873's long sides, the vane's back, the foot of 853. Look at each.
- **Order of parts:** rails, 858, 873, 868, 864, 862, 857, 852, 853, the three as drawn.

## Done

`r.finish(budgets={'CH-981': 1800, 'CH-982': 1800, 'CH-983': 1800, 'CH-984': 1800, 'CH-868': 2600, 'CH-857': 640, 'CH-852': 800})` prints PASS for all 15, in at most 2 rounds. Report as the shared page says.

**Coordinator,** from the root of the worktree `swarm/M3`, one Blender at a time: `start.jpg` and `facts.txt` in `models/chest/work/chest_intake/` are drawn on this data (not in git). Each round `python3 models/chest/src/run.py chest_intake`, then `run.py chest_intake look 982 858 873` to see parts large.
