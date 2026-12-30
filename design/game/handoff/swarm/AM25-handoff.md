# AM25 — left hand closing round

On `swarm/hand-models`, local only. The branch ended at packet `be658413` with no separate checkpoint in its history.
I reviewed the unfinished scripts and recent changes directly. New temporary work stayed inside the worktree.

## Done

- `4bc5eb5a` merged plates from `88332764`. `ae12bc02` merged covers from `734ff746`. Both passed their rounds and acceptance at 400 and 300 KB.
- Run 18 passed a fresh round and acceptance at 670 KB before and after the finish change.
- `643f36e3` rebuilt 621–623 with the front screws moved. Round and acceptance passed at 900 KB. Both faces of 621 and 623 look intact in [the wrist sheet](../../../../models/arms/output/arms_palm_plate.jpg).
- `88607cf9`, `01c2939d`, `28d69081`, `9b42d2dd` put all 14 quadrants in frame steel in the design, brief and export. All 1,076 AR-548 exported vertex positions match the old mesh. Other gears keep their finishes.
- `d7df3095` added hand_view.py and shared copy matching, including Blender's __NNN suffixes. `bf942396` fixed hand_sweeps.py to use real faces and added individual joint checks and simultaneous closure.
- 14a and 14b passed full rounds and acceptance at 800 and 430 KB. Verification-only rebuilds reverted as in AM19. Acceptance records apply at the time of each run.
- Nine files each, 2,696,188 bytes of Blend sources and 3,308,064 bytes of GLBs. The GLBs store 61,182 unique triangles and show 157,636 across their exported nodes. Installed quantities and the Blender scene agree at 39 numbers, 199 finished pieces and 241,592 triangles.

## Pictures

`7caf874f` [Reference, open hand and fist](../../../../models/arms/output/hand-poses.jpg), beside the [approved arm](../../../arms/images/arm-mix.jpg).
The bar and covers read plain. A few isolated chips remain at 563's upper turn, with no dashed seam.
The orange joint stripes are gone. A small bronze gear still shows on the thumb. The fingers look squarer and closer together, the corner fasteners smaller and the thumb mechanism more exposed than in HAND and LEFT ARM.
The +X model puts the thumb on the opposite side. The fist view looks up from the grip side to show the curl.

## Checks and limits

Run `blender -b --factory-startup --python-exit-code 1 --python models/arms/src/hand_sweeps.py --` for all nine.
Both staged and simultaneous closures passed at fingers 66/84/84 and thumb 49/2/70. Front −0.7008 m, limit −0.7015 m.
Finger travel, three-pad grips, thumb on palm, 60 screw seats and driver paths passed. No sampled joint clash.
**Still red** — thumb assembly support for AR-541@1b. The bush bears near X 0.02–0.04 m, the centre is near 0.084 m.
The design spans exactly 0.15 m along X. The mesh spans 0.150000032 m, triggering the kit's support test above 0.15 m. Left unchanged.
Samples cannot prove continuous clearance. Twenty-one other AR numbers and hardware use design solids. Bent views omit flexible leads 557 and 597. No game or physical self-locking test.

## Next steps and questions

1. Resolve how the lower thumb drive plate is held during assembly. Is a fixture or hand meant to support the free end before the walls close? Repeat the full sweep after resolving it.
2. The owner of the combined tables should regenerate design/arms/parts/whole.csv and whole-stock.csv and design/arms/model-briefs/groups.csv. Those files still describe gold or bronze quadrants and were outside AM25.
3. Verify the game's mirrored placement and all 199 finished copies when the hand steps are integrated.
