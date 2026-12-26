# WB1 · Clamp bands on the existing workbenches

Design checked against e9aa027d. [Current shift](../handoff/swarm/board.md#current-shift) and [Dispatch and recovery](../christmas-swarm-plan.md#dispatch-and-recovery) in the main checkout govern the next packet.
Run `python3 -B design/game/workshop-upper-body/WB1.py`. This reads the [band design](../../torso/backpack/parts/band.md), layout and existing cabinet dimensions.

## Storage from the start

Use aisle 2’s empty end wall for this slice. Keep the reserved booster frame bays on its sides. This supersedes the proposed aisle 8 locations in [homes.csv](homes.csv) for these parts. Leave the small ready-made backpack, its hardware and delivery available.

| Place in metres | Before | After |
| --- | --- | --- |
| 2B west, x 4.925–6.525 facing south at z −21.05 | Empty L | Four BP-301 on the low deck, four BP-309 on the high deck |
| 2B east, x 6.525–7.325 on the same face | Empty s | One m cabinet, 17 occupied drawer fronts |
| Hardware bank | W-24 and H-08025 already stocked | Add two washers and 16 screws to those same pools |

Use [WB1.py](WB1.py) `BAYS` as the exact `DEEP_AISLES["foot_2"]["back"]` sequence. Include the 19 new families in the generator’s stocked and planned sets. Keep N-24 here for future chest screws too. No other bins move. Draw all hardware from one bin per number including the grip and keeper screws, and the three split pins. Both sets total 138 pieces. The first five pages take 53 per band. Reserve the remaining 16 per band for the four engine keepers. A prebuilt second band must account for its own pieces exactly once.

Use the existing shelf rail at 9° lean for straps and 6° for rails, measured with the long sides horizontal. Recompute shelf transforms in the imported part frames. Carry the strap upright with its long side vertical, 0.729 m across and 0.048 deep, at the usual 1.10 m distance. Keep other hand parts within 0.74 wide × 0.10 deep.

## Build and park

Use the long hold on Workbench 2, then Workbench 1 for the other band. Keep the pinned assembly supported there with both stands occupied until the engine can take it. Leave benches 3 and 4 free. Start after previous work has left both spans. With band axes P, Q, A, the station-relative world coordinates at zero tilt are (Q + 0.39, A − 0.19, P). For a definition in exactly those axes set `bench_span` true, `station_hold.turns` false, rotation degrees [0, 0, −90] and position [0.39, 0, −0.19] before the bench’s own rotation. This allows rolling for access. The roll envelope reaches 0.751 m of 0.800, stays 0.099 above the tabletop and extends at most 0.861 m along either end of a 1.30 m half-bench. Bounds include the open and shut designs and a full circle around the handle pivot.

## Checks and remaining work

From (6.125, −19.58) all fronts are within 2.35 m of the standing eye. Walk out, turn east past the trolley at home, go between the foot cradle controls and Workbench 3, then turn east around Workbench 2 while advancing. Walks to the bench fronts are 39.30 and 41.90 m one way. The narrowest computed gap is 81 mm by Workbench 3. These are feasible paths under the floor-box model, with the 0.52 m player, carried box and both parked spans. No new crane trip, floor island or wall opening.

Integration should check imported collision shapes, withdrawal through both shelf rails, first and last copies, shared bank totals and cues, both occupied spans, rolling with the handle moving and the actual pin insertion. Verify supported parking on reload and exclusion of other work on occupied stands. Test the carry with real input and the trolley home. The long walk makes grouping pickups important. Recheck crane travel and the handoff to each engine when those mounts exist. No runtime, visual or player verdict.
