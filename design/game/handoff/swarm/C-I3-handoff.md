# C-I3 handoff: the shell's first three pages on the rig

Branch `swarm/C3`, on top of `swarm/C2`. The prepared `core` and its stand are still there, so the game finishes as before. The hip's build on the same rig is unchanged. Main was merged on 2026-12-26 (kit, blue hall, lettering, gantry, leg lines); every generator's `--check` passed after it.

## What is there now

- **Lid clamps:** `scripts/core_clamps.gd` (equipment `core_clamps`), from `core_clamps.glb`. Part of the core's inserts: `module_supports.gd` calls `sync()` as inserts change, and without them no solid of it stands there. They come raised and aside. Saved: `lift` and `swing`. The bar is a kit `grab` on an arc, hauled on foot; Up and Down are a kit `run` pair. The core's two old jaws are gone from the layout.
- **In the manual** only when left in the way: chest page "Deliver and guide the core" opens with `core_clamps clear`, hidden while met. It cues Up, then the grip, with a ghost of the bar where it goes. With a prepared core there is nothing to press, so pressing is no step yet. Without a core on the rig they stay parked (`CORE_FIRST`).
- **INSERT** refuses while a machine stands where the clamps and their post come up (`place_error()`); a test tries every parking spot by the rig.
- **Crane ride** (`crane_ride.gd`, every ridden trip): green only when holding C would be accepted, asked six times a second; a refusal on the platform's panel lights the control it names.
- **Crane:** no change to `service_crane.gd`. `core_guide.gd` draws the bridge and yoke models, holds their solids for the sweeps, and plays the yoke's slide (0.14 m, on and off) with its cable. Pickup points are data: `magnetic_points` in `author_workshop_blockout.py`; `contacts`, `bridge` and `yoke` in `author_core.py`. The prepared core got two upper ring notches and the final front pads. The bridge still drops straight on; only the yoke slides.
- **Gates,** in `module_supports.gd order_error()`: core inserts wait for the bolted chest; the backpack's inserts and trip for the docked, bolted, connected core (its hinge for the docked core, in `author_backpack.py`). `source_error()` refuses a core without its `built` milestone; the prepared core is supplied with it.
- **INSERT** glows whenever a page asks for inserts. It offers a chest or core taken off again first, then the next module still to go through the rig (`next_template()`).
- **Tests:** `core_clamps_input_test` (real input), `core_crane_ends_test` (stand, rig, chest), `core_pages_lit_test` (what the guidance lights, every frame of the three pages; prints the table).

## Doesn't match the approved look yet

Added here and drawn in code, so to be dressed from the kit:

- The button post at (4.15, 12.20), `core_clamps.gd _buttons()`: base plate, four anchors, column, neck. Its button housing is the kit's.
- On the prepared core (`author_core.py`): two upper ring notches and two front pads, plain stand-in shapes.

There before, seen on the same pages and still plain: the prepared core, its stand and the rig's core inserts, the crane console, the INSERT panel's post and sign. The clamps, bridge and yoke are the approved models; no picture of them in the running game has been made.

## Missing before the prepared core and its stand can go

1. **Pages** for the shell, door and heart in [C-I1](C-I1-handoff.md#pages-to-build-next); only the coils, leads and cap are played.
2. **The core built by hand on the rig:** a hand class and root slot for `power_core`; a station that takes the first rail onto the saddles; a round solid for the nose (a box jams in the dock's bore); fitting allowed only on the rig and in the chest. The rig's four pads must carry two loose rails.
3. **Three new controls:** Lean, Heavy door, Door lever ([packet](../../rig-redesign/core.md#the-three-new-controls)), and one that opens and shuts the eight lead knobs on the rig.
4. **`built`** listing the real slots in place of the supplied milestone, and the backpack's gate asking for the thrown door lever too.
5. **Stage and data:** the core filled instead of craned in `build_stages.gd _core`, `core_store` and its trip removed, the captive bolts drawn only once the ring is on ([F4](F4-stages.md), section 1).

## The shell's first three pages

29 pieces, build `power_core`, station and support `core_saddles`, stage and chapter `core_shell`.

- **Data:** `author_core_build.py` (`shell()`, `shelf_home()`, `PAGES`) writes the build, its supports and the chapter. `only_station` keeps it off the benches (`station_accepts()`); `home_shelf` stands the bare rail as its shelf shows it (`home_pose()`).
- **Rig:** `scripts/core_saddles.gd`. The bare rail lies on the station and E takes it; with a second piece on, the support holds it; undone to the bare rail it goes back to the station (`support_to_station()` in `assembly_model.gd`).
- **Stopgap for the prepared core:** support `core_shell_stand` is the same place as `core_store`. It moves on the crane's own `changed` signal. The shell stands there once the crane has the prepared core past half way to the rig, and returns with it; `empty_stands.gd` keeps the stand up. Parts can still be fitted there, so nothing is a dead end. It goes once the core is finished by hand.
- **Refusals:** INSERT, the rig's lift and the crane name the rail or shell in the way (`module_supports.gd`).
- **Stages:** `core_coils` and `core` start with the shell finished on the rig and the core's inserts on.
- **Solids:** the rails have one box turned 45 degrees, the skin and rims five each round the bend (`author_core_build.py`). The pads' faces stand at R.448, 1 mm clear of the rails and of the prepared core's keys (both R.447).
- **On its shelf** the bare rail is aimed at like stock (`shelf_of()`), and is named as the rail until a second piece is on.
### Where it stands (code at 97708ee1, main merged)

The whole routine set and the review are green on GitHub: run 51877322044, with `core_delivery_test`, `cylinder_bench_room_input_test`, `core_build_content_test` and `empty_stands_test`. Layout at stage `core_shell`: 64 islands, 9 gaps. `run_review.py` ran there with geometry and without its own regressions. `stage_sequence_test` has not passed on this branch; it was started again on the last commit.

- **All three pages play by hand** in `core_shell_input_test` (166 checks): rails, skin, rims, a save and load, Z, and the trip to the core's stand with Z and a refit there.
- **`pc-202` at the shelf** was a wrong expectation: Z sets a carried part down in front of its shelf, as everywhere. The part glows there and E takes it; `fetch()` in `core_bench_input.gd` now does that.
- **Fixed in the game, the bare rail after a load:** its box cuts its own shelf, so `place_loose()` found no room and laid it on the floor in front. Its shelf place now always counts as its own (`_bare_on_shelf()`), which also fixed `cylinder_bench_room_input_test`.
- **Fixed in the game, Z on the finished shell:** the manual has gone on to the coils and nothing on the shell could be aimed at, so Z did nothing. Aimed at while the rig or stand holds it, it now offers "Z Undo" (`controls()` in `core_saddles.gd`).
- **`empty_stands_test`:** after a load the core's stand stays up because the shell stands on it; the test checks that and that every other stand is down.

**Cue check** (`cue_core_shell`, stage `core_shell`, 4 saves loaded; "places" is how many of the row's places were lit with the part in hand):

| Page | Row | Glows with empty hands | Places |
| --- | --- | --- | --- |
| Keel rails | 1 | INSERT | control |
| Keel rails | 2 | narrow keel rail | 1 of 1 |
| Keel rails | 3 | PC-202 | 1 of 1 |
| Bottom skin | 1 | PC-203, W-12, H-12040 | 1 of 1 |
| Bottom skin | 2 | W-12, H-12040 | 2 of 2 |
| Bottom skin | 3 | H-12040 | 2 of 2 |
| End rims | 1 | PC-204, PC-206, PC-F8016 | 1 of 1 |
| End rims | 2 | PC-205, PC-206, PC-F8016 | 1 of 1 |
| End rims | 3 | PC-206, PC-F8016 | 2 of 2 |
| End rims | 4 | PC-F8016 | 2 of 2 |

- **New prompt:** "Core shell", "Z Undo", at the finished shell.
- **New player texts of the shell:** "Set the narrow keel rail, then the wide keel rail, on the heavy module rig.", "Lay the bottom skin over both keel rails and bolt it down.", "Stand a bottom rim at each end of the bottom skin and fasten both rims with the rim cramps.", "Press INSERT to fit the core supports first.", "Take the narrow keel rail off the heavy module rig first.", "Undo the core shell and take the narrow keel rail off the heavy module rig first."

**Next step:** read the `stage_sequence_test` run, then a fresh review of the branch.

Still from before, for the lid: clamps join the manual with a second command beside `clear`; Down and the swing wait for the laid lid. **Stands:** buttons and grip from (4.68, 12.15); with the arms aside, (3.95, 11.45).

## Layout limit: lowered to 73 islands and 20 gaps

The count took in equipment switched off through its collision layer (`enable_group()`: inserts put away). It now leaves those out (`tests/kit/layout_limits.gd`), and `workshop_smoke_test` shows the core's inserts and clamps counted from the moment they are fitted: 75 and 21 with them on, a state the limits don't cover.

One real gap had been hidden by put-away inserts and is listed for the first time: 0.08 m between the hip's keel waiting on its slide (`HipKeel`) and the heavy module rig's foot at (3.5, 12.9). It is on main too and belongs to the hip rig, not the core, so it was left.

## Watch for

- A new machine breaks old saves, as the winder did.
- Any new solid tied to an insert must switch off its shapes with it, or the layout limits and the hip's look tests count it.
- Not measured: the frame rate; anything played by a person.
