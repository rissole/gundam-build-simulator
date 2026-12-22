# Gantry control station

The LOWER GANTRY (8.4 m) and UPPER GANTRY (20.6 m) stations beside the left lift: a mushroom push button in a guarded collar, a pilot lamp ring, and a mimic display that shows the gantry front in plan view. Asked for by the user on 2026-12-23 ([rig redesign decision C2](../../design/game/rig-redesign/README.md#decisions-2026-12-23)). The game uses [gantry-button.glb](../../game/workshop/assets/gantry-button.glb), placed and driven by [workshop_access.gd](../../game/workshop/scripts/workshop_access.gd).

## Rebuild

Run from the repository root with Blender 5.2. This rewrites the [Blender file](gantry-button.blend) and the GLB.

```sh
blender -b --factory-startup --python-exit-code 1 --python models/gantry-button/build.py
./play.command --headless --editor --import --quit
python3 game/workshop/tools/run_regressions.py --only gantry_fronts_test gantry_layout_test rope_access_test
```

## Frame and nodes

Workshop metres, +Y up, +Z toward the apron. The origin is on the deck, in the guard rail's apron-side face; the rail's centre is at (0, 1.06, −0.04). The station stands on the rail top on two saddle clamps, each held by a U-bolt under the rail, so nothing reaches the apron walkway: the mushroom's crown is 0.124 m in front of the rail face (the walkway starts 0.13 m out).

| Node | Origin | The game |
| --- | --- | --- |
| `Station` | origin | Fixed: saddles, U-bolts, base plate, enclosure, bezel, name plate (text is a Label3D), collar, swivel boss |
| `Button` | (0, 1.29, 0) | The mushroom; a press moves it 12 mm along −Z and back (`PRESS_TRAVEL`) |
| `Lamp` | (0, 1.29, 0) | Ring in the collar top; material swapped green, red or dark |
| `Display` | (0, 1.44, −0.04), turned 25° toward the lift and tipped up 12° | Fixed head on the swivel boss |
| `Display/Housing` | Display | Housing, bezel frame, graphite face and rain hood |
| `Display/LeafLeft`, `Display/LeafRight` | (∓0.105, 0.045, 0) in the display | Rotate about local Z: 0 is across (closed), ±90° is raised (open) |

Palette from [language.md](../../design/game/rig-redesign/language.md) B1: slate enclosure, deep-slate mounts, black mushroom, yellow leaves (they move), green or red lamp. 2,792 triangles.

## Display options considered

Rendered 2026-12-23 against the same body: the mimic leaves (built), a needle gauge sweeping 90°, and a drum flag window (bar across, hazard stripes in transit, two bars up). The mimic was chosen: it draws what the front does, so it needs no words and no colour code, shows how far the leaves have gone, and leaves the lamp for ready or refused only.
