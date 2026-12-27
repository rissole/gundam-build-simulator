# L7 • left-leg closures

Read main checkout `design/game/handoff/swarm/board.md` Current shift and `design/game/christmas-swarm-plan.md` Dispatch and recovery before resuming. Branch `swarm/L7`, base `fd3ff16c`, tree `.claude/worktrees/L6d`. Coordinator owns staging, review, publication and player checklist. Automated checks only.

## H08

Use Left-leg construction (`./play.command -- --stage=left_leg_build`), chapter Left-leg construction, STEP 21 OF 58, “Inner rear hip lug”. Can you spot both washer seats from the left walkway past the lug? New part and page “Inner rear hip lug”, card “LG-244-L”, part “LG-244-L · Inner rear hip lug”, goal “Bolt the inner rear hip lug to the back of the upper-leg beam.” STEP 22 OF 58, “Deliver the Engine cradle”. “Raise the leg, roll it rear up, then crane LG-440 from the top of the shelves down onto the shin.” → “Crane LG-440 from the top of the shelves down onto the shin.”

- H08. Hip clamp → release leg clamps → lift → roll → left HIGH → lug → four fasteners → LOW. Cue walk `cue_left_leg_build_2` passed 8 objectives and following cradle. Real `rear_lug_input_test` 86 checks. Both service walkways start LOW. Wrong pose and missing washer refused. Actual fetch, ride, five fits, reload between bolts and return. All five targets clear at 11/11 stands each. Rear thigh plate waits for both bolts. Right beam keeps original hip hardware.
- Local evidence in `game/workshop/verification/regressions-20261227T022027.661711Z` and `regressions-20261227T022330.393530Z`. First passed cue, spar (27,602 triangles bare), armour, hall and manual objectives. Corrected fixture starting right walkway and expanded leg shelf baseline by 24 hits, 0 wrong, 28 looks. Reruns passed lug, shelf and knee cylinder fit. Timing warnings. The visual model registry (162) and manual walk (515) passed at this checkpoint.

## Rear closures

Use Left calf (`./play.command -- --stage=left_calf`), chapter Left calf. The second turnover follows the side shells, hatches and kneecap bracket. Both shells are installed with the leg front up, which requires both walkways below HIGH. With both shells on, HIGH goes to 4.35 m instead of 3.20 m to see into the recessed seats past the rims. LOW and STOW stay at 1.50 m. Nothing moves on seating or releasing the shroud. Workshop owns the telescopic stages and underside recovery grip on each existing lever.

- STEP 22 OF 30, “Outer calf hatch”. “Hang the hatch and pin its hinge, then give the leg back to its clamps.” → “Hang the hatch on the outer shell and pin its hinge.” Is it clear why the hip and foot clamps stay on?
- STEP 24 OF 30, new “Deliver the Calf shroud”. “Turn the leg rear up and crane LG-420 onto both hanger rails.” Can you follow the shroud past the foot portal to both hanger rails?
- STEP 25 OF 30, new “Inner shroud screws”. “Fasten the inner side of the shroud to the hanger rail.” Can you see the foot-end recess from the walkway?
- STEP 26 OF 30, new “Outer shroud screws”. “Fasten the outer side of the shroud to the hanger rail.” Can you tell which pair of screws remains after changing sides?
- STEP 27 OF 30, new “Bridge panel”. “Fit the panel between the nozzle openings and fasten its inner end.” Can you line up the panel between the nozzle rims from HIGH?
- STEP 28 OF 30, new “Outer bridge screws”. “Fasten the outer end of the bridge panel.” Can you distinguish the two close screw holes?
- STEP 29 OF 30, new “Outer grab rail”. “Bolt a grab rail to the outer calf shell.” Can you find the rail seat near the hatch from LOW?
- STEP 30 OF 30, new “Inner grab rail”. “Bolt the inner grab rail on, turn the leg front up and return the leg to its clamps.” Can you follow the return to the clamps before docking?

New part IDs and names “LG-420 · Calf shroud”, “LG-430 · Bridge panel”, “LG-470 · Calf grab rail”. New stand “Calf shroud stand”. Existing prompts use these names, including “Secure the Calf shroud before moving the rig.” Leg cards now 23, total 708. Shelf aim 392 hits of 420 views, zero wrong. A26–A27 initial `shroud_input_test` passed 90 checks in `regressions-20261227T023142.818900Z`. In-flight and HIGH saves restored. Ridden approach, magnets on and off, unsecured load held all four controls, hardware by hand from both sides, each foot-end target clear at 17/17 or 18/18 stands, knee end at 91/91 to 99/99. Hip order, hall and shelf passed. Inputs changed during that run. The direct checks below repeat the route with the final geometry.

Workshop proof `regressions-20261227T023358.070102Z` passed unchanged inputs. Recovery 42, station 147, support 47, handle 328, fixture 31. Both 4.35 m decks ridden up, called down by each selector's underside grip from the stair head and boarded. One lit grip, original upper control on deck. No drawn station penetrations in the automated sweep. Shroud route ends clear with both walkways HIGH and both LOW. Original 3.20 m HIGH retained before the second side shell. Sources checked byte-identical by author_leg_armour, author_knee_cylinders, author_engine_fit, author_visual_models and author_workshop_blockout. Existing 6 zone exceptions unchanged.

### Objective checks

`regressions-20261227T023648.905633Z` passed `cue_left_calf_8`, `cue_left_calf_9`, `cue_left_calf_10` and `crane_ride_clearance_test` (102 checks). Cue 9 loaded nine saves through step 26. Cue 10 loaded eight through step 30. The bridge clicked but exposed only nine possible stands before adjustment. Measured the panel's inner top face and moved the aim to (0.44, 3.45, 1.238). No change to model, reach or acceptance. At `regressions-20261227T024258.822856Z`, `bridge_input_test` passed 141 checks and the panel was clear at 55/55 stands.

| Step | Controls, fetch and fit |
| --- | --- |
| A19 | The hatch and hinge pin go on, then a washer and bolt. No return to clamps here. |
| A26 | Grip and release already met from the side shell. Chain lifts, roll takes six hauls, crane pickup, engage, carry, seat, release. |
| A27a | W-36 and S-36140 before the left lever. Ride HIGH, fit pairs 3 and 4, return LOW. |
| A27b | Same two drawer families, right HIGH, pairs 1 and 2, return LOW. |
| A28a | LG-430, W-24 and S-24090 before left HIGH. Fit the panel, pairs 3 and 4, return LOW. Save and reload with both inner screws fitted. |
| A28b | W-24 and S-24090 before right HIGH. Pairs 1 and 2, return LOW. Bridge fasteners clear from 35–42 stands each. |
| A29a | Right LOW. LG-470, W-24 and H-24070. Bolt the outer rail through both holes. |
| A29b | Left LOW, same stock. Fit the other rail and both pairs. Each rail target clear from 158 stands and hardware from 155–216. Roll front up, lower with the chain. Trying the hip clamp too early names the leg clamps. Close them, park the hip clamp and retain all couplings. |

### Final direct checks

`regressions-20261227T024258.822856Z` passed six cases with unchanged inputs in 221 s. The left-leg and calf fixtures passed 27 checks. Spar fit passed 76 and leg armour 19,449. Rear lug 96, shroud 109, bridge and rails 141. Amber before aiming and green before clicking for all 32 hand placements. The crane showed the landing in transit and each target turned green when ready. Saves restored the lug between bolts, the load in flight, the rider beside the loose shroud on HIGH and the bridge between ends. The bridge test took 72 s and the shroud test 59 s. Timing warnings remain.

`regressions-20261227T024655.005560Z` passed five cases in 245 s with unchanged inputs. The original 3.20 m ride and stair recovery passed 135 checks, inner calf 72 and leg controls through the shroud, back to clamps and first three hip cylinders 175. Left calf, 30 steps, existing words unchanged on these pages.

| Step | Controls, fetch and fit |
| --- | --- |
| 7 • Outer hanger rail | C05a right HIGH, rail and four fasteners, right LOW. Retire that return when the outer shell has arrived front up. |
| 8 • Inner hanger rail | C05b left HIGH, rail and four fasteners, left LOW. Same retirement. |
| 9 • Front calf stays | A21 both stays and four fasteners, roll front up and lower. With both side shells on, do not ask for this turn again. |
| 10 • Hose ends and sensor leads | V07 still offers both connection groups after the first return. |

`cue_left_calf_2` and `cue_left_calf_3` passed. The latter also logged three ObjectDB instances left at Godot exit.

`regressions-20261227T025112.017950Z` passed four cases in 59 s unchanged. Outer calf 61 including the early return to clamps, robot content 242, manual objectives 586 and manual walk 522.

Changes in `game/workshop` cover armour, engine and hall authors, derived leg, knee, engine, visual, layout, lettering and chapter assets, four inventory images and imports, stage preparation, rail, cradle, controls, walkway appearance, input and geometry tests, their inventory and UIDs. Use author_leg_armour, author_knee_cylinders, author_engine_fit, author_visual_models, author_workshop_blockout and author_lettering in sequence after a shared generator edit. Card and aim counts above apply before any booster reconciliation. No Blender, rendered review, diagnostics, staging, commit or push by Integration. No player approval implied.

`regressions-20261227T025226.203925Z` repeated `cue_left_calf_3` alone. All 74 objectives and five restores passed in 33 s. Its three-instance Godot exit warning repeated, absent in L6f at `regressions-20261227T013421.265844Z`. The investigation below identified both playbacks. No script errors.

## After CI 52047128568 on 93db84ee

- The geometry observer followed the shroud page to HIGH with the empty crane still at the seat. The stage runner now parks the hook after releasing a rear load, before raising the walkway. The rig still checks the finished fastening. No change to the player's crane or to collision rules.
- A supplied cradle in the thigh-line fixture skipped H08. All supplied cradle trips now fit the lug during the first turnover before pickup. The pipeline fixture verifies both bolts so the tracked page correctly sends the player to LG-501-L and LG-503-L. Removed the knee test's duplicate fill.
- Matched the three ObjectDB IDs to the two V07 sensor leads and their shared 0.4 s clunk in a temporary copy's routine cue check. A single frame after freeing was insufficient. The cue runner now gives active non-looping 3D WAVs time to finish before freeing the scene. The wait stops as soon as the sounds end and is capped at 600 ms. This affects test teardown only.
- Ran `run_review.run_geometry` with CI's 30 Left calf and 19 Left-leg construction pages. Both passed in 118.9 s, 235 and 214 findings with zero failures. See `game/workshop/verification/L7-geometry-left_calf-left_leg_build.log`. All six rear fastening pages reached. Existing H04 and H05 walkway messages match CI. The separate stage-fixture subprocess logged four ObjectDB objects at exit when preparing Left calf.

Targeted `run_regressions.py --jobs 1` passed six cases with unchanged inputs at `game/workshop/verification/regressions-20261227T031619.733720Z`. Thigh lines 47, manifold 76, line couplings 62, knee fit 64 and geometry rules 27. The calf cue checked 74 objectives and five restores, with no leaked ObjectDB instances. The interval from its last check to the final pass message, including freeing both scenes, was 487 ms in the 28.5 s cue run. Verbose Godot output still listed one unclaimed StringName, RAKES. Full targeted set 302.7 s with a timing warning. No wording, placement or stock changes in this correction.

## After CI 52050061852 on a90690e3

The new parking order exposed a blocked instruction. A front-up delivery asked the player to roll with an unsecured rear load. The receiver now checks what holds the roll. While the released empty hook is still down, “Roll the leg front up first.” on that delivery and the rig's “Secure…” refusal below both become “Raise the crane first.” With the hook raised and the load still loose, the delivery now gives the same “Secure…” refusal as the rig. Normal roll instructions resume after fastening. No change to movement, locks, saves or objectives.

- Left-leg construction (`./play.command -- --stage=left_leg_build`), chapter Left-leg construction, STEP 22 OF 58 “Deliver the Engine cradle” into STEP 23 OF 58 “Cradle and knee manifold, inner side”. “Secure the Engine cradle before moving the rig.” Can you tell when to lift the hook and when to go up the walkway?
- Left calf (`./play.command -- --stage=left_calf`), chapter Left calf, STEP 24 OF 30 “Deliver the Calf shroud” into STEP 25 OF 30 “Inner shroud screws”. “Secure the Calf shroud before moving the rig.” Does the refusal direct you to the next action before and after lifting the hook?

`game/workshop/verification/regressions-20261227T034050.331829Z` passed 10 fixture checks and all 45 `foot_rig_refusals_test` checks with unchanged inputs. Heard 595 refusals and followed 200 through to movement. For both loads the test checked the released hook's up command immediately before the stage runner lifted it, then checked the left HIGH selector and the state and prerequisites of inner washer 3. Model checks only. Ridden input confirmation goes to CI. The 90.4 s run exceeded the 60 s target, including 79.1 s for the refusal test.
