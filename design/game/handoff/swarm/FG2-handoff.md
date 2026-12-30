# FG2 · Robot finger

## Done on swarm/finger

- 62a274456 merged 02b1c92b1. Thigh brackets keep the end bay. The deep finger drawers use the east side of aisle 5. 762661145 merged swarm/finger-models, retaining the later hand cart and both hardware generators.
- 9e5820205 took the eight CI shards and case times from 7aaa1f7e4. 8a9c7b8a6 checks deep drawers and counts planned stock. parts_hall_test passed 1,277 checks. shelf_aim_test passed nine, with all 52 stocked Legs cards hit and no misses anywhere.
- 2850adbeb separates outer AR-569 from inner AR-557. The second and third sleeves move 31.2 mm towards the foot. Both finger designs passed. 5e0c74e7f rebuilt electrics. accept.py passed 20 placements of four numbers at 112 KB of 160. Blender warned during packing. Reopening resolved the kit texture at 1024 square.
- 13715d430 removes drawings.glb and its generator. All 105 playable seats use saved meshes for 30 numbers. The long finger keeps AR-557. The full ledger has 2,431 seats and 521 numbers. The last six screws target the well mouths in the new screw frame. The manual uses the width of each picture.
- c43cce9fa rebuilt cards and catalogue images. 42927a4bf gives the crank arm, shaft and handle one drag, with shared drive arrows. Both look targets follow the handle. The finger follows the range finder in the sequence. When that final chapter is complete the panel folds like the mast's.
- Both author_arm_parts.py --complete and --complete --check passed, as did both ledger tests, import, lettering check and the tree conflict search. The post-merge and final run_review.py --no-regressions --no-geometry main...HEAD checks passed.

## Pictures

Under `$SWARM_SCRATCH/FG2/` unless otherwise stated.

- compare.jpg places models/arms/output/finger-inside.jpg beside Blender views from Godot poses. The worm gears and copper bands read, but the brass is duller, dark cheeks merge and pad grooves are harder to see.
- leads.jpg shows AR-557 above AR-569, aligned at the foot on the right.
- cards.jpg shows the 27 actual aisle cards. The lead is foreshortened to show the sleeves. The bore now shows in the black ring.
- manual.jpg shows the eleven sets of highlighted meshes in page order using the diagram cameras. The side screws still look thin. These studio renders omit translucent context, HUD and native lighting.

## Continuous check and limits

- `$SWARM_SCRATCH/FG2/through.gd` and through.log record 394 passes from the arm_finger boundary, all 11 pages in order. Input operated each control in sight and reach, saving and reloading partway through three motor turns, spin, curl, opening, lead pull and final curl. All three clips engaged. The shelf and folded panel survived reload and the finger came back off.
- The harness stages stances for fetching parts and working at the bench. It walks the finished finger from G with keys. Back away first, turn west, pass the clamp at x 16.45, cross at z 0.2, then follow aisle 5 at x −6.025 to the deck. All 1,143 moving physics intervals cleared the solid sweep. Earlier routes met a pump and a clamp horn. Other paths and other stands remain unproven.
- No hosted CI, whole suite, native rendered review or human acceptance here.

## Next in order

1. In an authorised design pass regenerate whole-stock.csv and downstream arm summaries for AR-569. The permitted finger tables and model data are current. The game ledger splits the older combined stock row until then. Remove that conversion and update its test together.
2. Check hosted CI and recapture finger-crank, finger-half and finger-shelf in the native workshop. Use the Robot finger entries in design/game/robot-workshop-playtest-checklist.md for player checks.

## Questions

- Do the three pull stops read clearly, and are the screw wells easy to find with zoom?
- Is the departure from stand G clear enough beside the occupied pump stand?
