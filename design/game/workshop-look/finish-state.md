# Workshop finish · 26 December 2026

Resume with [brief](finish-look.md) and [kit](kit.md). Keep approved blue hall, lighting, slice 0 and teleporter.
1. Lettering reviewed and fixed. Lead accepted signs, drawers, cards and panel at 614f109f. Fixes merged at 0bd76843.
2–3. Batch 20 merged. Keep the recheck fix in e909749a. The offset is shell * (Vector3.FORWARD * .30).
   Scaling the world position made false backs in aisle 3. The all-part check used to miss 243 of 1404 views.
   Gantry 4a9e7943 keeps solids, controls, transforms and old handrails. Lower rails clear both fixed guards
   through 361 angles. Keep finish 5 chip-free both sides, 40% slab nosing and full-distance foundation nuts.
4. West aisles, end stands, bank and waiting rack committed at 146efb42 and merged at e909749a.
   Aisles 1, 3, 4, leg drives, core shell and annex rack now fitted. No aisle left. First next turn handle 4a
   pictures, tests, stage check and independent review, then 4b results. Inspect end returns, FA-100 tips,
   upper plates, Hip 2 arm racks and rear panels, rack mats and bank lamps. Visual approval still pending.
5. Lift keys, ropes, bench stands and crane. Check controls at 2 m. Leave working core keys until undo stops naming Back.
6. Gantry feet, braces, bolted joints, hinges and masts. Inspect both levels and posts.
7. Shaped low stands and V4g finish. Known store jaw overlaps are separate. Do not relocate the stands.
8. Door ribs, cables and truss joints. Inspect hall and ceiling views, then reconcile every kit line.

## Decisions
B612 at 12, 15, 20 and 26. Saira Condensed on plates and cards, Saira Stencil One on steel. Whole aisle numbers.
Keep 8.4 m HIP and 20.6 m ROPE ACCESS. Repeated heading → compact title beside STEP n OF m and goal once.
Keep rows and captions adding numbers or quantities. Procedure buttons wrap. Selection amber → cream. Drawn icons.
[Checklist](../robot-workshop-playtest-checklist.md#workshop-lettering--2026-12-26) has wording. No new player text in 2–4.
author_lettering.py after import makes 445 cards on 12 sheets, names at 20 mm, small bank numbers only. Range 14 m.
Keep 25 mm drawer proxies for glow, outline and aim. Hide only enclosed stock with all rays through a real back.
Same 167 bay addresses and neighbours plus one empty foot bay. Units, stands, stock and build rest levels unchanged.
Move places ≤200 mm through author_workshop_blockout.py. Turn upper plates, separate PV-521/510, keep FA-100 tips
in open notches. Shift PV-205/502 forward under lips. Ignore back-facing bins. Test all sections against main.
S1/S2 repeated by section, costly rows by 2.4 m. At 2.4–2.6 m swap to simple profiles with the same cards and cues.
Custom pieces include open-top plinths and backs for tall stock, rail-end stiles, sill packing, arm card shoes,
lean rails, padded stops and brackets. Cut S1/S2 pressings, shelves and bars to fit paired ends, corners and plinths.
Waiting rack uses S1 decks but custom posts, ties, shoes, mats and stops to preserve its pitch and 23 pickups.
Strips, cards, gates and cue lamps are scripted to suit print and lighting. Keep pickup shapes separate from the visible furniture.

## 4b checks
All 437 stocked cards on first aim. Zero hidden in 1404 front views. Shelf grid 4050/4312 right, 24 wrong
(main 3160 and 152). Hip 1 711/756 right, 3 wrong and all eight offset probes. Hip 2 445/476, none wrong.
Aisle 2 stays 919/980 with 13 wrong. Keep the independent thresholds and the all-bay fit checks.

Passed core_storage, parts_hall, orientation, deep_aisles_input, deep_aisles_longest_input, parts_trolley_input,
manual_pickup_cue, targeting_candidates and shelf_storage. Layout and lettering --check passed.
Crane_ride_clearance (12.1 s) and empty_stands (21.9 s) passed. Full group 130.8 s over 60 s warning,
including 96.4 s in three fixture builders. Core_storage 24.1 s, parts_hall 7.3 s.
Headless foot frustum estimates. Calls/triangles from mesh surfaces, labels and storage batches.
Excludes UI, other instancing and extra passes. Only deep-shell triangles rise (+3.3%, new repeated fittings).

View | e909749a | 4b | View | e909749a | 4b
---|---:|---:|---|---:|---:
hall-front | 1238/697663 | same | aisle-hip-1 | 783/403084 | 561/401170
hall-corner | 1795/1006679 | 1760/1002731 | aisle-hip-2 | 711/330146 | 507/289016
gantry | 419/65740 | same | aisle-limbs | 612/260370 | 453/216622
aisle | 833/378296 | 546/345148 | aisle-head | 471/195122 | 337/160046
drawers | 1356/888660 | 1301/879450 | deep-foot-1 | 182/66066 | 150/62770
crane-call | 259/191045 | same | deep-core | 269/112712 | 186/84024
crane-bay | 325/233195 | same | deep-shell | 302/79700 | 172/82332
spawn | 763/368798 | 573/333172 | deep-legs | 150/79746 | 136/62834
deck | 400/152832 | same | hardware-bank | 858/470476 | 599/469314
gantry-deck | 288/45577 | same | hardware-bank-close | 685/380914 | 481/380580
foot-rig-front | 533/296003 | same | wall-foot-bay-east | 30/51132 | same
aisle-foot-1 | 773/361316 | 523/321898 | core-rack | 1262/806390 | 960/778720
aisle-foot-2 | 773/353286 | 496/308646 |  | |
