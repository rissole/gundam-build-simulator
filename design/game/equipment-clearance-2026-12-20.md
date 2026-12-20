# Equipment clearance for the look-demo parts — 2026-12-20

This audit covers [look demo](look-demo-plan.md) phase 4, "rigs, cradles and gantry resized with coarse
boxes plus about 0.5 m margin". It checks every piece of equipment that holds,
passes or docks the approved-look foot, legs and hip, in every state the parts
go through. Checked by the routine `equipment_clearance_test`. These are
mechanical checks only. Nothing here has been played or reviewed in a render.

## Envelopes and method

Coarse boxes are used while the parts are temporary. Robot coordinates: X right,
Y forward, Z up, metres. Each box is converted into the load's own game frame:
leg root, foot assembly origin or pelvis origin.

| Load | Box | Bounds |
| --- | --- | --- |
| Leg (left; mirrored right) | thigh armour | \|X\| 0.10..2.25, Y ±1.00, Z 5.10..8.55 |
| | hip ball | Ø0.90 ball as a box, Z 8.55..9.65; skipped once it enters the socket |
| | calf with thrusters | 2.00 wide about the leg axis, Y −1.75..+0.65, Z 1.00..5.10 |
| | FA-02 foot shell / ankle guards | ±0.73 about the ankle, Y −0.90..+2.46, Z 0..0.70; guards Y −0.90..+1.00, Z 0..1.60 |
| Hip on the rig and crane | body | \|X\| ≤ 1.81, Y −1.00..+0.92 (rear centre skirt to the front plate face), Z 8.49..10.40. Takes the existing lugs' Z8.49 |
| | waist | X ±1.10, Y ±0.80, Z 10.40..11.42 (bands to 11.25, existing yoke to 11.42) |
| | armour plates | rear centre skirt, socket caps, waist bands, at their spec bounds |
| Hip, finished on the gantry | adds | socket rings \|X\| 1.24..2.01, Z 8.49..9.40; rear side skirts; outer plates \|X\| 1.84..2.20; front guards to Z 7.85, Y +1.08 |

**Clearance** is how far each face of a box can grow before it touches a
collider. This is box inflation, so it errs on the safe side at corners. The
required value is **0.5 m**, with three rules:

- **Holder members:** the machine supporting the load is checked separately.
  Its structure needs 0.5 m. Its contact members (jaws, pads, bearings, risers)
  only need to stay out of armour plates (≥ 0).
- **Sole datum:** the sole is the robot's ground datum, exact in every model.
  At the bottom of the rise stroke the rig holds the sole a fixed 0.20 m above
  the floor, so the foot boxes need 0.15 m to the floor.
- **Resting loads:** a load resting on its rig (heavy module rig, foot rig)
  doesn't count the floor under that rig.

## States measured

| Equipment | States |
| --- | --- |
| Leg rig (`indexed_leg_rail`, `leg_cradle`) | Both legs:<br>- lying at the build station with the foot support under and away<br>- lying at the hip notch; left leg also at the parking notch<br>- travelling to the bay stop<br>- rolled 45–270° on the turnover<br>- tilting 10–90° and rising into the hip, lower gantry open<br>- clamp release steps 1–5 at the dock<br>- empty head returning<br>- empty head gripping the queued right leg |
| Gantry (`module_supports` jaws and arms, lower access) | Hip docked, jaws open and closed, lower gantry open and closed; both legs docked |
| Heavy module rig | Hip lowered and raised |
| Foot rig (`supported_fixture`) | Foot turned 0, ±45, ±90° |
| Foot carrier | Path 0–3; the leg rig's foot support from path 2 |
| Crane | Every leg of the foot, right-foot and hip trips. The source rig is excluded at the first pose and the receiver over the last two legs (approach and set-down) |

The lower gantry openings, the rear leaves, the fingers and the closed leaves
are all part of these states. No doors or aisles are on these routes: the hip
is carried at Y 10.8 over the closed lower leaves, and the legs stay in the rail
corridor.

## Results

Before = geometry at `f609505`; after = this change. Worst row per state.

| Equipment | State | Envelope vs collider | Req. | Before | After | Change |
| --- | --- | --- | --- | --- | --- | --- |
| Leg rig | Lying (table, notches, travel) | calf vs bogie | 0.50 | −0.18 | 0.54 | Lying axis 1.85 → 2.70 |
| Leg rig | Lying | calf vs floor, transfer table, cassette pads | 0.50 | 0.10 | 0.95 | Lying axis |
| Leg rig | Lying, rolled, tilting, rising, release | calf vs spine, crossbars, mast, pivot bearing | 0.50 (bearing 0) | −0.18..−0.07 | 0.50..0.72 | Rear members moved behind the calf |
| Leg rig | Tilting at the bay | hip ball vs gantry arms | 0.50 | 0.58 | 0.58 | `lying_power` 1.4 keeps the higher axis from closing this (under 0.45 without it) |
| Leg rig | Tilting at the bay | foot vs floor (sole datum) | 0.15 | 0.20 | 0.18 | — |
| Leg rig | Tilting and rising | thigh vs opened rear outer leaf | 0.50 | 0.45 | 0.55 | Rear leaf hinges at \|X\|3.0 |
| Leg rig | Empty head gripping the queued right leg (release 3–5) | calf vs spine, crossbar | 0.50 | −0.18 | 0.54 | Empty head 0.1 m under the axis |
| Gantry | Both legs docked, lower closed | thigh vs fingers | 0.50 | −0.05 | 0.50 | Fingers 0.55 m outboard, extend 1.1 |
| Gantry | Both legs docked, lower closed | thigh vs lower leaves | 0.50 | 0.40 | 0.50 | Leaves 1.1 m deep |
| Gantry | Both legs docked | thigh vs rear leaves | 0.50 | 0.35 | 0.50 | Rear leaves 1.05 m deep |
| Gantry | Hip docked | jaw links vs socket caps | 0 | 0.05 | 0.05 | — |
| Gantry | Hip finished, jaws closed | arms vs rear centre and side skirts; jaw handles vs side skirts and outer plates | 0 | −0.15..−0.02 | same | **P2, proposal** |
| Heavy module rig | Lowered and raised | hip vs rig control panel | 0.50 | 0.12 | 0.52 | Panel X 1.25 → 0.85 |
| Heavy module rig | Lowered and raised | rear centre skirt vs jaw columns | 0 | −0.01 | 0.06 | Pelvis jaws X ±0.65 → ±0.72 |
| Crane | Hip trip | hip vs rig panel (lift off) | 0.50 | 0.12 | 0.52 | Panel |
| Crane | Hip trip | hip vs closed lower leaves, gantry | 0.50 | > 0.5 | > 0.5 | — |
| Crane | Foot and right-foot trips | foot vs foot rig access platform | 0.50 | 0.67 | 0.67 | — |
| Foot rig | Turned 0..±90° | FA-02 toe vs end bearings and pedestals | 0.50 | −0.15 | 0.55 | End frames z ±1.72 → ±2.42 |
| Foot carrier | Path 0–3 | foot vs carrier and rails | 0.50 | 0.76 | 0.76 | Route follows the new axis |
| Foot carrier | Path 1.5–3 | foot vs the leg rig's foot support | 0.50 | 0.06 | 0.06 | **P1, proposal** |
| Leg rig | Most states | yokes, clamp fingers, foot support vs armour; holder vs the other docked leg | 0.50 | down to −1.2 | same | **P1, proposal** |
| Leg rig | Standing at the bottom of the rise; rolled past 90°; empty head release 1–2 and tilt-back | bogie and low slides under the foot; mast through the leg; empty head through the calf | 0.50 | −0.18..0.03 | same | **P3, proposal** |

The routine test asserts every row that isn't marked P1–P3. It prints the
deferred rows as `DEFER` with their clearances; the evidence file is
`game/workshop/verification/equipment-clearance.json`.

## Changes made

All are coarse inflated-box sizes and positions. Layout data comes from
`tools/author_workshop_blockout.py`, regenerated into `assets/workshop-layout.json`.

- **Leg rig**
  - Lying axis (`LYING_Y`) 1.85 → 2.70 m (`lying_lift` 2.20).
  - New `rail.lying_power` 1.4: the extra height drops early in the turn.
    `indexed_leg_rail.snapshot_pose` reads it; default 1 is the old curve.
  - Holder rear members: spine and crossbars z 1.45/1.42 → 2.35; yoke rear
    1.5 → 2.55 with an engaged length of 2.60; folded fingers z 1.35 → 2.40;
    knee pivot bearing z 1.45 → 2.55.
  - The empty head lies 0.1 m under the loaded axis (`empty_root_lift` 2.25 → 2.90).
  - The turnover axis stays at 3.1 m, so the lift is 0.40 m. The FA-02 toe
    clears the floor by 0.64 m when rolled 180°.
- **Foot handoff:** the foot dispatch route, the carrier receiver and route
  (+0.85 m), the shin, fork and spar crane receivers (y 2.70), and their
  re-planned crane routes. The queued right leg's home in `robot-content.json`
  is updated by hand to y 2.70, because `author_leg_prototype.py --check`
  already fails at `f609505`.
- **Foot rig:** carriage crossbars, pedestals, bearings and wheels, and the
  clamp end frames, move from z ±1.72 to ±2.42. Arms reach the unchanged clamp
  fingers at ±1.47 on the frame rails. The runners and hangar rails are
  lengthened to match.
- **Gantry access, 8.4 m level:**
  - The leaves' robot-side edge is cut back 0.1 m (1.1 m deep).
  - Fingers move to wing-local x 4.05 (|X| 2.75..3.95) and extend 1.1 m.
  - Rear leaves hinge at |X| 3.0 with 1.5 m leaves; their robot-side edge stops
    at Y −1.50 (1.05 m deep), and the hip aprons end at the new hinge.
  - The upper (20.6 m) leaves are unchanged.
- **Heavy module rig:** the pelvis hold-down jaws move to X ±0.72. The control
  panel moves to X 0.85. `pelvis_envelope` is updated to the look-demo hip
  (|X| 1.81, Y ±1.00); nothing reads it.

Updated expectations: `gantry_layout_test` (1.1 m lower leaves),
`gantry_dressing_test` (finger patch), `leg_rig_controls_test` (2.70 m home,
turnover lift, the lying curve) and `joint_restraints_test` (home from the spec).

## Proposals deferred

### P1: the leg holder has no room on the inner side

The docked thighs (and calves) are 0.20 m apart by design. The holder grips
from both sides: side yokes at ±0.975, clamp fingers on the support faces at
±0.80, and a foot support that spreads to ±0.90 and slides 2.8 m up the leg.

- **The second leg:** with armour on, the holder's inner members sit inside the
  first docked leg.
- **Any leg:** the yokes and foot support pass through the armoured calf and
  thigh (−1.2..0.0 m). The foot support also comes within 0.06 m of the FA-02
  foot as the carrier hands it over.

Widening both sides makes the second leg worse, so nothing was resized. Two
ways forward, for the user's choice:

1. **One-sided holder (recommended).** Grip the outer side and the rear only.
   The outer yoke goes to ±1.75 and an outer foot support spreads clear of the
   1.46 m foot. The release already slides outboard. This keeps armour on the
   rig, where the turnover gives access to every side.
2. **Armour after docking.** The holder grips the bare structure. The inner
   thigh and calf plates then have to slide in from the front or back after
   both legs dock, because there is no access between the thighs.

This settles the look-demo plan's open question, "armour on the leg before or
after docking". It also needs the leg rig redesign that is deferred for the
foot rig.

### P2: the gantry holds the hip through its rear skirts

The gantry arms (X ±0.47..0.83, Z 9.25..9.55) and hold-down jaws (X ±0.56..1.87,
Z 9.3..9.97) enter the hip from behind. They reach the crossbeam's bearing
patches at Y −0.52..−0.78. The rear skirts (PV-520/521, Y −0.90..−1.00,
Z 8.95..10.45) and the waist band above them close the whole rear. The arms
overlap the skirts by up to 0.15 m, and the jaw handles overlap the side skirts
and outer plates.

The bearing patches are a hip interface, so this needs a hip decision:

- **Move the patches and jaws (recommended).** They go to the rear outer
  corners of the socket housings: the open window between the rear side skirt
  and the outer plate (|X| 1.62..1.84, behind Y −0.5). The gantry arms and jaws
  follow them outboard. The look governs the outside, and this keeps it intact.
- **Slots in the rear skirts** for the arms and jaws. PV-520 already shows "two
  dark slots". But this puts the rig's needs on the approved outside.

The heavy module rig has no such conflict: its jaws pass outboard of the centre
skirt, and the side skirts go on at the gantry.

### P3: the holder's base kinematics

The envelopes expose these shortcuts in the existing holder. They are not new
with the look demo:

- At the bottom of the rise stroke, the standing foot sits on the bogie and low
  slides (−0.18 m; FA-01 also overlaps).
- The vertical mast passes through a leg rolled past 90°.
- With no leg in the holder, the empty head jumps to its empty height at
  release 1–2, before it withdraws.
- Tilting back, the empty head passes 0.03 m behind the docked calf.

Fix them with P1's holder redesign.

### Not resized

- **Contacts that must seat on the real parts in phase 4:** the foot carrier's
  end stops (still at the FA-01 heel), the foot rig's clamp fingers and arms
  through the FA-02 toe crossmember, and the leg holder's clamp fingers.
- **Front guard swing:** the guards' 35° free swing toward the closed lower
  leaves only happens with leg articulation, which isn't a workshop state. Their
  70° service position needs the lower gantry open.

## Not verified

- **Diagnostics need the user's request.** They would show whether the old leg
  models, foot carrier and crane trips run cleanly at the new heights through a
  stage replay: `indexed_leg_rail_test`, `aim_point_audit_test`,
  `crane_ride_journey_test` and `stage_sequence_test`. `stage_sequence_test`
  already fails later, at `head_sensors`.
- **Reach on the leg table is for the user to playtest.** The lying leg is
  0.85 m higher, so connections on its upper side are now around 3 m up.
- The finger patches are 0.55 m further from the hip sockets, and the lower
  leaves are 0.1 m narrower. Reach and walking there are also for the user to
  playtest.
