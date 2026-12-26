# Workshop finish · 26 December 2026

Resume with [brief](finish-look.md) and [kit](kit.md). Keep the teleporter and slice 0 except for the hall changes below.
1–4. Reviewed on main. Keep shell * (Vector3.FORWARD * .30), all-part visibility, every card on first aim,
   emissive fixture and distant_colours. Test colour and outline at any detail change. Keep the 361-angle
   guard sweep, chip-free tread, 40% nosing, full-distance anchors and the mushroom button.
5. Controls and crane merged at 62f92ba9. Check the independent review of controls and hall when it arrives.
   Keep the approved teleporter, platform controls, lift caps and all aim points.
6. Player fixes merged with main at ccabbba3. Lead reports tests and every-stage green and accepts slate,
   one roller shutter and both rolled rear knees. Measured lit wall S .35, V .32, maximum S .41.
   Lifts and column inserts merged at b02950b4. Hoists, bolted struts and wing hardware merged at 49c536cf.
7a. Head, pauldron and hip stores in hand. Keep positions from W7. Known store jaw overlaps are separate.
8. Door brought forward. Finish cables and truss joints, inspect hall and ceiling, reconcile every kit line.
B612 at 12, 15, 20 and 26. Saira Condensed on plates and cards, Saira Stencil One on steel. Whole aisle numbers.
Keep 8.4 m HIP and 20.6 m ROPE ACCESS. Repeated heading → compact title beside STEP n OF m and goal once.
Keep rows and captions adding numbers or quantities. Procedure buttons wrap. Selection amber → cream. Drawn icons.
[Checklist](../robot-workshop-playtest-checklist.md#workshop-lettering--2026-12-26) has wording. No new player text in 2–5. Lift ↑ and ↓ → kit arrows. Amber for cues and teleporter only.
author_lettering.py after import makes 445 cards on 12 sheets, names at 20 mm, small bank numbers only. Range 14 m.
Keep 25 mm drawer proxies for glow, outline and aim. Hide only enclosed stock with all rays through a real back.
Keep all 167 bay addresses. Move ≤200 mm via author_workshop_blockout.py. Preserve first-rail notches and
the PV stock offsets. S1/S2 by section. Check all aisles against main at both near and distant detail.
## Gantry and stores
Lead accepts the rebuilt hoist pivot and hip grip sheet. Seven tests passed on round 14, GitHub and pictures pending.
Keep the 13 lift and 12 hoist GLBs, moving carriage, chain, gates, game-owned hook and line, and shelf cargo fix.
Keep the column drives, wing shafts, hinges, exit supports, slides, header and bridge pivots inside the existing solids.
All 39 hip grip members now use the 14 exports from hip_grip.py. Inspect both hands at gantry-jaw and gantry-deck.
The four ribbed grips under the arms are manual levers for the locking pins. Cheeks seat their pivots.
Silver locating dowels on the bearing noses are separate. Right bosses, fingers and closed keepers turn 180°.
Keep the 32 mm keeper bore on the pin axis. Check the hip link, apron and tower joints in pictures.
The 18 low posts use S2 feet, sockets, welded knees and rubber pads. The baseplate bears flat.
The remaining ball seats are level under the current horizontal stock faces. Seven recessed skids tie the feet.
Use store ids and post sizes and spacing only. Keep stowage on EmptyStands, including the 4 mm floor ties.
Keep the existing welded HipRigLook rack, its rail pads and gusseted cradle. No new route or collision shape.
Neutral primer on stand-ins only. Follow the chest and arm designs for final models. No player text changes.
7b next. Check the thigh and LG-512 supports and pad finishes on the remaining crane stores. No new robot shapes.
## Slice 8 estimate
Keep the shutter and 22 ribbed bays. Finish returns at windows and door guides in the existing sheet batch.
Give the six trusses shaped gussets and fasteners at upper and lower joints. Reuse the frame and bolt batches.
Connect trays to the boxes with bundled cable, drops, bends and clips. Split by wall for culling.
Allow 2–4 extra calls at hall-front, 6–10 across the hall, mostly cables. Check hall-nw and hall-ceiling.
## Cost and verification
Keep the 12 m detail switch for stands, lifts and reels. At 16 m the workbenches retain all 175 holes,
their steel backing and the original surfaces. Skip only bore walls and chamfers, saving 12,600 triangles each.
Two Godots at most across all worktrees. Use pgrep -x Godot before launch.
Final gantry_grip, gantry_dressing, gantry_layout and workshop_surfaces passed in 21.5 s.
The 101 poses include the manual glow on all four handles. Launch foot because orientation hides the hall.
hip_rig_look and empty_stands passed before the floor ties. Stage setup exceeded the 60 s warning.
gantry_dressing checks each finished skid up, half down and stowed. Pictures and independent review still due.
Foot frustum estimates. Extra calls come from one skid per visible store. The full grip adds 15,060 triangles.
View | 49c536cf calls / triangles | Current
---|---:|---:
hall-front | 1190 / 757293 | 1195 / 756429
gantry | 429 / 127296 | 429 / 142356
gantry-deck | 288 / 81659 | 288 / 96719
gantry-floor | 628 / 187368 | 628 / 202428
gantry-jaw | 184 / 51266 | 184 / 64498
stands-head | 425 / 283104 | 430 / 297680
stands-pauldron | 339 / 168488 | 342 / 174268
rack-waist-bearing | 828 / 594360 | 828 / 594360
hall-corner | 1686 / 1082319 | 1693 / 1100103
