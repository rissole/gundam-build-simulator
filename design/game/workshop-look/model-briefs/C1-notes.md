# C1 notes: where the crane teleporter stands, and what the game changes

For the Workshop lead and Integration, not for the model run. The brief is [C1-teleporter.md](C1-teleporter.md).

**The user's pick, 2026-12-25:** "do a combo of A and C. a pad you stand on, with a waist-high rail and large operation button" ([painting](../paintings/crane-teleporter-final.jpg)).

**What it replaces.** The one crane console at (7.8, 22.8): post, plinth, yellow box, SERVICE CRANE board, live status board. E there stands the player on the crane's platform, wherever it hangs, so that nobody is ever cut off from the crane ([playtest 2026-12-24](../../robot-workshop-playtest-checklist.md#playtest-2026-12-24-cut-off-from-the-crane)).

## Places

| | Where | Why |
| --- | --- | --- |
| **Stand:** one pad, 1.2 across | (7.4, 0, 23.6), `rotation.y` 195°: open to the hall and the parts side, button toward the gantry | 0.9 m from today's console. **Today's spot lies under the waiting crane:** for both foot-socket trips the empty spreader hangs right over it, underside 1.67 m up, and the arm trips' spreader reaches z 22.71. Here the nearest one stays 0.38 m clear of a head |
| **Land:** the crane platform's deck, facing Operate | (9.40, 20.72) on 34 trips, (8.42, 20.10) on 10, else where the hook hangs | Unchanged, accepted. Its open side never faces the pad |

Measured headless on 2026-12-26, with solids in the pad's shape:

- The fixed floor round it is the same in all 25 stages. Free: 0.8 m to the aisle in front, 1.9 to the parked mobile platform, 1.95 to the leg tower's slab behind, 3.0 to the left lift. Headroom 8.2 m.
- None of the 44 trips' waiting platforms, hooks or spreaders touches it; the nearest platform is 1.8 m off.
- From four sides of the hall the player walks on without a jump and ends 0.11 m up, 0.7 m from the button, with it in sight. From behind, the rail stops them: they walk round.
- The pad is walked onto over a hidden cone, as stairs are ramps.

**Decided.** One pad, as today; whether the far end of the parts hall needs a second is still the user's open question. The button works from the pad and from the floor right in front of it, so a long part in the hands can never shut anyone out. No pilot lamp: the button is the lamp.

**Watch.** The manual's cue is amber too (#FFC71F). Idle light stays low, or the pad always looks like the next step. A waist-high button lies 50 to 58° below eye level from the pad's middle and about 34° from its front edge, so the player must look down: judge it in play. The far end of the duct is right only at this place and angle.

## Integration packet

1. `author_workshop_blockout.py`: `console` to (7.4, 0, 23.6), a new `console_yaw` 195; rerun, which moves `console_position` in every crane task; `hangar_layout.gd` hands the yaw on with it. `workshop_zones.py`: `crane_console` 1.2 square, 1.3 high.
2. `service_crane.gd` `_make_console`: the model with `rig_kit.gd`, lamps as own meshes; `console_node` becomes `Button`, and the prompt, `console_access_error` and the look at it aim at `Hand`; both boards and `physical_status` go (`status_text` stays, tests read it).
3. Solids: a cone, radius 0.74 at the floor and 0.50 at y 0.12; four posts; six boxes along the rail; the housing. Nothing for the duct.
4. `rig_kit.gd` `MATERIALS`: `gunmetal` to `grip`, `copper` to a new role in `platform_kit.gd` `ROLES` (#AA6840, finish 3). GLB copied to `assets/rig-kit/`.
5. Light: three lamp nodes and the button, dim idle; button bright when E works, dark when refused; on the press it sinks 14 mm and all flare, then the cut.
6. `crane_ride.gd` `_place_at`: measure from `console_position`, the pad's middle, not from `console_node`, which is now 0.46 m off it; `BESIDE_CONSOLE` 3.5 to 4.4 (the platform's furthest rail lies at 4.32).
7. Tests that stand the player 0.9 m north of the console now need the pad's own front, best one helper in `kit/player_driver.gd`: `crane_ride_test`, `crane_ride_routes_test` (its 3.0 m to the platform becomes 3.7), `crane_ride_journey_test`, `crane_controls_test`, `crane_teleport_test`, `crane_teleport_input_test`, `parts_trolley_machines_test`, `kit/crane_ride_check.gd`. Text or stubs: `manual_objectives_test`, `crane_console_refusal_test`, `manual_control_guidance_test`, `equipment_ui_review`.
8. New test: walk on from the hall, press, arrive; no trip's waiting crane within a head of the pad.
9. Text, "Crane console" → "Crane teleporter" throughout: the prompt's name, the manual's "Crane teleporter: Teleport to crane", "Move within reach of the …", "Move to see the …", "Move the ‹name› away from the …", "Clear the space at the …".
10. "Teleport to the crane at the crane console first." → "Teleport to the crane at the crane teleporter first." "Teleport to crane" stays, the user's words. Removed: SERVICE CRANE and its status board.
11. Landing spot's floor paint. Views that must look at the new place: `cameras.json` `crane-call`, `crane-bay`; `look_places.json` `crane-console-*` and the two before them.
