# Bell storage and access, b7–12

2 January 2027 · [Current shift](../handoff/swarm/board.md#current-shift) · [Dispatch and recovery](../christmas-swarm-plan.md#dispatch-and-recovery) · [BP7](../handoff/swarm/BP7-handoff.md). Coordinates in metres, X east, Y up, Z south.

BP7 activates the table, stepped skid and aisle 9 in `c6b784600`. Every part in the playable bell manifest has a home from the start. The remaining pitches and three second-unit pads are reserved. The second bell, paired cradles and b12 turnovers are still design calculations.

## Before and after

| Before | After |
| --- | --- |
| Bell turntable at (7.87, .075, 2.10) | Move west to **(7.00, .075, 2.10)**. Keep the existing activation, height and quarter turns. |
| Original skid X .34–3.06, Z 35.23–36.67 | Keep the BP-251 and BP-256 rests. Extend their plate to X −1.27–3.15, Z 35.22–36.96. Add a joined plate X −.79–3.15, Z 33.24–35.22. Six separate pad tops at .31. |
| Chamber bed empty after both engine builds | For b12 reserve space for both BP5 cradles above it. X .06–4.79, Z 1.20–2.98, top 2.62. Keep the west edge flush with the bed, 20 mm from the intake stand. Right bell first. |
| Aisle 9 has nine free pitches and a partly filled cabinet | Use the existing room. Add BP-268/269/270/273 in drawers 4–7, BP-271/272 west, BP-266 east, BP-275 upright and BP-274 below BP-276 across the back. H-08025 stays in the bank. All copies present from the start. |

The old table leaves 1.223 m to the fixed foot cradle rack and 1.238 m to the heavy parts rack using the finished bell envelope. Folding the new cradles leaves both gaps unchanged. Neither direct approach takes a 1.60 m platform with those allowances. Moving the table opens 2.093 m on the east. Keep the new cradles folded until needed for hand access. The route also fits with both deployed.

## Handling

- [bell_lip_storage.py](../../../game/workshop/tools/bell_lip_storage.py) extends the earlier shelf runs and grips, reusing the shelf kit and [rig kit](../../../models/rig-kit/NOTES.md) conventions. [bell_storage.py](../../../game/workshop/tools/bell_storage.py) sets the turntable datum for both builds, the zone check and all six flights. Regenerate the bell, layout, stock images and lettering together.
- BP-267 starts at (−.40, .3587, 36.10) and (2.29, .3587, 34.11). Both land at (7, 1.6912, 2.10) after a half turn about X from the model frame. Use four vertical drops at radius .788. BP5 specifies small backed contact feet. Use annular collision, including the exposed tongues and actual holes during seating. Lift to 10, cross to X −1.35, pass west of the lift shaft to Z 2.10, then go east. Keep the rider north except for the second neck and upper ring, where the rider goes south over the emptied pads.
- Keep the platform parked for the neck and upper ring. The rider floors at 1.325 and 1.405 m would cross the basket at the table. For all three empty approaches rise to 7.5 m, head to (7, 2.10) in plan, then follow the loaded path backwards at that height to the pickup. The former shortcut at Z 20 crossed the gantry wing with the top cable.
- From the trolley's east handle push west to (6.10, −.58), turn −90° and push north into aisle 5 to (6.10, −2.60). Drive the lowered platform through the middle passage at X 9.68, pass the rack at X 9.05, nose into the aisle at X 10.30 and back out to Z .30. Turn west, gate east. Stop at X 7, 3.77 or 1.08. To reach the bank again slide to X 7.50 and walk around the table via X 5.24, Z 3.39 and X 9.62. Keep the platform down and empty during crane travel. The lower ring's rider floor clears the lowered gate by 1.059 m including the 1 mm sweep margin.
- **Before each b12 pickup**, fully lower the platform, reverse east to (10.30, .30) with yaw +90°, then get off. Keep the trolley clear. The conservative sweep reaches the platform at the table during pickup and at either cradle during descent. Keep the platform parked until the yoke clears, then bring it back west for the neck seal. Use BP5's south rider, Z offset 2.60 and deck .60 above the pivot, clearing the reserved lifting frame.
- Carry the lower seal upright. Aim 150 mm toward the mouth from its shelf centre. Come out of aisle 9 at X 22.325, cross to X 21.72 at Z −8.55 and turn west at Z .07. Walk west at Z .37, then Z .30 from X 12.2. At X 10 pitch the seal up 48° and keep walking west onto the stopped deck to X 7.40. Lift and guide flat over the tongues. Confirm the sight line and table grip from the populated basket.

## Evidence and next check

Run `python3 -B design/game/workshop-upper-body/bell-clearance.py`. The two-bell study counted 156 seats including 36 shared screws. Six shelf poses measured against the registered meshes leave at least 33 mm in each bay. The empty trolley starts 20 mm clear of the shelves. Its pusher has 110 mm through the turn and push. Seven walks from pickup to the ramp approach span 31.41–38.64 m, with 56 mm minimum. The bank walk leaves 60 mm. From ramp approach to the deck BP-266 leaves 142 mm, the petals and ribs at least 144 mm, lip segments 326 mm and the later neck seal 93 mm.

The shelf check estimates each centre of mass from the signed mesh volume at uniform density. For BP-271 and BP-272, turn the petal about the vertical by 180° from the initial study. Their centres now sit 30 and 32 mm behind the deck contacts toward the rear rail. Stand BP-274 across the hook and foot, with its centre 161 mm inside the nearer end and 4 mm toward the rail. Roll BP-266 and BP-275 onto paired edge contacts too. The twelve lip segments fit in two rows of six on 110 mm centres across the bay. BP-276 sits on its centreline. The clearance check uses a 0.1 mm tolerance at the shelf deck.

The shelf kit displays one representative per bin. The stock calculation allows space for every copy. The carries use a gripped bounding box, the wheel and pusher paths use swept footprints, and boarding assumes an open gate on a stopped, lowered deck. The [interference study](bell-interference.md) checks the crane, full mobile platform and proposed BP5 motions separately. Both turnovers require the lowered platform at its east parking point. The bare table stays down during the earlier foot build.

The generated b7 layout passed `python3 game/workshop/tools/run_regressions.py --only test_workshop_layout` with 13 tests. The zone check kept its existing six exceptions. See [BP7](../handoff/swarm/BP7-handoff.md) for game checks. Supplied positions leave the walk, trolley move, drive and ramp to verify by input, especially sight over BP-266. At b12 check obstruction with the platform at the table or either cradle, then retry from the east parking point. Check rider access, both unfastened returns, retention and reload. No rendered inspection or player verdict here.
