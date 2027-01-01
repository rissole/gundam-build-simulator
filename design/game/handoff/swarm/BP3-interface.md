# BP3 · Bell wall, tubes and hoops

1 January 2027. [Current shift](board.md#current-shift) · [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) · [BP1](BP1-handoff.md) · [drawing](../../../torso/backpack/parts/bell.py) · [assembly](../../../torso/backpack/parts/bell.md). The measurements below began on `swarm/bell-build`. The first two drawings in this handoff are now playable. The cooling banks and hoops remain design work.

## What shipped in the local build

The measured plans below predate implementation. The first 36 wall and seam pieces are in the manual. Each panel seats directly in the plate. The rim tool grips the tongue without the proposed sleeve brace. Feed the screw at the visible socket. The driver then lowers it through the open centre, drives it outwards and releases the panel. Both panel pages point to the missing screw of any clamped panel, including a panel on the other page. Each strip moves 120 mm onto its two fastened panels. The quarter-turn grip stays accessible under the skirt.

`models/boosters/src/bell_driver_check.py` verifies the 434 mm bearing seat and all twelve approaches. At worst one facet penetrates the bearing by 0.0037 mm within the 0.005 mm numerical tolerance. The driver collar clears the sleeve by 5 mm. The shank clears the tube plate by 0.0569 mm. See the [checkpoint](CHECKPOINT.md) for staged evidence. Continue at b5.

## Continue on the same table

Keep `booster_bell_1` on `support:bell_table_1` after Tube plate. Require BP-261 in place, the dowel driven and the crane clear. Use a new chapter after `booster_bell`, before compact Backpack delivery. Indexing is still **90°**, three panel pitches per pull. Each sector must work from more than one stance. Keep the 12 independent within a ring. Save each identity, seated state, unfinished motion and table index. Reserve the platform on the west for b7.

At home the mapping from design metres to world is **(7.87 + X, 0.295 − Z, 2.10 + Y)**. From a registry position (x,y,z) use **(7.87 + x, 0.295 − y, 2.10 − z)**. Apply the deck yaw about the table centre after this. Preserve the registry quaternion and `pose_source` per slot. Heights below are above the floor. Bearings start at world +X towards +Z at home. For sector i = 0…11 the panel and bank centre is 15° + 30°i. Use this angle to place grips, independent of the mesh origin.

Read `assets/boosters/rest/booster-rest.json` by sub, unit and page. Python resolved **168 distinct stock IDs to 47 GLB nodes** across both units. All are registered offline. Promote only unit 1 now. Suffix ranges below follow a double underscore.

| Drawing | Slots for unit 1 | Unit 2 reserved | Manual grouping |
| --- | --- | --- | --- |
| b3 | BP-259 001–012, H-08016 BP001–012 | 013–024, BP013–024 | Two groups of six panel and screw pairs |
| b4 | BP-260 001–012 | 013–024 | Twelve seams |
| b5 | BP-262 001–012, H-08025 BP061–072 | 013–024, BP073–084 | Two groups of six bank and screw pairs |
| b6 | BP-263, BP-264, BP-265 each 001–002. W-10, H-10050, N-10 each BP001–006 | 003–004 per hoop, BP007–012 per fastener | One page per hoop size, eight pieces |

There are 84 new pieces per bell. Offer opposite sectors in pairs on the second build. Preserve the later Swap. The only supplied assembly here is the brazed bank of six tubes and two bars, one welded fabrication. All other fasteners are separate. Keep the first delivery behind b6 until the next slice is ready.

## Original fit findings, both addressed in BP3

1. **The last wall screw faces inside a closed wall.** Its centre is 520.5 mm high. The continuous panel rim reaches 1,638 mm and tongues reach 1,773 mm. A standing eye is 1,630 mm. At the reserved platform centre (6.10, 2.00), even the closest eye is about 1.50 m from the table axis after rail and capsule clearance. At 2.35 m reach the nearest a ray to that head can pass the axis at rim height is 0.964 m, outside the 0.77 m opening. This bound samples the fractional distance t to rim height at 0.0001 intervals. Minimise squared radius (1−t)·0.434² + t·1.50² − t·(1−t)·d² with horizontal distance d limited by reach and the vertical rise 1.1175/t. Keep the game's normal reach and visibility checks.
2. **The head floats.** In the GLB, radial rays on the head's bearing annulus at 4.6 and 6.0 mm, every 15° on each of the twelve panels, hit BP-259 at radii 433.996–434.206 mm. H-08016's underhead plane is 433.50. Move the seating datum to 434.00 mm in the drawing, regenerate the registry and verify contact on the faceted surface. The tip then reaches 450 mm in the plate's 455.5 mm deep radial limit. Keep the vertical H-08025 at r 465.5 mm.

## Handling proposal

- **Panel.** Carry BP-259 two-handed. Grip the outer centre near height 1.14 m. Drop from 450 mm above, foot against the plate. Clip a temporary right-angle driver over the exposed tongue and brace its lower end against the sleeve. Show its outside grip at r 0.80 m, h 1.80 m. Run the shaft down the open centre at r 0.334 m. Feed H-08016 at the visible grip, lower it inside the bore, then extend radially out 100 mm into the foot at h 0.5205 m. A 10 mm radius socket clears the sleeve in a first check. At the first panel, 36 radial rays around the socket, r 334–425.9 mm, missed the GLBs for BP-251, 255–259 and 261. Verify the moving tool and brace. Withdraw before the next panel. Prototype the last panel first. Require the matching screw before releasing the grip or turning. Allow fetching a missing screw. Keep the tool fixed to the bell during a save. No screw sweep here.
- **Seam.** Strip i sits at 30°i between panel i−1 modulo 12 and i. Both screws must hold. Fetch one-handed, aim at the outside centre and press radially inward from 120 mm out. Snap onto both folds. Preserve sector 11 to 0 across the wrap.
- **Bank.** After seams, lower BP-262 two-handed from 160 mm out and 200 mm up. The brazed foot hooks onto the tube seal. Keep both bars aligned with the six holes. Grip the outside of the upper bar or tube bank. Feed H-08025 from 100 mm out and 25 mm above, traverse inward first, then wind down onto the foot at h 544 mm. A ray from r 1.09–1.30 m at standing height to the centreline screw cleared the first panel and bank in four sampled positions. Confirm against the actual collision in play. Keep the 72 passages open.
- **Hoops.** After the banks are secured, bring each half inward 250 mm along its own bisector with both hands. Grip the arc, clear of the lugs. The flare widens upwards. Gravity can slide a loose half towards the neck. Use temporary removable slings hooked into two exposed tongue slots 30° either side of the bisector until both ends are clamped. Check their approach over the bank bars and remove before b7. The small, middle and large hoop centres are at 860, 1,095 and 1,325 mm. First lug bearings are 15°, 75° and 135°, with the second opposite. First half bisector is lug + 90°, second + 270°. At each lug fit W-10 on the positive tangent face, then insert H-10050 along the negative tangent, then wind N-10 from the far face. Keep two independent ends. Centreline samples through the exported lugs found the expected roughly ±18 mm bearing planes. The middle faces stand 0.063 mm proud, worth checking at closure.

## Integration and verification

Use existing chest stock for H-08016, H-10050, W-10 and N-10 and the existing engine H-08025. The offline registry flags the first four for sharing review. Chest H-08016 has an 8 mm head against 6 mm offline. The M10 stack with chest hardware is 2 + 36 + 8 mm under a 50 mm screw. Confirm thread, washer and nut orientation with swapped copies. Reuse the engine hardware model path as in `author_thrust.py`. The six new BP families need aisle 9 stock. Across their ends the halves span 1.292, 1.432 and 1.534 m. Test an upright carry and turn at the aisle exit with the 11.1 kg large half. Use segmented curved collision on mounted parts. Full bounding boxes fill the bore, hide the bank screw and obstruct tool access.

Storage and shared hardware checks can run in parallel with the last-panel driver prototype. Give one owner the bell generator, chapters, recipes and regenerated files. Test a missing screw and reload while held, wrong hoop size, missing washer, loose half, either lug first, quarter-turn with obstruction and access to a deck grip under the completed wall. Confirm each fetch glows, the actual seat or tool goes amber then green when usable, and each retained piece follows the table. Use the page data audit, stage cue walks and targeted real inputs. Verify downstream delivery still starts and loads with the first bell on its table. No game changes, Godot run, rendered inspection or player feedback in this handoff.
