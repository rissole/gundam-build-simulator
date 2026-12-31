# RD3 handoff: cases that still described the old chest

Branch `swarm/reds-3`, from `95dc1fbbe`. Run on the Mac, headless, with `run_regressions.py --only`. Not pushed. No full run, no `stage_sequence_test`.

| Case | Cause | Fault or stale | What changed | Result |
| --- | --- | --- | --- | --- |
| `manual_order_*` (7 cases, now 8) | The manual asked a runtime for the chest's first delivery page | Code: needless dependency | `manual_progress.gd` reads it from the model | pass |
| same | 1,584 pages (main has 1,017) and about 0.2 s for each refresh on the busy Mac: part 1 ran out of its 180 s | Real: the game does the same refresh after a change | A refresh reads each machine once, and a page's rows only when the page can be done or open. Compared with the old code at about 190 points of the whole walk: same status, order, tracked page and ticks. Eight equal parts instead of seven | 31 to 117 s each |
| same | The walk let the first pull on a chest hand machine tick all its later pages | Stale helper | `manual_walk_test.gd` records each stop | pass |
| same, part 7 | Two alike builds hung before either was begun: while the second was finished, the step number went back | Real, small | `manual_progress.gd`: the one begun first goes first | pass |
| same, part 4 | "Lock the panels" has 44 rows, the walk gave up at 40 | Stale | Limit follows the page's rows | pass |
| `hip_order_freedom_test` | Chest supports and the store trip are gone | Stale | One trip, from the lift to the waist, waits for both legs; the core's supports wait for the chest | pass |
| `chest_content_test` | Old block | Stale | From stage `chest`: bolt holes, the waist's four keys in their blocks, the open back, in the pieces as modelled (`tests/kit/chest_solids.gd`). The old width and height limits hold. The built chest is deeper (2.27 m in front of the waist and 1.5 m behind it, where the block had 1.2 and 1.35), so the case now also checks both ends and the way of its flight, which no routine case did | pass |
| `shoulder_content_test` | Old block | **Real, open** | Same checks, now against the built shoulder | **red**, see below |
| `chest_cup_rim_input_test`, `chest_cup_saddle_input_test` | Expected the chest on the waist | Stale | The chest is on its lift | pass |
| `core_pages_lit_test`, `core_recovery_test`, `core_clamps_input_test` | Old name, old supports | Stale | `chest_base`; the rig stands with the hip's supports | pass |
| `core_shell_input_test` | Asked for the chest's supports | Stale | INSERT offers the backpack's next and says "Power core first"; other supports still wait for the rail | pass |
| `pedal_stage_test` | The seat no longer follows the pedals | Stale | The first pilot stick does | pass |
| `test_chest_parts` | Page order; the cockpit's own ride | Stale | Corner covers come last, after the waist bolts; prerequisites are checked in playing order | pass |
| `test_review_rules` | Goal began "From a front rope" | Real (text) | Changed in `chest_on_waist.py`, files regenerated | pass |

Also run and green: `manual_walk`, `manual_progress`, `manual_objectives`, `manual_completion`, `test_pages`, `runner_contracts`, `test_workshop_layout`, `test_leg_engine_parts`, `test_player_text_axes`.

## Player text

Old: "From a front rope, pull the yellow strap until the belly locks down."
New: "Pull the yellow strap from a front rope until the belly locks down."

## Left

- **The ready-made arms don't fit the built shoulder.** On both sides the four M24 ring bolts run into the cup (CH-811, 812, 813) and the three drives into the turning part (CH-836, 837, 840). The bores inside each arm are clear, and the brace clears. The arms were drawn for the old chest, so this needs new arms or new shoulder hardware. `shoulder_content_test` stays red until then.
- Six of the eight manual parts took over 60 s in the last run (63 to 117 s), so the runtime warning stays open.
- `tests/case_seconds.json` still lists `manual_order_2b_test`. `ci_seconds.py` writes that file from the next GitHub run.
- `crane_ride_journey_test` (named diagnostic, not run) still asks for the old `template:chest` and `chest_store`; so do `backpack_preflight_test`, `empty_stands_test` and `trip_contacts.json`. They belong to the crane and hall lanes.
- One run used the runner's default of three cases at once for about ten minutes, not one. I stopped it. The results above are from `--jobs 1` runs.
