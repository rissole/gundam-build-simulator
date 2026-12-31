# AC2 handoff

Each number is a page within its stage. Prior passes come from the packet. Walked and passed count local single-page runs. Mended pages are included in passes. Earlier work is supplied from the shared fixtures. These headless checks do not establish player acceptance.

| Stage | Prior passes | Walked | Passed | Mended | Failing | Still to walk |
|---|---|---|---|---|---|---|
| top_collar | 1–2 | 1–3 | 1–3 | 3 | — | — |
| cockpit_hinges | 1–7, 9 | 1–9 | 1–9 | 8 | — | — |
| top_frame | — | 1–4 | 1–4 | 1 | — | — |
| top_roof | — | 1–4 | 1–4 | 1–2 | — | — |
| top_nose | — | 1–5 | 1–5 | 3–4 | — | — |
| front_frame | 1–2 | 1–6 | 1–6 | — | — | — |
| front_left | 1–2 | 1–7 | 1–7 | 6–7 | — | — |
| front_plates | — | 1–7 | 1–7 | 1, 7 | — | — |
| front_tunnel | — | 1–4 | 1–4 | — | — | — |
| front_join | — | 1–4 | 1–4 | — | — | — |
| hatch_catch | — | 1–2 | 1–2 | — | — | — |
| hatch_opener | — | 1–6 | 1–6 | — | — | — |
| hatch_frame | — | 1–7 | 1–7 | — | — | — |
| hatch_works | — | 1–10 | 1–10 | — | — | — |
| belly_rails | — | 1–13 | 1–13 | 2–3 | — | — |
| belly_plates | — | 1–4 | 1–4 | 1, 4 | — | — |
| belly_panel | — | 1 | 1 | 1 | — | — |
| belly_covers | — | 1–4 | 1–4 | 2, 4 | — | — |
| chest_ties | — | 1–5 | 1–5 | 5 | — | — |
| cockpit_windows | — | 1–6 | 1–6 | — | — | — |
| cockpit_ride | — | 1–4 | 1–4 | — | — | — |
| back_right | — | 1–8 | 1–8 | 7 | — | — |
| back_left | — | 1–5 | 1–5 | 3, 5 | — | — |
| chest_backs | — | 1–2 | 1–2 | 1–2 | — | — |
| left_chest_shoulder | — | 1–4 | 1–4 | 4 | — | — |
| left_chest_rack | — | 1–2 | 1–2 | — | — | — |

## Findings

- Cockpit hinges 8 skipped release because direct installation left no magnets attached. The split walk now supplies through the eyes and flies the door to the hinges before pinning. Pages 8 and 7 passed. The release cue named the magnets.
- Collar 3 reproduced on CH017 and CH026. The roof collision boxes block views that clear the visible roof. On the stand the roof now checks the actual mesh and other obstacles when its box hides the target. Both bolts passed crouched, and page 2 passed.
- Both neck beams hit the stand on exact contact. Moved the rails under both ends and recessed the collision face 1 mm. Frame pages 1 and 2 passed. Roof 1 hit a web shoe at x -8.424 m. Shifted the roof stand 15 cm west. Roof 1, frame 1 and collar 3 passed there.
- Front armour boxes hid cams, trim and a screw. Applied the same visible mesh check to the front on its stand. Left 7 and plates 7 passed. Plates 1 cams passed. Both chin plates now hang from the forward rim and clear the chest lift at an angle. Lowered the outer stand rails, with the lower jaws retracting when the hooks engage. Front plates 1 and 2 and frame 1 passed. Left 6 accepted the chin. Both upper forks overlapped the lower face plate by 90 mm. Shortened the tips by 120 mm. Left 6 and 7 and plates 3 passed.
- The belly skins’ axis-aligned boxes hit the rails and hid ribs and fittings. Measured bounds in the bed frame from the exported vertices. Plates 1–3 and panel 1 passed with oriented boxes.
- Ties 5 was skipped because supplied assembly marked all six tie threads wound. Restored the hand placement state for the tie parts. All six winding objectives and ties 4 passed.
- The walk completed the pump with the hoist parked and the frame still down. It now aligns, raises and lowers the hoist, checking the straps at the hook. The strap webbing could not take an outline, so a shared steel eye carries the cue. Right 7 passed. Left 5 reached the screw row but CH027 was hidden. Moving the aim point 70 mm along the axis gave 30 clear views in 130 samples. Left 5 and right 8 passed.
- Nose 3 and 4 hit the front crossbar at z -0.85 m. Moved the bar behind the nose at z -0.61 m. Nose 2–4 passed.
- The walk assumed every machine action had an explicit completion condition. It now uses the page owner for a seat without one. Both back delivery pages passed.
- Shoulder 4 was supplied already plugged before any bolts were fitted. Supply and restore now leave the connector loose until the four bolts are tight. Pages 4 and 3 passed.
- Roof 2 placed the lifting eyes over air. Moving the eyes onto the ring web 380 mm out gave five clear hoist angles per half in 32 samples. Roof 2 and 3 passed.
- Kept crane_ride_crown_test. The packet described it as unregistered, but cases_boosters.py already registers it at head_sensors. Removed the duplicate entry after runner_contracts detected it. All 35 runner tests passed. It uniquely drives the deliberately low straight approach and checks the suspended parts for crossings. No crossing occurred before the lift. The stale shelf warning failed, the exact lift-only sequence passed with all 28 checks.
- Middle slides and fixed channels hit the support posts. Moved the posts 80 mm behind the work and extended the clamp arms. Rails 2, 3 and 13 passed. The pull strap also needed a box aligned to its slope. Belly plates 4 and 3 passed.
- The cover folds hid four screws behind the upper sheets’ boxes. Checking the actual mesh on both stands cleared the screws on covers 2 and 4.
- Hook arm screw CH008 was hidden by the back frame box. The probe found 79 clear mesh views in 175 samples at the hole, with only four accepted by the box. Using the assembled mesh on the back stands cleared left 3. Left 4 and right 4 also passed.
- The manual completion fixture creates the armour controller without setup. Creating the eye only during setup prevents an orphan mesh. The fixture passed 79 checks with a clean exit.

## Verification and remaining work

- All 136 pages across 26 stages passed locally, including the earlier passes in the packet. The 25 mended pages include setup and walk corrections. The table uses the last run of each page during the packet. It is not a replay of every page after every later change.
- Each walk used one page and the supplied fixtures in generation `6b51e8cf9d4bdc6b`. The walks check the cues, saves, controls and available stands. They supply earlier work and skip open crane flight. Both back skin pages passed again after the strap eye lifecycle fix.
- All three generators passed `--check`. The layout audit reported six known zone violations.
- The working-tree plan was empty following commits. The plan from `0c4ea95cc` supplied the relevant cases. Used the project runner’s case pool directly with two workers, existing fixtures and scratch output. All 11 targeted cases passed, including reruns after corrections.
- Data and runner checks were `test_pages`, `chest_pages_test`, `test_workshop_layout`, `test_geometry_review` and `runner_contracts`. Behavior checks were `manual_completion_test`, `hand_motion_test`, `placement_approach_test`, `forgiving_aim_input_test`, `crane_ride_head_test` and `crane_ride_crown_test`.
- No page failures remain. The 60-second performance warning remains open. The head ride took 75.2 seconds, including 63.7 seconds of play. Its 98 checks passed. No timeout changed.
- No full suite, diagnostics, rendered review or human playtest. Changes are local on `swarm/chest-pages-b`.

## Player-facing strings

None changed.
