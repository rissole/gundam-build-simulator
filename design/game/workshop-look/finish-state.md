# Workshop finish · 26 December 2026

Resume with [brief](finish-look.md) and [kit](kit.md). Keep approved blue hall, lighting, slice 0 and teleporter.
1. Lettering reviewed and fixed. Lead accepted signs, drawers, cards and panel at 614f109f. Fixes merged at 0bd76843.
2–3. On main. Keep shell * (Vector3.FORWARD * .30) and all-part visibility checks. Scaling the world
   position lost 243 of 1404 front views. Keep guard relief over 361 angles, chip-free tread and underside,
   40% slab nosing, full-distance foundation nuts and the accepted mushroom button.
4. All storage fitted. 4a in batch 21 review. 4b merged at 998e5982, pictures, tests, stage check and review
   pending. Handle findings first next turn. Keep equipment_fixture.gd's emissive argument.
   All 437 cards on first aim. Shelf grid 4050/4312 right, 24 wrong (main 3160 and 152). Hip 1 711/756
   and all eight offsets, Hip 2 445/476 with zero wrong. Keep section and fit checks.
5. Controls and crane implemented on 998e5982. Awaiting pictures, tests and independent play review.
   Check console from 2 m, platform switches, bridge from below and deck, rope, lift and bench.
   Ground console is the approved teleporter. Kept working platform tilt, key centres, symbols and routes.
   No operating decision needed. Leave core keys until undo stops naming Back.
6. Gantry feet, braces, bolted joints, hinges and masts. Inspect both levels and posts.
7. Shaped low stands and V4g finish. Known store jaw overlaps are separate. Do not relocate the stands.
8. Door ribs, cables and truss joints. Inspect hall and ceiling views, then reconcile every kit line.
## Decisions
B612 at 12, 15, 20 and 26. Saira Condensed on plates and cards, Saira Stencil One on steel. Whole aisle numbers.
Keep 8.4 m HIP and 20.6 m ROPE ACCESS. Repeated heading → compact title beside STEP n OF m and goal once.
Keep rows and captions adding numbers or quantities. Procedure buttons wrap. Selection amber → cream. Drawn icons.
[Checklist](../robot-workshop-playtest-checklist.md#workshop-lettering--2026-12-26) has wording. No new player text in 2–5. Lift ↑ and ↓ → kit arrows. Amber for cues and teleporter only.
author_lettering.py after import makes 445 cards on 12 sheets, names at 20 mm, small bank numbers only. Range 14 m.
Keep 25 mm drawer proxies for glow, outline and aim. Hide only enclosed stock with all rays through a real back.
Same 167 bay addresses and neighbours plus one empty foot bay. Units, stands, stock and build rest levels unchanged.
Move places ≤200 mm through author_workshop_blockout.py. Turn upper plates, separate PV-521/510, keep FA-100 tips
in open notches. Shift PV-205/502 forward under lips. Ignore back-facing bins. Test all sections against main.
S1/S2 repeated by section, costly rows by 2.4 m. At 2.4–2.6 m swap to simple profiles with the same cards and cues.
Waiting rack uses S1 decks and custom frame for 23 pickups. Adapted backs, pads, brackets and stops to stock.
## 5 checks and cost
No C2 models in workshop output. Reused rig keys and ride meshes. Scripted fitted parts with RigBuilder.
Shared profiles simplify beyond 4.25 m (bridge and trolley 7.75 m). No new lights. Check detail changes in play.
gantry_dressing tests both profiles along trolley travel and control sweeps. crane_controls checks spreader,
hook, caps and route sight lines. Both passed with gantry_layout, workshop_surfaces, wide_elevators, crane_ride,
crane_gantry, crane_ride_clearance, access_lift, mobile_platform, rope_access and parts_hall. Slowest case 14.2 s.
Foot headless frustum estimate, calls/triangles including storage batches, excluding UI and extra passes.
Calls flat or down. Extra webs, drum, fasteners and wheels cost up to 4.3% more triangles at crane-bridge.

View | 998e5982 | 5 | View | 998e5982 | 5
---|---:|---:|---|---:|---:
hall-front | 1238/697663 | 1195/698765 | lift-panel | 2426/1785979 | 2375/1786169
hall-corner | 1759/1002651 | 1680/1004565 | lift-call-right | 302/195762 | 300/196586
gantry | 419/65740 | 417/65716 | aisle-foot-1 | 523/321298 | same
aisle | 546/345148 | same | aisle-foot-2 | 496/308646 | same
drawers | 1301/879450 | 1253/878386 | aisle-hip-1 | 561/401170 | same
crane-call | 259/191045 | 257/191737 | aisle-hip-2 | 507/289016 | 507/289028
crane-bay | 325/233195 | 322/233385 | aisle-limbs | 453/216622 | 453/216634
spawn | 573/333172 | 573/333184 | aisle-head | 337/160046 | 337/160058
deck | 400/152832 | 363/153036 | shelf-hip-1 | 1455/874708 | 1431/874188
gantry-deck | 288/45577 | 286/45789 | deep-foot-1 | 150/62770 | same
gantry-floor | 644/111250 | 625/112768 | deep-core | 186/84024 | same
foot-rig-front | 533/296003 | 483/295091 | deep-shell | 172/82332 | same
crane-console-2m | 137/41264 | 135/41400 | deep-legs | 136/62834 | same
crane-platform-controls | 301/82084 | 286/82894 | hardware-bank | 599/469314 | same
crane-bridge | 319/29416 | 307/30680 | hardware-bank-close | 481/380580 | same
crane-bridge-deck | 159/55058 | 159/56990 | bench-stand | 158/128560 | 122/133108
rope-station | 344/65522 | 342/67086 | wall-foot-bay-east | 30/51132 | 28/51660
lift-call-left | 914/737872 | 900/738432 | core-rack | 960/778720 | 948/778472
lift-call-close | 361/220112 | 361/220824 |  | |
