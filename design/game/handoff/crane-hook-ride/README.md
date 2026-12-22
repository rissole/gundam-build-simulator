# Crane hook ride — pick up here

Agreed direction from a design discussion with the user on 2026-12-19. Nothing
is built yet. Delete this brief once the work is merged and the facts are folded
into permanent docs (workshop state, playtest checklist, robot-workshop plan).

Before starting, read: repository `AGENTS.md`, then
[workshop state](../../workshop-state.md), then the checklist's
[crane feel](../../robot-workshop-playtest-checklist.md#final-gantry-milestones-and-crane-feel--2026-10-31)
and the [rejected operator view](../../robot-workshop-playtest-checklist.md#machine-operation-and-gantry-access--2026-10-26).

## Problem

The crane moves parts too big to carry between rigs. There are 31 trips
(`crane.order` in `game/workshop/assets/workshop-layout.json`), so it must be
fun on the 30th trip, quick and simple, and feel like a big toy ("boy Lego").
Today the player stands at a console pressing Move to pickup, Lower, Raise
and Move to delivery, and carries connector ends by hand. The user finds it
"not great".

User constraints from earlier rejections:
- Keep the player's own first-person view. A top-down crane camera was rejected.
- Don't let one held key do all the interesting work.
- Don't add sway, tag lines or a fiddly dexterity test. It's a routine task.

## Design

### The ride
The player rides the crane on a small railed **platform hung to one side of the
hook block**, about 1.5 m out from the load's edge. It has an **open
steel-grating floor** and a gate in the style of the mobile platform's gate.

Why the side position (user-approved, "I love that idea"):
- Looking ahead isn't blocked by the load.
- At pickup and at landing you look down and across at the gap closing. A side
  view lets you judge height; a view straight down flattens it.

### A trip
1. **Call the hook.** The crane comes over and lowers the hook block to the floor
   beside the player.
2. **Step on.** Use the existing shared riding (`EquipmentRegistry.physics`,
   `passengers()`).
3. **Drive.** W/S/A/D move the bridge and trolley **relative to where the player
   is looking**, like walking. Space/C raise and lower the hook. Mouse look stays
   free. Reuse the mobile platform's controls and speed ramps
   (`platform_drive_controls.gd`).
4. **Pick up.** Inside a pickup capture radius, lowering snaps the spreader onto
   the lifting points with a magnet clang. No connector carrying (auto-attach).
5. **Travel.** Free flight at a height the player chooses. Guarded motion still
   pauses at obstructions with a short reason.
6. **Land.** Near the receiver its lamps go amber (capture zone). Holding C plays
   the route's existing final waypoints and rotations, for example the arm's
   upend, yaw and splay. Lamps go green, then a clunk.
7. **Release.** Connectors release by themselves as they do now: on rigs straight
   away, on hardware joints after the last fastener.
8. **Get off.** Step onto a landing, or ride the empty hook down to the floor.

Position cues, all without text:
- a floor spot shone straight down from the hook;
- glowing lifting points at pickup;
- amber and green lamps on the receiver edges that stay visible past a 2.6 m load.

### Progression: Drive → Send → the robot's hands
1. **Drive:** the player rides the first trip of each **kind** of trip.
   The kinds are staging (store → Heavy Module Bay), rig loading (rack → leg rig)
   and onto the robot (bay or rig → robot).
2. **Send:** after the first hand trip of a kind, a **crane remote** appears in
   the pockets. Point it at a waiting part (it has a beacon) and click; the crane
   does the whole trip alone while the player keeps building. The player may step
   on first to ride along. The first time each section goes onto the robot is
   always ridden: those are the milestone views.
   Expected result: about 10 rides and 20 clicks, instead of 31 console sessions.
   Save the unlocked trip kinds. Saves are snapshots and old saves are deleted, so
   no conversion is needed.
3. **The robot's hands:** after both arms are on, the robot lifts its own head
   parts, which is the existing "robot puts on its own head" goal. **Out of scope
   here.** It is a separate design.

The console and its Move, Lower and Raise flow are removed once the ride works.

## Open decisions (ask the user, or use the default and record it in the checklist)

1. **Auto-attach magnets.** Default: yes, since the user asked to cut connector
   chores. **Reversed by the user, 2026-12-22:** the seated spreader waits for the
   platform's magnet switch (Engage), mirroring the release.
2. **UPPER GANTRY switch in the platform.** The player still operates it, so
   "no machine operates another" holds. Default: add it.
3. **Remote or call buttons on the rigs.** Default: the remote.
4. **Send unlocks per kind of trip or per route.** Default: per kind.
5. **Platform gate in mid-air.** Refuse to open, or allow jumping off like the
   lifts. Default: open only beside solid floor.
6. **Platform side.** One fixed side, or swing it around the hook toward the
   player's view. Default: fixed. Find out on the hip delivery.
7. **Tension with the operated-rigs rule** "don't add auto-align". The capture
   zone is auto-align limited to the final approach, while the player drives
   travel and height. Ask the user to judge it in playtest.

## Rollout decisions (user, 2026-12-19)

- The hip slice is accepted ("the crane feels good"); roll the ride out to all 31 routes.
- **Every seat holds its load once landed**: land, release the magnets from the
  platform, fly off, then fasten. This overrides "the holder stays engaged until a
  complete ring is secured" for crane deliveries.
- **Every trip is ridden** until Send exists; the console only calls the platform.
- **Arms:** releasing hands the weight to the shoulder (no console brake/transfer steps).
- **Backpack:** release after landing; the hinge closes itself with its own drive.
- **Core:** the rider drives it into the dock with the crane (held C through the guide),
  replacing the guide's self-drive.
- Code knobs added for the rollout: `lift_through` (arm upend over the cassette),
  `hook_above` (hook block height over the spreader), `seat_holds` (default true).

## Plan and agents

Opus 5.5 orchestrates, integrates, writes the GDScript and tests, and verifies
every result itself. Codex on **Astra 6.3, high reasoning** does every spatial
task: geometry, clearances, routes, models.

Progress (2026-12-19): tasks 1–5 done; task 4 passed ("the crane feels good"). Earlier: findings, defaults and the hip release decision are in the
[checklist](../../robot-workshop-playtest-checklist.md#crane-hook-ride-hip-slice--2026-12-19).
After the user's first look: calling happens at the console (the platform lands
beside it), the parked crane carries the ridden route's rig, and the manual must
teach getting in on a player's first crane use. Task 5 should read `design/game/crane-hook-ride/routes.json` and recheck the
platform helpers placed from the mast (the study used a slightly different envelope).

| # | Task | Agent |
|---|---|---|
| 1 | **Spatial study.** For each of the 31 routes, find a platform side, offset and size (start at 1.5 × 1.5 m, 1.1 m rails) that clears gantry, rigs, robot and parked equipment during the final approach. Place pickup and landing capture radii. Place the receiver lamps so they stay visible from the platform past each load. Pick the hook boarding spot at the floor. Output a table plus a coarse SVG; record any route where the side platform cannot clear. | Astra 6.3 high |
| 2 | **Platform and hook-block model.** Primitive or low-poly: grating floor, rails, gate, floor spotlight. Use coarse inflated boxes; the parts are temporary. | Astra 6.3 high |
| 3 | **Ride slice on the hip delivery** (`--stage=pelvis`). Call, board, camera-relative drive, pickup snap, travel under guarded motion, landing capture into the existing final waypoints, release, get off. The platform's envelope joins the crane's moving envelope. Keep the console for every other route for now. | Opus |
| 4 | **Stop for the user's playtest** of the slice. Nothing past this point until the user says go. Record the findings in the checklist. | User |
| 5 | Roll out the ride to all routes, using task 1's table. **Done 2026-12-19:** Astra measured all 30 routes ([rollout study](../../crane-hook-ride/rollout-study.md)); see the [checklist](../../robot-workshop-playtest-checklist.md#crane-hook-ride-every-route--2026-12-19). The console already offers only Call platform. | Opus (Astra for any route that fails clearance) |
| 6 | Crane remote, Send, unlock state in the save, ride-along. Remove the console, or keep it as the place to call the platform. Stage setup (`build_stages.gd`) still drives the console's movement commands from code. | Opus |

Process (AGENTS.md):
- one commit per task;
- `python3 game/workshop/tools/run_regressions.py --only …` for verification;
- no Godot windows and no diagnostics unless the user asks;
- no player-facing text except errors;
- new sections are data on the shared receiver: no bespoke controllers or new
  crane-contract flags.

Code to start from:
- `scripts/service_crane.gd`
- `crane_route.gd`, `crane_receiver.gd`, `crane_save.gd`
- `service_crane_console.gd`
- `mobile_work_platform.gd` and `platform_drive_controls.gd`
- `equipment_registry.gd`
- tests: `tests/crane_*_test.gd` and `head_crane_test.gd`
