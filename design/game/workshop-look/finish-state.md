# Workshop finish · 26 December 2026

Resume with [brief](finish-look.md) and [kit](kit.md). Slice 0 and teleporter are in. Keep approved blue hall, lighting and works.

## In hand and next
1. Lettering reviewed and fixed. The lead confirmed signs, cards, drawers and step panel fit the paintings at 614f109f.
   Independent verdict “merge after fixes”. Lead fixes below merged with aisle 2 at 0bd76843. Keep them.
2. Independent review “merge after fixes”. Tests and stage check green on 0bd76843. Drawers match the painting.
   Corrections a2d7e1ff pushed, tests pending. Inspect the right end, tall dividers, low shelves and approaches from both ends.
3. 2e53027d tests and stage check green. Independent review “merge after fixes”. Rails, posts, toes and silhouette match.
   **First next turn** inspect corrected floor and gantry-deck pictures and results. Resolve findings before slice 4.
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
Tall pairs share a deck and divider. The paired right end now uses one 1.185 m pressing. Extend its centre to keep bolt sizes.
The 2e53027d cut wrongly hid nine exposed parts. Compare corner rays to finite, continuous backs only for stock inside a bay.
Never cut end stands, overhangs or high views. The triangle regression failed on the old cut. FA-101 now checks the switch
across aisles because the FA-100-A tip overhangs the mouth and must remain drawn.
All missed centre rays reached the unit solid. Score the direction to the part at its own opening alongside the label aim.
Keep the front reach and sightline checks and every solid. Reviewer grid in foot, 35 stocked parts × 28 looks, correct/wrong
712/47 before, 796/25 on main, 919/13 now. Remaining wrong offers cross the narrow divided bays at steep angles.

Passed core_storage, parts_hall, manual_pickup_cue, deep_aisles_input, parts_trolley_input, targeting_candidates and shelf_storage.

## Gantry · corrections after 2e53027d
The chip mask mottled both sides of the decks. Finish 5 now uses even steel and close grating. Check top and underside.
Yellow nosing takes 40% of slab depth, 80 mm on a 200 mm slab. Stencils sit 1 mm off the remaining web, centred vertically.
The new sweep failed on both old left wings. Mid tubes, toes and sockets now start 800 mm from the west axle. Keep the
original handrails including their crossing. Both right runs clear uncut. All four pass 361 angles with a 5 mm allowance.
Keeping the anchor meshes at distance added 2 draws / 816 triangles from the floor. Check their shader relief across 10 m.
No new words, solids or transforms. Gantry costs flat vs a2d7e1ff in all eight views and both deck probes. Floor 419/65740,
gantry-deck (look_places.json) 288/45577 and earlier deck probe 400/152832. Verify shading in pictures, GPU timing unknown.
Passed gantry_layout, gantry_dressing, gantry_grip, gantry_fronts, workshop_surfaces, access_lift, rope_access,
crane_gantry, crane_controls and crane_ride_clearance. Headless costs use frustum, layer and distance tests for surfaces,
labels and whole storage batches by bounds. Excludes other MultiMeshes, passes, UI and engine batching.

## Storage estimates · foot stage calls / triangles after a2d7e1ff
Aisle 852/455534, drawers 1354/902172, spawn 904/426242. See a2d7e1ff for costs with and without the old cut.
Hall-front 1234/694711, hall-corner 1869/1025203, crane-call 259/191045, crane-bay 325/233195.
