# Bell storage and access, b7–12

2 January 2027 · [Current shift](../handoff/swarm/board.md#current-shift) · [Dispatch and recovery](../christmas-swarm-plan.md#dispatch-and-recovery) · BProute from BPstock `35f01f389`. This is a proposal for Integration. The playable layout stays unchanged. Coordinates in metres, X east, Y up, Z south.

## Before and after

| Existing | Proposed |
| --- | --- |
| Bell turntable at (7.87, .075, 2.10) | Move west to **(7.00, .075, 2.10)**. Keep the existing activation, height and quarter turns. |
| Original skid X .34–3.06, Z 35.23–36.67 | Keep the BP-251 and BP-256 rests. Extend their plate to X −1.27–3.15, Z 35.22–36.96. Add a joined plate X −.79–3.15, Z 33.24–35.22. Six separate pad tops at .31. |
| Chamber bed empty after both engine builds | Deploy both BP5 cradles above it. X .06–4.79, Z 1.20–2.98, top 2.62. Keep the west edge flush with the bed, 20 mm from the intake stand. Right bell first. |
| Aisle 9 has nine free pitches and a partly filled cabinet | Use the existing room. Add BP-268/269/270/273 in drawers 4–7, BP-271/272 west, BP-266 east, BP-275 upright and BP-274 below BP-276 across the back. H-08025 stays in the bank. All copies present from the start. |

The old table leaves 1.223 m to the fixed foot cradle rack and 1.238 m to the heavy parts rack using the finished bell envelope. Folding the new cradles leaves both gaps unchanged. Neither direct approach takes a 1.60 m platform with those allowances. Moving the table opens 2.093 m on the east. Keep the new cradles folded until needed for hand access. The route also fits with both deployed.

## Handling

- Use [bell_lip_storage.py](../../../game/workshop/tools/bell_lip_storage.py) for the proposed runs, rails, grips, skid, rider sides and six flights. Keep the earlier families in the input to `bell_storage.shelved` and merge the new poses from `bell_lip_storage.shelved`. Update the shared turntable datum once before regenerating the bell, flights, zones and layout together. Reuse the existing shelf kit and the [rig kit](../../../models/rig-kit/NOTES.md) for the steel skid and rubber pads.
- BP-267 starts at (−.40, .3587, 36.10) and (2.29, .3587, 34.11). Both land at (7, 1.6912, 2.10) after a half turn about X from the model frame. Use four vertical drops at radius .788. BP5 specifies small backed contact feet. Use annular collision, including the exposed tongues and actual holes during seating. Lift to 10, cross to X −1.35, pass west of the lift shaft to Z 2.10, then go east. Keep the rider north except for the second neck and upper ring, where the rider goes south over the emptied pads.
- Move the trolley clear to (6.1, −2.6). Drive the lowered platform through the middle passage at X 9.68, pass the rack at X 9.05, nose into the aisle at X 10.30 and back out to Z .30. Turn west, gate east. Stop at X 7, 3.77 or 1.08. To reach the bank again slide to X 7.50 and walk around the table via X 5.24, Z 3.39 and X 9.62. Keep the platform down and empty during crane travel.
- **Before each b12 pickup**, fully lower the platform, reverse east to (10.30, .30) with yaw +90°, then get off. Keep the trolley clear. The conservative sweep reaches the platform at the table during pickup and at either cradle during descent. Keep the platform parked until the yoke clears, then bring it back west for the neck seal. Use BP5's south rider, Z offset 2.60 and deck .60 above the pivot, clearing the reserved lifting frame.
- Carry the lower seal upright. Aim 150 mm toward the mouth from its shelf centre. Come out of aisle 9 at X 22.325, cross to X 21.72 at Z −8.55 and turn west at Z .07. Walk west at Z .37, then Z .30 from X 12.2. Pitch the seal up 48° at the ramp to clear the rails. Lift and guide flat over the tongues. Confirm the sight line and table grip from the populated basket.

## Evidence and next check

Run `python3 -B design/game/workshop-upper-body/bell-clearance.py`. The in-memory study counted 156 seats including 36 shared screws. Six shelf poses measured against the registered meshes leave at least 33 mm in each bay. Seven walks from pickup to the ramp approach span 31.41–38.64 m, with 56 mm minimum. The bank walk leaves 60 mm. The platform's tapered footprint clears by at least 81 mm along the proposed drive and its reverse. Earlier rear pickup decks clear the skid by at least 98 mm at the spine foot. All six ring sweeps clear the plates by 30 mm beneath the pad tops. The two simplified turnover sweeps leave 139 and 106 mm to the chamber guide and intake stand respectively.

The shelf check estimates each centre of mass from the signed mesh volume at uniform density. For BP-271 and BP-272, turn the petal about the vertical by 180° from the initial study. Their centres now sit 30 and 32 mm behind the deck contacts toward the rear rail. Stand BP-274 across the hook and foot, with its centre 161 mm inside the nearer end and 4 mm toward the rail. Roll BP-266 and BP-275 onto paired edge contacts too. The twelve lip segments fit in two rows of six on 110 mm centres across the bay. BP-276 sits on its centreline. The clearance check uses a 0.1 mm tolerance at the shelf deck.

These are geometric checks. The shelf kit displays one representative per bin. The stock calculation allows space for the other copies. The carry checks start with the part in hand and end 1.2 m before the ramp. Rail crossing is a separate height check. The crane check covers the loaded route, including its reverse, with the mating hardware assessed by BP5. Both turnover sweeps include the full lowered platform at its east parking point. The bare table stays down during the earlier foot build. The [Astra brief](bell-clearance-brief.md) covers the remaining mesh and empty-return checks once BP5 is available.

Before switching the playable layout, check the shelf aims, stock counts, trolley move, drive and ramp by real input, especially sight over BP-266. Check obstruction with the platform at the table or a cradle, then clear the way by parking east and retry both turnovers. Recheck both earlier ring trips, spine foot, pauldrons, compact delivery, platform and rider clearance with both cradle states, all grabs and control reaches, obstruction, unfastened return, retention and reload. No Godot, rendered review or player verdict in this packet.
