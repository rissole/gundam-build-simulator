## Polish after review r3

- `src/polish.py` runs on the 9b4983d blend (copy in `work/polish/09Lc.blend`); `polish_check.py` and `polish_views.py` re-check and re-render. The fender relief is now an inside pocket at |X| 688–720 under a 10 mm outer skin, 5 mm from the FA-100 rail heads through the lift. Both guard apexes are clipped to Y 950. FA-404-L gains a kit Vent (270 × 135) at Y 500, Z 880 whose back reaches |X| 674.5.
- Edge wear (COLOR_0 R) now sits only on narrow strips along convex edges, peaking at .85 under a fixed noise. Slivers lying in a plane get the base R and their median G/B, which removes the heel streak. Every face ≥ 8 mm wide takes its own normal, set after `finish()`: large-face bend is ≤ 0.44° on all five shells.
- The toe ridge is left as is. Its 24 mm crest runs the whole roof, because planar facets need a constant height, so at Y 1500 it reaches Z 619 at the hinge-notch corners. Record it in the table rather than twist the facets.
- Export PASS: 165 instances, 17 meshes, 88,952 triangles. Shell fit unchanged: 165 closed, 138 seated, all armour paths clear, seams 3.30 mm. The context fit lists the same 10 LG-01 overlaps. Sweep PASS on 15 pairs: outer guard to pitch drops from 94.0 to 60.6 mm (the vent), guard to calf stays 77.43 mm.

Shell fixes (09Lc)
==================

Left foot, metres, +X inner, +Y forward, +Z up, ankle (0, 0, 1).
GLB space “left leg-local metres, Godot X robot right, Y up, -Z forward (the leg-prototype-content source space)”.

- Faceted plate (+2,682 triangles) and toe, recessed slots and scores, open tapered guards, heel notch and exterior-only ochre below Z 257 mm. Reworked shell and carrier normals. Four wells per shell, bolt sites unchanged. Tread already transverse.
- Forward skirt Z 467 → 256 mm. A vertical relief at Y 1064–1136 clears the ±715 mm rail projections on lift. Both skirts pass at 18.00 mm against 16. Toe inner nose Y 2440 → 2447 mm. Locator tips Z 452.889 → 460.500 mm, 32 × 16 → 30.72 × 14.72 mm about (±680, 1850). Nose section Y ≥ 2350 clears FA-104 A/B by 6.42/7.00 mm and FA-105 by 7.00 mm against 5. Toe +Z pull passes.
- Export PASS, 57 parts + 108 hardware, 17 meshes, 87,832 triangles. Sweep PASS, 315 poses × 36 pairs, minimum 26.432 mm, guards to calf 77.434 mm. Fit clearances PASS in brief order, 18.00 / 3.30 / 3.30 / 27.75 mm.
- Overall fit FAIL on LG-01 context only. 165/165 closed, 152 seated, 159/165 paths clear over 3 m. Ten overlaps block six pulls at 0.1 mm. FA-300 and FA-402 each meet both FA-100 rails, FA-301 both FA-104 rails, FA-401-L the FA-510-A.001 barrel and FA-607.010 clip, both guards FA-103-L.001. Left for coordination.
- Seven square-pixel views in `output/shells/round-3/`. A faint diagonal wear streak remains beside the heel bar. Independent review pending.

Soles, heel, plate
=================

Left foot in metres, +X inner, +Y forward, +Z up. C (0, 0, 1), H (0, 1.340, 0.350). GLB space is “left leg-local metres, Godot X robot right, Y up, -Z forward (the leg-prototype-content source space)”. No datums moved. Use foot-fa02.blend as the master. The initial blanks in src precede the seam, release and rail-seat edits.

- FA-300/301 carry FA-302–304 (__001 outer), FA-305 __001–024, H-24070/W-24 __5001–5010. Heel pad H-24120 __001–008 and W-24 __035–042 retain source IDs. Other pad bolts __5001–5016, washers __5011–5026. Twelve 125 × 65 mm twist mouths have 15 mm leads, Ø140 pockets at Z 30–70 and clear lands. The closest M24 axes are 69.462 mm apart (35 × 60 offset), leaving 41.462 mm from the Ø56 rim to the pad axis, 20.462 mm to nominal Ø42 sleeve OD.
- All following dimensions in mm. Pads seat at Z 140. Rail tracks Z 175, local pad sockets Z 195, receiver lands Z 200 with Ø43 spigots to 210. Allow local frame relief above the outer pad sockets for a full 25 gap. FA-402 rear inside Y −880, roof Z 580, side returns |X| 710, hem 701, tabs to Y −848, screw lands to −858. Lower 100 rear ochre. FA-401-L underside Z 680, returns |X| 710 down to Z 467, tabs to 650, lands to 658. Outer relief starts 16 mm early at the notch corner. Lower rear flange relieved by up to 2.5 mm for vertical withdrawal. FA-405 __001–008 and S-12050/W-12 __5001–5008 run heel then plate. Screws release 17.5 while captive washers and collars stay seated.
- Export PASS, 126 instances, 14 meshes, 67,874 triangles. Shell-only PASS, 126 closed, 114 seated contacts, zero interferences, 126/126 paths clear over 3000. Eight square-pixel views in output/shells/round-1. The close view shows a partially withdrawn carrier bolt.
- LG-01 fit FAIL, 114 seated, 10 interferences, 122/126 paths clear. Enable the excluded context layer in memory and update the view layer before fit to evaluate its transforms. FA-300, FA-402 and FA-401-L each hit FA-100-A/B. FA-301 hits FA-104-A/B. FA-401-L also hits FA-510-A.001 and FA-607.010. First path stops at 0.1 mm against FA-100-B for carrier and heel, FA-104-B for forefoot carrier and FA-510-A for plate. Cradle 18.00 ≥ 16 and ankle 57.80 ≥ 25 pass. Electrical 0.07 < 25 fails. See work/q9La/fit.log. Leave those stand-in conflicts for the structure runs and recheck motion with the final internals.

## Toe and guards

Left foot, metres, +X inner, +Y forward, +Z up. C (0,0,1), H (0,1.340,.350). GLB space is “left leg-local metres, Godot X robot right, Y up, -Z forward (the leg-prototype-content source space)”. Added FA-400 and FA-403/404-L, twelve collar/screw/washer sets and context-only calf. Datums unchanged. Export passed with 57 parts + 108 hardware, 17 meshes, 84,652 triangles. Ochre covers about 36% of the toe’s exterior face area.

- Inner faces in mm. Toe hides rails/beam/crossmember behind |X| 710 tapering to 676, roof 580→501 before chisel, nose Y 2440. The heel hides rear rail ends behind Y −880, Z 580, |X| 710. Plate hides the box and linkage beneath Z 680 and |X| 710 skirts. Local relief for roll clevis X 590 → 623 and pitch gasket X −620 → −639 / −450 → −439. Guards screen the arms and drives at X ±710, forward returns to |X| 311, hubs exposed through 400 × 360 windows.
- Shell fit passed, 165 closed, 139 seated contacts, 165 paths over 3 m. Guard seams 3.30 each, plate/cradle 18.00, static ankle 57.80. LG-01 fit failed, 17 interferences and 7 blocked paths. FA-300/401-L/402 hit both 100 rails, 301/400 both 104 rails, 401-L also 510-A and 607.010, 400 also 105 and 107-C.002/.004, both guards 103-L. See work/q9Lb/fit.json. Reconcile future toe crossmember profile, Y 2430 leaves only 10 to the inner nose even before the slope. A full 25 needs Y ≤ 2415 there.
- Sweep failed 3/22 pairs across 315 poses. Literal FA-5*-B pitches forefoot eyes through rear sole (526-B.004 at φ 15°), toe (same at −5°, θ 25°) and plate (526/527-B.003 at −10°). Confirm grouping before acceptance. Supplemental --by-role fixes eye 003 to rear and carries 004 with forefoot, passing 36/36. Core 26.43 at φ −20°, calf 35.71 at φ 20°, ρ ±10°, toe/plate 147.52 at θ 30°. Logs in work/q9Lb.
- Outline passed side/front/back/top, IoU .750675/.774095/.773073/.893419, larger directional p95 389.49/240.37/228.73/229.37 mm. Eight views in output/shells/round-2. Hero crops the lower toe. Worst sweep shows the outer calf minimum with role-based eyes, two LG nut plates remain at rest below the raised forefoot.

## Frame · rear

07a adds `foot_frame/rear/rear-frame` and removes `context/lg01_foot-frame`. Shells unchanged. Left foot in metres, +X inner, +Y forward, +Z up. Dimensions below in mm. C (0,0,1000) and H (0,1340,350) unchanged. GLB space is "left leg-local metres, Godot X robot right, Y up, -Z forward (the leg-prototype-content source space)".

- FA-100__001/002 outer/inner, FA-101/102/103__001, FA-107__001–004 A and 005–006 B. H-36140/W-36 and H-12030/W-12 each 3001–3012. Plate centres (±395,−560/1120/0), M36 Y offsets ±55/55/110, keeper X offsets ±55. Kit W-36 thickness 5 → 6 for Z436 under-head and Z296 tip. Crossmember centre undersides Z200 → 225 over the fixed Z200 carrier for clearance. Rail bottoms remain Z200.
- FA-300 Ø44×12 sockets (±560,−670/170/1040,200), Ø50 openings (±595,−750/−210/30/1120). FA-402 taps (±560,−858,300/500), slots (±350,−855,365). FA-401-L taps (±650,−300/1060,658), slots (±345,1147.5,660). Guard taps X±684 at (Y,Z) (−600,720), (700,720), (−500,1450), (500,1450).
- Confirm with downstream parts. FA-220-A eye (−540,800,480), seat Y687, taps X−595/−485 Z480. FA-220-E eye (0,790,520), seat Z405, taps X±60 Y790. Both keys 30 wide. Stop ears (440,±176,730) offset for M36 access, contact lane X420, and (220,1310,450)/(220,1240,550), all taps Y±40 from centre. Box taps (175/425,675/925,534). Moving limits and pin heads await mating parts.
- PASS `output/foot-fa02-frame.glb` 59 instances, 11 meshes, 66,998 triangles. 59 closed, 60 contacts, 59 clear 1200 mm pulls. With shells 80 contacts, zero interferences. 118 axis probes ≤0.00013 mm error, M12 depth ≥38, keeper margin 45.78, zero bare-zone obstructions, three 120-square flats. Sampled shell gap ≥25 outside 40 of receiver geometry including pad apertures and post slots. Six views in `output/frame/round-1/`. Review pending.
