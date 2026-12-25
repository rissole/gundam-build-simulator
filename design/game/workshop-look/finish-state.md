# Workshop finish · 26 December 2026

Resume with [the coordinator brief](finish-look.md) and [kit](kit.md). One slice or half per turn.
Slice 0 and the teleporter are in. Keep the approved blue hall, lighting, works, reach, solids and routes.

## In hand and next
1. Lettering reviewed and fixed. The lead confirmed signs, cards, drawers and step panel fit the paintings at 614f109f.
   Independent verdict “merge after fixes”. Lead fixes below merged with aisle 2 at 0bd76843. Keep them.
2. **First next turn** inspect the slice 2 pictures, tests, every-stage result and independent review. Fix findings first.
   Inspect ends, cards at 1.5 m, strips, hooks, pulls, lamp clearance, glow, outline and stock crossing the aisle mouth.
3. Rails and decks ready for pictures and independent review. Inspect from floor and deck against gantry.jpg.
   Check the yellow lip, stencils, underside ribs, grille shimmer, post seats, lift openings and moving guard joints.
4. Remaining storage, bank, card holders and waiting rack. Audit large parts and aim. Rebake sheets when stocking changes.
5. Lift keys, ropes, bench stands and crane. Check controls at 2 m. Leave working core keys until undo stops naming Back.
6. Gantry feet, braces, bolted joints, hinges and masts. Inspect both levels and posts.
7. Shaped low stands and V4g finish. Check support, stowage and the finished robot hall.
8. Door ribs, cables and truss joints. Inspect hall and ceiling views, then reconcile every kit line.

## Lettering and wording
B612 at 12, 15, 20 and 26. Saira Condensed cream on slate plates and dark on cards, Saira Stencil One on steel.
Whole numbers on gates. Retain 8.4 m HIP and 20.6 m ROPE ACCESS. Lead updated smoke to allow measured heights.
Repeated title, row and caption → compact title beside STEP n OF m, opaque slate and goal once. Keep rows and captions
that add part numbers or quantities (322 hidden before review). Long procedure buttons wrap to fit all ten affected pages.
Lead added all-page manual tests. Selected slot amber → cream to reserve amber for cues. HUD and manual glyphs → drawn icons.
[Checklist](../robot-workshop-playtest-checklist.md#workshop-lettering--2026-12-26) records wording. No new text in slices 2–3.
Run author_lettering.py with GODOT_BIN after import. 445 cards on 12 sheets. One 20 mm em for names, up to two lines.
Small bank cards omit names. Smallest number 22 mm, about 9 px at 1.5 m, 900p, 75°. Sheets cut off at 14 m.
Floor borders 100 mm, stripes 120 mm. Muted colours mixed halfway toward concrete, foot stays slate.

## Aisle 2 · 07793628
See author_workshop_blockout.py aisle_furniture and part_storage.gd. The 43 columns in foot_2 and core_works share 53 shells.
All 169 families keep neighbours. Same 692 solids and crane data. GLBs from models/workshop/output in assets/rig-kit.
PC-503 proved first. Invisible 25 mm box supplies both contours. Model carries pull and holder. Card markers place print.
Compact fronts take 300 mm cards. Lamp beside pull. Keep d drawers within 200 mm with sill up 25 mm and spare row shorter.
Tall pairs share a deck with divider and bar. Both FA-605 harnesses fit. Closed backs hide side stock below cap height.
864 bank and 1124 core and shared foot aims passed. Lead reports six merge passes including parts_hall, core_storage and
manual_pickup_cue. Aisle estimate vs 614f109f fell from 1327 calls / 494888 triangles to 866 / 467202.

## Gantry · slice 3
Use gantry_dressing.gd and gantry_mesh.gd. Cache one section per size and joint layout. Kit tube, mid rail, toe and spacing
cut to the exact 47 live hand spans and four folding guards. Lower members stay directly below each run to keep gaps clear.
32 decks and two lift floors keep original bounds. Fold edges inward for 20 mm leaf seams. Solid grating uses shader relief
and geometric ribs. Stencils sit 1 mm off recessed webs. Recessed hardware cuts off at 10 m. No new lights or solids.
Passed gantry_dressing, gantry_layout, gantry_fronts, gantry_grip, workshop_surfaces, access_lift, rope_access,
crane_gantry, crane_controls, crane_ride_clearance, crane_ride_routes, hangar_shell_clear and parts_trolley_machines.
Layout probes include visible guards in rope openings, landings and lift sweeps. Cold input group invalidated by a test edit
and warned at 67.6 s. Clean rerun of leg_armour_gantry and walkway_fetch_input passed in 46.6 s with saved stages.
Headless foot stage vs 0bd76843. Frustum, layers, range, visible surfaces, labels and whole card, parking, empty and
furniture batches by bounds. Excludes other MultiMeshes, GPU batching, passes and UI. Render counters and look pending.

| Camera | Calls | Triangles |
| --- | ---: | ---: |
| gantry | 423 → 419 | 66450 → 65740 |
| deck eye (4.3,10.02,24.02) toward (11,9,24), 75° | 402 → 400 | 153020 → 152832 |
| hall-front | 1238 → 1234 | 695979 → 694711 |
| hall-corner | 1895 → 1891 | 1034609 → 1033413 |
| crane-call | 261 → 259 | 192441 → 191045 |
| crane-bay | 327 → 325 | 234591 → 233195 |

Unchanged aisle 866 / 467202, drawers 1336 / 856874 and spawn 909 / 402922.
