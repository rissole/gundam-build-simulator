# Leg turnover

How the leg rig turns the leg over (T01–T04), what works today and which controls it
needs. Measured 2026-12-24 in the headless game with the left leg built, main at
252b490. Not built and not played.

## Why it is needed

Rear work needs the leg rear up, so that gravity holds what lands on it: H08, the
cradle (C01–C05), the knee cylinders (K01–K10), the services (V01–V10, V12), the
engines (E01–E06) and the rear calf (A26–A29). The thigh rows A01, A02 and A30–A33 are
pending: they may move to the gantry's rear deck. The turnover is needed either way.

Two cycles stay: out for the rear work, back for the sides and front, out for the
shroud, which laps over the side shells, and back to dock.

## What works today

The mechanism is finished in code, with its interlocks, refusals, ghosts and manual
commands. It has no controls.

| Motion | Code | Time | Needs |
| --- | --- | --- | --- |
| Hip clamp | `headstock` grip / park, 3.9 m of track | 4 s | Beam fitted, leg lowered, roll 0 |
| Lift 2.35 → 3.60 m | `lift+` / `lift-` | 3.3 s | Both heads gripping, leg clamps open, braces, foot rig home |
| Roll 0 ↔ 180 | `roll+` / `roll-` | 9 s | Raised, walkways not HIGH, braces |

The leg clamps and walkways already have their handles.

## Controls

No button box. Each step uses a different control, and four of the five types are
already accepted on this rig or the foot cradle.

| Step | Control | Where | Player stands |
| --- | --- | --- | --- |
| Close the hip clamp | Hand wheel on a post | (17.2, 1.05, 21.45), clear of the parked clamp and the cart's lanes | (17.5, 22.0) |
| Open the leg clamps | Existing sprung handle | – | – |
| Raise the leg | **Existing foot clamp lift chain** (waiting for the user) | Portal's left leg | Its present stand |
| Roll the leg | Roll ring | On the back of the hip clamp's column, centre (14.1, 1.45, 20.4), facing the bay | (14.9, 21.1) |
| Walkways HIGH | Existing walkway levers | – | – |

- **One chain for both lifts (waiting for the user's yes).** The chain's screws already move the foot clamp, and the
  leg's foot end hangs in that clamp. With the leg held at both ends and its clamps
  open, the same chain raises the leg; otherwise it moves the empty foot clamp as now.
  The leg moves at 0.375 m/s at most, so 1.25 m takes about seven pulls. S runs the
  clamp down today, so W raises the leg. Check that in play.
- **The ring turns with the leg.** Its axis is parallel to the leg's, so hand and leg
  turn the same way. 180° takes six pulls of up to 34°. It rides the hip clamp and
  can't be used while the clamp is parked. Its drive goes up inside the column.
- **The wheel** faces the ball at an angle, so the clamp is seen crossing from right to
  left and closing.

## Measured views

24 marks around the leg from heel to upper thigh. "Seen" means nothing of the rig is
in the way; the leg itself was not counted as blocking.

| Stand | Raised, 0° | 90° | 180° | Note |
| --- | --- | --- | --- | --- |
| Roll ring, hip side, right | 22 | 19 | 20 | Marks 4–29° above eye level: in view with the hand on the ring |
| Lift chain | 19 | 18 | 17 | 19 before lifting |
| Ring on the portal's toe side (rejected) | 12 | 12–13 | 8 | The portal and foot hide the leg; the space overlaps the portal leg |
| Ring square behind the column (rejected) | 0 | 0 | 0 | The column hides everything |

- The ring's space and stand are free with the clamp at the leg. On the left side the
  view is the same; the right leaves the cart's left lane clear.
- **Hip clamp wheel:** the stand and post are free. The cup is seen from a third of the
  way across until it closes, 52–59° off the wheel, so turn the post about 25° toward
  the ball. The parked cup itself is hidden.

## Reach at roll 180, walkways HIGH

Eye 1.6 m over the 3.20 m deck; reach is 2.35 m.

| Work | Nearest eye |
| --- | --- |
| LG-244-L bolts (H08) | 2.09 m |
| Cradle bolts, shield, hangers | 1.28–1.86 m |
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
