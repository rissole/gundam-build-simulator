# L6b handoff: the thigh pipes, hoses and harness are in the game, not finished

Branch `swarm/L6b`, not pushed. **Built:** the five runs as hand parts, 13 couplings the player joins, three new pages and one extended; Left-leg construction is 66 pages (was 63).

## Sight, measured (leg rear up, both cylinders and all runs on, every body in the way; standing places that see it / in reach)
| Worked | From | Places |
| --- | --- | --- |
| Pipes and harness at the service block's own pipes | inner walkway, LOW | 111/111, 111/111, 109/109 |
| Outer sensor lead | outer walkway, LOW | 11/94 |
| Hydraulic pipe nuts | inner, HIGH only | 44/44 |
| Hose nuts, either side | its own side, HIGH only | 38 to 44/44 |
| Inner sensor lead | inner, HIGH | 9/70 |
| Hose ends on the valve blocks, at the fitting's middle | its own side, HIGH | 5/73 and **0/74** |

The hose ends' `aim` was moved to the grip at x 0.222, which is **not measured yet**. If it doesn't show, aim both ends at the one that does.

## So: one ride added, not five
- "Feed manifold and outer hoses" (was "Feed manifold"): the outer hoses are a pocket part, so they go up on that ride.
- After the inner cylinder: "Thigh pipes" and "Thigh harness" from LOW, no ride; then "Inner hoses", the one new ride.

## How it works
- `scripts/line_couplings.gd`, data from `COUPLINGS` in `author_leg_armour.py`: nuts are wound with E held and the mouse circled; hose ends and leads pushed on, the harness collar turned, with E.
- `visual_models.gd` `_cut`: takes the loose ends out of a model by box (`cuts` in the registry), so the models are unchanged.
- The inner thigh plate waits for all 13. The runs' ways in are in `leg_armour_test`; the crossings it found are now `requires`.
- `thigh-channel` stays in `LATER` until L6c builds the clamp blocks and cable guard.

## State of the tests (Mac, `--only`)
Pass: `leg_armour_test`, `manual_order_test` (66 pages), `manual_walk_test`, `manual_objectives_test`, `visual_models_test`, `manual_completion_test`.
Fail: `parts_hall_test` reads the split models' nodes by part name (`Models.model_node` does it; same fix as in `leg_armour_test`).
The last change (the inner rear stay waits for the runs) came after all but `leg_armour_test`.

## To do
1. Fix and rerun it, and rerun the rest. Check that `_cut` really takes each end out whole (count its triangles) and leaves no gap; nothing has drawn it.
2. `line_couplings_input_test`, under 90 s, last in `test_inventory.py`: every fit and coupling by real input from the places above, a save half joined, undo. No nut has been turned by real input yet. Split it if it is long.
3. Check the older tests that fill the whole leg or name "Feed manifold" (`manifold_input_test`, `rear_up_ride_test`, `rear_up_return_test`, stage tests).
4. `gen_leg_steps.py` and `build-steps.csv`: V02 to V07 in the new order (V03 with C04; V07 split). Model `HANDOFF.md`, `workshop-state.md`, F6 table (LG-501-L, 502-A, 502-B on aisle 5 east), robot-look README counts.
5. Playtest items: new ones, new player text, and every "STEP n OF m" after page 35.
6. Merge main (L6a is on it), regenerate, push, green run, fresh `swarm-reviewer`.

## For Build Sequence
LG-501 and LG-503 are each two pipes as one lump, with their nuts; each hose pair is two hoses with fittings; the harness carries both leads. Real ones are single pipes and hoses with separate union nuts, seals and bands.
LG-503's lower ends are held by nothing until the crossovers (V11) and clamp blocks (V08).
