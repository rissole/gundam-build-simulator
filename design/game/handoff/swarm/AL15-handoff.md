# AL15 · Hand loading complete
## Done
- Joined AL14 through 638ff2322 in f9918d99b, 63b4abd49, 8c5215f53 and e9dd245b5. No new stage. Robot finger retains hand carry.
- 534c86e0e keeps the digit under the hook. Pull the bench out 2.30 m, lower to its holder, unhook, back away, slide across, push in and feed. One digit per trip. The thumb shoes descend open while the manual grip stays aft.
- 95a1aa361 checks webbing and transit stops and outlines the valve. 54745bf01 starts the cover case with the empty hoist parked in the east aisle.
- Walked from each stage default by keyboard and mouse with no progress supplied inside a stage. Palm 28, Fingers 162 with three Swap choices, Thumb and first grip 86. All five loads, empty returns, east end glove approach, close, reopen and covers completed.
- Finished page 434, Hand bench. The player sees the completed hand open on the powered wrist, glove returned and bench parked clear.
- Fresh processes restored both digits in transit, half down, loaded, 48% across and 1.179 m out on the push. Palm 16 and glove close and open also restored. Logs in `$SWARM_SCRATCH/AL15/reloads.log`.
- 909 samples per load type along the driven route found 0° tilt and no collision of the hoist, legs, load, webbing envelope or driver capsule with the hall or rig.
- 4ee267be6 seated the rail on the deck after the walks. Repeated loaded and sliding restores and 101 mesh poses per slide and push for all five digits. Only pad and pilot contacts on the slides, none on the pushes.
- Data and text review passed with three existing wording warnings. Inventory, contract, picker, layout and all ten hand cases passed serially using the routine cases and scratch logs. No limits changed.
## Pictures
- `$SWARM_SCRATCH/AL11/grip.jpg` is the accepted view. `$SWARM_SCRATCH/AL15/compare.jpg` pairs it on the left with the join on the right. Framing holds through closure. The dark boot merges into the wrist and the pale elbow draws the eye.
- `$SWARM_SCRATCH/AL15/loads.jpg` shows the finger above the thumb, unhooked on the left and sliding on the right. The posts obscure part of the finger.
## Limits and next steps
- Headless mesh projections omit game lighting. Sampled clearances cover the tested routes. Human play remains open in the [checklist](../../robot-workshop-playtest-checklist.md#al13--floor-hoist-at-workbench-4).
1. Check the next GitHub timings. No hand cases appear in case_seconds.json, so no measured case triggered a split. Split any above 110 s.
2. Coordinate upstream arm review separately. The earlier RVA2 findings extend outside this hand packet.
3. Next ledger page is 435, shells.13, Hinge outriggers, both arms on slings at the stand.
## Questions
- No outstanding hand design decision. Ease of finding the east aisle and empty return still needs a player verdict.
