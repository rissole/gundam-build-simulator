# Bell turnover fit

Measurements are in Blender XYZ metres from the common pivot unless marked. The GLB uses X, Z, −Y. Neutral is neck up. Start with 180° of roll at pickup.

48 exported nodes, 37 meshes, 42716 triangles. Worst world matrix element difference from Blender 1.77e-07. No external resources.

Neutral rig bounds (-1.31900, -1.81000, -0.85000) to (1.31900, 1.42100, 2.36986).

Four bare 100 mm pads have their top at 1.600 m. Collar radius 879.655 to 940.000 mm including the 96 flats and four open cartridges. Height −850 to −790 mm. Conservative vertical extraction reserve 20.26 mm using the receiver's inclined bound rounded up to 859.4 mm.

Each jaw passed 61 positions from open to locked. Sliding noses 880 → 825 mm. Blade width 32 mm. Entry clearance 4 mm per lip. Spread ±4 mm to zero gap at the eight 848–851 mm strips. Minimum moving clearance inside the 940 mm limit 6.73 mm, guide engagement 23.50 mm and key gap 0.25 mm. Reverse the same paths after unloading.

Radial maxima from the common pivot are 1.26560 m through roll and 1.33336 m through rake, leaving 6.64 mm to the 1.34 m sphere. The roll clears the hoop by at least 9.41 mm. Roll stub radial running clearance 1.74 mm. The hanging forks and bridge are outside this rotating assembly.

Checked 128 bearing positions across full travel. Rake journal radial clearance 2.84 mm. Only the stock slew ring seat touches the bridge within radius 111 mm at heights 1.496–1.520 m. The test excludes internal hydraulic piston and pinion engagement.

Rider hub (-0.55000, -1.71000, 2.05000). Three pins at 16.0°, 46.0°, 76.0° have a 300 mm radius and 100 mm projection. All descend throughout 91.10548° of geared travel. At 20°/s load speed a 34° haul takes 1.7 s and moves a hand 89.01 mm. All 558 eye rays clear the bridge, hub, sector and other grips.

The bell-only support keeps the shared rail. Minimum plan clearances at pickup or on empty return are 30.0 mm to the rail collider, 40.0 mm to the deck and over 182 mm laterally to a hanger where the depth overlaps. Header clearance 850.1 mm.

From the standing eye and 20 mm above it, the furthest grip is 0.858 m away against 2.35 m reach. Grip and pickup throat rays clear the top of the rail collider by at least 65.4 mm. Looking 22° west of north and 18° down keeps both in a 75° square view at a maximum projected half-angle of 28.60°. These are geometric projections, without the HUD.

With all 199 parts through b11 seated, each of four lens origins and 777 face points per lamp, including the centre, are clear at both eye heights with the jaws open and locked. The far pilot faces past BP-275__005.

Rig-only rays from the eye at (0, −2.30, 2.23) reach the near pickup throat, all four pilot lenses and both near magnet points through the fork.

Home bounds (-1.31900, -1.81000, -0.10800) to (1.31900, 1.42100, 2.36986).

Right at (-100.99120, -6.53847, -2.21096)°. Open inner assembly (-0.98851, -1.08304, -0.95455) to (0.89082, 1.08304, 0.22234). Sampled loaded sweep of rig Rake and descendants (-1.33335, -1.33334, -1.26220) to (1.33335, 1.33334, 1.26072).

Left at (101.14904, 6.56909, -2.19294)°. Open inner assembly (-0.89069, -1.08253, -0.95488) to (0.98851, 1.08253, 0.22287). Sampled loaded sweep of rig Rake and descendants (-1.33336, -1.33334, -1.26220) to (1.33336, 1.33334, 1.26072).

Run `python3 -B design/game/rig-redesign/bell.py` separately for the receiver. This test uses its cleared throat and withdrawal envelope. It excludes floor equipment, crane travel, play and rendered inspection.

Rebuild in the repository root with `blender -b --factory-startup --python-exit-code 1 -P models/rigs/bell-turnover/build.py -P models/rigs/bell-turnover/fit.py`. Source and export are `bell-turnover.blend` and `bell-turnover.glb`. See `manifest.json` for every node and motion. The builder imports `../../rig-kit/build.py` and the fit script reads GLB data via `../../tools/glb_audit.py`.
