# Workshop finish · 26 December 2026

Resume with [the coordinator brief](finish-look.md) and [kit](kit.md). One slice or half per turn.
Slice 0 and the teleporter are in. The blue hall and lettering painting are approved. Keep hall colours, works, reach, solids and routes.

## In hand and next

1. Both halves of lettering implemented. First half a7902d1f pushed by lead. Awaiting pictures beside main and GitHub results.
   Compare to lettering.jpg, drawers.jpg, aisle.jpg and gantry.jpg. Check spawn step panel, sign backs, fixings and sightlines,
   inset bevels, stencil wear, floor arrow and card cutoffs. Inspect numbers from 1.5 m, lamps, glow and aim on both renderers.
   Correct findings before calling this done. Independent play and review follow the pictures. No player acceptance yet.
2. Prove one glowing drawer with its own 25 mm plain front outline. Fit aisle 2 with S1/S2 including bars. Check both drawer views.
3. Double rails and edged decks. Check leaf clearances and inspect from floor and deck.
4. Remaining storage, bank, card holders and waiting rack. Audit large parts and aim. Rebake sheets when stocking changes.
5. Lift keys, ropes, bench stands and crane. Check the control from 2 m. Leave the working core keys until undo stops naming Back.
6. Gantry feet, braces, bolted joints, hinges and masts. Inspect both levels and posts.
7. Shaped low stands and V4g finish. Check support, stowage and the finished robot hall.
8. Door ribs, cables and truss joints. Inspect hall and ceiling views, then reconcile every kit line.

## Decisions and wording

B612 regular and bold at 12, 15, 20 and 26 on deep slate. Saira Condensed on plates and cards, Saira Stencil One on steel.
The ten headers keep their solids. Rack plates move with their supports. Dark cuts have a baked lower glint and upper shadow.
Floor paint uses flat meshes. 100 mm borders, 120 mm aisle stripes, slate foot and petrol legs. Hall palette unchanged.
Run python3 game/workshop/tools/author_lettering.py with GODOT_BIN after import. --check compares the print and region map.
445 cards, one quad per place, one sheet per aisle plus bank and orientation. Pictures from PNGs or projected source meshes.
3:1 small bank cards omit names. 2:1 cards include them. Separate batches keep print out of both contours. Lamps sit alongside.
Cut whole sheets at 14 m to avoid distant shimmer. Smallest measured number 22 mm, about 9 px head-on at 1.5 m, 900p, 75°.
[Checklist](../robot-workshop-playtest-checklist.md#workshop-lettering--2026-12-26) lists wording. Heel pads + foot fitting → Heel fittings.
8.4 m / HIP → 8.4 m HIP. 20.6 m / ROPE ACCESS → 20.6 ROPE ACCESS. ↑ UP / ↓ DOWN / CALL ↓ → ↑ / ↓ / ↓.
Removed CALL, live lift heights, CORE GUIDE, FRONT ↑, PLATFORM PARKING, 01 / PARTS + WORKBENCHES, 02 / FINAL ASSEMBLY,
02 GANTRY, duplicate HEAVY MODULE, FOOT, LIMB, STRUCTURAL STOCK and the unused LEG PARKING queue sign.
HUD and manual glyphs → drawn icons. Space ↑ / C ↓ → Space up / C down in plain text. No changes to manual steps.

## Evidence

Author check clean. Named routine cases passed across runs for hall, pickup cues, trolley lamps, diagrams, panel, stage picker,
startup, gantry dressing, ropes and platform. 864 full-bank aims, zero misses. Glow and pickup contours kept their mesh counts.
Headless tests check inputs to batches. Dummy renderer cannot read back instance data. Check stand stowage on GitHub.
Foot camera estimates before slice → a7902d1f → second half. One call per visible mesh surface or label, two triangles per
nonspace glyph, frustum and distance cuts. Includes new card and parking batches. Excludes old sprites, other MultiMeshes,
occlusion, batching, extra passes and UI. Bay borders also drop from 12 to 2 triangles per strip. Sheets total 6.7 MiB on disk,
about 79 MiB with uncompressed RGBA mipmaps. Actual counters, timing and readability await the lead's pictures and review.

| Camera | Calls | Triangles |
| --- | ---: | ---: |
| hall-front | 1291 → 1240 → 1238 | 696857 → 696167 → 695979 |
| hall-corner | 2242 → 1945 → 1922 | 1035361 → 1033751 → 1033569 |
| gantry | 432 → 423 → 423 | 66656 → 66500 → 66450 |
| aisle | 2480 → 1586 → 1315 | 504728 → 491986 → 489572 |
| drawers | 1724 → 1642 → 1512 | 951154 → 951116 → 949142 |
| crane-call | 277 → 263 → 261 | 192711 → 192489 → 192441 |
| crane-bay | 343 → 329 → 327 | 234889 → 234659 → 234591 |
| spawn | 2056 → 1310 → 1174 | 526264 → 517010 → 516524 |
