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
### Where the five points stand (code at a6ee39d4)

1. **Order: changed, the shell's pages not proven.** `core` waits for `chest` and `core_shell` (`author_core_build.py`). INSERT already on no longer starts the core's page: `hide_when_met` in `author_core.py`, left out of `started` in `manual_objectives.gd`. `manual_order_test` passes (80). The next shell page, the skin's and rear rim's glow and Z are not proven: `core_shell_input_test` stops at check 30, "E at the shelf takes pc-202", with no prompt from any stand.
2. **Delivery: cause fixed, its test not proven.** The shell left the rig only on its own tick, so a crane stepped alone came down on it. `core_crane_ends_test` passes (42). `core_delivery_test` hit its 180 s limit before printing a check; give it `--timeout 600`. Not compared with main. `stage_sequence_test` failed on 9c88df5e and has not run since.
3. **Tests:** `core_clamps_input_test` (58) and `core_pages_lit_test` (71) pass, both now from stage `core_shell`. `core_build_content_test` failed "the playable core data configures" and "every piece to fetch is on the core shelves"; edited, not rerun. `cue_core_shell` is new and has never run.
4. **Trip to the stand and back: holds by crane commands** in `core_crane_ends_test`, with a save and load on the stand. The real-input part, Z and a refit there (`on_its_stand()` in `core_shell_input_test`), was never reached.
5. **Open:** layout limits not run on these commits; no cue table; `run_review.py` passed its data and text rules only, before a6ee39d4, without regressions or geometry.

The passes under 2, 3 and 4 came before a6ee39d4 and were not repeated.

- **Still failing after its fix:** `cylinder_bench_room_input_test`, "two were set down and stand still": `power_core` on its shelf still counts in `stands_still()`, so `shelf_of()` is not finding it there. Not traced.
- **Edited, not rerun:** `manual_objectives_test`, `manual_completion_test`, `manual_walk_test`, `manual_placement_guidance_test`, `stage_picker_test`, `core_storage_test`, `empty_stands_test` (it now lets `core_store` stay up at the end, for the shell).
- **GitHub on 9c88df5e:** 51870745192 failed in all five parts and the review; 51870744172 (`stage_sequence_test`) failed. Many of those start from later stages whose saves could not be made.
- **New player texts of the shell:** "Set the narrow keel rail, then the wide keel rail, on the heavy module rig.", "Lay the bottom skin over both keel rails and bolt it down.", "Stand a bottom rim at each end of the bottom skin and fasten both rims with the rim cramps.", "Press INSERT to fit the core supports first.", "Take the narrow keel rail off the heavy module rig first.", "Undo the core shell and take the narrow keel rail off the heavy module rig first."

**Next step:** find why `pc-202`'s shelf gives no prompt in `core_shell_input_test`. On GitHub the test got past it; since then `STAGED` starts it from the saved `core_shell` stage, so compare that with the stage made in the same run.

Still from before, for the lid: clamps join the manual with a second command beside `clear`; Down and the swing wait for the laid lid. **Stands:** buttons and grip from (4.68, 12.15); with the arms aside, (3.95, 11.45).

## Layout limit: lowered to 73 islands and 20 gaps

The count took in equipment switched off through its collision layer (`enable_group()`: inserts put away). It now leaves those out (`tests/kit/layout_limits.gd`), and `workshop_smoke_test` shows the core's inserts and clamps counted from the moment they are fitted: 75 and 21 with them on, a state the limits don't cover.

One real gap had been hidden by put-away inserts and is listed for the first time: 0.08 m between the hip's keel waiting on its slide (`HipKeel`) and the heavy module rig's foot at (3.5, 12.9). It is on main too and belongs to the hip rig, not the core, so it was left.

## Watch for

- A new machine breaks old saves, as the winder did.
- Any new solid tied to an insert must switch off its shapes with it, or the layout limits and the hip's look tests count it.
- Not measured: the frame rate; anything played by a person.
