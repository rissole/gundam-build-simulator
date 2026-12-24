# L3 plan: the first rear-up trip

Measured 2026-12-25 on 01a3cdf1, headless, stage `left_leg_dock` (leg built, calf shells and all braces on). Nothing built or played.
**One thing stops slice 1: the cradle's bolts can't be seen properly (decision 1).** The rest works.

## Where it goes
New pages between "Knee guards" and "Calf stays" (today STEP 23 of 30). The shells must wait for the cradle's bolts and shield: with them on, **none** of the
eight bolts is seen from anywhere. The cradle itself still lowers past them (43 mm) and past the calf stays (35 mm). C05 (rails) stays in L5: it follows the engines.

| Page | Player does | Min. (my guess) |
| --- | --- | --- |
| Turn the leg rear up (T01) | Hip wheel, leg clamps open, lift chain, roll ring, both walkways HIGH | 2 |
| Deliver the engine cradle (C01) | Crane from the shelf top, straight down onto the leg, release | 2 |
| Fasten it (C02) | M36 washers and bolts, from the walkways | 1–2 |
| Heat shield (C03) | LG-442 and four M12 bolts, from both walkways | 1 |
| Front stays (A21) | Under the leg, table floor: two stays, four M24 bolts | 2 |
| Turn the leg front up (T02) | Walkways LOW, ring, chain | 1 |

**Fewer moves (one suggestion):** leave the leg on its hip and foot clamps afterwards. The outer shell needs exactly that, and hand fitting and the inner shell
already allow it. It saves four clamp moves and the 12 m walks between wheel and handle; the outer hatch page still gives the leg back to its clamps.

## LG-440
| | Value |
| --- | --- |
| Size, store | 1.31 x 2.25 x 0.84 m. On `divider_1` behind the outer shell, (-8.05, 2.82, -6.0), rear up: rotation [-90, 180, 0] |
| Free there | z -7.6 to -5.4, against all stock and the pickup, landing and seat of all 43 ridden trips. The front plate's place on `divider_2` stays free |
| Lifting points | Rear faces of the side columns, leg (±0.49, 3.34, 0.95); beam across the leg |
| Seat | (14.1, 4.373, 12.736), leg raised, roll 180; last 0.5 m straight down |
| Platform | Side **-x**, `offset` 4.15, `deck_y` -1.72, `rig_clearance` **1.4**, crossing at 7.7: pickup, lift, crossing, descent and seat clear, walkways LOW **and HIGH** |
| Don't use | Clearance 0.6: meets the shelf at pickup. Offset 3.15: meets a HIGH walkway at the seat. Side +x: hangs over the front plate's place |

Walkways go HIGH **before** the crane comes, so their levers need no new rule. Shield: the other empty top shelf (F5-now). Stays: end bay of `divider_3` (L1b).

## Checks
| Question | Result |
| --- | --- |
| Crane to a raised, rolled leg today | **No.** Every load: "Roll the leg front up first." |
| Lift and roll, cradle, shield and rails on | Clear with 20 mm to spare all round, walkways away or LOW |
| Lift and roll, calf shells on | Runs by the real motion, no refusal |
| Braces | None in the way: cradle from 2.6 m above, shield 1.2 m, stays from 1.0 m below |
| Stay bolts | About 466 table-floor places see each, standing and crouched, down to 1° off straight-on |
| Shield bolts | 5, 18, 8 and 20 walkway places, 83° off: edge-on. Two are seen only from the far walkway |
| Cradle bolts, shells off | See decision 1 |

## Decision 1 (user): the cradle's bolts
They sit 0.5 m down between the side columns. Places on the HIGH walkways that see each, foot end to knee, same both sides: **0, 20, 4–6, 103**, never better than 66° off.
The game's rule ignores the leg, so it should accept them all, the player aiming through steel.

| Option | Numbers | Cost |
| --- | --- | --- |
| **A. Four bolts, not eight (recommended)** | Keep H-36140__002, 004, 006, 008: 20 or 103 places each, 66–69° off. Four M36, like every shell | Accepted model: Modelling drops four bolts and their holes |
| B. Finish at roll 120 | All eight from the right walkway, 38 to 190 places, 1–9° off | Accepted rig: ring stop, walkways HIGH at 120, two bolts in first, about six more moves. HIGH at 120 not swept |
| C. Eight as modelled | As above; two never seen | None, but breaks "sight first" |

No ride route, layout limit or other machine needs changing.

## What must newly be allowed
1. `receiving_error`: a crane task may carry `leg_pose: "rear_up"`; only the cradle does. It wants both ends held, leg clamps open, raised, roll 180. Each refusal names
   the next control that works, in that order (`gripping_refusal`, clamps, lift, ring). Shin, fork, beam, shells and the right leg keep today's path untouched.
2. **Not `requires_state` as it stands, against L1b's advice.** By the code (`_broken_gate`, `equipment_registry.gd`) a filled slot *holds* its machine in that state: the stays
   would lock the leg rear up. It needs a "when fitting only" form. Prove this first.
3. Shell slots require the cradle's bolts and the shield's. Stage builder: up, trip, back.
4. Kept: "Secure the … before moving the rig." while the cradle is landed. Saves: `validate_crane` asks only for the table home, so no change is expected; test one mid-trip.

**Other orders and undo.** Shell first: refused, naming the cradle. Cradle with the leg down: the chain in 1. Undo: shells, shield, then the cradle with the crane on and the leg rear up.
At roll 0 the undo must say to turn the leg, not call the crane. A save with shells already on must take them off first.
**Found, not ours:** with the leg rear up the leg cart says "Move the table to the left-hip notch first.", and the table then refuses ("Roll the leg front up first."). Fix in slice 1.

## Slices, one agent each, in order
| Slice | Work | Files |
| --- | --- | --- |
| 1. The trip | Decision 1's model; `cradle-left.glb` in; LG-440, its bolts, store, route; the rule, the fitting-only gate, stages, refusals | `author_leg_armour.py`, `author_workshop_blockout.py` (`armour_tasks` rear-up branch), `author_visual_models.py`, `indexed_leg_rail.gd`, `equipment_registry.gd`, `build_stages.gd`; `leg_armour_test`, `foot_rig_refusals_test` |
| 2. By hand | Shield, stays (leave the docking set), six pages, clamps left open, real-input test of the whole trip with one mid-trip save and the undo | `author_leg_armour.py`, `test_inventory.py`, `calf_armour_input_test`, new `rear_up_input_test`, `hip_order_freedom_test` |

## Not proven
The crane flown by hand; the load's own crossing (only its platform was swept; its underside is 0.9 m over the portal); the store as built with its posts; carrying a 2.1 m stay under the leg;
the game's targeting on these bolts; mid-trip saves; the right leg, which has no cradle drawn today as far as I read; look, feel and minutes.
Probes: `/private/tmp/claude-501/s/676055554323/scratchpad/L3/` (`rear.gd` route and motion, `tally.gd` sight, `store.py`, `run.sh SCRIPT LOG`).
