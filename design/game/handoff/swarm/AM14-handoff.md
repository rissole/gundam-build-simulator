# AM14: the accepted pauldron armour, elbow and bone box pass on the shared base

Branch `swarm/arm-base`, worktree `.claude/worktrees/RV3`, not pushed. Replaces AM13's page. [AM5's](AM5-handoff.md) still says what the checks are. Scratch files: `AM14/` in the swarm's scratch folder. No job is running. **The review hasn't been done:** it is the first thing left.

## Where each run stands

| Run | Shape check | `accept.py` | Against the accepted meshes |
| --- | --- | --- | --- |
| `arms_pauldron_skins` | PASS | PASS | 683, 688, 690, 691, 693 changed as below; 681 differs since it is folded from flat plates (AM11): volume within 0.3 of 37,966 cm3, 15 of 2,133 corners more than 0.1 mm off; 694, 695, 696 the same |
| `arms_elbow_forged` | PASS | PASS | five the same; AR-255 has its four edges broken |
| `arms_bone_box` | PASS | PASS | all nine the same |
| `arms_frame` | waits for brief 05b (last paragraph) | | |

## What changed on the armour

- **690 and 693:** the two pockets that showed end 6 mm inside the skirt's flat; the third's near corner went in too. All three screw ribs stay on metal all the way round. From 1,500 directions, with every other arm part in place, no pocket point is seen; the torso wasn't in that test.
- **Nine edges broken by 4**, except 683's lower edge behind the block (162 mm): 3.5, since the block's back lies only 4.0 under that face.
- **688 and 691:** the rear corner is broken by 5, not 6, so its line needn't be listed.

## The list that replaced the two edge rules

The folded-sheet rule, the low-step rule and the armour's `STEPPED` boxes are gone. `models/arms/src/known.csv` lists 40 lines of the check, each with part, kind, place, size and reason; `accept.py` reads it (`listed`) and `arms.Run.check` lets only those through. A line may be 0.3 deeper, 5 longer and 5 away from its row. A row that no longer matches anything fails the round. Listed edges are left out of the share of square edge too. The check now prints every long square edge and every place that stands back, not the first two or three.

Only three reasons are allowed: a cut edge of folded sheet, a wide facet a brief asks for, a step only the drawing has. What a script can mend in minutes is mended.

`shape.RELIEVED` now also names 690 on 688 and 693 on 691: brief 07a's three pockets.

Any change to `known.csv`, `accept.py` or another file the check reads makes every record stale: run all three rounds again.

Planted and refused: a listed facet cut 1.5 deeper (688 and 690), a listed fault again 50 lower (690), a square edge on a listed part (688, 681), a pocket in an unnamed seat (688). The earlier plant on 681's upper edge was void: the brow covers that whole edge, so it is never asked.

## Next, for another lead

0. **One short review** by a fresh `swarm-reviewer` of `c87e3632`: the changed edges and pockets in `arms_pauldron_skins.py`, every row of `known.csv`, both new `RELIEVED` seats, and two faults of its own planting (add them to `PLANTED` in `shape.py`, run `shape.py -- faults 690`). Worth a look: the small ledge where the leg's new bevel meets the plate on 688 and 691 (`AM14/pics/8-688leg.png`), and that a row which matches nothing fails the round, which no plant has tried. Then put its fixes in and run the three rounds and `accept.py` again (`AM14/last.sh`; limits 1700, 2300 and 1400 KB).
1. Scripted sets: `batch.py -- bone_simple` and `elbow_simple` (26 numbers), and the 43 in `models/hardware/arms.blend` (commit `7670db5e`). Without the low-step rule more of them may show drawn steps: 526, 672.
2. **AR-472 reads from `swarm/A12`** (`c0d38ede`) with no change to `solids.py`. Still to prove in Blender: that the slots' real shape is kept.
3. A fresh review of the merge, `solids.FLATS` and `design.LISTED`.

**331 in the frame:** the worst moved point lies 183.1 from the eye's axis, inside the 184 that brief 05b protects: it waits for 05b, like 338 and 340. **05b as worded may still be refused:** the drawn roll is 190 and the script's slope starts at |X| 84. By reckoning, a step to 186 passes only if the slope starts at |X| 94 or later. Try it, then say so in 05b.
