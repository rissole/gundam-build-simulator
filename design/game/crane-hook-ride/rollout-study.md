# Crane hook ride · rollout study

**All 30 new placements cleared the sampled paths.** The hip row records the accepted layout and was not remeasured. The other rows use the real hook platform, crane tasks and stage inventory in headless Godot on 19 December 2026. See the [ride data](../../../game/workshop/assets/workshop-layout.json) and [earlier study](spatial-study.md).

Metres throughout. Side gives the fixed world X,Z direction. Offset and deck Y are relative to the beam. Boarding gives X,Z at Y 0.035, within 3 m of the console. Captures give radius × height. Landing starts at the zero-based waypoint three from the end. Lamp coordinates are base X,Y,Z, with the lens 0.1125 higher. Hook is the cable seat height above the beam, normally 0.73.

| Route | Side | Offset | Deck Y | Boarding | Pickup | Landing | Lamp bases | Clears | Notes |
|---|---|---:|---:|---|---|---|---|---|---|
| `pelvis` | +Z | 3.3 | -1.72 | 9.8, 20.72 | 0.85 × 1.1 | 0.65 × 0.85 | 12.35, 10.95, 27.05<br>13.65, 10.95, 27.05 | Yes | Accepted hip, unchanged |
| `foot` | −X | 3.75 | -2.12 | 9.8, 20.72 | 0.85 × 1.1 | W3 · 0.85 × 0.85 | 13.27, 1.1375, 7.02<br>13.27, 1.1375, 7.86 | Yes | Lower deck under wing |
| `shin` | -0.666328, 0.745653 | 3.1516 | -1.72 | 9.8, 20.72 | 0.12 × 1.1 | W2 · 0.65 × 0.85 | 13.16, 1.9, 11.3<br>13.08, 1.9, 12.04 | Yes | X ≥ −10.62 at pickup, hook 1.95 |
| `fork` | 0.242536, 0.970143 | 3.85 | -1.72 | 9.8, 20.72 | 0.6 × 1.1 | W2 · 0.4 × 0.85 | 13.48, 1.92, 15.6<br>14.78, 1.92, 15.6 | Yes | Clear cradle pads |
| `spar` | +X | 4.15 | -1.72 | 8.42, 20.1 | 0.6 × 1.1 | W2 · 0.4 × 0.85 | 15.1, 1.9175, 15.29<br>15.1, 1.9175, 15.96 | Yes | Clear parked mobile platform, via Z 13 |
| `right_foot` | +X | 4.55 | -1.72 | 8.42, 20.1 | 0.85 × 1.1 | W3 · 0.85 × 0.85 | 14.93, 1.1375, 7.02<br>14.93, 1.1375, 7.56 | Yes | via Z 13 |
| `right_shin` | 0.77951, 0.626392 | 3.592 | -1.72 | 9.8, 20.72 | 0.6 × 1.1 | W2 · 0.65 × 0.85 | 15.12, 1.9, 11.54<br>15.12, 1.9, 12.05 | Yes | Clear foot station, hook 1.95 |
| `right_fork` | +Z | 3.7 | -1.72 | 9.8, 20.72 | 0.6 × 1.1 | W2 · 0.4 × 0.85 | 13.17, 1.9175, 15.58<br>14.75, 1.9175, 15.58 | Yes | Separate from spar |
| `right_spar` | +X | 4.15 | -1.72 | 8.42, 20.1 | 0.6 × 1.1 | W2 · 0.4 × 0.85 | 15.1, 1.9175, 15.29<br>15.1, 1.9175, 15.96 | Yes | via Z 13 |
| `chest_store` | +Z | 4.35 | -2.32 | 9.8, 20.72 | 0.85 × 1.1 | W3 · 0.85 × 0.36 | 2.32, 0.95, 14.53<br>4.18, 0.95, 14.53 | Yes | Rail masks gap in transit |
| `chest` | +Z | 4.35 | -2.32 | 9.8, 20.72 | 0.85 × 1.1 | W3 · 0.65 × 0.36 | 12.07, 12.75, 27.53<br>13.93, 12.75, 27.53 | Yes | Eye below crossbar |
| `core_store` | +X | 4.35 | -1.72 | 8.42, 20.1 | 0.85 × 1.1 | W3 · 0.85 × 0.85 | 3.91, 1.2175, 12.68<br>3.91, 1.2175, 14.09 | Yes | Near point in view, via Z 13 |
| `core` | +X | 3.55 | -1.72 | 9.8, 20.72 | 0.85 × 1.1 | W4 · 0.13 × 0.32 | 13.88, 13.54, 27.45<br>13.88, 13.54, 28.08 | Yes | Fold rig and insert 2.20, hook 2.24 |
| `backpack_store` | +X | 4.55 | -1.72 | 8.42, 20.1 | 0.85 × 1.1 | W3 · 0.85 × 0.85 | 4.62, 1, 13.72<br>4.62, 1, 14.98 | Yes | via Z 13 |
| `backpack` | +X | 3.05 | -1.72 | 9.8, 20.72 | 0.85 × 1.1 | W3 · 0.35 × 0.32 | 14.36, 15.58, 27.92<br>14.36, 15.58, 28.45 | Yes | Release on open hinge |
| `cassette` | +X | 4.2 | -1.72 | 8.42, 20.1 | 0.85 × 1.1 | W1 · 0.85 × 0.85 | 15.31, 0.1, 12.77<br>15.31, 0.1, 14.36 | Yes | Retain left arm, hook 1.15, via Z 13 |
| `left_arm` | −X | 3.15 | -2.12 | 9.8, 20.72 | 0.85 × 1.1 | W7 · 0.85 × 0.85 | 9.95, 15.4875, 26.98<br>9.86, 16.1075, 27.1 | Yes | Hold through W4 |
| `right_arm_store` | +X | 3.95 | -1.72 | 9.8, 20.72 | 0.85 × 1.1 | W2 · 0.85 × 0.85 | 15.12, 1.4, 12.4<br>15.12, 1.4, 14.02 | Yes | Approach via X 14.1, via Z 18 |
| `right_arm` | +X | 3.15 | -1.72 | 9.8, 20.72 | 0.85 × 1.1 | W7 · 0.85 × 0.85 | 16.05, 15.4875, 26.98<br>16.14, 16.1075, 27.1 | Yes | Hold through W4, via Z 18 |
| `left_pauldron` | −X | 3.65 | -2.12 | 9.8, 20.72 | 0.85 × 1.1 | W4 · 0.85 × 0.85 | 10.05, 16.1575, 25.27<br>10.05, 16.1575, 26.73 | Yes | Lower deck under wing |
| `right_pauldron` | +X | 3.65 | -1.72 | 9.8, 20.72 | 0.85 × 1.1 | W4 · 0.65 × 0.85 | 15.95, 16.1575, 25.27<br>15.95, 16.1575, 26.73 | Yes | via Z 18 |
| `head_baseplate_to_fixture` | −X | 5.25 | -1.72 | 9.8, 20.72 | 0.66 × 1.1 | W2 · 0.65 × 0.85 | 2.37, 0.6075, 12.49<br>2.37, 0.6075, 13.51 | Yes | — |
| `head_baseplate` | +X | 3.3 | -1.72 | 9.8, 20.72 | 0.5 × 1.1 | W3 · 0.5 × 0.85 | 13.88, 16.7975, 25.49<br>13.88, 16.7975, 26.51 | Yes | Exit at beam Y 20.75, via Z 18 |
| `head_left_to_fixture` | −X | 5.25 | -1.72 | 9.8, 20.72 | 0.66 × 1.1 | W2 · 0.65 × 0.85 | 2.09, 0.8675, 12.54<br>2.09, 0.8675, 13.72 | Yes | — |
| `head_left` | −X | 5.25 | -1.72 | 9.8, 20.72 | 0.5 × 1.1 | W3 · 0.5 × 0.2 | 11.84, 16.9375, 25.54<br>11.84, 16.9375, 26.72 | Yes | Stand west of folded wing at park |
| `head_right_to_fixture` | −X | 5.25 | -1.72 | 9.8, 20.72 | 0.66 × 1.1 | W2 · 0.65 × 0.85 | 3.27, 0.87, 12.93<br>3.27, 0.87, 13.62 | Yes | — |
| `head_right` | +X | 3.3 | -1.72 | 9.8, 20.72 | 0.5 × 1.1 | W3 · 0.5 × 0.2 | 14.16, 16.9375, 25.54<br>14.16, 16.9375, 26.72 | Yes | — |
| `head_top_to_fixture` | +X | 5.25 | -1.72 | 8.42, 20.1 | 0.66 × 1.1 | W2 · 0.65 × 0.85 | 4.35, 0.8575, 12.52<br>4.35, 0.8575, 13.69 | Yes | via Z 13 |
| `head_top` | +X | 3.6 | -1.72 | 9.8, 20.72 | 0.5 × 1.1 | W3 · 0.5 × 0.85 | 14.22, 18.38, 25.52<br>14.22, 18.38, 26.69 | Yes | via Z 18 |
| `head_crown_to_fixture` | +X | 5.75 | -1.72 | 9.8, 20.72 | 0.66 × 1.1 | W2 · 0.65 × 0.85 | 4.67, 0.89, 11.98<br>4.67, 0.89, 12.42 | Yes | Upper closed for pickup and carry, via Z 13 |
| `head_crown` | +X | 3.8 | -1.72 | 9.8, 20.72 | 0.5 × 1.1 | W3 · 0.5 × 0.85 | 14.45, 18.6275, 25.31<br>14.45, 18.6275, 25.72 | Yes | Reopen upper, via Z 18 |

## Failures and operating conditions

**No route omitted.** One gantry sequence fails. At `head_crown_to_fixture` the mast at X 5.15, Z 16.12 meets the folded left wing. Close the upper front before pickup and reopen it for `head_crown`. Moving the deck cannot move that mast. The other carries use the upper front open. Open the lower front before calling either arm delivery.

- **Call.** (Retired 2026-12-24: the console teleports the player and the crane; the boarding spots stay.) Both upper-front states cleared from park. The 14 marked calls use `call_via` after the initial rise. At beam Y 12, cross from park X 8.4 at the indicated Z, then descend over boarding. The Z 18 calls go diagonally to the boarding column. The Z 13 calls cross in X before turning in Z. These avoid the wing decks and rope gates.
- **Flight.** Fly empty at beam Y 12 via Z 13. Approach the shin via X −7, Z 18.5. For `right_arm_store`, pass X 8.4, Z 18 before Z 13, then take X 14.1 to Z −3. Follow the authored carry heights. Hold the arm lift through W4 for upend, yaw and splay, then fly to W7.
- **Capture.** Check only the active task. Shared fixtures and stacked head seats overlap. Pickup uses the beam, landing the load origin. The fork and spar disks leave 0.04 between them. The core beam stays at Z ≤ 29.33 at capture and the backpack at X ≤ 13.35. The core continues under held C through the full guide and rig fold.
- **Release.** Each seat holds before fastening. Release the backpack open and leave closing to the hinge. Rise vertically to beam Y 12 or 1.45 above the seated beam, whichever is higher, capped at 21.8. Use 18.75 for the docked core and 20.75 for the head baseplate. Fly to Z 13, cross to the boarding column's X while returning to Y 12, then return to the same floor stop.

## What cleared

The probe swept the platform boxes, spreader and a centred 0.50 × 1.80 × 0.50 rider against live collision from call through release and return. It checked the rig against the 1.48 × 2 × 1.48 standing space, including the arm rotation and the core guide. It used the working tree's 0.88 beam offset for loads without `rig_clearance`. These are aligned glides and sampled paths. Displaced approaches still need the motion guard.

From eye height 1.63, at least one lifting point or its upper rim was visible at each pickup sample. Some far points were hidden. At seat, both lens centres and two gap targets (0.14 inboard and 0.10 below each lens) were clear on all 30 trips. Rails and grating crossed the view during descent, especially on `chest_store` and `cassette`. At each sample a ray reached each lens centre or edge, sometimes requiring an eye shift of up to 0.25. The centred eye saw the gap targets on 5,668 of 6,424 rays. That does not establish a continuous view of both from one position. The core kept both lenses and gap targets clear through all 118 guide ticks.

Local probe and evidence live in `game/workshop/verification/crane-ride-rollout/` (`probe.gd`, `west.log`, `seqwest-*.json`). This was a headless spatial check. Rendered visibility, steering feel and player acceptance remain untested for these 30 trips.
