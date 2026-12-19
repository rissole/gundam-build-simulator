# Orientation room

Rebuild the [Blender assembly](orientation-room.blend), five GLBs, [lighting data](../../game/workshop/assets/orientation-lights.json) and [cog sources](../../game/workshop/assets/orientation-cog-sources.json) from the repository root with Blender 5.2. Keep reproducible edits in [build.py](build.py). Each collection exports as one GLB.

```sh
blender -b --factory-startup --python-exit-code 1 --python models/orientation-room/build.py
blender -b --factory-startup --python-exit-code 1 --python models/orientation-room/verify.py
```

[verify.py](verify.py) imports each GLB in a fresh Blender scene, prints the world origins, bounds and triangle counts, and checks placement, clearances and cog interfaces. It reads the gear ring's radial partial-tube teeth the way `leg_source_geometry.gd` builds them. Both commands run without Godot. Game loading, control behavior and player review are separate checks.

## FAB-1 wreck

Append `-- --wreck-only` to the Blender build command to refresh the assembly and export only [the wreck](../../game/workshop/assets/orientation-wreck.glb) and [its data](../../game/workshop/assets/orientation-wreck.json). The ten solids keep their [placement study](../../design/game/orientation-room/intro/placement-study.md) boxes. Panel C includes the loose wheel. The two extra meshes have no collision. The game makes only the largest box, Torso, solid; the other nine pieces are walk-through scatter. `Impact` covers the floor damage and scatter. `TreadScars` sits on the last five treads. Verification runs the placement study in memory and checks both detail meshes on reimport.

The game can use the proposed `effects` in world X,Y,Z metres. Treat `rate_hz` as a mean frequency, with irregular gaps between eye pulses and spark bursts. Each spark burst emits three particles. Smoke uses a particle rate. Only the head has the `WreckEye` material. The GLB has no emission.

For the paired Cycles previews, run the render command below with `-- wreck-before /path/to/baseline-glbs` or `-- wreck-after`. ImageMagick stacks the landing above the stair foot. Both use the recorded positions from shots 24 and 25 with tighter vertical fields of view of 32° and 54°, simplified hangar surfaces and fixed area lighting.

## Placement and lighting handoff

[Placement changes](placement-changes.json) gives the two new centres in metres. Keep the start on the door axis at X −34.65, Z 3.20, facing +X (yaw −90°). The lectern faces the player and leaves the straight approach open. Move its existing 0.50 × 0.94 × 0.50 collision box with it. The rack moves 3.60 m east so the drawer spans X −23.20…−22.40 and the shelf −22.40…−21.60. Both still face north at Z 5.90. Keep the bench, stands, lock and door in place.

The leaf has a single chamfered plate with diagonal braces on each face. The portal pairs a vent with the lock and uses fixed white lights above both. Blue-green floor lines lead into the work area. Ducts, exposed pipes and service hatches share the wall edges. The game owns the amber cue.

[Lighting data](../../game/workshop/assets/orientation-lights.json) lists **additions**. Keep the three existing annex omnis. Parent the booklet and portal spots and the work omni to the annex. Parent the six other spots to the balcony so the groups follow room visibility. The spots use world directions, half-angles in degrees and squared falloff (`spot_attenuation = 2.0`, as in `hangar_dressing.gd`). Use the existing omni falloff for the work light. All shadows are off. The rail strips are emissive geometry only.

The balcony lights cover the deck, the robot manual, both flights, the turn and the area below the landing. The anti-slip nosings are pale paint. [verify.py](verify.py) checks the budgets, lens positions, fixture heights, coverage at three points per tread, book reach and lift pocket on reimport. Coverage checks are geometric. The spatial study was run with the proposed centres, the six fixture envelopes and the four current west wall sections combined before the study cuts its own opening. All 11 rail rays and 31 crane sweeps passed. The study source still describes the original placements.

## Blender previews

Run `blender -b --factory-startup --python-exit-code 1 --python models/orientation-room/render.py` for the current views. Append `-- old-spawn /path/to/original-glbs` for the baseline using the pre-polish exports. Files go to `game/workshop/verification/orientation-polish/` (ignored by Git).

The two spawn views use the same level camera and simulated game cue. All views use 1280 × 720, 75° vertical field of view and eyes 1.63 m above the walking surface. The views use the exported geometry and fabrication bench with simplified storage, stand pads and surrounding hangar surfaces. Eevee approximates the light response. Check the final exposure and light selection in the game after integration.

## Source pose

Use identity transforms on all five assets. Coordinates below are world metres in workshop order (X east, Y up, Z south). Blender stores (X, −Z, Y). Each named node is a root with unit scale. The game owns collision, the stair ramps, bench, stands and storage. See the [spatial study](../../design/game/orientation-room/spatial-study.md) and [picked concepts](../../design/game/orientation-room/concepts/README.md).

| Asset | Node | World origin (X, Y, Z) |
| --- | --- | --- |
| [Annex](../../game/workshop/assets/orientation-annex.glb) | `Shell`, `Lights`, `Services`, `Portal` | (0, 0, 0) |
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
| [Props](../../game/workshop/assets/orientation-props.glb) | `Lectern`, `OrientationManual` | (−31.96, 5.04, 2.29) and (−31.96, 6.042351, 2.29) |
| | `RobotManualTable`, `RobotManual` | (−13.52, 5.04, 5.20) and (−13.52, 5.94, 5.20) |
| [Balcony](../../game/workshop/assets/orientation-balcony.glb) | `Deck`, `Rails`, `Brackets`, `Flight1`, `Landing`, `Flight2`, `Posts`, `StairLights` | (0, 0, 0) |

The lectern rest slopes down 18° toward −X. Its high edge reaches Y 6.14. The two manuals have their resting orientation baked into their meshes. Hide each whole book on pickup. The robot book includes the tabs and cover stamp in its 0.35 × 0.12 × 0.45 m bounds.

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
