# TR1 build: the smallest playable trolley

Design: [parts-trolley.md](../../parts-trolley.md). This is the build plan and the handoff for whoever continues.

**Own files:** `game/workshop/scripts/parts_trolley.gd`, `scripts/pick_lights.gd`, `tests/parts_trolley_test.gd`,
`tests/parts_trolley_input_test.gd`. Shared files get only the lines listed at the end: other branches edit them now.

## How it hangs on what exists

- `parts_trolley.gd` extends `scripts/equipment.gd`, id `parts_trolley`, one row in `equipment_factory.gd` (last build and register order).
  Body: an `AnimatableBody3D` on `PhysicsLayers.WORLD`, `sync_to_physics` off, `player_name` meta "parts trolley", so machines that
  meet it refuse with "Move the parts trolley…" through `player_names.gd`.
- **Where a loaded piece is:** a new plain model location `"trolley"`, like `"bin"`: not a support (those hold one piece each), no
  integrity change, saved with the model. Two small methods in `assembly_model.gd`, each through `_set_location` with one
  `changed.emit()`: `load_trolley(uid)` (held -> trolley) and `unload_trolley(uid)` (trolley -> held, hands empty). Hand and two-hand parts only.
- **Layout of the load** is the trolley's own: `load` = one entry per place `{"at": "top"|"low"|"rack", "cell": [x, z] or index, "kind", "uids"}`.
  Decks are 24 × 12 cells of 0.05 m; a part takes its shelf attitude (`storage.hall.rotations`), its mesh bounds rounded up. The same flat kind
  stacks to the deck's height limit (0.52 low, 0.95 top).
- **Solid:** the cart's box, one box round the top deck's load and one round the rack's load, resized when the load changes. All
  three belong to the body and to the push test.
- **Aim, at most one cast per pass:** `controls()` returns at most two entries: the nearer push bar, and the one place or part
  the camera ray meets first, found by arithmetic on boxes in the trolley's frame. No physics query of its own. Nothing when the camera is over 4 m away.
  - Holding a hand part: `input:"place"`, action `store:<deck>:<x>:<z>`; the ghost is the part's mesh at that spot in `game.ghost`'s two colours
    (`SNAP_READY_COLOR` where a click works, amber where it doesn't fit).
  - Empty hands, a part: `input:"pickup"`, action `take:<uid>`, then `components.hold_at(uid, pose)` as `lift_shelf.gd` does.
- **Push:** the bar has an `EquipmentButton.set_hold_handler` and its entry carries `"kit": self, "kit_id", "stands": true`, with `entry_for(id)` on
  the trolley. `targeting.gd` then holds the aim and prompt, and `player_controller.gd` leaves the feet alone, without a change to either.
  `physics()` reads W/S/A/D through `player_controller.movement_pressed`, eases speed (2.8 m/s, 4.5 with Shift; about 0.5 s to full) and turn (90°/s about the cart's centre), and finds
  the cart's new pose and the player's place 0.55 m behind the bar. Test both first: `intersect_shape` for the cart's boxes 0.05 m above the floor, `player.test_move` for the
  player, and a short ray at each leading corner so it can't go over a pit or a step. Clear: move both, and add the turn to the player's yaw so the free look stays put.
  Blocked: try the move without the turn, then the turn alone, else stop. Nothing is ever pushed. It lets go on E up, pause, a modal, or the player off the floor.
- **Pick lights** (`pick_lights.gd`): one `MultiMesh` of small white emissive boxes above the bins' labels, one for the aisle signs. Recomputed only on
  `model.changed` or a manual page change, at most once a frame, and only while the trolley is within 8 m of the player; hidden otherwise. Needed = for the
  tracked manual's build, open slots page by page from the current page (`manual_progress`), hand and pocket kinds, less what is on the trolley, in
  the pockets and in the hand. "Full" is a sum, not a packing: stop when the parts' footprints pass 85% of the free deck cells, the
  rack is full or eleven small kinds are open. Skip slots that need handling equipment and child builds. Budget: 2 ms a recompute.
- **The manual's cue** (`_part_sources`): for a kind on the trolley, nothing while the trolley is in the hall or at home (so no cone back to the shelf or to the
  trolley itself), and the trolley's part once it is out. `_previewed`: a trolley part under the aim rests its glow.
- **A machine that meets it:** `equipment_motion.gd` says "The … hits the parts trolley. Send it back." Add "Move the parts trolley clear." beside the mobile
  platform's case, for any direction. Check `foot_carrier.gd` (about line 935) and `crane_ride.gd` (about 646), which have their own wording: report, don't edit `service_crane.gd`.
- **Save:** `capture()` = `{"at":[x, z, yaw], "load":[…]}`; `apply()` rebuilds and drops entries whose uids are not at `"trolley"`; a uid at
  `"trolley"` with no entry goes back to `"bin"`. Older saves have no `parts_trolley`: `workshop_save.gd` `_check` takes the fresh state, as it does for
  `service_crane`. JSON returns numbers as floats: convert in `apply()`.
- **Home:** centre (8.15, 0, −0.55), length along x, rack side toward +z; a painted outline 1.6 × 1.0 m, no text.

## Shared lines

| File | Line |
| --- | --- |
| `equipment_factory.gd` | the row |
| `workshop_save.gd` `_check` | the fresh state for older saves |
| `assembly_model.gd` | two methods |
| `manual_placement_guidance.gd` `_part_sources`, `_previewed` | one line each: `{"trolley":uid,"node","point"}` (L4 edits this file) |
| `equipment_motion.gd` | the trolley's wording |
| `player_names.gd` `EQUIPMENT` | "Parts trolley" |
| `tools/test_inventory.py` | the two tests |

No change in `targeting.gd`, `component_interaction.gd`, `workshop.gd`, `service_crane.gd`, or the layout files.

## Tests (each under 100 s, headless)

1. `parts_trolley_test`: model methods and integrity; packing (no overlap, height limits, stack, rack); save round trip with a load and an older save;
   lights go out when a kind is covered; stage start leaves it home and empty; the home is clear of every solid.
2. `parts_trolley_input_test`, by real keys and mouse (`tests/kit/player_driver.gd`): take a hand part from its shelf, click it onto the
   trolley, push it to the benches with E and W and steer with A/D, let go, take the part and fit it; a long part on the rack stops at a shelf; push into a
   wall and see both stop; pull it back with the player against a bench; a machine that meets it names it. Prints µs per frame for aiming, pushing and the lights.

## State and what is next

- Done: design, drawing, measured trips, one fresh design review (go with changes; all its must-fix points are settled above). No game file is changed yet.
- Next: build the two scripts and tests above; an Astra brief for the look (by `design/game/astra-ways-of-working.md`; reuse the rig kit's lamp, grab handles
  and casters, `models/rig-kit/NOTES.md`); GitHub run; a fresh code reviewer.
- From the review, not checked by anyone yet: whether machines really stop at a parked trolley, and whether the floor over the foot pit is solid.
- Tell others: W3 keeps x 7.35–8.95, z −1.05…−0.05 free of new end bays. The core's `lean` control is also "hold E, W": the same grip with feet
  planted, so its rig sequence shouldn't follow a push straight away (rule 12).
