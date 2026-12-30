# WM5 · Engine stands

Part 1 in `9aaed7af`. Assets in `models/rigs/engine-stands/output/`. Metres, Y up. No registration.
Parent axle_block.glb and service bed together. Shift service centre east 140 mm from WB3 for the 900 mm passage. Cart stays at (−.65,0,18.50).

| Node | Hall x,y,z when raised | Direction and seat |
|---|---|---|
| Bed origin | 1.60,0,18.50 | P→X, Q→Z, A→−Y |
| AxleBlock | −.165,0,20.84 | Local (−1.765,0,2.34) from bed origin |
| Shoulder0 | −1.20,.580,20.84 | Tongue down .030, key south (+Z) |
| Shoulder1 | −.51,.580,20.84 | Same |
| Shoulder2 | .18,.580,20.84 | Same |
| Shoulder3 | .87,.580,20.84 | Same |

For side s = sign(P), add (sQ,.870−sP,A) to the shoulder. BP-203 actually spans .424 with lip, nut top .955.
`models/boosters/output/boosters_thrust_hardware.glb` uses local +Y from low A. At P,Q = 0,.34 seat OR-038 at A .1775 and R-80 at .1657. Swap R-80__squeezed to R-80 in the groove.
`axle-block.jpg` shows four bare axles and finished beside bare at eye 1.63. The key pointer is subtler than the neighbour's yellow handles.
`check.py` checks layout neighbours, all four registered stacks, shoulder and tongue levels, straight extraction and socket space. Hand reach and torque remain untested.

First handoff 1b4516c54. Further seals 2c4af1c55, measured fits f46b30a8d. Bed and cart e975dc06f, heads 332542966, pit and final travel checks 8b7dd9877.
See the [brief](../../../../models/rigs/engine-stands/brief.md) for floor openings and commands. Apply local strokes to the exported empty rests.

| GLB or nodes | Origin | Stroke or seat in metres |
|---|---|---|
| bed_pit | Bed origin | Cover0 −Z 2.72, Cover1 +Z .73, then Platen rises from −2.82 to 0 |
| service_bed, axle_block | Both on Platen at zero | Sink empty as one before shutting covers |
| engine_cart | −.65,0,18.50 | Ø.110 pads (±.50,.45,−.27 or .17), relieved for BP-201 pockets |
| Caster, Wheel0–3, Brake, Foot | Embedded swivel, axle, pedal and foot pivots | Y swivel, X roll radius .065, brake X +16°, feet −Y .038 |
| Draw0–1, Collet | ±.58,.423,−.06 | +Y .027 to .020 engagement then expand each jaw .0002598 along own X |
| tower_a, tower_b | Cart origin from t12 | Bearing A 135°, B 315°. X outward on each bearing |
| Hub, Stage, Roll, Jack | r .816 and .844, axis Y 2.501 | Hub −X .176 with Stage −X .096, roll X 90° to 0°, jack +Y .024. Reverse after transfer |
| Guide, Slide, Ram, Latch, Sole | Bearings ±22.5°, guide at load axis | Slide and child Ram each −X .087, then latch −Z .013. Same on bed |
| Contact, Repeat | One per shoe and panel repeater | Swap lamp material. Require four pressures before release |
| Panel | .3875,0,−.58, north | Rise0/1 −Z .004, GrabHandle +X .088, TBar +Y .174, Sector Z +45° to −45°, Wheel about Z |
| Engine seats | Local (P,h−A,Q) | h .80 bed, .64 cart. Stop .030 high then seat at 2.72 or 2.56 under BP-157 |
| lift_bridge | One head at same origin | Magnet lands Y .900. Slew head about Y |
| plate_head, Chuck0–5 | Centre A .180 flange or −.357 base | +X .012 on each radial guide into the common Ø.540 bore |
| axle_head | .158 above shoulder | Grip0/1 inward .1295, Quill0/1 inward .065. Lift .70 clear |
| Trunnion0/1 | Head centre | Turn both about head X +90°, slew −90° × s, seat at cart (s×.712,.64,0), open, lift |
| transfer_head | A −1.620 | Upper local Z −110° to 0°, Lower +120° to 0°. Inverted BP-161 only |

The plate chuck cannot turn an axle beside the air way. The chamber hoop would be trapped under loaded forks. Leave the turning collar at the bench.
OR-552__flange at A .168, OR-552 at −.354 on axis. OR-028 at (0,.34) at A .1035 and −.368. OR-066 at (0,.18), A −.459.
**Red** in check.py seals. OR-080 at (.18,.18,−.9013) enters BP-130 and BP-185 by 1.3 mm each. Both meet flat at A −.900. No mating edits or tolerance changes.
All equipment cases passed. check.py samples covers, rams, loaded and empty cart, slides, contact lands, both pickups, grips, turn and release. Other seal vertex samples clear.
engine_cart.py passed the revised WB3 approach, .930 passage, .223 crossing margin, tool envelopes and 370 fault refusals.
engine-stands.jpg shows the docked pair empty and loaded. Shoes are small in this wide view. lifting-frame.jpg shows flange, axle, base and open transfer rig at the forks.
Unproven in play are floor cuts, continuous motion, load retention, hand access, controls, save and recovery. No strength or friction rating.

## Next steps and questions

1. Parts owner to resolve OR-080 before t13. Which port should provide the seal recess?
2. Builder to register assets, cut the floor, interlock covers, fit the ride head and wire the local strokes.
3. Verify both engine orders and recovery in game. Confirm chuck retention before assigning ratings.
