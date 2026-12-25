# Workshop finish · 26 December 2026

Resume with [the coordinator brief](finish-look.md) and [kit](kit.md). One slice or half per turn.
Slice 0 and the teleporter are in. The blue hall and lettering painting are approved. Keep hall colours, works, reach, solids and routes.

## In hand and next
1. Lettering on 614f109f, after e8c329f5. First pass a7902d1f passed GitHub routine/review 51845750588 and every stage
   51845750361. The lead liked the gates, plates and theme. The first pictures showed decimal aisle IDs, dim type, repeated
   goals, translucent HUD, tiny names and loud stripes. Corrections below. Gantry heights keep the decimals and units.
   **First next turn** inspect 614f109f pictures, tests and independent play review. Correct slice 1 before proceeding.
2. Aisle 2 in game. Await pictures and independent review. Check the gate, ends, shelf plates, lit strips, bar hooks,
   drawer face, pulls, lamp clearance, glow, outline, and number and name at 1.5 m against drawers.jpg, lettering.jpg and aisle.jpg.
   Check for stock disappearing on crossing the aisle mouth. No visual or player acceptance yet.
3. Double rails and edged decks. Check leaf clearances and inspect from floor and deck.
4. Remaining storage, bank, card holders and waiting rack. Audit large parts and aim. Rebake sheets when stocking changes.
5. Lift keys, ropes, bench stands and crane. Check the control from 2 m. Leave the working core keys until undo stops naming Back.
6. Gantry feet, braces, bolted joints, hinges and masts. Inspect both levels and posts.
7. Shaped low stands and V4g finish. Check support, stowage and the finished robot hall.
8. Door ribs, cables and truss joints. Inspect hall and ceiling views, then reconcile every kit line.

## Decisions and wording

B612 at 12, 15, 20 and 26. Saira Condensed cream on slate plates and dark on cards, Saira Stencil One on steel.
Whole numbers on both gate faces. Retain the real heights 8.4 m HIP and 20.6 m ROPE ACCESS per lead.
HUD caption and single repeat → goal alone with live counts. Title beside STEP n OF m on opaque slate. Arrow clears HUD.
HUD and manual glyphs → drawn icons. [Checklist](../robot-workshop-playtest-checklist.md#workshop-lettering--2026-12-26) lists all wording.
Run author_lettering.py with GODOT_BIN after import. 445 cards, 12 sheets. Names use one 20 mm em, up to two lines.
Small bank cards omit names. Smallest number 22 mm, about 9 px head-on at 1.5 m, 900p, 75°. Sheets cut off at 14 m.
Floor borders 100 mm, stripes 120 mm. Muted colours mixed halfway toward concrete, foot stays slate.

## Aisle 2

No new wording. See author_workshop_blockout.py aisle_furniture and part_storage.gd. The 43 columns in foot_2 and core_works
share 53 shells. All 169 families keep their neighbours. Same 692 workshop solids. Same crane data. Only aisle 2 uses the new cabinetry.
Use GLBs from models/workshop/output in assets/rig-kit with their imports. One mesh per model and one batch per section.
PC-503 proved first in isolation. An invisible 25 mm box on each stocked front supplies both contours. The model carries
the pull and holder. Card markers place the print. Compact fronts take 300 mm cards. The lamp sits beside the pull.
Keep d drawers within 200 mm of their old centres with a 25 mm higher sill and 25 mm shorter spare second row.
Tall pairs share one deck with a rubber-edged divider and retaining bar. Both FA-605 harnesses fit in their existing poses.
Side stock behind the closed backs skips rendering from below cap height. Inventory, aiming and the manual cue stay live.

## Evidence

Both authors pass --check. Hall and core storage pass with 864 bank and 1124 core and shared foot aims, zero misses.
Passed deep_aisles_input (PC-406 in and out), manual_pickup_cue, shelf_storage, parts_trolley_input, cart and floor,
parts_trolley, hangar_shell_clear and empty_stands. Cold fixture runs warned at 62.0 and 93.6 seconds.
Reruns with saved stages took 45.7 s for the hall group and 25.6 s for empty stands plus trolley packing and lights.
Headless foot camera estimates against 614f109f. Count visible mesh surfaces and labels, two triangles per nonspace glyph,
plus card, parking, empty bay and furniture batches. Apply frustum, layers and distance. Dummy renderer cannot read back
instance data, so count whole batches by their input bounds. Excludes other MultiMeshes, engine batching, passes and UI.
Actual renderer counters, readability and the look of highlights still need review.

| Camera | Calls | Triangles |
| --- | ---: | ---: |
| aisle | 1327 → 866 | 494888 → 467202 |
| drawers | 1456 → 1336 | 889790 → 856874 |
| spawn | 1187 → 909 | 520508 → 402922 |
| hall-corner | 1928 → 1895 | 1035009 → 1034609 |

Unchanged calls / triangles for hall-front 1238 / 695979, gantry 423 / 66450, crane-call 261 / 192441, crane-bay 327 / 234591.
