# HB1 — Empty hand bench

## Done

- 282b8cbf took the models and designs by path and kept this branch's mast Markdown. e30d5403 and 5b159d37 imported nine GLBs without generating tangents on UV-free steel.
- 679383c0 assembled the slotted bench with kit finishes, moving locks, chain cutoff and hose and pilot shapes. 4c7b0bb9 added the three camera places.
- e24c1fd9 installed the bench only with Arm mast (`./play.command -- --stage=arm_mast`). c0dd9bd3 added the classified input case.
- Walk past the west glove stand and between Workbench 4 and the bench. Hold E on the bail and walk W in or S out. Release anywhere to brake. The latch seats only at the two sockets.
- At work, hold E and move the aim or step along each slide. Take a fresh grip at a stop. The front post must be aside to level the finger bar. Lower the hub grip to level it. Feed only on a row and change rows at the centre click.
- Return to 0.95, stand the bar upright and slide the post across. Hold the down cord to low, up to 0.35, push either bridge handle, lower to the seat, turn the shoes open, raise to 0.45, return the bridge and shut the shoes.
- No new cues, lamps, stock or manual pages. The left setup uses direct grips on spider and side arms while the pages that normally drive them are absent.

## Evidence and pictures

- `hand_bench_input_test` passed 331 checks in 36.1 s. Walked from spawn to the bar. Later stands supplied. Real aim, can_see from the eye, prompts, E, walk keys, both bridge handles, all rows and arm stops. Long strokes use the kit's fourfold helper.
- Stopped against an obstacle and before pinning the player against another. Recreated mast and bench from a private save mid-rail, mid-lift and mid-bridge, then finished each motion. No separate cold launch.
- Passed arm_mast_input_test, arm_cart_input_test, save_roundtrip_test, workshop_smoke_test, test_workshop_layout, gantry_layout_test, stage_contract_test, stage_picker_test, runner_contracts and test_review_rules. The six layout, stage and rules cases together warned at 70.5 s serial. Limits unchanged.
- Inspected `models/rigs/hand-bench/output/together.jpg`. The loaded reference shows the high yellow head above the dark frame, side arms, cord cones and shoe sequence. The empty game has no wrist or hand for scale.
- Coordinator to draw the following files under the GitHub look output directory. All three stands passed headless checks and centre rays hit HandBenchBody. No game pixels compared, no player verdict or exhaustive sweep.
- `hand-bench.png` covers the parked bench from the push side, 3.6 m to first hit.
- `hand-bench-in.png` covers the working position facing the mast, 3.4 m.
- `hand-bench-posts.png` covers the posts and controls at eye height, 1.6 m. Check whether the bail hides the row trigger and the cords read against the hall.

## Floor and control findings

- The current guided turn reaches z 0.72 (mast f 5.50), beyond the study's 4.25. Rails at x 22.485 and 24.095 run z −1.78 to 2.57. The cart crosses them. At route 14.49 its deck spans z −0.495 to 1.525 and the parked bench begins at 0.48, overlapping 1.045 m.
- Route unchanged. The parked bench is staged off the floor while the cart is away. Rails and mat stay. A bench off its parking socket blocks the cart. This leaves a visible disappearance and return.
- Workbench 4 stopped the walk at z 1.088. Moved 3 and 4 with stands 0.91 m west in Arm mast per hand_way.py. No normal layout edit.
- At the side stand the bridge trigger passes 0.35 m from the eye. Normal grab depth ran out at 0.676 m after re-grabbing. Used 1.20 m of hand swing for the track. Box guards and receiver sight checks do not prove every mesh sight line.

## Next in holder-design order

1. Supply the locked level wrist, elbow and mast at 4.50 and park the cart. Replace temporary direct grips with page-driven holders. Cue the bail and work socket. Use spec_palm.json and check_palm.py for strokes and mirrored pads.
2. Palm 1 slide AR-621 on shoes and clamp through eight screws. 2 support AR-622 on pins and blocks through four screws.
3. 3 lift AR-623 by 1.17 and settle to 0.93. 4 finish its screws before the AR-640 tray comes in. Release after bracket screws.
4. 5 keep the liner clamped through six screws. 6 press heel pads. 7 seat both rails and 8 retain through all screws.
5. 9 support four blocks in any order with individual noses. 10 finish screws before retracting plugs and shifting the front post.
6. 11 assemble contact strips on the workbench. 12 mount the socket bar with the side clamp. 13 seat sockets and jumper.
7. Four finger builds then thumb transfer. 14 confirm mounts. 15 clip and wire leads. 16 test the glove before closing the back.
8. 17 clamp and screw guard. 18 hang spacers on guides. 19 support and clamp back plate, exchange each guide for its screw, clear holders and roll out. Test each interruption and both hands.

## Questions

- Which floor change should replace temporary staging so the bench stays visible through the turn?
- Reconcile page numbering before authoring. This branch's design/arms/parts/palm.md and whole.csv combine thumb post and bracket on 3, put the socket beam before strips and end at 18 with clearHand at 433. The holder design uses 19 and release at 434.
