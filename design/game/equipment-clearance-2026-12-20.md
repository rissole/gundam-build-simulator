# Equipment clearance for the look-demo parts — 2026-12-20

This audit covers [look demo](look-demo-plan.md) phase 4, "rigs, cradles and gantry resized with coarse
boxes plus about 0.5 m margin". It checks every piece of equipment that holds,
passes or docks the approved-look foot, legs and hip, in every state the parts
go through. Checked by the routine `equipment_clearance_test`. These are
mechanical checks only. Nothing here has been played or reviewed in a render.

**2026-12-21:** P1–P3 below are resolved in design by the
[leg holder and gantry grip](leg-holder-and-gantry-grip.md), Revision 3, whose
look changes the user approved. Nothing of it is built yet; until it is, the
deferred rows stay under the ratchet.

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
  Its structure needs 0.5 m. Its contact members only need to stay out of armour
  plates (≥ 0). Contact members are the leg holder's clamp fingers, foot pads
  and knee bearing; the gantry's arms, bearings and jaw links and pads; and the
  heavy rig's risers, inserts, jaws and crossbeam saddle. The gantry jaw
  drives, rods and handles are structure.
- **Holder against fixed equipment:** the moving leg holder, loaded and empty,
  needs 0.05 m to the floor, the transfer table and every fixed solid. The
  bogie rides the floor and is left out.
- **Sole datum:** the sole is the robot's ground datum, exact in every model.
  At the bottom of the rise stroke the rig holds the sole a fixed 0.20 m above
  the floor, so the foot boxes need 0.15 m to the floor.
- **Resting loads:** a load resting on its rig (heavy module rig, foot rig)
  doesn't count the floor under that rig, or the heavy rig's feet on it.

## States measured

| Equipment | States |
| --- | --- |
| Leg rig (`indexed_leg_rail`, `leg_cradle`) | Both legs:<br>- lying at the build station with the foot support under and away<br>- lying at the hip notch; left leg also at the parking notch<br>- travelling to the bay stop<br>- rolled 45–270° on the turnover<br>- tilting 10–90° and rising into the hip, lower gantry open<br>- clamp release steps 1–5 at the dock<br>- empty head returning<br>- empty head gripping the queued right leg<br>Also the real rig sweep (`motion_error`) of the empty head's way home: tilt back, travel home, index to the station, then grip the queued right leg (release 5 → 0) |
| Gantry (`module_supports` jaws and arms, lower access) | Hip docked, jaws open and closed, lower gantry open and closed; both legs docked |
| Heavy module rig | Hip lowered and raised |
| Foot rig (`supported_fixture`) | Foot turned 0, ±45, ±90° |
| Foot carrier | Path 0–3; the leg rig's foot support from path 2 |
| Crane | Every leg of the foot, right-foot and hip trips, sampled at 0% and 50% of each leg. The source rig is excluded at the first pose and the receiver over the last two legs (approach and set-down). The shin, fork and spar trips to the raised receivers are not measured here; `crane_ride_routes_test` covers them |

The lower gantry openings, the rear leaves, the fingers and the closed leaves
are all part of these states. No doors or aisles are on these routes: the hip
is carried at Y 10.8 over the closed lower leaves, and the legs stay in the rail
corridor.

## Results

Before = geometry at `f609505`; after = this change. Worst row per state. A
negative value means overlap; the test's search stops at half the box's
smallest size, so a member fully inside reads about −0.07 to −0.15.

| Equipment | State | Envelope vs collider | Req. | Before | After | Change |
| --- | --- | --- | --- | --- | --- | --- |
| Leg rig | Lying (table, notches, travel) | calf vs bogie | 0.50 | −0.18 | 0.54 | Lying axis 1.85 → 2.70 |
| Leg rig | Lying | calf vs floor, transfer table, cassette pads | 0.50 | 0.10 | 0.95 | Lying axis |
| Leg rig | Lying, rolled, tilting, rising, release | calf vs spine, crossbars, mast, pivot bearing | 0.50 (bearing 0) | −0.18..−0.07 | 0.50..0.70 | Rear members moved behind the calf; mast column split from the bearing |
| Leg rig | Every leg-rig and carrier state, loaded and empty | holder vs floor, transfer table, fixed solids | 0.05 | not measured | 0.10 (knee bearing over floor and table) | Bearing z 2.45, empty head at the axis |
| Leg rig | Empty head's way home and re-grip (rig sweep) | holder vs world | clear | clear | clear | The first version of this change was refused at 97.5% of the tilt-back (bearing in the floor); fixed |
| Leg rig | Tilting at the bay | hip ball vs gantry arms | 0.50 | 0.58 | 0.58 | `lying_power` 1.4 keeps the higher axis from closing this (under 0.45 without it) |
| Leg rig | Tilting at the bay | foot vs floor (sole datum) | 0.15 | 0.20 | 0.18 | — |
| Leg rig | Tilting and rising | thigh vs opened rear outer leaf | 0.50 | 0.45 | 0.55 | Rear leaf hinges at \|X\|3.0 |
| Leg rig | Empty head gripping the queued right leg (release 3–5) | calf vs spine, crossbar | 0.50 | −0.18 | 0.50 | Withdrawn empty head at the loaded axis |
| Gantry | Both legs docked, lower closed | thigh vs fingers | 0.50 | −0.05 | 0.50 | Fingers 0.55 m outboard, extend 1.1 |
| Gantry | Both legs docked, lower closed | thigh vs lower leaves | 0.50 | 0.40 | 0.50 | Leaves 1.1 m deep |
| Gantry | Both legs docked | thigh vs rear leaves | 0.50 | 0.35 | 0.50 | Rear leaves 1.05 m deep |
| Gantry | Hip docked | jaw links vs socket caps | 0 | 0.05 | 0.05 | Superseded 2026-12-21: the horn grip has no links; horn ↔ PV-530 cap 0.020 (`author_hip_build.py` horn audit) |
| Gantry | Hip finished, jaws closed | arms vs rear centre and side skirts; jaw handles vs side skirts and outer plates | 0 | −0.15..−0.02 | same | **P2**, built 2026-12-21 (grip at the PV-100 horns) |
| Gantry | Hip docked | jaw drives, rods and handles (structure) vs hip body | 0.50 | inside | same | **P2**, built 2026-12-21 (grip at the PV-100 horns) |
| Heavy module rig | Lowered and raised | hip vs rig control panel | 0.50 | 0.12 | 0.52 | Panel X 1.25 → 0.85 |
| Heavy module rig | Lowered and raised | rear centre skirt vs jaw columns | 0 | −0.01 | 0.06 | Pelvis jaws X ±0.65 → ±0.72 |
| Crane | Hip trip | hip vs rig panel (lift off) | 0.50 | 0.12 | 0.52 | Panel |
| Crane | Hip trip | hip vs closed lower leaves, gantry | 0.50 | > 0.5 | > 0.5 | — |
| Crane | Foot and right-foot trips | foot vs foot rig access platform | 0.50 | 0.67 | 0.67 | — |
| Foot rig | Turned 0..±90° | FA-02 toe vs end bearings and pedestals | 0.50 | −0.15 | 0.55 | End frames z ±1.72 → ±2.42 |
| Foot carrier | Path 0–3 | foot vs carrier and rails | 0.50 | 0.76 | 0.76 | Route follows the new axis |
| Foot carrier | Path 1.5–3 | foot vs the leg rig's foot support | 0.50 | 0.06 | 0.06 | **P1**, resolved in design |
| Leg rig | Most states | yokes, clamp fingers, foot support vs armour; crossbars (which span to the inboard yoke) vs the other docked leg | 0.50 | fully inside | same | **P1**, resolved in design |
| Leg rig | Standing at the bottom of the rise; rolled past 90°; empty head release 1–2 and tilt-back | bogie and low slides under the foot; mast through the leg; empty head through the calf | 0.50 | −0.18..0.03 | same | **P3**, resolved in design |

The routine test asserts every row that isn't marked P1–P3. Deferred rows are
held by a ratchet, `game/workshop/tests/equipment_clearance_deferred.json`: one
entry per rule, member family, envelope (own leg, other leg, queued leg or load
box) and state family, with its worst clearance. A new entry or a worse
clearance fails; improvements print and can be locked in with
`WRITE_CLEARANCE_RATCHET=1`. The deferral rules name members, not whole states:
P1 the side yokes, clamp fingers and foot support (and the crossbars only
against the other leg), P2 the gantry's arms and jaws against the hip, P3 the
four named cases below. The evidence file is
`game/workshop/verification/equipment-clearance.json`.

## Changes made

All are coarse inflated-box sizes and positions. Layout data comes from
`tools/author_workshop_blockout.py`, regenerated into `assets/workshop-layout.json`.

- **Leg rig**
  - Lying axis (`LYING_Y`) 1.85 → 2.70 m (`lying_lift` 2.20).
  - New `rail.lying_power` 1.4: the extra height drops early in the turn.
    `indexed_leg_rail.snapshot_pose` reads it; default 1 is the old curve.
  - Holder rear members: spine and crossbars z 1.45/1.42 → 2.35; yoke rear
    1.5 → 2.55 with an engaged length of 2.60; folded fingers z 1.35 → 2.40.
  - Interim, until the holder redesign: the knee pivot bearing at z 2.45 stays
    0.10 m above the floor and table when lying; its mast column stands just
    behind it at z 2.55 (new `holder.mast.z`), 0.5 m off a tilting calf.
  - The withdrawn empty head lies at the loaded axis (`empty_root_lift`
    2.25 → 3.00), so its rear members clear a queued calf by 0.50 m.
  - Turnover axis 3.1 → 3.6 m, as the leg build design's R2 asks: a 0.90 m lift.
  - Lying axis 2.70 m rather than R2's 2.35 m: the coarse calf (Y−1.75) over
    the 0.41 m bogie needs 1.75 + 0.41 + 0.5 = 2.66 m. R2 now records this;
    2.35 m returns if the redesign opens the bogie under the calf, as
    Revision 3 does (not built).
- **Foot handoff:** the foot dispatch route, the carrier receiver and route
  (+0.85 m), the shin, fork and spar crane receivers (y 2.70), and their
  re-planned crane routes. The queued right leg's home in `robot-content.json`
  is set to y 2.70. That is byte-identical to the generator's output
  (`author_right_leg.py` reads the foot dispatch route). The full
  `author_leg_prototype.py --check` fails before and after this change, only on
  `robot-definitions.json`'s existing crane pickup drift.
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
turnover lift, the lying curve), `joint_restraints_test` and
`workshop_style_audit` (home from the spec).

**Old saves:** a save made with the turnover raised above the new 0.90 m lift
is refused on load, and a saved queued right leg sits at the old 1.85 m height.
There are no migrations, by decision; start from the stage picker.

## Proposals deferred (resolved 2026-12-21)

All three are answered by the holder's Revision 3, approved 2026-12-21:

- **P1:** a one-sided holder. An outboard strongback grips the outer pads through
  windows in the outer plates only, and armour goes on at the rig.
- **P2:** the gantry patches and jaws move to PV-100 horns at the socket
  housings' rear outer corners; the skirts stay as drawn.
- **P3:** no masts. The bare leg rolls on a headstock and tailstock while the
  holder stays parked in the bogie; tilt and rise happen at a tower per bay
  stop; the folded holder returns empty at least 0.53 m from the docked leg.

The analysis below is the record that led there.

### P1: the leg holder has no room on the inner side

The docked thighs (and calves) are 0.20 m apart by design. The holder grips
from both sides: side yokes at ±0.975, clamp fingers on the support faces at
±0.80, and a foot support that spreads to ±0.90 and slides 2.8 m up the leg.

- **The second leg:** with armour on, the holder's inner members sit inside the
  first docked leg.
- **Any leg:** the yokes and foot support pass through the armoured calf and
  thigh (−1.2..0.0 m). The foot support also comes within 0.06 m of the FA-02
  foot as the carrier hands it over.

Widening both sides makes the second leg worse, so nothing was resized. The leg
build design's [R1](../legs/build-design.md#workshop-changes-this-implies-requirements-for-the-rig-resizing)
states the same requirement: no holder part between the leg's inner face and the
centreline. Two ways forward were offered; option 1 was chosen
([holder](leg-holder-and-gantry-grip.md), Revision 3):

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

**Reach requirement for the redesign.** With the leg lying at 2.70 m, the fork
bolts and washers on its upper side are seen from only 4–6 of about 140
standing spots on the floor (nearest 1.6–1.7 m). At 1.85 m it was 36–37 of
about 185 (nearest 1.06 m). The foot slot drops from 11 to 6 spots. The redesign
needs the leg build design's rig galleries, or a platform route at the table;
no galleries are added now. Revision 3 adds them (STOW, LOW 1.50 m, HIGH 3.20 m). The independent review measured this with the real
`targeting.can_see` (eye 1.63 m, reach 2.35 m).

### P2: the gantry holds the hip through its rear skirts

The gantry arms (X ±0.47..0.83, Z 9.25..9.55) and hold-down jaws (X ±0.56..1.87,
Z 9.3..9.97) enter the hip from behind. They reach the crossbeam's bearing
patches at Y −0.52..−0.78. The rear skirts (PV-520/521, Y −0.90..−1.00,
Z 8.95..10.45) and the waist band above them close the whole rear. The arms
overlap the skirts by up to 0.15 m, and the jaw handles overlap the side skirts
and outer plates.

The bearing patches are a hip interface, so this needed a hip decision. The
first option was chosen
([Part 2](leg-holder-and-gantry-grip.md#part-2-the-gantry-grip-at-the-rear-outer-corners-p2)):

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
- Gripping the queued right leg, the head jumps to its empty height at release
  1–2 before it moves in, so the spine, crossbar, bearing and mast pass through
  the queued calf and thigh. The same pattern exists at `f609505`.
- Tilting back, the empty head's crossbar passes 0.03 m behind the docked calf.

Fix them with P1's holder redesign (done in design: Revision 3's P3 table).

### Not resized

- **Contacts that must seat on the real parts in phase 4:** the foot carrier's
  end stops (still at the FA-01 heel), the foot rig's clamp fingers and arms
  through the FA-02 toe crossmember, and the leg holder's clamp fingers.
- **Front guard swing:** the guards' 35° free swing toward the closed lower
  leaves only happens with leg articulation, which isn't a workshop state. Their
  70° service position needs the lower gantry open.

## Not verified

- **Stage starts:** with the stage runner the review used, `right_leg_build`,
  `right_leg_dock` and `chest` all start. So both legs' build, dock and empty
  return pass the real rig sweeps.
- **Diagnostics need the user's request:** `indexed_leg_rail_test`,
  `aim_point_audit_test`, `crane_ride_journey_test` and `stage_sequence_test`.
  `stage_sequence_test` already fails later, at `head_sensors`.
- **Reach on the leg table is for the user to playtest.** The lying leg is
  0.85 m higher, so connections on its upper side are now around 3 m up.
- The finger patches are 0.55 m further from the hip sockets, and the lower
  leaves are 0.1 m narrower. Reach and walking there are also for the user to
  playtest.
