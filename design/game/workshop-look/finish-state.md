# Workshop finish · 26 December 2026

Resume with [brief](finish-look.md) and [kit](kit.md). Keep the teleporter and slice 0 except for the hall changes below.
1–4. Reviewed on main. Keep shell * (Vector3.FORWARD * .30), all-part visibility, every card on first aim,
   emissive fixture and distant_colours. Test colour and outline at any detail change. Keep the 361-angle
   guard sweep, chip-free tread, 40% nosing, full-distance anchors and the mushroom button.
5. Controls and crane merged at 62f92ba9. Check the independent review of controls and hall when it arrives.
   Keep the approved teleporter, platform controls, lift caps and all aim points.
6. Player fixes merged with main at ccabbba3. Lead reports tests and every-stage green and accepts slate,
   one roller shutter and both rolled rear knees. Measured lit wall S .35, V .32, maximum S .41.
   Lifts and column inserts merged at b02950b4. Hoists and wing hardware in hand. No new player text.
7. Shaped low stands and V4g finish. Known store jaw overlaps are separate. Do not relocate the stands.
8. Door brought forward. Finish cables and truss joints, inspect hall and ceiling, reconcile every kit line.
B612 at 12, 15, 20 and 26. Saira Condensed on plates and cards, Saira Stencil One on steel. Whole aisle numbers.
Keep 8.4 m HIP and 20.6 m ROPE ACCESS. Repeated heading → compact title beside STEP n OF m and goal once.
Keep rows and captions adding numbers or quantities. Procedure buttons wrap. Selection amber → cream. Drawn icons.
[Checklist](../robot-workshop-playtest-checklist.md#workshop-lettering--2026-12-26) has wording. No new player text in 2–5. Lift ↑ and ↓ → kit arrows. Amber for cues and teleporter only.
author_lettering.py after import makes 445 cards on 12 sheets, names at 20 mm, small bank numbers only. Range 14 m.
Keep 25 mm drawer proxies for glow, outline and aim. Hide only enclosed stock with all rays through a real back.
Keep all 167 bay addresses. Move ≤200 mm via author_workshop_blockout.py. Preserve first-rail notches and
the PV stock offsets. S1/S2 by section. Check all aisles against main at both near and distant detail.
## Slice 6 handoff
Keep the lift controls, 13 GLBs, moving carriages and doors from b02950b4. Lead reports seven cases green.
Keep the shelf cargo body fix in wide_elevators_test. Await pictures and full test results.
The 12 supplied hoist GLBs are copied into rig-kit with imports. Each boom uses its drawing size,
including the shared front forks. Return brackets reach the right and rear arms. The clip, hanger
and recall key follow the gate frame. Keep gate, hook, line, controls and prompts game-owned.
Rebuild hoist.py for the turned pivot and tapered arm, refresh hoist_*.glb in rig-kit, import and retest.
Build hip_grip.py and inspect hip_grip.jpg. Fourteen GLBs cover 39 solids at their existing centres.
Use members() for the mapping and local 180° Y turn. Sheet shows locked left and parked right.
Hip is source only. Keep the current drawings until the exports are checked. On integration sweep the
independent pin, lever and finger poses. Verify part, pin, glow and ghost rays on both legs and hip.
Wing shafts, hinge bearings, corner tower, ties, lift header, exit supports, slides and bridge pivots
use the existing drawing envelopes. Check the hip link and apron joints and tower connections next.
Floor stands and store jaws belong to slice 7. No checklist or text changes this turn.
## Cost and verification
Lift and reel detail switches at 12 m with 25 cm hysteresis. Flat diamond strips keep the openings.
Three lengths replace the links at distance and follow the same motor stroke. Profile tests compare
paint, outside bounds and coverage. Keep the two-slot limit across worktrees.
Seven local cases green on supplied exports. gantry_grip, gantry_dressing, access_lift, workshop_surfaces,
rope_access, gantry_layout and wide_elevators. Both Python scripts passed syntax and dry recipe checks only.
Foot stage headless frustum counts with the supplied exports. Remeasure after Blender and check the 760k limit.
Reels, boom steel and brackets cost most on the bridge and jaw cameras. Hangers add one call per visible reel
to keep them out of the aim and glow mesh. All eight usual views unchanged or cheaper in triangles except crane-bay.
View | b02950b4 calls / triangles | Current
---|---:|---:
hall-front | 1174 / 788821 | 1186 / 755493
gantry | 418 / 140240 | 425 / 126080
gantry-deck | 286 / 109963 | 286 / 81611
gantry-floor | 612 / 196776 | 624 / 185568
gantry-joint | 124 / 26034 | 124 / 26126
gantry-jaw | 179 / 40454 | 184 / 50682
gantry-back | 2760 / 1983333 | 2761 / 1960593
rope-station | 338 / 118140 | 341 / 116520
crane-bridge | 331 / 69820 | 343 / 94164
crane-bay | 313 / 276833 | 313 / 276925
lift-call-right | 276 / 267740 | 276 / 242584
lift-call-left | 897 / 798978 | 897 / 798978
lift-call-close | 345 / 259666 | 345 / 259666
lift-panel | 2390 / 1838355 | 2390 / 1838355
