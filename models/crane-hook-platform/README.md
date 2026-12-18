# Crane hook platform

Rebuild the [Blender assembly](crane-hook-platform.blend) and [Godot asset](../../game/workshop/assets/crane-hook-platform.glb) from the repository root with Blender 5.2.

```sh
blender -b --factory-startup --python-exit-code 1 --python models/crane-hook-platform/build.py
./play.command --headless --editor --import --quit
```

Tune `SIDE` (±1), `PLATFORM_OFFSET` (provisional 2.8 m centre to centre), `PLATFORM_DROP`, `DECK` and `RAIL_HEIGHT` in [build.py](build.py). All coordinates below are metres from the cable seat, +Y up, −Z forward.

| Node | Origin (X, Y, Z) |
| --- | --- |
| `HookBlock`, `Hanger`, `Collision` | (0, 0, 0) |
| `HookBlock/FloorSpot` | (0, −0.6, 0) at the lens, aimed along local −Y |
| `Platform` and its `Floor` and `Rails` | (2.8, −1.2, 0) at the grating surface |
| `Platform/Gate` | (3.5, −1.2, −0.7) at the forward hinge. Rotate +90° around Y to open outwards |
| `Platform/ControlPost` | (2.24, −1.2, 0.23) at the foot |
| `ControlPost/Operate`, `ControlPost/UpperGantry` | (2.395, −0.3, 0.135) and (2.358, −0.3, 0.365) at the cap faces |
| `LandingLamp`, `LandingLamp/Lens` | (−0.6, 0, 0) at the base and (−0.6, 0.1125, 0) at the lens centre |

Place the standalone `LandingLamp` by its base at each receiver. Override the material on each `Lens` instance to tint it independently of the floor spot.

## Collision

Each empty under `Collision` gives the box centre in `position` and full XYZ dimensions in `scale`. Use those dimensions once on a unit-scale shape. The gate helper describes the closed position and stays separate from the swinging mesh.

| Empty | Centre (X, Y, Z) | Size (X × Y × Z) |
| --- | --- | --- |
| `Collision_HookBlock` | (0, −0.3, 0) | 0.64 × 0.64 × 0.64 |
| `Collision_Floor` | (2.8, −1.25, 0) | 1.5 × 0.10 × 1.5 |
| `Collision_Rail_Inboard` | (2.1, −0.64, 0) | 0.12 × 1.12 × 1.52 |
| `Collision_Rail_Front`, `Collision_Rail_Back` | (2.8, −0.64, −0.7) and (2.8, −0.64, 0.7) | 1.52 × 1.12 × 0.12 |
| `Collision_Gate` | (3.5, −0.64, 0) | 0.12 × 1.12 × 1.40 |
