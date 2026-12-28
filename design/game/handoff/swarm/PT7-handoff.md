# PT7 + PT10: turning work on the workbenches by hand

Branch `swarm/PT7`. Not merged. Delete this page with the merge.

- `scripts/work_stands.gd`: poses, the hand's turn, Shift, the click that brings a hidden place round (`offer()`, `way_round()`), highlight, prompts, saves. Machines join in with `work_freedom`, `seat_work`, `work_goal` and (coils) `work_ways`.
- `scripts/desktop_input.gd`: R held or tapped, right button, what lets go.
- `scripts/coil_winder.gd`: its own crank. `engine_crank.gd`, `pump_drive.gd`: the work catches upright.
- Other lanes' files are in one commit, "Point the manual's arc...": `targeting.gd`, `component_interaction.gd`, `manual_placement_guidance.gd`, `manual_control_guidance.gd`, `manual_cue_marker.gd`.
- Tests: `tests/work_turn_input_test.gd`, `tests/kit/work_turning.gd`; the bench builds' own cases turn by hand now.

- Look, from pictures of the running game: work that turns has one quiet contour round the whole instead of the pickup's white one (`interaction_outline.gdshader` `behind`), green in the hand; the turn arc is the manual's flat arrow bent round the work (`manual_cue_marker.gd` `turn_around()`), only until the work is aimed at or for a machine's turn, with hidden places glowing through the work instead; the click spins work in preference to tipping it; the winding crank is the rig kit's hand wheel.

## Known

- A click brings round only what a turn can show from where the player stands. Some rings on the knee cylinder's piston need a step along the bench first: "Step along the bench", with the arrow on the floor where one does, or to that side while the spot is off screen (`shown_instead()`, the marker's `step_to()`). "Get closer" at a place the work hides points there too. A spot is only given where the player's body fits, walks straight to and stands on the same floor, and the place shows or a click is offered from there (`_spot_for()`).
- The manual's arrow stands on a hidden place only while a click brings that place round; otherwise on the work as a whole, or not at all beside the turn arc (`work_stands.gd` `arrow_on()`). A place a click fits never counts as hidden, whatever the rough collision outline says (`_faces_away()`). The turn arc shrinks when the whole of it would be off the screen (`ARC_SIZES`).
- A hole that waits on the part in hand gives way to that part's own place (`targeting.gd` `_part_first()`), so no prompt asks for what the player holds.
- In every rotation the drawn work clears its pad: 51 mm at the tightest (pitch actuator), so nothing is lifted.
- `pitch_desktop_test` (named diagnostic): its counts were stale on main since 2026-12-22 (five rod clevis pieces were added) and are corrected. It still fails for its own reasons before the turning part: "Manual page fits viewport: pitch 1", "Collect and attach FA-514__001".
- Not proven: the trackpad with a key down in a browser.

## Next

1. Main up to b8eade92 (PT5, PT6, PT8, PT9) and `swarm/PT1` at 3f2f235c are merged in. The three files here give their errors with `ask()`; the old `refusal_controls` of a machine is gone everywhere. Cases for this branch: `work_turn_input_test`, `forgiving_aim_test`, `forgiving_aim_input_test`, `manual_placement_guidance_test`, `manual_control_guidance_test`, `leg_engine_arc_test`, `leg_engine_chamber_test`, `coil_winder_input_test`, `connection_discovery_test`, `targeting_candidates_test`, `orientation_test`, `knee_cylinder_bench_test`, `pump_hot_test`, `pump_volute_test`, `cue_arrow_input_test`, `cue_arrow_control_input_test`, `refusal_test`, `refusal_light_test`, `coil_outer_input_test`, `coil_winding_input_test`, `leg_engine_interlock_test`, `leg_engine_head_test`, `band_grip_test`.
2. Branch review. Pictures: `look_shots.py photograph --only crank-2m crank-close turn-hover turn-held turn-bring turn-arrow turn-step turn-pump turn-engine turn-engine-up`.
