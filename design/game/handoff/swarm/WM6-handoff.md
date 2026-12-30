# WM6 · Engine stock and cart pit

Pit 4492f1fec, plate rack 95806d9e3, hand rack and sheet 78314591a, final low rests and flight checks 66dbba0dc.
[Eye-height sheet](../../../../models/rigs/engine-racks/output/racks.jpg) · [Rebuild and checks](../../../../models/rigs/engine-racks/brief.md).
Rows show full and half-picked plates, full and half-picked hand stock, then lids shut, part open and cart up.
The yellow swings read clearly. Compared with WM5 the lower plates overlap more and the hand pads are hard to see at full-row distance.

## Layout rows for BPI5

Files in game/workshop/assets/rig-kit. Metres, Y up. Hall boxes give centre then full size. Both racks start in assembly_stores.

| GLB and node | Hall origin and yaw | Solid or approach |
|---|---|---|
| engine_plate_rack.glb · PlateRack | (−3.60,0,33.65) +90° | (−3.60,.25,33.65) × (1.20,.50,1.70), against A east end |
| engine_hand_rack.glb · HandRack | (−13.40,0,31.33) +90° | (−13.40,.86,31.33) × (.68,1.72,4.98), its back against the west wall (moved: it hid chest rack A's loads), its end tied to the wall column at z 28.30 |
| engine_cart_pit.glb · Well | (−.65,0,18.50) 0° | Below floor only, lined envelope 1.48 × 3.59 × 1.48 down from floor |
| Cover0 / Cover1 | Local (0,−.022,∓.354) box centres, node origins zero | Each 1.406 × .044 × .700, translate −Z / +Z .720 into pockets |
| Platen | Node (0,−1.50,0), box centre .040 below node | 1.40 × .080 × 1.40, rise 1.50 with empty WM5 engine_cart at local zero |
| Fresh boot before / after | 67 / 67 raw, 2 / 2 chest lift | 65 / 65 excluding inserts, 10 / 10 identical narrow gaps |

Use rack boxes for walking only. Ignore them on stock aim and allow intentional docking. Give each item its own target.
Headless scratch boot used layout_limits.gd with two trial static bodies. Both zone audits kept the six known exceptions.
The west aisle is 1.41 wide between the hand rack and chest rack A. The plate rack leaves 1.30 to head stock.
The original BP pick strip is occupied. Head top rider underside at .55 sets the plate height limit. No accepted equipment moves.

## Seats and motion

Apply yaw to registered (P,−A,Q), add the listed rack-local translation, then apply the rack pose. Suffixes follow booster-rest.json.

| Item | Translation and local yaw | Pick |
|---|---|---|
| BP-201__001 / BP-212__001 | (0,.646,0) / (0,.002,0), 0° | Tiers 0 / 1, chuck Y .466 / .359 |
| BP-201__002 / BP-212__002 | (0,.410,0) / (0,−.234,0), 0° | Tiers 2 / 3, chuck Y .230 / .123 |
| Rest00–03, 10–13, 20–23 | Exported pivots, first digit tier | After lift, yaw +90°, −90°, −90°, +90° in last-digit order. Rest30–33 fixed |
| BP-208__001 / 002 | (−1.715,1.315 or .625,−.260), 0° | Upper / lower |
| BP-209__001 / 002 | (−.315,1.315 or .625,.425), 0° | Upper / lower |
| BP-231__001 / 003 | (.900,.7895 or .0995,−.185), −30° | Upper / lower |
| BP-231__002 / 004 | (1.920,.7895 or .0995,−.185), +150° | Upper / lower |
| Hand approach | Local eye (bay X,1.63,1.28), facing west in hall | Lift .025 then draw .62 along local +Z |
| Crane approach | Directly above, plate_head and lift_bridge at chuck, deck 2.35 north | Beam Y chuck +.900, hook +.730 above beam, deck −.470 below beam |
| Flight | Raise chuck to 10, turn load to hall yaw 0°, north to Z 18.50 then east to X −.65 | Lower chuck to .460 flange or .997 base. Beam range .505–21.8 with that deck |

Only expose the top plate. Expand Chuck0–5 locally .012 as in WM5. Clear the posts before travel. East first would cross the left lift.
The base spans .076 with details. The barrel spans .9274 across the turned rim. The seats follow registered meshes.
Cut 1.42 square for the 1.40 chassis. Reserve lid pockets to local Z ±1.424. Use a flush walk collider when shut or raised.
Block entry before opening. Refuse motion with anyone or loose stock over the opening or in its sweep. Open both lids fully before rising.
Monitor clearance throughout, hold on obstruction, and lower only the empty cart without towers before closing. Never lift the player.
Blender passed seat, aim, pull, swing, chuck and pit samples. Godot preserved all 54 surfaces across 22 mesh nodes through the kit.
Unproven are continuous clearance, strength, live controls, actual carry reach, floor cutting, save recovery and player handling.

## Next steps and questions

1. BPI5 to register the rows and stock, cut the pit and wire the guarded strokes, grip order and route.
2. Repeat counts with live collision, test interrupted travel and both build orders, then check lower-tier reach in play.
3. Does the floor builder need a separate pocket mask to hide the retracted flush lids? Default to clipping them at the cut.
