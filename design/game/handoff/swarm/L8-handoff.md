# L8 • Left front thigh armour

Resume via main checkout `design/game/handoff/swarm/board.md` Current shift and `design/game/christmas-swarm-plan.md` Dispatch and recovery. Local `swarm/L8` in `.claude/worktrees/L6d` from L7 `8b9f4d77`. Coordinator owns publication and player checklist.

## Checkpoint 27 Dec 15:06 AEDT

H06 and H07 only after hip pinning. The pin needs 218 mm against 205 available with the bracket on. The beam brace remains on the hanging leg. Its shoe at y 6.30 crosses the LG-260 pair, and the fully retracted position crosses the fitted kneecap bracket. The leg must retain all other locks and the existing rig return. Pending a measured solution from Workshop. No changes to the right leg.

First probe the front deck in `game/workshop/tests/gantry_bracket_input_test.gd`, classified in `tools/test_inventory.py` with `left_leg_hung`. Use `python3 game/workshop/tools/run_regressions.py --jobs 1 --only gantry_bracket_input_test`. Then `tools/author_leg_armour.py` for mounted LG-260-A and B, each four H-24090 and four W-24, the empty end bay in Legs in `tools/author_workshop_blockout.py`, generated content and tests. Keep `assets/workshop-layout.json` restraints intact. Regenerate leg armour, knee cylinders, engine fit, blockout, visual models and lettering. Verify plate paths in `tests/leg_armour_test.gd` and gantry input. Rerun `cue_left_leg_dock_2` with changed steps and capture exact player questions. D04 and D05 await clearance, sight and remaining guard. No playtest evidence yet.

## Generator checkpoint

Parts in `assets/leg-armour.json`, `assets/part-images/lg-260-{a,b}.svg` plus imports. All previous 328 items, sources and 52 part identities unchanged. Generated knee, engine fit, layout, manual chapters, visual models and lettering from the four sources in `tools/author_{leg_armour,workshop_blockout,visual_models}.py` and `tools/test_inventory.py` with the existing downstream generators. 710 cards, 13 sheets and 31 signs. `tests/{leg_armour_test,shelf_aim_test,gantry_bracket_input_test}.gd` and the new UID. Workshop owns the brace edits in `assets/workshop-layout.json`, `scripts/{passive_joint_restraints,leg_holder_look}.gd` and its tests. Keep the revised restraints when regenerating. Left LG-200 is still visual-only until D04. It waits for gantry armour so it cannot cover live bracket holes. Right unchanged. Data rules pass at 489 pages.

The earlier test version used both GLB brackets, without the visual-only LG-200, to measure all eight washer seats on the closed 8.4 m leaf. `verification/regressions-20261227T040838.844964Z` passed 9 checks. Four seats needed crouching. The full input pass follows.

Use Left-leg docking (`./play.command -- --stage=left_leg_dock`), chapter Left-leg docking. Prior steps 14–21 now 16–23.
- H06 STEP 14 OF 23. New “Outer front thigh bracket” and “Bolt the outer bracket to the front of the upper-leg beam.” New “LG-260-A · Outer front thigh bracket”. Is it clear that crouching shows the lower washers from the front deck?
- H07 STEP 15 OF 23. New “Inner front thigh bracket” and “Bolt the inner bracket to the front of the upper-leg beam.” New “LG-260-B · Inner front thigh bracket”. Can you identify the mirrored bracket in the end bay of Legs?

## First full checks

Runner `game/workshop/verification/regressions-20261227T041124.939765Z`. Both bracket pages passed 94 live checks. E collected washer and H-24090 stacks, both bracket shelves lit and each bracket carried out 2.2 m. Placement on the deck was supplied. All 18 targets amber and green before click, no pin release, each first bolt refused before the washer. Outer bracket saved after two pairs and restored without differences. Both hands completed and all slots remained fitted. The 25 Legs cards and 444 correct, zero wrong of 476 shelf looks passed. Inputs changed during this run as the Workshop brace geometry was being adjusted.

The first run caught an obsolete shelf count, and service block insertion through the inner bracket. The test now checks all six wide bays including the end wall along X. The inner bracket now explicitly waits for the four service block bolts. Prior 328 slots and every previous page still match. `tests/leg_armour_gantry_test.gd` now sweeps both brackets past the live rig. `tests/parts_hall_test.gd` checks the shared end bay.

## Bracket access corrected, 29 Dec

The upper two bolts of LG-260-A and B were behind the bracket's own bars (93.4 mm of room at the third seat, 163.0 at the fourth, for a 105.3 mm bolt). Astra reshaped that joint from [the brief](L8-astra-brief.md). The chords now meet in a forged knuckle with a round access bore in front of each upper bolt. The strut runs level between the bolts, and a windowed web on the inner side replaces the diagonal. Both foot plates, both pads, the lower joint, all seats, holes, bounds and extras are unchanged. The other 97 nodes of the GLB are byte-identical. Triangles 1,684 → 2,520 per bracket.

Free radius around each bolt from the seat to 0.5 m past its head, A and B alike: 45.5, 43.5, 29.7 and 29.7 mm. The head needs 20.2 and a 58 mm socket 29. `models/leg-3d02/src/bracket_access_check.py` measures this and everything else in the brief against an older `.blend`, or compares two GLBs.

`leg_armour_test` (20,751 checks), `leg_armour_gantry_test` (18) and `gantry_bracket_input_test` (94) pass, unedited, with the new model and the old collision boxes.

**Next, for Integration, before anything else on this branch.** `author_leg_armour.py --check` fails until you regenerate: the brackets' collision boxes and part pictures still come from the old shape. That file was outside the model packet. Rerun `tools/author_leg_armour.py`. In a scratch copy it changed only `assets/leg-armour.json` (LG-260-A and B, 37 → 38 boxes each) and `assets/part-images/lg-260-{a,b}.svg`, not the manual. With those files both gantry tests also pass (18 and 94 checks), and the third bolt shows from more of the deck crouched: 148 of 283 spots, before 112. The boxes take the whole width of each cell, so the two bores are solid in them. If the bolts ever read as hidden, change the brackets' `cells`, never the sight check.

**D04 and D05 still need:** the LG-200 plate as a part of its own on the left leg (it is visual-only until D04), its path past the new knuckle, and its sight, driver and clearance checks with both brackets on. The knuckle stands at most 1.3 mm further forward than the old chords, and no part in the leg's `.blend`, LG-200 included, came closer. Both wait for BPI3 on main.
