# Workshop finish · 26 December 2026

Resume with [the coordinator brief](finish-look.md) and [kit](kit.md). One slice or half per turn.
Slice 0 and the teleporter are in. Keep the approved blue hall, lighting, works, reach, solids and routes.

## In hand and next
1. Lettering reviewed and fixed. The lead confirmed signs, cards, drawers and step panel fit the paintings at 614f109f.
   Independent verdict “merge after fixes”. Lead fixes below merged with aisle 2 at 0bd76843. Keep them.
2. Independent review “merge after fixes”. Tests and stage check green on 0bd76843. Drawers match the painting.
   Fixes below await pictures and review. Inspect the right end, low shelf aims, tall dividers and approaches from both ends.
3. **First next turn** inspect 2e53027d pictures, tests and independent review. Fix findings before continuing.
   Check yellow lip, stencils, ribs, grille shimmer, post seats, lift openings and moving joints from floor and deck.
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
## Gantry · 2e53027d
Use gantry_dressing.gd and gantry_mesh.gd. Repeated sections on 47 live hand spans and four folding guards keep gaps clear.
32 decks and two lift floors fold inward for 20 mm seams. Shader grating, geometric ribs and stencils 1 mm off recessed webs.
Recessed hardware cuts off at 10 m. No new lights or solids. Layout probes include the visible rails in openings and lift sweeps.
15 targeted cases passed. See 2e53027d state for details. Against 0bd76843, gantry 423/66450 → 419/65740, deck 402/153020 → 400/152832.

## Foot stage estimates · calls / triangles
Frustum, layers, range, visible surfaces, labels, whole card, parking, empty and furniture batches by bounds.
Excludes other MultiMeshes, GPU batching, passes and UI. Actual renderer counters and look pending.
| Camera | 2e53027d cut off | 2e53027d cut on | Corrected |
| --- | ---: | ---: | ---: |
| hall-corner | 1907 / 1068361 | 1891 / 1033413 | 1869 / 1025203 |
| aisle | 961 / 601624 | 866 / 467202 | 852 / 455534 |
| drawers | 1370 / 947406 | 1336 / 856874 | 1354 / 902172 |
| spawn | 1008 / 600228 | 909 / 402922 | 904 / 426242 |

Unchanged hall-front 1234/694711, gantry 419/65740, crane-call 259/191045, crane-bay 325/233195.
