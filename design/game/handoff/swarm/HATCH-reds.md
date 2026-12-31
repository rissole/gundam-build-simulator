# Red cases of the intakes' and hatch's full run (7644bfadc, GitHub run 52875063549)
Logs: $SWARM_SCRATCH/REDS/hatch/r*/**/<case>.log ; all reasons in one file: $SWARM_SCRATCH/REDS/hatch-why.txt

**A player can't do it (first):**
- cue_hatch_frame_1, _3, _5: hatch_frame pages 0 (CH-899-R), 2 (CH-888-R, -L), 4 (CH-892-A, -C): "no stand takes it", about 100 x "Wrong side". cue_hatch_works_4: page 10 "Two bars", CH-893-B__002: can't be seen (73) or wrong side (30).
- cue_hatch_frame_7, "Bolts from behind": held Space never gets to "Release the magnets", so six bolts are never reached.
- crane_ride_clearance_test, crane_controls_test: hatch_over blocked by the beam brace on the way to the approach, its hanger in the floor at the seat (foot world); "hatch_over has a load to look at: 0".
**One cause, twelve cases:** every trips_*: "one group for hatch_frame".
**Manual:** manual_objectives_test, manual_completion_test: unknown command hatch_hooks on hatch_drive, unknown completion machine; hatch chapters don't complete from kept state.
**Data and text:** test_review_rules (stages: scripts/build_stages.gd complete...rk; text.verb in assets/build-stages.json ...mp), robot_content_test ("CH-879-L" has no -R), runner_contracts (hatch_input_output_test isn't a section run from a fresh start), geometry review of hatch_frame (7 pages) and intake_left_filter (4 pages).
**Counts and places:** chest_storage_test, core_parts_test, parts_hall_test (h-08025: 87, h-06016: 105; 93 lean rails: ch-895-a, -c, ch-879-b 18 to 35 mm off), shelf_aim_test, shelf_aim_deep_test (71 missed looks, ch-891-a and others: a real aiming fault, the limit stays).
**Stale generated file:** test_leg_engine_parts, data rules: author_booster_parts.py (fixed in 3ceb2a372, check).
**Not the game's fault:** time-outs on slow GitHub machines: chest_beam_fixings_input, cue_foot_drives_3, cue_hip_frame, cue_left_calf_11.
