# Run 14: the fan, seven parts of the motor and the wheel the player builds by hand

**Plain test shapes with the numbers below passed the check for five;** 870 (2048 triangles) and 877 (1452) had only too many triangles for a lower limit, now raised. The export wasn't tried and nobody has looked at them. Take the numbers, not their plain look.

Read [README.md](README.md) first; with it this brief is complete. RUN is `chest_fan`. Size: about 20 steps.

Behind each ochre grille sits a fan of 380 mm. The player builds its motor on the bench: six coils on the **iron core,** core into the **case,** the red **magnet drum** on the shaft, the **cap** behind it. In front the **hub** takes seven **blades** in slots, and four **arms** hold it all in the middle of a round duct. It should look like a motor taken apart: stacked sheets, cooling fins, magnets on a steel body, twisted blades. Screws, bearings, shaft and coils are pieces of their own.
**Where they go,** view once: `design/torso/chest/parts/intake-apart.jpg`, picture 3.

## Parts

| CH- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 870 | Iron core | 1 | Frame | 109 × 109 × 60 | 2100 | A stack of iron sheets, *relieve* |
| 872 | Motor case | 1 | Frame | 128 × 128 × 120 | 2200 | Cast aluminium with cooling fins, a ribbed front, *relieve* |
| 876 | Magnet drum | 1 | Red, steel body | 66 × 66 × 56 | 1000 | Eight red magnets on a turned steel body, *relieve* |
| 877 | Motor cap | 1 | Frame | 128 × 128 × 26 | 1500 | Cast lid: four screw pads, pockets between ribs, a raised ring, *relieve* |
| 878-A | Hub | 1 | Frame | 110 × 110 × 56 | 1700 | Machined aluminium, seven slots, hollowed at both ends, *relieve* |
| 878-B | Fan blade | 7 | Steel | 157 × 76 × 52 | 600 | A real blade: twisted, curved, on a small platform above its foot |
| 879-A | Fan arm | 4 | Frame | 106 × 106 × 49 | 1170 | Forged arm: waist, rib, round eye, two cheeks at its foot, *relieve* |

## Numbers that passed, robot millimetres

Everything stands round the fan's axis, X 1760, Z 14230, along Y; the front is +Y. `P(ra, q, y, a)` is a point at radius `ra`, angle `q` (0 at +X, 90 at +Z), `a` across: X = 1760 + ra cos q - a sin q, Z = 14230 + ra sin q + a cos q.

**870**
- Three grooves round the outside, Y 1519 to 1523, 1533 to 1537, 1547 to 1551, down to radius 52.6: the sheets.
- Weld seams: six V-notches at q 30, 90 ... 330, Y 1513 to 1557 only, 7 wide at radius 56, 2.4 at 51.5. Right through to the ends they move kept points.
- Both outer rims turned off, radius 53.2 at the end face to 54.4, 1.2 further in.
- The teeth stay: the coils slide over them from inside, so no wider tips.

**872**
- Fins: grooves Y 1490 to 1588, 8 wide at radius 68, 5.2 on the floor at radius 59; five in each quarter, at 0, 90, 180, 270 and 11.2 and 22.4 to both sides. Between them, at 45 and so on, stay the lands for the arms' feet and the cap's screws.
- Front, Y 1600: four sector pockets, 6 deep, radius 30 to 55, centred on 45, 135, 225, 315, half as wide as 33 degrees inside and 38 outside; floor 1.5 smaller.
- Front rim turned off, radius 60 at Y 1600 to 64 at Y 1596.

**876**
- Slots between the magnets: 3.4 wide, down to radius 28.5, end to end, at 22.5 and every 45.
- Both ends: a ring sunk 9 deep, radius 17 to 26.8 at its mouth, 17.8 to 26 on its floor. Rims turned off by 1.2.
- After `r.holes`: `r.paint(o, 'K.Steel', lambda at, n: math.hypot(at.x-1.76, at.z-14.23) < .0287)`. Red stays on the magnets alone.
- Nothing outside radius 33: the teeth are 1.5 away.

**877,** outside is Y 1470, facing back
- Pockets 5 deep, radius 28 to 57: at 0, 90 and 180, half as wide as 28 degrees; at 247 and 293, 9 inside and 13 outside. The wires' hole at 270 keeps its boss between those two.
- Raised ring, radius 22 to 28, out to Y 1465.5. **Nothing new inside radius 21.5:** the bearing passes there.
- Rim cut back flat between the screws, at 0, 90, 180, 270: from 58.5 out, 34 wide, from Y 1470 to 1474.5 only; behind that lies the seat.
- Inside, the bearing's collar is bevelled at its end, from radius 26 at Y 1491.4 to 23.8.

**878-A**
- Back, Y 1637: a ring sunk to Y 1647, radius 18 to 32; seven ribs in it, 3.6 wide, from Y 1640, at 38.57 and every 51.43 degrees, between the slots.
- Front, Y 1693: a ring sunk 5, radius 18.2 to 26.8.
- Lands between the slots, same seven angles: a pocket from outside, 20 wide, Y 1646 to 1684, down to radius 46, floor 2 smaller all round.
- The slots' floor is 2.7 thick by design: nothing behind them.

**878-B,** drawn at q 12.857; the others follow.
- Take away all beyond radius 59.5, and beside the neck (a beyond ±7) all beyond 56.4. The foot stays.
- Platform: a ±15, Y 1641 to 1691.5, radius 56.3 to 61.5, top 2.5 smaller, bottom 1.
- Blade: one loft through seven sections, joined to it:

| Radius | 57 | 72 | 100 | 130 | 160 | 184 | 190.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Pitch, degrees | 46 | 43 | 38.5 | 34.5 | 31 | 28.5 | 28 |
| Chord | 44 | 47 | 51 | 54 | 55 | 52 | 46 |
| Thickest | 7 | 6.6 | 6 | 5.4 | 4.8 | 4.3 | 3.8 |
| Curve | 5 | 5 | 4.6 | 4 | 3.4 | 3 | 2.4 |

- A section: `x` from -0.5 to 0.5 along the chord; middle line `m = curve * (1-4x²)`; thickness 2.8 at -0.5, 0.84 of the thickest at -0.28, all of it at -0.02, 0.95 at 0.22, 0.72 (never under 3) at 0.4, 2.9 at 0.47, and one nose point at (0.5, 0.2). With `w = x * chord`, `n = m ± half the thickness - 0.6 * curve`: a = w cos(pitch) - n sin(pitch), Y = 1666 + w sin(pitch) + n cos(pitch), radius along the axis √(ra² - a²), so that the tip follows the duct.
- **Never under 2.7 thick:** with thin tips and tails the check refused it. The nose, on +a and +Y, runs ahead; the hollow side pushes the air back.
- Tip: radius 191 at most, the duct is at 193.

**879-A,** drawn at q 45
- Waist: half width 9 at radius 84, 6.4 at 100, 5.6 at 140, 9 again at 168. Eye rounded off: half width 10.8 at 183, 6 at 189.5, 0.2 at 193.
- Rib in front, Y 1594 up to 1602: radius 82 to 143, 6 wide at its foot, 3.6 on top; full height to 112, then sloping down to Y 1595 at 143. **It starts at 82:** nearer in it stands in the way of the foot's screw.
- Behind, Y 1582: a pocket 4 deep, radius 92 to 160, 7.2 wide, floor 1.2 smaller.
- Two cheeks beside the foot's screw, a 9.3 to 12.4 on both sides: from (radius 72.5, Y 1549) to (79.5, Y 1583).
- Foot's face, radius 72: a pocket 2.5 deep, Y 1568 to 1581, 15 wide.
- **The guard turns past here:** nothing new behind Y 1582 beyond radius 80, nothing in front of Y 1594 beyond 143, and no wider than ±9 at radius 150.

## In this run

- **The check doesn't know that the fan turns.** Hub and blades stay between Y 1637 and 1693, the arms behind Y 1602.
- **Order in each part:** `r.body(o)`, cuts and joins, `r.holes(o)` last. `broken(o, .0015)` on 879-A only, before the holes. **On the round parts `broken` cost about 600 to 1600 triangles more:** turn their chamfers instead.
- **Tools that passed,** `from curved import *` after `chest`; `at` is `r.parts[o.name].at`, all in metres:
  - turned: `build(('turn', (1.760, 0, 14.230), (0, 1, 0), [(y, radius), ...], 24), at)`, a closed line; 24 sides line up with the design's facets, 28 on the hub.
  - pockets, ribs, notches: `build(('hull', [corner, ...]), at)`, corners from `P`.
  - the blade: `rings(r, o, [[P(...), ...], ...], place=lambda x, y, z: (x, y, z))`.
- `r.relieve(870, 872, 876, 877, '878-A', '879-A')`. No `r.plain`, no `r.as_drawn`.
- **Where this run could stay a box:** 870's end faces, 872's back half, 877's inside, 879-A's foot. Look at each.
- Yours on top: a fillet where the blade meets its platform, scallops inside the core between its teeth (with a fourth groove they cost about 470 triangles, over the limit), rounder ends on the fins.
- **Order of parts:** 878-B, 872, 870, 876, 877, 878-A, 879-A.

## Done

`r.finish(budgets={'CH-870': 2100, 'CH-872': 2200, 'CH-876': 1000, 'CH-877': 1500, 'CH-878-A': 1700, 'CH-878-B': 600})` prints PASS for all 7, in at most 2 rounds. Report as the shared page says.

**Coordinator,** from the root of the worktree `swarm/M3`, one Blender at a time: `start.jpg` and `facts.txt` in `models/chest/work/chest_fan/` are drawn on this data (not in git). `start.jpg` still shows 13 parts, three a row: 870, 871, 872 / 876, 877, 878-A / 878-B, 878-C, 879-A / then four that aren't in this run; so are 871 and 878-C. Each round `python3 models/chest/src/run.py chest_fan`, then `run.py chest_fan look 878-B 872` to see parts large.
