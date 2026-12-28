# PT7 + PT10: turning work on the workbenches by hand

Branch `swarm/PT7`. Not merged. Delete this page with the merge.

- `scripts/work_stands.gd`: poses, the hand's turn, Shift, the click that brings a hidden place round (`offer()`, `way_round()`), highlight, prompts, saves. Machines join in with `work_freedom`, `seat_work`, `work_goal` and (coils) `work_ways`.
- `scripts/desktop_input.gd`: R held or tapped, right button, what lets go.
- `scripts/coil_winder.gd`: its own crank. `engine_crank.gd`, `pump_drive.gd`: the work catches upright.
- Other lanes' files are in one commit, "Point the manual's arc...": `targeting.gd`, `component_interaction.gd`, `manual_placement_guidance.gd`, `manual_control_guidance.gd`, `manual_cue_marker.gd`.
- Tests: `tests/work_turn_input_test.gd`, `tests/kit/work_turning.gd`; the bench builds' own cases turn by hand now.

## Known

- A click brings round only what a turn can show from where the player stands. Some rings on the knee cylinder's piston need a step along the bench first: "Wrong side".
- In every rotation the drawn work clears its pad: 51 mm at the tightest (pitch actuator), so nothing is lifted.
- Not proven: the look of the outline, the prompt rows and the winding crank in the running game; the trackpad with a key down in a browser.
- `pitch_desktop_test` (named diagnostic) fails before it reaches its turning part: it still expects 91 pieces.

## Next

1. When PT6 and PT1 are in main: merge main, rerun `work_turn_input_test`, `manual_placement_guidance_test`, `manual_control_guidance_test`, `leg_engine_arc_test`, `coil_winder_input_test`, `connection_discovery_test`, `targeting_candidates_test`, `orientation_test`.
2. Branch review.
