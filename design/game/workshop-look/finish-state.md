# Workshop finish · 26 December 2026

Resume with [the coordinator brief](finish-look.md) and [kit](kit.md). One slice or half per turn.
Slice 0 and the teleporter are in. The blue hall and lettering painting are approved. Keep hall colours, works, reach, solids and routes.

## In hand and next
1. Lettering implemented and corrected on e8c329f5. First pass a7902d1f passed GitHub routine and review 51845750588
   and every stage 51845750361. Gates, fixed signs and theme fit the hall in those eight views. The lead agreed.
   First pictures showed decimal aisle IDs, grey type, repeated goals, shelves through the panel, tiny names and bright lines.
   The amber arrow also crossed the step panel. Corrections below. Awaiting e8c329f5 and correction pictures and CI.
   Compare both to lettering.jpg, drawers.jpg, aisle.jpg and gantry.jpg. Check gate backs, fixings, plate contrast, stencil wear,
   drawer names and numbers at 1.5 m, lamps, glow, striped floor and spawn instructions. Check on both renderers.
   Independent play and review follow picture checks. No player acceptance of the implementation yet.
2. Prove one glowing drawer with its own 25 mm plain front outline. Fit aisle 2 with S1/S2 including bars. Check both drawer views.
3. Double rails and edged decks. Check leaf clearances and inspect from floor and deck.
4. Remaining storage, bank, card holders and waiting rack. Audit large parts and aim. Rebake sheets when stocking changes.
5. Lift keys, ropes, bench stands and crane. Check the control from 2 m. Leave the working core keys until undo stops naming Back.
6. Gantry feet, braces, bolted joints, hinges and masts. Inspect both levels and posts.
7. Shaped low stands and V4g finish. Check support, stowage and the finished robot hall.
8. Door ribs, cables and truss joints. Inspect hall and ceiling views, then reconcile every kit line.

## Decisions and wording

B612 regular and bold at 12, 15, 20 and 26 on deep slate. Saira Condensed on plates and cards, Saira Stencil One on steel.
Whole numbers on both faces of the ten gates. Cream ink on a darker ground for aisle and shelf signs including FASTENERS.
Baked plate relief stays visible in shadow. Machine engravings retain dark fill. No lighting or hall colour changes.
Floor paint uses flat meshes. 100 mm borders, 120 mm stripes. Mix coloured stripes halfway toward concrete. Keep foot slate.
Solid #202D35 panels. Part name beside STEP n OF m. Removed HUD captions and single rows under goals. Counts stay by goals.
The first goal fits one line. Spawn panel 392 × 315. Arrow slides clear of the panel. Full manual and tracking unchanged.
Run python3 game/workshop/tools/author_lettering.py with GODOT_BIN after import. --check compares the print and region map.
445 cards, one quad per place, one sheet per aisle plus bank and orientation. Pictures from PNGs or projected source meshes.
3:1 small bank cards omit names. 2:1 cards use one 20 mm em, at most two lines. Shortened 17 names only on the cards.
Separate batches keep print out of both contours. Lamps sit alongside.
Cut whole sheets at 14 m to avoid distant shimmer. Smallest measured number 22 mm, about 9 px head-on at 1.5 m, 900p, 75°.
[Checklist](../robot-workshop-playtest-checklist.md#workshop-lettering--2026-12-26) lists wording. Heel pads + foot fitting → Heel fittings.
8.4 m / HIP → 8.4 m HIP. 20.6 m / ROPE ACCESS → 20.6 m ROPE ACCESS. ↑ UP / ↓ DOWN / CALL ↓ → ↑ / ↓ / ↓.
Removed CALL, live lift heights, CORE GUIDE, FRONT ↑, PLATFORM PARKING, 01 / PARTS + WORKBENCHES, 02 / FINAL ASSEMBLY,
02 GANTRY, duplicate HEAVY MODULE, FOOT, LIMB, STRUCTURAL STOCK and the unused LEG PARKING queue sign.
HUD and manual glyphs → drawn icons. Space ↑ / C ↓ → Space up / C down in plain text. No changes to manual steps.

## Evidence
Author --check clean. Named routines passed across runs for hall, pickup, placement, controls, diagrams, orientation, panel,
stage picker, startup and gantry dressing. 864 bank aims, zero misses. Whole-number test covers world text and sheets.
Headless tests check inputs to batches. Dummy renderer cannot read back instance data. Check stand stowage on GitHub.
Foot camera estimates before slice → e8c329f5 → corrections. One call per visible mesh surface or label, two triangles per
nonspace glyph, frustum and distance cuts. Includes new card and parking batches. Excludes old sprites, other MultiMeshes,
occlusion, batching, extra passes and UI. Bay borders also drop from 12 to 2 triangles per strip. Sheets total 6.2 MiB on disk,
about 79 MiB with uncompressed RGBA mipmaps. Actual counters, timing and readability await the lead's pictures and review.

| Camera | Calls | Triangles |
| --- | ---: | ---: |
| hall-front | 1291 → 1238 → 1238 | 696857 → 695979 → 695979 |
| hall-corner | 2242 → 1922 → 1922 | 1035361 → 1033569 → 1033521 |
| gantry | 432 → 423 → 423 | 66656 → 66450 → 66450 |
| aisle | 2480 → 1315 → 1315 | 504728 → 489572 → 489524 |
| drawers | 1724 → 1512 → 1512 | 951154 → 949142 → 949142 |
| crane-call | 277 → 261 → 261 | 192711 → 192441 → 192441 |
| crane-bay | 343 → 327 → 327 | 234889 → 234591 → 234591 |
| spawn | 2056 → 1174 → 1174 | 526264 → 516524 → 516476 |
