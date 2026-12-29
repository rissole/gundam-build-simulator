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
`models/boosters/output/boosters_thrust_hardware.glb` uses local +Y from low A. At P,Q = 0,.34 seat OR-038 at A .1775 and R-80 at .1655. Swap R-80__squeezed to R-80 in the groove.
`axle-block.jpg` shows four bare axles and finished beside bare at eye 1.63. The key pointer is subtler than the neighbour's yellow handles.
`check.py` checks layout neighbours, all four registered stacks, shoulder and tongue levels, straight extraction and socket space. Hand reach and torque remain untested.
