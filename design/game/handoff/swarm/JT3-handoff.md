# JT3 handoff
## Done

- The branch ended at the JT3 packet after JT2's handoff. There was no unfinished lane checkpoint.
- f3e4970e9 joined 39ae66cd9 with join_branch.py, retained the section lists and rebuilt assets.
- 4ee27fa4b and 5d41be531 split all 59 cases above 100 s in the supplied run. All 120 parts passed by name.
- 8d4eb75e7 split the last setup at head_frame. With only backpack saved and complete requested, 41 checks became 23 + 23. Both paths passed. No case timeout or job deadline changed.
- The table takes the longer observation per name and divides split weights equally. Nineteen older estimates above 100 s were outside the supplied run's over-100 list. New trip groups budget 89 s each.
- Four workers per shard instead of three. The 18 cold shards forecast 731–748 s including save jobs and dependency waits, excluding checkout and import. Three workers lack capacity for the setup work.
- a15c5403b checked 94 crane and 42 hoist trips once across 12 routine groups. All 61 previous contacts recurred within 20 mm of baseline. Cleared entries print without failing. Eleven groups passed.
- runner_contracts (27), test_review_rules (30) and run_review.py --no-regressions --no-geometry passed. Review reports went to scratch and generator checks ran serially. No gameplay edits beyond the merge.

## Checks before → after

Original non-cue runs and passing split runs, including repeated setup. Manual order kept all 772 rows.
Each of the 32 cue cases has two success checks by construction → four across two runs.
The contiguous page contract passed. Overall 3,358 → 3,706 excluding fixture jobs.

| Original case | Before | After |
|---|---:|---:|
| `calf_engine_ride_test` | 72 | 79 |
| `chamber_bed_test` | 74 | 78 |
| `chamber_rings_on_test` | 68 | 73 |
| `chamber_turnover_test` | 159 | 160 |
| `chest_base_beams_input_test` | 121 | 143 |
| `chest_base_deck_input_test` | 173 | 176 |
| `chest_base_down_input_test` | 111 | 115 |
| `chest_base_legs_input_test` | 196 | 198 |
| `chest_base_refusals_input_test` | 54 | 59 |
| `chest_beam_back_input_test` | 184 | 188 |
| `chest_lift_guard_input_test` | 41 | 42 |
| `chest_lift_input_test` | 68 | 71 |
| `chest_nest_hand_input_test` | 89 | 104 |
| `chest_posts_input_test` | 80 | 93 |
| `chest_ribs_hand_input_test` | 156 | 157 |
| `core_contact_input_test` | 133 | 138 |
| `core_cradles_input_test` | 198 | 202 |
| `core_panel_input_test` | 118 | 123 |
| `deep_aisles_input_test` | 96 | 144 |
| `front_plate_input_test` | 134 | 139 |
| `hip_rig_cue_test` | 204 | 208 |
| `knee_cylinder_bench_test` | 292 | 314 |
| `leg_engine_chamber_test` | 73 | 94 |
| `manual_order_2_test` | 82 | 150 |
| `pump_volute_test` | 69 | 72 |
| `shin_wiring_input_test` | 56 | 63 |
| `work_turn_input_test` | 193 | 195 |

## Picture, limits and next steps

1. **trips_chest_neck stays red.** See `$SWARM_SCRATCH/JT3/neck.png`. During pickup both hanger posts
   overlap the west and rear floor solids by 60 mm at Neck box step 5 and 50 mm at step 6.
   The diagram shows sampled bounds. Verify the drawn posts and source heights before changing geometry.
2. Rerun that group after correction. The four new reports remain outside the 61-contact baseline.
3. Check the 90 s group and 13 minute shard targets on GitHub. No live CI, visual playtest or speed trial.

## Decision by the lead: trips_chest_neck

Fix the cause, don't add the four reports to the known contacts. Top plate (`chest_top_plate_rack`, source y 0.2925) and Flange (`chest_flange_rack`, source y 0.31) lie so low that the
crane's hanger posts reach into the floor. First check the drawn posts at the pickup pose. If they really reach that low: raise the bearers of both racks, and the source poses with them,
by the overlap plus 20 mm of air (about 80 mm), through the generators; nothing else moves. If only the sampled bounds are too long, correct the sampling. The lane that joins these
tests with the shoulder cup does this in its own commit, then runs `trips_chest_neck`, both shelf aims and the input cases of the neck box by name.
