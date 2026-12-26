# Project sources and review entry points

All paths below are relative to the Gundam Build Simulator repository. Inspect the
current files and discover new module equivalents; this map is not a fixed module
or page inventory.

## Product and assembly design

- `GAME_DESIGN.md`: collecting/manual-focused gameplay, desktop first, future AR,
  comfortable carrying, current pockets and storage behavior.
- `design/game/workshop-state.md`: current status, active rules, open decisions,
  human checkpoints and a table of which design document to read when.
  Read it before continuing workshop work. Record player findings in
  `design/game/robot-workshop-playtest-checklist.md`. `design/game/history/` holds finished
  work orders, superseded plans and evidence; open those only when a current
  document links to a specific one.
- `ROBOT_DESIGN.md` and `design/legs/foot-and-ankle/`: mechanical design and assembly
  references. Start with `assembly-and-review.md`, `actuators.md` and `hardware.csv`
  when working on the foot/actuators.
- `design/game/foot-prototype-plan.md`: shared assembly architecture and the
  **Manual and assembly visual review** section. Read that section when planning
  or performing rendered review. Derive the current affected-page inventory from
  definitions rather than preserving the plan's historical page count.
- `game/workshop/assets/foot-fa02/sources.json`: the foot's physical source
  identities, part numbers, part frames, owners, stack partners and hole axes
  (`tools/author_foot_sources.py`; Python reader `tools/foot_sources.py`).
  `models/foot-fa02/identity-map.csv` maps the FA-01 ids onto them. Use the
  corresponding source package for another module.
- `models/foot-fa02/README.md`: FA-02 model provenance and export details;
  `models/foot-fa01/` is identity history only.

## Authoring and runtime

The current desktop project is `game/workshop/`:

| Path within project | Responsibility |
| --- | --- |
| `README.md` | Current launch controls, verification commands and known limits |
| `assets/assembly-definitions.json` | Shared pad/parent recipes and part definitions |
| `assets/heel-pads.json`, `assets/pitch-workshop.json` | Scenario inventory, build instances and initial locations |
| `assets/pitch-actuator-definitions.json` | Generated actuator/parent recipe overlay |
| `tools/author_pitch_actuator.py` | Authoritative pitch recipe generator; edit before regenerating JSON |
| `assets/foot-fa02/` | The foot's sources: byte copies of the FA-02 model GLBs, `pending.glb` placeholders and `sources.json` part frames, all written by `tools/author_foot_sources.py`; loaded by `scripts/foot_sources.gd` |
| `scripts/assembly_model.gd` | Input-independent slots, ownership, prerequisites, inventory and supported returns |
| `scripts/workshop_content.gd` | Scenario loading and slot-level recipe patch materialization |
| `scripts/component_interaction.gd` | Generic targeting, geometry projection and component carrying |
| `scripts/workshop.gd` | Bootstrap and public interaction facade |
| `scripts/build_stages.gd` | Stage names, the `--stage` flag, boundary checks and scripted progression |
| `scripts/player_controller.gd`, `scripts/desktop_input.gd` | Player motion and desktop/modal input |
| `scripts/targeting.gd`, `scripts/workshop_world.gd`, `scripts/primitives.gd` | Target/ghost projection, world construction and cached materials |
| `scripts/equipment.gd`, `scripts/equipment_registry.gd`, `scripts/hand_slot.gd` | Equipment contract, interlocks and shared hand ownership |
| `scripts/motion_sweep.gd`, `scripts/pose_codec.gd` | Shared swept-motion checks and pose serialization |
| `assets/workshop-layout.json`, `tools/author_workshop_blockout.py` | Authoritative hangar, rail, lift, shelf, parent and crane geometry read by Python and runtime |
| `assets/leg-prototype-*.json`, `assets/robot-*.json`, `tools/author_leg_prototype.py` | Structural leg base content, the robot extension and generator/audits |
| `scripts/hangar_layout.gd`, `scripts/indexed_leg_rail.gd`, `scripts/service_crane.gd`, `scripts/lift_shelf.gd`, `scripts/work_access_lift.gd` | Hangar layout and its leg holder, crane, shelves and lifts |
| `scripts/supplied_progress.gd`, `scripts/workshop_automation.gd` | Declared setup and public automation seam |
| `tests/kit/` | Shared test harness, desktop player driver and JSON evidence output |
| `scripts/hud.gd`, `scripts/manual_diagram.gd` | Runtime component lists and model-based illustrations |
| `scripts/part_storage.gd`, `tools/render_part_images.py` | Storage labels, catalogue images and their generation |

Use imported GLB transforms when deriving Godot poses. The manifest's custom
Blender-axis position metadata is not a Godot transform. Compatible hardware can
have different baked mesh orientations even when node bases match. A receiving
slot's `pose_source` identifies both its expected source geometry and pose; the
slot occupant's UID identifies the consumed inventory piece.

## Verification and capture

Run from the repository root, choosing the suites affected by the change:

```sh
python3 game/workshop/tools/author_leg_prototype.py --check
python3 game/workshop/tools/run_regressions.py --list
python3 game/workshop/tools/run_regressions.py --only assembly_model_test test_foot_sources staging_policy_test
python3 game/workshop/tools/run_regressions.py
```

The default runner selects fast model/component/source tests and one startup smoke.
It warns above 60 seconds and reports slow cases; improve tests instead of raising
the performance budget. Expensive journeys and route audits require an explicit
user request and named `run_diagnostics.py --only NAME ...` cases. There is no
run-all diagnostic mode or automatic fallback. See `game/workshop/tests/TESTING.md`
for coverage migration. Logs and hashes remain local; engine errors and changed
inputs invalidate results. The one game still launches through `./play.command`.
Human replay is tracked separately from automated passes.

The README also lists the state and pocket-model suites. Input tests drive the
normal desktop adapter and actual targeting/physics. `tests/pitch_build_test.gd`
compares installed mesh vertices with slot source geometry; `tests/pitch_build_test.gd`
also checks station and foot rotation. Extend those paths
or add a focused module runner when introducing new behavior.
These tests do not replace visual inspection or establish complete
collision-free assembly paths. The FA-01 bore check (`pitch_interface_test`)
and its rendered review tools (`pitch_visual_review.gd`, `tools/pitch_review.gd`,
`build_pitch_review_gallery.py`) were retired with the FA-02 identity switch;
an FA-02 clevis and pin bore check returns with the 08a ankle core.

`tests/workshop_visual_review.gd` has rendered capture helpers. A generalized
capture runner for all foot pages remains to be implemented. Inspect
current support before invoking any command; no `--review-manuals` flag exists.

Keep generated project evidence under the ignored local
`game/workshop/verification/` directory or the new module's equivalent.
Examples produced by the current checks include `pitch-build-audit.json` and
`multi-build-audit.json`. Inspect the run's scope, date and hashes; historical
passing results do not approve new actuator or module content.
