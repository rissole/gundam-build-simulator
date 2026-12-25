# TR1 build: the smallest playable trolley

Design: [parts-trolley.md](../../parts-trolley.md). This is the build plan and the handoff for whoever continues.

**Own files:** `game/workshop/scripts/parts_trolley.gd`, `scripts/pick_lights.gd`, `tests/parts_trolley_test.gd`,
`tests/parts_trolley_input_test.gd`. Shared files get only the lines listed at the end: other branches edit them now.

## How it hangs on what exists

- `parts_trolley.gd` extends `scripts/equipment.gd`, id `parts_trolley`, one row in `equipment_factory.gd` (last build and register order).
  Body: an `AnimatableBody3D` on `PhysicsLayers.WORLD`, `sync_to_physics` off, `player_name` meta "parts trolley", so machines that
  meet it refuse with "Move the parts trolley…" through `player_names.gd`.
- **Where a loaded piece is:** a new plain model location `"trolley"`, like `"bin"`: not a support (those hold one piece each), no
  integrity change, saved with the model. Three small methods in `assembly_model.gd`, each through `_set_location` with one
  `changed.emit()`: `load_trolley(uid)` (held -> trolley), `unload_trolley(uid)` (trolley -> held, hands empty), and
  `tray(kind, to)` for a stack of up to 20 (pocket -> trolley, empties the pocket; trolley -> pocket, tops up a stack or takes an
  empty pocket, else swaps nothing and refuses "Empty a pocket first.").
- **Layout of the load** is the trolley's own: `load` = one entry per place `{"at": "top"|"low"|"rack"|"tray", "cell": [x, z] or index, "kind", "uids"}`.
  Decks are 24 × 12 cells of 0.05 m; a part takes its shelf attitude (`storage.hall.rotations`), its mesh bounds rounded up. The same kind
  stacks to the deck's height limit. Meshes only, one body per deck place is not needed: aim by the bounds.
- **Aim, at most one cast per pass:** `controls()` returns at most two entries: the nearer push bar, and the one place, part or
  drawer the camera ray meets first, found by arithmetic on boxes in the trolley's frame. No physics query of its own. Nothing at all when the camera
  is over 4 m away.
  - Holding a hand part: `input:"place"`, action `store:<deck>:<x>:<z>`; the ghost is the part's mesh at that spot, `game.ghost`'s two colours
    (`SNAP_READY_COLOR` where a click works, amber where it doesn't fit).
  - Empty hands, a part: `input:"pickup"`, action `take:<uid>`, then `components.hold_at(uid, pose)` as `lift_shelf.gd` does.
  - A drawer: with a small kind selected in the pockets that has no other drawer, `input:"place"` puts the stack in; E takes a stack.
- **Push:** the bar has an `EquipmentButton.set_hold_handler`; E held calls `push(true, delta)` every tick. The player walks with the
  normal keys (`stands` stays false). `physics()` runs after the player has moved: the wanted pose is the bar's hold point 0.55 m in front of the
  player, turned with their yaw; the body goes there with one `PhysicsServer3D.body_test_motion` for the move and one
  `intersect_shape` for a turn, floor and player excluded. If it can't, it stays and the player is put back at the bar. Speed eases
  over about 0.5 s; the turn is limited to 120°/s. While pushed, trolley and player except each other. It lets go when E is released, on pause,
  on a modal, or if the player leaves the floor.
- **Pick lights** (`pick_lights.gd`): one `MultiMesh` of small emissive boxes above the bins' labels, one for the aisle signs. Recomputed only on
  `model.changed` or a manual page change, and only while the trolley is within 8 m of the player; hidden otherwise. Needed = for the
  tracked manual's build, open slots page by page from the current page (`manual_progress`), hand and pocket kinds, less what is on the trolley, in
  the pockets and in the hand; stop at the first hand part that would not fit any more. Skip slots that need handling equipment and
  child builds.
- **Save:** `capture()` = `{"at":[x, z, yaw], "load":[…]}`; `apply()` rebuilds and drops entries whose uids are not at `"trolley"`; a uid at
  `"trolley"` with no entry goes back to `"bin"`. Older saves have no `parts_trolley`: `workshop_save.gd` `_check` takes the fresh state, as it does for
  `service_crane`.
- **Home:** centre (8.15, 0, −0.66), length along x; a painted outline on the floor.

## Shared lines

| File | Line |
| --- | --- |
| `equipment_factory.gd` | the row |
| `workshop_save.gd` `_check` | the fresh state for older saves |
| `assembly_model.gd` | three methods |
| `manual_placement_guidance.gd` `_part_sources` | one line at its head: a kind on the trolley is fetched from there, `{"loose":uid,"node","point"}` (L4 edits this file) |
| `tools/test_inventory.py` | the two tests |

No change in `targeting.gd`, `component_interaction.gd`, `workshop.gd`, `service_crane.gd`, or the layout files.

## Tests (each under 100 s, headless)

1. `parts_trolley_test`: model methods and integrity; packing (no overlap, height limits, stack, rack); save round trip with a load and an older save;
   lights go out when a kind is covered; stage start leaves it home and empty.
2. `parts_trolley_input_test`, by real keys and mouse (`tests/kit/player_driver.gd`): take a hand part from its shelf, click it onto the
   trolley, load a drawer from a pocket, push it to benches 1–4 with E and W, let go, take the part and fit it, take the stack and fit one
   piece; push into a wall and see it stop; a machine that meets it names it. Prints µs per frame for aiming at it, pushing it and the lights.
