# The left arm's models: run order and what every run shares

[groups.csv](groups.csv) lists all 506 numbers: unit, pieces, who makes each (`Astra`, `script`, `script, sealed`, `hardware`), finish and size. `python3 models/arms/src/design.py groups` writes it again from the parts. The words in its `maker` column come from the part's name and size: check them when a unit's brief is written.

## Run order

23 units: 16 designs, of which the motor is built three times, both rams twice and the finger four times. **Ready** means every shape, hole and mating face is fixed in `design/arms/parts/`. Rig loads, tool access and hose ratings stay open in play, but they don't change a part's shape unless a row says so.

| Order | Unit (copies) | Astra numbers / pieces | State | Question, who settles it, with what measurement |
| --- | --- | --- | --- | --- |
| 1 | Bone (1) | 18 / 24 | **Ready.** [01](01-bone-box.md) made 9, the lugs, ball, ears, ring and cap follow | – |
| 2 | Elbow (1) | 9 / 20 | **Ready.** [02](02-elbow-forged.md) made 5 drawings, the rest follow | – |
| 3 | Shoulder motor (3) | 20 / 90 | After a question: its two eyes only | The ball enters each eye through two notches the drawing leaves out: Build Sequence draws them in `motor.py`, with the ball's Ø77.8 against the Ø78 seat |
| 4 | Roll ring (1) | 18 / 35 | Ready but for the drive motor's inside | Wiring inside the motor isn't drawn (`ring.md`): Build Sequence |
| 5 | Forearm frame (1) | 12 / 26 | Ready | – |
| 6 | Elbow ram (2) | 7 / 16 | Ready | – |
| 7 | Pauldron (1) | 24 / 66 | **Ready, sets the ivory.** Three runs: [07a](07a-pauldron-skins.md) the armour, **done**, then [07b](07b-pauldron-frame.md) the frame, then [07c](07c-pauldron-drum.md) drum and pillars | – |
| 8 | Wrist (1) | 14 / 17 | Ready but for its boot AR-480 | Boot at rest and stretched on its split form: Build Sequence, from the lengths in `armour.md` |
| 9 | Wrist ram (2) | 12 / 30 | Ready but for its split jaws | The 0.16 mm jaw lip isn't proven (`wram.md`): Build Sequence, by the ball's pull-out in `wram.py` |
| 10 | Tray (1) | 12 / 47 | Ready | – |
| 11 | Cooler (1) | 19 / 32 | Ready | – |
| 12 | Shells (1) | 34 / 57 | After a question: rolling lip AR-747 only | Same measurement as AR-480 |
| 13 | Fingers (4) | 18 / 172 | **Ready.** Runs and briefs: [hand.md](hand.md) | – |
| 14 | Thumb (1) | 8 / 9 | **Ready,** same page | – |
| 15 | Palm (1) | 15 / 24 | **Ready,** same page. The hand bench needs nothing new on any part | – |
| 16 | Lines (1) | 19 / 26 | **Blocked** by A3g and A8 | Moving hoses: bend radius, slack and cut lengths (4553, 4593, 4604 mm) over 0 to 140°. Build Sequence, with `lines_fit.py` and `mast_cart.py --lines` on the combined tree |

**The hand in nine runs,** by family instead of by unit, largest and most seen first: [hand.md](hand.md).

A script makes the rest of the hand: 542 549 554 556 557 567, 597 601, 632 to 637, 641 and 642 (plain strips and a block), 631 (a wire like the others), and the sealed 543 544 566 630.

**Without Astra.** 160 numbers (133 script, 27 sealed) are plain turned, flat, laid-in or sealed pieces for a script run in the manner of `models/boosters/src/batch.py`. Of 87 hardware numbers, 44 exist in `models/hardware/`; `design.py groups` prints the 43 still to make, all lengths of screws and dowels it already draws, a seal and two spring rings.

## What every run shares

Read [the boosters' shared page](../../torso/backpack/model-briefs/runs.md) from "What differs" to "Form is counted" and [the chest's](../../torso/chest/model-briefs/README.md) from "The tool" to "Working rules", then your brief. Nothing else but [what to do when the check refuses something](#when-the-check-refuses-what-a-brief-asks-for). Here is what differs:

- **Paths.** For `models/boosters/` read `models/arms/`: `import sys; sys.path.insert(0, 'models/arms/src')`, then `from arms import *`. Your script is `models/arms/src/RUN.py`, the runner `python3 models/arms/src/run.py RUN`. Write only that script and what the runner writes in `models/arms/`. Change no other script.
- **You write and you run,** in the foreground, one Blender at a time. The caller holds the Blender lock for you: take no lock, stop no process, wait for no other.
- **Numbers** begin with `AR-`: `r['AR-252']` or `r['252']`.
- **Arm axes, metres:** X = e, out from the robot. Y = f, forward. **Z = −t: the shoulder ball is at 0, the elbow at −3, the wrist at −5.6.** Tables and `facts.txt` give millimetres.
- **One number, one mesh.** Copies are placed by the tool. No number is merged with another, no hole or piece left out, no fastener added.
- **Look:** the approved pictures named in the brief, and in metal, edges and wear the finished chest and boosters. Pictures decide the surface; the facts decide every size.
- **There is no `rough.jpg` and no `probe.py` for the arm.** Where the shared pages name them, use `start.jpg` and `facts.txt`.
- **The check doesn't know the mast or the cart.** Faces a brief keeps for them are yours to keep: confirm them in the `look` picture.
- **Walls the design already has stay as drawn, however thin.** A brief's smallest wall holds for what a run newly cuts, and a thinner one in the design is no contradiction. Whoever writes a brief measures the plain solids against it first and names the thin places.
- **Triangles:** where `facts.txt` allows more than the brief's table, as on 381 and 436, the table rules, because `accept.py` counts by it. That is no contradiction.
- **Commit nothing.** Take no network, image or subagent tool.

## When the check refuses what a brief asks for

These briefs were not tried out part by part, so it will happen. **The check wins** on walls, seats, holes, outline and square edges. This section rules over a brief's own count of rounds and its "stop when a check still fails".

1. **Try each number alone first:** `python3 models/arms/src/run.py RUN only 442`. It saves nothing and doesn't count as a full round. Take up to five for one number.
2. **Change the shape by the smallest amount that passes** and still looks as the brief describes: a pocket shallower, smaller or moved, a break narrower or wider, a rib more, fewer facets. A place, size or count that another part, a tool or the player's hand depends on stays. Then go on; don't ask.
3. **No such change exists?** Leave that number as the plain starting solid and finish the others: write `r.leave(442, "the check's own line")` after its `r.shape(...)`, and keep its function in the script. The runner then passes the rest and `accept.py` ends in "PASS, but 1 left plain". That is a good end for the run. A plain solid is never the answer to a part that is only tedious.
4. **Report each change and each part left,** one line each: the number, what the brief asked, what you made, the check's line. These lines may go beyond the ten.

Never edit the check, its tables or limits, the runner, another run's script or the design.

## Size

The unloaded chest models are 49 MB. The boosters' exports take 57 to 61 bytes a triangle, and a mesh is stored once however many copies stand on the robot. The arm's 412 own drawings store 0.47 million triangles if each uses all it may: **28 MB at most, 17 to 22 MB at the usual 60 to 80%.** One whole arm then draws at most 1.01 million. Each brief gives its limit in triangles and kilobytes. Whoever launches commits everything first: `accept.py` refuses any changed file outside the run. Mend a file over its limit with fewer facets in roundings, never by dropping a feature.
