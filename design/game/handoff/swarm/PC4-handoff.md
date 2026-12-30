# PC4 · Power core on swarm/core-build

## Done

- 2eaeef8f2 makes the source solid in free flight. Hold C in the pickup zone to centre over the source and reverse the lift. The support takes the weight before Release. A blocked return keeps the magnets on.
- fc8d1cf13 checks mounted grips against the robot meshes and still checks intervening scenery. Both inner rear ropes operated the lever and grab bar through a full cycle. The backpack then landed and barred the lever.
- 24925c63d removes the partial stock conversion, checks door closure before locking, names the screws, bolts and plug, and changes Push to Turn at half stroke. Latch returns use the exposed face. The rolled socket gets a floor arrow along the bench.
- The playtest checklist records the prompt changes. No appearance changes. No push.

## Pictures

- `$SWARM_SCRATCH/PC4/door-and-core.jpg` pairs the pressure door sheet with a fresh Blender render of the closed build. The lever and eight radial bolts read clearly. The metal is flatter, the seam fainter and the windows less luminous with approximate materials.
- `$SWARM_SCRATCH/PC4look/core-in-robot.jpg` is the earlier game comparison on the saddles and mounted, before the backpack. It shows the grip position. No new game capture.

## Evidence and limits

- Eight targeted headless cases passed 818 checks, run serially with scratch saves and logs. The two crane ride cases redirected evidence into scratch. No full suite, continuous build or player feel review.
- core_recovery_test passed 53 checks including a free sweep against the rig, reload during clamp closure, return, release, lift, flight reload and final docking with the same parts and glow.
- crane_ride_test passed 51 checks with the hip back in its jaws and up again. crane_ride_routes_test passed 539 including the shin back on its rack and lifted again. The shin's onward leg uses placed travel.
- core_ropes_test passed 51 checks including rear_12.4, rear_13.6 and blocked sight from the nose. Gate approaches are staged. No complete backpack build.
- core_socket_test, core_latch_return_test, core_crane_ends_test and core_heart_input_test cover the floor arrow and click, first finished latch from 1 m, synthetic old stock refusal, readiness, five screw names, bolt and plug actions and starter reload. Coverage excludes historical save files, the other seven latch returns and untested crane routes.

## Next in order

1. Coordinator runs the full GitHub routine before merge. Watch other crane routes and shared bench guidance.
2. Keep the postponed hand movements below for a separate pass. Include partial reload, undo and real inputs. Numbers are chapter steps and objective rows.

## Deferred placements still completed by clicks

- core_shell 3 r3 and 12 r2 cramp taps, 4 r1–3 plug and key slides and two-handed ring nut, 5 r1–4 bushes, stud, fork and nut, 8 r1–2 wall slides and wedge taps, 9 r1 rubber presses, 11 r1 red mark tap.
- core_shell 13 r2 quarter turns, 15 r1 panel path, 16/19/21/23 r1 sleeve presses, 17/20/22/24 r2 keeper push and bolt tug, 18 r1 bush presses, 25 r1–5 quarter slides and dowel taps, 27 r4 nuts, 28 r3 ring squeeze and pin rebound.
- core_coils 1/12–14 r1–2 cheek slide and ring spring, 2/15–17 r1–4 bar, sleeve, cheek and ring, 4/21–23 r1 sleeve spreading, 6/27–29 r1–2 terminal pushes, 7/30–32 r1–2 cover snap and shoe press, 8/33–35 r1 strap lever.
- core_coils 9/36–38 r3 pin spin, 10/39–41 r1–2 rod push and knob spin, 11 r1–4 tongue spring, spin and tug, 44 r1–2 gasket and buttons, 45 r1 cover slide. Winding and quarter-turn locks already move.
- core_close 1 r2, 2 r2 and 5 r2/5 repeat cramps and studs. Ordinary screw rows still use clicks. Door and heart often move one piece per group. Heart 17 r4 turns a screw after the contact clicks in.

## Questions

None blocking. Old saves with a load already embedded in hardware have no repair path.
