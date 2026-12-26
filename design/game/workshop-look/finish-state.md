# Workshop finish · 26 December 2026

Resume with [brief](finish-look.md) and [kit](kit.md). Keep the teleporter and slice 0 except for the hall changes below.
1. Lettering reviewed and fixed. Lead accepted signs, drawers, cards and panel at 614f109f. Fixes merged at 0bd76843.
2–3. On main. Keep shell * (Vector3.FORWARD * .30) and all-part visibility checks. Scaling the world
   position lost 243 of 1404 front views. Keep guard relief over 361 angles, chip-free tread and underside,
   40% slab nosing, full-distance foundation nuts and the accepted mushroom button.
4. Dressed storage merged with reviewed fixes at 62f92ba9. Keep the emissive fixture, every card on first
   aim and core_storage_test distant_colours. Match outline and colour at any change of detail, with a test.
5. Controls and crane merged at 62f92ba9. Lead running pictures, tests, stage check and independent review.
   Check findings on return. Keep the approved teleporter, platform controls, lift caps and all aim points.
6. Interrupted by [player findings](../robot-workshop-playtest-checklist.md#hall-and-gantry-in-play--2026-12-26).
   Wall, roller door and two rear knees ready for pictures. Lift models need Blender, review, then integration.
   Next, finish feet, bolted joints, hinges and masts. Extend travel sweeps before fitting new steel. Check
   sight lines from each leg and hip to pins, parts, cues and ghosts. No changes to accepted machines.
7. Shaped low stands and V4g finish. Known store jaw overlaps are separate. Do not relocate the stands.
8. Door brought forward. Finish cables and truss joints, inspect hall and ceiling, reconcile every kit line.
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
## Hall and gantry corrections on 62f92ba9
The player wants darker blue-grey. This supersedes the earlier wall colour. No new player text.
hangar_dressing.gd WALL_FINISH switches between slate (default), grey and blue. Softer ribs, neutral light.
Shader sampling of the default gives lit S 0.341, V 0.332 and max S 0.398. Await hall-front.json wall_hsv
for each paint. Measure the saved frame against a second wall mask. Require above_045 zero, lit_mean_s
0.30–0.38, lit_mean_v below 0.45 for the selected finish. Review separation from frame, storage and floor.
Single 21.5 m wide shutter, 51 repeated rolled slats, hood, seal, guides and drive within the old door solid.
Two pitched I sections on fitted solids replace eight stair blocks via author_workshop_blockout.py.
No other stair approximations found on the gantry. Keep both rear feet in gantry-back and inspect roller-door.
models/workshop/lifts.py reads workshop-layout.json. Run Blender for 13 GLBs and output/lifts.jpg.
Each fixed set mounts on the lift, each car on its deck, each carriage on GuideCarriageFrame in guide order.
The car rises 0.6 m above the final carriage origin. Gate visibility remains per side, reverse the right top
entry. Replace only the visuals, including shelf jaws. Keep slice 5 controls, preview proxies are not exported.
Python syntax and dry run of recipes passed. No Blender build or in-game lift replacement yet.
## Checks and cost
Passed gantry_layout, gantry_dressing, workshop_surfaces, wide_elevators, hangar_shell_clear, crane_gantry,
crane_ride_clearance, gantry_fronts, gantry_grip, rope_access, access_lift, stage_fixtures. Blockout check
byte-identical with six known zone violations. look_shots checked both new camera places and hall-front.
Foot stage headless estimates with shell transforms. Calculated final 100 six-sided studs/rollers by hand
after the tests. Recheck hangar_shell_clear and real GPU counts on GitHub. Extra geometry is in the shutter and knees.

View | 62f92ba9 draws / tris | Current draws / tris
---|---:|---:
hall-front | 1223 / 720209 | 1222 / 721265
gantry | 444 / 87736 | 443 / 88792
gantry-deck | 308 / 61257 | 310 / 61969
crane-bay | 335 / 245205 | 335 / 245375
aisle | 553 / 357556 | same
spawn-hud | 582 / 345466 | same
roller-door | 673 / 173776 | 672 / 174832
gantry-back | baseline | −4 draws, +346 triangles
