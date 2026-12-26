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
7a. Head, pauldron and hip stores committed at b261b936. Keep positions from W7. Known store jaw overlaps are separate.
8. Hall steel dressed. Check rear walk, ceiling, windows and shutter in pictures. Review 7b separately.
B612 at 12, 15, 20 and 26. Saira Condensed on plates and cards, Saira Stencil One on steel. Whole aisle numbers.
Keep 8.4 m HIP and 20.6 m ROPE ACCESS. Repeated heading → compact title beside STEP n OF m and goal once.
Keep rows and captions adding numbers or quantities. Procedure buttons wrap. Selection amber → cream. Drawn icons.
[Checklist](../robot-workshop-playtest-checklist.md#workshop-lettering--2026-12-26) has wording. No new player text in 2–5. Lift ↑ and ↓ → kit arrows. Amber for cues and teleporter only.
author_lettering.py after import makes 445 cards on 12 sheets, names at 20 mm, small bank numbers only. Range 14 m.
Keep 25 mm drawer proxies for glow, outline and aim. Hide only enclosed stock with all rays through a real back.
Keep all 167 bay addresses. Move ≤200 mm via author_workshop_blockout.py. Preserve first-rail notches and
the PV stock offsets. S1/S2 by section. Check all aisles against main at both near and distant detail.
## Gantry and stores
Lead accepts the rebuilt hoist pivot and hip grip sheet. Round 15 GitHub and pictures pending.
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
## Landing review
lift_landings_test drives W at each vacant stop, returns to the approach, checks E and calls the car.
Both ground floors hold. All four upper stops let the player fall about 1.02 m in 52 ticks. No landing guard.
Proposal only. Add a fixed interlocked gate at each upper edge, opening only for a stopped car level with it.
Keep the call key on the walkway. Hold departure until the threshold clears and the gate closes.
Left 8.4 m rail masks the key centre. Test visible edges of the face within the original reach and aim cone.
The car, door, rails, collision and text stay as before. All six calls work. Independent play still due.
## Shared faces
workshop_paint_test checks CPU triangles within 0.5 mm, same facing, different paint, over 1 cm².
[Blender repairs](../../../game/workshop/tests/kit/blender_faces.txt) gives each local position, extent, paint and area.
It records 310 source patches plus 21 appearances of the same hoist arm ends after fitting. Retire rows as repaired.
Outstanding lift exports include joint bolts, shoes, toe boards, landing ends and underside of shelf feet.
Only the coordinator replaces lift GLBs. Keep generated profiles clear, including post ends and the 200 mm clip.
## Slice 8 and cost
Window and shutter returns, paired cables in the tray runs, cleats and riser boxes. Tapered cheeks at all
60 upper joints and a continuous top chord. Bolt pairs at both ends share the old fastener count.
Only the two hip task lamps skip the rear walk. Check rope-rear in pictures. Keep slate and shutter illumination.
Keep the 12 m switch for stands, lifts and reels and 16 m workbench profiles with all 175 holes.
Headless foot view estimates against b261b936, calls / triangles. Hall-front 1195 / 756429 → 1202 / 758817.
Gantry 429 / 142356 → 434 / 144492. Gantry deck 288 / 96719 → 293 / 98831. Shutter 637 / 208626 → 644 / 211098.
Shared chains with fixed links skipped. Local 1200-tick comparison 295 → 46 µs per follow(), separate from gameplay.
Paint routine fails in 4.32 s on 68 old car and fixed patches. Read-only rebuilt exports pass against the listed repairs.
Passed lift_landings, access_lift, wide_elevators, gantry_layout, gantry_dressing, workshop_surfaces, core_storage
and hangar_shell_clear. The storage case took 61.2 s with another worktree active. Check pictures before accepting.
