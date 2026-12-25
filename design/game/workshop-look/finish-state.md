# Workshop finish · 26 December 2026

Resume with [the coordinator brief](finish-look.md) and [kit](kit.md). Work one slice or half at a time.
The blue hall and lettering painting are approved. Slice 0 and the teleporter are in. Keep hall colours, works, reach, solids and routes.

## In hand and next

1. Lettering, first half implemented. Awaiting all lead pictures beside main and GitHub results.
   Compare to lettering.jpg and aisle.jpg. Inspect spawn, shelf and rack fixings, both faces, occlusion and distance cutoffs.
   Check number and name legibility at 1.5 m, the first step at spawn, controls on both renderers and plate depth.
   Correct the pictures' findings before calling this done. Then finish drawn icons, card sheets and floor paint.
   Check wear on stencils and the impression of engraving. The current letters are surface print, with physical rims and fixings on plates.
   Independent play and review follow the picture pass. No player acceptance of the implementation yet.
2. Prove one glowing drawer with the 25 mm plain front outline. Fit aisle 2 including bars. Inspect both drawer views.
3. Double rails and edged decks. Check leaf clearances and inspect from floor and deck.
4. Remaining storage, bank, cards and waiting rack. Audit large parts and aim.
5. Lift keys, ropes, bench stands and crane. Check the control from 2 m. Leave the working core keys until undo stops naming Back.
6. Gantry feet, braces, bolted joints, hinges and masts. Inspect both levels and posts.
7. Shaped low stands and V4g finish. Check support, stowage and the finished robot hall.
8. Door ribs, cables and truss joints. Inspect hall and ceiling views, then reconcile every kit line.

## Decisions and wording

B612 regular and bold at 12, 15, 20 and 26 on deep slate. No system fallback. Saira Condensed on plates and cards,
Saira Stencil One on steel. The kit already uses #5D6A78. Gate posts bolt to rack caps outside the clear aisle.
The ten headers retain their original solids. Rack plates inherit the actual support's motion and visibility.
Small print falls away below about three pixels at 900p, never nearer than 4 m. Lamps moved alongside pulls and signs.
[Checklist](../robot-workshop-playtest-checklist.md#workshop-lettering--2026-12-26) records the complete text changes.
Heel pads + foot fitting → Heel fittings. 8.4 m / HIP → 8.4 m HIP. 20.6 m / ROPE ACCESS → 20.6 ROPE ACCESS to match manual directions.
↑ UP / ↓ DOWN / CALL ↓ → ↑ / ↓ / ↓. Removed CALL, live lift heights, CORE GUIDE, FRONT ↑ and PLATFORM PARKING.
Removed 01 / PARTS + WORKBENCHES, 02 / FINAL ASSEMBLY, 02 GANTRY, duplicate HEAVY MODULE, FOOT, LIMB,
STRUCTURAL STOCK and the unused LEG PARKING queue sign. No new instructions or changes to manual steps.

## Evidence

Layout generator and --check agree, 692 solids, 85 frames, six known zone findings. Named routine checks passed across runs.
Manual, stage picker, startup, part storage, trolley lamps, deep aisle carry, stowing and restoring plates, lift, mobile platform,
leg controls, gantry fronts and dressing, player axes. Cold stage setup and an early serial group exceeded 60 s.
Use run_regressions.py --jobs 1 for one Godot. No rendered result, frame timing or independent review yet.
Headless foot scene estimates for cameras.json. Before → after, one call per visible mesh surface or label and two triangles
per nonspace glyph, with frustum and distance cuts. Excludes occlusion, batching, extra passes, sprites, MultiMeshes and UI.
Actual renderer counters still needed before merge.

| Camera | Calls | Triangles |
| --- | ---: | ---: |
| hall-front | 1291 → 1240 | 696857 → 696167 |
| hall-corner | 2242 → 1945 | 1035361 → 1033751 |
| gantry | 432 → 423 | 66656 → 66500 |
| aisle | 2480 → 1586 | 504728 → 491986 |
| drawers | 1724 → 1642 | 951154 → 951116 |
| crane-call | 277 → 263 | 192711 → 192489 |
| crane-bay | 343 → 329 | 234889 → 234659 |
| spawn | 2056 → 1310 | 526264 → 517010 |
