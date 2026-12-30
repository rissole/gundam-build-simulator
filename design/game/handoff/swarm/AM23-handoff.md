# AM23: the arm's finished models, brought together

Branch `swarm/arm-base`, worktree `.claude/worktrees/RV3`, not pushed. It now holds everything: `arm-briefs` with 12a, 12b and 10, then 05c, 11a, 07b and 11c. `swarm/arm-briefs` (worktree `AM12`) is moved up to it by fast-forward; work goes on in one of the two trees, not both. This page replaces [AM21's](AM21-handoff.md) but for its thread table. Scratch files: `AM23/` in the swarm's scratch folder.

## The common round

@ROUND@

Tool: `AM23/rounds.sh RUN=KB ...` does a round and `accept.py` for each run, one after another; short results in `AM23/rounds.out`.

## Judged, beside `arm-mix.jpg`, by eye on each run's sheet

| Run | Verdict |
| --- | --- |
| 05c frame threads | **Right.** Both threads read at once: the measure for the other threads |
| 11a cooler pump | **Right,** but for 433's thread, which is in brief 13 |
| 07b pauldron frame | **Right.** Astra had left the crosshead AR-674 plain, because it counted six holes for four: two gussets only touched plate and arm, and the seam counted as holes. They are set 5 into both now; the forging counts four |
| 11c cooler core | **Right.** The blade grows out of its root. The small crease left there is no reason for another round |

No close-up was taken of any of them. Armour (12a, 12b, 12c) was merged and not judged: it is modelled again after `swarm/arm-form`.

## The shape check

- **The sunk seat rule is a note now, not a refusal.** Its second form still refused the accepted AR-159, on all four walls. A round prints `note ...`; it is for whoever judges the part. Don't spend more time on it.
- AR-252's bays behind gear 254 are exempt (`shape.OPEN`).
- An edge counts only where the model has one: 691's listed row is 196 long now.
- **Not solved:** the review's real step on 688, planted by `AM21/all.py`, still passes the check (`STEP 4`, `STEP 5`). A step like that has to be seen by eye.
- **Nine threads have a box** in `design.GROOVED` with a depth limit, and `shape.PLANTED` has three faults for each. **None of these faults has been run.** With brief 13's result: `shape.py -- faults 152 261 382 390 395 433 449 453`.
- `accept.py RUN KB RUN2 ...` lets through what the other runs of the same brief write.

## Brief 13, eight threads

[13-threads.md](../../../arms/model-briefs/13-threads.md): 261, 395, 382, 390, 433, 449, 453 and 152, in five runs. @READER@ The coordinator launches it in `AR-27`. When it comes back: count the turns on the sheet, run the planted faults, merge.

The pole cap 168 is a script's: `batch_sets.py` asks for four turns 3 deep now. **Not made yet:** `batch.py -- bone_simple` has to run.

## Next

1. **`AM23/after.sh`**, written and never run: both script sets again (168's thread), the elbow's bend from 0 to 140°, and the whole arm in the four views of `arm-mix.jpg`. Results in `AM23/after.out`, pictures `AM23/arm-*.jpg`. `bend.py` measures the old armour: only its way of working counts until the new shells are there.
2. Then the scripted parts and the rest, none of it begun: `swarm/A12` (`c0d38ede`), `swarm/hand-gears` (`1a424c77`), the AR-472 slots, `solids.FLATS` and `design.LISTED`, the "pump" names of 367, 368 and 378, briefs 07a3, 08a, 08b, motor core, 09, the bone box correction. Start with what shows from outside.
3. AR-257, the hollow axle, has no model: its first brief needs a thread at both ends, radius 79, |X| 560 to 600.
4. All ivory plates are to be calm, as in the picture: `r.plain` with a reason.
5. Tell whoever works on `swarm/arm-form` that `arm-briefs` has moved.
