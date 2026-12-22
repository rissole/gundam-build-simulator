The shared test kit

SceneTree suites extend `harness.gd`, or `workshop_suite.gd` when they need model
fixtures. In-scene suites extend `node_runner.gd`. Both adapters use the same
expectation recorder, frame waiter and checked JSON evidence writer.

`boot_workshop(stage)` and the desktop entry scripts share `instantiate_workshop()`.
`boot_workshop("pelvis")` supplies earlier work exactly as `--stage=pelvis` does.
`workshop_suite.stage()` uses `supplied_progress.gd` and checks every supplied
identity; this setup is distinct from player-input evidence.

`rig_input_section.gd` stages the player at a leg rig or foot rig control and
works it through `player_driver.gd` (`leg_rig_input_test`, and the diagnostic
`leg_rig_input_right_test`).

`crane_ride_check.gd` checks a ridden crane route's platform where its glides
end and rides a route end to end with the ride's own swept moves
(`crane_ride_clearance_test`, `crane_ride_hip_frame_test`,
`crane_ride_hip_waist_test`, `crane_ride_legs_test` and
`crane_ride_right_leg_test`, each from its own stage's fixture).

`aim_visibility.gd` is the stage runner's observer for the aim-point visibility
audits (`foot_aim_visibility_test`, `leg_aim_visibility_test`,
`leg_aim_visibility_right_test` and `hip_cylinder_aim_visibility_test`).

`player_driver.gd` sends keys, clicks and look motion through desktop input. Its
`walk()` follows real character collision. Teleport setup must use `stage_pose()`
or `stage_aim()` with a descriptive label. The historical foot connection suites
stage views.

`build_state(workshop, owner)` is an explicitly bound compatibility view used by
historical heel assertions. It does not select or mutate a runtime build cursor.
Run routine checks through `python3 game/workshop/tools/run_regressions.py`.
Expensive journeys require explicitly requested names through `run_diagnostics.py`;
there is no default full-suite run. See [coverage and migration](../TESTING.md).

Use `model_workshop.gd` for authored model/staging rules (presentation is inert),
`equipment_fixture.gd` for small real-physics scenes, and `source_fixture.gd` for
selected authored meshes with production collision projection. Tests of real
controller transitions must not stub those transitions. `boot_workshop(stage)`
remains for named diagnostic journeys; the routine smoke boots only once at foot.
