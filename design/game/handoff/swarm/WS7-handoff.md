# WS7 · Hall floor trial on `swarm/WS6`

## Done

- Moves 1–3 remain unapproved. Pallet rest `eeccafd9` + `700c893b` moves 0.19 m. Hip bed `37dcd759` + `835a1e69` keeps the lifts fixed. Ankle rack `e39f7bde` moves 0.87 m.
- `d0a187dc` backed out the mixed checkpoint. `1bce71c7` moves the north row 0.91 m west, with homes, crane endpoints and seven test paths. No assertions removed. The panel audit stays.
- Move 4 `c87ba023` + `76fee507` extends the top and east leg to x 22.405. H stays at 21.64. Stretching the old mesh flipped five faces. Blender now bores the longer plate at source with the same 175 hole centres. No flipped top triangles.
- Move 5 `80a547b0` + `89987400` keeps x 6.22–7.52, z 3.8–5.0 free. WM2 gives 1.36 and 1.115 m high separately. Pickup clears by about 0.43 m in plan. The crossing deck is 4.60 m high.
- `b8545933`, `e279f518`, `01cb6814` cover the [mast, gloves, stock and lane](../../workshop-upper-body/hand-bench-floor.md). The lane patch applies cleanly. Its diff context triggers four space-before-tab warnings. The current right arm store violates two rules with it applied, so the live floor stays whole.
- `dc1a9893` records the [head stand walk](../../workshop-upper-body/head-stand-floor.md). Integration owns the start move. No new player text.

## Pictures

- `c7c4927c` [Hip bed](../../workshop-upper-body/hip-bed-comparison.jpg) shows a continuous base, visually heavier once empty. GitHub run 52507312165 predates the corrected crossbeam ends.
- `4e17458a` [Ankle rack](../../workshop-upper-body/ankle-rack-comparison.jpg) shows more open floor west and less sight of the kit table. Both sheets compare the earlier main and trial captures. No current render or player approval.
- Those two commits used the local machine identity in Git metadata. Keep them private and take their file contents under the project identity before publication.

## Evidence and limits

- Fresh `workshop_smoke_test` passed at 63 islands including the lift and 8 gaps. No limits or exceptions changed. The live zone audit passed with six existing entries.
- `crane_ride_clearance_test` passed 105 checks. `chamber_carry_test`, `chamber_haul_test`, `pump_carry_test`, `band_carry_test` passed 105 together on the rebuilt bench.
- `crane_ride_routes_test` passed before the mesh correction. `cue_left_calf_1`, `cue_chest_base`, `calf_engine_ride_test`, `workshop_paint_test` passed on the rebuilt bench. Setup, haul, calf and paint initially timed out or exceeded limits. Staged retries passed unchanged limits. Routine budget warnings remain.
- WS3 kit in temporary worktree storage, arm stores replaced with mast, cart, gloves, five shelf columns and frame boxes plus the hand bench outline. Waiting 64/8, pushed in 65/8. Pallet on rest adds two gaps. These are projections. The stricter fresh baseline still applies at integration.
- Corrected routes passed 69/70 waypoints including both gloves, bench sides, handles, bar, aisle 7 to E, kit table ends, bed, rest and head stand. Turn before the core rack. Cross behind the head at z 6.12 to avoid the lift stops at 5.50–5.60.
- Chest base with real empty pallet and trial equipment measured 62/10 waiting and 63/10 pushed in. Both west glove walks passed. Both attempts at the same control position failed. The brace ends at x 20.633, stopping the player at 20.894 instead of 20.84. Both walks reached 21.05 at z −6.78. Button reach remains open.
- Walks used empty hands. No proof of ring pickup, loaded finger access, moving handles beside H, cart travel, arm crane trips, head platform clearance or both collars stored together.

## Next in order

1. Coordinator to capture main and trial using `look_places.json` IDs `hip-stands-front`, `hip-stands-empty`, `hip-stands-close`, `hip-stands`, `rack-ankle-cradle`. Refresh the two sheets before decisions.
2. GitHub routine groups, at most four per run
   - `test_workshop_layout`, `zone_register_test`, `foot_build_content_test`, `workshop_surfaces_test`
   - `parts_trolley_floor_test`, `parts_trolley_input_test`, `foot_rig_pallet_input_test`, `crane_ride_right_leg_test`
   - `crane_ride_hip_frame_test`, `crane_ride_hip_waist_test`, `hip_rig_clear_test`, `hip_rig_look_test`
   - `chamber_bed_test`, `leg_engine_bench_test`, `coil_bench_room_input_test`, `cylinder_bench_room_input_test`
3. Retire the ready-made arm stores with the mast. Fit rails and sockets with the lane patch. Recount actual hardware before activation. Remove the ready-made head and shoulders before placing the stand and moving spawn together.

## Questions

- Moves 1–3 and sinking the hip bed still need a decision. Can the mast controls be worked from x 21.05 with the post fixed?
- The stock brief says 43 numbers. The current CSV assigns 44 to fingers or thumb. Reserve five columns pending reconciliation.
