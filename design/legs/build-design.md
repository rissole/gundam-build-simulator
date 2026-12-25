# Left leg build design (look demo)

2026-12-20 · Design only, under delegated authority · Revised after independent review · 2026-12-21: rig requirements answered by the approved [leg holder](../game/leg-holder-and-gantry-grip.md) Revision 3.1 · 2026-12-24: benches replace the cylinder jig and thruster stand, harness steps moved, rig controls measured

How the left leg, from hip ball to ankle flange, is built on the leg rig for the
[look demo](../game/look-demo-plan.md) (phase 2).

| File | Contents |
| --- | --- |
| [leg-components-detailed.csv](leg-components-detailed.csv) | 170 rows, 102 part numbers, **621 physical objects** per leg (484 bolts and washers). Also 2 prepared knee cylinders and 2 prepared thruster units. Supersedes [leg-components.csv](leg-components.csv) (41 rows) for builds |
| [build-steps.csv](build-steps.csv) | **114 steps**: prerequisites, station, tool, access direction and merge closures. Installs every leg object once. Steps from other manuals are referenced as `foot:T04` or `hip:HL-18` and never copied |
| [build-audit.md](build-audit.md) | What each step still lacks in the game: models, rig, stores (armour first) |
| [turnover.md](turnover.md) | The leg turnover: controls, measured stands, views and reach |
| [build-slices.md](build-slices.md) | The order to build the leg in the game |
| [model-briefs](model-briefs/README.md) | Missing models in order of need, one brief per modelling run |

Coordinates are leg-local metres as in LG-01: ground origin under the ankle,
+X inner, +Y forward, +Z up. Ankle Z1.0, knee Z5.10, hip Z9.20. The right leg
mirrors this: -L parts become -R, -A/-B parts swap places, and access
directions mirror in X. Right-leg step ids are the left ids with -R appended
(e.g. D03-R, D05-R), as the hip and foot manuals reference them. The right leg's foot arrives differently; see
[Foot transfer](#foot-transfer-and-ownership-at-the-ankle).

## Renumbering (model runs must follow)

One physical fastener has one number across the robot. Variant suffixes are -A,
-B… only; the "-C = captive" idea is dropped. Captive screws are a different
fastener type from plain bolts, so they get their own hardware code, **S**
(screw), beside H (bolt) and W (washer). This leaves every existing plain
number (H-36140, H-12050, H-12040) unchanged.

| Was | Now | Where it must change |
| --- | --- | --- |
| LG-H36140 (captive M36×140) | **S-36140** | Leg CSV (done). Thigh GLB node names in the next model run |
| LG-H24090-A (captive M24×90) | **S-24090** | Leg CSV (done). Thigh and knee GLBs |
| PV-H24090 (captive M24×90, same screw) | **S-24090** | Hip CSV and hip steps (hip author) |
| LG-H24090 (plain M24×90) | **H-24090** | Leg CSV (done). Thigh GLB (brackets) and knee GLB (kneecap bracket) |
| PV-H12040 (M12×40) | **H-12040** (existing shared) | Hip CSV and hip steps (hip author) |
| H-12050-C (foot captive M12×50) | **S-12050** (applied) | Foot CSV (foot author). The leg's plain axle-cap screws stay H-12050 |
| W-36 modelled 5 mm on the thigh plates | **W-36 stays the shared 6 mm washer** | The next thigh model run corrects the 20 washer meshes and their seats |
| LG-360 knee eye pin | **LG-P95280** (Ø95 × 280) | Leg CSV (done). Follows PV-P60220 / SH-P40 |
| LG-361 eye-pin keeper | **LG-K95** | Leg CSV (done). Follows PV-K60 / SH-K40 |
| LG-260-L / LG-260-R | **LG-260-A / LG-260-B** | Already in the thigh GLB |
| LG-345, LG-346, LG-460 ("handed", qty 2) | **-A outer / -B inner** | Mirror pairs on one leg that swap on the right leg, like FA-100-A/-B |
| LG-100, 110, 120, 210, 215, 220, 225, 240, 242, 244, 250, 320, 325, 410, 415 | **same number + -L** | The right leg uses -R. The game already labels LG-100-L and LG-120-L |
| LG-340, LG-450 (one object each) | **Prepared assemblies** of LG-341…344 + LG-347…365, and LG-451…455 | Split into parts in the knee-cylinder and thruster model runs |

The four shin-flange bolts H-36090 and washers W-36 are now leg rows. The foot
CSV must drop its "Shin flange" rows (foot author).

## Decisions

1. **Order: skeleton → hip-end fittings → thruster cradle → knee cylinders →
   services → engines → armour → dock.** The cradle goes before the cylinders
   because their lower ends (X±0.44, Z4.30) would block it coming down; LG-01
   [open question 36](../../models/leg-lg01/OPEN_QUESTIONS.md) resolved it the
   same way. The engines come after the cylinder bodies and the services.
2. **Armour goes on at the rig, except some thigh plates.** The front plate
   LG-200 goes on at the gantry after the hip pages. So do the outer and rear
   plates LG-210, LG-220 and LG-225 and the rear stays LG-270 and LG-271, once
   the leg rig is home (measured and built on the left leg, 2026-12-24).
   Reasons and risks are
   [below](#armour-before-or-after-docking).
3. **The turnover sets the rhythm.** The work goes roll 0 (front up) → roll 180
   (rear up, raised) → roll 0, lowered → roll 180, raised → roll 0, lowered. The
   turnover steps (T01–T04) are guidance pages, each a full roll cycle (see
   [Turnover](#workshop-changes-this-implies-requirements-for-the-rig-resizing)).
   Roll state is an access condition, not a prerequisite: no later step lists a T
   step, and D01 checks "roll 0, lowered" as an interlock.
4. **Bench batches, on the normal workbenches** (user decision, 2026-12-24: no
   dedicated fixtures).
   - Both knee cylinders: 11 pages each, 49 pieces, rod first; each is pinned into the leg before the next
     ([fit](#knee-cylinders-on-the-workbench)).
   - Both engines: 25 pages for the first, the second built or taken finished ([design](engine/README.md)).
     Each retaining ring LG-441 goes on before the bell, because the bell is wider than the ring.

   Everything else is built in place.
5. **The knee cylinders carry neutral locks** (rail and captive pin, as on the hip
   cylinders). Once both cylinders are pinned, they hold the knee, and the ankle, knee
   and flange braces come off the leg (A00). Undoing a knee pin puts the knee braces
   back first.
6. **Seats hold their landed load** (user decision, hook ride). Every
   landing seats on a key, spigot, rest or tab, or sits under gravity at its
   roll state. The hook is released before fastening. No step needs
   `seat_holds false`.
7. **Rigid parts merge by rigid frame**: thigh, shin, each cylinder half and each
   thruster unit. Nothing merges across the knee, the cylinder slide, a flexible
   run or a hinged hatch.
8. **Grouping:** one step per connection (a bolt pattern is one step).
   - Identical brackets on one face share a step.
   - At the bench, parts that form one sub-operation share a step: rod, wiper and
     gland; sensor, rail and index pin.
   - Each distinct rig part has its own placement.
   - Batch pages build both units of a pair together.

   Every bolt and washer is still placed one at a time ([Q1](#open-questions),
   closed).
9. **The control changes from step to step** (user: "too many levers"). The axle goes
   home with the hand ram (S10), the cable clamps shut with the clatter bar (V13), and
   the turnover uses a wheel, the clamp handle, a chain and a ring. The player always
   sees the load reach its place.
10. **A step that needs several parts lights them all for pickup, then shows the
    fitting.** Bolts and washers are still placed one at a time, washer first.
11. **The shin harness goes on at roll 0** (V11, V13, right after S06). At roll 180 its
    socket and two lower clamps are out of reach ([turnover](turnover.md#reach-at-roll-180-walkways-high)).

## Subassembly tree

Logical groups add no inventory object. `[bench]` = built on a workbench
and installed as one prepared object. `[foot]` and `[hip]` mark other manuals'
pages, referenced by step ID.

```
left leg
├─ complete left foot [foot T01–T05: seat at the leg rig's foot station on sole pallet #1, then withdraw]
├─ shin frame ─ LG-100-L, H-36090 ×4 + W-36 ×4, LG-513 socket, LG-130 bearings
│  ├─ knee drive, lower ─ LG-346-A/-B brackets, lower LG-P95280 pins + LG-K95 keepers
│  ├─ calf internal ─ LG-440 cradle, LG-441 rings ×2, LG-442 heat shield, LG-505 feed manifold,
│  │                  LG-444 hangers ×2, LG-506-A/-B feed hoses, LG-512 shin harness, LG-521 clamps ×4
│  │  └─ thruster units ×2 [bench] ─ LG-451 body, LG-452 nozzle, LG-453 clamp halves ×2, LG-454 valve block, LG-455-A/-B band halves ×4
│  ├─ calf armour ─ LG-482-L / 483-L / LG-480 ×2 stays; LG-410-L, 415-L, LG-400, LG-420, LG-430, LG-470 ×2
│  │  └─ hatches LG-460-A/-B on LG-461 hinge pins
│  └─ kneecap ─ LG-310 bracket, LG-300 shield
├─ knee joint ─ LG-135 spacers, LG-140 axle, LG-150 cap, LG-155 stops ×2
├─ thigh frame ─ LG-110-L fork, LG-120-L spar
│  ├─ hip end ─ LG-125 collar halves ×2, LG-240-L / 242-L / 244-L carriers
│  ├─ knee drive, upper ─ LG-345-A/-B brackets, upper LG-P95280 pins + LG-K95 keepers
│  │  └─ knee cylinders ×2 [bench] ─ LG-341…344, LG-347…365 (barrel half and rod half)
│  ├─ thigh services ─ LG-250-L block, LG-255 U-loop + LG-256 clips, LG-500 manifold,
│  │                   LG-501-L, LG-503-L, LG-510, LG-520-A/-B/-C, LG-230 guard; LG-502-A/-B hoses
│  ├─ knee crossover ─ LG-504 feed hoses, LG-511 harness (flexible, across the open rear knee)
│  ├─ knee guards ─ LG-330 ×2, LG-320-L, LG-325-L (on the fork cheeks)
│  └─ thigh armour ─ LG-260-A/-B, 265-L, 266-L, 270-L, 271-L brackets; LG-210-L, 215-L, 220-L, 225-L; LG-200 [after hip HL-18]
└─ hip interface [hip HL-01–HL-18] ─ ring, stop cage, three cylinders and pins, catches, hoses, U-loop coupling, release gate
```

## Bench builds and rig builds

| Build | Where | Pages | Notes |
| --- | --- | --- | --- |
| Knee cylinders ×2 (LG-340), B01–B07 | Workbench, one per bench | 7 for the pair | Hung on the bench's long hold, as the hip cylinders are. The index rail is the gauge for neutral length. Each cylinder waits on its bench until K05 or K08 |
| Engines ×2 (LG-450), [25 pages](engine/README.md) in place of B08–B13 | Workbench long hold; the bell on a second bench | 25, then 0 or 25 | Turning and tilting freely. Each waits on its bench until E01 or E04 |
| Everything else | Leg rig | — | Mounted where it is used; the turnover brings every face to a working height |

Bench pages have no rig prerequisite. The two pairs fill all four benches, and the hip
cylinders use three of them later, so build the engines after the knee cylinders leave.

**Carrying.** Both units are two-hand carries, like the hip cylinder. The walk is short:
the benches stand past the leg rig's foot end, where the walkway stairs are. The knee cylinder is 2.3 m long and
goes up the walkway stair at roll 180; check that in its slice. The fallback is a
ridden crane trip.

### Knee cylinders on the workbench

A bench is 2.6 m long and the knee cylinder 1.99 m at neutral, so it fits with
0.30 m spare at each end. It can't swing round there:

| Option | What it takes | Trade-off |
| --- | --- | --- |
| **1. Lay it along the bench and only roll it (recommended)** | The long hold as it is, 1.65 m up. TILT rolls the cylinder about its own length; TURN is refused | Every bolt can still be turned to the player. Both ends are reached by walking along the bench. No new equipment |
| 2. Raise the hold so it can turn freely | Hold at about 2.05 m | Work ends up overhead, and the ends sweep 1.16 m into the neighbouring bench and the aisle |
| 3. Build the barrel half and rod half apart, then join them | Two holds and a joining step | More steps, and joining still needs the full length |

[Model brief 4](model-briefs/04-knee-cylinders.md) fixes that length. Over 2.5 m,
option 1 would stop working.

## Stages, supports and access

The leg lies along the table with the holder's outboard strongback low beside it,
so at roll 0 it lies on its back, front up. The holder grips the outer fork pad
(Z6.10) and outer shin pad (Z2.80) through outer pad windows in the armour (Q7).
The tailstock fork takes the sole pallet once the shin is bolted. Rolling needs
the headstock gripping, the clamps released and the turnover raised; lowering
needs roll 0.

| Stage (steps) | Roll / height | Support during work | Access | Content |
| --- | --- | --- | --- | --- |
| Foot transfer [foot T01–T05] | — | The foot rig's sole support and pallet #1, until leg S03 | Foot rig controls | The foot manual seats the complete foot at the leg rig's foot station (T04). It withdraws (T05) after the shin bolts (S02) and the tailstock fork (S03), leaving the pallet |
| Skeleton (S01–S16, V11, V13) | 0, lowered | Seats: shin on the adapter key and outer shin nose; fork on the boss and outer fork nose; spar on the fork flange. Then braces | Both sides of the table; outboard aisle (−X, 1.20 m) for the axle | Shin, shin bolts, tailstock fork, braces, socket, plug, bearings, spacers, fork, axle, cap, spar, flange, stops, shin harness and its clamps |
| Hip end (H01–H05, H08) | 0; H08 at 180 | Holder at roll 0, the heads at 180; the hip end overhangs the table | Head end of the table | Collar, three carriers, service block, U-loop (parked) |
| Cradle (C01, C02, A21, C04) | 180, raised | Gravity on the shin rear pads | Rear, from the HIGH galleries | Cradle with its heat shield aboard, four bolts; both front calf stays, from the floor under the leg; feed manifold |
| Knee cylinders (K01–K10; upper brackets K03, K04 at 0, from the floor, before the turnover) | 180, raised | Gravity in the open-top clevis rests | Brackets from the sides past the cradle crown; outer pins −X, inner +X | Four brackets, two cylinders, four pins and keepers |
| Services (V01–V10, V12) | 180, raised | Headstock and tailstock (holder released) | Rear channel and inner side | Manifold, rigid pairs, hoses, thigh harness, clamps, guard, crossover |
| Engines (E01–E06, C05) | 180, raised | Gravity in the cradle seats | Rear, into the open bay | Two units with their rings on, ring bolts, feed hoses, igniter plugs; then the hanger rails, which would hide ring bolts |
| Armour (A00–A33) | 180 → 0 lowered → 180 raised | Tabs in sockets; gravity at roll 0 or 180. The outer side plates go on with the heads gripping and the clamps released (holder H4) | Rear stays at 180; sides and front at 0; rear closures at 180 | Rear stays; braces off; sides, knee guards, calf shells, hatches, shin plate, kneecap; then shroud, bridge, rails, thigh rear covers |
| Dock (D01–D05) + [hip HL-01–HL-18] | 0, lowered | Holder (clamps engaged) through travel; the bay tower tilts and raises it; until HL-18 | Gantry deck 8.4 m | Heads park, tailstock away, travel to the bay. The hip manual takes over (tower rise, ring, cage, cylinders, pins, U-loop, release gate). Then LG-200 |

Steps with no prerequisite between them can go in any order, for example
S05–S06 against S07–S16, and the hip-end fittings against the knee.

## Armour before or after docking

**Decision: fit all armour at the rig except LG-200 and its two front brackets (H06, H07), with its 4 captive M36 and 4
rib ties (D04–D05), and LG-210, LG-220, LG-225, LG-270 and LG-271.** Those five
moved to the gantry on 2026-12-24: the leg clamps hold the thigh's outer side and
rear at the rig, and with them open only the foot clamp holds the leg. They
go on by crane and by hand from the decks, before the sole pallet goes back.
[build-steps.csv](build-steps.csv) still lists them at the rig. LG-200 goes on at the gantry after the hip's release gate
HL-18 (ring, cage, six pins, three locks) and the U-loop coupling HL-17.

Reasons:

- **The second leg's inner plates cannot go on after docking.** LG-215-L,
  LG-415-L and LG-325-L need a 1.2 m inward pull. Docked thighs (and calves) are
  0.20 m apart. Fitting at the rig is the only order that works for both legs.
- **The rig puts every face at working height.** At the gantry the calf hangs at
  world 3–6 m, below the 8.4 m deck.
- **Only LG-200 blocks hip work.** The front pins on LG-240-L / 242-L come out
  along +Y and need about 0.42 m (pin plus tool) inside the plate. The service
  block sits behind its top. The rear pin on LG-244-L, at leg-local
  (−0.124, −0.464, 7.400) (0.124 m outboard of the spar axis, per
  [thigh-and-hip](thigh-and-hip.md#model-settled-working-values--2026-11-01)),
  comes out along −Y through the open centre channel. The cheeks cover no pin path.
- **LG-200 comes off along ±Y** independently of the other plates and faces the
  front deck. It goes on before the hip's front guards; the hip manual adds D05
  as a prerequisite of HG-03.

Risks:

- **Hip-corridor obstructions: moved in the models' briefs.** LG-250-L now sits on a
  service arm in front of the neck, LG-230 is shortened to Z 6.10–7.12, and the runs
  go round the inner side ([brief 3](model-briefs/03-spar.md)).
- **The outer front hip pin would meet LG-260-A,** so both front brackets (H06, H07) go on
  at the gantry after the front hip pins.
- **Pending, being measured by the armour builder:** the holder's nose fills LG-210-L's
  window (A05, A06); the locked beam brace meets LG-200 and LG-260-A/-B (H06, H07,
  D04); and whether A01, A02 and A30–A33 can go on from the gantry's rear deck.
- **The holder must work beside the first leg** (workshop changes, R1), and the
  armoured calf hangs low on the table (R2). Both are answered in design by the
  holder's Revision 3; neither is built.
- **LG-200 at the gantry:** the plate spans world 7.3–9.75 m. It is lowered
  through the 0.5 m slot between the hip front (Y+0.90) and the deck edge
  (Y+1.40), past the PV-502 guard brackets. Its lower screws sit about 0.8 m
  below deck level. The insertion path and screw reach are unverified
  (verification list).
- **Closures over unfinished work are blocked by data.**
  - Every plate, cover and guard step depends on each connection it covers. The
    side plates and rear covers need the cylinder hoses and sensor plugs; LG-200
    needs HL-17 and HL-18.
  - The step audit enforces 14 of these closure rules, following prerequisites
    into the hip manual.
  - `dock_ready` (D01) needs every rig step.

## Foot transfer and ownership at the ankle

Ownership (coordinator rule):

- **The foot manual** owns everything up to and including the transfer, and
  fitting FA-605-L inside the foot with its shin plug parked.
- **The leg manual** owns the four shin bolts (S02, now leg CSV rows) and the
  shin-plug connect (S06, no new object).

Left leg:

1. Foot T01–T04: the foot rig raises, travels, turns and seats the complete foot
   at the leg rig's foot station. Its sole support keeps holding, with sole
   pallet #1 twist-locked under the six pads
   ([pallet hand-off](../game/leg-holder-and-gantry-grip.md#sole-pallet-hand-off-h3-revision-31)).
2. S01: the shin lands on the adapter key and the holder's outer shin nose (a
   ridden trip). The seat holds.
3. S02: four M36 through the shin plate into the adapter.
4. S03: tailstock IN; the fork advances along the lane onto the pallet's lug
   pins and latches.
5. Foot T05: the sole support draws its back bolts and withdraws; the pallet
   stays on the tailstock. T01, the first roll, needs foot T05.
6. D01's tailstock AWAY holds pallet #1 0.6 m off the sole. After D02 (the leg
   has left the station), foot T06 RECOVER takes the pallet back to the foot
   rig.

Foot first matches today's accepted flow, and it gives the shin two supports (key
and outer shin nose) when it lands. The foot design's T03/T04 text says the flange "faces the
shin baseplate". Under this order it should read "the shin's landing position";
the foot author is asked to align the wording.

**Right leg:** the right foot is a prepared delivery on sole **pallet #2** (foot
design Q7). Its pages differ only at the start:

1. The empty holder is home, released. NEXT LEG switches to the right
   strongback, then an empty GRAB (at build, no head condition) deploys its
   noses.
2. The ridden trip lands the pallet and foot on the foot carrier (trip and
   receiver unchanged), which bolts the pallet's back. The carrier makes its 90°
   turn and presents the pallet's lug pins to the tailstock fork, which must be
   empty (foot T06 done).
3. S01–S02 are the same: shin, bolts.
4. S03-R: tailstock IN; the carrier draws its back bolts, withdraws and leaves.
   Pallet #2 stays on the tailstock; there is no removal trip.
5. FA-605-R arrives fitted with its plug parked, so S06 is the same.

All later pages mirror the left leg.

## Ownership at the hip

The hip manual owns the docking pages: HL-01 rise, HL-02–HL-04 ring and cage,
HL-05–HL-16 cylinders, pins, catches and hoses, HL-17 U-loop coupling and HL-18
release gate (right leg: HR-*). This CSV only references them:

- D01–D03 bring the leg to the bay stop; HL-01 should list D03.
- D04–D05 fit LG-200 after HL-17 and HL-18.
- The U-loop LG-255 is a leg object fitted at the rig (H05) with its free end
  parked. The hip couples it.

The thruster feed needs a source. LG-250-L, LG-255 and the hip's PV-401 gain a
propellant dry-break pair beside power/data and hydraulics. The hip author is
asked to add it to PV-401.

## Knee restraint

The braces keep the craned stack aligned until it is retained. The flange is rigid
once bolted (S14). The knee is held once both cylinders are pinned with neutral
locks engaged (K06–K10). A00 then takes the knee, flange and ankle braces off the leg:
even stowed, they stand in the space of the cheeks, guards and shells.

**During every lift and roll** the holder is released and the bare leg hangs
between the headstock cup on the ball and the tailstock fork on the sole pallet.
The roll torque passes through the ankle braces and the knee braces (or the
locked cylinders and the finished ankle, once the braces are off).

**Undo rule:** before a knee eye pin, a cylinder or the flange bolts come out,
put the knee and flange braces back. This matches the hip's rule of reacquiring
support before undoing retention. Game change: the rig's `braced` interlock
accepts the locked cylinders in place of the knee braces.

## Merge groups and enclosure

Merging only changes rendering. Identities, slots and undo stay per object
(`assembly_render_group.gd`). A group **closes when its last member is installed**;
`merge_after` marks where that happens in the default order. Members already
fitted batch as usual before then.

| Group | Rigid frame | Members (installing steps) | Closes after |
| --- | --- | --- | --- |
| knee_cylinder_barrel ×2 | Cylinder barrel | Barrel, base-eye bearing and ring, gland, wiper, valve block, sensor, index rail and pin, screws (B01–B03, B06–B07) | B07 |
| knee_cylinder_rod ×2 | Cylinder rod | Rod, rod eye, its bearing and ring, lock collar (B03–B05) | B05 |
| thruster_unit ×2 | Shin (own group: partly visible) | Whole unit, except its ring ([its 25 pages](engine/README.md)) | Valve block (page 25) |
| shin_frame | Shin | Shin, shin bolts, socket, bearings, lower brackets and pins, calf and shin stays, kneecap bracket | A24 |
| thigh_frame | Thigh | Fork, spar, flange bolts, spacers, axle, cap, stops, collar, carriers, upper brackets and pins | K10 |
| thigh_services | Thigh | Service block, U-loop clips, manifold, rigid pairs, thigh harness, clamp blocks, cable guard | V09 |
| calf_internal | Shin | Cradle and bolts, heat shield, feed manifold, hangers, engine rings, engine feed hoses, shin harness and clamps | C05 |
| thigh_armour_brackets | Thigh | Six brackets, 16 + 16 | H07 (gantry) |
| knee_guards | Thigh | Bearing covers, both guards | A12 |
| calf_armour_shell | Shin | Shells, shin plate, kneecap, shroud, bridge, rails | A29 |
| thigh_armour_shell | Thigh | Five plates, 28 + 28 | D05 (gantry) |

Never merged: LG-255, LG-502-A/-B, LG-504 and LG-511 flex, LG-510's two sensor branches,
and the hatches LG-460-A/-B open.

**Enclosure = `calf_internal`, exactly.** It hides when LG-410-L, LG-415-L,
LG-420 and LG-430 are fitted **and both hatches are closed**. Removing any of
these, or opening a hatch, restores it. The whole group hides or shows at once,
so the batch never needs a partial rebuild. In the calf, the CSV's `hidden`
visibility now marks exactly these parts. The shin socket LG-513 and the engine
valve blocks LG-454 are `gap`. Elsewhere `hidden` describes the assembled look
only: the thigh keeps its open rear channel and the knee its open rear, so no
other render hiding applies.

## Pacing

Per leg: 114 steps, 621 objects, 13 ridden crane trips and 4 rolls. The bench has
7 + 6 pages. The ridden trips are:

- S01 shin, S09 fork, S13 spar and C01 cradle;
- the eight large plates: A05, A07, A15, A17, A22, A26, A30, A32;
- D04 LG-200.

Eight plate trips in a row of armour may drag. LG-265-L and LG-266-L already go on by
hand; judge the first ridden plate in play before building the rest.

The rhythm alternates scales: a heavy lift, a bolt pattern, a small connection.
Bench batches fall between rig chapters, and each roll opens a new face.

Fasteners dominate: 484 of 621 objects, about 242 bolt-and-washer pairs per leg.
Placed one at a time (Q1, closed), that is about 25 minutes of hardware per leg
plus stores walks.

## Workshop changes this implies (requirements for the rig resizing)

- **R1 — Second leg's holder beside the first leg.** Docked thighs, and calves,
  are 0.20 m apart (inner faces 0.10 m from the centreline). From D02 to HL-18,
  the second leg is held beside the armoured, docked first leg. No holder part
  may sit in the inboard 0.20 m gap, and the coarse-box margin doesn't fit there
  either. Requirement: no holder part may lie between the leg's inner face and the
  robot centreline. At the thigh that means nothing beyond leg-local X+1.00 m, at
  every tilt and rise position.
  **Resolved: option 1** ([leg holder](../game/leg-holder-and-gantry-grip.md),
  Revision 3, approved 2026-12-21): an outboard strongback grips the outer pads
  only, with nothing inboard and no rear contacts. Pad windows are cut on the
  outer side only (open question 7). The rejected options were inboard fingers
  through windows from inside the armour cavity, and inboard contacts that
  retract once the ring is bolted (HL-03).
- **R2 — Nozzle height against the spine and floor.**
  - The leg axis lies at world 0.5 + 1.35 = 1.85 m. From E01 onwards, the nozzle
    limit (Y−1.64) sits 0.21 m above the hangar floor at roll 0.
  - Today's spine (Y−1.45) sits at world 0.40 m. Moving it to Y−1.64 puts it at
    the nozzle tips with no margin.
  - Requirement: raise the lying height and roll axis by about 0.5 m, to axis
    world 2.35 m and roll axis 3.6 m. The alternative is an opening in the
    table and bogie under the calf.
  - Then recompute the rear-face height at roll 180, raised (about 5.2 m), the
    gallery heights, the tilt sweep and `dock_rise`.
  - **Settled 2026-12-20 for today's holder** ([equipment clearance](../game/equipment-clearance-2026-12-20.md)):
    lying axis **2.70 m**, roll axis **3.6 m** (turnover lift 0.90 m). 2.35 m
    counts only the floor, against the LG-01 nozzle limit Y−1.64. The coarse
    look-demo calf reaches Y−1.75 (2.40 deep), and the bogie under the knee and
    upper calf stands 0.41 m tall. With the 0.5 m coarse margin that needs
    1.75 + 0.41 + 0.5 = 2.66 m. 2.35 m holds again if the holder redesign opens
    the bogie under the calf (this requirement's alternative). The tilt sweep was
    re-checked (`lying_power` 1.4 keeps the ball 0.58 m under the gantry arms);
    `dock_rise` is unchanged.
  - **Holder Revision 3 (approved 2026-12-21, not built) takes that
    alternative:** the bogie has no masts and nothing under the calf, so the
    lying axis returns to **2.35 m** (`lying_lift` 1.85; calf 0.60 m above the
    floor) with the roll axis at **3.6 m** (lift 1.25 m). The turnover rolls
    the bare leg on the headstock and tailstock while the released holder stays
    parked in the bogie. At roll 180, raised, the rear faces are at 4.60 m
    (thigh) and 5.35 m (calf). Until the holder is built the game keeps 2.70 m.
- **Holder size** (settled by Revision 3). An outboard strongback per hand, low
  beside the leg: beam 0.75 m from the thigh and 0.90 m from the calf, struts and
  noses through the outer windows (Q7). Released, it stays ≥ 0.53 m from the
  leg; parked, ≥ 1.23 m outside the roll sweep. The corridor widens to X9.5–16.5
  and runs to Z32.4.
- **Turnover** (settled by Revision 3.1): it grips at the pad windows and the
  pallet, never on armour. Before each lift the clamps release (pins out, noses
  in, struts folded) with the heads gripping: a lined headstock cup on the ball
  band (Z9.00–9.65) and the tailstock fork on the sole pallet, which drives the
  roll. The fork advances along the lane onto the pallet's lug pins. Stops at 0
  and 180 only. After lowering at roll 0, GRAB re-seats the noses. One cycle:
  release, lift, roll, galleries HIGH and back, roll, lower, GRAB. The headstock
  grips once per leg (T01) and parks at D01; the tailstock is IN from S03 to
  D01, so the heads grip at every roll-0 page in between.
- **Rig galleries** (settled by Revision 3.1): one per side on the transfer
  table, each with its own lever: STOW, LOW (deck 1.50 m, leaves out, roll-0
  work and during lift and roll) and HIGH (3.20 m, only at roll 180, raised),
  with a stair at the foot end. Both decks' leaves are cut back at y 2.6–3.0 and
  4.5–6.3 over the struts' fold sweeps. STOW is needed only for travel. Reach from the leaf edge is 1.91 m to the front
  centreline at roll 0 and 1.91–1.97 m to the rear at roll 180. (From the floor
  at 2.70 m the fork bolts were seen from only 4–6 of about 140 standing spots.)
- **No jib hoist, cylinder jig or thruster stand.** Plates go by the ridden crane from
  their own stands; cylinders and engines are built on the benches and carried.
- **Turnover controls:** hip clamp wheel, the existing lift chain, and a roll ring
  ([turnover](turnover.md)).
- **Brace rule:** `braced` accepts locked knee cylinders. The flange brace is no
  longer required once the flange is bolted, nor the ankle braces once the ankle is
  finished (A00; [knee restraint](#knee-restraint)).
- **Outer side plates:** LG-410-L goes on and comes off with the heads gripping
  and the clamps released, because the deployed struts sit in its 1.2 m pull
  zone (holder H4). GRAB follows. LG-210-L goes on at the gantry instead.
- **Milestones:** `dock_ready` (D01's prerequisites) replaces `structural_ready`
  for travel and rise. Travel also needs the heads parked, the strongback-side
  gallery at STOW and the clamps engaged. Index (D02) needs no gallery state. Tilt and rise happen at the tower at each bay stop,
  whose carriage takes the holder's trunnion (holder top at world 7.70 m, 0.50 m
  under the 8.4 deck). `complete` comes after D05.
- **Empty holder:** with nothing carried, the clamps switch works at build with
  no head condition (the empty GRAB that deploys the next hand), and every empty
  holder move (table lever, travel, tower LOWER) needs release 5.
- **Equipment the holder redesign changes** (Revision 3, not built): out go the
  masts, rear spine, yokes and the leg rig's foot support. In come the
  headstock, the tailstock portal and two sole pallets, the bay towers, the
  galleries, and the corridor to Z32.4.
- **Crane places** for the shin, fork, spar, cradle, the eight plates and LG-200 at the
  gantry ([crane_routes.py](../../game/workshop/tools/crane_routes.py)).
- **Stores** for 58 new part numbers (100 in all), with drawer and pocket stacks
  for the shared families. They join the existing shelves in build order.

## Open questions

**For the user:**

1. **Fastener pacing — closed.** User decision 2026-12-20: one at a time for now;
   revisit after timing the first playable slice. Every bolt and washer is picked
   up and placed individually (no set run-down, no bolt carrying its washer, no
   pattern drive), across foot, leg and hip. About 25 minutes of hardware per leg.
2. **Rig jib hoist — closed 2026-12-24.** Not built: the ridden crane carries the plates.
3. **One chain for two lifts.** The accepted Foot clamp lift chain would also raise the
   leg for the turnover. *Recommend yes:* the same screws do both, and it saves a control. Planned this way,
   waiting for the user.

**Recommendations, no user call needed unless overruled:**

4. **Right leg: full repeat of the rig pages with batched bench pages.** Time the
   left leg first. Fallback: deliver the right leg's cylinders and engines
   prepared.
5. **Thigh rear covers at the rig.** The spar run checks the inner-rear pin and
   tool volume (0.34 m + R0.08 along −Y) against LG-225-L's edge **and LG-230**.
   Fallback: LG-220-L / 225-L at the gantry (they come off along −Y independently).
6. **Front outriggers — closed 2026-12-24.** At the gantry (H06, H07), because the outer
   front hip pin needs their space.
7. **Pad windows: outer side only** (settled by holder Revision 3, R1 option 1;
   [leg holder](../game/leg-holder-and-gantry-grip.md#what-grips-the-leg)). Cut
   real windows at the outer faces (X−0.80, Z5.98–6.22 fork; Z2.69–2.91 shin) in
   LG-210-L and LG-410-L only, framed like the dark recess slots on the LG-01
   plates, open, no flap. The cheek bottom is at Z6.062, so a lower-edge notch
   suffices. Each outer pad is a pickup lug: the existing face plus a Ø0.10
   transverse bore for the holder's shot pin. **Also check the outer knee guard
   LG-320-L:** its rim reaches X−0.813 in the knee run; window it or confirm it
   clears below Z5.98. The inner plates LG-215-L, LG-415-L and LG-325-L stay
   uncut.
8. **LG-200 handedness.** Test the mirror before freezing LG-260-A/-B. If LG-200
   splits into -L/-R, the outriggers probably become handed too.
9. **Knee run alignment.** Its `knee_joint` and `knee_armour_shell` groups cross
   the hinge; split them by rigid frame. Its LG-330 covers need 4 × H-12040 +
   W-12 each. Also confirm the guard flexion clearance to the calf shell top.

**Cross-component, for the coordinator:**

- Foot: drop the "Shin flange" rows from the foot CSV; align T03/T04 wording; S-12050.
- Hip:
  - PV-H24090 → S-24090 and PV-H12040 → H-12040.
  - Add a propellant pair to PV-401.
  - HL-01 lists leg D03; HG-03 lists leg D05.

## Verification

Design only; nothing ran in Godot. The step audit
(`check_leg_steps.py`, 2026-12-24) **passes**:

- 629 / 629 objects installed exactly once; 4 / 4 prepared installs.
- Batch bench pages make exactly the units installed.
- Foreign parts are rejected.
- Prerequisites exist in this CSV or in the foot / hip step CSVs, and local ones
  come earlier.
- 14 closure-coverage rules hold across manuals.
- Merge groups close after their last member.
- The calf enclosure matches the visibility column.
- `dock_ready` covers every rig step.
- Part-number and hardware-prefix rules hold.

A mutated copy fails as expected:

- LG-200 without the hip prerequisites;
- a cylinder lifted before its bench batch finished;
- one screw short.

At implementation, apply the assembly-review skill:

- **Stock and slots:** stock conservation and unique slot coverage.
- **Compatible copies:** swaps of identical copies (bearings, spacers, collar
  halves, cylinders, engines, pins).
- **Wrong variants:** LG-345-A against -B; LG-506-A against -B.
- **Undo:** across bench → rig and rig → gantry, including the brace rule.
- **Roll state:** gating without false prerequisites.
- **Holder:** noses in the pad windows at roll 0, in travel, tilt and dock; the
  bare-leg roll clear of the parked holder; beside a docked first leg (R1).
- **Floor clearance:** the calf at roll 0 (R2).
- **Gantry:** LG-200's insertion past PV-502 and its lower screw reach. Hip pin
  and tool volumes with the other leg present.
- **Rendered review:** only on request.
