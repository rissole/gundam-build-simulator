# Mobile work platform

[Open the Blender assembly](mobile-platform.blend) at the 2.4 m upper stop. The [approved concepts](../../design/game/mobile-platform/README.md) show the lowered and raised cart. The game uses [mobile-platform.glb](../../game/workshop/assets/mobile-platform.glb).

## Rebuild

Run from the repository root with Blender 5.2. This rewrites both the Blender file and the GLB. Keep reproducible edits in [build.py](build.py) and save any manual experiments separately.

```sh
blender -b --factory-startup --python-exit-code 1 --python models/mobile-platform/build.py
python3 game/workshop/tools/run_regressions.py --only mobile_platform_test workshop_surfaces_test
```

Godot extracts the packed tread tile as `mobile-platform_Tread.png`. Keep the texture and import settings alongside the GLB.

## Moving parts

[The controller](../../game/workshop/scripts/mobile_work_platform.gd) attaches the children of `Basket` to the moving deck. It targets the red `Operate` cap directly and hides `RearGate` when the stopped, lowered cart is open for boarding. The ground call button stays on the chassis.

The four wheels share one mesh and roll around their local X axes. Wheel names encode the side and end signs. Arm names encode the side, tier and slope direction. Each arm rotates about its centre and carries its own joint hardware. Keep object names, local origins and the full-height export pose intact. The cart test checks the imported pivots against the game at the upper stop.
