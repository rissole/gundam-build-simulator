# C-I3 handoff: the core's rig has its clamps, yoke and order gates; the shell is next

Branch `swarm/C3`, on top of `swarm/C2`. The prepared `core` and its stand are still there, so the game finishes as before. The hip's build on the same rig is unchanged. **The merge waits for the workshop's new kit** (V0-look).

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

## Shell on the rig: how to start

Nose first and by hand, everything else as it is. Keel rails, bottom skin and end rims are the rig's first pages ([shell](../../../torso/core/shell.md#the-build), pages 1, 2, 5), the nose is `core_nose`. Add the builds to `PLAYABLE` in `tools/author_core_build.py`.

- **Every objective lights its target** (user, 2026-12-25): a part laid on the rig's pads needs its ghost there, amber, then green. `swarm/F10` builds that into the shared guidance; wait for it, don't add another way. Extend `core_pages_lit_test`.
- **Clamps then join the manual** for the press too: a second command beside `clear`; let Down and the swing over wait for the laid lid ("Lay the lid on first."); press the lid its last 6 cm with `lift`. `_way_error` already ignores the core while pressing.
- **Stands:** buttons and grip from (4.68, 12.15); at the design's 4.55 a person's body meets the button housing. With the arms aside, from (3.95, 11.45).

## Layout limit: lowered to 73 islands and 20 gaps

The count took in equipment switched off through its collision layer (`enable_group()`: inserts put away). It now leaves those out (`tests/kit/layout_limits.gd`), and `workshop_smoke_test` shows the core's inserts and clamps counted from the moment they are fitted: 75 and 21 with them on, a state the limits don't cover.

One real gap had been hidden by put-away inserts and is listed for the first time: 0.08 m between the hip's keel waiting on its slide (`HipKeel`) and the heavy module rig's foot at (3.5, 12.9). It is on main too and belongs to the hip rig, not the core, so it was left.

## Watch for

- A new machine breaks old saves, as the winder did.
- Any new solid tied to an insert must switch off its shapes with it, or the layout limits and the hip's look tests count it.
- Not measured: the frame rate; anything played by a person.
