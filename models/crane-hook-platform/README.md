# Crane hook platform

Rebuild the [Blender assembly](crane-hook-platform.blend) and [Godot asset](../../game/workshop/assets/crane-hook-platform.glb) from the repository root with Blender 5.2.

```sh
blender -b --factory-startup --python-exit-code 1 --python models/crane-hook-platform/build.py
./play.command --headless --editor --import --quit
```

## Source pose

[build.py](build.py) authors the platform on +X. The game rotates the whole asset to the selected side. Coordinates below are metres from the cable seat, +Y up, −Z forward. The source deck centre (2.8, −1.2, 0) must match `MODEL_PLATFORM` in [crane_ride.gd](../../game/workshop/scripts/crane_ride.gd) so the collision boxes follow the deck.

| Node | Origin (X, Y, Z) |
| --- | --- |
| `HookBlock`, `Hanger`, `Collision` | (0, 0, 0) |
| `HookBlock/FloorSpot` | (0, −0.6, 0) at the lens, aimed along local −Y |
| `Platform` and its `Floor` and `Rails` | (2.8, −1.2, 0) at the grating surface |
| `Platform/ControlPanel` | (2.66, −0.2, −0.54): the panel face's centre, inside the forward half of the −Z rail (the right hand of a rider facing the load), tilted 35° up to the rider |
| `ControlPanel/Operate`, `ControlPanel/UpperGantry` | 0.14 m toward the load and 0.16 m away from it on the panel's face: the red button and the steel switch with two raised gantry leaves |
| `ControlPanel/MagnetBox`, `ControlPanel/Magnets` | In a box of its own, 0.41 m toward the load: the blue switch with a raised horseshoe |
| `Platform/ControlStruts` | Brackets from the middle rail to the panel and the magnet box |
| `LandingLamp`, `LandingLamp/Lens` | (−0.6, 0, 0) at the base and (−0.6, 0.1125, 0) at the lens centre |

Place the standalone `LandingLamp` by its base at each receiver. Override the material on each `Lens` instance to tint it independently of the floor spot.

## Route pose

The cable seat sits 0.73 m above the spreader centre. Each [ride route](../../game/workshop/assets/workshop-layout.json) sets `side`, horizontal `offset` and `deck_y` relative to the spreader. The platform moves to local (offset, deck_y − 0.73, 0). Keep the hanger root at unit scale.

| Member | Placement and stretch in Godot |
| --- | --- |
| `Hanger/Arm` | Unit length along +X starting at (0.19, −0.24, 0). Set X scale to reach the header centre. |
| `Hanger/Header` | Fixed width. Move its centre to X = offset − 0.79 so the inner faces of the drops touch the deck edge. |
| `Header/FrontDrop`, `Header/BackDrop` | Unit length along −Y at Z = ±0.72. Set Y scale from the header centre to the underside of the grating frame. |

The hip uses +Z, offset 3.30 and deck_y −1.72. The rider looks under the spreader from 0.07 m below its centre. The wider offset and slim inboard rails at 0.24 and 1.07 m leave sightlines to the lifting points and the two lamps. The lamp bases sit on the arms at (12.35 / 13.65, 10.95, 27.05). At the 13.60 m carry height the deck frame clears the open jaw links by 0.16 m. After seating, raise the empty hook until the deck clears the installed hip before flying back across it.

## Collision

Each empty under `Collision` gives the box centre in `position` and full XYZ dimensions in `scale`. Use those dimensions once on a unit-scale shape. The outboard side has no rail or gate: the rider walks off there. The control panel sits within the front rail's reach and has no box.

| Empty | Centre (X, Y, Z) | Size (X × Y × Z) |
| --- | --- | --- |
| `Collision_HookBlock` | (0, −0.3, 0) | 0.64 × 0.64 × 0.64 |
| `Collision_Floor` | (2.8, −1.25, 0) | 1.5 × 0.10 × 1.5 |
| `Collision_Rail_Inboard` | (2.1, −0.64, 0) | 0.12 × 1.12 × 1.52 |
| `Collision_Rail_Front`, `Collision_Rail_Back` | (2.8, −0.64, −0.7) and (2.8, −0.64, 0.7) | 1.52 × 1.12 × 0.12 |
