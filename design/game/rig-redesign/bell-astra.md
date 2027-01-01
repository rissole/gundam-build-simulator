# Bell turnover hardware · model brief for a later commissioned run

This brief is self-contained. Don't open AGENTS.md skills, workshop state or other docs unless named here. No launch or publishing authority comes with this file. Use the assigned checkout, slot and quota stop. Build only the captive crane attachment for one nozzle bell, including the short roll control. There is one reusable attachment. No bell geometry, operator platform, floor cradle, inventory, shared kit or game edits.

## Form

A compact industrial ring on two long cheek plates, open at the front so the rider sees the near jaw and the rim passing below. Heavy slate weldments, deep-slate gussets and bearing covers, steel guides, graphite rubber against painted metal. Safety yellow at moving locks and hand contact edges. Black grips. Green and red lenses on four contacts. No lettering. Expose each powered stroke through a guide slot. Add reliefs around the trunnion hubs and a return path for the short hoses. Keep the mouth visibly hollow. No unsupported pieces or floating lights.

## Datums and parts

Blender metres, X east, Y north, Z up. Export GLB with workshop coordinates (X,Z,−Y). Root at the gimbal pivot. In the machined bell frame the pivot is (0,0,−.655), so a part at bell Z = −1.445 is at local −.790 relative to the pivot. Bearings increase from +X to +Y. Dimensions here include covers and bolt heads. The held load is a flared hollow body from local Z −.875 to +.895 at radius ≤.862. The neck faces upward in the unrotated model. Its lip's thickest radius is .858. No fake solid filling the centre.

| Node family | Qty and suffixes | Finish, motion and placement |
| --- | --- | --- |
| Bridge | 1 | Slate, fixed. Top at local +1.60. Four bare steel pads at (±.70, ±.35, 1.60), 100 mm square. Keep clear for straight vertical cable drops |
| Slew | 1 | Steel bearing under bridge. Rotates about Z at pivot, carrying both axes below |
| Rake | 1 | Bolted slate gimbal on Slew. Trims about new Y. Keep hanging uprights outside the rotating load. Use a hollow yoke and stub bearings |
| Roll | 1 | Rotates about new X. Trunnion centres X ±1.045. Two stiles join their hubs to opposite sides of the collar. No through axle |
| Collar | 1 | Welded to Roll, annular bore radius .880 to outside .940, bell Z −1.505 to −1.445. At least 60 sides so open bore flats stay beyond .878 |
| Slide | 4, 0–3 | At 0°, 90°, 180°, 270° on Collar. Yellow noses, paired steel guides, inward slide .055. Tip moves r.880 to .825. Keep the mechanism within the outside radius |
| PadNear and PadFar | 4 pairs, 0–3 | Split blade on each Slide. Tangential width .032. Enter between bell Z −1.496 and −1.471. Spread .004 each way onto lips at −1.500 and −1.467. Contact strips span r.848–.851, width .032. No part of an opened jaw remains inside r.880 |
| Lock and Lens | 4 each, 0–3 | Separate keyed catches behind the slide shoulders, yellow lock, green or red lamp. Keep the lenses on the rider-facing side of the housing |
| Sector, Pins and Hub | 1 control, 3 hand pins | Separate rider control on the fixed bridge riser. Hub (−.55, −1.71, 2.05), axis south toward the rider. Derive from kit tip ring. Radius .30. Three black hand pins 30° apart on the yellow arc. Project ≤.10 toward rider. Fixed base and geared shaft. Rotate the sector by (roll − 180°)/2 about −Y. No console |

Preserve all motion groups. Merge stationary detail only into its actual parent. Name pivots and hand points. Reuse standard clevis, cylinder, slewing ring, lamp, tip ring and fastener shapes from `models/rig-kit/output/` where they fit. Supply a fully retractable nested guide if a straight ram sticks outside the collar. Maintain the radial clearance through movement.

## Motion and evidence

Home pickup is yaw, rake, roll (0°, 0°, 180°). Assemble Rz(yaw) Ry(rake) Rx(roll) with all three pivots coincident. Close all four slides before the jaws spread. Keep the body locked during turnover. First roll down to −2.21096° right or −2.19294° left. Then slew to −100.99120° right or +101.14904° left. Trim rake to −6.53847° right or +6.56909° left. Reverse pad spread and slide at the supported seat. The frame lifts vertically with the final angles held. Keep the inner rotating assembly within 1.34 m of the pivot. Keep the bridge above that sweep. Verify bearings, slot clearance, hand travel, sweep and retraction. The deck centre is 2.60 m south of the pivot and .60 above. The rider stands .30 nearer the load. Leave the sight line from rider eye to the near handhold clear.

Keep the empty deck path clear in both directions. The inboard rail collider is 1.84 m south of the pivot and its top sits at 1.72 m. The deck edge is 1.85 m south. At 1.77 m south and beyond, keep inside X ±.68 to miss the two hangers. Leave the deck and rail unchanged. Check the 1.63 m standing eye over deck and 20 mm higher, a vertical field of 75° and a reach of 2.35 m. The highest pin and the near pickup throat must fit the same view. Verify all three grips through the stroke.

Save working source, script, GLB, node and pivot manifest and measured fit report under the assigned `models/rigs/bell-turnover/`. Run `python3 -B design/game/rig-redesign/bell.py` for the receiver dimensions. Also test the actual exported attachment against the stated strokes and limits. That calculation alone checks the bell side only. Report worst gaps, bounding boxes, transform consistency, any mismatch, relative resource paths and exact files. Keep assets local. Do not render without an explicit request.
