# Workshop finish · 26 December 2026

Resume with [brief](finish-look.md) and [kit](kit.md). Slice 0 and teleporter are in. Keep approved blue hall, lighting and works.

## In hand and next
1. Lettering reviewed and fixed. The lead confirmed signs, cards, drawers and step panel fit the paintings at 614f109f.
   Independent verdict “merge after fixes”. Lead fixes below merged with aisle 2 at 0bd76843. Keep them.
2–3. Batch 20 combines main, storage corrections a2d7e1ff and gantry corrections 4a9e7943. Both original reviews
were “merge after fixes”. **First next turn** handle the batch pictures, tests, every-stage check and independent
recheck. Check tall stock from both ends, paired right end, floor view and gantry-deck, then the slice 4 results.
4. West storage in hand. Next finish aisles 1 (foot_1 and leg_drives), 3 (hip_1 and core_shell), 4 (hip_2).
   Keep neighbours and whole-build rest heights. Audit the oversized stock in kit.md before fitting. Preserve the
   open FA-100 tips, find room for the PV panels and long arms, retire the last old boxes and rebake compact cards.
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
[Checklist](../robot-workshop-playtest-checklist.md#workshop-lettering--2026-12-26) records wording. No new text in slices 2–4.
Run author_lettering.py with GODOT_BIN after import. 445 cards on 12 sheets. One 20 mm em for names, up to two lines.
Small bank cards omit names. Smallest number 22 mm, about 9 px at 1.5 m, 900p, 75°. Sheets cut off at 14 m.
Floor borders 100 mm, stripes 120 mm. Muted colours mixed halfway toward concrete, foot stays slate.

## Aisle 2 and gantry
Aisle 2 (foot_2 and core_works) uses the S1/S2 kit in assets/rig-kit. Keep the invisible 25 mm contact proxy for
outline and glow. Shorter blank d row keeps the bottom centre at .4. One 1.185 m end pressing spans a paired run.
Never cull end stands, exposed tips, tall loads or high views. Only hide enclosed stock if all corner rays cross
one real continuous sheet. FA-101 switches across aisles. FA-100-A must stay drawn over the mouth.
The shelf pickup stays at the opening. Keep sightlines, reach and solids. 919 right, 13 wrong of 980 in aisle 2.
Gantry 4a9e7943 keeps all solids, transforms and handrails including their old crossing. Lower rails and sockets
start 800 mm from the west axle, right wings uncut. All four pass 361 angles with 5 mm clearance. Check finish 5
grating both sides, 40% slab nosing and anchor relief through 10 m. 419/65740 floor, 288/45577 deck.

## Storage 4a · compared with 4a9e7943
Aisles 5 (limbs_torso and legs), 6 (head), both end bays, fasteners and waiting rack. Same family arrays, stock,
692 authored solids and stand places. Max move 200 mm. Harness stands through an open top. Check the low shelf under
LG-510, the two head panels, SH-110 at the posts, lamps by the small bank pulls and the rack mats in pictures.
Stored shell back position used to scale the world position by .3 too. Apply the offset in shell space. The expanded
sightline check failed on the false backs in both hip aisles and core_shell. Test card centres and part aims separately.
First look at printed centres 437/437. Grid of 28 looks × 154 stocked shelves in core_storage_test against main
4da5fc16. Correct 3160 → 4018, wrong 152 → 78. Every section improved. Keep thresholds by section and aisle 2 total.
3.2 m batches on costly rows. Swap detail at 3.4–3.6 m. Check transitions in play. Never change the card, glow or solid.
Headless frustum estimates in foot, calls/triangles. Count surfaces, labels and storage batches by actual bounds.
Other MultiMeshes, UI, batching and extra passes excluded. GPU cost unknown. All 18 views within 5%.
Hall-front 1238/697663, hall-corner 1795/1006679, spawn 763/368798, aisle 833/378296, drawers 1356/888660.
Aisle-limbs 612/260370, aisle-head 471/195122, deep-legs 150/79746. Hardware 858/470476, close 685/380914.
Core-rack 1262/806390. Gantry, both deck views, crane-call, crane-bay, foot-rig-front and wall-foot-bay-east flat.
Passed core_storage, parts_hall, targeting_candidates, manual_pickup_cue, deep_aisles_input, deep_aisles_longest_input,
parts_trolley_input, shelf_storage, crane_ride_clearance, empty_stands, layout and lettering --check. Walking pair
75.8 s, crane and empty stands 135.1 s incl 104.3 s building fixtures. Both groups exceeded the 60 s warning.
