# WS5 • Moves 1 to 3 of the hall floor are built, not yet proven

Branch `swarm/WS1`. Pages: [floor budget](../../workshop-upper-body/floor-budget.md), [mast and bench](../../workshop-upper-body/hand-bench-floor.md), [head stand](../../workshop-upper-body/head-stand-floor.md). **Not on main:** the user is asked about moves 1, 2, 3 and 6 first. One commit a move.

| Move | Commit | What it does | Limits file |
| --- | --- | --- | --- |
| 3 Ankle cradle's rack | `e39f7bde` | 0.87 east, 0.035 from the kit table. A low beam (`rack_ties`) joins the two, so no slot stays when the cradle has flown | 64, 10 gaps |
| 2 Hip's bed | `37dcd759` | `RACK_BED` in `author_hip_build.py`, solid in `hip_rig.gd`, drawn by `_rack_bed` in `hip_rig_look.gd`. `chamber_tie` out of the layout, the model, its source and its check | 62, 8 gaps |
| 1 Pallet's rest | `eeccafd9` | 0.66 nearer. Rails run to z −4.84, bolted to the right foot's stand, not to −4.31: there they ended 0.46 short of it | 60, 8 gaps |

The numbers in `layout_limits.json` are **expected, not yet measured**. `workshop_smoke_test` measures them.

**Taking one out:** the three commits share `workshop-layout.json` and `layout_limits.json`. After a revert run `author_workshop_blockout.py` and set the count by hand. Not tried.

## Running when this was written

- Tests on `eeccafd9`: GitHub run **52507248314**, still queued (`gh run view` reads it; `WS5/gh-321.log` in the session's scratchpad if the waiting script lives). The one to read first is `crane_ride_clearance_test`, which flies the ankle cradle from its rack to the foot rig with the ride platform. An earlier run was cancelled: `wide_access_test`, `hip_reach_audit_test` and `robot_workshop_test` are no routine cases.
- Pictures: GitHub run **52507312165**, still queued, kept 3 days: `gh run download 52507312165 -n pictures --dir <folder>`. Main beside the branch, places `hip-stands`, `-front`, `-close`, `-empty`, `pallet-rest`, `-close`, `-used`, `rack-ankle-cradle`.
- Push rarely and with named cases: `bin/gh-test.sh` cancels the full run a push starts; `FULL=1` in front keeps both.

## Next, in this order

1. Read both. Make the user's two sheets, "Now" beside "Planned": the hip's stands and the pallet's rest.
2. **Move 4,** with both patches (they still apply on `eeccafd9`): workbench 4's worktop and end leg 0.115 longer to x 22.405, stand H stays, `BENCH_GUARDS` out of the lane patch and its assertion.
3. **Move 5:** keep x 6.22–7.52, z 3.8–5.0 clear in `KEEP_CLEAR`. On paper the cradle's ride platform picks up at x 5.75–7.35, z 1.77–3.37, 0.43 from the frames, and crosses them with its deck about 4.6 m up. Compare that with the frames' height on `swarm/WM2`.
4. Walk round the kit table (the ring's west side, now behind the rack), the bed and the rest, in the game.
5. **Arm floor, new places from the mast** (`swarm/RM1` `1a36bddb`, lead RM8 through the coordinator): both glove stands at mast (±1.7075, 4.25), both turned round; the player stands between stand and wall at (∓2.18, 4.90), calculated. Button post (1.25, −0.92), joined to the mast's right foot. These replace the places in the bench page. Walk both, the west one with the empty pallet on its rest.
6. The four carries again with both patches, the armour clamps' new place, the fingers' stock (mouth of aisle 7, 43 part numbers), the player's start (x −8.6 to −6.6, z 1.4–3.4; `SPAWN` is Integration's), the arm cart's way, the crane for both arms. Later stages: note the count only.
7. Merge main when the coordinator says merge 45 is in: a new stand at (24.0, 7.3) in the Foot Bay. Count again.

Tools: `WS4/sim.py` counts on paper; `WS3/kit/` holds the walking tests, never committed. Blender through `bin/blender-slot`.
