# Crane hook ride · spatial study

**No single side cleared all 31 routes at the starting dimensions.** With the floor 1 m below the bar and the rider 1.5 m beyond the load, +X cleared 23, +Z and −Z each cleared 20, and −X cleared 19. These counts include pickup and final approach. Travel is separate.

**All 31 have a clear placement** on the sampled paths, including the carry legs. Eight fail the +X baseline. The table moves seven of those to another side and extends the spar offset. Five more switch for a shorter reach or an outboard view, making 12 departures from +X. The side stays fixed during a trip. Decision 6 remains open.

[Plan](spatial-study.svg) · [Route data](routes.json) · [Task brief](../handoff/crane-hook-ride/README.md)

## Hip delivery first

Use **+Z, 2.31 m from the mast, floor −1.00 m from the bar**. All four sides clear. The bearings sit toward the rear, so +Z looks across both with the same eye distance. The 27 load boxes span 4.02 × 1.62 m in plan. A side along X needs a 3.51 m offset.

- Board at deck centre (−0.75, 0.06, 15.25). The mast meets the bar at (−0.75, 1.06, 12.94). The gate opens toward +Z onto (−0.75, 0, 16.75).
- At pickup the load datum is (3.25, 1.20, 13). The bar is at Y 4.00 and the eye at (3.25, 4.65, 15.31). The nearer pair of lifting points is at X 2.10 and 4.40, Y 1.95, Z 13.70. The upper structure hides the far pair. Aim cues 0.13 m above the nearer points clear the load.
- Open the upper front. Leave the lower front closed. Lift the datum to 10.80, cross to X 13 at Z 13, then advance to Z 26. The bar carries at 13.60. Begin capture at W3, then pass Y 13.52 and 13.40. The 0.20 m drop includes the last 0.12 m of seating.
- The receiver datum is Y 10.60. The bearing caps top out at 10.97. Put the lamps on the bearing arms just behind the jaws, at X 12.35 and 13.65, Y 11.05, Z 27.54. The eye ends at (13, 14.05, 28.31). Rays to the rear cap edges at Z 26.78 clear at W3 and W4. The load covers the contact at seat. The lamps stay visible.
- The only gantry deck levels are **8.40** (hip work) and **20.60** (rope access). The seated floor at 12.40 is 4.00 m above one and 8.20 below the other. Neither allows a direct step. The bearing arms also prevent a straight descent here. After release, retreat clear of the gantry and lower at mast X 13, Z 19.94. Step off toward +Z at (13, 0, 23.75).

**Pre-release access remains unresolved.** The [hip rig](../../../game/workshop/scripts/module_supports.gd) requires both waist locks and all four jaws before release. The floor return cannot get the rider to those jaws. A solo rider needs a supported transfer to the work deck or a way to operate the jaws from the stopped platform. The study assumes neither change.

## How to read the numbers

All dimensions are metres in world axes, +Y up. The **mast at bar height** is the reference throughout. The hook block centre is 0.54 higher. The source and receiver datums in JSON follow the part origin. Some head origins are below the floor even though the parts sit above it.

- **Offset** runs from the mast to the floor centre. I measured the largest projection of the moving load on that side, then added 1.50 and rounded up to the centimetre. This leaves about 0.75 between the load and the inner rail. The cassette carries the retained arm. Both core trips include the front bridge.
- **Floor ΔY** puts the eye 0.65 above the spreader, looking down across the near edge. The left fork needs a higher floor to pass the racks. Its eye is 1.05 above the bar.
- **Pickup / landing** give X,Z / radius / absolute bar Y range. Lowering from 0.95–1.70 above pickup leaves space to centre before the stowed ends reach stock. Apply the lift-point pattern as a group. The shins and spars shift the mast along Z by 2.2025 and 1.695 respectively. The forks have zero shift. Use the mast coordinates directly.
- **Lamps** are two amber/green lens centres in X,Y,Z. Use the near receiver edge, with brackets where needed. The arm pair sits on the aft, outboard side of each cup. The points are design targets. Mounts, rail bars, lighting and the view through the grating still need inspection in play.
- **Board / off** are deck-centre X,Z at Y 0.06, both on the floor. The gate faces the listed side. The JSON gives the bar and the standing point 1.50 beyond each centre. Off assumes the released, empty rig. These are clear vertical stops after release, including on trips that still need fastening access. A player still has to steer between them.
- **Clears** covers the aligned pickup, first lift and final approach. **Travel** covers the authored carry path at its actual heights. Free flight, recentering from arbitrary offsets and later receiver operations still require guarded motion.

## Capture and approach

Enable only the active load and its matching receiver. The racks have separate pickup centres. The closest shin and fork landing centres are 1.5025 apart, with radii of 0.65. The two head side centres are 1.24 apart, with radii of 0.50. Reused fixtures, mirrored leg jobs and stacked head seats share space across stages. No positive radius can separate identical sites. Never select between those by distance alone.

Clip three disks before the motion guard. At the left shin keep X ≥ −10.62 for the west wall. At core entry keep Z ≤ 29.33 for the rope exit posts. At backpack entry keep X ≤ 13.35 for the rider under the corner deck. The high head-side windows leave 0.11 beneath the bridge after the rider margin. The zones trigger a guarded alignment. Do not teleport a displaced load through the receiver.

Waypoint numbers start at zero. For vertical deliveries start over the receiver before descent. This keeps the last horizontal carry under player control even on short routes. Core capture starts at W3 above the guide. Its crane route ends at Z 28.20 before guided insertion. Backpack ends at the open hinge.

**Arms need two distinct positions.** The rotation starts above the cassette at W1, long before the shoulder. The left and right mast X values are 14.09393 and 14.10607, Z 13.20476, radius 0.85, Y 10.95–11.80. Use that entry for upend, yaw and splay through W4. Leave the raised transit to the rider, then capture at W7 for approach and seat. Both fronts must be open. The checks include the entire motion from W1. One capture at W1 would automate nearly the whole trip.

## Routes

| # | Route | Stage | Source → receiver | Side | Offset | Floor ΔY | Pickup | Landing | Lamps | Board | Off | Clears | Travel | Notes |
|---:|---|---|---|---|---:|---:|---|---|---|---|---|---|---|---|
| 1 | `pelvis` | `pelvis` | Heavy Module Bay → hip bearings | +Z | 2.31 | -1 | 3.25,13 / 0.85 / 4.95–5.7 | 13,26 / 0.65 / 13.6–14.45 | 12.35,11.05,27.54<br>13.65,11.05,27.54 | -0.75,15.25 | 13,22.25 | Yes | Clear | Rear view of both bearings |
| 2 | `foot` | `left_leg_build` | foot store → foot carrier | -X | 2.14 | -1 | -7,7.8 / 0.85 / 4.09–4.84 | 14.1,6.8 / 0.85 / 6.94–7.79 | 13.27,1.25,7.02<br>13.27,1.25,7.86 | -7.5,4 | 12.5,3.75 | Yes | Clear | Avoid fixture controls |
| 3 | `shin` | `left_leg_build` | leg shin rack → left leg | -X | 2.3 | -1 | -10.5,20.7025 / 0.6 / 3.6–4.35 X≥−10.62 | 14.1,13.1975 / 0.65 / 6.88–7.73 | 13.1,2.01,12.42<br>13.1,2.01,13.01 | -10.25,23.5 | 10.25,13 | Yes | Clear | Outside the rack pair |
| 4 | `fork` | `left_leg_build` | leg fork rack → left leg | -X | 3.2 | -0.6 | -7.5,18.5 / 0.6 / 3.6–4.35 | 14.1,14.7 / 0.65 / 6.88–7.73 | 13.1,2.04,15.24<br>13.1,2.04,15.79 | -9,17.5 | 12,16.25 | Yes | Clear | Raise 0.40 and extend 0.99 |
| 5 | `spar` | `left_leg_build` | leg spar rack → left leg | +X | 3.25 | -1 | -4.5,20.195 / 0.6 / 3.6–4.35 | 14.1,17.235 / 0.65 / 6.88–7.73 | 15.1,2.03,15.29<br>15.1,2.03,15.96 | -4.25,17.5 | 15.5,19.5 | Yes | Clear | Extend 0.95 past stock |
| 6 | `right_foot` | `right_leg_build` | right foot store → foot carrier | +X | 2.14 | -1 | -7,12.8 / 0.85 / 4.09–4.84 | 14.1,6.8 / 0.85 / 6.94–7.79 | 14.93,1.25,7.02<br>14.93,1.25,7.56 | -6.5,14.75 | 15.75,3.75 | Yes | Clear | — |
| 7 | `right_shin` | `right_leg_build` | leg shin rack right → right leg | +X | 2.3 | -1 | -9,21.4025 / 0.6 / 3.6–4.35 | 14.1,13.1975 / 0.65 / 6.88–7.73 | 15.1,2.01,11.9<br>15.1,2.01,12.57 | -7.75,23.5 | 18,13 | Yes | Clear | — |
| 8 | `right_fork` | `right_leg_build` | leg fork rack right → right leg | +Z | 2.32 | -1 | -6,19.2 / 0.6 / 3.6–4.35 | 14.1,14.7 / 0.65 / 6.88–7.73 | 13.17,2.03,15.58<br>14.75,2.03,15.58 | -7.5,22 | 12,15 | Yes | Clear | Clear both racks |
| 9 | `right_spar` | `right_leg_build` | leg spar rack right → right leg | +X | 2.3 | -1 | -3,20.895 / 0.6 / 3.6–4.35 | 14.1,17.235 / 0.65 / 6.88–7.73 | 15.1,2.03,15.29<br>15.1,2.03,15.96 | 0.25,21 | 17.25,17.5 | Yes | Clear | — |
| 10 | `chest_store` | `chest` | chest store → Heavy Module Bay | -Z | 2.62 | -1 | -7,27.5 / 0.85 / 7.15–7.9 | 3.25,13 / 0.85 / 11.55–12.4 | 2.32,0.99,11.68<br>4.18,0.99,11.68 | -10.75,27.25 | -1.25,11 | Yes | Clear | Look along the short axis |
| 11 | `chest` | `chest` | Heavy Module Bay → hip turntable | -Z | 2.62 | -1 | 3.25,13 / 0.85 / 7.15–7.9 | 13,26 / 0.65 / 18.23–19.08 | 12.07,12.79,24.14<br>13.93,12.79,24.14 | -1.25,11 | 13,19.5 | Yes | Clear | Front waist seam |
| 12 | `core_store` | `core` | core store → Heavy Module Bay | +X | 1.98 | -1 | -7,31.9 / 0.85 / 4–4.75 | 3.25,13.6 / 0.85 / 7.75–8.6 | 3.91,1.33,12.68<br>3.91,1.33,14.09 | -8.5,33.5 | 3.75,8.75 | Yes | Clear | Include front bridge |
| 13 | `core` | `core` | Heavy Module Bay → core guide | +X | 1.98 | -1 | 3.25,13.6 / 0.85 / 4–4.75 | 13,29.2 / 0.6 / 19.75–20.11 Z≤29.33 | 13.76,13.65,27.32<br>13.76,13.65,27.98 | 3.75,8.75 | 13,33.25 | Yes | Clear | Ends at guide handoff |
| 14 | `backpack_store` | `backpack` | backpack store → Heavy Module Bay | +X | 2.7 | -1 | -7,36.4 / 0.85 / 3.88–4.63 | 3.25,14.4 / 0.85 / 7.58–8.43 | 4.8,1.02,13.18<br>4.78,1.02,15.09 | -5.5,34 | 7.25,12.25 | Yes | Clear | — |
| 15 | `backpack` | `backpack` | Heavy Module Bay → backpack hinge | +X | 2.7 | -1 | 3.25,14.4 / 0.85 / 3.88–4.63 | 13,28.6 / 0.6 / 19.68–20.04 X≤13.35 | 14.36,15.63,27.23<br>14.36,15.63,28.04 | 7.25,12.25 | 13,33 | Yes | Clear | Open hinge pose |
| 16 | `cassette` | `left_arm` | cassette parking → Limb Bay floor pads | +X | 2.51 | -1 | 14.09524,-2.86219 / 0.85 / 4.05–4.8 | 14.09524,13.33781 / 0.85 / 7.9–8.75 | 15.31,0.21,11.09<br>15.31,0.21,16.58 | 9.5,-1.75 | 19,11 | Yes | Clear | Includes left arm |
| 17 | `left_arm` | `left_arm` | arm cassette → left shoulder | -X | 2.75 | -1 | 14.09393,13.20476 / 0.85 / 3.85–4.6 | 9.66009,19.49393 / 0.85 / 16.0585–16.9085 | 9.95,15.6,26.98<br>9.86,16.22,27.1 | 8.75,12.75 | 11.75,22 | Yes | Clear | Upend W1, land W7 |
| 18 | `right_arm_store` | `right_arm` | right arm store → arm cassette | +X | 2.25 | -1 | 21.00607,-2.99524 / 0.85 / 3.85–4.6 | 14.10607,13.20476 / 0.85 / 6.15–7 | 15.12,1.52,11.2<br>15.12,1.52,15.99 | 16.75,-4.25 | 19,11 | Yes | Clear | — |
| 19 | `right_arm` | `right_arm` | arm cassette → right shoulder | +X | 2.75 | -1 | 14.10607,13.20476 / 0.85 / 3.85–4.6 | 16.33991,19.49393 / 0.85 / 16.0585–16.9085 | 16.05,15.6,26.98<br>16.14,16.22,27.1 | 19.5,11 | 16.75,22 | Yes | Clear | Upend W1, land W7 |
| 20 | `left_pauldron` | `pauldrons` | left pauldron store → left pauldron receiver | -X | 1.95 | -1 | -0.34,0 / 0.85 / 4.23–4.98 | 10.65,26 / 0.85 / 20.53–21.38 | 10.05,16.27,25.27<br>10.05,16.27,26.73 | -0.75,1.75 | 11.75,22 | Yes | Clear | Outside neck |
| 21 | `right_pauldron` | `pauldrons` | right pauldron store → right pauldron receiver | +X | 1.95 | -1 | 4.34,0 / 0.85 / 4.23–4.98 | 15.35,26 / 0.65 / 20.53–21.38 | 15.95,16.27,25.27<br>15.95,16.27,26.73 | 4.75,1.75 | 19.75,26 | Yes | Clear | — |
| 22 | `head_baseplate_to_fixture` | `head` | head baseplate store → Heavy Module Bay | -X | 2.22 | -1 | 0.95,15.6 / 0.66 / 3.55–4.3 | 3.25,13 / 0.85 / 8–8.85 | 2.37,0.72,12.49<br>2.37,0.72,13.51 | -1,14.25 | -1,13 | Yes | Clear | Avoid stored crown |
| 23 | `head_baseplate` | `head` | Heavy Module Bay → head baseplate receiver | +X | 2.22 | -1 | 3.25,13 / 0.85 / 3.55–4.3 | 13,26 / 0.5 / 21–21.85 | 13.88,16.91,25.49<br>13.88,16.91,26.51 | 5.25,15 | 13.5,22.25 | Yes | Clear | — |
| 24 | `head_left_to_fixture` | `head` | head left store → Heavy Module Bay | -X | 1.88 | -1 | 0.78,10.76 / 0.66 / 4.38–5.13 | 2.63,13.16 / 0.85 / 8.7–9.55 | 2.09,0.98,12.54<br>2.09,0.98,13.72 | 0.25,9 | -0.25,13.75 | Yes | Clear | Outboard |
| 25 | `head_left` | `head` | Heavy Module Bay → head left receiver | -X | 1.88 | -1 | 2.63,13.16 / 0.85 / 4.38–5.13 | 12.38,26.16 / 0.5 / 21.58–21.94 | 11.84,17.05,25.54<br>11.84,17.05,26.72 | -0.25,13.75 | 12,21.75 | Yes | Clear | Outboard |
| 26 | `head_right_to_fixture` | `head` | head right store → Heavy Module Bay | +X | 1.88 | -1 | 1.42,17.26 / 0.66 / 4.38–5.13 | 3.87,13.16 / 0.85 / 8.7–9.55 | 4.41,0.98,12.54<br>4.41,0.98,13.72 | 1.75,19 | 6.75,13 | Yes | Clear | — |
| 27 | `head_right` | `head` | Heavy Module Bay → head right receiver | +X | 1.88 | -1 | 3.87,13.16 / 0.85 / 4.38–5.13 | 13.62,26.16 / 0.5 / 21.58–21.94 | 14.16,17.05,25.54<br>14.16,17.05,26.72 | 6.75,13 | 14,21.75 | Yes | Clear | — |
| 28 | `head_top_to_fixture` | `head` | head top store → Heavy Module Bay | +X | 2.42 | -1 | 5.15,10.7 / 0.66 / 3.32–4.07 | 3.25,13.1 / 0.85 / 9.08–9.93 | 4.35,0.97,12.52<br>4.35,0.97,13.69 | 5.5,8.75 | 7.75,13 | Yes | Clear | — |
| 29 | `head_top` | `head` | Heavy Module Bay → head top receiver | +X | 2.42 | -1 | 3.25,13.1 / 0.85 / 3.32–4.07 | 13,26.1 / 0.5 / 20.52–21.37 | 14.1,18.48,25.52<br>14.1,18.48,26.69 | 7.75,13 | 13.5,21.75 | Yes | Clear | — |
| 30 | `head_crown_to_fixture` | `head_sensors` | head crown store → Heavy Module Bay | +X | 2.8 | -1 | 5.15,16.12 / 0.66 / 3.56–4.31 | 3.25,12.02 / 0.85 / 9.56–10.41 | 4.7,0.99,12.31<br>4.7,0.99,12.72 | 8,12.75 | 7,10.75 | Yes | Clear | Upper closed for this trip |
| 31 | `head_crown` | `head_sensors` | Heavy Module Bay → head crown receiver | +X | 2.8 | -1 | 3.25,12.02 / 0.85 / 3.56–4.31 | 13,25.02 / 0.5 / 20.76–21.61 | 14.45,18.74,25.31<br>14.45,18.74,25.72 | 7,10.75 | 13.5,22.25 | Yes | Clear | Reopen upper |

## Failures and smallest tested changes

The eight +X misses below use the starting offset rule and floor −1.00. Contacts include the 0.15 allowance. The JSON records the first obstacle bounds and path interval per phase for every baseline side.

| Route | Where the inflated deck meets the obstacle | Change |
|---|---|---|
| `foot` | Pickup at Z 7.80, fixture controls at X −4.49…−4.37, top 1.95 | Raise 0.05 or use −X. |
| `shin` | Pickup at Z 20.7025, right shin rack and stock centred at X −9 | Use −X, 2.30. |
| `fork` | Pickup at Z 18.50, spar rack at X −4.50 | All four defaults fail. Use the raised −X placement below. |
| `spar` | Pickup at Z 20.195, right spar reaches X −2.20 | +X 3.20 just clears in the box study. Use 3.25. +Z clears the ends but meets the lift guides during carry. |
| `right_fork` | Pickup at Z 19.20, between the spar racks at X −4.50 and −3 | +Z 2.32 clears at the original height. |
| `left_arm` | W7–8, deck centred at X 12.43 advances into the chest frame starting at Z 25.125 | Move outboard to −X 2.75. |
| `left_pauldron` | W5–6, X 12.88 descends onto the neck at Y 16.98 | Move outboard to −X 1.95. |
| `head_baseplate_to_fixture` | Pickup near Z 15.60, stored crown starts at X 3.85, Z 16.48 | Shorten +X by 0.25 to 1.97 or use −X. |

**Left fork.** −X catches the shin rack at X −10.50 and the right ankle hardware through X −9.65. +Z crosses the right shin at Z 20.485. −Z lowers into the built shin and cradle at Z 12.20. At floor −0.60 the first clear −X distance on a 0.05 grid was 3.15. Use 3.20. The bar sits at 0.66 for boarding, leaving about 0.065 under the empty connectors. Keep the stowed drop at or below 0.55.

A wider search from 0.50 inside the nominal offset out to 6.50, with floors −1.50 to −0.60, still found no universal side. In particular the inward arm placements failed on opposite X sides, +Z failed at the backpack store wall and −Z failed at the shin cradle. This is bounded evidence for decision 6. Very long hangers would also move the rider away from the joint.

**Existing crown stop.** The supplied sequence opens the upper front for every transfer. At crown pickup the mast at X 5.15, Z 16.12 cuts the folded left wing (X 4.40–5.60, Z 16.02–23.98, Y 20.40–20.60). The stock crane stopped before first lift. No platform offset fixes the mast. The probe closed the upper front before `head_crown_to_fixture` and reopened it for `head_crown`. Both trips completed. No route or asset changed.

## Evidence and limits

- Headless Godot 4.7.2, crane baseline `5d19959`. Started with the pelvis stage, advanced through the shared stage sequence and sampled each transfer after rigging and before receiver descent. The final replay used a process-local copy of the original crane scripts and layout to isolate concurrent integration edits. Upper open and lower closed except as noted for the arms and crown.
- Used live collision shapes and `MotionSweep` bounds for the stage, load, attached equipment and rig. The cassette added 80 retained-arm shapes and the core added four bridge shapes. The chest span reaches 5.34 across X. The loaded cassette extends 9.00 along Z. A 2.6 m nominal width misses real stock. The cassette foot proxy also reaches 0.08 below the floor at support.
- Modelled a 1.50 square deck, 0.06 thick, solid through the 1.10 rails for clearance. The centred rider is 0.50 × 1.80 × 0.50. A 0.60 × 0.50 × 0.60 block sits on the mast above the spreader. A 0.12 square arm runs from its side at bar +0.54 to a corner post 0.70 inward and 0.65 across. The right arm trip mirrors that post for sight. Expand every face by 0.15. Only intentional attachment and floor support contacts are exempt.
- Checked the mast, spreader, ends, lines, arm taglines and individual load boxes against the added geometry. Used adapter solids where available and actual bar and cable anchors for simpler rigs. The bridge follows the mast, with underside 23.00. The arm and cassette already have small hook fittings.
- Queried the physics world with swept boxes split at every waypoint, at most 0.06 m between bar samples. Arm rotation steps used a maximum 0.055 m arc at 8 m. Included the built robot, gantry, stock, source and receiver hardware, leg rig, cassette, mobile platform and lifts. The moving load and rider were handled separately. The floor spots also passed vertical column checks up to bar Y 20.60, with a clear gate approach and space to pass beside the deck. No walking or access acceptance is implied.
- Checked both lamp rays from the centre eye throughout approach, including arm rotation. Tested the capture centre and 32 perimeter directions at both window heights against the load, rig and scene boxes. Checked the proposed hanger on the aligned path. These are point sightlines. The study excludes rendered appearance, a rider moving around the deck, physical lamp brackets and arbitrary player-driven paths.

The concurrent [platform model](../../../models/crane-hook-platform/README.md) uses a provisional +X 2.80 offset and a cable-seat origin. Its helpers specify a 0.10 floor, 1.12 rails and a 0.64 cube. The results above apply to the study envelope. Recheck the final helpers after locating them from the mast and use the lens centre for lamp coordinates.
