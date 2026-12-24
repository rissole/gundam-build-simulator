# Leg turnover

How the leg rig turns the leg over (T01–T04) and with which controls. Built 2026-12-24
and worked by real input in the headless game with the left leg built
(`leg_turnover_input_test`). Not played yet, and no manual page uses it.

## Why it is needed

Rear work needs the leg rear up, so that gravity holds what lands on it: H08, the
cradle (C01–C05), the knee cylinders (K01–K10), the services (V01–V10, V12), the
engines (E01–E06), the front calf stays (A21, bolted from under the leg) and the rear calf
(A26–A29). The thigh rows A01, A02 and A30–A33 are
pending: they may move to the gantry's rear deck. The turnover is needed either way.

Two cycles stay: out for the rear work, back for the sides and front, out for the
shroud, which laps over the side shells, and back to dock.

## The mechanism

The motions, interlocks, ghosts and manual commands were there before the controls.

| Motion | Code | Time | Needs |
| --- | --- | --- | --- |
| Hip clamp | `headstock` grip / park, 3.9 m of track | 4 s | Beam fitted, leg lowered, roll 0 |
| Lift 2.35 → 3.60 m | `lift+` / `lift-` | 3.3 s | Both heads gripping, leg clamps open, braces, foot rig home |
| Roll 0 ↔ 180 | `roll+` / `roll-` | 9 s | Raised, walkways not HIGH, braces |

What any of these controls, the table lever or a brace refuses with names the next thing
that works, never a control that is refused itself (`foot_rig_refusals_test` follows them,
on both legs). On the way back that is: walkways down from HIGH, leg front up, leg lowered,
leg clamps closed.

## Controls

No button box. Each step uses a different control.

| Step | Control | Where | Player stands |
| --- | --- | --- | --- |
| Close the hip clamp | Hand wheel on its drive housing | Rim (17.25, 1.2, 21.21), turned 25° toward the ball | (17.6, 22.0) |
| Open the leg clamps | Existing sprung handle | – | – |
| Raise the leg | Existing foot clamp lift chain | Portal's left leg | (11.45, 7.95), as before |
| Roll the leg | Roll ring | On the back of the hip clamp's column, centre (14.1, 1.30, 20.6), facing the bay | On its left, 1.15 m back: (13.35, 21.75) |
| Walkways HIGH | Existing walkway levers | – | – |

- **One chain for both lifts** (user's yes, 2026-12-24). The chain's screws move the
  foot clamp, and the leg's foot end hangs in that clamp. With the leg held at both ends
  the chain raises (W) and lowers (S) the leg; otherwise it moves the empty foot
  clamp. Held, W takes 5.3 s to the top.
- **The ring turns with the leg.** Its axis is parallel to the leg's, so hand and leg
  turn the same way. It is a plain full ring with six pins, so one is always at hand
  height, drawn in code (`full_ring` in `rig_ring.gd`): the kit's arc three times over
  broke the handle budget. 180° takes six pulls of 34°. It rides the hip clamp and can't
  be used while the clamp is parked. It is worked from its left, where the near pins come
  down as the leg goes rear up.
- **The wheel** closes the clamp in four turns, clockwise. It stands 0.24 m nearer the
  rig than first measured, because that place was in the assembly aisle, on a drive
  housing (`HeadstockDrive`) closed up to the parked clamp. There was no room for a post.
  Let go half way, the clamp stays where it is.

## Measured views

As built, with a hand on the control, the share of the leg in the frame and in sight: chain
96%, ring 83–88% either way. The hip clamp's cup shows from 60% of the way across until the leg's
ball hides it; before that its column does.

The survey that chose the places (main at af9653d, before the controls): 24 marks around
the leg from heel to upper thigh. "Seen" means nothing of the rig is in the way; the leg
itself was not counted as blocking.

| Stand | Raised, 0° | 90° | 180° | Note |
| --- | --- | --- | --- | --- |
| Roll ring, hip side, right | 22 | 19 | 20 | Marks 4–29° above eye level: in view with the hand on the ring |
| Lift chain | 19 | 18 | 17 | 19 before lifting |
| Ring on the portal's toe side (rejected) | 12 | 12–13 | 8 | The portal and foot hide the leg; the space overlaps the portal leg |
| Ring square behind the column (rejected) | 0 | 0 | 0 | The column hides everything |

- The ring's space and stand are free with the clamp at the leg. On the left side, where
  it is worked, the view is the same.

## Reach at roll 180, walkways HIGH

Eye 1.6 m over the 3.20 m deck; reach is 2.35 m.

| Work | Nearest eye |
| --- | --- |
| LG-244-L bolts (H08) | 2.09 m |
| Cradle bolts, hangers | 1.28–1.86 m |
| Knee cylinder brackets | 1.77–1.80 m |
| Knee manifold, guard, thigh clamps | 1.87–2.08 m |
| Engine rings | 1.91–2.03 m |
| Shroud screws | 1.35–1.57 m |
| Shin socket and lower two cable clamps | 2.39–2.58 m: **out of reach**, so V11 and V13 moved to roll 0 |

H08, K, V and E sit near the limit from one side. Aim points on the real models need
the usual sight check, because the leg's own parts were not counted here.

## Rules to keep

- At 90° the engine nozzles pass 0.01 m from the vertical line of the LOW walkway's
  edge, 2.1 m above its deck. The roll must wait for anyone on the walkways, as the
  moving-parts check does now.
- After A00 the braces are gone, so lift and roll need another answer to `braced` (F15
  in the [audit](build-audit.md)).
