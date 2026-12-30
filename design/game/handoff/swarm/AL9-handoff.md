# AL9 · Left hand on swarm/arm-hand

## Done

- b2d2e0544 exports the palm, two sizes of finger, thumb and covers. From the root use `blender -b -P game/workshop/tools/author_arm_hand.py` with GODOT_BIN set. Saved meshes with design castings for missing hardware and wiring.
- 7b361668a **Palm** (`arm_palm`), rows 357–368. Push the plate on the locked wrist, lift and lower the posts, tap the pads, seat both rails, turn and push the four blocks, fit the socket bar and feed.
- d3060d047 **Fingers** (`arm_fingers`), 369–416. The accepted 105-piece Robot finger is supplied curled at the post. Start with its page 12. Build the other three or Swap at the carriage. Push, plug and bolt all four by hand.
- 33cac1e89 **Thumb and first grip** (`arm_grip`), 417–434. Three drives, sweep and return, lift over the open fingers, connect the leads, wear the west glove. Hold E, down, across, back, up. The robot follows the staggered fingers and thumb. Release preserves the pose. Fit covers and guard, replace rods with screws, walk the bench back.
- c07d55c38, 0b5779dc0, 81e89457c and 2d997353f put the kits on Workbench 4, start the free screws before releasing the pilots, keep finished digits there for pickup and give the mirrored kits distinct seats.
- End view is the open hand, ivory covers and ochre guard on the level arm, glove down, bench latched 2.30 m away. Only these standalone stages supply the hand. [Player checks and wording](../../robot-workshop-playtest-checklist.md#al9--palm) remain open.

## RVW1 fixes in order

- 715282e47 guards V blocks and comb, sequences pad withdrawal after bore engagement and seats the straps. fb37205dc advances markers and ghosts with the remaining run, caps shared drag travel and staggers the two flags.
- 897b88c81 checks the eyes separately and cues the clear aisle. 5c87747fe and bf2a49571 sweep the restore route and test both rod handovers. 9f7f3f20f lets Swap see its own guard. Full hashes in `$SWARM_SCRATCH/AL9/wrist-fix-commit.txt`.
- Rams passed 301 rear bench, 237 rear lift, 300 outer bench, 241 outer lift, 178 eyes and pivots, 162 Swap. Each bench sampled 101 pad poses. Partial flange run saved past halfway and resumed on screw seven with six ghosts. Six interrupted and full pulses centred, both flags visible in twelve views.
- Either-side Wrist ball order deferred. The captured sequence couples feet and screws to the tilt trial. Retained the two fixed sides and 0.3 mm ball allowance. No complete replay of earlier chapters or full rerun of suspension sweeps.

## Pictures

All paths below start at `$SWARM_SCRATCH/AL9/`.

- compare.jpg pairs the drawings with Blender previews. Pin shields and cheek detail merge into the dark faces more than in the drawings.
- arm_palm.jpg shows the wrist plate, posts, pads, handles and six sockets. The frame cuts across the near edge.
- arm_fingers.jpg shows the first feed, three drives, hinge, pair and four fingers. The post obscures the root in the approach view.
- arm_grip.jpg shows the sweep, lifting head, wires, worn glove, closed fist and back. The fist is simpler and has a hole. The glove shares the view with the hand from (21.11, −2.23). The open palm is partly masked by a post.
- flags.jpg shows all six windings from both aisles. The far flag is small. These are headless mesh projections with preview colours, no native light or HUD. The workbench views omit the hall outside the mast assembly.

## Proven and open

- Staged feet, aimed keyboard and mouse, supplied chapter prefixes. Palm 387, first mount 53, long kit 421 and 340, shorts 744 each, Swap 159. Thumb drives 323, sweep and plates 393, transfer 212, glove 27, covers 206, exit 12. Partial saves included block turn, curl, push, bridge, glove and plate. Some checks preceded the last pickup and identity changes.
- All sixteen standing views cleared. Ledger 17, picker 198, contract 13, inventory, stages, pages, zones and ratchets passed. Text still rejects the approved elbow goal “Crimp each pair of valve leads.” The vocabulary correction is on swarm/arm-lines. No full suite, hosted run or player verdict.
- Sampled mast triangles at 41 poses per feed, thumb lift, opening, crossing, lowering and closing. Flange contacts at pilots and seat. **Outer fork intersects AR-568 and AR-564 throughout all four feeds.** Retained the accepted fork and covers. The short fork travels 31.2 mm. Resolve with the rig and finger owners before accepting clearance.
- The check excludes flexible leads and does not certify continuous clearance, contacts within each moving group, load balance or driver access. Repeated builds use grouped strokes. Pickup transfers a digit directly to the fixture. Carry paths, individual holder operations, cable flex, crank and load shifts are simplified. No continuous walk through all chapters.

## Next in order and questions

1. Resolve outer fork contact, check the glove under workshop light and playtest all three chapters. Should the horn clear the revised shield by retracting after it selects the fork length?
2. Join the arm lines and wrist lanes. Resume at **341, lines.29, Rim clips** through power and boot at arm_hand_bench.gd supply_arm(). Row 356 is supplied docked. Repeat moving clearances with the restored hardware.
3. After the open hand and parked bench the exact next page is **435, shells.13, Hinge outriggers**. Keep the split form supporting the gaiter.
