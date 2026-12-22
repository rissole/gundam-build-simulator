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

## Actuators · pitch

Left leg-local metres (+X inner, +Y forward, +Z up). GLB space “left leg-local metres, Godot X robot right, Y up, -Z forward (the leg-prototype-content source space)”. `actuators.blend` → `output/foot-fa02-actuators.glb`. FA-500-P retained 91/91 FA-01 ids and seats, BP01–13 with decimal suffixes for removal order within a step. Ø50 X pins at (−.540,.800,.480) and (−.540,.300,1.000). Barrel 90–550 mm, drive flanges 110–118 and 158–166, bearing 250–272, retainer 272–280, collar 280–304. Nut runs forward inside slotted Ø90 rod, screw ends at 556, guide 524–552 and wiper at 570. FA-529__001 at 89 is rear B, __002 at 551 front A. FA-528 meshes differ with captive wire routing.

Export PASS 98,376 triangles. Bench PASS 91 closed, 67 contacts, 0 interference, 91 paths over 1200 mm. Stand PASS max 439 mm from (−.290,.550,.740) to step origins. At +20° / −20° spans 665.31 / 809.97 mm, engagement 25, guide overlap 28, moving gap ≥0.20, ring 36.03 / 54.50, guard 58.82 / 58.00 mm. Neutral ring 54.50 and guard 58 PASS. Installed fit **FAIL**. FA-103-L measured 0.01 mm neutral and intersects at both angles, including fixed H-12050__004. FA-401-L measured 0.27 mm neutral, intersects at +20°, 10 mm at −20°. Coordinator to relieve the cradle web near (−540,713,493) mm and plate lip at (−590,534,700) for 10 / 8 mm swept clearance. No datums or parent geometry changed. Eight views in `output/actuators/round-1/`, installed outline projected through armour.

## Frame · forefoot and hinge

Left foot, origin on ground under ankle, +X inner, +Y forward, +Z up. GLB space is “left leg-local metres, Godot X robot right, Y up, -Z forward (the leg-prototype-content source space)”. JOINED pivot H (0,1340,350) mm about X. Removed lg01_forefoot. FA-104__001–002, FA-105/106__001, FA-107__007–010, FA-211__001–002 and M36/M12 sets 3013–3020 travel together. FA-210/213__001, FA-212__001–002 and M24 sets 3001–3002 stay rear. No exported ID changes.

Rails carry FA-301 spigot seats, pad access, toe risers and locator pockets. FA-106 has keyed clevis taps (±40,1485,480) and a stop face at X 220. For dimensions.md record the toe end Y 2440 → 2415, outer roof Z 400 from Y 2370, FA-102 fixed bores Ø120 → 120.7 and Ø126 relief through the stop support for the Ø120 journal. FA-107-C blank centres Y 1590/2335 → 1586/2331 to clear the nose, retaining all bolt and keeper axes. Coordinator to confirm these machining changes and review the six round-2 views.

Export passed with 109 instances, 22 meshes and 112,066 triangles. Fit passed for 42 moving + 8 rear solids, 51 seated contacts, zero interferences, 8/8 removal paths over 1300 mm. BUILD +300 Y to JOINED at 5 mm intervals and 0–30° with toe and sole at 0.5° intervals passed with zero crossings and 10 mm minimum sampled free gap excluding bearing and thrust interfaces. Shell sample ≥25 mm outside 40 mm receiver zones, jaws clear, 116 seat and 20 bore probes within 0.001 mm. Logs in work/q7b/.

## Actuators · roll and forefoot

06b · Left foot, metres from ground under ankle, +X inner, +Y forward, +Z up. GLB space “left leg-local metres, Godot X robot right, Y up, -Z forward (the leg-prototype-content source space)”. Added two seven-page builds to `actuators.blend` using the saved pitch finish and unscaled kit M12s. LG-01 stays in context. No joint moved. FA-221-B.001 and .002 both run along (0.842922, 0, 0.538036), .003 and .004 both along (1, 0, 0). Pin pairs agree.

Neutral stations in mm from base eye along extension. Sleeve starts moved 40 → 60 to clear the neck. Twin extensions protect the recessed guide.

| Station | Roll | Forefoot |
|---|---:|---:|
| Base eye / rear cap / barrel | 0 / 44–58 / 60–440 | 0 / 44–58 / 60–425 |
| Motor / gearbox / coupling | 67–84 / 84–126 / 102–150 | same |
| Bearing / plate / split collar | 151–159 / 154–166 / 170.1–187.9 | same |
| Screw / nut | 126–415 / 248.08–290.58 | 126–400 / 312.55–355.05 |
| Rod / rod eye | 270.58–507.58 / 557.58 | 335.05–562.05 / 612.05 |
| Bushing / wiper / front cap | 400–421 / 421–429 / 402–429 | 385–406 / 406–414 / 387–414 |

IDs PASS. Roll singles 002, pairs 003–004, hardware from 1001 per family. Forefoot singles 003, pairs 005–006, hardware from 2001. Each 27 parts + 64 hardware. BR/BF 07.3 and 07.4 order the rod bearing and ring after the eye bolts within page 7. Pitch retained. Export PASS, 273 instances / 286,352 triangles. FA-528 and FA-530 warn for multiple meshes across harness lengths and connector sizes. See `output/actuators/triangles.csv` and eight sheets in `round-2/`.

Fit PASS R/F, each 91 closed, 91 clear pulls over 1,200 mm, 66/65 seated, zero interference. Clearances in mm for 103-L / 200 / 201 / 102 / 106 (10 minimum) R 113.36 / 34.82 / 193 / ≥200 / ≥200, F ≥200 / ≥200 / ≥200 / 43.30 / 56.45. Roll inner guard / heel cover 171.99 / ≥200 (25 minimum). Maximum step radii 316.48 / 343.66 (550 limit).

Stroke PASS at R 480, 496.48, 615.20, 640 and F 470, 494.55, 612.05, 640 mm. No moving-to-fixed intersections at these endpoints. Nut engagement 20, bushing overlap 21, minimum measured axial gap 0.55 mm. Roll body X 232.53–532.89, Y −508.50 to −390.79 mm. Forefoot X −59.27 to 63.50, Y 753–1437 mm, top 610.23 / 618.43 mm at 0° / 30°. Rounded 30° eye gives 494.585 mm, checked 494.55 independently.

Review pending. The brief left the 06a review changes blank. Section fill masks pin bores in the two cutaways only. Check the open bores on the exploded sheet. Logs and checkpoint in `work/q6b/`.

## Fix pass (Opus, 2026-12-22)

- `src/actuator_fix.py` then `src/frame_fix.py` on the 622ecf8 blends (each refuses a fixed scene); `src/foot_fix_check.py` sweeps and clearances, `src/foot_fix_views.py` before/after views. Pitch base eye (−540, 850, 540): spans 671.16 / 717.01 / 799.53 mm at +20 / 0 / −20°. FA-521 bolts now head-out; barrel windows and roll/forefoot bore tails filled; satin K.Steel rods, steel eye liners, no ochre on sensors/plug/label.
- Cradle rebuilt: 150 × 48 channel posts, 120 × 120 backbones and ties, outrigger inboard of the actuator to a hanging FA-220-A pad (seat Z610, centre (−540, 940)). Plate relief X −625…−436 plus a strip to Y300; post slots. FA-102 FA-220-E boss Z440. FA-107-C 170 long (pads end Y2415/1500). FA-301 to Z194 under the toe hem. All frame fasteners K.Steel, sparse wear on frame and cut shells.
- Check PASS: pitch ≥ 10.5 to the cradle, 10.0 to the plate, 42.5 to the ring stand-in, 58 to the guard; plate lifts clear at −20/0/+20°; roll 52.4; forefoot 32.8; cradle ≥ 16 plate, ≥ 25 guards/heel except 10.5 at the outer vent and 8 at the heel flanges (accepted, static). FA-301 6.0 to the toe.
- Fit: rear frame 59/59 paths; rear + shells 79 seated / 0 interfering; forefoot frame + shells 44 / 0; actuators 91/91 each, 0 interfering; parity overlap check finds no hardware inside a part (the 06b "rim overlaps" were nearest-normal artefacts). Shell paths unchanged from baseline (order-free run).
- Export PASS: frame 109 / 110,564 tris, shells 165, actuators 273 / 289,708 (+3.4k from fills). Logs and baselines in `work/foot-fix/`.

## Frame · junction box and wiring

07c, left foot, +X inner, +Y forward, +Z up, C (0, 0, 1000) mm. GLB space “left leg-local metres, Godot X robot right, Y up, -Z forward (the leg-prototype-content source space)”. Added 72 instances, removed lg01_electrical. FA-600–603 __001, FA-604 __001–004 (BJ01b after housing), FA-605 __001, FA-606 __001–003, FA-607 __001–012, H-12040 __3001–3012, H-12030 __3021–3032, W-12 __3021–3044. No renames. Stepped sump between Z534 ears, tapped clip seats in FA-102/103, bonded threaded shoes on reference ring and adapter. Export PASS 181 parts, 198,848 tris. FA-606 routes and FA-607 offsets vary.

| Cable | Flexible length / stock (mm) | Min R (mm) | Free across joints (mm) |
|---|---:|---:|---:|
| Pitch | 1439.6 / 1800 (07c fix) | 100 | 739 |
| Roll | 2121.5 / 2200 (07c fix) | 100 | 646 |
| Main | 1598.1 / 2200 | 108 | 323.2, 406.7 |
| Forefoot | 763.1 / 900 | 105 | Fixed end |

Harness PASS, 0 jaw/bare-top intrusions, under-plate max Z629.28. Pinch PASS at −10° / +10° with flex interpolated between ring and adapter clips, minimum jacket gaps 46.57 / 45.20 mm. Bench PASS 24 closed and 24 paths. Installed static PASS 28 seated, 0 interference, shell gaps 43.65 wiring / 45.04 box. Independent installed pulls FAIL 0/24 clear with armour and hardware retained. Released box as a unit PASS 1200 mm lift off bare rails. 06b actuator fit PASS 51 seated, 0 interference. Five views in output/frame/round-3.

Open for coordinator — socket mating faces from 06b are pitch (−446, 671.8, 613.4), roll (426.5, −450, 1083.1), forefoot (63.5, 1025.2, 539.3) mm. LG-01 pitch proxy overlaps 2 mm. Pitch face, ring-rear clip and shin plug park: see 07c fix. Required before the foot is animated (07c r2): motion group "ring" on FA-607__006/__010 with H-12030__3026/__3030 and W-12__3038/__3042; "adapter" on FA-607__011 with H-12030__3031 and W-12__3043. Both groups added in the game-mapping pass (below).

## 07c fix (Opus, 2026-12-22)

- `src/pitch_plug_fix.py` on actuators.blend, then `src/wiring_fix.py` on the 07c foot scene (both refuse a fixed scene); `src/wiring_check.py` sweeps, shin gap and service pull; `src/wiring_fix_views.py` views. FA-530, FA-528__001 (+ screw) and their barrel lands clocked −25°: face (−454.8, 682.6, 628.2), axis (.906, −.271, −.324) in FA-530__001 extras; sensor-2 lead twists to the tray over Z216–300. It also restores face materials on 15 actuator meshes (FA-510/518/526/528/530) that the fix pass's remap left all on slot 0 (Blender 5 resets indices when slots are cleared; remap fixed in both scripts).
- FA-606-A ends in a right-angle plug; its flex loop is an R110 U under the outrigger beam at Y672 (the plug faces the beam, so a run over it would move 26 mm in a 97 mm gap). FA-607__006 on a bonded shoe on the ring rear (190, −360, 1020); FA-607__005 moved to the rear-tie seat (front-tie seat filled) where the J loop starts. Shin plug parks along +Y at (343, 15…103, 1410).
- part_id FA-605-L, FA-606-A/B/C. H-12040 K.Steel; K.Bronze → K.Steel and K.Ochre → K.Grey on box, board, sockets and plugs; one K.Red band (main input plug at the box). Sparse wear on box, lid and clips (mean edge R .74/.82/.89 → .24/.34/.35), and again on frame parts (07c's finish() had reset it).
- Check PASS: pitch ±20° plate 28.0, frame 37.0, own parts 17.0, FA-530 to plate 23.5; roll ±20° × ±10° cradle 41.8, ring 37.0, roll actuator 50.0, plate 78.7; shin plug 43.1 off LG-100; service pull (armour off, reverse build order) 32/32 and box unit clear, replacing the independent installed pulls. Fit: bench 24/24, installed 28 seated / 0 (shells 41.6 / 45.0), harnesses 52 / 0, pitch actuator 91/91 paths.
- Export PASS: frame 181 / 200,274 tris, actuators 273 / 293,946. Logs in `work/foot-07c-fix/`.

## Game mapping (2026-12-22)

- `motion_group` "ring" on FA-607__006/__010, H-12030__3026/__3030, W-12__3038/__3042 and "adapter" on FA-607__011, H-12030__3031, W-12__3043 in foot-fa02.blend (they were "rear"). Frame re-exported (`blender_export.py --collection foot_frame`, which reproduced the previous GLB byte for byte first): only those nine extras changed; glb_audit PASS, triangles.csv unchanged.
- The game re-poses its FA-01 pitch sources to this model (`game/workshop/tools/author_pitch_actuator.py`, `source_poses`): all 91 node origins agree within 0.001 mm.
- Stale context in actuators.blend: FA-220-A.001 still sits at the old eye (−540, 800, 480), and FA-220-E.001 is the FA-01 clevis moved +140 Y with its seat at Z405.7, under the frame's new Z440 boss. No FA-02 clevis is modelled yet; FA-221 pitch pins exist only as FA-01 library objects.

## Cradle cuts for FA-220-A (Opus, 2026-12-22)

- `src/cradle_cuts.py` on foot-fa02.blend (refuses a cut scene; `-- --check` only measures). FA-220-A hangs under the pad and bolts up (user, 2026-12-22). World mm. Front cross member cut below the seat Z610 over X −627…−440, through its depth Y915–990; the stub haunches 45° from (−440, Z610) to (−370, Z540), 3 mm chamfers on its front/back faces. Taps Ø26 (X −595/−485, Y940) now through the pad (Z610–650), 2 mm entry chamfers. Key slot X −555…−525, Z610–624, open from Y890 (3 mm lead-in) to its end at Y971: A slides in +Y. Ø76 bore on the pitch eye pin axis (Y850, Z540) through the longeron (X −682…−627), 3 mm chamfers, inside an in-plane lug r72 flush with both longeron faces: 34 of steel under the bore (was 22), 28.6 above the FA-100 rail top.
- Clear space, static frame: under the seat (X −627…−440, Y890–990) 170 down to the rail top Z440 over X ≤ −470; from the seat centre 87 to the longeron face and 110 / 140 / 165 to the haunch at Z600 / 570 / 545, open front and back. A's land and key (proxy X −620…−460) slide 300 −Y clear. Pin axis: Ø76 bore (13 radial on a Ø50 pin; head and keeper ≤ Ø72), −X 28 past the longeron to the FA-401-L skirt at X −710 with armour on, open 1.5 m with armour off; +X 190 from the eye to the inboard beam at X −350 (unchanged).
- Checks match the pre-cut baseline: `foot_fix_check.py` PASS (pitch to the cradle unchanged at 10.5), `wiring_check.py` PASS (all cable gaps unchanged). Fit: rear sequence 59/59 paths, 56 seated; rear + shells 77 / 0; installed box 28 / 0 (shells 41.6 / 45.0); harnesses + rear fittings with the actuators.blend actuators 52 / 0 (with the stale `lg01_actuators` it reports FA-606__001 into LG-01's FA-530.001, before and after). Export PASS, 181 instances / 201,050 tris (FA-103 18,184 → 18,960), glb_audit PASS, game copy refreshed. Logs in `work/cradle-cuts/`.

## Ankle core

08a · Left foot in metres, +X inner, +Y forward, +Z up, C (0,0,1). GLB space is “left leg-local metres, Godot X robot right, Y up, -Z forward (the leg-prototype-content source space)”. Replaced LG ankle and actuator placeholders with ring, adapter and A/B/D, retained calf, linked actuator context. No datum moves. Export passed for 5 instances / 15,130 tris in `output/foot-fa02-core.glb`. Eight views in `output/core/round-1` include render-only PREP supports at +250 mm.

- Fit passed 4/4 at 1,200 mm plus A −Y 150 then +Z 1,200 mm. A seat relief 0.07 mm. 53 face records checked within 0.5 mm, local axes clear (inward cheek faces opposite rail 600 mm away). LG-100 key clears 1 mm per side, four hole offsets <0.001 mm, Ø80 × 120 tool corridors clear. Parked harness clear, reversed plug nose fits 7 mm into −Y socket. Adapter/D max XY radius 539.67 mm. Wiring passed 32/32 pulls, ring gap 37 mm. Foot check passed with pitch/cradle 10.50 mm and 3 × 500 mm plate lifts.
- Run `/opt/homebrew/bin/blender --background models/foot-fa02/foot-fa02.blend --python-exit-code 1 -P models/foot-fa02/src/ankle_sweep.py`. See `output/core/sweep.txt` for minima and worst angles. At 861 pitch × roll poses with forefoot neutral, all clearances passed. Moving core/frame ≥10 mm, ring/adapter 9.452, shell minimum 58, actuator P/R 18.039/20.764 excluding own eye ends (including FA-525 hardware), eyes A/B/D 1/1/0.423. Max base/rod swings P 7.73°/27.73°, R 3.11°/7.35°. Pitch span 671.16–799.53 mm passes. **Roll span fails** 640–860 mm at every pose (496.48–615.20 mm). Sweep exits 1. Confirm the roll-specific limits against fixed eye centres before acceptance.
- 08b interfaces in mm. C underside centre (372,−290,925), −Z, 118 × 26 × 12 mortise along X, two M24 × 48 taps at Y −330/−250. Roll stop ears (±103,−6,820), −Z, paired M16 × 34 taps per ear at Y −46/+34. Pitch tab centre (420,0,780), ±Y faces at Y ±22. Roll tab (0,0,780), ±X faces at X ±20. Both tabs untapped. Confirm keeper tool access through the Ø76 port for A when hardware is added (M12 centre 32 below axis).
