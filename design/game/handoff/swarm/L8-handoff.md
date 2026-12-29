# L8 • Left front thigh armour

Branch `swarm/L8` in `.claude/worktrees/L6d`. The coordinator owns publication and the player checklist. The last
part of the left leg: both front brackets (H06, H07) and the front plate over them (D04, D05), all at the gantry.

## What is built

- **Brackets LG-260-A and B:** by hand from the front deck, four H-24090 and four washers each. Their upper bolts
  sit in open bores since 29 Dec: free radius 45.5, 43.5, 29.7 and 29.7 mm, and a 58 mm socket needs 29.
  `models/leg-3d02/src/bracket_reshape.py` makes that shape from the older `.blend`, `bracket_access_check.py`
  measures it. Solids and part pictures come from the new shape. The boxes fill the two bores: if a bolt ever reads
  as hidden, change the brackets' `cells`, never the sight check.
- **Front plate LG-200:** a part of its own on the left leg, no longer drawn at docking. It rides from its stand in
  the Foot Bay by the wall, at (24.0, 7.3). At 0.99 m deep it doesn't fit between the hip and the lower gantry's shut
  leaf, so the page opens that front first (`fronts` in `STANDS`, `needs_front` on the crane task). It comes down
  1.1 m in front of its seat, then straight back. The leaf shuts again, and four S-36140 and four S-24090 with their
  washers go in from it, six of the eight crouched.
- The plate waits for both brackets' bolts and both side plates' screws.
- **The stand's place:** nearer the gantry, at (23.75, 19.8), an open lower leaf hangs between it and the crane's
  console. At (23.6, 8.7) the parked leg cart's step hits it. At (23.6, 7.2) a strap swung round to Workbench 1 hits it, and at (24.3, 7.3) the plate meets the wall column on its way. By the Foot Bay's crane column the workbench stops the
  lift. Beside the other thigh plates it stands on the player's starting spot. Free-standing it breaks the layout
  limit of 65 islands, so a floor rail ties it to the wall column.
- **Manual:** opening the lower front again sent the manual back to "Seat the leg in the hip assembly", whose last
  step shuts it. That page now also counts as done once every hip pin is home (`author_manual_progress.py`).
- Hardware square to a sloping face: `author_leg_armour.py` writes the axis as a vector.

- **The beam braces on the leg rig changed, on both legs. They were accepted, so this waits for the user's yes.** The
  hanging leg keeps every brace locked, and the old one's bar ran 88 mm through each front bracket (measured on the drawn
  models: 377 cm³ shared, the new one 0). The shoe now runs on two fixed guides: stroke 24 cm (was 64), handle at x 0.455
  (was 0.77) and z -0.393 (was -0.5), parked at 5.696 (was 5.66), locked at 5.94 (was 6.30). Numbers:
  `workshop-layout.json` `restraints`, key `beam`, from `author_workshop_blockout.py`; its drawing: `BRACES` in
  `leg_holder_look.gd`. Pictures: `brace-parked` and `brace-locked` in `look_places.json`.
- **"Crouch":** `targeting.gd` `crouch_first()` puts it in place of "Get closer" and "Can't see from here", for every target,
  only on a prompt or a refused press. Choosing a target never asks.
- **The lower gantry:** while a seated load is on the magnets its Close asks for "Release the magnets". Both bracket pages
  ask for Close when the player has opened it again (`from_deck` in `author_leg_armour.py`).

## To regenerate

`author_leg_prototype`, `author_leg_armour`, `author_knee_cylinders`, `author_engine_fit`,
`author_workshop_blockout`, `author_orientation`, `author_visual_models`, then `author_lettering` with `GODOT_BIN` set.

## Tests

`leg_armour_test` (paths on the models' triangles, what covers what), `leg_armour_gantry_test` (ways in past the live
hip and gantry), `gantry_bracket_input_test`, `front_plate_input_test` (the button, the ride, a save on the hook, the
button again, the walk out, 16 pieces, a save half fastened) and the cue walks `cue_left_leg_dock_2` and `_3`. Stage
state `left_leg_plated` is the hanging leg with everything but this plate.

"Crouch": `connection_discovery_test` (reach, sight, prompt and click), then with real input at the brackets', plate's and
kneecap's low holes. The magnets before Close: `gantry_fronts_test`, `front_plate_input_test`. Close lit for the brackets:
`gantry_bracket_input_test`. Pictures: the six `front-*` places. `front-bracket` and `front-plate-coming` each need a run of their
own, as the manual's walk can't go on from them.

## Open

- The right leg's LG-200 is still drawn at docking, mirrored. The plate isn't symmetrical, so it needs its own number.
- The S-36140 drawer card shows its head beside its shank. `leg_source_geometry.gd` `_axis_basis` has no case for
  "z", so it draws such tubes upright. In play these screws come from their GLB. A fix there also turns the rings of
  the hip's lifting lugs (PV-C-LIFT, no GLB), which are accepted, so it waits for a decision.
- Playtest questions and new text: the checklist's "Left front thigh armour, 2026-12-29".
- The plate's stand, a 3 m plate on small grey blocks, gets a shaped cradle from Astra later.
