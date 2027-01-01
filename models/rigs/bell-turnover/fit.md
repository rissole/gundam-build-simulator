# Bell turnover fit

Measurements are in Blender XYZ metres from the common pivot unless marked. The GLB uses X, Z, −Y. Neutral is neck up. Start with 180° of roll at pickup.

48 exported nodes, 37 meshes, 42036 triangles. Worst world matrix element difference from Blender 1.77e-07. No external resources.

Neutral rig bounds (-1.31900, -1.98000, -0.85000) to (1.31900, 1.44400, 1.76986).

Four bare 100 mm pads have their top at 1.600 m. Collar radius 879.655 to 940.000 mm including the 96 flats and four open cartridges. Height −850 to −790 mm. Conservative vertical extraction reserve 20.26 mm using the receiver's inclined bound rounded up to 859.4 mm.

Each jaw passed 61 positions from open to locked. Sliding noses 880 → 825 mm. Blade width 32 mm. Entry clearance 4 mm per lip. Spread ±4 mm to zero gap at the eight 848–851 mm strips. Minimum moving clearance inside the 940 mm limit 6.73 mm, guide engagement 23.50 mm and key gap 0.25 mm. Reverse the same paths after unloading.

Radial maxima from the common pivot are 1.26598 m through roll and 1.33336 m through rake, leaving 6.64 mm to the 1.34 m sphere. The roll clears the hoop by at least 9.03 mm. Roll stub radial running clearance 1.74 mm. The hanging forks and bridge are outside this rotating assembly.

Checked 128 bearing positions across full travel. Rake journal radial clearance 2.84 mm. Only the stock slew ring seat touches the bridge within radius 111 mm at heights 1.496–1.520 m. The test excludes internal hydraulic piston and pinion engagement.

Rider hub (-0.55000, -1.88000, 1.45000). Three pins at 16.0°, 46.0°, 76.0° have a 300 mm radius and 100 mm projection. All descend throughout 91.10548° of geared travel. At 20°/s load speed a 34° haul takes 1.7 s and moves a hand 89.01 mm. All 279 eye rays clear the bridge, hub and sector.

The shared crane deck needs a separate fit check. BP7layout reports that `Collision_Rail_Inboard` spans workshop X ±0.76, Y 0.60–1.72 and Z 1.84–1.96 at the specified rider offset. It overlaps the hub and the hand plane at Z 1.948. Resolve the local rail and collision shape before connecting the control in play.

Rig-only rays from the eye at (0, −2.30, 2.23) reach the near pickup throat, all four pilot lenses and both near magnet points through the fork.

Home bounds (-1.31900, -1.98000, -0.10800) to (1.31900, 1.44400, 1.76986).

Right at (-100.99120, -6.53847, -2.21096)°. Open inner assembly (-0.98863, -1.08304, -0.95653) to (0.92179, 1.08304, 0.22234). Sampled loaded sweep of rig Rake and descendants (-1.33335, -1.33334, -1.26149) to (1.33335, 1.33334, 1.26150).

Left at (101.14904, 6.56909, -2.19294)°. Open inner assembly (-0.89081, -1.12911, -0.95686) to (0.98863, 1.12911, 0.22287). Sampled loaded sweep of rig Rake and descendants (-1.33336, -1.33334, -1.26149) to (1.33336, 1.33334, 1.26150).

Run `python3 -B design/game/rig-redesign/bell.py` separately for the receiver. This test uses its cleared throat and withdrawal envelope. It excludes floor equipment, crane travel, play and rendered inspection.

Rebuild in the repository root with `blender -b --factory-startup --python-exit-code 1 -P models/rigs/bell-turnover/build.py -P models/rigs/bell-turnover/fit.py`. Source and export are `bell-turnover.blend` and `bell-turnover.glb`. See `manifest.json` for every node and motion. The builder imports `../../rig-kit/build.py` and the fit script reads GLB data via `../../tools/glb_audit.py`.
