# Workshop finish · 26 December 2026

Resume with [brief](finish-look.md) and [kit](kit.md). Keep the teleporter and slice 0 except for the hall changes below.
1–4. Reviewed on main. Keep shell * (Vector3.FORWARD * .30), all-part visibility, every card on first aim,
   emissive fixture and distant_colours. Test colour and outline at any detail change. Keep the 361-angle
   guard sweep, chip-free tread, 40% nosing, full-distance anchors and the mushroom button.
5. Controls and crane merged at 62f92ba9. Read the independent review of these and the hall fixes first on return.
   Keep the approved teleporter, platform controls, lift caps and all aim points.
6. Player fixes merged with main at ccabbba3. Lead reports tests and every-stage green and accepts slate,
   one roller shutter and both rolled rear knees. Measured lit wall S .35, V .32, maximum S .41.
   Lift integration, column inserts and hoist source in hand. See below. No new player text.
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
## Gantry and lift handoff
Keep WALL_FINISH slate, the 21.5 m shutter and two fitted knee solids. No layout edits here.
Rebuild lifts.py before commit. Copy all 13 lift GLBs to game/workshop/assets/rig-kit and import.
The supplied first export still has a fixed chain. The new export leaves the guide channel open for
204 moving links per drive. Game supplies the existing key boxes. Both cars, gates, shelf jaws and
telescoping shoes retain their carriers. The last 600 mm is car travel above the shoe stop.
Left rear ties at wing supports, right ties at lift header. Left front is freestanding on its sole.
No adjacent solid there for a tie across the shaft. Check the new render, especially at the top.
The two main piers now share a recessed threaded shaft, conduits, clips, yellow cover and webs.
## Remaining block shapes seen on gantry-deck or found in its assembly
- Hip grip machine behind the walk. Crosshead, both projecting arms, bearing heads, noses, brackets,
  dowels and four jaw sets (posts, open and closed keepers, bosses, fingers, rods and handles).
- Opening wings. Hinge blocks, left shaft brackets, right corner tower and arms, raised masts and ties.
- Access drives and joints. Finger slides, hip apron, links and rear folding bridge pivots, rope exit west
  post, lift header and its two posts, exit support. Retain accepted rails, stencils and mushroom.
- Rope hoists still use the old visuals. Build hoist.py and review its sheet before mounting reels, keys,
  hangers, davits and rear booms. Check rear reach and shared arms. Gate, line and hook stay game-owned.
- Floor by the gantry. Low stands, store jaws and adjacent rig finishes belong to slice 7.
Extend sweeps before more steel. Check leg and hip work sight lines to parts, pins, ghosts and cues.
## Checks and cost
Python syntax, dry recipes and bounds checked. First export passed vertex envelopes and 30 key rays.
417384 link poses checked offline. Godot slot busy. Import metadata prepared, engine checks pending.
Run access_lift_test, wide_elevators_test, gantry_layout_test, gantry_dressing_test, workshop_surfaces_test,
shelf_storage_test and rope_access_test. Verify the rebuilt meshes and remeasure before acceptance.
Foot stage estimates only. Prior headless totals plus frustum counts from first GLBs and changed primitives.
Real wire, rack teeth and chains raise triangles. No distance cut. Optimise after the rebuilt measurements.
View | ccabbba3 calls / triangles | Estimate
---|---:|---:
hall-front | 1222 / 721265 | 1192 / 794153
gantry | 443 / 88792 | 427 / 147330
gantry-deck | 310 / 61969 | 295 / 117625
crane-bay | 335 / 245375 | 322 / 281567
roller-door | 672 / 174832 | 647 / 246890
lift-call-left / right | 955 / 791580, 310 / 208140 | 940 / 826616, 286 / 276420
lift-call-close | 367 / 228468 | 354 / 263592
lift-panel | 2437 / 1854233 | 2437 / 1880169
rope-station | 360 / 84328 | 347 / 122070
