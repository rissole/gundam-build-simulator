# Routine tests and named diagnostics

The default command is `python3 game/workshop/tools/run_regressions.py`.
It runs the explicit routine inventory in `tools/test_inventory.py`, with four
workers, starting the cases that took longest in the newest finished routine run
first (cases without a time first of all), so no long case starts last.
`--only NAME ...` narrows it; `--list` lists routine cases only. New runnable
suites must be classified or discovery fails before starting anything.

A run exceeding 60 seconds prints a warning immediately and continues. Improve
the slow tests; increasing a timeout does not resolve a performance warning.
The final report includes wall time, slowest cases, correctness, input hashes and
whether the warning fired. Existing timeouts protect against hung processes and
are separate from the 60-second target. An assertion/engine error, nonzero exit,
missing summary, empty Python discovery, stalled exit or changed input fails.

Import assets separately with `./play.command --headless --editor --import --quit`.
The runner refuses to trigger an initial import implicitly. Warm run timing includes
fingerprinting, process startup, tests and final input checks, but no asset import.
Before the timer starts, the runner does one script-class/changed-import refresh
and launches every case with `GUNDAM_SKIP_REFRESH=1`, so `play.command` does not
repeat that ~10 s refresh per case (2026-12-18: full routine run 112 s → ~50 s).
Tests that write saves use per-process `user://` file names, because parallel runs
in other worktrees share one Godot user-data folder.

Routine cases also run with `GUNDAM_LEAN_MESHES=1`: headless, they skip the
render-only part of mesh merging (LODs and welded shadow meshes,
`assembly_render_group.gd` `lean`); the merged surfaces are the same. The
cases in `FULL_MESHES` (`tools/test_inventory.py`: `visual_models_test`,
`parts_hall_test`) keep the full path, as do diagnostics and direct launches
(2026-12-22: 201 → 162 s CPU over the routine cases run one at a time).

## Chest hand work

For neck box, walls, seat and pedals, add known movements in the authoring
row and reuse `scripts/hand_motion.gd`. Run `--only chest_pages_test` for
stock and page data or `--only hand_motion_test` for gesture changes.
The cue runner drives supported strokes from staged viewpoints. Keep live
stage cases until their specific checks have replacements. See the
[trial and limits](../../../design/game/handoff/swarm/PK1-pages.md).

## On GitHub

`.github/workflows/tests.yml` runs on every push to `main` and `swarm/**`: the routine cases
in 32 parts side by side (`run_regressions.py --jobs 4 --saves-made --shard 1/32` … `32/32`), dealt out by
`tests/case_seconds.json` (`tools/ci_seconds.py <run id>` writes it from a finished run), and on `swarm/**` also
`run_review.py origin/main...HEAD --no-regressions` in five parts. It uses the same Godot version as the Mac.

The runner batches cases of one save, starting with the deepest prerequisites.
Run without `--saves-made`, a shard makes its own chain of saves.
The runner contract forecasts a cold start with four workers using only the recorded
seconds. It assumes a fixture becomes usable when its setup job finishes. It excludes
checkout and import. Replace estimates with GitHub observations after a split.

For multi-section input scripts, list the source case and its section names in
`PARTS` in the section inventory. The original case name runs the first section.
Subsequent names append the section before `_test`. Each process gets a fresh
workshop. A direct script invocation without `--part` still runs the whole script.

```sh
git push -u origin swarm/<packet>
game/workshop/tools/ci_result.sh          # in the background: waits, prints result and failures
gh workflow run tests.yml --ref swarm/<packet> -f diagnostics="stage_sequence_test"   # by name only
game/workshop/tools/ci_result.sh <run>    # that run's result; the command above prints its link
gh run download <run> --dir <scratch>     # a failed part's logs, kept 3 days
```

A test that fails only there is still a failure: Linux and a slower machine have already
exposed one timing bug that the Mac hid. Times there don't count against the 60 s warning.
Free limits and what to push: [swarm plan](../../../design/game/christmas-swarm-plan.md#tests-on-github).

## Look pictures

`tools/look_shots.py photograph --out DIR` draws the running game on GitHub from the places in `tools/look_places.json` and downloads the
pictures ([how to use them](../../../design/game/review-process.md#pictures-for-anything-that-changes-how-the-game-looks)). It launches a
stage the way a player does, stands the player there, waits until no shader has compiled for 14 frames (volumetric fog blends over about
ten), and saves 1600x900.

- **The game's own settings:** Forward+, the project's quality settings, fog, shadows, contact shading, glow, antialiasing, the player's
  camera. No picture has been compared with a real Mac yet, so exact brightness and fine grain there are unproven.
- **Drawn by the processor** (Mesa lavapipe on Vulkan), so it says nothing about frame time. Draw calls and triangles do carry over.
- **Wider than the game's 1440x900:** the picture shows more at the sides, never less.
- Yellow cones, arrows and parts are the manual's cues. They pulse, so their strength differs between two pictures of the same thing.
- A place is `feet` (where the player stands) and `look`. `hud` shows the screen: `play`, `manual`, `paused` or `stages`. `first` lists what
  the player does before, such as taking a part, and `holding` the part that must give. `eye` and `fov` match a painted view exactly.
- Main's pictures are kept in GitHub's cache, not for download, until main moves. After a merge that changes the look, `gh workflow run look.yml --ref main -f only=all` draws them once
  for every branch; without it, each branch draws main's itself.
- `gh workflow run look.yml --ref <branch> -f mac=true` also draws six places on a GitHub Mac (artifact `mac`).

## Branch review: run_review.py

`python3 game/workshop/tools/run_review.py [RANGE]` (default `main...HEAD`) is
the reviewer's one command ([review process](../../../design/game/review-process.md)):
(a) `tools/review_rules.py`, the data and player-text rules in about a second
without Godot (the routine `test_review_rules` runs the same rules against
`tests/player_text_exceptions.json`, which only shrinks), plus `--check` of the
generators the diff touches; (b) the routine cases whose res://, class_name or
import closure, or staged-save fixture, reads a changed file, through
`run_regressions.py --only` (a test-kit `load()` inside one function, such as
the harness's workshop boot, counts only for suites that call it), at most 15
Godot cases without `--broad`, plus the walks of every changed page, which the
cap never drops: the summary lists each page with its walk's result, and names
the affected stages' walks that were not run; (c)
`tools/geometry_review.py` per affected stage ("Geometry review (tier 2)" below); (d) a
list, never run, of one targeted real-input check per changed page or machine.
Shared player-text extraction lives in `tools/player_text.py`
(`test_player_text_axes` uses it too).

## Cue walks

`cue_<stage>` cases walk a stage's manual pages from its staged save, with the
live guidance (`tests/kit/manual_walk.gd`, `tests/kit/cue_walk.gd`), and print a
`CUE` line an objective. A fault: nothing lit, a lit control or place no stand
reaches and sees, a press refused where the player stands, a page never reached,
another cue after a save and load, or an arrow that is not on a lit control while
no control is in hand (then on the machine's ghost). Each such machine objective
also prints an `ARROW` line. A page whose parts can be taken in another
order is tried that way too. `CUE_WALKS` in `tools/test_inventory.py` maps each
case to `stage[:from:to[:state]]`, counted in the manual's order; split a stage when its
walk nears 180 s on GitHub. A range does the work of every page before it first, so
the later ranges of a long stage start from a save partway through (`state`, see
`tests/kit/stage_recipes.gd`). `runner_contracts` fails if a stage has no walk or a
page is in two ranges or none.

```sh
./play.command --headless --fixed-fps 60 --script tests/kit/cue_walk_run.gd -- --walk=left_leg_build:13:24
```

- The open flight of a ridden crane trip is skipped (its boarding, glides and
  magnets are real): the `crane_ride_*` cases fly the trips.
- Moving the crane needs three physics ticks before anything sweeps against it.
- Teleporting the player with a two-hand part strands the part.
- A place refused from every stand: print the stand's id and position first. It
  may be in a room the player can't enter.

## Staged-save fixtures

Routine tests that start at a stage boundary (`STAGED` in
`tools/test_inventory.py`) load a save of that boundary instead of each staging
from scratch. Setup jobs running `tests/kit/stage_fixtures.gd` walk the shared
stage sequence once and save the workshop at every boundary the chosen cases
need, into `verification/stage-fixtures/<key>/<stage>.json`. The runner prints
`STAGE_FIXTURES <key>: making …` or `reused`.

- So that no setup job nears the case time limit, also on a slow GitHub machine,
  setup jobs hand over at left leg construction, left leg docking, the chest base,
  the chest's neck, the core frame's sides, the cockpit cage,
  the core shell, the booster bands, the booster turnover, the backpack, the head frame
  and the head arms
  (`FIXTURE_HANDOVERS`), and each mid-stage state is a job of its own.
- On GitHub one job makes all the saves (`--make-saves`) and hands them to the
  parts (`--saves-made`). A case whose save is missing fails at once and names
  the stage: look at the `saves` job first, its broken stage is the one cause.

- The key hashes the runtime inputs (scripts, scenes, assets and their
  `.import` settings, models, `tests/kit`, `project.godot`, `play.command`)
  and the Godot version. Editing a suite or a tool reuses the saves;
  older keys are deleted.
- A fixture can also be a mid-stage state (`tests/kit/stage_recipes.gd`): a
  boundary plus a few supplied console moves, made from that boundary's save
  after the stage sequence. `pelvis_flight` (the hip hanging in free flight)
  lets the hip delivery ride run as two cases: `crane_ride_test` (call to
  free flight) and `crane_ride_landing_test` (free flight to the closed jaws).
- A staged case starts as soon as its own stage's file exists; other cases run
  meanwhile. If the setup job fails, it fails the run and the staged cases stage
  themselves.
- Each test copies the save to its own `user://` file, loads it, then drops the
  save slot, so nothing it does writes back. A save that does not restore to its
  stage boundary is a save bug: the test reports an error and stages from scratch.
- Diagnostics and direct launches always stage from scratch.
- The staged tests start from a restored save, not from the live state right
  after staging. Their checks now also cover save fidelity at those boundaries,
  but no longer runtime state a save does not keep (the crane's route memo,
  the ride platform, listener caches, a pinned manual page). Staging itself is
  still checked by the setup job on every cold run, and live by the
  `stage_sequence_test` and `hip_order_probe_test` diagnostics.

### Known failing diagnostics — 2026-12-18

These named diagnostics already failed before the 2026-12-18 cleanup and refactor
(checked on the pre-change commit `9767a7f`); the refactor added no new failing
checks. Don't treat them as regressions:

- **Crane can't rise at the 20.6 m walkway (real game bug):** stage preparation for
  `head_sensors` stops with "service_crane up: Motion did not settle … wing left
  20.6 floorSolid", so `--stage=complete`, `stage_sequence_test` and
  `save_roundtrip_stages_test` fail. `core_delivery_test` and `backpack_delivery_test`
  fail on the related "Open the upper gantry" resume. (`backpack_preflight_test`
  passes since 2026-12-26: it left the upper gantry shut, and swept another
  build's rig once the idle crane had moved on to its next trip.)
- **Stale manual expectations:** `pauldron_delivery_test` and `head_crane_test`
  expect page/supply lists from before the 2026-10-25 manual redesign.

Expensive investigations require an explicit user request and named cases:

```sh
python3 game/workshop/tools/run_diagnostics.py --list
python3 game/workshop/tools/run_diagnostics.py --only arm_delivery_test
```

There is no default or `--all` diagnostic selection, and routine verification
cannot select diagnostic cases. Do not enumerate the diagnostic inventory to
simulate a run-all command. Diagnostics default to one worker. Files remain in
place where useful to existing visual-review inheritance; classification, not
filename suffix, determines which runner can execute them.

## Geometry review (tier 2)

```sh
python3 game/workshop/tools/geometry_review.py --stage foot [--pages F01 F02] [--checks placement,reach,walk,mechanism,structure]
```

A reviewer's geometry pass for one stage, in place of probe scripts and
walking a stage by hand. `--pages` takes a step (`F01`), a page title or
`<owner>:<index>` as the manual chapters name pages (what `run_review.py`
passes); without it, every page the stage fills. It exits 1 on a failing
check, prints a short summary and writes a JSON report to
`verification/geometry-review-<stage>-<time>.json`.

One headless batch (`tools/geometry_snapshot.gd`) restores the stage's staged
save (the runner's, made by its setup job if missing), writes a snapshot, and
the Python checks read it. The snapshot is cached in
`verification/geometry-snapshots/` by the runtime fingerprint the staged saves
use plus the snapshot script, stage, pages and checks: a second run of an
unchanged stage takes about a second. The script-class/import refresh runs
once per change of inputs (`--no-refresh` skips it).

- **placement**: each hand-carried part of the judged pages, in its fill-time
  state, is taken in hand at walkable stands all round its seat (8 bearings,
  2 rings, in reach and sight), with two natural held poses (walked up looking
  level, then aimed; stepped in while aiming). The grip settles through
  `apply_carry_intent`, then the game's own `targeting.update_target`, ghost and
  `components.access` (the real `SolidHandling` approach) decide. Fails: no
  stand accepts, a green ghost the click refuses, or under half accepted
  (warns under 90%, and when the part has no clear carry pose at any stand). It reports the refused stands and their refusals.
  A place on a deck that has moved since the grid was made is judged where the
  deck is now. A page that asks for a leg rig walkway HIGH has it raised, and is
  judged from places up on it: no place there fails, and a stand off it counts
  only for a green ghost the click refuses.
- **reach**: every seat of the judged pages, every control the stage operates
  (just before it does) and every kit handle the machine allows now has a
  walkable stand within `REACH` that passes `targeting.can_see` with the
  target's receivers and sight depth, standing or crouched. A point only the
  mobile platform's deck reaches (hip_reach_audit_test's rule) warns. A kit
  handle's declared stand must be walkable.
- **walk**: a 0.25 m grid of places the player's capsule (the controller's
  radius, height and floor angle) stands, flood-filled from the hangar spawn
  over moves it can walk (level, up its 7.6 cm step plus the slope, down any
  drop, capsule cast clear) and personnel lifts. Columns nudge sideways to fit
  stairs barely wider than the player. Fails: a declared work deck (platform
  kit `_Deck`, blockout walkways and landings, equipment `gallery.decks`) no
  walk reaches when an aim point of the pages is within reach of it; a stair
  ramp over 41° or more than 3 cm off the floor or deck at either end.
- **mechanism**: each kit control's handle (`rig_controls.gd`) swept through
  its range hits nothing but its own post; a toggle's clamp arms (`kit_pose`)
  hit no hangar or equipment solid (the workpiece is excluded). Machine travel
  axes keep their own guarded sweeps and `equipment_clearance_test`.
- **structure**: `rig_support_chain_test`'s own checks, run in the batch; only
  for `--stage foot`, the rigs-at-home state its ratchet describes.

Known findings live in `tests/geometry_review_known.json` (stage -> finding key
-> reason); a run that judges a listed one and finds it gone fails, and
`review_rules.py` refuses a new entry or stage, so the list only shrinks. It holds
the backpack struts page, worked from the ropes, which the check doesn't model
(`backpack_struts_input_test` does the page by input). `tests/test_geometry_review.py` (routine) checks the rules
on hand-made snapshots.

Proofs (2026-12-23, `git worktree` of the old commits with these two tools
copied in): placement fails F01 at `18bafc0` (5 of 28 stand samples accepted,
"Blocked. Pull it clear first.") and passes on main (28 of 28); walk fails
`hip_frame` at `7b77b17` (both hip gallery decks unreached: the east had no
stair, the west box steps) and passes them at `1a8d91c`, where it still fails
the leg walkway stairs (a ram stub 0.2 m up through the stair head, fixed by
the platform kit `3b61e82`); mechanism reports a block injected into the foot
roll handle's path (`--geo-inject=handle` on the snapshot script).

It does not judge looks, feel, wording or design intent, whether a person
would think to stand there, crane rides (their routine tests do), rope access
or crane-ride stands, crouch-walking under low obstacles, or machine travel
mid-motion. Staged positions, not walked ones: player evidence stays with
real-input tests and playtests.

## Aim point audit

`python3 game/workshop/tools/run_diagnostics.py --only aim_point_audit_test`

Expensive (about 47 s); run it after major geometry, content or interaction
changes, not as routine verification. It runs the shared stage sequence from a
fresh workshop with an observer in `build_stages.gd`. Just before each staged
control use, and each connection fill (one at a time, in authored order), it
samples 640 viewpoints within reach of the aim point. It keeps those with a
head's clearance (0.15 m) and runs the real `targeting.can_see` from each.
Below 5% of clear viewpoints fails as buried; below 15% prints `AIM NARROW` for
review. Each result names the top blocking parts and any solid that encloses the
aim point. Evidence: `verification/aim-point-audit.json`.

It judges geometric sight from free space only, not whether the player can
walk, ride or hang there. Foot chapters (supplied in one step), magnetic
connectors (supplied rig state) and controls staging never operates are outside
its scope; unmatched staged actions are listed as `AIM UNMATCHED`.

The foot's connections have a cheap routine version:
`python3 game/workshop/tools/run_regressions.py --only foot_aim_visibility_test`
(about 8 s, staged from the `foot` boundary). It runs the four foot stages page
by page, each page's structural parts and then its hardware, and audits every
connection before it is filled from 96 viewpoints (48 directions at 0.6 and
1.4 m). Under 5% fails; under 15% prints `NARROW`. Aim points buried before the
FA-02 switch and fixed by a later phase are listed in its `KNOWN`, and it fails
once one of them is visible, so the list only shrinks.

`leg_aim_visibility_test` (left leg, staged from `left_leg_build`) and
`leg_aim_visibility_right_test` (right leg, staged from `right_leg_build`),
both routine and about 12–16 s alone, apply the same audit
(`tests/kit/aim_visibility.gd`) to the leg pages' foot-side connections while
that leg build runs: the ankle flange's four washers and four bolts and the
shin disconnect's plug. Each must also lie outside every foot solid (`FA-`, and
the prepared right foot's mirrored `R-FA-`, its shells included since FA-02
Phase 3): the sight check sees through a receiving body, so on the left leg a
buried point would otherwise still pass. The right foot's mirrored context is
not the right leg's receiving body, so its shell boxes do block viewpoints there.

## Platforms and floating pieces

`platform_kit_test` and `rig_support_chain_test` are routine, staged from the
`foot` boundary. The first checks every stair the platform kit builds (each
one a hidden ramp of 41° or less, flush at both ends), the rail heights and post
spacing, and the leg walkways' drop bars. It walks the player up and down every
stair by real input, with W held and with Shift+W. It takes about 25 s under
load. The second checks every kit piece's `carried_by` chain down to the floor,
with the walkways at home and at HIGH, and with the leg rig's carriage, fork, table
and cart at and between their stops. It also lists every visible rig mesh
whose touching group reaches neither the floor nor other structure, per rig, in
`tests/support_chain_known.json`. Those counts only go down: rewrite the list
with `WRITE_SUPPORT_CHAIN=1`, which refuses a rise.

`leg_holder_look_test` (routine, staged from `left_leg_dock`) poses the leg rig through
its machine states, left and right, and allows no drawn piece of the strongbacks, towers
or hip clamp more than 2 mm into another moving group or any part into a solid or the leg
(`FITS` and `ON_SOLID` list the pairs that share space by design). It also slides each
brace along its stroke against the leg, the other braces and the handles, and holds the
mesh sharing and the triangle and draw-call budget.

`leg_station_look_test` (routine, staged from `left_leg_dock`) poses the leg rig
through its machine states and allows no drawn piece of the station more than 1 mm
into another moving group, the leg, the pallet, the foot rig or the strongbacks
(`NESTED` lists the pairs that share space by design). It also checks that the
drawing follows its solids, the lead screws' thread, the handles thrown both ways,
the ghosts, the lever seats and the triangle budget. `leg_station_look_right_test`
repeats the states with a leg on the rig from `right_leg_dock`.

`hip_rig_look_test` (routine, staged from `hip_frame`) poses the hip rig's drawn structure along
every stroke and allows no piece more than 2 mm into another moving group, a handle, a
person at a handle, a full socket (turned every 5°, lifted out, landing on the hip), the keel on the
drawer or the rack's loads. It also searches for same-facing coplanar faces and holds the budget.
`hip_rig_look_built_test` (staged from `pelvis`) reads the rig against the finished hip and its lift, and
`hip_rig_look_inserts_test` (from `pelvis`) with each later module's insert fitted, `hip_rig_look_core_insert_test` with the built core on its own. Each prints, without failing,
the clashes that need a mechanism or layout change.

## Look-demo equipment clearance

`python3 game/workshop/tools/run_regressions.py --only equipment_clearance_test`

One fresh boot (~4 s). It poses the real leg rig, foot rig, foot carrier, heavy
module rig, gantry hooks, access fronts and crane trips in each state the
look-demo foot, legs and hip pass through. It measures coarse inflated envelope
boxes against the solids with shape queries. Rows below the 0.5 m margin fail,
apart from named rules in `_deferral`, which print as `DEFER` and are held by a
ratchet (`tests/equipment_clearance_deferred.json`, worst clearance per rule,
member family, envelope and state family): a new or worse entry fails. The
proposals P1–P3 of the
[clearance audit](../../../design/game/equipment-clearance-2026-12-20.md) are
resolved and defer nothing. One rule is in force, a known shortfall decided with
the design:
- **B3 raised clamp beams** (user approval 2026-12-23,
  [as built](../../../design/game/rig-redesign/foot.md#tip-up-clamp-beams-built-2026-12-23)):
  raised, the Foot cradle's beam frame stands 0.46–0.48 m from the coarse foot
  shell and 0.37–0.41 m from pallet #2's box (drawn pieces: 361 mm and 250 mm).
  It covers only the tipping solids (`ClampBeam`, `ClampBeamCross`,
  `ToeCarriageBar`), those two boxes, and the foot on the foot rig at dispatch
  or the right foot's crane landing: 7 entries, worst 0.37. The test itself
  proves the guard: the beams 5 cm nearer are worse than the ratchet, and the
  same row from another solid, box or state is a plain failure.

 After a
deliberate change, rewrite it with `WRITE_CLEARANCE_RATCHET=1` and review the
diff. The moving leg holder is also checked against the floor, table and fixed
solids, and one swept check runs the empty holder's real `motion_error` from
the dock back to a re-grip of the queued right leg. Evidence:
`verification/equipment-clearance.json`. No reach or rendering.
P2 (the gantry's hold through the rear skirts) is built: the hip grip at the
PV-100 horns is measured like other equipment, its noses, heads, posts and hooks
as contacts (armour only) and its arms and handles at the margin, with the hip's
slide toward the gantry and its 1.30 m descent sampled every 10 % and the hooks
part-way through their stroke. `gantry_grip_test` (routine, one boot) checks the
grip's positions against the design, the hook stroke and pin keepers, every
pair of strokes of each side's two hooks (reachable pairs never pass into each
other), the approach, the hook interlocks (order, one stroke at a time, the
opening resume gate), a paused and resumed hook and its saved stroke;
`author_hip_build.py --check` audits the housing crown and horn zone in the hip
data.

## Coplanar surface regression

`python3 game/workshop/tools/run_regressions.py --only workshop_surfaces_test geometry_surface_audit_test`

`workshop_surfaces_test` builds the real authored blockout, gantry detailing,
lift cars and mobile platform in a small fixture. It checks parked and open/raised
poses without booting robot stages or rendering. Overlapping same-facing triangles
within 0.25 mm fail; opposite-facing contacts and shared edges are allowed.
The detector sorts mesh bounds along the widest axis to skip distant pairs.
The fixture has a five-second build/scan budget (process startup is separate).
Findings include node paths, triangle vertices, normals, separation and overlap
area in `verification/workshop-surfaces.json`; the console lists offending pairs.
An injected duplicate of the actual transverse table verifies detection.

There is no baseline allowlist. The initial 2026-10-28 run found 113 parked
and 111 open/raised mesh pairs. After repair the fixture passes both poses over
652 meshes in 0.982 seconds (setup and scan); this does not establish rendered
appearance or player acceptance.
Coverage excludes robot meshes, hangar dressing, other equipment constructors,
faces within the same mesh node, and intermediate motion. The smaller
`geometry_surface_audit_test` validates the detector's contacts, tolerances,
transforms and conservative opaque-box occlusion; it does not audit game content.

## Coverage migration

This table maps the previous runnable inventory to its retained assertions and
replacements. Cases retained as diagnostics have not been claimed as freshly
passing. The fixture setup is supplied state, not evidence of player access.

| Previous cases / assertions | Routine replacement or retained diagnostic |
| --- | --- |
| assembly_model, state, pitch_model, pockets_model, supported_model | Routine model suites: inventory, dependency cycles, wrong variants, exact identity, supported transfers, atomic rejection and supported returns. |
| robot_content, leg_content, part_variants, source_assets | Routine data/source coverage retained. Robot content now consumes the production content loader. |
| zone_register, geometry_surface_audit, interaction_outline, manual_diagram_cache | Routine small fixtures retained; geometry algorithm coverage does not imply a whole-workshop surface audit. |
| nested_runtime, centered_carry, access_lift, mobile_platform, wide_elevators | Routine real-physics fixtures retained. Shared equipment fixture extracted into `kit/equipment_fixture.gd`; no dependency on the wide-access test body. |
| pitch_interface | Routine actual imported triangles and interface checks retained. |
| chest_content, shoulder_content | All existing assertions retained in isolated source fixtures using production procedural mesh and collision projection. No preceding build or hangar boot. |
| workshop_launch | Replaced by workshop_smoke: one actual startup, explicit initialized/paused state, equipment registration, ownership, initial manual, fresh boundary and Escape input. |
| stage_flag | Redundant replay deleted. stage_contract tests actual orchestration with controlled completion, failure/invalid boundary stopping, unknown-stage rejection and paused handover restoring both input modes. Actual complete-boundary checks remain in diagnostic stage_sequence; CLI argument launch remains stage_launch. |
| crane_pickup | Routine crane_policy checks actual authored ordering, refusal without skipping, carry/delivery/put-back menus, interrupted Stop/Resume, incomplete rig rejection and exact reacquisition. Full physical transfer/beam continuity remains a diagnostic. |
| pelvis_delivery, chest_delivery, core_delivery, backpack_delivery, arm_delivery, pauldron_delivery, head_crane, head_closure | Routine receiver_contract checks real model seating, wrong source/occupied-zone rejection, actual mounted transform, retention, partial rig, release and closure gates. Specialized controller behavior, complete delivery sequences, correction paths and full-scene interactions remain named diagnostics. |
| arm_cassette, backpack_fixture, indexed_leg_rail | Named diagnostics retain their unique shared fixture, clamp and rail sequence coverage. They are not silently substituted with fake controller decisions. |
| backpack_preflight, pauldron_preflight, head_preflight, core_content | Named diagnostics retain full payload/rig paths and unique obstruction/clocking checks. |
| mirrored_leg_content, stock | Named diagnostics retain physical source contacts, holder switching, canonical runtime stock bodies and task-switch identity checks. |
| parent_sequence, pitch_desktop, pitch_swapped_desktop, pockets_desktop, manual_candidates | Named diagnostics retain full desktop/manual integration. Pitch build helper stays available to explicitly requested visual review. manual_candidates retired with the manual browser (2026-10-25). |
| robot_workshop, wide_foundation, wide_access, stage_sequence, stage_launch | Named diagnostics retain stage journeys, actual equipment integration and full-blockout motion. Startup and local controller coverage are routine; long sequence success is not inferred. |

New staging_policy exercises production right-foot preparation with a real model,
checks preservation of left-foot source stock, candidate filtering and foot-carrier
transfer. It found the shared right-pad recipe's
fallback consuming left sleeves; mirrored fallback now stays in authored mirrored
stock. Presentation collaborators are inert only in this model-focused fixture.

The long existing lift fixture yields 1 ms of wall time per simulated physics
frame to let Jolt workers drain; its physics ticks and assertions are unchanged.
A benchmark exposed worker-pool exhaustion without pacing; this is not retried
or ignored by the runner.

New equipment_motion exercises the shared registry policy with isolated real
physics: thin obstacles between samples (including articulated rig shapes),
category masks, held-load identification, outline targeting and cleanup, route
corners, shelf cargo overhang, and production loaded-crane/rail waiting, return
and automatic resume. Crane projection alone is substituted; the rail uses its
real articulated holder geometry with a small supplied payload. Receiver contact
exclusions are checked independently from unrelated loose obstacles. These are
controller contracts, not full authored load-route diagnostics. The existing
mobile_platform case covers onboard desktop input, vehicle steering, acceleration/braking, pause/focus-loss release, loose-pile nudging and pinned/fixed/turning obstruction, arbitrary pose/height saves and held vertical travel;
access_lift checks obstacle identities alongside its established rider behavior.

New runner_contracts uses tiny Python subprocesses for classification, named-only
diagnostics, error/exit/stall gates, changed input rejection and warning behavior.
It does not recursively execute Godot suites.

The previously deleted old-room geometry, walking, targeting and access suites
remain retired. Human playtesting owns walking, visibility, reach and usability;
no automated result in this table establishes those outcomes. No rendered review
is implied or required by routine verification.

## Measured result — 2026-10-25

Three final warm runs passed all 28 routine cases in **8.82 s, 8.72 s and
8.77 s** wall time measured around the entire runner process. The runner's own
reported times were 8.762 s, 8.668 s and 8.719 s. Each run retained unchanged input
hashes and passed 2,151 Godot assertions plus 20 Python tests (9 runner contracts,
11 source-asset checks). No asset import was performed; existing imports were used.
The 29 named diagnostics and rendered reviews were not run.

Local machine-readable evidence: `verification/fast-suite-warm-benchmark.json`
and the three report paths it records (ignored verification artifacts).
The earlier failed worker-exhaustion run is also retained locally; final timings
include the lift fixture's scheduling fix and are not automatic retries.

`held_control` uses the production desktop adapter and targeting access in an
isolated physics fixture. It checks latched callbacks, free look, release through
pause/modal/consumed input, destroyed controls, initial reach/sightline/interlock
refusals, and unchanged tap dispatch. `workshop_smoke` covers the startup integration;
these checks do not establish panel visibility or player acceptance.

`rig_target` exercises the reusable ghost/readout helper with nested assembly and
captive-hardware meshes. It checks world poses, reuse across target movement and
idle, model invalidation, absence of collision/target metadata, and independent
axis tolerances. Shader configuration is checked headlessly; pulse appearance,
readability and rig integration remain unreviewed until their later phases.

`leg_rig_controls` drives the production v2 leg rig controller with real holder
geometry and a small supplied leg/hip model. It preserves the legacy endpoint
pose comparisons and checks physical hold/drag/tap controls, the foot support's
spread-then-slide hand mapping and speed limit, turnover stops and cyclic roll
detents, lever notches and retargeting, travel interlocks, both end stops, and
RISE/LOWER seating and supported unseating. The nested child's node, mesh and physics
poses follow every intermediate tilt between input and physics ticks. Clamp
release/reversal/reacquisition, empty return, NEXT LEG, condition lamps, fixed
manual-objective ghosts, lower-front queries and occupancy, and v3 at-rest saves
are covered. The save fixture observes every registry motion transition, including
an interrupted table trip after a newly completed support stroke; v1/v2 snapshots
are rejected. `rail_endpoint` checks exact, single-install RISE arrival at 60 Hz.
`leg_ride_out` and `leg_ride_out_right` ride the leg cart out the whole lane by desktop
input: refusals, boarding at a run, a stop, stepping off, saves loaded on the step.
`leg_ride_dock` and `leg_ride_dock_right` go on from the bay: the button's two holds,
lowering, the ride home, and (left) taking the leg off again. The middles of the long tower strokes and of the ride home are supplied.
`foot_rig_dock_input`, `foot_rig_home_input` and `foot_rig_pallet_input` (kit
`foot_rig_input_section.gd`) run the foot rig's buttons, lever and ring from stop to
stop at their own speed, nothing supplied in between: the foot from its cradle to the
leg, the empty rig home, the pallet fetched. The first also stops a lift by a press, an
obstacle and walking off. In all of them at least 60% of
the load's box (rays against collision shapes, the part above the floor) stays in
sight from the post; the old console's stand fails the same measure. They also sweep the
ring's whole turn, with the foot, empty and with the pallet. `foot_rig_refusals` (with
`_dock` and `_right_dock`, one cycle in three parts) has the stage runner work both feet
through the cycle and checks that no refusal of the foot rig
or the leg clamp handles names a control that is refused itself. With each leg built it
also walks the turnover: in every state on the way rear up and back, controls let go part way
and a brace drawn back included, it does what each refused control says until that control goes.
`foot_rig_ghost`, `foot_rig_ghost_right` and `foot_rig_ghost_cradle` have the runner work
every foot rig row of the manual after a player's launch (`launch_fixture`: the world built a
step a frame behind the loading bar, not in one call as `boot_fixture` does). The ghost is
every mesh the row moves, where it then stops, and is there before anything moves; the lit
control is the whole lever, ring or button; and on another machine's row, a page turned to
by hand or a finished page, no foot rig ghost, outline or marker is left. They hold every
machine's ghost to its own rows. A test of what machines connect while they are built starts
with `launch_fixture`: the one-call boot hid this fault.
`knee_ram_input` and `knee_ram_input_right` click the knee axle in from the walkway and swing it home
by keys, reading the view, reach, drive, pitch and the cap's gate. `knee_ram_stops` lets go, pauses,
stands behind the bar and reloads with the ram drawn.
`knee_ram_carry` picks the right axle up away from the leg, holds it turned for that leg, offers it from
every spot on its walkway, and saves and reloads there. They start at the recipes `left_knee_axle` and `right_knee_axle`.
`leg_clamp_handle` and `leg_clamp_handle_right` throw the leg clamps' sprung handle by
mouse pulls: refusals, a short pull that springs back, release, grab and release again at
the hip, (left) a throw back while the clamps run, and closing the right clamps at the
table. They check that the view and the player hold still for the pull, that from the snap,
E still down, the player can turn to both clamps while they run and walk off, that the
clamps never move the handle, and (left) that a rig applied with its clamps part-way runs
them on to the nearer end. The table, cart and tower moves between are supplied.
`leg_rig_input` (kit `rig_input_section.gd`) works every leg rig and foot rig
control through desktop input across the left leg, from the `left_leg_build`
staged save to the right leg's start (the diagnostic `leg_rig_input_right` does
the right leg from `right_leg_build`): the player is staged at the control's
stand and aims at it, then taps E, holds E or holds E and moves the aim (sticks
and gallery levers). Each check asserts the aimed prompt, then that the motion
starts within a few ticks or the prompt names the refusal. Started motions jump
to a supplied, validated end state and non-rig work is supplied, so it is input
evidence, not completion evidence (the stage sequence completes the motions).
`equipment_motion` checks held TRAVEL and the lever's table drive against real
named obstacles, retained progress, reversal/release and automatic resume, while
preserving query-box reuse checks. `joint_restraints` checks the support, turnover,
lever and travel brace gates independently of other interlocks.

The leg, arm/cassette/preflight and pelvis diagnostics and their shared section
helper use v2 rig controls and explicit gantry-front operations. They run only
on request.
Recorder edits also use explicit fronts, support pulls and lever throws. One RISE
hold spans the tilt/dock cut; edit tests check its time budget without rendering.
Real-content seating and full journeys remain named diagnostics. Panel readability,
control feel and rendered presentation require separate player or requested visual
evidence.

`gantry_fronts_test` is a routine isolated controller fixture: both labelled panel
banks, independent OPEN/CLOSE and reversal, named equipment occupancy, manual
state/effects/control cues, version-2 saves and version-1 rejection. It drives the
production crane's loaded and empty crossing waits and lower-front arm wait without
a workshop stage replay. Existing rope and crane fixtures retain rope/rider/cable
holds and route-envelope coverage. These checks do not establish player acceptance.
