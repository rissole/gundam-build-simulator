# AL4 · Upper elbow and forearm frame

## Done on swarm/arm-elbow

- 6d93df760 adds five ring shots and rounds motor and drive normals. The full hash is in `$SWARM_SCRATCH/AL4/pictures-commit.txt`.
- a93152225 builds **Elbow** (`./play.command -- --stage=arm_elbow`), rows 91–98, eight pages and 49 parts. The cart brings the stack and both gears. Jack the plate and blade separately, tighten each run, fit the dry branch, valves and gears, then pull the cart away. The pinned ring stays at 4.50 m.
- 2238601f1 starts **Forearm frame** (`./play.command -- --stage=arm_frame`) with V and heel inserts, jib lifts, side rails, pipes and valve bridge. 86d98156c adds the sockets and lines 5–9 at their ledger positions, including the upper fittings on the mast.
- 82527603d finishes rows 99–124, 26 pages and 96 parts. Tap each dowel twice, lower the seat to the end jack, traverse and close 80 mm along the dowels. The bar limits approach to 118 mm. Fit cooler arms, pipes and lips. The complete frame rests flat on the locked cart in the bay. The robot keeps its delivery arms.
- cab39ed09 checks initial states, tightens wording and keeps the jib trolley on the beam while the fall inclines to the load. Regenerate both assets with `blender -b -P game/workshop/tools/author_arm_elbow.py` from the root.
- 3dfba87ae is the isolated RVR1 fix. Its full hash is in `$SWARM_SCRATCH/AL4/ring-fix-commit.txt`. Held keys brake at each stop. The prompt follows the flank and the arrow follows travel. The exposed shaft is solid. Cart, walk and lift destinations reset to cyan. Step 10 teaches crouching. Spin is on the bench and seats stay in tray order.

## Pictures beside the design drawings

- `$SWARM_SCRATCH/AL4/ring.jpg` shows the open box, poles, stop block, raised load and bar. The post bore is hard to see and the grip is cropped.
- `$SWARM_SCRATCH/AL4/elbow.jpg` shows eight heads under the plate, their disappearance into the blade and both gears. Supplied castings have deeper recesses than the sketch. Dark valves blend into the block.
- `$SWARM_SCRATCH/AL4/frame.jpg` shows both supports, open pipes and the seated bridge. The bridge is darker than the drawing.
- `$SWARM_SCRATCH/AL4/lines.jpg` shows four sockets, two copper tails and the underside. The cart obscures part of the boot.
- `$SWARM_SCRATCH/AL4/end.jpg` shows the mallet, end jack and finished frame. The flange hides part of the cooler connections.
- These are isolated headless game meshes in Blender. Custom normal import crashed, so the pictures use flat shading. A separate Godot probe found smoothed corners, sharp boundaries and zero changed corner positions in both groups.

## Evidence and limits

- Headless aimed input passed arm_elbow 346, arm_frame 838 and arm_ring_walk 410 checks. Tested partial strokes and reloads, both pad halves against all eight driver lanes, 41 samples per jib lift, both flanks and held keys, shaft approaches and exits, and an old save in the grip. Stop drift, wrong flank, shaft crossing and stale ghost colour reproduced before repair.
- Stage contract 13, picker 168, seven ledger tests, inventory and review rules passed. Three existing long errors remain outside the arm. Design checks covered plate and gear seats, teeth, 121 cart stations, oil isolation, dry contacts and driver windows.
- Feet were staged for most fittings. No continuous player walkthrough, full dynamic collision proof, physical lifting or sealing proof, native lighting check, web export or player verdict. The jack, gear transfers, clamps, crimping and lead flex are approximations. No push.

## Next in order

1. Take the two isolated ring commits above. See [ring player checks](../../robot-workshop-playtest-checklist.md#rvr1--roll-ring) and [new stage checks](../../robot-workshop-playtest-checklist.md#al4--elbow).
2. Start at whole.csv row 125, elbow.6 **Rolling gears**. Index both wheels on the eye, tighten their screws, roll under the elbow and pump the last 60 mm. Keep the pin down and support the frame through the link and axle work.
3. Recheck player and load clearances on that trip before enabling the bend.

## Questions

- Can all arm benches share one rule for naming and lighting a carried assembly? Deferred per RVR1. The ring uses member lists, the shoulder uses a separate hanging mechanism and the bone uses stock runs. The wound pair, rotor and drive still identify their first part.
- Do the paired contact strokes and the transfer to the end jack read clearly in play?
