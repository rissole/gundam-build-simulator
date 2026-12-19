# Orientation room

Rebuild the [Blender assembly](orientation-room.blend), five GLBs and [cog sources](../../game/workshop/assets/orientation-cog-sources.json) from the repository root with Blender 5.2. Keep reproducible edits in [build.py](build.py). Each collection exports as one GLB.

```sh
blender -b --factory-startup --python-exit-code 1 --python models/orientation-room/build.py
blender -b --factory-startup --python-exit-code 1 --python models/orientation-room/verify.py
```

[verify.py](verify.py) imports each GLB in a fresh Blender scene, prints the world origins, bounds and triangle counts, and checks placement, clearances and cog interfaces. It reads the gear ring's radial partial-tube teeth the way `leg_source_geometry.gd` builds them. Both commands run without Godot. Game loading, control behavior and player review are separate checks.

## Source pose

Use identity transforms on all five assets. Coordinates below are world metres in workshop order (X east, Y up, Z south). Blender stores (X, −Z, Y). Each named node is a root with unit scale. The game owns collision, the stair ramps, bench, stands and storage. See the [spatial study](../../design/game/orientation-room/spatial-study.md) and [picked concepts](../../design/game/orientation-room/concepts/README.md).

| Asset | Node | World origin (X, Y, Z) |
| --- | --- | --- |
| [Annex](../../game/workshop/assets/orientation-annex.glb) | `Shell`, `Lights` | (0, 0, 0) |
| | `FlickerStrip` | (−28.45, 9.369, 3.20) |
| | `Numeral` | (−31.15, 7.14, 6.197) |
| [Door](../../game/workshop/assets/orientation-door.glb) | `Frame` | (0, 0, 0) |
| | `Leaf` | (−14, 6.79, 3.20), closed centre |
| | `Lamp` | (−14, 8.73, 3.20), between the two faces |
| [Lock](../../game/workshop/assets/orientation-lock.glb) | `Housing` | (−14.315, 6.34, 5.425) |
| | `Glass` | (−14.477, 6.52, 5.80), port centre |
| | `Rack` | (−14.438, 6.52, 4.916), pitch line |
| | `Idler1`, `Idler2` | (−14.438, 6.52, 5.098) and (−14.438, 6.52, 5.462) |
| | `Shaft`, `CogSeat` | (−14.434, 6.52, 5.80), rear flange plane |
| | `Pin`, `PinAxis` | (−14.64, 6.14, 5.10), outer tip |
| | `Lever`, `LeverPivot` | (−14.50, 5.92, 5.65), hinge centre |
| [Props](../../game/workshop/assets/orientation-props.glb) | `Lectern`, `OrientationManual` | (−31.80, 5.04, 1.85) and (−31.80, 6.042351, 1.85) |
| | `RobotManualTable`, `RobotManual` | (−13.52, 5.04, 5.20) and (−13.52, 5.94, 5.20) |
| [Balcony](../../game/workshop/assets/orientation-balcony.glb) | `Deck`, `Rails`, `Brackets`, `Flight1`, `Landing`, `Flight2`, `Posts` | (0, 0, 0) |

The lectern rest slopes 18° toward +Z. Its high edge reaches Y 6.14. The two manuals have their resting orientation baked into their meshes. Hide each whole book on pickup. The robot book includes the tabs and cover stamp in its 0.35 × 0.12 × 0.45 m bounds.

## Moving parts

- Override the single material on `Lamp` to change both lenses together. `FlickerStrip` has its own material, separate from the nine steady strips.
- Move `Leaf` up 3.50 m to centre Y 10.29, top Y 12.04. Keep the full 0.16 m leaf thickness clear in the wall pocket.
- `CogSeat`, `PinAxis` and `LeverPivot` are empties. Local +X points west into the annex on the seat, shaft, idlers, pin and pin axis. Move `Pin` 0.06 m along local −X (world +X). Rotate `Lever` +70° about local Z. Its grip centre starts at (−14.78, 5.88, 5.65).
- For downward rack travel **d** metres, translate `Rack` by (0, −d, 0). Rotate `Idler1` by d/0.182 radians, `Idler2` by −d/0.182 and the shaft and seated cog together by d/0.156, each around its own local X from the exported pose. One pitch of travel is 0.0816814 m. This keeps the rack behind the bezel over a full door stroke. Reverse on closing.

## Drive cog

The JSON root is the source ID map, ready to merge into `sources`. The assembled frame matches `CogSeat`. +X runs from the back of the flange toward the cell. Geometry uses metres and the X-axis tube cross section in [LegSourceGeometry](../../game/workshop/scripts/leg_source_geometry.gd) runs along −Y and +Z.

| Source | Fit |
| --- | --- |
| `OR-100__001` | Keyed hub. The 14 mm flange backs onto X 0. The shaft reaches X 146 mm in the 148 mm socket. |
| `OR-110__001` | Slide over the upper key from +X to X 14 mm. The 12-tooth ring drives the adjacent 14-tooth Idler2, then the 14-tooth Idler1 at the rack. All three use 26 mm module. |
| `H-12030__OR1`, `H-12030__OR2` | Interchangeable M12 × 30 bolts from the back at Y ±96 mm, Z 0. The poses use the centred `H-12030__001` mesh from [foot-fa01.glb](../../game/workshop/assets/foot-fa01.glb) with its shank along local −Y. A +90° Z turn puts the shank along +X. The heads bear at X 0 and the threads enter the ring 16 mm. The primitive fallback has the same seat and bounds. |
| `OR-120__001` | Fit from +X into the front bore at X 150–192 mm. Apply cyan emission to this source in game. |

Each tooth is one X-axis tube sector from 135 to 173 mm radius. The 12.5124° span preserves a 34 mm chord at the 156 mm pitch radius. The rotation check samples the radial teeth against the exported idlers at 0.1° intervals over a quarter turn.

The assembled bounds are X −12…192 mm and Y,Z ±173 mm. Use (90, 0, 0) mm for the bounds centre. The stand radius is 188.56 mm including the tooth tips and both screw heads. The lock has a 380 mm clear glass port. The gear profiles are simplified for the workshop.
