# NW4 | Crane saves, leg cues and mounted neck

## Done on swarm/CP6-s8
- The tip was the packet after NW3. The old chamber frame checkpoint is unrelated.
- ce5f6b403 fixes the save refusal. The hip test adds a guided turn to the live route while validation read the static layout. Loading uses the hanging pose to recover stale progress. If the route no longer fits, the load stays in place in free flight.
- crane_teleport_test passed 298 checks. Both arms, both engines and the neck foot passed validation and JSON reload at 0%, 23%, 50%, 78% and 99.9% with original and stale progress. The hip passed live and reloaded.
- NW3's 9a0485f9b floor access rule passed cue_left_leg_build_1 and _2 and cue_right_leg_build_1 and _2 unchanged.
- 81a88a566 gives the placement stub an empty registry for the floor hoist lookup. manual_placement_guidance_test passed 107 checks.
- fc6518d54 checks that the finished neck remains mounted and its trestles stay put. The old assertion expected the neck back on the trestles. chest_turn_brake_input_test passed 91 checks.
- 83225bbb8 keeps the lift down for all six neck views. The four Earth strap views passed alone. Including the earlier foot view raised the lift to the tool default, blocking Foot on before Earth strap. All six now pass together in manual order.
- chest_foot_hand_input_test passed 68 checks including fitting the strap and screws, advancing the manual and saving. This case supplies the flights.
- Shards 1, 4, 12 and 17 of 18 ran serially with --jobs 3. All 50, 51, 53 and 48 jobs passed with unchanged inputs, 175 distinct cases and 27 fixture jobs. No timeouts. All four warned over the routine budget. No limits changed.

## Evidence and limits
- $SWARM_SCRATCH/NW4/evidence.png diagrams the paired reloads and six camera checks. First-hit distances do not prove framing or visibility.
- $SWARM_SCRATCH/NW4/ contains logs and results/. named.log shows the original failures. guidance.log and input.log cover the fixes. group.log and neck.log show the combined camera run before and after.
- Headless scratch copy matched all five edited workshop files. No rendered PNGs, appearance comparison, human playtest or full 18-shard run here. The five-route loop tests crane snapshots with staged ownership.

## Next steps
1. Use the commit in $SWARM_SCRATCH/NW4/ready.txt for integration.
2. On the next GitHub look run include neck-foot and neck-foot-on with the four following views. Inspect neck-front.png for the neck between the posts, neck-below.png for the underside, neck-earth.png for both screws and neck-on.png for the seated joint.

## Questions
None open.
