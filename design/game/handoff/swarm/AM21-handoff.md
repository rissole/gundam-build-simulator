# AM21: the arm's judge, handed over in the middle of the check fix

Branch `swarm/arm-base`, worktree `.claude/worktrees/RV3`, not pushed. What was accepted here before, and why, is in [AM14's page](AM14-handoff.md). The other tree, `AM12` on `swarm/arm-briefs`, belongs to an unattended chain (12b merged, 12a next, then 10): **change nothing there until the coordinator says it has ended.** Its handoff draft is `AM20/AM20-handoff.md` in the swarm's scratch folder. Scratch files here: `AM21/`.

## 1. The shape check: written, not proven

The code is in `28a0f66e`. No round of any run has been done with it, so every record in this tree is stale.

- **A sunk seat may not be seen into** (`shape.rims`, `shape.shown`). A sunk place of a seat in `RELIEVED` stays 5 or more from any place beside it that light reaches. Parts that lie side by side hide together. A neighbour of the same run counts as finished, any other as drawn with 6 more for its broken edge.
- **The first form of this rule** refused old pocket 3 (280 of 1,261 places) and old pocket 1 (301), and passed the mended 690. It wrongly refused AR-159, whose pocket runs on from one wall to the next. **The second form is the one committed; its test is `AM21/f159.log`** (159, 252, 690, 688). If that has no `exit` line, run `AM21/go.sh f159 TREE models/arms/src/shape.py faults 159 252 690 688`.
- **AR-252, an accepted part, was refused by the first form too:** its seat on AR-254, 932 of 1,139 places, 26 deep, at (0.11, 0.077, -2.525). Brief 02 asks for these bays behind the gears. If the second form refuses it as well, it goes to the coordinator before anything on it changes.
- **An edge counts only where the model has one** (`edges.left_square`). The four rows in `known.csv` for steps only the drawing has are out, and AR-688's row for the leg's upper end is now 137 long. AR-691's twin row (255 long) probably has to shrink too: `AM21/all1.log` names it once it gets to the armour. By this rule 526 and 672 need no new drawing; not tried.
- **`AM21/all1.log`** also plants the review's real step on 688 (line `STEP`): it has to be refused.
- A row of `known.csv` for a number the design doesn't have fails the round. Not tried.

Then: the three rounds and `accept.py` (`AM14/last.sh`; limits 1700, 2300, 1400 KB).

## 2. Merge into `swarm/arm-briefs`

`AM21/resolve.py dry` puts the merged files in `AM21/mrg/`, with `write` in AM12. It replaces `AM20/resolve.py`. The dry run solves every conflict in the five check files and the result compiles; it was never run in Blender, and the `.blend`, GLB and picture of `arms_elbow_forged` conflict as well: its round makes them again. The frame's planted faults come along. Then one round for every run, and the elbow's bend to 140° (`AM20/bend.py`, never run).

## 3. Runs waiting to be judged

| Run | Commit | So far |
| --- | --- | --- |
| 05c threads | `a931fbe6`, `swarm/AR-05c` | Right by eye on its sheet: both threads read at once. Not checked here, no close look |
| 11a pump | `d8685a3e`, `swarm/AR-11a` | Strong by eye on its sheet, but 433's thread is 0.09 deep: it goes back for that. Not checked here, no close look |
| 11c, 07b | with Astra | |

## 4. The thread brief

The coordinator has said yes to `GROOVED` boxes for 433, 395, 382, 390, 453, 168, 261 and 152, and for 449 if it is a thread: a depth limit each, planted faults, and seat and free end still refused. One Astra brief for all but 168, which a script can do. It starts after 11c. Most seen first: 261, 395, 382. 05c is the measure. Depth: 1.5 or a twentieth of the diameter, whichever is more, as far as the wall and the length allow. 261 and 152 are in the elbow's and the bone box's scripts, so the brief touches five scripts, not three: **tell the coordinator.**

Measured by `AM21/depth.py`, and a first proposal that nobody has tried:

| Part | Now | Thread as drawn, run axes, mm | Proposal |
| --- | --- | --- | --- |
| 261 | none | X 585 to 610, radius 125 | 3.5 deep, 4 turns: a twentieth would leave room for two |
| 395 | 0.33 | Y 330 to 354, radius 8 | 1.5, 7 turns |
| 382 | 0.48 | Y 254 to 266, radius 12, bore 7 | 1.5, 4 turns |
| 390 | 0.49; the short one not measured | X 83 to 91 and 146 to 160, radius 18, bore 12.1, from X 150 on 14 | 1.8, 2 and 4 turns |
| 433 | 0.09 | Z -3908 to -3891, radius 16 | 1.6, 5 turns |
| 453 | 0.32 | X 856 to 867, radius 6 | 1.5, 4 turns |
| 152 | none | Z 244 to 284, radius 60, bore 40 | 4.5, 6 turns |
| 449 | two grooves 0.49 | Z -3770 to -3760, radius 97 | find out first; "fine thread on mouth" in the design |
| 168 | 0.22 | Z 293 to 319.5, radius 109.8 | 3, in `batch_sets.py` |

`AM21/grooved.py` adds 433's box to a tree with `design._thread`; its limit of 1.4 is too low for the 1.6 above. AR-257, the hollow axle, has no model: its first brief needs the thread at both ends, radius 79, |X| 560 to 600.

## 5. After that

The order in the packet stands: scripted parts, `swarm/A12` (`c0d38ede`), `swarm/hand-gears` (`1a424c77`), the AR-472 slots, `solids.FLATS` and `design.LISTED`, the "pump" names of 367, 368 and 378, briefs 07a3, 08a, 08b, motor core, 09, the bone box correction. None of it is begun. **No armour and no 12c** until AF1 (`swarm/arm-form`) has reported; tell AF1 when `arm-briefs` moves. Ivory and ochre plates are to be calm, as in `arm-mix.jpg`: `r.plain` with a reason.
